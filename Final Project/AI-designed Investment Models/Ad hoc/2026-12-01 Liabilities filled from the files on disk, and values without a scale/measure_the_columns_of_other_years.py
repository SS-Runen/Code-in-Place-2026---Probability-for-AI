#!/usr/bin/env python3
"""How many rows of the company table a reading of report text could tie by the column of the row's own year, where the tie by the column of the latest year fails (decision record, entry 487 and the entry after it).

Written by the AI (Claude Opus 5.5) on 2026-12-01. Stage 14 (`General tools/build_measure_tables.py`, values_for_the_row) ties a report read from text to its row of the company table by the number that
`read_values_from_report_text.py choose` took from the column of the latest year. A report filed for a later fiscal year states the row's year in its column of the year before, so that tie fails for such a row.
For each pick of a reading this program counts: the tie by the latest column (as stage 14 makes it); else a tie by the column whose year is the row's year (the same rule of years as stage 14 uses for net
income; the column's number times exactly one scale is the row's value, by the builder's tie_scale); and, for such rows, whether the balance sheet balances in that column and how many empty cells of C02, C03,
H03, C17 and C18 the same column of the chosen rows could fill. Reads files on disk only; writes nothing; changes no table.
Run from the variant folder: python -I -B "<this file>" [<folder of a reading> <its picks> <tie>]...   (no arguments: the readings of G and C of 2026-12-01)          Output: labels and data only.
"""
from __future__ import annotations

import csv
import importlib.util
import sys
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
TABLE = PROJECT / "Processed data" / "Tables of measures" / "company measures by fiscal year.tsv"
READINGS = PROJECT / "Processed data" / "Values from report text"
DEFAULTS = ((READINGS / "first years read on 2026-12-01", HERE / "order of the first years to read from report text, 2026-12-01.tsv", "net income"),
            (READINGS / "current liabilities read on 2026-12-01", HERE / "order of the reports of option C to read from report text, 2026-12-01.tsv", "total assets"))
TIE_COLUMNS = {"net income": ("net_income", "C01_net_income"), "total assets": ("total_assets", "C02_total_assets")}
PLACED = (("total_assets", "C02_total_assets"), ("equity", "C03_equity"), ("total_liabilities", "H03_total_liabilities"), ("current_liabilities", "C17_current_liabilities"), ("noncurrent_liabilities", "C18_noncurrent_liabilities"))
NEAR = "near the balance sheet that balances"
LABELS = ("picks whose report is not read (yet)", "picks without a row in the company table", "picks whose report is read", "no tie item read, or the row has no value to tie to",
          "tied by the latest column (as stage 14 ties now)", "not tied; no other column of the row's year", "not tied; the column of the row's year does not tie either",
          "not tied by the latest column, tied by the column of the row's year", "  of these: the balance sheet does not balance in that column", "  of these: the balance sheet balances in that column",
          "  of these: rows with an empty cell that the column could fill")


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def columns_of(row: dict) -> dict[str, str]:
    """{year of a column: the number printed in it} for a chosen row, after the reference to a note that `choose` dropped; {} where the numbers do not line up with the years. Pure."""
    numbers, years = row["numbers"].split(), row["years"].split()
    if row.get("first_number_dropped_as_a_reference_to_a_note") == "yes":
        numbers = numbers[1:]
    if not years or len(numbers) < len(years) or len(set(years)) != len(years):
        return {}
    return dict(zip(years, numbers))


def years_of_the_row(end: str) -> set[str]:
    """The years a column heading may name for a fiscal year ending on `end` (the rule of stage 14 for net income: a year ending in January to March may be named by the year before). Pure."""
    return {end[:4], str(int(end[:4]) - 1)} if end[5:7] <= "03" else {end[:4]}


def main() -> int:
    builder = load("build_measure_tables", PROJECT / "General tools" / "build_measure_tables.py")
    arguments = sys.argv[1:]
    readings = [(Path(arguments[i]), Path(arguments[i + 1]), arguments[i + 2]) for i in range(0, len(arguments), 3)] if arguments else DEFAULTS
    wanted = {}
    for _folder, picks, _tie in readings:
        for pick in builder.read_table(picks):
            wanted[(pick["cik"], pick["fiscal_year_end"])] = None
    with open(TABLE, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            key = (row["company_number"], row["fiscal_year_end"])
            if key in wanted:
                wanted[key] = {name: row[name] for _item, name in PLACED + (("net_income", "C01_net_income"),)} | {"placed": row["values_read_from_report_text"]}
    for folder, picks, tie in readings:
        item_of_tie, column_of_tie = TIE_COLUMNS[tie]
        reports = {row["address"] for row in builder.read_table(folder / "reports read.tsv") if row["outcome"] == "read"}
        with open(folder / "chosen values.tsv", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE, escapechar="\\")
            per_report = "report" in (reader.fieldnames or [])
            chosen: dict[tuple[str, str], dict[str, dict]] = {}
            for row in reader:
                chosen.setdefault((row["cik"], row["report"] if per_report else ""), {})[row["item"]] = row
        counts, cells = Counter(), Counter()
        for pick in builder.read_table(picks):
            accession = pick["address"].rsplit("/", 1)[-1].removesuffix(".txt")
            items = chosen.get((pick["cik"], accession if per_report else ""))
            row = wanted.get((pick["cik"], pick["fiscal_year_end"]))
            if pick["address"] not in reports:
                counts["picks whose report is not read (yet)"] += 1
                continue
            if row is None:
                counts["picks without a row in the company table"] += 1
                continue
            counts["picks whose report is read"] += 1
            tie_row = (items or {}).get(item_of_tie)
            target = builder.text_number(row[column_of_tie]) if row[column_of_tie] else None
            if tie_row is None or target is None:
                counts["no tie item read, or the row has no value to tie to"] += 1
                continue
            year = tie_row.get("year_of_the_column", "")
            latest_fits = not (tie == "net income" and year and year not in years_of_the_row(pick["fiscal_year_end"]))
            if latest_fits and builder.tie_scale(builder.text_number(tie_row["number_as_printed"]), tie_row.get("scale", ""), target):
                counts["tied by the latest column (as stage 14 ties now)"] += 1
                continue
            columns = columns_of(tie_row)
            own = [found for found in years_of_the_row(pick["fiscal_year_end"]) if found in columns and found != year]
            if len(own) != 1:
                counts["not tied; no other column of the row's year"] += 1
                continue
            column_year = own[0]
            scale = builder.tie_scale(builder.text_number(columns[column_year]), tie_row.get("scale", ""), target)
            if scale is None:
                counts["not tied; the column of the row's year does not tie either"] += 1
                continue
            counts["not tied by the latest column, tied by the column of the row's year"] += 1
            assets, closing = items.get("total_assets"), items.get("total_liabilities_and_equity")
            if not (assets and closing and assets.get("how_chosen") == NEAR and columns_of(assets).get(column_year) and columns_of(assets).get(column_year) == columns_of(closing).get(column_year)):
                counts["  of these: the balance sheet does not balance in that column"] += 1
                continue
            counts["  of these: the balance sheet balances in that column"] += 1
            fillable = [name for item, name in PLACED if not row[name] and item in items and items[item].get("how_chosen") == NEAR and columns_of(items[item]).get(column_year)]
            counts["  of these: rows with an empty cell that the column could fill"] += bool(fillable)
            for name in fillable:
                cells[name] += 1
        print(f"reading | {folder.name} | tie {tie}")
        for label in LABELS:   # a fixed order, each "of these" line under the line it belongs to (the first run of 20.05 printed them in the order first met)
            print(f"  {label} | {counts[label]}")
        for name, count in sorted(cells.items()):
            print(f"  empty cells the column of the row's year could fill | {name} | {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
