"""Validated headline-claim ledger.

The claim ledger is a small but important boundary between the quantitative
engines and manuscript prose.  It is intentionally kept as dictionaries at the
public corpus boundary because figures and manuscript generators expose those
rows directly, while this loader makes the provenance contract fail closed.
"""

from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any

from .config import load_yaml, validate_meta
from .project_paths import CLAIM_LEDGER_YAML
from .provenance import Provenance

CLAIM_LEDGER_TOP_KEYS = {"meta", "claims"}
CLAIM_META_KEYS = {"note"}
_REQUIRED_FIELDS = {"id", "statement", "source", "confidence", "tag"}
_OPTIONAL_FIELDS = {"value", "unit", "derivation"}
_ALLOWED_FIELDS = _REQUIRED_FIELDS | _OPTIONAL_FIELDS


def load_claims(path: Path = CLAIM_LEDGER_YAML) -> list[dict[str, Any]]:
    """Load and validate headline claims from ``claim_ledger.yaml``.

    Every row has the same provenance spine as a metric.  MODEL claims may omit a
    literal value because they are computed downstream, but must name their
    derivation.  Returning copied dictionaries preserves the existing corpus API
    while preventing callers from mutating the YAML parser's result in place.
    """
    data = load_yaml(path, allowed_top_keys=CLAIM_LEDGER_TOP_KEYS)
    _validate_meta(data.get("meta"), path)
    raw_claims = data.get("claims")
    if not isinstance(raw_claims, list) or not raw_claims:
        raise ValueError(f"{path.name}: no claims defined")

    claims: list[dict[str, Any]] = []
    seen: set[str] = set()
    for index, raw in enumerate(raw_claims):
        where = f"claims[{index}]"
        if not isinstance(raw, dict):
            raise ValueError(f"{where} must be a mapping")
        missing = sorted(_REQUIRED_FIELDS - set(raw))
        if missing:
            raise ValueError(f"{where} missing required keys: {missing}")
        unknown = sorted(set(raw) - _ALLOWED_FIELDS)
        if unknown:
            raise ValueError(f"{where} unknown keys: {unknown}")

        claim_id = _required_string(raw, "id", where)
        if claim_id in seen:
            raise ValueError(f"duplicate claim id: {claim_id}")
        seen.add(claim_id)
        _required_string(raw, "statement", where)
        source = _required_string(raw, "source", where)
        confidence = _required_string(raw, "confidence", where)
        tag = _required_string(raw, "tag", where)
        Provenance(source=source, confidence=confidence, tag=tag)

        if tag == "MODEL" and "derivation" not in raw:
            raise ValueError(f"{where} MODEL claims require a derivation")
        if "derivation" in raw:
            _required_string(raw, "derivation", where)
        if "unit" in raw:
            _required_string(raw, "unit", where)
        if "value" in raw:
            _validate_claim_value(raw["value"], where)
        claims.append(dict(raw))
    return claims


def _required_string(raw: dict[str, Any], key: str, where: str) -> str:
    value = raw[key]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{where}.{key} must be a non-empty string")
    return value


_CLAIM_RANGE_RE = re.compile(r"-?\d+(?:,\d+)*(?:\s*-\s*-?\d+(?:,\d+)*)?\Z")
_RANGE_PARTS_RE = re.compile(r"^(-?\d+(?:,\d+)*)\s*-\s*(-?\d+(?:,\d+)*)\Z")


def _validate_claim_value(value: object, where: str) -> None:
    """Allow a finite scalar or a disclosed numeric-range string, never a collection.

    A string claim value is either a single number (``"1730"``) or a low-high
    range (``"235-577"``); anything else (``"abc"``, ``"1,,2"``,
    ``"235-577-999"``) is a malformed value and must fail closed rather than load
    as if it were a valid disclosed range.
    """
    if isinstance(value, bool):
        raise ValueError(f"{where}.value must not be boolean")
    if isinstance(value, (int, float)):
        if not math.isfinite(value):
            raise ValueError(f"{where}.value must be finite")
        return
    if isinstance(value, str) and value.strip():
        stripped = value.strip()
        if _CLAIM_RANGE_RE.fullmatch(stripped) is None:
            raise ValueError(
                f"{where}.value range string must be a number or 'low-high' range, got {value!r}"
            )
        parts = _RANGE_PARTS_RE.match(stripped)
        if parts is not None:
            low = float(parts.group(1).replace(",", ""))
            high = float(parts.group(2).replace(",", ""))
            if low > high:
                raise ValueError(
                    f"{where}.value disclosed range must be ordered low<=high, got {value!r}"
                )
        return
    raise ValueError(f"{where}.value must be a finite scalar or non-empty range string")


def _validate_meta(raw: object, path: Path) -> None:
    validate_meta(raw, CLAIM_META_KEYS, path)
