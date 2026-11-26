#!/usr/bin/env python3
"""Tests of search_filing_text_for_commitments.py on made-up reports. Everything here is SIMULATED: the company, the
reports, every amount. No file is read or written.

Written by the AI (Claude Fable 5.2) on 2026-11-25, for the student's orders of entries 205 and 206: commitments must
be found far from the balance sheet, scattered, and behind weak pointers.

The made-up submission has a main report and one exhibit. Its balance sheet stands near the top. Each planted
disclosure tests one way of being caught, and each stands at least 3,000 passages from the balance sheet or in the
exhibit:
  P1  a sentence with weak words only ("obligated to pay ... take-or-pay"), amount in the sentence
  P2  a lead-in sentence with the words and no amount; the amounts stand in the table rows after it
  P3  a table of years and amounts with none of the words, under the heading "Commitments and Contingencies"
  P4  a table with none of the words, in "Note 21. Supplemental information", reached only by the sentence
      "see Note 21" that stands 3,000 passages earlier beside the words "purchase commitments"
  P5  leases "not yet commenced" in the exhibit, another document
  P6  a termination fee (a penalty)
  P7  the revenue side: an amount of customer contracts "not yet been recognized as revenue"
Controls: filler passages with amounts and none of the words must not be caught; a report without any commitment
must give no caught passage; a year in a table row is not an amount.

With --planted-errors each expectation is changed, and every test must then fail; this shows that the tests can fail.

Run:  python -I -B test_search_filing_text_for_commitments.py [--planted-errors]
Output: id | what | expected | got | pass or FAIL. Exit code 1 if a test fails (without --planted-errors) or if a
planted error is not detected (with it).
"""
from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def filler(count: int, start: int) -> str:
    """Passages that hold amounts and none of the words of any family (SIMULATED)."""
    return "\n".join(f"<p>In region {start + number} our revenue was $ {100 + number} million and our headcount grew.</p>" for number in range(count))


def simulated_submission() -> str:
    main = ("<DOCUMENT>\n<TYPE>10-K\n<TEXT>\n"
            "<p>SIMULATED COMPANY INC. Annual report. All amounts in millions.</p>\n"
            "<p>For information on our purchase commitments see Note 21.</p>\n"
            "<table><tr><td>Total assets</td><td>50,000</td><td>45,000</td></tr>"
            "<tr><td>Total liabilities and stockholders' equity</td><td>50,000</td><td>45,000</td></tr></table>\n"
            + filler(3000, 0) +
            "\n<p>Note 17. Other matters</p>\n"
            "<p>Under agreements with two suppliers we are obligated to pay minimum amounts of $4.2 billion through 2031 on a take-or-pay basis.</p>\n"
            + filler(200, 3000) +
            "\n<p>Note 18. Energy</p>\n"
            "<p>We have entered into non-cancelable agreements to purchase power, with minimum payments as follows:</p>\n"
            "<table><tr><td>2027</td><td>1,111</td></tr><tr><td>2028</td><td>2,222</td></tr><tr><td>Thereafter</td><td>7,777</td></tr></table>\n"
            + filler(200, 3200) +
            "\n<p>Note 19. Commitments and Contingencies</p>\n"
            "<table><tr><td>2027</td><td>3,141</td></tr><tr><td>2028</td><td>2,718</td></tr><tr><td>Total</td><td>5,859</td></tr></table>\n"
            "<p>Note 20. Segments</p>\n"
            "<table><tr><td>Cloud revenue</td><td>9,876</td></tr></table>\n"
            + filler(200, 3400) +
            "\n<p>Note 21. Supplemental information</p>\n"
            "<table><tr><td>Data center construction, 2027</td><td>6,543</td></tr><tr><td>Servers, 2028</td><td>4,321</td></tr></table>\n"
            "<p>Note 22. Subsequent events</p>\n"
            "<p>In February we paid a dividend of $ 77 million.</p>\n"
            "<p>Customer contracts hold $12.3 billion that has not yet been recognized as revenue.</p>\n"
            "<p>If we end the capacity agreement before 2030 we must pay a termination fee of $ 50 million.</p>\n"
            "</TEXT>\n</DOCUMENT>\n")
    exhibit = ("<DOCUMENT>\n<TYPE>EX-99.1\n<TEXT>\n"
               "<p>Supplemental schedule.</p>\n"
               "<p>We have signed leases for data centers that have not yet commenced, with total payments of $1.5 billion.</p>\n"
               "</TEXT>\n</DOCUMENT>\n")
    picture = "<DOCUMENT>\n<TYPE>GRAPHIC\n<TEXT>\nbegin 644 logo.jpg\nM_]C_X  purchase obligations $ 9 billion\n</TEXT>\n</DOCUMENT>\n"
    return main + exhibit + picture


def simulated_submission_without_commitments() -> str:
    return ("<DOCUMENT>\n<TYPE>10-K\n<TEXT>\n<p>SIMULATED QUIET COMPANY. Annual report.</p>\n"
            "<table><tr><td>Total assets</td><td>1,000</td></tr></table>\n" + filler(500, 0) + "\n</TEXT>\n</DOCUMENT>\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--planted-errors", action="store_true")
    arguments = parser.parse_args()
    tool = load("search_filing_text_for_commitments")
    rows = tool.search_submission(simulated_submission())
    quiet_rows = tool.search_submission(simulated_submission_without_commitments())
    failures = tests = 0

    def holding(amount: str) -> list[dict]:
        return [row for row in rows if amount in row["amounts"]]

    def ways(amount: str) -> str:
        return "; ".join(sorted({way for row in holding(amount) for way in row["caught_by"].split("; ")}))

    def distance(amount: str):
        found = holding(amount)
        return found[0]["distance_from_balance_sheet"] if found else None

    def report(test_id: str, what: str, expected, got) -> None:
        nonlocal failures, tests
        tests += 1
        if arguments.planted_errors:
            expected = (not expected) if isinstance(expected, bool) else (expected + 1 if isinstance(expected, int) else str(expected) + " (spoiled)")
        passed = expected == got
        failures += not passed
        print(f"{test_id} | {what} | {expected} | {got} | {'pass' if passed else 'FAIL'}")

    report("T1.1", "P1 weak words, amount in the sentence: caught", True, bool(holding("$4.2 billion")))
    report("T1.2", "P1 way", "words and amount", ways("$4.2 billion"))
    report("T1.3", "P1 is at least 3,000 passages from the balance sheet", True, isinstance(distance("$4.2 billion"), int) and distance("$4.2 billion") >= 3000)
    report("T2.1", "P2 table rows after a lead-in sentence: all three rows caught", 3, sum(bool(holding(amount)) for amount in ("1,111", "2,222", "7,777")))
    report("T2.2", "P2 way", "words, amount follows", ways("7,777"))
    report("T3.1", "P3 table under the heading 'Commitments and Contingencies': all three rows caught", 3, sum(bool(holding(amount)) for amount in ("3,141", "2,718", "5,859")))
    report("T3.2", "P3 way holds 'under a heading'", True, "under a heading" in ways("5,859"))
    report("T3.3", "the table of the next note (segments, 9,876) is not caught", False, bool(holding("9,876")))
    report("T4.1", "P4 table reached only by 'see Note 21': both rows caught", 2, sum(bool(holding(amount)) for amount in ("6,543", "4,321")))
    report("T4.2", "P4 way", "by pointer to note 21", ways("6,543"))
    report("T4.3", "P4 family comes from the pointing sentence", "purchase and spending commitments", "; ".join(sorted({row["family"] for row in holding("6,543")})))
    report("T4.4", "P4 is at least 3,000 passages from the balance sheet", True, isinstance(distance("6,543"), int) and distance("6,543") >= 3000)
    report("T4.5", "the dividend in the note after the pointed note ($ 77 million) is not caught", False, bool(holding("$ 77 million")))
    report("T5.1", "P5 leases not yet commenced, in the exhibit: caught", True, bool(holding("$1.5 billion")))
    report("T5.2", "P5 distance says 'other document'", "other document", distance("$1.5 billion"))
    report("T5.3", "P5 family", "lease commitments", "; ".join(sorted({row["family"] for row in holding("$1.5 billion")})))
    report("T6.1", "P6 termination fee: caught", True, bool(holding("$ 50 million")))
    report("T6.2", "P6 family", "penalties and contingencies", "; ".join(sorted({row["family"] for row in holding("$ 50 million")})))
    report("T6.3", "P7 revenue side, contracted revenue not yet recognized: caught", True, bool(holding("$12.3 billion")))
    report("T6.4", "P7 family", "revenue and receipts under contract, not yet recognized", "; ".join(sorted({row["family"] for row in holding("$12.3 billion")})))
    report("T7.1", "filler passages (amounts, none of the words) caught", 0, sum(1 for row in rows if "In region" in row["text"]))
    report("T7.2", "a report without commitments: caught passages", 0, len(quiet_rows))
    report("T7.3", "the picture document is not read ('$ 9 billion' caught)", False, bool(holding("$ 9 billion")))
    report("T7.4", "years of the tables are not amounts ('2027' among amounts)", 0, sum(1 for row in rows if "2027" in row["amounts"].split(" | ")))
    report("T8.1", "tagged 4,200,000,000 is held by '$4.2 billion'", True, tool.amount_is_held(4_200_000_000.0, ["$4.2 billion"]))
    report("T8.2", "tagged 5,859,000,000 is held by table number '5,859' (millions)", True, tool.amount_is_held(5_859_000_000.0, ["5,859"]))
    report("T8.3", "tagged 5,860,000,000 is not held by '5,859'", False, tool.amount_is_held(5_860_000_000.0, ["5,859"]))
    report("T8.4", "tagged 4,249,000,000 is held by '$4.2 billion' (rounding of the written number)", True, tool.amount_is_held(4_249_000_000.0, ["$4.2 billion"]))
    report("T8.5", "tagged 4,300,000,000 is not held by '$4.2 billion'", False, tool.amount_is_held(4_300_000_000.0, ["$4.2 billion"]))
    if arguments.planted_errors:
        print(f"planted errors | {tests} | not detected | {tests - failures}")
        return 1 if tests != failures else 0
    print(f"tests | {tests} | failures | {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
