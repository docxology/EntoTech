# Testing Philosophy

The suite is expected to hold above the project's **≥90% coverage gate** and
follows five rules.

1. **No mocks.** Every test uses real numerical examples and real temp files. A
   `grep` guard (in `tests/test_provenance_integrity.py`) fails the build if the
   string `mock` appears anywhere in `tests/`.

2. **Hand-computed expectations.** Calculation tests assert against values worked out
   by hand, not against the code's own output. Examples: a product Fermi point equals
   the product of its mids (`320 × 0.02 × 3500 = 22400`); `irr([-100, 110]) == 0.10`;
   payback of `[-100, 60, 60] == 1 + 40/60`; PI `> 1 ⇔ NPV > 0`.

3. **Invariants are tested as failures, too.** A Tech-Tree cycle raises; a
   `TAM < SAM` raises; unordered scenario multipliers raise; a metric missing
   provenance raises; an out-of-range weight raises. The safety net is itself tested.

4. **The manuscript is bound to the engine.** `tests/test_manuscript_consistency.py`
   parses the §8.1 business-plan table, the §3.1 sector table, and the generated
   variables and asserts every cell against live corpus output — this caught an
   already-drifted payback cell during review. Because §3.1 and §8.1 are now
   auto-generated `{{table:…}}` includes and the headline numbers are `{{variable}}`
   placeholders, the consistency tests parse the *assembled* manuscript (and the
   build fails loud on any unresolved placeholder). `tests/test_figures.py` binds the
   figure registry to `render_all()` so the 33 body figures and captions stay in
   lockstep, and `tests/test_build.py` exercises the assembly/templating pipeline
   end to end.

5. **Traceability is audited as data.** `analysis.method_validation_matrix()` and
   `analysis.method_lane_coverage_summary()` bind each figure lane to engine
   methods, data inputs, and regression modules. `scripts/validate_figures.py`
   writes `figure_manifest.json`, and `scripts/audit_documentation_contracts.py`
   compares the manifest, generated variables, rendered prose, and public docs
   against the live analysis contract.

6. **Simulation precision is explicit.** Tests distinguish model uncertainty from
   finite-draw error: seeded reproducibility, Latin-hypercube strata, hand-computed
   MCSE, split-batch checks, and invalid-batch failures are exercised without mocks.

7. **Vague provenance is a failure.** `Provenance` rejects low-information source
   strings such as "domain estimate", "not sourced", and "[see dossier]". Tests
   assert both the parser behavior and the real YAML corpus, so source strings
   must name explicit source keys or a methodology-policy assumption surface.

## Why coverage % is not the headline

A green suite proves the code computes **what was specified** — not that the
specification (the seed assumptions) is **correct**. Likewise a `FACT` tag means the
citation supports the number, not that the number is the market's true value. The
manuscript states this explicitly (§9.2, §9.4). Tests are necessary, not sufficient;
the evidence layer is the reader's to supply by swapping sourced figures into
`data/*.yaml`.
