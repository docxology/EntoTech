"""Business-plan / unit-economics engine.

Computes gross margin, contribution, break-even units, and NPV/IRR for archetypal
EntoTech ventures defined in ``data/business_plans.yaml``. All figures are
illustrative MODEL/ESTIMATE inputs, not investment advice.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

from .config import load_yaml, validate_meta
from .methodology import (
    IRR_LOWER_BOUND,
    IRR_MAX_ITERATIONS,
    IRR_RATE_TOLERANCE,
    IRR_UPPER_BOUND,
)
from .project_paths import BUSINESS_PLANS_YAML
from .provenance import parse_metric

BUSINESS_PLANS_TOP_KEYS = {"meta", "plans"}
PLAN_META_KEYS = {"currency", "note"}
PLAN_KEYS = {
    "id",
    "name",
    "sector",
    "unit",
    "price_per_unit",
    "variable_cost_per_unit",
    "fixed_cost_annual",
    "annual_units",
    "discount_rate",
    "cashflows_musd",
    "terminal_growth",
    "terminal_method",
}


@dataclass(frozen=True)
class UnitEconomics:
    """Per-unit and annual economics of a venture."""

    price_per_unit: float
    variable_cost_per_unit: float
    fixed_cost_annual: float
    annual_units: float

    def __post_init__(self) -> None:
        values = (
            self.price_per_unit,
            self.variable_cost_per_unit,
            self.fixed_cost_annual,
            self.annual_units,
        )
        if not all(math.isfinite(value) and value >= 0.0 for value in values):
            raise ValueError("unit economics values must be finite and non-negative")

    @property
    def contribution_per_unit(self) -> float:
        return self.price_per_unit - self.variable_cost_per_unit

    @property
    def gross_margin(self) -> float:
        if self.price_per_unit == 0:
            return 0.0
        return self.contribution_per_unit / self.price_per_unit

    @property
    def break_even_units(self) -> float:
        cpu = self.contribution_per_unit
        if cpu <= 0:
            return float("inf")
        return self.fixed_cost_annual / cpu

    @property
    def annual_contribution(self) -> float:
        return self.contribution_per_unit * self.annual_units

    @property
    def annual_operating_profit(self) -> float:
        return self.annual_contribution - self.fixed_cost_annual


def unit_economics(
    price_per_unit: float,
    variable_cost_per_unit: float,
    fixed_cost_annual: float,
    annual_units: float,
) -> UnitEconomics:
    """Construct a :class:`UnitEconomics`.

    Unit convention: ``price_per_unit``, ``variable_cost_per_unit`` and
    ``fixed_cost_annual`` must share the same currency unit (plain USD in the
    shipped data) so ``break_even_units`` and ``annual_operating_profit`` are
    internally consistent.
    """
    return UnitEconomics(
        price_per_unit=price_per_unit,
        variable_cost_per_unit=variable_cost_per_unit,
        fixed_cost_annual=fixed_cost_annual,
        annual_units=annual_units,
    )


def _validate_rate(rate: float, *, function: str, name: str = "rate") -> None:
    """Fail closed on a discount/finance/reinvest rate outside the finite (-1, ∞) domain."""
    if not math.isfinite(rate) or rate <= -1.0:
        raise ValueError(f"{function}: {name} must be finite and > -1.0, got {rate!r}")


def _validate_cashflows(cashflows: list[float], *, function: str) -> None:
    """Fail closed on any non-finite cash flow, naming the offending index and value."""
    for index, cashflow in enumerate(cashflows):
        if not math.isfinite(cashflow):
            raise ValueError(
                f"{function}: cash flow at index {index} must be finite, got {cashflow!r}"
            )


def npv(rate: float, cashflows: list[float]) -> float:
    """Net present value; ``cashflows[0]`` is at t=0 (undiscounted)."""
    _validate_rate(rate, function="npv")
    _validate_cashflows(cashflows, function="npv")
    return float(sum(cf / (1.0 + rate) ** t for t, cf in enumerate(cashflows)))


def terminal_value(last_cf: float, rate: float, g: float) -> float:
    """Gordon-growth terminal (continuing) value of a perpetuity growing at ``g``.

    ``TV = last_cf·(1+g)/(rate − g)``. A finite cash-flow series that stops mid-ramp
    silently truncates all value beyond the last year — a first-order DCF error. The
    terminal value is the present-at-last-period worth of the continuing perpetuity;
    it is added to the final modelled flow. Requires ``rate > g`` (otherwise the
    perpetuity diverges) — raises ``ValueError``.
    """
    _validate_rate(rate, function="terminal_value")
    if not math.isfinite(last_cf):
        raise ValueError(f"terminal_value: last_cf must be finite, got {last_cf!r}")
    if not math.isfinite(g):
        raise ValueError(f"terminal_value: g must be finite, got {g!r}")
    if rate <= g:
        raise ValueError(f"terminal value requires rate > g, got rate={rate}, g={g}")
    return last_cf * (1.0 + g) / (rate - g)


def mirr(cashflows: list[float], finance_rate: float, reinvest_rate: float) -> float:
    """Modified internal rate of return.

    Negatives are discounted to t=0 at ``finance_rate``; positives are compounded to
    the final period at ``reinvest_rate``; then
    ``MIRR = (FV_positives / −PV_negatives)**(1/(n−1)) − 1``. Unlike IRR, MIRR does
    NOT assume interim cash is reinvested at the (often implausibly high) IRR itself —
    the honest companion for double-digit venture IRRs. Returns ``nan`` when there are
    no positive or no negative flows (MIRR undefined).
    """
    _validate_cashflows(cashflows, function="mirr")
    _validate_rate(finance_rate, function="mirr", name="finance_rate")
    _validate_rate(reinvest_rate, function="mirr", name="reinvest_rate")
    n = len(cashflows)
    if n < 2:
        return float("nan")
    pv_neg = sum(cf / (1.0 + finance_rate) ** t for t, cf in enumerate(cashflows) if cf < 0)
    fv_pos = sum(
        cf * (1.0 + reinvest_rate) ** (n - 1 - t) for t, cf in enumerate(cashflows) if cf > 0
    )
    if pv_neg == 0 or fv_pos == 0:
        return float("nan")
    return (fv_pos / -pv_neg) ** (1.0 / (n - 1)) - 1.0


def npv_profile(cashflows: list[float], rates: list[float]) -> list[tuple[float, float]]:
    """NPV at each discount rate — the standard diligence sensitivity curve.

    Returns ``[(rate, npv), ...]`` in the order of ``rates``. For a conventional
    series this is monotone decreasing in the rate and crosses zero at the IRR.
    """
    _validate_cashflows(cashflows, function="npv_profile")
    out: list[tuple[float, float]] = []
    for rate in rates:
        _validate_rate(rate, function="npv_profile")
        out.append((rate, npv(rate, cashflows)))
    return out


def irr(cashflows: list[float]) -> float:
    """Single conventional-cashflow IRR via bracket bisection on ``(-0.9999, 10]``.

    Returns nan when the bracket endpoints do not straddle a root — i.e. all-same-sign
    flows, or non-conventional flows whose multiple IRRs both fall outside the
    bracket sign change. For conventional flows (one sign change) this is the unique
    IRR; multi-root (non-conventional) series are out of scope and may return nan.
    """
    if all(cf >= 0 for cf in cashflows) or all(cf <= 0 for cf in cashflows):
        return float("nan")
    lo, hi = IRR_LOWER_BOUND, IRR_UPPER_BOUND
    f_lo, f_hi = npv(lo, cashflows), npv(hi, cashflows)
    if f_lo * f_hi > 0:
        return float("nan")
    # Terminate on the RATE bracket width, not on the NPV magnitude. An absolute
    # NPV tolerance (e.g. |NPV| < 1e-9) is scale-dependent: for large cash-flow
    # magnitudes the NPV can stay well above any fixed epsilon right up to the root,
    # so that check would essentially never fire and the loop would instead exit at
    # the iteration cap. Bisecting on the bracket width is scale-invariant — the
    # width halves every step, so after ~44 steps hi-lo < 1e-12 (the rate is pinned
    # to full double precision) and the in-loop return always fires first.
    for _ in range(IRR_MAX_ITERATIONS):
        mid = (lo + hi) / 2.0
        f_mid = npv(mid, cashflows)
        if f_lo * f_mid <= 0:
            hi, f_hi = mid, f_mid
        else:
            lo, f_lo = mid, f_mid
        if hi - lo < IRR_RATE_TOLERANCE:
            return (lo + hi) / 2.0
    return (lo + hi) / 2.0  # pragma: no cover


def cumulative_cashflow(cashflows: list[float]) -> list[float]:
    """Running (undiscounted) cumulative cash position, one entry per period."""
    out: list[float] = []
    running = 0.0
    for cf in cashflows:
        running += cf
        out.append(running)
    return out


def payback_period(cashflows: list[float]) -> float:
    """Undiscounted payback period in periods, with within-period interpolation.

    The time for cumulative cash flow to first reach zero. Returns 0.0 if the
    initial flow is already non-negative, and ``inf`` if the cumulative position
    never recovers. Assumes a conventional outlay-then-inflows shape; the
    interpolation linearly apportions the recovery period.
    """
    if not cashflows or cashflows[0] >= 0:
        return 0.0
    prev = 0.0
    for t, cf in enumerate(cashflows):
        cum = prev + cf
        if cum >= 0 and t > 0 and cf > 0:
            return (t - 1) + (-prev) / cf
        prev = cum
    return float("inf")


def discounted_payback_period(rate: float, cashflows: list[float]) -> float:
    """Payback period computed on present-valued cash flows (see ``payback_period``)."""
    _validate_rate(rate, function="discounted_payback_period")
    _validate_cashflows(cashflows, function="discounted_payback_period")
    discounted = [cf / (1.0 + rate) ** t for t, cf in enumerate(cashflows)]
    return payback_period(discounted)


def profitability_index(rate: float, cashflows: list[float]) -> float:
    """Profitability index = 1 + NPV / |initial outlay|.

    PV of future flows per unit of initial investment; PI > 1 ⇔ NPV > 0. Returns
    ``nan`` when the initial flow is non-negative (no outlay to index against).
    """
    _validate_rate(rate, function="profitability_index")
    _validate_cashflows(cashflows, function="profitability_index")
    if not cashflows or cashflows[0] >= 0:
        return float("nan")
    return 1.0 + npv(rate, cashflows) / (-cashflows[0])


@dataclass(frozen=True)
class BusinessPlan:
    """A loaded business-plan archetype.

    **Terminal value is reported as a disclosed bracket, not a single headline.**
    Neither extreme is right on an illustrative 6-year ramp: truncating at year 5
    with zero continuing value understates a still-growing venture, while a Gordon
    perpetuity on the (still-ramping, not steady-state) year-5 flow overstates it.
    So the headline metrics (``npv``/``irr``/``payback``/``pi``) use the
    **conservative truncated** series — the defensible floor — and the
    ``*_with_terminal`` companions expose the continuing-value **ceiling**. The
    continuing-value range is a business-plan scenario pair; it is not a statistical
    confidence interval and is conceptually separate from the Fermi dependence-stress
    comparison used elsewhere in the framework.

    ``terminal_method`` is ``"gordon"`` (Gordon-growth continuing value) or
    ``"none"`` (ceiling == floor).
    """

    id: str
    name: str
    sector: str
    unit: str
    economics: UnitEconomics
    discount_rate: float
    cashflows_musd: list[float]
    terminal_growth: float = 0.0
    terminal_method: str = "none"

    def __post_init__(self) -> None:
        if not math.isfinite(self.discount_rate) or self.discount_rate <= -1.0:
            raise ValueError("discount_rate must be finite and greater than -1")
        if not math.isfinite(self.terminal_growth):
            raise ValueError("terminal_growth must be finite")
        if not self.cashflows_musd or not all(
            math.isfinite(value) for value in self.cashflows_musd
        ):
            raise ValueError("cashflows_musd must be a non-empty finite series")
        if self.terminal_method not in {"gordon", "none"}:
            raise ValueError("terminal_method must be gordon|none")

    def cashflows_with_terminal(self) -> list[float]:
        """Cash-flow series with the Gordon terminal value folded into the last flow.

        When ``terminal_method == "gordon"`` the final element gets
        ``+= terminal_value(last, discount_rate, terminal_growth)``; otherwise the
        series is returned unchanged. This is the *ceiling* of the value bracket — a
        perpetuity on the year-5 ramp flow is an aggressive upper bound.
        """
        if self.terminal_method != "gordon" or not self.cashflows_musd:
            return list(self.cashflows_musd)
        cf = list(self.cashflows_musd)
        if cf[-1] <= 0:
            raise ValueError(
                "cashflows_with_terminal: Gordon growth requires a positive continuing "
                f"cash flow, got final cash flow {cf[-1]!r}"
            )
        cf[-1] = cf[-1] + terminal_value(cf[-1], self.discount_rate, self.terminal_growth)
        return cf

    # --- Headline (conservative) metrics: the truncated-series floor ---------------

    def npv(self) -> float:
        """Headline NPV of the truncated series — the conservative no-continuing-value floor."""
        return npv(self.discount_rate, self.cashflows_musd)

    def irr(self) -> float:
        """Headline IRR of the truncated series (conservative floor)."""
        return irr(self.cashflows_musd)

    def payback_period(self) -> float:
        """Undiscounted payback period of the truncated series (in periods)."""
        return payback_period(self.cashflows_musd)

    def discounted_payback_period(self) -> float:
        """Discounted payback period at the plan's discount rate (in periods)."""
        return discounted_payback_period(self.discount_rate, self.cashflows_musd)

    def profitability_index(self) -> float:
        """Profitability index at the plan's discount rate (truncated floor)."""
        return profitability_index(self.discount_rate, self.cashflows_musd)

    def mirr(self, reinvest_rate: float | None = None, finance_rate: float | None = None) -> float:
        """Modified IRR of the truncated series.

        Defaults: reinvest AND finance at the plan's own discount rate (the honest
        companion to ``irr()``, which implicitly reinvests at the IRR itself).
        """
        reinvest = self.discount_rate if reinvest_rate is None else reinvest_rate
        finance = self.discount_rate if finance_rate is None else finance_rate
        return mirr(self.cashflows_musd, finance, reinvest)

    def npv_profile(self, rates: list[float]) -> list[tuple[float, float]]:
        """NPV-vs-discount-rate sensitivity curve of the truncated series."""
        return npv_profile(self.cashflows_musd, rates)

    # --- Continuing-value companions: the with-terminal ceiling --------------------

    def npv_with_terminal(self) -> float:
        """NPV including the Gordon continuing value — the upper bound of the bracket."""
        return npv(self.discount_rate, self.cashflows_with_terminal())

    def irr_with_terminal(self) -> float:
        """IRR including the Gordon continuing value (ceiling)."""
        return irr(self.cashflows_with_terminal())

    def profitability_index_with_terminal(self) -> float:
        """Profitability index including the Gordon continuing value (ceiling)."""
        return profitability_index(self.discount_rate, self.cashflows_with_terminal())


def load_business_plans(path: Path = BUSINESS_PLANS_YAML) -> dict[str, BusinessPlan]:
    """Load all business-plan archetypes keyed by id."""
    data = load_yaml(path, allowed_top_keys=BUSINESS_PLANS_TOP_KEYS)
    _validate_meta(data.get("meta"), path)
    raw_plans = data.get("plans")
    if not isinstance(raw_plans, list) or not raw_plans:
        raise ValueError(f"{path.name}: no business plans defined")
    plans: dict[str, BusinessPlan] = {}
    for raw in raw_plans:
        if not isinstance(raw, dict):
            raise ValueError("business-plan entries must be mappings")
        missing = sorted(
            {
                "id",
                "name",
                "sector",
                "unit",
                "price_per_unit",
                "variable_cost_per_unit",
                "fixed_cost_annual",
                "annual_units",
                "discount_rate",
                "cashflows_musd",
            }
            - set(raw)
        )
        unknown = sorted(set(raw) - PLAN_KEYS)
        if missing:
            raise ValueError(f"business plan missing required keys: {missing}")
        if unknown:
            raise ValueError(f"business plan unknown keys: {unknown}")
        pid = raw["id"]
        if pid in plans:
            raise ValueError(f"duplicate business plan id: {pid}")
        if not all(
            isinstance(raw[key], str) and raw[key].strip() for key in ("id", "name", "sector")
        ):
            raise ValueError(f"{pid}: id, name, and sector must be non-empty strings")
        econ = unit_economics(
            price_per_unit=float(parse_metric(raw["price_per_unit"], where=f"{pid}.price")),
            variable_cost_per_unit=float(
                parse_metric(raw["variable_cost_per_unit"], where=f"{pid}.vc")
            ),
            fixed_cost_annual=float(parse_metric(raw["fixed_cost_annual"], where=f"{pid}.fc")),
            annual_units=float(parse_metric(raw["annual_units"], where=f"{pid}.units")),
        )
        cashflows = list(parse_metric(raw["cashflows_musd"], where=f"{pid}.cashflows").value)
        if len(cashflows) < 2:
            raise ValueError(f"{pid}.cashflows_musd must contain at least two periods")
        if not isinstance(raw["unit"], str) or not raw["unit"].strip():
            raise ValueError(f"{pid}.unit must be a non-empty string")
        terminal_method = raw.get("terminal_method", "none")
        if not isinstance(terminal_method, str):
            raise ValueError(f"{pid}.terminal_method must be a string")
        if terminal_method not in {"gordon", "none"}:
            raise ValueError(f"{pid}: terminal_method must be gordon|none, got {terminal_method!r}")
        terminal_growth = (
            float(parse_metric(raw["terminal_growth"], where=f"{pid}.terminal_growth"))
            if "terminal_growth" in raw
            else 0.0
        )
        discount_rate = float(parse_metric(raw["discount_rate"], where=f"{pid}.discount"))
        if discount_rate <= -1.0:
            raise ValueError(f"{pid}.discount_rate must be greater than -1")
        if terminal_method == "gordon" and discount_rate <= terminal_growth:
            raise ValueError(
                f"{pid}: terminal_method gordon requires discount_rate > terminal_growth, "
                f"got rate={discount_rate}, g={terminal_growth}"
            )
        plans[pid] = BusinessPlan(
            id=pid,
            name=raw["name"],
            sector=raw["sector"],
            unit=raw["unit"],
            economics=econ,
            discount_rate=discount_rate,
            cashflows_musd=[float(x) for x in cashflows],
            terminal_growth=terminal_growth,
            terminal_method=terminal_method,
        )
    if not plans:
        raise ValueError(f"{path.name}: no business plans defined")
    return plans


def _validate_meta(raw: object, path: Path) -> None:
    validate_meta(raw, PLAN_META_KEYS, path)
