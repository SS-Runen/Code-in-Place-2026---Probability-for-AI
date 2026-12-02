#!/usr/bin/env python3
"""Counts the companies that have all the measures in use, and all the measures that apply to them, on the test side (the student's question) and on the training side.

Written by the AI (Claude Opus 5.5) on 2026-12-02 at the student's questions of entry 501 ("How many companies in the test set have all the measures computed? How many companies in
the test set have all their measures computed?"). It reads the tables in force and writes nothing; it prints labels and counts only, and no value of a measure or of a price.
The test-side counts are given because the student asked for them; by the student's rule of entry 144 they must not steer any choice made on the training side.

The rules (each is the AI's, stated so that the student can change it):
  ALL       the 34 measures in use of `Measures register.tsv`: C01 to C10, C13 to C19, H03, B01 to B05, I01, E01 to E08, P01, P02.
  THEIR     the measures that apply to a company:
              company measures, every kind: C01 to C10, C13 to C16, H03;
                banks and lenders also B01 to B05 (their balance sheets have no current section, so C17 and C18 do not apply; B04 and B05 approximate them);
                insurers also I01 (C17 and C18 do not apply, for the same reason);
                every other kind also C18 and current liabilities, as C17 or, where the report tags no current total, as C19;
              economy measures: E01, E02, E05 and E08 for every company; E03, E06 and E07 (measures of the United States) for U.S. companies; E04 for the others;
              prices: P01 and P02.
  THEIR, without the items a company may have none of: as THEIR, without C05 share pay, C06 buybacks, C08 purchase obligations and C09 lease liabilities (an empty cell of these may
              be a true "none", which the tables cannot tell from "not found"), and with P02 only (P01 needs a split factor that one provider never gives).
  The levels, over the company-years of 2010 to 2025 (years of accrual):
    L1  each measure is present in at least one company-year (an economy measure: in the home economy in at least one of the company's years; a price measure: in at least one month).
    L2  at least one company-year has all the company and economy measures, and the price table has, for that company, the month in which that company-year's report was filed with
        a price change over 12 months (P02_12m; under THEIR also P01_12m).
    L3  every company-year has them, as in L2.
  Also given: the same counts without the price measures, since prices exist for few companies.
  Companies read from report text (a table of their own, with a few measures only) are counted among the covered companies; they cannot meet ALL or THEIR, because that table holds
  no C05 to C10 or C17 to C19 as measures (only as read) and they have no rows in the company table.
Run from the variant folder:
  python -I -B "Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/count_companies_with_all_their_measures.py"
"""
from __future__ import annotations

import csv
import gzip
import sys
from collections import Counter, defaultdict
from pathlib import Path

VARIANT = Path(__file__).resolve().parents[2]
TABLES = VARIANT / "Processed data" / "Tables of measures"
YEARS = {str(year) for year in range(2010, 2026)}
COLUMNS = {
    "C01": ["C01_net_income"], "C02": ["C02_total_assets"], "C03": ["C03_equity"], "C04": ["C04_cash_from_operations"], "C05": ["C05_share_pay"], "C06": ["C06_buybacks"],
    "C07": ["C07_capital_expenditure"], "C08": ["C08_purchase_obligations_total"],
    "C09": ["C09_operating_lease_liability", "C09_lease_liabilities_international", "C09_finance_lease_liability", "C09_future_minimum_operating_lease_payments"],
    "C10": ["C10_shares_balance_sheet", "C10_shares_cover_page", "C10_shares_weighted_average_basic", "C10_shares_weighted_average_diluted", "C10_shares_issued"],
    "C13": ["C13_free_cash_flow"], "C14": ["C14_return_on_assets"], "C15": ["C15_return_on_equity"], "C16": ["C16_equity_against_total_assets"],
    "C17": ["C17_current_liabilities"], "C18": ["C18_noncurrent_liabilities"], "C19": ["C19_current_liabilities_from_the_lines_of_the_balance_sheet"],
    "H03": ["H03_total_liabilities"], "B01": ["B01_efficiency_ratio"], "B02": ["B02_net_interest_income_against_total_assets"], "B03": ["B03_deposits_against_total_assets"],
    "B04": ["B04_liabilities_due_on_demand_or_within_a_year_approximated"], "B05": ["B05_liabilities_due_after_a_year_approximated_as_total_less_b04"], "I01": ["I01_claims_against_premiums"],
}
ALL_COMPANY = list(COLUMNS)
ALL_ECONOMY = ["E01", "E02", "E03", "E04", "E05", "E06", "E07", "E08"]
MAY_BE_NONE = {"C05", "C06", "C08", "C09"}


def company_measures(kind: str, relaxed: bool) -> list[str]:
    """The company measures that apply to a company of a kind (THEIR). 'CL' stands for current liabilities as C17 or C19. Pure."""
    base = ["C01", "C02", "C03", "C04", "C05", "C06", "C07", "C08", "C09", "C10", "C13", "C14", "C15", "C16", "H03"]
    if kind == "banks and lenders":
        extra = ["B01", "B02", "B03", "B04", "B05"]
    elif kind == "insurers":
        extra = ["I01"]
    else:
        extra = ["CL", "C18"]
    return [measure for measure in base if not (relaxed and measure in MAY_BE_NONE)] + extra


def economy_measures(home: str) -> list[str]:
    return ["E01", "E02", "E05", "E08"] + (["E03", "E06", "E07"] if home == "US" else ["E04"])


def main() -> int:
    economy_have = set()
    with open(TABLES / "economy measures.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["value"].strip() and row["measure"] in ALL_ECONOMY:
                economy_have.add((row["measure"], row["economy"], row["period"][:4]))
    p01_months, p02_months, any_p01, any_p02 = defaultdict(set), defaultdict(set), set(), set()
    with gzip.open(TABLES / "month-end prices and price changes.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        p01_columns = [column for column in reader.fieldnames if column.startswith("P01_")]
        p02_columns = [column for column in reader.fieldnames if column.startswith("P02_")]
        for row in reader:
            company = row["company_number"]
            if any(row[column].strip() for column in p01_columns):
                any_p01.add(company)
            if any(row[column].strip() for column in p02_columns):
                any_p02.add(company)
            if row["P01_12m"].strip():
                p01_months[company].add(row["month"])
            if row["P02_12m"].strip():
                p02_months[company].add(row["month"])

    covered_by_side = Counter()
    with open(VARIANT / "Processed data" / "Collection coverage" / "companies.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["covered"] == "yes":
                covered_by_side[row["side"]] += 1
    text_companies = Counter()
    seen_text = set()
    with open(TABLES / "company measures from report text.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["company_number"] not in seen_text:
                seen_text.add(row["company_number"])
                text_companies[row["side"]] += 1

    years = defaultdict(list)          # company -> [(year, date_filed, set of company measures present, set of economy measures present)]
    about = {}
    with open(TABLES / "company measures by fiscal year.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["year_of_accrual"] not in YEARS:
                continue
            company = row["company_number"]
            about[company] = (row["side"], row["kind"], row["home_economy"])
            have = {measure for measure, columns in COLUMNS.items() if any(row[column].strip() for column in columns)}
            if "C17" in have or "C19" in have:
                have.add("CL")
            economy = {measure for measure in ALL_ECONOMY if measure == "E08" or (measure, row["home_economy"], row["year_of_accrual"]) in economy_have}
            years[company].append((row["year_of_accrual"], row["date_filed"][:7], have, economy))

    results = defaultdict(Counter)
    most = Counter()
    for company, rows in years.items():
        side, kind, home = about[company]
        results[side]["companies of the company table with a company-year of 2010 to 2025"] += 1
        # ALL, at level L1: every one of the 34 in some company-year (prices: in some month)
        everywhere = set().union(*(have for _year, _filed, have, _economy in rows)) | set().union(*(economy for _year, _filed, _have, economy in rows))
        everywhere |= {"P01"} if company in any_p01 else set()
        everywhere |= {"P02"} if company in any_p02 else set()
        count_all = sum(measure in everywhere for measure in ALL_COMPANY) + sum(measure in everywhere for measure in ALL_ECONOMY) + ("P01" in everywhere) + ("P02" in everywhere)
        most[side] = max(most[side], count_all)
        results[side]["ALL | L1 every one of the 34 measures in some company-year"] += count_all == len(ALL_COMPANY) + len(ALL_ECONOMY) + 2
        for relaxed, name in ((False, "THEIR"), (True, "THEIR without the items a company may have none of")):
            wanted_company = company_measures(kind, relaxed)
            wanted_economy = economy_measures(home)
            prices = ["P02"] if relaxed else ["P01", "P02"]

            def year_complete(have: set, economy: set) -> bool:
                return all(measure in have for measure in wanted_company) and all(measure in economy for measure in wanted_economy)

            def priced(filed: str) -> bool:
                return filed in p02_months[company] and (relaxed or filed in p01_months[company])

            l1 = all(any(measure in have for _year, _filed, have, _economy in rows) for measure in wanted_company) and all(any(measure in economy for _year, _filed, _have, economy in rows) for measure in wanted_economy)
            l1_prices = l1 and company in any_p02 and (relaxed or company in any_p01)
            complete_years = [filed for _year, filed, have, economy in rows if year_complete(have, economy)]
            results[side][f"{name} | L1 each measure in some company-year | without prices"] += l1
            results[side][f"{name} | L1 each measure in some company-year | with prices"] += l1_prices
            results[side][f"{name} | L2 one complete company-year | without prices"] += bool(complete_years)
            results[side][f"{name} | L2 one complete company-year | with a price change over 12 months from the month of filing"] += any(priced(filed) for filed in complete_years)
            results[side][f"{name} | L3 every company-year complete | without prices"] += len(complete_years) == len(rows)
            results[side][f"{name} | L3 every company-year complete | with prices"] += len(complete_years) == len(rows) and all(priced(filed) for _year, filed, _have, _economy in rows)
            results[side][f"{name} | company-years complete without prices"] += len(complete_years)
            results[side][f"{name} | company-years complete with a price change over 12 months"] += sum(priced(filed) for filed in complete_years)
        results[side]["company-years of 2010 to 2025"] += len(rows)
        results[side]["companies with a price change in some month"] += company in any_p02

    for side in ("test", "training"):
        print(f"{side} | covered companies {covered_by_side[side]} | of them read from report text (own table, no row of the company table) {text_companies[side]}")
        for key, value in results[side].items():
            print(f"{side} | {key} | {value}")
        print(f"{side} | the most measures in use that one company has in some company-year | {most[side]} of {len(ALL_COMPANY) + len(ALL_ECONOMY) + 2}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
