/-
Copyright (c) 2026 Daniel Ari Friedman. All rights reserved.
Released under MIT license as described in the file LICENSE.
Authors: Daniel Ari Friedman
-/

/-!
# EntoTech Physical Bounds

Dimensionless algebraic scaling and planar-geometry identities used when the corpus
reasons about physical bounds.

These theorems record only algebraic facts: how products of dimensionless scale
factors distribute across area, volume, strength, bending stiffness, and metabolic
power, that a square is smaller than a cube beyond unit scale, and that the angle
and closure arithmetic used by hexagonal and rhombic tiling arguments is consistent.
They are not empirical claims about any organism, material, device, or market. In
particular, the flight-power exponent 3.5, Q10 temperature coefficients, and all
other measured coefficients remain data and source claims, not Lean facts.

## Main results

- `area_scaling`: area scales as the square of a dimensionless length factor.
- `volume_scaling`: volume scales as the cube of a dimensionless length factor.
- `strength_scaling`: cross-section strength scales with area at fixed stress factor.
- `bending_stiffness_scaling`: the second moment scales as length to the fourth.
- `metabolic_power_scaling`: volume-based power scales as length cubed.
- `square_cube_gap`: at scale at least two, the square is strictly below the cube.
- `flight_power_exponent_gap`: the 3.5 exponent leaves a 1/2 residual over 3.
- `flight_power_per_mass_gap`: the same residual stated per unit mass.
- `plateau_triple_junction`: three 120-degree sectors close a planar junction.
- `hexagon_interior_angle`: the regular hexagon interior angle is 120 degrees.
- `rhombic_cell_closure_cos_sq`, `rhombic_cell_closure_sin_sq`,
  `rhombic_cell_closure_tan_sq`: rhombic-cell closure ratios 1/3, 2/3, and 2.
- `q10_power_monotone`: unit-or-greater bases keep powers at least one.
- `bilayer_bending_energy_nonnegative`: a squared bilayer curvature sum is nonnegative.
- `bilayer_curvature_square`: the bilayer curvature sum expands as a square.
-/

namespace EntoTechFormal.PhysicalBounds

/-- Area scales as the square of a dimensionless length factor. -/
theorem area_scaling (k L : Nat) : (k * L) * (k * L) = k * k * (L * L) := by
  ac_rfl

/-- Volume scales as the cube of a dimensionless length factor. -/
theorem volume_scaling (k L : Nat) :
    (k * L) * (k * L) * (k * L) = k * k * k * (L * L * L) := by
  ac_rfl

/-- Cross-section strength scales with area when the stress factor is fixed. -/
theorem strength_scaling (k L A : Nat) :
    (k * L) * (k * L) * A = k * k * (L * L) * A := by
  ac_rfl

/-- The second moment of area scales as length to the fourth power. -/
theorem bending_stiffness_scaling (k L I : Nat) :
    (k * L) * (k * L) * (k * L) * (k * L) * I =
      k * k * k * k * (L * L * L * L) * I := by
  ac_rfl

/-- Volume-based metabolic power scales as length cubed at fixed power density. -/
theorem metabolic_power_scaling (k L P : Nat) :
    (k * L) * (k * L) * (k * L) * P = k * k * k * (L * L * L) * P := by
  ac_rfl

/-- At scale at least two, the square is strictly smaller than the cube. -/
theorem square_cube_gap (k : Nat) (h : 2 ≤ k) : k * k < k * k * k := by
  have hk1 : 1 < k := by omega
  have hk0 : 0 < k * k := Nat.mul_pos (by omega) (by omega)
  calc
    k * k = (k * k) * 1 := (Nat.mul_one (k * k)).symm
    _ < (k * k) * k := Nat.mul_lt_mul_of_pos_left hk1 hk0
    _ = k * k * k := rfl

/-- Empirical flight-power exponent used by the Thompson scaling argument. -/
def flightPowerExponent : Rat := 7 / 2

/-- Empirical mass-scaling exponent for available muscle power. -/
def musclePowerExponent : Rat := 3

/-- The 3.5 flight-power exponent leaves a 1/2 residual over the mass exponent 3. -/
theorem flight_power_exponent_gap :
    flightPowerExponent - musclePowerExponent = 1 / 2 := by
  simp only [
    flightPowerExponent, musclePowerExponent, Rat.sub_def', Rat.div_def, Rat.inv_def,
    Rat.mul_def',
  ]
  rfl

/-- The flight-power residual is strictly positive: demand outgrows mass-scaled supply. -/
theorem flight_power_per_mass_gap : 0 < flightPowerExponent - musclePowerExponent := by
  rw [flight_power_exponent_gap]
  have h2 : (0 : Rat) < 2 := by
    show (0 : Rat) < ((2 : Nat) : Rat)
    rw [Rat.natCast_pos]
    decide
  have hi : (0 : Rat) < (2 : Rat)⁻¹ := Rat.inv_pos.mpr h2
  simpa [Rat.div_def] using hi

/-- Three 120-degree sectors close a planar triple junction. -/
theorem plateau_triple_junction : (120 : Rat) + 120 + 120 = 360 := by
  simp only [Rat.add_def']
  rfl

/-- The regular hexagon interior angle is 120 degrees. -/
theorem hexagon_interior_angle : ((6 : Rat) - 2) * 180 / 6 = 120 := by
  simp only [Rat.sub_def', Rat.div_def, Rat.inv_def, Rat.mul_def']
  rfl

/-- Squared cosine of the HALF-angle θ in the rhombic-cell closure relation.

Thompson's relation is cos θ = 1/√3 for the half-angle between a rhombus face
and the cell axis; hence cos²θ = 1/3. This is NOT the cosine of the rhombus
interior angle. -/
def cosSqHalf : Rat := 1 / 3

/-- The rhombic-cell half-angle cosine-squared closure ratio is one third. -/
theorem rhombic_cell_closure_cos_sq : cosSqHalf = 1 / 3 := rfl

/-- Squared sine of the rhombic-cell half-angle. -/
def sinSqHalf : Rat := 1 - cosSqHalf

/-- The rhombic-cell half-angle sine-squared ratio is two thirds. -/
theorem rhombic_cell_closure_sin_sq : sinSqHalf = 2 / 3 := by
  unfold sinSqHalf cosSqHalf
  simp only [Rat.sub_def', Rat.div_def, Rat.inv_def, Rat.mul_def']
  rfl

/-- Tangent squared of the rhombic-cell half-angle. -/
def tanSqHalf : Rat := sinSqHalf / cosSqHalf

/-- The rhombic-cell half-angle tangent-squared ratio is two. -/
theorem rhombic_cell_closure_tan_sq : tanSqHalf = 2 := by
  unfold tanSqHalf sinSqHalf cosSqHalf
  simp only [Rat.sub_def', Rat.div_def, Rat.inv_def, Rat.mul_def']
  rfl

/-- Cosine of the obtuse interior angle 2θ: cos(2θ) = 2cos²θ - 1 = -1/3.

Thompson's printed 54°44' is the HALF-angle; the rhombus obtuse (Maraldi)
interior angle is 2θ = 109°28'. Encoding the half-angle as the interior
angle would invert the sign. -/
def cosObtuseInterior : Rat := 2 * cosSqHalf - 1

/-- The rhombic-cell obtuse interior angle has cosine -1/3. -/
theorem rhombic_interior_obtuse_cos : cosObtuseInterior = -1 / 3 := by
  unfold cosObtuseInterior cosSqHalf
  simp only [Rat.sub_def', Rat.div_def, Rat.inv_def, Rat.mul_def']
  rfl

/-- Cosine of the acute interior angle π - 2θ, which is +1/3. -/
def cosAcuteInterior : Rat := -cosObtuseInterior

/-- The rhombic-cell acute interior angle has cosine +1/3. -/
theorem rhombic_interior_acute_cos : cosAcuteInterior = 1 / 3 := by
  unfold cosAcuteInterior cosObtuseInterior cosSqHalf
  simp only [Rat.sub_def', Rat.div_def, Rat.inv_def, Rat.mul_def']
  rfl

/-- Powers of a unit-or-greater base stay at least one. -/
theorem q10_power_monotone (q n : Nat) (h : 1 ≤ q) : 1 ≤ q ^ n := by
  induction n with
  | zero => simp
  | succ n ih =>
      rw [Nat.pow_succ]
      simpa using Nat.mul_le_mul ih h

/-- A squared bilayer curvature sum is nonnegative. -/
theorem bilayer_bending_energy_nonnegative (k1 k2 : Int) :
    0 ≤ (k1 + k2) * (k1 + k2) := by
  rcases Int.le_total 0 (k1 + k2) with h | h
  · exact Int.mul_nonneg h h
  · exact Int.mul_nonneg_of_nonpos_of_nonpos h h

/-- The bilayer curvature sum expands as a square. -/
theorem bilayer_curvature_square (k1 k2 : Int) :
    (k1 + k2) * (k1 + k2) = k1 * k1 + 2 * k1 * k2 + k2 * k2 := by
  simp only [Int.add_mul, Int.mul_add, Int.two_mul, Int.mul_comm k2 k1]
  ac_rfl

end EntoTechFormal.PhysicalBounds
