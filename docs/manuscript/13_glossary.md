# 13. Glossary of Provenance, Market, Risk, and Biology Terms

Terms and metrics used throughout this document, with where each is defined or
computed in the framework. Entries are grouped by theme; a non-specialist can read
this section first as an orientation. Related terms mentioned within an entry are
shown in *italics* and are themselves defined in this section.

## Provenance Tags

- **FACT** — a figure bound to a primary, regulatory, peer-reviewed, trade-association,
  or SEC source (or an exact unit conversion). See [provenance](02_methodology_01_modeling_provenance_and_data_files.md#sec-02-1),
  [references and source ledger](99_references.md#sec-99).
- **ESTIMATE** — a domain-knowledge / triangulated assumption. Vendor market-research
  figures are ESTIMATE even when cited, because firms disagree 5–15× and their
  methodologies are unauditable.
- **MODEL** — a value computed by the framework from FACT/ESTIMATE inputs (its
  derivation is named in `data/claim_ledger.yaml`).

## Market-Sizing Terms

- **TAM / SAM / SOM** — Total / Serviceable / Serviceable-Obtainable Addressable
  Market. A nested funnel that narrows from "every dollar the problem represents
  anywhere" (TAM), to "the slice your product and business model could actually serve"
  (SAM), to "the slice you can realistically win in the near term" (SOM, here anchored
  to the 2024 market). The loader enforces TAM ≥ SAM ≥ SOM
  ([market boundaries](07_market_projections_01_reading_aggregate_scenarios_and_tam.md#sec-07-3)).
- **CAGR** — Compound Annual Growth Rate. The single steady percentage that, applied
  every year, takes a market from its start value to its end value:
  `market × (1 + CAGR)^years`. The base projection engine
  ([market projections](07_market_projections.md#sec-07), `cagr_project`). It compounds without limit, which
  makes it the optimistic upper rail of a projection — realistic near-term, overstated
  if extrapolated past saturation (compare *Logistic (Bass-style) adoption*).
- **Logistic (Bass-style) adoption** — a saturating S-curve rising from the 2024
  market toward an adoption ceiling; the bounded alternative to unbounded CAGR
  ([adoption models](07_market_projections_02_uncertainty_logistic_expected_value_and_saturation.md#sec-07-5) and [logistic adoption](07_market_projections_02_uncertainty_logistic_expected_value_and_saturation.md#sec-07-6), `logistic_adoption`).
- **Scenario band (bear/base/bull)** — three trajectories scaling the base CAGR by
  configurable multipliers (×0.5 / ×1.0 / ×1.4).
- **Time-to-TAM-saturation** — the year a sector's *logistic (Bass-style) adoption*
  curve first reaches 90% of its TAM ceiling — a maturity-timing readout, not a growth
  rate. A sector with a steep S-curve saturates early; a flat one may not saturate
  within the search horizon at all (reported as undefined). Computed by
  `time_to_tam_saturation` ([market projections](07_market_projections.md#sec-07)).

## Uncertainty Terms

- **Fermi estimate** — estimating a hard-to-source number by breaking it into a
  product (or sum) of explicit low/mid/high factors you *can* reason about, then
  propagating the uncertainty. Named for physicist Enrico Fermi. The discipline:
  never Fermi-size an effect whose underlying mechanism is itself unproven — that
  manufactures precision the knowledge doesn't support
  ([Fermi estimates](06_fermi_estimation.md#sec-06), [frontier technologies](10_frontier_technologies.md#sec-10)).
- **Monte-Carlo (seeded)** — repeated random sampling (triangular per factor) to
  produce a reproducible distribution; reported as **P10 / P50 / P90** percentiles.
- **Tornado / sensitivity** — ranking factors by the output swing each produces when
  varied low→high with others held at mid.
- **Comonotonic vs independent** — two dependence scenarios used to expose, rather
  than guess, the effect of factor correlation. *Independent* draws assume the factors
  (or sectors) move unrelatedly; *comonotonic* draws move them together off one shared
  quantile. Comonotonicity is a convex-order stress case for sums with fixed marginals,
  not a universal upper bound for every quantile-width statistic. Their ratio is a
  **scenario width ratio** (a computed {{aggregate_correlation_widening}}× at the corpus level,
  `aggregate_correlation_widening`), not a correlation coefficient or calibrated
  interval ([cross-cutting methods](02_methodology_02_engines_testing_analytics_and_invariants.md#sec-02-5), [interpretation of Fermi bands](06_fermi_estimation.md#sec-06-4)).
- **Scenario fan vs Monte-Carlo band** — both contrast projections, but differently. A
  **scenario fan** is a small set of hand-chosen what-if cases (bear/base/bull) built
  by scaling the growth rate; its width measures how much the answer depends on the
  growth assumption, and it is *not* a probability statement. A **Monte-Carlo band** is
  a probabilistic spread (P10–P90) from thousands of random draws — but only valid
  *within the model's assumptions*, so an independence assumption makes it a lower
  bound on true spread ([projection guide](07_market_projections_01_reading_aggregate_scenarios_and_tam.md#sec-07-0)).
- **Right-skew (long upper tail)** — a distribution where the mean sits above the
  median because rare large outcomes pull the average up. Multiplying several positive
  uncertain factors (as a Fermi product does) produces this shape, so a point estimate
  *understates* upside optionality ([feed-protein Monte Carlo](06_fermi_estimation.md#sec-06-3)).

## Capability and Readiness Terms

- **TRL** — Technology Readiness Level, a 1–9 scale: 1 is basic research (an idea or
  observed principle), 9 is mature, routinely-deployed commercial technology. A rough
  proxy for how much technology risk is left. Originated at NASA.
- **DAG** — Directed Acyclic Graph: a network of arrows that never loops back on
  itself. The Tech Tree is a DAG because a capability cannot, directly or indirectly,
  be its own prerequisite ([capability Tech Tree](05_tech_tree.md#sec-05)).
- **Tech Tree** — the capability dependency *DAG*; **critical depth** is its longest
  prerequisite chain (the deepest a product sits below the foundational roots, hence
  the most upstream risk it inherits); **leverage** ranks capabilities by
  sectors-unlocked + *betweenness centrality* ([capability Tech Tree](05_tech_tree.md#sec-05)).
- **Betweenness centrality** — a graph metric counting how often a node lies on the
  shortest path between other nodes. A high score marks a structural bottleneck —
  improvement there propagates furthest. In the Tech Tree, mass-rearing has the
  highest betweenness, the quantitative restatement of the platform thesis
  ([capability leverage](05_tech_tree.md#sec-05-3)).
- **Readiness frontier** — the set of capabilities whose every prerequisite already
  clears a given TRL bar — i.e. what is *unblocked* to advance next.
- **Capability reach** — a capability's count of *transitive descendants* in the Tech
  Tree *DAG*: how many downstream capabilities and sectors it ultimately enables
  (via `networkx.descendants`). A cleaner structural-bottleneck measure than
  *betweenness centrality* on a strict DAG — it counts reachability, not appearances on
  shortest paths. `feedstock_substrate` tops the ranking (reach {{capability_reach_top_score}}), the root the whole
  pipeline depends on (`capability_reach_scores`, [downstream reach](05_tech_tree.md#sec-05-4)).

## Business and Portfolio Terms

- **Gross margin** — the share of each sales dollar left after the direct cost of the
  unit sold: `(price − variable cost) / price`. Higher up the value chain (brand,
  software) it rises; commodity products (feed meal) sit low.
- **Contribution (per unit)** — `price − variable cost`: the dollars each unit throws
  off toward covering fixed costs and profit. A high *percentage* margin on a
  low-price unit can still be a small absolute contribution.
- **Break-even units** — the volume at which contribution covers fixed cost:
  `fixed cost / contribution per unit`.
- **NPV** — Net Present Value: the sum of a venture's future cash flows, each
  discounted back to today by the cost of capital, minus the upfront outlay. Positive
  NPV means the project earns more than its hurdle rate; negative means it destroys
  value at that rate ([business plans](08_business_plans.md#sec-08)).
- **Discount rate / cost of capital** — the annual rate used to translate future
  dollars into present value; a future dollar is worth less than one today, and a
  riskier or later dollar is discounted harder.
- **IRR** — Internal Rate of Return: the discount rate at which a project's NPV is
  exactly zero — its implied annualized return. Computed here by bisection. Its known
  flaw is the optimistic assumption that interim cash is reinvested *at the IRR itself*
  (see *MIRR*).
- **MIRR** — Modified Internal Rate of Return: an IRR variant that assumes interim cash
  is reinvested at the cost of capital rather than at the (often unrealistically high)
  IRR. For strong performers MIRR sits below the headline IRR — the more honest figure
  ([terminal value](08_business_plans.md#sec-08-3)).
- **Experience curve / Wright's law** — the empirical regularity that unit cost falls
  by a fixed fraction (the *learning rate*) for every doubling of *cumulative*
  production: `cost(cum) = cost_0·(cum/cum_0)^log2(1−learning_rate)`. Used to model when
  insect meal reaches price parity with fishmeal as a dated milestone rather than an
  assumed substitution share ([price parity](06_fermi_estimation.md#sec-06-6)).
- **Scenario expected value** — the probability-weighted mean of the bear/base/bull
  endpoints (`Σ p_s·value_s`), distinct from the *modal* base case. For a right-skewed
  scenario set the expected value can exceed the mode ([scenario expected value](07_market_projections_02_uncertainty_logistic_expected_value_and_saturation.md#sec-07-7)).
- **Fermi inverse (`solve_factor_for`)** — running a Fermi model backward: the value a
  single factor must take (others at mid) to hit a target output, e.g. "what
  substitution share justifies the $22.4B headline?" ([Fermi sensitivity](06_fermi_estimation.md#sec-06-2)).
- **Payback period** — undiscounted years to recover the initial outlay, interpolated
  within the crossing year. Simple and intuitive but blind to the time value of money
  and to cash beyond the recovery point.
- **PI (Profitability Index)** — present value of future flows per dollar of initial
  outlay: `1 + NPV / absolute initial outlay`. PI > 1 is equivalent to NPV > 0; useful for ranking
  projects of different sizes ([business plans](08_business_plans.md#sec-08)).
- **Terminal value (Gordon-growth)** — the estimated worth of a business *beyond* the
  explicit forecast window, often a growing perpetuity on the final modeled cash flow.
  Including it is aggressive (it assumes steady-state too early); excluding it is
  conservative (it assumes the business is worthless after the window). The framework
  reports both as a bracket ([terminal value](08_business_plans.md#sec-08-3)).
- **J-curve** — the cash-flow shape of a capital-heavy venture: deep negative early
  (build-out, ramp) before turning up. The depth and length of the dip drive how much
  financing the venture must survive before it clears its cost of capital.
- **Composite risk** — a 0–1 score blending technology immaturity and provenance
  confidence: `w·(9−TRL)/8 + (1−w)·confidence-risk`. Read as a tier, not a precise
  measurement ([risk-return map](11_portfolio_and_capital_allocation.md#sec-11-1)).
- **Sector attractiveness** — a tunable composite `w·normalized-return + (1−w)·(1−risk)`;
  a triage judgment, not an objective ranking ([Sector Attractiveness Composite Score](11_portfolio_and_capital_allocation.md#sec-11-3)).
- **Risk-adjusted (Sharpe-like) allocation** — weighting each sector by return per
  unit of risk. Rewards growth-per-risk, but is an "error-maximizer" on noisy estimated
  inputs (the Michaud critique): it tilts hardest into whichever assumptions are most
  optimistic. Equal-weight is the honest baseline ([capital allocation](11_portfolio_and_capital_allocation.md#sec-11-2)).
- **HHI (Herfindahl–Hirschman Index)** — a concentration measure: `Σ shareᵢ²`, summing
  the squared market shares. Higher means more concentrated. Its inverse is the
  **effective number of equal-size sectors** — a HHI of 0.14 means the landscape
  behaves like ~7 equal sectors, i.e. diversified
  ([capital allocation](11_portfolio_and_capital_allocation.md#sec-11-2)).

## Domain Biology and Regulatory Terms

- **BSF** — Black Soldier Fly (*Hermetia illucens*): the workhorse species of insect
  farming, reared on organic waste and processed into protein meal, lipids (lauric
  acid), chitin, and *frass*.
- **Frass** — insect excrement plus shed exoskeleton and substrate residue; a
  nitrogen-rich co-product of insect rearing sold as fertilizer/soil amendment.
- **PAP** — Processed Animal Protein: the EU regulatory category for animal-derived
  feed proteins. Insect PAP is approved for aquaculture (2017) and poultry/swine
  (2021); ruminant use remains blocked by BSE/TSE ("mad cow") rules
  ([Regulatory Timeline](09_risk_and_diligence.md#sec-09-7)).
- **Novel food** — the EU regulatory status required for foods without a significant
  pre-1997 consumption history, including most edible insects. Approval is
  species-by-species after an EFSA safety assessment ([edible insects](04_sector_deep_dives_01_feed_food_biocontrol_pollination.md#sec-04-2),
  [Regulatory Timeline](09_risk_and_diligence.md#sec-09-7)).
- **SIT (Sterile Insect Technique)** — releasing mass-reared sterilized males to crash
  a pest population by causing failed matings; a shared capability across biocontrol
  and vector control ([biological control](04_sector_deep_dives_01_feed_food_biocontrol_pollination.md#sec-04-3), [vector-control technology](04_sector_deep_dives_02_silk_biomaterials_pharma_vector.md#sec-04-8)).
- **Wolbachia** — a naturally occurring bacterium that, when introduced into
  mosquitoes, blocks transmission of dengue and related viruses or suppresses the
  population; a non-GM vector-control approach ([vector-control technology](04_sector_deep_dives_02_silk_biomaterials_pharma_vector.md#sec-04-8)).
- **Gene drive** — a genetic system engineered to spread a trait through a wild
  population faster than normal inheritance. Powerful for vector suppression but with
  no commercial regulatory framework anywhere yet ([Regulatory Timeline](09_risk_and_diligence.md#sec-09-7)).
- **AMP (Antimicrobial Peptide)** — short antibacterial proteins produced by insect
  immune systems; an early-stage drug-discovery interest given antibiotic resistance
  ([insect-derived pharmaceuticals](04_sector_deep_dives_02_silk_biomaterials_pharma_vector.md#sec-04-7)).
- **MDT (Maggot Debridement Therapy)** — the clinical use of sterile fly larvae to
  clean non-healing wounds; a small approved medical-device market
  ([insect-derived pharmaceuticals](04_sector_deep_dives_02_silk_biomaterials_pharma_vector.md#sec-04-7)).
- **Fibroin** — the structural protein of silk; the biomaterial relevant to biomedical
  and recombinant-silk applications (distinct from silk surgical sutures)
  ([silk biomaterials](04_sector_deep_dives_02_silk_biomaterials_pharma_vector.md#sec-04-5)).
- **Chitin / chitosan** — the structural polymer of insect exoskeletons (chitin) and
  its deacetylated derivative (chitosan), used as a biopolymer and plastic alternative
  ([insect-derived biomaterials](04_sector_deep_dives_02_silk_biomaterials_pharma_vector.md#sec-04-6)).
- **Macrobials vs microbials** — in biological control, *macrobials* are living
  beneficial insects (predators, parasitoids); *microbials* are microbial agents. The
  two are sized as different market scopes and should not be averaged
  ([biological control](04_sector_deep_dives_01_feed_food_biocontrol_pollination.md#sec-04-3)).
- **Phototaxis** — the movement of organisms toward or away from light; the mechanism
  behind proposed light-guidance of moths ([phototactic light-guiding](10_frontier_technologies.md#sec-10-3)).
- **Biomimetic transfer** — the research-stage mapping of an observed biological
  morphology or mechanism (comb geometry, mound ventilation, wing patterning, silk
  nanoconfinement, tissue morphogenesis, tracheal scaling) to an engineering
  capability; carried with a formal bound, evidence keys, minimum linked TRL, and a
  falsification test, and *not* a market claim ([bio-inspired capabilities](05_tech_tree_01_bioinspired_capabilities.md#sec-05-6)).
- **Disclination** — a topological defect in a hexagonal lattice where a cell has five
  or seven neighbours instead of six; 5–7 pairs let a sheet curve, and in social-wasp
  combs they are observed rather than inferred. Distinct from the "5–7-sided
  non-hexagonal cells" wording of Smith et al. 2021; the disclination source is
  Krishna et al. 2022 ([diligence gates](05_tech_tree_01_bioinspired_capabilities.md#sec-05-8), [citation corrections](05_tech_tree_01_bioinspired_capabilities.md#sec-05-9)).
- **Half-angle vs interior angle (rhombic cell)** — the rhombic-cell closure theorem
  gives cos(theta) = 1/sqrt(3) for the **half-angle** theta (~ 54.7°), so cos^2(theta) = 1/3. The rhombus
  **obtuse interior angle** 2theta has cos = −1/3 (~ 109.47°); the **acute interior
  angle** pi − 2theta has cos = +1/3 (~ 70.53°). The half-angle is not the interior angle
  ([formal bounds](05_tech_tree_01_bioinspired_capabilities.md#sec-05-7)).
- **Helfrich bending energy** — the curvature-elastic energy of a thin membrane or
  sheet, `E = integral[kappa/2 (2H − c0)² + kappa_bar K] dA`, with mean curvature H, Gaussian curvature
  K, bending rigidity kappa, and spontaneous curvature c0; the continuum cost of bending
  used when comparing tissue-sheet and membrane deformation models, not a measured
  tissue property ([morphogenesis modeling](10_frontier_technologies_01_synthetic_morphology.md#sec-10-7)).
- **Q10** — the temperature coefficient: the rate of a process at T + 10 °C divided by
  its rate at T. The insect mode is ~2.5 (range 2–3), an empirical ESTIMATE; the Lean
  theorem proves only monotonicity of the power function, not the magnitude
  ([formal bounds](05_tech_tree_01_bioinspired_capabilities.md#sec-05-7)).
- **Tracheal scaling** — the empirical scaling of insect tracheal volume with body
  mass (exponent 1.29) and of tracheal area versus leg-orifice area (M^1.02 vs
  M^0.77) across four beetle species; consistent with an oxygen-delivery constraint
  on size or rearing density, but not a universal oxygen limit
  ([formal bounds](05_tech_tree_01_bioinspired_capabilities.md#sec-05-7), [synthetic morphology](10_frontier_technologies_01_synthetic_morphology.md#sec-10-7)).
