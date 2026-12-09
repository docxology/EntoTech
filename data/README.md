# data

`data/` of the EntoTech repository.

Part of the `entotech` EntoTech project.

## Contents
Files: `AGENTS.md`, `README.md`, `biomimetics.yaml`, `business_plans.yaml`, `claim_ledger.yaml`, `evidence_register.yaml`, `fermi_models.yaml`, `learning_curves.yaml`, `methodology.yaml`, `milestones.yaml`, `projections.yaml`, `recalibration_decisions.yaml`, `sector_depth.yaml`, `sector_overlap.yaml`, `sectors.yaml`, `source_reconciliation.yaml`, `tech_tree.yaml`, `visualization_scholarship.yaml`

## Register files

- `biomimetics.yaml` — six morphology→capability principles plus 16 physical
  bounds; each bound names the Lean theorem in `EntoTechFormal/PhysicalBounds.lean`
  that proves it, and each principle cross-links capabilities, sectors, and
  evidence keys.
- `source_reconciliation.yaml` — advisory vendor-source access/edition ledger
  (15 citation keys). It records dispositions; it never promotes a vendor figure
  to FACT or changes a market value.
- `visualization_scholarship.yaml` — statistical-visualization source ledger that
  governs the disclosure contract for the single cover graphical abstract on page
  1, the four full-page visual abstracts on PDF pages 2–5 ahead of the Contents,
  and the 37 numbered body figures. It never changes market values, CAGRs, TRLs,
  or sector priorities.

## Render targets and release

- `output/figures/` — the cover graphical abstract and 37 numbered body figures.
- `output/abstracts/` — the four full-page visual abstracts for PDF pages 2–5.

The reviewed release in `release/` is a 112-page PDF whose front matter runs
cover graphical abstract (page 1), four full-page visual abstracts (pages 2–5),
then Contents, ahead of the 37 numbered body figures.

## Usage
- See `../README.md` for how this directory is produced and used.
