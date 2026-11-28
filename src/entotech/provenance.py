"""Provenance-tagged metrics — the honesty spine of the corpus.

Every quantitative input in the EntoTech corpus is a :class:`Metric`: a numeric
``value`` plus mandatory provenance (``source``, ``confidence``, ``tag``). A number
without provenance is a defect; :func:`parse_metric` is fail-closed.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from enum import Enum
from typing import Any

VALID_TAGS = {"FACT", "ESTIMATE", "MODEL"}
# "speculative" flags frontier/unproven ideas — more uncertain than "low": the
# claim is that the mechanism *might* work and *might* form a market, not that a
# market exists at an uncertain size.
VALID_CONFIDENCE = {"high", "medium", "low", "speculative"}
METRIC_KEYS = {"value", "source", "confidence", "tag"}
LOW_INFORMATION_SOURCE_PATTERNS = (
    re.compile(r"\bdomain estimate\b", re.IGNORECASE),
    re.compile(r"\bnot\s+(?:a\s+)?sourced\b", re.IGNORECASE),
    re.compile(r"\[see dossier\]", re.IGNORECASE),
)


# Preserve the qualified string and format behavior of the published Enum.
class Tag(str, Enum):  # noqa: UP042
    """Provenance tag classifying how a value was obtained."""

    FACT = "FACT"  # externally sourced figure
    ESTIMATE = "ESTIMATE"  # domain-knowledge / assumption
    MODEL = "MODEL"  # computed by this framework


@dataclass(frozen=True)
class Provenance:
    """Where a number came from and how much to trust it."""

    source: str
    confidence: str
    tag: str

    def __post_init__(self) -> None:
        if not self.source or not isinstance(self.source, str):
            raise ValueError("Provenance.source must be a non-empty string")
        bad_pattern = next(
            (
                pattern.pattern
                for pattern in LOW_INFORMATION_SOURCE_PATTERNS
                if pattern.search(self.source)
            ),
            None,
        )
        if bad_pattern:
            raise ValueError(
                "Provenance.source is too vague; use explicit source keys or "
                f"methodology-policy language instead of {bad_pattern!r}"
            )
        if self.confidence not in VALID_CONFIDENCE:
            raise ValueError(
                f"Provenance.confidence {self.confidence!r} not in {sorted(VALID_CONFIDENCE)}"
            )
        if self.tag not in VALID_TAGS:
            raise ValueError(f"Provenance.tag {self.tag!r} not in {sorted(VALID_TAGS)}")


@dataclass(frozen=True)
class Metric:
    """A numeric value bound to its provenance.

    ``value`` may be a float/int or a list of floats (e.g. a cash-flow series).
    """

    value: Any
    provenance: Provenance

    @property
    def is_fact(self) -> bool:
        return self.provenance.tag == Tag.FACT.value

    @property
    def tag(self) -> str:
        return self.provenance.tag

    def __float__(self) -> float:
        if isinstance(self.value, (int, float)):
            return float(self.value)
        raise TypeError(f"Metric value {self.value!r} is not scalar")


def parse_metric(raw: dict[str, Any], *, where: str = "") -> Metric:
    """Parse a ``{value, source, confidence, tag}`` mapping into a :class:`Metric`.

    Fail-closed: a missing ``value``, ``source``, ``confidence`` or ``tag`` raises.
    """
    if not isinstance(raw, dict):
        raise ValueError(f"metric at {where!r} must be a mapping, got {type(raw).__name__}")
    missing = sorted(METRIC_KEYS - set(raw))
    if missing:
        raise ValueError(f"metric at {where!r} missing required keys: {missing}")
    unknown = sorted(set(raw) - METRIC_KEYS)
    if unknown:
        raise ValueError(f"metric at {where!r} unknown keys: {unknown}")
    _validate_metric_value(raw["value"], where)
    prov = Provenance(source=raw["source"], confidence=raw["confidence"], tag=raw["tag"])
    return Metric(value=raw["value"], provenance=prov)


def _validate_metric_value(value: object, where: str) -> None:
    """Reject booleans, non-finite numbers, and empty/non-numeric series.

    YAML silently accepts several values that later become surprising Python
    values (for example ``true`` is an ``int`` subclass and ``.nan`` is a float).
    The provenance boundary is the right place to reject them before a model or
    figure can accidentally consume them.
    """
    if isinstance(value, bool):
        raise ValueError(f"metric at {where!r} value must be numeric, not bool")
    if isinstance(value, (int, float)):
        if not math.isfinite(float(value)):
            raise ValueError(f"metric at {where!r} value must be finite")
        return
    if isinstance(value, (list, tuple)):
        if not value:
            raise ValueError(f"metric at {where!r} value series must be non-empty")
        for index, item in enumerate(value):
            if isinstance(item, bool) or not isinstance(item, (int, float)):
                raise ValueError(f"metric at {where!r} value[{index}] must be numeric")
            if not math.isfinite(float(item)):
                raise ValueError(f"metric at {where!r} value[{index}] must be finite")
        return
    raise ValueError(
        f"metric at {where!r} value must be a finite number or non-empty numeric series"
    )


def provenance_breakdown(metrics: list[Metric]) -> dict[str, float]:
    """Return the fraction of metrics in each tag class (FACT/ESTIMATE/MODEL)."""
    total = len(metrics)
    if total == 0:
        return {t: 0.0 for t in VALID_TAGS}
    counts = {t: 0 for t in VALID_TAGS}
    for m in metrics:
        counts[m.provenance.tag] += 1
    return {t: counts[t] / total for t in VALID_TAGS}


# Markers delimiting the auto-injected FACT-share span in README.md. The value
# between them is regenerated from the live corpus by
# ``scripts/sync_readme_provenance.py`` so the public README never hand-types a
# FACT-share number that can silently drift as the corpus is re-graded.
README_FACT_SHARE_BEGIN = "<!--BEGIN:provenance_fact_share-->"
README_FACT_SHARE_END = "<!--END:provenance_fact_share-->"


def provenance_fact_share_label(breakdown: dict[str, float]) -> str:
    """Render the whole-percent FACT share as a README-ready label, e.g. ``"~3%"``.

    ``breakdown`` is the mapping returned by :func:`provenance_breakdown`. The value
    is derived, not asserted, so the README figure tracks the live corpus instead of
    a stale hand-typed number.
    """
    return f"~{round(breakdown['FACT'] * 100)}%"
