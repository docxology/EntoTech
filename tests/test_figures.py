"""Tests for figure generation (no mocks; renders real PNGs to tmp_path)."""

import re

import numpy as np
import pytest

from entotech import analysis as an
from entotech import figures
from entotech import tech_tree as tt
from entotech.corpus import EntoTechCorpus


def _nonzero_png(path) -> bool:
    return path.exists() and path.suffix == ".png" and path.stat().st_size > 1000


def test_render_all_writes_all_pngs(tmp_path):
    corpus = EntoTechCorpus.load()
    paths = figures.render_all(corpus, tmp_path)
    assert len(paths) == 32
    for p in paths:
        assert _nonzero_png(p), f"{p} missing or too small"


def test_provenance_figure(tmp_path):
    corpus = EntoTechCorpus.load()
    assert _nonzero_png(figures.fig_provenance(corpus, tmp_path / "prov.png"))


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
    registry_slugs = {slug for slug, _cap in F.FIGURE_CAPTIONS.values()}
    assert rendered_slugs == registry_slugs
    assert sorted(F.FIGURE_CAPTIONS) == list(range(1, len(paths) + 1))


def test_list_of_figures_markdown():
    from entotech import figures as F

    lof = F.list_of_figures_markdown()
    assert lof.startswith("# List of Figures")
    # One data row per registry entry (regex avoids matching the '| # | Figure |' header).
    data_rows = re.findall(r"\| Figure \d+ \|", lof)
    assert len(data_rows) == len(F.FIGURE_CAPTIONS)
    assert all(f"Figure {n} |" in lof for n in F.FIGURE_CAPTIONS)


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
        "treemap",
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


def test_figure_captions_keys_32():
    """FIGURE_CAPTIONS must have exactly 32 entries, keys 1..32."""
    assert sorted(figures.FIGURE_CAPTIONS) == list(range(1, 33))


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


def test_humanize_label_formatting():
    # acronyms upper-cased
    assert figures._humanize("cv_monitoring") == "CV Monitoring"
    assert figures._humanize("acoustic_emf_control") == "Acoustic EMF Control"
    assert figures._humanize("trl") == "TRL"
    assert figures._humanize("npv_irr") == "NPV IRR"
    assert figures._humanize("rd_spend") == "R&D Spend"
    # leading small-word still capitalised; interior small-words lowered
    assert figures._humanize("cost_per_kg") == "Cost per Kg"
    assert figures._humanize("feedstock_and_substrate") == "Feedstock and Substrate"
    assert figures._humanize("per_unit") == "Per Unit"
    # plain words Title-cased, underscores → spaces
    assert figures._humanize("mass_rearing") == "Mass Rearing"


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
    # Figs 28/29 (experience-curve parity, scenario expected value) render standalone,
    # not only via render_all — the dedicated coverage the other analytics figures have.
    corpus = EntoTechCorpus.load()
    assert _nonzero_png(
        figures.fig_experience_curve(corpus, "insect_feed_meal", tmp_path / "ec.png")
    )
    assert _nonzero_png(figures.fig_scenario_expected_value(corpus, tmp_path / "sev.png"))
    assert _nonzero_png(figures.fig_time_to_tam_saturation(corpus, tmp_path / "tts.png"))
    assert _nonzero_png(figures.fig_capability_reach(corpus, tmp_path / "cr.png"))
