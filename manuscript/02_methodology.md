# 2. Methodology — A Configurable, Tested Analysis Engine

**Bottom line:** the numbers in this document are outputs of a tested machine, not
hand-typed assertions — every assumption is a labeled, editable input, and "the tests
pass" proves the math is correct, not that the assumptions are true.

The framework follows one rule: **data and assumptions are configuration, never
code.** Every quantitative input lives in `data/*.yaml`; the Python modules in
`src/entotech/` contain only calculations. This makes the whole analysis a tunable
spreadsheet-as-code.

## 2.0 The modeling philosophy, in plain terms

Four ideas govern everything below, and they are worth stating before the mechanics.

**Configuration, not code.** A reader should never have to trust that a number was
typed correctly into a paragraph. Every assumption — a market size, a growth rate, a
Fermi factor — lives in a data file with a label, separate from the calculations that
consume it. Change one CAGR and every projection, figure, and table that depends on
it updates together, consistently. Nothing is hard-coded into prose; the prose
*reports* what the engine computed.

**Provenance over polish.** It is more useful to know that a number is a guess than
to have a confident-sounding wrong number. So every input wears its confidence on its
sleeve (FACT / ESTIMATE / MODEL), and the loader *refuses to run* if any number is
missing its provenance. A messy-but-honest map of what we know beats a clean map that
hides its own uncertainty.

**Brackets, not false precision.** Where the honest answer is a range, the framework
reports a range — and where two modeling choices give different answers (compounding
vs. saturation, independent vs. correlated factors), it computes *both* and lets the
reader place the truth between them. A single invented number with three decimal
places would be more precise than the underlying knowledge justifies. Bracketing is
the discipline of not claiming to know what you don't.

**"Tested" is not "true."** This is the most important caveat in the document. The
test suite proves the engine *computes what it was told to compute* — that the IRR
math is right, that a Tech-Tree cycle is rejected, that a TAM below its SAM raises an
error. It says nothing about whether the seed assumptions reflect reality. A green
test suite and a sourced citation are different guarantees: the first means the
arithmetic is sound, the second means a reference supports an input. Neither means the
forecast will come true. Read the framework as correct *machinery* fed
still-improving *inputs*.

## 2.1 Provenance — the honesty spine

Every numeric input is a **Metric**: a `value` plus mandatory provenance
(`source`, `confidence`, `tag`). The loader (`provenance.parse_metric`) is
**fail-closed** — a number missing any provenance field raises. Tags:

- **FACT** — externally sourced figure (peer-reviewed, government, trade, or filing).
- **ESTIMATE** — domain-knowledge / triangulated assumption.
- **MODEL** — computed by the framework from FACT/ESTIMATE inputs.

The corpus reports its provenance breakdown. After the 2026-05-29 scholarship-
grounding pass, **~3% of sector metrics are FACT** (up from 0%) — deliberately
scoped to *primary/regulatory* sources only (EU novel-food approvals → `insect_food`
TRL; USDA → `managed_pollination` TRL; GM/Wolbachia deployment record →
`vector_control` TRL). **Further primary anchors live outside the sector metrics**:
the Fermi pollination factors are FACT-bound to IPBES 2016, and the claim ledger
carries FACT anchors for Gallai 2009, IPBES, USDA almond fees, Alltech feed tonnage,
and FAO consumer counts. **Vendor market-research figures stay ESTIMATE on purpose**
— even when sourced — because the firms disagree 5–15× and their methodologies are
unauditable; a sourced *range* is honest, a sourced *fact* would not be. (Two seed
values that were materially wrong were corrected this pass: biomedical fibroin
$1.8B→$0.3B; maggot therapy $0.25B→$0.015B.) The document states this openly rather
than dressing triangulated numbers as facts; the provenance figure below renders
the live mix.

![Sector-metric provenance and per-sector confidence](../output/figures/18_provenance.png)

*Figure 18. Sector-metric provenance breakdown and per-sector confidence mix (the
3.3% FACT share is computed over the 90 sector market/CAGR/TRL metrics; Fermi,
business-plan, and claim-ledger FACT anchors are counted separately).*

## 2.2 The data files

| File | Holds |
| --- | --- |
| `sectors.yaml` | 12 sectors × subsectors: market, CAGR, TRL, players, business models, drivers, risks |
| `tech_tree.yaml` | 27 capability nodes + dependency edges (a DAG) |
| `fermi_models.yaml` | Factor-decomposed Fermi estimates with low/mid/high bands |
| `projections.yaml` | Per-sector TAM/SAM/SOM, logistic-adoption knobs, scenario multipliers |
| `business_plans.yaml` | Archetypal unit-economics + cash-flow series |
| `claim_ledger.yaml` | Every headline number bound to a source + tag |

A single validated loader (`config.load_yaml`) rejects unknown top-level keys
**loudly** — a typo'd key never silently drops an assumption.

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
  (1 + NPV/|outlay|), and cumulative cash flow.
- **Corpus** (`corpus.py`) — integrates all of the above and validates
  cross-references (every Tech-Tree sector, projection sector, and plan sector
  exists in `sectors.yaml`).

## 2.4 Testing posture

- **No mocks.** Every test uses real numerical examples and real temp files.
- **Hand-computed expectations.** Calculation tests assert against values worked
  out by hand (e.g. a product Fermi point equals the product of its mids; an IRR of
  `[-100, 110]` equals exactly 10%).
- **Invariants are tested as failures too** — a Tech-Tree cycle raises, a
  `TAM < SAM` raises, a metric missing provenance raises.
- **Reproducibility.** Monte-Carlo runs are seeded; the same seed yields identical
  percentiles.

Coverage is held above the project's enforced **≥90% gate** (currently ~99% of
`src/entotech/`). Beyond the calculation tests, regression tests **bind the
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
