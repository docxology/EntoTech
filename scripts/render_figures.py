#!/usr/bin/env python3
"""Render all EntoTech figures (thin orchestrator).

Imports figure functions from ``entotech.figures``; prints written paths for
manifest collection.
"""

from __future__ import annotations

import _bootstrap  # noqa: F401  (sys.path setup)
from entotech import figures
from entotech.corpus import EntoTechCorpus
from entotech.project_paths import FIGURES_DIR


def main() -> int:
    corpus = EntoTechCorpus.load()
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    expected = set(figures.expected_figure_filenames())
    for stale in FIGURES_DIR.glob("*.png"):
        if stale.name not in expected:
            stale.unlink()
    expected_layouts = {f"{name}.layout.json" for name in expected}
    for stale in FIGURES_DIR.glob("*.layout.json"):
        if stale.name not in expected_layouts:
            stale.unlink()
    cover = figures.fig_graphical_abstract(
        corpus, FIGURES_DIR / figures.COVER_FIGURE_ENTRY.filename
    )
    paths = figures.render_all(corpus, FIGURES_DIR)
    print(cover)
    for p in paths:
        print(p)
    print(f"\n{len(paths)} body figures plus cover written to {FIGURES_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
