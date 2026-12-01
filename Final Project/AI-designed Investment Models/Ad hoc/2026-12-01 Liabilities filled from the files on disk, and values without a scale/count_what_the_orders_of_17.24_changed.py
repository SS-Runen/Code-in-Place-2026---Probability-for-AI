#!/usr/bin/env python3
"""Three counts for the AI's note on the orders of 17.24 on 2026-12-01 (decision record, entries 482 to 484), first printed by commands typed in the session and saved here so that each number has an output:
  1. the reports of option C (rows whose report tags current assets and no current liabilities) that the SEC's statement data sets on disk hold, and their balance-sheet lines that name current liabilities;
  2. the values of the report text that the build of 16:30 had scaled from another row (rule of entry 480), against the table of `General tools/find_scales_in_report_text.py`: the same scale, another, or none;
  3. whether the outputs of stages 4 and 6 after rule R7 have the same bytes as before it.
Written by the AI (Claude Opus 5.5) on 2026-12-01. Reads files on disk only; writes nothing. Run from the variant folder: python -I -B "<this file>"          Output: labels and data only.
"""
import csv
import filecmp
import io
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
PROCESSED = PROJECT / "Processed data"
TABLE = PROCESSED / "Tables of measures" / "company measures by fiscal year.tsv"
BUILD_1630 = PROCESSED / "Tables of measures, company tables of the build of 2026-12-01 16.30 (superseded 2026-12-01, scales of report text taken from rows that did not line up across a report's documents)"
SCALES_TABLE = PROCESSED / "Values from report text" / "scales found in the report texts.tsv"
PAIRS = ((PROCESSED / "Company profit, run of 2026-12-01 12.58 for 21,316 companies (superseded 2026-12-01, 407 companies were left out under rule R7)", PROCESSED / "Company profit",
          ("profit by company and year.tsv", "profit for other periods.tsv")),
         (PROCESSED / "Company item values, run of 2026-12-01 16.24 for 16,170 companies (superseded 2026-12-01, 407 companies were left out under rule R7)", PROCESSED / "Company item values",
          ("item values by company and fiscal year.tsv.gz", "current section of each report.tsv", "fiscal years corrected or left out.tsv", "values in another unit than the row's currency.tsv")))


def main() -> int:
    reports = set()
    with open(TABLE, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["current_section_tagged_in_the_report"] == "current assets tagged, current liabilities not tagged" and row["H03_total_liabilities"] and not row["C17_current_liabilities"]:
                reports.add(row["report"])
    print(f"1 | reports of option C | {len(reports)}")
    for path in (PROJECT / "Data downloads" / "SEC financial statement data sets" / "2026q3.zip", PROJECT / "Data downloads" / "SEC notes data sets" / "2026_04_notes.zip"):
        with zipfile.ZipFile(path) as archive:
            sub = next(name for name in archive.namelist() if name.startswith("sub."))
            with archive.open(sub) as handle:
                text = io.TextIOWrapper(handle, encoding="utf-8", errors="replace")
                next(text)
                held = {line.split("\t", 1)[0] for line in text} & reports
            lines = 0
            pre = next((name for name in archive.namelist() if name.startswith("pre.")), None)
            if pre and held:
                with archive.open(pre) as handle:
                    text = io.TextIOWrapper(handle, encoding="utf-8", errors="replace")
                    header = next(text).rstrip("\n").split("\t")
                    adsh, statement, label = header.index("adsh"), header.index("stmt"), header.index("plabel")
                    for line in text:
                        cells = line.rstrip("\n").split("\t")
                        lines += len(cells) > label and cells[adsh] in held and cells[statement] == "BS" and bool(re.search(r"current\s+liabilities", cells[label], re.I))
        print(f"1 | {path.name} | reports of option C in it {len(held)} | their balance-sheet lines that name current liabilities {lines}")
    table = {(row["company_number"], row["item"], row["year"], row["number_as_printed"]): row["scale_found"] for row in csv.DictReader(open(SCALES_TABLE, encoding="utf-8", newline=""), delimiter="\t")}
    counts = Counter()
    with open(BUILD_1630 / "company values from report text.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if "is that of" not in row["note"]:
                continue
            found = table.get((row["company_number"], row["item"], row["year"], row["number_with_its_sign"]))
            counts["not in the table of the texts" if found is None else "no scale in the table of the texts" if found == "" else "the same scale" if found == row["scale"] else "another scale"] += 1
    for label, count in sorted(counts.items()):
        print(f"2 | values scaled from another row in the build of 16:30 | {label} | {count}")
    for before, after, names in PAIRS:
        for name in names:
            print(f"3 | {after.name}/{name} | the same bytes as before rule R7 | {'yes' if filecmp.cmp(before / name, after / name, shallow=False) else 'no'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
