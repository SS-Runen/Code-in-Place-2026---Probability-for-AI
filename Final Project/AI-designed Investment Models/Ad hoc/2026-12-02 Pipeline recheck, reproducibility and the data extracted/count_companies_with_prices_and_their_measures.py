#!/usr/bin/env python3
"""Counts the companies of the test side and of the training side that have prices and every measure that applies to them, in every year of their life within 2010 to 2025.

Written by the AI (Claude Opus 5.5) on 2026-12-02 at the student's message of 09:44:05 (decision record, entry 502). The student's words: "It is absolutely necessary for a company to
have a share price for analysis to proceed." "it is acceptable for a bank or financial services company to have none of the measures that are not applicable to them due to different
accounting rules and business filings for financial business. A similar rule applies to non-financial businesses: they do not need the measures specific to financial businesses to be
considered complete." "Cover the period from 2010 to 2025, and make exceptions for companies that failed or were created within the time window."
It reads the tables in force and writes nothing; it prints labels and counts only. The test-side counts are given because the student asked; by the student's rule of entry 144 they
must not steer a choice made on the training side.

The rules (the AI's reading of the student's words; each can be changed in one place below):
  PRICES      a company has prices when the price table holds a row (a month-end share price) for it.
  FINANCIAL   the kinds banks and lenders (industry codes 60 and 61), insurers (63 and 64) and other finance (62 and 65 to 67, among them real estate, trusts and blank-check companies).
  APPLICABLE  every company: C01 net income, C02 total assets, C03 equity, C04 cash from operations, C07 capital expenditure, C10 number of shares, C13 free cash flow, C14 return on
              assets, C15 return on equity, C16 equity against total assets, H03 total liabilities;
              non-financial companies (all other companies, and those without an industry code) also current liabilities (C17, or C19 where the report tags no current total) and C18;
              banks and lenders also B01 to B05; insurers also I01; other finance nothing more. Financial companies need neither C17, C18 nor C19: their balance sheets have no current
              section. Non-financial companies need none of B01 to B05 and I01.
              Not required: C05 share pay, C06 buybacks, C08 purchase obligations, C09 lease liabilities, because a company may have none of them and the tables cannot tell "none" from
              "not found" (the student left open whether such a cell is read as zero, `Banks and insurers.md`, sections 5 and 6).
              Economy: E01, E02, E05 and E08 for every company; E03, E06 and E07 for U.S. companies; E04 for the others.
              A value counts when its cell is filled. A total of liabilities that the item table marks as doubtful (option D of 2026-12-01, 85 values) does not count.
  LIFE        a company's years are those from its first to its last year of accrual with a row in the company table within 2010 to 2025, so a company created or failed inside the
              window is judged on the years it existed in the tables. A year of its life without a row is a gap and makes the company incomplete. A year counts as complete when at
              least one of its rows has every applicable measure (a year may hold a short transition period besides the fiscal year).
  Variants, one change each: V1 also C05, C06, C08 and C09; V2 without E04; V3 also a month-end price in every year of the company's life; V4 banks without B04 and B05 (approximations);
  V5 a doubtful total of liabilities counts.
Run from the variant folder:
  python -I -B "Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/count_companies_with_prices_and_their_measures.py"
"""
from __future__ import annotations

import csv
import gzip
import sys
from collections import Counter, defaultdict
from pathlib import Path

VARIANT = Path(__file__).resolve().parents[2]
TABLES = VARIANT / "Processed data" / "Tables of measures"
YEARS = [str(year) for year in range(2010, 2026)]
FINANCIAL = ("banks and lenders", "insurers", "other finance")
COLUMNS = {
    "C01": ["C01_net_income"], "C02": ["C02_total_assets"], "C03": ["C03_equity"], "C04": ["C04_cash_from_operations"], "C05": ["C05_share_pay"], "C06": ["C06_buybacks"],
    "C07": ["C07_capital_expenditure"], "C08": ["C08_purchase_obligations_total"],
    "C09": ["C09_operating_lease_liability", "C09_lease_liabilities_international", "C09_finance_lease_liability", "C09_future_minimum_operating_lease_payments"],
    "C10": ["C10_shares_balance_sheet", "C10_shares_cover_page", "C10_shares_weighted_average_basic", "C10_shares_weighted_average_diluted", "C10_shares_issued"],
    "C13": ["C13_free_cash_flow"], "C14": ["C14_return_on_assets"], "C15": ["C15_return_on_equity"], "C16": ["C16_equity_against_total_assets"],
    "C17": ["C17_current_liabilities"], "C18": ["C18_noncurrent_liabilities"], "C19": ["C19_current_liabilities_from_the_lines_of_the_balance_sheet"], "H03": ["H03_total_liabilities"],
    "B01": ["B01_efficiency_ratio"], "B02": ["B02_net_interest_income_against_total_assets"], "B03": ["B03_deposits_against_total_assets"],
    "B04": ["B04_liabilities_due_on_demand_or_within_a_year_approximated"], "B05": ["B05_liabilities_due_after_a_year_approximated_as_total_less_b04"], "I01": ["I01_claims_against_premiums"],
}
VARIANTS = ["main", "V1 also C05, C06, C08, C09", "V2 without E04", "V3 also a price in every year of its life", "V4 banks without B04 and B05", "V5 a doubtful total of liabilities counts"]


def applicable(kind: str, home: str, variant: str) -> tuple[list[str], list[str]]:
    """(company measures, economy measures) that apply to a company of a kind and home economy under a variant. 'CL' stands for C17 or C19. Pure."""
    company = ["C01", "C02", "C03", "C04", "C07", "C10", "C13", "C14", "C15", "C16", "H03"]
    if variant.startswith("V1"):
        company += ["C05", "C06", "C08", "C09"]
    if kind == "banks and lenders":
        company += ["B01", "B02", "B03"] + ([] if variant.startswith("V4") else ["B04", "B05"])
    elif kind == "insurers":
        company += ["I01"]
    elif kind not in FINANCIAL:
        company += ["CL", "C18"]
    economy = ["E01", "E02", "E05", "E08"] + (["E03", "E06", "E07"] if home == "US" else ([] if variant.startswith("V2") else ["E04"]))
    return company, economy


def main() -> int:
    economy_have = set()
    with open(TABLES / "economy measures.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["value"].strip():
                economy_have.add((row["measure"], row["economy"], row["period"][:4]))
    price_years = defaultdict(set)
    with gzip.open(TABLES / "month-end prices and price changes.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            price_years[row["company_number"]].add(row["month"][:4])
    doubtful = set()
    with gzip.open(VARIANT / "Processed data" / "Company item values" / "item values by company and fiscal year.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if "doubt" in row["note"].lower():
                doubtful.add((row["company_number"], row["fiscal_year_end"], row["item"]))
    covered = Counter()
    with open(VARIANT / "Processed data" / "Collection coverage" / "companies.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["covered"] == "yes":
                covered[row["side"]] += 1

    rows_of = defaultdict(list)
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
            h03_doubtful = (company, row["fiscal_year_end"], "H03") in doubtful
            economy = {measure for measure in ("E01", "E02", "E03", "E04", "E05", "E06", "E07") if (measure, row["home_economy"], row["year_of_accrual"]) in economy_have} | {"E08"}
            rows_of[company].append((row["year_of_accrual"], have, economy, h03_doubtful))

    counts = defaultdict(Counter)
    lengths = defaultdict(Counter)
    edges = defaultdict(Counter)
    first_missing = defaultdict(Counter)
    complete_years = defaultdict(Counter)
    for company, rows in rows_of.items():
        side, kind, home = about[company]
        counts[side]["companies with a row of 2010 to 2025"] += 1
        if company not in price_years:
            continue
        counts[side]["of them with prices"] += 1
        financial = "financial" if kind in FINANCIAL else "non-financial"
        counts[side][f"of them with prices, {financial}"] += 1
        years_present = sorted({year for year, _have, _economy, _doubt in rows})
        life = [str(year) for year in range(int(years_present[0]), int(years_present[-1]) + 1)]
        gaps = [year for year in life if year not in years_present]
        for variant in VARIANTS:
            wanted_company, wanted_economy = applicable(kind, home, variant)

            def row_complete(have: set, economy: set, h03_doubtful: bool) -> bool:
                if h03_doubtful and not variant.startswith("V5"):
                    have = have - {"H03"}
                return all(measure in have for measure in wanted_company) and all(measure in economy for measure in wanted_economy)

            complete = {year for year, have, economy, doubt in rows if row_complete(have, economy, doubt)}
            ok = not gaps and all(year in complete for year in life)
            if variant.startswith("V3"):
                ok = ok and all(year in price_years[company] for year in life)
            counts[side][f"{variant} | companies with prices and every applicable measure in every year of their life"] += ok
            counts[side][f"{variant} | of them financial"] += ok and financial == "financial"
            if variant == "main":
                complete_years[side]["complete years of companies with prices"] += len(complete)
                complete_years[side]["complete years of companies with prices that have a price that year"] += sum(1 for year in complete if year in price_years[company])
                complete_years[side]["years of life of companies with prices"] += len(life)
                if ok:
                    span = len(life)
                    lengths[side]["1 year" if span == 1 else "2 to 4 years" if span <= 4 else "5 to 9 years" if span <= 9 else "10 to 16 years"] += 1
                    edges[side][("first year 2010" if life[0] == "2010" else "first year after 2010") + ", " + ("last year 2025" if life[-1] == "2025" else "last year before 2025")] += 1
                else:
                    if gaps:
                        first_missing[side]["a year of its life without a row"] += 1
                    else:
                        lacking = Counter()
                        for year in life:
                            year_rows = [(have, economy, doubt) for y, have, economy, doubt in rows if y == year]
                            if any(row_complete(have, economy, doubt) for have, economy, doubt in year_rows):
                                continue
                            have, economy, doubt = year_rows[0]
                            have = have - ({"H03"} if doubt else set())
                            for measure in wanted_company + wanted_economy:
                                if measure not in have and measure not in economy:
                                    lacking[measure] += 1
                        for measure in lacking:
                            first_missing[side][measure + " missing in some year"] += 1

    for side in ("test", "training"):
        print(f"{side} | covered companies {covered[side]}")
        for key, value in counts[side].items():
            print(f"{side} | {key} | {value}")
        for key, value in complete_years[side].items():
            print(f"{side} | {key} | {value}")
        print(f"{side} | main, complete companies by the years of their life | " + " | ".join(f"{key} {value}" for key, value in sorted(lengths[side].items())))
        print(f"{side} | main, complete companies by the ends of their life | " + " | ".join(f"{key} {value}" for key, value in sorted(edges[side].items())))
        print(f"{side} | main, companies with prices that are not complete, by what they lack (a company may lack several) | " + " | ".join(f"{key} {value}" for key, value in first_missing[side].most_common(14)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
