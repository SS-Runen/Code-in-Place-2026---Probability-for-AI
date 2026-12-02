#!/usr/bin/env python3
"""Checks the numbers of the note in this folder: each row of the table of section 7 of the note is computed again, by code of this program (it imports none of the counting
programs beside it), from the tables in force, the download records or the saved outputs, and compared with the number the note states.

Written by the AI (Claude Opus 5.5) on 2026-12-02 for `note on the pipeline recheck (written by the AI, 2026-12-02).md`. It writes nothing; it prints one line per number and a total.
--plant-error adds 1 to one number computed here (the training rows of the company table, N11), in memory only, to show that the check can fail.
Run from the variant folder:
  python -I -B "Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/check_note_numbers.py" [--plant-error]
"""
from __future__ import annotations

import csv
import gzip
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parents[1]
NOTE = HERE / "note on the pipeline recheck (written by the AI, 2026-12-02).md"
TABLES = VARIANT / "Processed data" / "Tables of measures"
YEARS = {str(year) for year in range(2010, 2026)}
SEVENTEEN = {"C01": ["C01_net_income"], "C02": ["C02_total_assets"], "C03": ["C03_equity"], "C04": ["C04_cash_from_operations"], "C05": ["C05_share_pay"], "C06": ["C06_buybacks"],
             "C07": ["C07_capital_expenditure"], "C08": ["C08_purchase_obligations_total"],
             "C09": ["C09_operating_lease_liability", "C09_lease_liabilities_international", "C09_finance_lease_liability", "C09_future_minimum_operating_lease_payments"],
             "C10": ["C10_shares_balance_sheet", "C10_shares_cover_page", "C10_shares_weighted_average_basic", "C10_shares_weighted_average_diluted", "C10_shares_issued"],
             "C13": ["C13_free_cash_flow"], "C14": ["C14_return_on_assets"], "C15": ["C15_return_on_equity"], "C16": ["C16_equity_against_total_assets"],
             "C17": ["C17_current_liabilities"], "C18": ["C18_noncurrent_liabilities"], "H03": ["H03_total_liabilities"]}


def thousands(value: int) -> str:
    return f"{value:,}"


def percent(part: float, whole: float) -> str:
    return f"{100 * part / whole:.1f}%"


def filled(row: dict, columns: list[str]) -> bool:
    return any((row.get(column) or "").strip() for column in columns)


def as_number(text: str) -> float | None:
    try:
        return float(text) if text.strip() else None
    except ValueError:
        return None


def latest_output(prefix: str) -> str:
    """The text of the newest printed output of this folder whose name begins with prefix (outside the folder of superseded runs)."""
    files = sorted(path for path in HERE.glob(prefix + "*.txt"))
    return files[-1].read_text(encoding="utf-8") if files else ""


def from_the_tables(plant: bool) -> dict[str, str]:
    numbers: dict[str, str] = {}
    sides, companies = Counter(), defaultdict(set)
    cells = filled_cells = 0
    present = Counter()
    complete = Counter()
    rows_years = 0
    roa_years = defaultdict(set)
    equity_nonpositive = 0
    roa_values = roa_beyond = 0
    december = year_ends = accrual_differs = outside = 0
    other_currency = 0
    calculated = Counter()
    with_value = Counter()
    c06 = Counter()
    years_of = defaultdict(set)
    us_company = {}
    with open(TABLES / "company measures by fiscal year.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            sides[row["side"]] += 1
            if row["side"] != "training":
                continue
            company, year = row["company_number"], row["year_of_accrual"]
            companies["training"].add(company)
            us_company[company] = row["home_economy"] == "US"
            got = {measure: filled(row, columns) for measure, columns in SEVENTEEN.items()}
            cells += len(SEVENTEEN)
            filled_cells += sum(got.values())
            for measure in ("C05", "C06", "C07", "C08", "C09", "C17"):
                present[measure] += got[measure]
            present["C19"] += bool(row["C19_current_liabilities_from_the_lines_of_the_balance_sheet"].strip())
            year_ends += 1
            december += row["fiscal_year_end"][5:7] == "12"
            accrual_differs += bool(year) and row["fiscal_year_end"][:4] != year
            other_currency += row["currency"] != "USD"
            flags = set(row["values_calculated"].replace(";", " ").split())
            for item, column in (("C18", "C18_noncurrent_liabilities"), ("H03", "H03_total_liabilities")):
                if row[column].strip():
                    with_value[item] += 1
                    calculated[item] += item in flags
            if year not in YEARS:
                outside += 1
                continue
            rows_years += 1
            years_of[company].add(year)
            complete["four"] += all(got[measure] for measure in ("C01", "C02", "C03", "C04"))
            complete["ratios"] += all(got[measure] for measure in ("C13", "C14", "C15", "C16"))
            complete["twelve"] += all(got[measure] for measure in ("C01", "C02", "C03", "C04", "C07", "C13", "C14", "C15", "C16", "H03", "C17", "C18"))
            if got["C14"]:
                roa_years[company].add(year)
            equity = as_number(row["C03_equity"])
            equity_nonpositive += equity is not None and equity <= 0
            roa = as_number(row["C14_return_on_assets"])
            if roa is not None:
                roa_values += 1
                roa_beyond += abs(roa) > 1
            profit = as_number(row["C01_net_income"])
            if profit is not None:
                state = "with" if row["C06_buybacks"].strip() else "without"
                c06[(state, "rows")] += 1
                c06[(state, "losses")] += profit < 0
    training_rows = sides["training"] + (1 if plant else 0)
    numbers["N11"] = "; ".join(thousands(value) for value in (sides["training"] + sides["test"], training_rows, sides["test"], len(companies["training"])))
    numbers["N12"] = f"{thousands(cells - filled_cells)} of {thousands(cells)} ({percent(cells - filled_cells, cells)})"
    numbers["N13"] = "; ".join(f"{measure} {thousands(present[measure])} ({percent(present[measure], sides['training'])})" for measure in ("C05", "C06", "C07", "C08", "C09", "C17", "C19"))
    numbers["N14"] = "; ".join(f"{thousands(complete[key])} ({percent(complete[key], rows_years)})" for key in ("four", "ratios", "twelve")) + f" of {thousands(rows_years)}"
    numbers["N15"] = f"{thousands(sum(1 for years in roa_years.values() if len(years) >= 5))} of {thousands(len(companies['training']))}"
    numbers["N20"] = f"{thousands(equity_nonpositive)} of {thousands(rows_years)} ({percent(equity_nonpositive, rows_years)})"
    numbers["N21"] = f"{thousands(roa_beyond)} of {thousands(roa_values)} ({percent(roa_beyond, roa_values)})"
    numbers["N22"] = f"{percent(december, year_ends)}; {thousands(accrual_differs)} ({percent(accrual_differs, year_ends)}); {thousands(outside)} ({percent(outside, year_ends)})"
    numbers["N23"] = f"{percent(c06[('with', 'losses')], c06[('with', 'rows')])}; {percent(c06[('without', 'losses')], c06[('without', 'rows')])}"
    numbers["N24"] = f"{percent(calculated['C18'], with_value['C18'])}; {percent(calculated['H03'], with_value['H03'])}"
    numbers["N25"] = f"{thousands(other_currency)} ({percent(other_currency, year_ends)})"
    numbers["N26"] = thousands(sum(1 for years in years_of.values() if max(years) < "2020"))

    priced, paired = set(), 0
    p02 = defaultdict(set)
    with gzip.open(TABLES / "month-end prices and price changes.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            priced.add(row["company_number"])
            if row["P02_12m"].strip():
                p02[row["company_number"]].add(row["month"])
    with open(TABLES / "company measures by fiscal year.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["side"] == "training" and row["year_of_accrual"] in YEARS and row["company_number"] in priced:
                paired += row["date_filed"][:7] in p02[row["company_number"]]
    covered = sum(1 for row in csv.DictReader(open(VARIANT / "Processed data" / "Collection coverage" / "companies.tsv", encoding="utf-8"), delimiter="\t") if row["covered"] == "yes")
    training_priced = {company for company in priced if company in companies["training"]}
    numbers["N17"] = f"{thousands(len(priced))}; {thousands(len(training_priced))}; {thousands(covered)} ({percent(len(priced), covered)}); {thousands(paired)} of {thousands(rows_years)}"
    numbers["N18"] = f"{percent(sum(us_company[company] for company in training_priced), len(training_priced))}; {percent(sum(us_company.values()), len(us_company))}"

    economy = set()
    with open(TABLES / "economy measures.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["measure"] == "E03" and row["value"].strip():
                economy.add((row["economy"], row["period"][:4]))
    e03 = 0
    with open(TABLES / "company measures by fiscal year.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["side"] == "training" and row["year_of_accrual"] in YEARS:
                e03 += (row["home_economy"], row["year_of_accrual"]) in economy
    numbers["N16"] = f"{thousands(e03)} ({percent(e03, rows_years)})"

    coverage = {row["company_number"]: row for row in csv.DictReader(open(VARIANT / "Processed data" / "Collection coverage" / "companies.tsv", encoding="utf-8"), delimiter="\t")}
    r7 = [row["company_number"] for row in csv.DictReader(open(VARIANT / "Companies left out of the collection.tsv", encoding="utf-8"), delimiter="\t") if row["rule"].startswith("R7")]
    numbers["N27"] = f"{thousands(len(r7))} ({percent(sum(coverage[company]['home_economy'] == 'US' for company in r7), len(r7))})"
    return numbers


def from_the_records() -> dict[str, str]:
    numbers: dict[str, str] = {}
    downloads = VARIANT / "Data downloads"
    rows = []
    for line in (downloads / "Download manifest.md").read_text(encoding="utf-8").splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split(" | ")]
        if line.startswith("| ") and len(cells) >= 11 and cells[0].isdigit():
            rows.append((cells[1].strip("`"), cells[3], cells[8]))
    names = {name for name, _source, _who in rows}
    deleted = {row["folder_and_file"] for row in csv.DictReader(open(downloads / "Deleted files.tsv", encoding="utf-8"), delimiter="\t")}
    on_disk = {str(path.relative_to(downloads)) for path in downloads.rglob("*") if path.is_file() and path.parent != downloads and "_incoming" not in path.parts}
    filings = {name for name, source, _who in rows if source == "SEC filings"}
    by_student = sum(1 for _name, _source, who in rows if not who.startswith("AI"))
    numbers["N07"] = f"{thousands(len(rows))}; {thousands(len(names))}; {thousands(len(names & on_disk))}; {thousands(len((names & deleted) - on_disk))}; {thousands(len((filings & deleted) - on_disk))}; {by_student}"
    register = Counter(row["status"] for row in csv.DictReader(open(VARIANT / "Measures register.tsv", encoding="utf-8"), delimiter="\t"))
    numbers["N01"] = f"{sum(register.values())}; {register['in use']}; {register['used by a rule']}; {register['defined, not ruled on']}; {register['helper, no measure']}; {register['dropped']}"
    tools = [path for path in (VARIANT / "General tools").glob("*.py") if not path.name.startswith("test_")]
    numbers["N04"] = f"{len(list((VARIANT / 'Ad hoc').rglob('*.py')))}; {len([path for path in (VARIANT / 'Ad hoc').iterdir() if path.is_dir()])}; {len(tools)}"
    inventory = latest_output("inventory, programs")
    match = re.search(r"commands by use \| fetch \(network; a key or the SEC contact\) (\d+) \| library or helper (\d+) \| one-time: made a fixed result (\d+) \| records of the work (\d+) \| run again by a rebuild (\d+)", inventory)
    numbers["N02"] = f"rebuild {match.group(5)}; fetch {match.group(1)}; one-time {match.group(3)}; records {match.group(4)}; library {match.group(2)}" if match else "(output not found)"
    unused = re.search(r"functions defined (\d+) \| used nowhere (\d+)", latest_output("inventory, unused"))
    numbers["N03"] = f"{unused.group(1)}; {unused.group(2)}" if unused else "(output not found)"
    bare = latest_output("bare clone")
    tests = re.search(r"tests \| programs (\d+) \| exit 0 (\d+)", bare)
    stage = re.search(r"bare stage 1 \| exit (\d+) .*?rows (\d+)", bare)
    numbers["N05"] = f"{tests.group(2)} of {tests.group(1)}" if tests else "(output not found)"
    numbers["N06"] = f"exit {stage.group(1)}; rows {stage.group(2)}" if stage else "(output not found)"
    compare = re.search(r"compare \| tables (\d+) \| same bytes (\d+)", latest_output("comparison of the rebuilt tables"))
    numbers["N28"] = f"{compare.group(2)} of {compare.group(1)}" if compare else "(output not found)"
    return numbers


def for_the_models() -> dict[str, str]:
    """N29 to N37 (sections 8 and 9): N32 to N36 computed again from the tables, N29 to N31 and N37 read from the saved outputs of the two counting programs."""
    numbers: dict[str, str] = {}
    p02_12, p02_60 = defaultdict(set), defaultdict(set)
    with gzip.open(TABLES / "month-end prices and price changes.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["P02_12m"].strip():
                p02_12[row["company_number"]].add(row["month"])
            if row["P02_60m"].strip():
                p02_60[row["company_number"]].add(row["month"])
    priced = set(p02_12) | set(p02_60)
    with gzip.open(TABLES / "month-end prices and price changes.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
        priced |= {row["company_number"] for row in csv.DictReader(handle, delimiter="\t")}
    paired = Counter()
    paired_companies = defaultdict(set)
    us_priced = defaultdict(dict)
    lease, lease_rows = Counter(), Counter()
    currencies = defaultdict(set)
    with open(TABLES / "company measures by fiscal year.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            company, side, year = row["company_number"], row["side"], row["year_of_accrual"]
            if side == "training":
                currencies[company].add(row["currency"])
            if year not in YEARS:
                continue
            if side == "training" and year in ("2018", "2019"):
                lease_rows[year] += 1
                lease[year] += bool(row["C09_operating_lease_liability"].strip())
            if company in priced:
                us_priced[side][company] = row["home_economy"] == "US"
                filed = row["date_filed"][:7]
                for label, months in (("12", p02_12), ("60", p02_60)):
                    if filed in months[company]:
                        paired[(side, label)] += 1
                        paired_companies[(side, label)].add(company)
    numbers["N32"] = f"{thousands(paired[('training', '12')])} ({len(paired_companies[('training', '12')])}); {thousands(paired[('test', '12')])} ({len(paired_companies[('test', '12')])})"
    numbers["N33"] = f"{thousands(paired[('training', '60')])} ({len(paired_companies[('training', '60')])}); {thousands(paired[('test', '60')])} ({len(paired_companies[('test', '60')])})"
    numbers["N34"] = "; ".join(percent(sum(us_priced[side].values()), len(us_priced[side])) for side in ("training", "test"))
    numbers["N35"] = f"{percent(lease['2018'], lease_rows['2018'])}; {percent(lease['2019'], lease_rows['2019'])}"
    numbers["N36"] = f"{sum(1 for values in currencies.values() if len(values) > 1)} of {thousands(len(currencies))}"
    measures = latest_output("companies with all their measures")
    most = re.findall(r"the most measures in use that one company has in some company-year \| (\d+) of (\d+)", measures)
    all34 = re.findall(r"\| ALL \| L1 every one of the 34 measures in some company-year \| (\d+)", measures)
    strict = re.findall(r"\| THEIR \| L2 one complete company-year \| with a price change over 12 months from the month of filing \| (\d+)", measures)
    looser = re.findall(r"\| THEIR without the items a company may have none of \| L2 one complete company-year \| with a price change over 12 months from the month of filing \| (\d+)", measures)
    years = re.findall(r"\| THEIR without the items a company may have none of \| company-years complete with a price change over 12 months \| (\d+)", measures)
    numbers["N29"] = f"{most[0][0]} of {most[0][1]}; {all34[0]}; {all34[1]}" if most and len(all34) == 2 else "(output not found)"
    numbers["N30"] = f"{strict[0]}; {strict[1]}; {looser[0]}; {looser[1]}" if len(strict) == 2 and len(looser) == 2 else "(output not found)"
    numbers["N31"] = f"{thousands(int(years[0]))}; {thousands(int(years[1]))}" if len(years) == 2 else "(output not found)"
    fitness = re.search(r"company-years with a price change over 12 months from the month of filing (\d+) \| lacking each measure: E04 (\d+) \(([\d.]+%)\)", latest_output("fitness for the models"))
    numbers["N37"] = f"{thousands(int(fitness.group(2)))} of {thousands(int(fitness.group(1)))} ({fitness.group(3)})" if fitness else "(output not found)"
    return numbers


def prices_and_their_measures() -> dict[str, str]:
    """N38, N39 and N41 (section 10) computed again by code of its own; N40 read from the saved output."""
    numbers: dict[str, str] = {}
    base = ["C01_net_income", "C02_total_assets", "C03_equity", "C04_cash_from_operations", "C07_capital_expenditure", "C13_free_cash_flow", "C14_return_on_assets",
            "C15_return_on_equity", "C16_equity_against_total_assets", "H03_total_liabilities"]
    shares = ["C10_shares_balance_sheet", "C10_shares_cover_page", "C10_shares_weighted_average_basic", "C10_shares_weighted_average_diluted", "C10_shares_issued"]
    banks = ["B01_efficiency_ratio", "B02_net_interest_income_against_total_assets", "B03_deposits_against_total_assets", "B04_liabilities_due_on_demand_or_within_a_year_approximated",
             "B05_liabilities_due_after_a_year_approximated_as_total_less_b04"]
    economy = set()
    with open(TABLES / "economy measures.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["value"].strip():
                economy.add((row["measure"], row["economy"], row["period"][:4]))
    with gzip.open(TABLES / "month-end prices and price changes.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
        priced = {row["company_number"] for row in csv.DictReader(handle, delimiter="\t")}
    doubtful = set()
    with gzip.open(VARIANT / "Processed data" / "Company item values" / "item values by company and fiscal year.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["item"] == "H03" and "doubt" in row["note"].lower():
                doubtful.add((row["company_number"], row["fiscal_year_end"]))
    years_of = defaultdict(dict)       # company -> {year: True if some row of the year is complete}
    who = {}
    with open(TABLES / "company measures by fiscal year.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            year, company = row["year_of_accrual"], row["company_number"]
            if year not in YEARS or company not in priced:
                continue
            kind, home = row["kind"], row["home_economy"]
            who[company] = (row["side"], kind in ("banks and lenders", "insurers", "other finance"))
            ok = all(row[column].strip() for column in base) and any(row[column].strip() for column in shares)
            ok = ok and (company, row["fiscal_year_end"]) not in doubtful
            if kind == "banks and lenders":
                ok = ok and all(row[column].strip() for column in banks)
            elif kind == "insurers":
                ok = ok and bool(row["I01_claims_against_premiums"].strip())
            elif kind != "other finance":
                ok = ok and bool(row["C17_current_liabilities"].strip() or row["C19_current_liabilities_from_the_lines_of_the_balance_sheet"].strip()) and bool(row["C18_noncurrent_liabilities"].strip())
            needed = ["E01", "E02", "E05"] + (["E03", "E06", "E07"] if home == "US" else ["E04"])
            ok = ok and all((measure, home, year) in economy for measure in needed)
            years_of[company][year] = years_of[company].get(year, False) or ok
    complete, with_prices, complete_years, life_years = Counter(), Counter(), Counter(), Counter()
    for company, years in years_of.items():
        side, financial = who[company]
        with_prices[(side, "all")] += 1
        with_prices[(side, "financial")] += financial
        first, last = int(min(years)), int(max(years))
        life = [str(year) for year in range(first, last + 1)]
        complete[side] += all(years.get(year, False) for year in life)
        complete_years[side] += sum(1 for year in life if years.get(year, False))
        life_years[side] += len(life)
    numbers["N38"] = f"{complete['test']}; {complete['training']}"
    numbers["N39"] = f"{with_prices[('test', 'all')]} ({with_prices[('test', 'financial')]}); {with_prices[('training', 'all')]} ({with_prices[('training', 'financial')]})"
    numbers["N41"] = f"{thousands(complete_years['test'])} of {thousands(life_years['test'])}; {thousands(complete_years['training'])} of {thousands(life_years['training'])}"
    output = latest_output("companies with prices and their measures")
    variants = []
    for name in ("V1 also C05, C06, C08, C09", "V2 without E04", "V3 also a price in every year of its life", "V4 banks without B04 and B05", "V5 a doubtful total of liabilities counts"):
        found = re.findall(re.escape(name) + r" \| companies with prices and every applicable measure in every year of their life \| (\d+)", output)
        variants += found if len(found) == 2 else ["(output not found)"]
    numbers["N40"] = "; ".join(variants)
    return numbers


def stated_numbers() -> dict[str, str]:
    """The table of section 7 of the note: | id | what | number as stated | output |."""
    stated = {}
    for line in NOTE.read_text(encoding="utf-8").splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split(" | ")]
        if line.startswith("| N") and len(cells) >= 4 and re.fullmatch(r"N\d\d", cells[0]):
            stated[cells[0]] = cells[2]
    return stated


def main() -> int:
    plant = "--plant-error" in sys.argv[1:]
    computed = {**from_the_records(), **from_the_tables(plant), **for_the_models(), **prices_and_their_measures()}
    stated = stated_numbers()
    failures = 0
    for key in sorted(set(stated) | set(computed)):
        verdict = "pass" if stated.get(key) == computed.get(key) else "FAIL"
        failures += verdict == "FAIL"
        print(f"{key} | stated {stated.get(key, '(not in the note)')} | computed {computed.get(key, '(not computed here)')} | {verdict}")
    print(f"checks | {len(set(stated) | set(computed))} | failed | {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
