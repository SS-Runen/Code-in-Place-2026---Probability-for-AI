#!/usr/bin/env python3
"""Checks the item values (stage 6) and the tables of measures (stage 14) against the tables and files they were built from. Written by the AI (Claude Fable 5.2) on 2026-11-27.

It loads neither `General tools/find_item_values.py` nor `General tools/build_measure_tables.py`: every number is counted or worked out here anew.
  K01 to K04  counts: rows of the item values against their record; every covered company stands in exactly one of the two company tables; the companies of the text table are the covered companies whose data path is the report text
  K05         for a keyed sample of rows of the company table (about one in 256): C13 to C16 worked out anew from the profit table and the item values
  K06         one company and year against the AI's memory of the printed annual report (Apple, fiscal year 2023, in millions of dollars): an anchor from outside the files, marked as memory
  K07         for a keyed sample of rows of the price table: P02 over 12 months worked out anew from the provider's file
  K08         no row of the price table lies outside the months 2009-12 to 2025-11
  K09         three values of the economy table against the downloaded files (BEA, BIS)
  K10         three values of the IMF's series in the economy table against the IMF's files, read with patterns of text and not with the project's reader (added 2026-11-30)
  K11         no row of the IMF's column of E01 lies after the year that the IMF's file names as the economy's latest actual year (later years are projections), and the column has every covered economy (40 until the coverage was widened on 2026-11-30, 64 since)
  K12         the debt measures in columns: a source and a frequency keep their own column (added 2026-11-30)
  K13         whose prices a file holds (added 2026-11-30 for the student's rule of entry 446: only a company's own row counts): for every pair of company and symbol of the pairs table, worked out here anew from the first provider's list of symbols and the key
              whether the file is the company's own; no pair that is not may have a row in the price table or a month in the pairs table, and the mark that the builder wrote for the pair must say the same
  K14         the nine pairs that held another holder's prices on 2026-11-30 (`Ad hoc/2026-11-30 Whose prices a price file holds/note (written by the AI, 2026-11-30).md`): all nine stand in the pairs table and none has a row in the price table
`--plant-error K05` makes the recounted value of that id wrong, to show that the check can fail. Output: one labelled line per id. Exit code 1 if a check fails.
"""
import csv
import datetime as dt
import gzip
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
PLANT = sys.argv[sys.argv.index("--plant-error") + 1] if "--plant-error" in sys.argv else ""
TABLES = PROJECT / "Processed data" / "Tables of measures"
ITEMS = PROJECT / "Processed data" / "Company item values"
DOWNLOADS = PROJECT / "Data downloads"


def table(path: Path, delimiter: str = "\t"):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle, delimiter=delimiter)


def keyed(text: str, prefix: str) -> bool:
    return hashlib.sha256(text.encode("utf-8")).hexdigest().startswith(prefix)


def number(text: str):
    return float(text) if text != "" else None


def close(first, second, tolerance: float = 5e-7) -> bool:
    return (first is None and second is None) or (first is not None and second is not None and abs(first - second) <= tolerance * max(1.0, abs(first), abs(second)) + 0.006)


covered = {row["company_number"]: row for row in table(PROJECT / "Processed data" / "Collection coverage" / "companies.tsv") if row["covered"] == "yes"}
wide = list(table(TABLES / "company measures by fiscal year.tsv"))
text_companies = {row["company_number"] for row in table(TABLES / "company measures from report text.tsv")}
wide_companies = {row["company_number"] for row in wide}
sample = {(row["company_number"], row["fiscal_year_end"]): row for row in wide if keyed(row["company_number"] + " " + row["fiscal_year_end"], "00")}
found: dict[tuple, dict] = defaultdict(dict)
item_rows = 0
for row in table(ITEMS / "item values by company and fiscal year.tsv.gz"):
    item_rows += 1
    key = (row["company_number"], row["fiscal_year_end"])
    if key in sample and row["item"] in ("C02", "C03", "C04", "C07"):
        found[key][row["item"]] = (float(row["value"]), row["unit"])
for row in table(PROJECT / "Processed data" / "Company profit" / "profit by company and year.tsv"):
    key = (row["company_number"], row["fiscal_year_end"])
    if key in sample:
        found[key]["C01"] = (float(row["profit"]), row["unit"])


def of_two(items: dict, first: str, second: str, combine):
    if first not in items or second not in items or items[first][1] != items[second][1]:
        return None
    try:
        return combine(items[first][0], items[second][0])
    except ZeroDivisionError:
        return None


wrong = 0
for key, row in sample.items():
    items = found.get(key, {})
    anew = (of_two(items, "C04", "C07", lambda a, b: a - b), of_two(items, "C01", "C02", lambda a, b: a / b), of_two(items, "C01", "C03", lambda a, b: a / b), of_two(items, "C03", "C02", lambda a, b: a / b))
    stated = (number(row["C13_free_cash_flow"]), number(row["C14_return_on_assets"]), number(row["C15_return_on_equity"]), number(row["C16_equity_against_total_assets"]))
    wrong += not all(close(first, second) for first, second in zip(anew, stated))
apple = next((row for row in wide if row["company_number"] == "320193" and row["fiscal_year_end"] == "2023-09-30"), {})
apple_stated = tuple(round(float(apple.get(column) or 0) / 1e6) for column in ("C01_net_income", "C02_total_assets", "C03_equity", "C04_cash_from_operations", "C05_share_pay", "C06_buybacks", "C07_capital_expenditure", "C11_revenue"))

files = {(row["company_number"], row["symbol"]): row for row in table(TABLES / "price files by company and symbol.tsv")}
price_sample, outside, price_rows = [], 0, 0
pairs_with_rows = set()
for row in table(TABLES / "month-end prices and price changes.tsv.gz"):
    price_rows += 1
    pairs_with_rows.add((row["company_number"], row["symbol"]))
    outside += not "2009-12" <= row["month"] <= "2025-11"
    if row["P02_12m"] != "" and len(price_sample) < 300 and keyed(row["company_number"] + row["symbol"] + row["month"], "0"):
        price_sample.append(row)
adjusted_by_file: dict[str, dict[str, tuple[str, float]]] = {}
price_wrong = 0
for row in price_sample:
    about = files[(row["company_number"], row["symbol"])]
    name = about["provider"] + "/" + about["file"]
    if name not in adjusted_by_file:
        months: dict[str, tuple[str, float]] = {}
        for line in table(DOWNLOADS / about["provider"] / about["file"], ","):
            date, value = (line.get("date") or line.get("timestamp"))[:10], float(line.get("adjClose") or line.get("adjusted close"))
            if date[:7] not in months or date > months[date[:7]][0]:
                months[date[:7]] = (date, value)
        adjusted_by_file[name] = months
    months = adjusted_by_file[name]
    later = f"{int(row['month'][:4]) + 1}-{row['month'][5:7]}"
    price_wrong += not (row["month"] in months and later in months and close(months[later][1] / months[row["month"]][1] - 1, float(row["P02_12m"]), 2e-6))

# K13 and K14: whose prices a file holds, worked out anew. The rule (decision record, entry 446): a pair whose rows of the key all have trading dates keeps its file only if, at the first provider, the row of the provider's list of symbols with the latest last date
# has the two trading dates of one of those rows (to 7 days), or, where there is no such list (the second provider, or a symbol that the list does not hold), the file's dates lie within the trading dates of one of those rows (31 days of slack at each end).
newest_row: dict[str, tuple[str, str]] = {}   # {symbol: (first date, last date)} of the row with the latest last date, of any kind and currency; of two with the same last date, the one that began later
for row in table(DOWNLOADS / "Tiingo" / "supported_tickers.zip (unpacked)" / "supported_tickers.csv", ","):
    if row.get("startDate") and row.get("endDate") and (row["ticker"].upper() not in newest_row or (row["endDate"], row["startDate"]) > (newest_row[row["ticker"].upper()][1], newest_row[row["ticker"].upper()][0])):
        newest_row[row["ticker"].upper()] = (row["startDate"], row["endDate"])
trading_dates: dict[tuple, list[tuple[str, str]]] = defaultdict(list)
for row in table(PROJECT / "Processed data" / "Ticker to company key" / "key.tsv"):
    trading_dates[(row["company_number"], row["symbol"])].append(((row["first_trading_date"] or "").strip(), (row["last_trading_date"] or "").strip()))


def days_from(first: str, second: str) -> int:
    return (dt.date.fromisoformat(second) - dt.date.fromisoformat(first)).days


def own_anew(provider: str, symbol: str, first_date: str, last_date: str, spans: list[tuple[str, str]]) -> bool:
    """Whether a file is the company's own by the rule stated above; a pair with a row of the key that lacks a trading date is not checked and counts as own."""
    if not spans or any(not first or not last for first, last in spans):
        return True
    newest = newest_row.get(symbol.upper()) if provider == "Tiingo" else None
    if newest is not None:
        return any(abs(days_from(first, newest[0])) <= 7 and abs(days_from(last, newest[1])) <= 7 for first, last in spans)
    return any(days_from(first_date, first) <= 31 and days_from(last, last_date) <= 31 for first, last in spans)


not_own_pairs = {pair for pair, about in files.items() if not own_anew(about["provider"], pair[1], about["first_date_in_the_file"], about["last_date_in_the_file"], trading_dates.get(pair, []))}
own_faults = (len(not_own_pairs & pairs_with_rows), sum(1 for pair in not_own_pairs if int(files[pair]["months_in_the_window"] or 0) > 0), sum(1 for pair, about in files.items() if (pair in not_own_pairs) != about["the_file_is_the_company_s_own"].startswith("no:")))
NINE = (("1173431", "AMTD"), ("1838293", "CHAA"), ("1859639", "CZOOF"), ("1166141", "DCM"), ("1426945", "ECHO"), ("888919", "HCC"), ("1372414", "HIVE"), ("1637655", "HZN"), ("96763", "PULS"))


def imf_text(pattern: str) -> str:
    return next((DOWNLOADS / "IMF").glob(pattern)).read_text(encoding="utf-8")


def imf_value(text: str, attributes: dict[str, str], period: str):
    """The value of one period of the series of an IMF file whose series line carries all the attributes given; None if there is no such series or period. Read with patterns of text."""
    for match in re.finditer(r"<Series ([^>]*?)(/>|>(.*?)</Series>)", text, re.S):
        if all(f'{key}="{value}"' in match.group(1) for key, value in attributes.items()):
            found = re.search(rf'<Obs TIME_PERIOD="{re.escape(period)}" OBS_VALUE="([^"]+)"', match.group(3) or "")
            return float(found.group(1)) if found else None
    return None


wanted = {("E03", "US", "A067RX", "2019-12"): None, ("E01", "US", "total credit, US", "2019-Q4"): None, ("E05", "US", "LB000003", "2019-Q4"): None,
          ("E01", "US", "GGXWDG_NGDP", "2019"): None, ("E02", "DE", "F3T4_PS_POGDP_PT", "2019"): None, ("E05", "RU", "B1GQ.Q.NSA.XDC", "2019-Q4"): None}
weo_text = imf_text("WEO general government gross debt as a share of GDP_ all areas_ by the year (*.xml")
latest_actual = {}  # {area: the latest actual year of the file}; a fiscal year written FY2024/25 counts as its first year (2024), so that a projection can never count as actual
for group in re.finditer(r'<Group\b((?:[^>"]|"[^"]*")*)>', weo_text):
    area, stated = re.search(r'\bCOUNTRY="(\w+)"', group.group(1)), re.search(r'\bLATEST_ACTUAL_ANNUAL_DATA="[^"0-9]*(\d{4})', group.group(1))
    if area and stated:
        latest_actual[area.group(1)] = stated.group(1)
after_latest, imf_debt_economies = 0, set()
for row in table(TABLES / "economy measures.tsv"):
    key = (row["measure"], row["economy"], row["series"], row["period"])
    if key in wanted:
        wanted[key] = float(row["value"])
    if row["measure"] == "E01" and row["source"] == "IMF":
        imf_debt_economies.add(row["economy"])
        after_latest += row["period"] > latest_actual.get(row["area_code_of_the_source"], "")
imf_in_table = (wanted[("E01", "US", "GGXWDG_NGDP", "2019")], wanted[("E02", "DE", "F3T4_PS_POGDP_PT", "2019")], wanted[("E05", "RU", "B1GQ.Q.NSA.XDC", "2019-Q4")])
imf_in_files = (imf_value(weo_text, {"COUNTRY": "USA", "INDICATOR": "GGXWDG_NGDP"}, "2019"),
                imf_value(imf_text("Global Debt Database_ all series_ all areas_ by the year (*.xml"), {"COUNTRY": "DEU", "INDICATOR": "F3T4_PS_POGDP_PT"}, "2019"),
                imf_value(imf_text("quarterly accounts_ all areas_ GDP and household consumption (*.xml"), {"COUNTRY": "RUS", "INDICATOR": "B1GQ", "PRICE_TYPE": "Q", "S_ADJUSTMENT": "NSA", "TYPE_OF_TRANSFORMATION": "XDC"}, "2019-Q4"))
raw = {}
for name, code, period in (("NipaDataM.txt", "A067RX", "2019M12"), ("NipaDataQ.txt", "LB000003", "2019Q4")):
    with open(DOWNLOADS / "BEA" / name, encoding="utf-8", newline="") as handle:
        raw[code] = next(float(cells[2].replace(",", "")) for cells in csv.reader(handle) if len(cells) == 3 and cells[0] == code and cells[1] == period)
raw["BIS"] = next(float(row["OBS_VALUE"]) for row in table(DOWNLOADS / "BIS" / "total credit_ general government nominal_ all countries.csv", ",") if row["BORROWERS_CTY"] == "US" and row["TIME_PERIOD"] == "2019-Q4")
# K12 (added 2026-11-30 for the student's rule of 10:10, decision record, entry 415): a series that stands in for another keeps its own column, and a yearly series shares no table with a quarterly one
by_quarter, by_year = list(table(TABLES / "debt measures in columns, by the quarter.tsv")), list(table(TABLES / "debt measures in columns, by the year.tsv"))
on_the_imf_series = {row["home_economy"] for row in table(PROJECT / "Processed data" / "Collection coverage" / "economies.tsv") if "IMF" in row.get("debt_series_behind_the_tier", "")}
cell = lambda rows, economy, period, name: next((row[name] for row in rows if row["economy"] == economy and row["period"] == period), "")
column_faults = (sum(1 for name in by_quarter[0] if "IMF" in name or "World Bank" in name) + sum(1 for name in by_year[0] if "BIS" in name) + sum(1 for row in by_quarter if row["economy"] in on_the_imf_series)
                 + (cell(by_year, "US", "2019", "E01 | IMF | by the year") != f"{wanted[('E01', 'US', 'GGXWDG_NGDP', '2019')]:.6f}") + (cell(by_year, "DE", "2019", "E02 | IMF | by the year") != f"{wanted[('E02', 'DE', 'F3T4_PS_POGDP_PT', '2019')]:.6f}")
                 + sum(1 for row in by_year if row["economy"] in on_the_imf_series and "E01 | BIS | by the quarter" in row))
record = json.loads((ITEMS / "record.json").read_text(encoding="utf-8"))
text_path = {number for number, row in covered.items() if row["data_path"] == "report text"}
checks = [
    ("K01", "rows of the item values equal the count of their record", item_rows, record["counts"]["rows written"]),
    ("K02", "every covered company stands in the company table by fiscal year or in the table from report text", len(set(covered) - wide_companies - text_companies), 0),
    ("K03", "no company stands in both, and none that is not covered", (len(wide_companies & text_companies), len((wide_companies | text_companies) - set(covered))), (0, 0)),
    ("K04", "the companies of the table from report text are the covered companies whose data path is the report text", text_companies == text_path, True),
    ("K05", f"C13 to C16 worked out anew for a keyed sample of {len(sample)} rows: rows that differ", wrong, 0),
    ("K06", "Apple, fiscal year 2023, millions of dollars: C01, C02, C03, C04, C05, C06, C07, C11 against the AI's memory of the annual report", apple_stated, (96995, 352583, 62146, 110543, 10833, 77550, 10959, 383285)),
    ("K07", f"P02 over 12 months worked out anew from the provider's file for a keyed sample of {len(price_sample)} rows: rows that differ", price_wrong, 0),
    ("K08", f"rows of the price table ({price_rows}) outside the months 2009-12 to 2025-11", outside, 0),
    ("K09", "economy table against the files: BEA A067RX 2019-12, BIS credit to general government US 2019-Q4, BEA LB000003 2019-Q4", (wanted[("E03", "US", "A067RX", "2019-12")], wanted[("E01", "US", "total credit, US", "2019-Q4")], wanted[("E05", "US", "LB000003", "2019-Q4")]), (raw["A067RX"], raw["BIS"], raw["LB000003"])),
    ("K10", f"IMF series in the economy table against the IMF's files: government debt US 2019, private debt DE 2019, real GDP RU 2019-Q4: in the table {imf_in_table}, in the files {imf_in_files}; all three the same",
     all(close(first, second) for first, second in zip(imf_in_table, imf_in_files)) and None not in imf_in_table, True),
    ("K11", "the IMF's column of E01: rows after the economy's latest actual year in the file, and covered economies in the column (stated: none, and every covered economy of the coverage table)", (after_latest, len(imf_debt_economies)),
     (0, len({row["home_economy"] for row in covered.values()}))),
    ("K12", f"the debt measures in columns: columns of a yearly source in the table by the quarter, columns of the BIS in the table by the year, rows by the quarter for the {len(on_the_imf_series)} economies whose tier rests on the IMF's yearly series, and two cells of the table by the year that differ from the long table: all together",
     column_faults, 0),
    ("K13", f"whose prices a file holds, worked out anew for the {len(files)} pairs of the pairs table ({len(not_own_pairs)} are not the company's own): such pairs with a row in the price table; such pairs with a month in the pairs table; pairs whose mark in the pairs table says otherwise",
     own_faults, (0, 0, 0)),
    ("K14", "the nine pairs that held another holder's prices on 2026-11-30: those that stand in the pairs table, and those of them with a row in the price table", (sum(1 for pair in NINE if pair in files), sum(1 for pair in NINE if pair in pairs_with_rows)), (9, 0)),
]
failed = 0
for identifier, what, counted, stated in checks:
    if identifier == PLANT:
        counted = (not counted) if isinstance(counted, bool) else (counted + 1 if isinstance(counted, (int, float)) else tuple(value + 1 for value in counted))
    ok = counted == stated
    failed += not ok
    print(f"{identifier} | {what} | counted {counted} | stated {stated} | {'pass' if ok else 'FAIL'}")
print(f"checks | {len(checks)} | failed | {failed}")
sys.exit(1 if failed else 0)
