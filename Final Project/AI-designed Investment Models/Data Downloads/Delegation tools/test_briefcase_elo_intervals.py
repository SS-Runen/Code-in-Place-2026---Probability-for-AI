"""Tests of briefcase_elo_intervals.py. Every page, table and number used here is a small made-up one that the test writes itself into a temporary folder.

Written by the AI (Claude Fable 5.2) on 2026-12-07.

Run, from any folder:

    python -I -B test_briefcase_elo_intervals.py

The tests load `aa_embedded_data.py` from the folder `Download tools` beside this folder. They write only inside temporary folders that Python creates and removes again.
"""
import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

specification = importlib.util.spec_from_file_location("briefcase_elo_intervals", Path(__file__).resolve().with_name("briefcase_elo_intervals.py"))
tool = importlib.util.module_from_spec(specification)
specification.loader.exec_module(tool)

TOOL_FOLDER = Path(__file__).resolve().parent.parent / "Download tools"
MADE_UP_RECORDS = [
    {"name": "Model A (Max, Default Fallback)", "elo": 1500.04, "confidenceInterval": "-10 / +12"},
    {"name": "Model A (Low)", "elo": 1200, "confidenceInterval": "-8.5 / +9"},
    {"name": "Model B (High)", "elo": 1400.5, "confidenceInterval": "-7 / +7"},
    {"name": "Model C (Non-reasoning, High)", "elo": 900.0, "confidenceInterval": "-6 / +6"},
    {"name": "A name without an effort", "elo": 800.0, "confidenceInterval": "-6 / +6"},
]
MADE_UP_TABLE = [["Model A", "max", "1500.0"], ["Model B", "high", "1400.5"], ["Model A", "low", "1200.0"]]


def table_rows(lines=MADE_UP_TABLE):
    return [dict(zip(["model", "effort", "briefcase_elo"], line)) for line in lines]


def body_of(records, with_other_array_first=True):
    """Returns a made-up page body that carries the records the way the pages of artificialanalysis.ai carry their data."""
    first = '{"models":[{"id":1},{"id":2}],"earlierBoard":[{"name":"Model A (Max)","elo":1.0,"confidenceInterval":"-1 / +1"}],' if with_other_array_first else "{"
    piece = first + '"other":1,"models":' + json.dumps(records) + "}"
    half = len(piece) // 2
    return "<html><script>self.__next_f.push([1," + json.dumps(piece[:half]) + "])</script><script>self.__next_f.push([1," + json.dumps(piece[half:]) + "])</script></html>"


def write_table(path, lines=MADE_UP_TABLE, columns=("model", "effort", "briefcase_elo")):
    Path(path).write_text("\t".join(columns) + "\n" + "".join("\t".join(line) + "\n" for line in lines), encoding="utf-8")


def run(arguments):
    output, errors = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
        code = tool.main(arguments)
    return code, output.getvalue(), errors.getvalue()


class SmallFunctions(unittest.TestCase):
    def test_model_and_effort_of_name(self):
        self.assertEqual(tool.model_and_effort_of_name("Claude Fable 5.2 (Max, Default Fallback)"), ("Claude Fable 5.2", "max"))
        self.assertEqual(tool.model_and_effort_of_name("Claude Haiku 5.5 (Low)"), ("Claude Haiku 5.5", "low"))
        self.assertEqual(tool.model_and_effort_of_name("Claude 4.5 Haiku (Reasoning)"), ("Claude 4.5 Haiku", "reasoning"))
        for name in ("A name without an effort", "Model C (Non-reasoning, High)", "Model (Max) and more", "", None, 5):
            self.assertIsNone(tool.model_and_effort_of_name(name))

    def test_distances_of_interval_text(self):
        self.assertEqual(tool.distances_of_interval_text("-10 / +12"), (10.0, 12.0))
        self.assertEqual(tool.distances_of_interval_text(" -8.5 / +9 "), (8.5, 9.0))
        for text in ("10 / 12", "-10/+12", "+10 / -12", "-10 / +12 points", "", None, 7):
            self.assertIsNone(tool.distances_of_interval_text(text))


class IntervalLines(unittest.TestCase):
    def test_lines_follow_the_order_of_the_table(self):
        self.assertEqual(tool.interval_lines(table_rows(), MADE_UP_RECORDS), [["Model A", "max", "1500.04", "10", "12", "Model A (Max, Default Fallback)"], ["Model B", "high", "1400.50", "7", "7", "Model B (High)"], ["Model A", "low", "1200.00", "8.5", "9", "Model A (Low)"]])
        self.assertEqual(tool.interval_lines([], MADE_UP_RECORDS), [])

    def test_a_row_without_a_record_stops(self):
        with self.assertRaises(tool.Stopped) as stopped:
            tool.interval_lines(table_rows([["Model D", "max", "1.0"]]), MADE_UP_RECORDS)
        self.assertIn("0 records on the page fit the row Model D max", str(stopped.exception))

    def test_two_records_for_one_row_stop(self):
        records = MADE_UP_RECORDS + [{"name": "Model B (High, Another Variant)", "elo": 1400.5, "confidenceInterval": "-7 / +7"}]
        with self.assertRaises(tool.Stopped) as stopped:
            tool.interval_lines(table_rows(), records)
        self.assertIn("2 records on the page fit the row Model B high", str(stopped.exception))

    def test_other_forms_stop(self):
        def with_changed_first(**changes):
            return [{**MADE_UP_RECORDS[0], **changes}] + MADE_UP_RECORDS[1:]
        for records in (with_changed_first(confidenceInterval="10 / 12"), with_changed_first(confidenceInterval=None), with_changed_first(elo="1500"), with_changed_first(elo=True), with_changed_first(elo=None)):
            with self.assertRaises(tool.Stopped):
                tool.interval_lines(table_rows(), records)

    def test_an_elo_that_differs_from_the_table_stops(self):
        # the table holds one decimal, so a difference up to 0.05 comes from rounding; 0.06 does not.
        self.assertEqual(len(tool.interval_lines(table_rows([["Model A", "max", "1500.1"]]), [{"name": "Model A (Max)", "elo": 1500.05, "confidenceInterval": "-1 / +1"}])), 1)
        with self.assertRaises(tool.Stopped):
            tool.interval_lines(table_rows([["Model A", "max", "1500.1"]]), [{"name": "Model A (Max)", "elo": 1500.04 - 0.01, "confidenceInterval": "-1 / +1"}])
        with self.assertRaises(tool.Stopped):
            tool.interval_lines(table_rows([["Model A", "max", ""]]), MADE_UP_RECORDS)
        # a truth value is no Elo, also where the table holds 1.0.
        with self.assertRaises(tool.Stopped):
            tool.interval_lines(table_rows([["Model A", "max", "1.0"]]), [{"name": "Model A (Max)", "elo": True, "confidenceInterval": "-1 / +1"}])


class CommandLine(unittest.TestCase):
    def test_writes_the_table_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as folder:
            table, body, output_file = Path(folder) / "models.tsv", Path(folder) / "body", Path(folder) / "intervals.tsv"
            write_table(table)
            body.write_text(body_of(MADE_UP_RECORDS), encoding="utf-8")
            arguments = ["--tool-folder", str(TOOL_FOLDER), "--table", str(table), "--output", str(output_file), str(body)]
            code, output, errors = run(arguments)
            self.assertEqual((code, errors), (0, ""))
            self.assertEqual(output, "lines_written\t3\trecords_in_the_array\t5\tintervals.tsv\n")
            self.assertEqual(output_file.read_text(encoding="utf-8"), "model\teffort\tbriefcase_elo\tinterval_95_below_elo_points\tinterval_95_above_elo_points\tname_on_the_page\nModel A\tmax\t1500.04\t10\t12\tModel A (Max, Default Fallback)\nModel B\thigh\t1400.50\t7\t7\tModel B (High)\nModel A\tlow\t1200.00\t8.5\t9\tModel A (Low)\n")
            before = output_file.read_bytes()
            code, output, errors = run(arguments)
            self.assertEqual((code, output), (2, ""))
            self.assertIn("does not overwrite", errors)
            self.assertEqual(output_file.read_bytes(), before)

    def test_inputs_that_cannot_be_used_stop_and_write_nothing(self):
        with tempfile.TemporaryDirectory() as folder:
            table, body, output_file = Path(folder) / "models.tsv", Path(folder) / "body", Path(folder) / "intervals.tsv"
            write_table(table)
            body.write_text(body_of(MADE_UP_RECORDS), encoding="utf-8")
            good = ["--tool-folder", str(TOOL_FOLDER), "--table", str(table), "--output", str(output_file), str(body)]
            self.assertEqual(run(["--tool-folder", folder, "--table", str(table), "--output", str(output_file), str(body)])[0], 2)
            self.assertEqual(run(["--tool-folder", str(TOOL_FOLDER), "--table", str(Path(folder) / "no such table.tsv"), "--output", str(output_file), str(body)])[0], 2)
            self.assertEqual(run(["--tool-folder", str(TOOL_FOLDER), "--table", str(table), "--output", str(output_file), str(Path(folder) / "no such body")])[0], 2)
            body.write_text(body_of([{"name": "Model A (Max)", "elo": 1500.04}], with_other_array_first=False), encoding="utf-8")
            code, _output, errors = run(good)
            self.assertEqual(code, 2)
            self.assertIn("no array", errors)
            body.write_text(body_of(MADE_UP_RECORDS[1:]), encoding="utf-8")
            self.assertEqual(run(good)[0], 2)
            body.write_text(body_of(MADE_UP_RECORDS), encoding="utf-8")
            write_table(table, columns=("model", "effort", "another column"))
            code, _output, errors = run(good)
            self.assertEqual(code, 2)
            self.assertIn("lacks the columns: briefcase_elo", errors)
            write_table(table)
            kept = tool.MOST_ROWS_READ
            tool.MOST_ROWS_READ = 2
            try:
                self.assertEqual(run(good)[0], 2)
            finally:
                tool.MOST_ROWS_READ = kept
            kept = tool.MOST_BYTES_OF_THE_BODY
            tool.MOST_BYTES_OF_THE_BODY = 100
            try:
                code, _output, errors = run(good)
            finally:
                tool.MOST_BYTES_OF_THE_BODY = kept
            self.assertEqual(code, 2)
            self.assertIn("the body has more than 100 bytes", errors)
            self.assertFalse(output_file.exists())
            self.assertEqual(run(good)[0], 0)
            self.assertTrue(output_file.exists())


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]])
