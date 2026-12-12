# scripts

Thin orchestrator scripts for the EntoTech project. All reusable computation,
parsing, validation, and formatting lives in `src/entotech/`; scripts only
bootstrap paths (`_bootstrap.py`), parse CLI flags, read and write files, and
delegate to module entrypoints.

Part of the `entotech` EntoTech project.

## Inventory

| Script | Purpose | Delegates to | Command |
| --- | --- | --- | --- |
| `build_corpus.py` | Load + cross-validate the corpus; print a summary. | `entotech.corpus.EntoTechCorpus.load`, `entotech.tech_tree`, `entotech.methodology` | `uv run python scripts/build_corpus.py` |
| `render_figures.py` | Render the cover graphical abstract + 37 body figures to `output/figures/` and four full-page visual abstracts to `output/abstracts/`, pruning stale PNGs and layout sidecars in both directories. | `entotech.figures.render_all`, `entotech.figures.fig_graphical_abstract`, `entotech.visual_abstracts.render_visual_abstracts` | `uv run python scripts/render_figures.py` |
| `validate_figures.py` | Validate rendered PNGs against the registry; write `figure_manifest.json`, contact sheets, and the figure audit report. | `entotech.figure_validation.build_figure_manifest` | `uv run python scripts/validate_figures.py` |
| `generate_manuscript_variables.py` | Derive every headline number from the corpus and write `docs/manuscript/_generated/variables.{json,md}` + `list_of_figures.md`. | `entotech.manuscript_variables.build_variables`, `entotech.manuscript_variables.to_markdown`, `entotech.figures.list_of_figures_markdown` | `uv run python scripts/generate_manuscript_variables.py` |
| `build_manuscript.py` | Assemble `output/manuscript.md` and, when `pandoc` + a LaTeX engine are present, render `manuscript.html` / `manuscript.pdf`. | `entotech.manuscript_build.render` | `uv run python scripts/build_manuscript.py` |
| `package_release.py` | Copy the reviewed PDF to tracked `release/` with `manifest.json` and `SHA256SUMS`; refuses when the PDF is absent. | `entotech.figures`, `entotech.manuscript_build`, `entotech.project_paths` | `uv run python scripts/package_release.py` |
| `audit_rendered_outputs.py` | Release gate: reject raw placeholders, render-hostile prose, and broken structure in rendered outputs. | `entotech.render_audit.audit` | `uv run python scripts/audit_rendered_outputs.py --check` |
| `audit_documentation_contracts.py` | Release gate: required docs, stale phrases, generated method variables, rendered method-grounding prose, figure-manifest traceability. | `entotech.documentation_contracts.build_report` | `uv run python scripts/audit_documentation_contracts.py --check` |
| `audit_publication_readiness.py` | Print the publication-readiness report; `--check` exits nonzero on local findings while listing external actions separately. | `entotech.publication_audit.audit_publication` | `uv run python scripts/audit_publication_readiness.py --check` |
| `sync_readme_provenance.py` | Sync the README provenance FACT-share and scholarship as-of labels from live sources (`--check` fails on staleness). | `entotech.provenance`, `entotech.visualization_scholarship`, `entotech.corpus` | `uv run python scripts/sync_readme_provenance.py` |
| `z_generate_manuscript_variables.py` | Template-pipeline hydration hook: runs the two manuscript scripts, then mirrors the resolved manuscript into `output/manuscript/` for the sibling template renderer (invoked by exact name). | `scripts/generate_manuscript_variables.py`, `scripts/build_manuscript.py` (subprocess) | `uv run python scripts/z_generate_manuscript_variables.py` |

The figure step has two output roots: `output/figures/` (cover graphical
abstract plus the 37 numbered body figures) and `output/abstracts/` (the four
full-page visual abstracts placed on pages 2–5, ahead of the body in the 112-page
release PDF). Both roots are pruned against the module registries so removed or
renamed figures cannot survive a re-render.

The publication audit splits its report in two. `findings` are local defects a
maintainer can fix in this checkout — citation/manifest identity drift, a stale
release checksum, or a PDF that does not carry the manuscript title — and
`--check` fails only on those. `external_actions` are standing publication steps
that a future release still needs (DOI registration for a version without one,
Zenodo archiving, edition validation); they are reported for the handoff and are
never counted as local failures. `local_ready` is true exactly when `findings`
is empty.

`_bootstrap.py` is the shared path helper that makes `src/` importable when a
script is run directly.

## Usage

- See `../README.md` for how this directory is produced and used, and
  `../docs/quickstart.md` for the release sequence.
