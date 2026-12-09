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

## Physical bounds

`EntoTechFormal/PhysicalBounds.lean` adds dimensionless algebraic scaling and
planar-geometry identities. These are statements about products of scale factors
and exact angle/closure arithmetic, not measurements:

- `area_scaling`, `volume_scaling`, `strength_scaling`,
  `bending_stiffness_scaling`, and `metabolic_power_scaling` prove that
  dimensionless area, volume, cross-section strength, second moment, and
  volume-based power follow the expected powers of a length scale factor.
- `square_cube_gap` proves that at scale at least two the square is strictly
  below the cube.
- `flight_power_exponent_gap` and `flight_power_per_mass_gap` prove the
  arithmetic that a 3.5 exponent leaves a residual of 1/2 over 3.
- `plateau_triple_junction` and `hexagon_interior_angle` prove the 120-degree
  triple-junction and regular-hexagon interior-angle arithmetic.
- `rhombic_cell_closure_cos_sq`, `rhombic_cell_closure_sin_sq`, and
  `rhombic_cell_closure_tan_sq` prove the rhombic-cell HALF-angle closure ratios
  1/3, 2/3, and 2. The half-angle θ satisfies cos θ = 1/√3; it is not the rhombus
  interior angle. `rhombic_interior_obtuse_cos` and `rhombic_interior_acute_cos`
  prove the interior-angle cosines −1/3 and +1/3 respectively, so encoding the
  half-angle as the interior angle cannot pass silently.
- `q10_power_monotone` proves that powers of a unit-or-greater base stay at
  least one.
- `bilayer_bending_energy_nonnegative` and `bilayer_curvature_square` prove the
  nonnegativity and expansion of the squared bilayer curvature sum.

The empirical coefficients and thresholds referenced by these models remain
data/source claims, not Lean facts. In particular the flight-power exponent 3.5,
Q10 values, material stiffness values, and any organism- or market-specific
scaling measurements are not asserted by `PhysicalBounds.lean`.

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
