"""Tests of check_helper_files.py. Every table of models, kinds file and helper file used here is a small made-up one that the test writes itself into a temporary folder; the model names "Claude Alpha 1.5" and "Claude Beta 2.0" are made up.

Written by the AI (Claude Fable 5.2) on 2026-12-07. The class OtherEvaluations and the made-up evaluation "made_up_points" were added by the helper agent `program-writer` (Claude Fable 5.2 at effort high) on 2026-12-07 from a brief of the main conversation. In the same change one test that stood before was changed, test_the_chosen_row_is_the_one_that_the_table_of_rows_equal_to_best_names: the table of `rows_equal_to_best.py` got a new twelfth column, so the cheapest equal row not at the edge, which that test reads by its position, moved from column 13 to column 14.

Run, from any folder:

    python -I -B test_check_helper_files.py

The tests load `rows_equal_to_best.py` from this folder and `delegation_hooks.py` from the folder `.claude/hooks` at the top of the repository (four folders above this one). They write only inside temporary folders that Python creates and removes again.

The made-up table and what the rule chooses in it, calculated by hand before the first run of these tests (z for the level 0.50 is 0.674490):

    gdp_pdf (100 tasks, 5 attempts per task). Best: Alpha 1.5 high with 0.300. Spread by tasks: sqrt(0.3 * 0.7 / 100) = 0.045826; times z = 0.030909; equal from 0.269091. Beta 2.0 low (0.280, 3.0 dollars) is equal. Alpha 1.5 max (0.270, 1.0 dollar) is equal and lies 0.000909 above the limit, which is less than the rounding step 0.001 of its score, so it is at the edge. The cheapest equal row is Alpha 1.5 max; it is at the edge, so the chosen row is the cheapest equal row not at the edge: Beta 2.0 low (3.0 dollars against 5.0 for Alpha 1.5 high).
    The same with the spread by attempts: sqrt(0.3 * 0.7 / 500) = 0.020494; times z = 0.013823; equal from 0.286177. No other row is equal, so the chosen row is Alpha 1.5 high.
    The same with the level 0.99 (z = 2.575829): 0.045826 * 2.575829 = 0.118040; equal from 0.181960. Alpha 1.5 max is equal and 0.088 above the limit, so not at the edge; it is the cheapest, so it is chosen.
    The same with the range around the difference: for Alpha 1.5 max the spread is sqrt(0.0021 + 0.27 * 0.73 / 100) = sqrt(0.004071) = 0.063804; times z = 0.043035; its distance 0.030 is 0.013 inside, so it is equal and not at the edge; it is the cheapest, so it is chosen.
    terminal_bench_4_1 (66 tasks, 3 attempts per task). Best: Alpha 1.5 max with 0.700. Spread by tasks: sqrt(0.7 * 0.3 / 66) = 0.056408; times z = 0.038046; equal from 0.661954. No other row is equal (the next score is 0.600), so the chosen row is Alpha 1.5 max, also with the spread by attempts.
    made_up_points (a made-up evaluation from a table of other evaluations; it lists three of the four rows and states the spread 3.0 for each). Best: Alpha 1.5 max with 90.0. Spread 3.0; times z = 2.023469; equal from 87.976531. Beta 2.0 low (88.5, 2.0 dollars) is equal and lies 0.523469 above the limit, which is more than the rounding step 0.1 of its score, so it is not at the edge; it is cheaper than Alpha 1.5 max (8.0 dollars), so it is chosen, with either value of --spread. Beta 2.0 medium (76.0, 0.1 dollars) is not equal. When Beta 2.0 low has no cost, two rows are equal and one of them has no cost, so step 2 is not decided.
    The same with the level 0.999999 (z = 4.891638): 3.0 * 4.891638 = 14.674915; equal from 75.325085. Beta 2.0 medium (76.0) is equal, 0.674915 above the limit and so not at the edge, and it is the cheapest, so it is chosen.
    The numbers of made_up_points were calculated by hand before the first run of the tests that use them; z for the level 0.999999 was written from memory then and compared afterwards with what Python's statistics.NormalDist gives (4.891638).

One thing that the first run of the tests of made_up_points showed: one test expected the reason "the spread of Alpha 1.5 max ... is empty" for a table whose first line had been given an empty spread. The first line of the made-up table is Beta 2.0 medium, so the expectation named the wrong row; the program's reason was right, and the expectation was corrected.

Two things that the first run of these tests showed, both corrected after it:

    For terminal_bench_4_1 at the level 0.99 the test first expected Alpha 1.5 max. That expectation had been written without a calculation and was wrong. Calculated by hand after the run: 0.056408 * 2.575829 = 0.145297; equal from 0.554703; Beta 2.0 low (0.600, 4.0 dollars) is equal, 0.045 above the limit, and cheaper than Alpha 1.5 max (9.0 dollars), so Beta 2.0 low is chosen, as the program had printed. For the range around the difference at the level 0.50 the allowed distance of Beta 2.0 low is 0.674490 * sqrt(0.7 * 0.3 / 66 + 0.6 * 0.4 / 66) = 0.674490 * 0.082572 = 0.055694, less than its distance 0.100, so Alpha 1.5 max stays the only equal row there.
    The program accepted the model name "Claude Fable 5.2" followed by a line break, because `$` in a Python pattern also matches before a line break at the end. The program now compares the whole name.
"""
import contextlib
import importlib.util
import io
import sys
import tempfile
import types
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOOKS_PROGRAM = Path(__file__).resolve().parents[4] / ".claude" / "hooks" / "delegation_hooks.py"


def module_of(path, name):
    specification = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


check = module_of(HERE / "check_helper_files.py", "check_helper_files")
tool = module_of(HERE / "rows_equal_to_best.py", "rows_equal_to_best")

COLUMNS = ("model", "effort", "gdp_pdf", "cost_per_task_gdp_pdf_usd", "terminal_bench_4_1", "cost_per_task_terminal_bench_4_1_usd")
MADE_UP_ROWS = (
    ("Claude Alpha 1.5", "high", "0.300", "5.0", "0.500", "2.0"),
    ("Claude Alpha 1.5", "max", "0.270", "1.0", "0.700", "9.0"),
    ("Claude Beta 2.0", "low", "0.280", "3.0", "0.600", "4.0"),
    ("Claude Beta 2.0", "medium", "0.100", "0.5", "0.100", "0.1"),
)
KINDS = (("Made-up kind one", "gdp_pdf", "made-up-reader"), ("Made-up kind two", "terminal_bench_4_1", "made-up-operator"), ("Made-up kind three", "gdp_pdf", "none"))
READER = "---\nname: made-up-reader\ndescription: reads\nmodel: claude-beta-2-0\neffort: low\n---\nBody\n"
OPERATOR = "---\nname: made-up-operator\ndescription: operates\nmodel: claude-alpha-1-5\neffort: max\n---\nBody\n"
OTHER = "---\nname: made-up-other\ndescription: no kind of work names this helper\nmodel: inherit\n---\nBody\n"
JUDGE = "---\nname: made-up-judge\ndescription: judges\nmodel: claude-beta-2-0\neffort: low\n---\nBody\n"
OTHER_COLUMNS = ("evaluation", "label", "unit_of_the_score", "model", "effort", "score", "spread_of_score", "cost_per_task_usd")
OTHER_LINES = (
    ("made_up_points", "Made-up evaluation", "made-up points", "Claude Beta 2.0", "medium", "76.0", "3.0", "0.1"),
    ("made_up_points", "Made-up evaluation", "made-up points", "Claude Beta 2.0", "low", "88.5", "3.0", "2.0"),
    ("made_up_points", "Made-up evaluation", "made-up points", "Claude Alpha 1.5", "max", "90.0", "3.0", "8.0"),
)
LINES_WITHOUT_ONE_COST = (OTHER_LINES[0], OTHER_LINES[1][:7] + ("",), OTHER_LINES[2])


def rows_as_dictionaries(rows=MADE_UP_ROWS):
    return [dict(zip(COLUMNS, row)) for row in rows]


def write_table(path, rows=MADE_UP_ROWS, columns=COLUMNS):
    Path(path).write_text("\t".join(columns) + "\n" + "".join("\t".join(row) + "\n" for row in rows), encoding="utf-8")


def write_kinds(path, kinds=KINDS, columns=("kind_of_work", "evaluations", "helper")):
    Path(path).write_text("\t".join(columns) + "\n" + "".join("\t".join(kind) + "\n" for kind in kinds), encoding="utf-8")


def made_up_folder(folder):
    """Writes the made-up table, kinds file and three helper files into the folder and returns the arguments of a run."""
    folder = Path(folder)
    agents = folder / "agents"
    agents.mkdir()
    write_table(folder / "models.tsv")
    write_kinds(folder / "kinds.tsv")
    (agents / "reader.md").write_text(READER, encoding="utf-8")
    (agents / "operator.md").write_text(OPERATOR, encoding="utf-8")
    (agents / "other.md").write_text(OTHER, encoding="utf-8")
    return ["--table", str(folder / "models.tsv"), "--kinds", str(folder / "kinds.tsv"), "--agents-folder", str(agents), "--hooks-program", str(HOOKS_PROGRAM)]


def run(arguments):
    output, errors = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
        code = check.main(arguments)
    return code, output.getvalue(), errors.getvalue()


def files_of(folder):
    return sorted((str(path), path.read_bytes()) for path in Path(folder).rglob("*") if path.is_file())


class ModelIdentifier(unittest.TestCase):
    def test_identifier_of_a_name(self):
        self.assertEqual(check.model_identifier_of_name("Claude Fable 5.2"), "claude-fable-5-2")
        self.assertEqual(check.model_identifier_of_name("Claude Opus 5"), "claude-opus-5")
        self.assertEqual(check.model_identifier_of_name("Claude Sonnet 4.5.1"), "claude-sonnet-4-5-1")

    def test_names_of_another_form_stop(self):
        for name in ("Fable 5.2", "Claude 4.5 Haiku", "Claude Fable 5.2 (preview)", "claude fable 5.2", "Claude Fable", "Claude Fable 5.", "Claude  Fable 5.2", "", "Claude Fable 5.2\n"):
            with self.assertRaises(check.Stopped, msg=repr(name)):
                check.model_identifier_of_name(name)


class ChosenRow(unittest.TestCase):
    def test_the_rows_calculated_by_hand(self):
        rows = rows_as_dictionaries()
        self.assertEqual(check.chosen_row_of_kind(tool, rows, "gdp_pdf", 0.5, "tasks", "best", {}), ("Claude Beta 2.0", "low"))
        self.assertEqual(check.chosen_row_of_kind(tool, rows, "gdp_pdf", 0.5, "attempts", "best", {}), ("Claude Alpha 1.5", "high"))
        self.assertEqual(check.chosen_row_of_kind(tool, rows, "gdp_pdf", 0.99, "tasks", "best", {}), ("Claude Alpha 1.5", "max"))
        self.assertEqual(check.chosen_row_of_kind(tool, rows, "gdp_pdf", 0.5, "tasks", "difference", {}), ("Claude Alpha 1.5", "max"))
        self.assertEqual(check.chosen_row_of_kind(tool, rows, "terminal_bench_4_1", 0.5, "tasks", "best", {}), ("Claude Alpha 1.5", "max"))
        self.assertEqual(check.chosen_row_of_kind(tool, rows, "terminal_bench_4_1", 0.5, "attempts", "best", {}), ("Claude Alpha 1.5", "max"))

    def test_the_chosen_row_is_the_one_that_the_table_of_rows_equal_to_best_names(self):
        # column 14 of the table that rows_equal_to_best.py writes is the cheapest equal row not at the edge (empty when the cheapest equal row is not at the edge), column 9 the cheapest equal row. Until the column cheapest_equal_row_among_those_with_a_cost was put in as column 12, it was column 13.
        rows = rows_as_dictionaries()
        for evaluations in ("gdp_pdf", "terminal_bench_4_1", "gdp_pdf + terminal_bench_4_1"):
            for around, spread in tool.ALL_SETTINGS:
                for level in (0.5, 0.9):
                    _printed, table = tool.blocks_of_kinds([("a kind", evaluations, "none")], rows, level, spread, around, None, {})
                    self.assertEqual(tool.label_of_row(check.chosen_row_of_kind(tool, rows, evaluations, level, spread, around, {})), table[0][13] or table[0][8], (evaluations, around, spread, level))

    def test_a_result_without_a_cheapest_row_stops(self):
        made_up_tool = types.SimpleNamespace(names_of_text=lambda text: ["x"], entries_of_evaluation=lambda rows, name, spread, intervals: [], combined_entries=lambda entries: [], result_of_entries=lambda entries, level, around: {"cheapest": None, "cheapest_not_at_the_edge": None})
        with self.assertRaises(check.Stopped) as stopped:
            check.chosen_row_of_kind(made_up_tool, [], "x", 0.5, "tasks", "best", {})
        self.assertIn("step 2 of the rule is not decided", str(stopped.exception))
        made_up_tool.result_of_entries = lambda entries, level, around: {"cheapest": {"row": ("Claude Alpha 1.5", "max")}, "cheapest_not_at_the_edge": {"row": ("Claude Beta 2.0", "low")}}
        self.assertEqual(check.chosen_row_of_kind(made_up_tool, [], "x", 0.5, "tasks", "best", {}), ("Claude Beta 2.0", "low"))
        made_up_tool.result_of_entries = lambda entries, level, around: {"cheapest": {"row": ("Claude Alpha 1.5", "max")}, "cheapest_not_at_the_edge": None}
        self.assertEqual(check.chosen_row_of_kind(made_up_tool, [], "x", 0.5, "tasks", "best", {}), ("Claude Alpha 1.5", "max"))


class Comparison(unittest.TestCase):
    def test_lines_of_comparison(self):
        expected = [("a", "kind a", "Alpha 1.5 max", "claude-alpha-1-5", "max"), ("b", "kind b", "Beta 2.0 low", "claude-beta-2-0", "low"), ("c", "kind c", "Beta 2.0 low", "claude-beta-2-0", "low"), ("d", "kind d", "Beta 2.0 low", "claude-beta-2-0", "low"), ("e", "kind e", "Beta 2.0 low", "claude-beta-2-0", "low"), ("f", "kind f", "Beta 2.0 low", "claude-beta-2-0", "low"), ("g", "kind g", "Alpha 1.5 max", "claude-alpha-1-5", "max")]
        definitions = {
            "a": {"model": "claude-alpha-1-5", "effort": "max", "file": "a.md", "ambiguous": False},
            "b": {"model": "beta", "effort": "low", "file": "b.md", "ambiguous": False},
            "c": {"model": "claude-beta-2-0", "effort": "high", "file": "c.md", "ambiguous": False},
            "d": {"model": "claude-beta-2-0", "effort": "low", "file": "d.md and d2.md", "ambiguous": True},
            "f": {"model": "", "effort": "", "file": "f.md", "ambiguous": False},
            "g": {"model": "claude-alpha-1-5", "effort": "max", "file": "g.md", "ambiguous": False},
            "z": {"model": "inherit", "effort": "", "file": "z.md", "ambiguous": False},
            "y": {"model": "claude-alpha-1-5", "effort": "max", "file": "y.md", "ambiguous": False},
        }
        lines, compared, agreeing = check.lines_of_comparison(expected, definitions)
        self.assertEqual((compared, agreeing), (7, 2))
        self.assertEqual(lines, [
            "helper\ta\tkind: kind a\tchosen_row Alpha 1.5 max\texpected model claude-alpha-1-5, effort max\tfile has model claude-alpha-1-5, effort max\tagrees yes\ta.md",
            "helper\tb\tkind: kind b\tchosen_row Beta 2.0 low\texpected model claude-beta-2-0, effort low\tfile has model beta, effort low\tagrees no\tb.md",
            "helper\tc\tkind: kind c\tchosen_row Beta 2.0 low\texpected model claude-beta-2-0, effort low\tfile has model claude-beta-2-0, effort high\tagrees no\tc.md",
            "helper\td\tkind: kind d\tchosen_row Beta 2.0 low\texpected model claude-beta-2-0, effort low\ttwo definition files declare this name\tagrees no\td.md and d2.md",
            "helper\te\tkind: kind e\tchosen_row Beta 2.0 low\texpected model claude-beta-2-0, effort low\tno definition file\tagrees no\t",
            "helper\tf\tkind: kind f\tchosen_row Beta 2.0 low\texpected model claude-beta-2-0, effort low\tfile has model (none), effort (none)\tagrees no\tf.md",
            "helper\tg\tkind: kind g\tchosen_row Alpha 1.5 max\texpected model claude-alpha-1-5, effort max\tfile has model claude-alpha-1-5, effort max\tagrees yes\tg.md",
            "helper_file_without_kind\ty\ty.md",
            "helper_file_without_kind\tz\tz.md",
            "helpers_compared\t7\tagreeing\t2",
        ])
        self.assertEqual(check.lines_of_comparison([], {}), (["helpers_compared\t0\tagreeing\t0"], 0, 0))


class CommandLine(unittest.TestCase):
    def test_helper_files_that_agree(self):
        with tempfile.TemporaryDirectory() as folder:
            arguments = made_up_folder(folder)
            before = files_of(folder)
            code, output, errors = run(arguments)
            self.assertEqual((code, errors), (0, ""))
            agents = Path(folder) / "agents"
            self.assertEqual(output.split("\n"), [
                "settings\tlevel 0.5\tspread tasks\taround best",
                f"helper\tmade-up-reader\tkind: Made-up kind one\tchosen_row Beta 2.0 low\texpected model claude-beta-2-0, effort low\tfile has model claude-beta-2-0, effort low\tagrees yes\t{agents / 'reader.md'}",
                f"helper\tmade-up-operator\tkind: Made-up kind two\tchosen_row Alpha 1.5 max\texpected model claude-alpha-1-5, effort max\tfile has model claude-alpha-1-5, effort max\tagrees yes\t{agents / 'operator.md'}",
                f"helper_file_without_kind\tmade-up-other\t{agents / 'other.md'}",
                "helpers_compared\t2\tagreeing\t2",
                "",
            ])
            # the program reads and prints; it writes no file and changes none.
            self.assertEqual(files_of(folder), before)

    def test_the_settings_are_passed_on(self):
        with tempfile.TemporaryDirectory() as folder:
            arguments = made_up_folder(folder)
            alpha_max, alpha_high, beta_low = "chosen_row Alpha 1.5 max\texpected model claude-alpha-1-5, effort max", "chosen_row Alpha 1.5 high\texpected model claude-alpha-1-5, effort high", "chosen_row Beta 2.0 low\texpected model claude-beta-2-0, effort low"
            for more, settings, chosen_for_kind_one, chosen_for_kind_two, agreeing in ((["--spread", "attempts"], "settings\tlevel 0.5\tspread attempts\taround best", alpha_high, alpha_max, 1), (["--level", "0.99"], "settings\tlevel 0.99\tspread tasks\taround best", alpha_max, beta_low, 0), (["--around", "difference"], "settings\tlevel 0.5\tspread tasks\taround difference", alpha_max, alpha_max, 1)):
                code, output, errors = run(arguments + more)
                self.assertEqual((code, errors), (1, ""), more)
                lines = output.split("\n")
                self.assertEqual(lines[0], settings)
                self.assertIn(f"helper\tmade-up-reader\tkind: Made-up kind one\t{chosen_for_kind_one}\tfile has model claude-beta-2-0, effort low\tagrees no\t", lines[1], more)
                self.assertIn(f"helper\tmade-up-operator\tkind: Made-up kind two\t{chosen_for_kind_two}\tfile has model claude-alpha-1-5, effort max\tagrees {'yes' if chosen_for_kind_two == alpha_max else 'no'}\t", lines[2], more)
                self.assertEqual(lines[4], f"helpers_compared\t2\tagreeing\t{agreeing}", more)

    def test_helper_files_that_differ_end_with_1(self):
        with tempfile.TemporaryDirectory() as folder:
            arguments = made_up_folder(folder)
            agents = Path(folder) / "agents"
            (agents / "reader.md").write_text(READER.replace("effort: low", "effort: medium"), encoding="utf-8")
            code, output, errors = run(arguments)
            self.assertEqual((code, errors), (1, ""))
            self.assertIn("file has model claude-beta-2-0, effort medium\tagrees no\t", output)
            self.assertIn("helpers_compared\t2\tagreeing\t1\n", output)
            (agents / "reader.md").write_text(READER.replace("model: claude-beta-2-0", "model: claude-beta-2-1"), encoding="utf-8")
            code, output, _errors = run(arguments)
            self.assertEqual(code, 1)
            self.assertIn("file has model claude-beta-2-1, effort low\tagrees no\t", output)
            (agents / "reader.md").unlink()
            code, output, _errors = run(arguments)
            self.assertEqual(code, 1)
            self.assertIn("helper\tmade-up-reader\tkind: Made-up kind one\tchosen_row Beta 2.0 low\texpected model claude-beta-2-0, effort low\tno definition file\tagrees no\t\n", output)
            (agents / "reader.md").write_text(READER, encoding="utf-8")
            (agents / "reader again.md").write_text(READER, encoding="utf-8")
            code, output, _errors = run(arguments)
            self.assertEqual(code, 1)
            self.assertIn("two definition files declare this name\tagrees no\t", output)
            (agents / "reader again.md").unlink()
            self.assertEqual(run(arguments)[0], 0)

    def test_inputs_that_cannot_be_used_stop_with_2(self):
        with tempfile.TemporaryDirectory() as folder:
            arguments = made_up_folder(folder)
            folder = Path(folder)

            def changed(name, value):
                position = arguments.index(name) + 1
                return arguments[:position] + [value] + arguments[position + 1:]

            for bad, words in ((changed("--table", str(folder / "no such table.tsv")), "the table of models is no file"), (changed("--kinds", str(folder / "no such kinds.tsv")), "the kinds file is no file"), (changed("--agents-folder", str(folder / "no such folder")), "the folder of the helper files is no folder"), (changed("--agents-folder", str(folder / "models.tsv")), "the folder of the helper files is no folder"), (changed("--hooks-program", str(folder / "no such program.py")), "the program is no file"), (arguments + ["--elo-intervals", str(folder / "no such intervals.tsv")], "the table of Elo intervals is no file")):
                code, output, errors = run(bad)
                self.assertEqual((code, output), (2, ""), words)
                self.assertIn("stopped\t", errors)
                self.assertIn(words, errors)
            for kinds, columns, words in (((("kind", "no_such_evaluation", "made-up-reader"),), ("kind_of_work", "evaluations", "helper"), "unknown evaluation: no_such_evaluation"), ((), ("kind_of_work", "evaluations", "helper"), "the kinds file has no rows"), (KINDS, ("kind_of_work", "evaluations", "another column"), "the kinds file lacks the columns: helper"), ((("kind one", "gdp_pdf", "made-up-reader"), ("kind two", "terminal_bench_4_1", "made-up-reader")), ("kind_of_work", "evaluations", "helper"), "the kinds file names the helper made-up-reader for two kinds of work")):
                write_kinds(folder / "kinds.tsv", kinds, columns)
                code, output, errors = run(arguments)
                self.assertEqual((code, output), (2, ""), words)
                self.assertIn(words, errors)
            write_kinds(folder / "kinds.tsv")
            write_table(folder / "models.tsv", tuple(("Beta 2.0",) + row[1:] if row[0] == "Claude Beta 2.0" else row for row in MADE_UP_ROWS))
            code, output, errors = run(arguments)
            self.assertEqual((code, output), (2, ""))
            self.assertIn("the model name has another form", errors)
            write_table(folder / "models.tsv", columns=("model", "effort", "gdp_pdf", "cost_per_task_gdp_pdf_usd", "terminal_bench_4_1", "another column"))
            self.assertEqual(run(arguments)[0], 2)
            write_table(folder / "models.tsv")
            self.assertEqual(run(arguments)[0], 0)

    def test_a_kind_without_a_helper_is_not_compared(self):
        with tempfile.TemporaryDirectory() as folder:
            arguments = made_up_folder(folder)
            write_kinds(Path(folder) / "kinds.tsv", (("kind one", "gdp_pdf", "none"), ("kind two", "no_such_evaluation", " "), ("kind three", "gdp_pdf", " made-up-reader ")))
            code, output, errors = run(arguments)
            self.assertEqual((code, errors), (0, ""))
            self.assertIn("helpers_compared\t1\tagreeing\t1\n", output)
            self.assertIn("helper_file_without_kind\tmade-up-operator\t", output)
            self.assertIn("helper_file_without_kind\tmade-up-other\t", output)


class OtherEvaluations(unittest.TestCase):
    """A kind of work that is judged by an evaluation from a table beside the table of models (the argument --other-evaluations). Added by the helper agent `program-writer` on 2026-12-07. The evaluation "made_up_points" and its numbers are made up; the calculation by hand stands in the docstring at the head of this file."""

    def folder_with_the_other_table(self, folder, lines=OTHER_LINES, kinds=KINDS + (("Made-up kind four", "made_up_points", "made-up-judge"),), judge=JUDGE):
        arguments = made_up_folder(folder)
        folder = Path(folder)
        write_table(folder / "other.tsv", lines, OTHER_COLUMNS)
        write_kinds(folder / "kinds.tsv", kinds)
        (folder / "agents" / "judge.md").write_text(judge, encoding="utf-8")
        return arguments + ["--other-evaluations", str(folder / "other.tsv")]

    def test_the_chosen_row(self):
        rows = rows_as_dictionaries()
        others = tool.other_evaluations_of_rows([dict(zip(OTHER_COLUMNS, line)) for line in OTHER_LINES])
        for spread in ("tasks", "attempts"):
            self.assertEqual(check.chosen_row_of_kind(tool, rows, "made_up_points", 0.5, spread, "best", {}, others), ("Claude Beta 2.0", "low"))
        # at the level 0.999999 the range holds Beta 2.0 medium too, and it is the cheapest.
        self.assertEqual(check.chosen_row_of_kind(tool, rows, "made_up_points", 0.999999, "tasks", "best", {}, others), ("Claude Beta 2.0", "medium"))
        # the kinds of the table of models are chosen as without the table.
        self.assertEqual(check.chosen_row_of_kind(tool, rows, "gdp_pdf", 0.5, "tasks", "best", {}, others), ("Claude Beta 2.0", "low"))
        self.assertEqual(check.chosen_row_of_kind(tool, rows, "gdp_pdf", 0.5, "tasks", "best", {}, None), ("Claude Beta 2.0", "low"))
        with self.assertRaises(tool.Stopped):
            check.chosen_row_of_kind(tool, rows, "made_up_points", 0.5, "tasks", "best", {})
        undecided = tool.other_evaluations_of_rows([dict(zip(OTHER_COLUMNS, line)) for line in LINES_WITHOUT_ONE_COST])
        with self.assertRaises(check.Stopped) as stopped:
            check.chosen_row_of_kind(tool, rows, "made_up_points", 0.5, "tasks", "best", {}, undecided)
        self.assertIn("step 2 of the rule is not decided for the evaluations made_up_points: an equal row has no cost", str(stopped.exception))

    def test_a_helper_file_that_agrees(self):
        with tempfile.TemporaryDirectory() as folder:
            arguments = self.folder_with_the_other_table(folder)
            before = files_of(folder)
            code, output, errors = run(arguments)
            self.assertEqual((code, errors), (0, ""))
            agents = Path(folder) / "agents"
            self.assertEqual(output.split("\n"), [
                "settings\tlevel 0.5\tspread tasks\taround best",
                f"helper\tmade-up-reader\tkind: Made-up kind one\tchosen_row Beta 2.0 low\texpected model claude-beta-2-0, effort low\tfile has model claude-beta-2-0, effort low\tagrees yes\t{agents / 'reader.md'}",
                f"helper\tmade-up-operator\tkind: Made-up kind two\tchosen_row Alpha 1.5 max\texpected model claude-alpha-1-5, effort max\tfile has model claude-alpha-1-5, effort max\tagrees yes\t{agents / 'operator.md'}",
                f"helper\tmade-up-judge\tkind: Made-up kind four\tchosen_row Beta 2.0 low\texpected model claude-beta-2-0, effort low\tfile has model claude-beta-2-0, effort low\tagrees yes\t{agents / 'judge.md'}",
                f"helper_file_without_kind\tmade-up-other\t{agents / 'other.md'}",
                "helpers_compared\t3\tagreeing\t3",
                "",
            ])
            self.assertEqual(files_of(folder), before)
            # without the argument the evaluation of kind four is unknown.
            code, output, errors = run(arguments[:-2])
            self.assertEqual((code, output), (2, ""))
            self.assertIn("unknown evaluation: made_up_points", errors)

    def test_a_helper_file_that_differs_ends_with_1(self):
        with tempfile.TemporaryDirectory() as folder:
            arguments = self.folder_with_the_other_table(folder, judge=JUDGE.replace("effort: low", "effort: medium"))
            code, output, errors = run(arguments)
            self.assertEqual((code, errors), (1, ""))
            self.assertIn("helper\tmade-up-judge\tkind: Made-up kind four\tchosen_row Beta 2.0 low\texpected model claude-beta-2-0, effort low\tfile has model claude-beta-2-0, effort medium\tagrees no\t", output)
            self.assertIn("helpers_compared\t3\tagreeing\t2\n", output)
            (Path(folder) / "agents" / "judge.md").write_text(JUDGE.replace("model: claude-beta-2-0", "model: claude-alpha-1-5"), encoding="utf-8")
            code, output, errors = run(arguments)
            self.assertEqual((code, errors), (1, ""))
            self.assertIn("file has model claude-alpha-1-5, effort low\tagrees no\t", output)
            # with the level 0.999999 the rule chooses Beta 2.0 medium for kind four, so the unchanged helper file differs.
            (Path(folder) / "agents" / "judge.md").write_text(JUDGE, encoding="utf-8")
            code, output, errors = run(arguments + ["--level", "0.999999"])
            self.assertEqual((code, errors), (1, ""))
            self.assertIn("helper\tmade-up-judge\tkind: Made-up kind four\tchosen_row Beta 2.0 medium\texpected model claude-beta-2-0, effort medium\tfile has model claude-beta-2-0, effort low\tagrees no\t", output)

    def test_step_2_not_decided_stops_for_a_kind_that_has_a_helper(self):
        with tempfile.TemporaryDirectory() as folder:
            arguments = self.folder_with_the_other_table(folder, lines=LINES_WITHOUT_ONE_COST)
            code, output, errors = run(arguments)
            self.assertEqual((code, output), (2, ""))
            self.assertEqual(errors, "stopped\tstep 2 of the rule is not decided for the evaluations made_up_points: an equal row has no cost\n")

    def test_a_kind_whose_helper_is_none_is_skipped_before_its_evaluation_is_looked_up(self):
        with tempfile.TemporaryDirectory() as folder:
            # the same undecided evaluation, now on kinds without a helper; also a combination that the tool refuses, and a name that the table does not hold.
            arguments = self.folder_with_the_other_table(folder, lines=LINES_WITHOUT_ONE_COST, kinds=KINDS + (("Made-up kind four", "made_up_points", "none"), ("Made-up kind five", "made_up_points", ""), ("Made-up kind six", "made_up_points + gdp_pdf", "none"), ("Made-up kind seven", "no_such_evaluation", " ")))
            code, output, errors = run(arguments)
            self.assertEqual((code, errors), (0, ""))
            self.assertIn("helpers_compared\t2\tagreeing\t2\n", output)
            self.assertIn("helper_file_without_kind\tmade-up-judge\t", output)

    def test_tables_and_kinds_that_cannot_be_used_stop_with_2(self):
        with tempfile.TemporaryDirectory() as folder:
            arguments = self.folder_with_the_other_table(folder)
            folder = Path(folder)
            code, output, errors = run(arguments[:-1] + [str(folder / "no such table.tsv")])
            self.assertEqual((code, output), (2, ""))
            self.assertIn("stopped\tthe table of other evaluations is no file", errors)
            write_table(folder / "other.tsv", [line[:6] + line[7:] for line in OTHER_LINES], OTHER_COLUMNS[:6] + OTHER_COLUMNS[7:])
            code, output, errors = run(arguments)
            self.assertEqual((code, output), (2, ""))
            self.assertIn("the table of other evaluations lacks the columns: spread_of_score", errors)
            write_table(folder / "other.tsv", [OTHER_LINES[0][:6] + ("",) + OTHER_LINES[0][7:]] + list(OTHER_LINES[1:]), OTHER_COLUMNS)
            code, output, errors = run(arguments)
            self.assertEqual((code, output), (2, ""))
            self.assertIn("the spread of Beta 2.0 medium on the evaluation made_up_points is empty", errors)
            write_table(folder / "other.tsv", OTHER_LINES + (("made_up_points", "Made-up evaluation", "made-up points", "Claude Gamma 3.0", "max", "50.0", "3.0", "1"),), OTHER_COLUMNS)
            code, output, errors = run(arguments)
            self.assertEqual((code, output), (2, ""))
            self.assertIn("the evaluation made_up_points lists rows that the table of models lacks: Gamma 3.0 max", errors)
            write_table(folder / "other.tsv", OTHER_LINES, OTHER_COLUMNS)
            write_kinds(folder / "kinds.tsv", (("Made-up kind four", "made_up_points + gdp_pdf", "made-up-judge"),))
            code, output, errors = run(arguments)
            self.assertEqual((code, output), (2, ""))
            self.assertIn("cannot be combined with another evaluation by ' + '", errors)


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]])
