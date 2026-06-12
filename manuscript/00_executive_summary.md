# Executive Summary

> **Provenance note.** Every quantitative figure in this document is generated
> from a configurable YAML corpus (`data/*.yaml`) and carries an explicit tag:
> **FACT** (externally sourced), **ESTIMATE** (domain-knowledge / triangulated
> assumption), or **MODEL** (computed by the framework). After the 2026-06-04
> scholarship and source-governance pass, **{{provenance_fact_pct}}% of sector metrics are FACT**,
> conservatively scoped to primary/regulatory sources (EU novel-food, USDA, GM/
> Wolbachia deployment records), with **further primary anchors** (Gallai 2009,
> IPBES 2016, USDA almond fees, Alltech feed tonnage, IFFO fishmeal, EFSA,
> EUR-Lex, India Ministry of Textiles, International Sericultural Commission,
> FAOSTAT/UNdata, Rollins filings, APHIS, CDC, WHO, FDA, ClinicalTrials.gov,
> WMP, NEJM, FAO, and peer-reviewed PubMed/PMC reviews) grounding
> the **Fermi factors, evidence register, and claim ledger** — listed in [§99 References](99_references.md);
> full triangulation in [`docs/market_research_dossier.md`](../docs/market_research_dossier.md).
> Vendor market-research figures stay ESTIMATE (cited, triangulated) because they
> disagree 5–15× across firms. This is not investment advice.

> **What this is.** A **diligence *framework*, pre-data** — the tested machinery
> that produces consistent projections, Fermi bands, business-plan economics, and
> figures *once fed real figures*. It is not a set of diligence *findings*; the
> NPV/IRR/TAM numbers below are **illustrative pipeline output**, not results to
> act on. A value-level FACT-swap grounds the point inputs but not the modeled
> ranges, growth rates, and independence assumptions
> (see [§6.4](06_fermi_estimation.md), [§9.2](09_risk_and_diligence.md)).

> **New here?** [§1.4 "How to read this document"](01_introduction.md) is a
> plain-language orientation: what the FACT/ESTIMATE/MODEL tags mean for you, why the
> *framework* matters more than any single *finding*, and where in the document to
> find the thesis, the numbers, and the caveats. Every specialist term is defined in
> the [Glossary](13_glossary.md).

**Entomology Technology (EntoTech)** is the cross-sector set of commercial and
scientific capabilities built on or around insects. This framework decomposes the
landscape into **{{sector_count}} sectors** (each with subsectors, players, business
models, and risk profiles — including **{{frontier_sector_count}} top-level frontier
sector**, **{{frontier_subsector_count}} frontier/speculative subsectors**, and
**{{frontier_capability_count}} low-TRL frontier capabilities**), connects them
through a **{{tech_tree_nodes}}-node capability Tech Tree**, and projects each sector
to **2035** under bear/base/bull scenarios — entirely from configurable,
test-covered calculations.

## Headline figures (generated; tags FACT / ESTIMATE / MODEL)

| Metric | Value | Tag |
| --- | --- | --- |
| Sectors analyzed | {{sector_count}} ({{frontier_sector_count}} top-level frontier sector; {{frontier_subsector_count}} frontier/speculative subsectors) | MODEL |
| Evidence records | {{evidence_records_count}} records ({{source_type_count_official}} official, {{source_type_count_peer_reviewed}} peer-reviewed, {{source_type_count_filing}} filing, {{source_type_count_program_report}} program-report, {{source_type_count_trade_report}} trade-report; {{stale_source_count}} stale) | FACT/ESTIMATE evidence layer |
| Highest residual evidence gap | {{highest_evidence_gap_sector}} (score {{highest_evidence_gap_score}}; {{live_source_gap_count}} live sector gap; {{field_product_proof_only_gap_count}} field/product-proof-only) | MODEL evidence-governance worklist |
| Recalibration decisions | {{recalibrated_metric_count}} metrics revised; {{held_recalibration_count}} reviewed and held | ESTIMATE governance |
| Aggregate market, 2024 (gross sum) | **${{total_market_2024_busd:.1f}}B** | ESTIMATE→MODEL (sum) |
| Aggregate market, 2024 (net of sector overlaps) | **${{net_total_market_2024_busd:.1f}}B** | MODEL (de-double-counted) |
| Aggregate market, 2035 (base, uncapped CAGR — optimistic upper rail) | **${{total_market_2035_base_busd:.1f}}B** | MODEL (CAGR projection) |
| Aggregate market, 2035 (TAM-capped — saturating lens) | **${{tam_capped_2035_busd:.1f}}B** | MODEL (min(CAGR, TAM)) |
| Fastest-growing sector | {{fastest_growing_sector}} ({{fastest_growing_cagr_pct:g}}% CAGR) | MODEL |
| Largest sector, 2024 | {{largest_sector_2024}} (${{largest_sector_2024_busd:.1f}}B) | MODEL |
| Tech Tree capabilities / dependencies | {{tech_tree_nodes}} / {{tech_tree_edges}} | MODEL |
| Longest capability chain (critical depth) | {{tech_tree_critical_depth}} | MODEL |
| Fermi: addressable insect-feed protein revenue (a *different* quantity — global feed-protein revenue insect meal could displace, **not** the sum of 2024 markets; anchored to Alltech tonnage and BSF price, not back-solved, so its nearness to the aggregate is coincidental scale, not a cross-check — do not add the two) | ${{fermi_feed_point_busd:.1f}}B point (P10 ${{fermi_feed_p10_busd:.1f}}B – P90 ${{fermi_feed_p90_busd:.1f}}B) | MODEL |
| Frontier example — acoustic/EMF termite abatement (Fermi) | ${{fermi_frontier_point_musd:.0f}}M point (P10 ${{fermi_frontier_p10_busd:.1f}}B – P90 ${{fermi_frontier_p90_busd:.1f}}B), speculative | MODEL |

![Executive visual summary](../output/figures/01_executive_visual_summary.png)

*Figure 1. Caption supplied by registry.*

![Sectors by 2024 market size](../output/figures/06_sector_market_bar.png)

*Figure 6. Caption supplied by registry.*

## What this framework delivers

1. **A configurable corpus.** Sectors, subsectors, the Tech Tree, Fermi models,
   projection knobs, and business plans all live in versioned YAML with
   provenance. Edit one CAGR and every downstream number, projection, and figure
   updates consistently.
2. **Tested calculations.** Every calculation — CAGR compounding, logistic
   adoption, TAM/SAM/SOM, Fermi Monte-Carlo, NPV/IRR/payback — is covered by
   no-mocks tests against hand-computed expected values, held above the project's
   **≥90% coverage gate**, with the manuscript's headline tables bound to the
   engine by regression tests so they cannot silently drift.
3. **Formal-diligence structure.** Sector deep-dives, a capability Tech Tree,
   Fermi bottom-up/top-down sizing, scenario projections, illustrative business
   plans, and a risk register.
4. **A portfolio-analysis layer.** Composite risk/return scoring, risk-adjusted
   capital allocation, corpus-level aggregate Monte-Carlo, CAGR-vs-logistic
   bracketing, computed Tech-Tree leverage, and comonotonic uncertainty bracketing
   (independence caveat turned into a computed pair of bounds — [§11](11_portfolio_and_capital_allocation.md), [§2.5](02_methodology.md)).
5. **Big, bold, reproducible visuals** — a generated cover graphical abstract plus
   {{figure_count}} numbered body figures generated deterministically
   from the data (body figures embedded with numbered captions; see the
   [List of Figures](#list-of-figures)), including a provenance
   dashboard (Figure 2), source-freshness heatmap (Figure 36), and source-mix/gap
   audit (Figure 37) plus the recalibration-delta chart (Figure 38) showing the
   live FACT/ESTIMATE/MODEL mix, per-sector confidence, evidence coverage, residual
   source priorities, and values changed by the latest source review.
   The method-validation matrix adds **{{method_validation_lane_count}} tested
   method lanes** covering **{{method_validation_figure_count}} body figures** and
   **{{method_validation_engine_method_count}} engine-method references** across
   **{{method_validation_data_input_count}} data-input families** and
   **{{method_validation_test_module_count}} regression-test modules**, so Figure 4
   confirms the visuals operate from named engine surfaces rather than disconnected
   illustration.

## The investment thesis in one line

EntoTech is a **circular-bioeconomy platform**: mass-rearing and bioprocessing are
the shared foundation (Tech Tree roots), and the highest-growth value accrues to
**feed, food, and infrastructure** (the picks-and-shovels), while **biocontrol and
pollination** provide the mature, cash-generative base.
