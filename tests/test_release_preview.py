"""Exercise the real packaging CLI away from the tracked publication."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from entotech.project_paths import PROJECT_ROOT, RELEASE_DIR


@pytest.mark.skipif(shutil.which("pdfinfo") is None, reason="release packaging uses Poppler")
def test_preview_keeps_the_reviewed_release(tmp_path: Path) -> None:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    subprocess.run(["git", "init", "-q", "--template="], cwd=tmp_path, env=env, check=True)
    for name in ("src/entotech", "scripts", "data", "docs/manuscript", "docs/releases"):
        shutil.copytree(PROJECT_ROOT / name, tmp_path / name)
    retained = tmp_path / "release"
    shutil.copytree(RELEASE_DIR, retained)
    before = {p.name: p.read_bytes() for p in retained.iterdir() if p.is_file()}
    output = tmp_path / "output"
    output.mkdir()
    markdown = (PROJECT_ROOT / "docs/manuscript/README.md").read_bytes()
    (output / "manuscript.md").write_bytes(markdown)
    pdf = before["EntoTech-manuscript.pdf"]
    (output / "manuscript.pdf").write_bytes(pdf)
    command = [sys.executable, "scripts/package_release.py", "--preview"]
    for _ in range(2):
        subprocess.run(command, cwd=tmp_path, env=env, check=True)
    previews = list(output.glob("release-preview-*"))
    assert len(previews) == 2
    for preview in previews:
        manifest = json.loads((preview / "manifest.json").read_text())
        assert manifest["preview"] is True
        assert (tmp_path / manifest["artifact"]).parent == preview
        assert (tmp_path / manifest["artifact"]).read_bytes() == pdf
        assert manifest["manuscript_markdown_sha256"] == hashlib.sha256(markdown).hexdigest()
        checks = (preview / "SHA256SUMS").read_text().splitlines()
        assert len(checks) == 2
        for check in checks:
            digest, name = check.split()
            assert hashlib.sha256((preview / name).read_bytes()).hexdigest() == digest
    assert {p.name: p.read_bytes() for p in retained.iterdir() if p.is_file()} == before


def test_checkout_examples_use_preview() -> None:
    command = "uv run python scripts/package_release.py"
    guides = (
        "AGENTS.md",
        "CONTRIBUTING.md",
        "README.md",
        "docs/quickstart.md",
        "docs/publication_readiness.md",
    )
    for name in guides:
        lines = (PROJECT_ROOT / name).read_text(encoding="utf-8").splitlines()
        assert [line for line in lines if line.startswith(command)] == [command + " --preview"]
