#!/usr/bin/env python3
"""Assemble the modular manuscript into one document and (optionally) render it.

Thin orchestrator (I/O + templating only; no analysis logic). It:

1. concatenates ``manuscript/NN_*.md`` in numeric order, splicing the generated
   List of Figures after the executive summary;
2. **auto-inserts every variable** — ``{{dotted.key}}`` (optionally ``{{key:fmt}}``)
   placeholders are resolved from ``manuscript/_generated/variables.json`` (the
   single engine-derived source of truth), and ``{{table:sectors}}`` /
   ``{{table:business_plans}}`` expand to engine-generated tables. An unresolved
   ``{{...}}`` aborts the build (fail-loud — no silent stale number);
3. **auto-inserts complete figure captions** from ``figures.FIGURE_CAPTIONS`` so the
   in-body captions and the List of Figures share one complete source;
4. **rewrites inter-section links** (``09_risk_and_diligence.md`` →
   ``#sec-09``) to in-document anchors so every cross-reference resolves in the
   single combined HTML/PDF;
5. rewrites relative figure paths, writes ``output/manuscript.md``, and — if
   ``pandoc`` (+ a LaTeX engine) is present — renders a compact, small-margin,
   red-hyperlinked, self-contained ``manuscript.html`` and ``manuscript.pdf``.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import _bootstrap  # noqa: F401  (sys.path setup so `entotech` imports)
from entotech.figures import FIGURE_CAPTIONS

ROOT = Path(__file__).resolve().parents[1]
MANUSCRIPT_DIR = ROOT / "manuscript"
GENERATED = MANUSCRIPT_DIR / "_generated"
OUT_DIR = ROOT / "output"
VARIABLES_JSON = GENERATED / "variables.json"

_PLACEHOLDER = re.compile(r"\{\{\s*([a-zA-Z0-9_.]+)\s*(?::([^}]+))?\}\}")
# Strip image alt text so pandoc's implicit_figures does NOT emit a second,
# sequentially-auto-numbered "Figure N: <alt>" caption that competes with — and
# mis-numbers relative to — our explicit, complete ``*Figure N. …*`` caption lines.
_IMG_ALT = re.compile(r"!\[[^\]]*\]\(figures/")
_SECTION_LINK = re.compile(r"\]\((\d{2})_[a-z0-9_]+\.md(#[A-Za-z0-9_.-]+)?\)")
# A link whose TEXT is "§N.M" pointing at a section file resolves to that SUBSECTION's
# anchor (#sec-NN-M), not just the section top — so "§11.3" lands on §11.3.
_SUBSECTION_LINK = re.compile(r"\[§(\d+)\.(\d+[a-z]?)\]\((\d{2})_[a-z0-9_]+\.md\)")
# Numbered subsection headings (## N.M / ### N.M) get a matching explicit id.
_SUBSECTION_HEADING = re.compile(r"^(#{2,3})\s+(\d+)\.(\d+[a-z]?)(\s.*)?$", re.MULTILINE)
# NOTE: trailing match is ``[ \t]*$`` (horizontal whitespace only), NOT ``\s*$``.
# ``\s`` matches newlines, and under re.MULTILINE the greedy ``\s*`` would swallow the
# caption line's terminating newline + the following blank line; the newline-free
# replacement then glues the caption onto the next line — collapsing the blank line a
# following ``## N.M`` heading needs (blank_before_header), so pandoc renders the heading
# as literal text and its #sec-NN-M cross-reference anchors vanish from the PDF.
_FIGURE_CAPTION_LINE = re.compile(r"^\*Figure\s+(\d+)\.[^\n]*\*[ \t]*$", re.MULTILINE)


# --------------------------------------------------------------------------- vars


def _fmt_number(value: object, spec: str | None) -> str:
    """Render a JSON value for insertion. ``spec`` is a Python format spec applied to
    numbers (e.g. ``.1f``, ``,.0f``); without it, integral floats collapse to int."""
    if spec:
        return format(value, spec)
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def _flatten(obj: object, prefix: str = "") -> dict[str, object]:
    """Flatten nested dicts/lists to dotted keys (lists indexed: ``sectors.0.cagr_pct``)."""
    out: dict[str, object] = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.update(_flatten(v, f"{prefix}{k}."))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out.update(_flatten(v, f"{prefix}{i}."))
    else:
        out[prefix.rstrip(".")] = obj
    return out


def _load_variables() -> dict[str, object]:
    if not VARIABLES_JSON.exists():
        raise FileNotFoundError(
            f"{VARIABLES_JSON} missing — run generate_manuscript_variables.py first"
        )
    return _flatten(json.loads(VARIABLES_JSON.read_text(encoding="utf-8")))


def _sector_table(raw: dict) -> str:
    """The §3.1 landscape table, generated from the corpus sectors (sorted by 2024 $B)."""
    sectors = sorted(raw["sectors"], key=lambda s: s["market_2024_busd"], reverse=True)
    head = (
        "| Sector | 2024 ($B) | CAGR (%) | TRL | 2035 base ($B) |\n"
        "| --- | ---: | ---: | ---: | ---: |"
    )
    rows = [
        f"| {s['name']} | {s['market_2024_busd']} | {s['cagr_pct']:g} | {s['trl']} "
        f"| {s['market_2035_busd']} |"
        for s in sectors
    ]
    total = (
        f"| **Total** | **{raw['total_market_2024_busd']:.1f}** | — | — "
        f"| **{raw['total_market_2035_base_busd']:.1f}** |"
    )
    return "\n".join([head, *rows, total])


def _business_plan_table(raw: dict) -> str:
    """The §8.1 venture-economics table, generated from the engine business plans."""
    head = (
        "| Venture | Sector | Gross margin | Break-even (units/yr) | NPV (6-yr) "
        "| IRR | Payback | PI |\n| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"
    )
    rows = []
    for p in raw["business_plans"]:
        npv = p["npv_musd"]
        npv_s = f"−${abs(npv):g}M" if npv < 0 else f"${npv:g}M"
        rows.append(
            f"| {p['name']} | {p['sector_label']} | {p['gross_margin_pct']:g}% "
            f"| {p['break_even_units']:,.0f} | {npv_s} "
            f"| {p['irr_pct']:g}% | {p['payback_years']:g} y | {p['profitability_index']:g} |"
        )
    return "\n".join([head, *rows])


def _expand_tables(text: str, raw_nested: dict) -> str:
    text = text.replace("{{table:sectors}}", _sector_table(raw_nested))
    text = text.replace("{{table:business_plans}}", _business_plan_table(raw_nested))
    return text


def _substitute_vars(text: str, flat: dict[str, object]) -> str:
    """Replace ``{{key}}`` / ``{{key:fmt}}`` scalar placeholders; fail loud on unknown keys."""

    def repl(m: re.Match[str]) -> str:
        key, spec = m.group(1), m.group(2)
        if key not in flat:
            raise KeyError(f"manuscript placeholder {{{{{key}}}}} not in variables.json")
        return _fmt_number(flat[key], spec)

    return _PLACEHOLDER.sub(repl, text)


# ----------------------------------------------------------------------- captions


def _insert_captions(text: str) -> str:
    """Replace every ``*Figure N. ...*`` line with the complete registry caption."""

    def repl(m: re.Match[str]) -> str:
        n = int(m.group(1))
        entry = FIGURE_CAPTIONS.get(n)
        if entry is None:
            return m.group(0)
        # Registry values are (filename_slug, caption_text); tolerate a bare string too.
        caption = entry[1] if isinstance(entry, tuple) else entry
        return f"*Figure {n}. {caption}*"

    return _FIGURE_CAPTION_LINE.sub(repl, text)


# -------------------------------------------------------------------------- links


def _rewrite_links(text: str) -> str:
    """Rewrite inter-section links to in-document anchors.

    ``[§N.M](NN_name.md)`` → ``[§N.M](#sec-NN-M)`` (subsection precision);
    ``](NN_name.md)`` → ``](#sec-NN)``; ``](NN_name.md#frag)`` → ``](#frag)``.
    """
    # Subsection-precise links first (their text carries the §N.M target).
    text = _SUBSECTION_LINK.sub(
        lambda m: f"[§{m.group(1)}.{m.group(2)}](#sec-{m.group(3)}-{m.group(2)})", text
    )

    def repl(m: re.Match[str]) -> str:
        frag = m.group(2)
        return f"](#{frag[1:]})" if frag else f"](#sec-{m.group(1)})"

    return _SECTION_LINK.sub(repl, text)


def _inject_section_id(text: str, stem: str) -> str:
    """Give the section's first H1 ``{#sec-NN}`` and each numbered subsection
    heading ``## N.M`` / ``### N.M`` a matching ``{#sec-NN-M}`` id, so subsection
    cross-references resolve precisely."""
    nn = stem.split("_", 1)[0]
    if not nn.isdigit():
        return text
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("# "):
            if not line.rstrip().endswith("}"):
                lines[i] = f"{line.rstrip()} {{#sec-{nn}}}"
            break
    text = "\n".join(lines)

    def sub(m: re.Match[str]) -> str:
        hashes, mm, rest = m.group(1), m.group(3), m.group(4) or ""
        if rest.rstrip().endswith("}"):
            return m.group(0)
        return f"{hashes} {m.group(2)}.{mm}{rest} {{#sec-{nn}-{mm}}}"

    return _SUBSECTION_HEADING.sub(sub, text)


# ----------------------------------------------------------------------- assemble


def _ordered_sections() -> list[Path]:
    files = [p for p in MANUSCRIPT_DIR.glob("*.md") if re.match(r"\d+_", p.name)]
    return sorted(files, key=lambda p: (int(p.name.split("_", 1)[0]), p.name))


def assemble() -> str:
    """Return the combined, fully-resolved manuscript markdown."""
    raw_nested = json.loads(VARIABLES_JSON.read_text(encoding="utf-8"))
    flat = _load_variables()
    lof = GENERATED / "list_of_figures.md"
    parts: list[str] = []
    for i, section in enumerate(_ordered_sections()):
        text = section.read_text(encoding="utf-8")
        text = _inject_section_id(text, section.stem)
        text = text.replace("../output/figures/", "figures/")
        text = _IMG_ALT.sub("![](figures/", text)  # drop alt → single, complete caption
        text = _expand_tables(text, raw_nested)
        text = _insert_captions(text)
        text = _rewrite_links(text)
        parts.append(text)
        if i == 0 and lof.exists():
            parts.append(lof.read_text(encoding="utf-8"))
    combined = "\n\n\\newpage\n\n".join(parts) + "\n"
    combined = _substitute_vars(combined, flat)
    placeholder_match = _PLACEHOLDER.search(combined)
    if placeholder_match is not None:
        raise ValueError(f"unresolved manuscript placeholder remains: {placeholder_match.group(0)}")
    if "{{table:" in combined:
        raise ValueError("unresolved manuscript placeholder remains: {{table:...}}")
    return combined


# -------------------------------------------------------------------------- render

_HTML_CSS = """
<style>
  body { max-width: 60em; margin: 1.2em auto; padding: 0 1.2em;
         font-size: 13px; line-height: 1.45;
         font-family: -apple-system, Helvetica, Arial, sans-serif; }
  a { color: #cc0000; text-decoration: none; }
  a:hover { text-decoration: underline; }
  table { border-collapse: collapse; font-size: 0.92em; }
  th, td { padding: 2px 8px; }
  img { max-width: 100%; height: auto; }
  h1, h2, h3 { line-height: 1.2; }
</style>
"""

_PDF_GLYPHS = {
    "≥": ">=", "≤": "<=", "⇔": " iff ", "↔": "<->", "∈": " in ",
    "∝": " prop. to ", "ᵢ": "i", "ⱼ": "j", "→": "->", "Σ": "sum ",
    "√": "sqrt", "²": "^2", "ρ": "rho", "σ": "sigma", "·": "-",
    "✅": "Yes", "❌": "No", "₀": "0", "₂": "2", "ₛ": "s",
}  # fmt: skip


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    combined = OUT_DIR / "manuscript.md"
    combined.write_text(assemble(), encoding="utf-8")
    print(combined)

    if not shutil.which("pandoc"):
        print("pandoc not found — wrote combined markdown only", file=sys.stderr)
        return 0

    # --- HTML: compact, small-margin, red links -----------------------------------
    css_header = OUT_DIR / ".manuscript_style.html"
    css_header.write_text(_HTML_CSS, encoding="utf-8")
    html = OUT_DIR / "manuscript.html"
    rc = subprocess.run(
        [
            "pandoc", str(combined), "-o", str(html),
            "--standalone", "--embed-resources", "--toc",
            "-H", str(css_header),
        ],
        cwd=OUT_DIR,
    ).returncode  # fmt: skip
    css_header.unlink(missing_ok=True)
    if rc == 0:
        print(html)

    # --- PDF: smaller font, much smaller margins, red hyperlinks -------------------
    engine = next((e for e in ("xelatex", "pdflatex", "tectonic") if shutil.which(e)), None)
    if engine:
        pdf = OUT_DIR / "manuscript.pdf"
        pdf_text = combined.read_text(encoding="utf-8")
        for bad, good in _PDF_GLYPHS.items():
            pdf_text = pdf_text.replace(bad, good)
        pdf_src = OUT_DIR / ".manuscript_pdf.md"
        pdf_src.write_text(pdf_text, encoding="utf-8")
        rc = subprocess.run(
            [
                "pandoc", str(pdf_src), "-o", str(pdf),
                f"--pdf-engine={engine}", "--toc",
                "-V", "documentclass=extarticle",
                "-V", "fontsize=9pt",
                "-V", "geometry:margin=0.55in",
                "-V", r"header-includes=\setkeys{Gin}{width=\linewidth,keepaspectratio}",
                "-V", "colorlinks=true",
                "-V", "linkcolor=red",
                "-V", "urlcolor=red",
                "-V", "toccolor=red",
            ],
            cwd=OUT_DIR,
        ).returncode  # fmt: skip
        pdf_src.unlink(missing_ok=True)
        if rc == 0:
            print(pdf)
        else:
            print(f"PDF render failed (engine={engine}); HTML + markdown written", file=sys.stderr)
    else:
        print("no LaTeX engine — skipped PDF (HTML + markdown written)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
