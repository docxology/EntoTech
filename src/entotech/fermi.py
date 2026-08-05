"""Fermi estimation engine.

A :class:`FermiModel` decomposes a hard-to-source headline into factors, each with
an explicit ``low/mid/high`` band. It produces a deterministic point estimate, a
reproducible Monte-Carlo distribution, and a sensitivity (tornado) ranking.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

import numpy as np

from .config import load_yaml
from .methodology import (
    SIMULATION_DEFAULT_SEED,
    SIMULATION_FERMI_SAMPLE_SIZE,
    SIMULATION_QUANTILE_METHOD,
)
from .project_paths import FERMI_YAML
from .provenance import parse_metric
from .simulation import sample_uniforms

FERMI_TOP_KEYS = {"meta", "models"}
FERMI_META_KEYS = {"note"}
FERMI_MODEL_KEYS = {
    "id",
    "name",
    "description",
    "combine",
    "point_method",
    "unit",
    "scale",
    "factors",
}
FERMI_FACTOR_KEYS = {"id", "name", "low", "mid", "high"}


def _triangular_ppf(u: np.ndarray, low: float, mid: float, high: float) -> np.ndarray:
    """Inverse CDF (quantile function) of a triangular(low, mid, high) distribution.

    Maps shared uniform draws ``u`` to triangular values — the basis of comonotonic
    sampling, where one quantile drives every factor identically.
    """
    span = high - low
    if span <= 0:
        return np.full_like(u, low, dtype=float)
    fc = (mid - low) / span  # CDF at the mode
    left = low + np.sqrt(u * span * (mid - low))
    right = high - np.sqrt((1.0 - u) * span * (high - mid))
    return np.where(u < fc, left, right)


@dataclass(frozen=True)
class Factor:
    """One multiplicative/additive driver with a low/mid/high band."""

    id: str
    name: str
    low: float
    mid: float
    high: float

    def __post_init__(self) -> None:
        values = (self.low, self.mid, self.high)
        if not all(math.isfinite(value) and value >= 0.0 for value in values):
            raise ValueError(f"factor {self.id!r}: band values must be finite and non-negative")
        if not (self.low <= self.mid <= self.high):
            raise ValueError(
                f"factor {self.id!r}: require low<=mid<=high, "
                f"got ({self.low}, {self.mid}, {self.high})"
            )


def _geometric_mid_value(mids: np.ndarray) -> float:
    """Geometric mean of factor mids, failing loud on non-positive values.

    ``np.log(0)`` is ``-inf``, and a single zero additionally makes the arithmetic
    mean of the logs ``-inf``, silently collapsing the whole geometric point to
    0.0 (with only a runtime math-domain warning). A zero/negative mid under the
    ``sum``/``geometric`` point method is a malformed config, not a value — raise
    rather than emit a warning and return a misleading zero. (``combine ==
    product`` never reaches this: its point is the plain product of mids, where a
    zero factor is legitimate.)
    """
    if np.any(np.asarray(mids, dtype=float) <= 0.0):
        raise ValueError(
            "geometric point method requires strictly positive factor mids; "
            f"got {np.asarray(mids, dtype=float).tolist()}"
        )
    return float(math.exp(np.mean(np.log(mids))))


@dataclass(frozen=True)
class FermiResult:
    """Monte-Carlo result with percentiles."""

    samples: np.ndarray
    p10: float
    p50: float
    p90: float
    mean: float
    sampling: str
    quantile_method: str


@dataclass(frozen=True)
class FermiModel:
    """A Fermi estimate: factors combined by product or sum.

    ``scale`` is a deterministic unit-conversion multiplier applied to the final
    combined output (e.g. 1000 to convert a USD-billions product into USD millions).
    It is a fixed conversion, NOT an uncertain factor — keeping it out of ``factors``
    avoids dressing a constant up as a band that distorts sensitivity/Monte-Carlo.
    """

    id: str
    name: str
    description: str
    combine: str  # "product" | "sum"
    point_method: str  # "geometric" | "linear"
    unit: str
    factors: list[Factor]
    scale: float = 1.0

    def __post_init__(self) -> None:
        if self.combine not in {"product", "sum"}:
            raise ValueError(f"combine must be product|sum, got {self.combine!r}")
        if self.point_method not in {"geometric", "linear"}:
            raise ValueError(f"point_method must be geometric|linear, got {self.point_method!r}")
        if not self.factors:
            raise ValueError(f"model {self.id!r} has no factors")
        if not math.isfinite(self.scale) or self.scale <= 0.0:
            raise ValueError(f"model {self.id!r} scale must be finite and positive")

    def _combine(self, values: np.ndarray, axis: int | None = None) -> float | np.ndarray:
        if self.combine == "product":
            return np.prod(values, axis=axis)
        return np.sum(values, axis=axis)

    def estimate(self) -> float:
        """Deterministic point estimate — the product-of-mids point, times ``scale``.

        product -> product of mids; sum -> sum of mids. With ``point_method ==
        'geometric'`` and ``combine == 'sum'`` the geometric mean of mids is used.

        ``point_method`` ONLY affects ``combine == 'sum'`` models. Under
        ``combine == 'product'`` the point estimate is always the product of the mids
        and ``point_method`` is ignored — including the default ``'geometric'``, which
        is a no-op here (there is no separate "geometric product" point; the product
        of mids already is the multiplicative anchor). A ``product``/``geometric``
        model is therefore accepted and behaves identically to ``product``/``linear``.

        NOTE: this is a deterministic central *anchor* — the product of each factor's
        modal (mid) input. It is NOT the mode, median, or mean of the product
        distribution (the mode of a product of triangulars is not the product of the
        per-factor modes; empirically it deviates by roughly -15% to +21% across the
        shipped models, with inconsistent sign). :meth:`estimate_mean` returns the
        analytic mean; the Monte-Carlo ``p50`` is the median.
        """
        mids = np.array([f.mid for f in self.factors], dtype=float)
        if self.combine == "product":
            return float(np.prod(mids)) * self.scale
        if self.point_method == "geometric":
            return _geometric_mid_value(mids) * self.scale
        return float(np.sum(mids)) * self.scale

    def estimate_mean(self) -> float:
        """Analytic MEAN of the estimate (times ``scale``).

        For ``combine == "product"`` returns the product of each factor's triangular
        MEAN ``(low+mid+high)/3`` — the mean of a product of independent triangulars
        is the product of their means. For ``sum``/``linear`` returns the sum of the
        triangular means. For ``sum``/``geometric`` it preserves the
        geometric-mean-of-mids behavior of :meth:`estimate`. :meth:`estimate` is the
        product-of-mids point anchor (NOT the distribution mode); this method returns
        the analytic mean — the honest distribution center to quote alongside the point.
        """
        if self.combine == "product":
            prod = 1.0
            for f in self.factors:
                prod *= (f.low + f.mid + f.high) / 3.0
            return prod * self.scale
        if self.point_method == "geometric":
            mids = np.array([f.mid for f in self.factors], dtype=float)
            return _geometric_mid_value(mids) * self.scale
        return sum((f.low + f.mid + f.high) / 3.0 for f in self.factors) * self.scale

    def monte_carlo(
        self,
        seed: int | None = None,
        n: int | None = None,
        *,
        sampling: str = "random",
    ) -> FermiResult:
        """Propagate triangular factors with reproducible, per-factor sampling.

        The default sample size and seed are provenance-bearing methodology
        configuration.  ``sampling='latin_hypercube'`` is available for exploratory
        variance-reduction studies; the default iid ``random`` method is the one for
        which :func:`entotech.simulation.monte_carlo_diagnostics` reports MCSE.
        """
        seed = SIMULATION_DEFAULT_SEED if seed is None else seed
        n = SIMULATION_FERMI_SAMPLE_SIZE if n is None else n
        rng = np.random.default_rng(seed)
        draws = np.empty((n, len(self.factors)), dtype=float)
        for j, f in enumerate(self.factors):
            if f.low == f.high:
                draws[:, j] = f.mid
            else:
                u = sample_uniforms(rng, n, method=sampling)
                draws[:, j] = _triangular_ppf(u, f.low, f.mid, f.high)
        combined = np.asarray(self._combine(draws, axis=1), dtype=float) * self.scale
        quantiles = np.percentile(
            combined, [10, 50, 90], method=cast(Any, SIMULATION_QUANTILE_METHOD)
        )
        return FermiResult(
            samples=combined,
            p10=float(quantiles[0]),
            p50=float(quantiles[1]),
            p90=float(quantiles[2]),
            mean=float(np.mean(combined)),
            sampling=sampling,
            quantile_method=SIMULATION_QUANTILE_METHOD,
        )

    def monte_carlo_comonotonic(
        self,
        seed: int | None = None,
        n: int | None = None,
        *,
        sampling: str = "random",
    ) -> FermiResult:
        """Perfectly-correlated (comonotonic) Monte-Carlo: a single shared quantile
        drives every factor.

        This is the opposite extreme to :meth:`monte_carlo`'s independence
        assumption. It is a dependence stress scenario, not a theorem that every
        realized quantile width must fall between the two displayed widths.
        Reporting both makes the dependence assumption visible rather than
        asserting one invented width.
        """
        seed = SIMULATION_DEFAULT_SEED if seed is None else seed
        n = SIMULATION_FERMI_SAMPLE_SIZE if n is None else n
        rng = np.random.default_rng(seed)
        u = sample_uniforms(rng, n, method=sampling)  # one shared quantile per draw
        draws = np.empty((n, len(self.factors)), dtype=float)
        for j, f in enumerate(self.factors):
            if f.low == f.high:
                draws[:, j] = f.mid
            else:
                draws[:, j] = _triangular_ppf(u, f.low, f.mid, f.high)
        combined = np.asarray(self._combine(draws, axis=1), dtype=float) * self.scale
        quantiles = np.percentile(
            combined, [10, 50, 90], method=cast(Any, SIMULATION_QUANTILE_METHOD)
        )
        return FermiResult(
            samples=combined,
            p10=float(quantiles[0]),
            p50=float(quantiles[1]),
            p90=float(quantiles[2]),
            mean=float(np.mean(combined)),
            sampling=sampling,
            quantile_method=SIMULATION_QUANTILE_METHOD,
        )

    def sensitivity(self) -> list[tuple[str, float]]:
        """Tornado ranking: each factor's output swing with others held at mid.

        Returns ``[(factor_id, swing), ...]`` sorted by swing descending.
        """
        mids = {f.id: f.mid for f in self.factors}
        ranking: list[tuple[str, float]] = []
        for f in self.factors:
            low_vals = np.array([(f.low if g.id == f.id else mids[g.id]) for g in self.factors])
            high_vals = np.array([(f.high if g.id == f.id else mids[g.id]) for g in self.factors])
            out_low = float(self._combine(low_vals))
            out_high = float(self._combine(high_vals))
            ranking.append((f.id, abs(out_high - out_low)))
        return sorted(ranking, key=lambda t: t[1], reverse=True)

    def solve_factor_for(self, factor_id: str, target_output: float) -> float:
        """Inverse of :meth:`estimate`: the value ``factor_id`` must take (others held
        at their mid) for the point estimate to equal ``target_output``.

        Turns the Fermi around for diligence — "what would the substitution share have
        to be to justify the $X headline?" Closed-form (no search):

        - ``combine == "product"``: ``x = target / (∏_{g≠f} mid_g · scale)``.
        - ``combine == "sum"``, ``point_method == "linear"``: ``x = target/scale − Σ_{g≠f} mid_g``.

        Raises ``KeyError`` for an unknown factor, ``ValueError`` for the geometric-sum
        case (no unique single-factor inverse) or a degenerate (zero-product) solve.
        """
        if factor_id not in {f.id for f in self.factors}:
            raise KeyError(f"unknown factor {factor_id!r} in model {self.id!r}")
        others = [f for f in self.factors if f.id != factor_id]
        if self.combine == "product":
            denom = float(np.prod([f.mid for f in others])) * self.scale if others else self.scale
            if denom == 0:
                raise ValueError("cannot invert: product of other factors is zero")
            return target_output / denom
        if self.point_method == "linear":  # combine == "sum"
            return target_output / self.scale - float(np.sum([f.mid for f in others]))
        raise ValueError("solve_factor_for is undefined for sum/geometric models")


def _parse_factor(raw: dict) -> Factor:
    if not isinstance(raw, dict):
        raise ValueError("Fermi factor must be a mapping")
    missing = sorted(FERMI_FACTOR_KEYS - set(raw))
    unknown = sorted(set(raw) - FERMI_FACTOR_KEYS)
    if missing:
        raise ValueError(f"Fermi factor missing required keys: {missing}")
    if unknown:
        raise ValueError(f"Fermi factor unknown keys: {unknown}")
    fid = raw["id"]
    if not isinstance(fid, str) or not fid.strip():
        raise ValueError("Fermi factor id must be a non-empty string")
    if not isinstance(raw["name"], str) or not raw["name"].strip():
        raise ValueError(f"factor {fid}.name must be a non-empty string")
    return Factor(
        id=fid,
        name=raw["name"],
        low=float(parse_metric(raw["low"], where=f"factor {fid}.low")),
        mid=float(parse_metric(raw["mid"], where=f"factor {fid}.mid")),
        high=float(parse_metric(raw["high"], where=f"factor {fid}.high")),
    )


def load_fermi_models(path: Path = FERMI_YAML) -> dict[str, FermiModel]:
    """Load all Fermi models keyed by id."""
    data = load_yaml(path, allowed_top_keys=FERMI_TOP_KEYS)
    _validate_meta(data.get("meta"), path)
    raw_models = data.get("models")
    if not isinstance(raw_models, list) or not raw_models:
        raise ValueError(f"{path.name}: no Fermi models defined")
    models: dict[str, FermiModel] = {}
    for raw in raw_models:
        if not isinstance(raw, dict):
            raise ValueError("Fermi model entries must be mappings")
        missing = sorted({"id", "name", "factors"} - set(raw))
        unknown = sorted(set(raw) - FERMI_MODEL_KEYS)
        if missing:
            raise ValueError(f"Fermi model missing required keys: {missing}")
        if unknown:
            raise ValueError(f"Fermi model unknown keys: {unknown}")
        mid = raw["id"]
        if not isinstance(mid, str) or not mid.strip():
            raise ValueError("Fermi model id must be a non-empty string")
        if not isinstance(raw["name"], str) or not raw["name"].strip():
            raise ValueError(f"{mid}.name must be a non-empty string")
        for key in ("description", "unit"):
            if key in raw and (not isinstance(raw[key], str) or not raw[key].strip()):
                raise ValueError(f"{mid}.{key} must be a non-empty string")
        if mid in models:
            raise ValueError(f"duplicate Fermi model id: {mid}")
        factors = raw["factors"]
        if not isinstance(factors, list) or not factors:
            raise ValueError(f"{mid}.factors must be a non-empty list")
        parsed_factors = [_parse_factor(f) for f in factors]
        factor_ids = [factor.id for factor in parsed_factors]
        if len(factor_ids) != len(set(factor_ids)):
            raise ValueError(f"{mid}: duplicate factor ids")
        models[mid] = FermiModel(
            id=mid,
            name=raw["name"],
            description=raw.get("description", ""),
            combine=raw.get("combine", "product"),
            point_method=raw.get("point_method", "geometric"),
            unit=raw.get("unit", ""),
            factors=parsed_factors,
            scale=(
                float(parse_metric(raw["scale"], where=f"{mid}.scale")) if "scale" in raw else 1.0
            ),
        )
    if not models:
        raise ValueError(f"{path.name}: no Fermi models defined")
    return models


def _validate_meta(raw: object, path: Path) -> None:
    if raw is None:
        return
    if not isinstance(raw, dict):
        raise ValueError(f"{path.name}.meta must be a mapping")
    unknown = sorted(set(raw) - FERMI_META_KEYS)
    if unknown:
        raise ValueError(f"{path.name}.meta unknown keys: {unknown}")
    if "note" in raw and (not isinstance(raw["note"], str) or not raw["note"].strip()):
        raise ValueError(f"{path.name}.meta.note must be a non-empty string")
