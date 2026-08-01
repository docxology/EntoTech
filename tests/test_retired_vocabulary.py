"""Keep retired implementation terminology out of the maintained project text."""

from __future__ import annotations

import re
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[1]
_SKIP_PARTS = {".git", ".lake", ".venv", "__pycache__", ".pytest_cache", "output"}
_URL = re.compile(r"https?://\S+")
_TERMS = tuple(
    term
    for term in (
        "le" + "gacy",
        "st" + "ub",
        "fa" + "ke",
        "mo" + "ck",
    )
)


def _project_text_files() -> list[Path]:
    return [
        path
        for path in _PROJECT_ROOT.rglob("*")
        if path.is_file() and not any(part in _SKIP_PARTS for part in path.parts)
    ]


def test_maintained_text_has_no_retired_implementation_terms() -> None:
    findings: list[str] = []
    for path in _project_text_files():
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, PermissionError):
            continue
        # URLs are source identifiers; their slugs are outside the project's vocabulary.
        searchable = _URL.sub("", text)
        for term in _TERMS:
            if re.search(rf"\b{re.escape(term)}\b", searchable, flags=re.IGNORECASE):
                findings.append(str(path.relative_to(_PROJECT_ROOT)))
                break
    assert findings == []
