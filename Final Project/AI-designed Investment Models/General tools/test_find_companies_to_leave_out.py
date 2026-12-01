#!/usr/bin/env python3
"""Tests of `find_companies_to_leave_out.py` on made-up inputs (SIMULATED; no value comes from a downloaded file). Written by the AI (Claude Fable 5.2) on 2026-11-30 (decision record, entry 459);
changed on 2026-12-01 with the program (entry 465): the companies of the classes M3 and M4 are no longer written out as counted, they are listed under the rules R5 and R4 (L06, L08, L09, L10, L13, L15 to L18),
and a company whose every fiscal year end was left out by stage 6 is listed under rule R6 (L19, L20).

Prints labels and data only. With `--plant-error` one expected value is made wrong, to show that the tests can fail.
"""
import csv
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import find_companies_to_leave_out as F  # noqa: E402

PLANT = "--plant-error" in sys.argv
profit = lambda company, end, unit: {"company_number": company, "fiscal_year_end": end, "unit": unit}
item = lambda company, end, name, value, unit: {"company_number": company, "fiscal_year_end": end, "item": name, "value": value, "unit": unit}
PROFITS = [profit("1", "2010-12-31", "CAD"), profit("1", "2011-12-31", "CAD"), profit("1", "2012-12-31", "USD"),      # company 1: the profit changes currency
           profit("2", "2010-12-31", "USD"), profit("2", "2011-12-31", "USD"),                                      # company 2: one currency
           profit("3", "2010-06-30", "EUR"),                                                                        # company 3: one year only
           profit("4", "2010-12-31", "USD"), profit("4", "2011-12-31", "USD")]
ITEMS = [item("2", "2010-12-31", "C02", "100.00", "USD"), item("2", "2011-12-31", "C02", "90.00", "CAD"),              # company 2: total assets change currency (M1)
         item("3", "2010-06-30", "C02", "5.00", "USD"),                                                              # company 3: assets in USD beside a profit in EUR (M2)
         item("4", "2010-12-31", "C08 total: purchase obligations", "240.00", "aircraft"),                           # company 4: a count of aircraft (R2)
         item("4", "2010-12-31", "C02", "7.00", "USD"), item("4", "2010-12-31", "C10_issued", "9.00", "shares"),
         item("5", "2010-12-31", "C05", "3.00", "item"),                                                             # company 5: another item in a unit that is no currency (M3)
         item("6", "2010-12-31", "C02", "1.00", "USD"), item("6", "2010-12-31", "C04", "1.00", "USD/shares")]        # company 6: nothing
SET_ASIDE = [item("6", "2010-12-31", "C08 total: purchase obligations", "37.00", "Decimal"),                           # company 6: a purchase obligation that stage 6 set aside, in a unit that is no currency (R2)
             item("7", "2010-12-31", "H03", "65.00", "CAD"), item("7", "2011-12-31", "H03", "66.00", "CAD")]                  # company 7: two values set aside in another currency (M4)
outcome = lambda company, end, what, kind="left out: no annual report states values for this day that can be true together": {"company_number": company, "fiscal_year_end": end, "outcome": kind, "contradictions": what}
OUTCOMES = [outcome("12", "2010-12-31", "equity above total assets"), outcome("12", "2011-12-31", "total assets below zero"),      # company 12: both of its fiscal year ends were left out (R6)
            outcome("13", "2010-12-31", "equity above total assets"),                                                             # company 13: one was left out, another has a value
            outcome("14", "2010-12-31", "equity above total assets", "corrected: the row is read from another annual report")]    # company 14: corrected, not left out
PROFITS_R6 = [profit("12", "2010-12-31", "USD"), profit("12", "2011-12-31", "USD"), profit("13", "2010-12-31", "USD"), profit("14", "2010-12-31", "USD")]
ITEMS_R6 = [item("13", "2011-12-31", "C02", "5.00", "USD"), item("14", "2010-12-31", "C02", "5.00", "USD")]
by_unit, by_currencies, mixes = F.rules_of_the_items(ITEMS, PROFITS, SET_ASIDE)
with tempfile.TemporaryDirectory() as folder:
    folder = Path(folder)
    for name, rows in (("profit.tsv", PROFITS + PROFITS_R6), ("items.tsv", ITEMS + ITEMS_R6), ("set aside.tsv", SET_ASIDE), ("outcomes.tsv", OUTCOMES)):
        with open(folder / name, "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[1 if name == "profit.tsv" else 0]), delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    arguments = ["find", "--list", str(folder / "list.tsv"), "--profit-table", str(folder / "profit.tsv"), "--item-table", str(folder / "items.tsv"), "--set-aside-table", str(folder / "set aside.tsv"), "--outcomes-table", str(folder / "outcomes.tsv")]
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        F.main(arguments)
        dry_run_wrote_nothing = not (folder / "list.tsv").exists()
        F.main(arguments + ["--write"])
        first = F.read_list(folder / "list.tsv")
        (folder / "profit.tsv").write_text("company_number\tfiscal_year_end\tunit\n2\t2010-12-31\tUSD\n", encoding="utf-8")   # the tables no longer show company 1 or 4
        (folder / "items.tsv").write_text("company_number\tfiscal_year_end\titem\tvalue\tunit\n2\t2010-12-31\tC02\t1.00\tUSD\n", encoding="utf-8")
        (folder / "set aside.tsv").write_text("company_number\tfiscal_year_end\titem\tvalue\tunit\n", encoding="utf-8")
        (folder / "outcomes.tsv").write_text("company_number\tfiscal_year_end\toutcome\tcontradictions\n", encoding="utf-8")
        F.main(arguments + ["--write"])
        second = F.read_list(folder / "list.tsv")
        # the command take-out, on a made-up list of companies and a made-up split of nine companies in one stratum
        (folder / "companies.tsv").write_text("company_number\tlatest_name\tindustry_division\n" + "".join(f"{number}\tNAME {number}\tmining\n" for number in range(1, 12)), encoding="utf-8")
        import argparse, importlib.util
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
CASES = [
    ("L01", "a unit of three capital letters is a currency; shares, a ratio and a word are not", [F.is_currency(unit) for unit in ("USD", "CAD", "shares", "USD/shares", "aircraft", "usd", "Decimal")], [True, True, False, False, False, False, False]),
    ("L02", "a money unit of stage 6: no ratio, not shares, not a pure number", [F.is_a_money_unit(unit) for unit in ("USD", "aircraft", "shares", "pure", "USD/shares")], [True, True, False, False, False]),
    ("L03", "the spans of the currencies, in the order of their first year", F.spans({"2012-12-31": "USD", "2010-12-31": "CAD", "2011-12-31": "CAD"}), "CAD 2010-12-31 to 2011-12-31 (2); USD 2012-12-31 to 2012-12-31 (1)"),
    ("L04", "R1 finds only the company whose profit changes currency", F.rule_profit(PROFITS), {"1": "profit in CAD 2010-12-31 to 2011-12-31 (2); USD 2012-12-31 to 2012-12-31 (1)"}),
    ("L05", "R2 finds the purchase obligation in a unit that is no currency, in the table of item values and in the table of values set aside", by_unit,
     {"4": "C08 total: purchase obligations, fiscal year end 2010-12-31: 240.00 aircraft", "6": "C08 total: purchase obligations, fiscal year end 2010-12-31: 37.00 Decimal"}),
    ("L06", "the class of rule R5 (another item in a unit that is no currency; M3) and the class of rule R4 (values set aside in another currency; M4) are told apart, with what was found as evidence", {company: kinds for company, kinds in sorted(mixes.items())},
     {"5": {"M3": "C05, fiscal year end 2010-12-31: 3.00 item"}, "7": {"M4": "2 values set aside; for example H03, fiscal year end 2010-12-31: 65.00 CAD"}}),
    ("L07", "a dry run writes no list", dry_run_wrote_nothing, True),
    ("L08", "the list after the first writing: the companies of R1 to R5 with their rules, and R1 before R3 for a company under both", {company: row["rule"][:2] for company, row in first.items()}, {"1": "R1", "2": "R3", "3": "R3", "4": "R2", "5": "R5", "6": "R2", "7": "R4", "12": "R6"}),
    ("L09", "the list only grows: a company that the tables no longer show stays listed", sorted(second, key=int), ["1", "2", "3", "4", "5", "6", "7", "12"]),
    ("L10", "since 2026-12-01 the companies of the two classes that were only counted are listed, each with the table it was found in and its evidence", [(first[company]["found_in"], first[company]["evidence"]) for company in ("5", "7")],
     [("items.tsv", "C05, fiscal year end 2010-12-31: 3.00 item"), ("set aside.tsv", "2 values set aside; for example H03, fiscal year end 2010-12-31: 65.00 CAD")]),
    ("L11", "rows to add leave out what the list holds", [row["company_number"] for row in F.new_rows({"1": ("r", "e", "t"), "9": ("r", "e", "t")}, {"1": {}}, "now")], ["9"]),
    ("L12", "R3 finds a company whose values stand in more than one currency over its fiscal years: an item that changes currency (company 2), a profit in another currency than an item (company 3), and the company of R1 too",
     by_currencies, {"1": "values in CAD 2010-12-31 to 2011-12-31 (2); USD 2012-12-31 to 2012-12-31 (1)", "2": "values in CAD 2011-12-31 to 2011-12-31 (1); USD 2010-12-31 to 2011-12-31 (2)", "3": "values in EUR 2010-06-30 to 2010-06-30 (1); USD 2010-06-30 to 2010-06-30 (1)"}),
    ("L14", "take-out without --overwrite writes nothing", dry_take_out, (11, 11)),
    ("L15", "take-out takes the listed companies out of the list of companies and of the units of the split; the earlier list of companies is kept with all its rows", (companies_after, sorted(units_after, key=int), earlier_rows), (["8", "9", "10", "11"], ["8", "9", "10", "11"], 11)),
    ("L16", "every company that stays keeps the side it was drawn, and the check of the split passes on the units in force and the units taken out together", ([drawn[unit] == units_after[unit] for unit in sorted(units_after)], check_after), ([True] * 4, 0)),
    ("L17", "take-out a second time changes nothing and keeps no further copy", twice, (["8", "9", "10", "11"], 1)),
    ("L13", "each row of the list names the order that its rule comes from", {company: row["ordered_in"][17:26] for company, row in first.items()}, {"1": "entry 459", "2": "entry 461", "3": "entry 461", "4": "entry 459", "5": "entry 465", "6": "entry 459", "7": "entry 465", "12": "entry 465"}),
    ("L19", "R6 finds the company whose every fiscal year end was left out by stage 6, with the contradiction of each; not a company with another fiscal year end that has a value, and not a company whose fiscal year end was corrected",
     F.rule_no_row(PROFITS + PROFITS_R6, ITEMS + ITEMS_R6, OUTCOMES), {"12": "fiscal year end 2010-12-31: equity above total assets; fiscal year end 2011-12-31: total assets below zero"}),
    ("L20", "R6: a company with a fiscal year end left out and a profit of another fiscal year, which gives a row, is not found", F.rule_no_row(PROFITS_R6 + [profit("12", "2012-12-31", "USD")], ITEMS_R6, OUTCOMES), {}),
    ("L18", "the record of a take-out names the three entries of the decision record under which companies leave", F.TAKE_OUT_DECIDED_BY, "the student; decision record, entries 459, 461 and 465"),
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
