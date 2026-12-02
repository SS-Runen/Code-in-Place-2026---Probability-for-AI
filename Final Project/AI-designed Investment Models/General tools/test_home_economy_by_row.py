#!/usr/bin/env python3
"""Tests of `home_economy_by_row.py` on made-up companies and labels (SIMULATED; no value comes from a downloaded file, and nothing is downloaded). Written by the AI (Claude Fable 5.2) on 2026-12-02
(decision record, entry 559).
Each line: test id | what is tested | value found | value expected | pass or FAIL. The last line counts the tests and the failures. Exit code 1 if a test fails.
W10 and W11 write made-up tables into a temporary folder, which is removed at the end. With `--plant-error` one expected value is made wrong, to show that the tests can fail.
"""
import csv
import importlib.util
import io
import json
import shutil
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("home_economy_by_row", TOOLS / "home_economy_by_row.py")
tool = importlib.util.module_from_spec(spec)
sys.modules["home_economy_by_row"] = tool
spec.loader.exec_module(tool)

PLANT = "--plant-error" in sys.argv
results = []


def check(identifier: str, what: str, found, expected) -> None:
    results.append((identifier, what, found, expected))


def row(end: str, filed: str, currency: str, table_home: str = "US", company: str = "7", side: str = "training") -> dict:
    return {"company_number": company, "side": side, "fiscal_year_end": end, "date_filed": filed, "currency": currency, "home_economy": table_home}


homes = lambda rows: [found["home_economy_of_the_row"] for found in rows]

# ---------------------------------------------------------------- the rule for one address and one currency
check("W01", "the rule: a currency other than the dollar names the economy; the euro needs the address for the member, else the euro area; the dollar or no currency falls back on the address",
      [tool.home_economy("US", "CAD"), tool.home_economy("FR", "EUR"), tool.home_economy("US", "EUR"), tool.home_economy("DE", "USD"), tool.home_economy("JP", "")],
      [("CA", "currency"), ("FR", "currency and address"), ("XM", "currency (euro, member not known)"), ("DE", "address"), ("JP", "address")])
check("W02", "the rule gives nothing, and no guess, for a place of registration with dollars, for no address with dollars, and for a currency it does not know with no address",
      [tool.home_economy("KY", "USD")[0], tool.home_economy("", "USD")[0], tool.home_economy("", "XXX")[0], tool.home_economy("KY", "CNY")[0]], ["", "", "", "CN"])

# ---------------------------------------------------------------- which label a report takes
LABELS = [("2012-03-01", "CA"), ("2015-03-01", "US"), ("2015-06-01", "US"), ("2019-03-01", "IE")]
check("W03", "a report takes the newest label filed on or before its day, also one filed on the same day",
      [tool.address_for(LABELS, "2014-12-31"), tool.address_for(LABELS, "2015-03-01"), tool.address_for(LABELS, "2026-01-01")],
      [("CA", "2012-03-01", tool.LABEL_ON_OR_BEFORE), ("US", "2015-03-01", tool.LABEL_ON_OR_BEFORE), ("IE", "2019-03-01", tool.LABEL_ON_OR_BEFORE)])
check("W04", "a report filed before the company's first label takes that first label, and the answer says so; a company without labels gets none",
      [tool.address_for(LABELS, "2011-06-30"), tool.address_for([], "2015-01-01")], [("CA", "2012-03-01", tool.LABEL_AFTER), ("", "", tool.NO_LABEL)])

# ---------------------------------------------------------------- the rows of one company
MOVED = [row("2011-12-31", "2012-02-20", "USD"), row("2014-12-31", "2015-02-20", "USD"), row("2015-12-31", "2016-02-20", "USD"), row("2019-12-31", "2020-02-20", "USD")]
out = tool.rows_with_a_home(MOVED, LABELS)
check("W05", "a company that moved: each row has the address of the newest label by the day its report was filed, so the home economy changes with the rows; the first row, filed before the first label, takes that label and is flagged",
      (homes(out), [found["address_label_filed_on"] for found in out], out[0]["address_label_against_the_report"], [found["compared_with_the_company_table"] for found in out]),
      (["CA", "CA", "US", "IE"], ["2012-03-01", "2012-03-01", "2015-06-01", "2019-03-01"], tool.LABEL_AFTER, ["another", "another", "the same", "another"]))
CURRENCY = [row("2016-12-31", "2017-03-01", "CNY"), row("2017-12-31", "2018-03-01", "USD"), row("2018-12-31", "2019-03-01", "USD")]
out = tool.rows_with_a_home(CURRENCY, [("2016-06-01", "KY")])
check("W06", "the row's own currency goes first; a later row in dollars at a place of registration gives nothing of its own and keeps the home economy of the nearest earlier row (no newer one is known)",
      (homes(out), [found["basis"] for found in out]),
      (["CN", "CN", "CN"], ["currency", "carried forward from the row of 2016-12-31 (nothing: the address is a place of registration)", "carried forward from the row of 2016-12-31 (nothing: the address is a place of registration)"]))
LATE = [row("2015-12-31", "2016-03-01", "USD"), row("2016-12-31", "2017-03-01", "USD"), row("2017-12-31", "2018-03-01", "BRL")]
out = tool.rows_with_a_home(LATE, [])
check("W07", "rows before the company's first row with a home economy take that first one, and the basis says that it comes from a later row",
      (homes(out), out[0]["basis"]), (["BR", "BR", "BR"], "taken from the later row of 2017-12-31, because no earlier row has one (nothing: no address and no currency that names an economy)"))
NOTHING = [row("2015-12-31", "2016-03-01", "USD", table_home=""), row("2016-12-31", "2017-03-01", "", table_home="")]
out = tool.rows_with_a_home(NOTHING, [("2016-01-01", "BM")])
check("W08", "a company for which the rule never gives a home economy stays without one: the cells are empty, not a guess", (homes(out), [found["compared_with_the_company_table"] for found in out]), (["", ""], ["neither has one", "neither has one"]))
SHUFFLED = [MOVED[3], MOVED[0], MOVED[2], MOVED[1]]
out = tool.rows_with_a_home(SHUFFLED, LABELS)
check("W09", "the output keeps the order of the rows as given, whatever the order in time, and a row without a day filed is placed by its fiscal year end",
      (homes(out), [found["fiscal_year_end"] for found in out], homes(tool.rows_with_a_home([row("2016-12-31", "", "USD")], LABELS))), (["IE", "CA", "US", "CA"], ["2019-12-31", "2011-12-31", "2015-12-31", "2014-12-31"], ["US"]))

# ---------------------------------------------------------------- the command, on made-up files
folder = Path(tempfile.mkdtemp(prefix="home_economy_by_row_test_"))
try:
    (folder / "labels").mkdir()
    for name, lines in (("2012q1.tsv", ["7\t1000\tCA\t\t10-K\t20120301"]), ("2015q2.tsv", ["7\t1000\tUS\t\t10-Q\t20150601", "8\t2000\t\t\t10-Q\t20150601", "9\t3000\tKY\t\t20-F\tnot a day"])):
        (folder / "labels" / name).write_text("company_number\tindustry_code\tcountry_of_business_address\tsize_category\tform\tdate_filed\t# made up\n" + "\n".join(lines) + "\n", encoding="utf-8")
    table_rows = [row("2011-12-31", "2012-02-20", "USD"), row("2015-12-31", "2016-02-20", "USD"), row("2015-12-31", "2016-02-20", "JPY", company="8", side="test"), row("2015-12-31", "2016-02-20", "USD", company="9", table_home="")]
    with open(folder / "table.tsv", "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(table_rows[0]) + ["C01_net_income"], delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows({**entry, "C01_net_income": "1.00"} for entry in table_rows)
    arguments = ["build", "--company-table", str(folder / "table.tsv"), "--labels-folder", str(folder / "labels"), "--out-folder", str(folder / "out")]
    saved, sys.stdout = sys.stdout, io.StringIO()
    try:
        first, second = tool.main(arguments), tool.main(arguments)
        third = tool.main(arguments + ["--overwrite"])
        fourth = tool.main(["build", "--company-table", str(folder / "table.tsv"), "--labels-folder", str(folder / "no labels"), "--out-folder", str(folder / "out 2")])
    finally:
        sys.stdout = saved
    with open(folder / "out" / tool.TABLE_NAME, encoding="utf-8", newline="") as handle:
        written = list(csv.DictReader(handle, delimiter="\t"))
    record = json.loads((folder / "out" / tool.RECORD_NAME).read_text(encoding="utf-8"))
    check("W10", "the command build: one row for each row of the company table in its order with the program's columns; a label without a country or without a day is not used; a second run without --overwrite is refused; "
                 "a folder without label tables is refused before anything is written",
          (first, second, third, fourth, [(entry["company_number"], entry["fiscal_year_end"], entry["home_economy_of_the_row"]) for entry in written], list(written[0]) == list(tool.COLUMNS), (folder / "out 2").exists()),
          (0, 2, 0, 2, [("7", "2011-12-31", "CA"), ("7", "2015-12-31", "US"), ("8", "2015-12-31", "JP"), ("9", "2015-12-31", "")], True, False))
    check("W11", "the record counts all rows and the training side, and holds no count of the test side alone",
          (record["counts"]["all rows | rows"], record["counts"]["training side | rows"], [label for label in record["counts"] if label.startswith("test side")], record["counts"]["training side | companies with more than one home economy over their rows"]),
          (4, 3, [], 1))
    with open(folder / "unsorted.tsv", "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(table_rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows([table_rows[2], table_rows[0]])
    try:
        list(tool.companies_of(folder / "unsorted.tsv"))
        stopped = "not stopped"
    except ValueError as error:
        stopped = str(error)
    check("W12", "a company table that is not in rising order of company number stops the program", stopped, "the company table is not in rising order of company number")
finally:
    shutil.rmtree(folder)
code = (TOOLS / "home_economy_by_row.py").read_text(encoding="utf-8")
check("W13", "the program loads no module that could send a request or start another program",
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
