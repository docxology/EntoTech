"""Reproducible simulation helpers and Monte Carlo precision diagnostics.

The EntoTech draws describe model uncertainty in the configured inputs.  A finite
number of draws adds a second, smaller layer: Monte Carlo error.  This module keeps
those layers separate by reporting the simulated distribution alongside diagnostics
for the numerical stability of its mean and quantiles.
"""

from __future__ import annotations

from dataclasses import dataclass
from statistics import NormalDist
from typing import Any, cast

import numpy as np

from .methodology import (
    SIMULATION_CONFIDENCE_LEVEL,
    SIMULATION_DIAGNOSTIC_BATCH_COUNT,
    SIMULATION_QUANTILE_METHOD,
    SIMULATION_QUANTILE_STABILITY_TARGET,
    SIMULATION_RELATIVE_MCSE_TARGET,
)


def sample_uniforms(
    rng: np.random.Generator,
    n: int,
    *,
    method: str = "random",
) -> np.ndarray:
    """Return ``n`` reproducible uniforms using random or Latin-hypercube sampling.

    ``random`` is the default because iid draws make the standard Monte Carlo error
    calculation directly interpretable.  ``latin_hypercube`` is an opt-in
    stratified alternative for sensitivity experiments; it can reduce integration
    variance, but it must not be described as an iid Monte Carlo error interval.
    """
    if n < 1:
        raise ValueError("n must be >= 1")
    if method == "random":
        return rng.random(n)
    if method == "latin_hypercube":
        strata = (np.arange(n, dtype=float) + rng.random(n)) / n
        return rng.permutation(strata)
    raise ValueError("method must be 'random' or 'latin_hypercube'")


@dataclass(frozen=True)
class MonteCarloDiagnostics:
    """Finite-draw precision diagnostics for an iid simulation result."""

    n: int
    batch_count: int
    sampling: str
    quantile_method: str
    confidence_level: float
    mean: float
    standard_error: float
    interval_low: float
    interval_high: float
    relative_mcse: float
    p10: float
    p50: float
    p90: float
    batch_means: tuple[float, ...]
    batch_p10: tuple[float, ...]
    batch_p50: tuple[float, ...]
    batch_p90: tuple[float, ...]
    max_quantile_spread: float
    max_relative_quantile_spread: float
    converged: bool


def monte_carlo_diagnostics(
    samples: np.ndarray,
    *,
    sampling: str,
    batch_count: int = SIMULATION_DIAGNOSTIC_BATCH_COUNT,
    confidence_level: float = SIMULATION_CONFIDENCE_LEVEL,
    quantile_method: str = SIMULATION_QUANTILE_METHOD,
    relative_mcse_target: float = SIMULATION_RELATIVE_MCSE_TARGET,
    quantile_stability_target: float = SIMULATION_QUANTILE_STABILITY_TARGET,
) -> MonteCarloDiagnostics:
    """Compute MCSE and split-batch stability checks for a completed iid run.

    The interval is a confidence interval for the *finite-draw mean estimator*,
    not a confidence or credibility interval for the underlying market model.  The
    P10/P50/P90 values remain the model-uncertainty distribution; batch quantile
    spreads show whether those displayed quantiles are numerically stable.  The
    sampling method is required explicitly because the iid standard-error formula
    is not valid for the opt-in Latin-hypercube path; randomized quasi-Monte Carlo
    requires independent randomizations/replicates for its own error estimate.
    """
    if sampling != "random":
        raise ValueError("iid MCSE diagnostics require sampling='random'")
    values = np.asarray(samples, dtype=float)
    if values.ndim != 1 or values.size < 2:
        raise ValueError("samples must be a one-dimensional array with at least two values")
    if not np.all(np.isfinite(values)):
        raise ValueError("samples must contain only finite values")
    if batch_count < 2 or batch_count > values.size:
        raise ValueError("batch_count must be between 2 and the number of samples")
    if values.size % batch_count:
        raise ValueError("sample count must divide evenly into batch_count")
    if not 0.0 < confidence_level < 1.0:
        raise ValueError("confidence_level must be in (0, 1)")
    if relative_mcse_target <= 0.0 or quantile_stability_target <= 0.0:
        raise ValueError("simulation precision targets must be > 0")

    batches = values.reshape(batch_count, values.size // batch_count)
    mean = float(np.mean(values))
    standard_error = float(np.std(values, ddof=1) / np.sqrt(values.size))
    z = NormalDist().inv_cdf(0.5 + confidence_level / 2.0)
    interval_low = mean - z * standard_error
    interval_high = mean + z * standard_error
    relative_mcse = standard_error / max(abs(mean), np.finfo(float).eps)
    pooled_quantiles = np.percentile(
        values, [10, 50, 90], method=cast(Any, quantile_method)
    )
    batch_quantiles = np.percentile(
        batches, [10, 50, 90], axis=1, method=cast(Any, quantile_method)
    )
    spreads = np.max(batch_quantiles, axis=1) - np.min(batch_quantiles, axis=1)
    relative_spreads = spreads / np.maximum(np.abs(pooled_quantiles), np.finfo(float).eps)
    converged = bool(
        relative_mcse <= relative_mcse_target
        and np.max(relative_spreads) <= quantile_stability_target
    )
    return MonteCarloDiagnostics(
        n=int(values.size),
        batch_count=batch_count,
        sampling=sampling,
        quantile_method=quantile_method,
        confidence_level=confidence_level,
        mean=mean,
        standard_error=standard_error,
        interval_low=float(interval_low),
        interval_high=float(interval_high),
        relative_mcse=float(relative_mcse),
        p10=float(pooled_quantiles[0]),
        p50=float(pooled_quantiles[1]),
        p90=float(pooled_quantiles[2]),
        batch_means=tuple(float(x) for x in np.mean(batches, axis=1)),
        batch_p10=tuple(float(x) for x in batch_quantiles[0]),
        batch_p50=tuple(float(x) for x in batch_quantiles[1]),
        batch_p90=tuple(float(x) for x in batch_quantiles[2]),
        max_quantile_spread=float(np.max(spreads)),
        max_relative_quantile_spread=float(np.max(relative_spreads)),
        converged=converged,
    )
