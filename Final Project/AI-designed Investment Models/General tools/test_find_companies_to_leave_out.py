#!/usr/bin/env python3
"""Tests of `find_companies_to_leave_out.py` on made-up inputs (SIMULATED; no value comes from a downloaded file). Written by the AI (Claude Fable 5.2) on 2026-11-30 (decision record, entry 459);
changed on 2026-12-01 with the program (entry 465): the classes M3 and M4 became the rules R5 and R4, and rule R6 was added (L19, L20).
Changed again on 2026-12-01 by Claude Opus 5.5 with the program (entry 474): rules R2, R4 and R5 no longer take a company out; rules R1 and R3 hold only for a company with a value that cannot be converted into
U.S. dollars (made-up rates: the Canadian dollar has rates from 2009-12 to 2012-12, the euro none); the commands review and put-back (L08 to L10, L13 to L17 changed; L21 to L27 new).
Changed again on 2026-12-01 by Claude Opus 5.5 with the program (entries 482 and 483): rule R7 (L28).
Changed again on 2026-12-01 at 20:09 by Claude Opus 5.5 with the program (entry 488): L29, what a dry run prints with and without the item table (the fault that the R7 lines had made the else of the item table the else of a loop).

Prints labels and data only. With `--plant-error` one expected value is made wrong, to show that the tests can fail.
"""
import argparse
import contextlib
import csv
import importlib.util
import io
import json
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import find_companies_to_leave_out as F  # noqa: E402

PLANT = "--plant-error" in sys.argv
profit = lambda company, end, unit: {"company_number": company, "fiscal_year_end": end, "unit": unit}
item = lambda company, end, name, value, unit: {"company_number": company, "fiscal_year_end": end, "item": name, "value": value, "unit": unit}
PROFITS = [profit("1", "2010-12-31", "CAD"), profit("1", "2011-12-31", "CAD"), profit("1", "2012-12-31", "USD"),      # company 1: the profit changes currency; every value can be converted
           profit("2", "2010-12-31", "USD"), profit("2", "2011-12-31", "USD"),                                      # company 2: one currency of profit
           profit("3", "2010-06-30", "EUR"),                                                                        # company 3: a profit in euros, which have no rate here
           profit("4", "2010-12-31", "USD"), profit("4", "2011-12-31", "USD")]
ITEMS = [item("2", "2010-12-31", "C02", "100.00", "USD"), item("2", "2011-12-31", "C02", "90.00", "CAD"),              # company 2: total assets change currency; both can be converted
         item("3", "2010-06-30", "C02", "5.00", "USD"),                                                              # company 3: assets in USD beside a profit in EUR (R3, a value that cannot be converted)
         item("4", "2010-12-31", "C08 total: purchase obligations", "240.00", "aircraft"),                           # company 4: a count of aircraft (the class of R2)
         item("4", "2010-12-31", "C02", "7.00", "USD"), item("4", "2010-12-31", "C10_issued", "9.00", "shares"),
         item("5", "2010-12-31", "C05", "3.00", "item"),                                                             # company 5: another item in a unit that is no currency (the class of R5)
         item("6", "2010-12-31", "C02", "1.00", "USD"), item("6", "2010-12-31", "C04", "1.00", "USD/shares")]
SET_ASIDE = [item("6", "2010-12-31", "C08 total: purchase obligations", "37.00", "Decimal"),                           # company 6: a purchase obligation that stage 6 set aside (the class of R2)
             item("7", "2010-12-31", "H03", "65.00", "CAD"), item("7", "2011-12-31", "H03", "66.00", "CAD")]                  # company 7: two values set aside (the class of R4)
outcome = lambda company, end, what, kind="left out: no annual report states values for this day that can be true together": {"company_number": company, "fiscal_year_end": end, "outcome": kind, "contradictions": what}
OUTCOMES = [outcome("12", "2010-12-31", "equity above total assets"), outcome("12", "2011-12-31", "total assets below zero"),      # company 12: both of its fiscal year ends were left out (R6)
            outcome("13", "2010-12-31", "equity above total assets"),                                                             # company 13: one was left out, another has a value
            outcome("14", "2010-12-31", "equity above total assets", "corrected: the row is read from another annual report")]    # company 14: corrected, not left out
PROFITS_R6 = [profit("12", "2010-12-31", "USD"), profit("12", "2011-12-31", "USD"), profit("13", "2010-12-31", "USD"), profit("14", "2010-12-31", "USD")]
ITEMS_R6 = [item("13", "2011-12-31", "C02", "5.00", "USD"), item("14", "2010-12-31", "C02", "5.00", "USD")]
MONTHS = ["2009-12"] + [f"{year}-{month:02d}" for year in (2010, 2011, 2012) for month in range(1, 13)]
by_unit, by_currencies, mixes = F.rules_of_the_items(ITEMS, PROFITS, SET_ASIDE)
RATES = {F.EXCHANGE.END: {"CAD": {month: 1.25 for month in MONTHS}, "USD": {}}, F.EXCHANGE.AVERAGE: {"CAD": {month: 1.25 for month in MONTHS}, "USD": {}}}
LEFT = "left out: no annual report states values for this day that can be true together"
profit_tuple = lambda value, unit, start: (value, unit, "1 read: net income", "2011-02-01", "10-K", start, "R1")
row_tuple = lambda end, name, value, unit, start="": (end, name, value, unit, "us-gaap", "Tag", "read", "2011-02-01", "10-K", "", "R1", start)
DECISIONS = {
    "one currency, a value set aside": F.decision_of("31", {"2010-12-31": profit_tuple(5.0, "USD", "2010-01-01")}, [row_tuple("2010-12-31", "C02", 9.0, "USD")],
                                                     [("2010-12-31", "C08 total: purchase obligations", 4.0, "aircraft", "USD", "us-gaap", "PurchaseObligation", "2011-02-01", "10-K", "R1")], [], RATES, LEFT)[:2],
    "two currencies that can be converted": F.decision_of("32", {"2010-12-31": profit_tuple(5.0, "CAD", "2010-01-01"), "2012-12-31": profit_tuple(6.0, "USD", "2012-01-01")}, [], [], [], RATES, LEFT)[:2],
    "two currencies, one without a rate": F.decision_of("33", {"2010-12-31": profit_tuple(5.0, "EUR", "2010-01-01"), "2012-12-31": profit_tuple(6.0, "USD", "2012-01-01")}, [], [], [], RATES, LEFT)[:2],
    "every fiscal year end left out": F.decision_of("34", {"2010-12-31": profit_tuple(5.0, "USD", "2010-01-01")}, [], [], [("2010-12-31", LEFT, "equity above total assets", "", "R1", "")], RATES, LEFT)[:2],
}
with tempfile.TemporaryDirectory() as folder:
    folder = Path(folder)
    for name, rows in (("profit.tsv", PROFITS + PROFITS_R6), ("items.tsv", ITEMS + ITEMS_R6), ("set aside.tsv", SET_ASIDE), ("outcomes.tsv", OUTCOMES)):
        with open(folder / name, "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[1 if name == "profit.tsv" else 0]), delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    (folder / "rates").mkdir()
    for kind in ("end of month", "average"):
        (folder / "rates" / f"exchange rates by the month {kind} all areas (2026-11-27).csv").write_text("FREQ,REF_AREA,CURRENCY,COLLECTION,TIME_PERIOD,OBS_VALUE\n" + "".join(f"M,CA,CAD,E,{month},1.25\n" for month in MONTHS), encoding="utf-8")
    arguments = ["find", "--list", str(folder / "list.tsv"), "--profit-table", str(folder / "profit.tsv"), "--item-table", str(folder / "items.tsv"), "--set-aside-table", str(folder / "set aside.tsv"),
                 "--outcomes-table", str(folder / "outcomes.tsv"), "--rates-folder", str(folder / "rates"), "--text-values-table", str(folder / "no table of values from report text.tsv"),
                 "--company-table", str(folder / "no company table.tsv")]   # R7 and R8 read none here (L28 and L30 test them); without the last two the tests would read the project's real tables
    # L29 (2026-12-01 at 20:09, entry 488): what a dry run prints, with the item table on disk and without it
    printed_with_items, printed_without_items = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(printed_with_items):
        F.main(arguments)
    with contextlib.redirect_stdout(printed_without_items):
        F.main([str(folder / "no item table.tsv") if previous == "--item-table" else value for previous, value in zip([""] + arguments, arguments)])
    line_of_r6 = next((line for line in printed_with_items.getvalue().splitlines() if line.startswith("found | R6,")), "")
    with contextlib.redirect_stdout(io.StringIO()):
        F.main(arguments)
        dry_run_wrote_nothing = not (folder / "list.tsv").exists()
        F.main(arguments + ["--write"])
        first = F.read_list(folder / "list.tsv")
        (folder / "profit.tsv").write_text("company_number\tfiscal_year_end\tunit\n2\t2010-12-31\tUSD\n", encoding="utf-8")   # the tables no longer show company 3 or 12
        (folder / "items.tsv").write_text("company_number\tfiscal_year_end\titem\tvalue\tunit\n2\t2010-12-31\tC02\t1.00\tUSD\n", encoding="utf-8")
        (folder / "set aside.tsv").write_text("company_number\tfiscal_year_end\titem\tvalue\tunit\n", encoding="utf-8")
        (folder / "outcomes.tsv").write_text("company_number\tfiscal_year_end\toutcome\tcontradictions\n", encoding="utf-8")
        F.main(arguments + ["--write"])
        second = F.read_list(folder / "list.tsv")
        # the command take-out, on a made-up list of companies and a made-up split of eleven companies in one stratum
        (folder / "companies.tsv").write_text("company_number\tlatest_name\tindustry_division\n" + "".join(f"{number}\tNAME {number}\tmining\n" for number in range(1, 12)), encoding="utf-8")
        spec = importlib.util.spec_from_file_location("split_tool", Path(__file__).resolve().parent / "split_tool.py")
        split_tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(split_tool)
        split_tool.command_make(argparse.Namespace(units_table=str(folder / "companies.tsv"), unit_column="company_number", stratum_column="industry_division", delimiter="\t", split_name="master", seed_text="simulated seed", share="1/5",
                                                   decided_by="test", splits_folder=str(folder / "splits"), overwrite=False))
        drawn = split_tool.read_sides(folder / "splits" / "master")
        take = ["take-out", "--list", str(folder / "list.tsv"), "--company-list", str(folder / "companies.tsv"), "--splits-folder", str(folder / "splits")]
        F.main(take)
        dry_take_out = ((folder / "companies.tsv").read_text(encoding="utf-8").count("\n") - 1, len(split_tool.read_sides(folder / "splits" / "master")))
        F.main(take + ["--overwrite"])
        companies_after = [line.split("\t")[0] for line in (folder / "companies.tsv").read_text(encoding="utf-8").splitlines()[1:]]
        units_after = split_tool.read_sides(folder / "splits" / "master")
        kept_earlier = [path.name for path in folder.glob("companies (as it stood until*).tsv")]
        earlier_rows = (folder / kept_earlier[0]).read_text(encoding="utf-8").count("\n") - 1 if kept_earlier else None
        check_after = split_tool.command_check(argparse.Namespace(split_name="master", splits_folder=str(folder / "splits")))
        F.main(take + ["--overwrite"])
        twice = ([line.split("\t")[0] for line in (folder / "companies.tsv").read_text(encoding="utf-8").splitlines()[1:]], len(list(folder.glob("companies (as it stood until*).tsv"))))
        # the command review, on a made-up file of tagged facts: company 21 has a profit and assets in one currency, company 22 has equity above total assets in its only fiscal year
        fact = lambda end, value, start=None: {**({"start": start} if start else {}), "end": end, "val": value, "accn": "R1", "form": "10-K", "filed": "2011-02-01"}
        facts_21 = {"us-gaap": {"NetIncomeLoss": {"units": {"USD": [fact("2010-12-31", 5, "2010-01-01")]}}, "Assets": {"units": {"USD": [fact("2010-12-31", 100)]}}}}
        facts_22 = {"us-gaap": {"NetIncomeLoss": {"units": {"USD": [fact("2010-12-31", 5, "2010-01-01")]}}, "Assets": {"units": {"USD": [fact("2010-12-31", 100)]}}, "StockholdersEquity": {"units": {"USD": [fact("2010-12-31", 150)]}}}}
        with zipfile.ZipFile(folder / "facts.zip", "w") as archive:
            archive.writestr("CIK0000000021.json", json.dumps({"facts": facts_21}))
            archive.writestr("CIK0000000022.json", json.dumps({"facts": facts_22}))
        (folder / "commitments.tsv").write_text("taxonomy\ttag\tfamily\ttotal_or_part\tcompanies_using_it_in_annual_reports\tlabel\n", encoding="utf-8")
        (folder / "list for the review.tsv").write_text("\t".join(F.LIST_COLUMNS) + "\n21\tR1 made up\te\tt\tf\to\n22\tR4 made up\te\tt\tf\to\n", encoding="utf-8")
        review = ["review", "--list", str(folder / "list for the review.tsv"), "--archive", str(folder / "facts.zip"), "--commitment-tags", str(folder / "commitments.tsv"), "--rates-folder", str(folder / "rates"), "--out-folder", str(folder / "other")]
        F.main(review)
        dry_review = (folder / "other").exists()
        F.main(review + ["--write"])
        review_table = next((folder / "other").glob("review of the list*.tsv"))
        reviewed = {row["company_number"]: (row["rule_in_the_list"], row["outcome"], row["reason"].split(":")[0]) for row in F.table(review_table)}
        # the command put-back, on the files of the take-out above: company 3 is marked to come back, company 12 to stay
        (folder / "review.tsv").write_text("\t".join(F.REVIEW_COLUMNS) + "\n" + f"3\tR3\t{F.PUT_BACK}\tmade up\t1\tUSD\t0\t0\t\n12\tR6\t{F.STAYS}\tmade up\t0\t\t0\t0\t\n", encoding="utf-8")
        full = folder / kept_earlier[0]
        back = ["put-back", "--list", str(folder / "list.tsv"), "--review-table", str(folder / "review.tsv"), "--company-list", str(folder / "companies.tsv"), "--full-company-list", str(full),
                "--splits-folder", str(folder / "splits"), "--out-folder", str(folder / "other")]
        F.main(back)
        dry_back = (sorted(F.read_list(folder / "list.tsv"), key=int), len(split_tool.read_sides(folder / "splits" / "master")))
        F.main(back + ["--overwrite"])
        list_after_back = sorted(F.read_list(folder / "list.tsv"), key=int)
        companies_after_back = [line.split("\t")[0] for line in (folder / "companies.tsv").read_text(encoding="utf-8").splitlines()[1:]]
        units_after_back = split_tool.read_sides(folder / "splits" / "master")
        check_after_back = split_tool.command_check(argparse.Namespace(split_name="master", splits_folder=str(folder / "splits")))
        kept_lists = [path.name for path in (folder / "other").glob("list (as it stood until*).tsv")]
        put_back_tables = [path.name for path in (folder / "other").glob("companies put back on *.tsv")]
CASES = [
    ("L01", "a unit of three capital letters is a currency; shares, a ratio and a word are not", [F.is_currency(unit) for unit in ("USD", "CAD", "shares", "USD/shares", "aircraft", "usd", "Decimal")], [True, True, False, False, False, False, False]),
    ("L02", "a money unit of stage 6: no ratio, not shares, not a pure number", [F.is_a_money_unit(unit) for unit in ("USD", "aircraft", "shares", "pure", "USD/shares")], [True, True, False, False, False]),
    ("L03", "the spans of the currencies, in the order of their first year", F.spans({"2012-12-31": "USD", "2010-12-31": "CAD", "2011-12-31": "CAD"}), "CAD 2010-12-31 to 2011-12-31 (2); USD 2012-12-31 to 2012-12-31 (1)"),
    ("L04", "the profit in more than one currency (the condition of R1) is found for the company whose profit changes currency", F.rule_profit(PROFITS), {"1": "profit in CAD 2010-12-31 to 2011-12-31 (2); USD 2012-12-31 to 2012-12-31 (1)"}),
    ("L05", "the class of R2 is found: the purchase obligation in a unit that is no currency, in the table of item values and in the table of values set aside", by_unit,
     {"4": "C08 total: purchase obligations, fiscal year end 2010-12-31: 240.00 aircraft", "6": "C08 total: purchase obligations, fiscal year end 2010-12-31: 37.00 Decimal"}),
    ("L06", "the class of R5 (another item in a unit that is no currency; M3) and the class of R4 (values set aside; M4) are told apart, with what was found as evidence", {company: kinds for company, kinds in sorted(mixes.items())},
     {"5": {"M3": "C05, fiscal year end 2010-12-31: 3.00 item"}, "7": {"M4": "2 values set aside; for example H03, fiscal year end 2010-12-31: 65.00 CAD"}}),
    ("L07", "a dry run writes no list", dry_run_wrote_nothing, True),
    ("L08", "the list after the first writing under the rules of entry 474: the company with values in two currencies of which one cannot be converted (R3), and the company without a row (R6)",
     {company: row["rule"][:2] for company, row in first.items()}, {"3": "R3", "12": "R6"}),
    ("L09", "the list only grows by the command find: a company that the tables no longer show stays listed", sorted(second, key=int), ["3", "12"]),
    ("L10", "not listed: a company whose profit changes currency and whose values can all be converted (1), one whose items change currency (2), and the companies of the classes of R2, R4 and R5 (4, 5, 6, 7)",
     [company for company in ("1", "2", "4", "5", "6", "7") if company in first], []),
    ("L11", "rows to add leave out what the list holds", [row["company_number"] for row in F.new_rows({"1": ("r", "e", "t"), "9": ("r", "e", "t")}, {"1": {}}, "now")], ["9"]),
    ("L12", "values in more than one currency over the fiscal years (the condition of R3) are found: an item that changes currency (company 2), a profit in another currency than an item (company 3), and the company of R1 too",
     by_currencies, {"1": "values in CAD 2010-12-31 to 2011-12-31 (2); USD 2012-12-31 to 2012-12-31 (1)", "2": "values in CAD 2011-12-31 to 2011-12-31 (1); USD 2010-12-31 to 2011-12-31 (2)", "3": "values in EUR 2010-06-30 to 2010-06-30 (1); USD 2010-06-30 to 2010-06-30 (1)"}),
    ("L13", "each row of the list names the order that its rule comes from", {company: row["ordered_in"][17:26] for company, row in first.items()}, {"3": "entry 474", "12": "entry 465"}),
    ("L14", "take-out without --overwrite writes nothing", dry_take_out, (11, 11)),
    ("L15", "take-out takes the listed companies out of the list of companies and of the units of the split; the earlier list of companies is kept with all its rows",
     (companies_after, sorted(units_after, key=int), earlier_rows), ([str(number) for number in range(1, 12) if number != 3], [str(number) for number in range(1, 12) if number != 3], 11)),
    ("L16", "every company that stays keeps the side it was drawn, and the check of the split passes on the units in force and the units taken out together", ([drawn[unit] == units_after[unit] for unit in sorted(units_after)], check_after), ([True] * 10, 0)),
    ("L17", "take-out a second time changes nothing and keeps no further copy", twice, ([str(number) for number in range(1, 12) if number != 3], 1)),
    ("L18", "the record of a take-out names the entries of the decision record under which companies left (482 and 483 since rule R7, 490 since rule R8)", F.TAKE_OUT_DECIDED_BY, "the student; decision record, entries 459, 461, 465, 482, 483 and 490"),
    ("L19", "R6 finds the company whose every fiscal year end was left out by stage 6, with the contradiction of each; not a company with another fiscal year end that has a value, and not a company whose fiscal year end was corrected",
     F.rule_no_row(PROFITS + PROFITS_R6, ITEMS + ITEMS_R6, OUTCOMES), {"12": "fiscal year end 2010-12-31: equity above total assets; fiscal year end 2011-12-31: total assets below zero"}),
    ("L20", "R6: a company with a fiscal year end left out and a profit of another fiscal year, which gives a row, is not found", F.rule_no_row(PROFITS_R6 + [profit("12", "2012-12-31", "USD")], ITEMS_R6, OUTCOMES), {}),
    ("L21", "values that cannot be converted into U.S. dollars: a currency without a rate, a unit that is no currency, a period with a month without a rate; not a currency with rates, not the dollar, not shares",
     F.dollar_gaps([{"company_number": "8", "fiscal_year_end": "2010-12-31", "unit": "CAD", "item": "C02"}, {"company_number": "8", "fiscal_year_end": "2010-12-31", "unit": "USD", "item": "C02"},
                    {"company_number": "8", "fiscal_year_end": "2010-12-31", "unit": "shares", "item": "C10_issued"}, {"company_number": "9", "fiscal_year_end": "2010-12-31", "unit": "EUR", "item": "C02"},
                    {"company_number": "9", "fiscal_year_end": "2010-12-31", "unit": "aircraft", "item": "C08 total: purchase obligations"},
                    {"company_number": "10", "fiscal_year_end": "2013-03-31", "unit": "CAD", "item": "profit", "period_start": "2012-04-01"}], RATES),
     {"9": ["C02, fiscal year end 2010-12-31: EUR", "C08 total: purchase obligations, fiscal year end 2010-12-31: aircraft"], "10": ["profit, fiscal year end 2013-03-31: CAD"]}),
    ("L22", "the decision of the review: values in one currency come back, with a value set aside; values in two currencies come back where every one can be converted; they stay out where one cannot; a company without a row stays out",
     {case: (outcome, reason.split(";")[0].split(":")[0]) for case, (outcome, reason) in DECISIONS.items()},
     {"one currency, a value set aside": (F.PUT_BACK, "values in one currency"), "two currencies that can be converted": (F.PUT_BACK, "values in 2 currencies, every one of which can be converted into U.S. dollars"),
      "two currencies, one without a rate": (F.STAYS, "R1 or R3"), "every fiscal year end left out": (F.STAYS, "R6")}),
    ("L23", "the command review reads the file of tagged facts with stage 4's and stage 6's own functions: the company with values in one currency comes back, the company with equity above total assets in its only fiscal year stays (R6); a dry run writes nothing",
     (reviewed, dry_review), ({"21": ("R1", F.PUT_BACK, "values in one currency"), "22": ("R4", F.STAYS, "R6")}, False)),
    ("L24", "put-back without --overwrite writes nothing", dry_back, (["3", "12"], 10)),
    ("L25", "put-back takes the company out of the list, writes the list of companies anew from the full list without the companies that stay listed, and puts its unit back into the split with the side it was drawn",
     (list_after_back, companies_after_back, sorted(units_after_back, key=int), units_after_back.get("3") == drawn["3"]), (["12"], [str(number) for number in range(1, 12)], [str(number) for number in range(1, 12)], True)),
    ("L26", "the check of the split passes after the put-back", check_after_back, 0),
    ("L27", "the earlier list and the table of the companies put back are kept beside the outputs", (len(kept_lists), len(put_back_tables)), (1, 1)),
    ("L28", "R7 (2026-12-01, entries 482 and 483): a company with a measure value of report text printed without a level in units; not a helper value, not a value with a level, not a row without a number",
     F.rule_no_scale([{"company_number": "30", "item": "equity", "year": "2010", "number_with_its_sign": "200", "value_in_units": ""},
                      {"company_number": "30", "item": "net_income", "year": "2010", "number_with_its_sign": "5", "value_in_units": ""},
                      {"company_number": "31", "item": "total_liabilities_and_equity", "year": "2010", "number_with_its_sign": "500", "value_in_units": ""},
                      {"company_number": "32", "item": "equity", "year": "2010", "number_with_its_sign": "200", "value_in_units": "200000.00"},
                      {"company_number": "33", "item": "revenue", "year": "2010", "number_with_its_sign": "", "value_in_units": ""}]),
     {"30": "2 values of measures without a scale, for example C03 2010 printed 200"}),
    ("L29", "a dry run with the item table on disk prints no note that it is missing, and R6 counts its company (12); without the item table the note is printed (a fault of 17:39 to 20:08 on 2026-12-01, entry 488)",
     ("the item table is not on disk" in printed_with_items.getvalue(), line_of_r6.endswith("| companies 1 | of them not yet in the list 1"), "the item table is not on disk" in printed_without_items.getvalue()), (False, True, True)),
    ("L30", "R8 (2026-12-01 at 21:12, entry 490): an equity placed from report text below a thousandth of total assets (3 against 9,816,961; 0 against 5,159,237); not a tagged equity, not one of a thousandth or more, not a row without total assets",
     F.rule_near_zero_equity([{"company_number": "41", "fiscal_year_end": "2016-01-31", "C02_total_assets": "9816961.00", "C03_equity": "3.00", "values_read_from_report_text": "C03"},
                              {"company_number": "42", "fiscal_year_end": "2009-10-31", "C02_total_assets": "5159237.00", "C03_equity": "0.00", "values_read_from_report_text": "C03 H03"},
                              {"company_number": "43", "fiscal_year_end": "2010-12-31", "C02_total_assets": "1000.00", "C03_equity": "0.50", "values_read_from_report_text": ""},
                              {"company_number": "44", "fiscal_year_end": "2010-12-31", "C02_total_assets": "1000.00", "C03_equity": "1.00", "values_read_from_report_text": "C03"},
                              {"company_number": "45", "fiscal_year_end": "2010-12-31", "C02_total_assets": "", "C03_equity": "0.00", "values_read_from_report_text": "C03"}]),
     {"41": "1 fiscal years with an equity placed from report text below a thousandth of total assets, for example 2016-01-31: equity 3.00 against total assets 9816961.00",
      "42": "1 fiscal years with an equity placed from report text below a thousandth of total assets, for example 2009-10-31: equity 0.00 against total assets 5159237.00"}),
]
failed = 0
for index, (identifier, what, got, expected) in enumerate(sorted(CASES)):
    if PLANT and index == 3:
        expected = {}
    ok = got == expected
    failed += not ok
    print(f"{identifier} | {what} | {got!r} | {expected!r} | {'pass' if ok else 'FAIL'}")
print(f"tests | {len(CASES)} | failed | {failed}")
sys.exit(1 if failed else 0)
