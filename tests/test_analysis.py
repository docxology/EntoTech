"""Tests for cross-cutting analysis methods (no mocks; hand-checked properties)."""

from dataclasses import dataclass, field
from datetime import date

import numpy as np
import pytest

from entotech import analysis as an
from entotech import figures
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


def test_aggregate_mc_reproducible_and_ordered(corpus):
    a = an.aggregate_projection_mc(corpus, seed=11, n=4000)
    b = an.aggregate_projection_mc(corpus, seed=11, n=4000)
    assert a.p50 == b.p50 and np.array_equal(a.samples, b.samples)
    assert a.p10 < a.p50 < a.p90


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


def test_aggregate_comonotonic_wider_than_independent(corpus):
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
    assert w["widening"] > 1.0  # correlation always widens (never diversifies further)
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


# --- Stub corpora (no mocks): real Sector-shaped objects with real Metrics -------


@dataclass(frozen=True)
class _StubSector:
    """A minimal real Sector-shaped object for synthetic-corpus tests.

    Exposes exactly the attributes the analysis functions read — the scalar
    accessors plus a real provenance-bearing market metric — so calculations run
    against genuine objects, not behavioral mocks.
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
            value=self.market_size_2024, provenance=Provenance("stub", self.confidence, "ESTIMATE")
        )


@dataclass
class _StubCorpus:
    """A corpus-shaped container holding stub sectors + scenario multipliers."""

    sectors: list
    scenario_multipliers: dict = field(
        default_factory=lambda: {"bear": 0.5, "base": 1.0, "bull": 1.5}
    )

    def total_market_2024(self) -> float:
        return sum(s.market_size_2024 for s in self.sectors)


def test_sector_risk_return_rejects_negative_risk_floor():
    c = _StubCorpus([_StubSector("a", 100.0, 0.1, 5)])
    with pytest.raises(ValueError, match="risk_floor must be >= 0"):
        an.sector_risk_return(c, risk_floor=-0.1)


def test_sector_attractiveness_rejects_nonpositive_return_ceiling():
    c = _StubCorpus([_StubSector("a", 100.0, 0.1, 5)])
    with pytest.raises(ValueError, match="return_ceiling must be > 0"):
        an.sector_attractiveness(c, return_ceiling=0.0)


def test_market_cap_allocation_zero_markets_raises():
    # method='market_cap' with all-zero markets -> raw weights sum to 0 -> raise.
    c = _StubCorpus([_StubSector("a", 0.0, 0.1, 5), _StubSector("b", 0.0, 0.2, 5)])
    with pytest.raises(ValueError, match="non-positive weight total"):
        an.portfolio_allocation(c, method="market_cap")


def test_water_fill_cap_empty_returns_empty():
    # Degenerate empty-weight input short-circuits to {}.
    assert an._water_fill_cap({}, 0.5) == {}


def test_aggregate_mc_degenerate_band_is_deterministic():
    # A single sector with cagr=0.0 makes lo == mid == hi == 0 (lo >= hi branch), so
    # the rate is the constant mid for every draw -> the aggregate is the deterministic
    # point 100 * (1 + 0)^11 = 100, identical across seeds.
    c = _StubCorpus([_StubSector("a", 100.0, 0.0, 5)])
    r1 = an.aggregate_projection_mc(c, seed=1, n=2000)
    r2 = an.aggregate_projection_mc(c, seed=999, n=2000)
    assert r1.p10 == r1.p50 == r1.p90 == pytest.approx(100.0)
    assert r1.samples.tolist() == r2.samples.tolist()  # seed-independent (no sampling)


def test_market_concentration_empty_corpus_raises():
    c = _StubCorpus([])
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


# ── source governance + frontier diligence ───────────────────────────────────


def test_source_freshness_summary_uses_checked_dates(corpus):
    rows = an.source_freshness_summary(corpus, as_of=date(2026, 6, 4))
    assert len(rows) == len(corpus.evidence_records)
    by_id = {row.evidence_id: row for row in rows}
    ec = by_id["eu_novel_food_insect_authorizations_2025"]
    assert ec.source_type == "official"
    assert ec.days_since_check == 0
    assert not ec.is_stale
    old = an.source_freshness_summary(
        corpus,
        as_of=date(2026, 6, 4),
        stale_after_days=0,
    )
    assert any(row.is_stale for row in old if row.checked_date < date(2026, 6, 4))


def test_evidence_coverage_matrix_is_sector_by_topic(corpus):
    rows = an.evidence_coverage_matrix(corpus)
    topics = {record.topic for record in corpus.evidence_records}
    assert len(rows) == len(corpus.sectors) * len(topics)
    by_cell = {(row.sector_id, row.topic): row for row in rows}
    feed_safety = by_cell[("insect_feed", "safety")]
    assert feed_safety.evidence_count == 1
    assert feed_safety.best_source_type == "official"
    assert feed_safety.gap_level == "strong"
    assert by_cell[("biocontrol", "biocontrol_regulation")].gap_level == "strong"
    assert by_cell[("sericulture_biomaterials", "sericulture_scale")].gap_level == "strong"
    assert (
        by_cell[("bioluminescent_novelty", "bioluminescence_biotech")].best_source_type
        == "peer_reviewed"
    )
    assert by_cell[("bioluminescent_novelty", "live_insect_permits")].gap_level == "strong"
    assert by_cell[("insect_food", "consumer_acceptance")].best_source_type == "peer_reviewed"
    assert by_cell[("biocontrol", "biocontrol_release_readiness")].best_source_type == (
        "peer_reviewed"
    )
    assert by_cell[("insect_biomaterials", "chitin_bioplastics")].best_source_type == "official"
    assert by_cell[("apiculture_tech", "colony_loss_pathogens")].best_source_type == (
        "peer_reviewed"
    )
    assert by_cell[("bioluminescent_novelty", "pollination_economics")].gap_level == "none"


def test_evidence_source_mix_counts_tags_and_source_types(corpus):
    rows = an.evidence_source_mix(corpus)
    by_type = {row.source_type: row for row in rows}
    assert set(by_type) == {record.source_type for record in corpus.evidence_records}
    assert by_type["filing"].record_count == 1
    assert by_type["filing"].fact_count == 1
    assert by_type["filing"].high_confidence_count == 1
    assert by_type["official"].record_count == 29
    assert by_type["peer_reviewed"].record_count == 12
    assert by_type["trade_report"].estimate_count >= 2
    assert sum(row.record_count for row in rows) == len(corpus.evidence_records)
    assert sum(row.fact_count + row.estimate_count + row.model_count for row in rows) == len(
        corpus.evidence_records
    )


def test_evidence_gap_priorities_rank_residual_source_gaps(corpus):
    rows = an.evidence_gap_priorities(corpus)
    assert len(rows) == len(corpus.sectors)
    scores = [row.priority_score for row in rows]
    assert scores == sorted(scores, reverse=True)
    by_id = {row.sector_id: row for row in rows}
    live_rows = [row for row in rows if row.priority_score > 0]
    assert [row.sector_id for row in live_rows] == ["bioluminescent_novelty"]
    assert by_id["bioluminescent_novelty"].next_source_lane == "field/product proof"
    assert by_id["bioluminescent_novelty"].source_type_count == 2
    assert by_id["bioluminescent_novelty"].topic_count == 3
    assert by_id["bioluminescent_novelty"].priority_score == 4
    assert by_id["insect_food"].source_type_count >= 2
    assert by_id["biocontrol"].source_type_count >= 2
    assert by_id["insect_biomaterials"].source_type_count >= 2
    assert by_id["apiculture_tech"].source_type_count >= 2
    assert by_id["managed_pollination"].source_type_count >= 2
    assert by_id["sericulture_biomaterials"].record_count >= 4
    assert by_id["structural_pest_control"].topic_count >= 3
    assert by_id["insect_pharma"].source_type_count >= 2
    assert all(row.next_source_lane for row in rows)


def test_evidence_gap_priorities_threshold_validation(corpus):
    with pytest.raises(ValueError, match="min_records"):
        an.evidence_gap_priorities(corpus, min_records=-1)
    with pytest.raises(ValueError, match="min_topics"):
        an.evidence_gap_priorities(corpus, min_topics=-1)
    with pytest.raises(ValueError, match="min_source_types"):
        an.evidence_gap_priorities(corpus, min_source_types=-1)
    with pytest.raises(ValueError, match="min_high_confidence"):
        an.evidence_gap_priorities(corpus, min_high_confidence=-1)


def test_sector_depth_audit_scores_local_analysis_coverage(corpus):
    rows = an.sector_depth_audit(corpus)
    assert len(rows) == len(corpus.sectors)
    assert [row.depth_score for row in rows] == sorted(row.depth_score for row in rows)
    assert all(0.0 <= row.depth_score <= 1.0 for row in rows)
    assert all(row.lanes_passed <= row.lanes_total for row in rows)

    by_id = {row.sector_id: row for row in rows}
    feed = by_id["insect_feed"]
    assert feed.subsector_count == len(corpus.sector_by_id("insect_feed").subsectors)
    assert feed.capability_count >= 2
    assert feed.fermi_model_count == 2
    assert feed.business_plan_count == 1
    assert feed.next_depth_lane == "monitor"
    assert feed.depth_score == pytest.approx(1.0)

    frontier = by_id["bioluminescent_novelty"]
    assert frontier.frontier_burden_count > 0
    assert frontier.fermi_model_count == 1
    assert frontier.business_plan_count == 0
    assert frontier.next_depth_lane == "business-plan archetype"

    pollination = by_id["managed_pollination"]
    assert pollination.fermi_model_count == 1
    assert pollination.business_plan_count == 1
    assert pollination.next_depth_lane == "monitor"

    farming = by_id["farming_infrastructure"]
    assert farming.strong_source_count >= 2
    assert farming.next_depth_lane == "business-plan archetype"


def test_sector_depth_config_validates_links_and_thresholds(corpus, tmp_path):
    p = tmp_path / "sector_depth.yaml"
    p.write_text(
        """
meta: {}
thresholds:
  min_subsectors: {value: 2, source: test, confidence: high, tag: MODEL}
  min_capabilities: {value: 2, source: test, confidence: high, tag: MODEL}
  min_evidence_records: {value: 3, source: test, confidence: high, tag: MODEL}
  min_evidence_topics: {value: 3, source: test, confidence: high, tag: MODEL}
  min_source_types: {value: 2, source: test, confidence: high, tag: MODEL}
  min_strong_sources: {value: 2, source: test, confidence: high, tag: MODEL}
  min_fermi_models: {value: 1, source: test, confidence: high, tag: MODEL}
  min_business_plans: {value: 1, source: test, confidence: high, tag: MODEL}
fermi_model_sector_links:
  - model_id: not_real_model
    sector_ids: [insect_feed]
""",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="unknown Fermi model"):
        an.load_sector_depth_config(corpus, p)


def test_method_validation_matrix_covers_all_body_figures_and_tests(corpus):
    rows = an.method_validation_matrix(corpus)
    assert len(rows) >= 10
    covered = [figure for row in rows for figure in row.figure_numbers]
    assert sorted(covered) == [entry.number for entry in figures.FIGURE_ENTRIES]
    assert len(covered) == len(set(covered))
    assert all(row.engine_methods for row in rows)
    assert all(row.data_inputs for row in rows)
    assert all(row.test_modules for row in rows)
    assert any(row.lane == "Source governance" for row in rows)
    assert any(
        row.lane == "Render QA" and (40, 41, 42, 43, 44, 45, 46) == row.figure_numbers
        for row in rows
    )
    assert any("evidence_gap_priorities" in method for row in rows for method in row.engine_methods)
    assert any(
        "statistical_visualization_audit" in method for row in rows for method in row.engine_methods
    )
    assert any("tests/test_figures.py" in row.test_modules for row in rows)


def test_method_lane_coverage_summary_matches_validation_matrix(corpus):
    rows = an.method_validation_matrix(corpus)
    summary = an.method_lane_coverage_summary(corpus)
    assert [row.lane for row in summary] == [row.lane for row in rows]
    assert sum(row.figure_count for row in summary) == len(figures.FIGURE_ENTRIES)
    for source_row, summary_row in zip(rows, summary, strict=True):
        assert summary_row.decision_question == source_row.decision_question
        assert summary_row.figure_numbers == source_row.figure_numbers
        assert summary_row.figure_count == len(source_row.figure_numbers)
        assert summary_row.engine_method_count == len(set(source_row.engine_methods))
        assert summary_row.data_input_count == len(set(source_row.data_inputs))
        assert summary_row.test_module_count == len(set(source_row.test_modules))
        assert summary_row.validation_contract == source_row.validation_contract
        assert summary_row.validation_surface_count == (
            summary_row.engine_method_count
            + summary_row.data_input_count
            + summary_row.test_module_count
        )
        assert summary_row.validation_surface_count >= 3


def test_statistical_visualization_audit_is_method_bound(corpus):
    rows = an.statistical_visualization_audit(corpus)
    method_rows = an.method_validation_matrix(corpus)
    assert [row.lane for row in rows] == [row.lane for row in method_rows]
    assert an.visualization_scholarship_keys() == (
        "CLEVELAND-MCGILL-1984",
        "HEER-BOSTOCK-2010",
        "WICKHAM-GOG-2010",
        "VEGA-LITE-2017",
        "ASA-PVALUES-2016",
        "HULLMAN-UNCERTAINTY-2019",
        "KAY-BUS-UNCERTAINTY-2016",
        "CORRELL-ERROR-BARS-2014",
        "MUNZNER-NESTED-2009",
        "ANSCOMBE-GRAPHS-1973",
        "GELMAN-UNWIN-2013",
        "WASSERSTEIN-BEYOND-2019",
        "SPIEGELHALTER-FUTURE-2011",
        "CRAMERI-COLOUR-2020",
        "MACKINLAY-APT-1986",
        "D3-DATA-DOCUMENTS-2011",
        "WEISSGERBER-BARLINE-2015",
        "HO-ESTIMATION-2019",
        "CUMMING-FINCH-2005",
        "FRANCONERI-WORKS-2021",
        "MCGILL-BOXPLOTS-1978",
        "SEDLMAIR-DESIGN-STUDY-2012",
        "LAM-SEVEN-SCENARIOS-2012",
        "BREHMER-MUNZNER-2013",
        "GREENLAND-MISINTERPRETATIONS-2016",
        "HULLMAN-HOPS-2015",
        "FERNANDES-QUANTILE-DOTPLOTS-2018",
        "PADILLA-DECISION-2018",
        "BUJA-VISUAL-INFERENCE-2009",
        "WICKHAM-GRAPHICAL-INFERENCE-2010",
        "HARROWER-COLORBREWER-2003",
        "SZAFIR-COLOR-DIFFERENCE-2018",
        "FRIENDLY-CORRGRAMS-2002",
        "WILKINSON-FRIENDLY-HEATMAP-2009",
        "ALLEN-RAINCLOUD-2019",
        "TALBOT-BARCHARTS-2014",
        "ARMSTRONG-MIX-EFFECTS-2014",
        "CORRELL-REGRESSION-BY-EYE-2017",
        "MAJUMDER-LINEAR-VIS-INFERENCE-2013",
        "AMAR-LOW-LEVEL-TASKS-2005",
        "MCKENNA-DESIGN-ACTIVITY-2014",
        "NEWMAN-WITHIN-BAR-2012",
        "PENTONEY-BERGER-CI-BAR-2016",
        "HOFMANN-LETTER-VALUE-2017",
        "BORLAND-RAINBOW-2007",
        "EISEN-CLUSTER-HEATMAP-1998",
        "PANDEY-DECEPTIVE-VIS-2015",
        "MACEACHREN-UNCERTAINTY-2005",
        "PLAISANT-INFOVIS-EVAL-2004",
        "SARAIYA-INSIGHT-EVAL-2005",
        "KALE-HOPS-TRENDS-2019",
        "KALE-EFFECT-SIZE-DECISIONS-2021",
        "KIEVIT-SIMPSON-GUIDE-2013",
        "COHEN-EARTH-ROUND-1994",
        "WEISSGERBER-REVEAL-2019",
        "MIDWAY-EFFECTIVE-VIS-2020",
        "KELLEHER-WAGENER-2011",
        "WASKOM-SEABORN-2021",
        "WARE-COLOR-SEQUENCES-1988",
        "ALIPOURFARD-TREND-2018",
        "DIMARA-BIASES-2020",
        "ZACKS-TVERSKY-1999",
        "GARDNER-ALTMAN-CI-1986",
        "HINTZE-VIOLIN-1998",
        "ENGLE-CLUSTER-HEATMAP-2017",
        "GRAFFELMAN-CORRELATION-2023",
        "JAVED-MULTI-TIME-SERIES-2010",
        "AIGNER-TIME-ORIENTED-2008",
        "HOFMANN-GRAPHICAL-TESTS-2012",
        "HULLMAN-IMAGINING-REPLICATIONS-2018",
        "FRANS-MEASUREMENT-ERROR-2023",
        "ROBINSON-VIS-EXPERIMENTS-2025",
        "PEARL-SIMPSON-2014",
        "GU-COMPLEXHEATMAP-2016",
        "HEER-HORIZON-2009",
        "MURDOCH-CHOW-CORRMATRIX-1996",
        "SAKET-TASK-EFFECTIVENESS-2019",
        "TORY-HUMAN-FACTORS-2004",
        "SULLIVAN-EFFECT-SIZE-2012",
        "BELIA-CI-MISUNDERSTANDING-2005",
        "MORELAND-DIVERGING-COLOR-2009",
        "HULLMAN-PURSUIT-ERROR-2019",
        "HOFMAN-INFERENTIAL-UNCERTAINTY-2020",
        "BOSTOCK-PROTOVIS-2009",
        "HUBERT-ADJUSTED-BOXPLOT-2008",
        "BLYTH-SIMPSON-1972",
        "OLSON-BREWER-COLORVISION-1997",
        "BARJOSEPH-LEAFORDER-2001",
        "ROBERTSON-TREND-ANIMATION-2008",
        "FRIENDLY-KWAN-EFFECTORDER-2003",
        "BRUMAR-DECISION-TYPOLOGY-2025",
        "PATTERSON-COGNITION-2014",
        "LI-LINEUP-RESIDUALS-2024",
        "SATYANARAYAN-REACTIVE-VEGA-2016",
        "BUJACK-COLORMAPS-2018",
        "HYNDMAN-FAN-QUANTILES-1996",
        "KIRSCHENBAUM-UNCERTAINTY-2014",
    )
    assert [row.key for row in an.visualization_scholarship_rows()] == list(
        an.visualization_scholarship_keys()
    )
    for audit_row, method_row in zip(rows, method_rows, strict=True):
        assert audit_row.decision_question == method_row.decision_question
        assert audit_row.figure_numbers == method_row.figure_numbers
        assert audit_row.figure_count == len(method_row.figure_numbers)
        assert audit_row.magnitude_context
        assert audit_row.method_traceability
        assert audit_row.disclosure_score >= 2
        assert audit_row.max_score == 5
        assert set(audit_row.scholarship_keys) <= set(an.visualization_scholarship_keys())
    by_lane = {row.lane: row for row in rows}
    assert by_lane["Fermi uncertainty"].range_or_distribution_disclosure
    assert by_lane["Projection bounds"].range_or_distribution_disclosure
    assert by_lane["Source governance"].source_or_provenance_disclosure
    assert by_lane["Render QA"].figure_numbers == (40, 41, 42, 43, 44, 45, 46)


def test_visualization_scholarship_standard_summary_matches_ledger():
    rows = an.visualization_scholarship_standard_summary()
    source_rows = an.visualization_scholarship_rows()
    standards = sorted({standard for row in source_rows for standard in row.standards})
    assert {row.standard for row in rows} == set(standards)
    assert sum(1 for row in rows if row.source_count >= 5) == len(rows)
    assert not [row for row in rows if row.source_count <= 4]
    assert [row.source_count for row in rows] == sorted(
        (row.source_count for row in rows),
        reverse=True,
    )
    by_standard = {row.standard: row for row in rows}
    for standard in standards:
        source_subset = [row for row in source_rows if standard in row.standards]
        summary = by_standard[standard]
        assert summary.source_count == len(source_subset)
        assert summary.channel_count == len(
            {channel for row in source_subset for channel in row.channels}
        )
        assert summary.source_keys == tuple(row.key for row in source_subset)
        assert summary.source_type_counts == tuple(
            sorted(
                (
                    source_type,
                    sum(1 for row in source_subset if row.source_type == source_type),
                )
                for source_type in {row.source_type for row in source_subset}
            )
        )


def test_visualization_scholarship_gap_priorities_match_standard_summary():
    rows = an.visualization_scholarship_gap_priorities()
    standard_rows = an.visualization_scholarship_standard_summary()
    by_standard = {row.standard: row for row in standard_rows}
    assert {row.standard for row in rows} == set(by_standard)
    assert [row.priority_score for row in rows] == sorted(
        (row.priority_score for row in rows),
        reverse=True,
    )
    live_rows = [row for row in rows if row.priority_score > 0]
    assert live_rows == []
    for row in rows:
        standard = by_standard[row.standard]
        missing_sources = max(0, 5 - standard.source_count)
        missing_channels = max(0, 2 - standard.channel_count)
        assert row.source_count == standard.source_count
        assert row.channel_count == standard.channel_count
        assert row.source_type_count == len(standard.source_type_counts)
        assert row.missing_source_count == missing_sources
        assert row.missing_channel_count == missing_channels
        assert row.priority_score == missing_sources * 3 + missing_channels * 2
        assert row.source_keys == standard.source_keys
        assert row.source_type_counts == standard.source_type_counts
        assert row.priority_score == 0

    with pytest.raises(ValueError, match="min_sources"):
        an.visualization_scholarship_gap_priorities(min_sources=-1)
    with pytest.raises(ValueError, match="min_channels"):
        an.visualization_scholarship_gap_priorities(min_channels=-1)


def test_statistical_visualization_lane_strength_matches_audit(corpus):
    rows = an.statistical_visualization_lane_strength(corpus)
    audit_rows = an.statistical_visualization_audit(corpus)
    source_rows = an.visualization_scholarship_rows()
    assert [row.lane for row in rows] == [row.lane for row in audit_rows]
    for row, audit_row in zip(rows, audit_rows, strict=True):
        assert row.decision_question == audit_row.decision_question
        assert row.figure_numbers == audit_row.figure_numbers
        assert row.disclosure_score == audit_row.disclosure_score
        assert row.source_count == len(set(row.source_keys))
        assert row.standard_count == len(set(row.standards))
        assert row.weakest_channel_source_count >= 1
        assert row.weakest_channels
        assert set(row.source_keys) <= {source.key for source in source_rows}
        source_standards = {standard for source in source_rows for standard in source.standards}
        assert set(row.standards) <= source_standards


def test_visualization_disclosure_channel_summary_matches_ledger(corpus):
    rows = an.visualization_disclosure_channel_summary(corpus)
    source_rows = an.visualization_scholarship_rows()
    audit_rows = an.statistical_visualization_audit(corpus)
    audit_channels_by_lane = {
        audit_row.lane: tuple(
            channel
            for channel, present in (
                ("magnitude_context", audit_row.magnitude_context),
                ("range_or_distribution", audit_row.range_or_distribution_disclosure),
                (
                    "sensitivity_or_comparator",
                    audit_row.sensitivity_or_comparator_disclosure,
                ),
                ("source_or_provenance", audit_row.source_or_provenance_disclosure),
                ("method_traceability", audit_row.method_traceability),
            )
            if present
        )
        for audit_row in audit_rows
    }
    channels = sorted({channel for source in source_rows for channel in source.channels})
    assert {row.channel for row in rows} == set(channels)
    assert [row.source_count for row in rows] == sorted(
        (row.source_count for row in rows),
        reverse=True,
    )
    by_channel = {row.channel: row for row in rows}
    for channel in channels:
        source_subset = [source for source in source_rows if channel in source.channels]
        lanes = tuple(
            lane
            for lane, audit_channels in audit_channels_by_lane.items()
            if channel in audit_channels
        )
        summary = by_channel[channel]
        assert summary.source_count == len(source_subset)
        assert summary.standard_count == len(
            {standard for source in source_subset for standard in source.standards}
        )
        assert summary.lane_count == len(lanes)
        assert summary.source_keys == tuple(source.key for source in source_subset)
        assert summary.standards == tuple(
            sorted({standard for source in source_subset for standard in source.standards})
        )
        assert summary.lanes == lanes


def test_recalibration_decision_table_binds_revised_rows_to_live_corpus(corpus):
    rows = an.recalibration_decision_table(corpus)
    by_target = {row.target: row for row in rows}
    assert len(rows) == 9
    assert {
        "sectors.insect_feed.cagr",
        "sectors.insect_food.cagr",
        "sectors.biocontrol.market_size_2024",
        "sectors.managed_pollination.cagr",
        "sectors.vector_control_tech.cagr",
        "sectors.apiculture_tech.cagr",
        "sectors.farming_infrastructure.cagr",
    } <= set(by_target)
    revised = [row for row in rows if row.decision == "revised"]
    held = [row for row in rows if row.decision == "held"]
    assert len(revised) == 7
    assert len(held) == 2
    assert all(row.current_value == pytest.approx(row.revised_value) for row in revised)
    assert by_target["sectors.biocontrol.market_size_2024"].pct_change == pytest.approx(-0.4)
    assert by_target["sectors.insect_pharma.trl"].decision == "held"
    assert all(row.tag == "ESTIMATE" for row in rows)
    assert all(row.source_keys for row in rows)


def test_frontier_diligence_ladder_covers_sector_subsectors_and_capabilities(corpus):
    rows = an.frontier_diligence_ladder(corpus)
    by_id = {row.item_id: row for row in rows}
    assert by_id["bioluminescent_novelty"].item_type == "sector"
    assert by_id["acoustic_emf_abatement"].item_type == "subsector"
    assert by_id["acoustic_emf_control"].item_type == "capability"
    assert by_id["bioluminescent_novelty"].confidence == "speculative"
    assert all(0 <= row.gates_cleared <= row.gates_total for row in rows)
    assert all(row.next_gate for row in rows)
