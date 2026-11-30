#!/usr/bin/env python3
"""The keyed draw: the order of the price fetch when only a known number of symbols can still be fetched (stage 13 of `Data collection pipeline.md`).

Written by the AI (Claude Fable 5.2) on 2026-11-30 at the student's orders of 12:16 and 13:23 (decision record, entries 431 and 433): the price fetch ends after one run of eight hours on 2026-12-01; the order of the fetch is to keep as much variance over strata and measures as possible, with a random element; the seed text is that of the master split.
It changes nothing in the coverage table and nothing in the queue of `General tools/price_collection.py`. It writes an order of its own, which `price_collection.py collect --queue-file` reads. The choices in it (which features and measures, RIDGE, POWER) are the AI's; the student has not ruled on them. No outcome is used: not profit, not prices.
The model behind it, its assumptions and what one more company adds are explained in full in `Ad hoc/2026-11-30 Models behind the information estimates/description (written by the AI, 2026-11-30).md`, section 7.
Words of this head made exact on 2026-11-30 at the student's question of 15:13 (decision record, entry 441); no line of code was changed: "level" stands only for a group of a feature or a fifth of a measure, and the six grouping properties are called features (the first wording called them strata and spoke of "the predicted level of a company" for the value that the model gives).

What it does
  Given: the covered companies that have prices on disk. Frame: the covered companies with a symbol that a provider serves, a symbol still to fetch, and at least one fiscal year with profit and a listed price.
  Levels of a company: one level of each of six features (the five features of the price tool: home economy, industry division, size, kind, listing; and the band of its years, YEAR_BANDS), and for each of MEASURES the fifth in which the median over its fiscal years 2010 to 2025 lies, or "no value".
      A level is one group of a feature, or one fifth (or "no value") of a measure; every company has exactly one level of each, ten in all.
      The cut points of the fifths come from the training-side companies that a provider serves (decision record, entry 144). A company's own fifth is found from its own values, which are features and no outcomes.
  Row of a company: x = 1 for the constant and for each of its levels, 0 elsewhere.
  What a set S of companies keeps:   M(S) = L + sum over S of x x'     (L: RIDGE on the diagonal, RIDGE_OF_THE_CONSTANT for the constant).
      information(S) = (log2 det M(S) - log2 det L) / 2   bits. For an outcome y = x'b + noise with the same noise variance for every company, and level effects b whose variance is the noise variance divided by RIDGE,
                       this is what the outcomes of S tell about b (the mutual information). It grows when S holds more levels and holds them more evenly.
      loss(S)        = mean over all served companies j of  x_j' M(S)^-1 x_j : the variance with which S lets x_j'b be estimated (the value that the model gives for company j before its own noise), in units of the noise variance, averaged over the companies. Lower is better.
  What one more company adds: its leverage h = x' M^-1 x; the information grows by log2(1 + h) / 2.
  Chance of a company of the frame:   p = min(1, s * (h / c)^POWER),   c = its symbols still to fetch.
      h is taken at the set that the draw is expected to give:  M = L + sum over the given of x x' + sum over the frame of p x x'.
      s is set so that the expected number of symbols, the sum of p c, equals the symbols that can still be fetched. The two steps are repeated until the chances stop moving.
      POWER 0 gives every company the same chance. A large POWER leaves chances only to the companies that add most. With one feature alone and POWER 1, a level gets a number of companies about in proportion to the square root of its size (shown in the tests).
  Order: a company stands at u / p, with u its keyed fraction, from SHA-256 of "<seed text>|<DRAW_NAME>|<company number>". The seed text is that of the master split (`Data splits/Split register.md`).
      The stretch from the start that fits the symbols is the draw. A shorter stretch is a draw in which every chance is lower in the same proportion, so an early stop keeps the design.
      Companies of the frame come first; the companies without a fiscal year beside a listed price stand last, by their keyed fraction.

How many symbols a run can fetch (command capacity): the run of `price_collection.py collect` is played through with that tool's own limit functions and its log of requests, without a request.

Commands
  capacity  --start "2026-12-01 16:00:00" --hours 8 [--provider NAME]: prints the batches that a run from that moment could make and their sum. Nothing is fetched or written.
  build     --symbols N [--power P] [--write] [--overwrite]: computes the chances and the order from the files on disk now, prints what the draw is expected to hold and what its stretch holds.
            With --write it writes `Processed data/Price collection/price queue of the keyed draw.tsv` (the form that `collect --queue-file` reads, with the chance, the keyed fraction and the place of every company). It refuses while a collection loop runs.
Bounds: the largest input is the table of company measures by fiscal year (about 50 MB), read row by row; per company the medians of four ratios are kept. Matrices have one row per level (about a hundred); a company's row is a short list of positions.
Output: labels and data only.
"""
from __future__ import annotations

import argparse
import bisect
import csv
import hashlib
import importlib.util
import math
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

try:
    import fcntl
except ImportError:  # not on every system
    fcntl = None

PROJECT = Path(__file__).resolve().parent.parent
OUT = PROJECT / "Processed data" / "Price collection"
MEASURE_TABLE = PROJECT / "Processed data" / "Tables of measures" / "company measures by fiscal year.tsv"
SPLIT_REGISTER = PROJECT / "Data splits" / "Split register.md"
QUEUE_OF_THE_DRAW = OUT / "price queue of the keyed draw.tsv"
DRAW_NAME = "price draw of 2026-11-30"
YEARS = "years"
YEAR_BANDS = ((1, 2, "1 to 2 years"), (3, 5, "3 to 5 years"), (6, 10, "6 to 10 years"), (11, 10 ** 6, "11 years or more"))
NO_YEAR = "no year"
# (name, column of the ratio or of its upper part, column of its lower part or None): each is taken as the median over a company's fiscal years FIRST_YEAR to LAST_YEAR
MEASURES = (("return on assets", "C14_return_on_assets", None), ("return on equity", "C15_return_on_equity", None), ("equity against total assets", "C16_equity_against_total_assets", None),
            ("free cash flow against total assets", "C13_free_cash_flow", "C02_total_assets"))
FIRST_YEAR, LAST_YEAR = 2010, 2025
FIFTHS = ("1st fifth", "2nd fifth", "3rd fifth", "4th fifth", "5th fifth")
NO_VALUE = "no value"
RIDGE = 8.0                  # the noise variance divided by the variance of a level effect; 8 is close to the mean of the price queue's five weights (a share of about 0.11 between levels)
RIDGE_OF_THE_CONSTANT = 0.01
POWER = 1.0
ROUNDS = 200
STILL = 1e-5                 # the chances have stopped moving when none moves by more than this in a round
SECONDS_A_REQUEST = 3.5      # 50 requests took 175 to 185 seconds in the batches of 2026-11-27 and 2026-11-30


def table(path: Path, delimiter: str = "\t"):
    with open(path, encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle, delimiter=delimiter)


def price_tool():
    """The price tool, loaded by its path, so that its limits, its units and its features are not written a second time."""
    spec = importlib.util.spec_from_file_location("price_collection_for_the_draw", PROJECT / "General tools" / "price_collection.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def seed_text_of_the_master_split(register: Path = SPLIT_REGISTER) -> str:
    """The seed text of the split named master, from its line of the split register."""
    for line in register.read_text(encoding="utf-8").splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) >= 6 and cells[0] == "master":
            return cells[5]
    raise SystemExit("refused | the split register holds no line of the split named master")


def keyed_fraction(seed_text: str, company: str) -> float:
    """A number in [0, 1) that depends only on the seed text, DRAW_NAME and the company number. Pure."""
    return int(hashlib.sha256(f"{seed_text}|{DRAW_NAME}|{company}".encode("utf-8")).hexdigest()[:13], 16) / 16 ** 13


def year_band(years: int) -> str:
    """The band of a number of fiscal years with profit and a listed price. Pure."""
    return next((label for low, high, label in YEAR_BANDS if low <= years <= high), NO_YEAR)


def cut_points(values: list[float]) -> list[float]:
    """The 20th, 40th, 60th and 80th percentile of a list of numbers (the value at position p * N of the sorted list). Pure."""
    ordered = sorted(values)
    return [ordered[min(len(ordered) - 1, int(share * len(ordered)))] for share in (0.2, 0.4, 0.6, 0.8)]


def fifth_of(value: float | None, cuts: list[float]) -> str:
    """The fifth in which a value lies by four cut points; NO_VALUE for None. Pure."""
    return NO_VALUE if value is None else FIFTHS[bisect.bisect_right(cuts, value)]


def number_or_none(text: str) -> float | None:
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def medians_of_the_measures(path: Path = MEASURE_TABLE) -> dict[str, dict[str, float]]:
    """{measure: {company: median over its fiscal years FIRST_YEAR to LAST_YEAR}} from the table of company measures by fiscal year. A ratio of two columns needs a lower part above zero."""
    lists: dict[str, dict[str, list[float]]] = {name: defaultdict(list) for name, _upper, _lower in MEASURES}
    for row in table(path):
        if not str(FIRST_YEAR) <= row["fiscal_year_end"][:4] <= str(LAST_YEAR):
            continue
        for name, upper, lower in MEASURES:
            value = number_or_none(row[upper])
            if value is not None and lower is not None:
                below = number_or_none(row[lower])
                value = value / below if below is not None and below > 0 else None
            if value is not None:
                lists[name][row["company_number"]].append(value)
    return {name: {number: statistics.median(values) for number, values in by_company.items()} for name, by_company in lists.items()}


def levels_of(unit: dict, features: tuple, medians: dict[str, dict[str, float]], cuts: dict[str, list[float]]) -> list[tuple[str, str]]:
    """[(feature or measure, level)] of a company: its level in each feature, the band of its years, and its fifth of each measure. Pure."""
    return [(name, unit[name]) for name in features] + [(YEARS, year_band(unit["periods"]))] + [(name, fifth_of(medians[name].get(unit["id"]), cuts[name])) for name, _upper, _lower in MEASURES]


def positions(all_levels: list[list[tuple[str, str]]]) -> dict[tuple[str, str], int]:
    """{(feature, level): position}, positions from 1 in sorted order; position 0 is the constant. Pure."""
    return {key: place for place, key in enumerate(sorted({key for levels in all_levels for key in levels}), start=1)}


def row_of(levels: list[tuple[str, str]], place: dict[tuple[str, str], int]) -> list[int]:
    """The positions at which a company's row holds a 1. Pure."""
    return [0] + [place[key] for key in levels]


def ridge_matrix(size: int, ridge: float = RIDGE, ridge_of_the_constant: float = RIDGE_OF_THE_CONSTANT) -> list[list[float]]:
    """L: `ridge` on the diagonal, `ridge_of_the_constant` at position 0. Pure."""
    return [[(ridge_of_the_constant if i == 0 else ridge) if i == j else 0.0 for j in range(size)] for i in range(size)]


def add_rows(matrix: list[list[float]], rows: list[list[int]], weights: list[float]) -> None:
    """Adds weight * x x' of every row to the matrix, in place."""
    for row, weight in zip(rows, weights):
        if weight:
            for a in row:
                line = matrix[a]
                for b in row:
                    line[b] += weight


def invert(matrix: list[list[float]]) -> tuple[list[list[float]], float]:
    """(inverse, natural logarithm of the determinant) of a symmetric matrix with a positive determinant on every leading block, by elimination on the diagonal. Pure."""
    size = len(matrix)
    work = [list(row) + [1.0 if i == j else 0.0 for j in range(size)] for i, row in enumerate(matrix)]
    log_determinant = 0.0
    for k in range(size):
        pivot = work[k][k]
        if pivot <= 0:
            raise ValueError("the matrix is not positive definite")
        log_determinant += math.log(pivot)
        scaled = [value / pivot for value in work[k]]
        work[k] = scaled
        for i in range(size):
            if i != k:
                factor = work[i][k]
                if factor:
                    work[i] = [value - factor * other for value, other in zip(work[i], scaled)]
    return [row[size:] for row in work], log_determinant


def leverage(row: list[int], inverse: list[list[float]]) -> float:
    """x' A x for a row of ones at the given positions. Pure."""
    return sum(inverse[a][b] for a in row for b in row)


def scale_for(scores: list[float], costs: list[int], symbols: float) -> float:
    """s with sum of min(1, s * score) * cost = symbols, by halving; infinity if every chance may be 1. Pure."""
    if sum(cost for score, cost in zip(scores, costs) if score > 0) <= symbols:
        return math.inf
    low, high = 0.0, 1.0
    spent = lambda scale: sum(min(1.0, scale * score) * cost for score, cost in zip(scores, costs))
    while spent(high) < symbols:
        high *= 2.0
    for _step in range(80):
        middle = (low + high) / 2.0
        low, high = (middle, high) if spent(middle) < symbols else (low, middle)
    return (low + high) / 2.0


def chances(frame_rows: list[list[int]], costs: list[int], given_rows: list[list[int]], size: int, symbols: float, power: float = POWER, ridge: float = RIDGE, rounds: int = ROUNDS) -> tuple[list[float], int, float]:
    """(the chance of every company of the frame, rounds used, the largest move of a chance in the last round). See the head of this file. Pure."""
    base = ridge_matrix(size, ridge)
    add_rows(base, given_rows, [1.0] * len(given_rows))
    total = sum(costs)
    chance = [min(1.0, symbols / total)] * len(frame_rows) if total else []
    moved, used, fresh = 0.0, 0, chance
    if power == 0 or not frame_rows:
        return chance, used, moved
    for used in range(1, rounds + 1):
        matrix = [list(line) for line in base]
        add_rows(matrix, frame_rows, chance)
        inverse, _log_determinant = invert(matrix)
        scores = [(leverage(row, inverse) / cost) ** power for row, cost in zip(frame_rows, costs)]
        scale = scale_for(scores, costs, symbols)
        fresh = [min(1.0, scale * score) for score in scores]
        moved = max(abs(new - old) for new, old in zip(fresh, chance))
        chance = [(new + old) / 2.0 for new, old in zip(fresh, chance)]       # half a step, so that the rounds settle instead of swinging
        if moved < STILL:
            break
    return fresh, used, moved       # the chances of the last round as computed: they are in exact proportion to (h / c)^power and their symbols sum to the symbols allowed


def information_and_loss(rows: list[list[int]], weights: list[float], size: int, everyone: list[list[int]], ridge: float = RIDGE) -> tuple[float, float]:
    """(information in bits, loss) of a set of rows with weights (1 for a company that is in; a chance for a company that may be in), with the loss averaged over the rows of `everyone`. Pure."""
    matrix = ridge_matrix(size, ridge)
    _unused, log_of_the_ridge = invert(matrix)
    add_rows(matrix, rows, weights)
    inverse, log_determinant = invert(matrix)
    moments = [[0.0] * size for _line in range(size)]
    add_rows(moments, everyone, [1.0 / len(everyone)] * len(everyone))
    return (log_determinant - log_of_the_ridge) / (2.0 * math.log(2.0)), sum(a * b for line, other in zip(inverse, moments) for a, b in zip(line, other))


def order_of(units: list[dict], chance: list[float], seed_text: str) -> list[tuple[dict, float, float, float]]:
    """[(unit, chance, keyed fraction, place)] in the order of the place u / p; a company without a chance stands after all others, by its keyed fraction. Pure."""
    placed = []
    for unit, value in zip(units, chance):
        fraction = keyed_fraction(seed_text, unit["id"])
        placed.append((unit, value, fraction, fraction / value if value > 0 else math.inf))
    return sorted(placed, key=lambda item: (item[3], item[2]))


def stretch(order: list[dict], symbols: int) -> tuple[list[dict], int]:
    """The companies of an order, from its start, whose symbols to fetch fit into a number of different symbols, and the symbols used. It stops at the first company that does not fit. Pure."""
    spent: set[str] = set()
    taken = []
    for unit in order:
        if len(spent | set(unit["missing"])) > symbols:
            break
        spent |= set(unit["missing"])
        taken.append(unit)
    return taken, len(spent)


def simulate_run(tool, provider: str, history: list[tuple[float, str, bool]], start: float, hours: float, wanted: int, seconds_a_request: float = SECONDS_A_REQUEST) -> tuple[int, list[tuple[float, int]]]:
    """(requests made, [(moment a batch begins, its requests)]) of a run of the price tool's loop at one provider that begins at `start` and lasts `hours`, played through with the tool's own limit functions and no request. Pure but for the tool's functions.
    The loop makes a batch when one is free, else waits; it ends when the next batch would begin after the hours given."""
    now, deadline, requests, batches, made = start, start + hours * 3600.0, list(history), [], 0
    limits = tool.LIMITS[provider]
    while made < wanted:
        wait = tool.seconds_until_batch(now, requests, limits, wanted - made)
        if wait is None:
            break
        if wait > 0:
            if now + wait + 5 > deadline:
                break
            now += wait + 5
            continue
        free = int(min(tool.allowance(now, requests, limits)["requests now"], wanted - made))
        if free <= 0:
            break
        batches.append((now, free))
        for _request in range(free):
            requests.append((now, f"played through {made}", True))
            made += 1
            now += seconds_a_request
    return made, batches


def moment_of(text: str) -> float:
    """Seconds since 1970 of a local time of the form 2026-12-01 16:00:00."""
    return time.mktime(time.strptime(text, "%Y-%m-%d %H:%M:%S"))


def command_capacity(arguments: argparse.Namespace) -> int:
    tool = price_tool()
    start = moment_of(arguments.start)
    for provider in [name.strip() for name in arguments.providers.split(",") if name.strip() in tool.LIMITS]:
        made, batches = simulate_run(tool, provider, tool.request_history(provider), start, arguments.hours, 10 ** 6)
        print(f"capacity | {provider} | run from {arguments.start} for {arguments.hours} hours | requests {made} | batches {len(batches)} | " + " | ".join(f"{time.strftime('%m-%d %H:%M:%S', time.localtime(moment))}: {count}" for moment, count in batches))
    return 0


def frame_and_given(tool) -> tuple[list[dict], list[dict], list[dict], list[dict]]:
    """(given, frame, the companies to fetch without a year, everyone served with a year or with prices) from the price tool's own view of the files on disk."""
    files = tool.files_on_disk()
    spans = {symbol: tool.file_span(path) for symbol, path in files.items()}
    done, todo, _elsewhere, _unserved = tool.units_of(tool.covered_companies(), 0.5, spans, tool.symbols_given_up("Alpha Vantage"))
    frame = [unit for unit in todo if unit["periods"] > 0]
    return done, frame, [unit for unit in todo if unit["periods"] <= 0], done + frame


def prepared(tool) -> dict:
    """Everything the chances need: the given companies, the frame, the rows, the positions, the medians and the cut points."""
    given, frame, without_a_year, everyone = frame_and_given(tool)
    medians = medians_of_the_measures()
    training = {unit["id"] for unit in everyone + without_a_year if unit["side"] == "training"}
    cuts = {name: cut_points([value for number, value in medians[name].items() if number in training]) for name, _upper, _lower in MEASURES}
    levels = {unit["id"]: levels_of(unit, tool.FEATURES, medians, cuts) for unit in everyone}
    place = positions(list(levels.values()))
    rows = {number: row_of(own, place) for number, own in levels.items()}
    return {"given": given, "frame": frame, "without_a_year": without_a_year, "everyone": everyone, "medians": medians, "cuts": cuts, "levels": levels, "place": place, "rows": rows, "size": len(place) + 1}


def summary_of(units: list[dict], levels: dict[str, list[tuple[str, str]]], weights: list[float] | None = None) -> dict[str, dict[str, float]]:
    """{feature or measure: {level: number of companies, or the sum of their weights}}. Pure."""
    counts: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    for index, unit in enumerate(units):
        for name, level in levels[unit["id"]]:
            counts[name][level] += 1.0 if weights is None else weights[index]
    return counts


def loop_is_running() -> bool:
    """Whether a collection loop holds the lock of the price tool."""
    lock = OUT / "collection loop is running.lock"
    if fcntl is None or not lock.exists():
        return False
    with open(lock, "a") as guard:
        try:
            fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return True
        fcntl.flock(guard, fcntl.LOCK_UN)
    return False


def command_build(arguments: argparse.Namespace) -> int:
    tool = price_tool()
    seed_text = seed_text_of_the_master_split()
    data = prepared(tool)
    given, frame, rows, size = data["given"], data["frame"], data["rows"], data["size"]
    frame_rows, given_rows, costs = [rows[unit["id"]] for unit in frame], [rows[unit["id"]] for unit in given], [len(unit["missing"]) for unit in frame]
    everyone_rows = [rows[unit["id"]] for unit in data["everyone"]]
    chance, used, moved = chances(frame_rows, costs, given_rows, size, arguments.symbols, arguments.power)
    print(f"keyed draw | seed text of the master split | draw name {DRAW_NAME} | given (prices on disk) {len(given)} | frame {len(frame)} | their symbols counted once for each company {sum(costs)} | to fetch without a year {len(data['without_a_year'])} | positions of a row {size} | "
          f"symbols that can still be fetched {arguments.symbols} | power {arguments.power} | ridge {RIDGE} | rounds {used} | largest move of a chance in the last round {moved:.2e}")
    print(f"chances | expected symbols {sum(value * cost for value, cost in zip(chance, costs)):.1f} | expected companies {sum(chance):.1f} | smallest {min(chance):.5f} | median {statistics.median(chance):.5f} | largest {max(chance):.5f} | chances of 1 {sum(1 for value in chance if value >= 1.0)} | "
          f"chance of the same for all {arguments.symbols / sum(costs):.5f}")
    ordered = order_of(frame, chance, seed_text)
    taken, spent = stretch([unit for unit, _chance, _fraction, _place in ordered], arguments.symbols)
    for label, members, weights in (("given", given, [1.0] * len(given)), ("given and the expected draw", given + frame, [1.0] * len(given) + chance), ("given and the stretch of this order", given + taken, [1.0] * (len(given) + len(taken))),
                                    ("everyone served", data["everyone"], [1.0] * len(data["everyone"]))):
        bits, loss = information_and_loss([rows[unit["id"]] for unit in members], weights, size, everyone_rows)
        print(f"what a set keeps | {label} | companies {sum(weights):.1f} | information in bits {bits:.2f} | loss {loss:.5f}")
    print(f"stretch of this order | symbols allowed {arguments.symbols} | symbols used {spent} | companies {len(taken)} | training side {sum(1 for unit in taken if unit['side'] == 'training')} | test side {sum(1 for unit in taken if unit['side'] == 'test')} | "
          f"home economies {len({unit['home_economy'] for unit in taken})} | outside the United States {sum(1 for unit in taken if unit['home_economy'] != 'US')} | ended listings {sum(1 for unit in taken if unit['listing'] == 'ended stock only')} | "
          f"fiscal years with profit and a listed price {sum(unit['periods'] for unit in taken)}")
    counted, expected = summary_of(taken, data["levels"]), summary_of(frame, data["levels"], chance)
    in_frame, in_given = summary_of(frame, data["levels"]), summary_of(given, data["levels"])
    for name in list(tool.FEATURES[1:]) + [YEARS] + [measure for measure, _upper, _lower in MEASURES]:
        print(f"levels | {name} | " + " | ".join(f"{level}: frame {in_frame[name].get(level, 0):.0f}, given {in_given[name].get(level, 0):.0f}, expected {expected[name].get(level, 0):.1f}, in the stretch {counted[name].get(level, 0):.0f}" for level in sorted(set(in_frame[name]) | set(in_given[name]))))
    economies = sorted(set(in_frame["home_economy"]) | set(in_given["home_economy"]), key=lambda level: -in_frame["home_economy"].get(level, 0))
    print("levels | home_economy | " + " | ".join(f"{level}: frame {in_frame['home_economy'].get(level, 0):.0f}, given {in_given['home_economy'].get(level, 0):.0f}, expected {expected['home_economy'].get(level, 0):.1f}, in the stretch {counted['home_economy'].get(level, 0):.0f}" for level in economies))
    if not arguments.write:
        print("dry run | nothing was written; pass --write to write the queue of the draw")
        return 0
    if loop_is_running():
        print("refused | a collection loop is running; the queue of the draw is not written while a loop reads it")
        return 2
    if QUEUE_OF_THE_DRAW.exists() and not arguments.overwrite:
        print(f"refused | the table exists; pass --overwrite to replace it | {QUEUE_OF_THE_DRAW.name}")
        return 2
    last = sorted(data["without_a_year"], key=lambda unit: keyed_fraction(seed_text, unit["id"]))
    lines, listed = [], set()
    for rank, (unit, value, fraction, place) in enumerate(ordered + [(unit, 0.0, keyed_fraction(seed_text, unit["id"]), math.inf) for unit in last], start=1):
        listed.update(unit["missing"])
        own = dict(data["levels"].get(unit["id"], []))
        lines.append({"rank": rank, "company_number": unit["id"], "state": "to fetch", "side": unit["side"], **{feature: unit[feature] for feature in tool.FEATURES}, "fiscal_years_with_profit_and_a_listed_price": unit["periods"],
                      "band_of_years": own.get(YEARS, NO_YEAR), **{f"fifth_of_{name.replace(' ', '_')}": own.get(name, "") for name, _upper, _lower in MEASURES},
                      "symbols_to_fetch": ", ".join(unit["missing"]), "symbols_to_fetch_so_far": len(listed), tool.CURRENT_COLUMN: ", ".join(symbol for symbol in unit["missing"] if symbol in unit.get("current_symbols", [])),
                      "chance_at_the_symbols_planned": f"{value:.6f}", "keyed_fraction": f"{fraction:.9f}", "place_in_the_draw_keyed_fraction_divided_by_chance": "" if math.isinf(place) else f"{place:.6f}",
                      "symbols_planned_when_built": arguments.symbols, "power": arguments.power, "in_the_stretch_planned": "yes" if rank <= len(taken) else "no"})
    with open(QUEUE_OF_THE_DRAW, "w" if arguments.overwrite else "x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(lines[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(lines)
    print(f"table | {QUEUE_OF_THE_DRAW.name} | rows {len(lines)} | companies of the frame {len(ordered)} | different symbols {len(listed)}")
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    capacity = commands.add_parser("capacity")
    capacity.add_argument("--start", required=True, help='local time, of the form "2026-12-01 16:00:00"')
    capacity.add_argument("--hours", type=float, required=True)
    capacity.add_argument("--providers", default="Tiingo,Alpha Vantage")
    build = commands.add_parser("build")
    build.add_argument("--symbols", type=int, required=True, help="the different symbols that can still be fetched")
    build.add_argument("--power", type=float, default=POWER)
    build.add_argument("--write", action="store_true", help="write the queue of the draw; without it nothing is written")
    build.add_argument("--overwrite", action="store_true", help="replace the queue of the draw")
    arguments = parser.parse_args(argv)
    return {"capacity": command_capacity, "build": command_build}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
