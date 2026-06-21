# 7. Market Projections: Reading, Aggregate, Scenarios, and TAM {#sec-07-market-reading-aggregate-scenarios-tam}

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
