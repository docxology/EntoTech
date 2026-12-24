# Release artifacts

`release/` holds the reviewed publication snapshot. Unlike `output/`, this
directory is tracked. The only binary here is the built manuscript PDF, a
113-page release whose front matter carries the cover graphical abstract and
four full-page visual abstracts on pages 2–5. The JSON manifest records the PDF
checksum, byte size, page count, body-figure count, `visual_abstract_count: 4`
(for the front-matter abstracts, alongside the 37 numbered body figures),
manuscript version, citation file (`CITATION.cff`), source HEAD, and the exact
build commands.

Citation metadata lives in [`CITATION.cff`](../CITATION.cff) and
[`.zenodo.json`](../.zenodo.json). The assigned DOI is
[10.5281/zenodo.25130683](https://doi.org/10.5281/zenodo.25130683); the Zenodo
record currently hosts the original 9 December 2026 deposit, and the revised
113-page packet awaits re-deposit. The handoff record is
[`docs/publication_readiness.md`](../docs/publication_readiness.md): it records
the local gate pass, artifact identity, and the future-release workflow.

## Verify

```bash
cd release
shasum -a 256 -c SHA256SUMS
uv run python -m json.tool manifest.json
```

## Regenerate

From the repository root, rebuild the corpus, figures, generated variables,
and PDF, then copy the reviewed PDF into this directory:

```bash
uv run python scripts/render_figures.py
uv run python scripts/validate_figures.py
uv run python scripts/generate_manuscript_variables.py
uv run python scripts/build_manuscript.py
uv run python scripts/package_release.py
```

`scripts/package_release.py` refuses to run when `output/manuscript.pdf` is
absent. It also rewrites `SHA256SUMS` and `manifest.json`, so commit all three
files together after a review.

## Scope

`output/` remains disposable and is never committed; both `output/figures/` and
`output/abstracts/` are regenerated render targets. This directory is the
explicit exception for a publication handoff; it is not a second source of
truth. Every number in the PDF still traces to `data/*.yaml`, and every method
claim still traces to the engine and its tests.
