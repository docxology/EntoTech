#!/usr/bin/env python3
"""Copy the built manuscript PDF into ``release/`` with checksums and provenance.

``output/`` remains disposable; this is the one explicit, reviewed publication
artifact that is tracked. Run ``build_manuscript.py`` first so the copied PDF
matches the current corpus and figure set.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import _bootstrap  # noqa: F401  (sys.path setup)
from entotech.figures import expected_figure_filenames
from entotech.manuscript_build import paper_metadata
from entotech.project_paths import OUTPUT_DIR, PROJECT_ROOT, RELEASE_DIR
from entotech.visual_abstracts import expected_visual_abstract_filenames


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _page_count(pdf: Path) -> int | None:
    if not shutil.which("pdfinfo"):
        return None
    result = subprocess.run(
        ["pdfinfo", str(pdf)],
        check=False,
        text=True,
        capture_output=True,
    )
    match = re.search(r"^Pages:\s+(\d+)$", result.stdout, flags=re.MULTILINE)
    return int(match.group(1)) if match else None


def _source_head() -> str:
    result = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=PROJECT_ROOT,
        check=False,
        text=True,
        capture_output=True,
    )
    return result.stdout.strip() if result.returncode == 0 else "unknown"


def main() -> int:
    source_pdf = OUTPUT_DIR / "manuscript.pdf"
    source_markdown = OUTPUT_DIR / "manuscript.md"
    if not source_pdf.is_file():
        raise SystemExit(f"missing built PDF: {source_pdf}")

    RELEASE_DIR.mkdir(parents=True, exist_ok=True)
    release_pdf = RELEASE_DIR / "EntoTech-manuscript.pdf"
    shutil.copy2(source_pdf, release_pdf)

    pdf_sha256 = _sha256(release_pdf)
    manifest = {
        "artifact": release_pdf.relative_to(PROJECT_ROOT).as_posix(),
        "title": paper_metadata()["title"],
        "manuscript_version": paper_metadata()["version"],
        "doi": paper_metadata()["doi"],
        "citation_file": "CITATION.cff",
        "source_head": _source_head(),
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),  # noqa: UP017
        "pdf_sha256": pdf_sha256,
        "pdf_size_bytes": release_pdf.stat().st_size,
        "page_count": _page_count(release_pdf),
        "body_figure_count": len(expected_figure_filenames()) - 1,
        "visual_abstract_count": len(expected_visual_abstract_filenames()),
        "manuscript_markdown_sha256": (
            _sha256(source_markdown) if source_markdown.is_file() else None
        ),
        "build_commands": [
            "uv run python scripts/render_figures.py",
            "uv run python scripts/validate_figures.py",
            "uv run python scripts/generate_manuscript_variables.py",
            "uv run python scripts/build_manuscript.py",
        ],
    }
    manifest_path = RELEASE_DIR / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )

    sums = [
        f"{pdf_sha256}  {release_pdf.name}",
        f"{_sha256(manifest_path)}  {manifest_path.name}",
    ]
    (RELEASE_DIR / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")

    print(release_pdf)
    print(manifest_path)
    print(RELEASE_DIR / "SHA256SUMS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
