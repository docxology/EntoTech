"""Bind hand-typed manuscript tables to the engine so they cannot silently drift.

A review found the §8.1 payback cells had already drifted from the engine
(3.3/4.3 typed vs 3.2/4.2 computed). These tests parse the actual manuscript
tables and assert every cell matches the engine-generated source of truth.
"""

from __future__ import annotations

import math
import re

import pytest
import yaml

from entotech import business_plan as bp
from entotech import manuscript_build, manuscript_variables
from entotech.corpus import HORIZON_YEARS, EntoTechCorpus
from entotech.fermi import load_fermi_models
from entotech.methodology import SIMULATION_DEFAULT_SEED, SIMULATION_FERMI_SAMPLE_SIZE
from entotech.project_paths import MANUSCRIPT_DIR, SOURCE_RECONCILIATION_YAML

BP_MD = MANUSCRIPT_DIR / "08_business_plans.md"
SECTOR_MD = MANUSCRIPT_DIR / "03_sector_landscape.md"
FERMI_MD = MANUSCRIPT_DIR / "06_fermi_estimation.md"

# The §6.1 "The models" table lists four Fermi models, in this order. The fifth
# engine model (acoustic_abatement, FRONTIER) is intentionally not in that table.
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
    plan_names = {plan.name for plan in plans}
    plan_rows = [r for r in rows if len(r) == 8 and r[0] in plan_names]
    assert len(plan_rows) >= len(plans), "could not locate the §8.1 plan rows"
    plan_rows = plan_rows[: len(plans)]
    for plan, row in zip(plans, plan_rows, strict=True):
        _venture, _sector, gm, _be, npv, irr, payback, pi = row
        e = plan.economics
        assert _num(gm) == pytest.approx(round(e.gross_margin * 100, 0)), f"{plan.id} GM"
        assert _num(npv) == pytest.approx(round(plan.npv(), 1), abs=0.05), f"{plan.id} NPV"
        assert _num(irr) == pytest.approx(round(plan.irr() * 100, 1), abs=0.05), f"{plan.id} IRR"
        if math.isfinite(plan.payback_period()):
            assert _num(payback) == pytest.approx(round(plan.payback_period(), 1), abs=0.05), (
                f"{plan.id} payback"
            )
        else:
            assert payback == "not reached", f"{plan.id} payback"
        assert _num(pi) == pytest.approx(round(plan.profitability_index(), 2), abs=0.005), (
            f"{plan.id} PI"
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
        result = models[model_id].monte_carlo(
            seed=SIMULATION_DEFAULT_SEED, n=SIMULATION_FERMI_SAMPLE_SIZE
        )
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


def _load_gen_module():
    return manuscript_variables


def _assembled() -> str:
    """The fully-resolved combined manuscript (placeholders + tables substituted).

    ``assemble()`` raises on any unresolved/unknown placeholder, so simply building
    it is the fail-loud guard that every ``{{var}}`` and ``{{table:…}}`` resolved.
    """
    return manuscript_build.assemble()


def test_manuscript_assembles_without_unresolved_placeholders():
    md = _assembled()
    assert "{{" not in md and "}}" not in md, "unresolved placeholder survived assembly"


def test_register_tables_include_every_row():
    corpus = EntoTechCorpus.load()
    raw = manuscript_variables.build_variables(corpus)
    md = manuscript_build._expand_tables(
        "{{table:source_reconciliation}}\n\n{{table:biomimetics}}", raw
    )
    source_md, biomimetics_md = md.split("\n\n", 1)

    advisories = yaml.safe_load(SOURCE_RECONCILIATION_YAML.read_text(encoding="utf-8"))[
        "advisories"
    ]
    citation_keys = [advisory["citation_key"] for advisory in advisories]
    assert len(citation_keys) == 15
    source_rows = [row for row in _table_rows(source_md) if row[0] in citation_keys]
    assert len(source_rows) == 15
    for citation_key in citation_keys:
        assert any(row[0] == citation_key for row in source_rows), citation_key

    principle_names = [principle.name for principle in corpus.biomimetics.principles]
    biomimetics_rows = [row for row in _table_rows(biomimetics_md) if row[0] in principle_names]
    assert len(biomimetics_rows) == 6


def test_generated_variables_business_plans_match_engine():
    mod = _load_gen_module()
    corpus = EntoTechCorpus.load()
    variables = mod.build_variables(corpus)
    by_id = {p["id"]: p for p in variables["business_plans"]}
    plans = list(bp.load_business_plans().values())
    for plan in plans:
        v = by_id[plan.id]
        assert v["npv_musd"] == pytest.approx(round(plan.npv(), 1))
        assert v["irr_pct"] == pytest.approx(round(plan.irr() * 100, 1))
        if math.isfinite(plan.payback_period()):
            assert v["payback_years"] == pytest.approx(round(plan.payback_period(), 1))
            assert v["payback_label"] == f"{round(plan.payback_period(), 1):g} y"
        else:
            assert v["payback_years"] is None
            assert v["payback_label"] == "not reached"
        assert v["profitability_index"] == pytest.approx(round(plan.profitability_index(), 2))
    best_irr_plan = max(plans, key=lambda plan: plan.irr())
    feed_plan = next(plan for plan in plans if plan.id == "bsf_feed_plant")
    assert variables["best_near_term_plan_name"] == best_irr_plan.name
    assert variables["best_near_term_sector_name"] == corpus.sector_by_id(best_irr_plan.sector).name
    assert variables["best_near_term_irr_pct"] == pytest.approx(round(best_irr_plan.irr() * 100, 1))
    assert variables["best_near_term_profitability_index"] == pytest.approx(
        round(best_irr_plan.profitability_index(), 2)
    )
    assert variables["best_near_term_payback_label"] == f"{best_irr_plan.payback_period():.1f} y"
    assert variables["feed_plan_gross_margin_pct"] == pytest.approx(
        round(feed_plan.economics.gross_margin * 100, 0)
    )
    assert variables["feed_plan_irr_pct"] == pytest.approx(round(feed_plan.irr() * 100, 1))


def test_generated_fermi_variables_match_engine():
    """variables.json fermi_* values come from the canonical Monte-Carlo convention.

    Closes the loop manuscript -> engine -> variables.json. The canonical convention
    is the configured seed and sample size — the SAME parameters used by the §6.1
    band-cell test, the
    feed-distribution figure (fig 5), and the correlation-band figure (fig 17). Pinning
    the generator constants here, and binding the generated values to the engine at
    those constants, ensures the §6.1 table, the figures, and variables.json can never
    drift onto different seeds — the exact seed-convention ambiguity that earlier
    produced spurious staleness flags.
    """
    mod = _load_gen_module()
    assert (mod.FERMI_MC_SEED, mod.FERMI_MC_N) == (
        SIMULATION_DEFAULT_SEED,
        SIMULATION_FERMI_SAMPLE_SIZE,
    ), "canonical Fermi MC convention"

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


def test_generated_variables_scalars_match_corpus():
    mod = _load_gen_module()
    corpus = EntoTechCorpus.load()
    v = mod.build_variables(corpus)
    assert v["total_market_2024_busd"] == pytest.approx(round(corpus.total_market_2024() / 1000, 2))
    assert v["sector_count"] == len(corpus.sectors)
    assert v["aggregate_scenario_2035_busd"]["base"] == pytest.approx(
        round(corpus.total_market_2035_base() / 1000, 1)
    )
    md = mod.to_markdown(v)
    assert "Business plans (engine-computed)" in md
    assert "List" not in md.split("\n")[0]  # sanity: header is the variables header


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


def test_manuscript_uses_registered_feed_scale_and_generated_model_scores():
    from entotech import analysis
    from entotech.learning_curve import load_learning_curves
    from entotech.methodology import HORIZON_YEAR

    corpus = EntoTechCorpus.load()
    feed_scale = next(
        record for record in corpus.evidence_records if record.id == "alltech_feed_scale_2025"
    )
    feed_curve = load_learning_curves()["insect_feed_meal"]
    costs = round(feed_curve.cost_in_year(HORIZON_YEAR))
    scores = {row.sector_id: row.score for row in analysis.sector_attractiveness(corpus)}
    manuscript = _assembled()

    assert f"Alltech {feed_scale.value} Bt compound feed in 2024" in manuscript
    assert f"~${costs:,}/t by {HORIZON_YEAR}" in manuscript
    assert f"**Infrastructure ({scores['farming_infrastructure']:.2f})**" in manuscript
    assert "[regulatory timeline](#sec-09-7)" in manuscript


def test_generated_sector_depth_variables_match_engine():
    from entotech import analysis as an

    mod = _load_gen_module()
    corpus = EntoTechCorpus.load()
    variables = mod.build_variables(corpus)
    rows = an.sector_depth_audit(corpus)
    assert variables["sector_depth_total_count"] == len(rows)
    assert variables["sector_depth_complete_count"] == sum(1 for row in rows if row.complete)
    by_id = {row["sector_id"]: row for row in variables["sector_depth_rows"]}
    for row in rows:
        generated = by_id[row.sector_id]
        assert generated["depth_score_pct"] == pytest.approx(round(row.depth_score * 100, 0))
        assert generated["passed_lanes"] == row.passed_lanes
        assert generated["business_plan_count"] == row.business_plan_count


def test_generated_evidence_quality_as_of_matches_snapshot():
    """The generated evidence_quality_as_of label is anchored to methodology.as_of."""
    from entotech.methodology import EVIDENCE_AS_OF

    assert EVIDENCE_AS_OF is not None
    mod = _load_gen_module()
    v = mod.build_variables(EntoTechCorpus.load())
    assert v["evidence_quality_as_of"] == EVIDENCE_AS_OF.isoformat()


def test_assembled_manuscript_uses_sector_depth_audit():
    md = _assembled()
    assert "## 3.2 Sector Evidence-Depth Audit" in md
    assert "analysis.sector_depth_audit()" in md
    assert "{{table:sector_depth}}" not in md
    for row in EntoTechCorpus.load().sectors:
        assert row.name in md


def test_assembled_manuscript_frontier_count_matches_engine():
    """The '(incl. N frontier)' sector-count cell binds to the live corpus.

    This count was hand-typed as '2 frontier' and went stale when the corpus
    settled on a single frontier sector (bioluminescent_novelty). Bind the rendered
    executive-summary cell to ``corpus.frontier_sectors()`` so it cannot drift again.
    """
    corpus = EntoTechCorpus.load()
    expected = len(corpus.frontier_sectors())
    assert expected == 1  # the live corpus has exactly one frontier sector
    md = _assembled()
    assert f"(incl. {expected} frontier)" in md, "exec-summary frontier count drifted"


def test_sector_deep_dive_headlines_match_generated_metrics():
    """Bind every §4.N sector headline to the corpus so stale prose cannot return.

    The 4.10 infrastructure heading previously said $0.9B because it was not
    generated from the refreshed $1.4B sector input.
    """
    corpus = EntoTechCorpus.load()
    md = _assembled()
    headings = re.findall(
        r"^### 4\.(\d+).*? — \$([0-9.]+)B · ([0-9.]+)% CAGR · TRL ([0-9]+)",
        md,
        flags=re.MULTILINE,
    )
    assert [int(number) for number, _, _, _ in headings] == list(range(1, 13))
    assert len(headings) == len(corpus.sectors)
    for (_number, market, cagr, trl), sector in zip(headings, corpus.sectors, strict=True):
        assert float(market) == pytest.approx(round(sector.market_size_2024 / 1000, 2))
        assert float(cagr) == pytest.approx(round(sector.cagr * 100, 1))
        assert int(trl) == sector.trl


def test_generated_sector_metrics_by_id_match_corpus():
    corpus = EntoTechCorpus.load()
    metrics = _load_gen_module().build_variables(corpus)["sector_metrics_by_id"]
    for sector in corpus.sectors:
        generated = metrics[sector.id]
        assert generated["market_2024_busd"] == pytest.approx(
            round(sector.market_size_2024 / 1000, 2)
        )
        assert generated["cagr_pct"] == pytest.approx(round(sector.cagr * 100, 1))
        assert generated["trl"] == sector.trl
        for subsector in sector.subsectors:
            sub = generated["subsectors"][subsector.id]
            assert sub["market_2024_busd"] == pytest.approx(
                round(subsector.market_size_2024 / 1000, 2)
            )
            assert sub["cagr_pct"] == pytest.approx(round(subsector.cagr * 100, 1))


def test_headline_ratio_and_reach_match_engine():
    from entotech import analysis as an

    corpus = EntoTechCorpus.load()
    md = _assembled()
    widening = round(an.aggregate_correlation_widening(corpus)["widening"], 2)
    reach = an.capability_reach_scores(corpus)[0][1]
    assert f"computed {widening}× P10–P90 width ratio" in md
    assert f"reach {reach}" in md
    assert "2.63×" not in md
    assert "reach 25" not in md


def test_manuscript_includes_reproducibility_package_disclosure_and_disclaimer():
    md = _assembled()
    assert "https://github.com/docxology/EntoTech" in md
    assert "release/manifest.json" in md
    assert "Assistance disclosure" in md
    assert "Perplexity" in md
    assert "large language model rubric passes" in md
    assert "Not investment advice" in md
