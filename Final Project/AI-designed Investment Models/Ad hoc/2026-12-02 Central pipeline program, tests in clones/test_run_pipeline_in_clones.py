#!/usr/bin/env python3
"""Tests `General tools/run_pipeline.py` in throwaway clones of the repository: in a clone as git holds it (its messages on missing prerequisites and its refusals), and in a
clone given the inputs of this computer by hard links (the main method, the command all, run end to end, and the tables it builds, compared with the tables in force and with
the tables of the step-by-step rebuild of the earlier clone test of 2026-12-02 09.04).

Written by the AI (Claude Opus 5.5) on 2026-12-02 at the student's order of 10:37:31 (decision record, entry 509). It sends no request: no fetch step is run, and no clone
holds a key. The clones lie outside the repository, in folders the person running this names; they are scratch copies that the person may delete. On this computer the
program writes nothing; its output is what the person redirects.

Commands (CLONE: a folder outside the repository; the variant folder of a clone is CLONE/Final Project/AI-designed Investment Models):
  make CLONE           `git clone --depth 1 file://<repository>` of HEAD into CLONE, then copies of `General tools/run_pipeline.py` and `General tools/test_run_pipeline.py`
                       into the clone, since git does not hold them yet; prints the SHA-256 of each copy, so the version tested is known.
  bare CLONE           in the clone as git holds it: runs the commands of BARE_COMMANDS and prints the exit code and the printed lines of each.
  give CLONE           hard links into the clone, file by file, of what this computer holds, git does not, and a step reads (GIVEN); a file the clone holds already (from git)
                       is left as it is. The same inputs as the command give of the earlier test, and the classes of the profit text search besides, so that every step runs.
                       Hard links, not symbolic links: a program that resolves a path must stay inside the clone (the earlier test, `Ad hoc/2026-12-02 Pipeline recheck,
                       reproducibility and the data extracted/clone_test.py`, says why). No step writes into a linked file: a step's outputs are set aside or new.
  run CLONE            `run_pipeline.py all --set-aside` in the clone, under a cap on memory and a time limit; prints its lines as they come.
  compare CLONE OTHER  compares every table that a step of the run writes (records of a build, which hold times, left out) with the same table in force on this computer and in
                       OTHER, the clone of the earlier test: equal bytes, equal lines in another order or packing, or the number of lines found only on one side.
Output: labels and data only.
"""
from __future__ import annotations

import gzip
import hashlib
import os
import shlex
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

VARIANT = Path(__file__).resolve().parents[2]
REPOSITORY = VARIANT.parents[1]
INSIDE = VARIANT.relative_to(REPOSITORY)
PYTHON = "/home/joachim/Downloads/python_venv/.venv-3.14/bin/python"
MEMORY_KB = 4_000_000
SCRIPTS = ("General tools/run_pipeline.py", "General tools/test_run_pipeline.py")
TOTAL_SECONDS = 4 * 3600

BARE_COMMANDS = [
    ["list"],
    ["status"],
    ["all"],
    ["run", "3-coverage"],
    ["run", "14-prices"],
    ["run", "no-such-step"],
    ["check", "split"],
    ["check", "tables"],
    ["fetch", "prices"],
    ["fetch", "economy-series"],
]

READINGS = "Processed data/Values from report text"
GIVEN = [
    ("downloaded files", "Data downloads", ("_incoming",)),
    ("report texts of 2026-11-26", "Ad hoc/2026-11-26 Search methods/run on the remaining reports/texts", ()),
    ("outputs of the readings at the SEC of 2026-12-01", f"{READINGS}/first years read on 2026-12-01", ()),
    ("outputs of the readings at the SEC of 2026-12-01", f"{READINGS}/current liabilities read on 2026-12-01", ()),
    ("outputs of the readings at the SEC of 2026-12-01", f"{READINGS}/liabilities read again on 2026-12-01", ()),
    ("outputs of the readings at the SEC of 2026-12-01", f"{READINGS}/trial of option C on 2026-12-01", ()),
    ("outputs of the readings at the SEC of 2026-12-01", f"{READINGS}/trial of option E on 2026-12-01", ()),
    ("outputs of the readings at the SEC of 2026-12-01", f"{READINGS}/trial of option G on 2026-12-01", ()),
    ("classes of the profit text search", "Processed data/Company profit/Text search/companies by class.tsv", ()),
]


def clone_variant(clone: Path) -> Path:
    return clone / INSIDE


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def line_hashes(path: Path) -> Counter:
    """A count of each line of a table, by an 8-byte hash of the line (bounded memory for tables of millions of lines)."""
    opener = gzip.open if path.suffix == ".gz" else open
    counts: Counter = Counter()
    with opener(path, "rb") as handle:
        for line in handle:
            counts[hashlib.blake2b(line.rstrip(b"\r\n"), digest_size=8).digest()] += 1
    return counts


def under_cap(arguments: list[str], seconds: int) -> str:
    """The shell command that runs run_pipeline.py with arguments under the memory cap and a time limit. Pure."""
    return f"ulimit -v {MEMORY_KB} && exec timeout {seconds} {PYTHON} -I -B 'General tools/run_pipeline.py' " + " ".join(shlex.quote(argument) for argument in arguments)


def command_make(clone: Path) -> int:
    if clone.exists():
        print(f"refused | the folder exists | {clone}")
        return 2
    if REPOSITORY in clone.resolve().parents:
        print("refused | the clone must lie outside the repository")
        return 2
    result = subprocess.run(["git", "clone", "--quiet", "--depth", "1", f"file://{REPOSITORY}", str(clone)], capture_output=True, text=True)
    head = subprocess.run(["git", "-C", str(clone), "log", "-1", "--format=%h %s"], capture_output=True, text=True).stdout.strip()
    files = subprocess.run(["git", "-C", str(clone), "ls-files"], capture_output=True, text=True).stdout.count("\n")
    print(f"clone | exit {result.returncode} | commit {head} | files in git {files}")
    if result.returncode != 0:
        return result.returncode
    for script in SCRIPTS:
        target = clone_variant(clone) / script
        if target.exists():
            print(f"copy | {script} | the clone holds it from git; not copied | sha256 {file_sha256(target)[:16]}")
            continue
        shutil.copy2(VARIANT / script, target)
        print(f"copy | {script} | copied from this computer | sha256 {file_sha256(target)[:16]}")
    return 0


def command_bare(clone: Path) -> int:
    variant = clone_variant(clone)
    for arguments in BARE_COMMANDS:
        result = subprocess.run(["bash", "-c", under_cap(arguments, 900)], cwd=variant, capture_output=True, text=True)
        lines = [line for line in (result.stdout + result.stderr).splitlines() if line.strip()]
        print(f"command | run_pipeline.py {' '.join(arguments)} | exit {result.returncode} | lines printed {len(lines)}")
        shown = [line for line in lines if line.startswith("order |")] if arguments == ["list"] else lines
        for line in shown:
            print(f"    {line}")
    return 0


def link_files(source: Path, target: Path, skip: tuple) -> tuple[int, int]:
    """Hard links of a file, or of every file under a folder, from this computer into the clone; a file the clone holds already is left as it is. (linked, already there)."""
    if source.is_file():
        pairs = [(source, target)]
    else:
        pairs = [(path, target / path.relative_to(source)) for path in sorted(source.rglob("*"))
                 if path.is_file() and not set(path.relative_to(source).parts) & set(skip)]
    linked = there = 0
    for path, destination in pairs:
        if destination.exists():
            there += 1
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        os.link(path, destination)
        linked += 1
    return linked, there


def command_give(clone: Path) -> int:
    variant = clone_variant(clone)
    totals: Counter = Counter()
    for group, path, skip in GIVEN:
        linked, there = link_files(VARIANT / path, variant / path, skip)
        totals[(group, "linked")] += linked
        totals[(group, "held by the clone from git, not linked")] += there
    for (group, kind), count in totals.items():
        print(f"given | {group} | {kind} | {count}")
    return 0


def command_run(clone: Path) -> int:
    variant = clone_variant(clone)
    process = subprocess.Popen(["bash", "-c", under_cap(["all", "--set-aside"], TOTAL_SECONDS)], cwd=variant, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in process.stdout:
        print(line.rstrip("\n"), flush=True)
    print(f"run | run_pipeline.py all --set-aside | exit {process.wait()}")
    return 0


def outputs_of_the_steps(variant: Path) -> list[str]:
    """Every output of a step of run_pipeline.py in the clone (records of a build left out), with the outputs named by quarter filled for each statement file in the clone."""
    sys.path.insert(0, str(variant / "General tools"))
    import run_pipeline as pipeline   # the copy in the clone
    paths = []
    for step in pipeline.STEPS:
        if step.kind != "local":
            continue
        for _argv, _check, outputs in pipeline.expanded(step, variant):
            paths += [path for path in outputs if not path.endswith(".json") and path not in paths]
    return paths


def comparison(built: Path, other: Path) -> str:
    """How a table built in the clone compares with another copy of it. Bounded memory: lines are counted by an 8-byte hash."""
    if not other.is_file():
        return "absent there"
    if file_sha256(built) == file_sha256(other):
        return "same bytes"
    here, there = line_hashes(built), line_hashes(other)
    if here == there:
        return "same lines, other bytes"
    return f"DIFFERENT | lines {sum(here.values())} and {sum(there.values())} | only in the run {sum((here - there).values())} | only there {sum((there - here).values())}"


def command_compare(clone: Path, other_clone: Path) -> int:
    variant, other = clone_variant(clone), clone_variant(other_clone)
    tallies: Counter = Counter()
    quarters: Counter = Counter()
    for path in outputs_of_the_steps(variant):
        built = variant / path
        if not built.is_file():
            print(f"compare | {path} | not written by the run")
            tallies["not written by the run"] += 1
            continue
        in_force, earlier = comparison(built, VARIANT / path), comparison(built, other / path)
        for side, verdict in (("in force", in_force), ("earlier clone", earlier)):
            tallies[(side, verdict.split(" |")[0])] += 1
        named_by_quarter = any(f" {year}q" in path or f"/{year}q" in path for year in range(2009, 2027))
        if named_by_quarter and in_force == "same bytes" and earlier == "same bytes":
            quarters["same bytes as in force and as in the earlier clone"] += 1
            continue
        print(f"compare | {path} | in force: {in_force} | earlier clone: {earlier}")
    for kind, count in quarters.items():
        print(f"compare | tables named by quarter not printed above | {kind} | {count}")
    for key, count in sorted(tallies.items(), key=str):
        print(f"compare | count | {' | '.join(key) if isinstance(key, tuple) else key} | {count}")
    return 0


if __name__ == "__main__":
    commands = {"make": command_make, "bare": command_bare, "give": command_give, "run": command_run}
    if len(sys.argv) == 4 and sys.argv[1] == "compare":
        sys.exit(command_compare(Path(sys.argv[2]), Path(sys.argv[3])))
    if len(sys.argv) != 3 or sys.argv[1] not in commands:
        print("use: make|bare|give|run CLONE_FOLDER, or compare CLONE_FOLDER EARLIER_CLONE_FOLDER")
        sys.exit(2)
    sys.exit(commands[sys.argv[1]](Path(sys.argv[2])))
