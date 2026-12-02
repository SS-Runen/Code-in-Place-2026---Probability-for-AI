#!/usr/bin/env python3
"""Tests of the pure functions of `build_measure_tables.py` on made-up values. Written by the AI (Claude Fable 5.2) on 2026-11-27.
Each line: test id | what is tested | value found | value expected | pass or FAIL. The last line counts the tests and the failures. Exit code 1 if a test fails. Nothing is read from the project's data, and nothing is written into the project:
T81 and T82 (added 2026-12-02) write made-up files into a temporary folder, which is removed at the end, and T82 points the program's two paths at that folder while it runs.
"""
import csv
import importlib.util
import io
import shutil
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("build_measure_tables", TOOLS / "build_measure_tables.py")
tool = importlib.util.module_from_spec(spec)
sys.modules["build_measure_tables"] = tool
spec.loader.exec_module(tool)

results = []


def check(identifier: str, what: str, found, expected) -> None:
    results.append((identifier, what, found, expected))


def item(value: float, unit: str = "USD", method: str = "read", note: str = "") -> tuple:
    return (value, unit, method, note)


ITEMS = {"C02": item(200.0), "C03": item(80.0), "C04": item(30.0), "C07": item(12.0), "C11": item(150.0), "C10_cover_page_count": item(1000.0, "shares", "read", "date of the count: 2022-01-25"),
         "B_interest_income": item(9.0), "B_interest_expense": item(4.0), "B_noninterest_income": item(5.0), "B_noninterest_expense": item(7.0), "B_amortization_of_intangibles": item(1.0), "B_deposits": item(120.0),
         "I_premiums_earned": item(50.0), "I_claims_and_benefits": item(35.0)}
ROW = tool.company_row((20.0, "USD", "1 read: net income"), ITEMS)
check("T01", "built company measures: C13 = C04 - C07, C14 = C01 / C02, C15 = C01 / C03, C16 = C03 / C02", (ROW["C13_free_cash_flow"], ROW["C14_return_on_assets"], ROW["C15_return_on_equity"], ROW["C16_equity_against_total_assets"]), ("18.00", "0.100000", "0.250000", "0.400000"))
check("T02", "bank and insurer measures: net interest income calculated where it is not tagged; B01 without the amortization of intangibles; B02, B03, I01", (ROW["B_net_interest_income"], ROW["B_net_interest_income_how"], ROW["B01_efficiency_ratio"], ROW["B01_amortization_of_intangibles_taken_out"], ROW["B02_net_interest_income_against_total_assets"], ROW["B03_deposits_against_total_assets"], ROW["I01_claims_against_premiums"]),
      ("5.00", "calculated: interest and dividend income less interest expense", "0.600000", "yes", "0.025000", "0.600000", "0.700000"))
check("T03", "missing ids, the date of the cover-page count, the currency", (ROW["missing"], ROW["C10_cover_page_count_date"], ROW["currency"], ROW["C10_shares_cover_page"]), ("C05 C06 C12 H03 C17 C18", "2022-01-25", "USD", "1000.00"))
EMPTY = tool.company_row(None, {"C02": item(200.0), "C03": item(0.0)})
check("T04", "no profit: no return; a missing value stays empty and is never a zero; every id without a value is listed", (EMPTY["C14_return_on_assets"], EMPTY["C13_free_cash_flow"], EMPTY["C07_capital_expenditure"], EMPTY["C16_equity_against_total_assets"], EMPTY["missing"]), ("", "", "", "0.000000", "C01 C04 C05 C06 C07 C11 C12 H03 C17 C18"))
MIXED = tool.company_row((20.0, "USD", "m"), {"C02": item(200.0, "EUR"), "C03": item(0.0), "C04": item(5.0), "C07": item(-3.0, "USD", "largest of the other tags of the family (it may be a part of the spending)")})
check("T05", "two currencies: no ratio across them; a divisor of zero gives no ratio; a negative C07 and a C07 from the family are noted and C13 uses the value as tagged", (MIXED["C14_return_on_assets"], MIXED["C15_return_on_equity"], MIXED["C13_free_cash_flow"], MIXED["notes"].count(";"), "EUR, USD" in MIXED["notes"]), ("", "", "8.00", 2, True))
check("T06", "every row has exactly the columns of the table that the row function fills", sorted(set(tool.COMPANY_COLUMNS) - set(ROW)), sorted(["company_number", "fiscal_year_end", "home_economy", "industry_division", "kind", "shows_physical_assets_in_any_filing", "side", "tier"] + list(tool.PERIOD_COLUMNS) + list(tool.DOLLAR_COLUMNS) + list(tool.FLAG_COLUMNS) + list(tool.SOURCE_COLUMNS) + list(tool.SECTION_COLUMNS) + list(tool.C19_COLUMNS) + ['values_read_from_report_text']))   # SOURCE_COLUMNS added 2026-12-01 (entry 477): filled by reports_of_the_values (T47); SECTION_COLUMNS (entry 479) by section_of_the_row (T52); C19_COLUMNS (entry 493) by the writer from the kind of C19 (T68)
check("T07", "numbers of the text run: thousands separators, a minus sign, the sign word of an agent, no number", (tool.text_number("3,627.0"), tool.text_number("-62"), tool.text_number("234.0", "negative"), tool.text_number("n/a")), (3627.0, -62.0, -234.0, None))


def text(number, scale: str, months: str = "", note: str = "") -> dict:
    return {"number": number, "scale": scale, "value_in_units": None if number is None or scale not in tool.SCALES else number * tool.SCALES[scale], "months": months, "currency": "USD" if months else "", "period_end": "2010-12-31" if months else "", "note": note}


KNOWN = tool.text_row({"net_income": text(-234.0, "millions", "12"), "total_assets": text(3627.0, "millions"), "equity": text(3238.7, "millions"), "cash_from_operations": text(500.0, "millions", "12"), "capital_expenditure": text(-120.0, "millions", "12")})
check("T08", "report text, scales known: levels in units, ratios, C13 under its stated assumption", (KNOWN["C01_net_income"], KNOWN["C14_return_on_assets"], KNOWN["C13_if_capital_expenditure_is_its_absolute_value"], KNOWN["scale_basis"], KNOWN["months_of_the_flows"], KNOWN["missing"]),
      ("-234000000.00", f"{-234.0 / 3627.0:.6f}", "380000000.00", "in units: every scale is known", "12", "C11 C12 C17 C18"))   # C17 and C18 in missing since 2026-12-01 (entry 477); H03 is calculated here from total assets less equity
UNKNOWN = tool.text_row({"net_income": text(10.0, "not stated"), "total_assets": text(200.0, "not stated"), "equity": text(50.0, "thousands"), "revenue": text(None, "thousands", "3", "read as a legitimate missing item (decision record, entry 344): no value")})
check("T09", "report text, scale not stated: no level; a ratio only of two numbers without a scale; none across a known and an unknown scale; a legitimate missing revenue has no value and its note", (UNKNOWN["C01_net_income"], UNKNOWN["C14_return_on_assets"], UNKNOWN["C15_return_on_equity"], UNKNOWN["C03_equity"], UNKNOWN["C11_revenue"], UNKNOWN["scale_basis"][:5], "entry 344" in UNKNOWN["notes"], UNKNOWN["months_of_the_flows"]),
      ("", "0.050000", "", "50000.00", "", "mixed", True, "not recorded"))
check("T10", "months as a count and back", (tool.month_index("2009-12"), tool.month_of(tool.month_index("2009-12") + 1), tool.month_of(tool.month_index("2025-12-31"))), (2009 * 12 + 11, "2010-01", "2025-12"))


def month(date: str, close: float, adjusted: float, dividend: float = 0.0, split: float | None = 1.0) -> dict:
    return {"date": date, "close": close, "adjusted": adjusted, "dividend": dividend, "split": split}


START = tool.month_index("2010-01")
MONTHS = {START: month("2010-01-29", 100.0, 50.0), START + 1: month("2010-02-26", 110.0, 55.0), START + 2: month("2010-03-31", 60.0, 60.0, 0.0, 2.0), START + 3: month("2010-04-30", 63.0, 64.0, 1.0)}
check("T11", "split test: a month without a dividend agrees if adjusted ratio = price ratio x split factor; a month with a dividend is not tested", tool.split_test(MONTHS), (2, 0))
check("T12", "split test: a split that the file does not state is found", tool.split_test({**MONTHS, START + 2: month("2010-03-31", 60.0, 60.0, 0.0, 1.0)}), (1, 1))
check("T13", "price changes: P02 on adjusted prices; P01 on prices as traded times the split factors in between", tuple(round(value, 6) for value in tool.price_changes(MONTHS, START, 3, True)), (round(63.0 * 2.0 / 100.0 - 1, 6), round(64.0 / 50.0 - 1, 6)))
check("T14", "price changes: no P01 without split factors or with a month missing in between; nothing without the month-end at the end", (tool.price_changes(MONTHS, START, 3, False)[0], tool.price_changes({key: value for key, value in MONTHS.items() if key != START + 1}, START, 3, True)[0], tool.price_changes(MONTHS, START, 12, True)), (None, None, (None, None)))
# The three tests below were added on 2026-12-02 by Claude Fable 5.2 with the change of the price reader (decision record, entries 533 and 534): an empty cell of a price file is not a dividend of 0 and not a split factor of 1.
check("T69", "a cell of a price file: a number where one stands, also a stated 0; None where the cell is empty", (tool.stated_number("0.0"), tool.stated_number(" 1.5 "), tool.stated_number(""), tool.stated_number("  "), tool.stated_number(None)), (0.0, 1.5, None, None, None))
import tempfile as _tempfile   # noqa: E402  (a made-up price file in a temporary folder, removed below)
_folder = Path(_tempfile.mkdtemp(prefix="price reader test "))
try:
    (_folder / "tiingo.csv").write_text("date,close,high,low,open,volume,adjClose,adjHigh,adjLow,adjOpen,adjVolume,divCash,splitFactor\n"
                                         "2010-01-29T00:00:00.000Z,100.0,0,0,0,0,50.0,0,0,0,0,0.0,1.0\n2010-02-26T00:00:00.000Z,110.0,0,0,0,0,55.0,0,0,0,0,,\n", encoding="utf-8")
    (_folder / "alpha.csv").write_text("timestamp,open,high,low,close,adjusted close,volume,dividend amount\n2010-01-29,0,0,0,100.0,50.0,0,0.0000\n2010-02-26,0,0,0,110.0,55.0,0,\n", encoding="utf-8")
    _tiingo, _alpha = tool.monthly_prices(_folder / "tiingo.csv", "Tiingo"), tool.monthly_prices(_folder / "alpha.csv", "Alpha Vantage")
    check("T70", "the price reader: a stated dividend of 0 and a stated split factor of 1 are numbers; an empty cell is None for both providers, never 0 or 1",
          ((_tiingo[START]["dividend"], _tiingo[START]["split"]), (_tiingo[START + 1]["dividend"], _tiingo[START + 1]["split"]), (_alpha[START]["dividend"], _alpha[START]["split"]), _alpha[START + 1]["dividend"]),
          ((0.0, 1.0), (None, None), (0.0, None), None))
    check("T71", "a month whose dividend is not stated is not used by the split test, and a month whose split factor is not stated gives no price change without dividends across it",
          (tool.split_test(_tiingo), tool.price_changes(_tiingo, START, 1, True)[0], round(tool.price_changes(_tiingo, START, 1, True)[1], 6)), ((0, 0), None, 0.1))
finally:
    import shutil as _shutil
    _shutil.rmtree(_folder)
check("T15", "trading dates of the key with a month of margin; an empty date sets no bound", (tool.inside("2018-03-15", "2015-11-11", "2018-02-20"), tool.inside("2018-04-15", "2015-11-11", "2018-02-20"), tool.inside("2030-01-01", "2015-11-11", ""), tool.inside("2015-09-01", "2015-11-11", "")), (True, False, True, False))
check("T16", "economy codes: three letters by the list, the euro area, Greece and the United Kingdom as Eurostat writes them, an unknown area", [tool.economy_of(code, {"DEU": "DE"}) for code in ("DEU", "EA20", "XM", "EL", "UK", "jp", "EA19", "ZZZ")], ["DE", "XM", "XM", "GR", "GB", "JP", None, None])
check("T17", "frequency by the form of the period", [tool.frequency_of(period) for period in ("2010", "2010-Q3", "2010-07")], ["year", "quarter", "month"])
check("T18", "mean of the three months of a quarter, only where all three have a value; a series made real", (tool.quarterly_mean({"2010-01": 90.0, "2010-02": 100.0, "2010-03": 110.0, "2010-04": 100.0, "2010-05": 100.0}), tool.made_real({"2010-Q1": 500.0, "2010-Q2": 510.0}, {"2010-Q1": 125.0})), ({"2010-Q1": 100.0}, {"2010-Q1": 400.0}))
check("T19", "ratio: nothing for a missing number or a divisor of zero", (tool.ratio(1.0, 4.0), tool.ratio(None, 4.0), tool.ratio(1.0, None), tool.ratio(1.0, 0.0)), (0.25, None, None, None))
check("T20", "a pair of company and symbol is tested against all of its rows of the key: other dates alone give no; a second row without dates leaves it unchecked and sets no bound for a month; a row with fitting dates gives yes",
      (tool.pair_overlap("2025-05-30", "2026-11-30", [("2007-11-01", "2025-05-20")]), tool.pair_overlap("2025-05-30", "2026-11-30", [("2007-11-01", "2025-05-20"), ("", "")]), tool.pair_overlap("2021-07-30", "2026-11-30", [("2009-10-23", "2021-08-15"), ("", "")]),
       tool.pair_overlap("2021-03-31", "2022-12-30", [("", "")]), tool.inside_any("2025-08-29", [("2007-11-01", "2025-05-20")]), tool.inside_any("2025-08-29", [("2007-11-01", "2025-05-20"), ("", "")])),
      ("no", "not checked: the key has no trading date", "yes", "not checked: the key has no trading date", False, True))
check("T21", "series of the IMF: years after the latest actual year are left out, and all of them if no such year is stated; a month written 2010-M01 becomes 2010-01 and other periods stay; the IMF's code of the euro area",
      (tool.actual_only({"2024": 1.0, "2025": 2.0, "2026": 3.0}, "2025"), tool.actual_only({"2024": 1.0}, ""), [tool.plain_period(period) for period in ("2010-M01", "2010-Q1", "2010", "2010-01")], tool.economy_of("G163", {"DEU": "DE"}), tool.economy_of("TWN", {"DEU": "DE"})),
      ({"2024": 1.0, "2025": 2.0}, {}, ["2010-01", "2010-Q1", "2010", "2010-01"], "XM", None))
check("T22", "the latest actual year as the IMF writes it: a plain year; a fiscal year, of which the first year is taken so that no projection passes as an actual value; no year",
      ([tool.first_year_in(text) for text in ("2025", "FY2024/25", "FY2025/26", "", None)], tool.actual_only({"2024": 1.0, "2025": 2.0, "2026": 3.0}, tool.first_year_in("FY2024/25"))), (["2025", "2024", "2025", "", ""], {"2024": 1.0}))
check("T23", "columns of a wide table: a source and a frequency each keep their own column; a value is never moved and an empty cell stays empty",
      (tool.column_name("E02", "IMF", "year"), tool.column_name("E02", "BIS", "quarter") != tool.column_name("E02", "IMF", "quarter"),
       tool.wide_rows({("PH", "2019"): {"E02 | IMF | by the year": "50.1"}, ("DE", "2019"): {"E02 | IMF | by the year": "137.9", "E02 | World Bank | by the year": "80.0"}})),
      ("E02 | IMF | by the year", True, (["economy", "period", "E02 | IMF | by the year", "E02 | World Bank | by the year"], [["DE", "2019", "137.9", "80.0"], ["PH", "2019", "50.1", ""]])))
STORED = [dict(zip(tool.STORE_COLUMNS, cells)) for cells in (("E01", "w", "IMF", "u", "f", "USA", "s", "2019", "108.842647"), ("E01", "w", "IMF", "u", "f", "USA", "s", "2020", repr(0.1 + 0.2)), ("E01", "w", "IMF", "u", "f", "DEU", "s", "2019", "59.5"))]
check("T24", "the store of extracted series: the observations of a series are put together again; a value reads back as the same number; only the periods from the first year on are kept, in order",
      (list(tool.grouped_series(STORED)), list(tool.from_the_window({"2001": 2.0, "1999": 1.0, "2000-Q1": 3.0, "x": 9.0}))),
      ([("E01", "w", "IMF", "u", "f", "USA", "s", {"2019": 108.842647, "2020": 0.1 + 0.2}), ("E01", "w", "IMF", "u", "f", "DEU", "s", {"2019": 59.5})], ["2000-Q1", "2001"]))

# ---- whose prices a file holds (the student's rule of 2026-11-30, decision record, entry 446: only a company's own row counts). The dates are those of real cases; the function sees dates only.
OLD_HOLDER, NEW_HOLDER, FUND = ("1992-10-28", "2017-07-03", "Stock", "USD"), ("2017-04-10", "2026-11-24", "Stock", "USD"), ("2018-04-10", "2026-11-24", "ETF", "USD")
check("T25", "the row that the first provider answers with: the latest last date; of two with the same last date the one that began later; whatever its kind; none for no row",
      (tool.answered_row([OLD_HOLDER, NEW_HOLDER]), tool.answered_row([NEW_HOLDER, OLD_HOLDER]), tool.answered_row([("1984-09-07", "2026-11-24", "Stock", "USD"), NEW_HOLDER]), tool.answered_row([("1972-06-01", "2019-07-02", "Stock", "USD"), FUND]), tool.answered_row([])),
      (NEW_HOLDER, NEW_HOLDER, NEW_HOLDER, FUND, None))
check("T26", "own file at the first provider: the only row has the key's dates; a newer holder's row is answered although its file shares days with the old holder's dates; the newest row is a fund; the newer row lies wholly inside the old holder's dates; "
             "dates that differ by 3 days and by 10 days; a current row beside the ended one, and a current row alone, are not checked",
      (tool.own_file("Tiingo", "1992-10-30", "2017-06-30", [("1992-10-28", "2017-07-03")], [OLD_HOLDER]), tool.own_file("Tiingo", "2017-04-28", "2026-11-30", [("1992-10-28", "2017-07-03")], [OLD_HOLDER, NEW_HOLDER]),
       tool.own_file("Tiingo", "2018-04-30", "2026-11-30", [("1972-06-01", "2019-07-02")], [("1972-06-01", "2019-07-02", "Stock", "USD"), FUND]),
       tool.own_file("Tiingo", "2014-12-31", "2026-11-30", [("2012-05-01", "2026-11-04")], [("2012-05-01", "2026-11-04", "Stock", "USD"), ("2014-12-29", "2026-11-24", "Stock", "USD")]),
       tool.own_file("Tiingo", "1992-10-30", "2017-06-30", [("1992-10-25", "2017-07-06")], [OLD_HOLDER]), tool.own_file("Tiingo", "1992-10-30", "2017-06-30", [("1992-10-18", "2017-07-03")], [OLD_HOLDER]),
       tool.own_file("Tiingo", "2025-05-30", "2026-11-30", [("2007-11-01", "2025-05-20"), ("", "")], [("2007-11-01", "2025-05-20", "Stock", "USD"), ("2025-05-20", "2026-11-24", "Stock", "USD")]), tool.own_file("Tiingo", "2017-04-28", "2026-11-30", [("", "")], [OLD_HOLDER, NEW_HOLDER])),
      (tool.OWN_BY_THE_LIST, tool.NOT_OWN_BY_THE_LIST, tool.NOT_OWN_BY_THE_LIST, tool.NOT_OWN_BY_THE_LIST, tool.OWN_BY_THE_LIST, tool.NOT_OWN_BY_THE_LIST, tool.OWN_NOT_CHECKED, tool.OWN_NOT_CHECKED))
check("T27", "own file where there is no list (the second provider, or a symbol that the first provider's list does not hold): a file within the trading dates; a file that runs on years after them; a file that begins 40 days before them; one that begins 20 days before them; "
             "the list is not used for the second provider; a current row is not checked",
      (tool.own_file("Alpha Vantage", "2007-03-30", "2018-08-02", [("2007-02-22", "2018-08-02")], []), tool.own_file("Alpha Vantage", "2018-02-28", "2026-11-27", [("2014-03-28", "2019-08-20")], []),
       tool.own_file("Tiingo", "2007-01-13", "2018-08-02", [("2007-02-22", "2018-08-02")], []), tool.own_file("Tiingo", "2007-02-02", "2018-08-31", [("2007-02-22", "2018-08-02")], []),
       tool.own_file("Alpha Vantage", "2007-03-30", "2018-08-02", [("2007-02-22", "2018-08-02")], [NEW_HOLDER]), tool.own_file("Alpha Vantage", "2018-02-28", "2026-11-27", [("", "")], [])),
      (tool.OWN_BY_THE_DATES, tool.NOT_OWN_BY_THE_DATES, tool.NOT_OWN_BY_THE_DATES, tool.OWN_BY_THE_DATES, tool.OWN_BY_THE_DATES, tool.OWN_NOT_CHECKED))
check("T28", "the verdicts that give no row are exactly the two that say the file is another holder's; the verdict not checked is none of them, although it too begins with the letters n and o",
      ([verdict in tool.NOT_OWN for verdict in (tool.NOT_OWN_BY_THE_LIST, tool.NOT_OWN_BY_THE_DATES, tool.OWN_BY_THE_LIST, tool.OWN_BY_THE_DATES, tool.OWN_NOT_CHECKED)], tool.OWN_NOT_CHECKED.startswith("no")), ([True, True, False, False, False], True))

# added 2026-11-30 for the student's order of 20:48 (decision record, entry 459): the table of corrections of values from report text
value = lambda company, item_name, number, year="2018", end="2018-12-31": {"company_number": company, "item": item_name, "number": number, "year": year, "period_end": end, "note": ""}
correction = lambda company, item_name, was_read, now, year="2018", end="2018-12-31": {"company_number": company, "item": item_name, "year": year, "period_end": end, "number_as_read": was_read, "corrected_number": now, "reason": "why", "decided_in": "entry"}
rows = [value("7", "equity", -753598.0), value("7", "total_assets", 2761.0), value("8", "equity", -753598.0), value("7", "equity", -753598.0, "2017", "2017-12-31")]
unmatched = tool.apply_corrections(rows, [correction("7", "equity", "-753598", "-75359")])
check("T29", "a correction changes only the value of its company, item, year and period end, and says so in the note",
      ([row["number"] for row in rows], rows[0]["note"], [row["note"] for row in rows[1:]], unmatched), ([-75359.0, 2761.0, -753598.0, -753598.0], "corrected from -753598 to -75359 (entry): why", ["", "", ""], []))
rows = [value("7", "equity", -75000.0)]
check("T30", "a correction is not applied when the run holds another number than the one it says was read, and it is returned as unmatched",
      (tool.apply_corrections(rows, [correction("7", "equity", "-753598", "-75359")]), rows[0]["number"], rows[0]["note"]), (["7 equity 2018 2018-12-31"], -75000.0, ""))
check("T31", "without corrections nothing changes", (tool.apply_corrections(rows, []), rows[0]["number"]), ([], -75000.0))

# added 2026-11-30 for the student's orders of 21:42 (decision record, entry 461): one annual report for each row, and the period in which a profit was accrued
long_item = lambda value, report, start="", filed="2021-02-01", unit="USD": (value, unit, "read", "", report, start, filed)
long_profit = lambda value, report, start="2020-01-01", filed="2021-02-01": (value, "USD", "1 read: net income", report, start, filed)
two = tool.company_row(long_profit(20.0, "R1"), {"C02": long_item(200.0, "R1"), "C03": long_item(80.0, "R2")})
check("T32", "a measure of two values is built only where both were read from one report: C14 from the profit and total assets of one report; C15 and C16 not, with equity from another report; the note counts the reports",
      (two["C14_return_on_assets"], two["C15_return_on_equity"], two["C16_equity_against_total_assets"], two["notes"]), ("0.100000", "", "", "the items were read from 2 annual reports"))
apart = tool.company_row(long_profit(20.0, "R1"), {"C02": long_item(200.0, "R2"), "C03": long_item(80.0, "R2")})
check("T33", "the profit from another report than the items: no measure of the profit and an item, the measure of two items is built, and the note says why",
      (apart["C14_return_on_assets"], apart["C15_return_on_equity"], apart["C16_equity_against_total_assets"], apart["notes"]), ("", "", "0.400000", "the profit was read from another annual report than the items: no measure is built from the profit and an item"))
check("T34", "the period and the report of a row: the first day of the profit's period and the report of the items; without items the report of the profit; without a profit the first day of the year facts; the cover-page count names no report",
      (tool.row_source(long_profit(20.0, "R1", "2020-01-01", "2021-02-01"), {"C02": long_item(200.0, "R2", "", "2022-02-01"), "C10_cover_page_count": long_item(9.0, "R9", "", "2023-01-01", "shares")}),
       tool.row_source(long_profit(20.0, "R1", "2020-01-01", "2021-02-01"), {}), tool.row_source(None, {"C04": long_item(30.0, "R3", "2020-01-05", "2021-03-01")}), tool.row_source(None, {"C10_cover_page_count": long_item(9.0, "R9", "", "2023-01-01", "shares")})),
      ({"period_start": "2020-01-01", "report": "R2", "date_filed": "2022-02-01"}, {"period_start": "2020-01-01", "report": "R1", "date_filed": "2021-02-01"}, {"period_start": "2020-01-05", "report": "R3", "date_filed": "2021-03-01"}, {"period_start": "", "report": "", "date_filed": ""}))
check("T35", "a year fact that begins on another day than the profit's period is named in the notes; a date fact and a year fact of the same first day are not",
      tool.company_row(long_profit(20.0, "R1", "2020-01-01"), {"C02": long_item(200.0, "R1"), "C04": long_item(30.0, "R1", "2020-01-05"), "C11": long_item(150.0, "R1", "2020-01-01")})["notes"],
      "a year fact of this row begins on another day than the profit's period: C04 2020-01-05")
check("T36", "the first day of a period of so many months: a calendar year; a year of 52 weeks that ends on January 29; a quarter; a year that ends on the last day of February",
      (tool.first_day_of("2018-12-31", 12), tool.first_day_of("2010-01-29", 12), tool.first_day_of("2021-03-31", 3), tool.first_day_of("2021-02-28", 12)), ("2018-01-01", "2009-01-30", "2021-01-01", "2020-03-01"))
flow = lambda number, months, end: {**text(number, "millions", months), "period_end": end}
accrued = tool.text_row({"net_income": flow(-12.0, "12", "2010-01-29"), "revenue": flow(1.0, "12", "2010-01-29"), "total_assets": {**text(13.0, "millions"), "period_end": "2010-01-31"}})
unknown_months = tool.text_row({"net_income": flow(-12.0, "", "2010-01-29")})
two_ends = tool.text_row({"net_income": flow(-12.0, "12", "2010-01-29"), "revenue": flow(1.0, "12", "2011-01-28")})
check("T37", "report text: the year in which the flows were accrued is worked out from their one period end and their months (a year that ends in January 2010 was accrued in 2009); it is empty where the months are not recorded or the flows have two period ends",
      ((accrued["period_start_by_the_months"], accrued["year_of_accrual"]), (unknown_months["period_start_by_the_months"], unknown_months["year_of_accrual"]), (two_ends["period_start_by_the_months"], two_ends["year_of_accrual"])),
      (("2009-01-30", "2009"), ("", ""), ("", "")))
check("T38", "the short forms of a profit and an item, without a report, still give the measures (the tests T01 to T05 use them)", (ROW["C14_return_on_assets"], ROW["notes"]), ("0.100000", ""))

# added 2026-12-01 for the student's answer of 07:22 (decision record, entry 465): an item that the row's report lacks is read from another filing that states the same values, and counts as a value of the row's report
elsewhere = lambda value, report, note, start="", filed="2022-02-01": (value, "USD", "read", note, report, start, filed)
filled = tool.company_row(long_profit(20.0, "R1"), {"C02": long_item(200.0, "R1"), "C03": elsewhere(80.0, "R2", tool.FROM_ANOTHER_FILING[0]), "C04": long_item(30.0, "R1", "2020-01-01"),
                                                   "C07": elsewhere(12.0, "Q7", "tags of the family with a value: 2; " + tool.FROM_ANOTHER_FILING[1], "2020-01-01")})
check("T39", "a value that stage 6 read from another filing counts as a value of the row's report: C15 and C16 are built with an equity read from another annual report, C13 with a capital expenditure read from a filing of another form; the note lists the items and does not count two reports",
      (filled["C14_return_on_assets"], filled["C15_return_on_equity"], filled["C16_equity_against_total_assets"], filled["C13_free_cash_flow"], filled["notes"]),
      ("0.100000", "0.250000", "0.400000", "18.00", "read from another filing that states the same values as the row's report: C03, C07"))
check("T40", "the report and the date filed of a row are those of its own items, not of a value read from another filing, also where that filing was filed earlier",
      tool.row_source(long_profit(20.0, "R1", "2020-01-01", "2021-02-01"), {"C02": long_item(200.0, "R1", "", "2021-02-01"), "C03": elsewhere(80.0, "R0", tool.FROM_ANOTHER_FILING[0], "", "2020-12-01")}),
      {"period_start": "2020-01-01", "report": "R1", "date_filed": "2021-02-01"})
item_tool_spec = importlib.util.spec_from_file_location("find_item_values_for_the_test", TOOLS / "find_item_values.py")
item_tool = importlib.util.module_from_spec(item_tool_spec)
sys.modules["find_item_values_for_the_test"] = item_tool
item_tool_spec.loader.exec_module(item_tool)
check("T41", "the notes by which a value read from another filing is known: the two texts that stage 6 writes, and since 2026-12-01 (entry 484) the start of the note of a value placed from report text",
      tool.FROM_ANOTHER_FILING, (item_tool.FALLBACK_NOTE, item_tool.FALLBACK_NOTE_OTHER_FORM, tool.TEXT_PLACED_NOTE.split(" {tie}")[0]))
unmarked = tool.company_row(long_profit(20.0, "R1"), {"C02": long_item(200.0, "R1"), "C03": elsewhere(80.0, "R2", "another note")})

# added 2026-12-01 by Claude Opus 5.5 (decision record, entry 474): levels in U.S. dollars, and the flags of values that are calculated, not convertible or without a dollar value; made-up rates
RATES = {tool.EXCHANGE.END: {"CAD": {"2020-12": 1.25}, "USD": {}}, tool.EXCHANGE.AVERAGE: {"CAD": {f"2020-{month:02d}": 1.30 for month in range(1, 12)} | {"2020-12": 1.20}, "USD": {}}}
cad_item = lambda value, start="", method="read": (value, "CAD", method, "", "R1", start, "2021-02-01")
cad_profit = (26.0, "CAD", "1 read: net income", "R1", "2020-01-01", "2021-02-01")
cad_items = {"C02": cad_item(250.0), "C04": cad_item(39.0, "2020-01-01"), "C07": cad_item(13.0, "2020-01-01"), "H03": cad_item(100.0, "", "calculated: total assets less total equity of the row's report"),
             "C08 total: purchase obligations": cad_item(50.0, "2020-01-01"), "C10_issued": (1000.0, "shares", "read", "", "R1", "", "2021-02-01")}
cad_built = tool.company_row(cad_profit, cad_items)
dollars = tool.dollar_and_flag_columns(cad_profit, cad_items, "2020-12-31", RATES, ["C05: 7.00 EUR"], cad_built)
year_factor = (sum(days / 366 / 1.30 for days in (31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30)) + 31 / 366 / 1.20)
check("T43", "levels in U.S. dollars: a value at a date at the end-of-month rate (total assets, total liabilities, a total of commitments); a flow at the months' average rates weighted by days (profit, cash from operations); C13 from C13 at the rates of cash from operations; a share count gets no dollar column",
      (dollars["C02_total_assets_usd"], dollars["H03_total_liabilities_usd"], dollars["C08_purchase_obligations_total_usd"], dollars["C01_net_income_usd"], dollars["C04_cash_from_operations_usd"], dollars["C13_free_cash_flow_usd"], "C10_shares_issued_usd" in tool.DOLLAR_COLUMNS),
      ("200.00", "80.00", "40.00", tool.money(26.0 * year_factor), tool.money(39.0 * year_factor), tool.money(26.0 * year_factor), False))
check("T44", "the flags: the items calculated, the values that could not be converted (as stage 6 set them aside), the levels without a rate into U.S. dollars; a missing value stays an empty cell",
      (dollars["values_calculated"], dollars["values_not_convertible"], tool.dollar_and_flag_columns(cad_profit, cad_items, "2020-12-31", {tool.EXCHANGE.END: {"USD": {}}, tool.EXCHANGE.AVERAGE: {"USD": {}}})["levels_without_a_dollar_value"], dollars["C05_share_pay_usd"]),
      ("H03", "C05: 7.00 EUR", "C01 C02 C04 C07 C08 total: purchase obligations H03", ""))
check("T45", "a value in U.S. dollars is written as it stands, and a profit calculated by stage 4 is flagged", (tool.dollar_and_flag_columns((5.0, "USD", "7 calculated: income before tax minus income tax", "R1", "2020-01-01", "2021-02-01"), {"C02": (9.0, "USD", "read", "", "R1", "", "2021-02-01")}, "2020-12-31", RATES)[key] for key in ("C01_net_income_usd", "C02_total_assets_usd", "values_calculated")),
      None)
results[-1] = ("T45", results[-1][1], tuple(results[-1][2]), ("5.00", "9.00", "C01"))
text_liabilities = tool.text_row({"total_assets": text(13.0, "millions"), "equity": text(5.0, "millions")})
check("T46", "report text: total liabilities calculated as total assets less equity where both have a known scale, else empty", (text_liabilities["H03_total_liabilities_calculated_as_total_assets_less_equity"],
      tool.text_row({"total_assets": text(13.0, "")})["H03_total_liabilities_calculated_as_total_assets_less_equity"]), ("8000000.00", ""))
check("T42", "a value from another report without the note of stage 6 is not taken as a value of the row's report: no measure is built with it (the rule of T32 stands)",
      (unmarked["C15_return_on_equity"], unmarked["C16_equity_against_total_assets"], unmarked["notes"]), ("", "", "the items were read from 2 annual reports"))
SOURCES_ITEMS = {"C02": (9.0, "USD", "read", "", "R2", "", "2022-02-01"), "C03": (4.0, "USD", "read", "", "R2", "", "2022-02-01"), "C17": (1.0, "USD", "read", "read from another filing", "R3", "", "2021-06-01")}
check("T47", "sources (added 2026-12-01): every report of a row whose values name more than one report, the earliest filed first, with the ids of its values; empty where all name one report",
      (tool.reports_of_the_values((5.0, "USD", "read", "R1", "2020-01-01", "2021-02-01"), SOURCES_ITEMS), tool.reports_of_the_values((5.0, "USD", "read", "R2", "2020-01-01", "2022-02-01"), {key: SOURCES_ITEMS[key] for key in ("C02", "C03")}),
       tool.reports_of_the_values(None, {"C02": SOURCES_ITEMS["C02"]})),
      ("R1 (filed 2021-02-01): C01; R3 (filed 2021-06-01): C17; R2 (filed 2022-02-01): C02, C03", "", ""))
check("T48", "sources (added 2026-12-01): the column stands last in the company table", tool.COMPANY_COLUMNS[-1], "reports_of_the_values")
RUN = [{"company_number": "7", "item": "total_assets", "number": 1500.0, "scale": "thousands", "year": "2010", "value_in_units": 1.5e6}, {"company_number": "7", "item": "total_assets", "number": 1400.0, "scale": "thousands", "year": "2009", "value_in_units": 1.4e6},
       {"company_number": "8", "item": "total_assets", "number": 90.0, "scale": "", "year": "2012", "value_in_units": None}, {"company_number": "9", "item": "total_assets", "number": 47578627.0, "scale": "units", "year": "2016", "value_in_units": 47578627.0},
       {"company_number": "10", "item": "total_assets", "number": 300.0, "scale": "millions", "year": "2011", "value_in_units": 3e8}]
NEAR = tool.NEAR_THE_BALANCE_SHEET
CHOSEN = [{"cik": "7", "item": "total_assets", "number_as_printed": "1500", "scale": "not stated", "currency_note": "", "how_chosen": NEAR}, {"cik": "7", "item": "total_liabilities", "number_as_printed": "900", "scale": "not stated", "currency_note": "", "how_chosen": NEAR},
          {"cik": "7", "item": "current_liabilities", "number_as_printed": "400", "scale": "thousands", "currency_note": "", "how_chosen": "first row under the fitting heading"},
          {"cik": "8", "item": "total_assets", "number_as_printed": "95", "scale": "not stated", "currency_note": "", "how_chosen": NEAR}, {"cik": "8", "item": "total_liabilities", "number_as_printed": "50", "scale": "not stated", "currency_note": "", "how_chosen": NEAR},
          {"cik": "9", "item": "total_assets", "number_as_printed": "47579", "scale": "thousands", "currency_note": "", "how_chosen": NEAR}, {"cik": "9", "item": "total_liabilities", "number_as_printed": "20000", "scale": "thousands", "currency_note": "", "how_chosen": NEAR},
          {"cik": "10", "item": "total_assets", "number_as_printed": "300", "scale": "not stated", "currency_note": "", "how_chosen": NEAR}, {"cik": "10", "item": "current_liabilities", "number_as_printed": "120000000", "scale": "not stated", "currency_note": "", "how_chosen": "first row under the fitting heading"}]
PLACED, PLACED_COUNTS, _PLACED_DASHES = tool.values_read_again(CHOSEN, {"7": "0000000007-11-000001"}, RUN)
check("T49", "liabilities read again (added 2026-12-01): they join the year whose total assets were printed as the same number, or have the same value in units within rounding where both scales are known; a row without words on the scale takes the scale of the total assets only inside the same balance sheet that balances, else it stands as printed without a level (changed later that day); a company whose total assets match no year gets nothing",
      ([(row["company_number"], row["item"], row["year"], row["scale"], row["value_in_units"], row["report"]) for row in PLACED], PLACED_COUNTS.get("companies placed"), PLACED_COUNTS.get("companies placed by the same value in units, rounded differently"),
       PLACED_COUNTS.get("companies whose total assets read again match no year of the text run: not placed"), PLACED_COUNTS.get("values placed | without a known scale (printed number only)")),
      ([("10", "current_liabilities", "2011", "not stated", None, ""), ("7", "total_liabilities", "2010", "thousands", 900000.0, "0000000007-11-000001"), ("7", "current_liabilities", "2010", "thousands", 400000.0, "0000000007-11-000001"),
        ("9", "total_liabilities", "2016", "thousands", 20000000.0, "")], 3, 1, 1, 1))
LIABILITY_ROW = tool.text_row({"total_assets": text(1500.0, "thousands"), "equity": text(600.0, "thousands"), "total_liabilities": {**text(880.0, "thousands"), "report": "R9"}, "current_liabilities": {**text(400.0, "thousands"), "report": "R9"}})
check("T50", "report text (added 2026-12-01): liabilities as read; non-current liabilities calculated as total less current where none was read; the report named; a difference from total assets less equity noted; missing lists only what has no value",
      tuple(LIABILITY_ROW[column] for column in ("H03_total_liabilities_as_read", "C17_current_liabilities_as_read", "C18_noncurrent_liabilities_as_read", "C18_noncurrent_liabilities_calculated_as_total_less_current", "report_read_again", "H03_total_liabilities_calculated_as_total_assets_less_equity", "missing", "notes")),
      ("880000.00", "400000.00", "", "480000.00", "R9", "900000.00", "C01 C04 C07 C11 C12", "total liabilities as read differ from total assets less equity by more than 0.5 percent (a non-controlling interest or temporary equity, or a misread)"))
check("T51", "report text (added 2026-12-01): without liabilities read again, missing lists C17 and C18, and H03 only where total assets less equity cannot be calculated either",
      (tool.text_row({"total_assets": text(13.0, "millions"), "equity": text(5.0, "millions")})["missing"], tool.text_row({"total_assets": text(13.0, "")})["missing"]), ("C01 C04 C07 C11 C12 C17 C18", "C01 C03 C04 C07 C11 C12 H03 C17 C18"))

# ---- entry 479 (2026-12-01, Claude Opus 5.5): the current section of the row's report (option B), the approximated split (option F), scales from other rows of the same report
SECTIONS = {("1", "R1"): "no current section tagged", ("1", "R2"): "current liabilities tagged"}
check("T52", "the current section of the row's report; else that of the report of the row's total assets; else empty",
      (tool.section_of_the_row("1", "R1", {}, SECTIONS), tool.section_of_the_row("1", "R9", {"C02": (1.0, "USD", "read", "", "R2", "", "2021-01-01")}, SECTIONS), tool.section_of_the_row("1", "R9", {}, SECTIONS)),
      ("no current section tagged", "current liabilities tagged", ""))
SPLIT = tool.company_row((5.0, "USD", "1 read: net income"), {**ITEMS, "H03": item(100.0), "B04": item(70.0, method="approximated: x"), "B05": item(30.0, method="approximated: y")})
check("T53", "the approximated split stands in two columns of its own, with columns in dollars, and is not counted as current or non-current liabilities",
      (SPLIT["B04_liabilities_due_on_demand_or_within_a_year_approximated"], SPLIT["B05_liabilities_due_after_a_year_approximated_as_total_less_b04"], SPLIT["C17_current_liabilities"], "B04_liabilities_due_on_demand_or_within_a_year_approximated_usd" in tool.DOLLAR_COLUMNS, "C17" in SPLIT["missing"]),
      ("70.00", "30.00", "", True, True))


def printed(item_name: str, number: float, scale: str = "not stated", row=None, row_text: str = "", source: str = "accepted by the two program readers", year: str = "2010") -> dict:
    return {"company_number": "7", "item": item_name, "source": source, "number": number, "scale": scale, "value_in_units": number * tool.SCALES[scale] if scale in tool.SCALES else None, "year": year, "note": "", "row": row, "row_text": row_text,
            "currency": "", "months": "", "period_end": ""}


CANDIDATES = [{"cik": "7", "item": "total_assets", "document": "10-K", "position": "10", "heading": "BS", "scale": "thousands", "row": "Total assets 500"},
              {"cik": "7", "item": "equity", "document": "10-K", "position": "40", "heading": "BS", "scale": "not stated", "row": "Total equity 200"},
              {"cik": "7", "item": "current_liabilities", "document": "10-K", "position": "30", "heading": "BS", "scale": "not stated", "row": "Total current liabilities 120"},
              {"cik": "7", "item": "net_income", "document": "10-K", "position": "400", "heading": "IS", "scale": "not stated", "row": "Net income 50"}]
scaled, scale_counts = tool.scales_from_other_rows([printed("total_assets", 500.0, row=11), printed("equity", 200.0, row=41), printed("current_liabilities", 120.0, row_text="Total current liabilities 120", source="read again on 2026-12-01 by read_values_from_report_text.py (report R)"),
                                                    printed("net_income", 50.0, row=401)], CANDIDATES, [{"company_number": "7", "row": 900, "item": "cash_from_operations", "scale": "units"}])
check("T54", "scales from other rows: E1 the same row read with a scale today; E2 a row of the same statement within the span (also for a value read again, found by its row's text); none from a row of another statement",
      [(row["item"], row["scale"], row["value_in_units"], row.get("scale_from_another_row", False)) for row in scaled],
      [("total_assets", "thousands", 500000.0, True), ("equity", "thousands", 200000.0, True), ("current_liabilities", "thousands", 120000.0, True), ("net_income", "not stated", None, False)])
two_scales, _counts = tool.scales_from_other_rows([printed("equity", 200.0, row=41)], CANDIDATES[1:] + [{**CANDIDATES[0], "position": "20"}, {**CANDIDATES[0], "position": "60", "scale": "millions"}], [])
agent_scaled, _counts = tool.scales_from_other_rows([printed("net_income", 50.0, row=401)], CANDIDATES, [{"company_number": "7", "row": 450, "item": "revenue", "scale": "units"}])
check("T55", "E2: two rows of the same statement with different scales give none; an agent's row of the same kind of statement within the span gives its scale",
      (two_scales[0]["scale"], agent_scaled[0]["scale"], agent_scaled[0]["note"]), ("not stated", "units", "the scale (units) is that of another row of the same statement as read by an agent (E2); the row itself states none (added 2026-12-01, entry 479)"))
balanced, _counts = tool.scales_from_other_rows([printed("total_assets", 500.0, "thousands", year="2011"), printed("equity", 200.0, "thousands", year="2011"), printed("total_liabilities", 300.0, year="2011"),
                                                 printed("total_liabilities", 301.0, year="2012"), printed("total_assets", 500.0, "thousands", year="2012"), printed("equity", 190.0, "thousands", year="2012")], [], [])
check("T56", "E4: total liabilities plus equity equal total assets in printed numbers (to 2 printed units), with the other scales known: the scale follows; a sum off by more gives none; text_row lists the level",
      ([row["scale"] for row in balanced if row["item"] == "total_liabilities"], tool.text_row({row["item"]: row for row in balanced if row["year"] == "2011"})["levels_with_the_scale_of_another_row"]),
      (["thousands", "not stated"], "H03"))

from_another_row = lambda number, scale: {**text(number, scale), "scale_from_another_row": True, "scale_stated": "not stated"}
mixed = tool.text_row({"net_income": from_another_row(5.0, "units"), "total_assets": text(50.0, "not stated"), "equity": text(20.0, "thousands")})
both = tool.text_row({"net_income": from_another_row(5.0, "units"), "total_assets": from_another_row(50.0, "thousands")})
check("T57", "a scale from another row does not count as the row's own: paired with a value without a scale, a ratio is still built from the printed numbers, with a note; two values with scales give the ratio in units; a scale of its own beside none gives no ratio (fixed 2026-12-01, entry 480)",
      (mixed["C14_return_on_assets"], mixed["C16_equity_against_total_assets"], "built from the printed numbers, assuming that both stand in one scale: C14" in mixed["notes"], both["C14_return_on_assets"]),
      ("0.100000", "", True, f"{5.0 / 50000.0:.6f}"))

TABLE_OF_SCALES = [{"company_number": "7", "item": "total_assets", "year": "2010", "number_as_printed": "500", "scale_found": "units", "evidence": "C"},
                   {"company_number": "7", "item": "equity", "year": "2010", "number_as_printed": "200", "scale_found": "", "evidence": ""}]
from_texts, text_counts = tool.scales_from_the_texts([printed("total_assets", 500.0), printed("equity", 200.0), printed("net_income", 5.0, "thousands")], TABLE_OF_SCALES)
check("T58", "scales from the table of the texts (2026-12-01, entry 484): a value without its own scale takes the scale found; a row without a scale found gives none; a value with its own scale is left as it is",
      [(row["item"], row["scale"], row["value_in_units"], row.get("scale_from_another_row", False)) for row in from_texts],
      [("total_assets", "units", 500.0, True), ("equity", "not stated", None, False), ("net_income", "thousands", 5000.0, False)])
taken = lambda scale: {**printed("equity", 200.0, scale, year="2013"), "scale_from_another_row": True, "scale_stated": "not stated"}
conflict, _counts = tool.scales_from_other_rows([printed("total_assets", 500.0, year="2013"), taken("units"), printed("total_liabilities", 300.0, "thousands", year="2013")], [], [])
agreeing, _counts = tool.scales_from_other_rows([printed("total_assets", 500.0, year="2013"), taken("thousands"), printed("total_liabilities", 300.0, "thousands", year="2013")], [], [])
only_taken, _counts = tool.scales_from_other_rows([printed("total_assets", 500.0, year="2013"), taken("thousands"), printed("total_liabilities", 300.0, year="2013")], [], [])
check("T59", "E4 decides by the own scales of the other numbers of the sum; a scale taken from the texts for one of them that differs gives none; taken scales alone give none (2026-12-01, entry 484)",
      [row["scale"] for rows in (conflict, agreeing, only_taken) for row in rows if row["item"] == "total_assets"], ["not stated", "thousands", "not stated"])

# ---- values read from report text for rows of the company table (2026-12-01, entry 484)
chosen_row = lambda number, scale="not stated", how=tool.NEAR_THE_BALANCE_SHEET, year="2009": {"number_as_printed": number, "scale": scale, "how_chosen": how, "year_of_the_column": year}
G_CHOSEN = {"net_income": chosen_row("120", year="2009"), "total_assets": chosen_row("1500"), "equity": chosen_row("600"), "total_liabilities": chosen_row("900"), "current_liabilities": chosen_row("400")}
PROFIT_G = (120000.0, "USD", "1 read: net income", "R2", "2009-01-01", "2011-03-01")
placed_g, verdict_g = tool.values_for_the_row("net income", G_CHOSEN, {}, PROFIT_G, "2009-12-31", "R0", "2010-03-01", "folder")
check("T60", "a first year tied by net income (120 printed, 120,000 in the row: thousands): total assets, equity, total and current liabilities placed in thousands, the non-current part worked out; each names the report read",
      ({column: value[0] for column, value in placed_g.items()}, verdict_g, placed_g["C02"][4], tool.from_another_filing(placed_g["C02"])),
      ({"C02": 1500000.0, "C03": 600000.0, "H03": 900000.0, "C17": 400000.0, "C18": 500000.0}, "placed: C02 C03 C17 C18 H03", "R0", True))
check("T61", "no placement: net income of another year's column, a net income that ties to no scale, a balance sheet that does not balance",
      (tool.values_for_the_row("net income", {**G_CHOSEN, "net_income": chosen_row("120", year="2007")}, {}, PROFIT_G, "2009-12-31", "R0", "", "f")[1],
       tool.values_for_the_row("net income", {**G_CHOSEN, "net_income": chosen_row("121")}, {}, PROFIT_G, "2009-12-31", "R0", "", "f")[1],
       tool.values_for_the_row("net income", {**G_CHOSEN, "total_assets": chosen_row("1500", how="first row anywhere")}, {}, PROFIT_G, "2009-12-31", "R0", "", "f")[1]),
      ("the column read is of another year", "not tied by net income", "tied by net income, but no balance sheet that balances"))
ROW_C = {"C02": (1500000.0, "USD", "read: total assets", "", "R5", "", "2011-03-01"), "H03": (900000.0, "USD", "read: total liabilities", "", "R5", "", "2011-03-01")}
placed_c, verdict_c = tool.values_for_the_row("total assets", {"total_assets": chosen_row("1,500"), "current_liabilities": chosen_row("400", "thousands")}, ROW_C, None, "2010-12-31", "R5", "2011-03-01", "f")
check("T62", "a row tied by its total assets: only the empty cells are filled (current liabilities, and non-current worked out from the row's own total); a row's own values stay",
      ({column: value[0] for column, value in placed_c.items()}, verdict_c), ({"C17": 400000.0, "C18": 500000.0}, "placed: C17 C18"))
check("T63", "the tie gives one scale only; a printed row that states another scale than the one that ties gives none",
      (tool.tie_scale(1500.0, "not stated", 1500000.0), tool.tie_scale(1500.0, "millions", 1500000.0), tool.tie_scale(1500.0, "", 1500.4), tool.tie_scale(1500.0, "", 2000.0)),
      ("thousands", None, "units", None))

# ---- the column of the row's own year (2026-12-01 at 21:10, entry 491; the student's answer of entry 490)
with_columns = lambda number, numbers, years, how=tool.NEAR_THE_BALANCE_SHEET, dropped="", scale="not stated": {**chosen_row(number, scale, how, years.split()[0]), "numbers": numbers, "years": years,
                                                                                                                   "first_number_dropped_as_a_reference_to_a_note": dropped}
ROW_2010 = {"C02": (1400000.0, "USD", "read: total assets", "", "R6", "", "2012-03-01"), "H03": (900000.0, "USD", "read: total liabilities", "", "R6", "", "2012-03-01")}
OWN = {"total_assets": with_columns("1500", "1500 1400", "2011 2010"), "total_liabilities_and_equity": with_columns("1500", "1500 1400", "2011 2010"), "current_liabilities": with_columns("450", "450 400", "2011 2010")}
placed_own, verdict_own = tool.values_for_the_row("total assets", OWN, ROW_2010, None, "2010-12-31", "R6", "2012-03-01", "f")
check("T64", "a report of the next year: its latest column (2011) does not tie the row of 2010, the column of 2010 does (1,400 thousands); current liabilities from that column, non-current worked out; the method names the column",
      ({column: value[0] for column, value in placed_own.items()}, verdict_own, placed_own["C17"][2]),
      ({"C17": 400000.0, "C18": 500000.0}, "placed by the column of the row's own year: C17 C18", "read from the report's text: current liabilities, the column of 2010"))
check("T65", "no placement by the column of the row's own year: the balance sheet does not balance in that column; a fiscal year ending in January to March (its year is not certain); no column of the row's year",
      (tool.values_for_the_row("total assets", {**OWN, "total_liabilities_and_equity": with_columns("1500", "1500 1390", "2011 2010")}, ROW_2010, None, "2010-12-31", "R6", "", "f")[1],
       tool.values_for_the_row("total assets", OWN, ROW_2010, None, "2011-01-31", "R6", "", "f")[1],
       tool.values_for_the_row("total assets", {**OWN, "total_assets": with_columns("1500", "1500 1400", "2011 2009")}, ROW_2010, None, "2010-12-31", "R6", "", "f")[1]),
      ("tied by total assets in the column of the row's own year, but the balance sheet does not balance in that column", "not tied by total assets", "not tied by total assets"))
G_OWN = {"net_income": with_columns("130", "130 120", "2010 2009"), "total_assets": with_columns("1600", "1600 1500", "2010 2009"), "total_liabilities_and_equity": with_columns("1600", "1600 1500", "2010 2009"),
         "equity": with_columns("650", "650 600", "2010 2009"), "current_liabilities": with_columns("410", "410", "2010")}
placed_g_own, verdict_g_own = tool.values_for_the_row("net income", G_OWN, {}, PROFIT_G, "2009-12-31", "R0", "2011-03-01", "folder")
check("T66", "a first year tied by net income in the column of its own year (2009), the latest column (2010) being of another year: values from the 2009 column; a value whose row has no 2009 column is not placed",
      ({column: value[0] for column, value in placed_g_own.items()}, verdict_g_own), ({"C02": 1500000.0, "C03": 600000.0, "H03": 900000.0}, "placed by the column of the row's own year: C02 C03 H03"))
check("T67", "the columns of a chosen row: a reference to a note that choose dropped is dropped again; fewer numbers than years or a year twice give none; the own year of a row is certain only for ends in April to December",
      (tool.columns_of(with_columns("1500", "5 1500 1400", "2011 2010", dropped="yes")), tool.columns_of(with_columns("1500", "1500", "2011 2010")), tool.columns_of(with_columns("1500", "1500 1400", "2011 2011")),
       tool.own_year_of_the_row("2010-12-31"), tool.own_year_of_the_row("2010-04-30"), tool.own_year_of_the_row("2011-03-31")),
      ({"2011": "1500", "2010": "1400"}, {}, {}, "2010", "2010", ""))
# T68 (added 2026-12-01 by Claude Opus 5.5, entry 493): C19 from the lines of the balance sheet is placed only beside the row's own report, in the long form of an item, and comes out as its column and C19_how's kind.
LINES_ROW = {"company_number": "5", "fiscal_year_end": "2012-12-31", "report": "R1", "date_filed": "2013-03-01", "currency": "USD", "kind": "all liability lines marked current: total liabilities", "value": "250.00", "note": "total liabilities 250.00"}
placed_items, placed_outcome = tool.with_lines_value({"C02": (1000.0, "USD", "read", "", "R1", "", "2013-03-01")}, LINES_ROW, "R1")
check("T68", "C19 placed beside the row's own report (its column filled); not placed beside another report; a row of the table without a kind or value places nothing",
      (placed_outcome, placed_items["C19"], tool.company_row(None, placed_items)["C19_current_liabilities_from_the_lines_of_the_balance_sheet"],
       tool.with_lines_value({"C02": (1.0, "USD", "read", "", "R2", "", "")}, LINES_ROW, "R2")[1], tool.with_lines_value({}, {**LINES_ROW, "kind": "", "value": ""}, "R1")),
      ("placed | all liability lines marked current: total liabilities", (250.0, "USD", "all liability lines marked current: total liabilities", "total liabilities 250.00", "R1", "", "2013-03-01"), "250.00",
       "not placed: the row names another report", ({}, "")))

# ---- a dash in a column of a statement (added 2026-12-02 by Claude Fable 5.2 at the student's order, decision record, entry 564): a zero read from a dash is a value only where a sum confirms it
FIRST = "first number; it is the column of the latest year"
kept = lambda number, numbers, row, how=FIRST, years="2010 2009", dropped="": {**chosen_row(number), "numbers": numbers, "years": years, "row": row, "how_the_column_was_picked": how, "first_number_dropped_as_a_reference_to_a_note": dropped}
check("T69", "the place of the number taken from a chosen row: the first number, number 2, both after a dropped reference to a note, the column of a year, and none where the row does not say",
      (tool.place_of_the_number(kept("5", "5 6", "")), tool.place_of_the_number(kept("6", "5 6", "", how="number 2; the column of the latest year")), tool.place_of_the_number(kept("5", "3 5 6", "", dropped="yes")),
       tool.place_of_the_number(kept("6", "3 5 6", "", how="number 2; the column of the latest year", dropped="yes")), tool.place_of_the_number(kept("5", "5 6", ""), "2009"), tool.place_of_the_number(kept("5", "5 6", ""), "2008"),
       tool.place_of_the_number({"numbers": "5"})), (0, 1, 1, 2, 1, None, None))
NIL_ROW = kept("0", "0 28521", "Total non-current liabilities - 28,521")
check("T70", "how a number is printed, read again from the kept text of its row: a dash that stands alone (also a long dash), digits, a zero written with a digit; not known for a row without kept text, a place beyond the numbers, a kept text that does not give the stored numbers again, and no place",
      (tool.how_the_number_is_printed("noncurrent_liabilities", NIL_ROW, 0), tool.how_the_number_is_printed("noncurrent_liabilities", NIL_ROW, 1),
       tool.how_the_number_is_printed("current_liabilities", kept("0", "400 0", "Total current liabilities 400 \u2014"), 1), tool.how_the_number_is_printed("current_liabilities", kept("0", "0 5", "Total current liabilities 0 5"), 0),
       tool.how_the_number_is_printed("total_liabilities", chosen_row("0"), 0), tool.how_the_number_is_printed("noncurrent_liabilities", NIL_ROW, 2),
       tool.how_the_number_is_printed("total_liabilities", kept("900", "0 900", "Total liabilities - 9"), 1), tool.how_the_number_is_printed("noncurrent_liabilities", NIL_ROW, None)),
      (tool.PRINTED_AS_A_DASH, tool.PRINTED_WITH_DIGITS, tool.PRINTED_AS_A_DASH, tool.PRINTED_WITH_DIGITS, tool.PRINTING_NOT_KNOWN, tool.PRINTING_NOT_KNOWN, tool.PRINTING_NOT_KNOWN, tool.PRINTING_NOT_KNOWN))
first_parts = lambda verdicts: {column: verdict for column, (verdict, _sum) in sorted(verdicts.items())}
OK, NOT_ZERO, NO_SUM = tool.DASH_CONFIRMED, tool.DASH_NOT_ZERO, tool.DASH_NOT_TESTED
check("T71", "a dash confirmed by a sum: total liabilities where total assets equal equity, and then its part; non-current liabilities where total liabilities equal the current ones; total assets where liabilities and a deficit cancel; a confirmed dash serves the next sum",
      (first_parts(tool.dash_verdicts({"H03", "C17"}, {"C02": 1365.0, "C03": 1365.0}, 0.5)), first_parts(tool.dash_verdicts({"C18"}, {"H03": 97.0, "C17": 97.0}, 0.5)),
       first_parts(tool.dash_verdicts({"C02"}, {"H03": 2675.0, "C03": -2675.0}, 0.5)), first_parts(tool.dash_verdicts({"C17"}, {"C02": 18894.0, "C03": 18894.0}, 0.5)),
       tool.dash_verdicts({"C18"}, {"H03": 97.0, "C17": 97.0}, 0.5)["C18"][1]),
      ({"C17": OK, "H03": OK}, {"C18": OK}, {"C02": OK}, {"C17": OK}, "total liabilities 97 less current liabilities 97 gives 0"))
check("T72", "a dash that a sum refutes: total assets beside an equity above zero, total liabilities where total assets less equity are not zero (their part is then tested with the worked total), total liabilities beside a known part above zero; half a printed unit is the tolerance",
      (first_parts(tool.dash_verdicts({"C02"}, {"C03": 303134.0}, 0.5)), first_parts(tool.dash_verdicts({"H03", "C17"}, {"C02": 1500.0, "C03": 1000.0, "C18": 500.0}, 0.5)),
       first_parts(tool.dash_verdicts({"H03"}, {"C17": 40.0}, 0.5)), first_parts(tool.dash_verdicts({"C03"}, {"C02": 10.4, "H03": 10.0}, 0.5)), first_parts(tool.dash_verdicts({"C03"}, {"C02": 10.6, "H03": 10.0}, 0.5))),
      ({"C02": NOT_ZERO}, {"C17": OK, "H03": NOT_ZERO}, {"H03": NOT_ZERO}, {"C03": OK}, {"C03": NOT_ZERO}))
check("T73", "a dash that no sum can test: current liabilities beside total liabilities above zero and no non-current ones; two parts both read from a dash beside a total above zero; a balance sheet of dashes only; total assets beside a deficit alone",
      (first_parts(tool.dash_verdicts({"C17"}, {"C02": 135200.0, "C03": 54400.0, "H03": 80800.0}, 0.5)), first_parts(tool.dash_verdicts({"C17", "C18"}, {"H03": 80.0}, 0.5)),
       first_parts(tool.dash_verdicts({"C02", "C03", "C17"}, {}, 0.5)), first_parts(tool.dash_verdicts({"C02"}, {"C03": -5.0}, 0.5))),
      ({"C17": NO_SUM}, {"C17": NO_SUM, "C18": NO_SUM}, {"C02": NO_SUM, "C03": NO_SUM, "C17": NO_SUM}, {"C02": NO_SUM}))
TIED = {"total_assets": kept("1,500", "1500 1400", "Total assets 1,500 1,400")}
row_of = lambda **values: {column: (value, "USD", "read", "", "R7", "", "2011-03-01") for column, value in values.items()}
dash_cl = kept("0", "0 0", "Total current liabilities - -")
placed_nil, verdict_nil, dashes_nil = tool.values_and_dashes_for_the_row("total assets", {**TIED, "current_liabilities": dash_cl}, row_of(C02=1500000.0, C03=1500000.0, H03=0.0), None, "2010-12-31", "R7", "2011-03-01", "f")
placed_open, verdict_open, dashes_open = tool.values_and_dashes_for_the_row("total assets", {**TIED, "current_liabilities": dash_cl}, row_of(C02=1500000.0, H03=900000.0), None, "2010-12-31", "R7", "2011-03-01", "f")
placed_digit, verdict_digit, dashes_digit = tool.values_and_dashes_for_the_row("total assets", {**TIED, "current_liabilities": kept("0", "0 0", "Total current liabilities 0 0")}, row_of(C02=1500000.0, H03=900000.0), None, "2010-12-31", "R7", "2011-03-01", "f")
check("T74", "the company table: a dash for current liabilities is placed as zero where the row's total liabilities are zero (and the non-current part is worked out); beside total liabilities above zero it is not placed and nothing is worked out from it; a zero written with a digit is placed as before",
      (({column: value[0] for column, value in placed_nil.items()}, verdict_nil, [(dash["column"], dash["verdict"]) for dash in dashes_nil], "taken as zero because a sum confirms it" in placed_nil["C17"][3]),
       (placed_open, verdict_open, [(dash["column"], dash["how_the_number_is_printed"], dash["verdict"], dash["row_as_kept"]) for dash in dashes_open]),
       ({column: value[0] for column, value in placed_digit.items()}, verdict_digit, dashes_digit)),
      (({"C17": 0.0, "C18": 0.0}, "placed: C17 C18", [("C17", OK)], True),
       ({}, "tied by total assets, nothing placed, only a dash that no sum confirms", [("C17", tool.PRINTED_AS_A_DASH, NO_SUM, "Total current liabilities - -")]),
       ({"C17": 0.0, "C18": 900000.0}, "placed: C17 C18", [])))
SHELL_2009 = {"net_income": kept("120", "120 90", "Net income 120 90"), "total_assets": kept("0", "0 0", "Total assets $ - $ -"), "total_liabilities_and_equity": kept("0", "0 0", "Total liabilities and stockholders' deficit $ - $ -"),
              "equity": kept("-2675", "-2675 0", "Total stockholders' deficit (2,675 ) -"), "total_liabilities": kept("2675", "2675 0", "Total liabilities 2,675 -")}   # the made-up reader names 2009 as the year of the column read, although the headings say 2010 first
SHELL = {item: {**found, "year_of_the_column": "2010"} for item, found in SHELL_2009.items()}
placed_shell_own = tool.values_and_dashes_for_the_row("net income", SHELL_2009, {}, (120.0, "USD", "1 read: net income", "R2", "2010-01-01", "2011-03-01"), "2010-12-31", "R8", "2011-03-01", "f")
placed_shell, verdict_shell, dashes_shell = tool.values_and_dashes_for_the_row("net income", SHELL, {}, (120.0, "USD", "1 read: net income", "R2", "2010-01-01", "2011-03-01"), "2010-12-31", "R8", "2011-03-01", "f")
PLAN = {**SHELL, "equity": kept("0", "0 35", "Total stockholders' equity - 35"), "total_liabilities": kept("0", "0 0", "Total liabilities - -")}
placed_plan, verdict_plan, dashes_plan = tool.values_and_dashes_for_the_row("net income", PLAN, {"C03": (303134.0, "USD", "read", "", "R2", "", "2011-03-01")}, (120.0, "USD", "1 read: net income", "R2", "2010-01-01", "2011-03-01"), "2010-12-31", "R8", "2011-03-01", "f")
check("T75", "the company table, a first year tied by net income: total assets printed as a dash are placed as zero where the liabilities and the deficit printed with digits cancel, also in the column of the row's own year; beside the row's own equity above zero they are not placed, and total liabilities printed as a dash have then no sum to test them",
      (({column: value[0] for column, value in placed_shell.items()}, verdict_shell, [(dash["column"], dash["verdict"]) for dash in dashes_shell]),
       ({column: value[0] for column, value in placed_plan.items()}, verdict_plan, sorted((dash["column"], dash["verdict"]) for dash in dashes_plan)),
       ({column: value[0] for column, value in placed_shell_own[0].items()}, placed_shell_own[1], [(dash["column"], dash["verdict"], dash["year_of_the_column_read"]) for dash in placed_shell_own[2]])),
      (({"C02": 0.0, "C03": -2675.0, "H03": 2675.0}, "placed: C02 C03 H03", [("C02", OK)]),
       ({}, "tied by net income, nothing placed, only a dash that no sum confirms", [("C02", NOT_ZERO), ("H03", NO_SUM)]),
       ({"C02": 0.0, "C03": -2675.0, "H03": 2675.0}, "placed by the column of the row's own year: C02 C03 H03", [("C02", OK, "2010")])))
RUN_DASH = [{"company_number": "21", "item": "total_assets", "number": 1500.0, "scale": "not stated", "year": "2012", "value_in_units": None}, {"company_number": "22", "item": "total_assets", "number": 700.0, "scale": "not stated", "year": "2012", "value_in_units": None}]
again = lambda cik, item, number, numbers, row: {"cik": cik, "item": item, "scale": "not stated", "currency_note": "", **kept(number, numbers, row)}
CHOSEN_DASH = [again("21", "total_assets", "1500", "1500 1400", "Total assets 1,500 1,400"), again("21", "equity", "1500", "1500 500", "Total stockholders' equity 1,500 500"), again("21", "total_liabilities", "0", "0 900", "Total liabilities - 900"),
               again("21", "current_liabilities", "0", "0 400", "Total current liabilities \u2014 400"), again("22", "total_assets", "700", "700 600", "Total assets 700 600"), again("22", "total_liabilities", "0", "0 300", "Total liabilities - 300")]
PLACED_DASH, COUNTS_DASH, DASHES_DASH = tool.values_read_again(CHOSEN_DASH, {"21": "R21", "22": "R22"}, RUN_DASH)
check("T76", "the liabilities read again for the table from report text: a dash for total liabilities and for their current part is placed as zero where total assets equal equity in the same balance sheet; without an equity read there is no sum, the value is not placed, and the count says so",
      ([(row["company_number"], row["item"], row["number"], "taken as zero because a sum confirms it" in row["note"]) for row in PLACED_DASH], COUNTS_DASH.get("values read from a dash that no sum confirms: not placed (entry 564)"),
       [(dash["company_number"], dash["item"], dash["verdict"]) for dash in DASHES_DASH]),
      ([("21", "total_liabilities", 0.0, True), ("21", "current_liabilities", 0.0, True)], 1, [("21", "total_liabilities", OK), ("21", "current_liabilities", OK), ("22", "total_liabilities", NO_SUM)]))

# ---- the zeros of the text run that a report prints as a dash, and the helper file of dashes not resolved (added 2026-12-02 by Claude Fable 5.2; decision record, entries 567 and 568)
check("T77", "how the row of a report prints a zero of the text run: only dashes; only digits; a wording that the reader's pattern does not fit; both a dash and a digit, no zero at all, and no row give 'not known'",
      (tool.how_a_zero_of_the_text_run_is_printed("revenue", "Net Sales $ - $ -"), tool.how_a_zero_of_the_text_run_is_printed("total_assets", "Total assets $ 0 $ 833"),
       tool.how_a_zero_of_the_text_run_is_printed("revenue", "Wagering revenue, net of payouts $ \u2013 $ \u2013"), tool.how_a_zero_of_the_text_run_is_printed("equity", "Total stockholders' equity - 0"),
       tool.how_a_zero_of_the_text_run_is_printed("revenue", "Revenues 100 200"), tool.how_a_zero_of_the_text_run_is_printed("revenue", None)),
      (tool.PRINTED_AS_A_DASH, tool.PRINTED_WITH_DIGITS, tool.PRINTED_AS_A_DASH, tool.PRINTING_NOT_KNOWN, tool.PRINTING_NOT_KNOWN, tool.PRINTING_NOT_KNOWN))
check("T78", "the closing line and physical assets in the sums: total assets printed as a dash beside a closing line of 0 and of 833; a closing line printed as a dash beside total assets; physical assets beside total assets of zero and above zero; a closing line that stands in for total assets in the sum of the liabilities",
      (first_parts(tool.dash_verdicts({"C02"}, {"LE": 0.0}, 0.5)), first_parts(tool.dash_verdicts({"C02"}, {"LE": 833.0}, 0.5)), first_parts(tool.dash_verdicts({"LE"}, {"C02": 0.0}, 0.5)),
       first_parts(tool.dash_verdicts({"C12"}, {"C02": 0.0}, 0.5)), first_parts(tool.dash_verdicts({"C12"}, {"C02": 500.0}, 0.5)), first_parts(tool.dash_verdicts({"C17"}, {"LE": 100.0, "C03": 100.0}, 0.5)),
       first_parts(tool.dash_verdicts({"C02", "LE"}, {"H03": 2675.0, "C03": -2675.0}, 0.5))),
      ({"C02": OK}, {"C02": NOT_ZERO}, {"LE": OK}, {"C12": OK}, {"C12": NO_SUM}, {"C17": OK}, {"C02": OK, "LE": OK}))
run_value = lambda company, item, number, row, year="2010", scale="not stated", units=None, source="spot check by an agent": {"company_number": company, "item": item, "source": source, "number": number, "scale": scale,
                                                                                                                           "value_in_units": units, "year": year, "note": "", "row": row}
RUN_ZEROS = [run_value("31", "total_assets", 0.0, 5), run_value("31", "total_liabilities_and_equity", 0.0, 9), run_value("31", "equity", -2675.0, 8), run_value("31", "revenue", 0.0, 12), run_value("31", "physical_assets", 0.0, 3),
             run_value("31", "total_liabilities", 2675.0, None, source=tool.READ_AGAIN_SOURCE + " (report R31)"),
             run_value("32", "total_assets", 0.0, 4, year="2011"), run_value("32", "equity", 500.0, 6, year="2011", scale="thousands", units=500000.0),
             run_value("33", "total_assets", 0.0, 7), run_value("33", "capital_expenditure", 0.0, 8),
             run_value("34", "total_assets", 0.0, 2), run_value("34", "equity", -5.0, 3, scale="thousands", units=-5000.0), run_value("34", "total_liabilities", 5.0, None, source=tool.READ_AGAIN_SOURCE + " (report R34)")]
RUN_TEXTS = {("31", 5): "Total assets $ - $ -", ("31", 9): "Total liabilities and stockholders' deficit $ - $ -", ("31", 12): "Revenues - -", ("31", 3): "Equipment, net 0 0", ("32", 4): "Total assets \u2014 900",
             ("33", 8): "Purchases of equipment 0 (5)", ("34", 2): "TOTAL ASSETS -- --"}
JUDGED, RUN_DASHES = tool.text_run_dashes(RUN_ZEROS, RUN_TEXTS)
check("T79", "the zeros of the text run, by company: (31) total assets and the closing line printed as dashes stay zero where the liabilities read again and the deficit cancel, revenue printed as a dash has no sum and loses its number, "
             "physical assets written with a digit stay; (32) total assets beside an equity above zero are refuted; (33) a zero whose row is not on disk is treated like a dash, one written with a digit stays; "
             "(34) values with and without a level in units are not summed; the rows given are not changed",
      ([(row["company_number"], row["item"], row["number"]) for row in JUDGED if row["item"] in ("total_assets", "total_liabilities_and_equity", "revenue", "physical_assets", "capital_expenditure")],
       [(dash["company_number"], dash["item"], dash["how_the_number_is_printed"] == tool.PRINTED_AS_A_DASH, dash["verdict"]) for dash in RUN_DASHES],
       [row["number"] for row in RUN_ZEROS if row["item"] == "revenue"], "taken as zero because a sum confirms it" in JUDGED[0]["note"], JUDGED[3]["note"]),
      ([("31", "total_assets", 0.0), ("31", "total_liabilities_and_equity", 0.0), ("31", "revenue", None), ("31", "physical_assets", 0.0), ("32", "total_assets", None), ("33", "total_assets", None), ("33", "capital_expenditure", 0.0),
        ("34", "total_assets", None)],
       [("31", "total_assets", True, OK), ("31", "total_liabilities_and_equity", True, OK), ("31", "revenue", True, tool.NO_SUM_FOR_THE_ITEM), ("32", "total_assets", True, NOT_ZERO), ("33", "total_assets", False, NO_SUM),
        ("34", "total_assets", True, NO_SUM)],
       [0.0], True, "the report prints a dash (row 12 of the report's text); no sum exists for this item: treated as not found (decision record, entries 564, 567 and 568): no value"))
dash_table_row = lambda company, taken, verdict: {"company_number": company, "side": "training", "table": "t.tsv", "fiscal_year_end_or_year": "2010", "column_or_item": "revenue", "reading": "spot check by an agent", "report": "row 12 of the report's text",
                                                    "year_of_the_column_read": "2010", "how_the_number_is_printed": "a dash", "verdict": verdict, "taken_as_zero": taken, "the_sum_that_decided": "", "row_as_kept": "Revenues - -"}
check("T80", "the helper file of dashes not resolved lists the dashes that were not taken as zero, with the verdict as the reason, and no other",
      tool.unresolved_dashes([dash_table_row("31", "yes", OK), dash_table_row("32", "no", tool.NO_SUM_FOR_THE_ITEM)]),
      [{"company_number": "32", "side": "training", "table": "t.tsv", "fiscal_year_end_or_year": "2010", "column_or_item": "revenue", "reading": "spot check by an agent", "report_or_text_row": "row 12 of the report's text",
        "how_the_number_is_printed": "a dash", "why_not_resolved": tool.NO_SUM_FOR_THE_ITEM, "row_as_kept": "Revenues - -"}])
flow = lambda number, **more: {"number": number, "scale": "thousands", "value_in_units": None if number is None else number * 1000.0, "currency": "USD", "period_end": "2010-12-31", "months": "12", "note": "", **more}
DASHED_ROW = tool.text_row({"total_assets": {**flow(1500.0), "months": ""}, "revenue": flow(None, number_taken_out_as_a_dash=True, note="the report prints a dash"), "net_income": flow(None)})
PLAIN_ROW = tool.text_row({"total_assets": {**flow(1500.0), "months": "", "period_end": "", "currency": ""}, "revenue": flow(None)})
check("T83", "a value whose number was taken out as a dash gives no revenue and stands among the missing, but its period end, months and currency still date the row; a value that is missing for another reason dates nothing",
      ((DASHED_ROW["C11_revenue"], "C11" in DASHED_ROW["missing"].split(), DASHED_ROW["period_end"], DASHED_ROW["months_of_the_flows"], DASHED_ROW["year_of_accrual"], DASHED_ROW["currency"], DASHED_ROW["period_start_by_the_months"]),
       (PLAIN_ROW["period_end"], PLAIN_ROW["months_of_the_flows"], PLAIN_ROW["year_of_accrual"], PLAIN_ROW["currency"])),
      (("", True, "2010-12-31", "12", "2010", "USD", "2010-01-01"), ("", "", "", "")))
folder = Path(tempfile.mkdtemp(prefix="build_measure_tables_test_"))
saved_paths = (tool.OUT, tool.UNRESOLVED)
try:
    (folder / "31.txt").write_text("=== DOCUMENT 10-K ===\n1\tFORM 10-K\n2\tRevenues - -\n3\tTotal assets 0 5\n", encoding="utf-8")
    check("T81", "the rows of the report texts: only the rows wanted of the companies wanted, by their numbers; a heading line without a number, a company without a file and a row that is not there give nothing",
          tool.rows_of_the_texts(folder, {"31": {2, 3, 9}, "32": {1}, "33": set()}), {("31", 2): "Revenues - -", ("31", 3): "Total assets 0 5"})
    tool.OUT, tool.UNRESOLVED = folder, folder / "Dashes not resolved.tsv"

    def write_dash_table(rows: list[dict]) -> None:
        with open(folder / tool.DASHES_NAME, "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, tool.DASH_COLUMNS, delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)

    kept_output, sys.stdout = sys.stdout, io.StringIO()
    try:
        without_table = tool.main(["unresolved-dashes"])
        write_dash_table([dash_table_row("31", "yes", OK), dash_table_row("32", "no", tool.NO_SUM_FOR_THE_ITEM)])
        first, second = tool.main(["unresolved-dashes"]), tool.main(["unresolved-dashes"])
        write_dash_table([dash_table_row("32", "no", tool.NO_SUM_FOR_THE_ITEM), dash_table_row("33", "no", NO_SUM)])
        third = tool.main(["unresolved-dashes"])
        rows_after_the_refusal = len(list(tool.read_table(tool.UNRESOLVED)))
        fourth = tool.main(["unresolved-dashes", "--overwrite"])
    finally:
        sys.stdout = kept_output
    check("T82", "the command unresolved-dashes: refused without the table of the build; writes the helper file; leaves a file with the same rows as it is; refuses to replace a file with other rows unless --overwrite is passed",
          (without_table, first, second, third, rows_after_the_refusal, fourth, [row["company_number"] for row in tool.read_table(tool.UNRESOLVED)], list(next(iter(tool.read_table(tool.UNRESOLVED)))) == tool.UNRESOLVED_COLUMNS),
          (2, 0, 0, 2, 1, 0, ["32", "33"], True))
finally:
    tool.OUT, tool.UNRESOLVED = saved_paths
    shutil.rmtree(folder)

failed = 0
for identifier, what, found, expected in results:
    ok = found == expected
    failed += not ok
    print(f"{identifier} | {what} | {found} | {expected} | {'pass' if ok else 'FAIL'}")
print(f"tests | {len(results)} | failed | {failed}")
sys.exit(1 if failed else 0)
