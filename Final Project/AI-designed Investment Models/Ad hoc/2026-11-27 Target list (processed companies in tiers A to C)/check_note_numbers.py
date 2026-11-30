#!/usr/bin/env python3
"""Recomputes the numbers marked [T..] in the note of this folder from the project's tables and downloaded files. Written by the AI (Claude Fable 5.2) on 2026-11-27.

Each number in the note that is followed by an id such as [T03] is read from the note and compared with a value counted here.
The counting is written anew in this file and does not load `target_list.py`; it reads the same inputs: the coverage table, the table of companies with their completeness, the files of the report-text run,
the symbol key, the price provider's list of tickers, the files of series values, the list of editions, and two tables of the folder of the afternoon (source readings; estimate of the agent reads).
The series files are opened with the readers of `General tools/economy_files.py`; the counting of quarters is done here.
`--plant-error T03` makes the counted value of that id wrong, to show that the check can fail. Output: one labelled line per id. Exit code 1 if a check fails.
"""
import csv
import importlib.util
import json
import math
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
PLANT = sys.argv[sys.argv.index("--plant-error") + 1] if "--plant-error" in sys.argv else ""
AFTERNOON = PROJECT / "Ad hoc" / "2026-11-27 Philippines, missing economy data, progress and cost"
RUN = PROJECT / "Ad hoc" / "2026-11-26 Search methods" / "run on the remaining reports"
DOWNLOADS = PROJECT / "Data downloads"
NOT_OPERATING = ("shell company formed to buy a business", "commodity pool or trust holding one asset")
MAX_ROWS = 2_000_000


def table(path: Path, delimiter: str = "\t") -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        rows = []
        for row in csv.DictReader(handle, delimiter=delimiter):
            rows.append(row)
            if len(rows) > MAX_ROWS:
                raise ValueError(f"{path.name} has more rows than MAX_ROWS")
        return rows


def months_needed(symbols: int, a_month: int) -> int:
    return math.ceil(symbols / a_month)


note = (HERE / "note (written by the AI, 2026-11-27).md").read_text(encoding="utf-8")
stated_all = defaultdict(set)
for number, identifier in re.findall(r"([\d,]+(?:\.\d+)?) \[(T\d+)\]", note):
    stated_all[identifier].add(float(number.replace(",", "")))

# ---- companies ----
more = {row["company_number"]: row for row in table(AFTERNOON / "companies - home economy and completeness.tsv")}
order = {line.strip() for line in (RUN / "spot checks" / "order of the spot checks.txt").read_text(encoding="utf-8").split("\n") if line.strip()}
answer_files = {path.stem: path for path in (RUN / "spot checks" / "answers").glob("*.tsv")}
profit_in_text = {row["cik"] for row in table(RUN / "spot checks" / "accepted values.tsv") if row["item"] == "net_income"}
profit_in_text |= {number for number, path in answer_files.items() if any(row["item"] == "net_income" and row["status"].strip() == "found" for row in table(path))}
symbols_of = defaultdict(set)
for row in table(PROJECT / "Processed data" / "Ticker to company key" / "key.tsv"):
    symbols_of[row["company_number"]].add(row["symbol"].upper())
provider = {row["ticker"].upper() for row in table(DOWNLOADS / "Tiingo" / "supported_tickers.zip (unpacked)" / "supported_tickers.csv", ",")
            if row.get("assetType") == "Stock" and row.get("priceCurrency") == "USD" and row.get("startDate") and row.get("endDate")}
price_files = sorted((DOWNLOADS / "Tiingo").glob("monthly prices *.csv"))
priced = {path.name.split(" ")[2].upper() for path in price_files}

covered = [row for row in table(PROJECT / "Processed data" / "Collection coverage" / "companies.tsv") if row["tier_covered"] == "yes"]  # the companies of tiers A to C, which is what "coverage" meant when the note was written (before the decision of entry 394)
companies = []
for row in covered:
    number, path = row["company_number"], row["data_path"]
    text = path == "report text"
    waiting = text and number in order and number not in answer_files
    read_by_agent = text and number in answer_files
    no_request = text and number not in order and number not in answer_files
    in_table = path == "tagged facts, profit by fiscal year"
    extra = more[number]
    companies.append({"number": number, "economy": row["home_economy"], "tier": row["tier"], "path": path, "in_table": in_table, "read_by_agent": read_by_agent, "no_request": no_request, "waiting": waiting,
                      "processed": not waiting and path != "none of these", "profit": in_table or ((read_by_agent or no_request) and number in profit_in_text), "symbols": symbols_of.get(number, set()),
                      "years_both": int(extra["years_with_profit_and_price"] or 0), "operating": extra["finer_kind"] not in NOT_OPERATING and extra["kind"] not in NOT_OPERATING, "items": int(extra["items_of_6"] or 0)})
processed = [company for company in companies if company["processed"]]
with_profit = [company for company in processed if company["profit"]]
with_profit_and_symbol = [company for company in with_profit if company["symbols"]]
in_table = [company for company in processed if company["in_table"]]
one_year = [company for company in in_table if company["years_both"] >= 1]
core = [company for company in in_table if company["years_both"] >= 5 and company["operating"]]
core_outside = [company for company in core if company["economy"] != "US"]
text_groups = [company for company in processed if company["read_by_agent"] or company["no_request"]]


def different_symbols(members: list[dict]) -> set[str]:
    return set().union(*(company["symbols"] for company in members)) if members else set()


def in_provider(members: list[dict]) -> int:
    return len(different_symbols(members) & provider)


shared = Counter(symbol for company in with_profit_and_symbol for symbol in company["symbols"])
reports = {row["cik"]: row for row in table(RUN / "reports to run.tsv")}
text_reports = [reports[company["number"]] for company in text_groups]

# ---- economies ----
spec = importlib.util.spec_from_file_location("economy_files_for_the_check", PROJECT / "General tools" / "economy_files.py")
economy = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = economy
spec.loader.exec_module(economy)
iso3 = {entry["iso3"]: code for code, entry in economy.world_bank_countries(DOWNLOADS / "World Bank" / "countries.json").items()}
QUARTERS = [f"{year}-Q{quarter}" for year in range(2010, 2026) for quarter in range(1, 5)]


def home_code(code: str) -> str:
    if code in ("U2", "XM", "EMU") or re.fullmatch(r"EA\d{0,2}", code):
        return "XM"
    return code if len(code) == 2 else iso3.get(code, "")


def count(values: dict) -> int:
    return sum(1 for quarter in QUARTERS if quarter in values)


quarters = defaultdict(dict)
for path in sorted((DOWNLOADS / "DBnomics").glob("series values *.json")):
    family = "income" if "household dashboard" in path.name else ("output" if "real GDP" in path.name else "consumption")
    for series in economy.dbnomics_series(path):
        area = home_code(series["dimensions"]["REF_AREA"])
        if series["dimensions"].get("FREQ") == "Q" and area:
            quarters[family][area] = max(quarters[family].get(area, 0), count(series["values"]))
for path in sorted((DOWNLOADS / "IMF").glob("quarterly accounts *.xml")):
    for series in economy.sdmx_series(path):
        dimensions = series["dimensions"]
        if dimensions.get("FREQUENCY") != "Q" or dimensions.get("TYPE_OF_TRANSFORMATION") != "XDC" or dimensions.get("INDICATOR") not in ("B1GQ", "P3_S14"):
            continue
        real = dimensions.get("PRICE_TYPE") == "Q"
        family = ("output" if real else "output at current prices") if dimensions["INDICATOR"] == "B1GQ" else ("consumption" if real else "consumption at current prices")
        area = home_code(dimensions["COUNTRY"])
        quarters[family][area] = max(quarters[family].get(area, 0), count(series["values"]))
economy_rows = {row["home_economy"]: row for row in table(PROJECT / "Processed data" / "Collection coverage" / "economies.tsv")}
economies = sorted({company["economy"] for company in processed})


def listed(column: str) -> int:
    return sum(1 for code in economies if economy_rows[code][column])


# ---- time ----
value_files = sorted((DOWNLOADS / "DBnomics").glob("series values *.json"), key=lambda path: path.stat().st_mtime)
pace = statistics.fmean(later.stat().st_mtime - earlier.stat().st_mtime for earlier, later in zip(value_files, value_files[1:]))
readings = {row["reading"]: int(row["areas_with_series"]) for row in table(AFTERNOON / "sources read by program (all areas).tsv")}
small_files = sum(math.ceil(readings[reading] / 50) for reading in ("R01", "R02", "R19", "R20", "R09", "R08", "R12"))
editions = json.loads(next((DOWNLOADS / "DBnomics").glob("series facets R27 *.json")).read_text(encoding="utf-8"))["series_dimensions_facets"]["EDITION"]
in_window = [int(entry["count"]) for entry in editions if "201001" <= entry["code"] <= "202512"]
edition_files = math.ceil(sum(in_window) / 50)
estimate = {row["tier"]: row for row in table(AFTERNOON / "estimate - remaining agent reads by tier.tsv")}
with_facts = sorted((company["number"] for company in processed if company["path"].startswith("tagged facts")), key=int)
us_core = sum(1 for company in core if company["economy"] == "US")

counted = {
    "T01": len(covered), "T02": len({row["home_economy"] for row in covered}), "T03": len(processed), "T04": len(economies), "T05": sum(1 for company in companies if company["waiting"]),
    "T06": len(in_table), "T07": sum(1 for company in processed if company["read_by_agent"]), "T08": sum(1 for company in processed if company["no_request"]),
    "T09": sum(1 for company in processed if company["path"] == "tagged facts, no profit by fiscal year"), "T10": sum(1 for company in processed if company["path"] == "statement files only"),
    "T11": len(with_profit), "T12": sum(1 for company in text_groups if company["profit"]), "T13": len(processed) - len(with_profit),
    "T14": sum(1 for company in processed if company["economy"] == "US"), "T15": sum(1 for company in processed if company["economy"] != "US"),
    "T16": sum(1 for company in with_profit if company["economy"] == "US"), "T17": sum(1 for company in with_profit if company["economy"] != "US"),
    "T18": len(with_profit_and_symbol), "T19": len(different_symbols(with_profit_and_symbol)), "T20": in_provider(with_profit_and_symbol),
    "T21": len(one_year), "T22": in_provider(one_year), "T23": len(core), "T24": in_provider(core), "T25": us_core, "T26": len(core_outside), "T27": in_provider(core_outside),
    "T28": months_needed(in_provider(with_profit_and_symbol), 500), "T29": months_needed(in_provider(one_year), 500), "T30": months_needed(in_provider(core), 500), "T31": months_needed(in_provider(core_outside), 500),
    "T32": sum(1 for company in in_table if company["items"] == 6), "T33": sum(1 for company in in_table if company["items"] == 5), "T34": sum(1 for company in in_table if company["items"] == 4),
    "T35": sum(1 for company in in_table if company["items"] <= 3),
    "T36": sum(1 for company in processed if company["symbols"] & priced), "T37": len(price_files),
    "T38": sum(1 for code in economies if int(economy_rows[code]["bis_quarters_of_64_government_debt"] or 0) >= 48), "T39": sum(1 for code in economies if int(economy_rows[code]["bis_quarters_of_64_private_debt"] or 0) >= 48),
    "T40": sum(1 for code in economies if quarters["income"].get(code, 0) >= 48), "T41": sum(1 for code in economies if quarters["output"].get(code, 0) >= 48),
    "T42": sum(1 for code in economies if quarters["consumption"].get(code, 0) >= 48), "T43": quarters["output"].get("MY", 0),
    "T44": listed("in the lists read: prices"), "T45": listed("in the lists read: policy rate"), "T46": listed("in the lists read: exchange rate"),
    "T47": listed("in the lists read: publication dates: output"), "T48": listed("in the lists read: publication dates: prices"),
    "T49": len(in_window), "T50": sum(in_window), "T51": edition_files, "T52": round(edition_files * pace / 3600, 2), "T53": small_files, "T54": round(small_files * pace / 60, 1),
    "T55": len(with_facts), "T56": len(with_facts[::max(1, len(with_facts) // 300)][:300]),
    "T57": quarters["output"].get("CN", 0), "T58": quarters["output at current prices"].get("CN", 0),
    "T61": round(sum(float(estimate[tier]["running_hours"]) for tier in ("A", "B", "C")), 2),
    "T62": round(in_provider(core_outside) + 500 * (in_provider(core) - in_provider(core_outside)) / us_core),
    "T63": round(len(different_symbols(core_outside)) + 500 * (len(different_symbols(core)) - len(different_symbols(core_outside))) / us_core),
    "T64": sum(1 for company in processed if company["symbols"]),
    "T68": sum(1 for code in economies if economy_rows[code]["tier"] == "A"), "T69": sum(1 for code in economies if economy_rows[code]["tier"] == "B"), "T70": sum(1 for code in economies if economy_rows[code]["tier"] == "C"),
    "T71": sum(1 for count_of in shared.values() if count_of > 1),
    "T72": sum(1 for report in text_reports if report["date_filed"][:4] in ("2010", "2011")), "T73": sum(1 for report in text_reports if report["form"].startswith("10-Q")),
}
failed = 0
for identifier in sorted(set(stated_all) | set(counted), key=lambda name: int(name[1:])):
    value = counted.get(identifier)
    if identifier == PLANT and value is not None:
        value += 1
    stated = stated_all.get(identifier, set())
    ok = len(stated) == 1 and value is not None and abs(next(iter(stated)) - value) < 1e-9
    failed += not ok
    print(f"{identifier} | in the note {sorted(stated) if len(stated) != 1 else next(iter(stated))} | counted {value if value is not None else 'NO RULE'} | {'pass' if ok else 'FAIL'}")
others = {"economies in coverage without a processed company": sorted({row["home_economy"] for row in covered} - set(economies)),
          "economies without quarterly government debt": [code for code in economies if int(economy_rows[code]["bis_quarters_of_64_government_debt"] or 0) < 48],
          "economies without quarterly real consumption": [code for code in economies if quarters["consumption"].get(code, 0) == 0],
          "real output and output at current prices, Russian Federation and Malaysia": [quarters["output"].get("RU"), quarters["output at current prices"].get("RU"), quarters["output"].get("MY"), quarters["output at current prices"].get("MY")],
          "annual reports among the reports of the text groups": sum(1 for report in text_reports if not report["form"].startswith("10-Q")),
          "seconds a file at the afternoon's pace": round(pace, 1)}
for label, value in others.items():
    print(f"also | {label} | {value}")
print(f"checks | {len(set(stated_all) | set(counted))} | failed | {failed}")
sys.exit(1 if failed else 0)
