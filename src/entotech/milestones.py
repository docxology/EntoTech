"""Validated dated sector milestone events for the cohort timeline figure.

The milestone register is a chart dataset, not a market-input source: each event
carries an explicit year/month, a diligence kind, the sectors it touches, and a
reference key. It never changes a market/CAGR/TRL input in sectors.yaml and it is
never promoted to a FACT market number.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .config import load_yaml, validate_meta
from .evidence import VALID_SOURCE_TYPES
from .project_paths import MANUSCRIPT_DIR, MILESTONES_YAML
from .provenance import VALID_CONFIDENCE, VALID_TAGS

MILESTONE_TOP_KEYS = {"meta", "milestones"}
MILESTONE_META_KEYS = {"note"}
VALID_KINDS = frozenset({"facility", "funding", "regulatory", "distress", "deployment"})
_REQUIRED_FIELDS = {
    "id",
    "year",
    "month",
    "kind",
    "sector_ids",
    "label",
    "source_key",
    "source_type",
    "confidence",
    "tag",
}
_MIN_YEAR = 2015
_MAX_YEAR = 2040
_DEFINITION_RE = re.compile(r"^[ \t]*- \*\*\[([A-Z0-9][A-Z0-9_-]+)\]\*\*", re.MULTILINE)


@dataclass(frozen=True)
class Milestone:
    """One dated, source-backed sector milestone event for the timeline figure."""

    id: str
    year: int
    month: int
    kind: str
    sector_ids: tuple[str, ...]
    label: str
    source_key: str
    source_type: str
    confidence: str
    tag: str

    @property
    def date_fraction(self) -> float:
        """Timeline x-position: year + month/12 (mid-month)."""
        return self.year + (self.month - 0.5) / 12.0


def load_milestones(
    path: Path = MILESTONES_YAML,
    *,
    valid_sector_ids: set[str] | None = None,
    references_path: Path = MANUSCRIPT_DIR / "99_references.md",
) -> list[Milestone]:
    """Load and validate the milestone register."""
    data = load_yaml(path, allowed_top_keys=MILESTONE_TOP_KEYS)
    validate_meta(data.get("meta"), MILESTONE_META_KEYS, path)
    raw_items = data.get("milestones")
    if not isinstance(raw_items, list) or not raw_items:
        raise ValueError(f"{path.name}: no milestones defined")
    known_sources = _source_keys(references_path)
    out: list[Milestone] = []
    seen: set[str] = set()
    for index, raw in enumerate(raw_items):
        where = f"milestones[{index}]"
        if not isinstance(raw, dict):
            raise ValueError(f"{where} must be a mapping")
        missing = sorted(_REQUIRED_FIELDS - set(raw))
        if missing:
            raise ValueError(f"{where} missing required keys: {missing}")
        unknown = sorted(set(raw) - _REQUIRED_FIELDS)
        if unknown:
            raise ValueError(f"{where} unknown keys: {unknown}")
        mid = raw["id"]
        if not isinstance(mid, str) or not mid.strip():
            raise ValueError(f"{where}.id must be a non-empty string")
        if mid in seen:
            raise ValueError(f"duplicate milestone id: {mid}")
        seen.add(mid)
        year = raw["year"]
        month = raw["month"]
        if (
            isinstance(year, bool)
            or not isinstance(year, int)
            or not _MIN_YEAR <= year <= _MAX_YEAR
        ):
            raise ValueError(f"{where}.year must be an integer in [{_MIN_YEAR},{_MAX_YEAR}]")
        if isinstance(month, bool) or not isinstance(month, int) or not 1 <= month <= 12:
            raise ValueError(f"{where}.month must be an integer in [1,12]")
        kind = raw["kind"]
        if not isinstance(kind, str) or kind not in VALID_KINDS:
            raise ValueError(f"{where}.kind {kind!r} not in {sorted(VALID_KINDS)}")
        sector_ids = raw["sector_ids"]
        if (
            not isinstance(sector_ids, list)
            or not sector_ids
            or not all(isinstance(s, str) and s.strip() for s in sector_ids)
        ):
            raise ValueError(f"{where}.sector_ids must be a non-empty list of sector ids")
        if valid_sector_ids is not None:
            bad = sorted(set(sector_ids) - valid_sector_ids)
            if bad:
                raise ValueError(f"{where} references unknown sectors: {bad}")
        label = raw["label"]
        if not isinstance(label, str) or not label.strip():
            raise ValueError(f"{where}.label must be a non-empty string")
        source_key = raw["source_key"]
        if not isinstance(source_key, str) or source_key not in known_sources:
            raise ValueError(f"{where}.source_key {source_key!r} missing from references")
        source_type = raw["source_type"]
        confidence = raw["confidence"]
        tag = raw["tag"]
        if source_type not in VALID_SOURCE_TYPES:
            raise ValueError(
                f"{where}.source_type {source_type!r} not in {sorted(VALID_SOURCE_TYPES)}"
            )
        if confidence not in VALID_CONFIDENCE:
            raise ValueError(f"{where}.confidence {confidence!r} not in {sorted(VALID_CONFIDENCE)}")
        if tag not in VALID_TAGS:
            raise ValueError(f"{where}.tag {tag!r} not in {sorted(VALID_TAGS)}")
        out.append(
            Milestone(
                id=mid,
                year=year,
                month=month,
                kind=kind,
                sector_ids=tuple(sector_ids),
                label=label,
                source_key=source_key,
                source_type=source_type,
                confidence=confidence,
                tag=tag,
            )
        )
    return out


def _source_keys(path: Path) -> set[str]:
    if not path.exists():
        raise FileNotFoundError(f"references file not found: {path}")
    return set(_DEFINITION_RE.findall(path.read_text(encoding="utf-8")))
