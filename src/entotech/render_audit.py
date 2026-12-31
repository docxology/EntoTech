"""Audit generated manuscript outputs for stale placeholders and render-hostile prose."""

from __future__ import annotations

import re
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path

from entotech.config import load_manuscript_config, report_config_path
from entotech.project_paths import MANUSCRIPT_DIR, PROJECT_ROOT

OUT_DIR = PROJECT_ROOT / "output"
DOCS_DIR = PROJECT_ROOT / "docs"
MANUSCRIPT_MD = OUT_DIR / "manuscript.md"
MANUSCRIPT_HTML = OUT_DIR / "manuscript.html"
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


class _ImageAltAudit(HTMLParser):
    def __init__(self, path: Path) -> None:
        super().__init__()
        self.path = path
        self.findings: list[AuditFinding] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "img":
            return
        attributes = dict(attrs)
        if (attributes.get("alt") or "").strip():
            return
        line, column = self.getpos()
        self.findings.append(
            AuditFinding(
                "missing_image_alt",
                _display_path(self.path),
                line,
                column + 1,
                "Expected a nonempty description on this image.",
            )
        )


def scan_image_alt(paths: list[Path]) -> list[AuditFinding]:
    """Check image alternatives on actual rendered HTML."""
    findings: list[AuditFinding] = []
    for path in paths:
        if path.suffix not in {".html", ".htm"}:
            continue
        parser = _ImageAltAudit(path)
        parser.feed(path.read_text(encoding="utf-8"))
        parser.close()
        findings.extend(parser.findings)
    return findings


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


def _paper_title() -> str:
    data = load_manuscript_config(report_config_path(PROJECT_ROOT))
    return str(data["paper"]["title"])


def _required_cover_terms() -> tuple[str, ...]:
    data = load_manuscript_config(report_config_path(PROJECT_ROOT))
    paper = data["paper"]
    authors = data.get("authors", [])
    author_names = tuple(str(author["name"]) for author in authors)
    return (
        "**Authors:**",
        "**Affiliations:**",
        "**ORCID:**",
        "**Corresponding author:",
        "**DOI:**",
        str(paper.get("doi", "forthcoming")),
        *author_names,
    )


def _line_for(text: str, needle: str) -> tuple[int, int, str]:
    for lineno, line in enumerate(text.splitlines(), start=1):
        column = line.find(needle)
        if column >= 0:
            return lineno, column + 1, line.strip()
    return 1, 1, text.splitlines()[0].strip() if text.splitlines() else ""


def _structure_finding(kind: str, path: Path, text: str, needle: str, excerpt: str) -> AuditFinding:
    line, column, actual = _line_for(text, needle)
    return AuditFinding(
        kind=kind,
        path=_display_path(path),
        line=line,
        column=column,
        excerpt=actual or excerpt,
    )


def scan_manuscript_structure(
    markdown_path: Path = MANUSCRIPT_MD,
    html_path: Path = MANUSCRIPT_HTML,
) -> list[AuditFinding]:
    findings: list[AuditFinding] = []
    title = _paper_title()
    if not markdown_path.exists():
        return [
            AuditFinding(
                kind="missing_rendered_manuscript",
                path=_display_path(markdown_path),
                line=1,
                column=1,
                excerpt="output/manuscript.md is missing",
            )
        ]
    md = markdown_path.read_text(encoding="utf-8")
    first_nonempty = next((line.strip() for line in md.splitlines() if line.strip()), "")
    if first_nonempty != f"# {title}":
        findings.append(
            AuditFinding(
                kind="missing_project_title",
                path=_display_path(markdown_path),
                line=1,
                column=1,
                excerpt=first_nonempty or "empty manuscript",
            )
        )
    for term in _required_cover_terms():
        if term not in md:
            findings.append(
                _structure_finding(
                    "missing_cover_metadata",
                    markdown_path,
                    md,
                    term,
                    f"cover metadata missing: {term}",
                )
            )
    graph_idx = md.find("figures/00_graphical_abstract.png")
    exec_idx = md.find("# Executive Summary")
    if graph_idx < 0:
        findings.append(
            _structure_finding(
                "missing_cover_graphical_abstract",
                markdown_path,
                md,
                "figures/00_graphical_abstract.png",
                "cover graphical abstract missing",
            )
        )
    if exec_idx < 0:
        findings.append(
            _structure_finding(
                "missing_executive_summary",
                markdown_path,
                md,
                "# Executive Summary",
                "Executive Summary heading missing",
            )
        )
    if graph_idx >= 0 and exec_idx >= 0 and graph_idx > exec_idx:
        findings.append(
            _structure_finding(
                "cover_after_executive_summary",
                markdown_path,
                md,
                "figures/00_graphical_abstract.png",
                "cover graphical abstract appears after Executive Summary",
            )
        )
    if "_generated/list_of_figures.md" in md:
        findings.append(
            _structure_finding(
                "raw_list_of_figures_include",
                markdown_path,
                md,
                "_generated/list_of_figures.md",
                "raw List of Figures include path survived render",
            )
        )
    if "# List of Figures" not in md:
        findings.append(
            _structure_finding(
                "missing_list_of_figures",
                markdown_path,
                md,
                "# List of Figures",
                "List of Figures heading missing",
            )
        )
    if html_path.exists():
        html = html_path.read_text(encoding="utf-8")
        normalized = " ".join(html.split())
        expected = f"<title>{title}"
        if expected not in normalized or "<title>manuscript</title>" in normalized:
            findings.append(
                _structure_finding(
                    "bad_html_title",
                    html_path,
                    html,
                    "<title>",
                    "HTML title does not match project title",
                )
            )
    else:
        findings.append(
            AuditFinding(
                "missing_rendered_html",
                _display_path(html_path),
                1,
                1,
                "output/manuscript.html is missing",
            )
        )
    return findings


def audit() -> list[AuditFinding]:
    """Run all render-hygiene checks."""
    outputs = rendered_text_files()
    return [
        *scan_unresolved_tokens(outputs),
        *scan_image_alt(outputs),
        *scan_bare_pipe_patterns(prose_source_files()),
        *scan_manuscript_structure(),
    ]
