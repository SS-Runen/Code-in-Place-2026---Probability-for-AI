#!/usr/bin/env python3
"""Checks of the helper files of the variant: the detailed log, the short list, the source list and the file index.

Written by the AI (Claude Fable 5.2) on 2026-11-25.

It WARNS and BLOCKS NOTHING: it reads files, prints findings, changes nothing, and always ends with exit code 0.

What it checks:
  Q  every passage that the detailed log sets in curly quotation marks stands word for word in the copies of the
     student's messages in "Log evidence" (runs of blanks and line breaks count as one blank);
  R  the entries of the log are numbered 1, 2, 3, ... without a gap, and "rests on" names only entries that exist;
     the count of entries by who and weight is printed;
  N  the short list (AI-NOTES.md) holds at most 300 words below its dividing line, and names only entries that exist;
  S  every block of SOURCES.md has every field, and keys run S001, S002, ... without a gap;
  F  every file of the variant is covered by a row of "File index.md", every row names something that exists,
     and a SHA-256 written in a row equals the file's;
  P  every path that a helper file names in backticks exists, or is listed in the folder guide as not made yet.

Run:  python -I -B check_helper_files.py
Output: labels and data only.
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

VARIANT_FOLDER = Path(__file__).resolve().parent.parent
RECORD = "AI use and decision record.md"
NOTES = "AI-NOTES.md"
SOURCES = "SOURCES.md"
INDEX = "File index.md"
GUIDE = "Folder guide.md"
EVIDENCE_FOLDER = "Log evidence"
MESSAGES_PREFIX = "Your messages word for word"
WORD_LIMIT = 300
SOURCE_FIELDS = ("kind", "author", "date", "title", "publisher", "address", "accessed", "how read", "terms", "first named by", "used in")
NOT_INDEXED_PARTS = ("__pycache__", "Data downloads/_incoming/", "Source search/index/")
POINTER_FILES = (RECORD, NOTES, SOURCES, INDEX, GUIDE, "Data source catalogue.md", "Measures catalogue.md", "Gemini report stock-take.md", "Collection coverage.md", "Data collection pipeline.md")  # the last two added 2026-11-27 (decision record, entry 385)
# Names that the folder guide uses for a file of every model folder or data folder, not for one file at the top of the variant.
GENERIC_NAMES = ("README.md", "Data use.md", "originals.sha256", "units.csv", "Download manifest.md", "Split register.md", "Comparison register.md", "Test set openings.csv", "reports of companies on the training side of the master split.txt", "task for a reference read.md", "task for a spot check.md", "reports to run.tsv", "add_search_hits_to_requests.py", "compare_before_after_hits.py")  # "reports to run.tsv" stands in both sample folders of the search-method work and was written without its folder in decision record entry 291; "add_search_hits_to_requests.py" is named in entry 336 as a program that is no longer on disk (written in an attempt stopped at 14:40 on 2026-11-26; see entry 338); "compare_before_after_hits.py" is named without its folder in entry 339 (a copy lies in Ad hoc/2026-11-26 Search methods/); no entry is edited (rule of entry 267)
CHUNK_BYTES = 1024**2
MAX_FILES = 200_000


def normalise(text: str) -> str:
    """Runs of blanks, tabs and line breaks become one blank."""
    return " ".join(text.split())


def curly_quoted(text: str) -> list[str]:
    """Return every passage set between a left and a right curly quotation mark."""
    return re.findall(r"“([^“”]*)”", text)


# The AI's own words that an entry set in curly quotation marks by mistake (curly marks are kept for the student's words). The entries are not edited (rule of entry 267); the correction entry is named beside each.
AI_WORDS_QUOTED_IN_ERROR = (
    "Which change should come before the run resumes?",  # entry 335: the question of the app's next-step box; corrected in entry 338
    "Resume unchanged",  # entry 335: a button of that box; corrected in entry 338
)


def quotes_not_in_evidence(record_text: str, evidence_text: str, known_errors: tuple[str, ...] = AI_WORDS_QUOTED_IN_ERROR) -> list[str]:
    """Return the curly-quoted passages of the log that do not stand word for word in the evidence, leaving out the passages listed as the AI's words quoted in error."""
    evidence = normalise(evidence_text)
    known = {normalise(text) for text in known_errors}
    return [passage for passage in curly_quoted(record_text) if normalise(passage) not in evidence and normalise(passage) not in known]


def record_rows(record_text: str) -> list[dict]:
    """Return the rows of the numbered record: number, time, who, kind, weight, what, rests on."""
    rows = []
    for line in record_text.splitlines():
        cells = [cell.strip() for cell in line.split("|")]
        if len(cells) >= 9 and re.fullmatch(r"\d+", cells[1]):
            rows.append({"number": int(cells[1]), "time": cells[2], "who": cells[3], "kind": cells[4], "weight": cells[5], "what": " | ".join(cells[6:-2]), "rests on": cells[-2]})
    return rows


def numbering_gaps(rows: list[dict]) -> list[int]:
    """Return the positions at which the entry number is not the position itself (1, 2, 3, ...)."""
    return [position for position, row in enumerate(rows, start=1) if row["number"] != position]


def bad_references(rows: list[dict]) -> list[tuple[int, int]]:
    """Return (entry, named entry) for every 'rests on' number that is not an earlier entry of the record. Dates written as YYYY-MM-DD are not entry numbers and are left out (added 2026-11-26: the cell of entry 317 holds the date of the student's message)."""
    found = []
    for row in rows:
        for text in re.findall(r"\d+", re.sub(r"\b\d{4}-\d{2}-\d{2}\b", " ", row["rests on"])):
            if not 1 <= int(text) < row["number"]:
                found.append((row["number"], int(text)))
    return found


def tally(rows: list[dict]) -> dict[tuple[str, str], int]:
    counts: dict[tuple[str, str], int] = {}
    for row in rows:
        key = (row["who"], row["weight"])
        counts[key] = counts.get(key, 0) + 1
    return counts


def words_below_line(notes_text: str) -> int:
    """Count the words of the short list below its first dividing line '---'. A word is a run of characters without a blank."""
    parts = re.split(r"^---\s*$", notes_text, maxsplit=1, flags=re.MULTILINE)
    return len((parts[1] if len(parts) == 2 else notes_text).split())


def entry_numbers_in_brackets(notes_text: str) -> list[int]:
    """Return the entry numbers that the short list names in round brackets, such as (18) or (21 to 23) or (25, 32)."""
    numbers: list[int] = []
    for inside in re.findall(r"\(([0-9][0-9, to]*)\)", notes_text):
        numbers.extend(int(text) for text in re.findall(r"\d+", inside))
    return numbers


def source_blocks(sources_text: str) -> dict[str, dict[str, str]]:
    """Return {key: {field: value}} for every block that begins with a heading such as '## S001'."""
    blocks: dict[str, dict[str, str]] = {}
    current = None
    for line in sources_text.splitlines():
        heading = re.fullmatch(r"## (S\d{3})\s*", line)
        if heading:
            current = heading.group(1)
            blocks[current] = {}
        elif current and line.startswith("- ") and ":" in line:
            name, value = line[2:].split(":", 1)
            blocks[current][name.strip()] = value.strip()
    return blocks


def source_problems(blocks: dict[str, dict[str, str]], fields: tuple[str, ...] = SOURCE_FIELDS) -> list[str]:
    problems = []
    for position, key in enumerate(blocks, start=1):
        if key != f"S{position:03d}":
            problems.append(f"{key} stands at position {position}")
        for name in fields:
            if not blocks[key].get(name):
                problems.append(f"{key} lacks the field '{name}'")
    return problems


def index_rows(index_text: str) -> list[dict]:
    """Return the rows of the file index: the path in backticks in the first cell, and a 64-character SHA-256 if a cell holds one."""
    rows = []
    for line in index_text.splitlines():
        cells = [cell.strip() for cell in line.split("|")]
        if len(cells) >= 4:
            path = re.fullmatch(r"`([^`]+)`", cells[1])
            if path:
                digest = next((re.fullmatch(r"`?([0-9a-f]{64})`?", cell).group(1) for cell in cells[2:] if re.fullmatch(r"`?([0-9a-f]{64})`?", cell)), "")
                rows.append({"path": path.group(1), "sha256": digest})
    return rows


def uncovered(files: list[str], row_paths: list[str]) -> list[str]:
    """Return the files that no row covers. A row covers its own path; a row that ends in '/' covers everything inside."""
    folders = tuple(path for path in row_paths if path.endswith("/"))
    exact = set(row_paths)
    return [name for name in files if name not in exact and not name.startswith(folders)]


def backticked_paths(text: str) -> list[str]:
    """Return backticked texts that look like a path inside the variant: they end in a file ending or in '/'."""
    found = []
    for inside in re.findall(r"`([^`\n]+)`", text):
        if re.search(r"\.(md|py|pdf|csv|tsv|json|txt|sha256|sqlite)$", inside) or inside.endswith("/"):
            if not inside.startswith(("http", "~", "/", ".claude", "<")) and "<" not in inside and "*" not in inside:
                found.append(inside)
    return found


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(CHUNK_BYTES)
            if not block:
                return digest.hexdigest()
            digest.update(block)


def files_of_variant(folder: Path) -> list[str]:
    names = []
    for path in sorted(folder.rglob("*")):
        if path.is_file():
            relative = path.relative_to(folder).as_posix()
            if not any(part in relative + "/" or part in relative for part in NOT_INDEXED_PARTS):
                names.append(relative)
            if len(names) > MAX_FILES:
                break
    return names


def read(folder: Path, name: str) -> str:
    path = folder / name
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def main() -> int:
    folder = VARIANT_FOLDER
    warnings = 0

    def warn(label: str, detail: str) -> None:
        nonlocal warnings
        warnings += 1
        print(f"WARNING | {label} | {detail}")

    record_text = read(folder, RECORD)
    evidence_files = sorted((folder / EVIDENCE_FOLDER).glob(MESSAGES_PREFIX + "*.md")) if (folder / EVIDENCE_FOLDER).is_dir() else []
    evidence_text = "\n".join(path.read_text(encoding="utf-8") for path in evidence_files)
    quotes = curly_quoted(record_text)
    missing = quotes_not_in_evidence(record_text, evidence_text)
    print(f"Q | curly-quoted passages in the log | {len(quotes)} | not found word for word | {len(missing)} | files of messages read | {len(evidence_files)}")
    for passage in missing:
        warn("Q", f"not in the student's messages: {passage[:140]}")

    rows = record_rows(record_text)
    print(f"R | entries of the log | {len(rows)}")
    for position in numbering_gaps(rows):
        warn("R", f"entry at position {position} carries the number {rows[position - 1]['number']}")
    for entry, named in bad_references(rows):
        warn("R", f"entry {entry} rests on {named}, which is not an earlier entry")
    for (who, weight), count in sorted(tally(rows).items()):
        print(f"R | entries by who and weight | {who} | {weight} | {count}")

    notes_text = read(folder, NOTES)
    words = words_below_line(notes_text)
    print(f"N | words of the short list below its line | {words} | limit {WORD_LIMIT}")
    if words > WORD_LIMIT:
        warn("N", f"the short list holds {words} words, more than {WORD_LIMIT}")
    for number in entry_numbers_in_brackets(notes_text):
        if not 1 <= number <= len(rows):
            warn("N", f"the short list names entry {number}, which the log does not hold")

    blocks = source_blocks(read(folder, SOURCES))
    print(f"S | source blocks | {len(blocks)}")
    for problem in source_problems(blocks):
        warn("S", problem)
    for name in POINTER_FILES:
        for key in sorted(set(re.findall(r"\bS\d{3}\b", read(folder, name)))):
            if key not in blocks:
                warn("S", f"{name} names {key}, which SOURCES.md does not hold")

    on_disk = files_of_variant(folder)
    index = index_rows(read(folder, INDEX))
    row_paths = [row["path"] for row in index]
    print(f"F | files of the variant | {len(on_disk)} | rows of the file index | {len(index)}")
    for name in uncovered(on_disk, row_paths):
        warn("F", f"no row of the file index covers: {name}")
    for row in index:
        target = folder / row["path"]
        if not target.exists():
            warn("F", f"a row of the file index names something that is not on disk: {row['path']}")
        elif row["sha256"] and target.is_file() and sha256_file(target) != row["sha256"]:
            warn("F", f"the file differs from the SHA-256 in its row (its description may be out of date): {row['path']}")

    not_made_yet = set()
    for line in read(folder, GUIDE).splitlines():
        if "not made yet" in line:
            not_made_yet.update(re.findall(r"^([A-Za-z][^/\n]*?(?:\.md|/))\s", line))
    checked = 0
    for name in POINTER_FILES:
        for pointer in sorted(set(backticked_paths(read(folder, name)))):
            if pointer in GENERIC_NAMES:
                continue
            checked += 1
            if not (folder / pointer).exists() and not (folder.parent.parent / pointer).exists():
                if not any(pointer.startswith(planned.rstrip("/")) for planned in not_made_yet):
                    warn("P", f"{name} names a path that is not on disk: {pointer}")
    print(f"P | paths in backticks checked | {checked} | listed in the folder guide as not made yet | {len(not_made_yet)}")

    print(f"warnings | {warnings}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
