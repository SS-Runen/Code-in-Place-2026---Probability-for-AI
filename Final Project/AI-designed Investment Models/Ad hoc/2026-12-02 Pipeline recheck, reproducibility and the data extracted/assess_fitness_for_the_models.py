#!/usr/bin/env python3
"""Counts that bear on the fitness of the data for the plan of cells 36 to 42 of the student's notebook `W6 Alignment. Beyond PAI.ipynb` (several models of price changes over one month to
five years, fitted on the training side and scored by likelihood on the test side, with measures of companies and of their home economies as inputs).

Written by the AI (Claude Opus 5.5) on 2026-12-02 at the student's request of entry 501 ("Assess the fitness of the data for trying out multiple models as described in cells 36 to 42").
It reads the tables in force and writes nothing; it prints labels and counts only. It does not look at the size of any price change or measure, so that the student's guess before
looking stays possible. Test-side counts are totals only and must not steer a choice made on the training side (the student's rule of entry 144).

What it counts (each rule is the AI's):
  H  for each side and horizon (1, 3, 6, 12, 24, 36 and 60 months): the company-years of 2010 to 2025 of companies with prices whose month of filing has a price change of that horizon,
     with dividends (P02) and without (P01); and the companies that have at least one.
  M  for each side: the companies with prices by home economy (the United States or not) and by kind.
  B  training side: among the company-years that have a price change over 12 months from the month of filing, how many lack each measure of the rule "THEIR without the items a company
     may have none of" of `count_companies_with_all_their_measures.py` (beside this program).
  A  training side: the share of company-years with an operating lease liability, by year of accrual (a rule of accounting changed in 2019 in the United States and put operating leases
     on the balance sheet), and the number of companies whose rows stand in more than one currency.
Run from the variant folder:
  python -I -B "Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/assess_fitness_for_the_models.py"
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
HORIZONS = ["1m", "3m", "6m", "12m", "24m", "36m", "60m"]
RELAXED_COLUMNS = {
    "C01": ["C01_net_income"], "C02": ["C02_total_assets"], "C03": ["C03_equity"], "C04": ["C04_cash_from_operations"], "C07": ["C07_capital_expenditure"],
    "C10": ["C10_shares_balance_sheet", "C10_shares_cover_page", "C10_shares_weighted_average_basic", "C10_shares_weighted_average_diluted", "C10_shares_issued"],
    "C13": ["C13_free_cash_flow"], "C14": ["C14_return_on_assets"], "C15": ["C15_return_on_equity"], "C16": ["C16_equity_against_total_assets"], "H03": ["H03_total_liabilities"],
}


def share(part: int, whole: int) -> str:
    return f"{100 * part / whole:.1f}%" if whole else "n/a"


def main() -> int:
    filled = defaultdict(set)       # (company, column) -> months with a value
    sides_of = {}
    with gzip.open(TABLES / "month-end prices and price changes.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            sides_of[row["company_number"]] = row["side"]
            for horizon in HORIZONS:
                for family in ("P01", "P02"):
                    if row[f"{family}_{horizon}"].strip():
                        filled[(row["company_number"], f"{family}_{horizon}")].add(row["month"])
    economy_have = set()
    with open(TABLES / "economy measures.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["value"].strip():
                economy_have.add((row["measure"], row["economy"], row["period"][:4]))

    paired = Counter()
    paired_companies = defaultdict(set)
    company_years_priced = Counter()
    kinds = defaultdict(Counter)
    homes = defaultdict(Counter)
    blockers = Counter()
    blocker_rows = 0
    lease_rows, lease_years = Counter(), Counter()
    currencies = defaultdict(set)
    with open(TABLES / "company measures by fiscal year.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            company, side, year = row["company_number"], row["side"], row["year_of_accrual"]
            if side == "training":
                currencies[company].add(row["currency"])
            if year not in YEARS:
                continue
            if side == "training":
                lease_years[year] += 1
                lease_rows[year] += bool(row["C09_operating_lease_liability"].strip())
            if company not in sides_of:
                continue
            company_years_priced[side] += 1
            kinds[side][(company, row["kind"])] += 0
            homes[side][(company, "United States" if row["home_economy"] == "US" else "other economies")] += 0
            filed = row["date_filed"][:7]
            for horizon in HORIZONS:
                for family in ("P01", "P02"):
                    if filed in filled[(company, f"{family}_{horizon}")]:
                        paired[(side, family, horizon)] += 1
                        paired_companies[(side, family, horizon)].add(company)
            if side == "training" and filed in filled[(company, "P02_12m")]:
                blocker_rows += 1
                for measure, columns in RELAXED_COLUMNS.items():
                    blockers[measure] += not any(row[column].strip() for column in columns)
                if row["kind"] not in ("banks and lenders", "insurers"):
                    blockers["current liabilities (C17 or C19)"] += not (row["C17_current_liabilities"].strip() or row["C19_current_liabilities_from_the_lines_of_the_balance_sheet"].strip())
                    blockers["C18"] += not row["C18_noncurrent_liabilities"].strip()
                elif row["kind"] == "banks and lenders":
                    for measure, column in (("B01", "B01_efficiency_ratio"), ("B02", "B02_net_interest_income_against_total_assets"), ("B03", "B03_deposits_against_total_assets"),
                                            ("B04", "B04_liabilities_due_on_demand_or_within_a_year_approximated"), ("B05", "B05_liabilities_due_after_a_year_approximated_as_total_less_b04")):
                        blockers[measure + " (banks)"] += not row[column].strip()
                else:
                    blockers["I01 (insurers)"] += not row["I01_claims_against_premiums"].strip()
                needed = ["E01", "E02", "E05"] + (["E03", "E06", "E07"] if row["home_economy"] == "US" else ["E04"])
                for measure in needed:
                    blockers[measure] += (measure, row["home_economy"], year) not in economy_have

    for side in ("training", "test"):
        print(f"H | {side} | company-years of 2010 to 2025 of companies with prices {company_years_priced[side]}")
        for family in ("P02", "P01"):
            print(f"H | {side} | {family} from the month of filing | " + " | ".join(f"{horizon}: {paired[(side, family, horizon)]} company-years of {len(paired_companies[(side, family, horizon)])} companies" for horizon in HORIZONS))
        companies_kind = Counter(kind for (_company, kind) in kinds[side])
        companies_home = Counter(home for (_company, home) in homes[side])
        total = sum(companies_home.values())
        print(f"M | {side} | companies with prices and a company-year of 2010 to 2025 {total} | " + " | ".join(f"{key} {value} ({share(value, total)})" for key, value in sorted(companies_home.items())))
        print(f"M | {side} | by kind | " + " | ".join(f"{key} {value} ({share(value, total)})" for key, value in sorted(companies_kind.items())))
    print(f"B | training | company-years with a price change over 12 months from the month of filing {blocker_rows} | lacking each measure: " + " | ".join(f"{key} {value} ({share(value, blocker_rows)})" for key, value in blockers.most_common()))
    print("A | training | company-years with an operating lease liability, by year | " + " | ".join(f"{year} {share(lease_rows[year], lease_years[year])}" for year in sorted(lease_years)))
    print(f"A | training | companies whose rows stand in more than one currency {sum(1 for values in currencies.values() if len(values) > 1)} of {len(currencies)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
