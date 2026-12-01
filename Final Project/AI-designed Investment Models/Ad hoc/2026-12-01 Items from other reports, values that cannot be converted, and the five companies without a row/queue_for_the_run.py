#!/usr/bin/env python3
"""The queue of the keyed draw without the rows of the companies that stand in the list of companies left out on 2026-12-01 (one-off; written by the AI, Claude Fable 5.2, on 2026-12-01; decision record, entry 465).

The same step as the command queue of `Ad hoc/2026-11-30 One annual report for each fiscal year, and years of accrual/after_the_change.py`, for the list as it stands today:
the queue `Processed data/Price collection/price queue of the keyed draw.tsv` (written at 13:40 on 2026-11-30 and fixed) is copied without the rows of the listed companies. Order, ranks, chances and every other cell stay
as they are: rows are only left out; the queue is NOT built anew. The loop of the price tool would pass the same rows over by itself (`rows_to_fetch` of `General tools/price_collection.py`); the file is written so that
the first lines of the run's output show no row passed over, and a reader of the queue file sees no listed company in it.
Printed: the rows of the queue, the rows of listed companies, the rows kept; for the queue as drawn, the file of 22:40 on 2026-11-30 and the queue without the listed companies: the symbols still to fetch, the rank
that the first PLANNED_SYMBOLS symbols reach, and how many of those symbols belong to listed companies; and what `rows_to_fetch` reads from the file of 22:40 and from the new file (the same rows, if the loop's own
safety net works). No request is sent. Without --write nothing is written; an existing file is not replaced.
Run from the variant folder:  python -I -B "<this file>" --name "<file name of the new queue>" [--write]      Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
PROCESSED = PROJECT / "Processed data"
LIST = PROJECT / "Companies left out of the collection.tsv"
QUEUE = PROCESSED / "Price collection" / "price queue of the keyed draw.tsv"
QUEUE_OF_22_40 = PROCESSED / "Price collection" / "price queue of the keyed draw, without the 165 companies left out by 22.27 on 2026-11-30 (rows left out, nothing else changed).tsv"
PLANNED_SYMBOLS = 425   # 400 requests at the first provider in eight hours (50 an hour) and 25 at the second (its allowance of a day)
MAX_ROWS = 200_000


def table(path: Path):
    with open(path, encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle, delimiter="\t")):
            if number >= MAX_ROWS:
                raise ValueError(f"{path.name} has more rows than MAX_ROWS")
            yield row


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def price_tool():
    spec = importlib.util.spec_from_file_location("price_collection", PROJECT / "General tools" / "price_collection.py")
    tool = importlib.util.module_from_spec(spec)
    sys.modules["price_collection"] = tool
    spec.loader.exec_module(tool)
    return tool


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--name", required=True, help="the file name of the new queue, in the folder of the price collection")
    parser.add_argument("--write", action="store_true", help="write the new queue; without it nothing is written")
    arguments = parser.parse_args(argv)
    target = PROCESSED / "Price collection" / arguments.name
    tool = price_tool()
    left_out = {row["company_number"] for row in table(LIST)}
    with open(QUEUE, encoding="utf-8", newline="") as handle:
        lines = handle.read().split("\n")
    position = lines[0].split("\t").index("company_number")
    kept = [lines[0]] + [line for line in lines[1:] if line and line.split("\t")[position] not in left_out]
    rows = list(table(QUEUE))
    of_22_40 = list(table(QUEUE_OF_22_40))
    print(f"queue | rows {len(rows)} | rows of the {len(left_out)} companies left out {sum(1 for row in rows if row['company_number'] in left_out)} | rows kept {len(kept) - 1} | rows of the file of 22:40 on 2026-11-30 {len(of_22_40)} | of them, rows of companies left out since {sum(1 for row in of_22_40 if row['company_number'] in left_out)}")
    files, given_up = set(tool.files_on_disk()), tool.symbols_given_up("Tiingo")
    for label, queue in (("the queue as it was drawn", [row for row in rows if row["state"] == "to fetch"]), ("the file of 22:40 on 2026-11-30", [row for row in of_22_40 if row["state"] == "to fetch"]),
                         ("the queue without the companies left out", [row for row in rows if row["state"] == "to fetch" and row["company_number"] not in left_out])):
        wanted = tool.symbols_wanted(queue, files, given_up)
        taken = wanted[:PLANNED_SYMBOLS]
        print(f"queue | {label} | symbols still to fetch {len(wanted)} | the first {PLANNED_SYMBOLS} symbols reach rank {taken[-1][0] if taken else 'none'} | companies among them {len({company for _rank, company, _symbol in taken})} | "
              f"of the {PLANNED_SYMBOLS} symbols, for companies left out {sum(1 for _rank, company, _symbol in taken if company in left_out)}")
    covered = {row["company_number"] for row in table(PROCESSED / "Collection coverage" / "companies.tsv") if row["covered"] == "yes"}   # added 2026-12-01 at 13:10 by Claude Opus 5.5
    print(f"coverage | rows of the new queue still to fetch whose company is not covered now {sum(1 for line in kept[1:] if line.split(chr(9))[position] not in covered and line.split(chr(9))[lines[0].split(chr(9)).index('state')] == 'to fetch')} | companies of the queue {len({line.split(chr(9))[position] for line in kept[1:]})}")
    read_of_22_40 = [(row["rank"], row["company_number"]) for row in tool.rows_to_fetch(QUEUE_OF_22_40)]
    print(f"the loop's own reading | the file of 22:40 on 2026-11-30 | rows to fetch that the loop reads {len(read_of_22_40)} | rows it passes over because their company is listed {sum(1 for row in of_22_40 if row['state'] == 'to fetch' and row['company_number'] in left_out)}")
    if target.exists():
        read_new = [(row["rank"], row["company_number"]) for row in tool.rows_to_fetch(target)]
        print(f"the loop's own reading | {target.name} | rows {sum(1 for _row in table(target))} | rows to fetch that the loop reads {len(read_new)} | the same rows as from the file of 22:40 {read_new == read_of_22_40} | SHA-256 begins {sha256_of(target)[:16]}")
    if not arguments.write:
        print("dry run | nothing was written; pass --write to write the queue without the companies left out")
        return 0
    if target.exists():
        print(f"refused | the table exists and is not replaced: {target.name}")
        return 2
    target.write_text("\n".join(kept) + "\n", encoding="utf-8")
    read_new = [(row["rank"], row["company_number"]) for row in tool.rows_to_fetch(target)]
    print(f"written | {target.relative_to(PROJECT)} | rows {len(kept) - 1} | rows to fetch that the loop reads {len(read_new)} | the same rows as from the file of 22:40 {read_new == read_of_22_40} | SHA-256 begins {sha256_of(target)[:16]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
