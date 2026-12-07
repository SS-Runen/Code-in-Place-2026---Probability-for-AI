"""Tests of delegation_hooks.py. Every helper definition, hook input and record used here is a small made-up one that the test writes itself into a temporary folder.

Written by the AI (Claude Fable 5.2) on 2026-12-07.

Run, from any folder, with Python 3.10 or later:

    python3 -I -B test_delegation_hooks.py

The tests write only inside temporary folders that Python creates and removes again.
"""
import contextlib
import importlib.util
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().with_name("delegation_hooks.py")
specification = importlib.util.spec_from_file_location("delegation_hooks", SCRIPT)
hooks = importlib.util.module_from_spec(specification)
specification.loader.exec_module(hooks)

WRITER = "---\n# a comment line\nname: made-up-writer\ndescription: \"Writes: programs # not a comment\"\ntools: Read, Bash\nmodel: claude-fable-5-2\neffort: high\n---\n\nBody text with a line\nname: not-a-field-of-the-frontmatter\n"
READER = "---\nname: made-up-reader\ndescription: reads\nmodel: claude-sonnet-5-5   # pinned\neffort: 'max'\n---\nBody\n"
PLAIN = "---\nname: made-up-plain\ndescription: sets neither a model nor an effort\n---\nBody\n"
INHERITING = "---\nname: made-up-inheriting\ndescription: inherits\nmodel: inherit\neffort: low\n---\nBody\n"


def definitions():
    return hooks.definitions_of_texts([("writer.md", WRITER), ("reader.md", READER), ("plain.md", PLAIN), ("inheriting.md", INHERITING)])


def call(**tool_input):
    return {"session_id": "session-1", "hook_event_name": "PreToolUse", "tool_name": "Agent", "effort": {"level": "max"}, "tool_input": tool_input}


def run(arguments, hook_input):
    data = hook_input if isinstance(hook_input, bytes) else json.dumps(hook_input).encode("utf-8")
    output, errors = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
        code = hooks.main(arguments, data)
    return code, output.getvalue(), errors.getvalue()


class Frontmatter(unittest.TestCase):
    def test_fields_between_the_two_lines(self):
        self.assertEqual(hooks.fields_of_frontmatter(WRITER), {"name": "made-up-writer", "description": "Writes: programs # not a comment", "tools": "Read, Bash", "model": "claude-fable-5-2", "effort": "high"})
        self.assertEqual(hooks.fields_of_frontmatter(READER)["model"], "claude-sonnet-5-5")
        self.assertEqual(hooks.fields_of_frontmatter(READER)["effort"], "max")

    def test_indented_lines_and_lists_are_skipped(self):
        self.assertEqual(hooks.fields_of_frontmatter("---\nname: a\ntools:\n  - Read\n  model: hidden\neffort: low\n---\n"), {"name": "a", "tools": "", "effort": "low"})

    def test_texts_that_are_no_frontmatter(self):
        for text in ("", "name: a\n---\n", "\n---\nname: a\n---\n", "---\nname: a\nmodel: sonnet\n", "--- \n", "A first line that is no opening line\nname: a\n---\n"):
            self.assertEqual(hooks.fields_of_frontmatter(text), {}, text)
        self.assertEqual(hooks.fields_of_frontmatter("---\n---\n"), {})
        self.assertEqual(hooks.fields_of_frontmatter(" --- \nname: a\n ---\n"), {"name": "a"})


class Definitions(unittest.TestCase):
    def test_definitions_of_texts(self):
        found = definitions()
        self.assertEqual(sorted(found), ["made-up-inheriting", "made-up-plain", "made-up-reader", "made-up-writer"])
        self.assertEqual(found["made-up-writer"], {"model": "claude-fable-5-2", "effort": "high", "file": "writer.md", "ambiguous": False})
        self.assertEqual(found["made-up-plain"], {"model": "", "effort": "", "file": "plain.md", "ambiguous": False})
        self.assertEqual(hooks.definitions_of_texts([("no name.md", "---\ndescription: x\n---\n"), ("no frontmatter.md", "text")]), {})

    def test_a_name_declared_twice_is_ambiguous(self):
        found = hooks.definitions_of_texts([("a.md", WRITER), ("b.md", WRITER.replace("effort: high", "effort: low"))])
        self.assertTrue(found["made-up-writer"]["ambiguous"])
        self.assertEqual(found["made-up-writer"]["file"], "a.md and b.md")
        self.assertEqual(found["made-up-writer"]["effort"], "high")

    def test_definitions_in_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "sub").mkdir()
            (Path(folder) / "writer.md").write_text(WRITER, encoding="utf-8")
            (Path(folder) / "sub" / "reader.md").write_text(READER, encoding="utf-8")
            (Path(folder) / "notes.txt").write_text(PLAIN, encoding="utf-8")
            found = hooks.definitions_in_folder(folder)
            self.assertEqual(sorted(found), ["made-up-reader", "made-up-writer"])
            self.assertEqual(found["made-up-reader"]["file"], str(Path(folder) / "sub" / "reader.md"))
            self.assertEqual(hooks.definitions_in_folder(str(Path(folder) / "no such folder")), {})
            self.assertEqual(hooks.definitions_in_folder(str(Path(folder) / "writer.md")), {})

    def test_limits_on_what_is_read(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "a.md").write_text(WRITER, encoding="utf-8")
            (Path(folder) / "b.md").write_text(READER, encoding="utf-8")
            kept = hooks.MOST_DEFINITION_FILES
            hooks.MOST_DEFINITION_FILES = 1
            try:
                self.assertEqual(len(hooks.definitions_in_folder(folder)), 1)
            finally:
                hooks.MOST_DEFINITION_FILES = kept
            kept = hooks.MOST_BYTES_READ_OF_A_DEFINITION
            hooks.MOST_BYTES_READ_OF_A_DEFINITION = 30
            try:
                # the closing line lies beyond the bytes that are read, so no definition is found.
                self.assertEqual(hooks.definitions_in_folder(folder), {})
            finally:
                hooks.MOST_BYTES_READ_OF_A_DEFINITION = kept
            self.assertEqual(len(hooks.definitions_in_folder(folder)), 2)


class Models(unittest.TestCase):
    def test_model_fits(self):
        for named, defined in (("fable", "claude-fable-5-2"), ("opus", "claude-opus-5-5"), ("sonnet", "sonnet"), ("claude-opus-5-5", "claude-opus-5-5"), ("haiku", ""), ("haiku", "inherit"), ("sonnet", "Claude-Sonnet-5-5")):
            self.assertTrue(hooks.model_fits(named, defined), (named, defined))
        for named, defined in (("sonnet", "claude-fable-5-2"), ("fable", "claude-opus-5-5"), ("5", "claude-opus-5-5"), ("claude", "claude-opus-5-5"), ("opus", "claude-opusx-5"), ("", "claude-opus-5-5"), ("opus", "sonnet"), ("claude-opus-5", "claude-opus-5-5")):
            self.assertFalse(hooks.model_fits(named, defined), (named, defined))

    def test_started_model_agreement(self):
        for started, defined in (("claude-sonnet-5-5", "claude-sonnet-5-5"), ("claude-sonnet-5-5-20261001", "claude-sonnet-5-5"), ("claude-sonnet-5-5[1m]", "claude-sonnet-5-5"), ("Claude-Sonnet-5-5", "claude-sonnet-5-5"), ("claude-sonnet-5-5", "sonnet"), ("us.anthropic.claude-sonnet-6", "sonnet")):
            self.assertEqual(hooks.started_model_agreement(started, defined), "yes", (started, defined))
        for started, defined in (("claude-sonnet-6", "claude-sonnet-5-5"), ("claude-sonnet-5-50", "claude-sonnet-5-5"), ("claude-sonnet-5", "claude-sonnet-5-5"), ("claude-opus-5-5", "sonnet"), ("claude-sonnets-5", "sonnet"), ("claude-fable-5-2", "claude-sonnet-5-5")):
            self.assertEqual(hooks.started_model_agreement(started, defined), "no", (started, defined))
        for started, defined in (("", "claude-sonnet-5-5"), ("claude-sonnet-5-5", ""), ("claude-sonnet-5-5", "inherit")):
            self.assertEqual(hooks.started_model_agreement(started, defined), "not compared", (started, defined))


class Verdict(unittest.TestCase):
    def test_a_fork_is_let_through(self):
        self.assertEqual(hooks.verdict_of_helper_call({"subagent_type": "fork", "prompt": "x"}, definitions()), (True, ""))

    def test_model_and_effort_must_be_named(self):
        for tool_input, words in (({"subagent_type": "Explore", "effort": "low"}, "names no model."), ({"subagent_type": "Explore", "model": "haiku"}, "names no effort."), ({"subagent_type": "Explore"}, "names no model and no effort."), ({"subagent_type": "Explore", "model": "  ", "effort": ""}, "names no model and no effort."), ({"subagent_type": "Explore", "model": None, "effort": 5}, "names no model and no effort."), ({"model": "haiku"}, "the helper `general-purpose` names no effort."), ({"subagent_type": "  ", "effort": "low"}, "the helper `general-purpose` names no model.")):
            allowed, reason = hooks.verdict_of_helper_call(tool_input, definitions())
            self.assertFalse(allowed, tool_input)
            self.assertIn(words, reason)
            self.assertIn("every call to a helper names the model and the effort", reason)
        self.assertEqual(hooks.verdict_of_helper_call({"subagent_type": "Explore", "model": "haiku", "effort": "low"}, definitions()), (True, ""))
        self.assertEqual(hooks.verdict_of_helper_call({"model": "haiku", "effort": "low"}, {}), (True, ""))

    def test_a_defined_helper_is_called_with_the_model_and_effort_of_its_file(self):
        self.assertEqual(hooks.verdict_of_helper_call({"subagent_type": "made-up-writer", "model": "fable", "effort": "high"}, definitions()), (True, ""))
        allowed, reason = hooks.verdict_of_helper_call({"subagent_type": "made-up-writer", "model": "opus", "effort": "high"}, definitions())
        self.assertFalse(allowed)
        self.assertIn("names model `opus` where the file has `claude-fable-5-2` (writer.md)", reason)
        self.assertNotIn("effort `", reason)
        allowed, reason = hooks.verdict_of_helper_call({"subagent_type": "made-up-writer", "model": "fable", "effort": "max"}, definitions())
        self.assertFalse(allowed)
        self.assertIn("names effort `max` where the file has `high` (writer.md)", reason)
        self.assertNotIn("model `", reason)
        allowed, reason = hooks.verdict_of_helper_call({"subagent_type": "made-up-reader", "model": "haiku", "effort": "low"}, definitions())
        self.assertFalse(allowed)
        self.assertIn("names model `haiku` where the file has `claude-sonnet-5-5` and effort `low` where the file has `max` (reader.md)", reason)

    def test_fields_that_a_file_does_not_set_are_not_compared(self):
        self.assertEqual(hooks.verdict_of_helper_call({"subagent_type": "made-up-plain", "model": "haiku", "effort": "xhigh"}, definitions()), (True, ""))
        self.assertEqual(hooks.verdict_of_helper_call({"subagent_type": "made-up-inheriting", "model": "opus", "effort": "low"}, definitions()), (True, ""))
        self.assertFalse(hooks.verdict_of_helper_call({"subagent_type": "made-up-inheriting", "model": "opus", "effort": "high"}, definitions())[0])
        self.assertFalse(hooks.verdict_of_helper_call({"subagent_type": "made-up-plain", "model": "haiku"}, definitions())[0])

    def test_an_ambiguous_definition_refuses(self):
        found = hooks.definitions_of_texts([("a.md", WRITER), ("b.md", WRITER)])
        allowed, reason = hooks.verdict_of_helper_call({"subagent_type": "made-up-writer", "model": "fable", "effort": "high"}, found)
        self.assertFalse(allowed)
        self.assertIn("Two definition files declare the helper name `made-up-writer`: a.md and b.md", reason)


class RecordLines(unittest.TestCase):
    def test_line_of_call(self):
        hook_input = {"session_id": "session-1", "effort": {"level": "max"}, "tool_input": {"subagent_type": "made-up-writer", "model": "fable", "effort": "high", "description": "Write\tthe\nprogram  twice", "prompt": "a long task text that is not written"}, "tool_response": {"status": "async_launched", "agentId": "a1b2", "resolvedModel": "claude-fable-5-2", "content": [{"type": "text", "text": "a report that is not written"}]}}
        line = hooks.line_of_call(hook_input, definitions(), "2026-12-07 14:00:00 +0800")
        self.assertEqual(line, ["2026-12-07 14:00:00 +0800", "called", "session-1", "a1b2", "made-up-writer", "fable", "high", "claude-fable-5-2", "yes", "max", "", "async_launched", "Write the program twice", "description, effort, model, prompt, subagent_type"])
        self.assertEqual(len(line), len(hooks.RECORD_COLUMNS))
        self.assertFalse(any("\t" in value or "\n" in value for value in line))
        self.assertNotIn("not written", "".join(line))

    def test_line_of_call_with_other_inputs(self):
        hook_input = {"tool_input": {"model": "sonnet", "description": "x" * 500}, "tool_response": {"resolvedModel": "claude-sonnet-6"}}
        line = dict(zip(hooks.RECORD_COLUMNS, hooks.line_of_call(hook_input, definitions(), "t")))
        self.assertEqual((line["helper_type"], line["effort_named_in_the_call"], line["started_model_is_the_one_of_the_definition"], line["effort_level_of_the_caller"], line["session_id"]), ("general-purpose", "", "not compared", "", ""))
        self.assertEqual(len(line["description_of_the_call"]), hooks.MOST_CHARACTERS_OF_A_DESCRIPTION)
        self.assertEqual(line["fields_of_the_call"], "description, model")
        hook_input = {"tool_input": {"subagent_type": "made-up-reader", "model": "sonnet", "effort": "max"}, "tool_response": {"resolvedModel": "claude-sonnet-6", "status": "completed"}}
        line = dict(zip(hooks.RECORD_COLUMNS, hooks.line_of_call(hook_input, definitions(), "t")))
        self.assertEqual((line["started_model_is_the_one_of_the_definition"], line["status"], line["model_the_helper_started_on"]), ("no", "completed", "claude-sonnet-6"))
        for hook_input in ({}, {"tool_input": "text", "tool_response": ["list"]}, {"tool_input": None, "tool_response": None, "effort": "max"}):
            line = hooks.line_of_call(hook_input, definitions(), "t")
            self.assertEqual(line, ["t", "called", "", "", "general-purpose", "", "", "", "not compared", "", "", "", "", ""])
        ambiguous = hooks.definitions_of_texts([("a.md", READER), ("b.md", READER)])
        hook_input = {"tool_input": {"subagent_type": "made-up-reader"}, "tool_response": {"resolvedModel": "claude-sonnet-6"}}
        self.assertEqual(hooks.line_of_call(hook_input, ambiguous, "t")[hooks.RECORD_COLUMNS.index("started_model_is_the_one_of_the_definition")], "not compared")

    def test_line_of_stop(self):
        hook_input = {"session_id": "session-1", "hook_event_name": "SubagentStop", "agent_id": "a1b2", "agent_type": "made-up-writer", "effort": {"level": "high"}, "last_assistant_message": "a report that is not written"}
        line = hooks.line_of_stop(hook_input, "2026-12-07 14:05:00 +0800")
        self.assertEqual(line, ["2026-12-07 14:05:00 +0800", "stopped", "session-1", "a1b2", "made-up-writer", "", "", "", "", "", "high", "", "", ""])
        self.assertEqual(len(line), len(hooks.RECORD_COLUMNS))
        self.assertIsNone(hooks.line_of_stop({"agent_id": "a1b2", "agent_type": ""}, "t"))
        self.assertIsNone(hooks.line_of_stop({"agent_id": "a1b2"}, "t"))
        self.assertEqual(hooks.line_of_stop({"agent_type": "Explore"}, "t"), ["t", "stopped", "", "", "Explore", "", "", "", "", "", "", "", "", ""])


class ProtectedName(unittest.TestCase):
    def test_protected_name(self):
        patterns = ["Record of helper agent calls*.tsv", "Log of *.md"]
        self.assertEqual(hooks.protected_name({"file_path": "/a/b/Record of helper agent calls, begun 2026-12-07.tsv"}, patterns), "Record of helper agent calls, begun 2026-12-07.tsv")
        self.assertEqual(hooks.protected_name({"file_path": "Log of analysis.md"}, patterns), "Log of analysis.md")
        self.assertEqual(hooks.protected_name({"notebook_path": "/a/Log of x.md"}, patterns), "Log of x.md")
        self.assertEqual(hooks.protected_name({"file_path": "C:\\a\\Log of x.md"}, patterns), "Log of x.md")
        for tool_input in ({"file_path": "/a/Log of x.md/other.txt"}, {"file_path": "/a/log of x.md"}, {"file_path": "/a/Record of helper agent calls.tsv.bak"}, {"file_path": ""}, {"file_path": None}, {}, {"command": "Log of x.md"}):
            self.assertIsNone(hooks.protected_name(tool_input, patterns), tool_input)
        self.assertIsNone(hooks.protected_name({"file_path": "/a/Log of x.md"}, []))


class CommandLine(unittest.TestCase):
    def test_check_helper_call(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "writer.md").write_text(WRITER, encoding="utf-8")
            arguments = ["check-helper-call", "--agents-folder", folder]
            self.assertEqual(run(arguments, call(subagent_type="made-up-writer", model="fable", effort="high", prompt="x")), (0, "", ""))
            self.assertEqual(run(arguments, call(subagent_type="fork", prompt="x")), (0, "", ""))
            code, output, errors = run(arguments, call(subagent_type="made-up-writer", model="fable", prompt="x"))
            self.assertEqual((code, output), (2, ""))
            self.assertIn("names no effort.", errors)
            code, output, errors = run(arguments, call(subagent_type="made-up-writer", model="haiku", effort="high", prompt="x"))
            self.assertEqual((code, output), (2, ""))
            self.assertIn("names model `haiku` where the file has `claude-fable-5-2`", errors)
            self.assertEqual(run(["check-helper-call", "--agents-folder", str(Path(folder) / "no such folder")], call(subagent_type="made-up-writer", model="haiku", effort="low"))[0], 0)
            self.assertEqual(run(arguments, {"tool_name": "Agent"})[0], 2)
            self.assertEqual(run(arguments, {"tool_name": "Agent", "tool_input": "text"})[0], 2)

    def test_inputs_and_arguments_that_cannot_be_used_end_with_1_and_never_with_2(self):
        with tempfile.TemporaryDirectory() as folder:
            arguments = ["check-helper-call", "--agents-folder", folder]
            for data in (b"", b"not JSON", b"[1, 2]", b"\xff\xfe", b'"text"'):
                code, output, errors = run(arguments, data)
                self.assertEqual((code, output), (1, ""), data)
                self.assertIn("delegation_hooks.py check-helper-call: the input is not", errors)
            kept = hooks.MOST_BYTES_OF_THE_INPUT
            hooks.MOST_BYTES_OF_THE_INPUT = 10
            try:
                code, _output, errors = run(arguments, call(subagent_type="Explore"))
            finally:
                hooks.MOST_BYTES_OF_THE_INPUT = kept
            self.assertEqual(code, 1)
            self.assertIn("the input has more than 10 bytes", errors)
            for bad_arguments in (["check-helper-call"], ["no-such-use"], [], ["refuse-direct-edit"], ["record-helper-call", "--record", "x"], ["record-helper-stop"], ["check-helper-call", "--agents-folder", folder, "--more"]):
                code, output, errors = run(bad_arguments, call(subagent_type="Explore"))
                self.assertEqual((code, output), (1, ""), bad_arguments)
                self.assertIn("arguments:", errors)

    def test_refuse_direct_edit(self):
        arguments = ["refuse-direct-edit", "--name-pattern", "Record of helper agent calls*.tsv", "--name-pattern", "Log of *.md"]
        code, output, errors = run(arguments, {"tool_name": "Edit", "tool_input": {"file_path": "/a/Record of helper agent calls, begun 2026-12-07.tsv", "old_string": "a", "new_string": "b"}})
        self.assertEqual((code, output), (2, ""))
        self.assertIn("The file `Record of helper agent calls, begun 2026-12-07.tsv` is a record that only its program writes", errors)
        self.assertEqual(run(arguments, {"tool_name": "Write", "tool_input": {"file_path": "/a/Log of x.md", "content": "x"}})[0], 2)
        self.assertEqual(run(arguments, {"tool_name": "NotebookEdit", "tool_input": {"notebook_path": "/a/Log of x.md"}})[0], 2)
        self.assertEqual(run(arguments, {"tool_name": "Write", "tool_input": {"file_path": "/a/other.md", "content": "Log of x.md"}}), (0, "", ""))
        self.assertEqual(run(arguments, {"tool_name": "Write"}), (0, "", ""))

    def test_record_helper_call_and_stop(self):
        with tempfile.TemporaryDirectory() as folder:
            agents = Path(folder) / "agents"
            agents.mkdir()
            (agents / "reader.md").write_text(READER, encoding="utf-8")
            record = Path(folder) / "record.tsv"
            arguments = ["record-helper-call", "--agents-folder", str(agents), "--record", str(record)]
            finished = {"session_id": "session-1", "effort": {"level": "max"}, "tool_input": {"subagent_type": "made-up-reader", "model": "sonnet", "effort": "max", "description": "Read the files", "prompt": "task text"}, "tool_response": {"status": "completed", "agentId": "a1", "resolvedModel": "claude-sonnet-5-5"}}
            self.assertEqual(run(arguments, finished), (0, "", ""))
            lines = record.read_text(encoding="utf-8").split("\n")
            self.assertEqual(lines[0], "\t".join(hooks.RECORD_COLUMNS))
            self.assertEqual(len(lines), 3)
            values = lines[1].split("\t")
            self.assertRegex(values[0], r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} [+-]\d{4}$")
            self.assertEqual(values[1:], ["called", "session-1", "a1", "made-up-reader", "sonnet", "max", "claude-sonnet-5-5", "yes", "max", "", "completed", "Read the files", "description, effort, model, prompt, subagent_type"])
            stop_arguments = ["record-helper-stop", "--record", str(record)]
            self.assertEqual(run(stop_arguments, {"session_id": "session-1", "agent_id": "a1", "agent_type": "made-up-reader", "effort": {"level": "max"}}), (0, "", ""))
            self.assertEqual(run(stop_arguments, {"session_id": "session-1", "agent_id": "internal", "agent_type": ""}), (0, "", ""))
            lines = record.read_text(encoding="utf-8").split("\n")
            self.assertEqual(len(lines), 4)
            self.assertEqual(lines[1].split("\t")[1:], values[1:])
            self.assertEqual(lines[2].split("\t")[1:], ["stopped", "session-1", "a1", "made-up-reader", "", "", "", "", "", "max", "", "", ""])
            # another model than the definition's: the line is written and Claude is told with exit code 2.
            other = json.loads(json.dumps(finished))
            other["tool_response"]["resolvedModel"] = "claude-sonnet-6"
            code, output, errors = run(arguments, other)
            self.assertEqual((code, output), (2, ""))
            self.assertIn("The helper `made-up-reader` started on the model `claude-sonnet-6`, but its definition names `claude-sonnet-5-5`", errors)
            lines = record.read_text(encoding="utf-8").split("\n")
            self.assertEqual(len(lines), 5)
            self.assertEqual(lines[3].split("\t")[7:9], ["claude-sonnet-6", "no"])

    def test_the_record_is_never_rewritten(self):
        with tempfile.TemporaryDirectory() as folder:
            record = Path(folder) / "record.tsv"
            record.write_text("another header\nan earlier line\n", encoding="utf-8")
            before = record.read_bytes()
            for arguments, hook_input in ((["record-helper-call", "--agents-folder", folder, "--record", str(record)], {"tool_input": {"model": "haiku"}, "tool_response": {}}), (["record-helper-stop", "--record", str(record)], {"agent_type": "Explore"})):
                code, output, errors = run(arguments, hook_input)
                self.assertEqual((code, output), (1, ""))
                self.assertIn("another header line", errors)
                self.assertEqual(record.read_bytes(), before)
            missing = Path(folder) / "no such folder" / "record.tsv"
            code, _output, errors = run(["record-helper-stop", "--record", str(missing)], {"agent_type": "Explore"})
            self.assertEqual(code, 1)
            self.assertIn("the folder of the record does not exist", errors)
            self.assertFalse(missing.parent.exists())
            # an event without a helper type writes nothing and creates no record.
            fresh = Path(folder) / "fresh.tsv"
            self.assertEqual(run(["record-helper-stop", "--record", str(fresh)], {"agent_type": ""}), (0, "", ""))
            self.assertFalse(fresh.exists())
            # earlier lines stay as they are when a line is appended.
            self.assertEqual(run(["record-helper-stop", "--record", str(fresh)], {"agent_type": "Explore", "agent_id": "one"})[0], 0)
            first = fresh.read_bytes()
            self.assertEqual(run(["record-helper-stop", "--record", str(fresh)], {"agent_type": "Explore", "agent_id": "two"})[0], 0)
            self.assertTrue(fresh.read_bytes().startswith(first))
            self.assertEqual(fresh.read_text(encoding="utf-8").count("\n"), 3)

    def test_started_as_a_program_it_reads_standard_input(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "writer.md").write_text(WRITER, encoding="utf-8")
            command = [sys.executable, "-I", "-B", str(SCRIPT), "check-helper-call", "--agents-folder", folder]
            refused = subprocess.run(command, input=json.dumps(call(subagent_type="made-up-writer", model="fable")).encode("utf-8"), capture_output=True, timeout=60)
            self.assertEqual((refused.returncode, refused.stdout), (2, b""))
            self.assertIn(b"names no effort.", refused.stderr)
            allowed = subprocess.run(command, input=json.dumps(call(subagent_type="made-up-writer", model="fable", effort="high")).encode("utf-8"), capture_output=True, timeout=60)
            self.assertEqual((allowed.returncode, allowed.stdout, allowed.stderr), (0, b"", b""))


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]])
