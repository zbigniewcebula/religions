#!/usr/bin/env python3
"""Validate data/history.json. Exit code 1 if there are errors."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import history_lib as hl


def main():
    data = hl.load_data()
    errors, warnings = hl.validate(data)
    for w in warnings:
        print("warning: " + w)
    for e in errors:
        print("error: " + e)
    print(
        "%d traditions, %d events, %d influences, %d errors, %d warnings"
        % (len(data["traditions"]), len(data["events"]), len(data.get("influences", [])), len(errors), len(warnings))
    )
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
