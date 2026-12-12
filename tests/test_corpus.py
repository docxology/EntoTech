"""Tests for the integrated corpus + cross-reference validation (real inputs)."""

from dataclasses import dataclass

import pandas as pd
import pytest

from entotech import learning_curve as lc
from entotech import projections as pj
from entotech.corpus import HORIZON_YEARS, EntoTechCorpus, _claim_values_equal


@pytest.fixture(scope="module")
def corpus():
    return EntoTechCorpus.load()


def test_loads_and_cross_references(corpus):
    sector_ids = {s.id for s in corpus.sectors}
    # every projection sector exists
    assert set(corpus.projection_params) <= sector_ids
    # every business plan sector exists
    assert {p.sector for p in corpus.business_plans.values()} <= sector_ids
    # every tech-tree enabled sector exists
    for node in corpus.tech_tree.nodes:
        for enabled in corpus.tech_tree.nodes[node]["enables"]:
            assert enabled in sector_ids


def test_total_market_2024_positive(corpus):
    assert corpus.total_market_2024() == pytest.approx(
        sum(s.market_size_2024 for s in corpus.sectors)
    )


def test_total_market_2035_grows(corpus):
    assert corpus.total_market_2035_base() > corpus.total_market_2024()


def test_total_2035_matches_manual(corpus):
    manual = sum(pj.cagr_project(s.market_size_2024, s.cagr, HORIZON_YEARS) for s in corpus.sectors)
    assert corpus.total_market_2035_base() == pytest.approx(manual)


def test_fastest_growing_is_max_cagr(corpus):
    fg = corpus.fastest_growing_sector()
    assert fg.cagr == max(s.cagr for s in corpus.sectors)


def test_largest_is_max_market(corpus):
    lg = corpus.largest_sector_2024()
    assert lg.market_size_2024 == max(s.market_size_2024 for s in corpus.sectors)


def test_summary_table_shape(corpus):
    df = corpus.summary_table()
    assert isinstance(df, pd.DataFrame)
    assert len(df) == len(corpus.sectors)
    for col in ["market_2024_musd", "cagr", "trl", "market_2035_base_musd", "n_subsectors"]:
        assert col in df.columns
    # sorted descending by 2024 market
    vals = df["market_2024_musd"].tolist()
    assert vals == sorted(vals, reverse=True)


def test_provenance_breakdown_sums_to_one(corpus):
    bd = corpus.provenance_breakdown()
    assert sum(bd.values()) == pytest.approx(1.0)


def test_sector_by_id(corpus):
    assert corpus.sector_by_id("insect_feed").id == "insect_feed"
    with pytest.raises(KeyError):
        corpus.sector_by_id("nope")


def test_scenario_band_for_sector(corpus):
    band = corpus.scenario_band_for("insect_feed")
    assert band.bear[-1] <= band.base[-1] <= band.bull[-1]
    assert len(band.years) == HORIZON_YEARS + 1


def test_claims_loaded(corpus):
    ids = {c["id"] for c in corpus.claims}
    assert "total_market_2024" in ids
    assert "fastest_growing_sector" in ids


def test_learning_curves_loaded(corpus):
    curves = corpus.learning_curves
    assert curves
    assert "insect_feed_meal" in curves
    assert all(isinstance(curve, lc.LearningCurve) for curve in curves.values())
    assert all(curve.id == curve_id for curve_id, curve in curves.items())


def test_claim_values_equal_rejects_bool_numeric_coercion():
    # bool is an int subclass, so True == 1 would pass a plain comparison.
    assert _claim_values_equal(True, 1) is False
    assert _claim_values_equal(1, True) is False
    assert _claim_values_equal(False, 0) is False
    assert _claim_values_equal(0.0, False) is False
    assert _claim_values_equal(True, True) is True
    assert _claim_values_equal(False, False) is True
    # Numeric tolerance is preserved for genuine int/float comparisons.
    assert _claim_values_equal(2, 2.0) is True
    assert _claim_values_equal(1.0, 1.0 + 5e-13) is True


def test_biomimetics_and_source_reconciliation_registers(corpus):
    assert len(corpus.biomimetics.principles) == 6
    assert len(corpus.biomimetics.physical_bounds) == 16
    assert corpus.source_reconciliation_summary()["total"] == 15
    for principle in corpus.biomimetics.principles:
        for capability_id in principle.capability_ids:
            assert capability_id in corpus.tech_tree


def test_frontier_sectors_present(corpus):
    frontier = corpus.frontier_sectors()
    ids = {s.id for s in frontier}
    # bioluminescent_novelty is frontier-flagged; structural pest control is low-TRL
    assert "bioluminescent_novelty" in ids
    established_ids = {s.id for s in corpus.established_sectors()}
    # frontier and established partition the sectors with no overlap.
    assert ids & established_ids == set()
    assert len(ids) + len(established_ids) == len(corpus.sectors)


def test_frontier_capabilities(corpus):
    caps = corpus.frontier_capabilities(trl_max=3)
    assert "electro_pollination" in caps  # TRL 1
    assert "acoustic_emf_control" in caps  # TRL 2
    # every returned capability is genuinely at/under the bar
    for c in caps:
        assert corpus.tech_tree.nodes[c]["trl"] <= 3


def test_speculative_metrics_counted(corpus):
    # the frontier sectors introduced speculative-confidence metrics
    assert corpus.speculative_metric_count() > 0


def test_sector_count_is_twelve(corpus):
    assert len(corpus.sectors) == 12


def test_net_total_market_below_gross(corpus):
    gross = corpus.total_market_2024()
    net = corpus.net_total_market_2024()
    # Overlapping sectors are de-double-counted, so net < gross but stays positive.
    assert 0 < net < gross
    # Base net includes pairwise subtraction plus the configured higher-order addback.
    by_id = {s.id: s.market_size_2024 for s in corpus.sectors}
    deduction = sum(frac * min(by_id[a], by_id[b]) for a, b, frac in corpus.sector_overlaps)
    addback = sum(
        0.5 * frac * min(by_id[sid] for sid in sector_ids)
        for sector_ids, frac in corpus.higher_order_overlaps
    )
    assert net == pytest.approx(gross - deduction + addback)


def test_net_total_market_equals_gross_with_no_overlaps():
    # Zeroing the overlaps makes net == gross (the assumption is explicit, not silent).
    fresh = EntoTechCorpus.load()
    fresh.sector_overlaps = []
    fresh.higher_order_overlaps = []
    assert fresh.net_total_market_2024() == pytest.approx(fresh.total_market_2024())


# --- C1: synthetic net-market with a hand-pinned literal (not a re-derivation) ---


@dataclass(frozen=True)
class _SyntheticSector:
    id: str
    market_size_2024: float


def test_net_total_market_synthetic_hand_pinned():
    # Two sectors at markets 100 and 60 with a single overlap of fraction 0.5.
    # gross = 100 + 60 = 160. deduction = 0.5 * min(100, 60) = 0.5 * 60 = 30.
    # net = 160 - 30 = 130  (the literal is hand-computed, NOT re-derived via min()).
    fresh = EntoTechCorpus.load()
    fresh.sectors = [_SyntheticSector("a", 100.0), _SyntheticSector("b", 60.0)]
    fresh.sector_overlaps = [("a", "b", 0.5)]
    fresh.higher_order_overlaps = []
    assert fresh.total_market_2024() == pytest.approx(160.0)
    assert fresh.net_total_market_2024() == pytest.approx(130.0)


def test_net_total_market_clamped_at_zero_when_overlaps_exceed_gross():
    # Four mutually-overlapping sectors, each market 100, every pair fully overlapping
    # (fraction 1.0). Pairwise inclusion-exclusion over 6 pairs subtracts
    # 6 * min(100, 100) = 600, which EXCEEDS the gross total of 400 — the first-order
    # approximation over-subtracts shared higher-order intersections. The raw figure
    # would be -200; the non-negativity guard must clamp it to exactly 0.0 rather than
    # report a negative "market".
    fresh = EntoTechCorpus.load()
    fresh.sectors = [_SyntheticSector(sid, 100.0) for sid in ("a", "b", "c", "d")]
    fresh.sector_overlaps = [
        ("a", "b", 1.0),
        ("a", "c", 1.0),
        ("a", "d", 1.0),
        ("b", "c", 1.0),
        ("b", "d", 1.0),
        ("c", "d", 1.0),
    ]
    fresh.higher_order_overlaps = []
    gross = fresh.total_market_2024()
    deduction = sum(100.0 for _ in fresh.sector_overlaps)  # 600 > gross (400)
    assert gross == pytest.approx(400.0)
    assert deduction > gross  # the scenario that would drive net negative
    net = fresh.net_total_market_2024()
    assert net == 0.0  # clamped, never negative
    assert net >= 0.0


# --- corpus.py:178 ledger guard DETECTS drift (not just the agreement direction) -


def test_ledger_value_mismatch_detected_on_mutation():
    # Baseline: the honesty spine agrees with the engine (no mismatches).
    fresh = EntoTechCorpus.load()
    assert fresh.ledger_value_mismatches() == []
    # Mutate one in-memory claim's value to a deliberately wrong number; the guard
    # must surface EXACTLY that one mismatch, proving it detects drift rather than
    # only confirming agreement.
    sector_count_claim = next(c for c in fresh.claims if c.get("id") == "sector_count")
    correct = sector_count_claim["value"]
    sector_count_claim["value"] = correct + 999
    mismatches = fresh.ledger_value_mismatches()
    assert len(mismatches) == 1
    cid, ledger_value, live_value = mismatches[0]
    assert cid == "sector_count"
    assert ledger_value == correct + 999
    assert live_value == len(fresh.sectors)


def test_ledger_rejects_unbound_model_value():
    fresh = EntoTechCorpus.load()
    fresh.claims.append(
        {
            "id": "unbound_model_claim",
            "value": 123,
            "source": "test",
            "confidence": "high",
            "tag": "MODEL",
        }
    )
    assert fresh.ledger_value_mismatches() == [("unbound_model_claim", 123, "<unbound>")]


def test_every_numeric_model_claim_mutation_is_detected():
    fresh = EntoTechCorpus.load()
    numeric_claims = [
        claim
        for claim in fresh.claims
        if claim.get("tag") == "MODEL" and isinstance(claim.get("value"), (int, float))
    ]
    assert numeric_claims
    for claim in numeric_claims:
        claim_id = claim["id"]
        original = claim["value"]
        claim["value"] = original + 1.0
        assert any(row[0] == claim_id for row in fresh.ledger_value_mismatches())
        claim["value"] = original


# --- corpus cross-reference validation (real temp YAML) --------------------------


def _patch_default(monkeypatch, func, path):
    # Repoint a loader's def-time path default to a real temp YAML file. This loads
    # genuine YAML through the real parser/validator — it redirects to real data and
    # does not replace any behavior.
    monkeypatch.setattr(func, "__defaults__", (path,))


def test_load_rejects_projection_for_unknown_sector(tmp_path, monkeypatch):
    import textwrap

    from entotech import projections as pj

    p = tmp_path / "projections.yaml"
    p.write_text(
        textwrap.dedent(
            """
            defaults:
              scenarios:
                bear:
                  cagr_multiplier: {value: 0.5, source: x, confidence: low, tag: MODEL}
                  probability: {value: 0.3, source: x, confidence: low, tag: MODEL}
                base:
                  cagr_multiplier: {value: 1.0, source: x, confidence: low, tag: MODEL}
                  probability: {value: 0.5, source: x, confidence: low, tag: MODEL}
                bull:
                  cagr_multiplier: {value: 1.4, source: x, confidence: low, tag: MODEL}
                  probability: {value: 0.2, source: x, confidence: low, tag: MODEL}
            sectors:
              ghost_sector:
                tam: {value: 100, source: x, confidence: low, tag: ESTIMATE}
                sam: {value: 50, source: x, confidence: low, tag: ESTIMATE}
                som: {value: 10, source: x, confidence: low, tag: ESTIMATE}
                adoption_ceiling: {value: 100, source: x, confidence: low, tag: MODEL}
                t50_year: {value: 2031, source: x, confidence: low, tag: ESTIMATE}
                steepness: {value: 0.4, source: x, confidence: low, tag: ESTIMATE}
            """
        ),
        encoding="utf-8",
    )
    _patch_default(monkeypatch, pj.load_projection_params, p)
    with pytest.raises(ValueError, match="projections reference unknown sectors"):
        EntoTechCorpus.load()


def test_load_rejects_missing_projection_params(tmp_path, monkeypatch):
    import yaml

    from entotech import projections as pj
    from entotech.project_paths import PROJECTIONS_YAML

    raw = yaml.safe_load(PROJECTIONS_YAML.read_text(encoding="utf-8"))
    del raw["sectors"]["insect_feed"]
    p = tmp_path / "projections.yaml"
    p.write_text(yaml.safe_dump(raw), encoding="utf-8")
    _patch_default(monkeypatch, pj.load_projection_params, p)
    with pytest.raises(ValueError, match="missing.*insect_feed"):
        EntoTechCorpus.load()


def test_load_rejects_business_plan_for_unknown_sector(tmp_path, monkeypatch):
    import textwrap

    from entotech import business_plan as bpm

    p = tmp_path / "business_plans.yaml"
    p.write_text(
        textwrap.dedent(
            """
            plans:
              - id: ghost_plan
                name: Ghost
                sector: ghost_sector
                unit: u
                price_per_unit: {value: 10, source: x, confidence: low, tag: MODEL}
                variable_cost_per_unit: {value: 5, source: x, confidence: low, tag: MODEL}
                fixed_cost_annual: {value: 100, source: x, confidence: low, tag: MODEL}
                annual_units: {value: 50, source: x, confidence: low, tag: MODEL}
                discount_rate: {value: 0.1, source: x, confidence: low, tag: MODEL}
                cashflows_musd: {value: [-100, 40, 60], source: x, confidence: low, tag: MODEL}
            """
        ),
        encoding="utf-8",
    )
    _patch_default(monkeypatch, bpm.load_business_plans, p)
    with pytest.raises(ValueError, match="business plans reference unknown sectors"):
        EntoTechCorpus.load()


def test_load_sector_overlaps_rejects_unknown_sector(tmp_path, monkeypatch):
    import textwrap

    from entotech import corpus as cmod

    p = tmp_path / "sector_overlap.yaml"
    p.write_text(
        textwrap.dedent(
            """
            overlaps:
              - a: insect_feed
                b: ghost_sector
                fraction: {value: 0.1, source: x, confidence: low, tag: ESTIMATE}
            """
        ),
        encoding="utf-8",
    )
    # _load_sector_overlaps reads the module-global path at call time; repoint it to
    # the real temp YAML (real parser, no replacement behavior).
    monkeypatch.setattr(cmod, "SECTOR_OVERLAP_YAML", p)
    with pytest.raises(ValueError, match="sector_overlap references unknown sectors"):
        cmod._load_sector_overlaps({"insect_feed"})


def test_load_sector_overlaps_rejects_out_of_range_fraction(tmp_path, monkeypatch):
    import textwrap

    from entotech import corpus as cmod

    p = tmp_path / "sector_overlap.yaml"
    p.write_text(
        textwrap.dedent(
            """
            overlaps:
              - a: insect_feed
                b: insect_food
                fraction: {value: 1.5, source: x, confidence: low, tag: ESTIMATE}
            """
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(cmod, "SECTOR_OVERLAP_YAML", p)
    with pytest.raises(ValueError, match="fraction must be in"):
        cmod._load_sector_overlaps({"insect_feed", "insect_food"})


def test_load_sector_overlaps_requires_base_overlap_scenario(tmp_path, monkeypatch):
    import textwrap

    from entotech import corpus as cmod

    p = tmp_path / "sector_overlap.yaml"
    p.write_text(
        textwrap.dedent(
            """
            overlaps: []
            higher_order: []
            scenarios:
              - id: degraded
                pairwise_multiplier: {value: 1.0, source: x, confidence: low, tag: MODEL}
                higher_order_multiplier: {value: 1.0, source: x, confidence: low, tag: MODEL}
                dependence: {value: 0.5, source: x, confidence: low, tag: MODEL}
            """
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(cmod, "SECTOR_OVERLAP_YAML", p)
    with pytest.raises(ValueError, match="base_overlap"):
        cmod._load_sector_overlaps({"insect_feed"})


def test_net_total_market_fails_closed_on_missing_scenario():
    # The NET headline must not silently recompute from a no-overlap fallback when
    # the configured base_overlap scenario is absent from the overlap config.
    fresh = EntoTechCorpus.load()
    fresh.overlap_scenarios = {}
    with pytest.raises(KeyError, match="base_overlap"):
        fresh.net_total_market_2024()
