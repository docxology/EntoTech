"""Tests for provenance-bearing methodology configuration."""

from __future__ import annotations

import textwrap
from datetime import date

import pytest

from entotech import methodology as mt


def test_real_methodology_config_loads_horizon_and_thresholds():
    config = mt.load_methodology_config()
    assert config.base_year == 2024
    assert config.horizon_year == 2035
    assert config.horizon_years == 11
    assert config.source_stale_after_days == 365
    assert config.risk_floor_default == pytest.approx(0.08)
    assert config.simulation_fermi_sample_size == 100000
    assert config.simulation_aggregate_sample_size == 100000
    assert config.simulation_diagnostic_batch_count == 4
    assert config.simulation_quantile_method == "linear"
    assert "regulation" in config.diligence_gate_topics


def test_methodology_config_reads_optional_as_of(tmp_path):
    body = _valid_methodology_yaml().replace(
        "time:\n",
        'as_of: {value: "2026-07-31", source: x, confidence: high, tag: MODEL}\ntime:\n',
        1,
    )
    config = mt.load_methodology_config(path=_write(tmp_path, body))
    assert config.as_of == date(2026, 7, 31)


def test_methodology_config_as_of_none_when_absent(tmp_path):
    # The synthetic valid builder omits as_of: it must load with as_of=None so the
    # existing suite of loader tests is unaffected and behaviour falls back to the
    # runtime date in the generator.
    config = mt.load_methodology_config(path=_write(tmp_path, _valid_methodology_yaml()))
    assert config.as_of is None


def test_methodology_config_rejects_bad_as_of(tmp_path):
    body = _valid_methodology_yaml().replace(
        "time:\n",
        'as_of: {value: "not-a-date", source: x, confidence: high, tag: MODEL}\ntime:\n',
        1,
    )
    with pytest.raises(ValueError, match="ISO date"):
        mt.load_methodology_config(path=_write(tmp_path, body))


def test_methodology_config_rejects_unknown_meta_key(tmp_path):
    body = _valid_methodology_yaml().replace("time:\n", "meta:\n  typo: 1\ntime:\n", 1)
    with pytest.raises(ValueError, match="meta unknown keys"):
        mt.load_methodology_config(path=_write(tmp_path, body))


def test_methodology_config_rejects_non_integer_schema_version(tmp_path):
    body = _valid_methodology_yaml().replace("time:\n", "meta:\n  schema_version: '1'\ntime:\n", 1)
    with pytest.raises(ValueError, match="schema_version must be an integer"):
        mt.load_methodology_config(path=_write(tmp_path, body))


def test_methodology_config_accepts_bare_meta_note(tmp_path):
    body = _valid_methodology_yaml().replace("time:\n", "meta:\n  note: n\ntime:\n", 1)
    config = mt.load_methodology_config(path=_write(tmp_path, body))
    assert config.horizon_year == 2035


def test_methodology_config_rejects_unknown_top_level_key(tmp_path):
    body = "as_of_typo: 1\n" + _valid_methodology_yaml()
    with pytest.raises(ValueError, match="unknown top-level keys"):
        mt.load_methodology_config(path=_write(tmp_path, body))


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
              numerical_tolerance: {metric}
              one_percentage_point_shock: {metric}
              risk_floor_default: {metric}
              max_weight_default: {metric}
              return_ceiling_default: {metric}
            sensitivity:
              confidence_weights: {{values: [0.0, 0.5, 1.0], source: x,
                confidence: high, tag: MODEL}}
              risk_floors: {{values: [0.05, 0.1], source: x, confidence: high,
                tag: MODEL}}
              concentration_caps: {{values: [0.25, 0.5], source: x,
                confidence: high, tag: MODEL}}
              scenario_dependence: {{values: [0.0, 1.0], source: x,
                confidence: high, tag: MODEL}}
            projection:
              saturation_horizon_year: {{value: 2100, source: x, confidence: high, tag: MODEL}}
            valuation:
              irr_lower_bound: {{value: -0.9999, source: x, confidence: high, tag: MODEL}}
              irr_upper_bound: {{value: 10.0, source: x, confidence: high, tag: MODEL}}
              irr_max_iterations: {{value: 100, source: x, confidence: high, tag: MODEL}}
              irr_rate_tolerance: {{value: 0.000000000001, source: x, confidence: high, tag: MODEL}}
              business_plan_hurdle_rate: {{value: 0.10, source: x, confidence: high, tag: MODEL}}
              npv_sensitivity_min_rate: {{value: 0.0, source: x, confidence: high, tag: MODEL}}
              npv_sensitivity_max_rate: {{value: 0.40, source: x, confidence: high, tag: MODEL}}
              npv_sensitivity_step: {{value: 0.01, source: x, confidence: high, tag: MODEL}}
            historical:
              pre1500_source_cutoff_year: {{value: 1500, source: x, confidence: high, tag: MODEL}}
              pre1900_source_cutoff_year: {{value: 1900, source: x, confidence: high, tag: MODEL}}
              source_era_bands:
                - id: era
                  label: era
                  start_year: {{value: -350, source: x, confidence: high, tag: MODEL}}
                  end_year: {{value: 400, source: x, confidence: high, tag: MODEL}}
                  reading: reading
            simulation:
              default_seed: {metric}
              fermi_sample_size: {metric}
              aggregate_sample_size: {metric}
              diagnostic_batch_count: {metric}
              confidence_level: {metric}
              relative_mcse_target: {metric}
              absolute_mcse_target: {metric}
              quantile_stability_target: {metric}
              quantile_method:
                value: linear
                source: x
                confidence: high
                tag: MODEL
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
              typo: {metric}
            """
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="unknown keys"):
        mt.load_methodology_config(path=p)


def _valid_methodology_yaml(
    *, base_year: int = 2024, horizon_year: int = 2035, saturation_horizon_year: int = 2100
) -> str:
    """A complete, valid methodology YAML body with tunable year knobs."""
    return textwrap.dedent(
        f"""
        time:
          base_year: {{value: {base_year}, source: x, confidence: high, tag: MODEL}}
          horizon_year: {{value: {horizon_year}, source: x, confidence: high, tag: MODEL}}
        portfolio:
          confidence_risk:
            high: {{value: 0.0, source: x, confidence: high, tag: MODEL}}
          maturity_weight_default: {{value: 0.5, source: x, confidence: high, tag: MODEL}}
          return_weight_default: {{value: 0.5, source: x, confidence: high, tag: MODEL}}
          risk_epsilon: {{value: 0.01, source: x, confidence: high, tag: MODEL}}
          numerical_tolerance: {{value: 0.000000000001, source: x, confidence: high, tag: MODEL}}
          one_percentage_point_shock: {{value: 0.01, source: x, confidence: high, tag: MODEL}}
          risk_floor_default: {{value: 0.08, source: x, confidence: high, tag: MODEL}}
          max_weight_default: {{value: 0.4, source: x, confidence: high, tag: MODEL}}
          return_ceiling_default: {{value: 0.3, source: x, confidence: high, tag: MODEL}}
        sensitivity:
          confidence_weights: {{values: [0.0, 0.5, 1.0], source: x, confidence: high, tag: MODEL}}
          risk_floors: {{values: [0.05, 0.1], source: x, confidence: high, tag: MODEL}}
          concentration_caps: {{values: [0.25, 0.5], source: x, confidence: high, tag: MODEL}}
          scenario_dependence: {{values: [0.0, 1.0], source: x, confidence: high, tag: MODEL}}
        projection:
          saturation_horizon_year:
            {{value: {saturation_horizon_year}, source: x, confidence: high, tag: MODEL}}
        valuation:
          irr_lower_bound: {{value: -0.9999, source: x, confidence: high, tag: MODEL}}
          irr_upper_bound: {{value: 10.0, source: x, confidence: high, tag: MODEL}}
          irr_max_iterations: {{value: 100, source: x, confidence: high, tag: MODEL}}
          irr_rate_tolerance: {{value: 0.000000000001, source: x, confidence: high, tag: MODEL}}
          business_plan_hurdle_rate: {{value: 0.10, source: x, confidence: high, tag: MODEL}}
          npv_sensitivity_min_rate: {{value: 0.0, source: x, confidence: high, tag: MODEL}}
          npv_sensitivity_max_rate: {{value: 0.40, source: x, confidence: high, tag: MODEL}}
          npv_sensitivity_step: {{value: 0.01, source: x, confidence: high, tag: MODEL}}
        historical:
          pre1500_source_cutoff_year: {{value: 1500, source: x, confidence: high, tag: MODEL}}
          pre1900_source_cutoff_year: {{value: 1900, source: x, confidence: high, tag: MODEL}}
          source_era_bands:
            - id: era
              label: era
              start_year: {{value: -350, source: x, confidence: high, tag: MODEL}}
              end_year: {{value: 400, source: x, confidence: high, tag: MODEL}}
              reading: reading
        simulation:
          default_seed: {{value: 2024, source: x, confidence: high, tag: MODEL}}
          fermi_sample_size: {{value: 100, source: x, confidence: high, tag: MODEL}}
          aggregate_sample_size: {{value: 100, source: x, confidence: high, tag: MODEL}}
          diagnostic_batch_count: {{value: 4, source: x, confidence: high, tag: MODEL}}
          confidence_level: {{value: 0.95, source: x, confidence: high, tag: MODEL}}
          relative_mcse_target: {{value: 0.01, source: x, confidence: high, tag: MODEL}}
          absolute_mcse_target: {{value: 0.001, source: x, confidence: high, tag: MODEL}}
          quantile_stability_target: {{value: 0.05, source: x, confidence: high, tag: MODEL}}
          quantile_method: {{value: linear, source: x, confidence: high, tag: MODEL}}
        evidence:
          source_stale_after_days: {{value: 365, source: x, confidence: high, tag: MODEL}}
          source_type_rank:
            official: {{value: 3, source: x, confidence: high, tag: MODEL}}
          confidence_rank:
            high: {{value: 3, source: x, confidence: high, tag: MODEL}}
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
        """
    )


def _write(tmp_path, body: str):
    p = tmp_path / "methodology.yaml"
    p.write_text(body, encoding="utf-8")
    return p


def test_synthetic_valid_yaml_loads(tmp_path):
    # Guards the negative tests below: the builder must itself be valid.
    config = mt.load_methodology_config(path=_write(tmp_path, _valid_methodology_yaml()))
    assert config.horizon_years == 11
    assert config.saturation_horizon_year == 2100


def test_quantile_method_rejects_unknown_numpy_method(tmp_path):
    body = _valid_methodology_yaml().replace(
        "quantile_method: {value: linear, source: x, confidence: high, tag: MODEL}",
        "quantile_method: {value: invented_method, source: x, confidence: high, tag: MODEL}",
    )
    with pytest.raises(ValueError, match="quantile_method"):
        mt.load_methodology_config(path=_write(tmp_path, body))


def test_horizon_not_after_base_year_raises(tmp_path):
    body = _valid_methodology_yaml(base_year=2035, horizon_year=2035)
    with pytest.raises(ValueError, match="horizon_year must exceed"):
        mt.load_methodology_config(path=_write(tmp_path, body))


def test_saturation_before_horizon_raises(tmp_path):
    body = _valid_methodology_yaml(horizon_year=2035, saturation_horizon_year=2030)
    with pytest.raises(ValueError, match="saturation_horizon_year must be >="):
        mt.load_methodology_config(path=_write(tmp_path, body))


def test_mapping_requires_dict():
    with pytest.raises(ValueError, match="must be a mapping"):
        mt._mapping({"time": 5}, "time", {"a"})


def test_mapping_reports_missing_keys():
    with pytest.raises(ValueError, match="missing required keys"):
        mt._mapping({"time": {}}, "time", {"a"})


def test_metric_float_requires_mapping():
    with pytest.raises(ValueError, match="must be a metric mapping"):
        mt._metric_float(5, "portfolio.risk_epsilon")


def test_metric_int_requires_mapping():
    with pytest.raises(ValueError, match="must be a metric mapping"):
        mt._metric_int("x", "time.base_year")


def test_metric_int_rejects_fractional_value():
    raw = {"value": 2024.5, "source": "x", "confidence": "high", "tag": "MODEL"}
    with pytest.raises(ValueError, match="finite integer"):
        mt._metric_int(raw, "time.base_year")


def test_metric_float_rejects_nonfinite_value():
    raw = {"value": float("nan"), "source": "x", "confidence": "high", "tag": "MODEL"}
    with pytest.raises(ValueError, match="finite"):
        mt._metric_float(raw, "simulation.confidence_level")


def test_metric_float_map_rejects_empty():
    with pytest.raises(ValueError, match="non-empty mapping"):
        mt._metric_float_map({}, "portfolio.confidence_risk")


def test_metric_int_map_rejects_empty():
    with pytest.raises(ValueError, match="non-empty mapping"):
        mt._metric_int_map({}, "evidence.source_type_rank")


def test_string_values_requires_mapping():
    with pytest.raises(ValueError, match="must be a mapping"):
        mt._string_values([], "evidence.diligence_gate_topics")


def test_string_values_reports_missing_keys():
    with pytest.raises(ValueError, match="missing required keys"):
        mt._string_values({"values": []}, "evidence.diligence_gate_topics")


def test_string_values_reports_unknown_keys():
    raw = {"values": ["a"], "source": "x", "confidence": "high", "tag": "MODEL", "extra": 1}
    with pytest.raises(ValueError, match="unknown keys"):
        mt._string_values(raw, "evidence.diligence_gate_topics")


def test_string_values_rejects_non_string_values():
    raw = {"values": "not-a-list", "source": "x", "confidence": "high", "tag": "MODEL"}
    with pytest.raises(ValueError, match="must be a list of non-empty strings"):
        mt._string_values(raw, "evidence.diligence_gate_topics")
