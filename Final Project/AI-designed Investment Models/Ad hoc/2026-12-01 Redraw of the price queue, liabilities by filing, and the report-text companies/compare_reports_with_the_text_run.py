#!/usr/bin/env python3
"""Whether each company read again on 2026-12-01 was read from the same report as in the text run of 2026-11-26, whose values the table from report text holds.

Written by the AI (Claude Opus 5.5) on 2026-12-01 (decision record, entry 478). Reads `Ad hoc/2026-11-26 Search methods/run on the remaining reports/reports to run.tsv` (the reports of the text run) and the list of
this folder (`companies of the report text to read again for liabilities (input of the order).tsv`, built from `Processed data/Values from report text/reports read.tsv`). Writes nothing but its output.
Run from the variant folder: python -I -B "<this file>"          Output: labels and data only.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
TEXT_RUN = PROJECT / "Ad hoc" / "2026-11-26 Search methods" / "run on the remaining reports" / "reports to run.tsv"
AGAIN = HERE / "companies of the report text to read again for liabilities (input of the order).tsv"


def addresses(path: Path) -> dict[str, str]:
    with open(path, encoding="utf-8", newline="") as handle:
        return {row["cik"]: row["address"] for row in csv.DictReader(handle, delimiter="\t")}


def main() -> int:
    run, again = addresses(TEXT_RUN), addresses(AGAIN)
    same = sum(1 for company, address in again.items() if run.get(company) == address)
    other = sum(1 for company, address in again.items() if company in run and run[company] != address)
    print(f"companies read again | {len(again)} | in the text run's list with the same report {same} | with another report {other} | not in that list {sum(1 for company in again if company not in run)} | reports of the text run {len(run)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
