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
    paths = figures.render_all(corpus, FIGURES_DIR)
    for p in paths:
        print(p)
    print(f"\n{len(paths)} figures written to {FIGURES_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
