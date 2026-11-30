#!/usr/bin/env python3
"""What is lost when companies are left out by the tier of their home economy: features, spread of economy measures, and the information that the data hold on a slope between an economy measure and a profit outcome.

Written by the AI (Claude Fable 5.2) on 2026-11-27 under the student's permission of that day (decision record, entry 379): "you may analyze how much diversity, variance, and potentially informative data features or measures would be lost when removing companies based on data tier ... by setting up models, describing them with equations, and using those equations to reduce the need for full analysis pipelines".
One-off analysis; it reads tables and downloads of the project and changes none. It loads the program of the morning's scope analysis by its path for four of its functions (the companies table, the economy series, the yearly measures, the profit cells), so that none of them is written a second time.

The model behind the part on information (the equations are also in the report of this folder):
  A cell is one home economy e in one year t. n = fiscal-year pairs of TRAINING-side companies in the cell; p = percent of them with a higher profit than in the fiscal year before; x = an economy measure of e in t.
      p[e,t] = a[e] + b * x[e,t] + u[e,t] + s[e,t]
  a[e]: the economy's own level. u: what moves all companies of a cell together and is not x, variance T2 ("tau squared"). s: sampling noise of a share, variance V1 / n with V1 = P * (100 - P), P the pooled percent.
  Weight of a cell:              w = 1 / (T2 + V1 / n)
  Information on b, economy levels free:   I = sum over cells of w * (x - weighted mean of x in the cell's economy)^2          standard error of b = 1 / sqrt(I)
  Information on b, economy levels and year levels free: 1 / (the b-entry of the inverse of X'WX), X = x, one column per economy, one per year but one.
  Derivative with respect to the size of one cell:   dI/dn = (x - mean)^2 * V1 / (T2 * n + V1)^2, which falls with n squared; a cell reaches half of its largest possible weight 1/T2 at n = V1 / T2.
  T2 is estimated from the cells with 20 or more pairs: (sum of squared residuals of the line with economy levels) / (cells - economies - 1), less the mean of V1 / n over those cells; not below 0.
Everything in that part uses the training side only (rule of the master split, decision record, entry 144). Counts of companies and of features use both sides and no outcome.

Commands: `sizes` (writes the table of company sizes in U.S. dollars for companies that do not report in dollars), `features`, `spread`, `information`, `leverage` (which cells give most of the information, and the shares of the sets when extreme values or small cells are taken out). Each writes its table into this folder and refuses to replace it unless --overwrite is given.
Bounds: the archive of tagged facts is opened once and only the members of the companies asked for are read (each at most MAX_MEMBER_BYTES).
Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import math
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
SCOPE_FOLDER = VARIANT / "Ad hoc" / "2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)"
FACTS = VARIANT / "Data downloads" / "SEC company facts" / "companyfacts.zip"
MAX_MEMBER_BYTES = 80_000_000
ANNUAL_FORMS = ("10-K", "20-F", "40-F", "10-K/A", "20-F/A", "40-F/A")
NOT_OPERATING = ("shell company formed to buy a business", "commodity pool or trust holding one asset")
PATH_PROFIT = "tagged facts, profit by fiscal year"
YEARS = [str(year) for year in range(2011, 2026)]
MIN_PAIRS_FOR_T2 = 20
SIZE_GROUPS = (("below 10 million", 0.0, 1e7), ("10 to 100 million", 1e7, 1e8), ("100 million to 1 billion", 1e8, 1e9), ("1 to 10 billion", 1e9, 1e10), ("10 billion or more", 1e10, math.inf))
GDP = "GDP growth, percent (World Bank NY.GDP.MKTP.KD.ZG)"
# name of the set, test on (tier letter, home economy)
SETS = [
    ("tiers A to E (every company with a home economy)", lambda tier, code: tier in "ABCDE"),
    ("tiers A to D", lambda tier, code: tier in "ABCD"),
    ("tiers A to C", lambda tier, code: tier in "ABC"),
    ("tiers A and B", lambda tier, code: tier in "AB"),
    ("tier A", lambda tier, code: tier == "A"),
    ("United States only", lambda tier, code: code == "US"),
    ("tiers A to E without the United States", lambda tier, code: tier in "ABCDE" and code != "US"),
    ("A to E without tier B", lambda tier, code: tier in "ACDE"),
    ("A to E without tier C", lambda tier, code: tier in "ABDE"),
    ("A to E without tiers D and E (the same as tiers A to C)", lambda tier, code: tier in "ABC"),
]


def scope_module():
    """Load the morning's program by its path (an analysis of the same day; nothing of the pipeline depends on it)."""
    spec = importlib.util.spec_from_file_location("scope_of_collection", SCOPE_FOLDER / "scope_of_collection.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def table(path: Path):
    with open(path, encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle, delimiter="\t")


def write_table(path: Path, rows: list[dict], overwrite: bool) -> None:
    if path.exists() and not overwrite:
        raise SystemExit(f"refused | the table exists; pass --overwrite to replace it | {path.name}")
    with open(path, "w" if overwrite else "x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"table | {path.name} | rows {len(rows)}")


def companies_with_tier(scope) -> list[dict]:
    tier_of = {row["home_economy"]: row["tier"][:1] for row in table(HERE / "economies - companies, series on disk, sources read, tier.tsv")}
    rows = scope.read_companies(HERE)
    for row in rows:
        row["tier"] = tier_of[row["home_economy"]] if row["home_economy"] else "U"
    return rows


def is_core(row: dict) -> bool:
    """Profit by fiscal year, 5 or more fiscal years with a listed price, an operating business: the set O4 of the morning's analysis."""
    return row["data_path"] == PATH_PROFIT and row["years_with_profit_and_price"] >= 5 and row["finer_kind"] not in NOT_OPERATING and row["kind"] not in NOT_OPERATING


def inverse_herfindahl(counts) -> float:
    total = sum(counts)
    return 1.0 / sum((count / total) ** 2 for count in counts) if total else 0.0


def command_sizes(arguments: argparse.Namespace) -> int:
    scope = scope_module()
    companies = companies_with_tier(scope)
    economy = scope.tool("economy_files")
    rates = economy.bis_values(VARIANT / "Data downloads" / economy.BIS_FILES["exchange rate against the U.S. dollar, yearly average"][0], "REF_AREA")
    wanted = [row for row in companies if row["reporting_currency"] not in ("", "USD") and row["data_path"] == PATH_PROFIT]
    out, reasons = [], Counter()
    with zipfile.ZipFile(FACTS) as archive:
        names = set(archive.namelist())
        for row in wanted:
            currency = row["reporting_currency"]
            area = "XM" if currency == "EUR" else scope.CURRENCY_ECONOMY.get(currency, "")
            member = f"CIK{int(row['company_number']):010d}.json"
            entry = {"company_number": row["company_number"], "reporting_currency": currency, "area_of_the_exchange_rate": area, "largest_total_assets_in_own_currency": "", "year_of_that_value": "", "currency_units_per_dollar_that_year": "", "largest_total_assets_usd": "", "why_none": ""}
            best = None
            if member not in names:
                entry["why_none"] = "no file of tagged facts"
            elif archive.getinfo(member).file_size > MAX_MEMBER_BYTES:
                entry["why_none"] = "file larger than the bound"
            else:
                facts = json.loads(archive.read(member)).get("facts", {})
                for taxonomy in ("us-gaap", "ifrs-full"):
                    for item in facts.get(taxonomy, {}).get("Assets", {}).get("units", {}).get(currency, []):
                        if item.get("form") in ANNUAL_FORMS and isinstance(item.get("val"), (int, float)) and "2010" <= str(item.get("end", ""))[:4] <= "2025" and (best is None or item["val"] > best[0]):
                            best = (float(item["val"]), str(item["end"])[:4])
                if best is None:
                    entry["why_none"] = "no total assets in the reporting currency in an annual report of 2010 to 2025"
            if best is not None:
                rate = rates.get(area, {}).get(best[1])
                entry.update({"largest_total_assets_in_own_currency": f"{best[0]:.0f}", "year_of_that_value": best[1]})
                if rate:
                    entry.update({"currency_units_per_dollar_that_year": f"{rate:.6f}", "largest_total_assets_usd": f"{best[0] / rate:.0f}"})
                else:
                    entry["why_none"] = "no yearly exchange rate on disk for this currency and year"
            reasons[entry["why_none"] or "converted"] += 1
            out.append(entry)
    print(f"companies with profit by fiscal year that report in another currency than the dollar | {len(wanted)} | " + " | ".join(f"{reason} {count}" for reason, count in reasons.most_common()))
    write_table(HERE / "sizes in U.S. dollars of companies that report in another currency.tsv", out, arguments.overwrite)
    return 0


def size_group(value: float | None) -> str:
    if value is None or value <= 0:
        return "not known"
    return next(name for name, low, high in SIZE_GROUPS if low <= value < high)


def sizes_usd(companies: list[dict]) -> dict[str, float | None]:
    """Largest total assets in U.S. dollars: the project's size table for companies that report in dollars; the converted table of this folder for the others; None where neither gives a positive number."""
    own = {row["company_number"]: float(row["largest_total_assets_usd"]) for row in table(HERE / "sizes in U.S. dollars of companies that report in another currency.tsv") if row["largest_total_assets_usd"]}
    dollars = {row["company_number"]: float(row["largest_total_assets_usd"] or 0) for row in table(VARIANT / "Processed data" / "Essential items" / "size by company.tsv")}
    result = {}
    for row in companies:
        number = row["company_number"]
        value = own.get(number) if row["reporting_currency"] not in ("", "USD") else dollars.get(number)
        result[number] = value if value and value > 0 else None
    return result


def command_features(arguments: argparse.Namespace) -> int:
    scope = scope_module()
    companies = [row for row in companies_with_tier(scope) if is_core(row) and row["tier"] != "U"]
    sizes = sizes_usd(companies)
    known_before = sum(1 for row in companies if row["largest_total_assets"] not in ("not on file",) and not (row["reporting_currency"] not in ("", "USD") and row["largest_total_assets"] == "below 10 million"))
    print(f"companies with profit by fiscal year, 5 or more fiscal years with a listed price, an operating business and a home economy | {len(companies)} | by tier | {dict(sorted(Counter(row['tier'] for row in companies).items()))}")
    wrong = [row for row in companies if row["reporting_currency"] not in ("", "USD") and row["largest_total_assets"] == "below 10 million"]
    print(f"of them, reporting in another currency and put into the size group 'below 10 million' by the morning's table | {len(wrong)} | their size group after conversion | {dict(Counter(size_group(sizes[row['company_number']]) for row in wrong).most_common())} | companies of the set whose size the morning's table had right or as not on file | {known_before}")
    out = []
    for name, keep in SETS:
        members = [row for row in companies if keep(row["tier"], row["home_economy"])]
        if not members:
            continue
        logs = [math.log10(sizes[row["company_number"]]) for row in members if sizes[row["company_number"]]]
        groups = Counter(size_group(sizes[row["company_number"]]) for row in members)
        divisions = Counter(row["industry_division"] for row in members)
        mean_log = sum(logs) / len(logs)
        entry = {"set": name, "companies": len(members), "fiscal_years_with_profit_and_price": sum(row["years_with_profit_and_price"] for row in members),
                 "home_economies": len({row["home_economy"] for row in members}), "effective_number_of_home_economies": f"{inverse_herfindahl(Counter(row['home_economy'] for row in members).values()):.2f}",
                 "companies_outside_the_united_states": sum(1 for row in members if row["home_economy"] != "US"),
                 "industry_divisions": len(divisions), "effective_number_of_industry_divisions": f"{inverse_herfindahl(divisions.values()):.2f}", "industry_divisions_with_30_or_more": sum(1 for count in divisions.values() if count >= 30),
                 "reporting_currencies": len({row["reporting_currency"] for row in members}), "percent_not_reporting_in_dollars": f"{sum(1 for row in members if row['reporting_currency'] != 'USD') / len(members) * 100:.2f}",
                 "percent_filing_form_20-F_or_40-F": f"{sum(1 for row in members if row['form_family'] == '20-F or 40-F') / len(members) * 100:.2f}",
                 "size_known": len(logs), "median_size_usd_millions": f"{10 ** sorted(logs)[len(logs) // 2] / 1e6:.0f}", "spread_of_log10_size": f"{math.sqrt(sum((value - mean_log) ** 2 for value in logs) / (len(logs) - 1)):.3f}",
                 **{f"size {group}": groups.get(group, 0) for group, _low, _high in SIZE_GROUPS}, "size not known": groups.get("not known", 0), "all_six_other_items_tagged": sum(1 for row in members if row["items_of_6"] == 6)}
        out.append(entry)
        print("features | " + " | ".join(f"{key} {value}" for key, value in entry.items()))
    write_table(HERE / "ablation - features kept by each set.tsv", out, arguments.overwrite)
    return 0


def command_spread(arguments: argparse.Namespace) -> int:
    scope = scope_module()
    companies = [row for row in companies_with_tier(scope) if is_core(row) and row["tier"] != "U"]
    measures = scope.yearly_measures(scope.economy_series(VARIANT / "Data downloads"))
    out = []
    for name, keep in SETS:
        counts = Counter(row["home_economy"] for row in companies if keep(row["tier"], row["home_economy"]))
        if not counts:
            continue
        for measure_name, measure in measures.items():
            cells = [(measure[code][year], number, year) for code, number in counts.items() for year in YEARS if code in measure and year in measure[code]]
            weight = sum(number for _value, number, _year in cells)
            if not weight:
                continue
            mean = sum(value * number for value, number, _year in cells) / weight
            total = sum(number * (value - mean) ** 2 for value, number, _year in cells) / weight
            by_year = defaultdict(list)
            for value, number, year in cells:
                by_year[year].append((value, number))
            between = sum(sum(number * (value - sum(v * n for v, n in items) / sum(n for _v, n in items)) ** 2 for value, number in items) for items in by_year.values()) / weight
            covered = weight / (sum(counts.values()) * len(YEARS))
            out.append({"set": name, "measure": measure_name, "company_years_with_the_measure_percent": f"{covered * 100:.1f}", "spread_over_all_company_years": f"{math.sqrt(total):.3f}",
                        "spread_between_economies_within_a_year": f"{math.sqrt(between):.3f}", "spread_of_the_yearly_mean_over_time": f"{math.sqrt(max(total - between, 0.0)):.3f}",
                        "share_of_the_variance_that_lies_between_economies_percent": f"{between / total * 100:.1f}" if total > 0 else ""})
        row = next(entry for entry in out if entry["set"] == name and entry["measure"] == GDP)
        print("spread of GDP growth | " + " | ".join(f"{key} {value}" for key, value in row.items() if key != "measure"))
    write_table(HERE / "ablation - spread of economy measures by set.tsv", out, arguments.overwrite)
    return 0


def solve_first_unknown_variance(matrix: list[list[float]]) -> float | None:
    """Return entry [0][0] of the inverse of a symmetric matrix, by Gaussian elimination on the system matrix * z = (1, 0, ..., 0); None if the matrix has no inverse."""
    size = len(matrix)
    rows = [list(matrix[index]) + [1.0 if index == 0 else 0.0] for index in range(size)]
    for column in range(size):
        pivot = max(range(column, size), key=lambda index: abs(rows[index][column]))
        if abs(rows[pivot][column]) < 1e-9:
            return None
        rows[column], rows[pivot] = rows[pivot], rows[column]
        for index in range(size):
            if index != column and rows[index][column] != 0.0:
                factor = rows[index][column] / rows[column][column]
                rows[index] = [value - factor * other for value, other in zip(rows[index], rows[column])]
    return rows[0][size] / rows[0][0]


def information_one_way(cells: list[dict], t2: float, v1: float) -> float:
    by_economy = defaultdict(list)
    for cell in cells:
        by_economy[cell["economy"]].append(cell)
    total = 0.0
    for members in by_economy.values():
        weights = [1.0 / (t2 + v1 / cell["n"]) for cell in members]
        mean = sum(weight * cell["x"] for weight, cell in zip(weights, members)) / sum(weights)
        total += sum(weight * (cell["x"] - mean) ** 2 for weight, cell in zip(weights, members))
    return total


def information_two_way(cells: list[dict], t2: float, v1: float) -> float:
    economies = sorted({cell["economy"] for cell in cells})
    years = sorted({cell["year"] for cell in cells})[1:]
    width = 1 + len(economies) + len(years)
    matrix = [[0.0] * width for _ in range(width)]
    for cell in cells:
        columns = [(0, cell["x"]), (1 + economies.index(cell["economy"]), 1.0)]
        if cell["year"] in years:
            columns.append((1 + len(economies) + years.index(cell["year"]), 1.0))
        weight = 1.0 / (t2 + v1 / cell["n"])
        for first, value_first in columns:
            for second, value_second in columns:
                matrix[first][second] += weight * value_first * value_second
    variance = solve_first_unknown_variance(matrix)
    return 0.0 if variance is None or variance <= 0 else 1.0 / variance


def within_slope(cells: list[dict]) -> dict:
    """Plain least squares with a level per economy: slope, its plain standard error, sum of squared residuals, cells and economies used."""
    by_economy = defaultdict(list)
    for cell in cells:
        by_economy[cell["economy"]].append(cell)
    centred = []
    for members in by_economy.values():
        if len(members) >= 2:
            mean_x, mean_p = sum(cell["x"] for cell in members) / len(members), sum(cell["p"] for cell in members) / len(members)
            centred.extend((cell["x"] - mean_x, cell["p"] - mean_p) for cell in members)
    used = sum(1 for members in by_economy.values() if len(members) >= 2)
    sum_xx = sum(x * x for x, _p in centred)
    slope = sum(x * p for x, p in centred) / sum_xx
    residual = sum((p - slope * x) ** 2 for x, p in centred)
    degrees = len(centred) - used - 1
    return {"slope": slope, "standard_error": math.sqrt(residual / degrees / sum_xx), "residual": residual, "degrees": degrees, "cells": len(centred), "economies": used, "sum_xx": sum_xx}


def command_information(arguments: argparse.Namespace) -> int:
    scope = scope_module()
    companies = [row for row in companies_with_tier(scope) if row["tier"] != "U" and row["data_path"] == PATH_PROFIT]
    measures = scope.yearly_measures(scope.economy_series(VARIANT / "Data downloads"))
    tier_of = {row["home_economy"]: row["tier"] for row in companies}
    out, derivative_rows = [], []
    for base_name, base in (("every training-side company with profit by fiscal year", companies), ("of these, 5 or more fiscal years with a listed price and an operating business", [row for row in companies if is_core(row)])):
        raw = scope.profit_cells(base, VARIANT)
        pairs = sum(cell["pairs"] for cell in raw.values())
        pooled = sum(cell["rose"] for cell in raw.values()) / pairs * 100
        v1 = pooled * (100 - pooled)
        print(f"base | {base_name} | cells (economy and year) with at least one pair | {len(raw)} | pairs of fiscal years | {pairs} | pooled percent with a higher profit | {pooled:.2f} | V1 | {v1:.1f}")
        for measure_name in (GDP, "growth of household consumption, percent (World Bank NE.CON.PRVT.KD)", "inflation of consumer prices, percent (World Bank FP.CPI.TOTL.ZG)", "change of the unemployment rate, points (World Bank SL.UEM.TOTL.ZS)"):
            measure = measures[measure_name]
            cells = [{"economy": code, "year": year, "n": cell["pairs"], "p": cell["rose"] / cell["pairs"] * 100, "x": measure[code][year], "tier": tier_of[code]}
                     for (code, year), cell in raw.items() if code in measure and year in measure[code] and cell["pairs"] > 0]
            large = [cell for cell in cells if cell["n"] >= MIN_PAIRS_FOR_T2]
            fit = within_slope(large)
            t2 = max(0.0, fit["residual"] / fit["degrees"] - sum(v1 / cell["n"] for cell in large) / len(large))
            fit_us = within_slope([cell for cell in large if cell["economy"] == "US"])
            us_cells = [cell for cell in large if cell["economy"] == "US"]
            t2_us = max(0.0, fit_us["residual"] / fit_us["degrees"] - sum(v1 / cell["n"] for cell in us_cells) / len(us_cells))
            print(f"measure | {measure_name} | cells with the measure | {len(cells)} | with {MIN_PAIRS_FOR_T2} or more pairs | {len(large)} in {fit['economies']} economies | slope with economy levels {fit['slope']:.3f} (plain standard error {fit['standard_error']:.3f}) | T2 from all these cells {t2:.2f} (its root {math.sqrt(t2):.2f} points) | "
                  f"United States alone: slope {fit_us['slope']:.3f} (plain standard error {fit_us['standard_error']:.3f}), T2 {t2_us:.2f} (root {math.sqrt(t2_us):.2f}), mean pairs a year {sum(cell['n'] for cell in us_cells) / len(us_cells):.0f} | n at which a cell has half of its largest weight: {v1 / t2 if t2 else float('inf'):.0f} (all cells), {v1 / t2_us if t2_us else float('inf'):.0f} (United States)")
            full = {}
            for t2_name, value in (("T2 from all cells", t2), ("T2 of the United States", t2_us), ("half of T2 from all cells", t2 / 2), ("twice T2 from all cells", t2 * 2)):
                for set_name, keep in SETS:
                    members = [cell for cell in cells if keep(cell["tier"], cell["economy"])]
                    if not members:
                        continue
                    one, two = information_one_way(members, value, v1), information_two_way(members, value, v1)
                    full.setdefault(t2_name, (one, two))
                    out.append({"base": base_name, "measure": measure_name, "T2_used": t2_name, "T2": f"{value:.3f}", "set": set_name, "cells": len(members), "economies": len({cell["economy"] for cell in members}), "pairs_of_fiscal_years": sum(cell["n"] for cell in members),
                                "information_economy_levels_free": f"{one:.4f}", "standard_error_of_the_slope": f"{1 / math.sqrt(one):.4f}" if one > 0 else "", "percent_of_the_full_set": f"{one / full[t2_name][0] * 100:.1f}" if full[t2_name][0] else "",
                                "information_economy_and_year_levels_free": f"{two:.4f}", "standard_error_of_the_slope_two_way": f"{1 / math.sqrt(two):.4f}" if two > 0 else "", "percent_of_the_full_set_two_way": f"{two / full[t2_name][1] * 100:.1f}" if full[t2_name][1] else ""})
                    if measure_name == GDP and t2_name == "T2 from all cells":
                        print("information on the slope of GDP growth | " + " | ".join(f"{key} {value_}" for key, value_ in out[-1].items() if key not in ("base", "measure", "T2_used")))
            if measure_name == GDP:
                spread_x = fit_us["sum_xx"] / (len(us_cells) - 1)
                for size in (1, 5, 20, 100, 322, 1000, 4500):
                    for t2_name, value in (("T2 from all cells", t2), ("T2 of the United States", t2_us)):
                        if value > 0:
                            derivative_rows.append({"base": base_name, "T2_used": t2_name, "T2": f"{value:.3f}", "pairs_in_the_cell": size, "weight_of_the_cell_as_percent_of_its_largest": f"{(1 / (value + v1 / size)) / (1 / value) * 100:.2f}",
                                                    "information_of_the_cell_at_the_US_spread_of_GDP_growth": f"{spread_x / (value + v1 / size):.5f}", "gain_in_information_from_one_more_pair": f"{spread_x * v1 / (value * size + v1) ** 2:.7f}"})
                per_cell_gain = 0.5 * math.log10(1 + fit_us["slope"] ** 2 * spread_x / (t2_us + v1 / (sum(cell["n"] for cell in us_cells) / len(us_cells))))
                print(f"score view, United States | variance of GDP growth over the years {spread_x:.3f} | expected gain in the score (log10 likelihood) of one yearly cell from knowing GDP growth, 0.5 * log10(1 + slope^2 * variance / (T2 + V1/n)) | {per_cell_gain:.4f} | its derivative with respect to the variance of the measure, slope^2 / (2 ln 10 (T2 + V1/n + slope^2 * variance)) | {fit_us['slope'] ** 2 / (2 * math.log(10) * (t2_us + v1 / (sum(cell['n'] for cell in us_cells) / len(us_cells)) + fit_us['slope'] ** 2 * spread_x)):.5f}")
    write_table(HERE / "ablation - information on a slope by set.tsv", out, arguments.overwrite)
    write_table(HERE / "ablation - what one more company adds to a cell.tsv", derivative_rows, arguments.overwrite)
    for row in derivative_rows:
        if row["T2_used"] == "T2 from all cells" and row["base"].startswith("every"):
            print("one more pair in a cell | " + " | ".join(f"{key} {value}" for key, value in row.items() if key not in ("base", "T2_used")))
    return 0


def command_leverage(arguments: argparse.Namespace) -> int:
    """How much of the information on the slope of GDP growth rests on few cells: the cells that give most, and the shares of the sets when extreme values or small cells are taken out."""
    scope = scope_module()
    companies = [row for row in companies_with_tier(scope) if row["tier"] != "U" and row["data_path"] == PATH_PROFIT]
    measure = scope.yearly_measures(scope.economy_series(VARIANT / "Data downloads"))[GDP]
    tier_of = {row["home_economy"]: row["tier"] for row in companies}
    raw = scope.profit_cells(companies, VARIANT)
    pairs = sum(cell["pairs"] for cell in raw.values())
    pooled = sum(cell["rose"] for cell in raw.values()) / pairs * 100
    v1 = pooled * (100 - pooled)
    cells = [{"economy": code, "year": year, "n": cell["pairs"], "p": cell["rose"] / cell["pairs"] * 100, "x": measure[code][year], "tier": tier_of[code]} for (code, year), cell in raw.items() if code in measure and year in measure[code]]
    large = [cell for cell in cells if cell["n"] >= MIN_PAIRS_FOR_T2]
    fit = within_slope(large)
    t2 = max(0.0, fit["residual"] / fit["degrees"] - sum(v1 / cell["n"] for cell in large) / len(large))
    by_economy = defaultdict(list)
    for cell in cells:
        by_economy[cell["economy"]].append(cell)
    contributions = []
    for members in by_economy.values():
        weights = [1.0 / (t2 + v1 / cell["n"]) for cell in members]
        mean = sum(weight * cell["x"] for weight, cell in zip(weights, members)) / sum(weights)
        contributions.extend((weight * (cell["x"] - mean) ** 2, cell, mean) for weight, cell in zip(weights, members))
    contributions.sort(key=lambda item: -item[0])
    total = sum(item[0] for item in contributions)
    top_rows = []
    running = 0.0
    for rank, (value, cell, mean) in enumerate(contributions[:15], 1):
        running += value
        top_rows.append({"rank": rank, "home_economy": cell["economy"], "tier": cell["tier"], "year": cell["year"], "pairs": cell["n"], "GDP_growth_percent": f"{cell['x']:.2f}", "weighted_mean_of_the_economy": f"{mean:.2f}",
                         "information_from_the_cell": f"{value:.4f}", "percent_of_all_information": f"{value / total * 100:.2f}", "running_percent": f"{running / total * 100:.2f}"})
        print("cell | " + " | ".join(f"{key} {value_}" for key, value_ in top_rows[-1].items()))
    print(f"cells | {len(contributions)} | information of all | {total:.4f} | the 15 cells that give most hold percent | {running / total * 100:.1f} | the 15 cells of the United States hold percent | {sum(value for value, cell, _mean in contributions if cell['economy'] == 'US') / total * 100:.1f}")
    write_table(HERE / "ablation - the cells that give most information on the slope of GDP growth.tsv", top_rows, arguments.overwrite)
    ordered = sorted(cell["x"] for cell in cells)
    low, high = ordered[int(0.05 * len(ordered))], ordered[int(0.95 * len(ordered)) - 1]
    variants = [("every cell", cells), (f"GDP growth held within its 5th and 95th percentile over the cells ({low:.2f} and {high:.2f})", [{**cell, "x": min(max(cell["x"], low), high)} for cell in cells]),
                ("cells with 5 or more pairs", [cell for cell in cells if cell["n"] >= 5]), ("cells with 20 or more pairs", [cell for cell in cells if cell["n"] >= 20])]
    out = []
    for variant_name, variant_cells in variants:
        full = None
        for set_name, keep in SETS:
            members = [cell for cell in variant_cells if keep(cell["tier"], cell["economy"])]
            if not members:
                continue
            one, two = information_one_way(members, t2, v1), information_two_way(members, t2, v1)
            full = full or (one, two)
            out.append({"cells_used": variant_name, "set": set_name, "cells": len(members), "economies": len({cell["economy"] for cell in members}), "information_economy_levels_free": f"{one:.4f}", "percent_of_the_full_set": f"{one / full[0] * 100:.1f}",
                        "standard_error_of_the_slope": f"{1 / math.sqrt(one):.4f}" if one > 0 else "", "information_economy_and_year_levels_free": f"{two:.4f}", "percent_of_the_full_set_two_way": f"{two / full[1] * 100:.1f}" if full[1] else "",
                        "standard_error_of_the_slope_two_way": f"{1 / math.sqrt(two):.4f}" if two > 0 else ""})
            print("variant | " + " | ".join(f"{key} {value}" for key, value in out[-1].items()))
    write_table(HERE / "ablation - information on the slope of GDP growth, with extreme values and small cells taken out.tsv", out, arguments.overwrite)
    us = [cell for cell in cells if cell["economy"] == "US"]
    mean_x = sum(cell["x"] for cell in us) / len(us)
    sum_xx = sum((cell["x"] - mean_x) ** 2 for cell in us)
    for cap in (100, 250, 500, 1000, 2000, 4585):
        information = sum((cell["x"] - mean_x) ** 2 / (t2 + v1 / min(cell["n"], cap)) for cell in us)
        print(f"United States with at most this many pairs a year | {cap} | information {information:.4f} | standard error of the slope {1 / math.sqrt(information):.4f} | percent of the information with every pair {information / sum((cell['x'] - mean_x) ** 2 / (t2 + v1 / cell['n']) for cell in us) * 100:.1f} | largest possible (no sampling noise) {sum_xx / t2:.4f}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("sizes", "features", "spread", "information", "leverage"):
        commands.add_parser(name).add_argument("--overwrite", action="store_true", help="replace this command's own table")
    arguments = parser.parse_args()
    return {"sizes": command_sizes, "features": command_features, "spread": command_spread, "information": command_information, "leverage": command_leverage}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main())
