#!/usr/bin/env python3
"""Does "no stock symbol" in the project's tables mean that a company had no publicly traded stock? Two counts from files on disk.

Written by the AI (Claude Fable 5.2) on 2026-11-27 for the student's question of that day: "If a company has no stock symbol, does that mean it there was no record of it offering publicly traded stock?"
"No symbol" in the project means: the key `Processed data/Ticker to company key/key.tsv` has no row for the company. The key holds the SEC's current tickers and those ended stocks of one vendor's list that could be tied to a company by name.
This program looks for two other records of traded stock, for companies with and without a symbol in the key:

  facts   in the SEC's file of tagged facts: the fact "EntityPublicFloat" of the cover page of annual reports, the market value of the common equity held by non-affiliates.
          A company that states a public float above zero says that its shares had a market value in outside hands. Read for every company of the list that has a file of tagged facts.
  texts   in the texts of the annual reports of the report-text path: whether the report uses words for a trading symbol, names a market where stock is quoted or listed,
          or says that there is no public market. A search for words; it does not prove trading, and the words can stand in another context.

Each command writes one table into this folder and refuses to replace it unless --overwrite is given.
Bounds: the archive is opened once and one member is read at a time (at most MAX_MEMBER_BYTES); one text is read at a time (at most MAX_TEXT_BYTES).
Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
FACTS = VARIANT / "Data downloads" / "SEC company facts" / "companyfacts.zip"
TEXT_FOLDERS = [VARIANT / "Ad hoc" / "2026-11-26 Search methods" / name / "texts" for name in ("run on the remaining reports", "test on fresh reports", "second test on fresh reports", "third test on fresh reports")] + [VARIANT / "Ad hoc" / "2026-11-26 Search methods" / "texts"]
MAX_MEMBER_BYTES = 120_000_000
MAX_TEXT_BYTES = 120_000_000
FLOAT_GROUPS = (("above 0 and below 1 million", 0.0, 1e6), ("1 to 10 million", 1e6, 1e7), ("10 to 100 million", 1e7, 1e8), ("100 million or more", 1e8, float("inf")))
SYMBOL_WORDS = re.compile(r"under the (?:ticker |trading |stock )?symbol|(?:trading|ticker|stock) symbol", re.IGNORECASE)
MARKET_WORDS = re.compile(r"OTC ?BB|Bulletin Board|Pink Sheets|Pink OTC|OTC Markets|OTCQB|OTCQX|over[- ]the[- ]counter|NASDAQ|New York Stock Exchange|NYSE|American Stock Exchange|Toronto Stock Exchange|TSX Venture|London Stock Exchange", re.IGNORECASE)
NO_MARKET_WORDS = re.compile(r"no (?:established )?public (?:trading )?market|not publicly traded|no (?:active )?trading market|no market for (?:our|the) common", re.IGNORECASE)
FLOAT_WORDS = re.compile(r"aggregate market value", re.IGNORECASE)


def table(path: Path):
    with open(path, encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle, delimiter="\t")


def write_table(path: Path, rows: list[dict], overwrite: bool) -> None:
    if path.exists() and not overwrite:
        raise SystemExit(f"refused | the table exists; pass --overwrite to replace it | {path.name}")
    with open(path, "w" if overwrite else "x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"table | {path.name} | rows {len(rows)}")


def companies() -> list[dict]:
    return list(table(HERE / "companies - home economy and completeness.tsv"))


def command_facts(arguments: argparse.Namespace) -> int:
    rows = companies()
    out = []
    counts: dict[str, Counter] = {}
    with zipfile.ZipFile(FACTS) as archive:
        names = set(archive.namelist())
        for row in rows:
            listing = row["listing"]
            counter = counts.setdefault(listing, Counter())
            counter["companies"] += 1
            member = f"CIK{int(row['company_number']):010d}.json"
            if member not in names:
                continue
            counter["with a file of tagged facts"] += 1
            if archive.getinfo(member).file_size > MAX_MEMBER_BYTES:
                counter["file larger than the bound, not read"] += 1
                continue
            units = json.loads(archive.read(member)).get("facts", {}).get("dei", {}).get("EntityPublicFloat", {}).get("units", {})
            values = [(float(item["val"]), unit, str(item.get("end", ""))[:4]) for unit, items in units.items() for item in items if isinstance(item.get("val"), (int, float))]
            if not values:
                continue
            counter["states a public float"] += 1
            largest = max(values)
            if largest[0] > 0:
                counter["states a public float above zero"] += 1
                counter["public float: " + next(name for name, low, high in FLOAT_GROUPS if low <= largest[0] < high)] += 1
                if listing == "no symbol":
                    out.append({"company_number": row["company_number"], "data_path": row["data_path"], "home_economy": row["home_economy"], "largest_public_float": f"{largest[0]:.0f}", "unit": largest[1], "year_of_that_value": largest[2],
                                "years_with_a_public_float_above_zero": len({year for value, _unit, year in values if value > 0}), "last_report_year": row["last_report_year"]})
    for listing, counter in counts.items():
        print(f"listing in the key: {listing} | " + " | ".join(f"{name} {count}" for name, count in counter.items()))
    if out:
        write_table(HERE / "companies without a symbol in the key that state a public float above zero.tsv", out, arguments.overwrite)
    return 0


def command_texts(arguments: argparse.Namespace) -> int:
    by_number = {row["company_number"]: row for row in companies()}
    out = []
    seen = set()
    for folder in TEXT_FOLDERS:
        for path in sorted(folder.glob("*.txt")):
            number = path.stem.split()[0]
            if number in seen or number not in by_number:
                continue
            seen.add(number)
            if path.stat().st_size > MAX_TEXT_BYTES:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            out.append({"company_number": number, "listing_in_the_key": by_number[number]["listing"], "last_report_year": by_number[number]["last_report_year"],
                        "words_for_a_trading_symbol": "yes" if SYMBOL_WORDS.search(text) else "no", "names_a_market": "yes" if MARKET_WORDS.search(text) else "no",
                        "says_no_public_market": "yes" if NO_MARKET_WORDS.search(text) else "no", "words_aggregate_market_value": "yes" if FLOAT_WORDS.search(text) else "no"})
    print(f"report texts read, one per company | {len(out)}")
    for listing in sorted({row["listing_in_the_key"] for row in out}):
        members = [row for row in out if row["listing_in_the_key"] == listing]
        both = sum(1 for row in members if row["words_for_a_trading_symbol"] == "yes" and row["names_a_market"] == "yes")
        only_no = sum(1 for row in members if row["says_no_public_market"] == "yes" and row["words_for_a_trading_symbol"] == "no")
        neither = sum(1 for row in members if row["words_for_a_trading_symbol"] == "no" and row["names_a_market"] == "no" and row["says_no_public_market"] == "no")
        print(f"listing in the key: {listing} | reports {len(members)} | words for a trading symbol {sum(1 for row in members if row['words_for_a_trading_symbol'] == 'yes')} | names a market {sum(1 for row in members if row['names_a_market'] == 'yes')} | "
              f"both {both} | says there is no public market {sum(1 for row in members if row['says_no_public_market'] == 'yes')} | says so and has no words for a symbol {only_no} | none of the three kinds of words {neither} | the words 'aggregate market value' {sum(1 for row in members if row['words_aggregate_market_value'] == 'yes')}")
    write_table(HERE / "report texts - words on a trading symbol and a market.tsv", out, arguments.overwrite)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("facts", "texts"):
        commands.add_parser(name).add_argument("--overwrite", action="store_true", help="replace this command's own table")
    arguments = parser.parse_args()
    return {"facts": command_facts, "texts": command_texts}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main())
