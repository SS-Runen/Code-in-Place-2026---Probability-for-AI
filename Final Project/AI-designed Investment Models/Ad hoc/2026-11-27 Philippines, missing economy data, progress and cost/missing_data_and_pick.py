#!/usr/bin/env python3
"""Two explorations asked for by the student on 2026-11-27 at 15:03 (decision record, entry 387): how a model can be told that an economy measure is missing, and how to pick companies so that cost falls and little information is lost.

Written by the AI (Claude Fable 5.2). One-off analysis; it reads tables and downloads of the project and changes none. Everything that uses an outcome uses the training side only (entry 144).

Command `missing`: four ways to treat a missing measure x in the line  y = a + b * x + noise  (y: percent of companies with a higher profit than the year before; x: GDP growth).
    zero      x is set to 0
    mean      x is set to the mean of the known values
    flag      as mean, and the model gets a second number, 1 where x is missing and 0 elsewhere, with its own coefficient
    spread    as flag, and the prediction is made wider: variance = noise variance + b^2 * (variance of x), which is what the line gives when x is unknown and is averaged over
  Part 1 is SIMULATED: 20,000 made-up cells from the line fitted to the United States on the training side, with x hidden in about 30 percent of them, once at random and once more often where x is low.
  Part 2 uses the real training cells with 20 or more pairs, with x hidden in a keyed 30 percent of them (the hiding is made up; the values are real).
  For each way: the mean error of the prediction, the share of hidden cells inside the 90 percent interval, and the score (mean log10 of the predictive density; higher is better).
Command `pick`: what the covered set keeps of the information on a slope of GDP growth when the United States is cut to at most n pairs of fiscal years a year, and by how much the standard error of a company-level relation widens when only a part of the companies is taken.
Each command writes one table into this folder and refuses to replace it unless --overwrite is given. Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import math
import random
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
Z90 = 1.6448536269514722
SEED_TEXT = "simulated cells for the exploration of missing measures, 2026-11-27"


def ablation():
    spec = importlib.util.spec_from_file_location("ablation_by_tier", HERE / "ablation_by_tier.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write(path: Path, rows: list[dict], overwrite: bool) -> None:
    if path.exists() and not overwrite:
        raise SystemExit(f"refused | the table exists; pass --overwrite to replace it | {path.name}")
    with open(path, "w" if overwrite else "x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"table | {path.name} | rows {len(rows)}")


def log10_density(error: float, variance: float) -> float:
    return (-0.5 * math.log(2 * math.pi * variance) - error * error / (2 * variance)) / math.log(10)


def judge(name: str, where: str, predictions: list[tuple[float, float, float]]) -> dict:
    """predictions: (true y, predicted mean, predictive variance) for the cells whose x is hidden."""
    errors = [mean - y for y, mean, _variance in predictions]
    inside = sum(1 for y, mean, variance in predictions if abs(y - mean) <= Z90 * math.sqrt(variance))
    row = {"data": where, "way": name, "cells_with_x_hidden": len(predictions), "mean_error_points": f"{statistics.fmean(errors):.3f}", "root_mean_squared_error": f"{math.sqrt(statistics.fmean(e * e for e in errors)):.3f}",
           "percent_inside_the_90_percent_interval": f"{inside / len(predictions) * 100:.1f}", "score_mean_log10_density": f"{statistics.fmean(log10_density(y - mean, variance) for y, mean, variance in predictions):.4f}"}
    print("missing | " + " | ".join(f"{key} {value}" for key, value in row.items()))
    return row


def four_ways(where: str, known: list[tuple[float, float]], hidden_fit: list[float], hidden_test: list[float]) -> list[dict]:
    """known: (x, y) of cells with x seen. hidden_fit: y of cells with x hidden that the model may learn from. hidden_test: y of cells with x hidden that are predicted."""
    mean_x, mean_y = statistics.fmean(x for x, _y in known), statistics.fmean(y for _x, y in known)
    slope = sum((x - mean_x) * (y - mean_y) for x, y in known) / sum((x - mean_x) ** 2 for x, _y in known)
    intercept = mean_y - slope * mean_x
    noise = sum((y - intercept - slope * x) ** 2 for x, y in known) / (len(known) - 2)
    variance_x = statistics.variance(x for x, _y in known)
    shift = statistics.fmean(hidden_fit) - (intercept + slope * mean_x)          # the coefficient of the flag
    extra = statistics.fmean((y - intercept - slope * mean_x - shift) ** 2 for y in hidden_fit) - noise   # what the hidden cells show beyond the noise
    return [judge("zero", where, [(y, intercept, noise) for y in hidden_test]),
            judge("mean", where, [(y, intercept + slope * mean_x, noise) for y in hidden_test]),
            judge("flag", where, [(y, intercept + slope * mean_x + shift, noise) for y in hidden_test]),
            judge("spread", where, [(y, intercept + slope * mean_x + shift, noise + slope ** 2 * variance_x) for y in hidden_test]),
            judge("spread, learned from the hidden cells themselves", where, [(y, intercept + slope * mean_x + shift, noise + max(extra, 0.0)) for y in hidden_test])]


def command_missing(arguments: argparse.Namespace) -> int:
    A = ablation()
    scope = A.scope_module()
    companies = [row for row in A.companies_with_tier(scope) if row["tier"] in "ABC" and row["data_path"] == A.PATH_PROFIT]
    measure = scope.yearly_measures(scope.economy_series(VARIANT / "Data downloads"))[A.GDP]
    raw = scope.profit_cells(companies, VARIANT)
    cells = [{"economy": code, "year": year, "n": cell["pairs"], "p": cell["rose"] / cell["pairs"] * 100, "x": measure[code][year]} for (code, year), cell in raw.items() if code in measure and year in measure[code] and cell["pairs"] >= 20]
    usa = [cell for cell in cells if cell["economy"] == "US"]
    fit = A.within_slope(usa)
    noise_sd = math.sqrt(fit["residual"] / fit["degrees"])
    mean_x, sd_x = statistics.fmean(cell["x"] for cell in usa), statistics.stdev(cell["x"] for cell in usa)
    level = statistics.fmean(cell["p"] for cell in usa) - fit["slope"] * mean_x
    print(f"line of the United States, training side | cells {len(usa)} | slope {fit['slope']:.3f} | level {level:.2f} | noise, standard deviation {noise_sd:.3f} | GDP growth: mean {mean_x:.3f}, standard deviation {sd_x:.3f}")
    generator = random.Random(int(hashlib.sha256(SEED_TEXT.encode("utf-8")).hexdigest()[:16], 16))
    made = [(x, level + fit["slope"] * x + generator.gauss(0, noise_sd)) for x in (generator.gauss(mean_x, sd_x) for _ in range(20000))]
    low = sorted(x for x, _y in made)[int(0.3 * len(made))]
    rows = []
    for where, hide in (("SIMULATED, x hidden at random", lambda x: generator.random() < 0.30), ("SIMULATED, x hidden more often where it is low", lambda x: generator.random() < (0.60 if x < low else 0.17))):
        marks = [hide(x) for x, _y in made]
        known = [pair for pair, mark in zip(made, marks) if not mark]
        hidden = [y for (x, y), mark in zip(made, marks) if mark]
        rows += four_ways(where, known, hidden[::2], hidden[1::2])
    by_economy: dict[str, list[dict]] = {}
    for cell in cells:
        by_economy.setdefault(cell["economy"], []).append(cell)
    centred = []
    for members in by_economy.values():
        mean_p, mean_x_e = statistics.fmean(cell["p"] for cell in members), statistics.fmean(cell["x"] for cell in members)
        for cell in members:
            hide = int(hashlib.sha256(f"hide|{cell['economy']}|{cell['year']}".encode("utf-8")).hexdigest()[:8], 16) % 100 < 30
            centred.append((cell["x"] - mean_x_e, cell["p"] - mean_p, hide))
    known = [(x, y) for x, y, hide in centred if not hide]
    hidden = [y for _x, y, hide in centred if hide]
    rows += four_ways(f"real training cells of the covered economies ({len(centred)} cells with 20 or more pairs, each taken from its economy's mean), x hidden in a keyed 30 percent", known, hidden[::2], hidden[1::2])
    write(HERE / "missing measure - four ways compared.tsv", rows, arguments.overwrite)
    return 0


def command_pick(arguments: argparse.Namespace) -> int:
    A = ablation()
    scope = A.scope_module()
    everyone = A.companies_with_tier(scope)
    companies = [row for row in everyone if row["tier"] in "ABC" and row["data_path"] == A.PATH_PROFIT]
    measure = scope.yearly_measures(scope.economy_series(VARIANT / "Data downloads"))[A.GDP]
    raw = scope.profit_cells(companies, VARIANT)
    pooled = sum(cell["rose"] for cell in raw.values()) / sum(cell["pairs"] for cell in raw.values()) * 100
    v1 = pooled * (100 - pooled)
    cells = [{"economy": code, "year": year, "n": cell["pairs"], "p": cell["rose"] / cell["pairs"] * 100, "x": measure[code][year]} for (code, year), cell in raw.items() if code in measure and year in measure[code]]
    large = [cell for cell in cells if cell["n"] >= 20]
    fit = A.within_slope(large)
    t2 = max(0.0, fit["residual"] / fit["degrees"] - sum(v1 / cell["n"] for cell in large) / len(large))
    low, high = sorted(cell["x"] for cell in cells)[int(0.05 * len(cells))], sorted(cell["x"] for cell in cells)[int(0.95 * len(cells)) - 1]
    held = [{**cell, "x": min(max(cell["x"], low), high)} for cell in cells]
    full = (A.information_one_way(held, t2, v1), A.information_two_way(held, t2, v1))
    core = [row for row in everyone if row["tier"] in "ABC" and A.is_core(row)]
    abroad = sum(1 for row in core if row["home_economy"] != "US")
    usa_pairs = statistics.fmean(cell["n"] for cell in cells if cell["economy"] == "US")
    print(f"covered set, training side | cells {len(cells)} | T2 {t2:.3f} | V1 {v1:.1f} | GDP growth held within {low:.2f} and {high:.2f} | United States, mean pairs a year {usa_pairs:.0f} | companies of the core set: {len(core)}, outside the United States {abroad}")
    rows = []
    for cap in (100, 250, 500, 1000, 2000, 10 ** 9):
        capped = [{**cell, "n": min(cell["n"], cap)} if cell["economy"] == "US" else cell for cell in held]
        one, two = A.information_one_way(capped, t2, v1), A.information_two_way(capped, t2, v1)
        row = {"united_states_pairs_a_year_at_most": "every pair" if cap == 10 ** 9 else cap, "percent_of_the_pairs_of_the_united_states_kept": f"{min(cap, usa_pairs) / usa_pairs * 100:.1f}",
               "information_kept_percent_economy_levels_free": f"{one / full[0] * 100:.1f}", "information_kept_percent_economy_and_year_levels_free": f"{two / full[1] * 100:.1f}"}
        rows.append(row)
        print("pick, economy-level relation | " + " | ".join(f"{key} {value}" for key, value in row.items()))
    write(HERE / "pick - information kept when the United States is cut.tsv", rows, arguments.overwrite)
    for number in (500, 1000, 2000, len(core) - abroad):
        kept = abroad + number
        print(f"pick, company-level relation | every covered company outside the United States ({abroad}) and {number} of the United States | companies {kept} of {len(core)} | standard error against the whole set, times {math.sqrt(len(core) / kept):.2f}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("missing", "pick"):
        commands.add_parser(name).add_argument("--overwrite", action="store_true")
    arguments = parser.parse_args()
    return {"missing": command_missing, "pick": command_pick}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main())
