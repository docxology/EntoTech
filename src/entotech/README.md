# entotech

Directory `entotech` inside the `entotech/src` tree of EntoTech.

Part of the `entotech/src` EntoTech project.

## Contents
Files: `AGENTS.md`, `README.md`, `__init__.py`, `analysis.py`, `biomimetics.py`, `business_plan.py`, `claims.py`, `config.py`, `corpus.py`, `documentation_contracts.py`, `evidence.py`, `fermi.py`, `figure_quality.py`, `figure_validation.py`, `figures.py`, `learning_curve.py`, `manuscript_build.py`, `manuscript_variables.py`, `methodology.py`, `milestones.py`, `project_paths.py`, `projections.py`, `provenance.py`, `recalibration.py`, `render_audit.py`, `sectors.py`, `simulation.py`, `source_reconciliation.py`, `tech_tree.py`, `visualization_scholarship.py`

## Register loaders

- `biomimetics.py` — fail-closed loader for `data/biomimetics.yaml`; validates
  physical-bound theorems against `EntoTechFormal/PhysicalBounds.lean`, capability
  and sector links against the Tech Tree/sectors, and evidence keys against the
  evidence register; exposes principle/bound summaries.
- `source_reconciliation.py` — fail-closed, advisory-only loader for
  `data/source_reconciliation.yaml` (access/edition dispositions, summary counts);
  it never promotes a vendor claim to FACT.

## Usage
- See `../../README.md` for how this directory is produced and used.
