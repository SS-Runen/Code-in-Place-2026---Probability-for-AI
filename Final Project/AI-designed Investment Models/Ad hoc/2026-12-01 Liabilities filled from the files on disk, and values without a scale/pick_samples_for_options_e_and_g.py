#!/usr/bin/env python3
"""Draws keyed samples of fiscal years for a trial of options E and G (reading the text of reports at the SEC), and writes the tables of picks that `General tools/read_values_from_report_text.py run` reads.

Written by the AI (Claude Opus 5.5) on 2026-12-01 for the student's order of the afternoon (decision record, entry 479: "Attempt all options to fill in liability information using a synthesis of options A to G except
parts where new downloads that require token consumption or consumption of finite API call 'slots' is required. If an action can be done mostly through scripts, code, or API calls without a limit, you may do it.").
The SEC sets no number of requests a day, only a rate (`API rules of the data sources.md`, section 5.3); a trial measures what a full reading would give before it is asked for. Reads files on disk only; sends no request.

The groups (rows of `Processed data/Tables of measures/company measures by fiscal year.tsv`):
  E  a row with total liabilities and neither current nor non-current liabilities (nor their approximation), of a company that is not a bank or lender, other finance company or insurer, and whose report tags
     no current section (column current_section_tagged_in_the_report). What is fetched: the row's own report (column report).
  C  (added at 16:35 on 2026-12-01, after the trials of E and G) a row with total liabilities and neither current nor non-current liabilities (nor their approximation), of any kind of company, whose report tags current
     assets but no current liabilities (column current_section_tagged_in_the_report). What is fetched: the row's own report. Its table of picks is written only where it does not exist yet, so that the picks of E and G stay.
  G  a row without total assets that is the company's first fiscal year in the table, with a profit, and whose fiscal year ends from 2009-10-01 on, so that its annual report was filed from 2010 on and stands in the
     SEC's full index files on disk (`Data downloads/SEC full index/`, 2010 to 2026). What is fetched: the first annual report (form 10-K, 10-K405, 10-KSB, 10-KT, 20-F or 40-F, or such a form amended) that the
     company filed within 400 days after the fiscal year end. A row whose company filed none there is counted, and not picked.
The sample: in each group, the SAMPLE_SIZE companies whose rows have the smallest keyed places int(SHA-256(SEED | group | company | fiscal year end), 16), one row a company. The seed text was written before any result was seen.
Outputs beside this program (refused if they exist): `picks of the trial of option E.tsv` and `picks of the trial of option G.tsv` with the columns cik, name, form, date_filed, address (the reader's columns) and
fiscal_year_end, report_of_the_row. Run from the variant folder: python -I -B "<this file>"          Output: labels and data only.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import re
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
TABLE = PROJECT / "Processed data" / "Tables of measures" / "company measures by fiscal year.tsv"
INDEX_FOLDER = PROJECT / "Data downloads" / "SEC full index"
SEED = "trial of options E and G, 2026-12-01, entry 479"
SAMPLE_SIZE = 25
FINANCE = ("banks and lenders", "other finance", "insurers")
ANNUAL = re.compile(r"^(?:10-K|10-K405|10-KSB|10-KT|20-F|40-F)(?:/A)?$")
LINE = re.compile(r"^(\S+(?: \S+)*?)\s{2,}(.+?)\s{2,}(\d+)\s+(\d{4}-\d{2}-\d{2})\s+(edgar/\S+)\s*$")
OUTPUTS = {"E": HERE / "picks of the trial of option E.tsv", "G": HERE / "picks of the trial of option G.tsv", "C": HERE / "picks of the trial of option C.tsv"}
COLUMNS = ["cik", "name", "form", "date_filed", "address", "fiscal_year_end", "report_of_the_row"]


def place(group: str, company: str, end: str) -> int:
    """The keyed place of a row in its group. Pure."""
    return int(hashlib.sha256(f"{SEED}|{group}|{company}|{end}".encode("utf-8")).hexdigest(), 16)


def main() -> int:
    if all(path.exists() for path in OUTPUTS.values()):
        print("refused | every table of picks exists")
        return 2
    first_year: dict[str, str] = {}
    rows: list[dict] = []
    with open(TABLE, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            keep = {key: row[key] for key in ("company_number", "fiscal_year_end", "report", "date_filed", "kind", "C01_net_income", "C02_total_assets", "H03_total_liabilities", "C17_current_liabilities",
                                              "C18_noncurrent_liabilities", "C17_current_liabilities_approximated_from_maturities", "current_section_tagged_in_the_report")}
            rows.append(keep)
            if row["company_number"] not in first_year or row["fiscal_year_end"] < first_year[row["company_number"]]:
                first_year[row["company_number"]] = row["fiscal_year_end"]
    counts = Counter()
    groups: dict[str, list[dict]] = {"E": [], "G": [], "C": []}
    for row in rows:
        if (row["H03_total_liabilities"] and not row["C17_current_liabilities"] and not row["C18_noncurrent_liabilities"] and not row["C17_current_liabilities_approximated_from_maturities"]
                and row["kind"] not in FINANCE and row["current_section_tagged_in_the_report"] == "no current section tagged" and row["report"]):
            groups["E"].append(row)
        if (row["H03_total_liabilities"] and not row["C17_current_liabilities"] and not row["C18_noncurrent_liabilities"] and not row["C17_current_liabilities_approximated_from_maturities"]
                and row["current_section_tagged_in_the_report"] == "current assets tagged, current liabilities not tagged" and row["report"]):
            groups["C"].append(row)
        if not row["C02_total_assets"] and row["fiscal_year_end"] == first_year[row["company_number"]] and row["C01_net_income"] and row["fiscal_year_end"] >= "2009-10-01":
            groups["G"].append(row)
    for group, members in groups.items():
        counts[(group, "rows of the group")] = len(members)
        counts[(group, "companies of the group")] = len({row["company_number"] for row in members})
    # G: the annual reports of the companies of the group, from the full index files on disk
    wanted = {row["company_number"] for row in groups["G"]}
    filings: dict[str, list[tuple[str, str, str, str]]] = {}
    for path in sorted(INDEX_FOLDER.glob("full-index * form.gz")):
        with gzip.open(path, "rt", encoding="latin-1") as handle:
            for line in handle:
                match = LINE.match(line.rstrip("\n"))
                if match and ANNUAL.match(match.group(1)) and match.group(3) in wanted:
                    filings.setdefault(match.group(3), []).append((match.group(4), match.group(1), match.group(2).strip(), "https://www.sec.gov/Archives/" + match.group(5)))
    picks: dict[str, list[dict]] = {"E": [], "G": [], "C": []}
    for group, members in groups.items():
        taken: set[str] = set()
        for row in sorted(members, key=lambda row: place(group, row["company_number"], row["fiscal_year_end"])):
            if len(picks[group]) >= SAMPLE_SIZE:
                break
            if row["company_number"] in taken:
                continue
            if group in ("E", "C"):
                address = f"https://www.sec.gov/Archives/edgar/data/{row['company_number']}/{row['report']}.txt"
                picks[group].append({"cik": row["company_number"], "name": "", "form": "", "date_filed": row["date_filed"], "address": address, "fiscal_year_end": row["fiscal_year_end"], "report_of_the_row": row["report"]})
            else:
                end = date.fromisoformat(row["fiscal_year_end"])
                found = sorted(filing for filing in filings.get(row["company_number"], []) if end < date.fromisoformat(filing[0]) <= end + timedelta(days=400))
                if not found:
                    counts[("G", "rows drawn whose company filed no annual report within 400 days in the index on disk (not picked)")] += 1
                    continue
                filed, form, name, address = found[0]
                picks[group].append({"cik": row["company_number"], "name": name, "form": form, "date_filed": filed, "address": address, "fiscal_year_end": row["fiscal_year_end"], "report_of_the_row": row["report"]})
            taken.add(row["company_number"])
        counts[(group, "rows picked")] = len(picks[group])
        if OUTPUTS[group].exists():
            counts[(group, "table of picks written")] = 0   # kept as written before; the draw is the same, by the keyed places
            continue
        counts[(group, "table of picks written")] = 1
        with open(OUTPUTS[group], "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, COLUMNS, delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(picks[group])
    for (group, label), count in sorted(counts.items()):
        print(f"{group} | {label} | {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
