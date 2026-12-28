#!/usr/bin/env python3
"""Generate the historical Git branches under refs/heads/history/ from data/history.json.

Usage:
  python scripts/generate.py [--force]

Existing generated branches are replaced. Branches under history/ that the
generator did not create, or that were moved afterwards, are left alone and
the command stops, unless --force is given.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import history_lib as hl


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--force", action="store_true", help="replace history/ branches even if they were not created by the generator or were moved")
    args = parser.parse_args()
    try:
        hl.generate(force=args.force)
    except hl.HistoryError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    print()
    print("View the graph:")
    print('  git log --graph --oneline --decorate --glob="refs/heads/history/*"')
    return 0


if __name__ == "__main__":
    sys.exit(main())
