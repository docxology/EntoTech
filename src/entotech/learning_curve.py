"""Experience-curve (Wright's law) cost modeling for the price-parity question.

The single most load-bearing assumption in the feed thesis is whether insect meal can
reach price parity with the incumbent it substitutes (fishmeal/soy). Elsewhere that is
encoded only as a hand-asserted ``substitution share``. This module models it
*mechanistically*: under Wright's law, unit cost falls by a fixed ``learning_rate``
for every doubling of cumulative production, ``cost(cum) = cost0·(cum/cum0)**b`` with
``b = log2(1 − learning_rate) < 0``. From that we solve the cumulative volume — and,
given a production-growth trajectory, the *year* — at which cost crosses the benchmark
price. Every input is a disclosed ESTIMATE in ``data/learning_curves.yaml``; the value
is the structure (which lever moves parity), not a forecast.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

from .config import load_yaml
from .methodology import BASE_YEAR, SATURATION_HORIZON_YEAR
from .project_paths import DATA_DIR
from .provenance import parse_metric

LEARNING_CURVES_YAML = DATA_DIR / "learning_curves.yaml"
LEARNING_TOP_KEYS = {"meta", "curves"}
LEARNING_CURVE_KEYS = {
    "id",
    "name",
    "initial_cost_usd_per_t",
    "benchmark_price_usd_per_t",
    "learning_rate",
    "cumulative_2024_kt",
    "annual_2024_kt",
    "volume_cagr",
}


def wright_exponent(learning_rate: float) -> float:
    """Wright's-law exponent ``b = log2(1 − learning_rate)`` (negative for lr in (0,1))."""
    if not 0.0 < learning_rate < 1.0:
        raise ValueError(f"learning_rate must be in (0, 1), got {learning_rate}")
    return math.log2(1.0 - learning_rate)


def wright_cost(cost0: float, cum0: float, cum: float, learning_rate: float) -> float:
    """Unit cost at cumulative volume ``cum`` given the anchor ``(cost0, cum0)``."""
    if cum0 <= 0 or cum <= 0:
        raise ValueError("cumulative volumes must be positive")
    return cost0 * (cum / cum0) ** wright_exponent(learning_rate)


def doublings_to_parity(cost0: float, benchmark: float, learning_rate: float) -> float:
    """Cumulative-volume doublings for cost to fall from ``cost0`` to ``benchmark``.

    Each doubling multiplies cost by ``(1 − learning_rate)``; returns 0 if already at
    or below the benchmark.
    """
    if cost0 <= benchmark:
        return 0.0
    return math.log(benchmark / cost0) / math.log(1.0 - learning_rate)


def parity_cumulative(cost0: float, cum0: float, benchmark: float, learning_rate: float) -> float:
    """Cumulative volume at which ``wright_cost`` first equals ``benchmark``."""
    return cum0 * 2.0 ** doublings_to_parity(cost0, benchmark, learning_rate)


@dataclass(frozen=True)
class LearningCurve:
    """One experience curve: anchor cost/volume, learning rate, benchmark, growth."""

    id: str
    name: str
    initial_cost_usd_per_t: float
    benchmark_price_usd_per_t: float
    learning_rate: float
    cumulative_2024_kt: float
    annual_2024_kt: float
    volume_cagr: float
    base_year: int = BASE_YEAR

    def cost_in_year(self, year: int) -> float:
        """Modeled unit cost in ``year``, via cumulative production under volume growth."""
        return wright_cost(
            self.initial_cost_usd_per_t,
            self.cumulative_2024_kt,
            self.cumulative_kt(year),
            self.learning_rate,
        )

    def cumulative_kt(self, year: int) -> float:
        """Cumulative production (kt) by ``year``: 2024 stock + the compounding annual flow."""
        t = year - self.base_year
        if t <= 0:
            return self.cumulative_2024_kt
        g = self.volume_cagr
        # Σ_{k=1..t} annual·(1+g)^k  (production after the base year), + base-year stock.
        if g > 0:
            flow = self.annual_2024_kt * ((1.0 + g) ** (t + 1) - (1.0 + g)) / g
        else:
            flow = self.annual_2024_kt * t
        return self.cumulative_2024_kt + flow

    def parity_year(self, max_year: int = SATURATION_HORIZON_YEAR) -> int | None:
        """First year the modeled cost reaches/undercuts the benchmark, or ``None``."""
        if self.initial_cost_usd_per_t <= self.benchmark_price_usd_per_t:
            return self.base_year
        for year in range(self.base_year, max_year + 1):
            if self.cost_in_year(year) <= self.benchmark_price_usd_per_t:
                return year
        return None

    def doublings_to_parity(self) -> float:
        return doublings_to_parity(
            self.initial_cost_usd_per_t, self.benchmark_price_usd_per_t, self.learning_rate
        )


def _parse(raw: dict) -> LearningCurve:
    _reject_unknown_keys(raw, LEARNING_CURVE_KEYS, "learning curve")
    cid = raw["id"]

    def num(key: str) -> float:
        return float(parse_metric(raw[key], where=f"{cid}.{key}"))

    return LearningCurve(
        id=cid,
        name=raw.get("name", cid),
        initial_cost_usd_per_t=num("initial_cost_usd_per_t"),
        benchmark_price_usd_per_t=num("benchmark_price_usd_per_t"),
        learning_rate=num("learning_rate"),
        cumulative_2024_kt=num("cumulative_2024_kt"),
        annual_2024_kt=num("annual_2024_kt"),
        volume_cagr=num("volume_cagr"),
    )


def load_learning_curves(path: Path = LEARNING_CURVES_YAML) -> dict[str, LearningCurve]:
    """Load all experience curves keyed by id."""
    data = load_yaml(path, allowed_top_keys=LEARNING_TOP_KEYS)
    curves = {raw["id"]: _parse(raw) for raw in data.get("curves", [])}
    if not curves:
        raise ValueError(f"{path.name}: no learning curves defined")
    return curves


def _reject_unknown_keys(raw: object, allowed: set[str], where: str) -> None:
    if not isinstance(raw, dict):
        raise ValueError(f"{where} must be a mapping")
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"{where} unknown keys: {unknown}")
