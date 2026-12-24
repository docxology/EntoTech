# tests

`tests/` of the EntoTech repository.

Part of the `entotech` EntoTech project.

## Contents
Files: `AGENTS.md`, `README.md`, `__init__.py`, `test_analysis.py`, `test_biomimetics.py`, `test_build.py`, `test_business_plan.py`, `test_claims.py`, `test_config.py`, `test_corpus.py`, `test_documentation_contracts.py`, `test_evidence.py`, `test_fermi.py`, `test_figures.py`, `test_formal_methods.py`, `test_guards_and_accessors.py`, `test_learning_curve.py`, `test_loader_hardening.py`, `test_loader_validation_depth.py`, `test_manuscript_consistency.py`, `test_methodology.py`, `test_milestones.py`, `test_numeric_guards.py`, `test_projections.py`, `test_provenance.py`, `test_provenance_integrity.py`, `test_publication_audit.py`, `test_recalibration.py`, `test_redteam_followups.py`, `test_release_bundle.py`, `test_rendered_output_audit.py`, `test_retired_vocabulary.py`, `test_sectors.py`, `test_simulation.py`, `test_source_reconciliation.py`, `test_tech_tree.py`, `test_visual_abstracts.py`, `test_visualization_scholarship.py` — 38 files total (36 Python modules)

## Register coverage

- `test_biomimetics.py` — real-register load plus negative schema, dangling
  capability/sector/evidence, duplicate ID, and Lean-theorem-name binding tests.
- `test_source_reconciliation.py` — real-register load plus negative schema, URL,
  date, duplicate key, and unknown-reference tests.
- `test_numeric_guards.py` — fail-closed numeric-domain regressions across the
  analysis, business-plan, projection, and simulation engines.
- `test_loader_hardening.py` — fail-closed loader and figure-sidecar hardening,
  including `png_sha256` fingerprint checks.
- `test_release_bundle.py` — checks the tracked release PDF against its manifest:
  113-page/37-body-figure/four-abstract counts, byte size, and `SHA256SUMS`
  SHA-256 digests.

## Visual abstract coverage

- `test_visual_abstracts.py` — the four-entry registry contract (unique
  filenames, pages 2–5, slugs and titles), corpus-bound row builders that must
  match engine values, rendering of four PNGs plus `.layout.json` sidecars, and
  the legibility contract (no clipped text, no overlaps, minimum body font at
  least 9 points).

## Publication-readiness coverage

- `test_publication_audit.py` — `CITATION.cff` identity (title, version, license,
  author ORCID, repository) against `docs/manuscript/config.yaml`, `pyproject.toml`,
  and `release/manifest.json`; the full audit reports `local_ready` with zero
  findings and 113 pages / four visual abstracts; external actions name the
  standing Zenodo archive and optional Template-edition validation steps; DOI
  assignment is absent once a DOI is configured; PDF front matter and metadata
  pass when `pdfinfo`/`pdftotext` are available; and a drifted citation title is
  flagged locally.

## Usage
- See `../README.md` for how this directory is produced and used.
