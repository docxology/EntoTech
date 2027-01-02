# Verification — EntoTech

Run these smoke checks from a clean checkout. For the full gate, use the
[clean-checkout verification sequence](../CONTRIBUTING.md#clean-checkout-verification)
to build the rendered artifacts before testing and enforce the coverage threshold.

```bash
uv run python scripts/generate_manuscript_variables.py
uv run python scripts/check_release_metadata.py
uv run pytest -q
```

| Surface | Verified by |
| --- | --- |
| Test smoke check | `uv run pytest -q` (rendered-output checks skip when artifacts are absent) |
| Manuscript sources | numbered sections match the ordered `files` list, are nonempty and resolve through the builder |
| Documentation | `docs/` pages and local links resolve |
| Versioning | calendar version agrees across software metadata. The v0.1.0 report retains its citation, DOI and release files |

## Draft packaging

Run `uv run python scripts/package_release.py --preview` after building the
native PDF. Each run prints the paths of a new draft PDF, manifest and
checksums under `output/`. Check both the draft and the retained packet as
described in the [clean checkout procedure](../CONTRIBUTING.md#clean-checkout-verification).
The release tests still enforce the 113-page reviewed edition.

## Reader files

Keep the native `output/reading/` directory and each Template reader’s local
`reading/` directory beside its entry file. Each contains the market research
dossier and the generated variables report. The web edition must resolve both
documents inside `output/web/`. Check the source
ledger links and inspect both PDFs for text beyond the page edges.

### Template evidence review

Run both Template stages on a clean sidecar after following the
[hook instructions](quickstart.md#template-sidecar). Stage 03 produces
the reader. Stage 04 also checks the evidence behind numerical statements.
Use the linked revision of Template. Earlier collectors can treat a number
quoted once as evidence for an unrelated statement.

The hook checks the file digests in [quotation_sources.json](manuscript/quotation_sources.json)
before it matches individual fields in the source reconciliation register
and the historical fibroin range in the sector file. Each record in
`output/entotech_claim_ledger.json` identifies the source field, units, role
and access status. Template allows that token once on the exact row in
`output/manuscript/00_entotech.md`. The report number identifies an edition.
Blocked sources remain blocked and the older fibroin range remains unverified.
Quoting a vendor claim does not establish a measured result.

If a source changes, review the affected scalar, edition, access status,
units, limits and rendered row against the source before updating its digest.
Regenerate the ledger through the hook, then rerun both stages. A successful
reader check does not authorize a release or resolve the deposit in issue #19.

## Expected results

The metadata check assembles the current source in memory using the generated
variables. Missing inputs, unknown values, tables or figures, and unresolved
placeholders fail the check. It also verifies release metadata, API module
coverage and checksums. Follow the [full build](quickstart.md#standalone-build)
for the rendered-output and publication audits.

Tests pass and the repository satisfies the required checks of
`docs/repository-standard.md`. Record exact command output when changing
results, figures, or manuscript claims.
