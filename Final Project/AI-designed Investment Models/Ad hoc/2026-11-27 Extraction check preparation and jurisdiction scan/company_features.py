"""One row per company with what is known about how its values were extracted and what kind of company it is.

Written by the AI (Claude Opus 5.5) on 2026-11-27 for the student's order to prepare a correctness check of the extractions
on a sample: to find the order and the method version under which each company was processed, and the features that may
change the quality of an extraction, without reviewing companies one by one.

Reads (all on disk, read-only; paths relative to the variant folder):
  Processed data/Company list/companies.tsv                          company list (21,317 companies)
  Data splits/master/units.csv                                        side of the master split
  Processed data/Essential items/states by company.tsv                state of each item in tagged facts
  Processed data/Company profit/companies and profit.tsv              profit years from tagged facts
  Processed data/Statement files joined/states by company.tsv         presence in the statement files
  Processed data/Values from report text/companies and reports to read.tsv   companies of the text path
  Ad hoc/2026-11-26 Search methods/run on the remaining reports/reports to run.tsv   reports of the run
  Ad hoc/2026-11-26 Search methods/run on the remaining reports/texts/<company>.txt  the first rows only (cover page)
  Ad hoc/2026-11-26 Search methods/run on the remaining reports/spot checks/...      order, requests, accepted values,
                                                                                     identity rule, answers, files moved aside
  Ad hoc/2026-11-26 Search methods/reference reads/                    reference reads (file names only)
  <this folder>/agent launches from transcripts.tsv                    written by agent_launches_from_transcripts.py
  Data downloads/World Bank/countries.json                             country names and two-letter codes

Writes one tab-separated file (path given with --out); refuses to replace it unless --overwrite is given.
Prints counts as "label | number" lines. Nothing else is changed.

The country of the cover page is found by a pattern: the row that names the "principal executive offices" and the two rows
before it are searched for a country name or a U.S. state. It is the AI's heuristic, not a reading of each report; its
agreement with the company list is printed where both exist.
"""

import argparse
import csv
import datetime
import json
import os
import re
import sys

csv.field_size_limit(10_000_000)

US_STATES = {
    "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR", "California": "CA", "Colorado": "CO",
    "Connecticut": "CT", "Delaware": "DE", "Florida": "FL", "Georgia": "GA", "Hawaii": "HI", "Idaho": "ID",
    "Illinois": "IL", "Indiana": "IN", "Iowa": "IA", "Kansas": "KS", "Kentucky": "KY", "Louisiana": "LA",
    "Maine": "ME", "Maryland": "MD", "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN", "Mississippi": "MS",
    "Missouri": "MO", "Montana": "MT", "Nebraska": "NE", "Nevada": "NV", "New Hampshire": "NH", "New Jersey": "NJ",
    "New Mexico": "NM", "New York": "NY", "North Carolina": "NC", "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK",
    "Oregon": "OR", "Pennsylvania": "PA", "Rhode Island": "RI", "South Carolina": "SC", "South Dakota": "SD",
    "Tennessee": "TN", "Texas": "TX", "Utah": "UT", "Vermont": "VT", "Virginia": "VA", "Washington": "WA",
    "West Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY", "District of Columbia": "DC",
}
# Names that the World Bank list spells otherwise, or that it does not hold; the AI's list.
EXTRA_COUNTRY_NAMES = {
    "People's Republic of China": "CN", "P.R. China": "CN", "PRC": "CN", "China": "CN", "Hong Kong": "HK",
    "Taiwan": "TW", "Republic of China": "TW", "Korea": "KR", "South Korea": "KR", "United Kingdom": "GB",
    "England": "GB", "Scotland": "GB", "Wales": "GB", "U.K.": "GB", "British Virgin Islands": "VG", "BVI": "VG",
    "Cayman Islands": "KY", "Grand Cayman": "KY", "Bermuda": "BM", "Hamilton, Bermuda": "BM", "Russia": "RU",
    "Vietnam": "VN", "Viet Nam": "VN", "Macau": "MO", "Macao": "MO", "Czech Republic": "CZ", "Turkey": "TR",
    "Netherlands": "NL", "The Netherlands": "NL", "Holland": "NL", "Isle of Man": "IM", "Jersey": "JE",
    "Guernsey": "GG", "Puerto Rico": "PR", "Bahamas": "BS", "Curacao": "CW", "Ontario": "CA", "Quebec": "CA",
    "British Columbia": "CA", "Alberta": "CA", "Canada": "CA", "Israel": "IL", "Singapore": "SG", "Malaysia": "MY",
    "Japan": "JP", "Germany": "DE", "France": "FR", "Switzerland": "CH", "Australia": "AU", "Brazil": "BR",
    "Mexico": "MX", "India": "IN", "Ireland": "IE", "Greece": "GR", "Luxembourg": "LU", "Monaco": "MC",
    "Philippines": "PH", "Thailand": "TH", "Indonesia": "ID", "Argentina": "AR", "Chile": "CL", "Peru": "PE",
    "Colombia": "CO", "South Africa": "ZA", "United Arab Emirates": "AE", "Dubai": "AE", "Cyprus": "CY",
}
OFFICES = re.compile(r"principal\s+executive\s+office", re.IGNORECASE)
ZIP_US = re.compile(r"\b\d{5}(?:-\d{4})?\b")
STATE_CODE = re.compile(r"\b(" + "|".join(sorted(set(US_STATES.values()))) + r")\b")


def read_tsv(path):
    """Return the rows of a tab-separated file with a header as a list of dicts."""
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def country_names(world_bank_countries_path):
    """Return {name: two-letter code} from the World Bank country list (countries only, not groups), with the AI's extras."""
    with open(world_bank_countries_path, encoding="utf-8") as handle:
        payload = json.load(handle)
    names = {}
    for entry in payload[1]:
        if entry.get("region", {}).get("value", "").strip() == "Aggregates":
            continue
        names[entry["name"]] = entry["iso2Code"]
    names.update(EXTRA_COUNTRY_NAMES)
    return names


STATE_NAME_TEXT = "|".join(sorted((re.escape(s) for s in US_STATES), key=len, reverse=True))
STATE_NAME = re.compile(r"(?<![A-Za-z])(" + STATE_NAME_TEXT + r")(?![A-Za-z])", re.IGNORECASE)
US_ADDRESS_BY_NAME = re.compile(r"(?<![A-Za-z])(" + STATE_NAME_TEXT + r")\.?,?\s+\d{5}(?:-\d{4})?(?!\d)", re.IGNORECASE)
US_ADDRESS_BY_CODE = re.compile(r"\b(" + "|".join(sorted(set(US_STATES.values()))) + r")\.?,?\s+\d{5}(?:-\d{4})?(?!\d)")


def country_of_cover_page(lines, names):
    """Return (two-letter code or '', how found) from the first rows of a report text.

    Order of the tests: (1) a U.S. state, by name or code, followed by a five-digit ZIP code is a U.S. address;
    (2) otherwise U.S. state names are taken out and country names are matched without regard to case, the last one
    in the address counting; (3) otherwise a U.S. state name, or a state code with a ZIP code anywhere, means the U.S.
    Taking state names out first keeps "New Jersey", "New Mexico" and the state of Georgia from being read as Jersey,
    Mexico or the country Georgia; the cost is that an address in the country Georgia is read as a U.S. state.
    Test (1) keeps U.S. towns named like countries (for example Panama City, Florida) from being read as those countries."""
    for index, line in enumerate(lines):
        if OFFICES.search(line):
            window = " ".join(lines[max(0, index - 2): index + 1])
            window = OFFICES.split(window)[0]
            if US_ADDRESS_BY_NAME.search(window) or US_ADDRESS_BY_CODE.search(window):
                return "US", "U.S. state with ZIP code before 'principal executive offices'"
            had_state_name = bool(STATE_NAME.search(window))
            rest = STATE_NAME.sub(" ", window)
            hits = []
            for name, code in names.items():
                position = [m.start() for m in re.finditer(r"(?<![A-Za-z])" + re.escape(name) + r"(?![A-Za-z])", rest, re.IGNORECASE)]
                if position:
                    hits.append((position[-1], len(name), code))
            if hits:
                hits.sort()
                return hits[-1][2], "country name before 'principal executive offices'"
            if had_state_name:
                return "US", "U.S. state name before 'principal executive offices'"
            if ZIP_US.search(window) and STATE_CODE.search(window):
                return "US", "U.S. state code and ZIP code before 'principal executive offices'"
            return "", "address row found, no country recognised"
    return "", "no row naming the principal executive offices in the first rows"


def first_rows(path, limit):
    """Return at most `limit` text rows of a numbered report text, without the row numbers."""
    rows = []
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if len(rows) >= limit:
                break
            parts = line.rstrip("\n").split("\t", 1)
            rows.append(parts[1] if len(parts) == 2 and parts[0].isdigit() else line.rstrip("\n"))
    return rows


def answer_summary(path):
    """Return counts of statuses and the set of currencies in one spot-check answer file."""
    found = not_disclosed = unclear = 0
    currencies = set()
    with open(path, encoding="utf-8") as handle:
        next(handle, None)
        for line in handle:
            cells = line.rstrip("\n").split("\t")
            if len(cells) < 2:
                continue
            status = cells[1].strip()
            if status == "found":
                found += 1
                if len(cells) > 5 and cells[5].strip():
                    currencies.add(cells[5].strip())
            elif status == "not disclosed":
                not_disclosed += 1
            elif status == "unclear":
                unclear += 1
    return found, not_disclosed, unclear, currencies


def items_of_request(path):
    """Return the items named as '## item' headings in a spot-check request."""
    with open(path, encoding="utf-8") as handle:
        return [line[3:].strip() for line in handle if line.startswith("## ")]


def address_window(lines):
    """Return the text searched for the country: the row naming the principal executive offices and the two rows before it."""
    for index, line in enumerate(lines):
        if OFFICES.search(line):
            return OFFICES.split(" ".join(lines[max(0, index - 2): index + 1]))[0]
    return ""


def print_address_sample(arguments):
    """Print address windows of a keyed-hash sample of the texts of the run, with the country the pattern assigns."""
    import hashlib
    texts = os.path.join(arguments.variant, "Ad hoc/2026-11-26 Search methods/run on the remaining reports/texts")
    names = country_names(os.path.join(arguments.variant, "Data downloads/World Bank/countries.json"))
    files = sorted(os.listdir(texts))
    keyed = sorted(files, key=lambda f: hashlib.sha256((arguments.seed_text + f).encode()).hexdigest())
    for name in keyed[: arguments.print_address_sample]:
        lines = first_rows(os.path.join(texts, name), arguments.cover_rows)
        code, how = country_of_cover_page(lines, names)
        window = re.sub(r"\s+", " ", address_window(lines))[-160:]
        print(f"{name.split('.')[0]} | {code or '-'} | {how} | {window}")


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--variant", required=True, help="the variant folder")
    parser.add_argument("--launches", required=True, help="agent launches from transcripts.tsv")
    parser.add_argument("--out", required=True)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--cover-rows", type=int, default=120, help="rows of each text searched for the cover page")
    parser.add_argument("--print-address-sample", type=int, default=0,
                        help="print this many address windows with the country assigned, for a check by eye; nothing is written")
    parser.add_argument("--seed-text", default="", help="seed text for the address sample")
    arguments = parser.parse_args(argv)
    if arguments.print_address_sample:
        print_address_sample(arguments)
        return
    if os.path.exists(arguments.out) and not arguments.overwrite:
        sys.exit(f"refused: {arguments.out} exists; give --overwrite to replace it")
    v = arguments.variant
    search = os.path.join(v, "Ad hoc/2026-11-26 Search methods")
    run = os.path.join(search, "run on the remaining reports")
    spot = os.path.join(run, "spot checks")

    companies = read_tsv(os.path.join(v, "Processed data/Company list/companies.tsv"))
    side = {row["unit"]: row["side"] for row in csv.DictReader(open(os.path.join(v, "Data splits/master/units.csv"), encoding="utf-8"))}
    states = {row["company_number"]: row for row in read_tsv(os.path.join(v, "Processed data/Essential items/states by company.tsv"))}
    profit = {row["company_number"]: row for row in read_tsv(os.path.join(v, "Processed data/Company profit/companies and profit.tsv"))}
    statement = {row["company_number"]: row for row in read_tsv(os.path.join(v, "Processed data/Statement files joined/states by company.tsv"))}
    text_path = {row["cik"]: row for row in read_tsv(os.path.join(v, "Processed data/Values from report text/companies and reports to read.tsv"))}
    in_run = {row["cik"]: row for row in read_tsv(os.path.join(run, "reports to run.tsv"))}
    order = [line.strip() for line in open(os.path.join(spot, "order of the spot checks.txt"), encoding="utf-8") if line.strip()]
    line_of = {company: number for number, company in enumerate(order, 1)}
    accepted = {}
    for row in read_tsv(os.path.join(spot, "accepted values.tsv")):
        accepted[row["cik"]] = accepted.get(row["cik"], 0) + 1
    identity = {}
    for row in read_tsv(os.path.join(spot, "settled by identity.tsv")):
        identity[row["cik"]] = identity.get(row["cik"], 0) + 1
    moved_aside = {}
    for name in os.listdir(os.path.join(spot, "answers (faulty form, moved aside 2026-11-26)")):
        company = name.split(" ")[0].split(".")[0]
        moved_aside[company] = moved_aside.get(company, 0) + 1
    reference_reads = {name.split(".")[0] for name in os.listdir(os.path.join(search, "reference reads"))}
    launches = {}
    for row in read_tsv(arguments.launches):
        if row["kind"] == "launch" and row["task_file"].startswith(("v1", "v2", "v3")) and row["company"]:
            launches.setdefault(row["company"], []).append(row)
    names = country_names(os.path.join(v, "Data downloads/World Bank/countries.json"))

    columns = [
        "company", "side", "industry_division", "industry_code", "size_category", "first_quarter", "last_quarter",
        "quarters_with_report", "first_leaving_form_date", "country_in_company_list", "kind", "finer_kind",
        "tags_in_the_file", "state_total_assets", "state_equity", "state_profit", "state_cash_from_operations",
        "state_number_of_shares", "state_capital_expenditure", "profit_state", "fiscal_years_with_profit",
        "first_fiscal_year_end", "last_fiscal_year_end", "in_statement_files", "in_text_path", "text_form",
        "text_date_filed", "text_bytes", "in_run", "spot_check_line", "items_requested", "items_accepted_by_programs",
        "items_settled_by_identity", "answered", "found", "not_disclosed", "unclear", "currencies", "answer_time",
        "spot_check_launches", "producing_launch_version", "producing_launch_effort", "producing_launch_time",
        "moved_aside_for_form", "reference_read", "country_on_cover_page", "how_cover_page_country_was_found",
    ]
    out_rows = []
    for company_row in companies:
        c = company_row["company_number"]
        st = states.get(c, {})
        pr = profit.get(c, {})
        row = {
            "company": c, "side": side.get(c, ""), "industry_division": company_row["industry_division"],
            "industry_code": company_row["industry_code"], "size_category": company_row["size_category"],
            "first_quarter": company_row["first_quarter"], "last_quarter": company_row["last_quarter"],
            "quarters_with_report": company_row["quarters_with_report"],
            "first_leaving_form_date": company_row["first_leaving_form_date"],
            "country_in_company_list": company_row["country_of_business_address"],
            "kind": st.get("kind", ""), "finer_kind": st.get("finer_kind", ""), "tags_in_the_file": st.get("tags_in_the_file", ""),
            "state_total_assets": st.get("total_assets", ""), "state_equity": st.get("equity", ""),
            "state_profit": st.get("profit", ""), "state_cash_from_operations": st.get("cash_from_operations", ""),
            "state_number_of_shares": st.get("number_of_shares", ""), "state_capital_expenditure": st.get("capital_expenditure", ""),
            "profit_state": pr.get("state", ""), "fiscal_years_with_profit": pr.get("fiscal_years_with_profit", ""),
            "first_fiscal_year_end": pr.get("first_fiscal_year_end", ""), "last_fiscal_year_end": pr.get("last_fiscal_year_end", ""),
            "in_statement_files": statement.get(c, {}).get("in_the_statement_files", ""),
            "in_text_path": "yes" if c in text_path else "no",
            "text_form": (in_run.get(c) or text_path.get(c) or {}).get("form", ""),
            "text_date_filed": (in_run.get(c) or text_path.get(c) or {}).get("date_filed", ""),
            "text_bytes": (in_run.get(c) or {}).get("bytes", "") or (text_path.get(c) or {}).get("bytes_when_read_before", ""),
            "in_run": "yes" if c in in_run else "no", "spot_check_line": line_of.get(c, ""),
            "items_requested": "", "items_accepted_by_programs": accepted.get(c, 0) if c in in_run else "",
            "items_settled_by_identity": identity.get(c, 0) if c in in_run else "",
            "answered": "", "found": "", "not_disclosed": "", "unclear": "", "currencies": "", "answer_time": "",
            "spot_check_launches": len(launches.get(c, [])), "producing_launch_version": "", "producing_launch_effort": "",
            "producing_launch_time": "", "moved_aside_for_form": moved_aside.get(c, 0),
            "reference_read": "yes" if c in reference_reads else "no",
            "country_on_cover_page": "", "how_cover_page_country_was_found": "",
        }
        request = os.path.join(spot, "requests", f"{c}.md")
        if os.path.exists(request):
            row["items_requested"] = len(items_of_request(request))
        answer = os.path.join(spot, "answers", f"{c}.tsv")
        if os.path.exists(answer):
            found, not_disclosed, unclear, currencies = answer_summary(answer)
            answer_time = datetime.datetime.fromtimestamp(os.stat(answer).st_mtime)
            row.update({"answered": "yes", "found": found, "not_disclosed": not_disclosed, "unclear": unclear,
                        "currencies": " ".join(sorted(currencies)), "answer_time": answer_time.strftime("%Y-%m-%dT%H:%M:%S")})
            before = [launch for launch in launches.get(c, []) if launch["time"] <= row["answer_time"]]
            if before:
                producing = max(before, key=lambda launch: launch["time"])
                row.update({"producing_launch_version": producing["task_file"], "producing_launch_effort": producing["effort"],
                            "producing_launch_time": producing["time"]})
        elif c in line_of:
            row["answered"] = "no"
        text = os.path.join(run, "texts", f"{c}.txt")
        if os.path.exists(text):
            code, how = country_of_cover_page(first_rows(text, arguments.cover_rows), names)
            row["country_on_cover_page"], row["how_cover_page_country_was_found"] = code, how
        out_rows.append(row)

    with open(arguments.out, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(out_rows)

    def count(predicate):
        return sum(1 for r in out_rows if predicate(r))
    print(f"companies | {len(out_rows)}")
    print(f"in the text path | {count(lambda r: r['in_text_path'] == 'yes')}")
    print(f"in the run of the remaining reports | {count(lambda r: r['in_run'] == 'yes')}")
    print(f"in the order of the spot checks | {count(lambda r: r['spot_check_line'] != '')}")
    print(f"answered | {count(lambda r: r['answered'] == 'yes')}")
    print(f"answered without a producing launch found | {count(lambda r: r['answered'] == 'yes' and not r['producing_launch_version'])}")
    both = [r for r in out_rows if r["country_on_cover_page"] and r["country_in_company_list"]]
    print(f"cover-page country and company-list country both known | {len(both)}")
    print(f"of these, the same | {sum(1 for r in both if r['country_on_cover_page'] == r['country_in_company_list'])}")


if __name__ == "__main__":
    main(sys.argv[1:])
