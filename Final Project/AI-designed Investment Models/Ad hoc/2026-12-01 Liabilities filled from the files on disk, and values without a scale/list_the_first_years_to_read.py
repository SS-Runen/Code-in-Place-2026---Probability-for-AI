#!/usr/bin/env python3
"""The list for a reading of option G in full: every row of group G (see `pick_samples_for_options_e_and_g.py`) whose company filed an annual report within 400 days after the row's fiscal year end in the SEC's full
index on disk, with that report, less the 25 companies already read in the trial. Input of step 2 of section 12.1 of `Data collection pipeline.md` (the order by information gain).

Written by the AI (Claude Opus 5.5) on 2026-12-01 (decision record, entries 479 and 480), after the trial of option G: 15 of 25 reports read gave a balance sheet that could be tied to the row by its net income.
Reads files on disk only; sends no request. Output beside this program (refused if it exists): `first years to read (input of the order).tsv` with the columns company_number, values_missing (of C02, C03, H03, C17
and C18, how many the row lacks), cik, name, form, date_filed, address, fiscal_year_end, report_of_the_row.
Run from the variant folder: python -I -B "<this file>"          Output: labels and data only.
"""
from __future__ import annotations

import csv
import importlib.util
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "first years to read (input of the order).tsv"
TRIAL_PICKS = HERE / "picks of the trial of option G.tsv"
spec = importlib.util.spec_from_file_location("pick_samples", HERE / "pick_samples_for_options_e_and_g.py")
PICKS = importlib.util.module_from_spec(spec)
spec.loader.exec_module(PICKS)
ITEMS = (("C02", "C02_total_assets"), ("C03", "C03_equity"), ("H03", "H03_total_liabilities"), ("C17", "C17_current_liabilities"), ("C18", "C18_noncurrent_liabilities"))
COLUMNS = ["company_number", "values_missing", "cik", "name", "form", "date_filed", "address", "fiscal_year_end", "report_of_the_row"]


def main() -> int:
    if OUTPUT.exists():
        print(f"refused | the table exists | {OUTPUT.name}")
        return 2
    with open(TRIAL_PICKS, encoding="utf-8", newline="") as handle:
        read_in_the_trial = {row["cik"] for row in csv.DictReader(handle, delimiter="\t")}
    first_year: dict[str, str] = {}
    rows: list[dict] = []
    with open(PICKS.TABLE, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            rows.append({key: row[key] for key in ("company_number", "fiscal_year_end", "report", "C01_net_income") + tuple(column for _item, column in ITEMS)})
            if row["company_number"] not in first_year or row["fiscal_year_end"] < first_year[row["company_number"]]:
                first_year[row["company_number"]] = row["fiscal_year_end"]
    group = [row for row in rows if not row["C02_total_assets"] and row["fiscal_year_end"] == first_year[row["company_number"]] and row["C01_net_income"] and row["fiscal_year_end"] >= "2009-10-01"]
    wanted = {row["company_number"] for row in group}
    filings: dict[str, list[tuple[str, str, str, str]]] = {}
    for path in sorted(PICKS.INDEX_FOLDER.glob("full-index * form.gz")):
        import gzip
        with gzip.open(path, "rt", encoding="latin-1") as handle:
            for line in handle:
                match = PICKS.LINE.match(line.rstrip("\n"))
                if match and PICKS.ANNUAL.match(match.group(1)) and match.group(3) in wanted:
                    filings.setdefault(match.group(3), []).append((match.group(4), match.group(1), match.group(2).strip(), "https://www.sec.gov/Archives/" + match.group(5)))
    counts, out = Counter(), []
    for row in group:
        end = date.fromisoformat(row["fiscal_year_end"])
        found = sorted(filing for filing in filings.get(row["company_number"], []) if end < date.fromisoformat(filing[0]) <= end + timedelta(days=400))
        if row["company_number"] in read_in_the_trial:
            counts["rows of the group read in the trial (not listed again)"] += 1
            continue
        if not found:
            counts["rows of the group whose company filed no annual report within 400 days in the index on disk (not listed)"] += 1
            continue
        filed, form, name, address = found[0]
        out.append({"company_number": row["company_number"], "values_missing": sum(1 for _item, column in ITEMS if not row[column]), "cik": row["company_number"], "name": name, "form": form, "date_filed": filed,
                    "address": address, "fiscal_year_end": row["fiscal_year_end"], "report_of_the_row": row["report"]})
        counts[f"rows listed | form {form}"] += 1
    with open(OUTPUT, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(out)
    print(f"group G | rows {len(group)} | companies {len(wanted)}")
    for label, count in sorted(counts.items()):
        print(f"{label} | {count}")
    print(f"written | {OUTPUT.name} | rows {len(out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
