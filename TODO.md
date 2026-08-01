# EntoTech TODO and release backlog

- **Status:** LOCAL ENGINEERING CLOSED (release-ready). Single open item is
  external Cross-Forge/Advisor sign-off, which cannot be truthfully completed
  inside this workspace.
- **Owner:** DAF
- **Last reviewed:** 2026-07-31 (deepest hostile red-team pass)

This is the human-readable companion to `tasks.yaml`. Local engineering closure
was completed on 2026-07-17; the only remaining item is external coordination
that cannot be truthfully completed inside this workspace. A deepest hostile
red-team pass was run 2026-07-31 and its validated findings were scoped below,
then actioned end-to-end in the 2026-07-31 implementation pass.

## Completed — 2026-07-31 implementation pass

All validated backlog items were implemented, verified (full suite + both
release-gate audits green), and regenerated outputs produced `output/manuscript.*`
and 34+1 figures. Summary of resolutions:

- **MAJOR 1 / MEDIUM 2 — generated-artifact git hygiene.** `output/` (35 files)
  and `manuscript/_generated/` untracked (`git rm --cached`); `coverage_project.json`
  untracked; `.gitignore` extended with both, `*.layout.json`, and
  `coverage_project.json`. Source inputs remain the only tracked files.
- **MEDIUM 1 — coverage depth.** Added `tests/test_loader_validation_depth.py`
  (~60 mutation tests across every loader: unknown key, missing key, bad type,
  non-finite, bad order, duplicate id, cross-ref failure). Whole-suite coverage
  moved 90.39% → **92.02%**; the previously-low loaders rose (recalibration
  76→81, methodology 80→87, corpus 82→86, sectors 80→85, tech_tree 85→90,
  fermi 85→87, business_plan 88→91).
- **MEDIUM 3 / MINOR 5 — reproducible evidence snapshot.** Added an optional
  provenance-bearing `as_of` to `data/methodology.yaml`; `MethodologyConfig.as_of`
  + `EVIDENCE_AS_OF`; `generate_manuscript_variables` now anchors the
  evidence-quality audit and its `evidence_quality_as_of` label to that snapshot
  (now `2026-07-31`) instead of `date.today()`, so a dated bundle is reproducible.
- **MEDIUM 4 — non-silent Lean gate.** Registered a `formal` pytest marker and
  made the `lake build` test skip with an actionable reason, selectable via
  `-m formal` so a Lean-provisioned CI lane can hard-gate on it.
- **MEDIUM 5 — formatting.** `uv run ruff format` applied (13 files); full
  `ruff check` + `format --check` + `mypy` now green.
- **MINOR 3 / MINOR 4 — loader validation hardening.** Source-key parsing now
  matches only real `- **[KEY]**` definition bullets (prose-only keys no longer
  validate) and URLs reject embedded userinfo/credentials.
- **MINOR 6 — docs.** `docs/quickstart.md` documents the render-figures →
  validate-figures ordering dependency.

Reviewed, intentionally left unchanged (rationale below), except MIN-1 which was
closed by documenting the seam in-source:
- **MINOR 1** — `corpus._load_sector_overlaps` is a live test seam (tests exercise
  it), not dead code; a docstring now records that it is an intentional test seam,
  so it is no longer ambiguous dead-looking code.
- **MINOR 2** — `scripts/z_generate_manuscript_variables.py` copies a `preamble.md`
  that does not exist; it is the sibling template-render hook and its `.is_file()`
  guard already makes it a no-op. Left intact to avoid disturbing the template
  rendering contract.

---

## Completed / Closed — 2026-07-17 hardening pass

Closed; verified in source, tests, and rendered outputs. Kept for the record.

- Strict schemas now cover Tech Tree, learning curves, claims, recalibration,
  pairwise/higher-order overlap scenarios, Fermi models, business plans,
  projections, and sector metadata. Unknown keys, duplicate identifiers,
  wrong scalar/list types, non-finite values, invalid ranges, and invalid
  cross-references fail before calculations. (Verified: `pytest` red-team run
  476 passed / 1 skipped, `ruff check` clean, `mypy` clean.)
- The claim ledger has an explicit live derivation registry for every MODEL claim;
  corpus load fails closed on unsupported claims or value mismatches. Mutation
  tests exercise every numeric MODEL claim.
- Overlap analysis now exposes pairwise deductions, higher-order addbacks,
  dependence scenarios, raw net, clamped net, and clamp activation. Figure 26,
  generated variables, manuscript prose, and tests bind to the same surface.
- Portfolio ranking sensitivity now varies configured confidence weighting, risk
  floors, concentration caps, and shared-overlap dependence. Rankings and
  normalized allocations are both reported and tested.
- Lean now proves TAM/SAM/SOM ordering, scenario-band ordering, bounded overlap
  netting, portfolio weight conservation, provenance retention, and sector-depth
  completeness. (`lake build` verified in a Lean-provisioned environment; the
  pytest lane skips when `lake` is absent.)
- Figure registry, method matrix, Figure 34 evidence audit, generated variables,
  List of Figures, manuscript assembly, rendered-output audits, and the 34 body
  figures remain synchronized by release tests. (Verified 2026-07-31:
  `audit_rendered_outputs.py --check` and `audit_documentation_contracts.py
  --check` both exit 0.)

## Evidence and governance status (closed)

- Figure 34 freshness review completed 2026-07-17: zero records exceed the
  configured freshness threshold. No source refresh was justified, so no number
  was changed. Source-type and confidence ranks remain review conventions rather
  than truth probabilities and are documented as such.
- Vendor market figures remain `ESTIMATE`; citations remain traceability, not
  automatic validation. Any future quantitative change must enter YAML with
  provenance and update the claim/test/documentation contracts.

## External dependency (the only open item)

- Obtain Cross-Forge/Advisor sign-off if the publication process still requires
  that external lane. The local release sequence is executable and auditable here;
  no external approval is inferred or fabricated. (Mirrors `tasks.yaml` ento-6 /
  ento-12, both `in_progress` pending that lane.)
- After sign-off, archive the dated evidence snapshot and publish the regenerated
  manuscript bundle using the commands in `AGENTS.md`.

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
method metadata, and documentation update.

---

## Open backlog — validated findings, deepest hostile red-team pass (2026-07-31)

Findings below were confirmed against the live tree (source read, tests run,
release-gate audits run). Severity is calibrated: no proven correctness or
security bug was found — the engine and loaders are genuinely hardened. The open
work is repo hygiene, reproducibility, coverage depth, and process enforcement.

### Major

- **MAJOR 1 — Generated artifacts are committed to git against documented policy.**
  Affected: repo git index; `.gitignore`; `AGENTS.md`; `README.md`;
  `scripts/AGENTS.md`; `manuscript/AGENTS.md`.
  `output/` (35 tracked files, ~78 MB incl. a 6.5 MB PDF) and
  `manuscript/_generated/` (list_of_figures.md, variables.json, variables.md) are
  tracked and force-added despite `.gitignore` listing both paths and AGENTS.md
  explicitly stating "figures are generated … are disposable — never commit
  output/" and "generated artifacts should remain disposable." This inflates the
  repo (~150 tracked files, mostly binaries), causes churn on every render, and
  breaks the elasticity/disposability contract the docs advertise.
  Why it matters: repo integrity, storage, merge noise, and drift between the
  guaranteed-disposable policy and reality — a reviewer reading the repo sees the
  claim contradicted by the index.
  Suggested fix: `git rm -r --cached output manuscript/_generated`, add
  `*.layout.json` and any leftover generated sidecar to `.gitignore`, and never
  re-add rendered artifacts; keep only source inputs tracked.

### Medium

- **MEDIUM 1 — Coverage sits 0.39 pp above the 90% gate and several core loaders
  are far below it.**
  Affected: per-module coverage in `src/entotech/*`; e.g. `recalibration.py` 76%,
  `methodology.py` 81%, `corpus.py` 82%, `projections.py` 82%, `sectors.py` 80%,
  `business_plan.py` 88%, `fermi.py` 85%, `tech_tree.py` 85%, `learning_curve.py`
  86%, `claims.py` 86%. `Subsector.cagr` is 0%-covered; the unknown-method branch
  of `portfolio_allocation` and the empty-corpus branch of `market_concentration`
  are partially uncovered.
  Why it matters: the suite passes at 90.39% (my run), only ~0.4 pp above the
  gate; one uncovered regression drops it below; the project's own ISA/documentary
  norm is "≥90%," and the loaders (the fail-closed validation spine) are the
  least-tested modules.
  Suggested fix: add per-module floors and targeted tests for the loader
  validation/error branches (unknown key, non-finite, bad-order, unknown
  cross-reference paths) that are currently missed.

- **MEDIUM 2 — Stale committed coverage artifact contradicts current coverage.**
  Affected: `coverage_project.json` (repo root).
  A 2026-05-29 coverage export is tracked and asserts ~98% total coverage; the
  live suite is 90.39%. Anyone trusting the checked-in file sees a number ~8 pp
  too high.
  Why it matters: data-integrity/reproducibility — frozen evidence that can be
  mistaken for the current gate result.
  Suggested fix: remove `coverage_project.json` from git (and regenerate via the
  `--cov` gate, not a committed dump); add any coverage dump patterns to
  `.gitignore`.

- **MEDIUM 3 — Generated artifacts are not bit-reproducible across days.**
  Affected: `scripts/generate_manuscript_variables.py` (~line 472 emits
  `evidence_quality_as_of: date.today()`); `src/entotech/analysis.py`
  (`evidence_quality_audit`, `as_of=None` → `date.today()`);
  `src/entotech/evidence.py`; `data/methodology.yaml` (`source_stale_after_days`).
  Regenerating `variables.json` on a different calendar day changes its content,
  and the evidence "freshness" verdict silently moves as the clock advances.
  Why it matters: a dated publication bundle is not reproducible; the same
  committed source can produce different generated variables on different days,
  which is exactly the class of drift the framework is built to prevent.
  Suggested fix: thread one explicit snapshot `as_of` date (from
  `data/methodology.yaml` or a build flag) through the freshness audit and the
  emitted label so a release is anchored and reproducible.

- **MEDIUM 4 — The Lean formal-methods release gate is skip-only, not fail-loud.**
  Affected: `tests/test_formal_methods.py` (skips "Lake is not installed");
  `AGENTS.md` `lake build` step; `lakefile.lean`, `EntoTechFormal/Core.lean`.
  `lake` is not on PATH in this environment, so the one suite skip is the
  entire Lean lane, and it is a silent skip (not an xfail or a CI action).
  Why it matters: a broken `Core.lean` would pass the pytest gate unnoticed if
  Lean isn't provisioned; the documented "lake build" release gate is only
  verified manually.
  Suggested fix: make `lake build` a CI step that fails when Lean tooling is
  absent, or convert the skip into an explicit documented xfail with a warning.

- **MEDIUM 5 — `ruff format --check` is red while docs/ISA claim formatting is
  clean.**
  Affected: 13 files — `scripts/build_manuscript.py`,
  `scripts/generate_manuscript_variables.py`, and 11 under `src/` `tests/`.
  `uv run ruff check` passes (lint is green) and `mypy` passes, but `ruff format
  --check` reports 13 files would be reformatted, contradicting the repeated
  "ruff … clean" claim in ISA/iteration notes and the user's own
  check+format+mypy convention.
  Why it matters: the formatting convention is not enforced; a stated verification
  guarantee is stale.
  Suggested fix: run `uv run ruff format` over `src tests scripts` and commit, or
  drop the format guarantee from the docs.

### Minor

- **MINOR 1 — Dead test-only wrapper `_load_sector_overlaps`.**
  Affected: `src/entotech/corpus.py:348`.
  Thin one-line wrapper over `_load_sector_overlap_config`, unused in production
  and referenced only by tests as a seam.
  Why it matters: dead-code/architecture noise on the thin-orchestrator boundary.
  Suggested fix: remove or document as an intentional test seam (prefer exercising
  the real loader).

- **MINOR 2 — Template-render hook references a missing `preamble.md`.**
  Affected: `scripts/z_generate_manuscript_variables.py` (copies
  `manuscript/preamble.md` / `config.yaml`; `preamble.md` does not exist in the
  tree). The `.is_file()` guard silently skips it.
  Why it matters: a silently-skipped copy step in a non-release-documented hook is
  easy to forget when the manuscript gains a preamble.
  Suggested fix: confirm intent; if unneeded, drop the `preamble.md` copy branch.

- **MINOR 3 — Weak source-key cross-validation.**
  Affected: `_source_keys()` in `src/entotech/evidence.py` and
  `src/entotech/recalibration.py`.
  Any `[A-Z0-9_-]` token appearing anywhere in `99_references.md` (including prose
  mentions, not just definition headers) is accepted as a valid source key.
  Why it matters: a key mentioned only in prose, or a stray bracket, validates even
  when no real reference exists.
  Suggested fix: parse only the actual reference/bib entries to build the known-key
  set.

- **MINOR 4 — Loose URL validation.**
  Affected: `src/entotech/evidence.py` `_valid_url`.
  Accepts any http(s) URL with a non-empty host, including credentials/userinfo,
  localhost, and intranet hosts; no allow-listing.
  Why it matters: a mangled or misleading URL passes the required `source_url`
  contract.
  Suggested fix: enforce `https`, reject userinfo/credentials, optionally
  cross-check the host against the reference key's publisher.

- **MINOR 5 — Calendar-sliding freshness gate.**
  Affected: `src/entotech/analysis.py` `evidence_quality_audit` (default
  `as_of=date.today()`), `data/methodology.yaml` `source_stale_after_days`.
  As the wall clock crosses +365 days from a record's checked date, the Figure-34
  freshness summary silently flips from clean to stale on its own.
  Why it matters: intended behavior, but should be surfaced as a dated, explicit
  finding rather than a silent self-invalidation (follows from MEDIUM 3).
  Suggested fix: anchor to the same snapshot `as_of` used for the build label and
  emit the as-of date in the manifest.

- **MINOR 6 — Implicit figure-validator ordering dependency.**
  Affected: `scripts/render_figures.py` → `scripts/validate_figures.py`;
  `src/entotech/figure_quality.py` reads `<fig>.layout.json`.
  Running `validate_figures.py` without first re-rendering marks every figure's
  layout rubric `exists=False` → status fail. Order is documented only in
  `scripts/AGENTS.md`, not `docs/quickstart.md`.
  Why it matters: a reader following quickstart in isolation can get spurious
  figure failures.
  Suggested fix: note the render-before-validate dependency in `docs/quickstart.md`.

---

## Process note

`tasks.yaml` is managed live by the project/taskboard server (see its header) and
was not edited here. Its only open items are ento-6 and ento-12 (external
sign-off), which cannot be closed inside this workspace. The document-backed
backlog lives in this file.