"""Count the rows of Alpha Vantage's list of delisted symbols by kind and by year of delisting.

One-off script of the AI (decision record, entry 64). Reads one CSV of below 5 MB and changes nothing.
Output: labels and data only.

Run:  python -I -B count_alpha_vantage_delisted.py --file "<project>/Data downloads/Alpha Vantage/listing status delisted (second request).csv"
"""
import argparse
import collections
import csv

MAX_ROWS = 500_000
NAMES_LOOKED_FOR = ("LEHMAN", "ENRON", "BEAR STEARNS", "WORLDCOM", "WASHINGTON MUTUAL", "TWITTER", "SEARS HOLDINGS", "MONSANTO")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--file", required=True)
    arguments = parser.parse_args()
    kinds = collections.Counter()
    exchanges = collections.Counter()
    stock_delisting_years = collections.Counter()
    name_hits = collections.defaultdict(list)
    rows = 0
    first_ipo, first_delisting, last_delisting = "9999", "9999", "0000"
    with open(arguments.file, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            rows += 1
            if rows > MAX_ROWS:
                print("stopped | more rows than the limit")
                break
            kinds[row["assetType"]] += 1
            exchanges[row["exchange"]] += 1
            if row["assetType"] == "Stock":
                stock_delisting_years[row["delistingDate"][:4]] += 1
                first_delisting = min(first_delisting, row["delistingDate"] or "9999")
                last_delisting = max(last_delisting, row["delistingDate"])
                if row["ipoDate"] and row["ipoDate"] != "null":
                    first_ipo = min(first_ipo, row["ipoDate"])
                upper = row["name"].upper()
                for wanted in NAMES_LOOKED_FOR:
                    if wanted in upper and len(name_hits[wanted]) < 4:
                        name_hits[wanted].append(f"{row['symbol']} ({row['ipoDate']} to {row['delistingDate']})")
    stocks = kinds["Stock"]
    before_2010 = sum(count for year, count in stock_delisting_years.items() if year.isdigit() and int(year) < 2010)
    print(f"rows | {rows}")
    print(f"rows by kind | {dict(kinds)}")
    print(f"rows by exchange | {dict(exchanges.most_common(8))}")
    print(f"stocks | {stocks} | delisted before 2010 | {before_2010} | earliest delisting date | {first_delisting} | latest | {last_delisting} | earliest listing date | {first_ipo}")
    print(f"stocks by year of delisting | {dict(sorted(stock_delisting_years.items()))}")
    for wanted in NAMES_LOOKED_FOR:
        print(f"name contains {wanted} | {name_hits.get(wanted, 'none')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
