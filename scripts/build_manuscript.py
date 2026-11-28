#!/usr/bin/env python3
"""Assemble the modular manuscript into one document and (optionally) render it.

Thin orchestrator: the five assembly/resolution passes live in
``src/entotech/manuscript_build.py``; this script delegates to :func:`render`.
"""

from __future__ import annotations

import _bootstrap  # noqa: F401  (sys.path setup so `entotech` imports)
from entotech.manuscript_build import render


def main() -> int:
    return render()


if __name__ == "__main__":
    raise SystemExit(main())
