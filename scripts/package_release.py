#!/usr/bin/env python3
"""Copy the built manuscript PDF into ``release/`` with checksums and provenance.

``output/`` remains disposable; this is the one explicit, reviewed publication
artifact that is tracked. Run ``build_manuscript.py`` first so the copied PDF
matches the current corpus and figure set. Use --preview for PR verification.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import matplotlib

import _bootstrap  # noqa: F401  (sys.path setup)
from entotech.figures import expected_figure_filenames
from entotech.manuscript_build import paper_metadata
from entotech.project_paths import (
    DATA_DIR,
    MANUSCRIPT_DIR,
    OUTPUT_DIR,
    PROJECT_ROOT,
    RELEASE_DIR,
)
from entotech.visual_abstracts import expected_visual_abstract_filenames


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _page_count(pdf: Path) -> int:
    pdfinfo = shutil.which("pdfinfo")
    if pdfinfo is None:
        raise SystemExit(
            "cannot record page_count: pdfinfo is not on PATH; install poppler "
            "(brew install poppler or apt-get install poppler-utils) and rerun"
        )
    result = subprocess.run(
        [pdfinfo, str(pdf)],
        check=False,
        text=True,
        capture_output=True,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip() or "no output"
        raise SystemExit(
            f"cannot record page_count: `pdfinfo {pdf}` exited "
            f"{result.returncode}: {detail}; verify the PDF is a valid build "
            "artifact and that poppler is installed"
        )
    match = re.search(r"^Pages:\s+(\d+)$", result.stdout, flags=re.MULTILINE)
    if match is None:
        detail = result.stdout.strip()[:200] or "no output"
        raise SystemExit(
            f"cannot record page_count: `pdfinfo {pdf}` output has no `Pages:` "
            f"line: {detail!r}; verify the PDF is a valid build artifact"
        )
    return int(match.group(1))


def _source_head() -> str:
    result = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=PROJECT_ROOT,
        check=False,
        text=True,
        capture_output=True,
    )
    return result.stdout.strip() if result.returncode == 0 else "unknown"


def _tracked_tree_changes() -> str:
    result = subprocess.run(
        ["git", "status", "--porcelain", "--untracked-files=no"],
        cwd=PROJECT_ROOT,
        check=False,
        text=True,
        capture_output=True,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or "no error output"
        raise SystemExit(
            "cannot inspect tracked working tree: "
            f"`git status --porcelain --untracked-files=no` exited "
            f"{result.returncode}: {detail}"
        )
    return result.stdout.strip()


def _first_output_line(command: list[str]) -> str | None:
    result = subprocess.run(
        command,
        check=False,
        text=True,
        capture_output=True,
    )
    if result.returncode != 0:
        return None
    lines = result.stdout.strip().splitlines()
    return lines[0] if lines else None


def _stale_release_input(source_pdf: Path, inputs: list[Path]) -> Path | None:
    pdf_mtime = source_pdf.stat().st_mtime_ns
    stale = [path for path in inputs if path.is_file() and path.stat().st_mtime_ns > pdf_mtime]
    return max(stale, key=lambda path: path.stat().st_mtime_ns) if stale else None


def _tool_versions() -> dict[str, str | None]:
    pandoc = shutil.which("pandoc")
    xelatex = shutil.which("xelatex")
    return {
        "python": sys.version.split()[0],
        "matplotlib": matplotlib.__version__,
        "pandoc": _first_output_line([pandoc, "--version"]) if pandoc else None,
        "xelatex": _first_output_line([xelatex, "--version"]) if xelatex else None,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Copy the built manuscript PDF into release/ with provenance."
    )
    parser.add_argument(
        "--allow-dirty",
        action="store_true",
        help="package from a dirty tracked tree and record source_dirty: true",
    )
    parser.add_argument(
        "--preview",
        action="store_true",
        help="check a draft bundle under output/ and leave the reviewed release intact",
    )
    args = parser.parse_args(argv)

    source_pdf = OUTPUT_DIR / "manuscript.pdf"
    source_markdown = OUTPUT_DIR / "manuscript.md"
    if not source_pdf.is_file():
        raise SystemExit(f"missing built PDF: {source_pdf}")
    if not source_markdown.is_file():
        raise SystemExit(
            f"missing built manuscript markdown: {source_markdown}; "
            "run scripts/build_manuscript.py before packaging"
        )
    inputs = [source_markdown]
    inputs.extend(path for path in DATA_DIR.glob("*.yaml") if path.is_file())
    inputs.extend(
        path
        for path in MANUSCRIPT_DIR.glob("*.md")
        if path.is_file() and "_generated" not in path.parts
    )
    stale = _stale_release_input(source_pdf, inputs)
    if stale is not None:
        raise SystemExit(
            f"stale built PDF: {source_pdf} is older than {stale}; "
            "run scripts/build_manuscript.py before packaging"
        )

    # Check before this script copies tracked release artifacts into place.
    changes = _tracked_tree_changes()
    source_dirty = bool(changes)
    if source_dirty and not args.allow_dirty:
        raise SystemExit(
            "refusing to package from a dirty tracked tree; commit or stash "
            "tracked changes, or rerun with --allow-dirty to record "
            f"source_dirty: true:\n{changes}"
        )

    page_count = _page_count(source_pdf)
    markdown_sha256 = _sha256(source_markdown)

    if args.preview:
        if OUTPUT_DIR.is_symlink():
            raise SystemExit("preview requires a local output directory")
        destination = Path(tempfile.mkdtemp(prefix="release-preview-", dir=OUTPUT_DIR))
    else:
        destination = RELEASE_DIR
        destination.mkdir(parents=True, exist_ok=True)
    release_pdf = destination / "EntoTech-manuscript.pdf"
    shutil.copy2(source_pdf, release_pdf)

    pdf_sha256 = _sha256(release_pdf)
    manifest = {
        "artifact": release_pdf.relative_to(PROJECT_ROOT).as_posix(),
        "title": paper_metadata()["title"],
        "manuscript_version": paper_metadata()["version"],
        "doi": paper_metadata()["doi"],
        "citation_file": "CITATION.cff",
        "source_head": _source_head(),
        "source_dirty": source_dirty,
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),  # noqa: UP017
        "tool_versions": _tool_versions(),
        "pdf_sha256": pdf_sha256,
        "pdf_size_bytes": release_pdf.stat().st_size,
        "page_count": page_count,
        "body_figure_count": len(expected_figure_filenames()) - 1,
        "visual_abstract_count": len(expected_visual_abstract_filenames()),
        "manuscript_markdown_sha256": markdown_sha256,
        "build_commands": [
            "uv run python scripts/render_figures.py",
            "uv run python scripts/validate_figures.py",
            "uv run python scripts/generate_manuscript_variables.py",
            "uv run python scripts/build_manuscript.py",
        ],
    }
    if args.preview:
        manifest["preview"] = True
    manifest_path = destination / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )

    sums = [
        f"{pdf_sha256}  {release_pdf.name}",
        f"{_sha256(manifest_path)}  {manifest_path.name}",
    ]
    (destination / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")

    print(release_pdf)
    print(manifest_path)
    print(destination / "SHA256SUMS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
