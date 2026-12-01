#!/usr/bin/env python3
"""Finds the companies that leave the list of targets under the student's orders of 2026-11-30 and 2026-12-01, and keeps the list of them: stage 6b of `Data collection pipeline.md`.

Written by the AI (Claude Fable 5.2) on 2026-11-30 at the student's order of 20:48 (decision record, entry 459); rule R3 and the reading of the table of values set aside were added the same day at the student's order of 21:42
(entry 461); rules R4 and R5 on 2026-12-01 at the student's answer of 07:22 (entry 465). The rules are the student's; how each is read is the AI's and is written out here and in those entries.

The rules
  R1  The company's reporting currency changes over its fiscal years. Read as: the profit by fiscal year of stage 4 (`Processed data/Company profit/profit by company and year.tsv`) stands in more than one currency
      over the company's fiscal years. The pipeline converts no currency of a company's values (the one conversion it has is of the largest total assets into U.S. dollars, for the size of a company), so a model would
      get values that differ because the currency differs. The student's words: "remove companies that do that (155 as per your review) from the list of targets".
  R2  A purchase obligation of stage 6 (an item whose name begins "C08 total: purchase obligations") is tagged in a unit that is no currency (a number of aircraft, for example). Such a value cannot be turned into an amount
      from what is on disk. The student's words: "remove the companies associated to those obligations and ensure they are never included in the data collection pipeline in the future". Since 2026-11-30 stage 6 writes a
      value in another unit than the row's currency into `values in another unit than the row's currency.tsv` and not into the table of item values, so the rule reads both tables.
  R3  The company uses more than one currency over its fiscal years in another way than R1: the money values of its fiscal years (the profit of stage 4 and the items of stage 6) stand in more than one currency, taken
      over all its fiscal years. The student's words (entry 461): "remove the companies that use more than one currency over fiscal years from the possibility of being considered for data collection or augmentation."
      Since stage 6 reads every value of a fiscal year from one annual report in one currency, such a company is one whose reports are in different currencies in different fiscal years.

  R4  An annual report states a money value only in another currency than the currency of its row, and no other filing of the company states the item in the row's currency: stage 6 set the value aside
      (`values in another unit than the row's currency.tsv`). The pipeline converts no currency, so the value cannot be brought into the one measure of its row.
  R5  A money item other than a purchase obligation is tagged in a unit that is no currency. Such a value cannot be turned into an amount either.
      R4 and R5 are rules since 2026-12-01. The student's words (entry 465), in answer to the AI's question whether one fiscal year in another currency removes the whole company or only that year:
      "Remove the company if there are financial data values that cannot be converted into one universal measure by the pipeline." The AI reads "one universal measure" as one measure for all values of the
      company: its one currency, in which the measures of two values (which are free of the currency) are built. It does not read it as U.S. dollars for all companies: a company that reports every value in one
      other currency stays. From 2026-11-30 to that answer the two classes were counted for the student under the names M3 and M4 and no company left under them; the function below still returns them under those names.

  R6  Every fiscal year end of the company was left out by stage 6: in every annual report its values cannot be true together (total assets below zero, equity above total assets, or physical assets, net, above
      total assets), no later report and not the balance sheet of the report itself says which value is wrong, and so the company has no row in the tables of measures. The student's words (entry 465), on the
      five covered companies that had no row left on 2026-11-30: "The five covered companies with no row left should stay as targets if there are no errors, omissions, defects, low information gain filtering, or
      other rules that disqualify them." The AI reads an error of every fiscal year end that the files on disk cannot correct as an error that disqualifies: a company without a row adds nothing to a table or a
      model, and as a target it could only cost requests or tokens. Read from `fiscal years corrected or left out.tsv` of stage 6, the profit table and the item table.

  R7  (added 2026-12-01 by Claude Opus 5.5 at the student's orders of the evening; decision record, entries 482 and 483) A value of a MEASURE that was read from the report's text has no scale that the files on disk
      establish reliably: after the scales of `find_scales_in_report_text.py` and the sums of the balance sheet, `build_measure_tables.py` still writes it without a level in units. The student's words: "Any values
      without a scale after the cheap data collection and filling attempts are to be mapped to their companies and removed from the training subset, test subset, and the list or lists of companies and businesses
      for which to collect data." and "Remove the measure values of companies with information that cannot be reliably scaled. Those companies are to be excluded from the data collection targets."
      The AI's reading: the measures are the items of NO_SCALE_ITEMS; a value of the two helper items of the reader (total liabilities and equity, interest or investment income), which no measure uses, does not
      take a company out. Read from `Processed data/Tables of measures/company values from report text.tsv` (a row with a printed number and no level in units).

  R8  (added 2026-12-01 at 21:12 by Claude Opus 5.5 at the student's answer of 21:02:33; decision record, entry 490) An equity placed into the company table from a report's text is below a thousandth of the total
      assets of its row (EQUITY_FRACTION). The student was shown such rows (MESABI TRUST, "Trust corpus 3"; seven CurrencyShares trusts whose equity is printed as dashes, read as 0) and answered: "Exclude these
      extremes." The AI's reading: the rule names the property shown, an equity placed from report text (column values_read_from_report_text names C03) below a thousandth of total assets in size; a tagged equity
      is not judged by it. Read from `Processed data/Tables of measures/company measures by fiscal year.tsv`.

CHANGED ON 2026-12-01 at the student's answers of 12:47 (decision record, entry 474; changed by Claude Opus 5.5). Since then stage 6 converts a value that a report states in another currency into the currency of
its row (`find_item_values.py`, `exchange_rates.py`), and the student ruled: when a value cannot be converted, "Only the value" leaves, flagged; and the companies of rules R1 and R3 come back "Only if they have no
other defects and if the values they hold can be converted." So:
  R2, R4 and R5 no longer leave a company out. Their values are set aside by stage 6 and flagged; this program counts them (the classes R2, M3 and M4).
  R1 and R3 leave a company out only if a money value of the company cannot be converted: a value that stage 6 set aside, or a value of the profit or item tables whose currency has no rate into U.S. dollars
     in the files of the BIS for its date or period (function dollar_gaps). New rows of the list name these conditional rules (RULE_PROFIT_UNCONVERTIBLE, RULE_CURRENCIES_UNCONVERTIBLE).
  R6 is unchanged.
  The command review applies these rules to every company of the list, from the SEC's file, and the command put-back takes the companies that the rules no longer hold for out of the list and puts them back
  into the list of companies and the master split, each with the side it was drawn. These two commands are the only way in which rows leave the list, and they run at the student's order of entry 474.

The list: `Companies left out of the collection.tsv` at the top of the variant, one row for each company, in git. The command find only ever adds rows. A company once listed stays listed, because after it has left the
coverage stage 6 no longer reads it, and the rules could then not find it again: without a list that is kept, the company would come back at the next run. Only the student takes a row out; the coverage is then built anew.

Where it stands in the pipeline. After stage 4 (R1 needs the profit table, which holds every company of the list of companies) and after stage 6 (R2 and R3 need the tables of stage 6, which hold the covered companies).
If the list grew, `General tools/collection_coverage.py build --covered-set-may-change` is run again; the coverage reads the list, and a listed company is not covered. Every stage that spends requests or tokens (7, 9 and 13)
reads the coverage, so a listed company costs none of either. Stage 4 itself passes a listed company over. This program sends no request and starts no agent: its tables come from the SEC's bulk file on disk.

Commands (run from the variant folder with python -I -B):
  find            prints what the rules find in the tables on disk and what is new against the list; writes nothing
  find --write    also adds the new companies to the list
  show            prints the list's counts by rule
  review          (2026-12-01) applies the rules of entry 474 to every company of the list, reading its facts from the SEC's file with stage 4's and stage 6's own functions (with the conversion), and prints for
                  each rule of the list how many companies come back and how many stay; with --write it writes the table of the review to `Processed data/Companies left out/`
  put-back        (2026-12-01) takes the companies that a review table marks "put back" out of the list, writes the list of companies of stage 1 anew from the full list kept on 2026-11-30 without the companies that
                  stay listed, and puts their units back into the master split (`split_tool.py put-back`). Without --overwrite it only prints. Every earlier file is kept under a name that says so.
  take-out        takes the companies of the list out of the data sets that hold a row for every company: the list of companies of stage 1 (`Processed data/Company list/companies.tsv`) and the units of the master
                  split (`Data splits/master/units.csv`, through `split_tool.py take-out`, which decides no side again and keeps the units taken out, with the side they had, in a file beside it).
                  Without --overwrite it only prints what it would do. The earlier list of companies is kept beside the new one under a name that says what it is. The student's words (entry 461): "The companies and their
                  associated training or test data rows are to be removed", "Remove all their data from the masterlist and other data set files". What it does not touch: the files as downloaded (the student's rule of
                  entry 234: a dropped company's source files need not be removed, they are marked as dropped; this list is the mark), and tables kept from earlier builds.
Bounds: the profit table (about 13 MB) and the item table (about 25 MB packed) are read row by row; per company a few sets of currencies are kept. Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import importlib.util
import itertools
import json
import re
import sys
import time
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
TOOLS = Path(__file__).resolve().parent
LIST = PROJECT / "Companies left out of the collection.tsv"
PROFIT_TABLE = PROJECT / "Processed data" / "Company profit" / "profit by company and year.tsv"
COMPANY_LIST = PROJECT / "Processed data" / "Company list" / "companies.tsv"
SPLITS_FOLDER = PROJECT / "Data splits"
TAKE_OUT_REASON = "left out of the collection: a row of `Companies left out of the collection.tsv`"
TAKE_OUT_DECIDED_BY = "the student; decision record, entries 459, 461, 465, 482, 483 and 490"   # 482 and 483 (rule R7) added 2026-12-01; 490 (rule R8) added at 21:12
ITEM_TABLE = PROJECT / "Processed data" / "Company item values" / "item values by company and fiscal year.tsv.gz"
SET_ASIDE_TABLE = ITEM_TABLE.parent / "values in another unit than the row's currency.tsv"
OUTCOMES_TABLE = ITEM_TABLE.parent / "fiscal years corrected or left out.tsv"
LIST_COLUMNS = ["company_number", "rule", "evidence", "found_on", "found_in", "ordered_in"]
RULE_PROFIT = "R1 the profit by fiscal year stands in more than one currency over the fiscal years"
RULE_UNIT = "R2 a purchase obligation is tagged in a unit that is no currency"
RULE_CURRENCIES = "R3 the money values of the fiscal years (the profit or another item) stand in more than one currency"
RULE_SET_ASIDE = "R4 an annual report states a money value only in another currency than the currency of its row, and no other filing states the item in the row's currency"
RULE_OTHER_UNIT = "R5 a money item other than a purchase obligation is tagged in a unit that is no currency"
RULE_NO_ROW = "R6 every fiscal year end of the company holds values that cannot be true together, and the files on disk do not say which value is wrong: the company has no row"
RULE_PROFIT_UNCONVERTIBLE = "R1 the profit by fiscal year stands in more than one currency over the fiscal years, and a money value of the company cannot be converted into U.S. dollars"
RULE_CURRENCIES_UNCONVERTIBLE = "R3 the money values of the fiscal years stand in more than one currency, and a money value of the company cannot be converted into U.S. dollars"
RULE_NO_SCALE = "R7 a measure value read from the report's text has no scale that the files on disk establish reliably"
TEXT_VALUES_TABLE = PROJECT / "Processed data" / "Tables of measures" / "company values from report text.tsv"
NO_SCALE_ITEMS = {"net_income": "C01", "total_assets": "C02", "equity": "C03", "cash_from_operations": "C04", "capital_expenditure": "C07", "revenue": "C11", "physical_assets": "C12",
                  "total_liabilities": "H03", "current_liabilities": "C17", "noncurrent_liabilities": "C18"}   # the items of report text that are measures or used by a rule (R7)
RULE_NEAR_ZERO_EQUITY = "R8 an equity placed from the report's text is below a thousandth of the total assets of its row"   # added 2026-12-01 at 21:12 (entry 490)
COMPANY_TABLE = PROJECT / "Processed data" / "Tables of measures" / "company measures by fiscal year.tsv"
EQUITY_FRACTION = 0.001
ORDER_1247 = "decision record, entry 474 (the student's answers of 2026-12-01, 12:47)"
OTHER_FOLDER = PROJECT / "Processed data" / "Companies left out"
FULL_COMPANY_LIST = PROJECT / "Processed data" / "Company list" / "companies (as it stood until 2026-11-30 22.32, with the 165 companies that were then taken out as left out; superseded).tsv"
PUT_BACK, STAYS = "put back", "stays out"
PUT_BACK_REASON = "put back: the rules of the decision record, entry 474, no longer hold for the company (review table named in the split entry)"
PUT_BACK_DECIDED_BY = "the student; decision record, entry 474"
REVIEW_COLUMNS = ["company_number", "rule_in_the_list", "outcome", "reason", "fiscal_year_ends_with_a_value", "currencies", "values_set_aside_by_stage_6", "values_without_a_rate_into_US_dollars", "example_of_a_value_that_cannot_be_converted"]
ORDER = "decision record, entry 459 (the student's order of 2026-11-30, 20:48)"
ORDER_OF = {RULE_CURRENCIES: "decision record, entry 461 (the student's order of 2026-11-30, 21:42)", RULE_SET_ASIDE: "decision record, entry 465 (the student's answer of 2026-12-01, 07:22)",
            RULE_OTHER_UNIT: "decision record, entry 465 (the student's answer of 2026-12-01, 07:22)", RULE_NO_ROW: "decision record, entry 465 (the student's answer of 2026-12-01, 07:22)",
            RULE_PROFIT_UNCONVERTIBLE: ORDER_1247, RULE_CURRENCIES_UNCONVERTIBLE: ORDER_1247,
            RULE_NO_SCALE: "decision record, entries 482 and 483 (the student's orders of 2026-12-01 in the evening)",
            RULE_NEAR_ZERO_EQUITY: "decision record, entry 490 (the student's answer of 2026-12-01, 21:02)"}   # a rule that is not named here was ordered in ORDER
PURCHASE_OBLIGATION = "C08 total: purchase obligations"
MAX_ROWS = 5_000_000


def load_tool(name: str):
    """Another program of this folder as a module."""
    spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


EXCHANGE = load_tool("exchange_rates")


def is_currency(unit: str) -> bool:
    """A unit of three capital letters, as currency codes are written. Pure."""
    return re.fullmatch(r"[A-Z]{3}", unit) is not None


def is_a_money_unit(unit: str) -> bool:
    """A unit that stage 6 takes as the unit of a money item: no ratio, not shares, not a pure number. Pure."""
    return "/" not in unit and unit not in ("shares", "pure")


def spans(units_by_end: dict[str, str]) -> str:
    """For each currency of a company the fiscal year ends it covers, as text: 'CAD 2010-12-31 to 2013-12-31 (4); USD 2014-12-31 to 2024-12-31 (11)'. Pure."""
    by_unit: dict[str, list[str]] = defaultdict(list)
    for end, unit in units_by_end.items():
        by_unit[unit].append(end)
    return "; ".join(f"{unit} {min(ends)} to {max(ends)} ({len(ends)})" for unit, ends in sorted(by_unit.items(), key=lambda pair: (min(pair[1]), pair[0])))


def rule_profit(profit_rows) -> dict[str, str]:
    """{company: evidence} for rule R1 from the rows of the profit table (company_number, fiscal_year_end, unit). Pure."""
    by_company: dict[str, dict[str, str]] = defaultdict(dict)
    for row in profit_rows:
        by_company[row["company_number"]][row["fiscal_year_end"]] = row["unit"]
    return {company: "profit in " + spans(ends) for company, ends in by_company.items() if len(set(ends.values())) > 1}


def rules_of_the_items(item_rows, profit_rows=(), set_aside_rows=()) -> tuple[dict[str, str], dict[str, str], dict[str, dict[str, str]]]:
    """({company: evidence} for rule R2, {company: evidence} for rule R3, {company: {M3 or M4: evidence}}; M3 is the class of rule R5 and M4 the class of rule R4, under the names they had while they were only counted). Pure.
    item_rows: the rows of the item table (company_number, fiscal_year_end, item, value, unit). profit_rows: the rows of the profit table (company_number, fiscal_year_end, unit).
    set_aside_rows: the rows of stage 6's table of values in another unit than the row's currency (the same columns). Rule R3 holds every company with more than one currency, also a company of rule R1;
    the caller gives R1 the first place."""
    not_a_currency: dict[str, list[str]] = defaultdict(list)
    other_unit: dict[str, list[str]] = defaultdict(list)
    set_aside: dict[str, list[str]] = defaultdict(list)
    of_year: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))          # company -> fiscal year end -> currencies
    for source, rows in (("item", item_rows), ("set aside", set_aside_rows)):
        for row in rows:
            unit = row["unit"]
            if not is_a_money_unit(unit):
                continue
            text_of_the_value = f"{row['item']}, fiscal year end {row['fiscal_year_end']}: {row['value']} {unit}"
            if not is_currency(unit):
                (not_a_currency if row["item"].startswith(PURCHASE_OBLIGATION) else other_unit)[row["company_number"]].append(text_of_the_value)
            elif source == "set aside":
                set_aside[row["company_number"]].append(text_of_the_value)
            else:
                of_year[row["company_number"]][row["fiscal_year_end"]].add(unit)
    for row in profit_rows:
        if is_currency(row["unit"]):
            of_year[row["company_number"]][row["fiscal_year_end"]].add(row["unit"])
    by_currencies: dict[str, str] = {}
    for company, years in of_year.items():
        currencies = sorted({unit for units in years.values() for unit in units})
        if len(currencies) > 1:
            by_currencies[company] = "values in " + "; ".join(f"{unit} {min(ends)} to {max(ends)} ({len(ends)})" for unit, ends in ((unit, [end for end, units in years.items() if unit in units]) for unit in currencies))
    counted: dict[str, dict[str, str]] = defaultdict(dict)
    for company, found in other_unit.items():
        counted[company]["M3"] = "; ".join(found[:3])
    for company, found in set_aside.items():
        counted[company]["M4"] = f"{len(found)} values set aside; for example {found[0]}"
    return {company: "; ".join(found) for company, found in not_a_currency.items()}, by_currencies, dict(counted)


def dollar_gaps(rows, rates: dict) -> dict[str, list[str]]:
    """{company: [the values that cannot be converted into U.S. dollars, as text]} for rows with company_number, fiscal_year_end, unit and, where they have them, item and period_start ('' or absent for a value at
    a date). A value of a money unit can be converted if its unit is a currency and the rates (exchange_rates.load) hold that currency for its date, or for every month of its period. Pure."""
    known: dict[tuple, bool] = {}
    gaps: dict[str, list[str]] = defaultdict(list)
    for row in rows:
        unit = row["unit"]
        if unit == "USD" or not is_a_money_unit(unit):
            continue
        key = (unit, row.get("period_start") or "", row["fiscal_year_end"])
        if key not in known:
            known[key] = is_currency(unit) and (EXCHANGE.factor_over(rates, unit, "USD", key[1], key[2]) if key[1] else EXCHANGE.factor_at(rates, unit, "USD", key[2])) is not None
        if not known[key]:
            gaps[row["company_number"]].append(f"{row.get('item', 'profit')}, fiscal year end {row['fiscal_year_end']}: {unit}")
    return dict(gaps)


def decision_of(company: str, profits: dict, rows: list, set_aside: list, outcomes: list, rates: dict, left_out_text: str) -> tuple[str, str, dict]:
    """(PUT_BACK or STAYS, the reason, counts) for one listed company under the rules of entry 474. Pure.
    profits: {fiscal year end: (profit, unit, method, date filed, form, first day, report)} as find_company_profit.profit_by_year gives it; rows, set_aside, outcomes: as find_item_values.item_values gives them
    (rows: fiscal year end, item, value, unit, ..., first day at index 11); left_out_text: the outcome of a fiscal year end that stage 6 left out."""
    left = {outcome[0] for outcome in outcomes if outcome[1] == left_out_text}
    ends = (set(profits) | {row[0] for row in rows}) - left
    currencies = sorted({profits[end][1] for end in ends if end in profits and is_currency(profits[end][1])} | {row[3] for row in rows if is_currency(row[3])})
    value_rows = [{"company_number": company, "fiscal_year_end": end, "unit": profits[end][1], "period_start": profits[end][5], "item": "profit"} for end in sorted(ends) if end in profits] + \
                 [{"company_number": company, "fiscal_year_end": row[0], "unit": row[3], "period_start": row[11], "item": row[1]} for row in rows]
    gaps = dollar_gaps(value_rows, rates).get(company, [])
    aside = [f"{row[1]}, fiscal year end {row[0]}: {row[2]:.2f} {row[3]}" for row in set_aside]
    counts = {"fiscal_year_ends_with_a_value": len(ends), "currencies": " ".join(currencies), "values_set_aside_by_stage_6": len(aside), "values_without_a_rate_into_US_dollars": len(gaps),
              "example_of_a_value_that_cannot_be_converted": (aside + gaps + [""])[0]}
    if not ends:
        return STAYS, "R6: no fiscal year end with values that can be true together", counts
    if len(currencies) > 1 and (aside or gaps):
        return STAYS, f"R1 or R3: values in {len(currencies)} currencies, and {len(aside) + len(gaps)} values cannot be converted", counts
    reason = "values in one currency" if len(currencies) <= 1 else f"values in {len(currencies)} currencies, every one of which can be converted into U.S. dollars"
    return PUT_BACK, reason + (f"; {len(aside)} values that cannot be converted are set aside and flagged" if aside else ""), counts


def rule_no_row(profit_rows, item_rows, outcome_rows) -> dict[str, str]:
    """{company: evidence} for rule R6: the companies of which stage 6 left out a fiscal year end and whose every fiscal year end, of the profit table and of the item table, is one that stage 6 left out. Pure.
    profit_rows, item_rows: rows with company_number and fiscal_year_end. outcome_rows: the rows of stage 6's table of fiscal years corrected or left out (company_number, fiscal_year_end, outcome, contradictions).
    The item table holds no value for a fiscal year end that was left out, so a company with any row in it has a fiscal year end that was not left out."""
    left_out: dict[str, dict[str, str]] = defaultdict(dict)
    for row in outcome_rows:
        if row["outcome"].startswith("left out"):
            left_out[row["company_number"]][row["fiscal_year_end"]] = row["contradictions"]
    ends: dict[str, set[str]] = defaultdict(set)
    for rows in (profit_rows, item_rows):
        for row in rows:
            if row["company_number"] in left_out:
                ends[row["company_number"]].add(row["fiscal_year_end"])
    return {company: "; ".join(f"fiscal year end {end}: {what}" for end, what in sorted(by_end.items())) for company, by_end in left_out.items() if ends[company] <= set(by_end)}


def rule_no_scale(text_rows) -> dict[str, str]:
    """{company: evidence} for rule R7: the companies with a value of an item of NO_SCALE_ITEMS that is printed and has no level in units in the long table of report text. Pure."""
    found: dict[str, list[str]] = defaultdict(list)
    for row in text_rows:
        if row["item"] in NO_SCALE_ITEMS and row["number_with_its_sign"] != "" and row["value_in_units"] == "":
            found[row["company_number"]].append(f"{NO_SCALE_ITEMS[row['item']]} {row['year']} printed {row['number_with_its_sign']}")
    return {company: f"{len(values)} values of measures without a scale, for example {values[0]}" for company, values in found.items()}


def rule_near_zero_equity(company_rows) -> dict[str, str]:
    """{company: evidence} for rule R8 (2026-12-01, entry 490): the companies with a row of the company table whose equity was placed from report text (column values_read_from_report_text names C03)
    and is below EQUITY_FRACTION of the row's total assets in size. Pure."""
    found: dict[str, list[str]] = defaultdict(list)
    for row in company_rows:
        if "C03" not in row.get("values_read_from_report_text", "").split() or not row["C02_total_assets"] or not row["C03_equity"]:
            continue
        assets, equity = float(row["C02_total_assets"]), float(row["C03_equity"])
        if assets != 0 and abs(equity) < EQUITY_FRACTION * abs(assets):
            found[row["company_number"]].append(f"{row['fiscal_year_end']}: equity {equity:.2f} against total assets {assets:.2f}")
    return {company: f"{len(rows)} fiscal years with an equity placed from report text below a thousandth of total assets, for example {rows[0]}" for company, rows in found.items()}


def table(path: Path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle, delimiter="\t")):
            if number >= MAX_ROWS:
                raise ValueError(f"{path.name} has more rows than MAX_ROWS")
            yield row


def read_list(path: Path = LIST) -> dict[str, dict[str, str]]:
    """{company number: its row} of the list; an absent file is an empty list."""
    return {row["company_number"]: row for row in table(path)} if path.is_file() else {}


def new_rows(found: dict[str, tuple[str, str, str]], listed: dict[str, dict], now: str) -> list[dict[str, str]]:
    """The rows to add: the companies found that the list does not hold, in the order of their numbers. found: {company: (rule, evidence, table it was found in)}. Pure."""
    return [{"company_number": company, "rule": rule, "evidence": evidence, "found_on": now, "found_in": source, "ordered_in": ORDER_OF.get(rule, ORDER)}
            for company, (rule, evidence, source) in sorted(found.items(), key=lambda pair: int(pair[0])) if company not in listed]


def command_find(arguments: argparse.Namespace) -> int:
    list_path, profit_path, item_path, set_aside_path, outcomes_path = Path(arguments.list), Path(arguments.profit_table), Path(arguments.item_table), Path(arguments.set_aside_table), Path(arguments.outcomes_table)
    name_of = lambda path: str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else path.name
    listed = read_list(list_path)
    rates = EXCHANGE.load(Path(arguments.rates_folder))
    by_profit = rule_profit(table(profit_path))
    found: dict[str, tuple[str, str, str]] = {}
    by_unit, by_currencies, counted, not_convertible = ({}, {}, {}, {})
    if item_path.is_file():
        by_unit, by_currencies, counted = rules_of_the_items(table(item_path), table(profit_path), table(set_aside_path) if set_aside_path.is_file() else ())
        # Since 2026-12-01 12:47 (entry 474) R1 and R3 hold only for a company with a value that cannot be converted: a value that stage 6 set aside, or a value without a rate into U.S. dollars.
        for row in (table(set_aside_path) if set_aside_path.is_file() else ()):
            not_convertible.setdefault(row["company_number"], []).append(f"{row['item']}, fiscal year end {row['fiscal_year_end']}: {row['value']} {row['unit']} (set aside by stage 6)")
        for company, gaps in dollar_gaps(itertools.chain(table(profit_path), table(item_path)), rates).items():
            not_convertible.setdefault(company, []).extend(gaps)
        evidence_of = lambda company, text: f"{text}; {len(not_convertible[company])} values cannot be converted, for example {not_convertible[company][0]}"
        for company, evidence in by_profit.items():
            if company in not_convertible:
                found[company] = (RULE_PROFIT_UNCONVERTIBLE, evidence_of(company, evidence), name_of(profit_path))
        for company, evidence in by_currencies.items():
            if company in not_convertible:
                found.setdefault(company, (RULE_CURRENCIES_UNCONVERTIBLE, evidence_of(company, evidence), name_of(item_path) + " and " + profit_path.name))
        if not set_aside_path.is_file():
            print(f"note | the table of values set aside is not on disk (an item table written before 2026-11-30 22:00 has none) | {set_aside_path.name}")
        without_a_row = rule_no_row(table(profit_path), table(item_path), table(outcomes_path)) if outcomes_path.is_file() else {}
        for company, evidence in without_a_row.items():
            found.setdefault(company, (RULE_NO_ROW, evidence, name_of(outcomes_path)))
    else:
        without_a_row = {}
        print(f"note | the item table is not on disk, so the rules R2 and R3 and the counts M3 and M4 were not looked at | {item_path.name}")
    # R7 (2026-12-01, entries 482 and 483). Moved below the else of the item table on 2026-12-01 at 20:08 (entry 488): from 17:39 it stood between the if and its else, which made that else the else of
    # R7's loop; Python runs a loop's else when the loop ends, so every run printed the note that the item table is not on disk and set R6's companies to none after they had been added to the list's candidates.
    text_values_path = Path(arguments.text_values_table)
    without_a_scale = rule_no_scale(table(text_values_path)) if text_values_path.is_file() else {}
    for company, evidence in without_a_scale.items():
        found.setdefault(company, (RULE_NO_SCALE, evidence, name_of(text_values_path)))
    company_table_path = Path(arguments.company_table)   # R8 (2026-12-01 at 21:12, entry 490)
    near_zero = rule_near_zero_equity(table(company_table_path)) if company_table_path.is_file() else {}
    for company, evidence in near_zero.items():
        found.setdefault(company, (RULE_NEAR_ZERO_EQUITY, evidence, name_of(company_table_path)))
    additions = new_rows(found, listed, time.strftime("%Y-%m-%d %H:%M"))
    only_other = [company for company in by_currencies if company not in by_profit]
    print(f"found | R1, profit in more than one currency over the fiscal years | companies {len(by_profit)} | of them with a value that cannot be converted (the rule holds) {sum(1 for company in by_profit if company in not_convertible)} | "
          f"of those not yet in the list {sum(1 for company in by_profit if company in not_convertible and company not in listed)}")
    print(f"found | R3, money values in more than one currency over the fiscal years, outside R1 | companies {len(only_other)} | of them with a value that cannot be converted (the rule holds) {sum(1 for company in only_other if company in not_convertible)} | "
          f"of those not yet in the list {sum(1 for company in only_other if company in not_convertible and company not in listed)}")
    for company in sorted(only_other, key=int):
        if company in not_convertible and company not in listed:
            print(f"found | R3 | company {company} | {found[company][1]}")
    print(f"counted, the company stays (entry 474) | R2, a purchase obligation in a unit that is no currency, set aside and flagged | companies {len(by_unit)}")
    for kind, what in (("M4", "R4, a money value only in another currency than its row's that stage 6 could not convert, set aside and flagged"), ("M3", "R5, another money item in a unit that is no currency")):
        print(f"counted, the company stays (entry 474) | {what} | companies {sum(1 for kinds in counted.values() if kind in kinds)}")
    print(f"found | R6, every fiscal year end left out by stage 6, so that the company has no row | companies {len(without_a_row)} | of them not yet in the list {sum(1 for company in without_a_row if company not in listed)}")
    for company, evidence in sorted(without_a_row.items(), key=lambda pair: int(pair[0])):
        if company not in listed:
            print(f"found | R6 | company {company} | {evidence}")
    print(f"found | R7, a measure value read from report text without a scale that the files on disk establish | companies {len(without_a_scale)} | of them not yet in the list {sum(1 for company in without_a_scale if company not in listed)}")
    print(f"found | R8, an equity placed from report text below a thousandth of total assets | companies {len(near_zero)} | of them not yet in the list {sum(1 for company in near_zero if company not in listed)}")
    for company, evidence in sorted(near_zero.items(), key=lambda pair: int(pair[0])):
        if company not in listed:
            print(f"found | R8 | company {company} | {evidence}")
    print(f"list | {list_path.name} | rows before {len(listed)} | rows to add {len(additions)} | rows of the list that these tables do not show under a rule (the command find never takes a row out; see the command review) {sum(1 for company in listed if company not in found)}")
    if not arguments.write:
        print("dry run | nothing was written; pass --write to add the new companies to the list")
        return 0
    if additions or not list_path.is_file():
        is_new = not list_path.is_file()
        with open(list_path, "a", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=LIST_COLUMNS, delimiter="\t", lineterminator="\n")
            if is_new:
                writer.writeheader()
            writer.writerows(additions)
    print(f"written | {list_path.name} | rows now {len(listed) + len(additions)}")
    return 0


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def without_listed(lines: list[str], listed: set[str]) -> tuple[list[str], int]:
    """(the lines of a tab-separated table without the rows whose first cell is a listed company; the number of rows taken out). The first line is the header and stays. Pure."""
    kept = [lines[0]] + [line for line in lines[1:] if line.split("\t", 1)[0] not in listed]
    return kept, len(lines) - len(kept)


def command_take_out(arguments: argparse.Namespace) -> int:
    list_path, company_list, splits_folder = Path(arguments.list), Path(arguments.company_list), Path(arguments.splits_folder)
    listed = set(read_list(list_path))
    with open(company_list, encoding="utf-8", newline="") as handle:
        lines = handle.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    kept, taken = without_listed(lines, listed)
    print(f"list of companies | {company_list.name} | rows {len(lines) - 1} | of companies left out {taken} | rows without them {len(kept) - 1}")
    if taken and not arguments.overwrite:
        print("dry run | nothing was written; pass --overwrite to write the list of companies without them and to take them out of the master split")
    elif taken:
        now = time.strftime("%Y-%m-%d %H.%M")
        earlier = company_list.with_name(f"{company_list.stem} (as it stood until {now}, with the {taken} companies that were then taken out as left out; superseded).tsv")
        record_file = company_list.with_name(company_list.name + " record.json")
        earlier_sha = sha256_of(company_list)
        company_list.rename(earlier)
        if record_file.is_file():
            record_file.rename(earlier.with_name(earlier.name + " record.json"))
        with open(company_list, "w", encoding="utf-8", newline="") as handle:
            handle.write("\n".join(kept) + "\n")
        record = {"what": "the list of companies of stage 1 without the companies of the list of companies left out; the rows that stay are unchanged", "table": company_list.name, "rows": len(kept) - 1, "sha256": sha256_of(company_list),
                  "rows_taken_out": taken, "earlier_table": earlier.name, "earlier_sha256": earlier_sha, "list_of_companies_left_out_sha256": sha256_of(list_path), "decided_by": TAKE_OUT_DECIDED_BY,
                  "code": Path(__file__).name, "code_sha256": sha256_of(Path(__file__)), "written": time.strftime("%Y-%m-%dT%H:%M:%S")}
        record_file.write_text(json.dumps(record, indent=1), encoding="utf-8")
        print(f"written | {company_list.name} | rows {len(kept) - 1} | the earlier table is kept as | {earlier.name}")
    spec = importlib.util.spec_from_file_location("split_tool", Path(__file__).resolve().parent / "split_tool.py")
    split_tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(split_tool)
    if not (splits_folder / arguments.split_name / "units.csv").is_file():
        print(f"split | {arguments.split_name} | no units file under {splits_folder.name}; nothing to take out")
        return 0
    return split_tool.command_take_out(argparse.Namespace(splits_folder=str(splits_folder), split_name=arguments.split_name, list=str(list_path), unit_column="company_number", delimiter="\t",
                                                          reason=TAKE_OUT_REASON, decided_by=TAKE_OUT_DECIDED_BY, overwrite=arguments.overwrite)) if arguments.overwrite else \
        print(f"split | {arguments.split_name} | units of the split that are companies left out | {len(listed & set(split_tool.read_sides(splits_folder / arguments.split_name)))}") or 0


def command_review(arguments: argparse.Namespace) -> int:
    """Apply the rules of entry 474 to every company of the list, from the SEC's file (see the program's text)."""
    items = load_tool("find_item_values")
    rates = EXCHANGE.load(Path(arguments.rates_folder))
    totals = items.commitment_totals_of(Path(arguments.commitment_tags))
    listed = read_list(Path(arguments.list))
    archive = zipfile.ZipFile(Path(arguments.archive))
    members = {name[3:13].lstrip("0"): name for name in archive.namelist() if name.startswith("CIK") and name.endswith(".json")}
    results = []
    for company in sorted(listed, key=int):
        member = members.get(company)
        if member is None:
            results.append({"company_number": company, "rule_in_the_list": listed[company]["rule"][:2], "outcome": STAYS, "reason": "no file of tagged facts"})
            continue
        if archive.getinfo(member).file_size > items.MAX_MEMBER_BYTES:
            raise ValueError(f"{member} is larger than MAX_MEMBER_BYTES")
        facts = json.loads(archive.read(member)).get("facts", {})
        profits = items.PROFIT.profit_by_year(facts)
        rows, set_aside, outcomes = items.item_values(facts, totals, items.FALLBACK, True, rates)
        outcome, reason, counts = decision_of(company, profits, rows, set_aside, outcomes, rates, items.LEFT_OUT_ROW)
        results.append({"company_number": company, "rule_in_the_list": listed[company]["rule"][:2], "outcome": outcome, "reason": reason, **counts})
    by_rule = Counter((row["rule_in_the_list"], row["outcome"]) for row in results)
    print(f"review | companies of the list {len(listed)} | put back {sum(1 for row in results if row['outcome'] == PUT_BACK)} | stay out {sum(1 for row in results if row['outcome'] == STAYS)}")
    for (rule, outcome), count in sorted(by_rule.items()):
        print(f"review | rule in the list {rule} | {outcome} | {count}")
    for reason, count in Counter(row["reason"].split(":")[0] if row["outcome"] == STAYS else row["reason"].split(";")[0] for row in results).most_common():
        print(f"review | reason | {reason} | {count}")
    if not arguments.write:
        print("dry run | nothing was written; pass --write to write the table of the review")
        return 0
    out = Path(arguments.out_folder)
    out.mkdir(parents=True, exist_ok=True)
    target = out / f"review of the list under the rules of 2026-12-01 12.47, run of {time.strftime('%Y-%m-%d %H.%M')}.tsv"
    with open(target, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=REVIEW_COLUMNS, delimiter="\t", lineterminator="\n", restval="")
        writer.writeheader()
        writer.writerows(results)
    print(f"written | {target} | rows {len(results)} | SHA-256 begins {sha256_of(target)[:16]}")
    return 0


def command_put_back(arguments: argparse.Namespace) -> int:
    """Take the companies that a review table marks PUT_BACK out of the list and put them back into the list of companies and the master split (see the program's text)."""
    list_path, company_list, full_list, splits_folder, other = Path(arguments.list), Path(arguments.company_list), Path(arguments.full_company_list), Path(arguments.splits_folder), Path(arguments.out_folder)
    review = Path(arguments.review_table)
    listed = read_list(list_path)
    marked = [row for row in table(review) if row["outcome"] == PUT_BACK]
    back = [row["company_number"] for row in marked if row["company_number"] in listed]
    print(f"review table | {review.name} | rows marked put back {len(marked)} | of them in the list now {len(back)} | the list has {len(listed)} rows, {len(listed) - len(back)} after the put-back")
    if not back:
        print("nothing to put back")
        return 0
    if not arguments.overwrite:
        print("dry run | nothing was written; pass --overwrite to write the list without them, the list of companies with them, and to put them back into the master split")
        return 0
    now = time.strftime("%Y-%m-%d %H.%M")
    other.mkdir(parents=True, exist_ok=True)
    going = set(back)
    with open(list_path, encoding="utf-8", newline="") as handle:
        lines = [line for line in handle.read().split("\n") if line]
    kept_list = other / f"{list_path.stem} (as it stood until {now}, with the {len(back)} companies that were then put back; superseded).tsv"
    kept_list.write_text("\n".join(lines) + "\n", encoding="utf-8")
    remaining = [lines[0]] + [line for line in lines[1:] if line.split("\t", 1)[0] not in going]
    list_path.write_text("\n".join(remaining) + "\n", encoding="utf-8")
    still = set(read_list(list_path))
    print(f"written | {list_path.name} | rows {len(remaining) - 1} | the earlier list is kept as | {kept_list.relative_to(PROJECT) if kept_list.is_relative_to(PROJECT) else kept_list.name}")
    with open(full_list, encoding="utf-8", newline="") as handle:
        full_lines = [line for line in handle.read().split("\n") if line]
    rebuilt, without = without_listed(full_lines, still)
    earlier = company_list.with_name(f"{company_list.stem} (as it stood until {now}, before {len(back)} companies were put back; superseded).tsv")
    record_file = company_list.with_name(company_list.name + " record.json")
    earlier_sha = sha256_of(company_list)
    company_list.rename(earlier)
    if record_file.is_file():
        record_file.rename(earlier.with_name(earlier.name + " record.json"))
    company_list.write_text("\n".join(rebuilt) + "\n", encoding="utf-8")
    record = {"what": "the list of companies of stage 1: the full list kept on 2026-11-30 without the companies that stay in the list of companies left out; the rows are unchanged", "table": company_list.name, "rows": len(rebuilt) - 1,
              "sha256": sha256_of(company_list), "full_list": full_list.name, "full_list_sha256": sha256_of(full_list), "rows_of_listed_companies_left_out": without, "earlier_table": earlier.name, "earlier_sha256": earlier_sha,
              "companies_put_back": len(back), "review_table": review.name, "review_table_sha256": sha256_of(review), "list_of_companies_left_out_sha256": sha256_of(list_path), "decided_by": PUT_BACK_DECIDED_BY,
              "code": Path(__file__).name, "code_sha256": sha256_of(Path(__file__)), "written": time.strftime("%Y-%m-%dT%H:%M:%S")}
    record_file.write_text(json.dumps(record, indent=1), encoding="utf-8")
    print(f"written | {company_list.name} | rows {len(rebuilt) - 1} | the earlier table is kept as | {earlier.name}")
    put_list = other / f"companies put back on {now}.tsv"
    with open(put_list, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["company_number", "rule_in_the_list", "reason"])
        for row in marked:
            if row["company_number"] in going:
                writer.writerow([row["company_number"], row["rule_in_the_list"], row["reason"]])
    split_tool = load_tool("split_tool")
    if not (splits_folder / arguments.split_name / "units.csv").is_file():
        print(f"split | {arguments.split_name} | no units file under {splits_folder.name}; nothing to put back")
        return 0
    return split_tool.command_put_back(argparse.Namespace(splits_folder=str(splits_folder), split_name=arguments.split_name, list=str(put_list), unit_column="company_number", delimiter="\t",
                                                          reason=PUT_BACK_REASON, decided_by=PUT_BACK_DECIDED_BY, overwrite=True))


def command_show(arguments: argparse.Namespace) -> int:
    listed = read_list(Path(arguments.list))
    by_rule = Counter(row["rule"] for row in listed.values())
    print(f"list | {Path(arguments.list).name} | companies {len(listed)}")
    for rule, count in sorted(by_rule.items()):
        print(f"list | {rule} | {count}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("find", "show", "take-out", "review", "put-back"):
        sub = commands.add_parser(name)
        sub.add_argument("--list", default=str(LIST), help="another path only in tests")
        if name in ("find", "review"):
            sub.add_argument("--rates-folder", default=str(EXCHANGE.FOLDER), help="the folder of the BIS's exchange rates by the month; another path only in tests")
        if name == "review":
            sub.add_argument("--write", action="store_true", help="write the table of the review; without it nothing is written")
            sub.add_argument("--archive", default=str(PROJECT / "Data downloads" / "SEC company facts" / "companyfacts.zip"), help="another path only in tests")
            sub.add_argument("--commitment-tags", default=str(PROJECT / "Processed data" / "Commitments" / "commitment tags.tsv"), help="another path only in tests")
        if name in ("review", "put-back"):
            sub.add_argument("--out-folder", default=str(OTHER_FOLDER), help="another path only in tests")
        if name == "put-back":
            sub.add_argument("--review-table", required=True, help="a table written by the command review")
            sub.add_argument("--overwrite", action="store_true", help="write the list, the list of companies and the units of the split; without it nothing is written")
            sub.add_argument("--company-list", default=str(COMPANY_LIST), help="another path only in tests")
            sub.add_argument("--full-company-list", default=str(FULL_COMPANY_LIST), help="the full list of companies of stage 1 as it was kept before any company was taken out")
            sub.add_argument("--splits-folder", default=str(SPLITS_FOLDER), help="another path only in tests")
            sub.add_argument("--split-name", default="master")
        if name == "take-out":
            sub.add_argument("--overwrite", action="store_true", help="write the list of companies and the units of the split without the companies left out; without it nothing is written")
            sub.add_argument("--company-list", default=str(COMPANY_LIST), help="another path only in tests")
            sub.add_argument("--splits-folder", default=str(SPLITS_FOLDER), help="another path only in tests")
            sub.add_argument("--split-name", default="master")
        if name == "find":
            sub.add_argument("--write", action="store_true", help="add the new companies to the list; without it nothing is written")
            sub.add_argument("--profit-table", default=str(PROFIT_TABLE), help="another path only in tests")
            sub.add_argument("--item-table", default=str(ITEM_TABLE), help="another path only in tests")
            sub.add_argument("--text-values-table", default=str(TEXT_VALUES_TABLE), help="the long table of values from report text, for rule R7; another path only in tests")
            sub.add_argument("--company-table", default=str(COMPANY_TABLE), help="the company table by fiscal year, for rule R8 (added 2026-12-01 at 21:12); another path only in tests")
            sub.add_argument("--set-aside-table", default=str(SET_ASIDE_TABLE), help="stage 6's table of values in another unit than the row's currency; another path only in tests")
            sub.add_argument("--outcomes-table", default=str(OUTCOMES_TABLE), help="stage 6's table of fiscal years corrected or left out; another path only in tests")
    arguments = parser.parse_args(argv)
    return {"find": command_find, "show": command_show, "take-out": command_take_out, "review": command_review, "put-back": command_put_back}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main())
