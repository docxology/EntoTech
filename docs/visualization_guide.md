# Visualization Guide

EntoTech figures are part of the argument, not decorative output. Each visual must
answer one decision question, be generated from the corpus or registry, expose the
evidence posture, and survive both HTML and PDF rendering.

## Current figure contract

- `src/entotech/figures.py` owns the canonical `FIGURE_ENTRIES` registry and the
  cover-only `COVER_FIGURE_ENTRY`.
- Every registry row carries a stable number, slug, caption, alt text, manuscript
  section, visual role, and renderer key.
- `FIGURE_CAPTIONS` is a compatibility view derived from `FIGURE_ENTRIES`; new code
  should prefer the richer registry.
- `scripts/render_figures.py` renders the cover graphical abstract plus the complete
  46 figures registry to `output/figures/` and removes stale numbered PNGs that are
  no longer expected. Each PNG is stamped with the shared visible provenance footer
  and PNG metadata.
- `scripts/generate_manuscript_variables.py` writes
  `manuscript/_generated/list_of_figures.md`; the generated List of Figures includes
  each figure's section and role so readers can navigate the visual argument.
- `scripts/build_manuscript.py` inserts the generated cover page, embeds
  `00_graphical_abstract.png`, replaces placeholder captions with the complete
  registry captions, and strips image alt text before pandoc so the manuscript has
  one caption source.

## Figure roles

| Role | Reader question |
| --- | --- |
| `executive_synthesis` | What is the decision before the reader enters the details? |
| `provenance` | Which evidence is sourced, estimated, or model-derived? |
| `source_governance` | Which source gaps, source types, and review recency issues remain live? |
| `method_map` | Which tested engine methods answer each manuscript question, and which figures/tests carry them? |
| `landscape` | What is large, growing, mature, or frontier today? |
| `capability` | Which upstream capabilities gate downstream optionality? |
| `uncertainty` | Which assumptions drive the range of plausible outcomes? |
| `projection` | How do markets evolve under CAGR, logistic, TAM, and scenario assumptions? |
| `venture` | Which business plans survive NPV, IRR, payback, and terminal-value tests? |
| `frontier` | Which speculative opportunities are low-TRL experiments rather than markets? |
| `portfolio` | How do risk, return, sensitivity, and allocation interact? |
| `visual_qa` | Does the figure suite cover the manuscript argument coherently? |

## Statistical Visualization Standard

The suite follows a source-backed statistical-graphics contract, not only house
style. The operative references are loaded from
`data/visualization_scholarship.yaml`, where each source declares its reference
key, source type, checked date, standards, disclosure channels, contribution, and
paper use. The current ledger includes graphical-perception experiments
(`CLEVELAND-MCGILL-1984`, `HEER-BOSTOCK-2010`, `MACKINLAY-APT-1986`,
`FRANCONERI-WORKS-2021`), grammar-of-graphics and data-bound rendering sources
(`WICKHAM-GOG-2010`, `VEGA-LITE-2017`, `D3-DATA-DOCUMENTS-2011`,
`BOSTOCK-PROTOVIS-2009`, `SATYANARAYAN-REACTIVE-VEGA-2016`),
design-study, evaluation, and task-typology sources
(`SEDLMAIR-DESIGN-STUDY-2012`, `LAM-SEVEN-SCENARIOS-2012`,
`BREHMER-MUNZNER-2013`, `AMAR-LOW-LEVEL-TASKS-2005`,
`MCKENNA-DESIGN-ACTIVITY-2014`, `PLAISANT-INFOVIS-EVAL-2004`,
`SARAIYA-INSIGHT-EVAL-2005`, `SAKET-TASK-EFFECTIVENESS-2019`,
`TORY-HUMAN-FACTORS-2004`, `BRUMAR-DECISION-TYPOLOGY-2025`),
scientific-figure guidance and statistical-graphics
tooling (`KELLEHER-WAGENER-2011`, `MIDWAY-EFFECTIVE-VIS-2020`,
`WASKOM-SEABORN-2021`),
statistical-context guidance (`ASA-PVALUES-2016`, `WASSERSTEIN-BEYOND-2019`,
`GREENLAND-MISINTERPRETATIONS-2016`, `HO-ESTIMATION-2019`,
`COHEN-EARTH-ROUND-1994`, `GARDNER-ALTMAN-CI-1986`,
`SULLIVAN-EFFECT-SIZE-2012`, `BELIA-CI-MISUNDERSTANDING-2005`),
uncertainty-visualization sources
(`HULLMAN-UNCERTAINTY-2019`, `KAY-BUS-UNCERTAINTY-2016`,
`CORRELL-ERROR-BARS-2014`, `SPIEGELHALTER-FUTURE-2011`, `CUMMING-FINCH-2005`,
`HULLMAN-HOPS-2015`, `FERNANDES-QUANTILE-DOTPLOTS-2018`,
`HULLMAN-IMAGINING-REPLICATIONS-2018`, `FRANS-MEASUREMENT-ERROR-2023`,
`KALE-HOPS-TRENDS-2019`, `MACEACHREN-UNCERTAINTY-2005`,
`HULLMAN-PURSUIT-ERROR-2019`, `HOFMAN-INFERENTIAL-UNCERTAINTY-2020`,
`KIRSCHENBAUM-UNCERTAINTY-2014`),
summary-statistic and distribution-summary guidance (`ANSCOMBE-GRAPHS-1973`,
`MCGILL-BOXPLOTS-1978`, `GELMAN-UNWIN-2013`, `WEISSGERBER-BARLINE-2015`,
`NEWMAN-WITHIN-BAR-2012`, `PENTONEY-BERGER-CI-BAR-2016`,
`HOFMANN-LETTER-VALUE-2017`, `WEISSGERBER-REVEAL-2019`,
`HINTZE-VIOLIN-1998`, `HUBERT-ADJUSTED-BOXPLOT-2008`,
`HYNDMAN-FAN-QUANTILES-1996`),
decision-cognition and color-accessibility guidance (`PADILLA-DECISION-2018`,
`KALE-EFFECT-SIZE-DECISIONS-2021`, `DIMARA-BIASES-2020`,
`ZACKS-TVERSKY-1999`, `JAVED-MULTI-TIME-SERIES-2010`,
`AIGNER-TIME-ORIENTED-2008`,
`CRAMERI-COLOUR-2020`, `HARROWER-COLORBREWER-2003`,
`SZAFIR-COLOR-DIFFERENCE-2018`, `BORLAND-RAINBOW-2007`,
`WARE-COLOR-SEQUENCES-1988`, `HEER-HORIZON-2009`,
`MORELAND-DIVERGING-COLOR-2009`, `OLSON-BREWER-COLORVISION-1997`,
`BUJACK-COLORMAPS-2018`, `PATTERSON-COGNITION-2014`),
visual-inference, trend, and aggregation-bias
sources (`BUJA-VISUAL-INFERENCE-2009`, `WICKHAM-GRAPHICAL-INFERENCE-2010`,
`MAJUMDER-LINEAR-VIS-INFERENCE-2013`, `HOFMANN-GRAPHICAL-TESTS-2012`,
`ROBINSON-VIS-EXPERIMENTS-2025`, `ARMSTRONG-MIX-EFFECTS-2014`,
`CORRELL-REGRESSION-BY-EYE-2017`, `KIEVIT-SIMPSON-GUIDE-2013`,
`ALIPOURFARD-TREND-2018`, `PEARL-SIMPSON-2014`,
`BLYTH-SIMPSON-1972`, `ROBERTSON-TREND-ANIMATION-2008`,
`LI-LINEUP-RESIDUALS-2024`), matrix,
correlation, and heatmap sources (`FRIENDLY-CORRGRAMS-2002`,
`WILKINSON-FRIENDLY-HEATMAP-2009`, `EISEN-CLUSTER-HEATMAP-1998`,
`ENGLE-CLUSTER-HEATMAP-2017`, `GRAFFELMAN-CORRELATION-2023`,
`GU-COMPLEXHEATMAP-2016`, `MURDOCH-CHOW-CORRMATRIX-1996`,
`FRIENDLY-KWAN-EFFECTORDER-2003`, `BARJOSEPH-LEAFORDER-2001`),
raw-data and bar-chart perception sources (`ALLEN-RAINCLOUD-2019`,
`TALBOT-BARCHARTS-2014`), representation-transparency evidence
(`PANDEY-DECEPTIVE-VIS-2015`), and validation-design guidance
(`MUNZNER-NESTED-2009`). The loader rejects unknown source keys, unsupported source
types, invalid URLs, future or malformed checked dates, and unknown disclosure
channels before rendering.

`analysis.statistical_visualization_audit()` converts that scholarship into a
typed engine table. Figure 41 (`41_statistical_visualization_audit.png`) renders
the table as a heatmap over five disclosure channels: magnitude context,
range/distribution disclosure, sensitivity or comparator context,
source/provenance disclosure, and method/test binding. Any new figure lane should
clear the channels its decision question needs; if it cannot, the caption and prose
must say what remains unresolved.

Figure 42 (`42_visualization_scholarship_matrix.png`) is the provenance companion
to Figure 41. It maps each validated source-ledger row to the disclosure channels
it governs, making the statistical-graphics citations auditable in the same way
the evidence register makes sector facts auditable.

Figure 43 (`43_visualization_standard_coverage.png`) is the standard-coverage
companion to Figure 42. It is generated from
`analysis.visualization_scholarship_standard_summary()` and ranks each named
standard by supporting source count, channel breadth, and source keys. Use it to
find thin standards for the next methods pass; do not treat it as a market or
sector recalibration surface.

Figure 44 (`44_statistical_visualization_lane_strength.png`) returns the same
source ledger to the method-lane level. It is generated from
`analysis.statistical_visualization_lane_strength()` and counts the source keys,
standards, and weakest disclosure channel behind each lane's active Figure 41
obligations.

Figure 45 (`45_visualization_disclosure_channel_depth.png`) returns the audit to
the disclosure-channel level. It is generated from
`analysis.visualization_disclosure_channel_summary()` and compares each channel's
source count, standard count, and active method-lane count.

Figure 46 (`46_visualization_scholarship_gap_priority.png`) turns the same
standard summary into a residual worklist. It is generated from
`analysis.visualization_scholarship_gap_priorities()`, applies explicit minimum
source and disclosure-channel thresholds, and scores missing sources more heavily
than missing applications so future scholarship passes acquire evidence before
spreading a standard across more figures. If the current ledger clears the
thresholds, the figure intentionally collapses to a "no live gaps" monitoring
state with total-source, total-standard, five-source-standard, live-gap, and
four-source-floor counters rather than inventing a queue.

## Acceptance artifacts

Run:

```bash
uv run python scripts/render_figures.py
uv run python scripts/validate_figures.py
uv run python scripts/audit_documentation_contracts.py --check
```

The validator writes:

- `output/figures/figure_manifest.json` — machine-readable dimensions, sizes,
  caption metadata, validation checks, source keys, source-type/tag counts, source
  check dates, method-validation lanes, engine methods, regression-test modules,
  and rubric status.
- `output/figures/figure_audit.md` — human-readable audit table with question
  clarity, encoding fit, label/caption clarity, source counts, provenance visibility,
  PDF legibility, HTML legibility, and redundancy checks.
- `output/figures/review/contact_sheet_*.png` — paginated review sheets for manual
  inspection.

`all_valid=True` requires no missing files, no stale PNGs, minimum dimensions,
nonblank images, and passing rubric checks for the cover plus every registry row.
The documentation contract audit then verifies that the manifest's method-validation
metadata, generated method variables, rendered method-grounding prose, and public
docs still agree with `analysis.method_validation_matrix()`.

## Adding or redesigning a figure

1. Define the decision question in one sentence.
2. Choose the simplest truthful encoding for the data relationship.
3. Add or update a `FigureEntry` with section, role, caption, and renderer key.
4. Prefer an existing structured renderer (`RankedBarSpec`, `MCDistributionSpec`,
   `ScenarioFanSpec`, `WaterfallSpec`) when the chart shape fits.
5. If the chart plots calculated values, expose a `_build_*_spec()` helper and bind
   it to the engine in `tests/test_figures.py`.
6. Embed the image in the manuscript only where the reader needs that decision
   evidence.
7. If the figure adds a new decision lane, update `analysis.method_validation_matrix()`
   so the Validated methods-to-figure map, docs, and tests know which engine methods
   and regression modules support it.
8. Re-run render, validate, generated variables, build, tests, ruff, and mypy.

## Manual review checklist

Reject a figure if any of these are true:

- The title says what is plotted but not the decision question.
- A legend, label, or annotation is clipped in either contact sheets or PDF.
- A reader must infer units from context instead of the axis or label.
- It uses a high-precision number that is not stable under the generated engine.
- The caption describes a chart type that the visual no longer uses.
- It repeats another figure without reducing cognitive load.
- It hides provenance: every figure should retain the shared provenance footer,
  PNG metadata, and manifest source-key row.

## Reader navigation

Figure 4 (`04_methods_figure_map.png`) is generated from
`analysis.method_validation_matrix()`: it maps every decision lane to engine
methods, data inputs, body figures, and regression-test modules. It is the first
place to check the method-validation matrix and confirm that a figure is operating
from an underlying validated method.
Figure 36 (`36_source_freshness_heatmap.png`) and Figure 37
(`37_source_mix_audit.png`) are the source-governance views: they show which
source gaps remain live and what kind of evidence the register actually contains.
Figure 37 now has three panels: source type by FACT/ESTIMATE/MODEL tag, topic
depth colored by strongest source type, and a sector residual-gap worklist from
`analysis.evidence_gap_priorities()`. The worklist labels include record count,
topic count, independent source-type count, strong-source count, and next source
lane so provenance depth is visible at the same time as the residual gap score.
After the 2026-06-05 source pass, the only nonzero row should be a frontier
field/product-proof lane rather than a basic source-independence deficit.
Figure 38 (`38_recalibration_delta.png`) shows which source-refreshed values moved
from their prior seeds and which were reviewed without changing the live corpus.
Figure 39 (`39_frontier_diligence_ladder.png`) shows which frontier items have
cleared enough gates to deserve sizing. Figure 40
(`40_visual_coverage_matrix.png`) maps the complete suite by manuscript section
and validated method lane. Its row labels come from
`analysis.method_lane_coverage_summary()` and expose figure, engine-method, and
data-input/test coverage behind each lane. Use it as the final sanity check: if a
new analytical method has no figure, if a section lacks method-grounded evidence,
or if one method lane dominates the visual argument without a reason, update the
registry, `analysis.method_validation_matrix()`, tests, and manuscript together.
Figure 41 (`41_statistical_visualization_audit.png`) is the statistical disclosure
companion to Figure 40: it verifies that the visual suite does not mistake a
ranked chart for a statistical claim when a range, comparator, source context, or
method binding is needed. Figure 42 (`42_visualization_scholarship_matrix.png`)
shows which source-governed visualization standards create those obligations.
Figure 43 (`43_visualization_standard_coverage.png`) then ranks the standards by
ledger breadth, making any four-source-floor standards visible under the
five-source monitoring bar without changing market data.
Figure 44 (`44_statistical_visualization_lane_strength.png`) closes the loop by
ranking method lanes by their source and standard depth.
Figure 45 (`45_visualization_disclosure_channel_depth.png`) separates source
breadth from channel usage, so heavily used disclosure channels cannot hide weak
scholarship coverage.
Figure 46 (`46_visualization_scholarship_gap_priority.png`) is the next-pass
queue: it ranks any visualization standards that still need another source or
another disclosure-channel application under the tested gap-priority method. When
the tested thresholds are fully covered, it remains as a regression-checked
monitoring artifact with source-depth counters rather than a current-source
deficit claim.

The cover image (`00_graphical_abstract.png`) is intentionally outside the numbered
List of Figures. It is still rendered, validated, and audited as a required output
artifact, but it does not renumber the 46 figures cited in the manuscript body. Its
left panel summarizes evidence records, topics, source-type mix, FACT/ESTIMATE
counts, and the latest source-check date from `data/evidence_register.yaml`.
