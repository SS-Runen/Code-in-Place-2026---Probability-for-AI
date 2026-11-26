#!/usr/bin/env python3
"""Numeric checks of sections 9 ("Stage 4") 10 and 11 (trials of annual-report price tables) 12 (trial of a key by name), 13 (the two built tables) and 14 (rebuilt list, master split, deleted files) of the document "Data source catalogue.md".

Written by the AI (Claude Fable 5.2) on 2026-11-25.

In the document a checked number is followed by an id in square brackets, for example "10,400 [D10]". This script
computes every such quantity again from files under "Data downloads" (downloaded through the download gate, unchanged)
and compares it with the number in the document. Archives are read as streams; nothing is unpacked.

With --planted-errors the script changes each tagged number of the document in its last digit, in memory only, and
reports whether the check then fails. No file is changed. With --list it prints every id with its computed value.

Run:  python -I -B check_stage4_sources.py [--planted-errors | --list]
Output: id | in the document | computed | pass or FAIL. Exit code 1 if a check fails.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import io
import json
import re
import zipfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
DOCUMENT = PROJECT / "Data source catalogue.md"
DOWNLOADS = PROJECT / "Data downloads"
MAX_BYTES = 30_000_000
MAX_LINES = 5_000_000


def read_bounded(path: Path) -> bytes:
    with open(path, "rb") as handle:
        raw = handle.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError(f"{path.name} is larger than {MAX_BYTES} bytes")
    return raw


def whole(value: float) -> str:
    return f"{value:.0f}"


def statement_set_checks() -> dict[str, str]:
    """The list of filings (sub.txt) of the SEC's financial statement data set for the third quarter of 2026."""
    archive = zipfile.ZipFile(DOWNLOADS / "SEC financial statement data sets" / "2026q3.zip")
    filings = with_industry = with_time = 0
    filers, abroad, industries, foreign_form_filers = set(), set(), set(), set()
    forms: dict[str, int] = {}
    with archive.open("sub.txt") as raw:
        reader = csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8", errors="replace", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE)
        for number, row in enumerate(reader):
            if number > MAX_LINES:
                raise ValueError("sub.txt has more lines than the limit")
            filings += 1
            filers.add(row["cik"])
            forms[row["form"]] = forms.get(row["form"], 0) + 1
            if row["sic"]:
                with_industry += 1
                industries.add(row["sic"])
            with_time += bool(row["accepted"]) and bool(row["filed"])
            if row["countryba"] and row["countryba"] != "US":
                abroad.add(row["cik"])
            if row["form"] in ("20-F", "40-F"):
                foreign_form_filers.add(row["cik"])
    return {"D1": whole(filings), "D2": whole(len(filers)), "D3": whole(forms.get("10-Q", 0)), "D4": whole(forms.get("10-K", 0)),
            "D5": whole(forms.get("20-F", 0) + forms.get("40-F", 0)), "D6": f"{100 * with_industry / filings:.1f}", "D7": whole(len(industries)),
            "D8": f"{100 * with_time / filings:.1f}", "D9": whole(len(abroad))}


def company_list_checks() -> dict[str, str]:
    listing = json.loads(read_bounded(DOWNLOADS / "SEC company lists" / "company_tickers_exchange.json"))
    position = {name: index for index, name in enumerate(listing["fields"])}
    rows = listing["data"]
    companies = {row[position["cik"]] for row in rows}
    without_exchange = sum(1 for row in rows if not row[position["exchange"]])
    apple = json.loads(read_bounded(DOWNLOADS / "SEC company lists" / "submissions Apple CIK0000320193.json"))
    twitter = json.loads(read_bounded(DOWNLOADS / "SEC company lists" / "submissions Twitter CIK0001418091.json"))
    sec_tickers = {str(row[position["ticker"]]).upper() for row in rows}
    ended_since_2010 = ended_also_current = 0
    tiingo_file = next((DOWNLOADS / "Tiingo").rglob("supported_tickers.csv"))
    with open(tiingo_file, newline="", encoding="utf-8") as handle:
        for number, row in enumerate(csv.DictReader(handle)):
            if number > MAX_LINES:
                raise ValueError("the Tiingo list has more lines than the limit")
            if row["assetType"] == "Stock" and row["priceCurrency"] == "USD" and "2010-01-01" <= row["endDate"][:10] < "2026-11-01":
                ended_since_2010 += 1
                ended_also_current += row["ticker"].upper() in sec_tickers
    return {"D10": whole(len(rows)), "D11": whole(len(companies)), "D12": whole(without_exchange),
            "D13": whole(len(apple["filings"]["recent"]["form"])), "D14": whole(len(twitter["tickers"])), "D15": whole(len(apple["formerNames"])),
            "D16": whole(ended_since_2010), "D17": whole(ended_also_current), "D18": f"{100 * ended_also_current / ended_since_2010:.1f}"}


def full_index_checks() -> dict[str, str]:
    """Lines of the SEC's index of all filings by form type, first quarter of 2015."""
    counts: dict[str, int] = {}
    total = 0
    started = False
    with gzip.open(DOWNLOADS / "SEC full index" / "full-index 2015 QTR1 form.gz", "rt", encoding="latin-1") as handle:
        for number, line in enumerate(handle):
            if number > MAX_LINES:
                raise ValueError("the index has more lines than the limit")
            if line.startswith("-----"):
                started = True
                continue
            if not started or not line.strip():
                continue
            total += 1
            form = line[:12].strip()
            counts[form] = counts.get(form, 0) + 1
    leaving_exchange = counts.get("25", 0) + counts.get("25-NSE", 0)
    ending_registration = sum(count for form, count in counts.items() if form.startswith("15-"))
    return {"D20": whole(total), "D21": whole(leaving_exchange), "D22": whole(ending_registration), "D23": whole(counts.get("10-K", 0)), "D24": whole(len(counts))}


def benchmark_checks() -> dict[str, str]:
    archive = zipfile.ZipFile(DOWNLOADS / "Kenneth French data library" / "F-F_Research_Data_Factors_CSV.zip")
    lines = archive.read("F-F_Research_Data_Factors.csv").decode("latin-1").splitlines()
    months = [line.split(",")[0].strip() for line in lines if re.match(r"^\d{6},", line.strip())]
    return {"D30": whole(len(months)), "D31": whole(sum(1 for month in months if month >= "201001")), "D32": months[0][:4], "D33": months[-1]}


def exchange_rate_checks() -> dict[str, str]:
    years = [str(year) for year in range(2010, 2025)]
    bis: dict[str, set[str]] = {}
    text = read_bounded(DOWNLOADS / "BIS" / "exchange rates annual average all areas.csv").decode("utf-8")
    for row in csv.DictReader(text.splitlines()):
        if row["OBS_VALUE"] and row["OBS_VALUE"] != "NaN":
            bis.setdefault(row["REF_AREA"], set()).add(row["TIME_PERIOD"])
    bis_complete = sum(1 for seen in bis.values() if all(year in seen for year in years))
    world_bank: dict[str, set[str]] = {}
    for row in json.loads(read_bounded(DOWNLOADS / "World Bank" / "data PA.NUS.FCRF 1990-2025.json"))[1]:
        if row["value"] is not None:
            world_bank.setdefault(row["countryiso3code"] or row["country"]["id"], set()).add(row["date"])
    world_bank_complete = sum(1 for seen in world_bank.values() if all(year in seen for year in years))
    return {"D40": whole(len(bis)), "D41": whole(bis_complete), "D42": whole(sum(1 for code in ("PH", "KR", "TW", "JP", "CN") if code in bis)),
            "D43": whole(len(world_bank)), "D44": whole(world_bank_complete)}


def european_filings_checks() -> dict[str, str]:
    page = json.loads(read_bounded(DOWNLOADS / "filings.xbrl.org" / "filings api first page.json"))
    return {"D50": whole(page["meta"]["count"])}


def annual_report_price_table_checks() -> dict[str, str]:
    """The table "Price Range of Common Stock" in one annual report (Lehman Brothers Holdings, filed 2008-01-29)."""
    import html
    raw = read_bounded(DOWNLOADS / "SEC filings" / "Lehman Brothers Holdings 10-K filed 2008-01-29 (0001104659-08-005476).txt").decode("latin-1")
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))
    start = text.find("Price Range of Common Stock")
    end = text.find("In January 2008", start)
    if start < 0 or end < 0:
        raise ValueError("the table was not found")
    rows = re.findall(r"(First|Second|Third|Fourth) Quarter \$ ([\d.]+) \$ ([\d.]+) \$ ([\d.]+)", text[start:end])
    lows = [float(row[1]) for row in rows]
    highs = [float(row[2]) for row in rows]
    documents = len(re.findall(r"<DOCUMENT>", raw))
    return {"D60": whole(len(rows)), "D61": f"{min(lows):.2f}", "D62": f"{max(highs):.2f}", "D63": f"{lows[0]:.2f}", "D64": f"{highs[0]:.2f}",
            "D65": whole(documents), "D66": whole(sum(1 for low, high in zip(lows, highs) if low < high))}


def price_table_sample_checks() -> dict[str, str]:
    """The sample of 20 annual reports and the fixed rule of section 11 (the rule is stated in the document)."""
    import hashlib
    import html

    def index_rows(name: str):
        started = False
        with gzip.open(DOWNLOADS / "SEC full index" / name, "rt", encoding="latin-1") as handle:
            for number, line in enumerate(handle):
                if number > MAX_LINES:
                    raise ValueError("the index has more lines than the limit")
                if line.startswith("-----"):
                    started = True
                elif started and line.strip():
                    yield line[:12].strip(), line.rstrip().split()[-3]

    annual = {company for form, company in index_rows("full-index 2008 QTR1 form.gz") if form == "10-K"}
    leaving = {company for form, company in index_rows("full-index 2009 QTR1 form.gz") if form in ("25", "25-NSE", "15-12B", "15-12G")}
    both = sorted(annual & leaving, key=lambda company: hashlib.sha256(f"annual-report price table trial 2026-11-25|{company}".encode("utf-8")).hexdigest())
    sample = set(both[:20])
    quarter = r"(?:(?:First|Second|Third|Fourth|1st|2nd|3rd|4th)\s+Quarter|Quarter\s+ended\s+[A-Z][a-z]+\s+\d{1,2},?\s+\d{4}|(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4})"
    amount = r"\$?\s?(\d{1,4}\.\d{2})"
    row = re.compile(quarter + r"[^0-9$]{0,40}" + amount + r"[^0-9$]{0,12}" + amount, re.IGNORECASE)
    files = found = sample_files = no_market = 0
    for path in sorted((DOWNLOADS / "SEC filings").glob("sample 10-K CIK *.txt")):
        files += 1
        with open(path, "rb") as handle:
            raw = handle.read(60_000_000).decode("latin-1")
        sample_files += path.name.split()[3] in sample
        text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))
        matches = list(row.finditer(text))
        has_table = False
        for index, match in enumerate(matches):
            group = [other for other in matches[index:index + 16] if other.start() - match.start() <= 2500]
            before = text[max(0, match.start() - 600):match.start()].lower()
            if len(group) >= 4 and "high" in before and "low" in before:
                has_table = True
                break
        found += has_table
        no_market += (not has_table) and bool(re.search(r"no (established )?public (trading )?market", text, re.IGNORECASE))
    return {"D70": whole(len(annual)), "D71": whole(len(leaving)), "D72": whole(len(both)), "D73": whole(files), "D74": whole(sample_files),
            "D75": whole(found), "D76": whole(files - found), "D77": whole(no_market)}


NAME_WORDS_DROPPED = {"INC", "INCORPORATED", "CORP", "CORPORATION", "CO", "COMPANY", "LTD", "LIMITED", "PLC", "LLC", "LP", "SA", "NV", "AG", "THE",
                      "DE", "MD", "NY", "NJ", "CA", "TX", "FL", "NV", "OH", "PA", "VA", "MN", "WA", "NEW", "COM", "COMMON", "STOCK", "CLASS", "A", "B",
                      "ADR", "ADS", "ORDINARY", "SHARES", "HOLDINGS", "HOLDING", "GROUP", "TRUST"}


def name_key(name: str) -> str:
    """The matching form of a company name: upper case, signs removed, common endings and share words dropped (rule of section 12)."""
    words = re.sub(r"[^A-Z0-9 ]", " ", name.upper().replace("&", " AND ")).split()
    return " ".join(word for word in words if word not in NAME_WORDS_DROPPED)


def name_key_trial_checks() -> dict[str, str]:
    """Match Alpha Vantage's delisted stocks that traded through the first quarter of 2015 to the SEC's filers of that quarter, by name."""
    filers: dict[str, set[str]] = {}
    started = False
    with gzip.open(DOWNLOADS / "SEC full index" / "full-index 2015 QTR1 form.gz", "rt", encoding="latin-1") as handle:
        for number, line in enumerate(handle):
            if number > MAX_LINES:
                raise ValueError("the index has more lines than the limit")
            if line.startswith("-----"):
                started = True
                continue
            if not started or not line.strip():
                continue
            if line[:12].strip() in ("10-K", "10-Q", "8-K", "20-F", "40-F", "6-K"):
                key = name_key(line[12:74])
                if key:
                    filers.setdefault(key, set()).add(line.rstrip().split()[-3])
    stocks = one = several = none = 0
    text = read_bounded(DOWNLOADS / "Alpha Vantage" / "listing status delisted (second request).csv").decode("utf-8")
    for row in csv.DictReader(text.splitlines()):
        if row["assetType"] != "Stock" or not row["ipoDate"][:4].isdigit():
            continue
        if not (row["ipoDate"] <= "2015-01-01" and row["delistingDate"] >= "2015-03-31"):
            continue
        stocks += 1
        matches = filers.get(name_key(row["name"]), set())
        one += len(matches) == 1
        several += len(matches) > 1
        none += len(matches) == 0
    return {"D80": whole(len(filers)), "D81": whole(stocks), "D82": whole(one), "D83": whole(several), "D84": whole(none),
            "D85": f"{100 * one / stocks:.1f}", "D86": f"{100 * none / stocks:.1f}"}


def built_tables_checks() -> dict[str, str]:
    """Counts of the two processed tables that build_company_list.py wrote (section 13)."""
    processed = PROJECT / "Processed data"
    companies = with_code = current = with_leaving = long_no_code = 0
    divisions: dict[str, int] = {}
    # Section 13 describes the first build; that table was set aside under this name when the list was rebuilt (section 14).
    with open(processed / "Company list" / "companies (industry codes from one file a year; superseded 2026-11-25 18.55).tsv", newline="", encoding="utf-8") as handle:
        for number, row in enumerate(csv.DictReader(handle, delimiter="\t")):
            if number > MAX_LINES:
                raise ValueError("the company list has more lines than the limit")
            companies += 1
            with_code += bool(row["industry_code"])
            current += row["last_quarter"] == "2026Q3"
            with_leaving += bool(row["first_leaving_form_date"])
            divisions[row["industry_division"]] = divisions.get(row["industry_division"], 0) + 1
            long_no_code += (not row["industry_code"]) and int(row["quarters_with_report"]) >= 8
    ended = current_rows = 0
    with open(processed / "Ticker to company key" / "key.tsv", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            ended += row["state"] == "ended"
            current_rows += row["state"] == "current"
    counts = json.loads(read_bounded(processed / "Ticker to company key" / "key.tsv record.json"))["counts"]
    return {"D90": whole(companies), "D91": whole(with_code), "D92": whole(companies - with_code), "D93": f"{100 * (companies - with_code) / companies:.1f}",
            "D94": whole(current), "D95": whole(with_leaving), "D96": whole(divisions.get("manufacturing", 0)),
            "D97": whole(divisions.get("finance, insurance, real estate", 0)), "D98": whole(divisions.get("services", 0)),
            "D99": whole(divisions.get("farming, forestry, fishing", 0)), "D100": whole(long_no_code),
            "D101": whole(counts["delisted stocks from 2010"]), "D102": whole(ended), "D103": f"{100 * ended / counts['delisted stocks from 2010']:.1f}",
            "D104": whole(counts["several companies"]), "D105": whole(counts["no company"]), "D106": whole(counts["no name"]), "D107": whole(current_rows),
            "D108": whole(divisions.get("mining", 0)), "D109": whole(divisions.get("transport and utilities", 0)), "D110": whole(divisions.get("retail trade", 0)),
            "D111": whole(divisions.get("wholesale trade", 0)), "D112": whole(divisions.get("construction", 0)), "D113": whole(divisions.get("public administration and other", 0)),
            "D114": whole((2 * divisions.get("farming, forestry, fishing", 0) + 5) // 10)}


RETIRED_PARTS: list[str] = []
SAVED_VALUES = Path(__file__).with_name(Path(__file__).stem + " last values.json")


def rebuilt_list_and_split_checks() -> dict[str, str]:
    """Section 14: the company list rebuilt with labels from all quarters, the master split, and the list of deleted files."""
    processed = PROJECT / "Processed data"
    earlier = {}
    with open(processed / "Company list" / "companies (industry codes from one file a year; superseded 2026-11-25 18.55).tsv", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            earlier[row["company_number"]] = (row["industry_code"], row["industry_division"])
    companies = with_code = changed = long_no_code = 0
    with open(processed / "Company list" / "companies.tsv", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            companies += 1
            with_code += bool(row["industry_code"])
            before = earlier.get(row["company_number"])
            changed += bool(before and before[0]) and before[1] != row["industry_division"]
            long_no_code += (not row["industry_code"]) and int(row["quarters_with_report"]) >= 8
    per_stratum: dict[str, list[int]] = {}
    with open(PROJECT / "Data splits" / "master" / "units.csv", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            counts = per_stratum.setdefault(row["stratum"], [0, 0])
            counts[row["side"] == "test"] += 1
    units = sum(sum(counts) for counts in per_stratum.values())
    test = sum(counts[1] for counts in per_stratum.values())
    deleted = deleted_bytes = statement_files_deleted = 0
    with open(DOWNLOADS / "Deleted files.tsv", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if "(entry 153)" not in row["reason"]:
                continue  # section 14.1 of the catalogue states the deletions of the order of 18:44 (entry 153) only; later deletions (profit search, entry 218) are other rows of the same table. Changed 2026-11-25 22:10 (entry 218).
            deleted += 1
            deleted_bytes += int(row["bytes"])
            statement_files_deleted += row["folder_and_file"].startswith("SEC financial statement data sets/")
    found = {"D120": whole(companies), "D121": whole(with_code), "D122": whole(companies - with_code), "D123": f"{100 * (companies - with_code) / companies:.1f}",
             "D124": whole(changed), "D125": whole(long_no_code), "D126": whole(len(list((processed / "SEC filer labels").glob("20??q?.tsv")))),
             "D127": whole(units), "D128": whole(test), "D129": whole(units - test), "D130": f"{100 * test / units:.1f}",
             "D150": whole(deleted), "D151": whole(statement_files_deleted), "D152": whole(deleted - statement_files_deleted), "D153": f"{deleted_bytes / 1e9:.1f}"}
    order = ("manufacturing", "finance, insurance, real estate", "services", "mining", "transport and utilities", "retail trade", "wholesale trade",
             "construction", "farming, forestry, fishing", "public administration and other", "no code")
    for position, stratum in enumerate(order):
        training, on_test = per_stratum.get(stratum, [0, 0])
        found[f"D{131 + position}"] = whole(training + on_test)
        found[f"D{160 + position}"] = whole(on_test)
    return found


def compute_all() -> dict[str, str]:
    """Compute every check whose input files are on disk. A part whose input was deleted on the student's order
    (decision record, entries 153 and 154) is retired: its name goes into RETIRED_PARTS and its ids are not computed."""
    found: dict[str, str] = {}
    for part in (statement_set_checks, company_list_checks, full_index_checks, benchmark_checks, exchange_rate_checks, european_filings_checks, annual_report_price_table_checks, price_table_sample_checks, name_key_trial_checks, built_tables_checks, rebuilt_list_and_split_checks):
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
    return [(match.group(2), match.group(1)) for match in re.finditer(r"(-?[\d][\d,]*(?:\.\d+)?) \[(D\d+)\]", document)]


def spoil(number: str) -> str:
    return number[:-1] + ("1" if number[-1] != "1" else "2")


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
