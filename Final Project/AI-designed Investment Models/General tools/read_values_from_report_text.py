#!/usr/bin/env python3
"""Reads values of essential items out of the text of a company report: the rows that look like the item, with their numbers and what stands around them.

Written by the AI (Claude Fable 5.2) on 2026-11-26 on the student's order "Read values from text" (decision record, entry 252), for companies that have no tagged facts and are in no SEC statement file.

Commands:
- `run --picks <table> --contact-file <file> [--limit N] [--seconds 3]`: for each company of the table (columns cik, name, form, date_filed, address) not yet in the output, fetch the report through the download gate, write its candidate rows, and delete the report through the gate. Rows are appended; nothing is replaced. A stop loses at most the report in work; run the same command again to go on.
- `rows --file <report> --cik <number>`: print the candidate rows of one report on disk (no fetch).
- `choose`: from the candidate rows, write one chosen row per company and item (refuses if its output exists). It reads only the candidate table, so the rule of choice can be changed and run again without fetching a report.

What a candidate row is. The report is cut into rows (a table row is one row; other text is cut at line ends), by the cutter of `search_filing_text_for_profit.py`. A row is a candidate for an item when it is under 400 characters, begins with a name of the item (patterns below), holds a number after the name, and holds no "per share" and no "%". For each candidate the program keeps: the kind of document inside the report, the row's position, the statement heading that stood last before it (balance sheet, income statement, cash flows, or none), the last words on the scale since that heading ("in thousands" and the like), the years of the last row of column headings since that heading, the row's text, and its numbers as read (a number in brackets or with a minus sign is negative).

Changed on 2026-11-26 at about 02:10 after a sample of 10 companies of the first run was read against the reports (7 of 10 had at least one wrong pick). The first run's tables are kept under names that say so. Changes: (a) words on the scale are taken only from a row under 120 characters; (b) a candidate must look like a table row: no word after its first number, dates and plain years are no values; (c) a lone dash in a column counts as 0; (d) a name on one row with its numbers on the next row is joined; (e) for net income, rows "from operations", "before …", "attributable to non-controlling interests" and "discontinued" are not taken; (f) words on the currency near the statement are kept as a note; (g) `choose` takes the number in the column of the latest year, drops a leading reference to a note, prefers for physical assets a line with "net" or "total", and marks whether the scales of the chosen rows agree; (h) the number of shares is also looked for on the two rows after the word "outstanding".

Changed again on 2026-11-26 after the first scoring of search methods against reference reads (decision record, entries 272 and 276 and the entry that reports this change): word variants added for the closing total, equity, physical assets, revenue and capital expenditure; scale words with a currency ("USD thousands", "€ million"); the rest of a tag at the start of a row is cut off; a name that runs over two rows is joined; amounts inside a name ("net of accumulated depreciation of $146,729") are no cells; a minus sign counts only right before the number; column headings with a "Note" column and day-first dates are read, and a leading reference to a note is dropped where the statement has a column of notes. The text of the program as it stood before is kept beside it under a name that says so. The tables of the second run in `Processed data/Values from report text/` were made with the earlier text.

Changed on 2026-12-01 by Claude Opus 5.5 at the student's answers of 12:48 ("If possible, include short term and long-term liabilities in the list of measures") and of the afternoon ("add them to the queue as well"; "The data pipeline functions should be modularized and flexible enough to accommodate
such targeted data collection or augmentation"; decision record, entries 474 and 477): three items more, the totals of liabilities, of current liabilities and of non-current (long-term) liabilities (patterns below, rows of a part or of the closing line are not taken); `run` and `choose`
take `--output-folder`, so that a reading of some companies again writes tables of its own and leaves those of the first reading as they are; `run` takes `--file-prefix` (the name under which the gate keeps a report until it is deleted) and `--order-entry` (the entry of the student's order,
written into the reason of each deletion). The rule of choice is unchanged: a liability total is a balance-sheet item and is taken, like the others, inside the balance sheet that balances where one is found.
Changed again on 2026-12-01 (entry 484): `run --per-report` reads several reports of one company into a new folder, each kept apart by its accession number (column report of the candidate rows and of the chosen
values), for a targeted reading of several fiscal years of a company (option C of the AI's note on the answers of 14.16); `choose` then chooses one row per company, report and item. A folder written without it stays
one report a company, and --per-report refuses such a folder.
Changed again on 2026-12-01 at 19:08 (entry 487): `run` fetches a report (with --per-report) or a company (without it) at most once in a run, also where the picks list it on several rows (reports_to_read).
Changed again on 2026-12-01 (entry 478), after the raw-file check found two numbers read again that do not stand in the report as printed: the column numbers of a candidate row now keeps every digit of a number with a
decimal part (numbers_text; until then 6 significant digits, so that 650,959,325.56 stood as 6.50959e+08), and `choose` gives the digits back from the row's text for candidate rows written before (exact_numbers).

What is NOT done here: no number is multiplied by the scale, and no value is given a period, at the reading stage; `choose` does both by stated rules (a number with no scale stated near its statement is taken as printed, and the table says so) and marks whether the row stood under the fitting statement heading. The reading is by fixed patterns; it finds rows, it does not understand a report. Rows that the patterns miss are not found, and a row may be taken from a table that is not the statement (the heading column says so).

Bounds: one report in memory at a time, at most 80,000,000 bytes; at most MAX_PER_ITEM candidate rows per item and report.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import re
import sys
import time
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
TOOLS = PROJECT / "General tools"
TARGET = PROJECT / "Processed data" / "Values from report text"
CANDIDATES = TARGET / "candidate rows.tsv"
CHOSEN = TARGET / "chosen values.tsv"
REPORTS = TARGET / "reports read.tsv"
PARTIALS = TARGET / "partial files deleted.tsv"
MAX_PER_ITEM = 8
LIABILITY_EXCLUSIONS = r"(?![^0-9]{0,140}?(?:\band\b|&|equity|deficit|capital|deficiency|net\s+assets|investment|corpus|subject\s+to\s+compromise|discontinued|held\s+for\s+sale|assumed|acquired))"
OWNERS =r"(?:stockholders|shareholders|shareowners|share\s+holders|members|partners|owners|unitholders|unit\s+holders|common\s+stockholders|common\s+shareholders|shareholder|stockholder|member|parent)"
ITEMS = {
    "total_assets": ("BS", re.compile(r"^\W{0,6}total\s+assets\b", re.I)),
    "total_liabilities_and_equity": ("BS", re.compile(r"^\W{0,6}(?:total\s+liabilities\b[^0-9]{0,140}?(?:equity|deficit|capital|deficiency|net\s+assets|investment|corpus)|total\s+(?:\w+\W+){0,3}?equity\s+and\s+(?:total\s+)?liabilities)", re.I)),
    "equity": ("BS", re.compile(r"^\W{0,6}total\s+(?:" + OWNERS + r"\W{0,3}s?\W{0,2}\s*(?:equity|deficit|capital|deficiency|investment|\(deficit\)|\(deficiency\))|equity\b(?!\s+(?:securities|investments?|method|interests?\s+in|in\s+earnings))|deficit\b|net\s+assets\b|capital\s+and\s+reserves)(?![^0-9]{0,60}\band\b[^0-9]{0,30}liabilit)|^\W{0,6}(?:group\s+equity|trust\s+corpus|(?:" + OWNERS + r")\W{0,3}s?\W{0,2}\s*(?:equity|deficit|deficiency)\b(?![^0-9]{0,60}\band\b[^0-9]{0,30}liabilit))", re.I)),
    "physical_assets": ("BS", re.compile(r"^\W{0,6}(?:total\s+)?(?:net\s+)?(?:property|premises|plant\b|equipment|fixed\s+assets|land\b|buildings?|furniture|leasehold\s+improvements|oil\s+and\s+gas\s+propert|mineral\s+propert|real\s+estate|vessels|vehicles|machinery|computer\s+equipment|capital\s+assets|royalty\s+interests?\s+in)(?!.{0,120}(?:useful|years|straight))", re.I)),
    "revenue": ("IS", re.compile(r"^\W{0,6}(?:total\s+)?(?:net\s+)?(?:operating\s+)?(?:revenues?|sales)\b(?!\s+(?:tax|and\s+marketing|commission|expense|cost))|^\W{0,6}total\s+(?:net\s+)?(?:revenues?|sales)\b|^\W{0,6}total\s+income\b(?!\s+tax)|^\W{0,6}royalt(?:y|ies)\s+income\b", re.I)),
    "net_income": ("IS", re.compile(r"^\W{0,6}(?:consolidated\s+)?(?:net\s+\(?(?:income|loss|earnings|profit)\)?(?:\s*(?:/|and|or)?\s*\(?(?:income|loss|earnings|profit)\)?)?(?!\s+tax)"
                                    r"|(?:profit|loss|\(loss\)|income)(?:\s*/?\s*\(?(?:profit|loss)\)?)?\s+for\s+the\s+(?:year|period)"
                                    r"|net\s+(?:increase|decrease)\s*(?:\(decrease\))?\s+in\s+net\s+assets\s+(?:resulting\s+)?from\s+operations"
                                    r"|distributable\s+income)", re.I)),
    "interest_or_investment_income": ("IS", re.compile(r"^\W{0,6}(?:total\s+)?(?:net\s+)?(?:interest|investment|dividend)\s+(?:and\s+(?:dividend|other|fee)\s+)?income\b", re.I)),
    "cash_from_operations": ("CF", re.compile(r"^\W{0,6}(?:net\s+)?(?:cash|increase|decrease|\(decrease\)|\(increase\))(?![^0-9]{0,90}(?:investing|financing|discontinued|net\s+assets))[^0-9]{0,90}operati(?:ng|ons)", re.I)),
    "capital_expenditure": ("CF", re.compile(r"^\W{0,6}(?:(?:purchases?|acquisitions?|additions?|payments?|expenditures?|investments?|cash\s+paid|capital\s+expenditures?)\s*(?:of|to|for|in|on)?[^0-9]{0,80}(?:property|equipment|plant|fixed\s+assets|premises|capital\s+assets|oil\s+and\s+gas|mineral|real\s+estate|buildings?|vessels?|aircraft|vehicles?|construction|leasehold|furniture|land\b)|capital\s+expenditures?\b|(?:property|plant|equipment|fixed\s+assets?|capital\s+assets?)[^0-9]{0,40}\badditions\b|purchases?\s+of\s+non-?\s?current\s+assets|(?:net\s+cash\s+used\s+for\s+)?asset\s+purchases?\b)", re.I)),
    # The three liability totals, added 2026-12-01 by Claude Opus 5.5 at the student's answers of 12:48 and of the afternoon (decision record, entries 474 and 477). A row is a total of the whole balance sheet's liabilities, or of its current or non-current part;
    # rows that go on to equity (the closing line), that name a part only (subject to compromise, of discontinued operations, held for sale) or that come from a note on an acquisition (assumed, acquired) are not taken.
    "total_liabilities": ("BS", re.compile(r"^\W{0,6}(?:total\s+liabilities|liabilities,?\s+total)\b" + LIABILITY_EXCLUSIONS, re.I)),
    "current_liabilities": ("BS", re.compile(r"^\W{0,6}(?:total\s+current\s+liabilities|current\s+liabilities,?\s+total)\b" + LIABILITY_EXCLUSIONS, re.I)),
    "noncurrent_liabilities": ("BS", re.compile(r"^\W{0,6}(?:total\s+(?:non-?\s?current|long-?\s?term)\s+liabilities|(?:non-?\s?current|long-?\s?term)\s+liabilities,?\s+total)\b" + LIABILITY_EXCLUSIONS, re.I)),
}
HEADINGS = {
    "BS": re.compile(r"^\W{0,6}(?:(?:condensed|consolidated|combined|unaudited|audited|interim|comparative)\W{1,3}){0,3}(?:balance\s+sheets?|statements?\s+of\s+(?:financial\s+(?:condition|position)|assets\s+and\s+liabilities|assets,\s+liabilities|net\s+assets\b(?!\s+in)))", re.I),
    "IS": re.compile(r"^\W{0,6}(?:(?:condensed|consolidated|combined|unaudited|audited|interim|comparative)\W{1,3}){0,3}(?:statements?\s+of\s+(?:operations|income|earnings|comprehensive\s+(?:income|loss)|profit\s+or\s+loss|loss|revenues?\s+and\s+expenses|expenses)|income\s+statements?|profit\s+and\s+loss)", re.I),
    "CF": re.compile(r"^\W{0,6}(?:(?:condensed|consolidated|combined|unaudited|audited|interim|comparative)\W{1,3}){0,3}(?:statements?\s+of\s+cash\s+flows?|cash\s+flows?\s+statements?)", re.I),
    "other": re.compile(r"^\W{0,6}(?:(?:condensed|consolidated|combined|unaudited|audited|interim)\W{1,3}){0,3}(?:statements?\s+of\s+(?:changes\s+in|stockholders|shareholders|members|partners|owners|equity)|notes?\s+to\s+(?:the\s+)?(?:condensed\s+|consolidated\s+|combined\s+){0,2}financial\s+statements|selected\s+(?:consolidated\s+)?financial\s+data|management.s\s+discussion)", re.I),
}
SCALE_MORE = re.compile(r"\b(?:in|of)\s+(?:[A-Z]{2,4}\$?\s+|U\.?S\.?\s*\$?\s*|[$€£¥]\s?)(thousand|million|billion)s?\b|(?:[$€£¥]|\b(?:USD|EUR|GBP|HUF|RMB|CAD|CHF|JPY|US\$|C\$|A\$))\s?(thousand|million|billion)s?\b|\b(thousand|million|billion)s?\s+(?:of\s+)?(?:USD|EUR|GBP|HUF|RMB|CAD|U\.?S\.?\s+dollars|dollars|euros?)\b|[$€£¥]\s?'?(000)s?\b", re.I)  # "USD thousands", "€ million", "million USD", "$'000": added after the first scoring of the search methods
RESIDUE = re.compile(r"^(?:<\w+\s*)?(?:[A-Za-z-]+=\"[^\"]*\"\s*)+>\s*")  # what is left of a tag at the start of a row, as in 'STYLE="…" ALIGN="center"> CONSOLIDATED BALANCE SHEETS'
INLINE_AMOUNTS = re.compile(r"\bof\s+\$\s?[\d,.]+(?:\s*(?:and|,)\s*\$\s?[\d,.]+)*(?:\s+(?:as\s+of|at|for|and)\b[^$\d]{0,60}?(?=\s\$?\s?\(?\d))?", re.I)  # "net of accumulated depreciation of $146,729 and $138,482": amounts inside a name, no cells
SPLIT_INITIAL = re.compile(r"^([A-Z]) (?=[A-Z]{3,})")  # "C ONSOLIDATED BALANCE SHEETS": a first letter set apart by the page's styling
NOTES_HEAD = re.compile(r"\bnotes?\b", re.I)
SCALE = re.compile(r"\b(?:in|of)\s+(thousands|millions|billions)\b|(?<![\d,.])\(?(000)(?:'?s)?\s*(?:omitted\b|\))|\$\s*(000)(?:'?s)?\b(?![,.\d])", re.I)  # "000" counts only when it stands alone: until 02:05 on 2026-11-26 the end of a number such as "(20,000 )" was taken for a note "(000)", which set a wrong scale
YEAR = re.compile(r"\b(?:19[89]\d|20[0-2]\d)\b")
VALUE = re.compile(r"\(?\s?(?:-(?=[\d$]))?\$?\s?\d[\d,]*(?:\.\d+)?\s?\)?")  # a minus sign counts only when it stands right before the currency sign or the digit: "$ - $ 3,646" is a dash and then 3,646 (changed after the first scoring; before, it was read as -3,646)
MONTH_WORDS = re.compile(r"\b(?:january|february|march|april|may|june|july|august|september|october|november|december|jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec)\b\.?\s+\d{1,2}\b,?", re.I)
SHARES = re.compile(r"(\d{1,3}(?:,\d{3})+|\d{5,})\s+(?:shares|units|common\s+units|ordinary\s+shares)\b", re.I)
SHARES_AFTER = re.compile(r"outstanding[^\d$]{0,160}?(\d{1,3}(?:,\d{3}){2,}|\d{2,3},\d{3})(?![,\d])", re.I)  # "… outstanding at <date> was 19,123,456": the number stands after the word and no "shares" follows it
PAR_VALUE = re.compile(r"\$\s?\d?\.\d+")  # "$0.0001 par value": blanked out before a number of shares is looked for after "outstanding"
MONTHS = r"(?:january|february|march|april|may|june|july|august|september|october|november|december|jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec)"
DATE = re.compile(r"\b" + MONTHS + r"\b\.?\s+\d{1,2}\b,?(?:\s*(?:19[89]\d|20[0-2]\d)\b)?", re.I)  # "April 30, 2010": no value
NOTES = re.compile(r"(?i)\(\s*(?:see\s+)?notes?\s+[\w.,()\sand&]{1,24}\)|\bnotes?\s+(?!(?:19[89]|20[0-2])\d\b)\d+(?:\.\d+)?(?:\s?\(\w\))?")  # "Note 2009" in a row of column headings is the word Note and a year, no reference
LONE_DASH = r"(?<![\w.,)])[-\u2013\u2014](?![\w.,(])"  # a dash that stands alone in a column means nil
TOKEN = re.compile(VALUE.pattern + "|" + LONE_DASH)
DAY_FIRST = re.compile(r"\b\d{1,2}\s+" + MONTHS + r"\b\.?,?(?:\s*(?:19[89]\d|20[0-2]\d)\b)?", re.I)  # "2 January 2010"
PLAIN_YEAR = re.compile(r"\s*(?:19[89]\d|20[0-2]\d)\s*")
ALLOWED_AFTER_A_NUMBER = re.compile(r"\b(?:NA|N/A|nil|RMB|USD|US|Rs|HK|CDN|NT|EUR|GBP|JPY|NIS)\b", re.I)
NOT_NET_INCOME = re.compile(r"from\s+(?:continuing\s+|discontinued\s+)?operations|\bbefore\b|non-?\s?controlling|minority|discontinued|per\s+(?:common\s+|ordinary\s+)?(?:share|unit|ads)", re.I)
CURRENCY = re.compile(r"RMB|Renminbi|U\.?S\.?\s?\$|U\.?S\.?\s+dollars|Canadian\s+dollars|CDN\s?\$|Cdn\s?\$|C\$|\beuros?\b|\bEUR\b|€|£|pounds?\s+sterling|\bGBP\b|\byen\b|¥|\bJPY\b|\bNIS\b|shekels|\bpesos\b|rupees|\bRs\b|HK\$|Hong\s+Kong\s+dollars|A\$|Australian\s+dollars|\breais\b|R\$|\bwon\b|r(?:o)?ubles|\bfrancs\b|\bCHF\b|kronor|kroner|\brand\b|NT\$|S\$|Singapore\s+dollars", re.I)
CURRENCY_CONTEXT = re.compile(r"expressed\s+in|stated\s+in|presented\s+in|amounts\s+in|\bin\s+(?:thousands|millions|billions)\b|currency", re.I)
SENTENCE_WORDS = re.compile(r"\b(?:was|were|is|are|totaled|totalled|amounted|increased|decreased)\b", re.I)  # between the name of an item and its first number, these words mark a sentence
MAX_SCALE_ROW = 120  # words on the scale are taken only from a short row (a note under a heading), not from a sentence


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def tokens_in(text: str) -> tuple[str, list[tuple[float, int]]]:
    """Pure: the text with dates and references to notes blanked out, and its numbers in order, each with the place where it starts. Brackets or a minus sign make a number negative. Skipped: a single digit in brackets (a footnote mark); a plain year without comma, bracket or currency sign. A dash that stands alone counts as 0 when no word follows it in the row (a nil in a column)."""
    blank = lambda m: " " * len(m.group(0))
    text = DATE.sub(blank, DAY_FIRST.sub(blank, NOTES.sub(blank, INLINE_AMOUNTS.sub(blank, text))))
    result: list[tuple[float, int]] = []
    for match in TOKEN.finditer(text):
        token = match.group(0)
        if token.strip() in ("-", "\u2013", "\u2014"):
            if not re.search(r"[A-Za-z]{2,}", ALLOWED_AFTER_A_NUMBER.sub(" ", text[match.end():])):
                result.append((0.0, match.start()))
            continue
        digits = re.sub(r"[^\d.]", "", token)
        if not digits or digits == ".":
            continue
        if re.fullmatch(r"\s*\(\s?\d\s?\)\s*", token) or PLAIN_YEAR.fullmatch(token):
            continue
        try:
            value = float(digits)
        except ValueError:
            continue
        result.append((-value if ("(" in token and ")" in token) or "-" in token else value, match.start()))
    return text, result


def numbers_text(numbers: list[float]) -> str:
    """Pure: the numbers of a candidate row as written in its column numbers, every digit kept (repr of a number with a decimal part). Until 2026-12-01 a number with a decimal part was written with 6 significant
    digits (f"{n:g}"), so that 650,959,325.56 stood as 6.50959e+08 (found by the raw-file check of 2026-12-01, entry 478); exact_numbers gives the digits back from the row's text for tables written before."""
    return " ".join(repr(n) if n != int(n) else str(int(n)) for n in numbers)


def exact_numbers(item: str, text: str, stored: str) -> str:
    """Pure: the numbers of a candidate row with every digit, worked out again from its text (the column row) where the column numbers was written with 6 significant digits. The text is matched again against
    the item's pattern and its numbers are read as candidates_of reads them. They are taken only if, written the old way, they are the numbers stored; otherwise (a row cut at 300 characters, an item without a pattern)
    the stored numbers are kept."""
    pattern = ITEMS.get(item, ("", None))[1]
    match = pattern.match(text) if pattern is not None else None
    if match is None:
        return stored
    _cleaned, tokens = tokens_in(text[match.end():])
    found = [value for value, _place in tokens][:8]
    old_way = " ".join(f"{n:g}" if n != int(n) else str(int(n)) for n in found)
    return numbers_text(found) if old_way == stored else stored


def numbers_in(text: str) -> list[float]:
    """Pure: the numbers of a piece of row text, in order (see `tokens_in`)."""
    return [value for value, _ in tokens_in(text)[1]]


def is_table_row(rest: str) -> bool:
    """Pure: whether the text after the name of an item looks like the cells of a table row: a number comes within 120 characters, and between the name and the first number stands no verb of a sentence (was, were, totaled, …), and from the first number on no word follows (a sentence such as "Net revenue for the years ended April 30, 2010 and 2009 totaled $0." is no table row)."""
    text, tokens = tokens_in(rest)
    if not tokens or tokens[0][1] > 120 or SENTENCE_WORDS.search(text[:tokens[0][1]]):
        return False
    return not re.search(r"[A-Za-z]{2,}", ALLOWED_AFTER_A_NUMBER.sub(" ", text[tokens[0][1]:]))


def is_heading_of_years(row: str) -> list[str]:
    """Pure: the years of a row of column headings, or an empty list. Such a row is short, holds one to eight years and, once years, dates, references to notes, the word "Note(s)", scale words and currency marks are taken out, no other number."""
    if len(row) > 300:
        return []
    years = YEAR.findall(row)
    if not 1 <= len(years) <= 8:
        return []
    rest = NOTES.sub(" ", row)
    rest = DAY_FIRST.sub(" ", MONTH_WORDS.sub(" ", rest))
    rest = YEAR.sub(" ", SCALE_MORE.sub(" ", rest))
    rest = re.sub(r"\b(?:52|53|13|12|26|39)\s+weeks\b|\b(?:three|six|nine|twelve|3|6|9|12)\s+months\b", " ", rest, flags=re.I)
    return [] if re.search(r"\d", rest) else years


def candidates_of(rows, kind: str = "", cap: int | None = None) -> list[dict]:
    """Pure: the candidate rows of one document, given its rows in order. `cap` (added 2026-11-26 for the comparison of search methods): the most rows kept per item, in place of MAX_PER_ITEM under the fitting heading and 3 elsewhere; the reader itself calls without it."""
    rows = [SPLIT_INITIAL.sub(r"\1", RESIDUE.sub("", row)) for row in rows]
    found: list[dict] = []
    counts: dict[str, int] = {}
    heading, scale, years, scale_at, currency, notes_column = "", "", [], -10_000, "", False
    for position, row in enumerate(rows):
        if len(row) >= 400:
            continue
        match = SCALE.search(row)
        if match and len(row) < MAX_SCALE_ROW:
            scale, scale_at = (match.group(1) or "thousands").lower(), position
        else:
            more = SCALE_MORE.search(row) if len(row) < MAX_SCALE_ROW else None
            if more:
                word = next(g for g in more.groups() if g).lower()
                scale, scale_at = ("thousands" if word == "000" else word + "s"), position
        if len(row) < 160 and CURRENCY_CONTEXT.search(row):
            money = CURRENCY.search(row)
            if money:
                currency = money.group(0)
        if len(row) < 160:
            for name, pattern in HEADINGS.items():
                if pattern.match(row) and not re.search(r"\d", YEAR.sub("", MONTH_WORDS.sub("", row))):
                    years, notes_column = [], False
                    if position - scale_at > 15:  # at every statement heading, also a repeated one: words on the scale older than 15 rows do not carry over
                        scale, currency = "", ""
                    heading = name
                    break
        heading_years = is_heading_of_years(row)
        if heading_years:
            years = heading_years
            notes_column = notes_column or bool(NOTES_HEAD.search(NOTES.sub(" ", row)))
            continue
        if len(row) < 40 and re.fullmatch(r"\W*notes?\W*", row, re.I):
            notes_column = True
        low = row.lower()
        if "per share" in low or "%" in row:
            continue
        following = rows[position + 1] if position + 1 < len(rows) else ""
        wrapped = len(row) < 110 and not row.rstrip().endswith(":") and not re.search(r"\d", INLINE_AMOUNTS.sub(" ", row)) and 0 < len(following) < 200 and bool(numbers_in(following)) and bool(re.match(r"\s*(?:[a-z]|[\W\d]*$)", following)) and not any(p.match(following) for _, p in ITEMS.values())  # a name that runs over two rows: this row has no number and does not end in a colon (a heading of a section does), the next row begins with a small letter or holds numbers only, and is no item by itself
        for item, (statement, pattern) in ITEMS.items():
            match = pattern.match(row)
            text = row
            if not match and wrapped:
                match = pattern.match(row + " " + following)
                text = row + " " + following
                if match and match.end() <= len(row):
                    match = None  # would have matched the row alone
            if not match:
                continue
            rest = text[match.end():]
            if text is row and not numbers_in(rest) and len(rest) < 110 and wrapped:
                rest, text = rest + " " + following, row + " " + following  # the name on one row, its numbers (and the end of the name) on the next
            if not is_table_row(rest):
                continue
            cleaned, tokens = tokens_in(rest)
            if item == "net_income" and NOT_NET_INCOME.search(cleaned[:tokens[0][1]]):
                continue
            numbers = [value for value, _ in tokens]
            key = f"{item}|{heading == statement}"
            if counts.get(key, 0) >= (cap if cap is not None else MAX_PER_ITEM if heading == statement else 3):
                continue
            counts[key] = counts.get(key, 0) + 1
            found.append({"item": item, "document": kind, "position": position, "heading": heading or "none", "heading_fits": heading == statement, "scale": scale or "not stated", "currency_note": currency, "notes_column": "yes" if notes_column else "", "years": " ".join(years), "numbers": numbers_text(numbers[:8]), "row": text[:300]})
    return found


def shares_of(rows) -> list[dict]:
    """Pure: rows from the first 400 rows of a document that state a number of shares outstanding (the cover page), at most three. The row is read together with the two rows after it, because the number often stands on the next line; first a number followed by "shares" or "units" is looked for, then a number of at least 10,000 written with commas after the word "outstanding" (dates and par values blanked out; a number after a currency sign is not taken)."""
    rows = list(rows[:402]) if isinstance(rows, list) else [row for _, row in zip(range(402), rows)]
    found = []
    for position, row in enumerate(rows[:400]):
        if len(found) >= 3:
            break
        if len(row) < 600 and re.search(r"outstanding", row, re.I):
            joined = " ".join(rows[position:position + 3])[:900]
            match = SHARES.search(row) or SHARES.search(joined) or SHARES_AFTER.search(PAR_VALUE.sub(" ", DATE.sub(" ", joined)))
            if match:
                found.append({"item": "shares", "document": "", "position": position, "heading": "cover", "heading_fits": True, "scale": "units", "currency_note": "", "notes_column": "", "years": " ".join(YEAR.findall(joined)[:2]), "numbers": match.group(1).replace(",", ""), "row": joined[:300]})
    return found


def candidates_of_submission(tool, text: str) -> tuple[list[dict], int]:
    """Pure: candidate rows of a whole submission (all its text documents except data files), and the number of documents read."""
    result: list[dict] = []
    documents = 0
    for part in text.split("<DOCUMENT>")[1:]:
        match = re.search(r"<TYPE>([^\n]+)", part[:600])
        kind = match.group(1).strip() if match else ""
        if kind in tool.SKIPPED_TYPES or kind.startswith("EX-101") or "\nbegin 644" in part[:3000]:
            continue
        if kind.startswith("EX-") and not kind.startswith("EX-13") and not kind.startswith("EX-99"):
            continue
        documents += 1
        rows = list(tool.rows_of(part))
        if documents == 1:
            for row in shares_of(rows):
                row["document"] = kind
                result.append(row)
        result.extend(candidates_of(rows, kind))
    return result, documents


COLUMNS = ["cik", "item", "document", "position", "heading", "heading_fits", "scale", "currency_note", "notes_column", "years", "numbers", "row"]
SCALE_FACTOR = {"thousands": 1_000, "millions": 1_000_000, "billions": 1_000_000_000, "units": 1}


WHOLE_LINE = re.compile(r"\bnet\b|^\W{0,6}total\b", re.I)  # for physical assets: a line with "net" or "total" comes before a part line such as "Land"


def pick_column(numbers: list[str], years: list[str], notes_column: bool = False) -> tuple[str, str, str, str]:
    """Pure: which number of a row is taken. Returns (number, year, how the column was picked, "yes" if a first number was dropped as a reference to a note).

    1. A first number that is a whole number from 1 to 99, where the row has exactly one number more than the headings have years and every other number that is not 0 is at least 1,000 in size, is taken for a reference to a note and dropped.
    2. No years in the headings: the first number, year unknown.
    3. Fewer numbers than years: the first number, year unknown.
    4. Else the number in the column of the latest year (its first occurrence). With one number more than years and the years running from old to new, the last number (often a translation into another currency) is thereby not taken.
    """
    dropped = ""
    if len(numbers) >= 2 and years and len(numbers) == len(years) + 1 and re.fullmatch(r"[1-9]\d?", numbers[0]) and all(float(n) == 0 or abs(float(n)) >= 1000 for n in numbers[1:]):
        numbers, dropped = numbers[1:], "yes"
    elif notes_column and len(numbers) >= 2 and years and len(numbers) > len(years) and re.fullmatch(r"[1-9]\d?(?:\.\d)?", numbers[0]):
        numbers, dropped = numbers[1:], "yes"  # the statement has a column of notes (its headings say "Note" or "Notes"): a leading number under 100 in a row with more numbers than years is the reference to a note
    if not years:
        return numbers[0], "", "first number; no years in the column headings", dropped
    if len(numbers) < len(years):
        return numbers[0], "", "first number; fewer numbers than years in the column headings", dropped
    place = years.index(max(years))
    how = "first number; it is the column of the latest year" if place == 0 else f"number {place + 1}; the column of the latest year"
    if len(numbers) == len(years) + 1:
        how += "; uncertain, the row has one number more than the headings have years"
    return numbers[place], years[place], how, dropped


def choose(rows_of_company: list[dict]) -> dict[str, dict]:
    """Pure: one chosen row per item from the candidate rows of one company; each chosen row gets a field "how_chosen".

    Rule, in this order:
    1. Find the balance sheet: the first row of total assets that has, in the same document and at most 150 rows after it, a row of total liabilities and equity with the same first number. Rows at most 600 rows away from it in the same document are "near the balance sheet that balances". Balance-sheet items are taken between 100 rows before total assets and the row of total liabilities and equity (equity: the last such row; others: the first). Other items: the first row near it that stands under the fitting heading.
    2. Else the first row under the fitting statement heading.
    3. Else the first row anywhere.
    For revenue, within a step, a row that begins with "total" comes before other rows. The number of shares is taken from the cover.
    """
    chosen: dict[str, dict] = {}

    def take(item: str, row: dict, how: str) -> None:
        if item not in chosen:
            chosen[item] = {**row, "how_chosen": how}

    def first_number(row: dict) -> str:
        return row["numbers"].split()[0] if row["numbers"].split() else ""

    anchor = None
    for row in rows_of_company:
        if row["item"] != "total_assets":
            continue
        for other in rows_of_company:
            if other["item"] == "total_liabilities_and_equity" and other["document"] == row["document"] and 0 < int(other["position"]) - int(row["position"]) <= 150 and first_number(other) == first_number(row):
                anchor = (row, other)
                break
        if anchor:
            break
    if anchor:
        assets, closing = anchor
        how = "near the balance sheet that balances"
        low, high = int(assets["position"]), int(closing["position"])
        take("total_assets", assets, how)
        take("total_liabilities_and_equity", closing, how)
        near = [row for row in rows_of_company if row["document"] == assets["document"] and abs(int(row["position"]) - low) <= 600]
        inside = [row for row in near if low - 100 <= int(row["position"]) <= high]
        for row in reversed(inside):
            if row["item"] == "equity":
                take("equity", row, how)
        for row in inside:
            if row["item"] == "physical_assets" and WHOLE_LINE.search(row["row"]):
                take("physical_assets", row, how)
        for row in inside:
            if ITEMS.get(row["item"], ("",))[0] == "BS":
                take(row["item"], row, how)
        for row in near:
            if row["item"] == "revenue" and row["heading_fits"] == "True" and re.match(r"\W{0,6}total\b", row["row"], re.I):
                take("revenue", row, how)
        for row in near:
            if row["heading_fits"] == "True" and ITEMS.get(row["item"], ("",))[0] in ("IS", "CF"):
                take(row["item"], row, how)
    for row in rows_of_company:
        if row["item"] == "revenue" and row["heading_fits"] == "True" and re.match(r"\W{0,6}total\b", row["row"], re.I):
            take("revenue", row, "first row under the fitting heading")
    for fits, how in (("True", "first row under the fitting heading"), ("False", "first row anywhere")):
        for row in rows_of_company:
            if row["heading_fits"] == fits and row["item"] == "physical_assets" and WHOLE_LINE.search(row["row"]):
                take("physical_assets", row, how)
        for row in rows_of_company:
            if row["heading_fits"] == fits:
                take(row["item"], row, how if row["item"] != "shares" else "cover of the report")
    return chosen


def tried_again(outcome: str) -> bool:
    """Whether `run --retry-not-fetched` asks again for a report with this outcome: one that was not fetched, unless it was stopped for its size (it would only be stopped again; added 2026-12-01, entry 484). Pure."""
    return outcome.startswith("not fetched") and "bytes arrived" not in outcome


def reports_to_read(picks: list[dict], done: set, per_report: bool) -> tuple[list[dict], int]:
    """The rows of the picks that `run` fetches, in their order, and the number of rows passed over because their key stands earlier in the picks. Pure.

    The key is (cik, address) with --per-report, else cik. A key in `done` (read in an earlier run) is not fetched, and a key is fetched at most once in a run. Added 2026-12-01 at 19:08 (entry 487):
    the order of option C lists 1,397 fiscal years with 1,170 reports, since a report states two balance sheets and can be the report of two fiscal years; until then each such row fetched the report again
    (18 of the first 114 rows of that reading, of which 15 were read twice with identical candidate rows and 3 found the waiting folder of that second taken)."""
    seen = set(done)
    wanted, passed_over = [], 0
    for row in picks:
        key = (row["cik"], row["address"]) if per_report else row["cik"]
        if key in seen:
            passed_over += key not in done
            continue
        seen.add(key)
        wanted.append(row)
    return wanted, passed_over


def paths_in(folder: Path) -> dict[str, Path]:
    """The tables of one reading in a folder: candidate rows, chosen values, reports read, partial files deleted. Pure. The folder of the first reading is TARGET; a targeted reading of some companies again (added 2026-12-01) writes into a folder of its own, so that no earlier table changes."""
    return {"candidates": folder / CANDIDATES.name, "chosen": folder / CHOSEN.name, "reports": folder / REPORTS.name, "partials": folder / PARTIALS.name}


def command_choose(arguments: argparse.Namespace) -> int:
    paths = paths_in(Path(arguments.output_folder))
    if paths["chosen"].exists():
        print(f"refused | the file exists; this command replaces nothing | {paths['chosen'].relative_to(PROJECT) if paths['chosen'].is_relative_to(PROJECT) else paths['chosen']}")
        return 2
    by_company: dict[tuple[str, str], list[dict]] = {}
    given_back = 0
    with open(paths["candidates"], newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE)
        per_report = "report" in (reader.fieldnames or [])   # a reading with --per-report (2026-12-01, entry 484): one choice for each report, not for each company
        for row in reader:
            exact = exact_numbers(row["item"], row["row"], row["numbers"])   # since 2026-12-01 (entry 478): every digit of a number with a decimal part, from the row's text
            given_back += exact != row["numbers"]
            row["numbers"] = exact
            by_company.setdefault((row["cik"], row.get("report", "") if per_report else ""), []).append(row)
    print(f"candidate rows whose numbers were given back with every digit from the row's text | {given_back}")
    with open(paths["chosen"], "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_NONE, escapechar="\\")
        writer.writerow(["cik", "item", "number_as_printed", "scale", "value_in_units", "how_the_scale_is_known", "year_of_the_column", "how_the_column_was_picked", "first_number_dropped_as_a_reference_to_a_note", "currency_note", "scales_of_the_statement_rows_agree", "numbers", "years", "how_chosen", "under_the_fitting_statement_heading", "total_assets_equals_total_liabilities_and_equity", "row"] + (["report"] if per_report else []))
        for (cik, report), rows in by_company.items():
            picked = choose(rows)
            balance = ""
            if "total_assets" in picked and "total_liabilities_and_equity" in picked:
                balance = "yes" if picked["total_assets"]["numbers"].split()[:1] == picked["total_liabilities_and_equity"]["numbers"].split()[:1] else "no"
            scales = {row["scale"] for item, row in picked.items() if item != "shares"}
            agree = "yes" if len(scales) <= 1 else "no"
            for item, row in picked.items():
                if item == "shares":
                    number, year, how_column, dropped = row["numbers"].split()[0], "", "the number of shares on the cover", ""
                else:
                    number, year, how_column, dropped = pick_column(row["numbers"].split(), row["years"].split(), row.get("notes_column", "") == "yes")
                factor = SCALE_FACTOR.get(row["scale"])
                writer.writerow([cik, item, number, row["scale"], f"{float(number) * (factor or 1):.0f}", "stated in a short row near the statement" if factor else "not stated; the number is taken as printed", year, how_column, dropped, row.get("currency_note", ""), agree if item != "shares" else "", row["numbers"], row["years"], row["how_chosen"], row["heading_fits"], balance if item in ("total_assets", "total_liabilities_and_equity") else "", row["row"]] + ([report] if per_report else []))
    print(f"companies with a candidate row | {len(by_company)}")
    return 0


def command_rows(arguments: argparse.Namespace) -> int:
    tool = load("search_filing_text_for_profit")
    with open(arguments.file, encoding="latin-1") as source:
        found, documents = candidates_of_submission(tool, source.read(tool.MAX_FILE_BYTES))
    print(f"documents read | {documents} | candidate rows | {len(found)}")
    for row in found:
        print(" | ".join(str(row[name]) for name in COLUMNS[1:]))
    return 0


def command_run(arguments: argparse.Namespace) -> int:
    tool = load("search_filing_text_for_profit")
    contact = Path(arguments.contact_file).read_text(encoding="utf-8").strip().split(" ", 1)[1]
    with open(arguments.picks, newline="", encoding="utf-8") as handle:
        picks = list(csv.DictReader(handle, delimiter="\t"))
    folder = Path(arguments.output_folder)
    paths = paths_in(folder)
    folder.mkdir(parents=True, exist_ok=True)
    done: set[str] = set()
    if paths["reports"].exists():
        with open(paths["reports"], newline="", encoding="utf-8") as handle:
            done = {(row["cik"], row["address"]) if arguments.per_report else row["cik"] for row in csv.DictReader(handle, delimiter="\t") if not (arguments.retry_not_fetched and tried_again(row["outcome"]))}  # with the flag, a company whose report was not fetched is tried again and gets a second row in the table of reports read
    if arguments.per_report and paths["candidates"].exists():
        with open(paths["candidates"], newline="", encoding="utf-8") as handle:
            if "report" not in next(csv.reader(handle, delimiter="\t")):
                print("refused | --per-report needs a folder whose candidate rows have the column report (a new folder); this folder was written one report a company")
                return 2
    wanted, passed_over = reports_to_read(picks, done, arguments.per_report)
    if arguments.limit:
        wanted = wanted[:arguments.limit]
    print(f"run | picks {len(picks)} | to read now {len(wanted)} | output folder {folder.relative_to(PROJECT) if folder.is_relative_to(PROJECT) else folder} | name of each fetched file begins {arguments.file_prefix!r} | pause {arguments.seconds} seconds", flush=True)
    print(f"rows of the picks passed over because their {'report' if arguments.per_report else 'company'} stands earlier in the picks | {passed_over}", flush=True)
    new_reports, new_candidates = not paths["reports"].exists(), not paths["candidates"].exists()
    with open(paths["reports"], "a", newline="", encoding="utf-8") as report_handle, open(paths["candidates"], "a", newline="", encoding="utf-8") as candidate_handle:
        reports = csv.writer(report_handle, delimiter="\t", lineterminator="\n")
        candidates = csv.writer(candidate_handle, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_NONE, escapechar="\\")
        if new_reports:
            reports.writerow(["cik", "name", "form", "date_filed", "address", "bytes", "text_documents", "candidate_rows", "outcome"])
        if new_candidates:
            candidates.writerow(COLUMNS + (["report"] if arguments.per_report else []))
        for pick in wanted:
            started = time.monotonic()
            cik, address = pick["cik"], pick["address"]
            accession = address.rsplit("/", 1)[-1].removesuffix(".txt")
            waiting_before = set(tool.WAITING.iterdir()) if tool.WAITING.is_dir() else set()
            answer = tool.gate(["fetch", "--url", address, "--source", tool.SOURCE_FOLDER, "--name", f"{arguments.file_prefix} {cik} {accession}.txt", "--terms", "SEC: public data; fair-access rule read (S005)", "--who", "AI (Claude), read_values_from_report_text.py", "--max-bytes", str(tool.MAX_FILE_BYTES), "--contact", contact])
            head = [cik, pick["name"], pick["form"], pick["date_filed"], address]
            saved = answer.split(" | ")[1] if answer.startswith("accepted") and " | " in answer else ""
            path = tool.DOWNLOADS / saved if saved else None
            if path is None or not path.is_file():
                reports.writerow(head + ["", "", "", "not fetched: " + answer[:150].replace(contact, "(contact)")])
                for folder in (set(tool.WAITING.iterdir()) - waiting_before if tool.WAITING.is_dir() else ()):
                    for partial in folder.iterdir():
                        if partial.is_file():
                            with open(paths["partials"], "a", newline="", encoding="utf-8") as partial_handle:
                                csv.writer(partial_handle, delimiter="\t", lineterminator="\n").writerow([str(partial.relative_to(tool.DOWNLOADS)), partial.stat().st_size, time.strftime("%Y-%m-%d %H:%M:%S")])
                            partial.unlink()
            else:
                size = path.stat().st_size
                with open(path, encoding="latin-1") as source:
                    found, documents = candidates_of_submission(tool, source.read(tool.MAX_FILE_BYTES))
                for row in found:
                    candidates.writerow([cik] + [str(row[name]).replace("\t", " ") for name in COLUMNS[1:]] + ([accession] if arguments.per_report else []))
                reports.writerow(head + [size, documents, len(found), "read"])
                tool.gate(["retire", "--reason", f"read by read_values_from_report_text.py on the student's order of entry {arguments.order_entry}; the student permitted fetching and deleting such files (entry 189); its address stays in the manifest and in the table of reports read", "--yes-delete", saved])
            report_handle.flush()
            candidate_handle.flush()
            wait = arguments.seconds - (time.monotonic() - started)
            if wait > 0:
                time.sleep(wait)
    print(f"companies asked for | {len(wanted)} | skipped, already in the output | {len(done)}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run")
    run.add_argument("--picks", required=True)
    run.add_argument("--contact-file", required=True)
    run.add_argument("--seconds", type=float, default=3.0)
    run.add_argument("--limit", type=int, default=0)
    run.add_argument("--retry-not-fetched", action="store_true", help="try again the companies whose report was not fetched in an earlier run")
    run.add_argument("--output-folder", default=str(TARGET), help="where the tables of this reading go (added 2026-12-01): a targeted reading of some companies again names a folder of its own, so that the tables of the first reading stay as they are")
    run.add_argument("--file-prefix", default="values from text", help="the first words of the name under which the gate keeps each fetched report until it is deleted (added 2026-12-01)")
    run.add_argument("--per-report", action="store_true", help="(added 2026-12-01, entry 484) read every report of the picks, also several of one company, each kept apart by its accession number in a column report of a new folder; without it a company is read once")
    run.add_argument("--order-entry", default="252", help="the entry of the decision record with the student's order for this reading; it goes into the reason recorded when a report is deleted (added 2026-12-01)")
    rows = commands.add_parser("rows")
    rows.add_argument("--file", required=True)
    rows.add_argument("--cik", default="")
    choose_command = commands.add_parser("choose")
    choose_command.add_argument("--output-folder", default=str(TARGET), help="the folder whose candidate rows are read and into which the chosen values are written (added 2026-12-01)")
    arguments = parser.parse_args()
    return {"run": command_run, "rows": command_rows, "choose": command_choose}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main())
