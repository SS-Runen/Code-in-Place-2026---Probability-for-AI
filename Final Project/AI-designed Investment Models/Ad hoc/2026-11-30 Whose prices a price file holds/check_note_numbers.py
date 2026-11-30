#!/usr/bin/env python3
"""Checks the numbers of `note (written by the AI, 2026-11-30).md` of this folder against the tables and the printed output of `whose_prices.py`, and computes the two central results anew with lines of its own.

Written by the AI (Claude Fable 5.2) on 2026-11-30 (the student's rule on numeric checks, decision record, entry 20; the order for the analysis is entry 444).
  Rows of the note's tables are built here from the program's tables and must stand in the note word for word.
  Other numbers are read from the printed output of the run of 16:38 or counted from the program's tables; each check names the text that must stand in the note.
  Computed anew here, without the program's functions:
      A  for every price file of the first provider that holds prices: whether its first and last date fit the row of the provider's list with the latest last date (this script reads the list and the files itself);
      B  for every pair of the copy of the pairs table: whether the file is the company's own, by this script's own short rule (first provider: for a row of the key with trading dates, the row of the list with the latest last date must have exactly those two dates,
         a row of the key without trading dates always counts; second provider: the file must begin no earlier than 31 days before the first trading date and end no later than 31 days after the last one). The pairs that get rows now and are not the company's own must be the nine of the note.
`--print-rows` prints the rows built here and checks nothing. `--plant-error NAME` makes the stated value of that check wrong; `--plant-error-in-rows` raises the last digit of every built row by one, so that every row must be missing.
It reads tables and price files and writes nothing. Bounds: the provider's list (about 110,000 rows) is read once into tuples; price files are read one at a time for their first and last date. Output: one labelled line per check. Exit code 1 if a check fails.
"""
from __future__ import annotations

import csv
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
NOTE_PATH = HERE / "note (written by the AI, 2026-11-30).md"
NOTE = NOTE_PATH.read_text(encoding="utf-8") if NOTE_PATH.is_file() else ""
RUN = (HERE / "run of 2026-11-30 16.38 (output of the program).txt").read_text(encoding="utf-8").splitlines()
PROVIDER_LIST = VARIANT / "Data downloads" / "Tiingo" / "supported_tickers.zip (unpacked)" / "supported_tickers.csv"
KEY_TABLE = VARIANT / "Processed data" / "Ticker to company key" / "key.tsv"
PAIRS_COPY = HERE / "price files by company and symbol as built at 15.50 on 2026-11-30 (copy; the table is built anew after every fetch).tsv"
PLANT = sys.argv[sys.argv.index("--plant-error") + 1] if "--plant-error" in sys.argv else ""
PLANT_ROWS = "--plant-error-in-rows" in sys.argv
PRINT_ROWS = "--print-rows" in sys.argv
results = []
rows_expected: list[tuple[str, str]] = []


def table(path: Path, delimiter: str = "\t") -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter=delimiter))


def check(name: str, stated, found, in_note: str | list[str] = "", source: str = "computed here") -> None:
    if name == PLANT:
        stated = stated + 1 if isinstance(stated, (int, float)) else str(stated) + " (planted)"
    texts = [in_note] if isinstance(in_note, str) else in_note
    missing = [text for text in texts if text and text not in NOTE]
    results.append((name, stated, found, stated == found and not missing, source, missing))


def table_row(which: str, cells: list) -> None:
    rows_expected.append((which, "| " + " | ".join(str(cell) for cell in cells) + " |"))


def thousands(text) -> str:
    return f"{int(text):,}"


def printed(start: str) -> str:
    return next(line for line in RUN if line.startswith(start))


def number(line: str, label: str) -> int:
    return int(re.search(re.escape(label) + r" (\d+)", line).group(1))


def days(first: str, second: str) -> int:
    return (date.fromisoformat(second) - date.fromisoformat(first)).days


# ---------------------------------------------------------------- the rows of the note's tables
pairs = table(HERE / "pairs - whose prices each pair of company and symbol holds.tsv")
PROVIDER_NAMES = {"Tiingo": "first", "Alpha Vantage": "second"}
not_own = [line for line in pairs if line["gets_rows_now"] == "yes" and line["counts_if_only_a_company_s_own_row_counts"] == "no"]
for line in sorted(not_own, key=lambda item: item["symbol"]):
    holder = line["other_covered_companies_whose_own_row_the_answered_row_is"]
    kind = line["answered_row"].split(", ")[-1] if line["answered_row"] else ""
    whose = f"company {holder}" if holder else ("a fund, by the provider's list" if kind == "ETF" else "a stock that the files on disk do not name")
    trading = re.search(r"(\d{4}-\d{2}-\d{2}) to (\d{4}-\d{2}-\d{2})", line["rows_of_the_key"])
    table_row("the pairs that get rows which are not their own", [line["symbol"], PROVIDER_NAMES[line["provider"]], f"{line['company_number']} {line['company_name']}", line["side"], f"{trading.group(1)} to {trading.group(2)}", f"{line['first_date_in_the_file']} to {line['last_date_in_the_file']}",
                                                                 whose, line["months_now"], f"{line['asked_at'][:16]}, by {line['asked_by']}"])
for line in table(HERE / "rules - what each rule leaves in the price table.tsv"):
    table_row("what each rule leaves in the price table", [line["rule"], line["pairs_with_rows"], line["companies_with_rows"], f"{line['of_them_training_side']} and {line['of_them_test_side']}", line["of_them_with_ended_symbols_only"], thousands(line["months_of_prices"]),
                                                          line["companies_that_lose_all_rows"], thousands(line["months_that_leave"])])
for line in table(HERE / "queue of the draw - counts.tsv"):
    table_row("what the requests of the queue of the draw can bring", [line["part_of_the_queue"], thousands(line["different_symbols"]), thousands(line["symbols_of_use_to_the_company_asked_for"]), line["symbols_of_use_to_another_company_only"], line["symbols_that_cannot_be_told"],
                                                                      line["symbols_of_use_to_nobody"], line["companies_none_of_whose_symbols_is_their_own"], line["of_them_with_an_ended_listing"]])
queue = table(HERE / "queue of the draw - what each request can bring.tsv")
names = {line["company_number"]: line["latest_name"] for line in table(VARIANT / "Processed data" / "Company list" / "companies.tsv")}
in_stretch_not_own = [line for line in queue if line["in_the_stretch_planned"] == "yes" and line["the_request_is"] != "of use to the company asked for"]
for line in in_stretch_not_own:
    table_row("requests of the stretch that are not the asked company's own", [line["rank"], line["symbol"], f"{line['company_number']} {names.get(line['company_number'], '')}", line["rows_of_the_key"].replace("ended, ", ""), line["answered_row"], line["the_request_is"],
                                                                              "yes" if line["the_answered_row_shares_a_day_with_the_trading_dates"] == "yes" else "no", "fetched on 2026-11-30" if line["fetched_on_2026-11-30"] == "yes" else "left for 2026-12-01"])

# ---------------------------------------------------------------- numbers read from the printed output of the run of 16:38
line = printed("provider's list |")
check("the provider's list: symbols; rows; symbols with two or more rows; latest last date", (107002, 109422, 2323, "2026-11-24"), (number(line, "symbols"), number(line, "| rows"), number(line, "two or more rows"), re.search(r"latest last date (\S+)", line).group(1)),
      ["109,422 rows", "107,002 symbols", "2,323 symbols", "2026-11-24"], "printed output")
line = printed("test 1 | files of the first provider")
check("test 1: files of the first provider; with a row of prices; that fit the answered row; where the list has one row; where it has two or more", (500, 498, 498, 465, 33),
      (number(line, "files of the first provider"), number(line, "with a row of prices"), number(line, "the answered row:"), number(line, "has one row"), number(line, "two or more")), ["498 of the 498", "465", "33 symbols"], "printed output")
line = printed("test 1 | among the files that fit")
check("test 1: largest number of days from the row's first date to the first row of prices; largest from the row's last date to the last row of prices; files of the second provider", (30, 30, 49),
      (int(re.search(r"first row of prices, smallest \d+ and largest (\d+)", line).group(1)), int(re.search(r"last row of prices, smallest \d+ and largest (\d+)", line).group(1)), number(line, "files of the second provider")), ["at most 30 days", "49 files"], "printed output")
line = printed("test 2 | pairs in the copy")
check("test 2: pairs; rows of the price table; pairs whose months differ from the rows of the price table", (559, 64632, 0), (number(line, "pairs in the copy of the pairs table"), number(line, "rows of the price table"), number(line, "differ from the rows of the price table")), ["559 pairs", "64,632"], "printed output")
line = printed("test 2 | pairs of the first provider with a file")
check("test 2: pairs of the first provider with a file that holds prices; where both ways of judging agree (file; answered row); verdict own; verdict another holder's", (507, 507, 507, 491, 16),
      (number(line, "holds prices"), number(line, "file lies within the trading dates"), number(line, "answered row lies within them"), int(re.search(r"'own': (\d+)", line).group(1)), int(re.search(r"\"another holder's\": (\d+)", line).group(1))),
      ["507 pairs", "all 507", "491", "16 pairs"], "printed output")
line = printed("test 2 | rows of the key with trading dates")
check("test 2: rows of the key with trading dates whose own row was found in the list, by the largest difference of a date in days", "{0: 145}", re.search(r"counted \| (.*)$", line).group(1), "145 of 145", "printed output")
line = printed("test 2 | pairs that get rows now")
check("test 2: pairs that get rows which are not their own; their months; companies; training side; test side", (9, 589, 9, 7, 2), (number(line, "not the company's own"), number(line, "their months"), number(line, "companies"), number(line, "training side"), number(line, "test side")),
      ["9 pairs", "589 months", "7 of the training side and 2 of the test side"], "printed output")
line = printed("test 3 | pairs of the whole queue 9962")
check("test 3: pairs of the whole queue; where both ways of judging agree; verdict another holder's; cannot be told; pairs whose answered row is not the row that the price tool looks at; answered rows that are funds", (9962, 9959, 117, 1, 60, 60),
      (number(line, "pairs of the whole queue"), number(line, "lies within the trading dates"), int(re.search(r"\"another holder's\": (\d+)", line).group(1)), int(re.search(r"'cannot be told': (\d+)", line).group(1)), number(line, "the price tool looks at"), int(re.search(r"'ETF': (\d+)", line).group(1))),
      ["9,962 pairs", "9,959", "117 pairs", "60 pairs"], "printed output")
line = printed("test 3 | pairs of the whole queue that are not")
check("test 3: pairs of the whole queue that are not the company's own; of them the answered row shares a day with the trading dates; shares no day; lies within them all the same", (117, 69, 48, 2),
      (number(line, "not the company's own"), number(line, "rows from the file"), number(line, "for another company"), number(line, "all the same")), ["69 of them", "48"], "printed output")
line = printed("test 4 |")
check("test 4: covered companies; counted as served by the price tool; with a symbol whose answered row is their own; without one; of those with an ended stock only; training side; test side; with a fiscal year beside a listed price; served with an ended stock only; of them with an own row",
      (16171, 8565, 8463, 102, 102, 75, 27, 92, 2692, 2590),
      (number(line, "covered companies"), number(line, "served by the price tool"), number(line, "answered row is their own"), number(line, "without one"), number(line, "of those: ended stock only"), number(line, "training side"), number(line, "test side"), number(line, "listed price"),
       number(line, "served companies with an ended stock only"), int(re.findall(r"answered row is their own (\d+)", line)[1])),
      ["8,565", "8,463", "102 companies", "92 of them", "2,692", "2,590"], "printed output")
line = printed("test 5 | pairs of the first provider")
check("test 5: pairs of the first provider with a current row of the key; the exchange is the same; it differs; of the differing, NYSE against NYSE American or Arca", (372, 359, 13, 8),
      (number(line, "current row of the key"), number(line, "that of the answered row"), number(line, "it differs"), int(re.search(r"NYSE in the SEC's list, NYSE American or Arca in the provider's: (\d+)", line).group(1))), ["372 pairs", "359", "13"], "printed output")
line = printed("test 5 | current symbols of the covered companies")
check("test 5: current symbols of the covered companies whose answered row ended 32 days or more before the latest date of the list: with one row in the list; with two or more; those not in the list", (26, 1, 439),
      (int(re.search(r"32 days or more, one row in the list: (\d+)", line).group(1)), int(re.search(r"32 days or more, two or more rows: (\d+)", line).group(1)), int(re.search(r"not in the list: (\d+)", line).group(1))), ["26", "439"], "printed output")
ended_lines = [line for line in RUN if line.startswith("test 2 | a current symbol whose answered row has ended")]
check("test 2: current symbols with rows whose answered row has ended: the symbols; their months", (["NTZ", "TRLEF", "WSKEF"], [192, 178, 105]), ([line.split(" | ")[2] for line in ended_lines], [number(line, "months") for line in ended_lines]), ["NTZ, TRLEF and WSKEF"], "printed output")

# ---------------------------------------------------------------- counted from the program's tables
by_verdict = Counter((line["provider"], line["verdict_by_the_list"], line["gets_rows_now"]) for line in pairs)
check("pairs of the first provider: own with rows; own without rows; another holder's with rows; another holder's without rows", (488, 3, 8, 8),
      (by_verdict[("Tiingo", "own", "yes")], by_verdict[("Tiingo", "own", "no")], by_verdict[("Tiingo", "another holder's", "yes")], by_verdict[("Tiingo", "another holder's", "no")]), ["488", "8 get rows", "8 get none"], "table")
second = [line for line in pairs if line["provider"] == "Alpha Vantage"]
check("pairs of the second provider; whose file lies within the trading dates; of those with a current row of the key; without one; pairs whose file does not lie within; of those with rows", (52, 48, 47, 1, 4, 1),
      (len(second), sum(1 for line in second if line["the_file_lies_within_the_trading_dates"] == "yes"), sum(1 for line in second if line["the_file_lies_within_the_trading_dates"] == "yes" and line["has_a_current_row_of_the_key"] == "yes"),
       sum(1 for line in second if line["the_file_lies_within_the_trading_dates"] == "yes" and line["has_a_current_row_of_the_key"] == "no"), sum(1 for line in second if line["the_file_lies_within_the_trading_dates"] == "no"),
       sum(1 for line in second if line["the_file_lies_within_the_trading_dates"] == "no" and line["gets_rows_now"] == "yes")), ["52 pairs", "47 current symbols", "TCAP"], "table")
with_holder = [line["symbol"] for line in not_own if line["other_covered_companies_whose_own_row_the_answered_row_is"]]
fund = [line["symbol"] for line in not_own if not line["other_covered_companies_whose_own_row_the_answered_row_is"] and line["answered_row"].endswith("ETF")]
unnamed = [line["symbol"] for line in not_own if not line["other_covered_companies_whose_own_row_the_answered_row_is"] and not line["answered_row"].endswith("ETF")]
check("of the nine pairs: those whose file is the own row of another covered company; the one whose file is a fund's; those whose holder the files do not name; their months in this order", (["AMTD", "DCM", "ECHO", "HCC", "HIVE", "HZN"], ["PULS"], ["CHAA", "CZOOF"], (515, 16, 58)),
      (sorted(with_holder), fund, sorted(unnamed), (sum(int(line["months_now"]) for line in not_own if line["symbol"] in with_holder), sum(int(line["months_now"]) for line in not_own if line["symbol"] in fund), sum(int(line["months_now"]) for line in not_own if line["symbol"] in unnamed))),
      ["515 months", "16 months", "58 months"], "table")
check("share of the months of the price table that are not the company's own, in percent", "0.9", f"{589 / 64632 * 100:.1f}", "0.9 percent")
left = [line for line in in_stretch_not_own if line["fetched_on_2026-11-30"] == "no"]
check("requests of the stretch that are not the asked company's own: all; fetched on 2026-11-30; left; of the left: of use to nobody; of use to another company only; whose answered row shares a day with the trading dates; whose answered row is a fund", (9, 3, 6, 5, 1, 3, 3),
      (len(in_stretch_not_own), len(in_stretch_not_own) - len(left), len(left), sum(1 for line in left if line["the_request_is"] == "of use to nobody"), sum(1 for line in left if line["the_request_is"] == "of use to another company only"),
       sum(1 for line in left if line["the_answered_row_shares_a_day_with_the_trading_dates"] == "yes"), sum(1 for line in left if line["answered_row"].endswith("ETF"))), ["6 of the 425", "5 bring", "1.2 percent"], "table")
check("five requests as a percent of the 425 left", "1.2", f"{5 / 425 * 100:.1f}")

company_list = {line["company_number"]: line for line in table(VARIANT / "Processed data" / "Company list" / "companies.tsv")}
by_symbol = {line["symbol"]: line for line in not_own}
check("three of the nine: the key's last trading date, and the company's last quarter with a report in the SEC's index (ECHO; DCM; HCC)", (("2026-06-23", "2021Q4"), ("2026-10-19", "2017Q2"), ("2017-07-03", "2015Q3")),
      tuple((re.findall(r"\d{4}-\d{2}-\d{2}", by_symbol[symbol]["rows_of_the_key"])[1], company_list[by_symbol[symbol]["company_number"]]["last_quarter"]) for symbol in ("ECHO", "DCM", "HCC")),
      ["2026-06-23 against 2021Q4", "2026-10-19 against 2017Q2", "2017-07-03 against 2015Q3"], "tables")
ended_pairs = {line["symbol"]: line for line in pairs if line["symbol"] in ("NTZ", "TRLEF", "WSKEF")}
days_back = sorted(days(re.findall(r"\d{4}-\d{2}-\d{2}", ended_pairs[symbol]["answered_row"])[1], "2026-11-24") for symbol in ended_pairs)
check("the three current symbols whose answered row has ended: days from its last date to the latest date of the list, smallest and largest; rows of the list for each", (54, 76, ["1", "1", "1"]), (days_back[0], days_back[-1], [ended_pairs[symbol]["rows_of_the_list_for_the_symbol"] for symbol in sorted(ended_pairs)]),
      "between 54 and 76 days", "table")

# ---------------------------------------------------------------- computed anew, A: which row of the list a file holds
listed: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
for line in table(PROVIDER_LIST, ","):
    if line.get("startDate") and line.get("endDate"):
        listed[line["ticker"].upper()].append((line["startDate"], line["endDate"], line["assetType"]))
newest = {symbol: max(rows, key=lambda item: (item[1], item[0])) for symbol, rows in listed.items()}


def first_and_last(path: Path) -> tuple[str, str] | None:
    """First and last date of the rows of a price file that hold a number in the column of adjusted prices; None if there is none."""
    dates = []
    with open(path, encoding="utf-8", newline="") as handle:
        for line in csv.DictReader(handle):
            day, value = (line.get("date") or line.get("timestamp") or "")[:10], line.get("adjClose") or line.get("adjusted close") or ""
            try:
                float(value)
            except ValueError:
                continue
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", day):
                dates.append(day)
    return (min(dates), max(dates)) if dates else None


files = table(HERE / "files - which row of the provider's list each price file holds.tsv")
fits, holds_prices = 0, 0
for line in files:
    if line["provider"] != "Tiingo":
        continue
    span = first_and_last(VARIANT / "Data downloads" / line["file"])
    if span is None:
        continue
    holds_prices += 1
    row = newest[line["symbol"]]
    fits += 0 <= days(max(row[0], "1990-01-01"), span[0]) <= 31 and abs(days(row[1], span[1])) <= 31
check("computed anew, A: files of the first provider that hold prices; of them those whose first and last date fit the row of the list with the latest last date", (498, 498), (holds_prices, fits), "498 of the 498")

# ---------------------------------------------------------------- computed anew, B: the pairs that get rows which are not their own
key: dict[tuple[str, str], list[tuple[str, str]]] = defaultdict(list)
for line in table(KEY_TABLE):
    key[(line["company_number"], line["symbol"].upper())].append(((line["first_trading_date"] or "").strip(), (line["last_trading_date"] or "").strip()))
found_not_own = []
for line in table(PAIRS_COPY):
    months = int(line["months_in_the_window"] or 0)
    if line["file_overlaps_the_key_trading_dates"] == "no" or months == 0:
        continue
    spans = key[(line["company_number"], line["symbol"].upper())]
    if line["provider"] == "Tiingo":
        row = newest[line["symbol"].upper()]
        own = any(not first or (row[0], row[1]) == (first, last) for first, last in spans)
    else:
        own = any(not first or (days(line["first_date_in_the_file"], first) <= 31 and days(last, line["last_date_in_the_file"]) <= 31) for first, last in spans)
    if not own:
        found_not_own.append((line["symbol"], line["company_number"], months))
check("computed anew, B: the pairs that get rows now and are not the company's own (symbol, company number, months), against those of the program's table", sorted((line["symbol"], line["company_number"], int(line["months_now"])) for line in not_own), sorted(found_not_own))
check("computed anew, B: their number and their months", (9, 589), (len(found_not_own), sum(months for _symbol, _number, months in found_not_own)))

# ---------------------------------------------------------------- quoted words
quoted = re.findall("“([^”]*)”", NOTE)
evidence = " ".join((VARIANT / "Log evidence" / "Your messages word for word (2026-11-30, thirty-fifth copy, transcript beginning 97b6682f).md").read_text(encoding="utf-8").split())
record = " ".join((VARIANT / "AI use and decision record.md").read_text(encoding="utf-8").split())
check("passages in curly quotation marks in the note; those of them that stand word for word in the copy of the student's messages or in the decision record", (len(quoted), len(quoted)),
      (len(quoted), sum(1 for passage in quoted if " ".join(passage.split()) in evidence or " ".join(passage.split()) in record)))

if PRINT_ROWS:
    before = ""
    for which, text in rows_expected:
        if which != before:
            print(f"\n[{which}]")
            before = which
        print(text)
    sys.exit(0)

for which, text in rows_expected:
    wanted = re.sub(r"(\d)(?=\D*$)", lambda match: str((int(match.group(1)) + 1) % 10), text, count=1) if PLANT_ROWS else text
    results.append((f"row of the note's table \"{which}\": {text[:70]}", "stands in the note", "stands in the note" if wanted in NOTE else "missing", wanted in NOTE, "table", [] if wanted in NOTE else [wanted]))

failed = 0
for name, stated, found, passed, source, missing in results:
    failed += not passed
    print(f"{'pass' if passed else 'FAIL'} | {source} | {name} | stated {stated} | found {found}" + (f" | not in the note: {missing}" if missing else ""))
print(f"checks {len(results)} | failed {failed} | table rows among them {len(rows_expected)} | note {NOTE_PATH.name}")
sys.exit(1 if failed else 0)
