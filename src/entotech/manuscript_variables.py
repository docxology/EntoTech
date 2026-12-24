"""Generate manuscript variables from the corpus (single source of truth).

Writes ``docs/manuscript/_generated/variables.{json,md}`` so the manuscript never
hand-types a number — every headline figure is derived here from the YAML data.
"""

from __future__ import annotations

import math
from collections import Counter
from typing import TypedDict

from entotech import analysis as an
from entotech import biomimetics as bm
from entotech import business_plan as bp
from entotech import figures
from entotech import learning_curve as lc
from entotech import tech_tree as tt
from entotech.corpus import HORIZON_YEARS, EntoTechCorpus
from entotech.methodology import (
    BASE_YEAR,
    EVIDENCE_AS_OF,
    HISTORICAL_PRE1500_CUTOFF_YEAR,
    HISTORICAL_PRE1900_CUTOFF_YEAR,
    HISTORICAL_SOURCE_ERA_BANDS,
    HORIZON_YEAR,
    SIMULATION_CONFIDENCE_LEVEL,
    SIMULATION_DEFAULT_SEED,
    SIMULATION_FERMI_SAMPLE_SIZE,
    SIMULATION_QUANTILE_METHOD,
)

# Canonical Monte-Carlo convention for every §6.1 Fermi band. All band cells in
# the manuscript are reproduced from these exact parameters; recomputing with a
# different seed/n produces different percentiles (and spurious staleness flags),
# so the convention is named here once and reused for all models. The configured
# seed is the project's standing convention — the same seed the feed-distribution figure (fig 5),
# the correlation-band figure (fig 17), and the binding test in
# tests/test_manuscript_consistency.py all use, so the table, figures, and
# variables.json can never drift onto different seeds.
FERMI_MC_SEED = SIMULATION_DEFAULT_SEED
FERMI_MC_N = SIMULATION_FERMI_SAMPLE_SIZE
HISTORICAL_TOPIC = "premodern_entotech_history"


def _rounded_finite(value: float, digits: int) -> float | None:
    return round(value, digits) if math.isfinite(value) else None


def _payback_label(value: float | None) -> str:
    return f"{value:g} y" if value is not None else "not reached"


def _historical_source_date_label(year: int, unit: str | None) -> str:
    prefix = "c. " if unit == "circa_source_year" else ""
    return f"{prefix}{abs(year)} BCE" if year < 0 else f"{prefix}{year}"


def _build_historical_source_era_rows(
    chronology_rows: list[HistoricalChronologyRow],
) -> list[dict]:
    era_rows = []
    for era in HISTORICAL_SOURCE_ERA_BANDS:
        label, start_year, end_year, reading = (
            era.label,
            era.start_year,
            era.end_year,
            era.reading,
        )
        rows = [row for row in chronology_rows if start_year <= row["source_year"] <= end_year]
        if not rows:
            continue
        first_date = rows[0]["date"]
        last_date = rows[-1]["date"]
        era_rows.append(
            {
                "date_band": f"{first_date}-{last_date}" if first_date != last_date else first_date,
                "era": label,
                "source_count": len(rows),
                "source_keys": [row["source_key"] for row in rows],
                "sources": [
                    {"source_key": row["source_key"], "source_url": row["source_url"]}
                    for row in rows
                ],
                "reading": reading,
            }
        )
    return era_rows


class HistoricalChronologyRow(TypedDict):
    """One dated historical evidence row in the generated chronology."""

    date: str
    source_key: str
    source_url: str
    source_year: int
    calendar_year: int
    historical_function: str
    entotech_reading: str


def _build_historical_source_vars(corpus: EntoTechCorpus) -> dict:
    records = [record for record in corpus.evidence_records if record.topic == HISTORICAL_TOPIC]
    chronology_rows: list[HistoricalChronologyRow] = []
    for record in sorted(
        records, key=lambda r: r.value_as_int() if r.value is not None else math.inf
    ):
        if record.value is None:
            raise ValueError(f"{record.id} needs a source year for historical chronology")
        year = record.value_as_int()
        chronology_rows.append(
            {
                "date": _historical_source_date_label(year, record.unit),
                "source_key": record.source_key,
                "source_url": record.source_url,
                "source_year": year,
                "calendar_year": abs(year),
                "historical_function": record.statement,
                "entotech_reading": record.paper_use,
            }
        )
    pre1500_rows = [
        row for row in chronology_rows if row["source_year"] < HISTORICAL_PRE1500_CUTOFF_YEAR
    ]
    pre1900_rows = [
        row for row in chronology_rows if row["source_year"] < HISTORICAL_PRE1900_CUTOFF_YEAR
    ]
    era_rows = _build_historical_source_era_rows(pre1900_rows)
    return {
        "historical_source_count": len(chronology_rows),
        "historical_source_first_date": (chronology_rows[0]["date"] if chronology_rows else "none"),
        "historical_source_last_date": (chronology_rows[-1]["date"] if chronology_rows else "none"),
        "historical_source_chronology_rows": chronology_rows,
        "pre1500_source_count": len(pre1500_rows),
        "pre1500_source_first_date": pre1500_rows[0]["date"] if pre1500_rows else "none",
        "pre1500_source_last_date": pre1500_rows[-1]["date"] if pre1500_rows else "none",
        "pre1500_source_chronology_rows": pre1500_rows,
        "pre1900_source_count": len(pre1900_rows),
        "pre1900_source_first_date": pre1900_rows[0]["date"] if pre1900_rows else "none",
        "pre1900_source_last_date": pre1900_rows[-1]["date"] if pre1900_rows else "none",
        "pre1900_source_chronology_rows": pre1900_rows,
        "pre1900_source_era_rows": era_rows,
    }


def build_variables(corpus: EntoTechCorpus) -> dict:
    fg = corpus.fastest_growing_sector()
    lg = corpus.largest_sector_2024()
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
    aggregate_mc = an.aggregate_projection_mc(corpus, seed=SIMULATION_DEFAULT_SEED)
    aggregate_mc_diagnostics = an.aggregate_projection_mc_diagnostics(aggregate_mc)
    agg_band = an.aggregate_scenario_band(corpus)
    mc = an.market_concentration(corpus)
    frontier = an.corpus_risk_return_frontier(corpus)
    avt = an.aggregate_vs_tam(corpus)
    sev = an.scenario_expected_value(corpus)
    attractiveness_rows = an.sector_attractiveness(corpus)
    growth_rows = an.growth_contribution(corpus)
    sensitivity_rows = dict(an.aggregate_cagr_sensitivity(corpus))
    growth_by_id = {row.sector_id: row for row in growth_rows}
    attractiveness_by_id = {row.sector_id: row for row in attractiveness_rows}
    risk_adjusted_weights = an.portfolio_allocation(corpus)
    portfolio_returns = an.portfolio_expected_returns(corpus)
    overlap_surface = corpus.overlap_scenario_surface()
    portfolio_sensitivity = an.portfolio_ranking_sensitivity(corpus)
    base_overlap = overlap_surface["base_overlap"]
    feed_curve = lc.load_learning_curves()["insect_feed_meal"]
    feed_scale = next(
        (record for record in corpus.evidence_records if record.id == "alltech_feed_scale_2025"),
        None,
    )
    if (
        feed_scale is None
        or feed_scale.unit != "billion_metric_tons_global_feed_2024"
        or not isinstance(feed_scale.value, (int, float))
        or isinstance(feed_scale.value, bool)
        or not math.isfinite(feed_scale.value)
    ):
        raise ValueError("The feed-scale evidence requires a finite value in billion metric tons")
    plans = list(bp.load_business_plans().values())
    plan_by_id = {plan.id: plan for plan in plans}
    best_irr_plan = max(plans, key=lambda plan: plan.irr())
    feed_plan = plan_by_id["bsf_feed_plant"]
    biomimetic_summary = corpus.biomimetic_summary()
    source_reconciliation_summary = corpus.source_reconciliation_summary()
    return {
        "sector_count": len(corpus.sectors),
        "frontier_sector_count": len(corpus.frontier_sectors()),
        "base_year": BASE_YEAR,
        "horizon_year": HORIZON_YEAR,
        "total_market_2024_musd": round(corpus.total_market_2024(), 1),
        "total_market_2024_busd": round(corpus.total_market_2024() / 1000, 2),
        "net_total_market_2024_busd": round(corpus.net_total_market_2024() / 1000, 2),
        "overlap_base_raw_net_market_2024_busd": round(base_overlap.raw_net_musd / 1000, 2),
        "overlap_base_clamped_net_market_2024_busd": round(base_overlap.clamped_net_musd / 1000, 2),
        "overlap_base_pairwise_deduction_busd": round(
            base_overlap.pairwise_deduction_musd / 1000, 2
        ),
        "overlap_base_higher_order_addback_busd": round(
            base_overlap.higher_order_addback_musd / 1000, 2
        ),
        "overlap_base_clamp_activated": base_overlap.clamp_activated,
        "overlap_scenario_rows": [
            {
                "scenario_id": result.scenario_id,
                "gross_busd": round(result.gross_musd / 1000, 2),
                "pairwise_deduction_busd": round(result.pairwise_deduction_musd / 1000, 2),
                "higher_order_addback_busd": round(result.higher_order_addback_musd / 1000, 2),
                "raw_net_busd": round(result.raw_net_musd / 1000, 2),
                "clamped_net_busd": round(result.clamped_net_musd / 1000, 2),
                "clamp_activated": result.clamp_activated,
                "dependence": result.dependence,
            }
            for result in overlap_surface.values()
        ],
        "total_market_2035_base_musd": round(corpus.total_market_2035_base(), 1),
        "total_market_2035_base_busd": round(corpus.total_market_2035_base() / 1000, 2),
        "fastest_growing_2035_busd": round(fg.projected(HORIZON_YEARS) / 1000, 1),
        "sum_of_tams_busd": round(avt.sum_of_tams_musd / 1000, 1),
        "tam_capped_2035_busd": round(avt.tam_capped_total_musd / 1000, 1),
        "tam_breach_count": len(avt.breaches),
        "tam_aggregate_gap_pct": round((avt.uncapped_over_sum_tam - 1) * 100, 0),
        "scenario_ev_2035_busd": round(sev.expected_value_musd / 1000, 1),
        "scenario_bear_2035_busd": round(agg_band.bear[-1] / 1000, 1),
        "scenario_base_2035_busd": round(agg_band.base[-1] / 1000, 1),
        "scenario_bull_2035_busd": round(agg_band.bull[-1] / 1000, 1),
        "monte_carlo_sample_size": aggregate_mc_diagnostics.n,
        "monte_carlo_diagnostic_batch_count": aggregate_mc_diagnostics.batch_count,
        "monte_carlo_quantile_method": SIMULATION_QUANTILE_METHOD,
        "simulation_confidence_level_pct": round(SIMULATION_CONFIDENCE_LEVEL * 100, 0),
        "monte_carlo_relative_mcse_pct": round(aggregate_mc_diagnostics.relative_mcse * 100, 2),
        "monte_carlo_error_interval_low_busd": round(
            aggregate_mc_diagnostics.interval_low / 1000, 2
        ),
        "monte_carlo_error_interval_high_busd": round(
            aggregate_mc_diagnostics.interval_high / 1000, 2
        ),
        "monte_carlo_max_relative_quantile_spread_pct": round(
            aggregate_mc_diagnostics.max_relative_quantile_spread * 100, 2
        ),
        "monte_carlo_precision_gate": "PASS" if aggregate_mc_diagnostics.converged else "REVIEW",
        "global_compound_feed_2024_bt": feed_scale.value,
        "feed_horizon_unit_cost_usd_per_t": round(feed_curve.cost_in_year(HORIZON_YEAR)),
        "feed_parity_year": feed_curve.parity_year(),
        "feed_parity_doublings": round(feed_curve.doublings_to_parity(), 1),
        "fastest_growing_sector": fg.name,
        "fastest_growing_cagr_pct": round(fg.cagr * 100, 1),
        "largest_sector_2024": lg.name,
        "largest_sector_2024_busd": round(lg.market_size_2024 / 1000, 2),
        "tech_tree_nodes": corpus.tech_tree.number_of_nodes(),
        "tech_tree_edges": corpus.tech_tree.number_of_edges(),
        "tech_tree_critical_depth": tt.longest_chain_length(corpus.tech_tree),
        "biomimetics_principle_count": biomimetic_summary["principle_count"],
        "biomimetics_physical_bound_count": biomimetic_summary["bound_count"],
        "biomimetics_capability_count": biomimetic_summary["capability_count"],
        "biomimetics_sector_count": biomimetic_summary["sector_count"],
        "biomimetics_min_capability_trl": biomimetic_summary["min_capability_trl"],
        "biomimetics_transfer_status_counts": biomimetic_summary["transfer_status_counts"],
        "biomimetics_principles": [
            {
                "id": principle.id,
                "name": principle.name,
                "morphology_layer": principle.morphology_layer,
                "transfer_status": principle.transfer_status,
                "min_trl": min(
                    corpus.tech_tree.nodes[capability_id]["trl"]
                    for capability_id in principle.capability_ids
                ),
                "capability_ids": list(principle.capability_ids),
                "sector_ids": list(principle.sector_ids),
                "evidence_keys": list(principle.evidence_keys),
                "evidence_count": len(principle.evidence_keys),
                "sector_count": len(principle.sector_ids),
                "bound_count": len(principle.formal_bound_ids),
            }
            for principle in corpus.biomimetics.principles
        ],
        "biomimetics_physical_bound_rows": bm.physical_bound_rows(corpus.biomimetics),
        "source_reconciliation_total": source_reconciliation_summary["total"],
        "source_reconciliation_accessible_count": source_reconciliation_summary["accessible_count"],
        "source_reconciliation_unresolved_count": source_reconciliation_summary["unresolved_count"],
        "source_reconciliation_status_counts": source_reconciliation_summary["status_counts"],
        "source_reconciliation_publisher_count": source_reconciliation_summary["publisher_count"],
        "source_reconciliation_rows": [
            {
                "citation_key": advisory.citation_key,
                "publisher": advisory.publisher,
                "report_title": advisory.report_title,
                "edition": advisory.edition,
                "claim_summary": advisory.claim_summary,
                "claim_kind": advisory.claim_kind,
                "access_status": advisory.access_status,
                "http_status": advisory.http_status,
                "reconciliation": advisory.reconciliation,
            }
            for advisory in corpus.source_reconciliation.advisories
        ],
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
        "provenance_fact_pct": round(bd["FACT"] * 100, 1),
        "provenance_estimate_pct": round(bd["ESTIMATE"] * 100, 1),
        "provenance_model_pct": round(bd["MODEL"] * 100, 1),
        "best_near_term_plan_name": best_irr_plan.name,
        "best_near_term_sector_name": corpus.sector_by_id(best_irr_plan.sector).name,
        "best_near_term_irr_pct": round(best_irr_plan.irr() * 100, 1),
        "best_near_term_profitability_index": round(best_irr_plan.profitability_index(), 2),
        "best_near_term_payback_label": _payback_label(
            _rounded_finite(best_irr_plan.payback_period(), 1)
        ),
        "feed_plan_gross_margin_pct": round(feed_plan.economics.gross_margin * 100, 0),
        "feed_plan_irr_pct": round(feed_plan.irr() * 100, 1),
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
        "sector_metrics_by_id": {
            s.id: {
                "market_2024_busd": round(s.market_size_2024 / 1000, 2),
                "cagr_pct": round(s.cagr * 100, 1),
                "trl": s.trl,
                "subsectors": {
                    sub.id: {
                        "market_2024_busd": round(sub.market_size_2024 / 1000, 2),
                        "cagr_pct": round(sub.cagr * 100, 1),
                    }
                    for sub in s.subsectors
                },
            }
            for s in corpus.sectors
        },
        "business_plans": [
            {
                "id": p.id,
                "name": p.name,
                "sector_label": p.sector.replace("_", " ").capitalize(),
                "gross_margin_pct": round(p.economics.gross_margin * 100, 0),
                "break_even_units": round(p.economics.break_even_units, 0),
                "npv_musd": round(p.npv(), 1),
                "irr_pct": round(p.irr() * 100, 1),
                "payback_years": _rounded_finite(p.payback_period(), 1),
                "payback_label": _payback_label(_rounded_finite(p.payback_period(), 1)),
                "profitability_index": round(p.profitability_index(), 2),
                "mirr_pct": round(p.mirr() * 100, 1),
                "npv_with_terminal_musd": round(p.npv_with_terminal(), 1),
                "pi_with_terminal": round(p.profitability_index_with_terminal(), 2),
            }
            for p in plans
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
            {"name": a.name, "score": round(a.score, 2)} for a in attractiveness_rows[:3]
        ],
        "top_attractiveness_score": round(attractiveness_rows[0].score, 2),
        "second_attractiveness_score": round(attractiveness_rows[1].score, 2),
        "attractiveness_scores_by_sector": {
            sector_id: round(row.score, 2) for sector_id, row in attractiveness_by_id.items()
        },
        "bioluminescent_attractiveness_score": round(
            attractiveness_by_id["bioluminescent_novelty"].score, 2
        ),
        "top_growth_share": [
            {"name": g.name, "growth_share_pct": round(g.growth_share * 100, 0)}
            for g in growth_rows[:3]
        ],
        "feed_growth_share_pct": round(growth_by_id["insect_feed"].growth_share * 100, 0),
        "structural_growth_share_pct": round(
            growth_by_id["structural_pest_control"].growth_share * 100, 0
        ),
        "insect_food_growth_share_pct": round(growth_by_id["insect_food"].growth_share * 100, 0),
        "top_three_growth_share_pct": round(
            sum(row.growth_share for row in growth_rows[:3]) * 100, 0
        ),
        "feed_cagr_sensitivity_busd": round(sensitivity_rows["insect_feed"] / 1000, 1),
        "sericulture_cagr_sensitivity_busd": round(
            sensitivity_rows["sericulture_biomaterials"] / 1000, 1
        ),
        "structural_cagr_sensitivity_busd": round(
            sensitivity_rows["structural_pest_control"] / 1000, 1
        ),
        "risk_adjusted_feed_weight_pct": round(risk_adjusted_weights["insect_feed"] * 100, 0),
        "risk_adjusted_food_weight_pct": round(risk_adjusted_weights["insect_food"] * 100, 0),
        "risk_adjusted_biocontrol_weight_pct": round(risk_adjusted_weights["biocontrol"] * 100, 0),
        "portfolio_equal_return_pct": round(portfolio_returns["equal"] * 100, 1),
        "portfolio_market_cap_return_pct": round(portfolio_returns["market_cap"] * 100, 1),
        "portfolio_risk_adjusted_return_pct": round(portfolio_returns["risk_adjusted"] * 100, 1),
        "portfolio_risk_adjusted_uplift_pct": round(
            (portfolio_returns["risk_adjusted"] - portfolio_returns["equal"]) * 100, 1
        ),
        "portfolio_sensitivity_rows": [
            {
                "parameter": row.parameter,
                "value": row.value,
                "top_sector_id": row.top_sector_id,
                "top_weight_pct": round(dict(row.allocation)[row.top_sector_id] * 100, 1),
                "ranking": list(row.ranking),
                "allocation": [
                    {"sector_id": sector_id, "weight_pct": round(weight * 100, 1)}
                    for sector_id, weight in row.allocation
                ],
            }
            for row in portfolio_sensitivity
        ],
        "portfolio_composite_risk": round(frontier["portfolio_composite_risk"], 2),
        "market_effective_sectors": round(mc["effective_sectors"], 1),
        "market_largest_share_pct": round(mc["max_share"] * 100, 0),
        "aggregate_correlation_widening": round(
            an.aggregate_correlation_widening(corpus)["widening"], 2
        ),
        "portfolio_expected_return_pct": {
            k: round(v * 100, 1) for k, v in an.portfolio_expected_returns(corpus).items()
        },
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
        **_build_historical_source_vars(corpus),
        "source_values": {
            record.id: {key: detail.value for key, detail in record.source_values.items()}
            for record in corpus.evidence_records
            if record.source_values
        },
        **_build_saturation_reach_vars(corpus),
        **_build_sector_depth_vars(corpus),
        **_build_evidence_quality_vars(corpus),
        **_build_method_visualization_vars(corpus),
    }


def _build_saturation_reach_vars(corpus: EntoTechCorpus) -> dict:
    """Engine-derived variables for the two new analytical methods."""
    sat = an.time_to_tam_saturation(corpus)
    reach = an.capability_reach_scores(corpus)

    # Soonest-saturating sector (first in the sorted list, which is already soonest-first)
    first = sat[0]
    # Count of sectors that do not saturate within the configured search horizon.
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


def _build_sector_depth_vars(corpus: EntoTechCorpus) -> dict:
    rows = an.sector_depth_audit(corpus)
    incomplete = [row for row in rows if not row.complete]
    next_lane_counts = Counter(row.next_lane for row in incomplete)
    weakest = rows[0]
    top_gap, top_gap_count = (
        next_lane_counts.most_common(1)[0] if next_lane_counts else ("monitor", 0)
    )
    status_sentence = (
        f"The most common next lane is {top_gap} across {top_gap_count} sectors."
        if incomplete
        else (
            "No sector currently has a missing local depth lane; `monitor` is the "
            "generated status, not a remediation claim."
        )
    )
    return {
        "sector_depth_complete_count": sum(1 for row in rows if row.complete),
        "sector_depth_total_count": len(rows),
        "sector_depth_incomplete_count": len(incomplete),
        "sector_depth_weakest_sector": weakest.name,
        "sector_depth_weakest_score_pct": round(weakest.depth_score * 100, 0),
        "sector_depth_top_gap_lane": top_gap,
        "sector_depth_top_gap_count": top_gap_count,
        "sector_depth_status_sentence": status_sentence,
        "sector_depth_rows": [
            {
                "sector_id": row.sector_id,
                "name": row.name,
                "depth_score_pct": round(row.depth_score * 100, 0),
                "passed_lanes": row.passed_lanes,
                "total_lanes": row.total_lanes,
                "evidence_record_count": row.evidence_record_count,
                "evidence_topic_count": row.evidence_topic_count,
                "source_type_count": row.source_type_count,
                "strong_source_count": row.strong_source_count,
                "fermi_model_count": row.fermi_model_count,
                "business_plan_count": row.business_plan_count,
                "next_lane": row.next_lane,
            }
            for row in rows
        ],
    }


def _build_evidence_quality_vars(corpus: EntoTechCorpus) -> dict:
    # Anchor the audit AND its emitted label to the configured snapshot date so a
    # dated bundle is bit-reproducible (the as_of lives in methodology.yaml, not
    # the wall clock). Fail closed if the snapshot is unconfigured: falling back to
    # the wall clock would silently break the reproducibility contract.
    if EVIDENCE_AS_OF is None:
        raise RuntimeError(
            "methodology.yaml 'as_of' must be configured for manuscript variable "
            "generation; refusing to fall back to the wall clock"
        )
    snapshot = EVIDENCE_AS_OF
    rows = an.evidence_quality_audit(corpus, as_of=snapshot)
    weakest = rows[0]
    return {
        "evidence_quality_as_of": snapshot.isoformat(),
        "evidence_quality_weakest_sector": weakest.name,
        "evidence_quality_weakest_score_pct": round(weakest.quality_score * 100, 0),
        "evidence_quality_total_stale_records": sum(row.stale_record_count for row in rows),
        "evidence_quality_total_gate_records": sum(row.gate_topic_count for row in rows),
        "evidence_quality_rows": [
            {
                "sector_id": row.sector_id,
                "name": row.name,
                "quality_score_pct": round(row.quality_score * 100, 0),
                "record_count": row.record_count,
                "topic_count": row.topic_count,
                "source_type_count": row.source_type_count,
                "stale_record_count": row.stale_record_count,
                "gate_topic_count": row.gate_topic_count,
            }
            for row in rows
        ],
    }


def _build_method_visualization_vars(corpus: EntoTechCorpus) -> dict:
    """Engine-derived variables for method and visualization contract audits."""
    method_rows = an.method_validation_matrix(corpus)
    method_engine_methods = {method for row in method_rows for method in row.engine_methods}
    method_data_inputs = {data_input for row in method_rows for data_input in row.data_inputs}
    method_coverage_rows = an.method_lane_coverage_summary(corpus)
    visualization_scholarship_rows = an.visualization_scholarship_rows()
    visualization_standard_rows = an.visualization_scholarship_standard_summary()
    visualization_lane_strength_rows = an.statistical_visualization_lane_strength(corpus)
    visualization_channel_rows = an.visualization_disclosure_channel_summary(corpus)
    visualization_gap_rows = an.visualization_scholarship_gap_priorities()
    visualization_live_gap_rows = [row for row in visualization_gap_rows if row.priority_score > 0]

    return {
        "method_validation_lane_count": len(method_rows),
        "method_validation_figure_count": len(figures.FIGURE_ENTRIES),
        "method_validation_test_module_count": len(
            {module for row in method_rows for module in row.test_modules}
        ),
        "method_validation_engine_method_count": len(method_engine_methods),
        "method_validation_data_input_count": len(method_data_inputs),
        "method_validation_max_lane_figure_count": max(
            row.figure_count for row in method_coverage_rows
        ),
        "statistical_visualization_scholarship_count": len(visualization_scholarship_rows),
        "statistical_visualization_channel_count": len(
            {channel for row in visualization_scholarship_rows for channel in row.channels}
        ),
        "statistical_visualization_peer_reviewed_source_count": sum(
            1 for row in visualization_scholarship_rows if row.source_type == "peer_reviewed"
        ),
        "statistical_visualization_official_source_count": sum(
            1 for row in visualization_scholarship_rows if row.source_type == "official"
        ),
        "statistical_visualization_standard_count": len(visualization_standard_rows),
        "statistical_visualization_three_source_standard_count": sum(
            1 for row in visualization_standard_rows if row.source_count >= 3
        ),
        "statistical_visualization_two_source_floor_standard_count": sum(
            1 for row in visualization_standard_rows if row.source_count == 2
        ),
        "statistical_visualization_four_source_standard_count": sum(
            1 for row in visualization_standard_rows if row.source_count >= 4
        ),
        "statistical_visualization_three_source_floor_standard_count": sum(
            1 for row in visualization_standard_rows if row.source_count == 3
        ),
        "statistical_visualization_five_source_standard_count": sum(
            1 for row in visualization_standard_rows if row.source_count >= 5
        ),
        "statistical_visualization_four_source_floor_standard_count": sum(
            1 for row in visualization_standard_rows if row.source_count == 4
        ),
        "statistical_visualization_top_standard": visualization_standard_rows[0].standard.replace(
            "_", " "
        ),
        "statistical_visualization_max_standard_source_count": max(
            row.source_count for row in visualization_standard_rows
        ),
        "statistical_visualization_lane_strength_count": len(visualization_lane_strength_rows),
        "statistical_visualization_max_lane_source_count": max(
            row.source_count for row in visualization_lane_strength_rows
        ),
        "statistical_visualization_min_lane_source_count": min(
            row.source_count for row in visualization_lane_strength_rows
        ),
        "statistical_visualization_disclosure_channel_depth_count": len(visualization_channel_rows),
        "statistical_visualization_max_channel_source_count": max(
            row.source_count for row in visualization_channel_rows
        ),
        "statistical_visualization_min_channel_source_count": min(
            row.source_count for row in visualization_channel_rows
        ),
        "statistical_visualization_deepest_disclosure_channel": visualization_channel_rows[
            0
        ].channel.replace("_", " "),
        "statistical_visualization_gap_priority_count": len(visualization_gap_rows),
        "statistical_visualization_live_gap_standard_count": len(visualization_live_gap_rows),
        "statistical_visualization_top_gap_standard": (
            visualization_live_gap_rows[0].standard.replace("_", " ")
            if visualization_live_gap_rows
            else "none"
        ),
        "statistical_visualization_top_gap_score": (
            visualization_live_gap_rows[0].priority_score if visualization_live_gap_rows else 0
        ),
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
        "sector_depth_rows",
        "evidence_quality_rows",
        "source_values",
        "historical_source_chronology_rows",
        "pre1500_source_chronology_rows",
        "pre1900_source_chronology_rows",
        "pre1900_source_era_rows",
        "top_attractiveness",
        "top_growth_share",
        "overlap_scenario_rows",
        "portfolio_sensitivity_rows",
        "biomimetics_principles",
        "biomimetics_physical_bound_rows",
        "source_reconciliation_rows",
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
            f"| {s['name']} | {s['market_2024_busd']} | {s['cagr_pct']} | "
            f"{s['trl']} | {s['market_2035_busd']} |"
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
            f"{p['npv_musd']} | {p['irr_pct']} | {p['payback_label']} | "
            f"{p['profitability_index']} |"
        )
    lines += [
        "",
        "## Sector-depth audit (engine-computed)",
        "",
        "| sector | score | lanes | evidence | topics | source types | "
        "Fermi models | plans | next lane |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for row in v["sector_depth_rows"]:
        lines.append(
            f"| {row['name']} | {row['depth_score_pct']:.0f}% | "
            f"{row['passed_lanes']}/{row['total_lanes']} | "
            f"{row['evidence_record_count']} | {row['evidence_topic_count']} | "
            f"{row['source_type_count']} | {row['fermi_model_count']} | "
            f"{row['business_plan_count']} | {row['next_lane']} |"
        )
    lines += [
        "",
        "## Overlap scenario surface (engine-computed)",
        "",
        "| scenario | gross ($B) | pairwise deduction ($B) | higher-order addback ($B) | "
        "raw net ($B) | clamped net ($B) | clamp | dependence |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |",
    ]
    for row in v["overlap_scenario_rows"]:
        lines.append(
            f"| {row['scenario_id']} | {row['gross_busd']} | {row['pairwise_deduction_busd']} | "
            f"{row['higher_order_addback_busd']} | {row['raw_net_busd']} | "
            f"{row['clamped_net_busd']} | {row['clamp_activated']} | {row['dependence']} |"
        )
    lines += [
        "",
        "## Portfolio ranking sensitivity (engine-computed)",
        "",
        "| parameter | value | top sector | top weight (%) | ranking (top three) |",
        "| --- | ---: | --- | ---: | --- |",
    ]
    for row in v["portfolio_sensitivity_rows"]:
        ranking = " > ".join(row["ranking"][:3])
        lines.append(
            f"| {row['parameter']} | {row['value']} | {row['top_sector_id']} | "
            f"{row['top_weight_pct']} | {ranking} |"
        )
    lines += [
        "",
        "## Pre-1900 source date map (engine-computed)",
        "",
        "| date band | era | source count | citations | reading |",
        "| ---: | --- | ---: | --- | --- |",
    ]
    for row in v["pre1900_source_era_rows"]:
        citations = ", ".join(
            f"[{source['source_key']}]({source['source_url']})" for source in row["sources"]
        )
        lines.append(
            f"| {row['date_band']} | {row['era']} | {row['source_count']} | "
            f"{citations} | {row['reading']} |"
        )
    lines += [
        "",
        "## Pre-1900 source chronology (engine-computed)",
        "",
        "| date | source | source year | historical function | EntoTech reading |",
        "| ---: | --- | ---: | --- | --- |",
    ]
    for row in v["pre1900_source_chronology_rows"]:
        lines.append(
            f"| {row['date']} | [{row['source_key']}]({row['source_url']}) | "
            f"{row['source_year']} | {row['historical_function']} | "
            f"{row['entotech_reading']} |"
        )
    return "\n".join(lines) + "\n"
