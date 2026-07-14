# Entomology Technology (EntoTech): A Quantitative Cross-Sector Analysis and Business-Diligence Framework

**Sectors, Tech Tree, Fermi estimation, market projections, and business plans — all configurable, all tested**

**Authors:** Daniel Ari Friedman*

**Affiliations:** Active Inference Institute; FractAI

**ORCID:** Daniel Ari Friedman: [0000-0001-6232-9096](https://orcid.org/0000-0001-6232-9096)

**Corresponding author: Daniel Ari Friedman <[daniel@activeinference.institute](mailto:daniel@activeinference.institute)>**

**DOI:** [forthcoming](https://doi.org/)

![Graphical abstract](figures/00_graphical_abstract.png)

*Cover graphical abstract. Three-panel synthesis of corpus scale, market range, provenance mix, and method coverage.*

\newpage

# Contents

- [Executive Summary — EntoTech Market, Capability, and Diligence Findings](#sec-00)
- [List of Figures](#list-of-figures)
- [1. Introduction — Entomology Technology as a Cross-Sector Platform](#sec-01)
- [2. Methodology — Configurable Data, Tested Engines, and Analytical Invariants](#sec-02)
- [3. Cross-Sector Market Landscape and Evidence Depth](#sec-03)
- [4. Sector Deep Dives Across the Twelve EntoTech Markets](#sec-04)
- [5. EntoTech Capability Tech Tree](#sec-05)
- [6. Fermi Estimates, Monte Carlo Bands, and Price-Parity Assumptions](#sec-06)
- [7. Market Projections, TAM Caps, and Scenario Expected Value](#sec-07)
- [8. Business Plans and Illustrative Unit Economics](#sec-08)
- [9. Risk Register and Due-Diligence Checklist](#sec-09)
- [10. Frontier Technologies and Speculative Insect Applications](#sec-10)
- [11. Portfolio Construction and Capital Allocation](#sec-11)
- [12. Conclusion — What the Framework Changes](#sec-12)
- [13. Glossary of Provenance, Market, Risk, and Biology Terms](#sec-13)
- [References and Source Ledger](#sec-99)

\newpage

# Executive Summary — EntoTech Market, Capability, and Diligence Findings {#sec-00}

> **Provenance note.** Every quantitative figure in this document is generated
> from a configurable YAML corpus (`data/*.yaml`) and carries an explicit tag:
> **FACT** (externally sourced), **ESTIMATE** (domain-knowledge / triangulated
> assumption), or **MODEL** (computed by the framework). After the 2026-05-29
> scholarship-grounding pass, **~3% of sector metrics are now FACT** (up from 0%,
> conservatively scoped to primary/regulatory sources: EU novel-food, USDA, GM/
> Wolbachia deployment records), with **further primary anchors** (Gallai 2009,
> IPBES 2016, USDA almond fees, Alltech feed tonnage, IFFO fishmeal, FAO) grounding
> the **Fermi factors and claim ledger** — listed in [§99 References](#sec-99);
> full triangulation in [`docs/market_research_dossier.md`](../docs/market_research_dossier.md).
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
> (see [§6.4](#sec-06-4), [§9.2](#sec-09-2)).

> **New here?** [§1.4 "How to read this document"](#sec-01) is a
> plain-language orientation: what the FACT/ESTIMATE/MODEL tags mean for you, why the
> *framework* matters more than any single *finding*, and where in the document to
> find the thesis, the numbers, and the caveats. Every specialist term is defined in
> the [Glossary](#sec-13).

**Entomology Technology (EntoTech)** is the cross-sector set of commercial and
scientific capabilities built on or around insects. This framework decomposes the
landscape into **12 sectors** (each with subsectors, players, business models, and
risk profiles — including a **frontier tier** of speculative, low-TRL technologies),
connects them through a **27-node capability Tech Tree**, and projects each sector
to **2035** under bear/base/bull scenarios — entirely from configurable,
test-covered calculations.

## Headline figures (generated; tags FACT / ESTIMATE / MODEL)

| Metric | Value | Tag |
| --- | --- | --- |
| Sectors analyzed | 12 (incl. 2 frontier) | MODEL |
| Aggregate market, 2024 (gross sum) | **$22.4B** | ESTIMATE→MODEL (sum) |
| Aggregate market, 2024 (net of sector overlaps) | **$21.9B** | MODEL (de-double-counted) |
| Aggregate market, 2035 (base, uncapped CAGR — optimistic upper rail) | **$114.1B** | MODEL (CAGR projection) |
| Aggregate market, 2035 (TAM-capped — saturating lens) | **$88.3B** | MODEL (min(CAGR, TAM)) |
| Fastest-growing sector | Insect-Based Animal Feed (28% CAGR) | MODEL |
| Largest sector, 2024 | Sericulture & Silk Biomaterials ($6.0B) | MODEL |
| Tech Tree capabilities / dependencies | 27 / 34 | MODEL |
| Longest capability chain (critical depth) | 6 | MODEL |
| Fermi: addressable insect-feed protein revenue (a *different* quantity — global feed-protein revenue insect meal could displace, **not** the sum of 2024 markets; anchored to Alltech tonnage and BSF price, not back-solved, so its nearness to the aggregate is coincidental scale, not a cross-check — do not add the two) | $22.4B point (P10 $13.9B – P90 $45.2B) | MODEL |
| Frontier example — acoustic/EMF termite abatement (Fermi) | $360M point (P10 $0.3B – P90 $1.9B), speculative | MODEL |

![](figures/01_sector_market_bar.png)

<span id="figure-01"></span>
*Figure 1. Horizontal bars rank the EntoTech sectors by 2024 market size (USD billions). Today's largest sector (sericulture) is not the growth engine: the 2024 ranking inverts by 2035, so size now is a poor guide to where the expansion lands (cf. [Fig 6](#figure-06)).*

## What the Framework Delivers Across Evidence, Models, and Figures

1. **A configurable corpus.** Sectors, subsectors, the Tech Tree, Fermi models,
   projection knobs, and business plans all live in versioned YAML with
   provenance. Edit one CAGR and every downstream number, projection, and figure
   updates consistently.
2. **Tested calculations.** Every calculation — CAGR compounding, logistic
   adoption, TAM/SAM/SOM, Fermi Monte-Carlo, NPV/IRR/payback — is covered by
   no-mocks tests against hand-computed expected values, held above the project's
   **≥90% coverage gate**, with the manuscript's headline tables
   bound to the engine by regression tests so they cannot silently drift.
3. **Formal-diligence structure.** Sector deep-dives, a capability Tech Tree,
   Fermi bottom-up/top-down sizing, scenario projections, illustrative business
   plans, and a risk register.
4. **A portfolio-analysis layer.** Composite risk/return scoring, risk-adjusted
   capital allocation, corpus-level aggregate Monte-Carlo, CAGR-vs-logistic
   bracketing, computed Tech-Tree leverage, and comonotonic dependence-stress
   comparison (the independence caveat turned into a computed scenario pair —
   [§11](#sec-11), [§2.5](#sec-02-5)).
5. **Big, bold, reproducible visuals** — 33 figures generated deterministically
   from the data (all embedded with numbered captions; see the generated
   List of Figures), including a provenance
   dashboard ([Figure 18](#figure-18)) showing the live FACT/ESTIMATE/MODEL mix and per-sector
   confidence.

## The Investment Thesis in One Line

EntoTech is a **circular-bioeconomy platform**: mass-rearing and bioprocessing are
the shared foundation (Tech Tree roots), and the highest-growth value accrues to
**feed, food, and infrastructure** (the picks-and-shovels), while **biocontrol and
pollination** provide the mature, cash-generative base.

\newpage

# List of Figures

| # | Figure description |
| ---: | --- |
| [1](#figure-01) | Horizontal bars rank the EntoTech sectors by 2024 market size (USD billions). Today's largest sector (sericulture) is not the growth engine: the 2024 ranking inverts by 2035, so size now is a poor guide to where the expansion lands (cf. [Fig 6](#figure-06)). |
| [2](#figure-02) | Bubble plot of CAGR (x) versus technology-readiness level (y), bubble area = 2024 market. Insect feed is the rare high-CAGR / high-TRL sweet spot; mature biocontrol and pollination are the low-growth cash base; frontier sectors sit high-growth but low-readiness. |
| [3](#figure-03) | Layered capability dependency diagram (DAG; foundational left → product right), node color = TRL, frontier nodes red-ringed. Every sector traces back through bioprocessing to shared mass-rearing roots: an upstream improvement propagates across the portfolio, and an upstream bottleneck caps multiple sectors at once. |
| [4](#figure-04) | Tornado chart ranking each Fermi factor by the output swing it produces for the insect-feed revenue estimate. Substitution share dominates: the binding uncertainty is regulatory/behavioral adoption, not price — that is where the diligence budget should go. |
| [5](#figure-05) | Seeded Monte-Carlo histogram of addressable insect-feed protein revenue (USD billions) with P10/P50/P90 markers. The multiplicative Fermi structure produces a long upper tail (mean above median), so a single-point estimate understates the upside. |
| [6](#figure-06) | Bear/base/bull projection fan for Insect-Based Animal Feed from 2024 to 2035 (market size on y, year on x), the shaded band spanning the scenario range. The spread is scenario-driven — bull and bear scale the base CAGR up and down — so the band width is a growth-rate assumption, not measured uncertainty. |
| [7](#figure-07) | Concentric funnel of TAM, SAM, and SOM for Insect-Based Animal Feed, each tier's width proportional to its dollar size and labeled with its share of the TAM. A small SOM against a large SAM marks a market early on its penetration curve — most of the addressable opportunity is still uncaptured, and the CAGR-projected 2035 market overshoots the TAM ceiling the funnel bounds against. Read the funnel as the obtainable slice, not the optimistic trajectory. |
| [8](#figure-08) | Horizontal bars of 2024 market size, each annotated with its TRL and colored by maturity class (blue = established, red = frontier / flagged or TRL ≤ 4). The view separates the mature cash base from the speculative frontier so size and readiness read together rather than market size alone. |
| [9](#figure-09) | Histogram of tech-tree capability counts by TRL, with the frontier band (TRL ≤ 3) shaded. The foundational layer is mature (TRL 7–9) while pharma and gene-edit nodes cluster low: the near-term ceiling is set by these low-TRL upstream capabilities. |
| [10](#figure-10) | Pareto bars rank sector share of the 2024 market, with a cumulative-share line and frontier sectors colored red. The portfolio is concentrated, not even: a few mature sectors dominate the footprint while the speculative frontier remains outside today's dominant revenue base. |
| [11](#figure-11) | Seeded Monte-Carlo histogram of a speculative acoustic/EMF termite-abatement market (USD billions) with P10/P50/P90 markers. The width is the message: an estimate dominated by an unvalidated adoption assumption is a hypothesis, not a forecast. |
| [12](#figure-12) | Horizontal bars rank tech-tree capabilities by leverage — sectors unlocked (transitive reach) with betweenness centrality annotated. Mass-rearing tops betweenness centrality and ties feedstock_substrate on reach (both unlock all 12 sectors): the computed restatement of the platform thesis. Leverage measures reach across the portfolio, not defensibility. |
| [13](#figure-13) | Scatter of composite risk (x) versus return CAGR (y), bubble area = 2024 market, frontier sectors red. Insect feed offers the best return-per-risk among the large markets; mature sectors cluster low-risk/moderate-return; frontier sectors sit at maximal risk. |
| [14](#figure-14) | Corpus-level Monte-Carlo histogram of the 2035 aggregate market (USD billions) with P10/P50/P90 markers and the deterministic base point overlaid. The base point sits inside a wide band; because sectors are sampled independently this is a diversified scenario, not a universal lower bound on every spread statistic (cf. Figs [17](#figure-17), [23](#figure-23)). |
| [15](#figure-15) | Two projection curves for Insect-Based Animal Feed — unbounded CAGR compounding versus a saturating logistic S-curve — with the divergence between them shaded. They split sharply by 2035: the gap is model-choice risk hidden inside any single projection. |
| [16](#figure-16) | Twin heatmaps with sectors as rows (sorted by composite risk): a left return column and a right block of maturity-, confidence-, and composite-risk columns. The return column uses its own high-is-good scale while the risk block uses low-is-good scale, so green = better in BOTH panels — high return and low risk both read green — letting the safest, highest-return sectors be spotted at a glance. |
| [17](#figure-17) | Two horizontal P10–P90 bands for the same Fermi estimate, computed under independent versus perfectly-correlated (comonotonic) factors, with the P50 marked. Independence and positive dependence give contrasting scenarios; the comonotonic case is a convex-order stress case, not a universal P10–P90 bound — reporting both is the honest alternative to inventing one dependence width. |
| [18](#figure-18) | Provenance dashboard: a left panel of the corpus FACT/ESTIMATE/MODEL share and a right panel of each sector's metric-confidence mix (high → speculative). The honesty watermark — a small FACT share, the rest ESTIMATE — shows where the sourced anchors actually exist. |
| [19](#figure-19) | Three aligned panels compare the archetypal ventures on NPV, IRR spread against a 10% cost-of-capital hurdle, and payback period. The mature biocontrol insectary leads on IRR and payback despite modest growth; capital-heavy plans can return below cost of capital — high gross margin does not rescue a slow, heavy ramp. |
| [20](#figure-20) | Cumulative cash-flow trajectories per venture (USD millions on y, years from launch on x), with each plan's payback crossing of the zero line marked. The curves show how long each venture stays underwater and how steeply it recovers — the capital-light insectary crosses first, the heavy CPG and robotic-hive plans last. |
| [21](#figure-21) | Horizontal bars rank sectors by a tunable composite attractiveness score (balanced return versus risk, 0–1), frontier sectors colored red and each bar annotated with its CAGR and risk. The frontier sector ranks below the high-CAGR leaders because risk, not growth, dominates the weighting; the lowest scorers are low-TRL/low-confidence established sectors — this is a triage ordering, not a verdict on truth. |
| [22](#figure-22) | Waterfall stepping from the 2024 aggregate market up through each sector's 2024→2035 growth contribution to the 2035 total (USD billions). A few sectors supply over half of the expansion — the 'twelve sectors' framing overstates how diversified the growth actually is. |
| [23](#figure-23) | Corpus-level bear/base/bull scenario fan for the aggregate market to 2035, summing the per-sector bands with no diversification credit. This honest wide bracket is wider than the diversified Monte-Carlo ([Fig 14](#figure-14)) precisely because it treats the scenarios as correlated across sectors. |
| [24](#figure-24) | NPV-vs-discount-rate curves for the venture archetypes, one line each, with the NPV=0 hurdle line and each plan's own discount rate marked. The rate where a curve crosses zero is its IRR: the steep, late-crossing ventures (robotic hive, edible CPG) are the most discount-rate-sensitive and break even only below their own cost of capital, while the insectary clears the hurdle with the most room to spare. |
| [25](#figure-25) | Horizontal bars span each venture's NPV from the truncated floor to the Gordon-perpetuity ceiling, against an NPV=0 line. The truth lies between truncation and perpetuity, not at either extreme: any venture that straddles the cost-of-capital line is bracket-dependent rather than cleanly accepted or rejected by the truncated headline alone. |
| [26](#figure-26) | Waterfall stepping from the gross 2024 market headline down through each pairwise sector-overlap deduction to the de-double-counted net market (USD billions). Removing the bee-economy, vector-control, and infrastructure-vs-feed overlaps trims the headline only slightly, but reporting gross and net together makes the no-double-count assumption auditable rather than silent. |
| [27](#figure-27) | Grouped horizontal bars contrast each venture's headline IRR with its MIRR (interim cash reinvested at the cost of capital, not at the IRR). IRR's reinvest-at-IRR assumption overstates return for the strong performers — the insectary's IRR exceeds its MIRR — so MIRR is the honest companion; for weak performers near the hurdle the order flips and MIRR can exceed IRR, since reinvesting at the cost of capital beats their own low IRR. |
| [28](#figure-28) | Wright's-law cost-down curve for insect-meal production: unit cost ($/tonne) falls with cumulative output until it undercuts the fishmeal benchmark, with the parity year marked. This models the thesis's binding price-parity question mechanistically — the takeaway is WHEN parity arrives under the stated learning rate, not an assumed substitution share; tune the learning rate or volume trajectory and the crossing moves. |
| [29](#figure-29) | Bear/base/bull 2035 aggregates with their subjective probability weights, against the probability-weighted expected value. The base case is the MODAL path; the EV is the MEAN — and for this right-skewed scenario set the EV sits slightly above the modal base, because the large bull magnitude outweighs the heavier bear probability. Makes explicit that the headline base case is not the distribution's expected value. |
| [30](#figure-30) | Horizontal bars show the year each sector's saturating logistic projection first reaches 90% of its own TAM ceiling, sorted soonest left. Sectors reaching saturation within the projection decade face near-term market-ceiling risk — their realistic upside is bounded regardless of CAGR assumptions — while late-saturating sectors retain runway beyond 2035. |
| [31](#figure-31) | Horizontal bars rank the top 15 tech-tree capability nodes by downstream reach (transitive descendant count), with value labels. High-reach nodes are foundational bottlenecks: a delay in feedstock supply or mass rearing propagates across essentially every sector in the portfolio, while leaf-level capabilities affect only their immediate downstream node. |
| [32](#figure-32) | Horizontal tornado bars rank sectors by how much a one-percentage-point CAGR surprise moves the total 2035 corpus market, all else held constant. The chart separates growth share from sensitivity: the largest existing markets and the fastest growers are not always the same assumptions the aggregate forecast rides on most. |
| [33](#figure-33) | Two-panel Monte Carlo precision audit: cumulative P10/P50/P90 paths on the left and split-batch means with a finite-draw error interval on the right. The display separates numerical simulation error from model uncertainty and makes the configured draw count and stability gate inspectable. |


\newpage

# 1. Introduction — Entomology Technology as a Cross-Sector Platform {#sec-01}

**Bottom line:** EntoTech is one analyzable category, not twelve unrelated
verticals — because a single industrial capability, mass-rearing insects, sits
upstream of nearly every product in it.

**Entomology Technology (EntoTech)** denotes the full set of technologies whose
value derives from insects: rearing them, engineering them, harvesting their
products, deploying them as living tools, or building the equipment and software
that does any of the above. It is inherently **cross-sector** — the same
mass-rearing capability that feeds an aquaculture-feed plant also produces the
sterile males of a vector-control program and the beneficial wasps of a biocontrol
insectary.

## 1.1 Premodern Insect Technologies Before the Market Category {#sec-01-1}

Modern EntoTech is new as an investment label, but not as a technical pattern. A
pre-1900 reading shows eight durable lines of practice. First, insects had
already become objects of repeatable observation: Aristotle separates insects,
bees, ants, wasps, morphology, dwellings, diet, and social behavior into a
comparative zoological frame, while early-modern authors such as Aldrovandi,
Hooke, Redi, Malpighi, Merian, and Swammerdam turn insects into printed,
microscopic, experimental, anatomical, and life-cycle objects. Linnaeus then adds
an information-infrastructure layer: standardized names make insect knowledge
portable enough for pest reports, vector studies, biological-control transfers,
and cross-regional comparison; Kirby and Spence add the public disciplinary frame
that makes insects legitimate objects of useful and noxious economic reasoning.
Second, apiculture was already treated as managed productive livestock: Virgil,
Varro, Columella, Pliny, Palladius, Ibn al-Awwam, Huber, Dzierzon, and Langstroth
turn bees into questions of siting, forage, hive architecture, movable combs,
breeding, swarming, inspection, harvest, colony condition, and farm management
rather than mere curiosity. Third, insect-derived materials were technical inputs
before they were modern bioactives: Dioscorides treats cantharides, beeswax, and
propolis as medicinal substances with selection and preparation constraints.
Fourth, sericulture and agronomic compilation were forms of process control: Jia
Sixie's *Qimin Yaoshu* connects mulberry culture with silkworm rearing, Song
Yingxing places sericulture inside a technology encyclopedia, and Pasteur's
silkworm-disease work makes insect production a biosecurity and diagnostics
problem. Fifth, structural pest control had a domestic lane as well as an
agricultural lane: Southall's bedbug treatise makes inspection, infestation
avoidance, treatment, and extermination a household service problem before modern
IoT traps or chemical/device markets. Sixth, nineteenth-century economic
entomology turns pest and beneficial-insect knowledge into operator-facing
infrastructure through Kollar, Harris, Curtis, Ormerod, Taschenberg, Smith, and
the United States Entomological Commission; Taschenberg is especially useful
because it names the harm-benefit axis that still structures biocontrol,
pollination, pest control, and insect-product markets. Seventh, edible insects
also have a pre-1900 Western consumer-framing problem: Holt's 1885 argument for
eating insects shows that disgust, menu design, class framing, and nutritional
substitution predate today's sustainability and novel-food language. Eighth,
Manson, Finlay, Riley/Koebele, and Ross push the category toward living-agent
deployment and vector-control mechanism: insects become something to identify,
rear, release, suppress, monitor, and regulate.

That history does **not** make the market estimates more certain. None of the
pre-1900 citations below changes a TAM, CAGR, TRL, or NPV. Their role is
analytical: they keep the manuscript from implying that insect industrialization
begins with venture-scale farming, and they sharpen the claim boundary. EntoTech
is a modern category for an old technical pattern: observing insect life cycles,
managing them under operational constraints, and converting biological
regularities into useful production systems. The date map and chronology are
generated from `data/evidence_register.yaml`, sorted by source date, and make
all 37 pre-1900 historical citations visible from
c. 350 BCE through 1897.

**Pre-1900 source date map.**

| Date band | Era | Sources | Citation-date reading |
| ---: | --- | --- | --- |
| c. 350 BCE-c. 400 | Classical and late antique | [ARISTOTLE-HISTORIA-ANIMALIUM](https://topostext.org/work/101), [VARRO-DE-RUSTICA](https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Varro/de_Re_Rustica/3%2A.html), [VIRGIL-GEORGICS-IV](https://www.perseus.tufts.edu/hopper/text?doc=Verg.+G.+4), [COLUMELLA-DE-RE-RUSTICA-IX](https://archive.org/details/L407ColumellaOnAgricultureII59), [DIOSCORIDES-DE-MATERIA-MEDICA](https://archive.org/details/dioscorides-de-materia-medica-2000-english), [PLINY-NATURAL-HISTORY-XI](http://attalus.org/pliny/hn11a.html), [PALLADIUS-OPUS-AGRICULTURAE](https://archive.org/details/opusagriculturae00pall) | Observation, apiculture, insect products, and farm-handbook practice. |
| c. 544-c. 1180 | Medieval agronomy | [JIA-QIMIN-YAOSHU-544](https://ctext.org/wiki.pl?if=en&res=537732), [GEOPONICA-AGRICULTURAL-PURSUITS](https://www.mori.bz.it/gastronomia/Geoponica.pdf), [IBN-AL-AWWAM-KITAB-AL-FILAHA](https://www.filaha.org/author_ibn_al_awwam.html) | Sericulture, apiculture, and pest practice transmitted through agronomic compilations. |
| 1602-1685 | Early modern observability | [ALDROVANDI-DE-INSECTIS-1602](https://archive.org/details/bp_2892433), [SONG-TIANGONG-KAIWU-1637](https://ctext.org/tiangong-kaiwu), [HOOKE-MICROGRAPHIA-1665](https://www.gutenberg.org/ebooks/15491), [REDI-GENERATION-INSECTS-1668](https://archive.org/details/esperienzeintorn00redi), [MALPIGHI-BOMBYCE-1669](https://archive.org/details/dissertatioepist00malp), [MERIAN-RAUPEN-1679](https://archive.org/details/raupenwunderbar00meri), [SWAMMERDAM-HISTORIA-INSECTORUM-1685](https://archive.org/details/CUbiodiversity1125373) | Printed insect natural history, microscopy, experiment, anatomy, and metamorphosis. |
| 1730-1792 | Eighteenth-century observation, taxonomy, and pest practice | [SOUTHALL-TREATISE-BUGGS-1730](https://www.gutenberg.org/ebooks/49564), [REAUMUR-MEMOIRES-INSECTES-1734](https://www.biodiversitylibrary.org/bibliography/34174), [LINNAEUS-SYSTEMA-NATURAE-1758](https://www.biodiversitylibrary.org/bibliography/542), [HUBER-NOUVELLES-OBSERVATIONS-ABEILLES-1792](https://www.biodiversitylibrary.org/bibliography/16104) | Domestic pest practice, life-cycle observation, taxonomy, and apiculture become practical infrastructure. |
| 1816-1897 | Nineteenth-century applied entomology | [KIRBY-SPENCE-INTRO-ENTOMOLOGY-1816](https://www.biodiversitylibrary.org/bibliography/105744), [KOLLAR-INSECTS-INJURIOUS-1840](https://catalog.hathitrust.org/Record/006910594), [HARRIS-MASSACHUSETTS-INSECTS-1841](https://www.biodiversitylibrary.org/bibliography/6091), [LANGSTROTH-HIVE-HONEY-BEE-1853](https://archive.org/details/langstrothonhiv00lang), [CURTIS-FARM-INSECTS-1860](https://www.biodiversitylibrary.org/bibliography/34896), [PASTEUR-VERS-A-SOIE-1870](https://archive.org/details/b28124583_0001), [MANSON-FILARIA-MOSQUITO-1878](https://www.biodiversitylibrary.org/part/376953), [US-ENTOMOLOGICAL-COMMISSION-LOCUST-1878](https://catalog.hathitrust.org/Record/002003377), [ORMEROD-MANUAL-INJURIOUS-INSECTS-1881](https://www.biodiversitylibrary.org/bibliography/106966), [FINLAY-MOSQUITO-YELLOW-FEVER-1881](https://archive.org/details/b33448541/page/590/mode/1up), [DZIERZON-RATIONAL-BEEKEEPING-1882](https://books.google.com/books?id=l6NbAAAAMAAJ), [TASCHENBERG-SCHADEN-NUTZEN-1882](https://www.biodiversitylibrary.org/bibliography/1317), [HOLT-WHY-NOT-EAT-INSECTS-1885](https://books.google.com/books/about/Why_Not_Eat_Insects.html?id=awNbAAAAQAAJ), [RILEY-KOEBELE-VEDALIA-1888](https://www.nal.usda.gov/collections/special-collections/charles-valentine-riley-collection), [SMITH-ECONOMIC-ENTOMOLOGY-1896](https://www.biodiversitylibrary.org/bibliography/51208), [ROSS-MALARIAL-MOSQUITOES-BMJ-1897](https://www.bmj.com/content/2/1929/1786) | Disciplinary synthesis, economic entomology, edible insects, apiculture, biocontrol, sericulture pathology, and vector theory. |

**Pre-1900 source chronology.**

| Date | Citation | Historical function | EntoTech reading |
| ---: | --- | --- | --- |
| c. 350 BCE | [ARISTOTLE-HISTORIA-ANIMALIUM](https://topostext.org/work/101) | Aristotle's History of Animals treats insects as a distinct animal group and discusses bees, wasps, ants, wings, feet, dwellings, diet, and social or foraging behavior in comparative zoology. | Establish the pre-market knowledge layer: insects were systematized as observable life-cycle and social animals before they were industrial inputs. |
| c. 37 BCE | [VARRO-DE-RUSTICA](https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Varro/de_Re_Rustica/3%2A.html) | Varro's De re rustica Book III treats bees as managed agricultural animals: hive siting, forage, swarming, harvest, and colony condition are discussed as estate-management decisions rather than as curiosities. | Establish that EntoTech's platform logic has an ancient apiculture antecedent: insects were already being managed as productive livestock with site, forage, and operational controls. |
| c. 29 BCE | [VIRGIL-GEORGICS-IV](https://www.perseus.tufts.edu/hopper/text?doc=Verg.+G.+4) | Virgil's Georgics Book IV devotes a sustained didactic section to bees, hive siting, honey, wax, colony loss, and the care of bee communities. | Show that apiculture entered technical-didactic literature as managed production, not just symbolic natural history. |
| c. 50 | [COLUMELLA-DE-RE-RUSTICA-IX](https://archive.org/details/L407ColumellaOnAgricultureII59) | Columella's De Re Rustica includes Book IX on beekeeping in a systematic farm-management treatise; the digitized Loeb volume covers Books 5-9. | Reinforce the farm-operations lineage for hive construction, siting, swarming, and honey management. |
| c. 70 | [DIOSCORIDES-DE-MATERIA-MEDICA](https://archive.org/details/dioscorides-de-materia-medica-2000-english) | Dioscorides' De materia medica includes Book 2 entries for cantharides (Spanish-fly beetles), beeswax, and propolis as medicinal substances, with selection, storage, and preparation guidance. | Add an insect-pharma and materials lane to the pre-1500 chronology: useful insect products were pharmacological inputs before they were modern bioactive or biomaterial markets. |
| c. 77 | [PLINY-NATURAL-HISTORY-XI](http://attalus.org/pliny/hn11a.html) | Pliny's Natural History Book XI opens with insects, praises bees as useful to humans, describes honey, wax, comb materials and propolis, and transmits Roman knowledge and misunderstandings about silk. | Put useful insect products and silk knowledge inside an encyclopedic Roman knowledge system while preserving the boundary between observation and rumor. |
| c. 400 | [PALLADIUS-OPUS-AGRICULTURAE](https://archive.org/details/opusagriculturae00pall) | Palladius' Opus agriculturae is a late antique agricultural handbook whose Latin text includes practical apiary chapters on forming bee vessels and buying bees, alongside pest-control recipes involving cantharides. | Mark the continuity between Roman agronomic beekeeping and later medieval compilation: insect management persisted as farm operations knowledge, not only natural-history description. |
| c. 544 | [JIA-QIMIN-YAOSHU-544](https://ctext.org/wiki.pl?if=en&res=537732) | Jia Sixie's Qimin Yaoshu is a Northern/Eastern Wei agricultural text; CText identifies its author and includes a chapter on planting mulberry with silkworm rearing attached. | Anchor sericulture as process control before 1500: mulberry cultivation, silkworm husbandry, and farm technique are integrated. |
| c. 950 | [GEOPONICA-AGRICULTURAL-PURSUITS](https://www.mori.bz.it/gastronomia/Geoponica.pdf) | The Byzantine Geoponica compiles agricultural material on bees, honey, locusts, and pest-control recipes, preserving earlier agronomic practice in a tenth-century handbook. | Treat medieval compilation as transmission evidence: operational insect knowledge is preserved, mixed, and reused across centuries. |
| c. 1180 | [IBN-AL-AWWAM-KITAB-AL-FILAHA](https://www.filaha.org/author_ibn_al_awwam.html) | The Filaha Texts Project describes Ibn al-Awwam's Kitab al-Filaha as a late-twelfth-century comprehensive Arabic agricultural treatise whose chapter list includes bee-keeping and broader plant disease and farm-management material. | Add the Arabic agronomic transmission line: premodern EntoTech knowledge was Mediterranean and Islamic as well as Greek, Roman, and Chinese. |
| 1602 | [ALDROVANDI-DE-INSECTIS-1602](https://archive.org/details/bp_2892433) | Aldrovandi's De animalibus insectis libri septem is a 1602 printed work devoted to insects and other small animals, with descriptions and images that consolidate pre-Linnaean insect natural history. | Mark the transition from scattered agronomic insect practice to a printed insect knowledge corpus that could support later classification, identification, and applied control. |
| 1637 | [SONG-TIANGONG-KAIWU-1637](https://ctext.org/tiangong-kaiwu) | Song Yingxing's Tiangong Kaiwu documents sericulture inside a broader technology encyclopedia, placing silkworm rearing, cocoon handling, silk reeling, and textile production in an applied process sequence. | Use as the premodern process-engineering counterexample to any claim that insect industrialization begins with modern venture-scale farming. |
| 1665 | [HOOKE-MICROGRAPHIA-1665](https://www.gutenberg.org/ebooks/15491) | Hooke's Micrographia, published in 1665, made microscopic insect structures visible in a public scientific work and included magnified insects such as fleas and flies. | Connect modern computer-vision and sensor-heavy insect infrastructure to an older instrumentation lineage: EntoTech advances when insects become more observable. |
| 1668 | [REDI-GENERATION-INSECTS-1668](https://archive.org/details/esperienzeintorn00redi) | Redi's Esperienze intorno alla generazione degli insetti used controlled exposure and exclusion experiments to argue that maggots arise from fly eggs rather than spontaneous generation. | Add an experimental-method anchor: the manuscript's diligence posture is not only market triangulation, but a demand for controlled tests before mechanism or efficacy claims are priced. |
| 1669 | [MALPIGHI-BOMBYCE-1669](https://archive.org/details/dissertatioepist00malp) | Malpighi's 1669 Dissertatio epistolica de bombyce studies the silkworm as an anatomical and developmental object, linking an industrial insect to early microscopy and dissection. | Show that sericulture is both industrial practice and biological inquiry: optimizing silk requires anatomical and developmental knowledge, not only market demand. |
| 1679 | [MERIAN-RAUPEN-1679](https://archive.org/details/raupenwunderbar00meri) | Merian's 1679 Der Raupen wunderbare Verwandelung documents caterpillar transformations with host plants, making insect development legible together with the plant context in which it occurs. | Strengthen the ecological claim boundary: useful insect technology depends on life stage and host-plant context, not just species labels or market category names. |
| 1685 | [SWAMMERDAM-HISTORIA-INSECTORUM-1685](https://archive.org/details/CUbiodiversity1125373) | Swammerdam's Historia insectorum generalis, represented here by the 1685 illustrated edition, treats insect anatomy and metamorphosis as structured life-cycle evidence rather than as simple curiosity. | Ground the modern life-cycle and rearing emphasis in a premodern anatomy and metamorphosis tradition, while keeping later institutional economic entomology separate. |
| 1730 | [SOUTHALL-TREATISE-BUGGS-1730](https://www.gutenberg.org/ebooks/49564) | Southall's 1730 Treatise of Buggs describes bedbug arrival, detection, reproduction, household infestation, and extermination directions in a dedicated domestic pest-control manual. | Add the structural-pest lane before modern devices: EntoTech includes inspection, household infestation management, and treatment practice, not only crop pests or laboratory insects. |
| 1734 | [REAUMUR-MEMOIRES-INSECTES-1734](https://www.biodiversitylibrary.org/bibliography/34174) | Reaumur's Memoires pour servir a l'histoire des insectes began in 1734 and organized caterpillars, butterflies, aphids, galls, flies, bees, enemies of insects, and life histories into a multi-volume experimental natural-history program. | Add the eighteenth-century instrumentation bridge: EntoTech depends on repeatable life-cycle observation before it becomes a market or a factory. |
| 1758 | [LINNAEUS-SYSTEMA-NATURAE-1758](https://www.biodiversitylibrary.org/bibliography/542) | Linnaeus' 1758-1759 tenth edition of Systema naturae organized animals by classes, orders, genera, and species and includes the animal kingdom volume that made insect names part of a standardized taxonomic infrastructure. | Add the naming-infrastructure layer: cross-sector EntoTech comparisons, pest reports, vector studies, and biological-control transfers require insects to be identified in a portable species system before they can be managed as shared technical objects. |
| 1792 | [HUBER-NOUVELLES-OBSERVATIONS-ABEILLES-1792](https://www.biodiversitylibrary.org/bibliography/16104) | Huber's 1792 Nouvelles observations sur les abeilles is a dedicated bee observation work tied to controlled hive observation and experimental apiculture. | Bridge ancient beekeeping and precision apiculture: managed-pollinator technology improves when the hive becomes an inspectable experimental system. |
| 1816 | [KIRBY-SPENCE-INTRO-ENTOMOLOGY-1816](https://www.biodiversitylibrary.org/bibliography/105744) | Kirby and Spence's 1816-1826 Introduction to Entomology synthesized useful and noxious insects, metamorphosis, food, habitations, societies, and behavior into a widely read English-language disciplinary frame. | Add disciplinary and political-economy context: insects become legitimate objects of public science, practical classification, and economic reasoning before specialized economic-entomology manuals dominate the timeline. |
| 1840 | [KOLLAR-INSECTS-INJURIOUS-1840](https://catalog.hathitrust.org/Record/006910594) | Kollar's 1840 Treatise on insects injurious to gardeners, foresters, and farmers explicitly targets harmful and beneficial insects for practical plant-protection users. | Mark the shift from general natural history into field-facing pest and beneficial-insect manuals, without treating the source as a modern market estimate. |
| 1841 | [HARRIS-MASSACHUSETTS-INSECTS-1841](https://www.biodiversitylibrary.org/bibliography/6091) | Harris' 1841 Report on the insects of Massachusetts, injurious to vegetation, issued through the Massachusetts Zoological and Botanical Survey, treats beneficial insects, insect pests, and regional crop damage as state-level agricultural knowledge. | Sharpen the economic-entomology transition: before the federal locust commission, US state surveys were already turning insect identification and crop injury into extension-style operating knowledge. |
| 1853 | [LANGSTROTH-HIVE-HONEY-BEE-1853](https://archive.org/details/langstrothonhiv00lang) | Langstroth's 1853 Hive and the Honey-Bee manual codified a movable-frame beekeeping system and helped turn colony inspection into repeatable apicultural infrastructure. | Connect premodern beekeeping to modern apiculture technology through inspectability, modular equipment, and operational control. |
| 1860 | [CURTIS-FARM-INSECTS-1860](https://www.biodiversitylibrary.org/bibliography/34896) | Curtis' 1860 Farm insects frames the natural history and economy of insects injurious to field crops in Great Britain and Ireland as agricultural operating knowledge. | Add a field-crop economic-entomology bridge: insect knowledge becomes a crop-risk and farm-management discipline before twentieth-century agritech. |
| 1870 | [PASTEUR-VERS-A-SOIE-1870](https://archive.org/details/b28124583_0001) | Pasteur's 1870 Etudes sur la maladie des vers a soie presents a practical means to combat silkworm disease and prevent its return, linking sericulture to diagnostics and biosecurity. | Tighten the sericulture analysis: industrial insects fail without health diagnostics, disease exclusion, and flock-level quality control. |
| 1878 | [MANSON-FILARIA-MOSQUITO-1878](https://www.biodiversitylibrary.org/part/376953) | Manson's 1878 paper on Filaria sanguinis hominis and the mosquito as a nurse made insect-mediated disease transmission a testable biological mechanism. | Anchor vector-control technology in mechanism-first evidence: suppressing insects as disease infrastructure requires proof of transmission, not just nuisance abatement. |
| 1878 | [US-ENTOMOLOGICAL-COMMISSION-LOCUST-1878](https://catalog.hathitrust.org/Record/002003377) | The United States Entomological Commission's first annual report for 1877, published in 1878, turned Rocky Mountain locust damage into a federal investigation with maps, life-history evidence, and control-oriented reporting. | Add the institutional layer: applied entomology becomes public infrastructure for crop-loss prevention, not only individual naturalists' observations. |
| 1881 | [ORMEROD-MANUAL-INJURIOUS-INSECTS-1881](https://www.biodiversitylibrary.org/bibliography/106966) | Ormerod's 1881 Manual of injurious insects gives prevention and remedy methods for attacks on food crops, forest trees, and fruit, with beneficial and injurious insects treated as practical categories. | Strengthen the operator-facing pest-control lineage: the analysis should read pest and beneficial-insect knowledge as applied practice, not only taxonomy. |
| 1881 | [FINLAY-MOSQUITO-YELLOW-FEVER-1881](https://archive.org/details/b33448541/page/590/mode/1up) | Finlay's 1881 paper, The mosquito hypothetically considered as an agent in the transmission of yellow fever poison, proposed the mosquito as a disease transmission agent before later experimental confirmation. | Broaden vector-control history beyond malaria: mosquito management begins as a hypothesis-and-infrastructure problem before mechanism is universally accepted or operationalized. |
| 1882 | [DZIERZON-RATIONAL-BEEKEEPING-1882](https://books.google.com/books?id=l6NbAAAAMAAJ) | Dzierzon's Rational Bee-Keeping presents hive architecture, colony management, breeding, and bee biology as a rational apicultural system tied to movable-comb practice and controlled observation. | Deepen the apiculture-technology lane: hive design, reproduction theory, and colony inspection are infrastructure for treating bees as managed biological production systems. |
| 1882 | [TASCHENBERG-SCHADEN-NUTZEN-1882](https://www.biodiversitylibrary.org/bibliography/1317) | Taschenberg's 1882 Die Insekten nach ihrem Schaden und Nutzen organizes insects by their damage and benefit, making harmful and useful insects part of one applied economic-entomology frame. | Correct Anglophone bias and make the harm-benefit axis explicit: modern EntoTech values insects as both risks to suppress and services or products to cultivate. |
| 1885 | [HOLT-WHY-NOT-EAT-INSECTS-1885](https://books.google.com/books/about/Why_Not_Eat_Insects.html?id=awNbAAAAQAAJ) | Holt's 1885 Why Not Eat Insects? argues directly for human insect consumption in Victorian Britain, including menu-style proposals and a critique of selective disgust toward terrestrial insects. | Add the edible-insect lane: Western consumer resistance and food-framing problems are historically visible before modern sustainability narratives or novel-food regulation. |
| 1888 | [RILEY-KOEBELE-VEDALIA-1888](https://www.nal.usda.gov/collections/special-collections/charles-valentine-riley-collection) | USDA's National Agricultural Library records Riley's 1888 decision to send Albert Koebele to Australia for natural enemies of cottony cushion scale and the introduction of Vedalia/Rodolia into California. | Put classical biological control into the pre-1900 timeline and separate living-agent deployment evidence from chemical or device-based pest control. |
| 1896 | [SMITH-ECONOMIC-ENTOMOLOGY-1896](https://www.biodiversitylibrary.org/bibliography/51208) | Smith's 1896 Economic entomology for the farmer and fruit-grower codified injurious-insect identification and response as a textbook for farms, orchards, and agricultural schools. | Close the nineteenth-century pest-management lane with a named economic entomology text: applied insect knowledge had become training infrastructure before modern venture markets. |
| 1897 | [ROSS-MALARIAL-MOSQUITOES-BMJ-1897](https://www.bmj.com/content/2/1929/1786) | Ross' 1897 British Medical Journal paper reported pigmented cells in mosquitos fed on malarial blood, a key experimental publication in the mosquito-malaria transmission line. | Add the vector-control endpoint before 1900: public-health EntoTech rests on experimentally connecting insect bodies, pathogens, and disease risk. |

## 1.2 Why Insects Form One Industrial Platform, Not Twelve Niches {#sec-01-2}

The reason these markets belong in one analysis is biological, and it runs in three
steps. **First, the biology converges on one input.** Whether the end product is
protein meal, a pollination service, a sterile-male release, or a chitosan
biopolymer, the upstream requirement is the same: grow a large, healthy, uniform
population of insects on cheap substrate, reliably and at scale. That is a single
hard problem — feedstock, climate control, disease management, genetics — and
solving it is what unlocks everything downstream. **Second, the same population
splits into many products.** A black soldier fly larva is simultaneously a protein
source (feed), a lipid source (lauric acid for biomaterials), and a chitin source
(chitosan), with its excrement (frass) sold as fertilizer. One rearing line, several
revenue streams — the economics of an oil refinery, not a single-product factory.
**Third, the enabling tools transfer.** Automation, computer-vision monitoring, and
breeding genetics developed for a feed plant work, with little change, for an
insectary or a vector-control facility. A capability gain in one sector is an
input cost reduction in the others.

This is why a vertical-by-vertical reading misleads. It treats as twelve independent
bets what is structurally one platform bet with twelve product surfaces — and it
misses that the highest-leverage investment may be in the shared root (rearing,
bioprocessing) rather than in any single product market.

## 1.3 Why a Unified Analytical Framework Is Needed {#sec-01-3}

Insect-derived markets are usually analyzed one vertical at a time. That hides the
structure that matters most to an operator or investor:

- **Shared capabilities.** Mass-rearing, bioprocessing, and automation are common
  inputs across most sectors. A breakthrough in one propagates — the framework makes
  this concrete with a computed capability map ([§5](#sec-05)).
- **Divergent maturity.** Biocontrol and pollination are decades-mature (TRL 9);
  insect pharma and recombinant silk are early (TRL 4–5). Risk and time-to-revenue
  differ by an order of magnitude, so the same dollar buys very different things in
  different sectors.
- **Incommensurable numbers.** Published market figures use incompatible scopes — one
  firm's "silk market" includes surgical sutures, another's does not. A framework that
  pins units (USD millions, base year 2024) and tags provenance makes them comparable
  for the first time.

## 1.4 The Twelve EntoTech Sectors {#sec-01-4}

| # | Sector | Essence |
| --- | --- | --- |
| 1 | Insect-Based Animal Feed | BSF/mealworm protein meal & oils for aquafeed, poultry, pet |
| 2 | Edible Insects (Human Food) | Cricket flour, protein isolates, snacks |
| 3 | Biological Control & Beneficial Insects | Predators, parasitoids, sterile-insect technique |
| 4 | Managed Pollination Services | Honeybee contracts, greenhouse bumblebees |
| 5 | Sericulture & Silk Biomaterials | Textile silk + biomedical/recombinant fibroin |
| 6 | Insect-Derived Biomaterials & Chemicals | Chitin/chitosan, insect lipids, frass |
| 7 | Insect-Derived Pharmaceuticals & Bioactives | AMPs, venom, maggot debridement therapy |
| 8 | Vector Control Technology | GM mosquitoes, Wolbachia, gene drive |
| 9 | Apiculture Technology | Precision-beekeeping sensors, robotic hives |
| 10 | Insect-Farming Infrastructure | Rearing automation, CV monitoring, genetics |
| 11 | Structural & Urban Pest Control (non-ag) | Acoustic/EMF abatement, IoT smart traps, stored-product protection |
| 12 | Bioluminescent & Novelty Insect Products | Living-light "bulbs-as-pets", educational kits |

Sectors 11–12 are largely **frontier**: they include speculative, low-TRL
technologies (acoustic/EMF pest abatement, EMF tree pollination, phototactic
moth-guidance, engineered bioluminescence) carried at `confidence: speculative`.
They are mapped in detail in [§10 Frontier Technologies](#sec-10).

Each sector is decomposed into subsectors with their own market size and growth
rate in [§3](#sec-03) and [§4](#sec-04).

## 1.5 How to Read the Provenance, Models, and Outputs {#sec-01-5}

This is a diligence document, but it is also meant to be readable by a smart
non-specialist. Three things will keep you oriented.

**Read the provenance tags as confidence labels.** Every number carries one of three
tags, and they mean exactly what they say:

- **FACT** — pinned to a primary source (a peer-reviewed paper, a government dataset,
  a trade-association figure, a company filing). You can trust the number to the
  extent you trust the citation.
- **ESTIMATE** — a triangulated assumption from domain knowledge. Vendor
  market-research figures live here *even when cited*, because the firms disagree by
  5–15× and you cannot audit their methods. Treat an ESTIMATE as an informed prior,
  not a measurement.
- **MODEL** — computed by the framework from FACT and ESTIMATE inputs (a projection,
  a Fermi band, an NPV). A MODEL number is only as good as the inputs it was built
  from; it inherits their uncertainty.

**Separate the framework from the findings.** This document delivers a *tested
machine* for turning assumptions into consistent projections, sizings, and
figures — and a *first illustrative run* of that machine on triangulated seed
inputs. The machinery is the durable contribution; the specific NPV, TAM, and CAGR
numbers are an example of what it produces, not a recommendation to act on. When you
see a precise-looking figure, ask which tag it carries and which assumption it rides
on before you weight it.

**Know where to look for each thing.** The investment thesis is stated in one line in
the [Executive Summary](#sec-00) and developed in the
[Conclusion](#sec-12). The landscape on commensurable axes is
[§3](#sec-03); the sector-by-sector detail is
[§4](#sec-04). Where the numbers *come from* — the modeling
philosophy, the testing, the uncertainty handling — is [§2](#sec-02), with
the Fermi sizings in [§6](#sec-06) and the projections in
[§7](#sec-07). The honest caveats are concentrated in
[§9](#sec-09). Every term a non-specialist might trip on is defined
in the [Glossary](#sec-13).

The manuscript is **modular**: each section stands alone and pulls its numbers from
the generated variables file (`manuscript/_generated/variables.md`), which is itself
derived from the YAML corpus. The honest posture on data quality — what is sourced
vs. modeled — is stated up front and enforced by a **claim ledger**
(`data/claim_ledger.yaml`).

\newpage

# 2. Methodology — Configurable Data, Tested Engines, and Analytical Invariants {#sec-02}

**Bottom line:** the numbers in this document are outputs of a tested machine, not
hand-typed assertions — every assumption is a labeled, editable input, and "the tests
pass" proves the math is correct, not that the assumptions are true.

The framework follows one rule: **data and assumptions are configuration, never
code.** Every quantitative input lives in `data/*.yaml`; the Python modules in
`src/entotech/` contain only calculations. This makes the whole analysis a tunable
spreadsheet-as-code.

This spine preserves the stable methodology entry point for cross-links and the native builder. Detailed methodology now lives in two adjacent modules: modeling/provenance/data files and engines/testing/analytics/invariants.

Modular methodology files:

- `02_methodology_01_modeling_provenance_and_data_files.md`
- `02_methodology_02_engines_testing_analytics_and_invariants.md`

\newpage

## Modeling Philosophy, Provenance, and Data Files {#sec-02-methodology-modeling-provenance-data}

### 2.0 Modeling Philosophy in Plain Terms {#sec-02-0}

Four ideas govern everything below, and they are worth stating before the mechanics.

**Configuration, not code.** A reader should never have to trust that a number was
typed correctly into a paragraph. Every assumption — a market size, a growth rate, a
Fermi factor — lives in a data file with a label, separate from the calculations that
consume it. Change one CAGR and every projection, figure, and table that depends on
it updates together, consistently. Nothing is hard-coded into prose; the prose
*reports* what the engine computed.

**Provenance over polish.** It is more useful to know that a number is a guess than
to have a confident-sounding wrong number. So every input wears its confidence on its
sleeve (FACT / ESTIMATE / MODEL), and the loader *refuses to run* if any number is
missing its provenance. A messy-but-honest map of what we know beats a clean map that
hides its own uncertainty.

**Contrasts, not false precision.** Where the honest answer is a range, the framework
reports a range — and where two modeling choices give different answers (compounding
vs. saturation, independent vs. correlated factors), it computes *both* and labels the
scenarios. A single invented number with three decimal places would be more precise
than the underlying knowledge justifies. The comonotonic case is a positive-dependence
stress scenario and a convex-order upper bound for sums with fixed marginals; that does
not make it a universal upper bound for every displayed quantile width.

**"Tested" is not "true."** This is the most important caveat in the document. The
test suite proves the engine *computes what it was told to compute* — that the IRR
math is right, that a Tech-Tree cycle is rejected, that a TAM below its SAM raises an
error. It says nothing about whether the seed assumptions reflect reality. A green
test suite and a sourced citation are different guarantees: the first means the
arithmetic is sound, the second means a reference supports an input. Neither means the
forecast will come true. Read the framework as correct *machinery* fed
still-improving *inputs*.

### 2.1 Provenance as the Honesty Spine {#sec-02-1}

Every numeric input is a **Metric**: a `value` plus mandatory provenance
(`source`, `confidence`, `tag`). The loader (`provenance.parse_metric`) is
**fail-closed** — a number missing any provenance field raises. Tags:

- **FACT** — externally sourced figure (peer-reviewed, government, trade, or filing).
- **ESTIMATE** — domain-knowledge / triangulated assumption.
- **MODEL** — computed by the framework from FACT/ESTIMATE inputs.

The corpus reports its provenance breakdown. After the 2026-05-29 scholarship-
grounding pass, **~3% of sector metrics are FACT** (up from 0%) — deliberately
scoped to *primary/regulatory* sources only (EU novel-food approvals → `insect_food`
TRL; USDA → `managed_pollination` TRL; GM/Wolbachia deployment record →
`vector_control` TRL). **Further primary anchors live outside the sector metrics**:
the Fermi pollination factors are FACT-bound to IPBES 2016, and the claim ledger
carries FACT anchors for Gallai 2009, IPBES, USDA almond fees, Alltech feed tonnage,
and FAO consumer counts. **Vendor market-research figures stay ESTIMATE on purpose**
— even when sourced — because the firms disagree 5–15× and their methodologies are
unauditable; a sourced *range* is honest, a sourced *fact* would not be. (Two seed
values that were materially wrong were corrected this pass: biomedical fibroin
$1.8B→$0.3B; maggot therapy $0.25B→$0.015B.) The document states this openly rather
than dressing triangulated numbers as facts; the provenance figure below renders
the live mix.

![](figures/18_provenance.png)

<span id="figure-18"></span>
*Figure 18. Provenance dashboard: a left panel of the corpus FACT/ESTIMATE/MODEL share and a right panel of each sector's metric-confidence mix (high → speculative). The honesty watermark — a small FACT share, the rest ESTIMATE — shows where the sourced anchors actually exist.*

### 2.2 Data Files as the Source of Truth {#sec-02-2}

| File | Holds |
| --- | --- |
| `sectors.yaml` | 12 sectors × subsectors: market, CAGR, TRL, players, business models, drivers, risks |
| `tech_tree.yaml` | 27 capability nodes + dependency edges (a DAG) |
| `fermi_models.yaml` | Factor-decomposed Fermi estimates with low/mid/high bands |
| `projections.yaml` | Per-sector TAM/SAM/SOM, logistic-adoption knobs, scenario multipliers |
| `business_plans.yaml` | Archetypal unit-economics + cash-flow series |
| `claim_ledger.yaml` | Every headline number bound to a source + tag |

A single validated loader (`config.load_yaml`) rejects unknown top-level keys
**loudly** — a typo'd key never silently drops an assumption.

\newpage

## Calculation Engines, Testing, Analytics, and Invariants {#sec-02-methodology-engines-testing-analytics}

### 2.3 Calculation Engines {#sec-02-3}

- **Sectors** (`sectors.py`) — typed `Sector`/`Subsector` objects; aggregate market.
- **Tech Tree** (`tech_tree.py`) — builds a `networkx` DiGraph, validates it is a
  DAG, computes node depth, transitive prerequisites, roots/leaves, and a
  **readiness frontier** (capabilities whose prerequisites all clear a TRL bar).
- **Fermi** (`fermi.py`) — a `FermiModel` combines factors by product or sum;
  `estimate()` gives a deterministic point, `monte_carlo(seed)` a **reproducible**
  distribution (seeded triangular sampling), `sensitivity()` a tornado ranking.
  The default draw count is configured in `data/methodology.yaml`; Latin-hypercube
  sampling is available as an explicit variance-reduction alternative.
- **Projections** (`projections.py`) — `cagr_project` (exact compounding),
  `logistic_adoption` (numerically stable S-curve), `tam_sam_som` (enforces
  TAM ≥ SAM ≥ SOM), `scenario_band` (ordered bear/base/bull).
- **Business plans** (`business_plan.py`) — gross margin, contribution,
  break-even units, NPV, IRR (bisection), **payback period** (undiscounted, with
  within-period interpolation), **discounted payback**, **profitability index**
  (`1 + NPV / absolute initial outlay`), and cumulative cash flow.
- **Corpus** (`corpus.py`) — integrates all of the above and validates
  cross-references (every Tech-Tree sector, projection sector, and plan sector
  exists in `sectors.yaml`).

### 2.4 Testing Posture {#sec-02-4}

- **No mocks.** Every test uses real numerical examples and real temp files.
- **Hand-computed expectations.** Calculation tests assert against values worked
  out by hand (e.g. a product Fermi point equals the product of its mids; an IRR of
  `[-100, 110]` equals exactly 10%).
- **Method traceability.** The release audit binds
  33 tested method lanes across
  33 body figures, with
  2 regression-test modules and a generated
  figure manifest as the artifact-level check.
- **Invariants are tested as failures too** — a Tech-Tree cycle raises, a
  `TAM < SAM` raises, a metric missing provenance raises.
- **Reproducibility.** Monte-Carlo runs are seeded; the same seed yields identical
  percentiles. The default iid run uses `100000` draws,
  split into `4` batches for a finite-draw
  audit; P10/P50/P90 use the declared `linear` quantile
  convention.
  precision audit. The aggregate mean's relative MCSE is
  `0.04%`, its `95%`
  MC-error interval is `$112.99B`–
  `$113.16B`, and the maximum split-batch
  quantile spread is `0.21%`.
  These are numerical error diagnostics, not narrower claims about the market priors.

Coverage is held above the project's enforced **≥90% gate** for `src/entotech/`.
Beyond the calculation tests, regression tests **bind the
manuscript's headline tables to the engine** — the §3.1 sector table, the §8.1
business-plan table, the exec-summary/conclusion headline prose, and the generated
variables are all asserted against live
corpus output, so a number in the prose cannot silently drift from the code.

### 2.5 Cross-Cutting Analytical Methods (`analysis.py` + extensions) {#sec-02-5}

Beyond the per-object engines, the framework adds portfolio-level methods that
combine sectors and quantify uncertainty:

| Decision question | Method | What to read |
| --- | --- | --- |
| Are the inputs sourced, estimated, or modeled? | `provenance_breakdown()` + fail-closed `Metric` parsing | §2.1, [Fig 18](#figure-18) |
| Which capabilities are bottlenecks? | Tech-tree leverage + capability reach | §5, Figs [12](#figure-12) and [31](#figure-31) |
| Which assumptions drive hard-to-source figures? | Fermi tornado + independent/comonotonic bands | §6, Figs [4](#figure-04), [5](#figure-05), [17](#figure-17) |
| Where does the market hit finite ceilings? | CAGR-vs-logistic, aggregate-vs-TAM, time-to-saturation | §7, Figs [15](#figure-15), [23](#figure-23), [30](#figure-30) |
| Which sectors are attractive under explicit weights? | Risk/return, attractiveness, allocation policies | §11, Figs [13](#figure-13), [16](#figure-16), [21](#figure-21) |
| Which growth assumptions move the whole corpus? | Growth contribution + aggregate CAGR sensitivity | §11.4, Figs [22](#figure-22) and [32](#figure-32) |
| Are the displayed Monte Carlo summaries numerically stable? | MCSE + split-batch quantile stability | [Fig 33](#figure-33) |

- **Tech-Tree leverage** (`tech_tree.leverage_scores`) — ranks every capability by
  *sectors unlocked* (transitive reach via `sectors_unlocked`), *downstream
  dependents*, and *betweenness centrality*. This replaces the hand-wave "mass
  rearing is high-leverage" with a computed ranking (see [§5](#sec-05)).
- **Composite risk scoring** (`analysis.sector_risk_return`) — risk ∈ [0,1] =
  `maturity_weight`·maturity-risk + (1−w)·confidence-risk, where maturity-risk =
  (9−TRL)/8 and confidence-risk maps the metric's provenance confidence
  (high→0, medium→0.33, low→0.66, speculative→1.0). Return = CAGR.
- **Capital allocation** (`analysis.portfolio_allocation`) — `risk_adjusted`
  (weight ∝ return/risk, Sharpe-like), `equal`, or `market_cap` weighting; weights
  sum to 1. Plus `corpus_risk_return_frontier` for the portfolio-level expected
  return and risk.
- **Aggregate Monte-Carlo** (`analysis.aggregate_projection_mc`) — samples every
  sector's CAGR from its scenario band each draw and sums the 2035 projection,
  surfacing corpus-level uncertainty the single-point roll-up hides. Reproducible.
- **Projection-model comparison** (`analysis.cagr_vs_logistic`) — brackets each
  sector between unbounded CAGR compounding and a saturating logistic S-curve.
- **Sector attractiveness** (`analysis.sector_attractiveness`) — a single tunable
  composite score ∈ [0,1], `w·normalized_return + (1−w)·(1−risk)`, ranking sectors
  by balanced growth-vs-safety (see [§11.3](#sec-11-3)).
- **Growth decomposition** (`analysis.growth_contribution`) — each sector's dollar
  growth 2024→horizon and its *share* of total corpus growth; the input to the
  growth waterfall, answering "where does the expansion come from?"
- **Aggregate sensitivity** (`analysis.aggregate_cagr_sensitivity`) — a corpus-level
  tornado: how much a +1-pt CAGR shock in each sector moves the 2035 aggregate,
  exposing which single assumptions the whole-portfolio result rides on.
- **Aggregate scenario band** (`analysis.aggregate_scenario_band`) — the
  deterministic sum of every sector's bear/base/bull band; the honest *wide*
  companion to the diversification-narrowed Monte-Carlo aggregate.
- **Dependence stress scenarios** (`fermi.monte_carlo_comonotonic`) — contrast (does not
  resolve) the independence caveat: a perfectly-correlated (comonotonic) draw, where
  one shared quantile drives every factor, provides a positive-dependence stress case.
  Comonotonicity is a convex-order upper bound for sums with fixed marginals, but that
  ordering does not imply that every P10–P90 width is bounded by it. Asserting a single
  dependence width would be false precision.

### 2.6 Pinned Units and Invariants {#sec-02-6}

- Market size in **USD millions**; base year **2024**; horizon **2035**
  (11 years), all configured in `data/methodology.yaml`.
- TAM ≥ SAM ≥ SOM, always (enforced at load).
- The Tech Tree is acyclic, and every capability resolves to a real sector.

\newpage

# 3. Cross-Sector Market Landscape and Evidence Depth {#sec-03}

**Bottom line:** a ~$22.4B market in 2024 where the biggest sector (silk) is not the
fastest grower (feed) — so today's size and tomorrow's winners are different lists.

This section presents the whole EntoTech landscape on commensurable axes. All
figures are generated from `sectors.yaml`; see
[`_generated/variables.md`](_generated/variables.md) for the authoritative table.

## 3.1 Market Size and Growth by Sector (2024, ESTIMATE) {#sec-03-1}

| Sector | 2024 ($B) | CAGR (%) | TRL | 2035 base ($B) |
| --- | ---: | ---: | ---: | ---: |
| Sericulture & Silk Biomaterials | 6.0 | 8 | 7 | 13.99 |
| Biological Control & Beneficial Insects | 3.0 | 13 | 9 | 11.51 |
| Managed Pollination Services | 2.5 | 9 | 9 | 6.45 |
| Structural & Urban Pest Control Technology (non-agricultural) | 2.5 | 17 | 5 | 14.06 |
| Insect-Derived Biomaterials & Chemicals | 2.0 | 15 | 6 | 9.3 |
| Insect-Based Animal Feed | 1.5 | 28 | 8 | 22.67 |
| Edible Insects (Human Food) | 1.2 | 26 | 7 | 15.25 |
| Vector Control Technology | 1.2 | 14 | 7 | 5.07 |
| Insect-Farming Infrastructure (Picks & Shovels) | 0.9 | 22 | 6 | 8.02 |
| Insect-Derived Pharmaceuticals & Bioactives | 0.8 | 12 | 5 | 2.78 |
| Apiculture Technology | 0.7 | 16 | 6 | 3.58 |
| Bioluminescent & Novelty Insect Products | 0.12 | 25 | 3 | 1.4 |
| **Total** | **22.4** | — | — | **114.1** |

> **Gross vs. net.** The $22.4B total is a **gross sum** of per-sector figures. Some
> sectors monetize the same underlying activity — managed pollination and apiculture
> tech both sell into the bee economy; farming infrastructure sells *into* feed
> plants; biocontrol and vector control share Sterile Insect Technique programs — so
> a naive sum double-counts. Applying explicit pairwise overlap fractions
> (`sector_overlap.yaml`, de-duplication ESTIMATEs) gives a **net 2024 market of
> ~$21.9B** (`net_total_market_2024()`). The haircut is modest (~2.5%), but reporting
> gross *and* net makes the no-double-count assumption auditable rather than silent.

![](figures/26_tam_overlap_waterfall.png)

<span id="figure-26"></span>
*Figure 26. Waterfall stepping from the gross 2024 market headline down through each pairwise sector-overlap deduction to the de-double-counted net market (USD billions). Removing the bee-economy, vector-control, and infrastructure-vs-feed overlaps trims the headline only slightly, but reporting gross and net together makes the no-double-count assumption auditable rather than silent.*

![](figures/01_sector_market_bar.png)

*Figure 1. Horizontal bars rank the EntoTech sectors by 2024 market size (USD billions). Today's largest sector (sericulture) is not the growth engine: the 2024 ranking inverts by 2035, so size now is a poor guide to where the expansion lands (cf. [Fig 6](#figure-06)).*

Sectors are split into **established** (TRL ≥ 5, proven markets) and **frontier**
(flagged or TRL ≤ 4) — see the figure below.

![](figures/08_frontier_landscape.png)

<span id="figure-08"></span>
*Figure 8. Horizontal bars of 2024 market size, each annotated with its TRL and colored by maturity class (blue = established, red = frontier / flagged or TRL ≤ 4). The view separates the mature cash base from the speculative frontier so size and readiness read together rather than market size alone.*

![](figures/10_market_composition.png)

<span id="figure-10"></span>
*Figure 10. Pareto bars rank sector share of the 2024 market, with a cumulative-share line and frontier sectors colored red. The portfolio is concentrated, not even: a few mature sectors dominate the footprint while the speculative frontier remains outside today's dominant revenue base.*

## 3.2 Sector Evidence-Depth Audit {#sec-03-2}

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
**Apiculture Technology** at **100%**
of the local depth lanes. Across the corpus,
**12 of 12 sectors** clear
the current local depth lanes; **0** sectors remain
incomplete under the generated audit. No sector currently has a missing local depth lane; `monitor` is the generated status, not a remediation claim.

| Sector | Depth score | Lanes | Evidence records | Topics | Source types | Fermi models | Business plans | Next lane |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Apiculture Technology | 100% | 9/9 | 23 | 8 | 3 | 1 | 1 | monitor |
| Biological Control & Beneficial Insects | 100% | 9/9 | 26 | 8 | 4 | 1 | 1 | monitor |
| Bioluminescent & Novelty Insect Products | 100% | 9/9 | 7 | 5 | 2 | 1 | 1 | monitor |
| Edible Insects (Human Food) | 100% | 9/9 | 14 | 12 | 3 | 1 | 1 | monitor |
| Insect-Based Animal Feed | 100% | 9/9 | 33 | 21 | 3 | 2 | 1 | monitor |
| Insect-Derived Biomaterials & Chemicals | 100% | 9/9 | 14 | 12 | 4 | 1 | 1 | monitor |
| Insect-Derived Pharmaceuticals & Bioactives | 100% | 9/9 | 9 | 8 | 3 | 1 | 1 | monitor |
| Insect-Farming Infrastructure (Picks & Shovels) | 100% | 9/9 | 50 | 19 | 4 | 1 | 1 | monitor |
| Managed Pollination Services | 100% | 9/9 | 23 | 8 | 3 | 1 | 1 | monitor |
| Sericulture & Silk Biomaterials | 100% | 9/9 | 12 | 4 | 3 | 1 | 1 | monitor |
| Structural & Urban Pest Control Technology (non-agricultural) | 100% | 9/9 | 31 | 10 | 4 | 1 | 1 | monitor |
| Vector Control Technology | 100% | 9/9 | 20 | 13 | 4 | 1 | 1 | monitor |

## 3.3 Growth vs. Maturity (CAGR vs TRL) {#sec-03-3}

The bubble chart maps each sector by **CAGR (x)**, **TRL (y)**, and **2024 market
(bubble area)**. With high CAGR to the right and high TRL at the top, four quadrants
emerge:

- **High-growth, high-maturity (top-right) — the sweet spot:** Insect-Based Animal
  Feed (28% CAGR, TRL 8) and Farming Infrastructure sit here — fast growth on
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

![](figures/02_landscape_bubble.png)

<span id="figure-02"></span>
*Figure 2. Bubble plot of CAGR (x) versus technology-readiness level (y), bubble area = 2024 market. Insect feed is the rare high-CAGR / high-TRL sweet spot; mature biocontrol and pollination are the low-growth cash base; frontier sectors sit high-growth but low-readiness.*

## 3.4 How to Read the Landscape {#sec-03-4}

The largest 2024 market (Sericulture & Silk Biomaterials, $6.0B) is **not** the
fastest grower; the fastest grower (Insect-Based Animal Feed, 28%) is mid-sized
today but the **largest projected 2035 market** ($22.7B base) — a classic
crossover, where a smaller market growing fast overtakes a larger one growing slowly.
This single fact is why a snapshot of today's sizes is a poor guide to where capital
should go: an operator allocating across the portfolio has to weigh the near-term
cash thrown off by the mature sectors against the compounding of the high-CAGR
verticals that will dominate the later years. The [scenario
projections](#sec-07) make that trade-off explicit, and the
[portfolio layer](#sec-11) turns it into allocation
weights.

\newpage

# 4. Sector Deep Dives Across the Twelve EntoTech Markets {#sec-04}

**Bottom line:** the same diligence template applied to all twelve sectors — so you
can read any one in isolation, or scan one column (every sector's top risk, every
sector's incumbents) straight down the page.

Each sector below lists its subsectors (with 2024 market and CAGR), business
models, demand drivers, and key risks — the formal-diligence unit of analysis,
laid out as a scannable attribute table so the twelve sectors can be compared
across any single dimension (e.g. "every sector's top risk") without re-reading
prose. Figures come from `sectors.yaml`; as of the 2026-05-29 grounding pass,
anchors are sourced (FACT) where a primary/trade source pins them and triangulated
(ESTIMATE) otherwise — see [§9](#sec-09) and
[`docs/market_research_dossier.md`](../docs/market_research_dossier.md). Citation
keys (e.g. [FEED-MARKET], [GALLAI-2009]) resolve in
[§99 References](#sec-99). **Listed subsectors are illustrative slices, not
an exhaustive partition** — they need not sum to the bolded sector headline (the
authoritative figure); sectors with low-TRL or pre-commercial scope list only their
nameable components.

---

This spine preserves the stable sector-deep-dive entry point and the disclosure that subsectors are illustrative slices, not an exhaustive partition. Detailed sector prose now lives in the adjacent `04_sector_deep_dives_01_` through `04_sector_deep_dives_03_` modules.

The sericulture note remains load-bearing for the partition disclosure: the listed subsectors account for only part of the $6.0B scope. The pharmaceuticals note likewise remains explicit: the $0.8B headline includes unlisted bioactive and service categories.

Modular sector files:

- `04_sector_deep_dives_01_feed_food_biocontrol_pollination.md`
- `04_sector_deep_dives_02_silk_biomaterials_pharma_vector.md`
- `04_sector_deep_dives_03_apiculture_infrastructure_pest_frontier.md`

\newpage

## Feed, Food, Biocontrol, and Pollination Sectors {#sec-04-sector-feed-food-biocontrol-pollination}

### 4.1 Insect-Based Animal Feed — $1.5B · 28% CAGR · TRL 8 {#sec-04-1}

The nearest-term high-volume market: mass-reared BSF and mealworm processed into
protein meal and oils.

| | |
| --- | --- |
| **Subsectors** | BSF protein for aquafeed ($0.7B, 30%) · mealworm protein for pet food ($0.45B, 27%) · frass fertilizer co-product ($0.2B, 24%) |
| **Business models** | B2B protein-meal supply · oil/lipid co-products · frass co-product · tolling |
| **Drivers** | aquafeed fishmeal substitution · EU PAP approvals (aquaculture 2017; poultry/swine 2021) · circular feedstock economics |
| **Key risks** | feedstock cost & regulation · capex intensity of vertical farms · price parity vs soy/fishmeal |
| **Players** | Ÿnsect, InnovaFeed, Protix, Enterra, Nutrition Technologies |

**Sustainability boundary (sourced):** insect meal is not automatically the
low-impact protein. The LCA case is strongest when larvae upcycle residual
substrates, drying and processing use low-carbon energy, nitrogen emissions are
controlled, and oil/frass co-products actually displace incumbent inputs
[BSF-BIOWASTE-LCA-2023]. If a plant uses high-grade feedstock, fossil-heavy heat,
or cannot monetize co-products, the circularity claim weakens even if the biology
works. Treat sustainability as an engineered scenario, not a category property.

**Substrate/frass boundary (sourced):** the circular feedstock story is narrower
than "insects eat waste." EU feed-chain rules allow insect processed animal
protein only from insects reared on permitted feed materials and specified
Category 3 animal by-products, while manure, catering waste, and other prohibited
materials sit outside the model [EU-INSECT-SUBSTRATES-2017]. Frass is also a
regulated co-product, not free margin: EU rules define farmed-insect frass and
require hygienisation before fertiliser placement [EU-FRASS-FERTILISER-2021].
Therefore plant diligence should classify every substrate legally, not only by
price or carbon story, and should cost the frass treatment/compliance line before
counting fertiliser revenue.

**Frass agronomy boundary (sourced):** legal placement is still not agronomic
proof. A 2024 frass-composition study found materially higher carbon and nitrogen
than poultry litter on average, but also makes nutrient supply, pathogens, and
trace elements a function of insect species, substrate, and supplements
[INSECT-FRASS-COMPOSITION-2024]. Field evidence is promising but rate-bound:
yellow-mealworm frass improved soil C/N/P/K/Mg versus ammonium nitrate in a
two-year forage study without creating a yield premium, and high phosphorus scores
made nutrient-balanced application the constraint [MEALWORM-FRASS-FIELD-2025].
For BSF, composted frass outperformed cattle manure in one maize field trial, but
fresh frass performed worse and phytotoxicity/timing remained practical issues
[BSF-FRASS-COMPOSTING-MAIZE-2025]. Count frass revenue only where the operator has
batch assays, crop-specific application guidance, and local buyer proof.

**Food/feed safety boundary (sourced):** substrate legality is only the first
filter. A recent peer-reviewed supply-chain analysis treats substrate and novel
processing as the main hazard and fraud nodes for insect foods, with
microbiological risk, heavy metals, mycotoxins, prion assumptions, allergens,
species substitution, and misdeclared feedstock all needing controls
[INSECT-FOOD-SAFETY-FRAUD-2023]. A bankable plant therefore needs HACCP-style
kill-step validation, contaminant specifications, routine microbiology, and
traceability before "approved insect ingredient" can be treated as commodity
supply.

**Plant-operating boundary (sourced):** product safety is also not the whole
operating-risk surface. The UK Food Standards Agency risk profile emphasizes that
microbial profiles vary by species, company, batch, substrate, generation, harvest
stage, and processing conditions, so heat treatments and storage controls need
species- and product-specific validation [FSA-EDIBLE-INSECT-RISK-2022]. Workers
are exposed before the product reaches the label: a 2026 Tenebrio occupational
asthma report treats insect-derived allergens as a workplace exposure problem and
recommends PPE, environmental controls, routine allergen monitoring, and exposure
reduction in the absence of established occupational limits
[MEALWORM-OCCUPATIONAL-ASTHMA-2026]. Treat rearing, separation, drying, milling,
and packaging design as EHS capex, not only throughput engineering.

**Scale-up bankability boundary (sourced):** capacity announcements are not
production evidence. Bühler's Rethel release for Agronutris describes a
16,000-square-meter BSF plant planned for 2023 and designed to process up to
70,000 tons of organic residues per year [BUHLER-AGRONUTRIS-RETHEL-2021], while
the Mirova/Agronutris financing release described EUR 100 million of financing
and a first-two-site conversion ambition of 280,000 tons per year
[MIROVA-AGRONUTRIS-FINANCING-2021]. The later GlobalPETS report that a EUR 10M+
rescue investment would save part of Agronutris' operations while its holding
company entered liquidation after a safeguard filing keeps that evidence in the
right lane [GLOBALPETS-AGRONUTRIS-RESCUE-2025]: engineered capacity and financing
ambition are diligence leads, not bankable output. Underwrite insect-feed plants
on commissioned throughput, utilization, unit cost, offtake, and working-capital
survival, not on nameplate tonnage.

**Operating-KPI opacity boundary (sourced):** the missing diligence evidence is
often the operating series between pilot biology and public nameplate capacity. A
2025 peer-reviewed critical review argues that much of the insect-farming evidence
base remains small-scale, that producers often do not make industrial data public,
and that fewer than a dozen insect-related LCAs from actual Western farms were
available as of 2025; it also flags mortality, contamination, and pathogen
concerns under waste-fed or high-density production
[INSECT-FARM-KPI-DATA-GAP-2025]. Treat capacity utilization, feed-conversion or
product-yield variance, mortality, batch rejection, automation downtime, real
substrate/energy LCA, and offtake as minimum KPI disclosures before converting a
plant announcement into revenue confidence.

### 4.2 Edible Insects (Human Food) — $1.2B · 26% CAGR · TRL 7 {#sec-04-2}

Insect ingredients for human consumption.

| | |
| --- | --- |
| **Subsectors** | cricket flour ($0.5B, 25%) · insect protein snacks/bars ($0.4B, 28%) |
| **Business models** | branded CPG snacks · B2B protein ingredient · white-label flour |
| **Drivers** | EU novel-food approvals (house cricket, mealworm, locust 2021–23) · sustainability narrative · high-protein trend |
| **Key risks** | consumer disgust/acceptance · price premium · regulatory pace outside the EU |
| **Players** | Entomo Farms, Aspire, Jimini's, Essento |

**Adoption boundary (sourced):** Western acceptance evidence supports a narrower
claim than "the market is ready." Processed, familiar, less-visible formats and
tasting/information interventions can improve willingness to try, but disgust,
neophobia, product visibility, and social context remain first-order barriers
[WESTERN-INSECT-ACCEPTANCE-2022][EDIBLE-INSECT-ACCEPTANCE-2023]. The right metric
for diligence is repeat purchase and retail velocity by format, not survey
willingness or global entomophagy history.

**Allergenicity boundary (sourced):** novel-food authorization does not make an
insect ingredient allergen-simple. EFSA's allergenicity assessment identifies
cross-reactivity risk for people allergic to crustaceans, molluscs, or dust mites,
with shared pan-allergens such as tropomyosin and arginine kinase part of the
mechanism [EFSA-INSECT-ALLERGENICITY-2019]. Edible-insect diligence therefore
needs label-warning review, feed-derived residual allergen controls, cleaning and
segregation evidence, and post-market reaction monitoring alongside the usual
consumer-adoption work.

**US ingredient-pathway boundary (sourced):** EU novel-food approval is not a
passport into the US human-food channel. FDA's general human-food ingredient rule
states that a substance reasonably expected to become a food component is a food
additive requiring premarket approval unless it is GRAS for the intended use or
falls under another exclusion [FDA-HUMAN-FOOD-INGREDIENT-GRAS-2026]. A
peer-reviewed North America edible-insect review applies that framework directly
to insects: FDA controls insects as food under the FD&C Act, but insect ingredients
may still need species- and form-specific GRAS or food-additive support, plus GMP,
labeling, and human-food supply segregation rather than diversion from feed or
wild collection [NORTH-AMERICA-EDIBLE-INSECT-REGULATION-2023]. Underwrite cricket
flour, mealworm powder, and insect isolates by intended-use dossier, not by
category enthusiasm.

### 4.3 Biological Control & Beneficial Insects — $3.0B · 13% CAGR · TRL 9 {#sec-04-3}

Mass-reared predators, parasitoids, and sterile insects for crop protection.

**Scope note (sourced):** the *macrobials* (living beneficial insects) market is
~$0.9–1.0B (MarketsandMarkets beneficial insects $0.877B 2023, 13.2% CAGR
[BIOCONTROL]); the *broad* biological-control market including microbials is ~$4.0B
(Mordor). The $3.0B figure sits between these scopes (macrobials + SIT + services)
and should not be averaged across them.

| | |
| --- | --- |
| **Subsectors** | parasitoids & predators ($2.1B, 12%) · Sterile Insect Technique programs ($0.9B, 15% — no standalone public market figure; estimate) |
| **Business models** | beneficial-insect supply · SIT program services · IPM consulting |
| **Drivers** | chemical-pesticide restrictions · IPM mandates · organic-acreage growth |
| **Key risks** | live-product shelf-life/logistics · efficacy variability · registration timelines |
| **Players** | Koppert, Biobest, BioBee |

**Operating boundary (sourced):** biocontrol is most valuable as part of IPM, not
as a standalone product dropped into a hostile spray regime. EPA pollinator-
protection guidance emphasizes timing, buffers, drift reduction, and managed-
pollinator protection plans [EPA-POLLINATOR-BMP-2026]; commercial biocontrol
therefore monetizes agronomy, scouting, release timing, compatibility, and
compliance as much as the live agent itself.

### 4.4 Managed Pollination Services — $2.5B · 9% CAGR · TRL 9 {#sec-04-4}

Commercial deployment of managed pollinators.

**Context (sourced):** the broader *economic value* of insect pollination is large
and well-cited — €153B globally (9.5% of world ag output, Gallai 2009 [GALLAI-2009])
and USD 235–577B of annual global crop output that *directly depends on* pollinators
(IPBES 2016 [IPBES-2016]). These are **dependence** figures — the gross output of
pollinator-reliant crops — **not** a revenue pool a service can address: the grower
captures the crop value, while the managed-pollination business captures only a
*fee*. That fee-addressable slice is far smaller (~$2.5–2.7B,
BusinessResearchInsights [POLLINATION-MKT]; US pollination spend >$400M in 2024,
and Region 6 & 7 almond fees rose to $209/colony in 2025 with $340.67M of almond
pollination value [USDA-POLLINATION-2024][USDA-POLLINATION-2025]). §6.1 sizes the
fee-addressable value explicitly rather than treating the IPBES dependence figure
as a market.

| | |
| --- | --- |
| **Subsectors** | greenhouse bumblebee colonies ($0.9B, 10%) · honeybee pollination contracts ($1.6B, 8%) |
| **Business models** | pollination contracts · bumblebee colony sales · pollination-as-a-service |
| **Drivers** | pollinator-dependent crop acreage · wild-pollinator decline · greenhouse horticulture |
| **Key risks** | colony health (varroa, disease) · weather-dependent demand · commoditization |
| **Players** | Koppert, Biobest, Adee Honey Farms, BeeFlow |

**Service boundary (sourced):** pollination demand is inseparable from pesticide
timing and IPM practice. EPA guidance on bloom timing, drift reduction, and
managed-pollinator protection plans [EPA-POLLINATOR-BMP-2026] means the commercial
opportunity extends beyond hive placement into scheduling, grower communication,
documentation, and colony-health risk management.

\newpage

## Silk, Biomaterials, Pharmaceuticals, and Vector Control Sectors {#sec-04-sector-silk-biomaterials-pharma-vector}

### 4.5 Sericulture & Silk Biomaterials — $6.0B · 8% CAGR · TRL 7 {#sec-04-5}

The largest 2024 sector by the EntoTech scope used here (a technical+biomedical+
recombinant subset of the ~$21–24B total silk market, Fortune [SILK]). Note silk
*sutures* are a separate ~$3–4B surgical-consumables category, not the fibroin
biomaterial.

| | |
| --- | --- |
| **Subsectors** | biomedical silk fibroin ($0.3B, 12% — DataIntelo $318M 2023 [FIBROIN]; *corrected down from a $1.8B seed that was ~6× too high*) · engineered/recombinant silk ($0.6B, 20% — vendor spread $0.4–2.4B) · technical textile silk ($3.6B, 5%) — *listed slices cover ~$4.5B of the $6.0B scope; the balance is unlisted traditional/raw and broader recombinant scope* |
| **Business models** | biomedical fibroin supply · engineered-protein licensing · cosmetic ingredient · textile |
| **Drivers** | biocompatible-material demand · petrochemical-textile substitution · regenerative medicine |
| **Key risks** | recombinant scale-up cost · synthetic competition · labor-intensive traditional silk |
| **Players** | Spiber, AMSilk, Bolt Threads, Sofregen |

**Translation boundary (sourced):** silk fibroin is a strong biomaterial platform,
but platform validation is not the same as broad clinical-market readiness. Recent
scaffold reviews support the material case while still leaving many dental,
regenerative, and recombinant-silk indications in preclinical or translational
stages [SILK-FIBROIN-TE-2022][SILK-DENTAL-SCAFFOLDS-2026]. The diligence gate is
clinical use case by use case: GMP process, indication, device/drug classification,
trial evidence, and reimbursement.

### 4.6 Insect-Derived Biomaterials & Chemicals — $2.0B · 15% CAGR · TRL 6 {#sec-04-6}

Chitin/chitosan, insect lipids, structural biopolymers.

| | |
| --- | --- |
| **Subsectors** | insect chitin/chitosan ($1.2B, 16%) · insect lipids/lauric acid ($0.8B, 14%) |
| **Business models** | chitosan ingredient supply · biopolymer licensing · lipid co-products |
| **Drivers** | plastic replacement · crustacean-chitin supply constraints · insect-farm byproduct valorization |
| **Key risks** | extraction-cost competitiveness · purity/consistency · nascent regulation |
| **Players** | Ÿnsect (chitin), Mutatec, Hexafly |

**Byproduct boundary (sourced):** insect chitosan has credible technical
optionality — antimicrobial, biocompatible, wound-healing, drug-delivery, and
biopolymer claims appear in the review literature — but the evidence is mostly
laboratory or early translational [INSECT-CHITOSAN-APPLICATIONS-2025]. A feed
plant can count chitosan as a byproduct option; it should not count it as a
clinical-grade biomaterials business until extraction consistency, purity,
regulatory classification, and offtake are proven.

### 4.7 Insect-Derived Pharmaceuticals & Bioactives — $0.8B · 12% CAGR · TRL 5 {#sec-04-7}

Therapeutics from insects.

| | |
| --- | --- |
| **Subsectors** | antimicrobial peptides ($0.3B, 18% — *pre-commercial R&D placeholder; no standalone insect-AMP market exists yet*) · maggot debridement therapy ($0.015B = $15M, 9% — Mordor $15.5M / Grand View $14.3M [MDT]; *corrected down from a $0.25B seed that was ~16× too high*) — *the two listed slices total ~$0.315B; the $0.8B headline includes unlisted enzyme/reagent and venom-derived bioactive scope not separately sized* |
| **Business models** | medical device (MDT, EU-dominated by BioMonde) · AMP drug-discovery licensing · enzyme/reagent supply |
| **Drivers** | antibiotic-resistance crisis · wound-care demand · natural-bioactive interest |
| **Key risks** | long clinical timelines · manufacturing/purification · reimbursement |
| **Players** | BioMonde, academic spinouts |

**Clinical boundary (sourced):** maggot debridement therapy is the mature
exception, not the template for all insect medicine. MDT has device clearance and
human-trial evidence [FDA-MEDICAL-MAGGOTS-2004][CLINICALTRIALS-MAGGOT-NCT01211236];
AMPs and most insect bioactives remain discovery/preclinical leads where toxicity,
delivery, purification, and clinical endpoints still dominate [INSECT-AMP-REVIEW-2021].

**AMR boundary (sourced):** the medical need is real, but it should not be used as
a shortcut around drug-development friction. WHO reports 1.27 million deaths
directly attributable to bacterial antimicrobial resistance in 2019 and a thin
clinical antimicrobial pipeline [WHO-AMR-FACTSHEET-2024]. That supports insect
AMPs as a legitimate discovery lane, but diligence should start with pathogen and
route fit: toxicity window, serum stability, delivery, manufacturing cost,
resistance emergence, and whether the candidate targets a priority pathogen in a
clinically plausible indication.

### 4.8 Vector Control Technology — $1.2B · 14% CAGR · TRL 7 {#sec-04-8}

Engineered/biological suppression of disease vectors.

| | |
| --- | --- |
| **Subsectors** | GM mosquito suppression ($0.5B, 16%) · Wolbachia replacement/suppression ($0.4B, 15%) |
| **Business models** | public-health contracts · GM-insect product sales · philanthropic/grant-funded deployment |
| **Drivers** | dengue/malaria burden · insecticide resistance · climate-driven range expansion |
| **Key risks** | GM/gene-drive regulation & acceptance · grant dependence · ecological-risk scrutiny |
| **Players** | Oxitec, World Mosquito Program, Verily |

**Governance boundary (sourced):** GM and gene-drive mosquitoes are public-health
interventions before they are products. WHO's GMM framework and gene-drive policy
reviews put them on a phased path: laboratory safety, cage performance, field
testing, independent monitoring, national biosafety readiness, environmental-risk
assessment, community engagement, and post-release oversight
[WHO-GMM-FRAMEWORK-2021][GENE-DRIVE-POLICY-2023]. Laboratory efficacy is therefore
not investable scale; jurisdiction-specific governance is part of the product.

**Resistance and climate boundary (sourced):** the demand driver is not generic
"mosquito market growth." WHO frames widespread and increasing insecticide
resistance as a threat to malaria vector control [WHO-MALARIA-INSECTICIDE-RESISTANCE-2026],
and the 2024 Lancet Countdown reports rising climatic suitability for dengue
transmission by *Aedes albopictus* and *Aedes aegypti*
[LANCET-COUNTDOWN-DENGUE-2024]. These sources justify surveillance, resistance-
management, and complementary tool development. They still do not create automatic
private TAM: procurement is policy-mediated, and suitability is not incidence.

\newpage

## Apiculture, Infrastructure, Pest Control, and Frontier Product Sectors {#sec-04-sector-apiculture-infrastructure-pest-frontier}

### 4.9 Apiculture Technology — $0.7B · 16% CAGR · TRL 6 {#sec-04-9}

Precision-beekeeping hardware/software.

| | |
| --- | --- |
| **Subsectors** | in-hive sensors & analytics ($0.4B, 17%) · robotic/automated hives ($0.3B, 20%) |
| **Business models** | hardware + SaaS · robotic-hive-as-a-service · data/analytics licensing |
| **Drivers** | colony-loss pressure · labor scarcity · pollination-yield optimization |
| **Key risks** | hardware capex/durability · beekeeper adoption · rural connectivity |
| **Players** | Beewise, BeeHero, Pollenity, ApisProtect |

### 4.10 Insect-Farming Infrastructure (Picks & Shovels) — $0.9B · 22% CAGR · TRL 6 {#sec-04-10}

Enabling technology sold to insect producers.

| | |
| --- | --- |
| **Subsectors** | automated rearing & climate systems ($0.55B, 23%) · insect genetics & breeding ($0.35B, 21%) |
| **Business models** | equipment sales · turnkey farm engineering · breeding-genetics licensing · monitoring SaaS |
| **Drivers** | insect-farm capex cycle · yield/automation economics · genetics for feed-conversion gains |
| **Key risks** | dependence on downstream farm economics · long sales cycles · fragmented standards |
| **Players** | automation OEMs, Ÿnsect (in-house), AgTech integrators |

**Welfare/biosecurity boundary (sourced):** mass-rearing is not only an automation
problem. Insect-pain evidence is suggestive but incomplete, strongest for some
adult taxa and not settled across all farmed species or life stages
[INSECT-PAIN-REVIEW-2022]. That uncertainty still creates diligence work:
husbandry density, killing method, and disease control should be specified before
"scale" is treated as purely mechanical. Two further gates now need to be named
separately. First, insect-farm workers can face inhaled allergen exposure during
rearing, separation, drying, milling, and packaging, with occupational asthma
evidence for Tenebrio exposure supporting routine controls and monitoring
[MEALWORM-OCCUPATIONAL-ASTHMA-2026]. Second, industrial rearing can become an
escape and invasion pathway if non-native species are traded or housed without
containment, quarantine, post-entry monitoring, and early-response plans
[INDUSTRIAL-INSECT-INVASION-2020]. The investable infrastructure claim is
therefore automation plus hygienic, worker-safe, escape-aware production.

**Customer-solvency boundary (sourced):** picks-and-shovels demand is only as
durable as the plants buying the equipment. Agronutris' Rethel plan illustrates
the difference: official financing and engineering sources support large
designed capacity [MIROVA-AGRONUTRIS-FINANCING-2021][BUHLER-AGRONUTRIS-RETHEL-2021],
but the later rescue/safeguard report keeps that capacity from becoming a clean
equipment-demand proof [GLOBALPETS-AGRONUTRIS-RESCUE-2025]. Insect-farm
infrastructure vendors should be underwritten against customer financing,
commissioning milestones, service revenue, and utilization after handover, not
only against announced plant pipelines.

### 4.11 Structural & Urban Pest Control Technology (non-ag) — $2.5B · 17% CAGR · TRL 5 {#sec-04-11}

Tech-enabled, non-chemical management of non-agricultural pests. Acoustic/EMF
abatement is a frontier subsector detailed in
[§10 Frontier Technologies](#sec-10).

| | |
| --- | --- |
| **Subsectors** | acoustic & EMF termite/ant abatement ($0.06B, 35% — *frontier, speculative*) · IoT smart-trap monitoring ($0.9B, 19% — the mature core) · stored-product & textile pest protection ($0.7B, 12%) |
| **Business models** | IoT monitoring + service subscription · device sales · biosecurity contracts · bond-backed treatment |
| **Drivers** | indoor pesticide restrictions · termite/bed-bug damage costs · non-toxic demand in homes/food/heritage · invasive-species spread |
| **Key risks** | acoustic/EMF efficacy unproven at scale · EMF-safety scrutiny · incumbent chemical lock-in · false-promise reputational risk |
| **Players** | smart-trap IoT vendors, pest-control majors, biosecurity contractors |

**Surveillance boundary (sourced):** smart traps are most defensible as IPM
infrastructure, not as autonomous pest-control replacements. Peer-reviewed IPM
scholarship treats scouting, sampling, visual inspection, sticky and pheromone
traps, remote sensing, and thresholded action as the monitoring backbone, while
AI/IoT pest detection remains an emerging layer that needs field validation
[IPM-MONITORING-AI-IOT-2024]. The investable claim is faster detection, better
records, routing, and threshold support for licensed operators; the weak claim is
"AI replaces inspection" or "continuous sensing proves treatment efficacy."

**Urban, storage, and heritage boundary (sourced):** the subsector is not a single
physics problem. EPA treats bed bugs as a public-health pest and links the
resurgence partly to pesticide resistance and ineffective control practices,
while recommending combined non-chemical and chemical IPM rather than a quick
chemical fix [EPA-BED-BUG-IPM-2025]. Stored-product pest claims need their own
diagnostic discipline: phosphine-resistance classification can change materially
with assay protocol [STORED-GRAIN-PHOSPHINE-RESISTANCE-2024]. Heritage and
textile pest technology is again different: museum IPM values floor-map trap data,
quarantine, cooler microclimates, hygiene, and non-chemical treatments such as
freezing, heat, and anoxia [MUSEUM-HERITAGE-IPM-2015]. A credible operator should
therefore sell validated workflows by use case, not one generic "smart pest"
story.

### 4.12 Bioluminescent & Novelty Insect Products — $0.12B · 25% CAGR · TRL 3 (frontier) {#sec-04-12}

Consumer/educational products on living insects and insect optics. A frontier
sector detailed in [§10 Frontier Technologies](#sec-10).

| | |
| --- | --- |
| **Subsectors** | bioluminescent insects as pets / living light ($0.07B, 28% — *frontier, speculative*) · educational rearing & optics kits ($0.05B, 20%) |
| **Business models** | consumer kits & subscriptions · engineered-organism licensing · experiential retail |
| **Drivers** | novelty/biophilia demand · STEM-education market · synthetic-biology cost declines |
| **Key risks** | engineered bioluminescence not product-ready · biosafety/escape regulation · animal-welfare optics · thin willingness-to-pay |
| **Players** | none at commercial scale (synthetic-biology novelty startups, educational-kit vendors, and insectariums are the nearest analogues) |

**Living-product boundary (sourced):** the consumer novelty case is more exposed
to welfare and containment optics than the B2B feed case. A living-light product
would need welfare-acceptable housing and killing/non-release practices plus
species, movement, and engineered-organism permissions
[INSECT-PAIN-REVIEW-2022][APHIS-LIVE-INSECTS-2025][APHIS-GE-ORGANISM-REG-2025].
Demand testing alone is insufficient if the product is biologically hard to
contain or ethically hard to defend.

\newpage

# 5. EntoTech Capability Tech Tree {#sec-05}

**Bottom line:** map the sectors as a dependency graph and one capability —
mass-rearing — sits upstream of all twelve, which turns "what should we build first?"
from an opinion into a computed answer.

The Tech Tree models EntoTech as a **capability dependency DAG** (a directed acyclic
graph — capabilities pointing to the capabilities they enable, with no circular
dependencies): 27 capability nodes and 34 prerequisite edges, from foundational
layers (left) to product layers (right). It is built and validated by `tech_tree.py`
and is guaranteed acyclic. The point of drawing it as a graph rather than a list is
that *position* carries information: a capability that many others depend on is
structurally more important than one at a dead end, regardless of how exciting the
dead-end product sounds.

![](figures/03_tech_tree.png)

<span id="figure-03"></span>
*Figure 3. Layered capability dependency diagram (DAG; foundational left → product right), node color = TRL, frontier nodes red-ringed. Every sector traces back through bioprocessing to shared mass-rearing roots: an upstream improvement propagates across the portfolio, and an upstream bottleneck caps multiple sectors at once.*

## 5.1 Capability Layers {#sec-05-1}

| Layer | Capabilities |
| --- | --- |
| **Foundation** | feedstock & substrate sourcing, mass rearing, climate control |
| **Enabling** | automation & robotics, computer-vision monitoring, genetics & breeding, bioprocessing |
| **Advanced** | gene editing/drive, sterile-insect technique, Wolbachia, chitin extraction, silk processing, recombinant expression, AMP discovery, colony-health sensing |
| **Product** | protein meal, food ingredient, biocontrol agent, robotic hive, biomedical silk, GM/biological vector product |

## 5.2 What the Tech Tree Structure Reveals {#sec-05-2}

- **Roots are shared.** `feedstock_substrate` and `climate_control` have no
  prerequisites; `mass_rearing` sits one level up and **directly enables five
  sectors** (feed, food, biocontrol, pollination, vector control) and,
  *transitively* — through bioprocessing and the downstream product nodes — sits
  upstream of **all twelve** (which is why its betweenness centrality is the highest
  in the graph, §5.3). It is the single highest-leverage capability — a Meadows-style
  leverage point.
- **Critical depth is 6.** The longest dependency chain runs feedstock → mass
  rearing → bioprocessing → … → product. Sectors whose products sit at the deep end
  (vector control, biomedical silk) inherit the most upstream risk.
- **Readiness frontier.** `readiness_frontier(trl_threshold)` returns the
  capabilities whose every prerequisite already clears a TRL bar — i.e. what is
  *unblocked* to advance. At a TRL-7 bar the frontier is dominated by feed/biocontrol
  product capabilities; the early-TRL pharma and gene-editing nodes remain blocked
  upstream.

## 5.3 Capability Leverage (Computed) {#sec-05-3}

`leverage_scores()` ranks every capability by **sectors unlocked** (transitive
reach), **downstream dependents**, and **betweenness centrality** — turning "what
should we advance first?" into a computed answer rather than intuition. The
foundational roots (`feedstock_substrate`, `mass_rearing`) unlock all 12 sectors;
`mass_rearing` carries the highest betweenness centrality, confirming it is the
true structural bottleneck — the single capability whose improvement propagates
furthest. This is the framework's quantitative restatement of the platform thesis.

![](figures/12_capability_leverage.png)

<span id="figure-12"></span>
*Figure 12. Horizontal bars rank tech-tree capabilities by leverage — sectors unlocked (transitive reach) with betweenness centrality annotated. Mass-rearing tops betweenness centrality and ties feedstock_substrate on reach (both unlock all 12 sectors): the computed restatement of the platform thesis. Leverage measures reach across the portfolio, not defensibility.*

## 5.4 Capability Downstream Reach as the Structural Bottleneck Metric {#sec-05-4}

**Bottom line:** beyond betweenness, *transitive descendant count* (reach) is the cleanest structural-bottleneck signal — it answers "how many downstream nodes does this capability unlock?"

`capability_reach_scores()` computes the number of reachable descendants for every node in the DAG via `networkx.descendants`. The top-ranked node, **Feedstock Substrate**, reaches **25** downstream capabilities and sectors — essentially the entire portfolio. A delay or breakthrough in this foundational layer propagates further than any other single capability.

This is a cleaner complement to betweenness centrality for strict DAGs: on a DAG where many node-pairs have no connecting path, betweenness can be misleading (only paths between connected pairs are counted). Transitive reach counts purely "what does this node unlock?" — the more direct question for R&D prioritisation.

![](figures/31_capability_reach.png)

<span id="figure-31"></span>
*Figure 31. Horizontal bars rank the top 15 tech-tree capability nodes by downstream reach (transitive descendant count), with value labels. High-reach nodes are foundational bottlenecks: a delay in feedstock supply or mass rearing propagates across essentially every sector in the portfolio, while leaf-level capabilities affect only their immediate downstream node.*

## 5.5 Using the Tech Tree for Diligence {#sec-05-5}

For any sector, `capabilities_for_sector(sector_id)` lists the capabilities that
enable it, and `prerequisites(node)` returns the full upstream chain. A diligence
question — *"what has to be true for biomedical silk to scale?"* — becomes a
traversal: it depends on `silk_processing` and `recombinant_expression`, which
depend on `bioprocessing`, which depends on `mass_rearing`. The weakest (lowest-TRL)
node in that chain bounds the sector's near-term ceiling.

Where a capability chain resolves but the sector's headline market number resists
direct sourcing, the next section decomposes that number into drivers and propagates
the uncertainty — Fermi estimation ([§6](#sec-06)).

\newpage

# 6. Fermi Estimates, Monte Carlo Bands, and Price-Parity Assumptions {#sec-06}

**Bottom line:** when a number can't be looked up, build it from parts you *can*
reason about, show every part, and let the reader see which one assumption the whole
answer hinges on.

Where a headline number is hard to source directly, the framework **decomposes it
into drivers**, each an explicit low/mid/high assumption, and propagates the
uncertainty. This is the opposite of asserting a point figure. Named for the
physicist Enrico Fermi — famous for estimating hard quantities (how many piano tuners
work in Chicago?) by breaking them into a chain of guessable factors — the method
trades a single unknowable number for several smaller ones you can defend
individually. The payoff is transparency: instead of "the market is $22B, trust us,"
the reader sees the three factors that multiply to $22B and can challenge any one of
them.

## 6.1 Fermi Models and Factor Assumptions {#sec-06-1}

| Model | Decomposition | Point (mid) | P10 – P90 |
| --- | --- | ---: | --- |
| **Addressable insect-feed protein revenue** | feed protein (Mt) × substitution share × price (USD/t) | **$22.4B** | $13.9B – $45.2B |
| Edible-insect addressable market | consumers (M) × adoption × annual spend | $1.8B | $1.2B – $4.9B |
| Single BSF farm revenue | substrate (kt) × bioconversion (fresh) × dry-matter × protein fraction (dry) × price | $4M | $3M – $8M |
| Managed-pollination fee-addressable value | dependence value × at-risk deficit × fee-capture rate | $2.4B | $1.2B – $4.3B |

All outputs are **MODEL**-tagged; the input factors are ESTIMATE (the managed-
pollination model's dependence factor is FACT-anchored to the IPBES band). Bands
come from a seeded Monte-Carlo (triangular sampling per factor), so results are
reproducible.

**The feed-protein decomposition, factor by factor** (so the headline can be
challenged, not just read):

| Factor | Low | Mid | High | Basis |
| --- | ---: | ---: | ---: | --- |
| Global feed protein (Mt/yr) | 250 | 320 | 400 | Alltech 1.39 Bt compound feed × ~18–29% protein share [ALLTECH-FEED-2024]; base is all compound feed — the substitution share is *net* of the BSE/TSE-blocked ruminant fraction (§9.7) |
| Insect-meal substitution share | 0.5% | 2% | 5% | adoption assumption (the binding variable, §6.2); realistically aqua/poultry/swine/pet + fishmeal displacement |
| Insect-meal price (USD/t) | 2,000 | 3,500 | 5,000 | BSFLM diet/ROI band, not a public spot index: favorable around $2.00/kg and partially cost-competitive up to $3.50/kg, with modeled producer costs still above fishmeal parity [MDPI-BSFLM-SHRIMP-2023][RETHINK-BSFL-COSTS-2024] |

Point = 320 Mt × 2% × $3,500/t = **$22.4B** (geometric product of mids). *Cross-check:*
the 2% mid implies ~6.4 Mt of insect meal — well above current trajectories (~0.5 Mt/yr
by 2030 on most forecasts) and approaching total global fishmeal (~5.6 Mt/yr,
[IFFO-FISHMEAL]), so the upper bands encode a multi-decade displacement ceiling, not a
near-term volume. The price band is a parity-stress input, not an observed commodity
series: the source pass found diet economics and modeled costs, not a clean public
defatted-meal index. The other three models read the same way: the **edible-insect**
market = addressable consumers (200–900 M) × active-buyer adoption (2–15%) × annual
spend ($30–120) → $1.8B mid; the **single BSF farm** = substrate throughput ×
bioconversion (fresh larval mass) × larval dry-matter fraction (~35%, since BSF larvae
are ~65% moisture) × protein fraction (dry basis) × meal price → a ~$4M-revenue
facility (an earlier version omitted the fresh→dry moisture step and overstated this
~3×); the **managed-pollination** fee value makes the
two conversions the old single "share" hid *explicit* — IPBES pollinator-*dependence*
value ($235–577B, the gross output of pollinator-reliant crops, **not** a revenue
pool) × the fraction genuinely at risk without pollinators (the 5–40% pollination
deficit) × the fee captured as a share of that protected value (1–5%) → **$2.4B**
mid. That value triangulates *independently* to the observed ~$2.5B managed-services
market (§4.4) — a consistency check on the decomposition (two independent estimates
agreeing is corroboration, not proof — see §6.4), where the old $4.8B (dependence ×
a single bundled "share") overshot the real market ~2×. Every band is editable in
`fermi_models.yaml`.

## 6.2 Sensitivity: What Actually Moves the Answer {#sec-06-2}

The tornado chart ranks each factor by the output swing it produces when varied
low→high with the others held at mid. For the feed-protein model, the
**substitution share** dominates — i.e. the binding uncertainty is *behavioral/
regulatory adoption*, not price or total feed volume. That is the variable a
diligence process should spend its evidence budget on.

The engine also runs the Fermi *backward*: `FermiModel.solve_factor_for(factor, target)`
answers the diligence question "what would this driver have to be to justify a given
headline?" — solving for the substitution share that yields the $22.4B point returns
the 2% mid (and 4% would double it). It turns any headline into a falsifiable claim
about its most-binding input.

![](figures/04_fermi_tornado.png)

<span id="figure-04"></span>
*Figure 4. Tornado chart ranking each Fermi factor by the output swing it produces for the insect-feed revenue estimate. Substitution share dominates: the binding uncertainty is regulatory/behavioral adoption, not price — that is where the diligence budget should go.*

## 6.3 Monte Carlo Distribution for Feed-Protein Displacement {#sec-06-3}

The Monte-Carlo distribution makes the asymmetry visible: the feed-protein estimate
is right-skewed (a long upper tail from the multiplicative combination), so the
**mean exceeds the median** and point estimates understate upside optionality.

![](figures/05_fermi_distribution.png)

<span id="figure-05"></span>
*Figure 5. Seeded Monte-Carlo histogram of addressable insect-feed protein revenue (USD billions) with P10/P50/P90 markers. The multiplicative Fermi structure produces a long upper tail (mean above median), so a single-point estimate understates the upside.*

## 6.4 What the Fermi Bands Do and Do Not Mean {#sec-06-4}

The Monte-Carlo intervals are **conditional on the assumed factor independence and
on the low/mid/high bands themselves — both of which are estimates.** Real sector
variables are correlated (a regulatory shock moves substitution share *and* price
together), so independent triangular draws will generally mis-state the true band's
width and shape. Read the P10–P90 range as *"the uncertainty implied by these
assumptions,"* not as a calibrated confidence interval. A value-level FACT-swap of
the point inputs does **not** validate the ranges or the independence structure;
those remain modeling assumptions until separately grounded.

To make this concrete rather than a disclaimer, the engine computes **two dependence
scenarios**: the independent band (`monte_carlo`) and the perfectly-correlated
**comonotonic** band (`monte_carlo_comonotonic`, where one shared quantile drives
every factor). Comonotonicity is a convex-order stress case for sums with fixed
marginals, not a universal upper bound for every quantile-width statistic. For the
feed-protein model the independent P10–P90 is ~$13.9B–$45.2B while the comonotonic is
~$10.0B–$60.4B (the comonotonic *median* also sits ~3% higher — perfect correlation
removes the averaging that depresses the independent median); reporting the pair
makes the dependence assumption visible without inventing one width.

![](figures/17_fermi_correlation_bands.png)

<span id="figure-17"></span>
*Figure 17. Two horizontal P10–P90 bands for the same Fermi estimate, computed under independent versus perfectly-correlated (comonotonic) factors, with the P50 marked. Independence and positive dependence give contrasting scenarios; the comonotonic case is a convex-order stress case, not a universal P10–P90 bound — reporting both is the honest alternative to inventing one dependence width.*

## 6.5 How to Tune Fermi Assumptions {#sec-06-5}

Every factor band lives in `fermi_models.yaml`. To test a thesis — *"what if
substitution reaches 5%?"* — edit the `high` value and re-run; the point, the
distribution, and the tornado all update. Adding a new Fermi model is a YAML entry,
not a code change.

## 6.6 Price Parity as an Experience-Curve View {#sec-06-6}

The feed thesis ultimately rests on one question the substitution share only encodes
*implicitly*: **can insect meal reach price parity with the incumbent it displaces?**
`learning_curve.py` models this *mechanistically* via **Wright's law** — unit cost
falls by a fixed **learning rate** for every doubling of cumulative production,
`cost(cum) = cost_0·(cum/cum_0)^log2(1−learning_rate)`. Anchored at an illustrative
cost base (~$2,200/t) against the fishmeal benchmark (~$1,500/t, [IFFO-FISHMEAL])
and checked against Rethink's modeled producer-cost gap [RETHINK-BSFL-COSTS-2024],
insect meal needs ~2.4 cumulative-volume doublings at a 15% learning rate to reach
parity — which, on the sector's own volume-growth trajectory, arrives **~2031**
(falling toward ~$1,130/t by 2035). This is a *dated, falsifiable* answer, not an
assumed share: tune the learning rate, the starting cost, or the volume trajectory in
`learning_curves.yaml` and the parity year moves. The caveat is the same honesty
posture as everywhere else — the inputs are ESTIMATE/speculative, so read the parity
year as "when parity arrives *if* a 15% learning rate holds," not a forecast.

![](figures/28_experience_curve.png)

<span id="figure-28"></span>
*Figure 28. Wright's-law cost-down curve for insect-meal production: unit cost ($/tonne) falls with cumulative output until it undercuts the fishmeal benchmark, with the parity year marked. This models the thesis's binding price-parity question mechanistically — the takeaway is WHEN parity arrives under the stated learning rate, not an assumed substitution share; tune the learning rate or volume trajectory and the crossing moves.*

\newpage

# 7. Market Projections, TAM Caps, and Scenario Expected Value {#sec-07}

**Bottom line:** the base case takes EntoTech from ~$22.4B to ~$114.1B by 2035, but
that single number is the *middle* of a wide fan — read the band, not the point.

Each sector is projected from its 2024 base to **2035** (11 years) under three
scenarios that scale the base CAGR by configurable multipliers (bear ×0.5,
base ×1.0, bull ×1.4). All trajectories are MODEL-tagged.

This spine preserves the stable market-projections entry point. Detailed projection-reading, aggregate/scenario/TAM, uncertainty, logistic, expected-value, and saturation discussions now live in adjacent modules.

Modular market-projection files:

- `07_market_projections_01_reading_aggregate_scenarios_and_tam.md`
- `07_market_projections_02_uncertainty_logistic_expected_value_and_saturation.md`

\newpage

## Reading Aggregate Projections, Scenario Fans, and TAM Caps {#sec-07-market-reading-aggregate-scenarios-tam}

### 7.0 How to Read a Projection (CAGR, Logistic, Fans, and Bands) {#sec-07-0}

Before the charts, four ideas that recur throughout this section. They are the
difference between reading a projection and being misled by one.

**CAGR is compounding, and it never stops.** A compound annual growth rate applies
the same percentage gain every year — `market × (1 + CAGR)^years`. It is the right
model for a market still early in its run, where each year's base is bigger than the
last. Its flaw is that it never saturates: a 28% CAGR taken to 2050 implies a market
larger than the planet's feed budget, which is obviously wrong. CAGR is the
*optimistic upper rail* — useful near-term, dangerous if extrapolated forever.

**Logistic is the S-curve, and it does stop.** A logistic (or Bass-style) adoption
curve starts slow, accelerates through a midpoint, then flattens as it approaches a
ceiling (the market's saturation point, here the sector's TAM). It is the more
realistic shape for any technology that ultimately fills a finite need. It is the
*saturating lower rail*. The honest forecast for an emerging sector lives **between**
the CAGR rail and the logistic rail — which is exactly why the framework plots both
([§7.5](#sec-07-5)) rather than picking one and hiding the choice.

**A scenario fan is a what-if, not a probability.** The bear/base/bull fan is built
by *scaling the growth rate* up or down by fixed multipliers (×0.5, ×1.0, ×1.4). It
answers "if growth comes in half as fast / as expected / 40% faster, where does the
market land?" The three lines are deliberately chosen anchor cases — they are not the
5th, 50th, and 95th percentiles of a probability distribution. Read the width of the
fan as a measure of *how much the answer depends on the growth assumption*, which for
a long compounding horizon is a lot.

**A Monte-Carlo band is a probability — conditional on the model.** Where the fan
picks three anchor cases by hand, a Monte-Carlo run samples the uncertain inputs
thousands of times at random and reports the resulting spread as percentiles (P10,
P50, P90). The P10–P90 band is genuinely probabilistic — *but only within the world
the model assumes*. If the model samples sectors independently (no shared shocks), its
band can differ materially from a shared-shock scenario. The framework handles this
honestly by computing both the independent band and a comonotonic dependence stress
case ([§7.4](#sec-07-4)). Comonotonicity is an upper bound in convex
order for sums with fixed marginals, but neither displayed P10–P90 width is a universal
lower or upper bound on every possible dependence structure.

### 7.1 Aggregate Market Projection {#sec-07-1}

Summed across sectors, the base scenario takes EntoTech from **$22.4B (2024)** to
**$114.1B (2035)** — a ~5× expansion driven disproportionately by the high-CAGR
feed, food, and infrastructure sectors. (Aggregating per-sector CAGRs is a
deliberately simple roll-up; the logistic-adoption knobs in `projections.yaml`
support an S-curve alternative where a sector saturates toward its TAM rather than
compounding indefinitely.) The deterministic **scenario fan** brackets that base
path between bear (~$50B) and bull (~$223B) aggregates; the growth is concentrated —
Insect Feed alone supplies ~23% of the expansion (decomposed in
[§11.4](#sec-11-4)).

> **This base case is the optimistic upper rail — and it breaches the corpus's own
> TAMs.** The unbounded-CAGR roll-up ($114.1B) **exceeds the sum of all twelve sector
> TAMs ($99.5B) by ~15%**, and **6 of 12 sectors compound past their own adoption
> ceilings by 2035** — notably Insect Feed ($22.7B vs a $12.0B TAM, 1.9×), Edible
> Insects (1.7×), and Structural Pest Control (1.6×). Read $114.1B as the CAGR upper
> rail, **not** a TAM-respecting estimate; the TAM-capped (logistic-saturated)
> aggregate is **~$88.3B**, and the saturating logistic of §7.5/§7.6 ([Fig 15](#figure-15)) is the
> defensible 2030+ lens. `analysis.aggregate_vs_tam()` computes this gap; the figures
> below now draw the TAM ceiling so the overshoot is visible, not buried.

![](figures/23_aggregate_scenario_fan.png)

<span id="figure-23"></span>
*Figure 23. Corpus-level bear/base/bull scenario fan for the aggregate market to 2035, summing the per-sector bands with no diversification credit. This honest wide bracket is wider than the diversified Monte-Carlo ([Fig 14](#figure-14)) precisely because it treats the scenarios as correlated across sectors.*

### 7.2 Scenario Fan for Insect-Based Animal Feed {#sec-07-2}

The fastest grower illustrates scenario spread: by 2035 the bear/base/bull
trajectories diverge widely, because compounding amplifies the CAGR-multiplier
difference over 11 years. The fan chart shows the base path and the bear–bull band.

![](figures/06_projection_fan.png)

<span id="figure-06"></span>
*Figure 6. Bear/base/bull projection fan for Insect-Based Animal Feed from 2024 to 2035 (market size on y, year on x), the shaded band spanning the scenario range. The spread is scenario-driven — bull and bear scale the base CAGR up and down — so the band width is a growth-rate assumption, not measured uncertainty.*

### 7.3 TAM, SAM, and SOM Boundaries {#sec-07-3}

For each sector, `projections.yaml` carries a funnel: **TAM** (total addressable),
**SAM** (serviceable addressable), **SOM** (serviceable obtainable, anchored to the
2024 market). The loader enforces TAM ≥ SAM ≥ SOM. The funnel for Insect-Based
Animal Feed:

![](figures/07_tam_sam_som.png)

<span id="figure-07"></span>
*Figure 7. Concentric funnel of TAM, SAM, and SOM for Insect-Based Animal Feed, each tier's width proportional to its dollar size and labeled with its share of the TAM. A small SOM against a large SAM marks a market early on its penetration curve — most of the addressable opportunity is still uncaptured, and the CAGR-projected 2035 market overshoots the TAM ceiling the funnel bounds against. Read the funnel as the obtainable slice, not the optimistic trajectory.*

The SOM-to-SAM and SAM-to-TAM ratios quantify headroom: a small SOM/SAM ratio with
a large SAM signals a market early in its penetration curve.

\newpage

## Uncertainty, Logistic Rails, Expected Value, and Saturation {#sec-07-market-uncertainty-logistic-ev-saturation}

### 7.4 Aggregate Uncertainty (Corpus-Level Monte Carlo) {#sec-07-4}

The single base figure is a point. `aggregate_projection_mc()` instead samples
*every* sector's CAGR from its scenario band on each of
`100000` iid draws and sums — yielding a distribution for the
whole-corpus 2035 market. The base point
falls inside the P10–P90 band, and the spread quantifies how the aggregate inherits
each sector's growth uncertainty. P10/P50/P90 use the configured
`linear` quantile convention.

The finite-draw error is audited separately from that model uncertainty. The run is
split into `4` batches: the mean's relative MCSE
is `0.04%`, and the maximum P10/P50/P90 split-batch
spread is `0.21%`. The resulting
`PASS` precision gate means the displayed distribution is
numerically stable at the configured resolution; it does not validate the CAGR
priors, TAM ceilings, or dependence assumptions.

**Assumption — cross-sector independence.** Sectors are sampled independently, so the
aggregate band benefits from diversification. A correlated shock (a shared regulatory
or feedstock event hitting several sectors at once) may widen particular tail or
quantile summaries materially. The framework now **computes** that scenario contrast
rather than asserting it:
`aggregate_correlation_widening()` runs a fully-correlated (comonotonic) aggregate
draw against the independent one and returns a **2.62×
P10–P90 width ratio** (seeded, reproducible). This is the same independence caveat the
Fermi layer exposes ([§2.5](#sec-02-5), [§6.4](#sec-06-4)); read
both as dependence scenarios, not calibrated intervals or universal quantile bounds.

![](figures/14_aggregate_mc.png)

<span id="figure-14"></span>
*Figure 14. Corpus-level Monte-Carlo histogram of the 2035 aggregate market (USD billions) with P10/P50/P90 markers and the deterministic base point overlaid. The base point sits inside a wide band; because sectors are sampled independently this is a diversified scenario, not a universal lower bound on every spread statistic (cf. Figs [17](#figure-17), [23](#figure-23)).*

![](figures/33_mc_convergence.png)

<span id="figure-33"></span>
*Figure 33. Two-panel Monte Carlo precision audit: cumulative P10/P50/P90 paths on the left and split-batch means with a finite-draw error interval on the right. The display separates numerical simulation error from model uncertainty and makes the configured draw count and stability gate inspectable.*

### 7.5 CAGR vs Logistic Adoption Rails {#sec-07-5}

For any sector, `cagr_vs_logistic()` plots unbounded CAGR compounding against a
saturating logistic S-curve (rising from the 2024 market toward the adoption
ceiling). They are alternative model paths, not universal lower and upper bounds:
CAGR is the optimistic unbounded rail, while logistic is a saturating path under a
specified ceiling. For insect feed the two diverge sharply by 2035, making the
model-choice sensitivity explicit rather than hidden.

![](figures/15_cagr_vs_logistic.png)

<span id="figure-15"></span>
*Figure 15. Two projection curves for Insect-Based Animal Feed — unbounded CAGR compounding versus a saturating logistic S-curve — with the divergence between them shaded. They split sharply by 2035: the gap is model-choice risk hidden inside any single projection.*

### 7.6 Logistic Adoption as an Alternative Model {#sec-07-6}

`logistic_adoption(t, ceiling, t50, steepness)` provides an S-curve where growth
accelerates, inflects at the midpoint year `t50`, then saturates toward a ceiling.
For emerging sectors over a long horizon it is the more realistic model than naïve
CAGR compounding (which never saturates), and is the recommended lens for the 2030+
tail — where the difference between the two rails ([§7.0](#sec-07-0))
is largest and most consequential for any terminal-value estimate.

### 7.7 Scenario Expected Value (Base Is the Mode, Not the Mean) {#sec-07-7}

The base case is the *modal* path. `scenario_expected_value()` reports the
probability-**weighted** 2035 aggregate using the subjective scenario probabilities in
`projections.yaml` (bear 0.30 / base 0.50 / bull 0.20 — a heavier bear tail than bull,
reflecting the execution/regulatory downside §9 stresses). The non-obvious result: the
probability-weighted expected value (**$116.6B**) sits slightly
*above* the modal base ($114.1B) — the large bull
magnitude outweighs the heavier bear probability (mean > mode for a right-skewed
scenario set). So even the deliberately-conservative base case is not the
distribution's expected value; it is the single most-likely path, which is a different
statistic. Tune the probabilities and the EV moves; they are an explicit judgment, not
a derived quantity.

![](figures/29_scenario_expected_value.png)

<span id="figure-29"></span>
*Figure 29. Bear/base/bull 2035 aggregates with their subjective probability weights, against the probability-weighted expected value. The base case is the MODAL path; the EV is the MEAN — and for this right-skewed scenario set the EV sits slightly above the modal base, because the large bull magnitude outweighs the heavier bear probability. Makes explicit that the headline base case is not the distribution's expected value.*

### 7.8 Time to TAM Saturation {#sec-07-8}

**Bottom line:** the saturating logistic answers a different question than the CAGR fan: not *how big* does each sector grow, but *when* does its realistic trajectory arrive at a substantial fraction of its own addressable ceiling.

`time_to_tam_saturation()` reports the first year each sector's logistic projection crosses 90% of its TAM ceiling. With the shipped parameters, the earliest-saturating sector is **Biological Control & Beneficial Insects** (reaching 90% of its TAM in **2035**), and no sector in the corpus fails to saturate within the 2100 horizon (0 of 12 non-saturating). Sectors that saturate earliest face a near-term market-ceiling risk regardless of CAGR assumption: the logistic bound, not the growth rate, is the binding constraint on their realistic upside.

This is the bounded complement to the aggregate-vs-TAM analysis ([§7.1](#sec-07-1)). Where §7.1 asks *whether* the uncapped CAGR rail overshoots the TAM sum, §7.8 asks *when* the realistic bounded rail arrives at 90% of that ceiling for each sector individually. Together they bracket the saturation story.

![](figures/30_time_to_tam_saturation.png)

<span id="figure-30"></span>
*Figure 30. Horizontal bars show the year each sector's saturating logistic projection first reaches 90% of its own TAM ceiling, sorted soonest left. Sectors reaching saturation within the projection decade face near-term market-ceiling risk — their realistic upside is bounded regardless of CAGR assumptions — while late-saturating sectors retain runway beyond 2035.*

\newpage

# 8. Business Plans and Illustrative Unit Economics {#sec-08}

**Bottom line:** every sector now has an illustrative venture archetype, but
venture viability remains a model question, not a market-size conclusion. Margin,
capital intensity, payback, and continuing value move in different directions.

Twelve archetypal ventures — one per top-level sector — model the unit economics
that turn a market opportunity into a business. **These are illustrative
MODEL/ESTIMATE figures, not investment advice.** All inputs live in
`business_plans.yaml`; the engine (`business_plan.py`) computes gross margin,
break-even, NPV, IRR, **payback period, and profitability index** from the
cash-flow series.

## 8.1 Business-Plan Summary {#sec-08-1}

| Venture | Sector | Gross margin | Break-even (units/yr) | NPV (6-yr) | IRR | Payback | PI |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Black Soldier Fly feed plant | Insect feed | 37% | 13,846 | $2.6M | 13.1% | 4.1 y | 1.04 |
| Edible-insect protein CPG brand | Insect food | 60% | 136,364 | −$1.6M | 11.9% | 4.2 y | 0.87 |
| Beneficial-insect insectary | Biocontrol | 50% | 666,667 | $9.5M | 24.2% | 3.2 y | 1.47 |
| Robotic-hive hardware + SaaS | Apiculture tech | 58% | 12,857 | −$12.7M | 9.5% | 4.4 y | 0.64 |
| IoT smart-trap pest-monitoring SaaS (non-ag) | Structural pest control | 58% | 20,000 | $5.1M | 20.5% | 3.9 y | 1.21 |
| Managed-pollination logistics network | Managed pollination | 41% | 33,333 | $0.4M | 14.3% | 4 y | 1.05 |
| Technical-silk biomaterial supplier | Sericulture biomaterials | 49% | 36,364 | −$15.3M | -0.7% | not reached | 0.45 |
| Insect chitosan byproduct processor | Insect biomaterials | 44% | 625,000 | −$6.7M | 4.1% | 4.7 y | 0.63 |
| Insect bioactive option studio | Insect pharma | 58% | 29 | −$33.6M | -13.7% | not reached | -0.12 |
| Vector-control program integrator | Vector control tech | 40% | 20 | −$4.6M | 11.4% | 4.2 y | 0.82 |
| Insect-farming equipment OEM | Farming infrastructure | 34% | 52 | −$10.3M | 10.2% | 4.3 y | 0.74 |
| Bioluminescent education kit | Bioluminescent novelty | 51% | 108,696 | −$6.8M | -9.2% | not reached | 0.03 |

> The numbers in this table are **engine-generated** (`generate_manuscript_variables.py`
> emits them to `_generated/variables.json`) and **bound by a regression test**
> (`test_manuscript_business_plan_table_matches_engine`) so they cannot silently
> drift from the code as inputs change.

NPV, payback, and PI use each venture's own discount rate on an illustrative
6-year cash-flow ramp. **Profitability index** (PV of future flows per dollar of
initial outlay) is the discount-rate-aware sibling of NPV: PI > 1 means NPV > 0.
**Payback** is undiscounted years-to-recover, interpolated within the crossing
period.

![](figures/19_business_plan_comparison.png)

<span id="figure-19"></span>
*Figure 19. Three aligned panels compare the archetypal ventures on NPV, IRR spread against a 10% cost-of-capital hurdle, and payback period. The mature biocontrol insectary leads on IRR and payback despite modest growth; capital-heavy plans can return below cost of capital — high gross margin does not rescue a slow, heavy ramp.*

![](figures/20_payback_curves.png)

<span id="figure-20"></span>
*Figure 20. Cumulative cash-flow trajectories per venture (USD millions on y, years from launch on x), with each plan's payback crossing of the zero line marked. The curves show how long each venture stays underwater and how steeply it recovers — the capital-light insectary crosses first, the heavy CPG and robotic-hive plans last.*

### 8.1.1 The Venture Set

The venture set is deliberately broad rather than selective: feed plant, edible
protein brand, beneficial-insect insectary, managed-pollination logistics,
technical-silk biomaterials, insect chitosan byproducts, insect bioactive options,
vector-control program integration, robotic-hive hardware/SaaS, insect-farming
equipment, smart pest monitoring, and bioluminescent education kits. That breadth
prevents the business-plan lane from certifying only the easy sectors while leaving
frontier or infrastructure sectors unmodeled.

## 8.2 What the Unit Economics Say {#sec-08-2}

- **High margin is not enough.** A plan can show attractive gross margin and still
  fail its hurdle if the cash-flow ramp is slow, fixed cost is heavy, or adoption
  remains speculative.
- **Mature operations and frontier options should not be read on the same footing.**
  The mature insectary and monitoring-style businesses are operating models; the
  insect pharma and bioluminescent rows are option-like stress tests with
  speculative inputs.
- **Break-even is the most practical first read.** It translates price, variable
  cost, and fixed cost into the volume a venture must actually achieve before the
  discounted-cash-flow debate matters.
- **Payback and NPV answer different diligence questions.** Payback shows financing
  exposure; NPV and PI show whether the ramp clears the plan-specific cost of
  capital.

## 8.3 Continuing Value and the Terminal-Value Bracket {#sec-08-3}

The headline NPVs above are **deliberately conservative**: they discount only the
six explicit years and assign **zero continuing value** beyond year 5. That is a
floor, not the truth. The opposite extreme is a Gordon-growth perpetuity on the
year-5 flow, which is aggressive because many rows are still ramping rather than
steady-state. The honest move is to report **both bounds** — the same
explicit scenario contrasts the framework uses for Fermi dependence stress (§6.4)
— and read the ceiling as "what an exit-multiple optimist might pay," not a
capacity-anchored derived value.

Two readings matter. First, **the accept/reject verdict can be bracket-dependent**:
some plans that fail the truncated floor clear only when continuing value is
included. Second, **MIRR** reinvests interim cash at the cost of capital, not at
the IRR itself, so it is the honest companion to headline IRR. The `npv_profile()`
method exposes the full NPV-vs-discount-rate curve for any plan, so the breakeven
discount rate is one call away.

> **Reader caution on the discount rates.** The 11–18% rates used here are
> mature/growth-stage cost-of-capital anchors, **not** early-stage venture hurdle
> rates. Pre-commercial, capital-intensive insect ventures of the kind §11.7
> describes (Ÿnsect's >$600M-into-distress; Bolt Threads' wind-down) would often
> be underwritten at a higher hurdle than mature services or software-attached
> operating models. Underwrite to your own stage-appropriate rate using [Figure 24](#figure-24)
> / `npv_profile()`.

![](figures/25_terminal_value_bracket.png)

<span id="figure-25"></span>
*Figure 25. Horizontal bars span each venture's NPV from the truncated floor to the Gordon-perpetuity ceiling, against an NPV=0 line. The truth lies between truncation and perpetuity, not at either extreme: any venture that straddles the cost-of-capital line is bracket-dependent rather than cleanly accepted or rejected by the truncated headline alone.*

![](figures/27_mirr_vs_irr.png)

<span id="figure-27"></span>
*Figure 27. Grouped horizontal bars contrast each venture's headline IRR with its MIRR (interim cash reinvested at the cost of capital, not at the IRR). IRR's reinvest-at-IRR assumption overstates return for the strong performers — the insectary's IRR exceeds its MIRR — so MIRR is the honest companion; for weak performers near the hurdle the order flips and MIRR can exceed IRR, since reinvesting at the cost of capital beats their own low IRR.*

![](figures/24_npv_discount_sensitivity.png)

<span id="figure-24"></span>
*Figure 24. NPV-vs-discount-rate curves for the venture archetypes, one line each, with the NPV=0 hurdle line and each plan's own discount rate marked. The rate where a curve crosses zero is its IRR: the steep, late-crossing ventures (robotic hive, edible CPG) are the most discount-rate-sensitive and break even only below their own cost of capital, while the insectary clears the hurdle with the most room to spare.*

## 8.4 How to Tune a Business Plan {#sec-08-4}

Each plan is a YAML block: `price_per_unit`, `variable_cost_per_unit`,
`fixed_cost_annual` (plain USD), `annual_units`, `discount_rate`, and a
`cashflows_musd` series (USD millions). Change any value and the margin, break-even,
NPV, IRR, payback, and PI recompute. Adding a venture is a new YAML block — no code
change. Pricing and capacity anchors are now cited where available, with their
limits kept visible: BSF meal has a $2,000-3,500/t diet/ROI band but no public
defatted-meal spot index; Rethink's modeled producers still sit above fishmeal
parity; InnovaFeed Decatur is a 60 kt planned-protein capacity that was paused
for 18 months in 2025, not current output; Agronutris' Rethel plan supports
designed conversion capacity but has to be read beside the later
rescue/safeguard report; Protix/Tyson supports live-larvae equivalent scale, not
defatted-meal profitability. Other anchors include cricket protein ~$55/kg
wholesale and Beewise ~$400/mo per 24-colony unit — see
[§99 References](#sec-99).

> **Unit convention.** Price, variable cost, and fixed cost are in plain USD (so
> break-even and operating profit are internally consistent); the cash-flow series
> for NPV/IRR/payback/PI is a separate self-contained series in USD millions.

Some ventures return below their cost of capital on the illustrative ramp, and
every input is an estimate — which is exactly why the next section is a **risk
register and diligence checklist** ([§9](#sec-09)) rather than a
recommendation.

\newpage

# 9. Risk Register and Due-Diligence Checklist {#sec-09}

**Bottom line:** the binding risks are regulatory timing, price parity with
incumbents, and surviving a capital-heavy scale-up — and the recent sector casualties
failed on execution, not on demand.

## 9.1 Cross-Cutting Risks {#sec-09-1}

| Risk | Affected sectors | Severity | Mitigation lens |
| --- | --- | --- | --- |
| **Regulatory pace** (novel food, PAP, GM/gene-drive) | food, feed, vector control | High | Track approvals by jurisdiction; bias to EU-approved categories |
| **Price parity vs incumbents** (soy/fishmeal, synthetics) | feed, biomaterials, silk | High | Fermi substitution-share is the binding variable (§6.2) |
| **Capex intensity / J-curve** | feed, infrastructure, apiculture | High | NPV/IRR with realistic ramp (§8); stage capital to TRL gates |
| **Live-product logistics** (shelf-life, colony health) | biocontrol, pollination | Medium | Service/contract models over product sales |
| **Public acceptance** (disgust, GM) | food, vector control | Medium | Category framing; B2B-first go-to-market |
| **Allergenicity / labeling** | food | High | Verify crustacean, mollusc, dust-mite, feed-allergen, and cross-contact controls |
| **Food/feed contamination & fraud** | food, feed, infrastructure | High | Test substrates, products, kill steps, species identity, and traceability |
| **Worker allergen and bioaerosol exposure** | feed, food, infrastructure | High | Require dust/allergen monitoring, local controls, PPE, and health surveillance in rearing and processing zones |
| **Conditional sustainability proof** | feed, infrastructure, biomaterials | Medium | Require substrate, energy, drying, emissions, and co-product LCA scenarios |
| **Substrate and frass legality** | feed, infrastructure, biomaterials | High | Map each feedstock and co-product to allowed feed/fertiliser rules before counting circular revenue |
| **Frass agronomy and nutrient QA** | feed, infrastructure, biomaterials | Medium | Require batch NPK/contaminant/pathogen testing, stabilized product, crop trials, and rate guidance before counting fertilizer revenue |
| **Nameplate capacity bankability** | feed, infrastructure | High | Treat financing releases and engineering design capacity as upper-bound diligence leads until commissioned output, utilization, unit cost, and offtake are proven |
| **Operating-KPI disclosure gap** | feed, infrastructure | High | Require facility time series for utilization, mortality, yield/feed conversion, batch rejection, automation downtime, offtake, and plant-level LCA before capacity becomes evidence |
| **Governance, welfare & biosecurity** | vector control, infrastructure, novelty products | High | Treat community engagement, organism movement, containment, and welfare controls as product gates |
| **Surveillance workflow validity** | structural pest, biocontrol, vector control | Medium | Tie sensors and AI to IPM sampling, thresholds, records, and operator workflows |
| **Resistance and domain-specific validation** | structural pest, stored-product, heritage | Medium | Validate against bed-bug resistance, phosphine diagnostics, material-safe heritage IPM, and field workflows |
| **Upstream capability immaturity** | pharma, recombinant silk | High | Tech-Tree critical-depth analysis (§5.2) |
| **Grant/philanthropy dependence** | vector control | Medium | Diversify toward public-health contracts |
| **Policy-mediated demand** | vector control, pharma | High | Separate public-health burden from reimbursed or procured revenue |
| **Biological scale-up & execution** | feed, infrastructure, biocontrol | High | Monoculture rearing carries disease/contamination/yield-variance risk that pilot data understates, and plant commissioning routinely slips; demand demonstrated yield *at target scale*, not lab bioconversion |

> **Severities are editorial; the computed companion is §11.1.** The High/Medium
> labels above are a diligence-lead's judgment of likelihood × impact. The
> per-sector **composite risk** ∈ [0,1] in [§11.1](#sec-11-1)
> is the *quantitative* view of the same risk model (maturity + provenance
> confidence). Read the two together — the table names the mechanism, the engine
> scores the magnitude — not as competing rankings. The newest row, biological
> scale-up, is also the real-world graveyard: recent sector distress (a 2023–24
> funding compression, at least one major rearing-scale-up stumble) has been an
> *execution* story, not a market-demand story.

The 2026-07-13 source-dossier pass sharpens two of those risks. First, the feed
price anchor is a diet-economics and modeled-cost band, not a public defatted-meal
spot index; a plant that clears margin at $3,500/t still has to prove it can move
toward the roughly $1,500-1,600/t fishmeal-parity neighborhood. Second, planned
capacity is not operating capacity: Decatur's 60 kt protein plan has to be read
alongside its reported 18-month pause, and Ÿnsect's liquidation coverage is a
hard check on capex optimism.

The 2026-07-13 Perplexity scholarship refresh did not change any market value; it
changed the timing lens. Novel food has a measurable authorization clock — a 2025
analysis of EU applications reports a mean 2.56 years from submission to
publication — so edible-insect ventures need dossier-quality and runway diligence,
not only consumer-acceptance diligence. In vector control, WHO's 2026 Wolbachia
update strengthens the efficacy-to-guidance pathway, but it also reinforces that
near-term capture is public-health implementation, monitoring, and procurement
services rather than a clean private product market.

This US human-food follow-up closes the prose-only gap in the regulatory table.
FDA's general ingredient rule makes intentionally added food components a
food-additive/GRAS question unless another exclusion applies
[FDA-HUMAN-FOOD-INGREDIENT-GRAS-2026], and the North America edible-insect review
maps that rule back to insects as food under the FD&C Act while warning that GRAS
or additive support may be species- and form-specific
[NORTH-AMERICA-EDIBLE-INSECT-REGULATION-2023]. US edible-insect plans therefore
need a regulatory dossier by ingredient and intended use, not only an EU approval,
an allergy label, or a consumer-acceptance survey.

The follow-on scholarship pass sharpens the softer claims. Sustainability is a
conditional LCA result, not an entitlement of the insect category: substrate,
drying energy, nitrogen emissions, and co-product displacement can decide whether
BSF meal actually beats incumbents. Edible-insect adoption is likewise narrower
than the headline suggests: Western consumers respond better to processed and
familiar formats, but willingness-to-try studies do not prove repeat demand. And
biocontrol/pollination value capture is partly an IPM compliance service, because
pesticide timing, drift, bloom-stage restrictions, and managed-pollinator
protection plans shape whether the live biology can perform.

This pass adds one more boundary: EntoTech is not only a technical readiness
story. GM/gene-drive vector control needs phased testing, community and national
biosafety governance, environmental-risk assessment, and post-release monitoring.
Mass-rearing and living-insect products need welfare and containment controls even
where insect sentience remains scientifically unsettled. Biomaterials and
bioactives need clinical and manufacturing evidence by indication, not only
promising material properties.

This Perplexity pass adds the food/feed operating boundary. Edible insects need
allergen diligence, because EFSA frames cross-reactivity with crustacean, mollusc,
and dust-mite allergies as a real warning problem, not a mere consumer-perception
issue. Feed plants need legal substrate diligence, because manure, catering waste,
and other prohibited materials do not become feed-chain inputs just because larvae
can biologically consume them. Frass needs its own treatment and fertiliser-market
gate. And pest-surveillance technology should be tested against the IPM workflow:
identification, sampling design, thresholds, records, and professional response.

The latest Perplexity pass adds two more separations. First, food/feed safety is a
supply-chain control system, not only an approval label: substrate contamination,
kill-step validation, heavy metals, mycotoxins, microbiology, species identity,
and fraud controls belong in the data room. Second, public-health burden is not a
market by itself. Insecticide resistance, dengue climate suitability, and AMR
burden are real pressure signals, but vector-control and AMP revenues still depend
on policy endorsement, procurement, reimbursement, trials, and manufacturable
products.

This pass adds an occupational and containment layer to the mass-rearing story.
FSA's risk profile makes process validation species-, batch-, substrate-, harvest-,
and treatment-specific, not a generic "heat-treated insect" label. The Tenebrio
occupational asthma literature makes worker exposure a plant-design issue: dusty
rearing material, drying, milling, and packaging need allergen controls and health
surveillance. Industrial rearing also has an escape-risk boundary; non-native
species, living products, and high-density farms need containment, quarantine,
monitoring, and response plans before automation scale can be treated as bankable.

The frass refresh narrows another common upside story. Frass can be a real organic
fertilizer and soil-amendment product, but the investable claim is not "free
fertilizer from larvae." Nutrient content, pathogen indicators, trace elements,
and crop response are product- and substrate-specific; mealworm and BSF field
studies support soil-fertility optionality, but also show rate discipline,
stabilization, phosphorus loading, and local crop trials as revenue gates.

This pass adds a second scale-up reality check. Agronutris' Rethel evidence is
useful precisely because it contains both sides of the boundary: official
financing and engineering sources describe a large planned BSF plant and site
rollout, while later rescue/safeguard reporting shows that those announcements
did not by themselves settle financing resilience, utilization, or unit-cost
bankability. Capacity belongs in the model only as a scenario ceiling until the
operator can show commissioned throughput, sold product, gross margin, and
working-capital survival.

This Perplexity operating-KPI pass turns that boundary into a disclosure
checklist. The most useful peer-reviewed source is not another plant announcement:
it is the 2025 critical review arguing that industrial insect-farm evidence is
still sparse, often private, and over-reliant on small-scale studies, with fewer
than a dozen actual-farm Western LCAs available and unresolved mortality,
contamination, and pathogen concerns in waste-fed or high-density systems
[INSECT-FARM-KPI-DATA-GAP-2025]. Therefore the underwriting standard is explicit:
capacity utilization, feed-conversion or product-yield variance, mortality, batch
rejection, automation downtime, offtake, and real substrate/energy LCA move from
"nice to have" to the core evidence package.

## 9.2 Data-Quality Posture (Read This First) {#sec-09-2}

After the 2026-05-29 scholarship-grounding pass the corpus is **mixed-provenance**:
**~3% of sector metrics are FACT** (conservatively scoped to primary/regulatory
sources), with further primary anchors (Gallai, IPBES, USDA, Alltech, FAO) grounding
the Fermi factors and claim ledger — see [§99](#sec-99) and
[`docs/market_research_dossier.md`](../docs/market_research_dossier.md). Vendor
market-research figures stay ESTIMATE with *cited, triangulated* source strings. The
honest consequences:

- **Treat only FACT-tagged anchors as sourced; everything else is a tunable prior.**
  The `provenance_breakdown()` in the corpus reports the live FACT/ESTIMATE/MODEL
  split (rendered in [Figure 18](#figure-18)), and the claim
  ledger (`data/claim_ledger.yaml`) records the basis of every headline number.
- **Vendor market sizes for nascent niches disagree 5–15×.** Where firms diverge,
  the source string names the triangulated range rather than a single number, and
  the tag stays ESTIMATE. Two seed values that were materially wrong were corrected
  this pass (biomedical fibroin $1.8B→$0.3B; maggot-debridement therapy
  $0.25B→$0.015B).
- **The framework's primary value is still structural.** It is correct *machinery*
  for turning assumptions into consistent projections and figures; the FACT anchors
  now ground a growing share of the inputs, and the remaining evidence layer is the
  reader's to supply.

## 9.3 Diligence Checklist by Sector {#sec-09-3}

1. **Replace ESTIMATE with FACT** — drop sourced market size, CAGR, and TRL into
   `sectors.yaml`; flip the tag. Re-run; everything updates.
2. **Validate the Tech-Tree prerequisites** — is the lowest-TRL node in the
   sector's chain actually the binding constraint? (§5.3)
3. **Stress the Fermi binding variable** — for feed, the substitution share; vary
   its band and read the P10/P90 swing (§6.2).
4. **Pressure-test the business plan** — adjust price/cost/ramp; confirm the venture
   survives a bear-scenario CAGR (§7, §8).
5. **Check the claim ledger** — every number used in a decision should resolve to a
   FACT entry before capital is committed.

## 9.4 Methodological Limitations (Read Before Using the Methods) {#sec-09-4}

The analytical methods are honest *machinery*; their outputs inherit the limits of
the inputs:

- **Risk scores are ordinal-ish, not cardinal.** The composite is a weighted blend
  of maturity and provenance-confidence; the weight (`maturity_weight`, default 0.5)
  is a disclosed value judgment, tunable. Read the 2-decimal numbers as tiers, not
  precision, and sweep the weight to check ranking stability.
- **Risk-adjusted allocation overfits noisy inputs** (Michaud). It is one lens;
  equal-weight is the honest anchor (§11.2).
- **Comonotonic stress, not a resolved dependence model** — it is a convex-order upper
  bound for sums with fixed marginals, but not a universal upper bound for every
  quantile-width statistic (§2.5); estimating real factor correlations remains a
  diligence need.
- **The aggregate Monte-Carlo samples sectors independently** (§7.4), so its result is
  one diversification scenario. A fully-correlated cross-sector shock produces a
  **computed 2.63× P10–P90 width ratio** in the current run
  (`aggregate_correlation_widening()`), not an asserted universal widening. The same
  independence honesty applied within Fermi models applies here.
- **Logistic projections hinge on the saturation ceiling K** (= sector TAM in
  `projections.yaml`), an authored assumption — vary it to test sensitivity.
- **Tech-Tree leverage is only as good as the graph edges**, which are authored
  ESTIMATE dependencies; lead with the robust *sectors-unlocked* reach, treat
  betweenness as corroborating.
- **Sustainability claims need their own sensitivity analysis.** The model treats
  circularity as a thesis driver, but LCAs show it is conditional on substrate
  legality, energy mix, drying efficiency, nitrogen-emissions control, and
  co-product displacement. A green market model does not certify a green product.
- **Food authorization is not allergen simplicity.** Edible-insect ingredients can
  trigger cross-reactivity for crustacean-, mollusc-, or dust-mite-allergic
  consumers, and residual feed allergens may travel through the chain. Retail
  adoption and label compliance are separate diligence questions.
- **Approved insect ingredients are still food/feed safety systems.** The hazard
  surface includes substrate contaminants, heavy metals, mycotoxins, spore-forming
  microbes, pathogens, processing controls, storage, species identity, and fraud.
  Treat HACCP and traceability as economic gates, not only compliance paperwork.
- **Plant EHS is not separate from scale-up economics.** Insect-dust exposure can
  be allergenic, and occupational asthma evidence for mealworm work means local
  exhaust, task enclosure, PPE, exposure monitoring, and worker-health surveillance
  belong in capex and operating assumptions for rearing and processing plants.
- **Waste access is not legal substrate access.** BSF and mealworm economics must
  distinguish biological conversion potential from feed-chain permission. A cheap
  input stream can be unusable if it falls into manure, catering-waste, or
  otherwise prohibited material categories; frass revenue also needs treatment and
  contaminant controls.
- **Frass revenue needs agronomic proof, not just legal placement.** Batch NPK,
  trace-element, pathogen, stability, salinity, and crop-response data determine
  whether frass is a premium fertilizer, a local compost substitute, or a costly
  disposal stream. Product claims should be rate- and crop-specific.
- **Nameplate capacity is an option, not revenue.** Financing releases, supplier
  process-design claims, and planned plant tonnage should be discounted until
  commissioning, utilization, product yield, offtake, unit cost, and customer
  solvency are observable.
- **AI pest monitoring needs an IPM endpoint.** Smart-trap accuracy, camera
  models, and IoT coverage are insufficient unless they improve validated
  identification, sampling, thresholding, recordkeeping, routing, or response.
  Treat lab accuracy as a prototype metric until it is field-validated.
- **Structural pests are not one validation problem.** Bed-bug work is a
  resistance-aware public-health IPM problem; stored-product work is a
  commodity, fumigation, and resistance-diagnostics problem; heritage/textile work
  is a preventive-conservation and material-compatibility problem. A generic
  "smart pest" claim should be down-ranked until it names the domain.
- **Resistance and climate are need signals, not revenue proofs.** Insecticide
  resistance and climate-linked dengue suitability make vector-control innovation
  more urgent, but the path to scale runs through WHO policy, national programs,
  local surveillance, procurement budgets, and cost-effectiveness.
- **AMR burden does not de-risk insect AMPs.** WHO's AMR burden and pipeline gap
  justify discovery, but each candidate still needs pathogen targeting, toxicity,
  stability, delivery, manufacturing, resistance, and reimbursement evidence.
- **Governance is not downstream of efficacy for self-dispersing organisms.**
  For GM/gene-drive vectors, community engagement, environmental-risk assessment,
  biosafety law, and post-release monitoring are part of readiness, not a launch
  checklist after the science works.
- **Welfare uncertainty is a diligence risk.** The evidence does not prove pain
  across every insect and life stage, but it is strong enough to require
  husbandry, density, killing-method, and containment assumptions in mass-rearing
  and living-product plans.
- **Containment is an operating system, not only a permit.** Industrial insect
  rearing can create escape and invasion risk when non-native or high-volume
  species are moved without facility containment, quarantine, post-entry
  monitoring, and incident response.
- **Test coverage proves computation, not model validity.** A green no-mocks suite
  above the ≥90% coverage gate shows the code computes what was specified — not that
  the specification (the seed assumptions) is correct. Likewise a *sourced* figure
  (FACT tag) means the citation supports the number, not that the number is the
  market's true value.

## 9.5 What Would Falsify the Thesis {#sec-09-5}

The central thesis (Executive Summary) — that feed/food/infrastructure capture the growth while
biocontrol/pollination provide the cash base — is falsified if: (a) feed/food
substitution shares stay below the bear band (regulatory, cost, or LCA-value
failure), (b) the mature sectors' margins compress below the cost of capital, or
(c) edible-insect products show only trial curiosity without repeat purchase in
processed formats. These are testable by editing the corresponding YAML and
re-running, then replacing the remaining adoption priors with retail and operating
data when available.

## 9.6 Competitive Moats and Value Capture {#sec-09-6}

The Tech-Tree leverage metric (§5.3) measures how many sectors a capability
*unlocks* — its **reach**. It says nothing about whether the company doing the
unlocking can **defend** the resulting margin. These are different axes, and
conflating them is the most common error in a platform thesis: mass-rearing is the
highest-*leverage* node in the graph **and** one of the lowest-*moat* activities in
it — it is picks-and-shovels infrastructure that competes on capex efficiency, not
a monopoly. An investment committee will ask of every sector: *who captures the
margin, and what stops it being competed to zero?*

| Sector | Dominant moat type | Who captures the margin | Durability |
| --- | --- | --- | --- |
| Insect feed | Feedstock access · regulatory approvals · offtake contracts (NOT rearing itself) | Whoever locks low-cost waste feedstock + a feed-major offtake | Low–Med — commodity meal, thin margins (§8) |
| Edible food | Brand · channel · novel-food approval | The consumer brand, if it survives the disgust barrier | Med — brand can hold a premium |
| Biocontrol | Living-product logistics · IPM service relationships · registrations | Incumbent insectaries (Koppert/Biobest) via cold-chain + agronomy | Med–High — perishable product is hard to ship/copy |
| Managed pollination | Colony health ops · grower relationships | Pollination contractors; fee capture is small vs crop value (§4.4, §6.1) | Low — commoditized service |
| Sericulture / recombinant silk | Strain/protein IP · fermentation know-how | Recombinant-protein licensors (Spiber/AMSilk) | Med–High *if* scale-up clears |
| Vector control | Regulatory approval · gene-drive IP · public-health relationships | Approved-platform owners (Oxitec/WMP) | High but grant-dependent |
| Apiculture / smart-trap | Data network effects · hardware switching cost | The platform with the largest sensor install base | Med — software-like once installed |
| Pharma / bioactives | Clinical data · patents | The molecule owner | High but distant (TRL 5) |
| Infrastructure (picks & shovels) | Engineering IP · install base | Equipment OEMs | Low–Med — sells into others' capex |

The synthesis caveat that follows from this: the sector where growth, sensitivity,
and leverage converge (**feed**, §11.4) is *not* the sector with the strongest moat
or the best modeled unit economics (Biological Control & Beneficial Insects,
IRR 24% in §8). Growth-leverage and defensible
return-on-capital point to different places — the reconciliation is temporal,
treated in [§12](#sec-12).

## 9.7 Regulatory Timeline as the Binding Clock {#sec-09-7}

Regulation is named the top cross-cutting risk (§9.1) *and* the binding driver for
three of the highest-conviction sectors — so the value inflection for feed, food,
and vector control is often a regulatory **date**, not a market trend. The map of
where the clock currently stands:

| Category | Jurisdiction | Status | Next gate |
| --- | --- | --- | --- |
| Insect PAP in feed | EU | **Yes** — aquaculture (2017); poultry & swine (2021) | Ruminant feed (blocked by BSE/TSE rules) |
| Insect protein in feed | US | AAFCO-defined for some species/uses; BSF in poultry advancing | Broader species/use approvals |
| Novel food (human) | EU | **Yes** — house cricket, mealworm, migratory locust (2021–23) | Additional species dossiers in queue |
| Novel food (human) | US | Food-additive/GRAS basis required by ingredient and intended use | No blanket category approval; species/form dossier and GMP/labeling proof |
| GM mosquito | US/BR | **Yes** — limited deployments (Oxitec) | Scaled, multi-state authorization |
| Wolbachia replacement | Global | **Deployed** — epidemiological impact recognized by WHO's advisory process | WHO guideline recommendations anticipated in late 2027 |
| Gene drive | Global | **No** — no commercial framework anywhere | Governance regime must exist first |

The practical diligence rule: bias capital toward EU-approved categories (where the
gate has already cleared) and treat any thesis hinging on a *future* approval —
ruminant PAP, US novel-food, WHO-backed vector-program procurement, gene-drive —
as carrying binary or step-function regulatory risk that the smooth CAGR
projections do not show.

\newpage

# 10. Frontier Technologies and Speculative Insect Applications {#sec-10}

**Bottom line:** these are mapped hypotheses, not forecasts — the discipline is to
name the one thing that would kill each idea and run a cheap experiment against it
before assigning any dollar value.

This section maps the **emerging edge** of EntoTech: technologies whose mechanism
is plausible but whose efficacy and market are **unproven**. They are carried in
the corpus at `confidence: speculative` and low TRL, and are visually ringed in red
in the Tech Tree. Treat everything here as a **hypothesis to be tested**, not a
forecast. The framework includes them so the speculative frontier is mapped on the
same commensurable axes as the established sectors — and so a reader can stress
each idea by editing one YAML value.

**The one rule that governs this tier: do not Fermi-size unproven physics.** A Fermi
estimate ([§6](#sec-06)) is only honest when every factor is something
you can actually reason about — a feed tonnage, a price, an adoption share. When the
*mechanism itself* is in doubt (does an electromagnetic field move pollen at field
scale? does acoustic energy suppress a termite colony through a wall?), multiplying
that unknown by an addressable-market figure produces a number with a confident
decimal point and no meaning — the precision is entirely manufactured by the
arithmetic. So the framework deliberately sizes a frontier idea **only after its
mechanism clears a viability bar**, and refuses to put a market band on the ones that
haven't. Acoustic abatement gets a (wide, speculative) Fermi band because its
mechanism is at least plausible and the binding uncertainty is *adoption*; EMF tree
pollination gets *no* band, because its binding uncertainty is *physics*, and a market
size for a possibly-impossible effect would be false precision dressed as analysis.
The distinction between "we don't know if people will buy it" and "we don't know if it
works at all" is the line this tier is built to hold.

![](figures/03_tech_tree.png)

*Figure 3. Layered capability dependency diagram (DAG; foundational left → product right), node color = TRL, frontier nodes red-ringed. Every sector traces back through bioprocessing to shared mass-rearing roots: an upstream improvement propagates across the portfolio, and an upstream bottleneck caps multiple sectors at once.*

![](figures/09_trl_readiness.png)

<span id="figure-09"></span>
*Figure 9. Histogram of tech-tree capability counts by TRL, with the frontier band (TRL ≤ 3) shaded. The foundational layer is mature (TRL 7–9) while pharma and gene-edit nodes cluster low: the near-term ceiling is set by these low-TRL upstream capabilities.*

## 10.1 Acoustic and EMF Abatement of Termites and Ants {#sec-10-1}

**Idea.** Suppress or repel wood-destroying insects (subterranean and drywood
termites, carpenter ants) using acoustic energy or electromagnetic fields instead
of chemical fumigation. **Status (TRL 2).** Insects sense substrate vibration and
some EMF; lab and niche-device evidence exists, but **field efficacy at structural
scale is unproven** and the category carries real false-promise/snake-oil risk.
FTC's ultrasonic-device warnings are the practical diligence gate: efficacy
claims need scientific evidence, not a device category label [FTC-ULTRASONIC-2001].
Microwave termite research supports a high-energy thermal mechanism, but flags
energy consumption as a drawback; electromagnetic-induction termite work is
monitoring/detection evidence, not treatment evidence
[SCI-REP-MICROWAVE-TERMITE-2020][APPL-SCI-TERMITE-EM-DETECTION-2023]. **Why it matters.** If it works, it is a
non-toxic, in-place alternative to tenting/fumigation — a large, chronic,
high-willingness-to-pay problem (termite damage alone runs into billions of dollars
of structural loss annually). The Fermi model (§6) sizes a *speculative* addressable
revenue at a ~$360M point with a wide P10–P90 band
(~$0.3B–$1.9B), dominated by
the adoption-share assumption.

![](figures/11_frontier_fermi.png)

<span id="figure-11"></span>
*Figure 11. Seeded Monte-Carlo histogram of a speculative acoustic/EMF termite-abatement market (USD billions) with P10/P50/P90 markers. The width is the message: an estimate dominated by an unvalidated adoption assumption is a hypothesis, not a forecast.*

### 10.1.1 Other Non-Agricultural Pest Problems

The question "what are other non-ag pest problems?" maps the rest of sector 11:

| Domain | Pests | Why it is a tech opportunity |
| --- | --- | --- |
| **Wood-destroying** | Termites, carpenter ants, powderpost beetles | Structural damage; non-toxic in-situ treatment demand |
| **Urban / public-health** | Cockroaches, bed bugs, fleas, ticks | Indoor chemical restrictions; detection-hard infestations |
| **Stored-product** | Weevils, flour beetles, Indian-meal moths | Food-supply loss; residue-free protection needed |
| **Textile / heritage** | Clothes moths, carpet beetles | Museums, archives, high-value textiles — non-chemical only |
| **Structural-pest monitoring** | (all of the above) | IoT smart traps + CV ID = the *mature* slice of sector 11 |
| **Invasive species** | Spotted lanternfly, emerald ash borer, fire ants | Biosecurity contracts; rapid-response surveillance |

The mature, fundable entry point is **IoT smart-trap monitoring** (TRL 6) — the
near-term revenue while acoustic/EMF abatement matures (or doesn't).
This is also the regulatory-safe claim boundary: monitoring and documentation can
be sold on detection, response time, and compliance, while any assertion that a
device *prevents, destroys, repels, or mitigates* pests moves into pesticide/device
substantiation territory. The diligence question is therefore not "is there a
sensor?" but "does the seller claim control, and is that claim backed by competent
field evidence?"

Within that mature monitoring slice, the validation endpoint changes by domain.
Bed-bug work has to be resistance-aware public-health IPM, not spray-only service
[EPA-BED-BUG-IPM-2025]. Stored-product work has to specify the phosphine-resistance
assay and commodity context before resistance claims are trusted
[STORED-GRAIN-PHOSPHINE-RESISTANCE-2024]. Heritage/textile work has to support
preventive conservation: trap maps, quarantine, microclimate, housekeeping, and
object-safe non-chemical treatments [MUSEUM-HERITAGE-IPM-2015]. The common
software opportunity is workflow evidence; the control method is domain-specific.

## 10.2 EMF and Fluctuating-Field Tree Pollination {#sec-10-2}

**Idea.** Enhance or substitute pollination using electromagnetic or fluctuating
electrostatic fields. **Status (TRL 1 — most speculative node in the tree).** There
is genuine science on electrostatics and pollen transfer (charged pollen, bee
electroreception), but **field-scale "EMF pollination" of trees is unproven and may
not be physically viable** at useful scale. It is included as a deliberately
low-confidence node to show how the framework holds a long-shot honestly: TRL 1,
`confidence: speculative`, enabling `managed_pollination`. If validated it would be
disruptive to a $2.5B managed-pollination market; the honest base case is that it
does not pan out. **Binding uncertainty → cheap test:** physical viability — a
bench measurement of field-induced pollen transfer per flower vs. an insect-visit
control, before any field trial. (Not separately Fermi-sized: with viability
unproven, a market band would be false precision.)

## 10.3 Phototactic Light-Guiding of Moths {#sec-10-3}

**Idea.** Exploit moth phototaxis to **guide** nocturnal moths — away from crops or
structures (pest management) or toward target trees (moths are significant nocturnal
pollinators). **Status (TRL 3).** Phototaxis is well established; *controlled,
selective guidance* with tuned wavelengths/patterns is early-stage. It bridges two
sectors in the Tech Tree (`enables: structural_pest_control, managed_pollination`),
which is exactly the cross-sector leverage the framework is built to surface.
**Binding uncertainty → cheap test:** selectivity — a small enclosure trial measuring
whether tuned wavelengths redirect target moths *without* disrupting non-target
nocturnal pollinators, before any open-field deployment.

## 10.4 Bioluminescent Insects as Living Light ("Bulbs-as-Pets") {#sec-10-4}

**Idea.** Bioluminescent insects (or engineered bioluminescent cultures) sold as
ambient "living light", novelty pets, and educational kits. **Status (TRL 2–3).**
Natural bioluminescence (fireflies) and engineered bioluminescence (lab-demonstrated)
exist, but a **product-grade, welfare-acceptable, biosafe living-light product is
unproven**. Sector 12 carries it as frontier with a small speculative market and a
genuine risk register (engineered-organism biosafety, animal-welfare optics, thin
willingness-to-pay). It anchors the **consumer-facing** edge of EntoTech, which is
otherwise almost entirely B2B. **Binding uncertainty → cheap test:** willingness-to-pay
and welfare-acceptability — a small pre-sale / landing-page test of price and demand
for a living-light product, before any engineered-organism investment.
The welfare term is not decorative: peer-reviewed insect-pain reviews support a
precautionary diligence posture without proving pain across every insect and life
stage [INSECT-PAIN-REVIEW-2022]. A credible product therefore needs husbandry,
containment, end-of-life, and organism-permission evidence in parallel with demand.

## 10.5 How to Treat Frontier Claims {#sec-10-5}

Every figure and number here is `speculative`-tagged. The disciplined use is:
**pick the binding uncertainty** (for acoustic abatement, adoption share; for EMF
pollination, physical viability) and design a cheap experiment against it before
assigning any weight. The framework's job is to keep these honestly on the map and
re-derive their implied numbers the instant a real data point arrives.

\newpage

# 11. Portfolio Construction and Capital Allocation {#sec-11}

**Bottom line:** the growth is concentrated (three sectors supply over half of it),
but on estimated inputs equal-weight is the honest default — the clever allocator
mostly overfits its own assumptions.

Treating the 12 sectors as an investable set, this section combines their
risk/return profiles into capital-allocation views. All figures are
ESTIMATE/MODEL — illustrative allocation *machinery*, not advice.

## 11.1 Risk-Return Map {#sec-11-1}

`sector_risk_return()` assigns each sector a **composite risk** ∈ [0,1] (half from
maturity = (9−TRL)/8, half from the market metric's provenance confidence) and a
**return** = CAGR. Plotting return against risk with bubble = market size reveals
the structure: mature sectors (biocontrol, pollination) cluster at low risk /
moderate return; frontier sectors (bioluminescent novelty) sit at maximal risk;
insect feed offers the best **return-per-risk** of the large markets.

![](figures/13_risk_return.png)

<span id="figure-13"></span>
*Figure 13. Scatter of composite risk (x) versus return CAGR (y), bubble area = 2024 market, frontier sectors red. Insect feed offers the best return-per-risk among the large markets; mature sectors cluster low-risk/moderate-return; frontier sectors sit at maximal risk.*

![](figures/16_risk_heatmap.png)

<span id="figure-16"></span>
*Figure 16. Twin heatmaps with sectors as rows (sorted by composite risk): a left return column and a right block of maturity-, confidence-, and composite-risk columns. The return column uses its own high-is-good scale while the risk block uses low-is-good scale, so green = better in BOTH panels — high return and low risk both read green — letting the safest, highest-return sectors be spotted at a glance.*

## 11.2 Capital Allocation Under Risk Floors and Caps {#sec-11-2}

`portfolio_allocation()` produces weights (summing to 1) under three policies:

- **risk-adjusted** (weight ∝ return / risk) — a Sharpe-like lens; rewards growth
  per unit of risk. Insect feed (~21%), edible insects (~16%), and biocontrol
  (~14%) receive the largest weights, but **all twelve sectors are funded** (min
  ~3%). Two guards keep this honest: an **additive risk floor** (irreducible
  execution+market risk no venture escapes) stops the two TRL-9, high-confidence
  sectors whose composite risk is *exactly* zero from absorbing ~100% of the
  capital, and a **max-weight cap** (35%) with proportional redistribution prevents
  any single bet from dominating. **Caveat (Michaud):** even so, Sharpe-style
  weighting is an *error-maximizer* on noisy estimated inputs — with ESTIMATE
  returns and no real covariance matrix these weights overfit the assumptions. Treat
  this as *one lens*, not an "optimal" portfolio; **equal-weight is the honest
  anchor**.
- **equal** — uniform; the honest baseline when inputs are estimates.
- **market-cap** — weight ∝ 2024 market; concentrates in sericulture/biocontrol.
  Note: for pre-revenue frontier sectors a "market cap" is only loosely defined.

`portfolio_expected_returns()` makes the three policies comparable on one axis —
blended expected CAGR of **17.1% (equal)**, **14.1% (market-cap)**, and **19.4%
(risk-adjusted)**. The risk-adjusted lens buys ~2.3 points of blended growth over the
equal-weight anchor by tilting into high-return/low-risk sectors — but on noisy
ESTIMATE inputs (the Michaud caveat) that edge is exactly what overfits, which is why
**equal-weight remains the honest baseline**.

`corpus_risk_return_frontier()` reports the risk-adjusted portfolio's blended return
(19.4%) against its **capital-weighted composite-risk score of 0.36**. Note what this
is and is *not*: the composite risk is a **deterministic quality score** (a blend of
maturity (9−TRL)/8 and provenance confidence), **not a return volatility**. It has no
variance, so the Markowitz diversification formula does **not** apply — splitting
capital across two equally-immature sectors does not reduce maturity risk, and a
"diversified" √Σwᵢ²riskᵢ² bound here would be a category error (a meaningless artifact
of squaring weights, not real risk reduction). The only meaningful aggregation of a
quality score is its capital-weighted average. The *genuine* diversification bracket —
where there is real CAGR variance to diversify — is the Monte-Carlo vs scenario-fan
band in §11.5, which is statistically sound.

**Concentration.** `market_concentration()` reports a Herfindahl index of **0.14**
(normalized 0.06) — an **effective ~7.3 equal-size sectors** out of 12, with the
largest (sericulture) at a **27% share**. The 2024 landscape is *diversified*, not
dominated; the concentration the analysis flags is in *growth* (§11.4), not in
*current market size*.

## 11.3 Sector Attractiveness Composite Score {#sec-11-3}

`sector_attractiveness()` collapses return and risk into a single tunable score ∈
[0,1]: `score = w·normalized_return + (1−w)·(1−risk)`. Return is normalized against a
**fixed reference band** `[0, 35%]`, not the live sample min/max — so a sector's
score is a stable property, not an artifact of which other sectors happen to be in
the set (adding a frontier sector no longer rescales everyone). It ranks **Insect
Feed (0.79)** and **Edible Insects (0.73)** at the top — high growth at
still-moderate risk — followed by **Biocontrol (0.60)**, **Infrastructure (0.56)**,
and **Managed Pollination (0.55)**. The lowest scorers are **Sericulture (0.39)** and
**Insect Pharma (0.38)** — not because growth is absent but because low TRL or low
provenance-confidence drives risk up (Bioluminescent Novelty scores 0.42 on 25% CAGR
precisely because its risk is high). The weight `w` is the dial: set it high to chase
growth, low to favour proven markets.

> **This score is a judgment, not an objective ranking.** It encodes two explicit
> choices — `return_weight` (default 0.5, return vs safety) and `maturity_weight`
> (default 0.5, the maturity-vs-provenance split inside risk) — applied to inputs
> that are themselves mostly ESTIMATE. Different weights reorder the table. It is a
> transparent, tunable heuristic for *triage*, not a derived truth; the weights are
> arguments to the function precisely so the reader can substitute their own.

![](figures/21_sector_attractiveness.png)

<span id="figure-21"></span>
*Figure 21. Horizontal bars rank sectors by a tunable composite attractiveness score (balanced return versus risk, 0–1), frontier sectors colored red and each bar annotated with its CAGR and risk. The frontier sector ranks below the high-CAGR leaders because risk, not growth, dominates the weighting; the lowest scorers are low-TRL/low-confidence established sectors — this is a triage ordering, not a verdict on truth.*

## 11.4 Where the Growth Actually Comes From {#sec-11-4}

`growth_contribution()` decomposes the 2024→2035 aggregate expansion into per-sector
dollar growth. It is concentrated: **Insect Feed alone supplies ~23%** of total
corpus growth, with Edible Insects (~15%) and tech-enabled Structural Pest Control
(~13%) next — together **over half** the expansion. `aggregate_cagr_sensitivity()`
corroborates this from the other side: a +1-percentage-point CAGR surprise in Insect
Feed adds ~$2.0B to the 2035 aggregate — the largest single-sector lever, ahead of
Sericulture (~$1.5B) and Edible Insects (~$1.4B). Growth share and sensitivity
together tell you which assumptions the whole-portfolio result actually rides on.

![](figures/22_growth_waterfall.png)

<span id="figure-22"></span>
*Figure 22. Waterfall stepping from the 2024 aggregate market up through each sector's 2024→2035 growth contribution to the 2035 total (USD billions). A few sectors supply over half of the expansion — the 'twelve sectors' framing overstates how diversified the growth actually is.*

![](figures/32_aggregate_cagr_sensitivity.png)

<span id="figure-32"></span>
*Figure 32. Horizontal tornado bars rank sectors by how much a one-percentage-point CAGR surprise moves the total 2035 corpus market, all else held constant. The chart separates growth share from sensitivity: the largest existing markets and the fastest growers are not always the same assumptions the aggregate forecast rides on most.*

## 11.5 Aggregate Portfolio Uncertainty {#sec-11-5}

Two complementary corpus-level views bracket the 2035 outcome. The
**scenario fan** (`aggregate_scenario_band()`) sums every sector's deterministic
bear/base/bull band: ~$50B (bear) · $114B (base) · $223B (bull). The
**Monte-Carlo aggregate** (`aggregate_projection_mc()`) samples every sector's CAGR
and sums — its band is *narrower* than the scenario fan because independent sampling
diversifies away correlated shocks (the within-vs-cross independence caveat, §2.5,
§9.4). Read the scenario fan as the honest *wide* bracket and the Monte-Carlo P10–P90
as a *diversification scenario*, not a calibrated lower bound; the unknown dependence
structure remains unresolved.

![](figures/23_aggregate_scenario_fan.png)

*Figure 23. Corpus-level bear/base/bull scenario fan for the aggregate market to 2035, summing the per-sector bands with no diversification credit. This honest wide bracket is wider than the diversified Monte-Carlo ([Fig 14](#figure-14)) precisely because it treats the scenarios as correlated across sectors.*

![](figures/14_aggregate_mc.png)

*Figure 14. Corpus-level Monte-Carlo histogram of the 2035 aggregate market (USD billions) with P10/P50/P90 markers and the deterministic base point overlaid. The base point sits inside a wide band; because sectors are sampled independently this is a diversified scenario, not a universal lower bound on every spread statistic (cf. Figs [17](#figure-17), [23](#figure-23)).*

## 11.6 How to Use the Portfolio Outputs {#sec-11-6}

These weights are a **starting prior**, not a recommendation. The honest workflow:
(1) replace ESTIMATE market/CAGR figures with sourced FACTs (§9.3); (2) re-run —
the allocation updates automatically; (3) overlay your own risk tolerance by
tuning `maturity_weight` (the maturity-vs-provenance risk split). Because every
input is configurable, the allocation is a living function of your assumptions, not
a fixed table.

## 11.7 Exit Landscape and Comparables {#sec-11-7}

Allocation is only half the return equation; an investment committee asks equally
hard *how the capital comes back*. The honest picture for EntoTech:

- **The sector is venture- and strategic-funded, not IPO-proven.** No pure-play
  insect-technology company has delivered a large public-market exit. Liquidity to
  date is private rounds and strategic partnership, not listing.
- **The likely exit is strategic acquisition by feed/ag/ingredient majors.** The
  partnership pattern already points the way — ADM is InnovaFeed's industrial
  partner; the natural acquirers of insect-feed scale are the incumbents whose
  fishmeal/soy supply it substitutes.
- **The cautionary comparables are real and recent.** Bolt Threads wound down its
  consumer (Mylo/recombinant-silk) business after years of funding — a direct
  warning for the recombinant-silk thesis (§4.5). Ÿnsect, long the best-capitalized
  feed player (>$600M raised), entered well-publicized financial distress during the
  2023–24 funding compression. These are **execution and capital-intensity**
  outcomes (§9.1 biological-scale-up row), not demand failures — which is precisely
  why the model's high-margin, capital-heavy plans (robotic-hive, edible CPG) carry
  negative NPV at their hurdle rates (§8).
- **Diligence implication:** underwrite to a strategic-acquisition exit at a
  revenue or capacity multiple, not an IPO, and stress the financing path through a
  multi-year J-curve — the bet is as much *survival to scale* as *market growth*.

\newpage

# 12. Conclusion — What the Framework Changes {#sec-12}

**Bottom line:** growth, sensitivity, and capability-leverage all converge on
mass-rearing-fed feed and food — so the operator's first capability dollar and the
investor's first market dollar want the same place — while the durable cash and the
defensible margins sit elsewhere, and the whole thing is a re-runnable instrument, not
a fixed report.

EntoTech is best understood not as a dozen separate markets but as a **single
circular-bioeconomy platform** with shared roots. The Tech Tree makes the shared
foundation explicit, and the leverage analysis now *quantifies* it: `mass_rearing`
unlocks all 12 sectors and carries the highest betweenness centrality — the single
capability whose improvement propagates furthest.

That platform claim now has a harder boundary: circularity is engineered, not
assumed. The same `mass_rearing` node can be a low-impact upcycling engine or an
energy- and nitrogen-burdened protein factory depending on substrate permissions,
drying energy, emissions control, and co-product displacement. The thesis is
therefore strongest where the capability graph and the LCA graph point to the same
operator: low-cost residual substrate in, useful protein/oil/frass out, with the
process evidence to prove it. The legal graph matters too: a substrate stream that
larvae can digest is not automatically a feed-chain input, and frass becomes
revenue only after regulated treatment, nutrient QA, stabilized product form, and
crop-specific market acceptance.

Scale-up has the same structure. A supplier-built nameplate plant and a financing
release are evidence that an industrial option exists, not that the output is
bankable. The feed/infrastructure thesis should now read capacity announcements
as scenario ceilings until commissioned throughput, utilization, product yield,
unit cost, offtake, and working-capital survival are observable.

The same logic applies to biological governance. Technologies that move living
organisms through farms, homes, or ecosystems do not scale on engineering
readiness alone: welfare practice, organism containment, community engagement,
national biosafety law, and post-release monitoring become part of the commercial
artifact.

Food and sensing claims now carry the same burden of specificity. Edible-insect
approval must be paired with allergen warning, cross-contact, and residual-feed-
allergen controls; Western adoption is not the only food-sector bottleneck.
Approved insect ingredients also need contaminant, microbiology, kill-step,
traceability, and fraud controls. Smart pest technology is strongest when it
improves validated IPM workflows — detection, sampling, thresholds, records,
routing, and response — not when it is sold as AI substitution for inspection or
licensed judgment.

The highest-need frontier markets now have a clearer revenue boundary.
Insecticide resistance, climate-linked dengue suitability, and AMR burden make
the vector-control and insect-pharma problems more urgent, but they do not turn
burden into revenue automatically. For vector control, the conversion mechanism is
WHO/national-policy adoption and procurement; for insect AMPs, it is a
pathogen-specific drug program with feasible toxicity, delivery, stability,
manufacturing, and reimbursement.

The quantitative picture (mixed-provenance — ~3% of sector metrics FACT plus primary anchors in the Fermi/ledger, rest ESTIMATE/MODEL, tunable):

- A **~$22.4B** aggregate market in 2024 growing to
  **~$114.1B** by 2035 on the uncapped-CAGR *upper rail*
  — a ~5× expansion concentrated in feed, food, infrastructure, and tech-enabled
  non-agricultural pest control. That rail exceeds the sum of sector TAMs ($99.5B);
  the TAM-respecting figure is ~$88.3B (§7.1). The corpus-level
  Monte-Carlo brackets the point with an explicit P10–P90 band.
- A **mature cash base** (biocontrol, pollination — TRL 9) funding **high-growth
  bets** (feed at 28% CAGR, best return-per-risk of the large markets).
- **Early optionality** in pharma and vector control, gated by upstream capability
  maturity that the Tech Tree's critical-depth and leverage analysis expose.
- A mapped **frontier tier** (acoustic/EMF abatement, EMF pollination, phototactic
  guidance, bioluminescent novelty) carried honestly at `confidence: speculative`.

But the deeper deliverable is the **framework itself**. Beyond the per-object
engines it now carries a **portfolio-analysis layer** — composite risk scoring,
risk-adjusted capital allocation, corpus-level aggregate Monte-Carlo, CAGR-vs-
logistic bracketing, Tech-Tree leverage metrics, and comonotonic dependence-stress
comparison that turns the independence caveat into a computed scenario pair. Every
method is tested against hand-checked properties; 33 figures render deterministically
from the data (including a provenance dashboard of the live FACT/ESTIMATE/MODEL mix).

Because every number lives in provenance-tagged YAML and every calculation is
tested, this is a **falsifiable, re-runnable instrument**, not a static report. The
honest posture — sourced FACT anchors plus triangulated ESTIMATE priors, a claim
ledger bound to the engine, a clean FACT-swap contract, a provenance watermark on
every figure, an explicit speculative tier, and uncertainty bands that bracket
rather than assert — is what makes it trustworthy as scaffolding for real diligence.

## The One Non-Obvious Synthesis

The whole analysis produces a single counter-intuitive result worth stating plainly:
**the EntoTech opportunity is more concentrated than the "twelve sectors" framing
suggests, and the concentration and the leverage point at the same place.** Three
sectors — feed, food, and tech-enabled pest control — supply over half of all
2024→2035 growth (§11.4), the single highest-CAGR sector (feed) is also the largest
aggregate-sensitivity lever (§11.5), and the capability that unlocks the most
sectors (`mass_rearing`) sits at the root of the very same value chain (§5). Growth,
sensitivity, and capability-leverage all converge on **mass-rearing-fed feed/food**
— so an operator's first dollar of capability investment and an investor's first
dollar of market exposure want to go to the *same* place. That coincidence is the
investable thesis; the rest of the portfolio is diversification and optionality
around it.

One caveat sharpens this thesis rather than softening it: the sector where growth,
sensitivity, and leverage converge (feed) is **not** the sector with the best
modeled unit economics. The biocontrol insectary posts the best near-term IRR
(24%) and profitability index
(1.47, §8), while BSF feed is a
37%-margin commodity play
(IRR 13%) — and mass-rearing, the highest-*leverage* node,
is also one of the
lowest-*moat* activities in the graph (§9.6). Growth-leverage and defensible
return-on-capital point to *different* places. The reconciliation is **temporal and
structural**: biocontrol's mature cash funds the wait for feed's volume-driven margin
expansion, and the defensible value in feed sits in feedstock access, regulatory
approvals, and offtake contracts (§9.6) — not in the rearing the leverage metric
rewards. The thesis is a bet that scale economics and moats arrive *later* in feed
than the growth curve alone implies.

## The Bets, Named

- **Highest conviction:** Insect-Based Animal Feed — top attractiveness score (0.79),
  fastest CAGR (28%), largest aggregate lever, on already-commercial (TRL 8)
  technology. The mature **biocontrol** insectary is the cash-generative anchor that
  funds the wait (best near-term IRR 24% /
  payback 3.2 y, §8) — note the conviction
  rests on *future* scale economics and moats (§9.6), not on today's commodity margins.
  The binding test of that wait is price parity: an experience-curve model (§6.6) puts
  insect-meal/fishmeal parity at **~2031** under a 15% learning rate —
  the dated milestone the feed thesis should be underwritten against.
- **Highest claim-boundary risk:** sustainability and adoption. The feed thesis
  needs legal substrate classification, LCA proof under the plant's real substrate
  and energy mix, frass compliance plus agronomic proof, and commissioned capacity
  evidence that survives financing stress, while the food thesis needs repeat
  purchase in processed/familiar formats plus allergen labeling and cross-contact
  controls. Neither is solved by a favorable category narrative.
- **Highest governance risk:** self-dispersing and living products. GM/gene-drive
  vector control, large-scale mass rearing, and consumer living-insect products
  need governance and welfare evidence before technical efficacy can become
  investable scale.
- **Highest burden-to-revenue gap:** vector control and insect pharma. Resistance,
  climate suitability, and AMR are real burden signals, but value capture waits on
  policy endorsement, procurement, clinical translation, and reimbursement.
- **Highest risk / lowest conviction:** the **frontier tier** — acoustic/EMF
  abatement and engineered bioluminescence — carried honestly at
  `confidence: speculative` with no market data; treat as cheap-experiment options,
  not allocations.

## Next Steps for Evidence, Models, and Deployment

1. **Ingest sourced figures** from the literature review into `data/*.yaml`
   (FACT-tag them); the framework absorbs them with zero code change.
2. **Convert regulation into dated milestones** — underwrite edible-insect food
   plans against EU dossier submission-to-publication timing and US ingredient-
   by-ingredient GRAS or food-additive support, and vector-control plans against
   WHO guidance/procurement gates rather than smooth CAGR alone.
3. **Add plant-level LCA and retail-velocity gates** — require real substrate,
   energy, drying, emissions, and co-product assumptions for feed, and repeat
   purchase plus allergen, microbiology, contaminant, and traceability evidence
   by processed product format for food.
4. **Replace nameplate capacity with operating evidence** — collect plant-level
   commissioned throughput, utilization, mortality, feed-conversion or product
   yield variance, batch rejection, automation downtime, offtake, gross margin,
   plant-level LCA, working-capital runway, and rescue/restructuring history
   before treating capacity announcements as revenue.
5. **Add governance and welfare gates** — specify community engagement,
   environmental-risk assessment, post-release monitoring, husbandry, killing
   method, and containment controls before treating living-organism scale as
   engineering-complete.
6. **Validate smart-pest workflows** — measure AI/IoT traps against field
   identification quality, false positives/negatives, action thresholds,
   recordkeeping, routing, and operator response time.
7. **Map burden to payer pathways** — tie vector-control resistance/climate
   indicators to procurement channels, and tie insect AMP candidates to
   WHO-priority pathogens with route, toxicity, stability, manufacturing, and
   reimbursement gates.
8. **Test the frontier binding uncertainties** — design cheap experiments against
   acoustic-abatement adoption and EMF-pollination physical viability (§10.5).
9. **Estimate factor dependence** and replace the independent/comonotonic stress pair
   with a calibrated dependence model when evidence supports one.
10. **Render to PDF** for distribution as a diligence pack.

\newpage

# 13. Glossary of Provenance, Market, Risk, and Biology Terms {#sec-13}

Terms and metrics used throughout this document, with where each is defined or
computed in the framework. Entries are grouped by theme; a non-specialist can read
this section first as an orientation. Related terms mentioned within an entry are
shown in *italics* and are themselves defined in this section.

## Provenance Tags

- **FACT** — a figure bound to a primary, regulatory, peer-reviewed, trade-association,
  or SEC source (or an exact unit conversion). See [§2.1](#sec-02-1),
  [§99](#sec-99).
- **ESTIMATE** — a domain-knowledge / triangulated assumption. Vendor market-research
  figures are ESTIMATE even when cited, because firms disagree 5–15× and their
  methodologies are unauditable.
- **MODEL** — a value computed by the framework from FACT/ESTIMATE inputs (its
  derivation is named in `data/claim_ledger.yaml`).

## Market-Sizing Terms

- **TAM / SAM / SOM** — Total / Serviceable / Serviceable-Obtainable Addressable
  Market. A nested funnel that narrows from "every dollar the problem represents
  anywhere" (TAM), to "the slice your product and business model could actually serve"
  (SAM), to "the slice you can realistically win in the near term" (SOM, here anchored
  to the 2024 market). The loader enforces TAM ≥ SAM ≥ SOM
  ([§7.3](#sec-07-3)).
- **CAGR** — Compound Annual Growth Rate. The single steady percentage that, applied
  every year, takes a market from its start value to its end value:
  `market × (1 + CAGR)^years`. The base projection engine
  ([§7](#sec-07), `cagr_project`). It compounds without limit, which
  makes it the optimistic upper rail of a projection — realistic near-term, overstated
  if extrapolated past saturation (compare *Logistic (Bass-style) adoption*).
- **Logistic (Bass-style) adoption** — a saturating S-curve rising from the 2024
  market toward an adoption ceiling; the bounded alternative to unbounded CAGR
  ([§7.5–7.6](#sec-07), `logistic_adoption`).
- **Scenario band (bear/base/bull)** — three trajectories scaling the base CAGR by
  configurable multipliers (×0.5 / ×1.0 / ×1.4).
- **Time-to-TAM-saturation** — the year a sector's *logistic (Bass-style) adoption*
  curve first reaches 90% of its TAM ceiling — a maturity-timing readout, not a growth
  rate. A sector with a steep S-curve saturates early; a flat one may not saturate
  within the search horizon at all (reported as undefined). Computed by
  `time_to_tam_saturation` ([§7](#sec-07)).

## Uncertainty Terms

- **Fermi estimate** — estimating a hard-to-source number by breaking it into a
  product (or sum) of explicit low/mid/high factors you *can* reason about, then
  propagating the uncertainty. Named for physicist Enrico Fermi. The discipline:
  never Fermi-size an effect whose underlying mechanism is itself unproven — that
  manufactures precision the knowledge doesn't support
  ([§6](#sec-06), [§10](#sec-10)).
- **Monte-Carlo (seeded)** — repeated random sampling (triangular per factor) to
  produce a reproducible distribution; reported as **P10 / P50 / P90** percentiles.
- **Tornado / sensitivity** — ranking factors by the output swing each produces when
  varied low→high with others held at mid.
- **Comonotonic vs independent** — two dependence scenarios used to expose, rather
  than guess, the effect of factor correlation. *Independent* draws assume the factors
  (or sectors) move unrelatedly; *comonotonic* draws move them together off one shared
  quantile. Comonotonicity is a convex-order stress case for sums with fixed marginals,
  not a universal upper bound for every quantile-width statistic. Their ratio is a
  **scenario width ratio** (a computed 2.63× at the corpus level,
  `aggregate_correlation_widening`), not a correlation coefficient or calibrated
  interval ([§2.5](#sec-02-5), [§6.4](#sec-06-4)).
- **Scenario fan vs Monte-Carlo band** — both contrast projections, but differently. A
  **scenario fan** is a small set of hand-chosen what-if cases (bear/base/bull) built
  by scaling the growth rate; its width measures how much the answer depends on the
  growth assumption, and it is *not* a probability statement. A **Monte-Carlo band** is
  a probabilistic spread (P10–P90) from thousands of random draws — but only valid
  *within the model's assumptions*, so an independence assumption makes it a lower
  bound on true spread ([§7.0](#sec-07-0)).
- **Right-skew (long upper tail)** — a distribution where the mean sits above the
  median because rare large outcomes pull the average up. Multiplying several positive
  uncertain factors (as a Fermi product does) produces this shape, so a point estimate
  *understates* upside optionality ([§6.3](#sec-06-3)).

## Capability and Readiness Terms

- **TRL** — Technology Readiness Level, a 1–9 scale: 1 is basic research (an idea or
  observed principle), 9 is mature, routinely-deployed commercial technology. A rough
  proxy for how much technology risk is left. Originated at NASA.
- **DAG** — Directed Acyclic Graph: a network of arrows that never loops back on
  itself. The Tech Tree is a DAG because a capability cannot, directly or indirectly,
  be its own prerequisite ([§5](#sec-05)).
- **Tech Tree** — the capability dependency *DAG*; **critical depth** is its longest
  prerequisite chain (the deepest a product sits below the foundational roots, hence
  the most upstream risk it inherits); **leverage** ranks capabilities by
  sectors-unlocked + *betweenness centrality* ([§5](#sec-05)).
- **Betweenness centrality** — a graph metric counting how often a node lies on the
  shortest path between other nodes. A high score marks a structural bottleneck —
  improvement there propagates furthest. In the Tech Tree, mass-rearing has the
  highest betweenness, the quantitative restatement of the platform thesis
  ([§5.3](#sec-05-3)).
- **Readiness frontier** — the set of capabilities whose every prerequisite already
  clears a given TRL bar — i.e. what is *unblocked* to advance next.
- **Capability reach** — a capability's count of *transitive descendants* in the Tech
  Tree *DAG*: how many downstream capabilities and sectors it ultimately enables
  (via `networkx.descendants`). A cleaner structural-bottleneck measure than
  *betweenness centrality* on a strict DAG — it counts reachability, not appearances on
  shortest paths. `feedstock_substrate` tops the ranking (reach 25), the root the whole
  pipeline depends on (`capability_reach_scores`, [§5.4](#sec-05-4)).

## Business and Portfolio Terms

- **Gross margin** — the share of each sales dollar left after the direct cost of the
  unit sold: `(price − variable cost) / price`. Higher up the value chain (brand,
  software) it rises; commodity products (feed meal) sit low.
- **Contribution (per unit)** — `price − variable cost`: the dollars each unit throws
  off toward covering fixed costs and profit. A high *percentage* margin on a
  low-price unit can still be a small absolute contribution.
- **Break-even units** — the volume at which contribution covers fixed cost:
  `fixed cost / contribution per unit`.
- **NPV** — Net Present Value: the sum of a venture's future cash flows, each
  discounted back to today by the cost of capital, minus the upfront outlay. Positive
  NPV means the project earns more than its hurdle rate; negative means it destroys
  value at that rate ([§8](#sec-08)).
- **Discount rate / cost of capital** — the annual rate used to translate future
  dollars into present value; a future dollar is worth less than one today, and a
  riskier or later dollar is discounted harder.
- **IRR** — Internal Rate of Return: the discount rate at which a project's NPV is
  exactly zero — its implied annualized return. Computed here by bisection. Its known
  flaw is the optimistic assumption that interim cash is reinvested *at the IRR itself*
  (see *MIRR*).
- **MIRR** — Modified Internal Rate of Return: an IRR variant that assumes interim cash
  is reinvested at the cost of capital rather than at the (often unrealistically high)
  IRR. For strong performers MIRR sits below the headline IRR — the more honest figure
  ([§8.3](#sec-08-3)).
- **Experience curve / Wright's law** — the empirical regularity that unit cost falls
  by a fixed fraction (the *learning rate*) for every doubling of *cumulative*
  production: `cost(cum) = cost_0·(cum/cum_0)^log2(1−learning_rate)`. Used to model when
  insect meal reaches price parity with fishmeal as a dated milestone rather than an
  assumed substitution share ([§6.6](#sec-06-6)).
- **Scenario expected value** — the probability-weighted mean of the bear/base/bull
  endpoints (`Σ p_s·value_s`), distinct from the *modal* base case. For a right-skewed
  scenario set the expected value can exceed the mode ([§7.7](#sec-07-7)).
- **Fermi inverse (`solve_factor_for`)** — running a Fermi model backward: the value a
  single factor must take (others at mid) to hit a target output, e.g. "what
  substitution share justifies the $22.4B headline?" ([§6.2](#sec-06-2)).
- **Payback period** — undiscounted years to recover the initial outlay, interpolated
  within the crossing year. Simple and intuitive but blind to the time value of money
  and to cash beyond the recovery point.
- **PI (Profitability Index)** — present value of future flows per dollar of initial
  outlay: `1 + NPV / absolute initial outlay`. PI > 1 is equivalent to NPV > 0; useful for ranking
  projects of different sizes ([§8](#sec-08)).
- **Terminal value (Gordon-growth)** — the estimated worth of a business *beyond* the
  explicit forecast window, often a growing perpetuity on the final modeled cash flow.
  Including it is aggressive (it assumes steady-state too early); excluding it is
  conservative (it assumes the business is worthless after the window). The framework
  reports both as a bracket ([§8.3](#sec-08-3)).
- **J-curve** — the cash-flow shape of a capital-heavy venture: deep negative early
  (build-out, ramp) before turning up. The depth and length of the dip drive how much
  financing the venture must survive before it clears its cost of capital.
- **Composite risk** — a 0–1 score blending technology immaturity and provenance
  confidence: `w·(9−TRL)/8 + (1−w)·confidence-risk`. Read as a tier, not a precise
  measurement ([§11.1](#sec-11-1)).
- **Sector attractiveness** — a tunable composite `w·normalized-return + (1−w)·(1−risk)`;
  a triage judgment, not an objective ranking ([§11.3](#sec-11-3)).
- **Risk-adjusted (Sharpe-like) allocation** — weighting each sector by return per
  unit of risk. Rewards growth-per-risk, but is an "error-maximizer" on noisy estimated
  inputs (the Michaud critique): it tilts hardest into whichever assumptions are most
  optimistic. Equal-weight is the honest baseline ([§11.2](#sec-11-2)).
- **HHI (Herfindahl–Hirschman Index)** — a concentration measure: `Σ shareᵢ²`, summing
  the squared market shares. Higher means more concentrated. Its inverse is the
  **effective number of equal-size sectors** — a HHI of 0.14 means the landscape
  behaves like ~7 equal sectors, i.e. diversified
  ([§11.2](#sec-11-2)).

## Domain Biology and Regulatory Terms

- **BSF** — Black Soldier Fly (*Hermetia illucens*): the workhorse species of insect
  farming, reared on organic waste and processed into protein meal, lipids (lauric
  acid), chitin, and *frass*.
- **Frass** — insect excrement plus shed exoskeleton and substrate residue; a
  nitrogen-rich co-product of insect rearing sold as fertilizer/soil amendment.
- **PAP** — Processed Animal Protein: the EU regulatory category for animal-derived
  feed proteins. Insect PAP is approved for aquaculture (2017) and poultry/swine
  (2021); ruminant use remains blocked by BSE/TSE ("mad cow") rules
  ([§9.7](#sec-09-7)).
- **Novel food** — the EU regulatory status required for foods without a significant
  pre-1997 consumption history, including most edible insects. Approval is
  species-by-species after an EFSA safety assessment ([§4.2](#sec-04-2),
  [§9.7](#sec-09-7)).
- **SIT (Sterile Insect Technique)** — releasing mass-reared sterilized males to crash
  a pest population by causing failed matings; a shared capability across biocontrol
  and vector control ([§4.3](#sec-04-3), [§4.8](#sec-04-8)).
- **Wolbachia** — a naturally occurring bacterium that, when introduced into
  mosquitoes, blocks transmission of dengue and related viruses or suppresses the
  population; a non-GM vector-control approach ([§4.8](#sec-04-8)).
- **Gene drive** — a genetic system engineered to spread a trait through a wild
  population faster than normal inheritance. Powerful for vector suppression but with
  no commercial regulatory framework anywhere yet ([§9.7](#sec-09-7)).
- **AMP (Antimicrobial Peptide)** — short antibacterial proteins produced by insect
  immune systems; an early-stage drug-discovery interest given antibiotic resistance
  ([§4.7](#sec-04-7)).
- **MDT (Maggot Debridement Therapy)** — the clinical use of sterile fly larvae to
  clean non-healing wounds; a small approved medical-device market
  ([§4.7](#sec-04-7)).
- **Fibroin** — the structural protein of silk; the biomaterial relevant to biomedical
  and recombinant-silk applications (distinct from silk surgical sutures)
  ([§4.5](#sec-04-5)).
- **Chitin / chitosan** — the structural polymer of insect exoskeletons (chitin) and
  its deacetylated derivative (chitosan), used as a biopolymer and plastic alternative
  ([§4.6](#sec-04-6)).
- **Macrobials vs microbials** — in biological control, *macrobials* are living
  beneficial insects (predators, parasitoids); *microbials* are microbial agents. The
  two are sized as different market scopes and should not be averaged
  ([§4.3](#sec-04-3)).
- **Phototaxis** — the movement of organisms toward or away from light; the mechanism
  behind proposed light-guidance of moths ([§10.3](#sec-10-3)).

\newpage

# References and Source Ledger {#sec-99}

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
- **[USDA-POLLINATION-2025]** USDA NASS, *Cost of Pollination* report released
  13 Feb 2026. https://www.nass.usda.gov/Publications/Todays_Reports/reports/cospol25.pdf —
  Region 6 & 7 almond pollination fee **USD 209/colony** in 2025, up from
  **USD 181/colony** in 2024; almond pollination value **USD 340.67 M**.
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
- **[ROLLINS-2025]** Rollins, Inc. FY2025 Form 10-K.
  https://www.rollins.com/investors/financial-information/sec-filings/content/0000084839-26-000008/rol-20251231.htm —
  FY2025 customer-service revenue **USD 3.76105 billion**; termite-and-ancillary
  revenue **USD 781.542 million**.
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
  Commission, *First annual report ... for the year 1877*, published 1878.
  https://catalog.hathitrust.org/Record/002003377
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
