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

## Statistical visualization scholarship sources

These sources back `data/visualization_scholarship.yaml` and the visualization
audit helpers. They govern disclosure standards only; they do not change market
values, CAGRs, TRLs, or sector-priority data.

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
- **[HYNDMAN-FAN-QUANTILES-1996]** Sample Quantiles in Statistical Packages. https://doi.org/10.1080/00031305.1996.10473566
- **[KIRSCHENBAUM-UNCERTAINTY-2014]** Visualizing Uncertainty: The Impact on Performance. https://doi.org/10.1177/0018720813498093

## Framework provenance

The analysis machinery (sectors, Tech Tree, Fermi, projections, business plans,
portfolio analysis) is implemented in `src/entotech/` and tested in `tests/`.
Methods are standard: CAGR compounding, logistic (Bass-style) adoption,
TAM/SAM/SOM funnels, triangular-Monte-Carlo Fermi estimation with comonotonic
bracketing, and discounted-cash-flow NPV/IRR.
