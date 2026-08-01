"""Single validated YAML loader.

All corpus data flows through :func:`load_yaml`, which rejects unknown top-level
keys loudly (typo'd keys must never be silently ignored — that is how a tuned
assumption goes missing).
"""

from __future__ import annotations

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
                f"{path.name}: unknown top-level keys {sorted(unknown)}; "
                f"allowed: {sorted(allowed_top_keys)}"
            )
    return data
