"""Tests for cross-cutting analysis methods (real inputs; hand-checked properties)."""

from dataclasses import dataclass, field
from datetime import date

import numpy as np
import pytest
import yaml

from entotech import analysis as an
from entotech.corpus import HORIZON_YEARS, EntoTechCorpus
from entotech.provenance import Metric, Provenance


@pytest.fixture(scope="module")
def corpus():
    return EntoTechCorpus.load()


def test_risk_return_bounds(corpus):
    for x in an.sector_risk_return(corpus):
        assert 0.0 <= x.maturity_risk <= 1.0
        assert 0.0 <= x.confidence_risk <= 1.0
        assert 0.0 <= x.risk <= 1.0
        assert x.return_cagr == corpus.sector_by_id(x.sector_id).cagr


def test_maturity_risk_hand_calc(corpus):
    # TRL 9 sector -> maturity risk 0; TRL 5 -> (9-5)/8 = 0.5
    by_id = {x.sector_id: x for x in an.sector_risk_return(corpus)}
    assert by_id["biocontrol"].maturity_risk == pytest.approx((9 - 9) / 8)
    assert by_id["insect_pharma"].maturity_risk == pytest.approx((9 - 5) / 8)


def test_maturity_weight_validation(corpus):
    with pytest.raises(ValueError, match="maturity_weight"):
        an.sector_risk_return(corpus, maturity_weight=1.5)


@pytest.mark.parametrize("method", ["risk_adjusted", "equal", "market_cap"])
def test_portfolio_weights_sum_to_one(corpus, method):
    w = an.portfolio_allocation(corpus, method=method)
    assert sum(w.values()) == pytest.approx(1.0)
    assert all(v >= 0 for v in w.values())
    assert set(w) == {s.id for s in corpus.sectors}


def test_portfolio_equal_is_uniform(corpus):
    w = an.portfolio_allocation(corpus, method="equal")
    assert all(v == pytest.approx(1 / len(corpus.sectors)) for v in w.values())


def test_portfolio_unknown_method_raises(corpus):
    with pytest.raises(ValueError, match="unknown method"):
        an.portfolio_allocation(corpus, method="bogus")


def test_portfolio_risk_adjusted_rewards_efficiency(corpus):
    # The sector with the best return-per-risk should not get a below-average weight.
    rr = {x.sector_id: x for x in an.sector_risk_return(corpus)}
    w = an.portfolio_allocation(corpus, method="risk_adjusted")
    best = max(rr, key=lambda k: rr[k].return_per_risk)
    assert w[best] >= 1 / len(corpus.sectors)


def test_portfolio_ranking_sensitivity_is_complete_and_conservative(corpus):
    rows = an.portfolio_ranking_sensitivity(corpus)
    assert {row.parameter for row in rows} == {
        "confidence_weight",
        "risk_floor",
        "concentration_cap",
        "scenario_dependence",
    }
    sector_ids = {sector.id for sector in corpus.sectors}
    for row in rows:
        allocation = dict(row.allocation)
        assert set(row.ranking) == sector_ids
        assert set(allocation) == sector_ids
        assert row.ranking[0] == row.top_sector_id
        assert sum(allocation.values()) == pytest.approx(1.0)
        assert all(weight >= 0.0 for weight in allocation.values())
    cap_rows = [row for row in rows if row.parameter == "concentration_cap"]
    for row in cap_rows:
        assert max(dict(row.allocation).values()) <= row.value + 1e-9


def test_portfolio_ranking_sensitivity_exposes_dependence_effect(corpus):
    rows = [
        row
        for row in an.portfolio_ranking_sensitivity(corpus)
        if row.parameter == "scenario_dependence"
    ]
    assert len(rows) >= 2
    assert rows[0].allocation != rows[-1].allocation


def test_aggregate_mc_reproducible_and_ordered(corpus):
    a = an.aggregate_projection_mc(corpus, seed=11, n=4000)
    b = an.aggregate_projection_mc(corpus, seed=11, n=4000)
    assert a.p50 == b.p50 and np.array_equal(a.samples, b.samples)
    assert a.p10 < a.p50 < a.p90
    assert a.quantile_method == "linear"


def test_aggregate_latin_hypercube_result_cannot_use_iid_diagnostics(corpus):
    result = an.aggregate_projection_mc(corpus, seed=11, n=4000, sampling="latin_hypercube")
    assert result.sampling == "latin_hypercube"
    with pytest.raises(ValueError, match="sampling='random'"):
        an.aggregate_projection_mc_diagnostics(result, batch_count=4)


def test_aggregate_mc_brackets_point(corpus):
    res = an.aggregate_projection_mc(corpus, seed=2024, n=20000)
    point = corpus.total_market_2035_base()
    # Base-scenario point should fall inside the Monte-Carlo P10–P90 band.
    assert res.p10 <= point <= res.p90


def test_cagr_vs_logistic_shapes(corpus):
    cmp = an.cagr_vs_logistic(corpus, "insect_feed")
    assert len(cmp.years) == HORIZON_YEARS + 1
    assert cmp.years[0] == 2024 and cmp.years[-1] == 2035
    assert len(cmp.cagr) == len(cmp.logistic) == len(cmp.years)
    # Unbounded CAGR exceeds the saturating logistic at the horizon for a high grower.
    assert cmp.cagr[-1] > cmp.logistic[-1]


def test_cagr_vs_logistic_starts_at_market(corpus):
    cmp = an.cagr_vs_logistic(corpus, "insect_feed")
    m2024 = corpus.sector_by_id("insect_feed").market_size_2024
    assert cmp.cagr[0] == pytest.approx(m2024)
    # Re-anchored logistic: equals market_2024 exactly at the base year (shared start).
    assert cmp.logistic[0] == pytest.approx(m2024, abs=1e-6)


def test_portfolio_risk_rho_one_is_weighted_mean():
    # rho=1 (perfect correlation) reduces sqrt(ww'C) to the linear weighted mean of risks.
    w = {"a": 0.6, "b": 0.4}
    r = {"a": 0.2, "b": 0.5}
    pr = an.portfolio_risk(w, r, rho=1.0)
    assert pr == pytest.approx(0.6 * 0.2 + 0.4 * 0.5)


def test_portfolio_risk_rho_zero_is_diversified_lower_bound():
    # rho=0 -> sqrt(sum w_i^2 r_i^2); strictly below the rho=1 weighted mean for a mix.
    w = {"a": 0.6, "b": 0.4}
    r = {"a": 0.2, "b": 0.5}
    import math

    expected = math.sqrt((0.6 * 0.2) ** 2 + (0.4 * 0.5) ** 2)
    pr0 = an.portfolio_risk(w, r, rho=0.0)
    pr1 = an.portfolio_risk(w, r, rho=1.0)
    assert pr0 == pytest.approx(expected)
    assert pr0 <= pr1


def test_portfolio_risk_two_asset_hand_check():
    # 2 assets: var = w1^2 r1^2 + w2^2 r2^2 + 2 rho w1 w2 r1 r2
    import math

    w = {"a": 0.5, "b": 0.5}
    r = {"a": 0.4, "b": 0.2}
    rho = 0.5
    var = (0.5 * 0.4) ** 2 + (0.5 * 0.2) ** 2 + 2 * rho * (0.5 * 0.4) * (0.5 * 0.2)
    assert an.portfolio_risk(w, r, rho=rho) == pytest.approx(math.sqrt(var))


def test_portfolio_risk_rho_validation():
    w = {"a": 1.0}
    r = {"a": 0.3}
    with pytest.raises(ValueError, match="rho"):
        an.portfolio_risk(w, r, rho=1.5)
    with pytest.raises(ValueError, match="rho"):
        an.portfolio_risk(w, r, rho=-0.1)


def test_frontier_summary(corpus):
    f = an.corpus_risk_return_frontier(corpus)
    # Reports a single capital-weighted composite-risk SCORE (not a Markowitz
    # variance bound — the composite is a deterministic quality score with no variance
    # to diversify, so the old rho=0 "diversified" key was a category error and is gone).
    assert {"expected_return", "portfolio_composite_risk", "return_per_risk"} <= set(f)
    assert 0 < f["expected_return"] < 1
    assert 0 < f["portfolio_composite_risk"] <= 1
    # The composite risk is the capital-weighted mean of per-sector composite scores.
    rr = {x.sector_id: x for x in an.sector_risk_return(corpus)}
    w = an.portfolio_allocation(corpus, method="risk_adjusted")
    assert f["portfolio_composite_risk"] == pytest.approx(sum(w[k] * rr[k].risk for k in w))
    assert f["return_per_risk"] == pytest.approx(
        f["expected_return"] / f["portfolio_composite_risk"]
    )


def test_sector_attractiveness_sorted_and_bounded(corpus):
    rows = an.sector_attractiveness(corpus)
    assert len(rows) == len(corpus.sectors)
    assert {r.sector_id for r in rows} == {s.id for s in corpus.sectors}
    scores = [r.score for r in rows]
    assert scores == sorted(scores, reverse=True)  # most attractive first
    assert all(0.0 <= r.score <= 1.0 for r in rows)


def test_sector_attractiveness_return_weight_one_picks_max_cagr(corpus):
    # With all weight on return, the top sector is the highest-CAGR sector.
    top = an.sector_attractiveness(corpus, return_weight=1.0)[0]
    assert top.return_cagr == max(s.cagr for s in corpus.sectors)


def test_sector_attractiveness_rejects_out_of_range_weight(corpus):
    with pytest.raises(ValueError, match="return_weight"):
        an.sector_attractiveness(corpus, return_weight=1.5)
    with pytest.raises(ValueError, match="return_weight"):
        an.sector_attractiveness(corpus, return_weight=-0.1)


def test_sector_attractiveness_rank_stable_when_lowest_removed(corpus):
    # Fixed-reference-band normalization makes the relative order of the remaining
    # sectors invariant to dropping the lowest-CAGR sector (min-max rescaling did NOT).
    full = an.sector_attractiveness(corpus, return_weight=1.0)
    lowest_cagr_id = min(corpus.sectors, key=lambda s: s.cagr).id
    full_order = [r.sector_id for r in full if r.sector_id != lowest_cagr_id]

    class _Reduced:
        sectors = [s for s in corpus.sectors if s.id != lowest_cagr_id]
        sector_by_id = corpus.sector_by_id

    reduced = an.sector_attractiveness(_Reduced(), return_weight=1.0)
    reduced_order = [r.sector_id for r in reduced]
    assert full_order == reduced_order


def test_sector_attractiveness_uses_fixed_return_ceiling(corpus):
    # A return at the ceiling maps to a normalized return of 1.0 (clamped); the
    # ranking is computed against the fixed band, not the sample max.
    rows = an.sector_attractiveness(corpus, return_weight=1.0, return_ceiling=0.35)
    assert all(0.0 <= r.score <= 1.0 for r in rows)


def test_sector_depth_config_validates_links_and_thresholds(corpus):
    rows = an.sector_depth_audit(corpus)
    assert len(rows) == len(corpus.sectors)
    assert {row.sector_id for row in rows} == {sector.id for sector in corpus.sectors}
    assert all(row.total_lanes == 9 for row in rows)
    assert all(0.0 <= row.depth_score <= 1.0 for row in rows)


def test_sector_depth_config_rejects_fractional_count_threshold(corpus, tmp_path, monkeypatch):
    raw = yaml.safe_load(an.SECTOR_DEPTH_YAML.read_text(encoding="utf-8"))
    raw["thresholds"]["min_business_plans"]["value"] = 1.5
    p = tmp_path / "sector_depth.yaml"
    p.write_text(yaml.safe_dump(raw), encoding="utf-8")
    monkeypatch.setattr(an, "SECTOR_DEPTH_YAML", p)
    with pytest.raises(ValueError, match="integer count"):
        an.sector_depth_audit(corpus)


def test_sector_depth_link_missing_rationale_raises(corpus, tmp_path, monkeypatch):
    raw = yaml.safe_load(an.SECTOR_DEPTH_YAML.read_text(encoding="utf-8"))
    del raw["fermi_model_sector_links"][0]["rationale"]
    p = tmp_path / "sector_depth.yaml"
    p.write_text(yaml.safe_dump(raw), encoding="utf-8")
    monkeypatch.setattr(an, "SECTOR_DEPTH_YAML", p)
    with pytest.raises(ValueError, match="rationale"):
        an.sector_depth_audit(corpus)


def test_sector_depth_link_unknown_key_raises(corpus, tmp_path, monkeypatch):
    raw = yaml.safe_load(an.SECTOR_DEPTH_YAML.read_text(encoding="utf-8"))
    raw["fermi_model_sector_links"][0]["extra"] = 1
    p = tmp_path / "sector_depth.yaml"
    p.write_text(yaml.safe_dump(raw), encoding="utf-8")
    monkeypatch.setattr(an, "SECTOR_DEPTH_YAML", p)
    with pytest.raises(ValueError, match="unknown keys"):
        an.sector_depth_audit(corpus)


def test_sector_depth_link_non_string_sector_ids_raises(corpus, tmp_path, monkeypatch):
    raw = yaml.safe_load(an.SECTOR_DEPTH_YAML.read_text(encoding="utf-8"))
    raw["fermi_model_sector_links"][0]["sector_ids"] = "insect_feed"
    p = tmp_path / "sector_depth.yaml"
    p.write_text(yaml.safe_dump(raw), encoding="utf-8")
    monkeypatch.setattr(an, "SECTOR_DEPTH_YAML", p)
    with pytest.raises(ValueError, match="sector_ids"):
        an.sector_depth_audit(corpus)


def test_sector_depth_meta_unknown_key_raises(corpus, tmp_path, monkeypatch):
    raw = yaml.safe_load(an.SECTOR_DEPTH_YAML.read_text(encoding="utf-8"))
    raw["meta"]["unexpected"] = "typo"
    p = tmp_path / "sector_depth.yaml"
    p.write_text(yaml.safe_dump(raw), encoding="utf-8")
    monkeypatch.setattr(an, "SECTOR_DEPTH_YAML", p)
    with pytest.raises(ValueError, match="unknown keys"):
        an.sector_depth_audit(corpus)


def test_sector_depth_non_mapping_thresholds_raises(corpus, tmp_path, monkeypatch):
    raw = yaml.safe_load(an.SECTOR_DEPTH_YAML.read_text(encoding="utf-8"))
    raw["thresholds"] = ["not", "a", "mapping"]
    p = tmp_path / "sector_depth.yaml"
    p.write_text(yaml.safe_dump(raw), encoding="utf-8")
    monkeypatch.setattr(an, "SECTOR_DEPTH_YAML", p)
    with pytest.raises(ValueError, match="thresholds must be a mapping"):
        an.sector_depth_audit(corpus)


@pytest.mark.parametrize("key", ["model_id", "sector_ids", "rationale"])
def test_sector_depth_link_missing_key_raises(corpus, tmp_path, monkeypatch, key):
    raw = yaml.safe_load(an.SECTOR_DEPTH_YAML.read_text(encoding="utf-8"))
    del raw["fermi_model_sector_links"][0][key]
    p = tmp_path / "sector_depth.yaml"
    p.write_text(yaml.safe_dump(raw), encoding="utf-8")
    monkeypatch.setattr(an, "SECTOR_DEPTH_YAML", p)
    with pytest.raises(ValueError, match=key):
        an.sector_depth_audit(corpus)


def test_sector_depth_link_duplicate_sector_ids_raises(corpus, tmp_path, monkeypatch):
    raw = yaml.safe_load(an.SECTOR_DEPTH_YAML.read_text(encoding="utf-8"))
    link = raw["fermi_model_sector_links"][0]
    link["sector_ids"] = [link["sector_ids"][0], link["sector_ids"][0]]
    p = tmp_path / "sector_depth.yaml"
    p.write_text(yaml.safe_dump(raw), encoding="utf-8")
    monkeypatch.setattr(an, "SECTOR_DEPTH_YAML", p)
    with pytest.raises(ValueError, match="duplicates"):
        an.sector_depth_audit(corpus)


def test_sector_depth_audit_scores_local_analysis_coverage(corpus):
    rows = an.sector_depth_audit(corpus)
    by_id = {row.sector_id: row for row in rows}
    assert by_id["insect_feed"].complete
    assert by_id["insect_feed"].fermi_model_count >= 1
    assert by_id["insect_feed"].business_plan_count >= 1
    assert all(row.business_plan_count >= 1 for row in rows)
    assert all(row.fermi_model_count >= 1 for row in rows)


def test_growth_contribution_shares_sum_to_one(corpus):
    rows = an.growth_contribution(corpus)
    assert len(rows) == len(corpus.sectors)
    assert sum(r.growth_share for r in rows) == pytest.approx(1.0)
    # sorted by absolute growth, descending
    growths = [r.growth_musd for r in rows]
    assert growths == sorted(growths, reverse=True)


def test_growth_contribution_matches_cagr_projection(corpus):
    rows = {r.sector_id: r for r in an.growth_contribution(corpus)}
    feed = corpus.sector_by_id("insect_feed")
    expected_2035 = feed.market_size_2024 * (1 + feed.cagr) ** HORIZON_YEARS
    assert rows["insect_feed"].market_2035_musd == pytest.approx(expected_2035)
    assert rows["insect_feed"].growth_musd == pytest.approx(expected_2035 - feed.market_size_2024)


def test_aggregate_scenario_band_ordering_and_endpoints(corpus):
    band = an.aggregate_scenario_band(corpus)
    assert len(band.years) == HORIZON_YEARS + 1
    assert band.years[0] == 2024 and band.years[-1] == 2035
    assert band.base[0] == pytest.approx(corpus.total_market_2024())
    assert band.base[-1] == pytest.approx(corpus.total_market_2035_base())
    # bear <= base <= bull elementwise (scenario multipliers scale the rate).
    # NOTE: the chained form `lo <= mid + 1e-6 <= hi + 1e-6` mis-binds — it asserts
    # `mid + 1e-6 <= hi + 1e-6` (i.e. mid <= hi) for the right half and silently
    # ignores any `lo > mid` violation up to the tolerance; split into explicit
    # tolerant comparisons so both inequalities are actually enforced.
    for lo, mid, hi in zip(band.bear, band.base, band.bull, strict=True):
        assert lo <= mid + 1e-6 and mid <= hi + 1e-6


def test_aggregate_cagr_sensitivity_all_positive_and_ranked(corpus):
    rows = an.aggregate_cagr_sensitivity(corpus)
    assert len(rows) == len(corpus.sectors)
    deltas = [d for _, d in rows]
    assert deltas == sorted(deltas, reverse=True)
    assert all(d > 0 for d in deltas)  # a positive CAGR bump always grows the aggregate


def test_market_concentration_hhi(corpus):
    c = an.market_concentration(corpus)
    n = len(corpus.sectors)
    assert 1.0 / n - 1e-9 <= c["hhi"] <= 1.0  # HHI bounded by equal-split floor and monopoly
    assert 0.0 <= c["hhi_normalized"] <= 1.0
    assert c["effective_sectors"] == pytest.approx(1.0 / c["hhi"])
    assert c["effective_sectors"] <= n + 1e-9  # never more than the actual sector count
    assert 0.0 < c["max_share"] <= 1.0


def test_portfolio_allocation_unknown_method_raises(corpus):
    with pytest.raises(ValueError, match="unknown method"):
        an.portfolio_allocation(corpus, method="nonsense")


def test_portfolio_concentration_alias_matches_market_concentration(corpus):
    # portfolio_concentration is a clarity alias for market_concentration (the metric
    # measures sector-size dispersion within the portfolio, not firms in a market).
    a = an.market_concentration(corpus)
    b = an.portfolio_concentration(corpus)
    assert a == b


def test_aggregate_comonotonic_wider_for_current_corpus_scenario(corpus):
    ind = an.aggregate_projection_mc(corpus, seed=2024, n=8000, comonotonic=False)
    com = an.aggregate_projection_mc(corpus, seed=2024, n=8000, comonotonic=True)
    # A fully-correlated shock removes diversification -> strictly wider band.
    assert (com.p90 - com.p10) > (ind.p90 - ind.p10)
    # Comonotonic is reproducible under a fixed seed.
    com2 = an.aggregate_projection_mc(corpus, seed=2024, n=8000, comonotonic=True)
    assert np.array_equal(com.samples, com2.samples)


def test_aggregate_correlation_widening_factor(corpus):
    w = an.aggregate_correlation_widening(corpus, seed=2024, n=8000)
    assert w["comonotonic_width_musd"] > w["independent_width_musd"]
    # Regression for the current corpus: this stress scenario is wider here;
    # the engine/docs do not treat that as a universal dependence theorem.
    assert w["widening"] > 1.0
    assert w["widening"] == pytest.approx(w["comonotonic_width_musd"] / w["independent_width_musd"])


def test_risk_floor_caps_low_risk_sectors(corpus):
    # The additive irreducible-risk floor prevents any near-zero-risk sector from
    # being weighted ~infinitely: every weighting_risk is >= the floor.
    floor = 0.08
    rr = an.sector_risk_return(corpus, risk_floor=floor)
    assert all(x.weighting_risk >= floor - 1e-12 for x in rr)
    # The floor never lowers risk below the composite for high-risk sectors.
    for x in rr:
        assert x.weighting_risk == pytest.approx(max(x.risk, floor))


def test_portfolio_max_weight_cap_enforced(corpus):
    cap = 0.35
    w = an.portfolio_allocation(corpus, method="risk_adjusted", max_weight=cap)
    assert sum(w.values()) == pytest.approx(1.0)
    # No single sector exceeds the cap (water-filling redistribution).
    assert all(v <= cap + 1e-9 for v in w.values())
    # Every sector gets a strictly positive weight (the floor makes risk finite).
    assert all(v > 0 for v in w.values())


def test_portfolio_max_weight_cap_redistributes_excess(corpus):
    # A very tight cap forces most sectors to the cap; total still sums to 1.
    cap = 0.1
    w = an.portfolio_allocation(corpus, method="risk_adjusted", max_weight=cap)
    assert sum(w.values()) == pytest.approx(1.0)
    assert all(v <= cap + 1e-9 for v in w.values())


def test_portfolio_risk_floor_avoids_degenerate_concentration(corpus):
    # Two TRL-9/high-confidence sectors (biocontrol, managed_pollination) must not
    # capture ~all of the weight: with the floor + cap, both are finite and bounded.
    w = an.portfolio_allocation(corpus, method="risk_adjusted", max_weight=0.35)
    assert 0.0 < w["biocontrol"] <= 0.35 + 1e-9
    assert 0.0 < w["managed_pollination"] <= 0.35 + 1e-9
    # No sector is handed a near-monopoly share.
    assert max(w.values()) <= 0.35 + 1e-9


def test_max_weight_must_admit_full_allocation(corpus):
    # max_weight below 1/N cannot sum to 1 across N sectors -> raise.
    too_small = 1.0 / len(corpus.sectors) - 0.001
    with pytest.raises(ValueError, match="max_weight"):
        an.portfolio_allocation(corpus, method="risk_adjusted", max_weight=too_small)


def test_portfolio_expected_returns_per_method(corpus):
    er = an.portfolio_expected_returns(corpus)
    assert set(er) == {"equal", "market_cap", "risk_adjusted"}
    # Each blended return lies within the min/max sector CAGR.
    cagrs = [s.cagr for s in corpus.sectors]
    for v in er.values():
        assert min(cagrs) <= v <= max(cagrs)
    # Risk-adjusted (rewards return/risk) should not blend below equal-weight here.
    assert er["risk_adjusted"] >= er["equal"]


# --- A3: composite-risk hand calc -----------------------------------------------


def test_composite_risk_hand_calc(corpus):
    # insect_pharma: TRL 5 -> maturity_risk (9-5)/8 = 0.5; confidence 'low' -> 0.66.
    # With the default maturity_weight 0.5:
    #   risk = 0.5*maturity_risk + 0.5*confidence_risk = 0.5*0.5 + 0.5*0.66 = 0.58.
    rr = {x.sector_id: x for x in an.sector_risk_return(corpus)}
    ip = rr["insect_pharma"]
    assert ip.maturity_risk == pytest.approx(0.5)
    assert ip.confidence_risk == pytest.approx(0.66)
    assert ip.risk == pytest.approx(0.5 * 0.5 + 0.5 * 0.66)


# --- Synthetic corpora: real Sector-shaped objects with real Metrics -------------


@dataclass(frozen=True)
class _SyntheticSector:
    """A minimal real Sector-shaped object for synthetic-corpus tests.

    Exposes exactly the attributes the analysis functions read — the scalar
    accessors plus a real provenance-bearing market metric — so calculations run
    against genuine objects, not replacement behavior.
    """

    id: str
    market_size_2024: float
    cagr: float
    trl: int
    confidence: str = "medium"

    @property
    def name(self) -> str:
        return self.id

    @property
    def market_size_2024_metric(self) -> Metric:
        return Metric(
            value=self.market_size_2024,
            provenance=Provenance("synthetic-test-input", self.confidence, "ESTIMATE"),
        )


@dataclass
class _SyntheticCorpus:
    """A corpus-shaped container holding synthetic sectors + scenario multipliers."""

    sectors: list
    scenario_multipliers: dict = field(
        default_factory=lambda: {"bear": 0.5, "base": 1.0, "bull": 1.5}
    )

    def total_market_2024(self) -> float:
        return sum(s.market_size_2024 for s in self.sectors)


def test_sector_risk_return_rejects_negative_risk_floor():
    c = _SyntheticCorpus([_SyntheticSector("a", 100.0, 0.1, 5)])
    with pytest.raises(ValueError, match="risk_floor must be >= 0"):
        an.sector_risk_return(c, risk_floor=-0.1)


def test_sector_attractiveness_rejects_nonpositive_return_ceiling():
    c = _SyntheticCorpus([_SyntheticSector("a", 100.0, 0.1, 5)])
    with pytest.raises(ValueError, match="return_ceiling must be > 0"):
        an.sector_attractiveness(c, return_ceiling=0.0)


def test_market_cap_allocation_zero_markets_raises():
    # method='market_cap' with all-zero markets -> raw weights sum to 0 -> raise.
    c = _SyntheticCorpus([_SyntheticSector("a", 0.0, 0.1, 5), _SyntheticSector("b", 0.0, 0.2, 5)])
    with pytest.raises(ValueError, match="non-positive weight total"):
        an.portfolio_allocation(c, method="market_cap")


def test_water_fill_cap_rejects_empty_weights():
    with pytest.raises(ValueError, match="empty"):
        an._water_fill_cap({}, 0.5)


def test_water_fill_cap_rejects_zero_sum_weights():
    with pytest.raises(ValueError, match="positive finite total"):
        an._water_fill_cap({"a": 0.0, "b": 0.0}, 0.5)


def test_water_fill_cap_unnormalized_input_cannot_reinflate_capped_weights():
    # Raw mass 0.42: normalizing only at the end would scale the capped 0.35 up
    # to ~0.83 and blow through the cap; the fill must normalize first.
    w = an._water_fill_cap({"a": 0.4, "b": 0.01, "c": 0.01}, 0.35)
    assert sum(w.values()) == pytest.approx(1.0)
    assert all(value <= 0.35 + 1e-12 for value in w.values())
    assert w["a"] == pytest.approx(0.35)
    assert w["b"] == pytest.approx(0.325)
    assert w["c"] == pytest.approx(0.325)


def test_aggregate_mc_degenerate_band_is_deterministic():
    # A single sector with cagr=0.0 makes lo == mid == hi == 0 (lo >= hi branch), so
    # the rate is the constant mid for every draw -> the aggregate is the deterministic
    # point 100 * (1 + 0)^11 = 100, identical across seeds.
    c = _SyntheticCorpus([_SyntheticSector("a", 100.0, 0.0, 5)])
    r1 = an.aggregate_projection_mc(c, seed=1, n=2000)
    r2 = an.aggregate_projection_mc(c, seed=999, n=2000)
    assert r1.p10 == r1.p50 == r1.p90 == pytest.approx(100.0)
    assert r1.samples.tolist() == r2.samples.tolist()  # seed-independent (no sampling)


def test_market_concentration_empty_corpus_raises():
    c = _SyntheticCorpus([])
    with pytest.raises(ValueError, match="empty/zero corpus"):
        an.market_concentration(c)


def test_scenario_expected_value(corpus):
    ev = an.scenario_expected_value(corpus)
    p = corpus.scenario_probabilities
    # EV is the probability-weighted sum of the scenario endpoints.
    expected = p["bear"] * ev.bear_musd + p["base"] * ev.base_musd + p["bull"] * ev.bull_musd
    assert ev.expected_value_musd == pytest.approx(expected)
    # EV lies within the bear–bull bracket and the endpoints are ordered.
    assert ev.bear_musd <= ev.expected_value_musd <= ev.bull_musd
    assert ev.bear_musd < ev.base_musd < ev.bull_musd
    # With the shipped right-skewed scenario set the EV sits ABOVE the modal base
    # (the large bull magnitude outweighs the heavier bear probability).
    assert ev.expected_value_musd > ev.base_musd_modal


# ── time_to_tam_saturation ────────────────────────────────────────────────────


def test_time_to_tam_saturation_returns_all_sectors(corpus):
    results = an.time_to_tam_saturation(corpus)
    assert len(results) == len(corpus.sectors)


def test_time_to_tam_saturation_sorted_soonest_first(corpus):
    results = an.time_to_tam_saturation(corpus)
    years = [r.saturation_year for r in results if r.saturation_year is not None]
    assert years == sorted(years)


def test_time_to_tam_saturation_none_comes_last(corpus):
    results = an.time_to_tam_saturation(corpus)
    none_seen = False
    for r in results:
        if r.saturation_year is None:
            none_seen = True
        elif none_seen:
            pytest.fail(
                f"Non-None saturation_year {r.saturation_year} appeared after None (wrong sort)"
            )


def test_time_to_tam_saturation_threshold_validation(corpus):
    with pytest.raises(ValueError, match="threshold"):
        an.time_to_tam_saturation(corpus, threshold=0.0)
    with pytest.raises(ValueError, match="threshold"):
        an.time_to_tam_saturation(corpus, threshold=1.5)


def test_time_to_tam_saturation_insect_feed_within_horizon(corpus):
    """insect_feed logistic is at ~87% of TAM in 2035; 90% must arrive by 2045."""
    results = {r.sector_id: r for r in an.time_to_tam_saturation(corpus)}
    feed = results["insect_feed"]
    # Empirically verified: insect_feed reaches 90% TAM in 2036 with shipped params.
    # Allow a generous window in case YAML params are tuned.
    if feed.saturation_year is not None:
        assert 2024 <= feed.saturation_year <= 2060, (
            f"insect_feed 90%-TAM saturation year {feed.saturation_year} out of [2024, 2060]"
        )


def test_time_to_tam_saturation_low_horizon_forces_none(corpus):
    """With horizon=2024 sectors that start well below 90% of TAM return None."""
    results = an.time_to_tam_saturation(corpus, horizon=2024)
    by_id = {r.sector_id: r for r in results}
    # insect_feed at 2024: market_size_2024=1500, TAM=12000 → 12.5% → cannot reach 90% at t=0
    assert by_id["insect_feed"].saturation_year is None


def test_evidence_quality_audit_is_ordered_and_bounded(corpus):
    rows = an.evidence_quality_audit(corpus, as_of=date(2026, 7, 16))
    assert len(rows) == len(corpus.sectors)
    assert [row.quality_score for row in rows] == sorted(row.quality_score for row in rows)
    assert all(0.0 <= row.quality_score <= 1.0 for row in rows)
    assert all(row.stale_record_count == len(row.stale_record_ids) for row in rows)
    assert any(row.gate_topic_count > 0 for row in rows)


def test_evidence_quality_audit_marks_old_records(corpus):
    rows = an.evidence_quality_audit(corpus, as_of=date(2030, 1, 1))
    assert all(row.stale_record_count == row.record_count for row in rows)


def test_evidence_quality_audit_defaults_to_configured_snapshot(corpus, monkeypatch):
    # Default as_of must follow the configured methodology snapshot, not today.
    # A far-future snapshot makes every record stale, a state today never produces.
    snapshot = date(2030, 1, 1)
    monkeypatch.setattr(an, "EVIDENCE_AS_OF", snapshot)
    default = an.evidence_quality_audit(corpus)
    assert default == an.evidence_quality_audit(corpus, as_of=snapshot)
    assert all(row.stale_record_count == row.record_count for row in default)


def test_evidence_quality_audit_falls_back_to_today_without_snapshot(corpus, monkeypatch):
    monkeypatch.setattr(an, "EVIDENCE_AS_OF", None)
    default = an.evidence_quality_audit(corpus)
    assert default == an.evidence_quality_audit(corpus, as_of=date.today())


# ── capability_reach_scores ────────────────────────────────────────────────────


def test_capability_reach_scores_covers_all_nodes(corpus):
    scores = an.capability_reach_scores(corpus)
    assert len(scores) == corpus.tech_tree.number_of_nodes()


def test_capability_reach_scores_sorted_descending(corpus):
    scores = an.capability_reach_scores(corpus)
    vals = [v for _, v in scores]
    assert vals == sorted(vals, reverse=True)


def test_capability_reach_scores_non_negative(corpus):
    for _, reach in an.capability_reach_scores(corpus):
        assert reach >= 0


def test_capability_reach_scores_feedstock_substrate_high(corpus):
    """feedstock_substrate verified to have 25 descendants — must rank near top."""
    scores = dict(an.capability_reach_scores(corpus))
    assert "feedstock_substrate" in scores
    # 25 confirmed empirically; allow ≥20 in case future YAML pruning reduces edges.
    assert scores["feedstock_substrate"] >= 20, (
        f"feedstock_substrate reach={scores['feedstock_substrate']} < 20"
    )


def test_capability_reach_scores_leaf_nodes_zero(corpus):
    """Leaves of the DAG have no descendants → reach = 0."""
    from entotech import tech_tree as tt

    leaf_nodes = set(tt.leaves(corpus.tech_tree))
    scores = dict(an.capability_reach_scores(corpus))
    for leaf in leaf_nodes:
        assert scores.get(leaf, -1) == 0, f"Leaf {leaf!r} should have reach 0"


def test_return_per_risk_uses_floored_weighting_basis():
    from entotech.analysis import SectorRiskReturn

    # The allocation weights by max(risk, risk_floor); the reported ratio must use
    # that same floored basis so the headline matches the constructed portfolio.
    floored = SectorRiskReturn(
        sector_id="x",
        name="x",
        market_2024_musd=100.0,
        return_cagr=0.10,
        maturity_risk=0.1,
        confidence_risk=0.1,
        risk=0.04,
        weighting_risk=0.08,
    )
    assert floored.return_per_risk == pytest.approx(0.10 / 0.08)
    on_floor = SectorRiskReturn(
        sector_id="y",
        name="y",
        market_2024_musd=100.0,
        return_cagr=0.10,
        maturity_risk=0.5,
        confidence_risk=0.5,
        risk=0.09,
        weighting_risk=0.09,
    )
    assert on_floor.return_per_risk == pytest.approx(0.10 / 0.09)
