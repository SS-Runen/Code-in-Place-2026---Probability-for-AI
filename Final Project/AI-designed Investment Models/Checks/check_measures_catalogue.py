#!/usr/bin/env python3
"""Numeric checks of the document "Measures catalogue.md".

Written by the AI (Claude Fable 5.2) on 2026-11-25.

In the document a checked number is followed by an id in square brackets, for example "98,767 [M5]". This script
computes every such quantity again from the files named below and compares it with the number in the document.

Where the inputs come from:
  - Files under "Data downloads" (World Bank, BIS, Tiingo): downloaded through the download gate, unchanged.
  - Files under "Ad hoc/2026-11-25 Measures catalogue readings": values that the AI read in the browser (SEC, FRED)
    and copied into tables. For these the script checks the ARITHMETIC that the document builds on the values;
    it cannot check that the values equal what the provider published.

With --planted-errors the script also proves that each check can fail: it changes each tagged number of the
document in its last digit, in memory only, and reports whether the check then fails. No file is changed.
With --list it prints every id with its computed value and compares nothing.

Run:  python -I -B check_measures_catalogue.py [--planted-errors | --list]
Output: id | what | in the document | computed | pass or FAIL. Exit code 1 if a check fails.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

VARIANT_FOLDER = Path(__file__).resolve().parent.parent
DOCUMENT = VARIANT_FOLDER / "Measures catalogue.md"
READINGS = VARIANT_FOLDER / "Ad hoc" / "2026-11-25 Measures catalogue readings"
DOWNLOADS = VARIANT_FOLDER / "Data downloads"
MAX_BYTES = 8 * 1024**2  # no input file is larger than about 5.1 MB; a larger file is refused, not read
MAX_ROWS = 200_000

WORLD_BANK_CODES = (
    "NY.GDP.MKTP.KD", "NY.GDP.MKTP.KD.ZG", "NY.GDP.PCAP.KD", "NY.GNP.PCAP.KD", "NY.ADJ.NNTY.PC.KD",
    "NE.CON.PRVT.KD", "NE.CON.PRVT.PC.KD", "NE.CON.GOVT.ZS", "GC.DOD.TOTL.GD.ZS", "FS.AST.PRVT.GD.ZS",
    "FP.CPI.TOTL.ZG", "SL.UEM.TOTL.ZS", "FR.INR.RINR", "PA.NUS.FCRF",
)
BIS_FILES = (
    ("total credit_ private non-financial_ all countries.csv", "credit to the private non-financial sector, % of GDP"),
    ("total credit_ households_ all countries.csv", "credit to households, % of GDP"),
    ("total credit_ non-financial corporations_ all countries.csv", "credit to non-financial corporations, % of GDP"),
    ("total credit_ general government nominal_ all countries.csv", "credit to general government (nominal value), % of GDP"),
    ("debt service ratio_ private non-financial_ all countries.csv", "debt service ratio of the private non-financial sector"),
)
TIINGO_TRIAL = ("TWTR", "SHLDQ", "AABA", "BBBYQ", "YHOO", "MON", "AAPL")


def read_bounded_text(path: Path) -> str:
    """Read a text file of at most MAX_BYTES; a larger file raises ValueError."""
    size = path.stat().st_size
    if size > MAX_BYTES:
        raise ValueError(f"{path.name} has {size} bytes, more than the limit of {MAX_BYTES}")
    return path.read_text(encoding="utf-8")


def read_tsv(path: Path) -> list[dict[str, str]]:
    """Read a tab-separated table whose first line may be a comment that starts with '#'."""
    lines = [line for line in read_bounded_text(path).splitlines() if line and not line.startswith("#")]
    return list(csv.DictReader(lines, delimiter="\t"))


def fmt(value: float, decimals: int = 0) -> str:
    """Format a number as the document writes it: thousands separated by commas, fixed decimals."""
    return f"{value:,.{decimals}f}"


def apple_checks(rows: list[dict[str, str]]) -> dict[str, tuple[str, str]]:
    """Ratios of one real filing (Apple, fiscal 2025), from the values read at the SEC's interface."""
    v = {row["tag"]: float(row["value"]) for row in rows if row["value"] != "none"}
    revenue = v["RevenueFromContractWithCustomerExcludingAssessedTax"]
    cost, gross, operating, net = v["CostOfGoodsAndServicesSold"], v["GrossProfit"], v["OperatingIncomeLoss"], v["NetIncomeLoss"]
    cash_ops, capex, share_pay = v["NetCashProvidedByUsedInOperatingActivities"], v["PaymentsToAcquirePropertyPlantAndEquipment"], v["ShareBasedCompensation"]
    buybacks, dividends, assets, equity = v["PaymentsForRepurchaseOfCommonStock"], v["PaymentsOfDividends"], v["Assets"], v["StockholdersEquity"]
    diluted_shares = v["WeightedAverageNumberOfDilutedSharesOutstanding"]
    free_cash_flow = cash_ops - capex
    million = 1e6
    return {
        "M1": ("revenue minus cost of sales, $ million (the filing's gross profit is %s)" % fmt(gross / million), fmt((revenue - cost) / million)),
        "M2": ("gross margin, %", fmt(100 * gross / revenue, 1)),
        "M3": ("operating margin, %", fmt(100 * operating / revenue, 1)),
        "M4": ("net margin, %", fmt(100 * net / revenue, 1)),
        "M5": ("free cash flow = cash from operations minus capital expenditure, $ million", fmt(free_cash_flow / million)),
        "M6": ("free cash flow minus share-based compensation, $ million", fmt((free_cash_flow - share_pay) / million)),
        "M7": ("buybacks divided by share-based compensation", fmt(buybacks / share_pay, 2)),
        "M8": ("net income / total assets at year end, %", fmt(100 * net / assets, 1)),
        "M9": ("net income / shareholders' equity at year end, %", fmt(100 * net / equity, 1)),
        "M10": ("gross profit / total assets at year end, %", fmt(100 * gross / assets, 1)),
        "M11": ("(net income minus cash from operations) / total assets, %", fmt(100 * (net - cash_ops) / assets, 2)),
        "M12": ("net income / diluted weighted shares, $ per share (the filing's diluted EPS is %s)" % v["EarningsPerShareDiluted"], fmt(net / diluted_shares, 2)),
        "M13": ("dividends plus buybacks, $ million", fmt((dividends + buybacks) / million)),
        "M14": ("(dividends plus buybacks) / free cash flow, %", fmt(100 * (dividends + buybacks) / free_cash_flow, 1)),
    }


def price_checks(apple_rows: list[dict[str, str]], price_rows: list[dict[str, str]]) -> dict[str, tuple[str, str]]:
    """Market value and price change of one company (Apple), from Tiingo's month-end prices and the SEC values."""
    v = {row["tag"]: float(row["value"]) for row in apple_rows if row["value"] != "none"}
    by_date = {row["date"][:10]: row for row in price_rows}
    october, november = by_date["2025-10-31"], by_date["2025-11-28"]
    market_value = float(october["close"]) * v["CommonStockSharesOutstanding"]
    free_cash_flow = v["NetCashProvidedByUsedInOperatingActivities"] - v["PaymentsToAcquirePropertyPlantAndEquipment"]
    return {
        "M15": ("close of 2025-10-31 times shares outstanding, $ billion", fmt(market_value / 1e9)),
        "M16": ("market value / free cash flow", fmt(market_value / free_cash_flow, 1)),
        "M17": ("market value / cash from operations", fmt(market_value / v["NetCashProvidedByUsedInOperatingActivities"], 1)),
        "M18": ("price change October to November 2025 from raw closes, %", fmt(100 * (float(november["close"]) / float(october["close"]) - 1), 2)),
        "M19": ("the same from adjusted closes (dividend of %s in November counted), %%" % november["divCash"], fmt(100 * (float(november["adjClose"]) / float(october["adjClose"]) - 1), 2)),
    }


def fred_checks(rows: list[dict[str, str]]) -> dict[str, tuple[str, str]]:
    """Arithmetic on the latest values read at FRED."""
    v = {row["id"]: float(row["latest_value"]) for row in rows}
    parts = v["PCEDGC96"] + v["PCENDC96"] + v["PCESC96"]
    return {
        "M20": ("GDP minus government consumption and investment, current $ billion, Q3 2026", fmt(v["GDP"] - v["GCE"])),
        "M21": ("the same as % of GDP", fmt(100 * (v["GDP"] - v["GCE"]) / v["GDP"], 1)),
        "M22": ("real spending on durable goods + nondurable goods + services minus the real total, chained $ billion, Sep 2026", fmt(parts - v["PCEC96"], 1)),
        "M23": ("real final sales to private domestic purchasers as % of real GDP, Q3 2026", fmt(100 * v["LB0000031Q020SBEA"] / v["GDPC1"], 1)),
        "M24": ("real gross value added of business as % of real GDP, Q3 2026", fmt(100 * v["A195RX1Q020SBEA"] / v["GDPC1"], 1)),
        "M25": ("series in the table of FRED readings", fmt(len(rows))),
    }


def tiingo_list_checks(path: Path) -> dict[str, tuple[str, str]]:
    """Counts of Tiingo's list of supported tickers, read row by row."""
    rows = usd_stocks = ended = ended_before_2010 = running = starts_before_2000 = 0
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            rows += 1
            if rows > 2 * MAX_ROWS:
                raise ValueError("the ticker list has more rows than the limit")
            if row["assetType"] != "Stock" or row["priceCurrency"] != "USD":
                continue
            usd_stocks += 1
            start, end = row["startDate"], row["endDate"]
            if end and end < "2026-11-01":
                ended += 1
                ended_before_2010 += end < "2010-01-01"
            elif end:
                running += 1
            starts_before_2000 += bool(start) and start < "2000-01-01"
    return {
        "M26": ("rows of Tiingo's ticker list", fmt(rows)),
        "M27": ("of these, stocks priced in U.S. dollars", fmt(usd_stocks)),
        "M28": ("stocks in USD whose prices end before 2026-11-01", fmt(ended)),
        "M29": ("of these, prices end before 2010-01-01", fmt(ended_before_2010)),
        "M30": ("stocks in USD whose prices run into November 2026", fmt(running)),
        "M31": ("stocks in USD whose prices begin before 2000-01-01", fmt(starts_before_2000)),
        "M32": ("stocks in USD with a first and a last date", fmt(ended + running)),
    }


def tiingo_trial_checks(folder: Path) -> dict[str, tuple[str, str]]:
    """Months of prices that Tiingo returned for each ticker of the trial."""
    result = {}
    for offset, ticker in enumerate(TIINGO_TRIAL):
        rows = list(csv.DictReader(read_bounded_text(folder / f"monthly prices {ticker} 1990-01-01 to 2026-11-24.csv").splitlines()))
        result[f"M{33 + offset}"] = (f"months of prices returned for {ticker} ({rows[0]['date'][:7]} to {rows[-1]['date'][:7]})", fmt(len(rows)))
    return result


def world_bank_checks(folder: Path) -> dict[str, tuple[str, str]]:
    """Countries with data per indicator, 1990 to 2025. Groups of countries ('Aggregates') are left out."""
    entities = json.loads(read_bounded_text(folder / "countries.json"))[1]
    countries = {entity["id"] for entity in entities if entity["region"]["value"] != "Aggregates"}
    result = {"W0": ("countries and territories in the World Bank's list, groups left out", fmt(len(countries)))}
    for number, code in enumerate(WORLD_BANK_CODES, start=1):
        header, rows = json.loads(read_bounded_text(folder / f"data {code} 1990-2025.json"))
        if header["pages"] != 1 or len(rows) != header["total"]:
            raise ValueError(f"the file for {code} does not hold all rows")
        years: dict[str, set[int]] = {}
        for row in rows:
            if row["value"] is not None and row["countryiso3code"] in countries:
                years.setdefault(row["countryiso3code"], set()).add(int(row["date"]))
        name = json.loads(read_bounded_text(folder / f"indicator {code}.json"))[1][0]["name"]
        result[f"W{number}a"] = (f"{code}: countries with at least one value, 1990 to 2025 | {name}", fmt(len(years)))
        result[f"W{number}b"] = (f"{code}: countries with values for 20 or more of the 36 years", fmt(sum(len(found) >= 20 for found in years.values())))
        result[f"W{number}c"] = (f"{code}: countries with a value for 2023", fmt(sum(2023 in found for found in years.values())))
    return result


def bis_checks(folder: Path) -> dict[str, tuple[str, str]]:
    """Areas (countries and groups) per BIS table, and how many begin before 1990."""
    result = {}
    for number, (file_name, what) in enumerate(BIS_FILES, start=1):
        first: dict[str, str] = {}
        rows = list(csv.DictReader(read_bounded_text(folder / file_name).splitlines()))
        if len(rows) > MAX_ROWS:
            raise ValueError(f"{file_name} has more rows than the limit")
        for row in rows:
            if row["OBS_VALUE"] not in ("", "NaN"):
                area = row["BORROWERS_CTY"]
                first[area] = min(first.get(area, "9999"), row["TIME_PERIOD"])
        result[f"B{number}a"] = (f"{what}: areas with data", fmt(len(first)))
        result[f"B{number}b"] = (f"{what}: areas whose data begin before 1990 (earliest start {min(first.values())})", fmt(sum(start < "1990" for start in first.values())))
    return result


def frames_checks(rows: list[dict[str, str]]) -> dict[str, tuple[str, str]]:
    """Rows of the table of SEC counts, so that the document's table can be compared with the readings."""
    result = {"F0": ("tags in the table of SEC counts", fmt(len(rows)))}
    for number, row in enumerate(rows, start=1):
        counts = [row[key] for key in ("y2010", "y2014", "y2019", "y2024")]
        if row["y2024"] != "none":
            result[f"F{number}"] = (f"{row['taxonomy']}:{row['tag']} | filers for 2010, 2014, 2019, 2024: {', '.join(counts)}", fmt(int(row["y2024"])))
    return result


def compute_all() -> dict[str, tuple[str, str]]:
    apple = read_tsv(READINGS / "SEC Apple fiscal 2025 (read in the browser).tsv")
    apple_prices = list(csv.DictReader(read_bounded_text(DOWNLOADS / "Tiingo" / "monthly prices AAPL 1990-01-01 to 2026-11-24.csv").splitlines()))
    computed: dict[str, tuple[str, str]] = {}
    computed.update(apple_checks(apple))
    computed.update(price_checks(apple, apple_prices))
    computed.update(fred_checks(read_tsv(READINGS / "FRED series (read in the browser).tsv")))
    computed.update(tiingo_list_checks(DOWNLOADS / "Tiingo" / "supported_tickers.zip (unpacked)" / "supported_tickers.csv"))
    computed.update(tiingo_trial_checks(DOWNLOADS / "Tiingo"))
    computed.update(world_bank_checks(DOWNLOADS / "World Bank"))
    computed.update(bis_checks(DOWNLOADS / "BIS"))
    computed.update(frames_checks(read_tsv(READINGS / "SEC companies per tag and year (read in the browser).tsv")))
    return computed


def tagged_numbers(document: str) -> dict[str, list[str]]:
    """Return {id: [numbers]} for every number that stands right before an id in square brackets."""
    found: dict[str, list[str]] = {}
    for number, tag in re.findall(r"(-?[0-9][0-9,]*(?:\.[0-9]+)?) \[([MWBF]\d+[abc]?)\]", document):
        found.setdefault(tag, []).append(number)
    return found


def spoil(number: str) -> str:
    """Change the last digit of a written number (9 becomes 8, every other digit goes up by one)."""
    last = number[-1]
    return number[:-1] + ("8" if last == "9" else str(int(last) + 1))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--planted-errors", action="store_true")
    group.add_argument("--list", action="store_true")
    arguments = parser.parse_args()
    computed = compute_all()
    if arguments.list:
        for tag, (what, value) in computed.items():
            print(f"{tag} | {what} | {value}")
        return 0
    in_document = tagged_numbers(read_bounded_text(DOCUMENT))
    failures = 0
    for tag, numbers in in_document.items():
        for number in numbers:
            what, value = computed.get(tag, ("no such check", "none"))
            passed = number == value
            failures += not passed
            print(f"{tag} | {what} | {number} | {value} | {'pass' if passed else 'FAIL'}")
    not_in_document = [tag for tag in computed if tag not in in_document]
    print(f"checks computed | {len(computed)} | ids in the document | {len(in_document)} | tagged numbers | {sum(len(n) for n in in_document.values())} | failures | {failures}")
    print(f"computed but not used in the document | {len(not_in_document)} | {' '.join(not_in_document) if not_in_document else '-'}")
    if arguments.planted_errors:
        undetected = 0
        planted = 0
        for tag, numbers in in_document.items():
            for number in numbers:
                planted += 1
                caught = spoil(number) != computed.get(tag, ("", "none"))[1]
                undetected += not caught
                print(f"planted error | {tag} | {number} changed to {spoil(number)} | {'detected' if caught else 'NOT DETECTED'}")
        print(f"planted errors | {planted} | not detected | {undetected}")
        failures += undetected
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
