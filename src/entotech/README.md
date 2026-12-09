# entotech

Directory `entotech` inside the `entotech/src` tree of EntoTech.

Part of the `entotech/src` EntoTech project.

## Contents
Files: `AGENTS.md`, `README.md`, `__init__.py`, `analysis.py`, `biomimetics.py`, `business_plan.py`, `claims.py`, `config.py`, `corpus.py`, `documentation_contracts.py`, `evidence.py`, `fermi.py`, `figure_quality.py`, `figure_validation.py`, `figures.py`, `learning_curve.py`, `manuscript_build.py`, `manuscript_variables.py`, `methodology.py`, `milestones.py`, `project_paths.py`, `projections.py`, `provenance.py`, `publication_audit.py`, `recalibration.py`, `render_audit.py`, `sectors.py`, `simulation.py`, `source_reconciliation.py`, `tech_tree.py`, `visual_abstracts.py`, `visualization_scholarship.py`

## Register loaders

- `biomimetics.py` — fail-closed loader for `data/biomimetics.yaml`; validates
  physical-bound theorems against `EntoTechFormal/PhysicalBounds.lean`, capability
  and sector links against the Tech Tree/sectors, and evidence keys against the
  evidence register; exposes principle/bound summaries.
- `source_reconciliation.py` — fail-closed, advisory-only loader for
  `data/source_reconciliation.yaml` (access/edition dispositions, summary counts);
  it never promotes a vendor claim to FACT.

## Figures and release output

- `figures.py` — `FIGURE_ENTRIES` fixes the registry of 37 numbered body figures;
  `render_all()` writes each to `output/figures/` (`project_paths.FIGURES_DIR`)
  as a PNG plus a `.layout.json` readability sidecar, together with the cover
  graphical abstract.
- The assembled manuscript is a 112-page PDF: the cover, then the four full-page
  visual abstracts on pages 2–5, then the body carrying the 37 numbered figures.

## Visual abstracts

- `visual_abstracts.py` — registry and renderers for the four full-page visual
  abstracts on PDF pages 2–5: `02_market_landscape`, `03_capability_core`,
  `04_evidence_uncertainty`, and `05_decision_surface`.
  `VISUAL_ABSTRACT_ENTRIES` fixes each page, slug, title, caption, and alt text;
  each entry derives its `filename` from the slug. The four data builders read
  the live corpus rather than literal headline values.
  `render_visual_abstracts(corpus, out_dir)` writes 16:9 PNGs plus
  `.layout.json` readability sidecars to `output/abstracts/`
  (`project_paths.ABSTRACTS_DIR`).

## Publication readiness

- `publication_audit.py` — `audit_publication()` returns a
  `PublicationAuditReport` that separates two kinds of result. `findings` are
  local, in-repository defects (citation/manifest identity drift, a stale release
  checksum, a PDF that does not carry the manuscript title) and `local_ready` is
  true exactly when they are empty. `external_actions` are steps that cannot be
  completed inside the checkout — Cross-Forge/Advisor sign-off, DOI assignment,
  archive deposit, and Template edition validation — and are never counted as
  local failures. Optional `pdfinfo` / `pdftotext` checks are recorded and
  skipped, not failed, when those tools are absent. The report covers
  `CITATION.cff`, `docs/manuscript/config.yaml`, `pyproject.toml`, the release
  manifest and checksums, and the release PDF's front matter.

## Usage
- See `../../README.md` for how this directory is produced and used.
