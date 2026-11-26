#!/usr/bin/env python3
"""Tests of the name rule in `join_statement_files.py`, on made-up names (simulated). Written by the AI (Claude Fable 5.2) on 2026-11-26.

Prints labels and data only. With `--plant-error` one expected value is made wrong, to show that the tests can fail.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from join_statement_files import squash, tie_names  # noqa: E402

PLANT = "--plant-error" in sys.argv
CASES = [
    ("T01", "squash shortens company", squash("Public Service Company of New Mexico"), squash("PUBLIC SERVICE CO OF NEW MEXICO")),
    ("T02", "squash ignores case and signs", squash("KimcoRealtyOpLlc"), squash("KIMCO REALTY OP, LLC")),
    ("T03", "squash drops a leading the and the ending", squash("The Example Power Corporation"), "examplepower"),
    ("T04", "equal name", tie_names(["AlphaPowerCompany"], {"11": ["ALPHA POWER CO"], "12": ["BETA LIGHT CO"]})["AlphaPowerCompany"], ("11", "equal name")),
    ("T05", "an earlier name of the company counts", tie_names(["OldNameInc"], {"11": ["NEW NAME INC", "OLD NAME INC"]})["OldNameInc"], ("11", "equal name")),
    ("T06", "equal after the state mark and the sign are removed", tie_names(["AlphaPowerLightCo"], {"11": ["ALPHA POWER & LIGHT CO /DE/"], "12": ["BETA GAS CO"]})["AlphaPowerLightCo"], ("11", "equal name")),
    ("T07", "a name left over is not tied to the company left over", tie_names(["AlphaPowerCo", "Subsidiaries"], {"11": ["ALPHA POWER CO"], "12": ["GAMMA HOLDINGS LP"]})["Subsidiaries"], ("", "not tied")),
    ("T12", "a name of another company that looks alike is not tied", tie_names(["HawaiiElectricLightCompanyInc"], {"11": ["HAWAIIAN ELECTRIC CO INC"]})["HawaiiElectricLightCompanyInc"], ("", "not tied")),
    ("T13", "ending and state mark removed", tie_names(["DelmarvaPowerandLightCompany"], {"11": ["DELMARVA POWER & LIGHT CO /DE/"], "12": ["BETA GAS CO"]})["DelmarvaPowerandLightCompany"], ("11", "similar name")),
    ("T14", "short form without its ending", tie_names(["EntergyLouisiana"], {"11": ["ENTERGY LOUISIANA, LLC"]})["EntergyLouisiana"], ("11", "equal name")),
    ("T08", "not tied when two are left", tie_names(["Zeta", "Eta"], {"11": ["GAMMA HOLDINGS LP"], "12": ["DELTA TRUST"]})["Zeta"], ("", "not tied")),
    ("T09", "benefit plan", tie_names(["EBP001"], {"11": ["GAMMA HOLDINGS LP"]})["EBP001"], ("", "benefit plan, not a company")),
    ("T10", "no candidates", tie_names(["Zeta"], {})["Zeta"], ("", "not tied")),
    ("T11", "one company number is given once", sorted(n for n, _ in tie_names(["AlphaPowerCo", "AlphaPowerCompany"], {"11": ["ALPHA POWER CO"]}).values()), ["", "11"]),
]
failed = 0
for index, (identifier, what, got, expected) in enumerate(CASES):
    if PLANT and index == 3:
        expected = ("12", "equal name")
    ok = got == expected
    failed += not ok
    print(f"{identifier} | {what} | {got!r} | {expected!r} | {'pass' if ok else 'FAIL'}")
print(f"tests | {len(CASES)} | failed | {failed}")
sys.exit(1 if failed else 0)
