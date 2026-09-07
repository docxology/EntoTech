# 2. Methodology — Configurable Data, Tested Engines, and Analytical Invariants

**Bottom line:** the numbers in this document are outputs of a tested machine, not
hand-typed assertions — every assumption is a labeled, editable input, and "the tests
pass" proves the math is correct, not that the assumptions are true.

The framework follows one rule: **data and assumptions are configuration, never
code.** Every quantitative input lives in `data/*.yaml`; the Python modules in
`src/entotech/` contain only calculations. This makes the whole analysis a tunable
spreadsheet-as-code.

This spine preserves the stable methodology entry point for cross-links and the native builder. Detailed methodology now lives in two adjacent modules: modeling/provenance/data files and engines/testing/analytics/invariants.

Modular methodology files:

- `02_methodology_01_modeling_provenance_and_data_files.md`
- `02_methodology_02_engines_testing_analytics_and_invariants.md`
