"""Loader-validation depth tests.

The fail-closed loaders reject malformed configuration *before* any calculation.
Each case below hands a loader a YAML with exactly one defect and asserts it raises,
so the schema's rejection surface is exercised beyond the happy path. These are
real-runner tests over synthetic YAML (no mocking), matching the project discipline.

Grouped by module to keep failures attributable.
"""

from __future__ import annotations

import textwrap
from pathlib import Path

import pytest

from entotech import business_plan as bp
from entotech import claims as cl
from entotech import corpus as cmod
from entotech import evidence as ev
from entotech import fermi as fr
from entotech import methodology as mt
from entotech import projections as pj
from entotech import recalibration as rc
from entotech import sectors as sc
from entotech import tech_tree as tt


def _write(path: Path, body: str) -> Path:
    path.write_text(textwrap.dedent(body), encoding="utf-8")
    return path


# --------------------------------------------------------------------------- #
# methodology.yaml — numeric range validations
# --------------------------------------------------------------------------- #


def _valid_methodology() -> str:
    return textwrap.dedent(
        """\
        time:
          base_year: {value: 2024, source: x, confidence: high, tag: MODEL}
          horizon_year: {value: 2035, source: x, confidence: high, tag: MODEL}
        portfolio:
          confidence_risk:
            high: {value: 0.0, source: x, confidence: high, tag: MODEL}
          maturity_weight_default: {value: 0.5, source: x, confidence: high, tag: MODEL}
          return_weight_default: {value: 0.5, source: x, confidence: high, tag: MODEL}
          risk_epsilon: {value: 0.000001, source: x, confidence: high, tag: MODEL}
          numerical_tolerance: {value: 0.000000000001, source: x, confidence: high, tag: MODEL}
          one_percentage_point_shock: {value: 0.01, source: x, confidence: high, tag: MODEL}
          risk_floor_default: {value: 0.08, source: x, confidence: high, tag: MODEL}
          max_weight_default: {value: 0.35, source: x, confidence: high, tag: MODEL}
          return_ceiling_default: {value: 0.35, source: x, confidence: high, tag: MODEL}
        sensitivity:
          confidence_weights: {values: [0.0, 0.5, 1.0], source: x, confidence: high, tag: MODEL}
          risk_floors: {values: [0.05, 0.1], source: x, confidence: high, tag: MODEL}
          concentration_caps: {values: [0.25, 0.5], source: x, confidence: high, tag: MODEL}
          scenario_dependence: {values: [0.0, 1.0], source: x, confidence: high, tag: MODEL}
        projection:
          saturation_horizon_year: {value: 2100, source: x, confidence: high, tag: MODEL}
        valuation:
          irr_lower_bound: {value: -0.9999, source: x, confidence: high, tag: MODEL}
          irr_upper_bound: {value: 10.0, source: x, confidence: high, tag: MODEL}
          irr_max_iterations: {value: 100, source: x, confidence: high, tag: MODEL}
          irr_rate_tolerance: {value: 0.000000000001, source: x, confidence: high, tag: MODEL}
          business_plan_hurdle_rate: {value: 0.10, source: x, confidence: high, tag: MODEL}
          npv_sensitivity_min_rate: {value: 0.0, source: x, confidence: high, tag: MODEL}
          npv_sensitivity_max_rate: {value: 0.40, source: x, confidence: high, tag: MODEL}
          npv_sensitivity_step: {value: 0.01, source: x, confidence: high, tag: MODEL}
        historical:
          pre1500_source_cutoff_year: {value: 1500, source: x, confidence: high, tag: MODEL}
          pre1900_source_cutoff_year: {value: 1900, source: x, confidence: high, tag: MODEL}
          source_era_bands:
            - id: era
              label: era
              start_year: {value: -350, source: x, confidence: high, tag: MODEL}
              end_year: {value: 400, source: x, confidence: high, tag: MODEL}
              reading: reading
        simulation:
          default_seed: {value: 2024, source: x, confidence: high, tag: MODEL}
          fermi_sample_size: {value: 100, source: x, confidence: high, tag: MODEL}
          aggregate_sample_size: {value: 100, source: x, confidence: high, tag: MODEL}
          diagnostic_batch_count: {value: 4, source: x, confidence: high, tag: MODEL}
          confidence_level: {value: 0.95, source: x, confidence: high, tag: MODEL}
          relative_mcse_target: {value: 0.01, source: x, confidence: high, tag: MODEL}
          absolute_mcse_target: {value: 0.001, source: x, confidence: high, tag: MODEL}
          quantile_stability_target: {value: 0.05, source: x, confidence: high, tag: MODEL}
          quantile_method: {value: linear, source: x, confidence: high, tag: MODEL}
        evidence:
          source_stale_after_days: {value: 365, source: x, confidence: high, tag: MODEL}
          source_type_rank:
            official: {value: 3, source: x, confidence: high, tag: MODEL}
          confidence_rank:
            high: {value: 3, source: x, confidence: high, tag: MODEL}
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


def _mload(tmp_path: Path, body: str) -> None:
    mt.load_methodology_config(path=_write(tmp_path / "methodology.yaml", body))


def test_m_irr_upper_not_above_lower_raises(tmp_path):
    with pytest.raises(ValueError, match="IRR bracket"):
        _mload(
            tmp_path,
            _valid_methodology().replace(
                "irr_upper_bound: {value: 10.0", "irr_upper_bound: {value: -2.0", 1
            ),
        )


def test_m_numerical_tolerance_nonpositive_raises(tmp_path):
    with pytest.raises(ValueError, match="numerical_tolerance"):
        _mload(
            tmp_path,
            _valid_methodology().replace(
                "numerical_tolerance: {value: 0.000000000001", "numerical_tolerance: {value: 0", 1
            ),
        )


def test_m_confidence_weights_out_of_range_raises(tmp_path):
    with pytest.raises(ValueError, match="confidence_weights"):
        _mload(
            tmp_path,
            _valid_methodology().replace("values: [0.0, 0.5, 1.0]", "values: [0.0, 1.5]", 1),
        )


def test_m_risk_floors_out_of_range_raises(tmp_path):
    with pytest.raises(ValueError, match="risk_floors"):
        _mload(
            tmp_path, _valid_methodology().replace("values: [0.05, 0.1]", "values: [0.05, -0.1]", 1)
        )


def test_m_concentration_caps_zero_raises(tmp_path):
    with pytest.raises(ValueError, match="concentration_caps"):
        _mload(
            tmp_path, _valid_methodology().replace("values: [0.25, 0.5]", "values: [0.25, 0.0]", 1)
        )


def test_m_scenario_dependence_out_of_range_raises(tmp_path):
    with pytest.raises(ValueError, match="scenario_dependence"):
        _mload(
            tmp_path, _valid_methodology().replace("values: [0.0, 1.0]", "values: [0.0, 2.0]", 1)
        )


def test_m_npv_sensitivity_bounds_unordered_raises(tmp_path):
    with pytest.raises(ValueError, match="ordered"):
        _mload(
            tmp_path,
            _valid_methodology().replace(
                "npv_sensitivity_min_rate: {value: 0.0", "npv_sensitivity_min_rate: {value: 0.5", 1
            ),
        )


def test_m_npv_sensitivity_step_too_big_raises(tmp_path):
    with pytest.raises(ValueError, match="fit within"):
        _mload(
            tmp_path,
            _valid_methodology().replace(
                "npv_sensitivity_step: {value: 0.01", "npv_sensitivity_step: {value: 0.9", 1
            ),
        )


def test_m_pre1900_cutoff_not_after_pre1500_raises(tmp_path):
    with pytest.raises(ValueError, match="cutoffs"):
        _mload(
            tmp_path,
            _valid_methodology().replace(
                "pre1900_source_cutoff_year: {value: 1900",
                "pre1900_source_cutoff_year: {value: 1400",
                1,
            ),
        )


def test_m_negative_seed_raises(tmp_path):
    with pytest.raises(ValueError, match="non-negative"):
        _mload(
            tmp_path,
            _valid_methodology().replace(
                "default_seed: {value: 2024", "default_seed: {value: -1", 1
            ),
        )


def test_m_fermi_sample_size_too_small_raises(tmp_path):
    with pytest.raises(ValueError, match="sample sizes"):
        _mload(
            tmp_path,
            _valid_methodology().replace(
                "fermi_sample_size: {value: 100", "fermi_sample_size: {value: 1", 1
            ),
        )


def test_m_fermi_not_divisible_by_batch_raises(tmp_path):
    with pytest.raises(ValueError, match="divide evenly"):
        _mload(
            tmp_path,
            _valid_methodology().replace(
                "fermi_sample_size: {value: 100", "fermi_sample_size: {value: 101", 1
            ),
        )


def test_m_confidence_level_out_of_range_raises(tmp_path):
    with pytest.raises(ValueError, match="confidence_level"):
        _mload(
            tmp_path,
            _valid_methodology().replace(
                "confidence_level: {value: 0.95", "confidence_level: {value: 1.5", 1
            ),
        )


def test_m_relative_mcse_target_nonpositive_raises(tmp_path):
    with pytest.raises(ValueError, match="relative_mcse_target"):
        _mload(
            tmp_path,
            _valid_methodology().replace(
                "relative_mcse_target: {value: 0.01", "relative_mcse_target: {value: 0", 1
            ),
        )


def test_m_quantile_stability_target_nonpositive_raises(tmp_path):
    with pytest.raises(ValueError, match="quantile_stability_target"):
        _mload(
            tmp_path,
            _valid_methodology().replace(
                "quantile_stability_target: {value: 0.05",
                "quantile_stability_target: {value: -1",
                1,
            ),
        )


def test_m_saturation_before_horizon_raises(tmp_path):
    with pytest.raises(ValueError, match="saturation_horizon_year"):
        _mload(
            tmp_path,
            _valid_methodology().replace(
                "saturation_horizon_year: {value: 2100", "saturation_horizon_year: {value: 2030", 1
            ),
        )


# --------------------------------------------------------------------------- #
# recalibration_decisions.yaml
# --------------------------------------------------------------------------- #


def _recal_decision(
    identifier: str,
    decision: str = "revised",
    prior: int = 7,
    revised: int = 8,
    metric: str = "trl",
    target: str = "sectors.insect_feed.trl",
) -> str:
    return textwrap.dedent(
        f"""\
          - id: {identifier}
            target: {target}
            sector_id: insect_feed
            metric: {metric}
            prior_value: {prior}
            revised_value: {revised}
            unit: trl
            source_keys: [FEED-MARKET]
            source_type: trade_report
            confidence: medium
            tag: ESTIMATE
            decision: {decision}
            rationale: r
        """
    )


def _recal_yaml(*decisions: str) -> str:
    return 'meta:\n  as_of: "2026-07-01"\n  note: n\ndecisions:\n' + "".join(decisions)


def _recal_refs(tmp_path: Path) -> Path:
    return _write(tmp_path / "99_references.md", "- **[FEED-MARKET]** Example\n")


def test_r_duplicate_id_raises(tmp_path):
    path = _write(
        tmp_path / "recal.yaml", _recal_yaml(_recal_decision("d1"), _recal_decision("d1"))
    )
    with pytest.raises(ValueError, match="duplicate recalibration decision id"):
        rc.load_recalibration_decisions(path=path)


def test_r_invalid_metric_raises(tmp_path):
    path = _write(
        tmp_path / "recal.yaml",
        _recal_yaml(_recal_decision("d1", metric="bogus", target="sectors.insect_feed.bogus")),
    )
    with pytest.raises(ValueError, match="metric"):
        rc.load_recalibration_decisions(path=path)


def test_r_held_requires_equal_values_raises(tmp_path):
    path = _write(
        tmp_path / "recal.yaml",
        _recal_yaml(_recal_decision("d1", decision="held", prior=9, revised=8)),
    )
    with pytest.raises(ValueError, match="held decisions"):
        rc.load_recalibration_decisions(path=path)


def test_r_unknown_source_key_raises(tmp_path):
    body = _recal_yaml(_recal_decision("d1")).replace(
        "source_keys: [FEED-MARKET]", "source_keys: [NOPE]", 1
    )
    path = _write(tmp_path / "recal.yaml", body)
    with pytest.raises(ValueError, match="source_keys"):
        rc.load_recalibration_decisions(path=path, references_path=_recal_refs(tmp_path))


def test_r_revised_must_change_value_raises(tmp_path):
    path = _write(tmp_path / "recal.yaml", _recal_yaml(_recal_decision("d1", prior=8, revised=8)))
    with pytest.raises(ValueError, match="revised decisions must change"):
        rc.load_recalibration_decisions(path=path)


def test_r_live_value_mismatch_raises(tmp_path):
    path = _write(
        tmp_path / "recal.yaml",
        _recal_yaml(_recal_decision("d1", revised=3)),
    )
    sectors = sc.load_sectors()
    with pytest.raises(ValueError, match="does not match live"):
        rc.load_recalibration_decisions(
            path=path,
            valid_sector_ids={s.id for s in sectors},
            sectors=sectors,
            references_path=Path(__file__).resolve().parents[1]
            / "docs"
            / "manuscript"
            / "99_references.md",
        )


# --------------------------------------------------------------------------- #
# sector_overlap.yaml — scenarios (reads module-global path; repoint it)
# --------------------------------------------------------------------------- #


def _overlap_yaml(
    *, meta: str = "", overlaps: str = "[]", higher: str = "[]", scenarios: str = "[]"
) -> str:
    return textwrap.dedent(
        f"""\
        {meta}overlaps: {overlaps}
        higher_order: {higher}
        scenarios: {scenarios}
        """
    )


def test_overlap_scenario_missing_key_raises(tmp_path, monkeypatch):
    scenarios = (
        "[\n"
        "  {id: base_overlap, pairwise_multiplier: {value: 1.0, source: s, confidence: low, tag: MODEL},\n"
        "   higher_order_multiplier: {value: 1.0, source: s, confidence: low, tag: MODEL}}\n"
        "]"
    )
    p = _write(tmp_path / "sector_overlap.yaml", _overlap_yaml(scenarios=scenarios))
    monkeypatch.setattr(cmod, "SECTOR_OVERLAP_YAML", p)
    with pytest.raises(ValueError, match="missing required keys"):
        cmod._load_sector_overlap_config({"insect_feed"})


def test_overlap_scenario_unknown_key_raises(tmp_path, monkeypatch):
    scenarios = (
        "[\n"
        "  {id: s1, pairwise_multiplier: {value: 1.0, source: s, confidence: low, tag: MODEL},\n"
        "   higher_order_multiplier: {value: 1.0, source: s, confidence: low, tag: MODEL},\n"
        "   dependence: {value: 0.5, source: s, confidence: low, tag: MODEL}, extra: 1}\n"
        "]"
    )
    p = _write(tmp_path / "sector_overlap.yaml", _overlap_yaml(scenarios=scenarios))
    monkeypatch.setattr(cmod, "SECTOR_OVERLAP_YAML", p)
    with pytest.raises(ValueError, match="unknown keys"):
        cmod._load_sector_overlap_config({"insect_feed"})


def test_overlap_duplicate_scenario_id_raises(tmp_path, monkeypatch):
    scenarios = (
        "[\n"
        "  {id: base_overlap, pairwise_multiplier: {value: 1.0, source: s, confidence: low, tag: MODEL},\n"
        "   higher_order_multiplier: {value: 1.0, source: s, confidence: low, tag: MODEL},\n"
        "   dependence: {value: 0.5, source: s, confidence: low, tag: MODEL}},\n"
        "  {id: base_overlap, pairwise_multiplier: {value: 1.0, source: s, confidence: low, tag: MODEL},\n"
        "   higher_order_multiplier: {value: 1.0, source: s, confidence: low, tag: MODEL},\n"
        "   dependence: {value: 0.5, source: s, confidence: low, tag: MODEL}}\n"
        "]"
    )
    p = _write(tmp_path / "sector_overlap.yaml", _overlap_yaml(scenarios=scenarios))
    monkeypatch.setattr(cmod, "SECTOR_OVERLAP_YAML", p)
    with pytest.raises(ValueError, match="duplicate overlap scenario"):
        cmod._load_sector_overlap_config({"insect_feed"})


def test_overlap_negative_multiplier_raises(tmp_path, monkeypatch):
    scenarios = (
        "[\n"
        "  {id: lo, pairwise_multiplier: {value: -1.0, source: s, confidence: low, tag: MODEL},\n"
        "   higher_order_multiplier: {value: 1.0, source: s, confidence: low, tag: MODEL},\n"
        "   dependence: {value: 0.0, source: s, confidence: low, tag: MODEL}}\n"
        "]"
    )
    p = _write(tmp_path / "sector_overlap.yaml", _overlap_yaml(scenarios=scenarios))
    monkeypatch.setattr(cmod, "SECTOR_OVERLAP_YAML", p)
    with pytest.raises(ValueError, match="non-negative"):
        cmod._load_sector_overlap_config({"insect_feed"})


def test_overlap_dependence_out_of_range_raises(tmp_path, monkeypatch):
    scenarios = (
        "[\n"
        "  {id: hi, pairwise_multiplier: {value: 1.0, source: s, confidence: low, tag: MODEL},\n"
        "   higher_order_multiplier: {value: 1.0, source: s, confidence: low, tag: MODEL},\n"
        "   dependence: {value: 1.5, source: s, confidence: low, tag: MODEL}}\n"
        "]"
    )
    p = _write(tmp_path / "sector_overlap.yaml", _overlap_yaml(scenarios=scenarios))
    monkeypatch.setattr(cmod, "SECTOR_OVERLAP_YAML", p)
    with pytest.raises(ValueError, match="dependence"):
        cmod._load_sector_overlap_config({"insect_feed"})


def test_overlap_higher_order_duplicates_raises(tmp_path, monkeypatch):
    higher = (
        "[\n"
        "  {sectors: [insect_feed, insect_food, biocontrol],\n"
        "   fraction: {value: 0.03, source: s, confidence: speculative, tag: ESTIMATE}},\n"
        "  {sectors: [insect_food, biocontrol, insect_feed],\n"
        "   fraction: {value: 0.03, source: s, confidence: speculative, tag: ESTIMATE}}\n"
        "]"
    )
    p = _write(tmp_path / "sector_overlap.yaml", _overlap_yaml(higher=higher))
    monkeypatch.setattr(cmod, "SECTOR_OVERLAP_YAML", p)
    with pytest.raises(ValueError, match="duplicate higher-order"):
        cmod._load_sector_overlap_config({"insect_feed", "insect_food", "biocontrol"})


def test_overlap_meta_unknown_key_raises(tmp_path, monkeypatch):
    p = _write(
        tmp_path / "sector_overlap.yaml",
        """\
        meta:
          typo: 1
        overlaps: []
        higher_order: []
        scenarios: []
        """,
    )
    monkeypatch.setattr(cmod, "SECTOR_OVERLAP_YAML", p)
    with pytest.raises(ValueError, match="unknown keys"):
        cmod._load_sector_overlap_config({"insect_feed"})


# --------------------------------------------------------------------------- #
# projections.yaml loader
# --------------------------------------------------------------------------- #


def _valid_proj() -> str:
    return textwrap.dedent(
        """\
        meta:
          base_year: 2024
          horizon_year: 2035
          note: n
        defaults:
          scenarios:
            bear: {cagr_multiplier: {value: 0.75, source: s, confidence: medium, tag: MODEL}, probability: {value: 0.30, source: s, confidence: low, tag: MODEL}}
            base: {cagr_multiplier: {value: 1.0, source: s, confidence: medium, tag: MODEL}, probability: {value: 0.50, source: s, confidence: low, tag: MODEL}}
            bull: {cagr_multiplier: {value: 1.25, source: s, confidence: medium, tag: MODEL}, probability: {value: 0.20, source: s, confidence: low, tag: MODEL}}
        sectors:
          insect_feed:
            tam: {value: 5000, source: s, confidence: medium, tag: ESTIMATE}
            sam: {value: 3000, source: s, confidence: medium, tag: ESTIMATE}
            som: {value: 1000, source: s, confidence: medium, tag: ESTIMATE}
            adoption_ceiling: {value: 9000, source: s, confidence: medium, tag: ESTIMATE}
            t50_year: {value: 2031, source: s, confidence: medium, tag: ESTIMATE}
            steepness: {value: 0.3, source: s, confidence: medium, tag: ESTIMATE}
        """
    )


def test_p_defaults_unknown_key_raises(tmp_path):
    # `defaults` is validated by the scenario loaders, not load_projection_params.
    body = _valid_proj().replace("defaults:\n  scenarios:", "defaults:\n  typo: 1\n  scenarios:", 1)
    with pytest.raises(ValueError, match="defaults unknown keys"):
        pj.load_scenario_probabilities(path=_write(tmp_path / "projections.yaml", body))


def test_p_sector_required_key_missing_raises(tmp_path):
    body = _valid_proj().replace("som: {value: 1000", "som_typo: {value: 1000", 1)
    with pytest.raises(ValueError, match="missing required projection keys"):
        pj.load_projection_params(path=_write(tmp_path / "projections.yaml", body))


def test_p_sector_unknown_key_raises(tmp_path):
    body = _valid_proj().replace(
        "som: {value: 1000",
        "extra: {value: 1, source: s, confidence: medium, tag: MODEL}\n    som: {value: 1000",
        1,
    )
    with pytest.raises(ValueError, match="unknown projection keys"):
        pj.load_projection_params(path=_write(tmp_path / "projections.yaml", body))


def test_p_fractional_t50_raises(tmp_path):
    body = _valid_proj().replace("t50_year: {value: 2031", "t50_year: {value: 2031.5", 1)
    with pytest.raises(ValueError, match="t50_year"):
        pj.load_projection_params(path=_write(tmp_path / "projections.yaml", body))


def test_p_nonpositive_ceiling_raises(tmp_path):
    body = _valid_proj().replace(
        "adoption_ceiling: {value: 9000", "adoption_ceiling: {value: -1", 1
    )
    with pytest.raises(ValueError, match="adoption_ceiling"):
        pj.load_projection_params(path=_write(tmp_path / "projections.yaml", body))


def test_p_som_exceeds_adoption_ceiling_raises(tmp_path):
    body = _valid_proj().replace(
        "adoption_ceiling: {value: 9000", "adoption_ceiling: {value: 500", 1
    )
    with pytest.raises(ValueError, match="adoption_ceiling"):
        pj.load_projection_params(path=_write(tmp_path / "projections.yaml", body))


def test_p_scenario_probabilities_must_sum_to_one(tmp_path):
    body = _valid_proj().replace("value: 0.20", "value: 0.02", 1)
    with pytest.raises(ValueError, match="sum to 1"):
        pj.load_scenario_probabilities(path=_write(tmp_path / "projections.yaml", body))


def test_p_scenario_multiplier_unordered_raises(tmp_path):
    body = _valid_proj().replace("value: 0.75", "value: 1.3", 1)
    with pytest.raises(ValueError, match="ordered bear<=base<=bull"):
        pj.load_scenario_multipliers(path=_write(tmp_path / "projections.yaml", body))


# --------------------------------------------------------------------------- #
# sectors.yaml loader
# --------------------------------------------------------------------------- #


def _valid_sector() -> str:
    return textwrap.dedent(
        """\
        - id: insect_feed
          name: Feed
          description: d
          market_size_2024: {value: 1500, source: s, confidence: medium, tag: ESTIMATE}
          cagr: {value: 0.25, source: s, confidence: medium, tag: ESTIMATE}
          trl: {value: 8, source: s, confidence: high, tag: ESTIMATE}
          players: [A]
          business_models: [B]
          drivers: [C]
          risks: [D]
          frontier: false
          subsectors:
            - id: sub
              name: Sub
              market_size_2024: {value: 500, source: s, confidence: low, tag: ESTIMATE}
              cagr: {value: 0.2, source: s, confidence: low, tag: ESTIMATE}
        """
    )


def _sector_yaml(*sectors: str) -> str:
    return (
        "meta:\n  unit: USD_millions\n  base_year: 2024\n  horizon_year: 2035\n  note: n\nsectors:\n"
        + "".join(sectors)
    )


def _second_sector() -> str:
    return textwrap.dedent(
        """\
        - id: insect_food
          name: Food
          description: d
          market_size_2024: {value: 1200, source: s, confidence: medium, tag: ESTIMATE}
          cagr: {value: 0.22, source: s, confidence: medium, tag: ESTIMATE}
          trl: {value: 7, source: s, confidence: high, tag: ESTIMATE}
          players: [A]
          business_models: [B]
          drivers: [C]
          risks: [D]
          frontier: false
          subsectors: []
        """
    )


def test_s_sector_duplicate_id_raises(tmp_path):
    body = _sector_yaml(_valid_sector(), _valid_sector())
    with pytest.raises(ValueError, match="duplicate sector ids"):
        sc.load_sectors(path=_write(tmp_path / "sectors.yaml", body))


def test_s_sector_unknown_key_raises(tmp_path):
    body = _valid_sector().replace("description: d", "description: d\n  extra: 1", 1)
    with pytest.raises(ValueError, match="unknown keys"):
        sc.load_sectors(path=_write(tmp_path / "sectors.yaml", _sector_yaml(body)))


def test_s_frontier_not_bool_raises(tmp_path):
    body = _valid_sector().replace("frontier: false", "frontier: nope", 1)
    with pytest.raises(ValueError, match="frontier must be boolean"):
        sc.load_sectors(path=_write(tmp_path / "sectors.yaml", _sector_yaml(body)))


def test_s_nonempty_string_list_raises(tmp_path):
    body = _valid_sector().replace("players: [A]", "players: [A, '']", 1)
    with pytest.raises(ValueError, match="non-empty strings"):
        sc.load_sectors(path=_write(tmp_path / "sectors.yaml", _sector_yaml(body)))


def test_s_sector_trl_non_integer_raises(tmp_path):
    body = _valid_sector().replace("trl: {value: 8,", "trl: {value: 12.5,")
    with pytest.raises(ValueError, match="integer in \\[1, 9\\]"):
        sc.load_sectors(path=_write(tmp_path / "sectors.yaml", _sector_yaml(body)))


def test_s_sector_trl_out_of_range_raises(tmp_path):
    body = _valid_sector().replace("trl: {value: 8,", "trl: {value: 10,")
    with pytest.raises(ValueError, match="integer in \\[1, 9\\]"):
        sc.load_sectors(path=_write(tmp_path / "sectors.yaml", _sector_yaml(body)))


def test_s_sector_negative_market_raises(tmp_path):
    body = _valid_sector().replace(
        "market_size_2024: {value: 1500,", "market_size_2024: {value: -500,"
    )
    with pytest.raises(ValueError, match="market_size_2024 must be non-negative"):
        sc.load_sectors(path=_write(tmp_path / "sectors.yaml", _sector_yaml(body)))


def test_s_sector_negative_cagr_raises(tmp_path):
    body = _valid_sector().replace("cagr: {value: 0.25,", "cagr: {value: -0.2,")
    with pytest.raises(ValueError, match="cagr must be non-negative"):
        sc.load_sectors(path=_write(tmp_path / "sectors.yaml", _sector_yaml(body)))


def test_s_subsector_negative_cagr_raises(tmp_path):
    body = _valid_sector().replace(
        "cagr: {value: 0.2, source: s, confidence: low, tag: ESTIMATE}",
        "cagr: {value: -0.1, source: s, confidence: low, tag: ESTIMATE}",
    )
    with pytest.raises(ValueError, match="cagr must be non-negative"):
        sc.load_sectors(path=_write(tmp_path / "sectors.yaml", _sector_yaml(body)))


def test_s_subsector_duplicate_id_raises(tmp_path):
    body = textwrap.dedent(
        """\
        - id: insect_feed
          name: Feed
          description: d
          market_size_2024: {value: 1500, source: s, confidence: medium, tag: ESTIMATE}
          cagr: {value: 0.25, source: s, confidence: medium, tag: ESTIMATE}
          trl: {value: 8, source: s, confidence: high, tag: ESTIMATE}
          players: [A]
          business_models: [B]
          drivers: [C]
          risks: [D]
          frontier: false
          subsectors:
            - id: sub
              name: Sub
              market_size_2024: {value: 500, source: s, confidence: low, tag: ESTIMATE}
              cagr: {value: 0.2, source: s, confidence: low, tag: ESTIMATE}
            - id: sub
              name: Sub2
              market_size_2024: {value: 1, source: s, confidence: low, tag: ESTIMATE}
              cagr: {value: 0.1, source: s, confidence: low, tag: ESTIMATE}
        """
    )
    with pytest.raises(ValueError, match="duplicate subsector"):
        sc.load_sectors(path=_write(tmp_path / "sectors.yaml", _sector_yaml(body)))


def test_s_subsector_unknown_key_raises(tmp_path):
    body = textwrap.dedent(
        """\
        - id: insect_feed
          name: Feed
          description: d
          market_size_2024: {value: 1500, source: s, confidence: medium, tag: ESTIMATE}
          cagr: {value: 0.25, source: s, confidence: medium, tag: ESTIMATE}
          trl: {value: 8, source: s, confidence: high, tag: ESTIMATE}
          players: [A]
          business_models: [B]
          drivers: [C]
          risks: [D]
          frontier: false
          subsectors:
            - id: sub
              name: Sub
              market_size_2024: {value: 500, source: s, confidence: low, tag: ESTIMATE}
              extra: 1
              cagr: {value: 0.2, source: s, confidence: low, tag: ESTIMATE}
        """
    )
    with pytest.raises(ValueError, match="unknown keys"):
        sc.load_sectors(path=_write(tmp_path / "sectors.yaml", _sector_yaml(body)))


# --------------------------------------------------------------------------- #
# fermi_models.yaml loader
# --------------------------------------------------------------------------- #


def _valid_fermi_model() -> str:
    return textwrap.dedent(
        """\
        - id: m1
          name: M1
          description: d
          combine: product
          point_method: geometric
          unit: musd
          scale: {value: 1000, source: s, confidence: high, tag: MODEL}
          factors:
            - id: f1
              name: F1
              low: {value: 1, source: s, confidence: low, tag: ESTIMATE}
              mid: {value: 2, source: s, confidence: low, tag: ESTIMATE}
              high: {value: 3, source: s, confidence: low, tag: ESTIMATE}
        """
    )


def _fermi_yaml(*models: str) -> str:
    return "meta:\n  note: n\nmodels:\n" + "".join(models)


def test_f_duplicate_factor_id_raises(tmp_path):
    body = textwrap.dedent(
        """\
        - id: m1
          name: M1
          description: d
          combine: product
          point_method: geometric
          unit: musd
          scale: {value: 1000, source: s, confidence: high, tag: MODEL}
          factors:
            - id: f1
              name: F1
              low: {value: 1, source: s, confidence: low, tag: ESTIMATE}
              mid: {value: 2, source: s, confidence: low, tag: ESTIMATE}
              high: {value: 3, source: s, confidence: low, tag: ESTIMATE}
            - id: f1
              name: F2
              low: {value: 1, source: s, confidence: low, tag: ESTIMATE}
              mid: {value: 2, source: s, confidence: low, tag: ESTIMATE}
              high: {value: 3, source: s, confidence: low, tag: ESTIMATE}
        """
    )
    with pytest.raises(ValueError, match="duplicate factor ids"):
        fr.load_fermi_models(path=_write(tmp_path / "fermi_models.yaml", _fermi_yaml(body)))


def test_f_model_unknown_key_raises(tmp_path):
    body = _valid_fermi_model().replace("description: d", "description: d\n  extra: 1", 1)
    with pytest.raises(ValueError, match="unknown keys"):
        fr.load_fermi_models(path=_write(tmp_path / "fermi_models.yaml", _fermi_yaml(body)))


def test_f_factor_band_unordered_raises(tmp_path):
    body = _valid_fermi_model().replace("high: {value: 3", "high: {value: 0.5", 1)
    with pytest.raises(ValueError, match="low<=mid<=high"):
        fr.load_fermi_models(path=_write(tmp_path / "fermi_models.yaml", _fermi_yaml(body)))


def test_f_combine_invalid_raises(tmp_path):
    body = _valid_fermi_model().replace("combine: product", "combine: divide", 1)
    with pytest.raises(ValueError, match="combine must be"):
        fr.load_fermi_models(path=_write(tmp_path / "fermi_models.yaml", _fermi_yaml(body)))


def test_f_nonpositive_scale_raises(tmp_path):
    body = _valid_fermi_model().replace("value: 1000", "value: -5", 1)
    with pytest.raises(ValueError, match="scale"):
        fr.load_fermi_models(path=_write(tmp_path / "fermi_models.yaml", _fermi_yaml(body)))


# --------------------------------------------------------------------------- #
# business_plans.yaml loader
# --------------------------------------------------------------------------- #


def _valid_plan() -> str:
    return textwrap.dedent(
        """\
        - id: p1
          name: P1
          sector: insect_feed
          unit: t
          price_per_unit: {value: 2.0, source: s, confidence: medium, tag: ESTIMATE}
          variable_cost_per_unit: {value: 1.0, source: s, confidence: medium, tag: ESTIMATE}
          fixed_cost_annual: {value: 100, source: s, confidence: medium, tag: ESTIMATE}
          annual_units: {value: 1000, source: s, confidence: medium, tag: ESTIMATE}
          discount_rate: {value: 0.15, source: s, confidence: medium, tag: MODEL}
          cashflows_musd: {value: [-100, 20, 30, 40], source: s, confidence: medium, tag: MODEL}
          terminal_method: none
        """
    )


def _plan_yaml(*plans: str) -> str:
    return "meta:\n  currency: USD\n  note: n\nplans:\n" + "".join(plans)


def test_b_terminal_method_invalid_raises(tmp_path):
    body = _valid_plan().replace("terminal_method: none", "terminal_method: perpetuity", 1)
    with pytest.raises(ValueError, match="terminal_method must be gordon|none"):
        bp.load_business_plans(path=_write(tmp_path / "plans.yaml", _plan_yaml(body)))


def test_b_cashflows_too_short_raises(tmp_path):
    body = _valid_plan().replace("value: [-100, 20, 30, 40]", "value: [-100]", 1)
    with pytest.raises(ValueError, match="at least two periods"):
        bp.load_business_plans(path=_write(tmp_path / "plans.yaml", _plan_yaml(body)))


def test_b_duplicate_id_raises(tmp_path):
    body = _plan_yaml(
        _valid_plan().replace("id: p1", "id: dup", 1).replace("name: P1", "name: P1", 1),
        _valid_plan().replace("id: p1", "id: dup", 1).replace("name: P1", "name: P2", 1),
    )
    with pytest.raises(ValueError, match="duplicate business plan id"):
        bp.load_business_plans(path=_write(tmp_path / "plans.yaml", body))


def test_b_negative_discount_rate_raises(tmp_path):
    body = _valid_plan().replace("discount_rate: {value: 0.15", "discount_rate: {value: -2", 1)
    with pytest.raises(ValueError, match="greater than -1"):
        bp.load_business_plans(path=_write(tmp_path / "plans.yaml", _plan_yaml(body)))


def test_b_optional_terminal_growth_defaults_zero(tmp_path):
    plans = bp.load_business_plans(path=_write(tmp_path / "plans.yaml", _plan_yaml(_valid_plan())))
    assert plans["p1"].terminal_growth == 0.0


# --------------------------------------------------------------------------- #
# claims.yaml loader
# --------------------------------------------------------------------------- #


def _valid_claim() -> str:
    return textwrap.dedent(
        """\
        - id: c1
          statement: s
          source: src
          confidence: high
          tag: FACT
          value: 3.5
          unit: musd
        """
    )


def _claim_yaml(*claims: str) -> str:
    return "meta:\n  note: n\nclaims:\n" + "".join(claims)


def test_c_model_claim_requires_derivation(tmp_path):
    body = _valid_claim().replace("tag: FACT", "tag: MODEL", 1)
    with pytest.raises(ValueError, match="MODEL claims require a derivation"):
        cl.load_claims(path=_write(tmp_path / "claims.yaml", _claim_yaml(body)))


def test_c_unknown_field_rejected(tmp_path):
    body = _valid_claim().replace("statement: s", "statement: s\n  extra: 1", 1)
    with pytest.raises(ValueError, match="unknown keys"):
        cl.load_claims(path=_write(tmp_path / "claims.yaml", _claim_yaml(body)))


def test_c_duplicate_id_rejected(tmp_path):
    body = _claim_yaml(_valid_claim(), _valid_claim())
    with pytest.raises(ValueError, match="duplicate claim id"):
        cl.load_claims(path=_write(tmp_path / "claims.yaml", body))


# --------------------------------------------------------------------------- #
# evidence_register.yaml loader
# --------------------------------------------------------------------------- #


def _valid_evidence() -> str:
    return textwrap.dedent(
        """\
        - id: e1
          topic: safety
          sector_ids: [insect_feed]
          capability_ids: []
          statement: s
          source_key: FEED-MARKET
          source_url: https://example.com/x
          source_type: trade_report
          confidence: medium
          tag: ESTIMATE
          checked_date: "2026-01-01"
          paper_use: p
        """
    )


def _evidence_yaml(*records: str) -> str:
    return "meta:\n  note: n\nevidence:\n" + "".join(records)


def test_e_source_key_missing_from_refs_raises(tmp_path):
    body = _valid_evidence().replace("FEED-MARKET", "NOPE", 1)
    with pytest.raises(ValueError, match="missing from references"):
        ev.load_evidence_register(
            path=_write(tmp_path / "evidence.yaml", _evidence_yaml(body)),
            references_path=_write(tmp_path / "99_references.md", "- **[FEED-MARKET]** X\n"),
        )


def test_e_bad_url_rejected(tmp_path):
    body = _valid_evidence().replace("https://example.com/x", "not-a-url", 1)
    with pytest.raises(ValueError, match="http"):
        ev.load_evidence_register(
            path=_write(tmp_path / "evidence.yaml", _evidence_yaml(body)),
            references_path=_write(tmp_path / "99_references.md", "- **[FEED-MARKET]** X\n"),
        )


def test_e_unknown_sector_rejected(tmp_path):
    body = _valid_evidence().replace("sector_ids: [insect_feed]", "sector_ids: [ghost]", 1)
    with pytest.raises(ValueError, match="unknown sectors"):
        ev.load_evidence_register(
            path=_write(tmp_path / "evidence.yaml", _evidence_yaml(body)),
            references_path=_write(tmp_path / "99_references.md", "- **[FEED-MARKET]** X\n"),
            valid_sector_ids={"insect_feed"},
        )


def test_e_future_checked_date_rejected(tmp_path):
    body = _valid_evidence().replace('"2026-01-01"', '"2999-01-01"', 1)
    with pytest.raises(ValueError, match="not be in the future"):
        ev.load_evidence_register(
            path=_write(tmp_path / "evidence.yaml", _evidence_yaml(body)),
            references_path=_write(tmp_path / "99_references.md", "- **[FEED-MARKET]** X\n"),
        )


def test_e_invalid_source_type_rejected(tmp_path):
    body = _valid_evidence().replace("source_type: trade_report", "source_type: gossip", 1)
    with pytest.raises(ValueError, match="source_type"):
        ev.load_evidence_register(
            path=_write(tmp_path / "evidence.yaml", _evidence_yaml(body)),
            references_path=_write(tmp_path / "99_references.md", "- **[FEED-MARKET]** X\n"),
        )


def test_e_key_cited_only_in_prose_is_not_loadable(tmp_path):
    # The key appears in prose/headers but has no `- **[KEY]**` definition bullet,
    # so it must not validate as a loadable reference.
    refs = _write(
        tmp_path / "99_references.md",
        "# Notes\n\nSome [FEED-MARKET] mention and a `## [OTHER]` header.\n",
    )
    with pytest.raises(ValueError, match="missing from references"):
        ev.load_evidence_register(
            path=_write(tmp_path / "evidence.yaml", _evidence_yaml(_valid_evidence())),
            references_path=refs,
        )


def test_e_url_with_credentials_rejected(tmp_path):
    body = _valid_evidence().replace("https://example.com/x", "https://user:pass@example.com/x", 1)
    with pytest.raises(ValueError, match="http"):
        ev.load_evidence_register(
            path=_write(tmp_path / "evidence.yaml", _evidence_yaml(body)),
            references_path=_write(tmp_path / "99_references.md", "- **[FEED-MARKET]** X\n"),
        )


# --------------------------------------------------------------------------- #
# tech_tree.yaml loader
# --------------------------------------------------------------------------- #


def _valid_node() -> str:
    return textwrap.dedent(
        """\
        - id: n1
          name: N1
          layer: base
          trl: {value: 6, source: s, confidence: high, tag: ESTIMATE}
          depends_on: []
          enables: [insect_feed]
        """
    )


def _tree_yaml(*nodes: str) -> str:
    return "meta:\n  note: n\nnodes:\n" + "".join(nodes)


def test_t_node_duplicate_id_raises(tmp_path):
    body = _tree_yaml(_valid_node(), _valid_node())
    with pytest.raises(ValueError, match="duplicate Tech Tree node id"):
        tt.build_tech_tree(path=_write(tmp_path / "tree.yaml", body))


def test_t_trl_out_of_range_raises(tmp_path):
    body = _valid_node().replace("trl: {value: 6", "trl: {value: 12", 1)
    with pytest.raises(ValueError, match="trl must be an integer in"):
        tt.build_tech_tree(path=_write(tmp_path / "tree.yaml", _tree_yaml(body)))


def test_t_enables_duplicate_raises(tmp_path):
    body = _valid_node().replace("enables: [insect_feed]", "enables: [insect_feed, insect_feed]", 1)
    with pytest.raises(ValueError, match="must not contain duplicates"):
        tt.build_tech_tree(
            path=_write(tmp_path / "tree.yaml", _tree_yaml(body)), valid_sector_ids={"insect_feed"}
        )


def test_t_self_dependency_raises(tmp_path):
    body = _valid_node().replace("depends_on: []", "depends_on: [n1]", 1)
    with pytest.raises(ValueError, match="cannot depend on itself"):
        tt.build_tech_tree(path=_write(tmp_path / "tree.yaml", _tree_yaml(body)))


def test_t_cycle_raises(tmp_path):
    node2 = textwrap.dedent(
        """\
        - id: n2
          name: N2
          layer: l
          trl: {value: 3, source: s, confidence: high, tag: ESTIMATE}
          depends_on: [n1]
          enables: []
        """
    )
    body = _tree_yaml(_valid_node().replace("depends_on: []", "depends_on: [n2]", 1), node2)
    with pytest.raises(ValueError, match="cycle"):
        tt.build_tech_tree(path=_write(tmp_path / "tree.yaml", body))
