#!/usr/bin/env python3
"""Print the publication-readiness report; fail under ``--check`` on local findings."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict

import _bootstrap  # noqa: F401  (sys.path setup)
from entotech.publication_audit import audit_publication


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="exit nonzero on findings")
    args = parser.parse_args(argv)

    report = audit_publication()
    print(json.dumps(asdict(report), indent=2, sort_keys=True))
    return 1 if args.check and report.findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
