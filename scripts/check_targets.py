#!/usr/bin/env python3
"""Validate data/targets.csv structure.

Fails (exit 1) when any row:
  - has a different number of columns than the header,
  - has an empty id (e.g. a row holding only a status such as ",,,,,,,,,,,,,done"),
  - repeats an id.

    python3 scripts/check_targets.py [path/to/targets.csv]

Added 2026-12-30 after ad hoc target-registration snippets appended rows with
empty identifier fields (New Haven, Ithaca, Pittsburgh, Madison) and rows with
only 8 columns (Seattle batch 1). Run it before committing targets.csv.
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "targets.csv"

raw = path.read_bytes()
text = raw.decode("utf-8")
rows = list(csv.reader(text.splitlines()))
header = rows[0]
problems = []
seen = {}
for n, row in enumerate(rows[1:], start=2):
    if not row:
        continue
    if len(row) != len(header):
        problems.append(f"line {n}: {len(row)} columns, expected {len(header)}: {row[:3]}")
    if not row[0].strip():
        problems.append(f"line {n}: empty id: {','.join(row)}")
    elif row[0] in seen:
        problems.append(f"line {n}: duplicate id {row[0]!r} (first at line {seen[row[0]]})")
    else:
        seen[row[0]] = n

if problems:
    print(f"check_targets: {len(problems)} problem(s) in {path}")
    for p in problems:
        print("  " + p)
    sys.exit(1)
print(f"check_targets: OK ({len(rows) - 1} rows, {len(header)} columns)")
