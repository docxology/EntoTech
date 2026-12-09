"""Tests for the biomimetics register loader and summaries."""

import copy
import re
from pathlib import Path

import networkx as nx
import pytest
import yaml

from entotech import biomimetics as bm
from entotech.evidence import load_evidence_register
from entotech.project_paths import PROJECT_ROOT
from entotech.sectors import load_sectors
from entotech.tech_tree import build_tech_tree

REFERENCE_KEY = "TEST-REF-2026"
REAL_LEAN = PROJECT_ROOT / "EntoTechFormal" / "PhysicalBounds.lean"


def _base_data():
    return {
        "meta": {"note": "Synthetic biomimetics register"},
        "physical_bounds": [
            {
                "id": "bound-area",
                "name": "Area scaling",
                "quantity": "scaling_exponent",
                "exponent": {
                    "value": 2,
                    "source": REFERENCE_KEY,
                    "confidence": "high",
                    "tag": "FACT",
                },
                "theorem": "area_scaling",
                "interpretation": "Area grows with the square of length.",
            }
        ],
        "principles": [
            {
                "id": "principle-lattice",
                "name": "Lightweight lattice",
                "morphology_layer": "structural",
                "organisms": ["termite"],
                "capability_ids": ["mass_rearing"],
                "sector_ids": ["insect_feed"],
                "formal_bound_ids": ["bound-area"],
                "evidence_keys": [REFERENCE_KEY],
                "transfer_status": "pilot",
                "claim": "Lattice walls reduce material use at equal strength.",
                "diligence_gate": "Confirm load-bearing performance.",
                "cheap_test": "Print a scaled coupon and measure deflection.",
                "figure_note": "Panel B.",
            }
        ],
    }


def _write(tmp_path: Path, data, name: str = "biomimetics.yaml") -> Path:
    path = tmp_path / name
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return path


def _refs(tmp_path: Path, keys=(REFERENCE_KEY,)) -> Path:
    path = tmp_path / "99_references.md"
    path.write_text(
        "".join(f"- **[{key}]** Synthetic reference.\n" for key in keys),
        encoding="utf-8",
    )
    return path


def _lean(tmp_path: Path, theorems=("area_scaling", "volume_scaling")) -> Path:
    path = tmp_path / "PhysicalBounds.lean"
    path.write_text(
        "".join(f"theorem {name} : True := trivial\n" for name in theorems),
        encoding="utf-8",
    )
    return path


def _load(tmp_path: Path, data, **kwargs) -> bm.BiomimeticsRegister:
    path = _write(tmp_path, data)
    if "references_path" not in kwargs:
        kwargs["references_path"] = _refs(tmp_path)
    if "lean_path" not in kwargs:
        kwargs["lean_path"] = _lean(tmp_path)
    return bm.load_biomimetics(path, **kwargs)


def test_happy_path_roundtrip(tmp_path):
    register = _load(
        tmp_path,
        _base_data(),
        valid_capability_ids={"mass_rearing"},
        valid_sector_ids={"insect_feed"},
        valid_source_keys={REFERENCE_KEY},
    )
    assert len(register.principles) == 1
    assert len(register.physical_bounds) == 1

    bound = register.bound_by_id("bound-area")
    assert bound.exponent == 2.0
    assert bound.theorem == "area_scaling"
    assert bound.source == REFERENCE_KEY
    assert bound.confidence == "high"
    assert bound.tag == "FACT"

    principle = register.principle_by_id("principle-lattice")
    assert principle.organisms == ("termite",)
    assert principle.capability_ids == ("mass_rearing",)
    assert principle.formal_bound_ids == ("bound-area",)
    assert principle.transfer_status == "pilot"


def test_lookups_raise_for_unknown_ids(tmp_path):
    register = _load(tmp_path, _base_data())
    with pytest.raises(KeyError, match="unknown biomimetic principle"):
        register.principle_by_id("ghost")
    with pytest.raises(KeyError, match="unknown physical bound"):
        register.bound_by_id("ghost")


def test_physical_bound_rows(tmp_path):
    register = _load(tmp_path, _base_data())
    assert bm.physical_bound_rows(register) == [
        {
            "id": "bound-area",
            "name": "Area scaling",
            "quantity": "scaling_exponent",
            "exponent": 2.0,
            "theorem": "area_scaling",
            "source": REFERENCE_KEY,
            "confidence": "high",
            "tag": "FACT",
            "interpretation": "Area grows with the square of length.",
        }
    ]


def test_unknown_top_level_key(tmp_path):
    data = _base_data()
    data["extra"] = {}
    with pytest.raises(ValueError, match="unknown top-level keys"):
        _load(tmp_path, data)


def test_unknown_meta_key(tmp_path):
    data = _base_data()
    data["meta"]["typo"] = "x"
    with pytest.raises(ValueError, match="meta unknown keys"):
        _load(tmp_path, data)


def test_unknown_bound_key(tmp_path):
    data = _base_data()
    data["physical_bounds"][0]["typo"] = "x"
    with pytest.raises(ValueError, match=r"physical_bounds\[0\] unknown keys"):
        _load(tmp_path, data)


def test_unknown_principle_key(tmp_path):
    data = _base_data()
    data["principles"][0]["typo"] = "x"
    with pytest.raises(ValueError, match=r"principles\[0\] unknown keys"):
        _load(tmp_path, data)


def test_duplicate_bound_id(tmp_path):
    data = _base_data()
    data["physical_bounds"].append(copy.deepcopy(data["physical_bounds"][0]))
    with pytest.raises(ValueError, match="duplicate physical bound id"):
        _load(tmp_path, data)


def test_duplicate_principle_id(tmp_path):
    data = _base_data()
    data["principles"].append(copy.deepcopy(data["principles"][0]))
    with pytest.raises(ValueError, match="duplicate biomimetic principle id"):
        _load(tmp_path, data)


def test_missing_bound_field(tmp_path):
    data = _base_data()
    del data["physical_bounds"][0]["theorem"]
    with pytest.raises(ValueError, match="missing required keys"):
        _load(tmp_path, data)


def test_missing_principle_field(tmp_path):
    data = _base_data()
    del data["principles"][0]["claim"]
    with pytest.raises(ValueError, match="missing required keys"):
        _load(tmp_path, data)


def test_empty_required_string_rejected(tmp_path):
    data = _base_data()
    data["principles"][0]["name"] = "  "
    with pytest.raises(ValueError, match="name must be a non-empty string"):
        _load(tmp_path, data)


def test_non_finite_exponent_rejected(tmp_path):
    data = _base_data()
    data["physical_bounds"][0]["exponent"]["value"] = float("nan")
    with pytest.raises(ValueError, match="finite"):
        _load(tmp_path, data)


@pytest.mark.parametrize("value", [10.01, -10.01])
def test_scaling_exponent_out_of_range_rejected(tmp_path, value):
    data = _base_data()
    data["physical_bounds"][0]["exponent"]["value"] = value
    with pytest.raises(ValueError, match=r"\[-10, 10\]"):
        _load(tmp_path, data)


@pytest.mark.parametrize("value", [10.0, -10.0])
def test_dimensionless_ratio_extremes_accepted(tmp_path, value):
    data = _base_data()
    data["physical_bounds"][0]["quantity"] = "dimensionless_ratio"
    data["physical_bounds"][0]["exponent"]["value"] = value
    register = _load(tmp_path, data)
    assert register.bound_by_id("bound-area").exponent == value


def test_angle_120_degrees_accepted(tmp_path):
    data = _base_data()
    data["physical_bounds"][0]["quantity"] = "angle_degrees"
    data["physical_bounds"][0]["exponent"]["value"] = 120
    register = _load(tmp_path, data)
    assert register.bound_by_id("bound-area").exponent == 120.0


@pytest.mark.parametrize("value", [0.0, 360.0])
def test_angle_boundaries_accepted(tmp_path, value):
    data = _base_data()
    data["physical_bounds"][0]["quantity"] = "angle_degrees"
    data["physical_bounds"][0]["exponent"]["value"] = value
    register = _load(tmp_path, data)
    assert register.bound_by_id("bound-area").exponent == value


def test_angle_above_360_rejected(tmp_path):
    data = _base_data()
    data["physical_bounds"][0]["quantity"] = "angle_degrees"
    data["physical_bounds"][0]["exponent"]["value"] = 361
    with pytest.raises(ValueError, match=r"\[0, 360\]"):
        _load(tmp_path, data)


def test_cosine_ratio_above_one_rejected(tmp_path):
    data = _base_data()
    data["physical_bounds"][0]["quantity"] = "cosine_ratio"
    data["physical_bounds"][0]["exponent"]["value"] = 1.01
    with pytest.raises(ValueError, match=r"\[-1, 1\]"):
        _load(tmp_path, data)


@pytest.mark.parametrize("value", [-1.0, 1.0])
def test_cosine_ratio_extremes_accepted(tmp_path, value):
    data = _base_data()
    data["physical_bounds"][0]["quantity"] = "cosine_ratio"
    data["physical_bounds"][0]["exponent"]["value"] = value
    register = _load(tmp_path, data)
    assert register.bound_by_id("bound-area").exponent == value


def test_unknown_quantity_rejected(tmp_path):
    data = _base_data()
    data["physical_bounds"][0]["quantity"] = "area"
    with pytest.raises(ValueError, match="not a recognized exponent quantity"):
        _load(tmp_path, data)


def test_series_exponent_rejected(tmp_path):
    data = _base_data()
    data["physical_bounds"][0]["exponent"]["value"] = [1, 2]
    with pytest.raises(ValueError, match="scalar number"):
        _load(tmp_path, data)


def test_unknown_formal_bound(tmp_path):
    data = _base_data()
    data["principles"][0]["formal_bound_ids"] = ["bound-ghost"]
    with pytest.raises(ValueError, match="formal_bound_ids unknown"):
        _load(tmp_path, data)


def test_missing_lean_theorem(tmp_path):
    data = _base_data()
    data["physical_bounds"][0]["theorem"] = "not_a_theorem"
    with pytest.raises(ValueError, match="not declared in the Lean"):
        _load(tmp_path, data)


def test_missing_lean_file(tmp_path):
    with pytest.raises(FileNotFoundError, match="Lean physical bounds file not found"):
        _load(tmp_path, _base_data(), lean_path=tmp_path / "missing.lean")


def test_missing_references_file(tmp_path):
    with pytest.raises(FileNotFoundError, match="references file not found"):
        _load(tmp_path, _base_data(), references_path=tmp_path / "missing.md")


def test_unknown_capability_when_validated(tmp_path):
    data = _base_data()
    data["principles"][0]["capability_ids"] = ["ghost_capability"]
    with pytest.raises(ValueError, match="unknown capabilities"):
        _load(tmp_path, data, valid_capability_ids={"mass_rearing"})


def test_unknown_sector_when_validated(tmp_path):
    data = _base_data()
    data["principles"][0]["sector_ids"] = ["ghost_sector"]
    with pytest.raises(ValueError, match="unknown sectors"):
        _load(tmp_path, data, valid_sector_ids={"insect_feed"})


def test_unknown_evidence_key(tmp_path):
    data = _base_data()
    data["principles"][0]["evidence_keys"] = ["GHOST-2026"]
    with pytest.raises(ValueError, match="missing from references"):
        _load(tmp_path, data)


def test_evidence_key_not_in_valid_source_keys(tmp_path):
    data = _base_data()
    with pytest.raises(ValueError, match="not in valid source keys"):
        _load(tmp_path, data, valid_source_keys={"OTHER-2026"})


def test_bad_transfer_status(tmp_path):
    data = _base_data()
    data["principles"][0]["transfer_status"] = "deployed"
    with pytest.raises(ValueError, match="transfer_status"):
        _load(tmp_path, data)


def test_duplicate_tuple_entries_rejected(tmp_path):
    data = _base_data()
    data["principles"][0]["organisms"] = ["termite", "termite"]
    with pytest.raises(ValueError, match="organisms must not contain duplicates"):
        _load(tmp_path, data)


def test_non_string_tuple_entry_rejected(tmp_path):
    data = _base_data()
    data["principles"][0]["organisms"] = ["termite", 3]
    with pytest.raises(ValueError, match="organisms must be a list of non-empty strings"):
        _load(tmp_path, data)


def _summary_register(tmp_path):
    data = _base_data()
    second = copy.deepcopy(data["principles"][0])
    second.update(
        {
            "id": "principle-enzymes",
            "name": "Enzyme cascade",
            "capability_ids": ["bioprocessing", "protein_meal_product"],
            "sector_ids": ["insect_feed", "biocontrol"],
            "transfer_status": "commercial",
        }
    )
    data["principles"].append(second)
    return _load(
        tmp_path,
        data,
        valid_capability_ids={"mass_rearing", "bioprocessing", "protein_meal_product"},
        valid_sector_ids={"insect_feed", "biocontrol"},
    )


def test_summary_counts(tmp_path):
    register = _summary_register(tmp_path)
    graph = nx.DiGraph()
    graph.add_node("mass_rearing", trl=4)
    graph.add_node("bioprocessing", trl=6)
    graph.add_node("protein_meal_product", trl=7)

    summary = bm.biomimetics_summary(register, graph)
    assert summary["principle_count"] == 2
    assert summary["bound_count"] == 1
    assert summary["transfer_status_counts"] == {
        "commercial": 1,
        "pilot": 1,
        "research": 0,
    }
    assert summary["capability_count"] == 3
    assert summary["sector_count"] == 2
    assert summary["min_capability_trl"] == 4


def test_summary_unknown_capability_raises(tmp_path):
    register = _summary_register(tmp_path)
    graph = nx.DiGraph()
    graph.add_node("mass_rearing", trl=4)
    graph.add_node("bioprocessing", trl=6)
    with pytest.raises(ValueError, match="unknown capability"):
        bm.biomimetics_summary(register, graph)


def test_summary_missing_trl_raises(tmp_path):
    register = _summary_register(tmp_path)
    graph = nx.DiGraph()
    graph.add_node("mass_rearing", trl=4)
    graph.add_node("bioprocessing")
    graph.add_node("protein_meal_product", trl=7)
    with pytest.raises(ValueError, match="no numeric trl"):
        bm.biomimetics_summary(register, graph)


def test_real_lean_file_binds_theorem(tmp_path):
    # The only test bound to the real formalization: synthetic YAML and refs,
    # real Lean theorem names.
    register = _load(tmp_path, _base_data(), lean_path=REAL_LEAN)
    assert register.bound_by_id("bound-area").theorem == "area_scaling"


def _real_register_with_links():
    """Load the live register plus the Tech Tree and evidence records it cites."""
    sectors = load_sectors()
    sector_ids = {sector.id for sector in sectors}
    graph = build_tech_tree(valid_sector_ids=sector_ids)
    records = load_evidence_register(
        valid_sector_ids=sector_ids,
        valid_capability_ids=set(graph.nodes),
    )
    evidence_keys = {record.source_key for record in records}
    register = bm.load_biomimetics(
        valid_capability_ids=set(graph.nodes),
        valid_sector_ids=sector_ids,
        valid_source_keys=evidence_keys,
    )
    return register, graph, sector_ids, evidence_keys


def test_real_biomimetics_register_loads():
    register = bm.load_biomimetics()
    assert len(register.principles) == 6
    assert len(register.physical_bounds) == 16
    assert len(register.physical_bounds) >= 13


def test_real_principle_references_resolve():
    register, graph, sector_ids, evidence_keys = _real_register_with_links()
    capability_ids = set(graph.nodes)
    for principle in register.principles:
        assert set(principle.capability_ids) <= capability_ids
        assert set(principle.sector_ids) <= sector_ids
        assert set(principle.evidence_keys) <= evidence_keys
        assert set(principle.formal_bound_ids) <= {bound.id for bound in register.physical_bounds}


def test_real_bounds_name_declared_lean_theorems():
    register = bm.load_biomimetics()
    lean_text = REAL_LEAN.read_text(encoding="utf-8")
    declared = set(
        re.findall(
            r"^[ \t]*theorem[ \t]+([A-Za-z_][A-Za-z0-9_'.]*)",
            lean_text,
            re.MULTILINE,
        )
    )
    assert declared
    for bound in register.physical_bounds:
        assert bound.theorem in declared


def test_real_rhombic_half_and_interior_bounds_are_distinct():
    register = bm.load_biomimetics()
    half = register.bound_by_id("rhombic_half_angle_cos_sq")
    obtuse = register.bound_by_id("rhombic_interior_obtuse_cos")
    acute = register.bound_by_id("rhombic_interior_acute_cos")

    assert half.theorem == "rhombic_cell_closure_cos_sq"
    assert obtuse.theorem == "rhombic_interior_obtuse_cos"
    assert acute.theorem == "rhombic_interior_acute_cos"
    assert half.exponent == pytest.approx(1 / 3)
    assert obtuse.exponent == pytest.approx(-1 / 3)
    assert acute.exponent == pytest.approx(1 / 3)
    assert half.exponent != obtuse.exponent
    assert half.quantity == obtuse.quantity == acute.quantity == "cosine_ratio"
    assert len({half.id, obtuse.id, acute.id}) == 3


def test_real_summary_counts():
    register, graph, _sector_ids, _evidence_keys = _real_register_with_links()
    summary = bm.biomimetics_summary(register, graph)
    assert summary["principle_count"] == 6
    assert summary["bound_count"] == 16
    assert summary["transfer_status_counts"] == {
        "commercial": 0,
        "pilot": 0,
        "research": 6,
    }
    assert summary["capability_count"] == 5
    assert summary["sector_count"] == 4
    assert summary["min_capability_trl"] == 3
