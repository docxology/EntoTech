"""Regression guard for the Lean formal-methods core."""

from __future__ import annotations

import shutil
import subprocess

import pytest

from entotech.project_paths import PROJECT_ROOT

LEAN_SOURCES = (
    PROJECT_ROOT / "EntoTechFormal.lean",
    PROJECT_ROOT / "EntoTechFormal" / "Core.lean",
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
