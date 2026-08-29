# AGENTS.md — entotech docs/

## Scope
Agent guidance for this documentation directory.

## Layout
- `README.md` — human entry point and index of the topic docs below
- `architecture.md` — framework design and `{{variable}}` / `{{table:...}}` injection syntax
- `quickstart.md` — first-run orientation
- `formal_methods.md` — Lean (`EntoTechFormal`) notes
- `market_research_dossier.md` — market research evidence
- `testing_philosophy.md` — testing approach
- `visualization_guide.md` — figure guidance

## Conventions observed in this repo
- All quantitative inputs live in `data/*.yaml` with provenance
  (`source`, `confidence`, `tag`); manuscript prose uses `{{variable}}`,
  `{{table:<name>}}`, `{{figure:<name>}}` placeholders substituted at render
  time — never hard-code numbers.
- Packaging via `pyproject.toml` (`uv`); tests under `tests/`
  (`testpaths = ["tests"]`); Lean via `lakefile.lean`.

## Maintenance
Keep `README.md` current as the index when files are added or removed. Only
factual claims traceable to repo files belong in these docs.
