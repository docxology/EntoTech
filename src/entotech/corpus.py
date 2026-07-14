"""EntoTechCorpus — the integrated, queryable structured corpus.

Ties sectors + Tech Tree + Fermi models + projection params + business plans +
claim ledger into one object, with cross-reference validation (every Tech-Tree
``enables`` sector exists; every projection/business-plan sector exists).
"""

from __future__ import annotations

from dataclasses import dataclass

import networkx as nx
import pandas as pd

from . import business_plan as bp
from . import evidence as ev
from . import fermi as fr
from . import projections as pj
from . import sectors as sc
from . import tech_tree as tt
from .config import load_yaml
from .methodology import HORIZON_YEARS
from .project_paths import CLAIM_LEDGER_YAML, SECTOR_OVERLAP_YAML
from .provenance import Metric, parse_metric, provenance_breakdown


@dataclass
class EntoTechCorpus:
    """The fully integrated EntoTech analysis corpus."""

    sectors: list[sc.Sector]
    tech_tree: nx.DiGraph
    fermi_models: dict[str, fr.FermiModel]
    projection_params: dict[str, pj.SectorProjectionParams]
    scenario_multipliers: dict[str, float]
    scenario_probabilities: dict[str, float]
    business_plans: dict[str, bp.BusinessPlan]
    evidence_records: list[ev.EvidenceRecord]
    claims: list[dict]
    sector_overlaps: list[tuple[str, str, float]]

    @classmethod
    def load(cls) -> EntoTechCorpus:
        """Load every data file and validate cross-references."""
        sectors = sc.load_sectors()
        sector_ids = {s.id for s in sectors}
        tree = tt.build_tech_tree(valid_sector_ids=sector_ids)
        fermi = fr.load_fermi_models()
        proj = pj.load_projection_params()
        scen = pj.load_scenario_multipliers()
        scen_probs = pj.load_scenario_probabilities()
        plans = bp.load_business_plans()
        evidence_records = ev.load_evidence_register(
            valid_sector_ids=sector_ids,
            valid_capability_ids=set(tree.nodes),
        )
        ledger = load_yaml(CLAIM_LEDGER_YAML, allowed_top_keys={"meta", "claims"})
        overlaps = _load_sector_overlaps(sector_ids)

        # Cross-reference validation.
        unknown_proj = set(proj) - sector_ids
        if unknown_proj:
            raise ValueError(f"projections reference unknown sectors: {sorted(unknown_proj)}")
        unknown_plan = {p.sector for p in plans.values()} - sector_ids
        if unknown_plan:
            raise ValueError(f"business plans reference unknown sectors: {sorted(unknown_plan)}")

        return cls(
            sectors=sectors,
            tech_tree=tree,
            fermi_models=fermi,
            projection_params=proj,
            scenario_multipliers=scen,
            scenario_probabilities=scen_probs,
            business_plans=plans,
            evidence_records=evidence_records,
            claims=ledger.get("claims", []),
            sector_overlaps=overlaps,
        )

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

        Pairwise inclusion-exclusion is only a first-order approximation: with three
        or more mutually-overlapping sectors it double-subtracts shared triple (and
        higher) intersections, so with aggressive overlap priors the summed deduction
        can exceed the gross total and drive the raw figure negative. A negative
        de-double-counted market is not a meaningful quantity, so the result is
        clamped at 0 rather than reported as-is (the gross headline and per-pair
        priors remain available for audit).
        """
        by_id = {s.id: s.market_size_2024 for s in self.sectors}
        gross = self.total_market_2024()
        deduction = sum(frac * min(by_id[a], by_id[b]) for a, b, frac in self.sector_overlaps)
        return max(0.0, gross - deduction)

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
        live = {
            "sector_count": len(self.sectors),
            "tech_tree_node_count": self.tech_tree.number_of_nodes(),
            "tech_tree_critical_depth": tt.longest_chain_length(self.tech_tree),
        }
        mismatches: list[tuple[str, object, object]] = []
        for claim in self.claims:
            cid = claim.get("id")
            if "value" in claim and cid in live and claim["value"] != live[cid]:
                mismatches.append((cid, claim["value"], live[cid]))
        return mismatches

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


def _load_sector_overlaps(valid_sector_ids: set[str]) -> list[tuple[str, str, float]]:
    """Load pairwise sector overlap fractions for the net-aggregate calculation.

    Returns ``[(sector_a, sector_b, fraction), ...]``. Validates that both sectors
    exist and the fraction is in [0, 1]; an overlap referencing an unknown sector
    raises (fail-closed, like the other cross-reference checks).
    """
    data = load_yaml(SECTOR_OVERLAP_YAML, allowed_top_keys={"meta", "overlaps"})
    out: list[tuple[str, str, float]] = []
    for raw in data.get("overlaps", []):
        a, b = raw["a"], raw["b"]
        unknown = {a, b} - valid_sector_ids
        if unknown:
            raise ValueError(f"sector_overlap references unknown sectors: {sorted(unknown)}")
        frac = float(parse_metric(raw["fraction"], where=f"overlap {a}~{b}.fraction"))
        if not 0.0 <= frac <= 1.0:
            raise ValueError(f"overlap {a}~{b} fraction must be in [0,1], got {frac}")
        out.append((a, b, frac))
    return out
