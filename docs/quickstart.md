# Quickstart

```bash
uv sync                                                   # install deps
uv run pytest --cov=src/entotech                          # no-mocks suite, ≥90% gate
uv run python scripts/build_corpus.py                     # load + summarize the corpus
uv run python scripts/generate_manuscript_variables.py    # derive manuscript numbers + List of Figures
uv run python scripts/render_figures.py                   # write cover + 32 body figures to output/figures/
uv run python scripts/validate_figures.py                 # write figure_manifest.json + contact sheets
uv run python scripts/build_manuscript.py                 # assemble output/manuscript.{md,html,pdf}
uv run python scripts/audit_rendered_outputs.py --check   # reject raw tokens / render-hostile prose
uv run python scripts/audit_documentation_contracts.py --check
```

## The one workflow that matters: ingest a sourced figure

Everything is configuration. To replace a seed ESTIMATE with a sourced FACT:

1. Edit the `value` and `source` of the metric in the relevant `data/*.yaml`.
2. Flip `tag: ESTIMATE` → `tag: FACT`.
3. Add the citation to `manuscript/99_references.md`, keyed by the same source string.
4. Re-run the three `scripts/` commands above. Every downstream number, projection,
   figure, and manuscript variable updates consistently — no code change.

`EntoTechCorpus.load().provenance_breakdown()` reports the FACT/ESTIMATE/MODEL share;
the regression tests in `tests/test_manuscript_consistency.py` keep the manuscript's
headline tables bound to the engine so prose numbers cannot silently drift.

## Where things live

- `data/*.yaml` — every number + provenance (the configurable heart).
- `src/entotech/` — calculations only (no hardcoded domain numbers; a test guards this).
- `scripts/` — thin I/O orchestrators (corpus build, variables, figures, manuscript).
- `manuscript/` — modular sections (`NN_*.md`) + `_generated/` derived artifacts.
- `output/figures/` — cover + 32 deterministic body PNGs; `output/manuscript.{md,html,pdf}` — the built document.
- `data/visualization_scholarship.yaml` — source-backed FACT/ESTIMATE/MODEL disclosure guidance for the visualization audit.
- `docs/market_research_dossier.md` — sourcing dossier with triangulation + honest gaps.

See [architecture.md](architecture.md) for the module/data-flow map and
[testing_philosophy.md](testing_philosophy.md) for the no-mocks posture.
