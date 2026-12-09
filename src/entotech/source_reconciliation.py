"""Source reconciliation register — advisory disposition for external claims.

Each advisory records a publisher claim that matters to the manuscript, what kind
of claim it is, where it was read, whether it was actually accessible, and how it
was reconciled against the evidence register. The register is deliberately
separate from the evidence register: an advisory documents a claim *encounter*
(including blocked and partial access) rather than asserting a fact.

The loader is fail-closed: unknown keys, duplicate IDs or citation keys, unknown
reference keys, future or inverted check dates, and bad URLs all raise before a
caller can consume the register.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from .config import load_yaml, validate_meta
from .project_paths import MANUSCRIPT_DIR, SOURCE_RECONCILIATION_YAML

TOP_KEYS = {"meta", "advisories"}
META_KEYS = {"note", "schema_version", "as_of"}
REQUIRED_FIELDS = {
    "id",
    "citation_key",
    "publisher",
    "report_title",
    "edition",
    "claim_summary",
    "claim_kind",
    "source_url",
    "access_status",
    "reconciliation",
    "checked_date",
}
OPTIONAL_FIELDS = {"http_status", "evidence_record_id", "notes", "additional_urls"}
ALLOWED_FIELDS = REQUIRED_FIELDS | OPTIONAL_FIELDS

VALID_CLAIM_KINDS = {
    "market_size",
    "growth_rate",
    "capacity",
    "investment",
    "price",
    "methodology",
}
VALID_ACCESS_STATUSES = {"accessible", "blocked", "partial"}

_REFERENCE_DEFINITION_RE = re.compile(r"^[ \t]*- \*\*\[([A-Z0-9][A-Z0-9_-]+)\]\*\*", re.MULTILINE)


@dataclass(frozen=True)
class SourceAdvisory:
    """One external publisher claim and how it was reconciled."""

    id: str
    citation_key: str
    publisher: str
    report_title: str
    edition: str
    claim_summary: str
    claim_kind: str
    source_url: str
    access_status: str
    reconciliation: str
    checked_date: date
    http_status: int | None = None
    evidence_record_id: str | None = None
    notes: str | None = None
    additional_urls: tuple[str, ...] = ()


@dataclass(frozen=True)
class SourceReconciliationRegister:
    """Validated source advisories plus aggregate reconciliation disposition."""

    advisories: tuple[SourceAdvisory, ...]

    def by_key(self, citation_key: str) -> SourceAdvisory:
        """Return the advisory for ``citation_key``; raise ``KeyError`` if absent."""
        for advisory in self.advisories:
            if advisory.citation_key == citation_key:
                return advisory
        raise KeyError(f"unknown advisory citation key: {citation_key!r}")

    def summary(self) -> dict[str, object]:
        """Aggregate counts by access status, publisher, and claim kind.

        ``unresolved_count`` counts advisories that are not ``accessible``
        (blocked or partial access), i.e. claims still awaiting a usable source.
        """
        status_counts = {status: 0 for status in sorted(VALID_ACCESS_STATUSES)}
        claim_kind_counts = {kind: 0 for kind in sorted(VALID_CLAIM_KINDS)}
        publishers: set[str] = set()
        for advisory in self.advisories:
            status_counts[advisory.access_status] += 1
            claim_kind_counts[advisory.claim_kind] += 1
            publishers.add(advisory.publisher)
        accessible_count = status_counts["accessible"]
        total = len(self.advisories)
        return {
            "total": total,
            "accessible_count": accessible_count,
            "unresolved_count": total - accessible_count,
            "status_counts": status_counts,
            "publisher_count": len(publishers),
            "claim_kind_counts": claim_kind_counts,
        }


def load_source_reconciliation(
    path: Path = SOURCE_RECONCILIATION_YAML,
    *,
    references_path: Path = MANUSCRIPT_DIR / "99_references.md",
    valid_evidence_ids: set[str] | None = None,
) -> SourceReconciliationRegister:
    """Load and validate the source reconciliation register.

    Args:
        path: source reconciliation YAML path.
        references_path: references markdown used to validate ``citation_key``.
        valid_evidence_ids: known evidence-register IDs; unknown
            ``evidence_record_id`` links raise when supplied.

    Raises:
        FileNotFoundError: if the references file is missing.
        ValueError: on schema, date, URL, or cross-reference violations.
    """
    data = load_yaml(path, allowed_top_keys=TOP_KEYS)
    meta = data.get("meta")
    validate_meta(
        meta,
        META_KEYS,
        path,
        string_keys={"note", "as_of"},
        int_keys={"schema_version"},
    )
    if not isinstance(meta, dict) or "as_of" not in meta:
        raise ValueError(f"{path.name}: meta.as_of is required")
    as_of = _parse_iso_date(meta["as_of"], f"{path.name}: meta.as_of")

    known_references = _reference_keys(references_path)

    raw_items = data.get("advisories")
    if not isinstance(raw_items, list) or not raw_items:
        raise ValueError(f"{path.name}: no source advisories defined")
    advisories: list[SourceAdvisory] = []
    advisory_ids: set[str] = set()
    citation_keys: set[str] = set()
    for index, raw in enumerate(raw_items):
        where = f"advisories[{index}]"
        if not isinstance(raw, dict):
            raise ValueError(f"{where} must be a mapping")
        advisory = _parse_advisory(
            raw,
            where=where,
            as_of=as_of,
            known_references=known_references,
            valid_evidence_ids=valid_evidence_ids,
        )
        if advisory.id in advisory_ids:
            raise ValueError(f"duplicate source advisory id: {advisory.id}")
        if advisory.citation_key in citation_keys:
            raise ValueError(f"duplicate source advisory citation key: {advisory.citation_key}")
        advisory_ids.add(advisory.id)
        citation_keys.add(advisory.citation_key)
        advisories.append(advisory)

    return SourceReconciliationRegister(advisories=tuple(advisories))


def _parse_advisory(
    raw: dict[str, Any],
    *,
    where: str,
    as_of: date,
    known_references: set[str],
    valid_evidence_ids: set[str] | None,
) -> SourceAdvisory:
    missing = sorted(REQUIRED_FIELDS - set(raw))
    if missing:
        raise ValueError(f"{where} missing required keys: {missing}")
    unknown = sorted(set(raw) - ALLOWED_FIELDS)
    if unknown:
        raise ValueError(f"{where} unknown keys: {unknown}")

    advisory_id = _required_str(raw, "id", where)
    citation_key = _required_str(raw, "citation_key", where)
    publisher = _required_str(raw, "publisher", where)
    report_title = _required_str(raw, "report_title", where)
    edition = _required_str(raw, "edition", where)
    claim_summary = _required_str(raw, "claim_summary", where)
    claim_kind = _required_str(raw, "claim_kind", where)
    source_url = _required_str(raw, "source_url", where)
    access_status = _required_str(raw, "access_status", where)
    reconciliation = _required_str(raw, "reconciliation", where)

    if citation_key not in known_references:
        raise ValueError(f"{where}.citation_key {citation_key!r} missing from references")
    if claim_kind not in VALID_CLAIM_KINDS:
        raise ValueError(f"{where}.claim_kind {claim_kind!r} not in {sorted(VALID_CLAIM_KINDS)}")
    if access_status not in VALID_ACCESS_STATUSES:
        raise ValueError(
            f"{where}.access_status {access_status!r} not in {sorted(VALID_ACCESS_STATUSES)}"
        )
    if not _valid_url(source_url):
        raise ValueError(f"{where}.source_url must be an http(s) URL")

    checked_date = _parse_iso_date(raw["checked_date"], f"{where}.checked_date")
    if checked_date > as_of:
        raise ValueError(f"{where}.checked_date must not be after meta.as_of")
    if checked_date > date.today():
        raise ValueError(f"{where}.checked_date must not be in the future")

    http_status = raw.get("http_status")
    if http_status is not None:
        if (
            isinstance(http_status, bool)
            or not isinstance(http_status, int)
            or not 100 <= http_status <= 599
        ):
            raise ValueError(f"{where}.http_status must be an integer in [100, 599] or null")

    evidence_record_id = raw.get("evidence_record_id")
    if evidence_record_id is not None:
        if not isinstance(evidence_record_id, str) or not evidence_record_id.strip():
            raise ValueError(f"{where}.evidence_record_id must be a non-empty string")
        if valid_evidence_ids is not None and evidence_record_id not in valid_evidence_ids:
            raise ValueError(
                f"{where}.evidence_record_id {evidence_record_id!r} missing from evidence register"
            )

    notes = raw.get("notes")
    if notes is not None and (not isinstance(notes, str) or not notes.strip()):
        raise ValueError(f"{where}.notes must be a non-empty string when present")

    additional_urls = raw.get("additional_urls", [])
    if not isinstance(additional_urls, list) or not all(
        isinstance(url, str) and url.strip() for url in additional_urls
    ):
        raise ValueError(f"{where}.additional_urls must be a list of non-empty strings")
    if len(additional_urls) != len(set(additional_urls)):
        raise ValueError(f"{where}.additional_urls must not contain duplicates")
    if source_url in additional_urls:
        raise ValueError(f"{where}.additional_urls must not repeat source_url")
    for url in additional_urls:
        if not _valid_url(url):
            raise ValueError(f"{where}.additional_urls entries must be http(s) URLs")

    return SourceAdvisory(
        id=advisory_id,
        citation_key=citation_key,
        publisher=publisher,
        report_title=report_title,
        edition=edition,
        claim_summary=claim_summary,
        claim_kind=claim_kind,
        source_url=source_url,
        access_status=access_status,
        reconciliation=reconciliation,
        checked_date=checked_date,
        http_status=http_status,
        evidence_record_id=evidence_record_id,
        notes=notes,
        additional_urls=tuple(additional_urls),
    )


def _required_str(raw: dict[str, Any], key: str, where: str) -> str:
    value = raw[key]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{where}.{key} must be a non-empty string")
    return value


def _parse_iso_date(value: object, where: str) -> date:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{where} must be an ISO date string")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{where} must be an ISO date string") from exc


def _valid_url(value: str) -> bool:
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return False
    # Reject embedded credentials: public source URLs must never carry userinfo.
    if parsed.username is not None or parsed.password is not None:
        return False
    return True


def _reference_keys(path: Path) -> set[str]:
    if not path.exists():
        raise FileNotFoundError(f"references file not found: {path}")
    return set(_REFERENCE_DEFINITION_RE.findall(path.read_text(encoding="utf-8")))
