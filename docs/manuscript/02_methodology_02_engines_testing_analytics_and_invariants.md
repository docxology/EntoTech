## Calculation Engines, Testing, Analytics, and Invariants {#sec-02-methodology-engines-testing-analytics}

### 2.3 Calculation Engines

- **Sectors** (`sectors.py`) — typed `Sector`/`Subsector` objects; aggregate market.
- **Tech Tree** (`tech_tree.py`) — builds a `networkx` DiGraph, validates it is a
  DAG, computes node depth, transitive prerequisites, roots/leaves, and a
  **readiness frontier** (capabilities whose prerequisites all clear a TRL bar).
- **Fermi** (`fermi.py`) — a `FermiModel` combines factors by product or sum;
  `estimate()` gives a deterministic point, `monte_carlo(seed)` a **reproducible**
  distribution (seeded triangular sampling), `sensitivity()` a tornado ranking.
  The default draw count is configured in `data/methodology.yaml`; Latin-hypercube
  sampling is available as an explicit variance-reduction alternative.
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

### 2.4 Testing Posture

- **Real-input tests.** Every test uses real numerical examples, real YAML, and real temp files.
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
  percentiles. The default iid run uses `{{monte_carlo_sample_size}}` draws,
  split into `{{monte_carlo_diagnostic_batch_count}}` batches for a finite-draw
  audit; P10/P50/P90 use the declared `{{monte_carlo_quantile_method}}` quantile
  convention.
  precision audit. The aggregate mean's relative MCSE is
  `{{monte_carlo_relative_mcse_pct}}%`, its `{{simulation_confidence_level_pct}}%`
  MC-error interval is `${{monte_carlo_error_interval_low_busd:.2f}}B`–
  `${{monte_carlo_error_interval_high_busd:.2f}}B`, and the maximum split-batch
  quantile spread is `{{monte_carlo_max_relative_quantile_spread_pct}}%`.
  These are numerical error diagnostics, not narrower claims about the market priors.

Coverage is held above the project's enforced **≥90% gate** for `src/entotech/`.
Beyond the calculation tests, regression tests **bind the
manuscript's headline tables to the engine** — the [market-size table](03_sector_landscape.md#sec-03-1) sector table, the [business-plan summary](08_business_plans.md#sec-08-1)
business-plan table, the exec-summary/conclusion headline prose, and the generated
variables are all asserted against live
corpus output, so a number in the prose cannot silently drift from the code.

**Reproducibility package.** The complete package — YAML corpus, calculation
engine, tests, figure builders, and manuscript builder — is public at
[github.com/docxology/EntoTech](https://github.com/docxology/EntoTech). The
v0.1.0 archival release is the Zenodo record at DOI
[10.5281/zenodo.25130683](https://doi.org/10.5281/zenodo.25130683); the exact
source commit, PDF checksum, page count, and tool versions for each packaged
build are recorded in `release/manifest.json` in the repository.

### 2.5 Cross-Cutting Analytical Methods (`analysis.py` + extensions)

Beyond the per-object engines, the framework adds portfolio-level methods that
combine sectors and quantify uncertainty:

| Decision question | Method | What to read |
| --- | --- | --- |
| Are the inputs sourced, estimated, or modeled? | `provenance_breakdown()` + fail-closed `Metric` parsing | [provenance](02_methodology_01_modeling_provenance_and_data_files.md#sec-02-1), Fig 18 |
| Which capabilities are bottlenecks? | Tech-tree leverage + capability reach | [capability Tech Tree](05_tech_tree.md#sec-05), Figs 12 and 31 |
| Which assumptions drive hard-to-source figures? | Fermi tornado + independent/comonotonic bands | [Fermi estimates](06_fermi_estimation.md#sec-06), Figs 4, 5, 17 |
| Where does the market hit finite ceilings? | CAGR-vs-logistic, aggregate-vs-TAM, time-to-saturation | [market projections](07_market_projections.md#sec-07), Figs 15, 23, 30 |
| Which sectors are attractive under explicit weights? | Risk/return, attractiveness, allocation policies | [portfolio and capital allocation](11_portfolio_and_capital_allocation.md#sec-11), Figs 13, 16, 21 |
| Which growth assumptions move the whole corpus? | Growth contribution + aggregate CAGR sensitivity | [growth contributions](11_portfolio_and_capital_allocation.md#sec-11-4), Figs 22 and 32 |
| Are the displayed Monte Carlo summaries numerically stable? | MCSE + split-batch quantile stability | Fig 33 |
| Where is evidence stale or weak enough to change diligence priority? | Evidence freshness, source-rank, confidence-rank, and gate-topic audit | Fig 34 |

- **Tech-Tree leverage** (`tech_tree.leverage_scores`) — ranks every capability by
  *sectors unlocked* (transitive reach via `sectors_unlocked`), *downstream
  dependents*, and *betweenness centrality*. This replaces the hand-wave "mass
  rearing is high-leverage" with a computed ranking (see [capability Tech Tree](05_tech_tree.md#sec-05)).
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
  by balanced growth-vs-safety (see [Sector Attractiveness Composite Score](11_portfolio_and_capital_allocation.md#sec-11-3)).
- **Growth decomposition** (`analysis.growth_contribution`) — each sector's dollar
  growth 2024→horizon and its *share* of total corpus growth; the input to the
  growth waterfall, answering "where does the expansion come from?"
- **Aggregate sensitivity** (`analysis.aggregate_cagr_sensitivity`) — a corpus-level
  tornado: how much a +1-pt CAGR shock in each sector moves the 2035 aggregate,
  exposing which single assumptions the whole-portfolio result rides on.
- **Aggregate scenario band** (`analysis.aggregate_scenario_band`) — the
  deterministic sum of every sector's bear/base/bull band; the honest *wide*
  companion to the diversification-narrowed Monte-Carlo aggregate.
- **Dependence stress scenarios** (`fermi.monte_carlo_comonotonic`) — contrast (does not
  resolve) the independence caveat: a perfectly-correlated (comonotonic) draw, where
  one shared quantile drives every factor, provides a positive-dependence stress case.
  Comonotonicity is a convex-order upper bound for sums with fixed marginals, but that
  ordering does not imply that every P10–P90 width is bounded by it. Asserting a single
  dependence width would be false precision.

### 2.6 Pinned Units and Invariants

- Market size in **USD millions**; base year **{{base_year}}**; horizon **{{horizon_year}}**
  ({{horizon_years}} years), all configured in `data/methodology.yaml`.
- TAM ≥ SAM ≥ SOM, always (enforced at load).
- The Tech Tree is acyclic, and every capability resolves to a real sector.
