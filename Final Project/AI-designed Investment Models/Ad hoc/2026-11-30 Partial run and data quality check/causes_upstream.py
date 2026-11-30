#!/usr/bin/env python3
"""Traces what the data check of 2026-11-30 found back to the stage of the pipeline it comes from, and measures each suspected cause, so that the question "is a change of code necessary?" can be answered with counts.

Written by the AI (Claude Fable 5.2) on 2026-11-30 at the student's question of 20:01 (decision record, entry 457: "Are any code changes necessary based on your checks and the errors or discrepancies you found? Check if code changes are
necessary to the upstream or earlier steps in the data pipeline, too."). A one-off of the folder `Ad hoc/2026-11-30 Partial run and data quality check/`. It reads tables and downloaded files and changes nothing.
It decides nothing: whether a rule of a stage is changed is the student's to say.

What it measures (U = a question about an upstream stage):
  U1  stage 4, profit by fiscal year: how often two consecutive fiscal years of one company carry their profit in different currencies, and whether a comparison of the two years is affected.
      The outcome "profit rose from one year to the next" is counted for the training side only (the student's rule of entry 144); the counts of currencies use no outcome and cover every covered company.
  U2  stage 6, item values: for each money item, how many companies have its values in more than one currency over their fiscal years.
  U3  stages 4 and 6 together, as they meet in the company table of stage 14: the rows whose items are in more than one currency. For each such row the SEC's file is read to see in which currencies the tag chosen for
      each item has a fact of an annual report at that fiscal year end. If one currency is there for every item of the row, the mix comes from the stages' rule of choice (the value of the report filed first, whatever its
      currency; with two currencies in one report, the one that stands first in the SEC's file); if not, the mix is in what the company tagged.
  U4  stage 14, the same rows: which of the four built ratios are empty there, and how many of them a single currency for both inputs would fill.
  U5  stages 8 and 9, values from report text: the number whose print in the report is doubtful (company 794929, equity of 2018) against the arithmetic of the report's own lines.
  U6  stage 4, the profit figures that are calculated from several facts (methods 7, 8 and 9): whether facts with the stated difference or product stand in the SEC's file. The data check had left them out.
  U7  the keys of the main tables: whether a key stands twice (a row that would be counted twice by a later join).
  U8  stage 4: companies with two fiscal year ends in one calendar year (a program that files profits under the calendar year of the fiscal year end keeps only one of them).
  U9  stage 14, company table: rows that break a relation which holds for a consistent set of items (total assets not above zero; equity above total assets; physical assets above total assets), by side, as counts only.
  U12 stage 14, company table: ratios built on a divisor below zero (the builder leaves a ratio empty only where the divisor is zero or missing).
  U10 stage 13: the answers of the first price provider that hold no prices (FNGR, LFC): what the provider's list says about those symbols, and how many rows of the list have no dates (a rule could leave such symbols out).
  U11 stage 13: the bytes that the first price provider sent in the month against its monthly limit of 1 GB, which the price tool does not count.

Run from the variant folder:  python -I -B "Ad hoc/2026-11-30 Partial run and data quality check/causes_upstream.py"
Bounds: the tables of stages 4, 6 and 14 are read row by row; of the SEC's archive only the files of the companies concerned are read, one at a time. Output: labels and data only.
"""
from __future__ import annotations

import csv
import gzip
import json
import re
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
PROCESSED = PROJECT / "Processed data"
DOWNLOADS = PROJECT / "Data downloads"
ITEM_TABLE = PROCESSED / "Company item values" / "item values by company and fiscal year.tsv.gz"
PROFIT_TABLE = PROCESSED / "Company profit" / "profit by company and year.tsv"
COMPANY_TABLE = PROCESSED / "Tables of measures" / "company measures by fiscal year.tsv"
COVERAGE = PROCESSED / "Collection coverage" / "companies.tsv"
ARCHIVE = DOWNLOADS / "SEC company facts" / "companyfacts.zip"
ANNUAL_FORMS = ("10-K", "10-K/A", "10-KT", "10-K405", "20-F", "20-F/A", "40-F", "40-F/A", "10-KT/A")   # the forms that stages 4 and 6 read (their own constant, copied as data)
FIRST_YEAR, LAST_YEAR = 2010, 2025                                                                      # the years of the outcomes in `General tools/price_collection.py`
MIXED_NOTE = "more than one currency among the items"
RATIOS = (("C13_free_cash_flow", "C04", "C07"), ("C14_return_on_assets", "C01", "C02"), ("C15_return_on_equity", "C01", "C03"), ("C16_equity_against_total_assets", "C03", "C02"))
MONEY_TOLERANCE = 0.0051
EXAMPLES = 3


def table(path: Path, opener=open):
    with opener(path, "rt", encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle, delimiter="\t")


def is_money(unit: str) -> bool:
    """What stage 6 takes as the unit of a money item (its function unit_fits): any unit that is no ratio, not shares and not a pure number. Pure."""
    return "/" not in unit and unit not in ("shares", "pure")


def is_currency(unit: str) -> bool:
    """A unit of three capital letters, as currency codes are written. Pure."""
    return re.fullmatch(r"[A-Z]{3}", unit) is not None


def days_between(first: str, second: str) -> int:
    import datetime
    return (datetime.date.fromisoformat(second) - datetime.date.fromisoformat(first)).days


def main() -> int:
    csv.field_size_limit(10 ** 8)
    covered = {row["company_number"]: row["side"] for row in table(COVERAGE) if row["covered"] == "yes"}

    # ------------------------------------------------------------------ U1 and U8: the profit table
    profits: dict[str, dict[str, tuple[float, str, str]]] = defaultdict(dict)
    duplicate_profit_keys = 0
    for row in table(PROFIT_TABLE):
        if row["company_number"] in covered:
            duplicate_profit_keys += row["fiscal_year_end"] in profits[row["company_number"]]
            profits[row["company_number"]][row["fiscal_year_end"]] = (float(row["profit"]), row["unit"], row["method"])
    several_units = {company: years for company, years in profits.items() if len({unit for _value, unit, _method in years.values()}) > 1}
    pairs = pairs_two_units = 0
    companies_with_such_a_pair = set()
    by_currencies = Counter()
    two_ends_in_a_year = 0
    ends_replaced = pairs_not_a_year_apart = companies_not_a_year_apart = 0
    rose_changes = rose_companies = dropped_pairs_training = 0
    for company, years in profits.items():
        by_calendar_year: dict[int, tuple[float, str]] = {}
        ends_by_year = Counter(int(end[:4]) for end in years)
        two_ends_in_a_year += any(count > 1 for count in ends_by_year.values())
        end_of_year: dict[int, str] = {}
        for end in sorted(years):   # as the price tool files a profit: under the calendar year of its fiscal year end, a later end of the same year replacing an earlier one
            ends_replaced += int(end[:4]) in by_calendar_year and FIRST_YEAR <= int(end[:4]) <= LAST_YEAR
            by_calendar_year[int(end[:4])] = (years[end][0], years[end][1])
            end_of_year[int(end[:4])] = end
        apart = [days_between(end_of_year[year - 1], end_of_year[year]) for year in end_of_year if year - 1 in end_of_year and FIRST_YEAR <= year - 1 and year <= LAST_YEAR]
        not_a_year = sum(not 350 <= days <= 380 for days in apart)
        pairs_not_a_year_apart += not_a_year
        companies_not_a_year_apart += not_a_year > 0
        in_window = {year: value for year, value in by_calendar_year.items() if FIRST_YEAR <= year <= LAST_YEAR}
        all_pairs = [(year, in_window[year], in_window[year - 1]) for year in in_window if year - 1 in in_window]
        pairs += len(all_pairs)
        different = [pair for pair in all_pairs if pair[1][1] != pair[2][1]]
        pairs_two_units += len(different)
        if different:
            companies_with_such_a_pair.add(company)
            for _year, now, before in different:
                by_currencies[" and ".join(sorted((now[1], before[1])))] += 1
        if covered[company] == "training" and len(all_pairs) >= 3:   # the outcome O2 of the price tool: the share of pairs of years in which profit rose; three pairs at least
            as_now = sum(now[0] > before[0] for _year, now, before in all_pairs) / len(all_pairs)
            same = [pair for pair in all_pairs if pair[1][1] == pair[2][1]]
            dropped_pairs_training += len(all_pairs) - len(same)
            if len(same) != len(all_pairs):
                rose_companies += 1
                if len(same) < 3 or abs(sum(now[0] > before[0] for _year, now, before in same) / len(same) - as_now) > 1e-12:
                    rose_changes += 1
    print(f"U1 | stage 4 | covered companies with a profit by fiscal year {len(profits)} | with profits in more than one currency over their years {len(several_units)} | pairs of consecutive years 2010 to 2025 {pairs} | pairs whose two profits are in different currencies {pairs_two_units} | companies with such a pair {len(companies_with_such_a_pair)}")
    print(f"U1 | stage 4 | the currencies of those pairs | {dict(by_currencies.most_common(8))}")
    print(f"U1 | use in the price tool (training side only) | companies with the outcome 'share of year pairs in which profit rose' that have a pair in two currencies {rose_companies} | pairs in two currencies among their pairs {dropped_pairs_training} | "
          f"companies whose outcome changes, or falls below three pairs, when such pairs are left out {rose_changes}")
    print(f"U8 | stage 4 | covered companies with two fiscal year ends in one calendar year {two_ends_in_a_year} | key (company, fiscal year end) standing twice in the profit table {duplicate_profit_keys}")
    print(f"U8 | use in the price tool | fiscal years 2010 to 2025 whose profit is replaced because a later fiscal year ends in the same calendar year {ends_replaced} | pairs of calendar years whose two fiscal year ends are not 350 to 380 days apart {pairs_not_a_year_apart} of {pairs} | companies with such a pair {companies_not_a_year_apart}")

    # ------------------------------------------------------------------ U2 and U7: the item table
    units_of_item: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    item_keys = 0
    duplicate_item_keys = 0
    previous_key = None
    chosen: dict[tuple[str, str], dict[str, tuple[str, str, str]]] = defaultdict(dict)   # filled below for the rows of U3 only
    mixed_rows: dict[tuple[str, str], dict] = {}
    for row in table(COMPANY_TABLE):
        if MIXED_NOTE in row["notes"]:
            mixed_rows[(row["company_number"], row["fiscal_year_end"])] = row
    seen_in_company: set[tuple[str, str]] = set()
    current_company = None
    no_currency = Counter()
    filed_on: dict[tuple[str, str], dict[str, str]] = defaultdict(dict)   # (company, fiscal year end) -> {item: date filed}, for the six items of U9
    for row in table(ITEM_TABLE, gzip.open):
        item_keys += 1
        if is_money(row["unit"]) and not is_currency(row["unit"]):
            no_currency[(row["item"][:40], row["unit"])] += 1
        if row["item"] in ("C02", "C03", "C04", "C07", "C11", "C12"):
            filed_on[(row["company_number"], row["fiscal_year_end"])][row["item"]] = row["date_filed"]
        if row["company_number"] != current_company:
            current_company, seen_in_company = row["company_number"], set()
        key = (row["fiscal_year_end"], row["item"])
        duplicate_item_keys += key in seen_in_company
        seen_in_company.add(key)
        if is_money(row["unit"]):
            units_of_item[row["item"]][row["company_number"]].add(row["unit"])
            if (row["company_number"], row["fiscal_year_end"]) in mixed_rows:
                chosen[(row["company_number"], row["fiscal_year_end"])][row["item"]] = (row["unit"], row["taxonomy"], row["tag"])
    for item in ("C02", "C03", "C04", "C07", "C11", "C12"):
        companies = units_of_item[item]
        print(f"U2 | stage 6 | item {item} | companies with a value {len(companies)} | with values in more than one currency over their years {sum(len(units) > 1 for units in companies.values())}")
    print(f"U7 | keys | item table: rows {item_keys}, key (company, fiscal year end, item) standing twice {duplicate_item_keys}")
    print(f"U2 | stage 6 | values of money items whose unit is no currency (stage 6 takes every unit that is no ratio, not shares and not a pure number) | {sum(no_currency.values())} | {dict(no_currency)}")

    # ------------------------------------------------------------------ U3 and U4: the rows with more than one currency, against the SEC's file
    rows_by_side = Counter(covered.get(company, "not covered") for company, _end in mixed_rows)
    print(f"U3 | stage 14 | rows of the company table whose notes say '{MIXED_NOTE}' {len(mixed_rows)} | companies {len({company for company, _end in mixed_rows})} | by side {dict(rows_by_side)}")
    calculated = defaultdict(list)   # U6: company -> [(fiscal year end, profit, unit, method)]
    for company, years in profits.items():
        for end, (value, unit, method) in years.items():
            if "calculated" in method:
                calculated[company].append((end, value, unit, method))
    verdicts, ratio_fill, pair_currency, common_currency, tie_rows = Counter(), Counter(), Counter(), Counter(), 0
    examples = defaultdict(list)
    u6 = Counter()
    with zipfile.ZipFile(ARCHIVE) as archive:
        members = set(archive.namelist())
        for company in sorted({company for company, _end in mixed_rows} | set(calculated), key=int):
            name = f"CIK{int(company):010d}.json"
            if name not in members:
                continue
            with archive.open(name) as handle:
                facts = json.load(handle).get("facts", {})

            def units_at(taxonomy: str, tag: str, end: str) -> dict[str, set[str]]:
                """{currency: the dates filed} of the annual-report facts of a tag at an end date."""
                found: dict[str, set[str]] = defaultdict(set)
                for unit, unit_facts in facts.get(taxonomy, {}).get(tag, {}).get("units", {}).items():
                    if is_money(unit):
                        for fact in unit_facts:
                            if fact.get("end") == end and fact.get("form") in ANNUAL_FORMS:
                                found[unit].add(fact.get("filed", ""))
                return found

            for (owner, end), row in mixed_rows.items():
                if owner != company:
                    continue
                items = dict(chosen.get((company, end), {}))
                profit = profits.get(company, {}).get(end)
                available: dict[str, dict[str, set[str]]] = {item: units_at(taxonomy, tag, end) for item, (_unit, taxonomy, tag) in items.items()}
                units_chosen = {item: unit for item, (unit, _taxonomy, _tag) in items.items()}
                if profit is not None and "calculated" not in profit[2]:
                    # the tag of the profit is not in the profit table: it is the tag under which a fact with the profit's value, currency and end date stands
                    for taxonomy, tags in facts.items():
                        for tag, body in tags.items():
                            for fact in body.get("units", {}).get(profit[1], []):
                                if fact.get("end") == end and fact.get("form") in ANNUAL_FORMS and isinstance(fact.get("val"), (int, float)) and abs(fact["val"] - profit[0]) <= MONEY_TOLERANCE and "C01" not in available:
                                    available["C01"], units_chosen["C01"] = units_at(taxonomy, tag, end), profit[1]
                currencies_chosen = {unit for unit in units_chosen.values() if is_currency(unit)}
                if len(currencies_chosen) < 2:
                    verdicts["the row's items are in one currency: the note counts a unit that is no currency, or an item that this program does not read"] += 1
                    continue
                available = {item: {unit: dates for unit, dates in found.items() if is_currency(unit)} for item, found in available.items() if is_currency(units_chosen[item])}
                common = set.intersection(*[set(found) for found in available.values()]) if available else set()
                pair_currency[" and ".join(sorted(currencies_chosen))] += 1
                same_day = any(len(found) > 1 and len(set.intersection(*[dates for dates in found.values()])) > 0 for found in available.values())
                tie_rows += same_day
                if common:
                    verdicts["one currency has a fact for every money item of the row: the mix comes from the rule of choice"] += 1
                    for currency in common:
                        common_currency[currency] += 1
                else:
                    verdicts["no currency has a fact for every money item of the row: the mix is in what the company tagged"] += 1
                    if len(examples["tagged"]) < EXAMPLES:
                        examples["tagged"].append(f"{company} {end}: " + "; ".join(f"{item} in {sorted(found)}" for item, found in sorted(available.items())))
                for column, first, second in RATIOS:
                    if row[column] == "" and first in available and second in available and units_chosen.get(first) != units_chosen.get(second) and (column == "C13_free_cash_flow" or float(row["C02_total_assets" if second == "C02" else "C03_equity"]) != 0):
                        ratio_fill[(column, "a currency has both inputs" if set(available[first]) & set(available[second]) else "no currency has both inputs")] += 1

            # U6: the calculated profit figures of this company
            def annual(taxonomy: str, tag: str, end: str, unit: str, per_share: bool = False, shares: bool = False) -> list[float]:
                found = []
                for fact_unit, unit_facts in facts.get(taxonomy, {}).get(tag, {}).get("units", {}).items():
                    wanted = (fact_unit == "shares") if shares else (fact_unit.split("/")[0] == unit and "/" in fact_unit) if per_share else fact_unit == unit
                    if wanted:
                        found.extend(float(fact["val"]) for fact in unit_facts if fact.get("end") == end and fact.get("form") in ANNUAL_FORMS and isinstance(fact.get("val"), (int, float)))
                return found

            for end, value, unit, method in calculated.get(company, []):
                if method.startswith("7"):
                    candidates = [before - tax for tag in ("IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest", "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments",
                                                           "IncomeLossFromContinuingOperationsBeforeIncomeTaxesDomestic") for before in annual("us-gaap", tag, end, unit) for tax in annual("us-gaap", "IncomeTaxExpenseBenefit", end, unit)]
                elif method.startswith("8"):
                    candidates = [whole - other for whole in annual("us-gaap", "ComprehensiveIncomeNetOfTax", end, unit) for other in annual("us-gaap", "OtherComprehensiveIncomeLossNetOfTax", end, unit)]
                else:
                    candidates = [per_share * count for per_share in annual("us-gaap", "EarningsPerShareBasic", end, unit, per_share=True) for count in annual("us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic", end, unit, shares=True)]
                found = any(abs(candidate - value) <= MONEY_TOLERANCE + 1e-9 * abs(value) for candidate in candidates)
                u6[(method, "facts with that difference or product stand in the SEC's file" if found else "NOT FOUND")] += 1
                if not found and len(examples["calculated"]) < EXAMPLES:
                    examples["calculated"].append(f"{company} {end} {value} {unit} {method}")
    for label, count in verdicts.most_common():
        print(f"U3 | {label} | rows {count}")
    print(f"U3 | the two or three currencies chosen in a row | {dict(pair_currency.most_common(8))}")
    print(f"U3 | the currency that has a fact for every money item, over the rows where one has | {dict(common_currency.most_common(8))}")
    print(f"U3 | rows in which an item has facts in two currencies filed on the same day (the stage then keeps the one that stands first in the SEC's file) | {tie_rows}")
    for example in examples["tagged"]:
        print(f"U3 | example of a mix in what the company tagged | {example[:300]}")
    for (column, label), count in sorted(ratio_fill.items()):
        print(f"U4 | stage 14 | {column} empty because its two inputs are in different currencies | {label} | {count}")
    for (method, label), count in sorted(u6.items()):
        print(f"U6 | stage 4 | {method} | {label} | {count}")
    for example in examples["calculated"]:
        print(f"U6 | example not found | {example}")

    # ------------------------------------------------------------------ U5: the doubtful print
    text_file = PROJECT / "Ad hoc" / "2026-11-26 Search methods" / "run on the remaining reports" / "texts" / "794929.txt"
    lines = text_file.read_text(encoding="utf-8", errors="replace").splitlines()
    number_in = lambda text: [-int(match.replace(",", "")) for match in re.findall(r"\(([\d,]+)\)", text)]
    opening = next((number_in(line) for line in lines if "Opening Equity" in line), [])
    period = next((number_in(lines[index + 1]) for index, line in enumerate(lines) if "retained earnings for period" in line), [])
    closing_line = next((line for line in lines if "Total owner's equity" in line), "")
    stated = next((float(row["number_with_its_sign"]) for row in table(PROCESSED / "Tables of measures" / "company values from report text.tsv") if row["company_number"] == "794929" and row["item"] == "equity"), None)
    if opening and period:
        print(f"U5 | stages 8 and 9 | company 794929, 2018 | opening equity as printed {opening[0]} | profit or loss of the period as printed {period[0]} | their sum {opening[0] + period[0]} | the closing line as printed: {closing_line.split(chr(9))[-1]!r} | "
              f"the table holds {stated:.0f} | the table's value divided by the sum {stated / (opening[0] + period[0]):.4f} | the year before in the same line {number_in(closing_line)[-1] if number_in(closing_line) else 'not read'}, which is the opening equity")

    # ------------------------------------------------------------------ U7: keys of the other tables
    company_keys, duplicate_company_keys = set(), 0
    relation = Counter()
    for row in table(COMPANY_TABLE):
        key = (row["company_number"], row["fiscal_year_end"])
        duplicate_company_keys += key in company_keys
        company_keys.add(key)
        side = row["side"]
        assets, equity, physical = (float(row[name]) if row[name] != "" else None for name in ("C02_total_assets", "C03_equity", "C12_physical_assets"))
        one_currency = MIXED_NOTE not in row["notes"]
        profit = float(row["C01_net_income"]) if row["C01_net_income"] != "" else None
        # U12: ratios built on a divisor that is below zero. The builder leaves a ratio empty only where the divisor is zero or missing.
        if row["C14_return_on_assets"] != "" and assets is not None and assets < 0:
            relation[("all", "return on assets built on total assets below zero")] += 1
        if row["C16_equity_against_total_assets"] != "" and assets is not None and assets < 0:
            relation[("all", "equity against total assets built on total assets below zero")] += 1
        if row["C15_return_on_equity"] != "":
            relation[("all", "return on equity built")] += 1
            if equity is not None and equity < 0:
                relation[("all", "return on equity built on equity below zero")] += 1
                relation[("all", "return on equity above zero although profit and equity are both below zero")] += profit is not None and profit < 0
        if assets is not None:
            relation[(side, "rows with total assets")] += 1
            relation[(side, "total assets not above zero")] += assets <= 0
            dates = filed_on.get(key, {})
            if one_currency and equity is not None:
                above = equity > assets + MONEY_TOLERANCE
                relation[(side, "equity above total assets, in rows of one currency")] += above
                relation[("all", "rows with total assets and equity")] += 1
                relation[("all", "rows with total assets and equity taken from filings of different days")] += dates.get("C02") != dates.get("C03")
                relation[("all", "equity above total assets")] += above
                relation[("all", "equity above total assets, the two taken from filings of different days")] += above and dates.get("C02") != dates.get("C03")
            if one_currency and physical is not None:
                above = physical > assets + MONEY_TOLERANCE
                relation[(side, "physical assets above total assets, in rows of one currency")] += above
                relation[("all", "rows with total assets and physical assets")] += 1
                relation[("all", "rows with total assets and physical assets taken from filings of different days")] += dates.get("C02") != dates.get("C12")
                relation[("all", "physical assets above total assets")] += above
                relation[("all", "physical assets above total assets, the two taken from filings of different days")] += above and dates.get("C02") != dates.get("C12")
            if assets <= 0:
                relation[("all", "total assets exactly zero" if assets == 0 else "total assets below zero")] += 1
    print(f"U7 | keys | company table: rows {len(company_keys) + duplicate_company_keys}, key (company, fiscal year end) standing twice {duplicate_company_keys}")
    seen, duplicates, rows = set(), 0, 0
    for row in table(PROCESSED / "Tables of measures" / "economy measures.tsv"):
        key = (row["measure"], row["source"], row["economy"], row["area_code_of_the_source"], row["series"], row["period"])
        rows += 1
        duplicates += key in seen
        seen.add(key)
    print(f"U7 | keys | economy table: rows {rows}, key (measure, source, economy, area, series, period) standing twice {duplicates}")
    seen, duplicates, rows = set(), 0, 0
    for row in table(PROCESSED / "Tables of measures" / "month-end prices and price changes.tsv.gz", gzip.open):
        key = (row["company_number"], row["symbol"], row["month"])
        rows += 1
        duplicates += key in seen
        seen.add(key)
    months_twice = Counter((company, month) for company, _symbol, month in seen)
    print(f"U7 | keys | price table: rows {rows}, key (company, symbol, month) standing twice {duplicates} | pairs of company and month that stand under two symbols {sum(count > 1 for count in months_twice.values())} in {len({company for (company, _month), count in months_twice.items() if count > 1})} companies")
    for side in ("training", "test"):
        print(f"U9 | stage 14 | {side} side | rows with total assets {relation[(side, 'rows with total assets')]} | total assets not above zero {relation[(side, 'total assets not above zero')]} | "
              f"equity above total assets {relation[(side, 'equity above total assets, in rows of one currency')]} | physical assets above total assets {relation[(side, 'physical assets above total assets, in rows of one currency')]}")

    for label in ("equity", "physical assets"):
        print(f"U9 | stage 6 | rows with total assets and {label} {relation[('all', f'rows with total assets and {label}')]} | of them taken from filings of different days {relation[('all', f'rows with total assets and {label} taken from filings of different days')]} | "
              f"rows with {label} above total assets {relation[('all', f'{label} above total assets')]} | of them taken from filings of different days {relation[('all', f'{label} above total assets, the two taken from filings of different days')]}")
    print(f"U9 | stage 6 | rows with total assets exactly zero {relation[('all', 'total assets exactly zero')]} | below zero {relation[('all', 'total assets below zero')]}")
    print(f"U12 | stage 14 | rows with return on assets built on total assets below zero {relation[('all', 'return on assets built on total assets below zero')]} | rows with equity against total assets built on total assets below zero {relation[('all', 'equity against total assets built on total assets below zero')]} | "
          f"rows with return on equity built {relation[('all', 'return on equity built')]} | of them built on equity below zero {relation[('all', 'return on equity built on equity below zero')]} | of those, with a profit below zero as well, so that the ratio is above zero {relation[('all', 'return on equity above zero although profit and equity are both below zero')]}")

    # ------------------------------------------------------------------ U10 and U11: the first price provider
    listed = defaultdict(list)
    without_dates = total = 0
    with open(DOWNLOADS / "Tiingo" / "supported_tickers.zip (unpacked)" / "supported_tickers.csv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            total += 1
            without_dates += not row["startDate"] or not row["endDate"]
            if row["ticker"].upper() in ("FNGR", "LFC"):
                listed[row["ticker"].upper()].append(f"{row['exchange']} {row['assetType']} {row['priceCurrency']} {row['startDate']} to {row['endDate']}")
    print(f"U10 | stage 13 | the provider's list of symbols: rows {total}, rows without a first or a last date {without_dates} | FNGR: {listed['FNGR']} | LFC: {listed['LFC']}")
    sent = files = 0
    for line in (DOWNLOADS / "Download manifest.md").read_text(encoding="utf-8").splitlines():
        cells = [cell.strip() for cell in line.split("|")]
        if len(cells) >= 12 and cells[1].isdigit() and "tiingo.com" in cells[5] and cells[10].startswith("2026-11"):
            files += 1
            sent += int(cells[3].replace(",", ""))
    print(f"U11 | stage 13 | files that the first price provider sent in November 2026, by the download manifest {files} | their bytes {sent} | share of the monthly limit of 1 GB {sent / 1024 ** 3:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
