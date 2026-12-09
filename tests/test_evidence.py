"""Tests for the general evidence register (real YAML)."""

from __future__ import annotations

import re
import textwrap
from datetime import date, timedelta

import pytest

from entotech import evidence as ev
from entotech.config import load_yaml
from entotech.corpus import EntoTechCorpus
from entotech.methodology import EVIDENCE_AS_OF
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


@pytest.mark.parametrize("source_type", ["filing", "primary_source"])
def test_load_evidence_register_accepts_additional_source_types(tmp_path, source_type):
    records = ev.load_evidence_register(
        _register(
            tmp_path,
            _valid_yaml().replace("source_type: official", f"source_type: {source_type}"),
        ),
        valid_sector_ids={"insect_feed"},
        valid_capability_ids={"mass_rearing"},
        references_path=_refs(tmp_path),
    )
    assert records[0].source_type == source_type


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


def test_load_evidence_register_validates_reported_source_values(tmp_path):
    evidence_yaml = _valid_yaml().replace(
        'paper_use: "Use it as a gate."',
        'paper_use: "Use it as a gate."\n'
        "        source_values:\n"
        '          million_acres: {value: 1.75, locator: "Table 2, acreage row"}',
    )
    records = ev.load_evidence_register(
        _register(tmp_path, evidence_yaml), references_path=_refs(tmp_path)
    )
    assert records[0].source_values == {
        "million_acres": ev.SourceValue(1.75, "Table 2, acreage row")
    }

    with pytest.raises(ValueError, match="million_acres.value must be a finite number"):
        ev.load_evidence_register(
            _register(tmp_path, evidence_yaml.replace("value: 1.75", "value: true")),
            references_path=_refs(tmp_path),
        )

    with pytest.raises(ValueError, match="million_acres.locator"):
        ev.load_evidence_register(
            _register(
                tmp_path, evidence_yaml.replace('locator: "Table 2, acreage row"', 'locator: ""')
            ),
            references_path=_refs(tmp_path),
        )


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
    assert len(records) >= 151
    assert {
        "aristotle_historia_animalium_insects_bees_pre1500",
        "varro_beekeeping_agronomy_pre1500",
        "virgil_georgics_book_iv_beekeeping_pre1500",
        "columella_de_re_rustica_book_ix_beekeeping_pre1500",
        "dioscorides_de_materia_medica_insect_products_pre1500",
        "pliny_natural_history_insects_bees_silk_pre1500",
        "palladius_opus_agriculturae_beekeeping_pre1500",
        "jia_qimin_yaoshu_sericulture_pre1500",
        "geoponica_bees_pest_compilation_pre1500",
        "ibn_al_awwam_kitab_al_filaha_beekeeping_pre1500",
        "song_tiangong_kaiwu_sericulture_1637",
        "aldrovandi_de_insectis_1602",
        "hooke_micrographia_insect_microscopy_1665",
        "redi_insect_generation_experiments_1668",
        "malpighi_bombyx_anatomy_1669",
        "swammerdam_historia_insectorum_1685",
        "merian_caterpillar_metamorphosis_1679",
        "southall_treatise_buggs_domestic_pest_control_1730",
        "reaumur_memoires_insectes_experimental_entomology_1734",
        "linnaeus_systema_naturae_taxonomic_infrastructure_1758",
        "huber_leaf_hive_experimental_apiculture_1792",
        "kirby_spence_introduction_entomology_discipline_1816",
        "kollar_injurious_insects_practical_pest_manual_1840",
        "harris_massachusetts_injurious_insects_1841",
        "langstroth_movable_frame_hive_bee_space_1853",
        "curtis_farm_insects_field_crop_economic_entomology_1860",
        "pasteur_silkworm_disease_biosecurity_1870",
        "manson_filaria_mosquito_nurse_1878",
        "us_entomological_commission_locust_report_1878",
        "ormerod_manual_injurious_insects_1881",
        "finlay_mosquito_yellow_fever_vector_theory_1881",
        "dzierzon_rational_beekeeping_apiculture_infrastructure_1882",
        "taschenberg_schaden_nutzen_economic_entomology_1882",
        "holt_why_not_eat_insects_entomophagy_1885",
        "riley_koebele_vedalia_biocontrol_1888",
        "smith_economic_entomology_farmer_fruit_grower_1896",
        "ross_malaria_mosquito_cells_1897",
    } <= ids
    assert {
        "ipbes_global_pollination_dependence_2016",
        "iffo_fishmeal_substitution_target_2025",
        "rabobank_insect_protein_demand_2030",
        "rethink_insect_farming_investment_2024",
        "rollins_incumbent_pest_control_revenue_2024",
        "rollins_incumbent_pest_control_revenue_2025",
        "bsf_lauric_acid_lipid_optionality_2023",
    } <= ids
    assert {
        "eu_insect_pap_feed_authorization_2021",
        "wwf_bsf_meal_cost_model_2030",
        "fao_entomophagy_baseline_2013",
        "us_pollination_services_2024",
        "us_pollination_cost_report_2025",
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
        "silk_scaffold_translation_boundary_2026",
        "insect_pain_welfare_precaution_2022",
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
        "who_wolbachia_guideline_process_2026",
        "who_gmm_testing_framework_2021",
        "gene_drive_policy_phased_governance_2023",
        "epa_pollinator_protection_bmp_2026",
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
        "fda_human_food_ingredient_gras_additive_gate_2026",
        "north_america_edible_insect_regulatory_boundary_2023",
        "eu_novel_food_authorisation_timeline_2025",
        "western_insect_food_acceptance_review_2022",
        "efsa_edible_insect_allergenicity_cross_reactivity_2019",
        "insect_food_safety_contaminant_fraud_risks_2023",
        "fsa_edible_insect_process_allergen_risk_profile_2022",
        "mealworm_occupational_asthma_allergen_exposure_2026",
        "eu_insect_substrate_restrictions_2017",
        "eu_insect_frass_fertiliser_hygienisation_2021",
        "insect_frass_composition_safety_variability_2024",
        "mealworm_frass_field_soil_fertility_boundary_2025",
        "bsf_frass_composting_maize_performance_2025",
        "ipm_monitoring_ai_iot_boundary_2024",
        "epa_bed_bug_public_health_ipm_resistance_2025",
        "stored_grain_phosphine_resistance_assay_boundary_2024",
        "museum_heritage_ipm_monitoring_nonchemical_2015",
        "industrial_insect_rearing_invasion_biosecurity_2020",
        "who_amr_burden_pipeline_gap_2024",
        "who_malaria_insecticide_resistance_threat_2026",
        "lancet_countdown_dengue_climate_suitability_2024",
    } <= ids
    assert {
        "bsflm_price_roi_band_2023",
        "bsf_biowaste_lca_conditional_sustainability_2023",
        "bsfl_producer_cost_gap_2024",
        "insect_chitin_single_vendor_market_signal_2024",
        "insect_chitosan_translation_boundary_2025",
        "beneficial_insects_predatory_mite_vendor_split_2025",
        "sit_public_donor_business_model_boundary_2008",
        "innovafeed_decatur_pause_2025",
        "ultrasonic_pest_claim_substantiation_2001",
        "microwave_termite_thermal_control_limit_2020",
        "em_induction_termite_monitoring_boundary_2023",
        "agronutris_rethel_planned_capacity_2021",
        "agronutris_financing_capacity_ambition_2021",
        "agronutris_rescue_safeguard_boundary_2025",
    } <= ids
    assert all(r.source_key for r in records)


def test_real_register_checked_dates_are_valid_and_not_future():
    records = EntoTechCorpus.load().evidence_records
    assert all(record.checked_date <= EVIDENCE_AS_OF for record in records)
    assert {record.source_type for record in records} <= ev.VALID_SOURCE_TYPES


def test_real_evidence_register_includes_2026_06_30_frass_scholarship_pass():
    records = {record.id: record for record in EntoTechCorpus.load().evidence_records}
    expected = {
        "insect_frass_composition_safety_variability_2024": (
            "INSECT-FRASS-COMPOSITION-2024",
            "peer_reviewed",
            ("insect_feed", "farming_infrastructure", "insect_biomaterials"),
            "43/47/159",
            "pct_more_c_pct_more_n_kg_n_per_ha_at_5_mg_per_ha",
        ),
        "mealworm_frass_field_soil_fertility_boundary_2025": (
            "MEALWORM-FRASS-FIELD-2025",
            "peer_reviewed",
            ("insect_feed", "farming_infrastructure", "insect_biomaterials"),
            "10/12/44/58/61",
            "pct_soil_c_n_p_k_mg_increase_vs_ammonium_nitrate_high_frass_rate",
        ),
        "bsf_frass_composting_maize_performance_2025": (
            "BSF-FRASS-COMPOSTING-MAIZE-2025",
            "peer_reviewed",
            ("insect_feed", "farming_infrastructure", "insect_biomaterials"),
            "1.98/38",
            "tonnes_per_ha_composted_bsf_frass_maize_yield_and_pct_above_cattle_manure",
        ),
    }
    for record_id, (source_key, source_type, sectors, value, unit) in expected.items():
        record = records[record_id]
        assert record.source_key == source_key
        assert record.source_type == source_type
        assert record.tag == "FACT"
        assert record.confidence == "high"
        assert record.checked_date == date(2026, 6, 30)
        assert record.sector_ids == sectors
        assert record.value == value
        assert record.unit == unit


def test_real_evidence_register_includes_2026_perplexity_scholarship_refresh():
    records = {record.id: record for record in EntoTechCorpus.load().evidence_records}
    expected = {
        "who_wolbachia_guideline_process_2026": (
            "WHO-WOLBACHIA-GDG-2026",
            "official",
            ("vector_control_tech",),
            2027,
            "anticipated_who_recommendation_year_late",
        ),
        "eu_novel_food_authorisation_timeline_2025": (
            "NATURE-NOVEL-FOOD-TIMELINES-2025",
            "peer_reviewed",
            ("insect_food",),
            2.56,
            "years_mean_submission_to_publication",
        ),
        "bsf_biowaste_lca_conditional_sustainability_2023": (
            "BSF-BIOWASTE-LCA-2023",
            "peer_reviewed",
            ("insect_feed", "farming_infrastructure", "insect_biomaterials"),
            None,
            None,
        ),
        "western_insect_food_acceptance_review_2022": (
            "WESTERN-INSECT-ACCEPTANCE-2022",
            "peer_reviewed",
            ("insect_food",),
            None,
            None,
        ),
        "epa_pollinator_protection_bmp_2026": (
            "EPA-POLLINATOR-BMP-2026",
            "official",
            ("biocontrol", "managed_pollination", "apiculture_tech"),
            None,
            None,
        ),
        "who_gmm_testing_framework_2021": (
            "WHO-GMM-FRAMEWORK-2021",
            "official",
            ("vector_control_tech",),
            None,
            None,
        ),
        "gene_drive_policy_phased_governance_2023": (
            "GENE-DRIVE-POLICY-2023",
            "peer_reviewed",
            ("vector_control_tech",),
            None,
            None,
        ),
        "insect_pain_welfare_precaution_2022": (
            "INSECT-PAIN-REVIEW-2022",
            "peer_reviewed",
            ("insect_feed", "farming_infrastructure", "bioluminescent_novelty"),
            None,
            None,
        ),
        "silk_scaffold_translation_boundary_2026": (
            "SILK-DENTAL-SCAFFOLDS-2026",
            "peer_reviewed",
            ("sericulture_biomaterials", "insect_biomaterials"),
            None,
            None,
        ),
        "insect_chitosan_translation_boundary_2025": (
            "INSECT-CHITOSAN-APPLICATIONS-2025",
            "peer_reviewed",
            ("insect_biomaterials", "insect_pharma"),
            None,
            None,
        ),
        "efsa_edible_insect_allergenicity_cross_reactivity_2019": (
            "EFSA-INSECT-ALLERGENICITY-2019",
            "official",
            ("insect_food",),
            None,
            None,
        ),
        "eu_insect_substrate_restrictions_2017": (
            "EU-INSECT-SUBSTRATES-2017",
            "official",
            ("insect_feed", "farming_infrastructure"),
            None,
            None,
        ),
        "eu_insect_frass_fertiliser_hygienisation_2021": (
            "EU-FRASS-FERTILISER-2021",
            "official",
            ("insect_feed", "farming_infrastructure", "insect_biomaterials"),
            70,
            "celsius_minimum_frass_hygienisation_temperature",
        ),
        "ipm_monitoring_ai_iot_boundary_2024": (
            "IPM-MONITORING-AI-IOT-2024",
            "peer_reviewed",
            ("structural_pest_control", "biocontrol", "vector_control_tech"),
            None,
            None,
        ),
        "epa_bed_bug_public_health_ipm_resistance_2025": (
            "EPA-BED-BUG-IPM-2025",
            "official",
            ("structural_pest_control",),
            None,
            None,
        ),
        "stored_grain_phosphine_resistance_assay_boundary_2024": (
            "STORED-GRAIN-PHOSPHINE-RESISTANCE-2024",
            "peer_reviewed",
            ("structural_pest_control",),
            "13.3/37.7",
            "pct_resistant_under_two_phosphine_assay_protocols",
        ),
        "museum_heritage_ipm_monitoring_nonchemical_2015": (
            "MUSEUM-HERITAGE-IPM-2015",
            "peer_reviewed",
            ("structural_pest_control",),
            None,
            None,
        ),
        "insect_food_safety_contaminant_fraud_risks_2023": (
            "INSECT-FOOD-SAFETY-FRAUD-2023",
            "peer_reviewed",
            ("insect_food", "insect_feed", "farming_infrastructure"),
            None,
            None,
        ),
        "fsa_edible_insect_process_allergen_risk_profile_2022": (
            "FSA-EDIBLE-INSECT-RISK-2022",
            "official",
            ("insect_food", "insect_feed", "farming_infrastructure"),
            None,
            None,
        ),
        "mealworm_occupational_asthma_allergen_exposure_2026": (
            "MEALWORM-OCCUPATIONAL-ASTHMA-2026",
            "peer_reviewed",
            ("insect_food", "insect_feed", "farming_infrastructure"),
            None,
            None,
        ),
        "industrial_insect_rearing_invasion_biosecurity_2020": (
            "INDUSTRIAL-INSECT-INVASION-2020",
            "peer_reviewed",
            ("insect_feed", "insect_food", "farming_infrastructure", "bioluminescent_novelty"),
            None,
            None,
        ),
        "who_amr_burden_pipeline_gap_2024": (
            "WHO-AMR-FACTSHEET-2024",
            "official",
            ("insect_pharma",),
            1.27,
            "million_deaths_directly_attributable_to_bacterial_amr_2019",
        ),
        "who_malaria_insecticide_resistance_threat_2026": (
            "WHO-MALARIA-INSECTICIDE-RESISTANCE-2026",
            "official",
            ("vector_control_tech",),
            None,
            None,
        ),
        "lancet_countdown_dengue_climate_suitability_2024": (
            "LANCET-COUNTDOWN-DENGUE-2024",
            "peer_reviewed",
            ("vector_control_tech",),
            "46.3/10.7",
            "pct_increase_aedes_albopictus_aegypti_climatic_suitability_1951_60_to_2014_23",
        ),
    }
    for record_id, (source_key, source_type, sectors, value, unit) in expected.items():
        record = records[record_id]
        assert record.source_key == source_key
        assert record.source_type == source_type
        assert record.tag == "FACT"
        assert record.confidence == "high"
        assert record.checked_date == date(2026, 6, 29)
        assert record.sector_ids == sectors
        assert record.value == value
        assert record.unit == unit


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


def test_real_evidence_register_includes_2026_current_source_refresh():
    records = {record.id: record for record in EntoTechCorpus.load().evidence_records}
    expected = {
        "us_pollination_cost_report_2025": (
            "USDA-POLLINATION-2025",
            "official",
            209,
            "usd_per_colony_almond_pollination_fee_2025",
        ),
        "rollins_incumbent_pest_control_revenue_2025": (
            "ROLLINS-2025",
            "filing",
            3.76105,
            "billion_usd_fy2025_customer_service_revenue",
        ),
    }
    for record_id, (source_key, source_type, value, unit) in expected.items():
        record = records[record_id]
        assert record.source_key == source_key
        assert record.source_type == source_type
        assert record.tag == "FACT"
        assert record.confidence == "high"
        assert record.checked_date == date(2026, 6, 27)
        assert record.value == value
        assert record.unit == unit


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


def test_real_evidence_register_includes_2026_source_dossier_closure_pass():
    records = {record.id: record for record in EntoTechCorpus.load().evidence_records}
    expected = {
        "bsflm_price_roi_band_2023": (
            "MDPI-BSFLM-SHRIMP-2023",
            "peer_reviewed",
            "FACT",
            ("insect_feed", "farming_infrastructure"),
        ),
        "bsfl_producer_cost_gap_2024": (
            "RETHINK-BSFL-COSTS-2024",
            "trade_report",
            "ESTIMATE",
            ("insect_feed", "farming_infrastructure"),
        ),
        "insect_chitin_single_vendor_market_signal_2024": (
            "GMR-INSECT-CHITIN-2024",
            "trade_report",
            "ESTIMATE",
            ("insect_biomaterials",),
        ),
        "sit_public_donor_business_model_boundary_2008": (
            "IPPC-IAEA-SIT-BUSINESS",
            "official",
            "FACT",
            ("biocontrol", "vector_control_tech"),
        ),
        "innovafeed_decatur_pause_2025": (
            "INNOVAFEED-DECATUR-PAUSE-2025",
            "trade_report",
            "FACT",
            ("insect_feed", "farming_infrastructure"),
        ),
        "ultrasonic_pest_claim_substantiation_2001": (
            "FTC-ULTRASONIC-2001",
            "official",
            "FACT",
            ("structural_pest_control",),
        ),
        "microwave_termite_thermal_control_limit_2020": (
            "SCI-REP-MICROWAVE-TERMITE-2020",
            "peer_reviewed",
            "FACT",
            ("structural_pest_control",),
        ),
    }
    for record_id, (source_key, source_type, tag, sectors) in expected.items():
        record = records[record_id]
        assert record.source_key == source_key
        assert record.source_type == source_type
        assert record.tag == tag
        expected_checked_date = (
            date(2026, 6, 27) if record_id == "innovafeed_decatur_pause_2025" else date(2026, 6, 22)
        )
        assert record.checked_date == expected_checked_date
        assert record.sector_ids == sectors


def test_real_evidence_register_includes_2026_06_30_agronutris_scaleup_pass():
    records = {record.id: record for record in EntoTechCorpus.load().evidence_records}
    expected = {
        "agronutris_rethel_planned_capacity_2021": (
            "BUHLER-AGRONUTRIS-RETHEL-2021",
            "official",
            "FACT",
            ("insect_feed", "farming_infrastructure"),
            70000,
        ),
        "agronutris_financing_capacity_ambition_2021": (
            "MIROVA-AGRONUTRIS-FINANCING-2021",
            "official",
            "FACT",
            ("insect_feed", "farming_infrastructure"),
            280000,
        ),
        "agronutris_rescue_safeguard_boundary_2025": (
            "GLOBALPETS-AGRONUTRIS-RESCUE-2025",
            "trade_report",
            "FACT",
            ("insect_feed", "farming_infrastructure"),
            10,
        ),
    }
    for record_id, (source_key, source_type, tag, sectors, value) in expected.items():
        record = records[record_id]
        assert record.source_key == source_key
        assert record.source_type == source_type
        assert record.tag == tag
        assert record.checked_date == date(2026, 6, 30)
        assert record.sector_ids == sectors
        assert record.value == value


def test_real_evidence_register_includes_2026_06_30_operating_kpi_gap_pass():
    records = {record.id: record for record in EntoTechCorpus.load().evidence_records}
    record = records["industrial_insect_farming_kpi_data_gap_2025"]
    assert record.source_key == "INSECT-FARM-KPI-DATA-GAP-2025"
    assert record.source_type == "peer_reviewed"
    assert record.tag == "FACT"
    assert record.confidence == "high"
    assert record.checked_date == date(2026, 6, 30)
    assert record.sector_ids == ("insect_feed", "farming_infrastructure")
    assert record.value == 12
    assert record.unit == "western_actual_farm_lca_count_upper_bound_2025"
    assert "capacity utilization" in record.paper_use
    assert "automation downtime" in record.paper_use


def test_real_evidence_register_includes_2026_06_30_us_human_food_regulatory_pass():
    records = {record.id: record for record in EntoTechCorpus.load().evidence_records}
    expected = {
        "fda_human_food_ingredient_gras_additive_gate_2026": (
            "FDA-HUMAN-FOOD-INGREDIENT-GRAS-2026",
            "official",
            ("insect_food",),
            None,
        ),
        "north_america_edible_insect_regulatory_boundary_2023": (
            "NORTH-AMERICA-EDIBLE-INSECT-REGULATION-2023",
            "peer_reviewed",
            ("insect_food",),
            "GMP",
        ),
    }
    for record_id, (source_key, source_type, sectors, required_text) in expected.items():
        record = records[record_id]
        assert record.source_key == source_key
        assert record.source_type == source_type
        assert record.tag == "FACT"
        assert record.confidence == "high"
        assert record.checked_date == date(2026, 6, 30)
        assert record.sector_ids == sectors
        assert "GRAS" in record.statement
        assert "food-additive" in record.paper_use or "additive" in record.paper_use
        if required_text is not None:
            assert required_text in record.statement


def test_real_evidence_register_includes_pre1500_primary_source_chronology():
    records = {record.id: record for record in EntoTechCorpus.load().evidence_records}
    expected = {
        "aristotle_historia_animalium_insects_bees_pre1500": (
            "ARISTOTLE-HISTORIA-ANIMALIUM",
            -350,
            ("managed_pollination", "apiculture_tech", "farming_infrastructure"),
        ),
        "varro_beekeeping_agronomy_pre1500": (
            "VARRO-DE-RUSTICA",
            -37,
            ("managed_pollination", "apiculture_tech"),
        ),
        "virgil_georgics_book_iv_beekeeping_pre1500": (
            "VIRGIL-GEORGICS-IV",
            -29,
            ("managed_pollination", "apiculture_tech"),
        ),
        "columella_de_re_rustica_book_ix_beekeeping_pre1500": (
            "COLUMELLA-DE-RE-RUSTICA-IX",
            50,
            ("managed_pollination", "apiculture_tech"),
        ),
        "dioscorides_de_materia_medica_insect_products_pre1500": (
            "DIOSCORIDES-DE-MATERIA-MEDICA",
            70,
            ("insect_pharma", "apiculture_tech", "insect_biomaterials"),
        ),
        "pliny_natural_history_insects_bees_silk_pre1500": (
            "PLINY-NATURAL-HISTORY-XI",
            77,
            (
                "managed_pollination",
                "apiculture_tech",
                "sericulture_biomaterials",
                "structural_pest_control",
            ),
        ),
        "palladius_opus_agriculturae_beekeeping_pre1500": (
            "PALLADIUS-OPUS-AGRICULTURAE",
            400,
            ("managed_pollination", "apiculture_tech", "structural_pest_control"),
        ),
        "jia_qimin_yaoshu_sericulture_pre1500": (
            "JIA-QIMIN-YAOSHU-544",
            544,
            ("sericulture_biomaterials", "farming_infrastructure"),
        ),
        "geoponica_bees_pest_compilation_pre1500": (
            "GEOPONICA-AGRICULTURAL-PURSUITS",
            950,
            ("managed_pollination", "apiculture_tech", "biocontrol", "structural_pest_control"),
        ),
        "ibn_al_awwam_kitab_al_filaha_beekeeping_pre1500": (
            "IBN-AL-AWWAM-KITAB-AL-FILAHA",
            1180,
            ("managed_pollination", "apiculture_tech", "structural_pest_control"),
        ),
    }
    years = []
    for record_id, (source_key, year, sectors) in expected.items():
        record = records[record_id]
        years.append(record.value)
        assert record.source_key == source_key
        assert record.source_type == "primary_source"
        assert record.tag == "FACT"
        assert record.checked_date == date(2026, 6, 30)
        assert record.value == year
        assert record.sector_ids == sectors
        assert record.topic == "premodern_entotech_history"
        assert record.paper_use
    assert years == sorted(years)
    assert all(year < 1500 for year in years)


def test_real_evidence_register_includes_pre1900_applied_entomology_chronology():
    records = {record.id: record for record in EntoTechCorpus.load().evidence_records}
    expected = {
        "southall_treatise_buggs_domestic_pest_control_1730": (
            "SOUTHALL-TREATISE-BUGGS-1730",
            1730,
            "primary_source",
            ("structural_pest_control",),
        ),
        "reaumur_memoires_insectes_experimental_entomology_1734": (
            "REAUMUR-MEMOIRES-INSECTES-1734",
            1734,
            "primary_source",
            ("farming_infrastructure", "biocontrol", "apiculture_tech"),
        ),
        "linnaeus_systema_naturae_taxonomic_infrastructure_1758": (
            "LINNAEUS-SYSTEMA-NATURAE-1758",
            1758,
            "primary_source",
            ("farming_infrastructure", "biocontrol", "vector_control_tech"),
        ),
        "huber_leaf_hive_experimental_apiculture_1792": (
            "HUBER-NOUVELLES-OBSERVATIONS-ABEILLES-1792",
            1792,
            "primary_source",
            ("managed_pollination", "apiculture_tech", "farming_infrastructure"),
        ),
        "kirby_spence_introduction_entomology_discipline_1816": (
            "KIRBY-SPENCE-INTRO-ENTOMOLOGY-1816",
            1816,
            "primary_source",
            ("farming_infrastructure", "biocontrol", "structural_pest_control"),
        ),
        "kollar_injurious_insects_practical_pest_manual_1840": (
            "KOLLAR-INSECTS-INJURIOUS-1840",
            1840,
            "primary_source",
            ("biocontrol", "structural_pest_control", "farming_infrastructure"),
        ),
        "harris_massachusetts_injurious_insects_1841": (
            "HARRIS-MASSACHUSETTS-INSECTS-1841",
            1841,
            "primary_source",
            ("biocontrol", "structural_pest_control", "farming_infrastructure"),
        ),
        "langstroth_movable_frame_hive_bee_space_1853": (
            "LANGSTROTH-HIVE-HONEY-BEE-1853",
            1853,
            "primary_source",
            ("managed_pollination", "apiculture_tech", "farming_infrastructure"),
        ),
        "curtis_farm_insects_field_crop_economic_entomology_1860": (
            "CURTIS-FARM-INSECTS-1860",
            1860,
            "primary_source",
            ("biocontrol", "structural_pest_control", "farming_infrastructure"),
        ),
        "pasteur_silkworm_disease_biosecurity_1870": (
            "PASTEUR-VERS-A-SOIE-1870",
            1870,
            "primary_source",
            ("sericulture_biomaterials", "farming_infrastructure"),
        ),
        "manson_filaria_mosquito_nurse_1878": (
            "MANSON-FILARIA-MOSQUITO-1878",
            1878,
            "primary_source",
            ("vector_control_tech",),
        ),
        "us_entomological_commission_locust_report_1878": (
            "US-ENTOMOLOGICAL-COMMISSION-LOCUST-1878",
            1878,
            "primary_source",
            ("biocontrol", "structural_pest_control", "farming_infrastructure"),
        ),
        "ormerod_manual_injurious_insects_1881": (
            "ORMEROD-MANUAL-INJURIOUS-INSECTS-1881",
            1881,
            "primary_source",
            ("biocontrol", "structural_pest_control", "farming_infrastructure"),
        ),
        "finlay_mosquito_yellow_fever_vector_theory_1881": (
            "FINLAY-MOSQUITO-YELLOW-FEVER-1881",
            1881,
            "primary_source",
            ("vector_control_tech",),
        ),
        "dzierzon_rational_beekeeping_apiculture_infrastructure_1882": (
            "DZIERZON-RATIONAL-BEEKEEPING-1882",
            1882,
            "primary_source",
            ("managed_pollination", "apiculture_tech", "farming_infrastructure"),
        ),
        "taschenberg_schaden_nutzen_economic_entomology_1882": (
            "TASCHENBERG-SCHADEN-NUTZEN-1882",
            1882,
            "primary_source",
            (
                "biocontrol",
                "managed_pollination",
                "structural_pest_control",
                "sericulture_biomaterials",
            ),
        ),
        "holt_why_not_eat_insects_entomophagy_1885": (
            "HOLT-WHY-NOT-EAT-INSECTS-1885",
            1885,
            "primary_source",
            ("insect_food",),
        ),
        "riley_koebele_vedalia_biocontrol_1888": (
            "RILEY-KOEBELE-VEDALIA-1888",
            1888,
            "official",
            ("biocontrol", "farming_infrastructure"),
        ),
        "smith_economic_entomology_farmer_fruit_grower_1896": (
            "SMITH-ECONOMIC-ENTOMOLOGY-1896",
            1896,
            "primary_source",
            ("biocontrol", "structural_pest_control", "farming_infrastructure"),
        ),
        "ross_malaria_mosquito_cells_1897": (
            "ROSS-MALARIAL-MOSQUITOES-BMJ-1897",
            1897,
            "primary_source",
            ("vector_control_tech",),
        ),
    }
    years = []
    for record_id, (source_key, year, source_type, sectors) in expected.items():
        record = records[record_id]
        years.append(record.value)
        assert record.source_key == source_key
        assert record.source_type == source_type
        assert record.tag == "FACT"
        assert record.confidence == "high"
        assert record.checked_date == date(2026, 7, 1)
        assert record.value == year
        assert record.sector_ids == sectors
        assert record.topic == "premodern_entotech_history"
        assert record.paper_use
    assert years == sorted(years)
    assert all(1500 <= year < 1900 for year in years)


def test_recalibration_source_keys_exist_in_references():
    references = (MANUSCRIPT_DIR / "99_references.md").read_text(encoding="utf-8")
    known_keys = set(re.findall(r"\[([A-Z0-9][A-Z0-9_-]+)\]", references))
    data = load_yaml(RECALIBRATION_DECISIONS_YAML, allowed_top_keys={"meta", "decisions"})
    keys = {key for row in data["decisions"] for key in row["source_keys"]}
    assert keys <= known_keys


def test_record_value_as_int_coerces_numeric(tmp_path):
    records = ev.load_evidence_register(
        _register(tmp_path, _valid_yaml()),
        valid_sector_ids={"insect_feed"},
        valid_capability_ids={"mass_rearing"},
        references_path=_refs(tmp_path),
    )
    assert records[0].value_as_int() == 1


def test_record_value_as_int_rejects_bool_and_non_numeric(tmp_path):
    for bad in ("one", "not a year"):
        body = _valid_yaml().replace("value: 1", f"value: {bad!r}", 1)
        record = ev.load_evidence_register(
            _register(tmp_path, body),
            valid_sector_ids={"insect_feed"},
            valid_capability_ids={"mass_rearing"},
            references_path=_refs(tmp_path),
        )[0]
        with pytest.raises(ValueError, match="numeric integer"):
            record.value_as_int()


def test_record_value_as_int_rejects_boolean_true(tmp_path):
    body = _valid_yaml().replace("value: 1", "value: true", 1)
    record = ev.load_evidence_register(
        _register(tmp_path, body),
        valid_sector_ids={"insect_feed"},
        valid_capability_ids={"mass_rearing"},
        references_path=_refs(tmp_path),
    )[0]
    with pytest.raises(ValueError, match="numeric integer"):
        record.value_as_int()


def test_record_value_as_int_raises_when_absent(tmp_path):
    body = _valid_yaml().replace("        value: 1\n", "")
    record = ev.load_evidence_register(
        _register(tmp_path, body),
        valid_sector_ids={"insect_feed"},
        valid_capability_ids={"mass_rearing"},
        references_path=_refs(tmp_path),
    )[0]
    assert record.value is None
    with pytest.raises(ValueError, match="numeric integer"):
        record.value_as_int()
