#!/usr/bin/env python3
"""Tests of `read_values_from_report_text.py` on a made-up report (simulated). Written by the AI (Claude Fable 5.2) on 2026-11-26.

Prints labels and data only. With `--plant-error` one expected value is made wrong, to show that the tests can fail.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from read_values_from_report_text import candidates_of, choose, is_heading_of_years, is_table_row, numbers_in, pick_column, shares_of  # noqa: E402

PLANT = "--plant-error" in sys.argv
ROWS = [
    "As of March 1, 2011 there were 12,345,678 shares of common stock outstanding.",
    "Our equipment is sold by 87 representatives.",
    "CONSOLIDATED BALANCE SHEETS",
    "(in thousands, except share data)",
    "December 31, 2010 December 31, 2009",
    "Property and equipment, net 300 280",
    "Total assets $ 1,500 $ 1,400",
    "Total stockholders' equity 600 (50)",
    "Total liabilities and stockholders' equity $ 1,500 $ 1,400",
    "CONSOLIDATED STATEMENTS OF OPERATIONS",
    "2010 2009",
    "Product sales 700 650",
    "Total revenues 900 800",
    "Net income per share 0.12 0.10",
    "Net income (loss) 120 (30)",
    "Total income tax provision 40 10",
    "CONSOLIDATED STATEMENTS OF CASH FLOWS",
    "2010 2009",
    "Net cash provided by operating activities 150 90",
    "Purchases of property and equipment (60) (1) (45)",
    "Net cash used in investing activities from continuing operations (60) (45)",
    "Operating margin 12 %",
]
found = candidates_of(ROWS, "10-K")
by = {}
for row in found:
    by.setdefault(row["item"], []).append(row)
picked = choose([{**row, "heading_fits": str(row["heading_fits"])} for row in found])
SECOND = ["BALANCE SHEET DATA", "Total assets 2,665,497 3,722,186 5,214,576", "STATEMENTS OF OPERATIONS BY QUARTER", "Net loss 395.0 4.8 475.4"] + ["filler"] * 700 + [
    "CONSOLIDATED BALANCE SHEET", "(in millions)", "2009 2008", "Total assets $ 2,665 $ 3,722", "Total preferred equity 5 5", "Total shareholders' equity 1,198 1,718", "Total liabilities and shareholders' equity $ 2,665 $ 3,722",
    "CONSOLIDATED STATEMENT OF OPERATIONS", "2009 2008", "Net loss (521) (1,040)"]
CHOICE = choose([{**row, "heading_fits": str(row["heading_fits"]), "position": str(row["position"])} for row in candidates_of(SECOND, "10-K")])
CASES = [
    ("V01", "brackets are negative", numbers_in("120 (30)"), [120.0, -30.0]),
    ("V02", "a footnote mark is skipped", numbers_in("(60) (1) (45)"), [-60.0, -45.0]),
    ("V03", "dollar signs and commas", numbers_in("$ 1,500 $ 1,400"), [1500.0, 1400.0]),
    ("V18", "a reference to a note is skipped", numbers_in("(Note 6) 4,518,675 4,805,542"), [4518675.0, 4805542.0]),
    ("V19", "equity securities are not equity", candidates_of(["BALANCE SHEETS", "Total equity securities 384.7 807.3"]), []),
    ("V20", "the change in net assets from operations is not cash from operations", [r["item"] for r in candidates_of(["STATEMENTS OF CASH FLOWS", "Net increase (decrease) in net assets resulting from operations 5 6"])], ["net_income"]),
    ("V21", "the balance sheet that balances is found past a table of several years", (CHOICE["total_assets"]["numbers"], CHOICE["total_assets"]["how_chosen"]), ("2665 3722", "near the balance sheet that balances")),
    ("V22", "equity is the last row before the closing line", CHOICE["equity"]["numbers"], "1198 1718"),
    ("V23", "net income is taken near the balance sheet, not from the quarterly table", CHOICE["net_income"]["numbers"], "-521 -1040"),
    ("V24", "without a balance sheet that balances the first row under the fitting heading is taken", choose([{**row, "heading_fits": str(row["heading_fits"])} for row in candidates_of(["BALANCE SHEET", "Total assets 10 9"])])["total_assets"]["how_chosen"], "first row under the fitting heading"),
    ("V04", "row of years", is_heading_of_years("December 31, 2010 December 31, 2009"), ["2010", "2009"]),
    ("V05", "a row with other numbers is no row of years", is_heading_of_years("Total assets in 2010 were 1,500"), []),
    ("V06", "total assets under the balance sheet", (by["total_assets"][0]["numbers"], by["total_assets"][0]["heading"], by["total_assets"][0]["scale"], by["total_assets"][0]["years"]), ("1500 1400", "BS", "thousands", "2010 2009")),
    ("V07", "equity, negative earlier year", by["equity"][0]["numbers"], "600 -50"),
    ("V08", "the line of liabilities and equity is not equity", len(by["equity"]), 1),
    ("V09", "revenue chosen is the total", picked["revenue"]["numbers"], "900 800"),
    ("V10", "net income without the per-share row", [row["numbers"] for row in by["net_income"]], ["120 -30"]),
    ("V11", "income tax is no revenue; a part line such as product sales is not taken", [row["numbers"] for row in by["revenue"]], ["900 800"]),
    ("V12", "cash from operations without the investing row", [row["numbers"] for row in by["cash_from_operations"]], ["150 90"]),
    ("V13", "capital expenditure", (by["capital_expenditure"][0]["numbers"], by["capital_expenditure"][0]["heading"]), ("-60 -45", "CF")),
    ("V14", "physical assets under the balance sheet chosen before the prose row", picked["physical_assets"]["numbers"], "300 280"),
    ("V15", "shares on the cover", shares_of(ROWS)[0]["numbers"], "12345678"),
    ("V16", "the scale does not carry to a far heading", by["cash_from_operations"][0]["scale"], "thousands"),
    ("V17", "a row with a percent sign is no candidate", any("margin" in row["row"] for row in found), False),
    ("V25", "a lone dash in a column counts as 0", numbers_in("$ - $ - $ (5,000,139 )"), [0.0, 0.0, -5000139.0]),
    ("V26", "a date and a plain year are no values", numbers_in("for the year ended April 30, 2010 (860,107 ) (311,027 )"), [-860107.0, -311027.0]),
    ("V27", "a sentence is no table row", is_table_row(" for the years ended April 30, 2010 and 2009 totaled $0."), False),
    ("V28", "a name of a company with a digit is no table row", is_table_row(" and Sale Contract between National Property Investors 8, a California"), False),
    ("V29", "cells of a table are a table row", is_table_row(" (Note D) $ 4,283 $ (409 )"), True),
    ("V30", "a name on one row and its numbers on the next are joined", [row["numbers"] for row in candidates_of(["BALANCE SHEETS", "TOTAL ASSETS", "$ 134 $ 4,647"])], ["134 4647"]),
    ("V31", "net loss from operations and before taxes are not net income", [row["numbers"] for row in candidates_of(["STATEMENTS OF OPERATIONS", "Net loss from operations (796,093 ) (307,860 )", "Net loss before income taxes (800,000 ) (310,000 )", "Net loss (860,107 ) (311,027 )"])], ["-860107 -311027"]),
    ("V32", "words on the scale in a long sentence are not taken", candidates_of(["BALANCE SHEETS", "The Company recorded an impairment that management estimated, on the basis of the appraisal described below, in millions of dollars for the reporting unit as a whole.", "Total assets $ 338,098,771 $ 236,488,323"])[0]["scale"], "not stated"),
    ("V33", "words on the currency near the statement are kept", candidates_of(["CONSOLIDATED BALANCE SHEETS", "(Amounts in thousands of RMB)", "Total assets 229,474 381,059 651,771"])[0]["currency_note"], "RMB"),
    ("V34", "the column of the latest year is taken when the years run from old to new, and a last number beyond the years is not", pick_column("332388 434472 598344 693089 872085 132134".split(), "2006 2007 2008 2009 2010".split()), ("872085", "2010", "number 5; the column of the latest year; uncertain, the row has one number more than the headings have years", "")),
    ("V35", "a leading reference to a note is dropped", pick_column("4 598344 693089 872085".split(), "2008 2009 2010".split()), ("872085", "2010", "number 3; the column of the latest year", "yes")),
    ("V36", "a small first value is kept when the other numbers are small too", pick_column("4 383 504".split(), "2010 2009".split())[0], "4"),
    ("V37", "the first column when it is the latest year", pick_column("1500 1400".split(), "2010 2009".split()), ("1500", "2010", "first number; it is the column of the latest year", "")),
    ("V38", "no years: the first number, year unknown", pick_column("1500 1400".split(), []), ("1500", "", "first number; no years in the column headings", "")),
    ("V39", "the number of shares on the line after the word outstanding", shares_of(["The number of shares of the Registrant's common stock, $0.01 par value per share, outstanding at", "March 10, 2010 was 19,123,456."])[0]["numbers"], "19123456"),
    ("V40", "for physical assets a net line comes before a part line", choose([{**row, "heading_fits": str(row["heading_fits"])} for row in candidates_of(["BALANCE SHEETS", "Land 975,311 975,311", "Property, plant and equipment, net 43,243,000 44,823,000", "Total assets $ 100 $ 90", "Total liabilities and stockholders' equity $ 100 $ 90"])])["physical_assets"]["numbers"], "43243000 44823000"),
    ("V41", "the end of a number in brackets is no note on the scale", candidates_of(["STATEMENTS OF OPERATIONS", "Non-recurring income (20,000 ) - -", "Net sales $ 233,673,688 $ 337,177,482"])[0]["scale"], "not stated"),
    ("V42", "a note (000's omitted) is a note on the scale", candidates_of(["STATEMENTS OF OPERATIONS", "(000's omitted)", "Net sales $ 233 $ 337"])[0]["scale"], "thousands"),
    ("V43", "at a repeated heading old words on the scale do not carry over", candidates_of(["Balance Sheet Data", "(in millions)", "Total assets 338 236"] + ["text"] * 20 + ["BALANCE SHEETS", "Total assets $ 338,098,771 $ 236,488,323"])[1]["scale"], "not stated"),
    ("V44", "a small amount after the word outstanding is no number of shares; a par value is passed over", [row["numbers"] for row in shares_of(["Class Outstanding at", "August 4, 2018", "Common Stock, par value $0.0001 20,000,000", "text", "5,000,000 issued and outstanding at June 30, 2018", "and December 31, 2017 2,000 2,000"])], ["20000000"]),
]
failed = 0
for index, (identifier, what, got, expected) in enumerate(CASES):
    if PLANT and index == 5:
        expected = ("1400 1500", "BS", "thousands", "2010 2009")
    ok = got == expected
    failed += not ok
    print(f"{identifier} | {what} | {got!r} | {expected!r} | {'pass' if ok else 'FAIL'}")
print(f"tests | {len(CASES)} | failed | {failed}")
sys.exit(1 if failed else 0)
