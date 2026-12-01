#!/usr/bin/env python3
"""The tables in force after the changes of 2026-12-01 beside the tables of 2026-11-30 22:48, counted from the tables themselves (one-off count; written by the AI, Claude Fable 5.2, on 2026-12-01; decision record, entry 465).

Printed: the list of companies left out by rule; the covered companies and home economies; the units of the master split; the profit table; the item table (values, fiscal year ends, companies, values read from another
filing by the kind of filing, outcomes of stage 6); the company table by fiscal year before and now, for the companies that are in both: rows, rows only before, rows only now, and for each level and each built measure
the cells with a value before and now, the cells that got a value, lost a value or changed their value; the table from report text; the price table. The table of before is read from the folder in which it was kept.
It writes nothing. Bounds: the two company tables are read row by row; of the table of before only the cells of the columns compared are held (about 130,000 rows).
Run from the variant folder:  python -I -B "<this file>"      Output: labels and data only.
"""
from __future__ import annotations

import csv
import gzip
import json
import sys
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
PROCESSED = PROJECT / "Processed data"
BEFORE = PROCESSED / "Tables of measures, company tables of the build of 2026-11-30 22.48 for 16,006 companies (superseded 2026-12-01, no item was read from another filing, no equity was corrected from the report's own balance sheet, and 128 more companies were left out)"
NOW = PROCESSED / "Tables of measures"
ITEMS = PROCESSED / "Company item values"
COLUMNS = ("C01_net_income", "C02_total_assets", "C03_equity", "C03_equity_of_the_owners", "C04_cash_from_operations", "C05_share_pay", "C06_buybacks", "C07_capital_expenditure", "C11_revenue", "C12_physical_assets",
           "C13_free_cash_flow", "C14_return_on_assets", "C15_return_on_equity", "C16_equity_against_total_assets", "B01_efficiency_ratio", "B02_net_interest_income_against_total_assets", "B03_deposits_against_total_assets",
           "I01_claims_against_premiums")
MAX_ROWS = 5_000_000


def table(path: Path, delimiter: str = "\t"):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle, delimiter=delimiter)):
            if number >= MAX_ROWS:
                raise ValueError(f"{path.name} has more rows than MAX_ROWS")
            yield row


def main() -> int:
    listed = Counter(row["rule"][:2] for row in table(PROJECT / "Companies left out of the collection.tsv"))
    print(f"list of companies left out | rows {sum(listed.values())} | by rule {dict(sorted(listed.items()))}")
    coverage = [row for row in table(PROCESSED / "Collection coverage" / "companies.tsv") if row["covered"] == "yes"]
    print(f"coverage | covered companies {len(coverage)} | home economies with a covered company {len({row['home_economy'] for row in coverage})} | on the training side {sum(1 for row in coverage if row['side'] == 'training')} | on the test side {sum(1 for row in coverage if row['side'] == 'test')}")
    units = list(table(PROJECT / "Data splits" / "master" / "units.csv", ","))
    taken = list(table(PROJECT / "Data splits" / "master" / "units taken out.csv", ","))
    print(f"master split | units in force {len(units)} | of them on the test side {sum(1 for row in units if row['side'] == 'test')} | units taken out {len(taken)} | of them on the training side {sum(1 for row in taken if row['side_as_drawn'] == 'training')} | on the test side {sum(1 for row in taken if row['side_as_drawn'] == 'test')}")
    print(f"list of companies | rows {sum(1 for _row in table(PROCESSED / 'Company list' / 'companies.tsv'))}")
    profit_rows, profit_companies = 0, set()
    for row in table(PROCESSED / "Company profit" / "profit by company and year.tsv"):
        profit_rows += 1
        profit_companies.add(row["company_number"])
    print(f"profit table | fiscal years {profit_rows} | companies {len(profit_companies)}")
    values, ends, companies, elsewhere, forms = 0, set(), set(), Counter(), Counter()
    for row in table(ITEMS / "item values by company and fiscal year.tsv.gz"):
        values += 1
        ends.add((row["company_number"], row["fiscal_year_end"]))
        companies.add(row["company_number"])
        if "read from another annual report that states the same values" in row["note"]:
            elsewhere["another annual report"] += 1
            forms[row["form"]] += 1
        elif "read from a filing of another form that states the same values" in row["note"]:
            elsewhere["a filing of another form"] += 1
            forms[row["form"]] += 1
    print(f"item table | values {values} | fiscal year ends {len(ends)} | companies {len(companies)} | values read from another annual report {elsewhere['another annual report']} | values read from a filing of another form {elsewhere['a filing of another form']} | "
          f"values read from another filing in all {sum(elsewhere.values())} | percent of all values {sum(elsewhere.values()) / values * 100:.2f}")
    print(f"item table | values read from another filing, by the form of that filing | {dict(forms.most_common(8))}")
    outcomes = Counter(row["outcome"].split(":")[0] + ": " + row["outcome"].split(": ", 1)[1][:60] for row in table(ITEMS / "fiscal years corrected or left out.tsv"))
    for label, count in sorted(outcomes.items()):
        print(f"item table | outcomes of stage 6 | {label} | fiscal year ends {count}")
    set_aside_table = ITEMS / "values in another unit than the row's currency.tsv"
    print(f"item table | values set aside in another unit than the row's currency {sum(1 for _row in table(set_aside_table))}")
    now_companies = {row["company_number"] for row in coverage}
    before: dict[tuple[str, str], tuple] = {}
    before_rows = before_companies = 0
    seen = set()
    for row in table(BEFORE / "company measures by fiscal year.tsv"):
        before_rows += 1
        if row["company_number"] not in seen:
            seen.add(row["company_number"])
            before_companies += 1
        if row["company_number"] in now_companies:
            before[(row["company_number"], row["fiscal_year_end"])] = tuple(row[column] for column in COLUMNS) + (row["B01_amortization_of_intangibles_taken_out"], row["B_net_interest_income_how"], row["B_net_interest_income"])
    filled_before, filled_now, gained, lost, changed = Counter(), Counter(), Counter(), Counter(), Counter()
    levels = COLUMNS[:10]
    reasons = Counter()
    rows_with_a_level_lost_or_changed = set()
    equity_corrected_now = {(row["company_number"], row["fiscal_year_end"]) for row in table(ITEMS / "fiscal years corrected or left out.tsv") if row["outcome"].startswith("corrected: the equity")}
    items_before = PROCESSED / "Company item values, run of 2026-11-30 22.27 for 16,006 companies (superseded 2026-12-01, no item was read from another filing and no equity was corrected from the report's own balance sheet)"
    corrected_before = {(row["company_number"], row["fiscal_year_end"]) for row in table(items_before / "fiscal years corrected or left out.tsv") if row["outcome"].startswith("corrected")}
    left_out_before = {(row["company_number"], row["fiscal_year_end"]) for row in table(items_before / "fiscal years corrected or left out.tsv") if row["outcome"].startswith("left out")}
    only_now_keys = set()
    now_rows, only_now, now_table_companies, with_elsewhere = 0, 0, set(), 0
    matched = set()
    for row in table(NOW / "company measures by fiscal year.tsv"):
        now_rows += 1
        now_table_companies.add(row["company_number"])
        with_elsewhere += "read from another filing that states the same values" in row["notes"]
        key = (row["company_number"], row["fiscal_year_end"])
        old = before.get(key)
        if old is None:
            only_now += 1
            only_now_keys.add(key)
            for column in COLUMNS:
                filled_now[column] += row[column] != ""
            continue
        matched.add(key)
        taken_out_before, how_before, interest_before = old[len(COLUMNS):]
        b01_was, b01_now = old[COLUMNS.index("B01_efficiency_ratio")], row["B01_efficiency_ratio"]
        if b01_was != "" and b01_now != "" and b01_was != b01_now:
            reasons["B01 changed | the amortization of intangibles was not taken out before (not tagged in the row's report) and is taken out now"] += taken_out_before.startswith("no") and row["B01_amortization_of_intangibles_taken_out"] == "yes"
            reasons["B01 changed | net interest income was calculated before and is a tagged value now"] += how_before.startswith("calculated") and row["B_net_interest_income_how"] == "as tagged"
            reasons["B01 changed | neither of the two"] += not (taken_out_before.startswith("no") and row["B01_amortization_of_intangibles_taken_out"] == "yes") and not (how_before.startswith("calculated") and row["B_net_interest_income_how"] == "as tagged")
        b02_was, b02_now = old[COLUMNS.index("B02_net_interest_income_against_total_assets")], row["B02_net_interest_income_against_total_assets"]
        if b02_was != "" and b02_now != "" and b02_was != b02_now:
            reasons["B02 changed | net interest income was calculated before and is a tagged value now"] += how_before.startswith("calculated") and row["B_net_interest_income_how"] == "as tagged"
            reasons["B02 changed | another reason"] += not (how_before.startswith("calculated") and row["B_net_interest_income_how"] == "as tagged")
        for column, was in zip(COLUMNS, old):
            is_now = row[column]
            filled_before[column] += was != ""
            filled_now[column] += is_now != ""
            gained[column] += was == "" and is_now != ""
            lost[column] += was != "" and is_now == ""
            changed[column] += was != "" and is_now != "" and was != is_now
            if column in levels and was != "" and was != is_now:
                rows_with_a_level_lost_or_changed.add(key)
    print(f"company table by fiscal year | before: rows {before_rows} of {before_companies} companies | now: rows {now_rows} of {len(now_table_companies)} companies | rows of before of the companies covered now {len(before)} | "
          f"rows in both {len(matched)} | rows only before {len(before) - len(matched)} | rows only now {only_now} | rows now with an item read from another filing {with_elsewhere} | percent of the rows now {with_elsewhere / now_rows * 100:.1f}")
    for column in COLUMNS:
        print(f"company table by fiscal year, rows in both | {column} | with a value before {filled_before[column]} | with a value now, rows only now included {filled_now[column]} | got a value {gained[column]} | lost its value {lost[column]} | value changed {changed[column]}")
    print(f"company table by fiscal year, rows in both | rows in which a level (C01 to C12) lost its value or changed {len(rows_with_a_level_lost_or_changed)} | of them, fiscal year ends that stage 6 corrected before by reading another annual report "
          f"and corrects now from the balance sheet of their own report {len(rows_with_a_level_lost_or_changed & equity_corrected_now & corrected_before)} | other rows {len(rows_with_a_level_lost_or_changed - (equity_corrected_now & corrected_before))}")
    for key in sorted(rows_with_a_level_lost_or_changed - (equity_corrected_now & corrected_before)):
        print(f"company table by fiscal year, rows in both | a level lost its value or changed for another reason | company {key[0]} | fiscal year end {key[1]}")
    print(f"company table by fiscal year | rows only now {len(only_now_keys)} | of them, fiscal year ends that stage 6 left out before and corrects now from the balance sheet of their own report {len(only_now_keys & left_out_before & equity_corrected_now)} | "
          f"fiscal year ends corrected now from the balance sheet of their own report {len(equity_corrected_now)} | of them corrected before by reading another annual report {len(equity_corrected_now & corrected_before)} | of them left out before {len(equity_corrected_now & left_out_before)}")
    for label, count in sorted(reasons.items()):
        print(f"company table by fiscal year, rows in both | {label} | rows {count}")
    text_rows = list(table(NOW / "company measures from report text.tsv"))
    print(f"table from report text | rows {len(text_rows)} | companies {len({row['company_number'] for row in text_rows})}")
    months, price_companies, pairs = 0, set(), set()
    for row in table(NOW / "month-end prices and price changes.tsv.gz"):
        months += 1
        price_companies.add(row["company_number"])
        pairs.add((row["company_number"], row["symbol"]))
    print(f"price table | months {months} | companies {len(price_companies)} | pairs of company and symbol {len(pairs)}")
    record = json.loads((ITEMS / "record.json").read_text(encoding="utf-8"))
    print(f"record of stage 6 | fallback {record['fallback']} | covered companies read {record['counts']['covered companies read']} | no file of tagged facts {record['counts']['no file of tagged facts']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
