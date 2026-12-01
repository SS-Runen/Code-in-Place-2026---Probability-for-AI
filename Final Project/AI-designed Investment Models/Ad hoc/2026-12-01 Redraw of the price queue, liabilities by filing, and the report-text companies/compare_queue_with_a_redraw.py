#!/usr/bin/env python3
"""Compares the queue of the run of 2026-12-01 at 16:00 (the keyed draw of 2026-11-30 at 13:40, without the one company left out at 12:58) with a draw by the same rule on the files in force now. Both are measured on the files in force now.

Written by the AI (Claude Opus 5.5) on 2026-12-01 at the student's answer that arrived after 14:07 that day (decision record, entry 477): "if there is benefit to reordering or redrawing the queue before the [run], do it now before starting the frequency-constrained parts of data collection".
It imports `General tools/price_draw.py` and the price tool through it and changes no file of the pipeline; it writes nothing but its output.

What it computes, for the symbols that the run can fetch (argument, 425 by the play-through of 14:23: 400 at the first provider, 25 at the second):
  frame      which companies of the queue are now given (prices on disk), still to fetch, or no longer to fetch; which companies to fetch are not in the queue.
  levels     for the companies still to fetch: how many have another level now than the queue file states (each feature, the band of years, each fifth).
  stretch    the stretch of the queue (its order, the companies still to fetch, their symbols now) and the stretch of a draw on the files now (same seed text and draw name, so the same keyed fraction for each company;
             chances computed anew with the given companies of now). Information and loss of the given companies with each stretch, on the levels of now, as `price_draw.py` defines them.
  spread     the same two designs with 30 other keys (seed text with "|comparison key k" added; for the comparison only): mean and standard deviation of information and loss. The design of the queue
             is its chances as written in the queue file; the design of the redraw is the chances computed now.
Run: python -I -B compare_queue_with_a_redraw.py [symbols]          Output: labels and data only.
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import math
import statistics
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
QUEUE = PROJECT / "Processed data" / "Price collection" / "price queue of the keyed draw, without the 1 company left out on 2026-12-01 at 12.58 (rows left out, nothing else changed).tsv"
KEYS = 30
QUEUE_LEVEL_COLUMNS = {"band_of_years": "years", "fifth_of_return_on_assets": "return on assets", "fifth_of_return_on_equity": "return on equity",
                       "fifth_of_equity_against_total_assets": "equity against total assets", "fifth_of_free_cash_flow_against_total_assets": "free cash flow against total assets"}


def loaded(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def fraction_with_key(seed_text: str, key: str, company: str) -> float:
    """A keyed fraction in [0, 1) as in price_draw.keyed_fraction, with a key added to the draw name. Pure."""
    return int(hashlib.sha256(f"{seed_text}|{key}|{company}".encode("utf-8")).hexdigest()[:13], 16) / 16 ** 13


def ordered_by(units: list[dict], chance: dict[str, float], fraction: dict[str, float]) -> list[dict]:
    """Units by u / p; a unit without a chance stands last. Pure."""
    return sorted(units, key=lambda unit: (fraction[unit["id"]] / chance[unit["id"]] if chance.get(unit["id"], 0) > 0 else math.inf, fraction[unit["id"]]))


def main(argv: list[str]) -> int:
    symbols = int(argv[0]) if argv else 425
    draw = loaded("price_draw_for_the_comparison", PROJECT / "General tools" / "price_draw.py")
    tool = draw.price_tool()
    seed_text = draw.seed_text_of_the_master_split()
    data = draw.prepared(tool)
    given, frame, without_a_year, rows, size = data["given"], data["frame"], data["without_a_year"], data["rows"], data["size"]
    everyone_rows = [rows[unit["id"]] for unit in data["everyone"]]
    to_fetch = {unit["id"]: unit for unit in frame + without_a_year}
    given_ids = {unit["id"] for unit in given}
    with open(QUEUE, encoding="utf-8", newline="") as handle:
        queue = list(csv.DictReader(handle, delimiter="\t"))
    in_queue = [row["company_number"] for row in queue]
    print(f"queue | rows {len(queue)} | companies {len(set(in_queue))} | given now {sum(1 for c in in_queue if c in given_ids)} | still to fetch now {sum(1 for c in in_queue if c in to_fetch)} | "
          f"neither (no longer to fetch or not covered) {sum(1 for c in in_queue if c not in given_ids and c not in to_fetch)}")
    print(f"now | given {len(given)} | frame {len(frame)} | to fetch without a year {len(without_a_year)} | to fetch and not in the queue {sum(1 for c in to_fetch if c not in set(in_queue))} | "
          f"frame companies not in the queue {sum(1 for unit in frame if unit['id'] not in set(in_queue))}")
    changed: dict[str, int] = {}
    any_change = 0
    by_row = {row["company_number"]: row for row in queue}
    features = list(tool.FEATURES)
    for number, unit in to_fetch.items():
        row = by_row.get(number)
        if row is None or number not in data["levels"]:
            continue
        now = dict(data["levels"][number])
        moved = False
        for column in features:
            if row[column] != unit[column]:
                changed[column] = changed.get(column, 0) + 1
                moved = True
        for column, name in QUEUE_LEVEL_COLUMNS.items():
            if row[column] != now.get(name):
                changed[name] = changed.get(name, 0) + 1
                moved = True
        any_change += moved
    compared = sum(1 for number in to_fetch if number in by_row and number in data["levels"])
    print(f"levels | companies still to fetch with a row in the queue and levels now {compared} | with at least one other level now than the queue file states {any_change} | "
          + " | ".join(f"{name} {count}" for name, count in sorted(changed.items())))
    old_chance = {row["company_number"]: float(row["chance_at_the_symbols_planned"]) for row in queue if row["chance_at_the_symbols_planned"]}
    queue_order = [to_fetch[c] for c in in_queue if c in to_fetch]
    frame_rows, given_rows, costs = [rows[unit["id"]] for unit in frame], [rows[unit["id"]] for unit in given], [len(unit["missing"]) for unit in frame]
    new_list, used, moved = draw.chances(frame_rows, costs, given_rows, size, symbols, draw.POWER)
    new_chance = {unit["id"]: value for unit, value in zip(frame, new_list)}
    print(f"redraw | power {draw.POWER} | rounds {used} | largest move in the last round {moved:.2e} | expected symbols {sum(v * c for v, c in zip(new_list, costs)):.1f} | expected companies {sum(new_list):.1f} | "
          f"smallest chance {min(new_list):.5f} | median {statistics.median(new_list):.5f} | largest {max(new_list):.5f}")
    master = {unit["id"]: draw.keyed_fraction(seed_text, unit["id"]) for unit in frame + without_a_year}
    redraw_order = ordered_by(frame, new_chance, master) + sorted(without_a_year, key=lambda unit: master[unit["id"]])

    def kept(stretch_units: list[dict]) -> tuple[float, float]:
        return draw.information_and_loss(given_rows + [rows[unit["id"]] for unit in stretch_units], [1.0] * (len(given_rows) + len(stretch_units)), size, everyone_rows)

    queue_stretch, queue_spent = draw.stretch(queue_order, symbols)
    redraw_stretch, redraw_spent = draw.stretch(redraw_order, symbols)
    both = {unit["id"] for unit in queue_stretch} & {unit["id"] for unit in redraw_stretch}
    for label, members, spent in (("the queue of the run", queue_stretch, queue_spent), ("a redraw on the files now", redraw_stretch, redraw_spent)):
        bits, loss = kept(members)
        print(f"stretch | {label} | symbols {spent} | companies {len(members)} | outside the United States {sum(1 for unit in members if unit['home_economy'] != 'US')} | training side {sum(1 for unit in members if unit['side'] == 'training')} | "
              f"information of the given with the stretch, bits {bits:.2f} | loss {loss:.5f}")
    print(f"stretch | companies in both stretches {len(both)} | only in the queue's {len(queue_stretch) - len(both)} | only in the redraw's {len(redraw_stretch) - len(both)}")
    bits_given, loss_given = draw.information_and_loss(given_rows, [1.0] * len(given_rows), size, everyone_rows)
    bits_all, loss_all = draw.information_and_loss(everyone_rows, [1.0] * len(everyone_rows), size, everyone_rows)
    print(f"reference | the given alone | information {bits_given:.2f} | loss {loss_given:.5f} | everyone served | information {bits_all:.2f} | loss {loss_all:.5f}")
    results: dict[str, list[tuple[float, float]]] = {"queue's chances": [], "chances now": []}
    for key in range(1, KEYS + 1):
        fraction = {number: fraction_with_key(seed_text, f"{draw.DRAW_NAME}|comparison key {key}", number) for number in master}
        for label, chance in (("queue's chances", old_chance), ("chances now", new_chance)):
            members, _spent = draw.stretch(ordered_by(frame, chance, fraction), symbols)
            results[label].append(kept(members))
    for label, values in results.items():
        bits = [value[0] for value in values]
        losses = [value[1] for value in values]
        print(f"spread over {KEYS} other keys | {label} | information mean {statistics.mean(bits):.2f} | standard deviation {statistics.stdev(bits):.2f} | loss mean {statistics.mean(losses):.5f} | standard deviation {statistics.stdev(losses):.5f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
