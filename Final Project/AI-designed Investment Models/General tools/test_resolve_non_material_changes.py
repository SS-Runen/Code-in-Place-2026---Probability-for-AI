#!/usr/bin/env python3
"""Tests of `resolve_non_material_changes.py` and `price_indexes.py` on made-up tables. Written by the AI (Claude Fable 5.2) on 2026-12-02 (decision record, entries 533 and 534).
Every number is MADE UP by this file ("simulated"): exchange rates, price indexes, a company of three years, a second company that changes its currency, and an economy table. No real data is read, no request is sent.
Each line: test id | what is tested | value found | value expected | pass or FAIL. The last line counts the tests and the failures. Exit code 1 if a test fails.
N40 and N41 run the two commands of the program on made-up files in a temporary folder, which is removed at the end.
With --plant-error one test expects a wrong value on purpose, to show that a failure is reported (exit code 1).
"""
import csv
import gzip
import importlib.util
import io
import json
import shutil
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("resolve_non_material_changes", TOOLS / "resolve_non_material_changes.py")
tool = importlib.util.module_from_spec(spec)
sys.modules["resolve_non_material_changes"] = tool
spec.loader.exec_module(tool)
PRICES, EXCHANGE, COMPARATIVES, BUILDER = tool.PRICES, tool.EXCHANGE, tool.COMPARATIVES, tool.BUILDER

results = []
plant = "--plant-error" in sys.argv


def check(identifier: str, what: str, found, expected) -> None:
    results.append((identifier, what, found, expected))


def months(first_year: int, last_year: int) -> list[str]:
    return [f"{year:04d}-{month:02d}" for year in range(first_year, last_year + 1) for month in range(1, 13)]


# made-up exchange rates and price indexes: the U.S. index is 100 in every month of 2017, 110 in 2018 and 121 in 2019; one Canadian dollar is 0.8 U.S. dollars in 2017
US_INDEX = {month: {"2016": 95.0, "2017": 100.0, "2018": 110.0, "2019": 121.0}[month[:4]] for month in months(2016, 2019)}
CA_INDEX = {month: {"2016": 98.0, "2017": 100.0, "2018": 102.0, "2019": 104.0}[month[:4]] for month in months(2016, 2019)}
RATES = {EXCHANGE.END: {"CAD": {month: 1.25 for month in months(2016, 2019)}, "USD": {}}, EXCHANGE.AVERAGE: {"CAD": {month: 1.25 for month in months(2016, 2019)}, "XXX": {month: 2.0 for month in months(2018, 2019)}, "USD": {}}, "files": []}
INDEXES = {"by_area": {"US": US_INDEX, "CA": CA_INDEX}, "source": {"US": "BIS", "CA": "BIS"}, "area_of_currency": {"USD": "US", "CAD": "CA", "XXX": "XX"}, "interpolated": {"US": ["2018-10"]}, "files": []}
SETTINGS_TEXT = ("setting\tvalue\tallowed values\twhat the value does\tset by\nbase year\t2017\t\t\ta test\nshare count tolerance\t0.005\t\t\t\nrestatement tolerance\t0.005\t\t\t\n"
                 "a single missing month of a price index\tinterpolate\t\t\t\n")
SETTINGS, PROBLEMS = tool.read_settings(SETTINGS_TEXT)

# ---------------------------------------------------------------- settings
check("N01", "valid settings are read without a problem", (PROBLEMS, SETTINGS["base year"], SETTINGS["share count tolerance"], SETTINGS["a single missing month of a price index"]), ([], 2017, 0.005, "interpolate"))
check("N02", "an absent file, a file without its heading, a missing row, a base year outside 1990 to 2025, a tolerance of 0.6, and another word for the missing month are problems",
      (len(tool.read_settings(None)[1]), len(tool.read_settings("a\tb\n")[1]), len(tool.read_settings(SETTINGS_TEXT.replace("base year\t2017", "another\t1"))[1]), len(tool.read_settings(SETTINGS_TEXT.replace("2017", "1980"))[1]),
       len(tool.read_settings(SETTINGS_TEXT.replace("share count tolerance\t0.005", "share count tolerance\t0.6"))[1]), len(tool.read_settings(SETTINGS_TEXT.replace("interpolate", "guess"))[1]),
       len(tool.read_settings(SETTINGS_TEXT.replace("restatement tolerance\t0.005", "restatement tolerance\t0"))[1]), len(tool.read_settings(SETTINGS_TEXT + "base year\t2016\t\t\t\n")[1])),
      (1, 1, 1, 1, 1, 1, 1, 1))
real_settings, real_problems = tool.settings_of(tool.SETTINGS)
check("N03", "the variant's own `Non-material changes settings.tsv` is read without a problem", (real_problems, sorted(real_settings) == sorted(tool.SETTING_NAMES)), ([], True))

# ---------------------------------------------------------------- price indexes
filled, filled_months = PRICES.with_single_gaps_filled({"2020-01": 100.0, "2020-03": 121.0, "2020-04": 122.0, "2020-07": 130.0, "2020-12": 140.0, "2021-02": 141.0})
check("N04", "one missing month between two months with an index gets their geometric mean; a gap of two months stays; December to February is one gap",
      (filled_months, round(filled["2020-02"], 6), "2020-05" in filled, round(filled["2021-01"], 6)), (["2020-02", "2021-01"], 110.0, False, round((140.0 * 141.0) ** 0.5, 6)))
bis_rows = [{"FREQ": "M", "REF_AREA": "US", "UNIT_MEASURE": "628", "TIME_PERIOD": "2020-01", "OBS_VALUE": "100"}, {"FREQ": "M", "REF_AREA": "US", "UNIT_MEASURE": "628", "TIME_PERIOD": "2020-02", "OBS_VALUE": "NaN"},
            {"FREQ": "Q", "REF_AREA": "US", "UNIT_MEASURE": "628", "TIME_PERIOD": "2020-Q1", "OBS_VALUE": "5"}, {"FREQ": "M", "REF_AREA": "CA", "UNIT_MEASURE": "771", "TIME_PERIOD": "2020-01", "OBS_VALUE": "2"}]
check("N05", "of the BIS's file only the monthly index rows with a number count: NaN, another frequency and another unit are left out", PRICES.bis_indexes(bis_rows), {"US": {"2020-01": 100.0}})
check("N06", "the area that issues a currency: the one area, or the preferred area of a shared currency; a shared currency without one is left out",
      PRICES.areas_of_currencies([{"CURRENCY": "CAD", "REF_AREA": "CA"}, {"CURRENCY": "EUR", "REF_AREA": "DE"}, {"CURRENCY": "EUR", "REF_AREA": "XM"}, {"CURRENCY": "XOF", "REF_AREA": "SN"}, {"CURRENCY": "XOF", "REF_AREA": "CI"}], {"EUR": "XM"}),
      {"CAD": "CA", "EUR": "XM"})
check("N07", "the factor of a date and of a period; a month without an index gives None; the mean over a period",
      (round(PRICES.factor_at(US_INDEX, "2018-06-30", 2017), 6), round(PRICES.factor_over(US_INDEX, "2018-07-01", "2019-06-30", 2017), 6), PRICES.factor_at(US_INDEX, "2025-01-31", 2017), PRICES.factor_at(US_INDEX, "2018-06-30", 2030),
       round(PRICES.mean_over(US_INDEX, "2018-01-01", "2018-12-31"), 6)),
      (round(100 / 110, 6), round(184 / 365 * 100 / 110 + 181 / 365 * 100 / 121, 6), None, None, 110.0))
check("N08", "the IMF's months are written like the BIS's; its series are read by area", (PRICES.imf_month("2009-M01"), PRICES.imf_month("2009"),
      PRICES.imf_indexes([{"dimensions": {"FREQUENCY": "M", "TYPE_OF_TRANSFORMATION": "IX", "COICOP_1999": "_T", "COUNTRY": "KAZ"}, "values": {"2009-M01": 50.0, "2009-M02": 0.0}}, {"dimensions": {"FREQUENCY": "A", "COUNTRY": "KAZ"}, "values": {"2009": 1.0}}])),
      ("2009-01", "2009", {"KAZ": {"2009-01": 50.0}}))

# ---------------------------------------------------------------- small helpers
check("N09", "the rate of the base year: 1 for the dollar, the mean of twelve months, None where a month is missing", (tool.base_rate(RATES, "USD", 2017), tool.base_rate(RATES, "CAD", 2017), tool.base_rate(RATES, "XXX", 2017)), (1.0, 1.25, None))
check("N10", "an adjusted level: a balance of 110 U.S. dollars at the end of 2018 is 100 at the prices of 2017; a flow of 110 over 2018 likewise; 125 Canadian dollars of 2017 are 100 U.S. dollars",
      (round(tool.adjusted_level(110.0, "USD", "2018-12-31", "", RATES, INDEXES, 2017)[0], 6), round(tool.adjusted_level(110.0, "USD", "2018-12-31", "2018-01-01", RATES, INDEXES, 2017)[0], 6),
       round(tool.adjusted_level(125.0, "CAD", "2017-12-31", "", RATES, INDEXES, 2017)[0], 6)), (100.0, 100.0, 100.0))
check("N11", "a flow of a year of 53 weeks (371 days) is put per 365 days", round(tool.adjusted_level(371.0, "USD", "2017-12-31", "2016-12-26", RATES, INDEXES, 2017)[0], 4), round(371.0 * (6 / 371 * 100 / 95 + 365 / 371) * 365 / 371, 4))
check("N12", "no adjusted level, with the reason: a unit that is no currency, a currency without a rate in the base year, without a price index, and a period that ends before it begins",
      tuple(tool.adjusted_level(1.0, unit, last, first, RATES, INDEXES, 2017) for unit, last, first in (("shares", "2018-12-31", ""), ("XXX", "2018-12-31", ""), ("JPY", "2018-12-31", ""), ("USD", "2018-01-01", "2018-12-31"))),
      ((None, "the unit shares is no currency"), (None, "no exchange rate for XXX in every month of 2017"), (None, "no exchange rate for JPY in every month of 2017"), (None, "the period ends before it begins")))
check("N13", "the state of a row against a rule", tuple(tool.rule_state(first, "2019-12-31") for first in ("", "2020-12-31", "2019-12-31", "2018-12-31")),
      (tool.RULE_STATES[3], tool.RULE_STATES[0], tool.RULE_STATES[1], tool.RULE_STATES[2]))
check("N14", "the lease amounts: the tagged total; the two parts together where no total is tagged; the table's column; international tags; a part that is not tagged is None, never zero",
      (tool.lease_amounts({}, {"L_operating_lease_liability": 30.0, "L_operating_lease_liability_current": 10.0})["liability"], tool.lease_amounts({}, {"L_operating_lease_liability_current": 10.0, "L_operating_lease_liability_noncurrent": 20.0})["liability"],
       tool.lease_amounts({"C09_operating_lease_liability": "31.00"}, {})["liability"], tool.lease_amounts({"C09_lease_liabilities_international": "7.00"}, {"L_payments_of_lease_liabilities_in_financing_international": -2.0}),
       tool.lease_amounts({}, {"L_operating_lease_liability_current": 10.0})["liability"], tool.lease_amounts({}, {"L_operating_lease_liability": 30.0})["asset"]),
      (30.0, 30.0, 31.0, {"liability": 7.0, "current": None, "noncurrent": None, "asset": None, "payments": -2.0, "standards": "international"}, None, None))
check("N15", "the days of a period count both ends; a period that ends before it begins has none", (tool.days_counted("2018-01-01", "2018-12-31"), tool.days_counted("2019-12-29", "2021-01-02"), tool.days_counted("2018-12-31", "2018-01-01")), (365, 371, None))

# ---------------------------------------------------------------- one made-up company of three years
COLUMNS = list(BUILDER.COMPANY_COLUMNS)


def table_row(**cells) -> dict:
    row = {column: "" for column in COLUMNS}
    row.update({"company_number": "1", "side": "training", "currency": "USD", "C01_method": "1 read: net income"})
    row.update(cells)
    return row


ROWS = [
    table_row(fiscal_year_end="2017-12-31", period_start="2017-01-01", report="R17", C01_net_income="10.00", C02_total_assets="100.00", C03_equity="40.00", H03_total_liabilities="60.00", C04_cash_from_operations="20.00", C13_free_cash_flow="15.00",
              C11_revenue="200.00", C14_return_on_assets="0.100000", C16_equity_against_total_assets="0.400000", C09_future_minimum_operating_lease_payments="50.00", C10_shares_weighted_average_basic="1000.00",
              C10_shares_balance_sheet="1000.00", C17_current_liabilities="25.00", C18_noncurrent_liabilities="35.00"),
    table_row(fiscal_year_end="2018-12-31", period_start="2018-01-01", report="R18", C01_net_income="12.00", C02_total_assets="110.00", C03_equity="44.00", H03_total_liabilities="66.00", C04_cash_from_operations="22.00", C13_free_cash_flow="16.00",
              C11_revenue="220.00", C14_return_on_assets="0.109091", C16_equity_against_total_assets="0.400000", C09_future_minimum_operating_lease_payments="60.00", C10_shares_weighted_average_basic="2100.00",
              C10_shares_balance_sheet="2100.00", C17_current_liabilities="26.00", C18_noncurrent_liabilities="40.00"),
    table_row(fiscal_year_end="2019-12-31", period_start="2019-01-01", report="R19", C01_net_income="11.00", C02_total_assets="150.00", C03_equity="45.00", H03_total_liabilities="105.00", C04_cash_from_operations="23.00", C13_free_cash_flow="17.00",
              C11_revenue="231.00", C14_return_on_assets="0.073333", C16_equity_against_total_assets="0.300000", C09_operating_lease_liability="30.00", C10_shares_weighted_average_basic="2100.00",
              C17_current_liabilities="36.00", C18_noncurrent_liabilities="69.00"),
]


def item(tag: str, start: str = "", unit: str = "USD", taxonomy: str = "us-gaap", method: str = "read") -> tuple:
    return (unit, taxonomy, tag, method, start)


ITEMS = {
    "2017-12-31": {"C02": item("Assets"), "C03": item("StockholdersEquity"), "C11": item("Revenues", "2017-01-01"), "C04": item("NetCashProvidedByUsedInOperatingActivities", "2017-01-01"), "H03": item("Liabilities")},
    "2018-12-31": {"C02": item("Assets"), "C11": item("RevenueFromContractWithCustomerExcludingAssessedTax", "2018-01-01"), "C04": item("NetCashProvidedByUsedInOperatingActivities", "2018-01-01"), "H03": item("Liabilities")},
    "2019-12-31": {"C02": item("Assets"), "C11": item("RevenueFromContractWithCustomerExcludingAssessedTax", "2019-01-01"), "C04": item("NetCashProvidedByUsedInOperatingActivities", "2019-01-01"), "H03": item("Liabilities", method="calculated: x")},
}


def pair(now: str, then: str, end_before: str, start: str = "", start_before: str = "", same: str = "yes", unit: str = "USD", tag: str = "", tag_before: str = "") -> dict:
    return {"value_in_the_report": now, "value_of_the_year_before_in_the_report": then, "fiscal_year_end_before": end_before if then else "", "period_start": start, "period_start_of_the_year_before": start_before,
            "same_tag": same if then else "", "unit": unit, "tag": tag, "tag_of_the_year_before": tag_before if then else ""}


PAIRS = {
    "2018-12-31": {"C11": pair("220.00", "205.00", "2017-12-31", "2018-01-01", "2017-01-01", tag="RevenueFromContractWithCustomerExcludingAssessedTax", tag_before="RevenueFromContractWithCustomerExcludingAssessedTax"),
                   "C02": pair("110.00", "100.00", "2017-12-31", tag="Assets", tag_before="Assets"),
                   "C04": pair("22.00", "19.00", "2017-12-31", "2018-01-01", "2017-01-01", same="no", tag="NetCashProvidedByUsedInOperatingActivities", tag_before="NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"),
                   "C10_weighted_average_basic": pair("2100.00", "2000.00", "2017-12-31", "2018-01-01", "2017-01-01", unit="shares"), "H03": pair("66.00", "60.20", "2017-12-31", tag="Liabilities", tag_before="Liabilities"),
                   "C03": pair("44.00", "42.00", "2017-12-31", tag="StockholdersEquity", tag_before="StockholdersEquity")},
    "2019-12-31": {"C10_weighted_average_basic": pair("2100.00", "2100.50", "2018-12-31", "2019-01-01", "2018-01-01", unit="shares"), "C11": pair("231.00", "", "")},
}
LEASES = {"2019-12-31": {"L_operating_lease_liability": 30.0, "L_operating_lease_liability_current": 10.0, "L_operating_lease_liability_noncurrent": 20.0, "L_operating_lease_right_of_use_asset": 28.0}}
RULES = {"leases on the balance sheet": "2019-12-31", "revenue from contracts with customers": "2018-12-31"}
OUT = tool.adjusted_rows(ROWS, ITEMS, PAIRS, LEASES, RULES, RATES, INDEXES, SETTINGS)
A = tool.ADJUSTED_SUFFIX
check("N16", "one row out for each row in, in their order, each with every column of the table and no other", ([row["fiscal_year_end"] for row in OUT], [sorted(row) == sorted(tool.OUTPUT_COLUMNS) for row in OUT]),
      (["2017-12-31", "2018-12-31", "2019-12-31"], [True, True, True]))
check("N17", "levels at the prices and the rate of 2017: total assets 100, 110 and 150 become 100, 100 and 123.97; the profit of 2018, a flow of 365 days, 12 becomes 10.91",
      ([row["C02_total_assets" + A] for row in OUT], OUT[1]["C01_net_income" + A]), (["100.00", "100.00", "123.97"], "10.91"))
check("N18", "the factors of the row's currency, and the flag of an interpolated month of its price index: only the row whose period holds the month",
      (OUT[1]["price_index_of_the_currency"], OUT[1]["usd_for_one_unit_of_the_currency_at_the_rate_of_the_base_year"], OUT[1]["price_factor_at_the_fiscal_year_end"], [row["price_index_months_interpolated"] for row in OUT]),
      ("BIS, area US", "1", f"{100 / 110:.6f}", ["", "2018-10", ""]))
check("N19", "the currency, the standards and the fiscal year against the row before", (OUT[0]["currency_compared_with_the_row_before"], OUT[1]["currency_compared_with_the_row_before"], OUT[1]["standards_of_the_row"],
      OUT[1]["standards_compared_with_the_row_before"], OUT[1]["fiscal_year_end_compared_with_the_row_before"], OUT[1]["days_of_the_period"]),
      ("first row", "same currency", "us-gaap", "same standards", "a year after the row before", "365"))
check("N20", "items under another tag or method than the row before: revenue in 2018 (another tag), total liabilities in 2019 (another method)",
      [row["items_under_another_tag_or_method_than_the_row_before"] for row in OUT], ["", "C11", "H03"])
check("N21", "the states of the rules: the lease rule and the revenue rule by the company's first report with their tags; a rule without tags",
      ([row["rule_leases_on_the_balance_sheet"] for row in OUT], [row["rule_revenue_from_contracts_with_customers"] for row in OUT], OUT[0]["rule_expected_credit_losses"]),
      ([tool.RULE_STATES[0], tool.RULE_STATES[0], tool.RULE_STATES[1]], [tool.RULE_STATES[0], tool.RULE_STATES[1], tool.RULE_STATES[2]], tool.RULE_STATES[3]))
check("N22", "without leases: before the rule the totals as reported; under it the totals less the tagged liability (30), asset (28) and parts (10, 20)",
      ([row["H03_total_liabilities_without_lease_liabilities"] for row in OUT], [row["C02_total_assets_without_lease_assets"] for row in OUT], OUT[2]["C17_current_liabilities_without_lease_liabilities"],
       OUT[2]["C18_noncurrent_liabilities_without_lease_liabilities"], OUT[2]["lease_liability_taken_out"], OUT[2]["lease_asset_taken_out"]),
      (["60.00", "66.00", "75.00"], ["100.00", "110.00", "122.00"], "26.00", "49.00", "30.00", "28.00"))
check("N23", "the lease liability is never estimated (the student's order of entry 559): before the rule it is marked as absent, under the rule with a tagged liability as stated, and no column of an estimate is left",
      ([row[tool.LEASE_STATE_COLUMN] for row in OUT], [column for column in tool.OUTPUT_COLUMNS if "estimate" in column or "lease_ratio" in column or "with_operating_leases" in column], OUT[0]["lease_adjustment"], OUT[2]["lease_adjustment"]),
      ([tool.LEASE_STATES[1], tool.LEASE_STATES[1], tool.LEASE_STATES[0]], [], "nothing to take out: before the rule", "taken out: the U.S. lease liability and the right-of-use asset"))
check("N24", "the ratios over total assets without lease assets, and the adjusted form of a built lease level", (OUT[2]["C14_return_on_assets_without_lease_assets_per_365_days"], OUT[2]["C16_equity_against_total_assets_without_lease_assets"],
      OUT[2]["H03_total_liabilities_without_lease_liabilities" + A]),
      (f"{11 / 122:.6f}", f"{45 / 122:.6f}", f"{75 * 100 / 121:.2f}"))
C, R = tool.CHANGE_SUFFIX, tool.REAL_CHANGE_SUFFIX
check("N25", "the change inside one report: revenue 220 against the 205 that the same report states for the year before, per day; in real terms the year before is put at the prices of 2018",
      (OUT[1]["C11_revenue" + C], OUT[1]["C11_revenue" + R], OUT[1]["C02_total_assets" + C], OUT[1]["C02_total_assets" + R], OUT[1]["fiscal_year_end_before_in_the_same_report"]),
      (f"{(220 - 205) / 205:.6f}", f"{(220 / 1.1 - 205) / 205:.6f}", "0.100000", "0.000000", "2017-12-31"))
check("N26", "a pair under two tags is left empty and named; a report without a year before gives no change",
      (OUT[1]["C04_cash_from_operations" + C], OUT[1]["pairs_under_two_tags"], OUT[2]["C11_revenue" + C], OUT[0]["C11_revenue" + C]), ("", "C04", "", ""))
check("N27", "restated: the report of 2018 states 42 for the equity of 2017, which the row of 2017 holds as 40 (5 percent, above the tolerance); for revenue (205 against 200) and cash from operations (19 against 20) the two figures stand "
             "under two tags, and the entry says so; 60.20 against 60.00 of total liabilities is within the tolerance",
      (OUT[1]["values_of_the_year_before_restated_in_this_report"], OUT[2]["values_of_the_year_before_restated_in_this_report"]),
      ("C03 (x1.05) | C04 (x0.95, under another tag than the row before) | C11 (x1.025, under another tag than the row before)", ""))
S = tool.SHARE_BASIS_SUFFIX
check("N28", "share counts: the report of 2018 restates the 1000 of 2017 to 2000 (factor 2); 2100.5 against 2100 counts as 1; so the counts of 2017 are doubled to the basis of the report of 2019",
      ([row["share_count_restated_in_this_report_by"] for row in OUT], [row["share_count_factor_to_that_basis"] for row in OUT], [row["share_count_basis_fiscal_year_end"] for row in OUT],
       [row["C10_shares_weighted_average_basic" + S] for row in OUT], OUT[0]["C10_shares_balance_sheet" + S]),
      (["", "2", "1"], ["2", "1", "1"], ["2019-12-31"] * 3, ["2000.00", "2100.00", "2100.00"], "2000.00"))
broken = tool.adjusted_rows(ROWS, ITEMS, {"2018-12-31": PAIRS["2018-12-31"]}, LEASES, RULES, RATES, INDEXES, SETTINGS)
check("N29", "where a report states no count of the year before the chain ends: the rows up to 2018 stand on the basis of the report of 2018",
      ([row["share_count_basis_fiscal_year_end"] for row in broken], [row["share_count_factor_to_that_basis"] for row in broken]), (["2018-12-31", "2018-12-31", "2019-12-31"], ["2", "1", "1"]))
check("N30", "C14 per 365 days equals C14 for a year of 365 days; cash from operations on the basis before the lease rule is as reported under U.S. standards",
      (OUT[1]["C14_return_on_assets" + tool.PER_YEAR_SUFFIX], [row["C04_cash_from_operations_on_the_basis_before_the_lease_rule"] for row in OUT]), ("0.109091", ["20.00", "22.00", "23.00"]))
no_tags = tool.adjusted_rows(ROWS, ITEMS, PAIRS, {}, {}, RATES, INDEXES, SETTINGS)
check("N31", "a company without the tags of the lease rule: a year that ends before 2019 is before the rule and its lease liability is absent, not estimated; a later year is not adjusted, its columns stay empty, not zero, and a liability that the table holds counts as stated",
      ([row["rule_leases_on_the_balance_sheet"] for row in no_tags], [row[tool.LEASE_STATE_COLUMN] for row in no_tags], no_tags[2]["H03_total_liabilities_without_lease_liabilities"], no_tags[2]["lease_adjustment"]),
      ([tool.RULE_STATES[0], tool.RULE_STATES[0], tool.RULE_STATES[3]], [tool.LEASE_STATES[1], tool.LEASE_STATES[1], tool.LEASE_STATES[0]], "", "not adjusted: no report with the rule's tags, and the year does not end before 2019"))
check("N32", "the state of the lease liability: stated wherever one is held; without one absent before the rule, unknown under the rule and unknown where the state against the rule is not known",
      ([tool.lease_liability_state(state, True) for state in tool.RULE_STATES], [tool.lease_liability_state(state, False) for state in tool.RULE_STATES]),
      ([tool.LEASE_STATES[0]] * 4, [tool.LEASE_STATES[1], tool.LEASE_STATES[2], tool.LEASE_STATES[2], tool.LEASE_STATES[3]]))
check("N33", "the settings hold no lease ratio any more, and the program has no function that estimates one", (tool.SETTING_NAMES, hasattr(tool, "lease_ratio_of_a_company")),
      (("base year", "share count tolerance", "restatement tolerance", "a single missing month of a price index"), False))

# a second company: Canadian dollars under international standards, then U.S. dollars under U.S. standards
SWITCH = [table_row(company_number="2", fiscal_year_end="2017-12-31", period_start="2017-01-01", report="S17", currency="CAD", C01_net_income="5.00", C01_method="3 read: profit under international standards", C02_total_assets="125.00"),
          table_row(company_number="2", fiscal_year_end="2018-12-31", period_start="2018-01-01", report="S18", C01_net_income="6.00", C02_total_assets="110.00", C04_cash_from_operations="9.00"),
          table_row(company_number="2", fiscal_year_end="2020-06-30", period_start="2019-07-01", report="S20", currency="XXX", C02_total_assets="50.00")]
SWITCH_ITEMS = {"2017-12-31": {"C02": item("Assets", unit="CAD", taxonomy="ifrs-full")}, "2018-12-31": {"C02": item("Assets"), "C04": item("X", "2018-01-01")}, "2020-06-30": {"C02": item("Assets", unit="XXX")}}
SWITCH_PAIRS = {"2018-12-31": {"C02": pair("110.00", "99.00", "2017-12-31")}}
OUT2 = tool.adjusted_rows(SWITCH, SWITCH_ITEMS, SWITCH_PAIRS, {"2018-12-31": {"L_lease_liabilities_international": 4.0, "L_payments_of_lease_liabilities_in_financing_international": 1.5}}, {"leases on the balance sheet": "2018-12-31"}, RATES, INDEXES, SETTINGS)
check("N34", "a change of currency and of standards is flagged; 125 Canadian dollars of 2017 are 100 U.S. dollars of 2017; the restatement of the year before is not compared across two currencies",
      (OUT2[1]["currency_compared_with_the_row_before"], OUT2[1]["standards_compared_with_the_row_before"], OUT2[0]["C02_total_assets" + A], OUT2[0]["standards_of_the_row"], OUT2[1]["values_of_the_year_before_restated_in_this_report"],
       OUT2[1]["C02_total_assets" + C]),
      ("another currency (before: CAD)", "other standards (before: ifrs-full)", "100.00", "ifrs-full", "", f"{(110 - 99) / 99:.6f}"))
check("N35", "a level without an adjusted value is named with its reason, and its cell stays empty; a row that does not end a year after the row before is flagged",
      (OUT2[2]["C02_total_assets" + A], OUT2[2]["levels_without_an_adjusted_value"], OUT2[2]["fiscal_year_end_compared_with_the_row_before"]),
      ("", "C02_total_assets (no exchange rate for XXX in every month of 2017)", "not a year after the row before (547 days)"))
check("N36", "international standards under the lease rule: the lease liability is taken out, and cash from operations stands less the payments of lease liabilities among the financing cash flows",
      (OUT2[1]["lease_liability_taken_out"], OUT2[1]["C04_cash_from_operations_on_the_basis_before_the_lease_rule"], OUT2[1]["lease_adjustment"]),
      ("4.00", "7.50", "taken out: the international lease liability; no right-of-use asset tagged; cash from operations less the lease payments among the financing cash flows"))
bank = [table_row(company_number="3", fiscal_year_end="2018-12-31", period_start="2018-01-01", report="B18", B04_liabilities_due_on_demand_or_within_a_year_approximated="70.00", H03_total_liabilities="90.00"),
        table_row(company_number="3", fiscal_year_end="2019-12-31", period_start="2019-01-01", report="B19", B04_liabilities_due_on_demand_or_within_a_year_approximated="75.00", H03_total_liabilities="95.00")]
bank_items = {"2018-12-31": {"B04": item("x"), "B_repurchase_agreements": item("SecuritiesSoldUnderAgreementsToRepurchase")}, "2019-12-31": {"B04": item("x"), "B_short_term_borrowings": item("ShortTermBorrowings"), "B_debt_due_within_a_year": item("y")}}
OUT3 = tool.adjusted_rows(bank, bank_items, {}, {}, {}, RATES, INDEXES, SETTINGS)
check("N49", "the parts of B04 that the report does not tag are named beside it, so that a part not found is not taken for zero; a row without B04 has no such note",
      ([row["B04_parts_not_found"] for row in OUT3], OUT[0]["B04_parts_not_found"]), (["long-term debt due within a year", ""], ""))

# ---------------------------------------------------------------- reading one company at a time
stream = tool.ByCompany(iter([{"company_number": "2", "x": "a"}, {"company_number": "2", "x": "b"}, {"company_number": "10", "x": "c"}]), "made-up table")
check("N37", "rows are handed out company by company, in rising order of the number; a company without rows gets none", (len(stream.take("1")), [row["x"] for row in stream.take("2")], stream.take("5"), [row["x"] for row in stream.take("10")], stream.take("11")),
      (0, ["a", "b"], [], ["c"], []))
try:
    tool.ByCompany(iter([{"company_number": "9"}, {"company_number": "3"}]), "made-up table").take("9")
    refused = "not refused"
except ValueError as error:
    refused = str(error)
check("N38", "a table that does not list its companies in rising order is refused", refused, "made-up table does not list its companies in rising order of their number")

# ---------------------------------------------------------------- economies
check("N39", "the days of a year, a quarter and a month; the same period a year before; another text has no days",
      (tool.period_days("2020"), tool.period_days("2020-Q4"), tool.period_days("2020-02"), tool.period_days("2020-Q5"), tool.year_before("2020-Q1"), tool.year_before("2020-02")),
      (("2020-01-01", "2020-12-31"), ("2020-10-01", "2020-12-31"), ("2020-02-01", "2020-02-29"), None, "2019-Q1", "2019-02"))
check("N42", "the kind of a series, from its unit, its description and its code",
      tuple(tool.kind_of_series(unit, what, series) for unit, what, series in (
          ("percent of GDP", "credit", ""), ("percent a year", "central bank policy rate", ""), ("units of the currency for one U.S. dollar", "exchange rate", ""), ("index", "consumer prices, index", ""),
          ("chained dollars", "real disposable personal income", ""), ("dollars a week at the prices of the index's base year", "the same earnings made real: nominal x 100 / PCE price index of the quarter", ""),
          ("index", "PCE price index, mean of the three months of the quarter", ""), ("the currency of the economy", "whole GDP at constant prices in the currency of the economy", ""),
          ("millions of dollars", "candidate 3, part: GDP, current dollars (millions at an annual rate)", ""), ("see the series code", "gross disposable income of households", "Q.Y.USA.S1M.S1.D.B6G._Z._Z.XDC.S.V.N.T0801"),
          ("see the series code", "average annual wages (OECD)", "X"), ("dollars a week", "usual weekly earnings", ""))),
      ("share of GDP", "rate", "exchange rate", "price index", "level at constant prices", "level at constant prices", "price index", "level at constant prices", "level at current prices", "level at current prices",
       "level, prices not classified", "level at current prices"))
manifest_text = "| # | Folder and file | Bytes | Source | Address | Type found | Screening | Terms | Who | When (local) | SHA-256 |\n|---|---|---|---|---|---|---|---|---|---|---|\n| 1 | `BEA/NipaDataM.txt` | 1 | BEA | https://x | plain text | passed | t | AI | 2026-11-25 16:32 | `aa` |\n"
check("N43", "the day a file was downloaded: the date in its name, else its row of the manifest, else nothing",
      (tool.fetched_on("WEO debt (2026-11-30).xml", {}), tool.fetched_on("NipaDataM.txt", tool.dates_of_files(manifest_text)), tool.fetched_on("unknown.csv", {})), ("2026-11-30", "2026-11-25", ""))


def economy_row(period: str, value: str, unit: str = "percent of GDP", what: str = "credit", series: str = "S1", economy: str = "US", measure: str = "E01") -> dict:
    return {"measure": measure, "what_it_is": what, "economy": economy, "area_code_of_the_source": economy, "source": "made up", "series": series, "frequency": "year", "period": period, "value": value, "unit": unit, "file": "made up (2026-11-30).csv"}


debt = tool.series_rows([economy_row("2017", "50.0"), economy_row("2018", "53.5"), economy_row("2020", "60.0")], INDEXES, {})
check("N44", "a share of GDP changes by a difference in percentage points; a year without the year before on file has no change",
      ([row["change_from_a_year_before"] for row in debt], debt[1]["change_is"], debt[1]["period_first_day"], debt[1]["period_last_day"], debt[1]["kind_of_series"], debt[1]["fetched_on"], debt[1]["period_basis"]),
      (["", "3.500000", ""], "a difference in percentage points", "2018-01-01", "2018-12-31", "share of GDP", "2026-11-30", "the period as named"))
check("N47", "the reporting year in the notes of the IMF's file: the months and the rule of filing; the days of a fiscal year by each rule; no days without a rule or for January to December",
      (tool.reporting_year_of({"START_END_MONTHS_OF_REPORTING_YEAR": "April/March", "METHODOLOGY_NOTES": "Reporting in calendar year: No, Fiscal year data are mapped to calendar year as follows: FY(t/t+1) = CY(t). More."}),
       tool.reporting_year_of({"METHODOLOGY_NOTES": "x FY(t-1/t)=CY(t) y"}), tool.reporting_year_of({}), tool.fiscal_year_days(2020, "April/March", "FY(t/t+1) = CY(t)"), tool.fiscal_year_days(2020, "April/March", "FY(t-1/t) = CY(t)"),
       tool.fiscal_year_days(2020, "October/September", "FY(t-1/t) = CY(t)"), tool.fiscal_year_days(2020, "April/March", ""), tool.fiscal_year_days(2020, "January/December", "FY(t/t+1) = CY(t)"), tool.fiscal_year_days(2020, "sometime", "FY(t/t+1) = CY(t)")),
      (("April/March", "FY(t/t+1) = CY(t)"), ("", "FY(t-1/t) = CY(t)"), ("", ""), ("2020-04-01", "2021-03-31"), ("2019-04-01", "2020-03-31"), ("2019-10-01", "2020-09-30"), None, None, None))
weo = [dict(economy_row("2019", "60.0", economy="IN"), file="WEO made up.xml", area_code_of_the_source="IND"), dict(economy_row("2020", "70.0", economy="IN"), file="WEO made up.xml", area_code_of_the_source="IND")]
by_rule = tool.series_rows(weo, INDEXES, {}, {"WEO made up.xml": {"IND": ("April/March", "FY(t/t+1) = CY(t)")}})
no_rule = tool.series_rows(weo, INDEXES, {}, {"WEO made up.xml": {"IND": ("April/March", "")}})
check("N48", "a yearly value of a source whose year is a fiscal year: with the rule of filing the days are those of the fiscal year; without it the days of the calendar year are shown and the basis says that they may be off; the change is taken as before",
      (by_rule[1]["period_first_day"], by_rule[1]["period_last_day"], by_rule[1]["period_basis"], no_rule[1]["period_first_day"], no_rule[1]["period_basis"].startswith("a fiscal year April/March; the file does not say"), by_rule[1]["change_from_a_year_before"]),
      ("2020-04-01", "2021-03-31", "a fiscal year April/March, which the source files under this calendar year by its rule FY(t/t+1) = CY(t)", "2020-01-01", True, "10.000000"))
income = tool.series_rows([economy_row("2017", "1000", "dollars a week", "usual weekly earnings", measure="E07"), economy_row("2018", "1100", "dollars a week", "usual weekly earnings", measure="E07")], INDEXES, {})
check("N45", "a level at current prices: the relative change is 10 percent, the real change 0 with prices up by 10 percent; the interpolated month of the index is named",
      (income[1]["change_from_a_year_before"], income[1]["real_change_from_a_year_before"], income[1]["price_index_of_the_economy"], income[1]["price_index_months_interpolated"], income[0]["change_from_a_year_before"]),
      ("0.100000", "0.000000", "BIS, area US", "2018-10", ""))
real = tool.series_rows([economy_row("2017", "200", "chained dollars", "real income", measure="E03"), economy_row("2018", "210", "chained dollars", "real income", measure="E03")], INDEXES, {})
check("N46", "a level at constant prices gets the relative change and no real change of its own", (real[1]["change_from_a_year_before"], real[1]["real_change_from_a_year_before"], real[1]["kind_of_series"]), ("0.050000", "", "level at constant prices"))

# ---------------------------------------------------------------- the two commands on made-up files
folder = Path(tempfile.mkdtemp(prefix="non-material changes test "))
try:
    (folder / "downloads" / "BIS").mkdir(parents=True)
    for kind in ("end of month", "average"):
        with open(folder / "downloads" / "BIS" / f"exchange rates by the month {kind} all areas (made up).csv", "w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["FREQ", "REF_AREA", "CURRENCY", "TIME_PERIOD", "OBS_VALUE"])
            writer.writerows([["M", "CA", "CAD", month, "1.25"] for month in months(2016, 2019)] + [["M", "US", "USD", month, "1"] for month in months(2016, 2019)])
    with open(folder / "downloads" / "BIS" / "consumer prices by the month index all areas (made up).csv", "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["FREQ", "REF_AREA", "UNIT_MEASURE", "TIME_PERIOD", "OBS_VALUE"])
        writer.writerows([["M", "US", "628", month, "NaN" if month == "2018-10" else str(value)] for month, value in US_INDEX.items()] + [["M", "CA", "628", month, str(value)] for month, value in CA_INDEX.items()])
    with open(folder / "table.tsv", "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(ROWS + SWITCH[:2])
    with gzip.open(folder / "items.tsv.gz", "wt", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["company_number", "fiscal_year_end", "item", "value", "unit", "taxonomy", "tag", "method", "date_filed", "form", "note", "report", "period_start"])
        for company, table in (("1", ITEMS), ("2", SWITCH_ITEMS)):
            for end, found in table.items():
                for name, (unit, taxonomy, tag, method, start) in found.items():
                    if (company, end) != ("2", "2020-06-30"):
                        writer.writerow([company, end, name, "1.00", unit, taxonomy, tag, method, "", "10-K", "", "R", start])
    (folder / "comparatives").mkdir()
    with gzip.open(folder / "comparatives" / COMPARATIVES.PAIRS_NAME, "wt", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COMPARATIVES.PAIR_COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for end, found in PAIRS.items():
            for name, cells in found.items():
                writer.writerow({"company_number": "1", "fiscal_year_end": end, "report": "R", "item": name, "method": "read", "method_of_the_year_before": "read", **cells})
    with gzip.open(folder / "comparatives" / COMPARATIVES.LEASES_NAME, "wt", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(COMPARATIVES.LEASE_COLUMNS)
        writer.writerows([["1", "2019-12-31", "R19", name, f"{value:.2f}", "USD", "us-gaap", "T"] for name, value in LEASES["2019-12-31"].items()])
    with open(folder / "comparatives" / COMPARATIVES.RULES_NAME, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(COMPARATIVES.RULE_COLUMNS)
        writer.writerows([["1", rule, end, "R", "", "T"] for rule, end in RULES.items()])
    (folder / "settings.tsv").write_text(SETTINGS_TEXT, encoding="utf-8")
    common = ["--settings", str(folder / "settings.tsv"), "--out-folder", str(folder / "out"), "--downloads", str(folder / "downloads")]
    arguments = ["companies", "--company-table", str(folder / "table.tsv"), "--item-values", str(folder / "items.tsv.gz"), "--comparatives-folder", str(folder / "comparatives")] + common
    saved = sys.stdout
    sys.stdout = io.StringIO()
    try:
        first, second = tool.main(arguments), tool.main(arguments)
        (folder / "bad settings.tsv").write_text(SETTINGS_TEXT.replace("2017", "1980"), encoding="utf-8")
        third = tool.main(["companies", "--company-table", str(folder / "table.tsv"), "--item-values", str(folder / "items.tsv.gz"), "--comparatives-folder", str(folder / "comparatives"),
                           "--settings", str(folder / "bad settings.tsv"), "--out-folder", str(folder / "out 2"), "--downloads", str(folder / "downloads")])
    finally:
        sys.stdout = saved
    with open(folder / "out" / tool.ADJUSTED_NAME, encoding="utf-8", newline="") as handle:
        written = list(csv.DictReader(handle, delimiter="\t"))
    record = json.loads((folder / "out" / tool.COMPANY_RECORD_NAME).read_text(encoding="utf-8"))
    legend = (folder / "out" / tool.LEGEND_NAME).read_text(encoding="utf-8").splitlines()
    check("N40", "the command companies: one row for each row of the company table in its order, the columns of the program, the rows of company 1 equal the function's, the month that the file marks as missing is interpolated and flagged, "
                 "the record holds no lease ratio any more, a second run without --overwrite is refused, and bad settings are refused before anything is written",
          (first, second, third, [(row["company_number"], row["fiscal_year_end"]) for row in written], list(written[0]) == list(tool.OUTPUT_COLUMNS), written[:3] == OUT, "lease ratio" in record,
           record["price_index_months_interpolated_by_area"], (folder / "out 2").exists(), len(legend) == len(tool.LEGEND) + 1),
          (0, 2, 2, [("1", "2017-12-31"), ("1", "2018-12-31"), ("1", "2019-12-31"), ("2", "2017-12-31"), ("2", "2018-12-31")], True, True, False, {"US": ["2018-10"]}, False, True))
    with open(folder / "economy.tsv", "w", encoding="utf-8", newline="") as handle:
        rows = [economy_row("2017", "50.0"), economy_row("2018", "53.5"), economy_row("2017", "1000", "dollars a week", "usual weekly earnings", "S2", measure="E07"), economy_row("2018", "1100", "dollars a week", "usual weekly earnings", "S2", measure="E07")]
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    arguments = ["economies", "--economy-table", str(folder / "economy.tsv"), "--manifest", str(folder / "no manifest.md")] + common
    sys.stdout = io.StringIO()
    try:
        first, second = tool.main(arguments), tool.main(arguments)
    finally:
        sys.stdout = saved
    with open(folder / "out" / tool.ECONOMY_NAME, encoding="utf-8", newline="") as handle:
        written = list(csv.DictReader(handle, delimiter="\t"))
    check("N41", "the command economies: one row for each row of the economy table in its order, with the columns of the program; the changes as the function gives them; a second run without --overwrite is refused",
          (first, second, list(written[0]) == list(tool.ECONOMY_COLUMNS), [row["change_from_a_year_before"] for row in written], written[3]["real_change_from_a_year_before"], written[3]["price_index_months_interpolated"]),
          (0, 2, True, ["", "3.500000", "", "0.100000"], "0.000000", "2018-10"))
finally:
    shutil.rmtree(folder)

if plant:
    check("N99", "PLANTED: this test expects a wrong value on purpose", tool.days_counted("2018-01-01", "2018-12-31"), 0)
failed = 0
for identifier, what, found, expected in sorted(results):
    ok = found == expected
    failed += not ok
    print(f"{identifier} | {what} | {found} | {expected} | {'pass' if ok else 'FAIL'}")
print(f"tests | {len(results)} | failed | {failed}")
sys.exit(1 if failed else 0)
