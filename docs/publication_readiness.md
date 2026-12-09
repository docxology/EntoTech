# Publication Readiness

**Status: the local publication packet is ready; external actions remain.** This
document is the handoff record for the native EntoTech edition. It does not
assert Cross-Forge/Advisor sign-off, an owner publication approval, an assigned
DOI, or an archive deposit. Those are listed as external actions below and are
not represented as completed work.

## Artifact identity

| Field | Value |
| --- | --- |
| Title | Entomology Technology (EntoTech): A Quantitative Cross-Sector Analysis and Business-Diligence Framework |
| Author | Daniel Ari Friedman (Active Inference Institute; FractAI) |
| ORCID | [0000-0001-6232-9096](https://orcid.org/0000-0001-6232-9096) |
| Manuscript version | 0.1.0 |
| Release date | 2026-12-09 |
| License | MIT (code and data); third-party quotations retain their original terms |
| Citation metadata | [`CITATION.cff`](../CITATION.cff) |
| Release PDF | [`release/EntoTech-manuscript.pdf`](../release/EntoTech-manuscript.pdf) |
| Release record | [`release/manifest.json`](../release/manifest.json) and [`release/SHA256SUMS`](../release/SHA256SUMS) |
| PDF extent | 112 pages; 8,303,381 bytes |
| PDF SHA-256 | `0ea54e8fb15c8b9f3afe44a88fc644248b3a3ec4d61b3443bc7d1b6d9385609b` |
| Visuals | One cover graphical abstract, four full-page visual abstracts on pages 2–5, and 37 numbered body figures |
| DOI | Forthcoming; not yet assigned |

The release manifest is the authoritative record of the PDF byte count, page
count, SHA-256 digest, body-figure count, visual-abstract count, manuscript
version, and DOI state. `SHA256SUMS` covers the PDF and manifest.

## Local gate

The complete release sequence was run on 2026-12-09. The publication audit is
the final local check: `local_ready: true` and zero findings.

| Check | Command | Result |
| --- | --- | --- |
| Publication packet | `uv run python scripts/audit_publication_readiness.py --check` | 0 findings; external actions reported separately |
| Test suite | `uv run pytest --cov=src/entotech --cov-fail-under=90` | 91.80% coverage; full suite green |
| Type checking | `uv run mypy src scripts tests` | Clean over 78 files |
| Lint and format | `uv run ruff check .` and `uv run ruff format --check .` | Clean |
| Formal core | `lake build` | Successful, 5 jobs |
| Figure manifest | `uv run python scripts/validate_figures.py` | 38 valid entries |
| Rendered output | `uv run python scripts/audit_rendered_outputs.py --check` | 0 findings |
| Documentation | `uv run python scripts/audit_documentation_contracts.py --check` | 0 findings |
| Release checksum | `cd release && shasum -a 256 -c SHA256SUMS` | PDF and manifest OK |
| PDF front matter | `pdftotext` page checks | Abstract pages 2–5; Contents page 6 |

The PDF carries the manuscript title, author, subject, and keywords as document
metadata. The title page and citation block identify the DOI as forthcoming
until an identifier is assigned.

## What the packet contains

- A 112-page native PDF with a cover graphical abstract, four full-page visual
  abstracts ahead of the Contents, and 37 numbered body figures.
- One configurable corpus: 12 sectors, a 36-capability technology tree, Fermi
  estimates, 2035 projections, business plans, and a bio-inspired morphology and
  physical-bounds layer.
- Provenance-bearing `data/*.yaml` inputs, a claim ledger, a source-reconciliation
  register, generated manuscript variables, and the tested assembly pipeline.
- A tracked release PDF, manifest, and checksum file; citation metadata in
  `CITATION.cff`.

## External actions

These steps cannot be completed truthfully inside this checkout:

1. **Cross-Forge/Advisor sign-off and owner publication approval.** The release
   tasks `ento-6` and `ento-12` remain open for this external lane.
2. **Assign a DOI and replace `"forthcoming"`** in
   `docs/manuscript/config.yaml`; rebuild the PDF and repackage the release.
3. **Deposit the release PDF, manifest, and `CITATION.cff`** in the chosen
   publication archive or publisher system.
4. **Validate the Template edition if it is submitted.** The native edition is
   the publication packet; the Template sidecar is a separate render lane.

## Known limits

- The historical Template Stage 04 run reported 36 combined vendor-edition and
  numeric-source advisories. Its row-level report is not retained in this
  repository; the retained reconciliation covers 15 citation keys and 16 URLs
  (9 accessible, 5 blocked, 1 partial). No vendor figure was promoted to FACT.
- The source-access status reflects checks made on 2026-12-09. A blocked or
  partial page is an access status, not a claim of independent confirmation.
- The report is a diligence framework, not investment advice. Vendor figures
  remain ESTIMATE unless a primary or regulatory source pins them.
- External sign-off, DOI assignment, and archive deposit are not local release
  gates and are not claimed here.

## Reproduce

From a clean checkout with the pinned dependencies:

```bash
uv sync
uv run python scripts/build_corpus.py
uv run python scripts/render_figures.py
uv run python scripts/validate_figures.py
uv run python scripts/generate_manuscript_variables.py
uv run python scripts/build_manuscript.py
uv run python scripts/package_release.py
uv run python scripts/audit_publication_readiness.py --check
lake build
```

`output/` is disposable; `release/` is the tracked publication handoff.

## Sign-off record

- **Local publication audit:** 2026-12-09, `local_ready: true`, zero local
  findings. The exact report is reproducible with the publication audit command
  above.
- **External sign-off:** pending; no signature is asserted.
- **DOI:** pending; no identifier is asserted.

How to cite: use [`CITATION.cff`](../CITATION.cff) and the release PDF. The DOI
line will be updated after assignment.
