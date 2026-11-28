#!/usr/bin/env python3
"""Audit documentation, method, and figure-traceability contracts."""

from __future__ import annotations

import argparse
import json

import _bootstrap  # noqa: F401  (sys.path setup)
from entotech.documentation_contracts import build_report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="exit nonzero on findings")
    args = parser.parse_args(argv)

    payload = build_report()
    print(json.dumps(payload, indent=2))
    return 1 if args.check and not payload["all_valid"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
