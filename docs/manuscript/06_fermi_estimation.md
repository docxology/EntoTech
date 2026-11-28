# 6. Fermi Estimates, Monte Carlo Bands, and Price-Parity Assumptions

**Bottom line:** when a number can't be looked up, build it from parts you *can*
reason about, show every part, and let the reader see which one assumption the whole
answer hinges on.

Where a headline number is hard to source directly, the framework **decomposes it
into drivers**, each an explicit low/mid/high assumption, and propagates the
uncertainty. This is the opposite of asserting a point figure. Named for the
physicist Enrico Fermi — famous for estimating hard quantities (how many piano tuners
work in Chicago?) by breaking them into a chain of guessable factors — the method
trades a single unknowable number for several smaller ones you can defend
individually. The payoff is transparency: instead of "the market is $22B, trust us,"
the reader sees the three factors that multiply to $22B and can challenge any one of
them.

## 6.1 Fermi Models and Factor Assumptions

| Model | Decomposition | Point (mid) | P10 – P90 |
| --- | --- | ---: | --- |
| **Addressable insect-feed protein revenue** | feed protein (Mt) × substitution share × price (USD/t) | **$22.4B** | $13.9B – $45.2B |
| Edible-insect addressable market | consumers (M) × adoption × annual spend | $1.8B | $1.2B – $4.9B |
| Single BSF farm revenue | substrate (kt) × bioconversion (fresh) × dry-matter × protein fraction (dry) × price | $4M | $3M – $8M |
| Managed-pollination fee-addressable value | dependence value × at-risk deficit × fee-capture rate | $2.4B | $1.2B – $4.3B |

All outputs are **MODEL**-tagged; the input factors are ESTIMATE (the managed-
pollination model's dependence factor is FACT-anchored to the IPBES band). Bands
come from a seeded Monte-Carlo (triangular sampling per factor), so results are
reproducible.

**The feed-protein decomposition, factor by factor** (so the headline can be
challenged, not just read):

| Factor | Low | Mid | High | Basis |
| --- | ---: | ---: | ---: | --- |
| Global feed protein (Mt/yr) | 250 | 320 | 400 | Alltech {{global_compound_feed_2024_bt}} Bt compound feed in 2024 × ~18–29% protein share [ALLTECH-FEED-2025]; base is all compound feed — the substitution share is *net* of the BSE/TSE-blocked ruminant fraction (see the [regulatory timeline](09_risk_and_diligence.md#sec-09-7)) |
| Insect-meal substitution share | 0.5% | 2% | 5% | adoption assumption (the binding variable, [Fermi sensitivity](06_fermi_estimation.md#sec-06-2)); realistically aqua/poultry/swine/pet + fishmeal displacement |
| Insect-meal price (USD/t) | 2,000 | 3,500 | 5,000 | BSFLM diet/ROI band, not a public spot index: favorable around $2.00/kg and partially cost-competitive up to $3.50/kg, with modeled producer costs still above fishmeal parity [MDPI-BSFLM-SHRIMP-2023][RETHINK-BSFL-COSTS-2024] |

Point = 320 Mt × 2% × $3,500/t = **$22.4B** (geometric product of mids). *Cross-check:*
the 2% mid implies ~6.4 Mt of insect meal — well above current trajectories (~0.5 Mt/yr
by 2030 on most forecasts) and approaching total global fishmeal (~5.6 Mt/yr,
[IFFO-FISHMEAL]), so the upper bands encode a multi-decade displacement ceiling, not a
near-term volume. The price band is a parity-stress input, not an observed commodity
series: the source pass found diet economics and modeled costs, not a clean public
defatted-meal index. The other three models read the same way: the **edible-insect**
market = addressable consumers (200–900 M) × active-buyer adoption (2–15%) × annual
spend ($30–120) → $1.8B mid; the **single BSF farm** = substrate throughput ×
bioconversion (fresh larval mass) × larval dry-matter fraction (~35%, since BSF larvae
are ~65% moisture) × protein fraction (dry basis) × meal price → a ~$4M-revenue
facility (an earlier version omitted the fresh→dry moisture step and overstated this
~3×); the **managed-pollination** fee value makes the
two conversions the old single "share" hid *explicit* — IPBES pollinator-*dependence*
value ($235–577B, the gross output of pollinator-reliant crops, **not** a revenue
pool) × the fraction genuinely at risk without pollinators (the 5–40% pollination
deficit) × the fee captured as a share of that protected value (1–5%) → **$2.4B**
mid. That value triangulates *independently* to the observed ~$2.5B managed-services
market ([managed pollination](04_sector_deep_dives_01_feed_food_biocontrol_pollination.md#sec-04-4)) — a consistency check on the decomposition (two independent estimates
agreeing is corroboration, not proof — see [interpretation of Fermi bands](06_fermi_estimation.md#sec-06-4)), where the old $4.8B (dependence ×
a single bundled "share") overshot the real market ~2×. Every band is editable in
`fermi_models.yaml`.

## 6.2 Sensitivity: What Actually Moves the Answer

The tornado chart ranks each factor by the output swing it produces when varied
low→high with the others held at mid. For the feed-protein model, the
**substitution share** dominates — i.e. the binding uncertainty is *behavioral/
regulatory adoption*, not price or total feed volume. That is the variable a
diligence process should spend its evidence budget on.

The engine also runs the Fermi *backward*: `FermiModel.solve_factor_for(factor, target)`
answers the diligence question "what would this driver have to be to justify a given
headline?" — solving for the substitution share that yields the $22.4B point returns
the 2% mid (and 4% would double it). It turns any headline into a falsifiable claim
about its most-binding input.

{{figure:fermi_tornado}}

## 6.3 Monte Carlo Distribution for Feed-Protein Displacement

The Monte-Carlo distribution makes the asymmetry visible: the feed-protein estimate
is right-skewed (a long upper tail from the multiplicative combination), so the
**mean exceeds the median** and point estimates understate upside optionality.

{{figure:fermi_distribution}}

## 6.4 What the Fermi Bands Do and Do Not Mean

The Monte-Carlo intervals are **conditional on the assumed factor independence and
on the low/mid/high bands themselves — both of which are estimates.** Real sector
variables are correlated (a regulatory shock moves substitution share *and* price
together), so independent triangular draws will generally mis-state the true band's
width and shape. Read the P10–P90 range as *"the uncertainty implied by these
assumptions,"* not as a calibrated confidence interval. A value-level FACT-swap of
the point inputs does **not** validate the ranges or the independence structure;
those remain modeling assumptions until separately grounded.

To make this concrete rather than a disclaimer, the engine computes **two dependence
scenarios**: the independent band (`monte_carlo`) and the perfectly-correlated
**comonotonic** band (`monte_carlo_comonotonic`, where one shared quantile drives
every factor). Comonotonicity is a convex-order stress case for sums with fixed
marginals, not a universal upper bound for every quantile-width statistic. For the
feed-protein model the independent P10–P90 is ~$13.9B–$45.2B while the comonotonic is
~$10.0B–$60.4B (the comonotonic *median* also sits ~3% higher — perfect correlation
removes the averaging that depresses the independent median); reporting the pair
makes the dependence assumption visible without inventing one width.

{{figure:fermi_correlation_bands}}

## 6.5 How to Tune Fermi Assumptions

Every factor band lives in `fermi_models.yaml`. To test a thesis — *"what if
substitution reaches 5%?"* — edit the `high` value and re-run; the point, the
distribution, and the tornado all update. Adding a new Fermi model is a YAML entry,
not a code change.

## 6.6 Price Parity as an Experience-Curve View

The feed thesis ultimately rests on one question the substitution share only encodes
*implicitly*: **can insect meal reach price parity with the incumbent it displaces?**
`learning_curve.py` models this *mechanistically* via **Wright's law** — unit cost
falls by a fixed **learning rate** for every doubling of cumulative production,
`cost(cum) = cost_0·(cum/cum_0)^log2(1−learning_rate)`. Anchored at an illustrative
cost base (~$2,200/t) against the fishmeal benchmark (~$1,500/t, [IFFO-FISHMEAL])
and checked against Rethink's modeled producer-cost gap [RETHINK-BSFL-COSTS-2024],
insect meal needs ~{{feed_parity_doublings}} cumulative-volume doublings at a 15% learning rate to reach
parity — which, on the sector's own volume-growth trajectory, arrives **~{{feed_parity_year}}**
(falling toward ~${{feed_horizon_unit_cost_usd_per_t:,.0f}}/t by {{horizon_year}}). This is a *dated, falsifiable* answer, not an
assumed share: tune the learning rate, the starting cost, or the volume trajectory in
`learning_curves.yaml` and the parity year moves. The caveat is the same honesty
posture as everywhere else — the inputs are ESTIMATE/speculative, so read the parity
year as "when parity arrives *if* a 15% learning rate holds," not a forecast.

{{figure:experience_curve}}
