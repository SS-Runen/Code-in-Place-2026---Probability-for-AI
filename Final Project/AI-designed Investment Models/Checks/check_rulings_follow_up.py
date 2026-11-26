#!/usr/bin/env python3
"""Numeric checks of the document "Rulings on measures and what followed.md".

Written by the AI (Claude Fable 5.2) on 2026-11-25.

In the document a checked number is followed by an id in square brackets, for example "2,505 [R1]". This script
computes every such quantity again and compares it with the number in the document.

Where the inputs come from:
  - Files under "Data downloads" (SEC frames, Alpha Vantage, DBnomics, BEA): downloaded through the download gate, unchanged.
  - "Ad hoc/2026-11-25 Rulings follow-up/IMF government debt (read in the browser).tsv": values that the AI read in
    the browser and copied. For these the script checks only the ARITHMETIC built on the values.

With --planted-errors the script changes each tagged number of the document in its last digit, in memory only, and
reports whether the check then fails. No file is changed. With --list it prints every id with its computed value.

Run:  python -I -B check_rulings_follow_up.py [--planted-errors | --list]
Output: id | in the document | computed | pass or FAIL. Exit code 1 if a check fails.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
DOCUMENT = PROJECT / "Rulings on measures and what followed.md"
FRAMES = PROJECT / "Data downloads" / "SEC frames"
ALPHA = PROJECT / "Data downloads" / "Alpha Vantage"
DBNOMICS = PROJECT / "Data downloads" / "DBnomics"
BEA = PROJECT / "Data downloads" / "BEA"
NOTES_FILE = PROJECT / "Data downloads" / "SEC notes data sets" / "2026_04_notes.zip"
IMF_READINGS = PROJECT / "Ad hoc" / "2026-11-25 Rulings follow-up" / "IMF government debt (read in the browser).tsv"
MAX_BYTES = 20_000_000
APPLE_CIK = 320193


def read_bounded(path: Path) -> bytes:
    with open(path, "rb") as handle:
        raw = handle.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError(f"{path.name} is larger than {MAX_BYTES} bytes")
    return raw


def frame_values(tag: str, unit: str, period: str) -> dict[int, float]:
    """Return {filer number: value} of one downloaded SEC frames file."""
    frame = json.loads(read_bounded(FRAMES / f"frames {tag} {unit} {period}.json"))
    return {row["cik"]: row["val"] for row in frame["data"]}


def whole(value: float) -> str:
    return f"{value:.0f}"


def frames_checks() -> dict[str, str]:
    buyback = frame_values("PaymentsForRepurchaseOfCommonStock", "USD", "CY2024")
    share_pay = frame_values("ShareBasedCompensation", "USD", "CY2024")
    withholding = frame_values("PaymentsRelatedToTaxWithholdingForShareBasedCompensation", "USD", "CY2024")
    bought = frame_values("StockRepurchasedDuringPeriodShares", "shares", "CY2024")
    retired = frame_values("StockRepurchasedAndRetiredDuringPeriodShares", "shares", "CY2024")
    issued_tags = ("StockIssuedDuringPeriodSharesShareBasedCompensation", "StockIssuedDuringPeriodSharesRestrictedStockAwardGross",
                   "StockIssuedDuringPeriodSharesStockOptionsExercised",
                   "ShareBasedCompensationArrangementByShareBasedPaymentAwardEquityInstrumentsOtherThanOptionsVestedInPeriod")
    issued = {tag: frame_values(tag, "shares", "CY2024") for tag in issued_tags}
    any_bought = bought.keys() | retired.keys()
    any_issued = set().union(*(values.keys() for values in issued.values()))
    with_both_counts = buyback.keys() & any_bought & any_issued
    found = {
        "R1": whole(len(buyback)), "R2": whole(len(share_pay)), "R3": whole(len(buyback.keys() & share_pay.keys())),
        "R4": whole(len(withholding)), "R5": whole(len(buyback.keys() & withholding.keys())),
        "R6": whole(len(bought)), "R7": whole(len(retired)), "R8": whole(len(buyback.keys() & any_bought)),
        "R9": whole(len(with_both_counts)), "R10": f"{100 * len(with_both_counts) / len(buyback):.1f}",
        "R11": whole(len(issued[issued_tags[2]])), "R12": whole(len(issued[issued_tags[0]])),
        "R13": whole(len(issued[issued_tags[1]])), "R14": whole(len(issued[issued_tags[3]])),
        "R15": whole(buyback[APPLE_CIK] / 1e6), "R16": whole(share_pay[APPLE_CIK] / 1e6), "R17": whole(withholding[APPLE_CIK] / 1e6),
        "R18": f"{retired[APPLE_CIK] / 1e6:.1f}", "R19": f"{buyback[APPLE_CIK] / retired[APPLE_CIK]:.1f}",
        "R20": f"{100 * withholding[APPLE_CIK] / share_pay[APPLE_CIK]:.1f}",
        "R21": f"{100 * len(buyback.keys() & withholding.keys()) / len(buyback):.1f}",
        "R80": f"{100 * len(share_pay) / len(frame_values('NetIncomeLoss', 'USD', 'CY2024')):.1f}",
        "R81": f"{100 * len(buyback.keys() & share_pay.keys()) / len(buyback):.1f}",
    }
    other = (("R30", "SellingGeneralAndAdministrativeExpense", "USD", "CY2024"), ("R31", "AccountsReceivableNetCurrent", "USD", "CY2024Q4I"),
             ("R32", "InventoryNet", "USD", "CY2024Q4I"), ("R33", "AccountsPayableCurrent", "USD", "CY2024Q4I"),
             ("R34", "PrepaidExpenseCurrent", "USD", "CY2024Q4I"), ("R35", "AccruedLiabilitiesCurrent", "USD", "CY2024Q4I"),
             ("R36", "ContractWithCustomerLiabilityCurrent", "USD", "CY2024Q4I"), ("R37", "CashAndCashEquivalentsAtCarryingValue", "USD", "CY2024Q4I"),
             ("R38", "LongTermDebtNoncurrent", "USD", "CY2024Q4I"), ("R39", "IncomeTaxesPaidNet", "USD", "CY2024"), ("R40", "NetIncomeLoss", "USD", "CY2024"))
    for check_id, tag, unit, period in other:
        found[check_id] = whole(len(frame_values(tag, unit, period)))
    return found


def alpha_vantage_checks() -> dict[str, str]:
    rows = stocks = funds = before_2010 = 0
    text = read_bounded(ALPHA / "listing status delisted (second request).csv").decode("utf-8")
    for row in csv.DictReader(text.splitlines()):
        rows += 1
        if row["assetType"] == "Stock":
            stocks += 1
            before_2010 += row["delistingDate"][:4] < "2010"
        elif row["assetType"] == "ETF":
            funds += 1
    twitter = json.loads(read_bounded(ALPHA / "monthly adjusted TWTR (second request).json"))["Monthly Adjusted Time Series"]
    recycled = json.loads(read_bounded(ALPHA / "monthly adjusted MON.json"))["Monthly Adjusted Time Series"]
    return {"R50": whole(rows), "R51": whole(stocks), "R52": whole(funds), "R53": whole(before_2010),
            "R54": whole(len(twitter)), "R55": whole(len(recycled)), "R56": f"{100 * before_2010 / stocks:.1f}"}


def dbnomics_checks() -> dict[str, str]:
    def dataset(name: str) -> dict:
        return json.loads(read_bounded(DBNOMICS / name))["datasets"]["docs"][0]

    def size(labels) -> int:
        return len(labels)

    purpose = dataset("dataset Eurostat nama_10_co3_p3.json")
    quarterly = dataset("dataset Eurostat nasq_10_ki.json")
    per_person = dataset("dataset Eurostat tec00113.json")
    search = json.loads(read_bounded(DBNOMICS / "search household disposable income per capita.json"))["results"]["docs"]
    dashboard = next(doc for doc in search if doc["code"] == "DSD_HHDASH@DF_HHDASH_INDIC")
    return {"R60": whole(purpose["nb_series"]), "R61": whole(size(purpose["dimensions_values_labels"]["coicop"])),
            "R62": whole(size(purpose["dimensions_values_labels"]["geo"])), "R63": whole(quarterly["nb_series"]),
            "R64": whole(size(quarterly["dimensions_values_labels"]["geo"])), "R65": whole(size(per_person["dimensions_values_labels"]["geo"])),
            "R66": whole(dashboard["nb_series"])}


def imf_checks() -> dict[str, str]:
    values = {}
    for line in read_bounded(IMF_READINGS).decode("utf-8").splitlines():
        if line.startswith("#") or "\t" not in line or line.startswith("quantity"):
            continue
        name, value = line.split("\t")
        values[name] = float(value)
    in_both_lists = values["GG_DEBT_GDP areas"] - values["areas in GG_DEBT_GDP without any CG_DEBT_GDP value"]
    return {"R70": whole(in_both_lists), "R71": whole(values["CG_DEBT_GDP areas"] - in_both_lists),
            "R72": f"{values['USA 2023 GG_DEBT_GDP'] - values['USA 2023 CG_DEBT_GDP']:.1f}",
            "R73": f"{100 * values['of these, central larger than general by more than 0.05 points'] / values['areas with both series in 2023']:.0f}",
            "R74": f"{values['USA 2023 GG_DEBT_GDP']:.1f}", "R75": f"{values['USA 2023 CG_DEBT_GDP']:.1f}"}


def bea_checks() -> dict[str, str]:
    """Count the monthly series of the BEA's flat file and those that belong to three tables of consumer spending."""
    monthly_codes = set()
    with open(BEA / "NipaDataM.txt", newline="", encoding="utf-8", errors="replace") as handle:
        reader = csv.reader(handle)
        next(reader)
        for number, row in enumerate(reader):
            if number > 5_000_000:
                raise ValueError("the monthly file has more lines than the limit")
            monthly_codes.add(row[0])
    per_table: dict[str, set[str]] = {"T20403": set(), "T20503": set(), "T20803": set()}
    with open(BEA / "SeriesRegister.txt", newline="", encoding="utf-8", errors="replace") as handle:
        reader = csv.DictReader(handle)
        code_field = reader.fieldnames[0]
        for row in reader:
            for table_and_line in (row.get("TableId:LineNo") or "").split("|"):
                table = table_and_line.split(":")[0]
                if table in per_table:
                    per_table[table].add(row[code_field])
    return {"R82": whole(len(monthly_codes)), "R83": whole(len(per_table["T20403"])), "R84": whole(len(per_table["T20403"] & monthly_codes)),
            "R85": whole(len(per_table["T20503"])), "R86": whole(len(per_table["T20503"] & monthly_codes)), "R87": whole(len(per_table["T20803"] & monthly_codes))}


def research_checks() -> dict[str, str]:
    """Filers that report research spending under the main tag, or under any of five tags the AI tried, for 2024."""
    tags = ("ResearchAndDevelopmentExpense", "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost",
            "ResearchAndDevelopmentExpenseSoftwareExcludingAcquiredInProcessCost", "PaymentsToDevelopSoftware", "CapitalizedComputerSoftwareAdditions")
    filers = [set(frame_values(tag, "USD", "CY2024")) for tag in tags]
    any_tag = set().union(*filers)
    net_income = len(frame_values("NetIncomeLoss", "USD", "CY2024"))
    return {"R90": whole(len(filers[0])), "R91": whole(len(any_tag)), "R92": f"{100 * len(filers[0]) / net_income:.1f}",
            "R93": f"{100 * len(any_tag) / net_income:.1f}", "R94": whole(len(filers[3] | filers[4]))}


def geography_checks() -> dict[str, str]:
    """Annual filings of one SEC notes file with revenue split by geography alone; streams the ZIP members, unpacks nothing."""
    import io
    import zipfile
    revenue_tags = {"Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet"}
    archive = zipfile.ZipFile(NOTES_FILE)

    def rows(member: str):
        with archive.open(member) as raw:
            for number, line in enumerate(io.TextIOWrapper(raw, encoding="utf-8", errors="replace", newline="")):
                if number > 20_000_000:
                    raise ValueError(f"{member} has more lines than the limit")
                yield line.rstrip("\r\n").split("\t")

    geography_only = {}
    reader = rows("dim.tsv")
    next(reader)
    for fields in reader:
        if len(fields) > 1 and fields[1]:
            pairs = [pair.split("=", 1) for pair in fields[1].split(";") if "=" in pair]
            if len(pairs) == 1 and "eograph" in pairs[0][0]:
                geography_only[fields[0]] = pairs[0][1]
    reader = rows("sub.tsv")
    position = {name: index for index, name in enumerate(next(reader))}
    annual = {fields[position["adsh"]] for fields in reader if fields[position["form"]] in ("10-K", "20-F", "40-F")}
    reader = rows("num.tsv")
    position = {name: index for index, name in enumerate(next(reader))}
    with_revenue = set()
    members_of: dict[str, set[str]] = {}
    for fields in reader:
        if fields[position["tag"]] in revenue_tags and fields[position["adsh"]] in annual:
            with_revenue.add(fields[position["adsh"]])
            member = geography_only.get(fields[position["dimh"]])
            if member is not None:
                members_of.setdefault(fields[position["adsh"]], set()).add(member)
    names: dict[str, int] = {}
    only_codes = some_code = 0
    for members in members_of.values():
        codes = [member for member in members if len(member) == 2 and member.isalpha() and member.isupper()]
        only_codes += len(codes) == len(members)
        some_code += bool(codes)
        for member in members:
            names[member] = names.get(member, 0) + 1
    return {"R100": whole(len(annual)), "R101": whole(len(with_revenue)), "R102": whole(len(members_of)),
            "R103": f"{100 * len(members_of) / len(with_revenue):.1f}", "R104": whole(only_codes), "R105": f"{100 * only_codes / len(members_of):.1f}",
            "R106": whole(some_code), "R107": whole(len(names)), "R108": whole(sum(1 for count in names.values() if count == 1)),
            "R109": whole(names.get("US", 0)), "R110": whole(names.get("Europe", 0))}


def bis_government_checks() -> dict[str, str]:
    """Areas with a value in the BIS file of credit to general government; aggregates are the codes the file's titles mark as such."""
    european_union = {"AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR", "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL", "PL", "PT", "RO", "SK", "SI", "ES", "SE"}
    areas, aggregates = set(), set()
    text = read_bounded(PROJECT / "Data downloads" / "BIS" / "total credit_ general government nominal_ all countries.csv").decode("utf-8")
    for row in csv.DictReader(text.splitlines()):
        if row["OBS_VALUE"]:
            areas.add(row["BORROWERS_CTY"])
            if "(aggregate)" in row["TITLE_TS"] or row["TITLE_TS"].startswith("Euro area"):
                aggregates.add(row["BORROWERS_CTY"])
    wanted_missing = sorted(code for code in ("PH", "KR", "TW") if code not in areas)
    return {"R120": whole(len(areas)), "R121": whole(len(areas - aggregates)), "R122": whole(len(areas & european_union)),
            "R123": whole(len(wanted_missing)), "R124": whole(len(aggregates))}


def apple_definition_checks() -> dict[str, str]:
    """Worked examples for return on invested capital and the change in earnings per share, Apple Inc., from SEC company-concept files."""
    folder = PROJECT / "Data downloads" / "SEC company concepts"

    def facts(tag: str) -> list[dict]:
        units = json.loads(read_bounded(folder / f"Apple {tag}.json"))["units"]
        return units[next(iter(units))]

    def at(tag: str, end: str, start: str | None = None) -> float:
        values = {fact["val"] for fact in facts(tag) if fact["end"] == end and (start is None or fact.get("start") == start)}
        if len(values) != 1:
            raise ValueError(f"{tag}: expected one value for {end}, found {sorted(values)}")
        return values.pop()

    year_end, year_start = "2025-09-27", "2024-09-29"
    operating = at("OperatingIncomeLoss", year_end, year_start)
    tax = at("IncomeTaxExpenseBenefit", year_end, year_start)
    before_tax = at("IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest", year_end, year_start)
    short_term_debt = at("CommercialPaper", year_end) + at("LongTermDebtCurrent", year_end)
    after_tax = operating * (1 - tax / before_tax)
    invested = at("Assets", year_end) - (at("LiabilitiesCurrent", year_end) - short_term_debt)
    this_quarter = at("EarningsPerShareDiluted", "2026-06-27", "2026-03-29")
    year_before = at("EarningsPerShareDiluted", "2025-06-28", "2025-03-30")
    return {"R130": f"{100 * tax / before_tax:.1f}", "R131": whole(after_tax / 1e6), "R132": whole(short_term_debt / 1e6),
            "R133": whole(invested / 1e6), "R134": f"{100 * after_tax / invested:.1f}",
            "R135": f"{this_quarter - year_before:.2f}", "R136": f"{100 * (this_quarter - year_before) / abs(year_before):.1f}"}


RETIRED_PARTS: list[str] = []
SAVED_VALUES = Path(__file__).with_name(Path(__file__).stem + " last values.json")


def compute_all() -> dict[str, str]:
    """Compute every check whose input files are on disk. A part whose input was deleted on the student's order
    (decision record, entries 153 and 154) is retired: its name goes into RETIRED_PARTS and its ids are not computed."""
    found: dict[str, str] = {}
    for part in (frames_checks, alpha_vantage_checks, dbnomics_checks, imf_checks, bea_checks, research_checks, geography_checks, bis_government_checks, apple_definition_checks):
        try:
            found.update(part())
        except FileNotFoundError as error:
            RETIRED_PARTS.append(f"{part.__name__} (missing: {Path(str(error.filename)).name})")
    return found


def saved_values() -> dict[str, str]:
    """The values that this script computed on its last full run before any input was deleted; empty if none were saved."""
    if not SAVED_VALUES.exists():
        return {}
    with open(SAVED_VALUES, encoding="utf-8") as handle:
        return json.load(handle)


def tagged_numbers(document: str) -> list[tuple[str, str]]:
    """Return (id, number as written) for every 'number [R..]' in the document."""
    return [(match.group(2), match.group(1)) for match in re.finditer(r"(-?[\d][\d,]*(?:\.\d+)?) \[(R\d+)\]", document)]


def spoil(number: str) -> str:
    last = number[-1]
    return number[:-1] + ("1" if last != "1" else "2")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--planted-errors", action="store_true")
    group.add_argument("--list", action="store_true")
    group.add_argument("--save-values", action="store_true", help="write every computed value to a file beside this script, for ids whose inputs are deleted later; refuses to replace an existing file unless --overwrite is given")
    parser.add_argument("--overwrite", action="store_true", help="only with --save-values; only the person running the script decides this")
    arguments = parser.parse_args()
    computed = compute_all()
    if arguments.save_values:
        if SAVED_VALUES.exists() and not arguments.overwrite:
            print(f"refused | {SAVED_VALUES.name} exists; pass --overwrite to replace it")
            return 2
        with open(SAVED_VALUES, "w", encoding="utf-8") as handle:
            json.dump(computed, handle, indent=1)
        print(f"saved | {len(computed)} values | {SAVED_VALUES.name} | parts without input: {RETIRED_PARTS}")
        return 0
    earlier = saved_values()
    if arguments.list:
        for check_id, value in computed.items():
            print(f"{check_id} | {value}")
        return 0
    written = tagged_numbers(read_bounded(DOCUMENT).decode("utf-8"))
    failures = undetected = retired = 0
    for check_id, number in written:
        shown = spoil(number) if arguments.planted_errors else number
        if check_id not in computed and check_id in earlier:
            retired += 1
            same = shown.replace(",", "") == earlier[check_id]
            if arguments.planted_errors:
                undetected += same
            else:
                failures += not same
            print(f"{check_id} | {shown} | retired: input deleted; last computed value {earlier[check_id]} | {'same as the saved value' if same else 'DIFFERS from the saved value'}")
            continue
        passed = check_id in computed and shown.replace(",", "") == computed[check_id]
        if arguments.planted_errors:
            undetected += passed
            print(f"{check_id} | planted {shown} | computed {computed.get(check_id, 'no such check')} | {'NOT DETECTED' if passed else 'detected'}")
        else:
            failures += not passed
            print(f"{check_id} | {number} | {computed.get(check_id, 'no such check')} | {'pass' if passed else 'FAIL'}")
    unused = sorted(set(computed) - {check_id for check_id, _ in written})
    print(f"tagged numbers in the document | {len(written)} | checks computed | {len(computed)} | computed but not in the document | {unused}")
    print(f"retired checks (input deleted on the student's order; compared with the saved value only) | {retired} | parts without input | {RETIRED_PARTS}")
    if arguments.planted_errors:
        print(f"planted errors | {len(written)} | not detected | {undetected}")
        return 1 if undetected else 0
    print(f"failures | {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
