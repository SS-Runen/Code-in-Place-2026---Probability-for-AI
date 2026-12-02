#!/usr/bin/env python3
"""Keeps the text of a web page that was read in a browser as a text file, with its address, the time of the keeping and hashes, and lists the kept pages. It sends no request.

Written by the AI (Claude Fable 5.2) on 2026-12-02 for the student's answer "Keep extracted text" (decision record, entry 541) to the question how a release calendar that is a web page is kept on disk.
The download gate keeps no web page (its verdict: "a web page can hold scripts; web pages are kept as extracted text only"; the student's condition of entry 18 for downloads), and only the gate writes
into `Data downloads/` (folder guide, rule 2). So the text of a page gets a folder of its own.

What a kept file is. The text of a page, or of a named part of it, as a person or the AI took it out of the page in a browser. It is NOT the page as its source served it: it passed through a reading.
Each file says so at its head, with who read the page, how the text was taken out, and whether it is the whole text or an excerpt.
Where: `Pages kept as extracted text/<source>/<title> (kept on <date> at <hour.minute>).txt`, and one row for each kept file in `Pages kept as extracted text/List of pages kept.tsv`.
Times: the time in a file's name, at its head and in the list is read from the clock by this program at the moment of writing (the student's rule of entry 538); none is passed in.

Commands:
  keep    write one page's text. --source, --title, --address, --text-file, --who, --how, and either --whole or --excerpt-of "what part was kept". With --page-sha256 the SHA-256 that was computed
          inside the page for the same text is compared with the SHA-256 of the text handed over, so that a slip in copying the text out of the browser is seen; a difference is refused.
  verify  hash every listed file again and compare with the list. A difference or a missing file is a warning and stops nothing (exit code 0).
  list    print the list.
Refused by keep: a text that holds a mark-up tag (a kept text has none, and a tag can carry a script); a control character other than tab and line end; an address that does not begin with https://;
a text above MAX_TEXT_BYTES or an empty one; a name that exists (nothing is overwritten); a --page-sha256 that differs from the text's.
A kept file is set read-only. The list is only ever added to.
Bounds: one text is in memory at a time, at most MAX_TEXT_BYTES; the list is read whole and refused above MAX_LIST_ROWS rows.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import re
import sys
import time
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
FOLDER = "Pages kept as extracted text"
LIST_NAME = "List of pages kept.tsv"
LIST_COLUMNS = ["file", "source", "title", "address", "kept_on", "bytes_of_the_file", "sha256_of_the_file", "bytes_of_the_text", "sha256_of_the_text", "whole_or_excerpt", "how_the_text_was_taken_out", "read_by"]
MARKER = "----- the text of the page begins below this line -----"
MAX_TEXT_BYTES = 2_000_000
MAX_LIST_ROWS = 10_000
MAX_NAME_CHARACTERS = 150
TAG = re.compile(r"<\s*/?\s*[A-Za-z!?][^<>]*>")
CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")
BAD_IN_A_NAME = re.compile(r"[/\\\x00-\x1f\x7f]")


def sha256_of(text: str) -> str:
    """The SHA-256 of a text as UTF-8, in hexadecimal. Pure."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def problems_of_the_text(text: str) -> list[str]:
    """Why a text is not kept; an empty list for a text that may be kept. Pure."""
    problems = []
    if not text.strip():
        problems.append("the text is empty")
    if len(text.encode("utf-8")) > MAX_TEXT_BYTES:
        problems.append(f"the text is larger than {MAX_TEXT_BYTES} bytes")
    found = TAG.search(text)
    if found:
        problems.append(f"the text holds a mark-up tag ({found.group(0)[:40]!r}); a kept text has none")
    found = CONTROL.search(text)
    if found:
        problems.append(f"the text holds a control character (code {ord(found.group(0))}) other than tab and line end")
    return problems


def problems_of_the_names(source: str, title: str, address: str, read_by: str, how: str, part: str) -> list[str]:
    """Why the descriptions of a page are not accepted; an empty list if they are. Pure. part: "whole", or what an excerpt holds."""
    problems = []
    for label, value in (("source", source), ("title", title)):
        if not value.strip() or BAD_IN_A_NAME.search(value) or value.strip() != value or value in (".", "..") or len(value) > MAX_NAME_CHARACTERS:
            problems.append(f"the {label} must be a name of 1 to {MAX_NAME_CHARACTERS} characters without a slash, a control character or a space at either end")
    if not re.fullmatch(r"https://[^\s<>\"']+", address):
        problems.append("the address must begin with https:// and hold no space, quotation mark or angle bracket")
    for label, value in (("--who", read_by), ("--how", how), ("what was kept", part)):
        if not value.strip() or "\n" in value or "\t" in value or CONTROL.search(value):
            problems.append(f"{label} must be one line of text")
    return problems


def head_of(source: str, title: str, address: str, kept_on: str, read_by: str, how: str, part: str, text: str, page_sha256: str) -> str:
    """The lines at the head of a kept file, down to the marker line. Pure."""
    lines = ["PAGE KEPT AS EXTRACTED TEXT. This file is not the page as its source served it: it holds text that was taken out of the page in a browser.",
             f"source | {source}",
             f"title | {title}",
             f"address | {address}",
             f"kept on | {kept_on} (read from the clock of this computer by the program that wrote this file; the page was read shortly before)",
             f"read by | {read_by}",
             f"how the text was taken out | {how}",
             f"whole or excerpt | {part}",
             f"bytes of the text below the marker line | {len(text.encode('utf-8'))}",
             f"SHA-256 of the text below the marker line | {sha256_of(text)}",
             "SHA-256 of the same text, computed inside the page before it was copied out | " + (f"{page_sha256} (equal)" if page_sha256 else "not given"),
             "written by | General tools/keep_page_text.py",
             MARKER]
    return "\n".join(lines) + "\n"


def text_of_a_kept_file(content: str) -> str | None:
    """The text below the marker line of a kept file, or None if the file has no marker line. Pure."""
    head, found, text = content.partition(MARKER + "\n")
    return text if found else None


def read_list(root: Path) -> list[dict]:
    """The rows of the list of kept pages under root; an empty list if there is none."""
    path = root / FOLDER / LIST_NAME
    if not path.exists():
        return []
    with open(path, encoding="utf-8", newline="") as handle:
        rows = []
        for row in csv.DictReader(handle, delimiter="\t"):
            rows.append(row)
            if len(rows) > MAX_LIST_ROWS:
                raise ValueError("the list has more rows than MAX_LIST_ROWS")
    return rows


def keep(root: Path, source: str, title: str, address: str, text: str, read_by: str, how: str, part: str, page_sha256: str, now: time.struct_time) -> dict:
    """Write one kept file and add its row to the list; return the row. Raises ValueError with the reasons if the text or its descriptions are refused, FileExistsError if the name exists.

    root: the variant's folder. part: "whole" or "excerpt: ...". now: the time read from the clock by the caller at the moment of writing."""
    problems = problems_of_the_names(source, title, address, read_by, how, part) + problems_of_the_text(text)
    page_sha256 = page_sha256.strip().lower()
    if page_sha256 and not re.fullmatch(r"[0-9a-f]{64}", page_sha256):
        problems.append("--page-sha256 must be 64 hexadecimal digits")
    elif page_sha256 and page_sha256 != sha256_of(text):
        problems.append(f"the SHA-256 computed inside the page ({page_sha256[:16]}...) differs from that of the text handed over ({sha256_of(text)[:16]}...): the text was changed while it was copied")
    if problems:
        raise ValueError("; ".join(problems))
    folder = root / FOLDER / source
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{title} (kept on {time.strftime('%Y-%m-%d at %H.%M', now)}).txt"
    content = head_of(source, title, address, time.strftime("%Y-%m-%d at %H:%M", now), read_by, how, part, text, page_sha256) + text
    with open(path, "x", encoding="utf-8", newline="") as handle:   # "x": an existing file is never overwritten
        handle.write(content)
    path.chmod(0o444)
    data = content.encode("utf-8")
    row = dict(zip(LIST_COLUMNS, [str(path.relative_to(root)), source, title, address, time.strftime("%Y-%m-%d %H:%M", now), str(len(data)), hashlib.sha256(data).hexdigest(),
                                  str(len(text.encode("utf-8"))), sha256_of(text), part, how, read_by]))
    list_path = root / FOLDER / LIST_NAME
    is_new = not list_path.exists()
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=LIST_COLUMNS, delimiter="\t", lineterminator="\n")
    if is_new:
        writer.writeheader()
    writer.writerow(row)
    with open(list_path, "a", encoding="utf-8", newline="") as handle:   # "a": the list is only ever added to
        handle.write(buffer.getvalue())
    return row


def verify(root: Path) -> list[str]:
    """Warnings for the listed files: a missing file, another size or hash than listed, or a text below the marker line with another hash than listed. An empty list if every file is as listed."""
    warnings = []
    for row in read_list(root):
        path = root / row["file"]
        if not path.is_file():
            warnings.append(f"missing | {row['file']}")
            continue
        if path.stat().st_size > 2 * MAX_TEXT_BYTES:
            warnings.append(f"larger than twice MAX_TEXT_BYTES, not read | {row['file']}")
            continue
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != row["sha256_of_the_file"] or str(len(data)) != row["bytes_of_the_file"]:
            warnings.append(f"the file differs from the list (size or SHA-256) | {row['file']}")
        text = text_of_a_kept_file(data.decode("utf-8", errors="replace"))
        if text is None or sha256_of(text) != row["sha256_of_the_text"]:
            warnings.append(f"the text below the marker line differs from the list | {row['file']}")
    return warnings


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Keep the text of a web page that was read in a browser, with address, time and hashes. Sends no request.")
    commands = parser.add_subparsers(dest="command", required=True)
    keeping = commands.add_parser("keep", help="write one page's text and add it to the list")
    keeping.add_argument("--source", required=True, help="the name of the source; it becomes the folder")
    keeping.add_argument("--title", required=True, help="what the page is; it becomes the file name")
    keeping.add_argument("--address", required=True, help="the address of the page, beginning with https://")
    keeping.add_argument("--text-file", required=True, help="a file with the text that was taken out of the page")
    keeping.add_argument("--who", required=True, help="who read the page and with what, in one line")
    keeping.add_argument("--how", required=True, help="how the text was taken out of the page, in one line")
    part = keeping.add_mutually_exclusive_group(required=True)
    part.add_argument("--whole", action="store_true", help="the text is the whole text of the page")
    part.add_argument("--excerpt-of", default="", help="the text is a part of the page: say which")
    keeping.add_argument("--page-sha256", default="", help="the SHA-256 computed inside the page for the same text; must equal that of the text handed over")
    commands.add_parser("verify", help="hash every listed file again; warns, stops nothing")
    commands.add_parser("list", help="print the list")
    options = parser.parse_args(arguments)
    if options.command == "keep":
        source = Path(options.text_file)
        if source.stat().st_size > MAX_TEXT_BYTES:
            print(f"refused | the text file is larger than {MAX_TEXT_BYTES} bytes")
            return 2
        with open(source, encoding="utf-8", newline="") as handle:
            text = handle.read()
        try:
            row = keep(PROJECT, options.source, options.title, options.address, text, options.who, options.how, "whole" if options.whole else f"excerpt: {options.excerpt_of}", options.page_sha256, time.localtime())
        except ValueError as error:
            print(f"refused | {error}")
            return 2
        except FileExistsError as error:
            print(f"refused | a file of this name exists; nothing is overwritten | {error.filename}")
            return 2
        print(f"kept | {row['file']} | kept on {row['kept_on']} | bytes of the file {row['bytes_of_the_file']} | sha256 of the file {row['sha256_of_the_file']} | bytes of the text {row['bytes_of_the_text']} | sha256 of the text {row['sha256_of_the_text']}")
        return 0
    if options.command == "verify":
        rows, warnings = read_list(PROJECT), verify(PROJECT)
        for warning in warnings:
            print(f"warning | {warning}")
        print(f"listed files | {len(rows)} | warnings | {len(warnings)}")
        return 0
    for row in read_list(PROJECT):
        print(" | ".join(row[column] for column in ("kept_on", "source", "title", "address", "bytes_of_the_file", "sha256_of_the_file", "whole_or_excerpt")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
