# Versioning and releases

The development version is `2026.12.31` (unreleased). Use a real calendar date
in `YYYY.MM.DD` form. Update `pyproject.toml`, `uv.lock`, `__version__`,
`codemeta.json`, the root `CITATION.cff` and `.zenodo.json`, the planned
changelog heading and the working manuscript configuration together.
Keep the date of release and DOI absent from the software until assigned.

The [v0.1.0 report](../releases/v0.1.0.md) retains its December 9, 2026 date
and DOI. The root citation points to this report in `preferred-citation`.
The [citation](../releases/v0.1.0/CITATION.cff),
[report metadata](../releases/v0.1.0/zenodo-report.json) and
[reader configuration](../releases/v0.1.0/config.yaml) preserve the reviewed
local packet at commit `16b3e48c9538eb690d6e593c0c765dea49f52718`.
These files include corrections made after the original deposit. The
[external actions](../publication_readiness.md#external-actions) for the
revised PDF remain open under issue #19.

Both reader routes use that report configuration. A change to authors,
section order or other shared fields requires a new review. Run
`uv run python scripts/check_release_metadata.py` and
`uv run python scripts/audit_publication_readiness.py --check` to verify
both identities. Before any authorized release, regenerate the derived docs,
run the full verification sequence and add new notes under `docs/releases/`.
Only tag with maintainer authorization. Never move or delete tags or minted DOIs.
