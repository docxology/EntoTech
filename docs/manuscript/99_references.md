# References and Source Ledger

> **Provenance status.** As of the 2026-05-29 scholarship-grounding pass, this
> framework's seed values are **no longer 100% unsourced**. Load-bearing anchors
> (pollination economic value, US pollination/almond fees, global feed & fishmeal
> tonnage, EU novel-food approvals, maggot-therapy and biomedical-fibroin market
> sizes, total silk/vector/termite/pest-control context) are now bound to the
> primary and secondary sources below and tagged **FACT** where a peer-reviewed,
> government, trade-association, or SEC source pins them. Nascent-niche figures
> with wide vendor dispersion remain **ESTIMATE** with a *cited, triangulated*
> source string. Full triangulation and confidence grading:
> [`docs/market_research_dossier.md`](../market_research_dossier.md).

## How Sourcing Works Here

Every number is bound in `data/claim_ledger.yaml` and `data/*.yaml` to a `source`
string, a `confidence` level, and a `tag` (FACT / ESTIMATE / MODEL). To convert an
ESTIMATE into a sourced FACT: edit the `value` and `source`, flip `tag` to `FACT`,
add the citation below, and re-run the three scripts — `corpus.provenance_breakdown()`
shows the FACT share rising.

Historical primary sources are FACT-grade only for the existence, date, and
content-bound framing of the cited work. They do not promote market-size,
adoption, or venture-return estimates.

---

## Primary sources (peer-reviewed / government / trade / filings) — FACT-grade

- **[GALLAI-2009]** Gallai N., Salles J.-M., Settele J., Vaissière B.E. (2009).
  "Economic valuation of the vulnerability of world agriculture confronted with
  pollinator decline." *Ecological Economics*
  {{source_values.gallai_pollination_value_evidence_2009.journal_volume}}({{source_values.gallai_pollination_value_evidence_2009.journal_issue}}):{{source_values.gallai_pollination_value_evidence_2009.first_page}}–{{source_values.gallai_pollination_value_evidence_2009.last_page}}.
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
  US pollination spend **> USD 400 M** on
  {{source_values.us_pollination_services_2024.million_acres_pollinated:.3f}} M acres;
  almond fee **USD {{source_values.us_pollination_services_2024.usd_per_almond_colony}}/colony**;
  almond pollination receipts
  **USD {{source_values.us_pollination_services_2024.million_usd_almond_pollination:.1f}} M**
  (~81% of US total).
- **[USDA-POLLINATION-2025]** USDA NASS, *Cost of Pollination* report released
  13 Feb 2026. https://release.nass.usda.gov/reports/cospol25.pdf —
  Region 6 & 7 almond pollination fee **USD 209/colony** in 2025, up from
  **USD {{source_values.us_pollination_cost_report_2025.usd_per_almond_colony_2024}}/colony**
  in 2024; almond pollination value
  **USD {{source_values.us_pollination_cost_report_2025.million_usd_almond_pollination_2025:.2f}} M**.
- **[UCDAVIS-ALMOND-2024]** Goodrich B. (UC Davis), "Almond Pollination Season
  Outlook," West Coast Nut, Jan 2024 (fee data from the *California State
  Beekeepers' 2023 Pollination Fee Survey*, reported by Goodrich).
  https://wcngg.com/2024/01/10/almond-pollination-season-outlook-how-to-cut-pollination-expenses-other-considerations/ —
  Almond pollination fee **~USD 196–209/colony** (2023–24).
- **[FAO-2013]** van Huis A. et al. / FAO (2013). *Edible Insects: Future Prospects
  for Food and Feed Security.* FAO Forestry Paper
  {{source_values.fao_entomophagy_baseline_2013.forestry_paper_number}}.
  https://www.fao.org/4/i3253e/i3253e.pdf — **≥ 2 billion** people consume insects;
  **1,900+** edible species documented.
- **[EC-NOVELFOOD]** European Commission, Approval of insects as Novel Food.
  https://food.ec.europa.eu/food-safety/novel-food/authorisations/approval-insect-novel-food_en —
  Four species authorised (yellow mealworm, migratory locust, house cricket,
  lesser mealworm/buffalo worm); UV-treated mealworm powder added 20 Jan 2025;
  5 further applications under EFSA evaluation.
- **[ALLTECH-FEED-2024]** Alltech, *14th Annual Global Feed Survey* (2024), via
  World-Grain. https://www.alltech.com/agri-food-outlook —
  Global compound feed production **1.39 billion tonnes** (2024). Holds the 2024
  vintage; superseded for current use by [ALLTECH-FEED-2026].
- **[IFFO-FISHMEAL]** IFFO – The Marine Ingredients Organisation, global fishmeal
  & fish-oil production estimates.
  https://www.iffo.com/global-fishmeal-and-fish-oil-production-well-track —
  Global fishmeal production **~5.6 Mt/yr** (displaceable premium-protein target).
- **[ROLLINS-2024]** Rollins, Inc. Q4 & Full-Year 2024 Financial Results (PR/SEC).
  https://www.prnewswire.com/news-releases/rollins-inc-reports-fourth-quarter-and-full-year-2024-financial-results-302375212.html —
  FY2024 revenue **USD 3.389 billion** (+10.3% YoY) — incumbent pest-control scale.
- **[ROLLINS-2025]** Rollins, Inc. FY2025 Form 10-K.
  https://www.rollins.com/investors/financial-information/sec-filings/content/0000084839-26-000008/rol-20251231.htm —
  FY2025 customer-service revenue **USD 3.76105 billion**; termite-and-ancillary
  revenue **USD {{source_values.rollins_incumbent_pest_control_revenue_2025.million_usd_termite_and_ancillary_revenue:.3f}} million**.
- **[EPA-TERMITE]** US EPA, "Termites: How to Identify and Control Them."
  https://www.epa.gov/safepestcontrol/termites-how-identify-and-control-them —
  EPA itself states termites cause **billions of dollars** in structural damage
  yearly and property owners spend **over USD 2 billion** to treat them; the wider
  ~USD 5 billion/yr damage-and-treatment figure is an industry/USDA-derived estimate
  (NPMA/extension), not an EPA statistic, and should be cited as such.
- **[RABOBANK-2021]** Rabobank, "No Longer Crawling: Insect Protein to Come of Age
  in the 2020s" (Feb 2021).
  https://www.rabobank.com/knowledge/q011329132-no-longer-crawling-insect-protein-to-come-of-age-in-the-2020s —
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
  (2024): ~USD 2.0 B cumulative to mid-2024. IPIFF (Nov-2023 factsheet): EU
  insect-PAP capacity may reach c. 650k MT by 2030. https://rethinkpriorities.org/research-area/investments-into-insect-farming/
- **[BSF-CAPACITY]** InnovaFeed Nesle 15,000 t/yr; Decatur (US, w/ ADM) 60,000 t/yr
  planned; Ÿnsect ~200,000 t/yr full design, >USD 600 M raised.
  https://www.salmonbusiness.com/innovafeed-launches-worlds-largest-insect-factory-announces-new-us-site-and-closes-e140-million-in-new-fundraising/

## Evidence-Register Source Keys

These rows mirror `data/evidence_register.yaml` so every diligence fact can be
loaded fail-closed against a reference key.

- **[ARISTOTLE-HISTORIA-ANIMALIUM]** Aristotle, *History of Animals*, c. 350 BCE.
  https://topostext.org/work/101
- **[VARRO-DE-RUSTICA]** Marcus Terentius Varro, *Rerum rusticarum libri tres*
  / *De re rustica*, Book III, c. 37 BCE. https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Varro/de_Re_Rustica/3%2A.html
- **[VIRGIL-GEORGICS-IV]** Virgil, *Georgics*, Book IV, c. 29 BCE.
  https://www.perseus.tufts.edu/hopper/text?doc=Verg.+G.+4
- **[COLUMELLA-DE-RE-RUSTICA-IX]** Lucius Junius Moderatus Columella,
  *De Re Rustica*, Book IX, c. 50 CE; digitized Loeb volume covers Books 5-9.
  https://archive.org/details/L407ColumellaOnAgricultureII59
- **[DIOSCORIDES-DE-MATERIA-MEDICA]** Pedanius Dioscorides, *De materia medica*,
  c. 50-70 CE; translated as *Dioscorides' On Medical Matters*.
  https://archive.org/details/dioscorides-de-materia-medica-2000-english
- **[PLINY-NATURAL-HISTORY-XI]** Pliny the Elder, *Natural History*, Book XI,
  c. 77 CE. http://attalus.org/pliny/hn11a.html
- **[PALLADIUS-OPUS-AGRICULTURAE]** Rutilius Taurus Aemilianus Palladius,
  *Opus agriculturae*, c. 400 CE; Teubner Latin text.
  https://archive.org/details/opusagriculturae00pall
- **[JIA-QIMIN-YAOSHU-544]** Jia Sixie, *Qimin Yaoshu*, c. 544 CE.
  https://ctext.org/wiki.pl?if=en&res=537732
- **[GEOPONICA-AGRICULTURAL-PURSUITS]** *Geoponica*, c. 950 CE compilation;
  English translation *Agricultural Pursuits*.
  https://www.mori.bz.it/gastronomia/Geoponica.pdf
- **[IBN-AL-AWWAM-KITAB-AL-FILAHA]** Ibn al-Awwam, *Kitab al-Filaha*,
  c. late 12th century. https://www.filaha.org/author_ibn_al_awwam.html
- **[ALDROVANDI-DE-INSECTIS-1602]** Ulisse Aldrovandi, *De animalibus insectis
  libri septem*, 1602. https://archive.org/details/bp_2892433
- **[SONG-TIANGONG-KAIWU-1637]** Song Yingxing, *Tiangong Kaiwu*,
  1637. https://ctext.org/tiangong-kaiwu
- **[HOOKE-MICROGRAPHIA-1665]** Robert Hooke, *Micrographia*, 1665.
  https://www.gutenberg.org/ebooks/15491
- **[REDI-GENERATION-INSECTS-1668]** Francesco Redi, *Esperienze intorno alla
  generazione degli insetti*, original work 1668; digitized later edition.
  https://archive.org/details/esperienzeintorn00redi
- **[MALPIGHI-BOMBYCE-1669]** Marcello Malpighi, *Dissertatio epistolica de
  bombyce*, 1669. https://archive.org/details/dissertatioepist00malp
- **[MERIAN-RAUPEN-1679]** Maria Sibylla Merian, *Der Raupen wunderbare
  Verwandelung und sonderbare Blumen-Nahrung*, 1679.
  https://archive.org/details/raupenwunderbar00meri
- **[SWAMMERDAM-HISTORIA-INSECTORUM-1685]** Jan Swammerdam, *Historia insectorum
  generalis*, 1685 illustrated edition.
  https://archive.org/details/CUbiodiversity1125373
- **[SOUTHALL-TREATISE-BUGGS-1730]** John Southall, *A Treatise of Buggs*,
  1730. https://www.gutenberg.org/ebooks/49564
- **[REAUMUR-MEMOIRES-INSECTES-1734]** Rene-Antoine Ferchault de Reaumur,
  *Memoires pour servir a l'histoire des insectes*, 1734-1742.
  https://www.biodiversitylibrary.org/bibliography/34174
- **[LINNAEUS-SYSTEMA-NATURAE-1758]** Carl Linnaeus, *Systema naturae per regna
  tria naturae*, 10th edition, 1758-1759.
  https://www.biodiversitylibrary.org/bibliography/542
- **[HUBER-NOUVELLES-OBSERVATIONS-ABEILLES-1792]** Francois Huber, *Nouvelles
  observations sur les abeilles*, 1792.
  https://www.biodiversitylibrary.org/bibliography/16104
- **[KIRBY-SPENCE-INTRO-ENTOMOLOGY-1816]** William Kirby and William Spence,
  *An introduction to entomology; or, Elements of the natural history of
  insects*, second edition volumes, 1816-1826.
  https://www.biodiversitylibrary.org/bibliography/105744
- **[KOLLAR-INSECTS-INJURIOUS-1840]** Vincenz Kollar, *A treatise on insects
  injurious to gardeners, foresters, & farmers*, English edition, 1840.
  https://catalog.hathitrust.org/Record/006910594
- **[HARRIS-MASSACHUSETTS-INSECTS-1841]** Thaddeus William Harris, *A report on
  the insects of Massachusetts, injurious to vegetation*, 1841.
  https://www.biodiversitylibrary.org/bibliography/6091
- **[LANGSTROTH-HIVE-HONEY-BEE-1853]** L. L. Langstroth, *Langstroth on the hive
  and the honey-bee*, 1853. https://archive.org/details/langstrothonhiv00lang
- **[CURTIS-FARM-INSECTS-1860]** John Curtis, *Farm insects: being the natural
  history and economy of the insects injurious to the field crops of Great Britain
  and Ireland*, 1860. https://www.biodiversitylibrary.org/bibliography/34896
- **[PASTEUR-VERS-A-SOIE-1870]** Louis Pasteur, *Etudes sur la maladie des vers a
  soie: moyen pratique assure de la combattre et d'en prevenir le retour*, 1870.
  https://archive.org/details/b28124583_0001
- **[MANSON-FILARIA-MOSQUITO-1878]** Patrick Manson, "On the Development of
  *Filaria sanguinis hominis*, and on the Mosquito considered as a Nurse,"
  *Journal of the Linnean Society of London. Zoology*, 1878.
  https://www.biodiversitylibrary.org/part/376953
- **[US-ENTOMOLOGICAL-COMMISSION-LOCUST-1878]** United States Entomological
  Commission, *First annual report ... for the year
  {{source_values.us_entomological_commission_locust_report_1878.reporting_year}}*,
  published 1878. [Catalog record](https://catalog.hathitrust.org/Record/002003377) ·
  [Digitized volume](https://archive.org/details/reportofuniteds01unit).
- **[ORMEROD-MANUAL-INJURIOUS-INSECTS-1881]** Eleanor A. Ormerod, *A manual of
  injurious insects: with methods of prevention and remedy for their attacks to
  food crops, forest trees, and fruit*, 1881.
  https://www.biodiversitylibrary.org/bibliography/106966
- **[FINLAY-MOSQUITO-YELLOW-FEVER-1881]** Carlos J. Finlay, "The mosquito
  hypothetically considered as an agent in the transmission of yellow fever
  poison," read 1881; digitized reprint.
  https://archive.org/details/b33448541/page/590/mode/1up
- **[DZIERZON-RATIONAL-BEEKEEPING-1882]** Johann Dzierzon, *Dzierzon's Rational
  Bee-Keeping: Or, The Theory and Practice of Dr. Dzierzon of Carlsmarkt*, 1882.
  https://books.google.com/books?id=l6NbAAAAMAAJ
- **[TASCHENBERG-SCHADEN-NUTZEN-1882]** Ernst Ludwig Taschenberg, *Die Insekten
  nach ihrem Schaden und Nutzen*, 1882.
  https://www.biodiversitylibrary.org/bibliography/1317
- **[HOLT-WHY-NOT-EAT-INSECTS-1885]** Vincent M. Holt, *Why Not Eat Insects?*,
  1885. https://books.google.com/books/about/Why_Not_Eat_Insects.html?id=awNbAAAAQAAJ
- **[RILEY-KOEBELE-VEDALIA-1888]** USDA National Agricultural Library, Charles
  Valentine Riley Collection, biographical note on the 1888 Koebele/Vedalia
  biological-control effort.
  https://www.nal.usda.gov/collections/special-collections/charles-valentine-riley-collection
- **[SMITH-ECONOMIC-ENTOMOLOGY-1896]** John Bernhard Smith, *Economic entomology
  for the farmer and fruit-grower*, 1896.
  https://www.biodiversitylibrary.org/bibliography/51208
- **[ROSS-MALARIAL-MOSQUITOES-BMJ-1897]** Ronald Ross, "On some peculiar
  pigmented cells found in two mosquitos fed on malarial blood," *British Medical
  Journal*, 1897. https://www.bmj.com/content/2/1929/1786
- **[EFSA-INSECT-RISK-2015]** EFSA insect food/feed risk profile. https://www.efsa.europa.eu/en/press/news/151008a
- **[EFSA-INSECT-ALLERGENICITY-2019]** EFSA allergenicity assessment for insects in food and feed. https://efsa.onlinelibrary.wiley.com/doi/10.2903/j.efsa.2019.e170907
- **[INSECT-FOOD-SAFETY-FRAUD-2023]** Peer-reviewed analysis of emerging food safety and fraud risks of novel insect-based foods. https://pmc.ncbi.nlm.nih.gov/articles/PMC10799884/
- **[FSA-EDIBLE-INSECT-RISK-2022]** UK Food Standards Agency risk profile on edible insects, microbial controls, and allergen hazards. https://www.food.gov.uk/research/risk-profile-on-edible-insects
- **[MEALWORM-OCCUPATIONAL-ASTHMA-2026]** Peer-reviewed occupational asthma case report for Tenebrio molitor exposure and worker allergen controls. https://www.jiaci.org/revistas/doi10.18176_jiaci.1175.pdf
- **[ALLTECH-FEED-2025]** Alltech 2025 Agri-Food Outlook feed-production report. https://www.alltech.com/sites/default/files/2025-04/2025%20Alltech%20Agri-Food%20Outlook%20-%20English.pdf
- **[ALLTECH-FEED-2026]** Alltech, *15th Annual Global Feed Survey* (2026 Agri-Food
  Outlook, ~21 Apr 2026). https://www.alltech.com/press-release/2026-alltech-agri-food-outlook-shares-global-feed-production-survey-data —
  Global feed production **1.44 billion tonnes (2025, +2.9% / +40.1 Mt)**; the same
  survey revises 2024 to ~1.40 Bt.
- **[EU-PAP-2021]** Commission Regulation (EU) 2021/1372 on insect processed animal protein in feed. https://eur-lex.europa.eu/eli/reg/2021/1372
- **[EU-INSECT-SUBSTRATES-2017]** Commission Regulation (EU) 2017/893 on farmed-insect processed animal protein and substrate conditions. https://eur-lex.europa.eu/eli/reg/2017/893/oj
- **[EU-FRASS-FERTILISER-2021]** Commission Regulation (EU) 2021/1925 on farmed-insect frass and related animal-by-product rules. https://eur-lex.europa.eu/eli/reg/2021/1925/oj
- **[INSECT-FRASS-COMPOSITION-2024]** Peer-reviewed comparison of insect frass and poultry litter composition, nutrient supply, pathogens, and trace elements. https://pmc.ncbi.nlm.nih.gov/articles/PMC11318615/
- **[MEALWORM-FRASS-FIELD-2025]** Scientific Reports field study of yellow-mealworm frass as a soil amendment and fertility source. https://www.nature.com/articles/s41598-025-87075-8
- **[BSF-FRASS-COMPOSTING-MAIZE-2025]** Frontiers field evaluation of fresh and composted black-soldier-fly frass as maize fertilizer. https://www.frontiersin.org/journals/sustainable-food-systems/articles/10.3389/fsufs.2025.1673188/full
- **[WWF-FUTURE-FEED-2021]** Tesco/WWF Future of Feed report. https://www.wwf.org.uk/sites/default/files/2021-06/The_future_of_feed_July_2021.pdf
- **[WMP-IMPACT-2026]** World Mosquito Program Wolbachia deployment impact page. https://www.worldmosquitoprogram.org/en/work/wolbachia-method/impact
- **[NEJM-WOLBACHIA-MALE-2026]** NEJM male Wolbachia release trial. https://www.nejm.org/doi/10.1056/NEJMoa2503304
- **[INSECT-CHITOSAN-2024]** PubMed-indexed review of insect-derived chitin and chitosan. https://pubmed.ncbi.nlm.nih.gov/38786507/
- **[EPA-IPM-2025]** EPA Integrated Pest Management principles. https://www.epa.gov/safepestcontrol/integrated-pest-management-ipm-principles
- **[EPA-BED-BUG-IPM-2025]** EPA introduction to bed bugs, public-health pest status, resistance, and combined control methods. https://www.epa.gov/bedbugs/introduction-bed-bugs
- **[CDC-IPM-2024]** CDC vector-control IPM components. https://www.cdc.gov/environmental-health-services/php/vector-control-resources/what-is-ipm.html
- **[IPM-MONITORING-AI-IOT-2024]** Peer-reviewed IPM review covering monitoring tools, remote sensing, AI, and IoT pest detection. https://pmc.ncbi.nlm.nih.gov/articles/PMC11465254/
- **[STORED-GRAIN-PHOSPHINE-RESISTANCE-2024]** Peer-reviewed study of phosphine-resistance assay differences in stored-product insects. https://pmc.ncbi.nlm.nih.gov/articles/PMC11508417/
- **[MUSEUM-HERITAGE-IPM-2015]** Peer-reviewed review of insect pests and integrated pest management in museums, libraries, and historic buildings. https://pmc.ncbi.nlm.nih.gov/articles/PMC4553500/
- **[USDA-NIFA-BIOCONTROL]** USDA NIFA biological-control program description. https://www.nifa.usda.gov/grants/programs/biological-control-program
- **[INDIA-SILK-2025]** India Press Information Bureau sericulture production release. https://www.pib.gov.in/PressReleasePage.aspx?PRID=2120877&noshow=1
- **[INSERCO-SILK-STATS]** International Sericultural Commission statistics page. https://www.inserco.org/en/statistics
- **[FAOSTAT-COCOONS-2021]** FAOSTAT silk-worm cocoon production series via UNdata. https://data.un.org/Data.aspx?d=FAO&f=itemCode%3A1185
- **[SILK-FIBROIN-TE-2022]** PubMed-indexed silk-fibroin tissue-engineering review. https://pubmed.ncbi.nlm.nih.gov/35566110/
- **[SILK-DENTAL-SCAFFOLDS-2026]** Review of silk-based biomaterial scaffolds for dental tissue regeneration. https://www.nature.com/articles/s43246-026-01098-w
- **[INSECT-PAIN-REVIEW-2022]** Review of neural and behavioural evidence for insect pain. https://doi.org/10.1016/bs.aiip.2022.10.001
- **[INDUSTRIAL-INSECT-INVASION-2020]** Ecology Letters article on industrial edible-insect rearing as a potential biological-invasion source and biosecurity problem. https://www.biodiversitydynamics.fr/wp-content/uploads/2021/02/InsectRearing.pdf
- **[FIREFLY-GENOMES-2018]** Firefly/click-beetle genome study with luciferase biotechnology context. https://pmc.ncbi.nlm.nih.gov/articles/PMC6191289/
- **[BIOLUM-BIOSENSORS-2024]** PubMed-indexed biosensors review covering bioluminescence methods. https://pubmed.ncbi.nlm.nih.gov/39727835/
- **[BIOLUM-SYSTEMS-2019]** PubMed-indexed review of undercharacterized natural bioluminescent systems. https://pubmed.ncbi.nlm.nih.gov/30850867/
- **[APHIS-GE-ORGANISM-REG-2025]** USDA APHIS biotechnology regulation orientation. https://www.aphis.usda.gov/am-i-regulated
- **[APHIS-BIOCONTROL-PERMIT]** USDA APHIS biological-control organism permit page. https://www.aphis.usda.gov/organism-soil-imports/biological-control-organism-permits
- **[APHIS-BIOCONTROL-PROGRAM]** USDA APHIS biological-control program page. https://www.aphis.usda.gov/plant-pests-diseases/biocontrol
- **[IPIFF-PAP-2030]** IPIFF 2023 market factsheet for insect processed animal protein capacity. https://ipiff.org/wp-content/uploads/2023/11/ipiff_market_factsheet_2023-1-1.pdf
- **[USDA-HONEY-2025]** USDA NASS Honey report released 2025. https://www.nass.usda.gov/Publications/Todays_Reports/reports/hony0325.pdf
- **[USDA-HONEY-BEE-COLONIES-2025]** USDA NASS Honey Bee Colonies report released 2025. https://www.nass.usda.gov/Publications/Todays_Reports/reports/hcny0825.pdf
- **[FDA-MEDICAL-MAGGOTS-2004]** FDA 510(k) entry for Medical Maggots. https://www.fda.gov/vaccines-blood-biologics/substantially-equivalent-510k-device-information/bk251209-medical-maggots
- **[CLINICALTRIALS-MAGGOT-NCT01211236]** ClinicalTrials.gov NCT01211236 maggot-therapy trial record. https://clinicaltrials.gov/study/NCT01211236
- **[INSECT-AMP-REVIEW-2021]** PubMed-indexed review of insect antimicrobial peptides and proteins. https://pubmed.ncbi.nlm.nih.gov/34543628/
- **[WHO-AMR-FACTSHEET-2024]** WHO antimicrobial resistance fact sheet. https://www.who.int/news-room/fact-sheets/detail/antimicrobial-resistance
- **[WHO-GVCR-2030]** WHO Global Vector Control Response 2017-2030. https://www.who.int/publications/b/33362
- **[WHO-MALARIA-INSECTICIDE-RESISTANCE-2026]** WHO Global Malaria Programme insecticide-resistance guidance. https://www.who.int/teams/global-malaria-programme/prevention/vector-control/insecticide-resistance
- **[LANCET-COUNTDOWN-DENGUE-2024]** The 2024 Lancet Countdown report on health and climate change, including dengue climatic suitability indicators. https://www.thelancet.com/journals/lancet/article/PIIS0140-6736(24)01822-1/fulltext
- **[WHO-WOLBACHIA-GDG-2026]** WHO update on assessment of Wolbachia population replacement for Aedes-borne diseases. https://www.who.int/news/item/11-06-2026-who-update-on-the-assessment-of-wolbachia-population-replacement-for-the-control-of-aedes-borne-diseases
- **[WHO-GMM-FRAMEWORK-2021]** WHO guidance framework for testing genetically modified mosquitoes. https://www.who.int/publications/i/item/9789240025233
- **[GENE-DRIVE-POLICY-2023]** Peer-reviewed review of regulatory and policy considerations for gene drive-modified mosquitoes. https://pmc.ncbi.nlm.nih.gov/articles/PMC10102045/
- **[CDC-WOLBACHIA-2024]** CDC mosquitoes with Wolbachia guidance. https://www.cdc.gov/mosquitoes/mosquito-control/mosquitoes-with-wolbachia.html
- **[USDA-SCREWWORM-SIT-2026]** USDA APHIS New World Screwworm response and SIT infrastructure page. https://www.aphis.usda.gov/animals/animal-health/livestock-and-poultry-disease/stop-screwworm
- **[WHO-VECTOR-BORNE-2024]** WHO vector-borne diseases fact sheet. https://www.who.int/news-room/fact-sheets/detail/vector-borne-diseases
- **[EPA-BIOPESTICIDES-2026]** EPA biopesticides registration page. https://www.epa.gov/pesticides/biopesticides
- **[EPA-POLLINATOR-BMP-2026]** EPA tools and strategies for pollinator protection. https://www.epa.gov/pollinator-protection/tools-and-strategies-pollinator-protection
- **[FDA-ANIMAL-FOOD-INGREDIENTS-2026]** FDA animal-food-ingredients page. https://www.fda.gov/animal-veterinary/animal-foods-feeds/animal-food-ingredients
- **[FDA-HUMAN-FOOD-INGREDIENT-GRAS-2026]** FDA page on determining the regulatory status of a human-food ingredient, including food-additive and GRAS pathways under the FD&C Act. https://www.fda.gov/food/food-ingredients-packaging/determining-regulatory-status-food-ingredient
- **[USDA-HONEY-2026]** USDA NASS Honey report released 2026. https://www.nass.usda.gov/Publications/Todays_Reports/reports/hony0326.pdf
- **[APHIS-LIVE-INSECTS-2025]** USDA APHIS insects and mites permit page. https://www.aphis.usda.gov/organism-soil-imports/insects-mites
- **[CORDIS-CHITINBIOPLASTIC-2023]** European Commission CORDIS ChitinBioPlastic project factsheet. https://cordis.europa.eu/project/id/101108572
- **[EDIBLE-INSECT-ACCEPTANCE-2023]** Foods systematic review on edible-insect acceptance and commercialization. https://www.mdpi.com/2304-8158/12/4/886
- **[WESTERN-INSECT-ACCEPTANCE-2022]** Systematic review of insect-based food acceptance in Western societies. https://pmc.ncbi.nlm.nih.gov/articles/PMC8901202/
- **[NORTH-AMERICA-EDIBLE-INSECT-REGULATION-2023]** Peer-reviewed review of edible-insect sector status and regulatory frameworks in Canada and the United States. https://pmc.ncbi.nlm.nih.gov/articles/PMC10425141/
- **[NATURE-NOVEL-FOOD-TIMELINES-2025]** Peer-reviewed analysis of EU novel-food authorisation timelines, 2018-2024. https://www.nature.com/articles/s41538-025-00492-x
- **[BIOCONTROL-PROACTIVE-2024]** BioControl review on proactive biological control. https://link.springer.com/article/10.1007/s10526-023-10206-5
- **[PLOS-HONEY-BEE-LOSS-2026]** PLOS Pathogens study on US commercial honey-bee colony losses. https://journals.plos.org/plospathogens/article?id=10.1371/journal.ppat.1013939
- **[MDPI-BSFLM-SHRIMP-2023]** Fishes paper modeling black soldier fly larvae meal replacement economics in shrimp diets. https://www.mdpi.com/2410-3888/8/12/605
- **[BSF-BIOWASTE-LCA-2023]** Peer-reviewed life-cycle study of black-soldier-fly biowaste bioconversion for dry-larvae production. https://pmc.ncbi.nlm.nih.gov/articles/PMC10477724/
- **[RETHINK-BSFL-COSTS-2024]** Rethink Priorities BSFL cost-competitiveness analysis. https://rethinkpriorities.org/research-area/can-black-soldier-fly-larvae-bsfl-producers-displace-fishmeal/
- **[GMR-INSECT-CHITIN-2024]** GrowthMarketReports insect chitin extract market estimate. https://growthmarketreports.com/report/insect-chitin-extract-market
- **[INSECT-CHITOSAN-APPLICATIONS-2025]** Peer-reviewed review of insect-derived chitosan analysis, properties, and applications. https://pmc.ncbi.nlm.nih.gov/articles/PMC12026771/
- **[ENVIROFLIGHT-BSF-OIL]** EnviroFlight BSF oil product page. https://www.darlingii.com/enviroflight/products
- **[MORDOR-BENEFICIAL-INSECTS-2025]** Mordor Intelligence beneficial insects market scope and segment split. https://www.mordorintelligence.com/industry-reports/global-beneficial-insects-market
- **[FBI-BENEFICIAL-INSECTS-2025]** Fortune Business Insights beneficial insects market estimate. https://www.fortunebusinessinsights.com/beneficial-insects-market-114985
- **[IPPC-IAEA-SIT-BUSINESS]** IPPC-hosted IAEA model business plan for sterile insect production facilities. https://www.ippc.int/en/about/core-activities/capacity-development/guides-and-training-materials/contributed-resource-detail/model-business-plan-sterile-insect-production-facility/
- **[ACAROLOGIA-PREDATORY-MITES-2018]** Review of predatory mites in biological control. https://www1.montpellier.inrae.fr/CBGP/acarologia/article.php?id=4275
- **[INNOVAFEED-DECATUR-2023]** InnovaFeed official Decatur insect innovation center and planned-capacity release. https://innovafeed.com/en/innovafeed-expands-to-u-s-french-agtech-firm-opens-first-insect-innovation-center-in-decatur-illinois/
- **[INNOVAFEED-DECATUR-PAUSE-2025]** PetfoodIndustry report on InnovaFeed's Decatur operations pause. https://www.petfoodindustry.com/insect-based-cat-and-dog-food/news/15754500/innovafeed-suspends-operations-at-decatur-illinois-insect-facility
- **[AGFUNDER-YNSECT-LIQUIDATION-2025]** AgFunder report on Ÿnsect judicial liquidation. https://agfundernews.com/judicial-liquidation-for-ynsect-as-insect-farming-sector-struggles-to-become-competitive
- **[AGFUNDER-PROTIX-2023]** AgFunder interview with Protix founder on insect-ag scale and revenue disclosure. https://agfundernews.com/meet-the-founder-protixs-kees-arts-on-insect-ag-you-cant-come-in-with-a-silicon-valley-playbook-and-outcompete-a-legacy-industry-in-3-years
- **[TYSON-PROTIX-2023]** Tyson Foods official release on Protix investment, US joint venture, and Netherlands capacity. https://www.tysonfoods.com/news/news-releases/2023/10/tyson-foods-announces-partnership-protix-more-sustainable-protein
- **[BUHLER-AGRONUTRIS-RETHEL-2021]** Bühler official release on Agronutris' Rethel black-soldier-fly plant design capacity. https://www.buhlergroup.com/content/buhlergroup/global/en/media/media-releases/buehler_builds_large-scaleinsectplantforagronutrisinfrance.html
- **[MIROVA-AGRONUTRIS-FINANCING-2021]** Mirova/Agronutris financing release on EUR 100M raise, Rethel deployment, and planned site capacity. https://www.mirova.com/sites/default/files/2021-09/agronutris-raises-100-million-euros-to-industrialize-its-insect-based-protein-production.pdf
- **[GLOBALPETS-AGRONUTRIS-RESCUE-2025]** GlobalPETS report on Agronutris rescue investment, Rethel plant preservation, safeguard filing, and holding-company liquidation. https://globalpetindustry.com/news/agronutris-secures-future-with-e10m-investment/
- **[INSECT-FARM-KPI-DATA-GAP-2025]** Peer-reviewed critical review of insect-farming environmental claims, industrial data scarcity, and mortality/contamination/pathogen risks under waste-fed and high-density production. https://pmc.ncbi.nlm.nih.gov/articles/PMC12783455/
- **[FTC-ULTRASONIC-2001]** FTC warning on unsubstantiated ultrasonic pest-control device claims. https://www.ftc.gov/news-events/news/press-releases/2001/05/ftc-warns-manufacturers-retailers-ultrasonic-pest-control-devices
- **[SCI-REP-MICROWAVE-TERMITE-2020]** Scientific Reports paper on microwave termite control and energy-consumption limits. https://www.nature.com/articles/s41598-020-61902-6
- **[APPL-SCI-TERMITE-EM-DETECTION-2023]** Applied Sciences paper on electromagnetic-induction termite detection and monitoring. https://www.mdpi.com/2076-3417/13/21/11956

- **[ANVISA-WOLBACHIA-2026]** Brazil Anvisa five-year exceptional authorization for Oxitec do Brasil (Flyttr) Wolbachia mosquito production/deployment under the National Arbovirus Programme. https://www1.folha.uol.com.br/equilibrioesaude/2026/07/anvisa-autoriza-por-5-anos-producao-de-mosquito-com-wolbachia-da-oxitec.shtml
- **[OXITEC-BRAZIL-2025]** Oxitec Campinas (Brazil) Wolbachia biofactory opening, ~190 M mosquitoes/week capacity. https://agenciabrasil.ebc.com.br/saude/noticia/2025-10/fabrica-de-mosquitos-oferece-tecnologias-para-reducao-da-dengue
- **[FAIRGENE-BSF-2026]** Fairville Farming + NRGene Canada launch FairGene, a dedicated BSF-egg genetics facility in Alberta (MaxBSF platform). https://www.prnewswire.com/news-releases/fairville-and-nrgene-canada-launch-fairgene-bsf-egg-facility-in-alberta-302827668.html
- **[INNOVAFEED-SCALE-2026]** InnovaFeed EUR 51 M round (Jun 2026); Nesle plant realized >15,000 t protein+oil over 3 years, output x10, unit costs /7 (company-sourced; diligence-grade, not a public audit). https://innovafeed.com/en/innovafeed-successfully-scales-up-operations-and-enters-a-new-phase-of-development-backed-by-a-e51-million-funding-round/
- **[YNSECT-LIQUIDATION-FINAL-2025]** Ynsect judicial liquidation finalized Dec 2025; Dole mealworm farm sold Jun 2025; ~EUR {{source_values.ynsect_liquidation_finalized_2025.million_eur_public_financing}} M French public financing lost. https://www.elespanol.com/reportajes/20260301/granja-grande-europa-insectos-comestibles-erige-salamanca-francia-cierra-perder-millones/1003744149375_0.html
- **[PROTIX-ASIA-2026]** Protix shifts focus to SE-Asia joint ventures; Tyson Nebraska plant (Dakota City) indefinitely on hold with air permit withdrawn; Poland shelved. https://agfundernews.com/dutch-insect-ag-firm-protix-shifts-focus-to-asia-we-could-be-cost-competitive-there-from-day-one
- **[ASPIRE-RECEIVERSHIP-2025]** Aspire Food Group receivership (May 2025) and sale of its Ontario cricket farm to Halali Group (Oct 2025). https://agfundernews.com/exclusive-aspire-food-groups-ontario-cricket-farm-sold-to-halali-as-firm-collapses-under-debt
- **[BEEWISE-SERIES-D-2025]** Beewise USD 50 M Series D (Jun 2025), ~USD {{source_values.beewise_series_d_2025.million_usd_total_raised}} M cumulative; {{source_values.beewise_series_d_2025.operating_beehomes:,}} BeeHomes operating. https://www.prnewswire.com/news-releases/beewise-inc-raises-50-million-in-series-d-financing-to-accelerate-innovation-and-expansion-302476268.html
- **[TEBRIO-OFARM-2026]** Tebrio oFarm (Salamanca) phase-1 live at ~20% capacity; 2026 plan ~600 t protein, 250 t fat, 6,000 t frass-fertiliser, 100-200 kg chitosan. https://www.salamancahoy.es/salamanca/ciudad/mayor-granja-gusanos-mundo-funciona-salamanca-factoria-20260512140917-nt.html
- **[NASEKOMO-AI-2026]** Nasekomo AI-automated BSF multiplication center opening (Jul 2026); machine-vision neonate counting, franchisor model. https://www.feedbusinessmea.com/2026/07/13/nasekomo-opens-ai-powered-insect-breeding-hub-to-scale-sustainable-feed-protein-production/
- **[ARUGGA-POLLY-2025]** Arugga Polly+ robotic bumblebee-alternative pollination, 60 commercial robots deployed, +2-5% yield (deployment evidence, not revenue). https://www.arugga.com/news/polly-plus-launched
- **[CHINA-BSF-FEED-2025]** MARA Feed-Materials Catalog includes black soldier fly (9.2.7); CFIAS BSF protein-feed standard T/CFIAS 8016-2026. https://www.moa.gov.cn/govpublic/xmsyj/202508/t20250815_6476493.htm
- **[EU-FRASS-CMC10-2026]** Draft Commission delegated regulation to admit processed insect frass to CMC 10 of Reg (EU) 2019/1009 (consultation Apr-May 2026). https://www.theunionreport.eu/feedback-open-on-draft-to-expand-animal-by-producs-used-in-fertilisers/
- **[FDA-GRAS-RULE-2026]** FDA proposed rule RIN 0910-AJ02 (expected Dec 2026): mandatory premarket GRAS notice; non-notified substances presumed not GRAS. https://www.petfoodindustry.com/nutrition/pet-food-ingredients/news/15830817/fda-gras-rule-timeline-pushed-to-december-2026
- **[BSF-GENETICS-GAIN-2026]** CRISPR/Cas9 giant-knockout in BSF: +13.1% food-waste conversion efficiency (with domestication-bottleneck caveat). https://www.mdpi.com/2075-4450/17/1/70


## Statistical Visualization Scholarship Sources

These sources back `data/visualization_scholarship.yaml` and the visualization
audit helpers. They govern disclosure standards only; they do not change market
values, CAGRs, TRLs, or sector-priority data.

## Simulation and Uncertainty-Propagation Scholarship

These sources govern the finite-draw simulation audit. They support reporting MCSE,
coverage intervals for the simulated mean, and explicit sampling-method disclosure;
they do not upgrade a market estimate to a FACT.

- **[OWEN-QMC-ERROR-2025]** Owen, *Error estimation for quasi-Monte Carlo*.
  https://arxiv.org/abs/2501.00150 — plain-Monte-Carlo error estimates cannot be
  silently transferred to quasi-Monte-Carlo designs.
- **[KAPLAN-RQMC-QUANTILE-2019]** Kaplan, Li, Nakayama & Tuffin, *Randomized
  Quasi-Monte Carlo for Quantile Estimation*. https://web.njit.edu/~marvin/papers/wsc19-rqmc.pdf —
  quantile error estimation for randomized QMC requires independent randomizations
  and is distinct from iid Monte Carlo quantile error.
- **[HE-WANG-QMC-QUANTILES-2017]** He & Wang, *Convergence analysis of quasi-Monte
  Carlo sampling for quantile and expected shortfall*. https://arxiv.org/abs/1706.00540 —
  QMC quantile convergence and randomized-QMC error require a method-specific
  analysis rather than the iid MCSE formula.
- **[YIN-ZHU-CONVEX-BOUNDS-2016]** Yin & Zhu, *Sharp convex bounds on the aggregate
  sums—An alternative proof*. https://arxiv.org/abs/1603.05373 — comonotonicity is
  an upper bound in convex order for sums with fixed marginals; this does not order
  every quantile-width statistic.
- **[BOOTH-MC-ERROR-2012]** Booth & Hobert, *On the Assessment of Monte Carlo Error
  in Simulation-Based Statistical Analyses*. https://pmc.ncbi.nlm.nih.gov/articles/PMC3337209/ —
  Monte Carlo error is tied to hypothetical independent repetitions and a target
  accuracy, not to the truth of the substantive simulation inputs.
- **[ISO-GUM-S1-2008]** ISO/IEC Guide 98-3 Supplement 1: Propagation of distributions using a Monte Carlo method. https://www.iso.org/standard/50462.html
- **[MORRIS-SIMULATION-STUDIES-2019]** Morris et al., *Using simulation studies to evaluate statistical methods*. https://doi.org/10.1002/sim.8086
- **[MCKAY-LATIN-HYPERCUBE-1979]** McKay, Beckman & Conover, *Comparison of Three Methods for Selecting Values of Input Variables in the Analysis of Output from a Computer Code*. https://doi.org/10.1080/00401706.1979.10489755

- **[CLEVELAND-MCGILL-1984]** Graphical Perception: Theory, Experimentation, and Application to the Development of Graphical Methods. https://doi.org/10.1080/01621459.1984.10478080
- **[HEER-BOSTOCK-2010]** Crowdsourcing Graphical Perception: Using Mechanical Turk to Assess Visualization Design. https://idl.cs.washington.edu/files/2010-MTurk-CHI.pdf
- **[WICKHAM-GOG-2010]** A Layered Grammar of Graphics. https://doi.org/10.1198/jcgs.2009.07098
- **[VEGA-LITE-2017]** Vega-Lite: A Grammar of Interactive Graphics. https://vis.csail.mit.edu/pubs/vega-lite/
- **[ASA-PVALUES-2016]** The ASA's Statement on p-Values: Context, Process, and Purpose. https://www.amstat.org/asa/files/pdfs/P-ValueStatement.pdf
- **[HULLMAN-UNCERTAINTY-2019]** Why Authors Don't Visualize Uncertainty. https://doi.org/10.1109/TVCG.2019.2934287
- **[KAY-BUS-UNCERTAINTY-2016]** When(ish) is My Bus? User-centered Visualizations of Uncertainty in Everyday, Mobile Predictive Systems. https://idl.uw.edu/papers/when-ish-is-my-bus
- **[CORRELL-ERROR-BARS-2014]** Error Bars Considered Harmful: Exploring Alternate Encodings for Mean and Error. https://doi.org/10.1109/TVCG.2014.2346298
- **[MUNZNER-NESTED-2009]** A Nested Model for Visualization Design and Validation. https://pubmed.ncbi.nlm.nih.gov/19834155/
- **[ANSCOMBE-GRAPHS-1973]** Graphs in Statistical Analysis. https://doi.org/10.1080/00031305.1973.10478966
- **[GELMAN-UNWIN-2013]** Infovis and Statistical Graphics: Different Goals, Different Looks. https://doi.org/10.1080/10618600.2012.761137
- **[WASSERSTEIN-BEYOND-2019]** Moving to a World Beyond p < 0.05. https://doi.org/10.1080/00031305.2019.1583913
- **[SPIEGELHALTER-FUTURE-2011]** Visualizing Uncertainty About the Future. https://pubmed.ncbi.nlm.nih.gov/21903802/
- **[CRAMERI-COLOUR-2020]** The Misuse of Colour in Science Communication. https://www.nature.com/articles/s41467-020-19160-7
- **[MACKINLAY-APT-1986]** Automating the Design of Graphical Presentations of Relational Information. https://doi.org/10.1145/22949.22950
- **[D3-DATA-DOCUMENTS-2011]** D3: Data-Driven Documents. https://doi.org/10.1109/TVCG.2011.185
- **[WEISSGERBER-BARLINE-2015]** Beyond Bar and Line Graphs: Time for a New Data Presentation Paradigm. https://doi.org/10.1371/journal.pbio.1002128
- **[HO-ESTIMATION-2019]** Moving Beyond P Values: Data Analysis with Estimation Graphics. https://doi.org/10.1038/s41592-019-0470-3
- **[CUMMING-FINCH-2005]** Inference by Eye: Confidence Intervals and How to Read Pictures of Data. https://doi.org/10.1037/0003-066X.60.2.170
- **[FRANCONERI-WORKS-2021]** The Science of Visual Data Communication: What Works. https://doi.org/10.1177/15291006211051956
- **[MCGILL-BOXPLOTS-1978]** Variations of Box Plots. https://doi.org/10.1080/00031305.1978.10479236
- **[SEDLMAIR-DESIGN-STUDY-2012]** Design Study Methodology: Reflections from the Trenches and the Stacks. https://doi.org/10.1109/TVCG.2012.213
- **[LAM-SEVEN-SCENARIOS-2012]** Empirical Studies in Information Visualization: Seven Scenarios. https://pubmed.ncbi.nlm.nih.gov/22144529/
- **[BREHMER-MUNZNER-2013]** A Multi-Level Typology of Abstract Visualization Tasks. https://doi.org/10.1109/TVCG.2013.124
- **[GREENLAND-MISINTERPRETATIONS-2016]** Statistical Tests, P Values, Confidence Intervals, and Power: A Guide to Misinterpretations. https://doi.org/10.1007/s10654-016-0149-3
- **[HULLMAN-HOPS-2015]** Hypothetical Outcome Plots Outperform Error Bars and Violin Plots for Inferences about Reliability of Variable Ordering. https://doi.org/10.1371/journal.pone.0142444
- **[FERNANDES-QUANTILE-DOTPLOTS-2018]** Uncertainty Displays Using Quantile Dotplots or CDFs Improve Transit Decision-Making. https://doi.org/10.1145/3173574.3173718
- **[PADILLA-DECISION-2018]** Decision Making with Visualizations: A Cognitive Framework Across Disciplines. https://doi.org/10.1186/s41235-018-0120-9
- **[BUJA-VISUAL-INFERENCE-2009]** Statistical Inference for Exploratory Data Analysis and Model Diagnostics. https://doi.org/10.1098/rsta.2009.0120
- **[WICKHAM-GRAPHICAL-INFERENCE-2010]** Graphical Inference for Infovis. https://doi.org/10.1109/TVCG.2010.161
- **[HARROWER-COLORBREWER-2003]** ColorBrewer.org: An Online Tool for Selecting Colour Schemes for Maps. https://doi.org/10.1179/000870403235002042
- **[SZAFIR-COLOR-DIFFERENCE-2018]** Modeling Color Difference for Visualization Design. https://doi.org/10.1109/TVCG.2017.2744359
- **[FRIENDLY-CORRGRAMS-2002]** Corrgrams: Exploratory Displays for Correlation Matrices. https://doi.org/10.1198/000313002533
- **[WILKINSON-FRIENDLY-HEATMAP-2009]** The History of the Cluster Heat Map. https://doi.org/10.1198/tas.2009.0033
- **[ALLEN-RAINCLOUD-2019]** Raincloud Plots: A Multi-Platform Tool for Robust Data Visualization. https://doi.org/10.12688/wellcomeopenres.15191.2
- **[TALBOT-BARCHARTS-2014]** Four Experiments on the Perception of Bar Charts. https://doi.org/10.1109/TVCG.2014.2346320
- **[ARMSTRONG-MIX-EFFECTS-2014]** Visualizing Statistical Mix Effects and Simpson's Paradox. https://doi.org/10.1109/TVCG.2014.2346297
- **[CORRELL-REGRESSION-BY-EYE-2017]** Regression by Eye: Estimating Trends in Bivariate Visualizations. https://doi.org/10.1145/3025453.3025922
- **[MAJUMDER-LINEAR-VIS-INFERENCE-2013]** Validation of Visual Statistical Inference, Applied to Linear Models. https://doi.org/10.1080/01621459.2013.808157
- **[AMAR-LOW-LEVEL-TASKS-2005]** Low-Level Components of Analytic Activity in Information Visualization. https://doi.org/10.1109/INFVIS.2005.1532136
- **[MCKENNA-DESIGN-ACTIVITY-2014]** Design Activity Framework for Visualization Design. https://doi.org/10.1109/TVCG.2014.2346331
- **[NEWMAN-WITHIN-BAR-2012]** Bar Graphs Depicting Averages Are Perceptually Misinterpreted: The Within-the-Bar Bias. https://doi.org/10.3758/s13423-012-0247-5
- **[PENTONEY-BERGER-CI-BAR-2016]** Confidence Intervals and the Within-the-Bar Bias. https://doi.org/10.1080/00031305.2016.1141706
- **[HOFMANN-LETTER-VALUE-2017]** Letter-Value Plots: Boxplots for Large Data. https://doi.org/10.1080/10618600.2017.1305277
- **[BORLAND-RAINBOW-2007]** Rainbow Color Map (Still) Considered Harmful. https://doi.org/10.1109/MCG.2007.323435
- **[EISEN-CLUSTER-HEATMAP-1998]** Cluster Analysis and Display of Genome-Wide Expression Patterns. https://doi.org/10.1073/pnas.95.25.14863
- **[PANDEY-DECEPTIVE-VIS-2015]** How Deceptive Are Deceptive Visualizations?: An Empirical Analysis of Common Distortion Techniques. https://doi.org/10.1145/2702123.2702608
- **[MACEACHREN-UNCERTAINTY-2005]** Visualizing Geospatial Information Uncertainty: What We Know and What We Need to Know. https://doi.org/10.1559/1523040054738936
- **[PLAISANT-INFOVIS-EVAL-2004]** The Challenge of Information Visualization Evaluation. https://doi.org/10.1145/989863.989880
- **[SARAIYA-INSIGHT-EVAL-2005]** An Insight-Based Methodology for Evaluating Bioinformatics Visualizations. https://doi.org/10.1109/TVCG.2005.53
- **[KALE-HOPS-TRENDS-2019]** Hypothetical Outcome Plots Help Untrained Observers Judge Trends in Ambiguous Data. https://doi.org/10.1109/TVCG.2018.2864909
- **[KALE-EFFECT-SIZE-DECISIONS-2021]** Visual Reasoning Strategies for Effect Size Judgments and Decisions. https://doi.org/10.1109/TVCG.2020.3030335
- **[KIEVIT-SIMPSON-GUIDE-2013]** Simpson's Paradox in Psychological Science: A Practical Guide. https://doi.org/10.3389/fpsyg.2013.00513
- **[COHEN-EARTH-ROUND-1994]** The Earth Is Round (p < .05). https://doi.org/10.1037/0003-066X.49.12.997
- **[WEISSGERBER-REVEAL-2019]** Reveal, Don't Conceal: Transforming Data Visualization to Improve Transparency. https://doi.org/10.1161/CIRCULATIONAHA.118.037777
- **[MIDWAY-EFFECTIVE-VIS-2020]** Principles of Effective Data Visualization. https://doi.org/10.1016/j.patter.2020.100141
- **[KELLEHER-WAGENER-2011]** Ten Guidelines for Effective Data Visualization in Scientific Publications. https://doi.org/10.1016/j.envsoft.2010.12.006
- **[WASKOM-SEABORN-2021]** seaborn: statistical data visualization. https://doi.org/10.21105/joss.03021
- **[WARE-COLOR-SEQUENCES-1988]** Color Sequences for Univariate Maps: Theory, Experiments and Principles. https://doi.org/10.1109/38.7760
- **[ALIPOURFARD-TREND-2018]** Can You Trust the Trend? Discovering Simpson's Paradoxes in Social Data. https://doi.org/10.1145/3159652.3159684
- **[DIMARA-BIASES-2020]** A Task-Based Taxonomy of Cognitive Biases for Information Visualization. https://doi.org/10.1109/TVCG.2018.2872577
- **[ZACKS-TVERSKY-1999]** Bars and Lines: A Study of Graphic Communication. https://doi.org/10.3758/BF03201236
- **[GARDNER-ALTMAN-CI-1986]** Confidence Intervals Rather Than P Values: Estimation Rather Than Hypothesis Testing. https://doi.org/10.1136/bmj.292.6522.746
- **[HINTZE-VIOLIN-1998]** Violin Plots: A Box Plot-Density Trace Synergism. https://doi.org/10.1080/00031305.1998.10480559
- **[ENGLE-CLUSTER-HEATMAP-2017]** Unboxing Cluster Heatmaps. https://doi.org/10.1186/s12859-016-1442-6
- **[GRAFFELMAN-CORRELATION-2023]** Improved Approximation and Visualization of the Correlation Matrix. https://doi.org/10.1080/00031305.2023.2186952
- **[JAVED-MULTI-TIME-SERIES-2010]** Graphical Perception of Multiple Time Series. https://doi.org/10.1109/TVCG.2010.162
- **[AIGNER-TIME-ORIENTED-2008]** Visual Methods for Analyzing Time-Oriented Data. https://doi.org/10.1109/TVCG.2007.70415
- **[HOFMANN-GRAPHICAL-TESTS-2012]** Graphical Tests for Power Comparison of Competing Designs. https://doi.org/10.1109/TVCG.2012.230
- **[HULLMAN-IMAGINING-REPLICATIONS-2018]** Imagining Replications: Graphical Prediction and Discrete Visualizations Improve Recall and Estimation of Effect Uncertainty. https://doi.org/10.1109/TVCG.2017.2743898
- **[FRANS-MEASUREMENT-ERROR-2023]** Visualizing Uncertainty to Promote Clinicians' Understanding of Measurement Error. https://doi.org/10.1177/10731911221147042
- **[ROBINSON-VIS-EXPERIMENTS-2025]** A Guide to Designing Experiments to Test Statistical Graphics. https://doi.org/10.1002/wics.70032
- **[PEARL-SIMPSON-2014]** Comment: Understanding Simpson's Paradox. https://doi.org/10.1080/00031305.2014.876829
- **[GU-COMPLEXHEATMAP-2016]** Complex Heatmaps Reveal Patterns and Correlations in Multidimensional Genomic Data. https://doi.org/10.1093/bioinformatics/btw313
- **[HEER-HORIZON-2009]** Sizing the Horizon: The Effects of Chart Size and Layering on the Graphical Perception of Time Series Visualizations. https://doi.org/10.1145/1518701.1518897
- **[MURDOCH-CHOW-CORRMATRIX-1996]** A Graphical Display of Large Correlation Matrices. https://doi.org/10.1080/00031305.1996.10474371
- **[SAKET-TASK-EFFECTIVENESS-2019]** Task-Based Effectiveness of Basic Visualizations. https://doi.org/10.1109/TVCG.2018.2829750
- **[TORY-HUMAN-FACTORS-2004]** Human Factors in Visualization Research. https://doi.org/10.1109/TVCG.2004.1260759
- **[SULLIVAN-EFFECT-SIZE-2012]** Using Effect Size-or Why the P Value Is Not Enough. https://doi.org/10.4300/JGME-D-12-00156.1
- **[BELIA-CI-MISUNDERSTANDING-2005]** Researchers Misunderstand Confidence Intervals and Standard Error Bars. https://doi.org/10.1037/1082-989X.10.4.389
- **[MORELAND-DIVERGING-COLOR-2009]** Diverging Color Maps for Scientific Visualization. https://doi.org/10.1007/978-3-642-10520-3_9
- **[HULLMAN-PURSUIT-ERROR-2019]** In Pursuit of Error: A Survey of Uncertainty Visualization Evaluation. https://doi.org/10.1109/TVCG.2018.2864889
- **[HOFMAN-INFERENTIAL-UNCERTAINTY-2020]** How Visualizing Inferential Uncertainty Can Mislead Readers About Treatment Effects in Scientific Results. https://doi.org/10.1145/3313831.3376454
- **[BOSTOCK-PROTOVIS-2009]** Protovis: A Graphical Toolkit for Visualization. https://doi.org/10.1109/TVCG.2009.174
- **[HUBERT-ADJUSTED-BOXPLOT-2008]** An Adjusted Boxplot for Skewed Distributions. https://doi.org/10.1016/j.csda.2007.11.008
- **[BLYTH-SIMPSON-1972]** On Simpson's Paradox and the Sure-Thing Principle. https://doi.org/10.1080/01621459.1972.10482387
- **[OLSON-BREWER-COLORVISION-1997]** An Evaluation of Color Selections to Accommodate Map Users with Color-Vision Impairments. https://doi.org/10.1111/0004-5608.00043
- **[BARJOSEPH-LEAFORDER-2001]** Fast Optimal Leaf Ordering for Hierarchical Clustering. https://doi.org/10.1093/bioinformatics/17.suppl_1.S22
- **[ROBERTSON-TREND-ANIMATION-2008]** Effectiveness of Animation in Trend Visualization. https://doi.org/10.1109/TVCG.2008.125
- **[FRIENDLY-KWAN-EFFECTORDER-2003]** Effect Ordering for Data Displays. https://doi.org/10.1016/S0167-9473(02)00290-6
- **[BRUMAR-DECISION-TYPOLOGY-2025]** A Typology of Decision-Making Tasks for Visualization. https://doi.org/10.1109/TVCG.2025.3572842
- **[PATTERSON-COGNITION-2014]** A Human Cognition Framework for Information Visualization. https://doi.org/10.1016/j.cag.2014.03.002
- **[LI-LINEUP-RESIDUALS-2024]** A Plot Is Worth a Thousand Tests: Assessing Residual Diagnostics with the Lineup Protocol. https://doi.org/10.1080/10618600.2024.2344612
- **[SATYANARAYAN-REACTIVE-VEGA-2016]** Reactive Vega: A Streaming Dataflow Architecture for Declarative Interactive Visualization. https://doi.org/10.1109/TVCG.2015.2467091
- **[BUJACK-COLORMAPS-2018]** The Good, the Bad, and the Ugly: A Theoretical Framework for the Assessment of Continuous Colormaps. https://doi.org/10.1109/TVCG.2017.2743978
- **[HYNDMAN-FAN-QUANTILES-1996]** Hyndman & Fan, *Sample Quantiles in Statistical
  Packages*. https://doi.org/10.1080/00031305.1996.10473566 — quantile bands require
  an explicit computational convention; this project declares NumPy's `linear`
  (Hyndman–Fan type 7) method in `data/methodology.yaml`.
- **[KIRSCHENBAUM-UNCERTAINTY-2014]** Visualizing Uncertainty: The Impact on Performance. https://doi.org/10.1177/0018720813498093

## Framework Provenance

The analysis machinery (sectors, Tech Tree, Fermi, projections, business plans,
portfolio analysis) is implemented in `src/entotech/` and tested in `tests/`.
Methods are standard: CAGR compounding, logistic (Bass-style) adoption,
TAM/SAM/SOM funnels, triangular-Monte-Carlo Fermi estimation with a comonotonic
dependence-stress comparison, and discounted-cash-flow NPV/IRR.
