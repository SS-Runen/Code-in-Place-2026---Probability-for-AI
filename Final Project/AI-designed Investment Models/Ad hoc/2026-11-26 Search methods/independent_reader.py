#!/usr/bin/env python3
"""A second reader of statement values that shares no code with the pattern reader (`General tools/read_values_from_report_text.py`).

Written by the AI (Claude Fable 5.2) on 2026-11-26 (student's order "Yes, build and test", after the analysis that most failures lie in the one reader all search methods share). Purpose: two readers that fail in different ways, so that agreement between them can serve as a sign that a value is right.

How it differs from the pattern reader:
- Balance sheet: found by arithmetic, not by names. Two rows at least 4 rows apart with the same amounts in every column (within 2), with at least three rows of amounts between them, under a balance sheet title where one is found: the first is total assets, the second the closing total. Equity: the row that, added to an earlier row, gives the closing total; else a row named as equity closest to the closing total; else an unnamed row right before it.
- Column: the dates of the heading rows are put in order; the column of the latest date is taken. Check that does not use the heading: the closing cash of the cash flow statement must equal the cash row of the balance sheet in that column; if it equals another column only, that column is taken.
- Scale: the words between a statement's title and its first row of amounts are joined before they are searched, so scale words split over rows are found; a statement without scale words takes the scale of another statement of the same set.
- Net income: the amount of the first line of the cash flow statement is looked up in the income statement; if lines "attributable to" owners and to non-controlling interests follow, the owners' line is taken (also when its name stands on the row before).
- Revenue: the rows of the income statement above the first cost or expense row; a row that is the sum of the rows above it is the total; else the single row with a revenue word.
- Rows with more amounts than the statement has columns (a note number, amounts inside a name) keep only the last amounts.
Limits: reads one set of statements per report (the first document with a balancing pair); computes nothing into the output (every number is one printed in the report); gives no value where its rules do not settle one. Input: a text file of numbered rows with "=== DOCUMENT <type> ===" lines. Memory: one report's rows at a time; the search for a balancing pair looks at most 200 rows ahead of each row.

Commands: `run --texts <folder> --out <table>` writes the answers in the form of `search_methods.py` (method name "independent reader"); refuses if the table exists.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

ITEM_NAMES = ["total_assets", "total_liabilities_and_equity", "equity", "physical_assets", "revenue", "interest_or_investment_income", "net_income", "cash_from_operations", "capital_expenditure"]
MONTH = r"(?:january|february|march|april|may|june|july|august|september|october|november|december|jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec)"
MONTH_NUMBER = {name: number for number, names in enumerate([("january", "jan"), ("february", "feb"), ("march", "mar"), ("april", "apr"), ("may",), ("june", "jun"), ("july", "jul"), ("august", "aug"), ("september", "sep", "sept"), ("october", "oct"), ("november", "nov"), ("december", "dec")], start=1) for name in names}
NUMBER = r"\(?\s?(?:-(?=[\d$]))?\$?\s?\d[\d,]*(?:\.\d+)?\s?\)?"  # a minus sign counts only right before the digits or the currency sign; "$ - $ 18,784" is a dash and then 18,784 (fault found by test T01)
DASH = r"(?<![\w.,)])[-–—]+(?![\w.,(])"
PIECE = re.compile(r"[($]*-?\$?\(?-?\d[\d,]*(?:\.\d+)?\)?%?|[-–—]+|[$()]+|nil", re.I)  # one whitespace-separated piece of the amounts at the end of a row
ONE_AMOUNT = re.compile(NUMBER + "|" + DASH + r"|\bnil\b", re.I)
YEAR = re.compile(r"\b(?:19[89]\d|20[0-2]\d)\b")
DATE = re.compile(r"\b(" + MONTH + r")\b\.?\s+(\d{1,2})\b,?\s*((?:19[89]\d|20[0-2]\d))?|\b(\d{1,2})\s+(" + MONTH + r")\b\.?,?\s*((?:19[89]\d|20[0-2]\d))?", re.I)
HEADING_WORDS = re.compile(r"\b(?:" + MONTH + r"|unaudited|audited|restated|as\s+of|as\s+at|years?|ended|ending|for|the|months?|three|six|nine|twelve|weeks?|fiscal|period|periods|and|notes?|inception|to|date|through|cumulative|from|since|at|successor|predecessor|company|consolidated|actual|in|thousands|millions|usd|us|rmb)\b|[\d,.$()\-–—/:*']", re.I)
TITLE = {
    "balance": re.compile(r"balance\s+sheets?|statements?\s+of\s+financial\s+(?:position|condition)|statements?\s+of\s+assets\s+and\s+liabilities|statements?\s+of\s+net\s+assets|statements?\s+of\s+condition", re.I),
    "income": re.compile(r"statements?\s+of\s+(?:consolidated\s+)?(?:operations|income|earnings|loss|comprehensive\s+(?:income|loss|earnings)|profit\s+or\s+loss|expenses|activities|revenues?)|income\s+statements?|profit\s+and\s+loss|statements?\s+of\s+(?:net\s+)?(?:loss|income)\s+and\s+comprehensive", re.I),
    "cash": re.compile(r"statements?\s+of\s+(?:consolidated\s+)?cash\s+flows?|cash\s+flows?\s+statements?", re.I),
}
SCALE = re.compile(r"\b(thousand|million|billion)s\b|\b(?:in|of)\s+(thousand|million|billion)\b|\(\s*(000)'?s?\s*(?:omitted)?\s*\)|[$'\u2019]\s*(000)'?s?\b(?![,.\d])|\b(000)'?s\s+omitted", re.I)  # searched only in the few heading rows of a statement, so the plural word alone counts
EQUITY_NAME = re.compile(r"equity|deficit|deficiency|capital|net\s+assets|net\s+liabilities|trust\s+corpus", re.I)
TOTAL_START = re.compile(r"^\W{0,4}(?:total|net)\b", re.I)
PHYSICAL = re.compile(r"property|plant|equipment|fixed\s+assets|premises|vessels|oil\s+and\s+gas\s+propert|mineral\s+(?:propert|rights|reserves|interests)|mining\s+(?:propert|assets)|real\s+estate", re.I)
NOT_PHYSICAL = re.compile(r"held\s+for\s+sale|deposits?\s+(?:on|for)|^\W*(?:less|accumulated)\b|liabilit|payable|obligation|deferred|intangible|investments?\s+in\b", re.I)
ACCUMULATED = re.compile(r"accumulated\s+(?:depreciation|amortization|depletion)|^\W*less\b", re.I)
REVENUE_WORD = re.compile(r"revenues?|sales|turnover|\bfees\b", re.I)
COST_WORD = re.compile(r"\bcosts?\b|\bexpenses?\b|\bexpenditures?\b|\bgross\s+(?:profit|margin|loss)\b|\bloss\b|\bdepreciation\b", re.I)
INTEREST_INCOME = re.compile(r"\b(?:interest|investment|dividends?|finance|financial)\b.*\bincome\b|\bincome\b.*\b(?:interest|investments?|dividends?)\b|^\W*interest\s+and\s+dividends\W*$", re.I)
NOT_INTEREST_INCOME = re.compile(r"expense|\bnet\b|loss|before|per\s+share|tax|after\s+provision|non-?\s?interest", re.I)
NET_INCOME_NAME = re.compile(r"\bnet\s+(?:income|loss|earnings|profit)|\b(?:loss|profit|income|earnings)\s+for\s+the\s+(?:year|period)|net\s+(?:increase|decrease)[\w\s()]*in\s+net\s+assets|comprehensive\s+(?:loss|income)\s+for\s+the", re.I)
NOT_NET_INCOME_NAME = re.compile(r"per\s+(?:common\s+|ordinary\s+)?(?:share|unit|ads)|before|non-?\s?controlling|minority|continuing|discontinued|adjustments?\s+to", re.I)
OWNERS = re.compile(r"attributable\s+to|parent|owners|shareholders|stockholders|controlling\s+interest|common\s+(?:share|stock)|the\s+company", re.I)
NON_CONTROLLING = re.compile(r"non-?\s?controlling|minority", re.I)
OPERATING = re.compile(r"operating\s+activities|\boperations\b", re.I)
OPERATING_TOTAL = re.compile(r"net\s+cash|cash\s+(?:flows?\s+)?(?:provided|used|generated|from|\(used|\(provided)|^\W*total\b|cash\s+flows?\s+(?:used|provided|from)", re.I)
INVESTING = re.compile(r"investing\s+activities", re.I)
FINANCING = re.compile(r"financing\s+activities|cash\s+flows?\s+from\s+financing", re.I)
CAPEX = re.compile(r"(?:purchases?|acquisitions?|additions?|expenditures?|payments?|cost|investments?)\b.*\b(?:property|equipment|fixed\s+assets?|plant|capital|vessels?|oil\s+and\s+gas|mineral|exploration|premises|leasehold|software|drilling|construction)|capital\s+expenditures?|(?:equipment|property|fixed\s+assets?)\s+(?:purchase[sd]?|acquired|additions|acquisitions?)|^\W*(?:fixed\s+assets|property\s+(?:and|&)\s+equipment|exploration\s+and\s+evaluation\s+expenditures?)\W*$", re.I)
NOT_CAPEX = re.compile(r"proceeds|sale\s+of|disposal|business(?:es)?\b|subsidiar|securities|investments?\s+in\s+(?:affiliate|joint|unconsolidated)", re.I)
CASH_NAME = re.compile(r"^\W*cash\b", re.I)
CASH_END = re.compile(r"cash[\w\s,]*(?:end\s+of|at\s+end|ending)|\bend\s+of\s+(?:the\s+)?(?:period|year|quarter)|\bending\s+(?:cash|balance)", re.I)
MAX_GAP = 200  # rows looked ahead for the closing total of a balance sheet
MIN_GAP = 4
STATEMENT_ROWS = 260  # a statement is read at most this many rows below its title
TOLERANCE = 2


def amounts_of(text: str) -> tuple[str, list[tuple[int, str]]]:
    """Pure: the name of a row and the amounts at its end, each as (signed whole number of the printed digits without the decimal part, printed digits with sign). A dash or "nil" in a column is 0. A row without amounts at its end returns (text, [])."""
    words = text.split()
    cut = len(words)
    while cut > 0 and PIECE.fullmatch(words[cut - 1]):  # walks back from the end over pieces of amounts; one pass, no backtracking over the row
        cut -= 1
    tail = " ".join(words[cut:])
    if not re.search(r"\d|[-–—]|nil", tail, re.I):
        return text.strip(), []
    name = " ".join(words[:cut])
    values = []
    for token in ONE_AMOUNT.findall(tail):
        digits = re.sub(r"[^\d.]", "", token)
        if not digits or digits == ".":
            values.append((0, "0"))
            continue
        negative = "(" in token or "-" in token
        whole = int(digits.split(".")[0] or "0")
        values.append((-whole if negative else whole, ("-" if negative else "") + digits))
    return name, values


def is_date_heading(text: str) -> bool:
    """Pure: a row of dates and years only (a column heading), not a row of amounts."""
    return bool(YEAR.search(text) or DATE.search(text)) and not HEADING_WORDS.sub("", text).strip()


def dates_in(text: str) -> list[tuple[int, int, int]]:
    """Pure: the dates of a heading text in the order printed, as (year, month, day); a year alone is (year, 0, 0). A date without a year takes the next year printed after it."""
    found = []
    for match in re.finditer(DATE.pattern + r"|" + YEAR.pattern, text, re.I):
        month_first, day_first, year_first, day_second, month_second, year_second = match.groups()
        if month_first:
            found.append([int(year_first) if year_first else 0, MONTH_NUMBER[month_first.lower()], int(day_first), match.start()])
        elif month_second:
            found.append([int(year_second) if year_second else 0, MONTH_NUMBER[month_second.lower()], int(day_second), match.start()])
        else:
            found.append([int(match.group(0)), 0, 0, match.start()])
    waiting = [entry for entry in found if entry[0] == 0]
    plain_years = [entry for entry in found if entry[1] == 0 and entry[0]]
    if waiting and plain_years:  # "December 31," on one row and "2009 2008" on the next: the years belong to the dates
        if len(waiting) == len(plain_years):
            for entry, year in zip(waiting, plain_years):
                entry[0] = year[0]
            found = waiting
        elif len(waiting) == 1:
            found = [[year[0], waiting[0][1], waiting[0][2], year[3]] for year in plain_years]
    return [(entry[0], entry[1], entry[2]) for entry in found if entry[0]]


def parse(lines: list[str]) -> list[dict]:
    """Pure: the rows of one document as dictionaries with row number, text, name and amounts; rows of dates only get no amounts."""
    rows = []
    for line in lines:
        head, _, text = line.partition("\t")
        if not head.isdigit():
            continue
        text = text.strip()
        if is_date_heading(text):
            rows.append({"n": int(head), "text": text, "name": text, "values": [], "heading": True})
        else:
            name, values = amounts_of(text)
            if values and all(1980 <= v[0] <= 2029 and "," not in v[1] and "." not in v[1] for v in values):
                values = []  # years, not amounts
            rows.append({"n": int(head), "text": text, "name": name, "values": values, "heading": False})
    for k in range(1, len(rows)):  # a name that runs over two rows: the row before has no amounts, does not end with a colon, and this row's own name is empty or starts in lower case
        row, before = rows[k], rows[k - 1]
        if row["values"] and not before["values"] and not before["heading"] and 0 < len(before["text"]) < 120 and not before["text"].rstrip().endswith(":") and row["name"][:1].islower():
            row["name"] = before["text"] + " " + row["name"]
    return rows


def last(values: list, count: int) -> list:
    return values[-count:] if count and len(values) > count else values


def same_amounts(a: list, b: list) -> bool:
    count = min(len(a), len(b))
    return count >= 1 and all(abs(x[0] - y[0]) <= TOLERANCE for x, y in zip(a[-count:], b[-count:]))


def balancing_pairs(rows: list[dict]) -> list[tuple[int, int]]:
    """Pure: index pairs (first, second) of rows with the same amounts in every column, 4 to 200 rows apart, a positive amount among them, and at least three rows of amounts between them of which at least half have as many columns. (Parts of equity such as paid-in capital can be larger than total assets, so no bound on the rows between is used.) Bounded: each row is compared with at most 200 rows after it."""
    pairs = []
    for i, row in enumerate(rows):
        if not row["values"] or max(v[0] for v in row["values"]) <= 0:
            continue
        exact = max(abs(v[0]) for v in row["values"]) < 1000  # small amounts must be equal to the unit; page numbers of a table of contents are not totals
        for j in range(i + MIN_GAP, min(i + MAX_GAP, len(rows))):
            other = rows[j]
            if not other["values"] or len(other["values"]) != len(row["values"]) or not same_amounts(row["values"], other["values"]):
                continue
            if exact and [v[0] for v in row["values"]] != [v[0] for v in other["values"]]:
                continue
            between = [r for r in rows[i + 1:j] if r["values"]]
            if len(between) < 3 or sum(len(r["values"]) == len(row["values"]) for r in between) * 2 < len(between):
                continue
            pairs.append((i, j))
    return pairs


def title_above(rows: list[dict], index: int, kind: str, reach: int = 90) -> int | None:
    """Pure: index of the nearest row above `index` (within `reach`) that holds the title of a statement of this kind and no amounts."""
    for k in range(index, max(index - reach, -1), -1):
        if not rows[k]["values"] and len(rows[k]["text"]) < 160 and TITLE[kind].search(rows[k]["text"]):
            return k
    return None


def statement_after_title(rows: list[dict], kind: str, start: int, stop: int) -> tuple[int, int] | None:
    """Pure: (title index, index one past the statement) of the first title of this kind between start and stop that is followed within 30 rows by at least 4 rows of amounts (a table of contents line is not)."""
    other_titles = [TITLE[name] for name in TITLE if name != kind]
    for k in range(max(start, 0), min(stop, len(rows))):
        row = rows[k]
        if row["values"] or len(row["text"]) > 160 or not TITLE[kind].search(row["text"]):
            continue
        if sum(1 for r in rows[k + 1:k + 31] if r["values"]) < 4:
            continue
        end = min(k + STATEMENT_ROWS, len(rows))
        seen_amounts = 0
        for m in range(k + 1, end):
            if rows[m]["values"]:
                seen_amounts += 1
            elif seen_amounts >= 4 and len(rows[m]["text"]) < 160 and any(pattern.search(rows[m]["text"]) for pattern in other_titles) and not TITLE[kind].search(rows[m]["text"]):
                end = m
                break
        return k, end
    return None


def column_count(rows: list[dict]) -> int:
    counts = Counter(len(r["values"]) for r in rows if r["values"])
    return counts.most_common(1)[0][0] if counts else 0


def heading_zone(rows: list[dict], title: int | None, first_amounts: int) -> str:
    start = max((title - 3) if title is not None else first_amounts - 15, 0)
    return " ".join(r["text"] for r in rows[start:first_amounts] if len(r["text"]) < 200)


def latest_column(zone: str, columns: int) -> tuple[int, str, bool]:
    """Pure: (index of the column of the latest date, its year, whether the heading settled it). The heading settles it when it holds exactly as many dates as there are columns; with twice as many (two rows of headings) the first half is used; else column 0."""
    dates = dates_in(zone)
    if columns and len(dates) == 2 * columns:
        dates = dates[:columns]
    elif columns and len(dates) > columns:
        dates = dates[-columns:]  # dates of a title line or of an inception date stand before the dates of the columns
    if columns and len(dates) == columns:
        best = max(range(columns), key=lambda k: (dates[k], -k))
        return best, str(dates[best][0]), True
    years = [d[0] for d in dates]
    return 0, (str(max(years)) if years else ""), False


def scale_of(zone: str) -> str:
    match = SCALE.search(zone)
    if not match:
        return ""
    word = next(group for group in match.groups() if group)
    return "thousands" if word == "000" else word.lower() + "s"


def read_statement(rows: list[dict], title: int | None, start: int, end: int) -> dict:
    """Pure: the rows of amounts of one statement cut to its number of columns, with the column of the latest date, the year and the scale words of its heading."""
    body = [r for r in rows[start:end] if r["values"]]
    columns = column_count(body)
    first_amounts = next((k for k in range(start, end) if rows[k]["values"]), start)
    zone = heading_zone(rows, title, first_amounts)
    dated = len(dates_in(zone))
    wide = [r for r in body if len(r["values"]) == columns]
    note_like = sum(abs(r["values"][0][0]) < 200 and "," not in r["values"][0][1] and "." not in r["values"][0][1] for r in wide)
    if dated == columns - 1 and dated >= 1 and sum(len(r["values"]) == dated for r in body) >= 2 and note_like * 5 >= len(wide) * 4:
        columns = dated  # most rows carry a note number besides the amounts: the heading's dates say how many columns of amounts there are (fault found by tests T27 to T29)
    column, year, settled = latest_column(zone, columns)
    return {"rows": rows, "start": start, "end": end, "columns": columns, "column": column, "year": year, "settled": settled, "scale": scale_of(zone)}


def value_at(row: dict, statement: dict):
    values = last(row["values"], statement["columns"])
    if len(values) != statement["columns"] or statement["column"] >= len(values):
        return None
    return values[statement["column"]]


def name_with_row_before(rows: list[dict], index: int) -> str:
    """Pure: the name of a row, with the text of the row before when that row has no amounts (a name that runs over two rows)."""
    before = rows[index - 1]["text"] if index > 0 and not rows[index - 1]["values"] and len(rows[index - 1]["text"]) < 120 else ""
    return (before + " " + rows[index]["name"]).strip()


def read_report(lines: list[str]) -> dict[str, tuple[str, str, str, int]]:
    """Pure: item -> (number with sign, scale, year, row number) for one document's lines; items the rules do not settle are absent."""
    rows = parse(lines)
    answers: dict[str, tuple[str, str, str, int]] = {}
    pairs = balancing_pairs(rows)
    def other_title_between(i: int, j: int) -> bool:
        return any(not rows[k]["values"] and len(rows[k]["text"]) < 160 and (TITLE["income"].search(rows[k]["text"]) or TITLE["cash"].search(rows[k]["text"])) for k in range(i, j))

    pairs = [(i, j) for i, j in pairs if not other_title_between(i, j)]  # both totals stand in one statement
    if pairs:  # pairs of small numbers (page numbers, counts) are dropped when a pair at least a hundred times larger exists
        largest = max(max(abs(v[0]) for v in rows[i]["values"]) for i, _ in pairs)
        pairs = [(i, j) for i, j in pairs if max(abs(v[0]) for v in rows[i]["values"]) * 100 >= largest]
    titled = [(i, j) for i, j in pairs if title_above(rows, i, "balance") is not None]
    balance = None
    if titled or pairs:
        i, _ = (titled or pairs)[0]
        j = max(second for first, second in pairs if first == i)
        equal_rows = [k for k in range(i, j) if rows[k]["values"] and len(rows[k]["values"]) == len(rows[j]["values"]) and same_amounts(rows[k]["values"], rows[j]["values"]) and j - k >= 3]
        assets_row = equal_rows[-1] if equal_rows else i
        title = title_above(rows, i, "balance")
        start = (title + 1) if title is not None else max(i - 60, 0)
        balance = read_statement(rows, title, start, j + 1)
        balance["assets_row"], balance["closing_row"] = assets_row, j
    after = balance["closing_row"] if balance else 0
    statements = {}
    for kind in ("income", "cash"):
        if balance:  # the statement of this kind that starts nearest to the balance sheet, before or after it
            choices = []
            position = max(balance["start"] - 600, 0)
            while position < min(balance["closing_row"] + 600, len(rows)):
                candidate = statement_after_title(rows, kind, position, min(balance["closing_row"] + 600, len(rows)))
                if not candidate:
                    break
                if not (balance["start"] - 1 <= candidate[0] <= balance["closing_row"]):
                    choices.append(candidate)
                position = candidate[0] + 1
            found = min(choices, key=lambda c: min(abs(c[0] - balance["closing_row"]), abs(c[1] - balance["start"]))) if choices else None
        else:
            found = statement_after_title(rows, kind, 0, len(rows))
        if found:
            statements[kind] = read_statement(rows, found[0], found[0] + 1, found[1])
    cash_flow, income = statements.get("cash"), statements.get("income")
    if balance and cash_flow:  # the column check that does not rest on the heading
        cash_row = next((r for r in rows[balance["start"]:balance["assets_row"]] if r["values"] and CASH_NAME.search(r["name"])), None)
        end_row = next((r for r in reversed(rows[cash_flow["start"]:cash_flow["end"]]) if r["values"] and CASH_END.search(r["name"])), None)
        if cash_row and end_row:
            closing = value_at(end_row, cash_flow)
            cash_values = last(cash_row["values"], balance["columns"])
            if closing is not None and len(cash_values) == balance["columns"]:
                fits = [k for k, value in enumerate(cash_values) if abs(value[0] - closing[0]) <= TOLERANCE]
                if len(fits) == 1 and fits[0] != balance["column"]:
                    balance["column"] = fits[0]
    scales = [s["scale"] for s in ([balance] if balance else []) + list(statements.values()) if s["scale"]]
    shared_scale = Counter(scales).most_common(1)[0][0] if scales else "not stated"

    def give(item: str, row: dict, statement: dict) -> None:
        value = value_at(row, statement)
        if value is not None and item not in answers:
            answers[item] = (value[1], statement["scale"] or shared_scale, statement["year"], row["n"])

    if balance:
        closing = rows[balance["closing_row"]]
        give("total_assets", rows[balance["assets_row"]], balance)
        give("total_liabilities_and_equity", closing, balance)
        inside = [k for k in range(balance["assets_row"] + 1, balance["closing_row"]) if rows[k]["values"] and len(last(rows[k]["values"], balance["columns"])) == balance["columns"]]
        closing_values = last(closing["values"], balance["columns"])
        by_sum = [k for k in inside if any(all(abs(a[0] + b[0] - c[0]) <= TOLERANCE for a, b, c in zip(last(rows[m]["values"], balance["columns"]), last(rows[k]["values"], balance["columns"]), closing_values)) for m in inside if m < k)] if len(closing_values) == balance["columns"] else []
        named = [k for k in inside if EQUITY_NAME.search(rows[k]["name"])]
        by_sum_named = [k for k in by_sum if k in named or not rows[k]["name"]]
        if by_sum_named:
            give("equity", rows[by_sum_named[-1]], balance)
        elif [k for k in named if TOTAL_START.search(rows[k]["name"])]:
            give("equity", rows[[k for k in named if TOTAL_START.search(rows[k]["name"])][-1]], balance)
        elif inside and inside[-1] == balance["closing_row"] - 1 and (not rows[inside[-1]]["name"] or EQUITY_NAME.search(rows[inside[-1]]["name"])):
            give("equity", rows[inside[-1]], balance)
        asset_rows = [k for k in range(balance["start"], balance["assets_row"]) if rows[k]["values"]]
        unnamed_net = [k for position, k in enumerate(asset_rows) if not rows[k]["name"] and position > 0 and ACCUMULATED.search(rows[asset_rows[position - 1]]["name"])]
        physical = [k for k in asset_rows if PHYSICAL.search(rows[k]["name"]) and not NOT_PHYSICAL.search(rows[k]["name"])]
        whole = [k for k in physical if re.search(r"\bnet\b|^\W*total\b", rows[k]["name"], re.I)]
        if unnamed_net:
            give("physical_assets", rows[unnamed_net[0]], balance)
        elif len(whole) == 1:
            give("physical_assets", rows[whole[0]], balance)
        elif len(whole) > 1 and len([k for k in whole if re.search(r"^\W*(?:total\s+)?(?:net\s+)?(?:property|fixed\s+assets|premises)", rows[k]["name"], re.I)]) == 1:
            give("physical_assets", rows[[k for k in whole if re.search(r"^\W*(?:total\s+)?(?:net\s+)?(?:property|fixed\s+assets|premises)", rows[k]["name"], re.I)][0]], balance)
        elif not whole and len(physical) == 1:
            give("physical_assets", rows[physical[0]], balance)
    if cash_flow:
        body = [k for k in range(cash_flow["start"], cash_flow["end"]) if rows[k]["values"]]
        operating = next((k for k in body if OPERATING.search(rows[k]["name"]) and OPERATING_TOTAL.search(rows[k]["name"]) and not INVESTING.search(rows[k]["name"]) and not FINANCING.search(rows[k]["name"])), None)
        if operating is not None and re.search(r"\bcontinuing\b", rows[operating]["name"], re.I):  # "continuing operations" and "continuing operating activities"
            # student's ruling of 2026-11-26 (decision record, entry 302): where the statement shows cash from operating activities of continuing operations and a total including discontinued operations, the total is cash from operations
            later = [k for k in body if operating < k <= operating + 6 and OPERATING.search(rows[k]["name"]) and OPERATING_TOTAL.search(rows[k]["name"]) and not re.search(r"continuing|discontinued", rows[k]["name"], re.I) and not INVESTING.search(rows[k]["name"]) and not FINANCING.search(rows[k]["name"])]
            if later:
                operating = later[0]
        if operating is not None:
            give("cash_from_operations", rows[operating], cash_flow)
            financing_starts = next((k for k in range(operating + 1, cash_flow["end"]) if FINANCING.search(rows[k]["text"])), cash_flow["end"])
            capex_rows = [k for k in body if operating < k < financing_starts and CAPEX.search(rows[k]["name"]) and not NOT_CAPEX.search(rows[k]["name"]) and not (INVESTING.search(rows[k]["name"]) and OPERATING_TOTAL.search(rows[k]["name"]))]
            not_nil = [k for k in capex_rows if value_at(rows[k], cash_flow) is not None and value_at(rows[k], cash_flow)[0] != 0]
            if capex_rows:  # a first line printed as a dash gives way to a later line with an amount
                give("capital_expenditure", rows[(not_nil or capex_rows)[0]], cash_flow)
    if income:
        body = [k for k in range(income["start"], income["end"]) if rows[k]["values"]]
        tie = None
        if cash_flow:
            first_line = next((rows[k] for k in range(cash_flow["start"], cash_flow["end"]) if rows[k]["values"] and NET_INCOME_NAME.search(rows[k]["name"])), None)
            tie = value_at(first_line, cash_flow) if first_line else None
        net = None
        if tie is not None:
            matches = [k for k in body if value_at(rows[k], income) is not None and abs(value_at(rows[k], income)[0]) == abs(tie[0]) and not re.search(r"per\s+(?:common\s+)?share", rows[k]["name"], re.I)]
            net = matches[0] if matches else None
        if net is None:
            named = [k for k in body if NET_INCOME_NAME.search(rows[k]["name"]) and not NOT_NET_INCOME_NAME.search(rows[k]["name"])]
            net = named[-1] if named and tie is None else None
        if net is not None:
            following = [k for k in body if net < k <= net + 10]
            split = [k for k in following if NON_CONTROLLING.search(name_with_row_before(rows, k)) and not re.search(r"per\s+share", rows[k]["name"], re.I)]
            owners = [k for k in following if OWNERS.search(name_with_row_before(rows, k)) and not NON_CONTROLLING.search(rows[k]["name"]) and not re.search(r"per\s+(?:common\s+)?share|weighted|basic|diluted", rows[k]["name"], re.I)]
            before_split = [k for k in body if net - 6 <= k < net and NON_CONTROLLING.search(rows[k]["name"])]
            if split and owners:
                give("net_income", rows[owners[0]], income)
            elif before_split and owners:
                give("net_income", rows[owners[0]], income)
            else:
                give("net_income", rows[net], income)
        top = []
        for k in range(income["start"], income["end"]):
            if COST_WORD.search(rows[k]["name"]) and not REVENUE_WORD.search(rows[k]["name"]) and (rows[k]["values"] or len(rows[k]["text"]) < 80) and (top or not rows[k]["values"]):
                break
            if rows[k]["values"] and value_at(rows[k], income) is not None:
                top.append(k)
            if len(top) >= 25:
                break
        total = None
        for position in range(len(top) - 1, 1, -1):  # a row that is the sum of the rows above it, at least two
            for first in range(position - 2, -1, -1):
                if sum(value_at(rows[m], income)[0] for m in top[first:position]) == value_at(rows[top[position]], income)[0] != 0:
                    total = top[position]
                    break
            if total is not None:
                break
        with_word = [k for k in top if REVENUE_WORD.search(rows[k]["name"])]
        if total is not None and (REVENUE_WORD.search(rows[total]["name"]) or re.search(r"\bincome\b", rows[total]["name"], re.I) or not rows[total]["name"]):
            give("revenue", rows[total], income)
        elif len(with_word) == 1:
            give("revenue", rows[with_word[0]], income)
        elif with_word and re.search(r"^\W*(?:total|net)\b", rows[with_word[-1]]["name"], re.I):
            give("revenue", rows[with_word[-1]], income)
        interest = [k for k in body if INTEREST_INCOME.search(rows[k]["name"]) and not NOT_INTEREST_INCOME.search(rows[k]["name"])]
        totals = [k for k in interest if re.search(r"^\W*total\b", rows[k]["name"], re.I)]
        with_amount = [k for k in (totals or interest) if value_at(rows[k], income) is not None and value_at(rows[k], income)[0] != 0]
        if totals or interest:  # a first line printed as a dash gives way to a later line with an amount (as for capital expenditure)
            give("interest_or_investment_income", rows[(with_amount or totals or interest)[0]], income)
    return answers


def documents_of(path: Path) -> list[list[str]]:
    documents: list[list[str]] = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("=== DOCUMENT"):
                documents.append([])
            elif documents:
                documents[-1].append(line.rstrip("\n"))
            else:
                documents.append([line.rstrip("\n")])
    return documents


def answers_of_file(path: Path) -> dict[str, tuple[str, str, str, int]]:
    """The answers of the first document that has a balancing pair of rows; if none has one, of the first document that yields any answer."""
    fallback: dict[str, tuple[str, str, str, int]] = {}
    for lines in documents_of(path):
        answers = read_report(lines)
        if "total_assets" in answers:
            return answers
        if answers and not fallback:
            fallback = answers
    return fallback


def main() -> int:
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run")
    run.add_argument("--texts", required=True)
    run.add_argument("--out", required=True)
    run.add_argument("--only", default="", help="file with one company number per line; other texts are not opened")
    arguments = parser.parse_args()
    out = Path(arguments.out)
    if out.exists():
        print(f"refused | the file exists; this program replaces nothing | {out.name}")
        return 2
    only = set(Path(arguments.only).read_text(encoding="utf-8").split()) if arguments.only else None
    reports = values = 0
    with open(out, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["cik", "method", "item", "number", "scale", "year", "row", "methods_that_agree"])
        for path in sorted(Path(arguments.texts).glob("*.txt"), key=lambda p: int(p.stem)):
            if only is not None and path.stem not in only:
                continue
            reports += 1
            answers = answers_of_file(path)
            for item in ITEM_NAMES:
                if item in answers:
                    number, scale, year, row = answers[item]
                    writer.writerow([path.stem, "independent reader", item, number, scale, year, row, ""])
                    values += 1
    print(f"reports | {reports} | values written | {values}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
