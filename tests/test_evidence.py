"""Tests for the general evidence register (real YAML, no mocks)."""

from __future__ import annotations

import re
import textwrap
from datetime import date, timedelta

import pytest

from entotech import evidence as ev
from entotech.config import load_yaml
from entotech.corpus import EntoTechCorpus
from entotech.project_paths import MANUSCRIPT_DIR, RECALIBRATION_DECISIONS_YAML


def _refs(tmp_path, keys: tuple[str, ...] = ("TEST-SOURCE",)):
    p = tmp_path / "99_references.md"
    p.write_text("\n".join(f"- **[{k}]** Example source." for k in keys), encoding="utf-8")
    return p


def _register(tmp_path, body: str):
    p = tmp_path / "evidence_register.yaml"
    p.write_text(textwrap.dedent(body), encoding="utf-8")
    return p


def _valid_yaml(record_id: str = "r1", source_key: str = "TEST-SOURCE") -> str:
    return f"""
    evidence:
      - id: {record_id}
        topic: safety
        sector_ids: [insect_feed]
        capability_ids: [mass_rearing]
        statement: "A sourced fact for diligence."
        value: 1
        unit: count
        source_key: {source_key}
        source_url: https://example.test/source
        source_type: official
        confidence: high
        tag: FACT
        checked_date: "2026-06-02"
        paper_use: "Use it as a gate."
    """


def test_load_evidence_register_accepts_filing_source_type(tmp_path):
    records = ev.load_evidence_register(
        _register(tmp_path, _valid_yaml().replace("source_type: official", "source_type: filing")),
        valid_sector_ids={"insect_feed"},
        valid_capability_ids={"mass_rearing"},
        references_path=_refs(tmp_path),
    )
    assert records[0].source_type == "filing"


def test_load_evidence_register_accepts_valid_record(tmp_path):
    records = ev.load_evidence_register(
        _register(tmp_path, _valid_yaml()),
        valid_sector_ids={"insect_feed"},
        valid_capability_ids={"mass_rearing"},
        references_path=_refs(tmp_path),
    )
    assert len(records) == 1
    assert records[0].id == "r1"
    assert records[0].sector_ids == ("insect_feed",)
    assert records[0].checked_date.isoformat() == "2026-06-02"


def test_load_evidence_register_rejects_bad_tag(tmp_path):
    p = _register(tmp_path, _valid_yaml().replace("tag: FACT", "tag: ASSERTION"))
    with pytest.raises(ValueError, match="tag"):
        ev.load_evidence_register(
            p,
            valid_sector_ids={"insect_feed"},
            valid_capability_ids={"mass_rearing"},
            references_path=_refs(tmp_path),
        )


def test_load_evidence_register_rejects_bad_confidence(tmp_path):
    p = _register(tmp_path, _valid_yaml().replace("confidence: high", "confidence: certain"))
    with pytest.raises(ValueError, match="confidence"):
        ev.load_evidence_register(
            p,
            valid_sector_ids={"insect_feed"},
            valid_capability_ids={"mass_rearing"},
            references_path=_refs(tmp_path),
        )


def test_load_evidence_register_rejects_unknown_record_key(tmp_path):
    p = _register(
        tmp_path,
        _valid_yaml().replace(
            'paper_use: "Use it as a gate."', 'paper_use: "Use it as a gate."\n        typo: 1'
        ),
    )
    with pytest.raises(ValueError, match="unknown keys"):
        ev.load_evidence_register(
            p,
            valid_sector_ids={"insect_feed"},
            valid_capability_ids={"mass_rearing"},
            references_path=_refs(tmp_path),
        )


def test_load_evidence_register_rejects_empty_register(tmp_path):
    p = _register(tmp_path, "evidence: []\n")
    with pytest.raises(ValueError, match="no evidence records defined"):
        ev.load_evidence_register(
            p,
            valid_sector_ids={"insect_feed"},
            valid_capability_ids={"mass_rearing"},
            references_path=_refs(tmp_path),
        )


def test_load_evidence_register_rejects_bad_source_type(tmp_path):
    p = _register(tmp_path, _valid_yaml().replace("source_type: official", "source_type: rumor"))
    with pytest.raises(ValueError, match="source_type"):
        ev.load_evidence_register(
            p,
            valid_sector_ids={"insect_feed"},
            valid_capability_ids={"mass_rearing"},
            references_path=_refs(tmp_path),
        )


def test_load_evidence_register_rejects_bad_url(tmp_path):
    p = _register(
        tmp_path,
        _valid_yaml().replace(
            "source_url: https://example.test/source",
            "source_url: not-a-url",
        ),
    )
    with pytest.raises(ValueError, match="source_url"):
        ev.load_evidence_register(
            p,
            valid_sector_ids={"insect_feed"},
            valid_capability_ids={"mass_rearing"},
            references_path=_refs(tmp_path),
        )


def test_load_evidence_register_rejects_bad_date(tmp_path):
    p = _register(
        tmp_path, _valid_yaml().replace('checked_date: "2026-06-02"', 'checked_date: "June 2"')
    )
    with pytest.raises(ValueError, match="ISO date"):
        ev.load_evidence_register(
            p,
            valid_sector_ids={"insect_feed"},
            valid_capability_ids={"mass_rearing"},
            references_path=_refs(tmp_path),
        )


def test_load_evidence_register_rejects_future_checked_date(tmp_path):
    future = (date.today() + timedelta(days=1)).isoformat()
    p = _register(
        tmp_path,
        _valid_yaml().replace('checked_date: "2026-06-02"', f'checked_date: "{future}"'),
    )
    with pytest.raises(ValueError, match="future"):
        ev.load_evidence_register(
            p,
            valid_sector_ids={"insect_feed"},
            valid_capability_ids={"mass_rearing"},
            references_path=_refs(tmp_path),
        )


def test_load_evidence_register_rejects_non_string_unit(tmp_path):
    p = _register(tmp_path, _valid_yaml().replace("unit: count", "unit: 123"))
    with pytest.raises(ValueError, match="unit"):
        ev.load_evidence_register(
            p,
            valid_sector_ids={"insect_feed"},
            valid_capability_ids={"mass_rearing"},
            references_path=_refs(tmp_path),
        )


def test_load_evidence_register_rejects_duplicate_ids(tmp_path):
    p = _register(
        tmp_path,
        """
        evidence:
          - id: dup
            topic: safety
            sector_ids: [insect_feed]
            capability_ids: [mass_rearing]
            statement: "A sourced fact for diligence."
            source_key: TEST-SOURCE
            source_url: https://example.test/source
            source_type: official
            confidence: high
            tag: FACT
            checked_date: "2026-06-02"
            paper_use: "Use it as a gate."
          - id: dup
            topic: safety
            sector_ids: [insect_feed]
            capability_ids: [mass_rearing]
            statement: "A second sourced fact for diligence."
            source_key: TEST-SOURCE
            source_url: https://example.test/source
            source_type: official
            confidence: high
            tag: FACT
            checked_date: "2026-06-02"
            paper_use: "Use it as a gate."
        """,
    )
    with pytest.raises(ValueError, match="duplicate evidence id"):
        ev.load_evidence_register(
            p,
            valid_sector_ids={"insect_feed"},
            valid_capability_ids={"mass_rearing"},
            references_path=_refs(tmp_path),
        )


def test_load_evidence_register_rejects_unknown_sector(tmp_path):
    p = _register(
        tmp_path,
        _valid_yaml().replace("sector_ids: [insect_feed]", "sector_ids: [ghost]"),
    )
    with pytest.raises(ValueError, match="unknown sectors"):
        ev.load_evidence_register(
            p,
            valid_sector_ids={"insect_feed"},
            valid_capability_ids={"mass_rearing"},
            references_path=_refs(tmp_path),
        )


def test_load_evidence_register_rejects_unknown_capability(tmp_path):
    p = _register(
        tmp_path,
        _valid_yaml().replace("capability_ids: [mass_rearing]", "capability_ids: [ghost]"),
    )
    with pytest.raises(ValueError, match="unknown capabilities"):
        ev.load_evidence_register(
            p,
            valid_sector_ids={"insect_feed"},
            valid_capability_ids={"mass_rearing"},
            references_path=_refs(tmp_path),
        )


def test_load_evidence_register_requires_reference_key(tmp_path):
    p = _register(tmp_path, _valid_yaml(source_key="MISSING"))
    with pytest.raises(ValueError, match="missing from references"):
        ev.load_evidence_register(
            p,
            valid_sector_ids={"insect_feed"},
            valid_capability_ids={"mass_rearing"},
            references_path=_refs(tmp_path),
        )


def test_topic_and_sector_helpers():
    corpus = EntoTechCorpus.load()
    safety = corpus.evidence_by_topic("safety")
    assert {r.id for r in safety} == {"efsa_insect_food_feed_hazard_frame"}
    feed_records = corpus.evidence_for_sector("insect_feed")
    assert {r.id for r in feed_records} >= {
        "efsa_insect_food_feed_hazard_frame",
        "alltech_feed_scale_2025",
    }
    mass_rearing_records = corpus.evidence_for_capability("mass_rearing")
    assert {r.id for r in mass_rearing_records} >= {
        "efsa_insect_food_feed_hazard_frame",
        "alltech_feed_scale_2025",
    }
    with pytest.raises(KeyError, match="unknown capability"):
        corpus.evidence_for_capability("ghost_capability")


def test_real_register_source_keys_exist_in_references():
    records = EntoTechCorpus.load().evidence_records
    ids = {r.id for r in records}
    assert len(records) == 49
    assert {
        "ipbes_global_pollination_dependence_2016",
        "iffo_fishmeal_substitution_target_2025",
        "rabobank_insect_protein_demand_2030",
        "rethink_insect_farming_investment_2024",
        "rollins_incumbent_pest_control_revenue_2024",
        "bsf_lauric_acid_lipid_optionality_2023",
    } <= ids
    assert {
        "eu_insect_pap_feed_authorization_2021",
        "wwf_bsf_meal_cost_model_2030",
        "fao_entomophagy_baseline_2013",
        "us_pollination_services_2024",
        "epa_termite_structural_damage_frame",
    } <= ids
    assert {
        "usda_biological_control_program_frame",
        "india_sericulture_raw_silk_2025",
        "firefly_luciferase_biotech_platform_2018",
        "epa_ipm_structural_control_principles_2025",
        "cdc_public_health_ipm_components_2024",
        "inserco_sericulture_global_footprint_2026",
        "faostat_cocoon_time_series_boundary_2024",
        "silk_fibroin_tissue_engineering_review_2022",
        "bioluminescent_biosensors_drug_discovery_2024",
        "bioluminescent_systems_undercharacterized_2019",
        "aphis_modified_organism_regulatory_gate_2025",
        "clinicaltrials_maggot_phase3_debridement_2010",
    } <= ids
    assert {
        "aphis_biocontrol_permit_gate_2026",
        "aphis_biocontrol_program_release_monitoring_2026",
        "ipiff_insect_pap_capacity_forecast_2030",
        "usda_honey_income_colony_base_2025",
        "usda_honey_bee_colony_losses_2025",
        "fda_medical_maggots_device_clearance_2004",
        "insect_amp_review_discovery_stage_2021",
        "who_global_vector_control_response_2030",
        "cdc_wolbachia_targeted_release_regulation_2024",
        "usda_screwworm_sit_infrastructure_2026",
    } <= ids
    assert {
        "who_vector_borne_disease_burden_2024",
        "epa_biopesticide_registration_gate_2026",
        "fda_animal_food_ingredient_premarket_2026",
        "usda_honey_2026_operating_base",
    } <= ids
    assert {
        "aphis_live_insects_mites_permit_boundary_2025",
        "cordis_chitin_bioplastic_bsf_project_2023",
        "edible_insect_acceptance_marketing_review_2023",
        "proactive_biological_control_review_2024",
        "plos_honey_bee_virus_vector_colony_loss_2026",
        "gallai_pollination_value_evidence_2009",
    } <= ids
    assert all(r.source_key for r in records)


def test_real_register_checked_dates_are_valid_and_not_future():
    records = EntoTechCorpus.load().evidence_records
    as_of = date(2026, 6, 5)
    assert all(record.checked_date <= as_of for record in records)
    assert {record.source_type for record in records} <= ev.VALID_SOURCE_TYPES


def test_real_evidence_register_includes_latest_official_provenance_pass():
    records = {record.id: record for record in EntoTechCorpus.load().evidence_records}
    expected = {
        "who_vector_borne_disease_burden_2024": "WHO-VECTOR-BORNE-2024",
        "epa_biopesticide_registration_gate_2026": "EPA-BIOPESTICIDES-2026",
        "fda_animal_food_ingredient_premarket_2026": "FDA-ANIMAL-FOOD-INGREDIENTS-2026",
        "usda_honey_2026_operating_base": "USDA-HONEY-2026",
    }
    for record_id, source_key in expected.items():
        assert records[record_id].source_key == source_key
        assert records[record_id].source_type == "official"
        assert records[record_id].tag == "FACT"
        assert records[record_id].confidence == "high"


def test_real_evidence_register_includes_source_gap_closure_pass():
    records = {record.id: record for record in EntoTechCorpus.load().evidence_records}
    expected = {
        "aphis_live_insects_mites_permit_boundary_2025": (
            "APHIS-LIVE-INSECTS-2025",
            "official",
            ("bioluminescent_novelty",),
        ),
        "cordis_chitin_bioplastic_bsf_project_2023": (
            "CORDIS-CHITINBIOPLASTIC-2023",
            "official",
            ("insect_biomaterials",),
        ),
        "edible_insect_acceptance_marketing_review_2023": (
            "EDIBLE-INSECT-ACCEPTANCE-2023",
            "peer_reviewed",
            ("insect_food",),
        ),
        "proactive_biological_control_review_2024": (
            "BIOCONTROL-PROACTIVE-2024",
            "peer_reviewed",
            ("biocontrol",),
        ),
        "plos_honey_bee_virus_vector_colony_loss_2026": (
            "PLOS-HONEY-BEE-LOSS-2026",
            "peer_reviewed",
            ("managed_pollination", "apiculture_tech"),
        ),
        "gallai_pollination_value_evidence_2009": (
            "GALLAI-2009",
            "peer_reviewed",
            ("managed_pollination", "apiculture_tech"),
        ),
    }
    for record_id, (source_key, source_type, sectors) in expected.items():
        record = records[record_id]
        assert record.source_key == source_key
        assert record.source_type == source_type
        assert record.tag == "FACT"
        assert record.confidence == "high"
        assert record.checked_date == date(2026, 6, 5)
        assert record.sector_ids == sectors


def test_recalibration_source_keys_exist_in_references():
    references = (MANUSCRIPT_DIR / "99_references.md").read_text(encoding="utf-8")
    known_keys = set(re.findall(r"\[([A-Z0-9][A-Z0-9_-]+)\]", references))
    data = load_yaml(RECALIBRATION_DECISIONS_YAML, allowed_top_keys={"meta", "decisions"})
    keys = {key for row in data["decisions"] for key in row["source_keys"]}
    assert keys <= known_keys
