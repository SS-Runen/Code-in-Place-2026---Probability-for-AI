#!/usr/bin/env python3
"""Looks for columns that are out of line in the tables the pipeline wrote, and in the price files as they were downloaded.

Written by the AI (Claude Fable 5.2) on 2026-11-30 at the student's order of 18:43 (decision record, entry 451: "check for apparent column mis-alignment"). A one-off of the folder
`Ad hoc/2026-11-30 Partial run and data quality check/`. It reads tables and changes nothing.

How a column that is out of line would show, and what is tested (every test is the AI's choice; none is a proof that a table is right):

  A. Every table (.tsv and .tsv.gz) of the folders in FOLDERS, read with the settings the pipeline's programs write with (tab between cells, the csv module's quoting):
     A1  every row has as many cells as the heading has names. A row that lost or gained a cell is the plainest form of a shift.
     A2  no name of the heading is empty or stands twice.
     A3  every cell is put into one class by its form: empty, whole number, number with a point or an exponent, date (YYYY-MM-DD), month (YYYY-MM), quarter (YYYY-Qn or YYYYQn), other text.
         A column in which nearly all filled cells are of one class and a few (fewer than MINORITY_SHARE of them) are of another is reported as "mixed": cells that slid in from a neighbouring column look like this.
     A4  a column whose NAME says what it holds must hold it in every filled cell (the rules are the list EXPECTATIONS below: a company number is digits, a side is training or test,
         a column of dates holds dates, a measure column holds numbers, and so on). The first rule that fits a name is used.
     A5  no cell begins or ends with a blank.
     The full profile of every column (counts by class, the number of different values, examples) goes into `columns of every table.tsv`, so that a reader can look at any column.

  B. Every price file on disk, exactly as the provider sent it:
     B1  the heading is the provider's known heading; every row has that many cells; the date is a date; every other cell is a number.
     B2  the dates go strictly one way (Tiingo upward, Alpha Vantage downward), so no row stands twice.
     B3  within a row: low <= open <= high and low <= close <= high, on the traded and (Tiingo) on the adjusted columns, with a slack of TOLERANCE in relative terms.
         If two price columns had changed places these relations would break in many rows. Volume is a whole number and not negative.
     B4  prices are above zero; the split factor is above zero; the dividend is not negative.

  C. Calculations inside the tables, done again with lines of this program (they do not call the builder):
     C1  company measures by fiscal year: C13 = C04 - C07, C14 = C01 / C02, C15 = C01 / C03, C16 = C03 / C02, to the number of decimals the table prints.
         Where a ratio is empty although both of its inputs stand, the currencies of the two inputs are looked up in the tables of stages 4 and 6: the builder's text says that a ratio is built only where both are in one currency.
     C2  price table: for every pair of company and symbol, the months go upward without a repeat and the date lies in the month of its row. Every price change is computed again from the
         provider's file by the definitions in the builder's own text: P02 over H months = adjusted price at the end / adjusted price at the start - 1;
         P01 over H months = traded price at the end x the split factors of the months in between / traded price at the start - 1 (first provider only, and only for a file that passed the builder's split test).
         A cell must be empty where the builder's text says the period is not usable (it ends after 2025-12, the file has no month-end there, or the end lies outside the key's trading dates) and filled where it is usable.
     C3  price table against the price files: for every row, the traded price, the adjusted price, the dividend and the split factor are the cells of the provider's row with the same date,
         that row is the last row of its calendar month in the file, and the date lies inside the key's trading dates (a month of margin).

Run from the variant folder:  python -I -B "Ad hoc/2026-11-30 Partial run and data quality check/check_columns.py" [--plant-error NAME]
--plant-error NAME shows that a test can fail: it changes what the program reads, in memory only, never on disk (names: shifted-row, text-in-number, swapped-price-columns, wrong-ratio, wrong-price).
Bounds: tables are read row by row; per column the program keeps counts, at most DISTINCT_CAP different values and EXAMPLES examples; a price file is at most a few hundred rows; the price table's rows of one pair are held together (at most a few hundred).
Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
HERE = Path(__file__).resolve().parent
PROCESSED = PROJECT / "Processed data"
DOWNLOADS = PROJECT / "Data downloads"
FOLDERS = ("Tables of measures", "Company item values", "Company profit", "Ticker to company key", "Collection coverage", "Company list", "Price collection", "Economy series", "Economy collection", "Essential items", "Values from report text", "SEC filer labels")
REPORT = HERE / "columns of every table.tsv"
MINORITY_SHARE = 0.01
DISTINCT_CAP = 40
EXAMPLES = 3
TOLERANCE = 1e-6
MAX_ROWS = 6_000_000
TIINGO_HEADER = ["date", "close", "high", "low", "open", "volume", "adjClose", "adjHigh", "adjLow", "adjOpen", "adjVolume", "divCash", "splitFactor"]
ALPHA_VANTAGE_HEADER = ["timestamp", "open", "high", "low", "close", "adjusted close", "volume", "dividend amount"]

WHOLE = re.compile(r"^-?\d+$")
NUMBER = re.compile(r"^-?(\d+\.\d*|\.\d+|\d+)([eE][-+]?\d+)?$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MONTH = re.compile(r"^\d{4}-\d{2}$")
QUARTER = re.compile(r"^\d{4}-?Q[1-4]$")


def cell_class(cell: str) -> str:
    """The class of a cell by its form alone. Pure."""
    if cell == "":
        return "empty"
    if WHOLE.match(cell):
        return "whole number"
    if NUMBER.match(cell) or cell in ("inf", "-inf", "nan"):
        return "number"
    if DATE.match(cell):
        return "date"
    if MONTH.match(cell):
        return "month"
    if QUARTER.match(cell):
        return "quarter"
    return "text"


NUMERIC = ("whole number", "number")
# Findings that are the table's own way of writing, each with its reason. They are printed under "by design" and not counted as findings. (test, pattern for the table's name, column or None for the whole table, reason)
BY_DESIGN = (
    ("A4", re.compile(r"^states by company\.tsv$"), "profit", "in this table the column says where a company's profit comes from; it holds words, not an amount"),
    ("A3", re.compile(r"^\d{4}q\d\.tsv$"), "form", "a form type of the SEC can be a number (425)"),
    ("A5", re.compile(r"^(candidate rows|chosen values|reports read)"), None, "the column row holds a line of a report as it is printed, with its blanks"),
)
# (a pattern for the column's name, the classes its filled cells may have, a pattern every filled cell must match or None). The first pattern that fits a name is used. All are the AI's choices.
EXPECTATIONS = (
    (re.compile(r"(_method|_how|_written|_note|_notes|_basis|_as_tagged_how|_taken_out)$"), None, None),
    (re.compile(r"^(company_number|cik)$"), ("whole number",), re.compile(r"^\d{1,10}$")),
    (re.compile(r"^side$"), ("text",), re.compile(r"^(training|test)$")),
    (re.compile(r"^(home_economy|economy)$"), ("text",), re.compile(r"^([A-Z]{2}|\(none\))$")),   # "(none)" is the coverage table's own word for companies without a home economy
    (re.compile(r"^provider$"), ("text",), re.compile(r"^(Tiingo|Alpha Vantage)$")),
    (re.compile(r"^frequency$"), ("text",), re.compile(r"^(year|quarter|month)$")),
    (re.compile(r"^month$"), ("month",), None),
    (re.compile(r"^key_(first|last)_trading_date$"), ("date", "text"), re.compile(r"^(\d{4}-\d{2}-\d{2}|no date)(; (\d{4}-\d{2}-\d{2}|no date))*$")),   # a pair with two rows of the key shows both dates, joined; "no date" stands for a current row
    (re.compile(r"^(date|fiscal_year_end|period_end|date_filed|.*_date|.*_date_in_the_file|first_trading_date|last_trading_date)$"), ("date", "whole number"), re.compile(r"^(\d{4}-\d{2}-\d{2}|(19|20)\d{6})$")),   # the SEC's own tables write a date as eight digits
    (re.compile(r"^year$"), ("whole number",), re.compile(r"^(19|20)\d\d$")),
    (re.compile(r"^(moment|rank|bytes|levels|training_companies|months_in_the_window|split_test_months_that_agree|split_test_months_that_disagree|fiscal_year_ends_with_a_value|years_with_.*)$"), ("whole number",), None),
    (re.compile(r"^(value|value_in_units|profit|price_as_traded|adjusted_price|dividend_cash|split_factor|P0\d_\d+m|[CBIH]\d\d_(?!.*(count_date)).*|B_(?!.*_how$).*|I_.*)$"), NUMERIC, None),
)


def expectation_for(name: str):
    for pattern, classes, form in EXPECTATIONS:
        if pattern.search(name):
            return classes, form
    return None, None


def open_table(path: Path):
    return gzip.open(path, "rt", encoding="utf-8", newline="") if path.suffix == ".gz" else open(path, encoding="utf-8", newline="")


def profile_table(path: Path, plant: str | None) -> tuple[list[dict], list[str]]:
    """(one profile per column, the findings of tests A1 to A5 as lines) for one table."""
    findings: list[str] = []
    with open_table(path) as handle:
        reader = csv.reader(handle, delimiter="\t")
        try:
            header = next(reader)
        except StopIteration:
            return [], [f"A2 | {path.name} | the file is empty"]
        width = len(header)
        names = Counter(header)
        for name, count in names.items():
            if name == "" or count > 1:
                findings.append(f"A2 | {path.name} | heading name {'<empty>' if name == '' else name!r} stands {count} times")
        classes = [Counter() for _ in header]
        distinct = [set() for _ in header]
        capped = [False] * width
        examples = [defaultdict(list) for _ in header]
        broken_form = [0] * width
        broken_examples = [[] for _ in header]
        expectations = [expectation_for(name) for name in header]
        ragged, ragged_examples, blanks, rows = 0, [], 0, 0
        for number, row in enumerate(reader, start=2):
            if number > MAX_ROWS:
                raise ValueError(f"{path.name} has more rows than MAX_ROWS")
            rows += 1
            if plant == "shifted-row" and rows == 5 and width > 3:
                row = row[:2] + row[3:]
            if plant == "text-in-number" and rows == 7:
                row = [("moved here by the planted error" if expectations[position][0] == NUMERIC and cell else cell) for position, cell in enumerate(row)]
            if len(row) != width:
                ragged += 1
                if len(ragged_examples) < EXAMPLES:
                    ragged_examples.append(f"line {number} has {len(row)} cells")
                continue
            for position, cell in enumerate(row):
                kind = cell_class(cell)
                classes[position][kind] += 1
                if cell != cell.strip():
                    blanks += 1
                if kind != "empty":
                    if not capped[position]:
                        distinct[position].add(cell)
                        if len(distinct[position]) > DISTINCT_CAP:
                            capped[position] = True
                    if len(examples[position][kind]) < EXAMPLES:
                        examples[position][kind].append(f"line {number}: {cell[:50]}")
                    wanted_classes, wanted_form = expectations[position]
                    if (wanted_classes is not None and kind not in wanted_classes) or (wanted_form is not None and not wanted_form.match(cell)):
                        broken_form[position] += 1
                        if len(broken_examples[position]) < EXAMPLES:
                            broken_examples[position].append(f"line {number}: {cell[:50]}")
    if ragged:
        findings.append(f"A1 | {path.name} | rows whose number of cells differs from the heading's {width}: {ragged} | {'; '.join(ragged_examples)}")
    if blanks:
        findings.append(f"A5 | {path.name} | cells that begin or end with a blank: {blanks}")
    profiles = []
    for position, name in enumerate(header):
        filled = sum(count for kind, count in classes[position].items() if kind != "empty")
        counts = classes[position]
        merged = Counter({"number": counts["whole number"] + counts["number"], "date": counts["date"], "month": counts["month"], "quarter": counts["quarter"], "text": counts["text"]})
        mixed = ""
        if filled:
            major, major_count = merged.most_common(1)[0]
            minority = filled - major_count
            if 0 < minority < MINORITY_SHARE * filled:
                mixed = f"{minority} of {filled} filled cells are not of the class {major}"
                shown = "; ".join(example for kind in counts if kind != "empty" and (("number" if kind in NUMERIC else kind) != major) for example in examples[position][kind])
                findings.append(f"A3 | {path.name} | column {position} {name!r} | {mixed} | {shown}")
        if broken_form[position]:
            findings.append(f"A4 | {path.name} | column {position} {name!r} | filled cells that do not have the form its name asks for: {broken_form[position]} of {filled} | {'; '.join(broken_examples[position])}")
        profiles.append({"position": position, "column": name, "rows": rows, "empty": counts["empty"], "whole_numbers": counts["whole number"], "numbers_with_a_point": counts["number"], "dates": counts["date"], "months": counts["month"], "quarters": counts["quarter"],
                         "other_text": counts["text"], "different_values": f"more than {DISTINCT_CAP}" if capped[position] else len(distinct[position]),
                         "the_values_if_few": "" if capped[position] or len(distinct[position]) > 12 else " ; ".join(sorted(distinct[position]))[:400],
                         "rule_from_the_name": "none" if expectations[position] == (None, None) else f"classes {expectations[position][0]}; form {expectations[position][1].pattern if expectations[position][1] else 'any'}",
                         "cells_that_break_the_rule": broken_form[position], "mixed": mixed})
    return profiles, findings


def tables_to_read() -> list[Path]:
    paths = []
    for folder in FOLDERS:
        base = PROCESSED / folder
        if base.is_dir():
            paths.extend(sorted(path for path in base.iterdir() if path.is_file() and (path.name.endswith(".tsv") or path.name.endswith(".tsv.gz"))))
    return paths


def number(cell: str) -> float | None:
    try:
        return float(cell)
    except ValueError:
        return None


def price_files() -> list[tuple[str, Path]]:
    return [(provider, path) for provider in ("Tiingo", "Alpha Vantage") for path in sorted((DOWNLOADS / provider).glob("monthly prices *.csv"))]


def check_price_file(provider: str, path: Path, plant: str | None) -> tuple[str, list[str], dict[str, dict[str, str]]]:
    """(what the file is, findings, {date: the row as a dictionary}) for one price file as downloaded."""
    header_wanted = TIINGO_HEADER if provider == "Tiingo" else ALPHA_VANTAGE_HEADER
    with open(path, encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle))
    if not rows or rows[0] != header_wanted:
        return "no price table (another answer of the provider)", [], {}
    findings, by_date, previous = [], {}, None
    names = list(header_wanted)
    if plant == "swapped-price-columns":
        names[1], names[3] = names[3], names[1]
    date_name = names[0]
    for line, row in enumerate(rows[1:], start=2):
        if len(row) != len(names):
            findings.append(f"B1 | {provider} | {path.name} | line {line} has {len(row)} cells, the heading has {len(names)}")
            continue
        record = dict(zip(names, row))
        day = record[date_name][:10]
        if not DATE.match(day):
            findings.append(f"B1 | {provider} | {path.name} | line {line}: the date cell is {record[date_name][:30]!r}")
            continue
        values = {name: number(cell) for name, cell in record.items() if name != date_name}
        if any(value is None for value in values.values()):
            findings.append(f"B1 | {provider} | {path.name} | line {line}: a cell is not a number: {[name for name, value in values.items() if value is None]}")
            continue
        if previous is not None and not (day > previous if provider == "Tiingo" else day < previous):
            findings.append(f"B2 | {provider} | {path.name} | line {line}: the date {day} does not follow {previous} in the provider's order")
        previous = day
        groups = [("open", "high", "low", "close")] + ([("adjOpen", "adjHigh", "adjLow", "adjClose")] if provider == "Tiingo" else [])
        for first, high, low, last in groups:
            slack = TOLERANCE * max(abs(values[high]), 1e-12)
            if not (values[low] - slack <= values[first] <= values[high] + slack and values[low] - slack <= values[last] <= values[high] + slack):
                findings.append(f"B3 | {provider} | {path.name} | line {line} ({day}): {low} {values[low]}, {first} {values[first]}, {last} {values[last]}, {high} {values[high]} are not in order")
        if values["volume"] < 0 or values["volume"] != int(values["volume"]):
            findings.append(f"B3 | {provider} | {path.name} | line {line} ({day}): volume {values['volume']}")
        positive = ["open", "high", "low", "close"] + (["adjOpen", "adjHigh", "adjLow", "adjClose", "splitFactor"] if provider == "Tiingo" else ["adjusted close"])
        if any(values[name] <= 0 for name in positive):
            findings.append(f"B4 | {provider} | {path.name} | line {line} ({day}): a price or the split factor is not above zero: {[name for name in positive if values[name] <= 0]}")
        if values["divCash" if provider == "Tiingo" else "dividend amount"] < 0:
            findings.append(f"B4 | {provider} | {path.name} | line {line} ({day}): the dividend is negative")
        by_date[day] = dict(zip(header_wanted, row))
    return "price table", findings, by_date


def check_company_ratios(plant: str | None) -> list[str]:
    """Test C1: the four built columns of the company table computed again from the row's own cells."""
    path = PROCESSED / "Tables of measures" / "company measures by fiscal year.tsv"
    rules = (("C13_free_cash_flow", lambda r: r["C04_cash_from_operations"] - r["C07_capital_expenditure"], ("C04_cash_from_operations", "C07_capital_expenditure"), 2),
             ("C14_return_on_assets", lambda r: r["C01_net_income"] / r["C02_total_assets"], ("C01_net_income", "C02_total_assets"), 6),
             ("C15_return_on_equity", lambda r: r["C01_net_income"] / r["C03_equity"], ("C01_net_income", "C03_equity"), 6),
             ("C16_equity_against_total_assets", lambda r: r["C03_equity"] / r["C02_total_assets"], ("C03_equity", "C02_total_assets"), 6))
    compared, differing, filled_without_inputs, empty_with_inputs, examples = Counter(), Counter(), Counter(), Counter(), defaultdict(list)
    waiting: dict[tuple[str, str], list[tuple[str, tuple[str, str], int]]] = defaultdict(list)   # rows whose ratio is empty although both inputs stand: (company, fiscal year end) -> [(column, the two inputs, line)]
    item_of_input = {"C01_net_income": "C01", "C02_total_assets": "C02", "C03_equity": "C03", "C04_cash_from_operations": "C04", "C07_capital_expenditure": "C07"}
    with open(path, encoding="utf-8", newline="") as handle:
        for line, row in enumerate(csv.DictReader(handle, delimiter="\t"), start=2):
            for column, rule, inputs, decimals in rules:
                values = {name: number(row[name]) for name in inputs}
                stated = row[column]
                if plant == "wrong-ratio" and line == 9 and stated:
                    stated = f"{float(stated) + 0.5:.{decimals}f}"
                complete = all(value is not None for value in values.values()) and (column == "C13_free_cash_flow" or values[inputs[1]] != 0)
                if stated == "" and not complete:
                    continue
                if stated != "" and not complete:
                    filled_without_inputs[column] += 1
                    if len(examples[column]) < EXAMPLES:
                        examples[column].append(f"line {line}: stated {stated}, an input is empty or zero")
                    continue
                if stated == "" and complete:
                    waiting[(row["company_number"], row["fiscal_year_end"])].append((column, inputs, line))
                    continue
                compared[column] += 1
                again = f"{rule(values):.{decimals}f}"
                if again != stated and abs(float(again) - float(stated)) > 1.5 * 10 ** -decimals:
                    differing[column] += 1
                    if len(examples[column]) < EXAMPLES:
                        examples[column].append(f"line {line}: stated {stated}, computed again {again}")
    # The builder's text: a ratio is built "only where both values are in one currency". The currency of each input is the unit of its row in the item table of stage 6 (the profit's in the profit table of stage 4); it is read here for the waiting rows only.
    # Since 2026-11-30 22:36 (decision record, entry 461) the builder also builds a measure only from two values of one annual report; the report of each input is read from the same two tables (a table written before that has no column report).
    # Since 2026-12-01 (decision record, entry 465) a value that stage 6 read from another filing because the row's report lacks the item counts as a value of the row's report; its note says that it was read there.
    # Such a value is given the row's own report here (the one report of the row's other values), so that an empty ratio of such a value and a value of the row's report is NOT explained away as "two reports".
    units: dict[tuple[str, str], dict[str, str]] = defaultdict(dict)
    reports: dict[tuple[str, str], dict[str, str]] = defaultdict(dict)
    own_reports: dict[tuple[str, str], set[str]] = defaultdict(set)
    read_elsewhere: dict[tuple[str, str], set[str]] = defaultdict(set)
    if waiting:
        with gzip.open(PROCESSED / "Company item values" / "item values by company and fiscal year.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                key = (row["company_number"], row["fiscal_year_end"])
                if key not in waiting:
                    continue
                if "that states the same values as the row's report" in row.get("note", ""):
                    read_elsewhere[key].add(row["item"])
                elif row["item"] != "C10_cover_page_count":
                    own_reports[key].add(row.get("report", ""))
                if row["item"] in ("C02", "C03", "C04", "C07"):
                    units[key][row["item"]] = row["unit"]
                    reports[key][row["item"]] = row.get("report", "")
        for key, items in read_elsewhere.items():
            if len(own_reports[key]) == 1:
                for item in items & set(reports[key]):
                    reports[key][item] = next(iter(own_reports[key]))
        with open(PROCESSED / "Company profit" / "profit by company and year.tsv", encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                key = (row["company_number"], row["fiscal_year_end"])
                if key in waiting:
                    units[key]["C01"] = row["unit"]
                    reports[key]["C01"] = row.get("report", "")
    two_currencies, two_reports = Counter(), Counter()
    for key, cases in waiting.items():
        for column, inputs, line in cases:
            first, second = (units[key].get(item_of_input[name]) for name in inputs)
            if first is not None and second is not None and first != second:
                two_currencies[column] += 1
            elif reports[key].get(item_of_input[inputs[0]], "") != reports[key].get(item_of_input[inputs[1]], ""):
                two_reports[column] += 1
            else:
                empty_with_inputs[column] += 1
                if len(examples[column]) < EXAMPLES:
                    examples[column].append(f"line {line}: empty although both inputs stand in one currency ({first}, {second})")
    lines = []
    for column, _rule, inputs, _decimals in rules:
        lines.append(f"C1 | {column} from {' and '.join(inputs)} | rows compared {compared[column]} | rows that differ {differing[column]} | filled although an input is empty or zero {filled_without_inputs[column]} | empty although both inputs stand in one currency {empty_with_inputs[column]} | "
                     f"empty by the builder's rule, the two inputs being in different currencies {two_currencies[column]} | empty by the builder's rule, the two inputs being read from two annual reports {two_reports[column]}" + (f" | {'; '.join(examples[column])}" if examples[column] else ""))
    lines.append(f"C1 | rows of the company table with a ratio left empty because its two inputs are in different currencies {sum(1 for key, cases in waiting.items() if any(units[key].get(item_of_input[inputs[0]]) != units[key].get(item_of_input[inputs[1]]) for _column, inputs, _line in cases))} | companies with a row in which a ratio is empty although both of its inputs have a value, for any reason {len({key[0] for key in waiting})}")
    return lines


FIRST_MONTH, LAST_MONTH = "2009-12", "2025-12"   # the builder's own text: rows for the month-ends from 2009-12 to 2025-11; no holding period ends after 2025-12
HOLDINGS = (1, 3, 6, 12, 24, 36, 60)
MARGIN_DAYS = 31                                  # the builder's own text: a company gets a symbol's months only inside the trading dates of the key, a month of margin on each side


def month_number(month: str) -> int:
    """'2010-03' as a count of months. Pure."""
    return int(month[:4]) * 12 + int(month[5:7]) - 1


def day_number(date: str) -> int:
    """A date YYYY-MM-DD as a count of days (the proleptic Gregorian ordinal). Pure."""
    import datetime
    return datetime.date(int(date[:4]), int(date[5:7]), int(date[8:10])).toordinal()


def inside_the_key(date: str, spans: list[tuple[str, str]]) -> bool:
    """Whether a date lies inside one of the spans of trading dates, with MARGIN_DAYS of margin at each end; an empty end of a span sets no bound. Pure."""
    day = day_number(date)
    return any((not first or day >= day_number(first) - MARGIN_DAYS) and (not last or day <= day_number(last) + MARGIN_DAYS) for first, last in spans)


def spans_of(first_cell: str, last_cell: str) -> list[tuple[str, str]]:
    """The spans of trading dates from the two cells of the table of pairs; a pair with two rows of the key has both, joined by '; ', and 'no date' where a date is missing. Pure."""
    firsts, lasts = first_cell.split("; "), last_cell.split("; ")
    return [("" if first in ("", "no date") else first, "" if last in ("", "no date") else last) for first, last in zip(firsts, lasts)]


def check_price_table(files: dict[tuple[str, str], dict[str, dict[str, str]]], pairs: dict[tuple[str, str, str], dict[str, str]], plant: str | None) -> tuple[list[str], int]:
    """Tests C2 and C3 on the price table: (lines to print, number of faults).
    files: {(provider, file name): {date: the row of the price file as downloaded}}. pairs: {(company, symbol, provider): the row of the table of pairs}.
    Everything is computed from the price file with the lines below, by the definitions in the builder's own text; no function of the builder is called."""
    path = PROCESSED / "Tables of measures" / "month-end prices and price changes.tsv.gz"
    counts, faults = Counter(), Counter()
    examples = defaultdict(list)

    def fault(label: str, text: str) -> None:
        faults[label] += 1
        if len(examples[label]) < EXAMPLES:
            examples[label].append(text)

    def close_pair(rows: list[dict]) -> None:
        if not rows:
            return
        company, symbol, provider = rows[0]["company_number"], rows[0]["symbol"], rows[0]["provider"]
        counts["pairs of company and symbol with rows"] += 1
        pair = pairs.get((company, symbol, provider))
        source = files.get((provider, pair["file"])) if pair else None
        if not source:
            fault("C3 no price file found for the pair", f"{company} {symbol} {provider}")
            return
        spans = spans_of(pair["key_first_trading_date"], pair["key_last_trading_date"])
        month_ends: dict[int, dict] = {}
        for day, raw in source.items():   # the last row of each calendar month of the file
            index = month_number(day[:7])
            if index not in month_ends or day > month_ends[index]["day"]:
                names = ("close", "adjClose", "divCash", "splitFactor") if provider == "Tiingo" else ("close", "adjusted close", "dividend amount", None)
                month_ends[index] = {"day": day, "close": float(raw[names[0]]), "adjusted": float(raw[names[1]]), "dividend": float(raw[names[2]] or 0), "split": None if names[3] is None else float(raw[names[3]] or 1)}
        previous = None
        for row in rows:
            counts["rows of the price table"] += 1
            if previous is not None and not row["month"] > previous:
                fault("C2 months out of order or repeated", f"{company} {symbol}: {row['month']} after {previous}")
            previous = row["month"]
            if row["date"][:7] != row["month"]:
                fault("C2 the date lies outside the month of its row", f"{company} {symbol}: date {row['date']} in the row of {row['month']}")
            if not FIRST_MONTH <= row["month"] < LAST_MONTH:
                fault("C2 a row outside 2009-12 to 2025-11", f"{company} {symbol} {row['month']}")
            start = month_number(row["month"])
            now = month_ends.get(start)
            if now is None or now["day"] != row["date"]:
                fault("C3 the row's date is not the last date of its month in the price file", f"{company} {symbol} {row['date']} against {now['day'] if now else 'no row of that month'}")
                continue
            if not inside_the_key(row["date"], spans):
                fault("C3 a row outside the key's trading dates", f"{company} {symbol} {row['date']} against {spans}")
            for column, name in (("price_as_traded", "close"), ("adjusted_price", "adjusted"), ("dividend_cash", "dividend"), ("split_factor", "split")):
                stated = row[column]
                if plant == "wrong-price" and counts["rows of the price table"] == 11 and column == "price_as_traded":
                    stated = f"{float(stated) * 2:.6f}"
                if now[name] is None:
                    if stated != "":
                        fault(f"C3 {column} is filled although the provider's file has no such cell", f"{company} {symbol} {row['date']}: {stated}")
                    continue
                if stated == "" or abs(float(stated) - now[name]) > 5.1e-7 + 1e-9 * abs(now[name]):
                    fault(f"C3 {column} differs from the price file", f"{company} {symbol} {row['date']}: table {stated!r}, file {now[name]}")
                else:
                    counts[f"C3 cells equal to the price file: {column}"] += 1
            for holding in HOLDINGS:
                end = month_ends.get(start + holding)
                usable = start + holding <= month_number(LAST_MONTH) and end is not None and inside_the_key(end["day"], spans)
                stated_adjusted, stated_traded = row[f"P02_{holding}m"], row[f"P01_{holding}m"]
                if not usable:
                    if stated_adjusted != "" or stated_traded != "":
                        fault("C2 a price change is filled although its period is not usable", f"{company} {symbol} {row['month']} {holding}m: P01 {stated_traded!r} P02 {stated_adjusted!r}")
                    else:
                        counts["C2 periods not usable (after 2025-12, no month-end in the file, or outside the key's dates): both cells empty"] += 1
                    continue
                if now["adjusted"] > 0:
                    again = end["adjusted"] / now["adjusted"] - 1
                    if stated_adjusted == "" or abs(again - float(stated_adjusted)) > 1.0e-6:
                        fault("C2 P02 differs from adjusted price at the end / adjusted price at the start - 1", f"{company} {symbol} {row['month']} P02_{holding}m: table {stated_adjusted!r}, computed again {again:.6f}")
                    else:
                        counts["C2 P02 cells equal to the value computed again"] += 1
                elif stated_adjusted != "":
                    fault("C2 P02 is filled although the adjusted price at the start is not above zero", f"{company} {symbol} {row['month']}")
                between = [month_ends.get(index) for index in range(start + 1, start + holding + 1)]
                can_have_traded = provider == "Tiingo" and pair["P01_written"] == "yes" and now["close"] > 0 and all(month is not None and month["split"] is not None for month in between)
                if not can_have_traded:
                    if stated_traded != "":
                        fault("C2 P01 is filled although the builder's text says it is not built here", f"{company} {symbol} {row['month']} P01_{holding}m {stated_traded!r}")
                    else:
                        counts["C2 P01 cells empty by the builder's text (second provider, split test not passed, or a month-end missing in between)"] += 1
                    continue
                factor = 1.0
                for month in between:
                    factor *= month["split"]
                again = end["close"] * factor / now["close"] - 1
                if stated_traded == "" or abs(again - float(stated_traded)) > 1.0e-6:
                    fault("C2 P01 differs from traded price at the end x split factors / traded price at the start - 1", f"{company} {symbol} {row['month']} P01_{holding}m: table {stated_traded!r}, computed again {again:.6f}")
                else:
                    counts["C2 P01 cells equal to the value computed again"] += 1

    current_key, rows = None, []
    with gzip.open(path, "rt", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            key = (row["company_number"], row["symbol"], row["provider"])
            if key != current_key:
                close_pair(rows)
                current_key, rows = key, []
            rows.append(row)
    close_pair(rows)
    lines = [f"count | {label} | {counts[label]}" for label in sorted(counts)]
    lines += [f"FAULT | {label} | {faults[label]} | {'; '.join(examples[label])}" for label in sorted(faults)]
    return lines, sum(faults.values())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--plant-error", choices=("shifted-row", "text-in-number", "swapped-price-columns", "wrong-ratio", "wrong-price"))
    arguments = parser.parse_args(argv)
    plant = arguments.plant_error
    csv.field_size_limit(10 ** 8)
    findings_total = 0

    tables = tables_to_read()
    by_design: Counter = Counter()
    columns_total = rows_total = 0
    report_rows = []
    for path in tables:
        profiles, findings = profile_table(path, plant)
        columns_total += len(profiles)
        rows_total += profiles[0]["rows"] if profiles else 0
        for profile in profiles:
            report_rows.append({"folder": path.parent.name, "table": path.name, **profile})
        for line in findings:
            test = line.split(" | ", 1)[0]
            column = re.search(r"\| column \d+ '([^']*)'", line)
            reason = next((why for code, pattern, name, why in BY_DESIGN if code == test and pattern.search(path.name) and (name is None or (column and column.group(1) == name))), None)
            if reason is None:
                print(f"finding | {path.parent.name} | {line}")
                findings_total += 1
            else:
                by_design[(test, path.parent.name, reason)] += 1
    for (test, folder, reason), count in sorted(by_design.items()):
        print(f"by design | {folder} | {test} | columns or tables {count} | {reason}")
    print(f"A | tables read {len(tables)} | columns {columns_total} | rows {rows_total} | findings of tests A1 to A5 {findings_total} | of the table's own way of writing, not counted {sum(by_design.values())}")
    if plant is None and report_rows:
        with open(REPORT, "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(report_rows[0]), delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(report_rows)
        print(f"A | profile of every column written to {REPORT.name} | rows {len(report_rows)}")

    files, kinds, price_findings, raw_rows = {}, Counter(), 0, 0
    for provider, path in price_files():
        kind, findings, by_date = check_price_file(provider, path, plant)
        kinds[(provider, kind)] += 1
        raw_rows += len(by_date)
        files[(provider, path.name)] = by_date
        for line in findings[:EXAMPLES * 4]:
            print(f"finding | {line}")
        price_findings += len(findings)
    for (provider, kind), count in sorted(kinds.items()):
        print(f"B | price files of {provider} | {kind} | {count}")
    print(f"B | rows of prices read from the price files {raw_rows} | findings of tests B1 to B4 {price_findings}")
    findings_total += price_findings

    for line in check_company_ratios(plant):
        print(line)
        findings_total += sum(int(part.rsplit(" ", 1)[1]) for part in line.split(" | ")[3:6]) if " from " in line else 0
    pairs = {}
    with open(PROCESSED / "Tables of measures" / "price files by company and symbol.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            pairs[(row["company_number"], row["symbol"], row["provider"])] = row
    lines, price_table_faults = check_price_table(files, pairs, plant)
    for line in lines:
        print(line)
    findings_total += price_table_faults
    print(f"total | findings {findings_total}")
    return 1 if findings_total else 0


if __name__ == "__main__":
    sys.exit(main())
