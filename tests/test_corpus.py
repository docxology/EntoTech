"""Tests for the integrated corpus + cross-reference validation (no mocks)."""

from dataclasses import dataclass

import pandas as pd
import pytest

from entotech import projections as pj
from entotech.corpus import HORIZON_YEARS, EntoTechCorpus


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


def test_evidence_records_loaded(corpus):
    ids = {e.id for e in corpus.evidence_records}
    assert "efsa_insect_food_feed_hazard_frame" in ids
    assert "wmp_wolbachia_deployment_scale_2026" in ids
    assert corpus.evidence_by_topic("vector_control")
    assert corpus.evidence_for_sector("insect_feed")
    assert corpus.evidence_for_capability("mass_rearing")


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
    # net == gross − Σ fractionᵢⱼ·min(mᵢ,mⱼ), recomputed independently from the loaded overlaps.
    by_id = {s.id: s.market_size_2024 for s in corpus.sectors}
    deduction = sum(frac * min(by_id[a], by_id[b]) for a, b, frac in corpus.sector_overlaps)
    assert net == pytest.approx(gross - deduction)


def test_net_total_market_equals_gross_with_no_overlaps():
    # Zeroing the overlaps makes net == gross (the assumption is explicit, not silent).
    fresh = EntoTechCorpus.load()
    fresh.sector_overlaps = []
    assert fresh.net_total_market_2024() == pytest.approx(fresh.total_market_2024())


# --- C1: synthetic net-market with a hand-pinned literal (not a re-derivation) ---


@dataclass(frozen=True)
class _StubSector:
    id: str
    market_size_2024: float


def test_net_total_market_synthetic_hand_pinned():
    # Two sectors at markets 100 and 60 with a single overlap of fraction 0.5.
    # gross = 100 + 60 = 160. deduction = 0.5 * min(100, 60) = 0.5 * 60 = 30.
    # net = 160 - 30 = 130  (the literal is hand-computed, NOT re-derived via min()).
    fresh = EntoTechCorpus.load()
    fresh.sectors = [_StubSector("a", 100.0), _StubSector("b", 60.0)]
    fresh.sector_overlaps = [("a", "b", 0.5)]
    assert fresh.total_market_2024() == pytest.approx(160.0)
    assert fresh.net_total_market_2024() == pytest.approx(130.0)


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


# --- corpus cross-reference validation (real temp YAML, no mocks) ----------------


def _patch_default(monkeypatch, func, path):
    # Repoint a loader's def-time path default to a real temp YAML file. This loads
    # genuine YAML through the real parser/validator — it redirects to real data, it
    # does not fake any behavior.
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
                bear: {cagr_multiplier: 0.5, source: x, confidence: low, tag: MODEL}
                base: {cagr_multiplier: 1.0, source: x, confidence: low, tag: MODEL}
                bull: {cagr_multiplier: 1.4, source: x, confidence: low, tag: MODEL}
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
    # the real temp YAML (real parser, no behavioral mock).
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
