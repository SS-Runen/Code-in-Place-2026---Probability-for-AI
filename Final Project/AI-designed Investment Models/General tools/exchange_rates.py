#!/usr/bin/env python3
"""Exchange rates against the U.S. dollar from the files of the Bank for International Settlements on disk, and the conversion of a money value from one currency into another through the dollar.

Written by the AI (Claude Fable 5.2) on 2026-12-01 at the student's answer of 08:46 that day (decision record, entry 470): "Purchase or lease obligations and other items should be converted to a universal unit
(e.g., approximated or exact US dollar values) or removed if that is impossible to engineer into the pipeline." Every choice below is the AI's and is written out so that it can be judged.

The files (downloaded on 2026-11-27 by `General tools/fetch_economy_series.py`; no request is sent here): the BIS's exchange rates against the U.S. dollar by the month, one file with the rate at the end of
each month and one with the average of each month, all areas in each. A rate is the number of units of a currency for one U.S. dollar. The dollar itself has the rate 1.

Which rate is used
  a value at a date (a balance-sheet value, a total of commitments): the end-of-month rate of the month end that lies nearest to the date (a date up to the 15th of a month takes the end of the month before).
      Most fiscal years end on a month end or within a few days of one; for those the rate is that of the day or of a day close to it.
  a value of a period (a flow of a fiscal year): the amount is taken as spread evenly over the days of the period, and each month's part is converted at that month's average rate. The factor is therefore
      the sum over the months of (share of the period's days in the month) x (rate of the currency wanted / rate of the currency given).
  from one currency into another: through the dollar, value / rate of the currency given x rate of the currency wanted, month by month.
Every converted value is an APPROXIMATION of what the company would have reported in the other currency: a company converts each transaction or balance at its own rates and dates.

One series for each currency. A currency that several areas of the file share (the euro, the CFA francs, the East Caribbean dollar) has one series per area. For the euro the series of the euro area (XM) is
used: the series of a member state holds, for the months before the member joined, its earlier currency converted at the fixed entry rate. For the other shared currencies a month has a rate only if all
areas that state one agree to AGREEMENT; PREFERRED_AREA names the area to read where the file holds a second area that only uses another area's currency (Kiribati and the Australian dollar, Micronesia and the U.S. dollar).

Bounds: only the months from FIRST_MONTH on are kept (147 currencies; at most 682 months each, 1970-01 to 2026-10 in the files of 2026-11-27, about 91,000 rates of each kind), and a file may have at most MAX_ROWS rows. The functions that convert are pure: they take the rates as an argument.
Changed 2026-12-01 by Claude Opus 5.5 (decision record, entry 476): FIRST_MONTH was 1999-01, on the stated ground that no table of the project holds a fiscal year before 2008. That ground was false: the periods of the company table of
2026-12-01 begin on 1981-01-01, and 9 of its rows, all in Canadian dollars with months before 1999, had levels without a dollar value although the BIS's files hold their rates (found by check K24 of
`Checks/check_measure_tables.py`). The bound is now 1970-01, before every period of the company tables; a value of an earlier month still gets no dollar value and is flagged, never converted at another month's rate.
Run:  python -I -B "General tools/exchange_rates.py" show CURRENCY DATE [CURRENCY DATE ...]        Output: labels and data only.
"""
from __future__ import annotations

import calendar
import csv
import datetime as dt
import hashlib
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
FOLDER = PROJECT / "Data downloads" / "BIS"
END_OF_MONTH_FILES = "exchange rates by the month end of month all areas (*).csv"
AVERAGE_FILES = "exchange rates by the month average all areas (*).csv"
FIRST_MONTH = "1970-01"       # before the first period of the company tables (1981, counted 2026-12-01). The euro area's series of the euro (XM) holds months from 1974-06 on, before the euro existed (1999); what those months stand for was not checked, and no row of the company table of 2026-12-01 in euros has a month before 1999
PREFERRED_AREA = {"EUR": "XM", "USD": "US", "AUD": "AU"}
AGREEMENT = 1e-6              # two areas of one currency agree on a month if their rates differ by at most this share of the larger one
MAX_ROWS = 2_000_000
END, AVERAGE = "end of month", "average of the month"


def newest(pattern: str, folder: Path = FOLDER) -> Path:
    """The file of a kind whose name sorts last (the date of the download stands in the name)."""
    files = sorted(folder.glob(pattern))
    if not files:
        raise FileNotFoundError(f"no file {pattern} in {folder}")
    return files[-1]


def series_of(rows, first_month: str = FIRST_MONTH) -> dict[str, dict[str, float]]:
    """{currency: {month 'YYYY-MM': units of the currency for one U.S. dollar}} from the rows of a BIS file (REF_AREA, CURRENCY, TIME_PERIOD, OBS_VALUE). Pure. See the program's text for a currency of several areas."""
    by_area: dict[str, dict[str, dict[str, float]]] = {}
    for row in rows:
        month, text = row["TIME_PERIOD"], row["OBS_VALUE"]
        if month < first_month or text in ("", "NaN"):
            continue
        try:
            value = float(text)
        except ValueError:
            continue
        if value > 0:
            by_area.setdefault(row["CURRENCY"], {}).setdefault(row["REF_AREA"], {})[month] = value
    rates: dict[str, dict[str, float]] = {}
    for currency, areas in by_area.items():
        if currency in PREFERRED_AREA and PREFERRED_AREA[currency] in areas:
            rates[currency] = areas[PREFERRED_AREA[currency]]
        elif len(areas) == 1:
            rates[currency] = next(iter(areas.values()))
        else:
            agreed: dict[str, float] = {}
            for month in sorted({month for series in areas.values() for month in series}):
                values = [series[month] for series in areas.values() if month in series]
                if max(values) - min(values) <= AGREEMENT * max(values):
                    agreed[month] = values[0]
            rates[currency] = agreed
    rates["USD"] = {}   # the dollar needs no series: its rate is 1 in every month (rate_of)
    return rates


def read_file(path: Path) -> dict[str, dict[str, float]]:
    with open(path, encoding="utf-8", newline="") as handle:
        def rows():
            for number, row in enumerate(csv.DictReader(handle)):
                if number >= MAX_ROWS:
                    raise ValueError(f"{path.name} has more rows than MAX_ROWS")
                yield row
        return series_of(rows())


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def load(folder: Path = FOLDER) -> dict:
    """The rates of both kinds and the files they were read from: {END: {...}, AVERAGE: {...}, 'files': [{'file', 'sha256'}, ...]}."""
    end_file, average_file = newest(END_OF_MONTH_FILES, folder), newest(AVERAGE_FILES, folder)
    return {END: read_file(end_file), AVERAGE: read_file(average_file), "files": [{"file": path.name, "sha256": sha256_of(path)} for path in (end_file, average_file)]}


def rate_of(series: dict[str, dict[str, float]], currency: str, month: str) -> float | None:
    """Units of a currency for one U.S. dollar in a month, 1 for the dollar, None where the file holds none. Pure."""
    return 1.0 if currency == "USD" else series.get(currency, {}).get(month)


def nearest_month_end(day: str) -> str:
    """The month 'YYYY-MM' whose end lies nearest to a date: the month before for a date up to the 15th, else the month of the date. Pure."""
    date = dt.date.fromisoformat(day)
    if date.day > 15:
        return day[:7]
    year, month = (date.year, date.month - 1) if date.month > 1 else (date.year - 1, 12)
    return f"{year:04d}-{month:02d}"


def months_of(first_day: str, last_day: str) -> list[tuple[str, int]]:
    """[(month 'YYYY-MM', days of the period in that month)] for a period given by its first and its last day, both counted. Pure."""
    first, last = dt.date.fromisoformat(first_day), dt.date.fromisoformat(last_day)
    if last < first:
        raise ValueError("the period ends before it begins")
    months, year, month = [], first.year, first.month
    while (year, month) <= (last.year, last.month):
        start = first if (year, month) == (first.year, first.month) else dt.date(year, month, 1)
        end = last if (year, month) == (last.year, last.month) else dt.date(year, month, calendar.monthrange(year, month)[1])
        months.append((f"{year:04d}-{month:02d}", (end - start).days + 1))
        year, month = (year, month + 1) if month < 12 else (year + 1, 1)
    return months


def factor_at(rates: dict, given: str, wanted: str, day: str) -> tuple[float, str] | None:
    """(the number by which a value at a date in the currency `given` is multiplied to get it in the currency `wanted`, a text that says which rates were used); None if a rate is not on file. Pure."""
    month = nearest_month_end(day)
    from_rate, to_rate = rate_of(rates[END], given, month), rate_of(rates[END], wanted, month)
    if from_rate is None or to_rate is None:
        return None
    return to_rate / from_rate, f"rates of the end of {month}: {from_rate:.6g} {given} and {to_rate:.6g} {wanted} for one U.S. dollar"


def factor_over(rates: dict, given: str, wanted: str, first_day: str, last_day: str) -> tuple[float, str] | None:
    """The same for a value of a period, taken as spread evenly over its days and converted month by month at the months' average rates; None if a month's rate is not on file. Pure."""
    months = months_of(first_day, last_day)
    days = sum(count for _month, count in months)
    factor = 0.0
    for month, count in months:
        from_rate, to_rate = rate_of(rates[AVERAGE], given, month), rate_of(rates[AVERAGE], wanted, month)
        if from_rate is None or to_rate is None:
            return None
        factor += count / days * to_rate / from_rate
    return factor, f"average rates of the {len(months)} months {months[0][0]} to {months[-1][0]}, each weighted by its days in the period: one {given} is {factor:.6g} {wanted}"


def convert(rates: dict, value: float, given: str, wanted: str, last_day: str, first_day: str = "") -> tuple[float, str] | None:
    """(the value in the currency wanted, how it was converted) for a value at a date (first_day '') or of a period; None if it cannot be converted from the files. Pure."""
    if given == wanted:
        return value, "the same currency"
    found = factor_over(rates, given, wanted, first_day, last_day) if first_day else factor_at(rates, given, wanted, last_day)
    if found is None:
        return None
    return value * found[0], found[1]


def main(argv: list[str] | None = None) -> int:
    arguments = sys.argv[1:] if argv is None else argv
    if len(arguments) < 3 or arguments[0] != "show" or len(arguments) % 2 != 1:
        print("usage | show CURRENCY DATE [CURRENCY DATE ...]")
        return 2
    rates = load()
    for entry in rates["files"]:
        print(f"file | {entry['file']} | SHA-256 begins {entry['sha256'][:16]}")
    print(f"currencies | at the end of the month {len(rates[END])} | by the average of the month {len(rates[AVERAGE])} | months kept from {FIRST_MONTH}")
    for currency, day in zip(arguments[1::2], arguments[2::2]):
        month = nearest_month_end(day)
        print(f"rate | {currency} | {day} | nearest month end {month} | end of month {rate_of(rates[END], currency, month)} | average of the month {day[:7]} {rate_of(rates[AVERAGE], currency, day[:7])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
