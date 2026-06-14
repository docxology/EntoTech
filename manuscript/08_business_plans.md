# 8. Business Plans (Illustrative Unit Economics)

**Bottom line:** margin rises as you move up the value chain, but so does the capital
required — and on a strict six-year window two of the five model ventures destroy
value, which is the point, not a flaw.

Five archetypal ventures — one per sector cluster — model the unit economics that
turn a market opportunity into a business. **These are illustrative MODEL/ESTIMATE
figures, not investment advice.** All inputs live in `business_plans.yaml`; the
engine (`business_plan.py`) computes gross margin, break-even, NPV, IRR, **payback
period, and profitability index** from the cash-flow series.

## 8.1 Summary

{{table:business_plans}}

> The numbers in this table are **engine-generated** (`generate_manuscript_variables.py`
> emits them to `_generated/variables.json`) and **bound by a regression test**
> (`test_manuscript_business_plan_table_matches_engine`) so they cannot silently
> drift from the code as inputs change.

NPV, payback, and PI use each venture's own discount rate (11–18%) on an
illustrative 6-year cash-flow ramp. **Profitability index** (PV of future flows per
dollar of initial outlay) is the discount-rate-aware sibling of NPV: PI > 1 ⇔
NPV > 0. **Payback** is undiscounted years-to-recover, interpolated within the
crossing period.

![Venture economics — NPV, IRR, payback](../output/figures/19_business_plan_comparison.png)

*Figure 19. Archetypal venture economics — NPV, IRR, payback period.*

![Cumulative cash flow & payback](../output/figures/20_payback_curves.png)

*Figure 20. Venture cumulative cash flow and payback crossings.*

### The five ventures

- **BSF feed plant** — a $60M+ capital project selling defatted protein meal (~$3,500/t)
  B2B into aquafeed; the binding assumption is meal price holding above the
  fishmeal benchmark (~$1,500/t) as volume scales. Commodity margins (37%), modest NPV.
- **Edible-insect CPG brand** — a branded cricket-protein snack/ingredient business
  selling to consumers (~$55/kg); high gross margin (60%) but a small per-unit
  contribution and slow ramp leave a negative NPV at a 15% early-stage discount rate.
- **Beneficial-insect insectary** — mass-rears predators/parasitoids sold by the
  carton to growers in a mature (TRL 9) market; the cash-generative anchor — best
  IRR (24%), fastest payback (3.2 y), highest PI (1.47).
- **Robotic-hive hardware + SaaS** — capital-heavy precision-beekeeping platform
  (hardware + subscription); deepest J-curve, negative 6-year NPV (PI 0.64) — needs a
  steeper ramp or lower cost of capital to clear.
- **IoT smart-trap monitoring SaaS** — non-agricultural pest monitoring sold per
  site-year; software-like margins (58%) with a healthy IRR (20.5%) and positive NPV.

## 8.2 What the unit economics say

- **Margins rise as you move up the value chain.** Commodity feed meal (37% GM)
  trails branded food (60%) and software-attached apiculture / monitoring (58%). The
  capital required moves the same way — the high-margin hardware models carry the
  heaviest upfront outlay (the robotic-hive plan has the deepest J-curve and a
  negative 6-year NPV at an 18% discount rate, PI 0.64).
- **The mature sector wins on near-term return.** The biocontrol insectary, in a
  TRL-9 market, posts the highest IRR (24%), the fastest payback (3.2 y), and the
  highest PI (1.47) — the cash-generative base that funds the high-growth bets.
- **NPV and PI agree on which plans destroy value at their hurdle rate.** Two of the
  five — the edible-insect brand (PI 0.87) and the robotic-hive platform (PI 0.64) —
  return less than their cost of capital *on this illustrative ramp*: high gross
  margin does not rescue a slow, capital-heavy ramp discounted at 15–18%. The two
  hardware/brand plays need either a steeper ramp or a lower discount rate to clear.
- **Break-even scales with contribution per unit.** The feed plant breaks even at
  ~13.8k tonnes (contribution $1,300/t against $18M fixed); the brand needs ~136k kg
  because its per-unit contribution is small in absolute USD even at a 60% margin.
- **Payback clusters at 3–4½ years**, ordered exactly opposite to risk-adjusted
  appeal: the mature insectary and monitoring SaaS recover fastest; the
  capital-heavy hardware platform slowest.

## 8.3 Continuing value: the terminal-value bracket

The headline NPVs above are **deliberately conservative**: they discount only the
six explicit years and assign **zero continuing value** beyond year 5. That is a
floor, not the truth — every one of these ventures is still *growing* in year 5, so a
business worth nothing after the forecast window is as unrealistic as it is
conservative. The opposite extreme is a Gordon-growth perpetuity on the year-5 flow,
which is **aggressive for a concrete reason**: it capitalizes a year-5 cash flow that,
for *every* venture, **exceeds that venture's own unit-economics steady-state
operating-profit ceiling** — BSF's $48M/yr perpetuity seed vs an $8.0M/yr nameplate
operating profit (6×; the implied perpetuity would need ~2.6× the stated 20,000 t/yr
capacity), smart-pest 9.4×, robotic-hive 4.7×. So the "ceiling" is an *unfalsifiable
upper bound disconnected from modeled capacity*, not a capacity-anchored one, and the
terminal value drives 90%+ of each ceiling NPV. The honest move is to report **both
bounds** — the same independent↔comonotonic bracketing the framework applies to Fermi
estimates (§6.4) — and read the ceiling as "what an exit-multiple optimist might pay,"
not a derived value:

| Venture | NPV floor (no continuing value) | NPV ceiling (+ Gordon TV) | MIRR | Headline IRR |
| --- | ---: | ---: | ---: | ---: |
| BSF feed plant | $2.6M | $296.5M | 12.8% | 13.1% |
| Edible-insect CPG brand | −$1.6M | $49.7M | 12.6% | 11.9% |
| Beneficial-insect insectary | $9.5M | $109.7M | 19.9% | 24.2% |
| Robotic-hive hardware + SaaS | −$12.7M | $107.4M | 11.2% | 9.5% |
| IoT smart-trap monitoring SaaS | $5.1M | $129.6M | 19.5% | 20.5% |

Two readings matter. First, **the accept/reject verdict is bracket-dependent**: the
edible-insect brand and the robotic-hive platform are value-*destroying* on the
truncated floor but value-*creating* once continuing value is included — so the
honest statement is "these two straddle the cost-of-capital line; their case rests
on continuing value the six-year window doesn't show," not a flat reject. Second,
**MIRR (reinvestment at the cost of capital, not at the IRR itself) sits below the
headline IRR** for the strong performers — the insectary's 24.2% IRR is really
~19.9% once the implausible reinvestment-at-IRR assumption is removed. The
`npv_profile()` method exposes the full NPV-vs-discount-rate curve for any plan (the
standard diligence sensitivity), so the breakeven discount rate is one call away.

> **Reader caution on the discount rates.** The 11–18% rates used here are
> mature/growth-stage cost-of-capital anchors, **not** early-stage venture hurdle
> rates. Pre-commercial, capital-intensive insect ventures of the kind §11.7
> describes (Ÿnsect's >$600M-into-distress; Bolt Threads' wind-down) would
> conventionally be underwritten at **25–40%**. The published floor IRRs (9.5–24.2%)
> are exactly the breakeven rates: at a 30% early-stage hurdle, **all five** plans —
> not just the two flagged here — post negative floor NPV. The "two of five destroy
> value" verdict is therefore specific to these mature-rate anchors; underwrite to
> your own stage-appropriate rate using Figure 24 / `npv_profile()`.

![Terminal-value bracket](../output/figures/25_terminal_value_bracket.png)

*Figure 25. Each venture's NPV from the truncated floor to the Gordon-perpetuity ceiling, against the NPV=0 line — two ventures straddle accept/reject.*

![MIRR vs IRR](../output/figures/27_mirr_vs_irr.png)

*Figure 27. Headline IRR vs MIRR (interim cash reinvested at the cost of capital, not at the IRR) — IRR overstates return for the strong performers.*

![NPV vs discount rate](../output/figures/24_npv_discount_sensitivity.png)

*Figure 24. NPV-vs-discount-rate curves with the NPV=0 hurdle; where a curve crosses zero is its IRR, and the steepest, latest-crossing ventures are the most discount-rate-sensitive.*

## 8.4 Tuning a plan

Each plan is a YAML block: `price_per_unit`, `variable_cost_per_unit`,
`fixed_cost_annual` (plain USD), `annual_units`, `discount_rate`, and a
`cashflows_musd` series (USD millions). Change any value and the margin, break-even,
NPV, IRR, payback, and PI recompute. Adding a venture is a new YAML block — no code
change. Pricing and capacity anchors are now cited where available (BSF meal
~$2,000–3,500/t; InnovaFeed Nesle 15 kt/yr → Decatur 60 kt planned; cricket protein
~$55/kg wholesale; Beewise ~$400/mo per 24-colony unit) — see
[§99 References](99_references.md).

> **Unit convention.** Price, variable cost, and fixed cost are in plain USD (so
> break-even and operating profit are internally consistent); the cash-flow series
> for NPV/IRR/payback/PI is a separate self-contained series in USD millions.

Two of these five ventures return below their cost of capital on the illustrative
ramp, and every input is an estimate — which is exactly why the next section is a
**risk register and diligence checklist** ([§9](09_risk_and_diligence.md)) rather
than a recommendation.
