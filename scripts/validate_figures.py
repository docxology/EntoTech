#!/usr/bin/env python3
"""Validate rendered EntoTech figures and generate visual QA artifacts."""

from __future__ import annotations

import _bootstrap  # noqa: F401  (sys.path setup)
from entotech.figure_validation import build_figure_manifest
from entotech.project_paths import FIGURES_DIR


def main() -> int:
    manifest = build_figure_manifest()
    print(FIGURES_DIR / "figure_manifest.json")
    print(FIGURES_DIR.parent / manifest["audit_report"])
    for sheet in manifest["contact_sheets"]:
        print(FIGURES_DIR.parent / sheet)
    print(f"{manifest['figure_count']} figures validated; all_valid={manifest['all_valid']}")
    return 0 if manifest["all_valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
