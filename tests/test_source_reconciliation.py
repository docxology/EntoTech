"""Tests for the source reconciliation register loader and summary."""

import copy
from datetime import date, timedelta
from pathlib import Path

import pytest
import yaml

from entotech import source_reconciliation as sr

TODAY = date.today()
REFERENCE_KEYS = ("TEST-REF-2026", "TEST-REF-2027")


def _base_data():
    return {
        "meta": {
            "note": "Synthetic source reconciliation register",
            "schema_version": 1,
            "as_of": TODAY.isoformat(),
        },
        "advisories": [
            {
                "id": "adv-alpha",
                "citation_key": "TEST-REF-2026",
                "publisher": "Alpha Research",
                "report_title": "Alpha Market Report",
                "edition": "2026 edition",
                "claim_summary": "The market reached USD 1 billion.",
                "claim_kind": "market_size",
                "source_url": "https://alpha.example.com/report",
                "access_status": "accessible",
                "http_status": 200,
                "reconciliation": "Confirmed against Table 3.",
                "checked_date": (TODAY - timedelta(days=10)).isoformat(),
                "evidence_record_id": "ev-alpha",
                "notes": "Table 3.",
                "additional_urls": ["https://alpha.example.com/methodology"],
            },
            {
                "id": "adv-beta",
                "citation_key": "TEST-REF-2027",
                "publisher": "Beta Insights",
                "report_title": "Beta Growth Outlook",
                "edition": "Q3 update",
                "claim_summary": "The segment is growing 12% per year.",
                "claim_kind": "growth_rate",
                "source_url": "https://beta.example.com/outlook",
                "access_status": "blocked",
                "http_status": None,
                "reconciliation": "Paywall blocked the underlying table.",
                "checked_date": (TODAY - timedelta(days=20)).isoformat(),
                "evidence_record_id": None,
            },
        ],
    }


def _write(tmp_path: Path, data, name: str = "source_reconciliation.yaml") -> Path:
    path = tmp_path / name
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return path


def _refs(tmp_path: Path, keys=REFERENCE_KEYS) -> Path:
    path = tmp_path / "99_references.md"
    path.write_text(
        "".join(f"- **[{key}]** Synthetic reference.\n" for key in keys),
        encoding="utf-8",
    )
    return path


def _load(tmp_path: Path, data, **kwargs) -> sr.SourceReconciliationRegister:
    path = _write(tmp_path, data)
    if "references_path" not in kwargs:
        kwargs["references_path"] = _refs(tmp_path)
    return sr.load_source_reconciliation(path, **kwargs)


def test_happy_path_roundtrip(tmp_path):
    register = _load(tmp_path, _base_data(), valid_evidence_ids={"ev-alpha"})
    assert len(register.advisories) == 2

    alpha = register.by_key("TEST-REF-2026")
    assert alpha.publisher == "Alpha Research"
    assert alpha.claim_kind == "market_size"
    assert alpha.access_status == "accessible"
    assert alpha.http_status == 200
    assert alpha.checked_date == TODAY - timedelta(days=10)
    assert alpha.evidence_record_id == "ev-alpha"
    assert alpha.additional_urls == ("https://alpha.example.com/methodology",)

    beta = register.advisories[1]
    assert beta.http_status is None
    assert beta.evidence_record_id is None
    assert beta.notes is None
    assert beta.additional_urls == ()


def test_by_key_unknown_raises(tmp_path):
    register = _load(tmp_path, _base_data())
    with pytest.raises(KeyError, match="unknown advisory citation key"):
        register.by_key("GHOST-2026")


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


def test_missing_meta_as_of(tmp_path):
    data = _base_data()
    del data["meta"]["as_of"]
    with pytest.raises(ValueError, match="meta.as_of is required"):
        _load(tmp_path, data)


def test_meta_schema_version_must_be_int(tmp_path):
    data = _base_data()
    data["meta"]["schema_version"] = "1"
    with pytest.raises(ValueError, match="schema_version must be an integer"):
        _load(tmp_path, data)


def test_missing_advisory_field(tmp_path):
    data = _base_data()
    del data["advisories"][0]["edition"]
    with pytest.raises(ValueError, match="missing required keys"):
        _load(tmp_path, data)


def test_unknown_advisory_field(tmp_path):
    data = _base_data()
    data["advisories"][0]["typo"] = "x"
    with pytest.raises(ValueError, match=r"advisories\[0\] unknown keys"):
        _load(tmp_path, data)


def test_duplicate_advisory_id(tmp_path):
    data = _base_data()
    data["advisories"].append(copy.deepcopy(data["advisories"][0]))
    with pytest.raises(ValueError, match="duplicate source advisory id"):
        _load(tmp_path, data)


def test_duplicate_citation_key(tmp_path):
    data = _base_data()
    data["advisories"][1]["citation_key"] = data["advisories"][0]["citation_key"]
    with pytest.raises(ValueError, match="duplicate source advisory citation key"):
        _load(tmp_path, data)


def test_unknown_citation_key(tmp_path):
    data = _base_data()
    data["advisories"][0]["citation_key"] = "GHOST-2026"
    with pytest.raises(ValueError, match="missing from references"):
        _load(tmp_path, data)


@pytest.mark.parametrize("url", ["ftp://example.com/report", "not-a-url"])
def test_bad_source_url(tmp_path, url):
    data = _base_data()
    data["advisories"][0]["source_url"] = url
    with pytest.raises(ValueError, match="source_url must be an http"):
        _load(tmp_path, data)


def test_bad_additional_url(tmp_path):
    data = _base_data()
    data["advisories"][0]["additional_urls"] = ["ftp://example.com/secondary"]
    with pytest.raises(ValueError, match="additional_urls entries must be http"):
        _load(tmp_path, data)


def test_duplicate_additional_urls(tmp_path):
    data = _base_data()
    data["advisories"][0]["additional_urls"] = [
        "https://alpha.example.com/one",
        "https://alpha.example.com/one",
    ]
    with pytest.raises(ValueError, match="additional_urls must not contain duplicates"):
        _load(tmp_path, data)


def test_additional_urls_must_not_repeat_source_url(tmp_path):
    data = _base_data()
    data["advisories"][0]["additional_urls"] = [data["advisories"][0]["source_url"]]
    with pytest.raises(ValueError, match="must not repeat source_url"):
        _load(tmp_path, data)


def test_inverted_checked_date(tmp_path):
    data = _base_data()
    data["meta"]["as_of"] = (TODAY - timedelta(days=5)).isoformat()
    data["advisories"][0]["checked_date"] = (TODAY - timedelta(days=1)).isoformat()
    with pytest.raises(ValueError, match="after meta.as_of"):
        _load(tmp_path, data)


def test_absent_checked_date(tmp_path):
    data = _base_data()
    del data["advisories"][0]["checked_date"]
    with pytest.raises(ValueError, match="missing required keys"):
        _load(tmp_path, data)


def test_future_checked_date(tmp_path):
    data = _base_data()
    data["meta"]["as_of"] = (TODAY + timedelta(days=30)).isoformat()
    data["advisories"][0]["checked_date"] = (TODAY + timedelta(days=1)).isoformat()
    with pytest.raises(ValueError, match="must not be in the future"):
        _load(tmp_path, data)


def test_bad_date_format(tmp_path):
    data = _base_data()
    data["advisories"][0]["checked_date"] = "2026-13-40"
    with pytest.raises(ValueError, match="must be an ISO date string"):
        _load(tmp_path, data)


def test_unknown_claim_kind(tmp_path):
    data = _base_data()
    data["advisories"][0]["claim_kind"] = "forecast"
    with pytest.raises(ValueError, match="claim_kind"):
        _load(tmp_path, data)


def test_unknown_access_status(tmp_path):
    data = _base_data()
    data["advisories"][0]["access_status"] = "cached"
    with pytest.raises(ValueError, match="access_status"):
        _load(tmp_path, data)


@pytest.mark.parametrize("status", [99, 600, True, "200"])
def test_invalid_http_status(tmp_path, status):
    data = _base_data()
    data["advisories"][0]["http_status"] = status
    with pytest.raises(ValueError, match="http_status must be an integer"):
        _load(tmp_path, data)


def test_unknown_evidence_record_id(tmp_path):
    data = _base_data()
    data["advisories"][0]["evidence_record_id"] = "ev-ghost"
    with pytest.raises(ValueError, match="missing from evidence register"):
        _load(tmp_path, data, valid_evidence_ids={"ev-alpha"})


def test_summary_counts(tmp_path):
    data = _base_data()
    third = copy.deepcopy(data["advisories"][1])
    third.update(
        {
            "id": "adv-alpha-capacity",
            "citation_key": "TEST-REF-2028",
            "publisher": "Alpha Research",
            "claim_kind": "capacity",
            "access_status": "partial",
            "checked_date": (TODAY - timedelta(days=5)).isoformat(),
        }
    )
    data["advisories"].append(third)
    refs = _refs(tmp_path, REFERENCE_KEYS + ("TEST-REF-2028",))
    register = _load(tmp_path, data, references_path=refs)

    assert register.summary() == {
        "total": 3,
        "accessible_count": 1,
        "unresolved_count": 2,
        "status_counts": {"accessible": 1, "blocked": 1, "partial": 1},
        "publisher_count": 2,
        "claim_kind_counts": {
            "capacity": 1,
            "growth_rate": 1,
            "investment": 0,
            "market_size": 1,
            "methodology": 0,
            "price": 0,
        },
    }
