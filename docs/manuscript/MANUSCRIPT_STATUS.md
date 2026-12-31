# Manuscript Status

- **Project:** entotech
- **Manuscript title:** Entomology Technology (EntoTech): A Quantitative Cross-Sector Analysis and Business-Diligence Framework
- **Location:** `docs/manuscript/` — the canonical manuscript directory resolved by `entotech.project_paths.MANUSCRIPT_DIR`
- **Type:** Active publication-target manuscript ([ordered sections](config.yaml))
- **Status file purpose:** Tracks publication-readiness of the manuscript content in this directory.

## 2026-12-09 additions

- **Morphology / physical-bounds layer:** added §5.6–5.9 in
  `05_tech_tree_01_bioinspired_capabilities.md` (six bio-inspired transfer
  principles, the Lean-proved scaling bounds, diligence gates, and citation
  corrections) and §10.7 in `10_frontier_technologies_01_synthetic_morphology.md`
  (pigment patterning vs structural color, passive ventilation, tracheal oxygen
  scaling). The Tech Tree now carries 36 capability nodes / 49 prerequisite edges
  and critical depth 7; new figures `biomimetic_transfer` and
  `physical_scaling_bounds`, plus the `biomimetics` table.
- **Source reconciliation:** added §9.8 and `{{table:source_reconciliation}}`
  covering 15 citation keys / 16 URLs checked on 2026-12-09 (9 accessible,
  5 blocked, 1 partial), with the 36-advisory Stage-04 receipt caveat and the
  fibroin, chitosan, maggot, smart-pest, and BSF-CAPACITY corrections. No vendor
  figure was promoted to FACT.

## 2026-12-09 publication readiness

- **Local packet ready:** `scripts/audit_publication_readiness.py --check`
  reports `local_ready: true` with zero local findings for the 113-page PDF
  (four front-matter visual abstracts, 37 numbered body figures).
- **Publication record:** DOI
  [10.5281/zenodo.25130683](https://doi.org/10.5281/zenodo.25130683) assigned;
  the original 9 December 2026 deposit is archived. The revised 113-page packet
  still requires Zenodo re-deposit and coauthor sign-off (issue #19). See
  [publication readiness](../publication_readiness.md).
- **Citation metadata:** [`CITATION.cff`](../../CITATION.cff) carries the title,
  the three authors and their ORCIDs, version 0.1.0, release date 2026-12-09,
  license, and DOI; [`.zenodo.json`](../../.zenodo.json) carries the Zenodo
  deposit metadata.

## Front matter and publication target

- **Cover:** the PDF opens on a redesigned cover carrying the cover graphical
  abstract.
- **Visual abstracts:** four full-page visual abstracts occupy PDF pages 2–5,
  immediately after the cover and before the Contents. They are front matter,
  not numbered body figures, and their images render to `output/abstracts/`.
- **Body figures:** 37 numbered body figures follow in the manuscript body; the
  generated List of Figures numbers these only.
- **Retained publication packet:** the reviewed 113-page PDF is preserved in
  [the release directory](../../release/).

## Edition checks

The standalone build writes a working PDF and HTML reader under `output/`.
Page counts can change when links wrap or the table of contents changes.
The optional Template edition has its own pagination. Neither build replaces
the retained PDF. Review the exact new file and its digest before any
publication decision under issue #19.

[Build instructions](../quickstart.md)
