"""Provenance-bearing methodological configuration.

Market values live in the sector/projection/Fermi YAML files. This module loads
the local methodology knobs that shape how the engines evaluate those values:
projection horizon, risk defaults, evidence freshness, and audit thresholds.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .config import load_yaml
from .project_paths import METHODOLOGY_YAML
from .provenance import Provenance, parse_metric

METHODOLOGY_TOP_KEYS = {"meta", "time", "portfolio", "projection", "evidence"}
TIME_KEYS = {"base_year", "horizon_year"}
PORTFOLIO_KEYS = {
    "confidence_risk",
    "maturity_weight_default",
    "return_weight_default",
    "risk_epsilon",
    "one_percentage_point_shock",
    "risk_floor_default",
    "max_weight_default",
    "return_ceiling_default",
}
PROJECTION_KEYS = {"saturation_horizon_year"}
EVIDENCE_KEYS = {
    "source_stale_after_days",
    "source_type_rank",
    "confidence_rank",
    "diligence_gate_topics",
    "recalibration_decisions",
    "depth_thresholds",
}
DEPTH_THRESHOLD_KEYS = {
    "min_records_per_sector",
    "min_topics_per_sector",
    "min_source_types_per_sector",
    "min_high_confidence_per_sector",
}


@dataclass(frozen=True)
class MethodologyConfig:
    """Parsed methodology constants with provenance enforced at load time."""

    base_year: int
    horizon_year: int
    confidence_risk: dict[str, float]
    maturity_weight_default: float
    return_weight_default: float
    risk_epsilon: float
    one_percentage_point_shock: float
    risk_floor_default: float
    max_weight_default: float
    return_ceiling_default: float
    saturation_horizon_year: int
    source_stale_after_days: int
    source_type_rank: dict[str, int]
    confidence_rank: dict[str, int]
    diligence_gate_topics: frozenset[str]
    recalibration_decisions: frozenset[str]
    evidence_min_records_per_sector: int
    evidence_min_topics_per_sector: int
    evidence_min_source_types_per_sector: int
    evidence_min_high_confidence_per_sector: int

    @property
    def horizon_years(self) -> int:
        """Projection span in years."""
        return self.horizon_year - self.base_year


def load_methodology_config(path: Path = METHODOLOGY_YAML) -> MethodologyConfig:
    """Load and validate ``data/methodology.yaml``."""
    data = load_yaml(path, allowed_top_keys=METHODOLOGY_TOP_KEYS)
    time = _mapping(data, "time", TIME_KEYS)
    portfolio = _mapping(data, "portfolio", PORTFOLIO_KEYS)
    projection = _mapping(data, "projection", PROJECTION_KEYS)
    evidence = _mapping(data, "evidence", EVIDENCE_KEYS)
    depth = _mapping(evidence, "depth_thresholds", DEPTH_THRESHOLD_KEYS)

    config = MethodologyConfig(
        base_year=_metric_int(time["base_year"], "time.base_year"),
        horizon_year=_metric_int(time["horizon_year"], "time.horizon_year"),
        confidence_risk=_metric_float_map(
            portfolio["confidence_risk"], "portfolio.confidence_risk"
        ),
        maturity_weight_default=_metric_float(
            portfolio["maturity_weight_default"], "portfolio.maturity_weight_default"
        ),
        return_weight_default=_metric_float(
            portfolio["return_weight_default"], "portfolio.return_weight_default"
        ),
        risk_epsilon=_metric_float(portfolio["risk_epsilon"], "portfolio.risk_epsilon"),
        one_percentage_point_shock=_metric_float(
            portfolio["one_percentage_point_shock"], "portfolio.one_percentage_point_shock"
        ),
        risk_floor_default=_metric_float(
            portfolio["risk_floor_default"], "portfolio.risk_floor_default"
        ),
        max_weight_default=_metric_float(
            portfolio["max_weight_default"], "portfolio.max_weight_default"
        ),
        return_ceiling_default=_metric_float(
            portfolio["return_ceiling_default"], "portfolio.return_ceiling_default"
        ),
        saturation_horizon_year=_metric_int(
            projection["saturation_horizon_year"], "projection.saturation_horizon_year"
        ),
        source_stale_after_days=_metric_int(
            evidence["source_stale_after_days"], "evidence.source_stale_after_days"
        ),
        source_type_rank=_metric_int_map(evidence["source_type_rank"], "evidence.source_type_rank"),
        confidence_rank=_metric_int_map(evidence["confidence_rank"], "evidence.confidence_rank"),
        diligence_gate_topics=_string_values(
            evidence["diligence_gate_topics"], "evidence.diligence_gate_topics"
        ),
        recalibration_decisions=_string_values(
            evidence["recalibration_decisions"], "evidence.recalibration_decisions"
        ),
        evidence_min_records_per_sector=_metric_int(
            depth["min_records_per_sector"], "evidence.depth_thresholds.min_records_per_sector"
        ),
        evidence_min_topics_per_sector=_metric_int(
            depth["min_topics_per_sector"], "evidence.depth_thresholds.min_topics_per_sector"
        ),
        evidence_min_source_types_per_sector=_metric_int(
            depth["min_source_types_per_sector"],
            "evidence.depth_thresholds.min_source_types_per_sector",
        ),
        evidence_min_high_confidence_per_sector=_metric_int(
            depth["min_high_confidence_per_sector"],
            "evidence.depth_thresholds.min_high_confidence_per_sector",
        ),
    )
    if config.horizon_year <= config.base_year:
        raise ValueError("time.horizon_year must exceed time.base_year")
    if config.saturation_horizon_year < config.horizon_year:
        raise ValueError("projection.saturation_horizon_year must be >= time.horizon_year")
    return config


def _mapping(raw: dict[str, Any], key: str, allowed: set[str]) -> dict[str, Any]:
    value = raw.get(key)
    if not isinstance(value, dict):
        raise ValueError(f"{key} must be a mapping")
    missing = sorted(allowed - set(value))
    if missing:
        raise ValueError(f"{key} missing required keys: {missing}")
    unknown = sorted(set(value) - allowed)
    if unknown:
        raise ValueError(f"{key} unknown keys: {unknown}")
    return value


def _metric_float(raw: object, where: str) -> float:
    if not isinstance(raw, dict):
        raise ValueError(f"{where} must be a metric mapping")
    return float(parse_metric(raw, where=where))


def _metric_int(raw: object, where: str) -> int:
    if not isinstance(raw, dict):
        raise ValueError(f"{where} must be a metric mapping")
    return int(float(parse_metric(raw, where=where)))


def _metric_float_map(raw: object, where: str) -> dict[str, float]:
    if not isinstance(raw, dict) or not raw:
        raise ValueError(f"{where} must be a non-empty mapping")
    return {str(key): _metric_float(value, f"{where}.{key}") for key, value in raw.items()}


def _metric_int_map(raw: object, where: str) -> dict[str, int]:
    if not isinstance(raw, dict) or not raw:
        raise ValueError(f"{where} must be a non-empty mapping")
    return {str(key): _metric_int(value, f"{where}.{key}") for key, value in raw.items()}


def _string_values(raw: object, where: str) -> frozenset[str]:
    if not isinstance(raw, dict):
        raise ValueError(f"{where} must be a mapping")
    missing = [key for key in ("values", "source", "confidence", "tag") if key not in raw]
    if missing:
        raise ValueError(f"{where} missing required keys: {missing}")
    unknown = sorted(set(raw) - {"values", "source", "confidence", "tag"})
    if unknown:
        raise ValueError(f"{where} unknown keys: {unknown}")
    Provenance(source=raw["source"], confidence=raw["confidence"], tag=raw["tag"])
    values = raw["values"]
    if not isinstance(values, list) or not all(
        isinstance(value, str) and value for value in values
    ):
        raise ValueError(f"{where}.values must be a list of non-empty strings")
    return frozenset(values)


METHODOLOGY = load_methodology_config()
BASE_YEAR = METHODOLOGY.base_year
HORIZON_YEAR = METHODOLOGY.horizon_year
HORIZON_YEARS = METHODOLOGY.horizon_years
CONFIDENCE_RISK = METHODOLOGY.confidence_risk
MATURITY_WEIGHT_DEFAULT = METHODOLOGY.maturity_weight_default
RETURN_WEIGHT_DEFAULT = METHODOLOGY.return_weight_default
RISK_EPS = METHODOLOGY.risk_epsilon
ONE_PCT_SHOCK = METHODOLOGY.one_percentage_point_shock
RISK_FLOOR_DEFAULT = METHODOLOGY.risk_floor_default
MAX_WEIGHT_DEFAULT = METHODOLOGY.max_weight_default
RETURN_CEILING_DEFAULT = METHODOLOGY.return_ceiling_default
SATURATION_HORIZON_YEAR = METHODOLOGY.saturation_horizon_year
SOURCE_STALE_AFTER_DAYS = METHODOLOGY.source_stale_after_days
SOURCE_TYPE_RANK = METHODOLOGY.source_type_rank
CONFIDENCE_RANK = METHODOLOGY.confidence_rank
DILIGENCE_GATE_TOPICS = METHODOLOGY.diligence_gate_topics
RECALIBRATION_DECISIONS = METHODOLOGY.recalibration_decisions
EVIDENCE_MIN_RECORDS_PER_SECTOR = METHODOLOGY.evidence_min_records_per_sector
EVIDENCE_MIN_TOPICS_PER_SECTOR = METHODOLOGY.evidence_min_topics_per_sector
EVIDENCE_MIN_SOURCE_TYPES_PER_SECTOR = METHODOLOGY.evidence_min_source_types_per_sector
EVIDENCE_MIN_HIGH_CONFIDENCE_PER_SECTOR = METHODOLOGY.evidence_min_high_confidence_per_sector
