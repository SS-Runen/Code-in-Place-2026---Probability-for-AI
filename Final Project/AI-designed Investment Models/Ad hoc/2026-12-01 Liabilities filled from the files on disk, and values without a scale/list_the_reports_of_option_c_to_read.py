#!/usr/bin/env python3
"""The list for a reading of option C in full: every fiscal year of the company table whose report tags current assets but no current liabilities, that has total liabilities and neither current nor non-current
liabilities (nor their approximation), with the report of its row; less the reports already read in the trial of option C. Input of step 2 of section 12.1 of `Data collection pipeline.md` (the order).

Written by the AI (Claude Opus 5.5) on 2026-12-01 at the student's orders of the evening (decision record, entries 482 and 483: "Read option C's rows from data available on disk if it will require agentic reads or
tokens expected for every read. Avoid having an agent or going off yourself to download or read remote data sources unless such actions consume similar tokens as reading data already on disk."). Nothing on disk
holds these rows' current liabilities (the AI's note of entry 484); a program reads the reports at the SEC with no agent and no token for a report, so the reading costs the same as one on disk.
Several fiscal years of one company have several reports: the reading runs with `--per-report`. Reads files on disk only; sends no request.
Output beside this program (refused if it exists): `reports of option C to read (input of the order).tsv` with the columns company_number, values_missing (1: current liabilities), cik, name, form, date_filed,
address, fiscal_year_end, report_of_the_row. Run from the variant folder: python -I -B "<this file>"          Output: labels and data only.
"""
from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
TABLE = PROJECT / "Processed data" / "Tables of measures" / "company measures by fiscal year.tsv"
TRIAL = PROJECT / "Processed data" / "Values from report text" / "trial of option C on 2026-12-01" / "reports read.tsv"
OUTPUT = HERE / "reports of option C to read (input of the order).tsv"
COLUMNS = ["company_number", "values_missing", "cik", "name", "form", "date_filed", "address", "fiscal_year_end", "report_of_the_row"]


def main() -> int:
    if OUTPUT.exists():
        print(f"refused | the table exists | {OUTPUT.name}")
        return 2
    with open(TRIAL, encoding="utf-8", newline="") as handle:
        read_in_the_trial = {row["address"] for row in csv.DictReader(handle, delimiter="\t") if row["outcome"] == "read"}
    counts, out = Counter(), []
    with open(TABLE, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if not (row["current_section_tagged_in_the_report"] == "current assets tagged, current liabilities not tagged" and row["H03_total_liabilities"] and not row["C17_current_liabilities"]
                    and not row["C18_noncurrent_liabilities"] and not row["C17_current_liabilities_approximated_from_maturities"] and row["report"]):
                continue
            address = f"https://www.sec.gov/Archives/edgar/data/{row['company_number']}/{row['report']}.txt"
            if address in read_in_the_trial:
                counts["rows whose report was read in the trial (not listed again)"] += 1
                continue
            out.append({"company_number": row["company_number"], "values_missing": 1, "cik": row["company_number"], "name": "", "form": "", "date_filed": row["date_filed"], "address": address,
                        "fiscal_year_end": row["fiscal_year_end"], "report_of_the_row": row["report"]})
    with open(OUTPUT, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(out)
    for label, count in sorted(counts.items()):
        print(f"{label} | {count}")
    print(f"written | {OUTPUT.name} | rows {len(out)} | reports {len({row['address'] for row in out})} | companies {len({row['cik'] for row in out})}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
