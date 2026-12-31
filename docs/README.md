# EntoTech — Documentation

**EntoTech** is a configurable, tested cross-sector analysis framework for
entomology technology: sectors, a capability Tech Tree, Fermi estimation,
market projections, and business plans, with a modular manuscript structured
for formal due diligence. Honesty posture: quantitative inputs live in
`data/*.yaml` with explicit provenance (`source`, `confidence`, `tag` ∈
{FACT, ESTIMATE, MODEL}). A bio-inspired morphology/physical-bounds layer
(`data/biomimetics.yaml`) ties principles to Tech-Tree capabilities, evidence
keys, and named Lean theorems; an advisory vendor-source register
(`data/source_reconciliation.yaml`) records access and edition dispositions
without promoting any vendor claim to FACT.

## Layout

- `src/` — analysis engines (sectors, tech tree, Fermi, market projections, business plans)
- `data/*.yaml` — every quantitative input with provenance tags
- [Manuscript source](manuscript/README.md) and [edition status](manuscript/MANUSCRIPT_STATUS.md)
- `EntoTechFormal/` + `EntoTechFormal.lean`, `lakefile.toml` — Lean formalization
- `scripts/`, `tests/` — thin orchestrators and tests
- `output/figures/` — the cover graphical abstract and 37 numbered body figures;
  `output/abstracts/` — four full-page visual abstracts for PDF pages 2–5
- `docs/` — this hub

## Run / test (from pyproject.toml)

```bash
uv sync
uv run pytest              # testpaths = ["tests"]
```

## Documentation in this directory

- [architecture.md](architecture.md) — framework and variable-injection architecture
- [formal_methods.md](formal_methods.md) — Lean formalization notes
- [market_research_dossier.md](market_research_dossier.md) — market research grounding
- [market_source_reconciliation.md](market_source_reconciliation.md) — vendor-source access, edition, and correction ledger
- [publication_readiness.md](publication_readiness.md) — release record, local gate results, and the future-release workflow
- [quickstart.md](quickstart.md) — getting started
- [testing_philosophy.md](testing_philosophy.md) — test approach
- [visualization_guide.md](visualization_guide.md) — figures and visuals

## Manuscript editions

The [standalone build](quickstart.md#standalone-build) produces the native
Markdown, HTML and PDF. The [Template sidecar](quickstart.md#template-sidecar)
stages the resolved Markdown as an optional render lane; the native edition is
the publication packet.

The reviewed snapshot in [`release/`](../release/README.md) is a 113-page PDF
whose front matter is explicit: the single cover graphical abstract on page 1,
four full-page visual abstracts on PDF pages 2–5, then Contents, ahead of the 37
numbered body figures. The [visualization guide](visualization_guide.md) describes
the figure, caption, and provenance contract behind that ordering.

Citation metadata for the reviewed edition is in
[the report citation](releases/v0.1.0/CITATION.cff) and
[the Zenodo report metadata](releases/v0.1.0/zenodo-report.json).
The [report configuration](releases/v0.1.0/config.yaml) retains
manuscript version 0.1.0 and DOI
[10.5281/zenodo.25130683](https://doi.org/10.5281/zenodo.25130683). The
[publication readiness](publication_readiness.md) page records the release gates,
artifact identity, and the future-release workflow.
