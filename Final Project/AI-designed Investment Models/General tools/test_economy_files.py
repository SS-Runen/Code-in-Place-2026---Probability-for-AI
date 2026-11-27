#!/usr/bin/env python3
"""Tests of `economy_files.py` on made-up files (SIMULATED; no value comes from a downloaded file). Written by the AI (Claude Fable 5.2) on 2026-11-27.

The made-up files are written into a temporary folder of the system, which Python removes at the end. Prints labels and data only.
With `--plant-error` one expected value is made wrong, to show that the tests can fail.
"""
import json
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import economy_files as E  # noqa: E402

PLANT = "--plant-error" in sys.argv


def refused(function, *arguments) -> str:
    """Return the name of the error a call raises, or 'no error'."""
    try:
        function(*arguments)
    except Exception as error:  # the test wants the kind of any refusal
        return type(error).__name__
    return "no error"


with tempfile.TemporaryDirectory() as folder_name:
    folder = Path(folder_name)
    (folder / "countries.json").write_text(json.dumps([{"page": 1}, [
        {"id": "AAA", "iso2Code": "AA", "name": "Simulated land", "region": {"value": "Region one "}, "incomeLevel": {"value": "High income"}},
        {"id": "GRP", "iso2Code": "ZG", "name": "Simulated group", "region": {"value": "Aggregates"}, "incomeLevel": {"value": "Aggregates"}}]]), encoding="utf-8")
    (folder / "indicator.json").write_text(json.dumps([{"page": 1}, [
        {"countryiso3code": "AAA", "date": "2010", "value": 1.5}, {"countryiso3code": "AAA", "date": "2011", "value": None}, {"countryiso3code": "AAA", "date": "2012", "value": 3}]]), encoding="utf-8")
    (folder / "bis.csv").write_text("FREQ,BORROWERS_CTY,TIME_PERIOD,OBS_VALUE\nQ,AA,2010-Q1,40.5\nQ,AA,2010-Q2,NaN\nQ,AA,2010-Q3,41\nQ,BB,2010-Q1,7\n", encoding="utf-8")
    (folder / "bis two series.csv").write_text("FREQ,BORROWERS_CTY,TIME_PERIOD,OBS_VALUE\nQ,AA,2010-Q1,40.5\nQ,AA,2010-Q1,99\n", encoding="utf-8")
    (folder / "bea.txt").write_text('%SeriesCode,Period,Value\nS1,2010M01,"1,234.5"\nS1,2010M02,"1,300"\nS2,2010M01,7\nS1,2010Q1,5\n', encoding="utf-8")
    (folder / "register.txt").write_text('%SeriesCode,SeriesLabel,MetricName,CalculationType,DefaultScale\nS1,"Simulated income","Chained Dollars","Level",-6\n', encoding="utf-8")
    with zipfile.ZipFile(folder / "factors.zip", "w") as archive:
        archive.writestr("factors.csv", "This file is simulated.\n\n,Mkt-RF,SMB,HML,RF\n201001,  -3.36,   0.40,   0.43,   0.00\n201002,   3.40,   1.19,   3.23,   0.01\n\n Annual Factors: January-December \n,Mkt-RF,SMB,HML,RF\n  2010,  17.37,  14.15,  -5.15,   0.12\n")
    countries = E.world_bank_countries(folder / "countries.json")
    indicator = E.world_bank_values(folder / "indicator.json")
    bis = E.bis_values(folder / "bis.csv", "BORROWERS_CTY")
    bea = E.bea_monthly_values(folder / "bea.txt", {"S1"})
    factors = E.french_monthly_factors(folder / "factors.zip")
    quarters = E.periods_between("quarter", 2010, 2011)
    CASES = [
        ("E01", "groups of countries are left out of the list", sorted(countries), ["AA"]),
        ("E02", "a country's entry", countries["AA"], {"iso3": "AAA", "name": "Simulated land", "region": "Region one", "income": "High income"}),
        ("E03", "a year without a value is left out", indicator, {"AAA": {"2010": 1.5, "2012": 3.0}}),
        ("E04", "BIS: NaN is left out, areas kept apart", bis, {"AA": {"2010-Q1": 40.5, "2010-Q3": 41.0}, "BB": {"2010-Q1": 7.0}}),
        ("E05", "BIS: two values for one area and period are refused", refused(E.bis_values, folder / "bis two series.csv", "BORROWERS_CTY"), "ValueError"),
        ("E06", "BEA: months of the series asked, thousands commas removed, quarters not taken", bea, {"S1": {"2010-01": 1234.5, "2010-02": 1300.0}}),
        ("E07", "BEA: label of a series", E.bea_series_labels(folder / "register.txt", {"S1"}), {"S1": {"label": "Simulated income", "metric": "Chained Dollars", "calculation": "Level"}}),
        ("E08", "factors: the monthly block only", sorted(factors), ["2010-01", "2010-02"]),
        ("E09", "factors: values of a month", factors["2010-02"], {"Mkt-RF": 3.4, "SMB": 1.19, "HML": 3.23, "RF": 0.01}),
        ("E10", "periods: eight quarters in two years, in order", (len(quarters), quarters[0], quarters[-1]), (8, "2010-Q1", "2011-Q4")),
        ("E11", "periods: months", E.periods_between("month", 2010, 2010)[:2] + E.periods_between("month", 2010, 2010)[-1:], ["2010-01", "2010-02", "2010-12"]),
        ("E12", "percent change over one period, gaps left out", E.percent_change({"2010": 100.0, "2011": 110.0, "2013": 121.0}, ["2010", "2011", "2012", "2013"], 1), {"2011": 10.000000000000009}),
        ("E13", "difference over four periods", E.difference({"2010-Q1": 40.0, "2011-Q1": 43.5}, quarters, 4), {"2011-Q1": 3.5}),
        ("E14", "yearly mean needs all four quarters", (E.yearly_mean_of_quarters({"2010-Q1": 1.0, "2010-Q2": 2.0, "2010-Q3": 3.0, "2010-Q4": 6.0}, "2010"), E.yearly_mean_of_quarters({"2010-Q1": 1.0}, "2010")), (3.0, None)),
        ("E15", "an unknown kind of period is refused", refused(E.periods_between, "week", 2010, 2010), "ValueError"),
    ]
failed = 0
for index, (identifier, what, got, expected) in enumerate(CASES):
    if PLANT and index == 2:
        expected = {"AAA": {"2010": 1.5}}
    ok = got == expected
    failed += not ok
    print(f"{identifier} | {what} | {got!r} | {expected!r} | {'pass' if ok else 'FAIL'}")
print(f"tests | {len(CASES)} | failed | {failed}")
sys.exit(1 if failed else 0)
