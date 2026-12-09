# 11. Portfolio Construction and Capital Allocation

**Bottom line:** the growth is concentrated (three sectors supply over half of it),
but on estimated inputs equal-weight is the honest default — the clever allocator
mostly overfits its own assumptions.

Treating the 12 sectors as an investable set, this section combines their
risk/return profiles into capital-allocation views. All figures are
ESTIMATE/MODEL — illustrative allocation *machinery*, not advice.

## 11.1 Risk-Return Map

`sector_risk_return()` assigns each sector a **composite risk** ∈ [0,1] (half from
maturity = (9−TRL)/8, half from the market metric's provenance confidence) and a
**return** = CAGR. Plotting return against risk with bubble = market size reveals
the structure: mature sectors (biocontrol, pollination) cluster at low risk /
moderate return; frontier sectors (bioluminescent novelty) sit at maximal risk;
insect feed offers the best **return-per-risk** of the large markets.

{{figure:risk_return}}

{{figure:risk_heatmap}}

## 11.2 Capital Allocation Under Risk Floors and Caps

`portfolio_allocation()` produces weights (summing to 1) under three policies:

- **risk-adjusted** (weight ∝ return / risk) — a Sharpe-like lens; rewards growth
  per unit of risk. Insect feed (~{{risk_adjusted_feed_weight_pct:.0f}}%), edible insects
  (~{{risk_adjusted_food_weight_pct:.0f}}%), and biocontrol
  (~{{risk_adjusted_biocontrol_weight_pct:.0f}}%) receive the largest weights, but **all twelve sectors are funded** (min
  ~3%). Two guards keep this honest: an **additive risk floor** (irreducible
  execution+market risk no venture escapes) stops the two TRL-9, high-confidence
  sectors whose composite risk is *exactly* zero from absorbing ~100% of the
  capital, and a **max-weight cap** (35%) with proportional redistribution prevents
  any single bet from dominating. **Caveat (Michaud):** even so, Sharpe-style
  weighting is an *error-maximizer* on noisy estimated inputs — with ESTIMATE
  returns and no real covariance matrix these weights overfit the assumptions. Treat
  this as *one lens*, not an "optimal" portfolio; **equal-weight is the honest
  anchor**.
- **equal** — uniform; the honest baseline when inputs are estimates.
- **market-cap** — weight ∝ 2024 market; concentrates in sericulture/biocontrol.
  Note: for pre-revenue frontier sectors a "market cap" is only loosely defined.

`portfolio_expected_returns()` makes the three policies comparable on one axis —
blended expected CAGR of **{{portfolio_equal_return_pct:.1f}}% (equal)**,
**{{portfolio_market_cap_return_pct:.1f}}% (market-cap)**, and
**{{portfolio_risk_adjusted_return_pct:.1f}}% (risk-adjusted)**. The risk-adjusted lens
buys ~{{portfolio_risk_adjusted_uplift_pct:.1f}} points of blended growth over the equal-weight anchor by tilting into high-return/low-risk sectors — but on noisy
ESTIMATE inputs (the Michaud caveat) that edge is exactly what overfits, which is why
**equal-weight remains the honest baseline**.

`corpus_risk_return_frontier()` reports the risk-adjusted portfolio's blended return
({{portfolio_risk_adjusted_return_pct:.1f}}%) against its **capital-weighted composite-risk score of {{portfolio_composite_risk:.2f}}**. Note what this
is and is *not*: the composite risk is a **deterministic quality score** (a blend of
maturity (9−TRL)/8 and provenance confidence), **not a return volatility**. It has no
variance, so the Markowitz diversification formula does **not** apply — splitting
capital across two equally-immature sectors does not reduce maturity risk, and a
"diversified" sqrtΣwᵢ²riskᵢ² bound here would be a category error (a meaningless artifact
of squaring weights, not real risk reduction). The only meaningful aggregation of a
quality score is its capital-weighted average. The *genuine* diversification bracket —
where there is real CAGR variance to diversify — is the Monte-Carlo vs scenario-fan
band in [Aggregate Portfolio Uncertainty](#sec-11-5).

**Concentration.** `market_concentration()` reports a Herfindahl index of **0.14**
(normalized 0.06) — an **effective ~{{market_effective_sectors:.1f}} equal-size sectors** out of 12, with the
largest (sericulture) at a **{{market_largest_share_pct:.0f}}% share**. The 2024 landscape is *diversified*, not
dominated; the concentration the analysis flags is in *growth* ([growth contributions](11_portfolio_and_capital_allocation.md#sec-11-4)), not in
*current market size*.

## 11.3 Sector Attractiveness Composite Score

`sector_attractiveness()` collapses return and risk into a single tunable score ∈
[0,1]: `score = w·normalized_return + (1−w)·(1−risk)`. Return is normalized against a
**fixed reference band** `[0, 35%]`, not the live sample min/max — so a sector's
score is a stable property, not an artifact of which other sectors happen to be in
the set (adding a frontier sector no longer rescales everyone). It ranks **Insect
Feed ({{top_attractiveness_score:.2f}})** and **Edible Insects
({{second_attractiveness_score:.2f}})** at the top — high growth at still-moderate
risk — followed by **Biocontrol ({{attractiveness_scores_by_sector.biocontrol:.2f}})**,
**Infrastructure ({{attractiveness_scores_by_sector.farming_infrastructure:.2f}})**, and
**Managed Pollination ({{attractiveness_scores_by_sector.managed_pollination:.2f}})**.
The lowest scorers are **Sericulture ({{attractiveness_scores_by_sector.sericulture_biomaterials:.2f}})**
and **Insect Pharma ({{attractiveness_scores_by_sector.insect_pharma:.2f}})** — not because growth is absent but because low TRL or low
provenance-confidence drives risk up (Bioluminescent Novelty scores
{{bioluminescent_attractiveness_score:.2f}} on 25% CAGR precisely because its risk is
high). The weight `w` is the dial: set it high to chase growth, low to favour proven
markets.

> **This score is a judgment, not an objective ranking.** It encodes two explicit
> choices — `return_weight` (default 0.5, return vs safety) and `maturity_weight`
> (default 0.5, the maturity-vs-provenance split inside risk) — applied to inputs
> that are themselves mostly ESTIMATE. Different weights reorder the table. It is a
> transparent, tunable heuristic for *triage*, not a derived truth; the weights are
> arguments to the function precisely so the reader can substitute their own.

## 11.4a Ranking Sensitivity Surface

`portfolio_ranking_sensitivity()` varies one configured policy dimension at a time:
the confidence-versus-maturity weighting, the irreducible risk floor, the
concentration cap, and shared-overlap dependence. The rows expose both ranking and
allocation so a changed top sector cannot be mistaken for a large capital shift.
These are deterministic stress points over policy assumptions, not probabilities or
confidence intervals; the values are configured in `data/methodology.yaml`.

{{table:portfolio_sensitivity}}

{{figure:sector_attractiveness}}

## 11.4 Where the Growth Actually Comes From

`growth_contribution()` decomposes the 2024→2035 aggregate expansion into per-sector
dollar growth. It is concentrated: **Insect Feed alone supplies
~{{feed_growth_share_pct:.0f}}%** of total corpus growth, with Structural Pest
Control (~{{structural_growth_share_pct:.0f}}%) and Edible Insects
(~{{insect_food_growth_share_pct:.0f}}%) next — together **~{{top_three_growth_share_pct:.0f}}%**
of the expansion. `aggregate_cagr_sensitivity()` corroborates this from the other
side: a +1-percentage-point CAGR surprise in Insect Feed adds
~${{feed_cagr_sensitivity_busd:.1f}}B to the 2035 aggregate — the largest
single-sector lever, ahead of Sericulture (~${{sericulture_cagr_sensitivity_busd:.1f}}B)
and Structural Pest Control (~${{structural_cagr_sensitivity_busd:.1f}}B). Growth share and sensitivity
together tell you which assumptions the whole-portfolio result actually rides on.

{{figure:growth_waterfall}}

{{figure:aggregate_cagr_sensitivity}}

## 11.5 Aggregate Portfolio Uncertainty

Two complementary corpus-level views bracket the 2035 outcome. The
**scenario fan** (`aggregate_scenario_band()`) sums every sector's deterministic
bear/base/bull band: **~${{scenario_bear_2035_busd:.1f}}B** (bear) ·
**~${{scenario_base_2035_busd:.1f}}B** (base) · **~${{scenario_bull_2035_busd:.1f}}B**
(bull). The
**Monte-Carlo aggregate** (`aggregate_projection_mc()`) samples every sector's CAGR
and sums — its band is *narrower* than the scenario fan because independent sampling
diversifies away correlated shocks (the within-vs-cross independence caveat, [cross-cutting methods](02_methodology_02_engines_testing_analytics_and_invariants.md#sec-02-5),
[methodological limitations](09_risk_and_diligence.md#sec-09-4)). Read the scenario fan as the honest *wide* bracket and the Monte-Carlo P10–P90
as a *diversification scenario*, not a calibrated lower bound; the unknown dependence
structure remains unresolved.

{{figure:aggregate_scenario_fan}}

{{figure:aggregate_mc}}

## 11.6 How to Use the Portfolio Outputs

These weights are a **starting prior**, not a recommendation. The honest workflow:
(1) replace ESTIMATE market/CAGR figures with sourced FACTs ([sector diligence checklist](09_risk_and_diligence.md#sec-09-3)); (2) re-run —
the allocation updates automatically; (3) overlay your own risk tolerance by
tuning `maturity_weight` (the maturity-vs-provenance risk split). Because every
input is configurable, the allocation is a living function of your assumptions, not
a fixed table.

## 11.7 Exit Landscape and Comparables

Allocation is only half the return equation; an investment committee asks equally
hard *how the capital comes back*. The honest picture for EntoTech:

- **The sector is venture- and strategic-funded, not IPO-proven.** No pure-play
  insect-technology company has delivered a large public-market exit. Liquidity to
  date is private rounds and strategic partnership, not listing.
- **The likely exit is strategic acquisition by feed/ag/ingredient majors.** The
  partnership pattern already points the way — ADM is InnovaFeed's industrial
  partner; the natural acquirers of insect-feed scale are the incumbents whose
  fishmeal/soy supply it substitutes.
- **The cautionary comparables are real and recent.** Bolt Threads wound down its
  consumer (Mylo/recombinant-silk) business after years of funding — a direct
  warning for the recombinant-silk thesis ([silk biomaterials](04_sector_deep_dives_02_silk_biomaterials_pharma_vector.md#sec-04-5)). Ÿnsect, long the best-capitalized
  feed player (>$600M raised), entered well-publicized financial distress during the
  2023–24 funding compression. These are **execution and capital-intensity**
  outcomes ([cross-cutting risks](09_risk_and_diligence.md#sec-09-1) biological-scale-up row), not demand failures — which is precisely
  why the model's high-margin, capital-heavy plans (robotic-hive, edible CPG) carry
  negative NPV at their hurdle rates ([business plans](08_business_plans.md#sec-08)).
- **Diligence implication:** underwrite to a strategic-acquisition exit at a
  revenue or capacity multiple, not an IPO, and stress the financing path through a
  multi-year J-curve — the bet is as much *survival to scale* as *market growth*.
