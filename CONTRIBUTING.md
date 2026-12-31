# Contributing to EntoTech

EntoTech is a configuration-driven research framework: quantitative inputs live
in `data/*.yaml`, computation lives in `src/entotech/`, and `scripts/` only
orchestrate I/O. Changes are expected to preserve that split and the provenance
contract.

## Setup

Requires Python 3.11+ and `uv`. Pandoc and a LaTeX engine (XeLaTeX) are needed
for the PDF; the pinned Lean toolchain is needed for `lake build`.

```bash
uv sync
```

## Clean-checkout verification

Run the full sequence from a clean checkout before opening a pull request:

```bash
uv sync
uv run python scripts/build_corpus.py
uv run python scripts/render_figures.py
uv run python scripts/validate_figures.py
uv run python scripts/generate_manuscript_variables.py
uv run python scripts/build_manuscript.py
uv run python scripts/package_release.py --preview
uv run pytest --cov=src/entotech --cov-fail-under=90
uv run ruff check .
uv run ruff format --check .
uv run mypy src scripts tests
uv run python scripts/audit_rendered_outputs.py --check
uv run python scripts/sync_readme_provenance.py --check
uv run python scripts/audit_documentation_contracts.py --check
uv run python scripts/audit_publication_readiness.py --check
lake build
```

The preview writes the current draft and its checksums into a new
`output/release-preview-*` directory and prints the three paths. Run
`shasum -a 256 -c SHA256SUMS` inside that directory. Its pagination can
differ from the reviewed edition. Then verify the tracked release separately.

```bash
cd release
shasum -a 256 -c SHA256SUMS
uv run python -m json.tool manifest.json
```

`output/` is disposable and must not be committed. Only when replacing the reviewed
edition, run `uv run python scripts/package_release.py` without `--preview`.
Commit `release/EntoTech-manuscript.pdf`, `release/manifest.json`, and
`release/SHA256SUMS` together.

## Pull requests

- Keep each PR focused and explain the behavior or data change it makes.
- Add or update tests for behavior changes; the suite must stay at or above the
  configured coverage floor.
- Update the affected documentation, including [architecture](docs/architecture.md),
  [quickstart](docs/quickstart.md), and
  [publication readiness](docs/publication_readiness.md), when a contract
  changes.
- Change every caller when you rename or replace a public symbol; no
  compatibility shims.
- Do not commit build products, credentials, or vendor PDFs.
- Report security issues privately as described in [SECURITY.md](SECURITY.md).

## Data-provenance rules

These rules are release gates, not style preferences.

- **No hardcoded numbers.** A domain value belongs in `data/*.yaml` with
  `{value, source, confidence, tag}`. Methodology constants live in
  `data/methodology.yaml`. Logic modules and scripts must not embed quantitative
  domain inputs.
- **Every metric is tagged.** `FACT` is reserved for primary, regulatory,
  peer-reviewed, or similarly authoritative operational sources. `ESTIMATE`
  covers domain and triangulated figures, including vendor market sizing.
  `MODEL` marks a computed value, with its derivation named in the claim ledger.
- **Claim-ledger binding.** Every headline number that appears in the manuscript
  must resolve through `data/claim_ledger.yaml` to a source or a named
  derivation. If a headline number changes, update its ledger row, the source in
  `docs/manuscript/99_references.md`, and the affected generated variables.
- **Vendor claims stay honest.** An inaccessible page is an access status in
  `data/source_reconciliation.yaml`, not a fact. A cited vendor figure remains
  `ESTIMATE`; do not promote it to `FACT`.
- **Generated, not typed.** Manuscript numbers come from
  `docs/manuscript/_generated/variables.json`. Do not hand-edit generated
  tables, captions, or variables; rebuild them.

## Audit gates

Every command in the clean-checkout sequence is required. In particular:

- `pytest` enforces real-input behavior, edge cases, and cross-artifact
  consistency.
- `ruff` and `mypy` enforce style and typing.
- `audit_rendered_outputs.py --check` rejects unresolved placeholders and
  render-hostile prose.
- `sync_readme_provenance.py --check` fails when either generated README
  provenance span is stale.
- `audit_documentation_contracts.py --check` enforces required docs,
  stale-phrase bans, method grounding, and figure traceability.
- `audit_publication_readiness.py --check` checks citation metadata, the release
  manifest, checksums, and PDF front matter.
- `lake build` verifies the formal core.

## Secrets

Never commit or paste API keys, tokens, credentials, private source text, or
unpublished vendor material into the repository, issues, pull requests, or
discussions. If a secret is exposed, rotate it and notify
daniel@activeinference.institute.
