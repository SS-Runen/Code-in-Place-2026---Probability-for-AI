#!/usr/bin/env python3
"""The loader: the one way in which a model or simulation reads the training copy or the test copy of a table.

Written by the AI (Claude Fable 5.2) on 2026-11-25, on the student's rulings (decision record, entries 144 and 145).

The student's rule for the test set, in the student's words: "You may view and run tests against the test set, but
ensure that no metrics and measures done on the test set influence the predictions, measures, and calculations done
on the training set. Model parameters and hyper-parameters should be set based on training set data then applied to
the test set."

What the loader does to keep that rule checkable:
  - Every reading gets a receipt: split, side, table, SHA-256 of the copy, number of rows, time, who, purpose.
  - Every reading of the TEST side is written as a line into "<splits folder>/Test set readings.csv" before any row
    is handed out, and it needs a purpose in words. The list is only ever added to.
  - The loader cannot tell whether a result from the test side later influenced a choice on the training side. It
    makes every reading visible, so that a person can check the order of events.

Use from code:
    rows, receipt = open_table("master", "training", "companies.tsv", who="model X", purpose="fit")
    for row in rows: ...
Command line (prints a receipt and reads nothing else):
    python -I -B data_loader.py receipt --split-name master --side test --table companies.tsv --who "..." --purpose "..."
Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import sys
from pathlib import Path
from typing import Iterator

PROJECT = Path(__file__).resolve().parent.parent
DEFAULT_SPLITS_FOLDER = PROJECT / "Data splits"
SIDE_FOLDERS = {"training": "training", "test": "test (locked)"}
READINGS_FILE = "Test set readings.csv"
READINGS_COLUMNS = ["time", "split", "table", "sha256", "rows", "who", "purpose"]
MAX_ROWS = 20_000_000


def sha256_and_rows(path: Path) -> tuple[str, int]:
    """SHA-256 of a file and its number of data rows (lines after the header), read in blocks."""
    digest = hashlib.sha256()
    lines = 0
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
            lines += block.count(b"\n")
    return digest.hexdigest(), max(lines - 1, 0)


def record_test_reading(splits_folder: Path, receipt: dict) -> None:
    """Add one line to the list of readings of the test side; the list is created with its header if it is not there."""
    path = splits_folder / READINGS_FILE
    is_new = not path.exists()
    with open(path, "a", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        if is_new:
            writer.writerow(READINGS_COLUMNS)
        writer.writerow([receipt[column] for column in READINGS_COLUMNS])


def rows_of(path: Path, delimiter: str) -> Iterator[dict]:
    with open(path, newline="", encoding="utf-8") as handle:
        for number, row in enumerate(csv.DictReader(handle, delimiter=delimiter)):
            if number > MAX_ROWS:
                raise ValueError("the table has more rows than the limit")
            yield row


def open_table(split_name: str, side: str, table: str, who: str, purpose: str, delimiter: str = "\t",
               splits_folder: Path = DEFAULT_SPLITS_FOLDER) -> tuple[Iterator[dict], dict]:
    """Return (rows, receipt) for one copy of a table. A reading of the test side is recorded before any row is handed out."""
    if side not in SIDE_FOLDERS:
        raise ValueError("the side must be 'training' or 'test'")
    if not who.strip():
        raise ValueError("say who reads: the name of the model, simulation or person")
    if side == "test" and not purpose.strip():
        raise ValueError("a reading of the test side needs a purpose in words")
    splits_folder = Path(splits_folder)
    path = splits_folder / split_name / SIDE_FOLDERS[side] / table
    if not path.is_file():
        raise FileNotFoundError(f"no {side} copy of {table} in the split {split_name}")
    digest, rows = sha256_and_rows(path)
    receipt = {"time": dt.datetime.now().isoformat(timespec="seconds"), "split": split_name, "side": side, "table": table,
               "sha256": digest, "rows": rows, "who": who, "purpose": purpose}
    if side == "test":
        record_test_reading(splits_folder, receipt)
    return rows_of(path, delimiter), receipt


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    receipt = commands.add_parser("receipt", help="print the receipt for one copy; a test-side receipt is recorded like any other reading")
    receipt.add_argument("--split-name", required=True)
    receipt.add_argument("--side", required=True, choices=sorted(SIDE_FOLDERS))
    receipt.add_argument("--table", required=True)
    receipt.add_argument("--who", required=True)
    receipt.add_argument("--purpose", default="")
    receipt.add_argument("--splits-folder", default=str(DEFAULT_SPLITS_FOLDER))
    arguments = parser.parse_args()
    try:
        _rows, found = open_table(arguments.split_name, arguments.side, arguments.table, arguments.who, arguments.purpose, splits_folder=Path(arguments.splits_folder))
    except (ValueError, FileNotFoundError) as error:
        print(f"refused | {error}")
        return 2
    print(" | ".join(f"{key} {value}" for key, value in found.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
