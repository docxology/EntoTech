"""Fermi estimation engine.

A :class:`FermiModel` decomposes a hard-to-source headline into factors, each with
an explicit ``low/mid/high`` band. It produces a deterministic point estimate, a
reproducible Monte-Carlo distribution, and a sensitivity (tornado) ranking.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .config import load_yaml
from .project_paths import FERMI_YAML
from .provenance import parse_metric

FERMI_TOP_KEYS = {"meta", "models"}
FERMI_MODEL_REQUIRED_KEYS = {"id", "name", "factors"}
FERMI_MODEL_OPTIONAL_KEYS = {"description", "combine", "point_method", "unit", "scale"}
FERMI_FACTOR_KEYS = {"id", "name", "low", "mid", "high"}


def _triangular_ppf(u: np.ndarray, low: float, mid: float, high: float) -> np.ndarray:
    """Inverse CDF (quantile function) of a triangular(low, mid, high) distribution.

    Maps shared uniform draws ``u`` to triangular values — the basis of comonotonic
    sampling, where one quantile drives every factor identically.
    """
    span = high - low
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
        if not (self.low <= self.mid <= self.high):
            raise ValueError(
                f"factor {self.id!r}: require low<=mid<=high, "
                f"got ({self.low}, {self.mid}, {self.high})"
            )


@dataclass(frozen=True)
class FermiResult:
    """Monte-Carlo result with percentiles."""

    samples: np.ndarray
    p10: float
    p50: float
    p90: float
    mean: float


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

    def _combine(self, values: np.ndarray, axis: int | None = None) -> float | np.ndarray:
        if self.combine == "product":
            return np.prod(values, axis=axis)
        return np.sum(values, axis=axis)

    def estimate(self) -> float:
        """Deterministic point estimate — the product-of-mids point, times ``scale``.

        product -> product of mids; sum -> sum of mids. With ``point_method ==
        'geometric'`` and ``combine == 'sum'`` the geometric mean of mids is used.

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
            return float(math.exp(np.mean(np.log(mids)))) * self.scale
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
            return float(math.exp(np.mean(np.log(mids)))) * self.scale
        return sum((f.low + f.mid + f.high) / 3.0 for f in self.factors) * self.scale

    def monte_carlo(self, seed: int = 12345, n: int = 40000) -> FermiResult:
        """Reproducible Monte-Carlo propagation via per-factor triangular sampling."""
        rng = np.random.default_rng(seed)
        draws = np.empty((n, len(self.factors)), dtype=float)
        for j, f in enumerate(self.factors):
            if f.low == f.high:
                draws[:, j] = f.mid
            else:
                draws[:, j] = rng.triangular(f.low, f.mid, f.high, size=n)
        combined = np.asarray(self._combine(draws, axis=1), dtype=float) * self.scale
        return FermiResult(
            samples=combined,
            p10=float(np.percentile(combined, 10)),
            p50=float(np.percentile(combined, 50)),
            p90=float(np.percentile(combined, 90)),
            mean=float(np.mean(combined)),
        )

    def monte_carlo_comonotonic(self, seed: int = 12345, n: int = 40000) -> FermiResult:
        """Perfectly-correlated (comonotonic) Monte-Carlo: a single shared quantile
        drives every factor.

        This is the opposite extreme to :meth:`monte_carlo`'s independence
        assumption. Real factors are partially correlated, so the true band lies
        *between* the independent and comonotonic results — together they honestly
        bracket the uncertainty rather than asserting one invented width.
        """
        rng = np.random.default_rng(seed)
        u = rng.random(n)  # one shared uniform quantile per draw
        draws = np.empty((n, len(self.factors)), dtype=float)
        for j, f in enumerate(self.factors):
            if f.low == f.high:
                draws[:, j] = f.mid
            else:
                draws[:, j] = _triangular_ppf(u, f.low, f.mid, f.high)
        combined = np.asarray(self._combine(draws, axis=1), dtype=float) * self.scale
        return FermiResult(
            samples=combined,
            p10=float(np.percentile(combined, 10)),
            p50=float(np.percentile(combined, 50)),
            p90=float(np.percentile(combined, 90)),
            mean=float(np.mean(combined)),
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
    _require_mapping_keys(raw, FERMI_FACTOR_KEYS, "fermi factor")
    fid = raw["id"]
    return Factor(
        id=fid,
        name=raw.get("name", fid),
        low=float(parse_metric(raw["low"], where=f"factor {fid}.low")),
        mid=float(parse_metric(raw["mid"], where=f"factor {fid}.mid")),
        high=float(parse_metric(raw["high"], where=f"factor {fid}.high")),
    )


def load_fermi_models(path: Path = FERMI_YAML) -> dict[str, FermiModel]:
    """Load all Fermi models keyed by id."""
    data = load_yaml(path, allowed_top_keys=FERMI_TOP_KEYS)
    models: dict[str, FermiModel] = {}
    for raw in data.get("models", []):
        _require_mapping_keys(
            raw, FERMI_MODEL_REQUIRED_KEYS, "fermi model", optional=FERMI_MODEL_OPTIONAL_KEYS
        )
        mid = raw["id"]
        scale = (
            float(parse_metric(raw["scale"], where=f"model {mid}.scale")) if "scale" in raw else 1.0
        )
        models[mid] = FermiModel(
            id=mid,
            name=raw["name"],
            description=raw.get("description", ""),
            combine=raw.get("combine", "product"),
            point_method=raw.get("point_method", "geometric"),
            unit=raw.get("unit", ""),
            factors=[_parse_factor(f) for f in raw["factors"]],
            scale=scale,
        )
    if not models:
        raise ValueError(f"{path.name}: no Fermi models defined")
    return models


def _require_mapping_keys(
    raw: object, required: set[str], where: str, *, optional: set[str] | None = None
) -> None:
    if not isinstance(raw, dict):
        raise ValueError(f"{where} must be a mapping")
    optional = optional or set()
    missing = sorted(required - set(raw))
    if missing:
        raise ValueError(f"{where} missing required keys: {missing}")
    unknown = sorted(set(raw) - required - optional)
    if unknown:
        raise ValueError(f"{where} unknown keys: {unknown}")
