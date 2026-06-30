"""Tests for the manuscript build orchestrator (assembly correctness; no pandoc)."""

import importlib.util
import sys
from pathlib import Path


def _load_build():
    scripts_dir = Path(__file__).resolve().parents[1] / "scripts"
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    spec = importlib.util.spec_from_file_location("_build_ms", scripts_dir / "build_manuscript.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["_build_ms"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_assemble_includes_all_sections_and_lof():
    mod = _load_build()
    combined = mod.assemble()
    assert "# Executive Summary" in combined
    assert "# Contents" in combined
    assert "# 13. Glossary" in combined
    assert "# References & Sources" in combined
    assert "# List of Figures" in combined
    assert "../output/figures/" not in combined
    assert "figures/01_sector_market_bar.png" in combined
    assert "\\newpage" in combined


def test_cover_block_includes_author_block_and_forthcoming_doi():
    mod = _load_build()
    cover = mod._cover_block()
    assert "**Authors:** Daniel Ari Friedman*" in cover
    assert "**Affiliations:** Active Inference Institute; FractAI" in cover
    assert "**ORCID:** Daniel Ari Friedman: 0000-0001-6232-9096" in cover
    assert (
        "**Corresponding author: Daniel Ari Friedman "
        "<daniel@activeinference.institute>**"
    ) in cover
    assert "**DOI:** forthcoming" in cover


def test_manual_contents_excludes_cover_and_keeps_single_top_level_entries():
    mod = _load_build()
    combined = mod.assemble()
    contents = combined.split("# Contents", 1)[1].split("\\newpage", 1)[0]
    assert "Entomology Technology (EntoTech)" not in contents
    assert contents.count("2. Methodology") == 1
    assert contents.count("4. Sector Deep-Dives") == 1
    assert contents.count("7. Market Projections") == 1
    assert "- [Executive Summary](#sec-00)" in contents


def test_body_document_has_no_duplicate_split_file_h1s_and_preserves_section_anchors():
    mod = _load_build()
    body = mod._body_document()
    h1s = [line for line in body.splitlines() if line.startswith("# ")]
    assert sum("2. Methodology" in line for line in h1s) == 1
    assert sum("4. Sector Deep-Dives" in line for line in h1s) == 1
    assert sum("7. Market Projections" in line for line in h1s) == 1
    assert (
        "## Modeling, Provenance, and Data Files "
        "{#sec-02-methodology-modeling-provenance-data}"
    ) in body
    assert "### 2.1 Provenance — the honesty spine {#sec-02-1}" in body
    assert "### 4.1 Insect-Based Animal Feed" in body
    assert "### 7.4 Aggregate uncertainty" in body


def test_ordered_sections_are_numeric_sorted():
    mod = _load_build()
    files = mod._ordered_sections()
    prefixes = [int(p.name.split("_", 1)[0]) for p in files]
    assert prefixes == sorted(prefixes)
    assert prefixes[0] == 0  # executive summary first


def test_insert_captions_preserves_trailing_blank_line():
    # Regression: a greedy ``\s*$`` once ate the caption's terminating newline + the
    # blank line, gluing the caption onto a following ``## N.M`` heading so pandoc
    # rendered the heading as literal text and its #sec-NN-M anchor vanished.
    mod = _load_build()
    n = next(iter(mod.FIGURE_CAPTIONS))  # any real caption id
    src = f"*Figure {n}. short placeholder.*\n\n## 6.3 Distribution\n"
    out = mod._insert_captions(src)
    # Exactly one blank line must remain between the (expanded) caption and the heading.
    assert "\n\n## 6.3 Distribution" in out
    assert "*\n## 6.3" not in out  # caption must NOT be glued onto the heading


def test_assembled_captions_never_glued_to_headings():
    # End-to-end guard: in the fully-assembled manuscript, no figure caption line may
    # be immediately followed by a heading line (would break heading parsing + anchors).
    mod = _load_build()
    lines = mod.assemble().splitlines()
    for i, line in enumerate(lines[:-1]):
        if mod._FIGURE_CAPTION_LINE.fullmatch(line):
            nxt = lines[i + 1]
            assert not nxt.lstrip().startswith("#"), (
                f"caption glued to heading at line {i}: {line!r} -> {nxt!r}"
            )
