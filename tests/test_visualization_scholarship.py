"""Tests for the statistical visualization scholarship ledger."""

from __future__ import annotations

import textwrap
from datetime import date, timedelta

import pytest

from entotech import visualization_scholarship as vs


def _refs(tmp_path, keys: tuple[str, ...] = ("TEST-VIS-2026",)):
    path = tmp_path / "99_references.md"
    path.write_text("\n".join(f"- **[{key}]** Example source." for key in keys), encoding="utf-8")
    return path


def _ledger(tmp_path, body: str):
    path = tmp_path / "visualization_scholarship.yaml"
    path.write_text(textwrap.dedent(body), encoding="utf-8")
    return path


def _valid_yaml(key: str = "TEST-VIS-2026") -> str:
    return f"""
    meta:
      as_of: "2026-06-05"
    sources:
      - key: {key}
        title: Test visualization source
        authors: Test Author
        year: 2026
        doi: 10.0000/test
        source_url: https://example.test/visualization
        source_type: peer_reviewed
        checked_date: "2026-06-05"
        standards: [perceptual_accuracy, validation_design]
        channels: [magnitude_context, method_traceability]
        contribution: "Validates a figure-disclosure rule."
        paper_use: "Bind the figure rule to a source."
    """


def test_load_visualization_scholarship_accepts_valid_ledger(tmp_path):
    rows = vs.load_visualization_scholarship(
        _ledger(tmp_path, _valid_yaml()),
        references_path=_refs(tmp_path),
    )
    assert len(rows) == 1
    assert rows[0].key == "TEST-VIS-2026"
    assert rows[0].source_type == "peer_reviewed"
    assert rows[0].standards == ("perceptual_accuracy", "validation_design")
    assert rows[0].channels == ("magnitude_context", "method_traceability")
    assert rows[0].checked_date == date(2026, 6, 5)


def test_load_visualization_scholarship_rejects_missing_reference(tmp_path):
    with pytest.raises(ValueError, match="missing from references"):
        vs.load_visualization_scholarship(
            _ledger(tmp_path, _valid_yaml("MISSING-KEY")),
            references_path=_refs(tmp_path),
        )


def test_load_visualization_scholarship_rejects_duplicate_key(tmp_path):
    body = """
        meta:
          as_of: "2026-06-05"
        sources:
          - key: TEST-VIS-2026
            title: Test visualization source
            source_url: https://example.test/visualization
            source_type: peer_reviewed
            checked_date: "2026-06-05"
            standards: [perceptual_accuracy]
            channels: [magnitude_context]
            contribution: "Validates a figure-disclosure rule."
            paper_use: "Bind the figure rule to a source."
          - key: TEST-VIS-2026
            title: Duplicate visualization source
            source_url: https://example.test/duplicate
            source_type: official
            checked_date: "2026-06-05"
            standards: [effect_context]
            channels: [source_or_provenance]
            contribution: "Duplicate key."
            paper_use: "Should fail."
    """
    with pytest.raises(ValueError, match="duplicate visualization scholarship key"):
        vs.load_visualization_scholarship(_ledger(tmp_path, body), references_path=_refs(tmp_path))


def test_load_visualization_scholarship_rejects_duplicate_url(tmp_path):
    body = """
        meta:
          as_of: "2026-06-05"
        sources:
          - key: TEST-VIS-2026
            title: First source
            source_url: https://example.test/visualization
            source_type: peer_reviewed
            checked_date: "2026-06-05"
            standards: [perceptual_accuracy]
            channels: [magnitude_context]
            contribution: "First source."
            paper_use: "First use."
          - key: TEST-VIS-2027
            title: Same source with a trailing slash
            source_url: https://example.test/visualization/
            source_type: official
            checked_date: "2026-06-05"
            standards: [effect_context]
            channels: [source_or_provenance]
            contribution: "Second source."
            paper_use: "Second use."
    """
    with pytest.raises(ValueError, match="duplicate visualization scholarship source_url"):
        vs.load_visualization_scholarship(
            _ledger(tmp_path, body),
            references_path=_refs(tmp_path, ("TEST-VIS-2026", "TEST-VIS-2027")),
        )


def test_load_visualization_scholarship_rejects_duplicate_doi(tmp_path):
    body = """
        meta:
          as_of: "2026-06-05"
        sources:
          - key: TEST-VIS-2026
            title: First source
            doi: 10.0000/test
            source_url: https://example.test/visualization
            source_type: peer_reviewed
            checked_date: "2026-06-05"
            standards: [perceptual_accuracy]
            channels: [magnitude_context]
            contribution: "First source."
            paper_use: "First use."
          - key: TEST-VIS-2027
            title: Same DOI with a URL presentation
            doi: https://doi.org/10.0000/test
            source_url: https://example.test/duplicate
            source_type: official
            checked_date: "2026-06-05"
            standards: [effect_context]
            channels: [source_or_provenance]
            contribution: "Second source."
            paper_use: "Second use."
    """
    with pytest.raises(ValueError, match="duplicate visualization scholarship doi"):
        vs.load_visualization_scholarship(
            _ledger(tmp_path, body),
            references_path=_refs(tmp_path, ("TEST-VIS-2026", "TEST-VIS-2027")),
        )


def test_load_visualization_scholarship_rejects_unknown_channel(tmp_path):
    path = _ledger(
        tmp_path,
        _valid_yaml().replace(
            "channels: [magnitude_context, method_traceability]",
            "channels: [magnitude_context, decorative_polish]",
        ),
    )
    with pytest.raises(ValueError, match="channels unknown values"):
        vs.load_visualization_scholarship(path, references_path=_refs(tmp_path))


def test_load_visualization_scholarship_rejects_unknown_standard(tmp_path):
    path = _ledger(
        tmp_path,
        _valid_yaml().replace(
            "standards: [perceptual_accuracy, validation_design]",
            "standards: [perceptual_accuracy, mascot_choice]",
        ),
    )
    with pytest.raises(ValueError, match="standards unknown values"):
        vs.load_visualization_scholarship(path, references_path=_refs(tmp_path))


def test_load_visualization_scholarship_rejects_bad_source_type(tmp_path):
    path = _ledger(
        tmp_path,
        _valid_yaml().replace("source_type: peer_reviewed", "source_type: blog_post"),
    )
    with pytest.raises(ValueError, match="source_type"):
        vs.load_visualization_scholarship(path, references_path=_refs(tmp_path))


def test_load_visualization_scholarship_rejects_bad_url_and_bad_date(tmp_path):
    bad_url = _ledger(
        tmp_path,
        _valid_yaml().replace(
            "source_url: https://example.test/visualization",
            "source_url: not-a-url",
        ),
    )
    with pytest.raises(ValueError, match="source_url"):
        vs.load_visualization_scholarship(bad_url, references_path=_refs(tmp_path))

    bad_date = _ledger(
        tmp_path,
        _valid_yaml().replace('checked_date: "2026-06-05"', 'checked_date: "June 5"'),
    )
    with pytest.raises(ValueError, match="ISO date"):
        vs.load_visualization_scholarship(bad_date, references_path=_refs(tmp_path))


def test_load_visualization_scholarship_rejects_future_checked_date(tmp_path):
    future = (date.today() + timedelta(days=1)).isoformat()
    future_date = _ledger(
        tmp_path,
        _valid_yaml().replace('checked_date: "2026-06-05"', f'checked_date: "{future}"'),
    )
    with pytest.raises(ValueError, match="future"):
        vs.load_visualization_scholarship(future_date, references_path=_refs(tmp_path))


def test_load_visualization_scholarship_rejects_non_mapping_source(tmp_path):
    body = """
        meta:
          as_of: "2026-06-05"
        sources:
          - just-a-string
    """
    with pytest.raises(ValueError, match=r"sources\[0\] must be a mapping"):
        vs.load_visualization_scholarship(_ledger(tmp_path, body), references_path=_refs(tmp_path))


def test_load_visualization_scholarship_rejects_empty_sources(tmp_path):
    body = """
        meta:
          as_of: "2026-06-05"
        sources: []
    """
    with pytest.raises(ValueError, match="no visualization scholarship sources defined"):
        vs.load_visualization_scholarship(_ledger(tmp_path, body), references_path=_refs(tmp_path))


def _record_dict(**overrides) -> dict:
    """A complete, valid raw record mapping for direct ``_parse_record`` tests."""
    base = {
        "key": "TEST-VIS-2026",
        "title": "Test visualization source",
        "source_url": "https://example.test/visualization",
        "source_type": "peer_reviewed",
        "checked_date": "2026-06-05",
        "standards": ["perceptual_accuracy"],
        "channels": ["magnitude_context"],
        "contribution": "Validates a figure-disclosure rule.",
        "paper_use": "Bind the figure rule to a source.",
    }
    base.update(overrides)
    return base


def test_parse_record_reports_missing_required_keys():
    with pytest.raises(ValueError, match="missing required keys"):
        vs._parse_record({}, where="sources[0]", known_source_keys=set())


def test_parse_record_reports_unknown_keys():
    with pytest.raises(ValueError, match="unknown keys"):
        vs._parse_record(_record_dict(bogus_field=1), where="sources[0]", known_source_keys=set())


def test_parse_record_rejects_malformed_reference_key():
    # Key is present in references yet is not a syntactically valid reference key.
    with pytest.raises(ValueError, match="is not a valid reference key"):
        vs._parse_record(
            _record_dict(key="bad key"),
            where="sources[0]",
            known_source_keys={"bad key"},
        )


def test_parse_record_rejects_blank_authors():
    with pytest.raises(ValueError, match="authors must be a non-empty string"):
        vs._parse_record(
            _record_dict(authors="   "),
            where="sources[0]",
            known_source_keys={"TEST-VIS-2026"},
        )


def test_parse_record_rejects_blank_doi():
    with pytest.raises(ValueError, match="doi must be a non-empty string"):
        vs._parse_record(
            _record_dict(doi=""),
            where="sources[0]",
            known_source_keys={"TEST-VIS-2026"},
        )


def test_parse_record_rejects_out_of_range_year():
    with pytest.raises(ValueError, match="year must be an integer >= 1900"):
        vs._parse_record(
            _record_dict(year=1800),
            where="sources[0]",
            known_source_keys={"TEST-VIS-2026"},
        )


def test_source_keys_missing_references_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError, match="references file not found"):
        vs._source_keys(tmp_path / "does_not_exist.md")


def test_required_str_rejects_blank():
    with pytest.raises(ValueError, match="must be a non-empty string"):
        vs._required_str({"title": "   "}, "title", "sources[0]")


def test_string_tuple_rejects_non_string_list():
    with pytest.raises(ValueError, match="must be a list of non-empty strings"):
        vs._string_tuple(["ok", 3], "sources[0].standards")


def test_parse_date_rejects_non_string():
    with pytest.raises(ValueError, match="must be an ISO date string"):
        vs._parse_date(20260605, "sources[0].checked_date")


def test_scholarship_as_of_reads_meta_as_of(tmp_path):
    path = _ledger(tmp_path, _valid_yaml())  # meta.as_of == "2026-06-05"
    assert vs.scholarship_as_of(path) == date(2026, 6, 5)


def test_scholarship_as_of_requires_meta_as_of(tmp_path):
    path = _ledger(tmp_path, "sources: []\n")  # no meta block at all
    with pytest.raises(ValueError, match="meta.as_of is required"):
        vs.scholarship_as_of(path)


def test_scholarship_as_of_label_is_iso():
    assert vs.scholarship_as_of_label(date(2026, 6, 22)) == "2026-06-22"


def test_real_scholarship_as_of_is_a_past_date():
    as_of = vs.scholarship_as_of()
    assert isinstance(as_of, date)
    assert as_of <= date.today()


def test_current_visualization_scholarship_ledger_is_reference_bound_and_current():
    rows = vs.load_visualization_scholarship()
    assert len(rows) == 105
    assert {row.key for row in rows} == {
        "OWEN-QMC-ERROR-2025",
        "KAPLAN-RQMC-QUANTILE-2019",
        "HE-WANG-QMC-QUANTILES-2017",
        "YIN-ZHU-CONVEX-BOUNDS-2016",
        "BOOTH-MC-ERROR-2012",
        "ISO-GUM-S1-2008",
        "MORRIS-SIMULATION-STUDIES-2019",
        "MCKAY-LATIN-HYPERCUBE-1979",
        "CLEVELAND-MCGILL-1984",
        "HEER-BOSTOCK-2010",
        "WICKHAM-GOG-2010",
        "VEGA-LITE-2017",
        "ASA-PVALUES-2016",
        "HULLMAN-UNCERTAINTY-2019",
        "KAY-BUS-UNCERTAINTY-2016",
        "CORRELL-ERROR-BARS-2014",
        "MUNZNER-NESTED-2009",
        "ANSCOMBE-GRAPHS-1973",
        "GELMAN-UNWIN-2013",
        "WASSERSTEIN-BEYOND-2019",
        "SPIEGELHALTER-FUTURE-2011",
        "CRAMERI-COLOUR-2020",
        "MACKINLAY-APT-1986",
        "D3-DATA-DOCUMENTS-2011",
        "WEISSGERBER-BARLINE-2015",
        "HO-ESTIMATION-2019",
        "CUMMING-FINCH-2005",
        "FRANCONERI-WORKS-2021",
        "MCGILL-BOXPLOTS-1978",
        "SEDLMAIR-DESIGN-STUDY-2012",
        "LAM-SEVEN-SCENARIOS-2012",
        "BREHMER-MUNZNER-2013",
        "GREENLAND-MISINTERPRETATIONS-2016",
        "HULLMAN-HOPS-2015",
        "FERNANDES-QUANTILE-DOTPLOTS-2018",
        "PADILLA-DECISION-2018",
        "BUJA-VISUAL-INFERENCE-2009",
        "WICKHAM-GRAPHICAL-INFERENCE-2010",
        "HARROWER-COLORBREWER-2003",
        "SZAFIR-COLOR-DIFFERENCE-2018",
        "FRIENDLY-CORRGRAMS-2002",
        "WILKINSON-FRIENDLY-HEATMAP-2009",
        "ALLEN-RAINCLOUD-2019",
        "TALBOT-BARCHARTS-2014",
        "ARMSTRONG-MIX-EFFECTS-2014",
        "CORRELL-REGRESSION-BY-EYE-2017",
        "MAJUMDER-LINEAR-VIS-INFERENCE-2013",
        "AMAR-LOW-LEVEL-TASKS-2005",
        "MCKENNA-DESIGN-ACTIVITY-2014",
        "NEWMAN-WITHIN-BAR-2012",
        "PENTONEY-BERGER-CI-BAR-2016",
        "HOFMANN-LETTER-VALUE-2017",
        "BORLAND-RAINBOW-2007",
        "EISEN-CLUSTER-HEATMAP-1998",
        "PANDEY-DECEPTIVE-VIS-2015",
        "MACEACHREN-UNCERTAINTY-2005",
        "PLAISANT-INFOVIS-EVAL-2004",
        "SARAIYA-INSIGHT-EVAL-2005",
        "KALE-HOPS-TRENDS-2019",
        "KALE-EFFECT-SIZE-DECISIONS-2021",
        "KIEVIT-SIMPSON-GUIDE-2013",
        "COHEN-EARTH-ROUND-1994",
        "WEISSGERBER-REVEAL-2019",
        "MIDWAY-EFFECTIVE-VIS-2020",
        "KELLEHER-WAGENER-2011",
        "WASKOM-SEABORN-2021",
        "WARE-COLOR-SEQUENCES-1988",
        "ALIPOURFARD-TREND-2018",
        "DIMARA-BIASES-2020",
        "ZACKS-TVERSKY-1999",
        "GARDNER-ALTMAN-CI-1986",
        "HINTZE-VIOLIN-1998",
        "ENGLE-CLUSTER-HEATMAP-2017",
        "GRAFFELMAN-CORRELATION-2023",
        "JAVED-MULTI-TIME-SERIES-2010",
        "AIGNER-TIME-ORIENTED-2008",
        "HOFMANN-GRAPHICAL-TESTS-2012",
        "HULLMAN-IMAGINING-REPLICATIONS-2018",
        "FRANS-MEASUREMENT-ERROR-2023",
        "ROBINSON-VIS-EXPERIMENTS-2025",
        "PEARL-SIMPSON-2014",
        "GU-COMPLEXHEATMAP-2016",
        "HEER-HORIZON-2009",
        "MURDOCH-CHOW-CORRMATRIX-1996",
        "SAKET-TASK-EFFECTIVENESS-2019",
        "TORY-HUMAN-FACTORS-2004",
        "SULLIVAN-EFFECT-SIZE-2012",
        "BELIA-CI-MISUNDERSTANDING-2005",
        "MORELAND-DIVERGING-COLOR-2009",
        "HULLMAN-PURSUIT-ERROR-2019",
        "HOFMAN-INFERENTIAL-UNCERTAINTY-2020",
        "BOSTOCK-PROTOVIS-2009",
        "HUBERT-ADJUSTED-BOXPLOT-2008",
        "BLYTH-SIMPSON-1972",
        "OLSON-BREWER-COLORVISION-1997",
        "BARJOSEPH-LEAFORDER-2001",
        "ROBERTSON-TREND-ANIMATION-2008",
        "FRIENDLY-KWAN-EFFECTORDER-2003",
        "BRUMAR-DECISION-TYPOLOGY-2025",
        "PATTERSON-COGNITION-2014",
        "LI-LINEUP-RESIDUALS-2024",
        "SATYANARAYAN-REACTIVE-VEGA-2016",
        "BUJACK-COLORMAPS-2018",
        "HYNDMAN-FAN-QUANTILES-1996",
        "KIRSCHENBAUM-UNCERTAINTY-2014",
    }
    assert all(row.checked_date <= date(2026, 7, 13) for row in rows)
    assert {channel for row in rows for channel in row.channels} == vs.VALID_DISCLOSURE_CHANNELS
    assert {row.source_type for row in rows} == {
        "official",
        "peer_reviewed",
        "primary_source",
    }
    assert {
        "summary_statistic_skepticism",
        "exploratory_graphics",
        "statistical_graphics",
        "model_checking",
        "inference_context",
        "decision_uncertainty",
        "color_accessibility",
        "encoding_appropriateness",
        "representational_transparency",
        "distribution_first_reporting",
        "estimation_graphics",
        "interval_inference",
        "visual_cognition",
        "robust_distribution_summary",
        "design_study_methodology",
        "empirical_evaluation",
        "task_typology",
        "decision_task_alignment",
        "statistical_misinterpretation",
        "hypothetical_outcome_plots",
        "quantile_dotplots",
        "decision_visual_cognition",
        "visual_inference",
        "graphical_null_testing",
        "aggregation_bias",
        "simpson_paradox_visualization",
        "correlation_visualization",
        "matrix_visualization",
        "heatmap_design",
        "clustering_context",
        "raw_data_disclosure",
        "bar_chart_perception",
        "trend_perception",
        "connected_time_series",
        "cartographic_color_design",
        "semantic_color_scales",
        "perceptual_color_modeling",
    } <= {standard for row in rows for standard in row.standards}


def test_load_visualization_scholarship_rejects_url_with_credentials(tmp_path):
    body = _valid_yaml().replace(
        "https://example.test/visualization",
        "https://user:pass@example.test/visualization",
        1,
    )
    with pytest.raises(ValueError, match="http"):
        vs.load_visualization_scholarship(
            _ledger(tmp_path, body),
            references_path=_refs(tmp_path),
        )
