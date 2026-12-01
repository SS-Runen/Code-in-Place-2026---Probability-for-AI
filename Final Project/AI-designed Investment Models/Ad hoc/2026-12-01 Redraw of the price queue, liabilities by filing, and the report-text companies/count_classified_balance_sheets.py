#!/usr/bin/env python3
"""For the fiscal years of the company table that hold total liabilities but neither current nor non-current liabilities: does the row's report tag current assets or current liabilities at all (a balance sheet with a
current section), or neither (a balance sheet without one)? Counted for option B of the note on the answers of 14.16 in this folder.

Written by the AI (Claude Opus 5.5) on 2026-12-01 (decision record, entry 478). Reads `Processed data/Tables of measures/company measures by fiscal year.tsv` and, for the companies concerned, their files in
`Data downloads/SEC company facts/companyfacts.zip` (one company at a time, never unpacked; no request). Writes nothing but its output.
A report "tags a current section" if it holds any fact, for any date, under us-gaap AssetsCurrent or LiabilitiesCurrent or ifrs-full CurrentAssets or CurrentLiabilities. The count says nothing about
why stage 6 found no current liabilities for the row where the report has such a tag (another date, another unit, or a tag only for an earlier year).
Run from the variant folder: python -I -B "<this file>"          Output: labels and data only.
"""
from __future__ import annotations

import csv
import json
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
TABLE = PROJECT / "Processed data" / "Tables of measures" / "company measures by fiscal year.tsv"
ARCHIVE = PROJECT / "Data downloads" / "SEC company facts" / "companyfacts.zip"
CURRENT_TAGS = {"us-gaap": ("AssetsCurrent", "LiabilitiesCurrent"), "ifrs-full": ("CurrentAssets", "CurrentLiabilities")}
MAX_MEMBER_BYTES = 400_000_000


def reports_with_a_current_section(facts: dict) -> dict[str, set[str]]:
    """{accession number: the current tags it holds} from a company's file of tagged facts. Pure."""
    found: dict[str, set[str]] = defaultdict(set)
    for taxonomy, tags in CURRENT_TAGS.items():
        for tag in tags:
            for unit_rows in facts.get("facts", {}).get(taxonomy, {}).get(tag, {}).get("units", {}).values():
                for row in unit_rows:
                    found[row.get("accn", "")].add(tag)
    return found


def main() -> int:
    rows_by_company: dict[str, list[dict]] = defaultdict(list)
    with open(TABLE, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["H03_total_liabilities"].strip() and not row["C17_current_liabilities"].strip() and not row["C18_noncurrent_liabilities"].strip():
                rows_by_company[row["company_number"]].append(row)
    archive = zipfile.ZipFile(ARCHIVE)
    members = {name[3:13].lstrip("0"): name for name in archive.namelist() if name.startswith("CIK") and name.endswith(".json")}
    counts, companies = Counter(), defaultdict(Counter)
    for company, rows in sorted(rows_by_company.items(), key=lambda item: int(item[0])):
        name = members.get(company)
        if name is None or archive.getinfo(name).file_size > MAX_MEMBER_BYTES:
            for row in rows:
                counts[(row["kind"], "no file of tagged facts read")] += 1
            continue
        with archive.open(name) as member:
            current = reports_with_a_current_section(json.load(member))
        for row in rows:
            state = "the row's report tags a current section" if current.get(row["report"]) else "the row's report tags no current section"
            counts[(row["kind"], state)] += 1
            companies[row["kind"]][state] += 0
            if current.get(row["report"]):   # added at 14:46: which current tags the report holds (a second run; the first run's output is kept under a name that says so). The totals below print these two lines a second time, with the same numbers
                counts[("all kinds", "of the reports with a current section, those that tag current liabilities" if current[row["report"]] & {"LiabilitiesCurrent", "CurrentLiabilities"} else "of the reports with a current section, those that tag current assets only")] += 1
        if not any(current.get(row["report"]) for row in rows):
            companies["all kinds"]["companies none of whose rows of this kind has a report with a current section"] += 1
    total = Counter()
    for (kind, state), count in sorted(counts.items()):
        total[state] += count
        print(f"rows with total liabilities and neither part | {kind} | {state} | {count}")
    for state, count in sorted(total.items()):
        print(f"rows with total liabilities and neither part | all kinds | {state} | {count}")
    print(f"companies with such rows | {len(rows_by_company)} | " + " | ".join(f"{label} {count}" for label, count in companies["all kinds"].items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
