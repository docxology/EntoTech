"""Tests for the milestone timeline register (chart dataset; not a market source)."""

import pytest
import yaml

from entotech.milestones import VALID_KINDS, load_milestones

BASE = {
    "id": "m1",
    "year": 2025,
    "month": 6,
    "kind": "funding",
    "sector_ids": ["insect_feed"],
    "label": "A funding event",
    "source_key": "FEED-MARKET",
    "source_type": "trade_report",
    "confidence": "medium",
    "tag": "ESTIMATE",
}


def _write(tmp_path, milestones):
    path = tmp_path / "milestones.yaml"
    path.write_text(
        yaml.safe_dump({"meta": {"note": "test"}, "milestones": milestones}), encoding="utf-8"
    )
    return path


def test_real_milestones_load_with_expected_shape():
    ms = load_milestones()
    assert len(ms) >= 10
    assert all(0 < m.year and 1 <= m.month <= 12 and m.kind in VALID_KINDS for m in ms)
    assert all(m.label and m.source_key and m.sector_ids for m in ms)


def test_milestone_rejects_bad_kind(tmp_path):
    path = _write(tmp_path, [{**BASE, "kind": "opening"}])
    with pytest.raises(ValueError, match="kind"):
        load_milestones(path)


def test_milestone_rejects_bad_year(tmp_path):
    path = _write(tmp_path, [{**BASE, "year": 1900}])
    with pytest.raises(ValueError, match="year"):
        load_milestones(path)


def test_milestone_rejects_bad_month(tmp_path):
    path = _write(tmp_path, [{**BASE, "month": 13}])
    with pytest.raises(ValueError, match="month"):
        load_milestones(path)


def test_milestone_rejects_unknown_sector(tmp_path):
    path = _write(tmp_path, [{**BASE, "sector_ids": ["not_a_sector"]}])
    with pytest.raises(ValueError, match="unknown sectors"):
        load_milestones(path, valid_sector_ids={"insect_feed", "insect_food"})


def test_milestone_rejects_missing_required_keys(tmp_path):
    row = {**BASE}
    del row["label"]
    path = _write(tmp_path, [row])
    with pytest.raises(ValueError, match="missing required keys"):
        load_milestones(path)


def test_milestone_rejects_blank_label(tmp_path):
    path = _write(tmp_path, [{**BASE, "label": "   "}])
    with pytest.raises(ValueError, match="label must be a non-empty string"):
        load_milestones(path)


def test_milestone_rejects_unknown_source_key(tmp_path):
    path = _write(tmp_path, [{**BASE, "source_key": "NO-SUCH-KEY"}])
    with pytest.raises(ValueError, match="missing from references"):
        load_milestones(path)


def test_milestone_rejects_duplicate_id(tmp_path):
    path = _write(tmp_path, [BASE, {**BASE, "label": "second"}])
    with pytest.raises(ValueError, match="duplicate milestone id"):
        load_milestones(path)


def test_milestone_rejects_non_mapping(tmp_path):
    path = _write(tmp_path, ["not-a-mapping"])
    with pytest.raises(ValueError, match="must be a mapping"):
        load_milestones(path)
