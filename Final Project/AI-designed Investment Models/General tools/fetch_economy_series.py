#!/usr/bin/env python3
"""Fetches series of economy measures through the download gate: stage 12 of `Data collection pipeline.md` as a program.

Written by the AI (Claude Fable 5.2) on 2026-11-27 under the student's permission of 15:03 (decision record, entry 387): "I permit you to use a scripted fetch to fill in any jurisdiction data."
FETCHES is the list of what to fetch: a name, the source (the folder under `Data downloads/`), the address, and the file name. To fetch more, add a line; the program fetches only what is not on disk yet.
Every fetch is one call of `General tools/download_gate.py fetch` (the gate reads the size first, screens the file, writes the manifest row and the hash), one at a time, with a pause between calls.
No key is needed for these sources and none is sent. Nothing is overwritten and nothing is deleted.

Commands:
  list     prints the list with what is on disk; for the selections of PAGED (publication-date editions, added 2026-11-27) the pages on disk and, once the first page is on disk, the pages needed
  fetch    fetches what is missing; --only <text> limits it to the lines whose name holds the text; --max <n> to at most n fetches
The files are read with `General tools/economy_files.py` (functions dbnomics_series and sdmx_series).
Output: one labelled line per fetch.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
DOWNLOADS = PROJECT / "Data downloads"
DATE = "2026-11-27"
PAUSE_SECONDS = 3.0
PAGE = 50


def dbnomics(provider: str, dataset: str, selection: dict, series: int, label: str) -> list[tuple[str, str, str, str]]:
    """The fetches of every series of one selection of a DBnomics data set with its observations, PAGE series a call."""
    query = {"observations": "1", "limit": str(PAGE)}
    if selection:
        query["dimensions"] = json.dumps(selection, separators=(",", ":"))
    base = f"https://api.db.nomics.world/v22/series/{provider}/{urllib.parse.quote(dataset, safe='')}?{urllib.parse.urlencode(query)}"
    pages = (series + PAGE - 1) // PAGE
    return [(f"{label}, page {page + 1} of {pages}", "DBnomics", f"{base}&offset={page * PAGE}", f"series values {label} page {page + 1} of {pages} ({DATE}).json") for page in range(pages)]


FETCHES: list[tuple[str, str, str, str]] = [
    ("IMF quarterly accounts, China, Malaysia, Russian Federation: GDP and household consumption", "IMF",
     "https://api.imf.org/external/sdmx/2.1/data/IMF.STA,QNEA,7.0.0/CHN+MYS+RUS.B1GQ+P3_S14.*.*.*.Q", f"quarterly accounts CHN MYS RUS GDP and household consumption ({DATE}).xml"),
] + dbnomics("OECD", "DSD_HHDASH@DF_HHDASH_INDIC", {"MEASURE": ["B6GS1M_R_POP"]}, 50, "OECD household dashboard real gross disposable income per person") \
  + dbnomics("IMF", "IFS", {"FREQ": ["Q"], "INDICATOR": ["NGDP_R_SA_XDC", "NGDP_R_XDC"]}, 71, "IMF IFS real GDP by the quarter") \
  + dbnomics("IMF", "IFS", {"FREQ": ["Q"], "INDICATOR": ["NCP_R_SA_XDC", "NCP_R_XDC"]}, 62, "IMF IFS real household consumption by the quarter")


def bis(dataflow: str, version: str, key: str, name: str, file_name: str) -> tuple[str, str, str, str]:
    """One fetch from the BIS's own interface, as comma-separated text (the form of the BIS files that are on disk since 2026-11-25)."""
    return (name, "BIS", f"https://stats.bis.org/api/v2/data/dataflow/BIS/{dataflow}/{version}/{key}?format=csv", file_name)


def bls(series: str, first_year: int, last_year: int, what: str) -> tuple[str, str, str, str]:
    """One fetch from the public interface of the U.S. Bureau of Labor Statistics that needs no key (at most ten years a request)."""
    return (f"BLS {what}, series {series}, {first_year} to {last_year}", "BLS", f"https://api.bls.gov/publicAPI/v1/timeseries/data/{series}?startyear={first_year}&endyear={last_year}", f"series {series} {first_year} to {last_year} ({DATE}).json")


# Added 2026-11-27 under the student's permission of 16:25 (decision record, entry 398: "all remaining economy series"). What each line is for is said in `Measures register.tsv` (rows E01 to E07)
# and in `Collection coverage.md`, section 2 (prices, policy rate and exchange rate by the month are what tier A asks of an economy besides debt, income, output and spending).
FETCHES += [
    bis("WS_LONG_CPI", "1.0", "M..628", "BIS consumer prices by the month, index, all areas", f"consumer prices by the month index all areas ({DATE}).csv"),
    bis("WS_CBPOL", "1.0", "M.", "BIS central bank policy rates by the month, all areas", f"policy rates by the month all areas ({DATE}).csv"),
    bis("WS_XRU", "1.0", "M...A", "BIS exchange rates against the U.S. dollar by the month, average of the month, all areas", f"exchange rates by the month average all areas ({DATE}).csv"),
    bis("WS_XRU", "1.0", "M...E", "BIS exchange rates against the U.S. dollar by the month, end of the month, all areas", f"exchange rates by the month end of month all areas ({DATE}).csv"),
    ("BEA national accounts by the quarter, all series (among them the three U.S. candidates for private GDP generation, E05)", "BEA", "https://apps.bea.gov/national/Release/TXT/NipaDataQ.txt", "NipaDataQ.txt"),
    # The two earnings series of E07. The BLS's own interface hands out only the newest three years to a plain request (a range of years needs a request with a body, which the gate does not send):
    # the one file fetched from it at 16:38 on 2026-11-27 is named "2010 to 2019" and holds 2024 to 2026; it is kept and described in `File index.md`. So the series are asked of DBnomics by their codes.
    ("BLS median usual weekly earnings (E07), series LEU0252881500, as DBnomics holds it", "DBnomics", "https://api.db.nomics.world/v22/series/BLS/le/LEU0252881500?observations=1", f"series values BLS le LEU0252881500 ({DATE}).json"),
    ("BLS second earnings series of the register (E07), series LEU0262881500, as DBnomics holds it", "DBnomics", "https://api.db.nomics.world/v22/series/BLS/le/LEU0262881500?observations=1", f"series values BLS le LEU0262881500 ({DATE}).json"),
] + dbnomics("Eurostat", "nasq_10_nf_tr", {"na_item": ["B6G"], "sector": ["S14_S15"], "direct": ["RECV"]}, 84, "Eurostat gross disposable income of households and NPISH by the quarter") \
  + dbnomics("NBS", "Q_A0501", {}, 12, "NBS China disposable income per person by the quarter") \
  + dbnomics("OECD", "DSD_EARNINGS@AV_AN_WAGE", {}, 121, "OECD average annual wages") \
  + dbnomics("OECD", "DSD_NAMAIN1@DF_QNA", {"FREQ": ["Q"], "TRANSACTION": ["B1GQ"], "PRICE_BASE": ["LR"]}, 163, "OECD quarterly accounts GDP chain-linked volume") \
  + dbnomics("OECD", "DSD_HHDASH@DF_HHDASH_INDIC", {"MEASURE": ["P3S1M_R_POP"]}, 84, "OECD household dashboard real consumption per person")

# Added 2026-11-30 under the student's permission of 09:25 (decision record, entry 411): the IMF's own interface for programs (the data sets of the data portal data.imf.org), all areas in one file each.
# They give the IMF's columns of E01 and E02, which had no file (the IMF's DataMapper refuses the gate, SOURCES.md S040), and quarterly accounts that are newer than the copy of the IMF's statistics at DBnomics.
# The date in a name is the day of the fetch, written out, because the files were fetched on another day than the lines above.
IMF_DATA = "https://api.imf.org/external/sdmx/2.1/data"
FETCHES += [
    ("IMF World Economic Outlook: general government gross debt as a share of GDP, all areas, by the year (the IMF's column of E01)", "IMF", f"{IMF_DATA}/IMF.RES,WEO,9.0.0/*.GGXWDG_NGDP.A",
     "WEO general government gross debt as a share of GDP, all areas, by the year (2026-11-30).xml"),
    ("IMF Global Debt Database: all series, all areas, by the year (the IMF's column of E02 among them)", "IMF", f"{IMF_DATA}/IMF.FAD,GDD,2.0.0/*.*.A", "Global Debt Database, all series, all areas, by the year (2026-11-30).xml"),
    ("IMF national economic accounts by the quarter: GDP and household consumption, all areas", "IMF", f"{IMF_DATA}/IMF.STA,QNEA,7.0.0/*.B1GQ+P3_S14.*.*.*.Q", "quarterly accounts, all areas, GDP and household consumption (2026-11-30).xml"),
    ("IMF national economic accounts by the quarter: private consumption and compensation of employees, all areas", "IMF", f"{IMF_DATA}/IMF.STA,QNEA,7.0.0/*.P3_S1M+P3_PS+P3+D1.*.*.*.Q",
     "quarterly accounts, all areas, private consumption and compensation of employees (2026-11-30).xml"),
    ("IMF labor statistics: wage rates and unemployment rate, all areas from 2009", "IMF", f"{IMF_DATA}/IMF.STA,LS,9.0.0/*.WR+U.IX+PT.*?startPeriod=2009", "labor statistics, wage rates and unemployment rate, all areas from 2009 (2026-11-30).xml"),
    ("IMF consumer price index, all items, all areas, by the month from 2009 (read by the scan of 2026-11-30; the table of measures takes consumer prices from the BIS)", "IMF", f"{IMF_DATA}/IMF.STA,CPI,5.0.0/*.CPI._T.IX.M?startPeriod=2009-01",
     "consumer price index, all items, all areas, by the month from 2009 (2026-11-30).xml"),
]

# Added 2026-11-30 (decision record, entries 417 and 422): government debt by the quarter for economies without the BIS's series, from the World Bank's quarterly public sector debt (its interface, source 20).
FETCHES += [("World Bank quarterly public sector debt: gross debt of general government as a share of GDP, all areas, by the quarter 2010 to 2025", "World Bank",
             "https://api.worldbank.org/v2/country/all/indicator/DP.DOD.DECT.CR.GG.Z1?source=20&format=json&per_page=30000&date=2010Q1:2025Q4",
             "quarterly public sector debt, general government gross debt as a share of GDP, all areas, by the quarter (2026-11-30).json")]

# Publication-date editions (what a statistics office had published by a given month): the OECD's data set of monthly editions, as DBnomics holds it. One selection per year of editions, because a single
# selection of all 192 editions holds more series than a paged interface is sure to hand out. Only the covered economies that the data set lists (codes of three letters; four codes for the euro area,
# whose membership changed). The number of pages of a selection is read from its first page.
EDITION_AREAS = ["USA", "CAN", "GBR", "JPN", "AUS", "IRL", "DEU", "GRC", "NLD", "FRA", "EA11", "EA18", "EA19", "EA20", "CHL", "ESP", "SWE", "BEL", "ITA", "DNK", "FIN", "NOR", "HUN", "CZE", "ISR", "BRA", "CHE", "MEX", "LUX",
                 "IND", "KOR", "ZAF", "COL", "IDN", "NZL", "TUR", "CHN", "RUS"]
PAGED: list[tuple[str, str, str, dict]] = [
    (f"OECD publication-date editions of {year} GDP volume household consumption volume consumer prices", "OECD", "DSD_STES_REVISIONS@DF_STES_REVISIONS",
     {"MEASURE": ["B1GQ_Q", "P3_S1M_Q", "CP"], "EDITION": [f"{year}{month:02d}" for month in range(1, 13)], "REF_AREA": EDITION_AREAS}) for year in range(2010, 2026)]
# Added 2026-11-30 at the student's order of 10:14 (decision record, entry 417): household income by the quarter from the OECD's quarterly accounts by institutional sector, which hold it for South Korea, Mexico and Colombia
# (`Data source catalogue.md`, section 16.5). A narrow selection: one item (gross disposable income, B6G) of one sector (households and non-profit institutions serving them, S1M), by the quarter.
PAGED += [("OECD quarterly accounts by sector gross disposable income of households and NPISH", "OECD", "DSD_NASEC1@DF_QSA", {"FREQ": ["Q"], "SECTOR": ["S1M"], "TRANSACTION": ["B6G"]})]
MAX_PAGES_OF_A_SELECTION = 200


def paged_address(provider: str, dataset: str, selection: dict, page: int) -> str:
    query = {"observations": "1", "limit": str(PAGE), "dimensions": json.dumps(selection, separators=(",", ":"))}
    return f"https://api.db.nomics.world/v22/series/{provider}/{urllib.parse.quote(dataset, safe='')}?{urllib.parse.urlencode(query)}&offset={page * PAGE}"


def pages_of(series_found: int, page_size: int = PAGE) -> int:
    """Pages a selection needs. Pure."""
    return max(1, (series_found + page_size - 1) // page_size)


def series_found(path: Path) -> int | None:
    """The number of series a selection holds, as a fetched page of it states; None if the file does not say."""
    try:
        with open(path, encoding="utf-8") as handle:
            found = json.load(handle).get("series", {}).get("num_found")
    except (OSError, ValueError):
        return None
    return found if isinstance(found, int) else None


def page_on_disk(label: str, page: int) -> Path | None:
    found = sorted((DOWNLOADS / "DBnomics").glob(f"series values {safe(label)} page {page + 1} (*).json"))
    return found[0] if found else None


def safe(name: str) -> str:
    """The name as the gate stores it."""
    return "".join(character if character.isalnum() or character in " ._()-" else "_" for character in name).strip(" .")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list")
    fetch = commands.add_parser("fetch")
    fetch.add_argument("--only", default="", help="fetch only the lines whose name holds this text")
    fetch.add_argument("--max", type=int, default=50, help="at most this many fetches in one run")
    arguments = parser.parse_args(argv)
    done = worst = 0
    for name, source, address, file_name in FETCHES:
        target = DOWNLOADS / source / safe(file_name)
        if arguments.command == "list" or target.exists():
            print(f"{'on disk' if target.exists() else 'missing'} | {source} | {name} | {target.name}")
            continue
        if arguments.only not in name or done >= arguments.max:
            continue
        command = [sys.executable, "-I", "-B", str(PROJECT / "General tools" / "download_gate.py"), "fetch", "--url", address, "--source", source, "--name", target.name,
                   "--terms", "not yet read", "--who", "AI (Claude Fable 5.2), scripted fetch of economy series (decision record, entries 387 and 398)", "--max-bytes", str(150 * 1024 * 1024)]
        result = subprocess.run(command, capture_output=True, text=True, timeout=900)
        last = [line for line in result.stdout.strip().split("\n") if line][-1:] or [result.stderr.strip()[-200:]]
        print(f"fetch | exit {result.returncode} | {name} | {last[0][:160]}", flush=True)
        done += 1
        worst = max(worst, result.returncode)
        time.sleep(PAUSE_SECONDS)
    for label, provider, dataset, selection in PAGED:
        pages, failures = None, 0
        for page in range(MAX_PAGES_OF_A_SELECTION):
            if pages is not None and page >= pages:
                break
            target = page_on_disk(label, page)
            if target is None:
                if arguments.command == "list" or arguments.only not in label or done >= arguments.max or (PROJECT / "Data downloads" / "STOP economy fetch").exists():
                    break
                name = safe(f"series values {label} page {page + 1} ({time.strftime('%Y-%m-%d')}).json")
                command = [sys.executable, "-I", "-B", str(PROJECT / "General tools" / "download_gate.py"), "fetch", "--url", paged_address(provider, dataset, selection, page), "--source", "DBnomics", "--name", name,
                           "--terms", "not yet read", "--who", "AI (Claude Fable 5.2), scripted fetch of economy series (decision record, entry 398)", "--max-bytes", str(150 * 1024 * 1024)]
                result = subprocess.run(command, capture_output=True, text=True, timeout=900)
                last = [line for line in result.stdout.strip().split("\n") if line][-1:] or [result.stderr.strip()[-200:]]
                print(f"fetch | exit {result.returncode} | {label}, page {page + 1}{'' if pages is None else f' of {pages}'} | {last[0][:160]}", flush=True)
                done += 1
                worst = max(worst, result.returncode)
                time.sleep(PAUSE_SECONDS)
                target = page_on_disk(label, page)
                if target is None:
                    failures += 1
                    break
            if pages is None:
                found = series_found(target)
                if found is None:
                    print(f"stopped | {label} | the first page does not state the number of series")
                    break
                pages = pages_of(found)
        first = page_on_disk(label, 0)
        on_disk = sum(1 for page in range(pages or 0) if page_on_disk(label, page) is not None)
        print(f"{'complete' if pages and on_disk == pages else 'incomplete'} | DBnomics | {label} | pages on disk {on_disk} of {pages if pages else 'not known yet'} | series in the selection {series_found(first) if first else 'not known yet'}")
    return worst


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
