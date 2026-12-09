"""Audit publication readiness, separating local defects from external actions.

The audit is deliberately split in two:

* :class:`PublicationAuditReport.findings` are in-repository inconsistencies a
  maintainer can fix here and now (metadata drift, a stale release checksum, a
  PDF that does not carry the manuscript title).
* :class:`PublicationAuditReport.external_actions` are steps that cannot be
  completed inside this checkout (Cross-Forge/Advisor sign-off, DOI assignment,
  archive deposit, Template edition validation). They are reported for the
  handoff but never counted as local failures.

``local_ready`` is true exactly when ``findings`` is empty. Optional PDF tools
(``pdfinfo`` / ``pdftotext``) are recorded under ``checks`` and skipped, never
turned into findings, when absent.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from entotech import manuscript_build
from entotech.config import load_manuscript_config, load_yaml
from entotech.figures import expected_figure_filenames
from entotech.project_paths import PROJECT_ROOT
from entotech.visual_abstracts import (
    VISUAL_ABSTRACT_ENTRIES,
    expected_visual_abstract_filenames,
)

CFF_FILENAME = "CITATION.cff"
MANUSCRIPT_CONFIG = Path("docs/manuscript/config.yaml")
PYPROJECT = Path("pyproject.toml")
RELEASE_DIR = Path("release")
MANIFEST_FILENAME = "manifest.json"
CHECKSUMS_FILENAME = "SHA256SUMS"
DEFAULT_ARTIFACT = "release/EntoTech-manuscript.pdf"
OUTPUT_MANUSCRIPT = Path("output/manuscript.md")

CFF_VERSION = "1.2.0"
CFF_TYPE = "report"
RELEASE_VERSION = "0.1.0"
EXPECTED_PAGE_COUNT = 112
EXPECTED_VISUAL_ABSTRACT_COUNT = 4
LICENSE_ID = "MIT"
AUTHOR_NAME = "Daniel Ari Friedman"
AUTHOR_FAMILY = "Friedman"
AUTHOR_GIVEN = "Daniel Ari"
AUTHOR_ORCID = "https://orcid.org/0000-0001-6232-9096"
REPOSITORY_CODE = "https://github.com/docxology/EntoTech"

CROSS_FORGE_ACTION = (
    "Cross-Forge/Advisor sign-off and owner publication approval (tasks ento-6 and ento-12)"
)
DOI_ACTION = (
    'Assign a DOI and replace "forthcoming" in docs/manuscript/config.yaml; rebuild and repackage'
)
DEPOSIT_ACTION = (
    "Deposit the release PDF, manifest, and CITATION.cff in the chosen publication archive"
)
TEMPLATE_ACTION = (
    "Validate the Template edition if it is submitted; the native edition is the publication packet"
)

_PLACEHOLDER_RE = re.compile(r"\{\{[^{}]*\}\}")
_SHA256_RE = re.compile(r"[0-9a-fA-F]{64}")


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

    citation_findings, citation_version = _audit_citation(root, config, pyproject_version, manifest)
    findings.extend(citation_findings)

    artifact_rel, pdf_path = _resolve_pdf_path(root, manifest)
    pdf_digest = _sha256(pdf_path) if pdf_path.is_file() else None

    manifest_findings.extend(_audit_manifest_contents(root, manifest, pdf_path, pdf_digest))
    findings.extend(manifest_findings)

    checksum_findings = _audit_checksums(root, pdf_path, pdf_digest)
    findings.extend(checksum_findings)

    pdf_findings, pdf_status = _audit_pdf(root, pdf_path, manifest, config)
    findings.extend(pdf_findings)

    placeholder_findings, placeholder_status = _audit_manuscript_placeholders(root)
    findings.extend(placeholder_findings)

    checks: dict[str, Any] = {
        "citation_cff": _status(citation_findings),
        "manuscript_config": _status(config_findings),
        "pyproject": _status(pyproject_findings),
        "release_manifest": _status(manifest_findings),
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
        "version": citation_version or _paper_value(config, "version"),
        "doi": _paper_value(config, "doi"),
        "page_count": _mapping_value(manifest, "page_count"),
        "pdf_size_bytes": _mapping_value(manifest, "pdf_size_bytes"),
        "pdf_sha256": _mapping_value(manifest, "pdf_sha256"),
        "body_figure_count": _mapping_value(manifest, "body_figure_count"),
        "visual_abstract_count": _mapping_value(manifest, "visual_abstract_count"),
    }

    return PublicationAuditReport(
        local_ready=not findings,
        findings=tuple(findings),
        external_actions=_external_actions(config),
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
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return None, [
            PublicationFinding("manifest_json", display, f"cannot read release manifest: {exc}")
        ]
    if not isinstance(data, dict):
        return None, [
            PublicationFinding(
                "manifest_json",
                display,
                f"release manifest must be a JSON object, found {type(data).__name__}",
            )
        ]
    return data, []


def _audit_citation(
    root: Path,
    config: dict[str, Any] | None,
    pyproject_version: str | None,
    manifest: dict[str, Any] | None,
) -> tuple[list[PublicationFinding], str | None]:
    path = root / CFF_FILENAME
    display = _display_path(path, root)
    try:
        citation = load_yaml(path)
    except (OSError, ValueError) as exc:
        return [PublicationFinding("citation_yaml", display, str(exc))], None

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
    if version != RELEASE_VERSION:
        findings.append(
            PublicationFinding(
                "citation_version",
                display,
                f"version must be {RELEASE_VERSION!r}, found {version!r}",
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

    repository_code = citation.get("repository-code")
    if repository_code != REPOSITORY_CODE:
        findings.append(
            PublicationFinding(
                "citation_repository_code",
                display,
                f"repository-code must be {REPOSITORY_CODE!r}, found {repository_code!r}",
            )
        )

    return findings, version or None


def _is_publication_author(author: object) -> bool:
    if not isinstance(author, dict):
        return False
    return (
        author.get("family-names") == AUTHOR_FAMILY
        and author.get("given-names") == AUTHOR_GIVEN
        and author.get("orcid") == AUTHOR_ORCID
    )


# --------------------------------------------------------------------------- #
# Release manifest and checksums
# --------------------------------------------------------------------------- #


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
    actions = [CROSS_FORGE_ACTION]
    doi = _paper_value(config, "doi")
    if doi is None or doi.strip().lower() == "forthcoming":
        actions.append(DOI_ACTION)
    actions.extend((DEPOSIT_ACTION, TEMPLATE_ACTION))
    return tuple(actions)


def _manuscript_title(root: Path, config: dict[str, Any] | None) -> str | None:
    """Return the manuscript title, preferring the canonical build metadata."""
    config_title = _paper_value(config, "title")
    if config_title is None:
        return None
    if root.resolve() == PROJECT_ROOT.resolve():
        return manuscript_build.paper_metadata()["title"]
    return config_title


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
