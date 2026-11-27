#!/usr/bin/env python3
"""Read one report of each named company and look in its text for total assets, equity and cash from operations.
Written by the AI (Claude Fable 5.2) on 2026-11-25 on the student's order "Read them first" (decision record, entry 233).

Input:  the table written by `search_filing_text_for_profit.py pick` (cik, group, name, rank, form, date_filed, file). One
        report per company is read: its latest annual report (10-K, 20-F, 40-F) and, if it has none, its latest 10-Q.
Output: one row per company, appended, never replaced: cik, name, lacks (from the group column), form, date_filed, address,
        bytes, text_documents, and for each of the three items the number of rows found and the first three rows; and four
        marks: words "statement(s) of cash flows", words of the liquidation basis, words "modified cash basis" or "cash basis",
        and the number of different registrant names on the cover ("Exact name of registrant" rows are not counted; the mark
        is the count of "Commission File Number" occurrences, a sign of a combined report of several companies).
A row counts for an item when it is under 400 characters, begins with a name of the item (the patterns below) and holds a
number after the name. Each report is fetched through the download gate, at least three seconds apart, and deleted through
it after reading. Memory: one report at a time, at most the search tool's limit of bytes.
Run: python -I -B read_reports_for_items.py --picks <table> --out <table> --contact-file <file>
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent.parent / "General tools"
OWNERS = r"(?:stockholders|shareholders|shareowners|share\s+holders|members|partners|owners|unitholders|unit\s+holders|common\s+stockholders|common\s+shareholders|shareholder|stockholder|member|parent)"
PATTERNS = {
    "total_assets": re.compile(r"^\W{0,6}total\s+assets\b", re.I),
    "equity": re.compile(r"^\W{0,6}(?:total\s+)?(?:" + OWNERS + r"\W{0,3}s?\W{0,2}\s*(?:equity|deficit|capital|deficiency|investment|\(deficit\)|\(deficiency\))"
                         r"|(?:equity|deficit|net\s+assets|trust\s+corpus|capital\s+and\s+reserves|net\s+liabilities)\b|equity\s+attributable)", re.I),
    "cash_from_operations": re.compile(r"^\W{0,6}(?:net\s+)?(?:cash|increase|decrease|\(decrease\)|\(increase\))[^0-9]{0,90}operati(?:ng|ons)", re.I),
}
# Added at 23:10 for the student's order of 23:02 (entry 234): a second set of patterns, chosen with --items capex, for
# cash paid for physical long-lived assets and for such assets on the balance sheet.
CAPEX_PATTERNS = {
    "capital_expenditure": re.compile(r"^\W{0,6}(?:(?:purchases?|acquisitions?|additions?|payments?|expenditures?|investments?|cash\s+paid|capital\s+expenditures?)\s*(?:of|to|for|in|on)?[^0-9]{0,80}"
                                      r"(?:property|equipment|plant|fixed\s+assets|premises|capital\s+assets|oil\s+and\s+gas|mineral|real\s+estate|buildings?|vessels?|aircraft|vehicles?|construction|leasehold|furniture|land\b)"
                                      r"|capital\s+expenditures?\b)", re.I),
    "physical_assets": re.compile(r"^\W{0,6}(?:total\s+)?(?:net\s+)?(?:property|premises|plant\b|equipment|fixed\s+assets|land\b|buildings?|furniture|leasehold\s+improvements|oil\s+and\s+gas\s+propert|mineral\s+propert|real\s+estate|vessels|vehicles|machinery|computer\s+equipment)(?!.{0,120}(?:useful|years|straight))", re.I),
    "depreciation": re.compile(r"^\W{0,6}(?:depreciation|depletion)", re.I),
}
NUMBER = re.compile(r"\d")


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def search(tool, text: str) -> dict:
    """Pure: counts, first rows and marks for one submission's text."""
    found = {name: 0 for name in PATTERNS}
    kept: dict[str, list[str]] = {name: [] for name in PATTERNS}
    documents = 0
    for part in text.split("<DOCUMENT>")[1:]:
        match = re.search(r"<TYPE>([^\n]+)", part[:600])
        kind = match.group(1).strip() if match else ""
        if kind in tool.SKIPPED_TYPES or kind.startswith("EX-101") or "\nbegin 644" in part[:3000]:
            continue
        documents += 1
        for row in tool.rows_of(part):
            if len(row) >= 400:
                continue
            for name, pattern in PATTERNS.items():
                match = pattern.match(row)
                if match and NUMBER.search(row[match.end():]):
                    found[name] += 1
                    if len(kept[name]) < 3:
                        kept[name].append(f"[{kind}] {row[:160]}")
    low = text[:20_000_000].lower()
    return {"text_documents": documents, "found": found, "kept": kept,
            "words_cash_flow_statement": bool(re.search(r"statements?\s+of\s+cash\s+flows?|cash\s+flows?\s+statements?", low)),
            "words_liquidation_basis": bool(re.search(r"liquidation\s+basis|net\s+assets\s+in\s+liquidation", low)),
            "words_cash_basis": bool(re.search(r"modified\s+cash\s+basis|cash\s+basis\s+of\s+accounting", low)),
            "commission_file_numbers": len(set(re.findall(r"\b\d{1,3}-\d{4,6}\b", " ".join(re.findall(r"commission\s+file\s+numbers?[^a-z]{0,200}", low[:60_000])))))}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--picks", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--contact-file", required=True)
    parser.add_argument("--seconds", type=float, default=3.0)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--items", choices=("three", "capex"), default="three", help="three = total assets, equity, cash from operations; capex = capital expenditure, physical assets, depreciation")
    arguments = parser.parse_args()
    if arguments.items == "capex":
        PATTERNS.clear()
        PATTERNS.update(CAPEX_PATTERNS)
    tool = load("search_filing_text_for_profit")
    contact = Path(arguments.contact_file).read_text(encoding="utf-8").strip().split(" ", 1)[1]
    by_company: dict[str, list[dict]] = {}
    with open(arguments.picks, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            by_company.setdefault(row["cik"], []).append(row)
    out = Path(arguments.out)
    done: set[str] = set()
    if out.exists():
        with open(out, newline="", encoding="utf-8") as handle:
            done = {row["cik"] for row in csv.DictReader(handle, delimiter="\t")}
    wanted = [cik for cik in by_company if cik not in done]
    if arguments.limit:
        wanted = wanted[:arguments.limit]
    is_new = not out.exists()
    names = list(PATTERNS)
    with open(out, "a", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        if is_new:
            writer.writerow(["cik", "name", "lacks", "form", "date_filed", "address", "bytes", "text_documents"] + [f"{name}_rows" for name in names] + [f"{name}_first_rows" for name in names]
                            + ["words_cash_flow_statement", "words_liquidation_basis", "words_cash_basis", "commission_file_numbers", "outcome"])
        for cik in wanted:
            started = time.monotonic()
            reports = by_company[cik]
            annual = sorted((row for row in reports if row["form"] != "10-Q"), key=lambda row: row["date_filed"])
            pick = annual[-1] if annual else sorted(reports, key=lambda row: row["date_filed"])[-1]
            accession = pick["file"].rsplit("/", 1)[-1].removesuffix(".txt")
            address = "https://www.sec.gov/Archives/" + pick["file"]
            waiting_before = set(tool.WAITING.iterdir()) if tool.WAITING.is_dir() else set()
            answer = tool.gate(["fetch", "--url", address, "--source", tool.SOURCE_FOLDER, "--name", f"essential items {cik} {accession}.txt", "--terms", "SEC: public data; fair-access rule read (S005)",
                                "--who", "AI (Claude), read_reports_for_items.py", "--max-bytes", str(tool.MAX_FILE_BYTES), "--contact", contact])
            head = [cik, pick["name"], pick["group"], pick["form"], pick["date_filed"], address]
            saved = answer.split(" | ")[1] if answer.startswith("accepted") and " | " in answer else ""
            path = tool.DOWNLOADS / saved if saved else None
            if path is None or not path.is_file():
                writer.writerow(head + [""] * (2 + 2 * len(names) + 4) + ["not fetched: " + answer[:150].replace(contact, "(contact)")])
                # Added at 23:35: a fetch stopped at the limit of bytes leaves its part in the waiting folder; it is no report.
                # It is deleted here and written into the list beside this script (the student's permission of entry 189).
                for folder in set(tool.WAITING.iterdir()) - waiting_before if tool.WAITING.is_dir() else ():
                    for partial in folder.iterdir():
                        if partial.is_file():
                            with open(HERE / "partial files deleted.tsv", "a", newline="", encoding="utf-8") as partial_handle:
                                csv.writer(partial_handle, delimiter="\t", lineterminator="\n").writerow([str(partial.relative_to(tool.DOWNLOADS)), partial.stat().st_size, time.strftime("%Y-%m-%d %H:%M:%S")])
                            partial.unlink()
            else:
                size = path.stat().st_size
                with open(path, encoding="latin-1") as source:
                    result = search(tool, source.read(tool.MAX_FILE_BYTES))
                writer.writerow(head + [size, result["text_documents"]] + [result["found"][name] for name in names] + [" || ".join(result["kept"][name]) for name in names]
                                + [result["words_cash_flow_statement"], result["words_liquidation_basis"], result["words_cash_basis"], result["commission_file_numbers"], "read"])
                tool.gate(["retire", "--reason", "read by read_reports_for_items.py on the student's order of entry 233; the student permitted fetching and deleting such files (entry 189); its address stays in the manifest and in the output table",
                           "--yes-delete", saved])
            handle.flush()
            wait = arguments.seconds - (time.monotonic() - started)
            if wait > 0:
                time.sleep(wait)
    print(f"companies asked for | {len(wanted)} | skipped, already in the output | {len(done)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
