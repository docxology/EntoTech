# Visualization Guide

EntoTech figures are evidence surfaces, not decorative output. Each figure must
answer one decision question, be generated from corpus data or a registry entry,
carry provenance, and survive both HTML and PDF rendering.

## Current Figure Contract

- `src/entotech/figures.py` owns `FIGURE_CAPTIONS`, the richer `FIGURE_ENTRIES`
  registry, and the cover-only `COVER_FIGURE_ENTRY`. Each registry row carries a
  decision question, insight title, data relationship, interpretation risk, and
  review focus in addition to caption, section, role, and renderer key.
- The numbered body contract is 37 body figures, plus the cover graphical abstract
  and four full-page visual abstracts. `scripts/render_figures.py` writes
  `00_graphical_abstract.png` and those 37 body PNGs to `output/figures/`, writes
  the four front-matter abstracts to `output/abstracts/`, and removes stale PNGs
  and layout sidecars from both directories.
- `src/entotech/visual_abstracts.py` owns `VISUAL_ABSTRACT_ENTRIES`, the frozen
  four-entry registry for PDF pages 2–5, plus the corpus-bound data builders and
  16:9 dashboard renderers behind `render_visual_abstracts()`. Each entry carries
  page, slug, title, caption, alt text, and renderer key.
- Figure 36 (`biomimetic_transfer`) ranks the six morphology principles by the
  minimum linked capability TRL, with evidence and sector annotations beside each
  principle: it reads as a capability bet, not a market size. Figure 37
  (`physical_scaling_bounds`) separates exact scaling and angle identities (the
  Lean-proved FACT rows) from empirical exponents and heuristics (ESTIMATE), so a
  fitted exponent is never mistaken for a theorem.
- `scripts/validate_figures.py` writes `output/figures/figure_manifest.json`,
  `output/figures/figure_audit.md`, and contact sheets. A passing manifest
  requires no missing or stale files, minimum dimensions, nonblank images,
  provenance metadata, method-validation metadata, a complete editorial brief,
  renderer layout-readability sidecars, and rubric passes. The figure footer
  provenance and the sidecar `png_sha256` binding are part of the manifest gate: a
  figure fails when its provenance footer is missing or when the sidecar hash does
  not match the rendered PNG.
- `scripts/generate_manuscript_variables.py` writes
  `docs/manuscript/_generated/list_of_figures.md` from the same registry used by
  `scripts/build_manuscript.py` for complete in-body captions.
- Both manuscript paths carry the registry's figure descriptions into HTML
  image alternatives. `scripts/audit_rendered_outputs.py --check` verifies alt
  text in rendered HTML. The native PDF uses the manual numbered captions.
- `scripts/audit_documentation_contracts.py --check` is the release gate that
  verifies docs, rendered method-grounding prose, generated variables, and manifest
  metadata agree with the live analysis contract.

## Cover And Visual Abstracts

The release front matter is a first-class evidence surface. PDF order is: cover
graphical abstract (page 1), the four full-page visual abstracts (pages 2–5), then
Contents. The tracked release edition is 112 pages.

- **Cover graphical abstract.** A 16:9 infographic with a dark header, three or
  four large KPI blocks, one evidence → models → decisions flow, a compact
  provenance strip, and a marker that four visual abstracts follow. A subtle
  insect-motif layer keeps the entomology identity without crowding the data. Every
  value comes from the corpus and analysis, and the cover stays legible at
  `1.12\textwidth` by `0.62\textheight`.
- **Page 2 — market landscape.** Ranked 12-sector market bars with CAGR and TRL
  annotations, plus gross market, net overlap-adjusted market, 2035, and TAM KPIs.
- **Page 3 — capability core.** Capability-layer counts, the critical chain,
  mass-rearing reach across sectors, and the bio-inspired morphology layer.
- **Page 4 — evidence and uncertainty.** Provenance and source-type mix, the Fermi
  feed-protein band, Monte Carlo precision, and the 9 accessible / 5 blocked /
  1 partial vendor reconciliation status.
- **Page 5 — decision surface.** Risk/return scatter, portfolio weights, and
  business-plan NPV/IRR, framed as decision surfaces rather than a single score.

`visual_abstracts.render_visual_abstracts(corpus, out_dir)` writes the four 16:9
PNGs and their `*.layout.json` readability sidecars to `output/abstracts/`;
`output/` remains disposable. The abstracts obey the same contract as body figures:
corpus-derived values, the shared provenance footer stamped by `_save`, caption and
alt text in the registry, and layout sidecars with no clipped or overlapping text.

## Roles

| Role | Reader question |
| --- | --- |
| `landscape` | What is large, growing, mature, or frontier today? |
| `capability` | Which upstream capabilities gate downstream optionality? |
| `uncertainty` | Which assumptions drive the plausible range? |
| `projection` | How do markets evolve under CAGR, logistic, TAM, and scenario assumptions? |
| `venture` | Which business plans survive NPV, IRR, payback, and terminal-value tests? |
| `portfolio` | How do risk, return, sensitivity, and allocation interact? |
| `provenance` | Which evidence is sourced, estimated, or model-derived? |
| `frontier` | Which speculative opportunities are experiments rather than markets? |

## Method And Scholarship Contract

The method-validation matrix is generated by `analysis.method_validation_matrix()`.
Every row binds a figure lane to body figure numbers, engine methods, data inputs,
regression-test modules, and a validation contract. `analysis.method_lane_coverage_summary()`
rolls those rows up for generated variables and documentation audits.

The statistical-visualization source ledger lives in
`data/visualization_scholarship.yaml`. The loader rejects unknown source keys,
unsupported source types, invalid URLs, future checked dates, and unknown
disclosure channels before any summary is computed. The analysis helpers derived
from that ledger are:

- `analysis.statistical_visualization_audit()` for lane-level disclosure support.
- `analysis.visualization_scholarship_standard_summary()` for source depth by standard.
- `analysis.statistical_visualization_lane_strength()` for ranking method lanes by scholarship support.
- `analysis.visualization_disclosure_channel_summary()` for channel-level source depth.
- `analysis.visualization_scholarship_gap_priorities()` for residual standards needing more source depth or channel breadth.

These helpers do not recalibrate market values. They only audit whether visual
claims expose magnitude context, distributions or ranges, sensitivity/comparator
context, provenance, and method traceability.

Figure manifests distinguish the corpus-wide provenance ledger shown by the footer
from the figure-lane-specific `data_files` that feed each renderer. A passing footer
therefore documents the corpus posture without pretending that every citation is a
direct source for every plotted mark.

Figure 33 extends that contract to numerical simulation error. It reports the
configured iid draw count, split-batch mean stability, a Monte Carlo standard error
for the simulated mean, and quantile stability. The displayed MC-error interval is
not a market confidence interval: it measures finite-draw precision around a model
whose inputs remain uncertain and mixed-provenance. The policy is informed by
ISO/IEC Guide 98-3 Supplement 1, Morris et al. (2019), McKay et al. (1979),
Owen (2025), Kaplan et al. (2019), and He & Wang (2017). Latin-hypercube sampling is exposed as an
opt-in method and is not silently mixed with iid MCSE claims; randomized
quasi-Monte-Carlo quantile inference requires independent randomizations rather
than the iid batch formula. The dependence comparison in Figures 14, 17, and 23
is a scenario contrast: comonotonicity is a convex-order stress case for sums with
fixed marginals, not a universal bound on every displayed quantile width.
All P10/P50/P90 values use the explicitly configured NumPy/Hyndman–Fan quantile
method recorded in `data/methodology.yaml`; this prevents software-default changes
from silently changing the reported bands.

## Adding Or Redesigning A Figure

1. Define the decision question in one sentence.
2. Write the insight title as a claim, not a topic label.
3. State the data relationship the figure encodes.
4. State the interpretation risk that would make the figure misleading.
5. State the contact-sheet review focus for small-format QA.
6. Choose the simplest truthful encoding for the data relationship.
7. Add or update a `FigureEntry` with section, role, caption, alt text, renderer
   key, decision question, insight title, data relationship, interpretation risk,
   and review focus.
8. Prefer an existing structured renderer (`RankedBarSpec`, `MCDistributionSpec`,
   `ScenarioFanSpec`, `WaterfallSpec`) when the shape fits.
9. If the chart plots calculated values, expose a `_build_*_spec()` helper and bind
   it to engine output in `tests/test_figures.py`.
10. Embed the image in the manuscript only where the reader needs that evidence.
11. Update `analysis.method_validation_matrix()` if the figure adds or changes a
   decision lane.
12. Re-run render, validate, generated variables, build, rendered-output audit, and
   documentation-contract audit.

## Editorial Brief Gate

The editorial brief is the manifest-level decision contract for every rendered
figure. It is built from `FigureEntry.editorial_brief` and contains:

- `decision_question`: the reader decision or diagnostic question.
- `insight_title`: the claim the figure supports.
- `data_relationship`: the relationship encoded by position, length, color,
  shape, network structure, or time.
- `interpretation_risk`: the most likely way a reader could overclaim the figure.
- `review_focus`: the specific small-format issue to inspect on contact sheets.

`scripts/validate_figures.py` fails the editorial-framing rubric when any field is
missing, too short to be actionable, or inconsistent with the top-level manifest
row. `scripts/audit_documentation_contracts.py --check` repeats that contract
against the generated manifest so a stale manifest cannot certify a topic-only
figure.

## Readability Gate

Every `_save()` call writes a sibling `*.layout.json` report with text count,
minimum body font size, clipped text count, and overlap count. The figure manifest
requires that sidecar and fails figures with unreadably small body text or severe
clipping. This is not a replacement for contact-sheet review: it is a negative
control that catches the obvious false pass where a PNG exists but labels are too
small or clipped.

`src/entotech/figure_quality.py` owns the reusable layout-sidecar reader used by
the validator and tests. Keep threshold policy in the validator, but keep parsing
logic in `src/entotech/` so future scripts do not reimplement sidecar handling.

For dense figures, prefer redesigning the encoding over shrinking labels. The
market-composition figure uses a Pareto bar/line view instead of a treemap for
that reason; the two waterfall figures use wrapped horizontal tick labels rather
than angled strings. The venture-economics lane uses the same principle: the
business-plan scorecard shares one row order across NPV, hurdle-spread, and
payback panels; the payback-path figure uses direct end labels instead of a
detached legend; and the terminal-value bracket uses compact short labels rather
than repeating full plan names inside the plot.

## Manual Review Checklist

Reject a figure if any of these are true:

- The title says what is plotted but not the decision question or claim.
- The manifest editorial brief does not say the data relationship and
  interpretation risk.
- A legend, label, or annotation is clipped in either contact sheets or PDF.
- The layout sidecar is missing, or the manifest reports unreadably small body
  text.
- A reader must infer units from context instead of the axis or label.
- It uses a high-precision number that is not stable under the generated engine.
- The caption describes a chart type that the visual no longer uses.
- It repeats another figure without reducing cognitive load.
- It hides provenance; every figure should retain the shared provenance footer and
  manifest source-key row.
