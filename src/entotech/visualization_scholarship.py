"""Visualization-scholarship source ledger for statistical disclosure standards."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from .config import load_yaml, validate_meta
from .evidence import VALID_SOURCE_TYPES
from .project_paths import MANUSCRIPT_DIR, VISUALIZATION_SCHOLARSHIP_YAML

REFERENCES_MD = MANUSCRIPT_DIR / "99_references.md"
_META_KEYS = {"as_of", "note"}

VALID_DISCLOSURE_CHANNELS = {
    "magnitude_context",
    "range_or_distribution",
    "sensitivity_or_comparator",
    "source_or_provenance",
    "method_traceability",
}
VALID_VISUAL_STANDARDS = {
    "perceptual_accuracy",
    "grammar_and_layering",
    "effect_context",
    "uncertainty_communication",
    "interval_encoding",
    "validation_design",
    "interactive_grammar",
    "empirical_perception",
    "user_centered_uncertainty",
    "summary_statistic_skepticism",
    "exploratory_graphics",
    "statistical_graphics",
    "model_checking",
    "inference_context",
    "decision_uncertainty",
    "color_accessibility",
    "encoding_appropriateness",
    "representational_transparency",
    "distribution_first_reporting",
    "estimation_graphics",
    "interval_inference",
    "visual_cognition",
    "robust_distribution_summary",
    "design_study_methodology",
    "empirical_evaluation",
    "task_typology",
    "decision_task_alignment",
    "statistical_misinterpretation",
    "hypothetical_outcome_plots",
    "quantile_dotplots",
    "decision_visual_cognition",
    "visual_inference",
    "graphical_null_testing",
    "aggregation_bias",
    "simpson_paradox_visualization",
    "correlation_visualization",
    "matrix_visualization",
    "heatmap_design",
    "clustering_context",
    "raw_data_disclosure",
    "bar_chart_perception",
    "connected_time_series",
    "trend_perception",
    "cartographic_color_design",
    "semantic_color_scales",
    "perceptual_color_modeling",
}

_SOURCE_KEY_RE = re.compile(r"^[ \t]*- \*\*\[([A-Z0-9][A-Z0-9_-]+)\]\*\*", re.MULTILINE)
_SOURCE_KEY_VALUE_RE = re.compile(r"[A-Z0-9][A-Z0-9_-]+")
_REQUIRED_FIELDS = {
    "key",
    "title",
    "source_url",
    "source_type",
    "checked_date",
    "standards",
    "channels",
    "contribution",
    "paper_use",
}
_ALLOWED_FIELDS = _REQUIRED_FIELDS | {"authors", "year", "doi"}


@dataclass(frozen=True)
class VisualizationScholarshipRecord:
    """One source supporting the statistical visualization contract."""

    key: str
    title: str
    source_url: str
    source_type: str
    checked_date: date
    standards: tuple[str, ...]
    channels: tuple[str, ...]
    contribution: str
    paper_use: str
    authors: str | None = None
    year: int | None = None
    doi: str | None = None


def load_visualization_scholarship(
    path: Path = VISUALIZATION_SCHOLARSHIP_YAML,
    *,
    references_path: Path = REFERENCES_MD,
) -> list[VisualizationScholarshipRecord]:
    """Load and validate the statistical visualization scholarship ledger."""
    data = load_yaml(path, allowed_top_keys={"meta", "sources"})
    validate_meta(data.get("meta"), _META_KEYS, path)
    known_source_keys = _source_keys(references_path)
    rows: list[VisualizationScholarshipRecord] = []
    seen: set[str] = set()
    seen_urls: set[str] = set()
    seen_dois: set[str] = set()
    for i, raw in enumerate(data.get("sources", [])):
        if not isinstance(raw, dict):
            raise ValueError(f"sources[{i}] must be a mapping")
        record = _parse_record(raw, where=f"sources[{i}]", known_source_keys=known_source_keys)
        if record.key in seen:
            raise ValueError(f"duplicate visualization scholarship key: {record.key}")
        source_url = _canonical_url(record.source_url)
        if source_url in seen_urls:
            raise ValueError(f"duplicate visualization scholarship source_url: {record.source_url}")
        seen_urls.add(source_url)
        if record.doi is not None:
            doi = _canonical_doi(record.doi)
            if doi in seen_dois:
                raise ValueError(f"duplicate visualization scholarship doi: {record.doi}")
            seen_dois.add(doi)
        seen.add(record.key)
        rows.append(record)
    if not rows:
        raise ValueError(f"{path.name}: no visualization scholarship sources defined")
    return rows


# Markers delimiting the auto-injected scholarship-grounding-pass date in README.md.
# The date between them is regenerated from ``meta.as_of`` in the visualization
# scholarship ledger by ``scripts/sync_readme_provenance.py`` so the public README
# never hand-types a scholarship-pass date that silently drifts when the ledger is
# refreshed (the same drift-proofing the FACT-share label already gets).
README_SCHOLARSHIP_AS_OF_BEGIN = "<!--BEGIN:scholarship_as_of-->"
README_SCHOLARSHIP_AS_OF_END = "<!--END:scholarship_as_of-->"


def scholarship_as_of(path: Path = VISUALIZATION_SCHOLARSHIP_YAML) -> date:
    """Return the scholarship ledger's ``meta.as_of`` date.

    This is the source of truth for the README "scholarship-grounding pass" date:
    the date is derived from the ledger, not asserted in prose, so it tracks the
    live ledger instead of a stale hand-typed value.
    """
    data = load_yaml(path, allowed_top_keys={"meta", "sources"})
    validate_meta(data.get("meta"), _META_KEYS, path)
    meta = data.get("meta")
    if not isinstance(meta, dict) or "as_of" not in meta:
        raise ValueError(f"{path.name}: meta.as_of is required")
    return _parse_date(meta["as_of"], f"{path.name}: meta.as_of")


def scholarship_as_of_label(as_of: date) -> str:
    """Render the scholarship-pass date as an ISO ``YYYY-MM-DD`` README label."""
    return as_of.isoformat()


def _parse_record(
    raw: dict[str, Any],
    *,
    where: str,
    known_source_keys: set[str],
) -> VisualizationScholarshipRecord:
    missing = sorted(_REQUIRED_FIELDS - set(raw))
    if missing:
        raise ValueError(f"{where} missing required keys: {missing}")
    unknown_keys = sorted(set(raw) - _ALLOWED_FIELDS)
    if unknown_keys:
        raise ValueError(f"{where} unknown keys: {unknown_keys}")

    key = _required_str(raw, "key", where)
    title = _required_str(raw, "title", where)
    source_url = _required_str(raw, "source_url", where)
    source_type = _required_str(raw, "source_type", where)
    standards = _string_tuple(raw["standards"], f"{where}.standards")
    channels = _string_tuple(raw["channels"], f"{where}.channels")
    contribution = _required_str(raw, "contribution", where)
    paper_use = _required_str(raw, "paper_use", where)

    if key not in known_source_keys:
        raise ValueError(f"{where}.key {key!r} missing from references")
    if not _SOURCE_KEY_VALUE_RE.fullmatch(key):
        raise ValueError(f"{where}.key {key!r} is not a valid reference key")
    if not _valid_url(source_url):
        raise ValueError(f"{where}.source_url must be an http(s) URL")
    if source_type not in VALID_SOURCE_TYPES:
        raise ValueError(f"{where}.source_type {source_type!r} not in {sorted(VALID_SOURCE_TYPES)}")

    unknown_standards = set(standards) - VALID_VISUAL_STANDARDS
    if unknown_standards:
        raise ValueError(f"{where}.standards unknown values: {sorted(unknown_standards)}")
    unknown_channels = set(channels) - VALID_DISCLOSURE_CHANNELS
    if unknown_channels:
        raise ValueError(f"{where}.channels unknown values: {sorted(unknown_channels)}")

    authors = raw.get("authors")
    if authors is not None and (not isinstance(authors, str) or not authors.strip()):
        raise ValueError(f"{where}.authors must be a non-empty string when present")
    doi = raw.get("doi")
    if doi is not None and (not isinstance(doi, str) or not doi.strip()):
        raise ValueError(f"{where}.doi must be a non-empty string when present")
    year = raw.get("year")
    if year is not None and (not isinstance(year, int) or year < 1900):
        raise ValueError(f"{where}.year must be an integer >= 1900 when present")

    return VisualizationScholarshipRecord(
        key=key,
        title=title,
        source_url=source_url,
        source_type=source_type,
        checked_date=_parse_date(raw["checked_date"], f"{where}.checked_date"),
        standards=standards,
        channels=channels,
        contribution=contribution,
        paper_use=paper_use,
        authors=authors,
        year=year,
        doi=doi,
    )


def _source_keys(path: Path) -> set[str]:
    if not path.exists():
        raise FileNotFoundError(f"references file not found: {path}")
    return set(_SOURCE_KEY_RE.findall(path.read_text(encoding="utf-8")))


def _required_str(raw: dict[str, Any], key: str, where: str) -> str:
    value = raw[key]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{where}.{key} must be a non-empty string")
    return value


def _string_tuple(value: object, where: str) -> tuple[str, ...]:
    if not isinstance(value, list) or not all(isinstance(x, str) and x.strip() for x in value):
        raise ValueError(f"{where} must be a list of non-empty strings")
    return tuple(value)


def _parse_date(value: object, where: str) -> date:
    if not isinstance(value, str):
        raise ValueError(f"{where} must be an ISO date string")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{where} must be an ISO date string") from exc
    if parsed > date.today():
        raise ValueError(f"{where} must not be in the future")
    return parsed


def _valid_url(value: str) -> bool:
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return False
    # Reject embedded credentials: public source URLs must never carry userinfo.
    if parsed.username is not None or parsed.password is not None:
        return False
    return True


def _canonical_url(value: str) -> str:
    """Normalize a source URL for duplicate-source detection."""
    parsed = urlparse(value.strip())
    path = parsed.path.rstrip("/") or "/"
    return parsed._replace(
        scheme=parsed.scheme.lower(),
        netloc=parsed.netloc.lower(),
        path=path,
        fragment="",
    ).geturl()


def _canonical_doi(value: str) -> str:
    """Normalize common DOI presentations for duplicate-source detection."""
    normalized = value.strip().lower()
    for prefix in ("https://doi.org/", "http://doi.org/", "https://dx.doi.org/", "doi:"):
        if normalized.startswith(prefix):
            normalized = normalized[len(prefix) :]
            break
    return normalized
