#!/usr/bin/env python3
"""Counts the companies of the test side and of the training side that have at least one month in which every measure that applies to them can be calculated.

Written by the AI (Claude Opus 5.5) on 2026-12-02 for the student's question of 12:49:12 (decision record, entry 517): "How many businesses in the test set versus training set have
at least one month where all measures properly applicable to them can be calculated correctly?" It reads the tables in force and writes nothing; it prints labels and counts only.
The test side is counted because the student asked; by the student's rule of entry 144 these counts must not steer a choice made on the training side.

The rules (the AI's reading; each variant changes one of them):
  MONTH       a calendar month from 2010-01 to 2025-12 in which the price table holds the company's price change over one month with dividends (P02_1m).
  APPLICABLE  the measures of section 10 of the note on the pipeline recheck (`Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/count_companies_with_prices_and_their_measures.py`,
              function applicable, loaded from there): every company C01, C02, C03, C04, C07, C10, C13 to C16 and H03; non-financial companies also C17 or C19, and C18; banks and lenders
              B01 to B05; insurers I01; other finance nothing more; economy E01, E02, E05 and E08, with E03, E06 and E07 for U.S. companies and E04 for the others. Share pay, buybacks,
              purchase obligations and lease liabilities are not required. A total of liabilities that the item table marks as doubtful does not count.
  ROW         the company's row of the company table that a person could have read at the end of the month: the latest fiscal year end among the rows whose report was filed by the
              last day of the month, if that fiscal year ended at most 24 months before the month.
  ECONOMY     each economy measure has a value of the home economy for a period that holds the month: the month itself, its quarter, or its year, from any source of the measure.
  Variants: V1 also P01_1m (the change without dividends, which needs a split factor); V2 the row whose own period (period_start to fiscal_year_end) holds the month, though its
  report is filed later; V3 no limit of 24 months on the age of the row; V4 a value of C19 that is a lower bound (the lines marked current, summed) does not count; V5 the economy
  measures by the calendar year of the month only (the rule of section 10); V6 without E04.
Printed: for each side, the companies with prices, those with a month of P02_1m, those with at least one complete month under each variant, the complete company-months, and, for the
main rule, the measures that keep the other companies with a one-month price change from a complete month (a company may lack several; counted in its best month: a month with a
row of the company table comes before one without, then the month that lacks the fewest; "no row of the company table for the month" is counted only when no month has a row).
`--plant-error`: under the main rule the first company of the training side with a complete month is taken as having none, so that the training count falls by one.
Run from the variant folder.
"""
from __future__ import annotations

import csv
import gzip
import importlib.util
import sys
from collections import Counter, defaultdict
from pathlib import Path

VARIANT = Path(__file__).resolve().parents[2]
TABLES = VARIANT / "Processed data" / "Tables of measures"
RECHECK = VARIANT / "Ad hoc" / "2026-12-02 Pipeline recheck, reproducibility and the data extracted" / "count_companies_with_prices_and_their_measures.py"
FIRST, LAST = "2010-01", "2025-12"
AGE_LIMIT = 24
VARIANTS = ("main", "V1 also P01_1m", "V2 the row whose own period holds the month", "V3 no limit on the age of the row", "V4 a C19 lower bound does not count",
            "V5 economy by the calendar year only", "V6 without E04")


def load_section_10():
    spec = importlib.util.spec_from_file_location("section_10_rules", RECHECK)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def month_index(month: str) -> int:
    return int(month[:4]) * 12 + int(month[5:7]) - 1


def quarter_of(month: str) -> str:
    return f"{month[:4]}-Q{(int(month[5:7]) - 1) // 3 + 1}"


def main(arguments: list[str]) -> int:
    rules = load_section_10()
    economy_periods = set()
    with open(TABLES / "economy measures.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["value"].strip() and row["measure"].startswith("E"):
                economy_periods.add((row["measure"], row["economy"], row["period"]))
    months_of: dict[str, dict[str, tuple[bool, bool]]] = defaultdict(dict)
    side_of_priced: dict[str, str] = {}
    with gzip.open(TABLES / "month-end prices and price changes.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            side_of_priced[row["company_number"]] = row["side"]
            if FIRST <= row["month"] <= LAST:
                old = months_of[row["company_number"]].get(row["month"], (False, False))
                months_of[row["company_number"]][row["month"]] = (old[0] or bool(row["P02_1m"].strip()), old[1] or bool(row["P01_1m"].strip()))
    doubtful = set()
    with gzip.open(VARIANT / "Processed data" / "Company item values" / "item values by company and fiscal year.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["item"] == "H03" and "doubt" in row["note"].lower():
                doubtful.add((row["company_number"], row["fiscal_year_end"]))
    rows_of = defaultdict(list)
    about = {}
    with open(TABLES / "company measures by fiscal year.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            company = row["company_number"]
            if company not in side_of_priced:
                continue
            about[company] = (row["side"], row["kind"], row["home_economy"])
            have = {measure for measure, columns in rules.COLUMNS.items() if any(row[column].strip() for column in columns)}
            if (company, row["fiscal_year_end"]) in doubtful:
                have.discard("H03")
            lower_bound = row["C19_how"].startswith("the lines marked current, summed")
            end_index = month_index(row["fiscal_year_end"][:7])
            start_index = month_index(row["period_start"][:7]) if row["period_start"].strip() else end_index - 11   # without a period start: the twelve months up to the fiscal year end
            rows_of[company].append({"end": row["fiscal_year_end"], "start_index": start_index, "end_index": end_index, "filed": row["date_filed"], "have": have,
                                     "lower_bound": lower_bound})

    def economy_ok(measure: str, home: str, month: str, by_year_only: bool) -> bool:
        if by_year_only:
            return any((measure, home, period) in economy_periods for period in (month[:4],)) or any(
                (measure, home, f"{month[:4]}-{suffix}") in economy_periods for suffix in ("Q1", "Q2", "Q3", "Q4", "01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12"))
        return any((measure, home, period) in economy_periods for period in (month, quarter_of(month), month[:4]))

    counts = defaultdict(Counter)
    lacking = defaultdict(Counter)
    planted = "--plant-error" in arguments
    for company, months in sorted(months_of.items()):
        side = side_of_priced[company]
        counts[side]["companies with prices"] += 1
        p02_months = sorted(month for month, (p02, _p01) in months.items() if p02)
        if not p02_months:
            continue
        counts[side]["companies with a month of P02_1m in 2010 to 2025"] += 1
        if company not in about:
            counts[side]["of them without a row in the company table"] += 1
            continue
        _side, kind, home = about[company]
        rows = sorted(rows_of[company], key=lambda item: (item["end"], item["filed"]))
        best_missing = None
        for variant in VARIANTS:
            wanted_company, wanted_economy = rules.applicable(kind, home, "V2" if variant.startswith("V6") else "main")   # the section 10 program names "without E04" V2
            complete_months = 0
            for month in p02_months:
                if variant.startswith("V1") and not months[month][1]:
                    continue
                month_end = f"{month}-31"
                if variant.startswith("V2"):
                    candidates = [item for item in rows if item["start_index"] <= month_index(month) <= item["end_index"]]
                else:
                    candidates = [item for item in rows if item["filed"] and item["filed"] <= month_end
                                  and (variant.startswith("V3") or month_index(month) - item["end_index"] <= AGE_LIMIT)]
                missing = set()
                if not candidates:
                    missing.add("no row of the company table for the month")
                else:
                    chosen = max(candidates, key=lambda item: (item["end"], item["filed"]))
                    have = set(chosen["have"])
                    if variant.startswith("V4") and chosen["lower_bound"]:
                        have.discard("C19")
                    if "C17" in have or "C19" in have:
                        have.add("CL")
                    missing |= {measure for measure in wanted_company if measure not in have}
                    missing |= {measure for measure in wanted_economy if measure != "E08" and not economy_ok(measure, home, month, variant.startswith("V5"))}
                if not missing:
                    complete_months += 1
                elif variant == "main":
                    rank = (bool(candidates) is False, len(missing))   # a month with a row comes before a month without one, then the fewer measures missing
                    if best_missing is None or rank < best_missing[0]:
                        best_missing = (rank, missing)
            if variant == "main" and planted and side == "training" and complete_months and not counts["training"]["planted"]:
                counts["training"]["planted"] = 1
                complete_months = 0
            counts[side][f"{variant} | companies with at least one complete month"] += complete_months > 0
            counts[side][f"{variant} | complete company-months"] += complete_months
            if variant == "main" and not complete_months and best_missing:
                for measure in best_missing[1]:
                    lacking[side][measure] += 1
    for side in ("test", "training"):
        for key in ("companies with prices", "companies with a month of P02_1m in 2010 to 2025", "of them without a row in the company table"):
            print(f"{side} | {key} | {counts[side][key]}")
        for variant in VARIANTS:
            print(f"{side} | {variant} | companies with at least one complete month | {counts[side][variant + ' | companies with at least one complete month']} | complete company-months | {counts[side][variant + ' | complete company-months']}")
        print(f"{side} | main | companies with a month of P02_1m and no complete month, by what their best month lacks | " + " | ".join(f"{key} {value}" for key, value in lacking[side].most_common(16)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
