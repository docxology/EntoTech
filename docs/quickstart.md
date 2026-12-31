# Quickstart

## Standalone build

From the EntoTech checkout, install the project’s pinned Python 3.15 and uv. The native
builder writes `output/manuscript.md`, adds `output/manuscript.html` when
Pandoc is installed, and uses a LaTeX engine for `output/manuscript.pdf`.
The rendered-output audit checks the actual HTML. The bound edition opens with the
cover graphical abstract on page 1 and four full-page visual abstracts on PDF pages
2–5, then Contents; the tracked release edition is 113 pages.

```bash
uv sync                                                   # install deps
uv run python scripts/build_corpus.py                     # load + summarize the corpus
uv run python scripts/render_figures.py                   # write cover + 37 body figures to output/figures/, four visual abstracts to output/abstracts/
uv run python scripts/validate_figures.py                 # write figure_manifest.json + contact sheets
uv run python scripts/generate_manuscript_variables.py    # derive manuscript numbers + List of Figures
uv run python scripts/build_manuscript.py                 # assemble output/manuscript.{md,html,pdf}
uv run python scripts/package_release.py --preview
uv run python scripts/audit_rendered_outputs.py --check   # reject raw tokens / render-hostile prose
uv run python scripts/sync_readme_provenance.py --check   # fail when README provenance spans are stale
uv run python scripts/audit_documentation_contracts.py --check
uv run python scripts/audit_publication_readiness.py --check # local publication findings only; future-release actions reported separately
uv run pytest --cov=src/entotech --cov-fail-under=90      # real-input suite and coverage
```

Run `lake build` where the pinned Lean toolchain is installed to verify the
formal core.

> **Ordering note:** `validate_figures.py` reads the `*.layout.json` readability
> sidecars that `render_figures.py` writes. Run render before validate — validating
> stale PNGs without first re-rendering marks every figure's layout rubric as
> missing and can produce spurious failures.

## Tracked release PDF

The preview creates a separate bundle under `output/` for each draft.
Keep the reviewed edition in `release/` intact during routine checks.
Only for an approved replacement after the build and audits pass,
`uv run python scripts/package_release.py` without `--preview` copies
`output/manuscript.pdf` to `release/EntoTech-manuscript.pdf`, writes
`release/manifest.json` (checksum, size, pages, figure count, source HEAD, build
commands), and refreshes `release/SHA256SUMS`. Verify the tracked bundle with:

```bash
cd release
shasum -a 256 -c SHA256SUMS
uv run python -m json.tool manifest.json
```

For an approved replacement, commit all three files together. `release/README.md`
records the regeneration contract. Citation metadata for manuscript version
0.1.0 is in the [report citation](releases/v0.1.0/CITATION.cff). Its DOI is
[10.5281/zenodo.25130683](https://doi.org/10.5281/zenodo.25130683).
[`publication_readiness.md`](publication_readiness.md) records the release
gates, artifact identity, and the future-release workflow.

## Template sidecar

The external [Docxology Template](https://github.com/docxology/template/tree/efa8b7f51eefa37254101401610cc54c219a8d54)
can register a separate EntoTech checkout as `projects/working/EntoTech`.
After generating and validating the native figures, run
`uv run python scripts/z_generate_manuscript_variables.py` in EntoTech to
stage the resolved manuscript at `output/manuscript/00_entotech.md`. Template
supplies the heading numbers and table of contents in its PDF and HTML.
Descriptive links land on the same sections in both editions. Keep
`output/web/` beside `output/figures/` for local images. Keep the `reading/`
folder inside each of `output/web/` and `output/pdf/` for linked documents. See the [evidence review](verification.md#template-evidence-review).
The hook
registers this generated input and copies the derived variables to
`output/entotech_variables.json` for Template’s evidence collector. It also
writes `output/entotech_claim_ledger.json` for the reviewed quotations. Use the
linked Template revision to enforce the path, row and occurrence count. Invoke
Template with `--project working/EntoTech` for the registered checkout. The
tracked manuscript configuration selects PDF and HTML for the sidecar. The
standalone commands above produce the native document and its audit.

## The one workflow that matters: ingest a sourced figure

Everything is configuration. To replace a seed ESTIMATE with a sourced FACT:

1. Edit the `value` and `source` of the metric in the relevant `data/*.yaml`.
2. Flip `tag: ESTIMATE` → `tag: FACT`.
3. Add the citation to `docs/manuscript/99_references.md`, keyed by the same source string.
4. Re-run the standalone build commands above. Every downstream number, projection,
   figure, and manuscript variable updates consistently — no code change.

`EntoTechCorpus.load().provenance_breakdown()` reports the FACT/ESTIMATE/MODEL share;
the regression tests in `tests/test_manuscript_consistency.py` keep the manuscript's
headline tables bound to the engine so prose numbers cannot silently drift.

## Where things live

- `data/*.yaml` — every number + provenance (the configurable heart).
- `src/entotech/` — calculations only (no hardcoded domain numbers; a test guards this).
- `scripts/` — thin I/O orchestrators (corpus build, variables, figures, manuscript).
- `docs/manuscript/` — modular sections (`NN_*.md`) + `_generated/` derived artifacts.
- `output/figures/` — cover + 37 deterministic body PNGs; `output/abstracts/` — four full-page visual abstracts for PDF pages 2–5; `output/manuscript.{md,html,pdf}` — the disposable built document.
- `release/` — tracked publication PDF, checksum file, provenance manifest, and regeneration notes.
- `data/visualization_scholarship.yaml` — source-backed FACT/ESTIMATE/MODEL disclosure guidance for the visualization audit.
- `data/biomimetics.yaml` — morphology→capability principles and physical bounds bound to named Lean theorems.
- `data/source_reconciliation.yaml` — advisory vendor-source access/edition ledger; it never promotes a vendor figure to FACT.
- `docs/market_research_dossier.md` — sourcing dossier with triangulation + honest gaps.
- `docs/market_source_reconciliation.md` — human-readable companion to the reconciliation ledger.

See [architecture.md](architecture.md) for the module/data-flow map and
[testing_philosophy.md](testing_philosophy.md) for the real-input testing posture.
