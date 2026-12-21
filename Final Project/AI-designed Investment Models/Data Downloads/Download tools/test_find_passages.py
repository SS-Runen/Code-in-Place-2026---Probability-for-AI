"""Tests of find_passages.py. Every text used here is a small made-up one that the test writes itself into a temporary folder.

Written by the AI (Claude Fable 5.2) on 2026-12-07.

Run, from any folder:

    python -I -B test_find_passages.py

The tests write only inside temporary folders that Python creates and removes again. The tests of folders named Secrets (added by the AI, Claude Opus 5.5, on 2026-12-21) make temporary folders of that name that hold only made-up text; no real Secrets folder is touched.
"""
import contextlib
import importlib.util
import io
import math
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

specification = importlib.util.spec_from_file_location("find_passages", Path(__file__).resolve().with_name("find_passages.py"))
tool = importlib.util.module_from_spec(specification)
specification.loader.exec_module(tool)

MADE_UP_FILES = {
    "alpha.txt": "# Heading one\nThe hook runs a command before each tool call.\nA hook can stop the call.\n# Heading two\nA skill holds a procedure and its scripts.\n",
    "beta.md": "Subagents take a model and an effort level.\nThe effort level of a subagent is set in its definition.\nNothing about the other subject here.\n",
    "gamma.dat": "A hook in a file with another suffix.\n",
}


def write_files(folder, files=MADE_UP_FILES):
    for name, text in files.items():
        (Path(folder) / name).write_text(text, encoding="utf-8")


def run(arguments):
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        code = tool.main(arguments)
    return code, output.getvalue()


class SmallFunctions(unittest.TestCase):
    def test_words_of(self):
        self.assertEqual(tool.words_of("CLAUDE.md, pass@1 and Top-K!"), ["claude", "md", "pass", "1", "and", "top", "k"])
        self.assertEqual(tool.words_of("  \n"), [])

    def test_inverse_document_frequency(self):
        self.assertAlmostEqual(tool.inverse_document_frequency(10, 2), math.log(1 + 8.5 / 2.5), places=12)
        self.assertGreater(tool.inverse_document_frequency(10, 1), tool.inverse_document_frequency(10, 9))
        self.assertGreater(tool.inverse_document_frequency(10, 10), 0)

    def test_bm25_score_against_a_value_calculated_by_hand(self):
        # Two query words. Word 1 stands 3 times in the passage and in 2 of 10 passages; word 2 stands once and in 5 of 10 passages. The passage has 50 words, the average is 100, k1 = 1.2, b = 0.75.
        # length part = 1.2 * (1 - 0.75 + 0.75 * 50 / 100) = 1.2 * 0.625 = 0.75
        # word 1: ln(1 + 8.5 / 2.5) * 3 * 2.2 / (3 + 0.75) = ln(4.4) * 1.76
        # word 2: ln(1 + 5.5 / 5.5) * 1 * 2.2 / (1 + 0.75) = ln(2) * 2.2 / 1.75
        expected = math.log(4.4) * 1.76 + math.log(2.0) * 2.2 / 1.75
        self.assertAlmostEqual(tool.bm25_score((3, 1), 50, 100.0, (2, 5), 10, 1.2, 0.75), expected, places=12)
        self.assertAlmostEqual(expected, 3.4790090, places=6)
        self.assertEqual(tool.bm25_score((0, 0), 50, 100.0, (2, 5), 10, 1.2, 0.75), 0.0)

    def test_a_longer_passage_with_the_same_counts_scores_lower_and_b_zero_ignores_length(self):
        short = tool.bm25_score((2,), 50, 100.0, (3,), 10, 1.2, 0.75)
        long = tool.bm25_score((2,), 200, 100.0, (3,), 10, 1.2, 0.75)
        self.assertGreater(short, long)
        self.assertEqual(tool.bm25_score((2,), 50, 100.0, (3,), 10, 1.2, 0.0), tool.bm25_score((2,), 200, 100.0, (3,), 10, 1.2, 0.0))

    def test_passages_of_lines(self):
        lines = ["# One\n", "aaaa\n", "bbbb\n", "cccc\n", "# Two\n", "dd\n"]
        self.assertEqual(list(tool.passages_of_lines(lines, 9)), [(1, 2, "# One", "# One\naaaa"), (3, 4, "# One", "bbbb\ncccc"), (5, 6, "# Two", "# Two\ndd")])
        self.assertEqual(list(tool.passages_of_lines(["x\n", "y\n"], 1000)), [(1, 2, "", "x\ny")])
        self.assertEqual(list(tool.passages_of_lines([], 10)), [])


class ExactCommand(unittest.TestCase):
    def test_places_with_line_heading_and_counts(self):
        with tempfile.TemporaryDirectory() as folder:
            write_files(folder)
            code, output = run(["exact", "hook", folder, "--around", "10"])
        self.assertEqual(code, 0)
        self.assertIn("=== place 1 | alpha.txt | line 2 | heading above: # Heading one ===", output)
        self.assertIn("\nThe hook runs a co\n", output)
        self.assertIn("=== place 2 | alpha.txt | line 3 | heading above: # Heading one ===", output)
        self.assertNotIn("gamma.dat", output)
        self.assertIn("files_read\t2\n", output)
        self.assertIn("places_found\t2\n", output)

    def test_ignore_case_most_and_a_named_file(self):
        with tempfile.TemporaryDirectory() as folder:
            write_files(folder)
            code, output = run(["exact", "a hook", folder])
            self.assertIn("places_found\t0\n", output)
            code, output = run(["exact", "a hook", folder, "--ignore-case", "--most", "0"])
            self.assertIn("places_found\t1\n", output)
            self.assertIn("places_printed\t0\n", output)
            self.assertNotIn("=== place", output)
            code, output = run(["exact", "hook", str(Path(folder) / "gamma.dat")])
            self.assertIn("=== place 1 | gamma.dat | line 1 | heading above: none ===", output)
            code, output = run(["exact", "x", str(Path(folder) / "no such file.txt")])
            self.assertIn("paths_that_are_no_file\t1\n", output)

    def test_two_places_in_one_line_and_an_empty_phrase(self):
        with tempfile.TemporaryDirectory() as folder:
            write_files(folder, {"one.txt": "effort and effort again\n"})
            code, output = run(["exact", "effort", folder])
            self.assertIn("places_found\t2\n", output)
            code, output = run(["exact", "", folder])
            self.assertEqual(code, 2)


class RankedCommand(unittest.TestCase):
    def test_the_passage_with_the_rare_words_ranks_first(self):
        with tempfile.TemporaryDirectory() as folder:
            write_files(folder)
            code, output = run(["ranked", "effort level of a subagent", folder, "--passage-chars", "40", "--top", "3"])
        self.assertEqual(code, 0)
        headers = [line for line in output.splitlines() if line.startswith("=== rank")]
        self.assertEqual(len(headers), 3)
        self.assertIn("| beta.md | lines 2 to 2 |", headers[0])
        self.assertIn("The effort level of a subagent is set in its definition.", output)
        self.assertNotIn("Nothing about the other subject", output)
        # The six passages hold 11, 6, 10, 8, 11 and 6 words (52 in all). The first-ranked passage holds each of the five query words once; they stand in 2, 2, 1, 5 and 1 of the 6 passages.
        expected = tool.bm25_score((1, 1, 1, 1, 1), 11, 52 / 6, (2, 2, 1, 5, 1), 6, 1.2, 0.75)
        self.assertIn(f"=== rank 1 | score {expected:.4f} | beta.md", headers[0])
        self.assertIn("files_read\t2\n", output)
        self.assertIn("passages_read\t6\n", output)
        self.assertIn("passages_with_the_word\tsubagent\t1\n", output)
        self.assertIn("passages_with_the_word\teffort\t2\n", output)
        scores = [float(header.split("| score ")[1].split(" |")[0]) for header in headers]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_a_word_that_stands_several_times_in_the_query_counts_once(self):
        with tempfile.TemporaryDirectory() as folder:
            write_files(folder)
            code_once, output_once = run(["ranked", "hook", folder, "--passage-chars", "40"])
            code_thrice, output_thrice = run(["ranked", "hook Hook hook", folder, "--passage-chars", "40"])
        self.assertEqual((code_once, code_thrice), (0, 0))
        self.assertEqual(output_once, output_thrice)
        self.assertEqual(output_once.count("passages_with_the_word\t"), 1)

    def test_a_passage_without_a_query_word_is_never_listed(self):
        with tempfile.TemporaryDirectory() as folder:
            write_files(folder)
            code, output = run(["ranked", "procedure", folder, "--passage-chars", "40", "--top", "5"])
        self.assertEqual(output.count("=== rank"), 1)
        self.assertIn("| alpha.txt | lines 4 to 5 | heading above: # Heading two ===", output)
        self.assertIn("passages_with_a_query_word\t1\n", output)

    def test_show_cuts_the_text_and_a_query_without_words_stops(self):
        with tempfile.TemporaryDirectory() as folder:
            write_files(folder)
            code, output = run(["ranked", "hook", folder, "--top", "1", "--show", "12"])
            self.assertEqual(code, 0)
            self.assertIn("# Heading on\n", output)
            self.assertNotIn("# Heading one", output.replace("heading above: # Heading one", ""))
            code, output = run(["ranked", "?!", folder])
            self.assertEqual(code, 2)

    def test_limits_stop_the_search(self):
        with tempfile.TemporaryDirectory() as folder:
            write_files(folder)
            kept = tool.MOST_CANDIDATE_PASSAGES_KEPT
            tool.MOST_CANDIDATE_PASSAGES_KEPT = 1
            try:
                code, output = run(["ranked", "a", folder, "--passage-chars", "10"])
            finally:
                tool.MOST_CANDIDATE_PASSAGES_KEPT = kept
            self.assertEqual(code, 2)
            self.assertIn("stopped\t", output)
            kept = tool.MOST_FILES_READ
            tool.MOST_FILES_READ = 1
            try:
                code, output = run(["exact", "hook", folder])
            finally:
                tool.MOST_FILES_READ = kept
            self.assertEqual(code, 2)
            self.assertNotIn("=== place", output)  # the folder holds more files than the limit, so none of them is read
            kept = tool.MOST_BYTES_OF_A_FILE
            tool.MOST_BYTES_OF_A_FILE = 60
            try:
                code, output = run(["exact", "hook", folder])
            finally:
                tool.MOST_BYTES_OF_A_FILE = kept
            self.assertEqual(code, 0)
            self.assertIn("files_skipped_as_too_large\t2\n", output)
            self.assertIn("places_found\t0\n", output)


SPIED_FUNCTIONS_OF_OS = ("lstat", "stat", "readlink", "scandir", "listdir")


def names_secrets_anywhere(path_text):
    """True when a name of the path, the last one included, is Secrets in any letter case."""
    return any(name.lower() == "secrets" for name in Path(path_text).parts)


def below_a_secrets_folder(path_text):
    """True when a name before the last name of the path is Secrets in any letter case, that is, when the path names something inside such a folder."""
    return any(name.lower() == "secrets" for name in Path(path_text).parts[:-1])


@contextlib.contextmanager
def paths_asked_about():
    """Records every path that the code run inside the block hands to os.lstat, os.stat, os.readlink, os.scandir or os.listdir, or to open in find_passages.py. The list is filled when the block ends."""
    asked = []
    with contextlib.ExitStack() as stack:
        spies = [stack.enter_context(mock.patch.object(tool.os, name, wraps=getattr(os, name))) for name in SPIED_FUNCTIONS_OF_OS]
        spies.append(stack.enter_context(mock.patch.object(tool, "open", create=True, wraps=open)))
        yield asked
        for spy in spies:
            asked.extend(os.fspath(call.args[0]) for call in spy.call_args_list if call.args and isinstance(call.args[0], (str, os.PathLike)))


class SecretsFolders(unittest.TestCase):
    def test_names_a_secrets_folder(self):
        self.assertTrue(tool.names_a_secrets_folder(("a", "Secrets", "b.md")))
        self.assertTrue(tool.names_a_secrets_folder(("SECRETS",)))
        self.assertTrue(tool.names_a_secrets_folder(("secrets",)))
        self.assertFalse(tool.names_a_secrets_folder(("MySecrets", "secrets.md", "Secrets-old")))
        self.assertFalse(tool.names_a_secrets_folder(()))

    def test_a_folder_named_secrets_below_a_searched_folder_is_never_entered_nor_asked_about(self):
        with tempfile.TemporaryDirectory() as folder:
            write_files(folder)
            for inner in ("Secrets", "nested/secrets"):
                (Path(folder) / inner).mkdir(parents=True)
                (Path(folder) / inner / "inside.md").write_text("A hook quokka.\n", encoding="utf-8")
            with paths_asked_about() as asked:
                code, output = run(["exact", "hook", folder])
                code_ranked, output_ranked = run(["ranked", "hook", folder])
        self.assertEqual((code, code_ranked), (0, 0))
        for text in (output, output_ranked):
            self.assertNotIn("quokka", text)
            self.assertIn("files_read\t2\n", text)
            self.assertIn("folders_left_out_named_secrets\t2\n", text)
            self.assertIn("paths_left_out_inside_secrets\t0\n", text)
        self.assertIn("places_found\t2\n", output)
        self.assertTrue(any(path.endswith("alpha.txt") for path in asked))
        self.assertEqual([path for path in asked if names_secrets_anywhere(path)], [])

    def test_a_path_written_with_a_secrets_folder_is_left_out_before_anything_is_asked_about_it(self):
        with tempfile.TemporaryDirectory() as folder:
            secrets = Path(folder) / "SECRETS"
            secrets.mkdir()
            (secrets / "inside.md").write_text("A hook quokka.\n", encoding="utf-8")
            with paths_asked_about() as asked:
                code, output = run(["exact", "hook", str(secrets / "inside.md"), str(secrets), str(secrets / "no such file.md")])
        self.assertEqual(code, 0)
        self.assertNotIn("=== place", output)
        self.assertIn("files_read\t0\n", output)
        self.assertIn("paths_left_out_inside_secrets\t3\n", output)
        self.assertIn("paths_that_are_no_file\t0\n", output)
        self.assertTrue(asked)  # argparse's search for translation files of its messages is recorded too
        self.assertEqual([path for path in asked if names_secrets_anywhere(path)], [])

    def test_links_into_a_secrets_folder_are_resolved_only_up_to_that_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            searched = Path(folder) / "searched"
            searched.mkdir()
            secrets = Path(folder) / "Secrets"
            secrets.mkdir()
            (secrets / "inside.md").write_text("A hook quokka.\n", encoding="utf-8")
            (searched / "plain.md").write_text("A hook outside.\n", encoding="utf-8")
            try:
                (searched / "link.md").symlink_to(secrets / "inside.md")
                (searched / "relative link.md").symlink_to(Path("..") / "Secrets" / "inside.md")
                (searched / "folder link").symlink_to(secrets, target_is_directory=True)
                # Two links whose targets do not name Secrets: they reach it only through "folder link".
                (searched / "deep.md").symlink_to(Path("..") / "searched" / "folder link" / "inside.md")
                (searched / "absolute deep.md").symlink_to(searched / "folder link" / "inside.md")
            except (OSError, NotImplementedError):
                self.skipTest("this file system makes no links")
            with paths_asked_about() as asked:
                code, output = run(["exact", "hook", str(searched)])
                code_named, output_named = run(["exact", "hook", str(searched / "link.md"), str(searched / "folder link"), str(searched / "folder link" / "inside.md")])
        self.assertEqual((code, code_named), (0, 0))
        self.assertNotIn("quokka", output)
        self.assertIn("=== place 1 | plain.md |", output)
        self.assertIn("files_read\t1\n", output)
        self.assertIn("paths_left_out_inside_secrets\t4\n", output)
        self.assertIn("folders_left_out_named_secrets\t0\n", output)
        self.assertNotIn("quokka", output_named)
        self.assertIn("files_read\t0\n", output_named)
        self.assertIn("paths_left_out_inside_secrets\t3\n", output_named)
        self.assertTrue(any(path.endswith("plain.md") for path in asked))
        self.assertTrue(any(path.endswith("Secrets") for path in asked))
        self.assertEqual([path for path in asked if below_a_secrets_folder(path)], [])

    def test_a_relative_path_is_resolved_from_the_working_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "Secrets").mkdir()
            (Path(folder) / "Secrets" / "inside.md").write_text("A hook quokka.\n", encoding="utf-8")
            try:
                (Path(folder) / "link.md").symlink_to(Path(folder) / "Secrets" / "inside.md")
            except (OSError, NotImplementedError):
                self.skipTest("this file system makes no links")
            before = os.getcwd()
            os.chdir(folder)
            try:
                verdict = tool.where_the_path_leads(Path("link.md"))
                code, output = run(["exact", "hook", "link.md", "."])
            finally:
                os.chdir(before)
        self.assertEqual(verdict, "secrets")
        self.assertEqual(code, 0)
        self.assertNotIn("quokka", output)
        self.assertIn("files_read\t0\n", output)
        self.assertIn("folders_left_out_named_secrets\t1\n", output)
        self.assertIn("paths_left_out_inside_secrets\t2\n", output)

    def test_a_loop_of_links_is_no_file_and_the_three_verdicts(self):
        with tempfile.TemporaryDirectory() as folder:
            searched = Path(folder) / "searched"
            searched.mkdir()
            (searched / "plain.md").write_text("A hook outside.\n", encoding="utf-8")
            try:
                (searched / "a.md").symlink_to("b.md")
                (searched / "b.md").symlink_to("a.md")
            except (OSError, NotImplementedError):
                self.skipTest("this file system makes no links")
            code, output = run(["exact", "hook", str(searched)])
            verdicts = [tool.where_the_path_leads(searched / "plain.md"), tool.where_the_path_leads(searched / "a.md"), tool.where_the_path_leads(Path(folder) / "secrets" / "no such file.md"), tool.where_the_path_leads(searched / "a.md", most_links=1000)]
        self.assertEqual(code, 0)
        self.assertIn("=== place 1 | plain.md |", output)
        self.assertIn("files_read\t1\n", output)
        self.assertIn("paths_that_are_no_file\t2\n", output)
        self.assertIn("paths_left_out_inside_secrets\t0\n", output)
        self.assertEqual(verdicts, ["clear", "endless", "secrets", "endless"])


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]])
