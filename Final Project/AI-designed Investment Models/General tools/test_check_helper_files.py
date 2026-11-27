#!/usr/bin/env python3
"""Tests of the checker of the helper files (check_helper_files.py).

Written by the AI (Claude Fable 5.2) on 2026-11-25.

Every text these tests use is MADE UP ("simulated") inside this file. Each check of the checker is shown a
correct text, which it must let pass, and a text with a planted mistake, which it must report. Nothing is
written to disk.

Run:  python -I -B test_check_helper_files.py
Output: one line per test: id | what is tested | expected | got | pass or FAIL. Exit code 1 if any test fails.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("check_helper_files", HERE / "check_helper_files.py")
checker = importlib.util.module_from_spec(spec)
sys.modules["check_helper_files"] = checker
spec.loader.exec_module(checker)

EVIDENCE = "The goal is to model the drivers or share price:\n  company profitability   and economic conditions."
ROW = "| {number} | 12:00 | {who} | action | {weight} | simulated entry | {rests} |"


def main() -> int:
    failures = 0
    tests = 0

    def report(test_id: str, what: str, expected, got) -> None:
        nonlocal failures, tests
        tests += 1
        ok = expected == got
        failures += 0 if ok else 1
        print(f"{test_id} | {what} | expected {expected} | got {got} | {'pass' if ok else 'FAIL'}")

    report("C1.1", "a passage quoted word for word is found", [], checker.quotes_not_in_evidence("You wrote “drivers or share price”.", EVIDENCE))
    report("C1.2", "a planted misquotation of one word is reported", ["drivers of share price"], checker.quotes_not_in_evidence("You wrote “drivers of share price”.", EVIDENCE))
    report("C1.3", "line breaks and runs of blanks in the evidence do not matter", [], checker.quotes_not_in_evidence("“share price: company profitability and economic conditions.”", EVIDENCE))
    report("C1.4", "text in straight quotation marks is not checked", [], checker.quotes_not_in_evidence('The AI wrote "something else".', EVIDENCE))
    report("C1.5", "a passage listed as the AI's words quoted in error is left out; another misquotation is still reported", ["drivers of share price"], checker.quotes_not_in_evidence("The box asked “Which way now?” and you wrote “drivers of share price”.", EVIDENCE, ("Which way now?",)))

    good_rows = "\n".join([ROW.format(number=1, who="You", weight="A", rests=""), ROW.format(number=2, who="AI", weight="C", rests="1"), ROW.format(number=3, who="AI", weight="C", rests="1, 2")])
    rows = checker.record_rows(good_rows)
    report("C2.1", "three rows are read", 3, len(rows))
    report("C2.2", "rows numbered 1, 2, 3 have no gap", [], checker.numbering_gaps(rows))
    report("C2.3", "the tally counts by who and weight", {("You", "A"): 1, ("AI", "C"): 2}, checker.tally(rows))
    gap_rows = checker.record_rows("\n".join([ROW.format(number=1, who="You", weight="A", rests=""), ROW.format(number=3, who="AI", weight="C", rests="1")]))
    report("C2.4", "a planted gap in the numbering is reported", [2], checker.numbering_gaps(gap_rows))
    forward_rows = checker.record_rows("\n".join([ROW.format(number=1, who="You", weight="A", rests="2"), ROW.format(number=2, who="AI", weight="C", rests="1")]))
    report("C2.5", "a planted 'rests on' that names a later entry is reported", [(1, 2)], checker.bad_references(forward_rows))
    dated_rows = checker.record_rows("\n".join([ROW.format(number=1, who="You", weight="A", rests=""), ROW.format(number=2, who="AI", weight="C", rests="the student's message of 2026-11-26; 1")]))
    report("C2.6", "a date in 'rests on' is not read as an entry number", [], checker.bad_references(dated_rows))

    report("C3.1", "300 words below the line are counted as 300", 300, checker.words_below_line("title words above\n\n---\n\n" + " ".join(["word"] * 300)))
    report("C3.2", "a planted 301st word is counted", 301, checker.words_below_line("title\n\n---\n\n" + " ".join(["word"] * 301)))
    report("C3.3", "entry numbers in brackets are read", [18, 21, 23, 25, 32], checker.entry_numbers_in_brackets("screened downloads (18), folders (21 to 23), data in common (25, 32)"))

    full_block = "## S001\n\n" + "\n".join(f"- {name}: simulated" for name in checker.SOURCE_FIELDS) + "\n"
    report("C4.1", "a block with every field has no problem", [], checker.source_problems(checker.source_blocks(full_block)))
    report("C4.2", "a planted missing field is reported", ["S001 lacks the field 'terms'"], checker.source_problems(checker.source_blocks(full_block.replace("- terms: simulated\n", ""))))
    report("C4.3", "a planted gap in the keys is reported", ["S003 stands at position 2", ], checker.source_problems(checker.source_blocks(full_block + full_block.replace("S001", "S003"))))

    index_text = "| Path | What |\n|---|---|\n| `AI-NOTES.md` | simulated |\n| `Log evidence/` | simulated |\n| `tool.py` | simulated | `" + "a" * 64 + "` |\n"
    index = checker.index_rows(index_text)
    report("C5.1", "three rows of the index are read, one with a SHA-256", (3, "a" * 64), (len(index), index[2]["sha256"]))
    report("C5.2", "a folder row covers the files inside it", [], checker.uncovered(["AI-NOTES.md", "Log evidence/one.md", "tool.py"], [row["path"] for row in index]))
    report("C5.3", "a planted file without a row is reported", ["new file.md"], checker.uncovered(["AI-NOTES.md", "new file.md"], [row["path"] for row in index]))

    report("C6", "paths in backticks are picked out; addresses and patterns are not", ["General tools/tool.py", "Log evidence/"], checker.backticked_paths("See `General tools/tool.py` and `Log evidence/`, not `https://example.invalid/a.md` nor `Log evidence/<date>.md` nor `plain words`."))

    print(f"tests | {tests} | failures | {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
