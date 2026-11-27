#!/usr/bin/env python3
"""Failures of each method split by the stage of the pipeline that caused them, so that a fault of the shared row reader is not counted against a way of locating rows.

Written by the AI (Claude Fable 5.2) on 2026-11-26 (student's remark that reader faults must be adjusted for). Prints labels and data only; reads a table of classify_failures.py and, with --texts, prints the report row of each reference value that the reader did not offer as a candidate.

Stages, for statement items where the reference read found a value (shares left out):
- candidates: the shared reader did not offer the reference row as a candidate at all (no way of locating can pick it);
- locating: the reference row was a candidate and the method took another row or none;
- reading: the method took the reference row and the value differs (scale or column);
- right: same value.
Locating share = of the items whose reference row was a candidate, those where the method took that row. Reading share = of the items where the method took the reference row, those with the same value.
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

STAGE = {
    "same": "right", "scale": "reading", "column": "reading",
    "other row, reference row was a candidate": "locating", "no value, reference row was a candidate": "locating",
    "other row, reference row was no candidate": "candidates", "no value, reference row was no candidate": "candidates",
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--failures", required=True)
    parser.add_argument("--texts", default="")
    parser.add_argument("--list-method", default="patterns")
    arguments = parser.parse_args()
    counts: dict[str, Counter] = defaultdict(Counter)
    listed = []
    with open(arguments.failures, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["item"] == "shares" or row["kind_of_outcome"] not in STAGE:
                continue
            stage = STAGE[row["kind_of_outcome"]]
            counts[row["method"]][stage] += 1
            if stage == "candidates" and row["method"] == arguments.list_method:
                listed.append(row)
    for method, c in counts.items():
        offered = c["right"] + c["reading"] + c["locating"]
        located = c["right"] + c["reading"]
        print(f"method | {method} | found by the reference {sum(c.values())} | right {c['right']} | reading fault {c['reading']} | locating fault {c['locating']} | reference row not offered by the reader {c['candidates']} | locating share {located}/{offered} | reading share {c['right']}/{located}")
    if arguments.texts:
        for row in listed:
            wanted = row["row_of_the_reference"].strip()
            text = ""
            path = Path(arguments.texts) / (row["cik"] + ".txt")
            if wanted.isdigit() and path.exists():
                with open(path, encoding="utf-8") as handle:
                    for line in handle:
                        if line.split("\t", 1)[0] == wanted:
                            text = line.rstrip("\n")[:170]
                            break
            print(f"not offered | {row['cik']} | {row['item']} | {text}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
