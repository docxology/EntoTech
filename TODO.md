# EntoTech TODO and release backlog

- **Status:** LOCAL ENGINEERING CLOSED (release-ready). Single open item is
  external Cross-Forge/Advisor sign-off, which cannot be truthfully completed
  inside this workspace.
- **Owner:** DAF
- **Last reviewed:** 2026-12-09 (round 6 morphology, physical bounds, and
  vendor-source reconciliation; round 5 deepest review + internet-research
  refresh; round 4 hostile re-scan)

This is the human-readable companion to `tasks.yaml`. On 2026-08-05 a fresh
8-axis hostile re-scan was run over the tree (numerical engines, data/model
loaders, figure pipeline, scripts, docs/prose, tests, Lean core, release
sequence). The full gate was executed and every validated finding was
implemented and verified below. This pass also found and fixed a red release
gate that the previous round's "release-ready" claim had missed.

On 2026-12-09 a sixth pass added the bio-inspired morphology layer, the Lean
physical-bounds module, two figures, and the vendor-source reconciliation
ledger, then hardened the numeric engines and loaders fail-closed. The release
status is unchanged — **LOCAL ENGINEERING CLOSED** — and the only open item
remains the external Cross-Forge/Advisor sign-off.

## Completed — Round 6 (2026-12-09) morphology, physical bounds, and source reconciliation

The sixth pass added a bio-inspired capability layer and reconciled every vendor
market claim the corpus cites, without promoting a single vendor figure. The
release is still **LOCAL ENGINEERING CLOSED**; the external sign-off remains the
only open item.

- **Lean physical bounds (`EntoTechFormal/PhysicalBounds.lean`, new).** 16 proved
  identities — Euclidean area/volume scaling, constant-stress strength, beam
  bending stiffness, the square–cube gap, the Thompson flight-power residual,
  hexagon 120° and Plateau triple-junction arithmetic, the Q10 monotonicity
  lemma, and bilayer bending/curvature identities — plus the rhombic half-angle
  correction (`cos²θ = 1/3`, `sin²θ = 2/3`, `tan²θ = 2`) and the distinct
  obtuse/acute interior-angle cosines (`−1/3` / `+1/3`). The module proves
  geometry and algebra only; empirical exponents stay in YAML as ESTIMATE.
- **Tech Tree (6 new nodes).** `morphological_characterization`,
  `bioinspired_cellular_structures`, `passive_ventilation_architecture`,
  `structural_color_photonic`, `silk_chitin_nanomechanics`, and
  `developmental_morphogenesis_modeling` join the tree: now **36 nodes / 49
  edges / depth 7**, with the bio-inspired block grouped by epistemic status
  rather than product line.
- **Biomimetics register (`data/biomimetics.yaml`, new + loader).** Six
  morphology→capability principles (wasp comb, termite-mound ventilation,
  butterfly pigment patterning, silk β-sheet nanoconfinement, Drosophila
  morphogenesis, tracheal oxygen scaling) and 16 physical bounds. The loader
  binds theorem names to the Lean module, capability/sector links to the Tech
  Tree and sectors, and evidence keys to the evidence register; evidence now
  totals **182 records**.
- **Two new body figures (36–37).** `biomimetic_transfer` ranks the six
  principles by minimum linked capability TRL with evidence/sector annotations;
  `physical_scaling_bounds` separates exact scaling/angle identities from
  empirical exponents. The registry is now **37 body figures plus cover and four full-page visual abstracts**, and
  the figure contract, footer provenance, and sidecar `png_sha256` binding were
  extended to both.
- **Source reconciliation ledger (`data/source_reconciliation.yaml`, new +
  loader + `docs/market_source_reconciliation.md`).** 15 citation keys / 16
  URLs re-checked live and via Wayback on 2026-12-09: **9 accessible, 5 blocked,
  1 partial**. Corrections applied to FIBROIN, CHITOSAN, MDT, SMART-PEST, and
  BSF-CAPACITY (plus the POLLINATION-MKT base year). No vendor value was
  promoted to FACT and no market value changed.
- **Fail-closed hardening (9 review findings).** Numeric-domain guards across
  analysis/business-plan/projection/simulation, plus loader and figure-sidecar
  hardening (duplicate IDs, dangling capability/sector/evidence links, missing
  Lean theorem names, URL/date/schema negatives, and PNG↔sidecar fingerprint
  mismatches).
- **Tests.** New `tests/test_biomimetics.py`, `tests/test_source_reconciliation.py`,
  `tests/test_numeric_guards.py`, and `tests/test_loader_hardening.py` cover
  real registers, negative schema cases, theorem-name binding, and sidecar
  fingerprints; existing figure/manuscript/corpus tests were extended.
- **Manuscript.** New §5.6–5.9 (`05_tech_tree_01_bioinspired_capabilities.md`),
  §9.8 vendor-source reconciliation, and §10.7
  (`10_frontier_technologies_01_synthetic_morphology.md`).

## Completed — Round 5 (2026-08-05) deepest review + improvement pass

Three parallel hostile/review subagents (code, tests, docs) plus three web-research
subagents (FACT anchors, vendor markets, 2025-26 developments) ran on 2026-08-05;
every finding was trust-but-verified against source, implemented, and gated. The
full release sequence is green (92.6% branch coverage, audit gates 0 findings).

- **Code (6 fixes, all with regressions):**
  - P2 — removed the phantom `figures._build_time_to_tam_saturation_spec` entry from
    `analysis._SPEC_BUILDERS` (identifier of the round-4 cover-spec defect class; the
    previously-cited builder does not exist — figure 30 is built inline).
  - P3 — `claims` now rejects inverted disclosed ranges (`"577-235"`) at load.
  - P3 — `simulation.monte_carlo_diagnostics` gives the quantile-stability term the
    same absolute floor as the MCSE term, so a tightly-converged near-zero-mean
    distribution is no longer flagged unconverged forever.
  - P3 — `corpus.net_total_market_2024` fails closed (raises) when the
    `base_overlap` scenario is absent, instead of silently recomputing from a
    no-overlap fallback.
  - P3 — `projections.solve_logistic_floor` + `corpus.load` now guard the latent
    `market >= adoption_ceiling` case with a clear error.
  - P3 — `SectorRiskReturn.return_per_risk` and the frontier composite risk now use
    the floored `max(risk, risk_floor)` weighting basis, matching the allocation
    (behavior-preserving today; every real sector is above the floor).
  - P3 — `generate_manuscript_variables` fails loud if `methodology.as_of` is
    unconfigured, instead of silently falling back to the wall clock.
- **Tests (negative controls + regressions added):** parametrized recalibration-row
  validator scan (14 cases); claims loader negatives (empty, non-mapping, missing,
  blank, boolean, non-finite, inverted-range); learning-curve `_parse` negatives
  (non-mapping, missing/unknown, blank id/name, duplicate id); MCSE near-zero
  regression; claim-range, net-market fail-closed, logistic-floor, and
  return-per-risk regressions; rendered-output clean-checkout now skips when
  outputs are absent; a grouped figure `layout_readability` contract (13 renderers).
- **Docs/citations:** README + architecture module tables now list all 19 modules
  (evidence, methodology, figure_quality, project_paths, visualization_scholarship);
  the `z_generate_manuscript_variables.py` template hook is documented (it is
  invoked by exact name by the sibling template engine, so it is not an orphan);
  IPIFF capacity corrected to ~650 k t (factsheet) across dossier + references;
  Rabobank citation URL updated to the canonical knowledge page; README docs list,
  and ISA `updated` date fixed.
- **Data (internet-research grounded, all regenerated):** Alltech compound-feed
  anchor updated to 1.44 Bt (2025) on the 2026 survey (claim ledger + Fermi source
  strings + [ALLTECH-FEED-2026]); EPA termite sourcing corrected (USD 5 B is
  industry/USDA-derived, not EPA); dossier gained a full 2026-08-05
  internet-research refresh appendix recording every verified anchor, the vendor
  drift, and 2025-26 company/regulatory events.

## Applied — Round-5b "comprehensively proceed" follow-up (2026-08-05)

- **Vendor ESTIMATE refresh applied:** insect-farming-equipment anchor raised 900 ->
  1400 (the $1.1-1.8 B cluster: VMR insect-farming technology $1.2B, WiseGuy $1.68B,
  GMR $1.14B, DataIntelo $1.8B) with subsector rebalance (rearing_automation 850,
  genetics_breeding 550) and projections SOM update; minor vendor source strings
  refreshed (Mordor edible-insects low anchor, pollination horizon, Dataintelo
  smart-pest-traps). Regenerated; total 2024 market and net move accordingly.
- **Frontier tech-tree nodes added (speculative):** RNAi vector control (TRL 4),
  insect larval biomanufacturing (TRL 5), cultivated insect protein (TRL 3) — the
  tree is now 30 nodes / 39 edges; automated/robotic pollination and insect-welfare
  standards added as evidence-register records (deployment evidence, not market).
- **Milestone timeline figure 35** + `data/milestones.yaml` register + loader:
  renders the dated 2025-2026 facility/funding/regulatory/distress/deployment
  cohort record; manuscript 10.6 documents the new frontier nodes.
- **15 new evidence-register records + 15 reference keys** (Anvisa/Oxitec Wolbachia,
  FairGene BSF genetics, InnovaFeed realized throughput, Ynsect liquidation final,
  Protix-Tyson hold, Aspire receivership, Beewise Series D, Tebrio ramp, Nasekomo AI,
  Arugga robotic pollination, China BSF feed catalog, EU frass CMC-10, FDA GRAS rule,
  BSF genetics conversion gain). China lane kept as an honest gap (no market size).
- Still open and honest: defatted insect-meal spot-price index; China insect-feed
  market size; full plant-level utilization beyond the partial records now registered.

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
files); the released 37 body figures + cover with captioned registry; and the
two release-gate audits (`audit_rendered_outputs.py --check`,
`audit_documentation_contracts.py --check`) that reject render-hostile prose,
stale phrases, and method/figure traceability drift. Those gates were re-run
green in this pass as part of the full release sequence.

## Open backlog

- **Publication packet (local ready, external pending).** The native edition's
  local publication packet is complete and its audit reports zero local
  findings: `uv run python scripts/audit_publication_readiness.py --check`. The
  handoff record is `docs/publication_readiness.md`, with citation metadata in
  `CITATION.cff`. Cross-Forge/Advisor sign-off, DOI assignment, and archive
  deposit remain external actions outside this workspace and are not claimed as
  done.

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

## Workflowz review — 2026-11-10

No actionable finding survived this bounded read-only review. Inspected the visible project guidance, README, existing TODO/tasks board excerpts, Python/dependency pins, package/path definitions, representative loader and validation code, manuscript/render/audit code, orchestration scripts, and behavioral tests enumerated in the review evidence. The packet contained 6 project files and excerpts from 18 source files (15 marker excerpts) out of 65 source candidates and 140 total files; it did not expose every source line, full data corpus, Lean implementation, lockfile, CI configuration, or generated release artifacts, and no commands were run. This is not an independent confirmation of the existing release-ready claim. Re-review on a concrete failing test/audit/build probe or a source change affecting the reviewed loaders, numerical engines, manuscript/figure pipelines, runtime pins, or release contracts.
