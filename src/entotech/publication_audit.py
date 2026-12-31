"""Audit publication readiness, separating local defects from external actions.

The audit is deliberately split in two:

* :class:`PublicationAuditReport.findings` are in-repository inconsistencies a
  maintainer can fix here and now (metadata drift, a stale release checksum, a
  PDF that does not carry the manuscript title).
* :class:`PublicationAuditReport.external_actions` are steps that cannot be
  completed inside this checkout (DOI assignment while unassigned, archiving
  future releases, template-edition validation). They are reported for the
  handoff but never counted as local failures.

``local_ready`` is true exactly when ``findings`` is empty. Optional PDF tools
(``pdfinfo`` / ``pdftotext``) are recorded under ``checks`` and skipped, never
turned into findings, when absent.
"""

from __future__ import annotations

import hashlib
import re
import shutil
import subprocess
import tomllib
from collections import Counter
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

from entotech.config import (
    REPORT_DIGESTS,
    REPORT_DIRECTORY,
    REPORT_VERSION,
    load_json,
    load_manuscript_config,
    load_yaml,
    report_config_path,
    report_file,
)
from entotech.figures import expected_figure_filenames
from entotech.project_paths import PROJECT_ROOT
from entotech.visual_abstracts import (
    VISUAL_ABSTRACT_ENTRIES,
    expected_visual_abstract_filenames,
)

CFF_FILENAME = "CITATION.cff"
ZENODO_FILENAME = ".zenodo.json"
MANUSCRIPT_CONFIG = Path("docs/manuscript/config.yaml")
PYPROJECT = Path("pyproject.toml")
RELEASE_DIR = Path("release")
MANIFEST_FILENAME = "manifest.json"
CHECKSUMS_FILENAME = "SHA256SUMS"
DEFAULT_ARTIFACT = "release/EntoTech-manuscript.pdf"
OUTPUT_MANUSCRIPT = Path("output/manuscript.md")
PAGE_COUNT_MENTION_PATHS = (
    Path(CFF_FILENAME),
    Path(ZENODO_FILENAME),
    Path("data") / "README.md",
)

CFF_VERSION = "1.2.0"
CFF_TYPE = "software"
RELEASE_VERSION = REPORT_VERSION
EXPECTED_PAGE_COUNT = 113
EXPECTED_VISUAL_ABSTRACT_COUNT = 4
LICENSE_ID = "MIT"
AUTHOR_NAME = "Daniel Ari Friedman"
AUTHOR_FAMILY = "Friedman"
AUTHOR_GIVEN = "Daniel Ari"
AUTHOR_ORCID = "https://orcid.org/0000-0001-6232-9096"
REPOSITORY_CODE = "https://github.com/docxology/EntoTech"

FORTHCOMING_DOI = "forthcoming"
DOI_ACTION = (
    f'Assign a DOI and replace "{FORTHCOMING_DOI}" in docs/manuscript/config.yaml; '
    "rebuild and repackage"
)
ARCHIVE_ACTION = (
    "Archive each future release (PDF, manifest, CITATION.cff) in Zenodo and cite its version DOI"
)
TEMPLATE_ACTION = (
    "Validate any template-based edition submitted separately; the PDF in this "
    "repository is the publication packet"
)

_PLACEHOLDER_RE = re.compile(r"\{\{[^{}]*\}\}")
_SHA256_RE = re.compile(r"[0-9a-fA-F]{64}")
_COMMIT_SHA_RE = re.compile(r"[0-9a-f]{40}")
_PAGE_COUNT_MENTION_RE = re.compile(r"\b(\d+)[-\s]pages?\b", re.IGNORECASE)


@dataclass(frozen=True)
class PublicationFinding:
    """One local publication-readiness defect."""

    check: str
    path: str
    message: str


@dataclass(frozen=True)
class PublicationAuditReport:
    """Outcome of :func:`audit_publication`."""

    local_ready: bool
    findings: tuple[PublicationFinding, ...]
    external_actions: tuple[str, ...]
    artifact: dict[str, Any]
    checks: dict[str, Any]


def audit_publication(root: Path = PROJECT_ROOT) -> PublicationAuditReport:
    """Audit the publication packet rooted at ``root``.

    Every check runs independently; a broken or absent file produces a finding
    instead of aborting the audit, so one run reports the complete local state.
    """
    root = Path(root)
    findings: list[PublicationFinding] = []

    config, config_findings = _audit_manuscript_config(root)
    findings.extend(config_findings)

    pyproject_version, pyproject_findings = _audit_pyproject(root)
    findings.extend(pyproject_findings)

    manifest, manifest_findings = _load_manifest(root)

    citation_findings, _, citation = _audit_citation(root, config, pyproject_version, manifest)
    findings.extend(citation_findings)

    zenodo_findings = _audit_zenodo(root, citation, config, manifest)
    findings.extend(zenodo_findings)

    report_config, report_findings = _audit_report(root, citation, manifest)
    findings.extend(report_findings)

    artifact_rel, pdf_path = _resolve_pdf_path(root, manifest)
    pdf_digest = _sha256(pdf_path) if pdf_path.is_file() else None

    manifest_findings.extend(_audit_manifest_contents(root, manifest, pdf_path, pdf_digest))
    findings.extend(manifest_findings)

    page_count_findings = _audit_page_count_mentions(root, manifest)
    findings.extend(page_count_findings)

    source_head_findings, source_head_status = _audit_source_head(root, manifest)
    findings.extend(source_head_findings)

    checksum_findings = _audit_checksums(root, pdf_path, pdf_digest)
    findings.extend(checksum_findings)

    pdf_findings, pdf_status = _audit_pdf(root, pdf_path, manifest, config)
    findings.extend(pdf_findings)

    placeholder_findings, placeholder_status = _audit_manuscript_placeholders(root)
    findings.extend(placeholder_findings)

    checks: dict[str, Any] = {
        "citation_cff": _status(citation_findings),
        "report_identity": _status(report_findings),
        "zenodo_json": _status(zenodo_findings),
        "manuscript_config": _status(config_findings),
        "pyproject": _status(pyproject_findings),
        "release_manifest": _status(manifest_findings),
        "page_count_mentions": _status(page_count_findings),
        "manifest_source_head": source_head_status,
        "checksums": _status(checksum_findings),
        "pdf": pdf_status,
        "manuscript_placeholders": placeholder_status,
        "pdf_tools": {
            "pdfinfo": shutil.which("pdfinfo") is not None,
            "pdftotext": shutil.which("pdftotext") is not None,
        },
    }

    artifact = {
        "path": artifact_rel,
        "title": _mapping_value(manifest, "title"),
        "version": _paper_value(report_config, "version"),
        "doi": _paper_value(report_config, "doi"),
        "page_count": _mapping_value(manifest, "page_count"),
        "pdf_size_bytes": _mapping_value(manifest, "pdf_size_bytes"),
        "pdf_sha256": _mapping_value(manifest, "pdf_sha256"),
        "body_figure_count": _mapping_value(manifest, "body_figure_count"),
        "visual_abstract_count": _mapping_value(manifest, "visual_abstract_count"),
    }

    return PublicationAuditReport(
        local_ready=not findings,
        findings=tuple(findings),
        external_actions=_external_actions(report_config),
        artifact=artifact,
        checks=checks,
    )


# --------------------------------------------------------------------------- #
# Metadata sources
# --------------------------------------------------------------------------- #


def _audit_manuscript_config(root: Path) -> tuple[dict[str, Any] | None, list[PublicationFinding]]:
    path = root / MANUSCRIPT_CONFIG
    display = _display_path(path, root)
    try:
        config = load_manuscript_config(path)
    except (OSError, ValueError) as exc:
        return None, [PublicationFinding("manuscript_config", display, str(exc))]

    findings: list[PublicationFinding] = []
    paper = config.get("paper")
    if not isinstance(paper, dict):
        findings.append(PublicationFinding("manuscript_config", display, "missing 'paper' mapping"))
    else:
        for key in ("title", "version"):
            value = paper.get(key)
            if not isinstance(value, str) or not value.strip():
                findings.append(
                    PublicationFinding(
                        "manuscript_config", display, f"missing non-empty paper.{key}"
                    )
                )
    return config, findings


def _audit_pyproject(root: Path) -> tuple[str | None, list[PublicationFinding]]:
    path = root / PYPROJECT
    display = _display_path(path, root)
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return None, [PublicationFinding("pyproject", display, f"cannot read pyproject: {exc}")]

    project = data.get("project")
    version = project.get("version") if isinstance(project, dict) else None
    if not isinstance(version, str) or not version.strip():
        return None, [PublicationFinding("pyproject", display, "missing non-empty project.version")]
    return version, []


def _load_manifest(root: Path) -> tuple[dict[str, Any] | None, list[PublicationFinding]]:
    path = root / RELEASE_DIR / MANIFEST_FILENAME
    display = _display_path(path, root)
    try:
        data = load_json(path)
    except (OSError, ValueError) as exc:
        return None, [
            PublicationFinding("manifest_json", display, f"cannot read release manifest: {exc}")
        ]
    return data, []


def is_development_version(value: str) -> bool:
    """Require the canonical date spelling, including zero padding."""
    try:
        parsed = date.fromisoformat(value.replace(".", "-"))
    except ValueError:
        return False
    return value == parsed.isoformat().replace("-", ".")


def matches_locked_version(version: str, locked: list[str]) -> bool:
    """Match exactly one uv project entry, which drops leading zeros per PEP 440."""
    if not is_development_version(version):
        return False
    normalized = ".".join(str(int(part)) for part in version.split("."))
    return locked == [normalized]


def _audit_report(
    root: Path, citation: dict[str, Any] | None, manifest: dict[str, Any] | None
) -> tuple[dict[str, Any] | None, list[PublicationFinding]]:
    """Verify the immutable report independently of the development version."""
    findings: list[PublicationFinding] = []
    for name in REPORT_DIGESTS:
        try:
            report_file(root, name)
        except (OSError, ValueError) as exc:
            findings.append(
                PublicationFinding("report_snapshot", str(REPORT_DIRECTORY / name), str(exc))
            )
    if findings:
        return None, findings

    config = load_manuscript_config(report_file(root, "config.yaml"))
    try:
        report_config_path(root)
    except (OSError, ValueError) as exc:
        findings.append(PublicationFinding("report_config", str(MANUSCRIPT_CONFIG), str(exc)))

    archived = load_yaml(report_file(root, CFF_FILENAME))
    expected = {
        k: archived[k] for k in ("title", "authors", "version", "date-released", "doi", "url")
    }
    expected["type"] = "report"
    if (
        _mapping_value(citation, "preferred-citation") != expected
        or _mapping_value(citation, "authors") != archived["authors"]
    ):
        findings.append(
            PublicationFinding(
                "report_citation",
                CFF_FILENAME,
                "preferred citation or authors differ from reviewed report",
            )
        )
    if (
        _mapping_value(manifest, "manuscript_version") != RELEASE_VERSION
        or _mapping_value(manifest, "doi") != archived["doi"]
        or _mapping_value(manifest, "citation_file") != CFF_FILENAME
    ):
        findings.append(
            PublicationFinding(
                "report_manifest",
                "release/manifest.json",
                "report version, DOI or citation file differs",
            )
        )
    return config, findings


def _audit_citation(
    root: Path,
    config: dict[str, Any] | None,
    pyproject_version: str | None,
    manifest: dict[str, Any] | None,
) -> tuple[list[PublicationFinding], str | None, dict[str, Any] | None]:
    path = root / CFF_FILENAME
    display = _display_path(path, root)
    try:
        citation = load_yaml(path)
    except (OSError, ValueError) as exc:
        return [PublicationFinding("citation_yaml", display, str(exc))], None, None

    findings: list[PublicationFinding] = []

    cff_version = str(citation.get("cff-version", ""))
    if cff_version != CFF_VERSION:
        findings.append(
            PublicationFinding(
                "citation_cff_version",
                display,
                f"cff-version must be {CFF_VERSION!r}, found {cff_version!r}",
            )
        )

    citation_type = citation.get("type")
    if citation_type != CFF_TYPE:
        findings.append(
            PublicationFinding(
                "citation_type",
                display,
                f"type must be {CFF_TYPE!r}, found {citation_type!r}",
            )
        )

    expected_title = _manuscript_title(root, config)
    if expected_title is not None and citation.get("title") != expected_title:
        findings.append(
            PublicationFinding(
                "citation_title",
                display,
                f"title does not match docs/manuscript/config.yaml: "
                f"found {citation.get('title')!r}, expected {expected_title!r}",
            )
        )

    manifest_title = _mapping_value(manifest, "title")
    if manifest_title is not None and citation.get("title") != manifest_title:
        findings.append(
            PublicationFinding(
                "citation_manifest_title",
                display,
                f"title does not match release/manifest.json: "
                f"found {citation.get('title')!r}, expected {manifest_title!r}",
            )
        )

    version = str(citation.get("version", ""))
    if {"doi", "date-released", "identifiers"} & citation.keys():
        findings.append(
            PublicationFinding(
                "citation_unreleased",
                display,
                "unreleased software must not claim a release or DOI",
            )
        )
    if not is_development_version(version):
        findings.append(
            PublicationFinding(
                "citation_version",
                display,
                f"expected a calendar date YYYY.MM.DD, found {version!r}",
            )
        )

    config_version = _paper_value(config, "version")
    if config_version is not None and version != config_version:
        findings.append(
            PublicationFinding(
                "citation_config_version",
                display,
                f"version {version!r} does not match docs/manuscript/config.yaml "
                f"paper.version {config_version!r}",
            )
        )

    if pyproject_version is not None and version != pyproject_version:
        findings.append(
            PublicationFinding(
                "citation_pyproject_version",
                display,
                f"version {version!r} does not match pyproject.toml "
                f"project.version {pyproject_version!r}",
            )
        )

    license_id = citation.get("license")
    if license_id != LICENSE_ID:
        findings.append(
            PublicationFinding(
                "citation_license",
                display,
                f"license must be {LICENSE_ID!r}, found {license_id!r}",
            )
        )

    license_path = root / "LICENSE"
    if not license_path.is_file():
        findings.append(
            PublicationFinding(
                "license_file",
                _display_path(license_path, root),
                "LICENSE file is missing",
            )
        )

    authors = citation.get("authors")
    if not isinstance(authors, list) or not any(_is_publication_author(a) for a in authors):
        findings.append(
            PublicationFinding(
                "citation_author_orcid",
                display,
                f"authors must include {AUTHOR_NAME!r} with ORCID {AUTHOR_ORCID!r}",
            )
        )

    config_authors = _config_author_identities(config)
    citation_authors = _citation_author_identities(citation)
    if config_authors is not None:
        if citation_authors is None:
            findings.append(
                PublicationFinding(
                    "citation_authors",
                    display,
                    "authors must be a list of family-names/given-names mappings",
                )
            )
        elif Counter(citation_authors) != Counter(config_authors):
            findings.append(
                PublicationFinding(
                    "citation_authors",
                    display,
                    "authors do not match docs/manuscript/config.yaml: "
                    f"CITATION.cff has {_describe_author_identities(citation_authors)}, "
                    f"config has {_describe_author_identities(config_authors)}",
                )
            )

    repository_code = citation.get("repository-code")
    if repository_code != REPOSITORY_CODE:
        findings.append(
            PublicationFinding(
                "citation_repository_code",
                display,
                f"repository-code must be {REPOSITORY_CODE!r}, found {repository_code!r}",
            )
        )

    return findings, version or None, citation


def _is_publication_author(author: object) -> bool:
    if not isinstance(author, dict):
        return False
    return (
        author.get("family-names") == AUTHOR_FAMILY
        and author.get("given-names") == AUTHOR_GIVEN
        and author.get("orcid") == AUTHOR_ORCID
    )


def _audit_zenodo(
    root: Path,
    citation: dict[str, Any] | None,
    config: dict[str, Any] | None,
    manifest: dict[str, Any] | None,
) -> list[PublicationFinding]:
    """Validate the Zenodo deposit metadata against the citation record."""
    path = root / ZENODO_FILENAME
    display = _display_path(path, root)
    try:
        zenodo = load_json(path)
    except (OSError, ValueError) as exc:
        return [PublicationFinding("zenodo_json", display, f"cannot read Zenodo metadata: {exc}")]

    findings: list[PublicationFinding] = []

    expected_title = (
        (citation.get("title") if isinstance(citation, dict) else None)
        or _manuscript_title(root, config)
        or _mapping_value(manifest, "title")
    )
    if expected_title is not None and zenodo.get("title") != expected_title:
        findings.append(
            PublicationFinding(
                "zenodo_title",
                display,
                f"title does not match CITATION.cff: found {zenodo.get('title')!r}, "
                f"expected {expected_title!r}",
            )
        )

    citation_version = citation.get("version") if isinstance(citation, dict) else None
    expected_version = (
        citation_version if isinstance(citation_version, str) else _paper_value(config, "version")
    )
    zenodo_version = zenodo.get("version")
    if expected_version is not None and str(zenodo_version) != expected_version:
        findings.append(
            PublicationFinding(
                "zenodo_version",
                display,
                f"version does not match CITATION.cff: found {zenodo_version!r}, "
                f"expected {expected_version!r}",
            )
        )

    if (
        zenodo.get("upload_type") != "software"
        or {"publication_date", "publication_type", "doi", "prereserve_doi"} & zenodo.keys()
    ):
        findings.append(
            PublicationFinding(
                "zenodo_unreleased",
                display,
                "expected unreleased software without a publication or DOI",
            )
        )
    released = citation.get("date-released") if isinstance(citation, dict) else None
    publication_date = zenodo.get("publication_date")
    if isinstance(released, str) and str(publication_date) != released:
        findings.append(
            PublicationFinding(
                "zenodo_publication_date",
                display,
                f"publication_date does not match CITATION.cff date-released: "
                f"found {publication_date!r}, expected {released!r}",
            )
        )

    expected_license = citation.get("license") if isinstance(citation, dict) else LICENSE_ID
    zenodo_license = zenodo.get("license")
    if not (
        isinstance(zenodo_license, str)
        and isinstance(expected_license, str)
        and zenodo_license.strip().lower() == expected_license.strip().lower()
    ):
        findings.append(
            PublicationFinding(
                "zenodo_license",
                display,
                f"license does not match CITATION.cff: found {zenodo_license!r}, "
                f"expected {expected_license!r}",
            )
        )

    citation_authors = _citation_author_identities(citation)
    creator_identities = _zenodo_creator_identities(zenodo.get("creators"))
    if citation_authors is not None:
        if creator_identities is None:
            findings.append(
                PublicationFinding(
                    "zenodo_creators",
                    display,
                    "creators must be a list of name mappings",
                )
            )
        elif Counter(creator_identities) != Counter(citation_authors):
            findings.append(
                PublicationFinding(
                    "zenodo_creators",
                    display,
                    "creators do not match CITATION.cff authors: "
                    f"Zenodo has {_describe_author_identities(creator_identities)}, "
                    f"CITATION.cff has {_describe_author_identities(citation_authors)}",
                )
            )

    repository_code = citation.get("repository-code") if isinstance(citation, dict) else None
    identifiers = _related_identifiers(zenodo.get("related_identifiers"))
    if isinstance(repository_code, str) and repository_code not in identifiers:
        findings.append(
            PublicationFinding(
                "zenodo_related_identifier",
                display,
                f"related_identifiers must include the repository URL {repository_code!r}",
            )
        )

    zenodo_doi = zenodo.get("doi")
    expected_doi = (
        citation.get("doi") if isinstance(citation, dict) else _paper_value(config, "doi")
    )
    if zenodo_doi is not None and isinstance(expected_doi, str) and zenodo_doi != expected_doi:
        findings.append(
            PublicationFinding(
                "zenodo_doi",
                display,
                f"doi does not match CITATION.cff: found {zenodo_doi!r}, expected {expected_doi!r}",
            )
        )

    return findings


def _related_identifiers(raw: object) -> set[str]:
    if not isinstance(raw, list):
        return set()
    identifiers: set[str] = set()
    for item in raw:
        if isinstance(item, dict):
            identifier = item.get("identifier")
            if isinstance(identifier, str) and identifier.strip():
                identifiers.add(identifier.strip())
    return identifiers


def _name_tokens(value: str) -> frozenset[str]:
    return frozenset(token for token in re.split(r"[\s,]+", value.lower()) if token)


def _normalize_orcid(value: object) -> str | None:
    if not isinstance(value, str) or not value.strip():
        return None
    normalized = value.strip()
    for prefix in ("https://orcid.org/", "http://orcid.org/"):
        if normalized.startswith(prefix):
            normalized = normalized[len(prefix) :]
    return normalized


def _citation_author_identities(
    citation: dict[str, Any] | None,
) -> list[tuple[frozenset[str], str | None]] | None:
    if not isinstance(citation, dict):
        return None
    authors = citation.get("authors")
    if not isinstance(authors, list):
        return None
    identities: list[tuple[frozenset[str], str | None]] = []
    for author in authors:
        if not isinstance(author, dict):
            return None
        family = author.get("family-names")
        given = author.get("given-names")
        if not isinstance(family, str) or not isinstance(given, str):
            return None
        identities.append(
            (_name_tokens(f"{given} {family}"), _normalize_orcid(author.get("orcid")))
        )
    return identities


def _config_author_identities(
    config: dict[str, Any] | None,
) -> list[tuple[frozenset[str], str | None]] | None:
    if not isinstance(config, dict):
        return None
    authors = config.get("authors")
    if not isinstance(authors, list):
        return None
    identities: list[tuple[frozenset[str], str | None]] = []
    for author in authors:
        if not isinstance(author, dict):
            return None
        name = author.get("name")
        if not isinstance(name, str) or not name.strip():
            return None
        identities.append((_name_tokens(name), _normalize_orcid(author.get("orcid"))))
    return identities


def _zenodo_creator_identities(
    creators: object,
) -> list[tuple[frozenset[str], str | None]] | None:
    if not isinstance(creators, list):
        return None
    identities: list[tuple[frozenset[str], str | None]] = []
    for creator in creators:
        if not isinstance(creator, dict):
            return None
        name = creator.get("name")
        if not isinstance(name, str) or not name.strip():
            return None
        identities.append((_name_tokens(name), _normalize_orcid(creator.get("orcid"))))
    return identities


def _describe_author_identities(
    identities: list[tuple[frozenset[str], str | None]],
) -> str:
    described = []
    for tokens, orcid in identities:
        name = " ".join(sorted(tokens))
        described.append(f"{name} <{orcid}>" if orcid else name)
    return ", ".join(described)


# --------------------------------------------------------------------------- #
# Release manifest and checksums
# --------------------------------------------------------------------------- #


def _audit_page_count_mentions(
    root: Path, manifest: dict[str, Any] | None
) -> list[PublicationFinding]:
    """Flag page-count claims in metadata and data docs that contradict the release."""
    expected = _mapping_value(manifest, "page_count")
    if not isinstance(expected, int):
        expected = EXPECTED_PAGE_COUNT

    findings: list[PublicationFinding] = []
    for relative in PAGE_COUNT_MENTION_PATHS:
        path = root / relative
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        mentioned = sorted({int(match) for match in _PAGE_COUNT_MENTION_RE.findall(text)})
        for number in mentioned:
            if number != expected:
                findings.append(
                    PublicationFinding(
                        "page_count_mention",
                        _display_path(path, root),
                        f"page count {number} does not match release manifest "
                        f"page_count {expected}",
                    )
                )
    return findings


def _resolve_pdf_path(root: Path, manifest: dict[str, Any] | None) -> tuple[str, Path]:
    artifact = _mapping_value(manifest, "artifact")
    artifact_rel = artifact if isinstance(artifact, str) and artifact.strip() else DEFAULT_ARTIFACT
    return artifact_rel, root / artifact_rel


def _audit_manifest_contents(
    root: Path,
    manifest: dict[str, Any] | None,
    pdf_path: Path,
    pdf_digest: str | None,
) -> list[PublicationFinding]:
    if manifest is None:
        return []

    manifest_display = _display_path(root / RELEASE_DIR / MANIFEST_FILENAME, root)
    pdf_display = _display_path(pdf_path, root)
    findings: list[PublicationFinding] = []

    if not isinstance(manifest.get("artifact"), str) or not manifest["artifact"].strip():
        findings.append(
            PublicationFinding(
                "manifest_artifact",
                manifest_display,
                f"artifact must be a non-empty path, found {manifest.get('artifact')!r}",
            )
        )

    page_count = manifest.get("page_count")
    if page_count != EXPECTED_PAGE_COUNT:
        findings.append(
            PublicationFinding(
                "manifest_page_count",
                manifest_display,
                f"page_count must be {EXPECTED_PAGE_COUNT}, found {page_count!r}",
            )
        )

    expected_body = len(expected_figure_filenames()) - 1
    body_count = manifest.get("body_figure_count")
    if body_count != expected_body:
        findings.append(
            PublicationFinding(
                "manifest_body_figure_count",
                manifest_display,
                f"body_figure_count must equal "
                f"len(expected_figure_filenames()) - 1 = {expected_body}, found {body_count!r}",
            )
        )

    abstract_filenames = expected_visual_abstract_filenames()
    expected_abstracts = len(abstract_filenames)
    if expected_abstracts != EXPECTED_VISUAL_ABSTRACT_COUNT:
        findings.append(
            PublicationFinding(
                "visual_abstract_registry",
                "src/entotech/visual_abstracts.py",
                f"registry must own {EXPECTED_VISUAL_ABSTRACT_COUNT} visual abstracts, "
                f"found {expected_abstracts}",
            )
        )
    abstract_count = manifest.get("visual_abstract_count")
    if abstract_count != expected_abstracts:
        findings.append(
            PublicationFinding(
                "manifest_visual_abstract_count",
                manifest_display,
                f"visual_abstract_count must equal "
                f"len(expected_visual_abstract_filenames()) = {expected_abstracts}, "
                f"found {abstract_count!r}",
            )
        )

    if not pdf_path.is_file():
        findings.append(
            PublicationFinding(
                "release_pdf",
                pdf_display,
                "release PDF is missing",
            )
        )
        return findings

    actual_size = pdf_path.stat().st_size
    expected_size = manifest.get("pdf_size_bytes")
    if actual_size != expected_size:
        findings.append(
            PublicationFinding(
                "manifest_pdf_size",
                pdf_display,
                f"PDF size {actual_size} bytes does not match manifest "
                f"pdf_size_bytes {expected_size!r}",
            )
        )

    expected_digest = manifest.get("pdf_sha256")
    if pdf_digest != expected_digest:
        findings.append(
            PublicationFinding(
                "manifest_pdf_sha256",
                pdf_display,
                f"PDF SHA-256 does not match manifest pdf_sha256 ({expected_digest!r})",
            )
        )

    return findings


def _audit_source_head(
    root: Path, manifest: dict[str, Any] | None
) -> tuple[list[PublicationFinding], str]:
    """Verify the manifest's ``source_head`` is a commit reachable from HEAD.

    A recording that points at a commit absent from the current history (for
    example a squashed-away branch tip) makes the release irreproducible. The
    check is skipped when git or full history is unavailable (shallow CI clone).
    """
    if manifest is None:
        return [], "skipped"

    display = _display_path(root / RELEASE_DIR / MANIFEST_FILENAME, root)
    source_head = manifest.get("source_head")
    if not isinstance(source_head, str) or not _COMMIT_SHA_RE.fullmatch(source_head):
        return [
            PublicationFinding(
                "manifest_source_head",
                display,
                f"source_head must be a 40-character commit SHA, found {source_head!r}",
            )
        ], "failed"

    git = shutil.which("git")
    if git is None:
        return [], "skipped"

    toplevel, top_error = _run([git, "-C", str(root), "rev-parse", "--show-toplevel"])
    if top_error is not None:
        return [], "skipped"
    repo = Path(toplevel.strip())

    shallow, shallow_error = _run([git, "-C", str(repo), "rev-parse", "--is-shallow-repository"])
    if shallow_error is not None or shallow.strip() == "true":
        return [], "skipped"

    _, exists_error = _run([git, "-C", str(repo), "cat-file", "-e", f"{source_head}^{{commit}}"])
    if exists_error is not None:
        return [
            PublicationFinding(
                "manifest_source_head",
                display,
                f"source_head {source_head} is not a commit in this repository",
            )
        ], "failed"

    _, ancestor_error = _run(
        [git, "-C", str(repo), "merge-base", "--is-ancestor", source_head, "HEAD"]
    )
    if ancestor_error is not None:
        return [
            PublicationFinding(
                "manifest_source_head",
                display,
                f"source_head {source_head} is not an ancestor of HEAD; "
                "the release cannot be reproduced from the current history",
            )
        ], "failed"

    return [], "passed"


def _audit_checksums(
    root: Path,
    pdf_path: Path,
    pdf_digest: str | None,
) -> list[PublicationFinding]:
    path = root / RELEASE_DIR / CHECKSUMS_FILENAME
    display = _display_path(path, root)
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        return [PublicationFinding("checksums_parse", display, f"cannot read checksums: {exc}")]

    findings: list[PublicationFinding] = []
    entries: dict[str, str] = {}
    for lineno, raw in enumerate(lines, start=1):
        line = raw.strip()
        if not line:
            continue
        digest, separator, name = line.partition("  ")
        name = name.strip()
        if not separator or not name or not _SHA256_RE.fullmatch(digest):
            findings.append(
                PublicationFinding(
                    "checksums_parse",
                    display,
                    f"line {lineno} is not '<sha256>  <filename>': {raw!r}",
                )
            )
            continue
        if name in entries:
            findings.append(
                PublicationFinding(
                    "checksums_parse",
                    display,
                    f"line {lineno} repeats checksum entry {name!r}",
                )
            )
            continue
        entries[name] = digest.lower()

    expected_names = {pdf_path.name, MANIFEST_FILENAME}
    missing = sorted(expected_names - set(entries))
    extra = sorted(set(entries) - expected_names)
    if missing:
        findings.append(
            PublicationFinding(
                "checksums_coverage",
                display,
                f"missing checksum entries: {', '.join(missing)}",
            )
        )
    if extra:
        findings.append(
            PublicationFinding(
                "checksums_coverage",
                display,
                f"unexpected checksum entries: {', '.join(extra)}",
            )
        )

    for name in sorted(expected_names & set(entries)):
        covered_path = pdf_path if name == pdf_path.name else root / RELEASE_DIR / name
        if not covered_path.is_file():
            findings.append(
                PublicationFinding(
                    "checksums_digest",
                    _display_path(covered_path, root),
                    f"cannot verify {name}: file is missing",
                )
            )
            continue
        actual = pdf_digest if name == pdf_path.name else _sha256(covered_path)
        if actual != entries[name]:
            findings.append(
                PublicationFinding(
                    "checksums_digest",
                    _display_path(covered_path, root),
                    f"SHA-256 mismatch for {name}: recorded {entries[name]}, actual {actual}",
                )
            )

    return findings


# --------------------------------------------------------------------------- #
# PDF checks
# --------------------------------------------------------------------------- #


def _audit_pdf(
    root: Path,
    pdf_path: Path,
    manifest: dict[str, Any] | None,
    config: dict[str, Any] | None,
) -> tuple[list[PublicationFinding], str]:
    has_pdfinfo = shutil.which("pdfinfo") is not None
    has_pdftotext = shutil.which("pdftotext") is not None
    if not pdf_path.is_file() or not (has_pdfinfo or has_pdftotext):
        return [], "skipped"

    display = _display_path(pdf_path, root)
    findings: list[PublicationFinding] = []
    expected_title = _paper_value(config, "title") or _mapping_value(manifest, "title")
    manifest_pages = _mapping_value(manifest, "page_count")
    expected_pages = manifest_pages if isinstance(manifest_pages, int) else EXPECTED_PAGE_COUNT

    if has_pdfinfo:
        stdout, error = _run(["pdfinfo", str(pdf_path)])
        if error is not None:
            findings.append(PublicationFinding("pdf_metadata", display, f"pdfinfo failed: {error}"))
        else:
            fields = _pdfinfo_fields(stdout)
            pages_raw = fields.get("Pages")
            try:
                pdf_pages = int(pages_raw or "")
            except (TypeError, ValueError):
                findings.append(
                    PublicationFinding(
                        "pdf_page_count",
                        display,
                        f"pdfinfo did not report a usable page count: {pages_raw!r}",
                    )
                )
            else:
                if pdf_pages != expected_pages:
                    findings.append(
                        PublicationFinding(
                            "pdf_page_count",
                            display,
                            f"PDF has {pdf_pages} pages; manifest expects {expected_pages}",
                        )
                    )

            if expected_title is not None and fields.get("Title", "") != expected_title:
                findings.append(
                    PublicationFinding(
                        "pdf_title",
                        display,
                        f"PDF Title {fields.get('Title', '')!r} does not match "
                        f"manuscript title {expected_title!r}",
                    )
                )

            if AUTHOR_NAME not in fields.get("Author", ""):
                findings.append(
                    PublicationFinding(
                        "pdf_author",
                        display,
                        f"PDF Author {fields.get('Author', '')!r} does not contain {AUTHOR_NAME!r}",
                    )
                )

            if not fields.get("Keywords", "").strip():
                findings.append(
                    PublicationFinding("pdf_keywords", display, "PDF Keywords are empty")
                )

    if has_pdftotext:
        stdout, error = _run(["pdftotext", "-f", "2", "-l", "6", "-layout", str(pdf_path), "-"])
        if error is not None:
            findings.append(PublicationFinding("pdf_text", display, f"pdftotext failed: {error}"))
        else:
            findings.extend(_front_matter_findings(display, stdout))

    return findings, "failed" if findings else "passed"


def _front_matter_findings(display: str, text: str) -> list[PublicationFinding]:
    chunks = text.split("\f")
    while chunks and not chunks[-1].strip():
        chunks.pop()
    page_texts = {2 + index: chunk for index, chunk in enumerate(chunks)}
    findings: list[PublicationFinding] = []

    if len(chunks) < 5:
        findings.append(
            PublicationFinding(
                "pdf_visual_abstract",
                display,
                f"pdftotext returned {len(chunks)} front-matter pages; expected 5 (pages 2-6)",
            )
        )

    total = len(VISUAL_ABSTRACT_ENTRIES)
    for ordinal, entry in enumerate(VISUAL_ABSTRACT_ENTRIES, start=1):
        if entry.page not in {2, 3, 4, 5}:
            findings.append(
                PublicationFinding(
                    "pdf_visual_abstract",
                    display,
                    f"registry entry {entry.slug!r} is on page {entry.page}; "
                    "visual abstracts must occupy pages 2-5",
                )
            )
            continue
        marker = f"Visual abstract {ordinal} of {total}"
        if marker not in page_texts.get(entry.page, ""):
            findings.append(
                PublicationFinding(
                    "pdf_visual_abstract",
                    display,
                    f"page {entry.page} does not contain {marker!r}",
                )
            )

    contents = page_texts.get(6, "")
    if not contents.lstrip().startswith("Contents"):
        findings.append(
            PublicationFinding(
                "pdf_contents",
                display,
                "page 6 does not begin with 'Contents'",
            )
        )

    return findings


def _pdfinfo_fields(stdout: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for line in stdout.splitlines():
        key, separator, value = line.partition(":")
        if separator:
            fields.setdefault(key.strip(), value.strip())
    return fields


def _run(command: list[str]) -> tuple[str, str | None]:
    try:
        completed = subprocess.run(
            command,
            check=False,
            text=True,
            capture_output=True,
            timeout=60,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return "", str(exc)
    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout).strip()
        return "", detail or f"exit code {completed.returncode}"
    return completed.stdout, None


# --------------------------------------------------------------------------- #
# Manuscript placeholders
# --------------------------------------------------------------------------- #


def _audit_manuscript_placeholders(root: Path) -> tuple[list[PublicationFinding], str]:
    path = root / OUTPUT_MANUSCRIPT
    if not path.is_file():
        return [], "skipped"

    display = _display_path(path, root)
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return [PublicationFinding("manuscript_placeholders", display, str(exc))], "failed"

    findings: list[PublicationFinding] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        for match in _PLACEHOLDER_RE.finditer(line):
            findings.append(
                PublicationFinding(
                    "manuscript_placeholders",
                    display,
                    f"line {lineno} has unresolved placeholder {match.group(0)}",
                )
            )
    return findings, "failed" if findings else "passed"


# --------------------------------------------------------------------------- #
# Report helpers
# --------------------------------------------------------------------------- #


def _external_actions(config: dict[str, Any] | None) -> tuple[str, ...]:
    actions: list[str] = []
    doi = _paper_value(config, "doi")
    if doi is None or doi.strip().lower() == FORTHCOMING_DOI:
        actions.append(DOI_ACTION)
    actions.extend((ARCHIVE_ACTION, TEMPLATE_ACTION))
    return tuple(actions)


def _manuscript_title(root: Path, config: dict[str, Any] | None) -> str | None:
    """Return the working title even if the reviewed config is malformed."""
    return _paper_value(config, "title")


def _paper_value(config: dict[str, Any] | None, key: str) -> str | None:
    if not isinstance(config, dict):
        return None
    paper = config.get("paper")
    if not isinstance(paper, dict):
        return None
    value = paper.get(key)
    return str(value) if isinstance(value, str) else None


def _mapping_value(mapping: dict[str, Any] | None, key: str) -> Any:
    return mapping.get(key) if isinstance(mapping, dict) else None


def _status(findings: list[PublicationFinding]) -> str:
    return "failed" if findings else "passed"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _display_path(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return str(path)
