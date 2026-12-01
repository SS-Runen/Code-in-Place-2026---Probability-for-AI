#!/usr/bin/env python3
"""Checks the price queue of `General tools/price_collection.py` against the tables it was built from. Written by the AI (Claude Fable 5.2) on 2026-11-27.

Without loading the tool, it recounts from `Processed data/Price collection/price queue.tsv`, the coverage table, the companies table, the symbol key, the provider's list and the price files on disk:
  who must be in the queue, the number of different symbols, the features written beside each company,
  whose prices a file holds (changed on 2026-11-27 in the evening, with the tool): a symbol counts for a company only where the dates fit the company's rows of the key for that symbol; so the check works out anew, for every covered company,
  which of its symbols the provider's list holds for its own dates, which of them are missing on disk (it is then to fetch), which are held by a file with fitting dates (it then has prices on disk), and which pairs of company and symbol give no prices of that company (the flag table),
  that the gain per symbol never rises along the queue (the mark of the greedy rule), and, for two stretches from the start (493 and 1,250 symbols), what the table of stretches says:
  companies, home economies, companies outside the United States, ended listings, companies of the test side, and the percent of F, with F computed here anew from the weights table.
`--plant-error C07` makes the recounted value of that id wrong, to show that the check can fail. Output: one labelled line per id. Exit code 1 if a check fails.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
PLANT = sys.argv[sys.argv.index("--plant-error") + 1] if "--plant-error" in sys.argv else ""
OUT = PROJECT / "Processed data" / "Price collection"
FEATURES = ("home_economy", "industry_division", "size", "kind", "listing")


def table(path: Path, delimiter: str = "\t") -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter=delimiter))


queue = table(OUT / "price queue.tsv")
to_fetch = [row for row in queue if row["state"] == "to fetch"]
stretches = {(row["order"], int(row["symbols_allowed"])): row for row in table(OUT / "queue - what a stretch from the start holds.tsv")}
weight_rows = table(OUT / "feature weights.tsv")
weights = {row["feature"]: float(row["share_between_levels"]) for row in weight_rows if row["outcome"].startswith("weight used by the queue")}
covered = {row["company_number"] for row in table(PROJECT / "Processed data" / "Collection coverage" / "companies.tsv") if row["covered"] == "yes"}
companies = {row["company_number"]: row for row in table(PROJECT / "Ad hoc" / "2026-11-27 Philippines, missing economy data, progress and cost" / "companies - home economy and completeness.tsv")}
provider: dict[str, tuple[str, str]] = {}  # {symbol: (first date, last date)} of the provider's list; of several rows with one symbol, the one that ends last (the provider answers a symbol with its newest holder)
for row in table(PROJECT / "Data downloads" / "Tiingo" / "supported_tickers.zip (unpacked)" / "supported_tickers.csv", ","):
    if row.get("assetType") == "Stock" and row.get("priceCurrency") == "USD" and row.get("startDate") and row.get("endDate") and (row["ticker"].upper() not in provider or row["endDate"] > provider[row["ticker"].upper()][1]):
        provider[row["ticker"].upper()] = (row["startDate"], row["endDate"])
ALPHA_VANTAGE_HEADER = "timestamp,open,high,low,close,adjusted close,volume,dividend amount"
CURRENT_COLUMN = "symbols_to_fetch_that_are_current_in_the_key"


def dates_of(path: Path) -> tuple[str, str] | None:
    """First and last date of the rows of a price file that carry a date and an adjusted price (Tiingo: date, adjClose; Alpha Vantage: timestamp, adjusted close); None if it has no such row."""
    dates = []
    with open(path, encoding="utf-8", newline="") as handle:
        for line in csv.DictReader(handle):
            date = (line.get("date") or line.get("timestamp") or "")[:10]
            try:
                float(line.get("adjClose") or line.get("adjusted close") or "")
            except ValueError:
                continue
            if len(date) == 10 and date[:4].isdigit() and date[5:7].isdigit() and date[8:].isdigit() and date[4] == date[7] == "-":
                dates.append(date)
    return (min(dates), max(dates)) if dates else None


def is_price_table(path: Path) -> bool:
    """Alpha Vantage answers a request it does not serve with a short note that is kept under the same kind of name: only a file whose first line is the header of its price table counts as prices (added 2026-11-27, when the tool began to fetch there)."""
    with open(path, encoding="utf-8", errors="replace") as handle:
        return handle.read(400).lstrip().lower().startswith(ALPHA_VANTAGE_HEADER)


dates_at: dict[str, dict[str, tuple[str, str] | None]] = {"Alpha Vantage": {}, "Tiingo": {}}  # for each provider {symbol: dates of the newest price file of that symbol}
for provider_name in dates_at:
    for path in sorted((PROJECT / "Data downloads" / provider_name).glob("monthly prices *.csv"), key=lambda item: item.stat().st_mtime):
        if provider_name == "Tiingo" or is_price_table(path):
            dates_at[provider_name][path.name.split(" ")[2].upper()] = dates_of(path)
# a file of Tiingo stands before one of Alpha Vantage, unless Tiingo's file holds no row of prices
file_dates = {**dates_at["Alpha Vantage"], **{symbol: dates for symbol, dates in dates_at["Tiingo"].items() if symbol not in dates_at["Alpha Vantage"] or dates is not None}}
on_disk = set(file_dates)
answers_of_the_second_provider = defaultdict(list)
if (OUT / "fetch log.tsv").is_file():
    for row in table(OUT / "fetch log.tsv"):
        if row["provider"] == "Alpha Vantage":
            answers_of_the_second_provider[row["symbol"]].append(row["outcome"])
second_gave_up = {symbol for symbol, found in answers_of_the_second_provider.items() if "accepted" not in found and ("no such symbol" in found or found.count("failed") >= 2)}
symbols, key_dates, current_pairs = defaultdict(set), defaultdict(list), set()
for row in table(PROJECT / "Processed data" / "Ticker to company key" / "key.tsv"):
    symbols[row["company_number"]].add(row["symbol"].upper())
    key_dates[(row["company_number"], row["symbol"].upper())].append((row["first_trading_date"].strip(), row["last_trading_date"].strip()))
    if row["state"] == "current":
        current_pairs.add((row["company_number"], row["symbol"].upper()))


def fits(span: tuple[str, str] | None, pair: tuple[str, str]) -> bool:
    """A span of dates fits a pair of company and symbol if it shares a day with one of the pair's rows of the key; an empty date sets no bound; no span fits nothing."""
    return span is not None and any((not span[0] or not last or span[0] <= last) and (not first or not span[1] or first <= span[1]) for first, last in key_dates[pair])


def parts(text: str) -> set[str]:
    return {part.strip() for part in (text or "").split(",") if part.strip()}


missing, held, flag_pairs = {}, {}, set()
for number in covered:
    in_list = [symbol for symbol in symbols.get(number, ()) if symbol in provider]
    # missing: not on disk; or on disk without a row of prices while the symbol is current in the key and the second provider has not given it up (the second provider takes current symbols, so it is still open there)
    missing[number] = {symbol for symbol in in_list if fits(provider[symbol], (number, symbol)) and (symbol not in on_disk or (file_dates[symbol] is None and (number, symbol) in current_pairs and symbol not in second_gave_up))}
    held[number] = {symbol for symbol in in_list if symbol in on_disk and fits(file_dates[symbol], (number, symbol))}
    flag_pairs |= {(number, symbol) for symbol in in_list if symbol not in missing[number] and symbol not in held[number]}
expected_to_fetch = {number for number in covered if missing[number]}
expected_on_disk = {number for number in covered if not missing[number] and held[number]}
flag_rows = table(OUT / "symbols without prices of their company.tsv")
listed = [symbol.strip() for row in to_fetch for symbol in row["symbols_to_fetch"].split(",") if symbol.strip()]
gains = [float(row["gain_of_F_per_symbol_when_taken"]) for row in to_fetch]


def stretch(budget: int) -> dict:
    """What the first companies of the queue hold whose different symbols fit into the budget; F with the weights of the weights table."""
    spent, taken = set(), []
    for row in to_fetch:
        own = {symbol.strip() for symbol in row["symbols_to_fetch"].split(",") if symbol.strip()}
        if len(spent | own) > budget:
            break
        spent |= own
        taken.append(row)
    return {"companies": len(taken), "home_economies": len({row["home_economy"] for row in taken}), "outside_the_united_states": sum(1 for row in taken if row["home_economy"] != "US"),
            "ended_listings": sum(1 for row in taken if row["listing"] == "ended stock only"), "test_side": sum(1 for row in taken if row["side"] == "test"), "F": value_of(taken)}


def value_of(rows: list[dict]) -> float:
    filled = defaultdict(float)
    for row in rows:
        for feature in FEATURES:
            filled[(feature, row[feature])] += float(row["effective_count"])
    return sum(weights[feature] * count / (count + (1 - weights[feature]) / weights[feature]) for (feature, _level), count in filled.items() if weights[feature] > 0)


whole = value_of(to_fetch)
# The tolerance of C12 and C14 (changed 2026-12-01). The tool states the percent with one decimal, worked out from effective counts that it holds in full; this check works it out from the effective counts of the
# queue table, which are written with three decimals. Until 2026-12-01 the two were each rounded to one decimal and compared for equality, which fails when the value lies at the edge of a rounding step although
# nothing is wrong (on 2026-12-01: 91.0503 here against 91.0 in the table). Now the value worked out here must lie within half a step of the stated decimal (0.05) plus 0.01 for the rounding of the counts.
PERCENT_TOLERANCE = 0.06
first, second = stretch(493), stretch(1250)
stated_first, stated_second = stretches[("this queue", 493)], stretches[("this queue", 1250)]
checks = [
    ("C01", "companies to fetch: every covered company with a symbol that the provider's list holds for the company's own dates and that is not on disk (or on disk without a row of prices, current in the key and still open at the second provider)", len(to_fetch), len(expected_to_fetch)),
    ("C02", "the same companies, one by one, and no company twice in the queue", {row["company_number"] for row in to_fetch} == expected_to_fetch and len({row["company_number"] for row in queue}) == len(queue), True),
    ("C03", "different symbols to fetch equal the last count of the queue", len(set(listed)), int(to_fetch[-1]["symbols_to_fetch_so_far"])),
    ("C04", "the symbols listed beside each company are exactly its missing symbols by the rule of C01", all(parts(row["symbols_to_fetch"]) == missing[row["company_number"]] for row in to_fetch), True),
    ("C16", "the companies with the state 'prices on disk' are exactly those with no symbol missing and a file on disk whose dates fit their rows of the key", {row["company_number"] for row in queue if row["state"] == "prices on disk"} == expected_on_disk, True),
    ("C17", "the column of current symbols holds, for each company, exactly its symbols to fetch whose own row of the key says current", all(parts(row.get(CURRENT_COLUMN, "")) == {symbol for symbol in missing[row["company_number"]] if (row["company_number"], symbol) in current_pairs} for row in to_fetch), True),
    ("C18", "the flag table holds exactly the pairs of company and symbol in the provider's list that are neither to fetch nor held by a file with fitting dates: pairs", len({(row["company_number"], row["symbol"]) for row in flag_rows} ^ flag_pairs) + abs(len(flag_rows) - len(flag_pairs)), 0),
    ("C05", "side, home economy, industry division, kind and listing beside each company equal the companies table",
     all(row["side"] == companies[row["company_number"]]["side"] and row["home_economy"] == companies[row["company_number"]]["home_economy"] and row["industry_division"] == companies[row["company_number"]]["industry_division"]
         and row["kind"] == (companies[row["company_number"]]["kind"] or "no code") and row["listing"] == companies[row["company_number"]]["listing"] for row in queue), True),
    ("C06", "the gain per symbol never rises along the queue", all(later <= earlier + 1e-12 for earlier, later in zip(gains, gains[1:])), True),
    ("C07", "first 493 symbols: companies", first["companies"], int(stated_first["companies"])),
    ("C08", "first 493 symbols: home economies", first["home_economies"], int(stated_first["home_economies"])),
    ("C09", "first 493 symbols: companies outside the United States", first["outside_the_united_states"], int(stated_first["outside_the_united_states"])),
    ("C10", "first 493 symbols: ended listings", first["ended_listings"], int(stated_first["ended_listings"])),
    ("C11", "first 493 symbols: companies of the test side", first["test_side"], int(stated_first["test_side"])),
    ("C12", f"first 493 symbols: percent of F, worked out here as {first['F'] / whole * 100:.4f} and stated in the tables as {stated_first['percent_of_F_of_the_whole_order']}: within {PERCENT_TOLERANCE} of each other", abs(first["F"] / whole * 100 - float(stated_first["percent_of_F_of_the_whole_order"])) <= PERCENT_TOLERANCE, True),
    ("C13", "first 1,250 symbols: companies", second["companies"], int(stated_second["companies"])),
    ("C14", f"first 1,250 symbols: percent of F, worked out here as {second['F'] / whole * 100:.4f} and stated in the tables as {stated_second['percent_of_F_of_the_whole_order']}: within {PERCENT_TOLERANCE} of each other", abs(second["F"] / whole * 100 - float(stated_second["percent_of_F_of_the_whole_order"])) <= PERCENT_TOLERANCE, True),
    ("C15", "the weights lie between 0 and 1 and there is one for each feature", sorted(weights) == sorted(FEATURES) and all(0 <= value < 1 for value in weights.values()), True),
]
failed = 0
for identifier, what, counted, stated in checks:
    if identifier == PLANT:
        counted = counted + 1 if not isinstance(counted, bool) else not counted
    ok = counted == stated
    failed += not ok
    print(f"{identifier} | {what} | counted {counted} | in the tables {stated} | {'pass' if ok else 'FAIL'}")
print(f"checks | {len(checks)} | failed | {failed}")
sys.exit(1 if failed else 0)
