# manuscript

Manuscript/documentation sources of the EntoTech repository.

Part of the `entotech` EntoTech project.

## Contents

The `files` list in [config.yaml](config.yaml) gives the reading order. Keep it
in sync with every numbered Markdown file in this directory. The builder sorts
by numeric prefix and then by filename. The executive summary comes first,
followed by the generated List of Figures. Both editions and the release check
reject missing, extra, reordered, empty or template sections.

Files: `00_executive_summary.md`, `01_introduction.md`, `02_methodology.md`, `02_methodology_01_modeling_provenance_and_data_files.md`, `02_methodology_02_engines_testing_analytics_and_invariants.md`, `03_sector_landscape.md`, `04_sector_deep_dives.md`, `04_sector_deep_dives_01_feed_food_biocontrol_pollination.md`, `04_sector_deep_dives_02_silk_biomaterials_pharma_vector.md`, `04_sector_deep_dives_03_apiculture_infrastructure_pest_frontier.md`, `05_tech_tree.md`, `05_tech_tree_01_bioinspired_capabilities.md`, `06_fermi_estimation.md`, `07_market_projections.md`, `07_market_projections_01_reading_aggregate_scenarios_and_tam.md`, `07_market_projections_02_uncertainty_logistic_expected_value_and_saturation.md`, `08_business_plans.md`, `09_risk_and_diligence.md`, `10_frontier_technologies.md`, `10_frontier_technologies_01_synthetic_morphology.md`, `11_portfolio_and_capital_allocation.md`, `12_conclusion.md`, `13_glossary.md`, `14_acknowledgments.md`, `99_references.md`, `AGENTS.md`, `README.md`, `config.yaml`

## Front matter and figures

The PDF opens with a redesigned cover carrying a graphical abstract. Four
full-page visual abstracts follow on PDF pages 2–5, before the Contents; they are
front matter rather than numbered body figures and render to `output/abstracts/`.
The 37 numbered body figures render to `output/figures/`. The
[standalone build instructions](../quickstart.md#standalone-build) show how to
generate their catalog at `_generated/list_of_figures.md`. The reviewed
publication target is a 113-page PDF.

## Publication packet

The native edition's publication packet is audited by
[`scripts/audit_publication_readiness.py`](../../scripts/audit_publication_readiness.py),
which separates local findings from handoff actions. Citation metadata lives in
[`CITATION.cff`](../../CITATION.cff) and [`.zenodo.json`](../../.zenodo.json); the
assigned DOI is
[10.5281/zenodo.25130683](https://doi.org/10.5281/zenodo.25130683). The handoff
record is [`docs/publication_readiness.md`](../publication_readiness.md).

## Usage

Run the [standalone build](../quickstart.md#standalone-build) to assemble these
sections into the native Markdown, HTML, and PDF. The
[Template sidecar hook](../quickstart.md#template-sidecar) stages a separate
resolved manuscript tree.
