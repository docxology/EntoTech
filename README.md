# EntoTech — Cross-Sector Analysis Framework

A **configurable, tested** framework for quantitative cross-sector analysis of
**entomology technology (EntoTech)**: the commercial and scientific capabilities
built on or around insects. It turns the whole landscape into a tunable
spreadsheet-as-code — sectors, a capability **Tech Tree**, **Fermi estimation**,
**market projections**, and **business plans** — with a modular manuscript
structured for formal due diligence.

> **Honesty posture.** Every quantitative input lives in `data/*.yaml` with explicit
> provenance (`source`, `confidence`, `tag` ∈ {FACT, ESTIMATE, MODEL}). As of the
> 2026-06 source-governance pass the corpus is **mixed-provenance**: sector metrics
> remain conservatively tagged, while primary anchors (Gallai 2009, IPBES 2016,
> USDA, Alltech, IFFO, EU Commission/EUR-Lex, EFSA, FAO, India Ministry of Textiles,
> Rollins filings, WMP, and NEJM) ground the Fermi factors, claim ledger, and
> evidence register. A separate
> `data/evidence_register.yaml` now captures non-market diligence facts such as
> regulatory gates, safety frames, deployment records, and peer-reviewed scientific
> support — see `manuscript/99_references.md` and
> `docs/market_research_dossier.md`. Vendor market-research figures stay
> **ESTIMATE** (they disagree 5–15× across firms) with cited, triangulated source
> strings. This is not investment advice.

## Quick start

```bash
uv sync
uv run pytest --cov=src/entotech              # no-mocks suite, ≥90% coverage gate
uv run python scripts/build_corpus.py         # load + summarize the corpus
uv run python scripts/render_figures.py       # write cover graphical abstract + 46 figures
uv run python scripts/validate_figures.py     # write figure manifest + audit report + contact sheets
uv run python scripts/generate_manuscript_variables.py  # derive manuscript numbers + List of Figures
uv run python scripts/build_manuscript.py     # assemble output/manuscript.{md,html,pdf} (needs pandoc)
uv run python scripts/audit_rendered_outputs.py --check # fail on raw tokens or render-hostile prose
uv run python scripts/audit_documentation_contracts.py --check # fail on docs/method/figure traceability drift
lake build                                   # prove the Lean structural-invariant scaffold
```

## Layout

```
data/                  All numbers + provenance (the configurable heart)
  sectors.yaml         12 sectors with explicit frontier sector/subsector flags: market, CAGR, TRL, players, models, risks
  tech_tree.yaml       27 capability nodes + dependency edges (a DAG; frontier nodes surfaced in figures)
  fermi_models.yaml    Factor-decomposed Fermi estimates (low/mid/high)
  projections.yaml     Per-sector TAM/SAM/SOM, logistic knobs, scenario multipliers
  business_plans.yaml  Archetypal unit economics + cash-flow series (+ terminal-growth)
  claim_ledger.yaml    Every headline number bound to a source + tag
  evidence_register.yaml General sourced scientific/regulatory/diligence facts with source keys and checked dates
  visualization_scholarship.yaml Statistical-graphics sources governing figure disclosure channels
  sector_overlap.yaml  Pairwise sector market-overlap priors (drives net_total_market dedup)
  sector_depth.yaml    MODEL-tagged local thresholds + Fermi-sector links for the ento-5 sector-depth audit
  learning_curves.yaml Wright's-law experience curves (cost-down → price-parity year)
src/entotech/          Calculations only (no hardcoded numbers)
  project_paths.py     Canonical filesystem paths (single source of truth)
  provenance.py        Metric/Provenance, fail-closed parser
  evidence.py          Sourced non-market evidence register + sector/capability lookup
  config.py            Single validated YAML loader (rejects typo'd keys)
  sectors.py           Sector/Subsector model + aggregates
  tech_tree.py         DAG build/validate, depth, prerequisites, readiness frontier, leverage
  fermi.py             Point estimate (mode) + mean estimate, seeded + comonotonic Monte-Carlo, sensitivity (tornado), scale
  projections.py       CAGR, logistic adoption, TAM/SAM/SOM, scenario bands + probability weights
  learning_curve.py    Wright's-law experience curve: cost-down trajectory + price-parity-year solver
  business_plan.py     Gross margin, break-even, NPV/IRR/payback/PI, terminal value + NPV/IRR/PI-with-terminal, MIRR, NPV profile
  corpus.py            Integrates everything + cross-reference validation; gross + net total market + evidence lookup
  analysis.py          Portfolio: risk/return scoring, risk-floor + max-weight allocation, aggregate MC (independent + comonotonic) + correlation widening, market-HHI vs portfolio concentration, composite-risk frontier, fixed-reference attractiveness, CAGR-vs-logistic, TAM-breach diagnostic, scenario expected value, time-to-TAM-saturation, source freshness, evidence coverage, evidence source mix, residual evidence-gap priorities, sector-depth audit, frontier diligence ladder, method-validation matrix, method-lane coverage summary, statistical visualization audit, visualization scholarship summaries, and residual visualization-scholarship gap priorities
  visualization_scholarship.py Validated source ledger for statistical-graphics standards
  figures.py           Big/bold/clear matplotlib figures (cover graphical abstract + 46 figures, rich-registry, source-keyed manifest payloads, structured-spec generators, validated methods-to-figure map, statistical visualization audit, visualization scholarship matrix, visualization standard coverage, statistical visualization lane strength, disclosure-channel depth, scholarship gap priorities)
scripts/               Thin orchestrators: build_corpus, render_figures, validate_figures, generate_manuscript_variables, build_manuscript, audit_rendered_outputs, audit_documentation_contracts (+ _bootstrap path setup)
manuscript/            Modular due-diligence + business-plan markdown (00..13, 99; incl. glossary)
  _generated/          variables.{json,md}, evidence_register.md + list_of_figures.md derived from the corpus
output/figures/        Generated PNGs (46 figures plus cover graphical abstract, captioned, PNG-metadata stamped, source-keyed, QA-manifested + rubric-audited)
output/manuscript.*    Assembled manuscript (markdown + self-contained HTML + PDF)
docs/                  quickstart, architecture, visualization_guide, testing_philosophy, market_research_dossier
tests/                 No-mocks tests against hand-computed values (manuscript tables bound to engine)
EntoTechFormal/        Lean 4 structural-invariant scaffold (no domain numbers)
lakefile.lean          Lake package for the formal core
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
3. Add the citation to `manuscript/99_references.md` keyed by the same source string.
4. Re-run the build scripts above. Every downstream number, projection, figure, and
   manuscript variable updates consistently — and the manuscript's `{{variable}}`
   placeholders and `{{table:…}}` includes re-resolve from the regenerated
   `variables.json`. `corpus.provenance_breakdown()` will show the FACT share rising
   as you ingest.

For source-backed facts that are not market inputs — e.g. an EFSA hazard frame, an
EU authorisation page, a field-trial result, or a deployment record — add a record to
`data/evidence_register.yaml` instead. The loader validates sector IDs, Tech-Tree
capability IDs, source keys, confidence, tag, checked date, and URL, and the
generated register is inserted into the methodology section.

No number is hardcoded in a `.py` module body — a grep guard and the test suite
enforce that all quantitative inputs come from YAML. Local methodology constants
such as the projection horizon, portfolio caps, source-freshness threshold, and
sector-depth evidence thresholds live in `data/methodology.yaml` with provenance.

For figure maintenance, caption rules, visual QA artifacts, and the process for
adding or redesigning a chart, see [`docs/visualization_guide.md`](docs/visualization_guide.md).

## Design principles

1. **Data and assumptions are configuration, never code.**
2. **Provenance over assertion** — every number is tagged; a number without
   provenance fails to load.
3. **Uncertainty is first-class** — Fermi and projections return distributions/bands.
4. **Tested calculations** — no mocks; hand-computed expected values; seeded RNG.
5. **Validated method routing** — `analysis.method_validation_matrix()` binds each
   decision lane to engine methods, data inputs, body figures, and regression-test
   modules before Figure 4 visualizes it; `analysis.method_lane_coverage_summary()`
   compresses those lanes into the Figure 40 balance audit, while
   `analysis.statistical_visualization_audit()` renders Figure 41 against
   statistical-graphics disclosure standards, Figure 42 maps those standards
   back to the validated `data/visualization_scholarship.yaml` source ledger, and
   `analysis.visualization_scholarship_standard_summary()` renders Figure 43 as
   a standard-coverage worklist, while
   `analysis.statistical_visualization_lane_strength()` renders Figure 44 as a
   lane-level source-depth audit, and
   `analysis.visualization_disclosure_channel_summary()` renders Figure 45 as a
   disclosure-channel depth check, and
   `analysis.visualization_scholarship_gap_priorities()` renders Figure 46 as a
   residual standards source-worklist or a no-live-gap monitor.
6. **Documentation is audited, not trusted** —
   `scripts/audit_documentation_contracts.py` checks the required docs, stale
   phrases, generated method variables, rendered manuscript method-grounding text,
   and figure-manifest method metadata.
7. **Sector-depth claims stay local** — `data/sector_depth.yaml` and
   `analysis.sector_depth_audit()` score local analytical coverage only; they do
   not promote market priors, certify external diligence, or make release claims.
8. **Thin orchestrator** — scripts coordinate; `src/entotech/` computes.
9. **Formal scaffolding stays structural** — Lean proves generic loader/audit
   invariants in [`docs/formal_methods.md`](docs/formal_methods.md); YAML remains
   the only place for domain assumptions.

## License

MIT.
