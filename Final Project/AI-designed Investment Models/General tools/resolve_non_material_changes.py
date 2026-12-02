#!/usr/bin/env python3
"""Forms of the company measures and of the economy measures in which known non-material changes are taken out, estimated or flagged (stage 16 of `Data collection pipeline.md`, second and third step).

Written by the AI (Claude Fable 5.2) on 2026-12-02 at the student's authorization of 16:37:43 that day (decision record, entry 533): "I authorize you to extend or update the pipeline to include sections or
modules for resolving all currently known non-material changes so that companies or businesses and economic information values reflect changes to the underlying measured idea or concept. Ideally, changes to
exchange rates, accounting rules,  filing terminologies, filing tags, etc. should not affect the numeric representation or model interpretation of any measure. If you believe such a reconciliation is
impossible, take note and explain."
A non-material change, in the student's words (the notebook, cell 38): a change that does "not indicate a real change to the underlying business or economic characteristic that the measure quantifies".
Every rule below is the AI's and is written out so that it can be judged; the student has not ruled on them. The parameters stand in `Non-material changes settings.tsv` (in git), so that they can be
changed without a change of this program. No table of the earlier stages is changed: the forms are NEW tables beside them, joined to them by the columns that name a row.
A missing value is an empty cell, never a zero (the student's ruling of 16:37:43, entry 533): no form below is built from a value that was not found, and a state column beside it says why it is empty.

Command companies  ->  `Processed data/Non-material changes/company measures adjusted for non-material changes.tsv`: one row for each row of
  `Processed data/Tables of measures/company measures by fiscal year.tsv`, in its order, named by company_number and fiscal_year_end. What each kind of change gets (the kinds are those of the AI's note
  of 2026-12-02 on non-material changes, section 4, and of `Measures catalogue.md`, section 6):
  1  A company changes its reporting currency.  currency_compared_with_the_row_before flags the first row in a new currency. Every money level also stands in ONE unit that no choice of currency moves (2, 3).
     The change from the year before is taken inside one report, where both years stand in one currency (8).
  2  Exchange rates move dollar levels.  Every money level also stands in U.S. dollars at ONE exchange rate for all years: the mean of the BIS's monthly average rates of the base year (the setting base year).
  3  Inflation.  The same column puts the level at the prices of the base year, with the consumer price index of the area that issues the row's currency (`price_indexes.py`): a value at a date by the
     index of its month, a value of a period by the indexes of its months. Column <level>_usd_at_the_prices_and_rate_of_the_base_year.
     A level whose currency has no rate in the base year or no price index for its months gets no value; levels_without_an_adjusted_value names it and says why.
  4  The lease rule of 2019.  rule_leases_on_the_balance_sheet says where the row stands against the company's first annual report with the tags of the rule (`comparatives_from_reports.py`).
     Without leases: H03_total_liabilities_without_lease_liabilities, C02_total_assets_without_lease_assets, C17_ and C18_ likewise: before the rule the totals as reported, under the rule the totals
     less the lease liability and the right-of-use asset that the row's report tags. lease_adjustment says what was taken out, or why nothing could be.
     The lease liability before the rule: NO ESTIMATE is made (changed on 2026-12-02 at the student's order, decision record, entry 559; until then the future minimum payments times a lease ratio stood here,
     and total liabilities with that estimate). A report before the rule did not have to state an operating lease liability, so the measure is absent there: not zero, and not guessed.
     C09_operating_lease_liability_state says for each row whether the liability is stated, absent because the row lies before the rule, or unknown. What a report before the rule did state, the future
     minimum payments under operating leases, stands in the company table (C09_future_minimum_operating_lease_payments).
     Cash from operations: international standards moved the repayment of lease liabilities from the operating to the financing cash flows; C04_cash_from_operations_on_the_basis_before_the_lease_rule
     takes the tagged payments out again for such a row (U.S. standards left the payments of operating leases in cash from operations: the AI's memory, not read at a source).
  5, 6  Other accounting rules (revenue of 2018; equity investments at fair value, 2018; expected credit losses, 2020 to 2023; IFRS 9; IFRS 17; long-duration insurance contracts).
     One column per rule, rule_<name>, with the same four states as for leases. The effect of these rules on a LEVEL is not taken out: the files on disk hold no figure for it (see section 20 of the
     pipeline document). The change from the year before inside one report (8) is free of it where the company applied the rule to both years of the report.
  7  A switch between U.S. and international standards.  standards_of_the_row and standards_compared_with_the_row_before. No conversion exists; the change inside one report (8) is taken under one set of standards.
  8  Restatements.  <item>_change_from_the_year_before_in_the_same_report: (this year - the year before) / |the year before|, both as the row's own report states them under ONE tag, flows per day of
     their periods; and <item>_real_change_..., the same with the year before put at the prices of this year. values_of_the_year_before_restated_in_this_report lists the items whose figure for the year
     before differs, in this report, from the figure that the row before holds (first published), by more than the setting restatement tolerance, with the ratio; where the two figures stand under two tags the entry says so, because
     the difference may then come from the tag.
  9  Switches of tags or methods.  items_under_another_tag_or_method_than_the_row_before; the change inside one report (8) uses one tag for both years, and a pair under two tags is left empty and named
     in pairs_under_two_tags.
  10 The length and the end of the fiscal year.  days_of_the_period; every adjusted flow is put per 365 days (a year of 53 weeks counts 371 days); C14, C15 and B02, which divide a flow by a balance,
     also stand per 365 days; fiscal_year_end_compared_with_the_row_before flags a row that does not end a year after the row before.
  11 Share splits.  An annual report restates the share counts of the year before for a split (the weighted average always under U.S. standards, by the AI's memory). The ratio of the count of the year
     before in this report to the count that the row before holds is the factor of the split (or of a stock dividend or a correction). Share counts are multiplied along the chain of these ratios to
     the basis of the latest report that the chain reaches: columns <count>_on_the_basis_of_a_later_report, share_count_factor_to_that_basis, share_count_basis_fiscal_year_end. A ratio within the
     setting share count tolerance of 1 counts as 1 (rounding). Where a report states no count of the year before, the chain ends there and the basis says so.
  12, 13  Dividends in price changes; scales of values read from report text: nothing is needed here (both outcomes are kept; the scale rules are those of stage 14).
Command economies  ->  `Processed data/Non-material changes/economy measures with their periods and changes.tsv`: one row for each row of `Processed data/Tables of measures/economy measures.tsv`, in its order.
  14 Revisions.  fetched_on: the day on which the file of the value was downloaded (its vintage). Every value of one series comes from one file, so no revision lies between two values of a series.
     What a model may not know at the time (a value published later than the month it describes) is a question of the presentation to the models, not of this table.
  The time window.  period_first_day, period_last_day and period_basis. A year of the IMF's World Economic Outlook is a fiscal year for some areas: the file's notes name the months of the reporting year and,
     for some, the rule by which a fiscal year is filed under a calendar year (reporting_years). Where both are stated the days are those of the fiscal year; where only the months are stated the days are
     those of the calendar year and period_basis says that they may be off. No other file on disk states a reporting year.
  15, and units and currencies.  kind_of_series; value_a_year_before and change_from_a_year_before: for a level or an index the relative change, which is free of
     the unit, the currency, the scale and the reference year of the series; for a share of GDP or a rate the difference in percentage points. real_change_from_a_year_before, for a series at current
     prices: the same with the year before put at the consumer prices of this period (the index of the economy; `price_indexes.py`).
  16 Breaks in series.  Not handled here: see section 20 of the pipeline document for what the files say.
Command settings  ->  prints the settings as read, and any problem with the file.

Bounds: the company table, the table of item values and the two tables of `comparatives_from_reports.py` are read one company at a time (each must list its companies in rising order of their number);
the economy table is read row by row, with one series in memory at a time; at most MAX_ROWS rows of a table are read.
Run:  python -I -B "General tools/resolve_non_material_changes.py" companies|economies|settings [--overwrite]        Output: labels and data only.
"""
from __future__ import annotations

import argparse
import calendar
import csv
import datetime as dt
import gzip
import hashlib
import importlib.util
import io
import json
import re
import statistics
import sys
import time
from pathlib import Path
from xml.etree import ElementTree

PROJECT = Path(__file__).resolve().parent.parent
TOOLS = Path(__file__).resolve().parent
TABLES = PROJECT / "Processed data" / "Tables of measures"
COMPANY_TABLE = TABLES / "company measures by fiscal year.tsv"
ECONOMY_TABLE = TABLES / "economy measures.tsv"
ITEM_VALUES = PROJECT / "Processed data" / "Company item values" / "item values by company and fiscal year.tsv.gz"
OUT_FOLDER = PROJECT / "Processed data" / "Non-material changes"
SETTINGS = PROJECT / "Non-material changes settings.tsv"
DOWNLOADS = PROJECT / "Data downloads"
MANIFEST = DOWNLOADS / "Download manifest.md"
ADJUSTED_NAME = "company measures adjusted for non-material changes.tsv"
LEGEND_NAME = "columns of the adjusted company table.tsv"
COMPANY_RECORD_NAME = "record of the adjusted company table.json"
ECONOMY_NAME = "economy measures with their periods and changes.tsv"
ECONOMY_RECORD_NAME = "record of the economy table with periods and changes.json"
MAX_ROWS = 5_000_000
MAX_SETTINGS_BYTES = 100_000
MAX_NOTES_BYTES = 20_000_000   # of a file of the IMF whose notes on the reporting year are read
SETTING_NAMES = ("base year", "share count tolerance", "restatement tolerance", "a single missing month of a price index")   # until 2026-12-02 also two bounds of a lease ratio, for an estimate that the student ordered out (entry 559)
GAP_CHOICES = ("interpolate", "leave out")   # the values of the last setting: fill one missing month of a price index between two months that have one (and flag every row that uses it), or leave it missing
LEASE_RULE = "leases on the balance sheet"
LEASE_RULE_FIRST_DAY = "2019-01-01"   # a fiscal year that ends before this day is not under the lease rule unless the company adopted it early, and then its report has the rule's tags (the AI's memory of the rules' first years, not read at a source)
YEAR_AFTER = (350, 380)               # a row ends "a year after the row before" if its fiscal year end lies this many days after it (the length of a year fact in `find_item_values.py`)


def load(name: str):
    """Another program of this folder as a module, so that its lists and rules are used here unchanged."""
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return sys.modules[name]


EXCHANGE = load("exchange_rates")
PRICES = load("price_indexes")
COMPARATIVES = load("comparatives_from_reports")
BUILDER = load("build_measure_tables")

SHARE_COLUMNS = tuple((column, item) for column, item in BUILDER.LEVELS if item in BUILDER.SHARE_ITEMS)
MONEY_COLUMNS = (("C01_net_income", "C01"),) + tuple(BUILDER.MONEY_LEVELS) + (("C13_free_cash_flow", "C13"), ("B_net_interest_income", "B_net_interest_income (built)"))
ADJUSTED_SUFFIX = "_usd_at_the_prices_and_rate_of_the_base_year"
PER_YEAR_SUFFIX = "_per_365_days"
RATIOS_PER_YEAR = (("C14_return_on_assets", "C01"), ("C15_return_on_equity", "C01"), ("B02_net_interest_income_against_total_assets", "B_net_interest_income (built)"))   # a flow over a balance: the column, and the item whose period counts
CHANGE_COLUMNS = (("C01_net_income", "C01"), ("C02_total_assets", "C02"), ("C03_equity", "C03"), ("C04_cash_from_operations", "C04"), ("C05_share_pay", "C05"), ("C06_buybacks", "C06"), ("C07_capital_expenditure", "C07"),
                  ("C11_revenue", "C11"), ("C12_physical_assets", "C12"), ("H03_total_liabilities", "H03"), ("C17_current_liabilities", "C17"), ("C18_noncurrent_liabilities", "C18"), ("B_deposits", "B_deposits"),
                  ("B_net_interest_income_as_tagged", "B_net_interest_income"), ("I_premiums_earned", "I_premiums_earned"), ("I_claims_and_benefits", "I_claims_and_benefits"))
CHANGE_SUFFIX = "_change_from_the_year_before_in_the_same_report"
REAL_CHANGE_SUFFIX = "_real_change_from_the_year_before_in_the_same_report"
SHARE_CHAIN = ("C10_weighted_average_basic", "C10_weighted_average_diluted", "C10_balance_sheet_count", "C10_issued")   # the counts from which the ratio of a restatement is read, in this order
SHARE_BASIS_SUFFIX = "_on_the_basis_of_a_later_report"
RULE_COLUMNS = tuple((rule, "rule_" + re.sub(r"[^a-z0-9]+", "_", rule.lower()).strip("_")) for rule, _what, _patterns in COMPARATIVES.RULES)
RULE_STATES = ("before its first report", "its first report", "after its first report", "no report with its tags")   # of a row against the company's first annual report with the tags of a rule; the legend says so in full
B04_PARTS = (("short-term borrowings", ("B_short_term_borrowings",) + tuple(COMPARATIVES.ITEMS.SHORT_TERM_KINDS)), ("long-term debt due within a year", ("B_debt_due_within_a_year",)))   # the parts of B04 that count as nothing where the report tags none
LEASE_LEVELS = (("H03_total_liabilities_without_lease_liabilities", "date"), ("C02_total_assets_without_lease_assets", "date"), ("C17_current_liabilities_without_lease_liabilities", "date"),
                ("C18_noncurrent_liabilities_without_lease_liabilities", "date"),
                ("C04_cash_from_operations_on_the_basis_before_the_lease_rule", "C04"), ("C13_free_cash_flow_on_the_basis_before_the_lease_rule", "C04"))   # the built lease levels, and whose period each has ("date": a value at the fiscal year end)

LEASE_STATE_COLUMN = "C09_operating_lease_liability_state"   # since 2026-12-02 (the student's order of entry 559): the lease liability of a year before the rule is not estimated; this column says whether it is stated, absent or unknown
LEASE_STATES = ("stated", "absent: the row lies before the lease rule, and a report did not have to state the liability then",
                "unknown: under the lease rule by the company's tags, and no lease liability found for this year", "unknown: not known whether the row is under the lease rule")

KEY_COLUMNS = ("company_number", "side", "fiscal_year_end", "period_start", "report", "currency")
OUTPUT_COLUMNS = KEY_COLUMNS + (
    "base_year", "currency_compared_with_the_row_before", "standards_of_the_row", "standards_compared_with_the_row_before", "items_under_another_tag_or_method_than_the_row_before",
    "days_of_the_period", "fiscal_year_end_compared_with_the_row_before", "price_index_of_the_currency", "usd_for_one_unit_of_the_currency_at_the_rate_of_the_base_year",
    "price_factor_at_the_fiscal_year_end", "price_factor_over_the_period", "price_index_months_interpolated") \
    + tuple(column + ADJUSTED_SUFFIX for column, _item in MONEY_COLUMNS) + tuple(column + PER_YEAR_SUFFIX for column, _item in RATIOS_PER_YEAR) + ("levels_without_an_adjusted_value",) \
    + tuple(column for _rule, column in RULE_COLUMNS) + ("lease_adjustment", "lease_liability_taken_out", "lease_asset_taken_out") + tuple(column for column, _period in LEASE_LEVELS[:4]) \
    + (LEASE_STATE_COLUMN,) + tuple(column for column, _period in LEASE_LEVELS[4:]) + tuple(column + ADJUSTED_SUFFIX for column, _period in LEASE_LEVELS) \
    + ("C14_return_on_assets_without_lease_assets_per_365_days", "C16_equity_against_total_assets_without_lease_assets") \
    + tuple(column + suffix for column, _item in CHANGE_COLUMNS for suffix in (CHANGE_SUFFIX, REAL_CHANGE_SUFFIX)) + ("fiscal_year_end_before_in_the_same_report", "pairs_under_two_tags", "values_of_the_year_before_restated_in_this_report") \
    + ("share_count_restated_in_this_report_by", "share_count_factor_to_that_basis", "share_count_basis_fiscal_year_end") + tuple(column + SHARE_BASIS_SUFFIX for column, _item in SHARE_COLUMNS) \
    + ("B04_parts_not_found",)


# ---------------------------------------------------------------- settings

def read_settings(text: str | None) -> tuple[dict, list[str]]:
    """The settings from the text of `Non-material changes settings.tsv` (None: the file is absent), and the problems found. Pure.
    The file is a table with the columns setting and value (other columns are for the reader). With a problem nothing is built."""
    if text is None:
        return {}, ["is absent (it belongs in the variant folder and in git)"]
    lines = [line.rstrip("\r") for line in text.lstrip("﻿").split("\n") if line.strip()]
    header = lines[0].split("\t") if lines else []
    if "setting" not in header or "value" not in header:
        return {}, ["has no heading with the columns setting and value"]
    raw, problems = {}, []
    for line in lines[1:]:
        cells = dict(zip(header, [cell.strip() for cell in line.split("\t")]))
        if cells.get("setting", "") in raw:
            problems.append(f"has two rows for the setting {cells['setting']}")
        raw[cells.get("setting", "")] = cells.get("value", "")
    settings: dict = {}
    for name in SETTING_NAMES:
        if name not in raw:
            problems.append(f"has no row for the setting {name}")
            continue
        if name == "a single missing month of a price index":
            if raw[name] in GAP_CHOICES:
                settings[name] = raw[name]
            else:
                problems.append(f"says {name} '{raw[name]}'; allowed: " + " or ".join(GAP_CHOICES))
            continue
        try:
            settings[name] = int(raw[name]) if name == "base year" else float(raw[name])
        except ValueError:
            problems.append(f"says {name} '{raw[name]}', which is no number")
    if "base year" in settings and not 1990 <= settings["base year"] <= 2025:
        problems.append(f"says base year {settings['base year']}; allowed: a year from 1990 to 2025")
    for name in ("share count tolerance", "restatement tolerance"):
        if name in settings and not 0 < settings[name] < 0.5:
            problems.append(f"says {name} {settings[name]}; allowed: a share above 0 and below 0.5")
    return settings, problems


def settings_of(path: Path) -> tuple[dict, list[str]]:
    if not path.is_file():
        return read_settings(None)
    if path.stat().st_size > MAX_SETTINGS_BYTES:
        return {}, [f"is larger than {MAX_SETTINGS_BYTES} bytes, which no table of four settings needs"]
    return read_settings(path.read_text(encoding="utf-8", errors="replace"))


# ---------------------------------------------------------------- small pure helpers

def number(text: str | None) -> float | None:
    """The number of a cell; None for an empty cell. Pure."""
    return None if text is None or text == "" else float(text)


def fixed(value: float, digits: int) -> str:
    """A number with a fixed count of decimals; a number that rounds to zero is written without a minus sign. Pure."""
    text = f"{value:.{digits}f}"
    return text[1:] if text.startswith("-") and float(text) == 0 else text


def money(value: float | None) -> str:
    return "" if value is None else fixed(value, 2)


def share(value: float | None) -> str:
    return "" if value is None else fixed(value, 6)


def days_counted(first_day: str, last_day: str) -> int | None:
    """The days of a period, both its first and its last day counted; None if one is no date or the period ends before it begins. Pure."""
    try:
        days = (dt.date.fromisoformat(last_day) - dt.date.fromisoformat(first_day)).days + 1
    except ValueError:
        return None
    return days if days > 0 else None


def is_currency(unit: str) -> bool:
    return len(unit) == 3 and unit.isascii() and unit.isalpha() and unit.isupper()


def base_rate(rates: dict, currency: str, base_year: int) -> float | None:
    """Units of a currency for one U.S. dollar in the base year: the mean of the twelve monthly average rates; 1 for the dollar; None if a month is missing. Pure."""
    if currency == "USD":
        return 1.0
    values = [EXCHANGE.rate_of(rates[EXCHANGE.AVERAGE], currency, f"{base_year:04d}-{month:02d}") for month in range(1, 13)]
    return None if any(value is None for value in values) else sum(values) / 12


def adjusted_level(value: float, unit: str, last_day: str, first_day: str, rates: dict, indexes: dict, base_year: int) -> tuple[float | None, str]:
    """(a money level in U.S. dollars at the exchange rate and the consumer prices of the base year, '' ) or (None, why not). Pure.
    first_day '': a value at the date last_day. Otherwise a value of the period from first_day to last_day, which is also put per 365 days."""
    if not is_currency(unit):
        return None, f"the unit {unit or '(none)'} is no currency"
    rate = base_rate(rates, unit, base_year)
    if rate is None:
        return None, f"no exchange rate for {unit} in every month of {base_year}"
    found = PRICES.series_of_currency(indexes, unit)
    if found is None:
        return None, f"no price index on disk for {unit}"
    if first_day:
        days = days_counted(first_day, last_day)
        if days is None:
            return None, "the period ends before it begins"
        factor = PRICES.factor_over(found[0], first_day, last_day, base_year)
        scale = 365 / days
    else:
        factor, scale = PRICES.factor_at(found[0], last_day, base_year), 1.0
    if factor is None:
        return None, f"no price index for {unit} in a month of the value or of {base_year}"
    return value / rate * factor * scale, ""


def rule_state(first_end: str, end: str) -> str:
    """Where a fiscal year end stands against the fiscal year end of the company's first annual report with the tags of a rule ('' if it has none). Pure."""
    if not first_end:
        return RULE_STATES[3]
    return RULE_STATES[0] if end < first_end else RULE_STATES[1] if end == first_end else RULE_STATES[2]


def lease_amounts(row: dict, own: dict[str, float]) -> dict:
    """The lease amounts that the totals of a row under the rule hold, as far as the row's report tags them: {'liability', 'current', 'noncurrent', 'asset', 'payments', 'standards'}; a part that is not
    tagged is None (never zero). own: {lease item: value} of the row's report (`comparatives_from_reports.py`). The total of the U.S. liability is the tagged total, else its two tagged parts together, else
    the table's own column; the international liability likewise; U.S. tags go first. Pure."""
    def total(name: str, column: str) -> tuple[float | None, float | None, float | None]:
        current, later = own.get(f"{name}_current"), own.get(f"{name}_noncurrent")
        whole = own.get(name)
        if whole is None and current is not None and later is not None:
            whole = current + later
        if whole is None:
            whole = number(row.get(column, ""))
        return whole, current, later
    liability, current, later = total("L_operating_lease_liability", "C09_operating_lease_liability")
    if liability is not None:
        return {"liability": liability, "current": current, "noncurrent": later, "asset": own.get("L_operating_lease_right_of_use_asset"), "payments": None, "standards": "U.S."}
    liability, current, later = total("L_lease_liabilities_international", "C09_lease_liabilities_international")
    return {"liability": liability, "current": current, "noncurrent": later, "asset": own.get("L_right_of_use_assets_international"),
            "payments": own.get("L_payments_of_lease_liabilities_in_financing_international"), "standards": "international" if liability is not None else ""}


def lease_state_of(row: dict, first_end: str) -> str:
    """The state of a row against the lease rule: by the company's first annual report with the rule's tags; for a company without such a report, a fiscal year that ends before LEASE_RULE_FIRST_DAY is before the rule. Pure."""
    if not first_end and row["fiscal_year_end"] < LEASE_RULE_FIRST_DAY:
        return RULE_STATES[0]
    return rule_state(first_end, row["fiscal_year_end"])


def lease_liability_state(state: str, stated: bool) -> str:
    """Whether the lease liability of a row is stated, absent or unknown (one of LEASE_STATES). state: the row against the lease rule (one of RULE_STATES). stated: the row's report or the company table holds a
    lease liability for the year. A stated liability is stated whatever the state; without one it is absent before the rule (no report had to state it) and unknown otherwise. Nothing is estimated. Pure."""
    if stated:
        return LEASE_STATES[0]
    if state == RULE_STATES[0]:
        return LEASE_STATES[1]
    return LEASE_STATES[2] if state in RULE_STATES[1:3] else LEASE_STATES[3]


# ---------------------------------------------------------------- one company

def adjusted_rows(rows: list[dict], items: dict[str, dict[str, tuple]], pairs: dict[str, dict[str, dict]], leases: dict[str, dict[str, float]], rules: dict[str, str],
                  rates: dict, indexes: dict, settings: dict) -> list[dict]:
    """The rows of the adjusted table for one company. Pure.
    rows: the company's rows of the company table, in rising order of the fiscal year end.
    items: {fiscal year end: {item: (unit, taxonomy, tag, method, first day of the period or '')}} from the table of item values.
    pairs: {fiscal year end: {item: the row of `comparatives_from_reports.py` as a dict}}; leases: {fiscal year end: {lease item: value}}; rules: {rule: fiscal year end of the first annual report with its tags}.
    rates, indexes: as `exchange_rates.load` and `price_indexes.load` give them."""
    base_year, result = settings["base year"], []

    # the chain of share counts: the ratio by which each report restates the count of the row before
    restated_by: list[float | None] = [None] * len(rows)
    for position in range(1, len(rows)):
        row, before = rows[position], rows[position - 1]
        for item in SHARE_CHAIN:
            column = next(name for name, share_item in SHARE_COLUMNS if share_item == item)
            pair, first_published = pairs.get(row["fiscal_year_end"], {}).get(item), number(before.get(column, ""))
            if pair and pair["value_of_the_year_before_in_the_report"] and pair["fiscal_year_end_before"] == before["fiscal_year_end"] and first_published and first_published > 0:
                ratio = float(pair["value_of_the_year_before_in_the_report"]) / first_published
                if ratio > 0:
                    restated_by[position] = 1.0 if abs(ratio - 1) <= settings["share count tolerance"] else ratio
                    break
    factor_to_basis, basis_end = [1.0] * len(rows), [row["fiscal_year_end"] for row in rows]
    for position in range(len(rows) - 2, -1, -1):
        if restated_by[position + 1] is not None:
            factor_to_basis[position], basis_end[position] = restated_by[position + 1] * factor_to_basis[position + 1], basis_end[position + 1]

    for position, row in enumerate(rows):
        end, before = row["fiscal_year_end"], rows[position - 1] if position else None
        own_items, own_pairs = items.get(end, {}), pairs.get(end, {})
        out = {column: row.get(column, "") for column in KEY_COLUMNS}
        out["base_year"] = str(base_year)
        lacking: list[str] = []

        def period_of(item: str) -> str:
            """The first day of the period of an item of this row ('' for a value at the fiscal year end)."""
            if item == "C01":
                return row["period_start"]
            if item == "C13":
                return own_items.get("C04", ("", "", "", "", ""))[4]
            if item == "B_net_interest_income (built)":
                return own_items.get("B_net_interest_income", own_items.get("B_interest_income", ("", "", "", "", "")))[4]
            return own_items.get(item, ("", "", "", "", ""))[4] if not item.startswith("C08 total: ") else ""

        def unit_of(item: str) -> str:
            if item == "C01":
                return row["currency"]
            if item == "C13":
                return own_items.get("C04", ("",))[0]
            if item == "B_net_interest_income (built)":
                return own_items.get("B_net_interest_income", own_items.get("B_interest_income", ("",)))[0]
            return own_items.get(item, (row["currency"],))[0]

        # 1 the reporting currency; 7 the standards; 9 tags and methods; 10 the fiscal year
        out["currency_compared_with_the_row_before"] = "first row" if before is None else ("same currency" if before["currency"] == row["currency"] else f"another currency (before: {before['currency'] or 'none stated'})")
        standards = sorted({found[1] for found in own_items.values() if found[1] in ("us-gaap", "ifrs-full")} | ({"ifrs-full" if row["C01_method"].startswith("3") else "us-gaap"} if row["C01_net_income"] else set()))
        out["standards_of_the_row"] = " and ".join(standards)
        if before is not None:
            items_before = items.get(before["fiscal_year_end"], {})
            standards_before = sorted({found[1] for found in items_before.values() if found[1] in ("us-gaap", "ifrs-full")} | ({"ifrs-full" if before["C01_method"].startswith("3") else "us-gaap"} if before["C01_net_income"] else set()))
            out["standards_compared_with_the_row_before"] = "same standards" if standards == standards_before else f"other standards (before: {' and '.join(standards_before) or 'none'})"
            switched = sorted(item for item, found in own_items.items() if item in items_before and (found[2], found[3]) != (items_before[item][2], items_before[item][3]))
            if row["C01_net_income"] and before["C01_net_income"] and row["C01_method"] != before["C01_method"]:
                switched.insert(0, "C01")
            out["items_under_another_tag_or_method_than_the_row_before"] = " | ".join(switched)
            gap = days_counted(before["fiscal_year_end"], end)
            out["fiscal_year_end_compared_with_the_row_before"] = "a year after the row before" if gap is not None and YEAR_AFTER[0] <= gap - 1 <= YEAR_AFTER[1] else f"not a year after the row before ({'' if gap is None else gap - 1} days)"
        else:
            out["standards_compared_with_the_row_before"] = out["fiscal_year_end_compared_with_the_row_before"] = "first row"
            out["items_under_another_tag_or_method_than_the_row_before"] = ""
        days = days_counted(row["period_start"], end) if row["period_start"] else None
        out["days_of_the_period"] = "" if days is None else str(days)

        # 2 and 3 the factors of the row's currency, for the reader; each level is converted with the unit and the period of its own item
        currency = row["currency"]
        series = PRICES.series_of_currency(indexes, currency) if is_currency(currency) else None
        rate = base_rate(rates, currency, base_year) if is_currency(currency) else None
        out["price_index_of_the_currency"] = series[1] if series else ""
        out["usd_for_one_unit_of_the_currency_at_the_rate_of_the_base_year"] = "" if rate is None else f"{1 / rate:.8g}"
        out["price_factor_at_the_fiscal_year_end"] = share(PRICES.factor_at(series[0], end, base_year)) if series else ""
        out["price_factor_over_the_period"] = share(PRICES.factor_over(series[0], row["period_start"], end, base_year)) if series and days is not None else ""
        filled = set(indexes.get("interpolated", {}).get(indexes["area_of_currency"].get(currency, ""), ()))
        months_used = {end[:7]} | {f"{base_year:04d}-{month:02d}" for month in range(1, 13)} | ({month for month, _days in EXCHANGE.months_of(row["period_start"], end)} if days is not None else set())
        out["price_index_months_interpolated"] = " ".join(sorted(filled & months_used))

        def adjust(column: str, value: float | None, item: str, first_day: str) -> str:
            if value is None:
                return ""
            adjusted, why = adjusted_level(value, unit_of(item), end, first_day, rates, indexes, base_year)
            if adjusted is None:
                lacking.append(f"{column} ({why})")
            return money(adjusted)

        for column, item in MONEY_COLUMNS:
            out[column + ADJUSTED_SUFFIX] = adjust(column, number(row.get(column, "")), item, period_of(item))
        for column, item in RATIOS_PER_YEAR:
            value, length = number(row.get(column, "")), days_counted(period_of(item), end) if period_of(item) else None
            out[column + PER_YEAR_SUFFIX] = share(value * 365 / length) if value is not None and length is not None else ""

        # 5 and 6 the accounting rules
        for rule, column in RULE_COLUMNS:
            out[column] = lease_state_of(row, rules.get(rule, "")) if rule == LEASE_RULE else rule_state(rules.get(rule, ""), end)

        # 4 the lease rule
        state, amounts = out[RULE_COLUMNS[0][1]], lease_amounts(row, leases.get(end, {}))
        liabilities, assets, current, later = number(row["H03_total_liabilities"]), number(row["C02_total_assets"]), number(row["C17_current_liabilities"]), number(row["C18_noncurrent_liabilities"])
        operations, free_cash = number(row["C04_cash_from_operations"]), number(row["C13_free_cash_flow"])
        built: dict[str, float | None] = {column: None for column, _period in LEASE_LEVELS}
        out["lease_liability_taken_out"] = out["lease_asset_taken_out"] = ""
        out[LEASE_STATE_COLUMN] = lease_liability_state(state, amounts["liability"] is not None)
        if state == RULE_STATES[0]:
            out["lease_adjustment"] = "nothing to take out: before the rule"
            built.update({"H03_total_liabilities_without_lease_liabilities": liabilities, "C02_total_assets_without_lease_assets": assets, "C17_current_liabilities_without_lease_liabilities": current,
                          "C18_noncurrent_liabilities_without_lease_liabilities": later, "C04_cash_from_operations_on_the_basis_before_the_lease_rule": operations, "C13_free_cash_flow_on_the_basis_before_the_lease_rule": free_cash})
        elif state in RULE_STATES[1:3]:
            if amounts["liability"] is None:
                out["lease_adjustment"] = "not adjusted: under the rule by its tags, but no lease liability is tagged for this year"
            else:
                taken = [f"the {amounts['standards']} lease liability"]
                out["lease_liability_taken_out"] = money(amounts["liability"])
                built["H03_total_liabilities_without_lease_liabilities"] = None if liabilities is None else liabilities - amounts["liability"]
                if amounts["asset"] is not None:
                    out["lease_asset_taken_out"] = money(amounts["asset"])
                    built["C02_total_assets_without_lease_assets"] = None if assets is None else assets - amounts["asset"]
                    taken.append("the right-of-use asset")
                if amounts["current"] is not None and current is not None:
                    built["C17_current_liabilities_without_lease_liabilities"] = current - amounts["current"]
                if amounts["noncurrent"] is not None and later is not None:
                    built["C18_noncurrent_liabilities_without_lease_liabilities"] = later - amounts["noncurrent"]
                out["lease_adjustment"] = "taken out: " + " and ".join(taken) + ("" if amounts["asset"] is not None else "; no right-of-use asset tagged")
            if amounts["standards"] == "international" or (amounts["liability"] is None and out["standards_of_the_row"] == "ifrs-full"):
                if amounts["payments"] is not None:
                    built["C04_cash_from_operations_on_the_basis_before_the_lease_rule"] = None if operations is None else operations - abs(amounts["payments"])
                    built["C13_free_cash_flow_on_the_basis_before_the_lease_rule"] = None if free_cash is None else free_cash - abs(amounts["payments"])
                    out["lease_adjustment"] += "; cash from operations less the lease payments among the financing cash flows"
                else:
                    out["lease_adjustment"] += "; cash from operations not adjusted: no lease payments tagged among the financing cash flows"
            else:
                built["C04_cash_from_operations_on_the_basis_before_the_lease_rule"], built["C13_free_cash_flow_on_the_basis_before_the_lease_rule"] = operations, free_cash
        else:
            out["lease_adjustment"] = "not adjusted: no report with the rule's tags, and the year does not end before 2019"
        for column, period in LEASE_LEVELS:
            out[column] = money(built[column])
            out[column + ADJUSTED_SUFFIX] = adjust(column, built[column], "C04" if period == "C04" else "H03", period_of("C04") if period == "C04" else "")
        income, equity = number(row["C01_net_income"]), number(row["C03_equity"])
        without = built["C02_total_assets_without_lease_assets"]
        out["C14_return_on_assets_without_lease_assets_per_365_days"] = share(income / without * 365 / days) if row["C14_return_on_assets"] and without and days is not None and income is not None else ""
        out["C16_equity_against_total_assets_without_lease_assets"] = share(equity / without) if row["C16_equity_against_total_assets"] and without and equity is not None else ""
        out["levels_without_an_adjusted_value"] = "; ".join(lacking)

        # 8 the change from the year before inside one report; 9 pairs under two tags; restatements
        two_tags, restated, year_before = [], [], ""
        for column, item in CHANGE_COLUMNS:
            pair = own_pairs.get(item)
            out[column + CHANGE_SUFFIX] = out[column + REAL_CHANGE_SUFFIX] = ""
            if not pair or not pair["value_of_the_year_before_in_the_report"]:
                continue
            year_before = year_before or pair["fiscal_year_end_before"]
            now, then = float(pair["value_in_the_report"]), float(pair["value_of_the_year_before_in_the_report"])
            unit_before = "" if before is None else before["currency"] if item == "C01" else items.get(before["fiscal_year_end"], {}).get(item, (before["currency"],))[0]
            if before is not None and pair["fiscal_year_end_before"] == before["fiscal_year_end"] and before.get(column, "") != "" and unit_before == pair["unit"]:
                first_published = float(before[column])
                if abs(then - first_published) > settings["restatement tolerance"] * max(abs(then), abs(first_published)):
                    tag_published = items.get(before["fiscal_year_end"], {}).get(item, ("", "", ""))[2]
                    another_tag = row["C01_method"] != before["C01_method"] if item == "C01" else bool(tag_published) and pair.get("tag_of_the_year_before", "") != tag_published
                    note = ", under another tag than the row before" if another_tag else ""
                    restated.append(f"{item} (x{then / first_published:.4g}{note})" if first_published else f"{item} (from 0 to {then:.2f}{note})")
            if pair["same_tag"] != "yes":
                two_tags.append(item)
                continue
            deflator = None
            found = PRICES.series_of_currency(indexes, pair["unit"]) if is_currency(pair["unit"]) else None
            if pair["period_start"] and pair["period_start_of_the_year_before"]:
                days_now, days_then = days_counted(pair["period_start"], end), days_counted(pair["period_start_of_the_year_before"], pair["fiscal_year_end_before"])
                if days_now is None or days_then is None:
                    continue
                now, then = now / days_now, then / days_then
                if found:
                    index_now, index_then = PRICES.mean_over(found[0], pair["period_start"], end), PRICES.mean_over(found[0], pair["period_start_of_the_year_before"], pair["fiscal_year_end_before"])
                    deflator = index_now / index_then if index_now and index_then else None
            elif found:
                index_now, index_then = found[0].get(end[:7]), found[0].get(pair["fiscal_year_end_before"][:7])
                deflator = index_now / index_then if index_now and index_then else None
            if then == 0:
                continue
            out[column + CHANGE_SUFFIX] = share((now - then) / abs(then))
            if deflator:
                out[column + REAL_CHANGE_SUFFIX] = share((now / deflator - then) / abs(then))
        out["fiscal_year_end_before_in_the_same_report"] = year_before
        out["pairs_under_two_tags"] = " | ".join(two_tags)
        out["values_of_the_year_before_restated_in_this_report"] = " | ".join(restated)

        # 11 share counts
        counts = {column: number(row.get(column, "")) for column, _item in SHARE_COLUMNS}
        has_counts = any(value is not None for value in counts.values())
        out["share_count_restated_in_this_report_by"] = "" if restated_by[position] is None else f"{restated_by[position]:.6g}"
        out["share_count_factor_to_that_basis"] = f"{factor_to_basis[position]:.6g}" if has_counts else ""
        out["share_count_basis_fiscal_year_end"] = basis_end[position] if has_counts else ""
        for column, _item in SHARE_COLUMNS:
            out[column + SHARE_BASIS_SUFFIX] = money(counts[column] * factor_to_basis[position]) if counts[column] is not None else ""
        # the parts of the approximated split of a bank that the report does not tag: stage 6 counts them as nothing inside B04; here they are named, so that a part not found is not taken for a part of zero
        out["B04_parts_not_found"] = "; ".join(name for name, part_items in B04_PARTS if not any(item in own_items for item in part_items)) if row.get("B04_liabilities_due_on_demand_or_within_a_year_approximated", "") != "" else ""
        result.append(out)
    return result


# ---------------------------------------------------------------- reading the tables one company at a time

def table_rows(path: Path):
    """The rows of a tab-separated table (packed with gzip if its name ends in .gz) as dicts; at most MAX_ROWS."""
    opener = (lambda: io.TextIOWrapper(gzip.open(path, "rb"), encoding="utf-8", newline="")) if path.name.endswith(".gz") else (lambda: open(path, encoding="utf-8", newline=""))
    with opener() as handle:
        for count, row in enumerate(csv.DictReader(handle, delimiter="\t"), start=1):
            if count > MAX_ROWS:
                raise ValueError(f"{path.name} has more than MAX_ROWS rows")
            yield row


class ByCompany:
    """The rows of a table for one company after another. The table must list its companies in rising order of their number; a table that does not is refused, because rows would be lost without a word."""

    def __init__(self, rows, name: str):
        self.rows, self.name, self.pending, self.last = iter(rows), name, None, -1
        self._advance()

    def _advance(self) -> None:
        self.pending = next(self.rows, None)

    def take(self, company: str) -> list[dict]:
        wanted, found = int(company), []
        while self.pending is not None and int(self.pending["company_number"]) <= wanted:
            current = int(self.pending["company_number"])
            if current < self.last:
                raise ValueError(f"{self.name} does not list its companies in rising order of their number")
            self.last = current
            if current == wanted:
                found.append(self.pending)
            self._advance()
        return found


def companies_of(rows):
    """(company number, its rows) for each run of rows of one company."""
    current, group = None, []
    for row in rows:
        if row["company_number"] != current and group:
            yield current, group
            group = []
        current = row["company_number"]
        group.append(row)
    if group:
        yield current, group


def inputs_of_a_company(company: str, values: ByCompany, pair_rows: ByCompany, lease_rows: ByCompany) -> tuple[dict, dict, dict]:
    items: dict[str, dict[str, tuple]] = {}
    for row in values.take(company):
        items.setdefault(row["fiscal_year_end"], {})[row["item"]] = (row["unit"], row["taxonomy"], row["tag"], row["method"], row["period_start"])
    pairs: dict[str, dict[str, dict]] = {}
    for row in pair_rows.take(company):
        pairs.setdefault(row["fiscal_year_end"], {})[row["item"]] = row
    leases: dict[str, dict[str, float]] = {}
    for row in lease_rows.take(company):
        leases.setdefault(row["fiscal_year_end"], {})[row["item"]] = float(row["value"])
    return items, pairs, leases


def rules_by_company(path: Path) -> dict[str, dict[str, str]]:
    result: dict[str, dict[str, str]] = {}
    for row in table_rows(path):
        result.setdefault(row["company_number"], {})[row["rule"]] = row["fiscal_year_end_of_the_first_annual_report_with_its_tags"]
    return result


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


LEGEND = (
    ("company_number, side, fiscal_year_end, period_start, report, currency", "the row of the company table that this row belongs to", "copied", ""),
    ("base_year", "the base year of every adjusted level of the row (the setting base year)", "2, 3", "the same in every row of one table"),
    ("currency_compared_with_the_row_before", "whether the row stands in the currency of the row before", "1", "a flag"),
    ("standards_of_the_row; standards_compared_with_the_row_before", "the accounting standards of the tags behind the row's values (us-gaap, ifrs-full), and whether they are those of the row before", "7", "a flag; the files hold no conversion from one set of standards to the other"),
    ("items_under_another_tag_or_method_than_the_row_before", "the items whose value stands under another tag, or was found by another method, than in the row before", "9", "a flag"),
    ("days_of_the_period; fiscal_year_end_compared_with_the_row_before", "the days of the row's period (both ends counted), and whether the row ends 350 to 380 days after the row before", "10", "a flag"),
    ("price_index_of_the_currency; usd_for_one_unit_of_the_currency_at_the_rate_of_the_base_year; price_factor_at_the_fiscal_year_end; price_factor_over_the_period",
     "the factors of the row's currency: which consumer price index, U.S. dollars for one unit at the mean rate of the base year, index of the base year over the index of the month of the fiscal year end, and the same over the months of the period", "2, 3",
     "for the reader; each level below is converted with the unit and the period of its own item"),
    ("<money level>" + ADJUSTED_SUFFIX, "the level in U.S. dollars at the mean exchange rate of the base year and at the consumer prices of the base year; a value of a period also per 365 days", "1, 2, 3, 10",
     "value / rate of the base year x price factor (x 365 / days of its period for a flow)"),
    ("<ratio>" + PER_YEAR_SUFFIX, "C14, C15 and B02, which divide a flow of the period by a balance, per 365 days", "10", "ratio x 365 / days of the flow's period"),
    ("price_index_months_interpolated", "the months of the price index of the row's currency that were filled between two neighbours (the setting a single missing month of a price index) and lie in the row's period, at its fiscal year end or in the base year", "3", "a flag: the row's adjusted values and real changes rest on an interpolated month of the index"),
    ("levels_without_an_adjusted_value", "the levels that have a value in the company table and none here, each with the reason", "2, 3", "a flag"),
    ("rule_<name>", "where the row stands against the company's first annual report with the tags of an accounting rule", "4, 5, 6", "a flag; for leases a fiscal year that ends before 2019 counts as before the rule also where no report of the company has the tags"),
    ("lease_adjustment; lease_liability_taken_out; lease_asset_taken_out", "what was taken out of the totals of a row under the lease rule, or why nothing was", "4", ""),
    ("H03_total_liabilities_without_lease_liabilities; C02_total_assets_without_lease_assets; C17_...; C18_...", "the totals without the leases that the rule of 2019 put on the balance sheet", "4", "before the rule: as reported; under the rule: less the tagged amounts; else empty"),
    (LEASE_STATE_COLUMN, "whether the operating lease liability of the row is stated, absent or unknown; it replaces the estimate that stood here until 2026-12-02 (the student's order of entry 559)", "4",
     "stated: the row's report or the company table holds a lease liability; absent: the row lies before the lease rule; unknown: under the rule and none found, or the state against the rule is not known. Nothing is estimated"),
    ("C04_cash_from_operations_on_the_basis_before_the_lease_rule; C13_free_cash_flow_on_the_basis_before_the_lease_rule", "cash from operations and free cash flow with the repayments of lease liabilities counted as operating, as before the rule", "4", "international standards under the rule: less the tagged payments among the financing cash flows; otherwise as reported"),
    ("C14_return_on_assets_without_lease_assets_per_365_days; C16_equity_against_total_assets_without_lease_assets", "the two ratios over total assets, on total assets without lease assets", "4, 10", ""),
    ("<item>" + CHANGE_SUFFIX + "; <item>" + REAL_CHANGE_SUFFIX, "the change from the year before as the row's own annual report states both years under one tag: (this year - the year before) / |the year before|; flows per day; the real change puts the year before at the consumer prices of this year", "1, 5, 7, 8, 9, 10, 3", "empty where the report states no year before, where the two years stand under two tags, or where the year before is 0"),
    ("fiscal_year_end_before_in_the_same_report; pairs_under_two_tags; values_of_the_year_before_restated_in_this_report", "the fiscal year end of the year before in the row's report; the items left empty because of two tags; the items whose year before, in this report, differs from the figure of the row before by more than the restatement tolerance, with the ratio", "8, 9", "flags"),
    ("share_count_restated_in_this_report_by; share_count_factor_to_that_basis; share_count_basis_fiscal_year_end; <count>" + SHARE_BASIS_SUFFIX,
     "the ratio by which this report restates the share count of the row before; the product of the later ratios; the fiscal year end of the report on whose basis the adjusted counts stand; the counts on that basis", "11",
     "count x factor; the chain ends where a report states no count of the year before"),
    ("B04_parts_not_found", "for a row with B04 (liabilities of a bank due on demand or within a year, approximated): the parts of its sum that the row's report does not tag, which stage 6 counts as nothing inside the sum", "the ruling on zeros (entry 533)",
     "a flag: a part that was not found is not a part of zero; B04 itself is unchanged"),
    ("states used in the columns above", "rule_<name>: 'before its first report', 'its first report', 'after its first report' (the row against the company's first annual report with the tags of the rule), 'no report with its tags'. "
     "lease_adjustment: 'nothing to take out: before the rule' (the totals as reported hold no operating lease); 'taken out: ...' (what was subtracted; under international standards the liability holds every lease, also those that were finance "
     "leases before the rule); 'not adjusted: ...' (why the columns without leases are empty). " + LEASE_STATE_COLUMN + ": '" + "'; '".join(LEASE_STATES) + "'", "4, 5, 6", "the words of the states"),
)


def command_companies(arguments: argparse.Namespace) -> int:
    out, folder = Path(arguments.out_folder), Path(arguments.comparatives_folder)
    outputs = [out / ADJUSTED_NAME, out / LEGEND_NAME, out / COMPANY_RECORD_NAME]
    if any(path.exists() for path in outputs) and not arguments.overwrite:
        print("refused | the output tables exist; pass --overwrite to replace them")
        return 2
    settings, problems = settings_of(Path(arguments.settings))
    if problems:
        print(f"refused | `{Path(arguments.settings).name}` " + "; ".join(problems))
        return 2
    company_table, item_values = Path(arguments.company_table), Path(arguments.item_values)
    pairs_file, leases_file, rules_file = folder / COMPARATIVES.PAIRS_NAME, folder / COMPARATIVES.LEASES_NAME, folder / COMPARATIVES.RULES_NAME
    rates, indexes = EXCHANGE.load(Path(arguments.downloads) / "BIS"), PRICES.load(Path(arguments.downloads), settings["a single missing month of a price index"] == "interpolate")
    rules = rules_by_company(rules_file)

    out.mkdir(parents=True, exist_ok=True)
    values, pair_rows, lease_rows = ByCompany(table_rows(item_values), item_values.name), ByCompany(table_rows(pairs_file), pairs_file.name), ByCompany(table_rows(leases_file), leases_file.name)
    counts: dict[str, int] = {}
    def count(label: str, by: int = 1) -> None:
        counts[label] = counts.get(label, 0) + by
    with open(outputs[0], "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for company, rows in companies_of(table_rows(company_table)):
            items, pairs, leases = inputs_of_a_company(company, values, pair_rows, lease_rows)
            for row in adjusted_rows(rows, items, pairs, leases, rules.get(company, {}), rates, indexes, settings):
                writer.writerow(row)
                for side in ("all rows", f"{row['side']} side"):
                    if side == "test side":
                        continue   # counts of the test side alone are not written: nothing measured there may steer a choice (the student's rule of entry 144); "all rows" and the training side are
                    count(f"{side} | rows")
                    for column in OUTPUT_COLUMNS[len(KEY_COLUMNS) + 1:]:
                        if column in ("currency_compared_with_the_row_before", "standards_compared_with_the_row_before", "fiscal_year_end_compared_with_the_row_before", "lease_adjustment", LEASE_STATE_COLUMN) or column.startswith("rule_"):
                            count(f"{side} | {column} | {re.sub(r' [(][^)]*[)]$', '', row[column]).split(';')[0] or '(empty)'}")
                        elif row[column] != "":
                            count(f"{side} | rows with a value in {column}")
    with open(outputs[1], "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["columns", "what_they_are", "kinds_of_non_material_change_answered", "how_built_or_note"])
        writer.writerows(LEGEND)
    record = {"what": "forms of the company measures in which known non-material changes are taken out, estimated or flagged; see the program's text", "settings": settings,
              "exchange_rate_files": rates["files"], "price_index_files": indexes["files"], "price_index_months_interpolated_by_area": indexes["interpolated"], "counts": dict(sorted(counts.items())),
              "inputs": [{"file": str(path), "sha256": sha256_of(path)} for path in (company_table, item_values, pairs_file, leases_file, rules_file, Path(arguments.settings))],
              "code_sha256": {name: sha256_of(TOOLS / name) for name in ("resolve_non_material_changes.py", "price_indexes.py", "exchange_rates.py", "comparatives_from_reports.py")}, "written": time.strftime("%Y-%m-%dT%H:%M:%S")}
    outputs[2].write_text(json.dumps(record, indent=1), encoding="utf-8")
    print("settings | " + " | ".join(f"{name} {settings[name]}" for name in SETTING_NAMES))
    print("price index | months interpolated by area | " + ("; ".join(f"{area}: {' '.join(months)}" for area, months in sorted(indexes["interpolated"].items())) or "none"))
    for label, value in sorted(counts.items()):
        print(f"count | {label} | {value}")
    return 0


# ---------------------------------------------------------------- economies

def period_days(period: str) -> tuple[str, str] | None:
    """(first day, last day) of a period written as a year '2010', a quarter '2010-Q1' or a month '2010-01'; None for any other text. Pure."""
    try:
        if re.fullmatch(r"\d{4}", period):
            return f"{period}-01-01", f"{period}-12-31"
        if re.fullmatch(r"\d{4}-Q[1-4]", period):
            first_month = 3 * int(period[6]) - 2
            last = dt.date(int(period[:4]) + (first_month + 3 > 12), (first_month + 3 - 1) % 12 + 1, 1) - dt.timedelta(days=1)
            return f"{period[:4]}-{first_month:02d}-01", last.isoformat()
        if re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", period):
            year, month = int(period[:4]), int(period[5:7])
            last = dt.date(year + (month == 12), month % 12 + 1, 1) - dt.timedelta(days=1)
            return f"{period}-01", last.isoformat()
    except ValueError:
        return None
    return None


def year_before(period: str) -> str:
    """The same period one year earlier ('2010-Q1' -> '2009-Q1'). Pure."""
    return f"{int(period[:4]) - 1:04d}{period[4:]}"


def kind_of_series(unit: str, what: str, series: str) -> str:
    """What kind of number a series of the economy table holds, from its unit, its description and its code: 'share of GDP', 'rate', 'price index', 'exchange rate', 'level at constant prices',
    'level at current prices' or 'level, prices not classified'. The rules are the AI's reading of the texts that stage 14 writes. Pure."""
    unit_lower, what_lower = unit.lower(), what.lower()
    if unit_lower == "percent of gdp":
        return "share of GDP"
    if unit_lower in ("percent", "percent a year"):
        return "rate"
    if unit_lower.startswith("units of the currency for one"):
        return "exchange rate"
    if "chained" in unit_lower or "at the prices of" in unit_lower:
        return "level at constant prices"
    if what_lower.startswith("consumer prices") or what_lower.startswith("pce price index"):
        return "price index"
    if any(mark in what_lower for mark in ("real ", "constant prices", "chain-linked volume", "chained dollars")):
        return "level at constant prices"
    if "current dollars" in what_lower or "current prices" in what_lower or "CP_MNAC" in series or ".V." in series or unit_lower in ("yuan", "dollars a week") or what_lower.startswith("wage rate"):
        return "level at current prices"
    return "level, prices not classified"


def dates_of_files(manifest_text: str) -> dict[str, str]:
    """{file name: the day it was downloaded} from the text of the download manifest (the columns 'Folder and file' and 'When (local)'). Pure."""
    result = {}
    for line in manifest_text.split("\n"):
        cells = [cell.strip() for cell in line.split(" | ")]
        if len(cells) > 9 and cells[1].startswith("`") and re.match(r"\d{4}-\d{2}-\d{2}", cells[9]):
            result[cells[1].strip("`").rsplit("/", 1)[-1]] = cells[9][:10]
    return result


def fetched_on(file_name: str, manifest_dates: dict[str, str]) -> str:
    """The day a file was downloaded: the date in brackets at the end of its name, else its row of the manifest, else ''. Pure."""
    found = re.search(r"\((\d{4}-\d{2}-\d{2})\)", file_name)
    return found.group(1) if found else manifest_dates.get(file_name, "")


def reporting_year_of(attributes: dict) -> tuple[str, str]:
    """(the months of the reporting year, such as 'April/March', or ''; the rule by which the source files a fiscal year under a calendar year, 'FY(t/t+1) = CY(t)' or 'FY(t-1/t) = CY(t)', or '')
    from the attributes of an area's group in the IMF's World Economic Outlook file (START_END_MONTHS_OF_REPORTING_YEAR and METHODOLOGY_NOTES). Pure."""
    found = re.search(r"FY\((t-1/t|t/t\+1)\) ?= ?CY\(t\)", attributes.get("METHODOLOGY_NOTES", ""))
    return attributes.get("START_END_MONTHS_OF_REPORTING_YEAR", ""), f"FY({found.group(1)}) = CY(t)" if found else ""


def fiscal_year_days(year: int, months: str, mapping: str) -> tuple[str, str] | None:
    """(first day, last day) of the reporting year that the source files under a calendar year: for 'FY(t/t+1) = CY(t)' the year that begins in that calendar year, for 'FY(t-1/t) = CY(t)' the year that ends
    in it. None if the months are not two names of months, if they are January/December, or if no rule is stated. Pure."""
    numbers = {name: number for number, name in enumerate(calendar.month_name) if name}
    parts = months.split("/")
    if len(parts) != 2 or parts[0] not in numbers or parts[1] not in numbers or not mapping or (numbers[parts[0]], numbers[parts[1]]) == (1, 12):
        return None
    first_year = year if "t/t+1" in mapping else year - 1
    last_year = first_year + (numbers[parts[1]] < numbers[parts[0]])
    return f"{first_year:04d}-{numbers[parts[0]]:02d}-01", f"{last_year:04d}-{numbers[parts[1]]:02d}-{calendar.monthrange(last_year, numbers[parts[1]])[1]:02d}"


def reporting_years(path: Path) -> dict[str, tuple[str, str]]:
    """{the IMF's code of an area: (months of its reporting year, rule of filing)} for the areas whose group in a World Economic Outlook file states one of the two. A file that declares a document type or entities, or is larger than MAX_NOTES_BYTES, is refused."""
    data = path.read_bytes()
    if len(data) > MAX_NOTES_BYTES or b"<!DOCTYPE" in data or b"<!ENTITY" in data:
        raise ValueError(f"{path.name} is larger than MAX_NOTES_BYTES or declares a document type or entities; not read")
    result = {}
    for element in ElementTree.fromstring(data).iter():
        if element.tag.rsplit("}", 1)[-1] == "Group" and element.get("COUNTRY"):
            months, mapping = reporting_year_of(element.attrib)
            if months or mapping:
                result[element.get("COUNTRY")] = (months, mapping)
    return result


ECONOMY_COLUMNS = ("measure", "economy", "source", "series", "frequency", "period", "period_first_day", "period_last_day", "period_basis", "value", "unit", "kind_of_series", "fetched_on",
                   "value_a_year_before", "change_from_a_year_before", "change_is", "real_change_from_a_year_before", "price_index_of_the_economy", "price_index_months_interpolated")


def series_rows(rows: list[dict], indexes: dict, manifest_dates: dict[str, str], reporting: dict[str, dict[str, tuple[str, str]]] | None = None) -> list[dict]:
    """The rows of the economy table with periods and changes for the rows of ONE series (one measure, economy, source, series, frequency and description), in their order. Pure.
    reporting: {file name: {the source's code of an area: (months of the reporting year, rule of filing)}} as reporting_years gives it for a file; None or an area without an entry: every period is as named."""
    values = {row["period"]: float(row["value"]) for row in rows if row["value"] != ""}
    prices = indexes["by_area"].get(rows[0]["economy"])
    result = []
    for row in rows:
        kind, days = kind_of_series(row["unit"], row["what_it_is"], row["series"]), period_days(row["period"])
        out = {column: row.get(column, "") for column in ("measure", "economy", "source", "series", "frequency", "period", "value", "unit")}
        basis, shown = "the period as named", days
        months, mapping = (reporting or {}).get(row["file"], {}).get(row.get("area_code_of_the_source", ""), ("", ""))
        if days and re.fullmatch(r"\d{4}", row["period"]) and months not in ("", "January/December"):
            fiscal = fiscal_year_days(int(row["period"]), months, mapping)
            if fiscal:
                basis, shown = f"a fiscal year {months}, which the source files under this calendar year by its rule {mapping}", fiscal
            else:
                basis = f"a fiscal year {months}; the file does not say under which calendar year the source files it, so the days shown are those of the calendar year and may be off by months"
        elif mapping:
            basis = f"the period as named; the source's notes also name the rule {mapping}"
        out.update({"period_first_day": shown[0] if shown else "", "period_last_day": shown[1] if shown else "", "period_basis": basis, "kind_of_series": kind, "fetched_on": fetched_on(row["file"], manifest_dates),
                    "value_a_year_before": "", "change_from_a_year_before": "", "change_is": "", "real_change_from_a_year_before": "", "price_index_of_the_economy": "", "price_index_months_interpolated": ""})
        earlier = values.get(year_before(row["period"])) if days else None
        if row["value"] != "" and earlier is not None:
            now = float(row["value"])
            out["value_a_year_before"] = fixed(earlier, 6)
            if kind in ("share of GDP", "rate"):
                out["change_from_a_year_before"], out["change_is"] = fixed(now - earlier, 6), "a difference in percentage points"
            elif earlier != 0:
                out["change_from_a_year_before"], out["change_is"] = fixed((now - earlier) / abs(earlier), 6), "a relative change: (this period - a year before) / |a year before|"
                if kind == "level at current prices" and prices is not None:
                    before_days = period_days(year_before(row["period"]))
                    index_now, index_then = PRICES.mean_over(prices, days[0], days[1]), PRICES.mean_over(prices, before_days[0], before_days[1])
                    if index_now and index_then:
                        out["real_change_from_a_year_before"] = fixed((now / (index_now / index_then) - earlier) / abs(earlier), 6)
                        out["price_index_of_the_economy"] = f"{indexes['source'][rows[0]['economy']]}, area {rows[0]['economy']}"
                        used = {month for first, last in (days, before_days) for month, _count in EXCHANGE.months_of(first, last)}
                        out["price_index_months_interpolated"] = " ".join(sorted(used & set(indexes.get("interpolated", {}).get(rows[0]["economy"], ()))))
        result.append(out)
    return result


def command_economies(arguments: argparse.Namespace) -> int:
    out = Path(arguments.out_folder)
    outputs = [out / ECONOMY_NAME, out / ECONOMY_RECORD_NAME]
    if any(path.exists() for path in outputs) and not arguments.overwrite:
        print("refused | the output tables exist; pass --overwrite to replace them")
        return 2
    economy_table, manifest = Path(arguments.economy_table), Path(arguments.manifest)
    settings, problems = settings_of(Path(arguments.settings))
    if problems:
        print(f"refused | `{Path(arguments.settings).name}` " + "; ".join(problems))
        return 2
    indexes = PRICES.load(Path(arguments.downloads), settings["a single missing month of a price index"] == "interpolate")
    manifest_dates = dates_of_files(manifest.read_text(encoding="utf-8")) if manifest.is_file() else {}
    reporting = {path.name: reporting_years(path) for path in sorted((Path(arguments.downloads) / "IMF").glob("WEO *.xml"))}
    out.mkdir(parents=True, exist_ok=True)
    counts: dict[str, int] = {}
    key_of = lambda row: (row["measure"], row["economy"], row["source"], row["series"], row["frequency"], row["what_it_is"], row["unit"])
    seen: set = set()
    with open(outputs[0], "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=ECONOMY_COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        group: list[dict] = []
        def flush() -> None:
            if not group:
                return
            if key_of(group[0]) in seen:
                raise ValueError(f"the rows of the series {key_of(group[0])[:5]} do not stand together in {economy_table.name}")
            seen.add(key_of(group[0]))
            for row in series_rows(group, indexes, manifest_dates, reporting):
                writer.writerow(row)
                for label in ("rows", f"rows | {row['kind_of_series']}", f"rows | {row['kind_of_series']} | with a change from a year before" if row["change_from_a_year_before"] else "",
                              "" if row["period_basis"] == "the period as named" else "rows whose period is not the period as named (a fiscal year, or a note of the source)",
                              "rows with a real change from a year before" if row["real_change_from_a_year_before"] else "", "rows without the day of the download" if not row["fetched_on"] else "",
                              f"rows | measure {row['measure']} | {row['kind_of_series']}"):
                    if label:
                        counts[label] = counts.get(label, 0) + 1
            counts["series"] = counts.get("series", 0) + 1
            group.clear()
        for row in table_rows(economy_table):
            if group and key_of(row) != key_of(group[0]):
                flush()
            group.append(row)
        flush()
    record = {"what": "the economy measures with the days of their periods, the day their file was downloaded, their kind, and the change from a year before; see the program's text", "settings": settings, "price_index_files": indexes["files"],
              "price_index_months_interpolated_by_area": indexes["interpolated"],
              "counts": dict(sorted(counts.items())), "inputs": [{"file": str(path), "sha256": sha256_of(path)} for path in (economy_table, manifest) if path.is_file()],
              "code_sha256": {name: sha256_of(TOOLS / name) for name in ("resolve_non_material_changes.py", "price_indexes.py")}, "written": time.strftime("%Y-%m-%dT%H:%M:%S")}
    outputs[1].write_text(json.dumps(record, indent=1), encoding="utf-8")
    for label, value in sorted(counts.items()):
        print(f"count | {label} | {value}")
    return 0


def command_settings(arguments: argparse.Namespace) -> int:
    settings, problems = settings_of(Path(arguments.settings))
    for name in SETTING_NAMES:
        print(f"setting | {name} | {settings.get(name, '')}")
    for problem in problems:
        print(f"problem | `{Path(arguments.settings).name}` {problem}")
    return 2 if problems else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name, function in (("companies", command_companies), ("economies", command_economies), ("settings", command_settings)):
        command = commands.add_parser(name)
        command.set_defaults(function=function)
        command.add_argument("--overwrite", action="store_true", help="replace existing output tables; only the person running the program decides this")
        command.add_argument("--settings", default=str(SETTINGS), help="another path only in tests")
        command.add_argument("--out-folder", default=str(OUT_FOLDER), help="another path only in tests")
        command.add_argument("--downloads", default=str(DOWNLOADS), help="another path only in tests")
        command.add_argument("--company-table", default=str(COMPANY_TABLE), help="another path only in tests")
        command.add_argument("--item-values", default=str(ITEM_VALUES), help="another path only in tests")
        command.add_argument("--comparatives-folder", default=str(OUT_FOLDER), help="the folder of the tables of comparatives_from_reports.py; another path only in tests")
        command.add_argument("--economy-table", default=str(ECONOMY_TABLE), help="another path only in tests")
        command.add_argument("--manifest", default=str(MANIFEST), help="another path only in tests")
    arguments = parser.parse_args(argv)
    return arguments.function(arguments)


if __name__ == "__main__":
    sys.exit(main())
