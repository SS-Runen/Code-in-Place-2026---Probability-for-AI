#!/usr/bin/env python3
"""List the references, link targets and code-like words of the Gemini report. A one-off script of stage 1.

Written by the AI (Claude Fable 5.2) on 2026-11-25.

Reads: the text copy of the report (made with `pdftotext -layout`) and the PDF itself (its stored link
targets, read with `pdftohtml -xml -i -stdout`). The report is an AI-written document that the student
brought; nothing in it is checked by this script. The script only lists what the report holds.

Writes: `references.tsv` beside this script (number, title as printed, address as printed with the line
breaks taken out, and whether the same address is stored in the PDF as a link target). An existing file
with other content is replaced only with --overwrite.

Run:  python -I -B list_references.py --pdf "../../Gemini Deep Research Report.pdf" \
          --text "../../Source search/texts/Gemini Deep Research Report (text copy).txt"
Output: labels and data only.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAX_TEXT_BYTES = 5 * 1024**2
ZERO_WIDTH_SPACE = "​"


def references_from_text(text: str) -> list[dict]:
    """Return the numbered entries that follow the line 'Works cited': number, title, address."""
    if "Works cited" not in text:
        return []
    tail = text.split("Works cited", 1)[1].replace("\f", "\n")
    entries: list[dict] = []
    current: list[str] = []
    number = 0
    for line in tail.splitlines():
        start = re.match(rf"^\s*(\d+)\.[{ZERO_WIDTH_SPACE}\s]+(.*)$", line)
        if start and int(start.group(1)) == number + 1:
            if current:
                entries.append({"number": number, "raw": " ".join(current)})
            number = int(start.group(1))
            current = [start.group(2).strip()]
        elif line.strip() and number:
            current.append(line.strip())
    if current:
        entries.append({"number": number, "raw": " ".join(current)})
    for entry in entries:
        position = entry["raw"].find("http")
        entry["title"] = entry["raw"][:position].rstrip(" ,") if position >= 0 else entry["raw"]
        entry["address"] = re.sub(r"\s+", "", entry["raw"][position:]) if position >= 0 else ""
    return entries


def link_targets(pdf: Path) -> list[str]:
    """Return the link targets stored in the PDF, in the order they occur, repeats included."""
    result = subprocess.run(["pdftohtml", "-xml", "-i", "-stdout", "-q", str(pdf)], capture_output=True, timeout=120)
    text = result.stdout[: 50 * 1024**2].decode("utf-8", errors="replace")
    return [target.replace("&amp;", "&") for target in re.findall(r'href="([^"]+)"', text)]


def code_like_words(body: str) -> list[str]:
    """Return words of capitals and digits that hold at least one digit and five or more characters, in order of first use."""
    seen: list[str] = []
    for word in re.findall(r"\b[A-Z][A-Z0-9]{4,}\b", body):
        if re.search(r"\d", word) and word not in seen:
            seen.append(word)
    return seen


def main() -> int:
    parser = argparse.ArgumentParser(description="List references, link targets and code-like words of the Gemini report.")
    parser.add_argument("--pdf", required=True, type=Path)
    parser.add_argument("--text", required=True, type=Path)
    parser.add_argument("--overwrite", action="store_true", help="replace references.tsv if it exists with other content")
    arguments = parser.parse_args()
    if arguments.text.stat().st_size > MAX_TEXT_BYTES:
        print(f"refused | the text copy is larger than {MAX_TEXT_BYTES} bytes")
        return 2
    text = arguments.text.read_text(encoding="utf-8", errors="replace")
    references = references_from_text(text)
    targets = link_targets(arguments.pdf)
    distinct_targets = list(dict.fromkeys(targets))
    numbers = [entry["number"] for entry in references]
    print(f"references listed under 'Works cited' | {len(references)}")
    print(f"their numbers run 1, 2, 3, ... without a gap | {numbers == list(range(1, len(numbers) + 1))}")
    print(f"link targets stored in the PDF | {len(targets)} | distinct | {len(distinct_targets)}")
    addresses = [entry["address"] for entry in references]
    print(f"references with an address | {sum(1 for address in addresses if address)} | distinct addresses | {len(set(addresses) - {''})}")
    matched = sum(1 for address in addresses if address in distinct_targets)
    print(f"printed addresses that equal a stored link target | {matched}")
    print(f"stored link targets that no reference prints | {len([target for target in distinct_targets if target not in addresses])}")
    hosts: dict[str, int] = {}
    for address in addresses:
        host = urllib.parse.urlsplit(address).hostname or "(none)"
        hosts[host] = hosts.get(host, 0) + 1
    print(f"distinct sites among the references | {len(hosts)}")
    for host, count in sorted(hosts.items(), key=lambda item: (-item[1], item[0])):
        print(f"site | {count} | {host}")
    titles: dict[str, list[int]] = {}
    for entry in references:
        key = re.sub(r"[^a-z0-9]+", " ", entry["title"].lower().split(" - ")[0]).strip()
        titles.setdefault(key, []).append(entry["number"])
    for key, where in sorted(titles.items(), key=lambda item: item[1]):
        if len(where) > 1:
            print(f"title printed more than once | references {where} | {key[:70]}")
    body = text.split("Works cited", 1)[0]
    print(f"code-like words in the body | {', '.join(code_like_words(body))}")
    print(f"superscript-like citation marks cannot be read reliably from the text copy | not counted")

    table = "number\ttitle as printed\taddress as printed\tsame address stored as a link target\n" + "".join(
        f"{entry['number']}\t{entry['title']}\t{entry['address']}\t{'yes' if entry['address'] in distinct_targets else 'no'}\n" for entry in references
    )
    out = HERE / "references.tsv"
    if out.exists() and out.read_text(encoding="utf-8") != table and not arguments.overwrite:
        print("file | kept (differs; pass --overwrite to replace) | references.tsv")
    else:
        state = "unchanged" if out.exists() and out.read_text(encoding="utf-8") == table else ("replaced" if out.exists() else "written")
        out.write_text(table, encoding="utf-8")
        print(f"file | {state} | references.tsv | {len(table.encode('utf-8'))} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
