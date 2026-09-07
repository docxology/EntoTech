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
- `docs/manuscript/` — section files `00_executive_summary.md` … `13_glossary.md`, `99_references.md`
- `EntoTechFormal/` + `EntoTechFormal.lean`, `lakefile.lean` — Lean formalization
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

## Status

Docs hub completed by the docs-audit pass (2026-08-29): README.md and AGENTS.md
added to the six existing topic docs, all of which were audited and left
unchanged.
