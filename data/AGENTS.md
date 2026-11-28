# Data Directory Guide

This directory is the source of every quantitative input. Do not move a number
into Python or manuscript prose to make a table, figure, or claim easier to edit.

## Provenance Rules

- Every metric-like value needs `source`, `confidence`, and `tag`.
- Use `tag: FACT` only for official, peer-reviewed, filing, or similarly primary
  operational facts. Vendor market-sizing remains `ESTIMATE` unless the project
  explicitly documents tight convergence.
- Avoid low-information source text such as "domain estimate", "not sourced", or
  "[see dossier]". Name source keys or an explicit EntoTech methodology-policy
  assumption surface.
- Keep market inputs in sector/projection/business-plan YAMLs. Put non-market
  diligence facts, regulatory gates, operating records, and safety frames in
  `evidence_register.yaml`. Use `source_values` for additional numeric values
  from the same record's source, with a unit in the field name and a table,
  row, or paragraph locator for each value.
- When a public anchor changes, update the source string, evidence register,
  references, generated variables, and manuscript claim boundary together.

## Verification

Run at least:

```bash
uv run python scripts/build_corpus.py
uv run pytest tests/test_provenance.py tests/test_evidence.py -q
```

For publication-facing data changes, run the full release sequence from the root
`AGENTS.md`.
