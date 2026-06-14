# Quickstart

```bash
uv sync                                                   # install deps
uv run pytest --cov=src/entotech                          # no-mocks suite, ≥90% gate
uv run python scripts/build_corpus.py                     # load + summarize the corpus
uv run python scripts/generate_manuscript_variables.py    # derive manuscript numbers + List of Figures
uv run python scripts/render_figures.py                   # write cover graphical abstract + 46 figures
uv run python scripts/validate_figures.py                 # write source-keyed figure manifest + audit report + contact sheets
uv run python scripts/build_manuscript.py                 # assemble output/manuscript.{md,html,pdf}
uv run python scripts/audit_rendered_outputs.py --check   # fail on raw tokens or render-hostile prose
uv run python scripts/audit_documentation_contracts.py --check # fail on docs/method/figure traceability drift
lake build                                                # prove the Lean structural-invariant scaffold
```

## The one workflow that matters: ingest a sourced figure

Everything is configuration. To replace a seed ESTIMATE with a sourced FACT:

1. Edit the `value` and `source` of the metric in the relevant `data/*.yaml`.
2. Flip `tag: ESTIMATE` → `tag: FACT`.
3. Add the citation to `manuscript/99_references.md`, keyed by the same source string.
4. Re-run the build and QA `scripts/` commands above. Every downstream number, projection,
   figure, and manuscript variable updates consistently — no code change.

`EntoTechCorpus.load().provenance_breakdown()` reports the FACT/ESTIMATE/MODEL share;
the regression tests in `tests/test_manuscript_consistency.py` keep the manuscript's
headline tables bound to the engine so prose numbers cannot silently drift.

For sourced facts that are not direct market/model inputs, add a record to
`data/evidence_register.yaml` instead of typing prose into the manuscript. Examples:
regulatory authorisations, EFSA-style hazard framing, public-health deployment scale,
or peer-reviewed scientific support. Each record links to sectors and Tech-Tree
capabilities; the generated evidence table is inserted into §2.1a.

## Where things live

- `data/*.yaml` — every number + provenance, plus `evidence_register.yaml` for
  non-market diligence evidence, `sector_depth.yaml` for MODEL-tagged local
  sector-depth thresholds/artifact links, and `visualization_scholarship.yaml`
  for statistical-graphics disclosure standards.
- `src/entotech/` — calculations only (no hardcoded domain numbers; a test guards this).
- `scripts/` — thin I/O orchestrators (corpus build, variables, figures, manuscript).
- `manuscript/` — modular sections (`NN_*.md`) + `_generated/` derived artifacts.
- `output/figures/` — 46 figures plus the generated cover graphical abstract,
  source-keyed `figure_manifest.json`, `figure_audit.md`, and review contact sheets;
  `output/manuscript.{md,html,pdf}` plus hydrated `output/web`/`output/pdf` inputs —
  the built document.
- `docs/market_research_dossier.md` — sourcing dossier with triangulation + honest gaps.
- `EntoTechFormal/` + `lakefile.lean` — Lean 4 scaffold for structural invariants
  such as provenance preservation and TAM/SAM/SOM transitivity; see
  [formal_methods.md](formal_methods.md).

The figure suite is not a separate art layer: `analysis.method_validation_matrix()`
defines the method-validation matrix, and Figure 4 renders that matrix so each
decision lane points to its engine methods, data inputs, body figures, and tests.
`scripts/audit_documentation_contracts.py` then checks that the docs, generated
method variables, rendered manuscript, and source-keyed `figure_manifest.json`
still agree with that matrix.

The ento-5 sector-depth table is generated the same way: `data/sector_depth.yaml`
defines local MODEL-tagged thresholds and Fermi-sector links, and
`analysis.sector_depth_audit()` derives the manuscript worklist without changing
market estimates or making external audit/release claims.

See [architecture.md](architecture.md) for the module/data-flow map,
[visualization_guide.md](visualization_guide.md) for the figure contract, and
[testing_philosophy.md](testing_philosophy.md) for the no-mocks posture.
