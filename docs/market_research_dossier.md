# EntoTech Market-Research Sourcing Dossier

> Compiled 2026-05-29 via multi-agent deep web research (5 parallel analysts,
> WebSearch + WebFetch). Every figure below was retrieved from a source that was
> actually opened or returned by search; hallucinated citations are treated as a
> catastrophic failure. Confidence reflects whether the page was **fetched
> directly** (HIGH) vs **search-snippet only** (MED) vs **wide vendor dispersion /
> pre-commercial** (LOW). This dossier is the provenance backbone for the
> ESTIMATE→FACT swaps applied to `data/*.yaml`; full citations live in
> `manuscript/99_references.md`. A 2026-06-04 evidence-governance and
> recalibration pass added source freshness, sector-topic evidence coverage,
> frontier-diligence ladders, and an explicit prior→current decision register in
> `data/recalibration_decisions.yaml`. That pass revised seven optimistic seed
> metrics, held two reviewed frontier metrics, and added official/primary anchors
> from APHIS, USDA/NASS, FDA, CDC, WHO, IPIFF, USDA screwworm readiness,
> International Sericultural Commission, FAOSTAT/UNdata, ClinicalTrials.gov, and
> peer-reviewed PubMed/PMC reviews. A subsequent provenance pass expanded the
> evidence register and added a sector-level residual-gap worklist. The
> 2026-06-05 source-provenance refresh added four more official anchors: WHO
> vector-borne disease burden, EPA biopesticide registration, FDA animal-food
> ingredient premarket pathways, and USDA/NASS 2026 honey operating-base data.
> A same-day method-validation pass then bound the visual argument to
> `analysis.method_validation_matrix()`, so Figure 4 now lists the tested engine
> methods, data inputs, figure ranges, and regression-test modules behind every
> decision lane. A same-day documentation-contract pass added
> `scripts/audit_documentation_contracts.py` so the docs, generated method variables,
> rendered method-grounding prose, and source-keyed figure manifest are audited
> against the same matrix. The subsequent 2026-06-05 source-gap closure pass added
> six more FACT records: APHIS live-insect permitting, EU CORDIS ChitinBioPlastic,
> a peer-reviewed edible-insect acceptance review, a peer-reviewed proactive
> biocontrol review, a 2026 PLOS Pathogens honey-bee colony-loss study, and a
> Gallai pollination-value evidence-register row. These records support interpretation and value
> recalibration, but a market value still remains ESTIMATE unless a primary source
> pins the exact scope.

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
| EU insect PAP feed authorisation | Aquaculture via Regulation 2017/893; poultry and swine via Regulation 2021/1372 | EUR-Lex, Commission Regulation (EU) 2021/1372 | HIGH |
| EU novel-food authorised insects | Authorised insect foods include yellow mealworm, migratory locust, house cricket, lesser mealworm/buffalo worm, and UV-treated mealworm powder authorised 20 Jan 2025; 5 more under EFSA review | European Commission, food.ec.europa.eu | HIGH |
| Edible-insect consumers worldwide | **≥ 2 billion** people; 1,900+ species | FAO Forestry Paper 171 (2013) | HIGH |
| Maggot debridement therapy (MDT) | **USD 14–16 M** (2024–25), 8.6–10.3% CAGR | Mordor ($15.5 M, 2025); Grand View ($14.3 M, 2024) | MED-HIGH |
| Total global silk market | **USD ~21–24 B** (2024–25), 7–9% CAGR | Fortune Business Insights ($24.09 B, 2025, 9.2%) | HIGH (fetched) |
| Biomedical silk fibroin | **a few-hundred-$M market** (~$300–490 M), ~11–12% CAGR | DataIntelo (single vendor; figure varies across fetches) | MED (single dynamic vendor) |
| Vector control market (total) | **USD 21.72 B** (2024) → 29.80 B (2029), 6.5% | MarketsandMarkets (fetched) | HIGH |
| Termite control market | **USD 5.89 B** (2025) → 8.54 B (2031), 6.39% | Mordor (fetched); US damage ~$5 B/yr (EPA) | MED-HIGH |
| Pest control services (incumbent scale) | Rollins FY2024 revenue **USD 3.388708 B** (+10.3%); termite/ancillary revenue **USD 688.186 M** | Rollins Inc. 2024 Form 10-K (fetched) | HIGH |
| Beneficial insects (macrobials) | **USD 0.88 B** (2023) → 1.63 B (2028), 13.2% | MarketsandMarkets (fetched) | MED-HIGH |
| Biocontrol permit gate | PPQ 526 permit required for importation, interstate movement, and environmental release of biological-control organisms | USDA APHIS Biological Control Organism Permits (last modified 2026-05-11) | HIGH |
| Biocontrol program gate | APHIS PPQ imports, screens, develops, releases, implements, monitors, and transfers biological-control technologies | USDA APHIS Biological Control Program (last modified 2025-11-13) | HIGH |
| EU insect PAP production forecast | IPIFF member survey shows conditional insect feed product/PAP growth toward roughly **650k tonnes by 2030** | IPIFF European insect feed market factsheet v2 (2023) | MED-HIGH |
| US honey-production base | **2.597 M** honey-producing colonies; **USD 361.517 M** honey value of production (2024) | USDA NASS *Honey* (2025) | HIGH |
| Medical maggots clearance | FDA 510(k) **BK251209**, decision date **2004-01-12** | FDA Substantially Equivalent 510(k) Device Information | HIGH |
| Medical maggots clinical trial | Randomized, triple-masked, phase III multicenter trial record with **120** actual participants | ClinicalTrials.gov NCT01211236 | HIGH |
| Sericulture geographic footprint | Silk is **<0.2%** of the global textile market; production base spans **>60** countries | International Sericultural Commission statistics page | HIGH |
| FAOSTAT cocoon-production lane | Official silk-worm cocoon production time-series with 57 countries or areas and observations through 2021 | UNdata / FAOSTAT item 1185 | HIGH |
| Wolbachia regulation | EPA regulates Wolbachia-mosquito use; state/local authorities approve release | CDC, *Mosquitoes with Wolbachia* (2024) | HIGH |
| Screwworm sterile-fly infrastructure | USDA readiness page says production will approach **~500 M sterile flies/week** and lists up to **USD 100 M** Grand Challenge funding | USDA APHIS Screwworm.gov (last modified 2026-06-04) | HIGH |

## General evidence-register anchors (not market-size priors)

These records support diligence gates and manuscript interpretation. They are kept
outside `sectors.yaml` unless they directly pin a market/CAGR/TRL input. The
source-freshness summary and evidence-coverage matrix in `analysis.py` turn this
register into an auditable review surface rather than a prose appendix.

| Anchor | Source | Diligence use |
| --- | --- | --- |
| EFSA insect food/feed risk frame | EFSA (2015), risk profile related to production and consumption of insects as food and feed | Treat substrate, species, life stage, processing, and intended use as safety gates for feed/food scale-up. |
| EU insect novel-food authorisations | European Commission novel-food authorisations page | Separate permission for specific species/forms from proof of consumer pull. |
| 2025 global feed denominator | Alltech 2025 Agri-Food Outlook | Frame insect meal as a substitution wedge inside a 1.396-billion-tonne feed system. |
| EU insect PAP authorisation | Commission Regulation (EU) 2021/1372 | Treat aquaculture, poultry, and swine feed permission as real cleared gates while keeping ruminant feed and substrate expansion as separate risks. |
| BSF meal cost-down model | WWF/Tesco *Future of Feed* report | Use the GBP 490/t 2030 BSF concentrated-protein-meal estimate as parity-path evidence, not as today's spot-price FACT. |
| FAO entomophagy baseline | FAO Forestry Paper 171 | Separate historical/cultural legitimacy from near-term Western repeat demand. |
| US pollination service economics | USDA ERS/NASS 2024 Cost of Pollination | Anchor managed pollination as paid service revenue, distinct from crop-dependence value. |
| IPBES crop-output dependence | IPBES 2016 pollination assessment | Keep the USD 235–577 B crop-dependence band separate from paid pollination-service revenue. |
| IFFO fishmeal production estimate | IFFO, 2025 marine-ingredient production commentary | Use the 5.6 Mt fishmeal denominator as the premium protein target insect meal must displace. |
| Rabobank insect-protein demand forecast | Rabobank 2021 insect-protein outlook | Treat the 500k t/yr by 2030 figure as an external forecast to stress, not as measured demand. |
| Insect-farming investment and capacity model | Rethink Priorities (2024) | Add capital-cycle realism: just under USD 2 B disclosed investment, median 221k t dried-insect capacity by 2030, and explicit failure caveats. |
| Rollins incumbent pest-control revenue | Rollins 2024 Form 10-K | Anchor incumbent pest-service scale and termite/ancillary revenue before treating acoustic/EMF abatement as a wedge. |
| Wolbachia deployment scale | World Mosquito Program impact page | Treat Wolbachia as deployed public-health technology while keeping revenue capture separate. |
| Male-Wolbachia suppression trial | *New England Journal of Medicine* (2026) | Split vector-control diligence into efficacy, permission, deployment, and payer model. |
| Insect chitin/chitosan review | Aguilar-Toala et al. (2024), *Biomimetics* | Support biomaterials optionality while keeping insect-derived chitosan market size as ESTIMATE. |
| BSF lipid/lauric-acid review | *Sustainability* (2023), MDPI | Treat lipid/lauric co-products as real technical optionality, while keeping standalone market size unsupported. |
| Termite damage/treatment frame | US EPA termite guidance | Treat structural pest control as a real loss-avoidance budget while keeping acoustic/EMF claims speculative. |
| USDA biological-control program frame | USDA NIFA Biological Control Program | Anchor biocontrol as an official IPM practice with classical, conservation, mass-production, and periodic-release modes. |
| India sericulture production scale | Government of India PIB / Ministry of Textiles (2025) | Anchor conventional sericulture scale while keeping biomedical/recombinant silk submarkets separately estimated. |
| Global sericulture footprint | International Sericultural Commission statistics | Keep silk framed as a tiny textile-share category with broad rural footprint and concentrated Asian production, not a broad textile TAM. |
| FAOSTAT cocoon-production time-series | UNdata / FAOSTAT item 1185 | Use as official historical production data, not as a current 2024 market-value pin. |
| Silk-fibroin tissue-engineering review | Li & Sun (2022), *Molecules* | Support biomedical silk optionality through material properties and scaffold formats while leaving market size ESTIMATE. |
| Firefly luciferase biotechnology platform | Fallon et al. (2018), *eLife* | Support bioluminescence engineering optionality while preserving the novelty-products market as speculative. |
| Bioluminescent biosensors in drug discovery | Kelly & Yang (2024), *Biosensors* | Treat bioluminescence as a research-tool platform first, not proof of scaled consumer living-light demand. |
| Bioluminescent systems review | Fleiss & Sarkisyan (2019), *Current Genetics* | Add a technical caution: many natural bioluminescent systems remain undercharacterized. |
| Engineered-organism regulatory gate | USDA APHIS "Am I Regulated?" | Treat modified-organism introduction as a permissioned pathway before living-light or GM-vector deployment claims. |
| Maggot therapy phase III trial record | ClinicalTrials.gov NCT01211236 | Separate MDT's clinical/device evidence from speculative insect-AMP drug discovery. |
| APHIS biocontrol permit gate | USDA APHIS Biological Control Organism Permits | Treat movement/release of biocontrol organisms as a formal regulatory gate, not a casual logistics step. |
| APHIS biocontrol program release/monitoring | USDA APHIS Biological Control Program | Support biocontrol as a real public program while separating practice legitimacy from exact market size. |
| IPIFF PAP capacity forecast | IPIFF European insect feed market factsheet | Recalibrate insect-feed/infrastructure growth toward a conditional 650k-tonne EU PAP forecast rather than older 870k-tonne shorthand. |
| USDA honey and colony base | USDA NASS *Honey* and *Honey Bee Colonies* reports | Ground apiculture technology in an operating colony/income base rather than pure smart-hive vendor projections. |
| FDA medical-maggots 510(k) | FDA BK251209 | Hold insect-pharma TRL at a blended 5: MDT is cleared, but AMPs and broader bioactives remain pre-commercial. |
| CDC/WHO vector-control frame | CDC Wolbachia page; WHO Global Vector Control Response | Recalibrate vector-control growth toward regulated public-health deployment instead of software-like private-market capture. |
| USDA screwworm SIT infrastructure | USDA APHIS Screwworm.gov | Treat SIT as real infrastructure and readiness capacity while keeping standalone SIT revenue unsupported. |
| WHO vector-borne disease burden | WHO vector-borne diseases fact sheet (26 Sep 2024) | Ground vector-control need in official disease burden (>700k annual deaths) without converting public-health burden into private-market TAM. |
| EPA biopesticide registration | EPA biopesticides page | Treat biopesticide, microbial, PIP, and pest-control product claims as permissioned products, not just biological mechanisms. |
| FDA animal-food ingredient pathways | FDA Animal Food Ingredients page (current 23 Jan 2026) | Add the US feed-ingredient premarket review lane to insect-feed diligence alongside EU PAP authorisation. |
| USDA 2026 honey operating base | USDA NASS *Honey* (released 13 Mar 2026) | Refresh apiculture facts with official 2025 production, pollination income, and labor data while keeping smart-hive revenues ESTIMATE. |
| APHIS live-insect permit boundary | USDA APHIS Insects and Mites page | Add live-organism movement, display, GM, and vector-permit boundaries to bioluminescent novelty products before any consumer living-light revenue is modeled. |
| EU ChitinBioPlastic project | European Commission CORDIS project 101108572 | Support insect chitin/bioplastic optionality with an official development project while keeping commercial revenue estimates separate. |
| Edible-insect acceptance review | Alhujaili, Nocella & Macready (2023), *Foods* | Treat consumer acceptance, disgust/neophobia, familiarity, visibility, and taste as commercialization gates for edible insects. |
| Proactive biocontrol review | Hoddle (2024), *BioControl* | Add peer-reviewed host-specificity, release-readiness, and horizon-scanning constraints to beneficial-insect release claims. |
| Honey-bee colony-loss pathogen study | Lamas et al. (2026), *PLOS Pathogens* | Ground apiculture and managed-pollination technology need in pathogen/vector pressure without converting colony loss into direct technology revenue. |
| Gallai pollination valuation | Gallai et al. (2009), *Ecological Economics* | Keep global insect-pollination ecosystem-service value separate from paid pollination services and smart-hive revenue. |

## Sector-by-sector triangulation (used to set `source`/`confidence`/`tag`)

### Insect-based animal feed
- **Insect feed market:** Mordor (fetched) $1.28 B (2025) → $2.84 B (2031), **14.18% CAGR**; "animal-feed insect protein" $2.53 B (Credence); insect protein all-uses $0.57 B (Polaris) – $1.53 B (MRF). BSF = 61.6% of feed market (Mordor). BSF market specifically $3.96 B by 2033 @ ~31% (Meticulous, press release).
- **Volume anchor (most credible):** Rabobank "No Longer Crawling" (Feb 2021) — demand 500,000 t/yr by 2030 (aqua 200k, pet 150k, poultry 70k, swine 30k).
- **BSF meal price:** ~$2,000–3,500/t (Global Seafood Alliance, MDPI shrimp-diet studies); modeled production cost ~£490/t (~$615/t) at scale (Tesco/WWF).
- **Regulatory gate:** EU insect PAP is authorised for aquaculture (2017) and for
  poultry/swine under the 2021 feed-ban amendment; ruminant use and broader
  substrate permission remain separate gates.
- **US feed-ingredient gate:** FDA's 2026 animal-food-ingredient page adds a
  separate US diligence lane: intended-use animal feed ingredients must clear the
  appropriate food-additive, GRAS, investigational-file, or animal-food ingredient
  consultation pathway. This supports regulatory realism but does not pin a market
  value.
- **Verdict:** sector value $1,500 M held as ESTIMATE (mid of $1.0–2.5 B vendor range); CAGR recalibrated from 28% to **25%** after adding Rabobank, Rethink Priorities, and IPIFF capacity discipline. Confidence medium.

### Edible insects (human food)
- $0.99 B (Mordor) – $1.35 B (GVR) – $1.9 B (Meticulous/IMARC) for 2024; CAGR 13–30%. High-cluster $3.6–3.9 B likely conflates feed+food.
- Cricket flour standalone: **no consensus** — vendor estimates span $39 M–$420 M. Kept ESTIMATE/low.
- **Verdict:** sector $1,200 M ESTIMATE (defensible mid-low); CAGR recalibrated from 26% to **22%** because EU permission and FAO consumption baselines do not prove repeat Western demand. EU-approval + FAO 2 B consumers remain FACT drivers.

### Biological control & beneficial insects
- Two scopes: macrobials standalone ~$0.9–1.0 B (M&M, fetched) vs broad biological control ~$4.0 B (Mordor, includes microbials). Macrobials = 97.7% of Mordor's biocontrol revenue (scope artifact — do not average).
- SIT: **no standalone market figure**; only USDA $8.5 M screwworm facility capex.
- Official practice anchor: USDA NIFA frames biological control as deliberate use
  of natural enemies and includes mass production plus periodic release, which
  supports the practice category but not a precise market size.
- APHIS adds two harder gates: PPQ 526 permits for movement/release of regulated
  organisms, and a PPQ program that releases, implements, monitors, and transfers
  biological-control technologies through in-house work and cooperative agreements.
- **Verdict:** sector recalibrated from $3,000 M to **$1,800 M** to keep the
  corpus scoped to macrobials/living beneficial insects plus services/SIT
  optionality, not the broad microbial-heavy biological-control market. CAGR 13%
  remains well-supported.

### Managed pollination
- Market ~$2.5 B (BusinessResearchInsights, 4.0% CAGR) – $3.4 B; $12.3 B outlier discarded.
- Economic value: Gallai €153 B, IPBES $235–577 B (now FACT anchors in the Fermi).
- USDA receipts >$400 M (US), almond $181/colony.
- USDA/NASS honey and colony records add the operating base: 2.597 M
  honey-producing colonies and $361.5 M honey value of production in 2024.
- The 2026 USDA/NASS *Honey* report updates the operating base: 116 M lb of US
  honey production from 2.41 M honey-producing colonies in 2025, pollination
  income of $225 M, and 27,000 apiary workers. This is a current operating-base
  anchor, not evidence that precision-beekeeping adoption has already occurred.
- **Verdict:** sector $2,500 M ESTIMATE; CAGR recalibrated from 9% to **6%** to
  reflect a mature paid-service market. Fermi fee-addressable model remains
  FACT-anchored to the IPBES dependence bounds (deficit and fee-capture factors
  remain ESTIMATE).

### Sericulture & silk biomaterials
- Total silk ~$21–24 B (Fortune, fetched). Technical/biomedical is a SUBSET. Biomedical fibroin ~$300 M (DataIntelo) — **seed value of $1,800 M was ~6× too high → corrected to 300, ESTIMATE** (single-vendor syndicated figure, so not FACT-grade per the "sourced ≠ FACT" rule). Recombinant silk $0.4–2.4 B (60× vendor spread; Reanin $9.6 B discarded). Players: Spiber, AMSilk, Bolt Threads, Kraig.
- Official production anchor: India Ministry of Textiles data report 38,913 MT of
  raw silk production in 2023-24 and identify India as the second-largest producer
  and consumer globally. This supports conventional sericulture scale, not
  biomedical-fibroin market size.
- Footprint and data-boundary anchors: International Sericultural Commission
  frames silk as less than 0.2% of the global textile market with a production base
  spread over more than 60 countries; UNdata/FAOSTAT provides the official cocoon
  time-series through 2021. These strengthen production context without pinning the
  2024 biomedical/recombinant subset.
- Technical-material anchor: Li & Sun (2022) support silk fibroin as a
  biocompatible, biodegradable scaffold material processable into films, mats,
  hydrogels, and sponges; this is material optionality, not a market-size FACT.
- **Verdict:** biomedical_fibroin corrected to 300 (ESTIMATE); sector source clarified as technical+biomedical+recombinant subset of the ~$21 B silk market.

### Insect-derived biomaterials & chemicals
- Total chitosan: $2–3 B (narrow product scope: IMARC/VMR/MRF) to $15–19 B (broad: GVR/Precedence). **~All crustacean-derived today**; insect-chitin is **pre-commercial** (academic only: MDPI, Nature Sci Reports). BSF lipids/lauric acid: no standalone $ figure — sits inside the BSF market; BSF larvae/prepupae lipid content can reach 57.8%, and a cited substrate study reports lauric acid at 32.4–57.4% of BSF larvae fatty acids (MDPI).
- Silk-fibroin peer-reviewed evidence now supports adjacent biomaterial logic, but
  it is not evidence that insect-derived chitosan or BSF-lipid revenue is broken
  out from crustacean chitosan, silk textiles, or insect-feed co-products.
- **Verdict:** sector kept ESTIMATE/low with cited scope note (insect share of a crustacean-dominated chitosan market).

### Insect-derived pharmaceuticals
- Insect AMPs: **pre-commercial, no market figure** (literature confirms production economics unresolved).
- **MDT: ~$14–16 M (Mordor/GVR converge) — seed value $250 M was ~16× too high → corrected to 15, ESTIMATE** (dual-vendor syndicated, not FACT-grade). BioMonde dominant in EU.
- FDA 510(k) BK251209 confirms a real medical-maggots device pathway with a
  2004 decision date. That supports MDT readiness but not a broad insect-drug
  revenue pool.
- ClinicalTrials.gov NCT01211236 adds the clinical-evidence lane: a completed
  randomized, triple-masked, phase III multicenter MDT trial with 120 actual
  participants. That improves MDT provenance but still does not expand the small
  MDT market into the broader insect-pharma/AMP estimate.
- Bee venom/apitherapy: $128 M–$1.25 B (cosmetics-driven, 10× spread).
- **Verdict:** maggot_therapy corrected to 15 (ESTIMATE); AMP subsector kept ESTIMATE/low with "pre-commercial" note.

### Vector control technology
- The headline GM-mosquito (Oxitec) and Wolbachia (World Mosquito Program, 15 countries) programs are **grant/philanthropy-funded public health, not commercial markets** (Gates ~$5.8 M+$18 M to Oxitec; Wellcome A$50 M, Gates $60 M to Monash). Total vector-control market $21.72 B (M&M, fetched) is the broad context (includes insecticides/nets).
- CDC frames Wolbachia mosquitoes as EPA-regulated, state/local-approved tools for
  reducing Aedes aegypti; WHO's GVCR keeps vector control inside integrated
  public-health practice. USDA screwworm readiness shows SIT infrastructure can be
  mission-critical, but that capacity is public response infrastructure, not a
  standalone private market.
- WHO's 2024 vector-borne disease fact sheet strengthens the need case (>700k
  annual deaths; dengue risk across >3.9 B people in over 132 countries). It does
  not change the revenue treatment: public-health burden still has to become a
  funded procurement lane before it can support a private market estimate.
- **Verdict:** tech-subset sector $1,200 M ESTIMATE with framing note
  (engineered/biological subset, much grant-funded); CAGR recalibrated from 14% to
  **11%**; $21.72 B broad vector-control context retained.

### Apiculture technology
- Smart-beehive market ~$130–190 M (2024) @ ~13% (GrowthMarketReports family — single publisher, treat MED-LOW). BeeHero >330k hives; Beewise BeeHome 24 colonies/unit, ~$400/mo/unit. USDA/NASS honey and colony records ground the installed operating base but do not pin smart-hive revenue.
- **Verdict:** sector $700 M ESTIMATE/low re-sourced; CAGR recalibrated from 16% to **14%**; note vendor data is single-publisher.

### Insect-farming infrastructure
- Equipment market ~$450 M (2024) @ 12.5% (Verified Market Reports). Cumulative disclosed investment into insect farming is just under **$2.0 B** to end-June 2024 (Rethink Priorities), but that same review's median model points to only ~221k tonnes of dried-insect capacity by 2030 and flags major failures/restructurings. IPIFF's member survey points to a conditional EU insect-feed/PAP forecast near **650k tonnes by 2030**, not the older 870k-tonne shorthand.
- **Verdict:** sector $900 M ESTIMATE re-sourced; CAGR recalibrated from 22% to **20%**; cumulative-funding + IPIFF capacity added as context.

### Structural & urban pest control
- Total pest control services ~$24.7–33 B (2024); Rollins FY2024 $3.388708 B in total revenue and $688.186 M termite/ancillary revenue (Form 10-K). Termite control $5.89 B (Mordor); US termite damage ~$5 B/yr (EPA). Smart-trap/IoT monitoring ~$1.0–1.5 B (2024) @ 7–12.6%. **Acoustic/EMF abatement: no market data exists — speculative frontier, stays speculative.**
- EPA and CDC IPM records now require the structural-pest thesis to be evaluated
  as an inspection, threshold, multi-control, and measurement workflow. This helps
  diligence reject one-off device narratives that do not integrate with service
  operations.
- **Verdict:** sector + smart_trap subsector re-sourced; frontier subsector unchanged (speculative).

### Bioluminescent & novelty insect products
- **No credible public market figure exists.** This is a frontier/novelty category
  (engineered-bioluminescence pets, educational rearing/optics kits) with no
  commercial-scale players; the nearest analogues are synthetic-biology novelty
  startups, educational-kit vendors, and insectariums. Peer-reviewed firefly
  genome/luciferase work and 2024 bioluminescent-biosensor reviews support the
  biotechnology platform, not consumer demand.
- The red-team constraint strengthened: a 2019 review reports that many natural
  bioluminescent systems remain undercharacterized, and APHIS modified-organism
  guidance turns living-light organism introduction into a biosafety/regulatory
  gate before any consumer-product thesis can be trusted.
  The $120 M seed is a domain ESTIMATE at `confidence: speculative`, TRL 3 —
  included for landscape completeness, not as a sourced market.
- **Verdict:** sector $120 M ESTIMATE/speculative; carried explicitly as frontier, no source claimed.

## Honest gaps (no credible public figure — NOT invented)

- Cricket-flour and insect-snack standalone market sizes (vendor estimates span an order of magnitude).
- Standalone SIT, parasitoid/predatory-mite sub-markets.
- Insect-derived chitin/chitosan and BSF-lipid standalone $ markets (pre-commercial / unbroken-out).
- Insect-AMP therapeutic market (pre-commercial).
- Acoustic/EMF termite abatement market (speculative frontier).
- Private-company revenues (Koppert, Biobest, BioMonde, Beewise, BeeHero, Ÿnsect plant capex).
- A defensible current spot-price index for *defatted* insect protein meal (biggest
  business-plan gap). Tesco/WWF gives a 2030 modeled cost path, not a current
  traded-price series.

## Scoped TODO backlog

These are the remaining source tasks after the 2026-06-12 verifier/provenance
hardening pass:

- **Insect-meal spot pricing** — find a repeatable current price series or a set of
  comparable contract disclosures; one-off listings and 2030 modeled costs are not
  enough to FACT-tag the business-plan price.
- **Standalone insect-chitin / BSF-lipid markets** — identify revenue disclosures
  or trade data that separates insect-derived products from crustacean chitosan and
  general BSF feed markets.
- **SIT and parasitoid/predatory-mite submarkets** — locate program budgets or
  commercial revenue disclosures that separate these from broad biocontrol/vector
  control.
- **Private-company revenues and plant economics** — replace press-release capacity
  claims with financial filings, restructuring documents, lender data, or audited
  accounts where available.
- **Frontier acoustic/EMF efficacy** — require field trials with false-positive/
  false-negative rates before any market sizing moves beyond speculative option
  value.
- **Residual generated sector-depth next-lane tasks** — the 2026-06-12 modeling
  pass added Fermi uncertainty models for bioluminescent novelty, insect pharma,
  insect biomaterials, sericulture biomaterials, vector-control technology, and
  biocontrol; added a managed-pollination business-plan archetype; and linked the
  existing EFSA production-method/substrate/process-control safety record to farming
  infrastructure. The live generated lane is now business-plan archetypes for
  bioluminescent novelty, insect pharma, insect biomaterials, sericulture
  biomaterials, vector-control technology, and farming infrastructure.

The ento-5 local sector-depth audit in `data/sector_depth.yaml` and
`analysis.sector_depth_audit()` is a separate internal coverage worklist. It tracks
which sectors have subsector, capability, evidence, projection, Fermi-model, and
business-plan coverage; it does not add market values, promote vendor estimates, or
make external audit/release claims.

### 2026-06-12 source spot-check

A fresh spot-check found useful leads but no source strong enough to close the
backlog above. Market-report pages now segment BSF protein meal, whole larvae,
hydrolyzed concentrates, and larvae oil (e.g.
[Future Market Insights, 2026](https://www.futuremarketinsights.com/reports/black-soldier-fly-protein-ingredients-market)),
but they still do not provide a repeatable traded spot-price series for defatted
insect meal. BSF and edible-insect vendor pages continue to disagree materially
on market size (for example [Market.us BSFL](https://market.us/report/black-soldier-fly-larvae-market/)
versus [Dataintelo BSFL](https://dataintelo.com/report/black-soldier-fly-larvae-bsfl-market)),
so these remain ESTIMATE anchors rather than FACT. Predatory-mite sources confirm
commercial use and product availability ([Acarologia/INRAE](https://www1.montpellier.inrae.fr/CBGP/acarologia/article.php?id=4275),
[Koppert](https://www.koppert.com/crop-protection/biological-pest-control/predatory-mites/)),
but did not close a clean submarket split from broad biocontrol. For acoustic/EMF
termite abatement, the visible field-evaluation literature still centers on
conventional localized treatments or detection/control comparators, not a robust
acoustic/EMF efficacy record suitable for market sizing (e.g. the California
Structural Pest Control Board drywood-termite field report:
<https://www.pestboard.ca.gov/howdoi/research/2009_field_rpt.pdf>).

## Sources fetched directly this session (HIGH confidence)

- Mordor Intelligence — insect feed, biological control, maggot debridement, termite control reports
- European Commission — novel-food authorisations
- Fortune Business Insights — silk market
- Precedence Research — chitosan market
- MarketsandMarkets — vector control; beneficial insects
- Rollins Inc. — FY2024 Form 10-K and financial results
- USDA ERS / NASS — Cost of Pollination (2024)
- Alltech — Global Feed Survey (via World-Grain); IFFO — fishmeal production
- EUR-Lex — Commission Regulation (EU) 2021/1372; WWF/Tesco — Future of Feed
- EFSA — insect food/feed risk profile; World Mosquito Program — impact page
- FAO — Edible Insects (Forestry Paper 171, 2013)
- US EPA — termite structural damage/treatment guidance
- Rabobank — insect-protein demand outlook; MDPI — BSF lipid/lauric-acid review
- InnovaFeed / Ÿnsect coverage (SalmonBusiness, Sifted); Rethink Priorities — insect-farming investment
- APHIS — biological-control permits/program and screwworm sterile-fly readiness
- USDA NASS — Honey and Honey Bee Colonies; CDC/WHO — Wolbachia and vector-control response
- FDA — medical maggots 510(k); IPIFF — European insect feed market factsheet
- USDA APHIS — live insect and mite permit boundaries; EU CORDIS — ChitinBioPlastic
- MDPI/Foods, Springer BioControl, PLOS Pathogens, and Gallai et al. — peer-reviewed
  consumer-acceptance, biocontrol, colony-loss, and pollination-valuation anchors
