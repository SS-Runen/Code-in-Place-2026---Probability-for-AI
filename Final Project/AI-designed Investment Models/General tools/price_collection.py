#!/usr/bin/env python3
"""Targeting and pacing of the price collection (stage 13 of `Data collection pipeline.md`): which covered company gets its prices first, and how fast, under the providers' limits.

Written by the AI (Claude Fable 5.2) on 2026-11-27 at the student's order of 16:09 (decision record, entry 396): "Based on the limits, implement a separate set of mechanisms in to ensure that the companies targeted for data collection are as diverse as possible and that the information or feature data collected has as much of a measurable effect as possible on profitability and price of publicly traded stock. Make efficient, proportionate, and targeted good use of the AI tokens and the information gathering rate limits."
It changes nothing in the coverage table: the covered companies are those of `Processed data/Collection coverage/companies.tsv`. This tool only decides the ORDER in which their prices are fetched and keeps the fetching inside the limits. The choices in it are the AI's; the student has not ruled on them.

The four mechanisms
  1. weights: how much a company feature tells about profitability, measured on the training side only (decision record, entry 144).
     Outcomes of a company: O1 = share of its fiscal years 2010 to 2025 with a profit above zero; O2 = share of its pairs of consecutive fiscal years in which profit rose.
     When month-end prices are on disk for MIN_COMPANIES_FOR_PRICE_OUTCOME or more training companies, a third outcome joins: O3 = share of calendar years in which the adjusted price at the year's end rose.
     For a feature d (home economy, industry division, size, kind, listing) with levels l:   y_i = mean + a[d, l(i)] + e_i,   a ~ (0, T2_d),   e ~ (0, V_d).
     T2_d and V_d by the one-way analysis of variance: T2_d = max(0, (MSB - MSW) / n0), V_d = MSW, n0 = (N - sum(n_l^2) / N) / (L - 1).   share_d = T2_d / (T2_d + V_d).   w_d = mean of share_d over the outcomes.
  2. queue: the order of the covered companies with a symbol in the provider's list. With N_l the effective number of companies of level l in a set S,
         F(S) = sum over d, l of  w_d * N_l / (N_l + h_d),      h_d = (1 - w_d) / w_d
     (the fall in the variance of the level effect a[d, l] after N_l observations, with the outcome's variance set to 1). F grows with every company, and less the more its levels are already filled.
     A company counts c_i = m_i / (1 + (m_i - 1) * rho): m_i = its fiscal years with profit and a listed price, rho = the correlation between the years of one company (measured on the training side for "profit above zero").
     The queue takes next the company with the largest gain of F per symbol to fetch. So every stretch of the queue from its start is, for its number of symbols, a greedy best set: an early stop loses as little as possible.
     Companies that already have their prices on disk stand first; a new build after more prices re-orders only the rest, with the weights measured anew.
  3. allowance: how many requests a provider's limits still allow now (different symbols a month, requests an hour, requests a day), counted from this tool's log and from the price files on disk.
  4. fetch: takes the next symbols of the queue, one call of the download gate each, never above the allowance; dry run unless --run. It is a program: fetching costs no AI tokens.

Providers and limits (LIMITS below): Tiingo's free plan, read on 2026-11-27 (SOURCES.md, S022); Alpha Vantage's free key, 25 requests a day (S020, S038).
Alpha Vantage takes its key only inside the address. The student permitted that for one trial (entry 64: "For this case") and, on 2026-11-27 at 16:27, for this collection (entry 399: "I permit you to use all available information sources, even the API key that has to be put in a URL."). The tool never opens the key file: the download gate puts the key into the address (its option --key-in-address-file).
Alpha Vantage gets only what Tiingo cannot take this month, and only symbols whose own row of the key says "current" (see symbols_for_second_provider).

Whose prices a file holds (rule written on 2026-11-27 in the evening, at the student's order of 18:05; decision record, entry 403 and the AI's entry after it). Both providers answer a symbol with the prices of its newest holder only. So a symbol counts for a company only where the dates fit the company's rows of the key for that symbol (holds_the_company):
  before a request, the span of the symbol in the provider's list is compared with the company's trading dates in the key; a symbol that the list holds only for other dates is not asked for, for that company;
  after a request, the dates of the file are compared in the same way; a file with other dates, or without a row of prices, is not the company's, and the symbol is not asked for again.
  `symbols without prices of their company.tsv` lists every such pair of company and symbol with the reason: it is the flag for prices that the two providers do not give.

Across the end of a month (added on 2026-11-30, after the student's decision that the loop goes on in December; decision record, entry 409). The tool does not know by which clock a provider counts its calendar month.
  So the month's symbols are counted on each clock of PROVIDER_CLOCKS (UTC, U.S. Eastern, U.S. Pacific) and the largest count binds: a loop that runs across the end of a month waits until the new month has begun on all of them.
  An answer that the gate accepted is judged by its content at both providers: a note on a limit is logged as "limit", is no price file, leaves the symbol wanted, and makes the loop leave that provider alone for REST_SECONDS.

The switch of the price collection (added 2026-12-02 by the AI, Claude Opus 5.5, at the student's answer of 16:08:13, "Yes, add the guard"; decision record, entry 525).
  The commands collect and fetch --run send no request while `Price collection settings.tsv` (in the variant folder) does not say state open, whether this tool is run by hand or by
  `General tools/run_pipeline.py`. The file is read by `General tools/price_collection_switch.py`, by the same rules as in `General tools/run_pipeline.py`; an absent or invalid file
  counts as closed. Both commands refuse at their start (exit code 2), and the file is read again before every request and during every wait, so a loop that is running stops
  sending requests once the file no longer says open. The commands weights, queue, plan and fetch without --run send no request and are not affected.

Commands (tables go to `Processed data/Price collection/`; a table is replaced only with --overwrite):
  weights   writes `feature weights.tsv`
  queue     writes `price queue.tsv`, `queue - what a stretch from the start holds.tsv` (this queue against a keyed random order) and `symbols without prices of their company.tsv`
  plan      prints the allowance now and the calendar of the queue under the limits
  fetch     --max-requests N [--run] [--provider NAME]; prints what it would fetch; with --run it fetches within the allowance and writes `fetch log.tsv`
  fetch and collect take --queue-file PATH (another queue in the same form: the queue of the keyed draw of `General tools/price_draw.py`, whose order is fixed) and --second-provider-takes-next (added 2026-11-30; decision record, entries 431 and 433)
  collect   --hours H; the paced loop: batch after batch at each provider as its limits allow, the weights measured and the queue ordered anew after every 100 new price files; it ends when nothing is left inside the month's limits, when the next batch would start after the hours given, or at a file named STOP in the tables' folder
Bounds: every input is a table of at most a few megabytes read row by row, except the profit table (about 10 MB, read row by row); a price file is at most MAX_PRICE_BYTES. Output: labels and data only.
"""
from __future__ import annotations

import argparse
import calendar
import csv
import hashlib
import heapq
import importlib.util
import math
import re
import subprocess
import sys
import time
import urllib.parse
from collections import Counter, defaultdict
from pathlib import Path

try:
    import fcntl
except ImportError:  # not a POSIX system: the loop then runs without its guard against a second loop
    fcntl = None

PROJECT = Path(__file__).resolve().parent.parent
OUT = PROJECT / "Processed data" / "Price collection"
DOWNLOADS = PROJECT / "Data downloads"
COVERAGE = PROJECT / "Processed data" / "Collection coverage" / "companies.tsv"
COMPANIES = PROJECT / "Ad hoc" / "2026-11-27 Philippines, missing economy data, progress and cost" / "companies - home economy and completeness.tsv"
SIZES_CONVERTED = PROJECT / "Ad hoc" / "2026-11-27 Philippines, missing economy data, progress and cost" / "sizes in U.S. dollars of companies that report in another currency.tsv"
SCOPE_PROGRAM = PROJECT / "Ad hoc" / "2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)" / "scope_of_collection.py"
KEY_TABLE = PROJECT / "Processed data" / "Ticker to company key" / "key.tsv"
PROFIT_TABLE = PROJECT / "Processed data" / "Company profit" / "profit by company and year.tsv"
LEFT_OUT = PROJECT / "Companies left out of the collection.tsv"   # the list of stage 6b; the loop sends no request for a company that stands in it
SETTINGS_FOLDER = PROJECT   # the folder of `Price collection settings.tsv`, the switch of the price collection; another folder only in tests (added 2026-12-02, entry 525)
SWITCH_MODULE = "price_collection_switch"   # `General tools/price_collection_switch.py`, which reads that file by the same rules as `General tools/run_pipeline.py`
PROVIDER_LIST = DOWNLOADS / "Tiingo" / "supported_tickers.zip (unpacked)" / "supported_tickers.csv"
TIINGO_HEADER_FILE = PROJECT / "Keys (never commit)" / "tiingo auth header.txt"
ALPHA_VANTAGE_KEY_FILE = PROJECT / "Keys (never commit)" / "alpha vantage key.txt"  # never opened by this tool: the download gate reads it for the request alone
ALPHA_VANTAGE_HEADER = "timestamp,open,high,low,close,adjusted close,volume,dividend amount"
CURRENT_COLUMN = "symbols_to_fetch_that_are_current_in_the_key"  # column of the queue: the only symbols the second provider is asked for
UNSERVED_TABLE = "symbols without prices of their company.tsv"
UNSERVED_COLUMNS = ["company_number", "side", "home_economy", "listing", "symbol", "reason", "trading_dates_in_the_key", "dates_in_the_providers_list", "file_on_disk", "dates_in_the_file", "state_of_the_company"]
FEATURES =("home_economy", "industry_division", "size", "kind", "listing")
SIZE_BUCKETS = (("below 10 million", 0.0, 1e7), ("10 to 100 million", 1e7, 1e8), ("100 million to 1 billion", 1e8, 1e9), ("1 to 10 billion", 1e9, 1e10), ("10 billion or more", 1e10, float("inf")))
FIRST_YEAR, LAST_YEAR = 2010, 2025
MIN_PERIODS = 3  # a company's outcome needs this many fiscal years (O1), pairs of years (O2) or year ends (O3)
MIN_COMPANIES_FOR_PRICE_OUTCOME = 200
MAX_ROWS = 2_000_000
MAX_PRICE_BYTES = 5_000_000
PAUSE_SECONDS = 3.0
HASH_KEY = "price queue of the investment-models variant, 2026-11-27"
# name: (different symbols a calendar month, requests an hour, requests a day); None = the provider states no such limit
LIMITS = {"Tiingo": (500, 50, 1000), "Alpha Vantage": (None, None, 25)}
BUDGETS = (100, 250, 493, 500, 1000, 1250, 2500, 5000)
# The clocks, in hours from UTC, by which a provider may count its calendar month: UTC, U.S. Eastern standard time, U.S. Pacific standard time.
# The tool does not know which of them a provider uses, so it keeps a monthly limit on each: around the end of a month it waits until the new month has begun on all of them.
PROVIDER_CLOCKS = (0, -5, -8)
REST_SECONDS = 6 * 3600.0  # after an answer that says an allowance is used up, the loop does not ask that provider again for this long
LIMIT_ANSWER = "the provider answered that its allowance is used up"


def table(path: Path, delimiter: str = "\t"):
    with open(path, encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle, delimiter=delimiter)):
            if number > MAX_ROWS:
                raise ValueError(f"{path.name} has more rows than MAX_ROWS")
            yield row


def write_table(path: Path, rows: list[dict], overwrite: bool, columns: list[str] | None = None) -> None:
    """Writes a table; its columns are those of the first row, or `columns` (needed for a table that may have no row)."""
    if path.exists() and not overwrite:
        raise SystemExit(f"refused | the table exists; pass --overwrite to replace it | {path.name}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w" if overwrite else "x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns or list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"table | {path.name} | rows {len(rows)}")


def keyed_fraction(text: str) -> float:
    """A number in [0, 1) that depends only on the text and on HASH_KEY; for ties and for the random order of the comparison."""
    return int(hashlib.sha256(f"{HASH_KEY}|{text}".encode("utf-8")).hexdigest()[:12], 16) / 16 ** 12


def variance_components(groups: dict[str, list[float]]) -> tuple[float, float]:
    """Return (variance between the groups T2, variance within the groups V) by the one-way analysis of variance (method of moments). Pure.

    T2 = max(0, (MSB - MSW) / n0) with n0 = (N - sum(n_g^2) / N) / (L - 1); V = MSW. With fewer than two groups, or no group of two or more, T2 is 0 and V the variance of all values."""
    values = [value for members in groups.values() for value in members]
    count, levels = len(values), len(groups)
    if count < 2:
        return 0.0, 0.0
    grand = sum(values) / count
    if levels < 2 or count - levels < 1:
        return 0.0, sum((value - grand) ** 2 for value in values) / (count - 1)
    means = {name: sum(members) / len(members) for name, members in groups.items()}
    between = sum(len(members) * (means[name] - grand) ** 2 for name, members in groups.items()) / (levels - 1)
    within = sum((value - means[name]) ** 2 for name, members in groups.items() for value in members) / (count - levels)
    n0 = (count - sum(len(members) ** 2 for members in groups.values()) / count) / (levels - 1)
    return max(0.0, (between - within) / n0), within


def share_between(groups: dict[str, list[float]]) -> float:
    """T2 / (T2 + V): the part of the outcome's variance that lies between the groups. Pure."""
    between, within = variance_components(groups)
    return between / (between + within) if between + within > 0 else 0.0


def effective_count(periods: int, rho: float) -> float:
    """How many independent observations a company with this many correlated periods is worth: m / (1 + (m - 1) * rho); 0 for no period. Pure."""
    return periods / (1 + (periods - 1) * rho) if periods > 0 else 0.0


def half_point(weight: float) -> float:
    """h = (1 - w) / w: the effective number of companies at which a level has given half of what it can tell. Pure."""
    return (1 - weight) / weight


def gain(levels: tuple, count: float, filled: dict, weights: dict[str, float]) -> float:
    """The growth of F when a company with these levels and this effective count joins a set whose levels are filled as given. Pure.

    levels: one level per feature, in the order of `weights`. filled: {(feature, level): effective number so far}."""
    total = 0.0
    for (feature, weight), level in zip(weights.items(), levels):
        if weight <= 0:
            continue
        half, now = half_point(weight), filled.get((feature, level), 0.0)
        total += weight * ((now + count) / (now + count + half) - now / (now + half))
    return total


def greedy_order(units: list[dict], weights: dict[str, float], already: list[dict] | None = None) -> list[tuple[dict, float]]:
    """Order the units by the largest gain of F per unit of cost, each time given everything taken before. Returns [(unit, gain per cost at the moment it was taken)].

    A unit needs "id", "levels" (tuple in the order of `weights`), "count" (effective number, may be 0) and "cost" (1 or more). `already` are units that count as taken before the first choice.
    Lazy evaluation: gains only fall as the set grows, so a stale gain is an upper bound; the top of the heap is taken once its fresh gain still leads. Ties go by the keyed fraction of the id."""
    filled: dict = defaultdict(float)

    def take(unit: dict) -> None:
        for feature, level in zip(weights, unit["levels"]):
            filled[(feature, level)] += unit["count"]

    for unit in already or []:
        take(unit)
    heap = [(-gain(unit["levels"], unit["count"], filled, weights) / unit["cost"], keyed_fraction(unit["id"]), index, 0) for index, unit in enumerate(units)]
    heapq.heapify(heap)
    order, taken = [], 0
    while heap:
        negative, tie, index, seen = heapq.heappop(heap)
        if seen == taken:
            order.append((units[index], -negative))
            take(units[index])
            taken += 1
            continue
        fresh = gain(units[index]["levels"], units[index]["count"], filled, weights) / units[index]["cost"]
        heapq.heappush(heap, (-fresh, tie, index, taken))
    return order


def objective(units: list[dict], weights: dict[str, float]) -> float:
    """F of a set of units. Pure."""
    filled: dict = defaultdict(float)
    for unit in units:
        for feature, level in zip(weights, unit["levels"]):
            filled[(feature, level)] += unit["count"]
    return sum(weights[feature] * value / (value + half_point(weights[feature])) for (feature, _level), value in filled.items() if weights[feature] > 0)


def month_label(moment: float, offset_hours: float) -> str:
    """The calendar month (text of the form 2026-11) of a moment on a clock that is `offset_hours` from UTC. Pure."""
    return time.strftime("%Y-%m", time.gmtime(moment + offset_hours * 3600))


def next_month_start(moment: float, offset_hours: float) -> float:
    """The moment (seconds since 1970) at which the next calendar month begins on a clock that is `offset_hours` from UTC. Pure."""
    shifted = time.gmtime(moment + offset_hours * 3600)
    year, month = (shifted.tm_year + 1, 1) if shifted.tm_mon == 12 else (shifted.tm_year, shifted.tm_mon + 1)
    return calendar.timegm((year, month, 1, 0, 0, 0, 0, 0, 0)) - offset_hours * 3600


def symbols_by_clock(now: float, requests: list[tuple[float, str, bool]]) -> dict[float, int]:
    """{clock: the number of different symbols asked for in the calendar month in which `now` lies on that clock}, for every clock of PROVIDER_CLOCKS. Pure."""
    return {offset: len({symbol for moment, symbol, _answered in requests if month_label(moment, offset) == month_label(now, offset)}) for offset in PROVIDER_CLOCKS}


def allowance(now: float, requests: list[tuple[float, str, bool]], limits: tuple) -> dict[str, float]:
    """What a provider's limits still allow at the moment `now` (seconds since 1970). Pure.

    requests: (moment, symbol, the provider answered with prices) of this provider. limits: (different symbols a calendar month, requests an hour, requests a day), None where no such limit is stated.
    A symbol counts toward the month if any request for it was made in the calendar month of `now`, answered or not: the stricter reading.
    The month is counted on every clock of PROVIDER_CLOCKS and the largest count is taken, because the tool does not know by which clock the provider counts. Until 2026-11-30 the month was that of the computer's own clock,
    which on a computer east of the provider begins hours before the provider's month: a loop running across the end of a month would then have asked for symbols that the provider still counts toward the old month."""
    symbols_this_month = max(symbols_by_clock(now, requests).values())
    last_hour = sum(1 for moment, _symbol, _answered in requests if now - moment < 3600)
    last_day = sum(1 for moment, _symbol, _answered in requests if now - moment < 86400)
    left = {"new symbols this month": math.inf if limits[0] is None else limits[0] - symbols_this_month, "requests this hour": math.inf if limits[1] is None else limits[1] - last_hour,
            "requests today": math.inf if limits[2] is None else limits[2] - last_day}
    left["requests now"] = max(0, min(left.values()))
    return left


def months_for(symbols: int, a_month: float) -> int:
    return math.ceil(symbols / a_month) if symbols > 0 else 0


def month_end_prices(path: Path) -> list[tuple[str, float]]:
    """(date, adjusted price) of every row of a price file of either provider: Tiingo names the columns date and adjClose, Alpha Vantage timestamp and adjusted close. Rows without a number are left out."""
    if path.stat().st_size > MAX_PRICE_BYTES:
        raise ValueError(f"{path.name} is larger than MAX_PRICE_BYTES")
    found = []
    for row in table(path, ","):
        try:
            found.append(((row.get("date") or row["timestamp"])[:10], float(row.get("adjClose") or row["adjusted close"])))
        except (KeyError, ValueError, TypeError):
            continue
    return found


def spans_overlap(first_a: str, last_a: str, first_b: str, last_b: str) -> bool:
    """Whether two spans of dates (text of the form 2018-06-08) share a day; an empty date sets no bound on its side. Pure."""
    return (not first_a or not last_b or first_a <= last_b) and (not first_b or not last_a or first_b <= last_a)


def holds_the_company(span: tuple[str, str] | None, key_spans: list[tuple[str, str]]) -> bool:
    """Whether a span of dates (of a price file on disk, or of a symbol in the provider's list) can be that of a company under a symbol: it shares a day with one of the company's rows of the key for that symbol. Pure.
    A row of the key without trading dates (a current symbol of the SEC's list) sets no bound, so every span fits it; no span (a file without a row of prices) fits nothing.
    Why this test: both providers answer a symbol with the prices of its newest holder only (seen on 2026-11-27: Tiingo's file for MON holds 2021 to 2022, and Monsanto traded until 2018; its file for DOLE holds Dole plc from 2021 on and nothing of Dole Food Company, which traded until 2013; Alpha Vantage's file for LTMAY begins on the day after the key's last trading date)."""
    return span is not None and any(spans_overlap(span[0], span[1], first, last) for first, last in key_spans)


def file_span(path: Path) -> tuple[str, str] | None:
    """(first date, last date) of the rows of prices of a price file of either provider; None for a file without such a row."""
    dates = [date for date, _value in month_end_prices(path) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", date)]
    return (min(dates), max(dates)) if dates else None


def answer_kind(first_text: str) -> str:
    """What an answer of Alpha Vantage is, judged by its first characters: 'prices', 'limit' (a note that the allowance is used up or that the request needs a paid plan), 'no such symbol' or 'other'. Pure.
    The provider answers a request it does not serve with a short note in another form instead of an error code, so the file's content has to be looked at."""
    text = first_text.lstrip().lower()
    if text.startswith(ALPHA_VANTAGE_HEADER):
        return "prices"
    if '"error message"' in text:
        return "no such symbol"
    if '"note"' in text or '"information"' in text:
        return "limit"
    return "other"


def price_outcome(path: Path) -> float | None:
    """O3 of one company from a file of month-end prices (columns date and adjClose): the share of calendar years FIRST_YEAR+1 to LAST_YEAR whose last adjusted price is above that of the year before. None with fewer than MIN_PERIODS such years."""
    last_of_year: dict[int, tuple[str, float]] = {}
    for date, value in month_end_prices(path):
        if not date[:4].isdigit():
            continue
        year = int(date[:4])
        if value > 0 and (year not in last_of_year or date > last_of_year[year][0]):
            last_of_year[year] = (date, value)
    rises = [last_of_year[year][1] > last_of_year[year - 1][1] for year in range(FIRST_YEAR + 1, LAST_YEAR + 1) if year in last_of_year and year - 1 in last_of_year]
    return sum(rises) / len(rises) if len(rises) >= MIN_PERIODS else None


def size_bucket(dollars: str) -> str:
    try:
        value = float(dollars)
    except (TypeError, ValueError):
        return "not on file"
    return next((name for name, low, high in SIZE_BUCKETS if low <= value < high), "not on file")


def tiingo_answer_kind(first_text: str) -> str:
    """What an answer of Tiingo is, judged by its first characters: 'prices' (a table whose first column is the date), 'empty' (the two characters [], its answer for a symbol that it lists without prices),
    'limit' (a text that names a limit or an allocation) or 'other'. Pure.
    No answer of the last two kinds had been seen when this was written (2026-11-30). The test is a guard for the day on which the provider counts its month or its hour otherwise than this tool does: a note on a limit must never be kept as a price file."""
    text = first_text.lstrip().lower()
    if text.startswith("date,"):
        return "prices"
    if text.strip() == "[]":
        return "empty"
    if "limit" in text or "allocation" in text or "too many" in text:
        return "limit"
    return "other"


def is_price_file(path: Path, provider: str) -> bool:
    """Whether a file of a provider's folder counts as that provider's answer for its symbol, so that the symbol is not asked for again there.
    Alpha Vantage: only if its first line is the header of its price table (see answer_kind). Tiingo: a price table, or its empty answer (see tiingo_answer_kind); a note on a limit or any other text does not count."""
    with open(path, encoding="utf-8", errors="replace") as handle:
        first = handle.read(400)
    return answer_kind(first) == "prices" if provider == "Alpha Vantage" else tiingo_answer_kind(first) in ("prices", "empty")


def holds_a_row(path: Path) -> bool:
    """Whether a price file has a line after its first one, judged by its first 2,000 characters. Tiingo answers a symbol it lists but has no prices for with the two characters [] (seen on 2026-11-27 for LFC and FNGR)."""
    with open(path, encoding="utf-8", errors="replace") as handle:
        return len([line for line in handle.read(2000).split("\n") if line.strip()]) >= 2


def files_on_disk(provider: str | None = None) -> dict[str, Path]:
    """{symbol: the newest price file of that symbol} for a provider's folder; without a provider, for both: a file of Tiingo before one of Alpha Vantage, unless Tiingo's file holds no row of prices."""
    if provider is None:
        second, first = files_on_disk("Alpha Vantage"), files_on_disk("Tiingo")
        return {**second, **{symbol: path for symbol, path in first.items() if symbol not in second or file_span(path) is not None}}
    found: dict[str, Path] = {}
    for path in sorted((DOWNLOADS / provider).glob("monthly prices *.csv"), key=lambda item: item.stat().st_mtime):
        match = re.match(r"monthly prices (\S+) ", path.name)
        if match and is_price_file(path, provider):
            found[match.group(1).upper()] = path
    return found


def covered_companies() -> list[dict]:
    """One dictionary per covered company: its side, its levels of FEATURES, its fiscal years with profit and a listed price, and its symbols in the key, with
    `at_provider`: its symbols whose span in the provider's list fits its trading dates in the key (holds_the_company); `other_holder_at_provider`: its symbols that the provider's list holds only for other dates;
    `current_symbols`: its symbols with a row of the key that says "current"; `key_spans`: {symbol: [(first trading date, last trading date) of each of its rows of the key]}; `provider_spans`: {symbol: its span in the provider's list}."""
    spec = importlib.util.spec_from_file_location("scope_of_collection_for_price_collection", SCOPE_PROGRAM)
    scope = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = scope
    spec.loader.exec_module(scope)
    listed = scope.tiingo_spans(PROVIDER_LIST)
    covered = {row["company_number"] for row in table(COVERAGE) if row["covered"] == "yes"}
    converted = {row["company_number"]: row["largest_total_assets_usd"] for row in table(SIZES_CONVERTED)}
    symbols, key_spans, current = defaultdict(set), defaultdict(list), set()
    for row in table(KEY_TABLE):
        symbol = row["symbol"].upper()
        symbols[row["company_number"]].add(symbol)
        key_spans[(row["company_number"], symbol)].append(((row.get("first_trading_date") or "").strip(), (row.get("last_trading_date") or "").strip()))
        if row.get("state") == "current":
            current.add((row["company_number"], symbol))
    rows = []
    for row in table(COMPANIES):
        number = row["company_number"]
        if number not in covered:
            continue
        size = row["largest_total_assets"] if row["largest_total_assets"] != "not on file" else size_bucket(converted.get(number, ""))
        own = sorted(symbols.get(number, ()))
        in_list = [symbol for symbol in own if symbol in listed]
        served = [symbol for symbol in in_list if holds_the_company(listed[symbol], key_spans[(number, symbol)])]
        rows.append({"id": number, "side": row["side"], "home_economy": row["home_economy"], "industry_division": row["industry_division"], "size": size, "kind": row["kind"] or "no code", "listing": row["listing"],
                     "periods": int(row["years_with_profit_and_price"] or 0), "symbols": own, "at_provider": served, "other_holder_at_provider": [symbol for symbol in in_list if symbol not in served],
                     "current_symbols": [symbol for symbol in own if (number, symbol) in current], "key_spans": {symbol: key_spans[(number, symbol)] for symbol in own}, "provider_spans": {symbol: listed[symbol] for symbol in in_list}})
    return rows


def profit_outcomes(training: set[str]) -> tuple[dict[str, float], dict[str, float], dict[str, list[float]]]:
    """From the profit table, for the companies given: ({company: O1}, {company: O2}, {company: [1.0 or 0.0 per fiscal year, profit above zero]}).

    Changed on 2026-11-30 at the student's order of 21:42 (decision record, entry 461: "List profits under the year they were accrued"). Every fiscal year of the profit table counts, each under the period in which it
    was accrued: a fiscal year is inside the window if its year of accrual (the table's column: the calendar year in which most of its days lie) is FIRST_YEAR to LAST_YEAR. A pair for O2 is a fiscal year and its fiscal
    year before (the table's column: the listed period that ends at most seven days from the day before this one begins), both inside the window and both in one currency.
    Until then a profit was filed under the calendar year of its fiscal year end: of two fiscal years that end in one calendar year only the later was kept, two fiscal years were paired if their calendar years followed
    each other, whatever lay between them, and the currency was not looked at (`Ad hoc/2026-11-30 Partial run and data quality check/answer on whether code changes are necessary (written by the AI, 2026-11-30).md`).
    No period is merged or left out here: two periods of one company that overlap are two fiscal years, as the table lists them."""
    by_company: dict[str, dict[str, tuple[float, str, str]]] = defaultdict(dict)   # company -> fiscal year end -> (profit, currency, fiscal year before)
    for row in table(PROFIT_TABLE):
        if row["company_number"] in training and FIRST_YEAR <= int(row["year_of_accrual"]) <= LAST_YEAR:
            by_company[row["company_number"]][row["fiscal_year_end"]] = (float(row["profit"]), row["unit"], row["fiscal_year_before"])
    positive, rose, yearly = {}, {}, {}
    for number, profits in by_company.items():
        yearly[number] = [1.0 if value > 0 else 0.0 for value, _unit, _before in profits.values()]
        if len(profits) >= MIN_PERIODS:
            positive[number] = sum(yearly[number]) / len(profits)
        pairs = [value > profits[before][0] for value, unit, before in profits.values() if before in profits and profits[before][1] == unit]
        if len(pairs) >= MIN_PERIODS:
            rose[number] = sum(pairs) / len(pairs)
    return positive, rose, yearly


def measured_weights(companies: list[dict], prices: dict[str, Path] | None = None, file_spans: dict[str, tuple[str, str] | None] | None = None) -> tuple[list[dict], dict[str, float], float]:
    """Return (rows of the weights table, {feature: weight}, rho) measured on the training side. `prices` and `file_spans`: the price files on disk and their dates, read here if they are not given.
    O3 of a company comes only from a file whose dates fit the company's rows of the key (holds_the_company): a file of another holder of the symbol says nothing about this company."""
    training = {company["id"]: company for company in companies if company["side"] == "training"}
    positive, rose, yearly = profit_outcomes(set(training))
    outcomes = {"O1 share of fiscal years with a profit above zero": positive, "O2 share of pairs of fiscal years in which profit rose": rose}
    prices = files_on_disk() if prices is None else prices
    file_spans = {symbol: file_span(path) for symbol, path in prices.items()} if file_spans is None else file_spans
    price = {}
    for number, company in training.items():
        value = next((result for symbol in company["at_provider"] + company.get("other_holder_at_provider", []) if symbol in prices and holds_the_company(file_spans.get(symbol), company.get("key_spans", {}).get(symbol, [("", "")]))
                      and (result := price_outcome(prices[symbol])) is not None), None)
        if value is not None:
            price[number] = value
    if len(price) >= MIN_COMPANIES_FOR_PRICE_OUTCOME:
        outcomes["O3 share of calendar years in which the adjusted price rose"] = price
    rho = share_between({number: values for number, values in yearly.items() if len(values) >= 2})
    rows, weights = [], {}
    for feature in FEATURES:
        shares = []
        for name, outcome in outcomes.items():
            groups = defaultdict(list)
            for number, value in outcome.items():
                groups[training[number][feature]].append(value)
            between, within = variance_components(groups)
            share = between / (between + within) if between + within > 0 else 0.0
            shares.append(share)
            rows.append({"feature": feature, "outcome": name, "training_companies": len(outcome), "levels": len(groups), "variance_between_levels": f"{between:.6f}", "variance_within_levels": f"{within:.6f}", "share_between_levels": f"{share:.4f}"})
        weights[feature] = sum(shares) / len(shares)
        rows.append({"feature": feature, "outcome": "weight used by the queue: mean of the shares", "training_companies": "", "levels": "", "variance_between_levels": "", "variance_within_levels": "",
                     "share_between_levels": f"{weights[feature]:.4f}"})
    rows.append({"feature": "(a company's years)", "outcome": "rho: correlation between the fiscal years of one company, profit above zero", "training_companies": sum(1 for values in yearly.values() if len(values) >= 2), "levels": "",
                 "variance_between_levels": "", "variance_within_levels": "", "share_between_levels": f"{rho:.4f}"})
    rows.append({"feature": "(price outcome)", "outcome": f"training companies with O3 on disk; it joins the weights from {MIN_COMPANIES_FOR_PRICE_OUTCOME}", "training_companies": len(price), "levels": "", "variance_between_levels": "",
                 "variance_within_levels": "", "share_between_levels": ""})
    return rows, weights, rho


def command_weights(arguments: argparse.Namespace) -> int:
    rows, weights, rho = measured_weights(covered_companies())
    for row in rows:
        print("weights | " + " | ".join(f"{key} {value}" for key, value in row.items() if value != ""))
    print("weights used | " + " | ".join(f"{feature} {weight:.4f} (half point {half_point(weight):.1f})" if weight > 0 else f"{feature} 0" for feature, weight in weights.items()) + f" | rho {rho:.4f}")
    write_table(OUT / "feature weights.tsv", rows, arguments.overwrite)
    return 0


def units_of(companies: list[dict], rho: float, file_spans: dict[str, tuple[str, str] | None], no_answer: frozenset | set = frozenset()) -> tuple[list[dict], list[dict], list[dict], list[dict]]:
    """Split the companies with a symbol into four lists, each company as a unit for `greedy_order`: (prices on disk, to fetch at the provider, with a symbol only outside the provider's list, without prices of their own at the providers). Pure.
    `file_spans`: {symbol: (first date, last date) of its price file on disk, or None for a file without a row of prices}.
    A symbol counts for a company only where the dates fit the company's rows of the key (holds_the_company). `held`: its symbols in the provider's list that are on disk with a file whose dates fit.
    `missing`: the company's symbols of `at_provider` that are not on disk, and those whose file holds no row of prices if the symbol is current in the key and not in `no_answer` (the symbols the second provider did not serve): the first provider is not asked again for a symbol on disk, but the second provider takes current symbols, so such a symbol is still open there.
    A company is to fetch while a symbol is missing. It has prices on disk when none is missing and one is held. It is without prices of its own when it has a symbol in the provider's list and none is missing or held:
    the list holds its symbols only for other dates, or the files on disk hold other dates or no row of prices. Until 2026-11-27 a symbol on disk counted for every company that has it in the key, whoever's prices the file held."""
    done, todo, elsewhere, unserved = [], [], [], []
    for company in companies:
        if not company["symbols"]:
            continue
        key_spans, other_holder = company.get("key_spans", {}), company.get("other_holder_at_provider", [])
        missing = [symbol for symbol in company["at_provider"] if symbol not in file_spans or (file_spans[symbol] is None and symbol in company.get("current_symbols", []) and symbol not in no_answer)]
        held =[symbol for symbol in company["at_provider"] + other_holder if symbol in file_spans and holds_the_company(file_spans[symbol], key_spans.get(symbol, [("", "")]))]
        unit = {**company, "levels": tuple(company[feature] for feature in FEATURES), "count": effective_count(company["periods"], rho), "missing": missing, "held": held, "cost": max(1, len(missing))}
        if missing:
            todo.append(unit)
        elif held:
            done.append(unit)
        elif company["at_provider"] or other_holder:
            unserved.append(unit)
        else:
            elsewhere.append(unit)
    return done, todo, elsewhere, unserved


def unserved_rows(units: list[tuple[dict, str]], files: dict[str, Path], file_spans: dict[str, tuple[str, str] | None]) -> list[dict]:
    """One row (columns UNSERVED_COLUMNS) for every pair of company and symbol in the provider's list that gives no prices of that company, with the reason. `units`: (unit of units_of, where the company stands). Pure."""
    rows = []
    for unit, state in units:
        for symbol in sorted(set(unit["at_provider"]) | set(unit.get("other_holder_at_provider", []))):
            if symbol in unit["held"] or symbol in unit["missing"]:
                continue
            if symbol not in file_spans:
                reason = "not asked for: the provider's list holds the symbol only for dates outside the company's trading dates in the key"
            elif file_spans[symbol] is None:
                reason = "the file on disk holds no row of prices"
            else:
                reason = "the file on disk holds other dates than the company's trading dates in the key"
            rows.append({"company_number": unit["id"], "side": unit["side"], "home_economy": unit["home_economy"], "listing": unit["listing"], "symbol": symbol, "reason": reason,
                         "trading_dates_in_the_key": "; ".join(f"{first or 'no date'} to {last or 'no date'}" for first, last in unit.get("key_spans", {}).get(symbol, [])),
                         "dates_in_the_providers_list": " to ".join(unit.get("provider_spans", {}).get(symbol, ())),
                         "file_on_disk": f"{files[symbol].parent.name}/{files[symbol].name}" if symbol in files else "", "dates_in_the_file": " to ".join(file_spans[symbol]) if file_spans.get(symbol) else "", "state_of_the_company": state})
    return rows


def stretch_rows(name: str, order: list[dict], weights: dict[str, float], whole: float) -> list[dict]:
    """What the first symbols of an order hold, for each budget of BUDGETS and for the whole order."""
    rows, spent, taken, at = [], set(), [], 0
    for budget in list(BUDGETS) + [len({symbol for unit in order for symbol in unit["missing"]})]:
        while at < len(order) and len(spent | set(order[at]["missing"])) <= budget:
            spent |= set(order[at]["missing"])
            taken.append(order[at])
            at += 1
        used = len(spent)
        economies = Counter(unit["home_economy"] for unit in taken)
        rows.append({"order": name, "symbols_allowed": budget, "symbols_used": used, "companies": len(taken), "home_economies": len(economies), "home_economies_with_5_or_more": sum(1 for count in economies.values() if count >= 5),
                     "outside_the_united_states": sum(1 for unit in taken if unit["home_economy"] != "US"), "industry_divisions": len({unit["industry_division"] for unit in taken}), "sizes": len({unit["size"] for unit in taken}),
                     "kinds": len({unit["kind"] for unit in taken}), "ended_listings": sum(1 for unit in taken if unit["listing"] == "ended stock only"), "test_side": sum(1 for unit in taken if unit["side"] == "test"),
                     "percent_of_F_of_the_whole_order": f"{objective(taken, weights) / whole * 100:.1f}" if whole > 0 else ""})
    return rows


def command_queue(arguments: argparse.Namespace) -> int:
    companies = covered_companies()
    files = files_on_disk()
    file_spans = {symbol: file_span(path) for symbol, path in files.items()}
    weight_rows, weights, rho = measured_weights(companies, files, file_spans)
    done, todo, elsewhere, unserved = units_of(companies, rho, file_spans, symbols_given_up("Alpha Vantage"))
    ordered = greedy_order(todo, weights, already=done)
    whole = objective(done + todo, weights)
    rows, listed_before, taken, done_ids = [], set(), list(done), {unit["id"] for unit in done}
    for rank, (unit, gain_per_symbol) in enumerate([(unit, 0.0) for unit in sorted(done, key=lambda item: int(item["id"]))] + ordered, start=1):
        fetched = unit["id"] in done_ids
        if not fetched:
            listed_before.update(unit["missing"])
            taken.append(unit)
        rows.append({"rank": rank, "company_number": unit["id"], "state": "prices on disk" if fetched else "to fetch", "side": unit["side"], **{feature: unit[feature] for feature in FEATURES},
                     "fiscal_years_with_profit_and_a_listed_price": unit["periods"], "effective_count": f"{unit['count']:.3f}", "symbols_to_fetch": ", ".join(unit["missing"]), "symbols_to_fetch_so_far": len(listed_before),
                     CURRENT_COLUMN: ", ".join(symbol for symbol in unit["missing"] if symbol in unit.get("current_symbols", [])),
                     "gain_of_F_per_symbol_when_taken": f"{gain_per_symbol:.6f}", "percent_of_F_so_far": f"{objective(taken, weights) / whole * 100:.2f}" if rank % 50 == 0 or rank == len(done) + len(ordered) else ""})
    write_table(OUT / "feature weights.tsv", weight_rows, True) if arguments.overwrite or not (OUT / "feature weights.tsv").exists() else None
    write_table(OUT / "price queue.tsv", rows, arguments.overwrite)
    flagged = unserved_rows([(unit, "prices on disk under another symbol") for unit in done] + [(unit, "to fetch under another symbol") for unit in todo] + [(unit, "no prices of its own from the two providers") for unit in unserved], files, file_spans)
    write_table(OUT / UNSERVED_TABLE, flagged, arguments.overwrite, UNSERVED_COLUMNS)
    print(f"symbols without prices of their company | pairs of company and symbol {len(flagged)} | " + " | ".join(f"{reason} {count}" for reason, count in sorted(Counter(row['reason'] for row in flagged).items()))
          + f" | companies with a symbol in the provider's list and no prices of their own from the two providers {len(unserved)}")
    this_order = [unit for unit, _gain in ordered]
    random_order = sorted(todo, key=lambda unit: keyed_fraction("random order|" + unit["id"]))
    whole_todo = objective(todo, weights)
    stretches = stretch_rows("this queue", this_order, weights, whole_todo) + stretch_rows("a keyed random order of the same companies", random_order, weights, whole_todo)
    write_table(OUT / "queue - what a stretch from the start holds.tsv", stretches, arguments.overwrite)
    print(f"queue | covered companies {len(companies)} | with a symbol in the key {sum(1 for company in companies if company['symbols'])} | prices on disk {len(done)} | to fetch at the provider {len(todo)} | symbols to fetch, each counted once {len(listed_before)} | counted once for each company that has it {sum(unit['cost'] for unit in todo)}"
          f" | with a symbol only outside the provider's list {len(elsewhere)} | their symbols {sum(len(unit['symbols']) for unit in elsewhere)}")
    print("weights used | " + " | ".join(f"{feature} {weight:.4f}" for feature, weight in weights.items()) + f" | rho {rho:.4f}")
    for row in stretches:
        print("stretch | " + " | ".join(f"{key} {value}" for key, value in row.items()))
    return 0


def request_history(provider: str) -> list[tuple[float, str, bool]]:
    """(moment, symbol, answered) of every request to a provider that this tool logged, and of every price file on disk that the log does not hold (by the file's time)."""
    history, logged = [], set()
    log = OUT / "fetch log.tsv"
    if log.is_file():
        for row in table(log):
            if row["provider"] == provider:
                history.append((float(row["moment"]), row["symbol"], row["outcome"] == "accepted"))
                logged.add((row["symbol"], row["file"]))
    for symbol, path in files_on_disk(provider).items():
        if (symbol, path.name) not in logged:
            history.append((path.stat().st_mtime, symbol, True))
    return history


def command_plan(arguments: argparse.Namespace) -> int:
    now = time.time()
    for provider, limits in LIMITS.items():
        left = allowance(now, request_history(provider), limits)
        print(f"allowance | {provider} | limits (symbols a month, requests an hour, requests a day) {limits} | " + " | ".join(f"{key} {value}" for key, value in left.items()))
    queue = [row for row in table(OUT / "price queue.tsv") if row["state"] == "to fetch"]
    total = int(queue[-1]["symbols_to_fetch_so_far"]) if queue else 0
    tiingo_a_month, both_a_month = LIMITS["Tiingo"][0], LIMITS["Tiingo"][0] + LIMITS["Alpha Vantage"][2] * 365.25 / 12
    print(f"calendar | symbols to fetch {total} | Tiingo alone, {tiingo_a_month} a month: months {months_for(total, tiingo_a_month)} | with Alpha Vantage, {both_a_month:.0f} a month: months {months_for(total, both_a_month)}")
    marks = [row for row in queue if row["percent_of_F_so_far"]]
    for target in (50, 75, 90, 95, 99):
        reached = next((row for row in marks if float(row["percent_of_F_so_far"]) >= target), None)
        if reached:
            needed = int(reached["symbols_to_fetch_so_far"])
            print(f"calendar | {target} percent of F is reached within the first {needed} symbols (rank {reached['rank']}) | Tiingo alone: month {months_for(needed, tiingo_a_month)} | with Alpha Vantage: month {months_for(needed, both_a_month)}")
    return 0


def symbols_wanted(queue_rows: list[dict], on_disk: set[str], skip: frozenset | set = frozenset()) -> list[tuple[str, str, str]]:
    """(rank, company, symbol) for every symbol of the queue that is not on disk and not in `skip`, in the order of the queue, each symbol once (a symbol that two companies share is fetched for the first). Pure."""
    wanted, seen = [], set(on_disk) | set(skip)
    for row in queue_rows:
        for symbol in [part.strip() for part in row["symbols_to_fetch"].split(",") if part.strip()]:
            if symbol not in seen:
                seen.add(symbol)
                wanted.append((str(row["rank"]), row["company_number"], symbol))
    return wanted


def safe(name: str) -> str:
    return "".join(character if character.isalnum() or character in " ._()-" else "_" for character in name).strip(" .")


def symbols_for_second_provider(queue_rows: list[dict], on_disk: set[str], reserved: set[str], skip: frozenset | set = frozenset()) -> list[tuple[str, str, str]]:
    """The symbols the second provider (Alpha Vantage) takes, in the order of the queue, each once: not those on disk, in `skip` or in `reserved` (which the first provider can still take this month), and only symbols whose own row of the key says "current" for that company (the queue's column CURRENT_COLUMN). Pure.
    Why current symbols only: Alpha Vantage answers a symbol that was later given to another company with the newest holder's prices, and it has no list of the dates it holds, so the test before a request (holds_the_company) cannot be made for it.
    Until 2026-11-27 the test was the listing of the company. That let through the ended symbol of a company that also has a current one: LTMAY of LATAM Airlines (its current symbol is LTM) was asked for at 17:24, and the file begins on the day after the key's last trading date of LTMAY.
    A queue written before this column existed gives the second provider nothing."""
    wanted, seen = [], set(on_disk) | set(skip) | set(reserved)
    for row in queue_rows:
        for symbol in [part.strip() for part in (row.get(CURRENT_COLUMN) or "").split(",") if part.strip()]:
            if symbol not in seen:
                seen.add(symbol)
                wanted.append((str(row["rank"]), row["company_number"], symbol))
    return wanted


def symbols_given_up(provider: str) -> set[str]:
    """Symbols a provider did not serve by this tool's log: one answer 'no such symbol', or two failed requests, and no accepted one. They are not asked for again at that provider."""
    log, counts = OUT / "fetch log.tsv", {}
    if log.is_file():
        for row in table(log):
            if row["provider"] == provider:
                counts.setdefault(row["symbol"], []).append(row["outcome"])
    return {symbol for symbol, outcomes in counts.items() if "accepted" not in outcomes and ("no such symbol" in outcomes or outcomes.count("failed") >= 2)}


def provider_plan(provider: str, queue: list[dict], reserve_for_the_first: bool = True) -> list[tuple[str, str, str]]:
    """What a provider is to fetch next, in order: Tiingo the queue from its start, never a symbol that has a file on disk; Alpha Vantage what Tiingo cannot take this month (see symbols_for_second_provider).
    For Alpha Vantage a symbol counts as on disk only if its file holds a row: a current symbol that Tiingo answered with an empty file is still open there.
    `reserve_for_the_first` False (added 2026-11-30 for a run of a fixed length, decision record, entries 431 and 433): nothing is kept back for Tiingo, so Alpha Vantage takes the next current symbols of the queue.
    Tiingo then passes over them, because they are on disk, and the two providers together fetch one unbroken stretch of the queue from its start."""
    files = files_on_disk()
    first = symbols_wanted(queue, set(files), symbols_given_up("Tiingo"))
    if provider == "Tiingo":
        return first
    left = allowance(time.time(), request_history("Tiingo"), LIMITS["Tiingo"])["new symbols this month"] if reserve_for_the_first else 0
    reserved = {symbol for _rank, _company, symbol in first[:max(0, int(min(left, 10 ** 9)))]}
    return symbols_for_second_provider(queue, {symbol for symbol, path in files.items() if holds_a_row(path)}, reserved, symbols_given_up("Alpha Vantage"))


def seconds_until_free(now: float, moments: list[float], limit: int, wanted: int, window: float) -> float:
    """Seconds until `wanted` requests (at most `limit`, at least one) are free under a limit of `limit` requests per moving window of `window` seconds; 0.0 if they are free now. Pure."""
    need = min(limit, max(1, wanted))
    inside = sorted(moment for moment in moments if now - moment < window)
    over = len(inside) - (limit - need)  # this many of the oldest requests have to leave the window first
    return 0.0 if over <= 0 else inside[over - 1] + window - now


def seconds_until_batch(now: float, requests: list[tuple[float, str, bool]], limits: tuple, wanted: int) -> float | None:
    """Seconds until a provider's next batch may start (0.0: now). None if nothing is wanted. Pure.
    A batch is as many requests as are wanted, at most the hourly limit (or the daily one where no hourly limit is stated): the loop waits for a whole batch instead of taking single requests as they come free.
    When the month's symbols are used up, the wait lasts until a new month has begun on every clock of PROVIDER_CLOCKS on which the month is used up, and a minute more.
    (Until 2026-11-30 the function returned None in that case, and the loop ended instead of waiting for the new month.)"""
    if wanted <= 0:
        return None
    month_left = math.inf
    if limits[0] is not None:
        used = symbols_by_clock(now, requests)
        month_left = limits[0] - max(used.values())
        if month_left <= 0:
            return max(next_month_start(now, offset) for offset, count in used.items() if count >= limits[0]) - now + 60.0
    need, moments, waits = int(min(wanted, month_left)), [moment for moment, _symbol, _answered in requests], [0.0]
    if limits[1] is not None:
        waits.append(seconds_until_free(now, moments, limits[1], need, 3600.0))
    if limits[2] is not None:
        waits.append(seconds_until_free(now, moments, limits[2], need if limits[1] is None else 1, 86400.0))
    return max(waits)


def gate_call(provider: str, gate: Path, symbol: str, moment: float) -> tuple[list[str], str]:
    """The command of one request through the download gate, and the name the file gets. The key never appears here: the gate reads it from its file."""
    today = time.strftime("%Y-%m-%d", time.localtime(moment))
    if provider == "Tiingo":
        name = safe(f"monthly prices {symbol} 1990-01-01 to {today}.csv")
        if (DOWNLOADS / provider / name).exists():  # an earlier answer of today that was no price table is kept under that name: the new answer gets the time into its name, since the gate replaces no file
            name = safe(f"monthly prices {symbol} 1990-01-01 to {today} fetched {time.strftime('%H.%M.%S', time.localtime(moment))}.csv")
        address = f"https://api.tiingo.com/tiingo/daily/{urllib.parse.quote(symbol, safe='')}/prices?startDate=1990-01-01&endDate={today}&resampleFreq=monthly&format=csv"
        terms, key = "free plan: Internal Use Only (S022); account and terms accepted by the student", ["--auth-header-file", str(TIINGO_HEADER_FILE)]
        who = "AI (Claude Fable 5.2), price queue (decision record, entries 396 and 398), with the student's key as a header"
    else:
        name = safe(f"monthly prices {symbol} whole history fetched {today} {time.strftime('%H.%M.%S', time.localtime(moment))}.csv")
        address = f"https://www.alphavantage.co/query?function=TIME_SERIES_MONTHLY_ADJUSTED&symbol={urllib.parse.quote(symbol, safe='')}&datatype=csv&apikey=KEY_FROM_FILE"
        terms, key = "free key: 25 requests a day (S020, S038); account and terms accepted by the student", ["--key-in-address-file", str(ALPHA_VANTAGE_KEY_FILE)]
        who = "AI (Claude Fable 5.2), price queue (decision record, entries 396 and 398); the key is put into the address by the gate, by the student's permission of 16:27 on 2026-11-27 (entry 399)"
    return [sys.executable, "-I", "-B", str(gate), "fetch", "--url", address, "--source", provider, "--name", name, "--terms", terms, "--who", who, "--max-bytes", str(MAX_PRICE_BYTES), *key, "--skip-size-request"], name


def collection_switch():
    """`General tools/price_collection_switch.py`, loaded by its path once per process (under `python -I` this folder is not on the module path). Added 2026-12-02 (entry 525)."""
    if SWITCH_MODULE not in sys.modules:
        spec = importlib.util.spec_from_file_location(SWITCH_MODULE, Path(__file__).resolve().parent / f"{SWITCH_MODULE}.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules[SWITCH_MODULE] = module
        spec.loader.exec_module(module)
    return sys.modules[SWITCH_MODULE]


def collection_closed() -> str | None:
    """None while `Price collection settings.tsv` in SETTINGS_FOLDER says state open; otherwise one line on why the collection counts as closed, beginning with "closed"
    (for example "closed (set by: ...; `Price collection settings.tsv`)" or "closed: `Price collection settings.tsv` is absent ..."). The file is read at each call,
    so that a loop that is running stops sending requests once the file no longer says open. Added 2026-12-02 at the student's answer "Yes, add the guard" (entry 525)."""
    switch = collection_switch()
    settings, problems = switch.price_settings(SETTINGS_FOLDER)
    return None if switch.price_collection_state(settings, problems) == "open" else switch.price_state_text(settings, problems)


def refusal_line(reason: str) -> str:
    """The line printed when a command that sends requests is refused because the collection is closed. Pure."""
    return f"refused | the price collection is {reason} | it is opened only in that file (`Data collection pipeline.md`, section 19.9) | no request was sent"


def companies_left_out() -> set[str]:
    """The company numbers of the list of companies left out (stage 6b, `Companies left out of the collection.tsv`); an absent file is an empty list."""
    return {row["company_number"] for row in table(LEFT_OUT)} if LEFT_OUT.is_file() else set()


def rows_to_fetch(queue_file: Path) -> list[dict]:
    """The rows of a queue file that are still to fetch, without the rows of a company that stands in the list of companies left out.
    Added 2026-11-30 (decision record, entry 461: such a company is "barred from consideration or processing by the pipeline"): the loop reads the queue file it is given and does not look at the coverage,
    so a queue written before a company was listed would still name it. With this, no request is sent for a listed company, whatever queue file is given."""
    left_out = companies_left_out()
    return [row for row in table(queue_file) if row["state"] == "to fetch" and row["company_number"] not in left_out]


def fetch_batch(provider: str, max_requests: int, run: bool, pause: float, gate: Path, queue_file: Path | None = None, reserve_for_the_first: bool = True) -> tuple[int, int, str | None]:
    """One batch of requests to a provider, never above its allowance. Returns (requests made, price files accepted, why it stopped early or None).
    `queue_file`: the queue to read; None for this tool's own `price queue.tsv`. `reserve_for_the_first`: see provider_plan."""
    queue = rows_to_fetch(queue_file or OUT / "price queue.tsv")
    wanted = provider_plan(provider, queue, reserve_for_the_first)
    left = allowance(time.time(), request_history(provider), LIMITS[provider])
    chosen = wanted[:max(0, min(max_requests, int(min(left["requests now"], 10 ** 9))))]
    print(f"fetch | {provider} | symbols of the queue for this provider that are not on disk {len(wanted)} | allowance now {left['requests now']} ({' | '.join(f'{key} {value}' for key, value in left.items() if key != 'requests now')}) | asked for at most {max_requests} | chosen {len(chosen)}")
    if not run:
        for rank, company, symbol in chosen[:20]:
            print(f"would fetch | rank {rank} | company {company} | {symbol}")
        print("dry run | nothing was fetched and nothing was written; pass --run to fetch")
        return 0, 0, None
    if not (TIINGO_HEADER_FILE if provider == "Tiingo" else ALPHA_VANTAGE_KEY_FILE).is_file():
        print("refused | the file with the provider's key is not on disk")
        return 0, 0, "the key file is not on disk"
    OUT.mkdir(parents=True, exist_ok=True)
    log, failures, done, accepted_files, reason = OUT / "fetch log.tsv", 0, 0, 0, None
    columns = ["moment", "time", "provider", "rank", "company_number", "symbol", "outcome", "file", "note"]
    if not log.exists():
        log.write_text("\t".join(columns) + "\n", encoding="utf-8")
    for rank, company, symbol in chosen:
        if (OUT / "STOP").exists() or failures >= 3:
            reason = "a file named STOP lies in the folder" if (OUT / "STOP").exists() else "three requests in a row failed"
            break
        closed = collection_closed()   # read before every request (added 2026-12-02, entry 525)
        if closed:
            reason = f"the price collection is {closed}"
            break
        if allowance(time.time(), request_history(provider), LIMITS[provider])["requests now"] < 1:
            reason = "the allowance is used up"
            break
        moment = time.time()
        command, name = gate_call(provider, gate, symbol, moment)
        result = subprocess.run(command, capture_output=True, text=True, timeout=300)
        last = ([line for line in result.stdout.strip().split("\n") if line][-1:] or [result.stderr.strip()[-200:]])[0]
        outcome = "accepted" if result.returncode == 0 and last.startswith("accepted") else "failed"
        if outcome == "accepted":  # the gate accepted a file: what it holds decides the outcome (a provider can answer a request it does not serve with a note instead of an error code)
            with open(DOWNLOADS / provider / name, encoding="utf-8", errors="replace") as handle:
                first = handle.read(400)
            outcome = {"prices": "accepted", "empty": "accepted", "limit": "limit", "no such symbol": "no such symbol"}.get(answer_kind(first) if provider == "Alpha Vantage" else tiingo_answer_kind(first), "failed")
            if outcome != "accepted":
                last = f"the answer is not a table of prices; it is kept as {name} | {last}"
        failures = failures + 1 if outcome == "failed" else 0
        done += 1
        accepted_files += outcome == "accepted"
        with open(log, "a", encoding="utf-8", newline="") as handle:
            csv.writer(handle, delimiter="\t", lineterminator="\n").writerow([f"{moment:.0f}", time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(moment)), provider, rank, company, symbol, outcome, name if outcome == "accepted" else "", last[:200]])
        print(f"fetched | {provider} | rank {rank} | company {company} | {symbol} | {outcome if outcome == 'accepted' else outcome.upper()} | {last[:120]}", flush=True)
        if outcome == "limit":
            reason = LIMIT_ANSWER
            break
        time.sleep(pause)
    if reason:
        print(f"stopped | {provider} | {reason}")
    print(f"fetch | {provider} | requests made {done} | price files accepted {accepted_files}")
    return done, accepted_files, reason


def command_fetch(arguments: argparse.Namespace) -> int:
    closed = collection_closed()
    if closed and arguments.run:
        print(refusal_line(closed))
        return 2
    if closed:
        print(f"note | the price collection is {closed} | this dry run sends no request; with --run the command is refused")
    _made, _accepted, reason = fetch_batch(arguments.provider, arguments.max_requests, arguments.run, arguments.pause, Path(arguments.gate), Path(arguments.queue_file) if arguments.queue_file else None, not arguments.second_provider_takes_next)
    return 2 if reason == "the key file is not on disk" else 0


def rebuild_tables() -> None:
    """Measures the weights anew and orders the queue again, as after every batch by hand (`Data collection pipeline.md`, section 5)."""
    command_weights(argparse.Namespace(overwrite=True))
    command_queue(argparse.Namespace(overwrite=True))


def command_collect(arguments: argparse.Namespace) -> int:
    """The paced loop: batch after batch at each provider as its limits allow, until nothing is left inside the month's limits, the time given is over, or a file named STOP lies in the folder.
    Since 2026-12-02 (entry 525) also until `Price collection settings.tsv` no longer says open; while it does not, the loop does not start."""
    closed = collection_closed()
    if closed:
        print(refusal_line(closed))
        return 2
    OUT.mkdir(parents=True, exist_ok=True)
    guard = open(OUT / "collection loop is running.lock", "a")
    if fcntl is not None:
        try:
            fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            print("refused | another collection loop is running")
            return 2
    deadline, halted, resting, since_rebuild = time.time() + arguments.hours * 3600, {}, {}, 0  # resting: {provider: the moment before which it is not asked again, after an answer that an allowance is used up}
    providers = [name.strip() for name in arguments.providers.split(",") if name.strip() in LIMITS]
    queue_file, reserve = (Path(arguments.queue_file) if arguments.queue_file else OUT / "price queue.tsv"), not arguments.second_provider_takes_next
    if arguments.queue_file:  # another queue than this tool's own (the queue of the keyed draw): its order is fixed, so this tool's weights and queue are not built anew during the run
        arguments.no_rebuild = True
        print(f"queue | {queue_file.name} | its order is fixed: the weights and the queue of this tool are left as they are | the second provider takes {'what the first cannot take this month' if reserve else 'the next current symbols of the queue'}", flush=True)
    listed = companies_left_out()
    print(f"left out | companies in the list of companies left out {len(listed)} | rows of the queue still to fetch that are passed over because their company is in that list {sum(1 for row in table(queue_file) if row['state'] == 'to fetch' and row['company_number'] in listed)}", flush=True)
    while True:
        if (OUT / "STOP").exists():
            print("ended | a file named STOP lies in the folder")
            break
        closed = collection_closed()
        if closed:
            print(f"ended | the price collection is {closed}")
            break
        queue, waits = rows_to_fetch(queue_file), {}
        for provider in providers:
            if provider in halted:
                continue
            wait = seconds_until_batch(time.time(), request_history(provider), LIMITS[provider], len(provider_plan(provider, queue, reserve)))
            if wait is not None and wait <= 0 and resting.get(provider, 0.0) <= time.time():
                made, accepted, reason = fetch_batch(provider, 10 ** 6, True, arguments.pause, Path(arguments.gate), queue_file, reserve)
                since_rebuild += accepted
                if made == 0 or reason in ("three requests in a row failed", "the key file is not on disk"):
                    halted[provider] = reason or "nothing was fetched"
                    print(f"halted | {provider} | {halted[provider]}")
                    continue
                if reason == LIMIT_ANSWER:  # the provider counts otherwise than this tool does: it is left alone for a while instead of being asked again as soon as the tool's own count allows
                    resting[provider] = time.time() + REST_SECONDS
                    print(f"resting | {provider} | it answered that an allowance is used up | not asked again before {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(resting[provider]))}", flush=True)
                wait = seconds_until_batch(time.time(), request_history(provider), LIMITS[provider], len(provider_plan(provider, queue, reserve)))
            if wait is not None:
                waits[provider] = max(wait, resting.get(provider, 0.0) - time.time())
        if since_rebuild >= arguments.rebuild_after and not arguments.no_rebuild:
            rebuild_tables()
            since_rebuild = 0
        if not waits:
            print("ended | no provider has anything left to fetch inside its limits of this month")
            break
        wait = min(waits.values()) + 5
        if time.time() + wait > deadline:
            print(f"ended | the time given is over | the next batch could start in {wait:.0f} seconds")
            break
        print(f"waiting | {wait:.0f} seconds, until {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(time.time() + wait))} | " + " | ".join(f"{provider}: next batch in {seconds:.0f} seconds" for provider, seconds in waits.items()), flush=True)
        until = time.time() + wait
        while time.time() < until and not (OUT / "STOP").exists() and not collection_closed():
            time.sleep(min(20.0, max(0.0, until - time.time())))
    if since_rebuild and not arguments.no_rebuild:
        rebuild_tables()
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("weights", "queue", "plan", "fetch", "collect"):
        sub = commands.add_parser(name)
        if name in ("weights", "queue"):
            sub.add_argument("--overwrite", action="store_true", help="replace this command's own tables")
        if name == "fetch":
            sub.add_argument("--max-requests", type=int, required=True)
            sub.add_argument("--run", action="store_true", help="fetch; without it nothing is fetched and nothing is written")
            sub.add_argument("--provider", default="Tiingo", choices=sorted(LIMITS))
        if name == "collect":
            sub.add_argument("--hours", type=float, required=True, help="the loop ends when the next batch would start later than this many hours from now")
            sub.add_argument("--providers", default="Tiingo,Alpha Vantage")
            sub.add_argument("--rebuild-after", type=int, default=100, help="measure the weights and order the queue anew after this many new price files")
            sub.add_argument("--no-rebuild", action="store_true", help="leave the weights and the queue as they are")
        if name in ("fetch", "collect"):
            sub.add_argument("--queue-file", default="", help="another queue than this tool's own, in the same form (the queue of the keyed draw of price_draw.py); with it collect does not build this tool's weights and queue anew")
            sub.add_argument("--second-provider-takes-next", action="store_true", help="keep nothing back for the first provider: the second takes the next current symbols of the queue, and both together fetch one unbroken stretch")
            sub.add_argument("--pause", type=float, default=PAUSE_SECONDS, help="seconds between two requests")
            sub.add_argument("--gate", default=str(PROJECT / "General tools" / "download_gate.py"), help="the download gate; another path only in tests")
    arguments = parser.parse_args(argv)
    return {"weights": command_weights, "queue": command_queue, "plan": command_plan, "fetch": command_fetch, "collect": command_collect}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
