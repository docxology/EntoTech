"""Provenance-bearing methodological configuration.

Market values live in the sector/projection/Fermi YAML files. This module loads
the local methodology knobs that shape how the engines evaluate those values:
projection horizon, risk defaults, evidence freshness, and audit thresholds.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .config import load_yaml
from .project_paths import METHODOLOGY_YAML
from .provenance import Provenance, parse_metric

METHODOLOGY_TOP_KEYS = {"meta", "time", "portfolio", "projection", "simulation", "evidence"}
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
SIMULATION_KEYS = {
    "default_seed",
    "fermi_sample_size",
    "aggregate_sample_size",
    "diagnostic_batch_count",
    "confidence_level",
    "relative_mcse_target",
    "quantile_stability_target",
    "quantile_method",
}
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
    simulation_default_seed: int
    simulation_fermi_sample_size: int
    simulation_aggregate_sample_size: int
    simulation_diagnostic_batch_count: int
    simulation_confidence_level: float
    simulation_relative_mcse_target: float
    simulation_quantile_stability_target: float
    simulation_quantile_method: str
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
    simulation = _mapping(data, "simulation", SIMULATION_KEYS)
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
        simulation_default_seed=_metric_int(
            simulation["default_seed"], "simulation.default_seed"
        ),
        simulation_fermi_sample_size=_metric_int(
            simulation["fermi_sample_size"], "simulation.fermi_sample_size"
        ),
        simulation_aggregate_sample_size=_metric_int(
            simulation["aggregate_sample_size"], "simulation.aggregate_sample_size"
        ),
        simulation_diagnostic_batch_count=_metric_int(
            simulation["diagnostic_batch_count"], "simulation.diagnostic_batch_count"
        ),
        simulation_confidence_level=_metric_float(
            simulation["confidence_level"], "simulation.confidence_level"
        ),
        simulation_relative_mcse_target=_metric_float(
            simulation["relative_mcse_target"], "simulation.relative_mcse_target"
        ),
        simulation_quantile_stability_target=_metric_float(
            simulation["quantile_stability_target"], "simulation.quantile_stability_target"
        ),
        simulation_quantile_method=_provenance_string(
            simulation["quantile_method"], "simulation.quantile_method"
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
    if config.simulation_default_seed < 0:
        raise ValueError("simulation.default_seed must be non-negative")
    if config.simulation_fermi_sample_size < 2 or config.simulation_aggregate_sample_size < 2:
        raise ValueError("simulation sample sizes must be >= 2")
    if config.simulation_diagnostic_batch_count < 2:
        raise ValueError("simulation.diagnostic_batch_count must be >= 2")
    if not 0.0 < config.simulation_confidence_level < 1.0:
        raise ValueError("simulation.confidence_level must be in (0, 1)")
    if config.simulation_fermi_sample_size % config.simulation_diagnostic_batch_count:
        raise ValueError("simulation.fermi_sample_size must divide evenly into diagnostic batches")
    if config.simulation_aggregate_sample_size % config.simulation_diagnostic_batch_count:
        raise ValueError(
            "simulation.aggregate_sample_size must divide evenly into diagnostic batches"
        )
    if config.simulation_relative_mcse_target <= 0.0:
        raise ValueError("simulation.relative_mcse_target must be > 0")
    if config.simulation_quantile_stability_target <= 0.0:
        raise ValueError("simulation.quantile_stability_target must be > 0")
    if config.simulation_quantile_method not in {
        "inverted_cdf",
        "averaged_inverted_cdf",
        "closest_observation",
        "interpolated_inverted_cdf",
        "hazen",
        "weibull",
        "linear",
        "median_unbiased",
        "normal_unbiased",
        "lower",
        "higher",
        "midpoint",
        "nearest",
    }:
        raise ValueError(
            "simulation.quantile_method must be a supported NumPy percentile method"
        )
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
    value = float(parse_metric(raw, where=where))
    if not math.isfinite(value):
        raise ValueError(f"{where} must be finite")
    return value


def _metric_int(raw: object, where: str) -> int:
    if not isinstance(raw, dict):
        raise ValueError(f"{where} must be a metric mapping")
    value = float(parse_metric(raw, where=where))
    if not math.isfinite(value) or not value.is_integer():
        raise ValueError(f"{where} must be a finite integer")
    return int(value)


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


def _provenance_string(raw: object, where: str) -> str:
    """Read a single string methodology value with the standard provenance shape."""
    if not isinstance(raw, dict):
        raise ValueError(f"{where} must be a metric mapping")
    missing = [key for key in ("value", "source", "confidence", "tag") if key not in raw]
    if missing:
        raise ValueError(f"{where} missing required keys: {missing}")
    unknown = sorted(set(raw) - {"value", "source", "confidence", "tag"})
    if unknown:
        raise ValueError(f"{where} unknown keys: {unknown}")
    Provenance(source=raw["source"], confidence=raw["confidence"], tag=raw["tag"])
    value = raw["value"]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{where}.value must be a non-empty string")
    return value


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
SIMULATION_DEFAULT_SEED = METHODOLOGY.simulation_default_seed
SIMULATION_FERMI_SAMPLE_SIZE = METHODOLOGY.simulation_fermi_sample_size
SIMULATION_AGGREGATE_SAMPLE_SIZE = METHODOLOGY.simulation_aggregate_sample_size
SIMULATION_DIAGNOSTIC_BATCH_COUNT = METHODOLOGY.simulation_diagnostic_batch_count
SIMULATION_CONFIDENCE_LEVEL = METHODOLOGY.simulation_confidence_level
SIMULATION_RELATIVE_MCSE_TARGET = METHODOLOGY.simulation_relative_mcse_target
SIMULATION_QUANTILE_STABILITY_TARGET = METHODOLOGY.simulation_quantile_stability_target
SIMULATION_QUANTILE_METHOD = METHODOLOGY.simulation_quantile_method
SOURCE_STALE_AFTER_DAYS = METHODOLOGY.source_stale_after_days
SOURCE_TYPE_RANK = METHODOLOGY.source_type_rank
CONFIDENCE_RANK = METHODOLOGY.confidence_rank
DILIGENCE_GATE_TOPICS = METHODOLOGY.diligence_gate_topics
RECALIBRATION_DECISIONS = METHODOLOGY.recalibration_decisions
EVIDENCE_MIN_RECORDS_PER_SECTOR = METHODOLOGY.evidence_min_records_per_sector
EVIDENCE_MIN_TOPICS_PER_SECTOR = METHODOLOGY.evidence_min_topics_per_sector
EVIDENCE_MIN_SOURCE_TYPES_PER_SECTOR = METHODOLOGY.evidence_min_source_types_per_sector
EVIDENCE_MIN_HIGH_CONFIDENCE_PER_SECTOR = METHODOLOGY.evidence_min_high_confidence_per_sector
