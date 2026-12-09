# EntoTech — Cross-Sector Analysis Framework

A **configurable, tested** framework for quantitative cross-sector analysis of
**entomology technology (EntoTech)**: the commercial and scientific capabilities
built on or around insects. It turns the whole landscape into a tunable
spreadsheet-as-code — sectors, a capability **Tech Tree**, **Fermi estimation**,
**market projections**, and **business plans** — with a modular manuscript
structured for formal due diligence.

> **Honesty posture.** Every quantitative input lives in `data/*.yaml` with explicit
> provenance (`source`, `confidence`, `tag` ∈ {FACT, ESTIMATE, MODEL}). As of the
> <!--BEGIN:scholarship_as_of-->2026-07-13<!--END:scholarship_as_of--> scholarship-grounding pass the corpus is **mixed-provenance**:
> <!--BEGIN:provenance_fact_share-->~3%<!--END:provenance_fact_share--> of
> sector metrics are sourced **FACT** (conservatively scoped to primary/regulatory
> sources), with further primary anchors (Gallai 2009, IPBES 2016, USDA, Alltech,
> IFFO, EU Commission, FAO) grounding the Fermi factors and claim ledger — see
> `docs/manuscript/99_references.md` and `docs/market_research_dossier.md`. Vendor
> market-research figures stay **ESTIMATE** (they disagree 5–15× across firms) with
> cited, triangulated source strings. The bio-inspired morphology layer and
> physical-bounds register are configuration data with explicit provenance:
> `data/biomimetics.yaml` binds each morphology principle to Tech-Tree capabilities,
> sectors, evidence keys, and a named Lean theorem, while
> `data/source_reconciliation.yaml` records vendor-source access/edition dispositions
> and never promotes a vendor figure to FACT. This is not investment advice.

## Quick start

Run the project-owned manuscript build from the repository root. It needs
Python 3.11 or newer and uv. The full edition also needs Pandoc and a LaTeX
engine such as XeLaTeX. [Standalone quickstart](docs/quickstart.md)

```bash
uv sync
uv run python scripts/build_corpus.py         # load + summarize the corpus
uv run python scripts/render_figures.py       # write cover + 37 body figures to output/figures/
uv run python scripts/validate_figures.py     # write figure_manifest.json + contact sheets
uv run python scripts/generate_manuscript_variables.py  # derive manuscript numbers + List of Figures
uv run python scripts/build_manuscript.py     # write the native manuscript and render available formats
uv run python scripts/package_release.py      # copy the reviewed PDF to release/ with checksums + manifest
uv run python scripts/audit_rendered_outputs.py --check
uv run python scripts/audit_documentation_contracts.py --check
uv run pytest --cov=src/entotech --cov-fail-under=90  # real-input suite and coverage
```

The separate `lake build` check requires the pinned
[Lean toolchain](docs/formal_methods.md). If using a Template sidecar, follow
its distinct hydration entry point. [Template sidecar](docs/quickstart.md#template-sidecar)

`output/` is disposable; the reviewed publication PDF is copied to the tracked
`release/` directory with a SHA-256 checksum and provenance manifest. Verify it
with `shasum -a 256 -c release/SHA256SUMS`; see [release/README.md](release/README.md).

## Layout

```
data/                  All numbers + provenance (the configurable heart)
  sectors.yaml         12 sectors (incl. 1 frontier) x subsectors: market, CAGR, TRL, players, models, risks
  tech_tree.yaml       36 capability nodes + dependency edges (a DAG; frontier nodes ringed)
  fermi_models.yaml    Factor-decomposed Fermi estimates (low/mid/high)
  projections.yaml     Per-sector TAM/SAM/SOM, logistic knobs, scenario multipliers
  business_plans.yaml  Archetypal unit economics + cash-flow series (+ terminal-growth)
  claim_ledger.yaml    Every headline number bound to a source + tag
  recalibration_decisions.yaml  Reviewed prior→current assumption decisions
  sector_overlap.yaml  Pairwise/higher-order overlap scenarios (drives net-total-market dedup)
  learning_curves.yaml Wright's-law experience curves (cost-down → price-parity year)
  biomimetics.yaml     Morphology→capability principles + physical bounds bound to Tech-Tree links, evidence keys, and named Lean theorems
  source_reconciliation.yaml  Advisory vendor-source access/edition ledger (15 keys; never promoted to FACT)
  visualization_scholarship.yaml Statistical-visualization source ledger (`data/visualization_scholarship.yaml`)
src/entotech/          Calculations only (no hardcoded numbers)
  project_paths.py     Canonical filesystem paths (single source of truth)
  provenance.py        Metric/Provenance, fail-closed parser
  config.py            Single validated YAML loader (rejects typo'd keys)
  claims.py            Fail-closed claim-ledger provenance/schema loader
  sectors.py           Sector/Subsector model + aggregates
  tech_tree.py         DAG build/validate, depth, prerequisites, readiness frontier, leverage
  biomimetics.py       Morphology register loader: principle/bound summaries, Lean-theorem names, capability/evidence cross-checks
  source_reconciliation.py  Advisory vendor-source ledger loader (access/edition disposition, summary counts)
  fermi.py             Point estimate (mode) + mean estimate, seeded + comonotonic Monte-Carlo, sensitivity (tornado), scale
  projections.py       CAGR, logistic adoption, TAM/SAM/SOM, scenario bands + probability weights
  recalibration.py     Source-keyed decisions bound to live sector values
  learning_curve.py    Wright's-law experience curve: cost-down trajectory + price-parity-year solver
  simulation.py        Seeded random/LHS sampling + MCSE, split-batch convergence, and declared quantile method
  business_plan.py     Gross margin, break-even, NPV/IRR/payback/PI, terminal value + NPV/IRR/PI-with-terminal, MIRR, NPV profile
  corpus.py            Integrates everything + cross-reference validation; gross + net (de-duplicated) total market
  analysis.py          Portfolio: risk/return scoring, risk-floor + max-weight allocation, aggregate MC (independent + comonotonic) + correlation widening, market-HHI vs portfolio concentration, composite-risk frontier, fixed-reference attractiveness, CAGR-vs-logistic, TAM-breach diagnostic, scenario expected value, time-to-TAM-saturation
  figures.py           Big/bold/clear matplotlib figures (37, structured-spec generators, registry-numbered + captioned)
  methodology.py       Methodology constants + source-freshness/ERA bands (data/methodology.yaml)
  evidence.py          Diligence evidence-register loader (source-strength ranking, freshness)
  figure_quality.py    Layout-readability metrics for rendered figures
  visualization_scholarship.py  Statistical-visualization source-ledger loader
scripts/               Thin orchestrators: build_corpus, generate_manuscript_variables, render_figures, validate_figures, build_manuscript, package_release, audit_rendered_outputs, audit_documentation_contracts, sync_readme_provenance (+ _bootstrap path setup; z_generate_manuscript_variables.py is the template-pipeline hydration hook)
docs/manuscript/            Modular due-diligence + business-plan markdown (00..13, 99; incl. glossary and the split sections `02_methodology_0*`, `04_sector_deep_dives_0*`, `05_tech_tree_01_bioinspired_capabilities`, `07_market_projections_0*`, `10_frontier_technologies_01_synthetic_morphology`)
  _generated/          variables.{json,md} + list_of_figures.md derived from the corpus
output/figures/        Generated PNGs (37, captioned); disposable
output/manuscript.*    Assembled manuscript (markdown + self-contained HTML + PDF); disposable
release/               Tracked publication PDF + SHA256SUMS + manifest.json (the reviewed handoff)
docs/                  quickstart, architecture, testing_philosophy, visualization_guide, formal_methods, market_research_dossier, market_source_reconciliation
tests/                 Real-input tests against hand-computed values (manuscript tables bound to engine)
```

## The drop-in contract — ingesting sourced figures

The framework is built so the source literature review's exact figures swap in with
**zero code change**:

1. Open the relevant `data/*.yaml` file.
2. Replace the `value` and `source` of the metric, e.g.:
   ```yaml
   # before (seed):
   market_size_2024: {value: 1500, source: "industry-report range synthesis", confidence: medium, tag: ESTIMATE}
   # after (sourced):
   market_size_2024: {value: 1730, source: "EntoTech review §4.1 (Smith 2025)", confidence: high, tag: FACT}
   ```
3. Add the citation to `docs/manuscript/99_references.md` keyed by the same source string.
4. Re-run the build scripts above. Every downstream number, projection, figure, and
   manuscript variable updates consistently — and the manuscript's `{{variable}}`
   placeholders and `{{table:…}}` includes re-resolve from the regenerated
   `variables.json`. `corpus.provenance_breakdown()` will show the FACT share rising
   as you ingest.

No number is hardcoded in a `.py` module body — a grep guard and the test suite
enforce that all quantitative inputs come from YAML.

## Design principles

1. **Data and assumptions are configuration, never code.**
2. **Provenance over assertion** — every number is tagged; a number without
   provenance fails to load.
3. **Uncertainty is first-class** — Fermi and projections return distributions/bands.
4. **Tested calculations** — real-input tests; hand-computed expected values; seeded RNG.
5. **Thin orchestrator** — scripts coordinate; `src/entotech/` computes.

Configuration files are parsed with duplicate-key detection. Scenario multipliers
and probabilities use the same `{value, source, confidence, tag}` metric shape as
the other quantitative inputs, and reviewed recalibration rows fail the corpus load
if their revised value drifts from the live sector data.

## License

MIT.
