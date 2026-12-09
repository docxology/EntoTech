# EntoTech Market-Research Sourcing Dossier

> Compiled 2026-05-29 via multi-agent deep web research (5 parallel analysts,
> WebSearch + WebFetch). Every figure below was retrieved from a source that was
> actually opened or returned by search; hallucinated citations are treated as a
> catastrophic failure. Confidence reflects whether the page was **fetched
> directly** (HIGH) vs **search-snippet only** (MED) vs **wide vendor dispersion /
> pre-commercial** (LOW). This dossier is the provenance backbone for the
> ESTIMATE→FACT swaps applied to `data/*.yaml`; full citations live in
> `docs/manuscript/99_references.md`.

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
| US almond pollination fee/colony | **USD 209** (2025), up from $181 (2024) | USDA NASS *Cost of Pollination* report released Feb 2026 | HIGH |
| US pollination services spend | **> USD 400 M** on 1.728 M acres (2024); Region 6 & 7 almond pollination value $340.67 M (2025) | USDA ERS/NASS *Cost of Pollination* (2024-25) | HIGH |
| Global compound feed production | **1.44 billion tonnes** (2025; 2024 revised ~1.40 Bt) | Alltech 15th Global Feed Survey (2026 Agri-Food Outlook) | HIGH |
| Global fishmeal production | **5.6 Mt/yr**; price ~USD 1,400–1,720/t | IFFO (2024–25); Procurement Tactics / World Bank PFISHUSDM | HIGH / MED |
| EU novel-food authorised insects | **4 species** (yellow mealworm, migratory locust, house cricket, lesser mealworm/buffalo worm); UV-mealworm powder added 20 Jan 2025; 5 more under EFSA review | European Commission, food.ec.europa.eu | HIGH |
| Edible-insect consumers worldwide | **≥ 2 billion** people; 1,900+ species | FAO Forestry Paper 171 (2013) | HIGH |
| Maggot debridement therapy (MDT) | **USD 14–16 M** (2024–25), 8.6–10.3% CAGR | Mordor ($15.5 M, 2025); Grand View ($14.3 M, 2024) | MED-HIGH |
| Total global silk market | **USD ~21–24 B** (2024–25), 7–9% CAGR | Fortune Business Insights ($24.09 B, 2025, 9.2%) | HIGH (fetched) |
| Biomedical silk fibroin | **tens of millions** (live 54.0M 2025), 14.0% CAGR; older ~318–488M editions unverified | DataIntelo (single vendor; dynamic editions) | LOW (single dynamic vendor) |
| Vector control market (total) | **USD 21.72 B** (2024) → 29.80 B (2029), 6.5% | MarketsandMarkets (fetched) | HIGH |
| Termite control market | **USD 5.89 B** (2025) → 8.54 B (2031), 6.39% | Mordor (fetched); US damage ~$5 B/yr (EPA) | MED-HIGH |
| Pest control services (incumbent scale) | Rollins FY2025 revenue **USD 3.761 B**; termite/ancillary **USD 781.5 M** | Rollins Inc. FY2025 Form 10-K (fetched) | HIGH |
| Beneficial insects (macrobials) | **USD 0.88 B** (2023) → 1.63 B (2028), 13.2% | MarketsandMarkets (fetched) | MED-HIGH |

## Sector-by-sector triangulation (used to set `source`/`confidence`/`tag`)

### Insect-based animal feed
- **Insect feed market:** Mordor (fetched) $1.28 B (2025) → $2.84 B (2031), **14.18% CAGR**; "animal-feed insect protein" $2.53 B (Credence); insect protein all-uses $0.57 B (Polaris) – $1.53 B (MRF). BSF = 61.6% of feed market (Mordor). BSF market specifically $3.96 B by 2033 @ ~31% (Meticulous, press release).
- **Volume anchor (most credible):** Rabobank "No Longer Crawling" (Feb 2021) — demand 500,000 t/yr by 2030 (aqua 200k, pet 150k, poultry 70k, swine 30k). Alltech compound-feed base updated to **1.44 Bt (2025)** on the 2026 survey.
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
- USDA receipts >$400 M (US, 2024), with 2025 Region 6 & 7 almond fees at
  $209/colony and almond pollination value $340.67M.
- **Verdict:** sector $2,500 M ESTIMATE; CAGR moderated toward 5–8% range; Fermi fee-addressable model FACT-anchored to the IPBES dependence bounds (the deficit and fee-capture factors remain ESTIMATE).

### Sericulture & silk biomaterials
- Total silk ~$21–24 B (Fortune, fetched). Technical/biomedical is a SUBSET. Biomedical fibroin: DataIntelo's live page reports **54.0M (2025) → 200.19M (2035), 14.0%**, while older ~318–488M editions are unopenable and have no Wayback capture. The allocation is **60 (ESTIMATE, low confidence)**; the **seed value of $1,800 M** and the older few-hundred-$M figures are not promoted (single-vendor dynamic editions, so not FACT-grade per the "sourced ≠ FACT" rule). Recombinant silk $0.4–2.4 B (60× vendor spread; Reanin $9.6 B discarded). Players: Spiber, AMSilk, Bolt Threads, Kraig.
- **Verdict:** biomedical_fibroin corrected to 60 (ESTIMATE, low confidence) after the 2026-12-09 live page re-based to 54.0M/2025; sector source clarified as technical+biomedical+recombinant subset of the ~$21 B silk market.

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
- Equipment market ~$450 M (2024) @ 12.5% (Verified Market Reports). Cumulative VC into insect farming ~**$2.0 B** to mid-2024 (Rethink Priorities). IPIFF (Nov-2023 factsheet): EU insect-PAP capacity may reach c. 650k MT by 2030; EU sector investment > €1.5 B (2022).
- **Verdict:** sector $900 M ESTIMATE re-sourced; cumulative-funding + IPIFF capacity added as context.

### Structural & urban pest control
- Total pest control services ~$24.7–33 B (2024); Rollins FY2025 $3.761 B
  revenue and $781.5M termite/ancillary revenue (10-K). Termite control $5.89 B
  (Mordor); US termite damage ~$5 B/yr (industry/USDA-derived; EPA states
  billions in damage + >$2 B treatment spend). Smart-trap/IoT monitoring
  ~$1.0–1.5 B (2024) @ 7–12.6%. **Acoustic/EMF abatement: no market data exists —
  speculative frontier, stays speculative.**
- **Verdict:** sector + smart_trap subsector re-sourced; frontier subsector unchanged (speculative).

### Bioluminescent & novelty insect products
- **No credible public market figure exists.** This is a frontier/novelty category (engineered-bioluminescence pets, educational rearing/optics kits) with no commercial-scale players; the nearest analogues are synthetic-biology novelty startups, educational-kit vendors, and insectariums. The $120 M seed is a domain ESTIMATE at `confidence: speculative`, TRL 3 — included for landscape completeness, not as a sourced market.
- **Verdict:** sector $120 M ESTIMATE/speculative; carried explicitly as frontier, no source claimed.

## 2026-06-22 source-dossier closure pass

This pass attacks the prior "honest gaps" list rather than trying to polish it
away. The result is mixed: several lanes now have better anchors, but most still
do not deserve promotion to FACT.

- **Insect meal price and feed-plant economics:** no defensible public spot index
  for defatted insect protein meal was found. The better public anchors are a
  peer-reviewed shrimp-diet ROI band (BSFLM favorable around USD 2.00/kg and
  partially cost-competitive up to USD 3.50/kg) plus Rethink Priorities' modeled
  cost gap: fishmeal displacement needs roughly **< USD 1,600/t dried insects**,
  while modeled producers sit materially above that. Treat the $2,000-3,500/t
  band as a diet/ROI bracket, not as a commodity quote.
- **Chitin/chitosan and BSF lipids:** the old "no standalone market" statement
  was too broad. A single GrowthMarketReports page claims **USD 132.4 M** for
  insect chitin extract in 2024, but it is a thin vendor estimate, so it remains
  low-confidence ESTIMATE evidence. BSF oil is productized (EnviroOil), and the
  lauric-acid literature supports technical optionality, but no standalone BSF
  lipid/lauric-acid market index was found.
- **Biocontrol decomposition:** predatory mites now have a clearer public
  decomposition lane: Mordor reports **34.0%** beneficial-insect revenue share
  in 2024 and Fortune reports **USD 388.27 M** predatory-mite revenue in 2025.
  These are vendor estimates. Parasitoids remain unbroken-out. SIT has strong
  program/business-plan evidence, but the IAEA/IPPC source frames the historical
  funding model as overwhelmingly public/donor-led rather than a clean private
  standalone market.
- **Private-company economics:** the public record is still sparse. InnovaFeed's
  Decatur release supports planned scale (60 kt protein, 20 kt oils), but the
  2025 18-month pause means the plan cannot be cited as current output. Ÿnsect
  liquidation coverage and Rethink's distressed-investment share are now explicit
  downside anchors. Agronutris adds the same planned-capacity lesson: financing
  and Bühler's Rethel design capacity support an industrialization ambition, but
  the later rescue/safeguard report blocks any shortcut from nameplate tonnage to
  bankable output. Protix/Tyson support partnership and LLE capacity evidence,
  while current private revenue remains mostly undisclosed.
- **Acoustic/EMF pest-control claims:** FTC's ultrasonic-device warning is now a
  direct false-promise gate. Microwave termite work supports a high-energy
  thermal treatment mechanism, with energy-consumption drawbacks; electromagnetic
  induction termite work supports monitoring/detection, not abatement. The
  acoustic/EMF line therefore stays speculative and cannot absorb the smart-trap
  monitoring evidence as treatment efficacy.

## 2026-06-29 Perplexity scholarship refresh

This refresh did not justify promoting any syndicated market-size figure to FACT.
Its value is sharper timing and capture boundaries:

- **Novel food is a timed regulatory funnel, not a yes/no switch.** The EU insect
  approvals remain real, but a 2025 peer-reviewed analysis of 292 EU novel-food
  applications reports a mean **2.56 years** from submission to publication, with
  additional-data requests driving delay. Treat insect-food launches as financing
  and dossier-quality problems as much as consumer-demand problems.
- **Wolbachia has moved from deployed-program evidence toward formal global
  guidance.** WHO's 11 Jun 2026 update says VCAG had concluded epidemiological
  impact and that WHO is preparing a systematic review, operational manual, and a
  Guideline Development Group process, with recommendations anticipated in late
  2027. That strengthens the public-health efficacy lane but still does not
  create a private product TAM; commercial capture remains implementation,
  monitoring, rearing, and public-procurement services.
- **The insect-feed diligence boundary is unchanged.** Perplexity found no better
  public defatted BSF-meal spot-price index than the existing diet-ROI and
  modeled-cost anchors. Planned capacity, project pauses, and private-company
  revenue sparsity therefore stay central to the investment case.
- **Frontier pest control still separates monitoring from treatment.** Current
  public material continues to support smart traps and acoustic/EM sensing as
  detection and operational-efficiency tools, while ultrasonic/EMF abatement
  remains under FTC-style substantiation risk and cannot be described as proven
  structural-pest control.
- **Sustainability is conditional, not automatic.** Peer-reviewed BSF LCA evidence
  supports the circular-bioeconomy thesis only when substrate, drying energy,
  nitrogen emissions, process design, and oil/frass co-product displacement are
  specified. Do not let "insect protein" stand in for an LCA result.
- **Feedstock circularity has a legal boundary.** EU insect-PAP rules permit only
  lawful feed substrates and specified Category 3 animal by-products for
  feed-chain insects; manure, catering waste, and other prohibited feed materials
  are not investable inputs merely because BSF can digest them. Frass also needs
  regulated treatment before it becomes a fertiliser revenue stream
  [EU-INSECT-SUBSTRATES-2017][EU-FRASS-FERTILISER-2021].
- **Frass is a fertilizer product, not automatic margin.** Frass can carry real
  nutrient and soil-amendment value, but peer-reviewed evidence makes its quality
  substrate-, species-, treatment-, and rate-dependent. Composition work supports
  useful C/N supply but requires pathogen and trace-element QA
  [INSECT-FRASS-COMPOSITION-2024]; mealworm and BSF field trials support
  soil-fertility optionality while also showing that phosphorus loading,
  composting/stabilization, phytotoxicity, and local crop response determine value
  [MEALWORM-FRASS-FIELD-2025][BSF-FRASS-COMPOSTING-MAIZE-2025].
- **Food/feed safety is broader than allergy and substrate origin.** A
  peer-reviewed insect-food supply-chain analysis points to substrate hazards,
  processing, microbiology, heavy metals, mycotoxins, prion assumptions, species
  substitution, and feedstock fraud as separate diligence surfaces
  [INSECT-FOOD-SAFETY-FRAUD-2023]. "Approved ingredient" should not be read as
  commodity-grade process proof.
- **Edible insects carry allergen diligence.** EFSA allergenicity scholarship
  frames cross-reactivity with crustacean, mollusc, and dust-mite allergies as a
  real consumer-safety and labeling issue. This belongs beside disgust/acceptance
  in food diligence, not as a footnote after authorization
  [EFSA-INSECT-ALLERGENICITY-2019].
- **Food adoption evidence is format-specific.** Western acceptance improves for
  processed, familiar, less-visible insect ingredients, and tasting/information
  interventions can lift willingness to try. That is not the same as repeat
  purchase or mainstream demand; retail velocity by product format remains the
  missing commercial proof.
- **Biocontrol and pollination are IPM service businesses.** EPA pollinator BMP
  guidance turns timing, drift, bloom-stage applications, and managed-pollinator
  protection into commercial constraints and opportunities; the value is partly in
  compliance/advisory infrastructure, not only live insects or hives.
- **Gene-drive/vector control is governance-constrained.** WHO's GMM testing
  framework and gene-drive policy reviews make phased testing, ecological-risk
  assessment, community engagement, national biosafety readiness, and post-release
  monitoring part of the product path. Lab efficacy is not a commercial launch
  claim.
- **Vector-control need is rising, but revenue is policy-mediated.** WHO treats
  insecticide resistance as a threat to malaria-control gains, and Lancet
  Countdown dengue indicators show rising climatic suitability for *Aedes*
  transmission [WHO-MALARIA-INSECTICIDE-RESISTANCE-2026][LANCET-COUNTDOWN-DENGUE-2024].
  That supports surveillance and complementary tools, not automatic private TAM.
- **Mass-rearing and living products carry welfare and biosecurity optics.**
  Peer-reviewed insect-pain evidence is suggestive rather than universal, but it is
  strong enough to require a precautionary diligence lane for density, husbandry,
  killing method, containment, escape risk, and organism movement.
- **Mass-rearing also has worker-exposure and escape-control gates.** Official UK
  risk profiling makes insect processing a species-, batch-, substrate-, harvest-,
  and treatment-specific microbial/allergen control problem
  [FSA-EDIBLE-INSECT-RISK-2022]. Peer-reviewed Tenebrio occupational asthma
  evidence moves insect dust into plant EHS diligence
  [MEALWORM-OCCUPATIONAL-ASTHMA-2026], while industrial rearing scholarship frames
  non-native insect escape as a containment, quarantine, monitoring, and response
  problem [INDUSTRIAL-INSECT-INVASION-2020].
- **Biomaterials need indication-level translation.** Silk fibroin and insect
  chitosan have credible material-property literature, while recombinant silk,
  scaffold indications, and insect chitosan biomedical uses still need clinical
  validation, GMP consistency, regulatory classification, and offtake proof.
- **Insect AMPs need burden-linked triage.** WHO's AMR fact sheet supports a real
  unmet-need and pipeline-gap narrative [WHO-AMR-FACTSHEET-2024], but insect
  antimicrobial peptides should be scored by target pathogen, route, toxicity,
  stability, manufacturing, resistance risk, and reimbursement before any market
  optionality is credited.
- **Smart pest tech is an IPM workflow bet.** Peer-reviewed IPM scholarship keeps
  scouting, sampling, traps, thresholds, and recordkeeping at the center; AI, IoT,
  and remote sensing are useful only when field-validated and connected to a
  professional response workflow [IPM-MONITORING-AI-IOT-2024].
- **Structural pest tech splits into different operating sciences.** Bed bugs are
  resistance-aware public-health IPM [EPA-BED-BUG-IPM-2025]; stored-product pests
  are commodity, fumigation, and resistance-diagnostic workflows
  [STORED-GRAIN-PHOSPHINE-RESISTANCE-2024]; heritage/textile pests are
  preventive-conservation workflows built around trap maps, microclimate,
  quarantine, and object-safe nonchemical treatment [MUSEUM-HERITAGE-IPM-2015].

## 2026-06-30 Perplexity scale-up bankability refresh

This refresh did not change the modeled feed market size or CAGR. It added a
cleaner bankability boundary around industrial insect-feed capacity:

- **Accepted:** Bühler's official Agronutris Rethel release
  [BUHLER-AGRONUTRIS-RETHEL-2021] and the Mirova/Agronutris financing release
  [MIROVA-AGRONUTRIS-FINANCING-2021]. These support planned capacity, financing,
  site sequence, automation/process design, and supplier involvement.
- **Accepted with trade-report caution:** GlobalPETS' Agronutris rescue/safeguard
  report [GLOBALPETS-AGRONUTRIS-RESCUE-2025]. It is not an official court filing,
  but it is a dated operating-distress signal that belongs beside the planned
  capacity evidence.
- **Accepted as the stronger diligence boundary:** the peer-reviewed 2025
  critical review behind [INSECT-FARM-KPI-DATA-GAP-2025]. It does not add a
  market-size number; it explains why industrial KPI disclosure is the hard gate:
  public evidence remains small-scale and sparse, producer data are often private,
  actual-farm Western LCAs are rare, and mortality/contamination/pathogen risk is
  still material under waste-fed and high-density production.
- **Rejected for promotion:** broad biomass availability sources, generic insect
  nutrition trials, company homepages without output/profit data, CB
  Insights-style private-company financial summaries, and single-blog financial
  interpretations. They may be discovery leads, but they do not directly support
  a claim about bankable insect-feed capacity.

The resulting rule is simple: financing releases, plant-design tonnage, and
supplier project descriptions are scenario ceilings. A modeled plant should not
graduate from option to operating evidence until commissioned throughput,
capacity utilization, product yield, offtake, unit cost, and working-capital
survival are public or diligenced. The stricter operating-KPI version adds
mortality, feed conversion, pathogen or batch rejection, automation downtime, and
plant-level substrate/energy LCA to that same evidence package.

## 2026-06-30 Perplexity US edible-insect human-food regulatory refresh

This refresh did not change the edible-insect market size. It converted the US
human-food row from shorthand into a sourced ingredient-pathway boundary:

- **Accepted:** FDA's official human-food ingredient regulatory-status page
  [FDA-HUMAN-FOOD-INGREDIENT-GRAS-2026]. It supports the general rule that an
  intentionally added food component needs a food-additive approval path unless it
  is GRAS for the intended use or otherwise excluded.
- **Accepted:** the peer-reviewed North America edible-insect sector review
  [NORTH-AMERICA-EDIBLE-INSECT-REGULATION-2023]. It applies the FD&C/GRAS/additive
  frame directly to insects as food, while emphasizing clean/wholesome production,
  sanitary GMP, labeling, species-specific support, and separation from animal-feed
  or wild-collected insect channels.
- **Rejected for promotion:** regulatory-consulting blogs, law-firm posts, social
  media claims of "FDA licenses," and practitioner slide decks. They were useful
  discovery leads, but the official FDA page plus peer-reviewed review provide the
  stronger source of record for this pass.

The resulting rule is practical: a US edible-insect launch should be underwritten
by ingredient/form/intended-use GRAS or additive rationale, GMP evidence, labeling,
and human-food supply segregation. EU novel-food authorisation, Western acceptance
studies, or a general "insects are food" claim do not clear that US pathway.

## Honest gaps (no credible public figure — NOT invented)

- Cricket-flour and insect-snack standalone market sizes (vendor estimates span an order of magnitude).
- Standalone commercial SIT market revenue and parasitoid submarkets; predatory mites now have vendor decomposition anchors but not FACT-grade submarket truth.
- Robust insect-derived chitin/chitosan and BSF-lipid standalone $ markets: a weak single-vendor insect-chitin figure exists, while BSF lipid remains productized but unbroken-out.
- Insect-AMP therapeutic market (pre-commercial).
- Acoustic/EMF termite abatement market and field efficacy at structural scale (speculative frontier; monitoring and microwave-thermal evidence are not general abatement proof).
- Private-company current revenues and operating margins (Koppert, Biobest, BioMonde, Beewise, BeeHero, Protix, InnovaFeed, Ÿnsect); a few capacity/revenue floor signals exist, but not a complete financial dossier.
- Commissioned output and utilization for named insect-feed plants after
  financing announcements: Rethel, Decatur, and other industrial sites still need
  public realized-throughput, gross-margin, offtake, and working-capital evidence
  before their nameplate tonnage becomes bankable revenue.
- A defensible $/t spot-price index for *defatted* insect protein meal; current public anchors are diet/ROI and modeled-cost bands, not an index.
- Product-level EU insect-food adoption after data-protection expiry and follow-on
  entry: regulatory approvals are observable, but repeat demand, retail velocity,
  and follower economics remain thinly public.
- US edible-insect human-food dossiers by species, product form, and intended use:
  public GRAS/additive rationales, GMP controls, label language, and proof of
  human-food supply segregation remain more important than generic category
  approval claims.
- Industrial-scale LCA results for insect farms using real operating energy mixes,
  substrate portfolios, drying systems, and monetized frass/oil outlets; pilot and
  modeled LCAs are not enough to certify a category-wide sustainability premium.
- Facility-level KPI time series for insect farms: public utilization, mortality,
  feed-conversion or product-yield variance, pathogen or batch rejection,
  automation downtime, and offtake data remain sparse enough that even sourced
  capacity should stay scenario-bound.
- Jurisdiction-specific substrate permissions and frass economics for plants that
  rely on mixed waste, manure-adjacent inputs, or fertiliser co-products; current
  EU law is clear enough to gate the model, but commercial treatment costs and
  customer acceptance remain thinly public.
- Frass product economics by crop and region: guaranteed analysis, pathogen and
  trace-element QA, stabilized product form, application-rate guidance, transport
  radius, phosphorus/salinity constraints, and repeat buyer data.
- Industrial evidence for contaminant transfer, kill-step validation, mycotoxin
  carry-over, heavy-metal accumulation, AMR carriage, and fraud controls across
  species, substrates, and processed insect fractions.
- Product-level allergen incident rates and cross-contact controls for authorized
  insect foods; EFSA establishes the warning mechanism, not category-wide
  consumer incidence.
- Crop-by-crop biocontrol and managed-pollination service economics after IPM
  labor, monitoring, compliance, and pesticide-compatibility costs are included.
- Field-scale validation records for AI/IoT smart traps in structural pest and
  invasive-species programs, especially sensitivity/specificity, false-positive
  handling, action thresholds, and integration with licensed operators.
- Domain-specific economics and validation for structural pest tech: bed-bug
  resistance-management outcomes, stored-product loss prevention and phosphine-
  resistance decision support, and museum/textile IPM performance over multi-year
  collection-risk programs.
- Jurisdiction-specific gene-drive and GM-mosquito approval records that combine
  environmental-risk assessment, community engagement, and post-release monitoring
  with any commercial contract terms.
- Vector-control procurement data that tie insecticide-resistance or
  climate-suitability indicators to actual purchases of biological, genetic, or
  surveillance technologies by national programs, cities, tourism operators, or
  insurers.
- Insect AMP programs with pathogen-priority mapping, in-vivo efficacy,
  toxicology, stability, COGS, and clinical-regulatory strategy beyond in-vitro
  antimicrobial activity.
- Welfare and biosecurity operating standards for large insect farms and
  living-insect consumer products; the scientific debate is not settled enough to
  skip practical controls.
- Worker-exposure data for insect farms: dust/allergen measurements, task-level
  exposure, rhinitis/asthma surveillance, PPE effectiveness, and local exhaust or
  enclosure performance during rearing, separation, drying, milling, and packaging.
- Facility-level containment records for industrial insect farms: species escape
  monitoring, quarantine failures, waste-stream controls, and early-response
  protocols for non-native or high-volume rearing operations.
- Human clinical and manufacturing evidence for recombinant silk, insect chitosan,
  and insect-derived bioactives beyond the mature maggot-debridement niche.

## 2026-07-13 Perplexity and methods refresh

The July refresh did not justify promoting a syndicated market-size figure to
FACT. The current evidence boundary is more useful than a forced update:

- WHO's 11 June 2026 Wolbachia update says the evidence has moved into a formal
  guideline-development process, with a systematic review, operational manual,
  and recommendations anticipated in late 2027. Keep deployed efficacy and
  program scale as FACT evidence, but keep private revenue capture as a
  procurement/implementation ESTIMATE rather than a product TAM.
- The current review found no public defatted-BSF-meal spot-price index, no
  realized-throughput time series for the named industrial plants, and no new
  primary evidence that would turn nameplate capacity into bankable revenue.
  Capacity, financing, and pause/rescue records remain diligence evidence, not
  output facts.
- Regulatory and safety gates remain binding: authorized insect food is
  species/form/use-specific; substrate legality, allergenicity, microbiology,
  contaminants, kill steps, frass treatment, and worker exposure remain separate
  diligence surfaces. A category authorization is not a commodity-quality or
  unit-economics proof.
- The quantitative-methods literature reinforces a separate simulation audit:
  report finite-draw Monte Carlo error and convergence, while keeping model-prior
  uncertainty visibly wider. EntoTech therefore adds a 100,000-draw iid default,
  split-batch stability checks, and Figure 33; this improves numerical precision
  but does not make market assumptions more accurate.

The Perplexity research pass was independently checked against the linked WHO,
ISO, peer-reviewed, and regulatory sources in docs/manuscript/99_references.md.
No unsupported future market number was added to the corpus.

## 2026-07-17 evidence freshness closure

Figure 34 was rerun against the configured freshness threshold on 2026-07-17.
All twelve sectors had zero stale evidence records, so there was no stale source
requiring replacement and no defensible basis for changing a quantitative input.
The configured source-type and confidence ranks remain review conventions used to
organize diligence effort; they are not truth probabilities and do not promote a
citation-backed estimate to FACT.

## Sources fetched directly this session (HIGH confidence)

- Mordor Intelligence — insect feed, biological control, maggot debridement, termite control reports
- European Commission — novel-food authorisations
- Fortune Business Insights — silk market
- Precedence Research — chitosan market
- MarketsandMarkets — vector control; beneficial insects
- Rollins Inc. — FY2025 Form 10-K
- USDA ERS / NASS — Cost of Pollination (2024-25)
- Alltech — Global Feed Survey (via World-Grain); IFFO — fishmeal production
- FAO — Edible Insects (Forestry Paper 171, 2013)
- InnovaFeed / Ÿnsect coverage (SalmonBusiness, Sifted); Rethink Priorities — insect-farming investment
- 2026-06-22 closure pass: MDPI/Fishes BSFLM shrimp-diet economics; Rethink Priorities BSFL cost-competitiveness; GrowthMarketReports insect chitin extract; EnviroFlight BSF oil; Mordor/Fortune beneficial insects; IPPC/IAEA SIT business plan; Acarologia predatory mites; InnovaFeed Decatur; PetfoodIndustry Decatur pause; AgFunder Ÿnsect and Protix; Tyson/Protix; FTC ultrasonic warning; Scientific Reports microwave termite control; Applied Sciences EM termite monitoring
- 2026-06-29 Perplexity refresh: WHO Wolbachia guideline-process update; Nature
  npj Science of Food novel-food authorization timeline analysis; current FDA/EU
  animal-feed and novel-food regulatory framing; structural-pest frontier
  substantiation scan; BSF LCA scholarship; Western edible-insect acceptance
  review; EPA pollinator-protection BMP guidance; WHO GMM framework and gene-drive
  policy review; insect welfare/pain review; silk scaffold and insect chitosan
  translation reviews; UK FSA edible-insect risk profile; Tenebrio occupational
  asthma/allergen report; industrial edible-insect rearing biosecurity and invasion
  scholarship; frass composition/safety, mealworm field-fertility, and BSF
  composted-frass maize field evidence
- 2026-06-30 Perplexity scale-up bankability refresh: Bühler/Agronutris Rethel
  plant design release; Mirova/Agronutris financing and rollout PDF; GlobalPETS
  Agronutris rescue/safeguard report; peer-reviewed insect-farming KPI/LCA
  data-gap review; rejected broader leads that did not show realized output,
  utilization, margins, or primary financials.
- 2026-06-30 Perplexity US edible-insect human-food regulatory refresh: FDA
  human-food ingredient regulatory-status page; peer-reviewed North America
  edible-insect regulatory review; rejected lower-authority blogs, slide decks,
  and social-media licensing claims.
- 2026-07-13 Perplexity current-evidence and methods refresh: WHO Wolbachia
  guideline-process update; ISO GUM Monte Carlo propagation guidance; Morris
  simulation-study reporting guidance; McKay Latin-hypercube sampling; Booth
  Monte Carlo error assessment; Owen's quasi-Monte-Carlo error-estimation warning;
  Kaplan et al. and He–Wang randomized/QMC quantile inference; Yin and Zhu's convex-order
  result for comonotonic sums; Hyndman–Fan quantile-definition guidance; and adversarial validation of the repository's
  independence/comonotonic scenario language. No market-size promotion was made.
## 2026-08-05 internet-research refresh (verified-current + drift record)

A fresh 3-analyst web pass (primary-source FACT anchors, vendor market sizes,
company/regulatory events) was run on 2026-08-05 against the live sources. No
syndicated figure was promoted to FACT. The pass confirms the corpus is largely
current and records the material changes below.

**FACT anchors — 11 of 14 verified verbatim; 3 corrected in this pass:**
- VERIFIED: Gallai 2009 (EUR 153 B / 9.5%), IPBES 2016 (USD 235-577 B dependence,
  >75% of crops), USDA NASS price of pollination 2024+2025 (USD 209/colony 2025),
  FAO 2 B people / 1,900+ species, IFFO ~5.6 Mt fishmeal, Rollins FY25 10-K
  (USD 3.76105 B total; termite/ancillary USD 781.542 M), EU novel food (still 4
  species + UV-Tenebrio powder; 7 product authorisations), Rabobank 500 kt by
  2030, IPIFF ~650 kt EU insect-PAP capacity by 2030 (factsheet), WHO Wolbachia
  (recs late 2027), EU PAP regulations (in force; no 2025-26 amendments).
- CORRECTED — Alltech compound feed: claim + Fermi source strings updated to
  **1.44 Bt (2025)** on the 2026 survey (was 1.39 Bt 2024); see [ALLTECH-FEED-2026].
- CORRECTED — EPA termite: the USD ~5 B/yr figure is industry/USDA-derived, not an
  EPA statistic; the reference and sector source string now attribute it that way
  and quote EPA's own "billions in damage + >USD 2 B treatment spend".
- CORRECTED — IPIFF capacity: dossier + `99_references.md` now cite the factsheet's
  **~650 k t EU insect-PAP capacity by 2030** (the 870 k figure is from IPIFF's
  total-feed-ingredient brochure, a different scope).

**Vendor market-size drift (all ESTIMATE; recorded for a dedicated data pass, not
folded into published headline numbers this round):**
- 12 of 16 re-checked figures VERIFIED-UNCHANGED (Mordor insect feed $1.28B/14.18%,
  Meticulous BSF $3.96B/31%, M&M beneficial insects $0.877B/13.2%, Mordor biocontrol
  $4.0B, Fortune silk $24.09B/9.2%, DataIntelo fibroin ~$487M/11.2%, Precedence
  chitosan $19.15B, MDT ~$15.5M, M&M vector $21.72B, Mordor termite $5.89B,
  Precedence smart pest $905.5M, GrowthMarketReports smart beehives $186.2M,
  Rethink $2.0B / 221 kt, GMR insect chitin $132.4M).
- MATERIAL DRIFT (recommend refresh in a data pass): insect-farming-equipment anchor
  — VMR page retitled "Insect Farming Technology Market" at **$1.2B (2024) → $4.8B
  (2033) 18.5%**; the repo's $450M survives only as a North-American slice; a new
  cross-vendor cluster is $1.1-1.8B (WiseGuy $1.68B, GMR $1.14B, DataIntelo $1.8B).
  This is a >2x upward move on the `farming_infrastructure` ESTIMATE and should be
  applied with subsector rebalance + full regeneration in its own reviewed pass.
- MINOR DRIFT: Mordor edible-insects low anchor $0.99B (2024) → $1.22B (2025);
  pollination-services horizon $3.59B (2033) → $3.88B (2035); Dataintelo smart-pest
  trap $1.48B (2024) → $1.2B (2025) @ 9.8%. None moves a repo midpoint materially.

**Company / sector events (2025-2026; diligence evidence, most NOT yet in the
evidence register — queue for the data pass):**
- Ynsect judicial liquidation FINALIZED 2025-12-01; Dole mealworm farm sold
  (Jun 2025); Keprea took the pilot. "Liquidation risk" source strings should
  become "liquidation complete".
- Protix-Tyson Nebraska plant INDEFINITELY ON HOLD (air permit withdrawn, Dec 2025);
  Protix pivots to SE-Asia JVs; Poland shelved; Bergen op Zoom a development hub.
- InnovaFeed raised EUR 51M (Jun 2026); Nesle realized >15,000 t protein+oil over
  3 yrs (cost x/7, output x10); Decatur 60 kt plant still "alive" but undated.
- Agronutris rescue completed (La Compagnie des Insectes majority, Sep 2025);
  Rethel targeting full capacity end-2026.
- Aspire Food Group receivership (May 2025) then sale to Halali (Oct 2025).
- Beewise USD 50M Series D (Jun 2025, ~170M cumulative, 1,240 BeeHomes); BeeHero
  ~330 k hives, Series C Apr 2025.
- Oxitec Brazil Wolbachia scale-up: Campinas biofactory (Oct 2025) + 5-yr Anvisa
  production authorization (Jul 2026); Flyttr rebrand.
- Tebrio oFarm (Salamanca) phase-1 live at ~20% capacity, world's largest mealworm
  plant; FairGene BSF-egg genetics JV (NRGene Canada, Jul 2026); Nasekomo AI
  multiplication hub (Jul 2026).
- Sector funding: ~USD 89-93 M insect-ag funding in 2025, down from ~USD 152 M
  (2024); ENORM (DK) bankrupt 2025; Inseco (ZA) ceased.

**Still-open honest gaps (unchanged):** no public defatted insect-meal spot-price
index; no China insect-feed market size (MARA/FY2026-30 open the regulatory door,
not a number); frass commercial pricing by crop; plant-level utilization still thin
(partial close: InnovaFeed / Tebrio / Aspire records now exist).

**Round-5b follow-up (2026-08-05, implemented):** the farming-equipment ESTIMATE
refresh was applied (sector + subsector rebalance, projections SOM) and regenerated;
three frontier tech-tree nodes were added (RNAi vector control, insect larval
biomanufacturing, cultivated insect protein — all speculative-tagged);
automated/robotic pollination (Arugga) and insect-welfare standards were added as
evidence-register records rather than market-ready nodes; a China diligence lane was
added for `insect_feed` via a dated evidence record (regulatory door open, no market
size); and a 2025-2026 sector milestone/distress timeline figure (Fig 35) plus a
per-event milestone register were added. Every addition carries provenance +
evidence-register/reference records + tests; no vendor figure was promoted to FACT.
Still genuinely open (kept honest): a defatted insect-meal spot-price index, a China
insect-feed market size, and plant-level utilization beyond the partial InnovaFeed /
Tebrio / Aspire records now in the register.

## Vendor-source reconciliation (2026-12-09)

A dedicated pass re-fetched the external-publisher pages behind 15 citation
keys, falling back to Wayback captures where the live page returned HTTP 403.
The full register
is [`market_source_reconciliation.md`](market_source_reconciliation.md)
(`docs/market_source_reconciliation.md`); its machine-readable rows live in
`data/source_reconciliation.yaml`.

On 2026-12-09 the access mix was **9 accessible, 5 blocked, 1 partial**, so the
register reports `unresolved_count = 6` (blocked plus partial) even though every
blocked row was reconciled against an archived capture. Fourteen claims kept
their market value unchanged; six required a source-string or reference-text
correction, and FIBROIN additionally lowered its low-confidence biomedical-fibroin
allocation 300→60. The material edition drift: DataIntelo silk fibroin re-based
to 2025–2035 at USD
54.0M (2025) → 200.19M (2035), an order of magnitude below the previously cited
320–490M; Precedence chitosan shows a broad 19.15B (2025) → 116.19B (2035) market
with the narrow 2–3B cluster absent; Mordor maggot debridement moved to the
2026–2031 edition (15.51M 2025 → 25.47M 2031, 8.62%) from the superseded
23.5M/2030 endpoint; and Precedence smart pest monitoring moved to 960.06M (2025)
→ 1.631B (2034), 6.07%, from the superseded 905.5M/2024 archive. No vendor
figure was promoted to FACT.
