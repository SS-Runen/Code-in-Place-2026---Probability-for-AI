#!/usr/bin/env python3
"""What candidate orders of the last price fetch would hold: the keyed draw of `General tools/price_draw.py` at several powers, against the price queue as built, the queue with every company counted once, and the largest possible information without a random element.

Written by the AI (Claude Fable 5.2) on 2026-11-30 at the student's orders of 12:16 and 13:23 (decision record, entries 431 and 433). One-off analysis: it reads tables and price files, changes none, fetches nothing, and writes two tables into its own folder.
It loads `General tools/price_draw.py` (the draw, with the functions information_and_loss, chances, order_of, stretch), `General tools/price_collection.py` (the queue's greedy order), the tier program of 2026-11-27 (the information on a slope on GDP growth) and the options program of the morning (three pure helpers), all by their paths.
For every order it takes the stretch from the start that fits the symbols that can still be fetched, adds the companies that have prices on disk, and prints for that set:
  information in bits and loss (defined at the head of `General tools/price_draw.py`; they use no outcome);
  counts: companies, home economies, companies outside the United States, ended listings, years (fiscal years with profit and a listed price), levels present of each feature;
  how much of the variance of each measure's percentile score the set keeps, as a percent of that of all served companies with a year;
  the information on a slope on GDP growth and the volume for a price outcome, as percent of all served companies (both as in the options note of the morning; they use the training side only).
For the keyed draw it also repeats the draw with other seed texts, to show how much a single draw varies; the pipeline's draw uses the seed text of the master split.
Bounds: as the draw's tool; the profit table (about 10 MB) is read once for each set. Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import heapq
import importlib.util
import math
import statistics
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
TIER_FOLDER = VARIANT / "Ad hoc" / "2026-11-27 Philippines, missing economy data, progress and cost"
OPTIONS_PROGRAM = VARIANT / "Ad hoc" / "2026-11-30 Options for a coverage rule that weighs what a company adds" / "options_for_coverage.py"
POWERS = (0.0, 0.5, 1.0, 2.0, 4.0)
OTHER_SEEDS = 30


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write_table(path: Path, rows: list[dict], overwrite: bool) -> None:
    if path.exists() and not overwrite:
        raise SystemExit(f"refused | the table exists; pass --overwrite to replace it | {path.name}")
    with open(path, "w" if overwrite else "x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"table | {path.name} | rows {len(rows)}")


def greedy_information(draw, frame: list[dict], rows: dict[str, list[int]], given_rows: list[list[int]], size: int, seed_text: str) -> list[dict]:
    """The order that takes next the company with the largest growth of the information per symbol, given all taken before: no random element but the keyed fraction for ties. Gains only fall as the set grows, so a stale gain is an upper bound and the heap can be evaluated lazily."""
    matrix = draw.ridge_matrix(size)
    draw.add_rows(matrix, given_rows, [1.0] * len(given_rows))
    inverse, _log_determinant = draw.invert(matrix)
    costs = [len(unit["missing"]) for unit in frame]
    heap = [(-math.log2(1.0 + draw.leverage(rows[unit["id"]], inverse)) / 2.0 / costs[index], draw.keyed_fraction(seed_text, unit["id"]), index, 0) for index, unit in enumerate(frame)]
    heapq.heapify(heap)
    order, taken = [], 0
    while heap:
        negative, tie, index, seen = heapq.heappop(heap)
        row = rows[frame[index]["id"]]
        if seen == taken:
            order.append(frame[index])
            taken += 1
            column = [sum(line[a] for a in row) for line in inverse]          # A x
            divisor = 1.0 + sum(column[a] for a in row)                       # 1 + x' A x
            inverse = [[value - first * second / divisor for value, second in zip(line, column)] for line, first in zip(inverse, column)]
            continue
        heapq.heappush(heap, (-math.log2(1.0 + draw.leverage(row, inverse)) / 2.0 / costs[index], tie, index, taken))
    return order


def command_run(arguments: argparse.Namespace) -> int:
    draw = load(VARIANT / "General tools" / "price_draw.py", "price_draw_for_the_comparison")
    options = load(OPTIONS_PROGRAM, "options_for_coverage_helpers")
    ablation = load(TIER_FOLDER / "ablation_by_tier.py", "ablation_by_tier")
    scope = ablation.scope_module()
    tool = draw.price_tool()
    seed_text = draw.seed_text_of_the_master_split()
    data = draw.prepared(tool)
    given, frame, last, everyone, rows, size, levels = data["given"], data["frame"], data["without_a_year"], data["everyone"], data["rows"], data["size"], data["levels"]
    given_rows, frame_rows, everyone_rows = [rows[unit["id"]] for unit in given], [rows[unit["id"]] for unit in frame], [rows[unit["id"]] for unit in everyone]
    costs = [len(unit["missing"]) for unit in frame]
    symbols = arguments.symbols
    print(f"state | given (prices on disk) {len(given)} | frame {len(frame)} | to fetch without a year {len(last)} | everyone served with a year or with prices {len(everyone)} | positions of a row {size} | symbols that can still be fetched {symbols}")

    # ---- the information on a slope on GDP growth (training-side profit cells), as in the options note of the morning
    company_table = {row["company_number"]: row for row in ablation.companies_with_tier(scope)}
    measure = scope.yearly_measures(scope.economy_series(VARIANT / "Data downloads"))[ablation.GDP]

    def cells_of(numbers: list[str]) -> list[dict]:
        raw = scope.profit_cells([company_table[number] for number in numbers], VARIANT)
        return [{"economy": code, "year": year, "n": cell["pairs"], "p": cell["rose"] / cell["pairs"] * 100, "x": measure[code][year]} for (code, year), cell in raw.items() if code in measure and year in measure[code]]

    widest_rows = [row for row in company_table.values() if row["tier"] != "U" and row["data_path"] == ablation.PATH_PROFIT]
    raw_widest = scope.profit_cells(widest_rows, VARIANT)
    pooled = sum(cell["rose"] for cell in raw_widest.values()) / sum(cell["pairs"] for cell in raw_widest.values()) * 100
    v1 = pooled * (100 - pooled)
    widest = cells_of([row["company_number"] for row in widest_rows])
    large = [cell for cell in widest if cell["n"] >= ablation.MIN_PAIRS_FOR_T2]
    fit = ablation.within_slope(large)
    t2 = max(0.0, fit["residual"] / fit["degrees"] - sum(v1 / cell["n"] for cell in large) / len(large))
    ordered_x = sorted(cell["x"] for cell in widest)
    low, high = ordered_x[int(0.05 * len(ordered_x))], ordered_x[int(0.95 * len(ordered_x)) - 1]

    def slope(numbers: list[str]) -> tuple[float, float]:
        held = [{**cell, "x": min(max(cell["x"], low), high)} for cell in cells_of(numbers)]
        return ablation.information_one_way(held, t2, v1), ablation.information_two_way(held, t2, v1)

    served_numbers = [unit["id"] for unit in everyone + last]
    slope_of_all = slope(served_numbers)

    # ---- the volume for a price outcome: years counted with the share between companies of the yearly 0 or 1 "price rose", measured on the training-side price files on disk
    files = tool.files_on_disk()
    spans = {symbol: tool.file_span(path) for symbol, path in files.items()}
    rose = {}
    for unit in everyone + last:
        if unit["side"] != "training":
            continue
        path = next((files[symbol] for symbol in unit["at_provider"] + unit.get("other_holder_at_provider", []) if symbol in files and tool.holds_the_company(spans.get(symbol), unit.get("key_spans", {}).get(symbol, [("", "")])) and tool.price_outcome(files[symbol]) is not None), None)
        if path is not None:
            rose[unit["id"]] = [1.0 if change > 0 else 0.0 for change in options.yearly_price_changes(tool.month_end_prices(path), tool.FIRST_YEAR, tool.LAST_YEAR).values()]
    rho_price = tool.share_between(rose)
    worth = lambda units: sum(tool.effective_count(unit["periods"], rho_price) for unit in units)
    print(f"measures of the morning | T2 {t2:.3f} | V1 {v1:.1f} | GDP growth held within {low:.2f} and {high:.2f} | training companies with yearly price changes on disk {len(rose)} | share between companies of the yearly 0 or 1 (price rose) {rho_price:.4f}")

    # ---- the percentile scores of the measures (reference: the served training-side companies), for the variance that a set keeps
    training = {unit["id"] for unit in everyone + last if unit["side"] == "training"}
    names = [name for name, _upper, _lower in draw.MEASURES]
    reference = {name: sorted(value for number, value in data["medians"][name].items() if number in training) for name in names}
    scores = {name: {unit["id"]: options.percentile_score(data["medians"][name][unit["id"]], reference[name]) for unit in everyone if unit["id"] in data["medians"][name]} for name in names}
    spread = lambda units, name: (lambda values: options.sum_of_squares(values) / len(values) if values else 0.0)([scores[name][unit["id"]] for unit in units if unit["id"] in scores[name]])
    spread_of_all = {name: spread(everyone, name) for name in names}
    features = list(tool.FEATURES) + [draw.YEARS]
    levels_of_all = {name: {dict(levels[unit["id"]])[name] for unit in everyone} for name in features + names}
    bits_of_all, loss_of_all = draw.information_and_loss(everyone_rows, [1.0] * len(everyone), size, everyone_rows)
    bits_given, loss_given = draw.information_and_loss(given_rows, [1.0] * len(given), size, everyone_rows)

    def measured(name: str, taken: list[dict], extra: dict) -> dict:
        members = given + taken
        bits, loss = draw.information_and_loss([rows[unit["id"]] for unit in members], [1.0] * len(members), size, everyone_rows)
        one_way, two_way = slope([unit["id"] for unit in members])
        economies = Counter(unit["home_economy"] for unit in members)
        own_levels = {feature: {dict(levels[unit["id"]])[feature] for unit in members} for feature in features + names}
        return {"order": name, **extra, "symbols_allowed": symbols, "symbols_used": len({symbol for unit in taken for symbol in unit["missing"]}), "companies_in_the_stretch": len(taken), "training_side": sum(1 for unit in taken if unit["side"] == "training"),
                "test_side": sum(1 for unit in taken if unit["side"] == "test"), "outside_the_united_states_in_the_stretch": sum(1 for unit in taken if unit["home_economy"] != "US"),
                "ended_listings_percent_of_the_stretch": f"{sum(1 for unit in taken if unit['listing'] == 'ended stock only') / max(1, len(taken)) * 100:.1f}", "years_in_the_stretch": sum(unit["periods"] for unit in taken),
                "with_the_given_companies": len(members), "with_the_given_home_economies": len(economies), "with_the_given_home_economies_with_5_or_more": sum(1 for count in economies.values() if count >= 5),
                "with_the_given_outside_the_united_states": sum(1 for unit in members if unit["home_economy"] != "US"),
                "with_the_given_information_in_bits": f"{bits:.2f}", "with_the_given_information_percent_of_everyone_served": f"{bits / bits_of_all * 100:.1f}", "with_the_given_loss": f"{loss:.5f}", "with_the_given_loss_times_that_of_everyone_served": f"{loss / loss_of_all:.2f}",
                "with_the_given_slope_information_percent_economy_levels": f"{one_way / slope_of_all[0] * 100:.1f}", "with_the_given_slope_information_percent_economy_and_year_levels": f"{two_way / slope_of_all[1] * 100:.1f}",
                "with_the_given_volume_for_a_price_outcome_percent": f"{worth(members) / worth(everyone + last) * 100:.1f}",
                **{f"with_the_given_levels_present_of_{feature}": f"{len(own_levels[feature])} of {len(levels_of_all[feature])}" for feature in features},
                **{f"with_the_given_variance_kept_percent_{measure_name.replace(' ', '_')}": f"{spread(members, measure_name) / spread_of_all[measure_name] * 100:.1f}" for measure_name in names},
                **{f"with_the_given_smallest_fifth_of_{measure_name.replace(' ', '_')}": min(Counter(dict(levels[unit["id"]])[measure_name] for unit in members).get(fifth, 0) for fifth in draw.FIFTHS) for measure_name in names}}

    print(f"everyone served | information in bits {bits_of_all:.2f} | loss {loss_of_all:.5f} | the given companies alone: information in bits {bits_given:.2f} ({bits_given / bits_of_all * 100:.1f} percent) | loss {loss_given:.5f} ({loss_given / loss_of_all:.2f} times)")
    result_rows, seed_rows = [], []

    # ---- the keyed draw at each power: the draw with the seed text of the master split, the expected values, and other seed texts
    for power in POWERS:
        chance, used, moved = draw.chances(frame_rows, costs, given_rows, size, symbols, power)
        ordered = [unit for unit, _chance, _fraction, _place in draw.order_of(frame, chance, seed_text)]
        taken, _spent = draw.stretch(ordered, symbols)
        expected_bits, expected_loss = draw.information_and_loss(given_rows + frame_rows, [1.0] * len(given) + chance, size, everyone_rows)
        row = measured(f"keyed draw, power {power:g}", taken, {"random_element": "every company of the frame has a chance", "smallest_chance": f"{min(chance):.5f}", "largest_chance": f"{max(chance):.5f}", "largest_chance_divided_by_the_smallest": f"{max(chance) / min(chance):.1f}",
                                                                 "expected_information_in_bits": f"{expected_bits:.2f}", "expected_loss": f"{expected_loss:.5f}"})
        result_rows.append(row)
        print("order | " + " | ".join(f"{key} {value}" for key, value in row.items()))
        found = []
        for number in range(1, OTHER_SEEDS + 1):
            other, _used_symbols = draw.stretch([unit for unit, _chance, _fraction, _place in draw.order_of(frame, chance, f"another seed text {number}, for the comparison only")], symbols)
            members = given + other
            found.append((*draw.information_and_loss([rows[unit["id"]] for unit in members], [1.0] * len(members), size, everyone_rows), len(other), sum(1 for unit in other if unit["home_economy"] != "US"), sum(unit["periods"] for unit in other)))
        seed_rows.append({"order": f"keyed draw, power {power:g}", "draws_with_other_seed_texts": OTHER_SEEDS, "rounds_until_the_chances_stood_still": used,
                          "information_in_bits_mean": f"{statistics.fmean(item[0] for item in found):.2f}", "information_in_bits_standard_deviation": f"{statistics.stdev(item[0] for item in found):.2f}",
                          "loss_mean": f"{statistics.fmean(item[1] for item in found):.5f}", "loss_standard_deviation": f"{statistics.stdev(item[1] for item in found):.5f}", "loss_mean_times_that_of_everyone_served": f"{statistics.fmean(item[1] for item in found) / loss_of_all:.2f}",
                          "companies_in_the_stretch_mean": f"{statistics.fmean(item[2] for item in found):.1f}", "outside_the_united_states_mean": f"{statistics.fmean(item[3] for item in found):.1f}", "years_in_the_stretch_mean": f"{statistics.fmean(item[4] for item in found):.0f}",
                          "information_of_the_draw_with_the_seed_text_of_the_master_split": row["with_the_given_information_in_bits"], "loss_of_the_draw_with_the_seed_text_of_the_master_split": row["with_the_given_loss"]})
        print("other seed texts | " + " | ".join(f"{key} {value}" for key, value in seed_rows[-1].items()))

    # ---- orders without a random element (but for ties): the largest information, the queue as built, the queue with every company counted once
    blank = {"smallest_chance": "", "largest_chance": "", "largest_chance_divided_by_the_smallest": "", "expected_information_in_bits": "", "expected_loss": ""}
    taken, _spent = draw.stretch(greedy_information(draw, frame, rows, given_rows, size, seed_text), symbols)
    result_rows.append(measured("largest information per symbol at every step (no draw)", taken, {"random_element": "none but for ties", **blank}))
    print("order | " + " | ".join(f"{key} {value}" for key, value in result_rows[-1].items()))
    weight_rows = list(csv.DictReader(open(tool.OUT / "feature weights.tsv", encoding="utf-8", newline=""), delimiter="\t"))
    weights = {row["feature"]: float(row["share_between_levels"]) for row in weight_rows if row["outcome"].startswith("weight used")}
    weights = {feature: weights[feature] for feature in tool.FEATURES}
    rho = float(next(row["share_between_levels"] for row in weight_rows if row["outcome"].startswith("rho")))
    by_id = {unit["id"]: unit for unit in frame + last}
    count_as_built = lambda unit: {**unit, "count": tool.effective_count(unit["periods"], rho), "cost": max(1, len(unit["missing"])), "levels": tuple(unit[feature] for feature in tool.FEATURES)}
    count_once = lambda unit: {**count_as_built(unit), "count": 1.0 if unit["periods"] > 0 else 0.0}
    for name, counted in (("the price queue as built (five features and the count of years)", count_as_built), ("the price queue with every company counted once", count_once)):
        ordered = [by_id[unit["id"]] for unit, _gain in tool.greedy_order([counted(unit) for unit in frame + last], weights, already=[counted(unit) for unit in given])]
        taken, _spent = draw.stretch(ordered, symbols)
        result_rows.append(measured(name, taken, {"random_element": "none but for ties" if counted is count_as_built else "the keyed fraction within a group of equal features", **blank}))
        print("order | " + " | ".join(f"{key} {value}" for key, value in result_rows[-1].items()))
    write_table(HERE / "orders of the last fetch - what each would hold.tsv", result_rows, arguments.overwrite)
    write_table(HERE / "keyed draw - how much a single draw varies.tsv", seed_rows, arguments.overwrite)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run")
    run.add_argument("--symbols", type=int, required=True, help="the different symbols that can still be fetched")
    run.add_argument("--overwrite", action="store_true", help="replace this program's own tables")
    arguments = parser.parse_args()
    return command_run(arguments)


if __name__ == "__main__":
    sys.exit(main())
