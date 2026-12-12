"""Reproducible simulation helpers and Monte Carlo precision diagnostics.

The EntoTech draws describe model uncertainty in the configured inputs.  A finite
number of draws adds a second, smaller layer: Monte Carlo error.  This module keeps
those layers separate by reporting the simulated distribution alongside diagnostics
for the numerical stability of its mean and quantiles.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from statistics import NormalDist
from typing import Any, cast

import numpy as np

from .methodology import (
    SIMULATION_ABSOLUTE_MCSE_TARGET,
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


def _validate_triangular_band(low: float, mid: float, high: float, *, function: str) -> None:
    """Fail closed on non-finite or inverted triangular bounds (shared by both entry points)."""
    for name, value in (("low", low), ("mid", mid), ("high", high)):
        if not math.isfinite(value):
            raise ValueError(f"{function}: {name} must be finite, got {value!r}")
    if not (low <= mid <= high):
        raise ValueError(f"triangular band must satisfy low<=mid<=high, got ({low}, {mid}, {high})")


def _coerce_triangular_quantiles(u: object, *, function: str, name: str = "u") -> np.ndarray:
    """Coerce quantiles to float and fail closed outside the closed unit interval."""
    message = f"{function}: {name} must be finite and within [0, 1]"
    try:
        values = np.asarray(u, dtype=float)
    except (TypeError, ValueError) as exc:
        raise ValueError(message) from exc
    if not np.all(np.isfinite(values)) or np.any((values < 0.0) | (values > 1.0)):
        raise ValueError(message)
    return values


def triangular_ppf(u: np.ndarray, low: float, mid: float, high: float) -> np.ndarray:
    """Inverse CDF (quantile function) of a triangular(low, mid, high) distribution.

    Maps shared uniform draws ``u`` to triangular values — the basis of comonotonic
    sampling, where one quantile drives every factor identically. Moved here from
    ``fermi`` so every Monte-Carlo consumer (Fermi models, aggregate projection)
    samples from one shared implementation instead of a private cross-module name.
    """
    _validate_triangular_band(low, mid, high, function="triangular_ppf")
    u = _coerce_triangular_quantiles(u, function="triangular_ppf")
    span = high - low
    if span <= 0:
        return np.full_like(u, low, dtype=float)
    fc = (mid - low) / span  # CDF at the mode
    left = low + np.sqrt(u * span * (mid - low))
    right = high - np.sqrt((1.0 - u) * span * (high - mid))
    return np.where(u < fc, left, right)


def sample_triangular(
    rng: np.random.Generator,
    low: float,
    mid: float,
    high: float,
    n: int,
    *,
    sampling: str = "random",
    shared_u: np.ndarray | None = None,
) -> np.ndarray:
    """Draw ``n`` values from triangular(low, mid, high) with reproducible RNG.

    A degenerate point band (``low == high``) returns the constant ``mid`` without
    touching the RNG stream, preserving draw-order reproducibility. Pass a shared
    ``shared_u`` quantile array to couple every caller with one common draw
    (comonotonic dependence); otherwise fresh uniforms are drawn per call. An
    inverted band (``not low <= mid <= high``) fails loud instead of silently
    collapsing the band — a malformed band is a config error.
    """
    if n < 1:
        raise ValueError("n must be >= 1")
    if sampling not in ("random", "latin_hypercube"):
        raise ValueError("sampling must be 'random' or 'latin_hypercube'")
    _validate_triangular_band(low, mid, high, function="sample_triangular")
    if shared_u is not None:
        shared_u = np.asarray(shared_u, dtype=float)
        if shared_u.shape != (n,):
            raise ValueError(
                f"shared_u must be one-dimensional with shape ({n},), got {shared_u.shape}"
            )
        shared_u = _coerce_triangular_quantiles(
            shared_u, function="sample_triangular", name="shared_u"
        )
    if low == high:
        return np.full(n, mid, dtype=float)
    if shared_u is not None:
        return triangular_ppf(shared_u, low, mid, high)
    u = sample_uniforms(rng, n, method=sampling)
    return triangular_ppf(u, low, mid, high)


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
    absolute_mcse_target: float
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
    absolute_mcse_target: float = SIMULATION_ABSOLUTE_MCSE_TARGET,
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
    if absolute_mcse_target <= 0.0:
        raise ValueError("absolute_mcse_target must be > 0")

    batches = values.reshape(batch_count, values.size // batch_count)
    mean = float(np.mean(values))
    standard_error = float(np.std(values, ddof=1) / np.sqrt(values.size))
    z = NormalDist().inv_cdf(0.5 + confidence_level / 2.0)
    interval_low = mean - z * standard_error
    interval_high = mean + z * standard_error
    relative_mcse = standard_error / max(abs(mean), np.finfo(float).eps)
    pooled_quantiles = np.percentile(values, [10, 50, 90], method=cast(Any, quantile_method))
    batch_quantiles = np.percentile(
        batches, [10, 50, 90], axis=1, method=cast(Any, quantile_method)
    )
    spreads = np.max(batch_quantiles, axis=1) - np.min(batch_quantiles, axis=1)
    relative_spreads = spreads / np.maximum(np.abs(pooled_quantiles), np.finfo(float).eps)
    # The relative MCSE alone explodes for a near-zero-mean distribution (ratio of
    # a tiny SE to a tiny mean), flagging a perfectly converged run as unconverged
    # at any sample size. The absolute standard-error floor recognizes a genuinely
    # converged near-zero mean: converged if EITHER precision target is met. The
    # quantile-stability term gets the same absolute floor: a tightly-converged
    # near-zero distribution has tiny absolute batch-quantile spreads even when the
    # relative spread (spread / ~0 quantile) is huge.
    mcse_ok = relative_mcse <= relative_mcse_target or standard_error <= absolute_mcse_target
    stability_ok = bool(
        np.all(relative_spreads <= quantile_stability_target)
        or np.max(spreads) <= absolute_mcse_target
    )
    converged = bool(mcse_ok and stability_ok)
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
        absolute_mcse_target=absolute_mcse_target,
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
