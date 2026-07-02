#!/usr/bin/env python3
"""Sync the README provenance labels from the live corpus and scholarship ledger.

The README quotes two figures that must track live sources rather than hand-typed
literals, or they silently drift: (1) the share of sector metrics tagged FACT
(from ``corpus.provenance_breakdown()``), and (2) the scholarship-grounding-pass
date (from ``meta.as_of`` in the visualization scholarship ledger). This thin
orchestrator recomputes both labels and rewrites their marker-delimited spans in
``README.md``. ``--check`` fails (exit 1) instead of writing when the README is
stale, so CI/audits can enforce freshness.
"""

from __future__ import annotations

import argparse
import re

import _bootstrap  # noqa: F401  (sys.path setup)
from entotech.corpus import EntoTechCorpus
from entotech.project_paths import PROJECT_ROOT
from entotech.provenance import (
    README_FACT_SHARE_BEGIN,
    README_FACT_SHARE_END,
    provenance_fact_share_label,
)
from entotech.visualization_scholarship import (
    README_SCHOLARSHIP_AS_OF_BEGIN,
    README_SCHOLARSHIP_AS_OF_END,
    scholarship_as_of,
    scholarship_as_of_label,
)

README_PATH = PROJECT_ROOT / "README.md"


def _rewrite_span(text: str, begin: str, end: str, label: str, what: str) -> str:
    """Return ``text`` with the ``begin``…``end`` marker span rewritten to ``label``."""
    span_re = re.compile(re.escape(begin) + r".*?" + re.escape(end), re.DOTALL)
    updated, count = span_re.subn(f"{begin}{label}{end}", text)
    if count == 0:
        raise ValueError(f"README {what} markers not found; expected {begin} ... {end}")
    return updated


def render_readme(text: str, fact_share_label: str, scholarship_label: str) -> str:
    """Return ``text`` with both provenance marker spans rewritten to their labels."""
    text = _rewrite_span(
        text,
        README_FACT_SHARE_BEGIN,
        README_FACT_SHARE_END,
        fact_share_label,
        "provenance FACT-share",
    )
    text = _rewrite_span(
        text,
        README_SCHOLARSHIP_AS_OF_BEGIN,
        README_SCHOLARSHIP_AS_OF_END,
        scholarship_label,
        "scholarship as-of",
    )
    return text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--check", action="store_true", help="exit nonzero if the README labels are stale"
    )
    args = parser.parse_args(argv)

    fact_share_label = provenance_fact_share_label(EntoTechCorpus.load().provenance_breakdown())
    scholarship_label = scholarship_as_of_label(scholarship_as_of())
    labels = f"FACT-share {fact_share_label}, scholarship-pass {scholarship_label}"
    current = README_PATH.read_text(encoding="utf-8")
    updated = render_readme(current, fact_share_label, scholarship_label)

    if args.check:
        if updated != current:
            print(
                f"README provenance labels are stale; expected {labels}. "
                "Run scripts/sync_readme_provenance.py to regenerate."
            )
            return 1
        print(f"README provenance labels current: {labels}")
        return 0

    if updated != current:
        README_PATH.write_text(updated, encoding="utf-8")
        print(f"README provenance labels synced to {labels}")
    else:
        print(f"README provenance labels already current: {labels}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
