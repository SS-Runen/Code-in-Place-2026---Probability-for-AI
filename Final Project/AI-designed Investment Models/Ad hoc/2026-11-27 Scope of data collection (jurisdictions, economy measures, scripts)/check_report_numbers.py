#!/usr/bin/env python3
"""Recompute the numbers of "report (written by the AI, 2026-11-27).md" of this folder and compare them with the numbers written there.

Written by the AI (Claude Fable 5.2) on 2026-11-27 under the project's rule that numbers stating conclusions get a check script with a
planted-error mode. Three kinds of check:
  A  counted again here from the project's source files, by other lines of code than `scope_of_collection.py` (marked "again");
  B  read from the tables that `scope_of_collection.py` and `inventory_of_scripts.py` wrote, to catch a number copied wrongly into the report (marked "table");
  C  the tests of `General tools/economy_files.py`, started as their own process.

Use:
  python -I -B check_report_numbers.py                      every check; exit code 1 if any fails
  python -I -B check_report_numbers.py --plant-error NAME   one expected value is made wrong; that check must then fail
Reads only; writes nothing. Prints "name | expected | computed | pass or FAIL" and a last line of counts.
"""
from __future__ import annotations

import argparse
import csv
import math
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
sys.path.insert(0, str(VARIANT / "General tools"))
import economy_files  # noqa: E402

csv.field_size_limit(10_000_000)
NOT_OPERATING = ("shell company formed to buy a business", "commodity pool or trust holding one asset")
EXPECTED = {
    # A: counted again from the source files
    "again: companies of the list": "21317", "again: companies with profit by fiscal year": "15572", "again: companies of the report-text path": "2013",
    "again: companies with a symbol in the ticker key": "9633", "again: companies with a current ticker": "6572", "again: companies with an ended stock only": "3061",
    "again: companies with 1 or more fiscal years of profit and a listed price": "8512", "again: 3 or more": "7107", "again: 5 or more": "6121", "again: 10 or more": "3576",
    "again: shell companies and one-asset pools or trusts": "1783", "again: of them with 5 or more such years": "111",
    "again: Philippine companies (home economy or address)": "8", "again: of them with a symbol": "1",
    "again: effective number of economies of O4": "1.42",
    "again: spread of GDP growth between economies at a date, O5": "0.70",
    "again: pairs of fiscal years, United States, training side": "68770",
    "again: slope for the United States, share with higher profit on GDP growth": "1.573 (0.490), 15 years",
    "again: symbols of the companies of O4": "7867", "again: months of Tiingo's free plan for the symbols of O4 at 500 a month": "15.7",
    # B: read from the tables written by the programs
    "table: O4": "6010", "table: O5 (tier A)": "5432", "table: O6 (tier A or B)": "5673", "table: O7 (tier A, B or C)": "5883", "table: O8 (United States)": "4981", "table: O9 (other economies of tier A, B or C)": "902",
    "table: O2": "8967", "table: T2 (text path with a symbol)": "153", "table: T3 (text path with a price span in the window)": "151",
    "table: effective number of economies O5, O7, O8, O9": "1.19, 1.39, 1.00, 7.41", "table: effective number S500, S902, S2000": "5.46, 3.52, 2.05",
    "table: spread of GDP growth O4, O5, O6, O7, O9": "1.22, 0.70, 0.85, 1.15, 2.72", "table: spread of GDP growth S500, S902, S2000": "2.26, 2.02, 1.62",
    "table: economies of tier A": "US CA GB JP AU IE DE GR NL FR CL ES SE BE IT DK", "table: economies of tier B": "HK IL SG BR CH MX LU IN KR AR ZA CO ID", "table: economies of tier C": "CN MY",
    "table: companies by tier A, B, C, D, E, U": "16390, 812, 941, 128, 80, 2966", "table: companies with 5 or more years by tier A, B, C, D, E, U": "5522, 244, 225, 28, 30, 72",
    "table: companies of O4 by home economy US, CA, CN, IL, GB": "4981, 225, 202, 89, 74", "table: companies of O4 in manufacturing, services, finance": "2365, 1127, 1127",
    "table: cells of economy and year, economies, pairs": "133, 14, 78218",
    "table: slope within economies, between economies (GDP growth)": "0.179 (0.200), -0.111 (0.237)",
    "table: United States slopes on consumption growth, GNI per person, unemployment change": "1.128 (0.367), 1.380 (0.416), -1.607 (0.536)",
    "table: United States slopes on government debt, private debt, debt service ratio": "-0.222 (0.233), -0.354 (0.256), -4.815 (2.223)",
    "table: market return on income (same quarter), on spending one quarter later, on government debt (same quarter)": "0.327 (0.403), 2.394 (0.515), 1.147 (0.419)",
    "table: between economies, slope on inflation": "1.201 (0.470)",
    "table: readings at DBnomics": "18", "table: code files, functions, rows of repeated code": "116, 799, 80",
    "table: code files of the variant, of the other job's tools folder": "98, 18", "table: functions with the same body in several files, of them among files in use": "55, 15",
    "table: data paths (profit by fiscal year, report text, tagged facts without profit by year, statement files only, none)": "15572, 2013, 1568, 140, 2024",
    "table: home economy rests on (address, currency, currency and address, euro with member not known, registration address, not known)": "17478, 774, 80, 19, 236, 2730",
    "table: companies with all 6 items in tagged facts": "11970", "table: home economies with a company": "76",
    "table: O4 by largest total assets, smallest bucket to largest": "414, 692, 1681, 2119, 1104",
    "table: China and Canada: companies, with 5 or more years": "884, 217, 804, 229",
    "table: companies outside the United States in O5, O6, O7": "451, 692, 902", "table: R squared (U.S. GDP growth; spending one quarter later)": "0.442, 0.262",
    "again: spread of U.S. GDP growth over the years 2011 to 2025": "1.56", "again: share of the pairs that are of the United States, percent": "87.9",
    "again: shell companies and pools with profit by fiscal year, with a symbol": "1318, 1006",
    "table: text path: companies with all 6 items in tagged facts, last report before 2021": "0, 1963",
    "table: companies that report profit in another currency than the U.S. dollar": "875", "table: rows of the table of slopes": "84", "table: industry divisions of O4 with 30 or more, of 11": "10",
    "table: companies of China, Hong Kong, Israel and Singapore together": "1409", "table: companies of O4 below tier C or without a home economy": "127", "table: companies with a home economy": "18351",
    "table: economies with a company by tier A, B, C, D, E": "16, 13, 2, 35, 10", "table: companies of Taiwan; tier of the Philippines; its World Bank indicators with 12 or more years": "38; D; 12",
    "table: areas with a series in readings R01, R02, R03, R07, R08, R09, R10, R11, R12, R13, R14, R15, R16, R18": "63, 49, 64, 25, 42, 57, 71, 62, 42, 42, 42, 38, 29, 23",
    "again: areas of the BIS files on disk (government debt, private debt, debt service ratio)": "47, 48, 32", "again: profit values by company and fiscal year": "131288",
    "table: companies with a symbol and a price span on file": "9497", "table: mining companies of O4": "350",
    "table: row O2 (companies, home economies, outside the United States, effective number, spread)": "8967, 58, 1655, 1.51, 1.31",
    "table: row O4": "6010, 49, 959, 1.42, 1.22", "table: row O5": "5432, 16, 451, 1.19, 0.70", "table: row O6": "5673, 29, 692, 1.29, 0.85", "table: row O7": "5883, 31, 902, 1.39, 1.15",
    "table: row O8": "4981, 1, 0, 1.00, 0.00", "table: row O9": "902, 30, 902, 7.41, 2.72", "table: row S500": "1402, 31, 902, 5.46, 2.26", "table: row S902": "1804, 31, 902, 3.52, 2.02",
    "table: row S2000": "2902, 31, 902, 2.05, 1.62", "table: row T1 (companies, home economies, outside the United States)": "2013, 46, 405",
    "table: slopes on the profit outcome, GDP growth (United States; within; between)": "1.573 (0.490); 0.179 (0.200); -0.111 (0.237)",
    "table: slopes, growth of household consumption": "1.128 (0.367); 0.280 (0.169); -0.260 (0.262)", "table: slopes, growth of GNI per person": "1.380 (0.416); 0.183 (0.186); -0.107 (0.283)",
    "table: slopes, change of the unemployment rate": "-1.607 (0.536); -0.253 (0.681); -0.030 (0.955)", "table: slopes, inflation of consumer prices": "0.163 (0.577); 0.122 (0.383); 1.201 (0.470)",
    "table: slopes, change of government debt": "-0.222 (0.233); 0.062 (0.140); 0.147 (0.161)", "table: slopes, change of private non-financial debt": "-0.354 (0.256); -0.019 (0.060); -0.102 (0.067)",
    "table: slopes, change of the debt service ratio": "-4.815 (2.223); -0.809 (0.722); -1.236 (0.831)",
    "table: market, E03 growth of real disposable (same quarter; measure later; measure earlier)": "0.327 (0.403); -0.487 (0.403); 0.600 (0.401)",
    "table: market, E06 growth of real consumer spending": "-0.200 (0.594); 2.394 (0.515); -0.028 (0.599)", "table: market, rise of the PCE price index": "-3.349 (2.192); 3.042 (2.219); -4.542 (2.173)",
    "table: market, E01 change of government debt": "1.147 (0.419); -0.842 (0.438); 0.600 (0.440)", "table: market, E02 change of private non-financial debt": "0.694 (0.763); -0.704 (0.777); 1.603 (0.746)",
    "table: market, change of the debt service ratio": "-11.408 (6.890); -8.997 (7.073); -13.128 (6.894)",
    # C
    "tests of economy_files.py": "tests | 15 | failed | 0",
}


def rows_of(path: Path, delimiter: str = "\t") -> list[dict]:
    """Return the rows of a table as a list of dictionaries."""
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter=delimiter))


def compute() -> dict[str, str]:
    """Return {name of a check: computed text}."""
    got: dict[str, str] = {}
    # A: again, from the source files
    company_list = rows_of(VARIANT / "Processed data/Company list/companies.tsv")
    got["again: companies of the list"] = str(len(company_list))
    profit = rows_of(VARIANT / "Processed data/Company profit/profit by company and year.tsv")
    got["again: companies with profit by fiscal year"] = str(len({row["company_number"] for row in profit}))
    got["again: companies of the report-text path"] = str(len({row["cik"] for row in rows_of(VARIANT / "Processed data/Values from report text/companies and reports to read.tsv")}))
    tiingo: dict[str, tuple[str, str]] = {}
    for row in rows_of(VARIANT / "Data downloads/Tiingo/supported_tickers.zip (unpacked)/supported_tickers.csv", ","):
        if row["assetType"] == "Stock" and row["priceCurrency"] == "USD" and row["startDate"] and row["endDate"]:
            ticker = row["ticker"].upper()
            if ticker not in tiingo or row["endDate"] > tiingo[ticker][1]:
                tiingo[ticker] = (row["startDate"], row["endDate"])
    spans, states, symbol_count = defaultdict(list), defaultdict(set), Counter()
    for row in rows_of(VARIANT / "Processed data/Ticker to company key/key.tsv"):
        states[row["company_number"]].add(row["state"])
        symbol_count[row["company_number"]] += 1
        span = (row["first_trading_date"], row["last_trading_date"]) if row["state"] == "ended" and row["first_trading_date"] and row["last_trading_date"] else tiingo.get(row["symbol"].upper())
        if span:
            spans[row["company_number"]].append(span)
    in_list = {row["company_number"] for row in company_list}
    got["again: companies with a symbol in the ticker key"] = str(sum(1 for number in in_list if number in states))
    got["again: companies with a current ticker"] = str(sum(1 for number in in_list if "current" in states.get(number, ())))
    got["again: companies with an ended stock only"] = str(sum(1 for number in in_list if states.get(number) == {"ended"}))
    together = Counter()
    for row in profit:
        if 2010 <= int(row["fiscal_year_end"][:4]) <= 2025 and any(first <= row["fiscal_year_end"] <= last for first, last in spans.get(row["company_number"], ())):
            together[row["company_number"]] += 1
    for name, least in (("again: companies with 1 or more fiscal years of profit and a listed price", 1), ("again: 3 or more", 3), ("again: 5 or more", 5), ("again: 10 or more", 10)):
        got[name] = str(sum(1 for number in together.values() if number >= least))
    kinds = {row["company_number"]: row["finer_kind"] for row in rows_of(VARIANT / "Processed data/Essential items/states by company.tsv")}
    got["again: shell companies and one-asset pools or trusts"] = str(sum(1 for kind in kinds.values() if kind in NOT_OPERATING))
    got["again: of them with 5 or more such years"] = str(sum(1 for number, kind in kinds.items() if kind in NOT_OPERATING and together.get(number, 0) >= 5))
    with_profit = {row["company_number"] for row in profit}
    got["again: shell companies and pools with profit by fiscal year, with a symbol"] = f"{sum(1 for number, kind in kinds.items() if kind in NOT_OPERATING and number in with_profit)}, {sum(1 for number, kind in kinds.items() if kind in NOT_OPERATING and number in states)}"

    # the tables written by scope_of_collection.py
    companies = rows_of(HERE / "companies - home economy and completeness.tsv")
    philippine = [row for row in companies if row["home_economy"] == "PH" or row["address_country"] == "PH"]
    got["again: Philippine companies (home economy or address)"] = str(len(philippine))
    got["again: of them with a symbol"] = str(sum(1 for row in philippine if row["company_number"] in states))
    o4 = [row for row in companies if row["company_number"] in with_profit and together.get(row["company_number"], 0) >= 5 and row["finer_kind"] not in NOT_OPERATING]
    placed = Counter(row["home_economy"] for row in o4 if row["home_economy"])
    got["again: effective number of economies of O4"] = f"{sum(placed.values()) ** 2 / sum(number ** 2 for number in placed.values()):.2f}"
    got["again: symbols of the companies of O4"] = str(sum(symbol_count[row["company_number"]] for row in o4))
    got["again: months of Tiingo's free plan for the symbols of O4 at 500 a month"] = f"{sum(symbol_count[row['company_number']] for row in o4) / 500:.1f}"
    economies = rows_of(HERE / "economies - companies, series on disk, sources read, tier.tsv")
    tier = {row["home_economy"]: row["tier"][:1] for row in economies}
    downloads = VARIANT / "Data downloads"
    countries = economy_files.world_bank_countries(downloads / "World Bank" / "countries.json")
    growth = economy_files.world_bank_values(economy_files.world_bank_file(downloads, "NY.GDP.MKTP.KD.ZG"))
    o5 = Counter(row["home_economy"] for row in o4 if tier.get(row["home_economy"]) == "A")
    deviations = []
    for year in range(2011, 2026):
        pairs = [(growth[countries[code]["iso3"]][str(year)], number) for code, number in o5.items() if code in countries and str(year) in growth.get(countries[code]["iso3"], {})]
        weight = sum(number for _value, number in pairs)
        mean = sum(value * number for value, number in pairs) / weight
        deviations.append(math.sqrt(sum(number * (value - mean) ** 2 for value, number in pairs) / weight))
    got["again: spread of GDP growth between economies at a date, O5"] = f"{sum(deviations) / len(deviations):.2f}"
    united_states_growth = [growth["USA"][str(year)] for year in range(2011, 2026) if str(year) in growth["USA"]]
    mean_growth = sum(united_states_growth) / len(united_states_growth)
    got["again: spread of U.S. GDP growth over the years 2011 to 2025"] = f"{math.sqrt(sum((value - mean_growth) ** 2 for value in united_states_growth) / len(united_states_growth)):.2f}"
    united_states = {row["company_number"] for row in companies if row["home_economy"] == "US" and row["side"] == "training"}
    history = defaultdict(dict)
    for row in profit:
        if row["company_number"] in united_states:
            history[row["company_number"]][int(row["fiscal_year_end"][:4])] = (float(row["profit"]), row["unit"])
    pairs_by_year, rose_by_year = Counter(), Counter()
    for by_year in history.values():
        for year, (value, unit) in by_year.items():
            if 2011 <= year <= 2025 and year - 1 in by_year and by_year[year - 1][1] == unit:
                pairs_by_year[year] += 1
                rose_by_year[year] += value > by_year[year - 1][0]
    got["again: pairs of fiscal years, United States, training side"] = str(sum(pairs_by_year.values()))
    points = [(growth["USA"][str(year)], 100.0 * rose_by_year[year] / pairs_by_year[year]) for year in sorted(pairs_by_year) if str(year) in growth["USA"]]
    mean_x, mean_y = sum(x for x, _y in points) / len(points), sum(y for _x, y in points) / len(points)
    sum_xx = sum((x - mean_x) ** 2 for x, _y in points)
    slope = sum((x - mean_x) * (y - mean_y) for x, y in points) / sum_xx
    residual = sum((y - mean_y - slope * (x - mean_x)) ** 2 for x, y in points)
    got["again: slope for the United States, share with higher profit on GDP growth"] = f"{slope:.3f} ({math.sqrt(residual / (len(points) - 2) / sum_xx):.3f}), {len(points)} years"

    # B: the written tables
    options = {row["way of narrowing"].split(" ")[0]: row for row in rows_of(HERE / "options - what each way of narrowing keeps.tsv")}
    gdp = "spread between economies at a date: GDP growth, percent (World Bank NY.GDP.MKTP.KD.ZG)"
    for name, key in (("table: O4", "O4"), ("table: O5 (tier A)", "O5"), ("table: O6 (tier A or B)", "O6"), ("table: O7 (tier A, B or C)", "O7"), ("table: O8 (United States)", "O8"),
                      ("table: O9 (other economies of tier A, B or C)", "O9"), ("table: O2", "O2"), ("table: T2 (text path with a symbol)", "T2"), ("table: T3 (text path with a price span in the window)", "T3")):
        got[name] = options[key]["companies"]
    got["table: effective number of economies O5, O7, O8, O9"] = ", ".join(options[key]["effective number of economies"] for key in ("O5", "O7", "O8", "O9"))
    got["table: effective number S500, S902, S2000"] = ", ".join(options[key]["effective number of economies"] for key in ("S500", "S902", "S2000"))
    got["table: spread of GDP growth O4, O5, O6, O7, O9"] = ", ".join(options[key][gdp] for key in ("O4", "O5", "O6", "O7", "O9"))
    got["table: spread of GDP growth S500, S902, S2000"] = ", ".join(options[key][gdp] for key in ("S500", "S902", "S2000"))
    got["table: text path: companies with all 6 items in tagged facts, last report before 2021"] = f"{options['T1']['with all 6 items in tagged facts']}, {options['T1']['last report before 2021']}"
    for letter in "ABC":
        got[f"table: economies of tier {letter}"] = " ".join(row["home_economy"] for row in economies if row["tier"].startswith(letter) and int(row["companies"]) > 0)
    got["table: companies by tier A, B, C, D, E, U"] = ", ".join(str(sum(int(row["companies"]) for row in economies if row["tier"].startswith(letter))) for letter in "ABCDEU")
    got["table: companies with 5 or more years by tier A, B, C, D, E, U"] = ", ".join(str(sum(int(row["with_5_or_more_years_of_profit_and_price"]) for row in economies if row["tier"].startswith(letter))) for letter in "ABCDEU")
    got["table: companies of O4 by home economy US, CA, CN, IL, GB"] = ", ".join(str(placed[code]) for code in ("US", "CA", "CN", "IL", "GB"))
    divisions = Counter(row["industry_division"] for row in o4)
    got["table: companies of O4 in manufacturing, services, finance"] = f"{divisions['manufacturing']}, {divisions['services']}, {divisions['finance, insurance, real estate']}"
    cells = rows_of(HERE / "usefulness - profit outcomes by home economy and year (training side).tsv")
    got["table: cells of economy and year, economies, pairs"] = f"{len(cells)}, {len({row['home_economy'] for row in cells})}, {sum(int(row['pairs_of_fiscal_years']) for row in cells)}"
    slopes = rows_of(HERE / "usefulness - slopes.tsv")

    def slope_text(outcome_start: str, measure_start: str, design_start: str) -> str:
        found = [row for row in slopes if row["outcome"].startswith(outcome_start) and row["measure"].startswith(measure_start) and row["design"].startswith(design_start)]
        return f"{found[0]['slope']} ({found[0]['standard_error']})" if len(found) == 1 else f"{len(found)} rows found"

    higher, market = "share of companies with a higher profit", "excess return"
    got["table: slope within economies, between economies (GDP growth)"] = ", ".join(slope_text(higher, "GDP growth", design) for design in ("within an economy", "between economies"))
    got["table: United States slopes on consumption growth, GNI per person, unemployment change"] = ", ".join(slope_text(higher, measure, "United States alone") for measure in ("growth of household consumption", "growth of GNI per person", "change of the unemployment rate"))
    got["table: United States slopes on government debt, private debt, debt service ratio"] = ", ".join(slope_text(higher, measure, "United States alone") for measure in ("change of government debt", "change of private non-financial debt", "change of the debt service ratio"))
    got["table: market return on income (same quarter), on spending one quarter later, on government debt (same quarter)"] = ", ".join(
        slope_text(market, measure, design) for measure, design in (("E03 growth of real disposable", "same quarter"), ("E06 growth of real consumer spending", "the measure one quarter later"), ("E01 change of government debt", "same quarter")))
    got["table: between economies, slope on inflation"] = slope_text(higher, "inflation of consumer prices", "between economies")
    got["table: readings at DBnomics"] = str(len(rows_of(HERE / "sources read on 2026-11-27 at DBnomics.tsv")))
    got["again: share of the pairs that are of the United States, percent"] = f"{100.0 * sum(pairs_by_year.values()) / sum(int(row['pairs_of_fiscal_years']) for row in cells):.1f}"
    paths = Counter(row["data_path"] for row in companies)
    got["table: data paths (profit by fiscal year, report text, tagged facts without profit by year, statement files only, none)"] = ", ".join(str(paths[name]) for name in (
        "tagged facts, profit by fiscal year", "report text", "tagged facts, no profit by fiscal year", "statement files only", "none of these"))
    basis = Counter(row["home_basis"] for row in companies)
    got["table: home economy rests on (address, currency, currency and address, euro with member not known, registration address, not known)"] = ", ".join(str(basis[name]) for name in (
        "address", "currency", "currency and address", "currency (euro, member not known)", "registration address", "not known"))
    got["table: companies with all 6 items in tagged facts"] = str(sum(1 for row in companies if row["items_of_6"] == "6"))
    got["table: home economies with a company"] = str(len({row["home_economy"] for row in companies if row["home_economy"]}))
    sizes = Counter(row["largest_total_assets"] for row in o4)
    got["table: O4 by largest total assets, smallest bucket to largest"] = ", ".join(str(sizes[name]) for name in ("below 10 million", "10 to 100 million", "100 million to 1 billion", "1 to 10 billion", "10 billion or more"))
    by_code = {row["home_economy"]: row for row in economies}
    got["table: China and Canada: companies, with 5 or more years"] = ", ".join(by_code[code][column] for code in ("CN", "CA") for column in ("companies", "with_5_or_more_years_of_profit_and_price"))
    got["table: companies outside the United States in O5, O6, O7"] = ", ".join(options[key]["companies with a home economy other than the United States"] for key in ("O5", "O6", "O7"))
    r_squared = lambda outcome, measure, design: [row["r_squared"] for row in slopes if row["outcome"].startswith(outcome) and row["measure"].startswith(measure) and row["design"].startswith(design)][0]
    got["table: R squared (U.S. GDP growth; spending one quarter later)"] = f"{r_squared(higher, 'GDP growth', 'United States alone')}, {r_squared(market, 'E06 growth of real consumer spending', 'the measure one quarter later')}"
    inventory = rows_of(HERE / "inventory of code files.tsv")
    repeated = rows_of(HERE / "repeated code.tsv")
    got["table: code files, functions, rows of repeated code"] = f"{len(inventory)}, {len(rows_of(HERE / 'inventory of functions.tsv'))}, {len(repeated)}"
    got["table: code files of the variant, of the other job's tools folder"] = f"{sum(1 for row in inventory if row['path'].startswith('Final Project'))}, {sum(1 for row in inventory if not row['path'].startswith('Final Project'))}"
    same_body = [row for row in repeated if row["kind"] == "function with the same body in several files"]
    got["table: functions with the same body in several files, of them among files in use"] = f"{len(same_body)}, {sum(1 for row in same_body if '.py.txt' not in row['where'])}"
    got["table: companies that report profit in another currency than the U.S. dollar"] = str(sum(1 for row in companies if row["reporting_currency"] not in ("", "USD")))
    got["table: rows of the table of slopes"] = str(len(slopes))
    got["table: industry divisions of O4 with 30 or more, of 11"] = str(sum(1 for number in divisions.values() if number >= 30))
    got["table: companies of China, Hong Kong, Israel and Singapore together"] = str(sum(int(by_code[code]["companies"]) for code in ("CN", "HK", "IL", "SG")))
    got["table: companies of O4 below tier C or without a home economy"] = str(int(options["O4"]["companies"]) - int(options["O7"]["companies"]))
    got["table: companies with a home economy"] = str(sum(1 for row in companies if row["home_economy"]))
    got["table: economies with a company by tier A, B, C, D, E"] = ", ".join(str(sum(1 for row in economies if row["tier"].startswith(letter) and int(row["companies"]) > 0)) for letter in "ABCDE")
    got["table: companies of Taiwan; tier of the Philippines; its World Bank indicators with 12 or more years"] = f"{by_code['TW']['companies']}; {by_code['PH']['tier'][:1]}; {by_code['PH']['world_bank_indicators_with_12_or_more_years_of_14']}"
    readings = {row["reading"]: row["areas_with_series"] for row in rows_of(HERE / "sources read on 2026-11-27 at DBnomics.tsv")}
    got["table: areas with a series in readings R01, R02, R03, R07, R08, R09, R10, R11, R12, R13, R14, R15, R16, R18"] = ", ".join(readings[name] for name in "R01 R02 R03 R07 R08 R09 R10 R11 R12 R13 R14 R15 R16 R18".split())
    bis = lambda name: len(economy_files.bis_values(downloads / economy_files.BIS_FILES[name][0], economy_files.BIS_FILES[name][1]))
    got["again: areas of the BIS files on disk (government debt, private debt, debt service ratio)"] = f"{bis('credit to general government')}, {bis('credit to the private non-financial sector')}, {bis('debt service ratio of the private non-financial sector')}"
    got["again: profit values by company and fiscal year"] = str(len(profit))
    got["table: companies with a symbol and a price span on file"] = str(sum(1 for row in companies if int(row["symbols"]) > 0 and row["price_first"]))
    got["table: mining companies of O4"] = str(divisions["mining"])
    outside = "companies with a home economy other than the United States"
    for key in ("O2", "O4", "O5", "O6", "O7", "O8", "O9", "S500", "S902", "S2000"):
        name = "table: row O2 (companies, home economies, outside the United States, effective number, spread)" if key == "O2" else f"table: row {key}"
        got[name] = ", ".join(options[key][column] for column in ("companies", "home economies with a company", outside, "effective number of economies", gdp))
    got["table: row T1 (companies, home economies, outside the United States)"] = ", ".join(options["T1"][column] for column in ("companies", "home economies with a company", outside))
    for label, measure in (("table: slopes on the profit outcome, GDP growth (United States; within; between)", "GDP growth"), ("table: slopes, growth of household consumption", "growth of household consumption"),
                           ("table: slopes, growth of GNI per person", "growth of GNI per person"), ("table: slopes, change of the unemployment rate", "change of the unemployment rate"),
                           ("table: slopes, inflation of consumer prices", "inflation of consumer prices"), ("table: slopes, change of government debt", "change of government debt"),
                           ("table: slopes, change of private non-financial debt", "change of private non-financial debt"), ("table: slopes, change of the debt service ratio", "change of the debt service ratio")):
        got[label] = "; ".join(slope_text(higher, measure, design) for design in ("United States alone", "within an economy", "between economies"))
    for label, measure in (("table: market, E03 growth of real disposable (same quarter; measure later; measure earlier)", "E03 growth of real disposable"), ("table: market, E06 growth of real consumer spending", "E06 growth of real consumer spending"),
                           ("table: market, rise of the PCE price index", "rise of the PCE price index"), ("table: market, E01 change of government debt", "E01 change of government debt"),
                           ("table: market, E02 change of private non-financial debt", "E02 change of private non-financial debt"), ("table: market, change of the debt service ratio", "change of the debt service ratio")):
        got[label] = "; ".join(slope_text(market, measure, design) for design in ("same quarter", "the measure one quarter later", "the measure one quarter earlier"))
    # C: the tests of the new general tool
    completed = subprocess.run([sys.executable, "-I", "-B", str(VARIANT / "General tools" / "test_economy_files.py")], capture_output=True, text=True, timeout=300, check=False)
    got["tests of economy_files.py"] = completed.stdout.strip().split("\n")[-1] if completed.stdout.strip() else f"no output, exit code {completed.returncode}"
    return got


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--plant-error", default="", help="name of a check whose expected value is made wrong")
    arguments = parser.parse_args(argv)
    expected = dict(EXPECTED)
    if arguments.plant_error:
        if arguments.plant_error not in expected:
            print(f"refused | unknown name | {arguments.plant_error}")
            return 2
        expected[arguments.plant_error] += " (planted)"
    got = compute()
    failures = 0
    for name, value in expected.items():
        ok = got.get(name) == value
        failures += not ok
        print(f"{name} | {value} | {got.get(name)} | {'pass' if ok else 'FAIL'}")
    print(f"checks | {len(expected)} | failures | {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
