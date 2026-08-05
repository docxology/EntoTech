# EntoTech TODO and release backlog

- **Status:** LOCAL ENGINEERING CLOSED (release-ready). Single open item is
  external Cross-Forge/Advisor sign-off, which cannot be truthfully completed
  inside this workspace.
- **Owner:** DAF
- **Last reviewed:** 2026-08-04 (comprehensive completion pass, round 3)

This is the human-readable companion to `tasks.yaml`. A deepest hostile red-team
pass was run on 2026-08-04; its two validated findings are closed below. The only
remaining open item is external coordination that cannot be truthfully completed
inside this workspace.

## Completed — 2026-08-04 comprehensive completion pass (round 3)

A completion pass deep-scoped the entire open backlog, re-scanned all 8 axes over
surfaces not yet read (manuscript prose, docs, remaining data/tests, Lean core),
and implemented every actionable item:

- **MEDIUM 3 (closed) — '2 frontier' sector count was stale prose.**
  Affected: `manuscript/00_executive_summary.md`, `README.md`, and its root cause
  (a hand-typed count with no binding).
  Live `corpus.frontier_sectors()` returns exactly one frontier sector
  (`bioluminescent_novelty`); the exec-summary cell and README layout still said
  '2 frontier' (the manuscript elsewhere already reads it singular, e.g.
  §11.17 'frontier sectors (bioluminescent novelty)'). This is exactly the
  generated-number drift the framework exists to prevent, and it slipped past the
  audits because it was neither a placeholder nor in the stale-phrase list.
  Fix: added a derived `frontier_sector_count` variable in
  `generate_manuscript_variables.py`; the exec cell now uses
  `{{frontier_sector_count}}`; README corrected to '1 frontier'; and added
  `test_assembled_manuscript_frontier_count_matches_engine` binding the rendered
  cell to the live corpus so it can never drift again.

- **MINOR 3 (closed) — Dead duplicated methodology config surface.**
  Affected: `src/entotech/methodology.py`, `data/methodology.yaml`,
  `tests/test_methodology.py`, `tests/test_loader_validation_depth.py`.
  `methodology.evidence.depth_thresholds` (4 knobs: min_records / min_topics /
  min_source_types / min_high_confidence per sector) was loaded and exported as 4
  module constants but never consumed anywhere; the sector-depth audit actually
  reads the (duplicating) `data/sector_depth.yaml` thresholds. A dead, duplicated
  config surface contradicting the single-source-of-truth discipline.
  Fix: removed the dead `depth_thresholds` block from `methodology.yaml`, the
  4 fields/constants and loader schema from `methodology.py`, and the matching
  fixture blocks from the two methodology-loader test files (an unknown-key test
  was repointed to a live `evidence` key). Verified: whole suite + mypy + ruff +
  release gates all still green.

## Completed — 2026-08-04 continuation pass (session 2)

A follow-on hostile pass re-verified the 2026-08-04 fixes (full suite 554
passed, mypy green over the tree, both release gates, `lake build`) and added
two further validated findings, both closed here:

- **MEDIUM 2 (closed) — Figure byte-reproducibility was verified manually but
  never asserted in the suite.**
  Affected: `tests/test_figures.py`; ISA ISC constraints-pins the
  "seeded Monte Carlo runs are reproducible/deterministic across runs" claim and
  the review discipline lists "render twice -> byte-identical PNGs" as a
  verification step, but only file-existence / non-blank checks existed. An
  accidental unseeded RNG, time-stamped label, or nondeterministic ordering
  regression would pass silently.
  Fix: added `test_figures_render_byte_identical_across_runs`, which renders a
  seeded Fermi MC figure, the seeded aggregate-MC figure, and the pure-data
  provenance dashboard twice into separate dirs and asserts identical bytes.
  Confirmed deterministic live; guards the seed/determinism invariant.

- **MINOR 2 (closed) — `render_figures.py` cleaned stale `.png` but left stale
  `*.layout.json` sidecars.**
  Affected: `scripts/render_figures.py`.
  When a figure is retired from the registry, its readability sidecar lingered in
  `output/figures/` (disposable but accumulating cruft; asymmetric with the
  existing stale-PNG cleanup).
  Fix: the stale-cleanup loop now also removes `*.layout.json` files not in the
  registry's expected layout set.

## Completed — 2026-08-04 deepest hostile red-team pass

Both validated findings from this pass were implemented, verified (full suite,
mypy over the whole tree, both release-gate audits, and `lake build` green), and
regenerated outputs re-produced `output/manuscript.*` and 34+1 figures.

- **MAJOR 1 (closed) — Full-tree mypy is red, contradicting the documented
  "mypy clean" claim.**
  Affected: `scripts/generate_manuscript_variables.py` (lines 95/98, then 110/113
  once those were fixed); `src/entotech/evidence.py`.
  `uv run mypy src scripts tests` reported 2+ errors in
  `_build_historical_source_vars` (`int(record.value)` on an `object | None`, and
  `row["source_year"] < cutoff` on the untyped chronology dict). `uv run mypy src`
  was green, so the source-package claim held, but the full-tree convention the
  project documents ("mypy … green") and the operator's check+format+mypy habit
  were broken — a silent type-correctness gap in the historical-chronology path,
  where a non-numeric evidence `value` would surface only as a runtime
  `ValueError` inside generation, not at review time.
  Fix: added a typed, fail-loud `EvidenceRecord.value_as_int()` accessor in
  `evidence.py` (rejects bool/non-numeric/missing with a clear message) and used it
  in the chronology builder; typed the chronology rows as `HistoricalChronologyRow`
  (`TypedDict`, `source_year: int`) and the era-builder parameter. Now
  `uv run mypy src scripts tests` → **Success, 58 files**. Added 3 real tests
  (numeric coercion, bool/non-numeric rejection, missing-value rejection).
  Suite: **549 → 554 passed**; coverage unchanged at **92.02%**.

- **MINOR 1 (closed) — Visualization-scholarship URL validation lags evidence.**
  Affected: `src/entotech/visualization_scholarship.py` `_valid_url`.
  `evidence._valid_url` was hardened (MINOR 4, 2026-07-31) to reject embedded
  userinfo/credentials, but `visualization_scholarship._valid_url` only checked
  scheme+netloc, so a URL carrying credentials passed the ledger contract in one
  loader and not the other — an inconsistent validation surface on a shared
  honest-source invariant.
  Fix: `_valid_url` now rejects `username`/`password` userinfo, matching
  `evidence._valid_url`. Added a regression test. Live corpus has no such URLs, so
  no data change. `visualization_scholarship.py` stays **100%** covered.

Reviewed and intentionally left unchanged this pass (rationale preserved from
2026-07-31, still valid): `corpus._load_sector_overlaps` is a documented live test
seam; `scripts/z_generate_manuscript_variables.py`'s `preamble.md` copy is a
guarded no-op template hook; the calendar-sliding `date.today()` freshness checks
are correct for their purpose (a future checked/source date is always a defect)
and the reproducible `evidence_quality_as_of` is anchored to the methodology
`as_of` 2026-07-31 snapshot.

---

## Completed / Closed — 2026-07-31 implementation pass

All validated backlog items from the 2026-07-31 deepest hostile red-team pass were
implemented and verified (see the prior revision of this file for full detail).
Summary of resolutions:

- **MAJOR 1 / MEDIUM 2 — generated-artifact git hygiene.** `output/` (35 files)
  and `manuscript/_generated/` untracked (`git rm --cached`); `coverage_project.json`
  untracked; `.gitignore` extended with both, `*.layout.json`, and
  `coverage_project.json`. Source inputs remain the only tracked files.
- **MEDIUM 1 — coverage depth.** Added `tests/test_loader_validation_depth.py`
  (~60 mutation tests). Whole-suite coverage moved 90.39% → **92.02%**; the
  previously-low loaders rose (recalibration 76→81, methodology 80→87, corpus
  82→86, sectors 80→85, tech_tree 85→90, fermi 85→87, business_plan 88→91).
- **MEDIUM 3 / MINOR 5 — reproducible evidence snapshot.** Added an optional
  provenance-bearing `as_of` to `data/methodology.yaml`; `MethodologyConfig.as_of`
  + `EVIDENCE_AS_OF`; the evidence-quality audit and its `evidence_quality_as_of`
  label anchor to that snapshot (now 2026-07-31) instead of `date.today()`.
- **MEDIUM 4 — non-silent Lean gate.** Registered the `formal` pytest marker; the
  `lake build` test skips with an actionable reason, selectable via `-m formal`.
- **MEDIUM 5 — formatting.** `uv run ruff format` applied (13 files); full
  `ruff check` + `format --check` + `mypy` green.
- **MINOR 3 / MINOR 4 — loader validation hardening.** Source-key parsing matches
  only real `- **[KEY]**` definition bullets; URLs reject embedded
  userinfo/credentials.
- **MINOR 6 — docs.** `docs/quickstart.md` documents the render-figures →
  validate-figures ordering dependency.

## Completed / Closed — 2026-07-17 hardening pass (record)

Closed; verified in source, tests, and rendered outputs. Kept for the record:

- Strict schemas cover Tech Tree, learning curves, claims, recalibration,
  pairwise/higher-order overlap scenarios, Fermi models, business plans,
  projections, and sector metadata; unknown keys, duplicate identifiers, wrong
  types, non-finite values, invalid ranges, and invalid cross-references fail
  before calculations.
- The claim ledger has an explicit live derivation registry for every MODEL claim;
  corpus load fails closed on unsupported claims or value mismatches.
- Overlap analysis exposes pairwise deductions, higher-order addbacks, dependence
  scenarios, raw net, clamped net, and clamp activation (Fig 26 / variables /
  prose / tests bound to the same surface).
- Portfolio ranking sensitivity varies confidence weighting, risk floors,
  concentration caps, and shared-overlap dependence; rankings and normalized
  allocations are both reported and tested.
- Lean proves TAM/SAM/SOM ordering, scenario-band ordering, bounded overlap
  netting, portfolio weight conservation, provenance retention, and sector-depth
  completeness.
- Figure registry, method matrix, generated variables, List of Figures, manuscript
  assembly, rendered-output audits, and the 34+1 figures remain synchronized by
  release tests.

## Evidence and governance status (closed)

- Figure 34 freshness review completed 2026-07-17: zero records exceed the
  configured freshness threshold; no source refresh was justified. Source-type and
  confidence ranks remain review conventions, not truth probabilities.
- Vendor market figures remain `ESTIMATE`; citations remain traceability, not
  automatic validation. Any future quantitative change must enter YAML with
  provenance and update the claim/test/documentation contracts.

## Open backlog

### Major
- None. No proven correctness or security defect remains open; the engine and
  loaders are hardened and the full release sequence is green.

### Medium
- **MEDIUM (deferred, external) — Cross-Forge/Advisor sign-off.**
  Affected: `tasks.yaml` ento-6 / ento-12; publication process.
  Obtain external Cross-Forge/Advisor sign-off if the publication process still
  requires that lane. Not truthfully completable inside this workspace. After
  sign-off: archive the dated evidence snapshot and publish the regenerated
  manuscript bundle via the root `AGENTS.md` release sequence.

### Minor
- None currently open. (The 2026-08-04 MAJOR-1 typing gap and MINOR-1 URL
  inconsistency were actioned and closed this pass.)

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

No future task should promote an estimate to FACT, add a market number directly to
Python, or broaden the report without a YAML input, provenance record, test,
method metadata, and documentation update. Type-safety on `src` is now
independently enforced: keep `uv run mypy src scripts tests` green, not just
`uv run mypy src`.

## Process note

`tasks.yaml` is managed live by the project/taskboard server (see its header) and
was not edited here; its only open items are ento-6 and ento-12 (external
sign-off), which cannot be closed inside this workspace. The document-backed
backlog lives in this file.
