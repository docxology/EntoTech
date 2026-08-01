"""Validated recalibration decisions for live sector assumptions."""

from __future__ import annotations

import math
import re
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from .config import load_yaml
from .evidence import VALID_SOURCE_TYPES
from .methodology import RECALIBRATION_DECISIONS
from .project_paths import MANUSCRIPT_DIR, RECALIBRATION_DECISIONS_YAML
from .provenance import VALID_CONFIDENCE, VALID_TAGS

if TYPE_CHECKING:
    from .sectors import Sector

RECALIBRATION_TOP_KEYS = {"meta", "decisions"}
RECALIBRATION_META_KEYS = {"as_of", "note"}
RECALIBRATION_METRICS = {"market_size_2024", "cagr", "trl"}
_REQUIRED_FIELDS = {
    "id",
    "target",
    "sector_id",
    "metric",
    "prior_value",
    "revised_value",
    "unit",
    "source_keys",
    "source_type",
    "confidence",
    "tag",
    "decision",
    "rationale",
}
_SOURCE_KEY_RE = re.compile(r"\[([A-Z0-9][A-Z0-9_-]+)\]")
# Matches only the actual reference *definition* bullets (`- **[KEY]**`), so a
# key cited only in prose cannot validate as a loadable source.
_DEFINITION_RE = re.compile(r"^[ \t]*- \*\*\[([A-Z0-9][A-Z0-9_-]+)\]\*\*", re.MULTILINE)


@dataclass(frozen=True)
class RecalibrationDecision:
    """One evidence-backed decision about a live sector metric."""

    id: str
    target: str
    sector_id: str
    metric: str
    prior_value: float
    revised_value: float
    unit: str
    source_keys: tuple[str, ...]
    source_type: str
    confidence: str
    tag: str
    decision: str
    rationale: str


def load_recalibration_decisions(
    path: Path = RECALIBRATION_DECISIONS_YAML,
    *,
    valid_sector_ids: set[str] | None = None,
    sectors: Iterable[Sector] | None = None,
    references_path: Path = MANUSCRIPT_DIR / "99_references.md",
) -> list[RecalibrationDecision]:
    """Load decisions and optionally prove each revised row matches live data."""
    data = load_yaml(path, allowed_top_keys=RECALIBRATION_TOP_KEYS)
    _validate_meta(data.get("meta"), path)
    rows = data.get("decisions")
    if not isinstance(rows, list) or not rows:
        raise ValueError(f"{path.name}: no recalibration decisions defined")
    known_sources = _source_keys(references_path)
    decisions: list[RecalibrationDecision] = []
    seen: set[str] = set()
    for index, raw in enumerate(rows):
        decision = _parse(raw, where=f"decisions[{index}]", known_sources=known_sources)
        if decision.id in seen:
            raise ValueError(f"duplicate recalibration decision id: {decision.id}")
        seen.add(decision.id)
        if valid_sector_ids is not None and decision.sector_id not in valid_sector_ids:
            raise ValueError(f"{decision.id} references unknown sector: {decision.sector_id}")
        decisions.append(decision)
    if sectors is not None:
        validate_against_sectors(decisions, sectors)
    return decisions


def validate_against_sectors(
    decisions: Iterable[RecalibrationDecision], sectors: Iterable[Sector]
) -> None:
    """Ensure every recorded decision's revised value is live in ``sectors``."""
    by_id = {sector.id: sector for sector in sectors}
    for decision in decisions:
        sector = by_id.get(decision.sector_id)
        if sector is None:
            raise ValueError(f"{decision.id} references unknown sector: {decision.sector_id}")
        live = float(getattr(sector, decision.metric))
        if not math.isclose(live, decision.revised_value, rel_tol=0.0, abs_tol=1e-12):
            raise ValueError(
                f"{decision.id} revised value {decision.revised_value} does not match "
                f"live {decision.target} value {live}"
            )


def _parse(raw: Any, *, where: str, known_sources: set[str]) -> RecalibrationDecision:
    if not isinstance(raw, dict):
        raise ValueError(f"{where} must be a mapping")
    missing = sorted(_REQUIRED_FIELDS - set(raw))
    if missing:
        raise ValueError(f"{where} missing required keys: {missing}")
    unknown = sorted(set(raw) - _REQUIRED_FIELDS)
    if unknown:
        raise ValueError(f"{where} unknown keys: {unknown}")

    decision_id = _string(raw, "id", where)
    sector_id = _string(raw, "sector_id", where)
    metric = _string(raw, "metric", where)
    if metric not in RECALIBRATION_METRICS:
        raise ValueError(f"{where}.metric {metric!r} not in {sorted(RECALIBRATION_METRICS)}")
    target = _string(raw, "target", where)
    expected_target = f"sectors.{sector_id}.{metric}"
    if target != expected_target:
        raise ValueError(f"{where}.target must be {expected_target!r}, got {target!r}")

    source_keys = raw["source_keys"]
    if (
        not isinstance(source_keys, list)
        or not source_keys
        or not all(
            isinstance(key, str) and _SOURCE_KEY_RE.fullmatch(f"[{key}]") for key in source_keys
        )
    ):
        raise ValueError(f"{where}.source_keys must be a non-empty list of source keys")
    if len(source_keys) != len(set(source_keys)):
        raise ValueError(f"{where}.source_keys must not contain duplicates")
    missing_sources = set(source_keys) - known_sources
    if missing_sources:
        raise ValueError(f"{where}.source_keys missing from references: {sorted(missing_sources)}")

    source_type = _string(raw, "source_type", where)
    confidence = _string(raw, "confidence", where)
    tag = _string(raw, "tag", where)
    decision_class = _string(raw, "decision", where)
    if source_type not in VALID_SOURCE_TYPES:
        raise ValueError(f"{where}.source_type {source_type!r} not in {sorted(VALID_SOURCE_TYPES)}")
    if confidence not in VALID_CONFIDENCE:
        raise ValueError(f"{where}.confidence {confidence!r} not in {sorted(VALID_CONFIDENCE)}")
    if tag not in VALID_TAGS:
        raise ValueError(f"{where}.tag {tag!r} not in {sorted(VALID_TAGS)}")
    if decision_class not in RECALIBRATION_DECISIONS:
        raise ValueError(
            f"{where}.decision {decision_class!r} not in {sorted(RECALIBRATION_DECISIONS)}"
        )
    prior_value = _finite_number(raw["prior_value"], f"{where}.prior_value")
    revised_value = _finite_number(raw["revised_value"], f"{where}.revised_value")
    if decision_class == "held" and prior_value != revised_value:
        raise ValueError(f"{where} held decisions must keep prior_value == revised_value")
    if decision_class == "revised" and prior_value == revised_value:
        raise ValueError(f"{where} revised decisions must change the value")

    return RecalibrationDecision(
        id=decision_id,
        target=target,
        sector_id=sector_id,
        metric=metric,
        prior_value=prior_value,
        revised_value=revised_value,
        unit=_string(raw, "unit", where),
        source_keys=tuple(source_keys),
        source_type=source_type,
        confidence=confidence,
        tag=tag,
        decision=decision_class,
        rationale=_string(raw, "rationale", where),
    )


def _string(raw: dict[str, Any], key: str, where: str) -> str:
    value = raw[key]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{where}.{key} must be a non-empty string")
    return value


def _finite_number(value: object, where: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{where} must be a finite number")
    return float(value)


def _source_keys(path: Path) -> set[str]:
    if not path.exists():
        raise FileNotFoundError(f"references file not found: {path}")
    return set(_DEFINITION_RE.findall(path.read_text(encoding="utf-8")))


def _validate_meta(raw: object, path: Path) -> None:
    if raw is None:
        return
    if not isinstance(raw, dict):
        raise ValueError(f"{path.name}.meta must be a mapping")
    unknown = sorted(set(raw) - RECALIBRATION_META_KEYS)
    if unknown:
        raise ValueError(f"{path.name}.meta unknown keys: {unknown}")
    for key in RECALIBRATION_META_KEYS:
        if key in raw and (not isinstance(raw[key], str) or not raw[key].strip()):
            raise ValueError(f"{path.name}.meta.{key} must be a non-empty string")
