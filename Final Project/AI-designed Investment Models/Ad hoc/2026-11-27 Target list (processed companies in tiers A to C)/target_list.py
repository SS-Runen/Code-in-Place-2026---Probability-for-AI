#!/usr/bin/env python3
"""The target list under the student's plan of 2026-11-27, 15:25: the companies processed so far whose home economy is in tier A, B or C; what they still lack; how long the remaining steps take.

Written by the AI (Claude Fable 5.2) on 2026-11-27 for the student's questions of that day (decision record, entry 390): "How many companies and jurisdictions would be included in may list of targets to collect data on, how many companies are on the target list but have not yet been fully processed, and how long would it take to complete data on businesses and jurisdictions that would be on the list?"
One-off analysis; nothing imports from here. It reads tables and downloaded files of the project and changes none of them. It builds no list that a collection program reads. When it was run for the note, the coverage table of `General tools/collection_coverage.py` held every company of tiers A to C as covered. After the student's decision of 15:59 (entry 394) that table was built anew with the rule "processed, with a profit figure"; this program now reads its column `tier_covered`, so that its counts are still those of the note.

The groups below are the AI's reading of the student's words "processed so far"; the student has not ruled on them:
  profit by fiscal year in the table            the company's profit by fiscal year is in `Processed data/Company profit/profit by company and year.tsv`
  report text, read by an agent                 one report (annual or quarterly) was read as text; what the two program readers left open was answered by an agent
  report text, no request to an agent written   one report was read as text; the program that writes requests wrote none for it
  report text, waiting for an agent read        a request is written and has no answer; the reads are paused (entry 363)
  tagged facts, no profit by fiscal year        the programs read the company's tagged facts and found no profit for a fiscal year
  statement files only                          the company is only in the SEC's statement files
"Processed so far" = every group but "waiting for an agent read". The counts are given per group, so that another reading can be added up from them.

Commands (each writes its tables into this folder and refuses to replace a table unless --overwrite is given):
  list        the companies of tiers A to C by group; the sets that matter for the price side; stock symbols of each set; what a complete company would need and how many have it
  economies   for each home economy with a processed company: for how many of the 64 quarters of 2010 to 2025 each measure has a value in a file on disk, and which measures are only listed in a source
  editions    one call of the download gate: the list of editions in the OECD's data set of publication-date editions, to size a fetch of all editions (decision record, entry 387, permits scripted fetches of jurisdiction data)
  time        the time of each remaining step from stated limits and measured paces: prices under the provider's monthly limit, a pass over the tagged facts (timed on a sample), files of economy series (pace of this afternoon's fetches), agent reads
Output: labels and data only. The explanations are in the note of this folder.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import math
import re
import statistics
import subprocess
import sys
import time
import urllib.parse
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
AFTERNOON = VARIANT / "Ad hoc" / "2026-11-27 Philippines, missing economy data, progress and cost"
SCOPE_PROGRAM = VARIANT / "Ad hoc" / "2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)" / "scope_of_collection.py"
RUN = VARIANT / "Ad hoc" / "2026-11-26 Search methods" / "run on the remaining reports"
COVERAGE = VARIANT / "Processed data" / "Collection coverage"
DOWNLOADS = VARIANT / "Data downloads"
FACTS = DOWNLOADS / "SEC company facts" / "companyfacts.zip"
MAX_ROWS = 2_000_000
MAX_MEMBER_BYTES = 80_000_000
MAX_JSON_BYTES = 20_000_000
FIRST_YEAR, LAST_YEAR = 2010, 2025

GROUP_PROFIT = "profit by fiscal year in the table"
GROUP_TEXT_AGENT = "report text, read by an agent"
GROUP_TEXT_NO_REQUEST = "report text, no request to an agent written"
GROUP_TEXT_WAITING = "report text, waiting for an agent read"
GROUP_NO_PROFIT = "tagged facts, no profit by fiscal year"
GROUP_STATEMENTS = "statement files only"
GROUP_NONE = "no data on any path"
GROUPS = (GROUP_PROFIT, GROUP_TEXT_AGENT, GROUP_TEXT_NO_REQUEST, GROUP_NO_PROFIT, GROUP_STATEMENTS, GROUP_TEXT_WAITING, GROUP_NONE)
PROCESSED = (GROUP_PROFIT, GROUP_TEXT_AGENT, GROUP_TEXT_NO_REQUEST, GROUP_NO_PROFIT, GROUP_STATEMENTS)
NOT_OPERATING = ("shell company formed to buy a business", "commodity pool or trust holding one asset")
TIERS = ("A", "B", "C")

# The price provider's limits as its pricing page showed them on 2026-11-27 (SOURCES.md, S022; read in the built-in browser; the paid column's number of symbols is drawn as an image and was read from a picture of the page).
FREE_SYMBOLS_A_MONTH, FREE_REQUESTS_AN_HOUR, FREE_REQUESTS_A_DAY = 500, 50, 1000
PAID_SYMBOLS_A_MONTH, PAID_REQUESTS_AN_HOUR, PAID_REQUESTS_A_DAY, PAID_USD_A_MONTH = 110_650, 10_000, 100_000, 30
SYMBOLS_USED_IN_NOVEMBER_2026 = 7  # SOURCES.md, S036; decision record, entry 52
PAGE = 50  # series in one answer of the DBnomics interface, as `General tools/fetch_economy_series.py` asks for them
FACTS_SAMPLE = 300

# (name of the family in the tables; the columns of `economies.tsv` of the coverage table that say whether a source read lists the area)
FAMILIES_NOT_ON_DISK = (("prices by the month", "in the lists read: prices"), ("policy rate", "in the lists read: policy rate"), ("exchange rate by the month", "in the lists read: exchange rate"),
                        ("publication dates: output", "in the lists read: publication dates: output"), ("publication dates: prices", "in the lists read: publication dates: prices"))


def table(path: Path, delimiter: str = "\t"):
    with open(path, encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle, delimiter=delimiter)):
            if number > MAX_ROWS:
                raise ValueError(f"{path.name} has more rows than MAX_ROWS")
            yield row


def write_table(path: Path, rows: list[dict], overwrite: bool) -> None:
    if path.exists() and not overwrite:
        raise SystemExit(f"refused | the table exists; pass --overwrite to replace it | {path.name}")
    with open(path, "w" if overwrite else "x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"table | {path.name} | rows {len(rows)}")


def load(path: Path, name: str):
    """Load a program of the project by its path, so that no function is written twice."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def group_of(data_path: str, has_request: bool, has_answer: bool) -> str:
    """The group of a company from its data path and the state of its request to an agent."""
    if data_path == "tagged facts, profit by fiscal year":
        return GROUP_PROFIT
    if data_path == "report text":
        if has_answer:
            return GROUP_TEXT_AGENT
        return GROUP_TEXT_WAITING if has_request else GROUP_TEXT_NO_REQUEST
    if data_path == "tagged facts, no profit by fiscal year":
        return GROUP_NO_PROFIT
    if data_path == "statement files only":
        return GROUP_STATEMENTS
    return GROUP_NONE


def months_of_quota(symbols: int, a_month: int, left_in_the_first_month: int) -> int:
    """How many calendar months a fetch of this many different symbols takes, if the first month still allows `left_in_the_first_month` and each later month `a_month`."""
    if symbols <= 0:
        return 0
    if symbols <= left_in_the_first_month:
        return 1
    return 1 + math.ceil((symbols - left_in_the_first_month) / a_month)


def month_after(year: int, month: int, months_later: int) -> str:
    """The calendar month `months_later` months after the given one, as "YYYY-MM"."""
    index = year * 12 + (month - 1) + months_later
    return f"{index // 12}-{index % 12 + 1:02d}"


def quarters_with_a_value(values: dict[str, float], quarters: list[str]) -> int:
    return sum(1 for quarter in quarters if quarter in values)


def companies_of_the_plan() -> tuple[list[dict], dict[str, set[str]], dict[str, tuple[str, str]]]:
    """Return (one dictionary per company in coverage with its group and what the list needs, {company: symbols of the key}, {symbol: span of prices in the provider's list})."""
    scope = load(SCOPE_PROGRAM, "scope_of_collection_for_target_list")
    completeness = {row["company_number"]: row for row in table(AFTERNOON / "companies - home economy and completeness.tsv")}
    order = {line.strip() for line in (RUN / "spot checks" / "order of the spot checks.txt").read_text(encoding="utf-8").split("\n") if line.strip()}
    answered = {path.stem for path in (RUN / "spot checks" / "answers").glob("*.tsv")}
    profit_from_text = {row["cik"] for row in table(RUN / "spot checks" / "accepted values.tsv") if row["item"] == "net_income"}
    for path in sorted((RUN / "spot checks" / "answers").glob("*.tsv")):
        if any(row["item"] == "net_income" and row["status"].strip() == "found" for row in table(path)):
            profit_from_text.add(path.stem)
    symbols: dict[str, set[str]] = defaultdict(set)
    for row in table(VARIANT / "Processed data" / "Ticker to company key" / "key.tsv"):
        symbols[row["company_number"]].add(row["symbol"].upper())
    provider_list = scope.tiingo_spans(DOWNLOADS / "Tiingo" / "supported_tickers.zip (unpacked)" / "supported_tickers.csv")
    on_disk = {match.group(1).upper() for path in (DOWNLOADS / "Tiingo").glob("monthly prices *.csv") if (match := re.match(r"monthly prices (\S+) ", path.name))}
    rows = []
    for row in table(COVERAGE / "companies.tsv"):
        if row["tier_covered"] != "yes":  # the companies of tiers A to C; until 16:03 on 2026-11-27 this was the column `covered`, which since the student's decision of entry 394 marks only the processed companies with a profit figure
            continue
        number = row["company_number"]
        more = completeness[number]
        group = group_of(row["data_path"], number in order, number in answered)
        own = symbols.get(number, set())
        years_both = int(more["years_with_profit_and_price"] or 0)
        operating = more["finer_kind"] not in NOT_OPERATING and more["kind"] not in NOT_OPERATING
        rows.append({
            "company_number": number, "side": row["side"], "home_economy": row["home_economy"], "tier": row["tier"], "group": group,
            "processed_so_far": "yes" if group in PROCESSED else "no",
            "profit_figure": "yes" if group == GROUP_PROFIT or (group in (GROUP_TEXT_AGENT, GROUP_TEXT_NO_REQUEST) and number in profit_from_text) else "no",
            "fiscal_years_with_profit_2010_2025": int(more["profit_years_2010_2025"] or 0), "other_items_tagged_of_6": int(more["items_of_6"] or 0),
            "symbols_in_the_key": len(own), "symbols_in_the_provider_list": sum(1 for symbol in own if symbol in provider_list),
            "fiscal_years_with_profit_and_a_listed_price": years_both, "operating_business": "yes" if operating else "no",
            "core": "yes" if group == GROUP_PROFIT and years_both >= 5 and operating else "no",
            "prices_on_disk": "yes" if own & on_disk else "no",
        })
    return rows, symbols, provider_list


def named_sets(rows: list[dict]) -> list[tuple[str, list[dict]]]:
    processed = [row for row in rows if row["processed_so_far"] == "yes"]
    with_profit = [row for row in processed if row["profit_figure"] == "yes"]
    in_table = [row for row in processed if row["group"] == GROUP_PROFIT]
    return [
        ("S1 processed so far", processed),
        ("S2 processed so far, with a profit figure", with_profit),
        ("S3 profit by fiscal year in the table", in_table),
        ("S4 of S2: with a stock symbol in the key", [row for row in with_profit if row["symbols_in_the_key"] > 0]),
        ("S5 of S3: 1 or more fiscal years with profit and a listed price", [row for row in in_table if row["fiscal_years_with_profit_and_a_listed_price"] >= 1]),
        ("S6 of S3: 5 or more such fiscal years and an operating business", [row for row in in_table if row["core"] == "yes"]),
        ("S7 of S6: home economy outside the United States", [row for row in in_table if row["core"] == "yes" and row["home_economy"] != "US"]),
        ("not processed: report text, waiting for an agent read", [row for row in rows if row["group"] == GROUP_TEXT_WAITING]),
    ]


def symbol_counts(members: list[dict], symbols: dict[str, set[str]], provider_list: dict) -> tuple[int, int, int]:
    """Return (different symbols of the key, of them in the provider's list, symbols tied to more than one company of the set)."""
    owners = Counter(symbol for row in members for symbol in symbols.get(row["company_number"], ()))
    return len(owners), sum(1 for symbol in owners if symbol in provider_list), sum(1 for count in owners.values() if count > 1)


def command_list(arguments: argparse.Namespace) -> int:
    rows, symbols, provider_list = companies_of_the_plan()
    print(f"companies in coverage (tiers A to C) | {len(rows)} | home economies | {len({row['home_economy'] for row in rows})}")
    write_table(HERE / "target list - companies of tiers A to C with their group.tsv", rows, arguments.overwrite)

    group_rows = []
    for group in GROUPS:
        members = [row for row in rows if row["group"] == group]
        if not members:
            continue
        different, in_list, _shared = symbol_counts(members, symbols, provider_list)
        entry = {"group": group, "processed_so_far": "yes" if group in PROCESSED else "no", "companies": len(members)}
        entry.update({f"tier_{tier}": sum(1 for row in members if row["tier"] == tier) for tier in TIERS})
        entry.update({"home_economies": len({row["home_economy"] for row in members}), "in_the_united_states": sum(1 for row in members if row["home_economy"] == "US"),
                      "with_a_profit_figure": sum(1 for row in members if row["profit_figure"] == "yes"), "with_a_symbol_in_the_key": sum(1 for row in members if row["symbols_in_the_key"] > 0),
                      "different_symbols": different, "of_them_in_the_provider_list": in_list, "training_side": sum(1 for row in members if row["side"] == "training")})
        group_rows.append(entry)
        print("group | " + " | ".join(f"{key} {value}" for key, value in entry.items()))
    write_table(HERE / "target list - counts by group.tsv", group_rows, arguments.overwrite)

    set_rows = []
    for name, members in named_sets(rows):
        different, in_list, shared = symbol_counts(members, symbols, provider_list)
        entry = {"set": name, "companies": len(members)}
        entry.update({f"tier_{tier}": sum(1 for row in members if row["tier"] == tier) for tier in TIERS})
        entry.update({"home_economies": len({row["home_economy"] for row in members}), "in_the_united_states": sum(1 for row in members if row["home_economy"] == "US"),
                      "outside_the_united_states": sum(1 for row in members if row["home_economy"] != "US"),
                      "with_a_symbol_in_the_key": sum(1 for row in members if row["symbols_in_the_key"] > 0), "different_symbols": different, "of_them_in_the_provider_list": in_list,
                      "symbols_tied_to_more_than_one_company_of_the_set": shared, "fiscal_years_with_profit": sum(row["fiscal_years_with_profit_2010_2025"] for row in members),
                      "with_prices_on_disk": sum(1 for row in members if row["prices_on_disk"] == "yes"), "training_side": sum(1 for row in members if row["side"] == "training")})
        set_rows.append(entry)
        print("set | " + " | ".join(f"{key} {value}" for key, value in entry.items()))
    write_table(HERE / "target list - sets and their stock symbols.tsv", set_rows, arguments.overwrite)

    processed = [row for row in rows if row["processed_so_far"] == "yes"]
    with_profit = [row for row in processed if row["profit_figure"] == "yes"]
    text_groups = (GROUP_TEXT_AGENT, GROUP_TEXT_NO_REQUEST)
    print(f"what a complete company needs | companies processed so far | {len(processed)} | profit by fiscal year in the table | {sum(1 for row in processed if row['group'] == GROUP_PROFIT)}"
          f" | profit figure only in the files of the report-text run (not joined into a table) | {sum(1 for row in with_profit if row['group'] in text_groups)}"
          f" | no profit figure | {len(processed) - len(with_profit)}")
    in_table = [row for row in processed if row["group"] == GROUP_PROFIT]
    items = Counter(row["other_items_tagged_of_6"] for row in in_table)
    print("other items in the tagged facts, of 6, for the companies with profit in the table | " + " | ".join(f"{count} items: {items[count]}" for count in range(6, -1, -1)))
    print(f"prices | companies processed so far with a symbol in the key | {sum(1 for row in processed if row['symbols_in_the_key'] > 0)} | of them with a price file on disk | {sum(1 for row in processed if row['prices_on_disk'] == 'yes')}"
          f" | price files on disk | {sum(1 for _path in (DOWNLOADS / 'Tiingo').glob('monthly prices *.csv'))}")
    register = {row["id"]: row for row in table(VARIANT / "Measures register.tsv")}
    for identifier in ("C05", "C06", "C09", "C13", "C14", "C15", "C16", "P01", "P03"):
        print(f"register | {identifier} | {register[identifier]['measure']} | program: {register[identifier]['program'][:90]} | values on disk: {register[identifier]['values_on_disk'][:110]}")
    text_members = [row for row in rows if row["group"] in text_groups]
    print(f"report-text groups that count as processed | companies | {len(text_members)} | with a profit figure | {sum(1 for row in text_members if row['profit_figure'] == 'yes')} | with a symbol in the key | {sum(1 for row in text_members if row['symbols_in_the_key'] > 0)}")
    return 0


def series_on_disk(economy, project_code) -> dict[str, dict[str, int]]:
    """Return {family: {home economy: quarters of 2010 to 2025 with a value in the series of that area that has most of them}} from the files of series values on disk."""
    quarters = economy.periods_between("quarter", FIRST_YEAR, LAST_YEAR)
    countries = economy.world_bank_countries(DOWNLOADS / "World Bank" / "countries.json")
    iso2, iso3_to_iso2 = set(countries), {entry["iso3"]: code for code, entry in countries.items()}
    best: dict[str, dict[str, int]] = defaultdict(dict)

    def keep(family: str, area_code: str, values: dict) -> None:
        area = project_code(area_code, iso2, iso3_to_iso2)
        if area:
            best[family][area] = max(best[family].get(area, 0), quarters_with_a_value(values, quarters))

    for path in sorted((DOWNLOADS / "DBnomics").glob("series values *.json")):
        family = ("household income" if "household dashboard" in path.name else "real output" if "real GDP" in path.name else "real household consumption" if "household consumption" in path.name else "")
        if not family:
            raise ValueError(f"no family is known for the file {path.name}")
        for series in economy.dbnomics_series(path):
            if series["dimensions"].get("FREQ") == "Q":
                keep(family, series["dimensions"]["REF_AREA"], series["values"])
    for path in sorted((DOWNLOADS / "IMF").glob("quarterly accounts *.xml")):
        for series in economy.sdmx_series(path):
            dimensions = series["dimensions"]
            if dimensions.get("FREQUENCY") != "Q" or dimensions.get("TYPE_OF_TRANSFORMATION") != "XDC":
                continue
            real = dimensions.get("PRICE_TYPE") == "Q"
            family = {"B1GQ": "real output" if real else "output at current prices", "P3_S14": "real household consumption" if real else "household consumption at current prices"}.get(dimensions.get("INDICATOR"))
            if family:
                keep(family, dimensions["COUNTRY"], series["values"])
    return best


def command_economies(arguments: argparse.Namespace) -> int:
    rows, symbols, provider_list = companies_of_the_plan()
    economy = load(VARIANT / "General tools" / "economy_files.py", "economy_files_for_target_list")
    sources = load(AFTERNOON / "economy_sources.py", "economy_sources_for_target_list")
    on_disk = series_on_disk(economy, sources.project_code)
    months = economy.periods_between("month", FIRST_YEAR, LAST_YEAR)
    bea = economy.bea_monthly_values(DOWNLOADS / "BEA" / "NipaDataM.txt", {"A067RX", "A229RX", "DPCERX", "DPCERG"})
    bea_months = {code: sum(1 for month in months if month in values) for code, values in bea.items()}
    print("United States, monthly accounts on disk | months of 192 with a value | " + " | ".join(f"{code} {bea_months.get(code, 0)}" for code in ("A067RX", "A229RX", "DPCERX", "DPCERG")))
    processed = [row for row in rows if row["processed_so_far"] == "yes"]
    out = []
    for entry in table(COVERAGE / "economies.tsv"):
        code = entry["home_economy"]
        members = [row for row in processed if row["home_economy"] == code]
        if not members:
            continue
        line = {"home_economy": code, "name": entry["name"], "tier": entry["tier"], "companies_processed_so_far": len(members), "with_a_profit_figure": sum(1 for row in members if row["profit_figure"] == "yes"),
                "with_a_symbol_in_the_key": sum(1 for row in members if row["symbols_in_the_key"] > 0),
                "government_debt_BIS_quarters_of_64": int(entry["bis_quarters_of_64_government_debt"] or 0), "private_debt_BIS_quarters_of_64": int(entry["bis_quarters_of_64_private_debt"] or 0),
                "household_income_quarters_of_64": on_disk["household income"].get(code, 0), "real_output_quarters_of_64": on_disk["real output"].get(code, 0),
                "real_household_consumption_quarters_of_64": on_disk["real household consumption"].get(code, 0),
                "output_at_current_prices_quarters_of_64_IMF_quarterly_accounts": on_disk["output at current prices"].get(code, ""),
                "united_states_monthly_accounts_on_disk": "yes" if code == "US" else "",
                "world_bank_yearly_indicators_with_12_or_more_years_of_14": int(entry["world_bank_indicators_with_12_or_more_years_of_14"] or 0),
                "household_income_listed_in_a_source_read": entry["in the lists read: household income"], "output_listed_in_a_source_read": entry["in the lists read: output"],
                "consumer_spending_listed_in_a_source_read": entry["in the lists read: consumer spending"]}
        line.update({f"not_on_disk_{family.replace(' ', '_').replace(':', '')}_listed_as": entry[column] for family, column in FAMILIES_NOT_ON_DISK})
        out.append(line)
    out.sort(key=lambda line: -line["companies_processed_so_far"])
    write_table(HERE / "target list - economy series on disk by home economy.tsv", out, arguments.overwrite)
    print(f"home economies with a company processed so far | {len(out)} | by tier | " + " | ".join(f"{tier} {sum(1 for line in out if line['tier'] == tier)}" for tier in TIERS))

    summary = []
    quarterly = (("government debt (BIS)", "government_debt_BIS_quarters_of_64", ""), ("private debt (BIS)", "private_debt_BIS_quarters_of_64", ""),
                 ("household income by the quarter", "household_income_quarters_of_64", "household_income_listed_in_a_source_read"),
                 ("real output by the quarter", "real_output_quarters_of_64", "output_listed_in_a_source_read"),
                 ("real household consumption by the quarter", "real_household_consumption_quarters_of_64", "consumer_spending_listed_in_a_source_read"))
    for family, column, listed_column in quarterly:
        some = [line for line in out if 0 < line[column] < 48]
        none = [line for line in out if line[column] == 0]
        entry = {"family": family, "economies": len(out), "values_on_disk_for_48_or_more_quarters": sum(1 for line in out if line[column] >= 48), "for_1_to_47_quarters": len(some),
                 "none_on_disk_but_listed_in_a_source_read": sum(1 for line in none if listed_column and line[listed_column]), "none_on_disk_and_not_in_the_lists_read": sum(1 for line in none if not (listed_column and line[listed_column])),
                 "economies_with_1_to_47_quarters": " ".join(f"{line['home_economy']}:{line[column]}" for line in some), "economies_with_none_on_disk": " ".join(line["home_economy"] for line in none)}
        summary.append(entry)
        print("family | " + " | ".join(f"{key} {value}" for key, value in entry.items()))
    for family, _column in FAMILIES_NOT_ON_DISK:
        column = f"not_on_disk_{family.replace(' ', '_').replace(':', '')}_listed_as"
        listed = [line for line in out if line[column]]
        entry = {"family": family, "economies": len(out), "values_on_disk_for_48_or_more_quarters": 0, "for_1_to_47_quarters": 0, "none_on_disk_but_listed_in_a_source_read": len(listed),
                 "none_on_disk_and_not_in_the_lists_read": len(out) - len(listed), "economies_with_1_to_47_quarters": "", "economies_with_none_on_disk": " ".join(line["home_economy"] for line in out if not line[column])}
        summary.append(entry)
        print("family | " + " | ".join(f"{key} {value}" for key, value in entry.items()))
    write_table(HERE / "target list - economy measures by family.tsv", summary, arguments.overwrite)
    china_and_others = {code: (on_disk["real output"].get(code, 0), on_disk["output at current prices"].get(code, 0), on_disk["real household consumption"].get(code, 0), on_disk["household consumption at current prices"].get(code, 0)) for code in ("CN", "MY", "RU")}
    print("IMF files, quarters of 64 | (real output, output at current prices, real household consumption, household consumption at current prices) | " + " | ".join(f"{code} {values}" for code, values in china_and_others.items()))
    return 0


EDITIONS_FILE = "series facets R27 OECD DSD_STES_REVISIONS_DF_STES_REVISIONS MEASURE_B1GQ_Q-P3_S1M_Q-CP all editions (2026-11-27).json"


def command_editions(arguments: argparse.Namespace) -> int:
    target = DOWNLOADS / "DBnomics" / EDITIONS_FILE
    if not target.exists():
        query = {"facets": "1", "limit": "1", "observations": "0", "dimensions": json.dumps({"MEASURE": ["B1GQ_Q", "P3_S1M_Q", "CP"]}, separators=(",", ":"))}
        address = f"https://api.db.nomics.world/v22/series/OECD/{urllib.parse.quote('DSD_STES_REVISIONS@DF_STES_REVISIONS', safe='')}?{urllib.parse.urlencode(query)}"
        command = [sys.executable, "-I", "-B", str(VARIANT / "General tools" / "download_gate.py"), "fetch", "--url", address, "--source", "DBnomics", "--name", EDITIONS_FILE,
                   "--terms", "DBnomics: open data platform; terms not yet read", "--who", "AI (Claude Fable 5.2), size of a fetch of publication-date editions (decision record, entry 387)", "--max-bytes", str(MAX_JSON_BYTES)]
        result = subprocess.run(command, capture_output=True, text=True, timeout=240)
        last = [line for line in result.stdout.strip().split("\n") if line][-1:] or [result.stderr.strip()[-300:]]
        print(f"fetch | exit {result.returncode} | {last[0][:220]}")
        if result.returncode != 0:
            return result.returncode
    else:
        print(f"on disk | {target.name}")
    if target.stat().st_size > MAX_JSON_BYTES:
        raise ValueError(f"{target.name} is larger than MAX_JSON_BYTES")
    data = json.loads(target.read_text(encoding="utf-8"))
    facets = data.get("series_dimensions_facets") or {}
    print(f"editions file | series found | {data.get('series', {}).get('num_found')} | data set indexed | {str(data.get('dataset', {}).get('indexed_at', ''))[:10]}")
    for name, entries in facets.items():
        codes = sorted(entry["code"] for entry in entries)
        print(f"dimension | {name} | codes {len(codes)} | first {codes[0]} | last {codes[-1]} | series {sum(int(entry['count']) for entry in entries)}"
              + (" | " + " ".join(f"{entry['code']}:{entry['count']}" for entry in entries) if len(codes) <= 8 else ""))
    editions = sorted(entry["code"] for entry in facets.get("EDITION", []))
    in_window = [code for code in editions if "201001" <= code <= "202512"]
    print(f"editions | all {len(editions)} | from 2010-01 to 2025-12 | {len(in_window)} | of the 192 months of that span missing | {192 - len(in_window)}")
    return 0


def command_time(arguments: argparse.Namespace) -> int:
    sets = {row["set"]: row for row in table(HERE / "target list - sets and their stock symbols.tsv")}
    left = FREE_SYMBOLS_A_MONTH - SYMBOLS_USED_IN_NOVEMBER_2026
    print(f"price provider, free plan | different symbols a month {FREE_SYMBOLS_A_MONTH} | requests an hour {FREE_REQUESTS_AN_HOUR} | requests a day {FREE_REQUESTS_A_DAY} | used in November 2026: {SYMBOLS_USED_IN_NOVEMBER_2026} | left in November 2026: {left}")
    print(f"price provider, paid plan for one person | U.S. dollars a month {PAID_USD_A_MONTH} | different symbols a month {PAID_SYMBOLS_A_MONTH} | requests an hour {PAID_REQUESTS_AN_HOUR} | requests a day {PAID_REQUESTS_A_DAY}")
    price_rows = []
    for name in ("S1 processed so far", "S2 processed so far, with a profit figure", "S5 of S3: 1 or more fiscal years with profit and a listed price", "S6 of S3: 5 or more such fiscal years and an operating business",
                 "S7 of S6: home economy outside the United States"):
        row = sets[name]
        count = int(row["of_them_in_the_provider_list"])
        from_december = months_of_quota(count, FREE_SYMBOLS_A_MONTH, FREE_SYMBOLS_A_MONTH)
        from_november = months_of_quota(count, FREE_SYMBOLS_A_MONTH, left)
        entry = {"set": name, "companies": row["companies"], "with_a_symbol_in_the_key": row["with_a_symbol_in_the_key"], "different_symbols_in_the_key": row["different_symbols"], "of_them_in_the_provider_list": count,
                 "free_plan_months_if_the_first_month_is_December_2026": from_december, "last_month_then": month_after(2026, 12, from_december - 1) if from_december else "",
                 "free_plan_months_if_the_rest_of_November_2026_is_used": from_november, "last_month_then_2": month_after(2026, 11, from_november - 1) if from_november else "",
                 "free_plan_hours_of_requests_in_all_at_50_an_hour": f"{count / FREE_REQUESTS_AN_HOUR:.1f}",
                 "paid_plan_months": months_of_quota(count, PAID_SYMBOLS_A_MONTH, PAID_SYMBOLS_A_MONTH), "paid_plan_hours_of_requests_at_10000_an_hour": f"{count / PAID_REQUESTS_AN_HOUR:.2f}",
                 "paid_plan_days_at_100000_requests_a_day": math.ceil(count / PAID_REQUESTS_A_DAY)}
        price_rows.append(entry)
        print("prices | " + " | ".join(f"{key} {value}" for key, value in entry.items()))
    write_table(HERE / "target list - time for prices by set.tsv", price_rows, arguments.overwrite)
    core, outside = sets["S6 of S3: 5 or more such fiscal years and an operating business"], sets["S7 of S6: home economy outside the United States"]
    for label, column in (("different symbols of the key", "different_symbols"), ("of them in the provider's list", "of_them_in_the_provider_list")):
        expected = int(outside[column]) + 500 * (int(core[column]) - int(outside[column])) / int(core["in_the_united_states"])
        print(f"the pick of the earlier answer (S7 and 500 companies of the United States drawn from S6), expected | {label} | {expected:.0f} | months at {FREE_SYMBOLS_A_MONTH} a month | {expected / FREE_SYMBOLS_A_MONTH:.1f}")

    estimate ={row["tier"]: row for row in table(AFTERNOON / "estimate - remaining agent reads by tier.tsv")}
    lines = sum(int(estimate[tier]["lines_without_an_answer"]) for tier in TIERS)
    hours = sum(float(estimate[tier]["running_hours"]) for tier in TIERS)
    usd = sum(float(estimate[tier]["together_usd"]) for tier in TIERS)
    weekly = sum(float(estimate[tier]["weekly_limit_points"]) for tier in TIERS)
    print(f"agent reads of the group that waits (not on the list under the plan) | lines {lines} | running hours at the measured pace, main session included | {hours:.2f} | U.S. dollars at list prices | {usd:.2f} | weekly points | {weekly:.1f}")

    value_files = sorted((DOWNLOADS / "DBnomics").glob("series values *.json"), key=lambda path: path.stat().st_mtime)
    gaps = [later.stat().st_mtime - earlier.stat().st_mtime for earlier, later in zip(value_files, value_files[1:])]
    print(f"economy files, pace of this afternoon's fetch | files {len(value_files)} | seconds between two files, each with a pause of 3 seconds | " + " ".join(f"{gap:.1f}" for gap in gaps) + f" | mean {statistics.fmean(gaps):.1f} | median {statistics.median(gaps):.1f}")
    readings = {row["reading"]: row for row in table(AFTERNOON / "sources read by program (all areas).tsv")}
    plan = (("prices by the month (BIS)", "R01"), ("policy rate (BIS)", "R02"), ("exchange rate against the U.S. dollar by the month (BIS)", "R19"), ("household income, Eurostat quarterly accounts by sector", "R20"),
            ("output, OECD quarterly accounts", "R09"), ("real consumption per person, OECD household dashboard", "R08"), ("wages by the year, OECD", "R12"))
    pages_small = 0
    for name, reading in plan:
        areas = int(readings[reading]["areas_with_series"])
        pages = math.ceil(areas / PAGE)
        pages_small += pages
        print(f"economy files still to fetch | {name} | reading {reading} | areas with a series {areas} | files of {PAGE} series, if each area has one series | {pages}")
    mean_gap = statistics.fmean(gaps)
    print(f"economy files still to fetch, without publication-date editions | files, if each area has one series | {pages_small} | minutes at the mean pace | {pages_small * mean_gap / 60:.1f}")
    editions_path = DOWNLOADS / "DBnomics" / EDITIONS_FILE
    if editions_path.is_file():
        data = json.loads(editions_path.read_text(encoding="utf-8"))
        facets = data.get("series_dimensions_facets") or {}
        in_window = {entry["code"]: int(entry["count"]) for entry in facets.get("EDITION", []) if "201001" <= entry["code"] <= "202512"}
        series = sum(in_window.values())
        pages = math.ceil(series / PAGE)
        print(f"publication-date editions (output, household consumption, prices; OECD) | editions from 2010-01 to 2025-12 | {len(in_window)} | series in them | {series} | files of {PAGE} series | {pages} | hours at the mean pace | {pages * mean_gap / 3600:.2f}")
    else:
        print("publication-date editions | the list of editions is not on disk; run the command editions")

    rows, _symbols, _provider_list = companies_of_the_plan()
    with_facts = sorted((row["company_number"] for row in rows if row["processed_so_far"] == "yes" and row["group"] in (GROUP_PROFIT, GROUP_NO_PROFIT)), key=int)
    step = max(1, len(with_facts) // FACTS_SAMPLE)
    sample = with_facts[::step][:FACTS_SAMPLE]
    started = time.monotonic()
    read = facts = size = 0
    with zipfile.ZipFile(FACTS) as archive:
        names = set(archive.namelist())
        for number in sample:
            member = f"CIK{int(number):010d}.json"
            if member not in names:
                continue
            info = archive.getinfo(member)
            if info.file_size > MAX_MEMBER_BYTES:
                continue
            data = json.loads(archive.read(member))
            read += 1
            size += info.file_size
            facts += sum(len(units) for taxonomy in data.get("facts", {}).values() for tag in taxonomy.values() for units in tag.get("units", {}).values())
    seconds = time.monotonic() - started
    print(f"pass over the tagged facts, timed on a sample | companies of the list with tagged facts | {len(with_facts)} | sample, every {step}th by company number | {len(sample)} | files read | {read} | megabytes read | {size / 1e6:.0f} | facts counted | {facts}"
          f" | seconds | {seconds:.1f} | seconds a company | {seconds / max(read, 1):.3f} | minutes for all at that pace | {seconds / max(read, 1) * len(with_facts) / 60:.1f}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("list", "economies", "editions", "time"):
        commands.add_parser(name).add_argument("--overwrite", action="store_true", help="replace this command's own tables")
    arguments = parser.parse_args()
    return {"list": command_list, "economies": command_economies, "editions": command_editions, "time": command_time}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main())
