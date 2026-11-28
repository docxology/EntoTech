#!/usr/bin/env python3
"""Generate manuscript variables from the corpus (single source of truth).

Writes ``docs/manuscript/_generated/variables.{json,md}`` so the manuscript never
hand-types a number — every headline figure is derived here from the YAML data.
"""

from __future__ import annotations

import json

import _bootstrap  # noqa: F401  (sys.path setup)
from entotech.corpus import EntoTechCorpus
from entotech.manuscript_variables import build_variables, to_markdown
from entotech.project_paths import MANUSCRIPT_DIR


def main() -> int:
    corpus = EntoTechCorpus.load()
    variables = build_variables(corpus)
    out_dir = MANUSCRIPT_DIR / "_generated"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "variables.json").write_text(
        json.dumps(variables, indent=2, allow_nan=False), encoding="utf-8"
    )
    (out_dir / "variables.md").write_text(to_markdown(variables), encoding="utf-8")
    from entotech import figures as figs

    (out_dir / "list_of_figures.md").write_text(figs.list_of_figures_markdown(), encoding="utf-8")
    print(out_dir / "variables.json")
    print(out_dir / "variables.md")
    print(out_dir / "list_of_figures.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
