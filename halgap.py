#!/usr/bin/env python3
"""Show source-profile gaps without writing a report."""

import argparse
from pathlib import Path

from tools.migration_accelerator import scan_project


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="directory containing the application")
    parser.add_argument("--explain", action="store_true", help="show reasons from the rules")
    parser.add_argument("--strict", action="store_true", help="exit 1 for any result except AUTO")
    args = parser.parse_args()
    try:
        scan = scan_project(args.project)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    status = scan["overall_classification"]
    print(f"{status}  |  {scan['files_scanned']} file(s) scanned")
    for item in scan["api_uses"]:
        print(f"{item['classification']:<20}  {item['api']}  x{item['count']}")
        if args.explain:
            print(f"  {item['description']}")
    for gap in scan["coverage"]["evidence_gaps"]:
        print(f"Evidence gap: {gap}")
    print("Source rules only. No target build or hardware test.")
    return int(args.strict and status != "AUTO")


if __name__ == "__main__":
    raise SystemExit(main())
