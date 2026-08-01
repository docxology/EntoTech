"""EntoTech Tech Tree — capability dependency DAG.

Loads ``data/tech_tree.yaml`` into a :class:`networkx.DiGraph` where an edge
``A -> B`` means "A is a prerequisite for B". The graph is validated as a DAG and
every ``enables`` reference is cross-checked against the sector set.
"""

from __future__ import annotations

from pathlib import Path

import networkx as nx

from .config import load_yaml
from .project_paths import TECH_TREE_YAML
from .provenance import parse_metric

TECH_TREE_TOP_KEYS = {"meta", "nodes"}
NODE_KEYS = {"id", "name", "layer", "trl", "depends_on", "enables"}
META_KEYS = {"note"}


def build_tech_tree(
    path: Path = TECH_TREE_YAML, *, valid_sector_ids: set[str] | None = None
) -> nx.DiGraph:
    """Build and validate the Tech Tree DiGraph.

    Args:
        path: tech_tree.yaml path.
        valid_sector_ids: if given, every node ``enables`` id must be in this set.

    Raises:
        ValueError: on cycle, dangling dependency, or unknown enabled sector.
    """
    data = load_yaml(path, allowed_top_keys=TECH_TREE_TOP_KEYS)
    _validate_meta(data.get("meta"), path)
    nodes = data.get("nodes", [])
    if not isinstance(nodes, list) or not nodes:
        raise ValueError(f"{path.name}: no nodes defined")

    graph: nx.DiGraph = nx.DiGraph()
    node_ids: set[str] = set()

    for n in nodes:
        if not isinstance(n, dict):
            raise ValueError("Tech Tree node entries must be mappings")
        missing = sorted(NODE_KEYS - set(n))
        unknown_keys = sorted(set(n) - NODE_KEYS)
        if missing:
            raise ValueError(f"Tech Tree node missing required keys: {missing}")
        if unknown_keys:
            raise ValueError(f"Tech Tree node unknown keys: {unknown_keys}")
        nid = n["id"]
        if (
            not isinstance(nid, str)
            or not nid.strip()
            or not isinstance(n["name"], str)
            or not n["name"].strip()
        ):
            raise ValueError("Tech Tree node id and name must be non-empty strings")
        if not isinstance(n["layer"], str) or not n["layer"].strip():
            raise ValueError(f"node {nid}.layer must be a non-empty string")
        if nid in node_ids:
            raise ValueError(f"duplicate Tech Tree node id: {nid}")
        node_ids.add(nid)
        trl = parse_metric(n["trl"], where=f"node {nid}.trl")
        enables = n["enables"]
        depends_on = n["depends_on"]
        if not isinstance(enables, list) or not all(isinstance(x, str) and x for x in enables):
            raise ValueError(f"node {nid}.enables must be a list of non-empty strings")
        if not isinstance(depends_on, list) or not all(
            isinstance(x, str) and x for x in depends_on
        ):
            raise ValueError(f"node {nid}.depends_on must be a list of non-empty strings")
        if len(enables) != len(set(enables)):
            raise ValueError(f"node {nid}.enables must not contain duplicates")
        if len(depends_on) != len(set(depends_on)):
            raise ValueError(f"node {nid}.depends_on must not contain duplicates")
        if nid in depends_on:
            raise ValueError(f"node {nid} cannot depend on itself")
        trl_value = float(trl)
        if not trl_value.is_integer() or not 1 <= trl_value <= 9:
            raise ValueError(f"node {nid}.trl must be an integer in [1, 9]")
        if valid_sector_ids is not None:
            unknown = set(enables) - valid_sector_ids
            if unknown:
                raise ValueError(f"node {nid!r} enables unknown sectors: {sorted(unknown)}")
        graph.add_node(
            nid,
            name=n["name"],
            layer=n.get("layer", "unspecified"),
            trl=int(float(trl)),
            trl_metric=trl,
            enables=enables,
        )

    for n in nodes:
        nid = n["id"]
        for dep in n.get("depends_on", []):
            if dep not in node_ids:
                raise ValueError(f"node {nid!r} depends on unknown node {dep!r}")
            graph.add_edge(dep, nid)  # dep -> nid (prerequisite -> dependent)

    validate_dag(graph)
    return graph


def _validate_meta(raw: object, path: Path) -> None:
    if raw is None:
        return
    if not isinstance(raw, dict):
        raise ValueError(f"{path.name}.meta must be a mapping")
    unknown = sorted(set(raw) - META_KEYS)
    if unknown:
        raise ValueError(f"{path.name}.meta unknown keys: {unknown}")
    if "note" in raw and (not isinstance(raw["note"], str) or not raw["note"].strip()):
        raise ValueError(f"{path.name}.meta.note must be a non-empty string")


def validate_dag(graph: nx.DiGraph) -> None:
    """Raise if the graph contains a cycle."""
    if not nx.is_directed_acyclic_graph(graph):
        cycle = nx.find_cycle(graph)
        raise ValueError(f"Tech Tree contains a cycle: {cycle}")


def roots(graph: nx.DiGraph) -> list[str]:
    """Capabilities with no prerequisites (in-degree 0)."""
    return sorted(n for n in graph.nodes if graph.in_degree(n) == 0)


def leaves(graph: nx.DiGraph) -> list[str]:
    """Capabilities nothing else depends on (out-degree 0)."""
    return sorted(n for n in graph.nodes if graph.out_degree(n) == 0)


def node_depth(graph: nx.DiGraph) -> dict[str, int]:
    """Longest prerequisite chain length ending at each node (roots = 0)."""
    depth: dict[str, int] = {}
    for node in nx.topological_sort(graph):
        preds = list(graph.predecessors(node))
        depth[node] = 0 if not preds else 1 + max(depth[p] for p in preds)
    return depth


def longest_chain_length(graph: nx.DiGraph) -> int:
    """Number of nodes in the longest dependency chain (critical depth)."""
    return nx.dag_longest_path_length(graph) + 1


def prerequisites(graph: nx.DiGraph, node: str) -> set[str]:
    """All transitive prerequisites of ``node``."""
    if node not in graph:
        raise KeyError(f"unknown node: {node}")
    return set(nx.ancestors(graph, node))


def readiness_frontier(graph: nx.DiGraph, trl_threshold: int) -> list[str]:
    """Capabilities whose every prerequisite is at/above ``trl_threshold``.

    The frontier is the set of capabilities that are *unblocked*: ready to advance
    because nothing upstream is holding them back.
    """
    frontier = []
    for node in graph.nodes:
        preqs = prerequisites(graph, node)
        if all(graph.nodes[p]["trl"] >= trl_threshold for p in preqs):
            frontier.append(node)
    return sorted(frontier)


def capabilities_for_sector(graph: nx.DiGraph, sector_id: str) -> list[str]:
    """All capabilities that enable a given sector."""
    return sorted(n for n in graph.nodes if sector_id in graph.nodes[n]["enables"])


def sectors_unlocked(graph: nx.DiGraph, node: str) -> set[str]:
    """Sectors enabled by ``node`` or any capability that transitively depends on it.

    A capability "unlocks" every sector that itself enables, plus every sector
    enabled by its downstream dependents — the true reach of the capability.
    """
    if node not in graph:
        raise KeyError(f"unknown node: {node}")
    reach = {node} | nx.descendants(graph, node)
    out: set[str] = set()
    for m in reach:
        out.update(graph.nodes[m]["enables"])
    return out


def leverage_scores(graph: nx.DiGraph) -> list[dict]:
    """Rank capabilities by leverage.

    For each node: number of sectors unlocked (transitive reach), number of
    downstream dependent capabilities, and betweenness centrality. Sorted by
    sectors-unlocked (desc), then dependents — quantifying which capability, if
    advanced, propagates furthest.
    """
    betweenness = nx.betweenness_centrality(graph)
    rows = []
    for n in graph.nodes:
        rows.append(
            {
                "capability": n,
                "sectors_unlocked": len(sectors_unlocked(graph, n)),
                "dependents": len(nx.descendants(graph, n)),
                "betweenness": round(betweenness[n], 4),
                "trl": graph.nodes[n]["trl"],
            }
        )
    return sorted(rows, key=lambda r: (r["sectors_unlocked"], r["dependents"]), reverse=True)
