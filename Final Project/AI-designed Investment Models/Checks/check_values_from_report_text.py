#!/usr/bin/env python3
"""Numeric checks of `Values from report text.md`. Written by the AI (Claude Fable 5.2) on 2026-11-26.

Recomputes the document's numbers from the tables in `Processed data/Values from report text/` and from the AI's judgements of the fresh sample. Prints labels and data only: id | what | value | compared with | pass or FAIL. With `--plant-error` one expected value is made wrong, to show that the checks can fail. Bounds: the table of picks has under 20,000 rows; it is read once.
"""
import collections
import csv
import hashlib
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
FOLDER = PROJECT / "Processed data" / "Values from report text"
JUDGEMENTS = PROJECT / "Ad hoc" / "2026-11-26 Sample of values from text" / "judgements of the fresh sample of 15.tsv"
SEED = "fresh sample of the second run 2026-11-26"
NEAR = "near the balance sheet that balances"
CORE = ["total_assets", "equity", "net_income", "cash_from_operations"]


def table(path, quoting=csv.QUOTE_MINIMAL):
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t", quoting=quoting))


rows = table(FOLDER / "chosen values.tsv", csv.QUOTE_NONE)
asked = [row["cik"] for row in table(FOLDER / "companies and reports to read.tsv")]
read = table(FOLDER / "reports read.tsv")
tuning = {row["cik"] for row in table(FOLDER / "companies of the sample of 10.tsv")}
wrong = {(row["cik"], row["item"]) for row in table(JUDGEMENTS)}
have = collections.defaultdict(dict)
for row in rows:
    have[row["cik"]][row["item"]] = row
by_item = collections.Counter(row["item"] for row in rows)
near = collections.Counter(row["item"] for row in rows if row["how_chosen"] == NEAR)
sample = sorted((cik for cik in have if cik not in tuning), key=lambda cik: hashlib.sha256(f"{SEED}|{cik}".encode()).hexdigest())[:15]
sample_by_how = collections.Counter(row["how_chosen"] for row in rows if row["cik"] in sample)
wrong_by_how = collections.Counter(row["how_chosen"] for row in rows if (row["cik"], row["item"]) in wrong)
EXPECTED_PICKS = {"total_assets": (1897, 1520), "total_liabilities_and_equity": (1561, 1520), "equity": (1790, 1358), "physical_assets": (1467, 953), "revenue": (1752, 1028), "interest_or_investment_income": (1033, 601), "net_income": (1996, 1282), "cash_from_operations": (1861, 1190), "capital_expenditure": (1331, 853), "shares": (1673, 0)}
CASES = [
    ("T01", "companies asked for", len(asked), 2013),
    ("T02", "reports with the outcome read", sum(row["outcome"] == "read" for row in read), 2013),
    ("T03", "companies with at least one pick", len(have), 2011),
    ("T04", "picks", len(rows), 16361),
]
for number, (item, (total, near_count)) in enumerate(EXPECTED_PICKS.items(), start=5):
    CASES.append((f"T{number:02d}", f"picks and picks near a balance sheet that balances | {item}", (by_item[item], near[item]), (total, near_count)))
CASES += [
    ("T15", "companies with all four core items picked", sum(all(item in have[cik] for item in CORE) for cik in asked), 1652),
    ("T16", "companies with all four core items near a balance sheet that balances", sum(all(have[cik].get(item, {}).get("how_chosen") == NEAR for item in CORE) for cik in asked), 1068),
    ("T17", "of those, the scales of the picked rows agree", sum(all(have[cik].get(item, {}).get("how_chosen") == NEAR for item in CORE) and have[cik]["total_assets"]["scales_of_the_statement_rows_agree"] == "yes" for cik in asked), 979),
    ("T18", "picks of statement items with no scale stated", sum(row["scale"] == "not stated" for row in rows), 9211),
    ("T19", "companies with a note on the currency on a pick", sum(any(row["currency_note"] for row in have[cik].values()) for cik in asked), 303),
    ("T20", "total assets picked for a year of 2009 or 2010", sum(have[cik].get("total_assets", {}).get("year_of_the_column") in ("2009", "2010") for cik in asked), 1270),
    ("T21", "fresh sample: companies, none of them in the tuning sample", (len(sample), len(set(sample) & tuning)), (15, 0)),
    ("T22", "fresh sample: picks", sum(sample_by_how.values()), 120),
    ("T23", "fresh sample: picks judged wrong, all inside the sample", (len(wrong), all(cik in sample for cik, _ in wrong)), (10, True)),
    ("T24", "fresh sample: companies with a pick judged wrong", len({cik for cik, _ in wrong}), 7),
    ("T25", "fresh sample: picks and wrong ones | near the balance sheet that balances", (sample_by_how[NEAR], wrong_by_how[NEAR]), (77, 0)),
    ("T26", "fresh sample: picks and wrong ones | first row under the fitting heading", (sample_by_how["first row under the fitting heading"], wrong_by_how["first row under the fitting heading"]), (10, 2)),
    ("T27", "fresh sample: picks and wrong ones | first row anywhere", (sample_by_how["first row anywhere"], wrong_by_how["first row anywhere"]), (20, 6)),
    ("T28", "fresh sample: picks and wrong ones | cover of the report", (sample_by_how["cover of the report"], wrong_by_how["cover of the report"]), (13, 2)),
]
failed = 0
for index, (identifier, what, got, expected) in enumerate(CASES):
    if "--plant-error" in sys.argv and index == 2:
        expected = 2013
    ok = got == expected
    failed += not ok
    print(f"{identifier} | {what} | {got!r} | {expected!r} | {'pass' if ok else 'FAIL'}")
print(f"checks | {len(CASES)} | failed | {failed}")
sys.exit(1 if failed else 0)
