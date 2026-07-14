"""Tests for simulation sampling and finite-draw precision diagnostics."""

import numpy as np
import pytest

from entotech.simulation import monte_carlo_diagnostics, sample_uniforms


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
