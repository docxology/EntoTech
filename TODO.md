# EntoTech TODO and release backlog

- **Status:** LOCAL ENGINEERING CLOSED (release-ready). Single open item is
  external Cross-Forge/Advisor sign-off, which cannot be truthfully completed
  inside this workspace.
- **Owner:** DAF
- **Last reviewed:** 2026-08-05 (comprehensive completion pass, round 3 —
  fresh hostile re-scan)

This is the human-readable companion to `tasks.yaml`. A fresh 8-axis hostile
re-scan was run on 2026-08-05 over the full tree (numerical engines, data/model
loaders, figure pipeline, scripts, docs/prose, tests, Lean core, release
sequence), the full release gate was executed end-to-end, and every validated
finding was implemented and closed below.

## Completed — 2026-08-05 comprehensive completion pass (this session)

- **MAJOR 1 (closed) — `render_figures.py` stale-`.layout.json` cleanup was a
  broken double-extension no-op that deleted live sidecars.**
  Affected: `scripts/render_figures.py`; built by the 2026-08-04 session-2
  MINOR-2 fix and left unverified end-to-end.
  `expected_layouts = {f"{name}.layout.json" for name in expected}` where every
  `name` *already* ends in `.png` — so it produced `fig.png.layout.json`, which
  never matches the real sidecar `fig.layout.json` (suffix *replaced*, per
  `figures._finalize_figure`'s `path.with_suffix(".layout.json")`). The cleanup
  loop therefore matched **nothing** and unlinked **every** `.layout.json` —
  including all live readability sidecars — on each render. It only appeared
  benign because `render_all()` immediately rewrites the live sidecars; on a
  partial render failure the whole readability surface is lost.
  Fix: factored `expected_layout_filenames()` (suffix-replacement naming) and
  used it in the cleanup; hardened the fragile
  `from entotech import figures` against `__init__.__all__` to the explicit
  `import entotech.figures as figures` (full-tree mypy was flagging the former).
  Verified end-to-end: dropped a stale `999_stale.png` + `999_stale.layout.json`,
  ran `render_figures.py`, confirmed the stale pair is removed while all 35 live
  sidecars survive with matching PNGs. Added two regression tests in
  `tests/test_build.py` (`test_render_figures_layout_cleanup_uses_suffix_replacement_naming`
  and `..._matches_finalize_figure_convention`) so the cleanup naming can never
  drift from the sidecar writer again.

- **MAJOR 2 (closed) — sector numeric inputs had no range/integrality checks.**
  Affected: `src/entotech/sectors.py` `_parse_sector` / `_parse_subsector`.
  `trl`, `market_size_2024`, and `cagr` were parsed only through `parse_metric`
  (finite + not-bool): a TRL of `12.5` silently truncated to `12`, a negative
  market or a `cagr < -1` flowed into `total_market_2024`, `projected()`, and the
  manuscript — a `Sector(trl=12.5, market=-500, cagr=-2)` constructed with no
  error. (The sibling `tech_tree.py` already enforced `trl ∈ [1,9]` integer.)
  Fix: `_validate_market_cagr` now requires `market >= 0` and `cagr >= 0`, and
  TRL must be an integer in `[1, 9]`, for sectors and subsectors. `cagr >= 0`
  (not merely `> -1`) is deliberate: the scenario-band machinery (bear/base/bull
  CAGR multipliers) is only well-defined for non-negative growth, so a negative
  CAGR inverts the band ordering and silently collapses or crashes the aggregate
  Monte-Carlo / scenario engines. Declining-market support is therefore a
  documented design constraint (scoped for owner decision in the backlog), and any
  negative value now fails closed at load. Added 5 real loader tests.

- **MAJOR 3 (closed) — `fig_evidence_quality` was date-dependent, breaking
  byte-reproducibility across days.**
  Affected: `src/entotech/figures.py` `fig_evidence_quality`.
  It called `an.evidence_quality_audit(corpus)` with no `as_of`, so the audit used
  `date.today()`; its `stale_record_count` annotations change whenever a record
  crosses the freshness boundary, making fig 34's pixels non-reproducible across
  days despite the `as_of`-injectable API being built for exactly that. Fix: the
  figure now pins `as_of=EVIDENCE_AS_OF` (the reproducible methodology snapshot,
  2026-07-31), consistent with the dated manuscript bundle. Regression test added.

- **MEDIUM 1 (closed) — duplicated Monte-Carlo / triangular sampling logic.**
  Affected: `src/entotech/fermi.py`, `src/entotech/analysis.py`,
  `src/entotech/simulation.py`.
  `FermiModel.monte_carlo`, `monte_carlo_comonotonic`, and
  `aggregate_projection_mc` each re-implemented the same triangular-band sampling,
  and `analysis` reached into `fermi`'s **private** `_triangular_ppf` — the exact
  place where the negative-CAGR collapse diverged across engines. Fix: moved
  `triangular_ppf` into `simulation.py` (public) and added a shared
  `sample_triangular(rng, low, mid, high, n, *, sampling, shared_u)` helper that
  preserves the RNG draw-order for both independence and comonotonic coupling and
  fails loud on an inverted (`low>mid`/`mid>high`) band instead of silently
  collapsing it. All three engines now use it; the private cross-module import is
  gone. Byte-reproducibility preserved (verified in-suite). Added
  `sample_triangular`/`triangular_ppf` unit tests.

- **MEDIUM 2 (closed) — Gordon terminal growth at/above the discount rate only
  failed lazily.**
  Affected: `src/entotech/business_plan.py` `load_business_plans`.
  A `terminal_method: gordon` plan with `terminal_growth >= discount_rate` passed
  the loader and only raised when the optional continuing-value ceiling was
  computed, while the truncated-floor headline silently returned. Fix: validate
  `discount_rate > terminal_growth` at load for gordon plans. Regression test added.

- **MEDIUM 3 (closed) — duplicated `_validate_meta` drifted across 9 loaders.**
  Affected: `src/entotech/config.py`, and the `_validate_meta` bodies in sectors,
  tech_tree, learning_curve, business_plan, claims, recalibration, projections,
  fermi, corpus. A guard added in one loader would never reach its siblings —
  contradicting the shared-validator discipline. Fix: added
  `config.validate_meta(raw, allowed_keys, path, *, string_keys, int_keys)` and
  made every loader delegate to it (behavior preserved; tests unchanged + green).

- **MEDIUM 4 (closed) — figure manifest never detected orphaned `.layout.json`
  sidecars, and a malformed sidecar hard-crashed the validator.**
  Affected: `scripts/validate_figures.py`, `src/entotech/figure_quality.py`.
  The manifest globbed only `*.png`, so orphan/leftover sidecars accumulated
  silently; and `layout_readability` did `json.loads(...)` with no schema check,
  so a malformed sidecar raised a `KeyError` that aborted the whole manifest
  build. Fix: the manifest now computes `stale_layout_filenames` (surfaced in the
  manifest + audit report and folded into `all_valid`), and `layout_readability`
  degrades gracefully — bad JSON / non-mapping / missing required keys fall back
  to the MISSING baseline with a diagnostic field instead of crashing. Also moved
  the global stale-PNG gate out of every per-figure `checks` (one unrelated orphan
  no longer marks all figures failed; staleness is a manifest-level gate).
  Regression tests added.

- **MINOR (batch, closed) — remaining loader hardening + dead-code removal.**
  - `sector_depth.yaml` Fermi-link rows are now validated (unknown keys rejected,
    `sector_ids` must be a non-empty list of strings, `rationale` a non-empty
    string) instead of silently ignoring `rationale`.
  - `methodology.yaml` `meta` is now validated (`{schema_version, note}`;
    `schema_version` must be an integer), previously accepted untyped.
  - Claim ledger string values must match a numeric singleton/range pattern —
    `"abc"`, `"1,,2"`, `"235-577-999"` fail closed instead of loading as a "range".
  - Projection `som <= adoption_ceiling` is enforced at load (an unattainable SOM
    under a logistic ceiling no longer loads silently).
  - `logistic_adoption` now shares the numerically-stable `_sigmoid` with
    `solve_logistic_floor` (single source, so the curve and its inversion cannot
    diverge); removed the redundant `ScenarioBand` end-ordering check (already
    covered by the pointwise check).
  - Removed dead helpers `projections.cagr_series` / `logistic_series` (no
    production callers, only their own tests).
  - `FermiModel.sensitivity` now applies `scale` to swing values (units match the
    headline) and documents the `sum`/`geometric` basis caveat.
  - `monte_carlo_diagnostics` gained an `absolute_mcse_target` floor so a
    near-zero-mean distribution with a tiny standard error is not spuriously
    flagged unconverged (new provenance-bearing knob in `data/methodology.yaml`).
  - Added a figure-registry sync guard (`_make_figure_entries` raises at import if
    the parallel caption/section/role/renderer/question/relationship dicts drift).

- **Design constraint recorded (owner decision, non-blocking).** `cagr >= 0` is
  now enforced at sector load. Declining market segments are valid market
  phenomena but are out of scope for the current framework's scenario-band
  machinery; supporting them would require sign-aware scenario ordering in
  `ScenarioBand` + `aggregate_projection_mc` and is scoped in the Open backlog
  for an owner decision if a declining sector is ever needed.

- **MEDIUM 2 (closed) — Fermi `sum`/`geometric` point estimate silently
  collapsed on a zero mid.**
  Affected: `src/entotech/fermi.py` `FermiModel.estimate()` /
  `estimate_mean()`.
  The geometric branch computed `exp(mean(log(mids)))`; a zero mid yields
  `log(0) = -inf` → `-inf` mean → `0.0` point estimate with only a runtime
  `RuntimeWarning` (no exception). `Factor` legitimately permits `mid == 0`
  (multiplicative zero is a real value under `combine="product"`), so the
  malformed geometric input was not caught at load and produced a silent,
  misleading zero instead of failing closed. No shipped model used a zero mid
  (verified: `zero_mid_factors = 0` across all `fermi_models.yaml` models), so
  this is a latent robustness gap, not a data error.
  Fix: added a fail-loud `_geometric_mid_value()` helper used by both geometric
  branches — it raises a clear `ValueError` on any non-positive mid while
  leaving the legitimate `product`/zero path unchanged. Added two real tests in
  `tests/test_fermi.py` (zero-mid geometric fails loud; `product` with a zero
  mid is still allowed).

  (Both fixes verified by the full release sequence: suite 560 passed at 92.05%
  coverage, `ruff check` + `format --check` clean, full-tree `mypy src scripts
  tests` green over 58 files via a clean run, both render/documentation audits
  0 findings, and `lake build` success.)

- **Confidence note on the re-scan.** A fresh fresh-read of the numerical
  engines (analysis, fermi, simulation, projections), the data/model loaders
  (corpus, sectors, tech_tree, business_plan, learning_curve, recalibration,
  claims, config, provenance), the figure/spine modules (figures, evidence,
  methodology, visualization_scholarship, rendering/validation scripts), the
  Lean core, and the scripts/docs/prose surfaces surfaced no further proven
  correctness, security, or data-integrity defect beyond the two above; the
  project remains release-green.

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
  registry's expected layout set. *(2026-08-05 note: this first implementation
  had the double-extension bug closed as MAJOR 1 above — the cleanup now works as
  intended.)*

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
- None currently open. (All validated findings from the 2026-08-05 fresh hostile
  re-scan of the numerical engines, data/model loaders, and figure pipeline were
  actioned and closed this pass.)

## Scoped for owner decision (non-blocking, not an open defect)

- **Declining-market support (optional).** `cagr >= 0` is enforced at sector load
  because the scenario-band machinery (bear/base/bull CAGR multipliers) and the
  aggregate Monte-Carlo are only well-defined for non-negative growth. If a
  declining market segment (e.g. a legacy pesticide sector) must ever be modeled,
  this requires an owner decision + sign-aware scenario ordering in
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
