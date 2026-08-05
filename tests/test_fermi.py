"""Tests for the Fermi engine: hand-computed points, reproducibility, tornado."""

import numpy as np
import pytest

from entotech.fermi import Factor, FermiModel, load_fermi_models
from entotech.simulation import monte_carlo_diagnostics


def _product_model():
    return FermiModel(
        id="m",
        name="m",
        description="",
        combine="product",
        point_method="geometric",
        unit="u",
        factors=[
            Factor("a", "a", 1.0, 2.0, 4.0),
            Factor("b", "b", 10.0, 20.0, 40.0),
            Factor("c", "c", 0.5, 1.0, 2.0),
        ],
    )


def test_product_point_is_product_of_mids():
    m = _product_model()
    # 2 * 20 * 1 = 40
    assert m.estimate() == pytest.approx(40.0, abs=1e-9)


def test_product_estimate_ignores_point_method():
    # Documented behavior: under combine="product" the point_method is a no-op — a
    # "geometric" product model produces the identical product-of-mids point as a
    # "linear" one (there is no separate geometric-product point). This locks the
    # docstring contract so the two can never silently diverge.
    factors = [Factor("a", "a", 1.0, 2.0, 4.0), Factor("b", "b", 10.0, 20.0, 40.0)]
    geometric = FermiModel("g", "g", "", "product", "geometric", "u", list(factors))
    linear = FermiModel("l", "l", "", "product", "linear", "u", list(factors))
    assert geometric.estimate() == linear.estimate() == pytest.approx(40.0, abs=1e-9)


def test_sum_geometric_zero_mid_fails_loud():
    """A zero mid under the sum/geometric point method must raise, not silently
    collapse the point estimate to 0.0 via log(0) -> -inf."""
    m = FermiModel(
        "s",
        "s",
        "",
        "sum",
        "geometric",
        "u",
        [Factor("a", "a", 1, 2, 3), Factor("b", "b", 0, 0, 5)],
    )
    with pytest.raises(ValueError, match="strictly positive"):
        m.estimate()


def test_product_with_zero_mid_still_allowed():
    """A zero mid is legitimate under combine=product (multiplicative zero is a
    real value); the guard must only apply to the geometric path."""
    m = FermiModel(
        "p",
        "p",
        "",
        "product",
        "geometric",
        "u",
        [Factor("a", "a", 0, 0, 5), Factor("b", "b", 1, 2, 3)],
    )
    assert m.estimate() == pytest.approx(0.0, abs=1e-12)


def test_sum_geometric_point():
    m = FermiModel(
        "s",
        "s",
        "",
        "sum",
        "geometric",
        "u",
        [Factor("a", "a", 1, 2, 3), Factor("b", "b", 1, 8, 16)],
    )
    # geometric mean of mids {2, 8} = sqrt(16) = 4
    assert m.estimate() == pytest.approx(4.0, abs=1e-9)


def test_sum_linear_point():
    m = FermiModel(
        "s",
        "s",
        "",
        "sum",
        "linear",
        "u",
        [Factor("a", "a", 1, 2, 3), Factor("b", "b", 1, 8, 16)],
    )
    assert m.estimate() == pytest.approx(10.0, abs=1e-9)


def test_monte_carlo_reproducible():
    m = _product_model()
    r1 = m.monte_carlo(seed=7, n=3000)
    r2 = m.monte_carlo(seed=7, n=3000)
    assert r1.p10 == r2.p10
    assert r1.p50 == r2.p50
    assert r1.p90 == r2.p90
    assert np.array_equal(r1.samples, r2.samples)


def test_monte_carlo_different_seed_differs():
    m = _product_model()
    assert m.monte_carlo(seed=1, n=2000).p50 != m.monte_carlo(seed=2, n=2000).p50


def test_monte_carlo_percentiles_ordered():
    m = _product_model()
    r = m.monte_carlo(seed=3, n=5000)
    assert r.p10 < r.p50 < r.p90


def test_degenerate_factor_constant_column():
    # low == high -> constant column, no sampling error
    m = FermiModel(
        "d",
        "d",
        "",
        "product",
        "geometric",
        "u",
        [Factor("k", "k", 5.0, 5.0, 5.0), Factor("v", "v", 1.0, 2.0, 3.0)],
    )
    r = m.monte_carlo(seed=1, n=1000)
    # Column k is exactly 5; the free factor v is a symmetric triangular(1,2,3) whose
    # MC median sits at its mode 2, so the product median ~ 5*2 = 10. The band is
    # narrow (one symmetric factor), so a tight tolerance is warranted — the loose
    # rel=0.2 would pass even a badly-biased sampler.
    assert r.p50 == pytest.approx(5.0 * 2.0, rel=0.05)


def test_sensitivity_ranks_largest_swing_first():
    m = _product_model()
    ranking = m.sensitivity()
    ids = [r[0] for r in ranking]
    # swings (others at mid=a:2,b:20,c:1):
    #  a: |4*20*1 - 1*20*1| = 60
    #  b: |2*40*1 - 2*10*1| = 60
    #  c: |2*20*2 - 2*20*0.5| = 60
    # all equal here; assert all present and sorted descending
    assert set(ids) == {"a", "b", "c"}
    swings = [r[1] for r in ranking]
    assert swings == sorted(swings, reverse=True)


def test_sensitivity_picks_dominant_factor():
    m = FermiModel(
        "x",
        "x",
        "",
        "product",
        "geometric",
        "u",
        [Factor("big", "big", 1.0, 5.0, 100.0), Factor("small", "small", 9.0, 10.0, 11.0)],
    )
    top = m.sensitivity()[0][0]
    assert top == "big"


def test_factor_order_validation():
    with pytest.raises(ValueError, match="low<=mid<=high"):
        Factor("bad", "bad", 5.0, 2.0, 1.0)


def test_model_validation():
    with pytest.raises(ValueError, match="combine"):
        FermiModel("x", "x", "", "average", "linear", "u", [Factor("a", "a", 1, 2, 3)])
    with pytest.raises(ValueError, match="point_method"):
        FermiModel("x", "x", "", "product", "median", "u", [Factor("a", "a", 1, 2, 3)])
    with pytest.raises(ValueError, match="no factors"):
        FermiModel("x", "x", "", "product", "linear", "u", [])


def test_factor_rejects_nonfinite_band():
    with pytest.raises(ValueError, match="finite"):
        Factor("bad", "bad", float("nan"), 1.0, 2.0)


def test_comonotonic_reproducible():
    m = _product_model()
    r1 = m.monte_carlo_comonotonic(seed=9, n=4000)
    r2 = m.monte_carlo_comonotonic(seed=9, n=4000)
    assert np.array_equal(r1.samples, r2.samples)
    assert r1.p10 < r1.p50 < r1.p90


def test_latin_hypercube_result_cannot_use_iid_mcse():
    result = _product_model().monte_carlo(seed=9, n=4000, sampling="latin_hypercube")
    assert result.sampling == "latin_hypercube"
    assert result.quantile_method == "linear"
    with pytest.raises(ValueError, match="sampling='random'"):
        monte_carlo_diagnostics(result.samples, sampling=result.sampling, batch_count=4)


def test_comonotonic_band_wider_for_current_model_scenario():
    # Regression for this multi-factor product: the stress scenario is strictly
    # wider in the current model; this is not asserted as a universal theorem.
    m = _product_model()
    ind = m.monte_carlo(seed=5, n=20000)
    com = m.monte_carlo_comonotonic(seed=5, n=20000)
    assert (com.p90 - com.p10) >= (ind.p90 - ind.p10)


def test_triangular_ppf_endpoints():
    from entotech.simulation import triangular_ppf

    u = np.array([0.0, 1.0])
    out = triangular_ppf(u, 2.0, 5.0, 10.0)
    assert out[0] == pytest.approx(2.0)
    assert out[1] == pytest.approx(10.0)
    # At the CDF value of the mode, the ppf returns the mode.
    fc = (5.0 - 2.0) / (10.0 - 2.0)
    assert triangular_ppf(np.array([fc]), 2.0, 5.0, 10.0)[0] == pytest.approx(5.0)


def test_load_real_models():
    models = load_fermi_models()
    assert "feed_protein_displaceable" in models
    # 320 * 0.02 * 3500 = 22400 USD millions
    assert models["feed_protein_displaceable"].estimate() == pytest.approx(22400.0, rel=1e-9)
    # edible: 500 * 0.06 * 60 = 1800
    assert models["edible_insect_market"].estimate() == pytest.approx(1800.0, rel=1e-9)


# --- Item 4: estimate_mean (product of triangular MEANS, not modes) -------------


def test_estimate_mean_product_is_product_of_triangular_means():
    m = _product_model()
    # product of (low+mid+high)/3 per factor:
    #  a: (1+2+4)/3 = 7/3 ; b: (10+20+40)/3 = 70/3 ; c: (0.5+1+2)/3 = 3.5/3
    expected = (7 / 3) * (70 / 3) * (3.5 / 3)
    assert m.estimate_mean() == pytest.approx(expected, abs=1e-9)
    # The product-of-mids point (estimate) differs from the mean-product for a product model.
    assert m.estimate() != pytest.approx(m.estimate_mean())


def test_estimate_mean_sum_linear_is_sum_of_means():
    m = FermiModel(
        "s",
        "s",
        "",
        "sum",
        "linear",
        "u",
        [Factor("a", "a", 1, 2, 3), Factor("b", "b", 1, 8, 16)],
    )
    # (1+2+3)/3 + (1+8+16)/3 = 2 + 25/3
    assert m.estimate_mean() == pytest.approx(2.0 + 25 / 3, abs=1e-9)


def test_estimate_mean_sum_geometric_keeps_geometric_of_mids():
    m = FermiModel(
        "s",
        "s",
        "",
        "sum",
        "geometric",
        "u",
        [Factor("a", "a", 1, 2, 3), Factor("b", "b", 1, 8, 16)],
    )
    # geometric mean of mids {2, 8} = 4 (unchanged from estimate()).
    assert m.estimate_mean() == pytest.approx(4.0, abs=1e-9)


def test_real_feed_estimate_mean_above_point():
    models = load_fermi_models()
    feed = models["feed_protein_displaceable"]
    # (250+320+400)/3 * (0.005+0.02+0.05)/3 * (2000+3500+5000)/3
    expected = (970 / 3) * (0.075 / 3) * (10500 / 3)
    assert feed.estimate_mean() == pytest.approx(expected, rel=1e-9)
    # Product-of-mids point sits below the mean for a product of right-skewed triangulars.
    assert feed.estimate_mean() > feed.estimate()


# --- Item 8: scale field (unit conversion, not an uncertain factor) -------------


def test_scale_multiplies_final_output():
    base = FermiModel(
        "z",
        "z",
        "",
        "product",
        "geometric",
        "u",
        [Factor("a", "a", 1, 2, 3), Factor("b", "b", 4, 5, 6)],
    )
    scaled = FermiModel(
        "z",
        "z",
        "",
        "product",
        "geometric",
        "u",
        [Factor("a", "a", 1, 2, 3), Factor("b", "b", 4, 5, 6)],
        scale=1000.0,
    )
    assert scaled.estimate() == pytest.approx(base.estimate() * 1000.0)
    assert scaled.estimate_mean() == pytest.approx(base.estimate_mean() * 1000.0)
    # Monte-Carlo percentiles also scale by exactly 1000.
    rb = base.monte_carlo(seed=4, n=5000)
    rs = scaled.monte_carlo(seed=4, n=5000)
    assert rs.p50 == pytest.approx(rb.p50 * 1000.0)
    rcb = base.monte_carlo_comonotonic(seed=4, n=5000)
    rcs = scaled.monte_carlo_comonotonic(seed=4, n=5000)
    assert rcs.p50 == pytest.approx(rcb.p50 * 1000.0)


def test_scale_defaults_to_one():
    m = _product_model()
    assert m.scale == 1.0


def test_solve_factor_for_round_trips():
    # Solving for a factor at the model's own point estimate returns that factor's mid.
    feed = load_fermi_models()["feed_protein_displaceable"]
    x = feed.solve_factor_for("insect_substitution_share", feed.estimate())
    assert x == pytest.approx(0.02, rel=1e-9)
    # Doubling the target doubles the (linear-in-x) product factor.
    assert feed.solve_factor_for("insect_substitution_share", 2 * feed.estimate()) == pytest.approx(
        0.04, rel=1e-9
    )


def test_solve_factor_for_sum_linear_and_errors():
    s = FermiModel(
        id="s",
        name="s",
        description="",
        combine="sum",
        point_method="linear",
        unit="x",
        factors=[Factor("a", "a", 1.0, 2.0, 3.0), Factor("b", "b", 4.0, 5.0, 6.0)],
    )
    assert s.solve_factor_for("a", 10.0) == pytest.approx(5.0)  # need a=5 so a+5=10
    with pytest.raises(KeyError):
        s.solve_factor_for("nope", 10.0)
    g = FermiModel(
        id="g",
        name="g",
        description="",
        combine="sum",
        point_method="geometric",
        unit="x",
        factors=[Factor("a", "a", 1.0, 2.0, 3.0), Factor("b", "b", 4.0, 5.0, 6.0)],
    )
    with pytest.raises(ValueError, match="geometric"):
        g.solve_factor_for("a", 10.0)


def test_solve_factor_for_zero_denominator_raises():
    # A product model where another factor's mid is 0 makes the inverse undefined.
    m = FermiModel(
        id="z",
        name="z",
        description="",
        combine="product",
        point_method="geometric",
        unit="u",
        factors=[Factor("a", "a", 0.0, 0.0, 1.0), Factor("b", "b", 1.0, 2.0, 3.0)],
    )
    with pytest.raises(ValueError, match="zero"):
        m.solve_factor_for("b", 10.0)
