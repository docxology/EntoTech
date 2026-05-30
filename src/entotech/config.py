"""Single validated YAML loader.

All corpus data flows through :func:`load_yaml`, which rejects unknown top-level
keys loudly (typo'd keys must never be silently ignored — that is how a tuned
assumption goes missing).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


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
    with path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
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
