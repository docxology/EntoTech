"""Real records and rendered rows. Failure controls never alter the checked-in sources."""

import hashlib
import json
import shutil
from pathlib import Path

import pytest

from entotech.manuscript_build import assemble
from entotech.project_paths import PROJECT_ROOT
from entotech.quotation_evidence import quotation_ledger


@pytest.fixture(scope="module")
def manuscript() -> str:
    return assemble(template_edition=True)


def test_ledger_uses_real_scalars_and_exact_rows(manuscript):
    claims = quotation_ledger(manuscript)["claims"]
    assert len({claim["claim_id"] for claim in claims}) == len(claims) == 12
    assert {item["status"] for item in claims} == {"blocked", "accessible", "unverified/unopenable"}
    for claim in claims:
        source = PROJECT_ROOT / claim["artifact_path"]
        assert hashlib.sha256(source.read_bytes()).hexdigest() == claim["artifact_sha256"]
        (occurrence,) = claim["manuscript_occurrences"]
        assert occurrence["path"] == "output/manuscript/00_entotech.md"
        assert occurrence["count"] == 1
        (row,) = (
            line
            for line in manuscript.splitlines()
            if hashlib.sha256(line.strip().encode()).hexdigest() == occurrence["line_sha256"]
        )
        assert row.count(claim["value"]) == 1 and claim["citation_key"] in row
        assert claim["value"] in claim["context"]["excerpt"]
        if claim["unit"] == "identifier":
            assert claim["source_tier"] == "report_identifier"
            assert f"report {claim['value']}," in row
        elif claim["unit"] == "USD millions":
            assert claim["context"]["tag"] == "ESTIMATE"
            assert claim["context"]["confidence"] == "low"
            assert "editions are unverified" in row
        else:
            assert claim["source_tier"] == "advisory_quotation"
            assert claim["status"] in row
            assert claim["value"].endswith("%") or f"{claim['value']} Mt" in row
        if claim["citation_key"] == "BIOCONTROL":
            assert claim["context"]["url"] in row


@pytest.mark.parametrize(
    ("before", "after"),
    [
        ("blocked (", "accessible ("),
        ("| FEED-MARKET |", "| wrong citation |"),
        (" Mt by ", " tonnes by "),
        (", report ", ", measurement "),
        ("editions are unverified;", "editions are verified;"),
    ],
)
def test_changed_context_rejected(manuscript, before, after):
    assert before in manuscript
    with pytest.raises(ValueError):
        quotation_ledger(manuscript.replace(before, after))


def test_repeated_row_rejected(manuscript):
    (row,) = (line for line in manuscript.splitlines() if line.startswith("| BSF-MARKET | "))
    with pytest.raises(ValueError, match="ambiguous"):
        quotation_ledger(manuscript + "\n" + row + "\n")


def test_new_source_needs_review(manuscript, tmp_path):
    pins = Path("docs/manuscript/quotation_sources.json")
    for name in [pins, *json.loads((PROJECT_ROOT / pins).read_text())]:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(PROJECT_ROOT / name, target)
    register = tmp_path / "data/source_reconciliation.yaml"
    register.write_text(
        register.read_text().replace("access_status: blocked", "access_status: accessible")
    )
    with pytest.raises(ValueError, match="source changed"):
        quotation_ledger(manuscript, tmp_path)
