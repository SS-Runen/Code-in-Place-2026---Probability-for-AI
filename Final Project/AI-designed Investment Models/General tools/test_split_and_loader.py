#!/usr/bin/env python3
"""Tests of split_tool.py and data_loader.py on made-up data. Everything here is SIMULATED: the units, the strata, the table.

Written by the AI (Claude Fable 5.2) on 2026-11-25. The tests work in a temporary folder and touch no project file.

Run:  python -I -B test_split_and_loader.py [--remove-temporary-files]
Output: id | what | expected | got | pass or FAIL. Exit code 1 if a test fails.
"""
from __future__ import annotations

import argparse
import contextlib
import csv
import importlib.util
import io
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def quiet(function, *arguments):
    with contextlib.redirect_stdout(io.StringIO()):
        return function(*arguments)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--remove-temporary-files", action="store_true")
    arguments = parser.parse_args()
    split, loader = load("split_tool"), load("data_loader")
    failures = tests = 0

    def report(test_id: str, what: str, expected, got) -> None:
        nonlocal failures, tests
        tests += 1
        failures += expected != got
        print(f"{test_id} | {what} | expected {expected} | got {got} | {'pass' if expected == got else 'FAIL'}")

    # 1. The share of a stratum, rounded to the nearest whole number, a half up.
    for test_id, size, numerator, denominator, expected in (("S1.1", 32, 1, 5, 6), ("S1.2", 5, 1, 5, 1), ("S1.3", 2, 1, 5, 0), ("S1.4", 3, 1, 5, 1),
                                                           ("S1.5", 7, 1, 5, 1), ("S1.6", 8, 1, 5, 2), ("S1.7", 5, 1, 2, 3), ("S1.8", 0, 1, 5, 0)):
        report(test_id, f"test count of a stratum of {size} at {numerator}/{denominator}", expected, split.test_count(size, numerator, denominator))

    # 2. Sides: simulated units in three strata of 100, 23 and 4.
    units = [(f"U{number:04d}", "large") for number in range(100)] + [(f"V{number:04d}", "middle") for number in range(23)] + [(f"W{number}", "small") for number in range(4)]
    sides = split.assign_sides(units, "simulated seed", "trial", 1, 5)
    per_stratum = {stratum: sum(1 for unit, group in units if group == stratum and sides[unit] == "test") for stratum in ("large", "middle", "small")}
    report("S2.1", "test units per stratum (100, 23, 4 units)", {"large": 20, "middle": 5, "small": 1}, per_stratum)
    report("S2.2", "every unit has exactly one side", len(units), len(sides))
    report("S2.3", "the same inputs give the same split", sides, split.assign_sides(list(reversed(units)), "simulated seed", "trial", 1, 5))
    other = split.assign_sides(units, "another simulated seed", "trial", 1, 5)
    report("S2.4", "another seed text gives another split", True, other != sides)
    report("S2.5", "another seed text gives the same sizes", 26, sum(1 for side in other.values() if side == "test"))
    grown = split.assign_sides(units + [("X1", "new stratum"), ("X2", "new stratum")], "simulated seed", "trial", 1, 5)
    report("S2.6", "units added in another stratum leave the first strata unchanged", True, all(grown[unit] == side for unit, side in sides.items()))
    try:
        split.assign_sides(units + [units[0]], "simulated seed", "trial", 1, 5)
        outcome = "accepted"
    except ValueError:
        outcome = "refused"
    report("S2.7", "a unit that appears twice is refused", "refused", outcome)

    # 3. The commands, in a temporary folder.
    folder = Path(tempfile.mkdtemp(prefix="split and loader tests "))
    splits = folder / "Data splits"
    table = folder / "simulated companies.tsv"
    with open(table, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["company_number", "industry_division", "value"])
        for unit, stratum in units:
            writer.writerow([unit, stratum, len(unit)])
    make = argparse.Namespace(units_table=str(table), unit_column="company_number", stratum_column="industry_division", delimiter="\t", split_name="trial",
                              seed_text="simulated seed", share="1/5", decided_by="test", splits_folder=str(splits), overwrite=False)
    report("S3.1", "make writes a split", 0, quiet(split.command_make, make))
    report("S3.2", "making the same split again is refused", 2, quiet(split.command_make, make))
    make_without_seed = argparse.Namespace(**{**vars(make), "split_name": "no seed", "seed_text": "  "})
    report("S3.3", "a split without a seed text is refused", 2, quiet(split.command_make, make_without_seed))
    check = argparse.Namespace(split_name="trial", splits_folder=str(splits))
    report("S3.4", "check passes on the split as written", 0, quiet(split.command_check, check))
    stored = split.read_sides(splits / "trial")
    report("S3.5", "units.csv equals the direct calculation", sides, {unit: side for unit, (_stratum, side) in stored.items()})
    report("S3.6", "the register has one line for the split", 1, sum(1 for line in open(splits / "Split register.md", encoding="utf-8") if line.startswith("| trial |")))

    # 4. Copies of a table: one row per unit, plus two rows of a unit that is not in the split.
    data = folder / "simulated table.tsv"
    with open(data, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["company_number", "period", "value"])
        for unit, _stratum in units:
            writer.writerow([unit, "2020", 1])
            writer.writerow([unit, "2021", 2])
        writer.writerow(["NOT-IN-SPLIT", "2020", 3])
        writer.writerow(["NOT-IN-SPLIT", "2021", 4])
    copy = argparse.Namespace(split_name="trial", table=str(data), unit_column="company_number", delimiter="\t", splits_folder=str(splits), overwrite=False)
    report("S4.1", "copy writes both copies", 0, quiet(split.command_copy, copy))
    report("S4.2", "copying again is refused", 2, quiet(split.command_copy, copy))

    def units_in(side_folder: str) -> list[str]:
        with open(splits / "trial" / side_folder / data.name, newline="", encoding="utf-8") as handle:
            return [row["company_number"] for row in csv.DictReader(handle, delimiter="\t")]

    training_units, test_units = units_in("training"), units_in("test (locked)")
    report("S4.3", "rows in the training copy", 2 * (127 - 26), len(training_units))
    report("S4.4", "rows in the test copy", 2 * 26, len(test_units))
    report("S4.5", "no unit is in both copies", 0, len(set(training_units) & set(test_units)))
    report("S4.6", "the unit outside the split is in neither copy", False, "NOT-IN-SPLIT" in training_units + test_units)

    # 5. The loader.
    rows, receipt = loader.open_table("trial", "training", data.name, who="test", purpose="", splits_folder=splits)
    report("S5.1", "a training reading hands out the rows of the copy", 2 * (127 - 26), sum(1 for _row in rows))
    report("S5.2", "its receipt states the number of rows", 2 * (127 - 26), receipt["rows"])
    report("S5.3", "a training reading leaves no line in the list of test readings", False, (splits / loader.READINGS_FILE).exists())
    try:
        loader.open_table("trial", "test", data.name, who="test", purpose=" ", splits_folder=splits)
        outcome = "accepted"
    except ValueError:
        outcome = "refused"
    report("S5.4", "a test reading without a purpose is refused", "refused", outcome)
    rows, receipt = loader.open_table("trial", "test", data.name, who="test", purpose="simulated first reading", splits_folder=splits)
    lines_before_rows = sum(1 for _line in open(splits / loader.READINGS_FILE, encoding="utf-8"))
    report("S5.5", "a test reading is recorded before any row is read (header + 1 line)", 2, lines_before_rows)
    report("S5.6", "a test reading hands out the rows of the test copy", 2 * 26, sum(1 for _row in rows))
    loader.open_table("trial", "test", data.name, who="test", purpose="simulated second reading", splits_folder=splits)
    report("S5.7", "a second test reading adds a second line", 3, sum(1 for _line in open(splits / loader.READINGS_FILE, encoding="utf-8")))
    try:
        loader.open_table("trial", "test", "no such table.tsv", who="test", purpose="simulated", splits_folder=splits)
        outcome = "accepted"
    except FileNotFoundError:
        outcome = "refused"
    report("S5.8", "a table that has no copy is refused", "refused", outcome)

    # 9. Missing values (added 2026-12-01): an empty cell is None with a mask, never a zero or a silent NaN.
    numbers, mask = loader.numbers_with_a_mask([{"x": "1.5"}, {"x": ""}, {"x": "0"}, {}], "x")
    report("S9.1", "an empty or absent cell is None with a False in the mask; a zero is a number", ([1.5, None, 0.0, None], [True, False, True, False]), (numbers, mask))
    refused = []
    for cell in ("nan", "abc", "inf"):
        try:
            loader.number_or_none(cell)
            refused.append("accepted")
        except ValueError:
            refused.append("refused")
    report("S9.2", "a cell that holds NaN, a word or an infinity is refused, not read as a number", ["refused", "refused", "refused"], refused)

    # 7. Units taken out of a split (added 2026-11-30): a second split on the same units, so that the copies and readings above stay as they are.
    quiet(split.command_make, argparse.Namespace(**{**vars(make), "split_name": "taken"}))
    drawn = split.read_sides(splits / "taken")
    going = [unit for unit, _stratum in units[:7]] + ["V0001", "NEVER-IN-THE-SPLIT"]
    out_list = folder / "units to take out.tsv"
    out_list.write_text("company_number\trule\n" + "".join(f"{unit}\tmade up\n" for unit in going), encoding="utf-8")
    take = argparse.Namespace(split_name="taken", list=str(out_list), unit_column="company_number", delimiter="\t", reason="simulated", decided_by="test", splits_folder=str(splits), overwrite=False)
    report("S7.1", "taking units out without --overwrite is refused and changes nothing", (2, drawn), (quiet(split.command_take_out, take), split.read_sides(splits / "taken")))
    take.overwrite = True
    report("S7.2", "taking units out succeeds", 0, quiet(split.command_take_out, take))
    after = split.read_sides(splits / "taken")
    report("S7.3", "the units named are gone, a unit that was never in the split changes nothing, and every unit that stays keeps the side of the draw", (127 - 8, True), (len(after), all(drawn[unit] == value for unit, value in after.items())))
    report("S7.4", "the units taken out are kept with the side they had", {unit: drawn[unit] for unit in going[:8]}, split.read_taken_out(splits / "taken"))
    report("S7.5", "check passes: the sides of the draw hold for the units in force and the units taken out together, and the units file as drawn is built again with its SHA-256", 0, quiet(split.command_check, argparse.Namespace(split_name="taken", splits_folder=str(splits))))
    report("S7.6", "a fresh draw on the units that stay would give other sides to some of them (which is why the draw is kept)", True,
           any(side != after[unit][1] for unit, side in split.assign_sides([(unit, stratum) for unit, (stratum, _side) in after.items()], "simulated seed", "taken", 1, 5).items()))
    report("S7.7", "taking the same units out again changes nothing", (0, after), (quiet(split.command_take_out, take), split.read_sides(splits / "taken")))
    report("S7.8", "the register has two lines for the split: the draw and the taking out", 2, sum(1 for line in open(splits / "Split register.md", encoding="utf-8") if line.startswith("| taken |")))
    quiet(split.command_copy, argparse.Namespace(**{**vars(copy), "split_name": "taken"}))
    copied = [row["company_number"] for side_folder in ("training", "test (locked)") for row in csv.DictReader(open(splits / "taken" / side_folder / data.name, newline="", encoding="utf-8"), delimiter="\t")]
    report("S7.9", "a copy of a table holds no row of a unit that was taken out", (2 * (127 - 8), False), (len(copied), any(unit in copied for unit in going)))
    # 8. Units put back into a split (added 2026-12-01): a third split on the same units.
    quiet(split.command_make, argparse.Namespace(**{**vars(make), "split_name": "back"}))
    drawn_back = split.read_sides(splits / "back")
    quiet(split.command_take_out, argparse.Namespace(**{**vars(take), "split_name": "back"}))
    coming = going[:4] + ["NEVER-IN-THE-SPLIT", units[50][0]]
    back_list = folder / "units to put back.tsv"
    back_list.write_text("company_number\twhy\n" + "".join(f"{unit}\tmade up\n" for unit in coming), encoding="utf-8")
    back = argparse.Namespace(split_name="back", list=str(back_list), unit_column="company_number", delimiter="\t", reason="simulated", decided_by="test", splits_folder=str(splits), overwrite=False)
    before_back = split.read_sides(splits / "back")
    report("S8.1", "putting units back without --overwrite is refused and changes nothing", (2, before_back), (quiet(split.command_put_back, back), split.read_sides(splits / "back")))
    back.overwrite = True
    report("S8.2", "putting units back succeeds", 0, quiet(split.command_put_back, back))
    after_back = split.read_sides(splits / "back")
    report("S8.3", "the units put back are in force again, each with the side it was drawn; a unit in the split already and a unit never in it change nothing; the others stay out",
           (len(before_back) + 4, {unit: drawn_back[unit] for unit in going[:4]}, sorted(split.read_taken_out(splits / "back"))), (len(after_back), {unit: after_back[unit] for unit in going[:4]}, sorted(going[4:8])))
    report("S8.4", "check passes after the put-back: the units in force and the units out now together give the draw, with its SHA-256", 0, quiet(split.command_check, argparse.Namespace(split_name="back", splits_folder=str(splits))))
    report("S8.5", "putting the same units back again changes nothing", (0, after_back), (quiet(split.command_put_back, back), split.read_sides(splits / "back")))
    again_list = folder / "units to take out again.tsv"
    again_list.write_text("company_number\n" + going[0] + "\n", encoding="utf-8")
    quiet(split.command_take_out, argparse.Namespace(**{**vars(take), "split_name": "back", "list": str(again_list)}))
    report("S8.6", "a unit put back and taken out again is out: its last event counts, and check still passes", (True, False, 0),
           (going[0] in split.read_taken_out(splits / "back"), going[0] in split.read_sides(splits / "back"), quiet(split.command_check, argparse.Namespace(split_name="back", splits_folder=str(splits)))))
    report("S8.7", "the register has four lines for this split: the draw, the take-out, the put-back and the second take-out", 4, sum(1 for line in open(splits / "Split register.md", encoding="utf-8") if line.startswith("| back |")))

    taken_path = splits / "taken" / split.TAKEN_OUT_FILE
    taken_text = taken_path.read_text(encoding="utf-8")
    taken_path.write_text(taken_text.replace(",training,", ",test,", 1) if ",training," in taken_text else taken_text.replace(",test,", ",training,", 1), encoding="utf-8")
    report("S7.10", "check fails after the side of a unit that was taken out was changed by hand", 1, quiet(split.command_check, argparse.Namespace(split_name="taken", splits_folder=str(splits))))

    # 6. A changed units.csv is found by check (done last, because it spoils the split).
    path = splits / "trial" / "units.csv"
    text = path.read_text(encoding="utf-8").split("\n")
    position = next(index for index, line in enumerate(text) if line.endswith(",training"))
    text[position] = text[position][:-len("training")] + "test"
    path.write_text("\n".join(text), encoding="utf-8")
    report("S6.1", "check fails after one side was changed by hand", 1, quiet(split.command_check, check))

    print(f"tests | {tests} | failures | {failures}")
    if arguments.remove_temporary_files:
        shutil.rmtree(folder)
        print("temporary folder | removed")
    else:
        print(f"temporary folder | kept | {folder}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
