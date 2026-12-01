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
  K14         the nine pairs that held another holder's prices on 2026-11-30 (`Ad hoc/2026-11-30 Whose prices a price file holds/note (written by the AI, 2026-11-30).md`): none has a row in the price table.
              How many of the nine stand in the pairs table is printed and not required: a pair stands there only while its price file is on disk, and the student may delete such a file (changed on 2026-11-30, after the student said so; decision record, entry 448)
  K15 to K20  (added 2026-11-30 for the student's orders of 21:42; decision record, entry 461) the rules of stage 4, 6 and 14 since then, counted here anew from the tables:
              K15  every fiscal year end of the item values is read from one annual report (the cover-page count aside), and holds money values in one unit only
              K16  no fiscal year end that stage 6 left out has a row in the company table, and none has a value in the item values; how many were left out is printed
              K17  no row of the item values holds total assets below zero, equity above total assets, or physical assets (a net tag) above total assets, by more than half a unit of the currency
              K18  no covered company holds money values (profit or items) in more than one currency over its fiscal years
              K19  for the keyed sample of K05: the year of accrual and its days, counted day by day from the first and the last day of the period, and the fiscal year before, searched anew among the company's periods of the profit table
              K20  a covered company that stands in neither company table has had every one of its fiscal year ends left out by stage 6 (K02 states how many such companies there are)
              K05 now also asks that both values of a measure were read from one report, as the builder does since 2026-11-30.
  K21 to K23  (added 2026-12-01 for the student's answers of 07:22; decision record, entry 465) the rules of stage 6 and 6b since then, counted here anew from the tables:
              K15 and K05 changed with them: a value whose note says that stage 6 read it from another filing (an item that the row's report lacks) is no value of a second report of the row; it counts as a value of the row's report.
              K21  the values read from another filing: none names the row's own report; none of a year begins on a day on which no period of the row begins (the profit's period or a year value of the row's report)
              K22  the fiscal year ends whose equity was corrected from the balance sheet of the same report: in the item values their equity is total assets less total liabilities, to half a unit of the currency
              K23  no value of a covered company is set aside in another unit than its row's currency, and no money value of the item values stands in a unit that is no currency (a company with such a value leaves under rule R2, R4 or R5)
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
reports_of: dict[tuple, set] = defaultdict(set)        # (company, fiscal year end) -> the reports its values were read from, the cover-page count aside
money_units_of: dict[tuple, set] = defaultdict(set)    # (company, fiscal year end) -> the units of its money values
currencies_of: dict[str, set] = defaultdict(set)       # company -> the currencies of its money values and profits
balance: dict[tuple, dict] = defaultdict(dict)         # (company, fiscal year end) -> {C02, C03, C12, H03: (value, unit, tag)}
ELSEWHERE = ("read from another annual report that states the same values as the row's report", "read from a filing of another form that states the same values as the row's report")   # the two notes of stage 6, written out here and not imported
elsewhere: dict[tuple, list] = defaultdict(list)       # (company, fiscal year end) -> [(item, report, first day of the period or '')] of the values read from another filing
own_starts: dict[tuple, set] = defaultdict(set)        # (company, fiscal year end) -> the first days of the year values of the row's own report
no_currency_values = 0
GROSS_TAG = "PropertyPlantAndEquipmentGross"
is_money = lambda unit: "/" not in unit and unit not in ("shares", "pure")
is_currency = lambda unit: re.fullmatch(r"[A-Z]{3}", unit) is not None
for row in table(ITEMS / "item values by company and fiscal year.tsv.gz"):
    item_rows += 1
    key = (row["company_number"], row["fiscal_year_end"])
    marked = any(note in row["note"] for note in ELSEWHERE)
    if marked:
        elsewhere[key].append((row["item"], row["report"], row["period_start"]))
    elif row["item"] != "C10_cover_page_count":
        reports_of[key].add(row["report"])
        if row["period_start"]:
            own_starts[key].add(row["period_start"])
    if is_money(row["unit"]):
        money_units_of[key].add(row["unit"])
        no_currency_values += not is_currency(row["unit"])
        if is_currency(row["unit"]):
            currencies_of[row["company_number"]].add(row["unit"])
    if row["item"] in ("C02", "C03", "C12", "H03"):
        balance[key][row["item"]] = (float(row["value"]), row["unit"], row["tag"])
    if key in sample and row["item"] in ("C02", "C03", "C04", "C07"):
        found[key][row["item"]] = (float(row["value"]), row["unit"], row["report"], marked)
periods_of: dict[str, dict[str, str]] = defaultdict(dict)   # company -> {fiscal year end: first day}, for the companies of the sample
profit_start: dict[tuple, str] = {}                         # (company, fiscal year end) -> the first day of the profit's period, for the fiscal year ends with a value read from another filing
sample_companies = {company for company, _end in sample}
for row in table(PROJECT / "Processed data" / "Company profit" / "profit by company and year.tsv"):
    key = (row["company_number"], row["fiscal_year_end"])
    if row["company_number"] in covered and is_currency(row["unit"]):
        currencies_of[row["company_number"]].add(row["unit"])
    if row["company_number"] in sample_companies:
        periods_of[row["company_number"]][row["fiscal_year_end"]] = row["period_start"]
    if key in elsewhere:
        profit_start[key] = row["period_start"]
    if key in sample:
        found[key]["C01"] = (float(row["profit"]), row["unit"], row["report"], False)
outcomes = list(table(ITEMS / "fiscal years corrected or left out.tsv"))
left_out_ends = {(row["company_number"], row["fiscal_year_end"]) for row in outcomes if row["outcome"].startswith("left out")}
corrected_by_another_report = sum(1 for row in outcomes if row["outcome"] == "corrected: the row is read from another annual report")
equity_corrected_ends = {(row["company_number"], row["fiscal_year_end"]) for row in outcomes if row["outcome"].startswith("corrected: the equity")}
equity_faults = sum(1 for key in equity_corrected_ends if not ({"C02", "C03", "H03"} <= set(balance.get(key, {})) and abs(balance[key]["C03"][0] - (balance[key]["C02"][0] - balance[key]["H03"][0])) <= 0.5))
elsewhere_faults = [0, 0]   # values that name the row's own report; values of a year that begin on a day on which no period of the row begins
for key, values in elsewhere.items():
    starts = set(own_starts.get(key, ())) | ({profit_start[key]} if profit_start.get(key) else set())
    for _item, report, start in values:
        elsewhere_faults[0] += report in reports_of.get(key, ())
        if start:
            elsewhere_faults[1] += bool(starts) and start not in starts
            starts = starts or {start}   # a row without a period takes the period of the first year value read for it
set_aside_rows = sum(1 for _row in table(ITEMS / "values in another unit than the row's currency.tsv"))
contradictions = [0, 0, 0]
for key, items in balance.items():
    if "C02" in items:
        assets = items["C02"]
        contradictions[0] += assets[0] < 0
        contradictions[1] += "C03" in items and items["C03"][1] == assets[1] and items["C03"][0] > assets[0] + 0.5
        contradictions[2] += "C12" in items and items["C12"][1] == assets[1] and items["C12"][2] != GROSS_TAG and items["C12"][0] > assets[0] + 0.5


def accrual_day_by_day(first_day: str, last_day: str) -> tuple[str, str]:
    """(the calendar year that holds most days of the period, the number of those days), counted one day at a time; of two years with the same number, the later."""
    day, last, days = dt.date.fromisoformat(first_day), dt.date.fromisoformat(last_day), defaultdict(int)
    while day <= last:
        days[day.year] += 1
        day += dt.timedelta(days=1)
    year = max(days, key=lambda value: (days[value], value))
    return str(year), str(days[year])


def before_anew(periods: dict[str, str], end: str) -> tuple[str, str]:
    """(the fiscal year before, the days between): among the company's other periods that end earlier, the one whose last day lies closest to the day before this period begins, at most 7 days off; of two at the same distance the later."""
    first = dt.date.fromisoformat(periods[end])
    candidates = []
    for other in periods:
        if other < end:
            gap = (first - dt.date.fromisoformat(other)).days - 1
            if abs(gap) <= 7:
                candidates.append((abs(gap), [-ord(letter) for letter in other], other, gap))
    if not candidates:
        return "", ""
    _distance, _order, other, gap = min(candidates)
    return other, str(gap)


period_faults = 0
for (company, end), row in sample.items():
    if row["period_start"]:
        period_faults += (row["year_of_accrual"], row["days_in_the_year_of_accrual"]) != accrual_day_by_day(row["period_start"], end)
    if end in periods_of.get(company, {}):
        period_faults += (row["fiscal_year_before"], row["days_between_the_fiscal_year_before_and_this_period"]) != before_anew(periods_of[company], end)
        period_faults += row["period_start"] != periods_of[company][end]


def of_two(items: dict, first: str, second: str, combine, own: set = frozenset()):
    """`combine` of two values of one unit and one report, else None. A value marked as read from another filing counts as a value of the row's own report, where the row's own values name exactly one report (`own`)."""
    report = lambda name: next(iter(own)) if items[name][3] and len(own) == 1 else items[name][2]
    if first not in items or second not in items or items[first][1] != items[second][1] or report(first) != report(second):
        return None
    try:
        return combine(items[first][0], items[second][0])
    except ZeroDivisionError:
        return None


wrong = 0
for key, row in sample.items():
    items = found.get(key, {})
    own = reports_of.get(key, set())
    anew = (of_two(items, "C04", "C07", lambda a, b: a - b, own), of_two(items, "C01", "C02", lambda a, b: a / b, own), of_two(items, "C01", "C03", lambda a, b: a / b, own), of_two(items, "C03", "C02", lambda a, b: a / b, own))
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
in_neither = set(covered) - wide_companies - text_companies
only_left_out = {company for company, _end in left_out_ends} - wide_companies
checks = [
    ("K01", "rows of the item values equal the count of their record", item_rows, record["counts"]["rows written"]),
    ("K02", f"covered companies that stand in neither company table (stated: exactly the {len(only_left_out)} companies whose fiscal year ends were all left out by stage 6)", len(in_neither), len(only_left_out)),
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
    ("K14", f"the nine pairs that held another holder's prices on 2026-11-30 ({sum(1 for pair in NINE if pair in files)} of them stand in the pairs table now; a pair leaves it when its price file is no longer on disk): those with a row in the price table",
     sum(1 for pair in NINE if pair in pairs_with_rows), 0),
]
checks += [
    ("K15", f"fiscal year ends of the item values ({len(reports_of)}): those whose own values (the cover-page count and the values marked as read from another filing aside) come from more than one annual report, and those with money values in more than one unit",
     (sum(len(reports) > 1 for reports in reports_of.values()), sum(len(units) > 1 for units in money_units_of.values())), (0, 0)),
    ("K16", f"the {len(left_out_ends)} fiscal year ends that stage 6 left out ({corrected_by_another_report} more were corrected by reading another annual report, {len(equity_corrected_ends)} from the balance sheet of their own report): those with a row in the company table, and those with a value in the item values",
     (sum(1 for row in wide if (row["company_number"], row["fiscal_year_end"]) in left_out_ends), sum(1 for key in reports_of if key in left_out_ends) + sum(1 for key in balance if key in left_out_ends)), (0, 0)),
    ("K17", "fiscal year ends of the item values with total assets below zero, with equity above total assets, with physical assets (a net tag) above total assets", tuple(contradictions), (0, 0, 0)),
    ("K18", "covered companies whose money values (profit and items) stand in more than one currency over their fiscal years", sum(len(units) > 1 for company, units in currencies_of.items() if company in covered), 0),
    ("K19", f"the keyed sample of {len(sample)} rows: differences in the year of accrual and its days counted day by day, in the fiscal year before searched anew, and in the first day of the period against the profit table", period_faults, 0),
    ("K20", "covered companies in neither company table that still have a fiscal year end which stage 6 did not leave out", len(in_neither - only_left_out), 0),
]
checks += [
    ("K21", f"the {sum(len(values) for values in elsewhere.values())} values of {len(elsewhere)} fiscal year ends that stage 6 read from another filing: those that name the row's own report, and those of a year that begin on a day on which no period of the row begins", tuple(elsewhere_faults), (0, 0)),
    ("K22", f"the {len(equity_corrected_ends)} fiscal year ends whose equity was corrected from the balance sheet of their own report: those whose equity in the item values is not total assets less total liabilities to half a unit", equity_faults, 0),
    ("K23", "values of covered companies set aside in another unit than their row's currency, and money values of the item values in a unit that is no currency (a company with either leaves under rule R2, R4 or R5)", (set_aside_rows, no_currency_values), (0, 0)),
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
