"""Build the gitignored artifacts the test suite reads, when a clean tree lacks them.

``output/`` and ``docs/manuscript/_generated/`` are ignored by git, so a fresh
clone has neither figures, the figure manifest, generated variables, nor the
combined manuscript. The project's own orchestrator scripts produce them; this
session-scoped fixture runs each script only when its artifact is absent and
stays silent on success.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
GENERATED_VARIABLES = PROJECT_ROOT / "docs" / "manuscript" / "_generated" / "variables.json"
FIGURE_MANIFEST = PROJECT_ROOT / "output" / "figures" / "figure_manifest.json"
MANUSCRIPT_MARKDOWN = PROJECT_ROOT / "output" / "manuscript.md"


def _run_script(script: str) -> None:
    try:
        subprocess.run(
            [sys.executable, f"scripts/{script}"],
            cwd=PROJECT_ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(
            f"scripts/{script} failed with exit code {exc.returncode}\n"
            f"--- stdout ---\n{exc.stdout}\n--- stderr ---\n{exc.stderr}"
        ) from exc


@pytest.fixture(scope="session", autouse=True)
def build_missing_artifacts() -> None:
    """Materialize absent build outputs once per test session."""
    if not GENERATED_VARIABLES.is_file():
        _run_script("generate_manuscript_variables.py")
    if not FIGURE_MANIFEST.is_file():
        _run_script("render_figures.py")
        _run_script("validate_figures.py")
    if not MANUSCRIPT_MARKDOWN.is_file():
        _run_script("build_manuscript.py")
