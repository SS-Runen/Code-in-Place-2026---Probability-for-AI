#!/usr/bin/env python3
"""Checks the numbers of `note on the data, zeros, complete months and non-material changes (written by the AI, 2026-12-02).md` beside this program against the printed outputs of
the three programs beside it. Labels and data only; reads, writes nothing.

Written by the AI (Claude Opus 5.5) on 2026-12-02 (decision record, entries 517 and 518). For each number: the value is taken from the latest output of its program (the newest file whose name
begins with the program's output name, superseded runs left out), written as the note writes it (thousands with commas, the rounding of the note), and the note must hold that text.
Printed: one line per number, pass or FAIL, then the count. `--plant-error`: the first number is expected one higher, so that it fails.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
NOTE = HERE / "note on the data, zeros, complete months and non-material changes (written by the AI, 2026-12-02).md"
OUTPUTS = {"months": "companies with a complete month, run of", "zeros": "empty cells and zeros, training side, run of", "changes": "non-material changes, training side, run of"}


def latest(prefix: str) -> list[str]:
    files = sorted(path for path in HERE.glob(prefix + "*.txt"))
    return files[-1].read_text(encoding="utf-8").splitlines() if files else []


def field(lines: list[str], line_start: str, label: str) -> str:
    """The text after "label " in the first line that begins with line_start."""
    line = next(line for line in lines if line.startswith(line_start))
    match = re.search(re.escape(label) + r" (\S+)", line)
    return match.group(1).rstrip("%)").lstrip("(")


def thousands(text: str) -> str:
    return f"{int(text):,}"


def main(arguments: list[str]) -> int:
    note = NOTE.read_text(encoding="utf-8")
    months, zeros, changes = (latest(prefix) for prefix in OUTPUTS.values())
    checks: list[tuple[str, str]] = []
    def add(label: str, text: str) -> None:
        checks.append((label, text))
    for side, start in (("test", "test | "), ("training", "training | ")):
        add(f"{side}: companies with prices", thousands(next(line for line in months if line.startswith(start + "companies with prices")).split(" | ")[-1]))
        add(f"{side}: with a price change over one month", thousands(next(line for line in months if line.startswith(start + "companies with a month of P02_1m")).split(" | ")[-1]))
        for variant in ("main", "V1", "V2", "V3", "V4", "V5", "V6"):
            line = next(line for line in months if line.startswith(f"{start}{variant}") and "companies with at least one complete month" in line)
            add(f"{side}: {variant}, companies with a complete month", thousands(line.split("companies with at least one complete month | ")[1].split(" |")[0]))
            if variant == "main":
                add(f"{side}: main, complete company-months", thousands(line.split("complete company-months | ")[1].strip()))
    blockers = {side: next(line for line in months if line.startswith(f"{side} | main | companies with a month of P02_1m and no complete month")) for side in ("test", "training")}
    for side, label, words in (("training", "E04", "E04: "), ("training", "C13", "free cash flow: "), ("training", "C07", "capital expenditure: "), ("training", "no row of the company table for the month", "any of its months: "),
                               ("test", "E04", "E04 ")):
        value = re.search(re.escape(label) + r" (\d+)", blockers[side]).group(1)
        add(f"{side}: best months lacking {label}", words + value)
    rows = next(line for line in zeros if line.startswith("Z1 | C06_buybacks"))
    add("C06 empty rows", thousands(field(zeros, "Z1 | C06_buybacks", "empty")))
    add("C06 zero rows", thousands(field(zeros, "Z1 | C06_buybacks", "| 0")))
    add("C06 other numbers", thousands(field(zeros, "Z1 | C06_buybacks", "other numbers")))
    add("training rows", thousands(re.search(r"training rows (\d+)", rows).group(1)))
    add("C18 zero rows", thousands(field(zeros, "Z1 | C18_noncurrent_liabilities", "| 0")))
    add("C11 zero rows", thousands(field(zeros, "Z1 | C11_revenue", "| 0")))
    add("C02 zero rows", thousands(field(zeros, "Z1 | C02_total_assets", "| 0")))
    add("C18 zero item values", thousands(field(zeros, "Z3 | C18 |", "equal to 0")))
    add("C18 zero item values calculated", thousands(field(zeros, "Z3 | C18 values equal to 0", "calculated")))
    add("C18 zero item values read", field(zeros, "Z3 | C18 values equal to 0", "read"))
    add("rows with a cash-flow statement", thousands(field(zeros, "Z2 | C05_share_pay", "rows with a cash-flow statement")))
    for item, name in (("C05_share_pay", "C05 share pay"), ("C06_buybacks", "C06 buybacks"), ("C07_capital_expenditure", "C07 capital expenditure"),
                       ("C08_purchase_obligations_total", "C08 purchase obligations"), ("C09_operating_lease_liability", "C09 operating lease liability")):
        line = next(line for line in zeros if line.startswith(f"Z2 | {item}"))
        empty_share = re.search(r"of them empty \d+ \(([\d.]+)%\)", line).group(1)
        zero_share = re.search(r"\| 0 \d+ \(([\d.]+)%\)", line).group(1)
        numbers = [thousands(re.search(re.escape(key) + r" (\d+)", line).group(1)) for key in ("companies never filled", "in some rows only", "empty rows between two filled rows of one company", "companies with an explicit 0")]
        add(f"Z2 {name}", f"| {name} | {empty_share}% | {zero_share}% | " + " | ".join(numbers) + " |")
    add("P02_1m zero", thousands(field(zeros, "Z4 | P02_1m", "zero")))
    add("P02_1m empty", field(zeros, "Z4 | P02_1m", "empty"))
    add("P01_1m empty", thousands(field(zeros, "Z4 | P01_1m", "empty")))
    add("dividends zero", thousands(field(zeros, "Z4 | dividend_cash", "zero")))
    add("split factor other", field(zeros, "Z4 | split_factor", "other"))
    add("split factor empty", thousands(field(zeros, "Z4 | split_factor", "empty")))
    add("stand-in zeros", field(zeros, "Z5 | S |", "| 0"))
    add("report text zeros", field(zeros, "Z6 |", "zero"))
    add("companies in more than one currency", field(changes, "N1 | training companies", "with rows in more than one currency"))
    add("rows not in USD", thousands(field(changes, "N1 | training rows", "rows not in USD")))
    for currency in ("CNY", "EUR", "GBP", "CAD", "AUD", "JPY", "BRL"):
        ratio = float(field(changes, f"N2 | {currency}", "highest over lowest"))
        add(f"exchange rate {currency}", f"{ratio:.2f} ({currency})")
    cpi = float(field(changes, "N3 |", "ratio"))
    add("U.S. consumer prices", f"{(cpi - 1) * 100:.1f}%")
    def parts(start: str, index: int = 0) -> list[str]:
        """The cells of the index-th line that begins with start, split at " | "."""
        return [line for line in changes if line.startswith(start)][index].split(" | ")
    add("lease adopters", thousands(parts("N4 |", 0)[2]))
    add("lease adopters' median", parts("N4 |", 0)[3].split("over the year before ")[1].strip())
    add("companies without leases", thousands(parts("N4 |", 1)[2]))
    add("their median", parts("N4 |", 1)[3].split("over the year before ")[1].strip())
    add("both taxonomies", parts("N5 |")[2])
    add("international only", parts("N5 |")[4])
    add("revenue in both periods", thousands(parts("N6 |")[2]))
    add("revenue tag switched", thousands(parts("N6 |")[4]))
    add("method of net income changes", thousands(parts("N7 |")[2]))
    add("fiscal years ending in more than one month", thousands(parts("N8 |")[2]))
    add("companies with a split month", parts("N9 |", 0)[2])
    add("split months", parts("N9 |", 0)[3].split("such months ")[1].strip())
    add("share count changes", thousands(parts("N9 |", 1)[2]))
    if "--plant-error" in arguments:
        label, text = checks[0]
        checks[0] = (label, thousands(str(int(text.replace(",", "")) + 1)))
    failed = 0
    for label, text in checks:
        ok = text in note
        failed += not ok
        print(f"{label} | {text} | {'pass' if ok else 'FAIL'}")
    print(f"numbers | {len(checks)} | failed | {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
