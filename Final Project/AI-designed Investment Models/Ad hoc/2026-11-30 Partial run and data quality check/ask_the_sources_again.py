#!/usr/bin/env python3
"""Takes the sampled entries of `verify_against_raw_files.py` to the sources themselves: each source is asked again, through the download gate, for the one value of the entry, and the answer is compared with the table.

Written by the AI (Claude Fable 5.2) on 2026-11-30 at the student's order of 18:43 (decision record, entry 451: "verify them against the real raw data sources"). A one-off of the folder
`Ad hoc/2026-11-30 Partial run and data quality check/`. It changes no file of the pipeline. Every request goes through `General tools/download_gate.py`, one at a time; the answers are kept as downloaded in
`Data downloads/Checks against the sources/` and stand in the download manifest like every other download.

What this adds to the comparison with the raw files: a raw file on disk is what a source sent on the day of the download. Asking again shows that the source, asked today, gives the same value for the same entry.
It cannot show that the source is right, and a source may have revised a value since the download: a difference is therefore reported as a difference, not as a fault of the pipeline.

Which entries are asked again, and how (the narrowest request that returns the entry; all are the AI's choices):
  SEC, a tagged fact        https://data.sec.gov/api/xbrl/companyconcept/CIK<10 digits>/<taxonomy>/<tag>.json   (one company and one tag; the contact text that the SEC asks for is read from a file and never printed)
  SEC, a current symbol     https://www.sec.gov/files/company_tickers_exchange.json                              (the whole list, once; it is the list as it is today)
  World Bank                https://api.worldbank.org/v2/country/<area>/indicator/<indicator>?format=json&date=<period>   (with source=20 for the quarterly public sector debt)
  BIS                       the address of the raw file in the download manifest, with the area put into the second place of its key and startPeriod and endPeriod set to the entry's period
  IMF                       the address of the raw file in the download manifest, with the area put into the first place of its key and startPeriod and endPeriod set to the entry's period
  DBnomics                  https://api.db.nomics.world/v22/series/<provider>/<data set>/<series>?observations=1
  first price provider      https://api.tiingo.com/tiingo/daily/<symbol>/prices?startDate=<first day of the month>&endDate=<the row's date>&resampleFreq=monthly&format=csv
                            ONLY for a symbol that the fetch log shows as asked for in the present calendar month on all three clocks of the price tool: the provider counts different symbols a month, and the month's 500 are used up,
                            so a new symbol must not be asked for. A symbol asked for again is not a new symbol. The key goes as a header from its file, as in the price tool.
Not asked again: the BEA (it gives these series to a program without a key only as whole files of about 36 MB); the second price provider and its list of delisted stocks (its allowance of 25 requests in 24 hours was used up);
values read from report text (the text file was written from a filing that is on disk).

Run from the variant folder:
  python -I -B "Ad hoc/2026-11-30 Partial run and data quality check/ask_the_sources_again.py" --contact-file "Keys (never commit)/sec contact header.txt"            (prints what it would ask; asks nothing)
  python -I -B "Ad hoc/2026-11-30 Partial run and data quality check/ask_the_sources_again.py" --contact-file "Keys (never commit)/sec contact header.txt" --run
Bounds: at most MAX_REQUESTS requests; each answer is at most MAX_BYTES; one request at a time with PAUSE_SECONDS between two. Output: labels and data only; no value of a price provider is printed or written into this folder.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import re
import subprocess
import sys
import time
import urllib.parse
import xml.etree.ElementTree as ElementTree
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
HERE = Path(__file__).resolve().parent
DOWNLOADS = PROJECT / "Data downloads"
GATE = PROJECT / "General tools" / "download_gate.py"
SAMPLE_FILE = PROJECT / "Processed data" / "Data quality check of 2026-11-30" / "sample of entries traced to their raw records (with the price providers' values; not for git).tsv"
ANSWERS_FILE = HERE / "answers of the sources to the sampled entries.tsv"
SOURCE_FOLDER = "Checks against the sources"
MANIFEST = DOWNLOADS / "Download manifest.md"
TIINGO_HEADER_FILE = PROJECT / "Keys (never commit)" / "tiingo auth header.txt"
WHO = "AI (Claude Fable 5.2), ask_the_sources_again.py (decision record, entry 451)"
MAX_REQUESTS = 40
MAX_BYTES = 30_000_000
PAUSE_SECONDS = 2.0
MONEY_TOLERANCE = 0.0051
SIX_DECIMALS = 5.1e-7


def manifest_addresses() -> dict[str, str]:
    rows = {}
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        cells = [cell.strip() for cell in line.split("|")]
        if len(cells) >= 12 and cells[1].isdigit():
            rows[cells[2].strip("`")] = cells[5]
    return rows


def plain_period(text: str) -> str:
    text = text.strip()
    match = re.fullmatch(r"(\d{4})-?Q([1-4])", text)
    if match:
        return f"{match.group(1)}-Q{match.group(2)}"
    match = re.fullmatch(r"(\d{4})-?M(\d{2})", text)
    return f"{match.group(1)}-{match.group(2)}" if match else text


def with_query(address: str, extra: dict[str, str]) -> str:
    """The address with further parameters of the query; a parameter that is already there is replaced. Pure."""
    parts = urllib.parse.urlsplit(address)
    query = dict(urllib.parse.parse_qsl(parts.query, keep_blank_values=True))
    query.update(extra)
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, parts.path, urllib.parse.urlencode(query, safe=":+,*"), ""))


def key_with_area(address: str, position: int, area: str) -> str:
    """The address of an SDMX data query with the area put into one place of its key (the last part of the path, places separated by points). Pure."""
    parts = urllib.parse.urlsplit(address)
    head, _, key = parts.path.rpartition("/")
    places = urllib.parse.unquote(key).split(".")
    places[position] = area
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, f"{head}/{'.'.join(places)}", parts.query, ""))


def plan_for(entry: dict[str, str], manifest: dict[str, str], symbols_of_this_month: set[str], stamp: str) -> dict | None:
    """What to ask for one sampled entry: {address, name of the file, terms, options of the gate, how to judge the answer}, or {skip: reason}. Pure but for nothing: it reads no file."""
    code = entry["what_to_ask_the_source"].split("|")
    kind = code[0]
    if kind == "sec-concept":
        _kind, cik, taxonomy, tag, unit, end, value, filed, form = code
        return {"address": f"https://data.sec.gov/api/xbrl/companyconcept/CIK{int(cik):010d}/{taxonomy}/{tag}.json", "name": f"SEC company concept CIK{int(cik):010d} {taxonomy} {tag} asked {stamp}.json",
                "terms": "SEC: public data; fair-access rule read (S002)", "options": ["contact"], "judge": ("sec-concept", unit, end, float(value), filed, form)}
    if kind == "sec-tickers":
        _kind, cik, symbol = code
        return {"address": "https://www.sec.gov/files/company_tickers_exchange.json", "name": f"SEC company_tickers_exchange asked {stamp}.json", "terms": "SEC: public data; fair-access rule read (S002)", "options": ["contact"], "judge": ("sec-tickers", cik, symbol), "shared": True}
    if kind == "economy":
        _kind, relative, area, series, period, value = code
        folder = relative.split("/", 1)[0]
        raw_address = manifest.get(relative, "")
        if folder == "World Bank":
            query = {"format": "json", "date": period.replace("-Q", "Q")}
            if "Q" in period:
                query["source"] = "20"
            return {"address": with_query(f"https://api.worldbank.org/v2/country/{area}/indicator/{series}", query), "name": f"World Bank {series} {area} {period} asked {stamp}.json", "terms": "not read", "options": [], "judge": ("world-bank", series, area, period, float(value))}
        if folder == "BIS" and raw_address:
            return {"address": with_query(key_with_area(raw_address, 1, area), {"startPeriod": period, "endPeriod": period}), "name": f"BIS {relative.split('/', 1)[1][:60]} {area} {period} asked {stamp}.csv", "terms": "not read", "options": [],
                    "judge": ("bis", area, series, period, float(value))}
        if folder == "IMF" and raw_address:
            return {"address": with_query(key_with_area(raw_address, 0, area), {"startPeriod": period, "endPeriod": period}), "name": f"IMF {relative.split('/', 1)[1][:60]} {area} {period} asked {stamp}.xml", "terms": "not read; each data file names the IMF's terms page", "options": [],
                    "judge": ("imf", area, series, period, float(value), relative.split("/", 1)[1])}
        if folder == "DBnomics" and raw_address:
            match = re.search(r"/v22/series/([^/?]+)/([^/?]+)", raw_address)
            if match:
                return {"address": f"https://api.db.nomics.world/v22/series/{match.group(1)}/{match.group(2)}/{urllib.parse.quote(series, safe='')}?observations=1", "name": f"DBnomics {match.group(1)} {series[:60]} asked {stamp}.json", "terms": "not read", "options": [],
                        "judge": ("dbnomics", series, period, float(value))}
        if folder == "BEA":
            return {"skip": "not asked again: the BEA gives these series to a program without a key only as whole files of about 36 MB"}
        return {"skip": "not asked again: no narrow request is known to this program for that file"}
    if kind == "price":
        _kind, provider, symbol, date, _name = code
        if provider != "Tiingo":
            return {"skip": "not asked again: the second price provider's allowance of 25 requests in 24 hours was used up"}
        if symbol.upper() not in symbols_of_this_month:
            return {"skip": "not asked again: the fetch log does not show the symbol as asked for this month, and a new symbol must not be asked for"}
        return {"address": f"https://api.tiingo.com/tiingo/daily/{urllib.parse.quote(symbol, safe='')}/prices?startDate={date[:8]}01&endDate={date}&resampleFreq=monthly&format=csv", "name": f"Tiingo one month {symbol} {date[:7]} asked {stamp}.csv",
                "terms": "free plan: Internal Use Only (S022); account and terms accepted by the student", "options": ["tiingo"], "judge": ("price", date, entry["raw_record"])}
    return {"skip": entry["what_to_ask_the_source"] if entry["what_to_ask_the_source"].startswith("not asked again") else "not asked again: this program has no request for that kind of entry"}


def judge(rule: tuple, path: Path) -> tuple[str, str]:
    """(verdict, what the answer holds) for one answer of a source. For a price row nothing of the answer's values is returned."""
    kind = rule[0]
    text = path.read_text(encoding="utf-8", errors="replace")
    if kind == "sec-concept":
        _kind, unit, end, value, filed, form = rule
        facts = json.loads(text).get("units", {}).get(unit, [])
        at_end = [fact for fact in facts if fact.get("end") == end]
        same = [fact for fact in at_end if isinstance(fact.get("val"), (int, float)) and abs(fact["val"] - value) <= MONEY_TOLERANCE]
        exact = [fact for fact in same if fact.get("filed") == filed and fact.get("form") == form]
        if exact:
            return "the source's answer of today holds the same fact (value, end date, date filed, form)", json.dumps(exact[0], sort_keys=True)
        if same:
            return "the source's answer of today holds the value at that end date, under another filing", json.dumps(same[0], sort_keys=True)
        return "the source's answer of today does not hold that value at that end date", json.dumps(at_end[:2], sort_keys=True)
    if kind == "sec-tickers":
        _kind, cik, symbol = rule
        rows = [row for row in json.loads(text)["data"] if str(row[0]) == cik and str(row[2]).upper() == symbol.upper()]
        return ("the source's list of today holds the symbol with that company number", json.dumps(rows[0])) if rows else ("the source's list of today does not hold the symbol with that company number (the list changes from day to day)", "")
    if kind == "world-bank":
        _kind, indicator, area, period, value = rule
        data = json.loads(text)
        records = [record for record in (data[1] if isinstance(data, list) and len(data) > 1 and data[1] else []) if plain_period(str(record.get("date", ""))) == period and record.get("indicator", {}).get("id") == indicator]
        if not records or not isinstance(records[0].get("value"), (int, float)):
            return "the source's answer of today has no value for that area and period", text[:200]
        raw = float(records[0]["value"])
        return ("the source's answer of today holds the same value" if abs(raw - value) <= SIX_DECIMALS + 1e-12 * abs(raw) else "the source's answer of today holds another value"), f"{records[0].get('countryiso3code')} {records[0].get('date')} {raw!r}"
    if kind == "bis":
        _kind, area, series, period, value = rule
        tokens = [token for token in re.split(r"[ .,]+", series) if re.fullmatch(r"[A-Z0-9_]{2,}", token)]
        rows = [row for row in csv.DictReader(text.splitlines()) if (row.get("REF_AREA") or row.get("BORROWERS_CTY")) == area and plain_period(row.get("TIME_PERIOD", "")) == period and all(token in set(row.values()) for token in tokens)]
        values = [float(row["OBS_VALUE"]) for row in rows if row.get("OBS_VALUE") not in (None, "", "NaN")]
        if not values:
            return "the source's answer of today has no value for that area and period", text[:200].replace("\n", " / ")
        return ("the source's answer of today holds the same value" if any(abs(raw - value) <= SIX_DECIMALS + 1e-12 * abs(raw) for raw in values) else "the source's answer of today holds another value"), f"{area} {period} {values}"
    if kind == "imf":
        _kind, area, series, period, value, file_name = rule
        names = {"quarterly accounts": ("INDICATOR", "PRICE_TYPE", "S_ADJUSTMENT", "TYPE_OF_TRANSFORMATION"), "labor statistics": ("INDICATOR", "TYPE_OF_TRANSFORMATION", "FREQUENCY"), "WEO ": ("INDICATOR",), "Global Debt Database": ("INDICATOR",)}
        attributes = next((parts for beginning, parts in names.items() if file_name.startswith(beginning)), ())
        wanted = dict(zip(attributes, series.split(".")))
        values, current = [], {}
        for element in ElementTree.fromstring(text).iter():
            tag = element.tag.rsplit("}", 1)[-1]
            if tag == "Series":
                current = dict(element.attrib)
            elif tag == "Obs" and current.get("COUNTRY") == area and all(current.get(name) == part for name, part in wanted.items()) and plain_period(element.attrib.get("TIME_PERIOD", "")) == period:
                try:
                    values.append(float(element.attrib.get("OBS_VALUE", "")))
                except ValueError:
                    pass
        if not values:
            return "the source's answer of today has no value for that area, series and period", text[:200]
        return ("the source's answer of today holds the same value" if any(abs(raw - value) <= SIX_DECIMALS + 1e-12 * abs(raw) for raw in values) else "the source's answer of today holds another value"), f"{area} {series} {period} {values}"
    if kind == "dbnomics":
        _kind, series, period, value = rule
        docs = json.loads(text).get("series", {}).get("docs", [])
        values = [float(raw) for doc in docs if doc.get("series_code") == series for point, raw in zip(doc.get("period", []), doc.get("value", [])) if plain_period(str(point)) == period and isinstance(raw, (int, float))]
        if not values:
            return "the source's answer of today has no value for that series and period", text[:200]
        return ("the source's answer of today holds the same value" if abs(values[0] - value) <= SIX_DECIMALS + 1e-12 * abs(values[0]) else "the source's answer of today holds another value"), f"{series} {period} {values[0]!r}"
    if kind == "price":
        _kind, date, raw_record = rule
        on_disk = dict(part.split("=", 1) for part in raw_record.split(","))
        rows = [row for row in csv.DictReader(text.splitlines()) if row.get("date", "")[:10] == date]
        if not rows:
            return "the source's answer of today has no row of that date", "the answer begins: " + ("a table of prices" if text.startswith("date,") else "another text (not a table of prices)")
        names = ("close", "adjClose", "divCash", "splitFactor")
        equal = [name for name in names if abs(float(rows[0][name]) - float(on_disk[name])) <= SIX_DECIMALS + 1e-9 * abs(float(on_disk[name]))]
        differing = [name for name in names if name not in equal]
        return ("the source's answer of today holds the same four cells as the file on disk (close, adjClose, divCash, splitFactor)" if not differing else f"the source's answer of today differs from the file on disk in {differing}"), "the provider's values are not written here: its data may not be redistributed"
    return "this program has no rule for that answer", ""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--contact-file", required=True, help="the file with the contact text the SEC asks of automated clients; it is read here and passed to the gate, never printed")
    parser.add_argument("--run", action="store_true", help="without it nothing is asked: the program prints what it would ask")
    arguments = parser.parse_args(argv)
    spec = importlib.util.spec_from_file_location("price_collection", PROJECT / "General tools" / "price_collection.py")
    tool = importlib.util.module_from_spec(spec)
    sys.modules["price_collection"] = tool
    spec.loader.exec_module(tool)
    now = time.time()
    history = tool.request_history("Tiingo")
    symbols_of_this_month = set.intersection(*[{symbol.upper() for moment, symbol, _answered in history if tool.month_label(moment, offset) == tool.month_label(now, offset)} for offset in tool.PROVIDER_CLOCKS])
    left = tool.allowance(now, history, tool.LIMITS["Tiingo"])
    print(f"first price provider | symbols asked for this month on all three clocks {len(symbols_of_this_month)} | requests left this hour {left['requests this hour']} | in 24 hours {left['requests today']}")
    contact = Path(arguments.contact_file).read_text(encoding="utf-8").strip().split(" ", 1)[1]
    manifest = manifest_addresses()
    stamp = time.strftime("%Y-%m-%d %H.%M")
    with open(SAMPLE_FILE, encoding="utf-8", newline="") as handle:
        entries = list(csv.DictReader(handle, delimiter="\t"))
    answers, shared_files, made = [], {}, 0
    for entry in entries:
        plan = plan_for(entry, manifest, symbols_of_this_month, stamp)
        row = {"family": entry["family"], "key_of_the_entry": entry["key_of_the_entry"], "entry": entry["entry"] if entry["family"] != "price" else re.sub(r", traded price .*$", " (the provider's values are left out of this table)", entry["entry"]),
               "asked": "", "file_of_the_answer": "", "verdict": "", "what_the_answer_holds": ""}
        if plan is None or "skip" in plan:
            row["verdict"] = plan["skip"] if plan else "not asked again"
            answers.append(row)
            print(f"skip | {entry['family']} | {entry['key_of_the_entry']} | {row['verdict']}")
            continue
        row["asked"] = plan["address"]
        if not arguments.run:
            print(f"would ask | {entry['family']} | {entry['key_of_the_entry']} | {plan['address']}")
            answers.append(row)
            continue
        path = shared_files.get(plan["address"]) if plan.get("shared") else None
        if path is None:
            if made >= MAX_REQUESTS:
                row["verdict"] = "not asked: the limit of requests of this program was reached"
                answers.append(row)
                continue
            command = [sys.executable, "-I", "-B", str(GATE), "fetch", "--url", plan["address"], "--source", SOURCE_FOLDER, "--name", plan["name"], "--terms", plan["terms"], "--who", WHO, "--max-bytes", str(MAX_BYTES)]
            if "contact" in plan["options"]:
                command += ["--contact", contact]
            if "tiingo" in plan["options"]:
                if tool.allowance(time.time(), tool.request_history("Tiingo"), tool.LIMITS["Tiingo"])["requests this hour"] < 1:
                    row["verdict"] = "not asked: the hour's requests of the first price provider are used up by the tool's count"
                    answers.append(row)
                    continue
                command += ["--auth-header-file", str(TIINGO_HEADER_FILE), "--skip-size-request"]
            result = subprocess.run(command, capture_output=True, text=True, timeout=300)
            made += 1
            last = (result.stdout.strip().splitlines() or [""])[-1]
            time.sleep(PAUSE_SECONDS)
            if result.returncode != 0 or not last.startswith("accepted"):
                row["verdict"] = "the source did not give a file that the gate accepted"
                row["what_the_answer_holds"] = last[:200]
                answers.append(row)
                print(f"asked | {entry['family']} | {entry['key_of_the_entry']} | NOT ACCEPTED | {last[:160]}")
                continue
            path = DOWNLOADS / last.split(" | ")[1].strip()
            if plan.get("shared"):
                shared_files[plan["address"]] = path
        row["file_of_the_answer"] = str(path.relative_to(DOWNLOADS))
        try:
            row["verdict"], row["what_the_answer_holds"] = judge(plan["judge"], path)
        except (ValueError, KeyError, ElementTree.ParseError) as error:
            row["verdict"], row["what_the_answer_holds"] = "the answer could not be read by this program", f"{type(error).__name__}"
        answers.append(row)
        print(f"asked | {entry['family']} | {entry['key_of_the_entry']} | {row['verdict']}")
    if arguments.run:
        with open(ANSWERS_FILE, "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(answers[0]), delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(answers)
        verdicts: dict[str, int] = {}
        for row in answers:
            label = re.sub(r" in \[.*\]$", "", row["verdict"])
            verdicts[label] = verdicts.get(label, 0) + 1
        for label, count in sorted(verdicts.items(), key=lambda item: -item[1]):
            print(f"total | {label} | {count}")
        print(f"requests made {made} | answers written to {ANSWERS_FILE.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
