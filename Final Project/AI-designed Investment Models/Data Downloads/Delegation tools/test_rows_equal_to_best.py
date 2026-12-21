"""Tests of rows_equal_to_best.py.

Written by the AI (Claude Fable 5.2) on 2026-12-07. The class OtherEvaluations (an evaluation that comes from a table beside the table of models, the label cheapest_equal_row_among_those_with_a_cost, a main row that an evaluation does not list) was added by the helper agent `program-writer` (Claude Fable 5.2 at effort high) on 2026-12-07 from a brief of the main conversation; no test that stood before was changed. The class LeavingModelsOut (the option --leave-out-model of the command kinds), with the constants SIMULATED_* and UNCHANGED_PROGRAM_* and the function lines_without, was added by the helper `general-purpose` (Claude Opus 5.5, effort xhigh), standing in for `program-writer`, at the order of the main conversation (Claude Opus 5.5), 2026-12-21; no test that stood before was changed.

Run, from any folder:

    python -I -B test_rows_equal_to_best.py

Four kinds of numbers are used and kept apart:
- made-up numbers (the classes SmallFunctions, OrderOfTheTwoSteps, Combining, the made-up tables of the class CommandLine, and in the class OtherEvaluations the made-up evaluation "made_up_points" with its scores, spreads and costs; the limits that the tests expect there were calculated by hand before the tests were first run, and the calculation stands in the comments);
- a copy of 14 columns of the table `Claude models on the Artificial Analysis pages fetched 2026-12-07.tsv` and of the Elo intervals of the AA-Briefcase page of that day (TABLE_VALUES, ELO_INTERVALS), used in the class TheTableOf20261207; the limits the tests expect there were calculated by hand, and the calculation stands in the comments. The limits of the single evaluations were calculated before the program was first run; the combined score of CritPt and HLE-Diamond was calculated by hand after the first run, without using the program's numbers, and agrees with it to the decimals the test checks;
- four numbers of one paper on text search, as the delegation guide of 2026-12-07 gives them (the class Methods);
- SIMULATED tables of three made-up models (the constants SIMULATED_*, used in the class LeavingModelsOut), and two texts that the program printed and wrote for them before the option --leave-out-model was added (UNCHANGED_PROGRAM_PRINTED, UNCHANGED_PROGRAM_TABLE).

The class OrderOfTheTwoSteps tests the student's instruction of 2026-12-07: first the rows are filtered by score inside the 50% range, and only afterwards the cost is compared, among the rows that passed.

The tests write only inside temporary folders that Python creates and removes again.
"""
import contextlib
import importlib.util
import io
import itertools
import math
import sys
import tempfile
import unittest
from pathlib import Path

specification = importlib.util.spec_from_file_location("rows_equal_to_best", Path(__file__).resolve().with_name("rows_equal_to_best.py"))
tool = importlib.util.module_from_spec(specification)
specification.loader.exec_module(tool)

Z_OF_50_PERCENT = 0.6744897501960817
COLUMNS = ["model", "effort", "terminal_bench_4_1", "frontiercode_2_0", "critpt_v2_hard", "hle_diamond", "gdp_pdf", "briefcase_elo", "cost_per_task_terminal_bench_4_1_usd", "cost_per_task_frontiercode_2_0_usd", "cost_per_task_critpt_v2_hard_usd", "cost_per_task_hle_diamond_usd", "cost_per_task_gdp_pdf_usd", "cost_per_task_briefcase_usd"]
TABLE_VALUES = [
    'Claude_Fable_5.2 max 0.616 0.488 0.765 0.802 0.242 1779.1 31.590 43.374 6.353 1.734 2.518 59.352',
    'Claude_Fable_5.2 xhigh 0.616 0.476 0.735 0.758 0.214 1734.2 20.812 21.414 2.472 0.876 1.849 28.563',
    'Claude_Fable_5.2 high 0.601 0.491 0.730 0.738 0.218 1674.4 13.469 9.635 1.049 0.464 1.644 15.487',
    'Claude_Fable_5.2 medium 0.545 0.413 0.615 0.663 0.238 1621.4 5.251 2.686 0.367 0.183 1.557 6.835',
    'Claude_Fable_5.2 low 0.545 0.384 0.600 0.608 0.268 1564.3 4.340 2.117 0.313 0.128 1.533 5.617',
    'Claude_Opus_5.5 max 0.591 0.469 0.680 0.679 0.262 1794.4 13.109 13.455 2.577 1.198 1.552 21.046',
    'Claude_Opus_5.5 xhigh 0.596 0.442 0.675 0.640 0.266 1755.5 8.778 6.494 0.966 0.470 0.964 12.266',
    'Claude_Opus_5.5 high 0.561 0.359 0.595 0.556 0.288 1679.7 5.119 2.488 0.384 0.194 0.825 6.271',
    'Claude_Opus_5.5 medium 0.530 0.331 0.540 0.514 0.256 1614.0 4.043 1.709 0.251 0.130 0.795 4.398',
    'Claude_Opus_5.5 low 0.313 0.158 0.360 0.417 0.256 1276.6 2.078 0.627 0.119 0.035 0.764 1.153',
    'Claude_Sonnet_5.5 max 0.652 0.419 0.590 0.533 0.258 1809.8 12.646 11.558 1.927 0.804 0.794 20.474',
    'Claude_Sonnet_5.5 xhigh 0.566 0.356 0.575 0.441 0.246 1733.6 6.078 2.714 0.448 0.246 0.460 6.976',
    'Claude_Sonnet_5.5 high 0.439 0.255 0.515 0.338 0.252 1631.9 2.186 0.760 0.181 0.107 0.409 3.271',
    'Claude_Sonnet_5.5 medium 0.303 0.110 0.335 0.238 0.202 1436.3 1.578 0.324 0.093 0.033 0.381 1.392',
    'Claude_Sonnet_5.5 low 0.202 0.071 0.260 0.206 0.160 1266.8 1.285 0.250 0.073 0.015 0.372 0.802',
    'Claude_Haiku_5.5 max 0.333 0.349 0.435 0.296 0.208 1569.6 0.652 0.461 0.101 0.047 0.053 0.675',
    'Claude_Haiku_5.5 xhigh 0.288 0.299 0.475 0.288 0.182 1521.2 0.460 0.256 0.059 0.024 0.027 0.366',
    'Claude_Haiku_5.5 high 0.227 0.232 0.450 0.237 0.172 1438.8 0.331 0.140 0.033 0.011 0.023 0.223',
    'Claude_Haiku_5.5 medium 0.152 0.161 0.305 0.168 0.152 1362.8 0.194 0.076 0.017 0.004 0.021 0.133',
    'Claude_Haiku_5.5 low 0.126 0.080 0.215 0.141 0.112 1110.4 0.119 0.039 0.008 0.002 0.019 0.047',
]
# Per row of TABLE_VALUES, in its order: the Elo with two decimals, the distance to the lower end and the distance to the upper end of the 95% interval, as the AA-Briefcase page gave them.
ELO_INTERVALS = [(1779.14, 10, 12), (1734.20, 9, 11), (1674.36, 10, 11), (1621.41, 10, 10), (1564.34, 10, 10), (1794.38, 10, 10), (1755.46, 9, 10), (1679.66, 8, 9), (1614.05, 8, 9), (1276.60, 8, 9), (1809.81, 9, 11), (1733.60, 9, 10), (1631.89, 8, 10), (1436.29, 9, 9), (1266.82, 9, 9), (1569.57, 10, 10), (1521.24, 9, 10), (1438.77, 9, 9), (1362.79, 9, 8), (1110.44, 10, 9)]


def rows_of_the_table():
    return [dict(zip(COLUMNS, (value.replace("_", " ") for value in line.split(" ")))) for line in TABLE_VALUES]


def intervals_of_the_table():
    return {(row["model"], row["effort"]): tuple(float(value) for value in interval) for row, interval in zip(rows_of_the_table(), ELO_INTERVALS)}


def result_on_the_table(names, level=0.5, spread="tasks", around="best"):
    entries = tool.combined_entries([tool.entries_of_evaluation(rows_of_the_table(), name, spread, intervals_of_the_table()) for name in names])
    return tool.result_of_entries(entries, level, around)


def labels(entries):
    return sorted(tool.label_of_row(entry["row"]) for entry in entries)


def entry(name, score, spread, cost=None, step=0.001, with_cost=True):
    made = {"row": (name, ""), "score": score, "spread_below": spread, "spread_above": spread, "step": step}
    if with_cost:
        made["cost"] = cost
    return made


def run(arguments):
    output, errors = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
        code = tool.main(arguments)
    return code, output.getvalue(), errors.getvalue()


def write_table(path, columns, lines):
    Path(path).write_text("\t".join(columns) + "\n" + "".join("\t".join(line) + "\n" for line in lines), encoding="utf-8")


class SmallFunctions(unittest.TestCase):
    def test_z_of_level(self):
        self.assertAlmostEqual(tool.z_of_level(0.5), Z_OF_50_PERCENT, places=12)
        self.assertAlmostEqual(tool.z_of_level(0.95), 1.959963984540054, places=12)
        for level in (0.0, 1.0, -0.1, 1.2):
            with self.assertRaises(tool.Stopped):
                tool.z_of_level(level)

    def test_spread_of_share(self):
        # 0.652 * 0.348 = 0.226896; / 66 = 0.00343782; root = 0.0586329
        self.assertAlmostEqual(tool.spread_of_share(0.652, 66, 3, "tasks"), 0.0586329, places=6)
        # with 3 attempts per task: 0.226896 / 198 = 0.00114594; root = 0.0338517
        self.assertAlmostEqual(tool.spread_of_share(0.652, 66, 3, "attempts"), 0.0338517, places=6)
        self.assertEqual(tool.spread_of_share(0.0, 10, 1, "tasks"), 0.0)
        self.assertEqual(tool.spread_of_share(1.0, 10, 1, "tasks"), 0.0)
        for arguments in ((1.2, 10, 1, "tasks"), (-0.1, 10, 1, "tasks"), (0.5, 0, 1, "tasks"), (0.5, 10, 0, "attempts"), (0.5, 10, 1, "other")):
            with self.assertRaises(tool.Stopped):
                tool.spread_of_share(*arguments)

    def test_step_of_text(self):
        self.assertAlmostEqual(tool.step_of_text("0.616"), 0.001, places=12)
        self.assertAlmostEqual(tool.step_of_text("1779.1"), 0.1, places=12)
        self.assertAlmostEqual(tool.step_of_text(" 0.25 "), 0.01, places=12)
        self.assertEqual(tool.step_of_text("51"), 1.0)

    def test_label_of_row(self):
        self.assertEqual(tool.label_of_row(("Claude Fable 5.2", "high")), "Fable 5.2 high")
        self.assertEqual(tool.label_of_row(("BM25 search, then the model reads", "")), "BM25 search, then the model reads")

    def test_numbers_of_text(self):
        self.assertEqual(tool.number_of_text("0.5", "x"), 0.5)
        for text in ("abc", "nan", "inf", "", None):
            with self.assertRaises(tool.Stopped):
                tool.number_of_text(text, "x")
        self.assertEqual(tool.whole_number_of_text("51", "x"), 51)
        for text in ("5.5", "", None, "many"):
            with self.assertRaises(tool.Stopped):
                tool.whole_number_of_text(text, "x")

    def test_names_of_text(self):
        self.assertEqual(tool.names_of_text("critpt_v2_hard + hle_diamond"), ["critpt_v2_hard", "hle_diamond"])
        self.assertEqual(tool.names_of_text(" gdp_pdf "), ["gdp_pdf"])
        for text in ("", " + ", "unknown_name", "gdp_pdf + gdp_pdf"):
            with self.assertRaises(tool.Stopped):
                tool.names_of_text(text)

    def test_text_of_cost(self):
        self.assertEqual(tool.text_of_cost(9.6349), "$9.635")
        self.assertEqual(tool.text_of_cost(None), "(no cost given)")
        self.assertEqual(tool.text_of_cost(5800.0, "tokens per question"), "5800 tokens per question")
        self.assertEqual(tool.text_of_cost(0.058, ""), "0.058")
        self.assertEqual(tool.text_of_cost(None, "tokens"), "(no cost given)")


class OrderOfTheTwoSteps(unittest.TestCase):
    """Made-up rows. The best row A has the score 0.80 and the spread 0.04, so at the level 0.50 the range reaches down to 0.80 - 0.6744898 * 0.04 = 0.7730204. B (0.78) and D (0.775) lie inside, C (0.70) lies outside and is by far the cheapest."""

    def rows(self, cost_of_a=10.0, cost_of_b=5.0, cost_of_d=1.0, cost_of_c=0.01):
        return [entry("A", 0.80, 0.04, cost_of_a), entry("B", 0.78, 0.04, cost_of_b), entry("C", 0.70, 0.04, cost_of_c), entry("D", 0.775, 0.04, cost_of_d)]

    def test_step_1_works_on_rows_that_carry_no_cost_at_all(self):
        best, judged = tool.judged_entries([entry("A", 0.80, 0.04, with_cost=False), entry("B", 0.78, 0.04, with_cost=False), entry("C", 0.70, 0.04, with_cost=False), entry("D", 0.775, 0.04, with_cost=False)], 0.5, "best")
        self.assertEqual(best["row"], ("A", ""))
        self.assertEqual([row["equal"] for row in judged], [True, True, False, True])
        self.assertAlmostEqual(judged[0]["allowed_distance"], 0.0269796, places=6)
        self.assertAlmostEqual(judged[1]["margin"], 0.0269796 - 0.02, places=6)
        self.assertAlmostEqual(judged[2]["margin"], 0.0269796 - 0.10, places=6)

    def test_a_row_outside_the_range_is_never_chosen_however_cheap(self):
        for cost_of_c in (0.01, 0.0, -1000.0):
            result = tool.result_of_entries(self.rows(cost_of_c=cost_of_c), 0.5, "best")
            self.assertEqual(labels(result["equal"]), ["A", "B", "D"])
            self.assertEqual(result["cheapest"]["row"], ("D", ""))

    def test_the_costs_never_change_which_rows_are_equal(self):
        for costs in itertools.permutations((0.01, 1.0, 5.0, 10.0)):
            result = tool.result_of_entries(self.rows(*costs), 0.5, "best")
            self.assertEqual(labels(result["equal"]), ["A", "B", "D"])
            self.assertEqual(result["best"]["row"], ("A", ""))
            cost_of = dict(zip("ABD", costs[:3]))
            self.assertEqual(result["cheapest"]["row"], (min(cost_of, key=cost_of.get), ""))
            self.assertNotEqual(result["cheapest"]["row"], ("C", ""))

    def test_the_cheapest_equal_row_may_have_the_lowest_score_of_the_equal_rows(self):
        result = tool.result_of_entries(self.rows(), 0.5, "best")
        self.assertEqual(result["cheapest"]["row"], ("D", ""))
        self.assertEqual(min(result["equal"], key=lambda row: row["score"])["row"], ("D", ""))
        self.assertEqual([row["row"][0] for row in result["equal"]], ["D", "B", "A"])

    def test_other_orders_would_give_another_answer_on_these_rows(self):
        rows = self.rows()
        cheapest_of_all = min(rows, key=lambda row: row["cost"])["row"]
        best_score_per_dollar = max(rows, key=lambda row: row["score"] / row["cost"])["row"]
        highest_score = max(rows, key=lambda row: row["score"])["row"]
        chosen = tool.result_of_entries(rows, 0.5, "best")["cheapest"]["row"]
        self.assertEqual(cheapest_of_all, ("C", ""))
        self.assertEqual(best_score_per_dollar, ("C", ""))
        self.assertEqual(highest_score, ("A", ""))
        self.assertEqual(chosen, ("D", ""))

    def test_the_best_row_is_chosen_when_it_is_the_cheapest_equal_row(self):
        self.assertEqual(tool.result_of_entries(self.rows(cost_of_a=0.5), 0.5, "best")["cheapest"]["row"], ("A", ""))

    def test_a_tie_in_cost_goes_to_the_higher_score(self):
        self.assertEqual(tool.result_of_entries(self.rows(cost_of_b=1.0, cost_of_d=1.0), 0.5, "best")["cheapest"]["row"], ("B", ""))

    def test_a_cheap_row_is_chosen_only_once_the_range_of_step_1_holds_it(self):
        # level 0.95: z = 1.959964, range down to 0.80 - 0.0783986 = 0.7216014, C (0.70) still outside.
        self.assertEqual(tool.result_of_entries(self.rows(), 0.95, "best")["cheapest"]["row"], ("D", ""))
        # level 0.99: z = 2.5758293, range down to 0.80 - 0.1030332 = 0.6969668, C inside, and then C is the cheapest.
        result = tool.result_of_entries(self.rows(), 0.99, "best")
        self.assertEqual(labels(result["equal"]), ["A", "B", "C", "D"])
        self.assertEqual(result["cheapest"]["row"], ("C", ""))

    def test_rows_that_share_the_best_score_take_the_largest_spread_and_no_cost(self):
        for cost_of_first, cost_of_second in ((1.0, 100.0), (100.0, 1.0)):
            rows = [entry("first", 0.80, 0.04, cost_of_first), entry("second", 0.80, 0.05, cost_of_second), entry("third", 0.77, 0.04, 50.0)]
            best, judged = tool.judged_entries(rows, 0.5, "best")
            self.assertEqual(best["row"], ("second", ""))
            # with the spread 0.05 the range reaches down to 0.80 - 0.0337245 = 0.7662755, so 0.77 is equal; with 0.04 it would not be (0.7730204).
            self.assertEqual([row["equal"] for row in judged], [True, True, True])
        self.assertEqual([row["equal"] for row in tool.judged_entries([entry("first", 0.80, 0.04, 1.0), entry("third", 0.77, 0.04, 50.0)], 0.5, "best")[1]], [True, False])

    def test_around_difference_uses_both_spreads(self):
        rows = [entry("A", 0.80, 0.04, 10.0), {"row": ("E", ""), "score": 0.77, "spread_below": 0.5, "spread_above": 0.03, "cost": 1.0, "step": 0.001}]
        # around best: allowed 0.6744898 * 0.04 = 0.0269796 < 0.03, not equal.
        self.assertEqual([row["equal"] for row in tool.judged_entries(rows, 0.5, "best")[1]], [True, False])
        # around difference: allowed 0.6744898 * sqrt(0.04 ** 2 + 0.03 ** 2) = 0.6744898 * 0.05 = 0.0337245 >= 0.03, equal. The spread_below of the lower row (0.5) is not used.
        judged = tool.judged_entries(rows, 0.5, "difference")[1]
        self.assertEqual([row["equal"] for row in judged], [True, True])
        self.assertAlmostEqual(judged[1]["allowed_distance"], 0.0337245, places=6)
        with self.assertRaises(tool.Stopped):
            tool.judged_entries(rows, 0.5, "something else")
        with self.assertRaises(tool.Stopped):
            tool.judged_entries([], 0.5, "best")

    def test_many_made_up_tables_against_the_two_steps_written_out_again(self):
        # 300 made-up tables from a fixed seed. For each, the answer is worked out a second time here, in the order the student set: first the rows inside the range by score, then the lowest cost among those rows. Step 1 is also run on the same rows with every cost taken away and on the same rows with other costs: its verdicts must not move.
        import random
        generator = random.Random(20261207)
        for _table in range(300):
            level = generator.choice((0.5, 0.5, 0.8, 0.95))
            z = tool.z_of_level(level)
            rows = [entry(f"row {number}", round(generator.uniform(0.3, 0.9), 3), generator.uniform(0.005, 0.08), 10.0 ** generator.uniform(-3.0, 2.0)) for number in range(generator.randint(2, 8))]
            highest = max(row["score"] for row in rows)
            widest = max(row["spread_below"] for row in rows if row["score"] == highest)
            inside = [row for row in rows if highest - row["score"] <= z * widest + 1e-12]
            lowest_cost = min(row["cost"] for row in inside)
            expected_choice = max((row for row in inside if row["cost"] == lowest_cost), key=lambda row: row["score"])["row"]
            result = tool.result_of_entries(rows, level, "best")
            self.assertEqual(labels(result["equal"]), sorted(row["row"][0] for row in inside))
            self.assertEqual(result["cheapest"]["row"], expected_choice)
            verdicts = [(row["row"], row["equal"], row["margin"]) for row in result["judged"]]
            without_costs = [{key: value for key, value in row.items() if key != "cost"} for row in rows]
            self.assertEqual([(row["row"], row["equal"], row["margin"]) for row in tool.judged_entries(without_costs, level, "best")[1]], verdicts)
            other_costs = [{**row, "cost": 10.0 ** generator.uniform(-3.0, 2.0)} for row in rows]
            self.assertEqual([(row["row"], row["equal"], row["margin"]) for row in tool.result_of_entries(other_costs, level, "best")["judged"]], verdicts)

    def test_a_best_row_without_spread_is_equal_to_itself_only(self):
        result = tool.result_of_entries([entry("exact", 1.0, 0.0, 3.0), entry("also exact", 1.0, 0.0, 2.0), entry("nearly", 0.999, 0.01, 0.1)], 0.5, "best")
        self.assertEqual(labels(result["equal"]), ["also exact", "exact"])
        self.assertEqual(result["cheapest"]["row"], ("also exact", ""))

    def test_a_missing_cost_leaves_step_2_undecided_only_when_it_matters(self):
        undecided = tool.result_of_entries([entry("A", 0.80, 0.04, None), entry("B", 0.78, 0.04, 5.0)], 0.5, "best")
        self.assertIsNone(undecided["cheapest"])
        self.assertEqual(labels(undecided["without_cost"]), ["A"])
        self.assertEqual([row["row"][0] for row in undecided["equal"]], ["B", "A"])
        alone = tool.result_of_entries([entry("A", 0.80, 0.04, None), entry("C", 0.70, 0.04, 0.01)], 0.5, "best")
        self.assertEqual(alone["cheapest"]["row"], ("A", ""))
        outside = tool.result_of_entries([entry("A", 0.80, 0.04, 3.0), entry("B", 0.78, 0.04, 5.0), entry("C", 0.70, 0.04, None)], 0.5, "best")
        self.assertEqual(outside["cheapest"]["row"], ("A", ""))

    def test_rows_at_the_edge(self):
        # the range reaches down to 0.7730204; a row written as 0.773 misses it by 0.0000204, a row written as 0.774 is inside by 0.0009796; both are closer to the limit than the rounding step 0.001.
        rows = [entry("A", 0.80, 0.04, 10.0), entry("just outside", 0.773, 0.04, 1.0), entry("just inside", 0.774, 0.04, 2.0), entry("B", 0.78, 0.04, 5.0)]
        result = tool.result_of_entries(rows, 0.5, "best")
        self.assertEqual(labels(result["edge"]), ["just inside", "just outside"])
        self.assertEqual(result["cheapest"]["row"], ("just inside", ""))
        self.assertEqual(result["cheapest_not_at_the_edge"]["row"], ("B", ""))
        self.assertIsNone(tool.result_of_entries([entry("A", 0.80, 0.04, 10.0), entry("B", 0.78, 0.04, 5.0)], 0.5, "best")["cheapest_not_at_the_edge"])


class Combining(unittest.TestCase):
    """Made-up rows on two made-up evaluations X and Y."""

    def setUp(self):
        self.x = [entry("A", 0.8, 0.04, 10.0), entry("B", 0.6, 0.0489898, 20.0), entry("C", 0.4, 0.0489898, 30.0)]
        self.y = [entry("A", 0.6, 0.0244949, 1.0), entry("B", 0.7, 0.0229129, 2.0), entry("C", 0.2, 0.02, 3.0)]

    def test_standard_scores(self):
        # X: mean 0.6, population standard deviation sqrt((0.04 + 0 + 0.04) / 3) = 0.1632993
        standard = tool.standard_scores(self.x)
        self.assertAlmostEqual(standard[0]["score"], 1.2247449, places=6)
        self.assertAlmostEqual(standard[1]["score"], 0.0, places=12)
        self.assertAlmostEqual(standard[2]["score"], -1.2247449, places=6)
        self.assertAlmostEqual(standard[0]["spread_below"], 0.04 / 0.1632993, places=6)
        self.assertAlmostEqual(standard[0]["step"], 0.001 / 0.1632993, places=7)
        self.assertEqual(standard[0]["cost"], 10.0)
        with self.assertRaises(tool.Stopped):
            tool.standard_scores([entry("A", 0.5, 0.01, 1.0), entry("B", 0.5, 0.01, 1.0)])

    def test_two_evaluations(self):
        # Y: mean 0.5, population standard deviation sqrt((0.01 + 0.04 + 0.09) / 3) = 0.2160247
        # A: (1.2247449 + 0.1 / 0.2160247) / 2 = (1.2247449 + 0.4629100) / 2 = 0.8438274
        # B: (0 + 0.2 / 0.2160247) / 2 = 0.4629100;  C: (-1.2247449 - 0.3 / 0.2160247) / 2 = -1.3067375
        # spread of A: sqrt((0.04 / 0.1632993) ** 2 + (0.0244949 / 0.2160247) ** 2) / 2 = sqrt(0.06 + 0.0128571) / 2 = 0.1349603
        combined = tool.combined_entries([self.x, self.y])
        self.assertEqual([row["row"][0] for row in combined], ["A", "B", "C"])
        for row, expected in zip(combined, (0.8438274, 0.4629100, -1.3067375)):
            self.assertAlmostEqual(row["score"], expected, places=6)
        self.assertAlmostEqual(combined[0]["spread_below"], 0.1349603, places=6)
        self.assertAlmostEqual(combined[0]["spread_above"], 0.1349603, places=6)
        self.assertEqual([row["cost"] for row in combined], [5.5, 11.0, 16.5])
        self.assertAlmostEqual(combined[0]["step"], (0.001 / 0.1632993 + 0.001 / 0.2160247) / 2, places=8)
        # range of A at the level 0.50: 0.8438274 - 0.6744898 * 0.1349603 = 0.7527980, so B (0.4629100) is not equal.
        self.assertEqual(labels(tool.result_of_entries(combined, 0.5, "best")["equal"]), ["A"])
        # at the level 0.999 (z = 3.2905267) the range reaches down to 0.8438274 - 0.4440905 = 0.3997369, so B is equal and, being dearer, is not chosen.
        wide = tool.result_of_entries(combined, 0.999, "best")
        self.assertEqual(labels(wide["equal"]), ["A", "B"])
        self.assertEqual(wide["cheapest"]["row"], ("A", ""))

    def test_one_evaluation_is_left_as_it_is(self):
        self.assertEqual(tool.combined_entries([self.x]), self.x)

    def test_rows_in_another_order_stop(self):
        with self.assertRaises(tool.Stopped):
            tool.combined_entries([self.x, list(reversed(self.y))])


class TheTableOf20261207(unittest.TestCase):
    """The values are a copy of the table of 2026-12-07. Every limit below was calculated by hand from the table: those of the single evaluations before the program was first run, the combined score of CritPt and HLE-Diamond after it."""

    def test_terminal_bench_4_1(self):
        # best: Sonnet 5.5 max 0.652; sqrt(0.652 * 0.348 / 66) = 0.0586329; * 0.6744898 = 0.0395473; range down to 0.6124527.
        # inside: Fable 5.2 max 0.616 and Fable 5.2 xhigh 0.616; outside: Fable 5.2 high 0.601. Costs: 12.646, 31.590, 20.812.
        result = result_on_the_table(["terminal_bench_4_1"])
        self.assertEqual(tool.label_of_row(result["best"]["row"]), "Sonnet 5.5 max")
        self.assertAlmostEqual(result["best"]["score"] - Z_OF_50_PERCENT * result["best"]["spread_below"], 0.6124527, places=6)
        self.assertEqual(labels(result["equal"]), ["Fable 5.2 max", "Fable 5.2 xhigh", "Sonnet 5.5 max"])
        self.assertEqual(tool.label_of_row(result["cheapest"]["row"]), "Sonnet 5.5 max")
        self.assertEqual(result["edge"], [])

    def test_terminal_bench_4_1_with_the_spread_of_attempts(self):
        # sqrt(0.226896 / 198) = 0.0338517; * 0.6744898 = 0.0228326; range down to 0.6291674, so 0.616 is outside.
        result = result_on_the_table(["terminal_bench_4_1"], spread="attempts")
        self.assertEqual(labels(result["equal"]), ["Sonnet 5.5 max"])

    def test_frontiercode(self):
        # best: Fable 5.2 high 0.491; sqrt(0.491 * 0.509 / 132) = 0.0435125; * 0.6744898 = 0.0293487; range down to 0.4616513.
        # inside: Fable 5.2 max 0.488, Fable 5.2 xhigh 0.476, Opus 5.5 max 0.469; outside: Opus 5.5 xhigh 0.442. The best row is the cheapest of them (9.635).
        result = result_on_the_table(["frontiercode_2_0"])
        self.assertAlmostEqual(result["best"]["score"] - Z_OF_50_PERCENT * result["best"]["spread_below"], 0.4616513, places=6)
        self.assertEqual(labels(result["equal"]), ["Fable 5.2 high", "Fable 5.2 max", "Fable 5.2 xhigh", "Opus 5.5 max"])
        self.assertEqual(tool.label_of_row(result["cheapest"]["row"]), "Fable 5.2 high")
        self.assertAlmostEqual(result["cheapest"]["cost"], 9.635, places=9)

    def test_gdp_pdf_has_a_row_at_the_edge(self):
        # best: Opus 5.5 high 0.288; sqrt(0.288 * 0.712 / 100) = 0.0452831; * 0.6744898 = 0.0305430; range down to 0.2574570.
        # inside: Fable 5.2 low 0.268, Opus 5.5 xhigh 0.266, Opus 5.5 max 0.262, Sonnet 5.5 max 0.258 (by 0.0005430, less than the rounding step 0.001); outside: Opus 5.5 medium and low 0.256 (by 0.0014570).
        result = result_on_the_table(["gdp_pdf"])
        self.assertAlmostEqual(result["best"]["score"] - Z_OF_50_PERCENT * result["best"]["spread_below"], 0.2574570, places=6)
        self.assertEqual(labels(result["equal"]), ["Fable 5.2 low", "Opus 5.5 high", "Opus 5.5 max", "Opus 5.5 xhigh", "Sonnet 5.5 max"])
        self.assertEqual(labels(result["edge"]), ["Sonnet 5.5 max"])
        self.assertEqual(tool.label_of_row(result["cheapest"]["row"]), "Sonnet 5.5 max")
        self.assertEqual(tool.label_of_row(result["cheapest_not_at_the_edge"]["row"]), "Opus 5.5 high")

    def test_briefcase_elo(self):
        # best: Sonnet 5.5 max 1809.8 with 9 points down to the lower end of its 95% interval; 9 / 1.959964 = 4.5919; * 0.6744898 = 3.0972; range down to 1806.7028. The next row, Opus 5.5 max, stands at 1794.4.
        result = result_on_the_table(["briefcase_elo"])
        self.assertEqual(tool.label_of_row(result["best"]["row"]), "Sonnet 5.5 max")
        self.assertAlmostEqual(result["best"]["spread_below"], 4.5919, places=4)
        self.assertEqual(labels(result["equal"]), ["Sonnet 5.5 max"])
        # around difference: 0.6744898 * sqrt(9 ** 2 + 10 ** 2) / 1.959964 = 0.6744898 * 6.8643 = 4.6299, still less than the distance 15.4.
        difference = result_on_the_table(["briefcase_elo"], around="difference")
        self.assertEqual(labels(difference["equal"]), ["Sonnet 5.5 max"])
        opus_max = [row for row in difference["judged"] if tool.label_of_row(row["row"]) == "Opus 5.5 max"][0]
        self.assertAlmostEqual(opus_max["allowed_distance"], 4.6299, places=3)

    def test_briefcase_elo_needs_agreeing_intervals(self):
        rows = rows_of_the_table()
        with self.assertRaises(tool.Stopped):
            tool.entries_of_evaluation(rows, "briefcase_elo", "tasks", {})
        intervals = intervals_of_the_table()
        intervals[("Claude Fable 5.2", "max")] = (1779.3, 10.0, 12.0)
        with self.assertRaises(tool.Stopped):
            tool.entries_of_evaluation(rows, "briefcase_elo", "tasks", intervals)
        with self.assertRaises(tool.Stopped):
            tool.entries_of_evaluation(rows, "an unknown name", "tasks", intervals)
        with self.assertRaises(tool.Stopped):
            tool.entries_of_evaluation([], "gdp_pdf", "tasks", intervals)
        broken = rows_of_the_table()
        broken[3]["gdp_pdf"] = ""
        with self.assertRaises(tool.Stopped):
            tool.entries_of_evaluation(broken, "gdp_pdf", "tasks", intervals)

    def test_elo_intervals_of_rows(self):
        columns = ["model", "effort", "briefcase_elo", "interval_95_below_elo_points", "interval_95_above_elo_points"]
        self.assertEqual(tool.elo_intervals_of_rows([dict(zip(columns, ["Claude Fable 5.2", "max", "1779.14", "10", "12"]))]), {("Claude Fable 5.2", "max"): (1779.14, 10.0, 12.0)})
        for values in (["m", "e", "1779.14", "0", "12"], ["m", "e", "1779.14", "10", "-1"], ["m", "e", "1779.14", "ten", "12"], ["m", "e", "", "10", "12"]):
            with self.assertRaises(tool.Stopped):
                tool.elo_intervals_of_rows([dict(zip(columns, values))])

    def test_critpt_and_hle_diamond_combined(self):
        # CritPt: sum of the 20 scores 10.45, mean 0.5225, sum of squared deviations 0.510075, population standard deviation sqrt(0.02550375) = 0.159699.
        # HLE-Diamond: sum 9.261, mean 0.46305, sum of squared deviations 0.867933, population standard deviation sqrt(0.0433967) = 0.208319.
        # Fable 5.2 max: (0.765 - 0.5225) / 0.159699 = 1.51848 and (0.802 - 0.46305) / 0.208319 = 1.62707; mean 1.57278.
        # its spread: sqrt(0.765 * 0.235 / 40) = 0.067040, / 0.159699 = 0.419790; sqrt(0.802 * 0.198 / 1000) = 0.012601, / 0.208319 = 0.060489; sqrt(0.176224 + 0.003659) / 2 = 0.212063.
        # range down to 1.57278 - 0.6744898 * 0.212063 = 1.42975. Fable 5.2 xhigh: (1.33063 + 1.41586) / 2 = 1.37324, outside.
        result = result_on_the_table(["critpt_v2_hard", "hle_diamond"])
        self.assertEqual(tool.label_of_row(result["best"]["row"]), "Fable 5.2 max")
        self.assertAlmostEqual(result["best"]["score"], 1.57278, places=4)
        self.assertAlmostEqual(result["best"]["spread_below"], 0.212063, places=5)
        self.assertEqual(labels(result["equal"]), ["Fable 5.2 max"])
        self.assertAlmostEqual(result["best"]["cost"], (6.353 + 1.734) / 2, places=9)
        xhigh = [row for row in result["judged"] if tool.label_of_row(row["row"]) == "Fable 5.2 xhigh"][0]
        self.assertAlmostEqual(xhigh["score"], 1.37324, places=4)
        # each evaluation alone: on CritPt three rows are equal and the cheapest is Fable 5.2 high; on HLE-Diamond the best row stands alone.
        # CritPt: 0.765 - 0.6744898 * 0.067040 = 0.719782; HLE-Diamond: 0.802 - 0.6744898 * 0.012601 = 0.793501.
        critpt = result_on_the_table(["critpt_v2_hard"])
        self.assertEqual(labels(critpt["equal"]), ["Fable 5.2 high", "Fable 5.2 max", "Fable 5.2 xhigh"])
        self.assertEqual(tool.label_of_row(critpt["cheapest"]["row"]), "Fable 5.2 high")
        self.assertEqual(labels(result_on_the_table(["hle_diamond"])["equal"]), ["Fable 5.2 max"])


class Methods(unittest.TestCase):
    """The four numbers of the first comparison are those of one study as the delegation guide of 2026-12-07 gives them (51 questions on one long document: a reading agent 58.8% correct at $0.058 per question, BM25 search followed by the same model 51.0% at $0.020). The other lines are made up."""

    COLUMNS = ["comparison", "method", "score", "spread_of_score", "tasks", "attempts", "cost_per_task", "cost_unit"]
    STUDY = [["one long document", "reading agent", "0.588", "", "51", "", "0.058", "US dollars per question"], ["one long document", "BM25, then the model reads", "0.510", "", "51", "", "0.020", "US dollars per question"]]

    def rows(self, lines):
        return [dict(zip(self.COLUMNS, line)) for line in lines]

    def test_the_cheaper_method_is_chosen_only_when_step_1_keeps_it(self):
        # sqrt(0.588 * 0.412 / 51) = 0.0689211; * 0.6744898 = 0.0464866; range down to 0.5415134, so 0.510 is outside at the level 0.50.
        (comparison, entries), = tool.comparisons_of_method_rows(self.rows(self.STUDY), "tasks")
        self.assertEqual(comparison, "one long document")
        result = tool.result_of_entries(entries, 0.5, "best")
        self.assertEqual(labels(result["equal"]), ["reading agent"])
        self.assertEqual(result["cheapest"]["row"], ("reading agent", ""))
        self.assertAlmostEqual(result["best"]["score"] - Z_OF_50_PERCENT * result["best"]["spread_below"], 0.5415134, places=6)
        # around difference: 0.6744898 * sqrt(0.00475012 + 0.00490000) = 0.0662596, less than the distance 0.078: still outside.
        self.assertEqual(labels(tool.result_of_entries(entries, 0.5, "difference")["equal"]), ["reading agent"])
        # at the level 0.95: 1.959964 * 0.0689211 = 0.1350829; range down to 0.4529171, so 0.510 is inside, and it is the cheaper one.
        wide = tool.result_of_entries(entries, 0.95, "best")
        self.assertEqual(labels(wide["equal"]), ["BM25, then the model reads", "reading agent"])
        self.assertEqual(wide["cheapest"]["row"], ("BM25, then the model reads", ""))

    def test_a_stated_spread_is_used_as_it_stands(self):
        lines = [["c", "first", "77.4", "1.76", "", "", "39", "times the tokens of the second"], ["c", "second", "74.7", "1.66", "", "", "1", "times the tokens of the second"], ["d", "third", "0.5", "", "100", "4", "", ""]]
        comparisons = tool.comparisons_of_method_rows(self.rows(lines), "attempts")
        self.assertEqual([name for name, _entries in comparisons], ["c", "d"])
        first, second = comparisons[0][1]
        self.assertEqual((first["spread_below"], first["spread_above"], first["cost"]), (1.76, 1.76, 39.0))
        self.assertAlmostEqual(first["step"], 0.1, places=12)
        # 77.4 - 0.6744898 * 1.76 = 76.2129, so 74.7 is outside.
        self.assertEqual(labels(tool.result_of_entries([first, second], 0.5, "best")["equal"]), ["first"])
        third = comparisons[1][1][0]
        self.assertIsNone(third["cost"])
        self.assertAlmostEqual(third["spread_below"], math.sqrt(0.25 / 400), places=12)
        self.assertAlmostEqual(tool.comparisons_of_method_rows(self.rows(lines), "tasks")[1][1][0]["spread_below"], math.sqrt(0.25 / 100), places=12)
        self.assertEqual(tool.cost_units_of_method_rows(self.rows(lines)), {"c": "times the tokens of the second", "d": ""})
        lines[1][7] = "another unit"
        with self.assertRaises(tool.Stopped):
            tool.cost_units_of_method_rows(self.rows(lines))
        lines[1][6] = ""
        self.assertEqual(tool.cost_units_of_method_rows(self.rows(lines))["c"], "times the tokens of the second")

    def test_lines_that_cannot_be_used_stop(self):
        for lines in ([["c", "", "0.5", "", "10", "", "1", ""]], [["c", "m", "high", "", "10", "", "1", ""]], [["c", "m", "0.5", "", "", "", "1", ""]], [["c", "m", "0.5", "-0.1", "", "", "1", ""]], [["c", "m", "0.5", "", "ten", "", "1", ""]], [["c", "m", "0.5", "", "10", "", "-1", ""]], [["c", "m", "0.5", "", "10", "", "cheap", ""]], [["c", "m", "1.5", "", "10", "", "1", ""]], [["c", "m", "0.5", "", "10", "", "1", ""], ["c", "m", "0.6", "", "10", "", "1", ""]]):
            with self.assertRaises(tool.Stopped):
                tool.comparisons_of_method_rows(self.rows(lines), "tasks")
        self.assertEqual(len(tool.comparisons_of_method_rows(self.rows([["c", "m", "0.5", "", "10", "", "1", ""], ["d", "m", "0.6", "", "10", "", "1", ""]]), "tasks")), 2)
        with self.assertRaises(tool.Stopped) as stopped:
            tool.comparisons_of_method_rows(self.rows([["c", "m", "0.5", "", "", "", "1", ""]]), "tasks")
        self.assertIn("neither spread_of_score nor tasks is given", str(stopped.exception))

    def test_empty_attempts_mean_one_attempt(self):
        (_comparison, entries), = tool.comparisons_of_method_rows(self.rows(self.STUDY), "attempts")
        self.assertAlmostEqual(entries[0]["spread_below"], math.sqrt(0.588 * 0.412 / 51), places=12)

    def test_the_command(self):
        with tempfile.TemporaryDirectory() as folder:
            table = Path(folder) / "methods.tsv"
            write_table(table, self.COLUMNS, self.STUDY + [["made up", "x", "0.80", "0.04", "", "", "", ""], ["made up", "y", "0.78", "0.04", "", "", "5", ""]])
            code, output, _errors = run(["methods", str(table)])
            self.assertEqual(code, 0)
            self.assertIn("comparison\tone long document\n", output)
            self.assertIn("best_row\treading agent\tscore 0.588\tspread 0.0689\thalf_width 0.0465\tequal_from 0.5415\tcost_per_task 0.058 US dollars per question\n", output)
            self.assertIn("equal_rows\t1\treading agent 0.588 0.058 US dollars per question\n", output)
            self.assertIn("cheapest_equal_row\treading agent\tscore 0.588\tcost_per_task 0.058 US dollars per question\n", output)
            self.assertIn("comparison\tmade up\n", output)
            self.assertIn("equal_rows\t2\ty 0.780 5; x 0.800 (no cost given)\n", output)
            self.assertIn("cheapest_equal_row\tnot decided: no cost is given for x\n", output)
            code, output, _errors = run(["methods", str(table), "--level", "0.95"])
            self.assertEqual(code, 0)
            self.assertIn("cheapest_equal_row\tBM25, then the model reads\tscore 0.510\tcost_per_task 0.02 US dollars per question\n", output)
            write_table(table, self.COLUMNS, [["c", "x", "0.80", "0.04", "", "", "1", "tokens"], ["c", "y", "0.78", "0.04", "", "", "5", "US dollars"]])
            code, _output, errors = run(["methods", str(table)])
            self.assertEqual(code, 2)
            self.assertIn("different units", errors)
            write_table(table, ["comparison", "method"], [["c", "m"]])
            code, output, errors = run(["methods", str(table)])
            self.assertEqual((code, output), (2, ""))
            self.assertIn("stopped\t", errors)
            write_table(table, self.COLUMNS, [])
            self.assertEqual(run(["methods", str(table)])[0], 2)
            self.assertEqual(run(["methods", str(Path(folder) / "no such file.tsv")])[0], 2)


class CommandLine(unittest.TestCase):
    def files(self, folder):
        table, intervals, kinds = Path(folder) / "models.tsv", Path(folder) / "intervals.tsv", Path(folder) / "kinds.tsv"
        write_table(table, COLUMNS, [[value.replace("_", " ") for value in line.split(" ")] for line in TABLE_VALUES])
        write_table(intervals, ["model", "effort", "briefcase_elo", "interval_95_below_elo_points", "interval_95_above_elo_points", "name_on_the_page"], [[row["model"], row["effort"], f"{elo:.2f}", str(below), str(above), "a name"] for row, (elo, below, above) in zip(rows_of_the_table(), ELO_INTERVALS)])
        write_table(kinds, ["kind_of_work", "evaluations", "helper", "why_these_evaluations"], [["writing programs", "frontiercode_2_0", "program-writer", "a reason"], ["many files", "briefcase_elo", "many-files-reader", "a reason"], ["reasoning", "critpt_v2_hard + hle_diamond", "blind-checker", "a reason"], ["long documents", "gdp_pdf", "none", "a reason"]])
        return table, intervals, kinds

    def test_kinds(self):
        with tempfile.TemporaryDirectory() as folder:
            table, intervals, kinds = self.files(folder)
            base = ["kinds", "--table", str(table), "--elo-intervals", str(intervals), "--kinds", str(kinds)]
            code, output, errors = run(base + ["--main-model", "Claude Fable 5.2", "--main-effort", "max"])
            self.assertEqual((code, errors), (0, ""))
            self.assertEqual(output.count("kind\t"), 4)
            self.assertIn("kind\twriting programs\thelper program-writer\nevaluations\tFrontierCode-AA 2.0\tunit of the score: share between 0 and 1\nsettings\tlevel 0.5\tz 0.6745\tspread tasks\taround best\nbest_row\tFable 5.2 high\tscore 0.491\tspread 0.0435\thalf_width 0.0293\tequal_from 0.4617\tcost_per_task $9.635\n", output)
            self.assertIn("equal_rows\t4\tFable 5.2 high 0.491 $9.635; Opus 5.5 max 0.469 $13.455; Fable 5.2 xhigh 0.476 $21.414; Fable 5.2 max 0.488 $43.374\n", output)
            self.assertIn("cheapest_equal_row\tFable 5.2 high\tscore 0.491\tcost_per_task $9.635\nat_the_edge\tnone\nmain_row\tFable 5.2 max\tscore 0.488\tequal_to_best yes\tcost_per_task $43.374\n", output)
            self.assertIn("evaluations\tAA-Briefcase v1.1 (Elo)\tunit of the score: Elo points\n", output)
            self.assertIn("best_row\tSonnet 5.5 max\tscore 1809.8\tspread 4.5919\thalf_width 3.0972\tequal_from 1806.7028\tcost_per_task $20.474\n", output)
            self.assertIn("main_row\tFable 5.2 max\tscore 1779.1\tequal_to_best no\tcost_per_task $59.352\n", output)
            self.assertIn("evaluations\tCritPt v2 (hard subset) + HLE-Diamond\tunit of the score: mean of standard scores\n", output)
            self.assertIn("at_the_edge\tSonnet 5.5 max (equal, margin +0.00054)\ncheapest_equal_row_not_at_the_edge\tOpus 5.5 high\tscore 0.288\tcost_per_task $0.825\n", output)
            self.assertIn("cheapest_under_other_settings\taround best, spread attempts: Opus 5.5 high (1 equal)\taround difference, spread tasks: Sonnet 5.5 high (9 equal)\taround difference, spread attempts: Opus 5.5 high (1 equal)\n", output)
            code, output, _errors = run(base)
            self.assertEqual(code, 0)
            self.assertNotIn("main_row", output)
            code, output, _errors = run(base + ["--spread", "attempts", "--around", "difference", "--level", "0.9"])
            self.assertEqual(code, 0)
            self.assertIn("settings\tlevel 0.9\tz 1.6449\tspread attempts\taround difference\n", output)
            self.assertIn("cheapest_under_other_settings\taround best, spread tasks: ", output)
            self.assertNotIn("equal_from", output)

    def test_kinds_writes_a_table_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as folder:
            table, intervals, kinds = self.files(folder)
            output_file = Path(folder) / "result.tsv"
            base = ["kinds", "--table", str(table), "--elo-intervals", str(intervals), "--kinds", str(kinds), "--main-model", "Claude Fable 5.2", "--main-effort", "max", "--output", str(output_file)]
            code, output, _errors = run(base)
            self.assertEqual(code, 0)
            self.assertIn("lines_written\t4\tresult.tsv\n", output)
            written = output_file.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(written), 5)
            header = written[0].split("\t")
            self.assertEqual(header[:4], ["kind_of_work", "evaluations", "helper", "best_row"])
            self.assertEqual(header[-3:], ["cheapest_equal_row_if_around_best_spread_attempts", "cheapest_equal_row_if_around_difference_spread_tasks", "cheapest_equal_row_if_around_difference_spread_attempts"])
            first = dict(zip(header, written[1].split("\t")))
            self.assertEqual((first["kind_of_work"], first["best_row"], first["best_score"], first["count_of_equal_rows"], first["cheapest_equal_row"], first["its_cost_per_task_usd"], first["main_row"], first["main_row_is_equal_to_best"], first["main_row_cost_per_task_usd"]), ("writing programs", "Fable 5.2 high", "0.491", "4", "Fable 5.2 high", "9.635", "Fable 5.2 max", "yes", "43.374"))
            last = dict(zip(header, written[4].split("\t")))
            self.assertEqual((last["cheapest_equal_row"], last["rows_at_the_edge"], last["cheapest_equal_row_not_at_the_edge"], last["main_row_is_equal_to_best"]), ("Sonnet 5.5 max", "Sonnet 5.5 max", "Opus 5.5 high", "no"))
            self.assertTrue(all(len(line.split("\t")) == len(header) for line in written))
            before = output_file.read_bytes()
            code, output, errors = run(base)
            self.assertEqual((code, output), (2, ""))
            self.assertIn("does not overwrite", errors)
            self.assertEqual(output_file.read_bytes(), before)

    def test_inputs_that_cannot_be_used_stop_with_code_2(self):
        with tempfile.TemporaryDirectory() as folder:
            table, intervals, kinds = self.files(folder)
            base = ["kinds", "--table", str(table), "--elo-intervals", str(intervals), "--kinds", str(kinds)]
            self.assertEqual(run(base + ["--main-model", "Claude Fable 5.2"])[0], 2)
            self.assertEqual(run(base + ["--main-effort", "max"])[0], 2)
            self.assertEqual(run(base + ["--main-model", "Claude Fable 5.2", "--main-effort", "unknown"])[0], 2)
            self.assertEqual(run(base + ["--level", "1"])[0], 2)
            self.assertEqual(run(["kinds", "--table", str(table), "--kinds", str(kinds)])[0], 2)
            self.assertEqual(run(["kinds", "--table", str(Path(folder) / "no such file.tsv"), "--kinds", str(kinds)])[0], 2)
            write_table(kinds, ["kind_of_work", "evaluations", "helper"], [["a kind", "an unknown evaluation", "none"]])
            self.assertEqual(run(base)[0], 2)
            write_table(kinds, ["kind_of_work", "evaluations", "helper"], [])
            self.assertEqual(run(base)[0], 2)
            write_table(kinds, ["kind_of_work", "evaluations"], [["a kind", "gdp_pdf"]])
            code, output, errors = run(base)
            self.assertEqual((code, output), (2, ""))
            self.assertIn("lacks the columns: helper", errors)
            kept = tool.MOST_ROWS_READ
            tool.MOST_ROWS_READ = 5
            try:
                self.assertEqual(run(["evaluations", "gdp_pdf", "--table", str(table)])[0], 2)
            finally:
                tool.MOST_ROWS_READ = kept
            write_table(intervals, ["model", "effort", "briefcase_elo", "interval_95_below_elo_points", "interval_95_above_elo_points"], [["Claude Fable 5.2", "max", "1779.14", "0", "12"]])
            self.assertEqual(run(["evaluations", "briefcase_elo", "--table", str(table), "--elo-intervals", str(intervals)])[0], 2)

    def test_evaluations(self):
        with tempfile.TemporaryDirectory() as folder:
            table, intervals, _kinds = self.files(folder)
            code, output, _errors = run(["evaluations", "terminal_bench_4_1", "--table", str(table)])
            self.assertEqual(code, 0)
            self.assertIn("kind\t(evaluations named in the call)\thelper none\n", output)
            self.assertIn("best_row\tSonnet 5.5 max\tscore 0.652\tspread 0.0586\thalf_width 0.0395\tequal_from 0.6125\tcost_per_task $12.646\n", output)
            self.assertIn("equal_rows\t3\tSonnet 5.5 max 0.652 $12.646; Fable 5.2 xhigh 0.616 $20.812; Fable 5.2 max 0.616 $31.590\n", output)
            self.assertEqual(run(["evaluations", "briefcase_elo", "--table", str(table)])[0], 2)
            self.assertEqual(run(["evaluations", "briefcase_elo", "--table", str(table), "--elo-intervals", str(intervals)])[0], 0)

    def test_band(self):
        code, output, _errors = run(["band", "--best", "0.588", "--tasks", "51", "--other", "0.510"])
        self.assertEqual(code, 0)
        self.assertEqual(output, "settings\tlevel 0.5\tz 0.6745\nspread tasks\tbest 0.5880\tspread 0.0689\thalf_width 0.0465\tequal_from 0.5415\nspread tasks\tother 0.5100\tdistance 0.0780\taround best: not equal\taround difference: not equal (allowed 0.0663)\n")
        code, output, _errors = run(["band", "--best", "0.588", "--tasks", "51", "--other", "0.510", "--level", "0.95"])
        self.assertIn("around best: equal\taround difference: equal (allowed 0.1925)\n", output)
        code, output, _errors = run(["band", "--best", "0.652", "--tasks", "66", "--attempts", "3", "--other", "0.616"])
        self.assertIn("spread tasks\tother 0.6160\tdistance 0.0360\taround best: equal\t", output)
        self.assertIn("spread attempts\tbest 0.6520\tspread 0.0339\thalf_width 0.0228\tequal_from 0.6292\n", output)
        # 0.6744898 * sqrt(0.652 * 0.348 / 198 + 0.616 * 0.384 / 198) = 0.6744898 * sqrt(0.00114594 + 0.00119467) = 0.6744898 * 0.0483799 = 0.0326318
        self.assertIn("spread attempts\tother 0.6160\tdistance 0.0360\taround best: not equal\taround difference: not equal (allowed 0.0326)\n", output)
        self.assertEqual(run(["band", "--best", "1.2", "--tasks", "51"])[0], 2)

    def test_names(self):
        code, output, _errors = run(["names"])
        self.assertEqual(code, 0)
        self.assertEqual(len(output.splitlines()), 9)
        self.assertIn("critpt_v2_hard\tCritPt v2 (hard subset)\tshare\ttasks 40\tattempts per task 5\n", output)
        self.assertIn("briefcase_elo\tAA-Briefcase v1.1 (Elo)\telo\ttasks 91\tattempts per task 1\n", output)


OTHER_COLUMNS = ["evaluation", "label", "unit_of_the_score", "model", "effort", "score", "spread_of_score", "cost_per_task_usd", "a column that is not read"]
# A made-up evaluation that lists four of the 20 rows of the table, in another order than the table has them. The best row, Fable 5.2 xhigh, has the score 80.0 and the spread 4.0, so at the level 0.50 the range reaches down to 80 - 0.6744898 * 4 = 77.3020410. Opus 5.5 max (78.0) and Haiku 5.5 max (77.5) lie inside; Sonnet 5.5 max (70.0) lies outside and is by far the cheapest.
OTHER_LINES = [
    ["made_up_points", "Made-up evaluation", "made-up points from 0 to 100", "Claude Haiku 5.5", "max", "77.5", "4.0", "1", "x"],
    ["made_up_points", "Made-up evaluation", "made-up points from 0 to 100", "Claude Sonnet 5.5", "max", "70.0", "4.0", "0.01", "x"],
    ["made_up_points", "Made-up evaluation", "made-up points from 0 to 100", "Claude Opus 5.5", "max", "78.0", "4.0", "5", "x"],
    ["made_up_points", "Made-up evaluation", "made-up points from 0 to 100", "Claude Fable 5.2", "xhigh", "80.0", "4.0", "10", "x"],
]


def other_lines(*changes):
    """Returns OTHER_LINES with the cells changed that `changes` names as (line, column, value)."""
    lines = [list(line) for line in OTHER_LINES]
    for position, column, value in changes:
        lines[position][OTHER_COLUMNS.index(column)] = value
    return lines


def others_of(lines):
    return tool.other_evaluations_of_rows([dict(zip(OTHER_COLUMNS, line)) for line in lines])


def result_on_the_other_evaluation(lines, level=0.5, spread="tasks", around="best"):
    return tool.result_of_entries(tool.combined_entries([tool.entries_of_evaluation(rows_of_the_table(), "made_up_points", spread, {}, others_of(lines))]), level, around)


class OtherEvaluations(unittest.TestCase):
    """An evaluation that comes from a table beside the table of models (the option --other-evaluations). Added by the helper agent `program-writer` on 2026-12-07. The evaluation "made_up_points", its label, its unit, its scores, spreads and costs are made up; the 20 rows of the table of models are those of TABLE_VALUES, of which only the names are used here."""

    def files(self, folder, lines=None, kinds=None):
        table, other, kinds_file = Path(folder) / "models.tsv", Path(folder) / "other.tsv", Path(folder) / "kinds.tsv"
        write_table(table, COLUMNS, [[value.replace("_", " ") for value in line.split(" ")] for line in TABLE_VALUES])
        write_table(other, OTHER_COLUMNS, OTHER_LINES if lines is None else lines)
        write_table(kinds_file, ["kind_of_work", "evaluations", "helper"], kinds or [["writing programs", "frontiercode_2_0", "program-writer"], ["a made-up kind", "made_up_points", "made-up-helper"]])
        return table, other, kinds_file

    def test_reading_the_table(self):
        others = others_of(OTHER_LINES)
        self.assertEqual(list(others), ["made_up_points"])
        self.assertEqual((others["made_up_points"]["label"], others["made_up_points"]["unit"]), ("Made-up evaluation", "made-up points from 0 to 100"))
        self.assertEqual(list(others["made_up_points"]["rows"]), [("Claude Haiku 5.5", "max"), ("Claude Sonnet 5.5", "max"), ("Claude Opus 5.5", "max"), ("Claude Fable 5.2", "xhigh")])
        self.assertEqual(others["made_up_points"]["rows"][("Claude Fable 5.2", "xhigh")], {"score_text": "80.0", "score": 80.0, "spread": 4.0, "cost": 10.0})
        self.assertEqual(tool.other_evaluations_of_rows([]), {})
        # an empty cost is allowed and means that no cost is given; a spread of 0 is allowed; the score keeps its text.
        changed = others_of(other_lines((0, "cost_per_task_usd", ""), (0, "spread_of_score", "0"), (0, "score", " 77.50 ")))["made_up_points"]["rows"][("Claude Haiku 5.5", "max")]
        self.assertEqual(changed, {"score_text": "77.50", "score": 77.5, "spread": 0.0, "cost": None})
        # two evaluations in one table, each with its own label and unit; one row may stand in both.
        two = others_of(OTHER_LINES + [["second_one", "Second", "another unit", "Claude Haiku 5.5", "max", "3", "1", "", "x"]])
        self.assertEqual(list(two), ["made_up_points", "second_one"])
        self.assertEqual((two["second_one"]["label"], two["second_one"]["unit"], len(two["second_one"]["rows"]), len(two["made_up_points"]["rows"])), ("Second", "another unit", 1, 4))

    def test_lines_that_cannot_be_used_stop(self):
        for changes, words in (
            (((1, "evaluation", ""),), "names no evaluation"),
            (((1, "evaluation", "  "),), "names no evaluation"),
            (((1, "evaluation", "made_up + points"),), "contains '+'"),
            (((1, "evaluation", "gdp_pdf"),), "names an evaluation that this program has itself: gdp_pdf"),
            (((1, "label", "Another label"),), "gives the evaluation made_up_points different labels"),
            (((3, "unit_of_the_score", "another unit"),), "gives the evaluation made_up_points different units of the score"),
            (((2, "model", "Claude Haiku 5.5"),), "has two lines for Haiku 5.5 max on the evaluation made_up_points"),
            (((0, "score", "high"),), "the score of Haiku 5.5 max on the evaluation made_up_points is no number"),
            (((0, "score", ""),), "the score of Haiku 5.5 max on the evaluation made_up_points is no number"),
            (((0, "score", "nan"),), "the score of Haiku 5.5 max on the evaluation made_up_points is not a finite number"),
            (((0, "score", "inf"),), "the score of Haiku 5.5 max on the evaluation made_up_points is not a finite number"),
            (((0, "spread_of_score", ""),), "the spread of Haiku 5.5 max on the evaluation made_up_points is empty"),
            (((0, "spread_of_score", " "),), "the spread of Haiku 5.5 max on the evaluation made_up_points is empty"),
            (((0, "spread_of_score", "wide"),), "the spread of Haiku 5.5 max on the evaluation made_up_points is no number"),
            (((0, "spread_of_score", "nan"),), "the spread of Haiku 5.5 max on the evaluation made_up_points is not a finite number"),
            (((0, "spread_of_score", "inf"),), "the spread of Haiku 5.5 max on the evaluation made_up_points is not a finite number"),
            (((0, "spread_of_score", "-0.1"),), "the spread of Haiku 5.5 max on the evaluation made_up_points is negative"),
            (((0, "cost_per_task_usd", "cheap"),), "the cost of Haiku 5.5 max on the evaluation made_up_points is no number"),
            (((0, "cost_per_task_usd", "inf"),), "the cost of Haiku 5.5 max on the evaluation made_up_points is not a finite number"),
            (((0, "cost_per_task_usd", "-1"),), "the cost of Haiku 5.5 max on the evaluation made_up_points is negative"),
        ):
            with self.assertRaises(tool.Stopped, msg=words) as stopped:
                others_of(other_lines(*changes))
            self.assertIn(words, str(stopped.exception))

    def test_the_entries_are_the_listed_rows_in_the_order_of_the_table_of_models(self):
        others = others_of(OTHER_LINES)
        entries = tool.entries_of_evaluation(rows_of_the_table(), "made_up_points", "tasks", {}, others)
        self.assertEqual([tool.label_of_row(row["row"]) for row in entries], ["Fable 5.2 xhigh", "Opus 5.5 max", "Sonnet 5.5 max", "Haiku 5.5 max"])
        self.assertEqual(entries[0], {"row": ("Claude Fable 5.2", "xhigh"), "score": 80.0, "spread_below": 4.0, "spread_above": 4.0, "cost": 10.0, "step": tool.step_of_text("80.0"), "score_text": "80.0"})
        self.assertAlmostEqual(entries[0]["step"], 0.1, places=12)
        # the table states one spread: it is the same for both values of --spread.
        self.assertEqual(tool.entries_of_evaluation(rows_of_the_table(), "made_up_points", "attempts", {}, others), entries)
        # a missing cost is None.
        without = tool.entries_of_evaluation(rows_of_the_table(), "made_up_points", "tasks", {}, others_of(other_lines((2, "cost_per_task_usd", ""))))
        self.assertEqual([row["cost"] for row in without], [10.0, None, 0.01, 1.0])
        # a listed row that the table of models lacks stops.
        with self.assertRaises(tool.Stopped) as stopped:
            tool.entries_of_evaluation(rows_of_the_table()[:6], "made_up_points", "tasks", {}, others)
        self.assertIn("the evaluation made_up_points lists rows that the table of models lacks: Haiku 5.5 max; Sonnet 5.5 max", str(stopped.exception))
        with self.assertRaises(tool.Stopped):
            tool.entries_of_evaluation(rows_of_the_table(), "made_up_points", "tasks", {}, others_of(other_lines((0, "effort", "highest"))))
        # without the table the name is unknown; with it, the evaluations of the table of models are read as before.
        for no_others in (None, {}):
            with self.assertRaises(tool.Stopped) as stopped:
                tool.entries_of_evaluation(rows_of_the_table(), "made_up_points", "tasks", {}, no_others)
            self.assertIn("unknown evaluation: made_up_points", str(stopped.exception))
        self.assertEqual(tool.entries_of_evaluation(rows_of_the_table(), "gdp_pdf", "tasks", {}, others), tool.entries_of_evaluation(rows_of_the_table(), "gdp_pdf", "tasks", {}))
        # the function changes nothing that it is given.
        self.assertEqual(others, others_of(OTHER_LINES))

    def test_step_1_by_score_alone_and_step_2_by_cost_alone(self):
        result = result_on_the_other_evaluation(OTHER_LINES)
        self.assertEqual(tool.label_of_row(result["best"]["row"]), "Fable 5.2 xhigh")
        self.assertAlmostEqual(result["best"]["score"] - Z_OF_50_PERCENT * result["best"]["spread_below"], 77.3020410, places=6)
        self.assertEqual(labels(result["equal"]), ["Fable 5.2 xhigh", "Haiku 5.5 max", "Opus 5.5 max"])
        self.assertEqual(tool.label_of_row(result["cheapest"]["row"]), "Haiku 5.5 max")
        self.assertEqual(result["cheapest_with_cost"]["row"], result["cheapest"]["row"])
        # whatever the costs are, the same three rows are equal, the cheapest of those three is chosen, and Sonnet 5.5 max (outside the range) never is.
        names = [tool.label_of_row((line[3], line[4])) for line in OTHER_LINES]
        for costs in itertools.permutations(("0.001", "1", "5", "10")):
            result = result_on_the_other_evaluation(other_lines(*((position, "cost_per_task_usd", cost) for position, cost in enumerate(costs))))
            self.assertEqual(labels(result["equal"]), ["Fable 5.2 xhigh", "Haiku 5.5 max", "Opus 5.5 max"])
            cost_of = {name: float(cost) for name, cost in zip(names, costs) if name != "Sonnet 5.5 max"}
            self.assertEqual(tool.label_of_row(result["cheapest"]["row"]), min(cost_of, key=cost_of.get))
        # only once the range of step 1 holds it is the cheap row chosen: at the level 0.99, z = 2.5758293, the range reaches down to 80 - 10.3033 = 69.6967, and 70.0 lies inside.
        wide = result_on_the_other_evaluation(OTHER_LINES, level=0.99)
        self.assertEqual(labels(wide["equal"]), ["Fable 5.2 xhigh", "Haiku 5.5 max", "Opus 5.5 max", "Sonnet 5.5 max"])
        self.assertEqual(tool.label_of_row(wide["cheapest"]["row"]), "Sonnet 5.5 max")
        # around difference: 0.6744898 * sqrt(4 ** 2 + 4 ** 2) = 0.6744898 * 5.6568542 = 3.8154902, less than the distance 10 of Sonnet 5.5 max.
        difference = result_on_the_other_evaluation(OTHER_LINES, around="difference")
        self.assertEqual(labels(difference["equal"]), ["Fable 5.2 xhigh", "Haiku 5.5 max", "Opus 5.5 max"])
        self.assertAlmostEqual(difference["judged"][2]["allowed_distance"], 3.8154902, places=6)

    def test_the_cheapest_of_the_equal_rows_that_have_a_cost(self):
        # decided, every equal row with a cost: the same row as the cheapest.
        decided = tool.result_of_entries([entry("A", 0.80, 0.04, 10.0), entry("B", 0.78, 0.04, 5.0), entry("C", 0.70, 0.04, 0.01)], 0.5, "best")
        self.assertEqual((decided["cheapest"]["row"], decided["cheapest_with_cost"]["row"]), (("B", ""), ("B", "")))
        # not decided: A has no cost; of B (5.0) and D (1.0), D is the cheapest that has a cost. C is cheaper still and lies outside the range.
        undecided = tool.result_of_entries([entry("A", 0.80, 0.04, None), entry("B", 0.78, 0.04, 5.0), entry("C", 0.70, 0.04, 0.01), entry("D", 0.775, 0.04, 1.0)], 0.5, "best")
        self.assertIsNone(undecided["cheapest"])
        self.assertEqual(undecided["cheapest_with_cost"]["row"], ("D", ""))
        # not decided and no equal row has a cost.
        none = tool.result_of_entries([entry("A", 0.80, 0.04, None), entry("B", 0.78, 0.04, None), entry("C", 0.70, 0.04, 0.01)], 0.5, "best")
        self.assertIsNone(none["cheapest"])
        self.assertIsNone(none["cheapest_with_cost"])
        # decided because one row alone is equal, and that row has no cost.
        alone = tool.result_of_entries([entry("A", 0.80, 0.04, None), entry("C", 0.70, 0.04, 0.01)], 0.5, "best")
        self.assertEqual(alone["cheapest"]["row"], ("A", ""))
        self.assertIsNone(alone["cheapest_with_cost"])

    def test_the_block_of_evaluations(self):
        with tempfile.TemporaryDirectory() as folder:
            table, other, _kinds = self.files(folder)
            code, output, errors = run(["evaluations", "made_up_points", "--table", str(table), "--other-evaluations", str(other), "--main-model", "Claude Opus 5.5", "--main-effort", "max"])
            self.assertEqual((code, errors), (0, ""))
            # 0.6744898 * 4 = 2.6979590; 80 - 2.6979590 = 77.3020410. The scores stand as the table writes them; spread, half width and equal_from keep four decimals.
            self.assertEqual(output.split("\n"), [
                "kind\t(evaluations named in the call)\thelper none",
                "evaluations\tMade-up evaluation\tunit of the score: made-up points from 0 to 100",
                "settings\tlevel 0.5\tz 0.6745\tspread tasks\taround best",
                "best_row\tFable 5.2 xhigh\tscore 80.0\tspread 4.0000\thalf_width 2.6980\tequal_from 77.3020\tcost_per_task $10.000",
                "equal_rows\t3\tHaiku 5.5 max 77.5 $1.000; Opus 5.5 max 78.0 $5.000; Fable 5.2 xhigh 80.0 $10.000",
                "cheapest_equal_row\tHaiku 5.5 max\tscore 77.5\tcost_per_task $1.000",
                "at_the_edge\tnone",
                "main_row\tOpus 5.5 max\tscore 78.0\tequal_to_best yes\tcost_per_task $5.000",
                "cheapest_under_other_settings\taround best, spread attempts: Haiku 5.5 max (3 equal)\taround difference, spread tasks: Haiku 5.5 max (3 equal)\taround difference, spread attempts: Haiku 5.5 max (3 equal)",
                "",
                "",
            ])
            self.assertNotIn("cheapest_equal_row_among_those_with_a_cost", output)
            # the evaluations of the table of models print the same with and without the option.
            with_option = run(["evaluations", "frontiercode_2_0", "--table", str(table), "--other-evaluations", str(other), "--main-model", "Claude Fable 5.2", "--main-effort", "max"])
            self.assertEqual(with_option, run(["evaluations", "frontiercode_2_0", "--table", str(table), "--main-model", "Claude Fable 5.2", "--main-effort", "max"]))
            self.assertEqual(with_option[0], 0)

    def test_the_score_is_printed_as_its_text_stands(self):
        with tempfile.TemporaryDirectory() as folder:
            lines = [["points", "Points", "points", "Claude Fable 5.2", "xhigh", "84.88", "2.8711", "8.3607", ""], ["points", "Points", "points", "Claude Fable 5.2", "max", "84.2", "2.8711", "9", ""], ["points", "Points", "points", "Claude Opus 5.5", "max", "83", "3", "5.61", ""]]
            table, other, _kinds = self.files(folder, lines)
            code, output, errors = run(["evaluations", "points", "--table", str(table), "--other-evaluations", str(other), "--main-model", "Claude Fable 5.2", "--main-effort", "max"])
            self.assertEqual((code, errors), (0, ""))
            # 0.6744898 * 2.8711 = 1.9365275; 84.88 - 1.9365275 = 82.9434725. Opus 5.5 max, written "83" (rounding step 1), lies 0.0565275 inside, which is less than that step: at the edge.
            self.assertIn("best_row\tFable 5.2 xhigh\tscore 84.88\tspread 2.8711\thalf_width 1.9365\tequal_from 82.9435\tcost_per_task $8.361\n", output)
            self.assertIn("equal_rows\t3\tOpus 5.5 max 83 $5.610; Fable 5.2 xhigh 84.88 $8.361; Fable 5.2 max 84.2 $9.000\n", output)
            self.assertIn("cheapest_equal_row\tOpus 5.5 max\tscore 83\tcost_per_task $5.610\n", output)
            self.assertIn("at_the_edge\tOpus 5.5 max (equal, margin +0.05653)\n", output)
            self.assertIn("cheapest_equal_row_not_at_the_edge\tFable 5.2 xhigh\tscore 84.88\tcost_per_task $8.361\n", output)
            self.assertIn("main_row\tFable 5.2 max\tscore 84.2\tequal_to_best yes\tcost_per_task $9.000\n", output)
            for other_form in ("84.20", "84.200", "84.880", "83.0"):
                self.assertNotIn(other_form, output)

    def test_a_missing_cost_leaves_step_2_undecided_and_names_the_cheapest_with_a_cost(self):
        with tempfile.TemporaryDirectory() as folder:
            table, other, kinds = self.files(folder, other_lines((2, "cost_per_task_usd", "")))
            output_file = Path(folder) / "result.tsv"
            code, output, errors = run(["kinds", "--table", str(table), "--kinds", str(kinds), "--other-evaluations", str(other), "--main-model", "Claude Opus 5.5", "--main-effort", "max", "--output", str(output_file)])
            self.assertEqual((code, errors), (0, ""))
            self.assertIn("kind\ta made-up kind\thelper made-up-helper\nevaluations\tMade-up evaluation\tunit of the score: made-up points from 0 to 100\n", output)
            self.assertIn("equal_rows\t3\tHaiku 5.5 max 77.5 $1.000; Fable 5.2 xhigh 80.0 $10.000; Opus 5.5 max 78.0 (no cost given)\ncheapest_equal_row\tnot decided: no cost is given for Opus 5.5 max\ncheapest_equal_row_among_those_with_a_cost\tHaiku 5.5 max\tscore 77.5\tcost_per_task $1.000\nat_the_edge\tnone\nmain_row\tOpus 5.5 max\tscore 78.0\tequal_to_best yes\tcost_per_task (no cost given)\ncheapest_under_other_settings\taround best, spread attempts: not decided (3 equal)\taround difference, spread tasks: not decided (3 equal)\taround difference, spread attempts: not decided (3 equal)\n", output)
            self.assertEqual(output.count("cheapest_equal_row_among_those_with_a_cost"), 1)
            written = [line.split("\t") for line in output_file.read_text(encoding="utf-8").splitlines()]
            header = written[0]
            self.assertEqual(header, ["kind_of_work", "evaluations", "helper", "best_row", "best_score", "half_width_of_the_range", "count_of_equal_rows", "equal_rows_cheapest_first_with_score_and_cost_per_task_usd", "cheapest_equal_row", "its_score", "its_cost_per_task_usd", "cheapest_equal_row_among_those_with_a_cost", "rows_at_the_edge", "cheapest_equal_row_not_at_the_edge", "main_row", "main_row_is_equal_to_best", "main_row_cost_per_task_usd", "cheapest_equal_row_if_around_best_spread_attempts", "cheapest_equal_row_if_around_difference_spread_tasks", "cheapest_equal_row_if_around_difference_spread_attempts"])
            self.assertTrue(all(len(line) == len(header) for line in written))
            # a decided kind: the new column holds the cheapest equal row itself.
            self.assertEqual(written[1], ["writing programs", "FrontierCode-AA 2.0", "program-writer", "Fable 5.2 high", "0.491", "0.0293", "4", "Fable 5.2 high 0.491 $9.635; Opus 5.5 max 0.469 $13.455; Fable 5.2 xhigh 0.476 $21.414; Fable 5.2 max 0.488 $43.374", "Fable 5.2 high", "0.491", "9.635", "Fable 5.2 high", "none", "", "Opus 5.5 max", "yes", "13.455", "Fable 5.2 high", "Fable 5.2 high", "Fable 5.2 high"])
            # the kind that is not decided; the main row is listed and equal, and has no cost.
            self.assertEqual(written[2], ["a made-up kind", "Made-up evaluation", "made-up-helper", "Fable 5.2 xhigh", "80.0", "2.6980", "3", "Haiku 5.5 max 77.5 $1.000; Fable 5.2 xhigh 80.0 $10.000; Opus 5.5 max 78.0 (no cost given)", "not decided", "", "", "Haiku 5.5 max", "none", "", "Opus 5.5 max", "yes", "", "not decided", "not decided", "not decided"])

    def test_no_equal_row_with_a_cost_and_a_single_equal_row_without_a_cost(self):
        with tempfile.TemporaryDirectory() as folder:
            # the three equal rows have no cost; the row outside the range has one.
            table, other, kinds = self.files(folder, other_lines((0, "cost_per_task_usd", ""), (2, "cost_per_task_usd", ""), (3, "cost_per_task_usd", "")))
            output_file = Path(folder) / "none.tsv"
            code, output, errors = run(["kinds", "--table", str(table), "--kinds", str(kinds), "--other-evaluations", str(other), "--output", str(output_file)])
            self.assertEqual((code, errors), (0, ""))
            self.assertIn("equal_rows\t3\tFable 5.2 xhigh 80.0 (no cost given); Opus 5.5 max 78.0 (no cost given); Haiku 5.5 max 77.5 (no cost given)\ncheapest_equal_row\tnot decided: no cost is given for Fable 5.2 xhigh; Opus 5.5 max; Haiku 5.5 max\ncheapest_equal_row_among_those_with_a_cost\tnone\n", output)
            header, _first, second = [line.split("\t") for line in output_file.read_text(encoding="utf-8").splitlines()]
            line = dict(zip(header, second))
            self.assertEqual((line["cheapest_equal_row"], line["its_score"], line["its_cost_per_task_usd"], line["cheapest_equal_row_among_those_with_a_cost"], line["main_row"], line["main_row_is_equal_to_best"], line["main_row_cost_per_task_usd"]), ("not decided", "", "", "", "", "", ""))
            # one row alone is equal and has no cost: step 2 is decided, and no equal row has a cost. At the level 0.5 the range around 80.0 with the spread 0.5 reaches down to 80 - 0.3372449 = 79.6627551.
            table, other, kinds = self.files(folder, other_lines((0, "spread_of_score", "0.5"), (1, "spread_of_score", "0.5"), (2, "spread_of_score", "0.5"), (3, "spread_of_score", "0.5"), (3, "cost_per_task_usd", "")))
            output_file = Path(folder) / "alone.tsv"
            code, output, errors = run(["kinds", "--table", str(table), "--kinds", str(kinds), "--other-evaluations", str(other), "--output", str(output_file)])
            self.assertEqual((code, errors), (0, ""))
            self.assertIn("best_row\tFable 5.2 xhigh\tscore 80.0\tspread 0.5000\thalf_width 0.3372\tequal_from 79.6628\tcost_per_task (no cost given)\nequal_rows\t1\tFable 5.2 xhigh 80.0 (no cost given)\ncheapest_equal_row\tFable 5.2 xhigh\tscore 80.0\tcost_per_task (no cost given)\nat_the_edge\tnone\n", output)
            self.assertNotIn("cheapest_equal_row_among_those_with_a_cost", output)
            header, _first, second = [line.split("\t") for line in output_file.read_text(encoding="utf-8").splitlines()]
            line = dict(zip(header, second))
            self.assertEqual((line["cheapest_equal_row"], line["its_score"], line["its_cost_per_task_usd"], line["cheapest_equal_row_among_those_with_a_cost"]), ("Fable 5.2 xhigh", "80.0", "", ""))

    def test_a_main_row_that_the_evaluation_does_not_list(self):
        with tempfile.TemporaryDirectory() as folder:
            table, other, kinds = self.files(folder)
            output_file = Path(folder) / "result.tsv"
            base = ["kinds", "--table", str(table), "--kinds", str(kinds), "--other-evaluations", str(other)]
            code, output, errors = run(base + ["--main-model", "Claude Fable 5.2", "--main-effort", "max", "--output", str(output_file)])
            self.assertEqual((code, errors), (0, ""))
            # the kind of the table of models prints the main row as before; the made-up evaluation does not list it, and the program goes on.
            self.assertIn("main_row\tFable 5.2 max\tscore 0.488\tequal_to_best yes\tcost_per_task $43.374\n", output)
            self.assertIn("at_the_edge\tnone\nmain_row\tFable 5.2 max\tnot listed by this evaluation\ncheapest_under_other_settings\t", output)
            self.assertEqual(output.count("main_row\t"), 2)
            header, first, second = [line.split("\t") for line in output_file.read_text(encoding="utf-8").splitlines()]
            first, second = dict(zip(header, first)), dict(zip(header, second))
            self.assertEqual((first["main_row"], first["main_row_is_equal_to_best"], first["main_row_cost_per_task_usd"]), ("Fable 5.2 max", "yes", "43.374"))
            self.assertEqual((second["main_row"], second["main_row_is_equal_to_best"], second["main_row_cost_per_task_usd"]), ("Fable 5.2 max", "not listed", ""))
            self.assertEqual((second["cheapest_equal_row"], second["its_score"], second["its_cost_per_task_usd"], second["cheapest_equal_row_among_those_with_a_cost"]), ("Haiku 5.5 max", "77.5", "1.000", "Haiku 5.5 max"))
            # a main row that the table of models lacks still stops, for a kind of either sort.
            for evaluation in ("made_up_points", "frontiercode_2_0"):
                code, output, errors = run(["evaluations", evaluation, "--table", str(table), "--other-evaluations", str(other), "--main-model", "Claude Fable 5.2", "--main-effort", "unknown"])
                self.assertEqual((code, output), (2, ""))
                self.assertIn("stopped\tthe table has no row Fable 5.2 unknown\n", errors)

    def test_it_cannot_be_combined_with_another_evaluation(self):
        others = others_of(OTHER_LINES)
        self.assertEqual(tool.names_of_text(" made_up_points ", others), ["made_up_points"])
        self.assertEqual(tool.names_of_text("critpt_v2_hard + hle_diamond", others), ["critpt_v2_hard", "hle_diamond"])
        for text in ("made_up_points + gdp_pdf", "gdp_pdf + made_up_points", "critpt_v2_hard + made_up_points + hle_diamond"):
            with self.assertRaises(tool.Stopped) as stopped:
                tool.names_of_text(text, others)
            self.assertIn("the evaluation made_up_points comes from the table of other evaluations and cannot be combined with another evaluation by ' + '", str(stopped.exception))
            self.assertIn("standard scores over the same rows cannot be formed", str(stopped.exception))
        for text, no_others in (("made_up_points", None), ("made_up_points", {}), ("no_such_name", others), ("made_up_points + made_up_points", others)):
            with self.assertRaises(tool.Stopped):
                tool.names_of_text(text, no_others)
        with self.assertRaises(tool.Stopped) as stopped:
            tool.names_of_text("no_such_name", others)
        self.assertIn("unknown evaluation: no_such_name (known: terminal_bench_4_1, ", str(stopped.exception))
        self.assertIn(", briefcase_elo, made_up_points)", str(stopped.exception))
        # the function that combines refuses such entries too, and lists of different length.
        own = tool.entries_of_evaluation(rows_of_the_table(), "made_up_points", "tasks", {}, others)
        with self.assertRaises(tool.Stopped) as stopped:
            tool.combined_entries([own, tool.entries_of_evaluation(rows_of_the_table(), "gdp_pdf", "tasks", {})])
        self.assertIn("cannot be combined with another evaluation", str(stopped.exception))
        with self.assertRaises(tool.Stopped):
            tool.combined_entries([[entry("A", 0.8, 0.04, 1.0), entry("B", 0.6, 0.04, 1.0)], [entry("A", 0.8, 0.04, 1.0)]])
        # Added by the main conversation (Claude Fable 5.2 at effort max) on 2026-12-07, when it checked the helper's work with planted faults: in the case above the shorter list has one entry, and a list of one entry stops for another reason (no standard score can be formed), so that case passes also without the check on the lengths. Here both lists can be standardized, the longer one first and then the shorter one first, and only the check on the lengths stops.
        three, two = [entry("A", 0.8, 0.04, 1.0), entry("B", 0.6, 0.04, 1.0), entry("C", 0.5, 0.04, 1.0)], [entry("A", 0.8, 0.04, 1.0), entry("B", 0.6, 0.04, 1.0)]
        for lists in ([three, two], [two, three]):
            with self.assertRaises(tool.Stopped) as stopped:
                tool.combined_entries(lists)
            self.assertEqual(str(stopped.exception), "the evaluations do not list the same rows in the same order")
        self.assertEqual(tool.combined_entries([own]), own)
        with tempfile.TemporaryDirectory() as folder:
            table, other, kinds = self.files(folder, kinds=[["a made-up kind", "made_up_points + frontiercode_2_0", "none"]])
            for arguments in (["evaluations", "made_up_points + frontiercode_2_0", "--table", str(table), "--other-evaluations", str(other)], ["kinds", "--table", str(table), "--kinds", str(kinds), "--other-evaluations", str(other)]):
                code, output, errors = run(arguments)
                self.assertEqual((code, output), (2, ""))
                self.assertIn("cannot be combined with another evaluation by ' + '", errors)

    def test_tables_that_cannot_be_used_stop_with_code_2(self):
        with tempfile.TemporaryDirectory() as folder:
            table, other, kinds = self.files(folder)
            base = ["evaluations", "made_up_points", "--table", str(table)]
            code, output, errors = run(base)
            self.assertEqual((code, output), (2, ""))
            self.assertIn("unknown evaluation: made_up_points", errors)
            code, output, errors = run(base + ["--other-evaluations", str(Path(folder) / "no such file.tsv")])
            self.assertEqual((code, output), (2, ""))
            self.assertIn("the table of other evaluations is no file", errors)
            write_table(other, OTHER_COLUMNS[:6] + OTHER_COLUMNS[7:], [line[:6] + line[7:] for line in OTHER_LINES])
            code, output, errors = run(base + ["--other-evaluations", str(other)])
            self.assertEqual((code, output), (2, ""))
            self.assertIn("the table of other evaluations lacks the columns: spread_of_score", errors)
            write_table(other, OTHER_COLUMNS, other_lines((1, "spread_of_score", "")))
            for arguments in (base + ["--other-evaluations", str(other)], ["kinds", "--table", str(table), "--kinds", str(kinds), "--other-evaluations", str(other)], ["names", "--other-evaluations", str(other)]):
                code, output, errors = run(arguments)
                self.assertEqual((code, output), (2, ""))
                self.assertIn("stopped\tthe spread of Sonnet 5.5 max on the evaluation made_up_points is empty\n", errors)
            write_table(other, OTHER_COLUMNS, other_lines((0, "effort", "highest")))
            code, output, errors = run(base + ["--other-evaluations", str(other)])
            self.assertEqual((code, output), (2, ""))
            self.assertIn("the evaluation made_up_points lists rows that the table of models lacks: Haiku 5.5 highest", errors)

    def test_names_with_the_option(self):
        with tempfile.TemporaryDirectory() as folder:
            _table, other, _kinds = self.files(folder, OTHER_LINES + [["second_one", "Second", "another unit", "Claude Haiku 5.5", "max", "3", "1", "", "x"]])
            code, output, errors = run(["names", "--other-evaluations", str(other)])
            self.assertEqual((code, errors), (0, ""))
            lines = output.splitlines()
            self.assertEqual(len(lines), 11)
            self.assertEqual("\n".join(lines[:9]) + "\n", run(["names"])[1])
            self.assertEqual(lines[9:], ["made_up_points\tMade-up evaluation\tfrom the table of other evaluations\trows 4", "second_one\tSecond\tfrom the table of other evaluations\trows 1"])

    def test_methods_names_the_cheapest_with_a_cost_when_step_2_is_not_decided(self):
        columns = ["comparison", "method", "score", "spread_of_score", "tasks", "attempts", "cost_per_task", "cost_unit"]
        with tempfile.TemporaryDirectory() as folder:
            table = Path(folder) / "methods.tsv"
            # x (0.80, spread 0.04) is the best; the range reaches down to 0.7730204, so y (0.78) and w (0.775) are equal and v (0.70) is not. x has no cost.
            write_table(table, columns, [["made up", "x", "0.80", "0.04", "", "", "", ""], ["made up", "y", "0.78", "0.04", "", "", "5", "tokens per question"], ["made up", "v", "0.70", "0.04", "", "", "0.1", "tokens per question"], ["made up", "w", "0.775", "0.04", "", "", "2.5", "tokens per question"], ["no cost at all", "x", "0.80", "0.04", "", "", "", ""], ["no cost at all", "y", "0.78", "0.04", "", "", "", ""], ["decided", "x", "0.80", "0.04", "", "", "7", ""], ["decided", "y", "0.78", "0.04", "", "", "5", ""]])
            code, output, errors = run(["methods", str(table)])
            self.assertEqual((code, errors), (0, ""))
            self.assertIn("equal_rows\t3\tw 0.775 2.5 tokens per question; y 0.780 5 tokens per question; x 0.800 (no cost given)\ncheapest_equal_row\tnot decided: no cost is given for x\ncheapest_equal_row_among_those_with_a_cost\tw\tscore 0.775\tcost_per_task 2.5 tokens per question\nat_the_edge\t", output)
            self.assertIn("cheapest_equal_row\tnot decided: no cost is given for x; y\ncheapest_equal_row_among_those_with_a_cost\tnone\nat_the_edge\t", output)
            self.assertIn("cheapest_equal_row\ty\tscore 0.780\tcost_per_task 5\nat_the_edge\t", output)
            self.assertEqual(output.count("cheapest_equal_row_among_those_with_a_cost"), 2)


# SIMULATED data of the class LeavingModelsOut (added on 2026-12-21). Three made-up models at two effort levels each; every name, score, spread and cost below is made up and stands for no real model. "Simulated Alpha" plays the part of a model whose usage allowance is exhausted: it has the best scores on every evaluation, so leaving it out changes the result of every kind of work.
SIMULATED_MODEL_COLUMNS = ["model", "effort", "frontiercode_2_0", "cost_per_task_frontiercode_2_0_usd", "critpt_v2_hard", "cost_per_task_critpt_v2_hard_usd", "hle_diamond", "cost_per_task_hle_diamond_usd", "briefcase_elo", "cost_per_task_briefcase_usd"]
SIMULATED_MODEL_LINES = [
    ["Simulated Alpha", "high", "0.600", "10.000", "0.700", "4.000", "0.750", "2.000", "1800.0", "30.000"],
    ["Simulated Alpha", "low", "0.550", "3.000", "0.600", "1.000", "0.650", "0.500", "1750.0", "10.000"],
    ["Simulated Beta", "high", "0.500", "6.000", "0.550", "2.000", "0.600", "1.000", "1700.0", "20.000"],
    ["Simulated Beta", "low", "0.480", "2.000", "0.500", "0.800", "0.580", "0.400", "1697.0", "8.000"],
    ["Simulated Gamma", "high", "0.400", "1.000", "0.450", "0.500", "0.500", "0.300", "1690.0", "5.000"],
    ["Simulated Gamma", "low", "0.300", "0.500", "0.300", "0.200", "0.400", "0.100", "1600.0", "2.000"],
]
SIMULATED_ELO_COLUMNS = ["model", "effort", "briefcase_elo", "interval_95_below_elo_points", "interval_95_above_elo_points"]
SIMULATED_ELO_LINES = [
    ["Simulated Alpha", "high", "1800.00", "10", "10"],
    ["Simulated Alpha", "low", "1750.00", "10", "10"],
    ["Simulated Beta", "high", "1700.00", "10", "12"],
    ["Simulated Beta", "low", "1697.00", "9", "9"],
    ["Simulated Gamma", "high", "1690.00", "8", "8"],
    ["Simulated Gamma", "low", "1600.00", "10", "10"],
]
# The columns are OTHER_COLUMNS; the model stands in the fourth column (position 3). Simulated Alpha has 1 line in made_up_points and 2 in only_alpha_points, 3 in all; only_alpha_points lists no other model.
SIMULATED_OTHER_LINES = [
    ["made_up_points", "Made-up evaluation", "made-up points from 0 to 100", "Simulated Alpha", "high", "80.0", "4.0", "10", "x"],
    ["made_up_points", "Made-up evaluation", "made-up points from 0 to 100", "Simulated Beta", "high", "78.0", "4.0", "5", "x"],
    ["made_up_points", "Made-up evaluation", "made-up points from 0 to 100", "Simulated Gamma", "high", "70.0", "4.0", "0.01", "x"],
    ["only_alpha_points", "Made-up evaluation of Alpha alone", "made-up points", "Simulated Alpha", "high", "60.0", "2.0", "1", "x"],
    ["only_alpha_points", "Made-up evaluation of Alpha alone", "made-up points", "Simulated Alpha", "low", "50.0", "2.0", "", "x"],
]
SIMULATED_KINDS = [["simulated writing", "frontiercode_2_0", "program-writer"], ["simulated reasoning", "critpt_v2_hard + hle_diamond", "blind-checker"], ["simulated many files", "briefcase_elo", "many-files-reader"], ["simulated long work", "made_up_points", "none"]]
# What the program printed and wrote for the SIMULATED tables WITHOUT the option (command: kinds with the four SIMULATED tables, --main-model "Simulated Beta" --main-effort high --output result.tsv). Both texts were produced on 2026-12-21 by the program as it stood before the option was added (sha256 f9c70be917c77152d0f88c9ed9409423b40b054350c1bac12532165a989aa2d8, the version of commit 93ab176), run from a copy in a scratch folder, and pasted here unchanged. They are what "byte-identical without the option" is tested against.
UNCHANGED_PROGRAM_PRINTED = (
    'kind\tsimulated writing\thelper program-writer\n'
    'evaluations\tFrontierCode-AA 2.0\tunit of the score: share between 0 and 1\n'
    'settings\tlevel 0.5\tz 0.6745\tspread tasks\taround best\n'
    'best_row\tSimulated Alpha high\tscore 0.600\tspread 0.0426\thalf_width 0.0288\tequal_from 0.5712\tcost_per_task $10.000\n'
    'equal_rows\t1\tSimulated Alpha high 0.600 $10.000\n'
    'cheapest_equal_row\tSimulated Alpha high\tscore 0.600\tcost_per_task $10.000\n'
    'at_the_edge\tnone\n'
    'main_row\tSimulated Beta high\tscore 0.500\tequal_to_best no\tcost_per_task $6.000\n'
    'cheapest_under_other_settings\taround best, spread attempts: Simulated Alpha high (1 equal)\taround difference, spread tasks: Simulated Alpha high (1 equal)\taround difference, spread attempts: Simulated Alpha high (1 equal)\n'
    '\n'
    'kind\tsimulated reasoning\thelper blind-checker\n'
    'evaluations\tCritPt v2 (hard subset) + HLE-Diamond\tunit of the score: mean of standard scores\n'
    'settings\tlevel 0.5\tz 0.6745\tspread tasks\taround best\n'
    'best_row\tSimulated Alpha high\tscore 1.506\tspread 0.2970\thalf_width 0.2003\tequal_from 1.3052\tcost_per_task $3.000\n'
    'equal_rows\t1\tSimulated Alpha high 1.506 $3.000\n'
    'cheapest_equal_row\tSimulated Alpha high\tscore 1.506\tcost_per_task $3.000\n'
    'at_the_edge\tnone\n'
    'main_row\tSimulated Beta high\tscore 0.224\tequal_to_best no\tcost_per_task $1.500\n'
    'cheapest_under_other_settings\taround best, spread attempts: Simulated Alpha high (1 equal)\taround difference, spread tasks: Simulated Alpha high (1 equal)\taround difference, spread attempts: Simulated Alpha high (1 equal)\n'
    '\n'
    'kind\tsimulated many files\thelper many-files-reader\n'
    'evaluations\tAA-Briefcase v1.1 (Elo)\tunit of the score: Elo points\n'
    'settings\tlevel 0.5\tz 0.6745\tspread tasks\taround best\n'
    'best_row\tSimulated Alpha high\tscore 1800.0\tspread 5.1021\thalf_width 3.4413\tequal_from 1796.5587\tcost_per_task $30.000\n'
    'equal_rows\t1\tSimulated Alpha high 1800.0 $30.000\n'
    'cheapest_equal_row\tSimulated Alpha high\tscore 1800.0\tcost_per_task $30.000\n'
    'at_the_edge\tnone\n'
    'main_row\tSimulated Beta high\tscore 1700.0\tequal_to_best no\tcost_per_task $20.000\n'
    'cheapest_under_other_settings\taround best, spread attempts: Simulated Alpha high (1 equal)\taround difference, spread tasks: Simulated Alpha high (1 equal)\taround difference, spread attempts: Simulated Alpha high (1 equal)\n'
    '\n'
    'kind\tsimulated long work\thelper none\n'
    'evaluations\tMade-up evaluation\tunit of the score: made-up points from 0 to 100\n'
    'settings\tlevel 0.5\tz 0.6745\tspread tasks\taround best\n'
    'best_row\tSimulated Alpha high\tscore 80.0\tspread 4.0000\thalf_width 2.6980\tequal_from 77.3020\tcost_per_task $10.000\n'
    'equal_rows\t2\tSimulated Beta high 78.0 $5.000; Simulated Alpha high 80.0 $10.000\n'
    'cheapest_equal_row\tSimulated Beta high\tscore 78.0\tcost_per_task $5.000\n'
    'at_the_edge\tnone\n'
    'main_row\tSimulated Beta high\tscore 78.0\tequal_to_best yes\tcost_per_task $5.000\n'
    'cheapest_under_other_settings\taround best, spread attempts: Simulated Beta high (2 equal)\taround difference, spread tasks: Simulated Beta high (2 equal)\taround difference, spread attempts: Simulated Beta high (2 equal)\n'
    '\n'
    'lines_written\t4\tresult.tsv\n'
)
UNCHANGED_PROGRAM_TABLE = (
    'kind_of_work\tevaluations\thelper\tbest_row\tbest_score\thalf_width_of_the_range\tcount_of_equal_rows\tequal_rows_cheapest_first_with_score_and_cost_per_task_usd\tcheapest_equal_row\tits_score\tits_cost_per_task_usd\tcheapest_equal_row_among_those_with_a_cost\trows_at_the_edge\tcheapest_equal_row_not_at_the_edge\tmain_row\tmain_row_is_equal_to_best\tmain_row_cost_per_task_usd\tcheapest_equal_row_if_around_best_spread_attempts\tcheapest_equal_row_if_around_difference_spread_tasks\tcheapest_equal_row_if_around_difference_spread_attempts\n'
    'simulated writing\tFrontierCode-AA 2.0\tprogram-writer\tSimulated Alpha high\t0.600\t0.0288\t1\tSimulated Alpha high 0.600 $10.000\tSimulated Alpha high\t0.600\t10.000\tSimulated Alpha high\tnone\t\tSimulated Beta high\tno\t6.000\tSimulated Alpha high\tSimulated Alpha high\tSimulated Alpha high\n'
    'simulated reasoning\tCritPt v2 (hard subset) + HLE-Diamond\tblind-checker\tSimulated Alpha high\t1.506\t0.2003\t1\tSimulated Alpha high 1.506 $3.000\tSimulated Alpha high\t1.506\t3.000\tSimulated Alpha high\tnone\t\tSimulated Beta high\tno\t1.500\tSimulated Alpha high\tSimulated Alpha high\tSimulated Alpha high\n'
    'simulated many files\tAA-Briefcase v1.1 (Elo)\tmany-files-reader\tSimulated Alpha high\t1800.0\t3.4413\t1\tSimulated Alpha high 1800.0 $30.000\tSimulated Alpha high\t1800.0\t30.000\tSimulated Alpha high\tnone\t\tSimulated Beta high\tno\t20.000\tSimulated Alpha high\tSimulated Alpha high\tSimulated Alpha high\n'
    'simulated long work\tMade-up evaluation\tnone\tSimulated Alpha high\t80.0\t2.6980\t2\tSimulated Beta high 78.0 $5.000; Simulated Alpha high 80.0 $10.000\tSimulated Beta high\t78.0\t5.000\tSimulated Beta high\tnone\t\tSimulated Beta high\tyes\t5.000\tSimulated Beta high\tSimulated Beta high\tSimulated Beta high\n'
)


def lines_without(lines, models, column):
    """Returns the lines whose cell at the position `column` holds none of the names in `models`: the filter that the main conversation did by hand with awk on 2026-12-21 (README.md of the folder '2026-12-07 10-55 Delegation of work to agents and scripts'), written again here without the program's functions."""
    return [line for line in lines if line[column] not in models]


class LeavingModelsOut(unittest.TestCase):
    """The option --leave-out-model of the command kinds. Added by the helper `general-purpose` (Claude Opus 5.5, effort xhigh), standing in for `program-writer`, at the order of the main conversation (Claude Opus 5.5), 2026-12-21. Every table here is SIMULATED (the constants SIMULATED_*). The limits that the tests expect were calculated with plain arithmetic, apart from the program, before the tests were first run; the calculation stands in the comments. The texts UNCHANGED_PROGRAM_* come from the program as it stood before the option was added."""

    def files(self, folder, model_lines=SIMULATED_MODEL_LINES, elo_lines=SIMULATED_ELO_LINES, other_lines=SIMULATED_OTHER_LINES, kinds=SIMULATED_KINDS):
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        table, elo, other, kinds_file = folder / "models.tsv", folder / "elo.tsv", folder / "other.tsv", folder / "kinds.tsv"
        write_table(table, SIMULATED_MODEL_COLUMNS, model_lines)
        write_table(elo, SIMULATED_ELO_COLUMNS, elo_lines)
        write_table(other, OTHER_COLUMNS, other_lines)
        write_table(kinds_file, ["kind_of_work", "evaluations", "helper"], kinds)
        return table, elo, other, kinds_file

    @staticmethod
    def arguments(table, elo, other, kinds, *more):
        return ["kinds", "--table", str(table), "--elo-intervals", str(elo), "--kinds", str(kinds), "--other-evaluations", str(other), *more]

    def test_rows_without_models(self):
        rows = [{"model": "A", "effort": "x"}, {"model": "B", "effort": "x"}, {"model": "A ", "effort": "y"}, {"model": "A", "effort": "y"}, {"model": "C", "effort": "x"}, {"effort": "z"}]
        kept, counts = tool.rows_without_models(rows, ["A", "C"])
        # "A " (with a space) is another name than "A" and is kept; a row without the column model is kept.
        self.assertEqual(kept, [rows[1], rows[2], rows[5]])
        self.assertIs(kept[0], rows[1])
        self.assertEqual(list(counts.items()), [("A", 2), ("C", 1)])
        kept, counts = tool.rows_without_models(rows, ["C", "A"])
        self.assertEqual(list(counts.items()), [("C", 1), ("A", 2)])
        self.assertEqual(tool.rows_without_models(rows, ["D"]), (rows, {"D": 0}))
        # the case of the letters counts: "a" is another name than "A".
        self.assertEqual(tool.rows_without_models(rows, ["a"]), (rows, {"a": 0}))
        self.assertEqual(tool.rows_without_models(rows, []), (rows, {}))
        self.assertEqual(rows[0], {"model": "A", "effort": "x"})
        self.assertEqual(len(rows), 6)

    def test_the_checks_and_the_printed_line(self):
        self.assertIsNone(tool.check_models_to_leave_out(["A"], {"A": 2}, ("C", "max")))
        self.assertIsNone(tool.check_models_to_leave_out(["A", "B"], {"A": 2, "B": 1}, None))
        for models, counts, main_row, reason in ((["A", "B", "A"], {"A": 4, "B": 1}, None, "--leave-out-model names a model twice: A"), (["A"], {"A": 2}, ("A", "max"), "--main-model names a model that --leave-out-model leaves out: A"), (["A", "B", "E"], {"A": 2, "B": 0, "E": 0}, ("C", "max"), "the table of models has no row of the model to leave out: B; E")):
            with self.assertRaises(tool.Stopped) as stopped:
                tool.check_models_to_leave_out(models, counts, main_row)
            self.assertEqual(str(stopped.exception), reason)
        self.assertEqual(tool.line_of_rows_left_out("A", 2, None, 0), "rows_left_out\tA\ttable_of_models 2\telo_intervals not given\tother_evaluations 0")
        self.assertEqual(tool.line_of_rows_left_out("A", 5, 5, 2), "rows_left_out\tA\ttable_of_models 5\telo_intervals 5\tother_evaluations 2")
        self.assertEqual(tool.names_of_evaluations_of_rows([{"evaluation": " x "}, {"evaluation": ""}, {"evaluation": "y"}, {}]), {"x", "y"})

    def test_one_model_left_out_of_all_three_tables(self):
        with tempfile.TemporaryDirectory() as folder:
            table, elo, other, kinds = self.files(folder)
            output_file = Path(folder) / "result.tsv"
            code, output, errors = run(self.arguments(table, elo, other, kinds, "--leave-out-model", "Simulated Alpha", "--main-model", "Simulated Beta", "--main-effort", "high", "--output", str(output_file)))
            self.assertEqual((code, errors), (0, ""))
            lines = output.splitlines()
            self.assertEqual(lines[0], "rows_left_out\tSimulated Alpha\ttable_of_models 2\telo_intervals 2\tother_evaluations 3")
            self.assertEqual(lines[1], "kind\tsimulated writing\thelper program-writer")
            self.assertEqual(output.count("rows_left_out"), 1)
            self.assertNotIn("Alpha", "\n".join(lines[1:]))
            written = output_file.read_text(encoding="utf-8")
            self.assertNotIn("Alpha", written)
            self.assertEqual(len(written.splitlines()), 5)
            # FrontierCode-AA 2.0 without Alpha: best Beta high 0.500; spread sqrt(0.5 * 0.5 / 132) = 0.0435194; half width 0.6744898 * 0.0435194 = 0.0293534; equal from 0.4706466. Beta low (0.480) is equal (margin +0.00935), Gamma high (0.400) is not.
            self.assertIn("best_row\tSimulated Beta high\tscore 0.500\tspread 0.0435\thalf_width 0.0294\tequal_from 0.4706\tcost_per_task $6.000\nequal_rows\t2\tSimulated Beta low 0.480 $2.000; Simulated Beta high 0.500 $6.000\ncheapest_equal_row\tSimulated Beta low\tscore 0.480\tcost_per_task $2.000\nat_the_edge\tnone\nmain_row\tSimulated Beta high\tscore 0.500\tequal_to_best yes\tcost_per_task $6.000\n", output)
            # AA-Briefcase Elo without Alpha: best Beta high 1700.0; spread 10 / 1.9599640 = 5.1021346; half width 3.4413375; equal from 1696.5586625. Beta low (1697.0) is equal (margin +0.44134, more than the step 0.1, so not at the edge).
            self.assertIn("best_row\tSimulated Beta high\tscore 1700.0\tspread 5.1021\thalf_width 3.4413\tequal_from 1696.5587\tcost_per_task $20.000\nequal_rows\t2\tSimulated Beta low 1697.0 $8.000; Simulated Beta high 1700.0 $20.000\ncheapest_equal_row\tSimulated Beta low\tscore 1697.0\tcost_per_task $8.000\nat_the_edge\tnone\n", output)
            # made_up_points without Alpha: best Beta high 78.0, spread 4.0; half width 0.6744898 * 4 = 2.6979590; equal from 75.3020410. Gamma high (70.0) is not equal.
            self.assertIn("best_row\tSimulated Beta high\tscore 78.0\tspread 4.0000\thalf_width 2.6980\tequal_from 75.3020\tcost_per_task $5.000\nequal_rows\t1\tSimulated Beta high 78.0 $5.000\n", output)
            # CritPt + HLE-Diamond without Alpha: Beta high has the highest share on both, so it has the highest mean of standard scores.
            self.assertIn("evaluations\tCritPt v2 (hard subset) + HLE-Diamond\tunit of the score: mean of standard scores\nsettings\tlevel 0.5\tz 0.6745\tspread tasks\taround best\nbest_row\tSimulated Beta high\t", output)
            # With Alpha, the same command without the option chooses Alpha: FrontierCode best Alpha high 0.600; spread sqrt(0.6 * 0.4 / 132) = 0.0426401; equal from 0.6 - 0.0287603 = 0.5712397, so Alpha low (0.550) is not equal.
            code, output, errors = run(self.arguments(table, elo, other, kinds, "--main-model", "Simulated Beta", "--main-effort", "high"))
            self.assertEqual((code, errors), (0, ""))
            self.assertIn("best_row\tSimulated Alpha high\tscore 0.600\tspread 0.0426\thalf_width 0.0288\tequal_from 0.5712\tcost_per_task $10.000\nequal_rows\t1\tSimulated Alpha high 0.600 $10.000\n", output)
            self.assertNotIn("rows_left_out", output)

    def test_two_models_left_out(self):
        with tempfile.TemporaryDirectory() as folder:
            table, elo, other, kinds = self.files(folder)
            code, output, errors = run(self.arguments(table, elo, other, kinds, "--leave-out-model", "Simulated Gamma", "--leave-out-model", "Simulated Alpha", "--main-model", "Simulated Beta", "--main-effort", "low"))
            self.assertEqual((code, errors), (0, ""))
            lines = output.splitlines()
            # one line per model, in the order of the call; Gamma has 1 line in the table of other evaluations, Alpha 3.
            self.assertEqual(lines[:2], ["rows_left_out\tSimulated Gamma\ttable_of_models 2\telo_intervals 2\tother_evaluations 1", "rows_left_out\tSimulated Alpha\ttable_of_models 2\telo_intervals 2\tother_evaluations 3"])
            self.assertEqual(output.count("rows_left_out"), 2)
            self.assertNotIn("Gamma", "\n".join(lines[2:]))
            self.assertNotIn("Alpha", "\n".join(lines[2:]))
            self.assertEqual(output.count("kind\t"), 4)
            self.assertIn("equal_rows\t2\tSimulated Beta low 0.480 $2.000; Simulated Beta high 0.500 $6.000\n", output)
            self.assertIn("equal_rows\t1\tSimulated Beta high 78.0 $5.000\n", output)

    def test_the_counts_when_a_table_is_not_given_or_lacks_the_model(self):
        with tempfile.TemporaryDirectory() as folder:
            # the kinds file names FrontierCode alone, which needs neither the table of Elo intervals nor the table of other evaluations.
            table, elo, other, kinds = self.files(folder, elo_lines=lines_without(SIMULATED_ELO_LINES, ["Simulated Gamma"], 0), kinds=[["simulated writing", "frontiercode_2_0", "program-writer"]])
            code, output, errors = run(["kinds", "--table", str(table), "--kinds", str(kinds), "--leave-out-model", "Simulated Alpha"])
            self.assertEqual((code, errors), (0, ""))
            self.assertEqual(output.splitlines()[0], "rows_left_out\tSimulated Alpha\ttable_of_models 2\telo_intervals not given\tother_evaluations not given")
            code, output, errors = run(["kinds", "--table", str(table), "--kinds", str(kinds), "--other-evaluations", str(other), "--leave-out-model", "Simulated Alpha"])
            self.assertEqual((code, errors), (0, ""))
            self.assertEqual(output.splitlines()[0], "rows_left_out\tSimulated Alpha\ttable_of_models 2\telo_intervals not given\tother_evaluations 3")
            # the Elo table holds no line of Gamma: 0 rows are left out of it.
            code, output, errors = run(["kinds", "--table", str(table), "--kinds", str(kinds), "--elo-intervals", str(elo), "--other-evaluations", str(other), "--leave-out-model", "Simulated Gamma"])
            self.assertEqual((code, errors), (0, ""))
            self.assertEqual(output.splitlines()[0], "rows_left_out\tSimulated Gamma\ttable_of_models 2\telo_intervals 0\tother_evaluations 1")

    def test_the_result_equals_that_of_tables_filtered_by_hand(self):
        for models in (["Simulated Alpha"], ["Simulated Gamma", "Simulated Alpha"], ["Simulated Beta"]):
            main_model = next(name for name in ("Simulated Beta", "Simulated Gamma") if name not in models)
            for settings in ([], ["--spread", "attempts", "--around", "difference", "--level", "0.8"]):
                with self.subTest(models=models, settings=settings), tempfile.TemporaryDirectory() as folder:
                    full = self.files(Path(folder) / "full")
                    by_hand = self.files(Path(folder) / "by hand", lines_without(SIMULATED_MODEL_LINES, models, 0), lines_without(SIMULATED_ELO_LINES, models, 0), lines_without(SIMULATED_OTHER_LINES, models, 3))
                    output_full, output_by_hand = Path(folder) / "full" / "result.tsv", Path(folder) / "by hand" / "result.tsv"
                    left_out = [part for model in models for part in ("--leave-out-model", model)]
                    main = ["--main-model", main_model, "--main-effort", "high"]
                    code, output, errors = run(self.arguments(*full, *left_out, *main, *settings, "--output", str(output_full)))
                    code_by_hand, printed_by_hand, errors_by_hand = run(self.arguments(*by_hand, *main, *settings, "--output", str(output_by_hand)))
                    self.assertEqual((code, errors, code_by_hand, errors_by_hand), (0, "", 0, ""))
                    self.assertEqual(output_full.read_bytes(), output_by_hand.read_bytes())
                    lines = output.splitlines(keepends=True)
                    self.assertEqual([line.split("\t")[:2] for line in lines[:len(models)]], [["rows_left_out", model] for model in models])
                    self.assertEqual("".join(lines[len(models):]), printed_by_hand)

    def test_rows_of_a_model_left_out_are_not_read(self):
        # A line of Alpha that the program cannot use stops the program without the option; with the option it is dropped before it is read, as from a table filtered by hand.
        broken_elo = [list(line) for line in SIMULATED_ELO_LINES]
        broken_elo[1][3] = "0"
        broken_other = [list(line) for line in SIMULATED_OTHER_LINES]
        broken_other[4][6] = ""
        for elo_lines, other_lines, reason in ((broken_elo, SIMULATED_OTHER_LINES, "stopped\tthe table of Elo intervals has a distance that is not positive for Simulated Alpha low\n"), (SIMULATED_ELO_LINES, broken_other, "stopped\tthe spread of Simulated Alpha low on the evaluation only_alpha_points is empty\n")):
            with self.subTest(reason=reason), tempfile.TemporaryDirectory() as folder:
                table, elo, other, kinds = self.files(folder, elo_lines=elo_lines, other_lines=other_lines)
                self.assertEqual(run(self.arguments(table, elo, other, kinds)), (2, "", reason))
                code, output, errors = run(self.arguments(table, elo, other, kinds, "--leave-out-model", "Simulated Alpha"))
                self.assertEqual((code, errors), (0, ""))
                by_hand = self.files(Path(folder) / "by hand", lines_without(SIMULATED_MODEL_LINES, ["Simulated Alpha"], 0), lines_without(elo_lines, ["Simulated Alpha"], 0), lines_without(other_lines, ["Simulated Alpha"], 3))
                self.assertEqual(output.split("\n", 1)[1], run(self.arguments(*by_hand))[1])

    def test_refusals(self):
        with tempfile.TemporaryDirectory() as folder:
            table, elo, other, kinds = self.files(folder)
            output_file = Path(folder) / "result.tsv"
            unknown = "stopped\tthe table of models has no row of the model to leave out: "
            for more, error in (
                (["--leave-out-model", "Simulated Delta"], unknown + "Simulated Delta\n"),
                (["--leave-out-model", "simulated alpha"], unknown + "simulated alpha\n"),
                (["--leave-out-model", "Simulated Alpha "], unknown + "Simulated Alpha \n"),
                (["--leave-out-model", "Simulated Alpha", "--leave-out-model", "Simulated Delta", "--leave-out-model", "Simulated Epsilon"], unknown + "Simulated Delta; Simulated Epsilon\n"),
                (["--leave-out-model", "Simulated Beta", "--main-model", "Simulated Beta", "--main-effort", "high"], "stopped\t--main-model names a model that --leave-out-model leaves out: Simulated Beta\n"),
                (["--leave-out-model", "Simulated Alpha", "--leave-out-model", "Simulated Beta", "--main-model", "Simulated Alpha", "--main-effort", "low"], "stopped\t--main-model names a model that --leave-out-model leaves out: Simulated Alpha\n"),
                (["--leave-out-model", "Simulated Alpha", "--leave-out-model", "Simulated Alpha"], "stopped\t--leave-out-model names a model twice: Simulated Alpha\n"),
                (["--leave-out-model", "Simulated Alpha", "--leave-out-model", "Simulated Beta", "--leave-out-model", "Simulated Gamma"], "stopped\tno row of the table of models is kept once the models are left out\n"),
            ):
                with self.subTest(more=more):
                    self.assertEqual(run(self.arguments(table, elo, other, kinds, *more, "--output", str(output_file))), (2, "", error))
                    self.assertFalse(output_file.exists())
            # a kind that names an evaluation of the table of other evaluations whose rows are all rows of the models left out; the name stands with spaces around it, which names_of_text strips, and so does this check.
            write_table(kinds, ["kind_of_work", "evaluations", "helper"], SIMULATED_KINDS + [["simulated alpha work", " only_alpha_points ", "none"]])
            self.assertEqual(run(self.arguments(table, elo, other, kinds, "--leave-out-model", "Simulated Alpha", "--output", str(output_file))), (2, "", "stopped\tevery row of the evaluation only_alpha_points of the table of other evaluations is a row of a model left out, and the kinds file names that evaluation\n"))
            self.assertFalse(output_file.exists())
            code, output, errors = run(self.arguments(table, elo, other, kinds, "--leave-out-model", "Simulated Gamma"))
            self.assertEqual((code, errors), (0, ""))
            self.assertIn("equal_rows\t1\tSimulated Alpha high 60.0 $1.000\n", output)
            # an output file that exists: nothing is printed, also not the line rows_left_out, and the file keeps its bytes.
            write_table(kinds, ["kind_of_work", "evaluations", "helper"], SIMULATED_KINDS)
            output_file.write_bytes(b"an earlier file\n")
            code, output, errors = run(self.arguments(table, elo, other, kinds, "--leave-out-model", "Simulated Alpha", "--output", str(output_file)))
            self.assertEqual((code, output), (2, ""))
            self.assertIn("does not overwrite", errors)
            self.assertEqual(output_file.read_bytes(), b"an earlier file\n")

    def test_without_the_option_the_output_is_that_of_the_unchanged_program(self):
        with tempfile.TemporaryDirectory() as folder:
            table, elo, other, kinds = self.files(folder)
            output_file = Path(folder) / "result.tsv"
            code, output, errors = run(self.arguments(table, elo, other, kinds, "--main-model", "Simulated Beta", "--main-effort", "high", "--output", str(output_file)))
            self.assertEqual((code, errors), (0, ""))
            self.assertEqual(output, UNCHANGED_PROGRAM_PRINTED)
            self.assertEqual(output_file.read_bytes(), UNCHANGED_PROGRAM_TABLE.encode("utf-8"))

    def test_the_option_belongs_to_the_command_kinds_only(self):
        with tempfile.TemporaryDirectory() as folder:
            table, _elo, _other, _kinds = self.files(folder)
            for arguments in (["evaluations", "frontiercode_2_0", "--table", str(table), "--leave-out-model", "Simulated Alpha"], ["names", "--leave-out-model", "Simulated Alpha"]):
                with self.subTest(arguments=arguments[0]), self.assertRaises(SystemExit) as stopped:
                    run(arguments)
                self.assertEqual(stopped.exception.code, 2)


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]])
