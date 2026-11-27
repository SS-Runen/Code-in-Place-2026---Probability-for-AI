#!/usr/bin/env python3
"""Readers of the downloaded economy files: the one place that knows the format of each file.

Written by the AI (Claude Fable 5.2) on 2026-11-27 at the student's order of 09:40 (decision record, entry 368): a pipeline with
software for the economy side, without a second copy of functions that exist. Until now each check script and each one-off script
read these files with its own lines (`Checks/check_measures_catalogue.py`, `Checks/check_rulings_follow_up.py`,
`Checks/check_stage4_sources.py`, `Ad hoc/2026-11-27 Extraction check preparation and jurisdiction scan/economy_coverage.py`).
New code reads them through this module; the older scripts are left as they were run.

Files it reads, all under `Data downloads/` and never changed:
  World Bank/countries.json and World Bank/data <indicator> 1990-2025.json     yearly values per country
  BIS/total credit_ *.csv, BIS/debt service ratio_ *.csv                        quarterly values per country, percent of GDP or of income
  BIS/exchange rates annual average all areas.csv                               yearly values per area
  BEA/NipaDataM.txt and BEA/SeriesRegister.txt                                  monthly accounts of the United States
  Kenneth French data library/F-F_Research_Data_Factors_CSV.zip                 monthly returns of the U.S. market

Every function reads its file as a stream, returns plain values, changes nothing and prints nothing. Periods are written
"2010" (a year), "2010-Q1" (a quarter) and "2010-01" (a month).

Command line:
  python -I -B economy_files.py summary [--downloads <folder>]     for each file: areas or series, periods, first and last period
Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys
import zipfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
DEFAULT_DOWNLOADS = PROJECT / "Data downloads"
MAX_ROWS = 5_000_000
MAX_JSON_BYTES = 60_000_000
MAX_ZIP_MEMBER_BYTES = 5_000_000
WORLD_BANK_INDICATORS = {
    "NY.GDP.MKTP.KD": "GDP (constant 2015 US$)", "NY.GDP.MKTP.KD.ZG": "GDP growth (annual %)", "NY.GDP.PCAP.KD": "GDP per capita (constant 2015 US$)",
    "NY.GNP.PCAP.KD": "GNI per capita (constant 2015 US$)", "NY.ADJ.NNTY.PC.KD": "Adjusted net national income per capita (constant 2015 US$)",
    "NE.CON.PRVT.KD": "Households and NPISHs final consumption expenditure (constant 2015 US$)", "NE.CON.PRVT.PC.KD": "Households and NPISHs final consumption expenditure per capita (constant 2015 US$)",
    "NE.CON.GOVT.ZS": "General government final consumption expenditure (% of GDP)", "GC.DOD.TOTL.GD.ZS": "Central government debt, total (% of GDP)",
    "FS.AST.PRVT.GD.ZS": "Domestic credit to private sector (% of GDP)", "FP.CPI.TOTL.ZG": "Inflation, consumer prices (annual %)",
    "SL.UEM.TOTL.ZS": "Unemployment, total (% of total labor force), modeled ILO estimate", "FR.INR.RINR": "Real interest rate (%)",
    "PA.NUS.FCRF": "Official exchange rate (local currency per US$, period average)",
}
BIS_FILES = {
    "credit to general government": ("BIS/total credit_ general government nominal_ all countries.csv", "BORROWERS_CTY"),
    "credit to the private non-financial sector": ("BIS/total credit_ private non-financial_ all countries.csv", "BORROWERS_CTY"),
    "credit to households": ("BIS/total credit_ households_ all countries.csv", "BORROWERS_CTY"),
    "credit to non-financial corporations": ("BIS/total credit_ non-financial corporations_ all countries.csv", "BORROWERS_CTY"),
    "debt service ratio of the private non-financial sector": ("BIS/debt service ratio_ private non-financial_ all countries.csv", "BORROWERS_CTY"),
    "exchange rate against the U.S. dollar, yearly average": ("BIS/exchange rates annual average all areas.csv", "REF_AREA"),
}


def world_bank_file(downloads: Path, indicator: str) -> Path:
    """Return the path of the downloaded file of one World Bank indicator."""
    return Path(downloads) / "World Bank" / f"data {indicator} 1990-2025.json"


def read_json(path: Path) -> object:
    """Return the content of a JSON file; a file above MAX_JSON_BYTES is refused."""
    if Path(path).stat().st_size > MAX_JSON_BYTES:
        raise ValueError(f"the file is larger than MAX_JSON_BYTES: {path}")
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def world_bank_countries(path: Path) -> dict[str, dict]:
    """Return {two-letter code: {"iso3", "name", "region", "income"}} for the countries and territories of the World Bank's list; groups of countries are left out."""
    payload = read_json(path)
    result = {}
    for entry in payload[1]:
        region = entry.get("region", {}).get("value", "").strip()
        if region == "Aggregates":
            continue
        result[entry["iso2Code"]] = {"iso3": entry["id"], "name": entry["name"], "region": region, "income": entry.get("incomeLevel", {}).get("value", "").strip()}
    return result


def world_bank_values(path: Path) -> dict[str, dict[str, float]]:
    """Return {three-letter code: {year: value}} for one indicator file; a year without a value is left out."""
    payload = read_json(path)
    values: dict[str, dict[str, float]] = {}
    for row in payload[1] or []:
        if row.get("value") is None:
            continue
        values.setdefault(row.get("countryiso3code", ""), {})[str(row["date"])] = float(row["value"])
    return values


def bis_values(path: Path, area_column: str) -> dict[str, dict[str, float]]:
    """Return {area: {period: value}} for one BIS file that holds one series per area.

    Raises ValueError if the file gives two different values for one area and period: it then holds several series per area, and a caller has to choose among them before using this function."""
    values: dict[str, dict[str, float]] = {}
    with open(path, encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle)):
            if number > MAX_ROWS:
                raise ValueError("the file has more rows than MAX_ROWS")
            text = row.get("OBS_VALUE", "")
            if text in ("", "NaN"):
                continue
            area, period, value = row.get(area_column, ""), row.get("TIME_PERIOD", ""), float(text)
            earlier = values.setdefault(area, {}).get(period)
            if earlier is not None and earlier != value:
                raise ValueError(f"two values for {area} {period} in {path}: the file holds more than one series per area")
            values[area][period] = value
    return values


def bea_monthly_values(path: Path, series_codes: set[str]) -> dict[str, dict[str, float]]:
    """Return {series code: {"YYYY-MM": value}} for the series asked, from the BEA's monthly flat file (lines "code,1967M01,"22,068"")."""
    values: dict[str, dict[str, float]] = {code: {} for code in series_codes}
    with open(path, encoding="utf-8", newline="") as handle:
        for number, cells in enumerate(csv.reader(handle)):
            if number > MAX_ROWS:
                raise ValueError("the file has more rows than MAX_ROWS")
            if len(cells) != 3 or cells[0] not in values:
                continue
            period = cells[1]
            if len(period) != 7 or period[4] != "M":
                continue
            values[cells[0]][f"{period[:4]}-{period[5:]}"] = float(cells[2].replace(",", ""))
    return values


def bea_series_labels(path: Path, series_codes: set[str]) -> dict[str, dict]:
    """Return {series code: {"label", "metric", "calculation"}} from the BEA's register of series, for the codes asked."""
    labels = {}
    with open(path, encoding="utf-8", newline="") as handle:
        for number, cells in enumerate(csv.reader(handle)):
            if number > MAX_ROWS:
                raise ValueError("the file has more rows than MAX_ROWS")
            if len(cells) >= 4 and cells[0] in series_codes:
                labels[cells[0]] = {"label": cells[1], "metric": cells[2], "calculation": cells[3]}
    return labels


def french_monthly_factors(zip_path: Path) -> dict[str, dict[str, float]]:
    """Return {"YYYY-MM": {"Mkt-RF", "SMB", "HML", "RF"}} in percent a month from Kenneth French's file; the yearly block below the monthly one is not read."""
    with zipfile.ZipFile(zip_path) as archive:
        names = [name for name in archive.namelist() if name.lower().endswith(".csv")]
        if len(names) != 1:
            raise ValueError("the archive does not hold exactly one CSV file")
        if archive.getinfo(names[0]).file_size > MAX_ZIP_MEMBER_BYTES:
            raise ValueError("the CSV in the archive is larger than MAX_ZIP_MEMBER_BYTES")
        text = archive.read(names[0]).decode("latin-1")
    factors: dict[str, dict[str, float]] = {}
    header = None
    for line in io.StringIO(text):
        cells = [cell.strip() for cell in line.strip().split(",")]
        if header is None:
            if len(cells) >= 5 and cells[0] == "" and cells[1] == "Mkt-RF":
                header = cells[1:]
            continue
        if len(cells) != len(header) + 1 or len(cells[0]) != 6 or not cells[0].isdigit():
            if factors:
                break
            continue
        factors[f"{cells[0][:4]}-{cells[0][4:]}"] = {name: float(value) for name, value in zip(header, cells[1:])}
    return factors


def periods_between(kind: str, first_year: int, last_year: int) -> list[str]:
    """Return every period of one kind ("year", "quarter" or "month") from the first to the last year, in order."""
    if kind == "year":
        return [str(year) for year in range(first_year, last_year + 1)]
    if kind == "quarter":
        return [f"{year}-Q{quarter}" for year in range(first_year, last_year + 1) for quarter in range(1, 5)]
    if kind == "month":
        return [f"{year}-{month:02d}" for year in range(first_year, last_year + 1) for month in range(1, 13)]
    raise ValueError(f"unknown kind of period: {kind}")


def percent_change(values: dict[str, float], ordered_periods: list[str], lag: int) -> dict[str, float]:
    """Return {period: percent change against the value `lag` periods earlier} for the periods of the list where both values exist and the earlier one is not zero."""
    changes = {}
    for position in range(lag, len(ordered_periods)):
        now, before = values.get(ordered_periods[position]), values.get(ordered_periods[position - lag])
        if now is not None and before is not None and before != 0:
            changes[ordered_periods[position]] = 100.0 * (now / before - 1.0)
    return changes


def difference(values: dict[str, float], ordered_periods: list[str], lag: int) -> dict[str, float]:
    """Return {period: value minus the value `lag` periods earlier} for the periods of the list where both exist (for series that are already in percent)."""
    return {ordered_periods[position]: values[ordered_periods[position]] - values[ordered_periods[position - lag]]
            for position in range(lag, len(ordered_periods)) if ordered_periods[position] in values and ordered_periods[position - lag] in values}


def yearly_mean_of_quarters(values: dict[str, float], year: str) -> float | None:
    """Return the mean of the four quarters of a year, or None unless all four have a value."""
    quarters = [values.get(f"{year}-Q{quarter}") for quarter in range(1, 5)]
    return None if any(value is None for value in quarters) else sum(quarters) / 4.0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    summary = commands.add_parser("summary", help="for each file: areas or series, periods, first and last period")
    summary.add_argument("--downloads", default=str(DEFAULT_DOWNLOADS))
    arguments = parser.parse_args(argv)
    downloads = Path(arguments.downloads)
    countries = world_bank_countries(downloads / "World Bank" / "countries.json")
    print(f"World Bank | countries and territories in the list | {len(countries)}")
    iso3 = {entry["iso3"] for entry in countries.values()}
    for indicator in WORLD_BANK_INDICATORS:
        values = world_bank_values(world_bank_file(downloads, indicator))
        years = sorted({year for code, series in values.items() if code in iso3 for year in series})
        print(f"World Bank | {indicator} | countries with a value | {sum(1 for code in values if code in iso3)} | first year | {years[0]} | last year | {years[-1]}")
    for name, (relative, column) in BIS_FILES.items():
        values = bis_values(downloads / relative, column)
        periods = sorted({period for series in values.values() for period in series})
        print(f"BIS | {name} | areas | {len(values)} | first period | {periods[0]} | last period | {periods[-1]}")
    factors = french_monthly_factors(downloads / "Kenneth French data library" / "F-F_Research_Data_Factors_CSV.zip")
    print(f"Kenneth French | months | {len(factors)} | first | {min(factors)} | last | {max(factors)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
