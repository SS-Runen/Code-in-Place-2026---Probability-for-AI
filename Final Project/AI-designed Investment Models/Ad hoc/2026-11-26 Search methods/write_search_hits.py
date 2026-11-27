#!/usr/bin/env python3
"""Writes, for each spot-check request, a list of the report rows where the key phrases of each requested item stand, and the rows where the headings of the primary statements stand. A text search by program, with no judgement: it gives the helper agents, which have no search tool, a map of the report, and it gives the AI the program search that rule 6 of the agent model guide asks for before "not found" is accepted.

Written by the AI (Claude Opus 5.5) on 2026-11-26 at the student's choice "Add search hits first" (decision record, entry after 330), after the review of entry 330 found that the agents could not search the report text.

How a hit is found (pure functions below):
- A row is a "table row" when its text is at most 220 characters long and holds a number or a dash cell (-, --, —, –, ―), or when one of the next two rows is such a short row with a number (a label split from its numbers).
- A row is a hit of an item when it is a table row and matches one of the item's phrases (PHRASES, case ignored).
- A row is a heading of a statement when its text is at most 160 characters long, the statement's phrase (HEADINGS) begins within its first 60 characters, it does not end in "." or "," (a sentence) and it does not end in a page number (a table of contents).
- A label broken over two rows is matched as one: a row's phrase is looked for in its text joined to the previous row's when the previous row is short, holds no digit and ends in a joining word, or the row begins with a small letter.
- The page starts and ends with the exact list of the lines of the answer file (answer_lines_text): the items of the request, in order, and nothing else.
- Order of the hits of one item: first the hits that stand within 150 rows after a heading of the statement that holds the item (STATEMENT_OF), in report order, then the others in report order. At most 40 hits per item are shown, with their text cut to 110 characters; the count of all hits is given.

Usage:
- `write_search_hits.py --data <data folder> --out-name "search hits"`: writes `spot checks/<out-name>/N.md` for every request in `spot checks/requests/` and `spot checks/<out-name> (counts).tsv`; refuses if the folder exists (nothing is replaced).
- `--only N [N ...]`: writes the files of these companies only (into the same new folder).
- `--coverage`: writes nothing; for every answer file in `spot checks/answers/` it compares the agents' answers with the hits and prints counts: for found answers, whether the cited row (or a row up to 2 before it, for split labels) is a hit and whether it is among the shown hits; for not-disclosed and unclear answers, whether the item has hits at all.
- `--test`: unit tests; `--plant-error`: the tests with the phrase of total assets broken, to show that they can fail.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

HOLDER = r"(stock|share)holders?['’`]?s?['’`]?\s*(\((deficit|deficiency)\)\s*)?"
PHRASES = {
    "total_assets": [r"\bt\s?otal\s+assets\b"],
    "total_liabilities_and_equity": [r"liabilities\b.{0,70}\b(equity|deficit|deficiency|capital|net\s+assets|trust\s+corpus|surplus)", r"\b(equity|capital)\s+and\s+liabilities\b"],
    "equity": [r"\btotal\s+" + HOLDER + r"(equity|deficit|deficiency|investment|capital|surplus)", r"\b" + HOLDER + r"(equity|deficit|deficiency|surplus)", r"\btotal\s+\(?(equity|deficit|deficiency|capital)\)?", r"\b(members|partners|owners)['’`]?\s+(equity|capital|deficit|surplus)", r"\bnet\s+assets\b", r"\btrust\s+corpus\b", r"\bnet\s+capital\s+deficiency", r"\bdeficiency\s+attributable", r"\b(accumulated\s+deficit|retained\s+(earnings|deficit)|deficit\s+accumulated)\b", r"\bmembership\s+interests\b"],
    "physical_assets": [r"\bproperty,?\s+plant", r"\bproperty\s+and\s+equipment", r"\bproperty,?\s+equipment", r"\bplant\s+and\s+equipment", r"\bfixed\s+assets", r"\bpremises\s+and\s+equipment", r"\b(oil|natural\s+gas|oil\s+and\s+(natural\s+)?gas|mineral|mining|timber|proved|unproved|investment)\s+propert", r"\bequipment,?\s+(net|less)", r"\bland(,|\s+and)\s+buildings?", r"\breal\s+estate\b", r"\btangible\s+assets\b", r"\bvessels?\b", r"\bfurniture", r"\bexploration\s+and\s+evaluation\s+assets", r"\broyalty\s+interests", r"\baccumulated\s+(depreciation|depletion|amortization)"],
    "revenue": [r"\brevenues?\b", r"\bsales\b", r"\bturnover\b", r"\btotal\s+(operating\s+|investment\s+|interest\s+and\s+dividend\s+|interest\s+|royalty\s+|fee\s+)?income\b", r"\broyalty\s+income", r"\b(operating|charter|rental|fee|investment)\s+income\b"],
    "interest_or_investment_income": [r"\binterest\b.{0,25}\bincome", r"\binvestment\s+income", r"\bdividend\s+income", r"\binterest\s+(earned|received)", r"\bfinanc(e|ial)\s+(income|revenue)", r"\binterest\s+(on|from)\s+(loans|deposits|securities|investments|cash|bank)", r"\binterest\s+and\s+(fees|dividends?|similar)", r"\bincome\s+from\s+investments?", r"^\W*interest,?\s+net\b"],
    "net_income": [r"\bnet\s+(income|loss|earnings|\(loss\)|profit)", r"\b(profit|loss|income)\s*(\(loss\))?\s+for\s+the\s+(year|period|quarter)", r"\bprofit\b.{0,40}\b(year|period)\b", r"\battributable\s+to\b", r"\bdistributable\s+income", r"\bequity\s+(owners|holders)\b"],
    "cash_from_operations": [r"\boperating\s+activities", r"\bcash\s+(provided|used|generated|flows?)\s*(\(used\)\s*)?(by|in|from)\s+(\(used\s+in\)\s+)?operat", r"\bcash\s+from\s+operat", r"\bchanges?\s+in\s+(non-?cash\s+)?(operating\s+)?(working\s+capital|operating\s+(assets|accounts))", r"\bworking\s+capital\b"],
    "capital_expenditure": [r"\b(purchases?|acquisitions?|additions?|investments?|payments?|expenditures?|capital\s+expenditures?|cash\s+paid|increase)\s+(of|to|for|in|on)\s+(\w+\s+){0,2}(propert|plant|premises|equipment|fixed|capital\s+assets|oil|gas|mineral|real\s+estate|land|buildings?|vessels?|tangible|furniture|marina|facilit)", r"\bcapital\s+(expenditures?|investments?)", r"\b(propert(y|ies)|plant|equipment|premises|fixed\s+assets|vessels?|leaseholds?|tangible\s+assets)\b.{0,40}\b(purchased|purchases?|acquired|acquisitions?|additions?|expenditures?|improvements?|replacements?)", r"\b(additions?|expenditures?|investments?|capitalized\s+investment)\b.{0,25}\b(exploration|development|production|leaseholds?|mineral|evaluation)", r"\bimprovements\s+to\b", r"^\W*(property,?\s+plant\s+and\s+equipment|property\s+and\s+equipment|equipment|tangible\s+assets|fixed\s+assets)\b"],
}
HEADINGS = {
    "balance sheet": [r"\bbalance\s+sheets?\b", r"\bstatements?\s+of\s+(consolidated\s+)?financial\s+(position|condition)", r"\bstatements?\s+of\s+condition", r"\bstatements?\s+of\s+(assets\s+and\s+liabilities|net\s+assets)"],
    "income statement": [r"\bstatements?\s+of\s+(consolidated\s+)?(operations|income|earnings|loss|comprehensive\s+(income|loss)|profit\s+or\s+loss)", r"\bincome\s+statements?\b", r"\bprofit\s+and\s+loss\b"],
    "cash flow statement": [r"\bstatements?\s+of\s+(consolidated\s+)?cash\s+flows?", r"\bcash\s+flows?\s+statements?\b", r"\bstatements?\s+of\s+(changes\s+in\s+)?cash\b"],
}
STATEMENT_OF = {"total_assets": "balance sheet", "total_liabilities_and_equity": "balance sheet", "equity": "balance sheet", "physical_assets": "balance sheet", "revenue": "income statement", "interest_or_investment_income": "income statement", "net_income": "income statement", "cash_from_operations": "cash flow statement", "capital_expenditure": "cash flow statement"}
SHORT_ROW, SHORT_HEADING, NEAR_HEADING, SHOWN, CUT = 220, 160, 150, 40, 110
DASH_CELL = re.compile(r"(^|\s)(-{1,2}|—|–|―)(\s|$)")


def is_number_row(text: str) -> bool:
    """Pure: a short row that holds a number or a dash cell."""
    return len(text) <= SHORT_ROW and (bool(re.search(r"\d", text)) or bool(DASH_CELL.search(text)))


def table_rows(rows: list[tuple[int, str]]) -> set[int]:
    """Pure: the row numbers of table rows (a short row with a number, or a label whose numbers stand in one of the next two short rows)."""
    numbered = [is_number_row(text) for _, text in rows]
    found = set()
    for index, (number, text) in enumerate(rows):
        if numbered[index] or (len(text) <= SHORT_ROW and any(numbered[index + 1:index + 3])):
            found.add(number)
    return found


def matches(text: str, patterns: list[str]) -> bool:
    return any(re.search(pattern, text, re.IGNORECASE) for pattern in patterns)


def headings_of(rows: list[tuple[int, str]], headings: dict[str, list[str]] = HEADINGS) -> dict[str, list[int]]:
    """Pure: per statement, the rows whose short text matches its heading phrases."""
    return {name: [number for number, text in rows if is_heading(text, patterns)] for name, patterns in headings.items()}


def is_heading(text: str, patterns: list[str]) -> bool:
    """Pure: a heading row: at most SHORT_HEADING characters, the phrase begins within its first 60 characters, it is not a sentence (does not end in "." or ","), and it does not end in a page number of a table of contents (such as "F-3" or "45")."""
    if len(text) > SHORT_HEADING or text.rstrip().endswith((".", ",")) or re.search(r"\b(F-?\s?\d{1,3}|\d{1,3})\s*$", text):
        return False
    return any((found := re.search(pattern, text, re.IGNORECASE)) and found.start() <= 60 for pattern in patterns)


def joined_labels(rows: list[tuple[int, str]]) -> list[str]:
    """Pure: each row's text, preceded by the previous row's text when the label seems broken over the two rows: the previous row is short, holds no digit and ends in a joining word (and, of, in, by, ...), or the row begins with a small letter (such as "Total liabilities and" / "stockholders' equity $ 2,000")."""
    joined = []
    for index, (_, text) in enumerate(rows):
        previous = rows[index - 1][1] if index else ""
        broken = bool(previous) and len(previous) <= 120 and not re.search(r"\d", previous) and (bool(re.search(r"\b(and|of|in|by|for|to|from|the|on|provided|used|\(used\s+in\))\s*[,(]?\s*$", previous, re.IGNORECASE)) or text[:1].islower())
        joined.append((previous + " " + text) if broken else text)
    return joined


def unlabelled_rows(rows: list[tuple[int, str]], heads: list[int]) -> list[int]:
    """Pure: rows that hold numbers but no letter (a total printed without its label), within NEAR_HEADING rows after one of the given heading rows."""
    found = []
    for number, text in rows:
        if len(text) <= 120 and not re.search(r"[A-Za-z]", text) and re.search(r"\d", text) and any(0 < number - h <= NEAR_HEADING for h in heads):
            found.append(number)
    return found


def context_of(rows: list[tuple[int, str]], headings: dict[str, list[str]] = HEADINGS) -> tuple[set[int], list[str], dict[str, list[int]]]:
    """Pure: what all items of one report share: its table rows, its joined labels and its headings (computed once per report)."""
    return table_rows(rows), joined_labels(rows), headings_of(rows, headings)


def hits_of(rows: list[tuple[int, str]], item: str, phrases: dict[str, list[str]] = PHRASES, headings: dict[str, list[str]] = HEADINGS, context: tuple | None = None) -> list[tuple[int, str, int | None]]:
    """Pure: the hits of one item as (row, text, heading row before it within NEAR_HEADING rows or None), those near a heading of the item's statement first, each group in report order. A row's phrase is matched in its text joined to a broken label before it. `context` is the result of context_of for the same rows and headings (given only to save time)."""
    tables, labels, all_heads = context if context is not None else context_of(rows, headings)
    heads = all_heads.get(STATEMENT_OF[item], [])
    hits = []
    for index, (number, text) in enumerate(rows):
        if number in tables and matches(labels[index], phrases[item]):
            before = [h for h in heads if 0 <= number - h <= NEAR_HEADING]
            hits.append((number, text, before[-1] if before else None))
    return [hit for hit in hits if hit[2] is not None] + [hit for hit in hits if hit[2] is None]


def items_of_request(text: str) -> list[str]:
    """Pure: the items of a request file, in its order."""
    return [line[3:].strip() for line in text.split("\n") if line.startswith("## ") and line[3:].strip() in PHRASES]


def answer_lines_text(items: list[str]) -> str:
    """Pure: the exact list of lines of the answer file, in the request's order. Written into every hit file (at its start and its end) because agents added an item that the request does not list (net_income) in 5 of about 200 runs."""
    listed = ", ".join(f"`{item}`" for item in items)
    return f"**Your answer file has the header line and exactly {len(items)} item lines, in this order: {listed}. No other item: do not add a line for any item that is not in this list (for example net_income when it is not listed). Each line has exactly 10 tab-separated cells (9 tabs).**"


def page_of(company: str, rows: list[tuple[int, str]], items: list[str]) -> str:
    """Pure: the text of one search-hit file."""
    lines = [f"# Search hits for report {company}", "", answer_lines_text(items), "", f"Written by the program `write_search_hits.py` (no judgement): rows of `texts/{company}.txt` where key phrases stand. Use them to find the places to read; a row listed here is not an answer, and a row not listed here can still hold the item (for example a total printed without a label). Hits near a heading come first: [after the balance sheet heading at row 812] means the row stands within {NEAR_HEADING} rows after such a heading.", "", "## Headings of statements (a row of a table of contents or of a note can still match)"]
    context = context_of(rows)
    for name, numbers in context[2].items():
        shown = ", ".join(str(n) for n in numbers[:30]) or "none"
        more = f" (and {len(numbers) - 30} more)" if len(numbers) > 30 else ""
        lines.append(f"- {name}: rows {shown}{more}")
        bare = unlabelled_rows(rows, numbers)
        if bare:
            lines.append(f"  - rows of numbers without a label within {NEAR_HEADING} rows after these headings (totals are often printed so): " + ", ".join(str(n) for n in bare[:40]) + (f" (and {len(bare) - 40} more)" if len(bare) > 40 else ""))
    for item in items:
        hits = hits_of(rows, item, context=context)
        lines += ["", f"## {item}", f"- {len(hits)} rows found" + (f"; the first {SHOWN} are shown" if len(hits) > SHOWN else "")]
        for number, text, heading in hits[:SHOWN]:
            where = f" [after the {STATEMENT_OF[item]} heading at row {heading}]" if heading is not None else ""
            lines.append(f"- row {number}{where}: {text[:CUT]}")
    lines += ["", answer_lines_text(items)]
    return "\n".join(lines) + "\n"


def rows_of_text(path: Path) -> list[tuple[int, str]]:
    rows = []
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            number, _, text = line.rstrip("\n").partition("\t")
            if number.isdigit():
                rows.append((int(number), text.strip()))
    return rows


def tests(plant: bool) -> int:
    phrases = dict(PHRASES, total_assets=[r"\btotal\s+assetz\b"]) if plant else PHRASES
    rows = [(1, "CONSOLIDATED BALANCE SHEETS"), (2, "Cash $ 10 $ 8"), (3, "Property and equipment, net 2,046 1,990"), (4, "Total assets $ 12,557 $ 10,087"), (5, "Total liabilities and stockholders’ deficit"), (6, "12,557 10,087"), (7, "Total assets in the narrative of a long paragraph " + "x" * 300 + " 5"), (300, "Total assets 99 98"), (301, "CONSOLIDATED STATEMENTS OF CASH FLOWS"), (302, "Net cash used in operating activities (1,149) (900)"), (303, "Purchase of property and equipment (203) -"), (304, "Revenue -- --")]
    failed = 0
    cases = [
        ("total assets: statement row first, far row after, long row left out", [h[0] for h in hits_of(rows, "total_assets", phrases)], [4, 300]),
        ("split label of total liabilities and equity: the label row, whose numbers stand in the next row", [h[0] for h in hits_of(rows, "total_liabilities_and_equity", phrases)], [5]),
        ("physical assets: the balance sheet row first, the cash flow row (same phrase) after", [(h[0], h[2]) for h in hits_of(rows, "physical_assets", phrases)], [(3, 1), (303, None)]),
        ("cash from operations and capital expenditure (the balance sheet line of property comes last)", [h[0] for h in hits_of(rows, "cash_from_operations", phrases) + hits_of(rows, "capital_expenditure", phrases)], [302, 303, 3]),
        ("dash cells make a table row", [h[0] for h in hits_of(rows, "revenue", phrases)], [304]),
        ("headings", headings_of(rows), {"balance sheet": [1], "income statement": [], "cash flow statement": [301]}),
        ("answer lines: the list names exactly the items, in order, at the start and the end of a page", [answer_lines_text(["revenue", "total_assets"]) in page_of("1", [(1, "x")], ["revenue", "total_assets"]), page_of("1", [(1, "x")], ["revenue", "total_assets"]).count("exactly 2 item lines, in this order: `revenue`, `total_assets`")], [True, 2]),
        ("items of a request in order", items_of_request("# x\n## revenue\n- a\n## total_assets\n## other\n"), ["revenue", "total_assets"]),
        ("label broken over two rows", [h[0] for h in hits_of([(1, "BALANCE SHEET"), (2, "Total Liabilities and"), (3, "Stockholders' Equity $ 2,000")], "total_liabilities_and_equity", phrases)], [3]),
        ("a shareholder's equity line", [h[0] for h in hits_of([(1, "Total shareholder’s equity 819 1,090")], "equity", phrases)], [1]),
        ("unlabelled totals after a heading", unlabelled_rows([(1, "BALANCE SHEET"), (2, "Cash 5 6"), (3, "$ 1,588,692 $ 1,446,453"), (400, "$ 7 $ 8")], [1]), [3]),
    ]
    for name, got, want in cases:
        ok = got == want
        failed += not ok
        print(f"test | {name} | {'pass' if ok else 'FAIL'}")
    print(f"tests | {len(cases)} | failed | {failed}")
    return 1 if failed else 0


def coverage(data: Path) -> int:
    from collections import Counter
    counts = Counter()
    for path in sorted((data / "spot checks" / "answers").glob("*.tsv")):
        company = path.stem
        rows = rows_of_text(data / "texts" / f"{company}.txt")
        context = context_of(rows)
        lines = [line.split("\t") for line in path.read_text(encoding="utf-8").split("\n") if line.strip()]
        for cells in lines[1:]:
            answer = dict(zip(lines[0], cells))
            item, status = answer.get("item", ""), answer.get("status", "")
            if item not in PHRASES:
                continue
            hits = hits_of(rows, item, context=context)
            numbers = [h[0] for h in hits]
            if status == "found" and answer.get("row", "").isdigit():
                row = int(answer["row"])
                near = [r for r in (row, row - 1, row - 2) if r in numbers]
                bare = unlabelled_rows(rows, context[2].get(STATEMENT_OF[item], []))
                counts["found answers"] += 1
                counts["found: cited row is a hit"] += bool(near)
                counts["found: cited row is a hit or an unlabelled row after a heading of its statement"] += bool(near) or row in bare
                counts["found: cited row is among the shown hits"] += bool(near) and numbers.index(near[0]) < SHOWN
                counts["found: cited row is a hit near a heading"] += bool(near) and hits[numbers.index(near[0])][2] is not None
                counts[f"found, {item}: cited row not a hit"] += not near
            elif status in ("not disclosed", "unclear"):
                counts[f"{status} answers"] += 1
                counts[f"{status}: the item has no hits"] += not hits
                counts[f"{status}: the item has hits near a heading"] += any(h[2] is not None for h in hits)
    for key in sorted(counts):
        print(f"{key} | {counts[key]}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data")
    parser.add_argument("--out-name", default="search hits")
    parser.add_argument("--only", nargs="*")
    parser.add_argument("--coverage", action="store_true")
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--plant-error", action="store_true")
    arguments = parser.parse_args()
    if arguments.test or arguments.plant_error:
        return tests(arguments.plant_error)
    data = Path(arguments.data)
    if arguments.coverage:
        return coverage(data)
    out = data / "spot checks" / arguments.out_name
    if out.exists():
        print("refused | the output folder exists; this program replaces nothing")
        return 2
    requests = sorted((data / "spot checks" / "requests").glob("*.md"))
    if arguments.only:
        requests = [p for p in requests if p.stem in set(arguments.only)]
    out.mkdir()
    written = 0
    with open(data / "spot checks" / f"{arguments.out_name} (counts).tsv", "x", encoding="utf-8", newline="") as handle:
        table = csv.writer(handle, delimiter="\t", lineterminator="\n")
        table.writerow(["company", "item", "hits", "hits near a heading"])
        for request in requests:
            company = request.stem
            items = items_of_request(request.read_text(encoding="utf-8"))
            rows = rows_of_text(data / "texts" / f"{company}.txt")
            (out / f"{company}.md").write_text(page_of(company, rows, items), encoding="utf-8")
            context = context_of(rows)
            for item in items:
                hits = hits_of(rows, item, context=context)
                table.writerow([company, item, len(hits), sum(h[2] is not None for h in hits)])
            written += 1
    print(f"requests | {len(requests)} | files written | {written}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
