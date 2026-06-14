# 5. The EntoTech Tech Tree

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

![Tech Tree](../output/figures/03_tech_tree.png)

*Figure 3. The capability dependency DAG: foundational (left) to product (right), TRL-colored, frontier nodes red-ringed.*

## 5.1 Layers

| Layer | Capabilities |
| --- | --- |
| **Foundation** | feedstock & substrate sourcing, mass rearing, climate control |
| **Enabling** | automation & robotics, computer-vision monitoring, genetics & breeding, bioprocessing |
| **Advanced** | gene editing/drive, sterile-insect technique, Wolbachia, chitin extraction, silk processing, recombinant expression, AMP discovery, colony-health sensing |
| **Product** | protein meal, food ingredient, biocontrol agent, robotic hive, biomedical silk, GM/biological vector product |

## 5.2 What the structure reveals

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

## 5.3 Capability leverage (computed)

`leverage_scores()` ranks every capability by **sectors unlocked** (transitive
reach), **downstream dependents**, and **betweenness centrality** — turning "what
should we advance first?" into a computed answer rather than intuition. The
foundational roots (`feedstock_substrate`, `mass_rearing`) unlock all 12 sectors;
`mass_rearing` carries the highest betweenness centrality, confirming it is the
true structural bottleneck — the single capability whose improvement propagates
furthest. This is the framework's quantitative restatement of the platform thesis.

![Capability leverage](../output/figures/12_capability_leverage.png)

*Figure 12. Tech-Tree capability leverage (sectors unlocked + betweenness centrality).*

## 5.4 Capability downstream reach — the structural bottleneck metric

**Bottom line:** beyond betweenness, *transitive descendant count* (reach) is the cleanest structural-bottleneck signal — it answers "how many downstream nodes does this capability unlock?"

`capability_reach_scores()` computes the number of reachable descendants for every node in the DAG via `networkx.descendants`. The top-ranked node, **{{capability_reach_top_node}}**, reaches **{{capability_reach_top_score}}** downstream capabilities and sectors — essentially the entire portfolio. A delay or breakthrough in this foundational layer propagates further than any other single capability.

This is a cleaner complement to betweenness centrality for strict DAGs: on a DAG where many node-pairs have no connecting path, betweenness can be misleading (only paths between connected pairs are counted). Transitive reach counts purely "what does this node unlock?" — the more direct question for R&D prioritisation.

![Capability reach](../output/figures/31_capability_reach.png)

*Figure 31. Horizontal bars rank the top 15 tech-tree capability nodes by downstream reach (transitive descendant count). High-reach nodes are structural bottlenecks whose improvement or delay propagates across the entire portfolio; leaf-level capabilities affect only their immediate downstream node.*

## 5.5 Using the Tech Tree for diligence

For any sector, `capabilities_for_sector(sector_id)` lists the capabilities that
enable it, and `prerequisites(node)` returns the full upstream chain. A diligence
question — *"what has to be true for biomedical silk to scale?"* — becomes a
traversal: it depends on `silk_processing` and `recombinant_expression`, which
depend on `bioprocessing`, which depends on `mass_rearing`. The weakest (lowest-TRL)
node in that chain bounds the sector's near-term ceiling.

Where a capability chain resolves but the sector's headline market number resists
direct sourcing, the next section decomposes that number into drivers and propagates
the uncertainty — Fermi estimation ([§6](06_fermi_estimation.md)).
