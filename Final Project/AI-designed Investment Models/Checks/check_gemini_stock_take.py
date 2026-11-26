#!/usr/bin/env python3
"""Numeric checks of the document "Gemini report stock-take.md".

Written by the AI (Claude Fable 5.2) on 2026-11-25.

In the document a checked number is followed by an id in square brackets, for example "66 [G3]". This script
reads each such number out of the document, computes the same quantity again from the PDF and from its text
copy, and prints both. The counting is written here on its own; it imports nothing from the script that made
the list of references.

With --planted-errors the script also proves that each check can fail: it changes each tagged number of the
document by one, in memory only, and reports whether the check then fails. No file is changed.

Run:  python -I -B check_gemini_stock_take.py [--planted-errors]
Output: id | what | in the document | computed | pass or FAIL. Exit code 1 if a check fails.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

VARIANT_FOLDER = Path(__file__).resolve().parent.parent
DOCUMENT = VARIANT_FOLDER / "Gemini report stock-take.md"
PDF = VARIANT_FOLDER / "Gemini Deep Research Report.pdf"
TEXT_COPY = VARIANT_FOLDER / "Source search" / "texts" / "Gemini Deep Research Report (text copy).txt"
MAX_BYTES = 20 * 1024**2
WHAT = {
    "G1": "pages of the PDF",
    "G2": "bytes of the PDF",
    "G3": "numbered references under 'Works cited'",
    "G4": "different addresses among the references",
    "G5": "printed addresses that are also stored link targets",
    "G6": "link targets stored in the PDF",
    "G7": "different sites among the addresses",
    "G8": "titles printed more than once",
    "G9": "series codes listed in section 5 that stand in the report",
    "G10": "rows of the table of data sources",
}


def tagged_numbers(document: str) -> dict[str, int]:
    """Return {id: number} for every number that stands right before an id in square brackets."""
    return {tag: int(number.replace(",", "")) for number, tag in re.findall(r"([0-9][0-9,]*) \[(G\d+)\]", document)}


def reference_entries(text: str) -> list[tuple[str, str]]:
    """Return (title, address) of each numbered entry after 'Works cited', numbers taken in sequence."""
    lines = text.split("Works cited", 1)[1].replace("\f", "\n").splitlines() if "Works cited" in text else []
    joined: list[str] = []
    expected = 1
    for line in lines:
        start = re.match(r"^\s*(\d+)\.[​\s]+(.*)$", line)
        if start and int(start.group(1)) == expected:
            joined.append(start.group(2).strip())
            expected += 1
        elif line.strip() and joined:
            joined[-1] += " " + line.strip()
    entries = []
    for raw in joined:
        position = raw.find("http")
        entries.append((raw[:position].rstrip(" ,") if position >= 0 else raw, re.sub(r"\s+", "", raw[position:]) if position >= 0 else ""))
    return entries


def computed_values(document: str) -> dict[str, int]:
    text = TEXT_COPY.read_bytes()[:MAX_BYTES].decode("utf-8", errors="replace")
    pages = int(re.search(rb"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(PDF)], capture_output=True, timeout=60).stdout).group(1))
    stored = [target.replace("&amp;", "&") for target in re.findall(r'href="([^"]+)"', subprocess.run(["pdftohtml", "-xml", "-i", "-stdout", "-q", str(PDF)], capture_output=True, timeout=120).stdout[:MAX_BYTES].decode("utf-8", errors="replace"))]
    entries = reference_entries(text)
    addresses = [address for _, address in entries if address]
    title_groups: dict[str, int] = {}
    for title, _ in entries:
        key = re.sub(r"[^a-z0-9]+", " ", title.lower().split(" - ")[0]).strip()
        title_groups[key] = title_groups.get(key, 0) + 1
    code_section = document.split("## 5. Series codes", 1)[1].split("## 6.", 1)[0] if "## 5. Series codes" in document else ""
    listed_codes = re.findall(r"`([A-Z][A-Z0-9]{4,})`", code_section.split(". The report does not say", 1)[0])
    body = text.split("Works cited", 1)[0]
    source_table = document.split("## 3. Data sources that the report names", 1)[1].split("**One difference", 1)[0] if "## 3. Data sources that the report names" in document else ""
    return {
        "G1": pages,
        "G2": PDF.stat().st_size,
        "G3": len(entries),
        "G4": len(set(addresses)),
        "G5": sum(1 for address in addresses if address in set(stored)),
        "G6": len(stored),
        "G7": len({urllib.parse.urlsplit(address).hostname for address in addresses}),
        "G8": sum(1 for count in title_groups.values() if count > 1),
        "G9": sum(1 for code in dict.fromkeys(listed_codes) if re.search(r"\b" + re.escape(code) + r"\b", body)),
        "G10": len(re.findall(r"^\| \d+ \|", source_table, flags=re.MULTILINE)),
    }


def compare(document: str, computed: dict[str, int]) -> dict[str, tuple[int | None, int, bool]]:
    in_document = tagged_numbers(document)
    return {tag: (in_document.get(tag), value, in_document.get(tag) == value) for tag, value in computed.items()}


def main() -> int:
    parser = argparse.ArgumentParser(description="Numeric checks of the Gemini report stock-take.")
    parser.add_argument("--planted-errors", action="store_true", help="also show that each check fails when its number in the document is changed by one (in memory only)")
    arguments = parser.parse_args()
    document = DOCUMENT.read_text(encoding="utf-8")
    computed = computed_values(document)
    results = compare(document, computed)
    failures = 0
    for tag, (written, value, same) in results.items():
        failures += 0 if same else 1
        print(f"{tag} | {WHAT[tag]} | in the document {written} | computed {value} | {'pass' if same else 'FAIL'}")
    print(f"checks | {len(results)} | failures | {failures}")
    if arguments.planted_errors:
        detected = 0
        for tag, (written, _, _) in results.items():
            if written is None:
                print(f"planted | {tag} | no number in the document to change | not detected")
                continue
            shown = f"{written:,}" if f"{written:,} [{tag}]" in document else str(written)
            changed = document.replace(f"{shown} [{tag}]", f"{written + 1} [{tag}]")
            still_same = compare(changed, computed_values(changed))[tag][2]
            detected += 0 if still_same else 1
            print(f"planted | {tag} | number changed from {written} to {written + 1} in memory | {'detected' if not still_same else 'NOT DETECTED'}")
        print(f"planted errors | {len(results)} | detected | {detected}")
        failures += len(results) - detected
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
