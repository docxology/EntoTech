"""EntoTechCorpus — the integrated, queryable structured corpus.

Ties sectors + Tech Tree + Fermi models + projection params + business plans +
claim ledger into one object, with cross-reference validation (every Tech-Tree
``enables`` sector exists; every projection/business-plan sector exists).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import networkx as nx
import pandas as pd

from . import biomimetics as bm
from . import business_plan as bp
from . import claims as cl
from . import evidence as ev
from . import fermi as fr
from . import learning_curve as lc
from . import milestones as ms
from . import projections as pj
from . import recalibration as rc
from . import sectors as sc
from . import source_reconciliation as sr
from . import tech_tree as tt
from .config import load_yaml, validate_meta
from .methodology import HORIZON_YEARS, NUMERICAL_TOLERANCE
from .project_paths import CLAIM_LEDGER_YAML, SECTOR_OVERLAP_YAML
from .provenance import Metric, parse_metric, provenance_breakdown


@dataclass(frozen=True)
class OverlapScenario:
    """Configured stress surface for pairwise and higher-order overlap."""

    id: str
    pairwise_multiplier: float
    higher_order_multiplier: float
    dependence: float


@dataclass(frozen=True)
class OverlapScenarioResult:
    """Gross, raw, clamped, and component overlap values for one scenario."""

    scenario_id: str
    gross_musd: float
    pairwise_deduction_musd: float
    higher_order_addback_musd: float
    raw_net_musd: float
    clamped_net_musd: float
    clamp_activated: bool
    dependence: float


@dataclass
class EntoTechCorpus:
    """The fully integrated EntoTech analysis corpus."""

    sectors: list[sc.Sector]
    tech_tree: nx.DiGraph
    fermi_models: dict[str, fr.FermiModel]
    projection_params: dict[str, pj.SectorProjectionParams]
    learning_curves: dict[str, lc.LearningCurve]
    scenario_multipliers: dict[str, float]
    scenario_probabilities: dict[str, float]
    business_plans: dict[str, bp.BusinessPlan]
    evidence_records: list[ev.EvidenceRecord]
    claims: list[dict]
    sector_overlaps: list[tuple[str, str, float]]
    higher_order_overlaps: list[tuple[tuple[str, ...], float]]
    overlap_scenarios: dict[str, OverlapScenario]
    recalibration_decisions: list[rc.RecalibrationDecision]
    milestones: list[ms.Milestone]
    biomimetics: bm.BiomimeticsRegister
    source_reconciliation: sr.SourceReconciliationRegister

    @classmethod
    def load(cls) -> EntoTechCorpus:
        """Load every data file and validate cross-references."""
        sectors = sc.load_sectors()
        sector_ids = {s.id for s in sectors}
        tree = tt.build_tech_tree(valid_sector_ids=sector_ids)
        fermi = fr.load_fermi_models()
        proj = pj.load_projection_params()
        learning_curves = lc.load_learning_curves()
        scen = pj.load_scenario_multipliers()
        scen_probs = pj.load_scenario_probabilities()
        plans = bp.load_business_plans()
        evidence_records = ev.load_evidence_register(
            valid_sector_ids=sector_ids,
            valid_capability_ids=set(tree.nodes),
        )
        source_reconciliation = sr.load_source_reconciliation(
            valid_evidence_ids={r.id for r in evidence_records}
        )
        biomimetics = bm.load_biomimetics(
            valid_capability_ids=set(tree.nodes),
            valid_sector_ids=sector_ids,
            valid_source_keys={r.source_key for r in evidence_records},
        )
        claims = cl.load_claims(CLAIM_LEDGER_YAML)
        recalibrations = rc.load_recalibration_decisions(
            valid_sector_ids=sector_ids,
            sectors=sectors,
        )
        overlap_config = _load_sector_overlap_config(sector_ids)
        milestones = ms.load_milestones(valid_sector_ids=sector_ids)

        # Cross-reference validation.
        unknown_proj = set(proj) - sector_ids
        if unknown_proj:
            raise ValueError(f"projections reference unknown sectors: {sorted(unknown_proj)}")
        missing_proj = sector_ids - set(proj)
        if missing_proj:
            raise ValueError(f"missing projection params for sectors: {sorted(missing_proj)}")
        unknown_plan = {p.sector for p in plans.values()} - sector_ids
        if unknown_plan:
            raise ValueError(f"business plans reference unknown sectors: {sorted(unknown_plan)}")
        for sid, params in proj.items():
            market = next(s.market_size_2024 for s in sectors if s.id == sid)
            if market >= params.adoption_ceiling:
                raise ValueError(
                    f"{sid}: base market ({market}) must be below adoption_ceiling "
                    f"({params.adoption_ceiling}) — a logistic capped at the ceiling "
                    "cannot start at or above it"
                )

        corpus = cls(
            sectors=sectors,
            tech_tree=tree,
            fermi_models=fermi,
            projection_params=proj,
            learning_curves=learning_curves,
            scenario_multipliers=scen,
            scenario_probabilities=scen_probs,
            business_plans=plans,
            evidence_records=evidence_records,
            claims=claims,
            sector_overlaps=overlap_config[0],
            higher_order_overlaps=overlap_config[1],
            overlap_scenarios=overlap_config[2],
            recalibration_decisions=recalibrations,
            milestones=milestones,
            biomimetics=biomimetics,
            source_reconciliation=source_reconciliation,
        )
        unsupported = corpus.unsupported_model_claims()
        if unsupported:
            raise ValueError(
                "claim ledger contains MODEL claims without an explicit live derivation: "
                f"{unsupported}"
            )
        mismatches = corpus.ledger_value_mismatches()
        if mismatches:
            raise ValueError(f"claim ledger disagrees with engine: {mismatches}")
        return corpus

    # --- aggregate queries ---------------------------------------------------

    def total_market_2024(self) -> float:
        """GROSS aggregate 2024 market — the naive sum of per-sector figures."""
        return sc.total_market_2024(self.sectors)

    def net_total_market_2024(self) -> float:
        """NET aggregate 2024 market, de-double-counting overlapping sectors.

        Some sectors monetize the same underlying activity (managed pollination and
        apiculture tech both sell into the bee economy; farming infrastructure sells
        into feed plants), so the gross sum double-counts. Applies pairwise
        inclusion-exclusion: ``net = Σ mᵢ − Σ_{pairs} fractionᵢⱼ · min(mᵢ, mⱼ)`` using
        the de-duplication priors in ``sector_overlap.yaml``. Reported alongside the
        gross headline so the no-double-count assumption is auditable, not silent.
        With all-zero overlaps ``net == gross``.

        The central scenario adds back configured higher-order intersections. The raw
        and clamped values remain separately available through
        :meth:`overlap_scenario_surface`.
        """
        scenario_id = "base_overlap"
        if scenario_id not in self.overlap_scenarios:
            raise KeyError(
                f"sector_overlap.yaml must define the '{scenario_id}' scenario; found "
                f"{sorted(self.overlap_scenarios)} — the NET headline must not silently "
                "recompute on a missing scenario"
            )
        return self.overlap_scenario_surface()[scenario_id].clamped_net_musd

    def overlap_scenario_surface(self) -> dict[str, OverlapScenarioResult]:
        """Evaluate every configured overlap scenario, including clamp status."""
        return {
            scenario_id: self._net_market_components(
                pairwise_multiplier=scenario.pairwise_multiplier,
                higher_order_multiplier=scenario.higher_order_multiplier,
                dependence=scenario.dependence,
                scenario_id=scenario_id,
            )
            for scenario_id, scenario in self.overlap_scenarios.items()
        }

    def _net_market_components(
        self,
        *,
        pairwise_multiplier: float,
        higher_order_multiplier: float,
        dependence: float,
        scenario_id: str = "pairwise",
    ) -> OverlapScenarioResult:
        by_id = {s.id: s.market_size_2024 for s in self.sectors}
        gross = self.total_market_2024()
        pairwise = sum(
            pairwise_multiplier * fraction * min(by_id[a], by_id[b])
            for a, b, fraction in self.sector_overlaps
        )
        higher_order = sum(
            higher_order_multiplier
            * dependence
            * fraction
            * min(by_id[sector_id] for sector_id in sector_ids)
            for sector_ids, fraction in self.higher_order_overlaps
        )
        raw = gross - pairwise + higher_order
        return OverlapScenarioResult(
            scenario_id=scenario_id,
            gross_musd=gross,
            pairwise_deduction_musd=pairwise,
            higher_order_addback_musd=higher_order,
            raw_net_musd=raw,
            clamped_net_musd=max(0.0, raw),
            clamp_activated=raw < 0.0,
            dependence=dependence,
        )

    def total_market_2035_base(self) -> float:
        """Sum of each sector's base-scenario 2035 projection."""
        return sum(s.projected(HORIZON_YEARS) for s in self.sectors)

    def fastest_growing_sector(self) -> sc.Sector:
        return max(self.sectors, key=lambda s: s.cagr)

    def largest_sector_2024(self) -> sc.Sector:
        return max(self.sectors, key=lambda s: s.market_size_2024)

    def sector_by_id(self, sector_id: str) -> sc.Sector:
        for s in self.sectors:
            if s.id == sector_id:
                return s
        raise KeyError(f"unknown sector: {sector_id}")

    def summary_table(self) -> pd.DataFrame:
        """Per-sector summary: market, CAGR, TRL, 2035 base projection, #subsectors."""
        rows = []
        for s in self.sectors:
            rows.append(
                {
                    "sector": s.name,
                    "id": s.id,
                    "market_2024_musd": s.market_size_2024,
                    "cagr": s.cagr,
                    "trl": s.trl,
                    "market_2035_base_musd": pj.cagr_project(
                        s.market_size_2024, s.cagr, HORIZON_YEARS
                    ),
                    "n_subsectors": len(s.subsectors),
                    "n_capabilities": len(tt.capabilities_for_sector(self.tech_tree, s.id)),
                }
            )
        return pd.DataFrame(rows).sort_values("market_2024_musd", ascending=False)

    def all_metrics(self) -> list[Metric]:
        """Every numeric Metric across all sectors (for provenance audit)."""
        metrics: list[Metric] = []
        for s in self.sectors:
            metrics.extend(s.all_metrics())
        return metrics

    def provenance_breakdown(self) -> dict[str, float]:
        """Fraction of sector metrics in each tag class (FACT/ESTIMATE/MODEL)."""
        return provenance_breakdown(self.all_metrics())

    def biomimetic_summary(self) -> dict[str, object]:
        """Aggregate morphology-to-capability transfer and bound counts."""
        return bm.biomimetics_summary(self.biomimetics, self.tech_tree)

    def source_reconciliation_summary(self) -> dict[str, object]:
        """Aggregate access-status, publisher, and claim-kind dispositions."""
        return self.source_reconciliation.summary()

    # --- frontier / maturity analysis ----------------------------------------

    def frontier_sectors(self, trl_max: int = 4) -> list[sc.Sector]:
        """Sectors flagged frontier or at/under a TRL bar (the emerging edge)."""
        return [s for s in self.sectors if s.frontier or s.trl <= trl_max]

    def established_sectors(self, trl_max: int = 4) -> list[sc.Sector]:
        """The complement of :meth:`frontier_sectors`."""
        frontier_ids = {s.id for s in self.frontier_sectors(trl_max)}
        return [s for s in self.sectors if s.id not in frontier_ids]

    def frontier_capabilities(self, trl_max: int = 3) -> list[str]:
        """Tech-Tree capabilities at/under a TRL bar (speculative nodes)."""
        g = self.tech_tree
        return sorted(n for n in g.nodes if g.nodes[n]["trl"] <= trl_max)

    def speculative_metric_count(self) -> int:
        """Count of sector metrics whose provenance confidence is 'speculative'."""
        return sum(1 for m in self.all_metrics() if m.provenance.confidence == "speculative")

    def evidence_by_topic(self, topic: str) -> list[ev.EvidenceRecord]:
        return ev.evidence_by_topic(self.evidence_records, topic)

    def evidence_for_sector(self, sector_id: str) -> list[ev.EvidenceRecord]:
        self.sector_by_id(sector_id)
        return ev.evidence_for_sector(self.evidence_records, sector_id)

    def evidence_for_capability(self, capability_id: str) -> list[ev.EvidenceRecord]:
        if capability_id not in self.tech_tree:
            raise KeyError(f"unknown capability: {capability_id}")
        return ev.evidence_for_capability(self.evidence_records, capability_id)

    def ledger_value_mismatches(self) -> list[tuple[str, object, object]]:
        """Validate every claim-ledger entry that carries a hardcoded ``value``.

        Returns ``[(claim_id, ledger_value, live_value), ...]`` for each claim whose
        stored value disagrees with the engine's live computation. The honesty
        spine must agree with the corpus — a non-empty result is a defect (this is
        the guard that prevents the ledger silently going stale, e.g. when a sector
        is added). Claims with no ``value`` (pure-derivation entries) are skipped.
        """
        live = self.live_claim_values()
        mismatches: list[tuple[str, object, object]] = []
        for claim in self.claims:
            raw_cid = claim.get("id")
            cid = raw_cid if isinstance(raw_cid, str) else "<missing-id>"
            if claim.get("tag") == "MODEL" and cid not in live:
                mismatches.append((cid, claim.get("value", "<missing>"), "<unbound>"))
            elif (
                "value" in claim
                and cid in live
                and not _claim_values_equal(claim["value"], live[cid])
            ):
                mismatches.append((cid, claim["value"], live[cid]))
        return mismatches

    def live_claim_values(self) -> dict[str, object]:
        """Return every explicit MODEL claim derivation from live engine objects."""
        return {
            "sector_count": len(self.sectors),
            "total_market_2024": self.total_market_2024(),
            "total_market_2035_base": self.total_market_2035_base(),
            "fastest_growing_sector": self.fastest_growing_sector().name,
            "largest_sector_2024": self.largest_sector_2024().name,
            "tech_tree_node_count": self.tech_tree.number_of_nodes(),
            "tech_tree_critical_depth": tt.longest_chain_length(self.tech_tree),
            "fermi_feed_addressable_mid": self.fermi_models["feed_protein_displaceable"].estimate(),
            "provenance_fact_share": self.provenance_breakdown()["FACT"],
        }

    def unsupported_model_claims(self) -> list[str]:
        """Return MODEL claim IDs that lack an explicit live engine derivation."""
        live = self.live_claim_values()
        return sorted(
            str(claim.get("id"))
            for claim in self.claims
            if claim.get("tag") == "MODEL" and claim.get("id") not in live
        )

    def scenario_band_for(self, sector_id: str) -> pj.ScenarioBand:
        s = self.sector_by_id(sector_id)
        m = self.scenario_multipliers
        return pj.scenario_band(
            s.market_size_2024,
            s.cagr,
            HORIZON_YEARS,
            bear_mult=m["bear"],
            base_mult=m["base"],
            bull_mult=m["bull"],
        )


def _claim_values_equal(left: object, right: object) -> bool:
    left_is_bool = isinstance(left, bool)
    right_is_bool = isinstance(right, bool)
    # A bool is an int subclass in Python, so True == 1 and False == 0 would pass a
    # numeric comparison. Ledger values are typed, so a boolean must only match a
    # boolean — exactly one bool on either side is a mismatch.
    if left_is_bool != right_is_bool:
        return False
    if left_is_bool:
        return left == right
    if isinstance(left, (int, float)) and isinstance(right, (int, float)):
        return math.isclose(float(left), float(right), rel_tol=0.0, abs_tol=NUMERICAL_TOLERANCE)
    return left == right


def _load_sector_overlaps(valid_sector_ids: set[str]) -> list[tuple[str, str, float]]:
    """Load pairwise sector overlap fractions for the net-aggregate calculation.

    Returns ``[(sector_a, sector_b, fraction), ...]``. Validates that both sectors
    exist and the fraction is in [0, 1]; an overlap referencing an unknown sector
    raises (fail-closed, like the other cross-reference checks).

    NOTE: this is an intentional test seam — production goes through
    ``_load_sector_overlap_config`` (which also reads higher-order rows and the
    dependence-stress scenarios); this narrow wrapper is exercised directly by
    ``tests/test_corpus.py`` to cover the pairwise path in isolation.
    """
    return _load_sector_overlap_config(valid_sector_ids)[0]


def _load_sector_overlap_config(
    valid_sector_ids: set[str],
) -> tuple[
    list[tuple[str, str, float]], list[tuple[tuple[str, ...], float]], dict[str, OverlapScenario]
]:
    """Load pairwise, higher-order, and dependence-stress overlap configuration."""
    data = load_yaml(
        SECTOR_OVERLAP_YAML,
        allowed_top_keys={"meta", "overlaps", "higher_order", "scenarios"},
    )
    _validate_overlap_meta(data.get("meta"))
    out: list[tuple[str, str, float]] = []
    seen_pairs: set[frozenset[str]] = set()
    raw_overlaps = data.get("overlaps", [])
    if not isinstance(raw_overlaps, list):
        raise ValueError("sector overlap overlaps must be a list")
    for raw in raw_overlaps:
        if not isinstance(raw, dict):
            raise ValueError("sector overlap entries must be mappings")
        missing = sorted({"a", "b", "fraction"} - set(raw))
        unknown_keys = sorted(set(raw) - {"a", "b", "fraction"})
        if missing:
            raise ValueError(f"sector overlap missing required keys: {missing}")
        if unknown_keys:
            raise ValueError(f"sector overlap unknown keys: {unknown_keys}")
        a, b = raw["a"], raw["b"]
        if not all(isinstance(value, str) and value.strip() for value in (a, b)):
            raise ValueError("sector overlap endpoints must be non-empty strings")
        if a == b:
            raise ValueError(f"sector overlap cannot be self-referential: {a}")
        unknown = {a, b} - valid_sector_ids
        if unknown:
            raise ValueError(f"sector_overlap references unknown sectors: {sorted(unknown)}")
        pair = frozenset((a, b))
        if pair in seen_pairs:
            raise ValueError(f"duplicate sector overlap pair: {a}~{b}")
        seen_pairs.add(pair)
        frac = float(parse_metric(raw["fraction"], where=f"overlap {a}~{b}.fraction"))
        if not 0.0 <= frac <= 1.0:
            raise ValueError(f"overlap {a}~{b} fraction must be in [0,1], got {frac}")
        out.append((a, b, frac))

    higher_order: list[tuple[tuple[str, ...], float]] = []
    seen_higher: set[frozenset[str]] = set()
    raw_higher = data.get("higher_order", [])
    if not isinstance(raw_higher, list):
        raise ValueError("sector overlap higher_order must be a list")
    for index, raw in enumerate(raw_higher):
        if not isinstance(raw, dict):
            raise ValueError(f"higher_order[{index}] must be a mapping")
        expected = {"sectors", "fraction"}
        missing = sorted(expected - set(raw))
        unknown_keys = sorted(set(raw) - expected)
        if missing:
            raise ValueError(f"higher_order[{index}] missing required keys: {missing}")
        if unknown_keys:
            raise ValueError(f"higher_order[{index}] unknown keys: {unknown_keys}")
        sectors = raw["sectors"]
        if (
            not isinstance(sectors, list)
            or len(sectors) < 3
            or not all(isinstance(sector, str) and sector.strip() for sector in sectors)
        ):
            raise ValueError(f"higher_order[{index}].sectors must contain >=3 sector IDs")
        if len(sectors) != len(set(sectors)):
            raise ValueError(f"higher_order[{index}].sectors must not contain duplicates")
        unknown_sectors = set(sectors) - valid_sector_ids
        if unknown_sectors:
            raise ValueError(
                f"higher_order[{index}] references unknown sectors: {sorted(unknown_sectors)}"
            )
        key = frozenset(sectors)
        if key in seen_higher:
            raise ValueError(f"duplicate higher-order overlap set: {sorted(key)}")
        seen_higher.add(key)
        fraction = float(parse_metric(raw["fraction"], where=f"higher_order[{index}].fraction"))
        if not 0.0 <= fraction <= 1.0:
            raise ValueError(f"higher_order[{index}] fraction must be in [0,1]")
        higher_order.append((tuple(sectors), fraction))

    scenarios: dict[str, OverlapScenario] = {}
    raw_scenarios = data.get("scenarios", [])
    if not isinstance(raw_scenarios, list):
        raise ValueError("sector overlap scenarios must be a list")
    for index, raw in enumerate(raw_scenarios):
        if not isinstance(raw, dict):
            raise ValueError(f"scenarios[{index}] must be a mapping")
        expected = {"id", "pairwise_multiplier", "higher_order_multiplier", "dependence"}
        missing = sorted(expected - set(raw))
        unknown_keys = sorted(set(raw) - expected)
        if missing:
            raise ValueError(f"scenarios[{index}] missing required keys: {missing}")
        if unknown_keys:
            raise ValueError(f"scenarios[{index}] unknown keys: {unknown_keys}")
        scenario_id = raw["id"]
        if not isinstance(scenario_id, str) or not scenario_id.strip():
            raise ValueError(f"scenarios[{index}].id must be a non-empty string")
        if scenario_id in scenarios:
            raise ValueError(f"duplicate overlap scenario id: {scenario_id}")
        values = {
            key: float(parse_metric(raw[key], where=f"scenarios[{index}].{key}"))
            for key in ("pairwise_multiplier", "higher_order_multiplier", "dependence")
        }
        if values["pairwise_multiplier"] < 0 or values["higher_order_multiplier"] < 0:
            raise ValueError(f"scenarios[{index}] overlap multipliers must be non-negative")
        if not 0.0 <= values["dependence"] <= 1.0:
            raise ValueError(f"scenarios[{index}].dependence must be in [0,1]")
        scenarios[scenario_id] = OverlapScenario(scenario_id, **values)
    if "base_overlap" not in scenarios:
        raise ValueError(
            "sector_overlap.yaml must define the 'base_overlap' scenario; found "
            f"{sorted(scenarios)} — the NET headline must not fail later on a missing scenario"
        )
    return out, higher_order, scenarios


def _validate_overlap_meta(raw: object) -> None:
    validate_meta(raw, {"note"}, Path("sector_overlap.yaml"))
