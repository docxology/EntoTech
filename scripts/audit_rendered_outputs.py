#!/usr/bin/env python3
"""Audit generated manuscript outputs for stale placeholders and render-hostile prose."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict

import _bootstrap  # noqa: F401  (sys.path setup)
from entotech.render_audit import audit


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="exit nonzero on findings")
    args = parser.parse_args(argv)

    findings = audit()
    payload = {
        "all_valid": not findings,
        "finding_count": len(findings),
        "findings": [asdict(finding) for finding in findings],
    }
    print(json.dumps(payload, indent=2))
    return 1 if args.check and findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
