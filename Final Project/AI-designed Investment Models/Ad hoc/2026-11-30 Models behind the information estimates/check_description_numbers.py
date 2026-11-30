#!/usr/bin/env python3
"""Recomputes or reads again the numbers of `description (written by the AI, 2026-11-30).md` of this folder and says for each whether the description holds it.

Written by the AI (Claude Fable 5.2) on 2026-11-30 (the student's rule on numeric checks, decision record, entry 20).
Each check has a name, the value the description states, the value found here, and the text that must stand in the description.
Where it can, the value is computed here with lines of this script: the cells, the pooled percent, T2, the information of the full set and the score view are computed from the project's tables with the functions of the tier program of 2026-11-27 for reading and with this script's own arithmetic for the rest; the half points, the effective counts and the gains of F are computed with this script's own formulas, not with the price tool's functions.
Where a number is the output of a long computation of another program, it is read from that program's table or printed output, and the check says "table" or "printed output".
The queue's two tables are read from the copies in this folder (the running price loop writes the originals anew); one line at the end says whether the originals still equal the copies. That line is no check and cannot fail.
`--plant-error NAME` makes the stated value of that check wrong, to show that the check can fail.
It reads tables and writes nothing. Bounds: the largest input is the profit table (about 10 MB), read row by row by the tier program's function; every other input is a table or a text of at most a few megabytes.
Output: one labelled line per check. Exit code 1 if a check fails.
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import math
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
TIER_FOLDER = VARIANT / "Ad hoc" / "2026-11-27 Philippines, missing economy data, progress and cost"
SCOPE_FOLDER = VARIANT / "Ad hoc" / "2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)"
SEARCH_FOLDER = VARIANT / "Ad hoc" / "2026-11-26 Search methods"
QUEUE_FOLDER = VARIANT / "Processed data" / "Price collection"
RECORD = (VARIANT / "AI use and decision record.md").read_text(encoding="utf-8")
DESCRIPTION = (HERE / "description (written by the AI, 2026-11-30).md").read_text(encoding="utf-8")
WEIGHTS_COPY = HERE / "feature weights as they stood at the queue build of 2026-11-30 10.02 (copy).tsv"
STRETCH_COPY = HERE / "queue - what a stretch from the start holds, as it stood at the queue build of 2026-11-30 10.02 (copy).tsv"
PRINTED_WEIGHTS = HERE / "weights as the tool would measure them at 2026-11-30 10.37 (output of the program, nothing written).txt"
PRINTED_REPORT_CHECK = HERE / "check of the report of 2026-11-27, run again on 2026-11-30 10.34 (output of the program).txt"
PLANT = sys.argv[sys.argv.index("--plant-error") + 1] if "--plant-error" in sys.argv else ""
results = []


def table(path: Path, delimiter: str = "\t") -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter=delimiter))


def check(name: str, stated, computed, in_description: str | list[str] = "", source: str = "computed here") -> None:
    if name == PLANT:
        stated = stated + 1 if isinstance(stated, (int, float)) else str(stated) + " (planted)"
    texts = [in_description] if isinstance(in_description, str) else in_description
    missing = [text for text in texts if text and text not in DESCRIPTION]
    results.append((name, stated, computed, stated == computed and not missing, source, missing))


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
check("information of the full set and standard error, economy levels free; economy and year levels free", ("46.10", "0.147", "23.02", "0.208"),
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
      ["500 pairs a year (10.9 percent of the U.S. pairs) keep 94.1 percent", "98.1 percent with year levels free too"], source="table")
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

# ---------------------------------------------------------------- quoted words
student_words = re.findall(r"“([^”]+)”", DESCRIPTION)
evidence = "".join(path.read_text(encoding="utf-8") for path in sorted((VARIANT / "Log evidence").glob("Your messages word for word (2026-11-30, twenty-sixth copy*")))
not_found = [words for words in student_words if words not in RECORD and words not in evidence]
check("passages in curly quotes (the student's words); of them not found word for word in the decision record or in the copy of the message of 10:28", (24, []), (len(student_words), not_found), source="the decision record and the evidence copy")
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

failed = 0
for name, stated, computed, passed, source, missing in results:
    failed += not passed
    print(f"{name} | stated {stated} | {source} {computed} | {'pass' if passed else 'FAIL'}" + (f" | not in the description: {missing}" if missing else ""))
same = all(hashlib.sha256(copy.read_bytes()).hexdigest() == hashlib.sha256((QUEUE_FOLDER / original).read_bytes()).hexdigest() for copy, original in ((WEIGHTS_COPY, "feature weights.tsv"), (STRETCH_COPY, "queue - what a stretch from the start holds.tsv")))
print(f"for information, no check | the queue's two tables in Processed data/Price collection still equal the copies of 10:02 in this folder | {'yes' if same else 'no: the price loop has written them anew'}")
print(f"checks | {len(results)} | failed | {failed}")
sys.exit(1 if failed else 0)
