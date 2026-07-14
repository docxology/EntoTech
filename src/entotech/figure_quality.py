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


def layout_readability(path: Path) -> dict[str, Any]:
    report_path = path.with_suffix(".layout.json")
    if not report_path.exists():
        return dict(MISSING_LAYOUT_READABILITY)
    return {"exists": True, **json.loads(report_path.read_text(encoding="utf-8"))}
