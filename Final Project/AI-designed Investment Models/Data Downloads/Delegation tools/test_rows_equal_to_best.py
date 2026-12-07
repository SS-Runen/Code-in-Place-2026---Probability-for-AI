"""Tests of rows_equal_to_best.py.

Written by the AI (Claude Fable 5.2) on 2026-12-07.

Run, from any folder:

    python -I -B test_rows_equal_to_best.py

Three kinds of numbers are used and kept apart:
- made-up numbers (the classes SmallFunctions, OrderOfTheTwoSteps, Combining, and the made-up tables of the class CommandLine);
- a copy of 14 columns of the table `Claude models on the Artificial Analysis pages fetched 2026-12-07.tsv` and of the Elo intervals of the AA-Briefcase page of that day (TABLE_VALUES, ELO_INTERVALS), used in the class TheTableOf20261207; the limits the tests expect there were calculated by hand, and the calculation stands in the comments. The limits of the single evaluations were calculated before the program was first run; the combined score of CritPt and HLE-Diamond was calculated by hand after the first run, without using the program's numbers, and agrees with it to the decimals the test checks;
- four numbers of one paper on text search, as the delegation guide of 2026-12-07 gives them (the class Methods).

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


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]])
