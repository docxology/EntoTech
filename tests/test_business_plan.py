"""Tests for the business-plan engine (hand-computed values)."""

import math

import pytest

from entotech import business_plan as bp


def test_load_rejects_gordon_terminal_growth_at_or_above_discount_rate(tmp_path):
    p = tmp_path / "plans.yaml"
    p.write_text(
        """meta:
  currency: USD
  note: n
plans:
  - id: p
    name: P
    sector: s
    unit: u
    price_per_unit: {value: 10, source: x, confidence: medium, tag: MODEL}
    variable_cost_per_unit: {value: 4, source: x, confidence: medium, tag: MODEL}
    fixed_cost_annual: {value: 100, source: x, confidence: medium, tag: MODEL}
    annual_units: {value: 100, source: x, confidence: medium, tag: MODEL}
    discount_rate: {value: 0.10, source: x, confidence: medium, tag: MODEL}
    cashflows_musd: {value: [-100, 30, 40, 50], source: x, confidence: medium, tag: MODEL}
    terminal_method: gordon
    terminal_growth: {value: 0.15, source: x, confidence: medium, tag: MODEL}
""",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="discount_rate > terminal_growth"):
        bp.load_business_plans(path=p)


def test_unit_economics_hand_calc():
    e = bp.unit_economics(
        price_per_unit=10.0,
        variable_cost_per_unit=6.0,
        fixed_cost_annual=100.0,
        annual_units=50.0,
    )
    assert e.contribution_per_unit == pytest.approx(4.0)
    assert e.gross_margin == pytest.approx(0.4)
    assert e.break_even_units == pytest.approx(25.0)  # 100 / 4
    assert e.annual_contribution == pytest.approx(200.0)  # 4 * 50
    assert e.annual_operating_profit == pytest.approx(100.0)  # 200 - 100


def test_break_even_infinite_when_no_contribution():
    e = bp.unit_economics(5.0, 5.0, 100.0, 10.0)
    assert math.isinf(e.break_even_units)


def test_zero_price_gross_margin_zero():
    e = bp.unit_economics(0.0, 0.0, 10.0, 1.0)
    assert e.gross_margin == 0.0


def test_npv_known_series():
    # CF: -100 at t0, +60 at t1, +60 at t2, rate 10%
    val = bp.npv(0.1, [-100, 60, 60])
    expected = -100 + 60 / 1.1 + 60 / 1.1**2
    assert val == pytest.approx(expected)


def test_npv_zero_rate_is_sum():
    assert bp.npv(0.0, [-100, 50, 60]) == pytest.approx(10.0)


def test_irr_known_series():
    # -100, 110 -> IRR exactly 10%
    assert bp.irr([-100, 110]) == pytest.approx(0.10, abs=1e-4)


def test_irr_two_period():
    # -100, 0, 121 -> IRR 10% (since 121/1.1^2 = 100)
    assert bp.irr([-100, 0, 121]) == pytest.approx(0.10, abs=1e-4)


def test_irr_no_sign_change_is_nan():
    assert math.isnan(bp.irr([10, 20, 30]))
    assert math.isnan(bp.irr([-10, -20, -30]))


def test_irr_large_magnitude_series_converges_via_rate_tolerance():
    # Realistic large ($M) cash-flow magnitudes: the NPV near the root stays far
    # above any fixed absolute epsilon (|NPV| never dips below 1e-9), so termination
    # must be driven by the RATE bracket width, not an NPV-magnitude check. The root
    # is still recovered to full precision.
    #   -1e9 at t0, +1.2e9 at t1  ->  IRR = 0.20 exactly.
    got = bp.irr([-1_000_000_000.0, 1_200_000_000.0])
    assert got == pytest.approx(0.20, abs=1e-9)
    # The NPV at the returned rate is tiny relative to the flows but NOT below 1e-9 in
    # absolute terms at the penultimate bracket — confirming the old absolute-epsilon
    # check would not have been the exit condition here.
    assert abs(bp.npv(got, [-1_000_000_000.0, 1_200_000_000.0])) < 1e-3


def test_irr_precision_matches_rate_tolerance_bracket():
    # Bisection on a 1e-12 rate bracket yields a rate good to ~1e-12, tighter than the
    # loose 1e-4 tolerances the other IRR tests assert against.
    assert bp.irr([-100.0, 110.0]) == pytest.approx(0.10, abs=1e-10)


def test_load_real_business_plans():
    plans = bp.load_business_plans()
    assert "bsf_feed_plant" in plans
    p = plans["bsf_feed_plant"]
    # GM = (3500 - 2200) / 3500 = 0.37142857...; pin the literal so a silent change to
    # either price or variable cost in the YAML is caught. Re-deriving from the same
    # literals would be a tautology that any matching mutation passes.
    assert p.economics.gross_margin == pytest.approx(0.3714, abs=1e-4)
    # Headline NPV is the conservative truncated series; the with-terminal companion
    # adds the Gordon continuing value (the ceiling of the disclosed bracket).
    assert p.npv() == pytest.approx(bp.npv(0.12, p.cashflows_musd))
    assert p.npv_with_terminal() == pytest.approx(bp.npv(0.12, p.cashflows_with_terminal()))
    # IRR is finite for a venture with sign change
    assert not math.isnan(p.irr())


def test_cumulative_cashflow():
    assert bp.cumulative_cashflow([-100, 60, 60]) == pytest.approx([-100, -40, 20])
    assert bp.cumulative_cashflow([]) == []


def test_payback_period_interpolated():
    # cum: -100, -40, 20 -> crosses zero in period 2; payback = 1 + 40/60
    assert bp.payback_period([-100, 60, 60]) == pytest.approx(1 + 40 / 60)
    # -100, +110 -> 0 + 100/110
    assert bp.payback_period([-100, 110]) == pytest.approx(100 / 110)


def test_payback_period_edge_cases():
    assert bp.payback_period([-100, 10, 10]) == float("inf")  # never recovers
    assert bp.payback_period([50, 10]) == 0.0  # already non-negative at t0
    assert bp.payback_period([]) == 0.0


def test_discounted_payback_at_zero_rate_equals_undiscounted():
    cf = [-100, 60, 60]
    assert bp.discounted_payback_period(0.0, cf) == pytest.approx(bp.payback_period(cf))


def test_discounted_payback_is_longer_than_undiscounted():
    cf = [-100, 60, 60]
    assert bp.discounted_payback_period(0.1, cf) > bp.payback_period(cf)


def test_profitability_index():
    # PI = 1 + NPV/|CF0|; [-100,110] at rate 0 -> 1 + 10/100 = 1.1
    assert bp.profitability_index(0.0, [-100, 110]) == pytest.approx(1.1)
    # positive initial flow -> no outlay to index -> nan
    assert math.isnan(bp.profitability_index(0.1, [100, 10]))


def test_profitability_index_npv_sign_agreement():
    cf = [-60, 20, 30, 40]
    rate = 0.12
    pi = bp.profitability_index(rate, cf)
    npv_val = bp.npv(rate, cf)
    assert (pi > 1) == (npv_val > 0)


def test_real_plan_payback_and_pi_finite():
    p = bp.load_business_plans()["bsf_feed_plant"]
    assert p.payback_period() > 0
    assert p.discounted_payback_period() >= p.payback_period()
    assert not math.isnan(p.profitability_index())


def test_all_real_plans_have_sector_and_cashflows():
    for p in bp.load_business_plans().values():
        assert p.sector
        assert len(p.cashflows_musd) >= 3
        assert p.cashflows_musd[0] < 0  # initial outlay


# --- Item 2: terminal value (Gordon growth) -------------------------------------


def test_terminal_value_gordon_hand_calc():
    # TV = last_cf*(1+g)/(r-g): 48*(1.03)/(0.12-0.03) = 49.44/0.09 = 549.333...
    tv = bp.terminal_value(48.0, 0.12, 0.03)
    assert tv == pytest.approx(48.0 * 1.03 / (0.12 - 0.03))
    assert tv == pytest.approx(549.3333333, abs=1e-4)


def test_terminal_value_requires_rate_above_growth():
    with pytest.raises(ValueError, match="rate"):
        bp.terminal_value(10.0, 0.03, 0.03)  # r == g
    with pytest.raises(ValueError, match="rate"):
        bp.terminal_value(10.0, 0.02, 0.05)  # r < g


def test_with_terminal_exceeds_headline_floor():
    plans = bp.load_business_plans()
    p = plans["bsf_feed_plant"]  # growing year-5 flow -> positive TV ceiling
    # The continuing-value ceiling sits above the conservative truncated floor.
    assert p.npv_with_terminal() > p.npv()
    # Headline npv() is exactly the truncated discounting.
    assert p.npv() == pytest.approx(bp.npv(p.discount_rate, p.cashflows_musd))


def test_terminal_value_lifts_growing_plans_positive():
    plans = bp.load_business_plans()
    # The two growing ventures are NPV<0 truncated (floor) but NPV>0 once continuing
    # value is included (ceiling) — the bracket spans the accept/reject boundary.
    assert (
        plans["edible_protein_brand"].npv() < 0 < plans["edible_protein_brand"].npv_with_terminal()
    )
    assert plans["robotic_hive_saas"].npv() < 0 < plans["robotic_hive_saas"].npv_with_terminal()


def test_cashflows_with_terminal_adds_tv_to_last():
    plans = bp.load_business_plans()
    p = plans["bsf_feed_plant"]
    aug = p.cashflows_with_terminal()
    base = p.cashflows_musd
    # All but the last element are unchanged; the last gets += TV.
    assert aug[:-1] == base[:-1]
    tv = bp.terminal_value(base[-1], p.discount_rate, p.terminal_growth)
    assert aug[-1] == pytest.approx(base[-1] + tv)


def test_terminal_method_none_leaves_series_untruncated():
    # A plan with terminal_method='none' has cashflows_with_terminal == cashflows.
    econ = bp.unit_economics(10.0, 5.0, 100.0, 50.0)
    plan = bp.BusinessPlan(
        id="x",
        name="x",
        sector="s",
        unit="u",
        economics=econ,
        discount_rate=0.1,
        cashflows_musd=[-100.0, 40.0, 60.0, 80.0],
        terminal_growth=0.03,
        terminal_method="none",
    )
    assert plan.cashflows_with_terminal() == plan.cashflows_musd
    assert plan.npv() == pytest.approx(plan.npv_with_terminal())


# --- Item 5: MIRR and NPV profile -----------------------------------------------


def test_mirr_textbook_hand_calc():
    # CF: -1000, 500, 400, 300, 100; finance=10%, reinvest=12% (classic textbook case).
    cf = [-1000.0, 500.0, 400.0, 300.0, 100.0]
    finance, reinvest = 0.10, 0.12
    # FV of positives at reinvest, compounded to t=n-1=4:
    fv = 500 * 1.12**3 + 400 * 1.12**2 + 300 * 1.12**1 + 100 * 1.12**0
    pv_neg = 1000.0  # only the t0 outlay
    expected = (fv / pv_neg) ** (1 / 4) - 1
    assert bp.mirr(cf, finance, reinvest) == pytest.approx(expected, abs=1e-9)


def test_mirr_discounts_late_negatives_at_finance_rate():
    # A later negative is discounted to t0 at the finance rate.
    cf = [-100.0, 60.0, -20.0, 90.0]
    finance, reinvest = 0.10, 0.10
    pv_neg = 100.0 + 20.0 / 1.10**2
    fv_pos = 60.0 * 1.10**2 + 90.0 * 1.10**0
    expected = (fv_pos / pv_neg) ** (1 / 3) - 1
    assert bp.mirr(cf, finance, reinvest) == pytest.approx(expected, abs=1e-9)


def test_npv_profile_monotone_decreasing():
    cf = [-100.0, 50.0, 60.0, 70.0]  # conventional series
    rates = [0.0, 0.05, 0.1, 0.2, 0.3]
    profile = bp.npv_profile(cf, rates)
    assert [r for r, _ in profile] == rates
    npvs = [v for _, v in profile]
    assert npvs == sorted(npvs, reverse=True)  # NPV falls as the discount rate rises
    # Each entry matches a direct npv() call.
    for r, v in profile:
        assert v == pytest.approx(bp.npv(r, cf))


def test_business_plan_mirr_and_profile():
    p = bp.load_business_plans()["bsf_feed_plant"]
    # Default: reinvest at the plan discount rate, finance at same; uses the
    # truncated series (same as the headline npv/irr).
    m = p.mirr()
    assert not math.isnan(m)
    prof = p.npv_profile([0.05, 0.1, 0.15, 0.2])
    npvs = [v for _, v in prof]
    assert npvs == sorted(npvs, reverse=True)


# --- A1: with-terminal IRR / PI companions (public but previously untested) ------


def test_irr_with_terminal_equals_irr_of_terminal_series():
    # irr_with_terminal() must equal irr(cashflows_with_terminal()) for every plan —
    # this binds the convenience method to the underlying free function on the
    # terminal-augmented series, not just to a hand-picked plan.
    for p in bp.load_business_plans().values():
        expected = bp.irr(p.cashflows_with_terminal())
        actual = p.irr_with_terminal()
        if math.isnan(expected):
            assert math.isnan(actual)
        else:
            assert actual == pytest.approx(expected, abs=1e-9)


def test_profitability_index_with_terminal_equals_pi_of_terminal_series():
    for p in bp.load_business_plans().values():
        expected = bp.profitability_index(p.discount_rate, p.cashflows_with_terminal())
        actual = p.profitability_index_with_terminal()
        if math.isnan(expected):
            assert math.isnan(actual)
        else:
            assert actual == pytest.approx(expected, abs=1e-9)


def test_terminal_ceiling_exceeds_floor_for_growing_plan():
    # For the growing BSF plant the continuing-value CEILING strictly dominates the
    # truncated FLOOR on both IRR and PI: adding a positive Gordon terminal value to
    # the final inflow lifts every return metric.
    p = bp.load_business_plans()["bsf_feed_plant"]
    assert p.irr_with_terminal() > p.irr()
    assert p.profitability_index_with_terminal() > p.profitability_index()


# --- Uncovered branches: mirr / irr nan paths and loader validation --------------


def test_mirr_single_period_is_nan():
    # n < 2 -> MIRR undefined (covers the early-return guard).
    assert math.isnan(bp.mirr([5.0], 0.1, 0.1))


def test_mirr_all_same_sign_is_nan():
    # No negative flow -> pv_neg == 0 -> nan; no positive flow -> fv_pos == 0 -> nan.
    assert math.isnan(bp.mirr([1.0, 2.0, 3.0], 0.1, 0.1))
    assert math.isnan(bp.mirr([-1.0, -2.0, -3.0], 0.1, 0.1))


def test_irr_sign_change_but_no_bracket_straddle_is_nan():
    # Non-conventional series WITH a sign change whose NPV at both bracket endpoints
    # (-0.9999 and 10.0) has the SAME sign -> the bisection bracket never straddles a
    # root -> nan. (At rate=-0.9999 the 1/(1+r)^t terms dominate and drive NPV deeply
    # negative; at rate=10 NPV is also negative -> f_lo * f_hi > 0.)
    cf = [-100.0, 250.0, -160.0]
    assert not (all(c >= 0 for c in cf) or all(c <= 0 for c in cf))  # has a sign change
    assert bp.npv(-0.9999, cf) * bp.npv(10.0, cf) > 0  # endpoints same sign, no straddle
    assert math.isnan(bp.irr(cf))


def _write_plan_yaml(tmp_path, body):
    p = tmp_path / "plans.yaml"
    p.write_text(body, encoding="utf-8")
    return p


def test_load_business_plans_rejects_bad_terminal_method(tmp_path):
    import textwrap

    p = _write_plan_yaml(
        tmp_path,
        textwrap.dedent(
            """
            plans:
              - id: x
                name: X
                sector: s
                unit: u
                price_per_unit: {value: 10, source: a, confidence: low, tag: MODEL}
                variable_cost_per_unit: {value: 5, source: a, confidence: low, tag: MODEL}
                fixed_cost_annual: {value: 100, source: a, confidence: low, tag: MODEL}
                annual_units: {value: 50, source: a, confidence: low, tag: MODEL}
                discount_rate: {value: 0.1, source: a, confidence: low, tag: MODEL}
                cashflows_musd: {value: [-100, 40, 60], source: a, confidence: low, tag: MODEL}
                terminal_method: bogus
            """
        ),
    )
    with pytest.raises(ValueError, match="terminal_method must be gordon"):
        bp.load_business_plans(p)


def test_load_business_plans_rejects_empty(tmp_path):
    p = _write_plan_yaml(tmp_path, "plans: []\n")
    with pytest.raises(ValueError, match="no business plans defined"):
        bp.load_business_plans(p)


def test_business_plan_loader_rejects_unknown_meta_key(tmp_path):
    p = _write_plan_yaml(tmp_path, "meta:\n  typo: x\nplans: []\n")
    with pytest.raises(ValueError, match="meta unknown keys"):
        bp.load_business_plans(p)


def test_business_plan_rejects_nonfinite_discount_rate():
    with pytest.raises(ValueError, match="discount_rate"):
        bp.BusinessPlan(
            id="x",
            name="x",
            sector="s",
            unit="u",
            economics=bp.unit_economics(1.0, 0.5, 1.0, 1.0),
            discount_rate=float("nan"),
            cashflows_musd=[-1.0, 2.0],
        )
