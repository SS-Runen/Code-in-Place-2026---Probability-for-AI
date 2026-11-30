#!/usr/bin/env python3
"""Which areas have a series in each economy data set: the lists are fetched as files and the presence of every home economy is computed by program.

Written by the AI (Claude Fable 5.2) on 2026-11-27 for the student's order of that day (decision record, entry 378): "Update the data catalogue. I permit you to attempt your own research to see if you can fill in missing data from current known data sources".
In the morning the AI had read these lists in the browser, copied the counts by hand and noted the presence of 36 areas only; an economy outside the 36 fell into a low tier as a lower bound. This program closes that gap.

Commands:
  fetch      for each reading of READINGS that is not on disk yet: one call of the download gate (`General tools/download_gate.py fetch`) to the interface of DBnomics,
             which answers with the list of codes of every dimension of the data set under the selection, and how many series each code has. One call at a time, a pause between calls.
             The files go to `Data downloads/DBnomics/` like every download; nothing else is written.
  presence   reads those files; maps each source's area codes to the project's codes of home economies; writes
             (1) a table of readings in the layout of the morning's table (one row per reading, with every home economy present), which `scope_of_collection.py --readings` reads,
             (2) a table with one row per area and one column per reading;
             prints, for the readings that the morning's table holds, the morning's count of areas beside the count from the file.

It reads no key and sends nothing but the address of the public interface. Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
DOWNLOADS = VARIANT / "Data downloads"
MORNING_TABLE = VARIANT / "Ad hoc" / "2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)" / "sources read on 2026-11-27 at DBnomics.tsv"
DATE_LABEL = "2026-11-27"
PAUSE_SECONDS = 1.5
MAX_JSON_BYTES = 20_000_000
AREA_DIMENSIONS = ("REF_AREA", "BORROWERS_CTY", "geo", "GEO", "LOCATION", "COUNTRY")
EURO_AREA_CODES = {"XM", "U2", "EMU"}  # and every code "EA" followed by up to two digits (EA, EA12, EA18, EA20, ...): the euro area in its membership of some date
OTHER_CODES = {"TWN": "TW", "EL": "GR", "UK": "GB", "XKX": "XK"}

# (id, family, what, provider, data set, selection, frequency as the morning's table words it, the one area if the data set has no area dimension)
READINGS = [
    ("R01", "prices", "consumer prices", "BIS", "WS_LONG_CPI", {"FREQ": ["M"]}, "month", ""),
    ("R02", "policy rate", "central bank policy rate", "BIS", "WS_CBPOL", {"FREQ": ["M"]}, "month", ""),
    ("R03", "exchange rate", "real effective exchange rate, broad basket", "BIS", "WS_EER", {"FREQ": ["M"], "EER_TYPE": ["R"], "EER_BASKET": ["B"]}, "month", ""),
    ("R04", "property prices", "residential property prices", "BIS", "WS_SPP", {"FREQ": ["Q"]}, "quarter", ""),
    ("R05", "government debt", "credit to general government", "BIS", "WS_TC", {"FREQ": ["Q"], "TC_BORROWERS": ["G"]}, "quarter", ""),
    ("R06", "private debt", "credit to the private non-financial sector", "BIS", "WS_TC", {"FREQ": ["Q"], "TC_BORROWERS": ["P"]}, "quarter", ""),
    ("R07", "household income", "real gross disposable income per person of households and NPISH", "OECD", "DSD_HHDASH@DF_HHDASH_INDIC", {"MEASURE": ["B6GS1M_R_POP"]}, "quarter and year", ""),
    ("R08", "consumer spending", "real consumption per person of households and NPISH", "OECD", "DSD_HHDASH@DF_HHDASH_INDIC", {"MEASURE": ["P3S1M_R_POP"]}, "quarter and year (frequency per area not read)", ""),
    ("R09", "output", "gross domestic product, chain-linked volume", "OECD", "DSD_NAMAIN1@DF_QNA", {"FREQ": ["Q"], "TRANSACTION": ["B1GQ"], "PRICE_BASE": ["LR"]}, "quarter", ""),
    ("R10", "output", "real gross domestic product", "IMF", "IFS", {"FREQ": ["Q"], "INDICATOR": ["NGDP_R_SA_XDC", "NGDP_R_XDC"]}, "quarter", ""),
    ("R11", "consumer spending", "real household consumption", "IMF", "IFS", {"FREQ": ["Q"], "INDICATOR": ["NCP_R_SA_XDC", "NCP_R_XDC"]}, "quarter", ""),
    ("R12", "wages", "average annual wages", "OECD", "DSD_EARNINGS@AV_AN_WAGE", {}, "year", ""),
    ("R13", "publication dates: output", "gross domestic product, volume, as the monthly edition of December 2025 published it", "OECD", "DSD_STES_REVISIONS@DF_STES_REVISIONS", {"MEASURE": ["B1GQ_Q"], "EDITION": ["202512"]}, "quarter", ""),
    ("R14", "publication dates: consumer spending", "final consumption expenditure of households, volume, edition of December 2025", "OECD", "DSD_STES_REVISIONS@DF_STES_REVISIONS", {"MEASURE": ["P3_S1M_Q"], "EDITION": ["202512"]}, "quarter", ""),
    ("R15", "publication dates: prices", "consumer prices, edition of June 2010", "OECD", "DSD_STES_REVISIONS@DF_STES_REVISIONS", {"MEASURE": ["CP"], "EDITION": ["201006"]}, "month", ""),
    ("R16", "publication dates: wages", "hourly earnings, edition of December 2025", "OECD", "DSD_STES_REVISIONS@DF_STES_REVISIONS", {"MEASURE": ["H_EARN"], "EDITION": ["202512"]}, "quarter", ""),
    ("R17", "household income", "per capita disposable income nationwide, accumulated within the year", "NBS", "Q_A0501", {}, "quarter", "CN"),
    ("R18", "household income", "key indicators of households, among them real gross disposable income per head", "Eurostat", "nasq_10_ki", {}, "quarter", ""),
    ("R19", "exchange rate", "exchange rate against the U.S. dollar", "BIS", "WS_XRU", {"FREQ": ["M"]}, "month", ""),
    ("R20", "household income", "gross disposable income of households and NPISH in the quarterly accounts by sector", "Eurostat", "nasq_10_nf_tr", {"na_item": ["B6G"], "sector": ["S14_S15"]}, "quarter", ""),
    ("R21", "output", "gross domestic product in the quarterly accounts", "Eurostat", "namq_10_gdp", {"na_item": ["B1GQ"]}, "quarter", ""),
    ("R22", "prices", "consumer price index", "IMF", "IFS", {"FREQ": ["M"], "INDICATOR": ["PCPI_IX"]}, "month", ""),
    ("R23", "exchange rate", "exchange rate against the U.S. dollar, period average", "IMF", "IFS", {"FREQ": ["M"], "INDICATOR": ["ENDA_XDC_USD_RATE"]}, "month", ""),
    ("R24", "policy rate", "central bank policy rate", "IMF", "IFS", {"FREQ": ["M"], "INDICATOR": ["FPOLM_PA"]}, "month", ""),
    ("R25", "debt service", "debt service ratio of the private non-financial sector", "BIS", "WS_DSR", {"FREQ": ["Q"], "DSR_BORROWERS": ["P"]}, "quarter", ""),
    ("R26", "unemployment", "unemployment rate", "IMF", "IFS", {"FREQ": ["Q"], "INDICATOR": ["LUR_PT"]}, "quarter", ""),
]


def tool(name: str):
    path = VARIANT / "General tools" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"general_tools_{name}", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def selection_text(selection: dict[str, list[str]]) -> str:
    return ", ".join(f"{name}={' or '.join(values)}" for name, values in selection.items()) or "all series"


def file_name(reading: tuple) -> str:
    """The name under which the gate stores the answer for a reading: only letters, digits, space, dot, dash, underscore and brackets."""
    identifier, _family, _what, provider, dataset, selection, _frequency, _area = reading
    parts = " ".join(f"{name}_{'-'.join(values)}" for name, values in selection.items())
    cleaned = "".join(character if character.isalnum() or character in " ._()-" else "_" for character in f"series facets {identifier} {provider} {dataset} {parts}".strip())
    return f"{cleaned} ({DATE_LABEL}).json"


def address(reading: tuple) -> str:
    _identifier, _family, _what, provider, dataset, selection, _frequency, _area = reading
    query = {"facets": "1", "limit": "1", "observations": "0"}
    if selection:
        query["dimensions"] = json.dumps(selection, separators=(",", ":"))
    return f"https://api.db.nomics.world/v22/series/{provider}/{urllib.parse.quote(dataset, safe='')}?{urllib.parse.urlencode(query)}"


def command_fetch(arguments: argparse.Namespace) -> int:
    worst = 0
    for reading in READINGS:
        target = DOWNLOADS / "DBnomics" / file_name(reading)
        if target.exists():
            print(f"on disk | {reading[0]} | {target.name}")
            continue
        command = [sys.executable, "-I", "-B", str(VARIANT / "General tools" / "download_gate.py"), "fetch", "--url", address(reading), "--source", "DBnomics", "--name", target.name,
                   "--terms", "DBnomics: open data platform; terms not yet read", "--who", "AI (Claude Fable 5.2), area lists for the economy tiers", "--max-bytes", str(MAX_JSON_BYTES)]
        result = subprocess.run(command, capture_output=True, text=True, timeout=180)
        last = [line for line in result.stdout.strip().split("\n") if line][-1:] or [result.stderr.strip()[-200:]]
        print(f"fetch | {reading[0]} | exit {result.returncode} | {last[0][:200]}")
        worst = max(worst, result.returncode)
        time.sleep(PAUSE_SECONDS)
    return worst


def area_codes(path: Path) -> tuple[str, dict[str, int], int, str]:
    """Return (name of the area dimension, {code: series}, series found, date the data set was indexed) from one fetched file."""
    if path.stat().st_size > MAX_JSON_BYTES:
        raise ValueError(f"{path.name} is larger than MAX_JSON_BYTES")
    data = json.loads(path.read_text(encoding="utf-8"))
    facets = data.get("series_dimensions_facets") or {}
    found = int(data.get("series", {}).get("num_found", 0))
    indexed = str(data.get("dataset", {}).get("indexed_at", ""))[:10]
    for name in AREA_DIMENSIONS:
        if name in facets:
            return name, {entry["code"]: int(entry["count"]) for entry in facets[name]}, found, indexed
    return "", {}, found, indexed


def project_code(code: str, iso2: set[str], iso3_to_iso2: dict[str, str]) -> str:
    """The project's code of a home economy for a source's area code; "" for a group of countries or an unknown code."""
    if code in EURO_AREA_CODES or (code.startswith("EA") and code[2:].isdigit() and len(code) <= 4) or code == "EA":
        return "XM"
    if code in OTHER_CODES:
        return OTHER_CODES[code]
    if code in iso2 or code == "TW":
        return code
    return iso3_to_iso2.get(code, "")


def command_presence(arguments: argparse.Namespace) -> int:
    economy = tool("economy_files")
    countries = economy.world_bank_countries(DOWNLOADS / "World Bank" / "countries.json")
    iso2 = set(countries)
    iso3_to_iso2 = {entry["iso3"]: code for code, entry in countries.items()}
    morning = {}
    with open(MORNING_TABLE, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            morning[row["reading"]] = row
    reading_rows, by_area = [], {}
    for reading in READINGS:
        identifier, family, what, provider, dataset, selection, frequency, single_area = reading
        path = DOWNLOADS / "DBnomics" / file_name(reading)
        if not path.is_file():
            print(f"reading | {identifier} | file not on disk | {path.name}")
            continue
        dimension, codes, found, indexed = area_codes(path)
        if single_area:
            present, count, unmapped = ({single_area} if found else set()), (1 if found else 0), []
        else:
            mapped = {code: project_code(code, iso2, iso3_to_iso2) for code in codes}
            present, count, unmapped = {value for value in mapped.values() if value}, len(codes), sorted(code for code, value in mapped.items() if not value)
        for area in present:
            by_area.setdefault(area, {})[identifier] = "yes"
        earlier = morning.get(identifier, {}).get("areas_with_series", "")
        print(f"reading | {identifier} | {provider}/{dataset} | {selection_text(selection)} | series | {found} | area dimension | {dimension or '(none)'} | codes | {count} | counted in the morning | {earlier or '-'} | {'equal' if earlier and int(earlier) == count else ('DIFFERENT' if earlier else 'new reading')} | home economies | {len(present)} | codes not mapped | {' '.join(unmapped)[:160]}")
        reading_rows.append({"reading": identifier, "family": family, "what": what, "source_dataset": f"{provider}/{dataset}", "selection": selection_text(selection), "frequency": frequency, "areas_with_series": count,
                             "key_areas_present": " ".join(sorted(present)), "note": f"from the file {path.name}; the data set was indexed by DBnomics on {indexed or 'a date the file does not give'}; codes of groups of countries are not mapped"})
    for path, columns, rows in (
        (HERE / "sources read by program (all areas).tsv", list(reading_rows[0]), reading_rows),
        (HERE / "areas by reading.tsv", ["area", "name", "readings_present"] + [row["reading"] for row in reading_rows],
         [{"area": area, "name": countries.get(area, {}).get("name") or {"XM": "euro area", "TW": "Taiwan"}.get(area, ""), "readings_present": len(marks), **marks} for area, marks in sorted(by_area.items())]),
    ):
        if path.exists() and not arguments.overwrite:
            print(f"refused | the table exists; pass --overwrite to replace it | {path.name}")
            return 2
        with open(path, "w" if arguments.overwrite else "x", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns, delimiter="\t", lineterminator="\n", restval="")
            writer.writeheader()
            writer.writerows(rows)
        print(f"table | {path.name} | rows {len(rows)}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("fetch")
    presence = commands.add_parser("presence")
    presence.add_argument("--overwrite", action="store_true", help="replace this command's own tables")
    arguments = parser.parse_args()
    return {"fetch": command_fetch, "presence": command_presence}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main())
