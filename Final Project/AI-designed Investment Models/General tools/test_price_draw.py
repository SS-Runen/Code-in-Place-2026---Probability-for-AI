#!/usr/bin/env python3
"""Tests of `price_draw.py` on made-up inputs (SIMULATED; no value comes from a downloaded file, no request is made, no project table is read or written). Written by the AI (Claude Fable 5.2) on 2026-11-30.

The run of the price loop is played through with the limit functions of `price_collection.py` on a made-up log of requests.
Prints labels and data only: one line per test with the expected and the found value. With `--plant-error` one expected value is made wrong, to show that the tests can fail. Exit code 1 if a test fails.
"""
import math
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import price_draw as D  # noqa: E402

PLANT = "--plant-error" in sys.argv
results = []


def test(name: str, expected, found) -> None:
    results.append((name, expected, found, expected == found))


def close(first: float, second: float, tolerance: float) -> bool:
    return abs(first - second) <= tolerance


# ---- small pure functions
test("T01 band of years for 0, 1, 2, 3, 5, 6, 10, 11 and 16 years", (D.NO_YEAR, "1 to 2 years", "1 to 2 years", "3 to 5 years", "3 to 5 years", "6 to 10 years", "6 to 10 years", "11 years or more", "11 years or more"), tuple(D.year_band(years) for years in (0, 1, 2, 3, 5, 6, 10, 11, 16)))
test("T02 cut points of the numbers 1 to 10, and the fifths of 0, 3, 5, 9, 10 and of no value", ([3, 5, 7, 9], ("1st fifth", "2nd fifth", "3rd fifth", "5th fifth", "5th fifth", D.NO_VALUE)), (D.cut_points(list(range(1, 11))), tuple(D.fifth_of(value, [3, 5, 7, 9]) for value in (0, 3, 5, 9, 10, None))))
fraction, again, other = D.keyed_fraction("seed", "100"), D.keyed_fraction("seed", "100"), D.keyed_fraction("another seed", "100")
test("T03 keyed fraction: the same seed text and company give the same number in [0, 1); another seed text gives another", (True, True, True), (fraction == again, 0.0 <= fraction < 1.0, fraction != other))
with tempfile.TemporaryDirectory() as folder:
    register = Path(folder) / "Split register.md"
    register.write_text("# Split register\n\n| Split | Made | Unit | Stratum | Share | Seed text | Units |\n|---|---|---|---|---|---|---|\n| trial | 2026-01-01 | u | s | 1/5 | not this one | 3 |\n| master | 2026-01-02 | u | s | 1/5 | the made-up seed | 3 |\n", encoding="utf-8")
    test("T04 the seed text of the split named master is read from its line of the register", "the made-up seed", D.seed_text_of_the_master_split(register))
levels = [[("size", "small"), ("kind", "bank")], [("size", "large"), ("kind", "bank")]]
place = D.positions(levels)
test("T05 positions of the levels in sorted order from 1, and the row of a company", ({("kind", "bank"): 1, ("size", "large"): 2, ("size", "small"): 3}, [0, 3, 1]), (place, D.row_of(levels[0], place)))

# ---- the matrix functions
matrix = [[4.0, 1.0, 0.0], [1.0, 3.0, 1.0], [0.0, 1.0, 2.0]]
inverse, log_determinant = D.invert(matrix)
product = [[sum(matrix[i][k] * inverse[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
test("T06 inverse of a made-up matrix: the product with the matrix is the unit matrix; the logarithm of the determinant is log 18", (True, True), (all(close(product[i][j], 1.0 if i == j else 0.0, 1e-12) for i in range(3) for j in range(3)), close(log_determinant, math.log(18.0), 1e-12)))
test("T07 leverage of the row with ones at positions 0 and 2 of the unit matrix times 2", 1.0, D.leverage([0, 2], [[0.5 if i == j else 0.0 for j in range(3)] for i in range(3)]))
test("T08 the scale s with min(1, s * score) * cost summing to the symbols: scores 1, 1, 2, costs 1, 2, 1, symbols 2 give 0.4; symbols at or above all costs give infinity", (True, math.inf), (close(D.scale_for([1.0, 1.0, 2.0], [1, 2, 1], 2.0), 0.4, 1e-9), D.scale_for([1.0, 1.0, 2.0], [1, 2, 1], 4.0)))
bits, loss = D.information_and_loss([[0]] * 7, [1.0] * 7, 1, [[0]])
test("T09 information and loss with the constant alone and 7 companies: log2((0.01 + 7) / 0.01) / 2 bits and 1 / 7.01", (True, True), (close(bits, math.log2(7.01 / 0.01) / 2.0, 1e-9), close(loss, 1.0 / 7.01, 1e-12)))

# ---- the chances
sizes = {"a": 400, "b": 100, "c": 25}
place = D.positions([[("level", name)] for name in sizes])
frame_rows = [D.row_of([("level", name)], place) for name, count in sizes.items() for _company in range(count)]
names = [name for name, count in sizes.items() for _company in range(count)]
equal, _used, _moved = D.chances(frame_rows, [1] * len(frame_rows), [], len(place) + 1, 60, power=0.0)
test("T10 power 0: every company has the same chance, the symbols divided by all costs", (True, True), (len(set(equal)) == 1, close(equal[0], 60 / 525, 1e-12)))
chance, used, moved = D.chances(frame_rows, [1] * len(frame_rows), [], len(place) + 1, 60, power=1.0, ridge=0.001)
expected = {name: sum(value for value, own in zip(chance, names) if own == name) for name in sizes}
test("T11 power 1, one feature with levels of 400, 100 and 25 companies and a small ridge: the expected numbers sum to the 60 symbols and stand about as 4 : 2 : 1, the square roots of the sizes (each ratio within 5 percent of 2)",
     (True, True, True, True), (close(sum(expected.values()), 60.0, 1e-6), close(expected["a"] / expected["b"], 2.0, 0.1), close(expected["b"] / expected["c"], 2.0, 0.1), moved < D.STILL))
costly, _used, _moved = D.chances(frame_rows, [2 if index % 2 else 1 for index in range(len(frame_rows))], [], len(place) + 1, 60, power=1.0, ridge=0.001)
test("T12 power 1 with costs of 1 and 2 symbols: the expected symbols are the 60 allowed, and a company with two symbols has half the chance of one with one symbol at the same level", (True, True), (close(sum(value * (2 if index % 2 else 1) for index, value in enumerate(costly)), 60.0, 1e-6), close(costly[1] / costly[0], 0.5, 1e-6)))
given_rows = [D.row_of([("level", "c")], place)] * 20
with_given, _used, _moved = D.chances(frame_rows, [1] * len(frame_rows), given_rows, len(place) + 1, 60, power=1.0, ridge=0.001)
test("T13 with 20 companies of level c given, a company of level c has a lower chance than without them, and one of level a a higher chance", (True, True), (with_given[-1] < chance[-1], with_given[0] > chance[0]))

# ---- the order and the stretch
units = [{"id": str(number), "missing": [f"S{number}"] if number != 3 else ["S3", "S3B"]} for number in range(1, 7)]
ordered = D.order_of(units, [0.5, 0.5, 0.5, 0.5, 0.0, 0.25], "seed")
places = [fraction / value if value > 0 else math.inf for _unit, value, fraction, _place in ordered]
test("T14 the order: every company once, places u / p not falling, the company without a chance last, and the same order at a second call", (6, True, "5", True),
     (len({unit["id"] for unit, _chance, _fraction, _place in ordered}), places == sorted(places), ordered[-1][0]["id"], [unit["id"] for unit, *_rest in ordered] == [unit["id"] for unit, *_rest in D.order_of(units, [0.5, 0.5, 0.5, 0.5, 0.0, 0.25], "seed")]))
taken, spent = D.stretch([units[0], units[2], units[1], units[3]], 3)
test("T15 the stretch that fits 3 symbols of the order 1, 3 (two symbols), 2, 4: companies 1 and 3, and it stops at the first company that does not fit", (["1", "3"], 3), ([unit["id"] for unit in taken], spent))

# ---- a run played through with the price tool's own limit functions
tool = D.price_tool()
start = time.mktime((2026, 12, 10, 12, 0, 0, 0, 0, -1))
made, batches = D.simulate_run(tool, "Tiingo", [], start, 8.0, 10 ** 6, 3.5)
test("T16 eight hours with an empty log of requests in the middle of a month: 8 batches of 50 at the first provider", (400, 8, [50] * 8), (made, len(batches), [count for _moment, count in batches]))
history = [(start - 86400 * 3, f"made-up {number}", True) for number in range(480)]
made, batches = D.simulate_run(tool, "Tiingo", history, start, 8.0, 10 ** 6, 3.5)
test("T17 the same with 480 symbols asked for earlier in the month: the month's 500 leave 20", (20, [20]), (made, [count for _moment, count in batches]))
made, batches = D.simulate_run(tool, "Alpha Vantage", [], start, 8.0, 10 ** 6, 3.5)
test("T18 the second provider in eight hours with an empty log: one batch of 25", (25, [25]), (made, [count for _moment, count in batches]))
queue = [{"rank": 1, "company_number": "1", "symbols_to_fetch": "AAA", tool.CURRENT_COLUMN: ""}, {"rank": 2, "company_number": "2", "symbols_to_fetch": "BBB, BBC", tool.CURRENT_COLUMN: "BBB"}, {"rank": 3, "company_number": "3", "symbols_to_fetch": "CCC", tool.CURRENT_COLUMN: "CCC"}]
test("T19 the price tool's rule for the second provider with nothing kept back: the next current symbols of the queue, none that is on disk", [("2", "2", "BBB"), ("3", "3", "CCC")], tool.symbols_for_second_provider(queue, {"AAA"}, set()))

failed = 0
for index, (name, expected, found, passed) in enumerate(results):
    if PLANT and index == 0:
        expected, passed = "planted", False
    failed += not passed
    print(f"{name} | {expected} | {found} | {'pass' if passed else 'FAIL'}")
print(f"tests | {len(results)} | failed | {failed}")
sys.exit(1 if failed else 0)
