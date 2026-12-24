"""Tests for documentation/method/figure traceability audits."""

from __future__ import annotations

import re
from pathlib import Path

from entotech import analysis as an
from entotech import documentation_contracts, figures
from entotech.corpus import EntoTechCorpus


def _load_doc_audit():
    return documentation_contracts


def test_stale_phrase_scanner_reports_line_and_excerpt(tmp_path):
    audit = _load_doc_audit()
    path = tmp_path / "doc.md"
    path.write_text("good line\nold claim: 40 figures\n", encoding="utf-8")
    findings = audit.scan_stale_phrases([path])
    assert len(findings) == 1
    assert findings[0].contract == "stale_documentation_phrase"
    assert findings[0].line == 2
    assert "40 figures" in findings[0].excerpt


def test_required_term_scanner_detects_missing_contract(tmp_path):
    audit = _load_doc_audit()
    path = tmp_path / "doc.md"
    path.write_text("mentions only one contract\n", encoding="utf-8")
    findings = audit.scan_required_terms({path: ("missing method contract",)})
    assert len(findings) == 1
    assert findings[0].contract == "required_documentation_terms"
    assert "missing method contract" in findings[0].message


def test_documentation_contract_audit_passes_current_repo():
    audit = _load_doc_audit()
    corpus = EntoTechCorpus.load()
    report = audit.build_report(corpus)
    method_rows = an.method_validation_matrix(corpus)
    assert report["all_valid"], report["findings"]
    assert report["body_figure_count"] == len(figures.FIGURE_ENTRIES)
    assert report["rendered_figure_count"] == len(figures.RENDERED_FIGURE_ENTRIES)
    assert report["method_validation_lane_count"] == len(method_rows)
    assert report["method_validation_figure_count"] == len(figures.FIGURE_ENTRIES)
    assert report["method_validation_test_module_count"] == len(
        {module for row in method_rows for module in row.test_modules}
    )
    assert "AGENTS.md" in report["docs_checked"]
    assert "docs/visualization_guide.md" in report["docs_checked"]


def test_readme_provenance_scanner_flags_stale_label(tmp_path):
    audit = _load_doc_audit()
    corpus = EntoTechCorpus.load()
    source = Path(__file__).resolve().parents[1] / "README.md"
    stale, count = re.subn(
        r"(<!--BEGIN:provenance_fact_share-->).*?(<!--END:provenance_fact_share-->)",
        r"\1stale\2",
        source.read_text(encoding="utf-8"),
        count=1,
        flags=re.DOTALL,
    )
    assert count == 1
    readme = tmp_path / "README.md"
    readme.write_text(stale, encoding="utf-8")

    findings = audit.scan_readme_provenance(corpus, path=readme)

    assert len(findings) == 1
    assert findings[0].contract == "readme_provenance_label"
    assert "provenance_fact_share" in findings[0].message


def test_manuscript_index_points_to_the_figure_list_build_instructions():
    docs = Path(__file__).resolve().parents[1] / "docs"
    index = (docs / "manuscript" / "README.md").read_text(encoding="utf-8")
    figure_section = index.partition("## Front matter and figures\n")[2].partition("\n## ")[0]
    assert "(../quickstart.md#standalone-build)" in figure_section
    assert "(_generated/" not in figure_section

    quickstart = (docs / "quickstart.md").read_text(encoding="utf-8")
    build_section = quickstart.partition("## Standalone build\n")[2].partition("\n## ")[0]
    assert "scripts/generate_manuscript_variables.py" in build_section


def test_publication_readiness_distinguishes_pending_redeposit():
    root = Path(__file__).resolve().parents[1]
    readiness = (root / "docs" / "publication_readiness.md").read_text(encoding="utf-8")
    status = (root / "docs" / "manuscript" / "MANUSCRIPT_STATUS.md").read_text(encoding="utf-8")
    assert "pending re-deposit" in readiness
    assert "#19" in readiness
    assert "issue #19" in status
    assert "113-page" in readiness


def test_hierarchical_agent_guidance_contracts_are_present():
    root = Path(__file__).resolve().parents[1]
    required_terms = {
        "data/AGENTS.md": (
            "source",
            "confidence",
            "tag",
            "evidence_register.yaml",
        ),
        "src/entotech/AGENTS.md": (
            "src/entotech/",
            "EntoTechCorpus.load",
            "figures.render_all",
            "hardcode",
        ),
        "scripts/AGENTS.md": (
            "thin",
            "src/entotech",
            "release order",
            "generated",
        ),
        "tests/AGENTS.md": (
            "real-input",
            "hand-computed",
            "real YAML",
            "coverage",
        ),
        "docs/manuscript/AGENTS.md": (
            "{{variable}}",
            "claim boundaries",
            "99_references.md",
            "output/",
        ),
    }
    for relative_path, terms in required_terms.items():
        text = (root / relative_path).read_text(encoding="utf-8")
        for term in terms:
            assert term in text, f"{relative_path} missing {term}"
    assert not (root / "output" / "AGENTS.md").exists()
