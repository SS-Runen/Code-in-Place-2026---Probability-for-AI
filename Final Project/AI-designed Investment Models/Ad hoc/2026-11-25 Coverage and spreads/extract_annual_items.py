"""Extract, from each SEC statement file on disk, the items of each annual report (form 10-K) that the analysis of coverage and spreads needs.

One-off script of the AI (decision record, entry 174), for the student's order "Analyze coverage and spreads".
For each statement file it writes one small table "annual items <file>.tsv" beside this script, unless that table
exists: one row per annual report, with the company number, the industry code, the group, the fiscal period end and
one column per item. A cell is empty when the report holds no such fact for the whole company and the fiscal year.

Which fact is taken for an item: the tag's value in U.S. dollars (number of shares for the share count), for the whole
company (no segment, no co-registrant), dated at the report's fiscal period end; for a flow, the value that covers
four quarters; for a balance, the value at that date. The files are read as streams; nothing is unpacked.

Run:  python -I -B extract_annual_items.py --folder "<project>/Data downloads/SEC financial statement data sets" [--only 2026q1.zip]
Output: labels and data only.
"""
import argparse
import csv
import io
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAX_LINES = 80_000_000
FLOWS = ("NetIncomeLoss", "NetCashProvidedByUsedInOperatingActivities", "PaymentsToAcquirePropertyPlantAndEquipment", "ShareBasedCompensation",
         "PaymentsForRepurchaseOfCommonStock", "Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "GrossProfit", "OperatingIncomeLoss",
         "InterestIncomeExpenseNet", "ProvisionForLoanLeaseAndOtherLosses", "NoninterestIncome", "NoninterestExpense", "PremiumsEarnedNet",
         "PolicyholderBenefitsAndClaimsIncurredNet")
BALANCES = ("Assets", "StockholdersEquity", "Deposits", "OperatingLeaseLiability", "UnrecordedUnconditionalPurchaseObligationBalanceSheetAmount",
            "CommonStockSharesOutstanding")
ITEMS = FLOWS + BALANCES


def group_of(code: str) -> str:
    """Group by the first two digits of the industry code: 60 and 61 banks and lenders; 63 and 64 insurers; 62, 65 and 67 other finance."""
    if not code.strip().isdigit():
        return "no code"
    two = int(code.strip().zfill(4)[:2])
    if two in (60, 61):
        return "banks and lenders"
    if two in (63, 64):
        return "insurers"
    if 60 <= two <= 67:
        return "other finance"
    return "all other companies"


def extract(path: Path, target: Path) -> tuple[int, int]:
    archive = zipfile.ZipFile(path)
    reports: dict[str, dict] = {}
    with archive.open("sub.txt") as raw:
        reader = csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8", errors="replace", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE)
        for row in reader:
            if row["form"] == "10-K" and row["period"]:
                reports[row["adsh"]] = {"company_number": row["cik"].lstrip("0"), "industry_code": row["sic"].strip(), "group": group_of(row["sic"]),
                                        "period_end": row["period"], "date_filed": row["filed"]}
    wanted = set(ITEMS)
    flows = set(FLOWS)
    values: dict[str, dict[str, str]] = {adsh: {} for adsh in reports}
    lines = 0
    with archive.open("num.txt") as raw:
        text = io.TextIOWrapper(raw, encoding="utf-8", errors="replace", newline="")
        header = text.readline().rstrip("\r\n").split("\t")
        position = {name: index for index, name in enumerate(header)}
        tag_at, adsh_at = position["tag"], position["adsh"]
        for line in text:
            lines += 1
            if lines > MAX_LINES:
                raise ValueError(f"num.txt of {path.name} has more lines than the limit")
            fields = line.rstrip("\r\n").split("\t")
            tag = fields[tag_at]
            if tag not in wanted:
                continue
            report = reports.get(fields[adsh_at])
            if report is None or fields[position["ddate"]] != report["period_end"]:
                continue
            if fields[position["qtrs"]] != ("4" if tag in flows else "0"):
                continue
            if ("segments" in position and fields[position["segments"]]) or ("coreg" in position and fields[position["coreg"]]):
                continue
            unit = fields[position["uom"]]
            if unit != ("shares" if tag == "CommonStockSharesOutstanding" else "USD"):
                continue
            if fields[position["value"]] != "":
                values[fields[adsh_at]].setdefault(tag, fields[position["value"]])
    with open(target, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["statement_file", "filing", "company_number", "industry_code", "group", "period_end", "date_filed"] + list(ITEMS))
        for adsh in sorted(reports):
            report = reports[adsh]
            writer.writerow([path.name, adsh, report["company_number"], report["industry_code"], report["group"], report["period_end"], report["date_filed"]]
                            + [values[adsh].get(item, "") for item in ITEMS])
    return len(reports), lines


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--folder", required=True)
    parser.add_argument("--only", default="", help="name of one statement file; default: every file on disk")
    arguments = parser.parse_args()
    for path in sorted(Path(arguments.folder).glob("20??q?.zip")):
        if arguments.only and path.name != arguments.only:
            continue
        target = HERE / f"annual items {path.stem}.tsv"
        if target.exists():
            print(f"exists | {target.name}")
            continue
        reports, lines = extract(path, target)
        print(f"written | {target.name} | annual reports {reports} | lines of numbers read {lines}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
