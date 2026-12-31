#!/usr/bin/env python3
"""Verify release versions, standard docs, manuscript contract, API index, and release checksums."""

from __future__ import annotations

import hashlib
import json
import re
import sys
import tomllib
from pathlib import Path

import _bootstrap  # noqa: F401  (sys.path setup)
from entotech.config import load_manuscript_config
from entotech.manuscript_build import assemble
from entotech.publication_audit import (
    RELEASE_VERSION,
    audit_publication,
    is_development_version,
    matches_locked_version,
)

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = (
    "README.md",
    "LICENSE",
    "CITATION.cff",
    "CHANGELOG.md",
    "AGENTS.md",
    "CONTRIBUTING.md",
    "pyproject.toml",
    "docs/README.md",
    "docs/documentation-index.md",
    "docs/repository-standard.md",
    "docs/verification.md",
    "docs/api/README.md",
    "docs/api/index.md",
    "docs/manuscript/README.md",
    "docs/manuscript/config.yaml",
    "docs/manuscript/references.bib",
)
PLACEHOLDER = re.compile(r"\{\{[^{}]+\}\}|<<[A-Z][A-Z0-9_]+>>")


def main() -> int:
    errors: list[str] = []
    for rel in REQUIRED:
        if not (ROOT / rel).is_file() or (ROOT / rel).stat().st_size == 0:
            errors.append(f"missing or empty: {rel}")
    guides = list((ROOT / "docs" / "guides").glob("*.md"))
    if len(guides) < 2:
        errors.append("docs/guides needs at least two guides")
    version = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
    if not is_development_version(version):
        errors.append(f"invalid development date: {version}")
    if json.loads((ROOT / "codemeta.json").read_text()).get("version") != version:
        errors.append("codemeta version does not match pyproject")
    lock = tomllib.loads((ROOT / "uv.lock").read_text())
    locked = [p["version"] for p in lock["package"] if p["name"] == "entotech"]
    if not matches_locked_version(version, locked):
        errors.append("uv.lock version does not match pyproject")
    init = (ROOT / "src" / "entotech" / "__init__.py").read_text()
    m = re.search(r'^__version__\s*=\s*["\']([^"\']+)', init, re.M)
    if not m or m.group(1) != version:
        errors.append("package __version__ does not match pyproject")
    citation = (ROOT / "CITATION.cff").read_text()
    m = re.search(r'^version:\s*["\']?([^"\'\s#]+)', citation, re.M)
    if not m or m.group(1) != version:
        errors.append("CITATION.cff version does not match pyproject")
    for key in ("title", "authors", "license", "repository-code"):
        if not re.search(rf"^{key}:\s*\S", citation, re.M):
            errors.append(f"CITATION.cff missing {key}")
    changelog = (ROOT / "CHANGELOG.md").read_text()
    headings = [
        h for h in re.findall(r"^##\s+\[?([^\]\s]+)", changelog, re.M) if h.lower() != "unreleased"
    ]
    if not headings or headings[0] != version:
        errors.append("newest CHANGELOG version does not match pyproject")
    if f"## [{version}] (planned)" not in changelog.splitlines():
        errors.append("development version missing planned changelog heading")
    if "## [Unreleased]" not in changelog:
        errors.append("CHANGELOG missing Unreleased section")
    config = load_manuscript_config(ROOT / "docs/manuscript/config.yaml")
    if str(config.get("paper", {}).get("version")) != version:
        errors.append("manuscript paper.version does not match pyproject")
    if not config.get("authors"):
        errors.append("manuscript authors missing")
    # The sources contain real engine expressions. Resolve the current inputs in
    # memory so an old render cannot conceal a missing section or unknown token.
    try:
        manuscript = assemble()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(f"manuscript assembly failed: {exc}")
    else:
        if PLACEHOLDER.search(manuscript):
            errors.append("unresolved placeholder in assembled manuscript")
    api_index = (ROOT / "docs" / "api" / "index.md").read_text()
    for module in sorted((ROOT / "src" / "entotech").glob("*.py")):
        if module.name in {"__init__.py"}:
            continue
        if f"`{module.name}`" not in api_index:
            errors.append(f"API index missing module: {module.name}")
    manifest_path = ROOT / "release" / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    page_count = int(manifest.get("page_count", 0))
    pdf = ROOT / "release" / "EntoTech-manuscript.pdf"
    if not pdf.is_file():
        errors.append("release PDF missing")
    else:
        digest = hashlib.sha256(pdf.read_bytes()).hexdigest()
        if digest != manifest.get("pdf_sha256"):
            errors.append("release PDF SHA-256 does not match manifest")
    if (
        page_count <= 0
        or int(manifest.get("body_figure_count", 0)) <= 0
        or int(manifest.get("visual_abstract_count", 0)) <= 0
    ):
        errors.append("release manifest missing page/figure counts")
    if f"{page_count}-page" not in (ROOT / "release" / "README.md").read_text():
        errors.append("release/README.md page count disagrees with manifest")
    if "112-page" in changelog:
        errors.append("CHANGELOG still mentions 112-page packet")
    sums = (ROOT / "release" / "SHA256SUMS").read_text().splitlines()
    for line in sums:
        if not line.strip():
            continue
        expected, name = line.split(maxsplit=1)
        target = ROOT / "release" / name.strip()
        if not target.is_file() or hashlib.sha256(target.read_bytes()).hexdigest() != expected:
            errors.append(f"SHA256SUMS mismatch: {name}")
    if not (ROOT / "docs" / "releases" / f"v{RELEASE_VERSION}.md").is_file():
        errors.append(f"missing docs/releases/v{RELEASE_VERSION}.md")
    for finding in audit_publication(ROOT).findings:
        errors.append(f"{finding.check}: {finding.path}: {finding.message}")
    if errors:
        print("Release metadata check failed:", file=sys.stderr)
        for e in errors:
            print(f" - {e}", file=sys.stderr)
        return 1
    print(
        f"Metadata OK: unreleased software {version}, report v{RELEASE_VERSION}, {page_count} pages, {manifest.get('body_figure_count')} body figures, {len(list((ROOT / 'src' / 'entotech').glob('*.py'))) - 1} API modules"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
