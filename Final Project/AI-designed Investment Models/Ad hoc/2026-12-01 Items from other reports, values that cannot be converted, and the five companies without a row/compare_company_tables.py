#!/usr/bin/env python3
"""Compares two builds of the company table by fiscal year cell by cell (one-off; written by Claude Opus 5.5 on 2026-12-01; decision record, entry 476). Reads only; writes nothing.

Arguments: the folder of the earlier build and the folder of the later build (each holds `company measures by fiscal year.tsv`, `company measures from report text.tsv` and `company values from report text.tsv`).
Prints: whether the columns and the rows (company and fiscal year end) are the same; for each column, the number of cells that differ and one example (company, fiscal year end, earlier cell, later cell);
whether the two tables from report text have the same bytes; for each build, the rows whose report is not the report of the row's profit in `Processed data/Company profit/profit by company and year.tsv`, by the outcome that the table of stage 6 in force
(`Processed data/Company item values/fiscal years corrected or left out.tsv`) gives their fiscal year end.
Bounds: both tables by fiscal year are held in memory (about 131,000 rows of about 100 columns each, under 1 GB); MAX_ROWS stops a larger table.
Run from the variant folder:  python -I -B "<this file>" "<earlier folder>" "<later folder>"        Output: labels and data only.
"""
from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

MAX_ROWS = 500_000
PROFIT_TABLE = Path(__file__).resolve().parent.parent.parent / "Processed data" / "Company profit" / "profit by company and year.tsv"
OUTCOMES_TABLE = Path(__file__).resolve().parent.parent.parent / "Processed data" / "Company item values" / "fiscal years corrected or left out.tsv"
TABLE = "company measures by fiscal year.tsv"
TEXT_TABLES = ("company measures from report text.tsv", "company values from report text.tsv")


def rows_of(path: Path) -> tuple[list[str], dict[tuple[str, str], dict[str, str]]]:
    with open(path, encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        rows = {}
        for number, row in enumerate(reader):
            if number >= MAX_ROWS:
                raise ValueError(f"{path} has more rows than MAX_ROWS")
            rows[(row["company_number"], row["fiscal_year_end"])] = row
        return list(reader.fieldnames or []), rows


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage | <earlier folder> <later folder>")
        return 2
    earlier, later = Path(argv[0]), Path(argv[1])
    old_columns, old = rows_of(earlier / TABLE)
    new_columns, new = rows_of(later / TABLE)
    print(f"earlier | {earlier.name}")
    print(f"later | {later.name}")
    print(f"table by fiscal year | columns the same {old_columns == new_columns} | rows earlier {len(old)} | rows later {len(new)} | the same companies and fiscal year ends {set(old) == set(new)}")
    differ, example = Counter(), {}
    for key in sorted(set(old) & set(new)):
        for column in new_columns:
            if column in old[key] and new[key][column] != old[key][column]:
                differ[column] += 1
                example.setdefault(column, (key[0], key[1], old[key][column][:100], new[key][column][:100]))
    for column, count in differ.most_common():
        company, end, before, after = example[column]
        print(f"cells that differ | {column} | {count} | example {company} {end} | earlier '{before}' | later '{after}'")
    print(f"cells that differ | columns with a difference {len(differ)} | cells {sum(differ.values())}")
    for name in TEXT_TABLES:
        print(f"table from report text | {name} | the same bytes {(earlier / name).read_bytes() == (later / name).read_bytes()}")
    profit_report = {}
    with open(PROFIT_TABLE, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            profit_report[(row["company_number"], row["fiscal_year_end"])] = row["report"]
    outcome_of = {}
    with open(OUTCOMES_TABLE, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            outcome_of[(row["company_number"], row["fiscal_year_end"])] = row["outcome"]
    for label, rows in (("earlier", old), ("later", new)):
        with_profit = [key for key in rows if key in profit_report]
        other = [key for key in with_profit if rows[key]["report"] != profit_report[key]]
        by_outcome = Counter(outcome_of.get(key, "no outcome in the table of stage 6 in force")[:70] for key in other)
        print(f"report of a row against the report of its profit (Processed data/Company profit) | {label} | rows with a profit {len(with_profit)} | of them naming another report {len(other)} | by the outcome of stage 6 in force {dict(by_outcome)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
