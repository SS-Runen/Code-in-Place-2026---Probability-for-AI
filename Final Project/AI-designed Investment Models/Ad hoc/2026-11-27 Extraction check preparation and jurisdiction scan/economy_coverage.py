"""For each country: which economy series on disk cover it for 2010 to 2025, and how many of the project's companies are there.

Written by the AI (Claude Opus 5.5) on 2026-11-27 for the student's order to scan which jurisdictions have publicly accessible
economic data of the volume, completeness and granularity the project needs, against the countries of the companies.

Reads (read-only; paths relative to the variant folder):
  Data downloads/World Bank/countries.json and the 14 files "data <indicator> 1990-2025.json"   yearly series
  Data downloads/BIS/total credit_ *.csv, debt service ratio_ *.csv                              quarterly series
  Data downloads/BIS/exchange rates annual average all areas.csv                                yearly exchange rates
  Data downloads/BEA/SeriesRegister.txt (its size only)                                         monthly U.S. accounts
  Data downloads/DBnomics/dataset Eurostat nasq_10_ki.json                                      list of areas, if it holds one
  <this folder>/company features.tsv                                                            written by company_features.py
Writes one tab-separated file (--out); refuses to replace it unless --overwrite is given. Prints "label | number" lines.

Counts are of periods with a value: years 2010 to 2025 (16) for yearly series, quarters 2010-Q1 to 2025-Q4 (64) for
quarterly series. Any series of a file counts for a country (for the BIS files: any lender, valuation, unit and adjustment).
"Tier" is the finest period that a series on disk gives for the country with at least 12 of 16 years or 48 of 64 quarters:
monthly (United States only: BEA), quarterly (BIS), yearly (World Bank), none. The thresholds are the AI's choice.
"""

import argparse
import csv
import json
import os
import sys

csv.field_size_limit(10_000_000)

WORLD_BANK_INDICATORS = (
    "FP.CPI.TOTL.ZG", "FR.INR.RINR", "FS.AST.PRVT.GD.ZS", "GC.DOD.TOTL.GD.ZS", "NE.CON.GOVT.ZS", "NE.CON.PRVT.KD",
    "NE.CON.PRVT.PC.KD", "NY.ADJ.NNTY.PC.KD", "NY.GDP.MKTP.KD", "NY.GDP.MKTP.KD.ZG", "NY.GDP.PCAP.KD", "NY.GNP.PCAP.KD",
    "PA.NUS.FCRF", "SL.UEM.TOTL.ZS",
)
BIS_QUARTERLY = {
    "bis_credit_general_government_quarters": "total credit_ general government nominal_ all countries.csv",
    "bis_credit_private_non_financial_quarters": "total credit_ private non-financial_ all countries.csv",
    "bis_credit_households_quarters": "total credit_ households_ all countries.csv",
    "bis_credit_non_financial_corporations_quarters": "total credit_ non-financial corporations_ all countries.csv",
    "bis_debt_service_ratio_quarters": "debt service ratio_ private non-financial_ all countries.csv",
}
YEARS = [str(year) for year in range(2010, 2026)]
QUARTERS = [f"{year}-Q{q}" for year in range(2010, 2026) for q in range(1, 5)]


def world_bank_countries(path):
    """Return {iso2: (iso3, name, region, income)} for countries (groups left out)."""
    with open(path, encoding="utf-8") as handle:
        payload = json.load(handle)
    result = {}
    for entry in payload[1]:
        region = entry.get("region", {}).get("value", "").strip()
        if region == "Aggregates":
            continue
        result[entry["iso2Code"]] = (entry["id"], entry["name"], region, entry.get("incomeLevel", {}).get("value", "").strip())
    return result


def world_bank_years(path):
    """Return {iso3: set of years 2010..2025 with a value} for one indicator file."""
    with open(path, encoding="utf-8") as handle:
        payload = json.load(handle)
    years = {}
    for row in payload[1] or []:
        if row.get("value") is not None and row.get("date") in YEARS:
            years.setdefault(row.get("countryiso3code", ""), set()).add(row["date"])
    return years


def bis_periods(path, area_column, wanted):
    """Return {two-letter area: set of periods in `wanted` with a value} for one BIS file, read as a stream."""
    periods = {}
    with open(path, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if row.get("TIME_PERIOD") in wanted and row.get("OBS_VALUE", "") not in ("", "NaN"):
                periods.setdefault(row.get(area_column, ""), set()).add(row["TIME_PERIOD"])
    return periods


def eurostat_areas(path):
    """Return the set of area codes that a DBnomics dataset description lists, or None if it lists none."""
    with open(path, encoding="utf-8") as handle:
        payload = json.load(handle)
    docs = payload.get("datasets", {}).get("docs", [])
    for doc in docs:
        labels = doc.get("dimensions_values_labels", {})
        geo = labels.get("geo")
        if isinstance(geo, dict) and geo:
            return set(geo)
        if isinstance(geo, list) and geo:
            return {item[0] if isinstance(item, list) else item for item in geo}
    return None


def tier(us, quarterly_best, yearly_best):
    """Return the finest tier with enough periods (thresholds: 48 of 64 quarters, 12 of 16 years)."""
    if us:
        return "monthly"
    if quarterly_best >= 48:
        return "quarterly"
    if yearly_best >= 12:
        return "yearly"
    return "none"


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--variant", required=True)
    parser.add_argument("--features", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--overwrite", action="store_true")
    arguments = parser.parse_args(argv)
    if os.path.exists(arguments.out) and not arguments.overwrite:
        sys.exit(f"refused: {arguments.out} exists; give --overwrite to replace it")
    v = arguments.variant
    countries = world_bank_countries(os.path.join(v, "Data downloads/World Bank/countries.json"))
    wb = {indicator: world_bank_years(os.path.join(v, f"Data downloads/World Bank/data {indicator} 1990-2025.json")) for indicator in WORLD_BANK_INDICATORS}
    bis = {column: bis_periods(os.path.join(v, "Data downloads/BIS", name), "BORROWERS_CTY", set(QUARTERS)) for column, name in BIS_QUARTERLY.items()}
    fx = bis_periods(os.path.join(v, "Data downloads/BIS/exchange rates annual average all areas.csv"), "REF_AREA", set(YEARS))
    eurostat = eurostat_areas(os.path.join(v, "Data downloads/DBnomics/dataset Eurostat nasq_10_ki.json"))

    features = list(csv.DictReader(open(arguments.features, encoding="utf-8", newline=""), delimiter="\t"))
    all_companies, run_companies, answered = {}, {}, {}
    for row in features:
        code = row["country_in_company_list"] or row["country_on_cover_page"] or "(unknown)"
        all_companies[code] = all_companies.get(code, 0) + 1
        if row["in_run"] == "yes":
            cover = row["country_on_cover_page"] or "(unknown)"
            run_companies[cover] = run_companies.get(cover, 0) + 1
            if row["answered"] == "yes":
                answered[cover] = answered.get(cover, 0) + 1

    codes = sorted(set(all_companies) | set(run_companies), key=lambda c: -all_companies.get(c, 0))
    columns = ["country", "name", "world_bank_region", "world_bank_income", "companies_all", "companies_in_text_run",
               "answered_spot_checks", "world_bank_indicators_with_12_or_more_years", "world_bank_indicators_with_any_year",
               "world_bank_best_years"] + list(BIS_QUARTERLY) + ["bis_exchange_rate_years", "us_monthly_series_on_disk",
               "eurostat_quarterly_household_income_listed", "tier"]
    rows = []
    for code in codes:
        iso3, name, region, income = countries.get(code, ("", "", "", ""))
        wb_years = [len(wb[indicator].get(iso3, ())) for indicator in WORLD_BANK_INDICATORS] if iso3 else [0] * len(WORLD_BANK_INDICATORS)
        bis_counts = {column: len(bis[column].get(code, ())) for column in BIS_QUARTERLY}
        us = code == "US"
        row = {
            "country": code, "name": name or ("not a World Bank country" if code != "(unknown)" else "no country known"),
            "world_bank_region": region, "world_bank_income": income, "companies_all": all_companies.get(code, 0),
            "companies_in_text_run": run_companies.get(code, 0), "answered_spot_checks": answered.get(code, 0),
            "world_bank_indicators_with_12_or_more_years": sum(1 for y in wb_years if y >= 12),
            "world_bank_indicators_with_any_year": sum(1 for y in wb_years if y > 0),
            "world_bank_best_years": max(wb_years) if wb_years else 0,
            "bis_exchange_rate_years": len(fx.get(code, ())), "us_monthly_series_on_disk": "yes" if us else "no",
            "eurostat_quarterly_household_income_listed": ("unknown: no list on disk" if eurostat is None else ("yes" if code in eurostat else "no")),
        }
        row.update(bis_counts)
        row["tier"] = tier(us, max(bis_counts.values()), row["world_bank_best_years"]) if code != "(unknown)" else "no country known"
        rows.append(row)
    with open(arguments.out, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    for label, counts in (("companies_all", all_companies), ("companies_in_text_run", run_companies), ("answered_spot_checks", answered)):
        by_tier = {}
        for row in rows:
            by_tier[row["tier"]] = by_tier.get(row["tier"], 0) + row[label]
        print(f"{label} | " + " | ".join(f"{t} | {by_tier.get(t, 0)}" for t in ("monthly", "quarterly", "yearly", "none", "no country known")))
    print(f"countries listed | {len(rows)}")
    print(f"eurostat list of areas on disk | {'no' if eurostat is None else len(eurostat)}")


if __name__ == "__main__":
    main(sys.argv[1:])
