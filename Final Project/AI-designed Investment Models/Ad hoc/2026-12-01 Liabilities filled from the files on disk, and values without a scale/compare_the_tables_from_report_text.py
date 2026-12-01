#!/usr/bin/env python3
"""Compares two builds of `company measures from report text.tsv` column by column: for each column, the rows (company and year) with a value in the earlier build only, in the later build only, and in both
with another value. Written by the AI (Claude Opus 5.5) on 2026-12-01 (decision record, entry 480), after the AI found that its first build with scales from other rows left 26 more rows without return on
assets than the build before (the ratio rule was changed and the table built again). Reads only; writes nothing.
Run from the variant folder: python -I -B "<this file>" "<earlier folder>" "<later folder>"          Output: labels and data only.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

NAME = "company measures from report text.tsv"


def rows_of(folder: Path) -> tuple[list[str], dict[tuple[str, str], dict[str, str]]]:
    with open(folder / NAME, encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        return list(reader.fieldnames or []), {(row["company_number"], row["year_as_named_in_the_text_run"]): row for row in reader}


def main() -> int:
    earlier_folder, later_folder = Path(sys.argv[1]), Path(sys.argv[2])
    earlier_columns, earlier = rows_of(earlier_folder)
    later_columns, later = rows_of(later_folder)
    print(f"earlier | {earlier_folder.name} | rows {len(earlier)}")
    print(f"later | {later_folder.name} | rows {len(later)}")
    print(f"rows | the same companies and years {set(earlier) == set(later)} | columns only in the later build {' '.join(column for column in later_columns if column not in earlier_columns) or 'none'}")
    for column in later_columns:
        if column not in earlier_columns or column in ("company_number", "year_as_named_in_the_text_run"):
            continue
        only_earlier = sum(1 for key, row in earlier.items() if row[column] != "" and later.get(key, {}).get(column, "") == "")
        only_later = sum(1 for key, row in later.items() if row[column] != "" and earlier.get(key, {}).get(column, "") == "")
        changed = sum(1 for key, row in later.items() if row[column] != "" and earlier.get(key, {}).get(column, "") not in ("", row[column]))
        if only_earlier or only_later or changed:
            print(f"column | {column} | a value in the earlier build only {only_earlier} | in the later build only {only_later} | another value in both {changed}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
