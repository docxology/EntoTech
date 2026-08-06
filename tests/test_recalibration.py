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


# --- Negative-control scan of the recalibration row validator ---------------------


def _recal_base_row():
    return {
        "id": "r1",
        "target": "sectors.insect_feed.market_size_2024",
        "sector_id": "insect_feed",
        "metric": "market_size_2024",
        "prior_value": 1200.0,
        "revised_value": 1500.0,
        "unit": "USD_millions",
        "source_keys": ["FEED-MARKET"],
        "source_type": "trade_report",
        "confidence": "medium",
        "tag": "ESTIMATE",
        "decision": "revised",
        "rationale": "reviewed capacity and producer-cost evidence",
    }


def _recal_row(**override):
    row = _recal_base_row()
    row.update(override)
    return row


@pytest.mark.parametrize(
    "override,message",
    [
        ({"industry_code": 1}, "unknown keys"),
        ({"id": "   "}, "non-empty string"),
        ({"metric": "bogus"}, "not in"),
        ({"target": "sectors.x.market_size_2024"}, "target must be"),
        ({"source_keys": "FEED-MARKET"}, "non-empty list"),
        ({"source_keys": ["UNKNOWN-SOURCE"]}, "missing from references"),
        ({"source_keys": ["FEED-MARKET", "FEED-MARKET"]}, "must not contain duplicates"),
        ({"source_type": "bogus"}, "source_type"),
        ({"confidence": "bogus"}, "confidence"),
        ({"tag": "bogus"}, "tag"),
        ({"decision": "bogus"}, "decision"),
        ({"prior_value": float("nan")}, "finite number"),
        ({"decision": "held", "revised_value": 2500.0}, "held decisions"),
        ({"decision": "revised", "revised_value": 1200.0}, "revised decisions"),
    ],
)
def test_recalibration_parse_rejects_bad_rows(override, message):
    from entotech.recalibration import _parse

    with pytest.raises(ValueError, match=message):
        _parse(_recal_row(**override), where="decisions[0]", known_sources={"FEED-MARKET"})


def test_recalibration_parse_rejects_non_mapping():
    from entotech.recalibration import _parse

    with pytest.raises(ValueError, match="must be a mapping"):
        _parse(["not", "a", "mapping"], where="decisions[0]", known_sources={"FEED-MARKET"})


def test_recalibration_parse_rejects_missing_required_keys():
    from entotech.recalibration import _parse

    row = _recal_row()
    del row["rationale"]
    with pytest.raises(ValueError, match="missing required keys"):
        _parse(row, where="decisions[0]", known_sources={"FEED-MARKET"})
