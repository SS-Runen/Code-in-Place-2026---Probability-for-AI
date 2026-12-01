"""One-off count (written by the AI, Claude Fable 5.2, on 2026-12-01; decision record, entry 465). Run from the variant folder: python -I -B "<this file>" "$PWD". rows of the table of sizes converted into U.S. dollars that have no converted value, by the reason the table gives, and how many of those companies are covered and outside the list of companies left out. Output: labels and data only."""
import csv, sys
from collections import Counter
from pathlib import Path
PROJECT = Path(sys.argv[1])
def table(path):
    with open(path, encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle, delimiter="\t")
sizes = list(table(PROJECT / "Ad hoc" / "2026-11-27 Philippines, missing economy data, progress and cost" / "sizes in U.S. dollars of companies that report in another currency.tsv"))
covered = {row["company_number"] for row in table(PROJECT / "Processed data" / "Collection coverage" / "companies.tsv") if row["covered"] == "yes"}
listed = {row["company_number"] for row in table(PROJECT / "Companies left out of the collection.tsv")}
print(f"sizes table | rows {len(sizes)} | with a value in U.S. dollars {sum(1 for row in sizes if row['largest_total_assets_usd'])} | without {sum(1 for row in sizes if not row['largest_total_assets_usd'])}")
print(f"sizes table | companies of the table that are covered {sum(1 for row in sizes if row['company_number'] in covered)} | in the list of companies left out {sum(1 for row in sizes if row['company_number'] in listed)}")
none = [row for row in sizes if not row["largest_total_assets_usd"]]
for reason, count in Counter(row["why_none"] for row in none).most_common():
    print(f"without a value | {reason} | rows {count} | of them covered {sum(1 for row in none if row['why_none'] == reason and row['company_number'] in covered)}")
for currency, count in Counter(row["reporting_currency"] for row in none if row["company_number"] in covered).most_common():
    print(f"without a value, covered | currency {currency} | {count}")
for row in [row for row in none if row["company_number"] in covered][:12]:
    print("example | " + " | ".join(f"{key} {value}" for key, value in row.items()))
