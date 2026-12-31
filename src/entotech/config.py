"""Single validated YAML loader.

All corpus data flows through :func:`load_yaml`, which rejects unknown top-level
keys loudly (typo'd keys must never be silently ignored — that is how a tuned
assumption goes missing).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import yaml


class _UniqueKeySafeLoader(yaml.SafeLoader):
    """Safe YAML loader that rejects duplicate mapping keys.

    PyYAML's default behavior keeps the last value when a mapping repeats a key.
    That is unsafe for tuned assumptions: a duplicated input can look valid while
    silently replacing the value that appears first in a review.  The project
    treats configuration as an auditable data surface, so duplicate keys are a
    load error at every nesting level.
    """

    def construct_mapping(self, node: yaml.MappingNode, deep: bool = False) -> dict:
        if not isinstance(node, yaml.MappingNode):
            raise yaml.constructor.ConstructorError(
                None, None, "expected a mapping node", node.start_mark
            )
        mapping: dict = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            try:
                hash(key)
            except TypeError as exc:
                raise yaml.constructor.ConstructorError(
                    "while constructing a mapping",
                    node.start_mark,
                    f"found unhashable key {key!r}",
                    key_node.start_mark,
                ) from exc
            if key in mapping:
                raise yaml.constructor.ConstructorError(
                    "while constructing a mapping",
                    node.start_mark,
                    f"found duplicate key {key!r}",
                    key_node.start_mark,
                )
            mapping[key] = self.construct_object(value_node, deep=deep)
        return mapping


def load_yaml(path: Path, *, allowed_top_keys: set[str] | None = None) -> dict[str, Any]:
    """Load a YAML mapping from ``path``.

    Args:
        path: file to load.
        allowed_top_keys: if given, any top-level key outside this set raises
            ``ValueError`` (fail-loud on typos / stray config).

    Returns:
        The parsed mapping.
    """
    if not path.exists():
        raise FileNotFoundError(f"config file not found: {path}")
    try:
        with path.open("r", encoding="utf-8") as fh:
            data = yaml.load(fh, Loader=_UniqueKeySafeLoader)
    except yaml.YAMLError as exc:
        raise ValueError(f"{path.name}: invalid YAML: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(
            f"{path.name}: top-level YAML must be a mapping, got {type(data).__name__}"
        )
    if allowed_top_keys is not None:
        unknown = set(data) - allowed_top_keys
        if unknown:
            raise ValueError(
                f"{path.name}: unknown top-level keys {sorted(unknown, key=str)}; "
                f"allowed: {sorted(allowed_top_keys)}"
            )
    return data


def load_json(path: Path, *, allowed_top_keys: set[str] | None = None) -> dict[str, Any]:
    """Load a JSON mapping from ``path``, rejecting duplicate keys.

    JSON's grammar permits duplicate object keys, but parsers silently keep the
    last value. That is the same silent-override hazard :func:`load_yaml`
    rejects, so tracked metadata (``.zenodo.json``, ``release/manifest.json``)
    goes through this fail-closed loader.
    """
    if not path.exists():
        raise FileNotFoundError(f"config file not found: {path}")

    def _reject_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        mapping: dict[str, Any] = {}
        for key, value in pairs:
            if key in mapping:
                raise ValueError(f"{path.name}: duplicate JSON key {key!r}")
            mapping[key] = value
        return mapping

    try:
        with path.open("r", encoding="utf-8") as fh:
            data = json.load(fh, object_pairs_hook=_reject_duplicates)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path.name}: invalid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(
            f"{path.name}: top-level JSON must be a mapping, got {type(data).__name__}"
        )
    if allowed_top_keys is not None:
        unknown = set(data) - allowed_top_keys
        if unknown:
            raise ValueError(
                f"{path.name}: unknown top-level keys {sorted(unknown, key=str)}; "
                f"allowed: {sorted(allowed_top_keys)}"
            )
    return data


def load_manuscript_config(path: Path) -> dict[str, Any]:
    """Load the manuscript metadata shared by the native and Template routes."""
    return load_yaml(
        path,
        allowed_top_keys={
            "paper",
            "authors",
            "keywords",
            "abstract_source",
            "provenance",
            "render",
            # Optional ordered manuscript section list used by the public
            # docxology repository-standard conformance checker.
            "files",
            # Optional publication metadata block used by the same checker.
            "publication",
        },
    )


REPORT_VERSION = "0.1.0"
REPORT_DIRECTORY = Path("docs/releases") / f"v{REPORT_VERSION}"
# Reviewed local packet at 16b3e48c. The revised PDF still awaits re-deposit (#19).
REPORT_DIGESTS = {
    "config.yaml": "485ed126950d92aa70a8fc7296c21372677114e77d289b9e5681df05e5d21cb9",
    "CITATION.cff": "5f71a31dbd35c9ea963a8a26ca21f4c916497fb41ddf570c794fde9f2b6845d5",
    "zenodo-report.json": "39a2cbc8f0d2d208477c26c70f1d4f84bccf3a67d1220d69ee437bd94a0180b9",
}


def report_file(root: Path, name: str) -> Path:
    """Require the reviewed metadata bytes, including corrections after the original tag."""
    path = root / REPORT_DIRECTORY / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != REPORT_DIGESTS[name]:
        raise ValueError(f"{name} differs from the reviewed v{REPORT_VERSION} report")
    return path


def report_config_path(root: Path) -> Path:
    """Bind both readers to the report while checking the working edition for drift."""
    path = report_file(root, "config.yaml")
    report = load_manuscript_config(path)
    working = load_manuscript_config(root / "docs/manuscript/config.yaml")
    paper = working.get("paper")
    if not isinstance(paper, dict) or not isinstance(paper.get("version"), str):
        raise ValueError("missing working paper.version")
    version = paper["version"]
    expected_paper = dict(report["paper"], version=version)
    del expected_paper["doi"], expected_paper["release"]
    expected_publication = dict(
        report["publication"],
        release_status="unreleased",
        intended_version=version,
        last_published_version=REPORT_VERSION,
    )
    if working != dict(report, paper=expected_paper, publication=expected_publication):
        raise ValueError("working configuration differs from the report beyond version metadata")
    return path


def validate_meta(
    raw: object,
    allowed_keys: set[str],
    path: Path,
    *,
    string_keys: set[str] | None = None,
    int_keys: set[str] | None = None,
) -> None:
    """Shared fail-closed validation for a loader's ``meta`` block.

    Checks the block is a mapping, rejects unknown keys, and requires every
    string-valued key to be non-empty. Loaders with typed meta keys pass
    ``string_keys`` / ``int_keys`` for the keys they type-check; when
    ``string_keys`` is None every present value must be a non-empty string (the
    common case — most meta blocks carry only ``note``/``currency``/``as_of``),
    except keys named in ``int_keys``, which are integer-checked instead.

    Centralizing this removes the near-identical hand-copied ``_validate_meta``
    bodies that drifted across the loaders (a guard added to one loader would
    never reach its siblings).
    """
    if raw is None:
        return
    if not isinstance(raw, dict):
        raise ValueError(f"{path.name}.meta must be a mapping")
    unknown = sorted(set(raw) - allowed_keys)
    if unknown:
        raise ValueError(f"{path.name}.meta unknown keys: {unknown}")
    checked_strings = string_keys if string_keys is not None else set(raw) - (int_keys or set())
    for key in checked_strings & set(raw):
        if not isinstance(raw[key], str) or not raw[key].strip():
            raise ValueError(f"{path.name}.meta.{key} must be a non-empty string")
    for key in int_keys or set():
        if key in raw and (isinstance(raw[key], bool) or not isinstance(raw[key], int)):
            raise ValueError(f"{path.name}.meta.{key} must be an integer")
