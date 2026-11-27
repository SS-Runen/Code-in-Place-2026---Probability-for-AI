#!/usr/bin/env python3
"""Five ways of finding ten items in the text of a whole report, for comparison with reference reads.

Written by the AI (Claude Fable 5.2) on 2026-11-26 on the student's order of entry 261. Standard library only. One report in memory at a time (the text files of the sample are under 1 MB each); every step is linear in the number of rows, except the BM25 scoring, which is rows times query words.

All five use the same reading of a row (which rows look like an item, the numbers of a row, the scale words, the years of the column headings, the column of the latest year): the functions of `General tools/read_values_from_report_text.py`. They differ in HOW THEY LOCATE the statements:

- `patterns`: the pattern reader as it stands (statement headings; the balance sheet that balances; else the first fitting row). The baseline.
- `first phrase`: basic keyword search (S070): the first row anywhere in the report that begins with a name of the item. No location at all.
- `boolean proximity`: Boolean operators, phrases and proximity (S070, S071): a balance sheet is a heading row with ("balance sheet" OR "financial position" OR "assets and liabilities") AND NOT (selected OR summary OR "pro forma" OR parent OR guarantor OR data), that has within 150 rows after it a row "total assets" AND a row "total liabilities" NEAR (equity OR deficit OR capital). Income statement and cash flow statement likewise, and of several the one nearest to the balance sheet is taken.
- `bm25`: keyword ranking of passages (S011): each document is cut into windows of 80 rows that overlap by half; each window is scored against a query per statement with BM25 (k1 = 1.2, b = 0.75); the best window, widened by 40 rows on each side, is the region of that statement.
- `structure`: the balance sheet is the pair of rows that balances; the cash flow statement is where rows on operating, investing and financing activities follow each other within 250 rows, nearest to the balance sheet; the income statement is the region before the row of net income whose number also stands at the top of that cash flow statement (the tie between the two statements), else the pattern reader's pick.

- `cluster` (added after the first scoring, see the decision record): the primary statements stand together. Every balancing pair of rows (a balance sheet) and every run of operating, investing and financing activities (a cash flow statement) of a document is listed; the pair of one balance sheet and one cash flow statement that stand closest to each other is the set of primary statements, where the heading before the balance sheet does not name selected data, pro forma figures, a parent company or guarantors. The income statement is looked for between and around the two (250 rows on each side). A statement of the set with no scale words takes the scale of another statement of the same set. Without such a set the method gives no value (it does not guess).

- `combined strict` and `combined filled` (added after the failures of the six were sorted into kinds, `classify_failures.py`): the set of primary statements is looked for in every document of the report and the first document that has a set is taken, and in it the earliest set whose balance sheet and cash flow statement stand within 400 rows of each other. Balance sheets whose totals carry no name are found too: under a balance sheet heading, the largest number that begins two rows at least 8 rows apart is taken as total assets and as the closing total. After the pick: for net income, a row within 10 rows below that gives the part of the owners ("attributable to …", "Owners of the parent") replaces the total; for capital expenditure a pick of 0 gives way to the next row of the kind that is not 0. `combined strict` gives a value only inside the set; a report with no set gets no value. `combined filled` takes, for what the set does not give, the pick of `patterns`.

Inside a located region, every method takes for each item the first candidate row of the region (equity: the last before the closing total; physical assets: a "net" or "total" line first; revenue: a "total" line first), and the column of the latest year. The number of shares comes from the cover in all methods.

Also computed: `vote`, the value that most of the five methods agree on (a tie or a single voice gives no value), with the number of methods that agree.

Commands: `run --texts <folder> --out <table>` writes one row per report, method and item. Refuses if the output exists.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import math
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
ITEM_NAMES = ["total_assets", "total_liabilities_and_equity", "equity", "physical_assets", "revenue", "interest_or_investment_income", "net_income", "cash_from_operations", "capital_expenditure", "shares"]
METHODS = ["patterns", "first phrase", "boolean proximity", "bm25", "structure", "cluster"]
EXTRA = ["combined strict", "combined filled"]  # not part of the vote
QUERIES = {
    "BS": "consolidated balance sheet statement financial position assets current assets total assets liabilities current liabilities total liabilities stockholders shareholders equity deficit",
    "IS": "consolidated statement operations income earnings revenue revenues sales cost expenses operating income taxes net income loss per share basic diluted",
    "CF": "consolidated statement cash flows operating activities investing activities financing activities net cash provided used depreciation increase decrease cash equivalents",
}
STOP = {"the", "of", "and", "in", "to", "for", "a", "on", "at", "by", "or", "as", "is", "are", "was", "were", "with", "from", "that", "this", "be", "an", "its", "our", "we"}
NOT_PRIMARY = re.compile(r"selected|summary|summarized|pro\s+forma|parent\s+company|guarantor|\bdata\b|condensed\s+consolidating|supplement", re.I)
HEAD_BS = re.compile(r"balance\s+sheets?|financial\s+(?:position|condition)|assets\s+and\s+liabilities|net\s+assets", re.I)
HEAD_IS = re.compile(r"statements?\s+of\s+(?:consolidated\s+)?(?:operations|income|earnings|loss|profit|comprehensive)|income\s+statements?|profit\s+and\s+loss", re.I)
HEAD_CF = re.compile(r"cash\s+flows?", re.I)


def module(name: str):
    spec = importlib.util.spec_from_file_location(name, PROJECT / "General tools" / f"{name}.py")
    made = importlib.util.module_from_spec(spec)
    sys.modules[name] = made
    spec.loader.exec_module(made)
    return made


R = module("read_values_from_report_text")


def documents_of(path: Path) -> list[tuple[str, list[str], int]]:
    """The documents of a text file of numbered rows: (kind, rows, number of the first row)."""
    result: list[tuple[str, list[str], int]] = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            line = line.rstrip("\n")
            if line.startswith("=== DOCUMENT "):
                result.append((line[13:-4].strip(), [], 0))
                continue
            number, _, row = line.partition("\t")
            if not result:
                result.append(("", [], 0))
            kind, rows, first = result[-1]
            if not rows:
                result[-1] = (kind, rows, int(number))
            rows.append(row)
    return result


def tokens(text: str) -> list[str]:
    """Pure: lower-case words without stop words, plural endings cut (a crude stemming, S070)."""
    return [re.sub(r"(?:ies$)", "y", w) if w.endswith("ies") else re.sub(r"s$", "", w) if len(w) > 3 else w for w in re.findall(r"[a-z]{2,}", text.lower()) if w not in STOP]


def bm25_regions(rows: list[str], window: int = 80, margin: int = 40) -> dict[str, tuple[int, int, float]]:
    """Pure: for each statement the best window of rows by BM25, widened by the margin: (start, end, score)."""
    starts = list(range(0, max(1, len(rows)), window // 2))
    bags = [Counter(t for row in rows[s:s + window] for t in tokens(row)) for s in starts]
    lengths = [sum(bag.values()) for bag in bags]
    average = (sum(lengths) / len(lengths)) or 1.0
    result = {}
    for statement, query in QUERIES.items():
        words = set(tokens(query))
        frequency = {w: sum(1 for bag in bags if w in bag) for w in words}
        best = (-1.0, 0)
        for index, bag in enumerate(bags):
            score = 0.0
            for w in words:
                if w in bag:
                    idf = math.log((len(bags) - frequency[w] + 0.5) / (frequency[w] + 0.5) + 1.0)
                    score += idf * bag[w] * 2.2 / (bag[w] + 1.2 * (1 - 0.75 + 0.75 * lengths[index] / average))
            if score > best[0]:
                best = (score, index)
        start = starts[best[1]]
        result[statement] = (max(0, start - margin), min(len(rows), start + window + margin), best[0])
    return result


def boolean_regions(rows: list[str], candidates: list[dict]) -> dict[str, tuple[int, int]]:
    """Pure: regions of the three statements by Boolean, phrase and proximity rules (see the top of the file)."""
    at = {item: [int(c["position"]) for c in candidates if c["item"] == item] for item in ITEM_NAMES}
    heads = {"BS": [], "IS": [], "CF": []}
    for position, row in enumerate(rows):
        if len(row) > 160 or NOT_PRIMARY.search(row) or re.search(r"\d", R.YEAR.sub("", R.MONTH_WORDS.sub("", row))):
            continue
        if HEAD_CF.search(row):
            heads["CF"].append(position)
        elif HEAD_BS.search(row):
            heads["BS"].append(position)
        elif HEAD_IS.search(row):
            heads["IS"].append(position)
    regions: dict[str, tuple[int, int]] = {}
    for head in heads["BS"]:
        assets = [p for p in at["total_assets"] if head < p <= head + 150]
        closing = [p for p in at["total_liabilities_and_equity"] if assets and assets[0] < p <= head + 250]
        if assets and closing:
            regions["BS"] = (head, closing[0] + 1)
            break
    centre = regions["BS"][0] if "BS" in regions else 0
    found = []
    for head in heads["IS"]:
        income = [p for p in at["net_income"] if head < p <= head + 150]
        if income:
            found.append((abs(head - centre) if "BS" in regions else head, head, income[-1] + 1))
    if found:
        regions["IS"] = min(found)[1:]
    found = []
    activity = [p for p, row in enumerate(rows) if re.search(r"financing\s+activities", row, re.I)]
    for head in heads["CF"]:
        operating = [p for p in at["cash_from_operations"] if head < p <= head + 200]
        financing = [p for p in activity if operating and operating[0] < p <= head + 300]
        if operating and financing:
            found.append((abs(head - centre) if "BS" in regions else head, head, financing[-1] + 1))
    if found:
        regions["CF"] = min(found)[1:]
    return regions


def structure_regions(rows: list[str], candidates: list[dict]) -> dict[str, tuple[int, int]]:
    """Pure: regions by the arithmetic and the order of the statements (see the top of the file)."""
    regions: dict[str, tuple[int, int]] = {}
    first = lambda c: c["numbers"].split()[0] if c["numbers"].split() else ""
    for a in candidates:
        if a["item"] != "total_assets":
            continue
        closing = [c for c in candidates if c["item"] == "total_liabilities_and_equity" and 0 < int(c["position"]) - int(a["position"]) <= 150 and first(c) == first(a)]
        if closing:
            regions["BS"] = (max(0, int(a["position"]) - 100), int(closing[0]["position"]) + 1)
            break
    centre = regions["BS"][0] if "BS" in regions else 0
    marks = [(p, "o" if re.search(r"operating\s+activities", row, re.I) else "i" if re.search(r"investing\s+activities", row, re.I) else "f") for p, row in enumerate(rows) if len(row) < 300 and re.search(r"(?:operating|investing|financing)\s+activities", row, re.I)]
    spans = []
    for index, (p, kind) in enumerate(marks):
        if kind != "o":
            continue
        later = [(q, k) for q, k in marks[index + 1:] if q - p <= 250]
        investing = [q for q, k in later if k == "i"]
        financing = [q for q, k in later if k == "f" and investing and q > investing[0]]
        if investing and financing:
            spans.append((abs(p - centre) if "BS" in regions else p, max(0, p - 60), financing[-1] + 1))
    if spans:
        regions["CF"] = min(spans)[1:]
    if "CF" in regions:
        top = [c for c in candidates if c["item"] == "net_income" and regions["CF"][0] <= int(c["position"]) < regions["CF"][0] + 90]
        top_numbers = {n for c in top for n in c["numbers"].split()}
        ties = [c for c in candidates if c["item"] == "net_income" and not regions["CF"][0] <= int(c["position"]) < regions["CF"][1] and top_numbers & set(c["numbers"].split()) and c["heading_fits"] in (True, "True")]
        if ties:
            best = min(ties, key=lambda c: abs(int(c["position"]) - centre))
            regions["IS"] = (max(0, int(best["position"]) - 120), int(best["position"]) + 1)
    return regions


def cluster_regions(rows: list[str], candidates: list[dict]) -> dict[str, tuple[int, int]]:
    """Pure: the regions of the set of primary statements: the balance sheet that balances and the cash flow statement that stand closest together (see the top of the file). Empty when a document has no such pair within 600 rows."""
    numbers = lambda c: set(c["numbers"].split())
    anchors = []
    assets = [c for c in candidates if c["item"] == "total_assets"]
    closings = [c for c in candidates if c["item"] == "total_liabilities_and_equity"]
    for a in assets:
        for c in closings:
            gap = int(c["position"]) - int(a["position"])
            if 0 < gap <= 150 and numbers(a) & numbers(c):
                start = int(a["position"])
                heading = next((rows[p] for p in range(start, max(-1, start - 80), -1) if len(rows[p]) < 160 and HEAD_BS.search(rows[p])), "")
                if not NOT_PRIMARY.search(heading):
                    anchors.append((max(0, start - 100), int(c["position"]) + 1, start))
                break
    marks = [(p, "o" if re.search(r"operating\s+activities|operations\b", row, re.I) else "i" if re.search(r"investing\s+activities", row, re.I) else "f") for p, row in enumerate(rows) if len(row) < 300 and re.search(r"(?:operating|investing|financing)\s+activities", row, re.I)]
    spans = []
    for index, (p, kind) in enumerate(marks):
        if kind != "o":
            continue
        later = [(q, k) for q, k in marks[index + 1:] if q - p <= 250]
        investing = [q for q, k in later if k == "i"]
        financing = [q for q, k in later if k == "f" and investing and q > investing[0]]
        if investing and financing:
            spans.append((max(0, p - 60), financing[-1] + 1))
    best = None
    for anchor in anchors:
        for span in spans:
            distance = max(0, span[0] - anchor[1]) if span[0] >= anchor[1] else max(0, anchor[0] - span[1])
            overlap = span[0] < anchor[1] and anchor[0] < span[1]
            if distance <= 400 and not overlap and (best is None or min(anchor[2], span[0]) < min(best[1][2], best[2][0])):
                best = (distance, anchor, span)  # the EARLIEST balance sheet with a cash flow statement within 400 rows: later sets are those of subsidiaries, guarantors or restatements (changed after the third scoring; before, the closest pair was taken)
    if best is None:
        return {}
    distance, anchor, span = best
    low, high = min(anchor[2], span[0]) - 150, max(anchor[1], span[1]) + 150
    return {"BS": (anchor[2] - 100 if anchor[2] >= 100 else 0, anchor[1]), "CF": span, "IS": (max(0, low), high), "_exclude": (anchor[2], anchor[1]), "_exclude2": span, "_distance": (distance, distance)}


def take_in_cluster(candidates: list[dict], regions: dict[str, tuple]) -> dict[str, dict]:
    """Pure: the picks inside the set of primary statements; rows of the income statement are not taken from inside the balance sheet or the cash flow statement; a missing scale is taken from another statement of the set."""
    if not regions:
        return {}
    outside = lambda c: not (regions["_exclude"][0] <= int(c["position"]) < regions["_exclude"][1] or regions["_exclude2"][0] <= int(c["position"]) < regions["_exclude2"][1])
    kept = [c for c in candidates if R.ITEMS[c["item"]][0] != "IS" or (outside(c) and c["heading_fits"] in (True, "True"))]
    picked = take_in_regions(kept, {k: v for k, v in regions.items() if not k.startswith("_")})
    if "net_income" not in picked or "revenue" not in picked:
        loose = [c for c in candidates if R.ITEMS[c["item"]][0] == "IS" and outside(c)]
        for item, c in take_in_regions(loose, {"IS": regions["IS"]}).items():
            picked.setdefault(item, c)
    scales = Counter(c["scale"] for c in picked.values() if c["scale"] != "not stated")
    if scales and 2 * scales.most_common(1)[0][1] >= len(picked):  # only when at least half of the picks carry that scale (changed after the fourth scoring: one row of a nearby table in thousands had set the scale of a whole set printed in units)
        common = scales.most_common(1)[0][0]
        picked = {item: ({**c, "scale": common} if c["scale"] == "not stated" else c) for item, c in picked.items()}
    return picked


OWNERS_LINE = re.compile(r"attributable\s+to\s+(?!non|minority)[^0-9]{0,60}?(?:owners|shareholders|stockholders|shareowners|parent|company|controlling\s+interests?|unitholders|members|partners|\b[A-Z][A-Za-z.&,]+)|^\W{0,4}(?:owners|equity\s+holders|shareholders)\s+of\s+the\s+(?:parent|company)|available\s+to\s+(?:common|unitholders)", re.I)
NOT_OWNERS = re.compile(r"non-?\s?controlling|minority|per\s+(?:common\s+|ordinary\s+)?(?:share|unit|ads)|comprehensive", re.I)


def unnamed_totals(rows: list[str], candidates: list[dict]) -> list[dict]:
    """Pure: candidates for total assets and the closing total where the balance sheet prints its totals without a name: under a balance sheet heading, within 220 rows and before the next heading of an income or cash flow statement, the largest number that begins two rows at least 8 rows apart."""
    made: list[dict] = []
    named = {int(c["position"]) for c in candidates if c["item"] in ("total_assets", "total_liabilities_and_equity")}
    for head, row in enumerate(rows):
        if len(row) > 160 or not R.HEADINGS["BS"].match(R.RESIDUE.sub("", row)) or NOT_PRIMARY.search(row):
            continue
        end = min(len(rows), head + 220)
        for position in range(head + 1, end):
            if len(rows[position]) < 160 and (R.HEADINGS["IS"].match(rows[position]) or R.HEADINGS["CF"].match(rows[position])):
                end = position
                break
        firsts: dict[float, list[int]] = {}
        for position in range(head + 1, end):
            if len(rows[position]) > 300 or "%" in rows[position]:
                continue
            numbers = R.numbers_in(rows[position])
            if numbers and abs(numbers[0]) >= 100 and (len(numbers) >= 2 or "$" in rows[position]) and R.is_table_row(" " + rows[position]):
                firsts.setdefault(numbers[0], []).append(position)
        repeated = [(abs(value), places) for value, places in firsts.items() if places[-1] - places[0] >= 8]
        if not repeated:
            continue
        _, places = max(repeated)
        if places[0] in named or places[-1] in named:
            continue
        context = next((c for c in candidates if head < int(c["position"]) < end), None)
        for item, place in (("total_assets", places[0]), ("total_liabilities_and_equity", places[-1])):
            numbers = R.numbers_in(rows[place])
            made.append({"item": item, "document": "", "position": place, "heading": "BS", "heading_fits": True, "scale": context["scale"] if context else "not stated", "currency_note": context["currency_note"] if context else "", "notes_column": "", "years": context["years"] if context else "", "numbers": " ".join(f"{n:g}" if n != int(n) else str(int(n)) for n in numbers[:8]), "row": "(total without a name) " + rows[place][:270]})
    return made


def after_rules(picked: dict[str, dict], rows: list[str], candidates: list[dict]) -> dict[str, dict]:
    """Pure: the two rules applied after the pick (the owners' part of net income; a capital expenditure of 0)."""
    result = dict(picked)
    income = result.get("net_income")
    if income:
        place = int(income["position"])
        for position in range(place + 1, min(len(rows), place + 11)):
            row = rows[position]
            if len(row) < 300 and OWNERS_LINE.search(row) and not NOT_OWNERS.search(row) and "%" not in row:
                match = OWNERS_LINE.search(row)
                numbers = R.numbers_in(row[match.end():]) or R.numbers_in(row)
                if numbers and len(numbers) >= len(income["numbers"].split()) - 1:
                    result["net_income"] = {**income, "position": position, "numbers": " ".join(f"{n:g}" if n != int(n) else str(int(n)) for n in numbers[:8]), "row": row[:300], "notes_column": ""}
                    break
    capex = result.get("capital_expenditure")
    if capex and capex["numbers"].split() and float(R.pick_column(capex["numbers"].split(), capex["years"].split(), capex.get("notes_column") == "yes")[0]) == 0:
        later = [c for c in candidates if c["item"] == "capital_expenditure" and 0 < int(c["position"]) - int(capex["position"]) <= 6 and float(R.pick_column(c["numbers"].split(), c["years"].split(), c.get("notes_column") == "yes")[0]) != 0]
        if later:
            result["capital_expenditure"] = later[0]
    return result


def take_in_regions(candidates: list[dict], regions: dict[str, tuple]) -> dict[str, dict]:
    """Pure: one candidate per item inside the region of its statement."""
    picked: dict[str, dict] = {}
    for item, (statement, _) in R.ITEMS.items():
        if statement not in regions:
            continue
        start, end = regions[statement][0], regions[statement][1]
        inside = [c for c in candidates if c["item"] == item and start <= int(c["position"]) < end]
        if not inside:
            continue
        if item == "equity":
            picked[item] = inside[-1]
        elif item == "physical_assets":
            picked[item] = next((c for c in inside if R.WHOLE_LINE.search(c["row"])), inside[0])
        elif item == "revenue":
            picked[item] = next((c for c in inside if re.match(r"\W{0,6}total\b", c["row"], re.I)), inside[0])
        else:
            picked[item] = inside[0]
    return picked


def answers_of_document(kind: str, rows: list[str]) -> dict[str, dict[str, dict]]:
    """Pure: per method, per item, the picked candidate of one document."""
    wide = R.candidates_of(rows, kind, cap=10_000)
    narrow = [{**c, "heading_fits": str(c["heading_fits"])} for c in R.candidates_of(rows, kind)]
    result: dict[str, dict[str, dict]] = {}
    result["patterns"] = {item: c for item, c in R.choose(narrow).items() if item != "shares"}
    result["first phrase"] = {}
    for c in wide:
        result["first phrase"].setdefault(c["item"], c)
    result["boolean proximity"] = take_in_regions(wide, boolean_regions(rows, wide))
    result["bm25"] = take_in_regions(wide, bm25_regions(rows))
    result["structure"] = take_in_regions(wide, structure_regions(rows, wide))
    result["cluster"] = take_in_cluster(wide, cluster_regions(rows, wide))
    return result


def combined_of_report(documents: list[tuple[str, list[str], int]]) -> tuple[dict[str, tuple], dict[str, tuple]]:
    """The two combined methods for one report: (strict, filled); each maps an item to (number, scale, year, row number)."""
    def answer(c: dict, first_row: int) -> tuple[str, str, str, int]:
        number, year, _, _ = R.pick_column(c["numbers"].split(), c["years"].split(), c.get("notes_column") == "yes")
        return (number, c["scale"], year, first_row + int(c["position"]))
    best = None
    filled: dict[str, tuple] = {}
    for kind, rows, first_row in documents:
        rows = [R.RESIDUE.sub("", row) for row in rows]
        wide = R.candidates_of(rows, kind, cap=10_000)
        wide = sorted(wide + unnamed_totals(rows, wide), key=lambda c: int(c["position"]))
        narrow = [{**c, "heading_fits": str(c["heading_fits"])} for c in R.candidates_of(rows, kind)]
        for item, c in after_rules({i: c for i, c in R.choose(narrow).items() if i != "shares"}, rows, wide).items():
            if item not in filled and c["numbers"].split():
                filled[item] = answer(c, first_row)
        regions = cluster_regions(rows, wide)
        if regions and best is None:  # the first document that has a set of statements
            best = (regions["_distance"][0], after_rules(take_in_cluster(wide, regions), rows, wide), first_row)
    strict: dict[str, tuple] = {}
    if best:
        strict = {item: answer(c, best[2]) for item, c in best[1].items() if c["numbers"].split()}
    return strict, {**filled, **strict}


def answers_of_report(path: Path) -> dict[str, dict[str, tuple[str, str, str, int]]]:
    """Per method, per item: (number of the latest column, scale, year, row number in the text file). The first document that gives an item wins; exhibits come after the main document."""
    result: dict[str, dict[str, tuple[str, str, str, int]]] = {m: {} for m in METHODS}
    documents = documents_of(path)
    for kind, rows, first_row in documents:
        for method, picked in answers_of_document(kind, rows).items():
            for item, c in picked.items():
                if item in result[method] or not c["numbers"].split():
                    continue
                number, year, _, _ = R.pick_column(c["numbers"].split(), c["years"].split(), c.get("notes_column") == "yes")
                result[method][item] = (number, c["scale"], year, first_row + int(c["position"]))
    result["combined strict"], result["combined filled"] = combined_of_report(documents)
    if documents:
        kind, rows, first_row = documents[0]
        cover = R.shares_of(rows)
        if cover:
            for method in METHODS + EXTRA:
                result[method]["shares"] = (cover[0]["numbers"], "units", "", first_row + int(cover[0]["position"]))
    return result


def vote(by_method: dict[str, dict[str, tuple]]) -> dict[str, tuple[str, str, int]]:
    """Pure: per item the (number, scale) that most methods give, with the count; no value on a tie for first place or when only one method speaks."""
    result = {}
    for item in ITEM_NAMES:
        counts = Counter((by_method[m][item][0], by_method[m][item][1]) for m in METHODS if item in by_method[m])
        ranked = counts.most_common(2)
        if ranked and ranked[0][1] >= 2 and (len(ranked) == 1 or ranked[0][1] > ranked[1][1]):
            result[item] = (ranked[0][0][0], ranked[0][0][1], ranked[0][1])
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run")
    run.add_argument("--texts", required=True)
    run.add_argument("--out", required=True)
    arguments = parser.parse_args()
    out = Path(arguments.out)
    if out.exists():
        print(f"refused | the file exists; this program replaces nothing | {out.name}")
        return 2
    with open(out, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["cik", "method", "item", "number", "scale", "year", "row", "methods_that_agree"])
        for path in sorted(Path(arguments.texts).glob("*.txt"), key=lambda p: int(p.stem)):
            by_method = answers_of_report(path)
            for method in METHODS + EXTRA:
                for item in ITEM_NAMES:
                    if item in by_method[method]:
                        number, scale, year, row = by_method[method][item]
                        writer.writerow([path.stem, method, item, number, scale, year, row, ""])
            for item, (number, scale, count) in vote(by_method).items():
                writer.writerow([path.stem, "vote", item, number, scale, "", "", count])
    return 0


if __name__ == "__main__":
    sys.exit(main())
