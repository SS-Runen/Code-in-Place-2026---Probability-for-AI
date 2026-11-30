#!/usr/bin/env python3
"""Counts of the tables in force and of the tables they superseded on 2026-11-30, read from the tables themselves. Written by the AI (Claude Fable 5.2) on 2026-11-30 (decision record, entry 461). A one-off; it writes nothing.
Run from the variant folder:  python -I -B "<this file>"        Output: labels and data only."""
import csv
import gzip
import sys
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
P = PROJECT / "Processed data"
BEFORE = {"profit": P / "Company profit, run of 2026-11-25 20.06 (superseded 2026-11-30, the method was chosen before the report and no period was written)" / "profit by company and year.tsv",
          "items": P / "Company item values, run of 2026-11-30 21.03 for 16,012 companies (superseded 2026-11-30, each item was read from the report filed first for its tag)" / "item values by company and fiscal year.tsv.gz",
          "companies": P / "Tables of measures, company tables of the build of 2026-11-30 21.03 for 16,012 companies (superseded 2026-11-30, a row's values came from several reports and no period was written)" / "company measures by fiscal year.tsv",
          "prices": P / "Tables of measures, price tables of the build of 2026-11-30 21.03 (superseded 2026-11-30, six more companies left out at the student's order of 21.42)" / "month-end prices and price changes.tsv.gz",
          "coverage": P / "Collection coverage, of 16,012 companies as built 2026-11-30 20.58 (superseded 2026-11-30, six more companies left out at the student's order of 21.42)" / "companies.tsv"}
NOW = {"profit": P / "Company profit" / "profit by company and year.tsv", "items": P / "Company item values" / "item values by company and fiscal year.tsv.gz", "companies": P / "Tables of measures" / "company measures by fiscal year.tsv",
       "prices": P / "Tables of measures" / "month-end prices and price changes.tsv.gz", "coverage": P / "Collection coverage" / "companies.tsv"}


def table(path: Path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle, delimiter="\t")


def main() -> int:
    for when, tables in (("before", BEFORE), ("now", NOW)):
        covered = {row["company_number"] for row in table(tables["coverage"]) if row["covered"] == "yes"}
        print(f"{when} | coverage | covered companies {len(covered)} | home economies of covered companies {len({row['home_economy'] for row in table(tables['coverage']) if row['covered'] == 'yes'})}")
        rows = companies = 0
        seen, of_covered, units = set(), 0, Counter()
        for row in table(tables["profit"]):
            rows += 1
            seen.add(row["company_number"])
            of_covered += row["company_number"] in covered
        print(f"{when} | profit table | fiscal years {rows} | companies {len(seen)} | fiscal years of covered companies {of_covered}")
        rows, seen, ends = 0, set(), set()
        for row in table(tables["items"]):
            rows += 1
            seen.add(row["company_number"])
            ends.add((row["company_number"], row["fiscal_year_end"]))
        print(f"{when} | table of item values | values {rows} | companies {len(seen)} | fiscal year ends {len(ends)}")
        rows, seen, filled = 0, set(), Counter()
        for row in table(tables["companies"]):
            rows += 1
            seen.add(row["company_number"])
            for column in ("C01_net_income", "C02_total_assets", "C03_equity", "C14_return_on_assets", "C15_return_on_equity", "C16_equity_against_total_assets"):
                filled[column] += row[column] != ""
        print(f"{when} | company table by fiscal year | rows {rows} | companies {len(seen)} | " + " | ".join(f"{column} {count}" for column, count in filled.items()))
        rows, seen, pairs = 0, set(), set()
        for row in table(tables["prices"]):
            rows += 1
            seen.add(row["company_number"])
            pairs.add((row["company_number"], row["symbol"]))
        print(f"{when} | price table | months {rows} | companies {len(seen)} | pairs of company and symbol {len(pairs)}")
    listed = list(table(PROJECT / "Companies left out of the collection.tsv"))
    print(f"now | list of companies left out | companies {len(listed)} | by rule {dict(sorted(Counter(row['rule'][:2] for row in listed).items()))} | by the time they were found {dict(sorted(Counter(row['found_on'] for row in listed).items()))}")
    with open(PROJECT / "Data splits" / "master" / "units.csv", encoding="utf-8", newline="") as handle:
        units = list(csv.DictReader(handle))
    with open(PROJECT / "Data splits" / "master" / "units taken out.csv", encoding="utf-8", newline="") as handle:
        taken = list(csv.DictReader(handle))
    print(f"now | master split | units in force {len(units)} | of them on the test side {sum(row['side'] == 'test' for row in units)} | units taken out {len(taken)} | of them on the test side {sum(row['side_as_drawn'] == 'test' for row in taken)} | as drawn {len(units) + len(taken)} | on the test side as drawn {sum(row['side'] == 'test' for row in units) + sum(row['side_as_drawn'] == 'test' for row in taken)}")
    outcomes = Counter()
    for row in table(P / "Company item values" / "fiscal years corrected or left out.tsv"):
        outcomes[row["outcome"].split(":")[0]] += 1
        for name in row["contradictions"].split("; "):
            outcomes[f"{row['outcome'].split(':')[0]} | {name}"] += 1
    print(f"now | fiscal years corrected or left out | {dict(sorted(outcomes.items()))} | companies with a fiscal year left out {len({row['company_number'] for row in table(P / 'Company item values' / 'fiscal years corrected or left out.tsv') if row['outcome'].startswith('left out')})}")
    aside = list(table(P / "Company item values" / "values in another unit than the row's currency.tsv"))
    print(f"now | values set aside | values {len(aside)} | companies {len({row['company_number'] for row in aside})} | by unit {dict(Counter(row['unit'] for row in aside).most_common(6))}")
    periods = Counter()
    for row in table(NOW["profit"]):
        periods["fiscal years"] += 1
        periods["with a fiscal year before"] += row["fiscal_year_before"] != ""
        periods["that begin on the day after the fiscal year before ends"] += row["days_between_the_fiscal_year_before_and_this_period"] == "0"
        periods["that share days with another listed period"] += row["days_shared_with_another_period"] != "0"
        periods["that share 300 days or more"] += int(row["days_shared_with_another_period"]) >= 300
        periods["whose year of accrual is not the calendar year of the fiscal year end"] += row["year_of_accrual"] != row["fiscal_year_end"][:4]
    print(f"now | periods of the profit table | {dict(periods)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
