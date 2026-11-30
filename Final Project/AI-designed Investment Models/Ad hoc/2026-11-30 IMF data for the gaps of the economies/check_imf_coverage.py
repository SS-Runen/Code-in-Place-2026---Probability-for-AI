#!/usr/bin/env python3
"""Checks the counts of `imf_coverage.py` by counting them anew from the IMF's files and the coverage tables. Written by the AI (Claude Fable 5.2) on 2026-11-30.

It loads neither `imf_coverage.py` nor the project's reader of such files: the files are read with patterns of text, and every count is made here.
  N01 to N04  covered economies with enough of a series: government debt (WEO, actual years), private debt (GDD), real GDP by the quarter, real private consumption by the quarter
  N05 to N07  economies outside coverage in the three groups of the analysis
  N08         companies processed with a profit figure in the first of the three groups
  N09         two single values of the table: real GDP quarters of China, real private consumption quarters of the Philippines
"Stated" is what `record.json` and `IMF series by home economy.tsv` hold. Both are of 09:44 on 2026-11-30, before the student widened the coverage (decision record, entry 413); so this check counts against the coverage tables of 2026-11-27,
which are kept in a folder whose name says superseded (COVERAGE_OF_THE_ANALYSIS below), and not against the coverage in force. `--plant-error N05` makes the recounted value of that id wrong, to show that the check can fail.
Output: one labelled line per id. Exit code 1 if a check fails.
"""
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
IMF = PROJECT / "Data downloads" / "IMF"
COVERAGE_OF_THE_ANALYSIS = PROJECT / "Processed data" / "Collection coverage, as limited on 2026-11-27 16.03 with 16,103 companies (superseded 2026-11-30, widened by the student's decision of 09.57)"
PLANT = sys.argv[sys.argv.index("--plant-error") + 1] if "--plant-error" in sys.argv else ""
YEARS = [str(year) for year in range(2010, 2026)]
QUARTERS = [f"{year}-Q{quarter}" for year in range(2010, 2026) for quarter in range(1, 5)]
MONTHS = [f"{year}-M{month:02d}" for year in range(2010, 2026) for month in range(1, 13)]


def table(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def series_of(pattern: str):
    """Yields ({attribute: value} of a series line, {period: value text}) for every series of the file."""
    text = next(IMF.glob(pattern)).read_text(encoding="utf-8")
    for match in re.finditer(r"<Series ([^>]*?)(/>|>(.*?)</Series>)", text, re.S):
        yield dict(re.findall(r'(\w+)="([^"]*)"', match.group(1))), dict(re.findall(r'<Obs TIME_PERIOD="([^"]+)" OBS_VALUE="([^"]+)"', match.group(3) or ""))


two_letters = {entry["id"]: entry["iso2Code"] for entry in json.loads((PROJECT / "Data downloads" / "World Bank" / "countries.json").read_text(encoding="utf-8"))[1] if entry.get("region", {}).get("value") != "Aggregates"}
two_letters.update({"TWN": "TW", "G163": "XM"})
weo_text = next(IMF.glob("WEO general government*")).read_text(encoding="utf-8")
latest = {}
for group in re.finditer(r'<Group\b((?:[^>"]|"[^"]*")*)>', weo_text):
    area, stated_year = re.search(r'\bCOUNTRY="(\w+)"', group.group(1)), re.search(r'\bLATEST_ACTUAL_ANNUAL_DATA="[^"0-9]*(\d{4})', group.group(1))
    if area and stated_year:
        latest[area.group(1)] = stated_year.group(1)
most: dict[tuple[str, str], int] = defaultdict(int)  # (economy, kind of series) -> the largest number of periods of the window that one series of that kind has
for about, values in series_of("WEO general government*"):
    economy = two_letters.get(about.get("COUNTRY", ""))
    if economy:
        most[(economy, "government debt")] = max(most[(economy, "government debt")], sum(1 for year in YEARS if year in values and year <= latest.get(about["COUNTRY"], "")))
for about, values in series_of("Global Debt Database_*"):
    economy = two_letters.get(about.get("COUNTRY", ""))
    if economy and about.get("INDICATOR") == "F3T4_PS_POGDP_PT":
        most[(economy, "private debt")] = max(most[(economy, "private debt")], sum(1 for year in YEARS if year in values))
for pattern in ("quarterly accounts_ all areas_ GDP*", "quarterly accounts_ all areas_ private consumption*"):
    for about, values in series_of(pattern):
        economy = two_letters.get(about.get("COUNTRY", ""))
        kind = "gdp" if about.get("INDICATOR") == "B1GQ" else "consumption" if about.get("INDICATOR") in ("P3_S14", "P3_S1M", "P3_PS") else ""
        if economy and kind and about.get("PRICE_TYPE") == "Q" and about.get("TYPE_OF_TRANSFORMATION") == "XDC":
            most[(economy, kind)] = max(most[(economy, kind)], sum(1 for quarter in QUARTERS if quarter in values))
for about, values in series_of("consumer price index_*"):
    economy = two_letters.get(about.get("COUNTRY", ""))
    if economy and about.get("COICOP_1999") == "_T" and about.get("TYPE_OF_TRANSFORMATION") == "IX" and about.get("FREQUENCY") == "M":
        most[(economy, "prices")] = max(most[(economy, "prices")], sum(1 for month in MONTHS if month in values))

economies = [row for row in table(COVERAGE_OF_THE_ANALYSIS / "economies.tsv") if len(row["home_economy"]) == 2]
covered = [row["home_economy"] for row in economies if row["covered"] == "yes"]
outside = [row["home_economy"] for row in economies if row["covered"] != "yes"]
processed = Counter(row["home_economy"] for row in table(COVERAGE_OF_THE_ANALYSIS / "companies.tsv") if row["processed"] == "yes" and row["profit_figure"] == "yes")


def debt(economy: str) -> bool:
    return most[(economy, "government debt")] >= 12 and most[(economy, "private debt")] >= 12


def quarterly(economy: str) -> bool:
    return most[(economy, "gdp")] >= 48 and most[(economy, "consumption")] >= 48


first = [economy for economy in outside if quarterly(economy) and most[(economy, "prices")] >= 144 and debt(economy)]
second = [economy for economy in outside if economy not in first and most[(economy, "prices")] >= 144 and debt(economy)]
record = json.loads((HERE / "record.json").read_text(encoding="utf-8"))["counts"]
rows = {row["home_economy"]: row for row in table(HERE / "IMF series by home economy.tsv")}
GROUPS = ("outside coverage, IMF has output and spending by the quarter, prices by the month and both debt series by the year", "outside coverage, IMF has prices by the month and both debt series by the year, not both quarterly series", "outside coverage, neither")
checks = [
    ("N01", "covered economies with 12 or more actual years of government debt (WEO)", sum(1 for economy in covered if most[(economy, "government debt")] >= 12), record["covered economies with WEO government debt, 12 or more actual years"]),
    ("N02", "covered economies with 12 or more years of private debt (GDD)", sum(1 for economy in covered if most[(economy, "private debt")] >= 12), record["covered economies with GDD private debt, 12 or more years"]),
    ("N03", "covered economies with 48 or more quarters of real GDP", sum(1 for economy in covered if most[(economy, "gdp")] >= 48), record["covered economies with QNEA real GDP, 48 or more quarters"]),
    ("N04", "covered economies with 48 or more quarters of real private consumption", sum(1 for economy in covered if most[(economy, "consumption")] >= 48), record["covered economies with QNEA real private consumption, 48 or more quarters"]),
    ("N05", "economies outside coverage with both quarterly series, monthly prices and both yearly debt series", len(first), record[GROUPS[0]]["economies"]),
    ("N06", "economies outside coverage with monthly prices and both yearly debt series, not both quarterly series", len(second), record[GROUPS[1]]["economies"]),
    ("N07", "economies outside coverage with neither", len(outside) - len(first) - len(second), record[GROUPS[2]]["economies"]),
    ("N08", "companies processed with a profit figure in the economies of N05", sum(processed[economy] for economy in first), record[GROUPS[0]]["companies_processed_with_a_profit_figure"]),
    ("N09", "real GDP quarters of China; real private consumption quarters of the Philippines", (most[("CN", "gdp")], most[("PH", "consumption")]),
     (int(rows["CN"]["qnea_real_gdp_quarters_of_64"]), int(rows["PH"]["qnea_real_household_consumption_quarters_of_64"]))),
]
failed = 0
for identifier, what, counted, stated in checks:
    if identifier == PLANT:
        counted = counted + 1 if isinstance(counted, int) else tuple(value + 1 for value in counted)
    ok = counted == stated
    failed += not ok
    print(f"{identifier} | {what} | counted {counted} | stated {stated} | {'pass' if ok else 'FAIL'}")
print(f"checks | {len(checks)} | failed | {failed}")
sys.exit(1 if failed else 0)
