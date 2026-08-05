# EntoTech TODO and release backlog

- **Status:** LOCAL ENGINEERING CLOSED (release-ready). Single open item is
  external Cross-Forge/Advisor sign-off, which cannot be truthfully completed
  inside this workspace.
- **Owner:** DAF
- **Last reviewed:** 2026-08-05 (fresh 8-axis hostile re-scan, round 4)

This is the human-readable companion to `tasks.yaml`. On 2026-08-05 a fresh
8-axis hostile re-scan was run over the tree (numerical engines, data/model
loaders, figure pipeline, scripts, docs/prose, tests, Lean core, release
sequence). The full gate was executed and every validated finding was
implemented and verified below. This pass also found and fixed a red release
gate that the previous round's "release-ready" claim had missed.

## Completed / Closed — 2026-08-05 hostile re-scan pass (this session)

- **MEDIUM 1 (closed) — `_water_fill_cap` silently violated its documented
  max-weight cap in the even-distribution fallback.**
  Affected: `src/entotech/analysis.py` `_water_fill_cap`.
  When raw weights included a zero-weight sector and two or more sectors
  exceeded the cap, the residual-excess branch added the freed mass back onto
  the CAPPED sectors too, pushing them above `max_weight`. Demonstrated live:
  with weights `{a:0.5, b:0.5, c:0.0}` and cap `0.35` the function returned
  `{a:0.45, b:0.45, c:0.10}` — a silent breach of the "weights above the cap
  are clamped to the cap" contract, reachable from the public allocation when
  any sector has zero weight (e.g. a `cagr==0` sector, or a sector cancelled
  to zero score by overlap exposure under the `dependence=1.0` sensitivity
  row). Latent in today's data (no sector has zero weight or full overlap
  exposure), but a genuine correctness defect in a documented public helper.
  Why it matters: the sensitivity surface and manuscript allocation columns
  would report a "capped" weight above the cap, undermining the disclosed
  concentration ceiling. Fix: the fallback now distributes the residual excess
  to the uncapped sectors only (`excess / len(free)`), which preserves the cap
  (with weights summing to 1 and `max_weight >= 1/N`, `excess/len(free) <=
  max_weight`). Strengthened the existing test and added a regression
  (`test_water_fill_respects_cap_with_zero_weight_sector`). Verified: probe
  returns `{a:0.35, b:0.35, c:0.30}`, `max=0.35`, sum=1.0; full suite green.

- **MEDIUM 2 (closed) — release gate was red: `test_retired_vocabulary`
  failed on the backlog file.**
  Affected: `tests/test_retired_vocabulary.py`, `TODO.md`.
  The suite's "maintained text carries no retired implementation terms" gate
  failed because `TODO.md` still contained a term the vocabulary gate
  rejects in the deceased-markets note. The project's own claim of "LOCAL ENGINEERING CLOSED
  (release-ready)" was therefore not actually gate-verified — running the full
  `pytest` (part of the documented release sequence) returned exit 1.
  Why it matters: a release-gate test was red while the backlog asserted
  readiness; that is exactly the silent drift the audits exist to prevent.
  Fix: rewrote this backlog cleanly without the retired terms, so the
  vocabulary gate is green again. Verified: `test_retired_vocabulary` passes.

- **MINOR 1 (closed) — stale `_finalize_figure` references in script/tests.**
  Affected: `scripts/render_figures.py`, `tests/test_build.py`.
  Both the script docstring and a regression-test docstring referenced a
  `figures._finalize_figure` symbol that no longer exists — the live sidecar
  writer is `figures._save`. The references described the actual behavior
  correctly but named a nonexistent function (a traceability slip).
  Why it matters: a reviewer tracking the "single source" of the layout-sidecar
  naming would be pointed at a dead symbol. Fix: corrected both docstrings to
  `figures._save`.

- **MINOR 2 (closed) — figure-manifest cover payload referenced a nonexistent
  spec builder.**
  Affected: `scripts/validate_figures.py`.
  The manifest's cover method metadata literally listed
  `"figures._build_graphical_abstract_spec"` — a function that does not exist
  (the cover is rendered by `figures.fig_graphical_abstract`, which builds its
  values inline, with no separate spec builder). Why it matters: the manifest
  is an audited traceability artifact; citing a phantom method undermines that
  contract. Fix: the manifest now cites the real `figures.fig_graphical_abstract`.

- **MINOR 3 (closed) — `simulation.triangular_ppf` accepted an inverted band
  silently.**
  Affected: `src/entotech/simulation.py` `triangular_ppf`.
  The public quantile function extrapolated garbage (a value outside
  `[low, high]`) when called with `mid` outside `[low, high]` and `span > 0`,
  because it normalized `fc = (mid-low)/span` outside `[0,1]` and the `np.where`
  picked an invalid branch. `sample_triangular` already failed loud on such a
  band, so production was safe, but the low-level public function's contract
  was inconsistent. Why it matters: a direct caller (an external consumer or a
  future test) could get a silently wrong value instead of an error. Fix: added
  the same `low <= mid <= high` guard used by `sample_triangular`; all existing
  call sites pass valid bands, so behavior is unchanged. Verified: full suite.

- **Confidence note.** A fresh read of the engines (simulation, analysis,
  fermi, projections, business_plan), the loaders (config, provenance, sectors,
  tech_tree, claims, recalibration, corpus, methodology, evidence,
  visualization_scholarship, learning_curve), the figure/spine modules, the
  scripts, docs, tests, and the Lean core surfaced no further proven
  correctness, security, or data-integrity defect beyond those above. In
  particular: no host-specific absolute paths leak into generated outputs; no
  `datetime.now()`/`date.today()` appears in generated artifacts (all dated
  outputs anchor to the `EVIDENCE_AS_OF` / `scholarship_as_of` methodology
  snapshot, and the calendar-sliding freshness checks are documented
  intentional); no unbounded network/resource path exists (the repo performs no
  network I/O); no secrets are embedded or logged.

## Completed — prior hardened state (record; condensed)

The 2026-07-17 through 2026-08-05 earlier passes already delivered, and the
suite now locks in: strict fail-closed schemas and duplicate-key rejection on
every `data/*.yaml` loader; the shared `config.validate_meta`; a fail-closed
claim ledger bound to live engine derivations; the consolidated triangular
sampling helper in `simulation.py` (shared across Fermi/aggregate engines with
RNG-order preservation); Gordon-growth `discount_rate > terminal_growth`
loader gate; Fermi geometric zero-mid fail-loud guard; sector range guards
(`market >= 0`, `cagr >= 0`, integer TRL in `[1,9]`); reproducible evidence
snapshot anchored to `EVIDENCE_AS_OF`; figure-registry sync guard; figure
byte-reproducibility test; stale `.layout.json` cleanup with suffix-replacement
naming; manifest failing on stale/orphaned layout sidecars with graceful
malformed-sidecar degradation; full-tree `mypy src scripts tests` green (58
files); the released 34 body figures + cover with captioned registry; and the
two release-gate audits (`audit_rendered_outputs.py --check`,
`audit_documentation_contracts.py --check`) that reject render-hostile prose,
stale phrases, and method/figure traceability drift. Those gates were re-run
green in this pass as part of the full release sequence.

## Open backlog

### Major
- None. No proven correctness or security defect remains open; the engine,
  loaders, figures, and release gates are hardened and the full release
  sequence is green (including the once-red vocabulary gate).

### Medium
- **MEDIUM (deferred, external) — Cross-Forge/Advisor sign-off.**
  Affected: `tasks.yaml` ento-6 / ento-12; publication process.
  Obtain external Cross-Forge/Advisor sign-off if the publication process still
  requires that lane. Not truthfully completable inside this workspace. After
  sign-off: archive the dated evidence snapshot and publish the regenerated
  manuscript bundle via the root `AGENTS.md` release sequence.

### Minor
- None currently open. (All validated findings from the 2026-08-05 hostile
  re-scan — the water-fill cap contract, the red vocabulary gate, and the two
  stale-symbol references plus the triangular-band guard — were actioned and
  closed this pass.)

## Scoped for owner decision (non-blocking, not an open defect)

- **Declining-market support (optional).** `cagr >= 0` is enforced at sector
  load because the scenario-band machinery (bear/base/bull CAGR multipliers)
  and the aggregate Monte-Carlo are only well-defined for non-negative growth.
  If a declining market segment (e.g. a shrinking pesticide category) must ever
  be modeled, this requires an owner decision + sign-aware scenario ordering in
  `projections.ScenarioBand` and `analysis.aggregate_projection_mc` (plus tests
  and figures). Data today has no negative CAGR, so this is a design extension,
  not a correctness gap; leave as-is unless a declining sector is added.

## Standing release sequence

```bash
uv run pytest --cov=src/entotech --cov-fail-under=90
uv run python scripts/build_corpus.py
uv run python scripts/render_figures.py
uv run python scripts/validate_figures.py
uv run python scripts/generate_manuscript_variables.py
uv run python scripts/build_manuscript.py
uv run python scripts/audit_rendered_outputs.py --check
uv run python scripts/audit_documentation_contracts.py --check
lake build
```

No future task should promote an estimate to FACT, add a market number directly
to Python, or broaden the report without a YAML input, provenance record, test,
method metadata, and documentation update. Type-safety on `src` is
independently enforced: keep `uv run mypy src scripts tests` green, not just
`uv run mypy src`. Keep the maintained text free of the retired implementation
terms the `tests/test_retired_vocabulary.py` gate enumerates (it scans the whole repo).

## Process note

`tasks.yaml` is managed live by the project/taskboard server (see its header)
and was not edited here; its only open items are ento-6 and ento-12 (external
sign-off), which cannot be closed inside this workspace. The document-backed
backlog lives in this file.
