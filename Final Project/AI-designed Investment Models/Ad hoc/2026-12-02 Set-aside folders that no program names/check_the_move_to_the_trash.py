#!/usr/bin/env python3
"""Checks the move of the 53 set-aside folders into the user's trash (decision record, entries 515 and 516). Labels and data only; reads, writes nothing.

Written by the AI (Claude Opus 5.5) on 2026-12-02. It reads the table that `list_the_folders_to_move_to_the_trash.py` wrote before the move
(`files of the 53 set-aside folders before their move to the trash (output of list_the_folders_to_move_to_the_trash.py).tsv`, beside this program) and checks:
  T1  no folder of the table is at its place under `Processed data/` any more;
  T2  each folder is in the trash (`~/.local/share/Trash/files/`), under its own name or inside the wrapper WRAPPER (one folder's name was too long for the trash's record);
  T3  each entry of the trash that holds them has its record in `~/.local/share/Trash/info/`, whose line Path names the place it came from;
  T4  every file of the table is in the trash with the same number of bytes and the same SHA-256;
  T5  the five folders of groups G1 to G3 of the note are still in place.
`--plant-error`: the SHA-256 of the first file of the table is taken as changed, so that T4 finds 1 difference and the run ends with code 1.
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import sys
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parents[1]
TABLE = HERE / "files of the 53 set-aside folders before their move to the trash (output of list_the_folders_to_move_to_the_trash.py).tsv"
TRASH = Path.home() / ".local" / "share" / "Trash"
WRAPPER = "a set-aside folder whose name is too long for the trash (2026-12-02)"


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main(arguments: list[str]) -> int:
    with open(TABLE, encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    if "--plant-error" in arguments and rows:
        rows[0] = {**rows[0], "sha256": "0" * 64}
    folders = sorted({row["folder"] for row in rows})
    failures = 0
    def check(label: str, bad: list[str]) -> None:
        nonlocal failures
        failures += bool(bad)
        print(f"{label} | {'pass' if not bad else 'FAIL'} | {len(bad)}" + (f" | for example {bad[0][:200]}" if bad else ""))
    in_place = [folder for folder in folders if (VARIANT / folder).exists()]
    check(f"T1 no folder at its place under Processed data (of {len(folders)})", in_place)
    where: dict[str, Path] = {}
    for folder in folders:
        name = Path(folder).name
        for candidate in (TRASH / "files" / name, TRASH / "files" / WRAPPER / name):
            if candidate.is_dir():
                where[folder] = candidate
                break
    check("T2 each folder in the trash", [folder for folder in folders if folder not in where])
    entries = {path.relative_to(TRASH / "files").parts[0] for path in where.values()}
    bad_records = []
    for entry in sorted(entries):
        record = TRASH / "info" / f"{entry}.trashinfo"
        text = record.read_text(encoding="utf-8") if record.is_file() else ""
        path_line = next((line[5:] for line in text.splitlines() if line.startswith("Path=")), "")
        if not path_line or Path(unquote(path_line)).name != entry or VARIANT.as_posix() not in unquote(path_line):
            bad_records.append(entry)
    check(f"T3 each entry of the trash has its record naming its place in the variant (entries {len(entries)})", bad_records)
    differ = []
    for row in rows:
        path = where.get(row["folder"], Path("/nonexistent")) / row["file"]
        if not path.is_file() or path.stat().st_size != int(row["bytes"]) or sha256_of(path) != row["sha256"]:
            differ.append(f"{row['folder']}/{row['file']}")
    check(f"T4 every file in the trash with its bytes and SHA-256 (files {len(rows)}, bytes {sum(int(row['bytes']) for row in rows)})", differ)
    spec = importlib.util.spec_from_file_location("search_of_the_set_aside_folders", HERE / "find_what_relies_on_the_set_aside_folders.py")
    search = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(search)
    starts = sorted({start for _label, group in search.GROUPS for start in group})
    kept = [start for start in starts if not any(path.name.startswith(start) for path in (VARIANT / "Processed data").iterdir() if path.is_dir())]
    check(f"T5 the folders of groups G1 to G3 still in place (of {len(starts)})", kept)
    print(f"checks | 5 | failed | {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
