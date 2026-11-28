#!/usr/bin/env python3
"""Template-render hook for EntoTech manuscript hydration.

The project-native builder resolves corpus variables into ``output/manuscript.md``.
The sibling template renderer prefers a populated ``output/manuscript/`` directory,
so this hook mirrors the resolved combined manuscript there before rendering.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
OUTPUT = ROOT / "output"
INJECTED = OUTPUT / "manuscript"


def _run(script_name: str) -> None:
    subprocess.run([sys.executable, str(SCRIPTS / script_name)], cwd=ROOT, check=True)


def _copy_render_auxiliaries() -> None:
    manuscript = ROOT / "docs" / "manuscript"
    source_config = (manuscript / "config.yaml").read_text(encoding="utf-8")
    generated_order = (
        "# Generated manuscript ordering\n"
        "front_matter:\n"
        "  include_front_matter: true\n"
        "  files:\n"
        "    - 00_entotech.md\n"
    )
    (INJECTED / "config.yaml").write_text(
        source_config.rstrip() + "\n\n" + generated_order,
        encoding="utf-8",
    )
    preamble = manuscript / "preamble.md"
    if preamble.is_file():
        shutil.copy2(preamble, INJECTED / preamble.name)
    shutil.copy2(
        manuscript / "_generated" / "variables.json",
        OUTPUT / "entotech_variables.json",
    )
    for source in sorted(manuscript.glob("*.bib")):
        shutil.copy2(source, INJECTED / source.name)


def main() -> int:
    _run("generate_manuscript_variables.py")
    _run("build_manuscript.py")

    source = OUTPUT / "manuscript.md"
    if not source.is_file():
        raise FileNotFoundError(f"resolved manuscript missing: {source}")

    if INJECTED.exists():
        shutil.rmtree(INJECTED)
    INJECTED.mkdir(parents=True)
    shutil.copy2(source, INJECTED / "00_entotech.md")
    _copy_render_auxiliaries()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
