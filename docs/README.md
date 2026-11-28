# EntoTech — Documentation

**EntoTech** is a configurable, tested cross-sector analysis framework for
entomology technology: sectors, a capability Tech Tree, Fermi estimation,
market projections, and business plans, with a modular manuscript structured
for formal due diligence. Honesty posture: quantitative inputs live in
`data/*.yaml` with explicit provenance (`source`, `confidence`, `tag` ∈
{FACT, ESTIMATE, MODEL}).

## Layout

- `src/` — analysis engines (sectors, tech tree, Fermi, market projections, business plans)
- `data/*.yaml` — every quantitative input with provenance tags
- [Manuscript source](manuscript/README.md) and [edition status](manuscript/MANUSCRIPT_STATUS.md)
- `EntoTechFormal/` + `EntoTechFormal.lean`, `lakefile.toml` — Lean formalization
- `scripts/`, `tests/` — thin orchestrators and tests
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
- [quickstart.md](quickstart.md) — getting started
- [testing_philosophy.md](testing_philosophy.md) — test approach
- [visualization_guide.md](visualization_guide.md) — figures and visuals

## Manuscript editions

The [standalone build](quickstart.md#standalone-build) produces the native
Markdown, HTML and PDF. The [Template sidecar](quickstart.md#template-sidecar)
stages the resolved Markdown. A Template edition still needs a pinned render
and a validation receipt for that staged source.
