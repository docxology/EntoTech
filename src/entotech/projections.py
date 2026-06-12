"""Market projection engine: CAGR compounding, logistic adoption, TAM/SAM/SOM,
and bear/base/bull scenario bands.

Base market size and CAGR come from :mod:`entotech.sectors` (single source of
truth); this module holds only the math and the extra knobs in
``data/projections.yaml``.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

from .config import load_yaml
from .project_paths import PROJECTIONS_YAML
from .provenance import parse_metric

PROJECTIONS_TOP_KEYS = {"meta", "defaults", "sectors"}
DEFAULTS_KEYS = {"scenarios"}
SCENARIO_KEYS = {"cagr_multiplier", "probability"}
SECTOR_PROJECTION_KEYS = {"tam", "sam", "som", "adoption_ceiling", "t50_year", "steepness"}


def cagr_project(base: float, rate: float, years: int) -> float:
    """Compound ``base`` at annual ``rate`` for ``years``: base*(1+rate)**years."""
    if years < 0:
        raise ValueError("years must be >= 0")
    return base * (1.0 + rate) ** years


def cagr_series(base: float, rate: float, years: int) -> list[float]:
    """Year-by-year trajectory from year 0 (=base) through ``years`` inclusive."""
    return [cagr_project(base, rate, y) for y in range(years + 1)]


def logistic_adoption(
    t: float, ceiling: float, t50: float, steepness: float, floor: float = 0.0
) -> float:
    """Logistic S-curve value at time ``t``.

    Bounded in ``[floor, ceiling]``, equals the midpoint ``(floor+ceiling)/2`` at
    ``t == t50``, monotone increasing in ``t`` for positive ``steepness``.
    """
    if ceiling <= floor:
        raise ValueError("ceiling must exceed floor")
    # Numerically stable sigmoid: avoids math.exp overflow for large |t - t50|.
    x = steepness * (t - t50)
    if x >= 0:
        sigmoid = 1.0 / (1.0 + math.exp(-x))
    else:
        ex = math.exp(x)
        sigmoid = ex / (1.0 + ex)
    return floor + (ceiling - floor) * sigmoid


def logistic_series(
    years: list[float], ceiling: float, t50: float, steepness: float, floor: float = 0.0
) -> list[float]:
    """Logistic adoption value across a list of (absolute or relative) years."""
    return [logistic_adoption(t, ceiling, t50, steepness, floor) for t in years]


def _sigmoid(x: float) -> float:
    """Numerically stable logistic sigmoid (no overflow for large |x|)."""
    if x >= 0:
        return 1.0 / (1.0 + math.exp(-x))
    ex = math.exp(x)
    return ex / (1.0 + ex)


def solve_logistic_floor(
    target_at_t: float, t: float, ceiling: float, t50: float, steepness: float
) -> float:
    """Floor that makes the logistic pass through ``target_at_t`` at time ``t``.

    The logistic is ``floor + (ceiling - floor)·σ`` with ``σ = sigmoid(steepness·(t -
    t50))``. Setting that equal to ``target_at_t`` and solving for the floor gives
    ``floor = (target_at_t - ceiling·σ) / (1 - σ)``. Used to re-anchor the CAGR-vs-
    logistic comparison so the logistic starts exactly at the base-year market
    (otherwise ``floor = market_2024`` puts the curve slightly ABOVE the base year,
    and the two paths do not share a start). Requires ``σ < 1`` (finite ``t``).
    """
    sigma = _sigmoid(steepness * (t - t50))
    denom = 1.0 - sigma
    if abs(denom) < 1e-12:
        raise ValueError("cannot solve floor: sigmoid at t is ~1 (t far above t50)")
    return (target_at_t - ceiling * sigma) / denom


@dataclass(frozen=True)
class TamSamSom:
    """Market funnel; invariant TAM >= SAM >= SOM enforced at construction."""

    tam: float
    sam: float
    som: float

    def __post_init__(self) -> None:
        if not (self.tam >= self.sam >= self.som >= 0):
            raise ValueError(
                f"require TAM>=SAM>=SOM>=0, got TAM={self.tam}, SAM={self.sam}, SOM={self.som}"
            )

    @property
    def sam_share_of_tam(self) -> float:
        return self.sam / self.tam if self.tam else 0.0

    @property
    def som_share_of_sam(self) -> float:
        return self.som / self.sam if self.sam else 0.0


def tam_sam_som(tam: float, sam: float, som: float) -> TamSamSom:
    """Construct a validated TAM/SAM/SOM funnel."""
    return TamSamSom(tam=tam, sam=sam, som=som)


@dataclass(frozen=True)
class ScenarioBand:
    """Bear/base/bull trajectories over a horizon (ordered low<=mid<=high at end)."""

    years: list[int]
    bear: list[float]
    base: list[float]
    bull: list[float]

    def __post_init__(self) -> None:
        if not (self.bear[-1] <= self.base[-1] <= self.bull[-1]):
            raise ValueError("scenario end values must satisfy bear<=base<=bull")


def scenario_band(
    base_value: float,
    base_rate: float,
    years: int,
    *,
    bear_mult: float,
    base_mult: float,
    bull_mult: float,
) -> ScenarioBand:
    """Three CAGR trajectories scaling the base rate by scenario multipliers."""
    if not (bear_mult <= base_mult <= bull_mult):
        raise ValueError("require bear_mult<=base_mult<=bull_mult")
    yr = list(range(years + 1))
    return ScenarioBand(
        years=yr,
        bear=[cagr_project(base_value, base_rate * bear_mult, y) for y in yr],
        base=[cagr_project(base_value, base_rate * base_mult, y) for y in yr],
        bull=[cagr_project(base_value, base_rate * bull_mult, y) for y in yr],
    )


@dataclass(frozen=True)
class SectorProjectionParams:
    """Per-sector projection knobs from projections.yaml."""

    sector_id: str
    funnel: TamSamSom
    adoption_ceiling: float
    t50_year: int
    steepness: float


def load_projection_params(path: Path = PROJECTIONS_YAML) -> dict[str, SectorProjectionParams]:
    """Load per-sector projection params (validates TAM/SAM/SOM)."""
    data = load_yaml(path, allowed_top_keys=PROJECTIONS_TOP_KEYS)
    out: dict[str, SectorProjectionParams] = {}
    for sid, raw in data.get("sectors", {}).items():
        _require_mapping_keys(raw, SECTOR_PROJECTION_KEYS, f"{sid}")
        funnel = tam_sam_som(
            tam=float(parse_metric(raw["tam"], where=f"{sid}.tam")),
            sam=float(parse_metric(raw["sam"], where=f"{sid}.sam")),
            som=float(parse_metric(raw["som"], where=f"{sid}.som")),
        )
        out[sid] = SectorProjectionParams(
            sector_id=sid,
            funnel=funnel,
            adoption_ceiling=float(
                parse_metric(raw["adoption_ceiling"], where=f"{sid}.adoption_ceiling")
            ),
            t50_year=int(float(parse_metric(raw["t50_year"], where=f"{sid}.t50_year"))),
            steepness=float(parse_metric(raw["steepness"], where=f"{sid}.steepness")),
        )
    if not out:
        raise ValueError(f"{path.name}: no sector projection params defined")
    return out


def load_scenario_multipliers(path: Path = PROJECTIONS_YAML) -> dict[str, float]:
    """Load the default bear/base/bull CAGR multipliers."""
    data = load_yaml(path, allowed_top_keys=PROJECTIONS_TOP_KEYS)
    scen = _load_scenarios(data)
    mults = {
        name: float(
            parse_metric(scen[name]["cagr_multiplier"], where=f"scenario {name}.cagr_multiplier")
        )
        for name in ("bear", "base", "bull")
    }
    if not (mults["bear"] <= mults["base"] <= mults["bull"]):
        raise ValueError(f"scenario multipliers must be ordered bear<=base<=bull, got {mults}")
    return mults


def load_scenario_probabilities(path: Path = PROJECTIONS_YAML) -> dict[str, float]:
    """Load the subjective bear/base/bull probability weights (must sum to 1).

    These are an explicit judgment (tag MODEL/low-confidence), not derived — they let
    the framework report a probability-weighted expected value alongside the modal
    base case. Raises if they do not sum to 1 (fail-closed).
    """
    data = load_yaml(path, allowed_top_keys=PROJECTIONS_TOP_KEYS)
    scen = _load_scenarios(data)
    probs = {
        name: float(parse_metric(scen[name]["probability"], where=f"scenario {name}.probability"))
        for name in ("bear", "base", "bull")
    }
    total = sum(probs.values())
    if abs(total - 1.0) > 1e-9:
        raise ValueError(f"scenario probabilities must sum to 1, got {total} ({probs})")
    return probs


def _load_scenarios(data: dict) -> dict[str, dict]:
    defaults = data.get("defaults", {})
    _require_mapping_keys(defaults, DEFAULTS_KEYS, "defaults")
    scen = defaults.get("scenarios", {})
    if not isinstance(scen, dict):
        raise ValueError("defaults.scenarios must be a mapping")
    missing = sorted({"bear", "base", "bull"} - set(scen))
    if missing:
        raise ValueError(f"defaults.scenarios missing required scenarios: {missing}")
    for name, raw in scen.items():
        _require_mapping_keys(raw, SCENARIO_KEYS, f"defaults.scenarios.{name}")
    return scen


def _require_mapping_keys(raw: object, allowed: set[str], where: str) -> None:
    if not isinstance(raw, dict):
        raise ValueError(f"{where} must be a mapping")
    missing = sorted(allowed - set(raw))
    if missing:
        raise ValueError(f"{where} missing required keys: {missing}")
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"{where} unknown keys: {unknown}")
