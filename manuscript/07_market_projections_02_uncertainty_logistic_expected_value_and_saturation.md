# 7. Market Projections: Uncertainty, Logistic Rails, Expected Value, and Saturation {#sec-07-market-uncertainty-logistic-ev-saturation}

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
