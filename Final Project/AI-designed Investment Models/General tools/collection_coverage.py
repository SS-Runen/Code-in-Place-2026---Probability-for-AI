#!/usr/bin/env python3
"""Which home economies and which companies the data collection covers: the tier of each economy, the student's rule on tiers, and the student's limit to the companies that were processed and have a profit figure.

Written by the AI (Claude Fable 5.2) on 2026-11-27 at the student's order of 14:38 (decision record, entry 385): "Remove jurisdictions and companies that meet provide information that is as informative as tier D, E, or lower. I want to exclude them from data collection coverage."
Changed on 2026-11-27 after the student's decision of 15:59 (entry 394), which made the plan of entry 390 the rule: "My plan now is to limit the analysis and data collection to companies that have been processed so far and which meet the criteria for tier C or higher."
The tier rule itself is the AI's definition of the same day (first written in `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/scope_of_collection.py`, which is a one-off and is left as it was run). This module is the one place for the tier rule and for the rule on coverage. The explanation for people is `Collection coverage.md` at the top of the variant.

A home economy is the economy whose measures are attached to a company (the country of its reporting currency if that is not the U.S. dollar, otherwise its address; the companies table that this program reads has it). A tier says how well the economy's measures are known:

  A  the BIS series of government debt and of private debt on disk for 48 or more of the 64 quarters of 2010 to 2025; series by the quarter or finer for household income, output and consumer spending;
     consumer prices by the month; publication-date editions for output and for prices. The United States is in A through its own monthly accounts on disk.
  B  the BIS series of private debt on disk; output and consumer spending by the quarter or finer; consumer prices by the month. No household income by the quarter was found; publication dates are not required.
  C  the BIS series of private debt on disk and consumer prices by the month; output or consumer spending by the quarter is missing in the lists read.
  D  yearly World Bank series only (10 or more of the 14 indicators on disk have 12 or more of the 16 years).
  E  less than that.
  U  the company has no home economy (no address known, or only a registration address).

"Series in the lists read" means: the area has a series in the lists of areas that `Data downloads/DBnomics/` holds as files (a list says that a series exists, not from when).

Changed on 2026-11-30 by the student's decision of 09:57 (decision record, entry 413; the question was whether a yearly IMF debt series may stand in for the BIS quarterly one in the tier rule; the answer: "Yes, widen").
For an economy WITHOUT the BIS's quarterly series of private debt, the IMF's yearly debt series stand in for it in tiers B and C. What counts, as the AI showed it to the student before the decision:
  the debt series: the government debt of the IMF's World Economic Outlook (actual years only) and the private debt of the IMF's Global Debt Database, each with ENOUGH_YEARS or more years of 2010 to 2025;
  B  with that: real GDP and real private consumption by the quarter in the IMF's quarterly accounts, each with ENOUGH_QUARTERS or more quarters, and the IMF's consumer price index with ENOUGH_MONTHS or more months;
  C  with that: the IMF's consumer price index with ENOUGH_MONTHS or more months.
For these economies the three kinds of series are judged from the IMF's files on disk (counted periods), not from the lists read. Tier A is unchanged, and so is every economy that has the BIS's series.
The counts come from the function imf_by_economy of `Ad hoc/2026-11-30 IMF data for the gaps of the economies/imf_coverage.py`, the program of the analysis that the student decided on, so that the rule uses the very counts shown.

The rule on companies (entries 385, 387 and 394). A company is covered if all three hold:
  1. its home economy is in tier A, B or C. Tiers D and E and companies without a home economy are outside; that the last count as "lower" is the AI's reading of the words "or lower";
  2. it was processed when the list was limited: it is in any group below but "report text, waiting for an agent read" and "no data on any path";
  3. it has a profit figure: its profit by fiscal year is in the profit table, or the report-text run holds a net income for it (accepted by the two program readers, or found by an agent).
What "processed" and "profit figure" mean is the AI's reading. The student had it before them when deciding (the note of `Ad hoc/2026-11-27 Target list (processed companies in tiers A to C)/`). Condition 3 follows row C01 of `Measures register.tsv`: a company without profit goes on the list of companies left out.

The groups of companies, from the data path of the companies table and the files of the report-text run:
  profit by fiscal year in the table            the data path is "tagged facts, profit by fiscal year"
  report text, read by an agent                 the data path is "report text" and the run holds an answer file for the company
  report text, no request to an agent written   the data path is "report text", and the company is neither in the fixed order of requests nor answered
  report text, waiting for an agent read        the data path is "report text", the company is in the fixed order and has no answer file
  tagged facts, no profit by fiscal year        the data path of that name
  statement files only                          the data path of that name
  no data on any path                           everything else

An economy is covered if its tier is A, B or C and it has a covered company.

Added 2026-11-30 at the student's order of 20:48 (decision record, entry 459): a company that stands in the list `Companies left out of the collection.tsv` is not covered, whatever its tier and group.
The list is kept by `General tools/find_companies_to_leave_out.py` (stage 6b), which finds the companies whose reporting currency changes over their fiscal years and those with a purchase obligation tagged in a unit
that is no currency. Its rows are never taken out by a program, so a company that left the coverage once stays out at every later build. The column reason of companies.tsv names the rule.
Leaving a company out of coverage deletes nothing: the list of companies, the processed tables and the master split stay as they are; the collection programs skip what is outside (decision record, entry 234: a dropped company stays on record).
The list is the state of the files at the time of the build. A later build that would change the set of covered companies is refused unless --covered-set-may-change is given, so that the student's list does not move unnoticed.

Commands:
  build   reads the companies table, the table of readings and the files of the report-text run, computes the tier of every home economy from the files on disk, writes `Processed data/Collection coverage/` (economies.tsv, companies.tsv, record.json)
  show    prints the counts of the tables on disk
Bounds: every input is a table of at most a few megabytes, read row by row; the answer files of the report-text run are at most MAX_ANSWER_FILES small tables. Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import economy_files  # noqa: E402

PROJECT = Path(__file__).resolve().parent.parent
OUT_FOLDER = PROJECT / "Processed data" / "Collection coverage"
DEFAULT_COMPANIES = PROJECT / "Ad hoc" / "2026-11-27 Philippines, missing economy data, progress and cost" / "companies - home economy and completeness.tsv"
DEFAULT_READINGS = PROJECT / "Ad hoc" / "2026-11-27 Philippines, missing economy data, progress and cost" / "sources read by program (all areas).tsv"
DEFAULT_TEXT_RUN = PROJECT / "Ad hoc" / "2026-11-26 Search methods" / "run on the remaining reports" / "spot checks"
DEFAULT_IMF_PROGRAM = PROJECT / "Ad hoc" / "2026-11-30 IMF data for the gaps of the economies" / "imf_coverage.py"
DEFAULT_LEFT_OUT = PROJECT / "Companies left out of the collection.tsv"   # the list of stage 6b; an absent file is an empty list
FIRST_YEAR, LAST_YEAR = 2010, 2025
ENOUGH_QUARTERS, ENOUGH_YEARS, ENOUGH_INDICATORS, ENOUGH_MONTHS = 48, 12, 10, 144
GOVERNMENT, PRIVATE = "credit to general government", "credit to the private non-financial sector"
BASIS_BIS, BASIS_IMF, BASIS_OWN = "the BIS's series by the quarter", "the IMF's series by the year (the student's decision of 2026-11-30, entry 413)", "the United States' own accounts"
TIERS = {
    "A": "debt, household income, output, spending and prices by the quarter or finer, with publication dates",
    "B": "private debt (by the quarter from the BIS, or by the year from the IMF), output and spending by the quarter, prices by the month; no household income by the quarter",
    "C": "private debt (by the quarter from the BIS, or by the year from the IMF) and prices by the month; output or spending by the quarter missing",
    "D": "yearly series only",
    "E": "less than yearly series",
    "U": "no home economy",
}
COVERED_TIERS = ("A", "B", "C")
GROUP_PROFIT = "profit by fiscal year in the table"
GROUP_TEXT_AGENT = "report text, read by an agent"
GROUP_TEXT_NO_REQUEST = "report text, no request to an agent written"
GROUP_TEXT_WAITING = "report text, waiting for an agent read"
GROUP_NO_PROFIT = "tagged facts, no profit by fiscal year"
GROUP_STATEMENTS = "statement files only"
GROUP_NONE = "no data on any path"
GROUPS = (GROUP_PROFIT, GROUP_TEXT_AGENT, GROUP_TEXT_NO_REQUEST, GROUP_NO_PROFIT, GROUP_STATEMENTS, GROUP_TEXT_WAITING, GROUP_NONE)
PROCESSED_GROUPS = (GROUP_PROFIT, GROUP_TEXT_AGENT, GROUP_TEXT_NO_REQUEST, GROUP_NO_PROFIT, GROUP_STATEMENTS)
DECIDED_IN = ("decision record, entries 385 (tiers A, B and C; the student's order of 2026-11-27, 14:38), 387 (tier C stays), 394 (only companies processed so far that have a profit figure; the student's decision of 2026-11-27, 15:59) "
              "413 (the IMF's yearly debt series may stand in for the BIS's quarterly one in tiers B and C; the student's decision of 2026-11-30, 09:57) "
              "and 459 (companies whose reporting currency changes over their fiscal years, and companies with a purchase obligation in a unit that is no currency, leave the list of targets; the student's order of 2026-11-30, 20:48)")
MAX_ROWS = 2_000_000
MAX_ANSWER_FILES = 50_000


def table(path: Path):
    with open(path, encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle, delimiter="\t")):
            if number > MAX_ROWS:
                raise ValueError(f"{path.name} has more rows than MAX_ROWS")
            yield row


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def sha256_lines(lines: list[str]) -> str:
    """The SHA-256 of the lines joined by line feeds; for a fingerprint of a list."""
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def finest_reading(rows: list[dict]) -> dict[str, dict[str, str]]:
    """Return {area: {family: "month", "quarter", "year" or "editions"}} from the rows of a table of readings: for each area and family the finest clock among the readings that name the area.

    A row needs the cells "family", "frequency" and "key_areas_present" (area codes separated by spaces). A family that begins with "publication dates" is recorded as "editions"."""
    rank = {"month": 0, "quarter": 1, "quarter and year": 1, "quarter and year (frequency per area not read)": 1, "year": 2}
    order = ("month", "quarter", "year", "editions")
    finest: dict[str, dict[str, str]] = defaultdict(dict)
    for row in rows:
        clock = "editions" if row["family"].startswith("publication dates") else order[rank[row["frequency"]]]
        for area in row["key_areas_present"].split():
            earlier = finest[area].get(row["family"])
            if earlier is None or order.index(clock) < order.index(earlier):
                finest[area][row["family"]] = clock
    return dict(finest)


def tier_of(code: str, quarters_government: int, quarters_private: int, yearly_indicators: int, read: dict[str, str], imf: dict[str, int] | None = None) -> str:
    """Return the tier letter of a home economy. Pure: the same inputs give the same letter.

    code: the economy's code, "" for no home economy. quarters_*: quarters of 2010 to 2025 with a value in the BIS series on disk.
    yearly_indicators: how many of the 14 World Bank indicators on disk have ENOUGH_YEARS or more years. read: {family: clock} from `finest_reading`.
    imf: periods of 2010 to 2025 with a value in the IMF's files on disk, under the names government_debt_years, private_debt_years, gdp_quarters, consumption_quarters and price_months; a name that is missing counts as 0.
    The IMF's counts are looked at only for an economy without the BIS's quarterly series of private debt (the student's decision of 2026-11-30, entry 413); they never lift an economy into tier A."""
    if code == "":
        return "U"
    private = quarters_private >= ENOUGH_QUARTERS
    fine = lambda family: read.get(family) in ("month", "quarter")
    core = private and fine("output") and fine("consumer spending") and read.get("prices") == "month"
    if code == "US" or (core and quarters_government >= ENOUGH_QUARTERS and fine("household income") and "publication dates: output" in read and "publication dates: prices" in read):
        return "A"
    if core:
        return "B"
    if private and read.get("prices") == "month":
        return "C"
    held = imf or {}
    if not private and held.get("government_debt_years", 0) >= ENOUGH_YEARS and held.get("private_debt_years", 0) >= ENOUGH_YEARS and held.get("price_months", 0) >= ENOUGH_MONTHS:
        return "B" if held.get("gdp_quarters", 0) >= ENOUGH_QUARTERS and held.get("consumption_quarters", 0) >= ENOUGH_QUARTERS else "C"
    if yearly_indicators >= ENOUGH_INDICATORS:
        return "D"
    return "E"


def debt_basis(code: str, tier: str, quarters_private: int) -> str:
    """Which debt series stands behind a covered tier of an economy: the BIS's by the quarter, the IMF's by the year, or (United States) its own accounts; "" for a tier that is not covered. Pure."""
    if tier not in COVERED_TIERS:
        return ""
    if quarters_private >= ENOUGH_QUARTERS:
        return BASIS_BIS
    return BASIS_OWN if code == "US" else BASIS_IMF


def imf_counts(program: Path) -> tuple[dict[str, dict[str, int]], dict[str, str]]:
    """({economy code: the IMF's counts in the form that `tier_of` takes}, {name of an IMF file read: its SHA-256}) from the function imf_by_economy of the analysis program of 2026-11-30.
    The rule uses that program's counting, so that the tiers rest on the very numbers that were shown to the student before the decision of entry 413."""
    spec = importlib.util.spec_from_file_location("imf_coverage_for_the_tier_rule", program)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    names = {"weo_years": "government_debt_years", "gdd_private_years": "private_debt_years", "gdp_periods": "gdp_quarters", "consumption_periods": "consumption_quarters", "cpi_months": "price_months"}
    counts = {code: {new: int(held.get(old, 0)) for old, new in names.items()} for code, held in module.imf_by_economy().items()}
    return counts, {name: sha256_file(module.IMF / name) for name in module.FILES.values()}


def covered(tier: str) -> bool:
    """The rule on tiers (entry 385): True for the tiers whose companies can be covered."""
    return tier in COVERED_TIERS


def reason(tier: str) -> str:
    """The reason that follows from the tier alone."""
    return "in coverage" if covered(tier) else ("no home economy" if tier == "U" else f"tier {tier}: {TIERS[tier]}")


def group_of(data_path: str, has_request: bool, has_answer: bool) -> str:
    """The group of a company from its data path and the state of its request in the report-text run. Pure."""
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


def has_profit_figure(group: str, net_income_in_the_text_run: bool) -> bool:
    """True if the company's profit by fiscal year is in the profit table, or it is of a report-text group that was read and the run holds a net income for it. Pure."""
    return group == GROUP_PROFIT or (group in (GROUP_TEXT_AGENT, GROUP_TEXT_NO_REQUEST) and net_income_in_the_text_run)


def company_covered(tier: str, group: str, profit_figure: bool, left_out: bool = False) -> bool:
    """The rule on companies (entries 385, 387, 394 and 459): the tier is covered, the company was processed, it has a profit figure, and it does not stand in the list of companies left out. Pure."""
    return covered(tier) and group in PROCESSED_GROUPS and profit_figure and not left_out


def company_reason(tier: str, group: str, profit_figure: bool, left_out_rule: str = "") -> str:
    """Why a company is in coverage or outside it; the first condition that fails is named. left_out_rule: the rule of the company's row in the list of companies left out, or '' if it has none."""
    if not covered(tier):
        return reason(tier)
    if group not in PROCESSED_GROUPS:
        return f"not processed when the list was limited (entry 394): {group}"
    if not profit_figure:
        return f"processed, no profit figure (entry 394): {group}"
    if left_out_rule:
        return f"left out at the student's order (entries 459, 461 and 465): {left_out_rule}"
    return "in coverage"


def economy_covered(tier: str, companies_covered: int) -> bool:
    """An economy is covered if its tier is covered and it has a covered company. Pure."""
    return covered(tier) and companies_covered > 0


def economy_reason(tier: str, companies_covered: int) -> str:
    if not covered(tier):
        return reason(tier)
    return "in coverage" if companies_covered > 0 else f"tier {tier} is covered, but none of its companies is (entry 394)"


def set_change(before: set[str], now: set[str]) -> tuple[set[str], set[str]]:
    """Return (members that leave, members that enter) when the set `before` becomes the set `now`. Pure."""
    return before - now, now - before


def text_run_state(folder: Path) -> tuple[set[str], set[str], set[str]]:
    """Return (companies with a request in the fixed order, companies with an answer file, companies for which the run holds a net income) from the folder "spot checks" of the report-text run.

    A net income is held if the two program readers accepted one (the table of accepted values) or an agent's answer file has a line net_income with the status found."""
    requests = {line.strip() for line in (folder / "order of the spot checks.txt").read_text(encoding="utf-8").split("\n") if line.strip()}
    answers = sorted((folder / "answers").glob("*.tsv"))
    if len(answers) > MAX_ANSWER_FILES:
        raise ValueError(f"more than MAX_ANSWER_FILES answer files in {folder}")
    answered = {path.stem for path in answers}
    with_net_income = {row["cik"] for row in table(folder / "accepted values.tsv") if row["item"] == "net_income"}
    for path in answers:
        if any(row["item"] == "net_income" and (row["status"] or "").strip() == "found" for row in table(path)):
            with_net_income.add(path.stem)
    return requests, answered, with_net_income


def tiers_of_economies(codes: list[str], readings: list[dict], downloads: Path, imf: dict[str, dict[str, int]] | None = None) -> dict[str, dict]:
    """Return {code: {"tier", "name", "quarters_government", "quarters_private", "yearly_indicators", "read", "imf", "debt_basis"}} for the codes given, from the files on disk. imf: the counts of `imf_counts`, by economy code."""
    quarters_all = set(economy_files.periods_between("quarter", FIRST_YEAR, LAST_YEAR))
    years_all = set(economy_files.periods_between("year", FIRST_YEAR, LAST_YEAR))
    bis = {name: economy_files.bis_values(downloads / economy_files.BIS_FILES[name][0], economy_files.BIS_FILES[name][1]) for name in (GOVERNMENT, PRIVATE)}
    countries = economy_files.world_bank_countries(downloads / "World Bank" / "countries.json")
    world_bank = {indicator: economy_files.world_bank_values(economy_files.world_bank_file(downloads, indicator)) for indicator in economy_files.WORLD_BANK_INDICATORS}
    read = finest_reading(readings)
    result = {}
    for code in codes:
        country = countries.get(code, {})
        counts = {name: sum(1 for period in bis[name].get(code, {}) if period in quarters_all) for name in (GOVERNMENT, PRIVATE)}
        yearly = sum(1 for values in world_bank.values() if country.get("iso3") and sum(1 for year in values.get(country["iso3"], {}) if year in years_all) >= ENOUGH_YEARS)
        area_read, held = dict(read.get(code, {})), dict((imf or {}).get(code, {}))
        tier = tier_of(code, counts[GOVERNMENT], counts[PRIVATE], yearly, area_read, held)
        result[code] = {"tier": tier, "name": country.get("name") or {"": "no home economy", "XM": "euro area, member not known", "TW": "Taiwan"}.get(code, "not in the World Bank's list"),
                        "quarters_government": counts[GOVERNMENT], "quarters_private": counts[PRIVATE], "yearly_indicators": yearly, "read": area_read, "imf": held, "debt_basis": debt_basis(code, tier, counts[PRIVATE])}
    return result


def command_build(arguments: argparse.Namespace) -> int:
    out = Path(arguments.out)
    if out.exists() and any(out.iterdir()) and not arguments.overwrite:
        print(f"refused | {out.name} holds files; pass --overwrite to replace this program's own tables")
        return 2
    companies = list(table(Path(arguments.companies)))
    readings = list(table(Path(arguments.readings)))
    text_run = Path(arguments.text_run)
    requests, answered, with_net_income = text_run_state(text_run)
    downloads = PROJECT / "Data downloads"
    imf, imf_files = imf_counts(Path(arguments.imf_program))
    economies = tiers_of_economies(sorted({row["home_economy"] for row in companies}), readings, downloads, imf)
    left_out_file = Path(arguments.left_out)
    left_out = {row["company_number"]: row["rule"] for row in table(left_out_file)} if left_out_file.is_file() else {}
    counts: dict[str, Counter] = defaultdict(Counter)
    company_rows = []
    for row in companies:
        code, number = row["home_economy"], row["company_number"]
        tier = economies[code]["tier"]
        group = group_of(row["data_path"], number in requests, number in answered)
        profit_figure = has_profit_figure(group, number in with_net_income)
        is_covered = company_covered(tier, group, profit_figure, number in left_out)
        counts[code]["companies"] += 1
        counts[code]["covered"] += is_covered
        counts[code]["profit"] += row["data_path"] == "tagged facts, profit by fiscal year"
        counts[code]["five"] += int(row["years_with_profit_and_price"] or 0) >= 5
        company_rows.append({"company_number": number, "side": row["side"], "home_economy": code, "tier": tier, "tier_covered": "yes" if covered(tier) else "no", "group": group,
                             "processed": "yes" if group in PROCESSED_GROUPS else "no", "profit_figure": "yes" if profit_figure else "no", "covered": "yes" if is_covered else "no",
                             "reason": company_reason(tier, group, profit_figure, left_out.get(number, "")), "data_path": row["data_path"]})
    now_covered = {row["company_number"] for row in company_rows if row["covered"] == "yes"}
    earlier_table = out / "companies.tsv"
    if earlier_table.is_file():
        before_covered = {row["company_number"] for row in table(earlier_table) if row.get("covered") == "yes"}
        leaving, entering = set_change(before_covered, now_covered)
        print(f"covered set | in the table on disk {len(before_covered)} | by this build {len(now_covered)} | leaving {len(leaving)} | entering {len(entering)}")
        if (leaving or entering) and not arguments.covered_set_may_change:
            print("refused | the set of covered companies would change; nothing was written | pass --covered-set-may-change only if the student ordered the change")
            return 2
    families = ("government debt", "private debt", "household income", "output", "consumer spending", "prices", "policy rate", "exchange rate", "publication dates: output", "publication dates: prices")
    economy_rows = []
    for code, entry in sorted(economies.items(), key=lambda pair: (pair[1]["tier"], -counts[pair[0]]["companies"], pair[0])):
        economy_rows.append({"home_economy": code or "(none)", "name": entry["name"], "tier": entry["tier"], "meaning_of_the_tier": TIERS[entry["tier"]], "tier_covered": "yes" if covered(entry["tier"]) else "no",
                             "covered": "yes" if economy_covered(entry["tier"], counts[code]["covered"]) else "no", "reason": economy_reason(entry["tier"], counts[code]["covered"]),
                             "companies": counts[code]["companies"], "companies_covered": counts[code]["covered"], "with_profit_by_fiscal_year": counts[code]["profit"], "with_5_or_more_fiscal_years_of_profit_and_price": counts[code]["five"],
                             "bis_quarters_of_64_government_debt": entry["quarters_government"], "bis_quarters_of_64_private_debt": entry["quarters_private"], "world_bank_indicators_with_12_or_more_years_of_14": entry["yearly_indicators"],
                             **{f"in the lists read: {family}": entry["read"].get(family, "") for family in families},
                             "debt_series_behind_the_tier": entry["debt_basis"], "imf_government_debt_actual_years_of_16": entry["imf"].get("government_debt_years", 0), "imf_private_debt_years_of_15": entry["imf"].get("private_debt_years", 0),
                             "imf_real_gdp_quarters_of_64": entry["imf"].get("gdp_quarters", 0), "imf_real_private_consumption_quarters_of_64": entry["imf"].get("consumption_quarters", 0),
                             "imf_consumer_price_months_of_192": entry["imf"].get("price_months", 0)})
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in (("economies.tsv", economy_rows), ("companies.tsv", company_rows)):
        with open(out / name, "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    by_tier = Counter(row["tier"] for row in company_rows)
    economies_by_tier = Counter(row["tier"] for row in economy_rows if row["home_economy"] != "(none)")
    answer_files = sorted((text_run / "answers").glob("*.tsv"))
    record = {"written": time.strftime("%Y-%m-%d %H:%M:%S"), "program": "General tools/collection_coverage.py", "program_sha256": sha256_file(Path(__file__)),
              "rule": f"a company is covered if its home economy is in tier {', '.join(COVERED_TIERS)}, it was processed when the list was limited, it has a profit figure, and it does not stand in the list of companies left out; an economy is covered if its tier is covered and it has a covered company",
              "list_of_companies_left_out": {"file": str(left_out_file.resolve().relative_to(PROJECT)) if left_out_file.is_file() else "no such file", "sha256": sha256_file(left_out_file) if left_out_file.is_file() else "", "companies": len(left_out),
                                             "of_them_covered_but_for_the_list": sum(1 for row in company_rows if row["reason"].startswith("left out at the student's order"))},
              "decided_in": DECIDED_IN, "tier_definitions": TIERS, "groups_that_count_as_processed": list(PROCESSED_GROUPS),
              "inputs": {str(Path(path).resolve().relative_to(PROJECT)): sha256_file(Path(path)) for path in [arguments.companies, arguments.readings, text_run / "order of the spot checks.txt", text_run / "accepted values.tsv"]
                         + [downloads / economy_files.BIS_FILES[name][0] for name in (GOVERNMENT, PRIVATE)] + [downloads / "World Bank" / "countries.json"]},
              "answer_files_of_the_report_text_run": {"folder": str((text_run / "answers").resolve().relative_to(PROJECT)), "files": len(answer_files), "sha256_of_the_list_of_names_and_hashes": sha256_lines([f"{path.name}\t{sha256_file(path)}" for path in answer_files])},
              "world_bank_indicator_files": {indicator: sha256_file(economy_files.world_bank_file(downloads, indicator)) for indicator in economy_files.WORLD_BANK_INDICATORS},
              "imf_files_behind_the_yearly_debt_rule": imf_files, "program_that_counts_the_imf_series": {str(Path(arguments.imf_program).resolve().relative_to(PROJECT)): sha256_file(Path(arguments.imf_program))},
              "economies_whose_tier_rests_on_the_imf_yearly_debt_series": sorted(code for code, entry in economies.items() if entry["debt_basis"] == BASIS_IMF),
              "companies": len(company_rows), "companies_by_tier": dict(sorted(by_tier.items())), "economies_by_tier": dict(sorted(economies_by_tier.items())),
              "companies_in_covered_tiers": sum(1 for row in company_rows if row["tier_covered"] == "yes"),
              "companies_in_covered_tiers_by_group": {group: sum(1 for row in company_rows if row["tier_covered"] == "yes" and row["group"] == group) for group in GROUPS},
              "companies_covered_by_group": {group: sum(1 for row in company_rows if row["covered"] == "yes" and row["group"] == group) for group in GROUPS},
              "companies_covered": len(now_covered), "companies_not_covered": len(company_rows) - len(now_covered), "sha256_of_the_sorted_list_of_covered_company_numbers": sha256_lines(sorted(now_covered, key=int)),
              "economies_covered": sum(1 for row in economy_rows if row["covered"] == "yes"), "economies_not_covered": sum(1 for row in economy_rows if row["covered"] == "no" and row["home_economy"] != "(none)")}
    (out / "record.json").write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"written | {out.relative_to(PROJECT)} | economies.tsv rows {len(economy_rows)} | companies.tsv rows {len(company_rows)} | record.json")
    return command_show(arguments)


def command_show(arguments: argparse.Namespace) -> int:
    out = Path(arguments.out)
    economies, companies = list(table(out / "economies.tsv")), list(table(out / "companies.tsv"))
    for tier in TIERS:
        members = [row for row in economies if row["tier"] == tier and row["home_economy"] != "(none)"]
        of_tier = [row for row in companies if row["tier"] == tier]
        print(f"tier {tier} | {TIERS[tier]} | {'tier covered' if covered(tier) else 'tier NOT covered'} | home economies {len(members)} | of them with a covered company {sum(1 for row in members if row['covered'] == 'yes')}"
              f" | companies {len(of_tier)} | of them covered {sum(1 for row in of_tier if row['covered'] == 'yes')} | with profit by fiscal year {sum(1 for row in of_tier if row['data_path'] == 'tagged facts, profit by fiscal year')}")
    in_tiers = [row for row in companies if row["tier_covered"] == "yes"]
    for group in GROUPS:
        members = [row for row in in_tiers if row["group"] == group]
        if members:
            print(f"group, tiers A to C | {group} | companies {len(members)} | with a profit figure {sum(1 for row in members if row['profit_figure'] == 'yes')} | covered {sum(1 for row in members if row['covered'] == 'yes')}")
    print(f"companies | {len(companies)} | in tiers A to C | {len(in_tiers)} | covered | {sum(1 for row in companies if row['covered'] == 'yes')} | not covered | {sum(1 for row in companies if row['covered'] == 'no')}")
    print(f"left out by the list of stage 6b, covered but for it | {sum(1 for row in companies if row['reason'].startswith(chr(108) + 'eft out at the student'))}")
    print("economies covered | " + " ".join(row["home_economy"] for row in economies if row["covered"] == "yes"))
    print("economies of a covered tier without a covered company | " + " ".join(row["home_economy"] for row in economies if row["covered"] == "no" and row["tier_covered"] == "yes"))
    print("economies of tiers that are not covered | " + " ".join(row["home_economy"] for row in economies if row["tier_covered"] == "no" and row["home_economy"] != "(none)"))
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("build", "show"):
        sub = commands.add_parser(name)
        sub.add_argument("--out", default=str(OUT_FOLDER))
        if name == "build":
            sub.add_argument("--companies", default=str(DEFAULT_COMPANIES), help="the table with one row per company: company_number, side, home_economy, data_path, years_with_profit_and_price")
            sub.add_argument("--readings", default=str(DEFAULT_READINGS), help="the table of readings: family, frequency, key_areas_present")
            sub.add_argument("--text-run", default=str(DEFAULT_TEXT_RUN), help="the folder \"spot checks\" of the report-text run: the fixed order of requests, the answer files, the table of accepted values")
            sub.add_argument("--imf-program", default=str(DEFAULT_IMF_PROGRAM), help="the analysis program whose function imf_by_economy counts the IMF's series on disk")
            sub.add_argument("--left-out", default=str(DEFAULT_LEFT_OUT), help="the list of companies left out (stage 6b); another path only in tests")
            sub.add_argument("--overwrite", action="store_true", help="replace this program's own tables")
            sub.add_argument("--covered-set-may-change", action="store_true", help="allow a build that changes which companies are covered; only at the student's order")
    arguments = parser.parse_args(argv)
    return {"build": command_build, "show": command_show}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
