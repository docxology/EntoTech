# Source Package Guide

`src/entotech/` computes. It does not own market assumptions, constants, or
headline values except for methodology constants already defined as code
contracts such as seeds or horizon constants.

## Boundaries

- Preserve public entry points including `EntoTechCorpus.load`, `figures.render_all`,
  and helper names used by scripts and tests.
- Reusable parsing, validation, formatting, and analysis logic belongs here, not
  in `scripts/`.
- Do not hardcode quantitative market values in module bodies. Read structured
  data through the existing loaders.
- Keep figure registry, caption, and layout metadata synchronized with the figure
  validators and manuscript generation. The registry is 37 numbered body figures
  plus the cover graphical abstract, rendered by `render_all()` into
  `output/figures/`. The four full-page visual abstracts occupy PDF pages 2–5 at
  the front of the 113-page release and write to `output/abstracts/`.
- Keep simulation defaults, precision thresholds, and the quantile convention in
  data/methodology.yaml; simulation.py reports Monte Carlo error separately from
  model uncertainty.
- Add tests for parser failures, validation contracts, and figure/manuscript
  boundaries when behavior changes.

## Verification

Run at least:

```bash
uv run ruff check src tests
uv run mypy src
uv run pytest tests -q
```

For figure or manuscript-facing changes, regenerate figures and manuscript
outputs through the existing scripts.
