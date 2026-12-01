#!/usr/bin/env python3
"""Compares two runs of stage 6, line by line (one-off; written by Claude Opus 5.5 on 2026-12-01; decision record, entry 476). Reads only; writes nothing.

Arguments: the folder of the earlier run and the folder of the later run (each holds `item values by company and fiscal year.tsv.gz`).
Both files are read at the same time, one line of each at a time (memory stays small). Stage 6 writes its rows in a fixed order, so the n-th row of one file is compared with the n-th row of the other;
the comparison stops at the first pair of rows that name different companies, fiscal year ends or items, and says so.
Prints: the rows of each file; for each column, the number of rows in which it differs, and one example; how many of the rows that differ are calculated liabilities (method beginning "calculated").
Run from the variant folder:  python -I -B "<this file>" "<earlier folder>" "<later folder>"        Output: labels and data only.
"""
from __future__ import annotations

import csv
import gzip
import sys
from collections import Counter
from pathlib import Path

NAME = "item values by company and fiscal year.tsv.gz"
MAX_ROWS = 5_000_000
KEY = ("company_number", "fiscal_year_end", "item")


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage | <earlier folder> <later folder>")
        return 2
    earlier, later = Path(argv[0]), Path(argv[1])
    print(f"earlier | {earlier.name}")
    print(f"later | {later.name}")
    differ, example, rows, calculated_rows_that_differ, other_rows_that_differ = Counter(), {}, 0, 0, 0
    with gzip.open(earlier / NAME, "rt", encoding="utf-8", newline="") as first_handle, gzip.open(later / NAME, "rt", encoding="utf-8", newline="") as second_handle:
        first, second = csv.DictReader(first_handle, delimiter="\t"), csv.DictReader(second_handle, delimiter="\t")
        print(f"columns the same | {first.fieldnames == second.fieldnames}")
        for old, new in zip(first, second):
            rows += 1
            if rows > MAX_ROWS:
                raise ValueError("more rows than MAX_ROWS")
            if tuple(old[name] for name in KEY) != tuple(new[name] for name in KEY):
                print(f"stopped | row {rows} names another company, fiscal year end or item | earlier {tuple(old[name] for name in KEY)} | later {tuple(new[name] for name in KEY)}")
                return 1
            changed = [name for name in new if old.get(name) != new[name]]
            for name in changed:
                differ[name] += 1
                example.setdefault(name, (tuple(new[key] for key in KEY), old.get(name, "")[:110], new[name][:110]))
            if changed:
                if new["method"].startswith("calculated"):
                    calculated_rows_that_differ += 1
                else:
                    other_rows_that_differ += 1
        rest_first, rest_second = sum(1 for _row in first), sum(1 for _row in second)
    print(f"rows | compared {rows} | left over in the earlier file {rest_first} | left over in the later file {rest_second}")
    for name, count in differ.most_common():
        key, before, after = example[name]
        print(f"rows in which a column differs | {name} | {count} | example {' '.join(key)} | earlier '{before}' | later '{after}'")
    print(f"rows that differ | calculated liabilities {calculated_rows_that_differ} | other rows {other_rows_that_differ}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
