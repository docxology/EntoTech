"""Sector / subsector model loaded from ``data/sectors.yaml``.

All numbers are :class:`~entotech.provenance.Metric` objects — no figure is a bare
literal. Convenience scalar accessors (``market_size_2024``) unwrap the metric for
calculation while ``*_metric`` retains provenance.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .config import load_yaml
from .project_paths import SECTORS_YAML
from .provenance import Metric, parse_metric

SECTORS_TOP_KEYS = {"meta", "sectors"}
SECTOR_META_KEYS = {"unit", "base_year", "horizon_year", "note"}
SUBSECTOR_KEYS = {"id", "name", "market_size_2024", "cagr"}
SECTOR_KEYS = {
    "id",
    "name",
    "description",
    "market_size_2024",
    "cagr",
    "trl",
    "players",
    "business_models",
    "drivers",
    "risks",
    "subsectors",
    "frontier",
}


@dataclass(frozen=True)
class Subsector:
    """A subsector within a sector."""

    id: str
    name: str
    market_size_2024_metric: Metric
    cagr_metric: Metric

    @property
    def market_size_2024(self) -> float:
        return float(self.market_size_2024_metric)

    @property
    def cagr(self) -> float:
        return float(self.cagr_metric)


@dataclass(frozen=True)
class Sector:
    """A top-level EntoTech sector."""

    id: str
    name: str
    description: str
    market_size_2024_metric: Metric
    cagr_metric: Metric
    trl_metric: Metric
    players: list[str]
    business_models: list[str]
    drivers: list[str]
    risks: list[str]
    subsectors: list[Subsector] = field(default_factory=list)
    frontier: bool = False  # True for speculative/emerging sectors (low TRL, unproven)

    @property
    def market_size_2024(self) -> float:
        return float(self.market_size_2024_metric)

    @property
    def cagr(self) -> float:
        return float(self.cagr_metric)

    @property
    def trl(self) -> int:
        return int(float(self.trl_metric))

    def projected(self, years: int) -> float:
        """Base-CAGR market size ``years`` after 2024: ``market_2024·(1+cagr)**years``.

        The single source for the unbounded-CAGR projection (the optimistic upper
        rail); de-duplicates the formula repeated across the aggregate methods.
        """
        return self.market_size_2024 * (1.0 + self.cagr) ** years

    def all_metrics(self) -> list[Metric]:
        """Every numeric metric in this sector (for provenance audits)."""
        metrics = [self.market_size_2024_metric, self.cagr_metric, self.trl_metric]
        for sub in self.subsectors:
            metrics.extend([sub.market_size_2024_metric, sub.cagr_metric])
        return metrics

    def subsector_market_total(self) -> float:
        """Sum of subsector 2024 markets (need not equal the sector figure)."""
        return sum(s.market_size_2024 for s in self.subsectors)


def _parse_subsector(raw: dict) -> Subsector:
    if not isinstance(raw, dict):
        raise ValueError("subsector must be a mapping")
    missing = sorted(SUBSECTOR_KEYS - set(raw))
    unknown = sorted(set(raw) - SUBSECTOR_KEYS)
    if missing:
        raise ValueError(f"subsector missing required keys: {missing}")
    if unknown:
        raise ValueError(f"subsector unknown keys: {unknown}")
    sid = raw["id"]
    if (
        not isinstance(sid, str)
        or not sid.strip()
        or not isinstance(raw["name"], str)
        or not raw["name"].strip()
    ):
        raise ValueError("subsector id and name must be non-empty strings")
    return Subsector(
        id=sid,
        name=raw["name"],
        market_size_2024_metric=parse_metric(
            raw["market_size_2024"], where=f"subsector {sid}.market_size_2024"
        ),
        cagr_metric=parse_metric(raw["cagr"], where=f"subsector {sid}.cagr"),
    )


def _parse_sector(raw: dict) -> Sector:
    if not isinstance(raw, dict):
        raise ValueError("sector must be a mapping")
    required = {"id", "name", "market_size_2024", "cagr", "trl"}
    missing = sorted(required - set(raw))
    unknown = sorted(set(raw) - SECTOR_KEYS)
    if missing:
        raise ValueError(f"sector missing required keys: {missing}")
    if unknown:
        raise ValueError(f"sector unknown keys: {unknown}")
    sid = raw["id"]
    if (
        not isinstance(sid, str)
        or not sid.strip()
        or not isinstance(raw["name"], str)
        or not raw["name"].strip()
    ):
        raise ValueError("sector id and name must be non-empty strings")
    if "description" in raw and (
        not isinstance(raw["description"], str) or not raw["description"].strip()
    ):
        raise ValueError(f"sector {sid}.description must be a non-empty string")
    raw_subsectors = raw.get("subsectors", [])
    if not isinstance(raw_subsectors, list):
        raise ValueError(f"sector {sid}.subsectors must be a list")
    subsectors = [_parse_subsector(s) for s in raw_subsectors]
    sub_ids = [s.id for s in subsectors]
    if len(sub_ids) != len(set(sub_ids)):
        raise ValueError(f"sector {sid}: duplicate subsector ids")
    lists = {
        key: _string_list(raw.get(key, []), f"sector {sid}.{key}")
        for key in ("players", "business_models", "drivers", "risks")
    }
    frontier = raw.get("frontier", False)
    if not isinstance(frontier, bool):
        raise ValueError(f"sector {sid}.frontier must be boolean")
    return Sector(
        id=sid,
        name=raw["name"],
        description=raw.get("description", ""),
        market_size_2024_metric=parse_metric(
            raw["market_size_2024"], where=f"sector {sid}.market_size_2024"
        ),
        cagr_metric=parse_metric(raw["cagr"], where=f"sector {sid}.cagr"),
        trl_metric=parse_metric(raw["trl"], where=f"sector {sid}.trl"),
        players=lists["players"],
        business_models=lists["business_models"],
        drivers=lists["drivers"],
        risks=lists["risks"],
        subsectors=subsectors,
        frontier=frontier,
    )


def load_sectors(path: Path = SECTORS_YAML) -> list[Sector]:
    """Load and validate all sectors from YAML."""
    data = load_yaml(path, allowed_top_keys=SECTORS_TOP_KEYS)
    _validate_meta(data.get("meta"), path)
    raw_sectors = data.get("sectors", [])
    if not isinstance(raw_sectors, list) or not raw_sectors:
        raise ValueError(f"{path.name}: no sectors defined")
    sectors = [_parse_sector(s) for s in raw_sectors]
    ids = [s.id for s in sectors]
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        raise ValueError(f"duplicate sector ids: {sorted(dupes)}")
    return sectors


def _string_list(raw: object, where: str) -> list[str]:
    if not isinstance(raw, list) or not all(isinstance(item, str) and item.strip() for item in raw):
        raise ValueError(f"{where} must be a list of non-empty strings")
    return list(raw)


def _validate_meta(raw: object, path: Path) -> None:
    if raw is None:
        return
    if not isinstance(raw, dict):
        raise ValueError(f"{path.name}.meta must be a mapping")
    unknown = sorted(set(raw) - SECTOR_META_KEYS)
    if unknown:
        raise ValueError(f"{path.name}.meta unknown keys: {unknown}")
    if "unit" in raw and (not isinstance(raw["unit"], str) or not raw["unit"].strip()):
        raise ValueError(f"{path.name}.meta.unit must be a non-empty string")
    if "note" in raw and (not isinstance(raw["note"], str) or not raw["note"].strip()):
        raise ValueError(f"{path.name}.meta.note must be a non-empty string")
    for key in ("base_year", "horizon_year"):
        if key in raw and (isinstance(raw[key], bool) or not isinstance(raw[key], int)):
            raise ValueError(f"{path.name}.meta.{key} must be an integer")


def total_market_2024(sectors: list[Sector]) -> float:
    """Aggregate 2024 market across all sectors (USD millions)."""
    return sum(s.market_size_2024 for s in sectors)
