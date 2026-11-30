#!/usr/bin/env python3
"""Checks the numbers of `note (written by the AI, 2026-11-30).md` of this folder against the tables and the printed output of `options_for_coverage.py`, and recomputes with its own lines what does not depend on the price files of the moment.

Written by the AI (Claude Fable 5.2) on 2026-11-30 (the student's rule on numeric checks, decision record, entry 20).
Each check has a name, the value the note states, the value found here, and the text that must stand in the note.
"table": the rows of the note's tables are built here from the tables that `options_for_coverage.py` wrote in its run named in RUN_OUTPUT, and each row must stand in the note word for word. "printed output": read from that run's printed lines. These depend on the price files that were on disk at the time of the run, so they cannot be recomputed later; the check ties the note to the run.
"computed here": recomputed with this script's own lines from the project's tables or by arithmetic: the covered companies, the operating businesses and the companies with two fiscal years of profit in a row among them, the companies outside coverage by reason, the months that a number of symbols takes, the factors of the standard error, the arithmetic on fifths. Seven pure functions of the program are tried on made-up values.
`--print-rows` prints the rows of the note's tables as this script builds them (the AI pasted them into the note) and checks nothing.
`--plant-error NAME` makes the stated value of that check wrong, to show that the check can fail; `--plant-error-in-rows` changes one digit in every table row expected, so every row check must fail.
It reads tables and writes nothing. Bounds: the largest input is the profit table (about 10 MB), read row by row. Output: one labelled line per check. Exit code 1 if a check fails.
"""
from __future__ import annotations

import csv
import importlib.util
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
RUN_OUTPUT = HERE / "run of 2026-11-30 11.50 (output of the program).txt"
NOTE_PATH = HERE / "note (written by the AI, 2026-11-30).md"
PRINT_ROWS = "--print-rows" in sys.argv
NOTE = NOTE_PATH.read_text(encoding="utf-8") if NOTE_PATH.is_file() else ""
PRINTED = RUN_OUTPUT.read_text(encoding="utf-8").splitlines()
NOT_OPERATING = ("shell company formed to buy a business", "commodity pool or trust holding one asset")
PLANT = sys.argv[sys.argv.index("--plant-error") + 1] if "--plant-error" in sys.argv else ""
PLANT_ROWS = "--plant-error-in-rows" in sys.argv
results = []


def table(path: Path, delimiter: str = "\t") -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter=delimiter))


def check(name: str, stated, found, in_note: str | list[str] = "", source: str = "computed here") -> None:
    if name == PLANT:
        stated = stated + 1 if isinstance(stated, (int, float)) else str(stated) + " (planted)"
    texts = [in_note] if isinstance(in_note, str) else in_note
    missing = [text for text in texts if text and text not in NOTE]
    results.append((name, stated, found, stated == found and not missing, source, missing))


def printed_line(start: str) -> str:
    return next(line for line in PRINTED if line.startswith(start))


def after(line: str, label: str) -> str:
    """The text that follows a label in a printed line, up to the next ' | ' or the end."""
    return line.split(label, 1)[1].strip().split(" | ")[0].strip()


def thousands(value) -> str:
    return f"{int(value):,}"


rows_expected: list[tuple[str, str]] = []      # (which table of the note, the row as it must stand in the note)


def row(which: str, cells: list) -> None:
    rows_expected.append((which, "| " + " | ".join(str(cell) for cell in cells) + " |"))


# ---------------------------------------------------------------- seven pure functions of the program, on made-up values
spec = importlib.util.spec_from_file_location("options_for_coverage", HERE / "options_for_coverage.py")
program = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = program
spec.loader.exec_module(program)
check("pure function: months at the first provider for 0, 1, 500, 501 and 9,557 symbols", (0, 1, 1, 2, 20), tuple(program.months_at_the_first_provider(symbols) for symbols in (0, 1, 500, 501, 9557)))
check("pure function: months with both providers for (1250, 750), (1251, 750), (2000, 100) and (0, 0)", (1, 2, 4, 0), tuple(program.months_with_both_providers(symbols, current) for symbols, current in ((1250, 750), (1251, 750), (2000, 100), (0, 0))))
check("pure function: the fifth of -1, 0, 0.5, 1 and of no value, with the cut points 0, 0.25, 0.5, 0.75", ("1st fifth", "2nd fifth", "4th fifth", "5th fifth", "no value"), tuple(program.fifth_of(value, [0.0, 0.25, 0.5, 0.75]) for value in (-1, 0, 0.5, 1, None)))
made_up = [{"id": "a", "missing": ["A"]}, {"id": "b", "missing": ["B", "C"]}, {"id": "c", "missing": ["C"]}, {"id": "d", "missing": ["D", "E", "F"]}, {"id": "e", "missing": ["G"]}]
check("pure function: the companies of an order that fit into 3 symbols, and the symbols used", (["a", "b", "c"], 3), ([unit["id"] for unit in program.prefix(made_up, 3)[0]], program.prefix(made_up, 3)[1]))
made_up_prices = [("2010-12-31", 10.0), ("2011-06-30", 99.0), ("2011-12-30", 20.0), ("2012-12-31", 20.0), ("2013-12-31", 0.0), ("2014-12-31", 5.0), ("2015-03-31", 10.0)]
check("pure function: yearly changes of the logarithm of made-up prices (2011 doubles, 2012 stays, 2013 has no price above zero, 2015 doubles on 2014)", {2011: round(math.log(2), 12), 2012: 0.0, 2015: round(math.log(2), 12)}, {year: round(change, 12) for year, change in program.yearly_price_changes(made_up_prices, 2010, 2025).items()})
fractions = {"a": 0.9, "b": 0.5, "c": 0.4, "d": 0.3}
check("pure function: an order by chance in proportion to size (keyed fractions 0.9, 0.5, 0.4, 0.3 and sizes 10, 1, 0, 2)", ["a", "d", "b"], [unit["id"] for unit in program.order_by_chance([{"id": "a", "size": 10}, {"id": "b", "size": 1}, {"id": "c", "size": 0}, {"id": "d", "size": 2}], lambda unit: unit["size"], lambda text: fractions[text.rsplit("|", 1)[1]])])
check("pure function: cells of an order, cells of two or more, cells in keyed order (made-up)", (2, 2, 1), program.stands_in_keyed_order([{"id": "a", "cell": 1}, {"id": "b", "cell": 1}, {"id": "d", "cell": 2}, {"id": "c", "cell": 2}], lambda unit: unit["cell"], lambda text: {"a": 0.1, "b": 0.2, "c": 0.3, "d": 0.4}[text]))

# ---------------------------------------------------------------- recomputed here from the project's tables
coverage = table(VARIANT / "Processed data" / "Collection coverage" / "companies.tsv")
covered = {line["company_number"] for line in coverage if line["covered"] == "yes"}
all_companies = {line["company_number"]: line for line in table(VARIANT / "Ad hoc" / "2026-11-27 Philippines, missing economy data, progress and cost" / "companies - home economy and completeness.tsv")}
company_rows = {number: line for number, line in all_companies.items() if number in covered}
operating = {number for number, line in company_rows.items() if line["finer_kind"] not in NOT_OPERATING and line["kind"] not in NOT_OPERATING}
years_by_company: dict[str, dict[int, str]] = defaultdict(dict)
with open(VARIANT / "Processed data" / "Company profit" / "profit by company and year.tsv", encoding="utf-8", newline="") as handle:
    for line in csv.DictReader(handle, delimiter="\t"):
        if 2010 <= int(line["fiscal_year_end"][:4]) <= 2025:
            years_by_company[line["company_number"]][int(line["fiscal_year_end"][:4])] = line["unit"]
every_pair = {number for number, by_year in years_by_company.items() if any(by_year.get(year - 1) == unit for year, unit in by_year.items())}
with_a_pair = every_pair & covered
check("covered companies", 16171, len(covered), "16,171 covered companies")
check("covered and an operating business", 14915, len(operating), "14,915")
check("covered and two fiscal years of profit in a row", 14524, len(with_a_pair), "14,524")
check("covered, an operating business and two fiscal years of profit in a row", 13692, len(operating & with_a_pair), "13,692")
check("covered companies that are no operating business or have no two fiscal years of profit in a row", 2479, len(covered - (operating & with_a_pair)), "2,479")
check("covered companies that are no operating business", 1256, len(covered - operating), "1,256")
check("covered companies without two fiscal years of profit in a row", 1647, len(covered - with_a_pair), "1,647")
check("covered companies that are neither", 424, len(covered - operating - with_a_pair), "424")
check("companies of the list and companies outside coverage", (21317, 5146), (len(coverage), len(coverage) - len(covered)), ["21,317", "5,146"])
reasons = Counter(line["reason"] for line in coverage if line["covered"] != "yes")
check("companies outside coverage by reason: no home economy; tagged facts without profit by fiscal year; waiting for an agent read; tier E; statement files only; report text read by an agent; tier D", (2966, 1378, 722, 56, 10, 7, 7),
      tuple(next(count for reason, count in reasons.items() if text in reason) for text in ("no home economy", "tagged facts, no profit by fiscal year", "waiting for an agent read", "tier E", "statement files only", "report text, read by an agent", "tier D")))
outside_numbers = {reason: {line["company_number"] for line in coverage if line["covered"] != "yes" and line["reason"] == reason} for reason in reasons}
for text, stated_profit, stated_pairs, stated_symbol in (("no home economy", 262, 214, 326), ("waiting for an agent read", 0, 0, 49), ("tagged facts, no profit by fiscal year", 0, 0, 407), ("tier E", 53, 51, 30), ("tier D", 7, 7, 4)):
    numbers = next(members for reason, members in outside_numbers.items() if text in reason)
    check(f"outside coverage, {text}: with a fiscal year of profit in the profit table; with two in a row; with a symbol in the key", (stated_profit, stated_pairs, stated_symbol),
          (sum(1 for number in numbers if int(all_companies[number]["profit_years_2010_2025"] or 0) > 0), len(numbers & every_pair), sum(1 for number in numbers if int(all_companies[number]["symbols"] or 0) > 0)))

# ---------------------------------------------------------------- arithmetic that the note states
check("the standard error of a company-level relation, times that of all 8,563 served companies, with 8,166, 5,954, 2,117 and 5,617 companies", ("1.02", "1.20", "2.01", "1.23"), tuple(f"{math.sqrt(8563 / kept):.2f}" for kept in (8166, 5954, 2117, 5617)))
t2, v1 = float(after(printed_line("widest set"), "T2")), float(after(printed_line("widest set"), "V1"))
check("one more pair in a cell of 5 pairs against one more in a cell of 4,500: (T2 * 4500 + V1)^2 / (T2 * 5 + V1)^2, rounded to tens", 250, round(((t2 * 4500 + v1) / (t2 * 5 + v1)) ** 2 / 10) * 10, "about 250 times")
check("T2 and V1 of the run", ("8.426", "2498.3"), (after(printed_line("widest set"), "T2"), after(printed_line("widest set"), "V1")), "T2 = 8.426 and V1 = 2498.3", "printed output")
inner = lambda low, high: (high ** 3 - low ** 3) / (3 * (high - low))          # the mean of x^2 for x uniform between low and high
outer, second, middle = inner(0.3, 0.5), inner(0.1, 0.3), inner(-0.1, 0.1)
check("the mean squared deviation of a score spread evenly between 0 and 1: 1 / 12", "0.0833", f"{(2 * outer + 2 * second + middle) / 5:.4f}", "0.0833")
check("the same when only the lowest and the highest fifth are taken, and its factor", ("0.1633", "1.96"), (f"{outer:.4f}", f"{outer * 12:.2f}"), ["0.1633", "1.96 times"])
check("the same when the lowest and the highest fifth are taken twice as often as the others, and its factor", ("0.1062", "1.27"), (f"{(4 * outer + 2 * second + middle) / 7:.4f}", f"{(4 * outer + 2 * second + middle) / 7 * 12:.2f}"), ["0.1062", "1.27 times"])
check("a company with 15 years as a number of companies: 15 / (1 + 14 * 0.0596) and 15 / (1 + 14 * 0.5642); the limits 1 / 0.0596 and 1 / 0.5642", ("8.18", "1.69", "16.8", "1.77"), (f"{15 / (1 + 14 * 0.0596):.2f}", f"{15 / (1 + 14 * 0.5642):.2f}", f"{1 / 0.0596:.1f}", f"{1 / 0.5642:.2f}"), ["8.18", "1.69", "16.8", "1.77"])

check("a company with 3 years as a number of companies: 3 / (1 + 2 * 0.0596) and 3 / (1 + 2 * 0.5642)", ("2.68", "1.41"), (f"{3 / (1 + 2 * 0.0596):.2f}", f"{3 / (1 + 2 * 0.5642):.2f}"), ["2.68", "1.41"])
check("months at 500 symbols a month for 9,975 symbols and for 2,500; months' worth of 1,043 symbols", (20, 5, "2.1"), (math.ceil(9975 / 500), math.ceil(2500 / 500), f"{1043 / 500:.1f}"), ["20 months", "five months", "2.1 months' worth"])
rows_by_company = Counter(line["company_number"] for line in table(VARIANT / "Processed data" / "Tables of measures" / "company measures from report text.tsv"))
check("covered companies in the table of measures from report text; with one row; with more than one", (927, 826, 101), (len(rows_by_company), sum(1 for count in rows_by_company.values() if count == 1), sum(1 for count in rows_by_company.values() if count > 1)), ["826 have one row", "101 have more than one"])
check("GDP growth held within these two values in the run", "-3.47 and 8.26", after(printed_line("widest set"), "GDP growth held within"), "(-3.47 and 8.26)", "printed output")
check("mean years in the next 500 symbols when every company counts once", "5.69", next(line["mean_fiscal_years_with_profit_and_a_listed_price"] for line in table(HERE / "orders - what the first symbols hold under each order.tsv") if line["order"].startswith("the queue with every company counted once (") and line["symbols_allowed"] == "500"), "a mean of 5.69", "table")
check("companies that are no operating business among the served companies with a fiscal year beside a listed price, and the symbols they take: 8,166 - 7,563 and 9,557 - 8,735", (603, 822), (8166 - 7563, 9557 - 8735), ["603", "822"])
check("companies of the United States among the served companies, and their percent", (6946, "81"), (8563 - 1617, f"{(8563 - 1617) / 8563 * 100:.0f}"), ["6,946", "81 percent"])
check("companies outside the United States in the next 500 symbols of the queue as built, percent of its 407; among all 8,219 to fetch, percent", ("86", "16"), (f"{348 / 407 * 100:.0f}", f"{1338 / 8219 * 100:.0f}"), ["86 percent", "16 percent"])
evidence = " ".join((VARIANT / "Log evidence" / "Your messages word for word (2026-11-30, twenty-eighth copy, transcript beginning 97b6682f).md").read_text(encoding="utf-8").split())
quoted = re.findall("\u201c([^\u201d]*)\u201d", NOTE)
check("passages in curly quotation marks in the note, and those of them that stand word for word in the copy of the student's messages", (2, 2), (len(quoted), sum(1 for passage in quoted if " ".join(passage.split()) in evidence)))

# ---------------------------------------------------------------- the run's printed lines
first = printed_line("covered companies | ")
check("the state at the run: price files on disk; served companies; with prices on disk; to fetch; symbol only outside the provider's list; listed symbol and no prices of their own", ("356", "8563", "344", "8219", "102", "149"),
      (after(first, "price files on disk |"), re.search(r"serves for their dates \| (\d+)", first).group(1), re.search(r"prices on disk (\d+)", first).group(1), re.search(r"to fetch (\d+)", first).group(1), after(first, "outside the provider's list |"), after(first, "from the two providers |")),
      ["356 price files", "8,563", "344", "8,219", "102", "149"], "printed output")
weights_line = printed_line("weights of the queue used here")
check("the weights of the queue at the run", ("0.0764", "0.0630", "0.2337", "0.1736", "0.0405", "0.5642"), tuple(after(weights_line, label) for label in ("home_economy", "industry_division", "size", "kind", "listing", "rho")),
      ["0.0764", "0.0630", "0.2337", "0.1736", "0.0405", "0.5642"], "printed output")
other_line = printed_line("weights for the comparison")
check("the weights of 10:02 for the comparison", ("0.0349", "0.0945", "0.2361", "0.1698", "0.0608"), tuple(after(other_line, label) for label in ("home_economy", "industry_division", "size", "kind", "listing")), ["0.0349", "0.0945", "0.2361", "0.1698", "0.0608"], "printed output")
copy = table(HERE / "feature weights as they stood at the run of 2026-11-30 11.50 (copy of the table in force, written by the price loop at 11.36).tsv")
check("the copy of the weights table beside the note holds the weights that the run printed", ("0.0764", "0.0630", "0.2337", "0.1736", "0.0405"), tuple(next(line["share_between_levels"] for line in copy if line["feature"] == feature and line["outcome"].startswith("weight used")) for feature in ("home_economy", "industry_division", "size", "kind", "listing")), "", "table")
left = printed_line("covered companies that are no operating business")
check("of the 2,479: read from report text; with a symbol in the key; with a symbol that a provider serves; their symbols still to fetch", ("927", "869", "780", "1043"), (re.search(r"read from report text (\d+)", left).group(1), re.search(r"with a symbol in the key (\d+)", left).group(1), re.search(r"a provider serves (\d+)", left).group(1), re.search(r"still to fetch (\d+)", left).group(1)), ["927", "869", "780", "1,043"], "printed output")
zero = printed_line("served companies without a fiscal year")
check("served companies without a fiscal year with profit and a listed price, and their symbols", ("397", "422"), (zero.split(" | ")[1], re.search(r"still to fetch (\d+)", zero).group(1)), ["397", "422"], "printed output")
outcomes_line = printed_line("outcomes of the training side")
check("training companies with O1, O2 and O3; of those with O3 outside the United States; companies whose O3 differs from the tool's own", ("10452", "9228", "239", "192", "0"), (after(outcomes_line, "with O1"), after(outcomes_line, "with O2"), after(outcomes_line, "from a price file on disk"), after(outcomes_line, "outside the United States"), after(outcomes_line, "differs from the tool's own")), ["10,452", "9,228", "239", "192"], "printed output")
check("the copy of the weights table counts the same training companies with O3 as this run", "239", next(line["training_companies"] for line in copy if line["feature"] == "(price outcome)"), "", "table")
yearly = printed_line("yearly price outcome")
check("the yearly price outcome: companies; company-years; calendar years; share between companies; between calendar years; the same two for the change of the logarithm", ("239", "2552", "15", "0.0596", "0.0793", "0.0614", "0.0316"),
      (after(yearly, "| companies"), after(yearly, "company-years"), after(yearly, "calendar years"), re.search(r"\(price rose\) between companies ([\d.]+)", yearly).group(1), re.search(r"\(price rose\) between companies [\d.]+ \| between calendar years ([\d.]+)", yearly).group(1),
       re.search(r"logarithm of the price: between companies ([\d.]+)", yearly).group(1), re.search(r"logarithm of the price: between companies [\d.]+ \| between calendar years ([\d.]+)", yearly).group(1)),
      ["2,552", "0.0596", "0.0793", "0.0614", "0.0316"], "printed output")
measured_line = printed_line("measured weights of the fifths")
check("the measured weights of the fifths of the three measures", ("0.4077", "0.1054", "0.2685"), (after(measured_line, "return on assets"), after(measured_line, "equity against total assets"), after(measured_line, "free cash flow against total assets")), ["0.4077", "0.1054", "0.2685"], "printed output")
now_line = printed_line("the companies with prices now")
check("the companies with prices now: information on a slope (economy levels; economy and year levels); their fiscal years; effective number for a yearly price outcome; the same and the fiscal years for all served companies", ("24.0", "28.1", "3009", "1931", "44347", "71231"),
      (after(now_line, "economy levels"), after(now_line, "economy and year levels"), after(now_line, "| fiscal years with profit and a listed price"), after(now_line, "effective number for a yearly price outcome"), after(now_line, "the same for all served companies"), after(now_line, "fiscal years of all served companies")),
      ["24.0", "28.1", "3,009", "1,931", "44,347", "71,231"], "printed output")
check("the companies with prices now as a percent of all served companies: effective number for a yearly price outcome; fiscal years", ("4.4", "4.2"), (f"{1931 / 44347 * 100:.1f}", f"{3009 / 71231 * 100:.1f}"), ["4.4 percent", "4.2 percent"])
everyone = printed_line("all companies to fetch")
check("all companies to fetch: companies; symbols; home economies; outside the United States; ended listings percent; fiscal years; mean; with 5 or more percent; training companies with O1; their mean O1; companies with more than one symbol to fetch",
      ("8219", "9975", "41", "1338", "31.8", "68222", "8.30", "69.1", "5902", "0.514", "1134"),
      (everyone.split(" | ")[1], after(everyone, "symbols"), after(everyone, "home economies"), after(everyone, "outside the United States"), after(everyone, "ended listings percent"), after(everyone, "| fiscal years with profit and a listed price"), after(everyone, "| mean"), after(everyone, "with 5 or more percent"),
       after(everyone, "training companies with O1"), after(everyone, "their mean O1"), after(everyone, "companies with more than one symbol to fetch")),
      ["8,219", "9,975", "1,338", "31.8", "68,222", "8.30", "69.1", "0.514", "1,134"], "printed output")
check("mean squared deviation of the percentile score over all companies to fetch (return on assets; equity against total assets; free cash flow against total assets)", ("0.0841", "0.0847", "0.0842"), tuple(re.search(re.escape(name) + r" ([\d.]+)", everyone.split("mean square of the percentile score over all companies to fetch")[1]).group(1) for name in program.MEASURES), ["0.0841", "0.0847", "0.0842"], "printed output")
cells_once, cells_built = printed_line("cells of equal feature levels and equal number of symbols to fetch | the queue with every company counted once"), printed_line("cells of equal feature levels and equal number of symbols to fetch | the queue as built")
check("groups of equal features and equal number of symbols; with two or more companies; companies in those; groups in keyed order when every company counts once; groups in keyed order in the queue as built", ("868", "425", "7776", "868", "589"),
      (after(cells_once, "| cells"), after(cells_once, "with two or more companies"), after(cells_once, "companies in those"), after(cells_once, "keyed fraction"), after(cells_built, "keyed fraction")), ["868", "425", "7,776", "589"], "printed output")
for name, line_start in (("return on assets", "fifths | return on assets"), ("equity against total assets", "fifths | equity against total assets"), ("free cash flow against total assets", "fifths | free cash flow against total assets")):
    line = printed_line(line_start)
    stated = {"return on assets": ("15102", "8465", "6711"), "equity against total assets": ("15067", "8465", "6711"), "free cash flow against total assets": ("12097", "7426", "5879")}[name]
    check(f"fifths of {name}: covered companies with a value; served companies with a value; of them on the training side", stated, (after(line, "covered companies with a value"), after(line, "served companies with a value"), after(line, "of them on the training side")), [thousands(value) for value in stated], "printed output")

# ---------------------------------------------------------------- the rows of the note's tables, built from the run's tables
rule_names = {"every company with a home economy and profit by fiscal year (no rule on tiers)": "every company with a home economy and profit by fiscal year (no rule on tiers)", "the rule in force: the covered companies": "the rule in force",
              "covered and an operating business": "covered and an operating business", "covered and two fiscal years of profit in a row": "covered and two fiscal years of profit in a row",
              "covered, an operating business and two fiscal years of profit in a row": "covered, an operating business and two fiscal years of profit in a row", "covered and 5 or more fiscal years of profit": "covered and 5 or more fiscal years of profit",
              "covered and a symbol that a provider serves": "covered and a symbol that a provider serves"}
for line in table(HERE / "rules - what each rule on coverage keeps.tsv"):
    row("rules", [rule_names[line["set"]], thousands(line["companies"]), line["home_economies"], thousands(line["not_an_operating_business"]), thousands(line["training_pairs_in_them"]),
                  line["the_same_with_GDP_growth_held_within_its_5th_and_95th_percentile_economy_levels"], line["the_same_held_economy_and_year_levels"], line["information_percent_of_the_covered_set_held_economy_levels"], line["information_percent_of_the_covered_set_held_economy_and_year_levels"]])
for line in table(HERE / "what a covered company can add - counts.tsv"):
    row("what a covered company can add", [line["an_operating_business"], line["two_fiscal_years_of_profit_in_a_row"], line["a_served_symbol_and_a_fiscal_year_with_profit_and_a_listed_price"], thousands(line["companies"]), thousands(line["training_side"]), thousands(line["test_side"]),
                                            thousands(line["with_all_six_other_items_in_tagged_facts"]), thousands(line["outside_the_united_states"])])
reason_names = {"no home economy": "no home economy", "processed, no profit figure (entry 394): tagged facts, no profit by fiscal year": "tagged facts, no profit by fiscal year", "not processed when the list was limited (entry 394): report text, waiting for an agent read": "report text, waiting for an agent read",
                "tier E: less than yearly series": "home economy in tier E", "processed, no profit figure (entry 394): statement files only": "statement files only, no profit figure", "processed, no profit figure (entry 394): report text, read by an agent": "report text read by an agent, no profit figure",
                "tier D: yearly series only": "home economy in tier D"}
for line in table(HERE / "outside coverage - companies by the reason in the coverage table.tsv"):
    row("outside coverage", [reason_names[line["reason_in_the_coverage_table"]], thousands(line["companies"]), thousands(line["with_a_fiscal_year_of_profit_in_the_profit_table"]), thousands(line["with_two_fiscal_years_of_profit_in_a_row"]), thousands(line["with_a_symbol_in_the_key"]),
                             thousands(line["with_a_current_ticker"]), thousands(line["with_a_fiscal_year_with_profit_and_a_listed_price"]), thousands(line["not_an_operating_business"]), line["home_economies_with_the_most_companies"] or "none"])
for line in table(HERE / "price side - what each least number of years keeps.tsv"):
    row("price side", [line["fiscal_years_with_profit_and_a_listed_price_at_least"], line["operating_businesses_only"], thousands(line["companies"]), line["home_economies"], line["ended_listings_percent"], thousands(line["fiscal_years_with_profit_and_a_listed_price"]),
                       thousands(line["symbols_still_to_fetch"]), line["months_at_500_symbols_a_month"], line["months_with_the_second_provider_too_approximate"], line["standard_error_of_a_company_level_relation_times_that_of_all_served_companies"]])
for line in table(HERE / "cap - the United States cut to n served companies (expected values).tsv"):
    row("cap", [thousands(line["companies_of_the_united_states_kept"]), thousands(line["companies"]), thousands(line["expected_symbols_still_to_fetch"]), line["months_at_500_symbols_a_month"], line["months_with_the_second_provider_too_approximate"],
                line["information_kept_percent_held_economy_levels"], line["information_kept_percent_held_economy_and_year_levels"], line["standard_error_of_a_company_level_relation_times_that_of_all_served_companies"]])
order_names = {"the queue as built (five features and the count of years)": "P0 the queue as built",
               "the queue with every company counted once (five features, no count of years)": "P1 every company counted once",
               "the five features and the fifths of the three measures, every company counted once (each measure with its measured weight)": "P2 P1 and fifths of three business measures (measured weights)",
               "the five features and the fifths of the three measures, every company counted once (each measure with the mean of the five weights, a choice of this example)": "P2 with each measure at the mean of the five weights",
               "a keyed draw within strata of home economy and listing, in proportion to the square root of the stratum (known chances)": "P3 draw within home economy and listing (square root)",
               "the queue with every company counted once, and within a group of equal features a chance to come first in proportion to the years (approximately known chances)": "P1 with more years likelier within a group",
               "the queue with the count of years by the price outcome's own share between companies (five features; a company's years count for more)": "P0 with years counted by the price data's own share",
               "the queue as it would be built with the weights of the table for the comparison": "P0 with the weights of 10:02",
               "a keyed random order (every company the same chance)": "random order",
               "a keyed draw with chances in proportion to the number of fiscal years with profit and a listed price (known chances)": "chance in proportion to years",
               "spread over fifths of three business measures only (equal weights, not measured)": "fifths of three business measures only"}
order_lines = table(HERE / "orders - what the first symbols hold under each order.tsv")
for budget in ("500", "2500"):
    for name in order_names:
        line = next(line for line in order_lines if line["order"] == name and line["symbols_allowed"] == budget)
        row(f"orders, next {thousands(budget)} symbols", [order_names[name], thousands(line["companies"]), f"{line['home_economies']} ({line['home_economies_with_5_or_more']})", thousands(line["outside_the_united_states"]), line["ended_listings_percent"], line["with_5_or_more_such_years_percent"],
                                                        thousands(line["fiscal_years_with_profit_and_a_listed_price"]), line["with_the_companies_that_have_prices_now_information_on_a_slope_percent_of_all_served_companies_held_economy_levels"], line["the_same_economy_and_year_levels"],
                                                        line["with_the_companies_that_have_prices_now_effective_number_for_a_yearly_price_outcome_percent_of_all_served_companies"], line["percent_of_F_of_all_companies_to_fetch"], line["mean_O1_share_of_fiscal_years_with_a_profit_above_zero"]])
for budget in ("500", "1000", "2500"):
    for name in ("the queue as built (five features and the count of years)", "the queue with every company counted once (five features, no count of years)", "the five features and the fifths of the three measures, every company counted once (each measure with its measured weight)", "a keyed random order (every company the same chance)"):
        line = next(line for line in order_lines if line["order"] == name and line["symbols_allowed"] == budget)
        row("orders, spread over the three measures", [order_names[name], thousands(budget), f"{line['smallest_fifth_of_return_on_assets']}, {line['smallest_fifth_of_equity_against_total_assets']}, {line['smallest_fifth_of_free_cash_flow_against_total_assets']}",
                                                       f"{line['mean_square_of_the_percentile_score_of_return_on_assets']}, {line['mean_square_of_the_percentile_score_of_equity_against_total_assets']}, {line['mean_square_of_the_percentile_score_of_free_cash_flow_against_total_assets']}"])
for budget in ("500", "1000", "2500"):
    built = next(line for line in order_lines if line["order"].startswith("the queue as built") and line["symbols_allowed"] == budget)
    other = next(line for line in order_lines if line["order"].startswith("the queue as it would be built") and line["symbols_allowed"] == budget)
    once = next(line for line in order_lines if line["order"].startswith("the queue with every company counted once (") and line["symbols_allowed"] == budget)
    row("orders, companies in common with the queue as built", [thousands(budget), thousands(built["companies"]), thousands(other["companies"]), thousands(other["companies_also_in_the_same_stretch_of_the_queue_as_built"]), thousands(once["companies"]), thousands(once["companies_also_in_the_same_stretch_of_the_queue_as_built"])])
for name in ("the queue as built (five features and the count of years)", "the queue with every company counted once (five features, no count of years)"):
    for budget in ("500", "1000", "2500"):
        line = next(line for line in order_lines if line["order"] == name and line["symbols_allowed"] == budget)
        row("orders, how the two kinds of information grow", [order_names[name], thousands(budget), int(budget) // 500, thousands(line["companies"]), line["with_the_companies_that_have_prices_now_information_on_a_slope_percent_of_all_served_companies_held_economy_levels"], line["the_same_economy_and_year_levels"],
                                                              line["with_the_companies_that_have_prices_now_effective_number_for_a_yearly_price_outcome_percent_of_all_served_companies"], line["with_the_companies_that_have_prices_now_fiscal_years_with_profit_and_a_listed_price_percent_of_all_served_companies"]])
share_lines = table(HERE / "variance shares - how much of each outcome lies between the fifths of each measure.tsv")
for name in program.MEASURES:
    by_outcome = {line["outcome"][:2]: line for line in share_lines if line["measure"] == name}
    row("variance shares", [name, by_outcome["O1"]["share_between_levels"], by_outcome["O2"]["share_between_levels"], by_outcome["O3"]["share_between_levels"], ", ".join(by_outcome["O3"][f"mean_of_the_outcome_in_the_{fifth}_fifth"] for fifth in ("1st", "2nd", "3rd", "4th", "5th"))])
for line in table(HERE / "price outcome against chance - shares between levels and random deals.tsv"):
    row("price outcome against chance", [line["levels_of"].replace("_", " "), line["levels"], line["share_between_levels"], line["share_that_5_percent_of_random_deals_reach_or_pass"], line["part_of_the_random_deals_at_or_above_the_share"]])
for line in table(HERE / "prices on disk now - companies by fifth of each measure.tsv"):
    row("prices on disk now", [line["measure"], line["1st fifth"], line["2nd fifth"], line["3rd fifth"], line["4th fifth"], line["5th fifth"], line["no value"]])

if PRINT_ROWS:
    which_before = ""
    for which, text in rows_expected:
        if which != which_before:
            print(f"\n[{which}]")
            which_before = which
        print(text)
    sys.exit(0)

for which, text in rows_expected:
    wanted = re.sub(r"(\d)(?=\D*$)", lambda match: str((int(match.group(1)) + 1) % 10), text, count=1) if PLANT_ROWS else text
    results.append((f"row of the note's table \"{which}\": {text[:70]}", "stands in the note", "stands in the note" if wanted in NOTE else "missing", wanted in NOTE, "table", [] if wanted in NOTE else [wanted]))

# ---------------------------------------------------------------- the result
failed = 0
for name, stated, found, passed, source, missing in results:
    failed += not passed
    print(f"{'pass' if passed else 'FAIL'} | {source} | {name} | stated {stated} | found {found}" + (f" | not in the note: {missing}" if missing else ""))
print(f"checks {len(results)} | failed {failed} | table rows among them {len(rows_expected)} | note {NOTE_PATH.name} | run {RUN_OUTPUT.name}")
sys.exit(1 if failed else 0)
