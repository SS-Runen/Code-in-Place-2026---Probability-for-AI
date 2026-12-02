#!/usr/bin/env python3
"""Tests of `keys_for_models.py` on made-up companies, months and settings (SIMULATED; no value comes from a downloaded file, and nothing is downloaded). Written by the AI (Claude Fable 5.2) on
2026-12-02 (decision record, entry 563).
Each line: test id | what is tested | value found | value expected | pass or FAIL. The last line counts the tests and the failures. Exit code 1 if a test fails.
Y12 to Y14 write made-up tables into a temporary folder, which is removed at the end. With `--plant-error` one expected value is made wrong, to show that the tests can fail.
"""
import csv
import gzip
import importlib.util
import io
import json
import shutil
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("keys_for_models", TOOLS / "keys_for_models.py")
tool = importlib.util.module_from_spec(spec)
sys.modules["keys_for_models"] = tool
spec.loader.exec_module(tool)

PLANT = "--plant-error" in sys.argv
results = []


def check(identifier: str, what: str, found, expected) -> None:
    results.append((identifier, what, found, expected))


SETTINGS_TEXT = (f"setting\tvalue\tallowed values\twhat the value does\tset by\n{tool.AGE}\t24\t\t\ta test\n{tool.LATE}\tapplies\t\t\t\n{tool.EARLY}\tnever applies\t\t\t\n")
SETTINGS, PROBLEMS = tool.read_settings(SETTINGS_TEXT)
row = lambda end, start, filed: {"company_number": "7", "fiscal_year_end": end, "period_start": start, "date_filed": filed}
ROWS = [row("2018-12-31", "2018-01-01", "2019-02-20"), row("2019-12-31", "2019-01-01", "2020-02-20"), row("2020-12-31", "2020-01-01", "2021-02-20")]
READABLE = tool.readable_rows(ROWS, SETTINGS)
key = lambda month, readable=READABLE, age=24: tool.key_of_a_month(month, readable, age)
facts = lambda found: (found["fiscal_year_end_that_applies"], found["how_it_applies"], found["months_from_the_fiscal_year_end_to_the_end_of_the_month"], found["days_from_the_day_the_report_was_filed_to_the_end_of_the_month"])

# ---------------------------------------------------------------- settings
check("Y01", "valid settings are read without a problem", (PROBLEMS, SETTINGS), ([], {tool.AGE: 24, tool.LATE: "applies", tool.EARLY: "never applies"}))
check("Y02", "an absent file, a file without its heading, a missing row, an age that is no whole number from 0 to 120, another word for a switch, and a setting given twice are problems",
      (len(tool.read_settings(None)[1]), len(tool.read_settings("a\tb\n")[1]), len(tool.read_settings(SETTINGS_TEXT.replace(tool.LATE, "another"))[1]), len(tool.read_settings(SETTINGS_TEXT.replace("\t24\t", "\t121\t"))[1]),
       len(tool.read_settings(SETTINGS_TEXT.replace("\t24\t", "\ttwo years\t"))[1]), len(tool.read_settings(SETTINGS_TEXT.replace("never applies", "sometimes"))[1]), len(tool.read_settings(SETTINGS_TEXT + f"{tool.AGE}\t12\t\t\t\n")[1])),
      (1, 1, 1, 1, 1, 1, 1))

# ---------------------------------------------------------------- the rule: the month reads the fiscal year it lies in
check("Y03", "the student's example (entry 563): June 2019 reads the fiscal year 2019, which ends on 2019-12-31 and is filed on 2020-02-20; the fiscal year end lies 6 months after the month, and the report was filed 235 days after the end of the month",
      facts(key("2019-06")), ("2019-12-31", tool.INSIDE, "-6", "-235"))
check("Y04", "the last month of a fiscal year reads that year with 0 months; the first month of the next year reads the next year with -11",
      (facts(key("2019-12"))[:3], facts(key("2020-01"))[:3]), (("2019-12-31", tool.INSIDE, "0"), ("2020-12-31", tool.INSIDE, "-11")))
check("Y05", "a month after the company's last fiscal year reads that year as the latest earlier one, with the months since its end above zero; at 24 months it still reads it, at 25 months it reads none and the reason is given",
      (facts(key("2021-06")), facts(key("2022-12"))[:3], facts(key("2023-01"))[:2]),
      (("2020-12-31", tool.EARLIER, "6", "130"), ("2020-12-31", tool.EARLIER, "24"), ("", "none: the latest earlier fiscal year ended 25 months before the end of the month, more than the largest age of 24")))
check("Y06", "a month before the company's first fiscal year reads none, and the three ages are empty, not zero",
      (facts(key("2017-12")), key("2017-12")["home_economy_of_that_row"] if "home_economy_of_that_row" in key("2017-12") else "not set here"),
      (("", "none: no fiscal year of the company's rows covers the month or ended before it", "", ""), "not set here"))
check("Y07", "the largest age is a setting: with 6 months, June 2021 still reads the year 2020 and July 2021 reads none", (facts(key("2021-06", age=6))[:3], facts(key("2021-07", age=6))[0]), (("2020-12-31", tool.EARLIER, "6"), ""))
WEEKS = tool.readable_rows([row("2019-12-28", "2018-12-30", "2020-02-20"), row("2021-01-02", "2019-12-29", "2021-02-25")], SETTINGS)
check("Y08", "a fiscal year of 52 weeks that ends on 28 December: the last day of December lies in the next fiscal year, so December reads the next year",
      (facts(key("2019-11", WEEKS))[:3], facts(key("2019-12", WEEKS))[:3]), (("2019-12-28", tool.INSIDE, "-1"), ("2021-01-02", tool.INSIDE, "-13")))
OVERLAP = tool.readable_rows([row("2019-06-30", "2018-07-01", "2019-08-20"), row("2019-12-31", "2019-01-01", "2020-02-20")], SETTINGS)
check("Y09", "two rows cover March 2019: the one that ends first is read, and the other is counted; a month that only one row covers counts none",
      ((key("2019-03", OVERLAP)["fiscal_year_end_that_applies"], key("2019-03", OVERLAP)["other_rows_that_cover_the_month"]), (key("2019-09", OVERLAP)["fiscal_year_end_that_applies"], key("2019-09", OVERLAP)["other_rows_that_cover_the_month"])),
      (("2019-06-30", "1"), ("2019-12-31", "0")))
NO_START = tool.readable_rows([row("2020-02-29", "", "2020-04-20"), row("2019-12-31", "", "")], SETTINGS)
check("Y10", "a row without a period start begins on the day after its fiscal year end of a year before, and the key says so; a row without a day filed is read and its days are empty, not zero",
      ([entry["start"] for entry in NO_START], key("2019-03", NO_START)["period_start_basis"], facts(key("2019-06", NO_START)), key("2019-06", NO_START)["note_on_that_row"]),
      (["2019-01-01", "2019-03-01"], "not in the company table: taken as the day after the fiscal year end of a year before", ("2019-12-31", tool.INSIDE, "-6", ""), "no day filed"))

# ---------------------------------------------------------------- which rows may be read
ODD = [row("2015-12-31", "2015-01-01", "2018-03-01"), row("2016-12-31", "2016-01-01", "2016-06-30"), row("2017-12-31", "2017-01-01", "2018-02-20")]
never_late = tool.readable_rows(ODD, {**SETTINGS, tool.LATE: "never applies"})
check("Y11", "the two switches: a row filed more than 24 months after its fiscal year end is read by its months and noted, or left out by its setting; a row filed before its fiscal year end is left out by its setting, or read and noted",
      ([entry["fiscal_year_end"] for entry in tool.readable_rows(ODD, SETTINGS)], tool.readable_rows(ODD, SETTINGS)[0]["notes"], [entry["fiscal_year_end"] for entry in never_late],
       [(entry["fiscal_year_end"], entry["notes"]) for entry in tool.readable_rows(ODD, {**SETTINGS, tool.EARLY: "applies"})][1],
       tool.notes_of(row("2015-12-31", "", "2017-12-31")), tool.notes_of(row("2015-12-31", "", "2018-01-01"))),
      (["2015-12-31", "2017-12-31"], "filed more than 24 months after its fiscal year end", ["2017-12-31"], ("2016-12-31", "filed before its fiscal year end"), [], ["filed more than 24 months after its fiscal year end"]))

# ---------------------------------------------------------------- the command, on made-up files
folder = Path(tempfile.mkdtemp(prefix="keys_for_models_test_"))
try:
    with gzip.open(folder / "prices.tsv.gz", "wt", encoding="utf-8", newline="") as handle:
        handle.write("company_number\tside\tsymbol\tmonth\n" + "".join(f"{company}\t{side}\t{symbol}\t{month}\n" for company, side, symbol, month in
                     (("7", "training", "AAA", "2019-06"), ("7", "training", "AAB", "2019-06"), ("7", "training", "AAA", "2023-01"), ("9", "test", "CCC", "2019-06"), ("8", "training", "BBB", "2019-06"))))
    with open(folder / "table.tsv", "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["company_number", "side", "fiscal_year_end", "period_start", "date_filed", "C01_net_income"], delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for entry in ROWS:
            writer.writerow({**entry, "side": "training", "C01_net_income": "1.00"})
        writer.writerow({**row("2019-12-31", "2019-01-01", "2020-03-01"), "company_number": "9", "side": "test", "C01_net_income": "2.00"})
        writer.writerow({**row("2030-12-31", "2030-01-01", "2031-03-01"), "company_number": "10", "side": "training", "C01_net_income": "3.00"})
    with open(folder / "home.tsv", "w", encoding="utf-8", newline="") as handle:
        handle.write("company_number\tside\tfiscal_year_end\thome_economy_of_the_row\n7\ttraining\t2018-12-31\tCA\n7\ttraining\t2019-12-31\tUS\n7\ttraining\t2020-12-31\tUS\n9\ttest\t2019-12-31\t\n")
    (folder / "settings.tsv").write_text(SETTINGS_TEXT, encoding="utf-8")
    (folder / "bad settings.tsv").write_text(SETTINGS_TEXT.replace("\t24\t", "\tmany\t"), encoding="utf-8")
    arguments = ["build", "--company-table", str(folder / "table.tsv"), "--price-table", str(folder / "prices.tsv.gz"), "--home-table", str(folder / "home.tsv"), "--settings", str(folder / "settings.tsv"), "--out-folder", str(folder / "out")]
    saved, sys.stdout = sys.stdout, io.StringIO()
    try:
        first, second = tool.main(arguments), tool.main(arguments)
        third = tool.main(arguments[:-1] + [str(folder / "out 2")] + [])
        bad = tool.main(arguments[:8] + [str(folder / "bad settings.tsv"), "--out-folder", str(folder / "out 3")])
    finally:
        sys.stdout = saved
    with open(folder / "out" / tool.TABLE_NAME, encoding="utf-8", newline="") as handle:
        written = list(csv.DictReader(handle, delimiter="\t"))
    record = json.loads((folder / "out" / tool.RECORD_NAME).read_text(encoding="utf-8"))
    check("Y12", "the command build: one row for each company and month with a price, in rising order of company number and month, also where a company has two symbols in a month; the home economy of the row that applies is joined; "
                 "a company without a row in the company table reads none; a second run without --overwrite is refused; bad settings are refused before anything is written",
          (first, second, third, bad, [(entry["company_number"], entry["month"], entry["fiscal_year_end_that_applies"], entry["home_economy_of_that_row"]) for entry in written], list(written[0]) == list(tool.COLUMNS), (folder / "out 3").exists()),
          (0, 2, 0, 2, [("7", "2019-06", "2019-12-31", "US"), ("7", "2023-01", "", ""), ("8", "2019-06", "", ""), ("9", "2019-06", "2019-12-31", "")], True, False))
    check("Y13", "the record counts all rows and the training side, and holds no count of the test side alone",
          (record["counts"]["all rows | company-months"], record["counts"]["training side | company-months"], [label for label in record["counts"] if label.startswith("test side")],
           record["counts"][f"training side | how it applies | {tool.INSIDE}"], record["settings"][tool.AGE]), (4, 3, [], 1, 24))
    check("Y14", "the key of a month that reads none has empty ages and an empty home economy: nothing is put where nothing applies",
          [written[1][column] for column in ("months_from_the_fiscal_year_end_to_the_end_of_the_month", "days_from_the_day_the_report_was_filed_to_the_end_of_the_month", "day_the_report_was_filed", "home_economy_of_that_row")], ["", "", "", ""])
finally:
    shutil.rmtree(folder)
code = (TOOLS / "keys_for_models.py").read_text(encoding="utf-8")
check("Y15", "the program loads no module that could send a request or start another program",
      [name for name in ("urllib", "http.client", "socket", "requests", "subprocess", "ssl") if f"import {name}" in code or f"from {name}" in code], [])

failed = 0
for index, (identifier, what, found, expected) in enumerate(results):
    if PLANT and index == 2:
        expected = None
    ok = found == expected
    failed += not ok
    print(f"{identifier} | {what} | {found} | {expected} | {'pass' if ok else 'FAIL'}")
print(f"tests | {len(results)} | failed | {failed}")
sys.exit(1 if failed else 0)
