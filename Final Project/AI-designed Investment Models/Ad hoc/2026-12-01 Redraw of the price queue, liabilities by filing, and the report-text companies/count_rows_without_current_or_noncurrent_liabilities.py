#!/usr/bin/env python3
"""Counts the fiscal years of the company table that lack current liabilities (C17) or non-current liabilities (C18), and what they hold instead, so that the student can be told which firms lack them and why.

Written by the AI (Claude Opus 5.5) on 2026-12-01 at the student's answer that arrived after 14:07 that day (decision record, entry 477): "If you ever see a firm without current liabilities or long-term liabilities, inform me and prepare to adapt the
pipeline to calculate as much of the liabilities information as possible, especially for filings with strange formats or formats different from the US SEC."
It reads the tables in force (`Processed data/Tables of measures/company measures by fiscal year.tsv`, `company measures from report text.tsv`, `Processed data/Company item values/item values by company and fiscal year.tsv.gz`) and writes nothing but its output.

Groups of a fiscal year (one row of the company table):
  pattern     which of H03 (total liabilities), C17 and C18 the row holds.
  kind        the kind of the company in the table (banks and lenders, insurers, other finance, all other companies, no code).
  standards   the taxonomy of the row's total assets (us-gaap or ifrs-full), as stage 6 read it.
  form        the form of the report that the row's total assets come from.
  could_be    C17 could be calculated as H03 less C18 (no rule of stage 6 does that yet): rows with H03 and C18 but no C17, both in one unit.
Bounds: the item values are read as a stream; per fiscal year a few short texts are kept (about 130,000 keys).
Run: python -I -B count_rows_without_current_or_noncurrent_liabilities.py          Output: labels and data only.
"""
from __future__ import annotations

import csv
import gzip
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
TABLE = PROJECT / "Processed data" / "Tables of measures" / "company measures by fiscal year.tsv"
TEXT_TABLE = PROJECT / "Processed data" / "Tables of measures" / "company measures from report text.tsv"
ITEM_VALUES = PROJECT / "Processed data" / "Company item values" / "item values by company and fiscal year.tsv.gz"
MAX_ROWS = 5_000_000


def rows_of(path: Path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle, delimiter="\t")):
            if number >= MAX_ROWS:
                raise ValueError(f"{path.name} has more rows than MAX_ROWS")
            yield row


def pattern_of(row: dict) -> str:
    """Which of H03, C17 and C18 a row holds, as a short text. Pure."""
    held = [name for name, column in (("H03", "H03_total_liabilities"), ("C17", "C17_current_liabilities"), ("C18", "C18_noncurrent_liabilities")) if row[column].strip()]
    return " + ".join(held) if held else "none of the three"


def main() -> int:
    facts: dict[tuple[str, str], dict[str, tuple[str, str, str, str]]] = defaultdict(dict)
    for row in rows_of(ITEM_VALUES):
        if row["item"] in ("C02", "H03", "C17", "C18"):
            facts[(row["company_number"], row["fiscal_year_end"])][row["item"]] = (row["taxonomy"], row["form"], row["method"], row["unit"])
    patterns, by_kind, by_standards, by_form, methods = Counter(), Counter(), Counter(), Counter(), Counter()
    companies_any = defaultdict(lambda: {"C17": False, "C18": False, "H03": False, "rows": 0, "kind": ""})
    could_be = Counter()
    for row in rows_of(TABLE):
        key = (row["company_number"], row["fiscal_year_end"])
        own = facts.get(key, {})
        assets = own.get("C02", ("", "", "", ""))
        pattern = pattern_of(row)
        standards = assets[0] or "no total assets read"
        patterns[pattern] += 1
        by_kind[(row["kind"], pattern)] += 1
        by_standards[(standards, pattern)] += 1
        by_form[(assets[1] or "no total assets read", pattern)] += 1
        for item in ("H03", "C17", "C18"):
            if item in own:
                methods[(item, own[item][2].split(":")[0])] += 1
        state = companies_any[row["company_number"]]
        state["rows"] += 1
        state["kind"] = row["kind"]
        for item, column in (("H03", "H03_total_liabilities"), ("C17", "C17_current_liabilities"), ("C18", "C18_noncurrent_liabilities")):
            state[item] = state[item] or bool(row[column].strip())
        if pattern == "H03 + C18":
            could_be[("one unit" if own.get("H03", ("", "", "", "a"))[3] == own.get("C18", ("", "", "", "b"))[3] else "two units", row["kind"])] += 1
    total = sum(patterns.values())
    print(f"rows of the company table | {total}")
    for pattern, count in patterns.most_common():
        print(f"rows by what they hold | {pattern} | {count}")
    for (kind, pattern), count in sorted(by_kind.items()):
        print(f"rows by kind | {kind} | {pattern} | {count}")
    for (standards, pattern), count in sorted(by_standards.items()):
        print(f"rows by the standards of their total assets | {standards} | {pattern} | {count}")
    for (form, pattern), count in sorted(by_form.items(), key=lambda item: (-item[1], item[0])):
        if count >= 20:
            print(f"rows by the form of the report of their total assets (20 rows or more) | {form} | {pattern} | {count}")
    for (item, method), count in sorted(methods.items()):
        print(f"values by how they were found | {item} | {method} | {count}")
    for (units, kind), count in sorted(could_be.items()):
        print(f"rows with H03 and C18 but no C17 | {units} | {kind} | {count}")
    kinds = Counter()
    for state in companies_any.values():
        kinds[(state["kind"], "some row with C17" if state["C17"] else "no row with C17", "some row with C18" if state["C18"] else "no row with C18")] += 1
    for (kind, c17, c18), count in sorted(kinds.items()):
        print(f"companies of the company table | {kind} | {c17} | {c18} | {count}")
    text_rows = list(rows_of(TEXT_TABLE))
    text_companies = {row["company_number"] for row in text_rows}
    with_total = {row["company_number"] for row in text_rows if row["H03_total_liabilities_calculated_as_total_assets_less_equity"].strip()}
    print(f"table from report text | rows {len(text_rows)} | companies {len(text_companies)} | companies with total liabilities in some row {len(with_total)} | without {len(text_companies - with_total)} | "
          f"columns of current or non-current liabilities in the table {sum(1 for column in (text_rows[0] if text_rows else {}) if column.startswith(('C17', 'C18')))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
