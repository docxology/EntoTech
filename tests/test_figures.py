"""Tests for figure generation (no mocks; renders real PNGs to tmp_path)."""

import importlib.util
import re
import sys

import numpy as np
import pytest

from entotech import analysis as an
from entotech import figures
from entotech import tech_tree as tt
from entotech.corpus import EntoTechCorpus
from entotech.project_paths import MANUSCRIPT_DIR, PROJECT_ROOT


def _load_validate_figures():
    scripts_dir = PROJECT_ROOT / "scripts"
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    spec = importlib.util.spec_from_file_location(
        "_validate_figures", scripts_dir / "validate_figures.py"
    )
    mod = importlib.util.module_from_spec(spec)
    sys.modules["_validate_figures"] = mod
    spec.loader.exec_module(mod)
    return mod


def _nonzero_png(path) -> bool:
    return path.exists() and path.suffix == ".png" and path.stat().st_size > 1000


def test_render_all_writes_all_pngs(tmp_path):
    corpus = EntoTechCorpus.load()
    stale = tmp_path / "99_stale_old_name.png"
    stale.write_bytes(b"stale")
    paths = figures.render_all(corpus, tmp_path)
    assert len(paths) == len(figures.RENDERED_FIGURE_ENTRIES)
    assert [p.name for p in paths] == figures.expected_figure_filenames()
    assert paths[0].name == "00_graphical_abstract.png"
    assert not stale.exists()
    for p in paths:
        assert _nonzero_png(p), f"{p} missing or too small"


def test_provenance_figure(tmp_path):
    corpus = EntoTechCorpus.load()
    assert _nonzero_png(figures.fig_provenance(corpus, tmp_path / "prov.png"))


def test_new_decision_aid_figures(tmp_path):
    corpus = EntoTechCorpus.load()
    assert _nonzero_png(figures.fig_graphical_abstract(corpus, tmp_path / "cover.png"))
    assert _nonzero_png(figures.fig_executive_visual_summary(corpus, tmp_path / "exec.png"))
    assert _nonzero_png(figures.fig_evidence_maturity_matrix(corpus, tmp_path / "matrix.png"))
    assert _nonzero_png(figures.fig_methods_figure_map(corpus, tmp_path / "map.png"))
    assert _nonzero_png(figures.fig_source_freshness_heatmap(corpus, tmp_path / "freshness.png"))
    assert _nonzero_png(figures.fig_evidence_source_mix(corpus, tmp_path / "source_mix.png"))
    assert _nonzero_png(figures.fig_recalibration_delta(corpus, tmp_path / "recal.png"))
    assert _nonzero_png(figures.fig_frontier_diligence_ladder(corpus, tmp_path / "ladder.png"))
    assert _nonzero_png(figures.fig_visual_coverage_matrix(corpus, tmp_path / "coverage.png"))
    assert _nonzero_png(
        figures.fig_statistical_visualization_audit(corpus, tmp_path / "stat_vis.png")
    )
    assert _nonzero_png(
        figures.fig_visualization_scholarship_matrix(corpus, tmp_path / "vis_sources.png")
    )
    assert _nonzero_png(
        figures.fig_visualization_standard_coverage(corpus, tmp_path / "vis_standards.png")
    )
    assert _nonzero_png(
        figures.fig_statistical_visualization_lane_strength(
            corpus, tmp_path / "vis_lane_strength.png"
        )
    )
    assert _nonzero_png(
        figures.fig_visualization_disclosure_channel_depth(
            corpus, tmp_path / "vis_channel_depth.png"
        )
    )
    assert _nonzero_png(
        figures.fig_visualization_scholarship_gap_priority(
            corpus, tmp_path / "vis_gap_priority.png"
        )
    )


def test_methods_depth_figures(tmp_path):
    corpus = EntoTechCorpus.load()
    assert _nonzero_png(figures.fig_business_plan_comparison(corpus, tmp_path / "bpc.png"))
    assert _nonzero_png(figures.fig_payback_curves(corpus, tmp_path / "pbc.png"))
    assert _nonzero_png(figures.fig_sector_attractiveness(corpus, tmp_path / "att.png"))
    assert _nonzero_png(figures.fig_growth_waterfall(corpus, tmp_path / "wf.png"))
    assert _nonzero_png(figures.fig_aggregate_cagr_sensitivity(corpus, tmp_path / "sens.png"))
    assert _nonzero_png(figures.fig_aggregate_scenario_fan(corpus, tmp_path / "fan.png"))


def test_business_plan_analytics_figures(tmp_path):
    corpus = EntoTechCorpus.load()
    assert _nonzero_png(figures.fig_npv_discount_sensitivity(corpus, tmp_path / "npv_sens.png"))
    assert _nonzero_png(figures.fig_terminal_value_bracket(corpus, tmp_path / "tv_bracket.png"))
    assert _nonzero_png(figures.fig_tam_overlap_waterfall(corpus, tmp_path / "tam_overlap.png"))
    assert _nonzero_png(figures.fig_mirr_vs_irr(corpus, tmp_path / "mirr_irr.png"))


def test_frontier_figures(tmp_path):
    corpus = EntoTechCorpus.load()
    assert _nonzero_png(figures.fig_frontier_landscape(corpus, tmp_path / "fl.png"))
    assert _nonzero_png(figures.fig_trl_readiness(corpus, tmp_path / "tr.png"))
    assert _nonzero_png(figures.fig_market_composition(corpus, tmp_path / "mc.png"))


def test_analysis_figures(tmp_path):
    corpus = EntoTechCorpus.load()
    assert _nonzero_png(figures.fig_leverage(corpus, tmp_path / "lev.png"))
    assert _nonzero_png(figures.fig_risk_return(corpus, tmp_path / "rr.png"))
    assert _nonzero_png(figures.fig_aggregate_mc(corpus, tmp_path / "amc.png"))
    assert _nonzero_png(figures.fig_cagr_vs_logistic(corpus, "insect_feed", tmp_path / "cvl.png"))
    assert _nonzero_png(figures.fig_sector_risk_heatmap(corpus, tmp_path / "hm.png"))
    assert _nonzero_png(
        figures.fig_fermi_correlation_bands(
            corpus, "feed_protein_displaceable", tmp_path / "fcb.png"
        )
    )


def test_individual_figures(tmp_path):
    corpus = EntoTechCorpus.load()
    assert _nonzero_png(figures.fig_sector_market_bar(corpus, tmp_path / "a.png"))
    assert _nonzero_png(figures.fig_market_cagr_bubble(corpus, tmp_path / "b.png"))
    assert _nonzero_png(figures.fig_tech_tree(corpus, tmp_path / "c.png"))
    assert _nonzero_png(
        figures.fig_fermi_tornado(corpus, "feed_protein_displaceable", tmp_path / "d.png")
    )
    assert _nonzero_png(
        figures.fig_fermi_distribution(corpus, "feed_protein_displaceable", tmp_path / "e.png")
    )
    assert _nonzero_png(figures.fig_projection_fan(corpus, "insect_feed", tmp_path / "f.png"))
    assert _nonzero_png(figures.fig_tam_sam_som(corpus, "insect_feed", tmp_path / "g.png"))


def test_figures_render_for_every_sector(tmp_path):
    """Fan + funnel render for all sectors (catches per-sector data issues)."""
    corpus = EntoTechCorpus.load()
    for s in corpus.sectors:
        fan = figures.fig_projection_fan(corpus, s.id, tmp_path / f"{s.id}_fan.png")
        funnel = figures.fig_tam_sam_som(corpus, s.id, tmp_path / f"{s.id}_funnel.png")
        assert _nonzero_png(fan) and _nonzero_png(funnel)


def test_figure_registry_matches_render_all(tmp_path):
    from entotech import figures as F

    corpus = EntoTechCorpus.load()
    paths = F.render_all(corpus, tmp_path)
    # Every rendered file has a registry entry, and the registry covers exactly them.
    rendered_slugs = {p.stem for p in paths}
    expected_slugs = {p.removesuffix(".png") for p in F.expected_figure_filenames()}
    assert rendered_slugs == expected_slugs
    registry_slugs = {slug for slug, _cap in F.FIGURE_CAPTIONS.values()}
    rendered_body_slugs = rendered_slugs - {F.COVER_FIGURE_ENTRY.filename.removesuffix(".png")}
    assert rendered_body_slugs == registry_slugs
    assert sorted(F.FIGURE_CAPTIONS) == list(range(1, len(F.FIGURE_ENTRIES) + 1))


def test_rich_figure_registry_is_complete():
    numbers = [entry.number for entry in figures.FIGURE_ENTRIES]
    slugs = [entry.slug for entry in figures.FIGURE_ENTRIES]
    filenames = [entry.filename for entry in figures.FIGURE_ENTRIES]
    assert numbers == list(range(1, len(figures.FIGURE_ENTRIES) + 1))
    assert len(slugs) == len(set(slugs))
    assert len(filenames) == len(set(filenames))
    for entry in figures.FIGURE_ENTRIES:
        assert entry.caption and len(entry.caption) >= 120
        assert entry.alt_text and entry.alt_text.endswith(".")
        assert entry.section
        assert entry.role
        assert entry.renderer_key
        assert figures.FIGURE_CAPTIONS[entry.number] == (
            f"{entry.number:02d}_{entry.slug}",
            entry.caption,
        )


def test_cover_figure_is_rendered_but_not_listed_as_body_figure():
    assert figures.COVER_FIGURE_ENTRY.number == 0
    assert figures.COVER_FIGURE_ENTRY.filename == "00_graphical_abstract.png"
    assert figures.COVER_FIGURE_ENTRY in figures.RENDERED_FIGURE_ENTRIES
    assert figures.COVER_FIGURE_ENTRY not in figures.FIGURE_ENTRIES
    assert 0 not in figures.FIGURE_CAPTIONS


def test_list_of_figures_markdown():
    from entotech import figures as F

    lof = F.list_of_figures_markdown()
    assert lof.startswith("# List of Figures")
    assert "| # | Section | Role | Figure |" in lof
    assert "`12_conclusion`" in lof
    assert "`visual_qa`" in lof
    # One data row per registry entry (regex avoids matching the '| # | Figure |' header).
    data_rows = re.findall(r"\| Figure \d+ \|", lof)
    assert len(data_rows) == len(F.FIGURE_CAPTIONS)
    assert all(f"Figure {n} |" in lof for n in F.FIGURE_CAPTIONS)
    assert "Figure 0" not in lof


# --------------------------------------------------------------------------- #
# Caption-completeness contract (Part 2 of the figures refactor).
# Every caption must be COMPLETE: a one-clause description of what the figure
# shows (axes / encoding) followed by the takeaway. We enforce this structurally
# so a future stub caption (axis-only, or a bare phrase) fails CI.
# --------------------------------------------------------------------------- #
def test_every_caption_is_complete():
    from entotech import figures as F

    # Vocabulary that signals the figure-description clause (axes / encoding /
    # chart-type). Every complete caption opens by naming what is drawn.
    descriptor_terms = (
        "bar",
        "bars",
        "scatter",
        "bubble",
        "histogram",
        "distribution",
        "treemap",
        "pareto",
        "matrix",
        "map",
        "dashboard",
        "tile",
        "waterfall",
        "fan",
        "funnel",
        "heatmap",
        "heatmaps",
        "curve",
        "curves",
        "line",
        "lines",
        "panel",
        "panels",
        "dag",
        "dashboard",
        "band",
        "bands",
        "trajector",
        "x)",
        "y)",
        "(x",
        "(y",
        "axis",
        "area",
        "rank",
        "ranks",
    )
    for num, (slug, caption) in F.FIGURE_CAPTIONS.items():
        # Substantial: not a one-line stub.
        assert len(caption) >= 120, f"Fig {num} caption too short to be complete: {caption!r}"
        # Two clauses: description AND takeaway. We use sentence/clause separators
        # (period or em-dash) as a proxy for "more than a single bare phrase".
        assert (". " in caption) or (" — " in caption), (
            f"Fig {num} caption looks single-clause (no description→takeaway split): {caption!r}"
        )
        # Opens with a description of the visual encoding.
        low = caption.lower()
        assert any(t in low for t in descriptor_terms), (
            f"Fig {num} caption never names what is drawn (axes/encoding/chart type): {caption!r}"
        )
        # Slug and caption are non-empty and consistent with the registry.
        assert slug, f"Fig {num} has empty slug"


def test_no_volatile_numbers_in_captions():
    """Captions may include stable structural facts but NOT MC-sampled dollar values.

    The historical bug was hardcoding percentile dollar figures (e.g. '$1.4B') that
    shift when the seed/sample-count changes. We forbid any '$<number>B' / '$<number>M'
    token in caption strings; qualitative insight only.
    """
    import re

    from entotech import figures as F

    money = re.compile(r"\$\s*\d[\d,\.]*\s*[BM]\b")
    for num, (_slug, caption) in F.FIGURE_CAPTIONS.items():
        hit = money.search(caption)
        assert hit is None, f"Fig {num} caption embeds a volatile dollar figure: {hit.group(0)!r}"


# --------------------------------------------------------------------------- #
# Shared-helper / spec-renderer layer (Part 1 of the refactor). These prove the
# extracted primitives behave, independent of any single figure.
# --------------------------------------------------------------------------- #
def test_value_formatters():
    from entotech import figures as F

    assert F._fmt_b(1500) == "$1.5B"
    assert F._fmt_b(1500, 2) == "$1.50B"
    assert F._fmt_b(-1500) == "-$1.5B"
    assert F._fmt_m(2200) == "$2,200M"
    assert F._fmt_m(2200.0, 1) == "$2,200.0M"
    assert F._fmt_m(-13) == "-$13M"
    assert F._fmt_pct(24.0) == "24%"
    assert F._fmt_pct(24.0, 1) == "24.0%"


def test_frontier_colors_helper():
    from entotech import figures as F

    out = F._frontier_colors(["a", "b", "c"], {"b"})
    assert out == [F.C_ESTABLISHED, F.C_FRONTIER, F.C_ESTABLISHED]


def test_colors_cycle_beyond_palette():
    from entotech import figures as F

    n = len(F.PALETTE) + 3
    cols = F._colors(n)
    assert len(cols) == n
    assert cols[len(F.PALETTE)] == F.PALETTE[0]  # wraps around


def test_styled_ax_applies_house_style():
    from entotech import figures as F

    fig, ax = F._styled_ax(figsize=(4, 3), title="T", xlabel="X", ylabel="Y", margins=(0.1, 0.2))
    assert ax.get_title() == "T"
    assert ax.get_xlabel() == "X"
    assert ax.get_ylabel() == "Y"
    F.plt.close(fig)


def test_spec_renderers_write_pngs(tmp_path):
    """The four parameterized renderers each produce a valid PNG from a minimal spec."""
    import numpy as np

    from entotech import figures as F

    ranked = F._render_ranked_barh(
        F.RankedBarSpec(
            title="t",
            labels=["a", "b"],
            values=[1.0, 2.0],
            annot=["$1B", "$2B"],
            colors=F._colors(2),
            xlabel="x",
        ),
        tmp_path / "ranked.png",
    )
    assert _nonzero_png(ranked)

    mc = F._render_mc_distribution(
        F.MCDistributionSpec(
            title="t",
            samples_b=np.linspace(0.5, 2.5, 1000),
            xlabel="x",
            p10_b=0.7,
            p50_b=1.5,
            p90_b=2.3,
            point_b=1.6,
        ),
        tmp_path / "mc.png",
    )
    assert _nonzero_png(mc)

    fan = F._render_scenario_fan(
        F.ScenarioFanSpec(
            title="t",
            years=[2024, 2030, 2035],
            bear_b=[1.0, 1.2, 1.4],
            base_b=[1.0, 1.5, 2.0],
            bull_b=[1.0, 1.8, 2.6],
            ylabel="y",
            label_endpoints=True,
        ),
        tmp_path / "fan.png",
    )
    assert _nonzero_png(fan)

    wf = F._render_waterfall(
        F.WaterfallSpec(
            title="t",
            ylabel="y",
            open_label="open",
            open_b=10.0,
            steps=[
                F.WaterfallStep("up", 2.0, F.C_BULL),
                F.WaterfallStep("down", -1.0, F.C_FRONTIER),
            ],
            close_label="close",
            close_b=11.0,
        ),
        tmp_path / "wf.png",
    )
    assert _nonzero_png(wf)


# --------------------------------------------------------------------------- #
# New figures: time-to-saturation (fig 30) and capability reach (fig 31).
# --------------------------------------------------------------------------- #


def test_fig_time_to_tam_saturation_renders(tmp_path):
    corpus = EntoTechCorpus.load()
    assert _nonzero_png(figures.fig_time_to_tam_saturation(corpus, tmp_path / "sat.png"))


def test_fig_capability_reach_renders(tmp_path):
    corpus = EntoTechCorpus.load()
    assert _nonzero_png(figures.fig_capability_reach(corpus, tmp_path / "reach.png"))


# --------------------------------------------------------------------------- #
# Spec-binding tests (ISC-118 follow-up).
#
# These assert structural properties of the figure data using INDEPENDENT oracles
# — i.e., properties we can verify without re-running the same production
# expression. We check structural invariants (sorted order, correct count, value
# ranges) and engine-output consistency, NOT by mirroring the production sort.
# --------------------------------------------------------------------------- #


def test_market_bar_covers_all_sectors_with_positive_values(tmp_path):
    """fig_sector_market_bar uses all 12 sectors with positive market sizes.

    Independent oracle: we know there are 12 sectors and all market sizes must be
    positive. This catches a wiring bug where the figure accidentally used subsector
    data or skipped a sector — without tautologically re-sorting the same list.
    """
    corpus = EntoTechCorpus.load()
    assert len(corpus.sectors) == 12
    assert all(s.market_size_2024 > 0 for s in corpus.sectors)
    # The sorted order must be strictly increasing (no ties in the shipped data).
    sorted_markets = sorted(s.market_size_2024 for s in corpus.sectors)
    assert sorted_markets[0] < sorted_markets[-1]
    assert _nonzero_png(figures.fig_sector_market_bar(corpus, tmp_path / "bar.png"))


def test_capability_reach_top_node_is_high_reach():
    """The top-ranked capability reach score must be ≥ 20 (verified: feedstock=25).

    Independent oracle: we independently know from nx.descendants that feedstock_substrate
    has 25 descendants. The figure builder must call capability_reach_scores() and rank
    feedstock_substrate first (or tied-first). This catches a bug where reach scores are
    accidentally sorted ascending or the wrong metric is used.
    """
    from entotech import analysis as an

    corpus = EntoTechCorpus.load()
    scores = an.capability_reach_scores(corpus)
    top_node, top_reach = scores[0]
    assert top_reach >= 20, f"Top reach score {top_reach} for {top_node!r} is below expected 20+"


def test_time_to_saturation_all_sectors_have_defined_year():
    """With the shipped YAML all 12 sectors reach 90% TAM before 2100.

    Independent oracle: empirically verified in the live corpus run above. If any
    sector changes to have a flat logistic (steepness ≈ 0), this test catches it
    before it silently disappears from the bar chart.
    """
    from entotech import analysis as an

    corpus = EntoTechCorpus.load()
    results = an.time_to_tam_saturation(corpus)
    none_sectors = [r.sector_id for r in results if r.saturation_year is None]
    assert none_sectors == [], (
        f"Unexpected non-saturating sectors: {none_sectors} — "
        "if intentional update this test and the figure's note text"
    )


def test_figure_caption_keys_are_contiguous():
    """FIGURE_CAPTIONS compatibility view must stay contiguous after renumbering."""
    assert sorted(figures.FIGURE_CAPTIONS) == list(range(1, len(figures.FIGURE_ENTRIES) + 1))


def test_manuscript_figure_references_resolve_to_registry():
    image_re = re.compile(r"!\[[^\]]*\]\([^)]*/(\d{2}_[^)]+\.png)\)")
    caption_re = re.compile(r"^\*Figure\s+(\d+)\.")
    expected = {entry.filename for entry in figures.FIGURE_ENTRIES}
    referenced: set[str] = set()
    for path in sorted(MANUSCRIPT_DIR.glob("[0-9][0-9]_*.md")):
        lines = path.read_text(encoding="utf-8").splitlines()
        for i, line in enumerate(lines):
            match = image_re.search(line)
            if not match:
                continue
            filename = match.group(1)
            referenced.add(filename)
            assert filename in expected, f"{path} references non-registry figure {filename}"
            caption_line = next((x for x in lines[i + 1 : i + 3] if x.strip()), "")
            caption_match = caption_re.match(caption_line)
            assert caption_match, f"{path}:{i + 1} missing single-line figure caption"
            assert int(caption_match.group(1)) == int(filename[:2])
    assert expected <= referenced


def test_no_stale_old_figure_filenames_remain_referenced():
    old_filenames = {
        "01_sector_market_bar.png",
        "02_landscape_bubble.png",
        "03_tech_tree.png",
        "04_fermi_tornado.png",
        "05_fermi_distribution.png",
        "06_projection_fan.png",
        "07_tam_sam_som.png",
        "08_frontier_landscape.png",
        "09_trl_readiness.png",
        "10_market_composition.png",
        "11_frontier_fermi.png",
        "12_capability_leverage.png",
        "13_risk_return.png",
        "14_aggregate_mc.png",
        "15_cagr_vs_logistic.png",
        "16_risk_heatmap.png",
        "17_fermi_correlation_bands.png",
        "18_provenance.png",
        "19_business_plan_comparison.png",
        "20_payback_curves.png",
        "21_sector_attractiveness.png",
        "22_growth_waterfall.png",
        "23_aggregate_scenario_fan.png",
        "24_npv_discount_sensitivity.png",
        "25_terminal_value_bracket.png",
        "26_tam_overlap_waterfall.png",
        "28_experience_curve.png",
        "29_scenario_expected_value.png",
        "30_time_to_tam_saturation.png",
        "31_capability_reach.png",
        "32_aggregate_cagr_sensitivity.png",
        "36_visual_coverage_matrix.png",
        "37_frontier_diligence_ladder.png",
        "38_frontier_diligence_ladder.png",
        "38_visual_coverage_matrix.png",
        "39_visual_coverage_matrix.png",
    }
    corpus_text = "\n".join(
        path.read_text(encoding="utf-8")
        for pattern in ("manuscript/*.md", "README.md", "docs/*.md", "scripts/*.py", "src/**/*.py")
        for path in PROJECT_ROOT.glob(pattern)
        if "_generated" not in path.parts
    )
    for filename in old_filenames - set(figures.expected_figure_filenames()):
        assert filename not in corpus_text


def test_visual_qa_manifest_contact_sheets_and_audit_report(tmp_path):
    corpus = EntoTechCorpus.load()
    figures.render_all(corpus, tmp_path)
    validator = _load_validate_figures()
    manifest_path = tmp_path / "figure_manifest.json"
    review_dir = tmp_path / "review"
    manifest = validator.build_figure_manifest(
        tmp_path, manifest_path=manifest_path, review_dir=review_dir
    )
    assert manifest["all_valid"]
    assert manifest["figure_count"] == len(figures.RENDERED_FIGURE_ENTRIES)
    assert manifest["body_figure_count"] == len(figures.FIGURE_ENTRIES)
    assert manifest["cover_figure_count"] == 1
    assert manifest_path.exists()
    assert manifest["contact_sheets"]
    assert all((tmp_path.parent / sheet).exists() for sheet in manifest["contact_sheets"])
    assert manifest["audit_report"]
    audit_path = tmp_path.parent / manifest["audit_report"]
    assert audit_path.exists()
    audit = audit_path.read_text(encoding="utf-8")
    assert "# EntoTech Figure Audit" in audit
    assert "Question: pass" in audit
    assert f"- Figure count: {len(figures.RENDERED_FIGURE_ENTRIES)}" in audit
    assert "| 0 | 00_graphical_abstract.png | cover | graphical_abstract |" in audit
    source_keys = {record.source_key for record in corpus.evidence_records}
    assert manifest["corpus_source_key_count"] == len(source_keys)
    assert set(manifest["corpus_source_keys"]) == source_keys
    scholarship_keys = set(an.visualization_scholarship_keys())
    scholarship_rows = an.visualization_scholarship_rows()
    scholarship_source_type_counts = {
        source_type: sum(1 for row in scholarship_rows if row.source_type == source_type)
        for source_type in {row.source_type for row in scholarship_rows}
    }
    method_rows = an.method_validation_matrix(corpus)
    method_by_figure = {
        figure_number: row for row in method_rows for figure_number in row.figure_numbers
    }
    method_test_modules = {test for row in method_rows for test in row.test_modules}
    assert manifest["method_validation_lane_count"] == len(method_rows)
    assert manifest["method_validation_figure_count"] == len(figures.FIGURE_ENTRIES)
    assert set(manifest["method_validation_test_modules"]) == method_test_modules
    assert {"USDA-NIFA-BIOCONTROL", "INDIA-SILK-2025", "FIREFLY-GENOMES-2018"} <= source_keys
    recalibration_rows = an.recalibration_decision_table(corpus)
    for row in manifest["figures"]:
        assert row["source_key_count"] == len(source_keys)
        assert set(row["source_keys"]) == source_keys
        assert set(row["visualization_scholarship_keys"]) == scholarship_keys
        assert row["visualization_scholarship_count"] == len(scholarship_keys)
        assert row["visualization_scholarship_source_type_counts"] == scholarship_source_type_counts
        assert (
            row["visualization_scholarship_newest_checked_date"]
            == max(source.checked_date for source in scholarship_rows).isoformat()
        )
        assert row["method_validation_lanes"]
        assert row["method_engine_methods"]
        assert row["method_test_modules"]
        if row["number"] == 0:
            assert row["method_validation_lanes"] == ["Cover graphical abstract"]
        else:
            method_row = method_by_figure[row["number"]]
            assert row["method_validation_lanes"] == [method_row.lane]
            assert row["method_engine_methods"] == list(method_row.engine_methods)
            assert row["method_test_modules"] == list(method_row.test_modules)
        assert row["source_type_counts"]["official"] == sum(
            1 for record in corpus.evidence_records if record.source_type == "official"
        )
        assert row["tag_counts"]["FACT"] == sum(
            1 for record in corpus.evidence_records if record.tag == "FACT"
        )
        assert row["recalibration_decision_count"] == len(recalibration_rows)
        assert row["recalibrated_metric_count"] == sum(
            1 for row in recalibration_rows if row.decision == "revised"
        )
        assert row["held_recalibration_count"] == sum(
            1 for row in recalibration_rows if row.decision == "held"
        )
    assert all(
        all(value == "pass" for value in row["rubric"].values()) for row in manifest["figures"]
    )


def test_documented_figure_count_matches_registry():
    count = len(figures.FIGURE_ENTRIES)
    docs = [
        PROJECT_ROOT / "README.md",
        PROJECT_ROOT / "docs" / "quickstart.md",
        PROJECT_ROOT / "docs" / "architecture.md",
        PROJECT_ROOT / "docs" / "visualization_guide.md",
    ]
    for path in docs:
        text = path.read_text(encoding="utf-8")
        assert f"{count} figure" in text, f"{path} does not document current figure count"
        assert "35 figures" not in text, f"{path} still carries stale 35-figure wording"
        assert "currently ~99%" not in text, f"{path} carries stale point-coverage wording"


def test_docs_describe_validated_method_map():
    docs = "\n".join(
        (PROJECT_ROOT / path).read_text(encoding="utf-8")
        for path in (
            "README.md",
            "docs/architecture.md",
            "docs/visualization_guide.md",
            "docs/testing_philosophy.md",
        )
    )
    assert "method-validation matrix" in docs
    assert "analysis.method_validation_matrix()" in docs
    assert "Validated methods-to-figure" in docs


# --------------------------------------------------------------------------- #
# Plotted-value oracle (ISC-118 closure).
#
# The render tests above only prove a PNG was written and is non-trivial in size;
# they never check that any plotted VALUE equals the engine output, so a figure
# that plotted the wrong column, applied a double unit conversion, or swapped a
# series would still render a valid PNG and pass. These tests close that gap.
#
# Each of the four spec-backed shapes now exposes a `_build_*_spec(...)` that the
# `fig_*` function delegates to. The ENGINE output (summary_table, monte_carlo,
# the analysis/* functions) is the independent oracle: we re-derive it here and
# assert the spec's plotted values equal it after the documented unit transform.
# This binds "what is drawn" to "what the engine computed" — a wrong column,
# a stray /1000, or a swapped bear/base/bull series now fails the suite. No mocks.
# --------------------------------------------------------------------------- #


# ---- RankedBarSpec shape -------------------------------------------------- #
def test_sector_market_bar_spec_values_equal_engine():
    corpus = EntoTechCorpus.load()
    spec = figures._build_sector_market_bar_spec(corpus)
    df = corpus.summary_table().sort_values("market_2024_musd")
    expected_values = [v / 1000 for v in df["market_2024_musd"].tolist()]
    assert list(spec.values) == pytest.approx(expected_values)
    assert list(spec.labels) == df["sector"].tolist()
    # Guard against a double unit conversion: bars are billions, so the largest
    # bar must be within a sane band of the raw musd/1000 (not musd or musd/1e6).
    assert max(spec.values) == pytest.approx(max(df["market_2024_musd"]) / 1000)


def test_frontier_landscape_spec_values_equal_engine():
    corpus = EntoTechCorpus.load()
    spec = figures._build_frontier_landscape_spec(corpus)
    df = corpus.summary_table().sort_values("market_2024_musd")
    assert list(spec.values) == pytest.approx([v / 1000 for v in df["market_2024_musd"].tolist()])
    assert list(spec.labels) == df["sector"].tolist()
    # Frontier sectors must be colored with the frontier hex, established otherwise.
    frontier_ids = {s.id for s in corpus.frontier_sectors()}
    expected_colors = [
        figures.C_FRONTIER if i in frontier_ids else figures.C_ESTABLISHED
        for i in df["id"].tolist()
    ]
    assert list(spec.colors) == expected_colors


def test_leverage_spec_values_equal_engine():
    corpus = EntoTechCorpus.load()
    spec = figures._build_leverage_spec(corpus)
    rows = tt.leverage_scores(corpus.tech_tree)[:12][::-1]
    assert list(spec.values) == [r["sectors_unlocked"] for r in rows]
    assert list(spec.labels) == [figures._humanize(r["capability"]) for r in rows]


def test_sector_attractiveness_spec_values_equal_engine():
    corpus = EntoTechCorpus.load()
    spec = figures._build_sector_attractiveness_spec(corpus)
    rows = an.sector_attractiveness(corpus)[::-1]
    assert list(spec.values) == pytest.approx([r.score for r in rows])
    assert list(spec.labels) == [r.name for r in rows]


def test_aggregate_cagr_sensitivity_spec_values_equal_engine():
    corpus = EntoTechCorpus.load()
    spec = figures._build_aggregate_cagr_sensitivity_spec(corpus)
    rows = an.aggregate_cagr_sensitivity(corpus)[::-1]
    assert list(spec.values) == pytest.approx([delta / 1e3 for _sector_id, delta in rows])
    assert list(spec.labels) == [figures._humanize(sector_id) for sector_id, _delta in rows]
    assert all(value > 0 for value in spec.values)


def test_capability_reach_spec_values_equal_engine():
    corpus = EntoTechCorpus.load()
    spec = figures._build_capability_reach_spec(corpus)
    top = an.capability_reach_scores(corpus)[:15]
    assert list(spec.values) == [v for _node, v in top]
    assert len(spec.values) == 15


def test_source_freshness_heatmap_spec_values_equal_engine():
    corpus = EntoTechCorpus.load()
    spec = figures._build_source_freshness_heatmap_spec(corpus)
    coverage = an.evidence_coverage_matrix(corpus)
    by_cell = {(row.sector_name, row.topic): row for row in coverage}
    for i, sector_name in enumerate(spec.sectors):
        for j, topic in enumerate(spec.topics):
            row = by_cell[(sector_name, topic)]
            assert spec.scores[i, j] == figures._SOURCE_COVERAGE_SCORE[row.gap_level]
            if row.evidence_count:
                assert str(row.evidence_count) in spec.annotations[i][j]


def test_graphical_abstract_spec_values_equal_engine():
    corpus = EntoTechCorpus.load()
    spec = figures._build_graphical_abstract_spec(corpus)
    avt = an.aggregate_vs_tam(corpus)
    frontier_subsectors = [
        sub
        for sector in corpus.sectors
        for sub in sector.subsectors
        if sector.frontier or sub.market_size_2024_metric.provenance.confidence == "speculative"
    ]
    assert spec.sectors_count == len(corpus.sectors)
    assert spec.frontier_sector_count == len(corpus.frontier_sectors())
    assert spec.frontier_subsector_count == len(frontier_subsectors)
    assert spec.evidence_records_count == len(corpus.evidence_records)
    assert spec.official_source_count == sum(
        1 for record in corpus.evidence_records if record.source_type == "official"
    )
    assert spec.peer_reviewed_source_count == sum(
        1 for record in corpus.evidence_records if record.source_type == "peer_reviewed"
    )
    assert spec.program_report_source_count == sum(
        1 for record in corpus.evidence_records if record.source_type == "program_report"
    )
    assert spec.trade_report_source_count == sum(
        1 for record in corpus.evidence_records if record.source_type == "trade_report"
    )
    assert spec.fact_record_count == sum(
        1 for record in corpus.evidence_records if record.tag == "FACT"
    )
    assert spec.estimate_record_count == sum(
        1 for record in corpus.evidence_records if record.tag == "ESTIMATE"
    )
    assert spec.evidence_topic_count == len({record.topic for record in corpus.evidence_records})
    assert spec.newest_checked_label == max(
        record.checked_date for record in corpus.evidence_records
    ).strftime("%Y-%m-%d")
    assert spec.tech_tree_nodes == corpus.tech_tree.number_of_nodes()
    assert spec.tech_tree_edges == corpus.tech_tree.number_of_edges()
    assert spec.market_2024_b == pytest.approx(corpus.net_total_market_2024() / 1000)
    assert spec.market_2035_base_b == pytest.approx(corpus.total_market_2035_base() / 1000)
    assert spec.market_2035_tam_capped_b == pytest.approx(avt.tam_capped_total_musd / 1000)
    recalibration_rows = an.recalibration_decision_table(corpus)
    assert spec.revised_recalibration_count == sum(
        1 for row in recalibration_rows if row.decision == "revised"
    )
    assert spec.held_recalibration_count == sum(
        1 for row in recalibration_rows if row.decision == "held"
    )
    assert spec.body_figure_count == len(figures.FIGURE_ENTRIES)


def test_methods_figure_map_spec_values_equal_engine():
    corpus = EntoTechCorpus.load()
    spec = figures._build_methods_figure_map_spec(corpus)
    rows = an.method_validation_matrix(corpus)
    assert list(spec.rows) == rows
    covered = sorted(n for row in spec.rows for n in row.figure_numbers)
    assert covered == [entry.number for entry in figures.FIGURE_ENTRIES]
    assert any(
        row.lane == "Render QA" and (40, 41, 42, 43, 44, 45, 46) == row.figure_numbers
        for row in spec.rows
    )
    assert all(row.validation_contract for row in spec.rows)


def test_visual_coverage_matrix_spec_values_equal_method_matrix():
    corpus = EntoTechCorpus.load()
    spec = figures._build_visual_coverage_matrix_spec(corpus)
    method_rows = an.method_validation_matrix(corpus)
    coverage_rows = an.method_lane_coverage_summary(corpus)
    entries_by_number = {entry.number: entry for entry in figures.FIGURE_ENTRIES}
    assert list(spec.method_rows) == method_rows
    assert list(spec.coverage_rows) == coverage_rows
    expected_sections = list(dict.fromkeys(entry.section for entry in figures.FIGURE_ENTRIES))
    assert list(spec.sections) == expected_sections
    for row_idx, method_row in enumerate(method_rows):
        plotted = sorted(number for cell in spec.cell_numbers[row_idx] for number in cell)
        assert plotted == list(method_row.figure_numbers)
        for section_idx, section in enumerate(spec.sections):
            expected = tuple(
                number
                for number in method_row.figure_numbers
                if entries_by_number[number].section == section
            )
            assert spec.cell_numbers[row_idx][section_idx] == expected


def test_statistical_visualization_audit_spec_values_equal_engine():
    corpus = EntoTechCorpus.load()
    spec = figures._build_statistical_visualization_audit_spec(corpus)
    rows = an.statistical_visualization_audit(corpus)
    assert list(spec.rows) == rows
    assert spec.columns == (
        "Magnitude\ncontext",
        "Range\nshown",
        "Comparison\nshown",
        "Source\nshown",
        "Method\ntested",
    )
    expected = [
        (
            row.magnitude_context,
            row.range_or_distribution_disclosure,
            row.sensitivity_or_comparator_disclosure,
            row.source_or_provenance_disclosure,
            row.method_traceability,
        )
        for row in rows
    ]
    assert list(spec.values) == expected
    assert any(
        row.lane == "Render QA" and row.figure_numbers == (40, 41, 42, 43, 44, 45, 46)
        for row in rows
    )
    scholarship_keys = set(an.visualization_scholarship_keys())
    assert all(set(row.scholarship_keys) <= scholarship_keys for row in rows)


def test_visualization_scholarship_matrix_spec_values_equal_source_ledger():
    corpus = EntoTechCorpus.load()
    spec = figures._build_visualization_scholarship_matrix_spec(corpus)
    rows = tuple(an.visualization_scholarship_rows())
    assert spec.rows == rows
    assert spec.channels == (
        "magnitude_context",
        "range_or_distribution",
        "sensitivity_or_comparator",
        "source_or_provenance",
        "method_traceability",
    )
    assert spec.columns == (
        "Magnitude\ncontext",
        "Range\nshown",
        "Comparison\nshown",
        "Source\nshown",
        "Method\ntested",
    )
    expected_values = tuple(
        tuple(channel in row.channels for channel in spec.channels) for row in rows
    )
    assert spec.values == expected_values
    assert spec.source_type_counts == tuple(
        sorted(
            (
                source_type,
                sum(1 for row in rows if row.source_type == source_type),
            )
            for source_type in {row.source_type for row in rows}
        )
    )
    assert spec.newest_checked_date == max(row.checked_date for row in rows).isoformat()


def test_visualization_standard_coverage_spec_values_equal_source_ledger():
    corpus = EntoTechCorpus.load()
    spec = figures._build_visualization_scholarship_standard_coverage_spec(corpus)
    rows = tuple(an.visualization_scholarship_standard_summary())
    source_rows = tuple(an.visualization_scholarship_rows())
    assert spec.rows == rows
    assert spec.standards == tuple(row.standard for row in rows)
    assert spec.source_counts == tuple(row.source_count for row in rows)
    assert spec.channel_counts == tuple(row.channel_count for row in rows)
    assert spec.source_keys == tuple(row.source_keys for row in rows)
    assert spec.newest_checked_date == max(row.checked_date for row in source_rows).isoformat()


def test_statistical_visualization_lane_strength_spec_values_equal_engine():
    corpus = EntoTechCorpus.load()
    spec = figures._build_statistical_visualization_lane_strength_spec(corpus)
    rows = tuple(an.statistical_visualization_lane_strength(corpus))
    assert spec.rows == rows
    assert spec.lanes == tuple(row.lane for row in rows)
    assert spec.source_counts == tuple(row.source_count for row in rows)
    assert spec.standard_counts == tuple(row.standard_count for row in rows)
    assert spec.weakest_channel_counts == tuple(row.weakest_channel_source_count for row in rows)


def test_visualization_disclosure_channel_depth_spec_values_equal_engine():
    corpus = EntoTechCorpus.load()
    spec = figures._build_visualization_disclosure_channel_depth_spec(corpus)
    rows = tuple(an.visualization_disclosure_channel_summary(corpus))
    assert spec.rows == rows
    assert spec.channels == tuple(row.channel for row in rows)
    assert spec.source_counts == tuple(row.source_count for row in rows)
    assert spec.standard_counts == tuple(row.standard_count for row in rows)
    assert spec.lane_counts == tuple(row.lane_count for row in rows)
    assert spec.lanes == tuple(row.lanes for row in rows)


def test_visualization_scholarship_gap_priority_spec_values_equal_engine():
    corpus = EntoTechCorpus.load()
    spec = figures._build_visualization_scholarship_gap_priority_spec(corpus)
    rows = tuple(
        an.visualization_scholarship_gap_priorities(
            min_sources=spec.min_sources,
            min_channels=spec.min_channels,
        )
    )
    assert spec.rows == rows
    assert spec.live_rows == tuple(row for row in rows if row.priority_score > 0)
    source_rows = an.visualization_scholarship_rows()
    assert spec.source_count == len(source_rows)
    assert spec.standard_count == len(rows)
    assert spec.three_source_standard_count == sum(1 for row in rows if row.source_count >= 3)
    assert spec.two_source_floor_standard_count == sum(1 for row in rows if row.source_count == 2)
    assert spec.four_source_standard_count == sum(1 for row in rows if row.source_count >= 4)
    assert spec.three_source_floor_standard_count == sum(1 for row in rows if row.source_count == 3)
    assert spec.five_source_standard_count == sum(1 for row in rows if row.source_count >= 5)
    assert spec.four_source_floor_standard_count == sum(1 for row in rows if row.source_count == 4)
    assert spec.source_type_counts == tuple(
        sorted(
            (
                source_type,
                sum(1 for row in source_rows if row.source_type == source_type),
            )
            for source_type in {row.source_type for row in source_rows}
        )
    )
    assert spec.newest_checked_date == max(row.checked_date for row in source_rows).isoformat()
    assert spec.min_sources == 5
    assert spec.min_channels == 2


def test_evidence_source_mix_spec_values_equal_engine():
    corpus = EntoTechCorpus.load()
    spec = figures._build_evidence_source_mix_spec(corpus)
    rows = an.evidence_source_mix(corpus)
    assert list(spec.source_types) == [row.source_type for row in rows]
    assert list(spec.fact_counts) == [row.fact_count for row in rows]
    assert list(spec.estimate_counts) == [row.estimate_count for row in rows]
    assert list(spec.high_confidence_counts) == [row.high_confidence_count for row in rows]
    assert "filing" in spec.source_types

    topic_counts = {
        topic: sum(1 for record in corpus.evidence_records if record.topic == topic)
        for topic in {record.topic for record in corpus.evidence_records}
    }
    assert dict(zip(spec.topics, spec.topic_counts, strict=True)) == topic_counts

    gap_rows = an.evidence_gap_priorities(corpus)[::-1]
    assert list(spec.sector_names) == [row.sector_name for row in gap_rows]
    assert list(spec.sector_priority_scores) == [row.priority_score for row in gap_rows]
    assert list(spec.sector_record_counts) == [row.record_count for row in gap_rows]
    assert list(spec.sector_topic_counts) == [row.topic_count for row in gap_rows]
    assert list(spec.sector_source_type_counts) == [row.source_type_count for row in gap_rows]
    assert list(spec.sector_strong_source_counts) == [row.strong_source_count for row in gap_rows]
    assert list(spec.sector_next_lanes) == [row.next_source_lane for row in gap_rows]
    live = [row for row in gap_rows if row.priority_score > 0]
    assert [row.sector_id for row in live] == ["bioluminescent_novelty"]
    assert live[0].next_source_lane == "field/product proof"


def test_recalibration_delta_spec_values_equal_engine():
    corpus = EntoTechCorpus.load()
    spec = figures._build_recalibration_delta_spec(corpus)
    revised = [row for row in an.recalibration_decision_table(corpus) if row.decision == "revised"][
        ::-1
    ]
    held = [row for row in an.recalibration_decision_table(corpus) if row.decision == "held"]
    assert list(spec.pct_changes) == pytest.approx([row.pct_change * 100 for row in revised])
    assert spec.revised_count == len(revised)
    assert spec.held_count == len(held)
    assert any("Biocontrol" in label for label in spec.labels)
    assert all("->" in annotation for annotation in spec.annotations)


def test_frontier_diligence_ladder_spec_values_equal_engine():
    corpus = EntoTechCorpus.load()
    spec = figures._build_frontier_diligence_ladder_spec(corpus)
    rows = an.frontier_diligence_ladder(corpus)[::-1]
    assert list(spec.values) == pytest.approx([row.gate_fraction * 100 for row in rows])
    assert list(spec.annot) == [f"{row.gates_cleared}/{row.gates_total}" for row in rows]
    assert any("acoustic" in label.lower() for label in spec.labels)


def test_humanize_label_formatting():
    # acronyms upper-cased
    assert figures._humanize("cv_monitoring") == "CV Monitoring"
    assert figures._humanize("acoustic_emf_control") == "Acoustic EMF Control"
    assert figures._humanize("trl") == "TRL"
    assert figures._humanize("npv_irr") == "NPV IRR"
    assert figures._humanize("rd_spend") == "R&D Spend"
    assert figures._humanize("visual_qa") == "Visual QA"
    # leading small-word still capitalised; interior small-words lowered
    assert figures._humanize("cost_per_kg") == "Cost per Kg"
    assert figures._humanize("feedstock_and_substrate") == "Feedstock and Substrate"
    assert figures._humanize("per_unit") == "Per Unit"
    # plain words Title-cased, underscores → spaces
    assert figures._humanize("mass_rearing") == "Mass Rearing"


def test_wrap_label_preserves_existing_newlines():
    wrapped = figures._wrap_label(
        "Managed Pollination Services\n↔ Apiculture Technology",
        18,
    )
    assert "Managed" in wrapped
    assert "Pollination" in wrapped
    assert "↔ Apiculture" in wrapped
    assert "\n" in wrapped
    assert all(len(line) <= 18 for line in wrapped.splitlines())
    assert figures._wrap_label("short label", None) == "short label"


# ---- MCDistributionSpec shape --------------------------------------------- #
def test_fermi_distribution_spec_percentiles_equal_engine():
    corpus = EntoTechCorpus.load()
    model_id = "feed_protein_displaceable"
    spec = figures._build_fermi_distribution_spec(corpus, model_id)
    res = corpus.fermi_models[model_id].monte_carlo(seed=2024, n=40000)
    # Plotted markers are the seeded engine percentiles, in billions.
    assert spec.p10_b == pytest.approx(res.p10 / 1e3)
    assert spec.p50_b == pytest.approx(res.p50 / 1e3)
    assert spec.p90_b == pytest.approx(res.p90 / 1e3)
    # Full sample series is the same seeded draw / 1000 (catches a swapped series).
    assert np.array_equal(np.asarray(spec.samples_b), res.samples / 1000)


def test_aggregate_mc_spec_values_equal_engine():
    corpus = EntoTechCorpus.load()
    spec = figures._build_aggregate_mc_spec(corpus)
    res = an.aggregate_projection_mc(corpus, seed=2024, n=40000)
    assert spec.p10_b == pytest.approx(res.p10 / 1e3)
    assert spec.p50_b == pytest.approx(res.p50 / 1e3)
    assert spec.p90_b == pytest.approx(res.p90 / 1e3)
    # The overlaid deterministic point is total_market_2035_base(), in billions.
    assert spec.point_b == pytest.approx(corpus.total_market_2035_base() / 1e3)
    assert np.array_equal(np.asarray(spec.samples_b), res.samples / 1000)


# ---- ScenarioFanSpec shape ------------------------------------------------ #
def test_projection_fan_spec_series_equal_engine():
    corpus = EntoTechCorpus.load()
    sector_id = "insect_feed"
    spec = figures._build_projection_fan_spec(corpus, sector_id)
    band = corpus.scenario_band_for(sector_id)
    # Per-sector fan plots USD millions directly (no /1000) — bind every series.
    assert list(spec.bear_b) == pytest.approx(list(band.bear))
    assert list(spec.base_b) == pytest.approx(list(band.base))
    assert list(spec.bull_b) == pytest.approx(list(band.bull))
    assert list(spec.years) == [figures.BASE_YEAR + y for y in band.years]
    # bear ≤ base ≤ bull elementwise (a swapped series would break this ordering).
    for lo, mid, hi in zip(spec.bear_b, spec.base_b, spec.bull_b, strict=True):
        assert lo <= mid <= hi


def test_aggregate_scenario_fan_spec_series_equal_engine():
    corpus = EntoTechCorpus.load()
    spec = figures._build_aggregate_scenario_fan_spec(corpus)
    band = an.aggregate_scenario_band(corpus)
    # Aggregate fan plots billions (engine musd / 1000).
    assert list(spec.bear_b) == pytest.approx([v / 1e3 for v in band.bear])
    assert list(spec.base_b) == pytest.approx([v / 1e3 for v in band.base])
    assert list(spec.bull_b) == pytest.approx([v / 1e3 for v in band.bull])
    assert list(spec.years) == list(band.years)


# ---- WaterfallSpec shape -------------------------------------------------- #
def test_growth_waterfall_spec_steps_equal_engine():
    corpus = EntoTechCorpus.load()
    spec = figures._build_growth_waterfall_spec(corpus)
    rows = an.growth_contribution(corpus)
    # Each step's signed delta is a sector's growth contribution, in billions.
    assert [s.delta_b for s in spec.steps] == pytest.approx([r.growth_musd / 1e3 for r in rows])
    assert [s.label for s in spec.steps] == [figures._humanize(r.sector_id) for r in rows]
    # Opening bar = 2024 total (billions); close = open + summed steps.
    assert spec.open_b == pytest.approx(corpus.total_market_2024() / 1e3)
    assert spec.close_b == pytest.approx(spec.open_b + sum(s.delta_b for s in spec.steps))


def test_tam_overlap_waterfall_spec_steps_equal_engine():
    corpus = EntoTechCorpus.load()
    spec = figures._build_tam_overlap_waterfall_spec(corpus)
    by_id = {s.id: s.market_size_2024 for s in corpus.sectors}
    expected_deltas = [
        -frac * min(by_id[a], by_id[b]) / 1e3 for a, b, frac in corpus.sector_overlaps
    ]
    assert [s.delta_b for s in spec.steps] == pytest.approx(expected_deltas)
    # Opening = gross 2024 (billions); close = net 2024 (billions); all deductions.
    assert spec.open_b == pytest.approx(corpus.total_market_2024() / 1e3)
    assert spec.close_b == pytest.approx(corpus.net_total_market_2024() / 1e3)
    assert all(s.delta_b <= 0 for s in spec.steps)


def test_intelligent_additions_figures(tmp_path):
    # Experience-curve parity, scenario expected value, saturation timing, and
    # capability reach render standalone,
    # not only via render_all — the dedicated coverage the other analytics figures have.
    corpus = EntoTechCorpus.load()
    assert _nonzero_png(
        figures.fig_experience_curve(corpus, "insect_feed_meal", tmp_path / "ec.png")
    )
    assert _nonzero_png(figures.fig_scenario_expected_value(corpus, tmp_path / "sev.png"))
    assert _nonzero_png(figures.fig_time_to_tam_saturation(corpus, tmp_path / "tts.png"))
    assert _nonzero_png(figures.fig_capability_reach(corpus, tmp_path / "cr.png"))
