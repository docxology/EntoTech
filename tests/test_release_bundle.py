"""Checks for the tracked release PDF, manifest, and checksum file."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from entotech.figures import expected_figure_filenames
from entotech.manuscript_build import paper_metadata
from entotech.project_paths import RELEASE_DIR


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def test_release_pdf_matches_manifest():
    pdf = RELEASE_DIR / "EntoTech-manuscript.pdf"
    manifest = json.loads((RELEASE_DIR / "manifest.json").read_text(encoding="utf-8"))
    assert pdf.is_file()
    assert manifest["artifact"] == "release/EntoTech-manuscript.pdf"
    assert manifest["pdf_sha256"] == _sha256(pdf)
    assert manifest["pdf_size_bytes"] == pdf.stat().st_size
    assert manifest["page_count"] == 112
    assert manifest["body_figure_count"] == len(expected_figure_filenames()) - 1
    assert manifest["visual_abstract_count"] == 4
    assert manifest["manuscript_version"] == paper_metadata()["version"]
    assert manifest["doi"] == paper_metadata()["doi"]
    assert manifest["citation_file"] == "CITATION.cff"
    assert (RELEASE_DIR.parent / manifest["citation_file"]).is_file()
    assert re.fullmatch(r"[0-9a-f]{40}|unknown", manifest["source_head"])


def test_checksums_cover_pdf_and_manifest():
    entries = {}
    for line in (RELEASE_DIR / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        entries[name] = digest
    assert set(entries) == {"EntoTech-manuscript.pdf", "manifest.json"}
    for name, digest in entries.items():
        assert _sha256(RELEASE_DIR / name) == digest


@pytest.mark.skipif(not shutil.which("pdftotext"), reason="pdftotext not installed")
def test_release_pdf_front_matter_pages_2_5_are_visual_abstracts():
    pdf = RELEASE_DIR / "EntoTech-manuscript.pdf"
    for page in range(2, 6):
        text = subprocess.run(
            ["pdftotext", "-f", str(page), "-l", str(page), "-layout", str(pdf), "-"],
            check=True,
            text=True,
            capture_output=True,
        ).stdout
        assert f"Visual abstract {page - 1} of 4" in text
        assert "Contents" not in text
