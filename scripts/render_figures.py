#!/usr/bin/env python3
"""Render all EntoTech figures (thin orchestrator).

Imports figure functions from ``entotech.figures``; prints written paths for
manifest collection.
"""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

import _bootstrap  # noqa: F401  (sys.path setup)
import entotech.figures as figures
import entotech.visual_abstracts as visual_abstracts
from entotech.corpus import EntoTechCorpus
from entotech.project_paths import ABSTRACTS_DIR, FIGURES_DIR


def expected_layout_filenames(png_filenames: Iterable[str]) -> set[str]:
    """Map expected PNG filenames to their readability-sidecar names.

    ``figures._save`` writes a figure's sidecar as
    ``path.with_suffix(".layout.json")`` — so ``01_sector_market_bar.png`` owns
    ``01_sector_market_bar.layout.json`` (suffix *replaced*, not appended). The
    stale-cleanup must reuse that exact naming so it removes only stale sidecars
    and never deletes a live one.
    """
    return {Path(name).with_suffix(".layout.json").name for name in png_filenames}


def main() -> int:
    corpus = EntoTechCorpus.load()

    ABSTRACTS_DIR.mkdir(parents=True, exist_ok=True)
    expected_abstracts = set(visual_abstracts.expected_visual_abstract_filenames())
    for stale in ABSTRACTS_DIR.glob("*.png"):
        if stale.name not in expected_abstracts:
            stale.unlink()
    expected_abstract_layouts = expected_layout_filenames(expected_abstracts)
    for stale in ABSTRACTS_DIR.glob("*.layout.json"):
        if stale.name not in expected_abstract_layouts:
            stale.unlink()
    abstract_paths = visual_abstracts.render_visual_abstracts(corpus, ABSTRACTS_DIR)

    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    expected = set(figures.expected_figure_filenames())
    for stale in FIGURES_DIR.glob("*.png"):
        if stale.name not in expected:
            stale.unlink()
    expected_layouts = expected_layout_filenames(expected)
    for stale in FIGURES_DIR.glob("*.layout.json"):
        if stale.name not in expected_layouts:
            stale.unlink()
    cover = figures.fig_graphical_abstract(
        corpus, FIGURES_DIR / figures.COVER_FIGURE_ENTRY.filename
    )
    paths = figures.render_all(corpus, FIGURES_DIR)

    for p in abstract_paths:
        print(p)
    print(cover)
    for p in paths:
        print(p)
    print(
        f"\n{len(abstract_paths)} visual abstracts written to {ABSTRACTS_DIR}; "
        f"{len(paths)} body figures plus cover written to {FIGURES_DIR}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
