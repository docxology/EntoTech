"""Tests for the Tech Tree DAG (real data + synthetic graphs)."""

import networkx as nx
import pytest

from entotech import tech_tree as tt
from entotech.sectors import load_sectors


def _real_tree():
    ids = {s.id for s in load_sectors()}
    return tt.build_tech_tree(valid_sector_ids=ids)


def test_real_tree_is_dag():
    g = _real_tree()
    assert nx.is_directed_acyclic_graph(g)
    assert g.number_of_nodes() >= 15


def test_roots_have_no_prereqs():
    g = _real_tree()
    for r in tt.roots(g):
        assert g.in_degree(r) == 0


def test_leaves_have_no_dependents():
    g = _real_tree()
    for leaf in tt.leaves(g):
        assert g.out_degree(leaf) == 0


def test_node_depth_roots_zero():
    g = _real_tree()
    depth = tt.node_depth(g)
    for r in tt.roots(g):
        assert depth[r] == 0
    # mass_rearing depends on feedstock_substrate -> depth 1
    assert depth["mass_rearing"] == 1


def test_longest_chain_matches_max_depth():
    g = _real_tree()
    depth = tt.node_depth(g)
    assert tt.longest_chain_length(g) == max(depth.values()) + 1


def test_prerequisites_transitive():
    g = _real_tree()
    # protein_meal_product <- bioprocessing <- mass_rearing <- feedstock_substrate
    preq = tt.prerequisites(g, "protein_meal_product")
    assert {"bioprocessing", "mass_rearing", "feedstock_substrate"} <= preq


def test_prerequisites_unknown_node_raises():
    g = _real_tree()
    with pytest.raises(KeyError):
        tt.prerequisites(g, "does_not_exist")


def test_readiness_frontier_monotone_in_threshold():
    g = _real_tree()
    hi = set(tt.readiness_frontier(g, 8))
    lo = set(tt.readiness_frontier(g, 5))
    # Stricter threshold cannot admit more capabilities than a looser one.
    assert hi <= lo


def test_capabilities_for_sector():
    g = _real_tree()
    caps = tt.capabilities_for_sector(g, "insect_feed")
    assert "mass_rearing" in caps and "protein_meal_product" in caps


def test_sectors_unlocked_transitive():
    g = _real_tree()
    # mass_rearing enables many sectors directly and via descendants.
    unlocked = tt.sectors_unlocked(g, "mass_rearing")
    assert "insect_feed" in unlocked and "biocontrol" in unlocked
    assert len(unlocked) >= 5


def test_sectors_unlocked_unknown_raises():
    g = _real_tree()
    with pytest.raises(KeyError):
        tt.sectors_unlocked(g, "nope")


def test_leverage_scores_sorted_and_mass_rearing_high():
    g = _real_tree()
    scores = tt.leverage_scores(g)
    # Sorted descending by sectors_unlocked.
    unlocked = [r["sectors_unlocked"] for r in scores]
    assert unlocked == sorted(unlocked, reverse=True)
    # mass_rearing is among the very top-leverage capabilities.
    top_caps = {r["capability"] for r in scores[:3]}
    assert "mass_rearing" in top_caps
    # Every row carries the expected keys.
    for r in scores:
        assert {"capability", "sectors_unlocked", "dependents", "betweenness", "trl"} <= set(r)


def test_cycle_detection_raises():
    g = nx.DiGraph()
    g.add_edge("a", "b")
    g.add_edge("b", "c")
    g.add_edge("c", "a")
    with pytest.raises(ValueError, match="cycle"):
        tt.validate_dag(g)


def test_unknown_dependency_raises(tmp_path):
    p = tmp_path / "tree.yaml"
    p.write_text(
        "nodes:\n"
        "  - id: x\n"
        "    name: X\n"
        "    layer: foundation\n"
        "    trl: {value: 5, source: s, confidence: low, tag: ESTIMATE}\n"
        "    depends_on: [ghost]\n"
        "    enables: []\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="unknown node"):
        tt.build_tech_tree(p)


def test_unknown_enabled_sector_raises(tmp_path):
    p = tmp_path / "tree.yaml"
    p.write_text(
        "nodes:\n"
        "  - id: x\n"
        "    name: X\n"
        "    layer: foundation\n"
        "    trl: {value: 5, source: s, confidence: low, tag: ESTIMATE}\n"
        "    depends_on: []\n"
        "    enables: [not_a_sector]\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="unknown sectors"):
        tt.build_tech_tree(p, valid_sector_ids={"insect_feed"})


def test_empty_nodes_raise(tmp_path):
    p = tmp_path / "tree.yaml"
    p.write_text("nodes: []\n", encoding="utf-8")
    with pytest.raises(ValueError, match="no nodes"):
        tt.build_tech_tree(p)


def test_unknown_meta_key_raises(tmp_path):
    p = tmp_path / "tree.yaml"
    p.write_text("meta:\n  typo: x\nnodes: []\n", encoding="utf-8")
    with pytest.raises(ValueError, match="meta unknown keys"):
        tt.build_tech_tree(p)


def test_duplicate_dependency_reference_raises(tmp_path):
    p = tmp_path / "tree.yaml"
    p.write_text(
        "nodes:\n"
        "  - id: x\n"
        "    name: X\n"
        "    layer: foundation\n"
        "    trl: {value: 5, source: s, confidence: low, tag: ESTIMATE}\n"
        "    depends_on: [x, x]\n"
        "    enables: []\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="must not contain duplicates"):
        tt.build_tech_tree(p)
