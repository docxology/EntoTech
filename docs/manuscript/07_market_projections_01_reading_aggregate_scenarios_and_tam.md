## Reading Aggregate Projections, Scenario Fans, and TAM Caps {#sec-07-market-reading-aggregate-scenarios-tam}

### 7.0 How to Read a Projection (CAGR, Logistic, Fans, and Bands)

Before the charts, four ideas that recur throughout this section. They are the
difference between reading a projection and being misled by one.

**CAGR is compounding, and it never stops.** A compound annual growth rate applies
the same percentage gain every year — `market × (1 + CAGR)^years`. It is the right
model for a market still early in its run, where each year's base is bigger than the
last. Its flaw is that it never saturates: a high CAGR taken far enough into the
future implies a market larger than the planet's feed budget, which is obviously
wrong. CAGR is the
*optimistic upper rail* — useful near-term, dangerous if extrapolated forever.

**Logistic is the S-curve, and it does stop.** A logistic (or Bass-style) adoption
curve starts slow, accelerates through a midpoint, then flattens as it approaches a
ceiling (the market's saturation point, here the sector's TAM). It is the more
realistic shape for any technology that ultimately fills a finite need. It is the
*saturating lower rail*. The honest forecast for an emerging sector lives **between**
the CAGR rail and the logistic rail — which is exactly why the framework plots both
([adoption models](07_market_projections_02_uncertainty_logistic_expected_value_and_saturation.md#sec-07-5)) rather than picking one and hiding the choice.

**A scenario fan is a what-if, not a probability.** The bear/base/bull fan is built
by *scaling the growth rate* up or down by fixed multipliers (×0.5, ×1.0, ×1.4). It
answers "if growth comes in half as fast / as expected / 40% faster, where does the
market land?" The three lines are deliberately chosen anchor cases — they are not the
5th, 50th, and 95th percentiles of a probability distribution. Read the width of the
fan as a measure of *how much the answer depends on the growth assumption*, which for
a long compounding horizon is a lot.

**A Monte-Carlo band is a probability — conditional on the model.** Where the fan
picks three anchor cases by hand, a Monte-Carlo run samples the uncertain inputs
thousands of times at random and reports the resulting spread as percentiles (P10,
P50, P90). The P10–P90 band is genuinely probabilistic — *but only within the world
the model assumes*. If the model samples sectors independently (no shared shocks), its
band can differ materially from a shared-shock scenario. The framework handles this
honestly by computing both the independent band and a comonotonic dependence stress
case ([aggregate uncertainty](07_market_projections_02_uncertainty_logistic_expected_value_and_saturation.md#sec-07-4)). Comonotonicity is an upper bound in convex
order for sums with fixed marginals, but neither displayed P10–P90 width is a universal
lower or upper bound on every possible dependence structure.

### 7.1 Aggregate Market Projection

Summed across sectors, the base scenario takes EntoTech from
**~${{total_market_2024_busd:.1f}}B (2024)** to
**~${{total_market_2035_base_busd:.1f}}B (2035)** on the uncapped-CAGR upper rail,
driven disproportionately by the high-CAGR feed, food, and infrastructure sectors.
(Aggregating per-sector CAGRs is a deliberately simple roll-up; the
logistic-adoption knobs in `projections.yaml` support an S-curve alternative where
a sector saturates toward its TAM rather than compounding indefinitely.) The
deterministic **scenario fan** brackets that base path between bear, base, and bull
aggregate paths; the generated endpoints and probability-weighted expected value
are shown in the figure and bound to the live corpus.

> **This base case is the optimistic upper rail, with sector-level TAM checks kept
> explicit.** The live corpus sums to **~${{sum_of_tams_busd:.1f}}B** of sector TAMs;
> the sector-capped roll-up is **~${{tam_capped_2035_busd:.1f}}B**, while
> **{{tam_breach_count}} of 12 sectors** compound past their own ceilings by 2035.
> Read the uncapped aggregate as a CAGR upper rail, **not** a TAM-respecting
> estimate. `analysis.aggregate_vs_tam()` computes the gap and the breached sectors;
> the figures below draw each TAM ceiling so the overshoot is visible, not buried.

{{figure:aggregate_scenario_fan}}

### 7.2 Scenario Fan for Insect-Based Animal Feed

The fastest grower illustrates scenario spread: by 2035 the bear/base/bull
trajectories diverge widely, because compounding amplifies the CAGR-multiplier
difference over 11 years. The fan chart shows the base path and the bear–bull band.

{{figure:projection_fan}}

### 7.3 TAM, SAM, and SOM Boundaries

For each sector, `projections.yaml` carries a funnel: **TAM** (total addressable),
**SAM** (serviceable addressable), **SOM** (serviceable obtainable, anchored to the
2024 market). The loader enforces TAM ≥ SAM ≥ SOM. The funnel for Insect-Based
Animal Feed:

{{figure:tam_sam_som}}

The SOM-to-SAM and SAM-to-TAM ratios quantify headroom: a small SOM/SAM ratio with
a large SAM signals a market early in its penetration curve.
