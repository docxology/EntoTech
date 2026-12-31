# API index — EntoTech

The package `entotech` lives in `src/entotech/` (development version 2026.12.31). The
[API overview](README.md) describes the documentation layout; this index lists
the modules that make up the public surface.

| Area | Modules (`src/entotech/`) |
| --- | --- |
| Corpus and sectors | `config.py`, `corpus.py`, `sectors.py`, `tech_tree.py`, `source_reconciliation.py`, `evidence.py`, `provenance.py` |
| Quantitative models | `fermi.py`, `projections.py`, `business_plan.py`, `milestones.py`, `learning_curve.py`, `biomimetics.py`, `methodology.py`, `analysis.py`, `simulation.py`, `recalibration.py` |
| Claims and publication | `claims.py`, `manuscript_variables.py`, `manuscript_build.py`, `quotation_evidence.py`, `publication_audit.py`, `render_audit.py`, `documentation_contracts.py`, `figure_quality.py`, `figure_validation.py` |
| Figures and visuals | `figures.py`, `visual_abstracts.py`, `visualization_scholarship.py`, `project_paths.py` |

## Entry points

- Package exports are declared in `src/entotech/__init__.py` (`__all__`, `__version__ = "2026.12.31"`).
- Thin producers live under `scripts/` (`build_corpus.py`,
  `generate_manuscript_variables.py`, `render_figures.py`,
  `build_manuscript.py`, and the audit scripts).
- `scripts/check_release_metadata.py` verifies version, documentation,
  manuscript, API-index module coverage, and release-manifest consistency.
