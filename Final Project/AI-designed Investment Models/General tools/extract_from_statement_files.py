#!/usr/bin/env python3
"""Take the essential items out of one of the SEC's quarterly statement files, by the label of the statement line and not
by the tag alone. Written by the AI (Claude Fable 5.2) on 2026-11-25 on the student's order of 23:31 (decision record,
entry 246).

Why by label: a company chooses the tag for each line and may make its own. The file's member pre.txt says, for every filing,
which tag stands on which line of which statement and under which label ("Total assets", "Net sales"). A line is put into a
class by its label; the values of that tag in that filing are then taken from the member num.txt. This also catches tags
that companies made themselves, figures of co-registrants (subsidiaries in a combined report; column coreg, whose rows carry
the mark "LegalEntity=<name>;" in column segments and are taken with exactly that mark) and share counts
by class of shares (column segments), none of which are in the SEC's file of tagged facts.

Classes and their label patterns are in CLASSES below (regular expressions on the label in lower case; the AI's choice,
tried on the quarter on disk before the run over all quarters). A share count is taken by tag name and unit, with or
without a class mark.

Commands:
  extract --zip <file> --quarter <name>     read one statement file as a stream and write, into
                                            Processed data/Statement files/:
       "filings <quarter>.tsv"                one row per filing (company number, name, industry code, form, period, further registrants)
       "labelled items <quarter>.tsv.gz"      one row per value of a classified line
       "first lines of income statements <quarter>.tsv"   per filing: tag and label of the first line of its income statement
       "tags by class <quarter>.tsv"          how often each tag stands under each class (to judge the patterns)
     It refuses to replace any of them.
  run-all --contact-file <file> [--first 2010q1] [--last 2026q2] [--delete-after-reading]
                                            for each quarter without output: fetch through the download gate, extract,
                                            delete the file again through the gate; can be started again after a stop
Memory: the classified lines of one quarter are held (tens of thousands of keys, capped at MAX_KEYS); num.txt is read line
by line. Pure functions: classify, is_custom.
Run: python -I -B "General tools/extract_from_statement_files.py" extract --zip <file> --quarter 2026q3
"""
from __future__ import annotations

import argparse
import collections
import csv
import gzip
import io
import re
import sys
import zipfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
TARGET = PROJECT / "Processed data" / "Statement files"
MAX_KEYS = 3_000_000
OWNERS = r"(?:stockholders|shareholders|shareowners|share owners|members|partners|owners|unitholders|unit holders|shareholder|stockholder|member|common stockholders|common shareholders)"
CLASSES: dict[str, tuple[str, re.Pattern]] = {
    "total_assets": ("BS", re.compile(r"^total assets$|^assets, total$")),
    "total_liabilities_and_equity": ("BS", re.compile(r"^total liabilities[,]? (?:and|&) .*(?:equity|deficit|capital|net assets|deficiency|corpus)")),
    "total_liabilities": ("BS", re.compile(r"^total liabilities$")),
    "equity": ("BS", re.compile(r"^total " + OWNERS + r"\W{0,3}s?\W{0,2} ?(?:equity|deficit|capital|deficiency|investment|\(deficit\)|\(deficiency\))(?!.*liabilit)|^" + OWNERS + r"\W{0,3}s?\W{0,2} ?equity(?: \(deficit\))?$|^total \(?(?:equity|deficit|capital|net assets)\)?(?: \(?(?:equity|deficit)\)?)?(?!.*liabilit)\b|^net assets\b|^trust corpus\b|^total trust corpus\b")),
    "physical_assets": ("BS", re.compile(r"^(?:total )?(?:net )?(?:property|premises|plant)\b.*(?:equipment|net|plant)|^(?:total )?(?:net )?(?:property and equipment|fixed assets|real estate)\b|^(?:oil and gas|mineral) propert")),
    "revenue": ("IS", re.compile(r"^(?:total )?(?:net )?(?:operating )?(?:revenues?|sales)(?:[,]? net| \(note.*\))?$|^total (?:net )?(?:operating )?revenues?\b|^net (?:sales|revenues?)\b|^revenues?\b(?!.*(?:cost|expense))|^sales\b(?!.*(?:cost|expense|marketing|general|administrative|commission))|^turnover$")),
    "interest_or_investment_income": ("IS", re.compile(r"^(?:total )?(?:interest|investment|dividend)(?: and (?:dividend|fee|other))? income\b|^total interest and dividend income|^net investment income\b|^interest and fees on loans")),
    "net_income": ("IS", re.compile(r"^(?:consolidated )?net \(?(?:income|loss|earnings|profit)\)?(?: ?/? ?\(?(?:loss|income|earnings)\)?)?(?: attributable to (?!non|redeemable).*| available to .*| applicable to .*| for the (?:year|period).*| and (?:total )?comprehensive \(?(?:income|loss)\)?.*)?$|^(?:profit|loss|\(loss\)|income)(?: ?/? ?\(?(?:profit|loss)\)?)? for the (?:year|period)\b|^net (?:increase|decrease) ?(?:\(decrease\))? in net assets (?:resulting )?from operations\b")),
    "cash_from_operations": ("CF", re.compile(r"^(?!.*(?:investing|financing))(?:(?:total )?(?:net )?cash (?:flows? )?.*operating activities|(?:total )?(?:net )?cash (?:flows? )?(?:provided|used|generated|from|\(used).*operat|net operating activities$|total operating activities$)")),
    "capital_expenditure": ("CF", re.compile(r"^(?!.*proceeds)(?:(?:purchases?|acquisitions?|additions?|payments?|expenditures?|investments?|cash paid)\b.{0,60}(?:property|equipment|plant|fixed assets|premises|capital assets|oil and gas|mineral|real estate|buildings?|vessels?|aircraft|vehicles?|construction|leasehold|furniture)|capital expenditures?\b)")),
}
# A line whose label is not recognised still counts when it stands in the right statement under one of these standard tags.
TAG_FALLBACK: dict[str, tuple[str, re.Pattern]] = {
    "total_assets": ("BS", re.compile(r"^Assets$")),
    "total_liabilities_and_equity": ("BS", re.compile(r"^(LiabilitiesAndStockholdersEquity|EquityAndLiabilities)$")),
    "total_liabilities": ("BS", re.compile(r"^Liabilities$")),
    "equity": ("BS", re.compile(r"^(StockholdersEquity|StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest|PartnersCapital|MembersEquity|Equity|EquityAttributableToOwnersOfParent|AssetsNet)$")),
    "revenue": ("IS", re.compile(r"^(Revenues|Revenue|RevenueFromContractWithCustomerExcludingAssessedTax|RevenueFromContractWithCustomerIncludingAssessedTax|SalesRevenueNet|RevenueFromContractsWithCustomers|RevenuesNetOfInterestExpense)$")),
    "net_income": ("IS", re.compile(r"^(NetIncomeLoss|ProfitLoss|ProfitLossAttributableToOwnersOfParent|NetIncomeLossAvailableToCommonStockholdersBasic)$")),
    "cash_from_operations": ("CF", re.compile(r"^(NetCashProvidedByUsedInOperatingActivities|NetCashProvidedByUsedInOperatingActivitiesContinuingOperations|CashFlowsFromUsedInOperatingActivities)$")),
    "capital_expenditure": ("CF", re.compile(r"^(PaymentsToAcquirePropertyPlantAndEquipment|PaymentsToAcquireProductiveAssets|PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities)$")),
}
NOT_THE_ITEM = re.compile(r"(EarningsPerShare|PerShare|PerUnit|(?<!IncludingPortion)AttributableTo(Redeemable)?NoncontrollingInterest$|MinorityInterest$|FairValueDisclosure|IncurredButNotYetPaid|Investing|Financing|DiscontinuedOperations?$)")
SHARES = re.compile(r"(SharesOutstanding|SharesIssued$|UnitsOutstanding|UnitsIssued$)")
STANDARD = re.compile(r"^(us-gaap|ifrs|ifrs-full|dei|srt|invest|country|currency|exch|naics|sic|stpr|rr|cyd|ecd|vip|oef|ffd|sbs)(/|$)")


def classify(statement: str, label: str, tag: str = "") -> list[str]:
    """Pure: the classes of one statement line, from the statement it stands in, its label and, failing the label, its tag.
    A tag that names a per-share figure, a part for other owners, a fair-value table or another section of the cash-flow
    statement is never the item."""
    if tag and NOT_THE_ITEM.search(tag):
        return []
    low = re.sub(r"\s+", " ", label.lower().replace("’", "'")).strip(" :")
    by_label = [name for name, (wanted, pattern) in CLASSES.items() if statement == wanted and pattern.search(low)]
    if by_label or not tag:
        return by_label
    return [name for name, (wanted, pattern) in TAG_FALLBACK.items() if statement == wanted and pattern.match(tag)]


def is_custom(version: str) -> bool:
    """Pure: True when the tag was made by the company (its version is the filing's own number)."""
    return not STANDARD.match(version)


def command_extract(arguments: argparse.Namespace) -> int:
    quarter = arguments.quarter
    outputs = {name: TARGET / name.format(q=quarter) for name in ("filings {q}.tsv", "labelled items {q}.tsv.gz", "first lines of income statements {q}.tsv", "tags by class {q}.tsv")}
    for path in outputs.values():
        if path.exists():
            print(f"refused | the file exists; this command replaces nothing | {path.relative_to(PROJECT)}")
            return 2
    TARGET.mkdir(parents=True, exist_ok=True)
    archive = zipfile.ZipFile(arguments.zip)
    company_of: dict[str, str] = {}
    with archive.open("sub.txt") as raw, open(outputs["filings {q}.tsv"], "w", newline="", encoding="utf-8") as out:
        reader = csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8", errors="replace"), delimiter="\t", quoting=csv.QUOTE_NONE)
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(["adsh", "cik", "name", "sic", "form", "period", "fy", "fp", "filed", "nciks", "aciks"])
        for row in reader:
            company_of[row["adsh"]] = row["cik"]
            writer.writerow([row["adsh"], row["cik"], row["name"], row["sic"], row["form"], row["period"], row["fy"], row["fp"], row["filed"], row.get("nciks", ""), row.get("aciks", "")])
    keys: dict[tuple[str, str, str], tuple[str, str]] = {}
    tag_counts: collections.Counter = collections.Counter()
    first_line: dict[str, tuple[int, int, str, str, str]] = {}
    with archive.open("pre.txt") as raw:
        for row in csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8", errors="replace"), delimiter="\t", quoting=csv.QUOTE_NONE):
            statement, tag, label = row["stmt"], row["tag"], row.get("plabel") or ""
            if statement == "IS" and row.get("inpth") == "0" and not tag.endswith("Abstract"):
                position = (int(row["report"] or 0), int(row["line"] or 0))
                if row["adsh"] not in first_line or position < first_line[row["adsh"]][:2]:
                    first_line[row["adsh"]] = (*position, tag, row["version"], label)
            if statement not in ("BS", "IS", "CF") or row.get("inpth") == "1":
                continue
            for name in classify(statement, label, tag):
                key = (row["adsh"], tag, row["version"])
                if key not in keys and len(keys) < MAX_KEYS:
                    keys[key] = (name, label)
                    tag_counts[(name, tag if not is_custom(row["version"]) else "(a tag the company made)")] += 1
    with open(outputs["first lines of income statements {q}.tsv"], "w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(["adsh", "cik", "tag", "made_by_the_company", "label", "classes_of_the_label"])
        for adsh, (_, _, tag, version, label) in first_line.items():
            writer.writerow([adsh, company_of.get(adsh, ""), tag, int(is_custom(version)), label, "; ".join(classify("IS", label))])
    with open(outputs["tags by class {q}.tsv"], "w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(["class", "tag", "filings"])
        for (name, tag), count in sorted(tag_counts.items(), key=lambda item: (item[0][0], -item[1])):
            writer.writerow([name, tag, count])
    written = 0
    with archive.open("num.txt") as raw, gzip.open(outputs["labelled items {q}.tsv.gz"], "wt", newline="", encoding="utf-8") as out:
        text = io.TextIOWrapper(raw, encoding="utf-8", errors="replace")
        head = text.readline().rstrip("\n").split("\t")
        at = {name: index for index, name in enumerate(head)}
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(["adsh", "cik", "coreg", "class", "tag", "made_by_the_company", "label", "ddate", "qtrs", "uom", "segments", "value"])
        for line in text:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < len(head):
                continue
            adsh, tag, version, segments = parts[at["adsh"]], parts[at["tag"]], parts[at["version"]], parts[at["segments"]]
            found = keys.get((adsh, tag, version))
            coreg = parts[at["coreg"]]
            unit = parts[at["uom"]]
            if found is not None and (not segments or (coreg and segments == f"LegalEntity={coreg};")) and unit != "shares" and "/" not in unit:
                name, label = found
            elif parts[at["uom"]] == "shares" and SHARES.search(tag):
                name, label = "shares", ""
            else:
                continue
            writer.writerow([adsh, company_of.get(adsh, ""), parts[at["coreg"]], name, tag, int(is_custom(version)), label, parts[at["ddate"]], parts[at["qtrs"]], parts[at["uom"]], segments, parts[at["value"]]])
            written += 1
    print(f"quarter | {quarter} | filings | {len(company_of)} | classified lines | {len(keys)} | value rows written | {written}")
    return 0


def quarters(first: str, last: str) -> list[str]:
    """Pure: the names of the quarters from first to last, for example 2010q1 ... 2026q2."""
    year, quarter = int(first[:4]), int(first[5])
    names = []
    while (year, quarter) <= (int(last[:4]), int(last[5])):
        names.append(f"{year}q{quarter}")
        year, quarter = (year, quarter + 1) if quarter < 4 else (year + 1, 1)
    return names


def command_run_all(arguments: argparse.Namespace) -> int:
    """For each quarter without output: fetch the statement file through the download gate, extract, delete the file again
    through the gate. One file is on disk at a time. A quarter whose four output files exist is skipped, so the command can
    be started again after a stop. Deleting needs the flag --delete-after-reading, given by the person running the command."""
    import subprocess
    import time
    gate = PROJECT / "General tools" / "download_gate.py"
    contact = Path(arguments.contact_file).read_text(encoding="utf-8").strip().split(" ", 1)[1]
    source = "SEC financial statement data sets"
    done = failed = 0
    for quarter in quarters(arguments.first, arguments.last):
        if (TARGET / f"labelled items {quarter}.tsv.gz").exists() and (TARGET / f"tags by class {quarter}.tsv").exists():
            continue
        started = time.monotonic()
        local = PROJECT / "Data downloads" / source / f"{quarter}.zip"
        fetched_here = False
        if not local.is_file():
            answer = subprocess.run([sys.executable, "-I", "-B", str(gate), "fetch", "--url", f"https://www.sec.gov/files/dera/data/financial-statement-data-sets/{quarter}.zip", "--source", source,
                                     "--terms", "SEC: public data; fair-access rule read (S005)", "--who", "AI (Claude), extract_from_statement_files.py", "--max-bytes", "400000000",
                                     "--max-unpacked-bytes", "6000000000", "--contact", contact], capture_output=True, text=True, timeout=1800)
            last_line = ((answer.stdout + answer.stderr).strip().splitlines() or [""])[-1]
            if not last_line.startswith("accepted") or not local.is_file():
                print(f"quarter | {quarter} | not fetched | {last_line[:160].replace(contact, '(contact)')}", flush=True)
                failed += 1
                time.sleep(5)
                continue
            fetched_here = True
        for name in ("filings {q}.tsv", "labelled items {q}.tsv.gz", "first lines of income statements {q}.tsv", "tags by class {q}.tsv"):
            partial = TARGET / name.format(q=quarter)
            if partial.exists():
                partial.rename(TARGET / (name.format(q=quarter) + f" (unfinished, moved aside {time.strftime('%H.%M.%S')})"))
        code = command_extract(argparse.Namespace(zip=str(local), quarter=quarter))
        if code == 0:
            done += 1
            if fetched_here and arguments.delete_after_reading:
                subprocess.run([sys.executable, "-I", "-B", str(gate), "retire", "--reason", "read as a stream by extract_from_statement_files.py on the student's order of entry 246; the items needed are kept in Processed data/Statement files; the address stays in the manifest",
                                "--yes-delete", f"{source}/{quarter}.zip"], capture_output=True, text=True, timeout=600)
        else:
            failed += 1
        wait = 3.0 - (time.monotonic() - started)
        if wait > 0:
            time.sleep(wait)
    print(f"quarters extracted | {done} | failed | {failed}")
    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    extract = commands.add_parser("extract")
    extract.add_argument("--zip", required=True)
    extract.add_argument("--quarter", required=True)
    run_all = commands.add_parser("run-all")
    run_all.add_argument("--first", default="2010q1")
    run_all.add_argument("--last", default="2026q2")
    run_all.add_argument("--contact-file", required=True, help="file whose one line is 'User-Agent: <contact text>'; given by the student for the SEC")
    run_all.add_argument("--delete-after-reading", action="store_true", help="delete each fetched statement file after its items were extracted; only the person running the command decides this")
    arguments = parser.parse_args()
    return command_run_all(arguments) if arguments.command == "run-all" else command_extract(arguments)


if __name__ == "__main__":
    sys.exit(main())
