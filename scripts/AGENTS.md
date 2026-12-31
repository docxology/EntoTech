# Scripts Directory Guide

Scripts are thin CLI and I/O wrappers over `src/entotech`. Keep commands stable;
the project guide treats script names and invocation shapes as public interfaces.

## Thin-Orchestrator Contract

- Put reusable computation, parsing, validation, and formatting in `src/entotech/`.
- Scripts may coordinate load order, parse CLI flags, read and write files, and
  report summaries.
- Do not duplicate validator or generator logic across scripts. Share helpers
  from the source package.
- Do not hand-edit generated `output/` artifacts. Run the generator that owns the
  artifact.
- Preserve the release order: corpus, figures (body figures, cover, and the four
  full-page visual abstracts), figure validation, manuscript variables, manuscript
  build, rendered-output audit, documentation-contract audit.

## Inventory

| Script | Delegates to | Notes |
| --- | --- | --- |
| `build_corpus.py` | `entotech.corpus`, `entotech.tech_tree`, `entotech.methodology` | Loads and cross-validates the corpus; prints a summary. |
| `render_figures.py` | `entotech.figures` (`render_all`, `fig_graphical_abstract`), `entotech.visual_abstracts.render_visual_abstracts` | Renders the 37 body figures and the cover graphical abstract to `output/figures/`, plus the four full-page visual abstracts (PDF pages 2–5) to `output/abstracts/`; prunes stale PNGs/`.layout.json` sidecars in both roots. |
| `validate_figures.py` | `entotech.figure_validation.build_figure_manifest` | Writes `figure_manifest.json`, contact sheets, `figure_audit.md`. |
| `generate_manuscript_variables.py` | `entotech.manuscript_variables` (`build_variables`, `to_markdown`), `entotech.figures.list_of_figures_markdown` | Writes `docs/manuscript/_generated/variables.{json,md}` + `list_of_figures.md`; the single source of truth for manuscript numbers. |
| `build_manuscript.py` | `entotech.manuscript_build.render` | Assembles `output/manuscript.md`; renders HTML/PDF via pandoc when available. |
| `package_release.py` | `entotech.figures`, `entotech.manuscript_build`, `entotech.project_paths` | Use `--preview` for a private draft bundle under `output/`. Without it, package the reviewed PDF and checksums in `release/`. |
| `audit_rendered_outputs.py` | `entotech.render_audit.audit` | Release gate for render hygiene (`--check`). |
| `audit_documentation_contracts.py` | `entotech.documentation_contracts.build_report` | Release gate for docs/method/figure traceability (`--check`). |
| `sync_readme_provenance.py` | `entotech.provenance`, `entotech.visualization_scholarship`, `entotech.corpus` | Rewrites the README provenance/scholarship label spans; `--check` fails on staleness. |
| `z_generate_manuscript_variables.py` | runs `generate_manuscript_variables.py` and calls `entotech.manuscript_build.assemble` | Stages the resolved manuscript in `output/manuscript/` with anchored headings for Template to number. Registers reviewed quotations through `entotech.quotation_evidence`. |

`_bootstrap.py` is the shared path bootstrap; keep it the only mechanism by
which scripts import `src/entotech` when run directly.

## Verification

Run the specific script you changed, then the downstream script that consumes its
artifact. For publication-facing script changes, run the full release sequence
from the root `AGENTS.md`.
