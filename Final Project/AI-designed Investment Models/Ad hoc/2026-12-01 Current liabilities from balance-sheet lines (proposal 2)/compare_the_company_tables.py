#!/usr/bin/env python3
"""Compares the company table by fiscal year in force with the one of the build of 2026-12-01 at 21:25 (set aside when column C19 was added at the student's order of 22:15, decision record, entries 493 and 494):
the rows (by company and fiscal year end), the columns, and every cell of the columns that both tables have. Also compares the two tables of report text. Written by the AI (Claude Opus 5.5) on 2026-12-01.
Reads files on disk only; writes nothing. Run from the variant folder: python -I -B "<this file>"          Output: labels and data only.
Bounds: the two tables are read one row at a time into dictionaries keyed by company and fiscal year end (about 130,000 rows each, some hundred megabytes in memory).
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
NEW = PROJECT / "Processed data" / "Tables of measures"
OLD = PROJECT / "Processed data" / "Tables of measures, company tables of the build of 2026-12-01 21.25 (superseded 2026-12-01, column C19 added at the student's order of 22.15)"
csv.field_size_limit(10_000_000)


def rows(path: Path, key: tuple[str, ...]) -> tuple[list[str], dict]:
    """The columns and the rows of a table, keyed by the columns of key."""
    with open(path, encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        return list(reader.fieldnames), {tuple(row[name] for name in key): row for row in reader}


def main() -> int:
    for name, key in (("company measures by fiscal year.tsv", ("company_number", "fiscal_year_end")), ("company measures from report text.tsv", ("company_number", "year_as_named_in_the_text_run"))):
        new_columns, new_rows = rows(NEW / name, key)
        old_columns, old_rows = rows(OLD / name, key)
        shared = [column for column in old_columns if column in new_columns]
        differing = Counter(column for row_key in set(new_rows) & set(old_rows) for column in shared if new_rows[row_key][column] != old_rows[row_key][column])
        print(f"{name} | rows now {len(new_rows)} | rows of the build of 21.25 {len(old_rows)} | rows only now {len(set(new_rows) - set(old_rows))} | rows only then {len(set(old_rows) - set(new_rows))}")
        print(f"{name} | columns now {len(new_columns)} | then {len(old_columns)} | columns added {' '.join(column for column in new_columns if column not in old_columns) or 'none'} | "
              f"columns dropped {' '.join(column for column in old_columns if column not in new_columns) or 'none'}")
        print(f"{name} | cells of the shared columns that differ | {sum(differing.values())}" + "".join(f" | {column} {count}" for column, count in differing.most_common(8)))
        if "reports_of_the_values" in shared:   # the list of items by report: C19 joins the items of the row's own report where a row's values come from more than one report
            changed = [row_key for row_key in set(new_rows) & set(old_rows) if new_rows[row_key]["reports_of_the_values"] != old_rows[row_key]["reports_of_the_values"]]
            only_c19 = sum(1 for row_key in changed if re.sub(r", C19(?=[,;]|$)", "", new_rows[row_key]["reports_of_the_values"]) == old_rows[row_key]["reports_of_the_values"])
            print(f"{name} | cells of reports_of_the_values that differ | {len(changed)} | of them equal to the old text once ', C19' is taken out of the new one | {only_c19}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
