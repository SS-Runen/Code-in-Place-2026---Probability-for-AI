#!/usr/bin/env python3
"""Search the text of companies' reports for the bottom line of the income statement, one company at a time.

Written by the AI (Claude Fable 5.2) on 2026-11-25, on the student's order of 19:52 (decision record, entry 189):
before a company is removed for want of a profit, its documents are searched thoroughly, by script and by reading.
This script is the script part for companies that have no tagged facts, or tagged facts without a profit.

Commands
  pick    Read a table of companies (columns "cik" and "group", tab-separated) and the SEC's quarterly indexes on disk,
          and write a table of reports to read: for each company up to four reports in an order of preference
          (column "rank"): 1 the latest annual report (form 10-K, 20-F or 40-F) filed before 2019; 2 the latest annual
          report of all; 3 the earliest annual report; 4 the latest quarterly report (10-Q). Reports filed before 2019
          come first because later submissions carry their tagged data inside the text and can exceed the size limit.
  run     For each company of that table, report by report in the order of preference until a bottom line is found:
          fetch the complete submission through the download gate (which screens it, hashes it and writes its address
          into the download manifest), search its text, and, only if --delete-after-reading is passed, delete the
          fetched file through the gate's own "retire" command (which writes the file into "Data downloads/Deleted
          files.tsv"); with the same flag a partial file that the gate left in its waiting folder, because the
          submission was larger than the limit, is deleted too and listed in "partial files deleted.tsv" beside the
          results. One row per company is added to the results table. A company that already has a row is skipped,
          so that a stopped run can go on; no row is ever replaced.
  search  Search files that are on disk already and print what is found (used for the trial of 27 reports).

What the search looks for. Each text document of the submission (not pictures, archives or tagged-data files) is cut
into rows: a table row is one row, other text is cut at line and paragraph ends. A row counts as a bottom line when
it begins with one of the usual names of profit after all deductions ("net income", "net loss", "net earnings",
"net profit", their combinations, "profit/loss for the year/period", "net increase/decrease in net assets resulting
from operations", "income/loss attributable to", "distributable income"), holds at least one number after the name,
and does not hold the words "per share". The search does not decide which number belongs to which year, nor the unit
(thousands, millions): it shows that a profit is disclosed in the text and keeps the first rows found for reading.

The contact text that the SEC asks of automated clients is read from a file given by --contact-file at run time and
passed to the gate; it is not written into any output of this script.

Run:  python -I -B search_filing_text_for_profit.py pick|run|search ...   (see --help of each command)
Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import glob
import gzip
import html
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Iterator

PROJECT = Path(__file__).resolve().parent.parent
DOWNLOADS = PROJECT / "Data downloads"
GATE = PROJECT / "General tools" / "download_gate.py"
SOURCE_FOLDER = "SEC filings"
MAX_FILE_BYTES = 80_000_000
MAX_KEPT_ROWS = 4
RESULT_COLUMNS = ["cik", "group", "name", "reports_tried", "form", "date_filed", "address", "bytes", "text_documents", "words_statement_of_operations_or_income",
                  "rows_with_bottom_line", "first_rows_found", "outcome", "addresses_of_reports_tried_before"]
WAITING = DOWNLOADS / "_incoming"
MINIMUM_SECONDS_BETWEEN_FETCHES = 1.1  # the gate names its waiting folder by the second; two fetches within one second make the second one fail
LABEL = re.compile(r"^\W{0,6}(?:consolidated\s+)?(?:net\s+\(?(?:income|loss|earnings|profit)\)?(?:\s*(?:/|and|or)?\s*\(?(?:income|loss|earnings|profit)\)?)?"
                   r"|(?:profit|loss|\(loss\)|income)(?:\s*/?\s*\(?(?:profit|loss)\)?)?\s+for\s+the\s+(?:year|period)"
                   r"|net\s+(?:increase|decrease)\s*(?:\(decrease\))?\s+in\s+net\s+assets\s+(?:resulting\s+)?from\s+operations"
                   r"|distributable\s+income|(?:income|loss)\s+\(?(?:loss|income)?\)?\s*attributable\s+to)", re.I)
NUMBER = re.compile(r"\(?\$?\s?\d[\d,]*(?:\.\d+)?\)?")
STATEMENT_WORDS = re.compile(r"statements? of (operations|income|earnings|comprehensive income|profit or loss)|income statements?", re.I)
SKIPPED_TYPES = ("GRAPHIC", "ZIP", "EXCEL", "PDF", "XML", "JSON")


def clean(piece: str) -> str:
    piece = re.sub(r"(?s)<[^>]{0,2000}>", " ", piece)
    return re.sub(r"\s+", " ", html.unescape(piece).replace("\xa0", " ")).strip()


def rows_of(document: str) -> Iterator[str]:
    """Cut one text document into rows: a table row is one row; other text is cut at line and paragraph ends."""
    document = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", document)
    for piece in re.split(r"(?is)(<tr\b.*?</tr>)", document):
        if piece[:3].lower() == "<tr":
            line = clean(piece)
            if line:
                yield line
        else:
            piece = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</table>", "\n", piece)
            for line in piece.split("\n"):
                line = clean(line)
                if line:
                    yield line


def search_submission(text: str) -> dict:
    """Return counts and the first rows found for the text of one complete submission. Pure: reads only its argument."""
    kept: list[str] = []
    found = 0
    documents = 0
    has_statement_words = False
    for part in text.split("<DOCUMENT>")[1:]:
        match = re.search(r"<TYPE>([^\n]+)", part[:600])
        kind = match.group(1).strip() if match else ""
        if kind in SKIPPED_TYPES or kind.startswith("EX-101") or "\nbegin 644" in part[:3000]:
            continue
        documents += 1
        for row in rows_of(part):
            if not has_statement_words and STATEMENT_WORDS.search(row):
                has_statement_words = True
            if len(row) < 400 and LABEL.match(row) and "per share" not in row.lower():
                rest = LABEL.sub("", row, count=1)
                if any(re.search(r"\d", number) for number in NUMBER.findall(rest)):
                    found += 1
                    if len(kept) < MAX_KEPT_ROWS:
                        kept.append(f"[{kind}] {row[:200]}")
    return {"text_documents": documents, "words_statement_of_operations_or_income": has_statement_words, "rows_with_bottom_line": found, "first_rows_found": " || ".join(kept)}


def command_pick(arguments: argparse.Namespace) -> int:
    target = Path(arguments.out)
    if target.exists():
        print(f"refused | {target} exists; this command replaces nothing")
        return 2
    wanted: dict[int, tuple[str, str]] = {}
    with open(arguments.companies, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            wanted[int(row["cik"])] = (row["group"], row.get("name", ""))
    reports: dict[int, list[tuple[str, str, str]]] = {cik: [] for cik in wanted}
    for path in sorted(glob.glob(str(DOWNLOADS / "SEC full index" / "*form.gz"))):
        with gzip.open(path, "rt", encoding="latin-1") as handle:
            for number, line in enumerate(handle):
                if number < 10:
                    continue
                form = line[:12].strip()
                if form not in ("10-K", "20-F", "40-F", "10-Q"):
                    continue
                parts = line.split()
                if len(parts) < 5 or not parts[-3].isdigit() or int(parts[-3]) not in wanted:
                    continue
                reports[int(parts[-3])].append((parts[-2], form, parts[-1]))
    with_report = 0
    with open(target, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["cik", "group", "name", "rank", "form", "date_filed", "file"])
        for cik in sorted(wanted):
            annual = sorted(report for report in reports[cik] if report[1] != "10-Q")
            quarterly = sorted(report for report in reports[cik] if report[1] == "10-Q")
            before_2019 = [report for report in annual if report[0] < "2019-01-01"]
            chosen: list[tuple[str, str, str]] = []
            for candidate in (before_2019[-1:] + annual[-1:] + annual[:1] + quarterly[-1:]):
                if candidate not in chosen:
                    chosen.append(candidate)
            with_report += bool(chosen)
            for rank, (date, form, file) in enumerate(chosen, start=1):
                writer.writerow([cik, wanted[cik][0], wanted[cik][1], rank, form, date, file])
    print(f"written | {target} | companies asked {len(wanted)} | with a report in the indexes {with_report}")
    return 0


def gate(arguments: list[str]) -> str:
    done = subprocess.run([sys.executable, "-I", "-B", str(GATE)] + arguments, capture_output=True, text=True, timeout=600)
    lines = (done.stdout + done.stderr).strip().splitlines()
    return lines[-1] if lines else ""


def command_run(arguments: argparse.Namespace) -> int:
    results = Path(arguments.results)
    done: set[str] = set()
    if results.exists():
        with open(results, newline="", encoding="utf-8") as handle:
            done = {row["cik"] for row in csv.DictReader(handle, delimiter="\t")}
    contact = Path(arguments.contact_file).read_text(encoding="utf-8").strip().split(" ", 1)[1]
    by_company: dict[str, list[dict]] = {}
    with open(arguments.picks, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["cik"] not in done:
                by_company.setdefault(row["cik"], []).append(row)
    companies = list(by_company)
    if arguments.limit:
        companies = companies[:arguments.limit]
    is_new = not results.exists()
    counts = {"found": 0, "not found": 0, "no report could be read": 0}
    partial_list = results.parent / "partial files deleted.tsv"
    with open(results, "a", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        if is_new:
            writer.writerow(RESULT_COLUMNS)
        for cik in companies:
            tried: list[str] = []
            last: list = []
            read_any = False
            for pick in sorted(by_company[cik], key=lambda row: int(row["rank"])):
                started = time.monotonic()
                accession = pick["file"].rsplit("/", 1)[-1].removesuffix(".txt")
                name = f"profit search {cik} {pick['form']} filed {pick['date_filed']} ({accession}).txt"
                address = "https://www.sec.gov/Archives/" + pick["file"]
                waiting_before = set(WAITING.iterdir()) if WAITING.is_dir() else set()
                answer = gate(["fetch", "--url", address, "--source", SOURCE_FOLDER, "--name", name, "--terms", "SEC: public data; fair-access rule read (S005)",
                               "--who", "AI (Claude), search_filing_text_for_profit.py", "--max-bytes", str(MAX_FILE_BYTES), "--contact", contact])
                path = DOWNLOADS / SOURCE_FOLDER / name
                if not answer.startswith("accepted") or not path.is_file():
                    last = [pick["form"], pick["date_filed"], address, "", "", "", "", "", "not fetched: " + answer[:150].replace(contact, "(contact)")]
                    if arguments.delete_after_reading and WAITING.is_dir():
                        for folder in set(WAITING.iterdir()) - waiting_before:
                            for partial in folder.iterdir():
                                if partial.is_file():
                                    with open(partial_list, "a", encoding="utf-8", newline="") as partial_handle:
                                        csv.writer(partial_handle, delimiter="\t", lineterminator="\n").writerow([str(partial.relative_to(DOWNLOADS)), partial.stat().st_size, address, time.strftime("%Y-%m-%d %H:%M:%S")])
                                    partial.unlink()
                else:
                    read_any = True
                    size = path.stat().st_size
                    with open(path, encoding="latin-1") as source:
                        found = search_submission(source.read(MAX_FILE_BYTES))
                    outcome = "bottom line found in the text" if found["rows_with_bottom_line"] else "no bottom line found in the text"
                    last = [pick["form"], pick["date_filed"], address, size, found["text_documents"], found["words_statement_of_operations_or_income"],
                            found["rows_with_bottom_line"], found["first_rows_found"], outcome]
                    if arguments.delete_after_reading:
                        gate(["retire", "--reason", "read by search_filing_text_for_profit.py for the profit search ordered at 19:52 (entry 189); the student permitted fetching and deleting such files; its address stays in the manifest and in the results table",
                              "--yes-delete", f"{SOURCE_FOLDER}/{name}"])
                wait = max(arguments.seconds_per_request, MINIMUM_SECONDS_BETWEEN_FETCHES) - (time.monotonic() - started)
                if wait > 0:
                    time.sleep(wait)
                if last[-1] == "bottom line found in the text":
                    break
                tried.append(f"{address} [{'not fetched' if last[-1].startswith('not fetched') else 'no bottom line'}]")
            first = by_company[cik][0]
            is_found = bool(last) and last[-1] == "bottom line found in the text"
            counts["found" if is_found else ("not found" if read_any else "no report could be read")] += 1
            if not is_found and tried:
                tried = tried[:-1]
            writer.writerow([cik, first["group"], first["name"], len(tried) + 1] + last + [" ".join(tried)])
            handle.flush()
    print(f"companies with a bottom line found | {counts['found']} | none found in the reports read | {counts['not found']} | no report could be read | {counts['no report could be read']} | skipped, already in the results | {len(done)}")
    return 0


def command_search(arguments: argparse.Namespace) -> int:
    for path in sorted(arguments.files):
        if Path(path).stat().st_size > MAX_FILE_BYTES:
            print(f"file | {Path(path).name} | larger than the limit")
            continue
        with open(path, encoding="latin-1") as source:
            found = search_submission(source.read(MAX_FILE_BYTES))
        print(f"file | {Path(path).name} | text documents {found['text_documents']} | statement words {found['words_statement_of_operations_or_income']} | rows with a bottom line {found['rows_with_bottom_line']} | {found['first_rows_found'][:300]}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    pick = commands.add_parser("pick")
    pick.add_argument("--companies", required=True, help="table with the columns cik, group and name")
    pick.add_argument("--out", required=True)
    run = commands.add_parser("run")
    run.add_argument("--picks", required=True)
    run.add_argument("--results", required=True, help="results table; rows are only ever added")
    run.add_argument("--contact-file", required=True, help="file whose one line is 'User-Agent: <contact text>'; given by the student for the SEC")
    run.add_argument("--delete-after-reading", action="store_true", help="delete each fetched file after its text was searched; only the person running the script decides this")
    run.add_argument("--seconds-per-request", type=float, default=1.0)
    run.add_argument("--limit", type=int, default=0)
    search = commands.add_parser("search")
    search.add_argument("files", nargs="+")
    arguments = parser.parse_args()
    return {"pick": command_pick, "run": command_run, "search": command_search}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main())
