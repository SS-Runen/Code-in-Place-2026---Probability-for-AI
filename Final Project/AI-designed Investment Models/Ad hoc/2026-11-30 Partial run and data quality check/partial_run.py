#!/usr/bin/env python3
"""A partial run of the data collection pipeline: the stages that need no request to a provider are run again from the files on disk into a folder of their own, and what they write is compared with the tables in force.

Written by the AI (Claude Fable 5.2) on 2026-11-30 at the student's order of 18:43 (decision record, entry 451). A one-off of the folder `Ad hoc/2026-11-30 Partial run and data quality check/`.
It changes no file of the pipeline and replaces no table: everything it writes goes into the new folder given by --out-folder, which must not exist.

Why these stages. On 2026-11-30 at 18:56 neither price provider allowed a request for a new symbol (`resources_left.py` of this folder), and the list of economy files had nothing missing, so the stages that fetch (12 and 13 of `Data collection pipeline.md`) had nothing they could do.
The stages that turn downloaded files into the tables of the analysis can run at any time:
  stage 6    `General tools/find_item_values.py`: the values of the company items by fiscal year, read again from the SEC's file of all tagged company facts for every covered company
  stage 14   `General tools/build_measure_tables.py`, commands companies, prices, economies and columns: the tables of measures; the command companies reads the item values that THIS run wrote, so the two stages form one chain

What the comparison shows. If a table built again is equal, line for line, to the table in force, then the table in force is what the programs as they stand now make of the files as they lie on disk now:
it was not built by an older version of a program that would write something else today, and no input changed since it was built. It does not show that the programs are right; that is what the other programs of this folder look at.

How stage 14 is pointed at the new folder without a change to its file: the program is loaded as a module and its two module-level paths OUT (where it writes) and ITEM_VALUES (the table of stage 6 it reads) are set before its own main is called with the name of a command.

Run from the variant folder:
  python -I -B "Ad hoc/2026-11-30 Partial run and data quality check/partial_run.py" --out-folder "Processed data/<a new folder>"
Bounds: the stage programs keep their own bounds; the comparison reads two files side by side, line by line, and keeps at most EXAMPLES differing lines. Output: labels and data only.
"""
from __future__ import annotations

import argparse
import contextlib
import gzip
import hashlib
import importlib.util
import json
import subprocess
import sys
import time
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
TOOLS = PROJECT / "General tools"
IN_FORCE = {"Company item values": PROJECT / "Processed data" / "Company item values", "Tables of measures": PROJECT / "Processed data" / "Tables of measures"}
ITEM_TABLE = "item values by company and fiscal year.tsv.gz"
EXAMPLES = 3
RECORD_KEYS_THAT_DIFFER_BY_DESIGN = ("written", "code_sha256", "inputs")  # the moment of writing, the hash of the program file, and the list of input files with their paths


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def lines_of(path: Path):
    """The lines of a text table, one at a time; a file whose name ends in .gz is unpacked as it is read."""
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as handle:
        yield from handle


def compare_lines(first: Path, second: Path) -> tuple[int, int, int, list[str]]:
    """(lines of the first file, lines of the second, positions at which the two lines differ or one file has ended, up to EXAMPLES examples). The two files are read side by side; nothing is held but the examples."""
    count_first = count_second = differing = 0
    examples: list[str] = []
    left, right = lines_of(first), lines_of(second)
    while True:
        a, b = next(left, None), next(right, None)
        if a is None and b is None:
            return count_first, count_second, differing, examples
        count_first += a is not None
        count_second += b is not None
        if a != b:
            differing += 1
            if len(examples) < EXAMPLES:
                examples.append(f"line {max(count_first, count_second)}: in force [{(a or '<no line>').rstrip()[:160]}] built again [{(b or '<no line>').rstrip()[:160]}]")


def compare_records(first: Path, second: Path) -> tuple[list[str], list[str]]:
    """(keys whose values differ although they should not, keys that differ by design and do differ) of two JSON records."""
    a, b = json.loads(first.read_text(encoding="utf-8")), json.loads(second.read_text(encoding="utf-8"))
    differing = sorted(key for key in set(a) | set(b) if a.get(key) != b.get(key))
    return [key for key in differing if key not in RECORD_KEYS_THAT_DIFFER_BY_DESIGN], [key for key in differing if key in RECORD_KEYS_THAT_DIFFER_BY_DESIGN]


def run_stage_6(out: Path) -> int:
    folder = out / "Company item values"
    started = time.time()
    with open(out / "stage 6, find_item_values (output of the program).txt", "w", encoding="utf-8") as handle:
        result = subprocess.run([sys.executable, "-I", "-B", str(TOOLS / "find_item_values.py"), "--out-folder", str(folder)], stdout=handle, stderr=subprocess.STDOUT, text=True, timeout=3600)
    print(f"ran | stage 6 | find_item_values.py | exit code {result.returncode} | seconds {time.time() - started:.0f}", flush=True)
    return result.returncode


def run_stage_14(out: Path) -> int:
    spec = importlib.util.spec_from_file_location("build_measure_tables", TOOLS / "build_measure_tables.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["build_measure_tables"] = module
    spec.loader.exec_module(module)
    module.OUT = out / "Tables of measures"
    module.ITEM_VALUES = out / "Company item values" / ITEM_TABLE
    worst = 0
    for command in ("companies", "prices", "economies", "columns"):
        started = time.time()
        with open(out / f"stage 14, build_measure_tables {command} (output of the program).txt", "w", encoding="utf-8") as handle, contextlib.redirect_stdout(handle):
            code = module.main([command])
        worst = max(worst, code or 0)
        print(f"ran | stage 14 | build_measure_tables.py {command} | exit code {code} | seconds {time.time() - started:.0f}", flush=True)
    return worst


def compare_folders(out: Path) -> int:
    unequal = 0
    for name, in_force in IN_FORCE.items():
        built = out / name
        names = sorted({path.name for path in built.iterdir() if path.is_file()} | {path.name for path in in_force.iterdir() if path.is_file() and not path.name.startswith("run of ")})
        for file_name in names:
            a, b = in_force / file_name, built / file_name
            if not a.is_file() or not b.is_file():
                print(f"compare | {name} | {file_name} | only {'in force' if a.is_file() else 'built again'}")
                unequal += 1
                continue
            if file_name.endswith(".json"):
                wrong, by_design = compare_records(a, b)
                print(f"compare | {name} | {file_name} | record | keys that differ and should not {wrong if wrong else 'none'} | keys that differ by design {by_design}")
                unequal += bool(wrong)
                continue
            lines_a, lines_b, differing, examples = compare_lines(a, b)
            same_bytes = sha256_of(a) == sha256_of(b)
            print(f"compare | {name} | {file_name} | lines in force {lines_a} | lines built again {lines_b} | lines that differ {differing} | the two files have the same bytes {'yes' if same_bytes else 'no'}")
            for example in examples:
                print(f"compare | {name} | {file_name} | example | {example}")
            unequal += differing > 0 or lines_a != lines_b
    print(f"compare | files that are not equal line for line {unequal}")
    return unequal


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out-folder", required=True, help="a new folder; the run refuses a folder that exists")
    parser.add_argument("--compare-only", action="store_true", help="run nothing; compare the tables of an earlier run in --out-folder with the tables in force")
    arguments = parser.parse_args(argv)
    out = Path(arguments.out_folder)
    out = out if out.is_absolute() else PROJECT / out
    if arguments.compare_only:
        return 1 if compare_folders(out) else 0
    if out.exists():
        print(f"refused | the folder exists: {out}")
        return 2
    out.mkdir(parents=True)
    print(f"started | {time.strftime('%Y-%m-%d %H:%M:%S')} | writing into {out.relative_to(PROJECT)}", flush=True)
    if run_stage_6(out) != 0:
        print("stopped | stage 6 did not end with exit code 0; stage 14 was not run")
        return 1
    run_stage_14(out)
    unequal = compare_folders(out)
    print(f"ended | {time.strftime('%Y-%m-%d %H:%M:%S')}")
    return 1 if unequal else 0


if __name__ == "__main__":
    sys.exit(main())
