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
    assert "# 13. Glossary" in combined
    assert "# References & Sources" in combined
    # List of Figures spliced in.
    assert "# List of Figures" in combined
    # Figure paths rewritten for output/ (no manuscript-relative ../ prefix remains).
    assert "../output/figures/" not in combined
    assert "figures/01_sector_market_bar.png" in combined
    # Page breaks between sections.
    assert "\\newpage" in combined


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
