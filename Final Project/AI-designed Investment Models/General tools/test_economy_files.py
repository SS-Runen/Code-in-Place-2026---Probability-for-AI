#!/usr/bin/env python3
"""Tests of `economy_files.py` on made-up files (SIMULATED; no value comes from a downloaded file). Written by the AI (Claude Fable 5.2) on 2026-11-27.

The made-up files are written into a temporary folder of the system, which Python removes at the end. Prints labels and data only.
With `--plant-error` one expected value is made wrong, to show that the tests can fail.
"""
import json
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import economy_files as E  # noqa: E402

PLANT = "--plant-error" in sys.argv


def refused(function, *arguments) -> str:
    """Return the name of the error a call raises, or 'no error'."""
    try:
        function(*arguments)
    except Exception as error:  # the test wants the kind of any refusal
        return type(error).__name__
    return "no error"


def write_simulated_xlsx(path: Path, sheets: dict[str, dict[str, object]], doctype: bool = False) -> None:
    """Write a small Excel file of the zipped kind. A text goes into the list of shared texts; a text that begins with "inline:" is written into its cell; a text that begins with "rich:" is split into two runs."""
    main = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    shared: list[str] = []
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("[Content_Types].xml", "<Types xmlns=\"http://schemas.openxmlformats.org/package/2006/content-types\"/>")
        archive.writestr("xl/workbook.xml", f"<workbook xmlns=\"{main}\" xmlns:r=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships\"><sheets>" + "".join(f"<sheet name=\"{name}\" sheetId=\"{index}\" r:id=\"rId{index}\"/>" for index, name in enumerate(sheets, 1)) + "</sheets></workbook>")
        archive.writestr("xl/_rels/workbook.xml.rels", "<Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\">" + "".join(f"<Relationship Id=\"rId{index}\" Type=\"sheet\" Target=\"worksheets/sheet{index}.xml\"/>" for index, _name in enumerate(sheets, 1)) + "</Relationships>")
        for index, cells in enumerate(sheets.values(), 1):
            by_row: dict[int, list[str]] = {}
            for reference, value in cells.items():
                row = int("".join(character for character in reference if character.isdigit()))
                if isinstance(value, bool):
                    cell = f"<c r=\"{reference}\" t=\"b\"><v>{int(value)}</v></c>"
                elif isinstance(value, (int, float)):
                    cell = f"<c r=\"{reference}\"><v>{value}</v></c>"
                elif value.startswith("inline:"):
                    cell = f"<c r=\"{reference}\" t=\"inlineStr\"><is><t>{value[7:]}</t></is></c>"
                else:
                    shared.append(value)
                    cell = f"<c r=\"{reference}\" t=\"s\"><v>{len(shared) - 1}</v></c>"
                by_row.setdefault(row, []).append(cell)
            body = "".join(f"<row r=\"{row}\">{''.join(by_row[row])}</row>" for row in sorted(by_row))
            archive.writestr(f"xl/worksheets/sheet{index}.xml", ("<!DOCTYPE worksheet>" if doctype else "") + f"<worksheet xmlns=\"{main}\"><sheetData>{body}</sheetData></worksheet>")
        items = "".join(f"<si><r><t>{value[5:9]}</t></r><r><t>{value[9:]}</t></r></si>" if value.startswith("rich:") else f"<si><t>{value}</t></si>" for value in shared)
        archive.writestr("xl/sharedStrings.xml", f"<sst xmlns=\"{main}\">{items}</sst>")


with tempfile.TemporaryDirectory() as folder_name:
    folder = Path(folder_name)
    (folder / "countries.json").write_text(json.dumps([{"page": 1}, [
        {"id": "AAA", "iso2Code": "AA", "name": "Simulated land", "region": {"value": "Region one "}, "incomeLevel": {"value": "High income"}},
        {"id": "GRP", "iso2Code": "ZG", "name": "Simulated group", "region": {"value": "Aggregates"}, "incomeLevel": {"value": "Aggregates"}}]]), encoding="utf-8")
    (folder / "indicator.json").write_text(json.dumps([{"page": 1}, [
        {"countryiso3code": "AAA", "date": "2010", "value": 1.5}, {"countryiso3code": "AAA", "date": "2011", "value": None}, {"countryiso3code": "AAA", "date": "2012", "value": 3}]]), encoding="utf-8")
    (folder / "bis.csv").write_text("FREQ,BORROWERS_CTY,TIME_PERIOD,OBS_VALUE\nQ,AA,2010-Q1,40.5\nQ,AA,2010-Q2,NaN\nQ,AA,2010-Q3,41\nQ,BB,2010-Q1,7\n", encoding="utf-8")
    (folder / "bis two series.csv").write_text("FREQ,BORROWERS_CTY,TIME_PERIOD,OBS_VALUE\nQ,AA,2010-Q1,40.5\nQ,AA,2010-Q1,99\n", encoding="utf-8")
    (folder / "bea.txt").write_text('%SeriesCode,Period,Value\nS1,2010M01,"1,234.5"\nS1,2010M02,"1,300"\nS2,2010M01,7\nS1,2010Q1,5\n', encoding="utf-8")
    (folder / "register.txt").write_text('%SeriesCode,SeriesLabel,MetricName,CalculationType,DefaultScale\nS1,"Simulated income","Chained Dollars","Level",-6\n', encoding="utf-8")
    with zipfile.ZipFile(folder / "factors.zip", "w") as archive:
        archive.writestr("factors.csv", "This file is simulated.\n\n,Mkt-RF,SMB,HML,RF\n201001,  -3.36,   0.40,   0.43,   0.00\n201002,   3.40,   1.19,   3.23,   0.01\n\n Annual Factors: January-December \n,Mkt-RF,SMB,HML,RF\n  2010,  17.37,  14.15,  -5.15,   0.12\n")
    countries = E.world_bank_countries(folder / "countries.json")
    indicator = E.world_bank_values(folder / "indicator.json")
    bis = E.bis_values(folder / "bis.csv", "BORROWERS_CTY")
    bea = E.bea_monthly_values(folder / "bea.txt", {"S1"})
    factors = E.french_monthly_factors(folder / "factors.zip")
    quarters = E.periods_between("quarter", 2010, 2011)
    letters = "BCDEFGHIJKLM"
    yearly_cells: dict[str, object] = {"A1": "Simulated accounts", "A2": "Unit: In million SIM", "A3": "As of June 2026", "A5": "Table Z. Simulated table", "A6": "Annual 2000 to 2011", "A7": "At Current Prices", "B9": "Annual"}
    for position, letter in enumerate(letters):
        yearly_cells[f"{letter}10"] = 2000 + position
        yearly_cells[f"{letter}12"] = 100.0 + position
        yearly_cells[f"{letter}14"] = 7.5
        yearly_cells[f"{letter}16"] = 900.0 + position
    yearly_cells.update({"A12": "1. First  item", "A14": "Total", "A16": "Total", "A18": "Source: simulated"})
    write_simulated_xlsx(folder / "yearly.xlsx", {"S1": yearly_cells, "Other": {"A1": "rich:Two runs", "B1": "inline:written in the cell", "C1": True, "E2": 3.25}})
    write_simulated_xlsx(folder / "doctype.xlsx", {"S1": {"A1": 1}}, doctype=True)
    write_simulated_xlsx(folder / "shares.xlsx", {"FS": {"A1": "Simulated shares", "B10": "Total", "C10": "Sector one", "E10": "Total", "A12": 2000, "A13": "1. Pay", "B13": 10.0, "C13": 4.0, "E13": 99.0, "A15": 2001, "A16": "1. Pay", "B16": 12.0, "C16": 5.0}})
    (folder / "dbnomics.json").write_text(json.dumps({"series": {"docs": [{"series_code": "Q.AA", "dimensions": {"REF_AREA": "AA"}, "period": ["2010-Q1", "2010-Q2", "2010-Q3"], "value": [1.5, "NA", 3]}]}}), encoding="utf-8")
    (folder / "sdmx.xml").write_text('<m:StructureSpecificData xmlns:m="urn:simulated"><m:DataSet><Series COUNTRY="AA" INDICATOR="B1GQ"><Obs TIME_PERIOD="2015-Q1" OBS_VALUE="10.5"/><Obs TIME_PERIOD="2015-Q2" OBS_VALUE="NaNx"/></Series>'
                                     '<g:Series xmlns:g="urn:generic"><g:SeriesKey><g:Value id="COUNTRY" value="BB"/></g:SeriesKey><g:Obs><g:ObsDimension value="2016"/><g:ObsValue value="7"/></g:Obs></g:Series></m:DataSet></m:StructureSpecificData>', encoding="utf-8")
    (folder / "sdmx with a document type.xml").write_text('<!DOCTYPE a><a/>', encoding="utf-8")
    sheets = E.xlsx_sheets(folder / "yearly.xlsx")
    yearly = E.psa_yearly_table(folder / "yearly.xlsx", "S1")
    CASES = [
        ("E01", "groups of countries are left out of the list", sorted(countries), ["AA"]),
        ("E02", "a country's entry", countries["AA"], {"iso3": "AAA", "name": "Simulated land", "region": "Region one", "income": "High income"}),
        ("E03", "a year without a value is left out", indicator, {"AAA": {"2010": 1.5, "2012": 3.0}}),
        ("E04", "BIS: NaN is left out, areas kept apart", bis, {"AA": {"2010-Q1": 40.5, "2010-Q3": 41.0}, "BB": {"2010-Q1": 7.0}}),
        ("E05", "BIS: two values for one area and period are refused", refused(E.bis_values, folder / "bis two series.csv", "BORROWERS_CTY"), "ValueError"),
        ("E06", "BEA: months of the series asked, thousands commas removed, quarters not taken", bea, {"S1": {"2010-01": 1234.5, "2010-02": 1300.0}}),
        ("E07", "BEA: label of a series", E.bea_series_labels(folder / "register.txt", {"S1"}), {"S1": {"label": "Simulated income", "metric": "Chained Dollars", "calculation": "Level"}}),
        ("E08", "factors: the monthly block only", sorted(factors), ["2010-01", "2010-02"]),
        ("E09", "factors: values of a month", factors["2010-02"], {"Mkt-RF": 3.4, "SMB": 1.19, "HML": 3.23, "RF": 0.01}),
        ("E10", "periods: eight quarters in two years, in order", (len(quarters), quarters[0], quarters[-1]), (8, "2010-Q1", "2011-Q4")),
        ("E11", "periods: months", E.periods_between("month", 2010, 2010)[:2] + E.periods_between("month", 2010, 2010)[-1:], ["2010-01", "2010-02", "2010-12"]),
        ("E12", "percent change over one period, gaps left out", E.percent_change({"2010": 100.0, "2011": 110.0, "2013": 121.0}, ["2010", "2011", "2012", "2013"], 1), {"2011": 10.000000000000009}),
        ("E13", "difference over four periods", E.difference({"2010-Q1": 40.0, "2011-Q1": 43.5}, quarters, 4), {"2011-Q1": 3.5}),
        ("E14", "yearly mean needs all four quarters", (E.yearly_mean_of_quarters({"2010-Q1": 1.0, "2010-Q2": 2.0, "2010-Q3": 3.0, "2010-Q4": 6.0}, "2010"), E.yearly_mean_of_quarters({"2010-Q1": 1.0}, "2010")), (3.0, None)),
        ("E15", "an unknown kind of period is refused", refused(E.periods_between, "week", 2010, 2010), "ValueError"),
        ("E16", "Excel: column numbers of cell references", (E.xlsx_column_number("A1"), E.xlsx_column_number("Z9"), E.xlsx_column_number("AA5")), (1, 26, 27)),
        ("E17", "Excel: a text in two runs is joined; a text in the cell, a truth value and a number are read; empty cells are absent", sheets["Other"], {1: {1: "Two runs", 2: "written in the cell", 3: True}, 2: {5: 3.25}}),
        ("E18", "Excel: a part that declares a document type is refused", refused(E.xlsx_sheets, folder / "doctype.xlsx"), "ValueError"),
        ("E19", "PSA yearly table: head lines, years, rows with values, notes", (yearly["title"], yearly["unit"], yearly["as_of"], yearly["span"], yearly["prices"], yearly["years"][0], yearly["years"][-1], [(number, label) for number, label, _values in yearly["rows"]], yearly["notes"]), ("Table Z. Simulated table", "In million SIM", "As of June 2026", "Annual 2000 to 2011", "At Current Prices", "2000", "2011", [(12, "1. First item"), (14, "Total"), (16, "Total")], ["Source: simulated"])),
        ("E20", "PSA yearly table: values of a row by its label", (E.psa_series(yearly, "1. First item")["2000"], E.psa_series(yearly, "1. First item")["2011"]), (100.0, 111.0)),
        ("E21", "PSA yearly table: a label that stands twice needs the occurrence", (E.psa_series(yearly, "Total")["2003"], E.psa_series(yearly, "Total", 2)["2003"]), (7.5, 903.0)),
        ("E22", "PSA yearly table: an unknown label and a missing occurrence are refused", (refused(E.psa_series, yearly, "No such row"), refused(E.psa_series, yearly, "Total", 3)), ("KeyError", "KeyError")),
        ("E23", "PSA factor shares: one block of rows per year; the columns after the first empty header are not read", E.psa_factor_shares(folder / "shares.xlsx", "FS"), {"2000": {"1. Pay": {"Total": 10.0, "Sector one": 4.0}}, "2001": {"1. Pay": {"Total": 12.0, "Sector one": 5.0}}}),
        ("E24", "PSA readers: a sheet name the file does not hold is refused", (refused(E.psa_yearly_table, folder / "yearly.xlsx", "Missing"), refused(E.psa_factor_shares, folder / "shares.xlsx", "Missing")), ("ValueError", "ValueError")),
        ("E26", "DBnomics answer: one series with its dimensions; an observation that is no number is left out", E.dbnomics_series(folder / "dbnomics.json"), [{"code": "Q.AA", "dimensions": {"REF_AREA": "AA"}, "values": {"2010-Q1": 1.5, "2010-Q3": 3.0}}]),
        ("E27", "SDMX file: both layouts; a value that is no number is left out", E.sdmx_series(folder / "sdmx.xml"), [{"dimensions": {"COUNTRY": "AA", "INDICATOR": "B1GQ"}, "values": {"2015-Q1": 10.5}}, {"dimensions": {"COUNTRY": "BB"}, "values": {"2016": 7.0}}]),
        ("E28", "SDMX file that declares a document type is refused", refused(E.sdmx_series, folder / "sdmx with a document type.xml"), "ValueError"),
        ("E25", "a whole year is recognised, other numbers are not", (E.whole_year(2010.0), E.whole_year(2010.5), E.whole_year(1280216.293), E.whole_year("2010")), ("2010", None, None, None)),
    ]
failed = 0
for index, (identifier, what, got, expected) in enumerate(CASES):
    if PLANT and index == 2:
        expected = {"AAA": {"2010": 1.5}}
    ok = got == expected
    failed += not ok
    print(f"{identifier} | {what} | {got!r} | {expected!r} | {'pass' if ok else 'FAIL'}")
print(f"tests | {len(CASES)} | failed | {failed}")
sys.exit(1 if failed else 0)
