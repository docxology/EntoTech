"""Tests for the projection engine (no mocks; hand-computed values)."""

import pytest

from entotech import projections as pj


def test_cagr_project_matches_formula():
    # Independent hand-computed literal (not a re-implementation of the formula).
    assert pj.cagr_project(100.0, 0.1, 3) == pytest.approx(133.1, abs=1e-9)
    assert pj.cagr_project(100.0, 0.1, 3) == pytest.approx(100.0 * 1.1**3)
    assert pj.cagr_project(1500.0, 0.28, 11) == pytest.approx(1500.0 * 1.28**11)


def test_cagr_project_year_zero_is_base():
    assert pj.cagr_project(250.0, 0.5, 0) == 250.0


def test_cagr_negative_years_raises():
    with pytest.raises(ValueError, match="years"):
        pj.cagr_project(100, 0.1, -1)


def test_cagr_series_length_and_endpoints():
    s = pj.cagr_series(100.0, 0.1, 5)
    assert len(s) == 6
    assert s[0] == 100.0
    assert s[-1] == pytest.approx(100.0 * 1.1**5)


def test_logistic_midpoint_is_half():
    val = pj.logistic_adoption(t=2030, ceiling=1000, t50=2030, steepness=0.5)
    assert val == pytest.approx(500.0)


def test_logistic_monotone_increasing():
    ys = pj.logistic_series(list(range(2024, 2036)), ceiling=1000, t50=2030, steepness=0.5)
    assert all(b >= a for a, b in zip(ys, ys[1:], strict=False))


def test_logistic_bounded_by_ceiling():
    # Asymptotically bounded: never exceeds ceiling, never below floor.
    assert pj.logistic_adoption(9999, 1000, 2030, 0.5) <= 1000.0
    assert pj.logistic_adoption(-9999, 1000, 2030, 0.5) >= 0.0
    # Within the analysis horizon it is strictly interior.
    assert 0.0 < pj.logistic_adoption(2035, 1000, 2030, 0.5) < 1000.0


def test_logistic_floor_offset():
    v = pj.logistic_adoption(2030, ceiling=1000, t50=2030, steepness=0.5, floor=200)
    assert v == pytest.approx((200 + 1000) / 2)


def test_logistic_bad_ceiling_raises():
    with pytest.raises(ValueError, match="ceiling"):
        pj.logistic_adoption(2030, ceiling=100, t50=2030, steepness=0.5, floor=200)


def test_tam_sam_som_valid():
    f = pj.tam_sam_som(1000, 500, 100)
    assert f.sam_share_of_tam == pytest.approx(0.5)
    assert f.som_share_of_sam == pytest.approx(0.2)


@pytest.mark.parametrize("tam,sam,som", [(100, 200, 50), (100, 50, 80), (100, 50, -1)])
def test_tam_sam_som_invariant_raises(tam, sam, som):
    with pytest.raises(ValueError, match="TAM>=SAM>=SOM"):
        pj.tam_sam_som(tam, sam, som)


def test_scenario_band_ordered():
    band = pj.scenario_band(1000.0, 0.1, 5, bear_mult=0.5, base_mult=1.0, bull_mult=1.5)
    assert band.bear[-1] < band.base[-1] < band.bull[-1]
    assert band.bear[0] == band.base[0] == band.bull[0] == 1000.0
    assert band.base[-1] == pytest.approx(1000.0 * 1.1**5)


def test_scenario_band_bad_multipliers_raise():
    with pytest.raises(ValueError, match="bear_mult<=base_mult<=bull_mult"):
        pj.scenario_band(1000, 0.1, 5, bear_mult=2.0, base_mult=1.0, bull_mult=1.5)


def test_load_real_projection_params():
    params = pj.load_projection_params()
    assert "insect_feed" in params
    p = params["insect_feed"]
    assert p.funnel.tam >= p.funnel.sam >= p.funnel.som
    assert p.t50_year == 2031


def test_load_scenario_multipliers():
    m = pj.load_scenario_multipliers()
    assert m["bear"] < m["base"] < m["bull"]
    assert m["base"] == pytest.approx(1.0)


def test_cagr_project_negative_years_raises():
    with pytest.raises(ValueError, match="years must be >= 0"):
        pj.cagr_project(100.0, 0.1, -1)


def test_logistic_ceiling_must_exceed_floor():
    with pytest.raises(ValueError, match="ceiling must exceed floor"):
        pj.logistic_adoption(2030.0, 100.0, 2031.0, 0.4, floor=100.0)


def test_tam_sam_som_ordering_enforced():
    with pytest.raises(ValueError, match="TAM>=SAM>=SOM"):
        pj.tam_sam_som(tam=100.0, sam=200.0, som=50.0)  # SAM > TAM


def test_scenario_band_rejects_unordered_multipliers():
    with pytest.raises(ValueError, match="bear_mult<=base_mult<=bull_mult"):
        pj.scenario_band(1000.0, 0.1, 5, bear_mult=1.4, base_mult=1.0, bull_mult=0.5)


def test_scenario_band_post_init_rejects_unordered_ends():
    with pytest.raises(ValueError, match="bear<=base<=bull"):
        pj.ScenarioBand(years=[0, 1], bear=[100.0, 300.0], base=[100.0, 200.0], bull=[100.0, 150.0])


def test_load_scenario_probabilities_sum_to_one():
    probs = pj.load_scenario_probabilities()
    assert set(probs) == {"bear", "base", "bull"}
    assert sum(probs.values()) == pytest.approx(1.0)


def test_load_scenario_probabilities_bad_sum_raises(tmp_path):
    import textwrap

    p = tmp_path / "projections.yaml"
    p.write_text(
        textwrap.dedent(
            """
            defaults:
              scenarios:
                bear:
                  cagr_multiplier: {value: 0.5, source: x, confidence: low, tag: MODEL}
                  probability: {value: 0.5, source: x, confidence: low, tag: MODEL}
                base:
                  cagr_multiplier: {value: 1.0, source: x, confidence: low, tag: MODEL}
                  probability: {value: 0.5, source: x, confidence: low, tag: MODEL}
                bull:
                  cagr_multiplier: {value: 1.4, source: x, confidence: low, tag: MODEL}
                  probability: {value: 0.5, source: x, confidence: low, tag: MODEL}
            """
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="sum to 1"):
        pj.load_scenario_probabilities(path=p)


def test_scenario_loader_rejects_raw_numeric_assumptions(tmp_path):
    import textwrap

    p = tmp_path / "projections.yaml"
    p.write_text(
        textwrap.dedent(
            """
            defaults:
              scenarios:
                bear: {cagr_multiplier: 0.5, probability: 0.30}
                base: {cagr_multiplier: 1.0, probability: 0.50}
                bull: {cagr_multiplier: 1.4, probability: 0.20}
            """
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="metric"):
        pj.load_scenario_multipliers(path=p)


def test_projection_params_reject_unknown_nested_keys(tmp_path):
    import textwrap

    p = tmp_path / "projections.yaml"
    metric = "{value: 1, source: x, confidence: low, tag: MODEL}"
    p.write_text(
        textwrap.dedent(
            f"""
            sectors:
              ghost:
                tam: {metric}
                sam: {metric}
                som: {metric}
                adoption_ceiling: {metric}
                t50_year: {metric}
                steepness: {metric}
                typo: {metric}
            """
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="unknown keys"):
        pj.load_projection_params(path=p)
