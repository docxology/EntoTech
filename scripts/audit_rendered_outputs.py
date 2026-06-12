#!/usr/bin/env python3
"""Audit generated manuscript outputs for stale placeholders and render-hostile prose."""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

import _bootstrap  # noqa: F401  (sys.path setup)
from entotech.project_paths import MANUSCRIPT_DIR, PROJECT_ROOT

OUT_DIR = PROJECT_ROOT / "output"
DOCS_DIR = PROJECT_ROOT / "docs"
_TEXT_SUFFIXES = {".html", ".htm", ".json", ".jsonl", ".md", ".tex", ".txt"}
_RAW_TOKEN_RE = re.compile(r"\{\{\s*[A-Za-z_][A-Za-z0-9_.:-]*\s*\}\}")
_BARE_PIPE_RE = re.compile(r"(?<!\|)\|[A-Za-z][A-Za-z0-9_ ./+-]{0,48}\|(?!\|)")


@dataclass(frozen=True)
class AuditFinding:
    """One render-hygiene finding."""

    kind: str
    path: str
    line: int
    column: int
    excerpt: str


def rendered_text_files() -> list[Path]:
    """Generated text outputs that should never contain raw manuscript tokens."""
    roots = [
        OUT_DIR / "manuscript.md",
        OUT_DIR / "manuscript.html",
        OUT_DIR / "web",
        OUT_DIR / "pdf",
        OUT_DIR / "reports",
        OUT_DIR / "slides",
    ]
    files: list[Path] = []
    for root in roots:
        if root.is_file() and root.suffix in _TEXT_SUFFIXES:
            files.append(root)
        elif root.is_dir():
            files.extend(p for p in root.rglob("*") if p.is_file() and p.suffix in _TEXT_SUFFIXES)
    return sorted(files)


def prose_source_files() -> list[Path]:
    """Source prose files that feed Pandoc or document the rendered artifacts."""
    files = [
        *(p for p in MANUSCRIPT_DIR.glob("*.md") if "_generated" not in p.parts),
        *(p for p in DOCS_DIR.glob("*.md")),
        PROJECT_ROOT / "README.md",
    ]
    return sorted(p for p in files if p.exists())


def scan_unresolved_tokens(paths: list[Path]) -> list[AuditFinding]:
    """Find raw ``{{...}}`` placeholders in generated outputs."""
    findings: list[AuditFinding] = []
    for path in paths:
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            for match in _RAW_TOKEN_RE.finditer(line):
                findings.append(
                    AuditFinding(
                        kind="unresolved_token",
                        path=_display_path(path),
                        line=lineno,
                        column=match.start() + 1,
                        excerpt=line.strip(),
                    )
                )
    return findings


def scan_bare_pipe_patterns(paths: list[Path]) -> list[AuditFinding]:
    """Find prose-like ``|word|`` patterns that Pandoc can misread as table syntax."""
    findings: list[AuditFinding] = []
    for path in paths:
        in_fence = False
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            stripped = line.strip()
            if stripped.startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence or stripped.startswith("|") or not stripped:
                continue
            for match in _BARE_PIPE_RE.finditer(line):
                findings.append(
                    AuditFinding(
                        kind="bare_pipe_pattern",
                        path=_display_path(path),
                        line=lineno,
                        column=match.start() + 1,
                        excerpt=line.strip(),
                    )
                )
    return findings


def _display_path(path: Path) -> str:
    """Return a repo-relative path when possible, else the absolute path."""
    try:
        return str(path.relative_to(PROJECT_ROOT))
    except ValueError:
        return str(path)


def audit() -> list[AuditFinding]:
    """Run all render-hygiene checks."""
    return [
        *scan_unresolved_tokens(rendered_text_files()),
        *scan_bare_pipe_patterns(prose_source_files()),
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="exit nonzero on findings")
    args = parser.parse_args(argv)

    findings = audit()
    payload = {
        "all_valid": not findings,
        "finding_count": len(findings),
        "findings": [asdict(finding) for finding in findings],
    }
    print(json.dumps(payload, indent=2))
    return 1 if args.check and findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
