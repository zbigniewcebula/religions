#!/usr/bin/env python3
"""Remove only the generated history branches (refs/heads/history/*).

Never touches main, other branches, the working tree or the preview files.

Usage:
  python scripts/clean.py [--force]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import history_lib as hl


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--force", action="store_true", help="also delete history/ branches that the generator did not create or that were moved")
    args = parser.parse_args()
    try:
        removed, skipped = hl.delete_history_refs(force=args.force)
    except hl.HistoryError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    print("Removed %d generated branches." % len(removed))
    for ref in skipped:
        print("Skipped %s" % ref)
    return 0


if __name__ == "__main__":
    sys.exit(main())
