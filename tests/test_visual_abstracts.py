"""Tests for the full-page visual abstracts (registry, builders, renderers)."""

import inspect
import re
from pathlib import Path

import matplotlib.image as mpimg
import matplotlib.pyplot as plt
import pytest
from matplotlib.text import Text

from entotech import analysis as an
from entotech import figures
from entotech import tech_tree as tt
from entotech import visual_abstracts as va
from entotech.corpus import EntoTechCorpus
from entotech.figure_quality import layout_readability
from entotech.methodology import HORIZON_YEARS
from entotech.project_paths import ABSTRACTS_DIR, OUTPUT_DIR


@pytest.fixture(scope="module")
def corpus() -> EntoTechCorpus:
    return EntoTechCorpus.load()


def test_abstracts_directory_is_output_child():
    assert ABSTRACTS_DIR == OUTPUT_DIR / "abstracts"


def test_registry_has_four_unique_entries_on_pages_two_through_five():
    entries = va.VISUAL_ABSTRACT_ENTRIES
    assert len(entries) == 4
    assert [entry.page for entry in entries] == [2, 3, 4, 5]
    assert [entry.slug for entry in entries] == [
        "02_market_landscape",
        "03_capability_core",
        "04_evidence_uncertainty",
        "05_decision_surface",
    ]
    assert [entry.title for entry in entries] == [
        "The market landscape in one page",
        "One capability core connects twelve sectors",
        "Evidence first, uncertainty explicit",
        "Decision surfaces, not single scores",
    ]
    filenames = [entry.filename for entry in entries]
    assert len(set(filenames)) == 4
    assert filenames == va.expected_visual_abstract_filenames()
    assert all(entry.renderer_key for entry in entries)
    assert all(entry.caption and entry.alt_text for entry in entries)


def test_market_landscape_rows_bind_to_sector_engine(corpus):
    rows = va.market_landscape_rows(corpus)
    assert len(rows) == len(corpus.sectors)
    assert [row["market_2024_musd"] for row in rows] == sorted(
        (row["market_2024_musd"] for row in rows), reverse=True
    )
    by_id = {row["sector_id"]: row for row in rows}
    for sector in corpus.sectors:
        row = by_id[sector.id]
        assert row["name"] == sector.name
        assert row["market_2024_musd"] == sector.market_size_2024
        assert row["cagr"] == sector.cagr
        assert row["trl"] == sector.trl
        assert row["market_2035_base_musd"] == pytest.approx(sector.projected(HORIZON_YEARS))
        assert row["frontier"] is sector.frontier


def test_capability_core_summary_binds_to_tree_and_reach_engine(corpus):
    summary = va.capability_core_summary(corpus)
    graph = corpus.tech_tree
    layer_counts = summary["layer_counts"]
    assert sum(layer_counts.values()) == graph.number_of_nodes()
    assert set(layer_counts) == {graph.nodes[node]["layer"] for node in graph.nodes}
    assert sorted(layer_counts) == sorted(summary["layer_order"])

    chain = summary["critical_chain"]
    assert chain
    assert summary["critical_chain_length"] == tt.longest_chain_length(graph)
    assert len(chain) == summary["critical_chain_length"]
    for node in chain:
        assert node["capability_id"] in graph
        assert node["name"] == graph.nodes[node["capability_id"]]["name"]
        assert node["trl"] == graph.nodes[node["capability_id"]]["trl"]

    reach = dict(an.capability_reach_scores(corpus))
    assert summary["mass_rearing_reach"] == reach["mass_rearing"]
    reach_values = [row["reach"] for row in summary["reach_rows"]]
    assert reach_values == sorted(reach_values, reverse=True)
    assert {row["capability_id"] for row in summary["reach_rows"]} == set(reach)
    assert summary["biomimetic"] == corpus.biomimetic_summary()


def test_evidence_uncertainty_summary_binds_to_engine(corpus):
    summary = va.evidence_uncertainty_summary(corpus)
    assert summary["evidence_count"] == len(corpus.evidence_records)
    assert summary["tag_counts"] == {
        tag: sum(1 for record in corpus.evidence_records if record.tag == tag)
        for tag in {record.tag for record in corpus.evidence_records}
    }
    assert summary["source_type_counts"] == {
        source_type: sum(
            1 for record in corpus.evidence_records if record.source_type == source_type
        )
        for source_type in {record.source_type for record in corpus.evidence_records}
    }

    fermi = corpus.fermi_models["feed_protein_displaceable"].monte_carlo()
    band = summary["fermi_band"]
    assert band["model_id"] == "feed_protein_displaceable"
    assert band["p10"] == pytest.approx(fermi.p10)
    assert band["p50"] == pytest.approx(fermi.p50)
    assert band["p90"] == pytest.approx(fermi.p90)
    assert band["unit"] == "USD_millions"
    assert band["display_unit"] == "USD billions"

    aggregate = an.aggregate_projection_mc(corpus)
    diagnostics = an.aggregate_projection_mc_diagnostics(aggregate)
    precision = summary["monte_carlo"]
    assert precision["n"] == diagnostics.n
    assert precision["relative_mcse"] == pytest.approx(diagnostics.relative_mcse)
    assert precision["max_relative_quantile_spread"] == pytest.approx(
        diagnostics.max_relative_quantile_spread
    )
    assert precision["converged"] is diagnostics.converged
    assert precision["p10_musd"] == pytest.approx(aggregate.p10)
    assert precision["p50_musd"] == pytest.approx(aggregate.p50)
    assert precision["p90_musd"] == pytest.approx(aggregate.p90)

    reconciliation = summary["reconciliation"]
    assert reconciliation == corpus.source_reconciliation_summary()
    assert sum(reconciliation["status_counts"].values()) == reconciliation["total"]


def test_decision_surface_summary_binds_to_portfolio_and_plans(corpus):
    summary = va.decision_surface_summary(corpus)
    risk_return = an.sector_risk_return(corpus)
    by_id = {row["sector_id"]: row for row in summary["risk_return"]}
    assert set(by_id) == {row.sector_id for row in risk_return}
    for engine in risk_return:
        row = by_id[engine.sector_id]
        assert row["name"] == engine.name
        assert row["market_2024_musd"] == engine.market_2024_musd
        assert row["return_cagr"] == engine.return_cagr
        assert row["risk"] == engine.risk
        assert row["weighting_risk"] == engine.weighting_risk

    assert summary["weights"] == an.portfolio_allocation(corpus)
    assert summary["portfolio"] == an.corpus_risk_return_frontier(corpus)

    plans = summary["plans"]
    assert len(plans) == len(corpus.business_plans)
    assert [row["npv_musd"] for row in plans] == sorted(
        (row["npv_musd"] for row in plans), reverse=True
    )
    for row in plans:
        engine = corpus.business_plans[row["plan_id"]]
        assert row["name"] == engine.name
        assert row["npv_musd"] == pytest.approx(engine.npv())
        assert row["irr"] == pytest.approx(engine.irr())


def test_render_visual_abstracts_writes_four_pngs_and_sidecars(corpus, tmp_path):
    paths = va.render_visual_abstracts(corpus, tmp_path)
    assert [path.name for path in paths] == va.expected_visual_abstract_filenames()
    for path in paths:
        assert path.exists()
        assert path.stat().st_size > 1000
        image = mpimg.imread(path)
        assert image.shape[1] / image.shape[0] == pytest.approx(16 / 9, rel=0.03)
        sidecar = path.with_suffix(".layout.json")
        assert sidecar.exists()
        layout = layout_readability(path)
        assert layout["exists"] is True
        assert layout["clipped_text_count"] == 0
        assert layout["text_overlap_count"] == 0
        assert layout["min_body_font_size"] >= 9
        assert layout["provenance_footer_rendered"] is True


def test_wrap_label_keeps_full_text_on_at_most_two_lines(corpus):
    names = [
        *(sector.name for sector in corpus.sectors),
        *(plan.name for plan in corpus.business_plans.values()),
        *(corpus.tech_tree.nodes[node]["name"] for node in corpus.tech_tree.nodes),
    ]
    for name in names:
        wrapped = va._wrap_label(name, 31)
        assert " ".join(wrapped.split()) == " ".join(name.split())
        assert wrapped.count("\n") <= 1
        assert "…" not in wrapped


@pytest.fixture
def rendered_pages(corpus, tmp_path, monkeypatch):
    captured: dict[str, dict[str, object]] = {}

    def capture(fig, path):
        path = Path(path)
        fig.text(
            0.005,
            0.004,
            figures.PROVENANCE_FOOTER,
            fontsize=8,
            style="italic",
            color="#555555",
        )
        path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, bbox_inches="tight")
        labels = [
            text.get_text()
            for text in fig.findobj(match=Text)
            if text.get_visible() and text.get_text().strip()
        ]
        report = figures._figure_layout_report(fig)
        captured[path.name] = {"labels": labels, "report": report}
        plt.close(fig)
        return path

    monkeypatch.setattr(figures, "_save", capture)
    va.render_visual_abstracts(corpus, tmp_path)
    return captured


def test_rendered_pages_are_untruncated_and_layout_clean(rendered_pages, corpus):
    assert set(rendered_pages) == set(va.expected_visual_abstract_filenames())
    normalized: dict[str, set[str]] = {}
    for filename, page in rendered_pages.items():
        report = page["report"]
        assert report["clipped_text_count"] == 0, filename
        assert report["text_overlap_count"] == 0, filename
        assert report["min_body_font_size"] >= 9, filename
        labels = page["labels"]
        assert not any("…" in label or "..." in label for label in labels), filename
        normalized[filename] = {" ".join(label.split()) for label in labels}

    page2 = normalized["02_market_landscape.png"]
    for row in va.market_landscape_rows(corpus):
        assert " ".join(row["name"].split()) in page2, row["name"]
    tam = an.aggregate_vs_tam(corpus)
    assert "TAM-CAPPED 2035 TOTAL" in page2
    assert figures._fmt_b(tam.tam_capped_total_musd) in page2
    assert "SUM OF SECTOR TAMS" not in page2
    assert any(
        "Sum of sector TAMs =" in text and figures._fmt_b(tam.sum_of_tams_musd) in text
        for text in page2
    )
    assert tam.tam_capped_total_musd != tam.sum_of_tams_musd

    page3 = normalized["03_capability_core.png"]
    assert any(
        "Downstream reach: shared foundations touch most capabilities" in text for text in page3
    )
    assert not any("mass rearing reaches" in text for text in page3)
    for row in va.capability_core_summary(corpus)["reach_rows"][:8]:
        assert " ".join(row["name"].split()) in page3, row["name"]

    page4 = normalized["04_evidence_uncertainty.png"]
    band = va.evidence_uncertainty_summary(corpus)["fermi_band"]
    assert band["display_unit"] == "USD billions"
    assert any(text.endswith("(USD billions)") for text in page4)
    assert not any("USD millions" in text for text in page4)
    for label, key in (("P10", "p10"), ("P50", "p50"), ("P90", "p90")):
        assert f"{label} {figures._fmt_b(band[key])}" in page4
    assert any(re.fullmatch(r"\$\d+B", text) for text in page4)

    page5 = normalized["05_decision_surface.png"]
    decision = va.decision_surface_summary(corpus)
    for row in decision["risk_return"]:
        assert " ".join(row["name"].split()) in page5, row["name"]
    for plan in decision["plans"]:
        assert " ".join(plan["name"].split()) in page5, plan["name"]
        assert any(
            f"NPV {figures._fmt_m(plan['npv_musd'])}" in text
            and f"IRR {plan['irr'] * 100:.1f}%" in text
            for text in page5
        ), plan["name"]


def test_module_source_contains_no_hardcoded_headline_values(corpus):
    source = inspect.getsource(va)
    headlines = [
        figures._fmt_b(corpus.total_market_2024()),
        figures._fmt_b(corpus.net_total_market_2024()),
        figures._fmt_b(corpus.total_market_2035_base()),
        figures._fmt_b(an.aggregate_vs_tam(corpus).sum_of_tams_musd),
        figures._fmt_b(an.aggregate_vs_tam(corpus).tam_capped_total_musd),
    ]
    for headline in headlines:
        assert headline not in source, f"hardcoded headline value in source: {headline}"
    assert "…" not in source
    assert "_compact" not in source
