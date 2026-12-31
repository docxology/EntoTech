# EntoTech — Cross-Sector Analysis Framework

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25130683.svg)](https://doi.org/10.5281/zenodo.25130683)
[![CI](https://github.com/docxology/EntoTech/actions/workflows/ci.yml/badge.svg)](https://github.com/docxology/EntoTech/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](pyproject.toml)

A **configurable, tested, provenance-first** model of the commercial and scientific
capabilities built on or around insects: sectors, a capability **Tech Tree**, **Fermi
estimation**, **market projections**, **business plans**, and a modular due-diligence
manuscript.

**Authors:** Daniel Ari Friedman, Tucker Chambers, and Joel Dietz.

[**Open the rendered 113-page PDF**](release/EntoTech-manuscript.pdf) ·
[Release manifest](release/manifest.json) · [SHA-256 checksums](release/SHA256SUMS) ·
[DOI 10.5281/zenodo.25130683](https://doi.org/10.5281/zenodo.25130683) ·
[Quickstart](docs/quickstart.md) · [Architecture](docs/architecture.md)

> **What this is.** A spreadsheet-as-code for a mixed-provenance research corpus.
> Every quantitative input lives in `data/*.yaml` with `source`, `confidence`, and
> `tag` ∈ {FACT, ESTIMATE, MODEL}. Every calculation is tested; every rendered
> headline number resolves from the corpus; every vendor claim stays a disposition
> or an ESTIMATE, never silent certainty. This is not investment advice.

> **Provenance posture.** The 2026-05-29 scholarship-grounding pass left
> <!--BEGIN:provenance_fact_share-->~3%<!--END:provenance_fact_share-->
> of sector metrics sourced **FACT** (conservatively scoped to primary and
> regulatory sources). The separate visualization-scholarship ledger at
> `data/visualization_scholarship.yaml` carries an `as_of` date of
> <!--BEGIN:scholarship_as_of-->2026-07-13<!--END:scholarship_as_of-->
> and governs the statistical-disclosure contract, not sector evidence. Vendor
> market-research figures stay **ESTIMATE** with cited, triangulated ranges.

## At a glance

| Surface | Current state |
| --- | --- |
| Markets | 12 sectors (11 established + 1 frontier), each with subsectors and a business model |
| Capability graph | 36 Tech-Tree nodes, 49 prerequisite edges, critical depth 7 |
| Bio-inspired layer | 6 morphology-to-capability principles; 16 physical bounds bound to Lean theorem names |
| Formal core | 18 core-Lean theorems in `EntoTechFormal/PhysicalBounds.lean` |
| Visuals | 37 body figures, one cover graphical abstract, and four full-page visual abstracts; every figure carries a provenance footer |
| Publication | 113-page PDF, 37 body figures, four full-page visual abstracts, PDF metadata, hyperlinked outline, tracked release checksum |
| Vendor reconciliation | 15 citation keys / 16 URLs: 9 accessible, 5 blocked and reconciled via archive, 1 partial |
| Evidence | 182 provenance-tagged evidence records + a separate advisory disposition ledger |

The counts above are release facts, not hand-typed prose: the PDF and figures rebuild
from `data/*.yaml`, and the release manifest records the exact artifact hash, page
count, figure count, and source commit.

## Architecture

The engine has one contract: **configuration in, validated corpus out**. YAML is
parsed with duplicate-key rejection, metrics are parsed fail-closed, cross-references
are checked, and only then do calculations, figures, and manuscript variables see
the corpus.

```mermaid
flowchart LR
  subgraph CFG["Configuration: YAML data files"]
    S["sectors + subsectors"]
    T["tech tree + biomimetics"]
    M["Fermi + projections + plans"]
    E["evidence + claims + reconciliation"]
  end

  S --> C["EntoTechCorpus.load()"]
  T --> C
  M --> C
  E --> C

  C --> A["analysis.py"]
  C --> G["figures.py"]
  C --> V["manuscript variables"]

  A --> G
  A --> V
  G --> P["37 body figures + cover + 4 full-page visual abstracts"]
  V --> D["modular manuscript"]
  P --> D
  D --> O["output/manuscript.pdf"]
  O --> R["release PDF + SHA256SUMS + manifest"]
```

The corpus is the only place where sector values, projections, plans, evidence, and
graph structure meet. A dangling sector, capability, source key, theorem name, or
claim binding aborts the load before a figure or manuscript can render.

## Provenance and quality gates

```mermaid
flowchart TD
  Y["YAML metric"] --> P{"source + confidence + tag?"}
  P -- missing --> X["load fails closed"]
  P -- complete --> V["validated corpus"]
  V --> L["claim-ledger binding"]
  V --> F["engine calculation"]
  L --> R["generated variables"]
  F --> R
  R --> M["rendered manuscript"]
  M --> A["rendered-output audit"]
  A --> D["documentation-contract audit"]
  D --> T["pytest + lake build"]
  T --> G["release gate"]
```

- **FACT** is reserved for official, peer-reviewed, filing, or similarly primary
  operational facts. Vendor market sizing remains **ESTIMATE** unless the project
  documents tight convergence.
- **MODEL** marks a derived value, not an observation.
- The source ledger, evidence register, claim ledger, and vendor disposition ledger
  are separate surfaces on purpose. An advisory encounter is not laundered into a
  sourced fact.
- Blocked vendor pages stay in `data/source_reconciliation.yaml` with an explicit
  access status; no blocked claim is promoted to FACT.

## Quick start

Requires Python 3.11+ and `uv`. The full edition also needs Pandoc and a LaTeX engine
such as XeLaTeX.

```bash
uv sync
uv run python scripts/build_corpus.py                  # load + summarize the corpus
uv run python scripts/render_figures.py                # cover + 37 body figures -> output/figures/, four visual abstracts -> output/abstracts/
uv run python scripts/validate_figures.py              # manifest, contact sheets, layout rubric
uv run python scripts/generate_manuscript_variables.py # derive numbers + List of Figures
uv run python scripts/build_manuscript.py              # markdown + self-contained HTML + PDF
uv run python scripts/package_release.py --preview
uv run python scripts/audit_rendered_outputs.py --check
uv run python scripts/sync_readme_provenance.py --check
uv run python scripts/audit_documentation_contracts.py --check
uv run pytest --cov=src/entotech --cov-fail-under=90
lake build                                              # pinned Lean toolchain
```

`output/` is disposable, including `output/figures/` and `output/abstracts/`. The
reviewed publication copy is
[`release/EntoTech-manuscript.pdf`](release/EntoTech-manuscript.pdf), with
[`SHA256SUMS`](release/SHA256SUMS) and [`manifest.json`](release/manifest.json).
Verify it from a checkout:

```bash
cd release
shasum -a 256 -c SHA256SUMS
uv run python -m json.tool manifest.json
```

## Repository map

```text
data/                    quantitative inputs + provenance (the configurable heart)
  sectors.yaml           12 sectors and subsectors: market, CAGR, TRL, players, risks
  tech_tree.yaml         36 capabilities + dependency edges (DAG)
  fermi_models.yaml      factor-decomposed Fermi estimates
  projections.yaml       TAM/SAM/SOM, logistic knobs, scenario multipliers
  business_plans.yaml    unit economics + cash-flow series + terminal growth
  claim_ledger.yaml      headline numbers bound to sources and derivations
  biomimetics.yaml       morphology -> capability principles + physical bounds
  source_reconciliation.yaml  vendor access/edition dispositions
  visualization_scholarship.yaml  statistical-visualization source ledger
src/entotech/            calculations only; no hardcoded domain numbers
scripts/                 thin I/O orchestrators (build, render, audit, package)
docs/manuscript/         modular manuscript sections + generated variables
docs/                    architecture, quickstart, methods, testing, visualization
output/                  disposable build products: figures/, abstracts/, manuscript.*
release/                 tracked PDF + checksums + manifest (the publication handoff)
tests/                   real-input tests, edge cases, and release-artifact checks
```

| Layer | Modules | Responsibility |
| --- | --- | --- |
| Contract | `config.py`, `provenance.py`, `claims.py`, `corpus.py` | YAML validation, provenance parsing, claim binding, cross-reference integration |
| Markets | `sectors.py`, `fermi.py`, `projections.py`, `learning_curve.py`, `business_plan.py`, `recalibration.py` | market math, uncertainty bands, adoption, unit economics, source-keyed recalibration decisions |
| Structure | `tech_tree.py`, `biomimetics.py` | DAG metrics, capability leverage, morphology transfer, formal-bound validation |
| Evidence | `evidence.py`, `source_reconciliation.py`, `methodology.py`, `visualization_scholarship.py`, `milestones.py` | source strength, freshness, edition disposition, visualization scholarship, dated cohort milestones |
| Analysis | `analysis.py`, `simulation.py` | portfolio construction, Monte Carlo diagnostics, aggregate scenarios |
| Visuals | `figures.py`, `visual_abstracts.py`, `figure_quality.py`, `figure_validation.py`, `render_audit.py` | 37 captioned body figures + cover, four full-page visual abstracts, layout-readability checks, rendered-manifest validation, render-hygiene audits |
| Publication | `manuscript_variables.py`, `manuscript_build.py`, `project_paths.py`, `documentation_contracts.py`, `publication_audit.py` | generated variables, tables, front-matter abstracts, PDF/HTML assembly, canonical paths, documentation contracts, publication readiness |

## The data contract

Every quantitative value has the same shape:

```yaml
market_size_2024:
  value: 1730
  source: "Primary source or triangulated range with a named citation key"
  confidence: high
  tag: FACT
```

To ingest a new sourced figure:

1. Edit `value` and `source` in the relevant `data/*.yaml` file.
2. Set `confidence` and `tag` to the evidence grade.
3. Add the citation key to `docs/manuscript/99_references.md`.
4. Rebuild. The corpus, figures, generated variables, manuscript tables, and PDF
   update together; an unresolved `{{variable}}`, `{{table:...}}`, or
   `{{figure:...}}` aborts the build.

A grep guard and the test suite forbid hardcoded quantitative inputs in module
bodies. Methodology constants (projection horizon, portfolio caps, freshness
thresholds) live in `data/methodology.yaml` with the same provenance shape.

## What is in the publication

- **Market landscape** — 12 sectors, TRL/CAGR positioning, evidence depth, and
  de-duplicated overlap-adjusted totals.
- **Tech Tree** — 36-capability DAG, leverage, critical depth, and the bio-inspired
  morphology layer.
- **Formal bounds** — 18 Lean theorems for similarity/allometric scaling, Thompson's
  flight-power residual, hexagon/Plateau arithmetic, rhombic closure, Q10
  monotonicity, and bilayer bending.
- **Fermi + projections** — factor decomposition, Monte Carlo bands, scenario fans,
  TAM/SAM/SOM caps, and time-to-saturation.
- **Business plans** — gross margin, break-even, NPV/IRR/payback/PI, terminal value,
  and sensitivity.
- **Risk + diligence** — regulatory, price-parity, capex, and live-product gates,
  plus the vendor-source reconciliation ledger.
- **Visualizations** — 37 body figures with captions, alt text, method metadata,
  layout rubrics, and provenance footers, plus a cover graphical abstract and four
  full-page visual abstracts.

### Visual abstracts

The release opens with a redesigned cover graphical abstract on page 1, followed by
four full-page visual abstracts on PDF pages 2–5. Page 2 is the market landscape
(ranked sector bars with CAGR/TRL annotations plus gross, net, 2035, and TAM KPIs);
page 3 is the capability core (layer counts, critical chain, mass-rearing reach, and
the bio-inspired layer); page 4 is evidence and uncertainty (provenance and
source-type mix, the Fermi feed-protein band, Monte Carlo precision, and the
vendor reconciliation status); page 5 is the decision surface (risk/return scatter,
portfolio weights, and business-plan NPV/IRR). The abstracts are rendered by
`visual_abstracts.py` into `output/abstracts/`, every value is corpus-derived, and
Contents begins after them. The release edition is 113 pages.

The rhombic bound is deliberately precise: Thompson's relation is a **half-angle**
statement, `cos(theta) = 1/sqrt(3)` (`cos^2(theta) = 1/3`); the rhombus interior
obtuse angle has `cos = -1/3`. The Lean file and the register keep these distinct so
the half-angle cannot be silently encoded as the interior angle.

## Verification

The release gates are executable, not aspirational:

```bash
uv run pytest --cov=src/entotech --cov-fail-under=90
uv run ruff check .
uv run ruff format --check .
uv run mypy src scripts tests
lake build
uv run python scripts/audit_rendered_outputs.py --check
uv run python scripts/sync_readme_provenance.py --check
uv run python scripts/audit_documentation_contracts.py --check
uv run python scripts/audit_publication_readiness.py --check
uv run python scripts/validate_figures.py
```

The latest verified pass reported **92.14%** coverage across 6,564 statements,
a clean `mypy` run over 79 files, clean Ruff checks, a 5-job Lean build, 38 valid
figure entries, zero findings from the rendered-output and documentation audits,
and a publication audit with `local_ready: true` and zero local findings at the
2026-12-24 release pass. The release manifest is the authoritative record of the
published artifact; [Publication readiness](docs/publication_readiness.md)
records the assigned DOI and the archive deposit.

## Documentation

| Document | Purpose |
| --- | --- |
| [Quickstart](docs/quickstart.md) | Standalone build, release bundle, Template sidecar |
| [Architecture](docs/architecture.md) | Data flow, modules, build passes, audit design |
| [Formal methods](docs/formal_methods.md) | Lean core, physical bounds, proof limits |
| [Testing philosophy](docs/testing_philosophy.md) | Real-input tests, edge cases, mutation-resistant assertions |
| [Visualization guide](docs/visualization_guide.md) | Figure roles, cover and visual-abstract front matter, captions, layout rubric, provenance footers |
| [Market research dossier](docs/market_research_dossier.md) | Triangulation, vendor spreads, and sourced anchors |
| [Source reconciliation](docs/market_source_reconciliation.md) | 15-key / 16-URL vendor edition and access ledger |
| [Publication readiness](docs/publication_readiness.md) | Release record, local gate results, and the future-release workflow |
| [Manuscript status](docs/manuscript/MANUSCRIPT_STATUS.md) | Edition readiness and retained limits |
| [Changelog](CHANGELOG.md) | Release history |

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for setup, the clean-checkout release
sequence, PR expectations, and the data-provenance rules. Report security issues
privately as described in [SECURITY.md](SECURITY.md).

- Put computation in `src/entotech/`; keep `scripts/` as thin orchestrators.
- Put every quantitative input in `data/*.yaml` with provenance; never hardcode a
  domain number in Python.
- Add or update the claim-ledger binding when a headline number changes.
- Run the release sequence above before opening a pull request.
- Do not commit `output/`; the only tracked publication artifact is the reviewed
  bundle under `release/`.
- Keep vendor dispositions honest: an inaccessible source is an access status, not a
  fact, and an ESTIMATE does not become FACT because a page was found.

## Citation and license

The [development version](docs/guides/versioning-and-releases.md) uses CalVer.
It has no release date or software DOI. Cite the PDF and this repository using
the preferred report citation in [CITATION.cff](CITATION.cff). The
[reviewed metadata](docs/releases/v0.1.0/CITATION.cff) preserves manuscript
version **0.1.0**. The assigned DOI
is [10.5281/zenodo.25130683](https://doi.org/10.5281/zenodo.25130683); it resolves
to the Zenodo deposit of the 2026-12-09 release. The publication audit reports
`local_ready: true` with zero local findings; see
[Publication readiness](docs/publication_readiness.md).

Code and data are released under the MIT license; third-party source quotations
retain their original terms. See [LICENSE](LICENSE) and
[release/README.md](release/README.md).
