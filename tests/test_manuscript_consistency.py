"""Bind hand-typed manuscript tables to the engine so they cannot silently drift.

A review found the §8.1 payback cells had already drifted from the engine
(3.3/4.3 typed vs 3.2/4.2 computed). These tests parse the actual manuscript
tables and assert every cell matches the engine-generated source of truth.
"""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

import pytest

from entotech import analysis as an
from entotech import business_plan as bp
from entotech.corpus import HORIZON_YEARS, EntoTechCorpus
from entotech.fermi import load_fermi_models
from entotech.project_paths import MANUSCRIPT_DIR

BP_MD = MANUSCRIPT_DIR / "08_business_plans.md"
SECTOR_MD = MANUSCRIPT_DIR / "03_sector_landscape.md"
FERMI_MD = MANUSCRIPT_DIR / "06_fermi_estimation.md"

# The §6.1 "The models" table lists the four headline Fermi models in this order.
# Additional engine models are sector-depth worklist surfaces, not headline rows.
_FERMI_ROW_MODEL_IDS = [
    "feed_protein_displaceable",
    "edible_insect_market",
    "bsf_farm_unit_economics",
    "managed_pollination_addressable",
]


def _table_rows(md: str) -> list[list[str]]:
    """Return the cell lists of every markdown table data row (skips header/sep)."""
    rows: list[list[str]] = []
    for line in md.splitlines():
        s = line.strip()
        if not s.startswith("|") or set(s) <= set("|-: "):
            continue  # not a row, or a separator row
        cells = [c.strip() for c in s.strip("|").split("|")]
        rows.append(cells)
    return rows


def _num(cell: str) -> float:
    """Parse a numeric markdown cell: strips $, %, commas, units; handles − and -."""
    cleaned = (
        cell.replace("−", "-").replace("$", "").replace("%", "").replace(",", "").replace("y", "")
    )
    m = re.search(r"-?\d+\.?\d*", cleaned)
    assert m, f"no number in cell {cell!r}"
    return float(m.group())


def test_manuscript_business_plan_table_matches_engine():
    # §8.1 is an auto-generated {{table:business_plans}} include — parse the assembled
    # (placeholder-resolved) manuscript, so this binds the rendered table to the engine.
    md = _assembled()
    rows = _table_rows(md)
    plans = list(bp.load_business_plans().values())
    # Find the 5 data rows that correspond to the plans: rows whose first cell is a
    # venture name (header row 'Venture' excluded by content).
    plan_rows = [r for r in rows if len(r) == 8 and r[0] not in ("Venture",)]
    assert len(plan_rows) >= len(plans), "could not locate the §8.1 plan rows"
    plan_rows = plan_rows[: len(plans)]
    for plan, row in zip(plans, plan_rows, strict=True):
        _venture, _sector, gm, _be, npv, irr, payback, pi = row
        e = plan.economics
        assert _num(gm) == pytest.approx(round(e.gross_margin * 100, 0)), f"{plan.id} GM"
        assert _num(npv) == pytest.approx(round(plan.npv(), 1), abs=0.05), f"{plan.id} NPV"
        assert _num(irr) == pytest.approx(round(plan.irr() * 100, 1), abs=0.05), f"{plan.id} IRR"
        assert _num(payback) == pytest.approx(round(plan.payback_period(), 1), abs=0.05), (
            f"{plan.id} payback"
        )
        assert _num(pi) == pytest.approx(round(plan.profitability_index(), 2), abs=0.005), (
            f"{plan.id} PI"
        )


def test_manuscript_terminal_value_table_matches_engine():
    # §8.3 is now a generated {{table:terminal_value}} include, so the terminal-value
    # bracket cannot drift away from the business-plan engine.
    md = _assembled()
    plans = list(bp.load_business_plans().values())
    plan_names = {plan.name for plan in plans}
    rows = [row for row in _table_rows(md) if len(row) == 5 and row[0] in plan_names]
    assert len(rows) == len(plans), "could not locate every §8.3 terminal-value row"
    by_name = {row[0]: row for row in rows}
    for plan in plans:
        _venture, floor, ceiling, mirr, irr = by_name[plan.name]
        assert _num(floor) == pytest.approx(round(plan.npv(), 1), abs=0.05), (
            f"{plan.id} terminal floor"
        )
        assert _num(ceiling) == pytest.approx(round(plan.npv_with_terminal(), 1), abs=0.05), (
            f"{plan.id} terminal ceiling"
        )
        assert _num(mirr) == pytest.approx(round(plan.mirr() * 100, 1), abs=0.05), (
            f"{plan.id} MIRR"
        )
        assert _num(irr) == pytest.approx(round(plan.irr() * 100, 1), abs=0.05), (
            f"{plan.id} headline IRR"
        )


def _band_cell(cell: str) -> tuple[float, float, str]:
    """Parse a §6.1 band cell like ``$13.8B – $45.3B`` or ``$7M – $22M``.

    Returns ``(low, high, unit)`` where unit is ``'B'`` or ``'M'``. Asserts a
    single consistent unit across the two endpoints.
    """
    parts = re.findall(r"\$\s*(-?\d+\.?\d*)\s*([BM])", cell)
    assert len(parts) == 2, f"expected two $-prefixed band numbers in {cell!r}, got {parts}"
    units = {u for _, u in parts}
    assert len(units) == 1, f"mixed units in band cell {cell!r}: {units}"
    low, high = (float(v) for v, _ in parts)
    return low, high, units.pop()


def test_manuscript_fermi_band_cells_match_engine():
    """Bind the §6.1 P10–P90 band cells to the seeded Monte-Carlo engine.

    Mirrors :func:`test_manuscript_business_plan_table_matches_engine`: the point
    estimates are covered elsewhere; this guards the band column, which previously
    drifted by a rounding step (e.g. $44.9B typed vs $45.3B computed).
    """
    md = FERMI_MD.read_text(encoding="utf-8")
    rows = _table_rows(md)
    models = load_fermi_models()
    # The §6.1 table's band column is the only 4-cell row whose last cell carries
    # two dollar figures (the point column has one; the header/separator have none).
    band_rows = [r for r in rows if len(r) == 4 and r[3].count("$") == 2]
    assert len(band_rows) == len(_FERMI_ROW_MODEL_IDS), (
        f"expected {len(_FERMI_ROW_MODEL_IDS)} §6.1 band rows, found {len(band_rows)}"
    )
    for model_id, row in zip(_FERMI_ROW_MODEL_IDS, band_rows, strict=True):
        # Canonical convention (matches generate_manuscript_variables + figs 5/17).
        result = models[model_id].monte_carlo(seed=2024, n=40000)
        low, high, unit = _band_cell(row[3])
        divisor, ndigits = (1000.0, 1) if unit == "B" else (1.0, 0)
        assert low == pytest.approx(round(result.p10 / divisor, ndigits), abs=0.05), (
            f"{model_id} P10 band"
        )
        assert high == pytest.approx(round(result.p90 / divisor, ndigits), abs=0.05), (
            f"{model_id} P90 band"
        )


def test_manuscript_sector_table_total_matches_engine():
    # §3.1 is an auto-generated {{table:sectors}} include — validate via the assembled doc.
    md = _assembled()
    corpus = EntoTechCorpus.load()
    total_2024 = round(corpus.total_market_2024() / 1000, 1)
    total_2035 = round(corpus.total_market_2035_base() / 1000, 1)
    # The Total row carries both aggregates as $B with one decimal.
    assert f"{total_2024}" in md, f"§3.1 total 2024 ${total_2024}B not found"
    assert f"{total_2035}" in md, f"§3.1 total 2035 ${total_2035}B not found"
    # Every sector's 2035 base projection ($B) appears in the table.
    for s in corpus.sectors:
        m2035 = round(s.market_size_2024 * (1 + s.cagr) ** HORIZON_YEARS / 1000, 2)
        assert f"{m2035}" in md, f"{s.id} 2035 ${m2035}B missing from §3.1 table"


def _load_script_module(filename: str, alias: str):
    scripts_dir = Path(__file__).resolve().parents[1] / "scripts"
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    spec = importlib.util.spec_from_file_location(alias, scripts_dir / filename)
    if spec is None or spec.loader is None:
        raise ImportError(f"could not load {filename}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


def _load_gen_module():
    return _load_script_module("generate_manuscript_variables.py", "_gen_vars2")


def _assembled() -> str:
    """The fully-resolved combined manuscript (placeholders + tables substituted).

    ``assemble()`` raises on any unresolved/unknown placeholder, so simply building
    it is the fail-loud guard that every ``{{var}}`` and ``{{table:…}}`` resolved.
    """
    build = _load_script_module("build_manuscript.py", "_build_ms")
    return build.assemble()


def test_manuscript_assembles_without_unresolved_placeholders():
    md = _assembled()
    assert "{{" not in md and "}}" not in md, "unresolved placeholder survived assembly"


def test_generated_variables_business_plans_match_engine():
    mod = _load_gen_module()
    corpus = EntoTechCorpus.load()
    variables = mod.build_variables(corpus)
    by_id = {p["id"]: p for p in variables["business_plans"]}
    for plan in bp.load_business_plans().values():
        v = by_id[plan.id]
        assert v["npv_musd"] == pytest.approx(round(plan.npv(), 1))
        assert v["irr_pct"] == pytest.approx(round(plan.irr() * 100, 1))
        assert v["payback_years"] == pytest.approx(round(plan.payback_period(), 1))
        assert v["profitability_index"] == pytest.approx(round(plan.profitability_index(), 2))


def test_generated_fermi_variables_match_engine():
    """variables.json fermi_* values come from the canonical Monte-Carlo convention.

    Closes the loop manuscript -> engine -> variables.json. The canonical convention
    is seed=2024, n=40000 — the SAME parameters used by the §6.1 band-cell test,
    the Fermi distribution figure, and the correlation-band figure. Pinning the
    generator constants here, and binding the generated values to the engine at those
    constants, ensures the §6.1 table, the figures, and variables.json can never drift
    onto different seeds — the exact seed-convention ambiguity that earlier produced
    spurious staleness flags.
    """
    mod = _load_gen_module()
    assert (mod.FERMI_MC_SEED, mod.FERMI_MC_N) == (2024, 40000), "canonical Fermi MC convention"

    corpus = EntoTechCorpus.load()
    v = mod.build_variables(corpus)
    for prefix, key in (
        ("feed", "feed_protein_displaceable"),
        ("edible", "edible_insect_market"),
        ("bsf", "bsf_farm_unit_economics"),
        ("pollination", "managed_pollination_addressable"),
    ):
        model = corpus.fermi_models[key]
        mc = model.monte_carlo(seed=mod.FERMI_MC_SEED, n=mod.FERMI_MC_N)
        assert v[f"fermi_{prefix}_point_musd"] == pytest.approx(round(model.estimate(), 0))
        assert v[f"fermi_{prefix}_p10_musd"] == pytest.approx(round(mc.p10, 0))
        assert v[f"fermi_{prefix}_p50_musd"] == pytest.approx(round(mc.p50, 0))
        assert v[f"fermi_{prefix}_p90_musd"] == pytest.approx(round(mc.p90, 0))
    feed_comonotonic = corpus.fermi_models["feed_protein_displaceable"].monte_carlo_comonotonic(
        seed=mod.FERMI_MC_SEED,
        n=mod.FERMI_MC_N,
    )
    feed_mc = corpus.fermi_models["feed_protein_displaceable"].monte_carlo(
        seed=mod.FERMI_MC_SEED,
        n=mod.FERMI_MC_N,
    )
    assert v["fermi_feed_comonotonic_median_lift_pct"] == pytest.approx(
        round((feed_comonotonic.p50 / feed_mc.p50 - 1) * 100, 1)
    )


def test_generated_variables_scalars_match_corpus():
    mod = _load_gen_module()
    corpus = EntoTechCorpus.load()
    v = mod.build_variables(corpus)
    from entotech import figures

    business_plans = list(bp.load_business_plans().values())
    recalibration_rows = an.recalibration_decision_table(corpus)

    assert v["figure_count"] == len(figures.FIGURE_ENTRIES)
    assert v["business_plan_count"] == len(business_plans)
    assert v["business_plan_negative_npv_count"] == sum(
        1 for plan in business_plans if plan.npv() < 0
    )
    assert v["total_market_2024_busd"] == pytest.approx(round(corpus.total_market_2024() / 1000, 2))
    assert v["base_expansion_multiple"] == pytest.approx(
        round(corpus.total_market_2035_base() / corpus.total_market_2024(), 1)
    )
    assert v["net_overlap_haircut_pct"] == pytest.approx(
        round((1 - corpus.net_total_market_2024() / corpus.total_market_2024()) * 100, 1)
    )
    assert v["sector_count"] == len(corpus.sectors)
    assert v["frontier_sector_count"] == len(corpus.frontier_sectors())
    assert v["frontier_subsector_count"] == len(mod._frontier_subsectors(corpus))
    assert v["speculative_subsector_count"] == len(mod._speculative_subsectors(corpus))
    assert v["evidence_records_count"] == len(corpus.evidence_records)
    largest_2035 = max(
        corpus.sectors,
        key=lambda s: s.market_size_2024 * (1 + s.cagr) ** HORIZON_YEARS,
    )
    assert v["largest_projected_2035_sector"] == largest_2035.name
    assert v["largest_projected_2035_busd"] == pytest.approx(
        round(
            largest_2035.market_size_2024 * (1 + largest_2035.cagr) ** HORIZON_YEARS / 1000,
            1,
        )
    )
    assert v["recalibration_decision_count"] == len(recalibration_rows)
    assert v["recalibrated_metric_count"] == sum(
        1 for row in recalibration_rows if row.decision == "revised"
    )
    assert v["held_recalibration_count"] == sum(
        1 for row in recalibration_rows if row.decision == "held"
    )
    assert v["risk_adjusted_weights"][0]["sector_id"] == max(
        an.portfolio_allocation(corpus),
        key=an.portfolio_allocation(corpus).get,
    )
    assert v["top_sensitivity"][0]["sector_id"] == an.aggregate_cagr_sensitivity(corpus)[0][0]
    policy_returns = an.portfolio_expected_returns(corpus)
    weights = an.portfolio_allocation(corpus)
    assert v["risk_adjusted_min_weight_pct"] == pytest.approx(round(min(weights.values()) * 100, 1))
    assert v["risk_adjusted_return_edge_pct"] == pytest.approx(
        round((policy_returns["risk_adjusted"] - policy_returns["equal"]) * 100, 1)
    )
    assert v["source_type_count_official"] == sum(
        1 for record in corpus.evidence_records if record.source_type == "official"
    )
    assert v["source_type_count_peer_reviewed"] == sum(
        1 for record in corpus.evidence_records if record.source_type == "peer_reviewed"
    )
    assert v["source_type_count_filing"] == sum(
        1 for record in corpus.evidence_records if record.source_type == "filing"
    )
    assert v["source_type_count_program_report"] == sum(
        1 for record in corpus.evidence_records if record.source_type == "program_report"
    )
    assert v["source_type_count_trade_report"] == sum(
        1 for record in corpus.evidence_records if record.source_type == "trade_report"
    )
    assert v["stale_source_count"] >= 0
    gap_priorities = an.evidence_gap_priorities(corpus)
    assert v["highest_evidence_gap_sector"] == gap_priorities[0].sector_name
    assert v["highest_evidence_gap_score"] == gap_priorities[0].priority_score
    assert v["evidence_gap_priority_sector_count"] == sum(
        1 for row in gap_priorities if row.priority_score > 0
    )
    assert v["live_source_gap_count"] == sum(1 for row in gap_priorities if row.priority_score > 0)
    assert v["field_product_proof_only_gap_count"] == sum(
        1
        for row in gap_priorities
        if row.priority_score > 0 and row.next_source_lane == "field/product proof"
    )
    sector_depth_rows = an.sector_depth_audit(corpus)
    sector_depth_live_rows = [row for row in sector_depth_rows if row.next_depth_lane != "monitor"]
    lowest_depth = sector_depth_rows[0]
    assert v["sector_depth_lowest_sector"] == lowest_depth.sector_name
    assert v["sector_depth_lowest_score_pct"] == pytest.approx(
        round(lowest_depth.depth_score * 100, 0)
    )
    assert v["sector_depth_lowest_next_lane"] == lowest_depth.next_depth_lane
    assert v["sector_depth_complete_sector_count"] == sum(
        1 for row in sector_depth_rows if row.next_depth_lane == "monitor"
    )
    assert v["sector_depth_live_gap_sector_count"] == len(sector_depth_live_rows)
    assert len(v["sector_depth_rows"]) == len(sector_depth_rows)
    by_sector_depth = {row["id"]: row for row in v["sector_depth_rows"]}
    assert by_sector_depth["insect_feed"]["next_lane"] == "monitor"
    assert by_sector_depth["insect_feed"]["fermi_models"] == 2
    assert by_sector_depth["bioluminescent_novelty"]["frontier_burden"] > 0
    method_rows = an.method_validation_matrix(corpus)
    assert v["method_validation_lane_count"] == len(method_rows)
    assert v["method_validation_figure_count"] == len(
        {figure for row in method_rows for figure in row.figure_numbers}
    )
    assert v["method_validation_test_module_count"] == len(
        {test for row in method_rows for test in row.test_modules}
    )
    method_coverage_rows = an.method_lane_coverage_summary(corpus)
    assert v["method_validation_engine_method_count"] == len(
        {method for row in method_rows for method in row.engine_methods}
    )
    assert v["method_validation_data_input_count"] == len(
        {data_input for row in method_rows for data_input in row.data_inputs}
    )
    assert v["method_validation_max_lane_figure_count"] == max(
        row.figure_count for row in method_coverage_rows
    )
    statistical_visual_rows = an.statistical_visualization_audit(corpus)
    statistical_visual_scholarship_rows = an.visualization_scholarship_rows()
    statistical_visual_standard_rows = an.visualization_scholarship_standard_summary()
    statistical_visual_lane_strength_rows = an.statistical_visualization_lane_strength(corpus)
    statistical_visual_channel_rows = an.visualization_disclosure_channel_summary(corpus)
    statistical_visual_gap_rows = an.visualization_scholarship_gap_priorities()
    statistical_visual_live_gap_rows = [
        row for row in statistical_visual_gap_rows if row.priority_score > 0
    ]
    assert v["statistical_visualization_audit_lane_count"] == len(statistical_visual_rows)
    assert v["statistical_visualization_scholarship_count"] == len(
        an.visualization_scholarship_keys()
    )
    assert v["statistical_visualization_channel_count"] == len(
        {channel for row in statistical_visual_scholarship_rows for channel in row.channels}
    )
    assert v["statistical_visualization_peer_reviewed_source_count"] == sum(
        1 for row in statistical_visual_scholarship_rows if row.source_type == "peer_reviewed"
    )
    assert v["statistical_visualization_official_source_count"] == sum(
        1 for row in statistical_visual_scholarship_rows if row.source_type == "official"
    )
    assert v["statistical_visualization_range_lane_count"] == sum(
        1 for row in statistical_visual_rows if row.range_or_distribution_disclosure
    )
    assert v["statistical_visualization_method_bound_lane_count"] == sum(
        1 for row in statistical_visual_rows if row.method_traceability
    )
    assert v["statistical_visualization_standard_count"] == len(statistical_visual_standard_rows)
    assert v["statistical_visualization_three_source_standard_count"] == sum(
        1 for row in statistical_visual_standard_rows if row.source_count >= 3
    )
    assert v["statistical_visualization_two_source_floor_standard_count"] == sum(
        1 for row in statistical_visual_standard_rows if row.source_count == 2
    )
    assert v["statistical_visualization_four_source_standard_count"] == sum(
        1 for row in statistical_visual_standard_rows if row.source_count >= 4
    )
    assert v["statistical_visualization_three_source_floor_standard_count"] == sum(
        1 for row in statistical_visual_standard_rows if row.source_count == 3
    )
    assert v["statistical_visualization_five_source_standard_count"] == sum(
        1 for row in statistical_visual_standard_rows if row.source_count >= 5
    )
    assert v["statistical_visualization_four_source_floor_standard_count"] == sum(
        1 for row in statistical_visual_standard_rows if row.source_count == 4
    )
    assert v["statistical_visualization_top_standard"] == (
        statistical_visual_standard_rows[0].standard.replace("_", " ")
    )
    assert v["statistical_visualization_max_standard_source_count"] == max(
        row.source_count for row in statistical_visual_standard_rows
    )
    assert v["statistical_visualization_lane_strength_count"] == len(
        statistical_visual_lane_strength_rows
    )
    assert v["statistical_visualization_max_lane_source_count"] == max(
        row.source_count for row in statistical_visual_lane_strength_rows
    )
    assert v["statistical_visualization_min_lane_source_count"] == min(
        row.source_count for row in statistical_visual_lane_strength_rows
    )
    assert v["statistical_visualization_disclosure_channel_depth_count"] == len(
        statistical_visual_channel_rows
    )
    assert v["statistical_visualization_max_channel_source_count"] == max(
        row.source_count for row in statistical_visual_channel_rows
    )
    assert v["statistical_visualization_min_channel_source_count"] == min(
        row.source_count for row in statistical_visual_channel_rows
    )
    assert v["statistical_visualization_deepest_disclosure_channel"] == (
        statistical_visual_channel_rows[0].channel.replace("_", " ")
    )
    assert v["statistical_visualization_gap_priority_count"] == len(statistical_visual_gap_rows)
    assert v["statistical_visualization_live_gap_standard_count"] == len(
        statistical_visual_live_gap_rows
    )
    assert v["statistical_visualization_top_gap_standard"] == (
        statistical_visual_live_gap_rows[0].standard.replace("_", " ")
        if statistical_visual_live_gap_rows
        else "none"
    )
    assert v["statistical_visualization_top_gap_score"] == (
        statistical_visual_live_gap_rows[0].priority_score
        if statistical_visual_live_gap_rows
        else 0
    )
    assert v["aggregate_scenario_2035_busd"]["base"] == pytest.approx(
        round(corpus.total_market_2035_base() / 1000, 1)
    )
    md = mod.to_markdown(v)
    assert "Business plans (engine-computed)" in md
    assert "Sector depth audit (engine-computed)" in md
    assert "List" not in md.split("\n")[0]  # sanity: header is the variables header


def test_generated_evidence_register_markdown_includes_all_records():
    mod = _load_gen_module()
    corpus = EntoTechCorpus.load()
    md = mod.evidence_register_markdown(corpus.evidence_records)
    for record in corpus.evidence_records:
        assert record.source_key in md
        assert record.statement in md
        assert record.paper_use in md

    # Run the thin orchestrator once so the build has the generated markdown include.
    assert mod.main() == 0
    generated = MANUSCRIPT_DIR / "_generated" / "evidence_register.md"
    assert generated.exists()
    gen_md = generated.read_text(encoding="utf-8")
    for record in corpus.evidence_records:
        assert record.source_key in gen_md
    assert "million people protected" in gen_md
    assert "million_people_protected" not in gen_md


def test_assembled_manuscript_uses_generated_frontier_counts():
    md = _assembled()
    assert "incl. 2 frontier" not in md
    assert "1 top-level frontier sector" in md
    assert "4 frontier/speculative subsectors" in md


def test_assembled_manuscript_uses_method_validation_variables():
    md = _assembled()
    mod = _load_gen_module()
    v = mod.build_variables(EntoTechCorpus.load())
    assert f"{v['method_validation_lane_count']} tested method lanes" in md
    assert f"{v['method_validation_figure_count']} body figures" in md
    assert f"{v['method_validation_test_module_count']} regression-test modules" in md
    assert f"{v['method_validation_engine_method_count']} engine-method references" in md
    assert f"{v['method_validation_data_input_count']} data-input families" in md
    assert "currently ~99%" not in md
    assert "Figure 39. Frontier-diligence ladder" in md
    assert "Figure 41. Statistical visualization audit heatmap" in md
    assert "Figure 42. Visualization scholarship provenance matrix" in md
    assert "Figure 43. Visualization standard-coverage bars" in md
    assert "Figure 44. Statistical visualization lane-strength bars" in md
    assert "Figure 45. Visualization disclosure-channel depth chart" in md
    assert "Figure 46. Visualization scholarship gap-priority audit" in md
    assert "analysis.statistical_visualization_audit()" in md
    assert "analysis.visualization_scholarship_standard_summary()" in md
    assert "analysis.statistical_visualization_lane_strength()" in md
    assert "analysis.visualization_disclosure_channel_summary()" in md
    assert "analysis.visualization_scholarship_gap_priorities()" in md
    assert "data/visualization_scholarship.yaml" in md


def test_assembled_manuscript_uses_sector_depth_audit():
    md = _assembled()
    mod = _load_gen_module()
    v = mod.build_variables(EntoTechCorpus.load())
    assert "## 3.2 Sector depth audit" in md
    assert "analysis.sector_depth_audit()" in md
    assert "data/sector_depth.yaml" in md
    assert "{{table:sector_depth}}" not in md
    assert v["sector_depth_lowest_sector"] in md
    assert v["sector_depth_lowest_next_lane"] in md
    assert "external audit/release claim" in md


def test_generated_saturation_reach_variables_match_engine():
    """saturation_* and capability_reach_* variables are engine-derived and consistent."""
    from entotech import analysis as an

    mod = _load_gen_module()
    corpus = EntoTechCorpus.load()
    v = mod.build_variables(corpus)

    # Saturation variables exist and are structurally valid.
    assert "saturation_soonest_sector" in v
    assert "saturation_soonest_year" in v
    assert "saturation_none_count" in v
    assert "saturation_total_sectors" in v

    # The soonest-saturating year is within the search horizon.
    year = v["saturation_soonest_year"]
    assert year is None or (isinstance(year, int) and 2024 <= year <= 2100)

    # Total sectors matches the corpus.
    assert v["saturation_total_sectors"] == len(corpus.sectors)

    # none_count is consistent with running the method directly.
    sat = an.time_to_tam_saturation(corpus)
    assert v["saturation_none_count"] == sum(1 for r in sat if r.saturation_year is None)

    # Capability reach variables exist and the top score is plausible.
    assert "capability_reach_top_node" in v
    assert "capability_reach_top_score" in v
    reach_scores = an.capability_reach_scores(corpus)
    _top_node, top_score = reach_scores[0]
    assert v["capability_reach_top_score"] == top_score
