"""Tests for rendered-output hygiene auditing."""

from __future__ import annotations

import pytest

from entotech import manuscript_build, render_audit


def _load_audit():
    return render_audit


def _load_build():
    return manuscript_build


def test_unresolved_token_scanner_detects_raw_placeholder(tmp_path):
    audit = _load_audit()
    p = tmp_path / "rendered.md"
    p.write_text("headline {{sector_count}} still raw\n", encoding="utf-8")
    findings = audit.scan_unresolved_tokens([p])
    assert len(findings) == 1
    assert findings[0].kind == "unresolved_token"
    assert "{{sector_count}}" in findings[0].excerpt


def test_unresolved_token_scanner_ignores_pandoc_latex_macro_args(tmp_path):
    audit = _load_audit()
    p = tmp_path / "rendered.tex"
    p.write_text(r"\gdef\global@pandoccrossref@subfigures@footnotes{{##1}}%", encoding="utf-8")
    assert audit.scan_unresolved_tokens([p]) == []


def test_bare_pipe_scanner_detects_pandoc_hostile_prose_and_ignores_tables(tmp_path):
    audit = _load_audit()
    p = tmp_path / "source.md"
    p.write_text(
        "| col | col |\n| --- | --- |\n| ok | row |\n\nFormula: 1 + NPV/|outlay|.\n",
        encoding="utf-8",
    )
    findings = audit.scan_bare_pipe_patterns([p])
    assert len(findings) == 1
    assert findings[0].kind == "bare_pipe_pattern"
    assert "|outlay|" in findings[0].excerpt


def test_current_rendered_outputs_have_no_raw_tokens():
    audit = _load_audit()
    files = audit.rendered_text_files()
    if not files:
        # Rendered outputs are a regenerated, disposable artifact; on a fresh clone
        # (or any run before the release sequence) they are absent. Skip instead of
        # erroring so a clean-checkout coin run cannot fail on a build step.
        pytest.skip("rendered outputs not present (run the release sequence first)")
    assert audit.scan_unresolved_tokens(files) == []


def test_rendered_html_requires_nonempty_image_alternatives(tmp_path):
    audit = _load_audit()
    path = tmp_path / "manuscript.html"
    path.write_text(
        '<img alt="Graphical summary" src="cover.png">\n'
        '<img src="chart.png">\n'
        '<IMG ALT=" " src="plot.png" />\n',
        encoding="utf-8",
    )
    assert [(finding.kind, finding.line) for finding in audit.scan_image_alt([path])] == [
        ("missing_image_alt", 2),
        ("missing_image_alt", 3),
    ]


def test_source_built_markdown_starts_with_cover_graphical_abstract():
    rendered = _load_build().assemble()
    assert "# Entomology Technology (EntoTech):" in rendered
    assert "**Authors:** Daniel Ari Friedman*" in rendered
    assert "**DOI:** [10.5281/zenodo.25130683](https://doi.org/10.5281/zenodo.25130683)" in rendered
    assert "# Contents" in rendered
    assert "figures/00_graphical_abstract.png" in rendered
    assert "_generated/list_of_figures.md" not in rendered
    assert "# List of Figures" in rendered
    assert rendered.index("figures/00_graphical_abstract.png") < rendered.index(
        "# Executive Summary"
    )


def test_manuscript_structure_scanner_catches_missing_cover(tmp_path):
    audit = _load_audit()
    md = tmp_path / "manuscript.md"
    md.write_text("# Executive Summary\n\nNo cover here.\n", encoding="utf-8")
    findings = audit.scan_manuscript_structure(md, tmp_path / "missing.html")
    assert {finding.kind for finding in findings} >= {
        "missing_project_title",
        "missing_cover_graphical_abstract",
        "missing_list_of_figures",
    }


def test_manuscript_structure_scanner_catches_missing_cover_metadata(tmp_path):
    audit = _load_audit()
    build = _load_build()
    md = tmp_path / "manuscript.md"
    md.write_text(build.assemble().replace("**DOI:**", ""), encoding="utf-8")
    findings = audit.scan_manuscript_structure(md, tmp_path / "missing.html")
    assert any(finding.kind == "missing_cover_metadata" for finding in findings)


def test_manuscript_structure_scanner_checks_html_title(tmp_path):
    audit = _load_audit()
    build = _load_build()
    md = tmp_path / "manuscript.md"
    html = tmp_path / "manuscript.html"
    md.write_text(build.assemble(), encoding="utf-8")
    html.write_text("<html><head><title>manuscript</title></head></html>", encoding="utf-8")
    findings = audit.scan_manuscript_structure(md, html)
    assert any(finding.kind == "bad_html_title" for finding in findings)
