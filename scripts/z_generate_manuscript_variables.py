#!/usr/bin/env python3
"""Template-render hook for EntoTech manuscript hydration.

The project-native assembler resolves corpus variables for the registered
``output/manuscript/`` input. Template supplies the heading numbers for this
edition.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import _bootstrap  # noqa: F401  (sys.path setup so `entotech` imports)
from entotech.config import report_config_path
from entotech.manuscript_build import assemble, stage_reader_files
from entotech.quotation_evidence import quotation_ledger

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
OUTPUT = ROOT / "output"
INJECTED = OUTPUT / "manuscript"


def _run(script_name: str) -> None:
    subprocess.run([sys.executable, str(SCRIPTS / script_name)], cwd=ROOT, check=True)


def _copy_render_auxiliaries() -> None:
    manuscript = ROOT / "docs" / "manuscript"
    source_config = report_config_path(ROOT).read_text(encoding="utf-8")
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
    ledger = OUTPUT / "entotech_claim_ledger.json"
    ledger.unlink(missing_ok=True)
    _run("generate_manuscript_variables.py")
    manuscript = assemble(template_edition=True)
    claims = quotation_ledger(manuscript)
    if INJECTED.exists():
        shutil.rmtree(INJECTED)
    INJECTED.mkdir(parents=True)
    (INJECTED / "00_entotech.md").write_text(manuscript, encoding="utf-8")
    _copy_render_auxiliaries()
    # Keep each reader self-contained. Public web links cannot escape output/web.
    for directory in (OUTPUT / "web", OUTPUT / "pdf"):
        stage_reader_files(directory)
    with ledger.open("x", encoding="utf-8") as stream:
        json.dump(claims, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
