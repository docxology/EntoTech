"""Publication-readiness checks: citation identity, release bundle, external handoff."""

from __future__ import annotations

import json
import shutil
import subprocess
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


def _zenodo() -> dict:
    return json.loads((PROJECT_ROOT / ".zenodo.json").read_text(encoding="utf-8"))


def _publication_tree(root):
    """Copy a full publication packet into ``root`` for drift tests."""
    (root / "release").mkdir()
    (root / "docs" / "manuscript").mkdir(parents=True)
    (root / "data").mkdir()
    for relative in ("CITATION.cff", ".zenodo.json", "LICENSE", "pyproject.toml", "data/README.md"):
        shutil.copy2(PROJECT_ROOT / relative, root / relative)
    shutil.copy2(PROJECT_ROOT / "docs/manuscript/config.yaml", root / "docs/manuscript/config.yaml")
    shutil.copy2(RELEASE_DIR / "manifest.json", root / "release/manifest.json")
    shutil.copy2(RELEASE_DIR / "SHA256SUMS", root / "release/SHA256SUMS")
    (root / "release/EntoTech-manuscript.pdf").symlink_to(RELEASE_DIR / "EntoTech-manuscript.pdf")
    return root


@pytest.fixture(scope="module")
def report():
    return audit_publication()


def test_citation_matches_manuscript_and_release_titles():
    citation = _citation()
    manifest = _manifest()

    assert citation["cff-version"] == "1.2.0"
    assert citation["type"] == "software"
    assert citation["title"] == manuscript_build.paper_metadata()["title"] == manifest["title"]


def test_citation_release_metadata_matches_config_and_pyproject():
    citation = _citation()
    zenodo = _zenodo()
    config = yaml.safe_load(
        (PROJECT_ROOT / "docs/manuscript/config.yaml").read_text(encoding="utf-8")
    )
    pyproject = tomllib.loads((PROJECT_ROOT / "pyproject.toml").read_text(encoding="utf-8"))

    assert citation["version"] == "0.1.0"
    assert citation["version"] == config["paper"]["version"] == pyproject["project"]["version"]
    assert config["paper"]["doi"] == "10.5281/zenodo.25130683"
    assert citation["doi"] == config["paper"]["doi"]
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
    assert [author["name"] for author in zenodo["creators"]] == [
        "Friedman, Daniel Ari",
        "Chambers, Tucker",
        "Dietz, Joel",
    ]
    assert zenodo["version"] == citation["version"]


def test_full_publication_audit_is_locally_ready(report):
    assert report.findings == ()
    assert report.local_ready is True
    assert report.artifact["title"] == manuscript_build.paper_metadata()["title"]
    assert report.artifact["page_count"] == 113
    assert report.artifact["visual_abstract_count"] == 4
    assert report.checks["citation_cff"] == "passed"
    assert report.checks["zenodo_json"] == "passed"
    assert report.checks["release_manifest"] == "passed"
    assert report.checks["page_count_mentions"] == "passed"
    assert report.checks["manifest_source_head"] == "passed"
    assert report.checks["checksums"] == "passed"
    assert report.checks["manuscript_placeholders"] in {"passed", "skipped"}


def test_external_actions_report_standing_archive_and_template_actions(report):
    assert report.external_actions == (
        "Archive each future release (PDF, manifest, CITATION.cff) in Zenodo "
        "and cite its version DOI",
        "Validate any template-based edition submitted separately; the PDF in "
        "this repository is the publication packet",
    )


@pytest.mark.skipif(
    not (shutil.which("pdfinfo") and shutil.which("pdftotext")),
    reason="pdfinfo and pdftotext are required for PDF assertions",
)
def test_pdf_front_matter_and_metadata_pass_when_tools_are_available(report):
    assert report.checks["pdf_tools"] == {"pdfinfo": True, "pdftotext": True}
    assert report.checks["pdf"] == "passed"


def test_audit_flags_citation_title_drift(tmp_path):
    root = _publication_tree(tmp_path)

    citation = _citation()
    citation["title"] = "A drifted title"
    (root / "CITATION.cff").write_text(yaml.safe_dump(citation, sort_keys=False), encoding="utf-8")

    drifted = audit_publication(root)

    assert drifted.local_ready is False
    assert any(finding.check == "citation_title" for finding in drifted.findings)
    assert drifted.checks["citation_cff"] == "failed"


def test_audit_flags_zenodo_duplicate_keys(tmp_path):
    root = _publication_tree(tmp_path)
    path = root / ".zenodo.json"
    text = path.read_text(encoding="utf-8").replace(
        '  "license": "mit",',
        '  "license": "mit",\n  "notes": "shadowed duplicate",',
    )
    path.write_text(text, encoding="utf-8")

    drifted = audit_publication(root)

    assert drifted.local_ready is False
    assert any(finding.check == "zenodo_json" for finding in drifted.findings)
    assert drifted.checks["zenodo_json"] == "failed"


def test_audit_flags_zenodo_creator_drift(tmp_path):
    root = _publication_tree(tmp_path)
    zenodo = _zenodo()
    zenodo["creators"] = zenodo["creators"][:1]
    (root / ".zenodo.json").write_text(json.dumps(zenodo, indent=2), encoding="utf-8")

    drifted = audit_publication(root)

    assert drifted.local_ready is False
    assert any(finding.check == "zenodo_creators" for finding in drifted.findings)


def test_audit_flags_dropped_citation_coauthor(tmp_path):
    root = _publication_tree(tmp_path)
    citation = _citation()
    citation["authors"] = [citation["authors"][0]]
    (root / "CITATION.cff").write_text(yaml.safe_dump(citation, sort_keys=False), encoding="utf-8")

    drifted = audit_publication(root)

    assert drifted.local_ready is False
    assert any(finding.check == "citation_authors" for finding in drifted.findings)
    assert not any(finding.check == "citation_author_orcid" for finding in drifted.findings)


def test_audit_flags_stale_page_count_in_citation_and_zenodo(tmp_path):
    root = _publication_tree(tmp_path)
    citation = _citation()
    citation["abstract"] = citation["abstract"].replace("113-page", "112-page")
    (root / "CITATION.cff").write_text(yaml.safe_dump(citation, sort_keys=False), encoding="utf-8")
    zenodo = _zenodo()
    zenodo["notes"] = zenodo["notes"].replace("113 pages", "112 pages")
    (root / ".zenodo.json").write_text(json.dumps(zenodo, indent=2), encoding="utf-8")

    drifted = audit_publication(root)

    assert drifted.local_ready is False
    page_findings = [
        finding for finding in drifted.findings if finding.check == "page_count_mention"
    ]
    assert {finding.path for finding in page_findings} == {"CITATION.cff", ".zenodo.json"}
    assert drifted.checks["page_count_mentions"] == "failed"


def test_audit_flags_stale_page_count_in_data_readme(tmp_path):
    root = _publication_tree(tmp_path)
    (root / "data" / "README.md").write_text("A 112-page release PDF.\n", encoding="utf-8")

    drifted = audit_publication(root)

    assert drifted.local_ready is False
    assert any(
        finding.check == "page_count_mention" and finding.path == "data/README.md"
        for finding in drifted.findings
    )


def test_audit_flags_unreachable_source_head(tmp_path):
    root = _publication_tree(tmp_path)
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    manifest = _manifest()
    manifest["source_head"] = "0" * 40
    (root / "release/manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    drifted = audit_publication(root)

    assert drifted.local_ready is False
    assert any(finding.check == "manifest_source_head" for finding in drifted.findings)
    assert drifted.checks["manifest_source_head"] == "failed"
