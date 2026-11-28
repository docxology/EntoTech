# Manuscript Directory Guide

Source manuscript files are templates over generated variables and tables. Edit
them for claim boundaries, narrative structure, and citations, not for copied
headline numbers.

## Manuscript Rules

- Use `{{variable}}` placeholders and `{{table:...}}` includes for generated
  values. `scripts/build_manuscript.py` must fail on unresolved placeholders.
- Keep source claims aligned with `data/claim_ledger.yaml`,
  `data/evidence_register.yaml`, and `docs/manuscript/99_references.md`.
- Use descriptive section links with their explicit `#sec-...` targets so the
  links work in both editions.
- Do not overpromote sourced vendor estimates to facts. A citation makes a claim
  traceable, not necessarily true.
- Regenerate `_generated/variables.*`, `_generated/list_of_figures.md`, and
  `output/manuscript.*` through scripts.
- Do not add an `AGENTS.md` under `output/`; generated artifacts should remain
  disposable.

## Verification

Run:

```bash
uv run python scripts/generate_manuscript_variables.py
uv run python scripts/build_manuscript.py
uv run python scripts/audit_rendered_outputs.py --check
uv run python scripts/audit_documentation_contracts.py --check
```
