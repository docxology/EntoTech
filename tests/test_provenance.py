"""Tests for provenance — fail-closed parsing and tag accounting (no mocks)."""

import pytest

from entotech.provenance import (
    Metric,
    Provenance,
    Tag,
    parse_metric,
    provenance_breakdown,
)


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


def test_bad_tag_raises():
    with pytest.raises(ValueError, match="tag"):
        Provenance(source="x", confidence="high", tag="BOGUS")


def test_bad_confidence_raises():
    with pytest.raises(ValueError, match="confidence"):
        Provenance(source="x", confidence="sometimes", tag="FACT")


def test_empty_source_raises():
    with pytest.raises(ValueError, match="source"):
        Provenance(source="", confidence="high", tag="FACT")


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


def test_tag_enum_values():
    assert Tag.FACT.value == "FACT"
    assert Tag.ESTIMATE.value == "ESTIMATE"
    assert Tag.MODEL.value == "MODEL"
