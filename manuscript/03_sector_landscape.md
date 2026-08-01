# 3. Cross-Sector Market Landscape and Evidence Depth

**Bottom line:** a **~${{total_market_2024_busd:.1f}}B** market in 2024 where the biggest sector (silk) is not the
fastest grower (feed) — so today's size and tomorrow's winners are different lists.

This section presents the whole EntoTech landscape on commensurable axes. All
figures are generated from `sectors.yaml`; see
[`_generated/variables.md`](_generated/variables.md) for the authoritative table.

## 3.1 Market Size and Growth by Sector (2024, ESTIMATE)

{{table:sectors}}

> **Gross vs. net.** The **~${{total_market_2024_busd:.1f}}B** total is a **gross sum** of per-sector figures. Some
> sectors monetize the same underlying activity — managed pollination and apiculture
> tech both sell into the bee economy; farming infrastructure sells *into* feed
> plants; biocontrol and vector control share Sterile Insect Technique programs — so
> a naive sum double-counts. Applying explicit pairwise and configured higher-order
> overlaps (`sector_overlap.yaml`, de-duplication ESTIMATEs) gives a **net 2024 market
> of **~${{net_total_market_2024_busd:.1f}}B** (`net_total_market_2024()`). The base
> scenario's raw value is **~${{overlap_base_raw_net_market_2024_busd:.1f}}B** and its
> clamped value is **~${{overlap_base_clamped_net_market_2024_busd:.1f}}B**; clamp
> activated: **{{overlap_base_clamp_activated}}**. Reporting the component surface
> makes the no-double-count assumption auditable rather than silent.

{{table:overlap_scenarios}}

{{figure:tam_overlap_waterfall}}

{{figure:sector_market_bar}}

Sectors are split into **established** (TRL ≥ 5, proven markets) and **frontier**
(flagged or TRL ≤ 4) — see the figure below.

{{figure:frontier_landscape}}

{{figure:market_composition}}

## 3.2 Sector Evidence-Depth Audit

The `ento-5` expansion adds a local sector-depth audit. It asks a narrower
question than the market table: for each sector, has the framework built enough
local analytical surface to support deeper due diligence? The score comes from
`analysis.sector_depth_audit()` and the MODEL-tagged conventions in
`data/sector_depth.yaml`: subsector coverage, Tech-Tree capability links, evidence
records, evidence-topic breadth, independent source-type breadth, strong-source
depth, projection coverage, Fermi uncertainty-model links, and business-plan
archetypes. It does **not** promote any market estimate, certify a sector, or make
an external audit/release claim.

The lowest-scoring live row (alphabetical tie-break when scores match) is
**{{sector_depth_weakest_sector}}** at **{{sector_depth_weakest_score_pct:.0f}}%**
of the local depth lanes. Across the corpus,
**{{sector_depth_complete_count}} of {{sector_depth_total_count}} sectors** clear
the current local depth lanes; **{{sector_depth_incomplete_count}}** sectors remain
incomplete under the generated audit. {{sector_depth_status_sentence}}

{{table:sector_depth}}

## 3.3 Growth vs. Maturity (CAGR vs TRL)

The bubble chart maps each sector by **CAGR (x)**, **TRL (y)**, and **2024 market
(bubble area)**. With high CAGR to the right and high TRL at the top, four quadrants
emerge:

- **High-growth, high-maturity (top-right) — the sweet spot:** Insect-Based Animal
  Feed ({{fastest_growing_cagr_pct:.0f}}% CAGR, TRL 8) and Farming Infrastructure sit here — fast growth on
  already-commercial technology.
- **High-growth, low-maturity (bottom-right) — the optionality plays:** Edible
  Insects, Vector Control, and the frontier sectors — steep slope but real execution
  and technology risk.
- **Low-growth, high-maturity (top-left) — the cash base:** Biocontrol and Managed
  Pollination (TRL 9, single-digit to low-double-digit growth) — the stable,
  cash-generative foundation of the bioeconomy.
- **Low-growth, low-maturity (bottom-left) — the show-me quadrant:** Insect Pharma
  (TRL 5, long clinical timelines) — sparse, and rightly so: low maturity without
  high growth is the least attractive corner.

{{figure:landscape_bubble}}

## 3.4 How to Read the Landscape

The largest 2024 market (Sericulture & Silk Biomaterials, $6.0B) is **not** the
fastest grower; the fastest grower (Insect-Based Animal Feed,
{{fastest_growing_cagr_pct:.0f}}%) is mid-sized today but the **largest projected
2035 market** (~${{fastest_growing_2035_busd:.1f}}B base) — a classic
crossover, where a smaller market growing fast overtakes a larger one growing slowly.
This single fact is why a snapshot of today's sizes is a poor guide to where capital
should go: an operator allocating across the portfolio has to weigh the near-term
cash thrown off by the mature sectors against the compounding of the high-CAGR
verticals that will dominate the later years. The [scenario
projections](07_market_projections.md) make that trade-off explicit, and the
[portfolio layer](11_portfolio_and_capital_allocation.md) turns it into allocation
weights.
