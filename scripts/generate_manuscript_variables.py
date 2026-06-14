#!/usr/bin/env python3
"""Generate manuscript variables from the corpus (single source of truth).

Writes ``manuscript/_generated/variables.{json,md}`` so the manuscript never
hand-types a number — every headline figure is derived here from the YAML data.
"""

from __future__ import annotations

import json
from collections import Counter
from datetime import date

import _bootstrap  # noqa: F401  (sys.path setup)
from entotech import analysis as an
from entotech import business_plan as bp
from entotech import evidence as ev
from entotech import figures as fig_registry
from entotech import learning_curve as lc
from entotech import tech_tree as tt
from entotech.corpus import HORIZON_YEARS, EntoTechCorpus
from entotech.project_paths import MANUSCRIPT_DIR

# Canonical Monte-Carlo convention for every §6.1 Fermi band. All band cells in
# the manuscript are reproduced from these exact parameters; recomputing with a
# different seed/n produces different percentiles (and spurious staleness flags),
# so the convention is named here once and reused for all models. seed=2024 is the
# project's standing convention: the same seed used by the Fermi distribution figure,
# the correlation-band figure, and the binding test in tests/test_manuscript_consistency.py,
# so the table, figures, and variables.json can never drift onto different seeds.
FERMI_MC_SEED = 2024
FERMI_MC_N = 40000


def build_variables(corpus: EntoTechCorpus) -> dict:
    fg = corpus.fastest_growing_sector()
    lg = corpus.largest_sector_2024()
    largest_2035 = max(
        corpus.sectors,
        key=lambda s: s.market_size_2024 * (1 + s.cagr) ** HORIZON_YEARS,
    )
    bd = corpus.provenance_breakdown()
    feed = corpus.fermi_models["feed_protein_displaceable"]
    feed_mc = feed.monte_carlo(seed=FERMI_MC_SEED, n=FERMI_MC_N)
    edible = corpus.fermi_models["edible_insect_market"]
    edible_mc = edible.monte_carlo(seed=FERMI_MC_SEED, n=FERMI_MC_N)
    bsf = corpus.fermi_models["bsf_farm_unit_economics"]
    bsf_mc = bsf.monte_carlo(seed=FERMI_MC_SEED, n=FERMI_MC_N)
    pollination = corpus.fermi_models["managed_pollination_addressable"]
    pollination_mc = pollination.monte_carlo(seed=FERMI_MC_SEED, n=FERMI_MC_N)
    frontier_f = corpus.fermi_models["acoustic_abatement_addressable"]
    frontier_mc = frontier_f.monte_carlo(seed=FERMI_MC_SEED, n=FERMI_MC_N)
    feed_comonotonic = feed.monte_carlo_comonotonic(seed=FERMI_MC_SEED, n=FERMI_MC_N)
    agg_band = an.aggregate_scenario_band(corpus)
    mc = an.market_concentration(corpus)
    frontier = an.corpus_risk_return_frontier(corpus)
    avt = an.aggregate_vs_tam(corpus)
    sev = an.scenario_expected_value(corpus)
    risk_weights = an.portfolio_allocation(corpus)
    policy_returns = an.portfolio_expected_returns(corpus)
    attractiveness = an.sector_attractiveness(corpus)
    feed_curve = lc.load_learning_curves()["insect_feed_meal"]
    source_counts = Counter(record.source_type for record in corpus.evidence_records)
    freshness = an.source_freshness_summary(corpus, as_of=date.today())
    gap_priorities = an.evidence_gap_priorities(corpus)
    highest_gap = gap_priorities[0]
    live_gap_count = sum(1 for row in gap_priorities if row.priority_score > 0)
    field_product_gap_count = sum(
        1
        for row in gap_priorities
        if row.priority_score > 0 and row.next_source_lane == "field/product proof"
    )
    sector_depth_rows = an.sector_depth_audit(corpus)
    sector_depth_live_rows = [row for row in sector_depth_rows if row.next_depth_lane != "monitor"]
    sector_depth_lane_counts = Counter(row.next_depth_lane for row in sector_depth_live_rows)
    top_depth_lane, top_depth_lane_count = (
        sector_depth_lane_counts.most_common(1)[0] if sector_depth_lane_counts else ("monitor", 0)
    )
    lowest_depth_row = sector_depth_rows[0]
    method_rows = an.method_validation_matrix(corpus)
    method_coverage_rows = an.method_lane_coverage_summary(corpus)
    statistical_visual_rows = an.statistical_visualization_audit(corpus)
    statistical_visual_scholarship_rows = an.visualization_scholarship_rows()
    statistical_visual_standard_rows = an.visualization_scholarship_standard_summary()
    statistical_visual_lane_strength_rows = an.statistical_visualization_lane_strength(corpus)
    statistical_visual_channel_rows = an.visualization_disclosure_channel_summary(corpus)
    statistical_visual_gap_rows = an.visualization_scholarship_gap_priorities()
    statistical_visual_live_gap_rows = [
        row for row in statistical_visual_gap_rows if row.priority_score > 0
    ]
    statistical_visual_keys = tuple(row.key for row in statistical_visual_scholarship_rows)
    statistical_visual_source_counts = Counter(
        row.source_type for row in statistical_visual_scholarship_rows
    )
    method_test_modules = {test for row in method_rows for test in row.test_modules}
    method_engine_methods = {method for row in method_rows for method in row.engine_methods}
    method_data_inputs = {data_input for row in method_rows for data_input in row.data_inputs}
    recalibration_rows = an.recalibration_decision_table(corpus)
    revised_recalibrations = [row for row in recalibration_rows if row.decision == "revised"]
    held_recalibrations = [row for row in recalibration_rows if row.decision == "held"]
    frontier_sectors = corpus.frontier_sectors()
    frontier_subsectors = _frontier_subsectors(corpus)
    speculative_subsectors = _speculative_subsectors(corpus)
    business_plans = list(bp.load_business_plans().values())
    return {
        "sector_count": len(corpus.sectors),
        "figure_count": len(fig_registry.FIGURE_ENTRIES),
        "frontier_sector_count": len(frontier_sectors),
        "frontier_subsector_count": len(frontier_subsectors),
        "speculative_subsector_count": len(speculative_subsectors),
        "frontier_capability_count": len(corpus.frontier_capabilities()),
        "evidence_records_count": len(corpus.evidence_records),
        "business_plan_count": len(business_plans),
        "business_plan_negative_npv_count": sum(1 for plan in business_plans if plan.npv() < 0),
        "source_type_count_official": source_counts["official"],
        "source_type_count_peer_reviewed": source_counts["peer_reviewed"],
        "source_type_count_filing": source_counts["filing"],
        "source_type_count_program_report": source_counts["program_report"],
        "source_type_count_trade_report": source_counts["trade_report"],
        "stale_source_count": sum(1 for row in freshness if row.is_stale),
        "current_source_count": sum(1 for row in freshness if not row.is_stale),
        "highest_evidence_gap_sector": highest_gap.sector_name,
        "highest_evidence_gap_score": highest_gap.priority_score,
        "evidence_gap_priority_sector_count": live_gap_count,
        "live_source_gap_count": live_gap_count,
        "field_product_proof_only_gap_count": field_product_gap_count,
        "sector_depth_lowest_sector": lowest_depth_row.sector_name,
        "sector_depth_lowest_score_pct": round(lowest_depth_row.depth_score * 100, 0),
        "sector_depth_lowest_next_lane": lowest_depth_row.next_depth_lane,
        "sector_depth_complete_sector_count": sum(
            1 for row in sector_depth_rows if row.next_depth_lane == "monitor"
        ),
        "sector_depth_live_gap_sector_count": len(sector_depth_live_rows),
        "sector_depth_top_next_lane": top_depth_lane,
        "sector_depth_top_next_lane_count": top_depth_lane_count,
        "method_validation_lane_count": len(method_rows),
        "method_validation_figure_count": len(
            {figure for row in method_rows for figure in row.figure_numbers}
        ),
        "method_validation_test_module_count": len(method_test_modules),
        "method_validation_engine_method_count": len(method_engine_methods),
        "method_validation_data_input_count": len(method_data_inputs),
        "method_validation_max_lane_figure_count": max(
            row.figure_count for row in method_coverage_rows
        ),
        "statistical_visualization_audit_lane_count": len(statistical_visual_rows),
        "statistical_visualization_scholarship_count": len(statistical_visual_keys),
        "statistical_visualization_channel_count": len(
            {channel for row in statistical_visual_scholarship_rows for channel in row.channels}
        ),
        "statistical_visualization_peer_reviewed_source_count": statistical_visual_source_counts[
            "peer_reviewed"
        ],
        "statistical_visualization_official_source_count": statistical_visual_source_counts[
            "official"
        ],
        "statistical_visualization_range_lane_count": sum(
            1 for row in statistical_visual_rows if row.range_or_distribution_disclosure
        ),
        "statistical_visualization_method_bound_lane_count": sum(
            1 for row in statistical_visual_rows if row.method_traceability
        ),
        "statistical_visualization_standard_count": len(statistical_visual_standard_rows),
        "statistical_visualization_three_source_standard_count": sum(
            1 for row in statistical_visual_standard_rows if row.source_count >= 3
        ),
        "statistical_visualization_two_source_floor_standard_count": sum(
            1 for row in statistical_visual_standard_rows if row.source_count == 2
        ),
        "statistical_visualization_four_source_standard_count": sum(
            1 for row in statistical_visual_standard_rows if row.source_count >= 4
        ),
        "statistical_visualization_three_source_floor_standard_count": sum(
            1 for row in statistical_visual_standard_rows if row.source_count == 3
        ),
        "statistical_visualization_five_source_standard_count": sum(
            1 for row in statistical_visual_standard_rows if row.source_count >= 5
        ),
        "statistical_visualization_four_source_floor_standard_count": sum(
            1 for row in statistical_visual_standard_rows if row.source_count == 4
        ),
        "statistical_visualization_top_standard": statistical_visual_standard_rows[
            0
        ].standard.replace("_", " "),
        "statistical_visualization_max_standard_source_count": max(
            row.source_count for row in statistical_visual_standard_rows
        ),
        "statistical_visualization_lane_strength_count": len(statistical_visual_lane_strength_rows),
        "statistical_visualization_max_lane_source_count": max(
            row.source_count for row in statistical_visual_lane_strength_rows
        ),
        "statistical_visualization_min_lane_source_count": min(
            row.source_count for row in statistical_visual_lane_strength_rows
        ),
        "statistical_visualization_disclosure_channel_depth_count": len(
            statistical_visual_channel_rows
        ),
        "statistical_visualization_max_channel_source_count": max(
            row.source_count for row in statistical_visual_channel_rows
        ),
        "statistical_visualization_min_channel_source_count": min(
            row.source_count for row in statistical_visual_channel_rows
        ),
        "statistical_visualization_deepest_disclosure_channel": statistical_visual_channel_rows[
            0
        ].channel.replace("_", " "),
        "statistical_visualization_gap_priority_count": len(statistical_visual_gap_rows),
        "statistical_visualization_live_gap_standard_count": len(statistical_visual_live_gap_rows),
        "statistical_visualization_top_gap_standard": (
            statistical_visual_live_gap_rows[0].standard.replace("_", " ")
            if statistical_visual_live_gap_rows
            else "none"
        ),
        "statistical_visualization_top_gap_score": (
            statistical_visual_live_gap_rows[0].priority_score
            if statistical_visual_live_gap_rows
            else 0
        ),
        "recalibration_decision_count": len(recalibration_rows),
        "recalibrated_metric_count": len(revised_recalibrations),
        "held_recalibration_count": len(held_recalibrations),
        "largest_recalibration_abs_pct": round(
            max(abs(row.pct_change) for row in revised_recalibrations) * 100,
            0,
        ),
        "total_market_2024_musd": round(corpus.total_market_2024(), 1),
        "total_market_2024_busd": round(corpus.total_market_2024() / 1000, 2),
        "net_total_market_2024_busd": round(corpus.net_total_market_2024() / 1000, 2),
        "net_overlap_haircut_pct": round(
            (1 - corpus.net_total_market_2024() / corpus.total_market_2024()) * 100,
            1,
        ),
        "total_market_2035_base_musd": round(corpus.total_market_2035_base(), 1),
        "total_market_2035_base_busd": round(corpus.total_market_2035_base() / 1000, 2),
        "base_expansion_multiple": round(
            corpus.total_market_2035_base() / corpus.total_market_2024(), 1
        ),
        "sum_of_tams_busd": round(avt.sum_of_tams_musd / 1000, 1),
        "tam_capped_2035_busd": round(avt.tam_capped_total_musd / 1000, 1),
        "tam_breach_count": len(avt.breaches),
        "tam_breach_pct": round((avt.uncapped_over_sum_tam - 1) * 100, 0),
        "scenario_ev_2035_busd": round(sev.expected_value_musd / 1000, 1),
        "feed_parity_year": feed_curve.parity_year(),
        "feed_parity_doublings": round(feed_curve.doublings_to_parity(), 1),
        "fastest_growing_sector": fg.name,
        "fastest_growing_cagr_pct": round(fg.cagr * 100, 1),
        "largest_sector_2024": lg.name,
        "largest_sector_2024_busd": round(lg.market_size_2024 / 1000, 2),
        "largest_projected_2035_sector": largest_2035.name,
        "largest_projected_2035_busd": round(
            largest_2035.market_size_2024 * (1 + largest_2035.cagr) ** HORIZON_YEARS / 1000,
            1,
        ),
        "tech_tree_nodes": corpus.tech_tree.number_of_nodes(),
        "tech_tree_edges": corpus.tech_tree.number_of_edges(),
        "tech_tree_critical_depth": tt.longest_chain_length(corpus.tech_tree),
        "horizon_years": HORIZON_YEARS,
        "fermi_feed_point_musd": round(feed.estimate(), 0),
        "fermi_feed_point_busd": round(feed.estimate() / 1000, 1),
        "fermi_feed_p10_busd": round(feed_mc.p10 / 1000, 1),
        "fermi_feed_p90_busd": round(feed_mc.p90 / 1000, 1),
        "fermi_feed_comonotonic_p50_busd": round(feed_comonotonic.p50 / 1000, 1),
        "fermi_feed_p10_musd": round(feed_mc.p10, 0),
        "fermi_feed_p50_musd": round(feed_mc.p50, 0),
        "fermi_feed_p90_musd": round(feed_mc.p90, 0),
        "fermi_edible_point_musd": round(edible.estimate(), 0),
        "fermi_edible_p10_musd": round(edible_mc.p10, 0),
        "fermi_edible_p50_musd": round(edible_mc.p50, 0),
        "fermi_edible_p90_musd": round(edible_mc.p90, 0),
        "fermi_bsf_point_musd": round(bsf.estimate(), 0),
        "fermi_bsf_p10_musd": round(bsf_mc.p10, 0),
        "fermi_bsf_p50_musd": round(bsf_mc.p50, 0),
        "fermi_bsf_p90_musd": round(bsf_mc.p90, 0),
        "fermi_pollination_point_musd": round(pollination.estimate(), 0),
        "fermi_pollination_p10_musd": round(pollination_mc.p10, 0),
        "fermi_pollination_p50_musd": round(pollination_mc.p50, 0),
        "fermi_pollination_p90_musd": round(pollination_mc.p90, 0),
        "fermi_frontier_point_musd": round(frontier_f.estimate(), 0),
        "fermi_frontier_p10_busd": round(frontier_mc.p10 / 1000, 2),
        "fermi_frontier_p90_busd": round(frontier_mc.p90 / 1000, 2),
        "fermi_feed_comonotonic_p10_busd": round(feed_comonotonic.p10 / 1000, 1),
        "fermi_feed_comonotonic_p90_busd": round(feed_comonotonic.p90 / 1000, 1),
        "fermi_feed_comonotonic_median_lift_pct": round(
            (feed_comonotonic.p50 / feed_mc.p50 - 1) * 100,
            1,
        ),
        "provenance_fact_pct": round(bd["FACT"] * 100, 1),
        "provenance_estimate_pct": round(bd["ESTIMATE"] * 100, 1),
        "provenance_model_pct": round(bd["MODEL"] * 100, 1),
        "sectors": [
            {
                "id": s.id,
                "name": s.name,
                "market_2024_busd": round(s.market_size_2024 / 1000, 2),
                "cagr_pct": round(s.cagr * 100, 1),
                "trl": s.trl,
                "market_2035_busd": round(
                    s.market_size_2024 * (1 + s.cagr) ** HORIZON_YEARS / 1000, 2
                ),
            }
            for s in corpus.sectors
        ],
        "sector_depth_rows": [
            {
                "id": row.sector_id,
                "name": row.sector_name,
                "depth_score_pct": round(row.depth_score * 100, 0),
                "lanes_passed": row.lanes_passed,
                "lanes_total": row.lanes_total,
                "subsectors": row.subsector_count,
                "capabilities": row.capability_count,
                "evidence_records": row.evidence_record_count,
                "evidence_topics": row.evidence_topic_count,
                "source_types": row.source_type_count,
                "strong_sources": row.strong_source_count,
                "fermi_models": row.fermi_model_count,
                "business_plans": row.business_plan_count,
                "frontier_burden": row.frontier_burden_count,
                "next_lane": row.next_depth_lane,
            }
            for row in sector_depth_rows
        ],
        "business_plans": [
            {
                "id": p.id,
                "name": p.name,
                "sector_label": p.sector.replace("_", " ").capitalize(),
                "gross_margin_pct": round(p.economics.gross_margin * 100, 0),
                "break_even_units": round(p.economics.break_even_units, 0),
                "npv_musd": round(p.npv(), 1),
                "irr_pct": round(p.irr() * 100, 1),
                "payback_years": round(p.payback_period(), 1),
                "profitability_index": round(p.profitability_index(), 2),
                "mirr_pct": round(p.mirr() * 100, 1),
                "npv_with_terminal_musd": round(p.npv_with_terminal(), 1),
                "pi_with_terminal": round(p.profitability_index_with_terminal(), 2),
            }
            for p in business_plans
        ],
        "aggregate_scenario_2035_busd": {
            k: round(v / 1000, 1)
            for k, v in zip(
                ("bear", "base", "bull"),
                (
                    agg_band.bear[-1],
                    agg_band.base[-1],
                    agg_band.bull[-1],
                ),
                strict=True,
            )
        },
        "top_attractiveness": [
            {"name": a.name, "score": round(a.score, 2)} for a in attractiveness[:5]
        ],
        "bottom_attractiveness": [
            {"name": a.name, "score": round(a.score, 2)} for a in attractiveness[-2:]
        ],
        "top_growth_share": [
            {"name": g.name, "growth_share_pct": round(g.growth_share * 100, 0)}
            for g in an.growth_contribution(corpus)[:3]
        ],
        "top_sensitivity": [
            {"sector_id": sector_id, "delta_busd": round(delta / 1000, 1)}
            for sector_id, delta in an.aggregate_cagr_sensitivity(corpus)[:3]
        ],
        "risk_adjusted_weights": [
            {
                "sector_id": sector_id,
                "weight_pct": round(weight * 100, 1),
            }
            for sector_id, weight in sorted(
                risk_weights.items(),
                key=lambda item: item[1],
                reverse=True,
            )
        ],
        "risk_adjusted_min_weight_pct": round(min(risk_weights.values()) * 100, 1),
        "aggregate_correlation_widening": round(
            an.aggregate_correlation_widening(corpus)["widening"], 2
        ),
        "portfolio_expected_return_pct": {k: round(v * 100, 1) for k, v in policy_returns.items()},
        "risk_adjusted_return_edge_pct": round(
            (policy_returns["risk_adjusted"] - policy_returns["equal"]) * 100,
            1,
        ),
        "market_concentration": {
            "hhi": round(mc["hhi"], 3),
            "hhi_normalized": round(mc["hhi_normalized"], 2),
            "effective_sectors": round(mc["effective_sectors"], 1),
            "max_share_pct": round(mc["max_share"] * 100, 0),
        },
        "risk_return_frontier": {
            "expected_return_pct": round(frontier["expected_return"] * 100, 1),
            "portfolio_composite_risk": round(frontier["portfolio_composite_risk"], 3),
            "return_per_risk": round(frontier["return_per_risk"], 2),
        },
        # ── E5 comprehensive pass: saturation timing + capability reach ──────
        **_build_saturation_reach_vars(corpus),
    }


def _frontier_subsectors(corpus: EntoTechCorpus) -> list[tuple[str, str]]:
    """Subsectors on the frontier: parent frontier sector or speculative market input."""
    rows: list[tuple[str, str]] = []
    for sector in corpus.sectors:
        for sub in sector.subsectors:
            confidence = sub.market_size_2024_metric.provenance.confidence
            if sector.frontier or confidence == "speculative":
                rows.append((sector.id, sub.id))
    return rows


def _speculative_subsectors(corpus: EntoTechCorpus) -> list[tuple[str, str]]:
    """Subsectors whose own market-size provenance is speculative."""
    return [
        (sector.id, sub.id)
        for sector in corpus.sectors
        for sub in sector.subsectors
        if sub.market_size_2024_metric.provenance.confidence == "speculative"
    ]


def _build_saturation_reach_vars(corpus: EntoTechCorpus) -> dict:
    """Engine-derived variables for the two new analytical methods."""
    sat = an.time_to_tam_saturation(corpus)
    reach = an.capability_reach_scores(corpus)

    # Soonest-saturating sector (first in the sorted list, which is already soonest-first)
    first = sat[0]
    # Count of sectors that do not saturate within the default horizon (2100)
    none_count = sum(1 for r in sat if r.saturation_year is None)

    # Top-reach capability node
    top_node, top_score = reach[0]

    return {
        "saturation_soonest_sector": first.name,
        "saturation_soonest_year": first.saturation_year,
        "saturation_none_count": none_count,
        "saturation_total_sectors": len(sat),
        "capability_reach_top_node": top_node.replace("_", " ").title(),
        "capability_reach_top_score": top_score,
    }


def to_markdown(v: dict) -> str:
    lines = [
        "# Generated manuscript variables",
        "",
        "> Auto-generated by `scripts/generate_manuscript_variables.py` from the YAML",
        "> corpus. Do not edit by hand. Every headline number traces here.",
        "",
        "| variable | value |",
        "| --- | --- |",
    ]
    _scalar_skip = {
        "sectors",
        "business_plans",
        "top_attractiveness",
        "bottom_attractiveness",
        "top_growth_share",
        "top_sensitivity",
        "risk_adjusted_weights",
        "sector_depth_rows",
    }
    for k, val in v.items():
        if k in _scalar_skip:
            continue
        lines.append(f"| `{k}` | {val} |")
    lines += [
        "",
        "## Per-sector",
        "",
        "| sector | 2024 ($B) | CAGR (%) | TRL | 2035 base ($B) |",
        "| --- | --- | --- | --- | --- |",
    ]
    for s in v["sectors"]:
        lines.append(
            f"| {s['name']} | {s['market_2024_busd']} | {s['cagr_pct']} | {s['trl']} | {s['market_2035_busd']} |"
        )
    lines += [
        "",
        "## Sector depth audit (engine-computed)",
        "",
        "| sector | depth score | lanes | records | topics | source types | Fermi models | plans | next lane |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for row in v["sector_depth_rows"]:
        lines.append(
            f"| {row['name']} | {row['depth_score_pct']:.0f}% | "
            f"{row['lanes_passed']}/{row['lanes_total']} | "
            f"{row['evidence_records']} | {row['evidence_topics']} | "
            f"{row['source_types']} | {row['fermi_models']} | "
            f"{row['business_plans']} | {row['next_lane']} |"
        )
    lines += [
        "",
        "## Business plans (engine-computed)",
        "",
        "| venture | gross margin | break-even (units) | NPV ($M) | IRR (%) | payback (yr) | PI |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for p in v["business_plans"]:
        lines.append(
            f"| {p['name']} | {p['gross_margin_pct']:.0f}% | {p['break_even_units']:,.0f} | "
            f"{p['npv_musd']} | {p['irr_pct']} | {p['payback_years']} | {p['profitability_index']} |"
        )
    return "\n".join(lines) + "\n"


def evidence_register_markdown(records: list[ev.EvidenceRecord]) -> str:
    """Render the general evidence register as a manuscript-ready table."""
    lines = [
        "| Topic | Evidence | Source | Diligence use |",
        "| --- | --- | --- | --- |",
    ]
    for r in records:
        value = _evidence_value(r)
        statement = f"{r.statement} {value}".strip()
        lines.append(
            "| "
            f"{_escape_table(r.topic)} | "
            f"{_escape_table(statement)} | "
            f"[{r.source_key}]({r.source_url}) ({r.source_type}, {r.tag}, {r.confidence}) | "
            f"{_escape_table(r.paper_use)} |"
        )
    return "\n".join(lines) + "\n"


def _evidence_value(record: ev.EvidenceRecord) -> str:
    if record.value is None:
        return ""
    unit = f" {record.unit.replace('_', ' ')}" if record.unit else ""
    return f"(Recorded value: {record.value}{unit}.)"


def _escape_table(text: object) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def main() -> int:
    corpus = EntoTechCorpus.load()
    variables = build_variables(corpus)
    out_dir = MANUSCRIPT_DIR / "_generated"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "variables.json").write_text(json.dumps(variables, indent=2), encoding="utf-8")
    (out_dir / "variables.md").write_text(to_markdown(variables), encoding="utf-8")
    (out_dir / "evidence_register.md").write_text(
        evidence_register_markdown(corpus.evidence_records),
        encoding="utf-8",
    )
    from entotech import figures as figs

    (out_dir / "list_of_figures.md").write_text(figs.list_of_figures_markdown(), encoding="utf-8")
    print(out_dir / "variables.json")
    print(out_dir / "variables.md")
    print(out_dir / "evidence_register.md")
    print(out_dir / "list_of_figures.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
