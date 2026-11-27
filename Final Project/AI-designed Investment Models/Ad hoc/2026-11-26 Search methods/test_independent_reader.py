#!/usr/bin/env python3
"""Tests of `independent_reader.py` on made-up report rows (simulated; no row comes from a real report). Written by the AI (Claude Fable 5.2) on 2026-11-26 on the student's order "Write unit tests first".

Prints labels and data only: one line per test with what the reader gave, what was expected, and pass or FAIL; then counts. Exit code 1 if a test fails.
`--plant-error` makes the expectation of one test wrong, to show that the run can fail.
`--plant-each` makes the expectation of every test wrong in turn and counts how many of them then fail; every one must.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import independent_reader as R  # noqa: E402


def numbered(rows: list[str], start: int = 1) -> list[str]:
    return [f"{start + k}\t{row}" for k, row in enumerate(rows)]


def read(rows: list[str]) -> dict:
    return R.read_report(numbered(rows))


def short(answer: dict, item: str):
    """(number, scale, row number) of an item, or None."""
    return (answer[item][0], answer[item][1], answer[item][3]) if item in answer else None


FILLER = ["The Company develops software.", "See the notes."]
# A plain report: statements in the usual order, scale words on one row, latest year first.
PLAIN = [
    "ACME CORP",                                                         # 1
    "CONSOLIDATED BALANCE SHEETS",                                       # 2
    "(in thousands, except share data)",                                 # 3
    "December 31, 2010 December 31, 2009",                               # 4
    "Cash and cash equivalents $ 200 $ 150",                             # 5
    "Accounts receivable 400 350",                                       # 6
    "Property and equipment, net 300 280",                               # 7
    "Goodwill 600 620",                                                  # 8
    "Total assets $ 1,500 $ 1,400",                                      # 9
    "Accounts payable 500 450",                                          # 10
    "Total liabilities 900 1,450",                                       # 11
    "Additional paid-in capital 9,000 9,000",                            # 12
    "Accumulated deficit (8,400 ) (9,050 )",                             # 13
    "Total stockholders' equity 600 (50 )",                              # 14
    "Total liabilities and stockholders' equity $ 1,500 $ 1,400",        # 15
    "CONSOLIDATED STATEMENTS OF OPERATIONS",                             # 16
    "(in thousands)",                                                    # 17
    "2010 2009",                                                         # 18
    "Product sales 700 650",                                             # 19
    "Service fees 200 150",                                              # 20
    "Total revenues 900 800",                                            # 21
    "Cost of sales 500 480",                                             # 22
    "Interest income 12 9",                                              # 23
    "Interest expense, net (40 ) (35 )",                                 # 24
    "Net income (loss) 120 (30 )",                                       # 25
    "Net income per share 0.12 (0.03 )",                                 # 26
    "CONSOLIDATED STATEMENTS OF CASH FLOWS",                             # 27
    "(in thousands)",                                                    # 28
    "2010 2009",                                                         # 29
    "Net income (loss) 120 (30 )",                                       # 30
    "Depreciation 30 20",                                                # 31
    "Net cash provided by operating activities 150 90",                  # 32
    "Purchases of property and equipment (60 ) (45 )",                   # 33
    "Net cash used in investing activities (60 ) (45 )",                 # 34
    "Proceeds from borrowings 10 5",                                     # 35
    "Net cash provided by financing activities (40 ) 5",                 # 36
    "Cash and cash equivalents at end of year 200 150",                  # 37
]
plain = read(PLAIN)

# Headings that contradict the amounts: the heading names 2010 first, the closing cash of the cash flow statement (388) stands in the second column of the balance sheet.
REVERSED = [
    "BALANCE SHEETS",                                                    # 1
    "March 31, 2010 June 30, 2009",                                      # 2
    "Cash $ 45,300 $ 388",                                               # 3
    "Fixed assets 435,149 435,149",                                      # 4
    "Accumulated depreciation (39,889 ) (72,525 )",                      # 5
    "395,260 362,624",                                                   # 6
    "Total Assets $ 440,560 $ 363,012",                                  # 7
    "Accounts payable 4,030,660 4,027,914",                              # 8
    "Common stock 900 900",                                              # 9
    "Accumulated deficit (3,591,000 ) (3,665,802 )",                     # 10
    "Total Stockholders' Equity (3,590,100 ) (3,664,902 )",              # 11
    "Total Liabilities and Stockholders' Equity $ 440,560 $ 363,012",    # 12
    "STATEMENTS OF CASH FLOWS",                                          # 13
    "Nine Months Ended",                                                 # 14
    "March 31, 2010 March 31, 2009",                                     # 15
    "Net loss (9,014 ) (3,653 )",                                        # 16
    "Depreciation 32 29",                                                # 17
    "Net cash provided by (used for)",                                   # 18
    "operating activities (348,945 ) (748,722 )",                        # 19
    "Fixed assets - (435,149 )",                                         # 20
    "Net cash used in investing activities - (435,149 )",                # 21
    "Cash at end of period 388 45,300",                                  # 22
]
reversed_answer = read(REVERSED)

# Scale words split over two rows; a column of note numbers; the owners' line with its name on the row before; revenue as a sum row with another name; the years from old to new.
SPLIT = [
    "CONSOLIDATED",                                                      # 1
    "BALANCE SHEETS",                                                    # 2
    "(In",                                                               # 3
    "thousands, except share and per share information)",                # 4
    "Note 2008 2009",                                                    # 5
    "Cash 5 100 123",                                                    # 6
    "Vessels, net 6 4,000 3,877",                                        # 7
    "Other assets 900 1,000",                                            # 8
    "5,000 5,000",                                                       # 9
    "Borrowings 7 2,000 1,800",                                          # 10
    "Trade payables 500 700",                                            # 11
    "2,500 2,500",                                                       # 12
    "Share capital 8 2,000 2,000",                                       # 13
    "Retained earnings 500 500",                                         # 14
    "2,500 2,500",                                                       # 15
    "$ 5,000 $ 5,000",                                                   # 16
    "CONSOLIDATED STATEMENTS OF INCOME",                                 # 17
    "(In thousands)",                                                    # 18
    "Note 2008 2009",                                                    # 19
    "Revenues 23 1,100 1,200",                                           # 20
    "Other operating income 23 50 64",                                   # 21
    "Revenues and Other Operating Income 1,150 1,264",                   # 22
    "Raw materials and consumables used 24 (400 ) (480 )",               # 23
    "Financial income 28 9 15",                                          # 24
    "NET PROFIT 380 411",                                                # 25
    "Net profit attributable to",                                        # 26
    "Parent Company 150 180",                                            # 27
    "Non-controlling interests 22 230 231",                              # 28
    "CONSOLIDATED STATEMENTS OF CASH FLOWS",                             # 29
    "(In thousands)",                                                    # 30
    "2008 2009",                                                         # 31
    "Net profit 380 411",                                                # 32
    "Depreciation 100 110",                                              # 33
    "Net cash flows from operating activities 500 560",                  # 34
    "Purchase of vessels - -",                                           # 35
    "Payments for construction in progress (70 ) (90 )",                 # 36
    "Net cash flows used in investing activities (70 ) (90 )",           # 37
    "Cash at end of year 100 123",                                       # 38
]
split = read(SPLIT)

# A table of contents with page numbers that repeat, and a far smaller pair, before the real balance sheet.
WITH_CONTENTS = ["Item 1. Business 4", "Item 1A. Risk Factors 9", "Item 2. Properties 12", "Item 3. Legal Proceedings 12", "Item 4. Reserved 13", "Item 5. Market 13", "Item 6. Selected Data 15", "Item 7. Discussion 15"] + PLAIN
with_contents = read(WITH_CONTENTS)

# The income statement stands BEFORE the balance sheet, and a summary of results with other numbers stands far above.
INCOME_FIRST = PLAIN[15:26] + PLAIN[26:37] + PLAIN[0:15]
income_first = read(INCOME_FIRST)

CASES = [
    ("T01", "amounts at the end of a row: brackets are negative, a lone dash is 0", R.amounts_of("Net loss $ (1,138 ) $ - $ 18,784"), ("Net loss", [(-1138, "-1138"), (0, "0"), (18784, "18784")])),
    ("T02", "amounts inside a name stay in the name", R.amounts_of("Fixed assets, net of accumulated depreciation of $38,301 and $23,567 as of December 31, 2009 and 2008, respectively 166,523 224,113")[1], [(166523, "166523"), (224113, "224113")]),
    ("T03", "a sentence has no amounts at its end", R.amounts_of("The Company had no revenue during the years ended December 31, 2010 and 2009.")[1], []),
    ("T04", "a decimal amount keeps its printed digits", R.amounts_of("Total assets 3,673.6 3,512.0")[1], [(3673, "3673.6"), (3512, "3512.0")]),
    ("T05", "a row of dates is a heading, a row with a name is not", (R.is_date_heading("December 31, 2010 December 31, 2009"), R.is_date_heading("2009 2008"), R.is_date_heading("Total assets 2,009 2,008")), (True, True, False)),
    ("T06", "dates of a heading in the order printed", R.dates_in("March 31, 2010 June 30, 2009 (Unaudited)"), [(2010, 3, 31), (2009, 6, 30)]),
    ("T07", "a date with its year and a plain year after it: the first column is the latest", R.latest_column("December 31, 2009 2008", 2), (0, "2009", True)),
    ("T08", "the column of the latest date, heading settled", R.latest_column("Note 2008 2009", 2), (1, "2009", True)),
    ("T09", "more dates than columns: the last ones are the columns", R.latest_column("Period from March 7, 2007 March 31, 2009 March 31, 2010", 2), (1, "2010", True)),
    ("T10", "no dates: first column, heading not settled", R.latest_column("ASSETS", 2), (0, "", False)),
    ("T11", "scale words split over two rows are found once joined", R.scale_of("(In thousands, except share and per share information)"), "thousands"),
    ("T12", "the end of a number in brackets is no scale note; a note (000's omitted) is", (R.scale_of("Non-recurring income (20,000 ) - -"), R.scale_of("(000's omitted)")), ("", "thousands")),
    ("T13", "plain report: total assets, closing total, equity", (short(plain, "total_assets"), short(plain, "total_liabilities_and_equity"), short(plain, "equity")), (("1500", "thousands", 9), ("1500", "thousands", 15), ("600", "thousands", 14))),
    ("T14", "plain report: parts of equity larger than total assets do not hide the balance sheet", "total_assets" in plain, True),
    ("T15", "plain report: physical assets is the one net line", short(plain, "physical_assets"), ("300", "thousands", 7)),
    ("T16", "plain report: revenue is the row that sums the rows above it", short(plain, "revenue"), ("900", "thousands", 21)),
    ("T17", "plain report: interest income, not the net interest expense line", short(plain, "interest_or_investment_income"), ("12", "thousands", 23)),
    ("T18", "plain report: net income by the tie to the cash flow statement, not the per-share row", short(plain, "net_income"), ("120", "thousands", 25)),
    ("T19", "plain report: cash from operations and capital expenditure", (short(plain, "cash_from_operations"), short(plain, "capital_expenditure")), (("150", "thousands", 32), ("-60", "thousands", 33))),
    ("T20", "the year of the column taken", plain["total_assets"][2], "2010"),
    ("T21", "reversed headings: the closing cash moves the balance sheet to the second column", (short(reversed_answer, "total_assets"), short(reversed_answer, "equity")), (("363012", "not stated", 7), ("-3664902", "not stated", 11))),
    ("T22", "reversed headings: the net line without a name after accumulated depreciation is physical assets", short(reversed_answer, "physical_assets"), ("362624", "not stated", 6)),
    ("T23", "a name that runs over two rows: cash from operations", short(reversed_answer, "cash_from_operations"), ("-348945", "not stated", 19)),
    ("T24", "split scale words reach the balance sheet; totals without names are found by their amounts; latest year is the second column", (short(split, "total_assets"), short(split, "total_liabilities_and_equity")), (("5000", "thousands", 9), ("5000", "thousands", 16))),
    ("T25", "equity without a name: the row that with an earlier row gives the closing total", short(split, "equity"), ("2500", "thousands", 15)),
    ("T26", "a column of note numbers is dropped", short(split, "physical_assets"), ("3877", "thousands", 7)),
    ("T27", "revenue is the sum row also under another name", short(split, "revenue"), ("1264", "thousands", 22)),
    ("T28", "the owners' line whose name stands on the row before", short(split, "net_income"), ("180", "thousands", 27)),
    ("T29", "financial income counts as interest or investment income", short(split, "interest_or_investment_income"), ("15", "thousands", 24)),
    ("T30", "a first capital expenditure line printed as a dash gives way to a later line", short(split, "capital_expenditure"), ("-90", "thousands", 36)),
    ("T31", "page numbers of a table of contents are not taken for a balance sheet", short(with_contents, "total_assets"), ("1500", "thousands", 17)),
    ("T32", "the income statement before the balance sheet is found", (short(income_first, "revenue"), short(income_first, "net_income"), short(income_first, "total_assets")), (("900", "thousands", 6), ("120", "thousands", 10), ("1500", "thousands", 31))),
    ("T33", "a report without any balancing pair gives no balance sheet items", [item for item in read(FILLER * 5 + ["Total assets 1,500 1,400", "Total liabilities 900 1,450"]) if item in ("total_assets", "total_liabilities_and_equity", "equity")], []),
    ("T34", "small amounts must be equal to the unit; large ones may differ by 2", (R.balancing_pairs(R.parse(numbered(["a 36", "x 1", "y 2", "z 3", "w 4", "b 37"]))), R.balancing_pairs(R.parse(numbered(["Total assets 5,365,672", "x 1", "y 2", "z 3", "w 4", "Total 5,365,671"])))), ([], [(0, 5)])),
    ("T35", "rows of years are not amounts", R.parse(numbered(["2011 2010"]))[0]["values"], []),
    ("T37", "an interest income line printed as a dash gives way to a later one with an amount", short(read(PLAIN[:22] + ["Interest income - 17", "Other income 5 5", "Interest income 2 -"] + PLAIN[23:]), "interest_or_investment_income"), ("2", "thousands", 25)),
    ("T38", "cash from operations is the total including discontinued operations, not the continuing-operations line (ruling of entry 302)", short(read(PLAIN[:31] + ["Net cash provided by operating activities - continuing operations 150 90", "Net cash used by discontinued operations (20 ) (10 )", "Net cash provided by operating activities 130 80"] + PLAIN[32:]), "cash_from_operations"), ("130", "thousands", 34)),
    ("T39", "the same where the line reads continuing operating activities", short(read(PLAIN[:31] + ["Net cash provided by (used in) continuing operating activities 150 90", "Net cash provided by (used in) discontinued operating activities (20 ) (10 )", "Net cash provided by (used in) operating activities 130 80"] + PLAIN[32:]), "cash_from_operations"), ("130", "thousands", 34)),
    ("T36", "every number given is one printed in the report", all(value[0].lstrip("-").replace(".", "") in "".join(PLAIN).replace(",", "") for value in plain.values()), True),
]

PLANT = "--plant-error" in sys.argv
PLANT_EACH = "--plant-each" in sys.argv
failed = 0
would_fail = 0
for index, (identifier, what, got, expected) in enumerate(CASES):
    if PLANT and index == 12:
        expected = ("planted", expected)
    ok = got == expected
    failed += not ok
    would_fail += got != ("planted", expected)
    if not PLANT_EACH:
        print(f"{identifier} | {what} | {got!r} | {expected!r} | {'pass' if ok else 'FAIL'}")
print(f"tests | {len(CASES)} | failed | {failed}")
if PLANT_EACH:
    print(f"expectation of each test made wrong in turn | tests | {len(CASES)} | of them failing then | {would_fail}")
sys.exit(1 if failed or (PLANT_EACH and would_fail != len(CASES)) else 0)
