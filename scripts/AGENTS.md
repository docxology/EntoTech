# Scripts Directory Guide

Scripts are thin CLI and I/O wrappers over `src/entotech`. Keep commands stable;
the project guide treats script names and invocation shapes as public interfaces.

## Thin-Orchestrator Contract

- Put reusable computation, parsing, validation, and formatting in `src/entotech/`.
- Scripts may coordinate load order, parse CLI flags, read and write files, and
  report summaries.
- Do not duplicate validator or generator logic across scripts. Share helpers
  from the source package.
- Do not hand-edit generated `output/` artifacts. Run the generator that owns the
  artifact.
- Preserve the release order: corpus, figures, figure validation, manuscript
  variables, manuscript build, rendered-output audit, documentation-contract
  audit.

## Verification

Run the specific script you changed, then the downstream script that consumes its
artifact. For publication-facing script changes, run the full release sequence
from the root `AGENTS.md`.
