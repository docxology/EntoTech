# 7. Market Projections

**Bottom line:** the base case takes EntoTech from ~$22.4B to ~$114.1B by 2035, but
that single number is the *middle* of a wide fan — read the band, not the point.

Each sector is projected from its 2024 base to **2035** (11 years) under three
scenarios that scale the base CAGR by configurable multipliers (bear ×0.5,
base ×1.0, bull ×1.4). All trajectories are MODEL-tagged.

## 7.0 How to read a projection (CAGR, logistic, fans, and bands)

Before the charts, four ideas that recur throughout this section. They are the
difference between reading a projection and being misled by one.

**CAGR is compounding, and it never stops.** A compound annual growth rate applies
the same percentage gain every year — `market × (1 + CAGR)^years`. It is the right
model for a market still early in its run, where each year's base is bigger than the
last. Its flaw is that it never saturates: a 28% CAGR taken to 2050 implies a market
larger than the planet's feed budget, which is obviously wrong. CAGR is the
*optimistic upper rail* — useful near-term, dangerous if extrapolated forever.

**Logistic is the S-curve, and it does stop.** A logistic (or Bass-style) adoption
curve starts slow, accelerates through a midpoint, then flattens as it approaches a
ceiling (the market's saturation point, here the sector's TAM). It is the more
realistic shape for any technology that ultimately fills a finite need. It is the
*saturating lower rail*. The honest forecast for an emerging sector lives **between**
the CAGR rail and the logistic rail — which is exactly why the framework plots both
([§7.5](07_market_projections.md)) rather than picking one and hiding the choice.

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
band is narrower than reality, because real shocks hit several sectors at once. The
framework handles this honestly by computing both the independent band and its
correlated upper bound ([§7.4](07_market_projections.md)); read the independent band
as a *lower bound on the true spread*, never as the last word.

## 7.1 Aggregate

Summed across sectors, the base scenario takes EntoTech from **$22.4B (2024)** to
**$114.1B (2035)** — a ~5× expansion driven disproportionately by the high-CAGR
feed, food, and infrastructure sectors. (Aggregating per-sector CAGRs is a
deliberately simple roll-up; the logistic-adoption knobs in `projections.yaml`
support an S-curve alternative where a sector saturates toward its TAM rather than
compounding indefinitely.) The deterministic **scenario fan** brackets that base
path between bear (~$50B) and bull (~$223B) aggregates; the growth is concentrated —
Insect Feed alone supplies ~23% of the expansion (decomposed in
[§11.4](11_portfolio_and_capital_allocation.md)).

> **This base case is the optimistic upper rail — and it breaches the corpus's own
> TAMs.** The unbounded-CAGR roll-up ($114.1B) **exceeds the sum of all twelve sector
> TAMs ($99.5B) by ~15%**, and **6 of 12 sectors compound past their own adoption
> ceilings by 2035** — notably Insect Feed ($22.7B vs a $12.0B TAM, 1.9×), Edible
> Insects (1.7×), and Structural Pest Control (1.6×). Read $114.1B as the CAGR upper
> rail, **not** a TAM-respecting estimate; the TAM-capped (logistic-saturated)
> aggregate is **~$88.3B**, and the saturating logistic of §7.5/§7.6 (Fig 15) is the
> defensible 2030+ lens. `analysis.aggregate_vs_tam()` computes this gap; the figures
> below now draw the TAM ceiling so the overshoot is visible, not buried.

![Aggregate scenario fan](../output/figures/23_aggregate_scenario_fan.png)

*Figure 23. Corpus-level bear/base/bull aggregate scenario fan to 2035.*

## 7.2 Scenario fan — Insect-Based Animal Feed

The fastest grower illustrates scenario spread: by 2035 the bear/base/bull
trajectories diverge widely, because compounding amplifies the CAGR-multiplier
difference over 11 years. The fan chart shows the base path and the bear–bull band.

![Projection fan — insect feed](../output/figures/06_projection_fan.png)

*Figure 6. Bear/base/bull projection fan for Insect-Based Animal Feed to 2035.*

## 7.3 TAM / SAM / SOM

For each sector, `projections.yaml` carries a funnel: **TAM** (total addressable),
**SAM** (serviceable addressable), **SOM** (serviceable obtainable, anchored to the
2024 market). The loader enforces TAM ≥ SAM ≥ SOM. The funnel for Insect-Based
Animal Feed:

![TAM/SAM/SOM — insect feed](../output/figures/07_tam_sam_som.png)

*Figure 7. TAM/SAM/SOM funnel for Insect-Based Animal Feed.*

The SOM-to-SAM and SAM-to-TAM ratios quantify headroom: a small SOM/SAM ratio with
a large SAM signals a market early in its penetration curve.

## 7.4 Aggregate uncertainty (corpus-level Monte-Carlo)

The single $114.1B base figure is a point. `aggregate_projection_mc()` instead
samples *every* sector's CAGR from its scenario band on each of 40,000 draws and
sums — yielding a distribution for the whole-corpus 2035 market. The base point
falls inside the P10–P90 band, and the spread quantifies how the aggregate inherits
each sector's growth uncertainty.

**Assumption — cross-sector independence (lower bound on spread).** Sectors are
sampled independently, so the aggregate band benefits from diversification and is a
*lower bound* on the true spread. A correlated shock (a shared regulatory or
feedstock event hitting several sectors at once) would widen the band materially.
The framework now **computes** that factor rather than asserting it:
`aggregate_correlation_widening()` runs a fully-correlated (comonotonic) aggregate
draw against the independent one and returns a **2.63× P10–P90 widening** (seeded,
reproducible). This is the same independence caveat the Fermi layer brackets
([§2.5](02_methodology.md), [§6.4](06_fermi_estimation.md)); read the independent
band as the honest *lower-spread* companion to the point roll-up, not a calibrated
interval, and the comonotonic band as the upper bound.

![Aggregate Monte-Carlo](../output/figures/14_aggregate_mc.png)

*Figure 14. Corpus-level 2035 aggregate-market Monte-Carlo distribution.*

## 7.5 CAGR vs logistic — bracketing the trajectory

For any sector, `cagr_vs_logistic()` plots unbounded CAGR compounding against a
saturating logistic S-curve (rising from the 2024 market toward the adoption
ceiling). They bracket the plausible path: CAGR is the optimistic upper rail,
logistic the saturating lower rail. For insect feed the two diverge sharply by
2035, making the model-choice sensitivity explicit rather than hidden.

![CAGR vs logistic](../output/figures/15_cagr_vs_logistic.png)

*Figure 15. CAGR vs logistic projection for Insect-Based Animal Feed.*

## 7.6 Logistic adoption (alternative model)

`logistic_adoption(t, ceiling, t50, steepness)` provides an S-curve where growth
accelerates, inflects at the midpoint year `t50`, then saturates toward a ceiling.
For emerging sectors over a long horizon it is the more realistic model than naïve
CAGR compounding (which never saturates), and is the recommended lens for the 2030+
tail — where the difference between the two rails ([§7.0](07_market_projections.md))
is largest and most consequential for any terminal-value estimate.

## 7.7 Scenario expected value (base is the mode, not the mean)

The base case is the *modal* path. `scenario_expected_value()` reports the
probability-**weighted** 2035 aggregate using the subjective scenario probabilities in
`projections.yaml` (bear 0.30 / base 0.50 / bull 0.20 — a heavier bear tail than bull,
reflecting the execution/regulatory downside §9 stresses). The non-obvious result: the
probability-weighted expected value (**${{scenario_ev_2035_busd:.1f}}B**) sits slightly
*above* the modal base (${{total_market_2035_base_busd:.1f}}B) — the large bull
magnitude outweighs the heavier bear probability (mean > mode for a right-skewed
scenario set). So even the deliberately-conservative base case is not the
distribution's expected value; it is the single most-likely path, which is a different
statistic. Tune the probabilities and the EV moves; they are an explicit judgment, not
a derived quantity.

![Scenario expected value](../output/figures/29_scenario_expected_value.png)

*Figure 29. Bear/base/bull 2035 aggregates with probability weights, against the probability-weighted expected value.*

## 7.8 Time to TAM saturation — when the realistic rail hits the ceiling

**Bottom line:** the saturating logistic answers a different question than the CAGR fan: not *how big* does each sector grow, but *when* does its realistic trajectory arrive at a substantial fraction of its own addressable ceiling.

`time_to_tam_saturation()` reports the first year each sector's logistic projection crosses 90% of its TAM ceiling. With the shipped parameters, the earliest-saturating sector is **{{saturation_soonest_sector}}** (reaching 90% of its TAM in **{{saturation_soonest_year}}**), and no sector in the corpus fails to saturate within the 2100 horizon ({{saturation_none_count}} of {{saturation_total_sectors}} non-saturating). Sectors that saturate earliest face a near-term market-ceiling risk regardless of CAGR assumption: the logistic bound, not the growth rate, is the binding constraint on their realistic upside.

This is the bounded complement to the aggregate-vs-TAM analysis ([§7.1](07_market_projections.md)). Where §7.1 asks *whether* the uncapped CAGR rail overshoots the TAM sum, §7.8 asks *when* the realistic bounded rail arrives at 90% of that ceiling for each sector individually. Together they bracket the saturation story.

![Time to TAM saturation](../output/figures/30_time_to_tam_saturation.png)

*Figure 30. Horizontal bars show the year each sector's logistic projection first reaches 90% of its TAM ceiling, sorted soonest first. Sectors reaching saturation within the projection decade face near-term market-ceiling risk; late-saturating sectors retain runway beyond 2035.*
