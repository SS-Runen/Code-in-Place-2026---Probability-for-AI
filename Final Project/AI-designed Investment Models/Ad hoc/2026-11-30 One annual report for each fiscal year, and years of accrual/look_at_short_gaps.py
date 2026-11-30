"""What the filings say where two fiscal year ends of one covered company lie less than 350 days apart. Prints labels and data only."""
import csv, datetime as dt, json, sys, zipfile, hashlib
from collections import defaultdict, Counter
from pathlib import Path
PROJECT = Path.cwd()
covered = {row["company_number"] for row in csv.DictReader(open(PROJECT / "Processed data/Collection coverage/companies.tsv", encoding="utf-8", newline=""), delimiter="\t") if row["covered"] == "yes"}
rows_of = defaultdict(list)
for row in csv.DictReader(open(PROJECT / "Processed data/Company profit/profit by company and year.tsv", encoding="utf-8", newline=""), delimiter="\t"):
    if row["company_number"] in covered:
        rows_of[row["company_number"]].append(row)
cases = {"short": [], "mid": []}
for company, rows in rows_of.items():
    rows.sort(key=lambda r: r["fiscal_year_end"])
    for a, b in zip(rows, rows[1:]):
        gap = (dt.date.fromisoformat(b["fiscal_year_end"]) - dt.date.fromisoformat(a["fiscal_year_end"])).days
        if gap <= 10: cases["short"].append((company, a, b, gap))
        elif gap < 350: cases["mid"].append((company, a, b, gap))
print("cases | 1 to 10 days", len(cases["short"]), "| 11 to 349 days", len(cases["mid"]))
TAGS = {"1": ("us-gaap", "NetIncomeLoss"), "2": ("us-gaap", "ProfitLoss"), "3": ("ifrs-full", "ProfitLossAttributableToOwnersOfParent"), "4": ("us-gaap", "NetIncomeLossAvailableToCommonStockholdersBasic"), "5": ("us-gaap", "NetIncreaseDecreaseInNetAssetsResultingFromOperations")}
archive = zipfile.ZipFile(PROJECT / "Data downloads/SEC company facts/companyfacts.zip")
ANNUAL = ("10-K", "10-K/A", "10-KT", "10-K405", "20-F", "20-F/A", "40-F", "40-F/A", "10-KT/A")
for kind in ("short", "mid"):
    chosen = sorted(cases[kind], key=lambda c: hashlib.sha256(f"look|{c[0]}|{c[1]['fiscal_year_end']}".encode()).hexdigest())[:int(sys.argv[1])]
    for company, a, b, gap in chosen:
        facts = json.loads(archive.read(f"CIK{int(company):010d}.json")).get("facts", {})
        print(f"\ncase {kind} | company {company} | ends {a['fiscal_year_end']} ({a['method'][:1]}, {a['form']}, filed {a['date_filed']}) and {b['fiscal_year_end']} ({b['method'][:1]}, {b['form']}, filed {b['date_filed']}) | gap {gap} | profits {a['profit']} {b['profit']}")
        for method in sorted({a["method"][:1], b["method"][:1]}):
            if method not in TAGS: continue
            taxonomy, tag = TAGS[method]
            for unit, facts_rows in facts.get(taxonomy, {}).get(tag, {}).get("units", {}).items():
                for f in facts_rows:
                    if f.get("form") in ANNUAL and "start" in f and f["end"] in (a["fiscal_year_end"], b["fiscal_year_end"]):
                        days = (dt.date.fromisoformat(f["end"]) - dt.date.fromisoformat(f["start"])).days
                        if 300 <= days <= 400:
                            print(f"   {tag[:22]} {unit} | {f['start']} to {f['end']} ({days} d) | val {f['val']} | {f['form']} filed {f.get('filed')} | fy {f.get('fy')} fp {f.get('fp')} | accn {f.get('accn')}")
