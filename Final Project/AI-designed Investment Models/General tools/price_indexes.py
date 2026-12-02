#!/usr/bin/env python3
"""Consumer price indexes by the month, for a currency and for an economy, from the files on disk, and the factors that put a money value of one month or of one period at the prices of a base year.

Written by the AI (Claude Fable 5.2) on 2026-12-02 at the student's authorization of 16:37:43 that day (decision record, entry 533), for `General tools/resolve_non_material_changes.py`.
Every choice below is the AI's and is written out so that it can be judged. It sends no request.

The files (no file is changed):
  `Data downloads/BIS/consumer prices by the month index all areas (*).csv`  the BIS's consumer price indexes by the month (rows with FREQ M and UNIT_MEASURE 628, an index), one series per area;
  `Data downloads/IMF/consumer price index_ all items_ all areas_ by the month from 2009 (*).xml`  the IMF's consumer price indexes by the month from 2009, one series per area, read ONLY for an area
      without a series of the BIS (the two are never mixed inside one area, because their reference periods and methods differ);
  `Data downloads/BIS/exchange rates by the month average all areas (*).csv`  only its columns CURRENCY and REF_AREA, to learn which area issues a currency;
  `Data downloads/World Bank/countries.json`  only to turn an area code of two letters into the IMF's code of three letters.

Which index stands for a currency. The index of the area that issues it: the area that the BIS's file of exchange rates names for the currency. Where several areas share a currency, the area of
`exchange_rates.PREFERRED_AREA` (the euro: the euro area XM; the U.S. dollar: US; the Australian dollar: AU); a shared currency without a preferred area has no index.
Why the currency's index and not the index of the company's home economy: inflation is the loss of value of the unit in which a number is written, so a number in U.S. dollars is deflated by U.S.
consumer prices, wherever the company works.

The factors (all pure; they take the loaded indexes as an argument):
  a value at a date: index of the base year / index of the month of the date, where the index of the base year is the mean of its twelve months;
  a value of a period: the amount is taken as spread evenly over the days of the period, and each month's part is put at the prices of the base year:
      sum over the months of (share of the period's days in the month) x (index of the base year / index of the month).
  A month without an index gives no factor (None); a value is never deflated with another month's index.
One month without an index between two months that have one (added 2026-12-02: the BIS's file marks the U.S. index of October 2025 as missing; no index was published for that month) can be filled
with the geometric mean of its two neighbours: load(fill_single_gaps=True). The filled months are listed under 'interpolated', so that every value that used one can be flagged. This fills a month of a
PRICE INDEX; it never fills a value of a company or of an economy measure. With fill_single_gaps=False the month stays missing, and every period that holds it gets no factor.
An index changes its reference period from time to time; a factor is a ratio of two values of one series of one file, so the reference period cancels.
A value deflated here is an APPROXIMATION of the buying power of the amount: one index of all consumer goods stands for every use of the money.

Bounds: at most MAX_ROWS rows of each BIS file are read; the IMF file is read by `economy_files.sdmx_series`, which refuses a file above its own bound.
Run:  python -I -B "General tools/price_indexes.py" show CURRENCY DATE BASE_YEAR [CURRENCY DATE BASE_YEAR ...]        Output: labels and data only.
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
TOOLS = Path(__file__).resolve().parent
DOWNLOADS = PROJECT / "Data downloads"
BIS_PRICES = "BIS/consumer prices by the month index all areas (*).csv"
BIS_RATES = "BIS/exchange rates by the month average all areas (*).csv"
IMF_PRICES = "IMF/consumer price index_ all items_ all areas_ by the month from 2009 (*).xml"
WORLD_BANK_COUNTRIES = "World Bank/countries.json"
BIS_INDEX_UNIT = "628"   # UNIT_MEASURE of the BIS file for an index (the file of 2026-11-27 holds no other unit)
MAX_ROWS = 2_000_000
MAX_COUNTRIES_BYTES = 5_000_000


def load_module(name: str):
    """Another program of this folder as a module."""
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return sys.modules[name]


def newest(pattern: str, folder: Path) -> Path | None:
    """The file of a kind whose name sorts last (the date of the download stands in the name); None if there is none."""
    files = sorted(folder.glob(pattern))
    return files[-1] if files else None


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def bis_indexes(rows) -> dict[str, dict[str, float]]:
    """{area: {month 'YYYY-MM': index}} from the rows of the BIS file of consumer prices (FREQ, REF_AREA, UNIT_MEASURE, TIME_PERIOD, OBS_VALUE): the monthly index rows with a number above zero. Pure."""
    result: dict[str, dict[str, float]] = {}
    for row in rows:
        if row.get("FREQ") != "M" or row.get("UNIT_MEASURE") != BIS_INDEX_UNIT:
            continue
        try:
            value = float(row["OBS_VALUE"])
        except (KeyError, ValueError):
            continue
        if value > 0:   # NaN compares false
            result.setdefault(row["REF_AREA"], {})[row["TIME_PERIOD"]] = value
    return result


def areas_of_currencies(rows, preferred: dict[str, str]) -> dict[str, str]:
    """{currency: the area that issues it} from the rows of the BIS file of exchange rates (CURRENCY, REF_AREA): the one area of a currency, or the preferred area of a shared currency; a shared currency
    without a preferred area is left out. Pure."""
    areas: dict[str, set[str]] = {}
    for row in rows:
        areas.setdefault(row["CURRENCY"], set()).add(row["REF_AREA"])
    return {currency: (preferred[currency] if currency in preferred and preferred[currency] in found else next(iter(found)))
            for currency, found in areas.items() if len(found) == 1 or (currency in preferred and preferred[currency] in found)}


def imf_month(period: str) -> str:
    """'2009-M01' as '2009-01'; any other text unchanged. Pure."""
    return f"{period[:4]}-{period[6:8]}" if len(period) == 8 and period[4:6] == "-M" else period


def imf_indexes(series: list[dict]) -> dict[str, dict[str, float]]:
    """{the IMF's area code of three letters: {month: index}} from the series of the IMF file (as `economy_files.sdmx_series` gives them): the monthly index of all items. Pure."""
    result: dict[str, dict[str, float]] = {}
    for one in series:
        dimensions = one["dimensions"]
        if dimensions.get("FREQUENCY") == "M" and dimensions.get("TYPE_OF_TRANSFORMATION") == "IX" and dimensions.get("COICOP_1999") == "_T" and dimensions.get("COUNTRY"):
            result[dimensions["COUNTRY"]] = {imf_month(period): value for period, value in one["values"].items() if value > 0}
    return result


def with_single_gaps_filled(series: dict[str, float]) -> tuple[dict[str, float], list[str]]:
    """(the series with every month filled that has no index while the month before and the month after have one, by the geometric mean of the two; the months filled, in order). Pure."""
    def neighbour(month: str, step: int) -> str:
        year, number = int(month[:4]), int(month[5:7]) + step
        year, number = (year - 1, 12) if number == 0 else (year + 1, 1) if number == 13 else (year, number)
        return f"{year:04d}-{number:02d}"
    filled, months = dict(series), []
    for month in sorted(series):
        gap = neighbour(month, 1)
        after = neighbour(gap, 1)
        if gap not in series and after in series:
            filled[gap] = (series[month] * series[after]) ** 0.5
            months.append(gap)
    return filled, months


def read_rows(path: Path):
    with open(path, encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle)):
            if number >= MAX_ROWS:
                raise ValueError(f"{path.name} has more rows than MAX_ROWS")
            yield row


def three_letter_codes(path: Path) -> dict[str, str]:
    """{area code of two letters: code of three letters} from the World Bank's list of countries on disk."""
    if path.stat().st_size > MAX_COUNTRIES_BYTES:
        raise ValueError(f"{path.name} is larger than MAX_COUNTRIES_BYTES")
    document = json.loads(path.read_text(encoding="utf-8"))
    entries = document[1] if isinstance(document, list) and len(document) > 1 else []
    return {entry["iso2Code"]: entry["id"] for entry in entries if entry.get("iso2Code") and entry.get("id")}


def load(downloads: Path = DOWNLOADS, fill_single_gaps: bool = False) -> dict:
    """The indexes on disk: {'by_area': {area of two letters: {month: index}}, 'source': {area: 'BIS' or 'IMF'}, 'area_of_currency': {currency: area}, 'interpolated': {area: [months filled]},
    'files': [{'file', 'sha256'}, ...]}. An area gets the BIS's series if the BIS's file holds one, else the IMF's (from 2009), else none.
    fill_single_gaps: see with_single_gaps_filled and the program's text; False leaves every missing month missing, and 'interpolated' empty."""
    exchange = load_module("exchange_rates")
    bis_file, rates_file, imf_file, countries_file = newest(BIS_PRICES, downloads), newest(BIS_RATES, downloads), newest(IMF_PRICES, downloads), downloads / WORLD_BANK_COUNTRIES
    if bis_file is None or rates_file is None:
        raise FileNotFoundError(f"no file {BIS_PRICES} or {BIS_RATES} in {downloads}")
    by_area = bis_indexes(read_rows(bis_file))
    source = {area: "BIS" for area in by_area}
    files = [bis_file, rates_file]
    if imf_file is not None and countries_file.is_file():
        of_three = imf_indexes(load_module("economy_files").sdmx_series(imf_file))
        for two, three in three_letter_codes(countries_file).items():
            if two not in by_area and three in of_three and of_three[three]:
                by_area[two], source[two] = of_three[three], "IMF"
        files += [imf_file, countries_file]
    interpolated: dict[str, list[str]] = {}
    if fill_single_gaps:
        for area in sorted(by_area):
            by_area[area], months = with_single_gaps_filled(by_area[area])
            if months:
                interpolated[area] = months
    return {"by_area": by_area, "source": source, "area_of_currency": areas_of_currencies(read_rows(rates_file), exchange.PREFERRED_AREA), "interpolated": interpolated,
            "files": [{"file": path.name, "sha256": sha256_of(path)} for path in files]}


def series_of_currency(indexes: dict, currency: str) -> tuple[dict[str, float], str] | None:
    """(the index by month, 'BIS, area XX' or 'IMF, area XX') of the area that issues a currency; None if the files hold none. Pure."""
    area = indexes["area_of_currency"].get(currency)
    if area is None or area not in indexes["by_area"]:
        return None
    return indexes["by_area"][area], f"{indexes['source'][area]}, area {area}"


def base_level(series: dict[str, float], base_year: int) -> float | None:
    """The mean of the index over the twelve months of the base year; None if one of them is missing. Pure."""
    values = [series.get(f"{base_year:04d}-{month:02d}") for month in range(1, 13)]
    return None if any(value is None for value in values) else sum(values) / 12


def factor_at(series: dict[str, float], day: str, base_year: int) -> float | None:
    """The number by which a money value at a date is multiplied to stand at the prices of the base year: index of the base year / index of the month of the date. None if an index is missing. Pure."""
    base, index = base_level(series, base_year), series.get(day[:7])
    return None if base is None or index is None else base / index


def factor_over(series: dict[str, float], first_day: str, last_day: str, base_year: int) -> float | None:
    """The same for a value of a period, taken as spread evenly over its days (both days counted): the mean over the days of index of the base year / index of the day's month. None if an index is missing. Pure."""
    base = base_level(series, base_year)
    if base is None:
        return None
    months = load_module("exchange_rates").months_of(first_day, last_day)
    days = sum(count for _month, count in months)
    factor = 0.0
    for month, count in months:
        index = series.get(month)
        if index is None:
            return None
        factor += count / days * base / index
    return factor


def mean_over(series: dict[str, float], first_day: str, last_day: str) -> float | None:
    """The mean of the index over the days of a period (both days counted), each day at the index of its month; None if a month is missing. Pure."""
    months = load_module("exchange_rates").months_of(first_day, last_day)
    days = sum(count for _month, count in months)
    total = 0.0
    for month, count in months:
        index = series.get(month)
        if index is None:
            return None
        total += count / days * index
    return total


def main(argv: list[str] | None = None) -> int:
    arguments = sys.argv[1:] if argv is None else argv
    if len(arguments) < 4 or arguments[0] != "show" or (len(arguments) - 1) % 3:
        print(__doc__.split("\n")[0])
        print('usage | python -I -B "General tools/price_indexes.py" show CURRENCY DATE BASE_YEAR [CURRENCY DATE BASE_YEAR ...]')
        return 2
    indexes = load()
    for position in range(1, len(arguments), 3):
        currency, day, base_year = arguments[position], arguments[position + 1], int(arguments[position + 2])
        found = series_of_currency(indexes, currency)
        if found is None:
            print(f"{currency} | no index on disk for the currency")
            continue
        series, source = found
        factor = factor_at(series, day, base_year)
        print(f"{currency} | {source} | index of {day[:7]} {series.get(day[:7])} | mean index of {base_year} {base_level(series, base_year)} | factor to the prices of {base_year} {factor}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
