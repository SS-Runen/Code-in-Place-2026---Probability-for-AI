#!/usr/bin/env python3
"""Counts for the records of the readings of G and C at the SEC and of the build of stage 14 at 20:06 on 2026-12-01 (decision record, entries 487 and 488), first printed by commands typed in the session and saved here
so that each number has an output.
  A. The order of option C and its table of reports read: reports listed on several rows, reports asked for twice, and whether a report read twice gave the same candidate rows.
  B. K30 of `Checks/check_measure_tables.py` on the company table: rows with values placed from report text that no reading explains, by reason, under K30's rule as it stood until 20:12 (the reading's report
     looked for only in the column reports_of_the_values) and as it stands (the row's own report too). The rule's arithmetic is K30's, written out here anew.
  C. Rows whose placed equity is below a thousandth of their total assets in size, by company, with what the reading took as equity.
Written by the AI (Claude Opus 5.5) on 2026-12-01. Reads files on disk only; writes nothing. Run from the variant folder: python -I -B "<this file>"          Output: labels and data only.
"""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
READINGS = PROJECT / "Processed data" / "Values from report text"
C_FOLDER = READINGS / "current liabilities read on 2026-12-01"
C_ORDER = HERE / "order of the reports of option C to read from report text, 2026-12-01.tsv"
TABLE = PROJECT / "Processed data" / "Tables of measures" / "company measures by fiscal year.tsv"
SCALE_FACTORS = {"units": 1.0, "thousands": 1e3, "millions": 1e6, "billions": 1e9}
TEXT_ITEM_OF = {"C02": "total_assets", "C03": "equity", "H03": "total_liabilities", "C17": "current_liabilities", "C18": "noncurrent_liabilities"}
FIRST_ROWS_OF_C = 114   # the rows of the table of reports read of C written from 17:52 to 17:58, before the reading stopped (entry 484)


def table(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def number(text: str):
    try:
        return float(text) if text != "" else None
    except ValueError:
        return None


def part_a() -> None:
    order = table(C_ORDER)
    keys = Counter((row["cik"], row["address"]) for row in order)
    print(f"A | order of C | rows {len(order)} | reports {len(keys)} | reports on two or more rows {sum(1 for n in keys.values() if n > 1)} | rows more than reports {sum(n - 1 for n in keys.values())}")
    read = table(C_FOLDER / "reports read.tsv")
    rows_by_key = defaultdict(list)
    for row in read:
        rows_by_key[(row["cik"], row["address"])].append(row["outcome"])
    print(f"A | reports read of C | rows {len(read)} | reports {len(rows_by_key)} | reports read {sum(1 for outcomes in rows_by_key.values() if 'read' in outcomes)} | "
          f"reports stopped for their size {sum(1 for outcomes in rows_by_key.values() if any('bytes arrived' in o for o in outcomes))}")
    first = read[:FIRST_ROWS_OF_C]
    first_keys = Counter((row["cik"], row["address"]) for row in first)
    twice = [key for key, n in first_keys.items() if n > 1]
    read_twice = [key for key in twice if rows_by_key[key].count("read") == 2]
    second_not_fetched = [key for key in twice if any(o.startswith("not fetched") for o in rows_by_key[key])]
    print(f"A | first {FIRST_ROWS_OF_C} rows of the reports read of C | reports {len(first_keys)} | reports asked for twice {len(twice)} | read twice {len(read_twice)} | second ask not fetched {len(second_not_fetched)}")
    with open(C_FOLDER / "candidate rows.tsv", encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle, delimiter="\t", quoting=csv.QUOTE_NONE))
    report_at = rows[0].index("report")
    by_report = defaultdict(list)
    for row in rows[1:]:
        by_report[(row[0], row[report_at])].append(tuple(row))
    identical = 0
    for cik, address in read_twice:
        candidates = by_report.get((cik, address.rsplit("/", 1)[-1].removesuffix(".txt")), [])
        half = len(candidates) // 2
        identical += len(candidates) % 2 == 0 and candidates[:half] == candidates[half:]
    print(f"A | reports read twice whose two sets of candidate rows are identical | {identical} | of {len(read_twice)}")


def chosen_readings() -> tuple[dict, dict]:
    chosen, ties = {}, {}
    for reading in table(READINGS / "readings for the company table.tsv"):
        path = READINGS / reading["folder"] / "chosen values.tsv"
        if not path.is_file():
            continue
        ties[reading["folder"]] = reading["tie"]
        by_key = defaultdict(dict)
        with open(path, encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE, escapechar="\\"):
                by_key[(row["cik"], row.get("report", ""))][row["item"]] = row
        chosen[reading["folder"]] = by_key
    return chosen, ties


def reasons_of(row: dict, candidates: list, ties: dict) -> list[str]:
    """[] if a candidate reading explains every placed value of the row by K30's arithmetic, else the reasons of each candidate (or "no candidate reading")."""
    if not candidates:
        return ["no candidate reading"]
    placed = row["values_read_from_report_text"].split()
    calculated = set(row["values_calculated"].split())
    cell = lambda column_id: number(row[next(c for c in row if c.startswith(column_id + "_") and not c.endswith("_usd") and "approximated" not in c and "candidate" not in c and "owners" not in c)])
    reasons = []
    for folder, items in candidates:
        tie_item, tie_column = ("net_income", "C01") if ties[folder] == "net income" else ("total_assets", "C02")
        tie_value = number(row["C01_net_income"]) if tie_column == "C01" else cell("C02")
        tie_printed = float(items[tie_item]["number_as_printed"].replace(",", "")) if tie_item in items else None
        tie_scales = [n for n, f in SCALE_FACTORS.items() if tie_printed is not None and tie_value is not None and abs(tie_printed * f - tie_value) <= max(f / 2, abs(tie_value) * 0.001)]
        why = set() if len(tie_scales) == 1 else {"the tie holds by no single scale"}
        allowed = set(tie_scales)
        if len(tie_scales) == 1 and ties[folder] == "net income":
            allowed |= {items["total_assets"]["scale"]} if items.get("total_assets", {}).get("scale") in SCALE_FACTORS else set()
            own_equity = cell("C03") if "C03" not in placed else None
            if own_equity is not None and "equity" in items:
                printed_equity = float(items["equity"]["number_as_printed"].replace(",", ""))
                allowed |= {n for n, f in SCALE_FACTORS.items() if abs(printed_equity * f - own_equity) <= max(f / 2, abs(own_equity) * 0.001)}
        scales = []
        for column_id in placed:
            value = cell(column_id)
            if column_id in calculated:
                parts = {"H03": (cell("C02"), cell("C03")), "C18": (cell("H03"), cell("C17")), "C17": (cell("H03"), cell("C18"))}[column_id]
                if None in parts or value is None or abs(value - (parts[0] - parts[1])) > 0.5:
                    why.add("a worked-out value is not its formula")
            else:
                item = items.get(TEXT_ITEM_OF[column_id])
                printed = float(item["number_as_printed"].replace(",", "")) if item else None
                fitting = {n for n, f in SCALE_FACTORS.items() if printed is not None and value is not None and abs(printed * f - value) <= 0.5}
                if not fitting & (allowed | ({item["scale"]} if item and item.get("scale") in SCALE_FACTORS else set())):
                    why.add("a value read is not the printed number times an allowed scale")
                scales.append(fitting)
        if scales and not set.intersection(*scales):
            why.add("the values read stand in no one scale")
        if not why:
            return []
        reasons.extend(sorted(why))
    return sorted(set(reasons))


def parts_b_and_c() -> None:
    chosen, ties = chosen_readings()
    unexplained = {"until 20:12": Counter(), "now": Counter()}
    placed_rows = 0
    tiny = defaultdict(list)
    with open(TABLE, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            placed = row["values_read_from_report_text"].split()
            if not placed:
                continue
            placed_rows += 1
            for rule in unexplained:
                candidates = [(folder, items) for folder, by_key in chosen.items() for (company, report), items in by_key.items()
                              if company == row["company_number"] and (report == "" or (rule == "now" and report == row["report"]) or report in row["reports_of_the_values"])]
                reasons = reasons_of(row, candidates, ties)
                if reasons:
                    unexplained[rule]["; ".join(reasons)] += 1
            if "C03" in placed:
                assets, equity = number(row["C02_total_assets"]), number(row["C03_equity"])
                if assets and equity is not None and abs(equity) < 0.001 * abs(assets):
                    tiny[row["company_number"]].append((row["fiscal_year_end"], equity, assets, row["C15_return_on_equity"]))
    print(f"B | rows of the company table with values placed from report text | {placed_rows}")
    for rule, counts in unexplained.items():
        print(f"B | K30's rule {rule} | rows no reading explains | {sum(counts.values())}")
        for reason, count in sorted(counts.items()):
            print(f"B | K30's rule {rule} | {reason} | {count}")
    print(f"C | rows whose placed equity is below a thousandth of their total assets in size | {sum(len(v) for v in tiny.values())} | companies {len(tiny)}")
    for company, rows in sorted(tiny.items(), key=lambda pair: int(pair[0])):
        taken = ""
        for by_key in chosen.values():
            for (cik, _report), items in by_key.items():
                if cik == company and "equity" in items:
                    taken = items["equity"]["row"][:90]
        print(f"C | company {company} | rows {len(rows)} | fiscal year ends {rows[0][0]} to {rows[-1][0]} | equity placed {rows[0][1]:.0f} | return on equity of the first row {rows[0][3] or '(none)'} | row read as equity: {taken}")


def main() -> int:
    part_a()
    parts_b_and_c()
    return 0


if __name__ == "__main__":
    sys.exit(main())
