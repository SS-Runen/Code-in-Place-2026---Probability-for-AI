#!/usr/bin/env python3
"""How sure the comparisons between the powers of the keyed draw are, whether they depend on how the spread is measured, and how unlike a random set the companies that already had prices were.

Written by the AI (Claude Fable 5.2) on 2026-11-30 for the student's questions of 14:26 (decision record, entry 439). One-off analysis: it reads tables, changes none, fetches nothing, and writes five tables into its own folder.
The state at which the queue of the keyed draw was built (13:40 on 2026-11-30) is put together again from the copy of the queue in this folder: a company that the queue lists with a place was in the frame, with the symbols the queue names; every other served company with prices on disk now was given.
It loads `General tools/price_draw.py` by its path and uses its functions for the levels, the chances, the order, the stretch, the matrix and its inverse.

Part A, repeated draws. The chances at the powers 0, 1 and 2 are computed once, as the tool computes them. Then the draw is repeated with SEEDS other seed texts; the same seed text is used for all three powers, so that each seed text gives one comparison between powers.
        For every draw: the given companies and the stretch of 568 symbols; their information in bits and their loss (both defined at the head of the tool). No outcome is used.
Part B, other ways to measure the spread. The same stretches (the first OTHER_SEEDS seed texts) are measured again with another ridge (2 and 32 instead of 8), with the measures cut into tenths instead of fifths, and with the six strata alone.
        The chances stay those of the tool; only the yardstick changes. This shows whether the order of the powers is a property of the draw or of the yardstick.
Part C, the given companies against random sets. RANDOM_SETS sets of as many companies as were given are taken from all served companies with the same chance for each; their information and loss are set beside those of the given companies.
Part D, the levels of the given companies against those of all served companies: for every stratum and every measure, half the sum of the absolute differences between the two sets' shares of the levels (0: the same shares; 1: no level in common), and the same number for the random sets of part C.
Bounds: as the tool; a matrix has one row per level (about a hundred, about 120 with tenths). The program inverts about 1,400 such matrices. Output: labels and data only.
"""
from __future__ import annotations

import argparse
import bisect
import csv
import importlib.util
import math
import statistics
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
QUEUE_COPY = HERE / "queue of the keyed draw as written at 13.40 on 2026-11-30 (copy; the folder of processed data is not in git).tsv"
PLACE = "place_in_the_draw_keyed_fraction_divided_by_chance"
SYMBOLS = 568
POWERS = (0.0, 1.0, 2.0)
SEEDS = 200
OTHER_SEEDS = 50
RANDOM_SETS = 200
TENTHS = tuple(f"tenth {number}" for number in range(1, 11))


def table(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_table(path: Path, rows: list[dict], overwrite: bool) -> None:
    if path.exists() and not overwrite:
        raise SystemExit(f"refused | the table exists; pass --overwrite to replace it | {path.name}")
    with open(path, "w" if overwrite else "x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"table | {path.name} | rows {len(rows)}")


def tenth_cuts(values: list[float]) -> list[float]:
    """The 10th to 90th percentile of a list of numbers (the value at position p * N of the sorted list). Pure."""
    ordered = sorted(values)
    return [ordered[min(len(ordered) - 1, int(share / 10 * len(ordered)))] for share in range(1, 10)]


def setting_of(draw, rows: dict[str, list[int]], size: int, ridge: float, everyone: list[str]) -> dict:
    """What the yardstick needs once: the logarithm of the determinant of the ridge matrix, and the mean of x x' over all served companies."""
    _inverse, log_of_the_ridge = draw.invert(draw.ridge_matrix(size, ridge))
    moments = [[0.0] * size for _line in range(size)]
    draw.add_rows(moments, [rows[number] for number in everyone], [1.0 / len(everyone)] * len(everyone))
    return {"rows": rows, "size": size, "ridge": ridge, "log_of_the_ridge": log_of_the_ridge, "moments": moments}


def measured(draw, setting: dict, members: list[str]) -> tuple[float, float]:
    """(information in bits, loss) of a set of companies under a yardstick. The same two quantities as the tool's information_and_loss, with the mean over all served companies taken once beforehand."""
    matrix = draw.ridge_matrix(setting["size"], setting["ridge"])
    draw.add_rows(matrix, [setting["rows"][number] for number in members], [1.0] * len(members))
    inverse, log_determinant = draw.invert(matrix)
    return (log_determinant - setting["log_of_the_ridge"]) / (2.0 * math.log(2.0)), sum(a * b for line, other in zip(inverse, setting["moments"]) for a, b in zip(line, other))


def summary(values: list[float], digits: int) -> dict:
    """Mean, standard deviation, smallest, the value below which 2.5 percent lie, the value below which 97.5 percent lie, largest. Pure."""
    ordered = sorted(values)
    low, high = ordered[int(0.025 * len(ordered))], ordered[int(0.975 * len(ordered)) - 1]
    return {"mean": f"{statistics.fmean(values):.{digits}f}", "standard_deviation": f"{statistics.stdev(values):.{digits}f}", "smallest": f"{ordered[0]:.{digits}f}", "2.5_percent_lie_below": f"{low:.{digits}f}",
            "97.5_percent_lie_below": f"{high:.{digits}f}", "largest": f"{ordered[-1]:.{digits}f}"}


def distance_of_shares(first: Counter, second: Counter) -> float:
    """Half the sum of the absolute differences between two sets' shares of the levels: 0 for the same shares, 1 for no level in common. Pure."""
    total_first, total_second = sum(first.values()), sum(second.values())
    return sum(abs(first.get(level, 0) / total_first - second.get(level, 0) / total_second) for level in set(first) | set(second)) / 2.0


def command_run(arguments: argparse.Namespace) -> int:
    spec = importlib.util.spec_from_file_location("price_draw_for_the_repetitions", VARIANT / "General tools" / "price_draw.py")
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
    given_ids, everyone = [unit["id"] for unit in given], [unit["id"] for unit in given + frame]
    rows, size, levels = data["rows"], data["size"], data["levels"]
    costs = [len(unit["missing"]) for unit in frame]
    print(f"state of 13:40 put together again | given {len(given)} | frame {len(frame)} | everyone served {len(everyone)} | positions of a row {size} | symbols {SYMBOLS}")

    # ---- the yardsticks
    strata = list(tool.FEATURES) + [draw.YEARS]
    names = [name for name, _upper, _lower in draw.MEASURES]
    training = {unit["id"] for unit in given + frame + data["without_a_year"] if unit["side"] == "training"}
    cuts = {name: tenth_cuts([value for number, value in data["medians"][name].items() if number in training]) for name in names}
    tenth_of = lambda name, number: draw.NO_VALUE if number not in data["medians"][name] else TENTHS[bisect.bisect_right(cuts[name], data["medians"][name][number])]
    with_tenths = {number: [pair for pair in levels[number] if pair[0] in strata] + [(name, tenth_of(name, number)) for name in names] for number in everyone}
    strata_alone = {number: [pair for pair in levels[number] if pair[0] in strata] for number in everyone}
    place_tenths, place_strata = draw.positions(list(with_tenths.values())), draw.positions(list(strata_alone.values()))
    rows_tenths = {number: draw.row_of(own, place_tenths) for number, own in with_tenths.items()}
    rows_strata = {number: draw.row_of(own, place_strata) for number, own in strata_alone.items()}
    settings = [("as in the tool: six strata, fifths of four measures, ridge 8", setting_of(draw, rows, size, draw.RIDGE, everyone)),
                ("the same with ridge 2", setting_of(draw, rows, size, 2.0, everyone)),
                ("the same with ridge 32", setting_of(draw, rows, size, 32.0, everyone)),
                ("the measures cut into tenths instead of fifths, ridge 8", setting_of(draw, rows_tenths, len(place_tenths) + 1, draw.RIDGE, everyone)),
                ("the six strata alone, ridge 8", setting_of(draw, rows_strata, len(place_strata) + 1, draw.RIDGE, everyone))]
    main = settings[0][1]
    of_everyone = {name: measured(draw, setting, everyone) for name, setting in settings}
    of_given = {name: measured(draw, setting, given_ids) for name, setting in settings}
    for name, _setting in settings:
        print(f"yardstick | {name} | everyone served: information in bits {of_everyone[name][0]:.2f}, loss {of_everyone[name][1]:.5f} | the given companies: information in bits {of_given[name][0]:.2f}, loss {of_given[name][1]:.5f}")

    # ---- part A and part B: the draws
    frame_rows, given_rows = [rows[unit["id"]] for unit in frame], [rows[number] for number in given_ids]
    chance = {power: draw.chances(frame_rows, costs, given_rows, size, SYMBOLS, power)[0] for power in POWERS}
    seed_texts = [f"seed text {number} of the repeated draws of 2026-11-30" for number in range(1, SEEDS + 1)]
    found = {power: [] for power in POWERS}                                   # per seed text: (bits, loss, companies in the stretch) under the tool's yardstick
    other = {(name, power): [] for name, _setting in settings[1:] for power in POWERS}
    for index, seed_text in enumerate(seed_texts):
        for power in POWERS:
            taken, _spent = draw.stretch([unit for unit, _chance, _fraction, _place in draw.order_of(frame, chance[power], seed_text)], SYMBOLS)
            members = given_ids + [unit["id"] for unit in taken]
            found[power].append((*measured(draw, main, members), len(taken)))
            if index < OTHER_SEEDS:
                for name, setting in settings[1:]:
                    other[(name, power)].append(measured(draw, setting, members))
    master = draw.seed_text_of_the_master_split()
    of_the_master = {}
    for power in POWERS:
        taken, _spent = draw.stretch([unit for unit, _chance, _fraction, _place in draw.order_of(frame, chance[power], master)], SYMBOLS)
        of_the_master[power] = measured(draw, main, given_ids + [unit["id"] for unit in taken])
    all_bits, all_loss = of_everyone[settings[0][0]]
    draw_rows = []
    for power in POWERS:
        for quantity, position, digits in (("information in bits", 0, 2), ("loss", 1, 5), ("companies in the stretch", 2, 1)):
            values = [item[position] for item in found[power]]
            draw_rows.append({"power": f"{power:g}", "quantity": quantity, "draws_with_other_seed_texts": SEEDS, **summary(values, digits),
                              "mean_against_everyone_served": (f"{statistics.fmean(values) / all_bits * 100:.1f} percent" if quantity == "information in bits" else f"{statistics.fmean(values) / all_loss:.2f} times" if quantity == "loss" else ""),
                              "the_draw_with_the_seed_text_of_the_master_split": "" if position == 2 else f"{of_the_master[power][position]:.{digits}f}"})
            print("repeated draws | " + " | ".join(f"{key} {value}" for key, value in draw_rows[-1].items()))
    write_table(HERE / "repeated draws - information and loss at each power.tsv", draw_rows, arguments.overwrite)
    pair_rows = []
    for first, second in ((1.0, 0.0), (2.0, 1.0), (2.0, 0.0)):
        more_bits = [a[0] - b[0] for a, b in zip(found[first], found[second])]
        less_loss = [b[1] - a[1] for a, b in zip(found[first], found[second])]
        pair_rows.append({"comparison": f"power {first:g} against power {second:g}", "seed_texts": SEEDS, "seed_texts_in_which_the_first_has_more_information": sum(1 for value in more_bits if value > 0), "mean_gain_of_information_in_bits": f"{statistics.fmean(more_bits):.2f}",
                          "standard_deviation_of_the_gain": f"{statistics.stdev(more_bits):.2f}", "smallest_gain": f"{min(more_bits):.2f}", "mean_gain_as_percent_of_the_second": f"{statistics.fmean(more_bits) / statistics.fmean(item[0] for item in found[second]) * 100:.1f}",
                          "seed_texts_in_which_the_first_has_the_lower_loss": sum(1 for value in less_loss if value > 0), "mean_fall_of_the_loss": f"{statistics.fmean(less_loss):.5f}", "standard_deviation_of_the_fall": f"{statistics.stdev(less_loss):.5f}", "smallest_fall": f"{min(less_loss):.5f}",
                          "mean_fall_as_percent_of_the_second": f"{statistics.fmean(less_loss) / statistics.fmean(item[1] for item in found[second]) * 100:.1f}",
                          "if_none_of_the_seed_texts_went_the_other_way_the_share_of_all_seed_texts_that_would_is_below_this_percent_with_95_percent_confidence": f"{3 / SEEDS * 100:.1f}"})
        print("one power against another | " + " | ".join(f"{key} {value}" for key, value in pair_rows[-1].items()))
    write_table(HERE / "repeated draws - one power against another, seed text by seed text.tsv", pair_rows, arguments.overwrite)
    other_rows = []
    for name, _setting in settings[1:]:
        for power in POWERS:
            values = other[(name, power)]
            base = other[(name, 0.0)]
            other_rows.append({"yardstick": name, "power": f"{power:g}", "seed_texts": OTHER_SEEDS, "information_in_bits_mean": f"{statistics.fmean(item[0] for item in values):.2f}", "percent_of_everyone_served": f"{statistics.fmean(item[0] for item in values) / of_everyone[name][0] * 100:.1f}",
                               "loss_mean": f"{statistics.fmean(item[1] for item in values):.5f}", "times_that_of_everyone_served": f"{statistics.fmean(item[1] for item in values) / of_everyone[name][1]:.2f}",
                               "seed_texts_with_more_information_than_power_0": "" if power == 0 else sum(1 for a, b in zip(values, base) if a[0] > b[0]), "seed_texts_with_a_lower_loss_than_power_0": "" if power == 0 else sum(1 for a, b in zip(values, base) if a[1] < b[1]),
                               "seed_texts_with_more_information_than_power_1": sum(1 for a, b in zip(values, other[(name, 1.0)]) if a[0] > b[0]) if power == 2 else "", "seed_texts_with_a_lower_loss_than_power_1": sum(1 for a, b in zip(values, other[(name, 1.0)]) if a[1] < b[1]) if power == 2 else ""})
            print("another yardstick | " + " | ".join(f"{key} {value}" for key, value in other_rows[-1].items()))
    write_table(HERE / "other yardsticks - the same stretches measured in other ways.tsv", other_rows, arguments.overwrite)

    # ---- part C: the given companies against random sets of the same number, taken from all served companies
    random_sets = [sorted(everyone, key=lambda number: draw.keyed_fraction(f"random set {index} of the answer of 2026-11-30", number))[:len(given_ids)] for index in range(1, RANDOM_SETS + 1)]
    random_found = [measured(draw, main, members) for members in random_sets]
    given_bits, given_loss = of_given[settings[0][0]]
    set_rows = [{"set": "the companies given at 13:40 on 2026-11-30", "companies": len(given_ids), "information_in_bits": f"{given_bits:.2f}", "loss": f"{given_loss:.5f}", "random_sets": "", "random_sets_with_at_least_this_information": sum(1 for bits, _loss in random_found if bits >= given_bits),
                 "random_sets_with_a_loss_at_least_this_high": sum(1 for _bits, loss in random_found if loss >= given_loss)},
                {"set": "random sets of the same number from all served companies: mean", "companies": len(given_ids), "information_in_bits": f"{statistics.fmean(bits for bits, _loss in random_found):.2f}", "loss": f"{statistics.fmean(loss for _bits, loss in random_found):.5f}", "random_sets": RANDOM_SETS,
                 "random_sets_with_at_least_this_information": "", "random_sets_with_a_loss_at_least_this_high": ""},
                {"set": "random sets: standard deviation", "companies": "", "information_in_bits": f"{statistics.stdev(bits for bits, _loss in random_found):.2f}", "loss": f"{statistics.stdev(loss for _bits, loss in random_found):.5f}", "random_sets": RANDOM_SETS, "random_sets_with_at_least_this_information": "", "random_sets_with_a_loss_at_least_this_high": ""},
                {"set": "random sets: largest information, and largest loss", "companies": "", "information_in_bits": f"{max(bits for bits, _loss in random_found):.2f}", "loss": f"{max(loss for _bits, loss in random_found):.5f}", "random_sets": RANDOM_SETS, "random_sets_with_at_least_this_information": "", "random_sets_with_a_loss_at_least_this_high": ""}]
    for row in set_rows:
        print("given against random sets | " + " | ".join(f"{key} {value}" for key, value in row.items()))
    write_table(HERE / "companies given - against random sets of the same number.tsv", set_rows, arguments.overwrite)

    # ---- part D: the levels of the given companies against those of all served companies
    level_rows = []
    for name in strata + names:
        of = lambda members: Counter(dict(levels[number])[name] for number in members)
        everyone_counts, given_counts = of(everyone), of(given_ids)
        by_chance = [distance_of_shares(of(members), everyone_counts) for members in random_sets]
        ratios = sorted(((given_counts.get(level, 0) / len(given_ids)) / (count / len(everyone)), level) for level, count in everyone_counts.items() if count >= 50)
        level_rows.append({"stratum_or_measure": name, "levels_among_all_served_companies": len(everyone_counts), "levels_among_the_given_companies": len(given_counts), "distance_of_the_shares_given_against_all_served": f"{distance_of_shares(given_counts, everyone_counts):.3f}",
                           "the_same_distance_for_random_sets_mean": f"{statistics.fmean(by_chance):.3f}", "largest_of_the_random_sets": f"{max(by_chance):.3f}",
                           "level_of_50_or_more_companies_most_over_its_share": f"{ratios[-1][1]} ({given_counts.get(ratios[-1][1], 0)} of {len(given_ids)} given, {everyone_counts[ratios[-1][1]]} of {len(everyone)} served; {ratios[-1][0]:.1f} times its share)",
                           "level_of_50_or_more_companies_most_under_its_share": f"{ratios[0][1]} ({given_counts.get(ratios[0][1], 0)} of {len(given_ids)} given, {everyone_counts[ratios[0][1]]} of {len(everyone)} served; {ratios[0][0]:.2f} times its share)"})
        print("levels of the given companies | " + " | ".join(f"{key} {value}" for key, value in level_rows[-1].items()))
    write_table(HERE / "companies given - how their levels differ from all served companies.tsv", level_rows, arguments.overwrite)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run")
    run.add_argument("--overwrite", action="store_true", help="replace this program's own tables")
    return command_run(parser.parse_args())


if __name__ == "__main__":
    sys.exit(main())
