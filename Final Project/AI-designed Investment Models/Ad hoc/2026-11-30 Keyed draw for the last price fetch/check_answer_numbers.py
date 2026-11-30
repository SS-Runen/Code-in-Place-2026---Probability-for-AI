#!/usr/bin/env python3
"""Checks the numbers of `answer on how the spread was measured (written by the AI, 2026-11-30).md` of this folder against the five tables of `repeated_draws_and_other_measures.py`, against the copy of the fetch log, and by computing the leverages anew.

Written by the AI (Claude Fable 5.2) on 2026-11-30 (the student's rule on numeric checks, decision record, entry 20).
"table": the rows of the answer's tables are built here from the tables of the repeated draws, and each row must stand in the answer word for word. "computed here": the leverage of every company of the frame at the set that the draw is expected to give (state of 13:40, put together again from the copy of the queue), the batches of the fetch log, and small arithmetic.
`--print-rows` prints the rows as this script builds them (the AI pasted them into the answer) and checks nothing. `--plant-error NAME` makes the stated value of that check wrong; `--plant-error-in-rows` changes one digit in every row expected.
It reads tables and writes nothing. Output: one labelled line per check. Exit code 1 if a check fails.
"""
from __future__ import annotations

import csv
import importlib.util
import math
import re
import statistics
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
ANSWER_PATH = HERE / "answer on how the spread was measured (written by the AI, 2026-11-30).md"
QUEUE_COPY = HERE / "queue of the keyed draw as written at 13.40 on 2026-11-30 (copy; the folder of processed data is not in git).tsv"
PLACE = "place_in_the_draw_keyed_fraction_divided_by_chance"
PRINT_ROWS = "--print-rows" in sys.argv
ANSWER = ANSWER_PATH.read_text(encoding="utf-8") if ANSWER_PATH.is_file() else ""
PLANT = sys.argv[sys.argv.index("--plant-error") + 1] if "--plant-error" in sys.argv else ""
PLANT_ROWS = "--plant-error-in-rows" in sys.argv
results = []
rows_expected: list[tuple[str, str]] = []


def table(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def check(name: str, stated, found, in_answer: str | list[str] = "", source: str = "computed here") -> None:
    if name == PLANT:
        stated = stated + 1 if isinstance(stated, (int, float)) else str(stated) + " (planted)"
    texts = [in_answer] if isinstance(in_answer, str) else in_answer
    missing = [text for text in texts if text and text not in ANSWER]
    results.append((name, stated, found, stated == found and not missing, source, missing))


def row(which: str, cells: list) -> None:
    rows_expected.append((which, "| " + " | ".join(str(cell) for cell in cells) + " |"))


# ---------------------------------------------------------------- the rows of the answer's tables
for line in table(HERE / "repeated draws - information and loss at each power.tsv"):
    if line["quantity"] != "companies in the stretch":
        row("repeated draws", [line["power"], line["quantity"], line["mean"], line["standard_deviation"], line["smallest"], line["2.5_percent_lie_below"], line["97.5_percent_lie_below"], line["largest"], line["mean_against_everyone_served"], line["the_draw_with_the_seed_text_of_the_master_split"]])
for line in table(HERE / "repeated draws - one power against another, seed text by seed text.tsv"):
    row("one power against another", [line["comparison"], f"{line['seed_texts_in_which_the_first_has_more_information']} of {line['seed_texts']}", line["mean_gain_of_information_in_bits"], line["standard_deviation_of_the_gain"], line["smallest_gain"], line["mean_gain_as_percent_of_the_second"],
                                      f"{line['seed_texts_in_which_the_first_has_the_lower_loss']} of {line['seed_texts']}", line["mean_fall_of_the_loss"], line["standard_deviation_of_the_fall"], line["smallest_fall"], line["mean_fall_as_percent_of_the_second"]])
for line in table(HERE / "other yardsticks - the same stretches measured in other ways.tsv"):
    row("other yardsticks", [line["yardstick"], line["power"], line["information_in_bits_mean"], line["percent_of_everyone_served"], line["loss_mean"], line["times_that_of_everyone_served"],
                             "" if line["power"] == "0" else f"{line['seed_texts_with_more_information_than_power_0']} and {line['seed_texts_with_a_lower_loss_than_power_0']} of {line['seed_texts']}",
                             f"{line['seed_texts_with_more_information_than_power_1']} and {line['seed_texts_with_a_lower_loss_than_power_1']} of {line['seed_texts']}" if line["power"] == "2" else ""])
for line in table(HERE / "companies given - against random sets of the same number.tsv"):
    row("given against random sets", [line["set"], line["information_in_bits"], line["loss"], line["random_sets_with_at_least_this_information"], line["random_sets_with_a_loss_at_least_this_high"]])
for line in table(HERE / "companies given - how their levels differ from all served companies.tsv"):
    row("levels of the given companies", [line["stratum_or_measure"].replace("_", " "), line["distance_of_the_shares_given_against_all_served"], line["the_same_distance_for_random_sets_mean"], line["largest_of_the_random_sets"], line["level_of_50_or_more_companies_most_over_its_share"], line["level_of_50_or_more_companies_most_under_its_share"]])

# ---------------------------------------------------------------- the batches of the fetch log (the copy of 14:15)
log = table(sorted(HERE.glob("fetch log as it stood at * (copy; the log goes on in the folder of processed data).tsv"))[-1])
batches: list[dict] = []
for line in log:
    moment = float(line["moment"])
    if not batches or moment - batches[-1]["last"] > 600 or line["provider"] != batches[-1]["provider"]:
        batches.append({"provider": line["provider"], "first": moment, "last": moment, "requests": 0, "ranks": []})
    batches[-1]["last"] = moment
    batches[-1]["requests"] += 1
    batches[-1]["ranks"].append(int(line["rank"]))
for batch in batches:
    row("batches", [time.strftime("%Y-%m-%d %H:%M", time.localtime(batch["first"])), "first" if batch["provider"] == "Tiingo" else "second", batch["requests"], f"{min(batch['ranks'])} to {max(batch['ranks'])}"])
check("batches in the copy of the fetch log; requests before the pause of 13:24; requests of the first and of the second provider among them", (10, 400, 350, 50),
      (len(batches), sum(batch["requests"] for batch in batches[:-1]), sum(batch["requests"] for batch in batches[:-1] if batch["provider"] == "Tiingo"), sum(batch["requests"] for batch in batches[:-1] if batch["provider"] != "Tiingo")), ["400 requests", "350", "50 by the second provider"])

orders = {line["order"]: line for line in table(HERE / "orders of the last fetch - what each would hold.tsv")}
drawn, built = orders["keyed draw, power 1"], orders["the price queue as built (five features and the count of years)"]
check("the keyed draw at power 1 against the price queue as built, from the comparison of 13:39: loss; information in bits; information on a slope (two forms)", (("0.04395", "0.05995"), ("103.37", "107.23"), ("41.9", "55.2"), ("45.2", "66.1")),
      tuple((drawn[column], built[column]) for column in ("with_the_given_loss", "with_the_given_information_in_bits", "with_the_given_slope_information_percent_economy_levels", "with_the_given_slope_information_percent_economy_and_year_levels")),
      ["0.04395 against 0.05995", "103.37 bits against 107.23", "41.9 and 45.2 percent against 55.2 and 66.1"], "table")
kept = [float(line["percent_of_everyone_served"]) for line in table(HERE / "other yardsticks - the same stretches measured in other ways.tsv") if line["power"] == "1"]
check("the percent of everyone's information that the power 1 draw keeps under the four other yardsticks: smallest and largest", ("50.6", "69.8"), (f"{min(kept):.1f}", f"{max(kept):.1f}"), "between 50.6 and 69.8 percent", "table")

if not PRINT_ROWS:
    # ---------------------------------------------------------------- the leverages at the set that the draw is expected to give (power 1), computed anew
    spec = importlib.util.spec_from_file_location("price_draw_for_the_answer_check", VARIANT / "General tools" / "price_draw.py")
    draw = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = draw
    spec.loader.exec_module(draw)
    tool = draw.price_tool()
    data = draw.prepared(tool)
    queue = table(QUEUE_COPY)
    placed = {line["company_number"]: line for line in queue if line[PLACE]}
    by_id = {unit["id"]: unit for unit in data["given"] + data["frame"]}
    frame = [{**by_id[number], "missing": [symbol.strip() for symbol in line["symbols_to_fetch"].split(",") if symbol.strip()]} for number, line in placed.items()]
    given = [unit for unit in data["given"] if unit["id"] not in placed]
    rows, size = data["rows"], data["size"]
    frame_rows, given_rows, costs = [rows[unit["id"]] for unit in frame], [rows[unit["id"]] for unit in given], [len(unit["missing"]) for unit in frame]
    chance, _used, _moved = draw.chances(frame_rows, costs, given_rows, size, 568, 1.0)
    matrix = draw.ridge_matrix(size)
    draw.add_rows(matrix, given_rows, [1.0] * len(given_rows))
    draw.add_rows(matrix, frame_rows, chance)
    inverse, _log_determinant = draw.invert(matrix)
    leverages = sorted(draw.leverage(line, inverse) for line in frame_rows)
    bits = lambda leverage: math.log2(1.0 + leverage) / 2.0
    check("leverage of a company of the frame at the set that the draw is expected to give: smallest, median, largest; and the bits each of these adds", ("0.0221", "0.0374", "0.2367", "0.016", "0.026", "0.153"),
          (f"{leverages[0]:.4f}", f"{statistics.median(leverages):.4f}", f"{leverages[-1]:.4f}", f"{bits(leverages[0]):.3f}", f"{bits(statistics.median(leverages)):.3f}", f"{bits(leverages[-1]):.3f}"), ["0.0221", "0.0374", "0.2367", "0.016", "0.026", "0.153"])
    names = [name for name, _upper, _lower in draw.MEASURES]
    no_value = {name: (sum(1 for unit in frame if dict(data["levels"][unit["id"]])[name] == draw.NO_VALUE), sum(1 for unit in given if dict(data["levels"][unit["id"]])[name] == draw.NO_VALUE)) for name in names}
    check("companies without a value of each measure, in the frame and among the given (return on assets; return on equity; equity against total assets; free cash flow against total assets)", ((9, 3), (2, 2), (10, 2), (943, 51)), tuple(no_value[name] for name in names), ["943", "51"])
    check("companies of the frame, given companies, and positions of a row", (7784, 382, 99), (len(frame), len(given), size), ["7,784", "382", "99 positions"])
    check("share of the companies with prices at the end that were not drawn: 382 of 904, in percent", "42", f"{382 / 904 * 100:.0f}", "42 percent")
    check("with no seed text among 200 going the other way, the share of all seed texts that would is below 3 / 200", "1.5", f"{3 / 200 * 100:.1f}", "1.5 percent")
    evidence = " ".join((VARIANT / "Log evidence" / "Your messages word for word (2026-11-30, thirty-third copy, transcript beginning 97b6682f).md").read_text(encoding="utf-8").split())
    quoted = re.findall("“([^”]*)”", ANSWER)
    check("passages in curly quotation marks in the answer; those of them that stand word for word in the copy of the student's messages", (len(quoted), len(quoted)), (len(quoted), sum(1 for passage in quoted if " ".join(passage.split()) in evidence)))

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
    results.append((f"row of the answer's table \"{which}\": {text[:70]}", "stands in the answer", "stands in the answer" if wanted in ANSWER else "missing", wanted in ANSWER, "table", [] if wanted in ANSWER else [wanted]))

failed = 0
for name, stated, found, passed, source, missing in results:
    failed += not passed
    print(f"{'pass' if passed else 'FAIL'} | {source} | {name} | stated {stated} | found {found}" + (f" | not in the answer: {missing}" if missing else ""))
print(f"checks {len(results)} | failed {failed} | table rows among them {len(rows_expected)} | answer {ANSWER_PATH.name}")
sys.exit(1 if failed else 0)
