#!/usr/bin/env python3
"""Chooses the files of the commit that the student ordered on 2026-12-02 (decision record, entry 498), and checks the chosen files before they are staged.

Written by the AI (Claude Opus 5.5) on 2026-12-02. It reads `git status`, the files it chooses, their versions at HEAD and the key files in `Keys (never commit)/`.
It prints paths and counts only: never a string of a key file, never an address, never a value of a price provider. It stages and commits nothing.

The student's words (entry 498): "Commit all code and helper files necessary for replication and judgment. Do not commit any data files."
"Include the splits and registers, but do not include raw source files or the actual data set for training and testing."
The rules below are the AI's reading of those words (entry 498, points 2 to 5); the student may correct it. Each path that `git status` lists in the variant folder
(untracked files one by one) goes through them in this order, and the first rule that fits decides:
  L1  a deletion (the five files that the student deleted on 2026-11-27): left out; a deletion is not committed without the student's word.
  L2  `Keys (never commit)/`: left out (its own ignore file keeps it out of git anyway).
  L3  `Processed data/`: left out; it holds the data set for training and testing and the tables it is built from.
  R1  the three records of the downloads in `Data downloads/` (manifest, list of hashes, list of deleted files): chosen, as registers.
  L4  any other file of `Data downloads/`: left out, a raw source file.
  L5  untracked files of `Ad hoc/2026-11-26 Search methods/` (report texts written from filings, the agents' answers and requests) and the sampling frame of
      `Ad hoc/2026-11-27 Extraction check preparation and jurisdiction scan/`: left out, as in every commit since 2026-11-27.
  R2  the dated copies of `Companies left out of the collection.tsv` in `Ad hoc/`: chosen, as registers.
  H1  the table of quotations of a helper agent looked up in their web pages: chosen, a record of a check of sources (no company, value or price in it).
  H2  the profile of columns written by the column check (`columns of every table.tsv`): chosen, the check's report (counts by column; the values of a column
      are written only when it holds 12 or fewer different ones).
  L6  any other table of `Ad hoc/` (.tsv, .csv, .json, .gz, .zip), new or changed: left out, a table of companies, values, orders, inputs or samples. Where git
      holds an earlier version (the sample of entries traced to their raw records), that version stays as it is.
  C   everything else that `git status` lists (programs and tests, notes, printed outputs, the records and helper files at the top of the variant, the copies in
      `Log evidence/`, the splits in `Data splits/`, the registers at the top of the variant): chosen.
Checks of the chosen files (command `check`):
  K  no chosen file holds a string of a key file: every run of 8 or more non-blank characters and every whole line of 8 or more characters of each file in
     `Keys (never commit)/` (but its own ignore file and READ ME) is looked for in every chosen file. A file that holds one is named, with the number of such
     strings and whether all of them are names of a header of an HTTP request (HEADER_NAMES: a key file may begin with such a name, which programs and tests
     also write); the strings themselves are never printed. The check fails only for a string that is not such a name.
  A  address-like strings (of the form name@domain.tld): for each chosen file, the number of such strings that its version at HEAD did not hold already
     (noreply@anthropic.com of the commit lines is not counted), and how many of them have a domain reserved for examples (RESERVED_DOMAINS: example.com,
     example.org, example.net, a name ending in .invalid, .test or .example, and the placeholder domain.tld). Only counts are printed.
  P  values of a price provider: rows of a price file (a date followed by four or more numbers separated by commas), price fields followed by a number
     (open, high, low, close, adjOpen, adjHigh, adjLow, adjClose, divCash, splitFactor, "adjusted close", "dividend amount", with = or :), and the words
     "traded price" or "adjusted price" followed by a number. For each chosen file the number of such lines now and at HEAD is printed; a file with more lines
     now than at HEAD is listed, with its lines shown with every digit replaced by #, so that the AI can judge them without a value being printed.
  S  sizes: the number of chosen files, their bytes, and the largest file.

Run from the variant folder:
  python -I -B "Ad hoc/2026-12-02 Commit of the work after 0c0980b/select_and_check_the_files_of_the_commit.py" choose PATHS_FILE
  python -I -B "Ad hoc/2026-12-02 Commit of the work after 0c0980b/select_and_check_the_files_of_the_commit.py" check PATHS_FILE
  python -I -B "Ad hoc/2026-12-02 Commit of the work after 0c0980b/select_and_check_the_files_of_the_commit.py" check PATHS_FILE --plant-error FOLDER
  (the last writes a made-up file into FOLDER, which must lie outside the repository, to show that each check can fail; see command_check)
PATHS_FILE gets (choose) or gives (check) the chosen paths, separated by NUL and relative to the top of the repository, for
`git add --pathspec-from-file=PATHS_FILE --pathspec-file-nul`. Bounds: one file is read at a time; the largest chosen file is a few megabytes.
"""
from __future__ import annotations

import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

VARIANT = Path.cwd()
DOWNLOAD_RECORDS = ("Data downloads/Download manifest.md", "Data downloads/originals.sha256", "Data downloads/Deleted files.tsv")
LEFT_OUT_SINCE_2026_11_27 = ("Ad hoc/2026-11-26 Search methods/", "Ad hoc/2026-11-27 Extraction check preparation and jurisdiction scan/sampling frame - units.tsv")
REGISTER_COPY = re.compile(r"^Ad hoc/[^/]+/Companies left out of the collection \(copy [^/]*\)\.tsv$")
QUOTATIONS_TABLE = re.compile(r"^Ad hoc/[^/]+/quotations of the helper agent looked up in the pages[^/]*\.tsv$")
COLUMN_PROFILE = "Ad hoc/2026-11-30 Partial run and data quality check/columns of every table.tsv"
TABLE_SUFFIXES = (".tsv", ".csv", ".json", ".gz", ".zip")
ADDRESS = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PRICE_ROW = re.compile(r"^\s*\d{4}-\d{2}-\d{2}(?:[T ][^,\s]*)?,(?:\s*-?\d+(?:\.\d+)?(?:[eE]-?\d+)?\s*,){3,}\s*-?\d")
PRICE_FIELD = re.compile(r"(?<![A-Za-z_])(?:open|high|low|close|adjOpen|adjHigh|adjLow|adjClose|divCash|splitFactor|adjusted close|dividend amount)[\"']?\s*[=:]\s*[\"']?-?\d", re.IGNORECASE)
PRICE_WORDS = re.compile(r"(?:traded price|adjusted price)\s+-?\d")
HEADER_NAMES = frozenset({"User-Agent:", "User-Agent", "Authorization:", "Authorization"})


def reserved_domain(address: str) -> bool:
    """Whether an address-like string has a domain reserved for examples (RFC 2606 names, and the placeholder domain.tld). Pure."""
    domain = address.rsplit("@", 1)[1].lower()
    return domain in ("example.com", "example.org", "example.net", "domain.tld") or domain.endswith((".invalid", ".test", ".example"))


def rule_of(state: str, inside: str) -> tuple[str, bool, str]:
    """(rule id, chosen, reason) for one path of `git status`. state: the two status letters; inside: the path from the variant folder. Pure."""
    if "D" in state:
        return "L1", False, "deleted by the student on 2026-11-27; a deletion is not committed without the student's word"
    if inside.startswith("Keys (never commit)"):
        return "L2", False, "the keys"
    if inside.startswith("Processed data/"):
        return "L3", False, "the data set for training and testing and the tables it is built from"
    if inside in DOWNLOAD_RECORDS:
        return "R1", True, "a register of the downloads"
    if inside.startswith("Data downloads/"):
        return "L4", False, "a raw source file"
    if state == "??" and inside.startswith(LEFT_OUT_SINCE_2026_11_27):
        return "L5", False, "left out since 2026-11-27 (report texts, the agents' answers and requests, the sampling frame)"
    if REGISTER_COPY.match(inside):
        return "R2", True, "a dated copy of the register of companies left out"
    if QUOTATIONS_TABLE.match(inside):
        return "H1", True, "a record of a check of sources"
    if inside == COLUMN_PROFILE:
        return "H2", True, "the column check's report"
    if inside.startswith("Ad hoc/") and inside.endswith(TABLE_SUFFIXES):
        return "L6", False, "a table of companies, values, orders, inputs or samples"
    return "C", True, "code, a helper file, a split or a register"


def status_records(root: Path) -> list[tuple[str, str]]:
    """(state, path from the top of the repository) for every path that git lists as changed or untracked in the variant folder, untracked files one by one."""
    out = subprocess.run(["git", "status", "--porcelain=v1", "-z", "--untracked-files=all", "--", "."], capture_output=True, check=True, cwd=VARIANT).stdout.decode("utf-8")
    records, parts, index = [], out.split("\0"), 0
    while index < len(parts):
        record = parts[index]
        index += 1
        if not record:
            continue
        state, path = record[:2], record[3:]
        if state[0] in "RC":  # a rename or copy carries its old path as the next field
            index += 1
        records.append((state, path))
    return records


def top_of_repository() -> Path:
    return Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True, cwd=VARIANT).stdout.strip())


def command_choose(paths_file: Path) -> int:
    root = top_of_repository()
    prefix = VARIANT.relative_to(root).as_posix() + "/"
    chosen, by_rule, left_out = [], Counter(), defaultdict(list)
    for state, path in status_records(root):
        inside = path[len(prefix):] if path.startswith(prefix) else path
        rule, take, reason = rule_of(state, inside)
        by_rule[(rule, reason, state.strip() or state)] += 1
        if take:
            chosen.append(path)
        else:
            left_out[(rule, reason)].append(inside)
    for (rule, reason, state), count in sorted(by_rule.items()):
        print(f"rule | {rule} | {'chosen' if rule[0] in 'CRH' else 'left out'} | git state {state} | files {count} | {reason}")
    for (rule, reason), paths in sorted(left_out.items()):
        folders = Counter(path.split("/")[0] + ("/" + path.split("/")[1] if path.count("/") >= 2 and path.split("/")[0] in ("Ad hoc", "Processed data", "Data downloads") else "") for path in paths)
        if len(paths) <= 30:
            for path in sorted(paths):
                print(f"left out | {rule} | {path}")
        else:
            for folder, count in sorted(folders.items()):
                print(f"left out | {rule} | {folder}/ | files {count}")
    kinds = Counter((Path(path[len(prefix):]).parts[0] if "/" in path[len(prefix):] else "(top of the variant)", Path(path).suffix or "(none)") for path in chosen)
    for (folder, suffix), count in sorted(kinds.items()):
        print(f"chosen | {folder} | {suffix} | files {count}")
    print(f"chosen | files {len(chosen)} | bytes {sum((root / path).stat().st_size for path in chosen)}")
    paths_file.write_bytes("\0".join(chosen).encode("utf-8"))
    print(f"written | the chosen paths | {paths_file.name}")
    return 0


def key_strings() -> set[str]:
    """Every run of 8 or more non-blank characters and every whole line of 8 or more characters of the key files. Never printed."""
    strings = set()
    for key_file in sorted((VARIANT / "Keys (never commit)").iterdir()):
        if key_file.is_file() and key_file.name not in ("READ ME.txt", ".gitignore"):
            text = key_file.read_text(encoding="utf-8", errors="replace")
            strings |= {token for token in re.split(r"\s+", text) if len(token) >= 8}
            strings |= {line.strip() for line in text.splitlines() if len(line.strip()) >= 8}
    return strings


def at_head(root: Path, path: str) -> str:
    """The text of a file at HEAD, or '' when git holds none."""
    result = subprocess.run(["git", "show", f"HEAD:{path}"], capture_output=True, cwd=root)
    return result.stdout.decode("utf-8", errors="replace") if result.returncode == 0 else ""


def price_lines(text: str) -> list[str]:
    """The lines of a text that look like a value of a price provider (patterns of the docstring, check P). Pure."""
    return [line for line in text.splitlines() if PRICE_ROW.search(line) or PRICE_FIELD.search(line) or PRICE_WORDS.search(line)]


def masked(line: str) -> str:
    """A line with every digit replaced by #, cut to 160 characters. Pure."""
    return re.sub(r"\d", "#", line.strip())[:160]


PLANTED_STRING = "planted-string-of-a-key-file-2026"


def command_check(paths_file: Path, plant_folder: Path | None = None) -> int:
    """With plant_folder, a made-up file is written there (never in the repository) and added to the files checked: it holds a made-up string that is added
    to the strings of the key files in memory, a made-up address with a domain not reserved for examples, and a made-up row of the form of a price file, so
    that each of the checks K, A and P must report it and the command must fail."""
    root = top_of_repository()
    paths = [path for path in paths_file.read_bytes().decode("utf-8").split("\0") if path]
    secrets = key_strings()
    if plant_folder is not None:
        planted = plant_folder / "planted file of the commit check.txt"
        made_up_address = "someone" + "@" + "planted-domain.org"  # built from parts, so that this program's own text holds no address
        made_up_price_row = ",".join(("2010-01-29", "1.0", "2.0", "0.5", "1.5", "100"))  # likewise: the source holds no line of the form of a price file
        planted.write_text(f"{PLANTED_STRING}\n{made_up_address}\n{made_up_price_row}\n", encoding="utf-8")
        secrets.add(PLANTED_STRING)
        paths.append(str(planted.resolve()))
    with_secret, with_other_secret, address_files, other_address_files, price_files, largest, total = 0, 0, 0, 0, 0, (0, ""), 0
    for path in paths:
        data = (root / path).read_bytes()
        total += len(data)
        largest = max(largest, (len(data), path))
        text = data.decode("utf-8", errors="replace")
        matched = [secret for secret in secrets if secret in text]
        if matched:
            with_secret += 1
            only_header_names = all(secret in HEADER_NAMES for secret in matched)
            with_other_secret += not only_header_names
            print(f"K | a chosen file holds a string of a key file | {path} | strings {len(matched)} | " + ("all of them names of a header of an HTTP request" if only_header_names else "NOT ONLY NAMES OF A HEADER"))
        head = at_head(root, path)
        new_addresses = set(ADDRESS.findall(text)) - set(ADDRESS.findall(head)) - {"noreply@anthropic.com"}
        if new_addresses:
            address_files += 1
            reserved = sum(reserved_domain(address) for address in new_addresses)
            other_address_files += reserved < len(new_addresses)
            print(f"A | address-like strings that HEAD did not hold | {path} | strings {len(new_addresses)} | with a domain reserved for examples {reserved}")
        now, before = price_lines(text), price_lines(head)
        if len(now) > len(before):
            price_files += 1
            print(f"P | lines that look like a price value | {path} | now {len(now)} | at HEAD {len(before)}")
            for line in now[:6]:
                print(f"P | masked | {masked(line)}")
    print(f"K | strings of the key files compared {len(secrets)} | chosen files that hold one {with_secret} | of them holding a string that is not a name of a header {with_other_secret}")
    print(f"A | chosen files with an address-like string that HEAD did not hold {address_files} | of them with one whose domain is not reserved for examples {other_address_files}")
    print(f"P | chosen files with more lines that look like a price value than at HEAD {price_files}")
    print(f"S | files {len(paths)} | bytes {total} | largest {largest[0]} bytes: {largest[1]}")
    return 1 if with_other_secret or other_address_files else 0


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "choose":
        sys.exit(command_choose(Path(sys.argv[2])))
    if len(sys.argv) == 3 and sys.argv[1] == "check":
        sys.exit(command_check(Path(sys.argv[2])))
    if len(sys.argv) == 5 and sys.argv[1] == "check" and sys.argv[3] == "--plant-error":
        sys.exit(command_check(Path(sys.argv[2]), Path(sys.argv[4])))
    print("use: choose PATHS_FILE | check PATHS_FILE [--plant-error FOLDER_OUTSIDE_THE_REPOSITORY]")
    sys.exit(2)
