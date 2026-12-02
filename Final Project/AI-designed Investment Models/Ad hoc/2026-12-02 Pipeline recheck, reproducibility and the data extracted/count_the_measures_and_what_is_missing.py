#!/usr/bin/env python3
"""Counts, for every measure of `Measures register.tsv` that is in use or used by a rule, how many values the tables in force hold and how many are missing.

Written by the AI (Claude Opus 5.5) on 2026-12-02 at the student's questions of entry 500 ("How many measures can be computed? How much data is missing?").
It reads the tables in force under `Processed data/` and writes nothing; it prints labels and counts only, never a value of a price provider.

What is counted (each rule is the AI's choice):
  - The unit of the company measures is a row of `company measures by fiscal year.tsv`: one company and one fiscal year end (a company-year). A measure is present in a row when its column
    is filled; C09 (four kinds of lease liabilities) and C10 (five share counts) are present when any of their columns is filled. The measures of banks (B01 to B05) are counted over the rows
    of the kind "banks and lenders", I01 over the rows of the kind "insurers", all others over all rows.
  - THE TEST SIDE IS SHOWN ONLY AS TOTALS. Every breakdown (by year, kind, economy, size) is of the training side, because the student's rule of entry 144 lets no measure done on the test set
    influence what is done on the training set; a choice of how to treat missing values made on these numbers rests on the training side only.
  - The years of the breakdown are the years of accrual 2010 to 2025, the window in which the price table has months (2009-12 to 2025-11).
  - Size: fifths of the total assets in U.S. dollars of the training rows of each year of accrual (rows without total assets form their own group).
  - Economy measures: a company-year has an economy measure when the long table of economy measures holds a value of that measure for the company's home economy in any period of
    the company-year's year of accrual (any source, any frequency). "S" rows of that table (stand-ins: exchange rates, consumer prices, policy rates) are counted apart.
  - Prices: a company has prices when the price table holds a row for it. A company-year can be paired with a later price change when the price table holds, for the company, a row of the
    month in which the report was filed (date_filed) with P02 over 12 months; the same is counted for the month of the fiscal year end.
Run from the variant folder:
  python -I -B "Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/count_the_measures_and_what_is_missing.py"
"""
from __future__ import annotations

import csv
import gzip
import sys
from collections import Counter, defaultdict
from pathlib import Path

VARIANT = Path(__file__).resolve().parents[2]
TABLES = VARIANT / "Processed data" / "Tables of measures"
COMPANY_TABLE = TABLES / "company measures by fiscal year.tsv"
TEXT_TABLE = TABLES / "company measures from report text.tsv"
TEXT_VALUES = TABLES / "company values from report text.tsv"
ECONOMY_TABLE = TABLES / "economy measures.tsv"
PRICE_TABLE = TABLES / "month-end prices and price changes.tsv.gz"
COVERAGE = VARIANT / "Processed data" / "Collection coverage" / "companies.tsv"
REGISTER = VARIANT / "Measures register.tsv"
YEARS = [str(year) for year in range(2010, 2026)]

# measure id -> (columns, any one of which makes the measure present; the kind over whose rows it is counted, or None for all rows)
COMPANY_MEASURES = {
    "C01": (["C01_net_income"], None),
    "C02": (["C02_total_assets"], None),
    "C03": (["C03_equity"], None),
    "C04": (["C04_cash_from_operations"], None),
    "C05": (["C05_share_pay"], None),
    "C06": (["C06_buybacks"], None),
    "C07": (["C07_capital_expenditure"], None),
    "C08": (["C08_purchase_obligations_total"], None),
    "C09": (["C09_operating_lease_liability", "C09_lease_liabilities_international", "C09_finance_lease_liability", "C09_future_minimum_operating_lease_payments"], None),
    "C10": (["C10_shares_balance_sheet", "C10_shares_cover_page", "C10_shares_weighted_average_basic", "C10_shares_weighted_average_diluted", "C10_shares_issued"], None),
    "C11": (["C11_revenue"], None),
    "C12": (["C12_physical_assets"], None),
    "C13": (["C13_free_cash_flow"], None),
    "C14": (["C14_return_on_assets"], None),
    "C15": (["C15_return_on_equity"], None),
    "C16": (["C16_equity_against_total_assets"], None),
    "C17": (["C17_current_liabilities"], None),
    "C18": (["C18_noncurrent_liabilities"], None),
    "C19": (["C19_current_liabilities_from_the_lines_of_the_balance_sheet"], None),
    "H03": (["H03_total_liabilities"], None),
    "B01": (["B01_efficiency_ratio"], "banks and lenders"),
    "B02": (["B02_net_interest_income_against_total_assets"], "banks and lenders"),
    "B03": (["B03_deposits_against_total_assets"], "banks and lenders"),
    "B04": (["B04_liabilities_due_on_demand_or_within_a_year_approximated"], "banks and lenders"),
    "B05": (["B05_liabilities_due_after_a_year_approximated_as_total_less_b04"], "banks and lenders"),
    "I01": (["I01_claims_against_premiums"], "insurers"),
}
CORE_SETS = {
    "C01 to C04 (profit, total assets, equity, cash from operations)": ["C01", "C02", "C03", "C04"],
    "C13 to C16 (the four ratios and free cash flow)": ["C13", "C14", "C15", "C16"],
    "C01 to C04, C07, C13 to C16, H03, C17, C18": ["C01", "C02", "C03", "C04", "C07", "C13", "C14", "C15", "C16", "H03", "C17", "C18"],
}
ECONOMY_MEASURES = ["E01", "E02", "E03", "E04", "E05", "E06", "E07"]


def present(row: dict, columns: list[str]) -> bool:
    return any((row.get(column) or "").strip() for column in columns)


def share(part: int, whole: int) -> str:
    return f"{100 * part / whole:.1f}%" if whole else "n/a"


def economy_years() -> tuple[set[tuple[str, str, str]], dict[str, set[str]]]:
    """({(measure, economy, year)} with a value; {measure: economies with any value}) of the long economy table, measures E01 to E07 and the stand-ins S."""
    have, economies = set(), defaultdict(set)
    with open(ECONOMY_TABLE, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["value"].strip():
                have.add((row["measure"], row["economy"], row["period"][:4]))
                economies[row["measure"]].add(row["economy"])
    return have, economies


def price_months() -> tuple[dict[str, set[str]], dict[str, set[str]], Counter, Counter, int]:
    """({company: months with a row}, {company: months with P02 over 12 months}, rows with a value by column, rows by side, rows)."""
    months, with_p02_12, filled, sides, rows = defaultdict(set), defaultdict(set), Counter(), Counter(), 0
    with gzip.open(PRICE_TABLE, "rt", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        change_columns = [column for column in reader.fieldnames if column.startswith(("P01_", "P02_"))]
        for row in reader:
            rows += 1
            sides[row["side"]] += 1
            months[row["company_number"]].add(row["month"])
            for column in change_columns:
                if row[column].strip():
                    filled[column] += 1
            if row["P02_12m"].strip():
                with_p02_12[row["company_number"]].add(row["month"])
    return months, with_p02_12, filled, sides, rows


def main() -> int:
    register = {row["id"]: row for row in csv.DictReader(open(REGISTER, encoding="utf-8"), delimiter="\t")}
    status = Counter(row["status"] for row in register.values())
    print("register | rows " + str(len(register)) + " | " + " | ".join(f"{key} {value}" for key, value in sorted(status.items())))
    covered = {row["company_number"]: row for row in csv.DictReader(open(COVERAGE, encoding="utf-8"), delimiter="\t") if row.get("covered", "").strip().lower() in ("yes", "true", "1", "covered")}
    print(f"coverage | covered companies {len(covered)}")

    have_economy, economies_of = economy_years()
    months_of, p02_months_of, price_filled, price_sides, price_rows = price_months()

    rows_by_side, rows_of_kind = Counter(), Counter()
    present_count = {side: Counter() for side in ("training", "test")}
    companies_with = defaultdict(set)
    companies_training = set()
    by_year = defaultdict(Counter)            # training: year -> measure -> present
    rows_by_year = Counter()
    by_kind = defaultdict(Counter)
    rows_by_kind_training = Counter()
    by_area = defaultdict(Counter)
    rows_by_area = Counter()
    core = Counter()
    years_with_roa = defaultdict(set)
    economy_present = Counter()
    economy_rows = 0
    stand_in_present = 0
    paired_filed, paired_year_end, rows_of_priced_companies = 0, 0, 0
    assets_by_year = defaultdict(list)
    measure_by_row = []                       # training rows: (year, total assets in dollars or None, {measure: present}) for the fifths of size
    with open(COMPANY_TABLE, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            side, kind, year = row["side"], row["kind"], row["year_of_accrual"]
            rows_by_side[side] += 1
            rows_of_kind[(side, kind)] += 1
            got = {measure: present(row, columns) for measure, (columns, _kind) in COMPANY_MEASURES.items()}
            for measure, (columns, only_kind) in COMPANY_MEASURES.items():
                if only_kind is not None and kind != only_kind:
                    continue
                if got[measure]:
                    present_count[side][measure] += 1
                    if side == "training":
                        companies_with[measure].add(row["company_number"])
            if side != "training":
                continue
            companies_training.add(row["company_number"])
            rows_by_kind_training[kind] += 1
            area = "United States" if row["home_economy"] == "US" else "other economies"
            rows_by_area[area] += 1
            for measure, (columns, only_kind) in COMPANY_MEASURES.items():
                if only_kind is None:
                    by_kind[kind][measure] += got[measure]
                    by_area[area][measure] += got[measure]
            if year in YEARS:
                rows_by_year[year] += 1
                for measure, (columns, only_kind) in COMPANY_MEASURES.items():
                    if only_kind is None:
                        by_year[year][measure] += got[measure]
                for name, measures in CORE_SETS.items():
                    core[name] += all(got[measure] for measure in measures)
                if got["C14"]:
                    years_with_roa[row["company_number"]].add(year)
                assets = row.get("C02_total_assets_usd", "").strip()
                value = float(assets) if assets else None
                if value is not None:
                    assets_by_year[year].append(value)
                measure_by_row.append((year, value, {measure: got[measure] for measure in ("C05", "C06", "C07", "C11", "C13", "C17")}))
                economy_rows += 1
                for measure in ECONOMY_MEASURES:
                    economy_present[measure] += (measure, row["home_economy"], year) in have_economy
                stand_in_present += ("S", row["home_economy"], year) in have_economy
                company = row["company_number"]
                if company in months_of:
                    rows_of_priced_companies += 1
                    paired_filed += row["date_filed"][:7] in p02_months_of[company]
                    paired_year_end += row["fiscal_year_end"][:7] in p02_months_of[company]

    print(f"company table | rows {sum(rows_by_side.values())} | training {rows_by_side['training']} | test {rows_by_side['test']} | companies on the training side {len(companies_training)}")
    for (side, kind), count in sorted(rows_of_kind.items()):
        print(f"company table | rows of the kind | {side} | {kind} | {count}")
    for measure, (columns, only_kind) in COMPANY_MEASURES.items():
        base = {side: (rows_by_side[side] if only_kind is None else rows_of_kind[(side, only_kind)]) for side in ("training", "test")}
        name = register.get(measure, {}).get("measure", "")
        print(f"measure | {measure} | {name} | counted over {'all rows' if only_kind is None else 'rows of ' + only_kind} | training rows with a value {present_count['training'][measure]} of {base['training']} ({share(present_count['training'][measure], base['training'])})"
              f" | test {present_count['test'][measure]} of {base['test']} ({share(present_count['test'][measure], base['test'])}) | training companies with a value in some year {len(companies_with[measure])}")
    measures_all_rows = [measure for measure, (_columns, only_kind) in COMPANY_MEASURES.items() if only_kind is None and measure not in ("C11", "C12", "C19")]
    cells = rows_by_side["training"] * len(measures_all_rows)
    filled = sum(present_count["training"][measure] for measure in measures_all_rows)
    print(f"missing cells | training | measures counted over all rows, without C11 and C12 (used by a rule) and C19 (only where the report tags no current total) | measures {len(measures_all_rows)} | cells {cells} | filled {filled} | missing {cells - filled} ({share(cells - filled, cells)})")
    print(f"years | training rows in the years of accrual 2010 to 2025 {sum(rows_by_year.values())} of {rows_by_side['training']}")
    shown = ["C01", "C02", "C03", "C04", "C05", "C06", "C07", "C11", "C13", "C14", "C17", "H03"]
    print("by year | year | rows | " + " | ".join(shown))
    for year in YEARS:
        print(f"by year | {year} | {rows_by_year[year]} | " + " | ".join(share(by_year[year][measure], rows_by_year[year]) for measure in shown))
    print("by kind | kind | rows | " + " | ".join(shown))
    for kind, count in sorted(rows_by_kind_training.items()):
        print(f"by kind | {kind} | {count} | " + " | ".join(share(by_kind[kind][measure], count) for measure in shown))
    print("by economy | group | rows | " + " | ".join(shown))
    for area, count in sorted(rows_by_area.items()):
        print(f"by economy | {area} | {count} | " + " | ".join(share(by_area[area][measure], count) for measure in shown))
    fifths_bounds = {}
    for year, values in assets_by_year.items():
        values = sorted(values)
        fifths_bounds[year] = [values[int(len(values) * step / 5)] for step in (1, 2, 3, 4)]
    size_rows, size_present = Counter(), defaultdict(Counter)
    for year, value, got in measure_by_row:
        group = "no total assets" if value is None else f"fifth {1 + sum(value >= bound for bound in fifths_bounds[year])} of total assets in dollars"
        size_rows[group] += 1
        for measure, is_present in got.items():
            size_present[group][measure] += is_present
    print("by size | group | rows | C05 | C06 | C07 | C11 | C13 | C17")
    for group in sorted(size_rows):
        print(f"by size | {group} | {size_rows[group]} | " + " | ".join(share(size_present[group][measure], size_rows[group]) for measure in ("C05", "C06", "C07", "C11", "C13", "C17")))
    for name, count in core.items():
        print(f"complete rows | training, years 2010 to 2025 | {name} | {count} of {sum(rows_by_year.values())} ({share(count, sum(rows_by_year.values()))})")
    long_panels = sum(1 for years in years_with_roa.values() if len(years) >= 5)
    print(f"panels | training companies with return on assets in 5 or more years of 2010 to 2025 | {long_panels} of {len(companies_training)}")

    print(f"economy | home economies with a value | " + " | ".join(f"{measure} {len(economies_of.get(measure, ()))}" for measure in ECONOMY_MEASURES + ["S"]))
    print(f"economy | training company-years of 2010 to 2025 whose home economy has the measure in that year | rows {economy_rows} | " + " | ".join(f"{measure} {economy_present[measure]} ({share(economy_present[measure], economy_rows)})" for measure in ECONOMY_MEASURES) + f" | stand-ins S {stand_in_present} ({share(stand_in_present, economy_rows)})")

    priced = set(months_of)
    priced_training = {company for company in priced if company in companies_training}
    print(f"prices | rows of the price table {price_rows} | training {price_sides['training']} | test {price_sides['test']} | companies with a row {len(priced)} | of them on the training side {len(priced_training)} | covered companies {len(covered)} ({share(len(priced), len(covered))} with a row)")
    for column in sorted(price_filled, key=lambda name: (name[:3], int(name.split('_')[1][:-1]))):
        print(f"prices | rows with a value | {column} | {price_filled[column]} ({share(price_filled[column], price_rows)})")
    print(f"prices | training company-years of 2010 to 2025 of companies with prices {rows_of_priced_companies} | with P02 over 12 months from the month the report was filed {paired_filed} | from the month of the fiscal year end {paired_year_end} | of all training company-years of 2010 to 2025 {sum(rows_by_year.values())}")

    text_rows = list(csv.DictReader(open(TEXT_TABLE, encoding="utf-8"), delimiter="\t"))
    text_sides = Counter(row["side"] for row in text_rows)
    print(f"report text | rows {len(text_rows)} | companies {len({row['company_number'] for row in text_rows})} | training rows {text_sides['training']} | test rows {text_sides['test']}")
    for column in ("C01_net_income", "C02_total_assets", "C03_equity", "C04_cash_from_operations", "C13_if_capital_expenditure_is_its_absolute_value", "C14_return_on_assets", "C15_return_on_equity", "C16_equity_against_total_assets"):
        print(f"report text | rows with a value | {column} | {sum(1 for row in text_rows if row[column].strip())}")
    print("report text | scale basis | " + " | ".join(f"{key or '(empty)'} {value}" for key, value in Counter(row["scale_basis"] for row in text_rows).most_common()))
    text_values = list(csv.DictReader(open(TEXT_VALUES, encoding="utf-8"), delimiter="\t"))
    print(f"report text values | values {len(text_values)} | scale | " + " | ".join(f"{key or '(empty)'} {value}" for key, value in Counter(row["scale"] for row in text_values).most_common()))
    print(f"report text values | with a value in units {sum(1 for row in text_values if row['value_in_units'].strip())} | without {sum(1 for row in text_values if not row['value_in_units'].strip())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
