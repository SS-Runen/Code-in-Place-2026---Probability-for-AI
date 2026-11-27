"""Recompute the numbers of "report (written by the AI, 2026-11-27).md" and compare them with the numbers written there.

Written by the AI (Claude Opus 5.5) on 2026-11-27 under the project's rule that numbers stating conclusions get a check
script with a planted-error mode. Where it can, it computes from the source files by another path than the scripts that
first printed the numbers (for example the versions from the transcript table and the answer files' times, not from
company features.tsv).

Use:
  python -I -B check_report_numbers.py --variant <variant folder>              all checks; exit code 1 if any fails
  python -I -B check_report_numbers.py --variant <...> --plant-error NAME       adds 1 to the expected value of NAME; the
                                                                                check of NAME must then fail
Reads only; writes nothing. Prints "name | expected | computed | pass or FAIL" lines and a last line of counts.

Extended on 2026-11-27 by the AI (Claude Fable 5.2, the session's model after the student's switch) for section 5 of the
report: (1) counts behind the strata of the helper agent's sampling design, counted here from the source files and not
from the helper's frame; (2) exact intervals of the counts known so far, by this file's own function; (3) dry runs of
the helper's program allocation_and_draw.py (it is started as a separate process, without a seed text, so it can draw
nothing), whose printed figures are compared with the figures the report states. A name of EXPECTED_TEXT can also be
given to --plant-error; a star is then put behind its expected text.
"""

import argparse
import csv
import datetime
import hashlib
import json
import math
import os
import subprocess
import sys

csv.field_size_limit(10_000_000)

EXPECTED = {
    "answer files": 1013, "first line without an answer": 1014, "company of line 1014": 1316854,
    "master split units": 21317, "master split test side": 4264, "company 1279740 on the test side": 1,
    "companies with a blank address country": 4414, "companies with an address country": 16903,
    "companies with an industry code": 16827, "text path companies": 2013, "text path companies with an industry code": 0,
    "text run reports": 1869, "text run reports with a cover-page country": 1668, "text run reports with cover-page country US": 1253,
    "answered v1 companies": 42, "answered v1 lines": 228, "answered v2 companies": 196, "answered v2 lines": 1061,
    "answered v3a companies": 640, "answered v3a lines": 3455, "answered v3b companies": 135, "answered v3b lines": 731,
    "agent lines found": 4086, "agent lines not disclosed": 1265, "agent lines unclear": 124,
    "found lines in USD": 3313, "found lines in another currency": 756, "found lines with no or unclear currency": 17,
    "found lines in CAD": 290, "found lines in EUR": 129, "found lines in RMB": 65,
    "v3 high: interest not disclosed": 340, "v3 high: interest found": 254, "v3 high: physical assets not disclosed": 236,
    "v3 high: physical assets found": 243,
    "accepted values by agreement": 6970, "values settled by identity": 69, "accepted values second writing identical": 1,
    "companies in the ticker key": 9633, "profit-year companies in the ticker key": 8967, "text path companies in the ticker key": 153,
    "answered companies in the ticker key": 84, "companies with profit years": 15572, "profit company-years": 131288,
    "last report 2010-2011: all": 2177, "last report 2010-2011: profit years": 81, "last report 2010-2011: text path": 1515,
    "last report 2010-2011: answered": 757, "last report 2021 on: all": 11926, "last report 2021 on: profit years": 9807,
    "last report 2021 on: text path": 50, "last report 2021 on: answered": 31,
    "profit companies in fiscal year 2011": 8374, "profit companies in fiscal year 2025": 6331, "least profit companies in a fiscal year 2010-2025": 6331,
    "most profit companies in a fiscal year 2010-2025": 8374, "profit-year companies with an industry code": 15378,
    "profit-year companies in manufacturing": 4975, "profit-year companies in finance, insurance, real estate": 3746,
    "profit-year companies with size 1-LAF": 3594, "profit-year companies with size 4-NON": 6914, "profit-year companies with size 5-SML": 2758,
    "test side: profit years": 3117, "test side: text path": 401, "test side: answered": 218,
    "address US: all": 14982, "address US: profit years": 12523, "address elsewhere: all": 3589, "address elsewhere: profit years": 2964,
    "tier monthly: answered": 680, "tier quarterly: answered": 214, "tier yearly: answered": 10, "tier none: answered": 1, "no country: answered": 108,
    "tier monthly: all": 14982, "tier quarterly: all": 3191, "tier yearly: all": 334, "tier none: all": 64, "no country: all": 2746,
    "tier quarterly: text run": 393, "tier yearly: text run": 19, "tier none: text run": 3, "no country: text run": 201,
    "Taiwan companies": 41, "launches of method tests v0": 108, "launches of the third test (10:02)": 34, "reference read launches": 147,
    "memory group OECD other: answered": 131, "memory group key partners: answered": 65, "memory group registration places: answered": 6,
    "prompt versions of the run": 15, "launches of the run": 1021, "folders with a current record naming the code": 5,
    "profit per-year tables of the two runs identical": 1, "entry 293 quotes 131 accepted and 130 the same": 1,
    "entry 301 quotes 117 accepted and 116 the same": 1, "entry 258 quotes 10 of 120 picks wrong": 1,
    "lines 239 to 246 launched before the second writing of the search hits": 1,
    # Section 5 and 8 (added by Claude Fable 5.2): counted here from the source files.
    "design: answered on the training side": 795, "design: answered with a symbol, training side": 67, "design: answered with a symbol, test side": 17,
    "design: companies with program-accepted values only": 687, "design: program-accepted only, training side": 557,
    "design: program-accepted only with a symbol, training side": 33, "design: program-accepted only with a symbol, test side": 6,
    "design: training-side companies in the scope of the text reads": 1352, "design: of them with a symbol": 100, "design: of them without a symbol": 1252,
    "design: companies of lines 239 to 246": 8, "design: companies of lines 239 to 246, training side": 6,
    "design: tagged values on the training side": 104430, "design: tagged values on the training side of companies with a symbol": 71408,
    "design: distinct company numbers in the ticker key": 11049, "design: rows of the ticker key": 14381,
    "design: profit values of method 4": 1729, "design: profit values of methods 6 to 9": 212, "design: profit values of method 5": 0,
    "design: profit values with a fiscal year end before 2010": 9213, "design: profit values with a fiscal year end after 2025": 951,
    "design: texts of the run with a length on file": 1869, "design: texts of the run above 9,000 rows": 67,
    "design: companies with an unclear line": 38, "design: companies whose answer file was written again": 32,
    "lines of the order without an answer": 810, "lines of the order without an answer whose company has a symbol": 58,
    "entry 301 quotes 207 items with 4 and 3 that differ": 1, "design runs wrote no file in this folder": 1,
}
# Texts that the report states and that are computed here as texts.
EXPECTED_TEXT = {
    "program allocation_and_draw.py, SHA-256 (first 16 of 64)": "42e8714fb005b147",
    "interval for 2 of 248 (percent)": "0.8 (0.1 to 2.9)", "interval for 7 of 207 (percent)": "3.4 (1.4 to 6.8)", "interval for 10 of 120 (percent)": "8.3 (4.1 to 14.8)",
}
TEXTS_WRITTEN = "Ad hoc/2026-11-26 Search methods/run on the remaining reports/texts written.tsv"
# Dry runs of the helper's program: label, arguments after the program's name, and the printed figures the report states.
DESIGN_RUNS = [
    ("size A, training side", ["--side", "training", "--option", "A", "--usd-per-read", "1.39", "--seconds-per-read", "83", "--summary-only"],
     {"reads": "166 (106)", "tagged filings": "60", "agent half-width": "3.8", "tagged half-width": "8.2", "hours": "3.8", "usd": "231"}),
    ("size B, training side", ["--side", "training", "--option", "B", "--usd-per-read", "1.39", "--seconds-per-read", "83"],
     {"strata": "24 (12)", "reads": "266 (106)", "tagged filings": "150", "tagged strata": "20", "agent half-width": "2.1", "tagged half-width": "4.4", "hours": "6.1", "usd": "370",
      "symbol companies read": "67.0", "v1 against v3a at 5%": "18.1", "v1 against v3a at 5%, level divided": "21.7"}),
    ("size C, training side", ["--side", "training", "--option", "C", "--usd-per-read", "1.39", "--seconds-per-read", "83", "--summary-only"],
     {"reads": "506 (106)", "tagged filings": "300", "agent half-width": "1.2", "tagged half-width": "3.0", "hours": "11.7", "usd": "703"}),
    ("size B, test side", ["--side", "test", "--option", "B", "--summary-only"], {"reads": "73 (32)", "tagged filings": "39"}),
    ("size B, both sides", ["--side", "pooled", "--option", "B", "--summary-only"], {"reads": "332 (131)", "tagged filings": "189"}),
    ("size B, cut by the 4 versions", ["--side", "training", "--option", "B", "--agent-strata", "versions", "--summary-only"], {"strata": "21 (11)", "reads": "260 (100)", "e4 companies read": "0.6"}),
    ("size B, cut by the 15 prompt versions", ["--side", "training", "--option", "B", "--agent-strata", "prompts", "--summary-only"], {"strata": "35 (13)", "reads": "277 (117)"}),
    ("size B, order cut after line 510", ["--side", "training", "--option", "B", "--order-breaks", "510", "--summary-only"], {"strata": "28 (15)", "reads": "266 (106)", "agent half-width": "2.1"}),
    ("size B, goal only reported", ["--side", "training", "--option", "B", "--goal", "ignore", "--summary-only"], {"reads": "166 (6)", "symbol companies read": "9.2", "symbol half-width": "9.5"}),
    ("size B, symbol cuts the strata", ["--side", "training", "--option", "B", "--goal", "strata", "--summary-only"], {"reads": "170 (10)", "symbol companies read": "13.0", "symbol half-width": "8.4"}),
    ("size B, symbol cuts the strata, weight 2", ["--side", "training", "--option", "B", "--goal", "strata", "--symbol-weight", "2", "--summary-only"], {"reads": "170 (10)", "symbol companies read": "19.0", "symbol half-width": "6.1"}),
    ("size B, only companies with a symbol", ["--side", "training", "--option", "B", "--goal", "eligible", "--summary-only"], {"reads": "100 (4)"}),
]
for _label, _arguments, _figures in DESIGN_RUNS:
    EXPECTED_TEXT[f"design run [{_label}]: stated as a dry run, exit code 0"] = "yes"
    for _field, _text in _figures.items():
        EXPECTED_TEXT[f"design run [{_label}]: {_field}"] = _text
# The line ranges of the 15 prompt blocks, in the order of their first launch, as the report states them.
EXPECTED_BLOCKS = [
    "1-30", "31-50", "31", "2, 20, 34", "3, 11, 38-39, 51-113", "114-170", "171-191", "192", "193-238",
    "239-242", "243-246", "247-253", "254-874", "875-878", "879-1013",
]


def read_tsv(path):
    """Return the rows of a tab-separated file with a header as a list of dicts."""
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def binomial_lower_tail(wrong, of, share):
    """Return P(X <= wrong) for X binomial with `of` trials and probability `share`."""
    return sum(math.comb(of, k) * share ** k * (1.0 - share) ** (of - k) for k in range(0, wrong + 1))


def exact_interval_text(wrong, of):
    """Return 'percent (lower to upper)' with the exact (Clopper-Pearson) 95% interval of `wrong` of `of`, one decimal each, found by bisection."""
    def solve(target, tail):
        low, high = 0.0, 1.0
        for _ in range(200):
            middle = (low + high) / 2.0
            if tail(middle) > target:
                low = middle
            else:
                high = middle
        return (low + high) / 2.0
    lower = 0.0 if wrong == 0 else solve(0.975, lambda share: binomial_lower_tail(wrong - 1, of, share))
    upper = 1.0 if wrong == of else solve(0.025, lambda share: binomial_lower_tail(wrong, of, share))
    return f"{100.0 * wrong / of:.1f} ({100.0 * lower:.1f} to {100.0 * upper:.1f})"


def tables_of_design_run(here, arguments, timeout_seconds=900):
    """Start allocation_and_draw.py as its own process (no seed text is passed, so it cannot draw) and return its printed tables as {title: {first cell: [other cells]}}, with the two keys 'dry run stated' and 'exit code' beside them."""
    completed = subprocess.run([sys.executable, "-I", "-B", os.path.join(here, "allocation_and_draw.py")] + list(arguments), capture_output=True, text=True, timeout=timeout_seconds, check=False)
    tables, title = {}, ""
    for line in completed.stdout.split("\n"):
        if line.startswith("[") and line.endswith("]"):
            title = line[1:-1]
        elif line.startswith("| ") and title:
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            tables.setdefault(title, {})[cells[0]] = cells[1:]
    tables["dry run stated"] = "dry run | no sample drawn | no file written" in completed.stdout
    tables["exit code"] = completed.returncode
    return tables


def figure_of_design_run(tables, field):
    """Return the printed text of one figure of a design run, or 'not printed'."""
    def row(title_start, first_cell_start):
        for title, rows in tables.items():
            if isinstance(rows, dict) and title.startswith(title_start):
                for first_cell, cells in rows.items():
                    if first_cell.startswith(first_cell_start):
                        return cells
        return None
    places = {
        "reads": ("summary of this run", "text path: reports to read in all", 0), "strata": ("summary of this run", "text path: strata (of them sampled", 0),
        "tagged filings": ("inputs and settings", "tagged filings to fetch and read on this side", 0), "tagged strata": ("summary of this run", "tagged path: strata", 0),
        "agent half-width": ("summary of this run", "agent_spot_check, all companies with an agent answer", 3), "tagged half-width": ("summary of this run", "tagged_profit, all strata weighted by their values", 3),
        "hours": ("summary of this run", "text path: hours for the reads at 83 seconds each", 0), "usd": ("summary of this run", "text path: reports to read times 1.39 USD per read", 0),
        "symbol companies read": ("summary of this run", "agent_spot_check, companies with a symbol in the ticker key", 0), "symbol half-width": ("summary of this run", "agent_spot_check, companies with a symbol in the ticker key", 3),
        "e4 companies read": ("summary of this run", "agent_spot_check, rule epoch e4", 0),
        "v1 against v3a at 5%": ("text path: smallest error rate of one version that can be told from another", "v1 against v3a", 5),
        "v1 against v3a at 5%, level divided": ("text path: smallest error rate of one version that can be told from another", "v1 against v3a", 8),
    }
    title_start, first_cell_start, index = places[field]
    cells = row(title_start, first_cell_start)
    return cells[index] if cells is not None and len(cells) > index else "not printed"


def compute(variant, here):
    """Return {name: computed value} for every name in EXPECTED and EXPECTED_TEXT."""
    got = {}
    spot = os.path.join(variant, "Ad hoc/2026-11-26 Search methods/run on the remaining reports/spot checks")
    answers_folder = os.path.join(spot, "answers")
    order = [line.strip() for line in open(os.path.join(spot, "order of the spot checks.txt"), encoding="utf-8") if line.strip()]
    answered = {name[:-4] for name in os.listdir(answers_folder) if name.endswith(".tsv")}
    got["answer files"] = len(answered)
    got["first line without an answer"] = next(i for i, c in enumerate(order, 1) if c not in answered)
    got["company of line 1014"] = int(order[1013])
    units = list(csv.DictReader(open(os.path.join(variant, "Data splits/master/units.csv"), encoding="utf-8")))
    side = {row["unit"]: row["side"] for row in units}
    got["master split units"] = len(units)
    got["master split test side"] = sum(1 for row in units if row["side"] == "test")
    got["company 1279740 on the test side"] = int(side.get("1279740") == "test")

    companies = read_tsv(os.path.join(variant, "Processed data/Company list/companies.tsv"))
    got["companies with a blank address country"] = sum(1 for row in companies if not row["country_of_business_address"])
    got["companies with an address country"] = sum(1 for row in companies if row["country_of_business_address"])
    got["companies with an industry code"] = sum(1 for row in companies if row["industry_code"])
    by_company = {row["company_number"]: row for row in companies}
    text_path = {row["cik"] for row in read_tsv(os.path.join(variant, "Processed data/Values from report text/companies and reports to read.tsv"))}
    got["text path companies"] = len(text_path)
    got["text path companies with an industry code"] = sum(1 for c in text_path if by_company[c]["industry_code"])
    run = {row["cik"] for row in read_tsv(os.path.join(variant, "Ad hoc/2026-11-26 Search methods/run on the remaining reports/reports to run.tsv"))}
    got["text run reports"] = len(run)
    features = {row["company"]: row for row in read_tsv(os.path.join(here, "company features.tsv"))}
    got["text run reports with a cover-page country"] = sum(1 for c in run if features[c]["country_on_cover_page"])
    got["text run reports with cover-page country US"] = sum(1 for c in run if features[c]["country_on_cover_page"] == "US")

    # Versions: from the transcript table and the answer files' times, not from company features.tsv.
    launches = {}
    for row in read_tsv(os.path.join(here, "agent launches from transcripts.tsv")):
        if row["kind"] == "launch" and row["task_file"][:2] in ("v1", "v2", "v3"):
            launches.setdefault(row["company"], []).append((row["time"], row["task_file"][:2], row["effort"]))
    version_of = {}
    for line, company in enumerate(order, 1):
        if company not in answered:
            continue
        written = datetime.datetime.fromtimestamp(os.stat(os.path.join(answers_folder, company + ".tsv")).st_mtime).strftime("%Y-%m-%dT%H:%M:%S")
        time, version, effort = max(launch for launch in launches.get(company, []) if launch[0] <= written)
        if version == "v3":
            version = "v3a" if line < 879 else "v3b"
        version_of[company] = (version, effort)
    statuses, currencies, v3_items = {}, {}, {}
    unclear_companies = set()
    for company, (version, effort) in version_of.items():
        lines_here = 0
        with open(os.path.join(answers_folder, company + ".tsv"), encoding="utf-8") as handle:
            next(handle, None)
            for text in handle:
                cells = text.rstrip("\n").split("\t")
                if len(cells) < 2 or not cells[0].strip():
                    continue
                lines_here += 1
                status = cells[1].strip()
                statuses[status] = statuses.get(status, 0) + 1
                if status == "unclear":
                    unclear_companies.add(company)
                if status == "found":
                    currency = cells[5].strip() if len(cells) > 5 else ""
                    currencies[currency] = currencies.get(currency, 0) + 1
                if version in ("v3a", "v3b") and effort == "high":
                    v3_items[(cells[0].strip(), status)] = v3_items.get((cells[0].strip(), status), 0) + 1
        key = version
        got.setdefault(f"answered {key} companies", 0)
        got.setdefault(f"answered {key} lines", 0)
        got[f"answered {key} companies"] += 1
        got[f"answered {key} lines"] += lines_here
    got["agent lines found"] = statuses.get("found", 0)
    got["agent lines not disclosed"] = statuses.get("not disclosed", 0)
    got["agent lines unclear"] = statuses.get("unclear", 0)
    got["found lines in USD"] = currencies.get("USD", 0)
    got["found lines with no or unclear currency"] = currencies.get("", 0) + currencies.get("unclear", 0)
    got["found lines in another currency"] = sum(n for c, n in currencies.items() if c not in ("", "unclear", "USD"))
    for code in ("CAD", "EUR", "RMB"):
        got[f"found lines in {code}"] = currencies.get(code, 0)
    got["v3 high: interest not disclosed"] = v3_items.get(("interest_or_investment_income", "not disclosed"), 0)
    got["v3 high: interest found"] = v3_items.get(("interest_or_investment_income", "found"), 0)
    got["v3 high: physical assets not disclosed"] = v3_items.get(("physical_assets", "not disclosed"), 0)
    got["v3 high: physical assets found"] = v3_items.get(("physical_assets", "found"), 0)

    got["accepted values by agreement"] = len(read_tsv(os.path.join(spot, "accepted values.tsv")))
    got["values settled by identity"] = len(read_tsv(os.path.join(spot, "settled by identity.tsv")))
    with open(os.path.join(spot, "accepted values.tsv"), "rb") as a, open(os.path.join(spot, "accepted values (second writing).tsv"), "rb") as b:
        got["accepted values second writing identical"] = int(a.read() == b.read())

    key_rows = read_tsv(os.path.join(variant, "Processed data/Ticker to company key/key.tsv"))
    in_key = {row["company_number"] for row in key_rows}
    profit_rows = read_tsv(os.path.join(variant, "Processed data/Company profit/profit by company and year.tsv"))
    profit_companies = {row["company_number"] for row in profit_rows}
    got["companies with profit years"] = len(profit_companies)
    got["profit company-years"] = len(profit_rows)
    got["companies in the ticker key"] = sum(1 for c in by_company if c in in_key)
    got["profit-year companies in the ticker key"] = len(profit_companies & in_key)
    got["text path companies in the ticker key"] = len(text_path & in_key)
    got["answered companies in the ticker key"] = len(answered & in_key)
    groups = {"all": set(by_company), "profit years": profit_companies, "text path": text_path, "answered": answered}
    for label, members in groups.items():
        got[f"last report 2010-2011: {label}"] = sum(1 for c in members if by_company[c]["last_quarter"][:4] in ("2010", "2011"))
        got[f"last report 2021 on: {label}"] = sum(1 for c in members if by_company[c]["last_quarter"][:4] >= "2021")
    per_year = {}
    for row in profit_rows:
        per_year.setdefault(row["fiscal_year_end"][:4], set()).add(row["company_number"])
    got["profit companies in fiscal year 2011"] = len(per_year["2011"])
    got["profit companies in fiscal year 2025"] = len(per_year["2025"])
    window = [len(per_year[str(y)]) for y in range(2010, 2026)]
    got["least profit companies in a fiscal year 2010-2025"] = min(window)
    got["most profit companies in a fiscal year 2010-2025"] = max(window)
    got["profit-year companies with an industry code"] = sum(1 for c in profit_companies if by_company[c]["industry_code"])
    got["profit-year companies in manufacturing"] = sum(1 for c in profit_companies if by_company[c]["industry_division"] == "manufacturing")
    got["profit-year companies in finance, insurance, real estate"] = sum(1 for c in profit_companies if by_company[c]["industry_division"] == "finance, insurance, real estate")
    for size in ("1-LAF", "4-NON", "5-SML"):
        got[f"profit-year companies with size {size}"] = sum(1 for c in profit_companies if by_company[c]["size_category"] == size)
    got["test side: profit years"] = sum(1 for c in profit_companies if side.get(c) == "test")
    got["test side: text path"] = sum(1 for c in text_path if side.get(c) == "test")
    got["test side: answered"] = sum(1 for c in answered if side.get(c) == "test")

    def country(c):
        return by_company[c]["country_of_business_address"] or features[c]["country_on_cover_page"]
    got["address US: all"] = sum(1 for c in by_company if country(c) == "US")
    got["address US: profit years"] = sum(1 for c in profit_companies if country(c) == "US")
    got["address elsewhere: all"] = sum(1 for c in by_company if country(c) not in ("", "US"))
    got["address elsewhere: profit years"] = sum(1 for c in profit_companies if country(c) not in ("", "US"))
    tier = {row["country"]: row["tier"] for row in read_tsv(os.path.join(here, "economic data on disk by country.tsv"))}
    for label, members in (("answered", answered), ("all", set(by_company)), ("text run", run)):
        counts = {}
        for c in members:
            t = tier.get(country(c), "no country") if country(c) else "no country"
            counts[t] = counts.get(t, 0) + 1
        for t in ("monthly", "quarterly", "yearly", "none"):
            got[f"tier {t}: {label}"] = counts.get(t, 0)
        got[f"no country: {label}"] = counts.get("no country", 0)
    got["Taiwan companies"] = sum(1 for c in by_company if country(c) == "TW")

    labels = {}
    for row in read_tsv(os.path.join(here, "agent launches from transcripts.tsv")):
        if row["kind"] != "launch":
            continue
        if row["task_file"].startswith("v0"):
            labels["v0"] = labels.get("v0", 0) + 1
        if row["task_file"].startswith("v1") and row["time"] < "2026-11-26T11":
            labels["third"] = labels.get("third", 0) + 1
        if row["description"].startswith("Reference read"):
            labels["reference"] = labels.get("reference", 0) + 1
    got["launches of method tests v0"] = labels.get("v0", 0)
    got["launches of the third test (10:02)"] = labels.get("third", 0)
    got["reference read launches"] = labels.get("reference", 0)

    oecd = set("AU AT BE CA CL CO CR CZ DK EE FI FR DE GR HU IS IE IL IT JP KR LV LT LU MX NL NZ NO PL PT SK SI ES SE CH TR GB".split())
    partners = set("BR CN IN ID ZA".split())
    places = set("KY BM VG JE GG IM BS MH PA CW AN MU SC BZ GI LI MC".split())
    got["memory group OECD other: answered"] = sum(1 for c in answered if country(c) in oecd)
    got["memory group key partners: answered"] = sum(1 for c in answered if country(c) in partners)
    got["memory group registration places: answered"] = sum(1 for c in answered if country(c) in places)

    # Prompt blocks, recomputed from the transcript table: launches of v1 to v3 for companies of the order file.
    line_of = {c: i for i, c in enumerate(order, 1)}
    blocks = {}
    for row in read_tsv(os.path.join(here, "agent launches from transcripts.tsv")):
        if row["kind"] == "launch" and row["task_file"][:2] in ("v1", "v2", "v3") and row["company"] in line_of:
            blocks.setdefault(row["template_id"], []).append((row["time"], line_of[row["company"]]))
    got["prompt versions of the run"] = len(blocks)
    got["launches of the run"] = sum(len(v) for v in blocks.values())
    got["block line ranges"] = [line_ranges([n for _, n in v]) for _, v in sorted(blocks.items(), key=lambda kv: min(kv[1]))]
    late = [t for v in blocks.values() for t, n in v if 239 <= n <= 246]
    hits_folder = os.path.join(spot, "search hits")
    second_writing = datetime.datetime.fromtimestamp(min(os.stat(os.path.join(hits_folder, f)).st_mtime for f in os.listdir(hits_folder))).strftime("%Y-%m-%dT%H:%M:%S")
    got["lines 239 to 246 launched before the second writing of the search hits"] = int(max(late) < second_writing)

    records = [os.path.join(root, f) for root, _, files in os.walk(os.path.join(variant, "Processed data")) for f in files if f.endswith("record.json")]
    current = {os.path.dirname(p) for p in records if "superseded" not in p}
    got["folders with a current record naming the code"] = len(current)
    with open(os.path.join(variant, "Processed data/Company profit/profit by company and year.tsv"), "rb") as a, \
            open(os.path.join(variant, "Processed data/Company profit, first run 20.00 (superseded)/profit by company and year.tsv"), "rb") as b:
        got["profit per-year tables of the two runs identical"] = int(a.read() == b.read())
    entries = {}
    for line in open(os.path.join(variant, "AI use and decision record.md"), encoding="utf-8"):
        if line.startswith("| 258 |") or line.startswith("| 293 |") or line.startswith("| 301 |"):
            entries[line[2:5]] = line
    got["entry 293 quotes 131 accepted and 130 the same"] = int("131" in entries["293"] and "130" in entries["293"])
    got["entry 301 quotes 117 accepted and 116 the same"] = int("117" in entries["301"] and "116" in entries["301"])
    got["entry 258 quotes 10 of 120 picks wrong"] = int("10 of 120" in entries["258"])

    # Sections 5 and 8: counts behind the strata of the sampling design, counted here from the source files (not from the helper's frame).
    training_answered = {c for c in answered if side.get(c) == "training"}
    got["design: answered on the training side"] = len(training_answered)
    got["design: answered with a symbol, training side"] = len(training_answered & in_key)
    got["design: answered with a symbol, test side"] = sum(1 for c in answered if c in in_key and side.get(c) == "test")
    accepted = {row["cik"] for row in read_tsv(os.path.join(spot, "accepted values.tsv"))} | {row["cik"] for row in read_tsv(os.path.join(spot, "settled by identity.tsv"))}
    accepted_only = accepted - answered
    training_accepted_only = {c for c in accepted_only if side.get(c) == "training"}
    got["design: companies with program-accepted values only"] = len(accepted_only)
    got["design: program-accepted only, training side"] = len(training_accepted_only)
    got["design: program-accepted only with a symbol, training side"] = len(training_accepted_only & in_key)
    got["design: program-accepted only with a symbol, test side"] = sum(1 for c in accepted_only if c in in_key and side.get(c) == "test")
    scope = training_answered | training_accepted_only
    got["design: training-side companies in the scope of the text reads"] = len(scope)
    got["design: of them with a symbol"] = len(scope & in_key)
    got["design: of them without a symbol"] = len(scope - in_key)
    interim = [c for line, c in enumerate(order, 1) if 239 <= line <= 246 and c in answered]
    got["design: companies of lines 239 to 246"] = len(interim)
    got["design: companies of lines 239 to 246, training side"] = sum(1 for c in interim if side.get(c) == "training")
    got["design: tagged values on the training side"] = sum(1 for row in profit_rows if side.get(row["company_number"]) == "training")
    got["design: tagged values on the training side of companies with a symbol"] = sum(1 for row in profit_rows if side.get(row["company_number"]) == "training" and row["company_number"] in in_key)
    got["design: distinct company numbers in the ticker key"] = len(in_key)
    got["design: rows of the ticker key"] = len(key_rows)
    methods = {}
    for row in profit_rows:
        number = row["method"].split(" ")[0]
        methods[number] = methods.get(number, 0) + 1
    got["design: profit values of method 4"] = methods.get("4", 0)
    got["design: profit values of methods 6 to 9"] = sum(methods.get(number, 0) for number in ("6", "7", "8", "9"))
    got["design: profit values of method 5"] = methods.get("5", 0)
    got["design: profit values with a fiscal year end before 2010"] = sum(1 for row in profit_rows if row["fiscal_year_end"][:4] < "2010")
    got["design: profit values with a fiscal year end after 2025"] = sum(1 for row in profit_rows if row["fiscal_year_end"][:4] > "2025")
    texts = read_tsv(os.path.join(variant, TEXTS_WRITTEN))
    got["design: texts of the run with a length on file"] = len(texts)
    got["design: texts of the run above 9,000 rows"] = sum(1 for row in texts if int(row["rows"]) > 9000)
    got["design: companies with an unclear line"] = len(unclear_companies)
    got["design: companies whose answer file was written again"] = sum(1 for c in answered if features[c]["moved_aside_for_form"] not in ("", "0"))
    unanswered = [c for c in order if c not in answered]
    got["lines of the order without an answer"] = len(unanswered)
    got["lines of the order without an answer whose company has a symbol"] = sum(1 for c in unanswered if c in in_key)
    record_text = open(os.path.join(variant, "AI use and decision record.md"), encoding="utf-8").read()
    got["entry 301 quotes 207 items with 4 and 3 that differ"] = int("Of the 207 items sent to a spot check: 152 same, 48 both none, 4 no value, 3 value where the reference has none" in record_text)
    with open(os.path.join(here, "allocation_and_draw.py"), "rb") as handle:
        got["program allocation_and_draw.py, SHA-256 (first 16 of 64)"] = hashlib.sha256(handle.read()).hexdigest()[:16]
    got["interval for 2 of 248 (percent)"] = exact_interval_text(2, 248)
    got["interval for 7 of 207 (percent)"] = exact_interval_text(7, 207)
    got["interval for 10 of 120 (percent)"] = exact_interval_text(10, 120)
    files_before = sorted(os.listdir(here))
    for label, arguments, figures in DESIGN_RUNS:
        tables = tables_of_design_run(here, arguments + ["--texts-written", os.path.join(variant, TEXTS_WRITTEN)])
        got[f"design run [{label}]: stated as a dry run, exit code 0"] = "yes" if tables["dry run stated"] and tables["exit code"] == 0 else "no"
        for field in figures:
            got[f"design run [{label}]: {field}"] = figure_of_design_run(tables, field)
    got["design runs wrote no file in this folder"] = int(sorted(os.listdir(here)) == files_before)
    return got


def line_ranges(numbers):
    """Return sorted integers as a compact text of ranges, for example '2, 20, 31-34'."""
    numbers = sorted(set(numbers))
    parts, start, previous = [], None, None
    for n in numbers:
        if start is None:
            start = previous = n
        elif n == previous + 1:
            previous = n
        else:
            parts.append(f"{start}-{previous}" if start != previous else f"{start}")
            start = previous = n
    if start is not None:
        parts.append(f"{start}-{previous}" if start != previous else f"{start}")
    return ", ".join(parts)


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--variant", required=True)
    parser.add_argument("--here", default=os.path.dirname(os.path.abspath(__file__)))
    parser.add_argument("--plant-error", default="", help="name of an expected number to change by 1")
    arguments = parser.parse_args(argv)
    expected = dict(EXPECTED)
    expected_text = dict(EXPECTED_TEXT)
    if arguments.plant_error:
        if arguments.plant_error in expected:
            expected[arguments.plant_error] += 1
        elif arguments.plant_error in expected_text:
            expected_text[arguments.plant_error] += "*"
        else:
            sys.exit(f"unknown name: {arguments.plant_error}")
    got = compute(arguments.variant, arguments.here)
    failures = 0
    expected.update(expected_text)
    for name, value in expected.items():
        computed = got.get(name)
        ok = computed == value
        failures += 0 if ok else 1
        print(f"{name} | {value} | {computed} | {'pass' if ok else 'FAIL'}")
    blocks_ok = got.get("block line ranges") == EXPECTED_BLOCKS
    failures += 0 if blocks_ok else 1
    print(f"line ranges of the 15 prompt blocks | as in the report | {'same' if blocks_ok else got.get('block line ranges')} | {'pass' if blocks_ok else 'FAIL'}")
    print(f"checks | {len(expected) + 1} | failures | {failures}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
