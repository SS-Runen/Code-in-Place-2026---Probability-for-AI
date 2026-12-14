"""Tests of `replay_against_references.py` (written by a helper agent, `program-writer`, Claude Fable 5.2, on 2026-12-14).

Run: python -I -B test_replay_against_references.py

Every command that the tests let the runner start is a made-up one (`sys.executable -I -B -c ...`), and every file lives in a temporary directory that the test creates and removes. Nothing of the project is read or written.
"""

import importlib.util
import json
import os
import resource
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
RUNNER_PATH = os.path.join(HERE, "replay_against_references.py")

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("replay_against_references", RUNNER_PATH)
runner = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(runner)

HEADER = "label\targv_json\tstdin_path\treference_path\ttimeout_seconds"


def python_command(code, *arguments):
    """The argv of a made-up command: this Python, isolated, running `code`."""
    return [sys.executable, "-I", "-B", "-c", code, *arguments]


def manifest_line(label, argv, reference_path, stdin_path="", timeout_seconds="30"):
    return "\t".join([label, json.dumps(argv), stdin_path, reference_path, str(timeout_seconds)])


def write_text(path, text):
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    return path


def write_bytes(path, data):
    with open(path, "wb") as handle:
        handle.write(data)
    return path


def run_runner(folder, manifest_lines, extra_arguments=(), output_name="out", results_name="results.tsv", header=HEADER):
    """Writes the manifest into `folder`, runs the runner as its own process and returns (exit code, stdout, stderr, rows of the results table as dictionaries or None when no table was written)."""
    manifest_path = write_text(os.path.join(folder, "manifest_%s.tsv" % output_name), "\n".join([header] + list(manifest_lines)) + "\n")
    results_path = os.path.join(folder, results_name)
    completed = subprocess.run([sys.executable, "-I", "-B", RUNNER_PATH, "--manifest", manifest_path, "--output-dir", os.path.join(folder, output_name), "--results", results_path, "--base-dir", folder, *extra_arguments], capture_output=True, text=True, timeout=120)
    rows = None
    if os.path.isfile(results_path):
        with open(results_path, encoding="utf-8", newline="") as handle:
            lines = handle.read().split("\n")
        names = lines[0].split("\t")
        rows = [dict(zip(names, line.split("\t"))) for line in lines[1:] if line != ""]
        for line in lines[1:]:
            if line != "":
                assert len(line.split("\t")) == len(names), "a row of the results table has the wrong number of cells"
    return completed.returncode, completed.stdout, completed.stderr, rows


class PureFunctionTests(unittest.TestCase):
    def test_compare_chunk_streams_identical_with_different_chunkings(self):
        data = b"line one\nline two\nline three\n" * 50
        for new_size, reference_size in ((1, 7), (7, 1), (64, 64), (5, 1000), (10_000, 3)):
            new_chunks = [data[start:start + new_size] for start in range(0, len(data), new_size)]
            reference_chunks = [data[start:start + reference_size] for start in range(0, len(data), reference_size)]
            result = runner.compare_chunk_streams(new_chunks, reference_chunks)
            self.assertTrue(result["identical"])
            self.assertEqual(result["new_bytes"], len(data))
            self.assertEqual(result["new_sha256"], result["reference_sha256"])
            self.assertIsNone(result["first_differing_line"])

    def test_compare_chunk_streams_finds_offset_line_and_line_start(self):
        new = b"a\nbb\nccc\ndddd\n"
        reference = b"a\nbb\ncXc\ndddd\n"
        for size in (1, 2, 3, 5, 100):
            result = runner.compare_chunk_streams([new[start:start + size] for start in range(0, len(new), size)], [reference[start:start + 4] for start in range(0, len(reference), 4)])
            self.assertFalse(result["identical"])
            self.assertEqual(result["first_differing_offset"], 6)
            self.assertEqual(result["first_differing_line"], 3)
            self.assertEqual(result["line_start_offset"], 5)
            self.assertNotEqual(result["new_sha256"], result["reference_sha256"])

    def test_compare_chunk_streams_when_one_is_the_beginning_of_the_other(self):
        result = runner.compare_chunk_streams([b"a\nb\n"], [b"a\n", b"b\n", b"c\n"])
        self.assertFalse(result["identical"])
        self.assertEqual((result["first_differing_offset"], result["first_differing_line"], result["line_start_offset"]), (4, 3, 4))
        self.assertEqual((result["new_bytes"], result["reference_bytes"]), (4, 6))
        result = runner.compare_chunk_streams([b"a\nb\nc"], [b"a\nb\n"])
        self.assertEqual((result["first_differing_offset"], result["first_differing_line"]), (4, 3))
        result = runner.compare_chunk_streams([], [b"x"])
        self.assertEqual((result["identical"], result["first_differing_offset"], result["first_differing_line"], result["new_bytes"]), (False, 0, 1, 0))
        self.assertTrue(runner.compare_chunk_streams([], [])["identical"])

    def test_compare_chunk_streams_hashes_cover_everything_after_a_difference(self):
        import hashlib
        new = b"x" + b"n" * 200_000
        reference = b"y" + b"r" * 300_000
        result = runner.compare_chunk_streams([new[start:start + 4096] for start in range(0, len(new), 4096)], [reference[start:start + 5000] for start in range(0, len(reference), 5000)])
        self.assertEqual(result["new_sha256"], hashlib.sha256(new).hexdigest())
        self.assertEqual(result["reference_sha256"], hashlib.sha256(reference).hexdigest())
        self.assertEqual((result["new_bytes"], result["reference_bytes"], result["first_differing_offset"]), (200_001, 300_001, 0))

    def test_line_text_for_the_table(self):
        self.assertEqual(runner.line_text_for_the_table(b"a\tb\r\nnext"), "a b\\x0d")
        self.assertEqual(runner.line_text_for_the_table(("é" * 300).encode("utf-8")), "é" * 200)
        self.assertEqual(runner.line_text_for_the_table(b""), "")
        self.assertEqual(runner.line_text_for_the_table(b"\xff\n"), "�")

    def test_substitute_placeholders(self):
        self.assertEqual(runner.substitute_placeholders("{a}/x/{b}{a}", {"a": "1", "b": "{a}"}, "w"), "1/x/{a}1")
        self.assertEqual(runner.substitute_placeholders("print({1: 2}, {}, '{ a }')", {}, "w"), "print({1: 2}, {}, '{ a }')")
        with self.assertRaises(runner.ManifestError):
            runner.substitute_placeholders("{missing}", {"a": "1"}, "w")

    def test_parse_definitions(self):
        self.assertEqual(runner.parse_definitions(["a=1", "b=x=y", "c="]), {"a": "1", "b": "x=y", "c": ""})
        for bad in (["a"], ["1a=2"], ["a=1", "a=2"]):
            with self.assertRaises(runner.ArgumentError):
                runner.parse_definitions(bad)

    def test_parse_manifest_text_refusals(self):
        good = manifest_line("ok", ["prog"], "ref.txt")
        self.assertEqual(runner.parse_manifest_text(HEADER + "\n" + good + "\n", {})[0]["argv"], ["prog"])
        cases = {
            "unknown column": HEADER + "\textra\n" + good + "\tx\n",
            "missing column": "label\targv_json\tstdin_path\treference_path\n" + "\t".join(["ok", '["p"]', "", "r"]) + "\n",
            "duplicate label": HEADER + "\n" + good + "\n" + good + "\n",
            "unsafe label slash": HEADER + "\n" + manifest_line("a/b", ["p"], "r") + "\n",
            "unsafe label space": HEADER + "\n" + manifest_line("a b", ["p"], "r") + "\n",
            "empty label": HEADER + "\n" + manifest_line("", ["p"], "r") + "\n",
            "bad json": HEADER + "\n" + "\t".join(["x", "[not json", "", "r", "5"]) + "\n",
            "argv not a list": HEADER + "\n" + "\t".join(["x", '"prog"', "", "r", "5"]) + "\n",
            "argv with a number": HEADER + "\n" + "\t".join(["x", '["prog", 1]', "", "r", "5"]) + "\n",
            "argv empty": HEADER + "\n" + "\t".join(["x", "[]", "", "r", "5"]) + "\n",
            "undefined placeholder": HEADER + "\n" + manifest_line("x", ["p", "{nowhere}"], "r") + "\n",
            "timeout not a number": HEADER + "\n" + manifest_line("x", ["p"], "r", timeout_seconds="soon") + "\n",
            "timeout zero": HEADER + "\n" + manifest_line("x", ["p"], "r", timeout_seconds="0") + "\n",
            "timeout nan": HEADER + "\n" + manifest_line("x", ["p"], "r", timeout_seconds="nan") + "\n",
            "wrong number of cells": HEADER + "\n" + "x\t[\"p\"]\tr\t5\n",
            "empty reference": HEADER + "\n" + manifest_line("x", ["p"], "") + "\n",
            "empty manifest": "",
        }
        for name, text in cases.items():
            with self.subTest(name=name):
                with self.assertRaises(runner.ManifestError):
                    runner.parse_manifest_text(text, {})

    def test_choose_rows(self):
        rows = [{"label": "a"}, {"label": "b"}, {"label": "c"}]
        self.assertEqual([row["label"] for row in runner.choose_rows(rows, "c,a")], ["a", "c"])
        self.assertEqual(len(runner.choose_rows(rows, None)), 3)
        with self.assertRaises(runner.ArgumentError):
            runner.choose_rows(rows, "a,zz")

    def test_resolve_against(self):
        self.assertEqual(runner.resolve_against("/base/dir", "x/y.txt"), "/base/dir/x/y.txt")
        self.assertEqual(runner.resolve_against("/base/dir", "/abs/y.txt"), "/abs/y.txt")


class RunnerTests(unittest.TestCase):
    def setUp(self):
        self._temporary = tempfile.TemporaryDirectory(prefix="test_replay_")
        self.folder = self._temporary.name

    def tearDown(self):
        self._temporary.cleanup()

    def test_identical_output(self):
        write_bytes(os.path.join(self.folder, "ref.txt"), b"alpha\nbeta\n")
        code, stdout, stderr, rows = run_runner(self.folder, [manifest_line("same", python_command("print('alpha'); print('beta')"), "ref.txt")])
        self.assertEqual(code, 0, stderr)
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual((row["label"], row["exit_code"], row["timed_out"], row["identical"], row["first_differing_line"], row["new_line_there"], row["reference_line_there"]), ("same", "0", "no", "yes", "", "", ""))
        self.assertEqual((row["stdout_bytes"], row["reference_bytes"], row["stderr_bytes"]), ("11", "11", "0"))
        self.assertEqual(row["stdout_sha256"], row["reference_sha256"])
        self.assertEqual(len(row["stdout_sha256"]), 64)
        self.assertRegex(row["seconds"], r"^\d+\.\d$")
        lines = stdout.split("\n")
        self.assertEqual(lines[0].split("\t")[:3], ["same", "yes", "0"])
        self.assertEqual(lines[1], "identical_counts\tyes\t1\tno\t0\treference_missing\t0")
        with open(os.path.join(self.folder, "out", "same.stdout.txt"), "rb") as handle:
            self.assertEqual(handle.read(), b"alpha\nbeta\n")

    def test_differing_output_reports_the_first_differing_line(self):
        write_bytes(os.path.join(self.folder, "ref.txt"), b"one\ntwo\nthree\tREF\nfour\n")
        code, stdout, stderr, rows = run_runner(self.folder, [manifest_line("diff", python_command("import sys; sys.stdout.write('one\\ntwo\\nthree\\tNEW\\nfour\\nfive\\n')"), "ref.txt")])
        self.assertEqual(code, 0, stderr)
        row = rows[0]
        self.assertEqual((row["identical"], row["first_differing_line"], row["new_line_there"], row["reference_line_there"], row["exit_code"]), ("no", "3", "three NEW", "three REF", "0"))
        self.assertNotEqual(row["stdout_sha256"], row["reference_sha256"])
        self.assertTrue(stdout.endswith("identical_counts\tyes\t0\tno\t1\treference_missing\t0\n"))

    def test_difference_far_into_a_large_output_and_long_lines_are_cut(self):
        reference = b"".join(b"row %06d\n" % index for index in range(30_000)) + b"L" * 500 + b"ref-tail\n"
        write_bytes(os.path.join(self.folder, "ref.txt"), reference)
        code_text = "import sys\nfor index in range(30000):\n    sys.stdout.write('row %06d\\n' % (index if index != 25000 else 999999))\nsys.stdout.write('L' * 500 + 'new-tail\\n')"
        code, stdout, stderr, rows = run_runner(self.folder, [manifest_line("far", python_command(code_text), "ref.txt")])
        self.assertEqual(code, 0, stderr)
        self.assertEqual((rows[0]["identical"], rows[0]["first_differing_line"], rows[0]["new_line_there"], rows[0]["reference_line_there"]), ("no", "25001", "row 999999", "row 025000"))
        self.assertEqual(rows[0]["reference_bytes"], str(len(reference)))
        write_bytes(os.path.join(self.folder, "ref2.txt"), b"L" * 500 + b"ref-tail\n")
        code, stdout, stderr, rows = run_runner(self.folder, [manifest_line("long", python_command("print('L' * 500 + 'new-tail')"), "ref2.txt")], output_name="out2", results_name="results2.tsv")
        self.assertEqual((rows[0]["identical"], rows[0]["first_differing_line"], rows[0]["new_line_there"], rows[0]["reference_line_there"]), ("no", "1", "L" * 200, "L" * 200))

    def test_missing_reference(self):
        code, stdout, stderr, rows = run_runner(self.folder, [manifest_line("noref", python_command("print('x')"), "does_not_exist.txt")])
        self.assertEqual(code, 0, stderr)
        row = rows[0]
        self.assertEqual((row["identical"], row["reference_bytes"], row["reference_sha256"], row["first_differing_line"], row["stdout_bytes"], row["exit_code"]), ("reference_missing", "", "", "", "2", "0"))
        self.assertTrue(stdout.endswith("identical_counts\tyes\t0\tno\t0\treference_missing\t1\n"))

    def test_timeout_kills_the_command_and_its_process_group(self):
        marker = os.path.join(self.folder, "grandchild_was_alive.txt")
        code_text = "import subprocess, sys, time\nsubprocess.Popen([sys.executable, '-I', '-B', '-c', 'import time, sys; time.sleep(2.0); open(sys.argv[1], \"w\").close()', sys.argv[1]])\nprint('before the sleep', flush=True)\ntime.sleep(60)\nprint('after the sleep')"
        write_bytes(os.path.join(self.folder, "ref.txt"), b"before the sleep\nafter the sleep\n")
        started = time.monotonic()
        code, stdout, stderr, rows = run_runner(self.folder, [manifest_line("slow", python_command(code_text, marker), "ref.txt", timeout_seconds="0.6")])
        elapsed = time.monotonic() - started
        self.assertEqual(code, 0, stderr)
        row = rows[0]
        self.assertEqual((row["timed_out"], row["exit_code"], row["identical"], row["first_differing_line"], row["new_line_there"], row["reference_line_there"]), ("yes", "-9", "no", "2", "", "after the sleep"))
        self.assertLess(elapsed, 30)
        self.assertLess(float(row["seconds"]), 5.0)
        time.sleep(2.5)
        self.assertFalse(os.path.exists(marker), "a process started by the timed-out command went on running")

    def test_non_zero_exit_code_and_stderr(self):
        write_bytes(os.path.join(self.folder, "ref.txt"), b"partial\n")
        code, stdout, stderr, rows = run_runner(self.folder, [manifest_line("fails", python_command("import sys; print('partial'); sys.stderr.write('complaint\\n'); sys.exit(7)"), "ref.txt")])
        self.assertEqual(code, 0, stderr)
        self.assertEqual((rows[0]["exit_code"], rows[0]["identical"], rows[0]["stderr_bytes"], rows[0]["timed_out"]), ("7", "yes", "10", "no"))
        with open(os.path.join(self.folder, "out", "fails.stderr.txt"), "rb") as handle:
            self.assertEqual(handle.read(), b"complaint\n")
        self.assertEqual(stdout.split("\n")[0].split("\t")[:3], ["fails", "yes", "7"])

    def test_command_that_cannot_be_started(self):
        code, stdout, stderr, rows = run_runner(self.folder, [manifest_line("ghost", [os.path.join(self.folder, "no_such_program")], "ref.txt")])
        self.assertEqual(code, 0, stderr)
        self.assertEqual((rows[0]["exit_code"], rows[0]["identical"], rows[0]["stdout_bytes"]), ("not_started", "reference_missing", "0"))
        self.assertGreater(int(rows[0]["stderr_bytes"]), 0)

    def test_stdin_is_passed_and_empty_stdin_is_the_null_device(self):
        write_bytes(os.path.join(self.folder, "input.txt"), b"hello stdin\n")
        write_bytes(os.path.join(self.folder, "ref_upper.txt"), b"HELLO STDIN\n")
        write_bytes(os.path.join(self.folder, "ref_empty.txt"), b"0\n")
        code, stdout, stderr, rows = run_runner(self.folder, [
            manifest_line("upper", python_command("import sys; sys.stdout.write(sys.stdin.read().upper())"), "ref_upper.txt", stdin_path="input.txt"),
            manifest_line("nothing", python_command("import sys; print(len(sys.stdin.read()))"), "ref_empty.txt"),
        ])
        self.assertEqual(code, 0, stderr)
        self.assertEqual([(row["label"], row["identical"], row["exit_code"]) for row in rows], [("upper", "yes", "0"), ("nothing", "yes", "0")])

    def test_missing_stdin_file_is_a_manifest_error(self):
        code, stdout, stderr, rows = run_runner(self.folder, [manifest_line("x", python_command("pass"), "ref.txt", stdin_path="no_input.txt")])
        self.assertEqual(code, 2)
        self.assertIsNone(rows)
        self.assertFalse(os.path.exists(os.path.join(self.folder, "out")))

    def test_placeholders_in_argv_stdin_and_reference(self):
        os.makedirs(os.path.join(self.folder, "refs_v1"))
        write_bytes(os.path.join(self.folder, "refs_v1", "greeting.txt"), b"value is forty-two {literal} {}\n")
        write_bytes(os.path.join(self.folder, "in_v1.txt"), b"forty-two")
        lines = [manifest_line("greet", python_command("import sys; print('value is ' + sys.stdin.read() + ' ' + sys.argv[1] + ' {}')", "{keep}"), "{refs}/greeting.txt", stdin_path="in_{version}.txt")]
        code, stdout, stderr, rows = run_runner(self.folder, lines, ["--define", "refs=refs_v1", "--define", "version=v1", "--define", "keep={literal}"])
        self.assertEqual(code, 0, stderr)
        self.assertEqual(rows[0]["identical"], "yes")
        code, stdout, stderr, rows = run_runner(self.folder, lines, ["--define", "refs=refs_v1", "--define", "keep=x"], output_name="out_undefined", results_name="results_undefined.tsv")
        self.assertEqual(code, 2)
        self.assertIn("version", stderr)
        self.assertIsNone(rows)

    def test_only_runs_the_named_labels_in_manifest_order(self):
        for name in ("a", "b", "c"):
            write_bytes(os.path.join(self.folder, "ref_%s.txt" % name), (name + "\n").encode())
        lines = [manifest_line(name, python_command("print(%r)" % name), "ref_%s.txt" % name) for name in ("a", "b", "c")]
        code, stdout, stderr, rows = run_runner(self.folder, lines, ["--only", "c,a"])
        self.assertEqual(code, 0, stderr)
        self.assertEqual([row["label"] for row in rows], ["a", "c"])
        self.assertEqual(sorted(os.listdir(os.path.join(self.folder, "out"))), ["a.stderr.txt", "a.stdout.txt", "c.stderr.txt", "c.stdout.txt"])
        code, stdout, stderr, rows = run_runner(self.folder, lines, ["--only", "zz"], output_name="out_zz", results_name="results_zz.tsv")
        self.assertEqual(code, 3)
        self.assertIsNone(rows)

    def test_duplicate_label_is_refused(self):
        lines = [manifest_line("twice", python_command("print(1)"), "ref.txt"), manifest_line("twice", python_command("print(2)"), "ref.txt")]
        code, stdout, stderr, rows = run_runner(self.folder, lines)
        self.assertEqual(code, 2)
        self.assertIn("twice", stderr)
        self.assertIsNone(rows)
        self.assertFalse(os.path.exists(os.path.join(self.folder, "out")))

    def test_unsafe_label_is_refused(self):
        for index, label in enumerate(("../escape", "a b", "semi;colon", "tab\\there", "")):
            with self.subTest(label=label):
                code, stdout, stderr, rows = run_runner(self.folder, [manifest_line(label, python_command("print(1)"), "ref.txt")], output_name="out_%d" % index, results_name="results_%d.tsv" % index)
                self.assertEqual(code, 2)
                self.assertIsNone(rows)
                self.assertFalse(os.path.exists(os.path.join(self.folder, "out_%d" % index)))
        self.assertFalse(os.path.exists(os.path.join(os.path.dirname(self.folder), "escape.stdout.txt")))

    def test_unknown_column_and_bad_json_are_manifest_errors(self):
        code, stdout, stderr, rows = run_runner(self.folder, [manifest_line("x", python_command("print(1)"), "ref.txt") + "\tsurplus"], header=HEADER + "\tnotes")
        self.assertEqual(code, 2)
        code, stdout, stderr, rows = run_runner(self.folder, ["\t".join(["x", "[\"unterminated", "", "ref.txt", "5"])], output_name="out_json", results_name="results_json.tsv")
        self.assertEqual(code, 2)
        self.assertIsNone(rows)

    def test_memory_cap_ends_a_child_that_asks_for_more(self):
        code_text = "block = bytearray(1500000000); print('allocated', len(block))"
        write_bytes(os.path.join(self.folder, "ref.txt"), b"allocated 1500000000\n")
        code, stdout, stderr, rows = run_runner(self.folder, [manifest_line("greedy", python_command(code_text), "ref.txt")], ["--memory-limit-bytes", "500000000"])
        self.assertEqual(code, 0, stderr)
        self.assertNotEqual(rows[0]["exit_code"], "0")
        self.assertEqual((rows[0]["stdout_bytes"], rows[0]["identical"], rows[0]["timed_out"]), ("0", "no", "no"))
        with open(os.path.join(self.folder, "out", "greedy.stderr.txt"), encoding="utf-8", errors="replace") as handle:
            self.assertIn("MemoryError", handle.read())
        hard_limit = resource.getrlimit(resource.RLIMIT_AS)[1]
        if hard_limit == resource.RLIM_INFINITY or hard_limit >= 3_000_000_000:
            code, stdout, stderr, rows = run_runner(self.folder, [manifest_line("greedy", python_command(code_text), "ref.txt")], ["--memory-limit-bytes", "3000000000"], output_name="out_roomy", results_name="results_roomy.tsv")
            self.assertEqual((rows[0]["exit_code"], rows[0]["identical"]), ("0", "yes"))

    def test_two_jobs_give_the_same_table_as_one_job(self):
        lines = []
        for index in range(6):
            write_bytes(os.path.join(self.folder, "ref_%d.txt" % index), b"".join(b"%d:%d\n" % (index, line) for line in range(50)) if index % 2 == 0 else b"something else\n")
            lines.append(manifest_line("job%d" % index, python_command("import sys, time\ntime.sleep(0.2)\nfor line in range(50):\n    print('%s:%d' % (sys.argv[1], line))\nsys.exit(int(sys.argv[1]) % 3)", str(index)), "ref_%d.txt" % index))
        lines.append(manifest_line("slowest", python_command("import time; time.sleep(30)"), "no_reference.txt", timeout_seconds="0.5"))
        code_one, stdout_one, stderr_one, rows_one = run_runner(self.folder, lines, ["--jobs", "1"], output_name="out_one", results_name="results_one.tsv")
        code_two, stdout_two, stderr_two, rows_two = run_runner(self.folder, lines, ["--jobs", "2"], output_name="out_two", results_name="results_two.tsv")
        self.assertEqual((code_one, code_two), (0, 0), stderr_one + stderr_two)
        self.assertEqual(len(rows_one), 7)
        without_seconds = lambda rows: [{name: value for name, value in row.items() if name != "seconds"} for row in rows]
        self.assertEqual(without_seconds(rows_one), without_seconds(rows_two))
        self.assertEqual([row["label"] for row in rows_two], ["job%d" % index for index in range(6)] + ["slowest"])
        self.assertEqual([row["identical"] for row in rows_two], ["yes", "no", "yes", "no", "yes", "no", "reference_missing"])
        self.assertEqual([row["exit_code"] for row in rows_two], ["0", "1", "2", "0", "1", "2", "-9"])
        self.assertEqual(stdout_one.split("\n")[-2], "identical_counts\tyes\t3\tno\t3\treference_missing\t1")
        code, stdout, stderr, rows = run_runner(self.folder, lines, ["--jobs", "9"], output_name="out_nine", results_name="results_nine.tsv")
        self.assertEqual(code, 3)

    def test_nothing_is_overwritten(self):
        write_bytes(os.path.join(self.folder, "ref.txt"), b"x\n")
        lines = [manifest_line("once", python_command("print('x')"), "ref.txt")]
        code, stdout, stderr, rows = run_runner(self.folder, lines)
        self.assertEqual(code, 0, stderr)
        with open(os.path.join(self.folder, "results.tsv"), "rb") as handle:
            first_table = handle.read()
        code, stdout, stderr, rows = run_runner(self.folder, lines)
        self.assertEqual(code, 3)
        self.assertIn("refused_to_overwrite", stderr)
        with open(os.path.join(self.folder, "results.tsv"), "rb") as handle:
            self.assertEqual(handle.read(), first_table)
        code, stdout, stderr, rows = run_runner(self.folder, lines, results_name="results_other.tsv")
        self.assertEqual(code, 3, "an existing output file of the label must stop the run")
        self.assertFalse(os.path.exists(os.path.join(self.folder, "results_other.tsv")))

    def test_working_dir_is_where_commands_start(self):
        elsewhere = os.path.join(self.folder, "elsewhere")
        os.makedirs(elsewhere)
        write_bytes(os.path.join(self.folder, "ref.txt"), (os.path.realpath(elsewhere) + "\n").encode())
        code, stdout, stderr, rows = run_runner(self.folder, [manifest_line("where", python_command("import os; print(os.path.realpath(os.getcwd()))"), "ref.txt")], ["--working-dir", elsewhere])
        self.assertEqual(code, 0, stderr)
        self.assertEqual(rows[0]["identical"], "yes")


if __name__ == "__main__":
    unittest.main(verbosity=1)
