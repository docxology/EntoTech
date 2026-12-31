"""Assemble the modular manuscript into one document and (optionally) render it.

Importable build engine (no analysis logic; templating only). It:

1. concatenates ``docs/manuscript/NN_*.md`` in numeric order, splicing the generated
   List of Figures after the executive summary;
2. **auto-inserts every variable** — ``{{dotted.key}}`` (optionally ``{{key:fmt}}``)
   placeholders are resolved from ``docs/manuscript/_generated/variables.json`` (the
   single engine-derived source of truth), and ``{{table:sectors}}`` /
   ``{{table:business_plans}}`` expand to engine-generated tables. An unresolved
   ``{{...}}`` aborts the build (fail-loud — no silent stale number);
3. **auto-inserts complete figure captions** from ``figures.FIGURE_CAPTIONS`` so the
   in-body captions and the List of Figures share one complete source;
4. **rewrites inter-section links** (``09_risk_and_diligence.md`` →
   ``#sec-09``) to in-document anchors so every cross-reference resolves in the
   single combined HTML/PDF;
5. :func:`render` rewrites relative figure paths, writes ``output/manuscript.md``,
   and — if ``pandoc`` (+ a LaTeX engine) is present — renders a compact,
   small-margin, red-hyperlinked, self-contained ``manuscript.html`` and
   ``manuscript.pdf``.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from html import escape as html_escape
from pathlib import Path
from typing import Any

from entotech.config import load_manuscript_config, report_config_path
from entotech.figures import (
    COVER_FIGURE_ENTRY,
    FIGURE_CAPTIONS,
    figure_block_markdown,
    figure_caption_markdown,
    figure_image_markdown,
    link_figure_references,
)
from entotech.project_paths import MANUSCRIPT_DIR, OUTPUT_DIR, PROJECT_ROOT
from entotech.visual_abstracts import VISUAL_ABSTRACT_ENTRIES

GENERATED = MANUSCRIPT_DIR / "_generated"
OUT_DIR = OUTPUT_DIR
VARIABLES_JSON = GENERATED / "variables.json"

_PLACEHOLDER = re.compile(r"\{\{\s*([a-zA-Z0-9_.]+)\s*(?::([^}]+))?\}\}")
_SECTION_LINK = re.compile(r"\]\((\d{2})_[a-z0-9_]+\.md(#[A-Za-z0-9_.-]+)?\)")
# A link whose TEXT is "§N.M" pointing at a section file resolves to that SUBSECTION's
# anchor (#sec-NN-M), not just the section top — so "§11.3" lands on §11.3.
# Nested refs ("§N.M.K") map to the matching nested anchor (#sec-NN-M-K).
_SUBSECTION_LINK = re.compile(r"\[§(\d+)\.(\d+(?:\.\d+)*[a-z]?)\]\((\d{2})_[a-z0-9_]+\.md\)")
# Numbered subsection headings get matching explicit ids, including nested sections.
_SUBSECTION_HEADING = re.compile(
    r"^(#{2,6})[ 	]+(\d+)\.((?:\d+\.)*\d+[a-z]?)([ 	].*)?$", re.MULTILINE
)
_MANUAL_HEADING_NUMBER = re.compile(
    r"^(#{1,6}[ 	]+)\d+(?:(?:\.\d+)+[a-z]?|\.)[ 	]+", re.MULTILINE
)
# NOTE: trailing match is ``[ \t]*$`` (horizontal whitespace only), NOT ``\s*$``.
# ``\s`` matches newlines, and under re.MULTILINE the greedy ``\s*`` would swallow the
# caption line's terminating newline + the following blank line; the newline-free
# replacement then glues the caption onto the next line — collapsing the blank line a
# following ``## N.M`` heading needs (blank_before_header), so pandoc renders the heading
# as literal text and its #sec-NN-M cross-reference anchors vanish from the PDF.
_FIGURE_CAPTION_LINE = re.compile(r"^\*Figure\s+(\d+)\.[^\n]*\*[ \t]*$", re.MULTILINE)
_FIGURE_TOKEN_LINE = re.compile(r"^\{\{figure:([a-z0-9_]+)\}\}[ \t]*$", re.MULTILINE)
_HEADING_LINE = re.compile(r"^(#{1,6})\s+(.+?)(?:\s+\{#([A-Za-z0-9_.-]+)\})?\s*$")
_FIGURE_NUMBERS_BY_SLUG: dict[str, int] = {}
for _number, (_slug, _caption) in FIGURE_CAPTIONS.items():
    _FIGURE_NUMBERS_BY_SLUG[_slug] = _number
    _FIGURE_NUMBERS_BY_SLUG[re.sub(r"^\d{2}_", "", _slug)] = _number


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
            f"| {p['irr_pct']:g}% | {p['payback_label']} | {p['profitability_index']:g} |"
        )
    return "\n".join([head, *rows])


def _sector_depth_table(raw: dict) -> str:
    head = (
        "| Sector | Depth score | Lanes | Evidence records | Topics | Source types "
        "| Fermi models | Business plans | Next lane |\n"
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |"
    )
    rows = [
        f"| {row['name']} | {row['depth_score_pct']:.0f}% "
        f"| {row['passed_lanes']}/{row['total_lanes']} "
        f"| {row['evidence_record_count']} | {row['evidence_topic_count']} "
        f"| {row['source_type_count']} | {row['fermi_model_count']} "
        f"| {row['business_plan_count']} | {row['next_lane']} |"
        for row in raw["sector_depth_rows"]
    ]
    return "\n".join([head, *rows])


def _overlap_scenario_table(raw: dict) -> str:
    head = (
        "| Scenario | Gross ($B) | Pairwise deduction ($B) | Higher-order addback ($B) | "
        "Raw net ($B) | Clamped net ($B) | Clamp | Dependence |\n"
        "| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |"
    )
    rows = [
        f"| {row['scenario_id']} | {row['gross_busd']} | {row['pairwise_deduction_busd']} | "
        f"{row['higher_order_addback_busd']} | {row['raw_net_busd']} | "
        f"{row['clamped_net_busd']} | {row['clamp_activated']} | {row['dependence']} |"
        for row in raw["overlap_scenario_rows"]
    ]
    return "\n".join([head, *rows])


def _portfolio_sensitivity_table(raw: dict) -> str:
    head = (
        "| Parameter | Value | Top sector | Top weight (%) | Ranking (top three) |\n"
        "| --- | ---: | --- | ---: | --- |"
    )
    rows = [
        f"| {row['parameter']} | {row['value']} | {row['top_sector_id']} | "
        f"{row['top_weight_pct']} | {' > '.join(row['ranking'][:3])} |"
        for row in raw["portfolio_sensitivity_rows"]
    ]
    return "\n".join([head, *rows])


def _md_cell(value: object) -> str:
    return str(value).replace("\n", " ").replace("|", "\\|")


def _biomimetics_table(raw: dict) -> str:
    """The morphology-to-capability transfer table, generated from the register."""
    head = (
        "| Principle | Layer | Capabilities | Sectors | Formal bounds | Evidence keys "
        "| Status | Min TRL |\n"
        "| --- | --- | --- | --- | ---: | --- | --- | ---: |"
    )
    rows = [
        f"| {_md_cell(row['name'])} | {_md_cell(row['morphology_layer'])} "
        f"| {_md_cell(', '.join(row['capability_ids']))} "
        f"| {_md_cell(', '.join(row['sector_ids']))} "
        f"| {row['bound_count']} | {_md_cell(', '.join(row['evidence_keys']))} "
        f"| {_md_cell(row['transfer_status'])} | {row['min_trl']} |"
        for row in raw["biomimetics_principles"]
    ]
    return "\n".join([head, *rows])


def _source_reconciliation_table(raw: dict) -> str:
    """The external-claim reconciliation table, generated from the register."""
    head = (
        "| Citation key | Publisher | Edition | Claim | Access | Disposition |\n"
        "| --- | --- | --- | --- | --- | --- |"
    )
    rows = []
    for row in raw["source_reconciliation_rows"]:
        access = row["access_status"]
        if row.get("http_status") is not None:
            access = f"{access} ({row['http_status']})"
        rows.append(
            f"| {_md_cell(row['citation_key'])} | {_md_cell(row['publisher'])} "
            f"| {_md_cell(row['edition'])} | {_md_cell(row['claim_summary'])} "
            f"| {_md_cell(access)} | {_md_cell(row['reconciliation'])} |"
        )
    return "\n".join([head, *rows])


def _historical_source_table(raw: dict) -> str:
    head = (
        "| Date | Citation | Historical function | EntoTech reading |\n| ---: | --- | --- | --- |"
    )
    rows = []
    for row in raw["pre1900_source_chronology_rows"]:
        citation = f"[{_md_cell(row['source_key'])}]({_md_cell(row['source_url'])})"
        rows.append(
            f"| {_md_cell(row['date'])} | {citation} | "
            f"{_md_cell(row['historical_function'])} | {_md_cell(row['entotech_reading'])} |"
        )
    return "\n".join([head, *rows])


def _historical_source_era_table(raw: dict) -> str:
    head = "| Date band | Era | Sources | Citation-date reading |\n| ---: | --- | --- | --- |"
    rows = []
    for row in raw["pre1900_source_era_rows"]:
        citations = ", ".join(
            f"[{_md_cell(source['source_key'])}]({_md_cell(source['source_url'])})"
            for source in row["sources"]
        )
        rows.append(
            f"| {_md_cell(row['date_band'])} | {_md_cell(row['era'])} | "
            f"{citations} | {_md_cell(row['reading'])} |"
        )
    return "\n".join([head, *rows])


def _expand_tables(text: str, raw_nested: dict) -> str:
    text = text.replace("{{table:sectors}}", _sector_table(raw_nested))
    text = text.replace("{{table:business_plans}}", _business_plan_table(raw_nested))
    text = text.replace("{{table:sector_depth}}", _sector_depth_table(raw_nested))
    text = text.replace("{{table:overlap_scenarios}}", _overlap_scenario_table(raw_nested))
    text = text.replace("{{table:portfolio_sensitivity}}", _portfolio_sensitivity_table(raw_nested))
    if "{{table:biomimetics}}" in text:
        text = text.replace("{{table:biomimetics}}", _biomimetics_table(raw_nested))
    if "{{table:source_reconciliation}}" in text:
        text = text.replace(
            "{{table:source_reconciliation}}", _source_reconciliation_table(raw_nested)
        )
    text = text.replace("{{table:historical_sources}}", _historical_source_table(raw_nested))
    text = text.replace(
        "{{table:historical_source_eras}}", _historical_source_era_table(raw_nested)
    )
    return text


def _substitute_vars(text: str, flat: dict[str, object]) -> str:
    """Replace ``{{key}}`` / ``{{key:fmt}}`` scalar placeholders; fail loud on unknown keys."""

    def repl(m: re.Match[str]) -> str:
        key, spec = m.group(1), m.group(2)
        if key not in flat:
            raise KeyError(f"manuscript placeholder {{{{{key}}}}} not in variables.json")
        return _fmt_number(flat[key], spec)

    resolved = _PLACEHOLDER.sub(repl, text)
    leftover = re.search(r"\{\{[^{}]*\}\}|<<[A-Z][A-Z0-9_]+>>|\{\{", resolved)
    if leftover:
        raise ValueError(f"unresolved manuscript placeholder remains: {leftover.group(0)}")
    return resolved


# ----------------------------------------------------------------------- captions


def _insert_captions(text: str, anchored_figures: set[int] | None = None) -> str:
    anchored = anchored_figures if anchored_figures is not None else set()

    def include_anchor(number: int) -> bool:
        if number in anchored:
            return False
        anchored.add(number)
        return True

    def token_repl(m: re.Match[str]) -> str:
        slug = m.group(1)
        number = _FIGURE_NUMBERS_BY_SLUG.get(slug)
        if number is None:
            raise KeyError(f"unknown figure slug in manuscript token: {slug}")
        return figure_block_markdown(number, include_anchor=include_anchor(number))

    def repl(m: re.Match[str]) -> str:
        n = int(m.group(1))
        if n not in FIGURE_CAPTIONS:
            return m.group(0)
        return figure_caption_markdown(n, include_anchor=include_anchor(n))

    text = _FIGURE_TOKEN_LINE.sub(token_repl, text)
    return _FIGURE_CAPTION_LINE.sub(repl, text)


def _link_figure_references_in_lines(text: str) -> str:
    linked_lines: list[str] = []
    for line in text.splitlines(keepends=True):
        stripped = line.lstrip()
        if (
            stripped.startswith('<span id="figure-')
            or stripped.startswith("*Figure ")
            or stripped.startswith("![")
        ):
            linked_lines.append(line)
        else:
            linked_lines.append(link_figure_references(line))
    return "".join(linked_lines)


# -------------------------------------------------------------------------- links


# The native reader lives directly under output/. The sidecar pages sit one level deeper.
_READER_FILES = {
    "../market_research_dossier.md": MANUSCRIPT_DIR.parent / "market_research_dossier.md",
    "_generated/variables.md": GENERATED / "variables.md",
}


def stage_reader_files(output: Path = OUT_DIR) -> None:
    """Keep the two local reading links usable without the original checkout."""
    target = output / "reading"
    target.mkdir(parents=True, exist_ok=True)
    for source in _READER_FILES.values():
        shutil.copyfile(source, target / source.name)


def _reader_links(text: str, *, template_edition: bool) -> str:
    if template_edition:
        # Use Pandoc attributes so the sidecar can validate the same caption targets.
        text = re.sub(r'<span id="(figure-\d+)"></span>', r"[]{#\1}", text)
    for link, source in _READER_FILES.items():
        text = text.replace(f"]({link})", f"](reading/{source.name})")

    # Bare URL text cannot wrap in the PDF. Pandoc emits a breakable URL for
    # an autolink. Keep existing Markdown destinations and link labels intact.
    return re.sub(r"(?<!\S)(https?://[^\s<>]+?)(?=[.,;:!?]?(?:\s|$))", r"<\1>", text)


def _rewrite_links(text: str) -> str:
    """Rewrite inter-section links to in-document anchors.

    ``[§N.M](NN_name.md)`` → ``[§N.M](#sec-NN-M)`` (subsection precision);
    ``[§N.M.K](NN_name.md)`` → ``[§N.M.K](#sec-NN-M-K)``;
    ``](NN_name.md)`` → ``](#sec-NN)``; ``](NN_name.md#frag)`` → ``](#frag)``.
    """
    # Subsection-precise links first (their text carries the §N.M target).
    text = _SUBSECTION_LINK.sub(
        lambda m: f"[§{m.group(1)}.{m.group(2)}](#sec-{m.group(3)}-{m.group(2).replace('.', '-')})",
        text,
    )

    def repl(m: re.Match[str]) -> str:
        frag = m.group(2)
        return f"](#{frag[1:]})" if frag else f"](#sec-{m.group(1)})"

    return _SECTION_LINK.sub(repl, text)


def _inject_section_id(text: str, stem: str) -> str:
    """Give the section's first H1 ``{#sec-NN}`` and each numbered subsection
    heading a matching ``{#sec-NN-M}`` id, so subsection cross-references
    resolve precisely."""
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
        fragment = mm.replace(".", "-")
        return f"{hashes} {m.group(2)}.{mm}{rest} {{#sec-{nn}-{fragment}}}"

    return _SUBSECTION_HEADING.sub(sub, text)


# ----------------------------------------------------------------------- assemble


_TEMPLATE_SECTIONS = {"00_abstract.md", "02_methods.md", "03_results.md", "04_discussion.md"}


def _ordered_sections(directory: Path = MANUSCRIPT_DIR) -> list[Path]:
    files = [p for p in directory.glob("*.md") if re.match(r"\d+_", p.name)]
    return sorted(files, key=lambda p: (int(p.name.split("_", 1)[0]), p.name))


def _section_sources(directory: Path) -> list[tuple[Path, str]]:
    """Check the declared order against the builder's inputs before assembly."""
    config = load_manuscript_config(directory / "config.yaml")
    sections = _ordered_sections(directory)
    names = [section.name for section in sections]
    templates = _TEMPLATE_SECTIONS.intersection(names)
    if templates:
        raise ValueError(f"unexpected manuscript template sections: {sorted(templates)}")
    if not names or config.get("files") != names:
        raise ValueError(f"manuscript files must match numbered sources in order: {names}")
    if config.get("abstract_source") != names[0]:
        raise ValueError("the first manuscript section must match abstract_source")

    root = directory.resolve()
    sources: list[tuple[Path, str]] = []
    for section in sections:
        path = section.resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError(f"missing or unsafe manuscript section: {section.name}")
        text = path.read_text(encoding="utf-8")
        if not text.strip():
            raise ValueError(f"empty manuscript section: {section.name}")
        sources.append((section, text))
    return sources


def _manuscript_config() -> dict[str, Any]:
    return load_manuscript_config(report_config_path(PROJECT_ROOT))


def paper_metadata() -> dict[str, str]:
    paper = _manuscript_config()["paper"]
    return {
        "title": paper["title"],
        "subtitle": paper.get("subtitle", ""),
        "version": str(paper.get("version", "")),
        "doi": str(paper.get("doi", "forthcoming")),
    }


def _author_metadata() -> list[dict[str, Any]]:
    return list(_manuscript_config().get("authors", []))


def _author_names() -> str:
    names = []
    for author in _author_metadata():
        marker = "*" if author.get("corresponding") else ""
        names.append(f"{author['name']}{marker}")
    return ", ".join(names)


def _author_affiliations() -> str:
    affiliations: list[str] = []
    for author in _author_metadata():
        for affiliation in author.get("affiliations", []):
            if affiliation not in affiliations:
                affiliations.append(str(affiliation))
    return "; ".join(affiliations)


def _markdown_link(label: str, url: str) -> str:
    return f"[{label}]({url})"


def _html_link(label: str, url: str) -> str:
    return f'<a href="{html_escape(url)}">{html_escape(label)}</a>'


def _orcid_url(orcid: str) -> str:
    return f"https://orcid.org/{orcid.strip()}"


def _doi_url(doi: str) -> str:
    value = doi.strip()
    if value.startswith(("http://", "https://")):
        return value
    if not value or value.lower() == "forthcoming":
        return "https://doi.org/"
    return f"https://doi.org/{value}"


def _repository_url() -> str:
    paper = _manuscript_config().get("paper", {})
    return str(paper.get("repository", "")).strip()


def _repository_label() -> str:
    url = _repository_url()
    return url.removeprefix("https://").removeprefix("http://").rstrip("/")


def _release_label() -> str:
    paper = _manuscript_config().get("paper", {})
    return str(paper.get("release", "")).strip()


def _corresponding_author_line() -> str:
    for author in _author_metadata():
        if author.get("corresponding"):
            return f"Corresponding author: {author['name']} <{author.get('email', '')}>"
    return ""


def _orcid_line() -> str:
    pairs = [
        f"{author['name']}: {author['orcid']}"
        for author in _author_metadata()
        if author.get("orcid")
    ]
    return "; ".join(pairs)


def _orcid_markdown_line() -> str:
    pairs = []
    for author in _author_metadata():
        orcid = str(author.get("orcid", "")).strip()
        if orcid:
            pairs.append(f"{author['name']}: {_markdown_link(orcid, _orcid_url(orcid))}")
    return "; ".join(pairs)


def _orcid_html_line() -> str:
    pairs = []
    for author in _author_metadata():
        orcid = str(author.get("orcid", "")).strip()
        if orcid:
            pairs.append(
                f"{html_escape(str(author['name']))}: {_html_link(orcid, _orcid_url(orcid))}"
            )
    return "; ".join(pairs)


def _orcid_tex_line() -> str:
    pairs = []
    for author in _author_metadata():
        orcid = str(author.get("orcid", "")).strip()
        if orcid:
            pairs.append(
                f"{_latex_escape(str(author['name']))}: {_latex_href(orcid, _orcid_url(orcid))}"
            )
    return "; ".join(pairs)


def _corresponding_author_markdown_line() -> str:
    for author in _author_metadata():
        if author.get("corresponding"):
            email = str(author.get("email", "")).strip()
            email_part = f" <{_markdown_link(email, f'mailto:{email}')}>"
            return f"Corresponding author: {author['name']}{email_part}"
    return ""


def _corresponding_author_html_line() -> str:
    for author in _author_metadata():
        if author.get("corresponding"):
            email = str(author.get("email", "")).strip()
            email_part = f" &lt;{_html_link(email, f'mailto:{email}')}&gt;" if email else ""
            return f"Corresponding author: {html_escape(str(author['name']))}{email_part}"
    return ""


def _corresponding_author_tex_line() -> str:
    for author in _author_metadata():
        if author.get("corresponding"):
            email = str(author.get("email", "")).strip()
            email_part = (
                rf" \textless{{}}{_latex_href(email, f'mailto:{email}')}\textgreater{{}}"
                if email
                else ""
            )
            return f"Corresponding author: {_latex_escape(str(author['name']))}{email_part}"
    return ""


def _cover_block() -> str:
    metadata = paper_metadata()
    lines = [
        f"# {metadata['title']}",
        "",
    ]
    if metadata["subtitle"]:
        lines.extend([f"**{metadata['subtitle']}**", ""])
    lines.extend(
        [
            f"**Authors:** {_author_names()}",
            "",
            f"**Affiliations:** {_author_affiliations()}",
            "",
            f"**ORCID:** {_orcid_markdown_line()}",
            "",
            f"**{_corresponding_author_markdown_line()}**",
            "",
            f"**DOI:** {_markdown_link(metadata['doi'], _doi_url(metadata['doi']))}",
            "",
            f"**Reproducibility package:** {_markdown_link(_repository_label(), _repository_url())}"
            + (f" ({_release_label()})" if _release_label() else ""),
            "",
        ]
    )
    lines.extend(
        [
            figure_image_markdown(COVER_FIGURE_ENTRY),
            "",
            "*Cover graphical abstract. Mixed-provenance synthesis of corpus scale, "
            "market range, provenance mix, and method coverage.*",
        ]
    )
    return "\n".join(lines)


def _heading_label(raw: str) -> str:
    label = re.sub(r"`([^`]+)`", r"\1", raw)
    label = label.replace("*", "")
    return " ".join(label.split())


def _anchor_for_heading(label: str, explicit_id: str | None) -> str:
    if explicit_id:
        return explicit_id
    slug = re.sub(r"[^a-z0-9 -]", "", label.lower())
    return re.sub(r"\s+", "-", slug).strip("-")


def _contents_block(body: str) -> str:
    lines = ["# Contents", ""]
    for line in body.splitlines():
        match = _HEADING_LINE.match(line)
        if match is None or match.group(1) != "#":
            continue
        label = _heading_label(match.group(2))
        anchor = _anchor_for_heading(label, match.group(3))
        lines.append(f"- [{label}](#{anchor})")
    return "\n".join(lines)


def _body_document(*, template_edition: bool = False) -> str:
    sources = _section_sources(MANUSCRIPT_DIR)
    raw_nested = json.loads(VARIABLES_JSON.read_text(encoding="utf-8"))
    flat = _load_variables()
    lof = GENERATED / "list_of_figures.md"
    parts: list[str] = []
    anchored_figures: set[int] = set()
    for i, (section, text) in enumerate(sources):
        text = _inject_section_id(text, section.stem)
        if template_edition:
            # Template supplies the display numbers. Keep anchored titles and
            # their source order so both editions resolve the same links.
            text = _MANUAL_HEADING_NUMBER.sub(r"\1", text)
        text = text.replace("../output/figures/", "figures/")
        text = _expand_tables(text, raw_nested)
        text = _insert_captions(text, anchored_figures)
        text = _rewrite_links(text)
        text = _link_figure_references_in_lines(text)
        parts.append(text)
        if i == 0 and lof.exists():
            parts.append(lof.read_text(encoding="utf-8"))
    combined = "\n\n\\newpage\n\n".join(parts) + "\n"
    return _reader_links(_substitute_vars(combined, flat), template_edition=template_edition)


def assemble(*, template_edition: bool = False) -> str:
    body = _body_document(template_edition=template_edition)
    parts = [_cover_block()]
    if not template_edition:
        parts.append(_contents_block(body))
    parts.append(body)
    combined = "\n\n\\newpage\n\n".join(parts) + "\n"
    if template_edition:
        # Both the staged manuscript and rendered web pages are one level
        # below the shared output/figures directory.
        return combined.replace("](figures/", "](../figures/")
    return combined


def _cover_html() -> str:
    metadata = paper_metadata()
    title = html_escape(metadata["title"])
    subtitle = html_escape(metadata["subtitle"])
    doi = metadata["doi"]
    return "\n".join(
        [
            '<section class="cover-page">',
            f"<h1>{title}</h1>",
            f'<p class="cover-subtitle">{subtitle}</p>',
            f'<p class="cover-authors">{html_escape(_author_names())}</p>',
            f'<p class="cover-affiliations">{html_escape(_author_affiliations())}</p>',
            f'<p class="cover-orcid">ORCID: {_orcid_html_line()}</p>',
            f'<p class="cover-corresponding">{_corresponding_author_html_line()}</p>',
            f'<p class="cover-doi">DOI: {_html_link(doi, _doi_url(metadata["doi"]))}</p>',
            f'<p class="cover-repository">Reproducibility package: '
            f"{_html_link(_repository_label(), _repository_url())}"
            + (f" ({html_escape(_release_label())})" if _release_label() else "")
            + "</p>",
            f'<img class="cover-abstract" src="figures/{COVER_FIGURE_ENTRY.filename}" '
            f'alt="{html_escape(COVER_FIGURE_ENTRY.alt_text)}">',
            '<p class="cover-caption">Cover graphical abstract. '
            "Mixed-provenance synthesis of corpus scale, "
            "evidence flow, market range, provenance mix, and decision surfaces.</p>",
            "</section>",
        ]
    )


def _pdf_safe_text(text: str) -> str:
    # A long inline code path can overflow the narrow space left by a preceding phrase.
    text = text.replace(
        "`docs/manuscript/_generated/variables.md`",
        r"\nolinkurl{docs/manuscript/_generated/variables.md}",
    )
    for bad, good in _PDF_GLYPHS.items():
        text = text.replace(bad, good)
    return text


def _latex_escape(text: str) -> str:
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(ch, ch) for ch in _pdf_safe_text(text))


def _latex_href(label: str, url: str) -> str:
    return rf"\href{{{_latex_escape(url)}}}{{{_latex_escape(label)}}}"


def _pdf_hypersetup() -> str:
    """PDF metadata and bookmark policy for the XeLaTeX build.

    Pandoc already emits an outline because ``--toc`` enables hyperref
    bookmarks. These fields add the missing document properties (author,
    subject, keywords) and make the outline open at depth two.
    """
    metadata = paper_metadata()
    authors = "; ".join(str(author.get("name", "")) for author in _author_metadata())
    keywords = ", ".join(str(keyword) for keyword in _manuscript_config().get("keywords", []))
    subject = (
        "EntoTech cross-sector analysis: sectors, tech tree, Fermi estimation, "
        "market projections, and business plans"
    )
    return (
        r"\hypersetup{"
        f"pdftitle={{{_latex_escape(metadata['title'])}}},"
        f"pdfauthor={{{_latex_escape(authors)}}},"
        f"pdfsubject={{{_latex_escape(subject)}}},"
        f"pdfkeywords={{{_latex_escape(keywords)}}},"
        "bookmarks=true,bookmarksnumbered=true,bookmarksopen=true,"
        "bookmarksopenlevel=2"
        r"}"
    )


def _cover_tex() -> str:
    metadata = paper_metadata()
    fields = [
        rf"{{\Large\bfseries {_latex_escape(metadata['title'])}\par}}",
        r"\vspace{0.5em}",
        rf"{{\large {_latex_escape(metadata['subtitle'])}\par}}",
        r"\vspace{1em}",
        rf"{{\normalsize {_latex_escape(_author_names())}\par}}",
        r"\vspace{0.25em}",
        rf"{{\small {_latex_escape(_author_affiliations())}\par}}",
        r"\vspace{0.25em}",
        rf"{{\small ORCID: {_orcid_tex_line()}\par}}",
        r"\vspace{0.25em}",
        rf"{{\small {_corresponding_author_tex_line()}\par}}",
        r"\vspace{0.25em}",
        rf"{{\small DOI: {_latex_href(metadata['doi'], _doi_url(metadata['doi']))}\par}}",
        rf"{{\small Reproducibility package: "
        rf"{_latex_href(_repository_label(), _repository_url())}"
        + (f" ({_latex_escape(_release_label())})" if _release_label() else "")
        + r"\par}",
    ]
    return "\n".join(
        [
            r"\begin{titlepage}",
            r"\thispagestyle{empty}",
            r"\begin{center}",
            *fields,
            r"\vspace{0.8em}",
            r"\makebox[\textwidth][c]{\includegraphics[width=1.12\textwidth,height=0.62\textheight,keepaspectratio]{figures/00_graphical_abstract.png}}",
            r"\vspace{0.6em}",
            r"{\small Cover graphical abstract. Mixed-provenance synthesis of corpus scale, "
            r"evidence flow, market range, provenance mix, and decision surfaces.\par}",
            r"\end{center}",
            r"\end{titlepage}",
        ]
    )


def _visual_abstracts_tex() -> str:
    """Four full-page visual abstracts, one per page, in registry page order.

    Each block starts with ``\newpage`` so the abstract pages follow the title page
    and precede the table of contents and body supplied by pandoc. A trailing
    ``\newpage`` ends the fourth block so pandoc's table of contents starts on a
    fresh page instead of the bottom of the last abstract page.
    """
    entries = sorted(VISUAL_ABSTRACT_ENTRIES, key=lambda entry: entry.page)
    total = len(entries)
    blocks: list[str] = []
    for index, entry in enumerate(entries, start=1):
        blocks.extend(
            [
                r"\newpage",
                r"\begin{center}",
                rf"{{\small Visual abstract {index} of {total}\par}}",
                r"\vspace{0.5em}",
                rf"{{\Large\bfseries {_latex_escape(entry.title)}\par}}",
                r"\vspace{1em}",
                rf"\includegraphics[width=\textwidth,height=0.78\textheight,keepaspectratio]"
                rf"{{abstracts/{entry.filename}}}",
                r"\vspace{0.75em}",
                rf"{{\small {_latex_escape(entry.caption)}\par}}",
                r"\end{center}",
            ]
        )
    # Five breaks total: one leading each of the four blocks plus this trailing one,
    # which keeps the table of contents off the tail of visual-abstract page 5.
    blocks.append(r"\newpage")
    return "\n".join(blocks)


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
  .cover-page { min-height: 95vh; display: flex; flex-direction: column; justify-content: center; }
  .cover-page h1 { font-size: 2.1em; margin-bottom: 0.35em; }
  .cover-subtitle { font-size: 1.15em; font-weight: 600; }
  .cover-authors, .cover-doi { font-weight: 700; }
  .cover-affiliations, .cover-orcid, .cover-corresponding { color: #333; }
  .cover-abstract { margin: 1.2em 0 0.6em; }
  .cover-caption { font-style: italic; color: #444; }
</style>
"""

_PDF_GLYPHS = {
    "≥": ">=", "≤": "<=", "⇔": " iff ", "↔": "<->", "∈": " in ",
    "∝": " prop. to ", "ᵢ": "i", "ⱼ": "j", "→": "->", "Σ": "sum ",
    "√": "sqrt", "²": "^2", "ρ": "rho", "σ": "sigma", "·": "-",
    "✅": "Yes", "❌": "No", "₀": "0", "₂": "2", "ₛ": "s",
}  # fmt: skip


def render() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    body_text = _body_document()
    combined = OUT_DIR / "manuscript.md"
    combined_text = "\n\n\\newpage\n\n".join(
        [_cover_block(), _contents_block(body_text), body_text]
    )
    combined.write_text(combined_text.rstrip() + "\n", encoding="utf-8")
    stage_reader_files(OUT_DIR)
    print(combined)

    if not shutil.which("pandoc"):
        print("pandoc not found — wrote combined markdown only", file=sys.stderr)
        return 0

    # --- HTML: compact, small-margin, red links -----------------------------------
    css_header = OUT_DIR / ".manuscript_style.html"
    css_header.write_text(_HTML_CSS, encoding="utf-8")
    html_cover = OUT_DIR / ".manuscript_cover.html"
    html_cover.write_text(_cover_html(), encoding="utf-8")
    html_body = OUT_DIR / ".manuscript_body.md"
    html_body.write_text(body_text, encoding="utf-8")
    html = OUT_DIR / "manuscript.html"
    rc = subprocess.run(
        [
            "pandoc", str(html_body), "-o", str(html),
            "--standalone", "--embed-resources", "--toc", "--toc-depth=2",
            "--metadata", f"pagetitle={paper_metadata()['title']}",
            "--metadata", f"title-meta={paper_metadata()['title']}",
            "--include-before-body", str(html_cover),
            "-H", str(css_header),
        ],
        cwd=OUT_DIR,
    ).returncode  # fmt: skip
    css_header.unlink(missing_ok=True)
    html_cover.unlink(missing_ok=True)
    html_body.unlink(missing_ok=True)
    html_ok = rc == 0
    if html_ok:
        print(html)
    else:
        print(f"HTML render failed (pandoc rc={rc}); markdown written", file=sys.stderr)

    # --- PDF: smaller font, much smaller margins, red hyperlinks -------------------
    pdf_ok = True
    engine = next((e for e in ("xelatex", "pdflatex", "tectonic") if shutil.which(e)), None)
    if engine:
        pdf = OUT_DIR / "manuscript.pdf"
        pdf_text = _pdf_safe_text(body_text)
        pdf_src = OUT_DIR / ".manuscript_pdf.md"
        pdf_src.write_text(pdf_text, encoding="utf-8")
        pdf_cover = OUT_DIR / ".manuscript_cover.tex"
        pdf_cover.write_text(_cover_tex() + "\n" + _visual_abstracts_tex(), encoding="utf-8")
        header_tex = (
            r"\usepackage{hyperref}"
            "\n"
            r"\setkeys{Gin}{width=\linewidth,keepaspectratio}"
            "\n" + _pdf_hypersetup()
        )
        rc = subprocess.run(
            [
                "pandoc", str(pdf_src), "-o", str(pdf),
                f"--pdf-engine={engine}", "--toc", "--toc-depth=2",
                "--metadata", f"title-meta={paper_metadata()['title']}",
                "--include-before-body", str(pdf_cover),
                "-V", "documentclass=extarticle",
                "-V", "fontsize=9pt",
                "-V", "geometry:margin=0.55in",
                "-V", f"header-includes={header_tex}",
                "-V", "colorlinks=true",
                "-V", "linkcolor=red",
                "-V", "urlcolor=red",
                "-V", "toccolor=red",
            ],
            cwd=OUT_DIR,
        ).returncode  # fmt: skip
        pdf_src.unlink(missing_ok=True)
        pdf_cover.unlink(missing_ok=True)
        pdf_ok = rc == 0
        if pdf_ok:
            print(pdf)
        else:
            print(f"PDF render failed (engine={engine}); HTML + markdown written", file=sys.stderr)
    else:
        print("no LaTeX engine — skipped PDF (HTML + markdown written)", file=sys.stderr)
    return 0 if html_ok and pdf_ok else 1
