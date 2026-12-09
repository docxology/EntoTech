"""Regression guard for the Lean formal-methods core."""

from __future__ import annotations

import shutil
import subprocess

import pytest

from entotech.project_paths import PROJECT_ROOT

LEAN_SOURCES = (
    PROJECT_ROOT / "EntoTechFormal.lean",
    PROJECT_ROOT / "EntoTechFormal" / "Core.lean",
    PROJECT_ROOT / "EntoTechFormal" / "PhysicalBounds.lean",
)

PHYSICAL_BOUND_THEOREMS = (
    "area_scaling",
    "volume_scaling",
    "strength_scaling",
    "bending_stiffness_scaling",
    "metabolic_power_scaling",
    "square_cube_gap",
    "flight_power_exponent_gap",
    "flight_power_per_mass_gap",
    "plateau_triple_junction",
    "hexagon_interior_angle",
    "rhombic_cell_closure_cos_sq",
    "rhombic_cell_closure_sin_sq",
    "rhombic_cell_closure_tan_sq",
    "rhombic_interior_obtuse_cos",
    "rhombic_interior_acute_cos",
    "q10_power_monotone",
    "bilayer_bending_energy_nonnegative",
    "bilayer_curvature_square",
)


@pytest.mark.formal
def test_lean_formal_core_builds():
    # Non-silent gate: this verifies the documented `lake build` release step. It is
    # skipped (not passed) when the Lean toolchain is absent, and is selectable via
    # `-m formal` so a Lean-provisioned CI lane can make it a hard requirement.
    if shutil.which("lake") is None:
        pytest.skip(
            "Lake (Lean toolchain) is not installed; run `lake build` in a "
            "Lean-provisioned CI lane to gate on the formal core."
        )
    result = subprocess.run(
        ["lake", "build"],
        cwd=PROJECT_ROOT,
        check=False,
        text=True,
        capture_output=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_lean_formal_core_has_no_unproven_markers_or_axioms():
    for path in LEAN_SOURCES:
        text = path.read_text(encoding="utf-8")
        assert "sorry" not in text
        assert "\naxiom " not in text
        assert "\nopaque " not in text


def test_physical_bounds_declares_documented_theorems():
    text = (PROJECT_ROOT / "EntoTechFormal" / "PhysicalBounds.lean").read_text(encoding="utf-8")
    missing = [name for name in PHYSICAL_BOUND_THEOREMS if f"theorem {name}" not in text]
    assert not missing, f"Missing PhysicalBounds theorem declarations: {missing}"
