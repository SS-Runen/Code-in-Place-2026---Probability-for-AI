#!/usr/bin/env python3
"""Measures properties of the data in force that can skew an analysis: who has prices, where values come from, units and currencies, time windows, ratios that are hard to compare,
the shape of the panel, and whether values are missing at random.

Written by the AI (Claude Opus 5.5) on 2026-12-02 at the student's question of entry 500 ("how much will potential analyses be skewed or affected by the characteristics of the
current data (scale, units, comparability, time windows, missing values, etc.)?"). It reads the tables in force and writes nothing; it prints labels and counts only, never a value
of a price provider. Every breakdown is of the TRAINING SIDE (the student's rule of entry 144; see `count_the_measures_and_what_is_missing.py` beside it); the years are the years of
accrual 2010 to 2025 unless a line says otherwise.

What each part measures (each rule is the AI's choice):
  A  companies with prices against the companies they are drawn from: (a) among the covered training companies with a symbol in the first provider's list (the price tool's queue),
     those with prices on disk against all; (b) among all covered training companies of the company table, those with a row in the price table against all. For each feature the
     shares of its levels and the total variation distance (half the sum of the absolute differences of the shares; 0 = the same mix, 1 = no level in common). Fundamentals of the
     two groups: the share of company-years with a loss, and the median of total assets in U.S. dollars and of return on assets.
  B  where the values come from: for each item, the share of the training rows with a value whose value is calculated (column values_calculated) or read from report text (column
     values_read_from_report_text); the profit methods; the rows in another currency than the U.S. dollar.
  C  time: the month of the fiscal year end; rows whose year of accrual is not the calendar year of the fiscal year end; rows outside 2010 to 2025; the last month of the price table
     with each holding period filled.
  D  ratios: equity at or below zero, and the tails of return on assets, return on equity and equity against total assets.
  E  the panel: training companies by the number of years of 2010 to 2025 with a row, and by the last such year.
  F  missing and outcome: the share of company-years with a loss among rows with and without a value of share pay, buybacks, capital expenditure and current liabilities.
  G  the companies left out (416, rule by rule) against the covered companies: the share in the United States.
Run from the variant folder:
  python -I -B "Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/measure_what_may_skew_analyses.py"
"""
from __future__ import annotations

import csv
import gzip
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

VARIANT = Path(__file__).resolve().parents[2]
TABLES = VARIANT / "Processed data" / "Tables of measures"
COMPANY_TABLE = TABLES / "company measures by fiscal year.tsv"
PRICE_TABLE = TABLES / "month-end prices and price changes.tsv.gz"
QUEUE = VARIANT / "Processed data" / "Price collection" / "price queue.tsv"
COVERAGE = VARIANT / "Processed data" / "Collection coverage" / "companies.tsv"
LEFT_OUT = VARIANT / "Companies left out of the collection.tsv"
YEARS = {str(year) for year in range(2010, 2026)}
ITEMS = ["C01", "C02", "C03", "C17", "C18", "H03"]


def number(text: str) -> float | None:
    text = (text or "").strip()
    try:
        return float(text) if text else None
    except ValueError:
        return None


def share(part: float, whole: float) -> str:
    return f"{100 * part / whole:.1f}%" if whole else "n/a"


def distance(first: Counter, second: Counter) -> float:
    """Total variation distance between the mixes of levels of two groups. Pure."""
    total_first, total_second = sum(first.values()), sum(second.values())
    levels = set(first) | set(second)
    return 0.5 * sum(abs(first[level] / total_first - second[level] / total_second) for level in levels) if total_first and total_second else float("nan")


def compare(label: str, feature: str, group: Counter, whole: Counter) -> None:
    print(f"A | {label} | {feature} | distance {distance(group, whole):.3f} | " + " | ".join(f"{level}: {share(group[level], sum(group.values()))} against {share(whole[level], sum(whole.values()))}" for level, _count in whole.most_common(6)))


def quantiles(values: list[float], points=(0.01, 0.05, 0.5, 0.95, 0.99)) -> str:
    values = sorted(values)
    return " | ".join(f"q{int(point * 100)} {values[min(len(values) - 1, int(point * len(values)))]:.4g}" for point in points) if values else "no values"


def main() -> int:
    priced = set()
    last_months = {}
    with gzip.open(PRICE_TABLE, "rt", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        change_columns = [column for column in reader.fieldnames if column.startswith(("P01_", "P02_"))]
        for row in reader:
            priced.add(row["company_number"])
            for column in change_columns:
                if row[column].strip() and row["month"] > last_months.get(column, ""):
                    last_months[column] = row["month"]
            if "first" not in last_months or row["month"] < last_months["first"]:
                last_months["first"] = row["month"]
            if row["month"] > last_months.get("last", ""):
                last_months["last"] = row["month"]

    # A (a): the price tool's queue, training side
    queue = [row for row in csv.DictReader(open(QUEUE, encoding="utf-8"), delimiter="\t") if row["side"] == "training"]
    on_disk = [row for row in queue if row["state"] == "prices on disk"]
    print(f"A | queue, training side | companies with a symbol in the provider's list {len(queue)} | with prices on disk {len(on_disk)}")
    for feature in ("home_economy", "industry_division", "size", "kind", "listing"):
        level = (lambda row: "United States" if row["home_economy"] == "US" else "other economies") if feature == "home_economy" else (lambda row, feature=feature: row[feature])
        compare("prices on disk against all of the queue", feature, Counter(level(row) for row in on_disk), Counter(level(row) for row in queue))

    # one pass over the company table
    company_features = {}
    loss_rows = Counter()
    rows_in_years = Counter()
    assets_latest = {}
    roa_values = defaultdict(list)
    source_calc, source_text, source_rows = Counter(), Counter(), Counter()
    methods, currencies = Counter(), Counter()
    year_end_month, accrual_differs, outside = Counter(), 0, 0
    equity_nonpositive, equity_nonpositive_with_roe, rows_years = 0, 0, 0
    roa_all, roe_all, eta_all = [], [], []
    years_of_company = defaultdict(set)
    missing_vs_loss = {measure: Counter() for measure in ("C05", "C06", "C07", "C17")}
    columns_of = {"C05": "C05_share_pay", "C06": "C06_buybacks", "C07": "C07_capital_expenditure", "C17": "C17_current_liabilities"}
    with open(COMPANY_TABLE, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["side"] != "training":
                continue
            company, year = row["company_number"], row["year_of_accrual"]
            company_features[company] = {"home_economy": "United States" if row["home_economy"] == "US" else "other economies", "kind": row["kind"], "industry_division": row["industry_division"], "tier": row["tier"]}
            calculated = set((row["values_calculated"] or "").replace(";", " ").split())
            from_text = set((row["values_read_from_report_text"] or "").replace(";", " ").split())
            for item, column in (("C01", "C01_net_income"), ("C02", "C02_total_assets"), ("C03", "C03_equity"), ("C17", "C17_current_liabilities"), ("C18", "C18_noncurrent_liabilities"), ("H03", "H03_total_liabilities")):
                if row[column].strip():
                    source_rows[item] += 1
                    source_calc[item] += item in calculated
                    source_text[item] += item in from_text
            methods[row["C01_method"] or "(none)"] += 1
            currencies["U.S. dollar" if row["currency"] == "USD" else "another currency"] += 1
            year_end_month[row["fiscal_year_end"][5:7]] += 1
            if year and row["fiscal_year_end"][:4] != year:
                accrual_differs += 1
            if year not in YEARS:
                outside += 1
                continue
            rows_years += 1
            years_of_company[company].add(year)
            profit = number(row["C01_net_income"])
            loss = profit is not None and profit < 0
            in_price = company in priced
            loss_rows[(in_price, "rows")] += profit is not None
            loss_rows[(in_price, "losses")] += loss
            assets = number(row["C02_total_assets_usd"])
            if assets is not None:
                assets_latest[company] = (year, assets) if company not in assets_latest or year > assets_latest[company][0] else assets_latest[company]
            roa = number(row["C14_return_on_assets"])
            if roa is not None:
                roa_values[in_price].append(roa)
                roa_all.append(roa)
            roe = number(row["C15_return_on_equity"])
            if roe is not None:
                roe_all.append(roe)
            eta = number(row["C16_equity_against_total_assets"])
            if eta is not None:
                eta_all.append(eta)
            equity = number(row["C03_equity"])
            if equity is not None and equity <= 0:
                equity_nonpositive += 1
                equity_nonpositive_with_roe += roe is not None
            if profit is not None:
                for measure, column in columns_of.items():
                    state = "with a value" if row[column].strip() else "without"
                    missing_vs_loss[measure][(state, "rows")] += 1
                    missing_vs_loss[measure][(state, "losses")] += loss

    # A (b): the company table, training side
    training = set(company_features)
    with_rows = {company for company in training if company in priced}
    print(f"A | company table, training side | companies {len(training)} | with a row in the price table {len(with_rows)}")
    for feature in ("home_economy", "kind", "industry_division", "tier"):
        compare("with a row in the price table against all training companies", feature, Counter(company_features[company][feature] for company in with_rows), Counter(company_features[company][feature] for company in training))
    for in_price, name in ((True, "with prices"), (False, "without prices")):
        assets = [value for company, (year, value) in assets_latest.items() if (company in priced) == in_price]
        print(f"A | fundamentals | companies {name} | company-years with a loss {share(loss_rows[(in_price, 'losses')], loss_rows[(in_price, 'rows')])} of {loss_rows[(in_price, 'rows')]}"
              f" | median of the latest total assets in dollars {statistics.median(assets):.4g} | median return on assets {statistics.median(roa_values[in_price]):.4g}")

    # B
    for item in ITEMS:
        print(f"B | {item} | training rows with a value {source_rows[item]} | calculated {source_calc[item]} ({share(source_calc[item], source_rows[item])}) | read from report text {source_text[item]} ({share(source_text[item], source_rows[item])})")
    print("B | profit methods | " + " | ".join(f"{method} {count}" for method, count in methods.most_common()))
    print("B | currency of the row | " + " | ".join(f"{currency} {count} ({share(count, sum(currencies.values()))})" for currency, count in currencies.most_common()))

    # C
    total = sum(year_end_month.values())
    print("C | month of the fiscal year end | " + " | ".join(f"{month} {share(count, total)}" for month, count in sorted(year_end_month.items())))
    print(f"C | training rows whose year of accrual is not the calendar year of the fiscal year end {accrual_differs} of {total} ({share(accrual_differs, total)}) | rows outside the years 2010 to 2025 {outside} ({share(outside, total)})")
    print(f"C | price table | first month {last_months.get('first')} | last month {last_months.get('last')} | " + " | ".join(f"last month with {column} {last_months[column]}" for column in sorted(last_months) if column.startswith(("P01_", "P02_")) and column.startswith("P02_")))

    # D
    print(f"D | training rows of 2010 to 2025 {rows_years} | equity at or below zero {equity_nonpositive} ({share(equity_nonpositive, rows_years)}) | of them with a return on equity {equity_nonpositive_with_roe}")
    print(f"D | return on assets | rows {len(roa_all)} | {quantiles(roa_all)} | beyond -1 or 1 {sum(abs(value) > 1 for value in roa_all)} ({share(sum(abs(value) > 1 for value in roa_all), len(roa_all))})")
    print(f"D | return on equity | rows {len(roe_all)} | {quantiles(roe_all)} | beyond -1 or 1 {sum(abs(value) > 1 for value in roe_all)} ({share(sum(abs(value) > 1 for value in roe_all), len(roe_all))}) | beyond -10 or 10 {sum(abs(value) > 10 for value in roe_all)}")
    print(f"D | equity against total assets | rows {len(eta_all)} | {quantiles(eta_all)} | below 0 {sum(value < 0 for value in eta_all)} | above 1 {sum(value > 1 for value in eta_all)}")

    # E
    lengths = Counter()
    last_year = Counter()
    for company, years in years_of_company.items():
        count = len(years)
        lengths["1 year" if count == 1 else "2 to 4 years" if count <= 4 else "5 to 9 years" if count <= 9 else "10 to 16 years"] += 1
        last_year["last year 2025" if max(years) == "2025" else "last year 2024" if max(years) == "2024" else "last year 2020 to 2023" if max(years) >= "2020" else "last year 2010 to 2019"] += 1
    print("E | training companies by years with a row in 2010 to 2025 | " + " | ".join(f"{key} {value}" for key, value in sorted(lengths.items())))
    print("E | training companies by their last year with a row | " + " | ".join(f"{key} {value}" for key, value in sorted(last_year.items())))

    # F
    for measure, counts in missing_vs_loss.items():
        print(f"F | {measure} | company-years with a loss: rows with a value {share(counts[('with a value', 'losses')], counts[('with a value', 'rows')])} of {counts[('with a value', 'rows')]} | rows without {share(counts[('without', 'losses')], counts[('without', 'rows')])} of {counts[('without', 'rows')]}")

    # G
    coverage = {row["company_number"]: row for row in csv.DictReader(open(COVERAGE, encoding="utf-8"), delimiter="\t")}
    left_out = list(csv.DictReader(open(LEFT_OUT, encoding="utf-8"), delimiter="\t"))
    covered = [row for row in coverage.values() if row["covered"] == "yes"]
    print(f"G | covered companies {len(covered)} | in the United States {share(sum(row['home_economy'] == 'US' for row in covered), len(covered))}")
    for rule, count in Counter(row["rule"].split(" ")[0] for row in left_out).most_common():
        members = [coverage[row["company_number"]] for row in left_out if row["rule"].split(" ")[0] == rule and row["company_number"] in coverage]
        print(f"G | left out under {rule} | companies {count} | with a row of the coverage table {len(members)} | in the United States {share(sum(row['home_economy'] == 'US' for row in members), len(members))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
