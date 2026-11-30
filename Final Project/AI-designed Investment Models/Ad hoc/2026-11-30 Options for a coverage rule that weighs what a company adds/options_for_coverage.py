#!/usr/bin/env python3
"""What candidate rules on coverage, and candidate orders of the price fetch, would keep and cost: the numbers behind the options that the student asked for.

Written by the AI (Claude Fable 5.2) on 2026-11-30 at the student's order of 11:14 (decision record, entry 429): "Yes, draft options", in answer to the question whether the AI should draft options for a coverage rule that weighs what a company adds.
One-off analysis. It reads tables and price files of the project and changes none: the coverage table, the price queue and the running price loop stay as they are, and nothing is drawn for the pipeline. Where an order below uses a keyed hash, it is an example with this program's own key text, to show what such an order would hold.
It loads three programs by their paths, so that no function is written a second time: `General tools/price_collection.py` (the covered companies with their features, the price files, the queue's function F and its greedy order), the tier program of 2026-11-27 (the information on a slope) and, through it, the scope program of that day (the company table, the profit cells, the yearly economy measures).

What a company can add, in three kinds (the note of this folder explains them):
  1. to a relation between an economy measure and a company outcome: its fiscal-year pairs in its economy and year; the information on a slope is that of the tier analysis of 2026-11-27, I = sum of w * (x - mean)^2 with w = 1 / (T2 + V1 / n);
  2. to a relation between a company's own figures and its price: it needs a price, so a stock symbol that a provider serves for its trading dates, and fiscal years with profit and a listed price; every such company counts, and the standard error of such a relation grows with the square root of the cut;
  3. to the spread over groups: the queue's function F over five company features, and, new here, the spread over three business measures (return on assets, equity against total assets, free cash flow against total assets), each as the median of a company's fiscal years: by fifths, and by the sum of squared deviations of a percentile score, which is what the information on a slope between the measure and an outcome grows with when every company has the same noise.
Everything that uses an outcome (the profit cells, the shares O1 and O2 of the profit table, the yearly price changes) uses the training side only (decision record, entry 144); so do the cut points of the fifths and the percentile scores of the measures, which are taken from the training-side companies that a provider serves. Counts of companies and features use both sides and no outcome.

Commands: `run` computes everything, prints labelled lines and writes nine tables into this folder; it refuses to replace a table unless --overwrite is given. `--weights-table` names the table of the queue's weights to use (default: the table in force). `--compare-weights-table` names a second table of weights; the queue is then also ordered with those weights, to show how much the order depends on them.
Bounds: the largest input is the table of company measures by fiscal year (about 50 MB), read row by row; per company only the medians of three ratios are kept. The profit table (about 10 MB) is read row by row once for each set of companies. A price file is at most the tool's MAX_PRICE_BYTES, and the price files on disk are read one at a time.
Output: labels and data only.
"""
from __future__ import annotations

import argparse
import bisect
import csv
import importlib.util
import math
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
TIER_FOLDER = VARIANT / "Ad hoc" / "2026-11-27 Philippines, missing economy data, progress and cost"
WEIGHTS_OF_THE_QUEUE = VARIANT / "Processed data" / "Price collection" / "feature weights.tsv"   # the table in force; the running price loop writes it anew, so a run names the table it read (option --weights-table)
PROFIT_TABLE = VARIANT / "Processed data" / "Company profit" / "profit by company and year.tsv"
MEASURE_TABLE = VARIANT / "Processed data" / "Tables of measures" / "company measures by fiscal year.tsv"
COVERAGE_TABLE = VARIANT / "Processed data" / "Collection coverage" / "companies.tsv"
NOT_OPERATING = ("shell company formed to buy a business", "commodity pool or trust holding one asset")
MEASURES = ("return on assets", "equity against total assets", "free cash flow against total assets")
FIFTHS = ("1st fifth", "2nd fifth", "3rd fifth", "4th fifth", "5th fifth")
NO_VALUE = "no value"
BUDGETS = (500, 1000, 2500)
FLOORS = (1, 2, 3, 5, 6)
CAPS = (500, 1000, 2000, 4000)
SYMBOLS_A_MONTH_FIRST_PROVIDER = 500
REQUESTS_A_DAY_SECOND_PROVIDER = 25
DAYS_A_MONTH = 30
EXAMPLE_KEY = "example order for the options on coverage, 2026-11-30"
DEALS = 2000   # how often the price outcome is dealt to the companies at random, to see how large a share between levels chance alone gives
O1, O2, O3 = "O1 share of fiscal years with a profit above zero", "O2 share of pairs of fiscal years in which profit rose", "O3 share of calendar years in which the adjusted price rose"


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def table(path: Path, delimiter: str = "\t"):
    with open(path, encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle, delimiter=delimiter)


def write_table(path: Path, rows: list[dict], overwrite: bool) -> None:
    if path.exists() and not overwrite:
        raise SystemExit(f"refused | the table exists; pass --overwrite to replace it | {path.name}")
    with open(path, "w" if overwrite else "x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"table | {path.name} | rows {len(rows)}")


def number_or_none(text: str) -> float | None:
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def read_weights(path: Path, features: tuple) -> tuple[list[dict], dict[str, float], float]:
    """(rows, {feature: weight used by the queue, in the order of `features`}, rho) of a table of the queue's weights."""
    rows = list(table(path))
    used = {row["feature"]: float(row["share_between_levels"]) for row in rows if row["outcome"].startswith("weight used")}
    rho = float(next(row["share_between_levels"] for row in rows if row["outcome"].startswith("rho")))
    return rows, {feature: used[feature] for feature in features}, rho


def is_operating(row: dict) -> bool:
    """An operating business: neither a shell company formed to buy a business nor a commodity pool or trust holding one asset. Pure."""
    return row["finer_kind"] not in NOT_OPERATING and row["kind"] not in NOT_OPERATING


def months_at_the_first_provider(symbols: int) -> int:
    """Months of the first provider's free plan that a number of different symbols takes. Pure."""
    return math.ceil(symbols / SYMBOLS_A_MONTH_FIRST_PROVIDER) if symbols > 0 else 0


def months_with_both_providers(symbols: int, current_symbols: int) -> int:
    """The smallest number of months M with 500 * M + min(25 * 30 * M, current symbols) >= symbols: the second provider takes only symbols that are current in the key, at most 25 a day. An approximation: it ignores the hourly and daily limits of the first provider and the length of each month. Pure."""
    months = 0
    while SYMBOLS_A_MONTH_FIRST_PROVIDER * months + min(REQUESTS_A_DAY_SECOND_PROVIDER * DAYS_A_MONTH * months, current_symbols) < symbols:
        months += 1
    return months


def companies_with_a_pair() -> set[str]:
    """The companies whose rows of the profit table hold two fiscal years in a row (ending in calendar years t - 1 and t, 2010 to 2025) in the same currency: the companies that can show a change of profit. No profit value is used."""
    history: dict[str, dict[int, str]] = defaultdict(dict)
    for row in table(PROFIT_TABLE):
        year = int(row["fiscal_year_end"][:4])
        if 2010 <= year <= 2025:
            history[row["company_number"]][year] = row["unit"]
    return {number for number, by_year in history.items() if any(by_year.get(year - 1) == unit for year, unit in by_year.items())}


def company_medians() -> dict[str, dict[str, float]]:
    """{measure: {company: median over its fiscal years 2010 to 2025}} for the three ratios, from the table of company measures by fiscal year."""
    lists: dict[str, dict[str, list[float]]] = {name: defaultdict(list) for name in MEASURES}
    for row in table(MEASURE_TABLE):
        if not "2010" <= row["fiscal_year_end"][:4] <= "2025":
            continue
        number = row["company_number"]
        for name, column in (("return on assets", "C14_return_on_assets"), ("equity against total assets", "C16_equity_against_total_assets")):
            value = number_or_none(row[column])
            if value is not None:
                lists[name][number].append(value)
        cash, assets = number_or_none(row["C13_free_cash_flow"]), number_or_none(row["C02_total_assets"])
        if cash is not None and assets is not None and assets > 0:
            lists["free cash flow against total assets"][number].append(cash / assets)
    return {name: {number: statistics.median(values) for number, values in by_company.items()} for name, by_company in lists.items()}


def cut_points(values: list[float]) -> list[float]:
    """The 20th, 40th, 60th and 80th percentile of a list of numbers (the value at position p * N of the sorted list). Pure."""
    ordered = sorted(values)
    return [ordered[min(len(ordered) - 1, int(share * len(ordered)))] for share in (0.2, 0.4, 0.6, 0.8)]


def fifth_of(value: float | None, cuts: list[float]) -> str:
    """The fifth in which a value lies by four cut points; NO_VALUE for None. Pure."""
    return NO_VALUE if value is None else FIFTHS[bisect.bisect_right(cuts, value)]


def percentile_score(value: float, ordered: list[float]) -> float:
    """The share of a sorted list of numbers that is at or below a value: a score between 0 and 1 that does not depend on the size of extreme values. Pure."""
    return bisect.bisect_right(ordered, value) / len(ordered)


def sum_of_squares(values: list[float]) -> float:
    """Sum of squared deviations from the mean; 0 for fewer than two values. Pure."""
    if len(values) < 2:
        return 0.0
    mean = sum(values) / len(values)
    return sum((value - mean) ** 2 for value in values)


def prefix(order: list[dict], budget: int) -> tuple[list[dict], int]:
    """The companies of an order, from its start, whose symbols to fetch fit into a budget of different symbols; and the symbols used. It stops at the first company that does not fit, as the price tool's own table of stretches does. Pure."""
    spent: set[str] = set()
    taken = []
    for unit in order:
        if len(spent | set(unit["missing"])) > budget:
            break
        spent |= set(unit["missing"])
        taken.append(unit)
    return taken, len(spent)


def square_root_order(units: list[dict], stratum_of, keyed_fraction) -> list[dict]:
    """An order in which every stretch from the start holds, of each stratum with N companies, about t * sqrt(N) companies, chosen by a keyed hash: company number r of its stratum in keyed order stands at (r - 0.5) / sqrt(N). Every company of a stratum has the same chance to be in a stretch, min(1, t / sqrt(N)), which is known. Pure but for the hash."""
    by_stratum: dict = defaultdict(list)
    for unit in units:
        by_stratum[stratum_of(unit)].append(unit)
    keyed = []
    for stratum, members in by_stratum.items():
        members.sort(key=lambda unit: keyed_fraction(f"{EXAMPLE_KEY}|{unit['id']}"))
        keyed.extend(((rank - 0.5) / math.sqrt(len(members)), keyed_fraction(f"{EXAMPLE_KEY}|tie|{unit['id']}"), unit) for rank, unit in enumerate(members, start=1))
    return [unit for _position, _tie, unit in sorted(keyed, key=lambda item: (item[0], item[1]))]


def order_by_chance(units: list[dict], size_of, keyed_fraction) -> list[dict]:
    """An order in which the stretch from the start up to a position t holds each unit with the chance min(1, t * size): a unit stands at its keyed fraction divided by its size. A unit of size 0 or less is left out. The chances are known, so an analysis can undo them with the weight 1 / (t * size). Pure but for the hash."""
    placed = [(keyed_fraction(f"{EXAMPLE_KEY}|chance|{unit['id']}") / size_of(unit), unit) for unit in units if size_of(unit) > 0]
    return [unit for _position, unit in sorted(placed, key=lambda item: item[0])]


def yearly_price_changes(prices: list[tuple[str, float]], first_year: int, last_year: int) -> dict[int, float]:
    """{calendar year: natural logarithm of the last adjusted price of the year divided by the last adjusted price of the year before} for the years first_year + 1 to last_year that have both, from rows (date, adjusted price). The rule for the last price of a year is that of the price tool's outcome O3: the row with the latest date of the year whose price is above zero. Pure."""
    last_of_year: dict[int, tuple[str, float]] = {}
    for date, value in prices:
        if not date[:4].isdigit():
            continue
        year = int(date[:4])
        if value > 0 and (year not in last_of_year or date > last_of_year[year][0]):
            last_of_year[year] = (date, value)
    return {year: math.log(last_of_year[year][1] / last_of_year[year - 1][1]) for year in range(first_year + 1, last_year + 1) if year in last_of_year and year - 1 in last_of_year}


def share_against_chance(outcome: dict[str, float], level_of: dict[str, str], deals: int, seed_text: str, share_between) -> tuple[float, float, float]:
    """(the share of the outcome's variance between the levels, the value that 5 percent of random deals reach or pass, the part of the random deals at or above the share). A random deal gives the companies' outcomes to the companies in a random order, so that no relation between level and outcome is left. The generator is seeded with a text, so every run gives the same deals. Pure."""
    numbers = sorted(outcome)
    values = [outcome[number] for number in numbers]

    def share(dealt: list[float]) -> float:
        groups: dict[str, list[float]] = defaultdict(list)
        for number, value in zip(numbers, dealt):
            groups[level_of[number]].append(value)
        return share_between(groups)

    found = share(values)
    generator = random.Random(seed_text)
    by_chance = []
    for _deal in range(deals):
        generator.shuffle(values)
        by_chance.append(share(values))
    by_chance.sort()
    return found, by_chance[int(0.95 * deals)], sum(1 for value in by_chance if value >= found) / deals


def stands_in_keyed_order(order: list[dict], cell_of, keyed_fraction) -> tuple[int, int, int]:
    """(cells, cells with two or more units, cells in which the units stand in the ascending order of the keyed fraction of their id) of an order. Pure but for the hash."""
    by_cell: dict = defaultdict(list)
    for unit in order:
        by_cell[cell_of(unit)].append(keyed_fraction(unit["id"]))
    return len(by_cell), sum(1 for fractions in by_cell.values() if len(fractions) >= 2), sum(1 for fractions in by_cell.values() if fractions == sorted(fractions))


def command_run(arguments: argparse.Namespace) -> int:
    tool = load(VARIANT / "General tools" / "price_collection.py", "price_collection_read_only")
    ablation = load(TIER_FOLDER / "ablation_by_tier.py", "ablation_by_tier")
    scope = ablation.scope_module()

    # ---- the companies: the company table of 2026-11-27, the coverage table, the price tool's own view
    company_table = {row["company_number"]: row for row in ablation.companies_with_tier(scope)}
    coverage_rows = list(table(COVERAGE_TABLE))
    covered = {row["company_number"] for row in coverage_rows if row["covered"] == "yes"}
    weights_table = Path(arguments.weights_table) if arguments.weights_table else WEIGHTS_OF_THE_QUEUE
    weights_rows, weights, rho = read_weights(weights_table, tool.FEATURES)
    with_a_pair = companies_with_a_pair()
    files = tool.files_on_disk()
    spans = {symbol: tool.file_span(path) for symbol, path in files.items()}
    companies = tool.covered_companies()
    given_up = tool.symbols_given_up("Alpha Vantage")
    done, todo, elsewhere, unserved = tool.units_of(companies, rho, spans, given_up)
    price_capable = done + todo
    print(f"covered companies | {len(covered)} | price files on disk | {len(files)} | with a symbol that a provider serves for their dates | {len(price_capable)} (prices on disk {len(done)}, to fetch {len(todo)}) | with a symbol only outside the provider's list | {len(elsewhere)} | with a symbol in the list and no prices of their own from the two providers | {len(unserved)}")
    print(f"weights of the queue used here | table {weights_table.name} | outcomes in it " + ", ".join(sorted({row["outcome"][:2] for row in weights_rows if row["outcome"][:1] == "O"})) + " | " + " | ".join(f"{feature} {weight:.4f}" for feature, weight in weights.items()) + f" | rho {rho:.4f}")

    # ---- kind 1: information on a slope, for sets of companies on the profit side (training-side cells)
    measure = scope.yearly_measures(scope.economy_series(VARIANT / "Data downloads"))[ablation.GDP]

    def cells_of(rows: list[dict]) -> list[dict]:
        raw = scope.profit_cells(rows, VARIANT)
        return [{"economy": code, "year": year, "n": cell["pairs"], "p": cell["rose"] / cell["pairs"] * 100, "x": measure[code][year], "rose": cell["rose"]} for (code, year), cell in raw.items() if code in measure and year in measure[code]]

    widest_rows = [row for row in company_table.values() if row["tier"] != "U" and row["data_path"] == ablation.PATH_PROFIT]
    raw_widest = scope.profit_cells(widest_rows, VARIANT)
    pooled = sum(cell["rose"] for cell in raw_widest.values()) / sum(cell["pairs"] for cell in raw_widest.values()) * 100
    v1 = pooled * (100 - pooled)
    widest = cells_of(widest_rows)
    large = [cell for cell in widest if cell["n"] >= ablation.MIN_PAIRS_FOR_T2]
    fit = ablation.within_slope(large)
    t2 = max(0.0, fit["residual"] / fit["degrees"] - sum(v1 / cell["n"] for cell in large) / len(large))
    ordered_x = sorted(cell["x"] for cell in widest)
    low, high = ordered_x[int(0.05 * len(ordered_x))], ordered_x[int(0.95 * len(ordered_x)) - 1]
    print(f"widest set (every company with a home economy and profit by fiscal year) | companies {len(widest_rows)} | cells with GDP growth {len(widest)} | T2 {t2:.3f} | V1 {v1:.1f} | GDP growth held within {low:.2f} and {high:.2f}")

    def information(cells: list[dict]) -> tuple[float, float, float, float]:
        """(economy levels free; economy and year levels free), first with every value of x, then with x held within the 5th and 95th percentile of the widest set."""
        held = [{**cell, "x": min(max(cell["x"], low), high)} for cell in cells]
        return (ablation.information_one_way(cells, t2, v1), ablation.information_two_way(cells, t2, v1), ablation.information_one_way(held, t2, v1), ablation.information_two_way(held, t2, v1))

    reference_widest = information(widest)
    covered_rows = [company_table[number] for number in covered]
    reference_covered = information(cells_of(covered_rows))

    def percent(values: tuple, reference: tuple) -> list[str]:
        return [f"{value / base * 100:.1f}" if base > 0 else "" for value, base in zip(values, reference)]

    rule_sets = [
        ("every company with a home economy and profit by fiscal year (no rule on tiers)", widest_rows),
        ("the rule in force: the covered companies", covered_rows),
        ("covered and an operating business", [row for row in covered_rows if is_operating(row)]),
        ("covered and two fiscal years of profit in a row", [row for row in covered_rows if row["company_number"] in with_a_pair]),
        ("covered, an operating business and two fiscal years of profit in a row", [row for row in covered_rows if is_operating(row) and row["company_number"] in with_a_pair]),
        ("covered and 5 or more fiscal years of profit", [row for row in covered_rows if row["profit_years_2010_2025"] >= 5]),
        ("covered and a symbol that a provider serves", [company_table[unit["id"]] for unit in price_capable]),
    ]
    rule_rows = []
    for name, rows in rule_sets:
        cells = cells_of(rows)
        values = information(cells)
        against_widest, against_covered = percent(values, reference_widest), percent(values, reference_covered)
        rule_rows.append({"set": name, "companies": len(rows), "training_side": sum(1 for row in rows if row["side"] == "training"), "test_side": sum(1 for row in rows if row["side"] == "test"),
                          "home_economies": len({row["home_economy"] for row in rows}), "outside_the_united_states": sum(1 for row in rows if row["home_economy"] != "US"), "not_an_operating_business": sum(1 for row in rows if not is_operating(row)),
                          "fiscal_years_of_profit_2010_to_2025": sum(row["profit_years_2010_2025"] for row in rows), "with_a_symbol_in_the_key": sum(1 for row in rows if row["symbols"] > 0),
                          "training_cells_with_GDP_growth": len(cells), "training_pairs_in_them": sum(cell["n"] for cell in cells),
                          "information_percent_of_the_widest_set_economy_levels": against_widest[0], "information_percent_of_the_widest_set_economy_and_year_levels": against_widest[1],
                          "the_same_with_GDP_growth_held_within_its_5th_and_95th_percentile_economy_levels": against_widest[2], "the_same_held_economy_and_year_levels": against_widest[3],
                          "information_percent_of_the_covered_set_held_economy_levels": against_covered[2], "information_percent_of_the_covered_set_held_economy_and_year_levels": against_covered[3]})
        print("rule | " + " | ".join(f"{key} {value}" for key, value in rule_rows[-1].items()))
    write_table(HERE / "rules - what each rule on coverage keeps.tsv", rule_rows, arguments.overwrite)
    keeps = lambda row: is_operating(row) and row["company_number"] in with_a_pair
    left_out = [row for row in covered_rows if not keeps(row)]
    served_left_out = [unit for unit in price_capable if not keeps(company_table[unit["id"]])]
    print(f"covered companies that are no operating business or have no two fiscal years of profit in a row | {len(left_out)} | no operating business {sum(1 for row in left_out if not is_operating(row))} | no two fiscal years in a row {sum(1 for row in left_out if row['company_number'] not in with_a_pair)} | both {sum(1 for row in left_out if not is_operating(row) and row['company_number'] not in with_a_pair)} | of the {len(left_out)}: read from report text {sum(1 for row in left_out if row['data_path'] == 'report text')}, with a symbol in the key {sum(1 for row in left_out if row['symbols'] > 0)}, with a symbol that a provider serves {len(served_left_out)}, their different symbols still to fetch {len({symbol for unit in served_left_out for symbol in unit['missing']})}")

    # ---- the companies outside coverage, by the reason that the coverage table gives: what a rule that brings some of them in would find
    outside: dict[str, list[dict]] = defaultdict(list)
    for row in coverage_rows:
        if row["covered"] != "yes":
            outside[row["reason"]].append(row)
    outside_rows = []
    for reason, rows in sorted(outside.items(), key=lambda item: -len(item[1])):
        own = [company_table[row["company_number"]] for row in rows]
        outside_rows.append({"reason_in_the_coverage_table": reason, "companies": len(rows), "training_side": sum(1 for row in rows if row["side"] == "training"), "test_side": sum(1 for row in rows if row["side"] == "test"),
                             "home_economies": len({row["home_economy"] for row in rows if row["home_economy"]}), "home_economy_outside_the_united_states": sum(1 for row in rows if row["home_economy"] not in ("", "US")),
                             "tier_A": sum(1 for row in rows if row["tier"] == "A"), "tier_B": sum(1 for row in rows if row["tier"] == "B"), "tier_C": sum(1 for row in rows if row["tier"] == "C"),
                             "with_a_fiscal_year_of_profit_in_the_profit_table": sum(1 for row in own if row["profit_years_2010_2025"] > 0), "with_two_fiscal_years_of_profit_in_a_row": sum(1 for row in rows if row["company_number"] in with_a_pair),
                             "with_a_symbol_in_the_key": sum(1 for row in own if row["symbols"] > 0), "with_a_current_ticker": sum(1 for row in own if row["listing"] == "current ticker"),
                             "with_a_fiscal_year_with_profit_and_a_listed_price": sum(1 for row in own if row["years_with_profit_and_price"] > 0), "not_an_operating_business": sum(1 for row in own if not is_operating(row)),
                             "home_economies_with_the_most_companies": ", ".join(f"{code} {count}" for code, count in Counter(row["home_economy"] for row in rows if row["home_economy"]).most_common(8))})
        print("outside coverage | " + " | ".join(f"{key} {value}" for key, value in outside_rows[-1].items()))
    write_table(HERE / "outside coverage - companies by the reason in the coverage table.tsv", outside_rows, arguments.overwrite)

    # ---- what each covered company can add: a business, a change of profit, a price beside profit, all six other items
    with_a_price_year = {unit["id"] for unit in price_capable if unit["periods"] >= 1}
    tally: dict[tuple, Counter] = defaultdict(Counter)
    for row in covered_rows:
        key = ("yes" if is_operating(row) else "no", "yes" if row["company_number"] in with_a_pair else "no", "yes" if row["company_number"] in with_a_price_year else "no")
        tally[key]["companies"] += 1
        tally[key][row["side"]] += 1
        tally[key]["all six other items"] += row["items_of_6"] == 6
        tally[key]["outside the United States"] += row["home_economy"] != "US"
    add_rows = [{"an_operating_business": key[0], "two_fiscal_years_of_profit_in_a_row": key[1], "a_served_symbol_and_a_fiscal_year_with_profit_and_a_listed_price": key[2], "companies": counts["companies"], "training_side": counts["training"], "test_side": counts["test"],
                 "with_all_six_other_items_in_tagged_facts": counts["all six other items"], "outside_the_united_states": counts["outside the United States"]} for key, counts in sorted(tally.items(), reverse=True)]
    for row in add_rows:
        print("what a covered company can add | " + " | ".join(f"{key} {value}" for key, value in row.items()))
    write_table(HERE / "what a covered company can add - counts.tsv", add_rows, arguments.overwrite)

    # ---- kind 2: the price side, by the least number of fiscal years with profit and a listed price
    def symbols_of(units: list[dict]) -> tuple[int, int]:
        """(different symbols still to fetch, of them current in the key) of a set of units."""
        missing = {symbol for unit in units for symbol in unit["missing"]}
        current = {symbol for unit in units for symbol in unit["missing"] if symbol in unit.get("current_symbols", [])}
        return len(missing), len(current)

    floor_rows = []
    for operating_only in (False, True):
        for floor in FLOORS:
            members = [unit for unit in price_capable if unit["periods"] >= floor and (not operating_only or is_operating(company_table[unit["id"]]))]
            symbols, current = symbols_of(members)
            floor_rows.append({"fiscal_years_with_profit_and_a_listed_price_at_least": floor, "operating_businesses_only": "yes" if operating_only else "no", "companies": len(members), "training_side": sum(1 for unit in members if unit["side"] == "training"),
                               "test_side": sum(1 for unit in members if unit["side"] == "test"), "home_economies": len({unit["home_economy"] for unit in members}), "outside_the_united_states": sum(1 for unit in members if unit["home_economy"] != "US"),
                               "ended_listings": sum(1 for unit in members if unit["listing"] == "ended stock only"), "ended_listings_percent": f"{sum(1 for unit in members if unit['listing'] == 'ended stock only') / len(members) * 100:.1f}",
                               "with_prices_on_disk": sum(1 for unit in members if not unit["missing"]), "fiscal_years_with_profit_and_a_listed_price": sum(unit["periods"] for unit in members), "effective_number_of_companies": f"{sum(unit['count'] for unit in members):.0f}",
                               "symbols_still_to_fetch": symbols, "of_them_current_in_the_key": current, "months_at_500_symbols_a_month": months_at_the_first_provider(symbols), "months_with_the_second_provider_too_approximate": months_with_both_providers(symbols, current),
                               "standard_error_of_a_company_level_relation_times_that_of_all_served_companies": f"{math.sqrt(len(price_capable) / len(members)):.2f}"})
            print("price side | " + " | ".join(f"{key} {value}" for key, value in floor_rows[-1].items()))
    zero_years = [unit for unit in price_capable if unit["periods"] == 0]
    print(f"served companies without a fiscal year with profit and a listed price | {len(zero_years)} | their symbols still to fetch {symbols_of(zero_years)[0]}")
    write_table(HERE / "price side - what each least number of years keeps.tsv", floor_rows, arguments.overwrite)

    # ---- the United States cut to n companies by a draw within strata (expected values; nothing is drawn)
    usa = [unit for unit in price_capable if unit["home_economy"] == "US"]
    others = [unit for unit in price_capable if unit["home_economy"] != "US"]
    served_rows = [company_table[unit["id"]] for unit in price_capable]
    served_cells = cells_of(served_rows)
    reference_served = information(served_cells)
    symbols_others, current_others = symbols_of(others)
    symbols_usa, current_usa = symbols_of(usa)
    cap_rows = []
    for cap in list(CAPS) + [len(usa)]:
        share = cap / len(usa)
        capped_cells = [{**cell, "n": cell["n"] * share} if cell["economy"] == "US" else cell for cell in served_cells]
        kept = percent(information(capped_cells), reference_served)
        symbols, current = round(symbols_others + share * symbols_usa), round(current_others + share * current_usa)
        cap_rows.append({"companies_of_the_united_states_kept": cap, "percent_of_them": f"{share * 100:.1f}", "companies_outside_the_united_states_all_kept": len(others), "companies": len(others) + cap,
                         "expected_symbols_still_to_fetch": symbols, "months_at_500_symbols_a_month": months_at_the_first_provider(symbols), "months_with_the_second_provider_too_approximate": months_with_both_providers(symbols, current),
                         "information_kept_percent_held_economy_levels": kept[2], "information_kept_percent_held_economy_and_year_levels": kept[3],
                         "standard_error_of_a_company_level_relation_times_that_of_all_served_companies": f"{math.sqrt(len(price_capable) / (len(others) + cap)):.2f}"})
        print("cap | " + " | ".join(f"{key} {value}" for key, value in cap_rows[-1].items()))
    write_table(HERE / "cap - the United States cut to n served companies (expected values).tsv", cap_rows, arguments.overwrite)

    # ---- kind 3: three business measures; cut points and percentile scores from the training-side companies that a provider serves
    medians = company_medians()
    served_training = {unit["id"] for unit in price_capable if unit["side"] == "training"}
    reference = {name: sorted(value for number, value in medians[name].items() if number in served_training) for name in MEASURES}
    cuts = {name: cut_points(reference[name]) for name in MEASURES}
    for name in MEASURES:
        print(f"fifths | {name} | covered companies with a value {sum(1 for number in medians[name] if number in covered)} | served companies with a value {sum(1 for unit in price_capable if unit['id'] in medians[name])} | of them on the training side {len(reference[name])} | cut points from these | " + " | ".join(f"{cut:.4f}" for cut in cuts[name]))

    def scores_of(units: list[dict], name: str) -> list[float]:
        return [percentile_score(medians[name][unit["id"]], reference[name]) for unit in units if unit["id"] in medians[name]]

    def fifths_of(unit: dict) -> tuple:
        return tuple(fifth_of(medians[name].get(unit["id"]), cuts[name]) for name in MEASURES)

    # ---- the outcomes of the training side: O1 and O2 from the profit table, the yearly price changes from the price files on disk (the file that the tool's weights take for a company)
    training = {company["id"]: company for company in companies if company["side"] == "training"}
    share_positive, share_rose, _yearly = tool.profit_outcomes(set(training))
    changes: dict[str, dict[int, float]] = {}
    differing = 0
    for number, company in training.items():
        path = next((files[symbol] for symbol in company["at_provider"] + company.get("other_holder_at_provider", []) if symbol in files and tool.holds_the_company(spans.get(symbol), company.get("key_spans", {}).get(symbol, [("", "")]))
                     and tool.price_outcome(files[symbol]) is not None), None)
        if path is not None:
            changes[number] = yearly_price_changes(tool.month_end_prices(path), tool.FIRST_YEAR, tool.LAST_YEAR)
            differing += abs(sum(1 for change in changes[number].values() if change > 0) / len(changes[number]) - tool.price_outcome(path)) > 1e-12
    share_price_rose = {number: sum(1 for change in by_year.values() if change > 0) / len(by_year) for number, by_year in changes.items()}
    outcomes = {O1: share_positive, O2: share_rose, O3: share_price_rose}
    print(f"outcomes of the training side | covered training companies {len(training)} | with O1 {len(share_positive)} | with O2 {len(share_rose)} | with O3 from a price file on disk {len(share_price_rose)} | of them with a home economy outside the United States {sum(1 for number in share_price_rose if training[number]['home_economy'] != 'US')} | companies whose O3 differs from the tool's own {differing}")

    # ---- how the yearly price outcome varies between the companies and between the calendar years (what the count of a company's years should be worth for a price outcome)
    rose_by_company = {number: [1.0 if change > 0 else 0.0 for change in by_year.values()] for number, by_year in changes.items()}
    rose_by_year: dict[int, list[float]] = defaultdict(list)
    change_by_year: dict[int, list[float]] = defaultdict(list)
    for by_year in changes.values():
        for year, change in by_year.items():
            rose_by_year[year].append(1.0 if change > 0 else 0.0)
            change_by_year[year].append(change)
    rho_price = tool.share_between(rose_by_company)
    most_years = max(len(values) for values in rose_by_company.values())
    print(f"yearly price outcome, training-side companies with prices on disk | companies {len(changes)} | company-years {sum(len(by_year) for by_year in changes.values())} | calendar years {len(rose_by_year)} | most years of one company {most_years} | "
          f"share of the variance of the yearly 0 or 1 (price rose) between companies {rho_price:.4f} | between calendar years {tool.share_between(rose_by_year):.4f} | "
          f"the same for the yearly change of the logarithm of the price: between companies {tool.share_between({number: list(by_year.values()) for number, by_year in changes.items()}):.4f} | between calendar years {tool.share_between(change_by_year):.4f} | "
          f"a company with {most_years} years counts as {tool.effective_count(most_years, rho_price):.2f} companies with this share between companies, and as {tool.effective_count(most_years, rho):.2f} with the queue's rho {rho:.4f} | the queue's count of 16 years {tool.effective_count(16, rho):.3f}")

    # ---- how much of each outcome's variance lies between the fifths of each measure (the same calculation as the queue's weights for its five features)
    share_rows, measured = [], {}
    for name in MEASURES:
        shares = []
        for label, outcome in outcomes.items():
            groups: dict[str, list[float]] = defaultdict(list)
            for number, value in outcome.items():
                groups[fifth_of(medians[name].get(number), cuts[name])].append(value)
            between, within = tool.variance_components(groups)
            share = between / (between + within) if between + within > 0 else 0.0
            if label != O3 or len(outcome) >= tool.MIN_COMPANIES_FOR_PRICE_OUTCOME:
                shares.append(share)
            share_rows.append({"measure": name, "outcome": label, "training_companies": len(outcome), "of_them_without_a_value_of_the_measure": len(groups.get(NO_VALUE, [])), "levels": len(groups), "variance_between_levels": f"{between:.6f}", "variance_within_levels": f"{within:.6f}", "share_between_levels": f"{share:.4f}",
                               **{f"mean_of_the_outcome_in_the_{fifth.replace(' ', '_')}": f"{statistics.fmean(groups[fifth]):.3f}" if groups.get(fifth) else "" for fifth in FIFTHS}})
            print("variance share | " + " | ".join(f"{key} {value}" for key, value in share_rows[-1].items()))
        measured[name] = sum(shares) / len(shares)
    print("measured weights of the fifths (mean of the shares over the outcomes, the rule of the queue's weights) | " + " | ".join(f"{name} {weight:.4f}" for name, weight in measured.items()))
    write_table(HERE / "variance shares - how much of each outcome lies between the fifths of each measure.tsv", share_rows, arguments.overwrite)

    # ---- the price outcome against chance: how large a share between levels random deals of the same outcomes give, for the five features of the queue and the fifths of the three measures
    chance_rows = []
    for name, level_of in [(feature, {number: training[number][feature] for number in share_price_rose}) for feature in tool.FEATURES] + [(f"fifths of {name}", {number: fifth_of(medians[name].get(number), cuts[name]) for number in share_price_rose}) for name in MEASURES]:
        found, reached_by_5_percent, part_at_or_above = share_against_chance(share_price_rose, level_of, DEALS, f"{EXAMPLE_KEY}|deals|{name}", tool.share_between)
        chance_rows.append({"levels_of": name, "outcome": O3, "training_companies": len(share_price_rose), "levels": len(set(level_of.values())), "levels_with_one_company": sum(1 for count in Counter(level_of.values()).values() if count == 1),
                            "share_between_levels": f"{found:.4f}", "share_that_5_percent_of_random_deals_reach_or_pass": f"{reached_by_5_percent:.4f}", "part_of_the_random_deals_at_or_above_the_share": f"{part_at_or_above:.4f}", "random_deals": DEALS})
        print("price outcome against chance | " + " | ".join(f"{key} {value}" for key, value in chance_rows[-1].items()))
    write_table(HERE / "price outcome against chance - shares between levels and random deals.tsv", chance_rows, arguments.overwrite)

    # ---- the orders of the price fetch, each for the companies still to fetch, with the companies that have prices taken as given
    once = lambda unit: 1.0 if unit["periods"] > 0 else 0.0
    by_id = {unit["id"]: unit for unit in todo}
    in_frame = [unit for unit in todo if unit["periods"] > 0]          # the companies with a fiscal year of profit beside a listed price; the others stand last in every order, as they do in the queue
    not_in_frame = sorted((unit for unit in todo if unit["periods"] == 0), key=lambda unit: tool.keyed_fraction(f"{EXAMPLE_KEY}|last|{unit['id']}"))
    as_built = [unit for unit, _gain in tool.greedy_order(todo, weights, already=done)]
    orders = [("the queue as built (five features and the count of years)", as_built)]
    if arguments.compare_weights_table:
        other_table = Path(arguments.compare_weights_table)
        _other_rows, other_weights, other_rho = read_weights(other_table, tool.FEATURES)
        other_done, other_todo, _elsewhere, _unserved = tool.units_of(companies, other_rho, spans, given_up)
        print(f"weights for the comparison | table {other_table.name} | " + " | ".join(f"{feature} {weight:.4f}" for feature, weight in other_weights.items()) + f" | rho {other_rho:.4f}")
        orders.append(("the queue as it would be built with the weights of the table for the comparison", [by_id[unit["id"]] for unit, _gain in tool.greedy_order(other_todo, other_weights, already=other_done)]))
    price_done, price_todo, _elsewhere, _unserved = tool.units_of(companies, rho_price, spans, given_up)
    orders.append(("the queue with the count of years by the price outcome's own share between companies (five features; a company's years count for more)", [by_id[unit["id"]] for unit, _gain in tool.greedy_order(price_todo, weights, already=price_done)]))
    without_years = [by_id[unit["id"]] for unit, _gain in tool.greedy_order([{**unit, "count": once(unit)} for unit in todo], weights, already=[{**unit, "count": once(unit)} for unit in done])]
    # the same sequence of groups as the queue with every company counted once (a group: equal levels of the five features and equal number of symbols to fetch); within a group a company stands at its keyed fraction divided by its years, so a company with twice the years is about twice as likely to be among the first
    cell_of = lambda unit: (unit["levels"], unit["cost"], unit["periods"] > 0)
    members_of: dict = defaultdict(list)
    for unit in todo:
        members_of[cell_of(unit)].append(unit)
    for members in members_of.values():
        members.sort(key=lambda unit: tool.keyed_fraction(f"{EXAMPLE_KEY}|within|{unit['id']}") / unit["periods"] if unit["periods"] > 0 else math.inf)
    place: Counter = Counter()
    more_years_likelier = []
    for unit in without_years:
        more_years_likelier.append(members_of[cell_of(unit)][place[cell_of(unit)]])
        place[cell_of(unit)] += 1
    measure_weights = {name: 0.5 for name in MEASURES}          # equal weights, not measured: h = 1 for every fifth
    by_measures = [by_id[unit["id"]] for unit, _gain in tool.greedy_order([{**unit, "levels": fifths_of(unit), "count": 1.0} for unit in todo], measure_weights, already=[{**unit, "levels": fifths_of(unit), "count": 1.0} for unit in done])]

    def features_and_measures(weights_of_the_measures: dict[str, float]) -> list[dict]:
        both = {**weights, **weights_of_the_measures}
        return [by_id[unit["id"]] for unit, _gain in tool.greedy_order([{**unit, "levels": unit["levels"] + fifths_of(unit), "count": once(unit)} for unit in todo], both, already=[{**unit, "levels": unit["levels"] + fifths_of(unit), "count": once(unit)} for unit in done])]

    orders += [("the queue with every company counted once (five features, no count of years)", without_years),
               ("the queue with every company counted once, and within a group of equal features a chance to come first in proportion to the years (approximately known chances)", more_years_likelier),
               ("spread over fifths of three business measures only (equal weights, not measured)", by_measures),
               ("the five features and the fifths of the three measures, every company counted once (each measure with the mean of the five weights, a choice of this example)", features_and_measures({name: sum(weights.values()) / len(weights) for name in MEASURES})),
               ("the five features and the fifths of the three measures, every company counted once (each measure with its measured weight)", features_and_measures(measured)),
               ("a keyed random order (every company the same chance)", sorted(in_frame, key=lambda unit: tool.keyed_fraction(f"{EXAMPLE_KEY}|random|{unit['id']}")) + not_in_frame),
               ("a keyed draw within strata of home economy and listing, in proportion to the square root of the stratum (known chances)", square_root_order(in_frame, lambda unit: (unit["home_economy"], unit["listing"]), tool.keyed_fraction) + not_in_frame),
               ("a keyed draw with chances in proportion to the number of fiscal years with profit and a listed price (known chances)", order_by_chance(in_frame, lambda unit: unit["periods"], tool.keyed_fraction) + not_in_frame)]
    whole = tool.objective(todo, weights)
    all_training_positive = [share_positive[unit["id"]] for unit in todo if unit["id"] in share_positive]
    worth_for_a_price_outcome = lambda units: sum(tool.effective_count(unit["periods"], rho_price) for unit in units)
    slope_of = lambda units: percent(information(cells_of([company_table[unit["id"]] for unit in units])), reference_served)
    print(f"the companies with prices now | {len(done)} | information on a slope on GDP growth, percent of that of all served companies, GDP growth held, economy levels {slope_of(done)[2]} | economy and year levels {slope_of(done)[3]} | fiscal years with profit and a listed price {sum(unit['periods'] for unit in done)} | effective number for a yearly price outcome {worth_for_a_price_outcome(done):.0f} | the same for all served companies {worth_for_a_price_outcome(price_capable):.0f} | fiscal years of all served companies {sum(unit['periods'] for unit in price_capable)}")
    order_rows = []
    for budget in BUDGETS:
        reference_ids = {unit["id"] for unit in prefix(as_built, budget)[0]}
        for name, order in orders:
            taken, used = prefix(order, budget)
            economies = Counter(unit["home_economy"] for unit in taken)
            smallest = {measure_name: min(Counter(fifth_of(medians[measure_name].get(unit["id"]), cuts[measure_name]) for unit in taken).get(fifth, 0) for fifth in FIFTHS) for measure_name in MEASURES}
            positive = [share_positive[unit["id"]] for unit in taken if unit["id"] in share_positive]
            slope = slope_of(done + taken)
            order_rows.append({"order": name, "symbols_allowed": budget, "symbols_used": used, "companies": len(taken), "training_side": sum(1 for unit in taken if unit["side"] == "training"), "test_side": sum(1 for unit in taken if unit["side"] == "test"),
                               "companies_also_in_the_same_stretch_of_the_queue_as_built": sum(1 for unit in taken if unit["id"] in reference_ids),
                               "home_economies": len(economies), "home_economies_with_5_or_more": sum(1 for count in economies.values() if count >= 5), "outside_the_united_states": sum(1 for unit in taken if unit["home_economy"] != "US"),
                               "ended_listings_percent": f"{sum(1 for unit in taken if unit['listing'] == 'ended stock only') / len(taken) * 100:.1f}", "fiscal_years_with_profit_and_a_listed_price": sum(unit["periods"] for unit in taken), "mean_fiscal_years_with_profit_and_a_listed_price": f"{statistics.fmean(unit['periods'] for unit in taken):.2f}",
                               "with_5_or_more_such_years_percent": f"{sum(1 for unit in taken if unit['periods'] >= 5) / len(taken) * 100:.1f}", "percent_of_F_of_all_companies_to_fetch": f"{tool.objective(taken, weights) / whole * 100:.1f}",
                               "with_the_companies_that_have_prices_now_information_on_a_slope_percent_of_all_served_companies_held_economy_levels": slope[2], "the_same_economy_and_year_levels": slope[3],
                               "with_the_companies_that_have_prices_now_effective_number_for_a_yearly_price_outcome_percent_of_all_served_companies": f"{worth_for_a_price_outcome(done + taken) / worth_for_a_price_outcome(price_capable) * 100:.1f}",
                               "with_the_companies_that_have_prices_now_fiscal_years_with_profit_and_a_listed_price_percent_of_all_served_companies": f"{sum(unit['periods'] for unit in done + taken) / sum(unit['periods'] for unit in price_capable) * 100:.1f}",
                               **{f"smallest_fifth_of_{measure_name.replace(' ', '_')}": count for measure_name, count in smallest.items()}, "without_a_value_of_return_on_assets": sum(1 for unit in taken if unit["id"] not in medians["return on assets"]),
                               **{f"sum_of_squares_of_the_percentile_score_of_{measure_name.replace(' ', '_')}": f"{sum_of_squares(scores_of(taken, measure_name)):.2f}" for measure_name in MEASURES},
                               **{f"mean_square_of_the_percentile_score_of_{measure_name.replace(' ', '_')}": f"{sum_of_squares(scores_of(taken, measure_name)) / max(1, len(scores_of(taken, measure_name))):.4f}" for measure_name in MEASURES},
                               "training_companies_with_O1": len(positive), "mean_O1_share_of_fiscal_years_with_a_profit_above_zero": f"{statistics.fmean(positive):.3f}" if positive else ""})
            print("order | " + " | ".join(f"{key} {value}" for key, value in order_rows[-1].items()))
    everyone = Counter(unit["home_economy"] for unit in todo)
    print(f"all companies to fetch | {len(todo)} | symbols {symbols_of(todo)[0]} | home economies {len(everyone)} | outside the United States {sum(1 for unit in todo if unit['home_economy'] != 'US')} | ended listings percent {sum(1 for unit in todo if unit['listing'] == 'ended stock only') / len(todo) * 100:.1f} | "
          f"fiscal years with profit and a listed price {sum(unit['periods'] for unit in todo)} | mean {statistics.fmean(unit['periods'] for unit in todo):.2f} | with 5 or more percent {sum(1 for unit in todo if unit['periods'] >= 5) / len(todo) * 100:.1f} | without such a year {len(not_in_frame)} | training companies with O1 {len(all_training_positive)} | their mean O1 {statistics.fmean(all_training_positive):.3f} | standard deviation of O1 among them {statistics.stdev(all_training_positive):.3f} | companies with more than one symbol to fetch {sum(1 for unit in todo if len(unit['missing']) > 1)} | mean square of the percentile score over all companies to fetch | " + " | ".join(f"{measure_name} {sum_of_squares(scores_of(todo, measure_name)) / max(1, len(scores_of(todo, measure_name))):.4f}" for measure_name in MEASURES))
    for name, order in (("the queue with every company counted once", without_years), ("the queue as built", as_built)):
        cells, of_two, in_keyed_order = stands_in_keyed_order(order, cell_of, tool.keyed_fraction)
        print(f"cells of equal feature levels and equal number of symbols to fetch | {name} | cells {cells} | with two or more companies {of_two} | companies in those {sum(count for count in Counter(cell_of(unit) for unit in order).values() if count >= 2)} | cells in which the companies stand in the order of their keyed fraction {in_keyed_order}")
    write_table(HERE / "orders - what the first symbols hold under each order.tsv", order_rows, arguments.overwrite)

    # ---- how the measures' fifths are filled among the companies that have prices now
    now_rows = []
    for name in MEASURES:
        counts = Counter(fifth_of(medians[name].get(unit["id"]), cuts[name]) for unit in done)
        now_rows.append({"measure": name, **{fifth: counts.get(fifth, 0) for fifth in FIFTHS}, NO_VALUE: counts.get(NO_VALUE, 0), "companies_with_prices_on_disk": len(done)})
        print("prices on disk now | " + " | ".join(f"{key} {value}" for key, value in now_rows[-1].items()))
    write_table(HERE / "prices on disk now - companies by fifth of each measure.tsv", now_rows, arguments.overwrite)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run")
    run.add_argument("--overwrite", action="store_true", help="replace this program's own tables")
    run.add_argument("--weights-table", default="", help="the table of the queue's weights to use; default: the table in force in Processed data/Price collection")
    run.add_argument("--compare-weights-table", default="", help="a second table of the queue's weights; the queue is then also ordered with these weights")
    arguments = parser.parse_args()
    return command_run(arguments)


if __name__ == "__main__":
    sys.exit(main())
