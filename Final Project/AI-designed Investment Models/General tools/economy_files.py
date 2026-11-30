#!/usr/bin/env python3
"""Readers of the downloaded economy files: the one place that knows the format of each file.

Written by the AI (Claude Fable 5.2) on 2026-11-27 at the student's order of 09:40 (decision record, entry 368): a pipeline with
software for the economy side, without a second copy of functions that exist. Until now each check script and each one-off script
read these files with its own lines (`Checks/check_measures_catalogue.py`, `Checks/check_rulings_follow_up.py`,
`Checks/check_stage4_sources.py`, `Ad hoc/2026-11-27 Extraction check preparation and jurisdiction scan/economy_coverage.py`).
New code reads them through this module; the older scripts are left as they were run.

Files it reads, all under `Data downloads/` and never changed:
  World Bank/countries.json and World Bank/data <indicator> 1990-2025.json     yearly values per country
  BIS/total credit_ *.csv, BIS/debt service ratio_ *.csv                        quarterly values per country, percent of GDP or of income
  BIS/exchange rates annual average all areas.csv                               yearly values per area
  BEA/NipaDataM.txt and BEA/SeriesRegister.txt                                  monthly accounts of the United States
  Kenneth French data library/F-F_Research_Data_Factors_CSV.zip                 monthly returns of the U.S. market
  PSA/*.xlsx (added 2026-11-27, decision record, entry 378)                     yearly accounts of the Philippines at current prices, 2000 to 2025,
                                                                                downloaded by the student from the Philippine Statistics Authority;
                                                                                read with the Excel reader below (standard library only)

Every function reads its file as a stream, returns plain values, changes nothing and prints nothing. Periods are written
"2010" (a year), "2010-Q1" (a quarter) and "2010-01" (a month).

Command line:
  python -I -B economy_files.py summary [--downloads <folder>]     for each file: areas or series, periods, first and last period
Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree

PROJECT = Path(__file__).resolve().parent.parent
DEFAULT_DOWNLOADS = PROJECT / "Data downloads"
MAX_ROWS = 5_000_000
MAX_JSON_BYTES = 60_000_000
MAX_ZIP_MEMBER_BYTES = 5_000_000
MAX_XLSX_MEMBER_BYTES = 20_000_000
MAX_XLSX_CELLS = 1_000_000
XLSX_MAIN = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
XLSX_DOCUMENT_RELATIONSHIPS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
XLSX_PACKAGE_RELATIONSHIPS = "{http://schemas.openxmlformats.org/package/2006/relationships}"
WORLD_BANK_INDICATORS = {
    "NY.GDP.MKTP.KD": "GDP (constant 2015 US$)", "NY.GDP.MKTP.KD.ZG": "GDP growth (annual %)", "NY.GDP.PCAP.KD": "GDP per capita (constant 2015 US$)",
    "NY.GNP.PCAP.KD": "GNI per capita (constant 2015 US$)", "NY.ADJ.NNTY.PC.KD": "Adjusted net national income per capita (constant 2015 US$)",
    "NE.CON.PRVT.KD": "Households and NPISHs final consumption expenditure (constant 2015 US$)", "NE.CON.PRVT.PC.KD": "Households and NPISHs final consumption expenditure per capita (constant 2015 US$)",
    "NE.CON.GOVT.ZS": "General government final consumption expenditure (% of GDP)", "GC.DOD.TOTL.GD.ZS": "Central government debt, total (% of GDP)",
    "FS.AST.PRVT.GD.ZS": "Domestic credit to private sector (% of GDP)", "FP.CPI.TOTL.ZG": "Inflation, consumer prices (annual %)",
    "SL.UEM.TOTL.ZS": "Unemployment, total (% of total labor force), modeled ILO estimate", "FR.INR.RINR": "Real interest rate (%)",
    "PA.NUS.FCRF": "Official exchange rate (local currency per US$, period average)",
}
BIS_FILES = {
    "credit to general government": ("BIS/total credit_ general government nominal_ all countries.csv", "BORROWERS_CTY"),
    "credit to the private non-financial sector": ("BIS/total credit_ private non-financial_ all countries.csv", "BORROWERS_CTY"),
    "credit to households": ("BIS/total credit_ households_ all countries.csv", "BORROWERS_CTY"),
    "credit to non-financial corporations": ("BIS/total credit_ non-financial corporations_ all countries.csv", "BORROWERS_CTY"),
    "debt service ratio of the private non-financial sector": ("BIS/debt service ratio_ private non-financial_ all countries.csv", "BORROWERS_CTY"),
    "exchange rate against the U.S. dollar, yearly average": ("BIS/exchange rates annual average all areas.csv", "REF_AREA"),
}
PSA_YEARLY_TABLES = {
    "GDP and expenditure": ("PSA/Consolidated Accounts I - Gross Domestic Product and Expenditure_1.xlsx", "CA I"),
    "national disposable income and its use": ("PSA/Consolidated Accounts II - National Disposable Income and Its Use_1.xlsx", "CA II"),
    "gross accumulation": ("PSA/Consolidated Accounts III - Gross Accumulation_3.xlsx", "CA III"),
    "external transactions": ("PSA/Consolidated Accounts IV - External Transactions_1.xlsx", "CA IV"),
    "income and outlay of non-financial corporations": ("PSA/Income and Outlay Account in Non-financial Corporations_1.xlsx", "NFIN IO"),
    "income and outlay of financial corporations": ("PSA/Income and Outlay Account in Financial Corporations_1.xlsx", "FIN IO"),
    "income and outlay of general government": ("PSA/Income and Outlay Account in General Government_1.xlsx", "GG IO"),
    "income and outlay of households including NPISHs": ("PSA/Income and Outlay Account in Households including NPISHs_1.xlsx", "HH IO"),
    "taxes": ("PSA/Taxes on Production and Imports_ and Taxes on Income and Wealth_1.xlsx", "TAX"),
    "derived indicators": ("PSA/Indicators Derived from the Consolidated Accounts and Income and Outlay Accounts of the Philippines_1.xlsx", "Derived"),
}
PSA_FACTOR_SHARES = ("PSA/Factor Shares by Institutional Sectors_1.xlsx", ("FS I", "FS II", "FS III"))


def world_bank_file(downloads: Path, indicator: str) -> Path:
    """Return the path of the downloaded file of one World Bank indicator."""
    return Path(downloads) / "World Bank" / f"data {indicator} 1990-2025.json"


def read_json(path: Path) -> object:
    """Return the content of a JSON file; a file above MAX_JSON_BYTES is refused."""
    if Path(path).stat().st_size > MAX_JSON_BYTES:
        raise ValueError(f"the file is larger than MAX_JSON_BYTES: {path}")
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def world_bank_countries(path: Path) -> dict[str, dict]:
    """Return {two-letter code: {"iso3", "name", "region", "income"}} for the countries and territories of the World Bank's list; groups of countries are left out."""
    payload = read_json(path)
    result = {}
    for entry in payload[1]:
        region = entry.get("region", {}).get("value", "").strip()
        if region == "Aggregates":
            continue
        result[entry["iso2Code"]] = {"iso3": entry["id"], "name": entry["name"], "region": region, "income": entry.get("incomeLevel", {}).get("value", "").strip()}
    return result


def world_bank_values(path: Path) -> dict[str, dict[str, float]]:
    """Return {three-letter code: {year: value}} for one indicator file; a year without a value is left out."""
    payload = read_json(path)
    values: dict[str, dict[str, float]] = {}
    for row in payload[1] or []:
        if row.get("value") is None:
            continue
        values.setdefault(row.get("countryiso3code", ""), {})[str(row["date"])] = float(row["value"])
    return values


def bis_values(path: Path, area_column: str) -> dict[str, dict[str, float]]:
    """Return {area: {period: value}} for one BIS file that holds one series per area.

    Raises ValueError if the file gives two different values for one area and period: it then holds several series per area, and a caller has to choose among them before using this function."""
    values: dict[str, dict[str, float]] = {}
    with open(path, encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle)):
            if number > MAX_ROWS:
                raise ValueError("the file has more rows than MAX_ROWS")
            text = row.get("OBS_VALUE", "")
            if text in ("", "NaN"):
                continue
            area, period, value = row.get(area_column, ""), row.get("TIME_PERIOD", ""), float(text)
            earlier = values.setdefault(area, {}).get(period)
            if earlier is not None and earlier != value:
                raise ValueError(f"two values for {area} {period} in {path}: the file holds more than one series per area")
            values[area][period] = value
    return values


def bea_monthly_values(path: Path, series_codes: set[str]) -> dict[str, dict[str, float]]:
    """Return {series code: {"YYYY-MM": value}} for the series asked, from the BEA's monthly flat file (lines "code,1967M01,"22,068"")."""
    values: dict[str, dict[str, float]] = {code: {} for code in series_codes}
    with open(path, encoding="utf-8", newline="") as handle:
        for number, cells in enumerate(csv.reader(handle)):
            if number > MAX_ROWS:
                raise ValueError("the file has more rows than MAX_ROWS")
            if len(cells) != 3 or cells[0] not in values:
                continue
            period = cells[1]
            if len(period) != 7 or period[4] != "M":
                continue
            values[cells[0]][f"{period[:4]}-{period[5:]}"] = float(cells[2].replace(",", ""))
    return values


def bea_series_labels(path: Path, series_codes: set[str]) -> dict[str, dict]:
    """Return {series code: {"label", "metric", "calculation"}} from the BEA's register of series, for the codes asked."""
    labels = {}
    with open(path, encoding="utf-8", newline="") as handle:
        for number, cells in enumerate(csv.reader(handle)):
            if number > MAX_ROWS:
                raise ValueError("the file has more rows than MAX_ROWS")
            if len(cells) >= 4 and cells[0] in series_codes:
                labels[cells[0]] = {"label": cells[1], "metric": cells[2], "calculation": cells[3]}
    return labels


def french_monthly_factors(zip_path: Path) -> dict[str, dict[str, float]]:
    """Return {"YYYY-MM": {"Mkt-RF", "SMB", "HML", "RF"}} in percent a month from Kenneth French's file; the yearly block below the monthly one is not read."""
    with zipfile.ZipFile(zip_path) as archive:
        names = [name for name in archive.namelist() if name.lower().endswith(".csv")]
        if len(names) != 1:
            raise ValueError("the archive does not hold exactly one CSV file")
        if archive.getinfo(names[0]).file_size > MAX_ZIP_MEMBER_BYTES:
            raise ValueError("the CSV in the archive is larger than MAX_ZIP_MEMBER_BYTES")
        text = archive.read(names[0]).decode("latin-1")
    factors: dict[str, dict[str, float]] = {}
    header = None
    for line in io.StringIO(text):
        cells = [cell.strip() for cell in line.strip().split(",")]
        if header is None:
            if len(cells) >= 5 and cells[0] == "" and cells[1] == "Mkt-RF":
                header = cells[1:]
            continue
        if len(cells) != len(header) + 1 or len(cells[0]) != 6 or not cells[0].isdigit():
            if factors:
                break
            continue
        factors[f"{cells[0][:4]}-{cells[0][4:]}"] = {name: float(value) for name, value in zip(header, cells[1:])}
    return factors


def xlsx_member(archive: zipfile.ZipFile, name: str) -> ElementTree.Element:
    """Parse one XML part of an Excel file of the zipped kind. Refuses a part above MAX_XLSX_MEMBER_BYTES and a part that declares a document type or entities."""
    if archive.getinfo(name).file_size > MAX_XLSX_MEMBER_BYTES:
        raise ValueError(f"the part {name} is larger than MAX_XLSX_MEMBER_BYTES")
    data = archive.read(name)
    if b"<!DOCTYPE" in data or b"<!ENTITY" in data:
        raise ValueError(f"the part {name} declares a document type or entities; not read")
    return ElementTree.fromstring(data)


def xlsx_column_number(reference: str) -> int:
    """Column number, counted from 1, of a cell reference such as "C12" (3) or "AA5" (27)."""
    letters = re.match(r"[A-Z]+", reference)
    if letters is None:
        raise ValueError(f"not a cell reference: {reference!r}")
    number = 0
    for letter in letters.group(0):
        number = number * 26 + (ord(letter) - ord("A") + 1)
    return number


def xlsx_sheets(path: Path) -> dict[str, dict[int, dict[int, object]]]:
    """Return {sheet name: {row number: {column number: value}}} of an Excel file of the zipped kind (.xlsx); rows and columns are counted from 1.

    A value is a text, a number (float) or a truth value; an empty cell is absent. A formula cell gives its stored result, a date its stored number.
    Formats, colours, merged cells and hidden rows are not read. At most MAX_XLSX_CELLS cells are read from the whole file.
    """
    sheets: dict[str, dict[int, dict[int, object]]] = {}
    cells_read = 0
    with zipfile.ZipFile(path) as archive:
        names = set(archive.namelist())
        strings: list[str] = []
        if "xl/sharedStrings.xml" in names:
            for item in xlsx_member(archive, "xl/sharedStrings.xml").iter(f"{XLSX_MAIN}si"):
                strings.append("".join(part.text or "" for part in item.iter(f"{XLSX_MAIN}t")))
        targets = {relation.get("Id"): relation.get("Target") for relation in xlsx_member(archive, "xl/_rels/workbook.xml.rels").iter(f"{XLSX_PACKAGE_RELATIONSHIPS}Relationship")}
        for sheet in xlsx_member(archive, "xl/workbook.xml").iter(f"{XLSX_MAIN}sheet"):
            target = targets.get(sheet.get(f"{XLSX_DOCUMENT_RELATIONSHIPS}id"), "")
            member = target.lstrip("/") if target.startswith("/") else "xl/" + target
            if member not in names:
                raise ValueError(f"the sheet {sheet.get('name')!r} points to a part that the file does not hold")
            rows: dict[int, dict[int, object]] = {}
            for row in xlsx_member(archive, member).iter(f"{XLSX_MAIN}row"):
                for cell in row.iter(f"{XLSX_MAIN}c"):
                    reference = cell.get("r", "")
                    kind = cell.get("t", "n")
                    stored = cell.find(f"{XLSX_MAIN}v")
                    if kind == "inlineStr":
                        value: object = "".join(part.text or "" for part in cell.iter(f"{XLSX_MAIN}t"))
                    elif stored is None or stored.text is None:
                        continue
                    elif kind == "s":
                        value = strings[int(stored.text)]
                    elif kind == "b":
                        value = stored.text == "1"
                    elif kind in ("str", "e"):
                        value = stored.text
                    else:
                        value = float(stored.text)
                    cells_read += 1
                    if cells_read > MAX_XLSX_CELLS:
                        raise ValueError("the file holds more cells than MAX_XLSX_CELLS")
                    rows.setdefault(int(re.search(r"\d+", reference).group(0)), {})[xlsx_column_number(reference)] = value
            sheets[sheet.get("name", "")] = rows
    return sheets


def whole_year(value: object) -> str | None:
    """"2010" for the number 2010.0; None for anything that is not a whole number between 1900 and 2100."""
    if isinstance(value, float) and value == int(value) and 1900 <= value <= 2100:
        return str(int(value))
    return None


def psa_yearly_table(path: Path, sheet_name: str) -> dict:
    """Read one sheet of the Philippine Statistics Authority's accounts whose columns are years.

    Returns {"title", "unit", "as_of", "span", "prices", "years", "rows", "notes"}. "rows" is a list in the sheet's order of
    (row number, label, {year: value}). A label can stand twice in one sheet (a total printed on both sides of an account), so
    nothing is keyed by label; `psa_series` picks a row. The row of years is the first row with ten or more whole numbers between
    1900 and 2100. Text lines above it that begin with "Unit:", "As of", "Table" or "Annual", or that hold the word "Prices", are
    returned as written; lines below it without values that begin with "Note" or "Source" are returned as notes.
    """
    sheets = xlsx_sheets(path)
    if sheet_name not in sheets:
        raise ValueError(f"no sheet named {sheet_name!r}; the file holds {sorted(sheets)}")
    rows = sheets[sheet_name]
    head = {"title": "", "unit": "", "as_of": "", "span": "", "prices": ""}
    year_row = None
    year_of: dict[int, str] = {}
    for number in sorted(rows):
        candidates = {column: whole_year(value) for column, value in rows[number].items()}
        if sum(1 for year in candidates.values() if year) >= 10:
            year_row = number
            year_of = {column: year for column, year in candidates.items() if year}
            break
        text = " ".join(str(rows[number].get(1, "")).split())
        if text.startswith("Unit:"):
            head["unit"] = text[5:].strip()
        elif text.startswith("As of"):
            head["as_of"] = text
        elif text.startswith("Table"):
            head["title"] = text
        elif text.startswith("Annual"):
            head["span"] = text
        elif "Prices" in text:
            head["prices"] = text
    if year_row is None:
        raise ValueError(f"the sheet {sheet_name!r} has no row of years")
    table_rows: list[tuple[int, str, dict[str, float]]] = []
    notes: list[str] = []
    for number in sorted(rows):
        if number <= year_row:
            continue
        label = " ".join(str(rows[number].get(1, "")).split())
        values = {year_of[column]: value for column, value in rows[number].items() if column in year_of and isinstance(value, float)}
        if values:
            table_rows.append((number, label, values))
        elif label.startswith(("Note", "Source")):
            notes.append(label)
    return {**head, "years": sorted(year_of.values()), "rows": table_rows, "notes": notes}


def psa_series(table: dict, label: str, occurrence: int = 1) -> dict[str, float]:
    """The {year: value} of the row of a `psa_yearly_table` whose label equals `label`. If the label stands more than once, `occurrence` (counted from 1) picks one. Raises KeyError if there is no such row."""
    found = [values for _number, row_label, values in table["rows"] if row_label == label]
    if len(found) < occurrence or occurrence < 1:
        raise KeyError(f"the label {label!r} stands {len(found)} time(s) in the table")
    return found[occurrence - 1]


def psa_factor_shares(path: Path, sheet_name: str) -> dict[str, dict[str, dict[str, float]]]:
    """Read one sheet of the Philippine Statistics Authority's factor shares, in which each year is a block of rows.

    Returns {year: {label: {sector: value}}}. Only the first block of columns is read: the sectors named in the header row from
    column 2 up to the first column without a name. (The sheet "FS I" holds two further blocks of columns to the right, headed
    "Backcast and Published" and "Difference with backcast and published"; they are not read.)
    """
    sheets = xlsx_sheets(path)
    if sheet_name not in sheets:
        raise ValueError(f"no sheet named {sheet_name!r}; the file holds {sorted(sheets)}")
    rows = sheets[sheet_name]
    sectors: dict[int, str] = {}
    result: dict[str, dict[str, dict[str, float]]] = {}
    year = None
    for number in sorted(rows):
        cells = rows[number]
        if not sectors:
            if isinstance(cells.get(2), str) and 1 not in cells:
                column = 2
                while isinstance(cells.get(column), str):
                    sectors[column] = " ".join(cells[column].split())
                    column += 1
            continue
        if len(cells) == 1 and whole_year(cells.get(1)):
            year = whole_year(cells[1])
            result[year] = {}
            continue
        label = " ".join(str(cells.get(1, "")).split())
        values = {sectors[column]: value for column, value in cells.items() if column in sectors and isinstance(value, float)}
        if year is not None and label and values:
            result[year][label] = values
    if not result:
        raise ValueError(f"the sheet {sheet_name!r} has no block that begins with a year")
    return result


def dbnomics_series(path: Path) -> list[dict]:
    """Return the series of one answer of the DBnomics interface that was fetched with observations: a list of {"code", "dimensions": {name: code}, "values": {period: value}}.

    Periods are kept as the interface writes them ("2010-Q1", "2010-01", "2010"). An observation that is not a number (the interface writes "NA") is left out."""
    if path.stat().st_size > MAX_JSON_BYTES:
        raise ValueError("the file is larger than MAX_JSON_BYTES")
    result = []
    for document in read_json(path).get("series", {}).get("docs", []):
        values = {str(period): float(value) for period, value in zip(document.get("period", []), document.get("value", [])) if isinstance(value, (int, float)) and not isinstance(value, bool)}
        result.append({"code": document.get("series_code", ""), "dimensions": dict(document.get("dimensions", {})), "values": values})
    return result


def sdmx_series(path: Path) -> list[dict]:
    """Return the series of an SDMX-ML data file (as the IMF's interface answers): a list of {"dimensions": {name: code}, "values": {period: value}}.

    Both layouts are read: series whose dimensions and observations are attributes (TIME_PERIOD, OBS_VALUE), and the generic layout with SeriesKey, ObsDimension and ObsValue. A file that declares a document type or entities is refused."""
    data = path.read_bytes()
    if len(data) > MAX_JSON_BYTES:
        raise ValueError("the file is larger than MAX_JSON_BYTES")
    if b"<!DOCTYPE" in data or b"<!ENTITY" in data:
        raise ValueError("the file declares a document type or entities; not read")
    local = lambda element: element.tag.rsplit("}", 1)[-1]
    result = []
    for series in (element for element in ElementTree.fromstring(data).iter() if local(element) == "Series"):
        dimensions, values = dict(series.attrib), {}
        for child in series:
            if local(child) == "SeriesKey":
                dimensions.update({value.get("id"): value.get("value") for value in child})
            elif local(child) == "Obs":
                period, number = child.get("TIME_PERIOD"), child.get("OBS_VALUE")
                for part in child:
                    if local(part) == "ObsDimension":
                        period = part.get("value")
                    elif local(part) == "ObsValue":
                        number = part.get("value")
                try:
                    values[str(period)] = float(number)
                except (TypeError, ValueError):
                    continue
        result.append({"dimensions": dimensions, "values": values})
    return result


def periods_between(kind: str, first_year: int, last_year: int) -> list[str]:
    """Return every period of one kind ("year", "quarter" or "month") from the first to the last year, in order."""
    if kind == "year":
        return [str(year) for year in range(first_year, last_year + 1)]
    if kind == "quarter":
        return [f"{year}-Q{quarter}" for year in range(first_year, last_year + 1) for quarter in range(1, 5)]
    if kind == "month":
        return [f"{year}-{month:02d}" for year in range(first_year, last_year + 1) for month in range(1, 13)]
    raise ValueError(f"unknown kind of period: {kind}")


def percent_change(values: dict[str, float], ordered_periods: list[str], lag: int) -> dict[str, float]:
    """Return {period: percent change against the value `lag` periods earlier} for the periods of the list where both values exist and the earlier one is not zero."""
    changes = {}
    for position in range(lag, len(ordered_periods)):
        now, before = values.get(ordered_periods[position]), values.get(ordered_periods[position - lag])
        if now is not None and before is not None and before != 0:
            changes[ordered_periods[position]] = 100.0 * (now / before - 1.0)
    return changes


def difference(values: dict[str, float], ordered_periods: list[str], lag: int) -> dict[str, float]:
    """Return {period: value minus the value `lag` periods earlier} for the periods of the list where both exist (for series that are already in percent)."""
    return {ordered_periods[position]: values[ordered_periods[position]] - values[ordered_periods[position - lag]]
            for position in range(lag, len(ordered_periods)) if ordered_periods[position] in values and ordered_periods[position - lag] in values}


def yearly_mean_of_quarters(values: dict[str, float], year: str) -> float | None:
    """Return the mean of the four quarters of a year, or None unless all four have a value."""
    quarters = [values.get(f"{year}-Q{quarter}") for quarter in range(1, 5)]
    return None if any(value is None for value in quarters) else sum(quarters) / 4.0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    summary = commands.add_parser("summary", help="for each file: areas or series, periods, first and last period")
    summary.add_argument("--downloads", default=str(DEFAULT_DOWNLOADS))
    arguments = parser.parse_args(argv)
    downloads = Path(arguments.downloads)
    countries = world_bank_countries(downloads / "World Bank" / "countries.json")
    print(f"World Bank | countries and territories in the list | {len(countries)}")
    iso3 = {entry["iso3"] for entry in countries.values()}
    for indicator in WORLD_BANK_INDICATORS:
        values = world_bank_values(world_bank_file(downloads, indicator))
        years = sorted({year for code, series in values.items() if code in iso3 for year in series})
        print(f"World Bank | {indicator} | countries with a value | {sum(1 for code in values if code in iso3)} | first year | {years[0]} | last year | {years[-1]}")
    for name, (relative, column) in BIS_FILES.items():
        values = bis_values(downloads / relative, column)
        periods = sorted({period for series in values.values() for period in series})
        print(f"BIS | {name} | areas | {len(values)} | first period | {periods[0]} | last period | {periods[-1]}")
    factors = french_monthly_factors(downloads / "Kenneth French data library" / "F-F_Research_Data_Factors_CSV.zip")
    print(f"Kenneth French | months | {len(factors)} | first | {min(factors)} | last | {max(factors)}")
    for name, (relative, sheet_name) in PSA_YEARLY_TABLES.items():
        if not (downloads / relative).is_file():
            print(f"PSA | {name} | file not on disk")
            continue
        table = psa_yearly_table(downloads / relative, sheet_name)
        print(f"PSA | {name} | rows with values | {len(table['rows'])} | first year | {table['years'][0]} | last year | {table['years'][-1]} | unit | {table['unit'] or 'none stated'} | {table['prices'] or 'no line on prices'} | {table['as_of']}")
    if (downloads / PSA_FACTOR_SHARES[0]).is_file():
        for sheet_name in PSA_FACTOR_SHARES[1]:
            shares = psa_factor_shares(downloads / PSA_FACTOR_SHARES[0], sheet_name)
            print(f"PSA | factor shares, sheet {sheet_name} | years | {len(shares)} | first year | {min(shares)} | last year | {max(shares)} | sectors | {len(next(iter(next(iter(shares.values())).values())))}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
