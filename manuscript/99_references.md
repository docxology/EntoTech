# References & Sources

> **Provenance status.** As of the 2026-06-05 scholarship and source-governance pass, this
> framework's seed values are **no longer 100% unsourced**. Load-bearing anchors
> (pollination economic value, US pollination/almond fees, global feed & fishmeal
> tonnage, EU novel-food/feed approvals, EFSA food/feed risk framing, official
> biocontrol practice, India raw-silk production, Wolbachia trial/deployment
> evidence, insect bioluminescence science, live-insect permitting, insect
> chitin/bioplastic project support, edible-insect acceptance reviews, honey-bee
> colony-loss evidence, Rollins filing data, and termite/pest control context) are bound to the primary
> and secondary sources below and tagged **FACT** only where a peer-reviewed,
> government, trade-association, or SEC source pins them. Nascent-niche figures
> with wide vendor dispersion remain **ESTIMATE** with a *cited, triangulated*
> source string. Non-market regulatory, safety, deployment, and scientific facts
> live in `data/evidence_register.yaml` with checked dates and source types. Full
> triangulation and confidence grading:
> [`docs/market_research_dossier.md`](../docs/market_research_dossier.md).

## How sourcing works here

Every number is bound in `data/claim_ledger.yaml` and `data/*.yaml` to a `source`
string, a `confidence` level, and a `tag` (FACT / ESTIMATE / MODEL). To convert an
ESTIMATE into a sourced FACT: edit the `value` and `source`, flip `tag` to `FACT`,
add the citation below, and re-run the corpus, figure, variables, manuscript, and
render-audit scripts — `corpus.provenance_breakdown()` shows the FACT share rising.

---

## Primary sources (peer-reviewed / government / trade / filings) — FACT-grade

- **[GALLAI-2009]** Gallai N., Salles J.-M., Settele J., Vaissière B.E. (2009).
  "Economic valuation of the vulnerability of world agriculture confronted with
  pollinator decline." *Ecological Economics* 68(3):810–821.
  https://doi.org/10.1016/j.ecolecon.2008.06.014 —
  Global insect-pollination value **€153 billion (2005)**, 9.5% of world
  agricultural food output.
- **[IPBES-2016]** IPBES (2016). *Assessment Report on Pollinators, Pollination
  and Food Production.* Secretariat of the Intergovernmental Science-Policy
  Platform on Biodiversity and Ecosystem Services.
  https://files.ipbes.net/ipbes-web-prod-public-files/downloads/pdf/2017_pollination_full_report_book_v12_pages.pdf —
  **USD 235–577 billion/yr** of annual global crop output is directly attributable
  to animal pollination (a dependence figure, not an "at-risk loss" figure); more
  than three quarters of leading global food-crop types rely at least partly on
  animal pollination.
- **[USDA-POLLINATION-2024]** USDA NASS, *Cost of Pollination* (2024) and USDA ERS
  *Charts of Note.*
  https://www.ers.usda.gov/data-products/charts-of-note/chart-detail?chartId=112782 —
  US pollination spend **> USD 400 M** on 1.728 M acres; almond fee **USD 181/colony**;
  almond pollination receipts **USD 325.8 M** (~81% of US total).
- **[UCDAVIS-ALMOND-2024]** Goodrich B. (UC Davis), "Almond Pollination Season
  Outlook," West Coast Nut, Jan 2024 (fee data from the *California State
  Beekeepers' 2023 Pollination Fee Survey*, reported by Goodrich).
  https://wcngg.com/2024/01/10/almond-pollination-season-outlook-how-to-cut-pollination-expenses-other-considerations/ —
  Almond pollination fee **~USD 196–209/colony** (2023–24).
- **[FAO-2013]** van Huis A. et al. / FAO (2013). *Edible Insects: Future Prospects
  for Food and Feed Security.* FAO Forestry Paper 171.
  https://www.fao.org/4/i3253e/i3253e.pdf — **≥ 2 billion** people consume insects;
  **1,900+** edible species documented.
- **[EDIBLE-INSECT-ACCEPTANCE-2023]** Alhujaili A., Nocella G., and Macready A.
  (2023), "Insects as Food: Consumers' Acceptance and Marketing." *Foods* 12(4):886.
  https://www.mdpi.com/2304-8158/12/4/886 —
  Systematic review of 85 papers (2010-2020) identifying consumer acceptance and
  commercialization barriers, including disgust, neophobia, familiarity, insect
  visibility, and taste.
- **[EC-NOVELFOOD]** European Commission, Approval of insects as Novel Food.
  https://food.ec.europa.eu/food-safety/novel-food/authorisations/approval-insect-novel-food_en —
  Authorised insect foods include yellow mealworm, migratory locust, house
  cricket, lesser mealworm/buffalo worm, and UV-treated mealworm powder authorised
  20 Jan 2025; 5 further applications under EFSA evaluation.
- **[EU-PAP-2021]** Commission Regulation (EU) 2021/1372 of 17 August 2021.
  https://eur-lex.europa.eu/eli/reg/2021/1372 —
  Amends the EU feed-ban rules for non-ruminants; records prior insect-PAP
  authorisation for aquaculture under Regulation (EU) 2017/893 and authorises
  insect-derived processed animal protein for poultry and porcine animals under
  feed-ban derogations.
- **[EFSA-INSECT-RISK-2015]** EFSA (2015), "Risk profile related to production and
  consumption of insects as food and feed."
  https://www.efsa.europa.eu/en/press/news/151008a —
  Safety hazards depend on species, production method, substrate, life stage,
  processing, and intended use.
- **[ALLTECH-FEED-2024]** Alltech, *14th Annual Global Feed Survey* (2024), via
  World-Grain. https://www.alltech.com/agri-food-outlook —
  Global compound feed production **1.39 billion tonnes** (2024).
- **[ALLTECH-FEED-2025]** Alltech, *2025 Agri-Food Outlook.*
  https://www.alltech.com/sites/default/files/2025-04/2025%20Alltech%20Agri-Food%20Outlook%20-%20English.pdf —
  Global feed production reported at roughly **1.396 billion metric tons** for 2024.
- **[IFFO-FISHMEAL]** IFFO – The Marine Ingredients Organisation, global fishmeal
  & fish-oil production estimates.
  https://www.iffo.com/global-fishmeal-and-fish-oil-production-well-track —
  Global fishmeal production **~5.6 Mt/yr** (displaceable premium-protein target).
- **[WMP-IMPACT-2026]** World Mosquito Program, "Impact."
  https://www.worldmosquitoprogram.org/en/work/wolbachia-method/impact —
  Wolbachia deployments reported across **15 countries** and **>16.1 million**
  people protected as of Jan 2026, with trial and observational evidence summarized.
- **[NEJM-WOLBACHIA-MALE-2026]** "Dengue Suppression by Male
  Wolbachia-Infected Mosquitoes." *New England Journal of Medicine* (2026).
  https://www.nejm.org/doi/10.1056/NEJMoa2503304 —
  Randomized trial evidence for male-Wolbachia suppression as a vector-control path.
- **[ROLLINS-2024]** Rollins, Inc. 2024 Form 10-K / Q4 & Full-Year 2024
  Financial Results.
  https://www.rollins.com/investors/financial-information/sec-filings/content/0000084839-25-000024/rol-20241231.htm —
  FY2024 total revenue **USD 3.388708 billion** (+10.3% YoY); termite completions,
  bait monitoring, renewals, and ancillary revenues **USD 688.186 million**.
- **[EPA-TERMITE]** US EPA, "Termites: How to Identify and Control Them."
  https://www.epa.gov/safepestcontrol/termites-how-identify-and-control-them —
  Termites cause **billions of dollars** in US structural damage each year, and
  property owners spend **over USD 2 billion** on treatment; NPMA/public outreach
  sources commonly cite **>USD 5 billion** in property damage.
- **[RABOBANK-2021]** Rabobank, "No Longer Crawling: Insect Protein to Come of Age
  in the 2020s" (Feb 2021).
  https://www.rabobank.com/knowledge/q011329132-no-longer-crawling-insect-protein-to-come-of-age-in-the-2020s —
  Insect-protein demand could reach **~500,000 t/yr by 2030**, up from roughly
  10,000 t/yr at the time of the report.
- **[MDPI-BSF-LIPID]** "Lauric Acid from the Black Soldier Fly…," *Sustainability*
  (2023). https://www.mdpi.com/2071-1050/15/13/10383 —
  BSF larvae/prepupae lipid content can reach **57.8%**; BSF lipids are dominated
  by lauric acid, including a cited **32.4–57.4%** lauric-acid range across
  substrates.
- **[MDPI-INSECT-CHITIN]** "Insect-Derived Chitin and Chitosan: A Still Unexploited
  Resource," *Sustainability* (2023). https://www.mdpi.com/2071-1050/15/6/4864 —
  Chitin/chitosan supply is shellfish-dominated; insect-derived chitin is an
  emerging alternative.
- **[INSECT-CHITOSAN-2024]** Aguilar-Toala J.E. et al. (2024), "Update on Chitin
  and Chitosan from Insects: Sources, Production, Characterization, and Biomedical
  Applications." *Biomimetics* 9(5):297. https://pubmed.ncbi.nlm.nih.gov/38786507/ —
  Review of insect-derived chitin/chitosan production, characterization, and
  emerging biomedical applications.
- **[USDA-NIFA-BIOCONTROL]** USDA National Institute of Food and Agriculture,
  Biological Control Program.
  https://www.nifa.usda.gov/grants/programs/biological-control-program —
  Defines biological control as deliberate use of natural enemies and identifies
  classical, conservation, mass-production, and periodic-release approaches.
- **[APHIS-BIOCONTROL-PERMIT]** USDA APHIS, "Biological Control Organism
  Permits." https://www.aphis.usda.gov/organism-soil-imports/biological-control-organism-permits —
  PPQ 526 permits are required for importation, interstate movement, and
  environmental release of biological control organisms of plant pests and weeds;
  regulated organisms include invertebrate predators, parasites/parasitoids, and
  competitors.
- **[APHIS-BIOCONTROL-PROGRAM]** USDA APHIS, "Biological Control Program."
  https://www.aphis.usda.gov/plant-pests-diseases/biocontrol —
  APHIS PPQ works with cooperators to import, screen, develop, release, implement,
  monitor, and transfer biological-control technologies for significant economic,
  environmental, or regulatory pests.
- **[BIOCONTROL-PROACTIVE-2024]** Hoddle M.S. (2024), "A new paradigm: proactive
  biological control of invasive insect pests." *BioControl* 69:321-334.
  https://link.springer.com/article/10.1007/s10526-023-10206-5 —
  Peer-reviewed support for proactive horizon scanning, host-specific natural
  enemy release planning, and the multi-year cost of reactive biological-control
  programs.
- **[IPIFF-PAP-2030]** International Platform of Insects for Food and Feed,
  *The European Insect Sector: Facts & Figures* (2023 factsheet).
  https://ipiff.org/wp-content/uploads/2023/11/ipiff_market_factsheet_2023-1-1.pdf —
  IPIFF member survey reports a conditional forecast of approximately **650,000 t**
  of European insect PAP production capacity by 2030, dependent on appropriate
  market and regulatory conditions.
- **[USDA-HONEY-2025]** USDA NASS, *Honey* (released 14 Mar 2025).
  https://www.nass.usda.gov/Publications/Todays_Reports/reports/hony0325.pdf —
  US 2024 honey production **134 M lb** from **2.60 M** honey-producing colonies;
  average honey price **USD 2.69/lb**; pollination income **USD 226 M**.
- **[USDA-HONEY-BEE-COLONIES-2025]** USDA NASS, *Honey Bee Colonies* (released
  1 Aug 2025). https://www.nass.usda.gov/Publications/Todays_Reports/reports/hcny0825.pdf —
  US operations with five or more colonies reported **2.63 M** colonies on
  1 Jan 2025 and **2.99 M** on 1 Apr 2025; quarterly losses were **10%** in both
  Jan-Mar and Apr-Jun 2025.
- **[FDA-MEDICAL-MAGGOTS-2004]** US FDA, "BK251209 - MEDICAL MAGGOTS."
  https://www.fda.gov/vaccines-blood-biologics/substantially-equivalent-510k-device-information/bk251209-medical-maggots —
  FDA 510(k) entry for Medical Maggots, applicant Ronald A. Sherman, decision date
  12 Jan 2004; content current as of 8 Aug 2025.
- **[INSECT-AMP-REVIEW-2021]** "Diversity of insect antimicrobial peptides and
  proteins - A functional perspective: A review." PubMed.
  https://pubmed.ncbi.nlm.nih.gov/34543628/ —
  Peer-reviewed review grounding insect antimicrobial peptides as a research and
  discovery field, not a mature standalone commercial market.
- **[WHO-GVCR-2030]** World Health Organization, *Global Vector Control Response
  2017-2030.* https://www.who.int/publications/b/33362 —
  WHO strategy emphasizes vector-control capacity, surveillance, coordination,
  and integrated action across sectors and diseases.
- **[CDC-WOLBACHIA-2024]** US CDC, "Mosquitoes with Wolbachia."
  https://www.cdc.gov/mosquitoes/mosquito-control/mosquitoes-with-wolbachia.html —
  CDC states that Wolbachia mosquitoes are not genetically modified, that releases
  are regulated by EPA experimental-use permits, and that deployments target
  specific *Aedes* species as part of integrated mosquito management.
- **[USDA-SCREWWORM-SIT-2026]** USDA APHIS, New World Screwworm response page.
  https://www.aphis.usda.gov/animals/animal-health/livestock-and-poultry-disease/stop-screwworm —
  USDA reports up to **USD 100 M** for the NWS Grand Challenge and investments
  to approach approximately **500 M** sterile flies per week.
- **[WHO-VECTOR-BORNE-2024]** World Health Organization, "Vector-borne diseases"
  fact sheet (26 Sep 2024).
  https://www.who.int/news-room/fact-sheets/detail/vector-borne-diseases —
  Official disease-burden anchor for vector-control need: vector-borne diseases
  are reported as more than 17% of all infectious diseases and more than
  700,000 annual deaths, with dengue risk spanning more than 3.9 billion people
  in over 132 countries.
- **[EPA-BIOPESTICIDES-2026]** US EPA, "Biopesticides."
  https://www.epa.gov/pesticides/biopesticides —
  EPA defines biopesticide classes and states that FIFRA requires EPA evaluation
  before a pesticide can be marketed and used in the United States.
- **[FDA-ANIMAL-FOOD-INGREDIENTS-2026]** US FDA, "Animal Food Ingredients"
  (content current as of 23 Jan 2026).
  https://www.fda.gov/animal-veterinary/animal-foods-feeds/animal-food-ingredients —
  FDA summarizes the animal-food premarket review frame, including food-additive
  petitions, GRAS notices, investigational files, and animal-food ingredient
  consultations.
- **[USDA-HONEY-2026]** USDA NASS, *Honey* (released 13 Mar 2026).
  https://www.nass.usda.gov/Publications/Todays_Reports/reports/hony0326.pdf —
  US 2025 honey production **116 M lb** from **2.41 M** honey-producing colonies;
  average honey price **USD 3.05/lb**; pollination income **USD 225 M**; apiary
  workers **27,000**.
- **[PLOS-HONEY-BEE-LOSS-2026]** Lamas Z.S. et al. (2026), "Viruses and vectors
  tied to honey bee colony losses." *PLOS Pathogens*.
  https://journals.plos.org/plospathogens/article?id=10.1371/journal.ppat.1013939 —
  Peer-reviewed 2026 evidence on severe US commercial colony losses, viral loads,
  deformed-wing-virus strains in morbid bees, and Varroa-associated amitraz
  resistance.
- **[EPA-IPM-2025]** US EPA, "Integrated Pest Management (IPM) Principles."
  https://www.epa.gov/safepestcontrol/integrated-pest-management-ipm-principles —
  EPA frames IPM as a multi-step approach applicable to agricultural and
  non-agricultural settings including homes, gardens, and workplaces; page last
  updated 2 Sep 2025.
- **[CDC-IPM-2024]** US CDC, "What Is Integrated Pest Management?" (4 Mar 2024).
  https://www.cdc.gov/environmental-health-services/php/vector-control-resources/what-is-ipm.html —
  CDC describes IPM for vectors and public-health pests as inspection/monitoring,
  identification, thresholds, multiple control measures, and measurement/evaluation.
- **[INDIA-SILK-2025]** Government of India Press Information Bureau / Ministry of
  Textiles, "The Magic of Indian Silk From Sericulture to Masterpiece" (11 Apr
  2025). https://www.pib.gov.in/PressReleasePage.aspx?PRID=2120877&noshow=1 —
  India raw silk production **38,913 MT** in 2023-24; India described as the
  second-largest producer and consumer of silk globally.
- **[INSERCO-SILK-STATS]** International Sericultural Commission, "Statistics."
  https://www.inserco.org/en/statistics —
  ISC states that silk is less than **0.2%** of the global textile market, that
  the production base spans more than **60 countries**, and that Asian producers
  dominate mulberry and non-mulberry silk.
- **[FAOSTAT-COCOONS-2021]** UNdata / FAOSTAT, "Silk-worm cocoons suitable for
  reeling." https://data.un.org/Data.aspx?d=FAO&f=itemCode%3A1185 —
  Official FAO time-series for cocoon production; UNdata exposes 57 countries or
  areas, production as an element, and observations through 2021.
- **[SILK-FIBROIN-TE-2022]** Li G. and Sun S. (2022), "Silk Fibroin-Based
  Biomaterials for Tissue Engineering Applications." *Molecules*.
  https://pubmed.ncbi.nlm.nih.gov/35566110/ —
  Review of silk-fibroin properties, processing forms, and tissue-engineering
  scaffold applications.
- **[FIREFLY-GENOMES-2018]** Fallon T.R. et al. (2018), "Firefly genomes
  illuminate parallel origins of bioluminescence in beetles." *eLife*.
  https://pmc.ncbi.nlm.nih.gov/articles/PMC6191289/ —
  Firefly luciferase is described as widely used in biotechnology; supports
  bioluminescence as a technical platform, not a scaled novelty-products market.
- **[BIOLUM-BIOSENSORS-2024]** Kelly T. and Yang X. (2024), "Application of
  Fluorescence- and Bioluminescence-Based Biosensors in Cancer Drug Discovery."
  *Biosensors*. https://pubmed.ncbi.nlm.nih.gov/39727835/ —
  Peer-reviewed review of FRET, TR-FRET, BRET, NanoBRET, NanoBiT, high-throughput
  screening, validation, and real-time monitoring applications.
- **[BIOLUM-SYSTEMS-2019]** Fleiss A. and Sarkisyan K.S. (2019), "A brief review
  of bioluminescent systems." *Current Genetics*.
  https://pubmed.ncbi.nlm.nih.gov/30850867/ —
  Review states that at least 40 bioluminescent systems are thought to exist, with
  molecular components known for only seven and full pathways for only two.
- **[APHIS-GE-ORGANISM-REG-2025]** USDA APHIS, "Am I Regulated?" (last modified
  17 Nov 2025). https://www.aphis.usda.gov/am-i-regulated —
  APHIS Biotechnology Regulatory Services oversees certain genetically modified
  organisms under the Plant Protection Act; covered introductions require
  authorization before importation, interstate movement, or environmental release.
- **[APHIS-LIVE-INSECTS-2025]** USDA APHIS, "Insects and Mites" (last modified
  31 Oct 2025).
  https://www.aphis.usda.gov/organism-soil-imports/insects-mites —
  PPQ 526 permit boundary for live insects and mites, public displays, zoo and
  museum insects, Drosophila, genetically modified organisms, and animal/human
  disease-vector handoffs.
- **[CORDIS-CHITINBIOPLASTIC-2023]** European Commission CORDIS,
  ChitinBioPlastic project fact sheet, grant agreement 101108572.
  https://cordis.europa.eu/project/id/101108572 —
  EU project record for converting black-soldier-fly waste into chitin and
  bioplastics with greener extraction and processing methods.
- **[CLINICALTRIALS-MAGGOT-NCT01211236]** ClinicalTrials.gov, "Maggot Therapy for
  Wound Debridement" (NCT01211236).
  https://clinicaltrials.gov/study/NCT01211236 —
  Completed randomized, triple-masked, phase III multicenter trial record with
  120 actual participants and a derived Arch Dermatol trial citation.

## Secondary market-research sources (vendor — ESTIMATE-grade, triangulated)

> Syndicated, paywalled methodologies; the same niche is sized 5–15× apart across
> firms. Cited for the *range*, not as ground truth. Confidence ≤ medium.

- **[FEED-MARKET]** Mordor Intelligence, *Insect Feed Market* (fetched): USD 1.28 B
  (2025) → 2.84 B (2031), **14.18% CAGR**; BSF = 61.6% of feed market.
  https://www.mordorintelligence.com/industry-reports/insect-feed-market
- **[WWF-FUTURE-FEED-2021]** WWF / Tesco, *The Future of Feed: A WWF Roadmap to
  Accelerating Insect Protein in UK Feeds* (2021).
  https://www.wwf.org.uk/sites/default/files/2021-06/The_future_of_feed_July_2021.pdf —
  Models **GBP 490/t** dry BSF concentrated protein meal by 2030 under scale,
  investment, and regulatory-change assumptions; used as parity-path evidence, not
  as a current spot-price FACT.
- **[BSF-MARKET]** Meticulous Research, *Black Soldier Fly Market 2033*:
  → USD 3.96 B by 2033, ~31% CAGR (press release).
  https://www.meticulousresearch.com/pressrelease/269/black-soldier-fly-market-2033
- **[EDIBLE-FOOD]** Edible-insects market, 2024 triangulation: Mordor ~USD 0.99 B;
  Grand View ~USD 1.35 B (25.1% CAGR); Meticulous/IMARC ~USD 1.9 B.
  https://www.grandviewresearch.com/industry-analysis/edible-insects-market
- **[BIOCONTROL]** MarketsandMarkets, *Beneficial Insects Market* (macrobials): USD
  0.877 B (2023) → 1.63 B (2028), 13.2% CAGR.
  https://www.marketsandmarkets.com/Market-Reports/beneficial-insects-market-186836772.html ·
  Mordor *Biological Control Market* (broad, incl. microbials): ~USD 4.0 B (2025).
  https://www.mordorintelligence.com/industry-reports/biological-control-market
- **[POLLINATION-MKT]** BusinessResearchInsights, *Pollination Service Market*:
  ~USD 2.5–2.7 B (2025–26 base) → 3.59 B (2033), 4.02% CAGR.
  https://www.businessresearchinsights.com/market-reports/pollination-service-market-108718
- **[SILK]** Fortune Business Insights, *Silk Market* (fetched): USD 24.09 B (2025)
  → 53.19 B (2034), 9.2% CAGR (total silk; technical+biomedical is a subset).
  https://www.fortunebusinessinsights.com/silk-market-111687
- **[FIBROIN]** DataIntelo, *Medical Silk Fibroin Market* (single vendor; serves
  dynamically-generated figures that vary ~$320–490 M across fetches, ~11–12%
  CAGR). Used only to establish that biomedical fibroin is a *few-hundred-$M*
  market — not the $1.8B seed it replaced; tagged ESTIMATE, not FACT.
  https://dataintelo.com/report/medical-silk-fibroin-market
- **[CHITOSAN]** Precedence Research, *Chitosan Market* (fetched): broad-scope
  ~USD 19 B (2025); narrow product-scope clusters ~USD 2–3 B (IMARC/VMR/MRF).
  Crustacean-dominated; insect-chitin pre-commercial.
  https://www.precedenceresearch.com/chitosan-market
- **[MDT]** Mordor Intelligence, *Maggot Debridement Market* (fetched): USD 15.5 M
  (2025) → 23.5 M (2030), 8.6% CAGR; Grand View USD 14.3 M (2024), 10.3% CAGR.
  https://www.mordorintelligence.com/industry-reports/maggot-debridement-market
- **[VECTOR]** MarketsandMarkets, *Vector Control Market* (fetched, total incl.
  insecticides/nets): USD 21.72 B (2024) → 29.80 B (2029), 6.5% CAGR.
  https://www.marketsandmarkets.com/Market-Reports/vector-control-market-265146798.html ·
  Engineered/biological vector control (Oxitec, World Mosquito Program) is largely
  grant/philanthropy-funded public health, not a commercial market.
- **[TERMITE]** Mordor Intelligence, *Termite Control Market* (fetched): USD 5.89 B
  (2025) → 8.54 B (2031), 6.39% CAGR.
  https://www.mordorintelligence.com/industry-reports/termite-control-market
- **[SMART-PEST]** Precedence Research, *Smart Pest Monitoring* USD 905.5 M (2024)
  @ 6.07%; Dataintelo *Smart Pest Trap* USD 1.48 B (2024) @ 12.6%.
  https://www.precedenceresearch.com/smart-pest-monitoring-management-system-market
- **[APICULTURE-TECH]** GrowthMarketReports, *Smart Beehives Market*: USD 186.2 M
  (2024) → 573.8 M (2033), 13.4% CAGR (single-publisher; treat as MED-LOW).
  https://growthmarketreports.com/report/smart-beehives-market
- **[INSECT-FARMING-INVEST]** Rethink Priorities, *Investments into Insect Farming*
  (2024): just under **USD 2.0 B** cumulative disclosed investment to end-June
  2024; median model projection **~221k t** dried-insect production capacity by
  2030, with major execution/failure caveats.
  https://rethinkpriorities.org/research-area/investments-into-insect-farming/
- **[BSF-CAPACITY]** InnovaFeed Nesle 15,000 t/yr; Decatur (US, w/ ADM) 60,000 t/yr
  planned; Ÿnsect ~200,000 t/yr full design, >USD 600 M raised.
  https://www.salmonbusiness.com/innovafeed-launches-worlds-largest-insect-factory-announces-new-us-site-and-closes-e140-million-in-new-fundraising/

## Statistical visualization scholarship

- **[CLEVELAND-MCGILL-1984]** Cleveland, W. S., and McGill, R. (1984),
  "Graphical Perception: Theory, Experimentation, and Application to the
  Development of Graphical Methods," *Journal of the American Statistical
  Association* 79(387):531-554. DOI: 10.1080/01621459.1984.10478080.
  https://doi.org/10.1080/01621459.1984.10478080
- **[HEER-BOSTOCK-2010]** Heer, J., and Bostock, M. (2010), "Crowdsourcing
  Graphical Perception: Using Mechanical Turk to Assess Visualization Design,"
  *CHI 2010*, Atlanta, Georgia, USA. DOI: 10.1145/1753326.1753357.
  https://idl.cs.washington.edu/files/2010-MTurk-CHI.pdf
- **[WICKHAM-GOG-2010]** Wickham, H. (2010), "A Layered Grammar of Graphics,"
  *Journal of Computational and Graphical Statistics* 19(1):3-28. DOI:
  10.1198/jcgs.2009.07098. https://doi.org/10.1198/jcgs.2009.07098
- **[VEGA-LITE-2017]** Satyanarayan, A., Moritz, D., Wongsuphasawat, K., and
  Heer, J. (2017), "Vega-Lite: A Grammar of Interactive Graphics," *IEEE
  Transactions on Visualization and Computer Graphics* (Proc. IEEE InfoVis).
  DOI: 10.1109/TVCG.2016.2599030. https://vis.csail.mit.edu/pubs/vega-lite/
- **[ASA-PVALUES-2016]** American Statistical Association / Wasserstein, R. L.,
  and Lazar, N. A. (2016), "The ASA's Statement on p-Values: Context, Process,
  and Purpose," *The American Statistician* 70(2):129-133. DOI:
  10.1080/00031305.2016.1154108.
  https://www.amstat.org/asa/files/pdfs/P-ValueStatement.pdf
- **[HULLMAN-UNCERTAINTY-2019]** Hullman, J. (2019/2020), "Why Authors Don't
  Visualize Uncertainty," *IEEE Transactions on Visualization and Computer
  Graphics* 26(1):130-139. DOI: 10.1109/TVCG.2019.2934287.
  https://doi.org/10.1109/TVCG.2019.2934287
- **[KAY-BUS-UNCERTAINTY-2016]** Kay, M., Kola, T., Hullman, J., and Munson,
  S. (2016), "When(ish) is My Bus? User-centered Visualizations of Uncertainty
  in Everyday, Mobile Predictive Systems," *CHI 2016*. DOI:
  10.1145/2858036.2858558. https://idl.uw.edu/papers/when-ish-is-my-bus
- **[CORRELL-ERROR-BARS-2014]** Correll, M., and Gleicher, M. (2014), "Error Bars
  Considered Harmful: Exploring Alternate Encodings for Mean and Error," *IEEE
  Transactions on Visualization and Computer Graphics* 20(12):2142-2151. DOI:
  10.1109/TVCG.2014.2346298. https://doi.org/10.1109/TVCG.2014.2346298
- **[MUNZNER-NESTED-2009]** Munzner, T. (2009), "A Nested Model for
  Visualization Design and Validation," *IEEE Transactions on Visualization and
  Computer Graphics* 15(6):921-928. DOI: 10.1109/TVCG.2009.111.
  https://pubmed.ncbi.nlm.nih.gov/19834155/
- **[ANSCOMBE-GRAPHS-1973]** Anscombe, F. J. (1973), "Graphs in Statistical
  Analysis," *The American Statistician* 27(1):17-21. DOI:
  10.1080/00031305.1973.10478966.
  https://doi.org/10.1080/00031305.1973.10478966
- **[GELMAN-UNWIN-2013]** Gelman, A., and Unwin, A. (2013), "Infovis and
  Statistical Graphics: Different Goals, Different Looks," *Journal of
  Computational and Graphical Statistics* 22(1):2-28. DOI:
  10.1080/10618600.2012.761137.
  https://doi.org/10.1080/10618600.2012.761137
- **[WASSERSTEIN-BEYOND-2019]** Wasserstein, R. L., Schirm, A. L., and Lazar,
  N. A. (2019), "Moving to a World Beyond p < 0.05," *The American
  Statistician* 73(sup1):1-19. DOI: 10.1080/00031305.2019.1583913.
  https://doi.org/10.1080/00031305.2019.1583913
- **[SPIEGELHALTER-FUTURE-2011]** Spiegelhalter, D., Pearson, M., and Short, I.
  (2011), "Visualizing Uncertainty About the Future," *Science*
  333(6048):1393-1400. DOI: 10.1126/science.1191181.
  https://pubmed.ncbi.nlm.nih.gov/21903802/
- **[CRAMERI-COLOUR-2020]** Crameri, F., Shephard, G. E., and Heron, P. J.
  (2020), "The Misuse of Colour in Science Communication," *Nature
  Communications* 11:5444. DOI: 10.1038/s41467-020-19160-7.
  https://www.nature.com/articles/s41467-020-19160-7
- **[MACKINLAY-APT-1986]** Mackinlay, J. (1986), "Automating the Design of
  Graphical Presentations of Relational Information," *ACM Transactions on
  Graphics* 5(2):110-141. DOI: 10.1145/22949.22950.
  https://doi.org/10.1145/22949.22950
- **[D3-DATA-DOCUMENTS-2011]** Bostock, M., Ogievetsky, V., and Heer, J. (2011),
  "D3: Data-Driven Documents," *IEEE Transactions on Visualization and Computer
  Graphics* 17(12):2301-2309. DOI: 10.1109/TVCG.2011.185.
  https://doi.org/10.1109/TVCG.2011.185
- **[WEISSGERBER-BARLINE-2015]** Weissgerber, T. L., Milic, N. M., Winham,
  S. J., and Garovic, V. D. (2015), "Beyond Bar and Line Graphs: Time for a New
  Data Presentation Paradigm," *PLOS Biology* 13(4):e1002128. DOI:
  10.1371/journal.pbio.1002128.
  https://doi.org/10.1371/journal.pbio.1002128
- **[HO-ESTIMATION-2019]** Ho, J., Tumkaya, T., Aryal, S., Choi, H., and
  Claridge-Chang, A. (2019), "Moving Beyond P Values: Data Analysis with
  Estimation Graphics," *Nature Methods* 16:565-566. DOI:
  10.1038/s41592-019-0470-3.
  https://doi.org/10.1038/s41592-019-0470-3
- **[CUMMING-FINCH-2005]** Cumming, G., and Finch, S. (2005), "Inference by Eye:
  Confidence Intervals and How to Read Pictures of Data," *American
  Psychologist* 60(2):170-180. DOI: 10.1037/0003-066X.60.2.170.
  https://doi.org/10.1037/0003-066X.60.2.170
- **[FRANCONERI-WORKS-2021]** Franconeri, S. L., Padilla, L. M., Shah, P.,
  Zacks, J. M., and Hullman, J. (2021), "The Science of Visual Data
  Communication: What Works," *Psychological Science in the Public Interest*
  22(3):110-161. DOI: 10.1177/15291006211051956.
  https://doi.org/10.1177/15291006211051956
- **[MCGILL-BOXPLOTS-1978]** McGill, R., Tukey, J. W., and Larsen, W. A. (1978),
  "Variations of Box Plots," *The American Statistician* 32(1):12-16. DOI:
  10.1080/00031305.1978.10479236.
  https://doi.org/10.1080/00031305.1978.10479236
- **[SEDLMAIR-DESIGN-STUDY-2012]** Sedlmair, M., Meyer, M., and Munzner, T.
  (2012), "Design Study Methodology: Reflections from the Trenches and the
  Stacks," *IEEE Transactions on Visualization and Computer Graphics*
  18(12):2431-2440. DOI: 10.1109/TVCG.2012.213.
  https://doi.org/10.1109/TVCG.2012.213
- **[LAM-SEVEN-SCENARIOS-2012]** Lam, H., Bertini, E., Isenberg, P.,
  Plaisant, C., and Carpendale, S. (2012), "Empirical Studies in Information
  Visualization: Seven Scenarios," *IEEE Transactions on Visualization and
  Computer Graphics* 18(9):1520-1536. DOI: 10.1109/TVCG.2011.279.
  https://pubmed.ncbi.nlm.nih.gov/22144529/
- **[BREHMER-MUNZNER-2013]** Brehmer, M., and Munzner, T. (2013), "A
  Multi-Level Typology of Abstract Visualization Tasks," *IEEE Transactions on
  Visualization and Computer Graphics* 19(12):2376-2385. DOI:
  10.1109/TVCG.2013.124.
  https://doi.org/10.1109/TVCG.2013.124
- **[GREENLAND-MISINTERPRETATIONS-2016]** Greenland, S., Senn, S. J.,
  Rothman, K. J., Carlin, J. B., Poole, C., Goodman, S. N., and Altman, D. G.
  (2016), "Statistical Tests, P Values, Confidence Intervals, and Power: A
  Guide to Misinterpretations," *European Journal of Epidemiology* 31:337-350.
  DOI: 10.1007/s10654-016-0149-3.
  https://doi.org/10.1007/s10654-016-0149-3
- **[HULLMAN-HOPS-2015]** Hullman, J., Resnick, P., and Adar, E. (2015),
  "Hypothetical Outcome Plots Outperform Error Bars and Violin Plots for
  Inferences about Reliability of Variable Ordering," *PLOS ONE*
  10(11):e0142444. DOI: 10.1371/journal.pone.0142444.
  https://doi.org/10.1371/journal.pone.0142444
- **[FERNANDES-QUANTILE-DOTPLOTS-2018]** Fernandes, M., Walls, L.,
  Munson, S., Hullman, J., and Kay, M. (2018), "Uncertainty Displays Using
  Quantile Dotplots or CDFs Improve Transit Decision-Making," *CHI 2018*.
  DOI: 10.1145/3173574.3173718.
  https://doi.org/10.1145/3173574.3173718
- **[PADILLA-DECISION-2018]** Padilla, L. M., Creem-Regehr, S. H.,
  Hegarty, M., and Stefanucci, J. K. (2018), "Decision Making with
  Visualizations: A Cognitive Framework Across Disciplines," *Cognitive
  Research: Principles and Implications* 3:29. DOI:
  10.1186/s41235-018-0120-9.
  https://doi.org/10.1186/s41235-018-0120-9
- **[BUJA-VISUAL-INFERENCE-2009]** Buja, A., Cook, D., Hofmann, H.,
  Lawrence, M., Lee, E.-K., Swayne, D. F., and Wickham, H. (2009),
  "Statistical Inference for Exploratory Data Analysis and Model Diagnostics,"
  *Philosophical Transactions of the Royal Society A* 367(1906):4361-4383.
  DOI: 10.1098/rsta.2009.0120.
  https://doi.org/10.1098/rsta.2009.0120
- **[WICKHAM-GRAPHICAL-INFERENCE-2010]** Wickham, H., Cook, D.,
  Hofmann, H., and Buja, A. (2010), "Graphical Inference for Infovis,"
  *IEEE Transactions on Visualization and Computer Graphics* 16(6):973-979.
  DOI: 10.1109/TVCG.2010.161.
  https://doi.org/10.1109/TVCG.2010.161
- **[HARROWER-COLORBREWER-2003]** Harrower, M., and Brewer, C. A. (2003),
  "ColorBrewer.org: An Online Tool for Selecting Colour Schemes for Maps,"
  *The Cartographic Journal* 40(1):27-37. DOI:
  10.1179/000870403235002042.
  https://doi.org/10.1179/000870403235002042
- **[SZAFIR-COLOR-DIFFERENCE-2018]** Szafir, D. A. (2018), "Modeling Color
  Difference for Visualization Design," *IEEE Transactions on Visualization and
  Computer Graphics* 24(1):392-401. DOI: 10.1109/TVCG.2017.2744359.
  https://doi.org/10.1109/TVCG.2017.2744359
- **[FRIENDLY-CORRGRAMS-2002]** Friendly, M. (2002), "Corrgrams: Exploratory
  Displays for Correlation Matrices," *The American Statistician*
  56(4):316-324. DOI: 10.1198/000313002533.
  https://doi.org/10.1198/000313002533
- **[WILKINSON-FRIENDLY-HEATMAP-2009]** Wilkinson, L., and Friendly, M.
  (2009), "The History of the Cluster Heat Map," *The American Statistician*
  63(2):179-184. DOI: 10.1198/tas.2009.0033.
  https://doi.org/10.1198/tas.2009.0033
- **[ALLEN-RAINCLOUD-2019]** Allen, M., Poggiali, D., Whitaker, K.,
  Marshall, T. R., van Langen, J., and Kievit, R. A. (2019), "Raincloud
  Plots: A Multi-Platform Tool for Robust Data Visualization," *Wellcome Open
  Research* 4:63. DOI: 10.12688/wellcomeopenres.15191.2.
  https://doi.org/10.12688/wellcomeopenres.15191.2
- **[TALBOT-BARCHARTS-2014]** Talbot, J., Setlur, V., and Anand, A. (2014),
  "Four Experiments on the Perception of Bar Charts," *IEEE Transactions on
  Visualization and Computer Graphics* 20(12):2152-2160. DOI:
  10.1109/TVCG.2014.2346320.
  https://doi.org/10.1109/TVCG.2014.2346320
- **[ARMSTRONG-MIX-EFFECTS-2014]** Armstrong, Z., and Wattenberg, M. (2014),
  "Visualizing Statistical Mix Effects and Simpson's Paradox," *IEEE
  Transactions on Visualization and Computer Graphics* 20(12):2132-2141. DOI:
  10.1109/TVCG.2014.2346297.
  https://doi.org/10.1109/TVCG.2014.2346297
- **[CORRELL-REGRESSION-BY-EYE-2017]** Correll, M., and Heer, J. (2017),
  "Regression by Eye: Estimating Trends in Bivariate Visualizations," *CHI
  2017*. DOI: 10.1145/3025453.3025922.
  https://doi.org/10.1145/3025453.3025922
- **[MAJUMDER-LINEAR-VIS-INFERENCE-2013]** Majumder, M., Hofmann, H., and
  Cook, D. (2013), "Validation of Visual Statistical Inference, Applied to
  Linear Models," *Journal of the American Statistical Association*
  108(503):942-956. DOI: 10.1080/01621459.2013.808157.
  https://doi.org/10.1080/01621459.2013.808157
- **[AMAR-LOW-LEVEL-TASKS-2005]** Amar, R., Eagan, J., and Stasko, J. (2005),
  "Low-Level Components of Analytic Activity in Information Visualization,"
  *IEEE Symposium on Information Visualization*, 111-117. DOI:
  10.1109/INFVIS.2005.1532136.
  https://doi.org/10.1109/INFVIS.2005.1532136
- **[MCKENNA-DESIGN-ACTIVITY-2014]** McKenna, S., Mazur, D., Agutter, J., and
  Meyer, M. (2014), "Design Activity Framework for Visualization Design,"
  *IEEE Transactions on Visualization and Computer Graphics* 20(12):2191-2200.
  DOI: 10.1109/TVCG.2014.2346331.
  https://doi.org/10.1109/TVCG.2014.2346331
- **[NEWMAN-WITHIN-BAR-2012]** Newman, G. E., and Scholl, B. J. (2012), "Bar
  Graphs Depicting Averages Are Perceptually Misinterpreted: The
  Within-the-Bar Bias," *Psychonomic Bulletin & Review* 19:601-607. DOI:
  10.3758/s13423-012-0247-5.
  https://doi.org/10.3758/s13423-012-0247-5
- **[PENTONEY-BERGER-CI-BAR-2016]** Pentoney, C. S., and Berger, D. E. (2016),
  "Confidence Intervals and the Within-the-Bar Bias," *The American
  Statistician* 70(2):215-220. DOI: 10.1080/00031305.2016.1141706.
  https://doi.org/10.1080/00031305.2016.1141706
- **[HOFMANN-LETTER-VALUE-2017]** Hofmann, H., Wickham, H., and Kafadar, K.
  (2017), "Letter-Value Plots: Boxplots for Large Data," *Journal of
  Computational and Graphical Statistics* 26(3):469-477. DOI:
  10.1080/10618600.2017.1305277.
  https://doi.org/10.1080/10618600.2017.1305277
- **[BORLAND-RAINBOW-2007]** Borland, D., and Taylor, R. M. II (2007),
  "Rainbow Color Map (Still) Considered Harmful," *IEEE Computer Graphics and
  Applications* 27(2):14-17. DOI: 10.1109/MCG.2007.323435.
  https://doi.org/10.1109/MCG.2007.323435
- **[EISEN-CLUSTER-HEATMAP-1998]** Eisen, M. B., Spellman, P. T., Brown, P. O.,
  and Botstein, D. (1998), "Cluster Analysis and Display of Genome-Wide
  Expression Patterns," *Proceedings of the National Academy of Sciences*
  95(25):14863-14868. DOI: 10.1073/pnas.95.25.14863.
  https://doi.org/10.1073/pnas.95.25.14863
- **[PANDEY-DECEPTIVE-VIS-2015]** Pandey, A. V., Rall, K., Satterthwaite, M. L.,
  Nov, O., and Bertini, E. (2015), "How Deceptive Are Deceptive
  Visualizations?: An Empirical Analysis of Common Distortion Techniques,"
  *CHI 2015*, 1469-1478. DOI: 10.1145/2702123.2702608.
  https://doi.org/10.1145/2702123.2702608
- **[MACEACHREN-UNCERTAINTY-2005]** MacEachren, A. M., Robinson, A.,
  Hopper, S., Gardner, S., Murray, R., Gahegan, M., and Hetzler, E. (2005),
  "Visualizing Geospatial Information Uncertainty: What We Know and What We
  Need to Know," *Cartography and Geographic Information Science* 32(3):139-160.
  DOI: 10.1559/1523040054738936.
  https://doi.org/10.1559/1523040054738936
- **[PLAISANT-INFOVIS-EVAL-2004]** Plaisant, C. (2004), "The Challenge of
  Information Visualization Evaluation," *AVI 2004*, 109-116. DOI:
  10.1145/989863.989880.
  https://doi.org/10.1145/989863.989880
- **[SARAIYA-INSIGHT-EVAL-2005]** Saraiya, P., North, C., and Duca, K. (2005),
  "An Insight-Based Methodology for Evaluating Bioinformatics Visualizations,"
  *IEEE Transactions on Visualization and Computer Graphics* 11(4):443-456.
  DOI: 10.1109/TVCG.2005.53.
  https://doi.org/10.1109/TVCG.2005.53
- **[KALE-HOPS-TRENDS-2019]** Kale, A., Nguyen, F., Kay, M., and Hullman, J.
  (2019), "Hypothetical Outcome Plots Help Untrained Observers Judge Trends in
  Ambiguous Data," *IEEE Transactions on Visualization and Computer Graphics*
  25(1):892-902. DOI: 10.1109/TVCG.2018.2864909.
  https://doi.org/10.1109/TVCG.2018.2864909
- **[KALE-EFFECT-SIZE-DECISIONS-2021]** Kale, A., Kay, M., and Hullman, J.
  (2021), "Visual Reasoning Strategies for Effect Size Judgments and
  Decisions," *IEEE Transactions on Visualization and Computer Graphics*
  27(2):272-282. DOI: 10.1109/TVCG.2020.3030335.
  https://doi.org/10.1109/TVCG.2020.3030335
- **[KIEVIT-SIMPSON-GUIDE-2013]** Kievit, R. A., Frankenhuis, W. E.,
  Waldorp, L. J., and Borsboom, D. (2013), "Simpson's Paradox in Psychological
  Science: A Practical Guide," *Frontiers in Psychology* 4:513. DOI:
  10.3389/fpsyg.2013.00513.
  https://doi.org/10.3389/fpsyg.2013.00513
- **[COHEN-EARTH-ROUND-1994]** Cohen, J. (1994), "The Earth Is Round
  (p < .05)," *American Psychologist* 49(12):997-1003. DOI:
  10.1037/0003-066X.49.12.997.
  https://doi.org/10.1037/0003-066X.49.12.997
- **[WEISSGERBER-REVEAL-2019]** Weissgerber, T. L., Winham, S. J.,
  Heinzen, E. P., Milin-Lazovic, J., Garcia-Valencia, O., Bukumiric, Z.,
  Savic, M. D., Garovic, V. D., and Milic, N. M. (2019), "Reveal, Don't
  Conceal: Transforming Data Visualization to Improve Transparency,"
  *Circulation* 140(18):1506-1518. DOI: 10.1161/CIRCULATIONAHA.118.037777.
  https://doi.org/10.1161/CIRCULATIONAHA.118.037777
- **[MIDWAY-EFFECTIVE-VIS-2020]** Midway, S. R. (2020), "Principles of
  Effective Data Visualization," *Patterns* 1(9):100141. DOI:
  10.1016/j.patter.2020.100141.
  https://doi.org/10.1016/j.patter.2020.100141
- **[KELLEHER-WAGENER-2011]** Kelleher, C., and Wagener, T. (2011), "Ten
  Guidelines for Effective Data Visualization in Scientific Publications,"
  *Environmental Modelling & Software* 26(6):822-827. DOI:
  10.1016/j.envsoft.2010.12.006.
  https://doi.org/10.1016/j.envsoft.2010.12.006
- **[WASKOM-SEABORN-2021]** Waskom, M. L. (2021), "seaborn: Statistical Data
  Visualization," *Journal of Open Source Software* 6(60):3021. DOI:
  10.21105/joss.03021.
  https://doi.org/10.21105/joss.03021
- **[WARE-COLOR-SEQUENCES-1988]** Ware, C. (1988), "Color Sequences for
  Univariate Maps: Theory, Experiments and Principles," *IEEE Computer Graphics
  and Applications* 8(5):41-49. DOI: 10.1109/38.7760.
  https://doi.org/10.1109/38.7760
- **[ALIPOURFARD-TREND-2018]** Alipourfard, N., Fennell, P. G., and
  Lerman, K. (2018), "Can You Trust the Trend? Discovering Simpson's Paradoxes
  in Social Data," *WSDM 2018*, 19-27. DOI: 10.1145/3159652.3159684.
  https://doi.org/10.1145/3159652.3159684
- **[DIMARA-BIASES-2020]** Dimara, E., Franconeri, S., Plaisant, C.,
  Bezerianos, A., and Dragicevic, P. (2020), "A Task-Based Taxonomy of
  Cognitive Biases for Information Visualization," *IEEE Transactions on
  Visualization and Computer Graphics* 26(2):1413-1432. DOI:
  10.1109/TVCG.2018.2872577.
  https://doi.org/10.1109/TVCG.2018.2872577
- **[ZACKS-TVERSKY-1999]** Zacks, J., and Tversky, B. (1999), "Bars and Lines:
  A Study of Graphic Communication," *Memory & Cognition* 27(6):1073-1079.
  DOI: 10.3758/BF03201236.
  https://doi.org/10.3758/BF03201236
- **[GARDNER-ALTMAN-CI-1986]** Gardner, M. J., and Altman, D. G. (1986),
  "Confidence Intervals Rather Than P Values: Estimation Rather Than Hypothesis
  Testing," *British Medical Journal* 292(6522):746-750. DOI:
  10.1136/bmj.292.6522.746.
  https://doi.org/10.1136/bmj.292.6522.746
- **[HINTZE-VIOLIN-1998]** Hintze, J. L., and Nelson, R. D. (1998), "Violin
  Plots: A Box Plot-Density Trace Synergism," *The American Statistician*
  52(2):181-184. DOI: 10.1080/00031305.1998.10480559.
  https://doi.org/10.1080/00031305.1998.10480559
- **[ENGLE-CLUSTER-HEATMAP-2017]** Engle, S., Whalen, S., Joshi, A., and
  Pollard, K. S. (2017), "Unboxing Cluster Heatmaps," *BMC Bioinformatics*
  18(Suppl 2):63. DOI: 10.1186/s12859-016-1442-6.
  https://doi.org/10.1186/s12859-016-1442-6
- **[GRAFFELMAN-CORRELATION-2023]** Graffelman, J., and de Leeuw, J. (2023),
  "Improved Approximation and Visualization of the Correlation Matrix," *The
  American Statistician* 77(4):432-442. DOI: 10.1080/00031305.2023.2186952.
  https://doi.org/10.1080/00031305.2023.2186952
- **[JAVED-MULTI-TIME-SERIES-2010]** Javed, W., McDonnel, B., and
  Elmqvist, N. (2010), "Graphical Perception of Multiple Time Series," *IEEE
  Transactions on Visualization and Computer Graphics* 16(6):927-934. DOI:
  10.1109/TVCG.2010.162.
  https://doi.org/10.1109/TVCG.2010.162
- **[AIGNER-TIME-ORIENTED-2008]** Aigner, W., Miksch, S., Muller, W.,
  Schumann, H., and Tominski, C. (2008), "Visual Methods for Analyzing
  Time-Oriented Data," *IEEE Transactions on Visualization and Computer
  Graphics* 14(1):47-60. DOI: 10.1109/TVCG.2007.70415.
  https://doi.org/10.1109/TVCG.2007.70415
- **[HOFMANN-GRAPHICAL-TESTS-2012]** Hofmann, H., Follett, L.,
  Majumder, M., and Cook, D. (2012), "Graphical Tests for Power Comparison of
  Competing Designs," *IEEE Transactions on Visualization and Computer
  Graphics* 18(12):2441-2448. DOI: 10.1109/TVCG.2012.230.
  https://doi.org/10.1109/TVCG.2012.230
- **[HULLMAN-IMAGINING-REPLICATIONS-2018]** Hullman, J., Kay, M.,
  Kim, Y.-S., and Shrestha, S. (2018), "Imagining Replications: Graphical
  Prediction and Discrete Visualizations Improve Recall and Estimation of
  Effect Uncertainty," *IEEE Transactions on Visualization and Computer
  Graphics* 24(1):446-456. DOI: 10.1109/TVCG.2017.2743898.
  https://doi.org/10.1109/TVCG.2017.2743898
- **[FRANS-MEASUREMENT-ERROR-2023]** Frans, N., Hummelen, B.,
  Albers, C. J., and Paap, M. C. S. (2023), "Visualizing Uncertainty to
  Promote Clinicians' Understanding of Measurement Error," *Assessment*
  30(8):2449-2460. DOI: 10.1177/10731911221147042.
  https://doi.org/10.1177/10731911221147042
- **[ROBINSON-VIS-EXPERIMENTS-2025]** Robinson, E., Hofmann, H., and
  Vanderplas, S. (2025), "A Guide to Designing Experiments to Test Statistical
  Graphics," *WIREs Computational Statistics*. DOI: 10.1002/wics.70032.
  https://doi.org/10.1002/wics.70032
- **[PEARL-SIMPSON-2014]** Pearl, J. (2014), "Comment: Understanding
  Simpson's Paradox," *The American Statistician* 68(1):8-13. DOI:
  10.1080/00031305.2014.876829.
  https://doi.org/10.1080/00031305.2014.876829
- **[GU-COMPLEXHEATMAP-2016]** Gu, Z., Eils, R., and Schlesner, M. (2016),
  "Complex Heatmaps Reveal Patterns and Correlations in Multidimensional
  Genomic Data," *Bioinformatics* 32(18):2847-2850. DOI:
  10.1093/bioinformatics/btw313.
  https://doi.org/10.1093/bioinformatics/btw313
- **[HEER-HORIZON-2009]** Heer, J., Kong, N., and Agrawala, M. (2009),
  "Sizing the Horizon: The Effects of Chart Size and Layering on the Graphical
  Perception of Time Series Visualizations," *CHI 2009*, 1303-1312. DOI:
  10.1145/1518701.1518897.
  https://doi.org/10.1145/1518701.1518897
- **[MURDOCH-CHOW-CORRMATRIX-1996]** Murdoch, D. J., and Chow, E. D. (1996),
  "A Graphical Display of Large Correlation Matrices," *The American
  Statistician* 50(2):178-180. DOI: 10.1080/00031305.1996.10474371.
  https://doi.org/10.1080/00031305.1996.10474371
- **[SAKET-TASK-EFFECTIVENESS-2019]** Saket, B., Endert, A., and
  Demiralp, C. (2019), "Task-Based Effectiveness of Basic Visualizations,"
  *IEEE Transactions on Visualization and Computer Graphics* 25(7):2505-2512.
  DOI: 10.1109/TVCG.2018.2829750.
  https://doi.org/10.1109/TVCG.2018.2829750
- **[TORY-HUMAN-FACTORS-2004]** Tory, M., and Moller, T. (2004), "Human
  Factors in Visualization Research," *IEEE Transactions on Visualization and
  Computer Graphics* 10(1):72-84. DOI: 10.1109/TVCG.2004.1260759.
  https://doi.org/10.1109/TVCG.2004.1260759
- **[SULLIVAN-EFFECT-SIZE-2012]** Sullivan, G. M., and Feinn, R. (2012),
  "Using Effect Size-or Why the P Value Is Not Enough," *Journal of Graduate
  Medical Education* 4(3):279-282. DOI: 10.4300/JGME-D-12-00156.1.
  https://doi.org/10.4300/JGME-D-12-00156.1
- **[BELIA-CI-MISUNDERSTANDING-2005]** Belia, S., Fidler, F., Williams, J.,
  and Cumming, G. (2005), "Researchers Misunderstand Confidence Intervals and
  Standard Error Bars," *Psychological Methods* 10(4):389-396. DOI:
  10.1037/1082-989X.10.4.389.
  https://doi.org/10.1037/1082-989X.10.4.389
- **[MORELAND-DIVERGING-COLOR-2009]** Moreland, K. (2009), "Diverging Color
  Maps for Scientific Visualization," *Advances in Visual Computing - ISVC
  2009*, LNCS 5876:92-103. DOI: 10.1007/978-3-642-10520-3_9.
  https://doi.org/10.1007/978-3-642-10520-3_9
- **[HULLMAN-PURSUIT-ERROR-2019]** Hullman, J., Qiao, X., Correll, M.,
  Kale, A., and Kay, M. (2019), "In Pursuit of Error: A Survey of Uncertainty
  Visualization Evaluation," *IEEE Transactions on Visualization and Computer
  Graphics* 25(1):903-913. DOI: 10.1109/TVCG.2018.2864889.
  https://doi.org/10.1109/TVCG.2018.2864889
- **[HOFMAN-INFERENTIAL-UNCERTAINTY-2020]** Hofman, J. M., Goldstein, D. G.,
  and Hullman, J. (2020), "How Visualizing Inferential Uncertainty Can Mislead
  Readers About Treatment Effects in Scientific Results," *CHI 2020*. DOI:
  10.1145/3313831.3376454.
  https://doi.org/10.1145/3313831.3376454
- **[BOSTOCK-PROTOVIS-2009]** Bostock, M., and Heer, J. (2009), "Protovis: A
  Graphical Toolkit for Visualization," *IEEE Transactions on Visualization and
  Computer Graphics* 15(6):1121-1128. DOI: 10.1109/TVCG.2009.174.
  https://doi.org/10.1109/TVCG.2009.174
- **[HUBERT-ADJUSTED-BOXPLOT-2008]** Hubert, M., and Vandervieren, E. (2008),
  "An Adjusted Boxplot for Skewed Distributions," *Computational Statistics &
  Data Analysis* 52(12):5186-5201. DOI: 10.1016/j.csda.2007.11.008.
  https://doi.org/10.1016/j.csda.2007.11.008
- **[BLYTH-SIMPSON-1972]** Blyth, C. R. (1972), "On Simpson's Paradox and
  the Sure-Thing Principle," *Journal of the American Statistical Association*
  67(338):364-366. DOI: 10.1080/01621459.1972.10482387.
  https://doi.org/10.1080/01621459.1972.10482387
- **[OLSON-BREWER-COLORVISION-1997]** Olson, J. M., and Brewer, C. A. (1997),
  "An Evaluation of Color Selections to Accommodate Map Users with Color-Vision
  Impairments," *Annals of the Association of American Geographers* 87(1).
  DOI: 10.1111/0004-5608.00043.
  https://doi.org/10.1111/0004-5608.00043
- **[BARJOSEPH-LEAFORDER-2001]** Bar-Joseph, Z., Gifford, D. K., and
  Jaakkola, T. S. (2001), "Fast Optimal Leaf Ordering for Hierarchical
  Clustering," *Bioinformatics* 17(suppl_1):S22-S29. DOI:
  10.1093/bioinformatics/17.suppl_1.S22.
  https://doi.org/10.1093/bioinformatics/17.suppl_1.S22
- **[ROBERTSON-TREND-ANIMATION-2008]** Robertson, G., Fernandez, R.,
  Fisher, D., Lee, B., and Stasko, J. (2008), "Effectiveness of Animation in
  Trend Visualization," *IEEE Transactions on Visualization and Computer
  Graphics* 14(6):1325-1332. DOI: 10.1109/TVCG.2008.125.
  https://doi.org/10.1109/TVCG.2008.125
- **[FRIENDLY-KWAN-EFFECTORDER-2003]** Friendly, M., and Kwan, E. (2003),
  "Effect Ordering for Data Displays," *Computational Statistics & Data
  Analysis* 43(4):509-539. DOI: 10.1016/S0167-9473(02)00290-6.
  https://doi.org/10.1016/S0167-9473(02)00290-6
- **[BRUMAR-DECISION-TYPOLOGY-2025]** Brumar, C. D., Molnar, S.,
  Appleby, G., Potter, K., and Chang, R. (2025), "A Typology of
  Decision-Making Tasks for Visualization," *IEEE Transactions on Visualization
  and Computer Graphics* 31(10):8536-8551. DOI: 10.1109/TVCG.2025.3572842.
  https://doi.org/10.1109/TVCG.2025.3572842
- **[PATTERSON-COGNITION-2014]** Patterson, R. E., Blaha, L. M.,
  Grinstein, G. G., Liggett, K. K., Kaveney, D. E., Sheldon, K. C.,
  Havig, P. R., and Moore, J. A. (2014), "A Human Cognition Framework for
  Information Visualization," *Computers & Graphics* 42:42-58. DOI:
  10.1016/j.cag.2014.03.002.
  https://doi.org/10.1016/j.cag.2014.03.002
- **[LI-LINEUP-RESIDUALS-2024]** Li, W., Cook, D., Tanaka, E., and
  VanderPlas, S. (2024), "A Plot Is Worth a Thousand Tests: Assessing Residual
  Diagnostics with the Lineup Protocol," *Journal of Computational and
  Graphical Statistics* 33(4):1497-1511. DOI: 10.1080/10618600.2024.2344612.
  https://doi.org/10.1080/10618600.2024.2344612
- **[SATYANARAYAN-REACTIVE-VEGA-2016]** Satyanarayan, A., Russell, R.,
  Hoffswell, J., and Heer, J. (2016), "Reactive Vega: A Streaming Dataflow
  Architecture for Declarative Interactive Visualization," *IEEE Transactions on
  Visualization and Computer Graphics* 22(1):659-668. DOI:
  10.1109/TVCG.2015.2467091.
  https://doi.org/10.1109/TVCG.2015.2467091
- **[BUJACK-COLORMAPS-2018]** Bujack, R., Turton, T. L., Samsel, F.,
  Ware, C., Rogers, D. H., and Ahrens, J. (2018), "The Good, the Bad, and the
  Ugly: A Theoretical Framework for the Assessment of Continuous Colormaps,"
  *IEEE Transactions on Visualization and Computer Graphics* 24(1):923-933.
  DOI: 10.1109/TVCG.2017.2743978.
  https://doi.org/10.1109/TVCG.2017.2743978
- **[HYNDMAN-FAN-QUANTILES-1996]** Hyndman, R. J., and Fan, Y. (1996),
  "Sample Quantiles in Statistical Packages," *The American Statistician*
  50(4):361-365. DOI: 10.1080/00031305.1996.10473566.
  https://doi.org/10.1080/00031305.1996.10473566
- **[KIRSCHENBAUM-UNCERTAINTY-2014]** Kirschenbaum, S. S., Trafton, J. G.,
  Schunn, C. D., and Trickett, S. B. (2014), "Visualizing Uncertainty: The
  Impact on Performance," *Human Factors* 56(3):509-520. DOI:
  10.1177/0018720813498093.
  https://doi.org/10.1177/0018720813498093

## Framework provenance

The analysis machinery (sectors, Tech Tree, Fermi, projections, business plans,
portfolio analysis) is implemented in `src/entotech/` and tested in `tests/`.
Methods are standard: CAGR compounding, logistic (Bass-style) adoption,
TAM/SAM/SOM funnels, triangular-Monte-Carlo Fermi estimation with comonotonic
bracketing, and discounted-cash-flow NPV/IRR.
