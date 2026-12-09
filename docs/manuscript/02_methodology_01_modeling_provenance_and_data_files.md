## Modeling Philosophy, Provenance, and Data Files {#sec-02-methodology-modeling-provenance-data}

### 2.0 Modeling Philosophy in Plain Terms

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

### 2.1 Provenance as the Honesty Spine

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
$1.8B→$0.06B; maggot therapy $0.25B→$0.015B.) The document states this openly rather
than dressing triangulated numbers as facts; the provenance figure below renders
the live mix.

{{figure:provenance}}

### 2.2 Data Files as the Source of Truth

| File | Holds |
| --- | --- |
| `sectors.yaml` | 12 sectors × subsectors: market, CAGR, TRL, players, business models, drivers, risks |
| `tech_tree.yaml` | 30 capability nodes + dependency edges (a DAG) |
| `fermi_models.yaml` | Factor-decomposed Fermi estimates with low/mid/high bands |
| `projections.yaml` | Per-sector TAM/SAM/SOM, logistic-adoption knobs, scenario multipliers |
| `business_plans.yaml` | Archetypal unit-economics + cash-flow series |
| `claim_ledger.yaml` | Every headline number bound to a source + tag |

A single validated loader (`config.load_yaml`) rejects duplicate keys and unknown
top-level keys **loudly** — a typo'd or repeated key never silently drops or
overwrites an assumption. Scenario multipliers and probabilities use the same
provenance-bearing metric shape as the market inputs. The claim ledger is validated
as a schema, and `recalibration_decisions.yaml` is bound to the live sector values:
the corpus will not load if a reviewed revised/held decision drifts from the data it
is supposed to document.
