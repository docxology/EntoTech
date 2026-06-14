# 9. Risk Register & Due-Diligence Checklist

**Bottom line:** the binding risks are regulatory timing, price parity with
incumbents, and surviving a capital-heavy scale-up — and the recent sector casualties
failed on execution, not on demand.

## 9.1 Cross-cutting risks

| Risk | Affected sectors | Severity | Mitigation lens |
| --- | --- | --- | --- |
| **Regulatory pace** (novel food, PAP, GM/gene-drive) | food, feed, vector control | High | Track approvals by jurisdiction; bias to EU-approved categories |
| **Price parity vs incumbents** (soy/fishmeal, synthetics) | feed, biomaterials, silk | High | Fermi substitution-share is the binding variable (§6.2) |
| **Capex intensity / J-curve** | feed, infrastructure, apiculture | High | NPV/IRR with realistic ramp (§8); stage capital to TRL gates |
| **Live-product logistics** (shelf-life, colony health) | biocontrol, pollination | Medium | Service/contract models over product sales |
| **Public acceptance** (disgust, GM) | food, vector control | Medium | Category framing; B2B-first go-to-market |
| **Upstream capability immaturity** | pharma, recombinant silk | High | Tech-Tree critical-depth analysis (§5.2) |
| **Grant/philanthropy dependence** | vector control | Medium | Diversify toward public-health contracts |
| **Biological scale-up & execution** | feed, infrastructure, biocontrol | High | Monoculture rearing carries disease/contamination/yield-variance risk that pilot data understates, and plant commissioning routinely slips; demand demonstrated yield *at target scale*, not lab bioconversion |

> **Severities are editorial; the computed companion is §11.1.** The High/Medium
> labels above are a diligence-lead's judgment of likelihood × impact. The
> per-sector **composite risk** ∈ [0,1] in [§11.1](11_portfolio_and_capital_allocation.md)
> is the *quantitative* view of the same risk model (maturity + provenance
> confidence). Read the two together — the table names the mechanism, the engine
> scores the magnitude — not as competing rankings. The newest row, biological
> scale-up, is also the real-world graveyard: recent sector distress (a 2023–24
> funding compression, at least one major rearing-scale-up stumble) has been an
> *execution* story, not a market-demand story.

## 9.2 Data-quality posture (read this first)

After the 2026-05-29 scholarship-grounding pass the corpus is **mixed-provenance**:
**~3% of sector metrics are FACT** (conservatively scoped to primary/regulatory
sources), with further primary anchors (Gallai, IPBES, USDA, Alltech, FAO) grounding
the Fermi factors and claim ledger — see [§99](99_references.md) and
[`docs/market_research_dossier.md`](../docs/market_research_dossier.md). Vendor
market-research figures stay ESTIMATE with *cited, triangulated* source strings. The
honest consequences:

- **Treat only FACT-tagged anchors as sourced; everything else is a tunable prior.**
  The `provenance_breakdown()` in the corpus reports the live FACT/ESTIMATE/MODEL
  split (rendered in [figure 18](../output/figures/18_provenance.png)), and the claim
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

## 9.3 Diligence checklist (per sector)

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

## 9.4 Methodological limitations (read before using the methods)

The analytical methods are honest *machinery*; their outputs inherit the limits of
the inputs:

- **Risk scores are ordinal-ish, not cardinal.** The composite is a weighted blend
  of maturity and provenance-confidence; the weight (`maturity_weight`, default 0.5)
  is a disclosed value judgment, tunable. Read the 2-decimal numbers as tiers, not
  precision, and sweep the weight to check ranking stability.
- **Risk-adjusted allocation overfits noisy inputs** (Michaud). It is one lens;
  equal-weight is the honest anchor (§11.2).
- **Comonotonic bounds, not resolves, dependence uncertainty** — it is the
  upper-variance bound only because the Fermi factors are positive and co-directional
  (§2.5); estimating real factor correlations would narrow the band.
- **The aggregate Monte-Carlo samples sectors independently** (§7.4), so its band is
  a *lower bound* on spread — a fully-correlated cross-sector shock widens the
  P10–P90 band by a **computed 2.63×** (`aggregate_correlation_widening()`), not an
  asserted figure. The same independence honesty applied within Fermi models applies here.
- **Logistic projections hinge on the saturation ceiling K** (= sector TAM in
  `projections.yaml`), an authored assumption — vary it to test sensitivity.
- **Tech-Tree leverage is only as good as the graph edges**, which are authored
  ESTIMATE dependencies; lead with the robust *sectors-unlocked* reach, treat
  betweenness as corroborating.
- **Test coverage proves computation, not model validity.** A green no-mocks suite
  above the ≥90% coverage gate shows the code computes what was specified — not that
  the specification (the seed assumptions) is correct. Likewise a *sourced* figure
  (FACT tag) means the citation supports the number, not that the number is the
  market's true value.

## 9.5 What would falsify the thesis

The central thesis (Executive Summary) — that feed/food/infrastructure capture the growth while
biocontrol/pollination provide the cash base — is falsified if: (a) feed/food
substitution shares stay below the bear band (regulatory or cost failure), or
(b) the mature sectors' margins compress below the cost of capital. Both are
testable by editing the corresponding YAML and re-running.

## 9.6 Competitive moats & value capture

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
or the best modeled unit economics (**biocontrol**, IRR 24% in §8). Growth-leverage
and defensible return-on-capital point to different places — the reconciliation is
temporal, treated in [§12](12_conclusion.md).

## 9.7 Regulatory timeline (the binding clock)

Regulation is named the top cross-cutting risk (§9.1) *and* the binding driver for
three of the highest-conviction sectors — so the value inflection for feed, food,
and vector control is often a regulatory **date**, not a market trend. The map of
where the clock currently stands:

| Category | Jurisdiction | Status | Next gate |
| --- | --- | --- | --- |
| Insect PAP in feed | EU | **Yes** — aquaculture (2017); poultry & swine (2021) | Ruminant feed (blocked by BSE/TSE rules) |
| Insect protein in feed | US | AAFCO-defined for some species/uses; BSF in poultry advancing | Broader species/use approvals |
| Novel food (human) | EU | **Yes** — house cricket, mealworm, migratory locust (2021–23) | Additional species dossiers in queue |
| Novel food (human) | US | GRAS/FDA path slow, case-by-case | No blanket category approval |
| GM mosquito | US/BR | **Yes** — limited deployments (Oxitec) | Scaled, multi-state authorization |
| Gene drive | Global | **No** — no commercial framework anywhere | Governance regime must exist first |

The practical diligence rule: bias capital toward EU-approved categories (where the
gate has already cleared) and treat any thesis hinging on a *future* approval —
ruminant PAP, US novel-food, gene-drive — as carrying binary regulatory risk that
the smooth CAGR projections do not show.
