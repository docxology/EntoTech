"""Tests for the fail-closed headline claim ledger."""

import textwrap

import pytest

from entotech.claims import load_claims


def _write_claims(tmp_path, body: str):
    path = tmp_path / "claim_ledger.yaml"
    path.write_text(textwrap.dedent(body), encoding="utf-8")
    return path


def test_real_claim_ledger_loads_with_provenance():
    claims = load_claims()
    assert len(claims) >= 10
    assert all({"id", "statement", "source", "confidence", "tag"} <= set(row) for row in claims)


def test_claims_reject_unknown_keys(tmp_path):
    path = _write_claims(
        tmp_path,
        """
        claims:
          - id: c1
            statement: A claim
            source: a source
            confidence: high
            tag: FACT
            typo: 1
        """,
    )
    with pytest.raises(ValueError, match="unknown keys"):
        load_claims(path)


def test_model_claim_requires_derivation(tmp_path):
    path = _write_claims(
        tmp_path,
        """
        claims:
          - id: c1
            statement: A derived claim
            source: a source
            confidence: high
            tag: MODEL
        """,
    )
    with pytest.raises(ValueError, match="require a derivation"):
        load_claims(path)


def test_claims_reject_duplicate_ids(tmp_path):
    path = _write_claims(
        tmp_path,
        """
        claims:
          - id: c1
            statement: First claim
            source: a source
            confidence: high
            tag: FACT
          - id: c1
            statement: Second claim
            source: another source
            confidence: high
            tag: FACT
        """,
    )
    with pytest.raises(ValueError, match="duplicate claim id"):
        load_claims(path)


def test_claims_reject_collection_value(tmp_path):
    path = _write_claims(
        tmp_path,
        """
        claims:
          - id: c1
            statement: A claim
            source: a source
            confidence: high
            tag: FACT
            value: [1, 2]
        """,
    )
    with pytest.raises(ValueError, match="finite scalar"):
        load_claims(path)


def test_claims_reject_malformed_range_string(tmp_path):
    path = _write_claims(
        tmp_path,
        """
        claims:
          - id: c1
            statement: A claim
            source: a source
            confidence: high
            tag: FACT
            value: "235-Hmm"
        """,
    )
    with pytest.raises(ValueError, match="number or 'low-high' range"):
        load_claims(path)


def test_claims_accept_valid_range_string(tmp_path):
    path = _write_claims(
        tmp_path,
        """
        claims:
          - id: c1
            statement: A claim
            source: a source
            confidence: high
            tag: FACT
            value: "235-577"
        """,
    )
    rows = load_claims(path)
    assert rows[0]["value"] == "235-577"


def test_claims_reject_unknown_meta_key(tmp_path):
    path = _write_claims(
        tmp_path,
        """
        meta:
          typo: x
        claims:
          - id: c1
            statement: A claim
            source: a source
            confidence: high
            tag: FACT
        """,
    )
    with pytest.raises(ValueError, match="meta unknown keys"):
        load_claims(path)


def test_claims_reject_no_claims(tmp_path):
    path = _write_claims(tmp_path, "claims: []\n")
    with pytest.raises(ValueError, match="no claims defined"):
        load_claims(path)


def test_claims_reject_non_mapping_row(tmp_path):
    path = _write_claims(
        tmp_path,
        """
        claims:
          - 42
        """,
    )
    with pytest.raises(ValueError, match="must be a mapping"):
        load_claims(path)


def test_claims_reject_missing_required_keys(tmp_path):
    path = _write_claims(
        tmp_path,
        """
        claims:
          - id: c1
            statement: A claim
        """,
    )
    with pytest.raises(ValueError, match="missing required keys"):
        load_claims(path)


def test_claims_reject_blank_id(tmp_path):
    path = _write_claims(
        tmp_path,
        """
        claims:
          - id: "   "
            statement: A claim
            source: a source
            confidence: high
            tag: FACT
        """,
    )
    with pytest.raises(ValueError, match="non-empty string"):
        load_claims(path)


def test_claims_reject_boolean_value(tmp_path):
    path = _write_claims(
        tmp_path,
        """
        claims:
          - id: c1
            statement: A claim
            source: a source
            confidence: high
            tag: FACT
            value: true
        """,
    )
    with pytest.raises(ValueError, match="must not be boolean"):
        load_claims(path)


def test_claims_reject_non_finite_value(tmp_path):
    path = _write_claims(
        tmp_path,
        """
        claims:
          - id: c1
            statement: A claim
            source: a source
            confidence: high
            tag: FACT
            value: .inf
        """,
    )
    with pytest.raises(ValueError, match="must be finite"):
        load_claims(path)


def test_claims_reject_inverted_range_value(tmp_path):
    # Regression for the ordered low/high disclosed-range guard: an inverted band
    # must fail closed rather than load as if it were a valid disclosed range.
    path = _write_claims(
        tmp_path,
        """
        claims:
          - id: c1
            statement: A claim
            source: a source
            confidence: high
            tag: ESTIMATE
            value: "577-235"
        """,
    )
    with pytest.raises(ValueError, match="ordered low<=high"):
        load_claims(path)
