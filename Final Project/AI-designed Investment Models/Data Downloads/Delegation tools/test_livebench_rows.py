"""Tests of livebench_rows.py.

Written by the helper agent `program-writer` (Claude Fable 5.2 at effort high) on 2026-12-07 from a brief of the main conversation.

Run, from any folder:

    python -I -B test_livebench_rows.py

Two kinds of numbers are used and kept apart:
- made-up numbers (every class except TheRelease20261106): a made-up release "R1" with two suites, three made-up models "m1", "m2", "m3", and the made-up model names "Claude Made-up 1.0" and "Claude Other 2.0". The overall, the spread and both costs of the made-up lines were calculated by hand before the program was first run; the calculation stands in the comments of the class HandCalculated.
- a copy of the numbers of four lines (claude-fable-5.2, claude-haiku-5.5, claude-opus-5.5, claude-sonnet-5.5) of table.csv and cost.csv of LiveBench 2.0, release 20261106, and of the weights of its categories.json, as the three files were fetched on 2026-12-07 (REAL_TABLE_CSV, REAL_COST_CSV, REAL_CATEGORIES), used in the class TheRelease20261106. Of cost.csv only the columns that the program reads were copied. The overall and the spread of claude-fable-5.2 and the overall of claude-opus-5.5 that the tests expect there were calculated by hand before the program was first run; the total cost of claude-fable-5.2 was added up by hand after the first run and agrees with it. The calculations stand in the comments.

The last test of the class TheRelease20261106 loads `rows_equal_to_best.py` from this folder and gives it the two tables that the program wrote.

The tests write only inside temporary folders that Python creates and removes again.
"""
import contextlib
import importlib.util
import io
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path


def module_of(name):
    specification = importlib.util.spec_from_file_location(name, Path(__file__).resolve().with_name(f"{name}.py"))
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


tool = module_of("livebench_rows")
rule = module_of("rows_equal_to_best")

# Made-up inputs. Suite "Alpha" (column a) has the weight 3, suite "Beta" (column b) has no weight and so counts 1. The suite a has 4 tasks, the suite b 25.
TABLE_CSV = "model,a,b,extra\nm1,80,50,1\nm2,90,10,2\nm3,10,10,3\n"
CATEGORIES = {"Alpha": ["a"], "Beta": ["b"], "_overall_weights": {"Alpha": 3}}
COST_CSV = "model,a,b,nq_a,nq_b,other\nm1,6.00,5.00,4,25,x\nm2,2,1,4,25,y\nm3,1,1,4,25,z\n"
ROWS_COLUMNS = ["livebench_model", "model", "effort", "overall_stated_on_the_site", "spread_stand_in_from_livebench_model", "where_it_stands"]
ROWS = [["m1", "Claude Made-up 1.0", "high", "72.5", "", "where A"], ["m2", "Claude Other 2.0", "max", "", "", "where B"], ["", "Claude Made-up 1.0", "max", "71.3", "m1", "where C"]]
SUITES = [("Alpha", "a", 3.0), ("Beta", "b", 1.0)]
STAND_IN_TEXT = "stand-in: the spread of m1, because no suite scores are published for this row"

# A copy of four lines of table.csv of LiveBench 2.0, release 20261106, as fetched on 2026-12-07.
REAL_TABLE_CSV = "model,long_agentic,reasoning,coding,browser,data_analysis,research,design\nclaude-fable-5.2,82.9,88.8,79.2,86.9,81.5,94.5,85.1\nclaude-haiku-5.5,47.9,82.4,77.6,69.5,53.1,84.3,79.3\nclaude-opus-5.5,72.8,92.2,87.1,88.4,80.3,88.9,83.3\nclaude-sonnet-5.5,62.5,91.6,77.2,89.3,59.5,88.0,81.3\n"
# A copy of the same four lines of cost.csv of that release: the cost in US dollars of the run of each suite and, in nq_<column>, the task count of the suite. The columns that the program does not read (token counts and prices) were left out.
REAL_COST_CSV = "model,design,research,browser,coding,nq_design,nq_research,nq_browser,nq_coding,long_agentic,nq_long_agentic,data_analysis,nq_data_analysis,reasoning,nq_reasoning\nclaude-fable-5.2,180.0986,291.8870,86.0849,333.4411,25,22,25,24,2896.7024,18,74.745184,150,33.138964,202\nclaude-haiku-5.5,16.5782,44.6320,15.5069,28.0712,25,22,25,24,292.4741,18,4.720797,150,4.161384,202\nclaude-opus-5.5,143.7074,200.4620,379.7230,206.6651,25,22,25,24,1510.5196,18,122.183932,150,50.951592,202\nclaude-sonnet-5.5,125.4152,198.8810,227.5769,150.2174,25,22,25,24,1257.9856,18,79.595142,150,42.230746,202\n"
# A copy of categories.json of that release.
REAL_CATEGORIES = {"Long Agentic": ["long_agentic"], "Reasoning": ["reasoning"], "Coding": ["coding"], "Browser": ["browser"], "Data Analysis": ["data_analysis"], "Research": ["research"], "Design": ["design"], "_overall_weights": {"Long Agentic": 2.0, "Coding": 1.5, "Design": 1.5}}
# The five lines of the rows table of the project as it stood on 2026-12-07, with the texts of where_it_stands shortened to a few made-up words.
REAL_ROWS = [["claude-fable-5.2", "Claude Fable 5.2", "xhigh", "84.9", "", "shortened"], ["claude-opus-5.5", "Claude Opus 5.5", "max", "", "", "shortened"], ["claude-sonnet-5.5", "Claude Sonnet 5.5", "max", "", "", "shortened"], ["claude-haiku-5.5", "Claude Haiku 5.5", "max", "", "", "shortened"], ["", "Claude Fable 5.2", "max", "84.2", "claude-fable-5.2", "shortened"]]


def csv_lines(text):
    """Returns the lines of a comma-separated text as dictionaries, as the program reads them."""
    header, *lines = [line.split(",") for line in text.splitlines()]
    return [dict(zip(header, line)) for line in lines]


def row_lines(rows=ROWS):
    return [dict(zip(ROWS_COLUMNS, row)) for row in rows]


def records(rows=ROWS, suites=SUITES, table_csv=TABLE_CSV, cost_csv=COST_CSV):
    return tool.records_of_rows(row_lines(rows), suites, csv_lines(table_csv), csv_lines(cost_csv))


def write_inputs(folder, table_csv=TABLE_CSV, categories=CATEGORIES, cost_csv=COST_CSV, rows=ROWS, rows_columns=ROWS_COLUMNS, release="R1"):
    """Writes the four inputs into the folder and returns the arguments of a run whose outputs are evaluations.tsv and methods.tsv in the same folder. `categories` is written as JSON unless it is a text, which is written as it stands."""
    folder = Path(folder)
    (folder / "table.csv").write_text(table_csv, encoding="utf-8")
    (folder / "categories.json").write_text(categories if isinstance(categories, str) else json.dumps(categories), encoding="utf-8")
    (folder / "cost.csv").write_text(cost_csv, encoding="utf-8")
    (folder / "rows.tsv").write_text("\t".join(rows_columns) + "\n" + "".join("\t".join(row) + "\n" for row in rows), encoding="utf-8")
    return ["--release", release, "--table-csv", str(folder / "table.csv"), "--categories-json", str(folder / "categories.json"), "--cost-csv", str(folder / "cost.csv"), "--rows", str(folder / "rows.tsv"), "--output-evaluations", str(folder / "evaluations.tsv"), "--output-methods", str(folder / "methods.tsv")]


def run(arguments):
    output, errors = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
        code = tool.main(arguments)
    return code, output.getvalue(), errors.getvalue()


def run_rule(arguments):
    output, errors = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
        code = rule.main(arguments)
    return code, output.getvalue(), errors.getvalue()


def changed(arguments, name, value):
    position = arguments.index(name) + 1
    return arguments[:position] + [value] + arguments[position + 1:]


def with_row(position, column, value, rows=ROWS):
    """Returns the rows of the rows table with one cell changed."""
    return [[value if (number, name) == (position, column) else cell for name, cell in zip(ROWS_COLUMNS, row)] for number, row in enumerate(rows)]


class SmallFunctions(unittest.TestCase):
    def test_number_of_cell(self):
        self.assertEqual(tool.number_of_cell(" 82.9 ", "x"), 82.9)
        self.assertEqual(tool.number_of_cell("1e-05", "x"), 0.00001)
        self.assertEqual(tool.number_of_cell("-3", "x"), -3.0)
        for text, words in (("", "is empty"), (None, "is empty"), ("  ", "is empty"), ("many", "is no number"), ("nan", "is no number"), ("inf", "is no number"), ("1_0", "is no number"), ("1,5", "is no number"), ("1e999", "is not a finite number")):
            with self.assertRaises(tool.Stopped) as stopped:
                tool.number_of_cell(text, "the cell")
            self.assertIn(f"the cell {words}", str(stopped.exception))

    def test_task_count_of_cell(self):
        self.assertEqual(tool.task_count_of_cell("25", "x"), 25)
        self.assertEqual(tool.task_count_of_cell(" 150.0 ", "x"), 150)
        for text in ("", None, "0", "0.0", "-4", "2.5", "many", "1e2", "1_0"):
            with self.assertRaises(tool.Stopped) as stopped:
                tool.task_count_of_cell(text, "the count")
            self.assertIn("the count is no whole number of at least 1", str(stopped.exception))

    def test_short_name_of_row(self):
        self.assertEqual(tool.short_name_of_row("Claude Fable 5.2", "xhigh"), "Fable 5.2 xhigh")
        self.assertEqual(tool.short_name_of_row("Another model", "max"), "Another model max")
        self.assertEqual(tool.short_name_of_row("Not Claude Fable", "low"), "Not Claude Fable low")

    def test_text_of_suite_values(self):
        self.assertEqual(tool.text_of_suite_values(SUITES, [3.0, 1.0]), "a 3; b 1")
        self.assertEqual(tool.text_of_suite_values(SUITES, [1.5, 25]), "a 1.5; b 25")

    def test_suites_of_categories(self):
        self.assertEqual(tool.suites_of_categories(CATEGORIES), SUITES)
        self.assertEqual(tool.suites_of_categories({"Beta": ["b"], "Alpha": ["a"]}), [("Beta", "b", 1.0), ("Alpha", "a", 1.0)])
        self.assertEqual(tool.suites_of_categories({"Alpha": ["a"], "_overall_weights": {}}), [("Alpha", "a", 1.0)])
        self.assertEqual(tool.suites_of_categories({"_overall_weights": {"Beta": 0.5, "Alpha": 2}, "Alpha": ["a"], "Beta": ["b"]}), [("Alpha", "a", 2.0), ("Beta", "b", 0.5)])

    def test_categories_that_cannot_be_used_stop(self):
        for categories, words in (
            (["a"], "holds no object"),
            ({"Alpha": ["a"], "_overall_weights": [3]}, "_overall_weights of categories.json is no object"),
            ({"_overall_weights": {}}, "names no suite"),
            ({}, "names no suite"),
            ({"Alpha": ["a", "a2"]}, "lists another number of columns than one"),
            ({"Alpha": []}, "lists another number of columns than one"),
            ({"Alpha": "a"}, "lists another number of columns than one"),
            ({"Alpha": [5]}, "lists another number of columns than one"),
            ({"Alpha": [""]}, "lists another number of columns than one"),
            ({"Alpha": ["a"], "Beta": ["a"]}, "names the column 'a' for two suites"),
            ({"Alpha": ["a"], "_overall_weights": {"Gamma": 2}}, "names a suite that does not exist: 'Gamma'"),
            ({"Alpha": ["a"], "_overall_weights": {"Alpha": 0}}, "is no finite number above 0"),
            ({"Alpha": ["a"], "_overall_weights": {"Alpha": -1.5}}, "is no finite number above 0"),
            ({"Alpha": ["a"], "_overall_weights": {"Alpha": "2"}}, "is no finite number above 0"),
            ({"Alpha": ["a"], "_overall_weights": {"Alpha": True}}, "is no finite number above 0"),
            ({"Alpha": ["a"], "_overall_weights": {"Alpha": None}}, "is no finite number above 0"),
            ({"Alpha": ["a"], "_overall_weights": {"Alpha": math.nan}}, "is no finite number above 0"),
            ({"Alpha": ["a"], "_overall_weights": {"Alpha": math.inf}}, "is no finite number above 0"),
            ({"Alpha": ["a"], "_overall_weights": {"Alpha": 10 ** 400}}, "is no finite number above 0"),
        ):
            with self.assertRaises(tool.Stopped, msg=repr(categories)) as stopped:
                tool.suites_of_categories(categories)
            self.assertIn(words, str(stopped.exception))

    def test_object_without_repeated_keys(self):
        self.assertEqual(tool.object_without_repeated_keys([("a", 1), ("b", 2)]), {"a": 1, "b": 2})
        with self.assertRaises(tool.Stopped) as stopped:
            tool.object_without_repeated_keys([("a", 1), ("b", 2), ("a", 3)])
        self.assertIn("names a key twice: a", str(stopped.exception))


class HandCalculated(unittest.TestCase):
    """The made-up release R1. Weights: a 3, b 1, sum 4. Tasks: a 4, b 25, sum 29.

    m1 (scores a 80, b 50; costs a 6.00, b 5.00):
        overall = (3 * 80 + 1 * 50) / 4 = 290 / 4 = 72.50
        spread: a: 0.8 * 0.2 / 4 = 0.04, times 3 ** 2 = 0.36; b: 0.5 * 0.5 / 25 = 0.01, times 1 = 0.01; sum 0.37; root 0.6082763; times 100 / 4 = 15.2069
        total cost 11.00; cost per task = 11 / 29 = 0.37931, written 0.3793
        cost weighted as the score = (3 * 6 / 4 + 1 * 5 / 25) / 4 = (4.5 + 0.2) / 4 = 1.175
    m2 (scores a 90, b 10; costs a 2, b 1):
        overall = (3 * 90 + 1 * 10) / 4 = 280 / 4 = 70.00
        spread: a: 0.9 * 0.1 / 4 = 0.0225, times 9 = 0.2025; b: 0.1 * 0.9 / 25 = 0.0036; sum 0.2061; root 0.4539824; times 25 = 11.3496
        total cost 3; cost per task = 3 / 29 = 0.103448, written 0.1034
        cost weighted as the score = (3 * 2 / 4 + 1 * 1 / 25) / 4 = (1.5 + 0.04) / 4 = 0.385
    The line without a livebench_model: the score is the stated text 71.3 as it stands; the spread is the stand-in 15.2069 of m1.
    """

    def test_the_records(self):
        first, second, third = records()
        self.assertEqual((first["score"], first["spread"], first["cost_per_task"], first["tasks_counted"], first["total_cost"], first["weighted_cost"]), ("72.50", "15.2069", "0.3793", "29", "11.0000", "1.1750"))
        self.assertEqual((second["score"], second["spread"], second["cost_per_task"], second["tasks_counted"], second["total_cost"], second["weighted_cost"]), ("70.00", "11.3496", "0.1034", "29", "3.0000", "0.3850"))
        self.assertEqual((third["score"], third["spread"], third["cost_per_task"], third["tasks_counted"], third["total_cost"], third["weighted_cost"]), ("71.3", "15.2069", "", "", "", ""))
        self.assertEqual((first["how"], third["how"]), ("from the suite scores and task counts", STAND_IN_TEXT))
        self.assertEqual((first["short_name"], second["short_name"], third["short_name"]), ("Made-up 1.0 high", "Other 2.0 max", "Made-up 1.0 max"))
        self.assertEqual((first["rounded_as_stated"], second["rounded_as_stated"], third["rounded_as_stated"]), ("72.5", "", ""))
        self.assertEqual((third["scores"], third["costs"], third["counts"], third["score_texts"]), (None, None, None, None))

    def test_a_suite_without_a_weight_counts_1(self):
        # without weights: m1 overall = (80 + 50) / 2 = 65.00; spread = 100 * sqrt(0.04 + 0.01) / 2 = 100 * 0.2236068 / 2 = 11.1803; cost weighted as the score = (1.5 + 0.2) / 2 = 0.85. The cost per task by the site's definition does not use the weights and stays 0.3793.
        first = records(rows=[ROWS[1], ["m1", "Claude Made-up 1.0", "high", "", "", ""]], suites=[("Alpha", "a", 1.0), ("Beta", "b", 1.0)])[1]
        self.assertEqual((first["score"], first["spread"], first["cost_per_task"], first["weighted_cost"]), ("65.00", "11.1803", "0.3793", "0.8500"))

    def test_a_score_of_0_or_100_adds_nothing_to_the_spread(self):
        # m1 with a = 100: overall = (300 + 50) / 4 = 87.50; spread = 100 * sqrt(0 + 0.01) / 4 = 2.5000.
        first = records(rows=[["m1", "Claude Made-up 1.0", "high", "", "", ""]], table_csv="model,a,b\nm1,100,50\n")[0]
        self.assertEqual((first["score"], first["spread"]), ("87.50", "2.5000"))
        # with b = 0 as well: overall = 300 / 4 = 75.00; spread 0.
        first = records(rows=[["m1", "Claude Made-up 1.0", "high", "75", "", ""]], table_csv="model,a,b\nm1,100,0.0\n")[0]
        self.assertEqual((first["score"], first["spread"], first["score_texts"]), ("75.00", "0.0000", ["100", "0.0"]))

    def test_the_stated_overall_is_compared_at_its_own_decimals(self):
        # the computed overall of m1 is 72.50: it agrees with a stated 72.5 and 72.50, and with no other number.
        for stated in ("72.5", "72.50", "72.500"):
            self.assertEqual(records(rows=with_row(0, "overall_stated_on_the_site", stated))[0]["score"], "72.50")
        # the computed overall of m2 is 70.00: rounded to no decimal it is 70.
        self.assertEqual(records(rows=with_row(1, "overall_stated_on_the_site", "70"))[1]["rounded_as_stated"], "70")
        for position, stated in ((0, "72.4"), (0, "72.6"), (0, "72.51"), (0, "71"), (1, "70.1"), (1, "69")):
            with self.assertRaises(tool.Stopped, msg=stated) as stopped:
                records(rows=with_row(position, "overall_stated_on_the_site", stated))
            self.assertIn("computed from the suite scores " + ("72.50" if position == 0 else "70.00"), str(stopped.exception))
            self.assertIn(f"stated in the rows table {stated}", str(stopped.exception))

    def test_the_two_tables(self):
        made = records()
        header, lines = tool.evaluation_table("R1", SUITES, made)
        self.assertEqual(header, ["evaluation", "label", "unit_of_the_score", "model", "effort", "score", "spread_of_score", "how_the_spread_was_formed", "cost_per_task_usd", "tasks_counted_in_the_cost", "total_cost_of_the_run_usd", "cost_per_task_weighted_as_the_score_usd", "livebench_model", "suite_score_a", "suite_score_b", "weights_of_the_suites", "tasks_of_the_suites", "where_it_stands"])
        self.assertEqual(lines, [
            ["livebench_2_0_overall", "LiveBench 2.0, overall (release R1)", "points from 0 to 100", "Claude Made-up 1.0", "high", "72.50", "15.2069", "from the suite scores and task counts", "0.3793", "29", "11.0000", "1.1750", "m1", "80", "50", "a 3; b 1", "a 4; b 25", "where A"],
            ["livebench_2_0_overall", "LiveBench 2.0, overall (release R1)", "points from 0 to 100", "Claude Other 2.0", "max", "70.00", "11.3496", "from the suite scores and task counts", "0.1034", "29", "3.0000", "0.3850", "m2", "90", "10", "a 3; b 1", "a 4; b 25", "where B"],
            ["livebench_2_0_overall", "LiveBench 2.0, overall (release R1)", "points from 0 to 100", "Claude Made-up 1.0", "max", "71.3", "15.2069", STAND_IN_TEXT, "", "", "", "", "", "", "", "a 3; b 1", "", "where C"],
        ])
        header, lines = tool.methods_table("R1", SUITES, made)
        self.assertEqual(header, ["comparison", "method", "score", "cost_per_task", "cost_unit", "spread_of_score", "tasks", "attempts"])
        # per suite: the score as a share (80 / 100 = 0.800) and the cost of the suite per task (6 / 4 = 1.5, 2 / 4 = 0.5, 5 / 25 = 0.2, 1 / 25 = 0.04).
        self.assertEqual(lines, [
            ["LiveBench 2.0 release R1, suite Alpha alone (4 tasks)", "Made-up 1.0 high", "0.800", "1.5000", "US dollars per task", "", "4", "1"],
            ["LiveBench 2.0 release R1, suite Alpha alone (4 tasks)", "Other 2.0 max", "0.900", "0.5000", "US dollars per task", "", "4", "1"],
            ["LiveBench 2.0 release R1, suite Beta alone (25 tasks)", "Made-up 1.0 high", "0.500", "0.2000", "US dollars per task", "", "25", "1"],
            ["LiveBench 2.0 release R1, suite Beta alone (25 tasks)", "Other 2.0 max", "0.100", "0.0400", "US dollars per task", "", "25", "1"],
            ["LiveBench 2.0 release R1, overall (the site's weighted mean of the suites)", "Made-up 1.0 high", "72.50", "0.3793", "US dollars per task", "15.2069", "", ""],
            ["LiveBench 2.0 release R1, overall (the site's weighted mean of the suites)", "Other 2.0 max", "70.00", "0.1034", "US dollars per task", "11.3496", "", ""],
            ["LiveBench 2.0 release R1, overall (the site's weighted mean of the suites)", "Made-up 1.0 max", "71.3", "", "", "15.2069", "", ""],
        ])

    def test_the_functions_change_nothing_that_they_are_given(self):
        lines, scores, costs, suites = row_lines(), csv_lines(TABLE_CSV), csv_lines(COST_CSV), list(SUITES)
        made = tool.records_of_rows(lines, suites, scores, costs)
        self.assertEqual((lines, scores, costs, suites), (row_lines(), csv_lines(TABLE_CSV), csv_lines(COST_CSV), SUITES))
        kept = [dict(record) for record in made]
        tool.evaluation_table("R1", SUITES, made)
        tool.methods_table("R1", SUITES, made)
        tool.printed_lines("R1", SUITES, made)
        self.assertEqual(made, kept)
        self.assertEqual(tool.records_of_rows(lines, suites, scores, costs), made)


class RowsThatCannotBeUsed(unittest.TestCase):
    def stops(self, words, **changes):
        with self.assertRaises(tool.Stopped, msg=words) as stopped:
            records(**changes)
        self.assertIn(words, str(stopped.exception))

    def test_the_rows_table(self):
        self.stops("the rows table has no lines", rows=[])
        self.stops("has no model or no effort", rows=with_row(1, "model", ""))
        self.stops("has no model or no effort", rows=with_row(1, "effort", " "))
        self.stops("names the row Claude Made-up 1.0 high twice", rows=with_row(2, "effort", "high"))
        self.stops("names the row Claude Made-up 1.0 high twice", rows=with_row(1, "effort", "high", with_row(1, "model", "Claude Made-up 1.0")))
        self.stops("names the livebench_model m1 twice", rows=with_row(1, "livebench_model", "m1"))
        self.stops("two lines of the rows table have the short name Other 2.0 max", rows=with_row(2, "model", "Other 2.0"))

    def test_a_model_that_the_site_files_lack_or_hold_twice(self):
        self.stops("table.csv has no line for the model m2", table_csv="model,a,b\nm1,80,50\n")
        self.stops("cost.csv has no line for the model m2", cost_csv="model,a,b,nq_a,nq_b\nm1,6,5,4,25\n")
        self.stops("table.csv has no line for the model m9", rows=with_row(1, "livebench_model", "m9"))
        self.stops("table.csv has two lines for the model m1", table_csv=TABLE_CSV + "m1,80,50,1\n")
        self.stops("cost.csv has two lines for the model m2", cost_csv=COST_CSV + "m2,2,1,4,25,y\n")

    def test_cells_of_the_site_files(self):
        for cell, words in (("", "is empty"), ("high", "is no number"), ("nan", "is no number"), ("100.1", "is no number from 0 to 100"), ("-0.1", "is no number from 0 to 100")):
            self.stops(f"the score of m2 in the column b of table.csv {words}", table_csv=f"model,a,b\nm1,80,50\nm2,90,{cell}\n")
        for cell, words in (("", "is empty"), ("cheap", "is no number"), ("inf", "is no number"), ("-0.01", "is negative")):
            self.stops(f"the cost of m2 in the column a of cost.csv {words}", cost_csv=f"model,a,b,nq_a,nq_b\nm1,6,5,4,25\nm2,{cell},1,4,25\n")
        for cell in ("", "0", "-4", "2.5", "many"):
            self.stops("the task count of m1 in the column nq_b of cost.csv is no whole number of at least 1", cost_csv=f"model,a,b,nq_a,nq_b\nm1,6,5,4,{cell}\nm2,2,1,4,25\n")
        # a line that is shorter than the header has no cell there.
        self.stops("the score of m2 in the column b of table.csv is empty", table_csv="model,a,b\nm1,80,50\nm2,90\n")
        # a cost of 0 and a score of 0 or 100 are allowed.
        self.assertEqual(records(cost_csv="model,a,b,nq_a,nq_b\nm1,0,0,4,25\nm2,2,1,4,25\n")[0]["cost_per_task"], "0.0000")

    def test_different_task_counts_for_a_suite(self):
        self.stops("different task counts for the suite column b: 25 for m1, 24 for m2", cost_csv="model,a,b,nq_a,nq_b\nm1,6,5,4,25\nm2,2,1,4,24\n")
        # a line of cost.csv that the rows table does not name may have other counts.
        self.assertEqual(len(records(cost_csv="model,a,b,nq_a,nq_b\nm1,6,5,4,25\nm2,2,1,4,25\nm3,1,1,9,9\n")), 3)

    def test_the_stated_overall(self):
        for stated in ("high", "72,5", "-72.5", "+72.5", "72.", ".5", "7e1", "100.5", "nan"):
            self.stops("the stated overall of Made-up 1.0 high is no plain decimal number from 0 to 100", rows=with_row(0, "overall_stated_on_the_site", stated))
        self.stops("the stated overall of Made-up 1.0 max is no plain decimal number from 0 to 100", rows=with_row(2, "overall_stated_on_the_site", "101"))
        self.stops("the overall of m1 differs: computed from the suite scores 72.50, rounded to 1 decimals 72.5; stated in the rows table 72.4", rows=with_row(0, "overall_stated_on_the_site", "72.4"))

    def test_the_line_without_a_livebench_model(self):
        self.stops("the line of Made-up 1.0 max in the rows table has neither a livebench_model nor a stated overall", rows=with_row(2, "overall_stated_on_the_site", ""))
        self.stops("the line of Made-up 1.0 max in the rows table has no livebench_model and names no spread stand-in", rows=with_row(2, "spread_stand_in_from_livebench_model", ""))
        self.stops("the spread stand-in of Made-up 1.0 max is not the livebench_model of a line of the rows table: m3", rows=with_row(2, "spread_stand_in_from_livebench_model", "m3"))
        self.stops("the spread stand-in of Made-up 1.0 max is not the livebench_model of a line of the rows table: Claude Other 2.0", rows=with_row(2, "spread_stand_in_from_livebench_model", "Claude Other 2.0"))
        self.stops("the spread stand-in of Made-up 1.0 max is not the livebench_model of a line of the rows table: m1", rows=[ROWS[2]])
        self.stops("has suite scores of its own and names a spread stand-in as well: m2", rows=with_row(0, "spread_stand_in_from_livebench_model", "m2"))
        # the stand-in may stand on a later line than the line that uses it, and the stated score is kept as its text stands.
        made = records(rows=[with_row(2, "overall_stated_on_the_site", "71.30")[2], with_row(2, "spread_stand_in_from_livebench_model", "m2", with_row(2, "effort", "low"))[2], ROWS[1], ROWS[0]])
        self.assertEqual([(record["score"], record["spread"]) for record in made], [("71.30", "15.2069"), ("71.3", "11.3496"), ("70.00", "11.3496"), ("72.50", "15.2069")])


class CommandLine(unittest.TestCase):
    def test_writes_both_tables_and_prints_labels_and_data(self):
        with tempfile.TemporaryDirectory() as folder:
            arguments = write_inputs(folder)
            code, output, errors = run(arguments)
            self.assertEqual((code, errors), (0, ""))
            self.assertEqual(output.split("\n"), [
                "release\tR1",
                "weights\ta 3; b 1",
                "tasks\ta 4; b 25",
                "row\tMade-up 1.0 high\toverall 72.50\tspread 15.2069\tcost_per_task_usd 0.3793",
                "row\tOther 2.0 max\toverall 70.00\tspread 11.3496\tcost_per_task_usd 0.1034",
                "row\tMade-up 1.0 max\toverall 71.3\tspread 15.2069\tcost_per_task_usd (no cost given)\tspread_is_a_stand_in_from m1",
                "stated_overall\tMade-up 1.0 high\tstated 72.5\tcomputed 72.50\tcomputed_rounded_as_stated 72.5\tagrees yes",
                "lines_written\t3\tevaluations.tsv",
                "lines_written\t7\tmethods.tsv",
                "",
            ])
            made = records()
            for name, (header, lines) in (("evaluations.tsv", tool.evaluation_table("R1", SUITES, made)), ("methods.tsv", tool.methods_table("R1", SUITES, made))):
                self.assertEqual((Path(folder) / name).read_text(encoding="utf-8"), "\t".join(header) + "\n" + "".join("\t".join(line) + "\n" for line in lines))
            self.assertEqual(sorted(path.name for path in Path(folder).iterdir()), ["categories.json", "cost.csv", "evaluations.tsv", "methods.tsv", "rows.tsv", "table.csv"])

    def test_never_overwrites_and_writes_nothing_when_one_output_exists(self):
        with tempfile.TemporaryDirectory() as folder:
            arguments = write_inputs(folder)
            evaluations, methods = Path(folder) / "evaluations.tsv", Path(folder) / "methods.tsv"
            # the second output exists: the first is not written either.
            methods.write_text("kept\n", encoding="utf-8")
            code, output, errors = run(arguments)
            self.assertEqual((code, output), (2, ""))
            self.assertIn("stopped\tthe output file exists; this program does not overwrite:", errors)
            self.assertIn("methods.tsv", errors)
            self.assertFalse(evaluations.exists())
            self.assertEqual(methods.read_text(encoding="utf-8"), "kept\n")
            # the first output exists: the second is not written.
            methods.rename(evaluations)
            code, output, errors = run(arguments)
            self.assertEqual((code, output), (2, ""))
            self.assertIn("evaluations.tsv", errors)
            self.assertFalse(methods.exists())
            self.assertEqual(evaluations.read_text(encoding="utf-8"), "kept\n")
            # an output that is a folder, or a link that leads nowhere, exists too.
            evaluations.unlink()
            methods.mkdir()
            self.assertEqual(run(arguments)[0], 2)
            methods.rmdir()
            methods.symlink_to(Path(folder) / "no such file")
            self.assertEqual(run(arguments)[0], 2)
            self.assertFalse(evaluations.exists())
            methods.unlink()
            # after a full run a second run changes nothing.
            self.assertEqual(run(arguments)[0], 0)
            before = (evaluations.read_bytes(), methods.read_bytes())
            code, output, errors = run(arguments)
            self.assertEqual((code, output), (2, ""))
            self.assertIn("does not overwrite", errors)
            self.assertEqual((evaluations.read_bytes(), methods.read_bytes()), before)

    def test_outputs_that_cannot_both_be_written_stop_and_write_nothing(self):
        with tempfile.TemporaryDirectory() as folder:
            arguments = write_inputs(folder)
            code, output, errors = run(changed(arguments, "--output-methods", str(Path(folder) / "evaluations.tsv")))
            self.assertEqual((code, output), (2, ""))
            self.assertIn("the two outputs are one file", errors)
            code, output, errors = run(changed(arguments, "--output-methods", str(Path(folder) / "no such folder" / "methods.tsv")))
            self.assertEqual((code, output), (2, ""))
            self.assertIn("the folder of the output file is no folder", errors)
            self.assertEqual(sorted(path.name for path in Path(folder).iterdir()), ["categories.json", "cost.csv", "rows.tsv", "table.csv"])

    def stops(self, words, arguments_changed=None, **changes):
        with tempfile.TemporaryDirectory() as folder:
            arguments = write_inputs(folder, **changes)
            if arguments_changed is not None:
                arguments = changed(arguments, arguments_changed[0], arguments_changed[1].replace("FOLDER", folder))
            code, output, errors = run(arguments)
            self.assertEqual((code, output), (2, ""), words)
            self.assertTrue(errors.startswith("stopped\t"), errors)
            self.assertIn(words, errors)
            self.assertEqual(sorted(path.name for path in Path(folder).iterdir()), ["categories.json", "cost.csv", "rows.tsv", "table.csv"], words)

    def test_inputs_that_are_no_files_stop(self):
        self.stops("table.csv is no file", ("--table-csv", "FOLDER/no such table.csv"))
        self.stops("categories.json is no file", ("--categories-json", "FOLDER/no such categories.json"))
        self.stops("cost.csv is no file", ("--cost-csv", "FOLDER/no such cost.csv"))
        self.stops("the rows table is no file", ("--rows", "FOLDER/no such rows.tsv"))
        self.stops("table.csv is no file", ("--table-csv", "FOLDER"))
        self.stops("the release is empty or holds a control character", ("--release", " "))
        self.stops("the release is empty or holds a control character", ("--release", "R\t1"))

    def test_files_of_another_form_stop(self):
        self.stops("categories.json cannot be read as JSON", categories="{not JSON")
        self.stops("categories.json names a key twice: Alpha", categories='{"Alpha": ["a"], "Beta": ["b"], "Alpha": ["a"]}')
        self.stops("categories.json holds no object", categories="[1, 2]")
        self.stops("lists another number of columns than one", categories={"Alpha": ["a", "b"]})
        self.stops("is no finite number above 0", categories='{"Alpha": ["a"], "_overall_weights": {"Alpha": NaN}}')
        self.stops("names a suite that does not exist: 'Gamma'", categories={"Alpha": ["a"], "_overall_weights": {"Gamma": 2}})
        self.stops("table.csv lacks the columns: c", categories={"Alpha": ["a"], "Gamma": ["c"]})
        self.stops("table.csv lacks the columns: model", table_csv="name,a,b\nm1,80,50\n")
        self.stops("cost.csv lacks the columns: nq_b", cost_csv="model,a,b,nq_a\nm1,6,5,4\n")
        self.stops("cost.csv lacks the columns: b, nq_b", cost_csv="model,a,nq_a\nm1,6,4\n")
        self.stops("table.csv names a column twice: a", table_csv="model,a,b,a\nm1,80,50,70\nm2,90,10,70\n")
        self.stops("the rows table lacks the columns: spread_stand_in_from_livebench_model, where_it_stands", rows=[row[:4] for row in ROWS], rows_columns=ROWS_COLUMNS[:4])
        self.stops("the rows table has no lines", rows=[])
        self.stops("table.csv has no line for the model m2", table_csv="model,a,b\nm1,80,50\n")
        self.stops("the overall of m1 differs", rows=with_row(0, "overall_stated_on_the_site", "72.4"))

    def test_the_limits_on_bytes_and_lines(self):
        kept = tool.MOST_LINES_OF_A_TABLE
        tool.MOST_LINES_OF_A_TABLE = 2
        try:
            # table.csv and cost.csv have 3 lines each, the rows table has 3.
            self.stops("the rows table has more than 2 lines")
            self.stops("table.csv has more than 2 lines", rows=ROWS[:2])
            self.stops("cost.csv has more than 2 lines", rows=ROWS[:2], table_csv="model,a,b\nm1,80,50\nm2,90,10\n")
        finally:
            tool.MOST_LINES_OF_A_TABLE = kept
        # the made-up table.csv has 49 bytes, categories.json 65 as json.dumps writes it, cost.csv 74, and the rows table more than 100; the inputs are checked in this order.
        self.assertEqual((len(TABLE_CSV), len(json.dumps(CATEGORIES)), len(COST_CSV)), (49, 65, 74))
        kept = tool.MOST_BYTES_OF_AN_INPUT
        try:
            for limit, words in ((48, "table.csv has more than 48 bytes"), (49, "categories.json has more than 49 bytes"), (64, "categories.json has more than 64 bytes"), (65, "cost.csv has more than 65 bytes"), (73, "cost.csv has more than 73 bytes"), (74, "the rows table has more than 74 bytes")):
                tool.MOST_BYTES_OF_AN_INPUT = limit
                self.stops(words)
        finally:
            tool.MOST_BYTES_OF_AN_INPUT = kept
        self.assertEqual((tool.MOST_BYTES_OF_AN_INPUT, tool.MOST_LINES_OF_A_TABLE), (5_000_000, 10_000))

    def test_only_the_lines_of_the_named_models_are_kept(self):
        with tempfile.TemporaryDirectory() as folder:
            write_inputs(folder)
            self.assertEqual([line["model"] for line in tool.table_lines(Path(folder) / "table.csv", "table.csv", ",", ["model", "a"], {"m1", "m3"})], ["m1", "m3"])
            self.assertEqual(len(tool.table_lines(Path(folder) / "table.csv", "table.csv", ",", ["model", "a"])), 3)
            self.assertEqual(tool.table_lines(Path(folder) / "table.csv", "table.csv", ",", ["model"], set()), [])


class TheRelease20261106(unittest.TestCase):
    """The scores, costs, task counts and weights are a copy of the files of LiveBench 2.0, release 20261106, as fetched on 2026-12-07.

    Weights: long_agentic 2, reasoning 1, coding 1.5, browser 1, data_analysis 1, research 1, design 1.5; sum 9.
    Tasks: long_agentic 18, reasoning 202, coding 24, browser 25, data_analysis 150, research 22, design 25; sum 466.

    claude-fable-5.2, overall: 2 * 82.9 + 88.8 + 1.5 * 79.2 + 86.9 + 81.5 + 94.5 + 1.5 * 85.1 = 165.8 + 88.8 + 118.8 + 86.9 + 81.5 + 94.5 + 127.65 = 763.95; / 9 = 84.8833, written 84.88; rounded to one decimal 84.9, which is what the site states.

    claude-fable-5.2, spread, w ** 2 * p * (1 - p) / n per suite:
        long_agentic   4    * 0.829 * 0.171 / 18  = 4    * 0.141759 / 18  = 0.03150200
        reasoning      1    * 0.888 * 0.112 / 202 =        0.099456 / 202 = 0.00049236
        coding         2.25 * 0.792 * 0.208 / 24  = 2.25 * 0.164736 / 24  = 0.01544400
        browser        1    * 0.869 * 0.131 / 25  =        0.113839 / 25  = 0.00455356
        data_analysis  1    * 0.815 * 0.185 / 150 =        0.150775 / 150 = 0.00100517
        research       1    * 0.945 * 0.055 / 22  =        0.051975 / 22  = 0.00236250
        design         2.25 * 0.851 * 0.149 / 25  = 2.25 * 0.126799 / 25  = 0.01141191
        sum 0.06677150; root 0.2584018; times 100 / 9 = 2.8711

    claude-opus-5.5, overall: 145.6 + 92.2 + 130.65 + 88.4 + 80.3 + 88.9 + 124.95 = 751.00; / 9 = 83.4444, written 83.44.

    claude-fable-5.2, cost: 180.0986 + 291.8870 + 86.0849 + 333.4411 + 2896.7024 + 74.745184 + 33.138964 = 3896.098148, written 3896.0981; / 466 tasks = 8.36072, written 8.3607.
    """

    def records(self, rows=REAL_ROWS):
        return tool.records_of_rows(row_lines(rows), tool.suites_of_categories(REAL_CATEGORIES), csv_lines(REAL_TABLE_CSV), csv_lines(REAL_COST_CSV))

    def test_the_weights_and_the_order_of_the_suites(self):
        self.assertEqual(tool.suites_of_categories(REAL_CATEGORIES), [("Long Agentic", "long_agentic", 2.0), ("Reasoning", "reasoning", 1.0), ("Coding", "coding", 1.5), ("Browser", "browser", 1.0), ("Data Analysis", "data_analysis", 1.0), ("Research", "research", 1.0), ("Design", "design", 1.5)])

    def test_the_overall_of_fable_agrees_with_the_84_9_that_the_site_states(self):
        fable = self.records()[0]
        self.assertEqual((fable["livebench_model"], fable["short_name"], fable["stated"]), ("claude-fable-5.2", "Fable 5.2 xhigh", "84.9"))
        self.assertEqual((fable["score"], fable["rounded_as_stated"]), ("84.88", "84.9"))
        self.assertIn("stated_overall\tFable 5.2 xhigh\tstated 84.9\tcomputed 84.88\tcomputed_rounded_as_stated 84.9\tagrees yes", tool.printed_lines("20261106", tool.suites_of_categories(REAL_CATEGORIES), self.records()))
        # another stated number stops: 84.8 is not what 84.8833 rounds to.
        with self.assertRaises(tool.Stopped) as stopped:
            self.records([["claude-fable-5.2", "Claude Fable 5.2", "xhigh", "84.8", "", ""]])
        self.assertIn("computed from the suite scores 84.88, rounded to 1 decimals 84.9; stated in the rows table 84.8", str(stopped.exception))

    def test_the_spread_of_fable_against_the_hand_calculation(self):
        fable = self.records()[0]
        self.assertEqual(fable["spread"], "2.8711")
        self.assertAlmostEqual(100.0 * math.sqrt(0.06677150) / 9.0, 2.8711, places=4)
        self.assertEqual(fable["counts"], [18, 202, 24, 25, 150, 22, 25])
        self.assertEqual(fable["score_texts"], ["82.9", "88.8", "79.2", "86.9", "81.5", "94.5", "85.1"])

    def test_the_other_rows(self):
        fable, opus, sonnet, haiku, fable_max = self.records()
        self.assertEqual(opus["score"], "83.44")
        self.assertEqual((fable["total_cost"], fable["tasks_counted"], fable["cost_per_task"]), ("3896.0981", "466", "8.3607"))
        self.assertEqual([record["short_name"] for record in (opus, sonnet, haiku, fable_max)], ["Opus 5.5 max", "Sonnet 5.5 max", "Haiku 5.5 max", "Fable 5.2 max"])
        # the row that the site states only in words: the score as the text stands, the spread of claude-fable-5.2 as a stand-in, no cost.
        self.assertEqual((fable_max["score"], fable_max["spread"], fable_max["cost_per_task"], fable_max["how"]), ("84.2", "2.8711", "", "stand-in: the spread of claude-fable-5.2, because no suite scores are published for this row"))
        for record in (opus, sonnet, haiku):
            self.assertEqual(record["tasks_counted"], "466")
            self.assertTrue(0.0 < float(record["score"]) < float(fable["score"]))

    def test_both_outputs_are_read_by_rows_equal_to_best(self):
        with tempfile.TemporaryDirectory() as folder:
            arguments = write_inputs(folder, table_csv=REAL_TABLE_CSV, categories=REAL_CATEGORIES, cost_csv=REAL_COST_CSV, rows=REAL_ROWS, release="20261106")
            code, output, errors = run(arguments)
            self.assertEqual((code, errors), (0, ""))
            self.assertIn("lines_written\t5\tevaluations.tsv\nlines_written\t33\tmethods.tsv\n", output)
            # output 2 as a table of methods: 7 comparisons of one suite each and the comparison of the overall.
            code, output, errors = run_rule(["methods", str(Path(folder) / "methods.tsv")])
            self.assertEqual((code, errors), (0, ""))
            self.assertEqual(output.count("comparison\t"), 8)
            self.assertIn("comparison\tLiveBench 2.0 release 20261106, suite Long Agentic alone (18 tasks)\n", output)
            self.assertIn("comparison\tLiveBench 2.0 release 20261106, overall (the site's weighted mean of the suites)\n", output)
            # output 1 as a table of other evaluations, with a made-up table of models that holds the five rows and one row that LiveBench does not list.
            models = Path(folder) / "models.tsv"
            models.write_text("model\teffort\nClaude Fable 5.2\tmax\nClaude Fable 5.2\txhigh\nClaude Fable 5.2\thigh\nClaude Opus 5.5\tmax\nClaude Sonnet 5.5\tmax\nClaude Haiku 5.5\tmax\n", encoding="utf-8")
            code, output, errors = run_rule(["evaluations", "livebench_2_0_overall", "--table", str(models), "--other-evaluations", str(Path(folder) / "evaluations.tsv"), "--main-model", "Claude Fable 5.2", "--main-effort", "high"])
            self.assertEqual((code, errors), (0, ""))
            self.assertIn("evaluations\tLiveBench 2.0, overall (release 20261106)\tunit of the score: points from 0 to 100\n", output)
            # 0.6744898 * 2.8711 = 1.9365; 84.88 - 1.9365 = 82.9435.
            self.assertIn("best_row\tFable 5.2 xhigh\tscore 84.88\tspread 2.8711\thalf_width 1.9365\tequal_from 82.9435\tcost_per_task $8.361\n", output)
            self.assertIn("main_row\tFable 5.2 high\tnot listed by this evaluation\n", output)
            code, output, errors = run_rule(["names", "--other-evaluations", str(Path(folder) / "evaluations.tsv")])
            self.assertEqual((code, errors), (0, ""))
            self.assertIn("livebench_2_0_overall\tLiveBench 2.0, overall (release 20261106)\tfrom the table of other evaluations\trows 5\n", output)


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]])
