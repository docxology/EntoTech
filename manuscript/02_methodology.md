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

The corpus reports its provenance breakdown. After the 2026-06-04 scholarship and
source-governance pass, **{{provenance_fact_pct}}% of sector metrics are FACT** — deliberately
scoped to *primary/regulatory* sources only (EU novel-food approvals → `insect_food`
TRL; USDA → `managed_pollination` TRL; GM/Wolbachia deployment record →
`vector_control` TRL). **Further primary anchors live outside the sector metrics**:
the Fermi pollination factors are FACT-bound to IPBES 2016; the claim ledger
carries FACT anchors for Gallai 2009, IPBES, USDA almond fees, Alltech feed tonnage,
FAO consumer counts, and filing-anchored pest-control scale; the evidence register
carries {{evidence_records_count}} regulatory, safety, deployment, IPM-practice,
production-scale, clinical, biosafety, and scientific records; and the recalibration ledger revises
{{recalibrated_metric_count}} optimistic seed metrics while holding
{{held_recalibration_count}} reviewed speculative metrics. **Vendor market-research
figures stay ESTIMATE on purpose**
— even when sourced — because the firms disagree 5–15× and their methodologies are
unauditable; a sourced *range* is honest, a sourced *fact* would not be. (Two seed
values that were materially wrong were corrected in the prior sourcing pass:
biomedical fibroin $1.8B→$0.3B; maggot therapy $0.25B→$0.015B.) The document states
this openly rather than dressing triangulated numbers as facts; the provenance
figure below renders the live mix.

![Sector-metric provenance and per-sector confidence](../output/figures/02_provenance.png)

*Figure 2. Caption supplied by registry.*

![Evidence maturity matrix](../output/figures/03_evidence_maturity_matrix.png)

*Figure 3. Caption supplied by registry.*

## 2.1a Evidence register — facts beyond headline numbers

The claim ledger answers a narrow question: *which headline numbers does the paper
use, and where did they come from?* Diligence needs a second layer. Some of the most
important facts are not market sizes at all: a regulator's hazard frame, a
deployment record, a clinical or field trial, or a scientific review that changes how
a risk should be interpreted. Those facts now live in `data/evidence_register.yaml`.

The evidence register is intentionally separate from `sectors.yaml`. A record can
support a diligence gate without changing the current market-size prior. For example,
an EFSA safety statement changes how feedstock risk is underwritten; it does not, by
itself, make the edible-insect market larger. A Wolbachia deployment record supports
technical readiness for vector control; it does not, by itself, create a private
revenue model. The current register contains **{{evidence_records_count}} records**
across official ({{source_type_count_official}}), peer-reviewed
({{source_type_count_peer_reviewed}}), filing ({{source_type_count_filing}}),
program-report ({{source_type_count_program_report}}), and trade-report
({{source_type_count_trade_report}}) sources; the source-freshness audit reports
**{{stale_source_count}} stale records** under the default annual review threshold.
The loader validates sector IDs, Tech-Tree capability IDs, source keys, source URLs,
source types, confidence labels, tags, checked dates, and unknown record fields so
this layer fails closed like the financial corpus. `analysis.evidence_gap_priorities()`
then turns the register into a sector worklist by scoring deficits in record count,
topic breadth, independent source-type diversity, high-confidence support, and
frontier burden; the current highest residual gap is **{{highest_evidence_gap_sector}}**
with score **{{highest_evidence_gap_score}}**. The current worklist has
**{{live_source_gap_count}} live sector gap**, and
**{{field_product_proof_only_gap_count}}** of those live gaps are now field/product
proof rather than missing basic source independence.

Generated evidence register:

{{table:evidence_register}}

## 2.2 The data files

| File | Holds |
| --- | --- |
| `sectors.yaml` | 12 sectors × subsectors: market, CAGR, TRL, players, business models, drivers, risks |
| `tech_tree.yaml` | 27 capability nodes + dependency edges (a DAG) |
| `fermi_models.yaml` | Factor-decomposed Fermi estimates with low/mid/high bands |
| `projections.yaml` | Per-sector TAM/SAM/SOM, logistic-adoption knobs, scenario multipliers |
| `business_plans.yaml` | Archetypal unit-economics + cash-flow series |
| `claim_ledger.yaml` | Every headline number bound to a source + tag |
| `evidence_register.yaml` | General sourced facts for scientific, regulatory, safety, and diligence gates |
| `visualization_scholarship.yaml` | Statistical-graphics sources governing figure disclosure channels |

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
  (1 + NPV divided by the absolute value of the initial outlay), and cumulative
  cash flow.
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

Coverage is held above the project's enforced **≥90% gate**. The exact percentage
belongs to the current `pytest --cov` run output, not to hand-maintained prose.
Beyond the calculation tests, regression tests **bind the
manuscript's headline tables to the engine** — the §3.1 sector table, the §8.1
business-plan table, the exec-summary/conclusion headline prose, and the generated
variables are all asserted against live
corpus output, so a number in the prose cannot silently drift from the code.

## 2.5 Cross-cutting analytical methods (`analysis.py` + extensions)

Beyond the per-object engines, the framework adds portfolio-level methods that
combine sectors and quantify uncertainty:

Figure 4 is the compact contract for this layer. It is generated from
`analysis.method_validation_matrix()`, covers **{{method_validation_figure_count}}
body figures** exactly once across **{{method_validation_lane_count}} tested method
lanes**, and names **{{method_validation_engine_method_count}} engine-method
references**, **{{method_validation_data_input_count}} data-input families**, and
**{{method_validation_test_module_count}} regression-test modules**. That makes the
method map a validation surface, not an illustration.

The visualization standard is likewise operationalized rather than asserted in
style notes. `data/visualization_scholarship.yaml` now validates
**{{statistical_visualization_scholarship_count}} statistical-graphics sources**
across **{{statistical_visualization_channel_count}} disclosure channels** and
**{{statistical_visualization_standard_count}} named visualization standards**
before
`analysis.statistical_visualization_audit()` maps those same
**{{statistical_visualization_audit_lane_count}} method lanes** to magnitude
context, range/distribution disclosure, sensitivity or comparator context,
source/provenance disclosure, and method/test binding. The ledger includes
graphical-perception work [CLEVELAND-MCGILL-1984; HEER-BOSTOCK-2010], layered and
interactive grammars [WICKHAM-GOG-2010; VEGA-LITE-2017; D3-DATA-DOCUMENTS-2011;
BOSTOCK-PROTOVIS-2009; SATYANARAYAN-REACTIVE-VEGA-2016],
encoding-selection and task-alignment criteria [MACKINLAY-APT-1986;
BREHMER-MUNZNER-2013; AMAR-LOW-LEVEL-TASKS-2005; SAKET-TASK-EFFECTIVENESS-2019;
BRUMAR-DECISION-TYPOLOGY-2025],
design-study and
empirical-evaluation methodology [SEDLMAIR-DESIGN-STUDY-2012;
LAM-SEVEN-SCENARIOS-2012; MCKENNA-DESIGN-ACTIVITY-2014;
PLAISANT-INFOVIS-EVAL-2004; SARAIYA-INSIGHT-EVAL-2005;
TORY-HUMAN-FACTORS-2004], scientific-figure
guidelines and statistical-graphics tooling [KELLEHER-WAGENER-2011;
MIDWAY-EFFECTIVE-VIS-2020; WASKOM-SEABORN-2021], the ASA warning that
quantitative claims need context beyond thresholded tests [ASA-PVALUES-2016],
uncertainty-visualization work [HULLMAN-UNCERTAINTY-2019;
KAY-BUS-UNCERTAINTY-2016; CORRELL-ERROR-BARS-2014;
SPIEGELHALTER-FUTURE-2011; CUMMING-FINCH-2005; HULLMAN-HOPS-2015;
FERNANDES-QUANTILE-DOTPLOTS-2018; HULLMAN-IMAGINING-REPLICATIONS-2018;
FRANS-MEASUREMENT-ERROR-2023; KALE-HOPS-TRENDS-2019;
MACEACHREN-UNCERTAINTY-2005; HULLMAN-PURSUIT-ERROR-2019;
HOFMAN-INFERENTIAL-UNCERTAINTY-2020; KIRSCHENBAUM-UNCERTAINTY-2014],
summary-statistic skepticism,
box-plot/distribution summaries, and statistical graphics scholarship
[ANSCOMBE-GRAPHS-1973; MCGILL-BOXPLOTS-1978; GELMAN-UNWIN-2013;
WEISSGERBER-BARLINE-2015; NEWMAN-WITHIN-BAR-2012;
PENTONEY-BERGER-CI-BAR-2016; HOFMANN-LETTER-VALUE-2017;
WEISSGERBER-REVEAL-2019; HINTZE-VIOLIN-1998; HUBERT-ADJUSTED-BOXPLOT-2008;
HYNDMAN-FAN-QUANTILES-1996],
beyond-p-value inference and estimation-graphics
context [WASSERSTEIN-BEYOND-2019; GREENLAND-MISINTERPRETATIONS-2016;
HO-ESTIMATION-2019; COHEN-EARTH-ROUND-1994; GARDNER-ALTMAN-CI-1986;
SULLIVAN-EFFECT-SIZE-2012; BELIA-CI-MISUNDERSTANDING-2005], visual cognition, decision
cognition, and color-accessibility evidence [FRANCONERI-WORKS-2021;
PADILLA-DECISION-2018; KALE-EFFECT-SIZE-DECISIONS-2021;
DIMARA-BIASES-2020; ZACKS-TVERSKY-1999; JAVED-MULTI-TIME-SERIES-2010;
AIGNER-TIME-ORIENTED-2008; HEER-HORIZON-2009;
CRAMERI-COLOUR-2020; HARROWER-COLORBREWER-2003;
SZAFIR-COLOR-DIFFERENCE-2018; BORLAND-RAINBOW-2007;
WARE-COLOR-SEQUENCES-1988; MORELAND-DIVERGING-COLOR-2009;
OLSON-BREWER-COLORVISION-1997; BUJACK-COLORMAPS-2018;
PATTERSON-COGNITION-2014], visual inference,
trend perception, and
aggregation-bias scholarship [BUJA-VISUAL-INFERENCE-2009;
WICKHAM-GRAPHICAL-INFERENCE-2010; MAJUMDER-LINEAR-VIS-INFERENCE-2013;
HOFMANN-GRAPHICAL-TESTS-2012; ROBINSON-VIS-EXPERIMENTS-2025;
ARMSTRONG-MIX-EFFECTS-2014;
CORRELL-REGRESSION-BY-EYE-2017; KIEVIT-SIMPSON-GUIDE-2013;
ALIPOURFARD-TREND-2018; PEARL-SIMPSON-2014; BLYTH-SIMPSON-1972;
ROBERTSON-TREND-ANIMATION-2008; LI-LINEUP-RESIDUALS-2024], correlation, matrix, and heatmap design
[FRIENDLY-CORRGRAMS-2002; WILKINSON-FRIENDLY-HEATMAP-2009;
EISEN-CLUSTER-HEATMAP-1998; ENGLE-CLUSTER-HEATMAP-2017;
GRAFFELMAN-CORRELATION-2023; GU-COMPLEXHEATMAP-2016;
MURDOCH-CHOW-CORRMATRIX-1996; FRIENDLY-KWAN-EFFECTORDER-2003;
BARJOSEPH-LEAFORDER-2001], raw-data, distribution-rich, and bar-chart
perception work [ALLEN-RAINCLOUD-2019; TALBOT-BARCHARTS-2014], empirical
deception and representation-transparency work [PANDEY-DECEPTIVE-VIS-2015],
and nested validation scholarship [MUNZNER-NESTED-2009]. This matters because the manuscript mostly
uses configuration-bound estimates and models, not inferential p-values: the
reader needs ranges, effect magnitudes, comparators, and provenance before a
ranking or allocation is treated as decision-grade.

![Validated methods-to-figure map](../output/figures/04_methods_figure_map.png)

*Figure 4. Caption supplied by registry.*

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
- **Method-validation matrix** (`analysis.method_validation_matrix`) — enumerates
  **{{method_validation_lane_count}} tested method lanes** and covers
  **{{method_validation_figure_count}} body figures** exactly once, with
  **{{method_validation_engine_method_count}} engine-method references**,
  **{{method_validation_data_input_count}} data-input families**, and
  **{{method_validation_test_module_count}} regression-test modules** named in the
  matrix. Figure 4 is therefore not an illustration checklist; it is a rendered
  contract between the analysis methods, visual suite, and tests.
- **Statistical visualization audit** (`analysis.statistical_visualization_audit`)
  — turns visualization scholarship into a tested table. It checks
  **{{statistical_visualization_audit_lane_count}} method lanes**, references
  **{{statistical_visualization_scholarship_count}} statistical-graphics sources**
  in `data/visualization_scholarship.yaml`
  ({{statistical_visualization_peer_reviewed_source_count}} peer-reviewed,
  {{statistical_visualization_official_source_count}} official),
  and confirms **{{statistical_visualization_method_bound_lane_count}} lanes** are
  method/test-bound while **{{statistical_visualization_range_lane_count}} lanes**
  explicitly disclose ranges or distributions.
- **Visualization standard coverage**
  (`analysis.visualization_scholarship_standard_summary()`) — reduces the same
  source ledger to **{{statistical_visualization_standard_count}} standards**.
  **{{statistical_visualization_five_source_standard_count}} standards** now
  have at least five independent visualization-scholarship source records; the
  four-source-floor watchlist count is
  **{{statistical_visualization_four_source_floor_standard_count}}**.
  The strongest currently supported standard is
  **{{statistical_visualization_top_standard}}** with
  **{{statistical_visualization_max_standard_source_count}} sources**, making
  standards depth visible rather than hiding it inside references.
- **Statistical visualization lane strength**
  (`analysis.statistical_visualization_lane_strength()`) — maps the active
  disclosure channels back onto each method lane. It checks
  **{{statistical_visualization_lane_strength_count}} lanes** and shows that lane
  source depth ranges from **{{statistical_visualization_min_lane_source_count}}**
  to **{{statistical_visualization_max_lane_source_count}} sources**, so
  statistically thin disclosure obligations are visible before the manuscript
  asks the reader to trust a decision chart.
- **Disclosure-channel depth**
  (`analysis.visualization_disclosure_channel_summary()`) — reduces the
  statistical-graphics ledger and method-lane audit to
  **{{statistical_visualization_disclosure_channel_depth_count}} disclosure
  channels**. The deepest channel is
  **{{statistical_visualization_deepest_disclosure_channel}}**, and channel source
  depth ranges from **{{statistical_visualization_min_channel_source_count}}** to
  **{{statistical_visualization_max_channel_source_count}} sources**, separating
  citation breadth from how often a channel is used in manuscript figures.
- **Visualization scholarship gap priorities**
  (`analysis.visualization_scholarship_gap_priorities()`) — ranks the same
  standards by residual source and disclosure-channel thinness. It currently
  tracks **{{statistical_visualization_gap_priority_count}} standards**, with
  **{{statistical_visualization_live_gap_standard_count}} live gap standards**
  at the configured thresholds. Top item:
  **{{statistical_visualization_top_gap_standard}}**, score
  **{{statistical_visualization_top_gap_score}}**; when that count is zero,
  Figure 46 becomes a monitoring check rather than a source-acquisition queue.
  This keeps future visualization-scholarship work explicit without letting a
  source pass modify corpus market inputs.

## 2.6 Units and invariants (pinned)

- Market size in **USD millions**; base year **2024**; horizon **2035** (11 years).
- TAM ≥ SAM ≥ SOM, always (enforced at load).
- The Tech Tree is acyclic, and every capability resolves to a real sector.
