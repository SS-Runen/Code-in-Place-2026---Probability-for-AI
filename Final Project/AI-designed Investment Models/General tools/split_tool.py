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
  take-out  (added 2026-11-30 at the student's orders of 20:48 and 21:42; decision record, entries 459 and 461: companies that are left out of the collection, "and their associated training or test data rows are to be removed")
          Take units out of a split that was drawn, WITHOUT deciding any side again. The units named in a list are taken out of units.csv and written, with their stratum and the side they had, into "units taken out.csv"
          beside it; the entry of the split and the register get the new counts (the register gets a new line, no line is changed). The side of every unit that stays is the side of the draw. If the split were made again
          from the smaller list, the number of test units of a stratum could change and units near the cut could change sides; that is why the draw is kept and units are only taken out.
          After it, check decides the sides again for the units in force together with the units taken out, and builds the units file as drawn again from the two files; its SHA-256 must be the one of the entry.
          A copy of a table (command copy) leaves the rows of a unit that was taken out in neither copy, as for any unit that is not in the split.
  put-back  (added 2026-12-01 by Claude Opus 5.5 at the student's answers of 12:47 that day; decision record, entry 474: companies that were left out come back when the rules no longer hold for them)
          Put units that were taken out back into the split, each with the side it was drawn, WITHOUT deciding any side again. The units named in a list that are out of the split now are written back into units.csv
          and recorded, with their stratum, side and time, in "units put back.csv" beside it; "units taken out.csv" is not changed. A unit is out of the split when its last event in the two files is a take-out.
          The entry of the split and the register get the new counts (a new line in the register). Check then works as after a take-out: the units in force and the units out now together must give the draw.

Nothing is replaced unless the person running the script passes --overwrite.

Run:  python -I -B split_tool.py make|check|copy ...   (see --help of each command)
Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
DEFAULT_SPLITS_FOLDER = PROJECT / "Data splits"
MAX_ROWS = 20_000_000
SIDES = ("training", "test")
SIDE_FOLDERS = {"training": "training", "test": "test (locked)"}
TAKEN_OUT_FILE = "units taken out.csv"
TAKEN_OUT_COLUMNS = ["unit", "stratum", "side_as_drawn", "taken_out_on", "reason"]
PUT_BACK_FILE = "units put back.csv"
PUT_BACK_COLUMNS = ["unit", "stratum", "side_as_drawn", "put_back_on", "reason"]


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


def read_taken_out(split_folder: Path) -> dict[str, tuple[str, str]]:
    """Return {unit: (stratum, side as drawn)} of the units that are out of a split now: taken out after it was drawn and not put back since; {} if none are.
    Since 2026-12-01 a unit can be put back (command put-back): its last event in "units taken out.csv" and "units put back.csv" decides. Times are written to the microsecond since then (to the second before);
    a time to the second sorts before every time with microseconds in the same second. Of two events with the same time the put-back counts as the later."""
    events: dict[str, list[tuple]] = {}
    for name, time_column, order, kind in ((TAKEN_OUT_FILE, "taken_out_on", 0, "out"), (PUT_BACK_FILE, "put_back_on", 1, "back")):
        path = split_folder / name
        if path.is_file():
            with open(path, newline="", encoding="utf-8") as handle:
                for row in csv.DictReader(handle):
                    events.setdefault(row["unit"], []).append((row[time_column], order, kind, row["stratum"], row["side_as_drawn"]))
    current = {unit: max(found) for unit, found in events.items()}
    return {unit: (stratum, side) for unit, (_time, _order, kind, stratum, side) in current.items() if kind == "out"}


def units_file_text(units: dict[str, tuple[str, str]]) -> str:
    """The text of a units file for {unit: (stratum, side)}: the header and one line for each unit, in the order of (unit, stratum) as texts, exactly as command make writes it. Pure."""
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["unit", "stratum", "side"])
    for unit, stratum in sorted((unit, stratum) for unit, (stratum, _side) in units.items()):
        writer.writerow([unit, stratum, units[unit][1]])
    return buffer.getvalue()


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
    taken = read_taken_out(split_folder)
    in_both = sorted(set(stored) & set(taken))
    drawn = {**taken, **stored}   # the units as they were drawn: those in force and those taken out since, each with the side it got
    numerator, denominator = parse_share(entry["share"])
    again = assign_sides([(unit, stratum) for unit, (stratum, _side) in drawn.items()], entry["seed_text"], entry["split"], numerator, denominator)
    differing = sum(1 for unit, (_stratum, side) in drawn.items() if again[unit] != side)
    per_stratum: dict[str, list[int]] = {}
    for _unit, (stratum, side) in drawn.items():
        counts = per_stratum.setdefault(stratum, [0, 0])
        counts[side == "test"] += 1
    failures = differing + len(in_both)
    print(f"units | {len(drawn)} | sides that differ from a fresh calculation | {differing}")
    if taken or "units_taken_out" in entry:
        as_drawn = hashlib.sha256(units_file_text(drawn).encode("utf-8")).hexdigest()
        same_file = as_drawn == entry.get("units_file_sha256")
        same_counts = (len(stored), sum(1 for _stratum, side in stored.values() if side == "test"), len(taken)) == (entry.get("units_in_force"), entry.get("test_units_in_force"), entry.get("units_taken_out"))
        same_force = sha256_of(split_folder / "units.csv") == entry.get("units_file_in_force_sha256")
        failures += (not same_file) + (not same_counts) + (not same_force)
        print(f"units taken out | {len(taken)} | of them on the training side {sum(1 for _stratum, side in taken.values() if side == 'training')} | on the test side {sum(1 for _stratum, side in taken.values() if side == 'test')} | in both files {len(in_both)}")
        print(f"units in force | {len(stored)} | on the test side {sum(1 for _stratum, side in stored.values() if side == 'test')} | counts equal to the entry | {'yes' if same_counts else 'NO'} | units.csv has the SHA-256 of the entry | {'yes' if same_force else 'NO'}")
        print(f"as drawn | the units file built again from the units in force and the units taken out | SHA-256 {as_drawn[:16]} | equal to the SHA-256 of the draw in the entry | {'yes' if same_file else 'NO'}")
    for stratum in sorted(per_stratum):
        training, test = per_stratum[stratum]
        expected = test_count(training + test, numerator, denominator)
        failures += test != expected
        print(f"stratum | {stratum} | units {training + test} | test {test} | expected {expected} | {'pass' if test == expected else 'FAIL'}")
    print(f"failures | {failures}")
    return 1 if failures else 0


def command_take_out(arguments: argparse.Namespace) -> int:
    splits_folder = Path(arguments.splits_folder)
    split_folder = splits_folder / arguments.split_name
    with open(split_folder / "split entry.json", encoding="utf-8") as handle:
        entry = json.load(handle)
    stored = read_sides(split_folder)
    taken = read_taken_out(split_folder)
    list_file = Path(arguments.list)
    with open(list_file, newline="", encoding="utf-8") as handle:
        wanted = list(dict.fromkeys(row[arguments.unit_column] for row in csv.DictReader(handle, delimiter=arguments.delimiter)))
    to_take = [unit for unit in wanted if unit in stored]
    print(f"list | {list_file.name} | units named {len(wanted)} | in the split and to take out {len(to_take)} | taken out before {sum(1 for unit in wanted if unit in taken)} | never in the split {sum(1 for unit in wanted if unit not in stored and unit not in taken)}")
    if not to_take:
        print("nothing to take out | units.csv is left as it is")
        return 0
    if not arguments.overwrite:
        print(f"refused | units.csv would be written again without {len(to_take)} units; pass --overwrite to do so")
        return 2
    now = dt.datetime.now().isoformat(timespec="microseconds")   # microseconds since 2026-12-01, so that a take-out and a put-back in one second keep their order (read_taken_out)
    taken_file = split_folder / TAKEN_OUT_FILE
    is_new = not taken_file.is_file()
    with open(taken_file, "a", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        if is_new:
            writer.writerow(TAKEN_OUT_COLUMNS)
        for unit in to_take:
            writer.writerow([unit, stored[unit][0], stored[unit][1], now, arguments.reason])
    remaining = {unit: value for unit, value in stored.items() if unit not in set(to_take)}
    with open(split_folder / "units.csv", "w", encoding="utf-8", newline="") as handle:
        handle.write(units_file_text(remaining))
    entry.update(units_in_force=len(remaining), test_units_in_force=sum(1 for _stratum, side in remaining.values() if side == "test"), units_file_in_force_sha256=sha256_of(split_folder / "units.csv"),
                 units_taken_out=len(taken) + len(to_take), units_taken_out_file_sha256=sha256_of(taken_file))
    entry.setdefault("taken_out", []).append({"on": now, "units": len(to_take), "of_them_on_the_test_side": sum(1 for unit in to_take if stored[unit][1] == "test"), "list": list_file.name, "list_sha256": sha256_of(list_file),
                                              "reason": arguments.reason, "decided_by": arguments.decided_by})
    with open(split_folder / "split entry.json", "w", encoding="utf-8") as handle:
        json.dump(entry, handle, indent=1)
    with open(splits_folder / "Split register.md", "a", encoding="utf-8") as handle:
        handle.write(f"| {entry['split']} | {now}: {len(to_take)} units taken out of the split made {entry['made']}; no side was decided again | {entry['unit']} | {entry['stratum']} | {entry['share']} | {entry['seed_text']} | {entry['units_in_force']} | "
                     f"{entry['test_units_in_force']} | `units.csv` in force ({entry['units_file_in_force_sha256'][:16]}) | {arguments.decided_by} |\n")
    print(f"written | {split_folder / 'units.csv'} | units in force {entry['units_in_force']} | on the test side {entry['test_units_in_force']} | taken out now {len(to_take)} | taken out in all {entry['units_taken_out']}")
    return 0


def command_put_back(arguments: argparse.Namespace) -> int:
    """Put units that are out of the split now back into units.csv, each with the side it was drawn (see the program's text)."""
    splits_folder = Path(arguments.splits_folder)
    split_folder = splits_folder / arguments.split_name
    with open(split_folder / "split entry.json", encoding="utf-8") as handle:
        entry = json.load(handle)
    stored = read_sides(split_folder)
    out_now = read_taken_out(split_folder)
    list_file = Path(arguments.list)
    with open(list_file, newline="", encoding="utf-8") as handle:
        wanted = list(dict.fromkeys(row[arguments.unit_column] for row in csv.DictReader(handle, delimiter=arguments.delimiter)))
    to_put = [unit for unit in wanted if unit in out_now]
    print(f"list | {list_file.name} | units named {len(wanted)} | out of the split now and to put back {len(to_put)} | in the split already {sum(1 for unit in wanted if unit in stored)} | "
          f"never in the split {sum(1 for unit in wanted if unit not in stored and unit not in out_now)}")
    if not to_put:
        print("nothing to put back | units.csv is left as it is")
        return 0
    if not arguments.overwrite:
        print(f"refused | units.csv would be written again with {len(to_put)} more units; pass --overwrite to do so")
        return 2
    now = dt.datetime.now().isoformat(timespec="microseconds")
    back_file = split_folder / PUT_BACK_FILE
    is_new = not back_file.is_file()
    with open(back_file, "a", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        if is_new:
            writer.writerow(PUT_BACK_COLUMNS)
        for unit in to_put:
            writer.writerow([unit, out_now[unit][0], out_now[unit][1], now, arguments.reason])
    in_force = {**stored, **{unit: out_now[unit] for unit in to_put}}
    with open(split_folder / "units.csv", "w", encoding="utf-8", newline="") as handle:
        handle.write(units_file_text(in_force))
    entry.update(units_in_force=len(in_force), test_units_in_force=sum(1 for _stratum, side in in_force.values() if side == "test"), units_file_in_force_sha256=sha256_of(split_folder / "units.csv"),
                 units_taken_out=len(out_now) - len(to_put), units_put_back=entry.get("units_put_back", 0) + len(to_put), units_put_back_file_sha256=sha256_of(back_file))
    entry.setdefault("put_back", []).append({"on": now, "units": len(to_put), "of_them_on_the_test_side": sum(1 for unit in to_put if out_now[unit][1] == "test"), "list": list_file.name, "list_sha256": sha256_of(list_file),
                                             "reason": arguments.reason, "decided_by": arguments.decided_by})
    with open(split_folder / "split entry.json", "w", encoding="utf-8") as handle:
        json.dump(entry, handle, indent=1)
    with open(splits_folder / "Split register.md", "a", encoding="utf-8") as handle:
        handle.write(f"| {entry['split']} | {now}: {len(to_put)} units put back into the split made {entry['made']}, each with the side it was drawn; no side was decided again | {entry['unit']} | {entry['stratum']} | {entry['share']} | {entry['seed_text']} | "
                     f"{entry['units_in_force']} | {entry['test_units_in_force']} | `units.csv` in force ({entry['units_file_in_force_sha256'][:16]}) | {arguments.decided_by} |\n")
    print(f"written | {split_folder / 'units.csv'} | units in force {entry['units_in_force']} | on the test side {entry['test_units_in_force']} | put back now {len(to_put)} | out of the split now {entry['units_taken_out']}")
    return 0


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
    take_out = commands.add_parser("take-out")
    take_out.add_argument("--split-name", required=True)
    take_out.add_argument("--list", required=True, help="a table with one row for each unit to take out")
    take_out.add_argument("--unit-column", required=True, help="the column of the list that holds the unit")
    take_out.add_argument("--delimiter", default="\t")
    take_out.add_argument("--reason", required=True, help="why the units are taken out, for the file of units taken out")
    take_out.add_argument("--decided-by", required=True, help="who decided it and where it is recorded, for the register")
    put_back = commands.add_parser("put-back")
    put_back.add_argument("--split-name", required=True)
    put_back.add_argument("--list", required=True, help="a table with one row for each unit to put back")
    put_back.add_argument("--unit-column", required=True, help="the column of the list that holds the unit")
    put_back.add_argument("--delimiter", default="\t")
    put_back.add_argument("--reason", required=True, help="why the units are put back, for the file of units put back")
    put_back.add_argument("--decided-by", required=True, help="who decided it and where it is recorded, for the register")
    for command in (make, check, copy, take_out, put_back):
        command.add_argument("--splits-folder", default=str(DEFAULT_SPLITS_FOLDER))
    for command in (make, copy, take_out, put_back):
        command.add_argument("--overwrite", action="store_true", help="replace existing output; only the person running the script decides this")
    arguments = parser.parse_args()
    return {"make": command_make, "check": command_check, "copy": command_copy, "take-out": command_take_out, "put-back": command_put_back}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main())
