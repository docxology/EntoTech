# EntoTech Market-Research Sourcing Dossier

> Compiled 2026-05-29 via multi-agent deep web research (5 parallel analysts,
> WebSearch + WebFetch). Every figure below was retrieved from a source that was
> actually opened or returned by search; hallucinated citations are treated as a
> catastrophic failure. Confidence reflects whether the page was **fetched
> directly** (HIGH) vs **search-snippet only** (MED) vs **wide vendor dispersion /
> pre-commercial** (LOW). This dossier is the provenance backbone for the
> ESTIMATE→FACT swaps applied to `data/*.yaml`; full citations live in
> `manuscript/99_references.md`.

## Why most figures stay ESTIMATE even after sourcing

For nascent EntoTech niches, syndicated market-research firms (Grand View, Mordor,
MarketsandMarkets, Verified Market Reports, Precedence, IMARC, Data Bridge, …) size
the *same* market 5–15× apart because their scope definitions differ and their
methodologies are paywalled and unauditable. Honest practice is therefore to:

1. Report the **triangulated range** across ≥2 named sources, not a single number.
2. Tag a value **FACT** only when a peer-reviewed paper, government statistic, trade
   association, or SEC filing pins it (or ≥2 vendors converge tightly).
3. Keep wide-dispersion midpoints as **ESTIMATE** with a *cited* source string and a
   confidence that reflects the spread.

## Load-bearing primary citations (FACT-grade)

| Anchor | Value | Source (primary) | Confidence |
| --- | --- | --- | --- |
| Global value of insect pollination | **€153 B** (2005), = 9.5% of world ag food output | Gallai, Salles, Settele & Vaissière (2009), *Ecological Economics* 68(3):810-821 | HIGH |
| Annual global crop output *dependent on* pollinators (a dependence figure, not "at-risk loss") | **USD 235–577 B** | IPBES (2016) Assessment on Pollinators, Pollination & Food Production | HIGH |
| US almond pollination fee/colony | **USD 181** (2024); $209 projected (UC Davis) | USDA NASS *Cost of Pollination* (2024); UC Davis/West Coast Nut | HIGH |
| US pollination services spend | **> USD 400 M** on 1.728 M acres; almond receipts $325.8 M | USDA ERS *Cost of Pollination* (2024) | HIGH |
| Global compound feed production | **1.39 billion tonnes** (2024) | Alltech 14th Global Feed Survey (2024) | HIGH |
| Global fishmeal production | **5.6 Mt/yr**; price ~USD 1,400–1,720/t | IFFO (2024–25); Procurement Tactics / World Bank PFISHUSDM | HIGH / MED |
| EU novel-food authorised insects | **4 species** (yellow mealworm, migratory locust, house cricket, lesser mealworm/buffalo worm); UV-mealworm powder added 20 Jan 2025; 5 more under EFSA review | European Commission, food.ec.europa.eu | HIGH |
| Edible-insect consumers worldwide | **≥ 2 billion** people; 1,900+ species | FAO Forestry Paper 171 (2013) | HIGH |
| Maggot debridement therapy (MDT) | **USD 14–16 M** (2024–25), 8.6–10.3% CAGR | Mordor ($15.5 M, 2025); Grand View ($14.3 M, 2024) | MED-HIGH |
| Total global silk market | **USD ~21–24 B** (2024–25), 7–9% CAGR | Fortune Business Insights ($24.09 B, 2025, 9.2%) | HIGH (fetched) |
| Biomedical silk fibroin | **a few-hundred-$M market** (~$300–490 M), ~11–12% CAGR | DataIntelo (single vendor; figure varies across fetches) | MED (single dynamic vendor) |
| Vector control market (total) | **USD 21.72 B** (2024) → 29.80 B (2029), 6.5% | MarketsandMarkets (fetched) | HIGH |
| Termite control market | **USD 5.89 B** (2025) → 8.54 B (2031), 6.39% | Mordor (fetched); US damage ~$5 B/yr (EPA) | MED-HIGH |
| Pest control services (incumbent scale) | Rollins FY2024 revenue **USD 3.389 B** (+10.3%) | Rollins Inc. SEC/PR (fetched) | HIGH |
| Beneficial insects (macrobials) | **USD 0.88 B** (2023) → 1.63 B (2028), 13.2% | MarketsandMarkets (fetched) | MED-HIGH |

## Sector-by-sector triangulation (used to set `source`/`confidence`/`tag`)

### Insect-based animal feed
- **Insect feed market:** Mordor (fetched) $1.28 B (2025) → $2.84 B (2031), **14.18% CAGR**; "animal-feed insect protein" $2.53 B (Credence); insect protein all-uses $0.57 B (Polaris) – $1.53 B (MRF). BSF = 61.6% of feed market (Mordor). BSF market specifically $3.96 B by 2033 @ ~31% (Meticulous, press release).
- **Volume anchor (most credible):** Rabobank "No Longer Crawling" (Feb 2021) — demand 500,000 t/yr by 2030 (aqua 200k, pet 150k, poultry 70k, swine 30k).
- **BSF meal price:** ~$2,000–3,500/t (Global Seafood Alliance, MDPI shrimp-diet studies); modeled production cost ~£490/t (~$615/t) at scale (Tesco/WWF).
- **Verdict:** sector value $1,500 M held as ESTIMATE (mid of $1.0–2.5 B vendor range); CAGR re-sourced (range 14–31%, BSF-weighted). Confidence medium.

### Edible insects (human food)
- $0.99 B (Mordor) – $1.35 B (GVR) – $1.9 B (Meticulous/IMARC) for 2024; CAGR 13–30%. High-cluster $3.6–3.9 B likely conflates feed+food.
- Cricket flour standalone: **no consensus** — vendor estimates span $39 M–$420 M. Kept ESTIMATE/low.
- **Verdict:** sector $1,200 M ESTIMATE (defensible mid-low); EU-approval + FAO 2 B consumers added as FACT drivers.

### Biological control & beneficial insects
- Two scopes: macrobials standalone ~$0.9–1.0 B (M&M, fetched) vs broad biological control ~$4.0 B (Mordor, includes microbials). Macrobials = 97.7% of Mordor's biocontrol revenue (scope artifact — do not average).
- SIT: **no standalone market figure**; only USDA $8.5 M screwworm facility capex.
- **Verdict:** sector $3,000 M held but re-sourced with explicit scope note (macrobial $1 B ↔ broad biocontrol $4 B); CAGR 13% well-supported.

### Managed pollination
- Market ~$2.5 B (BusinessResearchInsights, 4.0% CAGR) – $3.4 B; $12.3 B outlier discarded.
- Economic value: Gallai €153 B, IPBES $235–577 B (now FACT anchors in the Fermi).
- USDA receipts >$400 M (US), almond $181/colony.
- **Verdict:** sector $2,500 M ESTIMATE; CAGR moderated toward 5–8% range; Fermi fee-addressable model FACT-anchored to the IPBES dependence bounds (the deficit and fee-capture factors remain ESTIMATE).

### Sericulture & silk biomaterials
- Total silk ~$21–24 B (Fortune, fetched). Technical/biomedical is a SUBSET. Biomedical fibroin ~$300 M (DataIntelo) — **seed value of $1,800 M was ~6× too high → corrected to 300, ESTIMATE** (single-vendor syndicated figure, so not FACT-grade per the "sourced ≠ FACT" rule). Recombinant silk $0.4–2.4 B (60× vendor spread; Reanin $9.6 B discarded). Players: Spiber, AMSilk, Bolt Threads, Kraig.
- **Verdict:** biomedical_fibroin corrected to 300 (ESTIMATE); sector source clarified as technical+biomedical+recombinant subset of the ~$21 B silk market.

### Insect-derived biomaterials & chemicals
- Total chitosan: $2–3 B (narrow product scope: IMARC/VMR/MRF) to $15–19 B (broad: GVR/Precedence). **~All crustacean-derived today**; insect-chitin is **pre-commercial** (academic only: MDPI, Nature Sci Reports). BSF lipids/lauric acid: no standalone $ figure — sits inside the BSF market; LA = 28–50% of BSF lipids (MDPI).
- **Verdict:** sector kept ESTIMATE/low with cited scope note (insect share of a crustacean-dominated chitosan market).

### Insect-derived pharmaceuticals
- Insect AMPs: **pre-commercial, no market figure** (literature confirms production economics unresolved).
- **MDT: ~$14–16 M (Mordor/GVR converge) — seed value $250 M was ~16× too high → corrected to 15, ESTIMATE** (dual-vendor syndicated, not FACT-grade). BioMonde dominant in EU.
- Bee venom/apitherapy: $128 M–$1.25 B (cosmetics-driven, 10× spread).
- **Verdict:** maggot_therapy corrected to 15 (ESTIMATE); AMP subsector kept ESTIMATE/low with "pre-commercial" note.

### Vector control technology
- The headline GM-mosquito (Oxitec) and Wolbachia (World Mosquito Program, 15 countries) programs are **grant/philanthropy-funded public health, not commercial markets** (Gates ~$5.8 M+$18 M to Oxitec; Wellcome A$50 M, Gates $60 M to Monash). Total vector-control market $21.72 B (M&M, fetched) is the broad context (includes insecticides/nets).
- **Verdict:** tech-subset sector $1,200 M ESTIMATE with framing note (engineered/biological subset, much grant-funded); $21.72 B cited as context.

### Apiculture technology
- Smart-beehive market ~$130–190 M (2024) @ ~13% (GrowthMarketReports family — single publisher, treat MED-LOW). BeeHero >330k hives; Beewise BeeHome 24 colonies/unit, ~$400/mo/unit.
- **Verdict:** sector $700 M ESTIMATE/low re-sourced; note vendor data is single-publisher.

### Insect-farming infrastructure
- Equipment market ~$450 M (2024) @ 12.5% (Verified Market Reports). Cumulative VC into insect farming ~**$2.0 B** to mid-2024 (Rethink Priorities). IPIFF EU capacity: 122k MT (2025) → 870k MT (2030); EU sector investment > €1.5 B (2022).
- **Verdict:** sector $900 M ESTIMATE re-sourced; cumulative-funding + IPIFF capacity added as context.

### Structural & urban pest control
- Total pest control services ~$24.7–33 B (2024); Rollins FY2024 $3.39 B (SEC). Termite control $5.89 B (Mordor); US termite damage ~$5 B/yr (EPA). Smart-trap/IoT monitoring ~$1.0–1.5 B (2024) @ 7–12.6%. **Acoustic/EMF abatement: no market data exists — speculative frontier, stays speculative.**
- **Verdict:** sector + smart_trap subsector re-sourced; frontier subsector unchanged (speculative).

### Bioluminescent & novelty insect products
- **No credible public market figure exists.** This is a frontier/novelty category (engineered-bioluminescence pets, educational rearing/optics kits) with no commercial-scale players; the nearest analogues are synthetic-biology novelty startups, educational-kit vendors, and insectariums. The $120 M seed is a domain ESTIMATE at `confidence: speculative`, TRL 3 — included for landscape completeness, not as a sourced market.
- **Verdict:** sector $120 M ESTIMATE/speculative; carried explicitly as frontier, no source claimed.

## Honest gaps (no credible public figure — NOT invented)

- Cricket-flour and insect-snack standalone market sizes (vendor estimates span an order of magnitude).
- Standalone SIT, parasitoid/predatory-mite sub-markets.
- Insect-derived chitin/chitosan and BSF-lipid standalone $ markets (pre-commercial / unbroken-out).
- Insect-AMP therapeutic market (pre-commercial).
- Acoustic/EMF termite abatement market (speculative frontier).
- Private-company revenues (Koppert, Biobest, BioMonde, Beewise, BeeHero, Ÿnsect plant capex).
- A defensible $/t price index for *defatted* insect protein meal (biggest business-plan gap).

## Sources fetched directly this session (HIGH confidence)

- Mordor Intelligence — insect feed, biological control, maggot debridement, termite control reports
- European Commission — novel-food authorisations
- Fortune Business Insights — silk market
- Precedence Research — chitosan market
- MarketsandMarkets — vector control; beneficial insects
- Rollins Inc. — FY2024 financial results (SEC/PR)
- USDA ERS / NASS — Cost of Pollination (2024)
- Alltech — Global Feed Survey (via World-Grain); IFFO — fishmeal production
- FAO — Edible Insects (Forestry Paper 171, 2013)
- InnovaFeed / Ÿnsect coverage (SalmonBusiness, Sifted); Rethink Priorities — insect-farming investment
