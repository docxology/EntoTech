# 8. Business Plans (Illustrative Unit Economics)

**Bottom line:** every sector now has an illustrative venture archetype, but
venture viability remains a model question, not a market-size conclusion. Margin,
capital intensity, payback, and continuing value move in different directions.

Twelve archetypal ventures — one per top-level sector — model the unit economics
that turn a market opportunity into a business. **These are illustrative
MODEL/ESTIMATE figures, not investment advice.** All inputs live in
`business_plans.yaml`; the engine (`business_plan.py`) computes gross margin,
break-even, NPV, IRR, **payback period, and profitability index** from the
cash-flow series.

## 8.1 Summary

{{table:business_plans}}

> The numbers in this table are **engine-generated** (`generate_manuscript_variables.py`
> emits them to `_generated/variables.json`) and **bound by a regression test**
> (`test_manuscript_business_plan_table_matches_engine`) so they cannot silently
> drift from the code as inputs change.

NPV, payback, and PI use each venture's own discount rate on an illustrative
6-year cash-flow ramp. **Profitability index** (PV of future flows per dollar of
initial outlay) is the discount-rate-aware sibling of NPV: PI > 1 means NPV > 0.
**Payback** is undiscounted years-to-recover, interpolated within the crossing
period.

![Venture economics — NPV, IRR, payback](../output/figures/19_business_plan_comparison.png)

*Figure 19. Archetypal venture economics — NPV, IRR, payback period.*

![Cumulative cash flow & payback](../output/figures/20_payback_curves.png)

*Figure 20. Venture cumulative cash flow and payback crossings.*

### The venture set

The venture set is deliberately broad rather than selective: feed plant, edible
protein brand, beneficial-insect insectary, managed-pollination logistics,
technical-silk biomaterials, insect chitosan byproducts, insect bioactive options,
vector-control program integration, robotic-hive hardware/SaaS, insect-farming
equipment, smart pest monitoring, and bioluminescent education kits. That breadth
prevents the business-plan lane from certifying only the easy sectors while leaving
frontier or infrastructure sectors unmodeled.

## 8.2 What the unit economics say

- **High margin is not enough.** A plan can show attractive gross margin and still
  fail its hurdle if the cash-flow ramp is slow, fixed cost is heavy, or adoption
  remains speculative.
- **Mature operations and frontier options should not be read on the same footing.**
  The mature insectary and monitoring-style businesses are operating models; the
  insect pharma and bioluminescent rows are option-like stress tests with
  speculative inputs.
- **Break-even is the most practical first read.** It translates price, variable
  cost, and fixed cost into the volume a venture must actually achieve before the
  discounted-cash-flow debate matters.
- **Payback and NPV answer different diligence questions.** Payback shows financing
  exposure; NPV and PI show whether the ramp clears the plan-specific cost of
  capital.

## 8.3 Continuing value: the terminal-value bracket

The headline NPVs above are **deliberately conservative**: they discount only the
six explicit years and assign **zero continuing value** beyond year 5. That is a
floor, not the truth. The opposite extreme is a Gordon-growth perpetuity on the
year-5 flow, which is aggressive because many rows are still ramping rather than
steady-state. The honest move is to report **both bounds** — the same
independent/comonotonic bracketing the framework applies to Fermi estimates (§6.4)
— and read the ceiling as "what an exit-multiple optimist might pay," not a
capacity-anchored derived value.

Two readings matter. First, **the accept/reject verdict can be bracket-dependent**:
some plans that fail the truncated floor clear only when continuing value is
included. Second, **MIRR** reinvests interim cash at the cost of capital, not at
the IRR itself, so it is the honest companion to headline IRR. The `npv_profile()`
method exposes the full NPV-vs-discount-rate curve for any plan, so the breakeven
discount rate is one call away.

> **Reader caution on the discount rates.** The 11–18% rates used here are
> mature/growth-stage cost-of-capital anchors, **not** early-stage venture hurdle
> rates. Pre-commercial, capital-intensive insect ventures of the kind §11.7
> describes (Ÿnsect's >$600M-into-distress; Bolt Threads' wind-down) would often
> be underwritten at a higher hurdle than mature services or software-attached
> operating models. Underwrite to your own stage-appropriate rate using Figure 24
> / `npv_profile()`.

![Terminal-value bracket](../output/figures/25_terminal_value_bracket.png)

*Figure 25. Each venture's NPV from the truncated floor to the Gordon-perpetuity ceiling, against the NPV=0 line.*

![MIRR vs IRR](../output/figures/27_mirr_vs_irr.png)

*Figure 27. Headline IRR vs MIRR (interim cash reinvested at the cost of capital, not at the IRR) — IRR overstates return for the strong performers.*

![NPV vs discount rate](../output/figures/24_npv_discount_sensitivity.png)

*Figure 24. NPV-vs-discount-rate curves with the NPV=0 hurdle; where a curve crosses zero is its IRR, and the steepest, latest-crossing ventures are the most discount-rate-sensitive.*

## 8.4 Tuning a plan

Each plan is a YAML block: `price_per_unit`, `variable_cost_per_unit`,
`fixed_cost_annual` (plain USD), `annual_units`, `discount_rate`, and a
`cashflows_musd` series (USD millions). Change any value and the margin, break-even,
NPV, IRR, payback, and PI recompute. Adding a venture is a new YAML block — no code
change. Pricing and capacity anchors are now cited where available, with their
limits kept visible: BSF meal has a $2,000-3,500/t diet/ROI band but no public
defatted-meal spot index; Rethink's modeled producers still sit above fishmeal
parity; InnovaFeed Decatur is a 60 kt planned-protein capacity that was paused
for 18 months in 2025, not current output; Agronutris' Rethel plan supports
designed conversion capacity but has to be read beside the later
rescue/safeguard report; Protix/Tyson supports live-larvae equivalent scale, not
defatted-meal profitability. Other anchors include cricket protein ~$55/kg
wholesale and Beewise ~$400/mo per 24-colony unit — see
[§99 References](99_references.md).

> **Unit convention.** Price, variable cost, and fixed cost are in plain USD (so
> break-even and operating profit are internally consistent); the cash-flow series
> for NPV/IRR/payback/PI is a separate self-contained series in USD millions.

Some ventures return below their cost of capital on the illustrative ramp, and
every input is an estimate — which is exactly why the next section is a **risk
register and diligence checklist** ([§9](09_risk_and_diligence.md)) rather than a
recommendation.
