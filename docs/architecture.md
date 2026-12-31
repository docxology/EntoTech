# Architecture

One rule governs the layout: **data and assumptions are configuration, never code.**
Every quantitative input lives in `data/*.yaml`; `src/entotech/` contains only
calculations; `scripts/` only do I/O and orchestration.

## Data flow

```
data/*.yaml ──► config.load_yaml (duplicate-key + top-level validation)
     │              │
     │              ▼
     │         provenance.parse_metric (fail-closed)
     │              │
     ▼              ▼
 sectors.py   tech_tree.py   fermi.py   projections.py   business_plan.py
              biomimetics.py   source_reconciliation.py   simulation.py
     └──────────────┴───── corpus.py (integrates + cross-ref validates) ──────┘
                              │
            ┌─────────────────┼───────────────────────────┐
            ▼                 ▼                           ▼
       analysis.py   figures.py + visual_abstracts.py  scripts/generate_manuscript_variables.py
   (portfolio methods) (37 body figures + cover;      (variables.json + List of Figures)
                        4 full-page abstracts)
            │                 │
            │                 ├──► output/figures/ (cover + 37 body PNGs)
            │                 └──► output/abstracts/ (4 full-page PNGs)
                                                          │
                                                          ▼
                                          docs/manuscript/*.md ──► scripts/build_manuscript.py
                                                          ──► cover + 4 abstracts + body ──► output/manuscript.{md,html,pdf} (113 pages)
                                                          ──► scripts/package_release.py
                                                          ──► release/EntoTech-manuscript.pdf
```

`output/` is disposable, including `output/figures/` and `output/abstracts/`. The
assembled edition opens with the cover graphical abstract and the four full-page
visual abstracts (PDF pages 1–5), then Contents; the tracked release edition is
113 pages. The reviewed publication copy is the tracked
`release/EntoTech-manuscript.pdf`, accompanied by `manifest.json` (checksum,
size, pages, figure count, source HEAD, build commands) and `SHA256SUMS`.

## Modules (`src/entotech/`)

| Module | Responsibility |
| --- | --- |
| `project_paths.py` | Canonical filesystem paths (single source of truth). |
| `provenance.py` | `Metric`/`Provenance`; fail-closed parser (missing source/confidence/tag raises). |
| `config.py` | Single validated YAML loader; duplicate keys and unknown top-level keys raise. |
| `claims.py` | Validates claim-ledger rows, provenance, unique IDs, and MODEL derivations. |
| `sectors.py` | `Sector`/`Subsector` model; aggregate market; `Sector.projected(years)` (the single base-CAGR projection helper). |
| `tech_tree.py` | DAG build/validate; depth, prerequisites, readiness frontier, leverage. |
| `biomimetics.py` | Fail-closed loader for `data/biomimetics.yaml`: physical bounds bound to named Lean theorems, morphology principles cross-linked to Tech-Tree capabilities, sectors, and evidence keys, plus principle/bound summaries. |
| `source_reconciliation.py` | Advisory ledger loader for `data/source_reconciliation.yaml`: vendor-source access/edition disposition and summary counts; never promotes a vendor claim to FACT. |
| `fermi.py` | Point estimate (product-of-mids point) + analytic `estimate_mean`, seeded Monte-Carlo, comonotonic band, sensitivity (tornado), per-model `scale`, and `solve_factor_for` (inverse: what factor value hits a target). |
| `simulation.py` | Reproducible random/Latin-hypercube uniforms plus finite-draw MCSE, mean error interval, split-batch mean stability, and explicitly configured quantile-method diagnostics. |
| `projections.py` | CAGR, logistic adoption + `solve_logistic_floor`, TAM/SAM/SOM (ordered), scenario bands, scenario CAGR multipliers + probability weights. |
| `recalibration.py` | Validates source-keyed prior→current decisions and binds revised values to live sector metrics. |
| `learning_curve.py` | Wright's-law experience curve: `wright_cost`, `doublings_to_parity`, `parity_cumulative`, and `LearningCurve` (modeled cost trajectory + parity-year solver) for the price-parity question. |
| `business_plan.py` | Gross margin, break-even, NPV/IRR/payback/discounted-payback/PI; Gordon `terminal_value` + NPV/IRR/PI-with-terminal (disclosed floor↔ceiling bracket), `mirr`, `npv_profile`. |
| `analysis.py` | Risk/return, risk-floor + max-weight water-filling allocation, expected returns, fixed-reference attractiveness, growth contribution, aggregate MC (independent + comonotonic), correlation widening, market-HHI vs `portfolio_concentration`, composite-risk frontier, `portfolio_ranking_sensitivity` across four configured policy axes, `aggregate_vs_tam` (uncapped vs TAM-capped + breach list), `scenario_expected_value` (probability-weighted EV), and the audited `analysis.method_validation_matrix()` / `analysis.method_lane_coverage_summary()` traceability contract. |
| `corpus.py` | Integrates all of the above; validates every cross-reference and claim derivation; gross + scenario-surfaced `net_total_market_2024` (pairwise deductions, higher-order addbacks, raw/clamped values, and clamp status) from `sector_overlap.yaml`; carries scenario probabilities. |
| `manuscript_variables.py` | Derives every headline number and the List of Figures from the corpus into `docs/manuscript/_generated/` (the single source of truth for manuscript numbers). |
| `quotation_evidence.py` | Matches advisory quotations, an edition identifier and an explicitly unverified historical range to exact rows for the Template reader. |
| `manuscript_build.py` | Assembles `docs/manuscript/NN_*.md` into one document: resolves variables, generated tables, captions, and inter-section links, then renders Markdown, HTML, and PDF. |
| `figures.py` | Cover + 37 big/bold body figures from structured specs (RankedBar/MCDistribution/ScenarioFan/Waterfall) plus Monte Carlo and evidence-quality audits + the `FIGURE_CAPTIONS` / `FIGURE_ENTRIES` registries + List of Figures. |
| `visual_abstracts.py` | Four full-page visual abstracts for PDF pages 2–5: a frozen `VISUAL_ABSTRACT_ENTRIES` registry, corpus-bound row/summary builders, and 16:9 dashboard renderers that write PNGs and layout sidecars to `output/abstracts/`. |
| `visualization_scholarship.py` | Fail-closed loader for `data/visualization_scholarship.yaml`, which backs the statistical-visualization audit summaries. |
| `evidence.py` | Diligence evidence-register loader: source-strength ranking, freshness cutoff, and fail-closed schema/key validation. |
| `milestones.py` | Fail-closed loader for `data/milestones.yaml`: dated sector events with kind, sector links, source key/type, confidence, and tag; a chart dataset, never a market input. |
| `methodology.py` | Loader for `data/methodology.yaml` methodology constants, source-freshness/ERA bands, and audit thresholds. |
| `figure_quality.py` | Layout-readability metrics (font size, clipped/overlapping text) for rendered figures. |
| `figure_validation.py` | Validates rendered figures against the registry: PNG dimensions, layout rubrics and sidecars, contact sheets, the figure manifest, and the audit report. |
| `render_audit.py` | Audits generated Markdown/HTML for unresolved placeholders, bare pipe tokens, broken image alt text, and render-hostile prose. |
| `documentation_contracts.py` | Release gate for required documentation, stale phrases, generated method variables, figure traceability, and manifest consistency. |
| `publication_audit.py` | Publication-readiness audit that separates in-repository findings (citation metadata, manifest, checksums, PDF front matter) from handoff-only actions; `local_ready` is true exactly when the local findings are empty. |

## Bio-inspired and reconciliation registers

`data/biomimetics.yaml` is a configuration register, not a market input. Each
physical bound names the Lean theorem that proves it, and each morphology principle
binds its organisms to Tech-Tree capability IDs, sector IDs, evidence keys, and the
bounds that constrain the transfer; the loader rejects unknown capability/sector
links, missing evidence keys, and theorem names absent from
`EntoTechFormal/PhysicalBounds.lean`. `data/source_reconciliation.yaml` is an
advisory ledger of external publisher claims: it records the citation key, edition,
URLs, access status (`accessible`/`blocked`/`partial`), and disposition for each
vendor source, and feeds the manuscript's vendor reconciliation table. Blocked pages
are reconciled against Wayback captures; no row changes a market value or promotes a
vendor figure to FACT.

## Scripts & the build pipeline (`scripts/`)

| Script | Responsibility |
| --- | --- |
| `_bootstrap.py` | `sys.path` setup so `import entotech` resolves when scripts run standalone. |
| `build_corpus.py` | Load + cross-validate the corpus; print a summary. |
| `generate_manuscript_variables.py` | Derive every headline number from the corpus and write `docs/manuscript/_generated/variables.{json,md}` + `list_of_figures.md`. The **single source of truth** for manuscript numbers. |
| `render_figures.py` | Render the cover graphical abstract and all 37 body figures to `output/figures/`, render the four full-page visual abstracts to `output/abstracts/`, and remove stale PNGs and layout sidecars from both directories. |
| `validate_figures.py` | Validate rendered PNGs against the registry and write `output/figures/figure_manifest.json`, contact sheets, and the figure audit report. |
| `audit_rendered_outputs.py` | Rendered output audits reject raw placeholders, raw pipe tokens, and prose patterns that break HTML/PDF output. |
| `audit_documentation_contracts.py` | Release gate for required docs, stale phrases, generated method variables, rendered method-grounding prose, and manifest traceability. |
| `audit_publication_readiness.py` | Release gate for the publication packet: prints the report, and `--check` exits nonzero only on local findings; external actions are listed separately and never counted as local failures. |
| `z_generate_manuscript_variables.py` | Template-pipeline hydration hook: mirrors the resolved manuscript into `output/manuscript/` for the sibling template renderer (invoked by exact name by the template engine). |
| `build_manuscript.py` | Assemble + render the document (below). |
| `package_release.py` | Use `--preview` to check a draft under `output/`. For approved replacements, copy `output/manuscript.pdf` into tracked `release/`, then write `manifest.json` and `SHA256SUMS`; refuses when the PDF is absent. |

The builder first checks that `docs/manuscript/config.yaml` lists every numbered
Markdown source in numeric order, with filename as the tie-breaker. The native
and Template editions share that check and the following assembly steps.

1. **Variable auto-insertion** — `{{dotted.key}}` / `{{key:fmt}}` placeholders resolve
   from `variables.json`; **fail-loud** — any unresolved `{{…}}` aborts the build.
2. **Generated tables** — `{{table:sectors}}` / `{{table:business_plans}}` expand to
   engine-derived markdown tables (so §3.1 and §8.1 are injected, not typed).
3. **Complete captions** — each in-body `*Figure N. …*` line is replaced with the full
   caption from `FIGURE_CAPTIONS`, and image alt text is stripped so pandoc emits no
   competing, mis-numbered auto-caption.
4. **Link rewriting** — inter-section links (`09_risk_and_diligence.md` → `#sec-09`)
   become in-document anchors via injected section ids, so every cross-reference
   resolves in the single combined document.
5. **Layout** — the cover and four full-page visual abstracts form the front matter
   (pages 1–5), then a compact, small-margin, **red-hyperlink**, self-contained HTML
   (CSS) and PDF (`extarticle` 9pt, 0.55in margins, `colorlinks`).

The build is exercised by `tests/test_build.py`, and the resolved tables are bound to
the engine by `tests/test_manuscript_consistency.py` (which parses the *assembled*
document).

## Invariants (enforced at load / construction)

- Every numeric input carries `{value, source, confidence, tag}` or fails to load.
- YAML duplicate keys fail before any configuration reaches an engine.
- Scenario multipliers and probabilities carry metric provenance rather than sibling metadata.
- Every `revised`/`held` recalibration decision matches the live sector value at corpus load.
- The Tech Tree is a DAG; a cycle or a dangling sector reference raises.
- TAM ≥ SAM ≥ SOM; scenario multipliers ordered bear ≤ base ≤ bull.
- Monte-Carlo runs are seeded and reproducible.
- No domain figure is hardcoded in a logic module (a generated guard scans all
  `data/*.yaml` numbers against the source modules).
- The manuscript's §3.1 and §8.1 tables and the generated variables are bound to the
  engine by regression tests, so prose numbers cannot drift.

## Provenance model

`FACT` (primary/regulatory/peer-reviewed/exact) · `ESTIMATE` (domain/triangulated;
vendor figures stay here even when cited) · `MODEL` (computed; derivation named in
`data/claim_ledger.yaml`). See `docs/market_research_dossier.md` and
`docs/manuscript/99_references.md`.
