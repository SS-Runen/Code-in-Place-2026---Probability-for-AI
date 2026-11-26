#!/usr/bin/env python3
"""Numeric checks of the document "Stage 5 report.md".

Written by the AI (Claude Fable 5.2) on 2026-11-25.

In the document a checked number is followed by an id in square brackets, for example "6,008 [T1]". This script
computes every such quantity again from files under "Data downloads" (downloaded through the download gate, unchanged)
and compares it with the number in the document. Archives are read as streams; nothing is unpacked.

With --planted-errors the script changes each tagged number of the document in its last digit, in memory only, and
reports whether the check then fails. No file is changed. With --list it prints every id with its computed value.

Run:  python -I -B check_stage5_report.py [--planted-errors | --list]
Output: id | in the document | computed | pass or FAIL. Exit code 1 if a check fails.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import re
import zipfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
DOCUMENT = PROJECT / "Stage 5 report.md"
DOWNLOADS = PROJECT / "Data downloads"
MAX_LINES = 5_000_000
WINDOW_START = dt.date(2010, 1, 1)
WINDOW_END = dt.date(2026, 10, 31)
# Divisions of the U.S. Standard Industrial Classification by the first two digits of the code (common knowledge of the classification).
DIVISIONS = (("farming, forestry, fishing", 1, 9), ("mining", 10, 14), ("construction", 15, 17), ("manufacturing", 20, 39),
             ("transport and utilities", 40, 49), ("wholesale trade", 50, 51), ("retail trade", 52, 59),
             ("finance, insurance, real estate", 60, 67), ("services", 70, 89), ("public administration and other", 90, 99))


def whole(value: float) -> str:
    return f"{value:.0f}"


def division_of(code: str) -> str:
    if not code.strip().isdigit():
        return "no code"
    two = int(code.strip().zfill(4)[:2])
    for name, low, high in DIVISIONS:
        if low <= two <= high:
            return name
    return "no code"


def company_strata() -> dict[str, str]:
    """Companies in the SEC's statement file for the third quarter of 2026, by candidate stratum (first filing of each company)."""
    archive = zipfile.ZipFile(DOWNLOADS / "SEC financial statement data sets" / "2026q3.zip")
    seen: dict[str, dict] = {}
    with archive.open("sub.txt") as raw:
        reader = csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8", errors="replace", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE)
        for number, row in enumerate(reader):
            if number > MAX_LINES:
                raise ValueError("sub.txt has more lines than the limit")
            seen.setdefault(row["cik"], row)
    by_division: dict[str, int] = {}
    by_size: dict[str, int] = {}
    abroad = december = 0
    for row in seen.values():
        division = division_of(row["sic"])
        by_division[division] = by_division.get(division, 0) + 1
        size = row["afs"].strip() or "none"
        by_size[size] = by_size.get(size, 0) + 1
        abroad += bool(row["countryba"]) and row["countryba"] != "US"
        december += row["fye"].strip().startswith("12")
    found = {"T1": whole(len(seen)), "T2": whole(by_division.get("manufacturing", 0)), "T3": whole(by_division.get("finance, insurance, real estate", 0)),
             "T4": whole(by_division.get("services", 0)), "T5": whole(by_division.get("mining", 0)), "T6": whole(by_division.get("transport and utilities", 0)),
             "T7": whole(by_division.get("retail trade", 0)), "T8": whole(by_division.get("wholesale trade", 0)), "T9": whole(by_division.get("construction", 0)),
             "T10": whole(by_division.get("farming, forestry, fishing", 0)), "T11": whole(by_division.get("public administration and other", 0)),
             "T12": whole(by_division.get("no code", 0)), "T13": whole(min(count for name, count in by_division.items() if name != "no code")),
             "T14": whole(abroad), "T15": whole(len(seen) - abroad), "T16": whole(december), "T17": f"{100 * december / len(seen):.1f}"}
    for check_id, key in (("T20", "1-LAF"), ("T21", "2-ACC"), ("T22", "3-SRA"), ("T23", "4-NON"), ("T24", "5-SML"), ("T25", "none")):
        found[check_id] = whole(by_size.get(key, 0))
    found["T26"] = whole(len(by_size))
    return found


def price_spans() -> dict[str, str]:
    """U.S.-dollar stock tickers of Tiingo's list by the length of their price history inside January 2010 to October 2026."""
    tiingo_file = next((DOWNLOADS / "Tiingo").rglob("supported_tickers.csv"))
    inside = ended = running = 0
    at_least = {1: 0, 3: 0, 5: 0, 10: 0}
    with open(tiingo_file, newline="", encoding="utf-8") as handle:
        for number, row in enumerate(csv.DictReader(handle)):
            if number > MAX_LINES:
                raise ValueError("the Tiingo list has more lines than the limit")
            if row["assetType"] != "Stock" or row["priceCurrency"] != "USD" or not row["startDate"] or not row["endDate"]:
                continue
            start = max(dt.date.fromisoformat(row["startDate"][:10]), WINDOW_START)
            end = min(dt.date.fromisoformat(row["endDate"][:10]), WINDOW_END)
            if end < start:
                continue
            inside += 1
            if dt.date.fromisoformat(row["endDate"][:10]) < dt.date(2026, 11, 1):
                ended += 1
            else:
                running += 1
            years = (end - start).days / 365.25
            for threshold in at_least:
                at_least[threshold] += years >= threshold
    months = (WINDOW_END.year - WINDOW_START.year) * 12 + WINDOW_END.month - WINDOW_START.month + 1
    return {"T30": whole(inside), "T31": whole(ended), "T32": whole(running), "T33": whole(at_least[1]), "T34": whole(at_least[3]),
            "T35": whole(at_least[5]), "T36": whole(at_least[10]), "T40": whole(months), "T41": whole(months // 12), "T42": whole(months // 36),
            "T43": whole(months // 60), "T44": whole(round(0.2 * months)), "T45": f"{months / 12:.1f}",
            "T46": whole(months // 3), "T47": whole(months // 24), "T48": whole(months // 48)}


def compute_all() -> dict[str, str]:
    found: dict[str, str] = {}
    for part in (company_strata, price_spans):
        found.update(part())
    return found


def tagged_numbers(document: str) -> list[tuple[str, str]]:
    return [(match.group(2), match.group(1)) for match in re.finditer(r"(-?[\d][\d,]*(?:\.\d+)?) \[(T\d+)\]", document)]


def spoil(number: str) -> str:
    return number[:-1] + ("1" if number[-1] != "1" else "2")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--planted-errors", action="store_true")
    group.add_argument("--list", action="store_true")
    arguments = parser.parse_args()
    computed = compute_all()
    if arguments.list:
        for check_id, value in computed.items():
            print(f"{check_id} | {value}")
        return 0
    with open(DOCUMENT, "rb") as handle:
        written = tagged_numbers(handle.read(5_000_000).decode("utf-8"))
    failures = undetected = 0
    for check_id, number in written:
        shown = spoil(number) if arguments.planted_errors else number
        passed = check_id in computed and shown.replace(",", "") == computed[check_id]
        if arguments.planted_errors:
            undetected += passed
            print(f"{check_id} | planted {shown} | computed {computed.get(check_id, 'no such check')} | {'NOT DETECTED' if passed else 'detected'}")
        else:
            failures += not passed
            print(f"{check_id} | {number} | {computed.get(check_id, 'no such check')} | {'pass' if passed else 'FAIL'}")
    unused = sorted(set(computed) - {check_id for check_id, _ in written})
    print(f"tagged numbers in the document | {len(written)} | checks computed | {len(computed)} | computed but not in the document | {unused}")
    if arguments.planted_errors:
        print(f"planted errors | {len(written)} | not detected | {undetected}")
        return 1 if undetected else 0
    print(f"failures | {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
