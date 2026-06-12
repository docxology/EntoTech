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
SUBSECTOR_KEYS = {"id", "name", "market_size_2024", "cagr"}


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
    _reject_unknown_keys(raw, SUBSECTOR_KEYS, "subsector")
    sid = raw["id"]
    return Subsector(
        id=sid,
        name=raw["name"],
        market_size_2024_metric=parse_metric(
            raw["market_size_2024"], where=f"subsector {sid}.market_size_2024"
        ),
        cagr_metric=parse_metric(raw["cagr"], where=f"subsector {sid}.cagr"),
    )


def _parse_sector(raw: dict) -> Sector:
    _reject_unknown_keys(raw, SECTOR_KEYS, "sector")
    sid = raw["id"]
    return Sector(
        id=sid,
        name=raw["name"],
        description=raw.get("description", ""),
        market_size_2024_metric=parse_metric(
            raw["market_size_2024"], where=f"sector {sid}.market_size_2024"
        ),
        cagr_metric=parse_metric(raw["cagr"], where=f"sector {sid}.cagr"),
        trl_metric=parse_metric(raw["trl"], where=f"sector {sid}.trl"),
        players=list(raw.get("players", [])),
        business_models=list(raw.get("business_models", [])),
        drivers=list(raw.get("drivers", [])),
        risks=list(raw.get("risks", [])),
        subsectors=[_parse_subsector(s) for s in raw.get("subsectors", [])],
        frontier=bool(raw.get("frontier", False)),
    )


def load_sectors(path: Path = SECTORS_YAML) -> list[Sector]:
    """Load and validate all sectors from YAML."""
    data = load_yaml(path, allowed_top_keys=SECTORS_TOP_KEYS)
    raw_sectors = data.get("sectors", [])
    if not raw_sectors:
        raise ValueError(f"{path.name}: no sectors defined")
    sectors = [_parse_sector(s) for s in raw_sectors]
    ids = [s.id for s in sectors]
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        raise ValueError(f"duplicate sector ids: {sorted(dupes)}")
    return sectors


def _reject_unknown_keys(raw: object, allowed: set[str], where: str) -> None:
    if not isinstance(raw, dict):
        raise ValueError(f"{where} must be a mapping")
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"{where} unknown keys: {unknown}")


def total_market_2024(sectors: list[Sector]) -> float:
    """Aggregate 2024 market across all sectors (USD millions)."""
    return sum(s.market_size_2024 for s in sectors)
