"""Tests of student_messages.py. Every transcript used here is a small made-up one that the test writes itself into a temporary folder; none is a real conversation.

Written by the AI (Claude Fable 5.2) on 2026-12-07.

Run, from any folder:

    python -I -B test_student_messages.py

The tests write only inside temporary folders that Python creates (in the folder named by TMPDIR, or the system's temporary place) and removes again.
"""
import contextlib
import datetime
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

specification = importlib.util.spec_from_file_location("student_messages", Path(__file__).resolve().with_name("student_messages.py"))
tool = importlib.util.module_from_spec(specification)
specification.loader.exec_module(tool)

PLUS_EIGHT = datetime.timezone(datetime.timedelta(hours=8))


def typed(text, timestamp="2026-01-02T03:04:05.000Z", **more):
    return dict({"type": "user", "timestamp": timestamp, "uuid": "u-" + timestamp, "message": {"role": "user", "content": text}}, **more)


def queued(text, timestamp="2026-01-02T05:00:00.500Z", origin_kind="human", source_uuid="q-1"):
    return {"type": "attachment", "timestamp": "2026-01-02T05:00:09.000Z", "attachment": {"type": "queued_command", "prompt": text, "source_uuid": source_uuid, "origin": {"kind": origin_kind}, "timestamp": timestamp}}


MADE_UP_RECORDS = [
    typed("First message of the  student,\nwith two lines.", "2026-01-02T03:04:05.000Z"),
    {"type": "assistant", "timestamp": "2026-01-02T03:04:09.000Z", "message": {"role": "assistant", "content": [{"type": "text", "text": "An answer of the AI that the student never typed."}]}},
    {"type": "user", "timestamp": "2026-01-02T03:05:00.000Z", "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t1", "content": "output of a tool"}]}},
    typed("<command-name>/autocompact</command-name>", "2026-01-02T04:00:00.000Z"),
    typed("a note of the application", "2026-01-02T04:00:01.000Z", isMeta=True),
    typed("text of a helper agent", "2026-01-02T04:00:02.000Z", isSidechain=True),
    {"type": "user", "timestamp": "2026-01-02T04:30:00.000Z", "message": {"role": "user", "content": [{"type": "text", "text": "Second message, given as a list"}, {"type": "text", "text": "of two text items."}]}},
    queued("A message sent while the AI was working."),
    queued("A queued text that no person typed.", origin_kind="system", source_uuid="q-2"),
    typed("Summary by the application: the student said they want words only the summary holds.", "2026-01-02T06:00:00.000Z", isCompactSummary=True),
    dict(typed("A message sent while the AI was working.", "2026-01-02T06:10:00.000Z"), uuid="q-1"),
    typed("Third message.", "2026-01-02T07:00:00.000Z"),
]


def write_transcript(folder, records=MADE_UP_RECORDS, extra_lines=()):
    path = Path(folder) / "made-up transcript.jsonl"
    with open(path, "w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record) + "\n")
        for line in extra_lines:
            handle.write(line + "\n")
    return path


def run(arguments):
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        code = tool.main(arguments)
    return code, output.getvalue()


class RecordsAreTold(unittest.TestCase):
    def test_a_typed_message(self):
        found = tool.student_text_of_record(typed("Hello"))
        self.assertEqual(found, {"kind": "message", "text": "Hello", "sent_at": "2026-01-02T03:04:05.000Z", "source_id": ""})

    def test_a_message_given_as_a_list_of_text_items(self):
        self.assertEqual(tool.student_text_of_record(MADE_UP_RECORDS[6])["text"], "Second message, given as a list\nof two text items.")

    def test_a_message_sent_during_a_turn_carries_its_own_time(self):
        found = tool.student_text_of_record(queued("During a turn"))
        self.assertEqual(found, {"kind": "message sent during a turn", "text": "During a turn", "sent_at": "2026-01-02T05:00:00.500Z", "source_id": "q-1"})

    def test_a_local_command(self):
        self.assertEqual(tool.student_text_of_record(MADE_UP_RECORDS[3])["kind"], "local command")

    def test_what_the_student_did_not_type_is_left_out(self):
        for index in (1, 2, 4, 5, 8, 9):
            self.assertIsNone(tool.student_text_of_record(MADE_UP_RECORDS[index]), msg=f"record {index}")
        for other in (None, "text", 5, {}, {"type": "user"}, {"type": "user", "message": {"role": "assistant", "content": "x"}}, {"type": "user", "message": {"role": "user", "content": ""}}, {"type": "attachment"}, {"type": "attachment", "attachment": {"type": "queued_command", "origin": {"kind": "human"}}}):
            self.assertIsNone(tool.student_text_of_record(other), msg=repr(other))

    def test_returned_plan_feedback_in_tool_result_is_extracted_without_boilerplate(self):
        rec = {
            "type": "user",
            "timestamp": "2026-01-02T08:00:00.000Z",
            "message": {
                "role": "user",
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": "plan-1",
                        "is_error": True,
                        "content": "The user doesn't want to proceed with this tool use. The tool use was rejected (eg. if it was a file edit, the new_string was NOT written to the file). To tell you how to proceed, the user said:\nClarify the locked test set boundary.",
                    }
                ],
            },
        }
        found = tool.student_text_of_record(rec)
        self.assertEqual(
            found,
            {
                "kind": tool.KIND_RETURNED_PLAN_OR_FEEDBACK,
                "text": "Clarify the locked test set boundary.",
                "sent_at": "2026-01-02T08:00:00.000Z",
                "source_id": "",
            },
        )
        # Ordinary non-error Read output containing the marker text mid-file must still be ignored
        file_read_rec = {
            "type": "user",
            "timestamp": "2026-01-02T08:01:00.000Z",
            "message": {
                "role": "user",
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": "read-1",
                        "content": "1: # source code\n2: MARKER = 'To tell you how to proceed, the user said:\\n'\n",
                    }
                ],
            },
        }
        self.assertIsNone(tool.student_text_of_record(file_read_rec))
        # Rejection without student feedback text must return None
        bare_reject = {
            "type": "user",
            "timestamp": "2026-01-02T08:02:00.000Z",
            "message": {
                "role": "user",
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": "rej-1",
                        "is_error": True,
                        "content": "The user doesn't want to proceed with this tool use. STOP what you are doing.",
                    }
                ],
            },
        }
        self.assertIsNone(tool.student_text_of_record(bare_reject))

    def test_question_dialog_answers_structured_and_text_fallback(self):
        structured_rec = {
            "type": "user",
            "timestamp": "2026-01-02T09:00:00.000Z",
            "toolUseResult": {
                "questions": [{"question": "AI question prompt one?"}, {"question": "AI question prompt two?"}],
                "answers": {
                    "AI question prompt one?": 'Pick the "look for another source" route.',
                    "AI question prompt two?": "Keep calculations reproducible.",
                },
                "annotations": {
                    "AI question prompt one?": {"notes": "Open in built-in browser if needed."}
                },
            },
            "message": {
                "role": "user",
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": "ask-1",
                        "content": 'User has answered your questions: "AI question prompt one?"="Pick the "look for another source" route.", "AI question prompt two?"="Keep calculations reproducible.". You can now continue with the user\'s answers in mind.',
                    }
                ],
            },
        }
        found = tool.student_text_of_record(structured_rec)
        self.assertEqual(found["kind"], tool.KIND_QUESTION_DIALOG)
        self.assertIn('Pick the "look for another source" route.', found["text"])
        self.assertIn("Keep calculations reproducible.", found["text"])
        self.assertIn("Open in built-in browser if needed.", found["text"])
        self.assertNotIn("AI question prompt one?", found["text"])

        # Fallback parsing when toolUseResult is absent (still preserves internal quotes and excludes AI prompt)
        fallback_rec = {
            "type": "user",
            "timestamp": "2026-01-02T09:05:00.000Z",
            "message": {
                "role": "user",
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": "ask-2",
                        "content": 'User has answered your questions: "Which option?"="Use "Option B" here.", "Next choice?"="Keep it simple.". You can now continue with the user\'s answers in mind.',
                    }
                ],
            },
        }
        found_fb = tool.student_text_of_record(fallback_rec)
        self.assertEqual(found_fb["kind"], tool.KIND_QUESTION_DIALOG)
        self.assertEqual(found_fb["text"], 'Use "Option B" here.\nKeep it simple.')
        self.assertNotIn("Which option?", found_fb["text"])


class SmallFunctions(unittest.TestCase):
    def test_local_time_text(self):
        self.assertEqual(tool.local_time_text("2026-12-07T03:04:55.527Z", PLUS_EIGHT), "2026-12-07 11:04:55 +0800")
        self.assertEqual(tool.local_time_text("2026-12-06T23:30:00+00:00", PLUS_EIGHT), "2026-12-07 07:30:00 +0800")
        self.assertEqual(tool.local_time_text("", PLUS_EIGHT), "no time in record")
        self.assertEqual(tool.local_time_text("yesterday", PLUS_EIGHT), "time not readable")
        self.assertEqual(tool.local_time_text("2026-12-07T03:04:55", PLUS_EIGHT), "time not readable")

    def test_one_space(self):
        self.assertEqual(tool.one_space("  a \n\n b\t c  "), "a b c")

    def test_passages_in_curly_marks(self):
        self.assertEqual(tool.passages_in_curly_marks("He wrote “one  two” and\n“three\nfour”, not \"five\"."), ["one two", "three four"])
        self.assertEqual(tool.passages_in_curly_marks("no marks here"), [])


class ListCommand(unittest.TestCase):
    def test_messages_in_order_with_kinds_and_counts(self):
        with tempfile.TemporaryDirectory() as folder:
            path = write_transcript(folder, extra_lines=["this line is no JSON"])
            code, output = run(["list", str(path), "--first", "10", "--cut", "30"])
        self.assertEqual(code, 0)
        headers = [line for line in output.splitlines() if line.startswith("=== student text")]
        self.assertEqual(len(headers), 4)
        self.assertIn("student text 1 | message | sent ", headers[0])
        self.assertIn("| 46 characters | first 30 shown", headers[0])
        self.assertIn("student text 3 | message sent during a turn | sent ", headers[2])
        self.assertIn("First message of the  student,", output)
        self.assertNotIn("with two lines", output)
        self.assertNotIn("Summary by the application", output)
        self.assertNotIn("An answer of the AI", output)
        self.assertNotIn("no person typed", output)
        self.assertEqual(output.count("A message sent while the AI wa"), 1)
        self.assertIn("lines_read\t13\n", output)
        self.assertIn("student_texts_matching\t4\n", output)

    def test_last_contains_and_local_commands(self):
        with tempfile.TemporaryDirectory() as folder:
            path = write_transcript(folder)
            code, output = run(["list", str(path), "--last", "1"])
            self.assertEqual(code, 0)
            self.assertEqual(output.count("=== student text"), 1)
            self.assertIn("=== student text 4 | message | sent ", output)
            self.assertIn("Third message.", output)
            code, output = run(["list", str(path), "--first", "5", "--contains", "while the AI"])
            self.assertIn("student_texts_matching\t1\n", output)
            code, output = run(["list", str(path), "--first", "9", "--with-local-commands"])
            self.assertIn("student_texts_matching\t5\n", output)
            self.assertIn("| local command | sent ", output)

    def test_a_line_longer_than_the_limit_is_skipped_and_counted(self):
        with tempfile.TemporaryDirectory() as folder:
            path = write_transcript(folder, records=[typed("x" * 300), typed("Short one.")])
            kept = tool.LONGEST_LINE_READ_IN_CHARACTERS
            tool.LONGEST_LINE_READ_IN_CHARACTERS = 200
            try:
                code, output = run(["list", str(path), "--first", "5"])
            finally:
                tool.LONGEST_LINE_READ_IN_CHARACTERS = kept
        self.assertEqual(code, 0)
        self.assertIn("lines_skipped_as_too_long\t1\n", output)
        self.assertIn("student_texts_matching\t1\n", output)
        self.assertIn("Short one.", output)


class CheckQuotesCommand(unittest.TestCase):
    def check(self, text, other_text=None, records=MADE_UP_RECORDS):
        with tempfile.TemporaryDirectory() as folder:
            path = write_transcript(folder, records=records)
            text_path = Path(folder) / "entry.txt"
            text_path.write_text(text, encoding="utf-8")
            arguments = ["check-quotes", "--transcript", str(path)]
            if other_text is not None:
                other_path = Path(folder) / "other.md"
                other_path.write_text(other_text, encoding="utf-8")
                arguments += ["--other-source", str(other_path)]
            return run(arguments + [str(text_path)])

    def test_passages_of_messages_are_found_whatever_their_white_space(self):
        code, output = self.check("The student wrote “First message of the student, with two lines.” and later “sent while the AI was working”.")
        self.assertEqual(code, 0)
        self.assertIn("passages_checked\t2\n", output)
        self.assertIn("passages_found_in_no_source_or_files_with_unequal_marks\t0\n", output)

    def test_a_changed_word_is_not_found(self):
        code, output = self.check("The student wrote “First message of the pupil”.")
        self.assertEqual(code, 1)
        self.assertIn("in_student_messages=no\tin_other_source=no", output)

    def test_words_that_only_the_summary_or_the_AI_or_a_command_holds_are_not_found(self):
        for passage in ("words only the summary holds", "An answer of the AI", "no person typed", "/autocompact", "output of a tool"):
            code, output = self.check(f"Quoted: “{passage}”.")
            self.assertEqual(code, 1, msg=passage)

    def test_a_passage_may_not_run_across_two_messages(self):
        code, _ = self.check("Quoted: “of two text items. A message sent while”.")
        self.assertEqual(code, 1)

    def test_the_other_source_counts(self):
        code, output = self.check("Earlier goal: “model the relation”.", other_text="The goal is to model the\nrelation between prices.")
        self.assertEqual(code, 0)
        self.assertIn("in_student_messages=no\tin_other_source=yes", output)

    def test_unequal_marks_fail(self):
        code, output = self.check("An opening mark “ without its closing mark, and “Third message.”")
        self.assertEqual(code, 1)
        self.assertIn("unequal_counts_of_opening_and_closing_marks\tentry.txt\t2\t1", output)

    def test_too_much_text_stops_the_check(self):
        kept = tool.MOST_CHARACTERS_OF_TYPED_TEXT_KEPT
        tool.MOST_CHARACTERS_OF_TYPED_TEXT_KEPT = 50
        try:
            code, output = self.check("Quoted: “Third message.”")
        finally:
            tool.MOST_CHARACTERS_OF_TYPED_TEXT_KEPT = kept
        self.assertEqual(code, 2)
        self.assertIn("stopped\t", output)

    def test_a_file_that_is_too_large_stops_the_check(self):
        kept = tool.MOST_BYTES_OF_A_FILE_READ
        tool.MOST_BYTES_OF_A_FILE_READ = 10
        try:
            code, output = self.check("Quoted: “Third message.”")
        finally:
            tool.MOST_BYTES_OF_A_FILE_READ = kept
        self.assertEqual(code, 2)
        self.assertIn("stopped\tthis file is larger than the check reads\tentry.txt", output)

    def test_quotes_from_returned_plan_and_question_dialog_are_found_while_ai_prompts_are_not(self):
        extra = list(MADE_UP_RECORDS) + [
            {
                "type": "user",
                "timestamp": "2026-01-02T08:00:00.000Z",
                "message": {
                    "role": "user",
                    "content": [
                        {
                            "type": "tool_result",
                            "tool_use_id": "plan-9",
                            "is_error": True,
                            "content": "The user doesn't want to proceed with this tool use. To tell you how to proceed, the user said:\nPlease clarify the placebo range.",
                        }
                    ],
                },
            },
            {
                "type": "user",
                "timestamp": "2026-01-02T09:00:00.000Z",
                "toolUseResult": {
                    "answers": {"Should we keep Tiingo?": 'Use the "look for another price source" option.'}
                },
                "message": {
                    "role": "user",
                    "content": [
                        {
                            "type": "tool_result",
                            "tool_use_id": "ask-9",
                            "content": 'User has answered your questions: "Should we keep Tiingo?"="Use the "look for another price source" option.". You can now continue with the user\'s answers in mind.',
                        }
                    ],
                },
            },
        ]
        code, _ = self.check('Returned plan: “Please clarify the placebo range.” Dialog: “Use the "look for another price source" option.”', records=extra)
        self.assertEqual(code, 0)
        # AI question prompt and boilerplate must NOT pass check-quotes
        code_ai_q, _ = self.check("Prompt: “Should we keep Tiingo?”", records=extra)
        self.assertEqual(code_ai_q, 1)
        code_boiler, _ = self.check("Boilerplate: “The user doesn't want to proceed with this tool use.”", records=extra)
        self.assertEqual(code_boiler, 1)


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]])
