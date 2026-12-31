# Publication Readiness

**Status: local packet ready; revised PDF pending re-deposit.** The native
EntoTech edition is published as manuscript version 0.1.0 under the assigned
Zenodo DOI. The original 9 December 2026 deposit is archived. The local
113-page revision passed its release gates, but it has not been re-deposited;
the Zenodo update and coauthor sign-off remain external handoff actions tracked
in issue #19.

## Artifact identity

| Field | Value |
| --- | --- |
| Title | Entomology Technology (EntoTech): A Quantitative Cross-Sector Analysis and Business-Diligence Framework |
| Authors | Daniel Ari Friedman (Active Inference Institute; FractAI), Tucker Chambers, Joel Dietz (Massachusetts Institute of Technology) |
| ORCID | Friedman: [0000-0001-6232-9096](https://orcid.org/0000-0001-6232-9096) · Dietz: [0009-0007-4948-9192](https://orcid.org/0009-0007-4948-9192) |
| Manuscript version | 0.1.0 |
| Release date | 2026-12-09 |
| License | MIT (code and data); third-party quotations retain their original terms |
| DOI | [10.5281/zenodo.25130683](https://doi.org/10.5281/zenodo.25130683) |
| Archive record | Zenodo deposit for manuscript version 0.1.0 (original 9 December 2026 PDF) |
| Citation metadata | [`CITATION.cff`](releases/v0.1.0/CITATION.cff) and [Zenodo report metadata](releases/v0.1.0/zenodo-report.json) |
| Release PDF | [`release/EntoTech-manuscript.pdf`](../release/EntoTech-manuscript.pdf) |
| Release record | [`release/manifest.json`](../release/manifest.json) and [`release/SHA256SUMS`](../release/SHA256SUMS) |
| PDF extent | 113 pages; 8,307,663 bytes |
| PDF SHA-256 | `14709c72bb78f00521f20fcdc9b3f3046e4490447de8abedee3ef1989957582b` |
| Visuals | One cover graphical abstract, four full-page visual abstracts on pages 2–5, and 37 numbered body figures |

The release manifest is the authoritative record of the PDF byte count, page
count, SHA-256 digest, body-figure count, visual-abstract count, manuscript
version, and citation file. `SHA256SUMS` covers the PDF and manifest. The
tracked PDF and the preferred report citation in the root `CITATION.cff`
carry the assigned DOI. The [software metadata](guides/versioning-and-releases.md)
describes unreleased development separately.

## Local gate

The complete release sequence was last run on 2026-12-24. The publication audit
is the final local check: `local_ready: true` and zero findings.

| Check | Command | Result |
| --- | --- | --- |
| Publication packet | `uv run python scripts/audit_publication_readiness.py --check` | 0 local findings |
| Test suite | `uv run pytest --cov=src/entotech --cov-fail-under=90` | 92.14% coverage across 6,564 statements; full suite green |
| Type checking | `uv run mypy src scripts tests` | Clean over 79 files |
| Lint and format | `uv run ruff check .` and `uv run ruff format --check .` | Clean |
| Formal core | `lake build` | Successful, 5 jobs |
| Figure manifest | `uv run python scripts/validate_figures.py` | 38 valid entries |
| Rendered output | `uv run python scripts/audit_rendered_outputs.py --check` | 0 findings |
| Documentation | `uv run python scripts/audit_documentation_contracts.py --check` | 0 findings |
| Release checksum | `cd release && shasum -a 256 -c SHA256SUMS` | PDF and manifest OK |
| PDF front matter | `pdftotext` page checks | Abstract pages 2–5; Contents page 6 |

The PDF carries the manuscript title, author, subject, and keywords as document
metadata, and the assigned DOI appears in the title-page citation block.

## What the packet contains

- A 113-page native PDF with a cover graphical abstract, four full-page visual
  abstracts ahead of the Contents, and 37 numbered body figures.
- One configurable corpus: 12 sectors, a 36-capability technology tree, Fermi
  estimates, 2035 projections, business plans, and a bio-inspired morphology and
  physical-bounds layer.
- Provenance-bearing `data/*.yaml` inputs, a claim ledger, a source-reconciliation
  register, generated manuscript variables, and the tested assembly pipeline.
- A tracked release PDF, manifest, and checksum file; citation metadata in
  `docs/releases/v0.1.0/CITATION.cff` and `docs/releases/v0.1.0/zenodo-report.json`.

## External actions

The local packet is ready. The following actions remain outside this checkout
and are tracked in issue #19:

- Re-deposit the revised 113-page PDF, manifest, and citation metadata in the
  existing Zenodo record (10.5281/zenodo.25130683), then record the new deposit
  date and artifact identity here.
- Obtain coauthor approval for public posting of the revised PDF.

Future versions follow the workflow below.

## Future releases

1. Prepare a new report configuration and citation and deposit records in a
   new edition directory. Keep the prior report metadata intact.
2. Publish a new version in the same Zenodo record; Zenodo issues a version DOI
   for the new deposit.
3. Update the citation metadata, README badge, and this readiness record to the
   new version DOI, then rebuild and repackage the PDF and release bundle.

## Known limits

- The historical Template Stage 04 run reported 36 combined vendor-edition and
  numeric-source advisories. Its row-level report is not retained in this
  repository; the retained reconciliation covers 15 citation keys and 16 URLs
  (9 accessible, 5 blocked, 1 partial). No vendor figure was promoted to FACT.
- The source-access status reflects checks made on 2026-12-09. A blocked or
  partial page is an access status, not a claim of independent confirmation.
- The report is a diligence framework, not investment advice. Vendor figures
  remain ESTIMATE unless a primary or regulatory source pins them.
- The Template sidecar is an optional render lane; the native PDF is the
  publication packet.

## Reproduce

From a clean checkout with the pinned dependencies:

```bash
uv sync
uv run python scripts/build_corpus.py
uv run python scripts/render_figures.py
uv run python scripts/validate_figures.py
uv run python scripts/generate_manuscript_variables.py
uv run python scripts/build_manuscript.py
uv run python scripts/package_release.py --preview
uv run python scripts/audit_publication_readiness.py --check
lake build
```

The preview checks the draft in `output/`. The readiness audit checks the
reviewed packet in `release/`. Draft pagination can differ from that edition.

## Release record

- **Local publication audit:** 2026-12-24, `local_ready: true`, zero local
  findings. The exact report is reproducible with the publication audit command
  above.
- **DOI:** assigned as 10.5281/zenodo.25130683 for manuscript version 0.1.0.
- **Archive deposit:** the original 9 December 2026 deposit is archived in the
  Zenodo record for this DOI. The revised 113-page packet is not yet deposited.
- **Review remediation:** the 2026-12-23 local revision resolves the #19
  publication-review blockers in the manuscript source (reproducibility link,
  canonical headline values, assistance disclosure and acknowledgments, and
  non-advice scope). The Zenodo record still holds the original 9 December 2026
  deposit; depositing this revised PDF and obtaining coauthor approval for public
  posting remain external handoff actions.

How to cite: use [`CITATION.cff`](../CITATION.cff), the release PDF, and the DOI
[10.5281/zenodo.25130683](https://doi.org/10.5281/zenodo.25130683).
