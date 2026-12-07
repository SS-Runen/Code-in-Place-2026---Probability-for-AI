"""Tests of add_log_entry.py, the program that adds entries to the log of analysis and data processing decisions.

Written by the AI (Claude Fable 5.2) on 2026-12-07.

Run, from any folder:

    python -I -B "Record tools/test_add_log_entry.py"

The tests write only inside temporary folders that Python creates in the system's temporary place (or in the folder named by the environment variable TMPDIR) and removes again. They never touch the project's log.
"""
import contextlib
import datetime
import importlib.util
import io
import re
import sys
import tempfile
import unittest
from pathlib import Path

TOOL_PATH = Path(__file__).resolve().with_name("add_log_entry.py")
specification = importlib.util.spec_from_file_location("add_log_entry", TOOL_PATH)
tool = importlib.util.module_from_spec(specification)
specification.loader.exec_module(tool)

LOG_BEGINNING = (
    "# A log for the tests\n"
    "\n"
    "Some text before the table.\n"
    "\n"
    "| # | Logged at | Who | Kind | Big decision | What | Message sent at | Rests on |\n"
    "|---|---|---|---|---|---|---|---|\n"
)

FACTS_OF_AN_EMPTY_TABLE = {
    "table_header_found": True,
    "highest_entry_number": 0,
    "count_of_entry_lines": 0,
    "numbers_run_from_one_in_order": True,
    "last_line_is_a_table_line": True,
    "last_line_ends_with_line_break": True,
}


def run_tool(argument_list):
    """Runs the tool's main function and returns (exit code, printed output, printed errors)."""
    output = io.StringIO()
    errors = io.StringIO()
    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
        code = tool.main(argument_list)
    return code, output.getvalue(), errors.getvalue()


class OneLineCellText(unittest.TestCase):
    def test_line_breaks_tabs_and_runs_of_spaces_become_one_space(self):
        self.assertEqual(tool.one_line_cell_text("  first line\nsecond\tline   third \r\n"), "first line second line third")

    def test_a_bar_gets_a_backslash(self):
        self.assertEqual(tool.one_line_cell_text("ls | wc -l"), "ls \\| wc -l")

    def test_a_bar_that_has_a_backslash_is_left_alone(self):
        self.assertEqual(tool.one_line_cell_text("ls \\| wc -l"), "ls \\| wc -l")

    def test_text_of_spaces_only_becomes_empty(self):
        self.assertEqual(tool.one_line_cell_text(" \n\t "), "")


class FactsAboutLogLines(unittest.TestCase):
    def test_table_without_entries(self):
        self.assertEqual(tool.facts_about_log_lines(LOG_BEGINNING.splitlines(keepends=True)), FACTS_OF_AN_EMPTY_TABLE)

    def test_table_with_three_entries(self):
        lines = (LOG_BEGINNING + "| 1 | t | AI | did |  | a |  |  |\n| 2 | t | AI | did |  | b |  |  |\n| 3 | t | AI | did |  | c |  | 1 |\n").splitlines(keepends=True)
        facts = tool.facts_about_log_lines(lines)
        self.assertEqual(facts["highest_entry_number"], 3)
        self.assertEqual(facts["count_of_entry_lines"], 3)
        self.assertTrue(facts["numbers_run_from_one_in_order"])
        self.assertTrue(facts["last_line_is_a_table_line"])
        self.assertTrue(facts["last_line_ends_with_line_break"])

    def test_numbers_out_of_order_are_noticed_and_the_highest_is_found(self):
        lines = (LOG_BEGINNING + "| 1 | t | AI | did |  | a |  |  |\n| 7 | t | AI | did |  | b |  |  |\n| 3 | t | AI | did |  | c |  |  |\n").splitlines(keepends=True)
        facts = tool.facts_about_log_lines(lines)
        self.assertEqual(facts["highest_entry_number"], 7)
        self.assertEqual(facts["count_of_entry_lines"], 3)
        self.assertFalse(facts["numbers_run_from_one_in_order"])

    def test_blank_line_after_the_table(self):
        facts = tool.facts_about_log_lines((LOG_BEGINNING + "\n").splitlines(keepends=True))
        self.assertFalse(facts["last_line_is_a_table_line"])

    def test_last_line_without_line_break(self):
        facts = tool.facts_about_log_lines((LOG_BEGINNING + "| 1 | t | AI | did |  | a |  |  |").splitlines(keepends=True))
        self.assertTrue(facts["last_line_is_a_table_line"])
        self.assertFalse(facts["last_line_ends_with_line_break"])

    def test_text_without_a_table(self):
        facts = tool.facts_about_log_lines(["# Title\n", "Only text.\n"])
        self.assertFalse(facts["table_header_found"])
        self.assertEqual(facts["highest_entry_number"], 0)

    def test_no_lines_at_all(self):
        facts = tool.facts_about_log_lines([])
        self.assertFalse(facts["table_header_found"])
        self.assertFalse(facts["last_line_is_a_table_line"])
        self.assertFalse(facts["last_line_ends_with_line_break"])


class ReasonsToRefuse(unittest.TestCase):
    def facts_with_highest(self, highest):
        facts = dict(FACTS_OF_AN_EMPTY_TABLE)
        facts["highest_entry_number"] = highest
        facts["count_of_entry_lines"] = highest
        return facts

    def test_a_valid_entry_has_no_reason(self):
        self.assertEqual(tool.reasons_to_refuse("AI", "analyzed", "", "text", "", "", FACTS_OF_AN_EMPTY_TABLE), [])
        self.assertEqual(tool.reasons_to_refuse("Student", "decided", "locked test set", "text", "2026-12-07 09:01:29 +0800", "1, 2", self.facts_with_highest(2)), [])

    def test_every_allowed_pair_of_who_and_kind_passes(self):
        for who, kinds in tool.KINDS_BY_WHO.items():
            for kind in kinds:
                self.assertEqual(tool.reasons_to_refuse(who, kind, "", "text", "", "", FACTS_OF_AN_EMPTY_TABLE), [], msg=f"{who} {kind}")

    def test_every_big_decision_passes(self):
        for big_decision in tool.BIG_DECISIONS:
            self.assertEqual(tool.reasons_to_refuse("Student", "decided", big_decision, "text", "", "", FACTS_OF_AN_EMPTY_TABLE), [], msg=big_decision)

    def test_unknown_who(self):
        reasons = tool.reasons_to_refuse("Somebody", "did", "", "text", "", "", FACTS_OF_AN_EMPTY_TABLE)
        self.assertEqual(len(reasons), 1)
        self.assertIn("--who", reasons[0])

    def test_kind_that_belongs_to_the_other_side(self):
        for who, kind in (("Student", "analyzed"), ("Student", "suggested"), ("AI", "decided"), ("AI", "ordered")):
            reasons = tool.reasons_to_refuse(who, kind, "", "text", "", "", FACTS_OF_AN_EMPTY_TABLE)
            self.assertEqual(len(reasons), 1, msg=f"{who} {kind}")
            self.assertIn("--kind", reasons[0])

    def test_unknown_big_decision(self):
        reasons = tool.reasons_to_refuse("Student", "decided", "budget", "text", "", "", FACTS_OF_AN_EMPTY_TABLE)
        self.assertEqual(len(reasons), 1)
        self.assertIn("--big-decision", reasons[0])

    def test_empty_text(self):
        reasons = tool.reasons_to_refuse("AI", "did", "", "", "", "", FACTS_OF_AN_EMPTY_TABLE)
        self.assertEqual(len(reasons), 1)
        self.assertIn("empty", reasons[0])

    def test_text_at_and_over_the_limit(self):
        at_limit = "x" * tool.LONGEST_ENTRY_TEXT_IN_CHARACTERS
        self.assertEqual(tool.reasons_to_refuse("AI", "did", "", at_limit, "", "", FACTS_OF_AN_EMPTY_TABLE), [])
        reasons = tool.reasons_to_refuse("AI", "did", "", at_limit + "x", "", "", FACTS_OF_AN_EMPTY_TABLE)
        self.assertEqual(len(reasons), 1)
        self.assertIn("limit", reasons[0])

    def test_message_time_over_its_limit(self):
        self.assertEqual(tool.reasons_to_refuse("Student", "did", "", "text", "t" * 200, "", FACTS_OF_AN_EMPTY_TABLE), [])
        reasons = tool.reasons_to_refuse("Student", "did", "", "text", "t" * 201, "", FACTS_OF_AN_EMPTY_TABLE)
        self.assertEqual(len(reasons), 1)
        self.assertIn("--message-sent-at", reasons[0])

    def test_rests_on_must_name_earlier_entries(self):
        self.assertEqual(tool.reasons_to_refuse("AI", "did", "", "text", "", "3", self.facts_with_highest(3)), [])
        for rests_on in ("4", "0", "2, 9"):
            reasons = tool.reasons_to_refuse("AI", "did", "", "text", "", rests_on, self.facts_with_highest(3))
            self.assertEqual(len(reasons), 1, msg=rests_on)
            self.assertIn("--rests-on", reasons[0])

    def test_rests_on_in_a_wrong_form(self):
        for rests_on in ("two", "1;2", "1,", "entry 1", "-1"):
            reasons = tool.reasons_to_refuse("AI", "did", "", "text", "", rests_on, self.facts_with_highest(3))
            self.assertEqual(len(reasons), 1, msg=rests_on)
            self.assertIn("--rests-on", reasons[0])

    def test_log_without_table(self):
        facts = dict(FACTS_OF_AN_EMPTY_TABLE)
        facts["table_header_found"] = False
        reasons = tool.reasons_to_refuse("AI", "did", "", "text", "", "", facts)
        self.assertEqual(len(reasons), 1)
        self.assertIn("table", reasons[0])

    def test_last_line_apart_from_the_table(self):
        facts = dict(FACTS_OF_AN_EMPTY_TABLE)
        facts["last_line_is_a_table_line"] = False
        reasons = tool.reasons_to_refuse("AI", "did", "", "text", "", "", facts)
        self.assertEqual(len(reasons), 1)
        self.assertIn("apart", reasons[0])

    def test_several_faults_give_several_reasons(self):
        reasons = tool.reasons_to_refuse("AI", "decided", "budget", "", "", "x", FACTS_OF_AN_EMPTY_TABLE)
        self.assertEqual(len(reasons), 4)


class FormatEntryLine(unittest.TestCase):
    def test_full_line(self):
        line = tool.format_entry_line(12, "2026-12-07 09:30:00 +0800", "Student", "decided", "guess", "The text.", "2026-12-07 09:29:10 +0800", "3, 4")
        self.assertEqual(line, "| 12 | 2026-12-07 09:30:00 +0800 | Student | decided | guess | The text. | 2026-12-07 09:29:10 +0800 | 3, 4 |\n")

    def test_empty_cells(self):
        line = tool.format_entry_line(1, "t", "AI", "did", "", "x", "", "")
        self.assertEqual(line, "| 1 | t | AI | did |  | x |  |  |\n")

    def test_the_line_is_found_again_as_an_entry_line(self):
        line = tool.format_entry_line(41, "t", "AI", "did", "", "x", "", "")
        self.assertEqual(tool.facts_about_log_lines([LOG_BEGINNING.splitlines(keepends=True)[4], line])["highest_entry_number"], 41)


class WholeProgram(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.log_path = Path(self.folder.name) / "log.md"
        self.log_path.write_text(LOG_BEGINNING, encoding="utf-8", newline="")

    def tearDown(self):
        self.folder.cleanup()

    def content(self):
        return self.log_path.read_bytes()

    def test_two_entries_are_appended_and_nothing_earlier_changes(self):
        before_first = self.content()
        clock_before = datetime.datetime.now().astimezone().replace(microsecond=0)
        code, output, errors = run_tool(["--log", str(self.log_path), "--who", "Student", "--kind", "ordered", "--what", "First\nentry | with a bar", "--message-sent-at", "2026-12-07 09:01:29 +0800"])
        clock_after = datetime.datetime.now().astimezone()
        self.assertEqual((code, errors), (0, ""))
        after_first = self.content()
        self.assertTrue(after_first.startswith(before_first))
        added = after_first[len(before_first):].decode("utf-8")
        found = re.fullmatch(r"\| 1 \| (\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} [+-]\d{4}) \| (.*)\n", added)
        self.assertIsNotNone(found, msg=added)
        logged_at_text = found.group(1)
        self.assertEqual(found.group(2), "Student | ordered |  | First entry \\| with a bar | 2026-12-07 09:01:29 +0800 |  |")
        logged_at = datetime.datetime.strptime(logged_at_text, tool.LOGGING_TIME_FORMAT)
        self.assertLessEqual(clock_before, logged_at)
        self.assertLessEqual(logged_at, clock_after)
        self.assertEqual(output, f"entry_number\t1\nlogged_at\t{logged_at_text}\nlog_file\t{self.log_path.resolve()}\n")

        code, output, errors = run_tool(["--log", str(self.log_path), "--who", "AI", "--kind", "analyzed", "--what", "Second entry", "--big-decision", "model", "--rests-on", "1"])
        self.assertEqual((code, errors), (0, ""))
        after_second = self.content()
        self.assertTrue(after_second.startswith(after_first))
        second_line = after_second[len(after_first):].decode("utf-8")
        self.assertTrue(second_line.startswith("| 2 | "))
        self.assertTrue(second_line.endswith(" | AI | analyzed | model | Second entry |  | 1 |\n"))
        self.assertEqual(second_line.count("\n"), 1)

    def test_text_from_a_file(self):
        what_path = Path(self.folder.name) / "what.txt"
        what_path.write_text("Line one\n\nLine two “quoted” and `code | bar`\n", encoding="utf-8")
        code, _, errors = run_tool(["--log", str(self.log_path), "--who", "AI", "--kind", "did", "--what-file", str(what_path)])
        self.assertEqual((code, errors), (0, ""))
        self.assertTrue(self.content().decode("utf-8").endswith(" | AI | did |  | Line one Line two “quoted” and `code \\| bar` |  |  |\n"))

    def test_dry_run_writes_nothing(self):
        before = self.content()
        code, output, errors = run_tool(["--log", str(self.log_path), "--who", "AI", "--kind", "did", "--what", "Not written", "--dry-run"])
        self.assertEqual((code, errors), (0, ""))
        self.assertEqual(self.content(), before)
        self.assertIn("line_not_written\t| 1 | ", output)
        self.assertIn(" | AI | did |  | Not written |  |  |\n", output)

    def test_a_refusal_writes_nothing_and_ends_with_code_2(self):
        before = self.content()
        refused_argument_lists = [
            ["--log", str(self.log_path), "--who", "AI", "--kind", "decided", "--what", "x"],
            ["--log", str(self.log_path), "--who", "AI", "--kind", "did", "--what", "   "],
            ["--log", str(self.log_path), "--who", "AI", "--kind", "did", "--what", "x", "--rests-on", "1"],
            ["--log", str(self.log_path), "--who", "AI", "--kind", "did", "--what", "x", "--big-decision", "budget"],
            ["--log", str(Path(self.folder.name) / "no such file.md"), "--who", "AI", "--kind", "did", "--what", "x"],
        ]
        for argument_list in refused_argument_lists:
            code, output, errors = run_tool(argument_list)
            self.assertEqual(code, 2, msg=str(argument_list))
            self.assertEqual(output, "", msg=str(argument_list))
            self.assertTrue(errors.startswith("refused\t"), msg=str(argument_list))
            self.assertEqual(self.content(), before, msg=str(argument_list))

    def test_a_file_without_the_table_is_refused(self):
        other_path = Path(self.folder.name) / "other.md"
        other_path.write_text("# Title\n\nOnly text.\n", encoding="utf-8")
        code, _, errors = run_tool(["--log", str(other_path), "--who", "AI", "--kind", "did", "--what", "x"])
        self.assertEqual(code, 2)
        self.assertIn("table", errors)
        self.assertEqual(other_path.read_text(encoding="utf-8"), "# Title\n\nOnly text.\n")

    def test_a_blank_line_after_the_table_is_refused(self):
        self.log_path.write_text(LOG_BEGINNING + "\n", encoding="utf-8", newline="")
        before = self.content()
        code, _, errors = run_tool(["--log", str(self.log_path), "--who", "AI", "--kind", "did", "--what", "x"])
        self.assertEqual(code, 2)
        self.assertIn("apart", errors)
        self.assertEqual(self.content(), before)

    def test_a_missing_last_line_break_is_added_before_the_entry(self):
        self.log_path.write_text(LOG_BEGINNING + "| 1 | t | AI | did |  | a |  |  |", encoding="utf-8", newline="")
        before = self.content()
        code, _, errors = run_tool(["--log", str(self.log_path), "--who", "AI", "--kind", "did", "--what", "b"])
        self.assertEqual((code, errors), (0, ""))
        after = self.content()
        self.assertTrue(after.startswith(before + b"\n| 2 | "))
        self.assertTrue(after.endswith(b" | AI | did |  | b |  |  |\n"))

    def test_numbers_out_of_order_give_a_warning_and_the_entry_is_still_written(self):
        self.log_path.write_text(LOG_BEGINNING + "| 1 | t | AI | did |  | a |  |  |\n| 5 | t | AI | did |  | b |  |  |\n", encoding="utf-8", newline="")
        code, output, errors = run_tool(["--log", str(self.log_path), "--who", "AI", "--kind", "did", "--what", "c"])
        self.assertEqual(code, 0)
        self.assertTrue(errors.startswith("warning\t"))
        self.assertIn("entry_number\t6\n", output)
        self.assertIn("\n| 6 | ", self.content().decode("utf-8"))

    def test_a_line_longer_than_the_limit_stops_the_program(self):
        self.log_path.write_text(LOG_BEGINNING + "| 1 | t | AI | did |  | " + "x" * (tool.LONGEST_LOG_LINE_READ_IN_CHARACTERS + 1) + " |  |  |\n", encoding="utf-8", newline="")
        before = self.content()
        code, _, errors = run_tool(["--log", str(self.log_path), "--who", "AI", "--kind", "did", "--what", "x"])
        self.assertEqual(code, 2)
        self.assertIn("longer than", errors)
        self.assertEqual(self.content(), before)

    def test_a_what_file_that_does_not_exist_is_refused(self):
        before = self.content()
        code, output, errors = run_tool(["--log", str(self.log_path), "--who", "AI", "--kind", "did", "--what-file", str(Path(self.folder.name) / "no such text.txt")])
        self.assertEqual(code, 2)
        self.assertEqual(output, "")
        self.assertTrue(errors.startswith("refused\t"))
        self.assertEqual(self.content(), before)

    def test_a_what_file_over_its_limit_is_refused(self):
        what_path = Path(self.folder.name) / "what.txt"
        what_path.write_text("x" * (4 * tool.LONGEST_ENTRY_TEXT_IN_CHARACTERS + 1), encoding="utf-8")
        before = self.content()
        code, _, errors = run_tool(["--log", str(self.log_path), "--who", "AI", "--kind", "did", "--what-file", str(what_path)])
        self.assertEqual(code, 2)
        self.assertIn("holds more than", errors)
        self.assertEqual(self.content(), before)


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]])
