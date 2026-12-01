#!/usr/bin/env python3
"""Tests of the pure functions of `build_measure_tables.py` on made-up values. Written by the AI (Claude Fable 5.2) on 2026-11-27.
Each line: test id | what is tested | value found | value expected | pass or FAIL. The last line counts the tests and the failures. Exit code 1 if a test fails. Nothing is read from the project's data and nothing is written.
"""
import importlib.util
import sys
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
check("T03", "missing ids, the date of the cover-page count, the currency", (ROW["missing"], ROW["C10_cover_page_count_date"], ROW["currency"], ROW["C10_shares_cover_page"]), ("C05 C06 C12", "2022-01-25", "USD", "1000.00"))
EMPTY = tool.company_row(None, {"C02": item(200.0), "C03": item(0.0)})
check("T04", "no profit: no return; a missing value stays empty and is never a zero; every id without a value is listed", (EMPTY["C14_return_on_assets"], EMPTY["C13_free_cash_flow"], EMPTY["C07_capital_expenditure"], EMPTY["C16_equity_against_total_assets"], EMPTY["missing"]), ("", "", "", "0.000000", "C01 C04 C05 C06 C07 C11 C12"))
MIXED = tool.company_row((20.0, "USD", "m"), {"C02": item(200.0, "EUR"), "C03": item(0.0), "C04": item(5.0), "C07": item(-3.0, "USD", "largest of the other tags of the family (it may be a part of the spending)")})
check("T05", "two currencies: no ratio across them; a divisor of zero gives no ratio; a negative C07 and a C07 from the family are noted and C13 uses the value as tagged", (MIXED["C14_return_on_assets"], MIXED["C15_return_on_equity"], MIXED["C13_free_cash_flow"], MIXED["notes"].count(";"), "EUR, USD" in MIXED["notes"]), ("", "", "8.00", 2, True))
check("T06", "every row has exactly the columns of the table that the row function fills", sorted(set(tool.COMPANY_COLUMNS) - set(ROW)), sorted(["company_number", "fiscal_year_end", "home_economy", "industry_division", "kind", "shows_physical_assets_in_any_filing", "side", "tier"] + list(tool.PERIOD_COLUMNS)))
check("T07", "numbers of the text run: thousands separators, a minus sign, the sign word of an agent, no number", (tool.text_number("3,627.0"), tool.text_number("-62"), tool.text_number("234.0", "negative"), tool.text_number("n/a")), (3627.0, -62.0, -234.0, None))


def text(number, scale: str, months: str = "", note: str = "") -> dict:
    return {"number": number, "scale": scale, "value_in_units": None if number is None or scale not in tool.SCALES else number * tool.SCALES[scale], "months": months, "currency": "USD" if months else "", "period_end": "2010-12-31" if months else "", "note": note}


KNOWN = tool.text_row({"net_income": text(-234.0, "millions", "12"), "total_assets": text(3627.0, "millions"), "equity": text(3238.7, "millions"), "cash_from_operations": text(500.0, "millions", "12"), "capital_expenditure": text(-120.0, "millions", "12")})
check("T08", "report text, scales known: levels in units, ratios, C13 under its stated assumption", (KNOWN["C01_net_income"], KNOWN["C14_return_on_assets"], KNOWN["C13_if_capital_expenditure_is_its_absolute_value"], KNOWN["scale_basis"], KNOWN["months_of_the_flows"], KNOWN["missing"]),
      ("-234000000.00", f"{-234.0 / 3627.0:.6f}", "380000000.00", "in units: every scale is known", "12", "C11 C12"))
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
check("T41", "the two notes by which a value read from another filing is known are the texts that stage 6 writes", tool.FROM_ANOTHER_FILING, (item_tool.FALLBACK_NOTE, item_tool.FALLBACK_NOTE_OTHER_FORM))
unmarked = tool.company_row(long_profit(20.0, "R1"), {"C02": long_item(200.0, "R1"), "C03": elsewhere(80.0, "R2", "another note")})
check("T42", "a value from another report without the note of stage 6 is not taken as a value of the row's report: no measure is built with it (the rule of T32 stands)",
      (unmarked["C15_return_on_equity"], unmarked["C16_equity_against_total_assets"], unmarked["notes"]), ("", "", "the items were read from 2 annual reports"))

failed = 0
for identifier, what, found, expected in results:
    ok = found == expected
    failed += not ok
    print(f"{identifier} | {what} | {found} | {expected} | {'pass' if ok else 'FAIL'}")
print(f"tests | {len(results)} | failed | {failed}")
sys.exit(1 if failed else 0)
