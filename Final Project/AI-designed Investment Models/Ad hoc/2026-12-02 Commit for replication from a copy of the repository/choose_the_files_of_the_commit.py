#!/usr/bin/env python3
"""Chooses the files of the commit that the student ordered at 13:35:03 on 2026-12-02 (decision record, entry 519).

Written by the AI (Claude Opus 5.5) on 2026-12-02. It reads `git status` of the variant folder and prints paths and counts only. It stages and commits nothing.
The chosen paths are written to PATHS_FILE (NUL-separated, relative to the top of the repository) for the command `check` of
`Ad hoc/2026-12-02 Commit of the work after 0c0980b/select_and_check_the_files_of_the_commit.py` and for `git add --pathspec-from-file`.

The student's words (entry 519): "Commit all files necessary for the pipeline to be documented and fully replicable for anyone who clones this repository."
The standing rules that bound it: entry 498 ("Do not commit any data files." "do not include raw source files or the actual data set for training and testing")
and entry 507 ("I want to avoid committing files of raw data or datasets themselves. Files required for data splitting, sampling, or collection decision-making may be comitted.").
The rules below are the AI's reading of these words; the first rule that fits a path decides.
  L1  a deletion: left out; a deletion is not committed without the student's word (the five files of entry 378 and four set-aside readable views).
  L2  `Keys (never commit)/` and `Data downloads/`: left out (keys; raw source files).
  R1  `Processed data/Company profit/Text search/companies by class.tsv`: chosen. Step 5-states reads it and no program writes it
      (`General tools/run_pipeline.py`, LOCAL_ONLY); it holds a class and its basis for each company, a record of a collection decision.
  L3  any other file of `Processed data/`: left out (tables of the data set, values read from report text, printed outputs of runs).
  L4  untracked files of `Ad hoc/2026-11-26 Search methods/` and of `Ad hoc/2026-11-27 Extraction check preparation and jurisdiction scan/`: left out, as in every
      commit since 2026-11-27 (report texts, agents' answers, the sampling frame).
  L5  tables (.tsv, .csv, .json, .gz, .zip) of `Ad hoc/` folders dated before 2026-12-02, new or changed: left out, as in commit 8b3c9ac (rule L6 there).
  C   everything else (programs and tests, notes and printed outputs of `Ad hoc/` folders of 2026-12-02, the records and helper files, `Log evidence/`): chosen.

Run from the variant folder:
  python -I -B "Ad hoc/2026-12-02 Commit for replication from a copy of the repository/choose_the_files_of_the_commit.py" PATHS_FILE
"""
from __future__ import annotations

import subprocess
import sys
from collections import Counter
from pathlib import Path

PROFIT_CLASSES = "Processed data/Company profit/Text search/companies by class.tsv"
LEFT_OUT_SINCE_2026_11_27 = ("Ad hoc/2026-11-26 Search methods/", "Ad hoc/2026-11-27 Extraction check preparation and jurisdiction scan/")
TABLE_ENDINGS = (".tsv", ".csv", ".json", ".gz", ".zip")


def rule_of(state: str, inside: str) -> tuple[str, bool]:
    """Returns the rule that decides a path of `git status` (state, path relative to the variant folder) and whether the path is chosen."""
    if "D" in state:
        return "L1", False
    if inside.startswith(("Keys (never commit)/", "Data downloads/")):
        return "L2", False
    if inside == PROFIT_CLASSES:
        return "R1", True
    if inside.startswith("Processed data/"):
        return "L3", False
    if inside.startswith(LEFT_OUT_SINCE_2026_11_27):
        return "L4", False
    if inside.startswith("Ad hoc/") and not inside.startswith("Ad hoc/2026-12-02 ") and inside.endswith(TABLE_ENDINGS):
        return "L5", False
    return "C", True


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: choose_the_files_of_the_commit.py PATHS_FILE")
        return 2
    top = Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True).stdout.strip())
    prefix = str(Path.cwd().resolve().relative_to(top.resolve())) + "/"
    listing = subprocess.run(["git", "status", "--porcelain=v1", "-uall", "-z", "--", "."], capture_output=True, check=True).stdout.decode("utf-8")
    chosen: list[str] = []
    counts: Counter[tuple[str, bool]] = Counter()
    for record in listing.split("\0"):
        if not record:
            continue
        state, path = record[:2], record[3:]
        rule, take = rule_of(state, path[len(prefix):] if path.startswith(prefix) else path)
        counts[(rule, take)] += 1
        if take:
            chosen.append(path)
    Path(sys.argv[1]).write_bytes(("\0".join(chosen) + "\0").encode("utf-8"))
    for (rule, take), number in sorted(counts.items()):
        print(f"rule | {rule} | {'chosen' if take else 'left out'} | {number}")
    print(f"chosen | {len(chosen)}")
    for path in chosen:
        print(f"path | {path[len(prefix):]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
