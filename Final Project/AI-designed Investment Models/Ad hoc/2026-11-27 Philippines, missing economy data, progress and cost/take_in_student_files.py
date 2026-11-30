#!/usr/bin/env python3
"""Takes files that the student downloaded themselves into `Data downloads/<source>/`, by copying, with a hash check before and after.

Written by the AI (Claude Fable 5.2) on 2026-11-27 for the student's order of that day (decision record, entry 378): "I prefer that you move the files to the data sources folder by copying, checking hashes, then leaving file deletion to ME."

What it does for each file named on the command line, in this order:
  1. reads the original's size and SHA-256 (the original is only read, never changed, moved or deleted);
  2. copies it in blocks into one new waiting folder under `Data downloads/_incoming/`;
  3. reads the copy's SHA-256 and compares it with the original's; a difference stops the run;
  4. screens the copy with the download gate's own screening (`General tools/download_gate.py`, function screen_file: type by content; for an Office file of the zipped kind no macro part, no embedded object);
  5. has the gate accept it (function accept_file): the copy is moved into the source's folder, set read-only, and gets its row in `Data downloads/Download manifest.md` and its line in `Data downloads/originals.sha256`; a file of the same name is never overwritten;
  6. reads the SHA-256 of the accepted file once more and compares it with the original's.
It writes one table with a row per file (original name, name in the project, sizes, the three hashes, the verdict).

Without the flag --take-in it is a dry run: steps 1 and 4 on the originals only, nothing is written.
Bounds: a file larger than --max-bytes is refused; the gate's reserve of free room on the disk is kept; blocks of 1 MiB.
Output: one labelled line per step; the explanations are in this text and in the report of the folder.
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
TABLE_COLUMNS = ["original_folder", "original_name", "name_in_the_project", "folder_in_the_project", "bytes", "sha256_of_the_original", "sha256_of_the_copy_before_acceptance", "sha256_of_the_accepted_file", "hashes_equal", "type_found", "screening"]


def tool(name: str):
    """Load one program of `General tools` by its path, without changing the search path of Python."""
    path = VARIANT / "General tools" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"general_tools_{name}", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def copy_in_blocks(source: Path, target: Path, block_bytes: int, max_bytes: int) -> int:
    """Copy source to a new file target, block by block; refuses to replace a file. Returns the bytes written."""
    written = 0
    with open(source, "rb") as reader, open(target, "xb") as writer:
        while True:
            block = reader.read(block_bytes)
            if not block:
                return written
            written += len(block)
            if written > max_bytes:
                raise ValueError(f"more than {max_bytes} bytes")
            writer.write(block)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("files", nargs="+")
    parser.add_argument("--source", required=True, help="name of the source; becomes the folder name under Data downloads")
    parser.add_argument("--address", required=True, help="the address the student named for the files")
    parser.add_argument("--terms", required=True)
    parser.add_argument("--who", required=True)
    parser.add_argument("--table", required=True, help="path of the table to write; never replaced")
    parser.add_argument("--max-bytes", type=int, default=50 * 1024**2)
    parser.add_argument("--take-in", action="store_true", help="copy, screen and accept; without it nothing is written")
    arguments = parser.parse_args()
    gate = tool("download_gate")
    originals = [Path(text) for text in arguments.files]
    for original in originals:
        if not original.is_file() or original.is_symlink():
            print(f"refused | not a plain file | {original}")
            return 2
        if original.stat().st_size > arguments.max_bytes:
            print(f"refused | larger than {arguments.max_bytes} bytes | {original.name}")
            return 2
    names = [gate.safe_file_name(original.name) for original in originals]
    if len(set(names)) != len(names):
        print("refused | two files would get the same name in the project")
        return 2
    total = sum(original.stat().st_size for original in originals)
    fits, left = gate.room_decision(shutil.disk_usage(gate.DOWNLOADS).free, 2 * total)
    print(f"files | {len(originals)} | bytes together | {total} | room left after two copies | {left} | {'fits' if fits else 'DOES NOT FIT'}")
    if not fits:
        return 2
    table_path = Path(arguments.table)
    if arguments.take_in and table_path.exists():
        print(f"refused | the table exists and is never replaced | {table_path.name}")
        return 2
    if not arguments.take_in:
        for original, name in zip(originals, names):
            verdict = gate.screen_file(original)
            print(f"dry run | {original.name} | {original.stat().st_size} bytes | sha256 {gate.sha256_file(original)} | name in the project: {name} | {verdict.line()}")
        print("dry run | nothing was written; pass --take-in to copy, screen and accept")
        return 0
    waiting_folder = gate.INCOMING / f"{dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')} {gate.safe_file_name(arguments.source)} (copies of the student's files)"
    waiting_folder.mkdir(parents=True, exist_ok=False)
    rows = []
    worst = 0
    for original, name in zip(originals, names):
        hash_original = gate.sha256_file(original)
        waiting = waiting_folder / name
        written = copy_in_blocks(original, waiting, gate.CHUNK_BYTES, arguments.max_bytes)
        hash_copy = gate.sha256_file(waiting)
        if hash_copy != hash_original or written != original.stat().st_size:
            print(f"STOPPED | the copy differs from the original | {original.name} | the copy stays in the waiting folder")
            return 1
        verdict = gate.screen_file(waiting)
        print(f"screening | {name} | {verdict.line()}")
        if not verdict.passed:
            print(f"left waiting | {name} | not opened, not deleted")
            worst = 1
            rows.append([str(original.parent), original.name, name, "(left in the waiting folder)", str(written), hash_original, hash_copy, "", "copy equals original; not accepted", verdict.kind, "FAILED: " + "; ".join(verdict.reasons)])
            continue
        done, message = gate.accept_file(waiting, arguments.source, arguments.address, verdict, arguments.terms, arguments.who, name)
        print(message if done else f"left waiting | {message}")
        if not done:
            worst = 1
            rows.append([str(original.parent), original.name, name, "(left in the waiting folder)", str(written), hash_original, hash_copy, "", "copy equals original; not accepted", verdict.kind, message])
            continue
        accepted = gate.DOWNLOADS / gate.safe_file_name(arguments.source) / name
        hash_accepted = gate.sha256_file(accepted)
        equal = hash_accepted == hash_original == hash_copy
        print(f"hash check | {name} | original {hash_original[:16]} | copy {hash_copy[:16]} | accepted {hash_accepted[:16]} | {'equal' if equal else 'DIFFERENT'}")
        worst = max(worst, 0 if equal else 1)
        rows.append([str(original.parent), original.name, name, str(accepted.parent.relative_to(VARIANT)), str(written), hash_original, hash_copy, hash_accepted, "yes" if equal else "NO", verdict.kind, "passed" + (" (" + "; ".join(verdict.notes) + ")" if verdict.notes else "")])
    with open(table_path, "x", encoding="utf-8", newline="") as handle:
        handle.write("\t".join(TABLE_COLUMNS) + "\n")
        for row in rows:
            handle.write("\t".join(cell.replace("\t", " ").replace("\n", " ") for cell in row) + "\n")
    print(f"table | {table_path.name} | rows {len(rows)}")
    try:
        waiting_folder.rmdir()
        print("waiting folder | empty, removed")
    except OSError:
        print(f"waiting folder | not empty, kept | {waiting_folder.relative_to(gate.DOWNLOADS)}")
    print(f"originals | read only; not changed, not moved, not deleted | {len(originals)}")
    return worst


if __name__ == "__main__":
    sys.exit(main())
