"""General evidence register for scientific, regulatory, and diligence facts.

The claim ledger binds headline quantitative claims. This module handles the
adjacent evidence layer: sourced facts that matter for diligence but are not
necessarily model inputs or market figures.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from .config import load_yaml, validate_meta
from .project_paths import EVIDENCE_REGISTER_YAML, MANUSCRIPT_DIR
from .provenance import VALID_CONFIDENCE, VALID_TAGS

REFERENCES_MD = MANUSCRIPT_DIR / "99_references.md"
_META_KEYS = {"note"}
VALID_SOURCE_TYPES = {
    "official",
    "peer_reviewed",
    "filing",
    "trade_report",
    "program_report",
    "primary_source",
}

_SOURCE_KEY_RE = re.compile(r"^[ \t]*- \*\*\[([A-Z0-9][A-Z0-9_-]+)\]\*\*", re.MULTILINE)
_SOURCE_KEY_VALUE_RE = re.compile(r"[A-Z0-9][A-Z0-9_-]+")
_REQUIRED_FIELDS = {
    "id",
    "topic",
    "sector_ids",
    "capability_ids",
    "statement",
    "source_key",
    "source_url",
    "source_type",
    "confidence",
    "tag",
    "checked_date",
    "paper_use",
}
_OPTIONAL_FIELDS = {"value", "unit", "source_values"}
_ALLOWED_FIELDS = _REQUIRED_FIELDS | _OPTIONAL_FIELDS


@dataclass(frozen=True)
class SourceValue:
    """An additional numeric value and its locator in the same source."""

    value: int | float
    locator: str


@dataclass(frozen=True)
class EvidenceRecord:
    """A sourced diligence fact that can be attached to sectors/capabilities."""

    id: str
    topic: str
    sector_ids: tuple[str, ...]
    capability_ids: tuple[str, ...]
    statement: str
    source_key: str
    source_url: str
    source_type: str
    confidence: str
    tag: str
    checked_date: date
    paper_use: str
    value: object | None = None
    unit: str | None = None
    source_values: dict[str, SourceValue] = field(default_factory=dict, hash=False)

    def value_as_int(self) -> int:
        """Coerce ``value`` to an integer (e.g. a historical source year).

        ``value`` is an optional, untyped ``object`` on the record so diligence
        facts can carry heterogeneous payloads. This accessor gives callers a
        typed, fail-loud read when the record is expected to carry a whole-number
        value (the historical chronology builder stores a source year here).
        Raises ``ValueError`` when the value is missing, non-numeric, or boolean
        (a bool is an ``int`` subclass in Python and must not silently coerce to
        0/1).
        """
        if isinstance(self.value, bool) or not isinstance(self.value, (int, float)):
            raise ValueError(
                f"evidence {self.id} value must be a numeric integer, got {self.value!r}"
            )
        if isinstance(self.value, float):
            if not math.isfinite(self.value):
                raise ValueError(f"evidence {self.id} value must be finite, got {self.value!r}")
            if not self.value.is_integer():
                raise ValueError(
                    f"evidence {self.id} value must be a numeric integer, got {self.value!r}"
                )
        return int(self.value)


def load_evidence_register(
    path: Path = EVIDENCE_REGISTER_YAML,
    *,
    valid_sector_ids: set[str] | None = None,
    valid_capability_ids: set[str] | None = None,
    references_path: Path = REFERENCES_MD,
) -> list[EvidenceRecord]:
    """Load and validate the general evidence register.

    Args:
        path: register YAML path.
        valid_sector_ids: known sector IDs; unknown links raise when supplied.
        valid_capability_ids: known capability IDs; unknown links raise when supplied.
        references_path: references markdown used to validate ``source_key``.
    """
    data = load_yaml(path, allowed_top_keys={"meta", "evidence"})
    validate_meta(data.get("meta"), _META_KEYS, path)
    known_source_keys = _source_keys(references_path)
    records: list[EvidenceRecord] = []
    seen: set[str] = set()
    for i, raw in enumerate(data.get("evidence", [])):
        if not isinstance(raw, dict):
            raise ValueError(f"evidence[{i}] must be a mapping")
        record = _parse_record(
            raw,
            where=f"evidence[{i}]",
            valid_sector_ids=valid_sector_ids,
            valid_capability_ids=valid_capability_ids,
            known_source_keys=known_source_keys,
        )
        if record.id in seen:
            raise ValueError(f"duplicate evidence id: {record.id}")
        seen.add(record.id)
        records.append(record)
    if not records:
        raise ValueError(f"{path.name}: no evidence records defined")
    return records


def evidence_by_topic(records: list[EvidenceRecord], topic: str) -> list[EvidenceRecord]:
    """Return evidence records matching a topic, case-insensitively."""
    wanted = topic.casefold()
    return [r for r in records if r.topic.casefold() == wanted]


def evidence_for_sector(records: list[EvidenceRecord], sector_id: str) -> list[EvidenceRecord]:
    """Return evidence records linked to a sector."""
    return [r for r in records if sector_id in r.sector_ids]


def evidence_for_capability(
    records: list[EvidenceRecord], capability_id: str
) -> list[EvidenceRecord]:
    """Return evidence records linked to a Tech-Tree capability."""
    return [r for r in records if capability_id in r.capability_ids]


def _parse_record(
    raw: dict[str, Any],
    *,
    where: str,
    valid_sector_ids: set[str] | None,
    valid_capability_ids: set[str] | None,
    known_source_keys: set[str],
) -> EvidenceRecord:
    missing = sorted(_REQUIRED_FIELDS - set(raw))
    if missing:
        raise ValueError(f"{where} missing required keys: {missing}")
    unknown_keys = sorted(set(raw) - _ALLOWED_FIELDS)
    if unknown_keys:
        raise ValueError(f"{where} unknown keys: {unknown_keys}")

    record_id = _required_str(raw, "id", where)
    topic = _required_str(raw, "topic", where)
    sectors = _string_tuple(raw["sector_ids"], f"{where}.sector_ids")
    capabilities = _string_tuple(raw["capability_ids"], f"{where}.capability_ids")
    statement = _required_str(raw, "statement", where)
    source_key = _required_str(raw, "source_key", where)
    source_url = _required_str(raw, "source_url", where)
    source_type = _required_str(raw, "source_type", where)
    confidence = _required_str(raw, "confidence", where)
    tag = _required_str(raw, "tag", where)
    paper_use = _required_str(raw, "paper_use", where)

    if source_key not in known_source_keys:
        raise ValueError(f"{where}.source_key {source_key!r} missing from references")
    if not _SOURCE_KEY_VALUE_RE.fullmatch(source_key):
        raise ValueError(f"{where}.source_key {source_key!r} is not a valid reference key")
    if not _valid_url(source_url):
        raise ValueError(f"{where}.source_url must be an http(s) URL")
    if source_type not in VALID_SOURCE_TYPES:
        raise ValueError(f"{where}.source_type {source_type!r} not in {sorted(VALID_SOURCE_TYPES)}")
    if confidence not in VALID_CONFIDENCE:
        raise ValueError(f"{where}.confidence {confidence!r} not in {sorted(VALID_CONFIDENCE)}")
    if tag not in VALID_TAGS:
        raise ValueError(f"{where}.tag {tag!r} not in {sorted(VALID_TAGS)}")

    checked_date = _parse_date(raw["checked_date"], f"{where}.checked_date")
    if valid_sector_ids is not None:
        unknown_sectors = set(sectors) - valid_sector_ids
        if unknown_sectors:
            raise ValueError(
                f"{where}.sector_ids reference unknown sectors: {sorted(unknown_sectors)}"
            )
    if valid_capability_ids is not None:
        unknown_capabilities = set(capabilities) - valid_capability_ids
        if unknown_capabilities:
            raise ValueError(
                f"{where}.capability_ids reference unknown capabilities: "
                f"{sorted(unknown_capabilities)}"
            )

    unit = raw.get("unit")
    if unit is not None and not isinstance(unit, str):
        raise ValueError(f"{where}.unit must be a string when present")

    return EvidenceRecord(
        id=record_id,
        topic=topic,
        sector_ids=sectors,
        capability_ids=capabilities,
        statement=statement,
        source_key=source_key,
        source_url=source_url,
        source_type=source_type,
        confidence=confidence,
        tag=tag,
        checked_date=checked_date,
        paper_use=paper_use,
        value=raw.get("value"),
        unit=unit,
        source_values=_parse_source_values(raw.get("source_values", {}), where),
    )


def _parse_source_values(raw: object, where: str) -> dict[str, SourceValue]:
    where = f"{where}.source_values"
    if not isinstance(raw, dict):
        raise ValueError(f"{where} must be a mapping")
    values = {}
    for name, detail in raw.items():
        if not isinstance(name, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", name):
            raise ValueError(f"{where} keys must be lowercase identifiers")
        entry = f"{where}.{name}"
        if not isinstance(detail, dict) or set(detail) != {"value", "locator"}:
            raise ValueError(f"{entry} must define a value and locator")
        value = detail["value"]
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or (isinstance(value, float) and not math.isfinite(value))
        ):
            raise ValueError(f"{entry}.value must be a finite number")
        values[name] = SourceValue(value, _required_str(detail, "locator", entry))
    return values


def _source_keys(path: Path) -> set[str]:
    if not path.exists():
        raise FileNotFoundError(f"references file not found: {path}")
    return set(_SOURCE_KEY_RE.findall(path.read_text(encoding="utf-8")))


def _required_str(raw: dict[str, Any], key: str, where: str) -> str:
    value = raw[key]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{where}.{key} must be a non-empty string")
    return value


def _string_tuple(value: object, where: str) -> tuple[str, ...]:
    if not isinstance(value, list) or not all(isinstance(x, str) and x.strip() for x in value):
        raise ValueError(f"{where} must be a list of non-empty strings")
    return tuple(value)


def _parse_date(value: object, where: str) -> date:
    if not isinstance(value, str):
        raise ValueError(f"{where} must be an ISO date string")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{where} must be an ISO date string") from exc
    if parsed > date.today():
        raise ValueError(f"{where} must not be in the future")
    return parsed


def _valid_url(value: str) -> bool:
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return False
    # Reject embedded credentials: public source URLs must never carry userinfo.
    if parsed.username is not None or parsed.password is not None:
        return False
    return True
