#!/usr/bin/env python3
"""Tier C (China, Malaysia, the Russian Federation): which measures are on disk, and what a conversion of currencies does to a profit outcome.

Written by the AI (Claude Fable 5.2) on 2026-11-27 for the student's questions of 14:38 (decision record, entry 385): would tier C need more data for the measures of the register, and can values be brought into units common to the whole data set cheaply, for example with one fixed dollar value per currency.
It reads tables and downloads of the project and changes none. The part on profit uses the training side only (decision record, entry 144).

Printed:
  1. for each tier C economy: companies; the BIS debt series on disk; for each of the 14 yearly World Bank indicators on disk the years 2010 to 2025 with a value; the families in the lists of areas read
  2. the reporting currencies of the tier C companies
  3. for training-side companies in coverage that report in another currency than the dollar: pairs of fiscal years in which profit rose or fell in the company's own currency, and in how many of them the direction is the other way round
     after conversion into dollars at each year's average exchange rate. With one fixed rate per currency the direction cannot change: both years are multiplied by the same positive number.
  4. the yearly change of each tier C currency against the dollar
It writes one table (refuses to replace it unless --overwrite is given). Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
TIER_C = ("CN", "MY", "RU")
YEARS = [str(year) for year in range(2010, 2026)]


def table(path: Path):
    with open(path, encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle, delimiter="\t")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--overwrite", action="store_true")
    arguments = parser.parse_args()
    out = HERE / "tier C - direction of profit in own currency and in dollars.tsv"
    if out.exists() and not arguments.overwrite:
        print(f"refused | the table exists; pass --overwrite to replace it | {out.name}")
        return 2
    spec = importlib.util.spec_from_file_location("economy_files", VARIANT / "General tools" / "economy_files.py")
    economy = importlib.util.module_from_spec(spec)
    sys.modules["economy_files"] = economy
    spec.loader.exec_module(economy)
    downloads = VARIANT / "Data downloads"
    coverage = {row["home_economy"]: row for row in table(VARIANT / "Processed data" / "Collection coverage" / "economies.tsv")}
    countries = economy.world_bank_countries(downloads / "World Bank" / "countries.json")
    for code in TIER_C:
        row = coverage[code]
        print(f"economy {code} | {row['name']} | tier {row['tier']} | companies {row['companies']} | with profit by fiscal year {row['with_profit_by_fiscal_year']} | with 5 or more fiscal years of profit and price {row['with_5_or_more_fiscal_years_of_profit_and_price']} | "
              f"BIS quarters of 64: government debt {row['bis_quarters_of_64_government_debt']}, private debt {row['bis_quarters_of_64_private_debt']} | in the lists read: " + "; ".join(f"{key[20:]} {value or 'NONE'}" for key, value in row.items() if key.startswith("in the lists read: ")))
        years = []
        for indicator, label in economy.WORLD_BANK_INDICATORS.items():
            values = economy.world_bank_values(economy.world_bank_file(downloads, indicator)).get(countries[code]["iso3"], {})
            years.append((sum(1 for year in YEARS if year in values), indicator, label))
        print(f"economy {code} | yearly World Bank indicators, years of 16 with a value | " + "; ".join(f"{indicator} {count}" for count, indicator, _label in years))
        print(f"economy {code} | indicators with all 16 years {sum(1 for count, _i, _l in years if count == 16)} of 14 | in constant 2015 U.S. dollars with 15 or more years: " + ", ".join(indicator for count, indicator, label in years if 'constant 2015 US$' in label and count >= 15))
    companies = {row["company_number"]: row for row in table(HERE / "companies - home economy and completeness.tsv")}
    covered = {row["company_number"] for row in table(VARIANT / "Processed data" / "Collection coverage" / "companies.tsv") if row["covered"] == "yes"}
    for code in TIER_C:
        members = [row for row in companies.values() if row["home_economy"] == code]
        print(f"economy {code} | reporting currencies of its companies | {dict(Counter(row['reporting_currency'] or '(none known)' for row in members).most_common())}")
    area_of = {row["company_number"]: row["area_of_the_exchange_rate"] for row in table(HERE / "sizes in U.S. dollars of companies that report in another currency.tsv")}
    rates = economy.bis_values(downloads / economy.BIS_FILES["exchange rate against the U.S. dollar, yearly average"][0], "REF_AREA")
    history = defaultdict(dict)
    for row in table(VARIANT / "Processed data" / "Company profit" / "profit by company and year.tsv"):
        number = row["company_number"]
        if number in covered and number in area_of and companies[number]["side"] == "training" and row["unit"] == companies[number]["reporting_currency"]:
            history[number][int(row["fiscal_year_end"][:4])] = float(row["profit"])
    counts = defaultdict(Counter)
    for number, by_year in history.items():
        area = area_of[number]
        group = companies[number]["home_economy"] if companies[number]["home_economy"] in TIER_C else "other covered economies"
        for year, profit in by_year.items():
            before = by_year.get(year - 1)
            rate_now, rate_before = rates.get(area, {}).get(str(year)), rates.get(area, {}).get(str(year - 1))
            if before is None or not 2011 <= year <= 2025 or profit == before or not rate_now or not rate_before:
                continue
            own = profit > before
            dollars = profit / rate_now > before / rate_before
            for name in (group, "all"):
                counts[name]["pairs"] += 1
                counts[name]["direction differs"] += own != dollars
                counts[name]["companies " + number] = 1
    rows = []
    for name in list(TIER_C) + ["other covered economies", "all"]:
        counter = counts[name]
        if not counter["pairs"]:
            continue
        rows.append({"group": name, "companies": sum(1 for key in counter if key.startswith("companies ")), "pairs_of_fiscal_years": counter["pairs"], "direction_differs_at_yearly_rates": counter["direction differs"],
                     "percent": f"{counter['direction differs'] / counter['pairs'] * 100:.2f}", "direction_differs_at_one_fixed_rate": 0})
        print("profit pairs, training side, own currency against dollars at each year's rate | " + " | ".join(f"{key} {value}" for key, value in rows[-1].items()))
    for code in TIER_C:
        moves = [abs(rates[code][year] / rates[code][str(int(year) - 1)] - 1) * 100 for year in YEARS[1:] if year in rates.get(code, {}) and str(int(year) - 1) in rates[code]]
        print(f"currency of {code} against the dollar, yearly average | years {len(moves)} | mean absolute change in percent {statistics.fmean(moves):.2f} | largest {max(moves):.2f} | rate in 2015 {rates[code]['2015']:.4f} | rate in 2010 {rates[code]['2010']:.4f} | rate in 2025 {rates[code].get('2025', float('nan')):.4f}")
    with open(out, "w" if arguments.overwrite else "x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"table | {out.name} | rows {len(rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
