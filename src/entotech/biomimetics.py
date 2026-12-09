"""Biomimetic principles register — morphology-to-capability transfer claims.

Each principle records the morphology layer it draws from, the organisms that
inspire it, the Tech-Tree capabilities and sectors it could transfer to, the
formal physical bounds that constrain the claim, and the reference keys that
support it. Physical bounds are tied to named Lean theorems and their exponents
are provenance-tagged metrics, so a scaling claim never enters the corpus as an
untagged number. Exponent limits are quantity-aware: scaling exponents and
dimensionless ratios are capped at [-10, 10], angles admit [0, 360] degrees, and
cosine ratios admit [-1, 1].

The loader is fail-closed: unknown keys, duplicate IDs, dangling formal-bound or
evidence references, missing Lean theorems, and unknown capability/sector links
all raise before a caller can consume the register.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import networkx as nx

from .config import load_yaml, validate_meta
from .project_paths import BIOMIMETICS_YAML, MANUSCRIPT_DIR, PROJECT_ROOT
from .provenance import parse_metric

TOP_KEYS = {"meta", "physical_bounds", "principles"}
META_KEYS = {"note"}
PHYSICAL_BOUND_KEYS = {
    "id",
    "name",
    "quantity",
    "exponent",
    "theorem",
    "interpretation",
}
PRINCIPLE_KEYS = {
    "id",
    "name",
    "morphology_layer",
    "organisms",
    "capability_ids",
    "sector_ids",
    "formal_bound_ids",
    "evidence_keys",
    "transfer_status",
    "claim",
    "diligence_gate",
    "cheap_test",
    "figure_note",
}
VALID_TRANSFER_STATUSES = {"research", "pilot", "commercial"}
# Permitted exponent interval per quantity. Scaling exponents and dimensionless
# ratios are unbounded in principle but capped for corpus sanity; geometry keeps
# its natural domain so the 120-degree plateau bounds stay admissible.
EXPONENT_RANGES: dict[str, tuple[float, float]] = {
    "scaling_exponent": (-10.0, 10.0),
    "dimensionless_ratio": (-10.0, 10.0),
    "angle_degrees": (0.0, 360.0),
    "cosine_ratio": (-1.0, 1.0),
}

_REFERENCE_DEFINITION_RE = re.compile(r"^[ \t]*- \*\*\[([A-Z0-9][A-Z0-9_-]+)\]\*\*", re.MULTILINE)
_LEAN_THEOREM_RE = re.compile(r"^[ \t]*theorem[ \t]+([A-Za-z_][A-Za-z0-9_'.]*)", re.MULTILINE)


@dataclass(frozen=True)
class PhysicalBound:
    """A scaling law with a named Lean theorem and provenance-tagged exponent."""

    id: str
    name: str
    quantity: str
    exponent: float
    theorem: str
    source: str
    confidence: str
    tag: str
    interpretation: str


@dataclass(frozen=True)
class BiomimeticPrinciple:
    """One morphology-to-capability transfer claim and its diligence contract."""

    id: str
    name: str
    morphology_layer: str
    organisms: tuple[str, ...]
    capability_ids: tuple[str, ...]
    sector_ids: tuple[str, ...]
    formal_bound_ids: tuple[str, ...]
    evidence_keys: tuple[str, ...]
    transfer_status: str
    claim: str
    diligence_gate: str
    cheap_test: str
    figure_note: str


@dataclass(frozen=True)
class BiomimeticsRegister:
    """Validated biomimetics register: principles plus the bounds they cite."""

    principles: tuple[BiomimeticPrinciple, ...]
    physical_bounds: tuple[PhysicalBound, ...]

    def principle_by_id(self, principle_id: str) -> BiomimeticPrinciple:
        """Return the principle with ``principle_id``; raise ``KeyError`` if absent."""
        for principle in self.principles:
            if principle.id == principle_id:
                return principle
        raise KeyError(f"unknown biomimetic principle: {principle_id!r}")

    def bound_by_id(self, bound_id: str) -> PhysicalBound:
        """Return the physical bound with ``bound_id``; raise ``KeyError`` if absent."""
        for bound in self.physical_bounds:
            if bound.id == bound_id:
                return bound
        raise KeyError(f"unknown physical bound: {bound_id!r}")


def load_biomimetics(
    path: Path = BIOMIMETICS_YAML,
    *,
    valid_capability_ids: set[str] | None = None,
    valid_sector_ids: set[str] | None = None,
    valid_source_keys: set[str] | None = None,
    references_path: Path = MANUSCRIPT_DIR / "99_references.md",
    lean_path: Path = PROJECT_ROOT / "EntoTechFormal" / "PhysicalBounds.lean",
) -> BiomimeticsRegister:
    """Load and validate the biomimetics register.

    Args:
        path: biomimetics YAML path.
        valid_capability_ids: known Tech-Tree capability IDs; unknown links raise
            when supplied.
        valid_sector_ids: known sector IDs; unknown links raise when supplied.
        valid_source_keys: additional allowed reference keys; evidence keys not in
            this set raise when supplied.
        references_path: references markdown used to validate ``evidence_keys``.
        lean_path: Lean file whose ``theorem`` declarations must name every bound.

    Raises:
        FileNotFoundError: if the references or Lean file is missing.
        ValueError: on schema, provenance, or cross-reference violations.
    """
    data = load_yaml(path, allowed_top_keys=TOP_KEYS)
    validate_meta(data.get("meta"), META_KEYS, path)

    known_references = _reference_keys(references_path)
    theorem_names = _lean_theorems(lean_path)

    raw_bounds = data.get("physical_bounds")
    if not isinstance(raw_bounds, list) or not raw_bounds:
        raise ValueError(f"{path.name}: no physical bounds defined")
    bounds: list[PhysicalBound] = []
    bound_ids: set[str] = set()
    for index, raw in enumerate(raw_bounds):
        where = f"physical_bounds[{index}]"
        if not isinstance(raw, dict):
            raise ValueError(f"{where} must be a mapping")
        bound = _parse_bound(raw, where=where, theorem_names=theorem_names)
        if bound.id in bound_ids:
            raise ValueError(f"duplicate physical bound id: {bound.id}")
        bound_ids.add(bound.id)
        bounds.append(bound)

    raw_principles = data.get("principles")
    if not isinstance(raw_principles, list) or not raw_principles:
        raise ValueError(f"{path.name}: no biomimetic principles defined")
    principles: list[BiomimeticPrinciple] = []
    principle_ids: set[str] = set()
    for index, raw in enumerate(raw_principles):
        where = f"principles[{index}]"
        if not isinstance(raw, dict):
            raise ValueError(f"{where} must be a mapping")
        principle = _parse_principle(
            raw,
            where=where,
            bound_ids=bound_ids,
            known_references=known_references,
            valid_capability_ids=valid_capability_ids,
            valid_sector_ids=valid_sector_ids,
            valid_source_keys=valid_source_keys,
        )
        if principle.id in principle_ids:
            raise ValueError(f"duplicate biomimetic principle id: {principle.id}")
        principle_ids.add(principle.id)
        principles.append(principle)

    return BiomimeticsRegister(
        principles=tuple(principles),
        physical_bounds=tuple(bounds),
    )


def physical_bound_rows(register: BiomimeticsRegister) -> list[dict[str, object]]:
    """Flatten physical bounds to row mappings (one per bound, register order)."""
    return [
        {
            "id": bound.id,
            "name": bound.name,
            "quantity": bound.quantity,
            "exponent": bound.exponent,
            "theorem": bound.theorem,
            "source": bound.source,
            "confidence": bound.confidence,
            "tag": bound.tag,
            "interpretation": bound.interpretation,
        }
        for bound in register.physical_bounds
    ]


def biomimetics_summary(register: BiomimeticsRegister, graph: nx.DiGraph) -> dict[str, object]:
    """Summarize transfer status, cross-links, and the lowest linked capability TRL.

    Every linked capability must exist in ``graph`` and carry a numeric ``trl``.
    ``min_capability_trl`` is ``None`` only when no principle links a capability.
    """
    transfer_status_counts = {status: 0 for status in sorted(VALID_TRANSFER_STATUSES)}
    capability_ids: set[str] = set()
    sector_ids: set[str] = set()
    for principle in register.principles:
        transfer_status_counts[principle.transfer_status] += 1
        capability_ids.update(principle.capability_ids)
        sector_ids.update(principle.sector_ids)

    trls: list[float | int] = []
    for capability_id in sorted(capability_ids):
        if capability_id not in graph.nodes:
            raise ValueError(f"biomimetic principle links unknown capability {capability_id!r}")
        trl = graph.nodes[capability_id].get("trl")
        if isinstance(trl, bool) or not isinstance(trl, (int, float)):
            raise ValueError(f"capability {capability_id!r} has no numeric trl")
        trls.append(trl)

    return {
        "principle_count": len(register.principles),
        "bound_count": len(register.physical_bounds),
        "transfer_status_counts": transfer_status_counts,
        "capability_count": len(capability_ids),
        "sector_count": len(sector_ids),
        "min_capability_trl": min(trls) if trls else None,
    }


def _parse_bound(
    raw: dict[str, Any],
    *,
    where: str,
    theorem_names: set[str],
) -> PhysicalBound:
    missing = sorted(PHYSICAL_BOUND_KEYS - set(raw))
    if missing:
        raise ValueError(f"{where} missing required keys: {missing}")
    unknown = sorted(set(raw) - PHYSICAL_BOUND_KEYS)
    if unknown:
        raise ValueError(f"{where} unknown keys: {unknown}")

    bound_id = _required_str(raw, "id", where)
    name = _required_str(raw, "name", where)
    quantity = _required_str(raw, "quantity", where)
    if quantity not in EXPONENT_RANGES:
        raise ValueError(
            f"{where}.quantity {quantity!r} is not a recognized exponent quantity; "
            f"expected one of {sorted(EXPONENT_RANGES)}"
        )
    exponent_metric = parse_metric(raw["exponent"], where=f"{where}.exponent")
    if isinstance(exponent_metric.value, bool) or not isinstance(
        exponent_metric.value, (int, float)
    ):
        raise ValueError(f"{where}.exponent must be a scalar number")
    exponent = float(exponent_metric.value)
    exponent_min, exponent_max = EXPONENT_RANGES[quantity]
    if not math.isfinite(exponent) or not exponent_min <= exponent <= exponent_max:
        raise ValueError(
            f"{where}.exponent must be finite and in "
            f"[{exponent_min:g}, {exponent_max:g}] for quantity {quantity!r}"
        )
    theorem = _required_str(raw, "theorem", where)
    if theorem not in theorem_names:
        raise ValueError(f"{where}.theorem {theorem!r} is not declared in the Lean physical bounds")
    interpretation = _required_str(raw, "interpretation", where)

    provenance = exponent_metric.provenance
    return PhysicalBound(
        id=bound_id,
        name=name,
        quantity=quantity,
        exponent=exponent,
        theorem=theorem,
        source=provenance.source,
        confidence=provenance.confidence,
        tag=provenance.tag,
        interpretation=interpretation,
    )


def _parse_principle(
    raw: dict[str, Any],
    *,
    where: str,
    bound_ids: set[str],
    known_references: set[str],
    valid_capability_ids: set[str] | None,
    valid_sector_ids: set[str] | None,
    valid_source_keys: set[str] | None,
) -> BiomimeticPrinciple:
    missing = sorted(PRINCIPLE_KEYS - set(raw))
    if missing:
        raise ValueError(f"{where} missing required keys: {missing}")
    unknown = sorted(set(raw) - PRINCIPLE_KEYS)
    if unknown:
        raise ValueError(f"{where} unknown keys: {unknown}")

    principle_id = _required_str(raw, "id", where)
    name = _required_str(raw, "name", where)
    morphology_layer = _required_str(raw, "morphology_layer", where)
    organisms = _string_tuple(raw["organisms"], f"{where}.organisms")
    capability_ids = _string_tuple(raw["capability_ids"], f"{where}.capability_ids")
    sector_ids = _string_tuple(raw["sector_ids"], f"{where}.sector_ids")
    formal_bound_ids = _string_tuple(raw["formal_bound_ids"], f"{where}.formal_bound_ids")
    evidence_keys = _string_tuple(raw["evidence_keys"], f"{where}.evidence_keys")
    transfer_status = _required_str(raw, "transfer_status", where)
    claim = _required_str(raw, "claim", where)
    diligence_gate = _required_str(raw, "diligence_gate", where)
    cheap_test = _required_str(raw, "cheap_test", where)
    figure_note = _required_str(raw, "figure_note", where)

    if transfer_status not in VALID_TRANSFER_STATUSES:
        raise ValueError(
            f"{where}.transfer_status {transfer_status!r} not in {sorted(VALID_TRANSFER_STATUSES)}"
        )

    dangling_bounds = sorted(set(formal_bound_ids) - bound_ids)
    if dangling_bounds:
        raise ValueError(f"{where}.formal_bound_ids unknown: {dangling_bounds}")

    missing_references = sorted(set(evidence_keys) - known_references)
    if missing_references:
        raise ValueError(f"{where}.evidence_keys missing from references: {missing_references}")
    if valid_source_keys is not None:
        unapproved = sorted(set(evidence_keys) - valid_source_keys)
        if unapproved:
            raise ValueError(f"{where}.evidence_keys not in valid source keys: {unapproved}")

    if valid_capability_ids is not None:
        unknown_capabilities = sorted(set(capability_ids) - valid_capability_ids)
        if unknown_capabilities:
            raise ValueError(
                f"{where}.capability_ids reference unknown capabilities: {unknown_capabilities}"
            )
    if valid_sector_ids is not None:
        unknown_sectors = sorted(set(sector_ids) - valid_sector_ids)
        if unknown_sectors:
            raise ValueError(f"{where}.sector_ids reference unknown sectors: {unknown_sectors}")

    return BiomimeticPrinciple(
        id=principle_id,
        name=name,
        morphology_layer=morphology_layer,
        organisms=organisms,
        capability_ids=capability_ids,
        sector_ids=sector_ids,
        formal_bound_ids=formal_bound_ids,
        evidence_keys=evidence_keys,
        transfer_status=transfer_status,
        claim=claim,
        diligence_gate=diligence_gate,
        cheap_test=cheap_test,
        figure_note=figure_note,
    )


def _required_str(raw: dict[str, Any], key: str, where: str) -> str:
    value = raw[key]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{where}.{key} must be a non-empty string")
    return value


def _string_tuple(value: object, where: str) -> tuple[str, ...]:
    if not isinstance(value, list) or not all(
        isinstance(item, str) and item.strip() for item in value
    ):
        raise ValueError(f"{where} must be a list of non-empty strings")
    if len(value) != len(set(value)):
        raise ValueError(f"{where} must not contain duplicates")
    return tuple(value)


def _reference_keys(path: Path) -> set[str]:
    if not path.exists():
        raise FileNotFoundError(f"references file not found: {path}")
    return set(_REFERENCE_DEFINITION_RE.findall(path.read_text(encoding="utf-8")))


def _lean_theorems(path: Path) -> set[str]:
    if not path.exists():
        raise FileNotFoundError(f"Lean physical bounds file not found: {path}")
    return set(_LEAN_THEOREM_RE.findall(path.read_text(encoding="utf-8")))
