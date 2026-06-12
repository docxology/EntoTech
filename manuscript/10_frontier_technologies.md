# 10. Frontier Technologies (Speculative)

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

The current taxonomy is deliberately narrow: **{{frontier_sector_count}} top-level
frontier sector**, **{{frontier_subsector_count}} frontier/speculative subsectors**,
and **{{frontier_capability_count}} low-TRL frontier capabilities**. Structural pest
control is therefore not counted as a frontier sector; its acoustic/EMF abatement
subsector and `acoustic_emf_control` capability are frontier items inside an
otherwise nearer-term sector.

**The one rule that governs this tier: do not Fermi-size unproven physics.** A Fermi
estimate ([§6](06_fermi_estimation.md)) is only honest when every factor is something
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

![Capability dependency map](../output/figures/10_capability_dependency_map.png)

*Figure 10. Caption supplied by registry.*

![Capability readiness distribution](../output/figures/29_trl_readiness.png)

*Figure 29. Caption supplied by registry.*

## 10.1 Acoustic & EMF abatement of termites and ants

**Idea.** Suppress or repel wood-destroying insects (subterranean and drywood
termites, carpenter ants) using acoustic energy or electromagnetic fields instead
of chemical fumigation. **Status (TRL 2).** Insects sense substrate vibration and
some EMF; lab and niche-device evidence exists, but **field efficacy at structural
scale is unproven** and the category carries real false-promise/snake-oil risk
(consumer "ultrasonic pest repellers" have a poor evidence record — a cautionary
precedent this analysis flags explicitly). **Why it matters.** If it works, it is a
non-toxic, in-place alternative to tenting/fumigation — a large, chronic,
high-willingness-to-pay problem (termite damage alone runs into billions of dollars
of structural loss annually). The Fermi model (§6) sizes a *speculative* addressable
revenue at a ~${{fermi_frontier_point_musd:.0f}}M point with a wide P10–P90 band
(~${{fermi_frontier_p10_busd:.1f}}B–${{fermi_frontier_p90_busd:.1f}}B), dominated by
the adoption-share assumption.

![Frontier Fermi — acoustic abatement](../output/figures/30_frontier_fermi.png)

*Figure 30. Caption supplied by registry.*

![Frontier diligence ladder](../output/figures/39_frontier_diligence_ladder.png)

*Figure 39. Caption supplied by registry.*

### Other non-agricultural pest problems (the broader opportunity)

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

## 10.2 EMF / fluctuating-field tree pollination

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

## 10.3 Phototactic light-guiding of moths

**Idea.** Exploit moth phototaxis to **guide** nocturnal moths — away from crops or
structures (pest management) or toward target trees (moths are significant nocturnal
pollinators). **Status (TRL 3).** Phototaxis is well established; *controlled,
selective guidance* with tuned wavelengths/patterns is early-stage. It bridges two
sectors in the Tech Tree (`enables: structural_pest_control, managed_pollination`),
which is exactly the cross-sector leverage the framework is built to surface.
**Binding uncertainty → cheap test:** selectivity — a small enclosure trial measuring
whether tuned wavelengths redirect target moths *without* disrupting non-target
nocturnal pollinators, before any open-field deployment.

## 10.4 Bioluminescent insects as living light ("bulbs-as-pets")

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

## 10.5 How to treat this section

Every figure and number here is `speculative`-tagged. The disciplined use is:
**pick the binding uncertainty** (for acoustic abatement, adoption share; for EMF
pollination, physical viability) and design a cheap experiment against it before
assigning any weight. The framework's job is to keep these honestly on the map and
re-derive their implied numbers the instant a real data point arrives.
