"""Regression guard for the Lean formal-methods scaffold."""

from __future__ import annotations

import shutil
import subprocess

import pytest

from entotech.project_paths import PROJECT_ROOT

LEAN_SOURCES = (
    PROJECT_ROOT / "EntoTechFormal.lean",
    PROJECT_ROOT / "EntoTechFormal" / "Core.lean",
)


def test_lean_formal_core_builds():
    if shutil.which("lake") is None:
        pytest.skip("Lake is not installed")
    result = subprocess.run(
        ["lake", "build"],
        cwd=PROJECT_ROOT,
        check=False,
        text=True,
        capture_output=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_lean_formal_core_has_no_placeholders_or_axioms():
    for path in LEAN_SOURCES:
        text = path.read_text(encoding="utf-8")
        assert "sorry" not in text
        assert "\naxiom " not in text
        assert "\nopaque " not in text
