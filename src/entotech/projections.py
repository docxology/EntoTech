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

from .config import load_yaml, validate_meta
from .methodology import NUMERICAL_TOLERANCE
from .project_paths import PROJECTIONS_YAML
from .provenance import parse_metric

PROJECTIONS_TOP_KEYS = {"meta", "defaults", "sectors"}
PROJECTIONS_META_KEYS = {"base_year", "horizon_year", "note"}
PROJECTION_SECTOR_KEYS = {"tam", "sam", "som", "adoption_ceiling", "t50_year", "steepness"}
SCENARIO_KEYS = {"cagr_multiplier", "probability"}


def _require_finite(value: float, *, function: str, name: str) -> None:
    """Fail closed on a non-finite numeric input, naming the argument and value."""
    if not math.isfinite(value):
        raise ValueError(f"{function}: {name} must be finite, got {value!r}")


def cagr_project(base: float, rate: float, years: int) -> float:
    """Compound ``base`` at annual ``rate`` for ``years``: base*(1+rate)**years."""
    _require_finite(years, function="cagr_project", name="years")
    if years < 0:
        raise ValueError("years must be >= 0")
    _require_finite(base, function="cagr_project", name="base")
    if not math.isfinite(rate) or rate < -1.0:
        raise ValueError(f"cagr_project: rate must be finite and >= -1.0, got {rate!r}")
    return base * (1.0 + rate) ** years


def logistic_adoption(
    t: float, ceiling: float, t50: float, steepness: float, floor: float = 0.0
) -> float:
    """Logistic S-curve value at time ``t``.

    Bounded in ``[floor, ceiling]``, equals the midpoint ``(floor+ceiling)/2`` at
    ``t == t50``, monotone increasing in ``t`` for positive ``steepness``.
    """
    for name, value in (
        ("t", t),
        ("ceiling", ceiling),
        ("t50", t50),
        ("steepness", steepness),
        ("floor", floor),
    ):
        _require_finite(value, function="logistic_adoption", name=name)
    if ceiling <= floor:
        raise ValueError("ceiling must exceed floor")
    # Numerically stable sigmoid shared with solve_logistic_floor (single source
    # so the curve and its inversion can never diverge).
    sigmoid = _sigmoid(steepness * (t - t50))
    return floor + (ceiling - floor) * sigmoid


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
    if abs(denom) < NUMERICAL_TOLERANCE:
        raise ValueError("cannot solve floor: sigmoid at t is ~1 (t far above t50)")
    if target_at_t >= ceiling:
        raise ValueError(
            f"cannot solve logistic floor: target {target_at_t} is not below ceiling "
            f"{ceiling} — a logistic capped at the ceiling cannot start at or above it"
        )
    return (target_at_t - ceiling * sigma) / denom


@dataclass(frozen=True)
class TamSamSom:
    """Market funnel; invariant TAM >= SAM >= SOM enforced at construction."""

    tam: float
    sam: float
    som: float

    def __post_init__(self) -> None:
        if not all(math.isfinite(value) for value in (self.tam, self.sam, self.som)):
            raise ValueError("TAM/SAM/SOM values must be finite")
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
        lengths = {len(self.years), len(self.bear), len(self.base), len(self.bull)}
        if len(lengths) != 1 or not self.years:
            raise ValueError("scenario trajectories must be non-empty and have equal lengths")
        if not all(isinstance(year, int) and not isinstance(year, bool) for year in self.years):
            raise ValueError("scenario years must be integers")
        if not all(math.isfinite(value) for value in [*self.bear, *self.base, *self.bull]):
            raise ValueError("scenario trajectories must be finite")
        if any(year < 0 for year in self.years):
            raise ValueError("scenario years must be non-negative")
        if not all(
            bear <= base <= bull
            for bear, base, bull in zip(self.bear, self.base, self.bull, strict=True)
        ):
            raise ValueError("scenario trajectories must satisfy bear<=base<=bull pointwise")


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
    _validate_meta(data.get("meta"), path)
    raw_sectors = data.get("sectors")
    if not isinstance(raw_sectors, dict):
        raise ValueError(f"{path.name}.sectors must be a mapping")
    out: dict[str, SectorProjectionParams] = {}
    for sid, raw in raw_sectors.items():
        if not isinstance(sid, str) or not sid.strip():
            raise ValueError("projection sector ids must be non-empty strings")
        if not isinstance(raw, dict):
            raise ValueError(f"{sid}: projection parameters must be a mapping")
        missing = sorted(PROJECTION_SECTOR_KEYS - set(raw))
        unknown = sorted(set(raw) - PROJECTION_SECTOR_KEYS)
        if missing:
            raise ValueError(f"{sid} missing required projection keys: {missing}")
        if unknown:
            raise ValueError(f"{sid} unknown projection keys: {unknown}")
        if sid in out:
            raise ValueError(f"duplicate projection sector id: {sid}")
        funnel = tam_sam_som(
            tam=float(parse_metric(raw["tam"], where=f"{sid}.tam")),
            sam=float(parse_metric(raw["sam"], where=f"{sid}.sam")),
            som=float(parse_metric(raw["som"], where=f"{sid}.som")),
        )
        adoption_ceiling = float(
            parse_metric(raw["adoption_ceiling"], where=f"{sid}.adoption_ceiling")
        )
        t50_metric = parse_metric(raw["t50_year"], where=f"{sid}.t50_year")
        t50_value = float(t50_metric)
        steepness = float(parse_metric(raw["steepness"], where=f"{sid}.steepness"))
        if adoption_ceiling <= 0.0 or t50_value != int(t50_value) or steepness <= 0.0:
            raise ValueError(
                f"{sid}: adoption_ceiling must be positive, t50_year integral, "
                "and steepness positive"
            )
        if funnel.som > adoption_ceiling:
            raise ValueError(
                f"{sid}: som ({funnel.som}) must not exceed adoption_ceiling "
                f"({adoption_ceiling}) — a logistic curve capped at the ceiling can "
                "never reach the claimed SOM"
            )
        out[sid] = SectorProjectionParams(
            sector_id=sid,
            funnel=funnel,
            adoption_ceiling=adoption_ceiling,
            t50_year=int(t50_value),
            steepness=steepness,
        )
    if not out:
        raise ValueError(f"{path.name}: no sector projection params defined")
    return out


def load_scenario_multipliers(path: Path = PROJECTIONS_YAML) -> dict[str, float]:
    """Load the default bear/base/bull CAGR multipliers."""
    data = load_yaml(path, allowed_top_keys=PROJECTIONS_TOP_KEYS)
    _validate_meta(data.get("meta"), path)
    scen = _scenario_rows(data, required_keys={"cagr_multiplier"})
    mults = {
        name: float(parse_metric(scen[name]["cagr_multiplier"], where=f"{name}.cagr_multiplier"))
        for name in ("bear", "base", "bull")
    }
    if any(value < 0 for value in mults.values()):
        raise ValueError(f"scenario multipliers must be non-negative, got {mults}")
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
    _validate_meta(data.get("meta"), path)
    scen = _scenario_rows(data, required_keys=SCENARIO_KEYS)
    probs = {
        name: float(parse_metric(scen[name]["probability"], where=f"{name}.probability"))
        for name in ("bear", "base", "bull")
    }
    if any(not 0.0 <= value <= 1.0 for value in probs.values()):
        raise ValueError(f"scenario probabilities must be in [0,1], got {probs}")
    total = sum(probs.values())
    if abs(total - 1.0) > 1e-9:
        raise ValueError(f"scenario probabilities must sum to 1, got {total} ({probs})")
    return probs


def _scenario_rows(data: dict, *, required_keys: set[str]) -> dict[str, dict]:
    """Return the three scenario mappings with a clear schema error."""
    defaults = data.get("defaults")
    if not isinstance(defaults, dict) or not isinstance(defaults.get("scenarios"), dict):
        raise ValueError("projections.yaml defaults.scenarios must be a mapping")
    scenarios = defaults["scenarios"]
    unknown_defaults = sorted(set(defaults) - {"scenarios"})
    if unknown_defaults:
        raise ValueError(f"projections.yaml defaults unknown keys: {unknown_defaults}")
    expected = {"bear", "base", "bull"}
    missing = expected - set(scenarios)
    if missing:
        raise ValueError(f"scenario definitions missing: {sorted(missing)}")
    unknown = set(scenarios) - expected
    if unknown:
        raise ValueError(f"scenario definitions unknown: {sorted(unknown)}")
    out: dict[str, dict] = {}
    for name in expected:
        row = scenarios[name]
        if not isinstance(row, dict):
            raise ValueError(f"scenario {name} must be a mapping")
        missing_row = sorted(required_keys - set(row))
        unknown_row = sorted(set(row) - SCENARIO_KEYS)
        if missing_row:
            raise ValueError(f"scenario {name} missing keys: {missing_row}")
        if unknown_row:
            raise ValueError(f"scenario {name} unknown keys: {unknown_row}")
        out[name] = row
    return out


def _validate_meta(raw: object, path: Path) -> None:
    validate_meta(
        raw,
        PROJECTIONS_META_KEYS,
        path,
        string_keys={"note"},
        int_keys={"base_year", "horizon_year"},
    )
