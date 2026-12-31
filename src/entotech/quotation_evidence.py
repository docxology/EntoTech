"""Prove where the reader quotes an advisory, never that a vendor estimate is true.

The reviewed source digests are intentionally independent of manuscript generation.
A changed source needs a fresh review before its quotations can be registered.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict
from pathlib import Path
from typing import Any, NamedTuple

from entotech.manuscript_build import _reader_links, _source_reconciliation_table
from entotech.project_paths import PROJECT_ROOT
from entotech.sectors import load_sectors
from entotech.source_reconciliation import load_source_reconciliation

_INPUT = "output/manuscript/00_entotech.md"
_REGISTER = "data/source_reconciliation.yaml"
_SECTORS = "data/sectors.yaml"
_SILK = "docs/manuscript/04_sector_deep_dives_02_silk_biomaterials_pharma_vector.md"


class _Quote(NamedTuple):
    key: str
    field: str
    role: str
    unit: str
    pattern: str


# Only these semantic positions in reviewed scalars have a reader occurrence.
_GROWTH = r"; (\d+\.\d+%) \d{4}–\d{4}(?:;|$)"
_QUOTES = (
    _Quote("FEED-MARKET", "claim_summary", "growth", "%", _GROWTH),
    _Quote("FEED-MARKET", "claim_summary", "BSF share", "%", r"; BSF (\d+\.\d+%) of \d{4}$"),
    _Quote(
        "FEED-MARKET",
        "reconciliation",
        "prior growth",
        "%",
        r"prior \d{4}–\d{4} edition had \d+\.\d+B/(\d+\.\d+%);",
    ),
    _Quote("BSF-MARKET", "claim_summary", "projected mass", "Mt", r"; (\d+\.\d+) Mt by \d{4}$"),
    _Quote("EDIBLE-FOOD", "claim_summary", "growth", "%", _GROWTH),
    _Quote(
        "BIOCONTROL",
        "reconciliation",
        "additional publisher growth",
        "%",
        r"current [^;]+/(\d+\.\d+%), superseding",
    ),
    _Quote("POLLINATION-MKT", "claim_summary", "growth", "%", _GROWTH),
    _Quote("SILK", "claim_summary", "growth", "%", r"; (\d+\.\d+%)$"),
    _Quote("APICULTURE-TECH", "claim_summary", "growth", "%", r"; (\d+\.\d+%)$"),
    _Quote("FIBROIN", "edition", "report identifier", "identifier", r", report (\d+), updated "),
    _Quote("TERMITE", "claim_summary", "growth", "%", _GROWTH),
)


def _claim(
    manuscript: str,
    row: str,
    value: str,
    *,
    key: str,
    field: str,
    role: str,
    unit: str,
    artifact: str,
    digest: str,
    tier: str,
    status: str,
    **context: object,
) -> dict[str, Any]:
    if sum(line.strip() == row for line in manuscript.splitlines()) != 1 or row.count(value) != 1:
        raise ValueError(f"Missing or ambiguous quotation for {key} ({role})")
    return {
        "claim_id": f"quotation/{key}/{role.replace(' ', '-')}",
        "kind": "number",
        "value": value,
        "source": f"{artifact}#{field} [{key}] {role} ({unit}, {status})",
        "source_tier": tier,
        "artifact_path": artifact,
        "artifact_sha256": digest,
        "citation_key": key,
        "field": field,
        "role": role,
        "unit": unit,
        "status": status,
        "context": context,
        "manuscript_occurrences": [
            {
                "path": _INPUT,
                "line_sha256": hashlib.sha256(row.encode("utf-8")).hexdigest(),
                "count": 1,
            }
        ],
    }


def _historical_lower_bound(manuscript: str, root: Path, digest: str) -> dict[str, Any]:
    (sector,) = (s for s in load_sectors(root / _SECTORS) if s.id == "sericulture_biomaterials")
    (sub,) = (s for s in sector.subsectors if s.id == "biomedical_fibroin")
    provenance = sub.market_size_2024_metric.provenance
    match = re.search(r"older (\d+)-(\d+M) editions are unverified/unopenable", provenance.source)
    if (
        not match
        or "[FIBROIN]" not in provenance.source
        or provenance.tag != "ESTIMATE"
        or provenance.confidence != "low"
    ):
        raise ValueError("Missing unverified fibroin range in the sector source")
    lower, upper = match.groups()
    excerpt = f"[FIBROIN]; *older {lower}–{upper} editions are unverified;"
    (row,) = (
        line
        for line in (root / _SILK).read_text(encoding="utf-8").splitlines()
        if line.startswith("| **Subsectors** | biomedical silk fibroin") and excerpt in line
    )
    return _claim(
        manuscript,
        row,
        lower,
        key="FIBROIN",
        field=f"sectors[{sector.id}].subsectors[{sub.id}].market_size_2024.source",
        role="older range lower bound",
        unit="USD millions",
        artifact=_SECTORS,
        digest=digest,
        tier="unverified_historical_quotation",
        status="unverified/unopenable",
        tag=provenance.tag,
        confidence=provenance.confidence,
        excerpt=excerpt,
        section=_SILK,
    )


def quotation_ledger(manuscript: str, root: Path = PROJECT_ROOT) -> dict[str, Any]:
    """Require the reviewed sources and exact rows before granting a single use per token."""
    review = root / "docs/manuscript/quotation_sources.json"
    digests = {
        name: hashlib.sha256((root / name).read_bytes()).hexdigest()
        for name in (_REGISTER, _SECTORS, _SILK)
    }
    if digests != json.loads(review.read_text(encoding="utf-8")):
        raise ValueError("Quotation source changed. Review the cited fields and edition first.")

    register = load_source_reconciliation(
        root / _REGISTER, references_path=root / "docs/manuscript/99_references.md"
    )
    records = [asdict(advisory) for advisory in register.advisories]
    table = _reader_links(
        _source_reconciliation_table({"source_reconciliation_rows": records}),
        template_edition=True,
    )
    if manuscript.count(table) != 1:
        raise ValueError("Source reconciliation table changed or duplicated")
    claims = [_historical_lower_bound(manuscript, root, digests[_SECTORS])]
    for quote in _QUOTES:
        advisory = register.by_key(quote.key)
        (row,) = (line for line in table.splitlines() if line.startswith(f"| {quote.key} | "))
        scalar = getattr(advisory, quote.field)
        (value,) = re.findall(quote.pattern, scalar)
        url = advisory.source_url
        if quote.key == "BIOCONTROL":
            (url,) = (link for link in advisory.additional_urls if link in scalar)
        claims.append(
            _claim(
                manuscript,
                row,
                value,
                key=quote.key,
                field=f"advisories[{advisory.id}].{quote.field}",
                role=quote.role,
                unit=quote.unit,
                artifact=_REGISTER,
                digest=digests[_REGISTER],
                tier="report_identifier" if quote.field == "edition" else "advisory_quotation",
                status=advisory.access_status,
                status_applies_to=advisory.source_url,
                http_status=advisory.http_status,
                checked_date=advisory.checked_date.isoformat(),
                edition=advisory.edition,
                excerpt=scalar,
                url=url,
            )
        )
    return {"claims": claims}
