"""Tests for the manuscript build orchestrator (assembly correctness; no pandoc)."""

import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from entotech import manuscript_build
from entotech.corpus import EntoTechCorpus
from entotech.manuscript_variables import build_variables
from entotech.visual_abstracts import VISUAL_ABSTRACT_ENTRIES


def _load_render_figures():
    scripts_dir = Path(__file__).resolve().parents[1] / "scripts"
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    spec = importlib.util.spec_from_file_location("_render_figs", scripts_dir / "render_figures.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["_render_figs"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_render_figures_layout_cleanup_uses_suffix_replacement_naming():
    """The stale-`.layout.json` cleanup must map a PNG to its sidecar by suffix
    replacement (``fig.png -> fig.layout.json``), matching how
    ``figures._save`` writes it via ``path.with_suffix(".layout.json")``.

    The previous implementation built ``f"{name}.layout.json"`` from a name that
    already ended in ``.png``, yielding ``fig.png.layout.json`` — which never matched
    a real sidecar, so the loop deleted *every* live readability sidecar each render.
    """
    mod = _load_render_figures()
    expected = {"01_sector_market_bar.png", "02_landscape_bubble.png"}
    layouts = mod.expected_layout_filenames(expected)
    assert layouts == {
        "01_sector_market_bar.layout.json",
        "02_landscape_bubble.layout.json",
    }
    # A live figure's sidecar is preserved; a retired figure's sidecar is not in the set.
    assert "01_sector_market_bar.layout.json" in layouts
    assert "03_tech_tree.layout.json" not in layouts


def test_render_figures_layout_cleanup_matches_finalize_figure_convention():
    """Expose the naming used by the real figure registry + sidecar writer so the
    cleanup set can never drift from how sidecars are actually written."""
    from entotech import figures

    mod = _load_render_figures()
    png_names = figures.expected_figure_filenames()
    written = {Path(name).with_suffix(".layout.json").name for name in png_names}
    assert mod.expected_layout_filenames(png_names) == written


def _load_build():
    return manuscript_build


def test_assemble_includes_all_sections_and_lof():
    mod = _load_build()
    combined = mod.assemble()
    assert "# Executive Summary — EntoTech Market, Capability, and Diligence Findings" in combined
    assert "# Contents" in combined
    assert "# 13. Glossary of Provenance, Market, Risk, and Biology Terms" in combined
    assert "# References and Source Ledger" in combined
    assert "# List of Figures" in combined
    assert "Premodern Insect Technologies Before the Market Category" in combined
    assert "Pre-1900 source date map" in combined
    assert "Pre-1900 source chronology" in combined
    assert (
        "[VARRO-DE-RUSTICA]"
        "(https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Varro/de_Re_Rustica/3%2A.html)"
    ) in combined
    assert "../output/figures/" not in combined
    assert "figures/01_sector_market_bar.png" in combined
    assert "\\newpage" in combined


def test_cover_block_includes_author_block_and_assigned_doi():
    mod = _load_build()
    cover = mod._cover_block()
    assert "**Authors:** Daniel Ari Friedman*, Tucker Chambers, Joel Dietz" in cover
    assert "**Affiliations:** Active Inference Institute; FractAI" in cover
    assert (
        "**ORCID:** Daniel Ari Friedman: "
        "[0000-0001-6232-9096](https://orcid.org/0000-0001-6232-9096); "
        "Joel Dietz: [0009-0007-4948-9192](https://orcid.org/0009-0007-4948-9192)"
    ) in cover
    assert (
        "**Corresponding author: Daniel Ari Friedman "
        "<[daniel@activeinference.institute](mailto:daniel@activeinference.institute)>**"
    ) in cover
    assert "**DOI:** [10.5281/zenodo.25130683](https://doi.org/10.5281/zenodo.25130683)" in cover
    assert (
        "**Reproducibility package:** "
        "[github.com/docxology/EntoTech](https://github.com/docxology/EntoTech) (v0.1.0)"
    ) in cover


def test_cover_metadata_links_are_rendered_for_html_and_pdf():
    mod = _load_build()
    html = mod._cover_html()
    tex = mod._cover_tex()
    assert 'href="https://orcid.org/0000-0001-6232-9096"' in html
    assert 'href="mailto:daniel@activeinference.institute"' in html
    assert '<a href="https://doi.org/10.5281/zenodo.25130683">10.5281/zenodo.25130683</a>' in html
    assert 'href="https://github.com/docxology/EntoTech"' in html
    assert (
        r"\href{https://orcid.org/0000-0001-6232-9096}"
        r"{0000-0001-6232-9096}"
    ) in tex
    assert (
        r"\href{mailto:daniel@activeinference.institute}"
        r"{daniel@activeinference.institute}"
    ) in tex
    assert r"\href{https://doi.org/10.5281/zenodo.25130683}{10.5281/zenodo.25130683}" in tex
    assert r"\href{https://github.com/docxology/EntoTech}{github.com/docxology/EntoTech}" in tex


def test_cover_captions_describe_mixed_provenance_without_panel_count():
    mod = _load_build()
    for caption in (mod._cover_block(), mod._cover_html(), mod._cover_tex()):
        assert "three-panel" not in caption.lower()
        assert "Mixed-provenance synthesis" in caption


def test_cover_tex_keeps_cover_image_after_caption_reword():
    mod = _load_build()
    tex = mod._cover_tex()
    assert "three-panel" not in tex.lower()
    assert r"\includegraphics" in tex
    assert "figures/00_graphical_abstract.png" in tex


def test_visual_abstracts_tex_emits_four_full_page_blocks_in_page_order():
    mod = _load_build()
    tex = mod._visual_abstracts_tex()
    entries = sorted(VISUAL_ABSTRACT_ENTRIES, key=lambda entry: entry.page)

    assert [entry.page for entry in entries] == [2, 3, 4, 5]
    assert tex.startswith("\\newpage")
    assert tex.count("\\newpage") == 5
    image_lines = [line for line in tex.splitlines() if "\\includegraphics" in line]
    assert len(image_lines) == 4
    assert all(
        "[width=\\textwidth,height=0.78\\textheight,keepaspectratio]" in line
        for line in image_lines
    )
    positions = [tex.index(f"abstracts/{entry.filename}") for entry in entries]
    assert positions == sorted(positions)
    assert tex.count("Visual abstract") == 4
    for index, entry in enumerate(entries, start=1):
        assert f"Visual abstract {index} of 4" in tex
        assert entry.title in tex

    # The fourth block must close with its own page break so pandoc's table of
    # contents starts on a fresh page (page 6) rather than the tail of page 5.
    assert tex.rstrip().endswith("\\newpage")
    trailer = tex.rsplit("\\end{center}", 1)[1].strip()
    assert trailer == "\\newpage"
    assert tex.rindex("\\newpage") > tex.rindex("\\end{center}")


def test_manual_contents_excludes_cover_and_keeps_single_top_level_entries():
    mod = _load_build()
    combined = mod.assemble()
    contents = combined.split("# Contents", 1)[1].split("\\newpage", 1)[0]
    assert "Entomology Technology (EntoTech)" not in contents
    assert contents.count("2. Methodology") == 1
    assert contents.count("4. Sector Deep Dives") == 1
    assert contents.count("7. Market Projections") == 1
    assert (
        "- [Executive Summary — EntoTech Market, Capability, and Diligence Findings](#sec-00)"
        in contents
    )


def test_body_document_has_no_duplicate_split_file_h1s_and_preserves_section_anchors():
    mod = _load_build()
    body = mod._body_document()
    h1s = [line for line in body.splitlines() if line.startswith("# ")]
    assert h1s[0].startswith("# Executive Summary")
    assert h1s[1].startswith("# List of Figures")
    assert body.count("{#sec-00}") == 1
    assert sum("2. Methodology" in line for line in h1s) == 1
    assert sum("4. Sector Deep Dives" in line for line in h1s) == 1
    assert sum("7. Market Projections" in line for line in h1s) == 1
    assert (
        "## Modeling Philosophy, Provenance, and Data Files "
        "{#sec-02-methodology-modeling-provenance-data}"
    ) in body
    assert "### 2.1 Provenance as the Honesty Spine {#sec-02-1}" in body
    assert "### 4.1 Insect-Based Animal Feed" in body
    assert "### 7.4 Aggregate Uncertainty (Corpus-Level Monte Carlo)" in body


def test_markdown_only_build_stages_companions(tmp_path: Path) -> None:
    """Use a real Python process with no Pandoc executable on its search path."""
    source = Path(manuscript_build.__file__).resolve().parents[1]
    script = """
from pathlib import Path
import sys
sys.path.insert(0, sys.argv[1])
from entotech import manuscript_build
manuscript_build.OUT_DIR = Path(sys.argv[2])
raise SystemExit(manuscript_build.render())
"""
    subprocess.run(
        [sys.executable, "-I", "-B", "-c", script, str(source), str(tmp_path)],
        cwd=tmp_path,
        env={**os.environ, "PATH": str(tmp_path)},
        check=True,
        timeout=60,
    )
    body = (tmp_path / "manuscript.md").read_text(encoding="utf-8")
    assert not (tmp_path / "manuscript.html").exists()
    for path in manuscript_build._READER_FILES.values():
        assert f"](reading/{path.name})" in body
        assert (tmp_path / "reading" / path.name).read_bytes() == path.read_bytes()


def test_reader_files_match_the_current_inputs(tmp_path: Path) -> None:
    manuscript_build.stage_reader_files(tmp_path)
    for source in manuscript_build._READER_FILES.values():
        assert (tmp_path / "reading" / source.name).read_bytes() == source.read_bytes()
    for directory in (tmp_path / "web", tmp_path / "pdf"):
        manuscript_build.stage_reader_files(directory)
        for source in manuscript_build._READER_FILES.values():
            assert (directory / "reading" / source.name).read_bytes() == source.read_bytes()
    for template in (False, True):
        body = manuscript_build.assemble(template_edition=template)
        for original, source in manuscript_build._READER_FILES.items():
            assert f"]({original})" not in body
            assert f"](reading/{source.name})" in body
        targets = re.findall(r"\{#(sec-[a-z0-9-]+)\}", body)
        assert len(targets) == len(set(targets))
        if template:
            captions = re.findall(r"\[\]\{#(figure-\d+)\}", body)
            assert len(captions) == len(set(captions))
            assert set(captions) == set(re.findall(r"\]\(#(figure-\d+)\)", body))


def test_bare_source_urls_are_breakable_and_existing_links_are_unchanged() -> None:
    url = "https://example.org/source?id=one&mode=two"
    text = f"See {url}. [Named]({url}) <{url}>"
    expected = f"See <{url}>. [Named]({url}) <{url}>"
    rendered = manuscript_build._reader_links(text, template_edition=False)
    assert rendered == expected
    assert manuscript_build._reader_links(rendered, template_edition=True) == expected


def test_template_assembly_keeps_exact_targets_and_uses_rendered_heading_numbers():
    native = manuscript_build.assemble()
    template = manuscript_build.assemble(template_edition=True)

    assert "# Contents" in native
    assert "# Contents" not in template
    assert "### 2.1 Provenance as the Honesty Spine {#sec-02-1}" in native
    assert "### Provenance as the Honesty Spine {#sec-02-1}" in template
    assert "### The Venture Set {#sec-08-1-1}" in template
    assert re.search(r"^## Market Size and Growth by Sector \(2024, ESTIMATE\)", template, re.M)
    assert "[how to read the provenance and models](#sec-01-5)" in template
    assert "[aggregate market projection](#sec-07-1)" in template
    assert "[references and source ledger](#sec-99)" in template

    assert "![](figures/01_sector_market_bar.png)" in native
    assert "![](../figures/01_sector_market_bar.png)" in template
    assert "](figures/" not in template

    for edition in (native, template):
        targets = set(re.findall(r"\{#(sec-[a-z0-9-]+)\}", edition))
        assert set(re.findall(r"\]\(#(sec-[a-z0-9-]+)\)", edition)) <= targets


def test_register_tables_expand_with_principle_and_source_rows():
    raw_nested = build_variables(EntoTechCorpus.load())
    out = manuscript_build._expand_tables(
        "{{table:biomimetics}}\n{{table:source_reconciliation}}", raw_nested
    )
    assert "Social-wasp comb cellular architecture" in out
    assert "KARSAI-PENZES-1993" in out
    assert "FEED-MARKET" in out
    assert "{{table:" not in out


def test_historical_source_tables_order_pre1900_citations_by_date():
    mod = _load_build()
    body = mod._body_document()
    assert "{{table:historical_sources}}" not in body
    assert "{{table:historical_source_eras}}" not in body
    assert "| Date band | Era | Sources | Citation-date reading |" in body
    assert "| Date | Citation | Historical function | EntoTech reading |" in body
    assert "Classical and late antique" in body
    assert "Nineteenth-century applied entomology" in body
    table = body.split("**Pre-1900 source chronology.**", 1)[1].split("## 1.2", 1)[0]
    ordered = [
        "[ARISTOTLE-HISTORIA-ANIMALIUM]",
        "[VARRO-DE-RUSTICA]",
        "[VIRGIL-GEORGICS-IV]",
        "[COLUMELLA-DE-RE-RUSTICA-IX]",
        "[DIOSCORIDES-DE-MATERIA-MEDICA]",
        "[PLINY-NATURAL-HISTORY-XI]",
        "[PALLADIUS-OPUS-AGRICULTURAE]",
        "[JIA-QIMIN-YAOSHU-544]",
        "[GEOPONICA-AGRICULTURAL-PURSUITS]",
        "[IBN-AL-AWWAM-KITAB-AL-FILAHA]",
        "[ALDROVANDI-DE-INSECTIS-1602]",
        "[SONG-TIANGONG-KAIWU-1637]",
        "[HOOKE-MICROGRAPHIA-1665]",
        "[REDI-GENERATION-INSECTS-1668]",
        "[MALPIGHI-BOMBYCE-1669]",
        "[MERIAN-RAUPEN-1679]",
        "[SWAMMERDAM-HISTORIA-INSECTORUM-1685]",
        "[SOUTHALL-TREATISE-BUGGS-1730]",
        "[REAUMUR-MEMOIRES-INSECTES-1734]",
        "[LINNAEUS-SYSTEMA-NATURAE-1758]",
        "[HUBER-NOUVELLES-OBSERVATIONS-ABEILLES-1792]",
        "[KIRBY-SPENCE-INTRO-ENTOMOLOGY-1816]",
        "[KOLLAR-INSECTS-INJURIOUS-1840]",
        "[HARRIS-MASSACHUSETTS-INSECTS-1841]",
        "[LANGSTROTH-HIVE-HONEY-BEE-1853]",
        "[CURTIS-FARM-INSECTS-1860]",
        "[PASTEUR-VERS-A-SOIE-1870]",
        "[MANSON-FILARIA-MOSQUITO-1878]",
        "[US-ENTOMOLOGICAL-COMMISSION-LOCUST-1878]",
        "[ORMEROD-MANUAL-INJURIOUS-INSECTS-1881]",
        "[FINLAY-MOSQUITO-YELLOW-FEVER-1881]",
        "[DZIERZON-RATIONAL-BEEKEEPING-1882]",
        "[TASCHENBERG-SCHADEN-NUTZEN-1882]",
        "[HOLT-WHY-NOT-EAT-INSECTS-1885]",
        "[RILEY-KOEBELE-VEDALIA-1888]",
        "[SMITH-ECONOMIC-ENTOMOLOGY-1896]",
        "[ROSS-MALARIAL-MOSQUITOES-BMJ-1897]",
    ]
    positions = [table.index(key) for key in ordered]
    assert positions == sorted(positions)
    assert "| c. 350 BCE | [ARISTOTLE-HISTORIA-ANIMALIUM](" in table
    assert "| c. 37 BCE | [VARRO-DE-RUSTICA](" in table
    assert "| c. 70 | [DIOSCORIDES-DE-MATERIA-MEDICA](" in table
    assert "| c. 400 | [PALLADIUS-OPUS-AGRICULTURAE](" in table
    assert "| c. 1180 | [IBN-AL-AWWAM-KITAB-AL-FILAHA](" in table
    assert "| 1730 | [SOUTHALL-TREATISE-BUGGS-1730](" in table
    assert "| 1758 | [LINNAEUS-SYSTEMA-NATURAE-1758](" in table
    assert "| 1816 | [KIRBY-SPENCE-INTRO-ENTOMOLOGY-1816](" in table
    assert "| 1841 | [HARRIS-MASSACHUSETTS-INSECTS-1841](" in table
    assert "| 1792 | [HUBER-NOUVELLES-OBSERVATIONS-ABEILLES-1792](" in table
    assert "| 1881 | [FINLAY-MOSQUITO-YELLOW-FEVER-1881](" in table
    assert "| 1882 | [DZIERZON-RATIONAL-BEEKEEPING-1882](" in table
    assert "| 1882 | [TASCHENBERG-SCHADEN-NUTZEN-1882](" in table
    assert "| 1885 | [HOLT-WHY-NOT-EAT-INSECTS-1885](" in table
    assert "| 1878 | [MANSON-FILARIA-MOSQUITO-1878](" in table
    assert "| 1897 | [ROSS-MALARIAL-MOSQUITOES-BMJ-1897](" in table


def test_ordered_sections_are_numeric_sorted():
    mod = _load_build()
    files = mod._ordered_sections()
    prefixes = [int(p.name.split("_", 1)[0]) for p in files]
    assert prefixes == sorted(prefixes)
    assert prefixes[0] == 0  # executive summary first
    assert files[0].name == "00_executive_summary.md"
    assert files[-1].name == "99_references.md"
    assert [path.name for path in files] == mod._manuscript_config()["files"]


def _write_manifest(directory: Path, names: list[str]) -> None:
    config = {"abstract_source": "00_executive_summary.md", "files": names}
    (directory / "config.yaml").write_text(yaml.safe_dump(config), encoding="utf-8")


@pytest.mark.parametrize(
    "names",
    [
        [],
        ["00_executive_summary.md"],
        ["09_risk.md", "00_executive_summary.md"],
        ["00_executive_summary.md", "09_risk.md", "09_risk.md"],
        ["00_executive_summary.md", "09_risk.md", "99_missing.md"],
        ["00_executive_summary.md", "../09_risk.md"],
    ],
)
def test_declared_sections_must_match_all_numbered_sources_in_order(tmp_path, names):
    for name in ["00_executive_summary.md", "09_risk.md"]:
        (tmp_path / name).write_text("# A real section", encoding="utf-8")
    _write_manifest(tmp_path, names)
    with pytest.raises(ValueError, match="numbered sources in order"):
        manuscript_build._section_sources(tmp_path)


@pytest.mark.parametrize(
    "name", ["00_abstract.md", "02_methods.md", "03_results.md", "04_discussion.md"]
)
def test_template_sections_fail_even_if_added_to_manifest(tmp_path, name):
    names = sorted(["00_executive_summary.md", name])
    _write_manifest(tmp_path, names)
    for section in names:
        (tmp_path / section).write_text("# Nonempty", encoding="utf-8")
    with pytest.raises(ValueError, match="template sections"):
        manuscript_build._section_sources(tmp_path)


def test_section_validation_checks_real_paths_and_nonblank_content(tmp_path):
    directory = tmp_path / "manuscript"
    directory.mkdir()
    first = directory / "00_executive_summary.md"
    last = directory / "09_risk.md"
    _write_manifest(directory, [first.name, last.name])
    first.write_text("# Summary", encoding="utf-8")
    last.write_text("   \n", encoding="utf-8")
    with pytest.raises(ValueError, match="empty manuscript section: 09_risk.md"):
        manuscript_build._section_sources(directory)
    outside = tmp_path / last.name
    last.rename(outside)
    outside.write_text("# Outside", encoding="utf-8")
    last.symlink_to(outside)
    with pytest.raises(ValueError, match="unsafe manuscript section"):
        manuscript_build._section_sources(directory)


def test_only_resolvable_manuscript_tokens_are_accepted():
    nested_tex = "$x^{n_{i}}$"
    assert manuscript_build._substitute_vars(nested_tex, {}) == nested_tex
    assert manuscript_build._substitute_vars("{{known:.1f}}", {"known": 2}) == "2.0"
    with pytest.raises(KeyError, match="unknown"):
        manuscript_build._substitute_vars("{{unknown}}", {})
    for token in ("{{not-a-key}}", "<<RESULT>>", "{{unfinished", "{{}}"):
        with pytest.raises(ValueError, match="unresolved manuscript placeholder"):
            manuscript_build._substitute_vars(token, {})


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


def test_figure_tokens_expand_to_canonical_linkable_blocks():
    mod = _load_build()
    out = mod._insert_captions("{{figure:sector_market_bar}}\n")
    assert '![](figures/01_sector_market_bar.png){alt="' in out
    assert '<span id="figure-01"></span>' in out
    assert "*Figure 1." in out
    assert "[Fig 6](#figure-06)" in out


def test_repeated_figure_tokens_only_anchor_first_occurrence():
    mod = _load_build()
    src = "{{figure:sector_market_bar}}\n\n{{figure:sector_market_bar}}\n"
    out = mod._insert_captions(src)
    assert out.count('id="figure-01"') == 1
    assert out.count('![](figures/01_sector_market_bar.png){alt="') == 2


def test_prose_figure_references_are_hyperlinked():
    mod = _load_build()
    src = "See Figure 18, Fig 24, and Figs 12 and 31.\n*Figure 18. caption.*\n"
    out = mod._link_figure_references_in_lines(src)
    assert "[Figure 18](#figure-18)" in out
    assert "[Fig 24](#figure-24)" in out
    assert "Figs [12](#figure-12) and [31](#figure-31)" in out
    assert "*Figure 18. caption.*" in out


def test_image_alt_text_figure_references_are_not_rewritten():
    # Regression: prose linking once rewrote "Figure N" inside ``{alt="..."}``,
    # injecting Markdown link syntax into an HTML attribute.
    mod = _load_build()
    image = '![](figures/01_sector_market_bar.png){alt="EntoTech Figure 1: market"}\n'
    out = mod._link_figure_references_in_lines(image + "See Figure 1 and Figure 2.\n")
    assert image in out
    assert "[Figure 1](#figure-01)" in out
    assert "[Figure 2](#figure-02)" in out
    assert 'alt="EntoTech [Figure 1]' not in out


def test_three_level_subsection_links_resolve_to_nested_anchor():
    # Regression: ``_SUBSECTION_LINK`` only matched §N.M, so §N.M.K fell through to
    # the section-level rewrite and pointed at #sec-NN instead of #sec-NN-M-K.
    mod = _load_build()
    linked = mod._rewrite_links("[§9.2.1](09_risk_and_diligence.md)\n")
    assert linked == "[§9.2.1](#sec-09-2-1)\n"
    anchor = mod._inject_section_id(
        "## 9.2.1 Evidence freshness and source-quality audit\n",
        "09_risk_and_diligence",
    )
    assert "{#sec-09-2-1}" in anchor
    # Two-level refs keep their existing target mapping.
    assert mod._rewrite_links("[§9.2](09_risk_and_diligence.md)\n") == ("[§9.2](#sec-09-2)\n")


def test_authored_manuscript_uses_registry_figure_tokens():
    mod = _load_build()
    offenders: list[str] = []
    for path in mod.MANUSCRIPT_DIR.glob("[0-9][0-9]_*.md"):
        text = path.read_text(encoding="utf-8")
        if (
            "../output/figures/" in text
            or mod._FIGURE_CAPTION_LINE.search(text)
            or mod.re.search(r"\{\{figure:\d", text)
        ):
            offenders.append(path.name)
    assert offenders == []


def test_assembled_figure_anchors_resolve_once():
    mod = _load_build()
    body = mod._body_document()
    missing = [number for number in mod.FIGURE_CAPTIONS if f'id="figure-{number:02d}"' not in body]
    duplicated = [
        number for number in mod.FIGURE_CAPTIONS if body.count(f'id="figure-{number:02d}"') > 1
    ]
    assert missing == []
    assert duplicated == []


def test_assembled_figure_references_are_hyperlinked():
    mod = _load_build()
    plain_reference = mod.re.compile(r"(?<!\[)\b(Figures?|Figs?)\.?\s+\d+")
    offenders: list[str] = []
    for line_number, line in enumerate(mod.assemble().splitlines(), 1):
        stripped = line.lstrip()
        if stripped.startswith(("*Figure ", "![")):
            continue
        if plain_reference.search(line):
            offenders.append(f"{line_number}: {line}")
    assert offenders == []


def _stub_pandoc(monkeypatch, tmp_path, which):
    mod = _load_build()
    monkeypatch.setattr(mod, "OUT_DIR", tmp_path / "output")
    monkeypatch.setattr(mod.shutil, "which", which)
    return mod


def test_render_returns_nonzero_when_html_pandoc_fails(monkeypatch, tmp_path):
    mod = _stub_pandoc(
        monkeypatch,
        tmp_path,
        lambda name: "/usr/bin/pandoc" if name == "pandoc" else None,
    )
    calls: list[list[str]] = []

    def fake_run(args, **kwargs):
        calls.append(args)
        return subprocess.CompletedProcess(args, 1)

    monkeypatch.setattr(mod.subprocess, "run", fake_run)
    assert mod.render() != 0
    assert len(calls) == 1


def test_render_returns_nonzero_when_pdf_pandoc_fails(monkeypatch, tmp_path):
    mod = _stub_pandoc(monkeypatch, tmp_path, lambda name: f"/usr/bin/{name}")
    returncodes = iter([0, 1])
    calls: list[list[str]] = []

    def fake_run(args, **kwargs):
        calls.append(args)
        return subprocess.CompletedProcess(args, next(returncodes))

    monkeypatch.setattr(mod.subprocess, "run", fake_run)
    assert mod.render() != 0
    assert len(calls) == 2


def test_render_returns_zero_when_available_conversions_succeed(monkeypatch, tmp_path):
    mod = _stub_pandoc(
        monkeypatch,
        tmp_path,
        lambda name: "/usr/bin/pandoc" if name == "pandoc" else None,
    )

    def fake_run(args, **kwargs):
        return subprocess.CompletedProcess(args, 0)

    monkeypatch.setattr(mod.subprocess, "run", fake_run)
    assert mod.render() == 0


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
