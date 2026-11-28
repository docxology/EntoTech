"""Tests for provenance — fail-closed parsing and tag accounting."""

from pathlib import Path

import pytest

from entotech.config import load_yaml
from entotech.project_paths import (
    FERMI_YAML,
    LEARNING_CURVES_YAML,
    PROJECTIONS_YAML,
    SECTORS_YAML,
)
from entotech.provenance import (
    LOW_INFORMATION_SOURCE_PATTERNS,
    Metric,
    Provenance,
    Tag,
    parse_metric,
    provenance_breakdown,
    provenance_fact_share_label,
)

LOW_INFORMATION_SOURCES = {
    "domain estimate",
    "midpoint",
    "midpoint of adoption s-curve",
    "mature market",
    "logistic k",
    "conservative",
    "speculative",
    "broad",
    "low",
    "premium",
}


def test_valid_metric_parses():
    m = parse_metric({"value": 1500, "source": "x", "confidence": "medium", "tag": "ESTIMATE"})
    assert float(m) == 1500.0
    assert m.tag == "ESTIMATE"
    assert m.is_fact is False


def test_fact_flag():
    m = parse_metric({"value": 1, "source": "x", "confidence": "high", "tag": "FACT"})
    assert m.is_fact is True


@pytest.mark.parametrize("missing", ["value", "source", "confidence", "tag"])
def test_missing_key_raises(missing):
    raw = {"value": 1, "source": "x", "confidence": "high", "tag": "FACT"}
    del raw[missing]
    with pytest.raises(ValueError, match="missing required keys"):
        parse_metric(raw, where="t")


def test_non_mapping_raises():
    with pytest.raises(ValueError, match="must be a mapping"):
        parse_metric([1, 2, 3], where="t")  # type: ignore[arg-type]


def test_unknown_metric_key_raises():
    with pytest.raises(ValueError, match="unknown keys"):
        parse_metric(
            {"value": 1, "source": "x", "confidence": "high", "tag": "FACT", "typo": 2},
            where="t",
        )


@pytest.mark.parametrize("value", [True, float("nan"), float("inf"), [], [1, "bad"]])
def test_invalid_metric_values_raise(value):
    with pytest.raises(ValueError, match="value"):
        parse_metric({"value": value, "source": "x", "confidence": "high", "tag": "FACT"})


def test_bad_tag_raises():
    with pytest.raises(ValueError, match="tag"):
        Provenance(source="x", confidence="high", tag="BOGUS")


def test_bad_confidence_raises():
    with pytest.raises(ValueError, match="confidence"):
        Provenance(source="x", confidence="sometimes", tag="FACT")


def test_empty_source_raises():
    with pytest.raises(ValueError, match="source"):
        Provenance(source="", confidence="high", tag="FACT")


@pytest.mark.parametrize(
    "source",
    [
        "domain estimate; vendor anchor follows",
        "EntoTech prior; not a sourced market CAGR [TEST]",
        "EntoTech prior; not sourced market adoption [TEST]",
        "pre-commercial scope [see dossier]",
    ],
)
def test_low_information_source_language_raises(source):
    with pytest.raises(ValueError, match="too vague"):
        Provenance(source=source, confidence="low", tag="ESTIMATE")


def test_list_value_not_scalar():
    m = Metric(value=[1, 2, 3], provenance=Provenance("x", "low", "MODEL"))
    with pytest.raises(TypeError):
        float(m)


def test_breakdown_fractions():
    metrics = [
        Metric(1, Provenance("a", "high", "FACT")),
        Metric(1, Provenance("b", "low", "ESTIMATE")),
        Metric(1, Provenance("c", "low", "ESTIMATE")),
        Metric(1, Provenance("d", "low", "MODEL")),
    ]
    bd = provenance_breakdown(metrics)
    assert bd["FACT"] == 0.25
    assert bd["ESTIMATE"] == 0.5
    assert bd["MODEL"] == 0.25


def test_breakdown_empty():
    assert provenance_breakdown([]) == {"FACT": 0.0, "ESTIMATE": 0.0, "MODEL": 0.0}


def test_provenance_fact_share_label_rounds_to_whole_percent():
    # The README FACT-share label is derived (round to whole percent), never asserted.
    assert provenance_fact_share_label({"FACT": 0.034, "ESTIMATE": 0.5, "MODEL": 0.466}) == "~3%"
    assert provenance_fact_share_label({"FACT": 0.0, "ESTIMATE": 1.0, "MODEL": 0.0}) == "~0%"
    assert provenance_fact_share_label({"FACT": 1.0, "ESTIMATE": 0.0, "MODEL": 0.0}) == "~100%"


def test_provenance_fact_share_label_tracks_breakdown():
    # End-to-end: a single-FACT corpus rounds to ~100%; the label follows the corpus.
    breakdown = provenance_breakdown([Metric(1, Provenance("a", "high", "FACT"))])
    assert provenance_fact_share_label(breakdown) == "~100%"


def test_tag_enum_values():
    assert Tag.FACT.value == "FACT"
    assert Tag.ESTIMATE.value == "ESTIMATE"
    assert Tag.MODEL.value == "MODEL"
    assert str(Tag.FACT) == "Tag.FACT"
    assert f"{Tag.FACT}" == "Tag.FACT"


def _metric_sources(value: object, path: str = "") -> list[tuple[str, str]]:
    if isinstance(value, dict):
        if {"source", "confidence", "tag"} <= set(value):
            source = value["source"]
            return [(path, source)] if isinstance(source, str) else []
        rows: list[tuple[str, str]] = []
        for key, child in value.items():
            child_path = f"{path}.{key}" if path else str(key)
            rows.extend(_metric_sources(child, child_path))
        return rows
    if isinstance(value, list):
        rows = []
        for index, child in enumerate(value):
            rows.extend(_metric_sources(child, f"{path}[{index}]"))
        return rows
    return []


def test_core_yaml_sources_are_not_bare_unsupported_labels():
    bad: list[str] = []
    for path in (SECTORS_YAML, PROJECTIONS_YAML, FERMI_YAML, LEARNING_CURVES_YAML):
        data = load_yaml(path)
        for location, source in _metric_sources(data):
            lowered = source.strip().lower()
            if lowered in LOW_INFORMATION_SOURCES or any(
                pattern.search(source) for pattern in LOW_INFORMATION_SOURCE_PATTERNS
            ):
                bad.append(f"{Path(path).name}:{location} -> {source!r}")
    assert bad == []
