# Architecture

One rule governs the layout: **data and assumptions are configuration, never code.**
Every quantitative input lives in `data/*.yaml`; `src/entotech/` contains only
calculations; `scripts/` only do I/O and orchestration.

## Data flow

```
data/*.yaml ──► provenance.parse_metric (fail-closed)
     │              │
     │              ▼
     │         config.load_yaml (rejects unknown keys)
     │              │
     ▼              ▼
 sectors.py   tech_tree.py   fermi.py   projections.py   business_plan.py   evidence.py
     └──────────────┴───── corpus.py (integrates + cross-ref validates) ──────┘
                              │
            ┌─────────────────┼───────────────────────────┐
            ▼                 ▼                           ▼
       analysis.py        figures.py            scripts/generate_manuscript_variables.py
   (portfolio methods,   (cover + 46 figures) (variables.json + List of Figures)
    source governance,    + validated
    sector-depth audit,
    method validation)    method map)
                                                          │
                                                          ▼
                                          manuscript/*.md ──► scripts/build_manuscript.py
                                                          ──► output/manuscript.{md,html,pdf}
```

## Modules (`src/entotech/`)

| Module | Responsibility |
| --- | --- |
| `provenance.py` | `Metric`/`Provenance`; fail-closed parser (missing source/confidence/tag raises). |
| `evidence.py` | General evidence register for sourced regulatory/scientific/diligence facts that are not necessarily headline market inputs; validates references, sector/capability links, dates, tags, and URLs. |
| `visualization_scholarship.py` | Statistical-graphics source ledger for figure disclosure standards; validates reference keys, source URLs/types, checked dates, standards, and disclosure-channel bindings. |
| `config.py` | Single validated YAML loader; unknown top-level keys raise. |
| `sectors.py` | `Sector`/`Subsector` model; aggregate market; `Sector.projected(years)` (the single base-CAGR projection helper). |
| `tech_tree.py` | DAG build/validate; depth, prerequisites, readiness frontier, leverage. |
| `fermi.py` | Point estimate (product-of-mids point) + analytic `estimate_mean`, seeded Monte-Carlo, comonotonic band, sensitivity (tornado), per-model `scale`, and `solve_factor_for` (inverse: what factor value hits a target). |
| `projections.py` | CAGR, logistic adoption + `solve_logistic_floor`, TAM/SAM/SOM (ordered), scenario bands, scenario CAGR multipliers + probability weights. |
| `learning_curve.py` | Wright's-law experience curve: `wright_cost`, `doublings_to_parity`, `parity_cumulative`, and `LearningCurve` (modeled cost trajectory + parity-year solver) for the price-parity question. |
| `business_plan.py` | Gross margin, break-even, NPV/IRR/payback/discounted-payback/PI; Gordon `terminal_value` + NPV/IRR/PI-with-terminal (disclosed floor↔ceiling bracket), `mirr`, `npv_profile`. |
| `analysis.py` | Risk/return, risk-floor + max-weight water-filling allocation, expected returns, fixed-reference attractiveness, growth contribution, aggregate MC (independent + comonotonic), correlation widening, market-HHI vs `portfolio_concentration`, composite-risk frontier, `aggregate_vs_tam` (uncapped vs TAM-capped + breach list), `scenario_expected_value` (probability-weighted EV), source freshness, evidence coverage, evidence source mix, residual evidence-gap priorities, `sector_depth_audit()` for local ento-5 sector-depth coverage, frontier diligence ladder, `analysis.method_validation_matrix()` for the tested method-to-figure contract, `analysis.method_lane_coverage_summary()` for the compact lane-balance audit, `analysis.statistical_visualization_audit()` for the statistical-graphics disclosure audit loaded from `visualization_scholarship.py`, `analysis.visualization_scholarship_standard_summary()` for source breadth by visualization standard, `analysis.statistical_visualization_lane_strength()` for lane-level source depth, `analysis.visualization_disclosure_channel_summary()` for disclosure-channel depth, and `analysis.visualization_scholarship_gap_priorities()` for residual standards worklists. |
| `corpus.py` | Integrates all of the above; validates every cross-reference; gross + `net_total_market_2024` (de-duplicated via `sector_overlap.yaml`); carries scenario probabilities and evidence lookups by topic/sector/capability. |
| `figures.py` | Cover graphical abstract plus 46 figures from structured specs (RankedBar/MCDistribution/ScenarioFan/Waterfall plus source/frontier governance and visual-audit specs) + source-keyed figure provenance payloads, the `FIGURE_CAPTIONS` registry, the Validated methods-to-figure map, the statistical visualization audit, the visualization scholarship matrix, visualization standard coverage, statistical visualization lane strength, disclosure-channel depth, scholarship gap priorities, and List of Figures. |

`data/sector_depth.yaml` is the ento-5 local-depth companion to these methods. It
stores MODEL-tagged audit thresholds and Fermi-model-to-sector links so
`analysis.sector_depth_audit()` can score local analytical coverage without
creating new market values or external diligence claims.

`EntoTechFormal/` is a Lean 4 companion package for structural invariants only:
provenance preservation, TAM/SAM/SOM transitivity, low/mid/high band ordering, and
sector-depth lane completeness. It does not assert domain values; `data/*.yaml`
remains the sole source for quantitative assumptions.

## Scripts & the build pipeline (`scripts/`)

| Script | Responsibility |
| --- | --- |
| `_bootstrap.py` | `sys.path` setup so `import entotech` resolves when scripts run standalone. |
| `build_corpus.py` | Load + cross-validate the corpus; print a summary. |
| `generate_manuscript_variables.py` | Derive every headline number from the corpus and write `manuscript/_generated/variables.{json,md}`, `evidence_register.md`, and `list_of_figures.md`. The **single source of truth** for manuscript numbers and generated evidence tables. |
| `render_figures.py` | Render the cover graphical abstract and all 46 figures to `output/figures/`. |
| `validate_figures.py` | Validate rendered PNG dimensions/nonblank status for the cover plus body figures, score the visual QA rubric, attach corpus source keys/type counts/check dates plus method-validation lane/engine/test metadata to every manifest row, remove stale assumptions from the review path, and write `output/figures/figure_manifest.json`, `figure_audit.md`, plus paginated contact sheets. |
| `build_manuscript.py` | Assemble + render the document (below). |
| `audit_rendered_outputs.py` | Fail on unresolved `{{...}}` tokens in generated outputs and Pandoc-hostile bare-pipe prose in source docs/manuscript. |
| `audit_documentation_contracts.py` | Fail when required docs disappear, stale public-facing phrases return, generated method variables drift from `analysis.method_validation_matrix()`, the rendered manuscript loses method-grounding text, or `figure_manifest.json` no longer carries method lane/engine/test metadata for every figure. |
| `lake build` | Compile the Lean structural-invariant scaffold when Lean/Lake is available. |

`build_manuscript.py` is the most-evolved orchestrator. It does five passes so the
manuscript can never carry a stale or hand-typed number:

1. **Variable auto-insertion** — `{{dotted.key}}` / `{{key:fmt}}` placeholders resolve
   from `variables.json`; **fail-loud** — any unresolved `{{…}}` aborts the build.
2. **Generated tables** — `{{table:sectors}}`, `{{table:business_plans}}`,
   `{{table:terminal_value}}`, and `{{table:sector_depth}}` expand to engine-derived
   markdown tables, and `{{table:evidence_register}}` expands to the generated
   evidence table (so §3.1, §8.1, §8.3, §3.2, and §2.1a are injected, not typed).
3. **Complete captions** — each in-body `*Figure N. …*` line is replaced with the full
   caption from `FIGURE_CAPTIONS`, and image alt text is stripped so pandoc emits no
   competing, mis-numbered auto-caption.
4. **Link rewriting** — inter-section links (`09_risk_and_diligence.md` → `#sec-09`)
   become in-document anchors via injected section ids, so every cross-reference
   resolves in the single combined document.
5. **Cover + layout** — generated metadata cover page with `00_graphical_abstract.png`,
   compact, small-margin, **red-hyperlink**, self-contained HTML (CSS)
   and PDF (`extarticle` 9pt, 0.55in margins, `colorlinks`), plus hydrated
   `output/web/_combined_manuscript.md`, `output/web/index.html`, and
   `output/pdf/_combined_manuscript.md` so secondary output trees cannot retain raw
   manuscript tokens.

The build is exercised by `tests/test_build.py`, and the resolved tables are bound to
the engine by `tests/test_manuscript_consistency.py` (which parses the *assembled*
document).

## Invariants (enforced at load / construction)

- Every numeric input carries `{value, source, confidence, tag}` or fails to load.
- Local methodology constants live in `data/methodology.yaml` with provenance; the
  engines import horizons, portfolio caps, source freshness, and evidence-depth
  thresholds through `entotech.methodology`.
- The Tech Tree is a DAG; a cycle or a dangling sector reference raises.
- TAM ≥ SAM ≥ SOM; scenario multipliers ordered bear ≤ base ≤ bull.
- Monte-Carlo runs are seeded and reproducible.
- No domain figure is hardcoded in a logic module (a generated guard scans all
  `data/*.yaml` numbers against the source modules).
- Evidence records validate their references, source URLs, source types, checked
  dates, sector IDs, and Tech-Tree capability IDs; empty registers and record typos
  fail loud.
- The manuscript's §3.1 and §8.1 tables and the generated variables are bound to the
  engine by regression tests, so prose numbers cannot drift.
- Figure 4 is generated from `analysis.method_validation_matrix()`, which covers all
  46 body figures exactly once and names their engine methods, data inputs, and
  regression-test modules.
- Figure 40 is generated from `analysis.method_lane_coverage_summary()` plus the
  figure registry, so the final visual QA surface quantifies figure, engine-method,
  data-input, and regression-test coverage per validated lane.
- Figure 41 is generated from `analysis.statistical_visualization_audit()`, so the
  statistical disclosure audit uses the same validated method lanes instead of a
  hand-maintained style checklist.
- Figure 42 is generated from `data/visualization_scholarship.yaml`, so the
  statistical-graphics citations behind Figure 41 are a validated source ledger.
- Figure 43 is generated from `analysis.visualization_scholarship_standard_summary()`,
  so statistical visualization standards are ranked by source breadth rather than
  inferred from a hand-maintained reference list.
- Figure 44 is generated from `analysis.statistical_visualization_lane_strength()`,
  so each method lane shows the number of scholarship sources and standards behind
  its active disclosure channels.
- Figure 45 is generated from `analysis.visualization_disclosure_channel_summary()`,
  so each disclosure channel shows its source depth, standard breadth, and method
  lane usage in one chart.
- Figure 46 is generated from `analysis.visualization_scholarship_gap_priorities()`,
  so residual visualization standards become an explicit source-worklist when
  gaps exist and a no-live-gap monitor when the configured thresholds are clear.
- Rendered output audits reject raw placeholders in generated artifacts and bare
  prose pipe patterns before PDF/web outputs are treated as current.
- The documentation contract audit rejects stale docs, missing method-validation
  signposts, generated-variable drift, rendered method-grounding drift, and missing
  figure-manifest method metadata before docs are treated as current.
- The sector-depth audit validates `data/sector_depth.yaml` against live sector IDs
  and Fermi model IDs, then scores only local coverage surfaces: subsectors,
  capabilities, evidence records/topics/source types, strong sources, projection
  coverage, Fermi links, and business-plan archetypes.
- `lake build` proves the Lean structural core without custom axioms or sorries;
  the pytest formal-methods gate skips only when Lake is unavailable.

## Provenance model

`FACT` (primary/regulatory/peer-reviewed/exact) · `ESTIMATE` (domain/triangulated;
vendor figures stay here even when cited) · `MODEL` (computed; derivation named in
`data/claim_ledger.yaml`). See `docs/market_research_dossier.md` and
`manuscript/99_references.md`.
