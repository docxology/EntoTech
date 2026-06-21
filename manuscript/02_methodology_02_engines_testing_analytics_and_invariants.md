# 2. Methodology: Engines, Testing, Analytics, and Invariants {#sec-02-methodology-engines-testing-analytics}

## 2.3 The calculation engines

- **Sectors** (`sectors.py`) — typed `Sector`/`Subsector` objects; aggregate market.
- **Tech Tree** (`tech_tree.py`) — builds a `networkx` DiGraph, validates it is a
  DAG, computes node depth, transitive prerequisites, roots/leaves, and a
  **readiness frontier** (capabilities whose prerequisites all clear a TRL bar).
- **Fermi** (`fermi.py`) — a `FermiModel` combines factors by product or sum;
  `estimate()` gives a deterministic point, `monte_carlo(seed)` a **reproducible**
  distribution (seeded triangular sampling), `sensitivity()` a tornado ranking.
- **Projections** (`projections.py`) — `cagr_project` (exact compounding),
  `logistic_adoption` (numerically stable S-curve), `tam_sam_som` (enforces
  TAM ≥ SAM ≥ SOM), `scenario_band` (ordered bear/base/bull).
- **Business plans** (`business_plan.py`) — gross margin, contribution,
  break-even units, NPV, IRR (bisection), **payback period** (undiscounted, with
  within-period interpolation), **discounted payback**, **profitability index**
  (`1 + NPV / absolute initial outlay`), and cumulative cash flow.
- **Corpus** (`corpus.py`) — integrates all of the above and validates
  cross-references (every Tech-Tree sector, projection sector, and plan sector
  exists in `sectors.yaml`).

## 2.4 Testing posture

- **No mocks.** Every test uses real numerical examples and real temp files.
- **Hand-computed expectations.** Calculation tests assert against values worked
  out by hand (e.g. a product Fermi point equals the product of its mids; an IRR of
  `[-100, 110]` equals exactly 10%).
- **Method traceability.** The release audit binds
  {{method_validation_lane_count}} tested method lanes across
  {{method_validation_figure_count}} body figures, with
  {{method_validation_test_module_count}} regression-test modules and a generated
  figure manifest as the artifact-level check.
- **Invariants are tested as failures too** — a Tech-Tree cycle raises, a
  `TAM < SAM` raises, a metric missing provenance raises.
- **Reproducibility.** Monte-Carlo runs are seeded; the same seed yields identical
  percentiles.

Coverage is held above the project's enforced **≥90% gate** for `src/entotech/`.
Beyond the calculation tests, regression tests **bind the
manuscript's headline tables to the engine** — the §3.1 sector table, the §8.1
business-plan table, the exec-summary/conclusion headline prose, and the generated
variables are all asserted against live
corpus output, so a number in the prose cannot silently drift from the code.

## 2.5 Cross-cutting analytical methods (`analysis.py` + extensions)

Beyond the per-object engines, the framework adds portfolio-level methods that
combine sectors and quantify uncertainty:

| Decision question | Method | What to read |
| --- | --- | --- |
| Are the inputs sourced, estimated, or modeled? | `provenance_breakdown()` + fail-closed `Metric` parsing | §2.1, Fig 18 |
| Which capabilities are bottlenecks? | Tech-tree leverage + capability reach | §5, Figs 12 and 31 |
| Which assumptions drive hard-to-source figures? | Fermi tornado + independent/comonotonic bands | §6, Figs 4, 5, 17 |
| Where does the market hit finite ceilings? | CAGR-vs-logistic, aggregate-vs-TAM, time-to-saturation | §7, Figs 15, 23, 30 |
| Which sectors are attractive under explicit weights? | Risk/return, attractiveness, allocation policies | §11, Figs 13, 16, 21 |
| Which growth assumptions move the whole corpus? | Growth contribution + aggregate CAGR sensitivity | §11.4, Figs 22 and 32 |

- **Tech-Tree leverage** (`tech_tree.leverage_scores`) — ranks every capability by
  *sectors unlocked* (transitive reach via `sectors_unlocked`), *downstream
  dependents*, and *betweenness centrality*. This replaces the hand-wave "mass
  rearing is high-leverage" with a computed ranking (see [§5](05_tech_tree.md)).
- **Composite risk scoring** (`analysis.sector_risk_return`) — risk ∈ [0,1] =
  `maturity_weight`·maturity-risk + (1−w)·confidence-risk, where maturity-risk =
  (9−TRL)/8 and confidence-risk maps the metric's provenance confidence
  (high→0, medium→0.33, low→0.66, speculative→1.0). Return = CAGR.
- **Capital allocation** (`analysis.portfolio_allocation`) — `risk_adjusted`
  (weight ∝ return/risk, Sharpe-like), `equal`, or `market_cap` weighting; weights
  sum to 1. Plus `corpus_risk_return_frontier` for the portfolio-level expected
  return and risk.
- **Aggregate Monte-Carlo** (`analysis.aggregate_projection_mc`) — samples every
  sector's CAGR from its scenario band each draw and sums the 2035 projection,
  surfacing corpus-level uncertainty the single-point roll-up hides. Reproducible.
- **Projection-model comparison** (`analysis.cagr_vs_logistic`) — brackets each
  sector between unbounded CAGR compounding and a saturating logistic S-curve.
- **Sector attractiveness** (`analysis.sector_attractiveness`) — a single tunable
  composite score ∈ [0,1], `w·normalized_return + (1−w)·(1−risk)`, ranking sectors
  by balanced growth-vs-safety (see [§11.3](11_portfolio_and_capital_allocation.md)).
- **Growth decomposition** (`analysis.growth_contribution`) — each sector's dollar
  growth 2024→horizon and its *share* of total corpus growth; the input to the
  growth waterfall, answering "where does the expansion come from?"
- **Aggregate sensitivity** (`analysis.aggregate_cagr_sensitivity`) — a corpus-level
  tornado: how much a +1-pt CAGR shock in each sector moves the 2035 aggregate,
  exposing which single assumptions the whole-portfolio result rides on.
- **Aggregate scenario band** (`analysis.aggregate_scenario_band`) — the
  deterministic sum of every sector's bear/base/bull band; the honest *wide*
  companion to the diversification-narrowed Monte-Carlo aggregate.
- **Uncertainty bracketing** (`fermi.monte_carlo_comonotonic`) — *bounds* (does not
  resolve) the independence caveat: a perfectly-correlated (comonotonic) draw, where
  one shared quantile drives every factor, brackets the independent band. Because
  every Fermi factor here enters a product of positive quantities and moves the
  output the same direction, comonotonicity is the upper-variance bound and
  independence the lower; the true band lies between, its exact width unknown.
  Asserting a single width would be false precision.

## 2.6 Units and invariants (pinned)

- Market size in **USD millions**; base year **2024**; horizon **2035** (11 years).
- TAM ≥ SAM ≥ SOM, always (enforced at load).
- The Tech Tree is acyclic, and every capability resolves to a real sector.
