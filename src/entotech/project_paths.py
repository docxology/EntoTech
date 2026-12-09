"""Canonical filesystem paths for the EntoTech project.

Single source of truth for where data, output, and manuscript live. Nothing
hardcodes a path elsewhere.
"""

from __future__ import annotations

from pathlib import Path

# project_paths.py lives at src/entotech/ -> project root is two parents up.
PROJECT_ROOT: Path = Path(__file__).resolve().parents[2]
DATA_DIR: Path = PROJECT_ROOT / "data"
OUTPUT_DIR: Path = PROJECT_ROOT / "output"
FIGURES_DIR: Path = OUTPUT_DIR / "figures"
ABSTRACTS_DIR: Path = OUTPUT_DIR / "abstracts"
RELEASE_DIR: Path = PROJECT_ROOT / "release"
MANUSCRIPT_DIR: Path = PROJECT_ROOT / "docs" / "manuscript"

SECTORS_YAML: Path = DATA_DIR / "sectors.yaml"
TECH_TREE_YAML: Path = DATA_DIR / "tech_tree.yaml"
FERMI_YAML: Path = DATA_DIR / "fermi_models.yaml"
PROJECTIONS_YAML: Path = DATA_DIR / "projections.yaml"
BUSINESS_PLANS_YAML: Path = DATA_DIR / "business_plans.yaml"
CLAIM_LEDGER_YAML: Path = DATA_DIR / "claim_ledger.yaml"
SECTOR_OVERLAP_YAML: Path = DATA_DIR / "sector_overlap.yaml"
LEARNING_CURVES_YAML: Path = DATA_DIR / "learning_curves.yaml"
EVIDENCE_REGISTER_YAML: Path = DATA_DIR / "evidence_register.yaml"
METHODOLOGY_YAML: Path = DATA_DIR / "methodology.yaml"
VISUALIZATION_SCHOLARSHIP_YAML: Path = DATA_DIR / "visualization_scholarship.yaml"
RECALIBRATION_DECISIONS_YAML: Path = DATA_DIR / "recalibration_decisions.yaml"
SECTOR_DEPTH_YAML: Path = DATA_DIR / "sector_depth.yaml"
MILESTONES_YAML: Path = DATA_DIR / "milestones.yaml"
BIOMIMETICS_YAML: Path = DATA_DIR / "biomimetics.yaml"
SOURCE_RECONCILIATION_YAML: Path = DATA_DIR / "source_reconciliation.yaml"


def ensure_output_dirs() -> None:
    """Create output directories if absent (idempotent)."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    ABSTRACTS_DIR.mkdir(parents=True, exist_ok=True)
