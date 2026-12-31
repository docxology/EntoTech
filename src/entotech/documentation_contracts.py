"""Audit documentation, method, and figure-traceability contracts."""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from entotech import analysis as an
from entotech import figures, provenance, visualization_scholarship
from entotech.corpus import EntoTechCorpus
from entotech.project_paths import FIGURES_DIR, MANUSCRIPT_DIR, PROJECT_ROOT

DOCS_DIR = PROJECT_ROOT / "docs"
README_PATH = PROJECT_ROOT / "README.md"
MANIFEST_PATH = FIGURES_DIR / "figure_manifest.json"
VARIABLES_PATH = MANUSCRIPT_DIR / "_generated" / "variables.json"
RENDERED_MANUSCRIPT_PATH = PROJECT_ROOT / "output" / "manuscript.md"

REQUIRED_DOCS = (
    PROJECT_ROOT / "AGENTS.md",
    PROJECT_ROOT / "README.md",
    DOCS_DIR / "architecture.md",
    DOCS_DIR / "quickstart.md",
    DOCS_DIR / "testing_philosophy.md",
    DOCS_DIR / "visualization_guide.md",
    DOCS_DIR / "market_research_dossier.md",
    DOCS_DIR / "market_source_reconciliation.md",
    DOCS_DIR / "publication_readiness.md",
    PROJECT_ROOT / "CITATION.cff",
    PROJECT_ROOT / "release" / "README.md",
)

REQUIRED_TERMS: dict[Path, tuple[str, ...]] = {
    PROJECT_ROOT / "AGENTS.md": (
        "37 body figures, four full-page visual abstracts, plus cover",
        "audit_rendered_outputs.py",
        "audit_documentation_contracts.py",
        "audit_publication_readiness.py",
        "data/methodology.yaml",
        "scripts/package_release.py",
        "four full-page visual abstracts",
        "output/abstracts/",
        "113-page",
    ),
    PROJECT_ROOT / "README.md": (
        "scripts/validate_figures.py",
        "scripts/audit_documentation_contracts.py",
        "audit_publication_readiness.py",
        "CITATION.cff",
        "docs/publication_readiness.md",
        "data/visualization_scholarship.yaml",
        "audit_rendered_outputs.py",
        "scripts/package_release.py",
        "release/SHA256SUMS",
        "113-page PDF",
        "output/abstracts/",
    ),
    DOCS_DIR / "architecture.md": (
        "validate_figures.py",
        "audit_documentation_contracts.py",
        "analysis.method_validation_matrix()",
        "visualization_scholarship.py",
        "Rendered output audits reject raw placeholders",
    ),
    DOCS_DIR / "quickstart.md": (
        "audit_documentation_contracts.py",
        "audit_rendered_outputs.py",
        "figure_manifest.json",
        "visualization_scholarship.yaml",
        "FACT/ESTIMATE/MODEL",
        "scripts/package_release.py",
        "release/SHA256SUMS",
    ),
    DOCS_DIR / "testing_philosophy.md": (
        "audit_documentation_contracts.py",
        "analysis.method_validation_matrix()",
        "analysis.method_lane_coverage_summary()",
        "figure_manifest.json",
        "37 body figures",
    ),
    DOCS_DIR / "visualization_guide.md": (
        "audit_documentation_contracts.py",
        "editorial brief",
        "method-validation matrix",
        "analysis.method_lane_coverage_summary()",
        "analysis.statistical_visualization_audit()",
        "analysis.visualization_scholarship_standard_summary()",
        "analysis.statistical_visualization_lane_strength()",
        "analysis.visualization_disclosure_channel_summary()",
        "analysis.visualization_scholarship_gap_priorities()",
        "data/visualization_scholarship.yaml",
        "figure_manifest.json",
    ),
    DOCS_DIR / "market_research_dossier.md": (
        "FACT",
        "ESTIMATE",
        "Honest gaps",
    ),
    DOCS_DIR / "publication_readiness.md": (
        "External actions",
        "CITATION.cff",
        "113 pages",
        "DOI",
    ),
    PROJECT_ROOT / "CITATION.cff": (
        "cff-version: 1.2.0",
        "type: software",
        "license: MIT",
        "https://orcid.org/0000-0001-6232-9096",
        "113-page",
    ),
    PROJECT_ROOT / "release" / "README.md": (
        "113-page",
        "visual_abstract_count: 4",
        "CITATION.cff",
        "publication_readiness.md",
    ),
}

STALE_PHRASES = (
    "currently ~99%",
    "34 figures",
    "40 figures",
    "46 figures",
    "46 body figures",
    "Methods-to-figure decision map",
    "2 frontier sectors",
    "35 body figures",
    "108-page PDF",
    "Three-panel graphical abstract",
    "37 body figures plus cover",
    "37 figures",
    "30-node capability",
    "30 capability nodes",
    "112-page",
    "112 pages",
    "No external actions remain",
    "the archive deposit is complete",
    "Zenodo deposit of version 0.1.0 is complete",
)


@dataclass(frozen=True)
class DocumentationFinding:
    """One failed documentation or traceability contract."""

    contract: str
    path: str
    line: int
    message: str
    excerpt: str = ""


def _display_path(path: Path) -> str:
    """Return a stable repo-relative path when possible."""
    try:
        return str(path.relative_to(PROJECT_ROOT))
    except ValueError:
        return str(path)


def _line_for(text: str, needle: str) -> tuple[int, str]:
    """Return the first 1-based line and excerpt containing ``needle``."""
    for lineno, line in enumerate(text.splitlines(), start=1):
        if needle in line:
            return lineno, line.strip()
    return 0, ""


def prose_sources() -> list[Path]:
    """Return documentation and source manuscript files that should not drift."""
    manuscript_sources = [
        path for path in MANUSCRIPT_DIR.glob("*.md") if "_generated" not in path.parts
    ]
    return sorted([*REQUIRED_DOCS, *manuscript_sources])


def scan_missing_required_docs(
    paths: tuple[Path, ...] = REQUIRED_DOCS,
) -> list[DocumentationFinding]:
    """Find required documentation files missing from the repo."""
    return [
        DocumentationFinding(
            contract="required_documentation_surfaces",
            path=_display_path(path),
            line=0,
            message="required documentation file is missing",
        )
        for path in paths
        if not path.exists()
    ]


def scan_required_terms(
    required_terms: dict[Path, tuple[str, ...]] = REQUIRED_TERMS,
) -> list[DocumentationFinding]:
    """Find docs that no longer mention their load-bearing contracts."""
    findings: list[DocumentationFinding] = []
    for path, terms in required_terms.items():
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for term in terms:
            if term not in text:
                findings.append(
                    DocumentationFinding(
                        contract="required_documentation_terms",
                        path=_display_path(path),
                        line=0,
                        message=f"missing required term: {term}",
                    )
                )
    return findings


def scan_stale_phrases(
    paths: list[Path], stale_phrases: tuple[str, ...] = STALE_PHRASES
) -> list[DocumentationFinding]:
    """Find stale public-facing phrases that have already caused drift."""
    findings: list[DocumentationFinding] = []
    for path in paths:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for phrase in stale_phrases:
            lineno, excerpt = _line_for(text, phrase)
            if lineno:
                findings.append(
                    DocumentationFinding(
                        contract="stale_documentation_phrase",
                        path=_display_path(path),
                        line=lineno,
                        message=f"stale phrase remains: {phrase}",
                        excerpt=excerpt,
                    )
                )
    return findings


def scan_readme_provenance(
    corpus: EntoTechCorpus,
    path: Path = README_PATH,
) -> list[DocumentationFinding]:
    """Verify README's generated provenance spans match their live sources."""
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8")
    expected = (
        (
            "provenance_fact_share",
            provenance.README_FACT_SHARE_BEGIN,
            provenance.README_FACT_SHARE_END,
            provenance.provenance_fact_share_label(corpus.provenance_breakdown()),
        ),
        (
            "scholarship_as_of",
            visualization_scholarship.README_SCHOLARSHIP_AS_OF_BEGIN,
            visualization_scholarship.README_SCHOLARSHIP_AS_OF_END,
            visualization_scholarship.scholarship_as_of_label(
                visualization_scholarship.scholarship_as_of()
            ),
        ),
    )
    findings: list[DocumentationFinding] = []
    for label, begin, end, expected_value in expected:
        match = re.search(re.escape(begin) + r"(.*?)" + re.escape(end), text, flags=re.DOTALL)
        if match is None:
            findings.append(
                DocumentationFinding(
                    contract="readme_provenance_label",
                    path=_display_path(path),
                    line=0,
                    message=f"README {label} marker span is missing",
                )
            )
        elif match.group(1) != expected_value:
            findings.append(
                DocumentationFinding(
                    contract="readme_provenance_label",
                    path=_display_path(path),
                    line=0,
                    message=(
                        f"README {label} is stale: found {match.group(1)!r}, "
                        f"expected {expected_value!r}"
                    ),
                )
            )
    return findings


def _manifest_findings(
    manifest: dict[str, Any],
    method_rows: list[an.MethodValidationRow],
    *,
    contract: str = "figure_manifest_method_traceability",
) -> list[DocumentationFinding]:
    """Validate manifest figure rows against the analysis-level method matrix."""
    findings: list[DocumentationFinding] = []
    method_by_figure = {
        figure_number: row for row in method_rows for figure_number in row.figure_numbers
    }
    expected_modules = sorted({module for row in method_rows for module in row.test_modules})
    checks = {
        "figure_count": len(figures.RENDERED_FIGURE_ENTRIES),
        "body_figure_count": len(figures.FIGURE_ENTRIES),
        "method_validation_lane_count": len(method_rows),
        "method_validation_figure_count": len(method_by_figure),
        "method_validation_test_module_count": len(expected_modules),
    }
    for key, expected in checks.items():
        if manifest.get(key) != expected:
            findings.append(
                DocumentationFinding(
                    contract=contract,
                    path=_display_path(MANIFEST_PATH),
                    line=0,
                    message=f"{key}={manifest.get(key)!r}, expected {expected!r}",
                )
            )
    if not manifest.get("all_valid"):
        findings.append(
            DocumentationFinding(
                contract=contract,
                path=_display_path(MANIFEST_PATH),
                line=0,
                message="figure manifest all_valid is not true",
            )
        )
    expected_numbers = {0, *method_by_figure.keys()}
    present_numbers: set[int] = set()
    for row in manifest.get("figures", []):
        number = row.get("number")
        if not isinstance(number, int) or number not in expected_numbers:
            findings.append(
                DocumentationFinding(
                    contract=contract,
                    path=_display_path(MANIFEST_PATH),
                    line=0,
                    message=f"manifest row has unexpected figure number: {number!r}",
                )
            )
            continue
        present_numbers.add(number)
        if number == 0:
            expected_lanes = ["Cover graphical abstract"]
        else:
            expected_lanes = [method_by_figure[number].lane]
        if row.get("method_validation_lanes") != expected_lanes:
            findings.append(
                DocumentationFinding(
                    contract=contract,
                    path=_display_path(MANIFEST_PATH),
                    line=0,
                    message=(
                        f"figure {number} lanes={row.get('method_validation_lanes')!r}, "
                        f"expected {expected_lanes!r}"
                    ),
                )
            )
        for key in ("method_engine_methods", "method_data_inputs", "method_test_modules"):
            if not row.get(key):
                findings.append(
                    DocumentationFinding(
                        contract=contract,
                        path=_display_path(MANIFEST_PATH),
                        line=0,
                        message=f"figure {number} has empty {key}",
                    )
                )
        brief = row.get("editorial_brief")
        if not isinstance(brief, dict):
            findings.append(
                DocumentationFinding(
                    contract=contract,
                    path=_display_path(MANIFEST_PATH),
                    line=0,
                    message=f"figure {number} has no editorial_brief object",
                )
            )
            continue
        for key in (
            "decision_question",
            "insight_title",
            "data_relationship",
            "interpretation_risk",
            "review_focus",
        ):
            if not isinstance(row.get(key), str) or len(row[key].strip()) < 40:
                findings.append(
                    DocumentationFinding(
                        contract=contract,
                        path=_display_path(MANIFEST_PATH),
                        line=0,
                        message=f"figure {number} has weak or missing {key}",
                    )
                )
            if brief.get(key) != row.get(key):
                findings.append(
                    DocumentationFinding(
                        contract=contract,
                        path=_display_path(MANIFEST_PATH),
                        line=0,
                        message=f"figure {number} editorial_brief.{key} does not match row field",
                    )
                )
    if present_numbers != expected_numbers:
        findings.append(
            DocumentationFinding(
                contract=contract,
                path=_display_path(MANIFEST_PATH),
                line=0,
                message=(
                    f"manifest figure rows cover {sorted(present_numbers)!r}, "
                    f"expected {sorted(expected_numbers)!r}"
                ),
            )
        )
    return findings


def audit_method_traceability(corpus: EntoTechCorpus) -> list[DocumentationFinding]:
    """Validate method rows, generated variables, manifest metadata, and rendered prose."""
    findings: list[DocumentationFinding] = []
    method_rows = an.method_validation_matrix(corpus)
    covered = sorted(number for row in method_rows for number in row.figure_numbers)
    expected = list(range(1, len(figures.FIGURE_ENTRIES) + 1))
    if covered != expected:
        findings.append(
            DocumentationFinding(
                contract="method_validation_matrix_coverage",
                path="src/entotech/analysis.py",
                line=0,
                message=f"method matrix covers {covered!r}, expected {expected!r}",
            )
        )
    for row in method_rows:
        if not row.engine_methods or not row.data_inputs or not row.test_modules:
            findings.append(
                DocumentationFinding(
                    contract="method_validation_matrix_coverage",
                    path="src/entotech/analysis.py",
                    line=0,
                    message=f"method lane {row.lane!r} has an empty method/input/test field",
                )
            )

    if VARIABLES_PATH.exists():
        variables = json.loads(VARIABLES_PATH.read_text(encoding="utf-8"))
        method_engine_methods = {method for row in method_rows for method in row.engine_methods}
        method_data_inputs = {data_input for row in method_rows for data_input in row.data_inputs}
        method_coverage_rows = an.method_lane_coverage_summary(corpus)
        visualization_scholarship_rows = an.visualization_scholarship_rows()
        visualization_standard_rows = an.visualization_scholarship_standard_summary()
        visualization_lane_strength_rows = an.statistical_visualization_lane_strength(corpus)
        visualization_channel_rows = an.visualization_disclosure_channel_summary(corpus)
        visualization_gap_rows = an.visualization_scholarship_gap_priorities()
        visualization_live_gap_rows = [
            row for row in visualization_gap_rows if row.priority_score > 0
        ]
        expected_values = {
            "method_validation_lane_count": len(method_rows),
            "method_validation_figure_count": len(figures.FIGURE_ENTRIES),
            "method_validation_test_module_count": len(
                {module for row in method_rows for module in row.test_modules}
            ),
            "method_validation_engine_method_count": len(method_engine_methods),
            "method_validation_data_input_count": len(method_data_inputs),
            "method_validation_max_lane_figure_count": max(
                row.figure_count for row in method_coverage_rows
            ),
            "statistical_visualization_scholarship_count": len(visualization_scholarship_rows),
            "statistical_visualization_channel_count": len(
                {channel for row in visualization_scholarship_rows for channel in row.channels}
            ),
            "statistical_visualization_peer_reviewed_source_count": sum(
                1 for row in visualization_scholarship_rows if row.source_type == "peer_reviewed"
            ),
            "statistical_visualization_official_source_count": sum(
                1 for row in visualization_scholarship_rows if row.source_type == "official"
            ),
            "statistical_visualization_standard_count": len(visualization_standard_rows),
            "statistical_visualization_three_source_standard_count": sum(
                1 for row in visualization_standard_rows if row.source_count >= 3
            ),
            "statistical_visualization_two_source_floor_standard_count": sum(
                1 for row in visualization_standard_rows if row.source_count == 2
            ),
            "statistical_visualization_four_source_standard_count": sum(
                1 for row in visualization_standard_rows if row.source_count >= 4
            ),
            "statistical_visualization_three_source_floor_standard_count": sum(
                1 for row in visualization_standard_rows if row.source_count == 3
            ),
            "statistical_visualization_five_source_standard_count": sum(
                1 for row in visualization_standard_rows if row.source_count >= 5
            ),
            "statistical_visualization_four_source_floor_standard_count": sum(
                1 for row in visualization_standard_rows if row.source_count == 4
            ),
            "statistical_visualization_top_standard": visualization_standard_rows[
                0
            ].standard.replace("_", " "),
            "statistical_visualization_max_standard_source_count": max(
                row.source_count for row in visualization_standard_rows
            ),
            "statistical_visualization_lane_strength_count": len(visualization_lane_strength_rows),
            "statistical_visualization_max_lane_source_count": max(
                row.source_count for row in visualization_lane_strength_rows
            ),
            "statistical_visualization_min_lane_source_count": min(
                row.source_count for row in visualization_lane_strength_rows
            ),
            "statistical_visualization_disclosure_channel_depth_count": len(
                visualization_channel_rows
            ),
            "statistical_visualization_max_channel_source_count": max(
                row.source_count for row in visualization_channel_rows
            ),
            "statistical_visualization_min_channel_source_count": min(
                row.source_count for row in visualization_channel_rows
            ),
            "statistical_visualization_deepest_disclosure_channel": visualization_channel_rows[
                0
            ].channel.replace("_", " "),
            "statistical_visualization_gap_priority_count": len(visualization_gap_rows),
            "statistical_visualization_live_gap_standard_count": len(visualization_live_gap_rows),
            "statistical_visualization_top_gap_standard": (
                visualization_live_gap_rows[0].standard.replace("_", " ")
                if visualization_live_gap_rows
                else "none"
            ),
            "statistical_visualization_top_gap_score": (
                visualization_live_gap_rows[0].priority_score if visualization_live_gap_rows else 0
            ),
        }
        for key, expected_value in expected_values.items():
            if variables.get(key) != expected_value:
                findings.append(
                    DocumentationFinding(
                        contract="generated_method_variables",
                        path=_display_path(VARIABLES_PATH),
                        line=0,
                        message=f"{key}={variables.get(key)!r}, expected {expected_value!r}",
                    )
                )
    else:
        findings.append(
            DocumentationFinding(
                contract="generated_method_variables",
                path=_display_path(VARIABLES_PATH),
                line=0,
                message="generated variables file is missing",
            )
        )

    if MANIFEST_PATH.exists():
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        findings.extend(_manifest_findings(manifest, method_rows))
    else:
        findings.append(
            DocumentationFinding(
                contract="figure_manifest_method_traceability",
                path=_display_path(MANIFEST_PATH),
                line=0,
                message="figure manifest is missing; run scripts/validate_figures.py",
            )
        )

    if RENDERED_MANUSCRIPT_PATH.exists():
        rendered = RENDERED_MANUSCRIPT_PATH.read_text(encoding="utf-8")
        required_rendered = (
            "tested method lanes",
            "Figure 18. Provenance dashboard",
            "Figure 32. Horizontal tornado bars",
            "Figure 33. Two-panel Monte Carlo precision audit",
            "Figure 34. Horizontal bars audit sector evidence quality",
            "Figure 35. Horizontal milestone timeline",
            "Figure 36. Horizontal bars rank each bio-inspired morphology principle",
            "Figure 37. Horizontal bars compare the scaling exponent",
            "List of Figures",
        )
        for term in required_rendered:
            if term not in rendered:
                findings.append(
                    DocumentationFinding(
                        contract="rendered_method_grounding",
                        path=_display_path(RENDERED_MANUSCRIPT_PATH),
                        line=0,
                        message=f"rendered manuscript missing method-grounding phrase: {term}",
                    )
                )
    else:
        findings.append(
            DocumentationFinding(
                contract="rendered_method_grounding",
                path=_display_path(RENDERED_MANUSCRIPT_PATH),
                line=0,
                message="rendered manuscript markdown is missing",
            )
        )

    return findings


def build_report(corpus: EntoTechCorpus | None = None) -> dict[str, Any]:
    """Return the full documentation contract audit payload."""
    corpus = corpus or EntoTechCorpus.load()
    method_rows = an.method_validation_matrix(corpus)
    findings = [
        *scan_missing_required_docs(),
        *scan_required_terms(),
        *scan_stale_phrases(prose_sources()),
        *scan_readme_provenance(corpus),
        *audit_method_traceability(corpus),
    ]
    return {
        "all_valid": not findings,
        "finding_count": len(findings),
        "docs_checked": [_display_path(path) for path in prose_sources() if path.exists()],
        "body_figure_count": len(figures.FIGURE_ENTRIES),
        "rendered_figure_count": len(figures.RENDERED_FIGURE_ENTRIES),
        "method_validation_lane_count": len(method_rows),
        "method_validation_figure_count": len(
            {number for row in method_rows for number in row.figure_numbers}
        ),
        "method_validation_test_module_count": len(
            {module for row in method_rows for module in row.test_modules}
        ),
        "findings": [asdict(finding) for finding in findings],
    }
