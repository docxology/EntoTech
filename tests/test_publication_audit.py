"""Publication-readiness checks: citation identity, release bundle, external handoff."""

from __future__ import annotations

import json
import shutil
import tomllib

import pytest
import yaml

from entotech import manuscript_build
from entotech.project_paths import PROJECT_ROOT, RELEASE_DIR
from entotech.publication_audit import audit_publication


def _citation() -> dict:
    return yaml.safe_load((PROJECT_ROOT / "CITATION.cff").read_text(encoding="utf-8"))


def _manifest() -> dict:
    return json.loads((RELEASE_DIR / "manifest.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def report():
    return audit_publication()


def test_citation_matches_manuscript_and_release_titles():
    citation = _citation()
    manifest = _manifest()

    assert citation["cff-version"] == "1.2.0"
    assert citation["type"] == "report"
    assert citation["title"] == manuscript_build.paper_metadata()["title"] == manifest["title"]


def test_citation_release_metadata_matches_config_and_pyproject():
    citation = _citation()
    config = yaml.safe_load(
        (PROJECT_ROOT / "docs/manuscript/config.yaml").read_text(encoding="utf-8")
    )
    pyproject = tomllib.loads((PROJECT_ROOT / "pyproject.toml").read_text(encoding="utf-8"))

    assert citation["version"] == "0.1.0"
    assert citation["version"] == config["paper"]["version"] == pyproject["project"]["version"]
    assert citation["license"] == "MIT"
    assert (PROJECT_ROOT / "LICENSE").is_file()
    assert citation["repository-code"] == "https://github.com/docxology/EntoTech"

    authors = citation["authors"]
    assert any(
        author.get("family-names") == "Friedman"
        and author.get("given-names") == "Daniel Ari"
        and author.get("orcid") == "https://orcid.org/0000-0001-6232-9096"
        for author in authors
    )


def test_full_publication_audit_is_locally_ready(report):
    assert report.findings == ()
    assert report.local_ready is True
    assert report.artifact["title"] == manuscript_build.paper_metadata()["title"]
    assert report.artifact["page_count"] == 112
    assert report.artifact["visual_abstract_count"] == 4
    assert report.checks["citation_cff"] == "passed"
    assert report.checks["release_manifest"] == "passed"
    assert report.checks["checksums"] == "passed"
    assert report.checks["manuscript_placeholders"] in {"passed", "skipped"}


def test_external_actions_name_cross_forge_signoff_and_doi_assignment(report):
    actions = report.external_actions
    assert (
        "Cross-Forge/Advisor sign-off and owner publication approval (tasks ento-6 and ento-12)"
    ) in actions
    assert (
        'Assign a DOI and replace "forthcoming" in docs/manuscript/config.yaml; '
        "rebuild and repackage"
    ) in actions
    assert (
        "Deposit the release PDF, manifest, and CITATION.cff in the chosen publication archive"
    ) in actions
    assert (
        "Validate the Template edition if it is submitted; "
        "the native edition is the publication packet"
    ) in actions


@pytest.mark.skipif(
    not (shutil.which("pdfinfo") and shutil.which("pdftotext")),
    reason="pdfinfo and pdftotext are required for PDF assertions",
)
def test_pdf_front_matter_and_metadata_pass_when_tools_are_available(report):
    assert report.checks["pdf_tools"] == {"pdfinfo": True, "pdftotext": True}
    assert report.checks["pdf"] == "passed"


def test_audit_flags_citation_title_drift(tmp_path):
    root = tmp_path
    (root / "release").mkdir()
    (root / "docs" / "manuscript").mkdir(parents=True)
    for relative in ("CITATION.cff", "LICENSE", "pyproject.toml"):
        shutil.copy2(PROJECT_ROOT / relative, root / relative)
    shutil.copy2(PROJECT_ROOT / "docs/manuscript/config.yaml", root / "docs/manuscript/config.yaml")
    shutil.copy2(RELEASE_DIR / "manifest.json", root / "release/manifest.json")
    shutil.copy2(RELEASE_DIR / "SHA256SUMS", root / "release/SHA256SUMS")
    (root / "release/EntoTech-manuscript.pdf").symlink_to(RELEASE_DIR / "EntoTech-manuscript.pdf")

    citation = _citation()
    citation["title"] = "A drifted title"
    (root / "CITATION.cff").write_text(yaml.safe_dump(citation, sort_keys=False), encoding="utf-8")

    drifted = audit_publication(root)

    assert drifted.local_ready is False
    assert any(finding.check == "citation_title" for finding in drifted.findings)
    assert drifted.checks["citation_cff"] == "failed"
