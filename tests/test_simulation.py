"""Tests for simulation sampling and finite-draw precision diagnostics."""

import numpy as np
import pytest

from entotech.simulation import (
    monte_carlo_diagnostics,
    sample_triangular,
    sample_uniforms,
    triangular_ppf,
)


def test_triangular_ppf_endpoints_and_mode():
    u = np.array([0.0, 1.0])
    out = triangular_ppf(u, 2.0, 5.0, 10.0)
    assert out[0] == pytest.approx(2.0)
    assert out[1] == pytest.approx(10.0)
    fc = (5.0 - 2.0) / (10.0 - 2.0)
    assert triangular_ppf(np.array([fc]), 2.0, 5.0, 10.0)[0] == pytest.approx(5.0)


def test_sample_triangular_reproducible_constant_band_and_shared_u():
    a = sample_triangular(np.random.default_rng(3), 1.0, 2.0, 4.0, 1000)
    b = sample_triangular(np.random.default_rng(3), 1.0, 2.0, 4.0, 1000)
    np.testing.assert_array_equal(a, b)
    # degenerate point band -> constant, and does not consume the RNG stream.
    out = sample_triangular(np.random.default_rng(9), 5.0, 5.0, 5.0, 50)
    np.testing.assert_array_equal(out, np.full(50, 5.0))
    # shared_u couples the draw to an external quantile array.
    u = np.full(5, 0.5)
    out2 = sample_triangular(np.random.default_rng(1), 0.0, 1.0, 2.0, 5, shared_u=u)
    np.testing.assert_array_equal(out2, triangular_ppf(u, 0.0, 1.0, 2.0))


def test_sample_triangular_inverted_band_raises():
    with pytest.raises(ValueError, match="low<=mid<=high"):
        sample_triangular(np.random.default_rng(1), 3.0, 2.0, 1.0, 10)


@pytest.mark.parametrize("bad", [np.nan, np.inf, -np.inf, -0.1, 1.1])
def test_triangular_ppf_rejects_invalid_quantiles(bad):
    with pytest.raises(ValueError, match=r"triangular_ppf: u must be finite and within \[0, 1\]"):
        triangular_ppf(np.array([bad]), 2.0, 5.0, 10.0)


def test_triangular_ppf_rejects_invalid_quantiles_for_constant_band():
    with pytest.raises(ValueError, match=r"u must be finite and within \[0, 1\]"):
        triangular_ppf(np.array([1.5]), 5.0, 5.0, 5.0)


def test_triangular_ppf_accepts_scalar_and_integer_array_quantiles():
    assert float(triangular_ppf(0.0, 2.0, 5.0, 10.0)) == pytest.approx(2.0)
    out = triangular_ppf(np.array([0, 1]), 2.0, 5.0, 10.0)
    np.testing.assert_allclose(out, [2.0, 10.0])
    point = triangular_ppf(np.array([0.25, 0.75]), 5.0, 5.0, 5.0)
    np.testing.assert_array_equal(point, np.full(2, 5.0))


def test_sample_triangular_rejects_unknown_sampling_for_constant_band():
    with pytest.raises(ValueError, match="sampling must be 'random' or 'latin_hypercube'"):
        sample_triangular(np.random.default_rng(1), 5.0, 5.0, 5.0, 4, sampling="sobol")


def test_sample_triangular_validates_sampling_with_shared_u():
    with pytest.raises(ValueError, match="sampling must be 'random' or 'latin_hypercube'"):
        sample_triangular(
            np.random.default_rng(1),
            0.0,
            1.0,
            2.0,
            4,
            sampling="sobol",
            shared_u=np.full(4, 0.5),
        )


@pytest.mark.parametrize(
    "shared_u",
    [np.array([0.5, 0.5, 0.5]), np.full((2, 2), 0.5)],
)
def test_sample_triangular_rejects_shared_u_shape_mismatch(shared_u):
    with pytest.raises(ValueError, match=r"shared_u must be one-dimensional with shape \(4,\)"):
        sample_triangular(np.random.default_rng(1), 0.0, 1.0, 2.0, 4, shared_u=shared_u)


def test_sample_triangular_constant_band_rejects_shared_u_shape_mismatch():
    with pytest.raises(ValueError, match=r"shared_u must be one-dimensional with shape \(4,\)"):
        sample_triangular(np.random.default_rng(1), 5.0, 5.0, 5.0, 4, shared_u=np.full((2, 2), 0.5))


@pytest.mark.parametrize("bad", [np.nan, np.inf, -0.1, 1.1])
def test_sample_triangular_constant_band_rejects_invalid_shared_u(bad):
    with pytest.raises(
        ValueError,
        match=r"sample_triangular: shared_u must be finite and within \[0, 1\]",
    ):
        sample_triangular(np.random.default_rng(1), 5.0, 5.0, 5.0, 4, shared_u=np.full(4, bad))


def test_mc_diagnostics_near_zero_mean_uses_absolute_mcse_floor():
    # Deterministic zero-mean alternating sequence: tiny absolute standard error,
    # astronomically large relative MCSE (mean ~= 0). The absolute floor must
    # recognize the run as converged instead of flagging a perfectly stable
    # near-zero mean as unconverged at any sample size.
    samples = np.tile([0.001, -0.001], 50000)
    diag = monte_carlo_diagnostics(samples, sampling="random", batch_count=4)
    assert diag.mean == pytest.approx(0.0, abs=1e-12)
    assert diag.standard_error <= diag.absolute_mcse_target
    assert diag.relative_mcse > 1.0  # relative criterion alone would fail
    assert diag.converged


def test_random_uniforms_are_reproducible():
    a = sample_uniforms(np.random.default_rng(7), 100, method="random")
    b = sample_uniforms(np.random.default_rng(7), 100, method="random")
    assert np.array_equal(a, b)
    assert np.all((a >= 0.0) & (a < 1.0))


def test_latin_hypercube_uses_each_stratum_once():
    n = 20
    values = sample_uniforms(np.random.default_rng(7), n, method="latin_hypercube")
    strata = np.floor(values * n).astype(int)
    assert sorted(strata.tolist()) == list(range(n))


def test_unknown_sampling_method_raises():
    with pytest.raises(ValueError, match="random.*latin_hypercube"):
        sample_uniforms(np.random.default_rng(1), 10, method="sobol")


def test_sampling_rejects_empty_request():
    with pytest.raises(ValueError, match="n must be >= 1"):
        sample_uniforms(np.random.default_rng(1), 0)


def test_mc_diagnostics_reports_hand_computed_mean_error_and_batches():
    samples = np.arange(1.0, 9.0)
    diagnostics = monte_carlo_diagnostics(
        samples,
        sampling="random",
        batch_count=2,
        confidence_level=0.95,
        relative_mcse_target=1.0,
        quantile_stability_target=3.0,
    )
    assert diagnostics.n == 8
    assert diagnostics.quantile_method == "linear"
    assert diagnostics.batch_means == pytest.approx((2.5, 6.5))
    assert diagnostics.mean == pytest.approx(4.5)
    assert diagnostics.standard_error == pytest.approx(np.std(samples, ddof=1) / np.sqrt(8))
    assert diagnostics.p10 == pytest.approx(np.percentile(samples, 10))
    assert diagnostics.p50 == pytest.approx(4.5)
    assert diagnostics.p90 == pytest.approx(np.percentile(samples, 90))
    assert diagnostics.interval_low < diagnostics.mean < diagnostics.interval_high
    assert diagnostics.converged


def test_mc_diagnostics_rejects_uneven_batches():
    with pytest.raises(ValueError, match="divide evenly"):
        monte_carlo_diagnostics(np.arange(10.0), sampling="random", batch_count=4)


@pytest.mark.parametrize(
    ("samples", "kwargs", "message"),
    [
        (np.ones((2, 2)), {}, "one-dimensional"),
        (np.array([1.0, np.nan]), {}, "finite"),
        (np.arange(4.0), {"batch_count": 1}, "between 2"),
        (np.arange(4.0), {"batch_count": 5}, "between 2"),
        (np.arange(4.0), {"confidence_level": 1.0}, "confidence_level"),
        (np.arange(4.0), {"relative_mcse_target": 0.0}, "precision targets"),
        (np.arange(4.0), {"quantile_stability_target": -1.0}, "precision targets"),
    ],
)
def test_mc_diagnostics_rejects_invalid_inputs(samples, kwargs, message):
    with pytest.raises(ValueError, match=message):
        monte_carlo_diagnostics(samples, sampling="random", **kwargs)


def test_mc_diagnostics_can_fail_precision_gate():
    diagnostics = monte_carlo_diagnostics(
        np.arange(1.0, 9.0),
        sampling="random",
        batch_count=2,
        relative_mcse_target=0.0001,
        quantile_stability_target=0.0001,
    )
    assert not diagnostics.converged


def test_mc_diagnostics_rejects_latin_hypercube_as_iid():
    with pytest.raises(ValueError, match="sampling='random'"):
        monte_carlo_diagnostics(
            np.arange(1.0, 9.0),
            sampling="latin_hypercube",
            batch_count=2,
        )


def test_mcse_absolute_floor_recognizes_converged_near_zero_mean():
    # A tightly-converged near-zero-mean distribution used to be flagged unconverged
    # forever because the RELATIVE quantile-spread term explodes when the pooled
    # quantiles are ~0. The absolute spread floor fixes that asymmetry.
    rng = np.random.default_rng(2024)
    near_zero = monte_carlo_diagnostics(
        rng.normal(0.0, 1e-6, 100_000),
        sampling="random",
        batch_count=4,
        relative_mcse_target=0.005,
        absolute_mcse_target=0.001,
        quantile_stability_target=0.02,
    )
    assert near_zero.converged
    # A genuinely-unconverged small, wide sample must stay unconverged.
    wide = monte_carlo_diagnostics(
        rng.normal(0.0, 2.0, 120),
        sampling="random",
        batch_count=4,
        relative_mcse_target=0.005,
        absolute_mcse_target=0.001,
        quantile_stability_target=0.02,
    )
    assert not wide.converged
