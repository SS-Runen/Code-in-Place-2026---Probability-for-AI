#!/usr/bin/env python3
"""Checks the numbers of `note (written by the AI, 2026-11-30).md` of this folder: against the tables of `compare_orders.py` (run of 13:39 on 2026-11-30), against the queue of the keyed draw as it was written at 13:40, and by computing the chances anew.

Written by the AI (Claude Fable 5.2) on 2026-11-30 (the student's rule on numeric checks, decision record, entry 20).
The state at which the queue of the draw was built is put together again from the queue file itself: every company that the file lists with a place was in the frame then, with the symbols the file names; every other served company with prices on disk now was given then. So the check does not move when more prices are fetched by that queue.
"table": the rows of the note's tables are built here from the tables of the comparison, and each row must stand in the note word for word. "computed here": the chances at each power, computed anew with the functions of `General tools/price_draw.py` on the state put together again; from them the chances of the queue file (compared), the stretch planned, and how unequal the chances are.
`--print-rows` prints the rows of the note's tables as this script builds them (the AI pasted them into the note) and checks nothing. `--plant-error NAME` makes the stated value of that check wrong; `--plant-error-in-rows` changes one digit in every row expected.
It reads tables and writes nothing. Bounds: as the draw's tool. Output: one labelled line per check. Exit code 1 if a check fails.
"""
from __future__ import annotations

import csv
import importlib.util
import re
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
NOTE_PATH = HERE / "note (written by the AI, 2026-11-30).md"
QUEUE = VARIANT / "Processed data" / "Price collection" / "price queue of the keyed draw.tsv"
PLACE = "place_in_the_draw_keyed_fraction_divided_by_chance"
SYMBOLS = 568
PRINT_ROWS = "--print-rows" in sys.argv
NOTE = NOTE_PATH.read_text(encoding="utf-8") if NOTE_PATH.is_file() else ""
PLANT = sys.argv[sys.argv.index("--plant-error") + 1] if "--plant-error" in sys.argv else ""
PLANT_ROWS = "--plant-error-in-rows" in sys.argv
results = []
rows_expected: list[tuple[str, str]] = []


def table(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def check(name: str, stated, found, in_note: str | list[str] = "", source: str = "computed here") -> None:
    if name == PLANT:
        stated = stated + 1 if isinstance(stated, (int, float)) else str(stated) + " (planted)"
    texts = [in_note] if isinstance(in_note, str) else in_note
    missing = [text for text in texts if text and text not in NOTE]
    results.append((name, stated, found, stated == found and not missing, source, missing))


def row(which: str, cells: list) -> None:
    rows_expected.append((which, "| " + " | ".join(str(cell) for cell in cells) + " |"))


def thousands(value) -> str:
    return f"{int(value):,}"


spec = importlib.util.spec_from_file_location("price_draw_for_the_check", VARIANT / "General tools" / "price_draw.py")
draw = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = draw
spec.loader.exec_module(draw)

# ---------------------------------------------------------------- the state at which the queue was built, put together again from the queue file
tool = draw.price_tool()
data = draw.prepared(tool)
queue = table(QUEUE)
placed = {line["company_number"]: line for line in queue if line[PLACE]}
by_id = {unit["id"]: unit for unit in data["given"] + data["frame"]}
frame = [{**by_id[number], "missing": [symbol.strip() for symbol in line["symbols_to_fetch"].split(",") if symbol.strip()]} for number, line in placed.items()]
given = [unit for unit in data["given"] if unit["id"] not in placed]
rows, size = data["rows"], data["size"]
frame_rows, given_rows, costs = [rows[unit["id"]] for unit in frame], [rows[unit["id"]] for unit in given], [len(unit["missing"]) for unit in frame]
check("the state when the queue was built: companies given (prices on disk); companies of the frame; rows of the queue file; rows without a place (no year); positions of a row", (382, 7784, 8181, 397, 99), (len(given), len(frame), len(queue), len(queue) - len(placed), size), ["382", "7,784", "8,181", "397"])

# ---------------------------------------------------------------- the chances at each power, computed anew
for power in (0.5, 1.0, 2.0, 4.0):
    chance, used, moved = draw.chances(frame_rows, costs, given_rows, size, SYMBOLS, power)
    ordered = sorted(chance)
    design_effect = sum(chance) * sum(1.0 / value for value in chance) / len(chance) ** 2
    usa = statistics.fmean(value for value, unit in zip(chance, frame) if unit["home_economy"] == "US")
    elsewhere = statistics.fmean(value for value, unit in zip(chance, frame) if unit["home_economy"] != "US")
    one = statistics.fmean(value for value, cost in zip(chance, costs) if cost == 1)
    more = statistics.fmean(value for value, cost in zip(chance, costs) if cost > 1)
    row("chances by power", [f"{power:g}", f"{ordered[0]:.4f}", f"{ordered[int(0.05 * len(ordered))]:.4f}", f"{ordered[len(ordered) // 2]:.4f}", f"{ordered[int(0.95 * len(ordered))]:.4f}", f"{ordered[-1]:.4f}", sum(1 for value in chance if value < 0.005), sum(1 for value in chance if value > 0.5),
                             f"{design_effect:.2f}", f"{usa:.4f}", f"{elsewhere:.4f}", f"{one:.4f}", f"{more:.4f}"])
    if power == 1.0:
        in_file = [float(placed[unit["id"]]["chance_at_the_symbols_planned"]) for unit in frame]
        check("the chances of the queue file are those computed anew at power 1 (largest difference below 0.00001)", True, max(abs(a - b) for a, b in zip(chance, in_file)) < 1e-5)
        check("the expected symbols and the expected companies of the draw", ("568.0", "514.5"), (f"{sum(value * cost for value, cost in zip(chance, costs)):.1f}", f"{sum(chance):.1f}"), ["514.5"])
        check("rounds until the chances stood still at power 1", 16, used, "16 rounds")
        order = [unit for unit, _chance, _fraction, _place in draw.order_of(frame, chance, draw.seed_text_of_the_master_split())]
        check("the order computed anew is the order of the queue file (the first 2,000 companies)", [line["company_number"] for line in queue[:2000]], [unit["id"] for unit in order[:2000]])
        taken, spent = draw.stretch(order, SYMBOLS)
        check("the stretch planned: symbols; companies; training side; test side; home economies; outside the United States; ended listings; years", (568, 522, 418, 104, 20, 113, 167, 4285),
              (spent, len(taken), sum(1 for unit in taken if unit["side"] == "training"), sum(1 for unit in taken if unit["side"] == "test"), len({unit["home_economy"] for unit in taken}), sum(1 for unit in taken if unit["home_economy"] != "US"),
               sum(1 for unit in taken if unit["listing"] == "ended stock only"), sum(unit["periods"] for unit in taken)), ["522 companies", "418", "104", "4,285"])
        check("companies marked as in the stretch planned in the queue file", 522, sum(1 for line in queue if line["in_the_stretch_planned"] == "yes"))
        check("companies with prices at the end if the whole stretch is fetched: 382 + 522; percent of the 8,563 served companies", (904, "10.6"), (len(given) + len(taken), f"{(len(given) + len(taken)) / 8563 * 100:.1f}"), ["904", "10.6 percent"])
        everyone_rows = [rows[unit["id"]] for unit in given + frame]
        for label, members, weights, stated in (("given", given, [1.0] * len(given), ("77.95", "0.12374")), ("everyone served", given + frame, [1.0] * (len(given) + len(frame)), ("169.68", "0.00762")), ("given and the stretch planned", given + taken, [1.0] * (len(given) + len(taken)), ("103.37", "0.04395"))):
            bits, loss = draw.information_and_loss([rows[unit["id"]] for unit in members], weights, size, everyone_rows)
            check(f"information in bits and loss of the set: {label}", stated, (f"{bits:.2f}", f"{loss:.5f}"), list(stated))
check("symbols that can still be fetched: 143 today and 400 + 25 on 2026-12-01", 568, 143 + 400 + 25, ["143", "400", "568 symbols"])
check("the queue as built against the keyed draw at power 1: loss lower by this percent (1 - 0.04395 / 0.05995); information lower by this percent (1 - 103.37 / 107.23)", ("27", "3.6"), (f"{(1 - 0.04395 / 0.05995) * 100:.0f}", f"{(1 - 103.37 / 107.23) * 100:.1f}"), ["27 percent", "3.6 percent"])
check("the keyed draw at power 1 against the same chance for all: loss lower by this percent (1 - 0.04378 / 0.04746, means of 30 draws); information higher by this percent (103.38 / 99.93 - 1)", ("7.8", "3.5"), (f"{(1 - 0.04378 / 0.04746) * 100:.1f}", f"{(103.38 / 99.93 - 1) * 100:.1f}"), ["7.8 percent", "3.5 percent"])
evidence = " ".join((VARIANT / "Log evidence" / "Your messages word for word (2026-11-30, thirty-first copy, transcript beginning 97b6682f).md").read_text(encoding="utf-8").split())
quoted = re.findall("“([^”]*)”", NOTE)
check("passages in curly quotation marks in the note, and those of them that stand word for word in the copy of the student's messages", (3, 3), (len(quoted), sum(1 for passage in quoted if " ".join(passage.split()) in evidence)))

# ---------------------------------------------------------------- the rows of the note's tables, from the tables of the comparison
names = {"keyed draw, power 0": "keyed draw, power 0 (the same chance for all)", "keyed draw, power 0.5": "keyed draw, power 0.5", "keyed draw, power 1": "keyed draw, power 1 (the order in use)", "keyed draw, power 2": "keyed draw, power 2", "keyed draw, power 4": "keyed draw, power 4",
         "largest information per symbol at every step (no draw)": "largest information at every step (no draw)", "the price queue as built (five features and the count of years)": "the price queue as built", "the price queue with every company counted once": "the price queue with every company counted once"}
for line in table(HERE / "orders of the last fetch - what each would hold.tsv"):
    row("orders", [names[line["order"]], thousands(line["companies_in_the_stretch"]), f"{line['training_side']} / {line['test_side']}", line["outside_the_united_states_in_the_stretch"], line["ended_listings_percent_of_the_stretch"], thousands(line["years_in_the_stretch"]),
                   thousands(line["with_the_given_companies"]), f"{line['with_the_given_home_economies']} ({line['with_the_given_home_economies_with_5_or_more']})", line["with_the_given_information_in_bits"], line["with_the_given_information_percent_of_everyone_served"], line["with_the_given_loss"],
                   line["with_the_given_loss_times_that_of_everyone_served"], line["with_the_given_slope_information_percent_economy_levels"], line["with_the_given_slope_information_percent_economy_and_year_levels"], line["with_the_given_volume_for_a_price_outcome_percent"]])
    row("orders, variance of the measures", [names[line["order"]], line["with_the_given_variance_kept_percent_return_on_assets"], line["with_the_given_variance_kept_percent_return_on_equity"], line["with_the_given_variance_kept_percent_equity_against_total_assets"],
                                             line["with_the_given_variance_kept_percent_free_cash_flow_against_total_assets"], f"{line['with_the_given_smallest_fifth_of_return_on_assets']}, {line['with_the_given_smallest_fifth_of_return_on_equity']}, {line['with_the_given_smallest_fifth_of_equity_against_total_assets']}, {line['with_the_given_smallest_fifth_of_free_cash_flow_against_total_assets']}",
                                             line["with_the_given_levels_present_of_home_economy"]])
for line in table(HERE / "keyed draw - how much a single draw varies.tsv"):
    row("other seed texts", [line["order"].replace("keyed draw, power ", ""), line["information_in_bits_mean"], line["information_in_bits_standard_deviation"], line["loss_mean"], line["loss_standard_deviation"], line["companies_in_the_stretch_mean"], line["outside_the_united_states_mean"],
                             line["information_of_the_draw_with_the_seed_text_of_the_master_split"], line["loss_of_the_draw_with_the_seed_text_of_the_master_split"]])

if PRINT_ROWS:
    before = ""
    for which, text in rows_expected:
        if which != before:
            print(f"\n[{which}]")
            before = which
        print(text)
    sys.exit(0)

for which, text in rows_expected:
    wanted = re.sub(r"(\d)(?=\D*$)", lambda match: str((int(match.group(1)) + 1) % 10), text, count=1) if PLANT_ROWS else text
    results.append((f"row of the note's table \"{which}\": {text[:70]}", "stands in the note", "stands in the note" if wanted in NOTE else "missing", wanted in NOTE, "table or computed here", [] if wanted in NOTE else [wanted]))

failed = 0
for name, stated, found, passed, source, missing in results:
    failed += not passed
    print(f"{'pass' if passed else 'FAIL'} | {source} | {name} | stated {stated} | found {found}" + (f" | not in the note: {missing}" if missing else ""))
print(f"checks {len(results)} | failed {failed} | table rows among them {len(rows_expected)} | note {NOTE_PATH.name}")
sys.exit(1 if failed else 0)
