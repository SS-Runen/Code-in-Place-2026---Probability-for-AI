#!/usr/bin/env python3
"""Whose prices a price file holds: for every price file on disk, which row of the provider's list of symbols it holds; and for every pair of company and symbol, whether that row is the company's own.

Written by the AI (Claude Fable 5.2) on 2026-11-30 at the student's order of 16:23 (decision record, entry 444), after the fault found in entry 443.
One-off analysis: it reads tables and price files, changes none, fetches nothing, and writes six tables into its own folder. It proposes nothing by itself; the note beside it does.

Background
  The first provider's list of symbols (`Data downloads/Tiingo/supported_tickers.zip (unpacked)/supported_tickers.csv`) holds one row for every security that has used a symbol, with a first and a last date, an exchange and a kind (stock, fund).
  The price tool (`General tools/price_collection.py`) keeps one row per symbol, that of the U.S.-dollar stock with the latest last date, and lets a symbol count for a company when the dates of that row, and later the dates of the file, SHARE A DAY with the company's trading dates in the key.
  A row of the key with trading dates is an ended stock, tied to a company by its name from the second provider's list of delisted stocks. A row without trading dates is a current symbol from the SEC's list.

Test 1, the files: which row of the list does a price file of the first provider hold?
  The answered row of a symbol is the row with the latest last date, of any kind and currency.
  A file fits a row if its first row of prices lies in the FIT_DAYS days from the row's first date (from FIRST_DAY_ASKED if the row begins earlier, because prices were asked for from that day) and its last row of prices lies within FIT_DAYS days of the row's last date.
Test 2, the pairs of company and symbol that the price table lists (a copy of that table as built at 15:50 on 2026-11-30 stands in this folder). Two ways of judging a pair, and whether they agree:
  By the list (first provider only). The company's own rows: for a row of the key with trading dates, the rows of the list whose two dates are within OWN_DAYS days of the key's two dates;
      for a row of the key without trading dates, the answered row if it is still open (it ends at most OPEN_DAYS days before the latest last date of the whole list) or if it is the only row of the list for the symbol.
      Verdict: "own" if the answered row is one of the company's own rows; "another holder's" if the company has own rows and the answered row is none of them;
      "cannot be told" for a current symbol whose answered row has ended and is not the only row; "no own row in the list" otherwise.
  By the dates alone (both providers): a span of dates LIES WITHIN a company's trading dates if, for one of the company's rows of the key for the symbol, it begins no more than FIT_DAYS days before the first trading date and ends no more than FIT_DAYS days after the last one;
      a row of the key without trading dates sets no bound. The span is that of the file; for the first provider also that of the answered row, which is known before any request.
  A pair "gets rows now" if the price table holds rows for it: the price tool's test (the two spans share a day) let it through.
  A pair "counts if only a company's own row counts": at the first provider, if the verdict by the list is "own" (or "cannot be told", which is a current symbol and counts as now); at the second provider, if the file lies within the trading dates.
Test 3, the fetch: every company and symbol that the queue of the keyed draw (copy of 13:40 on 2026-11-30) lists as to fetch; counted for the whole queue, for the stretch planned, for what was fetched on 2026-11-30 and for what is left of the stretch.
  A request is "of use to the company asked for" if the verdict by the list is "own"; "of use to another company only" if the answered row is the own row of another covered company that has the symbol; "cannot be told" as in test 2; "of use to nobody" otherwise.
Test 4, the covered companies that the price tool counts as served: how many have a symbol whose answered row is their own.
Test 5, current symbols, the one thing that can be compared without a name: whether the exchange in the SEC's list is the exchange of the answered row.

Bounds: the provider's list has about 110,000 rows, read once into tuples; the key about 14,000 rows; the price table of about 65,000 rows is read row by row and only counted; price files are read one at a time for their first and last date.
Output: labels and data only. `--overwrite` replaces this program's own tables.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import importlib.util
import json
import sys
import time
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
PAIRS_COPY = HERE / "price files by company and symbol as built at 15.50 on 2026-11-30 (copy; the table is built anew after every fetch).tsv"
PRICE_TABLE = VARIANT / "Processed data" / "Tables of measures" / "month-end prices and price changes.tsv.gz"
QUEUE_COPY = VARIANT / "Ad hoc" / "2026-11-30 Keyed draw for the last price fetch" / "queue of the keyed draw as written at 13.40 on 2026-11-30 (copy; the folder of processed data is not in git).tsv"
FETCH_LOG = VARIANT / "Processed data" / "Price collection" / "fetch log.tsv"
COMPANY_LIST = VARIANT / "Processed data" / "Company list" / "companies.tsv"
SEC_LIST = VARIANT / "Data downloads" / "SEC company lists" / "company_tickers_exchange.json"
FIRST_DAY_ASKED = "1990-01-01"
FIT_DAYS = 31    # a month-end row of prices lies at most this far from the first or the last date of the row of the list that it belongs to
OWN_DAYS = 7     # the key's trading dates and the dates of the company's own row of the list come from two providers; they are allowed to differ by this much
OPEN_DAYS = 31   # a row of the list counts as still open if it ends at most this many days before the latest last date of the list
START_OF_THE_DRAW = time.mktime((2026, 11, 30, 13, 40, 0, 0, 0, -1))
END_OF_THE_DAY = time.mktime((2026, 12, 1, 0, 0, 0, 0, 0, -1))
OWN, OTHER, UNCLEAR, NO_ROW, NOT_LISTED = "own", "another holder's", "cannot be told", "no own row in the list", "the symbol is not in the list"
USE_OWN, USE_OTHER, USE_UNCLEAR, USE_NOBODY = "of use to the company asked for", "of use to another company only", "cannot be told", "of use to nobody"


def table(path: Path, delimiter: str = "\t") -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter=delimiter))


def write_table(path: Path, rows: list[dict], overwrite: bool) -> None:
    if path.exists() and not overwrite:
        raise SystemExit(f"refused | the table exists; pass --overwrite to replace it | {path.name}")
    with open(path, "w" if overwrite else "x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"table | {path.name} | rows {len(rows)}")


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def days_between(first: str, second: str) -> int:
    """Days from the first date to the second (text of the form 2018-06-08). Pure."""
    return (date.fromisoformat(second) - date.fromisoformat(first)).days


def rows_of_the_list(path: Path) -> dict[str, list[tuple[str, str, str, str, str]]]:
    """{symbol: [(first date, last date, exchange, kind, currency)]} for every row of the provider's list that has both dates."""
    found: dict[str, list[tuple[str, str, str, str, str]]] = defaultdict(list)
    for row in table(path, ","):
        if row.get("startDate") and row.get("endDate"):
            found[row["ticker"].upper()].append((row["startDate"], row["endDate"], row["exchange"], row["assetType"], row["priceCurrency"]))
    return found


def answered_row(rows: list[tuple]) -> tuple | None:
    """The row with the latest last date (of two with the same last date, the one that began later); None for no row. Pure."""
    return max(rows, key=lambda row: (row[1], row[0])) if rows else None


def file_fits(span: tuple[str, str], row: tuple, fit_days: int = FIT_DAYS) -> tuple[bool, int, int]:
    """(whether a file with this first and last date of prices fits a row of the list, days from the row's first date to the file's first date, days from the row's last date to the file's last date). Pure."""
    from_start = days_between(max(row[0], FIRST_DAY_ASKED), span[0])
    from_end = days_between(row[1], span[1])
    return 0 <= from_start <= fit_days and abs(from_end) <= fit_days, from_start, from_end


def trading_dates(key_row: dict) -> tuple[str, str]:
    return (key_row.get("first_trading_date") or "").strip(), (key_row.get("last_trading_date") or "").strip()


def own_rows(key_rows: list[dict], rows: list[tuple], latest_in_the_list: str, own_days: int = OWN_DAYS, open_days: int = OPEN_DAYS) -> list[tuple]:
    """The rows of the list that are the company's own under a symbol, by its rows of the key (see the head of this file). Pure."""
    found, answered = [], answered_row(rows)
    for key_row in key_rows:
        first, last = trading_dates(key_row)
        if first and last:
            mine = [row for row in rows if abs(days_between(first, row[0])) <= own_days and abs(days_between(last, row[1])) <= own_days]
        else:
            mine = [answered] if answered is not None and (days_between(answered[1], latest_in_the_list) <= open_days or len(rows) == 1) else []
        found.extend(row for row in mine if row not in found)
    return found


def verdict_by_the_list(key_rows: list[dict], rows: list[tuple], latest_in_the_list: str) -> str:
    """OWN, OTHER, UNCLEAR, NO_ROW or NOT_LISTED for a company's rows of the key under a symbol and the rows of the list for that symbol. Pure."""
    if not rows:
        return NOT_LISTED
    mine = own_rows(key_rows, rows, latest_in_the_list)
    if answered_row(rows) in mine:
        return OWN
    if mine:
        return OTHER
    return UNCLEAR if all(not trading_dates(key_row)[0] for key_row in key_rows) else NO_ROW


def lies_within(span: tuple[str, str] | None, key_rows: list[dict], slack_days: int = FIT_DAYS) -> bool:
    """Whether a span of dates lies within the trading dates of one of a company's rows of the key for a symbol, with a slack at both ends; a row of the key without trading dates sets no bound. No span lies within nothing. Pure."""
    if span is None:
        return False
    for key_row in key_rows:
        first, last = trading_dates(key_row)
        if not first or not last:
            return True
        if days_between(span[0], first) <= slack_days and days_between(last, span[1]) <= slack_days:
            return True
    return False


def exchange_family(name: str) -> str:
    """A coarse name for an exchange, so that the SEC's list and the provider's list can be compared. Pure."""
    text = name.upper().replace(" ", "")
    if text.startswith("NASDAQ"):
        return "Nasdaq"
    if text == "NYSE":
        return "NYSE"
    if text in ("NYSEMKT", "NYSEAMERICAN", "AMEX", "NYSEARCA"):
        return "NYSE American or Arca"
    if text in ("CBOE", "BATS"):
        return "Cboe"
    if text in ("OTC", "PINK", "OTCMKTS", "OTCBB", "OTCGREY", "OTCQB", "OTCQX", "EXPM"):
        return "over the counter"
    return text or "none"


def command_run(arguments: argparse.Namespace) -> int:
    tool = load(VARIANT / "General tools" / "price_collection.py", "price_collection_for_whose_prices")
    listed = rows_of_the_list(tool.PROVIDER_LIST)
    latest = max(row[1] for rows in listed.values() for row in rows)
    print(f"provider's list | symbols {len(listed)} | rows {sum(len(rows) for rows in listed.values())} | symbols with two or more rows {sum(1 for rows in listed.values() if len(rows) > 1)} | latest last date {latest} | rows that end on it {sum(1 for rows in listed.values() for row in rows if row[1] == latest)}")
    key: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row in table(tool.KEY_TABLE):
        key[(row["company_number"], row["symbol"].upper())].append(row)
    companies = {row["company_number"]: row for row in table(COMPANY_LIST)}
    span_of = lambda row: (row[0], row[1]) if row else None

    # ---------------------------------------------------------------- test 1: the files
    file_rows, fit_starts, fit_ends = [], [], []
    for provider in ("Tiingo", "Alpha Vantage"):
        for symbol, path in sorted(tool.files_on_disk(provider).items()):
            span = tool.file_span(path)
            rows = listed.get(symbol, []) if provider == "Tiingo" else []
            answered = answered_row(rows)
            if span is None:
                holds = "no row of prices"
            elif provider != "Tiingo":
                holds = "not tested: the second provider gives no list of this kind"
            elif answered is None:
                holds = "the symbol is not in the list"
            else:
                fits, from_start, from_end = file_fits(span, answered)
                holds = "the answered row" if fits else ("another row" if any(file_fits(span, row)[0] for row in rows if row != answered) else "no row of the list")
                if fits:
                    fit_starts.append(from_start)
                    fit_ends.append(from_end)
            file_rows.append({"provider": provider, "symbol": symbol, "file": f"{path.parent.name}/{path.name}", "first_date_of_prices": span[0] if span else "", "last_date_of_prices": span[1] if span else "", "rows_of_the_list_for_the_symbol": len(rows) if provider == "Tiingo" else "",
                              "answered_row_first_date": answered[0] if answered else "", "answered_row_last_date": answered[1] if answered else "", "answered_row_exchange": answered[2] if answered else "", "answered_row_kind": answered[3] if answered else "",
                              "the_file_holds": holds})
    first_provider = [row for row in file_rows if row["provider"] == "Tiingo"]
    with_prices = [row for row in first_provider if row["the_file_holds"] != "no row of prices"]
    fitting = [row for row in with_prices if row["the_file_holds"] == "the answered row"]
    print(f"test 1 | files of the first provider {len(first_provider)} | with a row of prices {len(with_prices)} | of them: " + " | ".join(f"{kind}: {count}" for kind, count in Counter(row["the_file_holds"] for row in with_prices).most_common())
          + f" | files that fit the answered row where the list has one row {sum(1 for row in fitting if row['rows_of_the_list_for_the_symbol'] == 1)} | where it has two or more {sum(1 for row in fitting if row['rows_of_the_list_for_the_symbol'] > 1)}"
          + f" | kinds of the answered rows {dict(Counter(row['answered_row_kind'] for row in with_prices))}")
    print(f"test 1 | among the files that fit: days from the row's first date (or {FIRST_DAY_ASKED}) to the first row of prices, smallest {min(fit_starts)} and largest {max(fit_starts)} | days from the row's last date to the last row of prices, smallest {min(fit_ends)} and largest {max(fit_ends)}"
          f" | files of the second provider {sum(1 for row in file_rows if row['provider'] != 'Tiingo')}")

    # ---------------------------------------------------------------- the covered companies, and for every symbol the covered companies whose own row the answered row is
    covered = tool.covered_companies()
    holders: dict[str, set] = defaultdict(set)
    for company in covered:
        for symbol in company["symbols"]:
            if verdict_by_the_list(key[(company["id"], symbol)], listed.get(symbol, []), latest) == OWN:
                holders[symbol].add(company["id"])
    stock_row_of_the_tool = lambda rows: answered_row([row for row in rows if row[3] == "Stock" and row[4] == "USD"])   # the one row per symbol that the price tool keeps

    # ---------------------------------------------------------------- test 2: the pairs of the price table
    months_in_the_table: Counter = Counter()
    with gzip.open(PRICE_TABLE, "rt", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            months_in_the_table[(row["company_number"], row["symbol"].upper(), row["provider"])] += 1
    log = table(FETCH_LOG)
    asked_for = {(row["provider"], row["symbol"].upper()): row for row in log if row["outcome"] == "accepted"}
    pair_rows, own_day_differences = [], []
    for pair in table(PAIRS_COPY):
        number, symbol, provider = pair["company_number"], pair["symbol"].upper(), pair["provider"]
        key_rows = key[(number, symbol)]
        rows = listed.get(symbol, []) if provider == "Tiingo" else []
        answered = answered_row(rows)
        mine = own_rows(key_rows, rows, latest) if provider == "Tiingo" else []
        by_list = verdict_by_the_list(key_rows, rows, latest) if provider == "Tiingo" else ""
        file_span = (pair["first_date_in_the_file"], pair["last_date_in_the_file"]) if pair["first_date_in_the_file"] else None
        file_within = lies_within(file_span, key_rows)
        answered_within = lies_within(span_of(answered), key_rows) if provider == "Tiingo" else ""
        for key_row in key_rows:
            first, last = trading_dates(key_row)
            if provider == "Tiingo" and first and mine:
                own_day_differences.append(max(abs(days_between(first, mine[0][0])), abs(days_between(last, mine[0][1]))))
        months = int(pair["months_in_the_window"] or 0)
        gets_rows = pair["file_overlaps_the_key_trading_dates"] != "no" and months > 0
        counts = by_list in (OWN, UNCLEAR) if provider == "Tiingo" else file_within
        request = asked_for.get((provider, symbol), {})
        company = companies.get(number, {})
        other_holders = sorted(holders[symbol] - {number})
        pair_rows.append({"company_number": number, "company_name": company.get("latest_name", ""), "side": pair["side"], "symbol": symbol, "provider": provider,
                          "rows_of_the_key": "; ".join(f"{key_row['state']}, {key_row['how_tied']}, {key_row['first_trading_date'] or 'no date'} to {key_row['last_trading_date'] or 'no date'}" for key_row in key_rows),
                          "has_a_current_row_of_the_key": "yes" if any(key_row["state"] == "current" for key_row in key_rows) else "no",
                          "rows_of_the_list_for_the_symbol": len(rows) if provider == "Tiingo" else "", "own_rows_in_the_list": "; ".join(f"{row[0]} to {row[1]}, {row[2]}, {row[3]}" for row in mine),
                          "answered_row": f"{answered[0]} to {answered[1]}, {answered[2]}, {answered[3]}" if answered else "", "first_date_in_the_file": pair["first_date_in_the_file"], "last_date_in_the_file": pair["last_date_in_the_file"],
                          "verdict_by_the_list": by_list, "the_answered_row_lies_within_the_trading_dates": {True: "yes", False: "no", "": ""}[answered_within], "the_file_lies_within_the_trading_dates": "yes" if file_within else "no",
                          "gets_rows_now": "yes" if gets_rows else "no", "months_now": months if gets_rows else 0, "months_in_the_price_table": months_in_the_table.get((number, symbol, provider), 0),
                          "counts_if_only_a_company_s_own_row_counts": "yes" if counts else "no", "months_if_only_a_company_s_own_row_counts": months if gets_rows and counts else 0,
                          "months_if_only_current_symbols_count": months if gets_rows and counts and any(key_row["state"] == "current" for key_row in key_rows) else 0,
                          "other_covered_companies_whose_own_row_the_answered_row_is": "; ".join(f"{other} {companies.get(other, {}).get('latest_name', '')}" for other in other_holders),
                          "asked_for_company": request.get("company_number", ""), "asked_at": request.get("time", ""), "asked_by": ("the queue of the keyed draw" if float(request["moment"]) >= START_OF_THE_DRAW else "the price queue as built") if request else ""})
    print(f"test 2 | pairs in the copy of the pairs table {len(pair_rows)} | rows of the price table {sum(months_in_the_table.values())} | sum of the months now over the pairs {sum(row['months_now'] for row in pair_rows)}"
          f" | pairs whose months differ from the rows of the price table {sum(1 for row in pair_rows if row['months_now'] != row['months_in_the_price_table'])}"
          f" | pairs of the price table that the copy does not hold {len(set(months_in_the_table) - {(row['company_number'], row['symbol'], row['provider']) for row in pair_rows})}")
    print("test 2 | pairs by provider, verdict by the list, whether the file lies within the trading dates, and whether they get rows now | "
          + " | ".join(f"{provider}, {verdict or 'no list'}, within {within}, rows {gets}: {count}" for (provider, verdict, within, gets), count in sorted(Counter((row["provider"], row["verdict_by_the_list"], row["the_file_lies_within_the_trading_dates"], row["gets_rows_now"]) for row in pair_rows).items())))
    first_pairs = [row for row in pair_rows if row["provider"] == "Tiingo" and row["first_date_in_the_file"]]
    print(f"test 2 | pairs of the first provider with a file that holds prices {len(first_pairs)} | the verdict by the list is own exactly where the file lies within the trading dates {sum(1 for row in first_pairs if (row['verdict_by_the_list'] == OWN) == (row['the_file_lies_within_the_trading_dates'] == 'yes'))}"
          f" | and exactly where the answered row lies within them {sum(1 for row in first_pairs if (row['verdict_by_the_list'] == OWN) == (row['the_answered_row_lies_within_the_trading_dates'] == 'yes'))}"
          f" | verdicts {dict(Counter(row['verdict_by_the_list'] for row in first_pairs))}")
    print(f"test 2 | rows of the key with trading dates whose own row was found in the list: largest difference of a date in days, counted | {dict(sorted(Counter(own_day_differences).items()))}")
    faulty = [row for row in pair_rows if row["gets_rows_now"] == "yes" and row["counts_if_only_a_company_s_own_row_counts"] == "no"]
    print(f"test 2 | pairs that get rows now from a file that is not the company's own {len(faulty)} | their months {sum(row['months_now'] for row in faulty)} | companies {len({row['company_number'] for row in faulty})}"
          f" | training side {len({row['company_number'] for row in faulty if row['side'] == 'training'})} | test side {len({row['company_number'] for row in faulty if row['side'] == 'test'})}")
    for row in faulty:
        print(f"test 2 | gets rows that are not its own | {row['symbol']} | {row['provider']} | company {row['company_number']} {row['company_name']} | side {row['side']} | key: {row['rows_of_the_key']} | own rows in the list: {row['own_rows_in_the_list'] or 'none'} | answered row: {row['answered_row'] or 'no list'}"
              f" | file {row['first_date_in_the_file']} to {row['last_date_in_the_file']} | verdict by the list {row['verdict_by_the_list'] or 'no list'} | months {row['months_now']} | the answered row is the own row of: {row['other_covered_companies_whose_own_row_the_answered_row_is'] or 'no covered company'}"
              f" | asked for company {row['asked_for_company']} at {row['asked_at']} by {row['asked_by']}")
    unclear = [row for row in pair_rows if row["gets_rows_now"] == "yes" and row["has_a_current_row_of_the_key"] == "yes" and row["provider"] == "Tiingo" and row["answered_row"] and days_between(row["answered_row"][14:24], latest) > OPEN_DAYS]
    for row in unclear:
        print(f"test 2 | a current symbol whose answered row has ended | {row['symbol']} | company {row['company_number']} {row['company_name']} | answered row: {row['answered_row']} | rows of the list {row['rows_of_the_list_for_the_symbol']} | verdict by the list {row['verdict_by_the_list']} | months {row['months_now']}")

    # ---------------------------------------------------------------- what each rule leaves in the price table
    rule_rows = []
    for name, column in (("as now: the dates of the file share a day with the company's trading dates in the key", "months_now"), ("only a company's own row counts", "months_if_only_a_company_s_own_row_counts"),
                         ("only a company's own row counts, and only current symbols (no ended stock tied by its name)", "months_if_only_current_symbols_count")):
        kept = [row for row in pair_rows if row[column] > 0]
        firms = {row["company_number"] for row in kept}
        ended_only = {number for number in firms if all(row["has_a_current_row_of_the_key"] == "no" for row in kept if row["company_number"] == number)}
        rule_rows.append({"rule": name, "pairs_with_rows": len(kept), "companies_with_rows": len(firms), "of_them_training_side": len({row["company_number"] for row in kept if row["side"] == "training"}), "of_them_test_side": len({row["company_number"] for row in kept if row["side"] == "test"}),
                          "of_them_with_ended_symbols_only": len(ended_only), "months_of_prices": sum(row[column] for row in kept), "pairs_that_lose_their_rows": sum(1 for row in pair_rows if row["months_now"] > 0 and row[column] == 0),
                          "companies_that_lose_all_rows": len({row["company_number"] for row in pair_rows if row["months_now"] > 0} - firms), "months_that_leave": sum(row["months_now"] - row[column] for row in pair_rows)})
        print("rules | " + " | ".join(f"{key_name} {value}" for key_name, value in rule_rows[-1].items()))

    # ---------------------------------------------------------------- test 3: the fetch by the queue of the keyed draw
    fetched = {row["symbol"].upper() for row in log if START_OF_THE_DRAW <= float(row["moment"]) < END_OF_THE_DAY}
    queue_rows = []
    for line in table(QUEUE_COPY):
        for symbol in [text.strip().upper() for text in line["symbols_to_fetch"].split(",") if text.strip()]:
            key_rows, rows = key[(line["company_number"], symbol)], listed.get(symbol, [])
            answered = answered_row(rows)
            within = lies_within(span_of(answered), key_rows)
            by_list = verdict_by_the_list(key_rows, rows, latest)
            use = USE_OWN if by_list == OWN else USE_UNCLEAR if by_list == UNCLEAR else (USE_OTHER if holders[symbol] - {line["company_number"]} else USE_NOBODY)
            queue_rows.append({"rank": line["rank"], "company_number": line["company_number"], "side": line["side"], "listing": line["listing"], "symbol": symbol, "in_the_stretch_planned": line["in_the_stretch_planned"],
                               "fetched_on_2026-11-30": "yes" if symbol in fetched else "no", "the_row_that_the_price_tool_looks_at_is_the_answered_row": "yes" if stock_row_of_the_tool(rows) == answered else "no",
                               "the_answered_row_shares_a_day_with_the_trading_dates": "yes" if answered and tool.holds_the_company(span_of(answered), [trading_dates(key_row) for key_row in key_rows]) else "no",
                               "the_answered_row_lies_within_the_trading_dates": "yes" if within else "no", "verdict_by_the_list": by_list, "the_request_is": use,
                               "rows_of_the_key": "; ".join(f"{key_row['state']}, {key_row['first_trading_date'] or 'no date'} to {key_row['last_trading_date'] or 'no date'}" for key_row in key_rows),
                               "answered_row": f"{answered[0]} to {answered[1]}, {answered[2]}, {answered[3]}" if answered else ""})

    def counted(rows: list[dict], label: str) -> dict:
        by_symbol: dict[str, str] = {}
        for row in rows:
            if by_symbol.get(row["symbol"]) != USE_OWN:
                by_symbol[row["symbol"]] = row["the_request_is"]
        firms = {row["company_number"] for row in rows}
        without_own = firms - {row["company_number"] for row in rows if row["the_request_is"] == USE_OWN}
        return {"part_of_the_queue": label, "companies": len(firms), "pairs_of_company_and_symbol": len(rows), "different_symbols": len(by_symbol), "symbols_of_use_to_the_company_asked_for": sum(1 for use in by_symbol.values() if use == USE_OWN),
                "symbols_of_use_to_another_company_only": sum(1 for use in by_symbol.values() if use == USE_OTHER), "symbols_that_cannot_be_told": sum(1 for use in by_symbol.values() if use == USE_UNCLEAR),
                "symbols_of_use_to_nobody": sum(1 for use in by_symbol.values() if use == USE_NOBODY),
                "companies_none_of_whose_symbols_is_their_own": len(without_own), "of_them_with_an_ended_listing": len({row["company_number"] for row in rows if row["company_number"] in without_own and row["listing"] == "ended stock only"}),
                "of_them_training_side": len({row["company_number"] for row in rows if row["company_number"] in without_own and row["side"] == "training"})}

    in_stretch = [row for row in queue_rows if row["in_the_stretch_planned"] == "yes"]
    summaries = [counted(queue_rows, "the whole queue of the draw as written at 13:40 on 2026-11-30"), counted(in_stretch, "the stretch planned (568 symbols)"),
                 counted([row for row in in_stretch if row["fetched_on_2026-11-30"] == "yes"], "of the stretch: fetched on 2026-11-30"), counted([row for row in in_stretch if row["fetched_on_2026-11-30"] == "no"], "of the stretch: left for the run of 2026-12-01")]
    for summary in summaries:
        print("test 3 | " + " | ".join(f"{key_name} {value}" for key_name, value in summary.items()))
    not_own = [row for row in queue_rows if row["verdict_by_the_list"] not in (OWN, UNCLEAR)]
    print(f"test 3 | pairs of the whole queue {len(queue_rows)} | the verdict by the list is own exactly where the answered row lies within the trading dates {sum(1 for row in queue_rows if (row['verdict_by_the_list'] == OWN) == (row['the_answered_row_lies_within_the_trading_dates'] == 'yes'))}"
          f" | verdicts by the list {dict(Counter(row['verdict_by_the_list'] for row in queue_rows))} | pairs whose answered row is not the row that the price tool looks at {sum(1 for row in queue_rows if row['the_row_that_the_price_tool_looks_at_is_the_answered_row'] == 'no')}"
          f" | kinds of the answered rows {dict(Counter(row['answered_row'].split(', ')[-1] for row in queue_rows))}")
    print(f"test 3 | pairs of the whole queue that are not the company's own {len(not_own)} | of them: the answered row shares a day with the company's trading dates, so the price tool's test would give the company rows from the file {sum(1 for row in not_own if row['the_answered_row_shares_a_day_with_the_trading_dates'] == 'yes')}"
          f" | it shares no day, so the file would be counted for nobody or for another company {sum(1 for row in not_own if row['the_answered_row_shares_a_day_with_the_trading_dates'] == 'no')}"
          f" | of the pairs not the company's own, those whose answered row lies within the trading dates all the same {sum(1 for row in not_own if row['the_answered_row_lies_within_the_trading_dates'] == 'yes')}")
    for row in queue_rows:
        if (row["verdict_by_the_list"] == OWN) != (row["the_answered_row_lies_within_the_trading_dates"] == "yes"):
            print(f"test 3 | the two ways of judging differ | rank {row['rank']} | company {row['company_number']} | {row['symbol']} | key: {row['rows_of_the_key']} | answered row: {row['answered_row']} | verdict by the list {row['verdict_by_the_list']} | lies within {row['the_answered_row_lies_within_the_trading_dates']}")
    for row in in_stretch:
        if row["the_request_is"] != USE_OWN:
            print(f"test 3 | in the stretch planned and not the asked company's own | fetched on 2026-11-30: {row['fetched_on_2026-11-30']} | rank {row['rank']} | company {row['company_number']} {companies.get(row['company_number'], {}).get('latest_name', '')} | {row['symbol']} | key: {row['rows_of_the_key']} | answered row: {row['answered_row']} | {row['the_request_is']}")

    # ---------------------------------------------------------------- test 4: the covered companies that the price tool counts as served
    served = [company for company in covered if company["at_provider"]]
    truly = [company for company in served if any(company["id"] in holders[symbol] for symbol in company["at_provider"])]
    truly_ids = {company["id"] for company in truly}
    lost = [company for company in served if company["id"] not in truly_ids]
    print(f"test 4 | covered companies {len(covered)} | counted as served by the price tool {len(served)} | of them with a symbol whose answered row is their own {len(truly)} | without one {len(lost)} | of those: ended stock only {sum(1 for company in lost if company['listing'] == 'ended stock only')}"
          f" | training side {sum(1 for company in lost if company['side'] == 'training')} | test side {sum(1 for company in lost if company['side'] == 'test')} | with a fiscal year beside a listed price {sum(1 for company in lost if company['periods'] > 0)}"
          f" | served companies with an ended stock only {sum(1 for company in served if company['listing'] == 'ended stock only')} | of them with a symbol whose answered row is their own {sum(1 for company in truly if company['listing'] == 'ended stock only')}")
    served_rows = [{"company_number": company["id"], "company_name": companies.get(company["id"], {}).get("latest_name", ""), "side": company["side"], "home_economy": company["home_economy"], "listing": company["listing"],
                    "fiscal_years_with_profit_and_a_listed_price": company["periods"], "symbols_that_the_price_tool_counts_as_served": ", ".join(company["at_provider"]),
                    "rows_of_the_key_and_answered_rows": " || ".join(f"{symbol}: key " + "; ".join(f"{key_row['state']}, {key_row['first_trading_date'] or 'no date'} to {key_row['last_trading_date'] or 'no date'}" for key_row in key[(company["id"], symbol)])
                                                                    + (lambda row: f"; answered row {row[0]} to {row[1]}, {row[2]}, {row[3]}" if row else "; not in the list of all rows")(answered_row(listed.get(symbol, []))) for symbol in company["at_provider"])}
                   for company in lost]

    # ---------------------------------------------------------------- test 5: current symbols, the exchange
    sec = json.loads(SEC_LIST.read_text(encoding="utf-8"))
    position = {name: index for index, name in enumerate(sec["fields"])}
    sec_exchange = {(str(row[position["cik"]]), str(row[position["ticker"]]).upper()): str(row[position["exchange"]] or "") for row in sec["data"]}
    current_pairs = [row for row in pair_rows if row["provider"] == "Tiingo" and row["has_a_current_row_of_the_key"] == "yes" and row["answered_row"]]
    differ = []
    for row in current_pairs:
        ours, theirs = exchange_family(sec_exchange.get((row["company_number"], row["symbol"]), "")), exchange_family(answered_row(listed[row["symbol"]])[2])
        if ours != theirs:
            differ.append((row["symbol"], row["company_number"], ours, theirs))
    print(f"test 5 | pairs of the first provider with a current row of the key {len(current_pairs)} | the exchange of the SEC's list is that of the answered row {len(current_pairs) - len(differ)} | it differs {len(differ)} | "
          + " | ".join(f"{ours} in the SEC's list, {theirs} in the provider's: {count}" for (ours, theirs), count in sorted(Counter((ours, theirs) for _symbol, _number, ours, theirs in differ).items())))
    back = Counter()
    for company in covered:
        for symbol in company["current_symbols"]:
            rows = listed.get(symbol, [])
            if not rows:
                back["not in the list"] += 1
                continue
            days = days_between(answered_row(rows)[1], latest)
            back[("0 to 31 days" if days <= OPEN_DAYS else "32 days or more") + (", one row in the list" if len(rows) == 1 else ", two or more rows")] += 1
    print("test 5 | current symbols of the covered companies: days from the last date of the answered row to the latest date of the list | " + " | ".join(f"{band}: {count}" for band, count in sorted(back.items())))

    write_table(HERE / "files - which row of the provider's list each price file holds.tsv", file_rows, arguments.overwrite)
    write_table(HERE / "pairs - whose prices each pair of company and symbol holds.tsv", pair_rows, arguments.overwrite)
    write_table(HERE / "rules - what each rule leaves in the price table.tsv", rule_rows, arguments.overwrite)
    write_table(HERE / "queue of the draw - what each request can bring.tsv", queue_rows, arguments.overwrite)
    write_table(HERE / "queue of the draw - counts.tsv", summaries, arguments.overwrite)
    write_table(HERE / "covered companies that the price tool counts as served and that have no symbol of their own at the first provider.tsv", served_rows, arguments.overwrite)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run")
    run.add_argument("--overwrite", action="store_true", help="replace this program's own tables")
    return command_run(parser.parse_args())


if __name__ == "__main__":
    sys.exit(main())
