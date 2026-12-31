# Changelog

## [Unreleased]

## [2026.12.31] (planned)

- Use calendar versions for development. Keep the report citation, DOI and
  release metadata at v0.1.0. The software has no assigned release date or DOI.
- Add a package preview so PR checks keep the reviewed PDF and its manifest intact.
- Restore the reviewed section order, remove the template sections and check
  the entire manuscript against its manifest and generated variables.
- Publish both companion documents beside the reader. Let long source URLs
  wrap in the PDF and verify section identifiers in both editions.
- Bind each reviewed quotation and report identifier to a single table row
  in the Template reader. Keep historical estimates explicitly unverified.
- Pin the CI actions to commits, including setup-uv v7.6.0.
- Revised 113-page publication packet (37 numbered body figures, cover
  graphical abstract, four full-page visual abstracts) tracked in
  `release/manifest.json` with PDF SHA-256
  `14709c72bb78f00521f20fcdc9b3f3046e4490447de8abedee3ef1989957582b`;
  awaits Zenodo re-deposit under the existing DOI per issue #19.

## 0.1.0 — 2026-12-09

Initial public release.

- Twelve-sector corpus (11 established markets plus one frontier), a
  36-capability Tech Tree, Fermi estimates, 2035 projections, business plans,
  and risk/diligence analysis.
- 18 Lean theorems in `EntoTechFormal/PhysicalBounds.lean` covering
  similarity/allometric scaling, flight-power residuals, hexagon/Plateau
  arithmetic, rhombic closure, Q10 monotonicity, and bilayer bending.
- 37 numbered body figures, a cover graphical abstract, and four full-page
  visual abstracts in a 113-page PDF, with a tracked release manifest and
  SHA-256 checksums.
- Provenance system: FACT/ESTIMATE/MODEL tags, claim ledger, source
  reconciliation register, generated manuscript variables, and rendered-output,
  documentation, and publication-readiness audits.
- Citation and archive metadata: `CITATION.cff`, `.zenodo.json`, and DOI
  [10.5281/zenodo.25130683](https://doi.org/10.5281/zenodo.25130683).

### 2026-12-12 — author correction

- Corrected the author list to Daniel Ari Friedman, Tucker Chambers, and Joel
  Dietz across the manuscript, `CITATION.cff`, `.zenodo.json`, and Zenodo.
- Rebuilt the PDF, release manifest, and checksums under the same DOI.
