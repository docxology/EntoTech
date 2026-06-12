"""Tests for provenance-bearing methodology configuration."""

from __future__ import annotations

import textwrap

import pytest

from entotech import methodology as mt


def test_real_methodology_config_loads_horizon_and_thresholds():
    config = mt.load_methodology_config()
    assert config.base_year == 2024
    assert config.horizon_year == 2035
    assert config.horizon_years == 11
    assert config.source_stale_after_days == 365
    assert config.risk_floor_default == pytest.approx(0.08)
    assert "regulation" in config.diligence_gate_topics


def test_methodology_config_rejects_unknown_nested_keys(tmp_path):
    p = tmp_path / "methodology.yaml"
    metric = "{value: 1, source: x, confidence: high, tag: MODEL}"
    p.write_text(
        textwrap.dedent(
            f"""
            time:
              base_year: {{value: 2024, source: x, confidence: high, tag: MODEL}}
              horizon_year: {{value: 2035, source: x, confidence: high, tag: MODEL}}
            portfolio:
              confidence_risk:
                high: {{value: 0.0, source: x, confidence: high, tag: MODEL}}
              maturity_weight_default: {{value: 0.5, source: x, confidence: high, tag: MODEL}}
              return_weight_default: {{value: 0.5, source: x, confidence: high, tag: MODEL}}
              risk_epsilon: {metric}
              one_percentage_point_shock: {metric}
              risk_floor_default: {metric}
              max_weight_default: {metric}
              return_ceiling_default: {metric}
            projection:
              saturation_horizon_year: {{value: 2100, source: x, confidence: high, tag: MODEL}}
            evidence:
              source_stale_after_days: {metric}
              source_type_rank:
                official: {metric}
              confidence_rank:
                high: {metric}
              diligence_gate_topics:
                values: [regulation]
                source: x
                confidence: high
                tag: MODEL
              recalibration_decisions:
                values: [revised]
                source: x
                confidence: high
                tag: MODEL
              depth_thresholds:
                min_records_per_sector: {metric}
                min_topics_per_sector: {metric}
                min_source_types_per_sector: {metric}
                min_high_confidence_per_sector: {metric}
                typo: {metric}
            """
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="unknown keys"):
        mt.load_methodology_config(path=p)
