#!/usr/bin/env python3
"""Counts for the student's two questions of 15:40:25 on 2026-12-02 (decision record, entry 522): whether the models can tell an economy value that is truly zero from one
that was not found, and which data on disk serve the adjustments for non-material changes. Written by the AI (Claude Opus 5.5) on 2026-12-02. It reads files and writes nothing.

What it counts (every count names its set; "covered" economies and companies are those of `Processed data/Collection coverage/economies.tsv`, training and test sides together):
  Z1  the long table `Processed data/Tables of measures/economy measures.tsv`: for each measure code (E01 to E07, and S for the series kept beside the measures), its rows, rows with an
      empty value, rows whose value is 0, and rows whose value is not a number
  Z2  the rows of the long table whose value is 0, by source, series and economy, with their first and last period
  Z3  the three tables in columns that `General tools/build_measure_tables.py columns` writes: empty cells and cells holding 0, for each column of values
  Z4  the 24 quarters of 2010 to 2015 in which the World Bank's quarterly public-sector debt series for Israel holds 0, beside the IMF's and the BIS's values of E01 for Israel in those years
  D1  covered economies with the BIS's consumer price index (measure code S) for every month of 2010-01 to 2025-12, and the covered economies without it, with their covered companies
  D2  for each covered economy without the BIS's index: whether the IMF's consumer price file on disk holds a series for it (by its three-letter code, from the World Bank's list of countries)
  D3  rows of `Processed data/Commitments/tag catalogue.tsv` (tags of the SEC's file of tagged facts on disk) for operating leases: the companies that use each tag in annual reports
Bounds: the long table (about 200,000 rows) and the tag catalogue are read row by row; the IMF's file (about 4 MB) is read whole once; the counts kept are small dictionaries.
Run from the variant folder:  python -I -B "Ad hoc/2026-12-02 Economy zeros and the data for non-material changes/count_economy_zeros_and_data_on_disk.py"
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

VARIANT = Path(__file__).resolve().parent.parent.parent
TABLES = VARIANT / "Processed data" / "Tables of measures"
LONG = TABLES / "economy measures.tsv"
WIDE = ("debt measures in columns, by the quarter.tsv", "debt measures in columns, by the year.tsv")
ECONOMIES = VARIANT / "Processed data" / "Collection coverage" / "economies.tsv"
COUNTRIES = VARIANT / "Data downloads" / "World Bank" / "countries.json"
IMF_CPI = VARIANT / "Data downloads" / "IMF" / "consumer price index_ all items_ all areas_ by the month from 2009 (2026-11-30).xml"
TAGS = VARIANT / "Processed data" / "Commitments" / "tag catalogue.tsv"
LEASE_TAGS = ("OperatingLeaseLiability", "LesseeOperatingLeaseLiabilityPaymentsDue", "OperatingLeaseWeightedAverageDiscountRatePercent", "OperatingLeasesFutureMinimumPaymentsDue")
WORLD_BANK_DEBT = "DP.DOD.DECT.CR.GG.Z1"
MAX_XML_BYTES = 20_000_000
csv.field_size_limit(10_000_000)


def kind_of(text: str | None) -> str:
    """'empty', 'zero', 'number' or 'not a number' for the text of a cell. Pure."""
    if text is None or text.strip() == "":
        return "empty"
    try:
        number = float(text)
    except ValueError:
        return "not a number"
    if number != number:
        return "not a number"
    return "zero" if number == 0 else "number"


def rows(path: Path):
    with open(path, encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle, delimiter="\t")


def main() -> int:
    by_measure: dict[str, Counter] = defaultdict(Counter)
    zero_runs: dict[tuple, list[str]] = defaultdict(list)
    cpi_periods: dict[str, list[str]] = defaultdict(list)
    israel: dict[str, list[tuple[str, float]]] = defaultdict(list)
    for row in rows(LONG):
        kind = kind_of(row["value"])
        by_measure[row["measure"]][kind] += 1
        if kind == "zero":
            zero_runs[(row["measure"], row["source"], row["series"], row["economy"])].append(row["period"])
        if row["measure"] == "S" and row["source"] == "BIS" and row["what_it_is"].startswith("consumer prices, index") and kind == "number":
            cpi_periods[row["economy"]].append(row["period"])
        if row["economy"] == "IL" and row["period"][:4] in {str(year) for year in range(2010, 2016)} and (row["measure"] == "E01" or row["series"] == WORLD_BANK_DEBT):
            israel[f"{row['measure']} {row['source']} {row['series'][:30]}"].append((row["period"], float(row["value"])))
    for measure in sorted(by_measure):
        counts = by_measure[measure]
        print(f"Z1 | measure {measure} | rows {sum(counts.values())} | empty {counts['empty']} | zero {counts['zero']} | not a number {counts['not a number']}")
    in_use = [measure for measure in by_measure if measure.startswith("E")]
    print(f"Z1 | measures E01 to E07 together | rows {sum(sum(by_measure[m].values()) for m in in_use)} | zero {sum(by_measure[m]['zero'] for m in in_use)} | empty {sum(by_measure[m]['empty'] for m in in_use)}")
    for (measure, source, series, economy), periods in sorted(zero_runs.items()):
        print(f"Z2 | measure {measure} | {source} | series {series} | economy {economy} | rows with 0 {len(periods)} | first {min(periods)} | last {max(periods)}")
    for name in WIDE:
        columns: dict[str, Counter] = defaultdict(Counter)
        for row in rows(TABLES / name):
            for column, text in row.items():
                if column not in ("economy", "period"):
                    columns[column][kind_of(text)] += 1
        for column, counts in columns.items():
            print(f"Z3 | {name} | column {column} | cells {sum(counts.values())} | empty {counts['empty']} | zero {counts['zero']}")
    for label, values in sorted(israel.items()):
        numbers = [value for _period, value in values]
        print(f"Z4 | Israel 2010 to 2015 | {label} | values {len(values)} | lowest {min(numbers):.1f} | highest {max(numbers):.1f} | equal to 0 {sum(1 for value in numbers if value == 0)}")
    covered = [(row["home_economy"], int(row["companies_covered"] or 0)) for row in rows(ECONOMIES) if row["covered"] == "yes"]
    full = {economy for economy, periods in cpi_periods.items() if min(periods) <= "2010-01" and max(periods) >= "2025-12"}
    without = [(economy, companies) for economy, companies in covered if economy not in full]
    print(f"D1 | covered economies {len(covered)} | with the BIS's consumer price index for every month 2010-01 to 2025-12: {len(covered) - len(without)} | without: {len(without)}")
    print(f"D1 | covered companies (training and test sides together) {sum(c for _e, c in covered)} | in a covered economy without the BIS's index {sum(c for _e, c in without)}")
    countries = json.loads(COUNTRIES.read_text(encoding="utf-8"))[1]
    three_letters = {country["iso2Code"]: country["id"] for country in countries}
    if IMF_CPI.stat().st_size > MAX_XML_BYTES:
        print("D2 | refused | the IMF's file is larger than expected")
        return 1
    imf_series = set(re.findall(r'<Series COUNTRY="([A-Z0-9]+)"', IMF_CPI.read_text(encoding="utf-8", errors="replace")))
    for economy, companies in without:
        code = three_letters.get(economy, "?")
        print(f"D2 | {economy} ({code}) | covered companies {companies} | a series in the IMF's consumer price file on disk: {'yes' if code in imf_series else 'no'}")
    print(f"D2 | covered economies without the BIS's index that have a series in the IMF's file {sum(1 for economy, _c in without if three_letters.get(economy) in imf_series)} of {len(without)}")
    for row in rows(TAGS):
        if row["tag"] in LEASE_TAGS:
            print(f"D3 | {row['taxonomy']}:{row['tag']} | companies using it in annual reports {row['companies_using_it_in_annual_reports']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
