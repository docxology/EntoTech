# References & Sources

> **Provenance status.** As of the 2026-05-29 scholarship-grounding pass, this
> framework's seed values are **no longer 100% unsourced**. Load-bearing anchors
> (pollination economic value, US pollination/almond fees, global feed & fishmeal
> tonnage, EU novel-food approvals, maggot-therapy and biomedical-fibroin market
> sizes, total silk/vector/termite/pest-control context) are now bound to the
> primary and secondary sources below and tagged **FACT** where a peer-reviewed,
> government, trade-association, or SEC source pins them. Nascent-niche figures
> with wide vendor dispersion remain **ESTIMATE** with a *cited, triangulated*
> source string. Full triangulation and confidence grading:
> [`docs/market_research_dossier.md`](../docs/market_research_dossier.md).

## How sourcing works here

Every number is bound in `data/claim_ledger.yaml` and `data/*.yaml` to a `source`
string, a `confidence` level, and a `tag` (FACT / ESTIMATE / MODEL). To convert an
ESTIMATE into a sourced FACT: edit the `value` and `source`, flip `tag` to `FACT`,
add the citation below, and re-run the three scripts — `corpus.provenance_breakdown()`
shows the FACT share rising.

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
  Platform on Biodiversity and Ecosystem Services. https://www.ipbes.net/node/11774 —
  **USD 235–577 billion/yr** of annual global crop output *directly depends on*
  pollinators (a dependence figure, not an "at-risk loss" figure); >75% of food
  crops are pollinator-dependent.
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
- **[EC-NOVELFOOD]** European Commission, Approval of insects as Novel Food.
  https://food.ec.europa.eu/food-safety/novel-food/authorisations/approval-insect-novel-food_en —
  Four species authorised (yellow mealworm, migratory locust, house cricket,
  lesser mealworm/buffalo worm); UV-treated mealworm powder added 20 Jan 2025;
  5 further applications under EFSA evaluation.
- **[ALLTECH-FEED-2024]** Alltech, *14th Annual Global Feed Survey* (2024), via
  World-Grain. https://www.alltech.com/agri-food-outlook —
  Global compound feed production **1.39 billion tonnes** (2024).
- **[IFFO-FISHMEAL]** IFFO – The Marine Ingredients Organisation, global fishmeal
  & fish-oil production estimates.
  https://www.iffo.com/global-fishmeal-and-fish-oil-production-well-track —
  Global fishmeal production **~5.6 Mt/yr** (displaceable premium-protein target).
- **[ROLLINS-2024]** Rollins, Inc. Q4 & Full-Year 2024 Financial Results (PR/SEC).
  https://www.prnewswire.com/news-releases/rollins-inc-reports-fourth-quarter-and-full-year-2024-financial-results-302375212.html —
  FY2024 revenue **USD 3.389 billion** (+10.3% YoY) — incumbent pest-control scale.
- **[EPA-TERMITE]** US EPA, "Termites: How to Identify and Control Them" (and widely
  cited USDA/extension figures): **~USD 5 billion/yr** in US structural termite damage
  and treatment. https://www.epa.gov/safepestcontrol/termites-how-identify-and-control-them
- **[RABOBANK-2021]** Rabobank, "No Longer Crawling: Insect Protein to Come of Age
  in the 2020s" (Feb 2021).
  https://research.rabobank.com/far/en/sectors/animal-protein/insect-protein.html —
  Insect-protein demand **~500,000 t/yr by 2030** (aqua 200k · pet 150k · poultry 70k · swine 30k).
- **[MDPI-BSF-LIPID]** "Lauric Acid from the Black Soldier Fly…," *Sustainability*
  (2023). https://www.mdpi.com/2071-1050/15/13/10383 —
  Lauric acid = **28–50%** (up to 76%) of BSF larval lipids.
- **[MDPI-INSECT-CHITIN]** "Insect-Derived Chitin and Chitosan: A Still Unexploited
  Resource," *Sustainability* (2023). https://www.mdpi.com/2071-1050/15/6/4864 —
  Chitin/chitosan supply is shellfish-dominated; insect-derived chitin is an
  emerging alternative.

## Secondary market-research sources (vendor — ESTIMATE-grade, triangulated)

> Syndicated, paywalled methodologies; the same niche is sized 5–15× apart across
> firms. Cited for the *range*, not as ground truth. Confidence ≤ medium.

- **[FEED-MARKET]** Mordor Intelligence, *Insect Feed Market* (fetched): USD 1.28 B
  (2025) → 2.84 B (2031), **14.18% CAGR**; BSF = 61.6% of feed market.
  https://www.mordorintelligence.com/industry-reports/insect-feed-market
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
  (2024): ~USD 2.0 B cumulative to mid-2024. IPIFF EU capacity 122k MT (2025) →
  870k MT (2030). https://rethinkpriorities.org/research-area/investments-into-insect-farming/
- **[BSF-CAPACITY]** InnovaFeed Nesle 15,000 t/yr; Decatur (US, w/ ADM) 60,000 t/yr
  planned; Ÿnsect ~200,000 t/yr full design, >USD 600 M raised.
  https://www.salmonbusiness.com/innovafeed-launches-worlds-largest-insect-factory-announces-new-us-site-and-closes-e140-million-in-new-fundraising/

## Framework provenance

The analysis machinery (sectors, Tech Tree, Fermi, projections, business plans,
portfolio analysis) is implemented in `src/entotech/` and tested in `tests/`.
Methods are standard: CAGR compounding, logistic (Bass-style) adoption,
TAM/SAM/SOM funnels, triangular-Monte-Carlo Fermi estimation with comonotonic
bracketing, and discounted-cash-flow NPV/IRR.
