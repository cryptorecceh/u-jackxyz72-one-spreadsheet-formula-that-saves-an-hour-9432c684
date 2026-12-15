#!/usr/bin/env python3
"""The Double-Charge Finder: one Google Sheets formula.

Writes a 986-character formula guide (gate is 1-1000) to entry.txt.
The formula spills every vendor+amount pair charged twice or more
from a card export in A2:C, sorted by vendor then date, so a
month-end double-billing hunt takes one paste instead of an hour
of eyeballing sorted lists.

Pure Python standard library. Output goes to MAKEFUN_OUTPUT_DIR
when set, else /output when it exists and is writable, else the
current directory. An explicit path argument overrides all that
(local testing). `--check` validates the guide, emulates the
spreadsheet formula on the example table plus negative cases,
and writes nothing.
"""

import os
import sys

LINES = (
    "The Double-Charge Finder (Google Sheets)",
    "Paste in E2:",
    '=LET(d,FILTER(A2:C,B2:B<>""),IFERROR(SORT(FILTER(d,'
    "MAP(INDEX(d,,2),INDEX(d,,3),LAMBDA(v,a,COUNTIFS(INDEX(d,,2),v,"
    'INDEX(d,,3),a)>1))),2,TRUE,1,TRUE),"No duplicate charges"))',
    "A Date, B Vendor, C Amount:",
    "2026-03-03 Netflix 15.49",
    "2026-03-04 Netflix 15.49",
    "2026-03-05 Spotify 15.49",
    "2026-03-06 Netflix 6.99",
    "2026-03-07 Gym 40.00",
    "Spills only the two Netflix 15.49 rows; Spotify (same price, "
    "other vendor) and Netflix 6.99 stay out.",
    "USE: month-end, 800-row card export: one paste replaces an "
    "hour eyeballing sorted lists, listing each vendor+amount "
    "charged twice+; pairs 1-2 days apart = dispute, monthly "
    "repeats = subscription.",
    "CHECK: #REF! = spill blocked, clear cells under/right of E2. "
    "Header row 1, data A2:C only; extra column shifts INDEX. "
    "Text amounts won't pair with numeric twins: Format>Number. "
    "Blank vendors drop out; blank amounts pair as repeat $0: "
    "fill/delete. Text dates sort wrong. Semicolon locale: "
    "commas become semicolons.",
)

GUIDE = "\n".join(LINES)

REQUIRED = (
    "Double-Charge Finder", "Paste in E2", "=LET(d,FILTER(A2:C",
    "COUNTIFS", "No duplicate charges", "2026-03-03 Netflix 15.49",
    "Spotify", "USE: month-end", "800-row", "CHECK:", "#REF!",
    "Format>Number", "Blank vendors", "Semicolon locale",
)

EXAMPLE = [
    ("2026-03-03", "Netflix", 15.49),
    ("2026-03-04", "Netflix", 15.49),
    ("2026-03-05", "Spotify", 15.49),
    ("2026-03-06", "Netflix", 6.99),
    ("2026-03-07", "Gym", 40.00),
]


def spill(rows):
    """Emulate the Sheets formula: drop blank vendors, keep rows
    whose vendor+amount pair occurs more than once, sort by
    vendor then date; no matches gives the IFERROR text."""
    data = [r for r in rows if r[1] != ""]
    counts = {}
    for row in data:
        key = (row[1], row[2])
        counts[key] = counts.get(key, 0) + 1
    kept = [r for r in data if counts[(r[1], r[2])] > 1]
    kept.sort(key=lambda r: (r[1], r[0]))
    return kept if kept else "No duplicate charges"


def check():
    problems = []
    if not 1 <= len(GUIDE) <= 1000:
        problems.append(f"length {len(GUIDE)} outside 1-1000")
    if not GUIDE.strip():
        problems.append("guide is only whitespace")
    for token in REQUIRED:
        if token not in GUIDE:
            problems.append(f"missing required token: {token}")
    if spill(EXAMPLE) != EXAMPLE[:2]:
        problems.append(f"example spill wrong: {spill(EXAMPLE)}")
    no_dup = [("2026-03-03", "A", 1.0), ("2026-03-04", "B", 2.0)]
    if spill(no_dup) != "No duplicate charges":
        problems.append("no-duplicate case must give IFERROR text")
    blanks = [("2026-03-03", "", 9.0), ("2026-03-04", "", 9.0),
              ("2026-03-05", "C", None), ("2026-03-06", "C", None)]
    if spill(blanks) != blanks[2:]:
        problems.append("blank-vendor drop / blank-amount pair wrong")
    triple = [("2026-03-03", "D", 5.0), ("2026-03-04", "D", 5.0),
              ("2026-03-05", "D", 5.0)]
    if spill(triple) != triple:
        problems.append("triple charge must spill all three rows")
    return problems


def output_path(argv):
    if len(argv) > 1 and not argv[1].startswith("-"):
        return argv[1]
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not folder and os.path.isdir("/output") \
            and os.access("/output", os.W_OK):
        folder = "/output"
    return os.path.join(folder or ".", "entry.txt")


def main(argv):
    if "--check" in argv:
        problems = check()
        if problems:
            for problem in problems:
                print("FAIL", problem)
            return 1
        print(f"OK guide {len(GUIDE)} chars, gate 1-1000, "
              f"{len(REQUIRED)} required tokens, formula emulation "
              f"matches example + negative cases")
        return 0
    problems = check()
    if problems:
        for problem in problems:
            print("FAIL", problem, file=sys.stderr)
        return 1
    path = output_path(argv)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(GUIDE)
    print(f"wrote {path} ({len(GUIDE)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
