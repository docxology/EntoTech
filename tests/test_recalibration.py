"""Tests for live binding of recalibration decisions."""

import pytest
import yaml

from entotech.corpus import EntoTechCorpus
from entotech.project_paths import RECALIBRATION_DECISIONS_YAML
from entotech.recalibration import load_recalibration_decisions
from entotech.sectors import load_sectors


def test_real_recalibrations_match_live_sector_values():
    corpus = EntoTechCorpus.load()
    revised = [row for row in corpus.recalibration_decisions if row.decision == "revised"]
    assert len(revised) >= 5
    assert all(
        row.revised_value == getattr(corpus.sector_by_id(row.sector_id), row.metric)
        for row in revised
    )


def test_recalibration_loader_rejects_live_value_drift(tmp_path):
    raw = yaml.safe_load(RECALIBRATION_DECISIONS_YAML.read_text(encoding="utf-8"))
    raw["decisions"][0]["revised_value"] = 0.24
    path = tmp_path / "recalibration_decisions.yaml"
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    with pytest.raises(ValueError, match="does not match live"):
        load_recalibration_decisions(path=path, sectors=load_sectors())


def test_recalibration_loader_rejects_unknown_source_key(tmp_path):
    raw = yaml.safe_load(RECALIBRATION_DECISIONS_YAML.read_text(encoding="utf-8"))
    raw["decisions"][0]["source_keys"] = ["UNKNOWN-SOURCE"]
    path = tmp_path / "recalibration_decisions.yaml"
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    with pytest.raises(ValueError, match="missing from references"):
        load_recalibration_decisions(path=path)


def test_recalibration_loader_rejects_duplicate_source_keys(tmp_path):
    raw = yaml.safe_load(RECALIBRATION_DECISIONS_YAML.read_text(encoding="utf-8"))
    raw["decisions"][0]["source_keys"] = [raw["decisions"][0]["source_keys"][0]] * 2
    path = tmp_path / "recalibration_decisions.yaml"
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    with pytest.raises(ValueError, match="must not contain duplicates"):
        load_recalibration_decisions(path=path)


def test_recalibration_loader_rejects_unknown_meta_key(tmp_path):
    raw = yaml.safe_load(RECALIBRATION_DECISIONS_YAML.read_text(encoding="utf-8"))
    raw["meta"]["typo"] = "x"
    path = tmp_path / "recalibration_decisions.yaml"
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    with pytest.raises(ValueError, match="meta unknown keys"):
        load_recalibration_decisions(path=path)
