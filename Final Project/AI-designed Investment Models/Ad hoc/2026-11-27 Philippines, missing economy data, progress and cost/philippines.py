#!/usr/bin/env python3
"""The Philippines as a home economy: what the PSA's files give, how they line up with the World Bank's series on disk, which companies are Philippine, and which filings of one month name the Philippines in their revenue by geography.

Written by the AI (Claude Fable 5.2) on 2026-11-27 for the student's order of that day (decision record, entry 378): "Use them to assess whether to keep the Philippines as a viable jurisdiction from which companies are based in or derive significant revenues from."
One-off analysis; nothing imports from here. It reads downloaded files and tables of the project and changes none of them.

Commands (each writes its tables into this folder and refuses to replace a table unless --overwrite is given):
  accounts   reads the eleven PSA files through `General tools/economy_files.py`; checks accounting identities inside and between the files;
             writes the yearly series that bear on the project's economy measures, with growth rates, and their correlation with World Bank series on disk
  companies  lists the companies whose home economy is the Philippines, from the table of the scope analysis of the same day
  revenue    reads one SEC "Financial Statement and Notes" file as a stream and lists the annual filings whose facts name the Philippines on a geography axis,
             with the Philippine share of revenue where the filing gives both numbers

Bounds: the notes file is read line by line, never unpacked; at most MAX_LINES lines per member; the PSA files are a few kilobytes.
Output: labels and data only. The explanations are in the report of this folder.
"""
from __future__ import annotations

import argparse
import collections
import csv
import importlib.util
import io
import math
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
SCOPE = VARIANT / "Ad hoc" / "2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)"
NOTES_FILE = VARIANT / "Data downloads" / "SEC notes data sets" / "2026_04_notes.zip"
MAX_LINES = 25_000_000
MAX_HASHES = 4_000_000
REVENUE_TAGS = ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet", "Revenue", "RevenueFromContractsWithCustomers")
ANNUAL_FORMS = ("10-K", "20-F", "40-F")
NO_DIMENSION = "0x00000000"
TOLERANCE = 0.01  # million pesos; the files print three decimals

# (name used in this analysis, PSA table, row label, occurrence of the label)
SERIES = [
    ("GDP at current prices", "GDP and expenditure", "Gross Domestic Product", 1),
    ("household final consumption expenditure", "GDP and expenditure", "5. Household final consumption expenditure", 1),
    ("compensation of employees paid by resident producers", "GDP and expenditure", "1. Compensation of employees", 1),
    ("gross national income", "national disposable income and its use", "4. Gross national income", 1),
    ("gross national disposable income", "national disposable income and its use", "Gross National Disposable Income", 1),
    ("national disposable income per person (pesos)", "derived indicators", "01. National disposable income per capita", 1),
    ("households: total income", "income and outlay of households including NPISHs", "Total Income", 1),
    ("households: compensation of employees received", "income and outlay of households including NPISHs", "2. Compensation of employees", 1),
    ("households: gross saving", "income and outlay of households including NPISHs", "12. Gross saving", 1),
    ("non-financial corporations: gross operating surplus", "income and outlay of non-financial corporations", "1. Gross operating surplus", 1),
    ("financial corporations: gross operating surplus", "income and outlay of financial corporations", "1. Gross operating surplus", 1),
    ("general government: property expense", "income and outlay of general government", "9. Property expense", 1),
    ("general government: gross saving", "income and outlay of general government", "13. Gross saving", 1),
]
DERIVED = "households: gross disposable income (final consumption plus gross saving)"
WORLD_BANK = {
    "real GDP growth, percent (World Bank)": ("NY.GDP.MKTP.KD.ZG", "level"),
    "real household consumption, growth in percent (World Bank)": ("NE.CON.PRVT.KD", "growth"),
    "GNI per person, constant dollars, growth in percent (World Bank)": ("NY.GNP.PCAP.KD", "growth"),
    "adjusted net national income per person, growth in percent (World Bank)": ("NY.ADJ.NNTY.PC.KD", "growth"),
    "consumer price inflation, percent (World Bank)": ("FP.CPI.TOTL.ZG", "level"),
}


def tool(name: str):
    """Load one program of `General tools` by its path."""
    path = VARIANT / "General tools" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"general_tools_{name}", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write_table(path: Path, columns: list[str], rows: list[dict], overwrite: bool) -> None:
    if path.exists() and not overwrite:
        raise SystemExit(f"refused | the table exists; pass --overwrite to replace it | {path.name}")
    with open(path, "w" if overwrite else "x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    print(f"table | {path.name} | rows {len(rows)}")


def growth(values: dict[str, float], year: str) -> float | None:
    """Percent change from the year before; None if either year is missing or the earlier value is not positive."""
    before = values.get(str(int(year) - 1))
    now = values.get(year)
    if before is None or now is None or before <= 0:
        return None
    return (now / before - 1.0) * 100.0


def correlation(pairs: list[tuple[float, float]]) -> float | None:
    if len(pairs) < 3:
        return None
    mean_x = sum(x for x, _y in pairs) / len(pairs)
    mean_y = sum(y for _x, y in pairs) / len(pairs)
    sxx = sum((x - mean_x) ** 2 for x, _y in pairs)
    syy = sum((y - mean_y) ** 2 for _x, y in pairs)
    if sxx <= 0 or syy <= 0:
        return None
    return sum((x - mean_x) * (y - mean_y) for x, y in pairs) / math.sqrt(sxx * syy)


def command_accounts(arguments: argparse.Namespace) -> int:
    economy = tool("economy_files")
    downloads = VARIANT / "Data downloads"
    tables = {name: economy.psa_yearly_table(downloads / relative, sheet) for name, (relative, sheet) in economy.PSA_YEARLY_TABLES.items()}
    for name, table in tables.items():
        print(f"PSA table | {name} | rows with values | {len(table['rows'])} | years | {table['years'][0]} to {table['years'][-1]} | unit | {table['unit'] or 'none stated'} | {table['prices'] or 'no line on prices'} | {table['as_of']}")
    years = tables["GDP and expenditure"]["years"]

    def row(table_name: str, label: str, occurrence: int = 1) -> dict[str, float]:
        return economy.psa_series(tables[table_name], label, occurrence)

    # Identities: each compares two sides for every year; the largest absolute difference is printed.
    households = "income and outlay of households including NPISHs"
    identities = {
        "GDP: income side equals the first printed total": lambda y: row("GDP and expenditure", "1. Compensation of employees")[y] + row("GDP and expenditure", "2. Gross operating surplus")[y] + row("GDP and expenditure", "3. Taxes on production and on imports")[y] - row("GDP and expenditure", "4. Less: Subsidies")[y] - row("GDP and expenditure", "Gross Domestic Product", 1)[y],
        "GDP: expenditure side equals the second printed total": lambda y: row("GDP and expenditure", "5. Household final consumption expenditure")[y] + row("GDP and expenditure", "6. Government final consumption expenditure")[y] + row("GDP and expenditure", "7. Gross capital formation")[y] + row("GDP and expenditure", "8. Exports of goods and services")[y] - row("GDP and expenditure", "9. Less: Imports of goods and services")[y] - row("GDP and expenditure", "Gross Domestic Product", 2)[y],
        "GDP: the two printed totals are equal": lambda y: row("GDP and expenditure", "Gross Domestic Product", 1)[y] - row("GDP and expenditure", "Gross Domestic Product", 2)[y],
        "households: the five kinds of income add up to total income": lambda y: sum(row(households, label)[y] for label in ("1. Gross operating surplus", "2. Compensation of employees", "3. Property income", "4. Social benefits other than in kind", "5. Other current transfers")) - row(households, "Total Income")[y],
        "households: the seven uses add up to total use of income": lambda y: sum(row(households, label)[y] for label in ("6. Household final consumption expenditure", "7. Property expense", "8. Taxes on income and wealth", "9. Compulsory fees and fines", "10. Social contributions", "11. Other current transfers", "12. Gross saving")) - row(households, "Total Use of Income")[y],
        "households: total income equals total use of income": lambda y: row(households, "Total Income")[y] - row(households, "Total Use of Income")[y],
        "household consumption is the same in the GDP table and the household table": lambda y: row("GDP and expenditure", "5. Household final consumption expenditure")[y] - row(households, "6. Household final consumption expenditure")[y],
        "national disposable income: consumption of households and government plus saving equals its use": lambda y: row("national disposable income and its use", "1. Household final consumption expenditure")[y] + row("national disposable income and its use", "2. Government final consumption expenditure")[y] + row("national disposable income and its use", "3. Gross saving")[y] - row("national disposable income and its use", "Use of National Disposable Income")[y],
        "national disposable income: national income plus net transfers from abroad equals the printed total": lambda y: row("national disposable income and its use", "4. Gross national income")[y] + row("national disposable income and its use", "5. Current transfer from ROW")[y] - row("national disposable income and its use", "6. Less: Current transfer to ROW")[y] - row("national disposable income and its use", "Gross National Disposable Income")[y],
        "gross saving: the four sectors add up to the national total": lambda y: sum(row("gross accumulation", label)[y] for label in ("a. Non-financial corporations", "b. Financial corporations", "c. General government", "d. Households including NPISHs")) - row("national disposable income and its use", "3. Gross saving")[y],
        "household gross saving is the same in the household table and the accumulation table": lambda y: row(households, "12. Gross saving")[y] - row("gross accumulation", "d. Households including NPISHs")[y],
    }
    identity_rows = []
    for name, difference in identities.items():
        differences = {year: difference(year) for year in years}
        worst_year = max(differences, key=lambda year: abs(differences[year]))
        holds = sum(1 for value in differences.values() if abs(value) <= TOLERANCE)
        identity_rows.append({"identity": name, "years_checked": len(years), "years_within_0.01_million_pesos": holds, "largest_absolute_difference_million_pesos": f"{abs(differences[worst_year]):.3f}", "year_of_the_largest_difference": worst_year})
        print(f"identity | {name} | years within tolerance | {holds} of {len(years)} | largest absolute difference | {abs(differences[worst_year]):.3f} | in {worst_year}")
    write_table(HERE / "philippines - identities in the PSA files.tsv", list(identity_rows[0]), identity_rows, arguments.overwrite)

    series = {name: row(table_name, label, occurrence) for name, table_name, label, occurrence in SERIES}
    series[DERIVED] = {year: series["household final consumption expenditure"][year] + series["households: gross saving"][year] for year in years}
    countries = economy.world_bank_countries(downloads / "World Bank" / "countries.json")
    iso3 = countries["PH"]["iso3"]
    world_bank: dict[str, dict[str, float]] = {}
    for name, (indicator, kind) in WORLD_BANK.items():
        values = economy.world_bank_values(economy.world_bank_file(downloads, indicator)).get(iso3, {})
        world_bank[name] = values if kind == "level" else {year: growth(values, year) for year in values if growth(values, year) is not None}
        print(f"World Bank, Philippines | {name} | years with a value | {len(world_bank[name])} | first | {min(world_bank[name]) if world_bank[name] else '-'} | last | {max(world_bank[name]) if world_bank[name] else '-'}")
    inflation = world_bank["consumer price inflation, percent (World Bank)"]

    series_rows = []
    for year in years:
        entry: dict[str, object] = {"year": year}
        for name, values in series.items():
            entry[name] = f"{values[year]:.3f}"
        nominal = growth(series[DERIVED], year)
        entry["household gross disposable income: growth in percent, current prices"] = "" if nominal is None else f"{nominal:.3f}"
        real = None if nominal is None or year not in inflation else ((1 + nominal / 100) / (1 + inflation[year] / 100) - 1) * 100
        entry["household gross disposable income: growth in percent, after consumer price inflation (World Bank)"] = "" if real is None else f"{real:.3f}"
        entry["household saving as percent of household gross disposable income"] = f"{series['households: gross saving'][year] / series[DERIVED][year] * 100:.3f}"
        for name, values in world_bank.items():
            entry[name] = "" if year not in values else f"{values[year]:.3f}"
        series_rows.append(entry)
    write_table(HERE / "philippines - yearly series from the PSA files and the World Bank.tsv", list(series_rows[0]), series_rows, arguments.overwrite)

    # How the PSA series move with the World Bank series already on disk: growth after inflation against the World Bank's real growth, by year.
    def real_growth(name: str) -> dict[str, float]:
        result = {}
        for year in years:
            nominal = growth(series[name], year)
            if nominal is not None and year in inflation:
                result[year] = ((1 + nominal / 100) / (1 + inflation[year] / 100) - 1) * 100
        return result

    comparisons = [
        (DERIVED, "real household consumption, growth in percent (World Bank)"),
        (DERIVED, "GNI per person, constant dollars, growth in percent (World Bank)"),
        (DERIVED, "adjusted net national income per person, growth in percent (World Bank)"),
        (DERIVED, "real GDP growth, percent (World Bank)"),
        ("household final consumption expenditure", "real household consumption, growth in percent (World Bank)"),
        ("GDP at current prices", "real GDP growth, percent (World Bank)"),
        ("compensation of employees paid by resident producers", "real GDP growth, percent (World Bank)"),
        ("non-financial corporations: gross operating surplus", "real GDP growth, percent (World Bank)"),
    ]
    comparison_rows = []
    for psa_name, bank_name in comparisons:
        psa_growth = real_growth(psa_name)
        for label, first, last in (("2001 to 2025", 2001, 2025), ("2010 to 2025", 2010, 2025)):
            pairs = [(psa_growth[year], world_bank[bank_name][year]) for year in years if first <= int(year) <= last and year in psa_growth and year in world_bank[bank_name]]
            value = correlation(pairs)
            mean_gap = sum(abs(x - y) for x, y in pairs) / len(pairs) if pairs else None
            comparison_rows.append({"psa_series_growth_after_consumer_price_inflation": psa_name, "world_bank_series": bank_name, "years": label, "years_with_both": len(pairs), "correlation": "" if value is None else f"{value:.3f}", "mean_absolute_difference_points": "" if mean_gap is None else f"{mean_gap:.3f}"})
            print(f"comparison | {psa_name} | {bank_name} | {label} | years with both | {len(pairs)} | correlation | {'-' if value is None else f'{value:.3f}'} | mean absolute difference | {'-' if mean_gap is None else f'{mean_gap:.3f}'}")
    write_table(HERE / "philippines - PSA series against World Bank series.tsv", list(comparison_rows[0]), comparison_rows, arguments.overwrite)

    derived = series[DERIVED]
    real = real_growth(DERIVED)
    span = [year for year in years if 2011 <= int(year) <= 2025]
    nominal_values = [growth(derived, year) for year in span]
    real_values = [real[year] for year in span if year in real]
    print(f"household gross disposable income | 2010 | {derived['2010']:.3f} | 2025 | {derived['2025']:.3f} | million pesos, current prices")
    print(f"household gross disposable income | growth at current prices, 2011 to 2025 | mean | {sum(nominal_values) / len(nominal_values):.3f} | lowest | {min(nominal_values):.3f} | highest | {max(nominal_values):.3f}")
    print(f"household gross disposable income | growth after inflation | years | {len(real_values)} | mean | {sum(real_values) / len(real_values):.3f} | standard deviation | {math.sqrt(sum((value - sum(real_values) / len(real_values)) ** 2 for value in real_values) / (len(real_values) - 1)):.3f} | lowest | {min(real_values):.3f} | highest | {max(real_values):.3f}")
    shares = economy.psa_factor_shares(downloads / economy.PSA_FACTOR_SHARES[0], "FS III")
    for year in ("2010", "2025"):
        product = shares[year]["Gross Domestic Product"]
        print(f"share of GDP by sector, percent | {year} | " + " | ".join(f"{sector} {value:.3f}" for sector, value in product.items()))
    return 0


def command_companies(arguments: argparse.Namespace) -> int:
    loader = tool("data_loader")
    rows = [row for row in loader.rows_of(SCOPE / "companies - home economy and completeness.tsv", "\t") if row["home_economy"] == "PH"]
    names = {row["company_number"]: row for row in loader.rows_of(VARIANT / "Processed data" / "Essential items" / "items by company.tsv", "\t") if row["company_number"] in {item["company_number"] for item in rows}}
    out = []
    for row in rows:
        out.append({"company_number": row["company_number"], "latest_name": names.get(row["company_number"], {}).get("latest_name", ""), "side": row["side"], "industry_division": row["industry_division"], "reporting_currency": row["reporting_currency"], "home_basis": row["home_basis"], "form_family": row["form_family"], "profit_years_2010_2025": row["profit_years_2010_2025"], "items_of_6": row["items_of_6"], "symbols": row["symbols"], "price_months_2010_2025": row["price_months_2010_2025"], "years_with_profit_and_price": row["years_with_profit_and_price"], "first_report_year": row["first_report_year"], "last_report_year": row["last_report_year"]})
        print("company | " + " | ".join(f"{key} {value}" for key, value in out[-1].items()))
    print(f"companies with the Philippines as home economy | {len(out)} | with a symbol | {sum(1 for row in out if int(row['symbols']) > 0)} | with 5 or more years of profit and price | {sum(1 for row in out if int(row['years_with_profit_and_price']) >= 5)} | with 5 or more fiscal years of profit | {sum(1 for row in out if int(row['profit_years_2010_2025']) >= 5)} | reporting in pesos | {sum(1 for row in out if row['reporting_currency'] == 'PHP')}")
    write_table(HERE / "philippines - companies of the list.tsv", list(out[0]), out, arguments.overwrite)
    return 0


def lines_of(archive: zipfile.ZipFile, member: str):
    """Yield the fields of each line of a tab-separated member, the header first."""
    with archive.open(member) as raw:
        text = io.TextIOWrapper(raw, encoding="utf-8", errors="replace", newline="")
        for number, line in enumerate(text):
            if number > MAX_LINES:
                raise ValueError(f"{member} has more lines than MAX_LINES")
            yield line.rstrip("\r\n").split("\t")


def is_philippine(member: str) -> bool:
    return member == "PH" or "philippine" in member.lower()


def command_revenue(arguments: argparse.Namespace) -> int:
    archive = zipfile.ZipFile(arguments.archive)
    geography_only: dict[str, str] = {}      # hash of a dimension row that is a split by geography alone -> member
    philippine_any: set[str] = set()         # hashes of dimension rows that name the Philippines on a geography axis, alone or with other axes
    rows = lines_of(archive, "dim.tsv")
    next(rows)
    for fields in rows:
        if len(fields) < 2 or not fields[1]:
            continue
        pairs = [pair.split("=", 1) for pair in fields[1].split(";") if "=" in pair]
        if any("eograph" in axis and is_philippine(member) for axis, member in pairs):
            philippine_any.add(fields[0])
        if len(pairs) == 1 and "eograph" in pairs[0][0] and len(geography_only) < MAX_HASHES:
            geography_only[fields[0]] = pairs[0][1]
    print(f"dimension rows that are a split by geography alone | {len(geography_only)} | dimension rows that name the Philippines on a geography axis | {len(philippine_any)}")

    filings: dict[str, dict] = {}
    rows = lines_of(archive, "sub.tsv")
    position = {name: index for index, name in enumerate(next(rows))}
    for fields in rows:
        filings[fields[position["adsh"]]] = {"cik": fields[position["cik"]], "name": fields[position["name"]], "form": fields[position["form"]], "country": fields[position["countryba"]], "period": fields[position["period"]], "fiscal_year": fields[position["fy"]]}
    annual = {adsh for adsh, filing in filings.items() if filing["form"] in ANNUAL_FORMS}
    print(f"filings in the file | {len(filings)} | annual filings (10-K, 20-F, 40-F) | {len(annual)}")

    with_revenue: set[str] = set()
    members_of: dict[str, set[str]] = collections.defaultdict(set)
    any_philippine_fact: dict[str, set[str]] = collections.defaultdict(set)   # filing -> tags of facts that name the Philippines
    totals: dict[tuple[str, str, str, str], float] = {}                       # (filing, tag, date, unit) -> revenue without dimensions, four quarters
    philippine_revenue: dict[tuple[str, str, str, str], float] = {}
    rows = lines_of(archive, "num.tsv")
    position = {name: index for index, name in enumerate(next(rows))}
    for fields in rows:
        adsh = fields[position["adsh"]]
        if adsh not in annual:
            continue
        tag = fields[position["tag"]]
        hash_of_dimensions = fields[position["dimh"]]
        if hash_of_dimensions in philippine_any:
            any_philippine_fact[adsh].add(tag)
        if tag not in REVENUE_TAGS:
            continue
        with_revenue.add(adsh)
        member = geography_only.get(hash_of_dimensions)
        if member is not None:
            members_of[adsh].add(member)
        if fields[position["qtrs"]] != "4" or fields[position["coreg"]] or not fields[position["value"]]:
            continue
        key = (adsh, tag, fields[position["ddate"]], fields[position["uom"]])
        if hash_of_dimensions == NO_DIMENSION:
            totals[key] = float(fields[position["value"]])
        elif member is not None and is_philippine(member):
            philippine_revenue[key] = philippine_revenue.get(key, 0.0) + float(fields[position["value"]])
    with_geography = {adsh for adsh, members in members_of.items() if members}
    naming = {adsh for adsh in with_geography if any(is_philippine(member) for member in members_of[adsh])}
    print(f"annual filings with a revenue fact under one of six tags | {len(with_revenue)} | with revenue split by geography alone | {len(with_geography)} | of these, naming the Philippines as a region of revenue | {len(naming)}")
    print(f"annual filings with any fact that names the Philippines on a geography axis | {len(any_philippine_fact)}")
    by_form = collections.Counter(filings[adsh]["form"] for adsh in with_geography)
    print(f"filings with revenue by geography, by form | {dict(by_form)}")

    out = []
    for adsh in sorted(set(any_philippine_fact) | naming, key=lambda item: filings[item]["name"]):
        filing = filings[adsh]
        best = None
        for key, value in philippine_revenue.items():
            if key[0] == adsh and key in totals and totals[key] > 0 and (best is None or key[2] > best[0][2]):
                best = (key, value)
        out.append({"company_number": filing["cik"], "name": filing["name"], "form": filing["form"], "address_country": filing["country"], "period": filing["period"],
                    "names_the_philippines_as_a_region_of_revenue": "yes" if adsh in naming else "no", "regions_of_revenue": len(members_of.get(adsh, ())),
                    "tags_of_facts_that_name_the_philippines": len(any_philippine_fact.get(adsh, ())),
                    "revenue_tag": best[0][1] if best else "", "date": best[0][2] if best else "", "unit": best[0][3] if best else "",
                    "philippine_revenue": f"{best[1]:.0f}" if best else "", "total_revenue": f"{totals[best[0]]:.0f}" if best else "",
                    "philippine_share_percent": f"{best[1] / totals[best[0]] * 100:.2f}" if best else ""})
        print("filing | " + " | ".join(f"{key} {value}" for key, value in out[-1].items()))
    shares = [float(row["philippine_share_percent"]) for row in out if row["philippine_share_percent"]]
    print(f"filings listed | {len(out)} | with a Philippine share of revenue | {len(shares)} | share of 10 percent or more | {sum(1 for share in shares if share >= 10)} | share of 50 percent or more | {sum(1 for share in shares if share >= 50)}")
    if out:
        write_table(HERE / "philippines - filings of April 2026 that name the Philippines by geography.tsv", list(out[0]), out, arguments.overwrite)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("accounts", "companies", "revenue"):
        sub = commands.add_parser(name)
        sub.add_argument("--overwrite", action="store_true", help="replace this command's own tables")
        if name == "revenue":
            sub.add_argument("--archive", default=str(NOTES_FILE))
    arguments = parser.parse_args()
    return {"accounts": command_accounts, "companies": command_companies, "revenue": command_revenue}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main())
