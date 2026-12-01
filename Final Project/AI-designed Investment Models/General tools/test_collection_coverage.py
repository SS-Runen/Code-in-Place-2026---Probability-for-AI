#!/usr/bin/env python3
"""Tests of `collection_coverage.py` on made-up inputs (SIMULATED; no value comes from a downloaded file). Written by the AI (Claude Fable 5.2) on 2026-11-27.

Prints labels and data only. With `--plant-error` one expected value is made wrong, to show that the tests can fail.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import collection_coverage as C  # noqa: E402

PLANT = "--plant-error" in sys.argv
FULL = {"household income": "quarter", "output": "quarter", "consumer spending": "quarter", "prices": "month", "publication dates: output": "editions", "publication dates: prices": "editions"}
without = lambda *families: {family: clock for family, clock in FULL.items() if family not in families}
IMF_FULL = {"government_debt_years": 16, "private_debt_years": 15, "gdp_quarters": 64, "consumption_quarters": 64, "price_months": 192}
READINGS = [
    {"family": "prices", "frequency": "month", "key_areas_present": "AA BB"},
    {"family": "output", "frequency": "year", "key_areas_present": "AA"},
    {"family": "output", "frequency": "quarter and year", "key_areas_present": "AA"},
    {"family": "publication dates: output", "frequency": "quarter", "key_areas_present": "BB"},
]
CASES = [
    ("V01", "no home economy", C.tier_of("", 64, 64, 14, FULL), "U"),
    ("V02", "everything known", C.tier_of("AA", 64, 64, 14, FULL), "A"),
    ("V03", "the United States is in A through its own accounts", C.tier_of("US", 0, 0, 0, {}), "A"),
    ("V04", "no household income by the quarter", C.tier_of("AA", 64, 64, 14, without("household income")), "B"),
    ("V05", "government debt series too short", C.tier_of("AA", 47, 64, 14, FULL), "B"),
    ("V06", "no publication dates for prices", C.tier_of("AA", 64, 64, 14, without("publication dates: prices")), "B"),
    ("V07", "no output by the quarter", C.tier_of("AA", 64, 64, 14, without("output")), "C"),
    ("V08", "output by the year only", C.tier_of("AA", 64, 64, 14, {**FULL, "output": "year"}), "C"),
    ("V09", "prices by the quarter only, private debt on disk", C.tier_of("AA", 64, 64, 14, {**FULL, "prices": "quarter"}), "D"),
    ("V10", "private debt series too short, yearly series on disk", C.tier_of("AA", 64, 47, 10, FULL), "D"),
    ("V11", "nine yearly indicators only", C.tier_of("AA", 0, 0, 9, FULL), "E"),
    ("V12", "exactly 48 quarters are enough", C.tier_of("AA", 48, 48, 0, FULL), "A"),
    ("V13", "the student's rule: A, B and C are covered; D, E and no home economy are not", [C.covered(tier) for tier in "ABCDEU"], [True, True, True, False, False, False]),
    ("V14", "reason of a tier outside coverage", (C.reason("D"), C.reason("U"), C.reason("B")), ("tier D: yearly series only", "no home economy", "in coverage")),
    ("V15", "finest clock per area and family; publication dates are editions", C.finest_reading(READINGS), {"AA": {"prices": "month", "output": "quarter"}, "BB": {"prices": "month", "publication dates: output": "editions"}}),
    ("V16", "every tier has a meaning", sorted(C.TIERS), ["A", "B", "C", "D", "E", "U"]),
    # added 2026-11-27 for the student's decision of 15:59 (decision record, entry 394): the rule on companies
    ("V17", "group of a company from its data path and the state of its request",
     [C.group_of("tagged facts, profit by fiscal year", False, False), C.group_of("report text", True, True), C.group_of("report text", False, True), C.group_of("report text", True, False), C.group_of("report text", False, False),
      C.group_of("tagged facts, no profit by fiscal year", False, False), C.group_of("statement files only", False, False), C.group_of("none of these", False, False)],
     [C.GROUP_PROFIT, C.GROUP_TEXT_AGENT, C.GROUP_TEXT_AGENT, C.GROUP_TEXT_WAITING, C.GROUP_TEXT_NO_REQUEST, C.GROUP_NO_PROFIT, C.GROUP_STATEMENTS, C.GROUP_NONE]),
    ("V18", "profit figure: the profit table, or a net income in the run for a report that was read",
     [C.has_profit_figure(C.GROUP_PROFIT, False), C.has_profit_figure(C.GROUP_TEXT_AGENT, True), C.has_profit_figure(C.GROUP_TEXT_AGENT, False), C.has_profit_figure(C.GROUP_TEXT_NO_REQUEST, True),
      C.has_profit_figure(C.GROUP_TEXT_WAITING, True), C.has_profit_figure(C.GROUP_NO_PROFIT, True), C.has_profit_figure(C.GROUP_STATEMENTS, True)],
     [True, True, False, True, False, False, False]),
    ("V19", "a company is covered only if the tier is covered, it was processed and it has a profit figure",
     [C.company_covered("A", C.GROUP_PROFIT, True), C.company_covered("C", C.GROUP_TEXT_AGENT, True), C.company_covered("D", C.GROUP_PROFIT, True), C.company_covered("U", C.GROUP_PROFIT, True),
      C.company_covered("A", C.GROUP_TEXT_WAITING, False), C.company_covered("A", C.GROUP_TEXT_WAITING, True), C.company_covered("B", C.GROUP_NO_PROFIT, False), C.company_covered("A", C.GROUP_TEXT_AGENT, False), C.company_covered("A", C.GROUP_NONE, False)],
     [True, True, False, False, False, False, False, False, False]),
    ("V20", "the reason names the first condition that fails",
     (C.company_reason("A", C.GROUP_PROFIT, True), C.company_reason("D", C.GROUP_PROFIT, True), C.company_reason("A", C.GROUP_TEXT_WAITING, False), C.company_reason("B", C.GROUP_NO_PROFIT, False)),
     ("in coverage", "tier D: yearly series only", "not processed when the list was limited (entry 394): report text, waiting for an agent read", "processed, no profit figure (entry 394): tagged facts, no profit by fiscal year")),
    ("V21", "an economy is covered if its tier is covered and it has a covered company", [C.economy_covered("A", 3), C.economy_covered("A", 0), C.economy_covered("D", 3)], [True, False, False]),
    ("V22", "reason of an economy", (C.economy_reason("A", 3), C.economy_reason("A", 0), C.economy_reason("E", 2)), ("in coverage", "tier A is covered, but none of its companies is (entry 394)", "tier E: less than yearly series")),
    ("V23", "members that leave and enter when the covered set changes", C.set_change({"1", "2", "3"}, {"2", "3", "4"}), ({"1"}, {"4"})),
    ("V24", "the groups that count as processed leave out the waiting ones and those without data", [group in C.PROCESSED_GROUPS for group in C.GROUPS], [True, True, True, True, True, False, False]),
    # added 2026-11-30 for the student's decision of 09:57 (decision record, entry 413): the IMF's yearly debt series may stand in for the BIS's quarterly one in tiers B and C
    ("V25", "no BIS series of private debt; the IMF has both yearly debt series, both quarterly series and monthly prices", C.tier_of("AA", 0, 0, 14, {}, IMF_FULL), "B"),
    ("V26", "the same, with too few quarters of consumption, or of GDP: prices by the month and yearly debt are left", [C.tier_of("AA", 0, 0, 14, {}, {**IMF_FULL, "consumption_quarters": 47}), C.tier_of("AA", 0, 0, 14, {}, {**IMF_FULL, "gdp_quarters": 0})], ["C", "C"]),
    ("V27", "one of the two debt series too short, or prices by the month too short: the IMF's series do not stand in",
     [C.tier_of("AA", 0, 0, 14, {}, {**IMF_FULL, "private_debt_years": 11}), C.tier_of("AA", 0, 0, 14, {}, {**IMF_FULL, "government_debt_years": 11}), C.tier_of("AA", 0, 0, 14, {}, {**IMF_FULL, "price_months": 143}), C.tier_of("AA", 0, 0, 9, {}, {})], ["D", "D", "D", "E"]),
    ("V28", "exactly 12 years, 48 quarters and 144 months are enough", C.tier_of("AA", 0, 0, 0, {}, {"government_debt_years": 12, "private_debt_years": 12, "gdp_quarters": 48, "consumption_quarters": 48, "price_months": 144}), "B"),
    ("V29", "the IMF's series never lift an economy into tier A, and change nothing for an economy that has the BIS's series",
     [C.tier_of("AA", 0, 0, 14, FULL, IMF_FULL), C.tier_of("AA", 64, 64, 14, FULL, {}), C.tier_of("AA", 64, 64, 14, without("output"), IMF_FULL), C.tier_of("AA", 64, 64, 14, {**FULL, "prices": "quarter"}, IMF_FULL)], ["B", "A", "C", "D"]),
    ("V30", "which debt series stands behind a tier", [C.debt_basis("AA", "B", 64), C.debt_basis("AA", "C", 0), C.debt_basis("US", "A", 0), C.debt_basis("AA", "D", 0)], [C.BASIS_BIS, C.BASIS_IMF, C.BASIS_OWN, ""]),
    # added 2026-11-30 for the student's order of 20:48 (decision record, entry 459): a company in the list of companies left out is not covered
    ("V31", "a company of the list is not covered, whatever else holds; without the list nothing changes",
     [C.company_covered("A", C.GROUP_PROFIT, True, True), C.company_covered("A", C.GROUP_PROFIT, True, False), C.company_covered("A", C.GROUP_PROFIT, True), C.company_covered("D", C.GROUP_PROFIT, True, True)], [False, True, True, False]),
    ("V32", "the reason of a company of the list names its rule; an earlier condition that fails is still named first",
     (C.company_reason("A", C.GROUP_PROFIT, True, "R1 some rule"), C.company_reason("D", C.GROUP_PROFIT, True, "R1 some rule"), C.company_reason("A", C.GROUP_NO_PROFIT, False, "R1 some rule"), C.company_reason("A", C.GROUP_PROFIT, True, "")),
     ("left out at the student's order (entries 459, 461 and 465): R1 some rule", "tier D: yearly series only", "processed, no profit figure (entry 394): tagged facts, no profit by fiscal year", "in coverage")),
]
failed = 0
for index, (identifier, what, got, expected) in enumerate(CASES):
    if PLANT and index == 3:
        expected = "A"
    ok = got == expected
    failed += not ok
    print(f"{identifier} | {what} | {got!r} | {expected!r} | {'pass' if ok else 'FAIL'}")
print(f"tests | {len(CASES)} | failed | {failed}")
sys.exit(1 if failed else 0)
