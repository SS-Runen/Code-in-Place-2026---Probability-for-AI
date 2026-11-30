#!/usr/bin/env python3
"""Recomputes or reads again the numbers of `description (written by the AI, 2026-11-30).md` of this folder and says for each whether the description holds it.

Written by the AI (Claude Fable 5.2) on 2026-11-30 (the student's rule on numeric checks, decision record, entry 20).
Each check has a name, the value the description states, the value found here, and the text that must stand in the description.
Where it can, the value is computed here with lines of this script: the cells, the pooled percent, T2, the information of the full set and the score view are computed from the project's tables with the functions of the tier program of 2026-11-27 for reading and with this script's own arithmetic for the rest; the half points, the effective counts and the gains of F are computed with this script's own formulas, not with the price tool's functions.
Where a number is the output of a long computation of another program, it is read from that program's table or printed output, and the check says "table" or "printed output".
The queue's two tables are read from the copies in this folder (the running price loop writes the originals anew); one line at the end says whether the originals still equal the copies. That line is no check and cannot fail.
`--plant-error NAME` makes the stated value of that check wrong, to show that the check can fail.

Added on 2026-11-30 at the student's order of 15:13 (decision record, entry 441), when the description became the one full explanation of all five estimates:
  the later weights of the queue (the copies of the tables of 11:36 and of 13:24) and what the options run of 11:50 printed about the order within a group;
  estimates 3 and 4 (sections 6.1 and 6.2): read from the printed output of the options run of 11:50 and of the comparison run of 13:39, the worth of a number of years computed with this script's own formula;
  estimate 5 (section 7): the state at which the queue of the keyed draw was built (13:40 on 2026-11-30) is put together again from the copy of the queue in the folder of the keyed draw, as the check of the answer in that folder does, with the functions of `General tools/price_draw.py`;
      the levels, the combinations of levels, the cut points, the chances, the leverages, the example companies and the two formulas for what one more company adds are computed here from that state;
      the comparisons of sets and of powers are read from the tables of the comparison run of 13:39 and of the repeated draws of 14:30.
  Rows of the description's tables that are built here from tables or from the state must stand in the description word for word. `--print-rows` prints these rows and checks nothing; `--plant-error-in-rows` raises the last digit of every such row by one, so that every row must be missing.
It reads tables and writes nothing. Bounds: the largest inputs are the profit table (about 10 MB), read row by row by the tier program's function, and the table of company measures by fiscal year (about 50 MB), read row by row by the draw's tool, which keeps four medians per company; a matrix has 99 rows; every other input is a table or a text of at most a few megabytes.
Output: one labelled line per check. Exit code 1 if a check fails.
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import math
import re
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
TIER_FOLDER = VARIANT / "Ad hoc" / "2026-11-27 Philippines, missing economy data, progress and cost"
SCOPE_FOLDER = VARIANT / "Ad hoc" / "2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)"
SEARCH_FOLDER = VARIANT / "Ad hoc" / "2026-11-26 Search methods"
OPTIONS_FOLDER = VARIANT / "Ad hoc" / "2026-11-30 Options for a coverage rule that weighs what a company adds"
DRAW_FOLDER = VARIANT / "Ad hoc" / "2026-11-30 Keyed draw for the last price fetch"
QUEUE_FOLDER = VARIANT / "Processed data" / "Price collection"
RECORD = (VARIANT / "AI use and decision record.md").read_text(encoding="utf-8")
DESCRIPTION = (HERE / "description (written by the AI, 2026-11-30).md").read_text(encoding="utf-8")
WEIGHTS_COPY = HERE / "feature weights as they stood at the queue build of 2026-11-30 10.02 (copy).tsv"
WEIGHTS_1136 = OPTIONS_FOLDER / "feature weights as they stood at the run of 2026-11-30 11.50 (copy of the table in force, written by the price loop at 11.36).tsv"
WEIGHTS_1324 = HERE / "feature weights as they stood at 13.24 on 2026-11-30, when the loop on the queue as built had ended (copy).tsv"
STRETCH_COPY = HERE / "queue - what a stretch from the start holds, as it stood at the queue build of 2026-11-30 10.02 (copy).tsv"
PRINTED_WEIGHTS = HERE / "weights as the tool would measure them at 2026-11-30 10.37 (output of the program, nothing written).txt"
PRINTED_REPORT_CHECK = HERE / "check of the report of 2026-11-27, run again on 2026-11-30 10.34 (output of the program).txt"
QUEUE_OF_THE_DRAW_COPY = DRAW_FOLDER / "queue of the keyed draw as written at 13.40 on 2026-11-30 (copy; the folder of processed data is not in git).tsv"
PLACE = "place_in_the_draw_keyed_fraction_divided_by_chance"
PLANT = sys.argv[sys.argv.index("--plant-error") + 1] if "--plant-error" in sys.argv else ""
PLANT_ROWS = "--plant-error-in-rows" in sys.argv
PRINT_ROWS = "--print-rows" in sys.argv
STATED_PASSAGES = 35  # the passages in curly quotation marks (the student's words) that the description holds
results = []
rows_expected: list[tuple[str, str]] = []


def table(path: Path, delimiter: str = "\t") -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter=delimiter))


def check(name: str, stated, computed, in_description: str | list[str] = "", source: str = "computed here") -> None:
    if name == PLANT:
        stated = stated + 1 if isinstance(stated, (int, float)) else str(stated) + " (planted)"
    texts = [in_description] if isinstance(in_description, str) else in_description
    missing = [text for text in texts if text and text not in DESCRIPTION]
    results.append((name, stated, computed, stated == computed and not missing, source, missing))


def table_row(which: str, cells: list) -> None:
    """A row of one of the description's tables, built here; it must stand in the description word for word."""
    rows_expected.append((which, "| " + " | ".join(str(cell) for cell in cells) + " |"))


def minus(text: str) -> str:
    """The description writes a negative number with the minus sign − and not with a hyphen."""
    return text.replace("-", "−")


def thousands(number: int) -> str:
    return f"{number:,}"


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


# ---------------------------------------------------------------- model 1: the cells, T2, the information (section 3)
ablation = load(TIER_FOLDER / "ablation_by_tier.py", "ablation_by_tier")
scope = ablation.scope_module()
everyone = ablation.companies_with_tier(scope)
companies = [row for row in everyone if row["tier"] != "U" and row["data_path"] == ablation.PATH_PROFIT]
measure = scope.yearly_measures(scope.economy_series(VARIANT / "Data downloads"))[ablation.GDP]
raw_cells = scope.profit_cells(companies, VARIANT)
pairs_total = sum(cell["pairs"] for cell in raw_cells.values())
pooled_percent = sum(cell["rose"] for cell in raw_cells.values()) / pairs_total * 100
v1 = pooled_percent * (100 - pooled_percent)
cells = [{"economy": code, "year": year, "n": cell["pairs"], "p": cell["rose"] / cell["pairs"] * 100, "x": measure[code][year]} for (code, year), cell in raw_cells.items() if code in measure and year in measure[code]]
large_cells = [cell for cell in cells if cell["n"] >= 20]
large_by_economy = Counter(cell["economy"] for cell in large_cells)


def line_with_economy_levels(members: list[dict]) -> dict:
    """Plain least squares of p on x after the mean of each economy is taken out of both (economies with two or more cells): this script's own lines."""
    by_economy: dict[str, list[dict]] = {}
    for cell in members:
        by_economy.setdefault(cell["economy"], []).append(cell)
    centred = []
    for group in by_economy.values():
        if len(group) >= 2:
            mean_x, mean_p = sum(cell["x"] for cell in group) / len(group), sum(cell["p"] for cell in group) / len(group)
            centred.extend((cell["x"] - mean_x, cell["p"] - mean_p) for cell in group)
    economies_used = sum(1 for group in by_economy.values() if len(group) >= 2)
    sum_xx = sum(x * x for x, _p in centred)
    slope = sum(x * p for x, p in centred) / sum_xx
    residual = sum((p - slope * x) ** 2 for x, p in centred)
    degrees = len(centred) - economies_used - 1
    return {"slope": slope, "standard_error": math.sqrt(residual / degrees / sum_xx), "residual_variance": residual / degrees, "cells": len(centred), "economies": economies_used, "sum_xx": sum_xx}


def information_with_economy_levels(members: list[dict], t2: float) -> float:
    """I of section 3.3: this script's own lines."""
    by_economy: dict[str, list[dict]] = {}
    for cell in members:
        by_economy.setdefault(cell["economy"], []).append(cell)
    total = 0.0
    for group in by_economy.values():
        weights = [1.0 / (t2 + v1 / cell["n"]) for cell in group]
        mean_x = sum(weight * cell["x"] for weight, cell in zip(weights, group)) / sum(weights)
        total += sum(weight * (cell["x"] - mean_x) ** 2 for weight, cell in zip(weights, group))
    return total


fit = line_with_economy_levels(large_cells)
mean_sampling_variance = sum(v1 / cell["n"] for cell in large_cells) / len(large_cells)
t2 = max(0.0, fit["residual_variance"] - mean_sampling_variance)
cells_in_residuals = [cell for cell in large_cells if large_by_economy[cell["economy"]] >= 2]
t2_same_cells = max(0.0, fit["residual_variance"] - sum(v1 / cell["n"] for cell in cells_in_residuals) / len(cells_in_residuals))
us_cells = [cell for cell in large_cells if cell["economy"] == "US"]
fit_us = line_with_economy_levels(us_cells)
t2_us = max(0.0, fit_us["residual_variance"] - sum(v1 / cell["n"] for cell in us_cells) / len(us_cells))
mean_pairs_us = sum(cell["n"] for cell in us_cells) / len(us_cells)
information_full = information_with_economy_levels(cells, t2)
information_two_way_full = ablation.information_two_way([{**cell, "tier": ""} for cell in cells], t2, v1)
information_us = information_with_economy_levels([cell for cell in cells if cell["economy"] == "US"], t2)
pairs_with_measure = sum(cell["n"] for cell in cells)
pairs_us = sum(cell["n"] for cell in cells if cell["economy"] == "US")

check("companies with profit by fiscal year and a home economy; of them on the training side", (15304, 12244), (len(companies), sum(1 for row in companies if row["side"] == "training")), "| 15,304; 12,244 |")
check("cells with at least one pair; pairs", (725, 81453), (len(raw_cells), pairs_total), "| 725; 81,453 |")
check("pooled percent; V1", ("51.31", "2498.3"), (f"{pooled_percent:.2f}", f"{v1:.1f}"), "| 51.31 percent; 2,498.3 |")
check("cells with GDP growth; economies", (696, 64), (len(cells), len({cell["economy"] for cell in cells})), "| 696; 64 |")
check("pairs in the cells with GDP growth; of them United States; percent", (81194, 68770, "84.7"), (pairs_with_measure, pairs_us, f"{pairs_us / pairs_with_measure * 100:.1f}"), "| 81,194; 68,770 (84.7 percent) |")
check("cells with 20 or more pairs; economies; cells and economies in the residuals; economies with one such cell", (133, 14, 132, 13, ["AU"]), (len(large_cells), len(large_by_economy), fit["cells"], fit["economies"], sorted(code for code, count in large_by_economy.items() if count == 1)),
      ["133 in 14 economies; 132 of them, in 13 economies, enter the residuals", "Australia has one such cell"])
check("residual variance; mean of V1 / n", ("61.351", "52.925"), (f"{fit['residual_variance']:.3f}", f"{mean_sampling_variance:.3f}"), "| 61.351; 52.925 |")
check("T2 and its root", ("8.43", "2.90"), (f"{t2:.2f}", f"{math.sqrt(t2):.2f}"), "| 8.43; 2.90 points |")
check("pairs at which a cell has half of its largest weight", 296, int(v1 / t2), "| 296 pairs |")
check("slope with economy levels and its plain standard error", ("0.179", "0.200"), (f"{fit['slope']:.3f}", f"{fit['standard_error']:.3f}"), "| 0.179 (plain standard error 0.200) |")
check("United States alone: slope, standard error, T2, mean pairs a year", ("1.573", "0.490", "8.20", 4585), (f"{fit_us['slope']:.3f}", f"{fit_us['standard_error']:.3f}", f"{t2_us:.2f}", round(mean_pairs_us)), "| slope 1.573 (0.490); T2 8.20; mean pairs a year 4,585 |")
check("information of the full set and standard error, with a constant for each economy; with a constant for each economy and each year", ("46.10", "0.147", "23.02", "0.208"),
      (f"{information_full:.2f}", f"{1 / math.sqrt(information_full):.3f}", f"{information_two_way_full:.2f}", f"{1 / math.sqrt(information_two_way_full):.3f}"), ["| 46.10; 0.147 |", "| 23.02; 0.208 |"])
check("United States alone: information; standard error", ("4.05", "0.497"), (f"{information_us:.2f}", f"{1 / math.sqrt(information_us):.3f}"), "| 4.05; 0.497 |")
check("T2 with the mean of V1 / n over the cells that enter the residuals", "8.85", f"{t2_same_cells:.2f}", "T2 would be 8.85 instead of 8.43")
check("standard error of a set that keeps 83 percent of the information, times", "1.10", f"{1 / math.sqrt(0.83):.2f}", "1 / √0.83 = 1.10 times as wide")

one_more = {row["pairs_in_the_cell"]: row for row in table(TIER_FOLDER / "ablation - what one more company adds to a cell.tsv") if row["base"].startswith("every") and row["T2_used"] == "T2 from all cells"}
for size, stated in (("5", ("1.66", "0.0010083")), ("20", ("6.32", "0.0009150")), ("100", ("25.22", "0.0005830")), ("1000", ("77.13", "0.0000545")), ("4500", ("93.82", "0.0000040"))):
    own = (f"{(1 / (t2 + v1 / int(size))) / (1 / t2) * 100:.2f}", f"{fit_us['sum_xx'] / (len(us_cells) - 1) * v1 / (t2 * int(size) + v1) ** 2:.7f}")
    check(f"one more pair in a cell of {size}: the program's table", stated, (one_more[size]["weight_of_the_cell_as_percent_of_its_largest"], one_more[size]["gain_in_information_from_one_more_pair"]), f"| {int(size):,} | {stated[0]} | {stated[1]} |", source="table")
    check(f"one more pair in a cell of {size}: by the formula of section 3.4", stated, own)

variants = table(TIER_FOLDER / "ablation - information on the slope of GDP growth, with extreme values and small cells taken out.tsv")
variant_names = list(dict.fromkeys(row["cells_used"] for row in variants))
bounds = re.search(r"\((-?[\d.]+) and (-?[\d.]+)\)", variant_names[1])
check("5th and 95th percentile of GDP growth over the cells", ("-3.47", "8.26"), (bounds.group(1), bounds.group(2)), "(−3.47 and 8.26)", source="table")
for set_name, label, stated in (("tiers A to E (every company with a home economy)", "Tiers A to E", ("696; 64", "100; 100", "100; 100", "100; 100", "100; 100")), ("tiers A to D", "Tiers A to D", ("658; 59", "99.6; 99.0", "99.4; 98.3", "99.7; 99.2", "100; 100")),
                                ("tiers A to C", "Tiers A to C", ("516; 38", "82.9; 71.3", "95.5; 92.0", "99.7; 99.2", "100; 100")), ("tiers A and B", "Tiers A and B", ("474; 35", "75.6; 59.6", "84.5; 71.3", "90.8; 82.5", "90.7; 83.2")),
                                ("tier A", "Tier A", ("259; 19", "54.1; 43.1", "55.3; 39.4", "65.6; 60.2", "69.0; 63.9")), ("United States only", "United States only", ("15; 1", "8.8; 0", "15.9; 0", "10.8; 0", "14.2; 0"))):
    rows = [next(row for row in variants if row["cells_used"] == variant and row["set"] == set_name) for variant in variant_names]
    short = lambda text: {"100.0": "100", "0.0": "0"}.get(text, text)  # the description writes 100 and 0 without a decimal, as the report of 2026-11-27 does
    found = (f"{rows[0]['cells']}; {rows[0]['economies']}",) + tuple(f"{short(row['percent_of_the_full_set'])}; {short(row['percent_of_the_full_set_two_way'])}" for row in rows)
    check(f"shares of the information: {set_name}", stated, found, f"| {label} | " + " | ".join(stated) + " |", source="table")

top = table(TIER_FOLDER / "ablation - the cells that give most information on the slope of GDP growth.tsv")
check("the 15 cells that give most, percent of all information", "52.98", top[14]["running_percent"], "hold 52.98 percent of all information", source="table")
check("Macao's two cells: year, pairs, GDP growth", [("2020", "2", "-54.40"), ("2023", "1", "75.31")], [(row["year"], row["pairs"], row["GDP_growth_percent"]) for row in top if row["home_economy"] == "MO"], ["−54.40 percent, 2 pairs", "+75.31 percent, 1 pair"], source="table")

variance_x_us = fit_us["sum_xx"] / (len(us_cells) - 1)
noise_variance = t2_us + v1 / mean_pairs_us
signal = fit_us["slope"] ** 2 * variance_x_us
gain_log10 = 0.5 * math.log10(1 + signal / noise_variance)
check("score view, the parts: variance of GDP growth; V1 / n; noise variance; slope squared times variance", ("2.605", "0.545", "8.746", "6.449"), (f"{variance_x_us:.3f}", f"{v1 / mean_pairs_us:.3f}", f"{noise_variance:.3f}", f"{signal:.3f}"),
      ["var(x) = 2.605", "V1 / n = 0.545, σ² = 8.746 and b² · var(x) = 6.449"])
check("score view: gain in log10 likelihood; as a ratio of likelihoods; in bits; derivative", ("0.1199", "1.318", "0.398", "0.03538"),
      (f"{gain_log10:.4f}", f"{10 ** gain_log10:.3f}", f"{gain_log10 * math.log2(10):.3f}", f"{fit_us['slope'] ** 2 / (2 * math.log(10) * (noise_variance + signal)):.5f}"), ["G = 0.1199 for one yearly cell", "1.318 times as high", "0.398 bits", "0.03538 per squared point"])

# ---------------------------------------------------------------- model 2: the weights, F, the queue (section 4)
weights_rows = table(WEIGHTS_COPY)
by_feature: dict[str, dict[str, dict]] = {}
for row in weights_rows:
    by_feature.setdefault(row["feature"], {})[row["outcome"][:2]] = row
check("training companies with O1; with O2; rho; companies behind rho", (10452, 9228, "0.5642", 11621),
      (int(by_feature["size"]["O1"]["training_companies"]), int(by_feature["size"]["O2"]["training_companies"]), by_feature["(a company's years)"]["rh"]["share_between_levels"], int(by_feature["(a company's years)"]["rh"]["training_companies"])),
      "10,452 with O1, 9,228 with O2. rho = 0.5642 from 11,621 companies", source="copy of the table")
stated_weights = {"home_economy": ("Home economy", "57; 54", "0.0500", "0.0198", "0.0349", "27.65"), "industry_division": ("Industry division", "11", "0.1364", "0.0525", "0.0945", "9.58"), "size": ("Size", "5", "0.3746", "0.0976", "0.2361", "3.24"),
                  "kind": ("Kind", "5", "0.2379", "0.1017", "0.1698", "4.89"), "listing": ("Listing", "3", "0.1014", "0.0201", "0.0608", "15.45")}
weights_1002 = {}
for feature, stated in stated_weights.items():
    rows = by_feature[feature]
    weights_1002[feature] = float(rows["we"]["share_between_levels"])
    levels = rows["O1"]["levels"] if rows["O1"]["levels"] == rows["O2"]["levels"] else f"{rows['O1']['levels']}; {rows['O2']['levels']}"
    mean_of_shares = (float(rows["O1"]["share_between_levels"]) + float(rows["O2"]["share_between_levels"])) / 2
    check(f"weights of 10:02, {feature}: levels; share O1; share O2; weight; half point", stated[1:], (levels, rows["O1"]["share_between_levels"], rows["O2"]["share_between_levels"], rows["we"]["share_between_levels"], f"{(1 - weights_1002[feature]) / weights_1002[feature]:.2f}"),
          "| " + " | ".join(stated) + " |", source="copy of the table; half point computed here")
    check(f"weights of 10:02, {feature}: the weight is the mean of the two shares, to the table's four decimals", True, abs(mean_of_shares - weights_1002[feature]) <= 0.00006)
price_row = by_feature["(price outcome)"]["tr"]
tool_text = (VARIANT / "General tools" / "price_collection.py").read_text(encoding="utf-8")
check("training companies with O3 at the build of 10:02; the number from which O3 joins; periods an outcome needs; symbols a month at Tiingo", (179, 200, 3, 500),
      (int(price_row["training_companies"]), int(re.search(r"^MIN_COMPANIES_FOR_PRICE_OUTCOME = (\d+)", tool_text, re.M).group(1)), int(re.search(r"^MIN_PERIODS = (\d+)", tool_text, re.M).group(1)), int(re.search(r'"Tiingo": \((\d+),', tool_text).group(1))),
      ["179 training companies had O3, and it joins from 200", "needs 3 or more fiscal years", "500 different symbols a month"], source="copy of the table; the tool's text")

rho = float(by_feature["(a company's years)"]["rh"]["share_between_levels"])
count_16 = 16 / (1 + 15 * rho)
check("effective count of 16 years; the most any number of years can count", ("1.691", "1.772"), (f"{count_16:.3f}", f"{1 / rho:.3f}"), ["16 years count as 1.691 independent companies", "1 / rho = 1.772"])
for feature, label, stated in (("home_economy", "Home economy", ("0.002011", "0.001455", "0.000265", "0.000006")), ("size", "Size", ("0.081034", "0.015800", "0.000442", "0.000005"))):
    weight = weights_1002[feature]
    half = (1 - weight) / weight
    check(f"gain of F of a company with 16 years in a level of {feature} that holds 0, 5, 50, 500", stated, tuple(f"{weight * ((filled + count_16) / (filled + count_16 + half) - filled / (filled + half)):.6f}" for filled in (0, 5, 50, 500)), f"| {label} | " + " | ".join(stated) + " |")

queue_line = next(line for line in (QUEUE_FOLDER / "queue build of 2026-11-30 10.02 after the coverage was widened (output of the program).txt").read_text(encoding="utf-8").splitlines() if line.startswith("queue |"))
check("queue build of 10:02: covered; with a symbol in the key; prices on disk; to fetch; symbols", (16171, 8814, 244, 8319, 10075),
      tuple(int(re.search(pattern + r" (\d+)", queue_line).group(1)) for pattern in ("covered companies", "with a symbol in the key", "prices on disk", "to fetch at the provider", "symbols to fetch, each counted once")),
      "16,171 covered companies, 8,814 with a symbol in the key, 244 with prices on disk, 8,319 to fetch with 10,075 symbols", source="printed output")
stretches = table(STRETCH_COPY)
for budget, stated in (("100", ("100; 40; 86; 66.4", "87; 10; 21; 56.4")), ("500", ("444; 47; 359; 90.6", "410; 20; 68; 71.7")), ("1000", ("841; 47; 619; 96.5", "814; 25; 144; 79.2")), ("2500", ("2,158; 47; 1,126; 99.5", "2,059; 36; 352; 87.9"))):
    found = tuple("; ".join((thousands(int(row["companies"])), row["home_economies"], thousands(int(row["outside_the_united_states"])), row["percent_of_F_of_the_whole_order"]))
                  for order in ("this queue", "a keyed random order of the same companies") for row in stretches if row["order"] == order and row["symbols_allowed"] == budget)
    check(f"the first {budget} symbols: this queue; a keyed random order", stated, found, f"| {int(budget):,} | {stated[0]} | {stated[1]} |", source="copy of the table")

printed = PRINTED_WEIGHTS.read_text(encoding="utf-8").splitlines()
weights_1037 = dict(re.findall(r"(\w+) (0\.\d{4}) \(half point", next(line for line in printed if line.startswith("weights used |"))))
for feature, stated in (("home_economy", ("Home economy", "0.1909 (41 levels)", "0.0869", "10.51")), ("industry_division", ("Industry division", "0.0000 (10 levels)", "0.0630", "14.87")), ("size", ("Size", "0.2266 (5 levels)", "0.2329", "3.29")),
                        ("kind", ("Kind", "0.1579 (5 levels)", "0.1659", "5.03")), ("listing", ("Listing", "0.0000 (2 levels)", "0.0405", "23.69"))):
    line = next(line for line in printed if line.startswith(f"weights | feature {feature} | outcome O3"))
    share, levels, number = re.search(r"share_between_levels (\S+)", line).group(1), re.search(r"levels (\d+)", line).group(1), re.search(r"training_companies (\d+)", line).group(1)
    weight = float(weights_1037[feature])
    check(f"printed at 10:37, {feature}: share of O3 and its levels; weight; half point; companies with O3", stated[1:] + ("208",), (f"{share} ({levels} levels)", weights_1037[feature], f"{(1 - weight) / weight:.2f}", number), "| " + " | ".join(stated) + " |", source="printed output; half point computed here")
check("companies with O3 to a level of the home economy at 10:37", "5.1", f"{208 / 41:.1f}", "about 5 to a level")
counted = (HERE / "companies with the price outcome by home economy, counted at 2026-11-30 10.59 (output of the program, nothing written).txt").read_text(encoding="utf-8")
check("training companies with O3 at 10:59; with the United States as home economy; outside it; home economies", (208, 41, 167, 41), tuple(int(re.search(pattern + r" \| (\d+)", counted).group(1)) for pattern in ("on disk now", "United States as home economy", "outside the United States", "home economies")),
      "167 of them have a home economy other than the United States and 41 the United States", source="printed output")

# ---------------------------------------------------------------- the two short calculations (section 5)
missing_rows = table(TIER_FOLDER / "missing measure - four ways compared.tsv")
real = [row for row in missing_rows if row["data"].startswith("real")]
real_scores = [float(row["score_mean_log10_density"]) for row in real]


def simulated_score(way: str) -> str:
    return next(row["score_mean_log10_density"] for row in missing_rows if row["data"] == "SIMULATED, x hidden at random" and row["way"] == way)


check("missing measure, simulated, x hidden at random: score of flag and spread; of zero", ("-1.1997", "-1.5498"), (simulated_score("spread"), simulated_score("zero")), "−1.1997 against −1.5498 for zero", source="table")
check("missing measure, real cells: cells; cells predicted; lowest and highest score", (133, 20, "-1.5115", "-1.4986"), (int(re.search(r"\((\d+) cells", real[0]["data"]).group(1)), int(real[0]["cells_with_x_hidden"]), f"{min(real_scores):.4f}", f"{max(real_scores):.4f}"),
      ["the 133 real training cells of 20 or more pairs", "20 of them predicted", "between −1.5115 and −1.4986"], source="table")
check("line of the United States behind the simulated cells: slope; noise, standard deviation", ("1.573", "2.958"), (f"{fit_us['slope']:.3f}", f"{math.sqrt(fit_us['residual_variance']):.3f}"), "slope 1.573, noise 2.958 points")
pick = {row["united_states_pairs_a_year_at_most"]: row for row in table(TIER_FOLDER / "pick - information kept when the United States is cut.tsv")}
check("pick: United States cut to 500 pairs a year: percent of its pairs; information kept, two forms", ("10.9", "94.1", "98.1"), (pick["500"]["percent_of_the_pairs_of_the_united_states_kept"], pick["500"]["information_kept_percent_economy_levels_free"], pick["500"]["information_kept_percent_economy_and_year_levels_free"]),
      ["500 pairs a year (10.9 percent of the U.S. pairs) keep 94.1 percent", "98.1 percent with a constant for each year too"], source="table")
core_covered = [row for row in everyone if row["tier"] in "ABC" and ablation.is_core(row)]
outside_us = sum(1 for row in core_covered if row["home_economy"] != "US")
check("pick: covered core companies; outside the United States; standard error factor with 500 of the United States", (5904, 923, "2.04"), (len(core_covered), outside_us, f"{math.sqrt(len(core_covered) / (outside_us + 500)):.2f}"), ["all 923 covered companies outside the United States", "2.04 times that of the 5,904"])

# ---------------------------------------------------------------- draws, slopes, coverage, the earlier check (sections 1, 2, 7, 8)
for folder, label in (("", "development reports"), ("test on fresh reports", "first test"), ("second test on fresh reports", "second test"), ("third test on fresh reports", "third test")):
    sample = table(SEARCH_FOLDER / folder / "sample of reports.tsv")
    strata = Counter((row["length_group"], row["layout_group"]) for row in sample)
    check(f"sample of reports of 2026-11-26, {label}: reports; strata; reports in each stratum", (36, 9, [4]), (len(sample), len(strata), sorted(set(strata.values()))), "36 reports each, 4 from each of 9 strata", source="table")
slopes = Counter(row["analysis"][:6] for row in table(SCOPE_FOLDER / "usefulness - slopes.tsv"))
check("first looks: slopes in all; on the profit outcomes; on the U.S. market's return", (84, 66, 18), (sum(slopes.values()), slopes["profit"], slopes["excess"]), ["84 plain least-squares slopes", "66 slopes", "18 slopes"], source="table")
units = table(VARIANT / "Data splits" / "master" / "units.csv", ",")
check("master split: strata; percent of the units on the test side", (11, "20.0"), (len({row["stratum"] for row in units}), f"{sum(1 for row in units if row['side'] == 'test') / len(units) * 100:.1f}"), "strata are the 11 industry divisions; one in five of each stratum to the test side")
economies = table(VARIANT / "Processed data" / "Collection coverage" / "economies.tsv")
check("economies whose tier rests on the IMF's yearly series (2026-11-30)", 27, sum(1 for row in economies if row["debt_series_behind_the_tier"].startswith("the IMF")), "27 economies came into tiers B and C", source="table")
check("the report's own check, run again on 2026-11-30: last line", "checks | 130 | failed | 0", PRINTED_REPORT_CHECK.read_text(encoding="utf-8").strip().splitlines()[-1], "130 checks, none failed", source="printed output")

# ---------------------------------------------------------------- what ordered the fetch (section 0.3): the copy of the fetch log and the list of the companies given
START_OF_THE_DRAW = time.mktime((2026, 11, 30, 13, 40, 0, 0, 0, -1))
fetch_log = table(sorted(DRAW_FOLDER.glob("fetch log as it stood at * (copy; the log goes on in the folder of processed data).tsv"))[-1])
by_the_queue = [line for line in fetch_log if float(line["moment"]) < START_OF_THE_DRAW]
moments = [float(line["moment"]) for line in by_the_queue]
given_list = table(DRAW_FOLDER / "companies given when the queue of the keyed draw was built (prices on disk at 13.40 on 2026-11-30).tsv")
check("requests in the copy of the fetch log before the keyed draw began at 13:40 on 2026-11-30; at the first provider; at the second; the first and the last of them; companies given at 13:40", (400, 350, 50, "2026-11-27 16:29", "2026-11-30 12:39", 382),
      (len(by_the_queue), sum(1 for line in by_the_queue if line["provider"] == "Tiingo"), sum(1 for line in by_the_queue if line["provider"] != "Tiingo"), time.strftime("%Y-%m-%d %H:%M", time.localtime(min(moments))), time.strftime("%Y-%m-%d %H:%M", time.localtime(max(moments))), len(given_list)),
      ["400 requests", "from 16:29 on 2026-11-27 to 12:39 on 2026-11-30", "382 companies", "350 went to the first provider in the order of the queue and 50 to the second provider"], source="copies of the fetch log and of the list of the companies given")

# ---------------------------------------------------------------- the later weights of the queue (section 4.6) and its order within a combination of levels (section 4.7)
def weights_of(path: Path) -> dict[str, dict[str, dict]]:
    found: dict[str, dict[str, dict]] = {}
    for line in table(path):
        found.setdefault(line["feature"], {})[line["outcome"][:2]] = line
    return found


weights_1136, weights_1324 = weights_of(WEIGHTS_1136), weights_of(WEIGHTS_1324)
FEATURE_LABELS = {"home_economy": "Home economy", "industry_division": "Industry division", "size": "Size", "kind": "Kind", "listing": "Listing"}
for feature, label in FEATURE_LABELS.items():
    at_1136, at_1324 = weights_1136[feature], weights_1324[feature]
    weight = float(at_1324["we"]["share_between_levels"])
    table_row("later weights of the queue", [label, by_feature[feature]["we"]["share_between_levels"], at_1136["O3"]["share_between_levels"], at_1136["we"]["share_between_levels"], at_1324["O3"]["share_between_levels"], at_1324["we"]["share_between_levels"], f"{(1 - weight) / weight:.2f}"])
check("training companies with O3 behind the weights of 11:36 and of 13:24; rho in both tables", (239, 267, "0.5642", "0.5642"),
      (int(weights_1136["(price outcome)"]["tr"]["training_companies"]), int(weights_1324["(price outcome)"]["tr"]["training_companies"]), weights_1136["(a company's years)"]["rh"]["share_between_levels"], weights_1324["(a company's years)"]["rh"]["share_between_levels"]),
      ["239 training companies", "267 training companies"], source="copies of the tables")
share_1037 = re.search(r"share_between_levels (\S+)", next(line for line in printed if line.startswith("weights | feature home_economy | outcome O3"))).group(1)
check("share of O3 between the home economies as companies came in: printed at 10:37 (208 companies); table of 11:36 (239); table of 13:24 (267)", ("0.1909", "0.1594", "0.1143"), (share_1037, weights_1136["home_economy"]["O3"]["share_between_levels"], weights_1324["home_economy"]["O3"]["share_between_levels"]),
      "from 0.1909 (208 companies) to 0.1594 (239) and 0.1143 (267)", source="printed output and copies of the tables")
mean_1136 = statistics.fmean(float(weights_1136[feature]["we"]["share_between_levels"]) for feature in FEATURE_LABELS)
mean_1324 = statistics.fmean(float(weights_1324[feature]["we"]["share_between_levels"]) for feature in FEATURE_LABELS)
check("mean of the queue's five weights at 11:36 and at 13:24; the weight whose half point is 8; the half points of those two means", ("0.1174", "0.1143", "0.1111", "7.51", "7.75"), (f"{mean_1136:.4f}", f"{mean_1324:.4f}", f"{1 / 9:.4f}", f"{(1 - mean_1136) / mean_1136:.2f}", f"{(1 - mean_1324) / mean_1324:.2f}"),
      ["0.1174 at 11:36 and 0.1143 at 13:24", "1 / 9 = 0.1111", "half points of 7.51 and 7.75"])

options_output = (OPTIONS_FOLDER / "run of 2026-11-30 11.50 (output of the program).txt").read_text(encoding="utf-8").splitlines()
cell_lines = {line.split(" | ")[1]: line for line in options_output if line.startswith("cells of equal feature levels")}
cell_numbers = lambda line: tuple(int(re.search(pattern + r" (\d+)", line).group(1)) for pattern in (r"\| cells", "with two or more companies", "companies in those", "keyed fraction"))
check("options run of 11:50, combinations of equal levels of the five features and an equal number of symbols to fetch: combinations; with two or more companies; companies in those; combinations in which the companies stand in the order of the keyed hash, queue as built; the same with every company counted once", (868, 425, 7776, 589, 868),
      (*cell_numbers(cell_lines["the queue as built"]), cell_numbers(cell_lines["the queue with every company counted once"])[3]), ["589 of 868", "425 hold two or more companies"], source="printed output")
to_fetch_line = next(line for line in options_output if line.startswith("all companies to fetch"))
built_500 = next(line for line in options_output if line.startswith("order | order the queue as built (five features and the count of years) | symbols_allowed 500 |"))
check("options run of 11:50, ended listings: percent of the companies in the next 500 symbols of the queue as built; percent of all companies to fetch", ("18.7", "31.8"), (re.search(r"ended_listings_percent (\S+)", built_500).group(1), re.search(r"ended listings percent (\S+)", to_fetch_line).group(1)),
      "18.7 percent of the companies in its next 500 symbols were ended listings, against 31.8 percent of all companies to fetch", source="printed output")

# ---------------------------------------------------------------- estimates 3 and 4 (section 6)
price_line = next(line for line in options_output if line.startswith("yearly price outcome"))
rho_price = re.search(r"\(price rose\) between companies ([\d.]+)", price_line).group(1)
check("options run of 11:50, the yearly 0 or 1 (price rose): training-side companies; company-years; share of its variance between companies; between calendar years", (239, 2552, "0.0596", "0.0793"),
      (int(re.search(r"\| companies (\d+)", price_line).group(1)), int(re.search(r"company-years (\d+)", price_line).group(1)), rho_price, re.search(r"\| between calendar years ([\d.]+)", price_line).group(1)),
      ["239 training-side companies", "2,552 company-years", "rho_price = 0.0596", "0.0793 between calendar years"], source="printed output")
worth = lambda years, share: years / (1 + (years - 1) * share)
for years in (3, 15):
    table_row("worth of a company's years", [years, f"{worth(years, float(rho_price)):.2f}", f"{worth(years, rho):.2f}"])
table_row("worth of a company's years", ["any number, at most", f"{1 / float(rho_price):.1f}", f"{1 / rho:.2f}"])
comparison_output = (DRAW_FOLDER / "comparison run of 2026-11-30 13.39 (output of the program).txt").read_text(encoding="utf-8").splitlines()
measures_line = next(line for line in comparison_output if line.startswith("measures of the morning"))
check("comparison run of 13:39: training-side companies with yearly price changes on disk; share between companies of the yearly 0 or 1 (price rose); T2 as that run printed it; T2 as computed here", (267, "0.0546", "8.426", "8.426"),
      (int(re.search(r"price changes on disk (\d+)", measures_line).group(1)), re.search(r"\(price rose\) ([\d.]+)", measures_line).group(1), re.search(r"T2 ([\d.]+)", measures_line).group(1), f"{t2:.3f}"), ["267 training-side companies", "0.0546"], source="printed output; T2 computed here")
squares = re.search(r"mean square of the percentile score over all companies to fetch \| return on assets ([\d.]+) \| equity against total assets ([\d.]+) \| free cash flow against total assets ([\d.]+)", to_fetch_line)
check("options run of 11:50, mean squared deviation of the percentile rank over all companies to fetch, three business measures; the value for ranks spread evenly between 0 and 1", ("0.0841", "0.0847", "0.0842", "0.0833"), (*squares.groups(), f"{1 / 12:.4f}"),
      ["0.0841, 0.0847 and 0.0842", "1 / 12 = 0.0833"], source="printed output; 1 / 12 computed here")
made_up, joining = [0.1, 0.4, 0.45, 0.8, 0.95], 0.05
sum_of_squares = lambda values: sum((value - sum(values) / len(values)) ** 2 for value in values)
check("what one more company adds to the sum of squared deviations, on made-up ranks: the difference of the two sums equals n / (n + 1) times the squared distance from the mean", True,
      abs(sum_of_squares(made_up + [joining]) - sum_of_squares(made_up) - len(made_up) / (len(made_up) + 1) * (joining - sum(made_up) / len(made_up)) ** 2) < 1e-12)
CHANCE_LABELS = {"home_economy": "home economy", "industry_division": "industry division", "size": "size", "kind": "kind", "listing": "listing"}
for line in table(OPTIONS_FOLDER / "price outcome against chance - shares between levels and random deals.tsv"):
    table_row("the price outcome between the levels, against chance", [CHANCE_LABELS.get(line["levels_of"], line["levels_of"]), line["levels"], line["share_between_levels"], line["share_that_5_percent_of_random_deals_reach_or_pass"], line["part_of_the_random_deals_at_or_above_the_share"]])

# ---------------------------------------------------------------- estimate 5 (section 7): the state of 13:40 on 2026-11-30 put together again from the copy of the queue of the keyed draw
draw = load(VARIANT / "General tools" / "price_draw.py", "price_draw_for_the_description_check")
tool = draw.price_tool()
data = draw.prepared(tool)
queue_of_the_draw = table(QUEUE_OF_THE_DRAW_COPY)
placed = {line["company_number"]: line for line in queue_of_the_draw if line[PLACE]}
by_id = {unit["id"]: unit for unit in data["given"] + data["frame"]}
not_in_the_state = [number for number in placed if number not in by_id]
if not_in_the_state:
    raise SystemExit(f"refused | {len(not_in_the_state)} companies that the copy of the queue of the draw lists with a place are neither given nor in the frame by the files on disk now; the state of 13:40 cannot be put together again")
frame = [{**by_id[number], "missing": [symbol.strip() for symbol in line["symbols_to_fetch"].split(",") if symbol.strip()]} for number, line in placed.items()]
given = [unit for unit in data["given"] if unit["id"] not in placed]
served = given + frame
row_of_company, size, levels = data["rows"], data["size"], data["levels"]
level_of = {unit["id"]: dict(levels[unit["id"]]) for unit in served}
MEASURE_NAMES = [name for name, _upper, _lower in draw.MEASURES]
NAMES = list(tool.FEATURES) + [draw.YEARS] + MEASURE_NAMES
NAME_LABELS = {**CHANCE_LABELS, draw.YEARS: "band of years"}
served_count = {name: Counter(level_of[unit["id"]][name] for unit in served) for name in NAMES}
given_count = {name: Counter(level_of[unit["id"]][name] for unit in given) for name in NAMES}
check("the state of 13:40 put together again: companies given; companies of the frame; given and frame together; companies to fetch without a year (rows of the queue without a place); all served; positions of a row; ones in the row of every company",
      (382, 7784, 8166, 397, 8563, 99, [11]), (len(given), len(frame), len(served), sum(1 for line in queue_of_the_draw if not line[PLACE]), len(served) + sum(1 for line in queue_of_the_draw if not line[PLACE]), size, sorted({len(row_of_company[unit["id"]]) for unit in served})),
      ["7,784", "8,166 companies", "8,563", "99 positions"])
listed = lambda name, chosen: "; ".join(f"{level} {served_count[name][level]:,} ({given_count[name][level]})" for level in chosen)
for name in NAMES:
    by_size = sorted(served_count[name], key=lambda level: (-served_count[name][level], level))
    if name == "home_economy":
        text = f"{listed(name, by_size[:8])}; and {len(by_size) - 8} more, of which {sum(1 for count in served_count[name].values() if count < 5)} hold fewer than 5 served companies and {sum(1 for count in served_count[name].values() if count == 1)} hold one"
    elif name in MEASURE_NAMES:
        text = "cut points " + ", ".join(minus(f"{cut:.4f}") for cut in data["cuts"][name]) + "; " + listed(name, list(draw.FIFTHS) + [draw.NO_VALUE])
    else:
        text = listed(name, by_size)
    table_row("levels of the keyed draw", [NAME_LABELS.get(name, name), len(served_count[name]), text])
check("levels of the ten features and business measures among the 8,166 companies, in all; of the six features; of the four business measures; levels present among the 382 given", (98, 74, 24, 98),
      (sum(len(counts) for counts in served_count.values()), sum(len(served_count[name]) for name in NAMES if name not in MEASURE_NAMES), sum(len(served_count[name]) for name in MEASURE_NAMES), sum(len(counts) for counts in given_count.values())), ["98 different levels", "74 levels"])
combination_counts = []
for chosen in (list(tool.FEATURES), list(tool.FEATURES) + [draw.YEARS], NAMES):
    combinations = Counter(tuple(level_of[unit["id"]][name] for name in chosen) for unit in served)
    combination_counts.append((math.prod(len(served_count[name]) for name in chosen), len(combinations), sum(1 for count in combinations.values() if count == 1)))
check("combinations of levels (possible by the numbers of levels; present among the 8,166 companies; holding one company): of the five features of the price tool; of the six features; of the six features and the four business measures",
      ((24000, 603, 287), (96000, 1127, 574), (124416000, 5216, 4290)), tuple(combination_counts), ["24,000", "603", "287", "96,000", "1,127", "574", "5,216", "4,290"])
training_served = {unit["id"] for unit in data["everyone"] + data["without_a_year"] if unit["side"] == "training"}
check("training-side served companies; of them with a value of each business measure (the companies behind the cut points)", (6789, (6711, 6722, 6711, 5879)), (len(training_served), tuple(sum(1 for number in data["medians"][name] if number in training_served) for name in MEASURE_NAMES)),
      ["6,789 served companies of the training side", "6,711, 6,722, 6,711 and 5,879"])

frame_rows, given_rows, served_rows = [row_of_company[unit["id"]] for unit in frame], [row_of_company[unit["id"]] for unit in given], [row_of_company[unit["id"]] for unit in served]
costs = [len(unit["missing"]) for unit in frame]
chance, rounds_used, _moved = draw.chances(frame_rows, costs, given_rows, size, 568, 1.0)
at_the_end = draw.ridge_matrix(size)
draw.add_rows(at_the_end, given_rows, [1.0] * len(given_rows))
draw.add_rows(at_the_end, frame_rows, chance)
inverse_at_the_end, _log_determinant = draw.invert(at_the_end)
leverages = [draw.leverage(line, inverse_at_the_end) for line in frame_rows]
bits_of = lambda leverage: math.log2(1.0 + leverage) / 2.0
check("chances at power 1 for 568 symbols, computed anew: rounds; smallest; median; largest; expected companies; expected symbols", (16, "0.0033", "0.0619", "0.3811", "514.5", "568.0"),
      (rounds_used, f"{min(chance):.4f}", f"{statistics.median(chance):.4f}", f"{max(chance):.4f}", f"{sum(chance):.1f}", f"{sum(value * cost for value, cost in zip(chance, costs)):.1f}"), ["16 rounds", "between 0.0033 and 0.3811", "0.0619", "514.5"])
check("leverage of a company of the frame at the set that the draw is expected to end with: smallest, median, largest; the bits each of these adds; h / (2 ln 2) for the smallest and the largest", ("0.0221", "0.0374", "0.2367", "0.016", "0.026", "0.153", "0.016", "0.171"),
      (f"{min(leverages):.4f}", f"{statistics.median(leverages):.4f}", f"{max(leverages):.4f}", f"{bits_of(min(leverages)):.3f}", f"{bits_of(statistics.median(leverages)):.3f}", f"{bits_of(max(leverages)):.3f}", f"{min(leverages) / (2 * math.log(2)):.3f}", f"{max(leverages) / (2 * math.log(2)):.3f}"),
      ["between 0.0221 and 0.2367", "0.0374", "between 0.016 and 0.153 bits", "0.026", "0.153 bits against 0.171"])
ranked = sorted(range(len(frame)), key=lambda index: (leverages[index], int(frame[index]["id"])))
training_ranked = [index for index in ranked if frame[index]["side"] == "training"]
example_smallest, example_largest = training_ranked[0], training_ranked[-1]
example_middle = next(index for index in ranked[len(ranked) // 2:] if frame[index]["side"] == "training")
check("the three example companies are on the training side; the first has the smallest leverage of the frame and the third the largest", (True, True, True),
      (all(frame[index]["side"] == "training" for index in (example_smallest, example_middle, example_largest)), leverages[example_smallest] == min(leverages), leverages[example_largest] == max(leverages)))
for label, index in (("smallest leverage", example_smallest), ("at the middle of the order by leverage", example_middle), ("largest leverage", example_largest)):
    unit = frame[index]
    text = "; ".join((f"{name} " if name in MEASURE_NAMES else "") + f"{level} ({served_count[name][level]:,})" for name, level in levels[unit["id"]])
    table_row("example companies", [unit["id"], label, text, costs[index], f"{leverages[index]:.4f}", f"{bits_of(leverages[index]):.3f}", f"{chance[index]:.4f}"])
THREE = MEASURE_NAMES[:3]
lacking = [index for index, unit in enumerate(frame) if any(level_of[unit["id"]][name] == draw.NO_VALUE for name in THREE)]
others = [index for index in range(len(frame)) if index not in set(lacking)]
planned = [line for line in queue_of_the_draw if line["in_the_stretch_planned"] == "yes"]
check("companies of the frame without a value of return on assets, return on equity or equity against total assets; whether they are the companies with the largest leverages; smallest and largest leverage among them; largest leverage of any other company; smallest, mean and largest chance among them; sum of their chances; mean chance of the other companies; companies of the stretch planned among them",
      (10, True, "0.1587", "0.2367", "0.1384", "0.1140", "0.2439", "0.3811", "2.44", "0.0659", 1),
      (len(lacking), set(lacking) == set(ranked[-len(lacking):]), f"{min(leverages[index] for index in lacking):.4f}", f"{max(leverages[index] for index in lacking):.4f}", f"{max(leverages[index] for index in others):.4f}", f"{min(chance[index] for index in lacking):.4f}",
       f"{statistics.fmean(chance[index] for index in lacking):.4f}", f"{max(chance[index] for index in lacking):.4f}", f"{sum(chance[index] for index in lacking):.2f}", f"{statistics.fmean(chance[index] for index in others):.4f}",
       sum(1 for line in planned if any(line[f"fifth_of_{name.replace(' ', '_')}"] == draw.NO_VALUE for name in THREE))),
      ["between 0.1587 and 0.2367", "0.1384", "between 0.1140 and 0.3811", "2.44", "0.0659"])
check("the stretch planned in the copy of the queue: companies; training side; test side; different symbols", (522, 418, 104, 568),
      (len(planned), sum(1 for line in planned if line["side"] == "training"), sum(1 for line in planned if line["side"] == "test"), len({symbol.strip() for line in planned for symbol in line["symbols_to_fetch"].split(",") if symbol.strip()})), ["522 companies", "418 of the training side and 104 of the test side"], source="copy of the queue")
symbols_of_row = lambda line: [symbol.strip() for symbol in line["symbols_to_fetch"].split(",") if symbol.strip()]
holders_of_symbol: dict[str, set] = {}
for line in queue_of_the_draw:
    for symbol in symbols_of_row(line):
        holders_of_symbol.setdefault(symbol, set()).add(line["company_number"])
shared_symbols = {symbol: holders for symbol, holders in holders_of_symbol.items() if len(holders) > 1}
planned_symbols = {symbol for line in planned for symbol in symbols_of_row(line)}
planned_companies = {line["company_number"] for line in planned}
riding = [line for line in queue_of_the_draw if line["company_number"] not in planned_companies and symbols_of_row(line) and set(symbols_of_row(line)) <= planned_symbols]
END_OF_THE_DAY = time.mktime((2026, 12, 1, 0, 0, 0, 0, 0, -1))
by_the_draw_that_day = [line for line in table(QUEUE_FOLDER / "fetch log.tsv") if START_OF_THE_DRAW <= float(line["moment"]) < END_OF_THE_DAY]
fetched_that_day, asked_that_day = {line["symbol"] for line in by_the_draw_that_day}, {line["company_number"] for line in by_the_draw_that_day}
check("symbols of the queue of the draw that two or more companies are to fetch; companies that have such a symbol; the most companies for one symbol; companies outside the stretch as written whose symbols to fetch all lie among its symbols; companies with prices at its end with them; requests by the draw on 2026-11-30 and their companies; companies not asked for on that day whose symbols were all fetched",
      (37, 74, 2, 5, 909, 143, 131, 3),
      (len(shared_symbols), len({number for holders in shared_symbols.values() for number in holders}), max(len(holders) for holders in shared_symbols.values()), len(riding), 382 + len(planned) + len(riding), len(by_the_draw_that_day), len(asked_that_day),
       sum(1 for line in queue_of_the_draw if line["company_number"] not in asked_that_day and symbols_of_row(line) and set(symbols_of_row(line)) <= fetched_that_day)),
      ["37 symbols are each to be fetched for two companies, 74 companies in all", "5 companies that stand outside the stretch as written", "up to 909 companies, not 904", "3 of the 5 had prices"], source="copy of the queue of the draw; the fetch log of 2026-11-30")
united_states = [index for index, unit in enumerate(frame) if unit["home_economy"] == "US"]
elsewhere = [index for index, unit in enumerate(frame) if unit["home_economy"] != "US"]
check("companies of the frame in the United States, their mean chance and the sum of their chances (the companies the draw is expected to take there); the same elsewhere", (6613, "0.0603", "398.9", 1171, "0.0987", "115.6"),
      (len(united_states), f"{statistics.fmean(chance[index] for index in united_states):.4f}", f"{sum(chance[index] for index in united_states):.1f}", len(elsewhere), f"{statistics.fmean(chance[index] for index in elsewhere):.4f}", f"{sum(chance[index] for index in elsewhere):.1f}"), ["6,613", "0.0603", "398.9", "1,171", "0.0987"])

at_the_given = draw.ridge_matrix(size)
draw.add_rows(at_the_given, given_rows, [1.0] * len(given_rows))
inverse_at_the_given, _log_determinant = draw.invert(at_the_given)
joining_row = frame_rows[example_largest]
leverage_at_the_given = draw.leverage(joining_row, inverse_at_the_given)
bits_before, loss_before = draw.information_and_loss(given_rows, [1.0] * len(given_rows), size, served_rows)
bits_after, loss_after = draw.information_and_loss(given_rows + [joining_row], [1.0] * (len(given_rows) + 1), size, served_rows)
crossed = [sum(inverse_at_the_given[a][b] for a in line for b in joining_row) for line in served_rows]
check("what one more company adds, shown on the third example company joining the 382 given: its leverage at that set; information before and after; the difference; log2(1 + h) / 2; the fall of the loss computed directly; the fall by the formula",
      ("0.3274", "77.9506", "78.1548", "0.20428", "0.20428", "0.0005023", "0.0005023"),
      (f"{leverage_at_the_given:.4f}", f"{bits_before:.4f}", f"{bits_after:.4f}", f"{bits_after - bits_before:.5f}", f"{bits_of(leverage_at_the_given):.5f}", f"{loss_before - loss_after:.7f}", f"{statistics.fmean(value * value for value in crossed) / (1 + leverage_at_the_given):.7f}"),
      ["0.3274", "77.9506", "78.1548", "0.20428", "0.0005023"])
leverages_at_the_given = [draw.leverage(line, inverse_at_the_given) for line in frame_rows]
check("leverage of a company of the frame at the 382 given alone: smallest, median, largest; and the bits each of these adds", ("0.0562", "0.1177", "0.3385", "0.039", "0.080", "0.210"),
      (f"{min(leverages_at_the_given):.4f}", f"{statistics.median(leverages_at_the_given):.4f}", f"{max(leverages_at_the_given):.4f}", f"{bits_of(min(leverages_at_the_given)):.3f}", f"{bits_of(statistics.median(leverages_at_the_given)):.3f}", f"{bits_of(max(leverages_at_the_given)):.3f}"),
      ["between 0.0562 and 0.3385", "0.039 to 0.210 bits"])

# ---------------------------------------------------------------- estimate 5: the comparisons of sets and of powers, read from the tables of the comparison run of 13:39 and of the repeated draws of 14:30
everyone_line = next(line for line in comparison_output if line.startswith("everyone served"))
check("comparison run of 13:39: everyone served, information in bits and loss; the 382 given alone, information in bits, percent, loss, times", ("169.68", "0.00762", "77.95", "45.9", "0.12374", "16.24"),
      re.search(r"information in bits ([\d.]+) \| loss ([\d.]+) \| the given companies alone: information in bits ([\d.]+) \(([\d.]+) percent\) \| loss ([\d.]+) \(([\d.]+) times\)", everyone_line).groups(),
      ["169.68 bits", "0.00762", "77.95 bits (45.9 percent)", "0.12374 (16.24 times)"], source="printed output")
for line in table(DRAW_FOLDER / "orders of the last fetch - what each would hold.tsv"):
    table_row("what each order would hold", [line["order"], line["companies_in_the_stretch"], line["with_the_given_companies"], line["with_the_given_information_in_bits"], line["with_the_given_information_percent_of_everyone_served"], line["with_the_given_loss"], line["with_the_given_loss_times_that_of_everyone_served"],
                                       line["with_the_given_slope_information_percent_economy_levels"], line["with_the_given_slope_information_percent_economy_and_year_levels"], line["with_the_given_volume_for_a_price_outcome_percent"]]
        + [line[f"with_the_given_variance_kept_percent_{name.replace(' ', '_')}"] for name in MEASURE_NAMES])
orders = table(DRAW_FOLDER / "orders of the last fetch - what each would hold.tsv")
best = lambda column, largest=True: (max if largest else min)(orders, key=lambda line: float(line[column]))["order"]
NO_DRAW, AS_BUILT, COUNTED_ONCE = "largest information per symbol at every step (no draw)", "the price queue as built (five features and the count of years)", "the price queue with every company counted once"
by_loss = [line["order"] for line in sorted(orders, key=lambda line: float(line["with_the_given_loss"]))]
volumes = [float(line["with_the_given_volume_for_a_price_outcome_percent"]) for line in orders]
equity = {line["order"]: line["with_the_given_variance_kept_percent_equity_against_total_assets"] for line in orders}
check("which order holds most by each estimate: information in bits; lowest loss; the two orders with the highest loss; estimate 1 in both forms; estimate 3, smallest and largest percent; estimate 4 for the four business measures; the percent of the spread of equity against total assets that the two queues keep, and whether these are the two smallest",
      (NO_DRAW, "keyed draw, power 4", {AS_BUILT, COUNTED_ONCE}, (AS_BUILT, AS_BUILT), ("9.3", "10.9"), ("keyed draw, power 4", NO_DRAW, NO_DRAW, NO_DRAW), ("85.8", "87.2"), True),
      (best("with_the_given_information_in_bits"), by_loss[0], set(by_loss[-2:]), (best("with_the_given_slope_information_percent_economy_levels"), best("with_the_given_slope_information_percent_economy_and_year_levels")), (f"{min(volumes):.1f}", f"{max(volumes):.1f}"),
       tuple(best(f"with_the_given_variance_kept_percent_{name.replace(' ', '_')}") for name in MEASURE_NAMES), (equity[AS_BUILT], equity[COUNTED_ONCE]), sorted(float(value) for value in equity.values())[:2] == sorted((float(equity[AS_BUILT]), float(equity[COUNTED_ONCE])))),
      ["between 9.3 and 10.9 percent", "85.8 and 87.2 percent"], source="table")
repeated = table(DRAW_FOLDER / "repeated draws - information and loss at each power.tsv")
ranges = {line["power"]: (line["2.5_percent_lie_below"], line["97.5_percent_lie_below"]) for line in repeated if line["quantity"] == "information in bits"}
check("repeated draws of 14:30: seed texts; the range in which 95 of 100 single draws lie, information in bits, at power 1 and at power 2", ({"200"}, ("102.67", "104.00"), ("105.31", "106.38")), ({line["draws_with_other_seed_texts"] for line in repeated}, ranges["1"], ranges["2"]),
      ["between 102.67 and 104.00 bits", "between 105.31 and 106.38"], source="table")
pairs = table(DRAW_FOLDER / "repeated draws - one power against another, seed text by seed text.tsv")
for line in pairs:
    table_row("one power against another", [line["comparison"], f"{line['seed_texts_in_which_the_first_has_more_information']} of {line['seed_texts']}", line["mean_gain_of_information_in_bits"], line["standard_deviation_of_the_gain"], line["smallest_gain"], line["mean_gain_as_percent_of_the_second"],
                                      f"{line['seed_texts_in_which_the_first_has_the_lower_loss']} of {line['seed_texts']}", line["mean_fall_of_the_loss"], line["standard_deviation_of_the_fall"], line["smallest_fall"], line["mean_fall_as_percent_of_the_second"]])
BOUND = "if_none_of_the_seed_texts_went_the_other_way_the_share_of_all_seed_texts_that_would_is_below_this_percent_with_95_percent_confidence"
check("with none of 200 seed texts going the other way, the share of all seed texts that would is below this percent with 95 percent confidence: as the table states it; as 100 * (1 - 0.05^(1/200)) computed here", ({"1.5"}, "1.49"), ({line[BOUND] for line in pairs}, f"{(1 - 0.05 ** (1 / 200)) * 100:.2f}"),
      "below 1.49 percent", source="table; computed here")
for line in table(DRAW_FOLDER / "companies given - against random sets of the same number.tsv"):
    table_row("the companies given against random sets", [line["set"], line["information_in_bits"], line["loss"], line["random_sets_with_at_least_this_information"], line["random_sets_with_a_loss_at_least_this_high"]])
distances = {line["stratum_or_measure"]: line for line in table(DRAW_FOLDER / "companies given - how their levels differ from all served companies.tsv")}
check("distance between the shares of the levels among the 382 given and among all 8,166: features and measures; of them with a distance above the largest of 200 random sets; home economy (distance; random sets, mean; largest); free cash flow against total assets (distance; largest of the random sets)",
      (10, 9, ("0.648", "0.050", "0.083"), ("0.077", "0.078")),
      (len(distances), sum(1 for line in distances.values() if float(line["distance_of_the_shares_given_against_all_served"]) > float(line["largest_of_the_random_sets"])),
       tuple(distances["home_economy"][column] for column in ("distance_of_the_shares_given_against_all_served", "the_same_distance_for_random_sets_mean", "largest_of_the_random_sets")),
       tuple(distances["free cash flow against total assets"][column] for column in ("distance_of_the_shares_given_against_all_served", "largest_of_the_random_sets"))),
      ["0.648", "0.083", "0.077 against a largest of 0.078"], source="table")
yardsticks = table(DRAW_FOLDER / "other yardsticks - the same stretches measured in other ways.tsv")
kept = [float(line["percent_of_everyone_served"]) for line in yardsticks if line["power"] == "1"]
held = all(line[column] == line["seed_texts"] == "50" for line in yardsticks if line["power"] != "0" for column in ("seed_texts_with_more_information_than_power_0", "seed_texts_with_a_lower_loss_than_power_0")) and \
       all(line[column] == "50" for line in yardsticks if line["power"] == "2" for column in ("seed_texts_with_more_information_than_power_1", "seed_texts_with_a_lower_loss_than_power_1"))
check("other yardsticks: yardsticks; the percent of everyone's information that the power 1 draw keeps, smallest and largest; whether the order of the powers held in 50 of 50 seed texts under each, for the information and for the loss", (4, "50.6", "69.8", True),
      (len({line["yardstick"] for line in yardsticks}), f"{min(kept):.1f}", f"{max(kept):.1f}", held), ["between 50.6 and 69.8 percent", "50 of 50"], source="table")
check("companies with prices at the end if every request is answered; the 382 given as a percent of them; the 904 as a percent of all 8,563 served companies", (904, "42", "10.6"), (382 + len(planned), f"{382 / (382 + len(planned)) * 100:.0f}", f"{(382 + len(planned)) / 8563 * 100:.1f}"), ["904", "42 percent", "10.6 percent"])

# ---------------------------------------------------------------- quoted words
student_words = re.findall(r"“([^”]+)”", DESCRIPTION)
evidence = "".join(path.read_text(encoding="utf-8") for name in ("twenty-sixth", "thirty-fourth") for path in sorted((VARIANT / "Log evidence").glob(f"Your messages word for word (2026-11-30, {name} copy*")))
not_found = [words for words in student_words if words not in RECORD and words not in evidence]
check("passages in curly quotes (the student's words); of them not found word for word in the decision record or in the copies of the student's messages", (STATED_PASSAGES, []), (len(student_words), not_found), source="the decision record and the evidence copies")
own_words = {
    "No price outcome could be used: prices are on disk for 7 symbols.": TIER_FOLDER / "report (written by the AI, 2026-11-27).md",
    "The size of the cut and the strata are the student's choices; nothing was drawn.": TIER_FOLDER / "report (written by the AI, 2026-11-27).md",
    "where the strata differ; by how much is not computed": TIER_FOLDER / "report (written by the AI, 2026-11-27).md",
    "No relation with a price was tested": TIER_FOLDER / "report (written by the AI, 2026-11-27).md",
    "drawn by the keyed order within strata of industry division, size and listing state": SCOPE_FOLDER / "report (written by the AI, 2026-11-27).md",
    "is then a best set for its number of symbols": VARIANT / "Data collection pipeline.md",
    "no model was built": VARIANT / "AI use and decision record.md",
    "the first k companies of the order against k random ones, scored by log10 likelihood": HERE / "the AI's recap in chat of 2026-11-30 08.30 (copy from the session transcript).md",
}
not_in_file = [words for words, path in own_words.items() if words not in path.read_text(encoding="utf-8") or f'"{words}"' not in DESCRIPTION]
check("passages of the AI's own earlier texts in straight quotes; of them not found in the file named or not in the description", (8, []), (len(own_words), not_in_file), source="the files named")

if PRINT_ROWS:
    before = ""
    for which, text in rows_expected:
        if which != before:
            print(f"\n[{which}]")
            before = which
        print(text)
    print(f"\npassages in curly quotation marks in the description now | {len(student_words)}")
    sys.exit(0)

for which, text in rows_expected:
    wanted = re.sub(r"(\d)(?=\D*$)", lambda match: str((int(match.group(1)) + 1) % 10), text, count=1) if PLANT_ROWS else text
    results.append((f"row of the description's table \"{which}\": {text[:70]}", "stands in the description", "stands in the description" if wanted in DESCRIPTION else "missing", wanted in DESCRIPTION, "built here from a table or from the state of 13:40", [] if wanted in DESCRIPTION else [wanted]))

failed = 0
for name, stated, computed, passed, source, missing in results:
    failed += not passed
    print(f"{name} | stated {stated} | {source} {computed} | {'pass' if passed else 'FAIL'}" + (f" | not in the description: {missing}" if missing else ""))
same = all(hashlib.sha256(copy.read_bytes()).hexdigest() == hashlib.sha256((QUEUE_FOLDER / original).read_bytes()).hexdigest() for copy, original in ((WEIGHTS_COPY, "feature weights.tsv"), (STRETCH_COPY, "queue - what a stretch from the start holds.tsv")))
print(f"for information, no check | the queue's two tables in Processed data/Price collection still equal the copies of 10:02 in this folder | {'yes' if same else 'no: the price loop has written them anew'}")
print(f"checks | {len(results)} | failed | {failed}")
sys.exit(1 if failed else 0)
