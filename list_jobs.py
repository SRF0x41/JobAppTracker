#!/usr/bin/env python3
"""Display saved job postings from jobs.csv to the terminal."""

import csv
import os
import sys

CSV_FILE = "jobs.csv"


def display_jobs(filepath: str = CSV_FILE, limit: int = 0) -> None:
    """Print job records from the CSV to the terminal.

    Args:
        filepath: Path to the CSV file.
        limit: Max number of records to display (0 = all).
    """
    if not os.path.isfile(filepath):
        print(f"No jobs file found at {filepath}.")
        return

    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    if not rows:
        print("No jobs saved yet.")
        return

    count = len(rows) if limit == 0 else min(limit, len(rows))
    print(f"{'=' * 60}")
    print(f"  Job App Tracker  ({len(rows)} total, showing {count})")
    print(f"{'=' * 60}")

    for i, row in enumerate(rows[:limit] if limit > 0 else rows):
        print(f"\n--- #{i + 1} ---")
        for key in ("company", "job_title", "location", "remote_type",
                     "employment_type", "salary", "experience"):
            value = row.get(key, "")
            if value:
                label = key.replace("_", " ").title()
                print(f"  {label:20s} {value}")
        if row.get("technologies"):
            print(f"  {'Technologies':20s} {row['technologies']}")
        if row.get("posting_date"):
            print(f"  {'Posting Date':20s} {row['posting_date']}")
        if row.get("summary"):
            print(f"\n  Summary:\n    {row['summary']}")

    print(f"\n{'=' * 60}")


if __name__ == "__main__":
    limit = 0
    args = sys.argv[1:]
    if "-n" in args or "--limit" in args:
        idx = args.index("-n" if "-n" in args else "--limit")
        if idx + 1 < len(args):
            limit = int(args[idx + 1])
        else:
            print("Usage: python list_jobs.py [-n N]")
            sys.exit(1)
    display_jobs(limit=limit)
