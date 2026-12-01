#!/usr/bin/env python3
"""Tests of the pure functions of `order_by_information_gain.py`, on made-up numbers. Written by the AI (Claude Opus 5.5) on 2026-12-01 (decision record, entry 477).

Prints labels and data only. With `--plant-error` one expected value is made wrong, to show that the tests can fail.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from order_by_information_gain import STATES, bits_of, keyed_fraction, leverage_with_unknown_levels, ordered, price_state_of  # noqa: E402

PLANT = "--plant-error" in sys.argv
PLACE = {("economy", "US"): 1, ("economy", "CA"): 2}
INVERSE = [[0.5, 0.0, 0.0], [0.0, 0.25, 0.0], [0.0, 0.0, 0.125]]   # the inverse of a diagonal matrix with 2, 4 and 8
ROWS = [{"company_number": "1", "price_state": STATES[3], "values_missing": "3", "information_bits": "0.9", "keyed_fraction": "0.1"},
        {"company_number": "2", "price_state": STATES[0], "values_missing": "2", "information_bits": "0.1", "keyed_fraction": "0.9"},
        {"company_number": "3", "price_state": STATES[0], "values_missing": "3", "information_bits": "0.1", "keyed_fraction": "0.5"},
        {"company_number": "4", "price_state": STATES[0], "values_missing": "3", "information_bits": "0.2", "keyed_fraction": "0.7"},
        {"company_number": "5", "price_state": STATES[0], "values_missing": "3", "information_bits": "", "keyed_fraction": "0.0"},
        {"company_number": "6", "price_state": STATES[0], "values_missing": "3", "information_bits": "0.1", "keyed_fraction": "0.2"}]
CASES = [
    ("G01", "a company with prices on disk is in the first state, whatever else holds", price_state_of("7", {"7"}, {"7"}, {"7"}), STATES[0]),
    ("G02", "the stretch of the next run comes before the rest of the queue", (price_state_of("7", set(), {"7"}, {"7"}), price_state_of("7", set(), set(), {"7"})), (STATES[1], STATES[2])),
    ("G03", "a company outside the queue", price_state_of("7", set(), set(), set()), STATES[3]),
    ("G04", "leverage of known levels: constant and one level, x' A x", leverage_with_unknown_levels([("economy", "US")], PLACE, INVERSE, 8.0), 0.75),
    ("G05", "a level held by no company adds 1 / ridge", leverage_with_unknown_levels([("economy", "US"), ("industry", "mining")], PLACE, INVERSE, 8.0), 0.875),
    ("G06", "bits of a leverage of 3: log2(4) / 2", bits_of(3.0), 1.0),
    ("G07", "the keyed fraction depends on the name of the order", keyed_fraction("seed", "order a", "1") != keyed_fraction("seed", "order b", "1"), True),
    ("G08", "the keyed fraction lies in [0, 1)", 0.0 <= keyed_fraction("seed", "order a", "1") < 1.0, True),
    ("G09", "order: state, then more values missing, then more bits, then the keyed fraction; no bits last within its group", [row["company_number"] for row in ordered(ROWS)], ["4", "6", "3", "5", "2", "1"]),
    ("G10", "bits are 0 for a leverage of 0", math.isclose(bits_of(0.0), 0.0), True),
]
failed = 0
for identifier, what, got, expected in CASES:
    if PLANT and identifier == "G09":
        expected = ["6", "4", "3", "5", "2", "1"]
    ok = got == expected
    failed += not ok
    print(f"{identifier} | {what} | {got!r} | {expected!r} | {'pass' if ok else 'FAIL'}")
print(f"tests | {len(CASES)} | failed | {failed}")
sys.exit(1 if failed else 0)
