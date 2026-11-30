#!/usr/bin/env python3
"""Recomputes the numbers marked [V..] in `Collection coverage.md`. Written by the AI (Claude Fable 5.2) on 2026-11-27; written anew the same day for the rule of the decision record's entry 394.

The covered companies are counted here anew, without loading `General tools/collection_coverage.py`: from the table of companies with their home economy and data path, the tier of each economy (read from the table economies.tsv,
whose tier rule has its own tests), the files of the report-text run (fixed order of requests, answer files, accepted values), the symbol key and the table of the pairs of fiscal years of tier C.
The set counted here is then compared with the column covered of `Processed data/Collection coverage/companies.tsv`, company by company, and the three lists of covered economies in the document are compared with the counts.
`--plant-error V03` makes the counted value of that id wrong, to show that the check can fail. Output: one labelled line per id. Exit code 1 if a check fails.
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
PLANT = sys.argv[sys.argv.index("--plant-error") + 1] if "--plant-error" in sys.argv else ""
AFTERNOON = PROJECT / "Ad hoc" / "2026-11-27 Philippines, missing economy data, progress and cost"
RUN = PROJECT / "Ad hoc" / "2026-11-26 Search methods" / "run on the remaining reports"
NOT_OPERATING = ("shell company formed to buy a business", "commodity pool or trust holding one asset")
DISPLAY = {"Hong Kong SAR, China": "Hong Kong", "Korea, Rep.": "South Korea", "Turkiye": "Türkiye", "euro area, member not known": "the euro area as a whole", "Russian Federation": "the Russian Federation"}


def table(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


document = (PROJECT / "Collection coverage.md").read_text(encoding="utf-8")
stated = {identifier: float(number.replace(",", "")) for number, identifier in re.findall(r"([\d,]+(?:\.\d+)?) \[(V\d+)\]", document)}
economy_rows = table(PROJECT / "Processed data" / "Collection coverage" / "economies.tsv")
tier_of = {("" if row["home_economy"] == "(none)" else row["home_economy"]): row["tier"] for row in economy_rows}
name_of = {row["home_economy"]: row["name"] for row in economy_rows}
order = [line.strip() for line in (RUN / "spot checks" / "order of the spot checks.txt").read_text(encoding="utf-8").split("\n") if line.strip()]
answers = {path.stem: path for path in (RUN / "spot checks" / "answers").glob("*.tsv")}
net_income = {row["cik"] for row in table(RUN / "spot checks" / "accepted values.tsv") if row["item"] == "net_income"}
net_income |= {number for number, path in answers.items() if any(row["item"] == "net_income" and row["status"].strip() == "found" for row in table(path))}
with_symbol = {row["company_number"] for row in table(PROJECT / "Processed data" / "Ticker to company key" / "key.tsv")}
reports = {row["cik"]: row for row in table(RUN / "reports to run.tsv")}

companies = []
for row in table(AFTERNOON / "companies - home economy and completeness.tsv"):
    number, path, tier = row["company_number"], row["data_path"], tier_of[row["home_economy"]]
    text = path == "report text"
    read = text and number in answers
    no_request = text and number not in answers and number not in order
    waiting = text and number not in answers and number in order
    in_table = path == "tagged facts, profit by fiscal year"
    profit = in_table or ((read or no_request) and number in net_income)
    processed = in_table or read or no_request or path in ("tagged facts, no profit by fiscal year", "statement files only")
    companies.append({"number": number, "economy": row["home_economy"], "tier": tier, "side": row["side"], "in_tiers": tier in "ABC", "in_table": in_table, "read": read, "no_request": no_request, "waiting": waiting,
                      "processed": processed, "profit": profit, "covered": tier in "ABC" and processed and profit,
                      "core": in_table and int(row["years_with_profit_and_price"] or 0) >= 5 and row["finer_kind"] not in NOT_OPERATING and row["kind"] not in NOT_OPERATING})
covered = [company for company in companies if company["covered"]]
in_tiers = [company for company in companies if company["in_tiers"]]
left_out_in_tiers = [company for company in in_tiers if not company["covered"]]
per_economy = Counter(company["economy"] for company in covered)
pairs = {row["group"]: row for row in table(AFTERNOON / "tier C - direction of profit in own currency and in dollars.tsv")}
open_lines = [number for number in order if number not in answers]
covered_numbers = {company["number"] for company in covered}
lower = [company for company in companies if company["tier"] in "DE"]

counted = {
    "V01": len(covered), "V02": len(per_economy), "V03": len(companies) - len(covered), "V04": len(in_tiers), "V05": len(companies) - len(in_tiers),
    "V06": len(lower), "V07": len({company["economy"] for company in lower}), "V08": sum(1 for company in companies if company["tier"] == "U"),
    "V09": len(left_out_in_tiers), "V10": sum(1 for company in left_out_in_tiers if company["waiting"]), "V11": sum(1 for company in left_out_in_tiers if company["processed"] and not company["profit"]),
    "V12": sum(1 for code in per_economy if tier_of[code] == "A"), "V13": sum(1 for company in covered if company["tier"] == "A"), "V14": sum(1 for company in covered if company["tier"] == "B"),
    "V15": sum(1 for company in covered if company["tier"] == "C"), "V16": sum(1 for company in covered if company["in_table"]), "V17": sum(1 for company in covered if company["read"]),
    "V18": sum(1 for company in covered if company["no_request"]), "V19": sum(1 for company in covered if company["read"] or company["no_request"]),
    "V20": sum(1 for company in covered if company["number"] in with_symbol), "V21": len(open_lines), "V22": sum(1 for number in open_lines if number in covered_numbers),
    "V23": sum(1 for company in covered if company["side"] == "training"), "V24": sum(1 for company in covered if company["side"] == "test"),
    "V25": int(pairs["all"]["companies"]), "V26": int(pairs["all"]["direction_differs_at_yearly_rates"]), "V27": int(pairs["all"]["pairs_of_fiscal_years"]),
    "V28": sum(1 for company in covered if company["core"]),
    "V29": sum(1 for company in left_out_in_tiers if company["waiting"] and reports[company["number"]]["date_filed"][:4] in ("2010", "2011")),
}
failed = 0
for identifier in sorted(set(stated) | set(counted)):
    value = counted.get(identifier)
    if identifier == PLANT and value is not None:
        value += 1
    ok = identifier in stated and value is not None and stated[identifier] == value
    failed += not ok
    print(f"{identifier} | in the document {stated.get(identifier, 'MISSING')} | counted {value if value is not None else 'NO RULE'} | {'pass' if ok else 'FAIL'}")

in_the_table = {row["company_number"] for row in table(PROJECT / "Processed data" / "Collection coverage" / "companies.tsv") if row["covered"] == "yes"}
same = in_the_table == covered_numbers
failed += not same
print(f"table | covered in the table {len(in_the_table)} | counted here {len(covered_numbers)} | only in the table {len(in_the_table - covered_numbers)} | only counted here {len(covered_numbers - in_the_table)} | {'pass' if same else 'FAIL'}")
order_of_rows = [row["home_economy"] for row in economy_rows]
for tier in "ABC":
    members = [code for code in order_of_rows if code in per_economy and tier_of[code] == tier]
    expected = f"- Tier {tier}: " + "; ".join(f"{DISPLAY.get(name_of[code], name_of[code])} ({per_economy[code]:,})" for code in members) + "."
    ok = expected in document.split("\n")
    failed += not ok
    print(f"list of tier {tier} | economies {len(members)} | covered companies {sum(per_economy[code] for code in members)} | the line of the document equals the counts | {'pass' if ok else 'FAIL'}")
print(f"checks | {len(set(stated) | set(counted)) + 4} | failed | {failed}")
sys.exit(1 if failed else 0)
