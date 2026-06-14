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
    cover = combined.split("# Executive Summary", 1)[0]
    assert "# Entomology Technology (EntoTech):" in combined
    assert "figures/00_graphical_abstract.png" in combined
    assert combined.index("# Entomology Technology (EntoTech):") < combined.index(
        "# Executive Summary"
    )
    assert "**Authors:** Daniel Ari Friedman · Joel Dietz · Tucker Cahill Chambers" in cover
    assert "**Affiliation:** EntoTech" in cover
    assert "Active Inference Institute" not in cover
    assert "FractAI" not in cover
    assert "# Executive Summary" in combined
    assert "# 13. Glossary" in combined
    assert "# References & Sources" in combined
    # List of Figures spliced in.
    assert "# List of Figures" in combined
    assert "| Figure 36 | `09_risk_and_diligence` | `source_governance` |" in combined
    assert "| Figure 37 | `09_risk_and_diligence` | `source_governance` |" in combined
    assert "| Figure 38 | `09_risk_and_diligence` | `source_governance` |" in combined
    assert "| Figure 40 | `12_conclusion` | `visual_qa` |" in combined
    assert "| Figure 41 | `12_conclusion` | `visual_qa` |" in combined
    assert "| Figure 42 | `12_conclusion` | `visual_qa` |" in combined
    assert "| Figure 43 | `12_conclusion` | `visual_qa` |" in combined
    assert "| Figure 44 | `12_conclusion` | `visual_qa` |" in combined
    assert "| Figure 45 | `12_conclusion` | `visual_qa` |" in combined
    assert "| Figure 46 | `12_conclusion` | `visual_qa` |" in combined
    assert "| Figure 0 |" not in combined
    # Evidence-register table resolved from generated markdown.
    assert "{{table:evidence_register}}" not in combined
    assert "EFSA's insect food/feed risk profile" in combined
    assert "[EFSA-INSECT-RISK-2015]" in combined
    # Sector-depth table resolved from generated variables.
    assert "{{table:sector_depth}}" not in combined
    assert "Sector depth audit" in combined
    assert "business-plan archetype" in combined
    # Terminal-value table resolved from generated business-plan variables.
    assert "{{table:terminal_value}}" not in combined
    assert "NPV ceiling (+ Gordon TV)" in combined
    # Figure paths rewritten for output/ (no manuscript-relative ../ prefix remains).
    assert "../output/figures/" not in combined
    assert "figures/06_sector_market_bar.png" in combined
    # Page breaks between sections.
    assert "\\newpage" in combined


def test_ordered_sections_are_numeric_sorted():
    mod = _load_build()
    files = mod._ordered_sections()
    prefixes = [int(p.name.split("_", 1)[0]) for p in files]
    assert prefixes == sorted(prefixes)
    assert prefixes[0] == 0  # executive summary first


def test_paper_title_comes_from_config():
    mod = _load_build()
    title = mod._paper_title(mod._load_config())
    assert title.startswith("Entomology Technology (EntoTech):")
    assert "manuscript" not in title.lower()


def test_cover_author_config_preserves_order_and_entotech_affiliation():
    mod = _load_build()
    config = mod._load_config()
    authors = config["authors"]
    assert [author["name"] for author in authors] == [
        "Daniel Ari Friedman",
        "Joel Dietz",
        "Tucker Cahill Chambers",
    ]
    assert all(author["affiliations"] == ["EntoTech"] for author in authors)
    assert authors[0]["orcid"] == "0000-0001-6232-9096"
    assert authors[0]["email"] == "daniel@activeinference.institute"
    assert authors[0]["corresponding"] is True
    assert "orcid" not in authors[1]
    assert "email" not in authors[1]
    assert "orcid" not in authors[2]
    assert "email" not in authors[2]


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
