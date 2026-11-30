#!/usr/bin/env python3
"""What the IMF's data sets hold for the home economies of the company list, set against the gaps of the economy measures and against the tier rule.

Written by the AI (Claude Fable 5.2) on 2026-11-30 at the student's order of 09:25 (decision record, entry 411): "Find out if the IMF data here can fill in information gaps about jurisdictions."
It is an analysis, not a part of the pipeline: it reads files and writes two tables beside itself. It changes no coverage, no measure and no table of the pipeline. The thresholds and the choice of series are the AI's.

WHAT IT READS (all for reading only)
  `Data downloads/IMF/`: the files fetched on 2026-11-30 through the download gate from the IMF's interface for programs (api.imf.org; the data sets WEO, GDD, QNEA, CPI and LS of the data portal data.imf.org).
  `Processed data/Collection coverage/economies.tsv` and `companies.tsv`: the home economies, their tiers, and which company is covered.
  `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/companies - home economy and completeness.tsv`: per company, the fiscal years with profit and a listed price and the kind of business.
  `Data downloads/World Bank/countries.json`: three-letter and two-letter codes of the economies.

THE SERIES LOOKED AT (window: 2010 to 2025)
  WEO  GGXWDG_NGDP        general government gross debt, percent of GDP, by the year. Only years up to the file's "latest actual annual data" of the economy count; later years are projections.
  GDD  F3T4_PS_POGDP_PT   debt securities and loans of the private sector, percent of GDP, by the year (the series the register calls PVD_LS). Also FL_S13 (general government), F3T4_S14 (households), F3T4_S11 (non-financial corporations).
  QNEA B1GQ               GDP at constant prices in the economy's own currency, by the quarter. Of a seasonally adjusted and an unadjusted series, the one with more quarters in the window.
  QNEA P3_S14, P3_S1M, P3_PS   final consumption of households; of households and non-profit institutions serving them; of the private sector: at constant prices, own currency, by the quarter. The three are taken as one family
                          ("private consumption"), because economies report one or another of them; the table names which one was taken (the one with the most quarters in the window).
  QNEA D1                 compensation of employees at current prices, own currency, by the quarter (a wage bill, not a wage rate).
  An economy whose series are listed in a file without any value (Hong Kong in QNEA) counts as having none.
  CPI  _T, IX             consumer price index, all items, by the month.
  LS   WR, IX and U, PT   wage rate (index) and unemployment rate (percent); of the frequencies on file, the one with the largest share of the window.

"ENOUGH" follows the tier rule of `Collection coverage.md`, section 2, which asks for 48 of 64 quarters: three quarters of the window. So: 48 of 64 quarters, 144 of 192 months, 12 years (the debt data set GDD ends in 2024, so at most 15 years).

Commands
  build [--overwrite]   writes `IMF series by home economy.tsv` and `record.json` beside this program and prints the counts
  show                  prints the counts from the files without writing
Output: labels and data only. Memory: the largest file read is about 13 MB of XML, parsed one file at a time; MAX_BYTES bounds every file.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import json
import re
import sys
import time
import xml.etree.ElementTree as ElementTree
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
IMF = PROJECT / "Data downloads" / "IMF"
COVERAGE = PROJECT / "Processed data" / "Collection coverage"
COMPLETENESS = PROJECT / "Ad hoc" / "2026-11-27 Philippines, missing economy data, progress and cost" / "companies - home economy and completeness.tsv"
COUNTRIES = PROJECT / "Data downloads" / "World Bank" / "countries.json"
FILES = {
    "WEO": "WEO general government gross debt as a share of GDP_ all areas_ by the year (2026-11-30).xml",
    "GDD": "Global Debt Database_ all series_ all areas_ by the year (2026-11-30).xml",
    "QNEA": "quarterly accounts_ all areas_ GDP and household consumption (2026-11-30).xml",
    "QNEA, second fetch": "quarterly accounts_ all areas_ private consumption and compensation of employees (2026-11-30).xml",
    "CPI":"consumer price index_ all items_ all areas_ by the month from 2009 (2026-11-30).xml",
    "LS": "labor statistics_ wage rates and unemployment rate_ all areas from 2009 (2026-11-30).xml",
}
FIRST_YEAR, LAST_YEAR = 2010, 2025
ENOUGH = {"year": 12, "quarter": 48, "month": 144}
KIND_OF_FREQUENCY = {"A": "year", "Q": "quarter", "M": "month"}
# Codes of the IMF that the World Bank's list does not give: Taiwan (the World Bank lists no such economy) and the IMF's code of the euro area.
EXTRA_CODES = {"TWN": "TW", "G163": "XM"}
NOT_OPERATING = ("shell company formed to buy a business", "commodity pool or trust holding one asset")  # as in ablation_by_tier.py of 2026-11-27
PATH_PROFIT = "tagged facts, profit by fiscal year"
MAX_BYTES = 200_000_000
OUT_TABLE, OUT_RECORD = HERE / "IMF series by home economy.tsv", HERE / "record.json"


def table(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def window(kind: str) -> list[str]:
    """Every period of the window, as the IMF's files write it: 2010; 2010-Q1; 2010-M01. Pure."""
    years = range(FIRST_YEAR, LAST_YEAR + 1)
    if kind == "year":
        return [str(year) for year in years]
    if kind == "quarter":
        return [f"{year}-Q{quarter}" for year in years for quarter in range(1, 5)]
    return [f"{year}-M{month:02d}" for year in years for month in range(1, 13)]


def in_window(values: dict[str, float], kind: str, last: str = "") -> int:
    """The number of periods of the window with a value; with `last`, only periods up to it (text of the same form) count. Pure."""
    return sum(1 for period in window(kind) if values.get(period) is not None and (not last or period <= last))


def best(candidates: list[tuple[str, dict[str, float], str]]) -> tuple[int, str, str]:
    """Of several series of one economy, (label, values, kind), the one that fills the largest share of the window: (periods in the window, label, kind). (0, '', '') without a candidate. Pure.
    A share is compared, not a count, so that a yearly series with 16 of 16 years stands before a monthly one with 30 of 192 months."""
    scored = sorted(((in_window(values, kind) / len(window(kind)), in_window(values, kind), label, kind) for label, values, kind in candidates), reverse=True)
    return (scored[0][1], scored[0][2], scored[0][3]) if scored and scored[0][1] > 0 else (0, "", "")


def enough(count: int, kind: str) -> bool:
    return bool(kind) and count >= ENOUGH[kind]


def is_core(row: dict) -> bool:
    """Profit by fiscal year, 5 or more fiscal years with a listed price, an operating business: the set of the analyses of 2026-11-27. Pure."""
    return row["data_path"] == PATH_PROFIT and int(row["years_with_profit_and_price"] or 0) >= 5 and row["finer_kind"] not in NOT_OPERATING and row["kind"] not in NOT_OPERATING


def latest_actual_years(path: Path) -> dict[str, str]:
    """{area code: the year the WEO file names as its latest actual annual data} from the group lines of the file."""
    data = path.read_bytes()
    if len(data) > MAX_BYTES or b"<!DOCTYPE" in data or b"<!ENTITY" in data:  # as the reader of `General tools/economy_files.py`: a file that declares a document type or entities is not parsed
        raise SystemExit(f"refused | too large, or declares a document type or entities | {path.name}")
    found = {}
    for element in ElementTree.fromstring(data).iter():
        year = re.search(r"\d{4}", element.get("LATEST_ACTUAL_ANNUAL_DATA") or "")  # a plain year, or a fiscal year written FY2024/25: the first of its two years, so that no projection counts as actual
        if element.tag.rsplit("}", 1)[-1] == "Group" and element.get("COUNTRY") and year:
            found[element.get("COUNTRY")] = year.group(0)
    return found


def imf_by_economy() -> dict[str, dict]:
    """{two-letter economy code: what the five files hold for it}."""
    spec = importlib.util.spec_from_file_location("economy_files_for_imf_coverage", PROJECT / "General tools" / "economy_files.py")
    reader = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = reader
    spec.loader.exec_module(reader)
    two_letters = {about["iso3"]: code for code, about in reader.world_bank_countries(COUNTRIES).items()}
    two_letters.update(EXTRA_CODES)
    found: dict[str, dict] = {}
    for name in FILES.values():
        if (IMF / name).stat().st_size > MAX_BYTES:
            raise SystemExit(f"refused | larger than MAX_BYTES | {name}")
    actual = latest_actual_years(IMF / FILES["WEO"])
    candidates: dict[tuple[str, str], list] = {}
    for item in reader.sdmx_series(IMF / FILES["WEO"]):
        area = two_letters.get(item["dimensions"].get("COUNTRY", ""))
        if area and item["dimensions"].get("INDICATOR") == "GGXWDG_NGDP":
            last = actual.get(item["dimensions"]["COUNTRY"], "")
            entry = found.setdefault(area, {})
            entry["weo_latest_actual_year"] = last
            entry["weo_years"] = in_window(item["values"], "year", last)
    for item in reader.sdmx_series(IMF / FILES["GDD"]):
        area = two_letters.get(item["dimensions"].get("COUNTRY", ""))
        column = {"F3T4_PS_POGDP_PT": "gdd_private_years", "FL_S13_POGDP_PT": "gdd_government_years", "F3T4_S14_POGDP_PT": "gdd_households_years", "F3T4_S11_POGDP_PT": "gdd_corporations_years"}.get(item["dimensions"].get("INDICATOR", ""))
        if area and column:
            found.setdefault(area, {})[column] = in_window(item["values"], "year")
    for name in ("QNEA", "QNEA, second fetch"):
        for item in reader.sdmx_series(IMF / FILES[name]):
            dimensions = item["dimensions"]
            area, indicator, label = two_letters.get(dimensions.get("COUNTRY", "")), dimensions.get("INDICATOR", ""), f"{dimensions.get('INDICATOR', '')} {dimensions.get('S_ADJUSTMENT', '')}"
            if not area or dimensions.get("TYPE_OF_TRANSFORMATION") != "XDC":
                continue
            if dimensions.get("PRICE_TYPE") == "Q" and indicator == "B1GQ":
                candidates.setdefault((area, "gdp"), []).append((label, item["values"], "quarter"))
            elif dimensions.get("PRICE_TYPE") == "Q" and indicator in ("P3_S14", "P3_S1M", "P3_PS"):
                candidates.setdefault((area, "consumption"), []).append((label, item["values"], "quarter"))
            elif dimensions.get("PRICE_TYPE") == "V" and indicator == "D1":
                candidates.setdefault((area, "compensation"), []).append((label, item["values"], "quarter"))
    for item in reader.sdmx_series(IMF / FILES["CPI"]):
        dimensions = item["dimensions"]
        area = two_letters.get(dimensions.get("COUNTRY", ""))
        if area and dimensions.get("COICOP_1999") == "_T" and dimensions.get("TYPE_OF_TRANSFORMATION") == "IX" and dimensions.get("FREQUENCY") == "M":
            found.setdefault(area, {})["cpi_months"] = max(found.get(area, {}).get("cpi_months", 0), in_window(item["values"], "month"))
    for item in reader.sdmx_series(IMF / FILES["LS"]):
        dimensions = item["dimensions"]
        area, kind = two_letters.get(dimensions.get("COUNTRY", "")), KIND_OF_FREQUENCY.get(dimensions.get("FREQUENCY", ""))
        what = {("WR", "IX"): "wage", ("U", "PT"): "unemployment"}.get((dimensions.get("INDICATOR"), dimensions.get("TYPE_OF_TRANSFORMATION")))
        if area and kind and what:
            candidates.setdefault((area, what), []).append((dimensions["FREQUENCY"], item["values"], kind))
    for (area, what), series in candidates.items():
        count, label, kind = best(series)
        entry = found.setdefault(area, {})
        entry[f"{what}_periods"], entry[f"{what}_series"], entry[f"{what}_kind"] = count, label, kind
    return found


def rows_of_the_table() -> list[dict]:
    imf = imf_by_economy()
    companies = table(COVERAGE / "companies.tsv")
    complete = {row["company_number"]: row for row in table(COMPLETENESS)}
    by_economy: dict[str, Counter] = {}
    for row in companies:
        counts = by_economy.setdefault(row["home_economy"], Counter())
        counts["companies"] += 1
        counts["covered"] += row["covered"] == "yes"
        counts["processed with a profit figure"] += row["processed"] == "yes" and row["profit_figure"] == "yes"
        about = complete.get(row["company_number"])
        if about is not None:
            counts["with a symbol"] += about["listing"] != "no symbol"
            counts["core"] += is_core(about)
    rows = []
    for economy in table(COVERAGE / "economies.tsv"):
        code = economy["home_economy"]
        if len(code) != 2:  # the line of the companies without a home economy: no economy to look up
            continue
        held, counts = imf.get(code, {}), by_economy.get(code, Counter())
        gdp, consumption = held.get("gdp_periods", 0), held.get("consumption_periods", 0)
        debt_years = min(held.get("weo_years", 0), held.get("gdd_private_years", 0))
        row = {"home_economy": code, "name": economy["name"], "tier": economy["tier"], "covered": economy["covered"], "companies": counts["companies"], "companies_covered": counts["covered"],
               "companies_processed_with_a_profit_figure": counts["processed with a profit figure"], "companies_with_a_symbol": counts["with a symbol"], "companies_with_profit_5_years_of_price_and_an_operating_business": counts["core"],
               "bis_quarters_of_64_private_debt": economy["bis_quarters_of_64_private_debt"], "bis_quarters_of_64_government_debt": economy["bis_quarters_of_64_government_debt"],
               "weo_government_debt_actual_years_of_16": held.get("weo_years", 0), "weo_latest_actual_year": held.get("weo_latest_actual_year", ""),
               "gdd_private_debt_years_of_15": held.get("gdd_private_years", 0), "gdd_government_debt_years_of_15": held.get("gdd_government_years", 0), "gdd_household_debt_years_of_15": held.get("gdd_households_years", 0),
               "gdd_corporate_debt_years_of_15": held.get("gdd_corporations_years", 0),
               "qnea_real_gdp_quarters_of_64": gdp, "qnea_real_gdp_series": held.get("gdp_series", ""), "qnea_real_household_consumption_quarters_of_64": consumption, "qnea_real_household_consumption_series": held.get("consumption_series", ""),
               "qnea_compensation_of_employees_quarters_of_64": held.get("compensation_periods", 0), "qnea_compensation_of_employees_series": held.get("compensation_series", ""),
               "cpi_months_of_192": held.get("cpi_months", 0), "wage_rate_periods": held.get("wage_periods", 0), "wage_rate_frequency": held.get("wage_series", ""),
               "unemployment_rate_periods": held.get("unemployment_periods", 0), "unemployment_rate_frequency": held.get("unemployment_series", ""),
               "imf_output_and_spending_by_the_quarter": "yes" if enough(gdp, "quarter") and enough(consumption, "quarter") else "no",
               "imf_prices_by_the_month": "yes" if enough(held.get("cpi_months", 0), "month") else "no",
               "imf_both_debt_series_by_the_year": "yes" if enough(debt_years, "year") else "no",
               "imf_wage_rate_enough": "yes" if enough(held.get("wage_periods", 0), held.get("wage_kind", "")) else "no"}
        rows.append(row)
    return rows


def print_counts(rows: list[dict]) -> dict:
    counts: dict[str, object] = {}
    covered = [row for row in rows if row["covered"] == "yes"]
    outside = [row for row in rows if row["covered"] != "yes"]
    counts["home economies with a company"] = len(rows)
    counts["covered economies"] = len(covered)
    print(f"economies | with a company {len(rows)} | covered {len(covered)} | outside coverage {len(outside)}")

    def lacking(group: list[dict], column: str) -> list[str]:
        return sorted(row["home_economy"] for row in group if row[column] != "yes")

    for label, test in (("WEO government debt, 12 or more actual years", lambda row: int(row["weo_government_debt_actual_years_of_16"]) >= 12), ("GDD private debt, 12 or more years", lambda row: int(row["gdd_private_debt_years_of_15"]) >= 12),
                        ("GDD household debt, 12 or more years", lambda row: int(row["gdd_household_debt_years_of_15"]) >= 12),
                        ("QNEA real GDP, 48 or more quarters", lambda row: int(row["qnea_real_gdp_quarters_of_64"]) >= 48), ("QNEA real private consumption, 48 or more quarters", lambda row: int(row["qnea_real_household_consumption_quarters_of_64"]) >= 48),
                        ("QNEA compensation of employees, 48 or more quarters", lambda row: int(row["qnea_compensation_of_employees_quarters_of_64"]) >= 48),
                        ("CPI, 144 or more months", lambda row: row["imf_prices_by_the_month"] == "yes"), ("wage rate, three quarters of the window", lambda row: row["imf_wage_rate_enough"] == "yes"),
                        ("unemployment rate, any series", lambda row: int(row["unemployment_rate_periods"]) > 0)):
        have = [row["home_economy"] for row in covered if test(row)]
        counts[f"covered economies with {label}"] = len(have)
        print(f"covered economies | {label} | {len(have)} of {len(covered)} | without: {' '.join(sorted(row['home_economy'] for row in covered if not test(row))) or 'none'}")
    for row in covered:
        if row["tier"] == "C" or row["home_economy"] in ("HK", "IL", "SG"):
            print(f"covered, detail | {row['home_economy']} {row['name']} | tier {row['tier']} | real GDP quarters {row['qnea_real_gdp_quarters_of_64']} ({row['qnea_real_gdp_series']}) | real household consumption quarters {row['qnea_real_household_consumption_quarters_of_64']}"
                  f" ({row['qnea_real_household_consumption_series']}) | CPI months {row['cpi_months_of_192']} | wage rate periods {row['wage_rate_periods']} ({row['wage_rate_frequency']}) | GDD household debt years {row['gdd_household_debt_years_of_15']}")
    three = [row for row in outside if row["imf_output_and_spending_by_the_quarter"] == "yes" and row["imf_prices_by_the_month"] == "yes" and row["imf_both_debt_series_by_the_year"] == "yes"]
    two = [row for row in outside if row not in three and row["imf_prices_by_the_month"] == "yes" and row["imf_both_debt_series_by_the_year"] == "yes"]
    for label, group in (("outside coverage, IMF has output and spending by the quarter, prices by the month and both debt series by the year", three), ("outside coverage, IMF has prices by the month and both debt series by the year, not both quarterly series", two),
                         ("outside coverage, neither", [row for row in outside if row not in three and row not in two])):
        totals = {key: sum(int(row[key]) for row in group) for key in ("companies", "companies_processed_with_a_profit_figure", "companies_with_a_symbol", "companies_with_profit_5_years_of_price_and_an_operating_business")}
        counts[label] = {"economies": len(group), **totals}
        print(f"{label} | economies {len(group)} | companies {totals['companies']} | processed with a profit figure {totals['companies_processed_with_a_profit_figure']} | with a symbol {totals['companies_with_a_symbol']}"
              f" | with profit, 5 years of price and an operating business {totals['companies_with_profit_5_years_of_price_and_an_operating_business']}")
        for row in sorted(group, key=lambda item: -int(item["companies"])):
            print(f"   {row['home_economy']} {row['name']} | tier {row['tier']} | companies {row['companies']} | processed with a profit figure {row['companies_processed_with_a_profit_figure']} | core {row['companies_with_profit_5_years_of_price_and_an_operating_business']}"
                  f" | BIS private debt quarters {row['bis_quarters_of_64_private_debt']} | real GDP q {row['qnea_real_gdp_quarters_of_64']} | consumption q {row['qnea_real_household_consumption_quarters_of_64']} | CPI months {row['cpi_months_of_192']}"
                  f" | WEO years {row['weo_government_debt_actual_years_of_16']} | GDD private years {row['gdd_private_debt_years_of_15']}")
    return counts


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("build")
    build.add_argument("--overwrite", action="store_true", help="replace this program's own two files")
    commands.add_parser("show")
    arguments = parser.parse_args(argv)
    rows = rows_of_the_table()
    counts = print_counts(rows)
    if arguments.command == "build":
        if (OUT_TABLE.exists() or OUT_RECORD.exists()) and not arguments.overwrite:
            print("refused | the table exists; pass --overwrite to replace it")
            return 2
        with open(OUT_TABLE, "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        OUT_RECORD.write_text(json.dumps({"what": "what the IMF's data sets hold for the home economies; see the program's text", "written": time.strftime("%Y-%m-%dT%H:%M:%S"), "code_sha256": sha256_of(Path(__file__)),
                                          "inputs": {name: sha256_of(IMF / name) for name in FILES.values()}, "window": [FIRST_YEAR, LAST_YEAR], "enough": ENOUGH, "counts": counts}, indent=1), encoding="utf-8")
        print(f"table | {OUT_TABLE.name} | rows {len(rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
