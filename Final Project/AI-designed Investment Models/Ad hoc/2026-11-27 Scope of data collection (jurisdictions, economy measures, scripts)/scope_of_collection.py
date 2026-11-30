#!/usr/bin/env python3
"""Which companies and which economies have the most complete data, and what each way of narrowing the collection keeps and loses.

Written by the AI (Claude Fable 5.2) on 2026-11-27 at the student's order of 09:40 (decision record, entry 368). It is analysis for a
decision of the student. It decides nothing, removes no company and changes no file of the project; it writes new tables into its own folder.

Commands (each prints labels and numbers and writes new tab-separated tables into --out-folder; an existing table is refused unless
--overwrite is given by the person who runs it):
  companies    one row per company of the company list: home economy, the path its data came by, how complete its items are, the span of its prices
  economies    one row per home economy: its companies, the economy series on disk, the sources read on 2026-11-27, and a tier
  options      what each way of narrowing the collection keeps: how many companies, and how they spread over kinds of company and over economies
  usefulness   short partial analyses on the TRAINING side of the master split: how profit outcomes of companies, and the return of the
               U.S. market, moved with the economy measures that are on disk

Rules that are the AI's own, made for this analysis and not ruled by the student:
  HOME ECONOMY of a company. (1) If its tagged profit is reported in a currency other than the U.S. dollar: the country of that currency
  (for the euro: the address country if it is a member of the euro area, else "XM", euro area, member not known). (2) Otherwise the
  country of the business address in the company list, or the country read from the cover page of its report. (3) An address in a place
  where companies register while doing business elsewhere gives no home economy ("registration address"). The lists of currencies, of
  euro-area members and of such places are from the AI's memory. The student's ruling in force (measure E08) is "country of listing or
  reporting"; an address or a currency does not say where a company earns its income.
  PRICE SPAN of a company. For an ended stock the two dates of the ticker key. For a current ticker the first and last date of the row
  with the same ticker among the U.S.-dollar stocks of Tiingo's list of supported tickers (the row with the latest last date).
  TIERS of economies: defined in `tier_of` below.

Reads only files of the project (paths relative to the variant folder) through `General tools/economy_files.py` and `General tools/data_loader.py`.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import math
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
FEATURES = "Ad hoc/2026-11-27 Extraction check preparation and jurisdiction scan/company features.tsv"
READINGS = HERE / "sources read on 2026-11-27 at DBnomics.tsv"
FIRST_YEAR, LAST_YEAR = 2010, 2025
CURRENCY_ECONOMY = {"CNY": "CN", "CAD": "CA", "JPY": "JP", "BRL": "BR", "GBP": "GB", "ILS": "IL", "HKD": "HK", "SGD": "SG", "MYR": "MY", "AUD": "AU", "CHF": "CH", "TWD": "TW",
                    "MXN": "MX", "INR": "IN", "KRW": "KR", "ARS": "AR", "ZAR": "ZA", "RUB": "RU", "PEN": "PE", "VND": "VN", "SEK": "SE", "DKK": "DK", "NOK": "NO", "NZD": "NZ",
                    "CLP": "CL", "COP": "CO", "PHP": "PH", "IDR": "ID", "THB": "TH", "TRY": "TR", "PLN": "PL"}
EURO_AREA = {"AT", "BE", "CY", "EE", "FI", "FR", "DE", "GR", "IE", "IT", "LV", "LT", "LU", "MT", "NL", "PT", "SK", "SI", "ES", "HR"}
REGISTRATION_PLACES = {"KY", "BM", "VG", "JE", "GG", "IM", "BS", "MH", "PA", "CW", "AN", "MU", "SC", "BZ", "GI", "LI", "MC"}
PATH_PROFIT, PATH_TEXT, PATH_TAGS_ONLY, PATH_STATEMENTS, PATH_NONE = ("tagged facts, profit by fiscal year", "report text", "tagged facts, no profit by fiscal year",
                                                                       "statement files only", "none of these")
NOT_OPERATING = ("shell company formed to buy a business", "commodity pool or trust holding one asset")
SIZE_BUCKETS = (("below 10 million", 0.0, 1e7), ("10 to 100 million", 1e7, 1e8), ("100 million to 1 billion", 1e8, 1e9), ("1 to 10 billion", 1e9, 1e10), ("10 billion or more", 1e10, math.inf))
BIS_QUARTERLY = ("credit to general government", "credit to the private non-financial sector", "credit to households", "credit to non-financial corporations",
                 "debt service ratio of the private non-financial sector")
ENOUGH_QUARTERS, ENOUGH_YEARS, ALL_QUARTERS, ALL_YEARS = 48, 12, 64, 16
MIN_PAIRS_IN_A_CELL = 20
_TOOLS: dict = {}


def tool(name: str):
    """Return a module of `General tools`, loaded by its path once."""
    if name not in _TOOLS:
        spec = importlib.util.spec_from_file_location(name, VARIANT / "General tools" / f"{name}.py")
        made = importlib.util.module_from_spec(spec)
        sys.modules[name] = made
        spec.loader.exec_module(made)
        _TOOLS[name] = made
    return _TOOLS[name]


def table(path: Path, delimiter: str = "\t"):
    """Return the rows of a table as dictionaries, read as a stream by the project's loader."""
    return tool("data_loader").rows_of(Path(path), delimiter)


def write_new_table(path: Path, columns: list[str], rows: list[dict], overwrite: bool) -> None:
    """Write a tab-separated table; an existing file is replaced only with overwrite."""
    with open(path, "w" if overwrite else "x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def home_economy(address: str, currency: str) -> tuple[str, str]:
    """Return (home economy, what it rests on) by the AI's rule of this file's description."""
    if currency and currency != "USD":
        if currency == "EUR":
            return (address, "currency and address") if address in EURO_AREA else ("XM", "currency (euro, member not known)")
        if currency in CURRENCY_ECONOMY:
            return CURRENCY_ECONOMY[currency], "currency"
    if address:
        return ("", "registration address") if address in REGISTRATION_PLACES else (address, "address")
    return "", "not known"


def size_bucket(text: str) -> str:
    """Return the size bucket of a largest total-assets figure in U.S. dollars, or 'not on file'."""
    try:
        value = float(text)
    except (TypeError, ValueError):
        return "not on file"
    for name, low, high in SIZE_BUCKETS:
        if low <= value < high:
            return name
    return "not on file"


def months_covered(spans: list[tuple[str, str]], months: list[str]) -> int:
    """Return how many of the months lie in at least one span of ISO dates (first day, last day)."""
    return sum(1 for month in months if any(first <= month + "-31" and last >= month + "-01" for first, last in spans))


def tiingo_spans(path: Path) -> dict[str, tuple[str, str]]:
    """Return {ticker: (first date, last date)} for the U.S.-dollar stocks of Tiingo's list; of several rows with one ticker, the one with the latest last date."""
    spans: dict[str, tuple[str, str]] = {}
    for row in table(path, ","):
        if row.get("assetType") != "Stock" or row.get("priceCurrency") != "USD" or not row.get("startDate") or not row.get("endDate"):
            continue
        ticker = row["ticker"].upper()
        if ticker not in spans or row["endDate"] > spans[ticker][1]:
            spans[ticker] = (row["startDate"], row["endDate"])
    return spans


def company_rows(variant: Path) -> list[dict]:
    """Return one dictionary per company of the company list with everything the command `companies` writes."""
    economy = tool("economy_files")
    months = economy.periods_between("month", FIRST_YEAR, LAST_YEAR)
    side = {row["unit"]: row["side"] for row in table(variant / "Data splits/master/units.csv", ",")}
    features = {row["company"]: row for row in table(variant / FEATURES)}
    items = {row["company_number"]: row for row in table(variant / "Processed data/Essential items/items by company.tsv")}
    size = {row["company_number"]: row["largest_total_assets_usd"] for row in table(variant / "Processed data/Essential items/size by company.tsv")}
    revenue = {row["company_number"]: row["revenue_period_ends_not_zero"] for row in table(variant / "Processed data/Essential items/revenue by company.tsv")}
    years, units, forms, year_ends = defaultdict(set), defaultdict(Counter), defaultdict(Counter), defaultdict(list)
    for row in table(variant / "Processed data/Company profit/profit by company and year.tsv"):
        number = row["company_number"]
        units[number][row["unit"]] += 1
        forms[number][row["form"].replace("/A", "")] += 1
        if FIRST_YEAR <= int(row["fiscal_year_end"][:4]) <= LAST_YEAR:
            years[number].add(row["fiscal_year_end"][:4])
            year_ends[number].append(row["fiscal_year_end"])
    listed = tiingo_spans(variant / "Data downloads/Tiingo/supported_tickers.zip (unpacked)/supported_tickers.csv")
    symbols = defaultdict(list)
    for row in table(variant / "Processed data/Ticker to company key/key.tsv"):
        if row["state"] == "ended" and row["first_trading_date"] and row["last_trading_date"]:
            span = (row["first_trading_date"], row["last_trading_date"])
        else:
            span = listed.get(row["symbol"].upper())
        symbols[row["company_number"]].append((row["symbol"], row["state"], span))
    rows = []
    for company in table(variant / "Processed data/Company list/companies.tsv"):
        number = company["company_number"]
        feature, item = features[number], items.get(number, {})
        address = company["country_of_business_address"] or feature["country_on_cover_page"]
        currency = units[number].most_common(1)[0][0] if number in units else ""
        form = forms[number].most_common(1)[0][0] if number in forms else feature["text_form"]
        home, basis = home_economy(address, currency)
        if number in units:
            path = PATH_PROFIT
        elif feature["in_text_path"] == "yes":
            path = PATH_TEXT
        elif item.get("has_file_of_tagged_facts") == "yes":
            path = PATH_TAGS_ONLY
        elif feature["in_statement_files"] == "yes":
            path = PATH_STATEMENTS
        else:
            path = PATH_NONE
        has = {"has_total_assets": int(item.get("assets_annual") or 0) > 0, "has_equity": int(item.get("equity_annual") or 0) > 0, "has_cash_from_operations": int(item.get("cash_ops_annual") or 0) > 0,
               "has_shares": int(item.get("shares_any") or 0) > 0, "has_capital_expenditure": int(item.get("capex_annual") or 0) > 0, "has_revenue": int(revenue.get(number) or 0) > 0}
        spans = [span for _symbol, _state, span in symbols.get(number, []) if span]
        states = {state for _symbol, state, _span in symbols.get(number, [])}
        rows.append({
            "company_number": number, "side": side.get(number, ""), "industry_division": company["industry_division"] or "no code", "kind": feature["kind"], "finer_kind": feature["finer_kind"],
            "size_category": company["size_category"], "address_country": address, "reporting_currency": currency,
            "form_family": "20-F or 40-F" if form in ("20-F", "40-F") else ("10-K or 10-Q" if form else ""), "home_economy": home, "home_basis": basis, "data_path": path,
            "profit_years_2010_2025": len(years.get(number, ())), "items_of_6": sum(has.values()), **{name: "yes" if value else "no" for name, value in has.items()},
            "largest_total_assets": size_bucket(size.get(number, "")), "symbols": len(symbols.get(number, [])),
            "listing": "current ticker" if "current" in states else ("ended stock only" if states else "no symbol"),
            "symbols_without_a_price_span": sum(1 for _symbol, _state, span in symbols.get(number, []) if not span),
            "price_first": min((span[0] for span in spans), default=""), "price_last": max((span[1] for span in spans), default=""),
            "price_months_2010_2025": months_covered(spans, months) if spans else ("" if symbols.get(number) else 0),
            "years_with_profit_and_price": sum(1 for year_end in year_ends.get(number, []) if any(first <= year_end <= last for first, last in spans)),
            "first_report_year": company["first_quarter"][:4], "last_report_year": company["last_quarter"][:4],
        })
    return rows


COMPANY_COLUMNS = ["company_number", "side", "industry_division", "kind", "finer_kind", "size_category", "address_country", "reporting_currency", "form_family", "home_economy", "home_basis",
                   "data_path", "profit_years_2010_2025", "items_of_6", "has_total_assets", "has_equity", "has_cash_from_operations", "has_shares", "has_capital_expenditure", "has_revenue",
                   "largest_total_assets", "symbols", "listing", "symbols_without_a_price_span", "price_first", "price_last", "price_months_2010_2025", "years_with_profit_and_price",
                   "first_report_year", "last_report_year"]


def command_companies(arguments: argparse.Namespace) -> int:
    rows = company_rows(VARIANT)
    write_new_table(Path(arguments.out_folder) / "companies - home economy and completeness.tsv", COMPANY_COLUMNS, rows, arguments.overwrite)
    print(f"companies | {len(rows)}")
    for column in ("data_path", "home_basis", "listing", "items_of_6", "largest_total_assets"):
        for value, count in sorted(Counter(str(row[column]) for row in rows).items(), key=lambda pair: -pair[1]):
            print(f"{column} | {value} | {count}")
    with_symbol = [row for row in rows if row["symbols"]]
    print(f"companies with a symbol | {len(with_symbol)} | of them with a price span on file | {sum(1 for row in with_symbol if row['price_first'])}")
    for low, high, label in ((0, 0, "0"), (1, 2, "1 to 2"), (3, 4, "3 to 4"), (5, 9, "5 to 9"), (10, 16, "10 to 16")):
        print(f"fiscal years with profit and a listed price | {label} | {sum(1 for row in rows if low <= row['years_with_profit_and_price'] <= high)}")
    return 0


def read_companies(folder: Path) -> list[dict]:
    """Return the rows of the table that the command `companies` wrote, numbers as integers."""
    rows = []
    for row in table(folder / "companies - home economy and completeness.tsv"):
        for column in ("profit_years_2010_2025", "items_of_6", "symbols", "years_with_profit_and_price"):
            row[column] = int(row[column] or 0)
        rows.append(row)
    return rows


def economy_series(downloads: Path) -> dict:
    """Return the economy series on disk: {"bis": {name: {area: {period: value}}}, "wb": {indicator: {iso3: {year: value}}}, "countries": {iso2: {...}}, "fx": {area: {year: value}}}."""
    economy = tool("economy_files")
    return {"bis": {name: economy.bis_values(downloads / economy.BIS_FILES[name][0], economy.BIS_FILES[name][1]) for name in BIS_QUARTERLY},
            "fx": economy.bis_values(downloads / economy.BIS_FILES["exchange rate against the U.S. dollar, yearly average"][0], "REF_AREA"),
            "wb": {indicator: economy.world_bank_values(economy.world_bank_file(downloads, indicator)) for indicator in economy.WORLD_BANK_INDICATORS},
            "countries": economy.world_bank_countries(downloads / "World Bank" / "countries.json")}


def readings_by_area() -> tuple[list[dict], dict[str, dict[str, str]]]:
    """Return (the rows of the readings table, {area: {family: finest frequency read}}) for the areas the readings name."""
    rank = {"month": 0, "quarter": 1, "quarter and year": 1, "quarter and year (frequency per area not read)": 1, "year": 2}
    rows = list(table(READINGS))
    finest: dict[str, dict[str, str]] = defaultdict(dict)
    for row in rows:
        frequency = "editions" if row["family"].startswith("publication dates") else {0: "month", 1: "quarter", 2: "year"}[rank[row["frequency"]]]
        for area in row["key_areas_present"].split():
            earlier = finest[area].get(row["family"])
            if earlier is None or ("month", "quarter", "year", "editions").index(frequency) < ("month", "quarter", "year", "editions").index(earlier):
                finest[area][row["family"]] = frequency
    return rows, finest


def tier_of(code: str, quarters: dict[str, int], yearly_indicators: int, read: dict[str, str]) -> str:
    """Return the tier of a home economy (the AI's definition, from what is on disk and what was read on 2026-11-27).

    A: on disk, the BIS debt series of government and of the private sector for 48 or more of the 64 quarters; and, in the sources read,
       series for household income, output and consumer spending (each by the quarter or finer) and for prices (by the month), and
       publication-date editions for output and for prices. The United States is in A through its own monthly accounts on disk.
    B: the private debt series on disk, and output, consumer spending and prices as in A. No household income series by the quarter was
       found; government debt may be yearly only (the IMF's series); publication dates are not required.
    C: the private debt series on disk and prices by the month; no quarterly output series was found in the sources read.
    D: yearly World Bank series only (10 or more of the 14 indicators with 12 or more of the 16 years).
    E: less than that.   U: the company has no home economy."""
    if code == "":
        return "U no home economy"
    government = quarters["credit to general government"] >= ENOUGH_QUARTERS
    private = quarters["credit to the private non-financial sector"] >= ENOUGH_QUARTERS
    fine = lambda family: read.get(family) in ("month", "quarter")
    core = private and fine("output") and fine("consumer spending") and read.get("prices") == "month"
    if code == "US" or (core and government and fine("household income") and "publication dates: output" in read and "publication dates: prices" in read):
        return "A debt, household income, output, spending and prices by the quarter or finer, with publication dates"
    if core:
        return "B private debt, output, spending and prices by the quarter or finer"
    if private and read.get("prices") == "month":
        return "C private debt by the quarter and prices by the month"
    if yearly_indicators >= 10:
        return "D yearly series only"
    return "E less than yearly series"


def economy_rows(companies: list[dict], series: dict) -> list[dict]:
    """Return one dictionary per home economy with its companies, the series on disk, the sources read and the tier."""
    economy = tool("economy_files")
    quarters_all, years_all = set(economy.periods_between("quarter", FIRST_YEAR, LAST_YEAR)), set(economy.periods_between("year", FIRST_YEAR, LAST_YEAR))
    _rows, read = readings_by_area()
    families = ["government debt", "private debt", "household income", "output", "consumer spending", "wages", "prices", "policy rate", "exchange rate", "property prices",
                "publication dates: output", "publication dates: consumer spending", "publication dates: prices", "publication dates: wages"]
    counts = defaultdict(Counter)
    for row in companies:
        code = row["home_economy"]
        counts[code]["companies"] += 1
        counts[code]["profit by fiscal year"] += row["data_path"] == PATH_PROFIT
        counts[code]["report text"] += row["data_path"] == PATH_TEXT
        counts[code]["with a symbol"] += row["symbols"] > 0
        counts[code]["5 or more years of profit and price"] += row["years_with_profit_and_price"] >= 5
        counts[code]["training side"] += row["side"] == "training"
    rows = []
    for code in sorted(set(counts) | set(read), key=lambda value: (-counts[value]["companies"], value)):
        country = series["countries"].get(code, {})
        quarters = {name: sum(1 for period in series["bis"][name].get(code, {}) if period in quarters_all) for name in BIS_QUARTERLY}
        indicator_years = [sum(1 for year in series["wb"][indicator].get(country["iso3"], {}) if year in years_all) if country.get("iso3") else 0 for indicator in series["wb"]]
        yearly = sum(1 for number in indicator_years if number >= ENOUGH_YEARS)
        area_read = dict(read.get(code, {}))
        if code == "US":
            area_read.update({"household income": "month", "consumer spending": "month", "prices": "month"})
        row = {"home_economy": code or "(none)", "name": country.get("name") or {"": "no home economy", "XM": "euro area, member not known", "TW": "Taiwan (not in the World Bank's list)"}.get(code, "not in the World Bank's list"),
               "companies": counts[code]["companies"], "training_side": counts[code]["training side"], "with_profit_by_fiscal_year": counts[code]["profit by fiscal year"], "report_text_path": counts[code]["report text"],
               "with_a_symbol": counts[code]["with a symbol"], "with_5_or_more_years_of_profit_and_price": counts[code]["5 or more years of profit and price"],
               "world_bank_indicators_with_12_or_more_years_of_14": yearly, "bis_exchange_rate_years_of_16": sum(1 for year in series["fx"].get(code, {}) if year in years_all),
               "us_monthly_accounts_on_disk": "yes" if code == "US" else "no", "tier": tier_of(code, quarters, yearly, area_read)}
        row.update({"bis quarters of 64: " + name: quarters[name] for name in BIS_QUARTERLY})
        row.update({"read: " + family: area_read.get(family, "") for family in families})
        rows.append(row)
    return rows


def command_economies(arguments: argparse.Namespace) -> int:
    folder = Path(arguments.out_folder)
    companies = read_companies(folder)
    rows = economy_rows(companies, economy_series(VARIANT / "Data downloads"))
    write_new_table(folder / "economies - companies, series on disk, sources read, tier.tsv", list(rows[0].keys()), rows, arguments.overwrite)
    print(f"home economies with at least one company | {sum(1 for row in rows if row['companies'] and row['home_economy'] != '(none)')}")
    by_tier = defaultdict(Counter)
    for row in rows:
        for column in ("companies", "with_profit_by_fiscal_year", "with_a_symbol", "with_5_or_more_years_of_profit_and_price", "report_text_path"):
            by_tier[row["tier"]][column] += row[column]
        by_tier[row["tier"]]["economies"] += 1 if row["companies"] else 0
    for tier in sorted(by_tier):
        print(f"tier | {tier} | economies with a company | {by_tier[tier]['economies']} | companies | {by_tier[tier]['companies']} | with profit by fiscal year | {by_tier[tier]['with_profit_by_fiscal_year']} | "
              f"with a symbol | {by_tier[tier]['with_a_symbol']} | with 5 or more years of profit and price | {by_tier[tier]['with_5_or_more_years_of_profit_and_price']} | report text path | {by_tier[tier]['report_text_path']}")
    for row in rows[:28]:
        print(f"economy | {row['home_economy']} | {row['name']} | companies | {row['companies']} | profit by fiscal year | {row['with_profit_by_fiscal_year']} | symbol | {row['with_a_symbol']} | 5+ years | {row['with_5_or_more_years_of_profit_and_price']} | tier | {row['tier'][:1]}")
    return 0


def yearly_measures(series: dict) -> dict[str, dict[str, dict[str, float]]]:
    """Return {measure name: {two-letter economy: {year: value}}} for the yearly measures used to compare economies (all from files on disk)."""
    economy = tool("economy_files")
    years = economy.periods_between("year", FIRST_YEAR - 1, LAST_YEAR)
    iso3_of = {code: entry["iso3"] for code, entry in series["countries"].items()}

    def world_bank(indicator: str, transform: str) -> dict[str, dict[str, float]]:
        result = {}
        for code, iso3 in iso3_of.items():
            values = series["wb"][indicator].get(iso3, {})
            result[code] = values if transform == "level" else (economy.percent_change(values, years, 1) if transform == "percent change" else economy.difference(values, years, 1))
        return result

    def bis_yearly_change(name: str) -> dict[str, dict[str, float]]:
        result = {}
        for code, values in series["bis"][name].items():
            means = {year: economy.yearly_mean_of_quarters(values, year) for year in years}
            result[code] = economy.difference({year: value for year, value in means.items() if value is not None}, years, 1)
        return result

    return {
        "GDP growth, percent (World Bank NY.GDP.MKTP.KD.ZG)": world_bank("NY.GDP.MKTP.KD.ZG", "level"),
        "growth of household consumption, percent (World Bank NE.CON.PRVT.KD)": world_bank("NE.CON.PRVT.KD", "percent change"),
        "growth of GNI per person, percent (World Bank NY.GNP.PCAP.KD)": world_bank("NY.GNP.PCAP.KD", "percent change"),
        "inflation of consumer prices, percent (World Bank FP.CPI.TOTL.ZG)": world_bank("FP.CPI.TOTL.ZG", "level"),
        "change of the unemployment rate, points (World Bank SL.UEM.TOTL.ZS)": world_bank("SL.UEM.TOTL.ZS", "difference"),
        "real interest rate, percent (World Bank FR.INR.RINR)": world_bank("FR.INR.RINR", "level"),
        "change of the exchange rate, percent, local currency per U.S. dollar (World Bank PA.NUS.FCRF)": world_bank("PA.NUS.FCRF", "percent change"),
        "change of credit to the private sector, points of GDP (World Bank FS.AST.PRVT.GD.ZS)": world_bank("FS.AST.PRVT.GD.ZS", "difference"),
        "change of government debt, points of GDP (BIS, yearly mean of quarters)": bis_yearly_change("credit to general government"),
        "change of private non-financial debt, points of GDP (BIS, yearly mean of quarters)": bis_yearly_change("credit to the private non-financial sector"),
        "change of the debt service ratio of the private non-financial sector, points (BIS, yearly mean of quarters)": bis_yearly_change("debt service ratio of the private non-financial sector"),
    }


def spread_between_economies(counts: Counter, measure: dict[str, dict[str, float]], years: list[str]) -> tuple[float | None, float]:
    """Return (company-weighted standard deviation of a measure across home economies at one date, averaged over the years; share of the companies whose economy has the measure, averaged over the years)."""
    deviations, shares = [], []
    total = sum(counts.values())
    for year in years:
        pairs = [(measure[code][year], number) for code, number in counts.items() if code in measure and year in measure[code]]
        weight = sum(number for _value, number in pairs)
        shares.append(weight / total if total else 0.0)
        if weight:
            mean = sum(value * number for value, number in pairs) / weight
            deviations.append(math.sqrt(sum(number * (value - mean) ** 2 for value, number in pairs) / weight))
    return (sum(deviations) / len(deviations) if deviations else None), (sum(shares) / len(shares) if shares else 0.0)


def option_list(tiers: dict[str, str]) -> list[tuple[str, object]]:
    """Return the ways of narrowing as (name, test on a company row). The thresholds are shown side by side so that none is set before its numbers are seen."""
    profit = lambda row: row["data_path"] == PATH_PROFIT
    symbol = lambda row: row["symbols"] > 0
    operating = lambda row: row["finer_kind"] not in NOT_OPERATING
    tier = lambda row: tiers.get(row["home_economy"], "U")[:1]
    return [
        ("O0 every company of the list", lambda row: True),
        ("O1 profit by fiscal year from tagged facts", profit),
        ("O2 O1 and a price symbol in the ticker key", lambda row: profit(row) and symbol(row)),
        ("O3a O2 and 1 or more fiscal years with profit and a listed price", lambda row: profit(row) and row["years_with_profit_and_price"] >= 1),
        ("O3b O2 and 3 or more such years", lambda row: profit(row) and row["years_with_profit_and_price"] >= 3),
        ("O3c O2 and 5 or more such years", lambda row: profit(row) and row["years_with_profit_and_price"] >= 5),
        ("O3d O2 and 10 or more such years", lambda row: profit(row) and row["years_with_profit_and_price"] >= 10),
        ("O4 O3c without shell companies formed to buy a business and without pools or trusts holding one asset", lambda row: profit(row) and row["years_with_profit_and_price"] >= 5 and operating(row)),
        ("O5 O4 and a home economy of tier A", lambda row: profit(row) and row["years_with_profit_and_price"] >= 5 and operating(row) and tier(row) == "A"),
        ("O6 O4 and a home economy of tier A or B", lambda row: profit(row) and row["years_with_profit_and_price"] >= 5 and operating(row) and tier(row) in ("A", "B")),
        ("O7 O4 and a home economy of tier A, B or C", lambda row: profit(row) and row["years_with_profit_and_price"] >= 5 and operating(row) and tier(row) in ("A", "B", "C")),
        ("O8 O4 and the home economy United States", lambda row: profit(row) and row["years_with_profit_and_price"] >= 5 and operating(row) and row["home_economy"] == "US"),
        ("O9 O4 and a home economy other than the United States, of tier A, B or C", lambda row: profit(row) and row["years_with_profit_and_price"] >= 5 and operating(row) and row["home_economy"] != "US" and tier(row) in ("A", "B", "C")),
        ("T1 the report-text path (one report per company, read by programs and agents)", lambda row: row["data_path"] == PATH_TEXT),
        ("T2 T1 and a price symbol in the ticker key", lambda row: row["data_path"] == PATH_TEXT and symbol(row)),
        ("T3 T1 and a price span on file that reaches into 2010 to 2025", lambda row: row["data_path"] == PATH_TEXT and str(row["price_months_2010_2025"]) not in ("", "0")),
    ]


def command_options(arguments: argparse.Namespace) -> int:
    folder = Path(arguments.out_folder)
    companies = read_companies(folder)
    tiers = {(row["home_economy"] if row["home_economy"] != "(none)" else ""): row["tier"] for row in table(folder / "economies - companies, series on disk, sources read, tier.tsv")}
    series = economy_series(VARIANT / "Data downloads")
    measures = yearly_measures(series)
    years = tool("economy_files").periods_between("year", FIRST_YEAR + 1, LAST_YEAR)
    shown = ("GDP growth, percent (World Bank NY.GDP.MKTP.KD.ZG)", "inflation of consumer prices, percent (World Bank FP.CPI.TOTL.ZG)",
             "change of government debt, points of GDP (BIS, yearly mean of quarters)", "change of private non-financial debt, points of GDP (BIS, yearly mean of quarters)")
    rows = []
    for name, test in option_list(tiers):
        kept = [row for row in companies if test(row)]
        placed = Counter(row["home_economy"] for row in kept if row["home_economy"])
        total_placed = sum(placed.values())
        row = {"way of narrowing": name, "companies": len(kept), "training side": sum(1 for item in kept if item["side"] == "training"), "test side": sum(1 for item in kept if item["side"] == "test"),
               "home economies with a company": len(placed), "home economies with 30 or more": sum(1 for number in placed.values() if number >= 30),
               "companies with a home economy other than the United States": total_placed - placed.get("US", 0), "companies with no home economy": len(kept) - total_placed,
               "effective number of economies": f"{(total_placed ** 2 / sum(number ** 2 for number in placed.values())):.2f}" if total_placed else "",
               "industry divisions with 30 or more (of 11)": sum(1 for number in Counter(item["industry_division"] for item in kept).values() if number >= 30),
               "size buckets with 30 or more (of 5)": sum(1 for bucket, number in Counter(item["largest_total_assets"] for item in kept).items() if number >= 30 and bucket != "not on file"),
               "banks and lenders": sum(1 for item in kept if item["kind"] == "banks and lenders"), "insurers": sum(1 for item in kept if item["kind"] == "insurers"),
               "with an ended stock only": sum(1 for item in kept if item["listing"] == "ended stock only"), "last report before 2021": sum(1 for item in kept if item["last_report_year"] < "2021"),
               "with all 6 items in tagged facts": sum(1 for item in kept if item["items_of_6"] == 6),
               "median fiscal years with profit": statistics.median(item["profit_years_2010_2025"] for item in kept) if kept else ""}
        for measure in shown:
            deviation, share = spread_between_economies(placed, measures[measure], years)
            row["spread between economies at a date: " + measure] = "" if deviation is None else f"{deviation:.2f}"
        rows.append(row)
    # Counts only, no company is chosen: every company of O9 together with a stated number of U.S. companies of O8, to show what a capped share of the United States does to the spread between economies.
    outside = Counter(row["home_economy"] for row in companies if dict(option_list(tiers))["O9 O4 and a home economy other than the United States, of tier A, B or C"](row))
    for united_states in (500, sum(outside.values()), 2000):
        placed = outside + Counter({"US": united_states})
        total_placed = sum(placed.values())
        row = {key: "" for key in rows[0]}
        row.update({"way of narrowing": f"S{united_states} every company of O9 and {united_states} companies of O8 (counts only; no company is chosen)", "companies": total_placed,
                    "home economies with a company": len(placed), "home economies with 30 or more": sum(1 for number in placed.values() if number >= 30),
                    "companies with a home economy other than the United States": total_placed - united_states, "companies with no home economy": 0,
                    "effective number of economies": f"{(total_placed ** 2 / sum(number ** 2 for number in placed.values())):.2f}"})
        for measure in shown:
            deviation, _share = spread_between_economies(placed, measures[measure], years)
            row["spread between economies at a date: " + measure] = "" if deviation is None else f"{deviation:.2f}"
        rows.append(row)
    write_new_table(folder / "options - what each way of narrowing keeps.tsv", list(rows[0].keys()), rows, arguments.overwrite)
    for row in rows:
        print(" | ".join(f"{key} | {value}" for key, value in row.items() if not key.startswith("spread")))
    for measure in shown:
        united_states = [measures[measure].get("US", {}).get(year) for year in years]
        united_states = [value for value in united_states if value is not None]
        print(f"spread of the United States over the years 2011 to 2025 (standard deviation) | {measure} | {statistics.pstdev(united_states):.2f} | years | {len(united_states)}")
        print(f"spread between economies at a date | {measure} | " + " | ".join(f"{row['way of narrowing'][:3].strip()} {row['spread between economies at a date: ' + measure]}" for row in rows))
    return 0


def fixed_effect_slope(observations: list[tuple[str, float, float]]) -> dict:
    """Return the least-squares slope of y on x after the mean of each group is taken out of both: {"n", "groups", "slope", "standard_error", "r_squared"}.

    observations: (group, x, y). With one group it is the plain slope of a line. The standard error is the plain one of least squares; it assumes independent residuals of equal spread, which these data do not promise."""
    groups = defaultdict(list)
    for group, x, y in observations:
        groups[group].append((x, y))
    centred = []
    for members in groups.values():
        if len(members) < 2:
            continue
        mean_x, mean_y = sum(x for x, _y in members) / len(members), sum(y for _x, y in members) / len(members)
        centred.extend((x - mean_x, y - mean_y) for x, y in members)
    used_groups = sum(1 for members in groups.values() if len(members) >= 2)
    sum_xx = sum(x * x for x, _y in centred)
    degrees = len(centred) - used_groups - 1
    if sum_xx <= 0 or degrees <= 0:
        return {"n": len(centred), "groups": used_groups, "slope": None, "standard_error": None, "r_squared": None}
    slope = sum(x * y for x, y in centred) / sum_xx
    residual = sum((y - slope * x) ** 2 for x, y in centred)
    total = sum(y * y for _x, y in centred)
    return {"n": len(centred), "groups": used_groups, "slope": slope, "standard_error": math.sqrt(residual / degrees / sum_xx), "r_squared": (1.0 - residual / total) if total > 0 else None}


def profit_cells(companies: list[dict], variant: Path) -> dict[tuple[str, str], dict]:
    """Return {(home economy, year): {"pairs", "rose", "profitable"}} for TRAINING-side companies: a pair is a company's profit for a fiscal year that ends in the year and for the fiscal year that ended in the year before, in the same currency."""
    home = {row["company_number"]: row["home_economy"] for row in companies if row["side"] == "training" and row["home_economy"]}
    history = defaultdict(dict)
    for row in table(variant / "Processed data/Company profit/profit by company and year.tsv"):
        if row["company_number"] in home:
            history[row["company_number"]][int(row["fiscal_year_end"][:4])] = (float(row["profit"]), row["unit"])
    cells: dict[tuple[str, str], dict] = defaultdict(lambda: {"pairs": 0, "rose": 0, "profitable": 0})
    for number, by_year in history.items():
        for year, (profit, unit) in by_year.items():
            before = by_year.get(year - 1)
            if before is None or before[1] != unit or not FIRST_YEAR + 1 <= year <= LAST_YEAR:
                continue
            cell = cells[(home[number], str(year))]
            cell["pairs"] += 1
            cell["rose"] += profit > before[0]
            cell["profitable"] += profit > 0
    return cells


def quarterly_market_and_measures(downloads: Path, series: dict) -> tuple[list[str], dict[str, dict[str, float]]]:
    """Return (the quarters 2010-Q1 to 2025-Q4, {name: {quarter: value}}) for the U.S. market's excess return of a quarter and the changes of the U.S. measures on disk."""
    economy = tool("economy_files")
    quarters = economy.periods_between("quarter", FIRST_YEAR - 1, LAST_YEAR)
    factors = economy.french_monthly_factors(downloads / "Kenneth French data library" / "F-F_Research_Data_Factors_CSV.zip")
    bea = economy.bea_monthly_values(downloads / "BEA" / "NipaDataM.txt", {"A229RX", "DPCERX", "DPCERG"})

    def by_quarter(monthly: dict[str, float], combine) -> dict[str, float]:
        result = {}
        for quarter in quarters:
            year, number = quarter[:4], int(quarter[-1])
            values = [monthly.get(f"{year}-{month:02d}") for month in range(3 * number - 2, 3 * number + 1)]
            if all(value is not None for value in values):
                result[quarter] = combine(values)
        return result

    mean = lambda values: sum(values) / len(values)
    compounded = lambda values: 100.0 * (math.prod(1.0 + value / 100.0 for value in values) - 1.0)
    result = {"excess return of the U.S. market in the quarter, percent (Kenneth French, Mkt-RF compounded)": by_quarter({month: row["Mkt-RF"] for month, row in factors.items()}, compounded),
              "E03 growth of real disposable personal income per person, percent on the quarter before (BEA A229RX)": economy.percent_change(by_quarter(bea["A229RX"], mean), quarters, 1),
              "E06 growth of real consumer spending, percent on the quarter before (BEA DPCERX)": economy.percent_change(by_quarter(bea["DPCERX"], mean), quarters, 1),
              "rise of the PCE price index, percent on the quarter before (BEA DPCERG)": economy.percent_change(by_quarter(bea["DPCERG"], mean), quarters, 1),
              "E01 change of government debt, points of GDP on the quarter before (BIS)": economy.difference(series["bis"]["credit to general government"].get("US", {}), quarters, 1),
              "E02 change of private non-financial debt, points of GDP on the quarter before (BIS)": economy.difference(series["bis"]["credit to the private non-financial sector"].get("US", {}), quarters, 1),
              "change of the debt service ratio, points on the quarter before (BIS)": economy.difference(series["bis"]["debt service ratio of the private non-financial sector"].get("US", {}), quarters, 1)}
    return economy.periods_between("quarter", FIRST_YEAR, LAST_YEAR), result


def command_usefulness(arguments: argparse.Namespace) -> int:
    folder = Path(arguments.out_folder)
    companies = read_companies(folder)
    series = economy_series(VARIANT / "Data downloads")
    measures = yearly_measures(series)
    cells = profit_cells(companies, VARIANT)
    kept = {key: cell for key, cell in cells.items() if cell["pairs"] >= MIN_PAIRS_IN_A_CELL}
    cell_rows = [{"home_economy": code, "year": year, "pairs_of_fiscal_years": cell["pairs"], "share_with_higher_profit_percent": f"{100.0 * cell['rose'] / cell['pairs']:.2f}",
                  "share_with_a_profit_percent": f"{100.0 * cell['profitable'] / cell['pairs']:.2f}"} for (code, year), cell in sorted(kept.items())]
    write_new_table(folder / "usefulness - profit outcomes by home economy and year (training side).tsv", list(cell_rows[0].keys()), cell_rows, arguments.overwrite)
    economies_used = sorted({code for code, _year in kept})
    print(f"training-side cells of economy and year with {MIN_PAIRS_IN_A_CELL} or more pairs | {len(kept)} | economies | {len(economies_used)} | {' '.join(economies_used)}")
    print(f"pairs in these cells | {sum(cell['pairs'] for cell in kept.values())} | of them United States | {sum(cell['pairs'] for (code, _year), cell in kept.items() if code == 'US')}")
    slope_rows = []
    outcomes = {"share of companies with a higher profit than the year before, percent": "rose", "share of companies with a profit, percent": "profitable"}
    for outcome_name, field in outcomes.items():
        for measure_name, measure in measures.items():
            observations = [(code, year, measure[code][year], 100.0 * cell[field] / cell["pairs"]) for (code, year), cell in kept.items() if code in measure and year in measure[code]]
            for design, group_of in (("within an economy over the years (economy means taken out)", lambda code, year: code), ("between economies in the same year (year means taken out)", lambda code, year: year),
                                     ("United States alone over the years", None)):
                if group_of is None:
                    fitted = fixed_effect_slope([("US", x, y) for code, _year, x, y in observations if code == "US"])
                else:
                    fitted = fixed_effect_slope([(group_of(code, year), x, y) for code, year, x, y in observations])
                slope_rows.append({"analysis": "profit outcome of companies by home economy and year (training side)", "outcome": outcome_name, "measure": measure_name, "design": design,
                                   "observations": fitted["n"], "groups": fitted["groups"], "slope": "" if fitted["slope"] is None else f"{fitted['slope']:.3f}",
                                   "standard_error": "" if fitted["standard_error"] is None else f"{fitted['standard_error']:.3f}",
                                   "slope_over_standard_error": "" if not fitted["standard_error"] else f"{fitted['slope'] / fitted['standard_error']:.2f}",
                                   "r_squared": "" if fitted["r_squared"] is None else f"{fitted['r_squared']:.3f}"})
    quarters, quarterly = quarterly_market_and_measures(VARIANT / "Data downloads", series)
    market_name = next(name for name in quarterly if name.startswith("excess return"))
    for measure_name, measure in quarterly.items():
        if measure_name == market_name:
            continue
        for design, shift in (("same quarter", 0), ("the measure one quarter later than the return", 1), ("the measure one quarter earlier than the return", -1)):
            pairs = [("US", measure[quarters[position + shift]], quarterly[market_name][quarters[position]]) for position in range(len(quarters))
                     if 0 <= position + shift < len(quarters) and quarters[position + shift] in measure and quarters[position] in quarterly[market_name]]
            fitted = fixed_effect_slope(pairs)
            slope_rows.append({"analysis": "excess return of the U.S. market by quarter, 2010 to 2025", "outcome": market_name, "measure": measure_name, "design": design, "observations": fitted["n"], "groups": fitted["groups"],
                               "slope": "" if fitted["slope"] is None else f"{fitted['slope']:.3f}", "standard_error": "" if fitted["standard_error"] is None else f"{fitted['standard_error']:.3f}",
                               "slope_over_standard_error": "" if not fitted["standard_error"] else f"{fitted['slope'] / fitted['standard_error']:.2f}",
                               "r_squared": "" if fitted["r_squared"] is None else f"{fitted['r_squared']:.3f}"})
    write_new_table(folder / "usefulness - slopes.tsv", list(slope_rows[0].keys()), slope_rows, arguments.overwrite)
    for row in slope_rows:
        if row["outcome"].startswith("share of companies with a higher") or row["analysis"].startswith("excess"):
            print(f"{row['analysis'][:28]} | {row['measure'][:70]} | {row['design'][:46]} | n {row['observations']} | groups {row['groups']} | slope {row['slope']} | se {row['standard_error']} | ratio {row['slope_over_standard_error']} | R2 {row['r_squared']}")
    return 0


def main(argv: list[str]) -> int:
    global READINGS  # the option --readings replaces the table of readings for this run
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("companies", "economies", "options", "usefulness"))
    parser.add_argument("--out-folder", default=str(HERE))
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--readings", default=str(READINGS), help="the table of source readings to use; default: the table copied by hand on the morning of 2026-11-27 (added in the afternoon of 2026-11-27 for the table that a program writes from fetched files, with every area)")
    arguments = parser.parse_args(argv)
    READINGS = Path(arguments.readings)
    try:
        return {"companies": command_companies, "economies": command_economies, "options": command_options, "usefulness": command_usefulness}[arguments.command](arguments)
    except FileExistsError as error:
        print(f"refused | the table exists; give --overwrite to replace it | {error.filename}")
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
