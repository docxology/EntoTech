# Formal Methods Core

EntoTech now includes a small Lean 4 package that formalizes structural contracts
shared by the Python loaders and analysis surfaces. It is intentionally narrow:
Lean proves generic invariants, while all domain values and assumptions remain in
`data/*.yaml` with provenance.

## What Lean covers

- `Metric.withValue_preserves_provenance` proves that changing a metric value keeps
  the same provenance record.
- `MarketFunnel.som_le_tam` proves the TAM/SAM/SOM ordering is transitive.
- `FactorBand.low_le_high` proves a low/mid/high Fermi band is ordered end to end.
- `ScenarioBand.bear_le_bull` proves the bear/base/bull ordering is transitive.
- `OverlapDeduction.net_nonnegative` proves a bounded overlap deduction cannot make
  the net value negative; `OverlapDeduction.net_le_gross` proves the deduction does
  not increase the headline.
- `PortfolioWeights.weight_conservation` proves that a declared allocation total is
  exactly conserved by its component weights.
- `SectorDepthRow.complete_iff_no_missing_lanes` proves that a complete local
  sector-depth row has zero missing lanes, and conversely.

## What Lean does not cover

The Lean files do not assert that any EntoTech market size, CAGR, price, discount
rate, or adoption assumption is true. Those remain editable YAML inputs. The formal
core is a proof boundary for loader and audit invariants, not a replacement for
the evidence register, claim ledger, or real-input Python tests.

## Commands

```bash
lake build
uv run pytest tests/test_formal_methods.py
```

The pytest gate builds the Lean package when Lake is installed and scans the formal
sources for unfinished proof markers or custom axiom declarations.
