# Testing Philosophy

The suite is required to hold above the project's **≥90% coverage gate** and
follows six rules. Treat the exact coverage percentage as a run artifact from
`pytest --cov`, not a hand-maintained documentation claim.

1. **No mocks.** Every test uses real numerical examples and real temp files. A
   `grep` guard (in `tests/test_provenance_integrity.py`) fails the build if the
   string `mock` appears anywhere in `tests/`.

2. **Hand-computed expectations.** Calculation tests assert against values worked out
   by hand, not against the code's own output. Examples: a product Fermi point equals
   the product of its mids (`320 × 0.02 × 3500 = 22400`); `irr([-100, 110]) == 0.10`;
   payback of `[-100, 60, 60] == 1 + 40/60`; PI `> 1 ⇔ NPV > 0`.

3. **Invariants are tested as failures, too.** A Tech-Tree cycle raises; a
   `TAM < SAM` raises; unordered scenario multipliers raise; a metric missing
   provenance raises; an evidence record with a bad URL, bad tag, unknown sector,
   unknown capability, duplicate id, empty register, or typo'd field raises; the
   sector-depth audit rejects unknown Fermi models, unknown sectors, duplicate
   links, and unprovenanced thresholds; an out-of-range weight raises. The safety
   net is itself tested.

4. **The manuscript is bound to the engine.** `tests/test_manuscript_consistency.py`
   parses the §8.1 business-plan table, the §3.1 sector table, and the generated
   variables and asserts every cell against live corpus output — this caught an
   already-drifted payback cell during review. Because §3.1 and §8.1 are now
   auto-generated `{{table:…}}` includes and the headline numbers are `{{variable}}`
   placeholders, the consistency tests parse the *assembled* manuscript (and the
   build fails loud on any unresolved placeholder). `tests/test_figures.py` binds the
   figure registry to `render_all()` so the figure count and captions stay in lockstep,
   validates the generated manifest/contact sheets/rubric audit and section/role List
   of Figures, `tests/test_evidence.py` binds the evidence register to real temp YAML
   and real references, `tests/test_visualization_scholarship.py` does the same for
   the statistical-graphics source ledger, and `tests/test_build.py` exercises the
   assembly/templating pipeline end to end.

5. **The visual argument is method-bound.** `analysis.method_validation_matrix()`
   enumerates the decision lanes, engine methods, data inputs, body figures, and
   regression-test modules. Figure 4 is generated from that table, and tests require
   the matrix to cover every numbered body figure exactly once.
   `analysis.method_lane_coverage_summary()` then compresses each lane into
   figure/method/input/test counts for Figure 40, and
   `analysis.statistical_visualization_audit()` audits those same lanes against
   statistical-graphics disclosure channels for Figure 41. Figure 42 is the
   provenance companion: it maps each validated scholarship source to the
   disclosure channel it governs. Figure 43 uses
   `analysis.visualization_scholarship_standard_summary()` to rank each standard
   by source breadth and disclosure-channel coverage. Figure 44 uses
   `analysis.statistical_visualization_lane_strength()` to quantify the source and
   standard depth behind each method lane's active disclosure channels. Figure 45
   uses `analysis.visualization_disclosure_channel_summary()` to compare source,
   standard, and lane depth for each disclosure channel. Figure 46 uses
   `analysis.visualization_scholarship_gap_priorities()` to rank standards whose
   source or disclosure-channel support is still thin, or to render a no-live-gap
   monitor when the configured thresholds are clear. Tests bind all seven visual
   QA matrices back to the engine or source-ledger rows.

6. **Documentation contracts are executable.** `scripts/audit_documentation_contracts.py`
   checks that required docs exist, stale public phrases stay removed, generated
   method variables match `analysis.method_validation_matrix()`, rendered prose still
   names Figure 4, Figure 40, Figure 41, Figure 42, Figure 43, Figure 44, Figure 45, and Figure 46 as method-grounded artifacts, and
   `figure_manifest.json` carries method lane, engine, input, and test metadata for
   every rendered figure.

7. **Sector depth is local and generated.** `analysis.sector_depth_audit()` is tested
   against `data/sector_depth.yaml`, the live corpus, generated variables, and the
   assembled manuscript table. The audit is a local coverage/worklist surface, not a
   promotion of ESTIMATE market priors into external validation claims.

8. **Formal methods stay structural.** `lake build` compiles the Lean 4 scaffold in
   `EntoTechFormal/`, and `tests/test_formal_methods.py` scans the formal sources for
   proof placeholders or custom axiom declarations. These proofs cover generic
   invariants such as provenance preservation, TAM/SAM/SOM transitivity, low/mid/high
   band ordering, and sector-depth lane completeness; they do not certify any market
   assumption as true.

## Why coverage % is not the headline

A green suite proves the code computes **what was specified** — not that the
specification (the seed assumptions) is **correct**. Likewise a `FACT` tag means the
citation supports the number, not that the number is the market's true value. The
manuscript states this explicitly (§9.2, §9.4). Tests are necessary, not sufficient;
the evidence layer is the reader's to supply by swapping sourced figures into
`data/*.yaml` and by adding non-market scientific/regulatory facts to
`data/evidence_register.yaml`.
