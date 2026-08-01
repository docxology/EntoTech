# Tests Directory Guide

The suite is a real-input contract over real YAML, hand-computed expectations,
coverage, and generated artifact boundaries.

## Test Rules

- Do not replace production behavior with a test-double framework or snapshot-only
  assertions when approving numerical behavior.
- Prefer small failing-first tests for parser failures, provenance drift, figure
  sidecar contracts, manuscript placeholders, and public CLI behavior.
- Bind manuscript tables and figures to live engine output rather than copied
  constants.
- Keep seeded stochastic tests explicit about seed and sample size.
- When changing data schema or source policy, test both the parser and the real
  corpus files.

## Verification

Run targeted tests first, then:

```bash
uv run pytest --cov=src/entotech --cov-fail-under=90
```
