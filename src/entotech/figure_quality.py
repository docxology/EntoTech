from __future__ import annotations

import json
from pathlib import Path
from typing import Any

MISSING_LAYOUT_READABILITY: dict[str, Any] = {
    "exists": False,
    "text_count": 0,
    "min_font_size": 0.0,
    "min_body_font_size": 0.0,
    "clipped_text_count": 0,
    "text_overlap_count": 0,
    "provenance_footer_rendered": False,
}

# Keys the validator rubric indexes directly (without .get): a sidecar missing any
# of these must degrade to the MISSING fallback rather than KeyError the manifest.
_REQUIRED_LAYOUT_KEYS: tuple[str, ...] = (
    "text_count",
    "min_body_font_size",
    "clipped_text_count",
    "text_overlap_count",
)


def layout_readability(path: Path) -> dict[str, Any]:
    """Read a figure's readability sidecar, degrading safely on malformed input.

    A missing sidecar returns the MISSING dict; a present-but-malformed one (bad
    JSON, non-mapping, or missing required keys) returns the MISSING baseline with
    ``exists: True`` plus a diagnostic field (``parse_error`` / ``missing_keys``)
    so the manifest can fail that figure gracefully instead of crashing.
    """
    report_path = path.with_suffix(".layout.json")
    if not report_path.exists():
        return dict(MISSING_LAYOUT_READABILITY)
    try:
        data = json.loads(report_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return {**MISSING_LAYOUT_READABILITY, "exists": True, "parse_error": "unparsable"}
    if not isinstance(data, dict):
        return {**MISSING_LAYOUT_READABILITY, "exists": True, "parse_error": "not-a-mapping"}
    missing_keys = sorted(set(_REQUIRED_LAYOUT_KEYS) - set(data))
    if missing_keys:
        return {**MISSING_LAYOUT_READABILITY, "exists": True, "missing_keys": missing_keys}
    return {"exists": True, **data}
