# 10. Frontier Technologies and Speculative Insect Applications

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
estimate ([Fermi estimates](06_fermi_estimation.md#sec-06)) is only honest when every factor is something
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

{{figure:tech_tree}}

{{figure:trl_readiness}}

## 10.1 Acoustic and EMF Abatement of Termites and Ants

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
of structural loss annually). The Fermi model ([Fermi estimates](06_fermi_estimation.md#sec-06)) sizes a *speculative* addressable
revenue at a ~${{fermi_frontier_point_musd:.0f}}M point with a wide P10–P90 band
(~${{fermi_frontier_p10_busd:.1f}}B–${{fermi_frontier_p90_busd:.1f}}B), dominated by
the adoption-share assumption.

{{figure:frontier_fermi}}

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

## 10.2 EMF and Fluctuating-Field Tree Pollination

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

## 10.3 Phototactic Light-Guiding of Moths

**Idea.** Exploit moth phototaxis to **guide** nocturnal moths — away from crops or
structures (pest management) or toward target trees (moths are significant nocturnal
pollinators). **Status (TRL 3).** Phototaxis is well established; *controlled,
selective guidance* with tuned wavelengths/patterns is early-stage. It bridges two
sectors in the Tech Tree (`enables: structural_pest_control, managed_pollination`),
which is exactly the cross-sector leverage the framework is built to surface.
**Binding uncertainty → cheap test:** selectivity — a small enclosure trial measuring
whether tuned wavelengths redirect target moths *without* disrupting non-target
nocturnal pollinators, before any open-field deployment.

## 10.4 Bioluminescent Insects as Living Light ("Bulbs-as-Pets")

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

## 10.5 How to Treat Frontier Claims

Every figure and number here is `speculative`-tagged. The disciplined use is:
**pick the binding uncertainty** (for acoustic abatement, adoption share; for EMF
pollination, physical viability) and design a cheap experiment against it before
assigning any weight. The framework's job is to keep these honestly on the map and
re-derive their implied numbers the instant a real data point arrives.
## 10.6 2025-2026 Frontier Additions (source-grounded, speculative)

The 2026-08-05 internet-research refresh added three frontier capability nodes to
the Tech Tree on top of the sections above, all `speculative`-tagged and kept off
any market sizing because their economics are unproven:

- **RNAi vector control** (`rnai_vector_control`, TRL 4) — yeast dsRNA insecticides
  and attractive-targeted sugar baits in semi-field/field trials; framed as a
  resistance-robust complement to existing vector tools rather than a replacement
  [BSF-GENETICS-GAIN-2026 is unrelated; see the RNAi trial literature listed in the
  evidence register and MDPI 2075-4450/14/12/950, 2073-4425/16/11/1276].
- **Insect larval biomanufacturing** (`insect_larval_biomanufacturing`, TRL 5) —
  living-insect and insect-cell bioreactor platforms for enzymes and recombinant
  proteins, distinct from microbial fermentation and from the AMP drug-discovery
  lane; pilot/GMP scale exists (e.g. Cocoon Bioscience, EntoZyme) but it is not a
  public market.
- **Cultivated insect protein** (`cultivated_insect_protein`, TRL 3) — insect cell
  lines scaled to bioreactor biomass for edible protein; lab-scale cell lines exist,
  edible-market economics are unproven, so it is carried as a far-horizon lane.

Frame each as a **cheap-test hypothesis**, consistent with the
[frontier claim boundaries](10_frontier_technologies.md#sec-10-5): RNAi needs a
field-efficacy and non-target-effect trial, biomanufacturing needs a per-gram COGS
against an incumbent enzyme, and cultivated protein needs a taste/price/acceptance
test before any market weight is assigned. The refresh's dated 2025-2026 sector
milestones and distress events (facilities, funding rounds, regulatory gates, and
failures) — the observed cohort record the frontier narrative sits next to — are
plotted in Figure 35.

{{figure:milestone_timeline}}

The morphology and synthetic-morphology frontier is developed in §10.7.
