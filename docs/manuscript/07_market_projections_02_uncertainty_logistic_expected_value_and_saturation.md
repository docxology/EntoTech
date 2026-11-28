## Uncertainty, Logistic Rails, Expected Value, and Saturation {#sec-07-market-uncertainty-logistic-ev-saturation}

### 7.4 Aggregate Uncertainty (Corpus-Level Monte Carlo)

The single base figure is a point. `aggregate_projection_mc()` instead samples
*every* sector's CAGR from its scenario band on each of
`{{monte_carlo_sample_size}}` iid draws and sums — yielding a distribution for the
whole-corpus 2035 market. The base point
falls inside the P10–P90 band, and the spread quantifies how the aggregate inherits
each sector's growth uncertainty. P10/P50/P90 use the configured
`{{monte_carlo_quantile_method}}` quantile convention.

The finite-draw error is audited separately from that model uncertainty. The run is
split into `{{monte_carlo_diagnostic_batch_count}}` batches: the mean's relative MCSE
is `{{monte_carlo_relative_mcse_pct}}%`, and the maximum P10/P50/P90 split-batch
spread is `{{monte_carlo_max_relative_quantile_spread_pct}}%`. The resulting
`{{monte_carlo_precision_gate}}` precision gate means the displayed distribution is
numerically stable at the configured resolution; it does not validate the CAGR
priors, TAM ceilings, or dependence assumptions.

**Assumption — cross-sector independence.** Sectors are sampled independently, so the
aggregate band benefits from diversification. A correlated shock (a shared regulatory
or feedstock event hitting several sectors at once) may widen particular tail or
quantile summaries materially. The framework now **computes** that scenario contrast
rather than asserting it:
`aggregate_correlation_widening()` runs a fully-correlated (comonotonic) aggregate
draw against the independent one and returns a **{{aggregate_correlation_widening}}×
P10–P90 width ratio** (seeded, reproducible). This is the same independence caveat the
Fermi layer exposes ([cross-cutting methods](02_methodology_02_engines_testing_analytics_and_invariants.md#sec-02-5), [interpretation of Fermi bands](06_fermi_estimation.md#sec-06-4)); read
both as dependence scenarios, not calibrated intervals or universal quantile bounds.

{{figure:aggregate_mc}}

{{figure:mc_convergence}}

### 7.5 CAGR vs Logistic Adoption Rails

For any sector, `cagr_vs_logistic()` plots unbounded CAGR compounding against a
saturating logistic S-curve (rising from the 2024 market toward the adoption
ceiling). They are alternative model paths, not universal lower and upper bounds:
CAGR is the optimistic unbounded rail, while logistic is a saturating path under a
specified ceiling. For insect feed the two diverge sharply by 2035, making the
model-choice sensitivity explicit rather than hidden.

{{figure:cagr_vs_logistic}}

### 7.6 Logistic Adoption as an Alternative Model

`logistic_adoption(t, ceiling, t50, steepness)` provides an S-curve where growth
accelerates, inflects at the midpoint year `t50`, then saturates toward a ceiling.
For emerging sectors over a long horizon it is the more realistic model than naïve
CAGR compounding (which never saturates), and is the recommended lens for the 2030+
tail — where the difference between the two rails ([projection guide](07_market_projections_01_reading_aggregate_scenarios_and_tam.md#sec-07-0))
is largest and most consequential for any terminal-value estimate.

### 7.7 Scenario Expected Value (Base Is the Mode, Not the Mean)

The base case is the *modal* path. `scenario_expected_value()` reports the
probability-**weighted** 2035 aggregate using the subjective scenario probabilities in
`projections.yaml` (bear 0.30 / base 0.50 / bull 0.20 — a heavier bear tail than bull,
reflecting the execution and regulatory downside in the
[risk register](09_risk_and_diligence.md#sec-09)). The non-obvious result: the
probability-weighted expected value (**${{scenario_ev_2035_busd:.1f}}B**) sits slightly
*above* the modal base (${{total_market_2035_base_busd:.1f}}B) — the large bull
magnitude outweighs the heavier bear probability (mean > mode for a right-skewed
scenario set). So even the deliberately-conservative base case is not the
distribution's expected value; it is the single most-likely path, which is a different
statistic. Tune the probabilities and the EV moves; they are an explicit judgment, not
a derived quantity.

{{figure:scenario_expected_value}}

### 7.8 Time to TAM Saturation

**Bottom line:** the saturating logistic answers a different question than the CAGR fan: not *how big* does each sector grow, but *when* does its realistic trajectory arrive at a substantial fraction of its own addressable ceiling.

`time_to_tam_saturation()` reports the first year each sector's logistic projection crosses 90% of its TAM ceiling. With the shipped parameters, the earliest-saturating sector is **{{saturation_soonest_sector}}** (reaching 90% of its TAM in **{{saturation_soonest_year}}**), and no sector in the corpus fails to saturate within the 2100 horizon ({{saturation_none_count}} of {{saturation_total_sectors}} non-saturating). Sectors that saturate earliest face a near-term market-ceiling risk regardless of CAGR assumption: the logistic bound, not the growth rate, is the binding constraint on their realistic upside.

The [aggregate market projection](07_market_projections_01_reading_aggregate_scenarios_and_tam.md#sec-07-1)
asks *whether* the uncapped CAGR rail overshoots the TAM sum. Time to saturation asks
*when* the bounded rail reaches 90% of that ceiling for each sector. Together they
bracket the saturation story.

{{figure:time_to_tam_saturation}}
