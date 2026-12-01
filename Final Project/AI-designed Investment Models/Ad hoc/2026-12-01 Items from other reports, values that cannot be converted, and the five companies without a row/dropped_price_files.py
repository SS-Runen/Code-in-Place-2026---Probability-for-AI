#!/usr/bin/env python3
"""The price files on disk of the companies that stand in the list of companies left out, written as a table that marks them as dropped (one-off; written by the AI, Claude Fable 5.2, on 2026-12-01; decision record, entry 465).

The same step as the command sources of `Ad hoc/2026-11-30 One annual report for each fiscal year, and years of accrual/after_the_change.py`, for the list as it stands today. The student's rule of entry 234: the
source files of a dropped company need not be removed; they are marked as dropped. This table is the mark for the price files: it names every price file under `Data downloads/` that a table of pairs of company and
symbol (the one in force and every kept one) names for a listed company and that is on disk. NO FILE IS DELETED OR CHANGED. A file that is also the file of a covered company (two companies can share a symbol's
file) is marked so. Without --write nothing is written; an existing table is not replaced.
Run from the variant folder:  python -I -B "<this file>" --name "<file name of the new table>" [--write]      Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
PROCESSED = PROJECT / "Processed data"
LIST = PROJECT / "Companies left out of the collection.tsv"
COVERAGE = PROCESSED / "Collection coverage" / "companies.tsv"
MAX_ROWS = 1_000_000


def table(path: Path):
    with open(path, encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle, delimiter="\t")):
            if number >= MAX_ROWS:
                raise ValueError(f"{path.name} has more rows than MAX_ROWS")
            yield row


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--name", required=True, help="the file name of the new table, in `Processed data/Companies left out/`")
    parser.add_argument("--write", action="store_true")
    arguments = parser.parse_args(argv)
    target = PROCESSED / "Companies left out" / arguments.name
    left_out = {row["company_number"]: row["rule"][:2] for row in table(LIST)}
    covered = {row["company_number"] for row in table(COVERAGE) if row["covered"] == "yes"}
    in_force = PROCESSED / "Tables of measures" / "price files by company and symbol.tsv"
    pair_tables = [in_force] + sorted(path / "price files by company and symbol.tsv" for path in PROCESSED.glob("Tables of measures, price tables of the build*") if (path / "price files by company and symbol.tsv").is_file())
    named: dict[tuple[str, str, str, str], str] = {}
    of_a_covered_company: set[tuple[str, str]] = set()
    for path in pair_tables:
        for row in table(path):
            if row["company_number"] in left_out:
                named.setdefault((row["company_number"], row["symbol"], row["provider"], row["file"]), path.parent.name[:70])
            elif row["company_number"] in covered and path == in_force:
                of_a_covered_company.add((row["provider"], row["file"]))
    on_disk = [key for key in sorted(named, key=lambda key: (int(key[0]), key[1])) if (PROJECT / "Data downloads" / key[2] / key[3]).is_file()]
    files = {(key[2], key[3]) for key in on_disk}
    print(f"sources | tables of pairs read {len(pair_tables)} | pairs of a company left out and a price file named in one of them {len(named)} | of them with the file on disk {len(on_disk)} | companies {len({key[0] for key in on_disk})} | files {len(files)}"
          f" | of the files, also the file of a covered company {len(files & of_a_covered_company)}")
    print(f"sources | pairs by the rule of the company | {dict(sorted(Counter(left_out[key[0]] for key in on_disk).items()))}")
    if not arguments.write:
        print("dry run | nothing was written; pass --write to write the table")
        return 0
    if target.exists():
        print(f"refused | the table exists and is not replaced: {target.name}")
        return 2
    with open(target, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["company_number", "rule_of_the_list", "symbol", "provider", "file_under_Data_downloads", "bytes", "also_the_file_of_a_covered_company", "state"])
        for company, symbol, provider, name in on_disk:
            writer.writerow([company, left_out[company], symbol, provider, f"{provider}/{name}", (PROJECT / "Data downloads" / provider / name).stat().st_size, "yes" if (provider, name) in of_a_covered_company else "no",
                             "dropped: the company was left out; no table of measures reads the file for this company; the file is on disk and was not deleted"])
    print(f"written | {target.relative_to(PROJECT)} | rows {len(on_disk)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
