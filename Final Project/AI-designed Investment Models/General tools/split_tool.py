#!/usr/bin/env python3
"""The split tool: puts units (companies) on the training side or the test side, and copies processed tables accordingly.

Written by the AI (Claude Fable 5.2) on 2026-11-25, on the student's rulings (decision record, entries 33, 126, 127,
143): one master split; the unit is the company; the stratum is the industry division; one in five of each stratum
goes to the test side; no minimum per stratum.

How a side is decided. Inside each stratum the units are ordered by the SHA-256 of the text
"<seed text>|<split name>|<stratum>|<unit>", and the first k units of that order go to the test side, where k is the
stated share of the stratum's size, rounded to the nearest whole number (a half rounds up). No random generator, no
clock and no outcome is used: the same seed text, split name and list of units always give the same split.

Commands
  make    Read a table of units, decide the sides, write "<splits folder>/<split name>/units.csv" and add an entry to
          "Split register.md". The seed text is given by the person who runs the command.
  check   Decide the sides again from the register's entry and compare with units.csv; count the shares per stratum.
  copy    Write the training copy and the test copy of one processed table, by the unit of each row. Rows whose unit is
          not in the split are left out and counted.

Nothing is replaced unless the person running the script passes --overwrite.

Run:  python -I -B split_tool.py make|check|copy ...   (see --help of each command)
Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
DEFAULT_SPLITS_FOLDER = PROJECT / "Data splits"
MAX_ROWS = 20_000_000
SIDES = ("training", "test")
SIDE_FOLDERS = {"training": "training", "test": "test (locked)"}


def order_key(seed_text: str, split_name: str, stratum: str, unit: str) -> str:
    return hashlib.sha256(f"{seed_text}|{split_name}|{stratum}|{unit}".encode("utf-8")).hexdigest()


def test_count(size: int, numerator: int, denominator: int) -> int:
    """The stated share of a stratum's size, rounded to the nearest whole number; a half rounds up."""
    return (2 * size * numerator + denominator) // (2 * denominator)


def assign_sides(units: list[tuple[str, str]], seed_text: str, split_name: str, numerator: int, denominator: int) -> dict[str, str]:
    """Return {unit: 'training' or 'test'} for a list of (unit, stratum). A unit may appear only once."""
    if not 0 < numerator < denominator:
        raise ValueError("the share must lie between 0 and 1")
    by_stratum: dict[str, list[str]] = {}
    seen: set[str] = set()
    for unit, stratum in units:
        if unit in seen:
            raise ValueError(f"the unit {unit} appears more than once")
        seen.add(unit)
        by_stratum.setdefault(stratum, []).append(unit)
    sides: dict[str, str] = {}
    for stratum, members in by_stratum.items():
        ordered = sorted(members, key=lambda unit: order_key(seed_text, split_name, stratum, unit))
        cut = test_count(len(ordered), numerator, denominator)
        for position, unit in enumerate(ordered):
            sides[unit] = "test" if position < cut else "training"
    return sides


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def read_units(table: Path, unit_column: str, stratum_column: str, delimiter: str) -> list[tuple[str, str]]:
    units = []
    with open(table, newline="", encoding="utf-8") as handle:
        for number, row in enumerate(csv.DictReader(handle, delimiter=delimiter)):
            if number > MAX_ROWS:
                raise ValueError("the table of units has more rows than the limit")
            units.append((row[unit_column], row[stratum_column]))
    return units


def read_sides(split_folder: Path) -> dict[str, tuple[str, str]]:
    """Return {unit: (stratum, side)} from units.csv of a split."""
    found = {}
    with open(split_folder / "units.csv", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            found[row["unit"]] = (row["stratum"], row["side"])
    return found


def parse_share(text: str) -> tuple[int, int]:
    numerator, _, denominator = text.partition("/")
    return int(numerator), int(denominator)


def command_make(arguments: argparse.Namespace) -> int:
    splits_folder = Path(arguments.splits_folder)
    split_folder = splits_folder / arguments.split_name
    units_file = split_folder / "units.csv"
    if units_file.exists() and not arguments.overwrite:
        print(f"refused | the split {arguments.split_name} exists; pass --overwrite to replace it")
        return 2
    if not arguments.seed_text.strip():
        print("refused | a seed text is needed; the person who runs the command gives it")
        return 2
    numerator, denominator = parse_share(arguments.share)
    table = Path(arguments.units_table)
    units = read_units(table, arguments.unit_column, arguments.stratum_column, arguments.delimiter)
    sides = assign_sides(units, arguments.seed_text, arguments.split_name, numerator, denominator)
    split_folder.mkdir(parents=True, exist_ok=True)
    with open(units_file, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["unit", "stratum", "side"])
        for unit, stratum in sorted(units):
            writer.writerow([unit, stratum, sides[unit]])
    entry = {"split": arguments.split_name, "made": dt.datetime.now().isoformat(timespec="seconds"), "unit": arguments.unit_column,
             "stratum": arguments.stratum_column, "share": arguments.share, "seed_text": arguments.seed_text, "units_table": str(table),
             "units_table_sha256": sha256_of(table), "units": len(units), "test_units": sum(1 for side in sides.values() if side == "test"),
             "units_file_sha256": sha256_of(units_file), "decided_by": arguments.decided_by}
    with open(split_folder / "split entry.json", "w", encoding="utf-8") as handle:
        json.dump(entry, handle, indent=1)
    register = splits_folder / "Split register.md"
    new_register = not register.exists()
    with open(register, "a", encoding="utf-8") as handle:
        if new_register:
            handle.write("# Split register\n\nOne line per split, added by `General tools/split_tool.py`. A line is never changed; a split that is made again gets a new line.\n\n| Split | Made | Unit | Stratum | Share | Seed text | Units | On the test side | Table of units (SHA-256) | Decided by |\n|---|---|---|---|---|---|---|---|---|---|\n")
        handle.write(f"| {entry['split']} | {entry['made']} | {entry['unit']} | {entry['stratum']} | {entry['share']} | {entry['seed_text']} | {entry['units']} | {entry['test_units']} | `{table.name}` ({entry['units_table_sha256'][:16]}) | {entry['decided_by']} |\n")
    print(f"written | {units_file} | units {entry['units']} | on the test side {entry['test_units']}")
    return 0


def command_check(arguments: argparse.Namespace) -> int:
    split_folder = Path(arguments.splits_folder) / arguments.split_name
    with open(split_folder / "split entry.json", encoding="utf-8") as handle:
        entry = json.load(handle)
    stored = read_sides(split_folder)
    numerator, denominator = parse_share(entry["share"])
    again = assign_sides([(unit, stratum) for unit, (stratum, _side) in stored.items()], entry["seed_text"], entry["split"], numerator, denominator)
    differing = sum(1 for unit, (_stratum, side) in stored.items() if again[unit] != side)
    per_stratum: dict[str, list[int]] = {}
    for _unit, (stratum, side) in stored.items():
        counts = per_stratum.setdefault(stratum, [0, 0])
        counts[side == "test"] += 1
    failures = differing
    print(f"units | {len(stored)} | sides that differ from a fresh calculation | {differing}")
    for stratum in sorted(per_stratum):
        training, test = per_stratum[stratum]
        expected = test_count(training + test, numerator, denominator)
        failures += test != expected
        print(f"stratum | {stratum} | units {training + test} | test {test} | expected {expected} | {'pass' if test == expected else 'FAIL'}")
    print(f"failures | {failures}")
    return 1 if failures else 0


def command_copy(arguments: argparse.Namespace) -> int:
    split_folder = Path(arguments.splits_folder) / arguments.split_name
    stored = read_sides(split_folder)
    table = Path(arguments.table)
    targets = {side: split_folder / SIDE_FOLDERS[side] / table.name for side in SIDES}
    for target in targets.values():
        if target.exists() and not arguments.overwrite:
            print(f"refused | {target} exists; pass --overwrite to replace it")
            return 2
        target.parent.mkdir(parents=True, exist_ok=True)
    counts = {"training": 0, "test": 0, "left out": 0}
    with open(table, newline="", encoding="utf-8") as source, open(targets["training"], "w", encoding="utf-8", newline="") as training, open(targets["test"], "w", encoding="utf-8", newline="") as test:
        reader = csv.DictReader(source, delimiter=arguments.delimiter)
        writers = {"training": csv.DictWriter(training, fieldnames=reader.fieldnames, delimiter=arguments.delimiter, lineterminator="\n"),
                   "test": csv.DictWriter(test, fieldnames=reader.fieldnames, delimiter=arguments.delimiter, lineterminator="\n")}
        for writer in writers.values():
            writer.writeheader()
        for number, row in enumerate(reader):
            if number > MAX_ROWS:
                raise ValueError("the table has more rows than the limit")
            placed = stored.get(row[arguments.unit_column])
            if placed is None:
                counts["left out"] += 1
                continue
            writers[placed[1]].writerow(row)
            counts[placed[1]] += 1
    record = {"table": table.name, "source_sha256": sha256_of(table), "rows": counts, "copied": dt.datetime.now().isoformat(timespec="seconds"),
              "training_sha256": sha256_of(targets["training"]), "test_sha256": sha256_of(targets["test"])}
    with open(split_folder / f"copy record {table.name}.json", "w", encoding="utf-8") as handle:
        json.dump(record, handle, indent=1)
    print(f"copied | {table.name} | training rows {counts['training']} | test rows {counts['test']} | left out, unit not in the split {counts['left out']}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    make = commands.add_parser("make")
    make.add_argument("--units-table", required=True)
    make.add_argument("--unit-column", required=True)
    make.add_argument("--stratum-column", required=True)
    make.add_argument("--delimiter", default="\t")
    make.add_argument("--split-name", required=True)
    make.add_argument("--seed-text", required=True, help="any text; the person who runs the command chooses it")
    make.add_argument("--share", default="1/5", help="share of each stratum that goes to the test side, as a fraction")
    make.add_argument("--decided-by", required=True, help="who decided this split and where it is recorded, for the register")
    check = commands.add_parser("check")
    check.add_argument("--split-name", required=True)
    copy = commands.add_parser("copy")
    copy.add_argument("--split-name", required=True)
    copy.add_argument("--table", required=True)
    copy.add_argument("--unit-column", required=True)
    copy.add_argument("--delimiter", default="\t")
    for command in (make, check, copy):
        command.add_argument("--splits-folder", default=str(DEFAULT_SPLITS_FOLDER))
    for command in (make, copy):
        command.add_argument("--overwrite", action="store_true", help="replace existing output; only the person running the script decides this")
    arguments = parser.parse_args()
    return {"make": command_make, "check": command_check, "copy": command_copy}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main())
