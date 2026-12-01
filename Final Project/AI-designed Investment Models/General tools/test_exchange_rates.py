#!/usr/bin/env python3
"""Tests of `exchange_rates.py` on made-up rates (SIMULATED; no value comes from a downloaded file). Written by the AI (Claude Fable 5.2) on 2026-12-01 (decision record, entry 470).
Each line: test id | what is tested | value found | value expected | pass or FAIL. The last line counts the tests and the failures. Exit code 1 if a test fails.
X08 writes two made-up files into a temporary folder, which is removed at the end. With `--plant-error` one expected value is made wrong, to show that the tests can fail.
"""
import importlib.util
import shutil
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("exchange_rates", TOOLS / "exchange_rates.py")
tool = importlib.util.module_from_spec(spec)
sys.modules["exchange_rates"] = tool
spec.loader.exec_module(tool)

PLANT = "--plant-error" in sys.argv
row = lambda area, currency, month, value: {"REF_AREA": area, "CURRENCY": currency, "TIME_PERIOD": month, "OBS_VALUE": value}
ROWS = [row("CA", "CAD", "2020-01", "1.30"), row("CA", "CAD", "2020-02", "1.40"), row("CA", "CAD", "1969-12", "1.50"), row("CA", "CAD", "2020-03", "NaN"),   # 1969-12: the month before FIRST_MONTH (1998-12 until 2026-12-01, when the bound was 1999-01)
        row("XM", "EUR", "2020-01", "0.90"), row("XM", "EUR", "2020-02", "0.80"), row("LT", "EUR", "2020-01", "3.11"),                 # a member's series holds other numbers; the euro area's is used
        row("BF", "XOF", "2020-01", "590"), row("SN", "XOF", "2020-01", "590"), row("BF", "XOF", "2020-02", "600"), row("SN", "XOF", "2020-02", "610"),   # two areas agree in January and not in February
        row("AU", "AUD", "2020-01", "1.45"), row("KI", "AUD", "2020-01", "1.46"), row("JP", "JPY", "2020-01", "0"), row("JP", "JPY", "2020-02", "110")]
SERIES = tool.series_of(ROWS)
RATES = {tool.END: SERIES, tool.AVERAGE: SERIES}
results = []


def check(identifier: str, what: str, found, expected) -> None:
    results.append((identifier, what, found, expected))


def close(first, second) -> bool:
    return first is not None and second is not None and abs(first - second) <= 1e-12 * max(1.0, abs(first), abs(second))


check("X01", "one series for each currency: a single area; the euro area and not a member state; a shared currency only in the months in which its areas agree; the area named for the Australian dollar; no month before the first month kept, no value that is not above zero, no NaN",
      (SERIES["CAD"], SERIES["EUR"], SERIES["XOF"], SERIES["AUD"], SERIES["JPY"]), ({"2020-01": 1.30, "2020-02": 1.40}, {"2020-01": 0.90, "2020-02": 0.80}, {"2020-01": 590.0}, {"2020-01": 1.45}, {"2020-02": 110.0}))
check("X02", "the dollar has the rate 1 in every month without a series; a currency or a month that is not on file has none", (tool.rate_of(SERIES, "USD", "1850-01"), tool.rate_of(SERIES, "CAD", "2020-01"), tool.rate_of(SERIES, "CAD", "2021-01"), tool.rate_of(SERIES, "XXX", "2020-01")), (1.0, 1.30, None, None))
check("X03", "the month end nearest to a date: the last day of a month; two days before a month end; two days after one; the 15th; the 16th; the first days of January",
      [tool.nearest_month_end(day) for day in ("2016-12-31", "2012-09-29", "2021-10-02", "2020-01-15", "2020-01-16", "2021-01-03")], ["2016-12", "2012-09", "2021-09", "2019-12", "2020-01", "2020-12"])
year = tool.months_of("2020-01-01", "2020-12-31")
weeks = tool.months_of("2018-12-30", "2019-12-28")
check("X04", "the months of a period with the days of the period in each: a calendar year of 366 days; a year of 52 weeks that begins on December 30 and ends on December 28; one day",
      (len(year), sum(days for _month, days in year), year[1], weeks[0], weeks[-1], sum(days for _month, days in weeks), tool.months_of("2020-02-29", "2020-02-29")), (12, 366, ("2020-02", 29), ("2018-12", 2), ("2019-12", 28), 364, [("2020-02", 1)]))
try:
    tool.months_of("2020-02-02", "2020-02-01")
    backwards = "accepted"
except ValueError:
    backwards = "refused"
check("X05", "a period that ends before it begins is refused", backwards, "refused")
at = tool.factor_at(RATES, "EUR", "USD", "2020-01-31")
check("X06", "a value at a date, from euros into dollars: divided by the euros for one dollar at the nearest month end; the text names the month and both rates; no factor where a rate is missing",
      (close(at[0], 1 / 0.90), at[1], tool.factor_at(RATES, "EUR", "USD", "2020-03-31"), tool.factor_at(RATES, "XXX", "USD", "2020-01-31")), (True, "rates of the end of 2020-01: 0.9 EUR and 1 USD for one U.S. dollar", None, None))
over = tool.factor_over(RATES, "CAD", "USD", "2020-01-01", "2020-02-29")
check("X07", "a value of a period, from Canadian dollars into dollars: each month's share of the days times that month's rate; no factor where a month's rate is missing",
      (close(over[0], 31 / 60 / 1.30 + 29 / 60 / 1.40), "2 months 2020-01 to 2020-02" in over[1], tool.factor_over(RATES, "CAD", "USD", "2020-01-01", "2020-03-31")), (True, True, None))
check("X08", "from one currency into another through the dollar: Canadian dollars into euros at a date; the same currency is left as it is; a value that cannot be converted gives None",
      (close(tool.convert(RATES, 130.0, "CAD", "EUR", "2020-01-31")[0], 130.0 / 1.30 * 0.90), tool.convert(RATES, 5.0, "CAD", "CAD", "2020-01-31"), tool.convert(RATES, 5.0, "CAD", "JPY", "2020-01-31")), (True, (5.0, "the same currency"), None))
there = tool.convert(RATES, 1000.0, "CAD", "EUR", "2020-02-29")[0]
check("X09", "there and back at the same date gives the value again", close(tool.convert(RATES, there, "EUR", "CAD", "2020-02-29")[0], 1000.0), True)
check("X10", "a value of a period from dollars into euros is the day-weighted mean of the months' rates, not the rate of the last month", close(tool.convert(RATES, 60.0, "USD", "EUR", "2020-02-29", "2020-01-01")[0], 31 * 0.90 + 29 * 0.80), True)

folder = Path(tempfile.mkdtemp(prefix="test of exchange_rates "))
try:
    header = "FREQ,REF_AREA,CURRENCY,COLLECTION,TIME_PERIOD,OBS_VALUE\n"
    (folder / "exchange rates by the month end of month all areas (2026-01-01).csv").write_text(header + "M,CA,CAD,E,2020-01,9.99\n", encoding="utf-8")
    (folder / "exchange rates by the month end of month all areas (2026-11-27).csv").write_text(header + "M,CA,CAD,E,2020-01,1.31\n", encoding="utf-8")
    (folder / "exchange rates by the month average all areas (2026-11-27).csv").write_text(header + "M,CA,CAD,A,2020-01,1.29\n", encoding="utf-8")
    loaded = tool.load(folder)
    check("X11", "the files are read from a folder: the newest file of each kind, the rate at the end of the month and the average kept apart, and the names of the files that were read",
          (loaded[tool.END]["CAD"], loaded[tool.AVERAGE]["CAD"], [entry["file"] for entry in loaded["files"]]),
          ({"2020-01": 1.31}, {"2020-01": 1.29}, ["exchange rates by the month end of month all areas (2026-11-27).csv", "exchange rates by the month average all areas (2026-11-27).csv"]))
finally:
    shutil.rmtree(folder)
early = tool.series_of([row("CA", "CAD", f"1998-{month:02d}", "1.5") for month in range(1, 13)])
check("X12", "the 12 months of 1998 are kept (added 2026-12-01 by Claude Opus 5.5: until then the bound was 1999-01, and 9 rows of the company table in Canadian dollars had no dollar value); a value of the period 1998-01-01 to 1998-12-31 is converted",
      (len(early["CAD"]), close(tool.convert({tool.END: early, tool.AVERAGE: early}, 150.0, "CAD", "USD", "1998-12-31", "1998-01-01")[0], 100.0)), (12, True))

failed = 0
for index, (identifier, what, found, expected) in enumerate(results):
    if PLANT and index == 2:
        expected = None
    ok = found == expected
    failed += not ok
    print(f"{identifier} | {what} | {found} | {expected} | {'pass' if ok else 'FAIL'}")
print(f"tests | {len(results)} | failed | {failed}")
sys.exit(1 if failed else 0)
