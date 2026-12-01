#!/usr/bin/env python3
"""Measures what the trials of options E and G gave: for each fiscal year of the samples, whether the report read at the SEC holds the values the option looks for, and whether they can be tied to the row of the
company table without doubt. Reads files on disk only; sends no request; changes no table of the pipeline.

Written by the AI (Claude Opus 5.5) on 2026-12-01 (decision record, entry 479). Inputs: the tables of picks beside this program (`pick_samples_for_options_e_and_g.py`), the chosen values of the two trial readings
(`Processed data/Values from report text/trial of option E on 2026-12-01/` and `.../trial of option G on 2026-12-01/`, written by `General tools/read_values_from_report_text.py choose`), and the company table in force.

How a value is tied to a row (the AI's rules for this measurement; a rule for the pipeline would be written and tested apart):
  E  the reader's total assets, printed number times its stated scale (or as printed where no scale is stated), equal the row's total assets (C02) to within half of the printed unit, or 0.1 percent: the same balance sheet
     and column. Then a row "total current liabilities" chosen in that balance sheet could fill C17 of the row (and C18 by the rule of stage 6).
  G  the reader's net income, so scaled, equals the row's profit (C01) to within half of the printed unit, or 0.1 percent, and the column read is that of the row's fiscal year (the year of the column, where the headings
     name one, is the year of the fiscal year end): the same year's statements. Then total assets, equity and the liabilities chosen in that report's balance sheet could fill the row.
Output: labels and data only; the table `trials of options E and G, value by value.tsv` beside this program (refused if it exists).
"""
from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
TABLE = PROJECT / "Processed data" / "Tables of measures" / "company measures by fiscal year.tsv"
TRIALS = {group: (HERE / f"picks of the trial of option {group}.tsv", PROJECT / "Processed data" / "Values from report text" / f"trial of option {group} on 2026-12-01") for group in ("E", "G", "C")}   # C added at 16:35
OUTPUT = HERE / "trials of options C, E and G, value by value.tsv"   # the table of the first run, of E and G only, is kept under its own name
SCALES = {"units": 1.0, "thousands": 1e3, "millions": 1e6, "billions": 1e9}
NEAR = "near the balance sheet that balances"


def number(text: str) -> float | None:
    try:
        return float(text.replace(",", "")) if text and text.strip() else None
    except ValueError:
        return None


def ties(printed: float | None, scale: str, value: float | None) -> bool:
    """Whether a printed number with its scale (as printed where none is stated) is the table's value: to half of the printed unit or 0.1 percent. Pure."""
    if printed is None or value is None:
        return False
    factor = SCALES.get(scale, 1.0)
    return abs(printed * factor - value) <= max(factor / 2, abs(value) * 0.001)


def table_rows(path: Path, **options) -> list[dict]:
    if not path.is_file():
        return []
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t", **options))


def main() -> int:
    if OUTPUT.exists():
        print(f"refused | the table exists | {OUTPUT.name}")
        return 2
    wanted = {}
    for group, (picks_path, _folder) in TRIALS.items():
        for pick in table_rows(picks_path):
            wanted[(pick["cik"], pick["fiscal_year_end"])] = None
    with open(TABLE, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if (row["company_number"], row["fiscal_year_end"]) in wanted:
                wanted[(row["company_number"], row["fiscal_year_end"])] = row
    counts, out = Counter(), []
    for group, (picks_path, folder) in TRIALS.items():
        reports = {row["cik"]: row for row in table_rows(folder / "reports read.tsv")}
        chosen: dict[str, dict[str, dict]] = {}
        for row in table_rows(folder / "chosen values.tsv", quoting=csv.QUOTE_NONE, escapechar="\\"):
            chosen.setdefault(row["cik"], {})[row["item"]] = row
        for pick in table_rows(picks_path):
            company, end = pick["cik"], pick["fiscal_year_end"]
            table_row = wanted.get((company, end)) or {}
            read = reports.get(company, {}).get("outcome", "not asked")
            counts[(group, "reports", read if read in ("read", "not asked") else "not fetched")] += 1
            items = chosen.get(company, {})
            get = lambda item: (number(items[item]["number_as_printed"]), items[item]["scale"], items[item]["how_chosen"], items[item]["year_of_the_column"]) if item in items else (None, "", "", "")
            assets, current, total, equity, income = get("total_assets"), get("current_liabilities"), get("total_liabilities"), get("equity"), get("net_income")
            balanced = assets[2] == NEAR
            if group in ("E", "C"):   # C is measured as E
                tied = ties(assets[0], assets[1], number(table_row.get("C02_total_assets", "")))
                fills = [item for item, found in (("C17", current),) if found[0] is not None and found[2] == NEAR] if tied else []
                verdict = ("a row of current liabilities in the balance sheet that balances, tied by total assets" if fills else
                           "tied by total assets, but no row of current liabilities in that balance sheet" if tied else
                           "a balance sheet that balances, not tied (its total assets differ from the row's)" if balanced else "no balance sheet that balances was found")
            else:
                year_fits = not income[3] or income[3] == end[:4] or income[3] == str(int(end[:4]) + (1 if end[5:7] < "06" else 0))
                tied = ties(income[0], income[1], number(table_row.get("C01_net_income", ""))) and year_fits
                fills = [item for item, found in (("C02", assets), ("C03", equity), ("H03", total), ("C17", current)) if found[0] is not None and (found[2] == NEAR or item == "C02" and balanced)] if tied else []
                verdict = ("tied by net income, with total assets in the balance sheet that balances" if tied and "C02" in fills else
                           "tied by net income, but no balance sheet that balances" if tied else
                           "net income read but not tied (another year, a restatement, or a misread)" if income[0] is not None else "no net income read")
            counts[(group, "verdict", verdict)] += 1
            for item in fills:
                counts[(group, "values that could be filled", item)] += 1
            out.append({"option": group, "company_number": company, "fiscal_year_end": end, "report_read": pick["address"].rsplit("/", 1)[-1].removesuffix(".txt"), "form": pick["form"], "outcome_of_the_fetch": read,
                        "verdict": verdict, "values_that_could_be_filled": " ".join(fills),
                        "total_assets_read": "" if assets[0] is None else f"{assets[0]:g} {assets[1]}", "total_assets_of_the_row": table_row.get("C02_total_assets", ""),
                        "net_income_read": "" if income[0] is None else f"{income[0]:g} {income[1]} (column {income[3] or 'not named'})", "net_income_of_the_row": table_row.get("C01_net_income", ""),
                        "current_liabilities_read": "" if current[0] is None else f"{current[0]:g} {current[1]} ({current[2]})"})
    with open(OUTPUT, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, list(out[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(out)
    for key, count in sorted(counts.items()):
        print(" | ".join(key) + f" | {count}")
    print(f"written | {OUTPUT.name} | rows {len(out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
