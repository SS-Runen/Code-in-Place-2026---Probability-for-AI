#!/usr/bin/env python3
"""Why rows of the company table lack current (C17) or non-current (C18) liabilities, or total liabilities (H03): what each row holds instead, so that the student can see which calculation would fill which rows.

Written by the AI (Claude Opus 5.5) on 2026-12-01 at the student's answer of 14:16:44 (decision record, entry 477): "If you ever see a firm without current liabilities or long-term liabilities, inform me and prepare to adapt the
pipeline to calculate as much of the liabilities information as possible, especially for filings with strange formats or formats different from the US SEC."
Reads the tables in force (`Processed data/Tables of measures/company measures by fiscal year.tsv`, `Processed data/Company item values/item values by company and fiscal year.tsv.gz`, the superseded run of 13:42 if the
folder in force is being written); writes nothing but its output.
Groups:
  H03 + C17 without C18   the sign of H03 - C17 (stage 6 calculates C18 only where the result is not below -MONEY_TOLERANCE) and whether the two share a unit.
  C17 without H03         which of total assets (C02) and equity (C03) the row lacks (H03 is calculated as C02 - C03 or as C17 + C18).
  no total assets          whether the row is the company's first fiscal year in the table (an income statement covers one year more than the balance sheet beside it) and whether it has a profit.
  H03 without C17 or C18   by kind and by industry division, and the companies of the kind "all other companies" that never have C17.
Run: python -I -B count_why_liabilities_are_missing.py [item values file]          Output: labels and data only.
"""
from __future__ import annotations

import csv
import gzip
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
TABLE = PROJECT / "Processed data" / "Tables of measures" / "company measures by fiscal year.tsv"
ITEM_VALUES = PROJECT / "Processed data" / "Company item values" / "item values by company and fiscal year.tsv.gz"
MAX_ROWS = 5_000_000


def rows_of(path: Path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle, delimiter="\t")):
            if number >= MAX_ROWS:
                raise ValueError(f"{path.name} has more rows than MAX_ROWS")
            yield row


def main(argv: list[str]) -> int:
    item_values = Path(argv[0]) if argv else ITEM_VALUES
    values: dict[tuple[str, str], dict[str, tuple[float, str]]] = defaultdict(dict)
    for row in rows_of(item_values):
        if row["item"] in ("C02", "C03", "H03", "C17", "C18"):
            values[(row["company_number"], row["fiscal_year_end"])][row["item"]] = (float(row["value"]), row["unit"])
    table = list(rows_of(TABLE))
    first_end = {}
    for row in table:
        company = row["company_number"]
        first_end[company] = min(first_end.get(company, row["fiscal_year_end"]), row["fiscal_year_end"])
    groups, kinds, divisions = Counter(), Counter(), Counter()
    never_c17 = defaultdict(lambda: [0, 0, ""])
    for row in table:
        held = {name for name, column in (("H03", "H03_total_liabilities"), ("C17", "C17_current_liabilities"), ("C18", "C18_noncurrent_liabilities"), ("C02", "C02_total_assets"), ("C03", "C03_equity")) if row[column].strip()}
        own = values.get((row["company_number"], row["fiscal_year_end"]), {})
        state = never_c17[row["company_number"]]
        state[0] += 1
        state[1] += "C17" in held
        state[2] = (row["kind"], row["industry_division"])
        if {"H03", "C17"} <= held and "C18" not in held:
            if "H03" in own and "C17" in own:
                difference = own["H03"][0] - own["C17"][0]
                groups[("H03 + C17 without C18", "same unit" if own["H03"][1] == own["C17"][1] else "two units", "H03 less C17 below zero" if difference < 0 else "H03 less C17 zero or above")] += 1
            else:
                groups[("H03 + C17 without C18", "a value not in the item values (calculated in the table?)", "")] += 1
        if "C17" in held and "H03" not in held:
            groups[("C17 without H03", "has total assets" if "C02" in held else "no total assets", "has equity" if "C03" in held else "no equity")] += 1
        if "C02" not in held:
            groups[("no total assets", "the company's first fiscal year in the table" if row["fiscal_year_end"] == first_end[row["company_number"]] else "a later fiscal year", "with a profit" if row["C01_net_income"].strip() else "without a profit")] += 1
        if "H03" in held and "C17" not in held and "C18" not in held:
            kinds[row["kind"]] += 1
            divisions[(row["kind"], row["industry_division"])] += 1
    for key, count in sorted(groups.items()):
        print(f"rows | {' | '.join(part for part in key if part)} | {count}")
    for kind, count in kinds.most_common():
        print(f"rows with H03 and neither C17 nor C18 | kind | {kind} | {count}")
    for (kind, division), count in sorted(divisions.items(), key=lambda item: -item[1])[:20]:
        print(f"rows with H03 and neither C17 nor C18, the 20 largest groups | {kind} | {division} | {count}")
    no_c17 = Counter(state[2] for state in never_c17.values() if state[1] == 0 and state[2][0] == "all other companies")
    for (kind, division), count in no_c17.most_common(15):
        print(f"companies of the kind all other companies with no row holding C17, the 15 largest industry divisions | {division} | {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
