# Release artifacts

`release/` holds the reviewed publication snapshot. Unlike `output/`, this
directory is tracked. The only binary here is the built manuscript PDF; the
JSON manifest records the PDF checksum, byte size, page count, body-figure
count, source HEAD, and the exact build commands.

## Verify

```bash
cd release
shasum -a 256 -c SHA256SUMS
jq . manifest.json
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

`output/` remains disposable and is never committed. This directory is the
explicit exception for a publication handoff; it is not a second source of
truth. Every number in the PDF still traces to `data/*.yaml`, and every method
claim still traces to the engine and its tests.
