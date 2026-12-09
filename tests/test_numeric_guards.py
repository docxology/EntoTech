"""Fail-closed regression tests for the numeric engines.

Each engine must reject domain-invalid or non-finite inputs with a ``ValueError``
that names the offending argument (and mapping key, where applicable), while
preserving the existing results for every valid input.
"""

from __future__ import annotations

import math

import numpy as np
import pytest

from entotech import analysis as an
from entotech import business_plan as bp
from entotech import projections as pj
from entotech.simulation import sample_triangular, triangular_ppf


def _plan(
    cashflows: list[float],
    *,
    terminal_method: str = "gordon",
    terminal_growth: float = 0.03,
) -> bp.BusinessPlan:
    return bp.BusinessPlan(
        id="guard",
        name="guard",
        sector="s",
        unit="u",
        economics=bp.unit_economics(10.0, 5.0, 100.0, 50.0),
        discount_rate=0.1,
        cashflows_musd=cashflows,
        terminal_growth=terminal_growth,
        terminal_method=terminal_method,
    )


# --- business_plan: shared rate/cash-flow guard ---------------------------------


@pytest.mark.parametrize("rate", [-1.0, -1.5, math.nan, math.inf, -math.inf])
def test_npv_rejects_invalid_rate(rate):
    with pytest.raises(ValueError, match=r"npv: rate must be finite and > -1\.0"):
        bp.npv(rate, [-100.0, 60.0, 60.0])


@pytest.mark.parametrize("bad", [math.nan, math.inf, -math.inf])
def test_npv_rejects_non_finite_cash_flow(bad):
    with pytest.raises(ValueError, match=r"npv: cash flow at index 1 must be finite"):
        bp.npv(0.1, [-100.0, bad])


def test_discounted_payback_period_rejects_minus_one_rate():
    with pytest.raises(ValueError, match=r"discounted_payback_period: rate must be finite"):
        bp.discounted_payback_period(-1.0, [-100.0, 60.0])


def test_npv_profile_rejects_invalid_rate():
    with pytest.raises(ValueError, match=r"npv_profile: rate must be finite"):
        bp.npv_profile([-100.0, 60.0], [0.1, math.nan])


def test_npv_profile_rejects_non_finite_cash_flow():
    with pytest.raises(ValueError, match=r"npv_profile: cash flow at index 1"):
        bp.npv_profile([-100.0, math.inf], [0.1])


@pytest.mark.parametrize(
    ("finance_rate", "reinvest_rate", "needle"),
    [
        (math.nan, 0.1, "mirr: finance_rate must be finite"),
        (0.1, math.inf, "mirr: reinvest_rate must be finite"),
        (-1.0, 0.1, "mirr: finance_rate must be finite"),
    ],
)
def test_mirr_rejects_invalid_rates(finance_rate, reinvest_rate, needle):
    with pytest.raises(ValueError, match=needle):
        bp.mirr([-100.0, 60.0], finance_rate, reinvest_rate)


def test_terminal_value_rejects_invalid_rate_and_inputs():
    with pytest.raises(ValueError, match=r"terminal_value: rate must be finite"):
        bp.terminal_value(10.0, -1.0, 0.0)
    with pytest.raises(ValueError, match=r"terminal_value: last_cf must be finite"):
        bp.terminal_value(math.nan, 0.1, 0.0)
    with pytest.raises(ValueError, match=r"terminal_value: g must be finite"):
        bp.terminal_value(10.0, 0.1, math.inf)
    with pytest.raises(ValueError, match="rate > g"):
        bp.terminal_value(10.0, 0.03, 0.03)


def test_profitability_index_rejects_invalid_rate():
    with pytest.raises(ValueError, match=r"profitability_index: rate must be finite"):
        bp.profitability_index(math.nan, [-100.0, 60.0])


def test_business_plan_valid_inputs_unchanged():
    cashflows = [-100.0, 60.0, 60.0]
    assert bp.npv(0.1, cashflows) == pytest.approx(-100.0 + 60.0 / 1.1 + 60.0 / 1.21)
    assert bp.npv(0.0, cashflows) == pytest.approx(20.0)
    assert bp.discounted_payback_period(0.0, cashflows) == pytest.approx(
        bp.payback_period(cashflows)
    )
    profile = bp.npv_profile(cashflows, [0.0, 0.1])
    assert profile[0] == (0.0, pytest.approx(20.0))
    assert profile[1] == (0.1, pytest.approx(bp.npv(0.1, cashflows)))
    expected_mirr = (126.0 / 100.0) ** 0.5 - 1.0
    assert bp.mirr(cashflows, 0.1, 0.1) == pytest.approx(expected_mirr)
    assert bp.terminal_value(48.0, 0.12, 0.03) == pytest.approx(48.0 * 1.03 / 0.09)
    assert bp.profitability_index(0.0, cashflows) == pytest.approx(1.2)


# --- business_plan: Gordon terminal value on a non-positive final flow ----------


@pytest.mark.parametrize("final", [-2.0, 0.0])
def test_cashflows_with_terminal_rejects_non_positive_final_flow(final):
    plan = _plan([-10.0, -5.0, final])
    with pytest.raises(ValueError, match="Gordon growth requires a positive continuing cash flow"):
        plan.cashflows_with_terminal()


def test_cashflows_with_terminal_positive_final_flow_matches_gordon():
    plan = _plan([-100.0, 40.0, 60.0])
    augmented = plan.cashflows_with_terminal()
    assert augmented[:-1] == [-100.0, 40.0]
    expected_last = 60.0 + bp.terminal_value(60.0, 0.1, 0.03)
    assert augmented[-1] == pytest.approx(expected_last)


def test_cashflows_with_terminal_none_leaves_negative_final_flow_unchanged():
    plan = _plan([-10.0, -5.0, -2.0], terminal_method="none")
    assert plan.cashflows_with_terminal() == [-10.0, -5.0, -2.0]


# --- projections: CAGR and logistic domains ------------------------------------


@pytest.mark.parametrize(
    ("base", "rate", "years", "argument"),
    [
        (math.nan, 0.1, 2, "base"),
        (math.inf, 0.1, 2, "base"),
        (100.0, math.nan, 2, "rate"),
        (100.0, math.inf, 2, "rate"),
        (100.0, 0.1, math.nan, "years"),
        (100.0, 0.1, math.inf, "years"),
    ],
)
def test_cagr_project_rejects_non_finite_inputs(base, rate, years, argument):
    with pytest.raises(ValueError, match=rf"cagr_project: {argument} must be finite"):
        pj.cagr_project(base, rate, years)


def test_cagr_project_rejects_rate_below_minus_one():
    with pytest.raises(ValueError, match=r"cagr_project: rate must be finite and >= -1\.0"):
        pj.cagr_project(100.0, -1.5, 2)


def test_cagr_project_valid_inputs_unchanged():
    assert pj.cagr_project(100.0, 0.1, 3) == pytest.approx(133.1)
    assert pj.cagr_project(100.0, -1.0, 0) == 100.0
    assert pj.cagr_project(100.0, -1.0, 2) == 0.0


@pytest.mark.parametrize(
    ("overrides", "argument"),
    [
        ({"t": math.nan}, "t"),
        ({"ceiling": math.inf}, "ceiling"),
        ({"t50": math.nan}, "t50"),
        ({"steepness": math.inf}, "steepness"),
        ({"floor": math.nan}, "floor"),
    ],
)
def test_logistic_adoption_rejects_non_finite_inputs(overrides, argument):
    params = {"t": 2030.0, "ceiling": 1000.0, "t50": 2030.0, "steepness": 0.5, "floor": 0.0}
    params.update(overrides)
    with pytest.raises(ValueError, match=rf"logistic_adoption: {argument} must be finite"):
        pj.logistic_adoption(**params)


def test_logistic_adoption_valid_inputs_unchanged():
    assert pj.logistic_adoption(2030.0, 1000.0, 2030.0, 0.5) == pytest.approx(500.0)
    assert pj.logistic_adoption(2035.0, 1000.0, 2030.0, 0.5) > 500.0
    assert pj.logistic_adoption(2035.0, 1000.0, 2030.0, 0.5, floor=200.0) > 200.0


# --- simulation: triangular bounds --------------------------------------------


@pytest.mark.parametrize(
    ("low", "mid", "high", "argument"),
    [
        (math.nan, 2.0, 3.0, "low"),
        (1.0, math.nan, 3.0, "mid"),
        (1.0, 2.0, math.inf, "high"),
        (1.0, -math.inf, 2.0, "mid"),
    ],
)
def test_triangular_ppf_rejects_non_finite_bounds(low, mid, high, argument):
    with pytest.raises(ValueError, match=rf"triangular_ppf: {argument} must be finite"):
        triangular_ppf(np.array([0.5]), low, mid, high)


@pytest.mark.parametrize(
    ("low", "mid", "high", "argument"),
    [
        (math.inf, 2.0, 3.0, "low"),
        (1.0, math.inf, 3.0, "mid"),
        (1.0, 2.0, math.nan, "high"),
    ],
)
def test_sample_triangular_rejects_non_finite_bounds(low, mid, high, argument):
    with pytest.raises(ValueError, match=rf"sample_triangular: {argument} must be finite"):
        sample_triangular(np.random.default_rng(1), low, mid, high, 10)


def test_triangular_inverted_band_guard_preserved():
    with pytest.raises(ValueError, match="low<=mid<=high"):
        triangular_ppf(np.array([0.5]), 3.0, 2.0, 1.0)
    with pytest.raises(ValueError, match="low<=mid<=high"):
        sample_triangular(np.random.default_rng(1), 3.0, 2.0, 1.0, 10)


def test_triangular_valid_inputs_unchanged():
    u = np.array([0.0, 1.0])
    out = triangular_ppf(u, 2.0, 5.0, 10.0)
    assert out[0] == pytest.approx(2.0)
    assert out[1] == pytest.approx(10.0)
    point = sample_triangular(np.random.default_rng(3), 5.0, 5.0, 5.0, 4)
    np.testing.assert_array_equal(point, np.full(4, 5.0))


# --- analysis: water-filling and portfolio risk -------------------------------


@pytest.mark.parametrize(
    ("weights", "key"),
    [
        ({"a": -0.1, "b": 1.1}, "a"),
        ({"a": 1.0, "b": -0.2}, "b"),
        ({"a": math.nan, "b": 1.0}, "a"),
        ({"a": 1.0, "b": math.inf}, "b"),
    ],
)
def test_water_fill_cap_rejects_invalid_weights(weights, key):
    with pytest.raises(ValueError, match="weights") as excinfo:
        an._water_fill_cap(weights, 0.6)
    message = str(excinfo.value)
    assert f"weights[{key!r}]" in message
    assert "must be finite and non-negative" in message


@pytest.mark.parametrize("cap", [0.0, -0.1, 1.01, math.nan, math.inf, -math.inf])
def test_water_fill_cap_rejects_invalid_cap(cap):
    with pytest.raises(ValueError, match="max_weight must be finite and in"):
        an._water_fill_cap({"a": 1.0, "b": 0.0}, cap)


def test_water_fill_cap_valid_inputs_unchanged():
    out = an._water_fill_cap({"a": 1.0, "b": 0.0}, 0.5)
    assert sum(out.values()) == pytest.approx(1.0)
    assert out["a"] == pytest.approx(0.5)
    assert out["b"] == pytest.approx(0.5)
    out2 = an._water_fill_cap({"a": 0.5, "b": 0.5, "c": 0.0}, 0.35)
    assert out2["a"] == pytest.approx(0.35)
    assert out2["b"] == pytest.approx(0.35)
    assert out2["c"] == pytest.approx(0.30)


@pytest.mark.parametrize(
    ("weights", "risks", "field", "key"),
    [
        ({"a": -0.1, "b": 1.1}, {"a": 0.2, "b": 0.3}, "weights", "a"),
        ({"a": math.nan, "b": 1.0}, {"a": 0.2, "b": 0.3}, "weights", "a"),
        ({"a": 0.6, "b": 0.4}, {"a": -0.2, "b": 0.3}, "risks", "a"),
        ({"a": 0.6, "b": 0.4}, {"a": math.inf, "b": 0.3}, "risks", "a"),
    ],
)
def test_portfolio_risk_rejects_invalid_inputs(weights, risks, field, key):
    with pytest.raises(ValueError, match=field) as excinfo:
        an.portfolio_risk(weights, risks, rho=0.5)
    message = str(excinfo.value)
    assert f"{field}[{key!r}]" in message
    assert "must be finite and non-negative" in message


def test_portfolio_risk_valid_inputs_unchanged():
    weights = {"a": 0.6, "b": 0.4}
    risks = {"a": 0.2, "b": 0.5}
    assert an.portfolio_risk(weights, risks, rho=1.0) == pytest.approx(0.6 * 0.2 + 0.4 * 0.5)
    assert an.portfolio_risk(weights, risks, rho=0.0) == pytest.approx(
        math.sqrt((0.6 * 0.2) ** 2 + (0.4 * 0.5) ** 2)
    )
