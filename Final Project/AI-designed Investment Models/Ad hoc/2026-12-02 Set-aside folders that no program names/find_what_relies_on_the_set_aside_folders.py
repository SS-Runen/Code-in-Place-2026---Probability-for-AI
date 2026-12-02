#!/usr/bin/env python3
"""What relies on the folders of tables set aside under `Processed data/` that no program names: references in the code, in the saved outputs and in the documents of the variant. Labels and data only; reads, writes nothing.

Written by the AI (Claude Opus 5.5) on 2026-12-02 for the student's question of 12:18:55 (decision record, entry 513).

The folders: every folder under `Processed data/` at depth 1 or 2 whose name holds "superseded" or "set aside" (any case), less those whose name stands in the text of a
program of the variant (a .py file outside `Processed data/`, `Data downloads/` and this program's own folder); entry 512 counted 58 of them.
Searched, one file at a time: the .py, .md, .sh and .json files of the variant (up to 20 MB each) and its .txt, .tsv and .csv files (up to 5 MB each), outside
`Processed data/`, `Data downloads/`, `Log evidence/` and `Keys (never commit)/` (never opened), outside every folder named texts (copies of the texts of reports)
and outside this program's own folder; and the .json, .md and .txt files under `Processed data/` outside the set-aside folders.
For each folder:
  N  lines that hold the folder's own name, as written;
  C  lines that hold its core, the name up to its first " (" (the whole name where it has none), but not the name;
  F  file names (outside `Processed data/`) that hold its time stamp and a word of its kind of table: saved outputs of a run on that build;
  S  lines of the documents (.md files and `Measures register.tsv`) that hold its time stamp, written HH:MM or HH.MM, and a word of its kind of table: candidates to be read, not proofs.
The time stamp is the HH.MM after the name's first date, or else the first HH.MM of the name.
Printed: one line per folder with its size, files and counts, then each N, C and F hit and up to 6 S hits, each with a window of its line.
Then the groups of the note beside this program (the AI's reading of the hits, named in GROUPS by the start of each folder's name): the number of folders and their megabytes,
and the members of a group of at most 6; then the folders with a saved output under `Ad hoc/` that names them (N in a .txt there) or whose file name holds their time stamp
and kind (F), the folders named in a helper file (HELPER_FILES), and the folders of none of these.
`--plant-reference`: an in-memory document that names the first folder is added to those searched; its count N rises by one, to show that the search finds a name.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

VARIANT = Path(__file__).resolve().parents[2]
PROCESSED = VARIANT / "Processed data"
HERE = Path(__file__).resolve().parent
SKIP_TOP = {"Processed data", "Data downloads", "Log evidence", "Keys (never commit)"}
LARGE_SUFFIXES, SMALL_SUFFIXES = {".py", ".md", ".sh", ".json"}, {".txt", ".tsv", ".csv"}
MAX_LARGE, MAX_SMALL = 20 * 1024 * 1024, 5 * 1024 * 1024
KINDS = (("Collection coverage", ("coverage",)), ("Commitments", ("commitment",)), ("Company item values", ("item values", "item table", "stage 6")),
         ("Company profit", ("profit",)), ("Current liabilities from balance-sheet lines", ("c19", "check files", "balance-sheet lines", "trial build", "build of")),
         ("Price collection", ("queue",)), ("Statement files joined", ("joined", "further registrant", "first run")), ("Superseded documents", ("readable view",)),
         ("Tables of measures, company tables", ("company table", "company tables", "tables of", "build of")),
         ("Tables of measures, economy tables", ("economy table", "economy tables", "economy")), ("Tables of measures, price tables", ("price table", "price tables")))
STAMP = re.compile(r"(?<![\d.:])(\d{2})[:.](\d{2})(?![\d:])")
# The AI's reading of the hits, for the note beside this program; each group names folders by the start of their names (a start that matches no folder is printed as such).
GROUPS = (("G1 the state that four notes of 2026-11-30 describe; their checks would need it to run again (entry 460)",
           ("Collection coverage, of 16,171 companies as built 2026-11-30 10.01", "Tables of measures, company tables of the build of 2026-11-30 10.06")),
          ("G2 the company table (with the coverage) in force when a collection decision was drawn; the decision itself is a file in git",
           ("Collection coverage, of 16,171 companies as built 2026-11-30 10.01", "Tables of measures, company tables of the build of 2026-11-30 10.06",
            "Tables of measures, company tables of the build of 2026-12-01 16.15", "Tables of measures, company tables of the build of 2026-12-01 17.37")),
          ("G3 the only record on disk of a number that the measures register states (row P01: 121 covered companies with a row at 18:21 on 2026-11-27)",
           ("Tables of measures, price tables of the build of 2026-11-27 18.21",)))
HELPER_FILES = ("File index.md", "Folder guide.md", "Work in progress.md", "AI use and decision record.md", "Collection coverage.md", "Data collection pipeline.md")


def is_aside(name: str) -> bool:
    lower = name.lower()
    return "superseded" in lower or "set aside" in lower


def set_aside_folders() -> list[Path]:
    return sorted(path for path in PROCESSED.rglob("*") if path.is_dir() and len(path.relative_to(PROCESSED).parts) <= 2 and is_aside(path.name))


def searched(path: Path) -> bool:
    """Whether a file is one of those searched (see the docstring)."""
    if not path.is_file() or HERE in path.parents:
        return False
    parts, suffix, size = path.relative_to(VARIANT).parts, path.suffix.lower(), path.stat().st_size
    if parts[0] == "Processed data":
        return suffix in {".json", ".md", ".txt"} and not any(is_aside(part) for part in parts[1:-1])
    if parts[0] in SKIP_TOP or "texts" in parts[:-1]:
        return False
    return (suffix in LARGE_SUFFIXES and size <= MAX_LARGE) or (suffix in SMALL_SUFFIXES and size <= MAX_SMALL)


def kind_words(relative: str) -> tuple[str, ...]:
    return next((words for start, words in KINDS if relative.startswith(start)), ())


def stamp_of(name: str) -> str | None:
    dated = re.search(r"\d{4}-\d{2}-\d{2} (\d{2}\.\d{2})", name)
    if dated:
        return dated.group(1)
    bare = re.search(r"(?<![\d.])(\d{2}\.\d{2})(?![\d.])", name)
    return bare.group(1) if bare else None


def window(line: str, start: int, width: int = 170) -> str:
    return line[max(0, start - width):start + width].replace("\t", " ").strip()


def main(arguments: list[str]) -> int:
    programs = [path.read_text(encoding="utf-8", errors="replace") for path in VARIANT.rglob("*.py")
                if not ({"Processed data", "Data downloads"} & set(path.relative_to(VARIANT).parts)) and HERE not in path.parents]   # this program's folder is left out: its table of kinds names "Superseded documents"
    all_folders = set_aside_folders()
    folders = [folder for folder in all_folders if not any(folder.name in text for text in programs)]
    info = []
    for folder in folders:
        relative = str(folder.relative_to(PROCESSED))
        name = folder.name
        core = name.split(" (", 1)[0]
        info.append({"folder": folder, "relative": relative, "name": name, "core": core, "stamp": stamp_of(name), "words": kind_words(relative), "N": [], "C": [], "F": [], "S": []})
    prefixes = sorted({item["core"][:14] for item in info})
    by_stamp: dict[str, list[dict]] = {}
    for item in info:
        if item["stamp"]:
            by_stamp.setdefault(item["stamp"], []).append(item)
    files = sorted(path for path in VARIANT.rglob("*") if searched(path))
    documents = [(path, None) for path in files]
    if "--plant-reference" in arguments and info:
        documents.append((VARIANT / "planted document (in memory only).md", f"A planted line that names `Processed data/{info[0]['relative']}`.\n"))
    for path, planted in documents:
        text = planted if planted is not None else path.read_text(encoding="utf-8", errors="replace")
        short = str(path.relative_to(VARIANT))
        is_document = path.suffix.lower() == ".md" or path.name == "Measures register.tsv"
        for number, line in enumerate(text.splitlines(), 1):
            if any(prefix in line for prefix in prefixes):
                for item in info:
                    if item["name"] in line:
                        item["N"].append(f"{short}:{number}")
                    elif item["core"] != item["name"] and item["core"] in line:
                        item["C"].append(f"{short}:{number} | {window(line, line.find(item['core']))}")
            if is_document:
                lower = None
                for match in STAMP.finditer(line):
                    for item in by_stamp.get(f"{match.group(1)}.{match.group(2)}", ()):
                        lower = lower if lower is not None else line.lower()
                        if any(word in lower for word in item["words"]) and not (item["S"] and item["S"][-1].startswith(f"{short}:{number} |")):
                            item["S"].append(f"{short}:{number} | {window(line, match.start())}")
        if planted is None and not short.startswith("Processed data"):
            lower_name = path.name.lower()
            for stamp, items in by_stamp.items():
                if stamp in path.name:
                    for item in items:
                        if any(word in lower_name for word in item["words"]):
                            item["F"].append(short)
    print(f"set-aside folders at depth 1 or 2 | {len(all_folders)} | named by a program | {len(all_folders) - len(folders)} | not named | {len(folders)} | files searched | {len(documents)}")
    totals = {key: 0 for key in "NCFS"}
    for item in info:
        contents = [path for path in item["folder"].rglob("*") if path.is_file()]
        size = sum(path.stat().st_size for path in contents)
        for key in totals:
            totals[key] += len(item[key])
        print(f"folder | {item['relative']} | MB {size / 1048576:.1f} | files {len(contents)} | stamp {item['stamp']} | N {len(item['N'])} | C {len(item['C'])} | F {len(item['F'])} | S {len(item['S'])}")
        for key in "NCF":
            for hit in item[key]:
                print(f"  {key} | {hit}")
        for hit in item["S"][:6]:
            print(f"  S | {hit}")
        if len(item["S"]) > 6:
            print(f"  S | and {len(item['S']) - 6} more")
    print(f"total | N {totals['N']} | C {totals['C']} | F {totals['F']} | S {totals['S']}")
    size_of = {item["relative"]: sum(path.stat().st_size for path in item["folder"].rglob("*") if path.is_file()) for item in info}
    def summary(label: str, members: list[str]) -> None:
        print(f"group | {label} | folders {len(members)} | MB {sum(size_of[member] for member in members) / 1048576:.1f}")
        if len(members) <= 6:
            for member in members:
                print(f"  member | {member} | MB {size_of[member] / 1048576:.1f}")
    in_groups: set[str] = set()
    for label, starts in GROUPS:
        members = []
        for start in starts:
            found = [item["relative"] for item in info if item["name"].startswith(start)]
            if not found:
                print(f"group | {label} | no folder begins with | {start}")
            members += found
        in_groups |= set(members)
        summary(label, members)
    summary("G1 to G3 together", sorted(in_groups))
    read_once = [item["relative"] for item in info if item["F"] or any(hit.startswith("Ad hoc/") and hit.split(":")[0].endswith(".txt") for hit in item["N"])]
    named_in_helpers = [item["relative"] for item in info if any(hit.split(":")[0] in HELPER_FILES for hit in item["N"] + [hit.split(" | ")[0] for hit in item["C"]])]
    summary("with a saved output under Ad hoc that names the folder (N in a .txt there) or whose file name holds its time stamp and kind (F): the printed output of its own build, of a check, comparison or count run on it, or a list that names it", read_once)
    summary("named in a helper file (" + ", ".join(HELPER_FILES) + ")", named_in_helpers)
    summary("in none of G1 to G3, without such a saved output, not named in a helper file", [item["relative"] for item in info if item["relative"] not in in_groups and item["relative"] not in read_once and item["relative"] not in named_in_helpers])
    rest = [item["relative"] for item in info if item["relative"] not in in_groups]
    summary("not in G1 to G3", rest)
    summary("not in G1 to G3, with such a saved output", [member for member in rest if member in read_once])
    summary("not in G1 to G3, named in a helper file", [member for member in rest if member in named_in_helpers])
    summary("not in G1 to G3, without such a saved output and not named in a helper file", [member for member in rest if member not in read_once and member not in named_in_helpers])
    for start, _words in KINDS:
        members = [member for member in rest if member.startswith(start)]
        if members:
            print(f"kind of the folders not in G1 to G3 | {start} | folders {len(members)} | MB {sum(size_of[member] for member in members) / 1048576:.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
