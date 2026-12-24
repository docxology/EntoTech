# Executive Summary — EntoTech Market, Capability, and Diligence Findings

> **Provenance note.** Every quantitative figure in this document is generated
> from a configurable YAML corpus (`data/*.yaml`) and carries an explicit tag:
> **FACT** (externally sourced), **ESTIMATE** (domain-knowledge / triangulated
> assumption), or **MODEL** (computed by the framework). After the 2026-05-29
> scholarship-grounding pass, **~3% of sector metrics are now FACT** (up from 0%,
> conservatively scoped to primary/regulatory sources: EU novel-food, USDA, GM/
> Wolbachia deployment records), with **further primary anchors** (Gallai 2009,
> IPBES 2016, USDA almond fees, Alltech feed tonnage, IFFO fishmeal, FAO) grounding
> the **Fermi factors and claim ledger** — listed in [References](99_references.md);
> full triangulation in [`docs/market_research_dossier.md`](../market_research_dossier.md).
> Vendor market-research figures stay ESTIMATE (cited, triangulated) because they
> disagree 5–15× across firms. The 2026-07-13 research refresh further tightens
> feed pricing, chitin/lipid, biocontrol, private-capacity, and acoustic/EMF
> absence boundaries without promoting weak vendor claims to FACT. This is not
> investment advice.

> **What this is.** A **diligence *framework*, pre-data** — the tested machinery
> that produces consistent projections, Fermi bands, business-plan economics, and
> figures *once fed real figures*. It is not a set of diligence *findings*; the
> NPV/IRR/TAM numbers below are **illustrative pipeline output**, not results to
> act on. A value-level FACT-swap grounds the point inputs but not the modeled
> ranges, growth rates, and independence assumptions
> (see the [interpretation of Fermi bands](06_fermi_estimation.md#sec-06-4)
> and the [data quality discussion](09_risk_and_diligence.md#sec-09-2)).

> **New here?** [how to read the provenance and models](01_introduction.md#sec-01-5) is a
> plain-language orientation: what the FACT/ESTIMATE/MODEL tags mean for you, why the
> *framework* matters more than any single *finding*, and where in the document to
> find the thesis, the numbers, and the caveats. Every specialist term is defined in
> the [Glossary](13_glossary.md).

**Entomology Technology (EntoTech)** is the cross-sector set of commercial and
scientific capabilities built on or around insects. This framework decomposes the
landscape into **12 sectors** (each with subsectors, players, business models, and
risk profiles — including a **frontier tier** of speculative, low-TRL technologies),
connects them through a **36-node capability Tech Tree**, and projects each sector
to **2035** under bear/base/bull scenarios — entirely from configurable,
test-covered calculations.

## Headline figures (generated; tags FACT / ESTIMATE / MODEL)

| Metric | Value | Tag |
| --- | --- | --- |
| Sectors analyzed | {{sector_count}} (incl. {{frontier_sector_count}} frontier) | MODEL |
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

{{figure:sector_market_bar}}

## What the Framework Delivers Across Evidence, Models, and Figures

1. **A configurable corpus.** Sectors, subsectors, the Tech Tree, Fermi models,
   projection knobs, and business plans all live in versioned YAML with
   provenance. Edit one CAGR and every downstream number, projection, and figure
   updates consistently.
2. **Tested calculations.** Every calculation — CAGR compounding, logistic
   adoption, TAM/SAM/SOM, Fermi Monte-Carlo, NPV/IRR/payback — is covered by
   real-input tests against hand-computed expected values, held above the project's
   **≥90% coverage gate**, with the manuscript's headline tables
   bound to the engine by regression tests so they cannot silently drift.
3. **Formal-diligence structure.** Sector deep-dives, a capability Tech Tree,
   Fermi bottom-up/top-down sizing, scenario projections, illustrative business
   plans, and a risk register.
4. **A portfolio-analysis layer.** Composite risk/return scoring, risk-adjusted
   capital allocation, corpus-level aggregate Monte-Carlo, CAGR-vs-logistic
   bracketing, computed Tech-Tree leverage, and comonotonic dependence-stress
   comparison (the independence caveat turned into a computed scenario pair —
   [portfolio and capital allocation](11_portfolio_and_capital_allocation.md#sec-11)
   and [cross-cutting methods](02_methodology_02_engines_testing_analytics_and_invariants.md#sec-02-5)).
5. **Big, bold, reproducible visuals** — a single cover graphical abstract on
   page 1, four full-page visual abstracts on PDF pages 2–5, then Contents,
   followed by 37 numbered body figures generated deterministically from the data
   (all embedded with numbered captions; see the generated List of Figures),
   including a provenance dashboard (Figure 18) showing the live
   FACT/ESTIMATE/MODEL mix and per-sector confidence. The cover and 37 body figures
   render to `output/figures/`, the four front-matter abstracts to
   `output/abstracts/`, and the assembled release is a 113-page PDF.
6. **A bio-inspired capability layer and physical-bounds register.** Six
   morphology-to-capability principles — wasp comb geometry, termite-mound
   ventilation, butterfly wing pigment patterning, silk beta-sheet nanoconfinement,
   Drosophila tissue morphogenesis, and tracheal oxygen scaling — carried as a
   capability-transfer register with Lean-proved scaling identities and
   provenance-tagged empirical exponents, explicitly not market claims
   ([bio-inspired capabilities](05_tech_tree_01_bioinspired_capabilities.md#sec-05-6)).

## The Analytical Thesis in One Line

EntoTech is a **circular-bioeconomy platform**: mass-rearing and bioprocessing are
the shared foundation (Tech Tree roots), and the highest-growth value accrues to
**feed, food, and infrastructure** (the picks-and-shovels), while **biocontrol and
pollination** provide the mature, cash-generative base.
