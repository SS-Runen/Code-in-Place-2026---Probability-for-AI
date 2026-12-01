#!/usr/bin/env python3
"""What the price run of 2026-12-01 at 16:00 will pass over after rule R8 (decision record, entries 490 and 491), counted by the rule of `General tools/price_collection.py collect` (its first line: the rows of the
queue still to fetch whose company stands in the list of companies left out), and the symbols the run can fetch by the play-through saved at 14:20 that day.
Written by the AI (Claude Opus 5.5) on 2026-12-01; the counts were first printed by a command typed in the session and are saved here so that each number has an output. Reads files on disk only; writes nothing.
Run from the variant folder: python -I -B "<this file>"          Output: labels and data only.
"""
import csv
import re
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
LIST = PROJECT / "Companies left out of the collection.tsv"
QUEUE = PROJECT / "Processed data" / "Price collection" / "price queue of the keyed draw, without the 1 company left out on 2026-12-01 at 12.58 (rows left out, nothing else changed).tsv"
CAPACITY = PROJECT / "Ad hoc" / "2026-12-01 Redraw of the price queue, liabilities by filing, and the report-text companies" / "capacity of the run of 2026-12-01 from 16.00, played through at 14.20 (output of the program).txt"
R8_COMPANIES = ("65172", "1353611", "1353612", "1353613", "1353615", "1353616", "1353617", "1433995")


def main() -> int:
    with open(LIST, encoding="utf-8", newline="") as handle:
        listed = {row["company_number"] for row in csv.DictReader(handle, delimiter="\t")}
    with open(QUEUE, encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    passed = [row for row in rows if row["state"] == "to fetch" and row["company_number"] in listed]
    print(f"left out | companies in the list of companies left out {len(listed)} | rows of the queue still to fetch that are passed over because their company is in that list {len(passed)}")
    print(f"passed over | lowest rank among them {min(int(row['rank']) for row in passed)}")
    for row in rows:
        if row["company_number"] in R8_COMPANIES:
            print(f"rule R8 | company {row['company_number']} | rank {row['rank']} | state {row['state']}")
    print(f"rule R8 | companies of the rule with a row in the queue | {sum(1 for row in rows if row['company_number'] in R8_COMPANIES)} | of {len(R8_COMPANIES)}")
    requests = [int(found) for found in re.findall(r"\| requests (\d+) \|", CAPACITY.read_text(encoding="utf-8"))]
    print(f"capacity | requests of the run by the play-through of 14:20 | {' + '.join(str(n) for n in requests)} | symbols {sum(requests)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
