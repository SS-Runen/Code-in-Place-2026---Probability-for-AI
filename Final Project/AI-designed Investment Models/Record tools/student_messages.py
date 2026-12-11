"""Reads what the student typed in one Claude Code session transcript (.jsonl): lists the messages (including returned-plan feedback and question-dialog answers stored in tool_result records) with the time each was sent, and checks that passages quoted in a text stand word for word in those messages.

Written by the AI (Claude Fable 5.2) on 2026-12-07; extended on 2026-12-11 (Gemini 4 Neon in Antigravity, per Version 4 Section 19 Step 1) to read student words inside returned-plan / rejected-tool feedback and question-dialog tool_result records while continuing to ignore ordinary tool outputs. Finding a message's send time and comparing a quotation with its source are rote steps, so a program does them by fixed steps. The program writes no file.

What counts as typed by the student, by the kind of transcript record:
- "message": a record of type "user" that holds text and no tool result, and that is not marked isMeta, isSidechain or isCompactSummary;
- "message sent during a turn": a record of type "attachment" whose attachment has the type "queued_command" and the origin kind "human" (this is how the transcript keeps a message that arrives while the AI is still working); its time is the attachment's own time stamp;
- "feedback on returned plan or tool": a non-meta, non-sidechain, non-compact-summary record of type "user" holding a tool_result with student feedback typed when returning a plan or rejecting a tool call (extracting only the student's feedback text, never the application's boilerplate);
- "answer in question dialog": a non-meta, non-sidechain, non-compact-summary record of type "user" holding a tool_result from a question dialog (extracting only the student's answer text from structured toolUseResult.answers / annotations.notes or the dialog's formatted answer string, never the AI's question prompt);
- "local command": a record of type "user" whose text holds "<command-name>" (a command such as /autocompact that the student ran in the application; it is not a message to the AI).
Not counted: ordinary tool results (outputs or errors of tools without student feedback or dialog answers), and the summary that the application writes when a long conversation is shortened (isCompactSummary). That summary is text of the AI, also where it repeats the student's words, so a quotation must not be checked against it.

Usage:

    python -I -B student_messages.py list <transcript.jsonl> [--last N] [--first N] [--cut CHARS] [--contains TEXT] [--with-local-commands]
        prints each message: its number, kind, send time in this computer's local time with the UTC offset, its number of characters, and its first CHARS characters (default 1500).

    python -I -B student_messages.py check-quotes --transcript <transcript.jsonl> [--other-source <file>] <text file> [<text file> ...]
        for every passage between the curly quotation marks “ and ” in the text files, prints whether it stands word for word in the student's messages (local commands left out) or in the other source. Runs of spaces and line breaks count as one space on both sides.
        Exit code 0: every passage was found. 1: at least one passage was found in no source, or a file has unequal numbers of opening and closing marks. 2: stopped (a source is larger than this check reads).

Printed output: data lines and, last, lines with counts.

Memory: the transcript is read line by line; a line longer than LONGEST_LINE_READ_IN_CHARACTERS is skipped and counted. "list" keeps at most N messages, each cut to CHARS characters. "check-quotes" keeps at most MOST_CHARACTERS_OF_TYPED_TEXT_KEPT characters of messages and reads no other source or text file larger than MOST_BYTES_OF_A_FILE_READ.
"""
import argparse
import collections
import datetime
import json
import re
import sys
from pathlib import Path

LONGEST_LINE_READ_IN_CHARACTERS = 50_000_000
MOST_CHARACTERS_OF_TYPED_TEXT_KEPT = 5_000_000
MOST_BYTES_OF_A_FILE_READ = 5_000_000
MOST_QUEUED_MESSAGE_IDS_KEPT = 100_000
CLOCK_FORMAT = "%Y-%m-%d %H:%M:%S %z"
PASSAGE_PATTERN = re.compile("“([^“”]*)”")
KIND_MESSAGE = "message"
KIND_DURING_A_TURN = "message sent during a turn"
KIND_LOCAL_COMMAND = "local command"
KIND_RETURNED_PLAN_OR_FEEDBACK = "feedback on returned plan or tool"
KIND_QUESTION_DIALOG = "answer in question dialog"

DIALOG_ANSWER_PREFIX = "User has answered your questions: "
DIALOG_ANSWER_SUFFIX = ". You can now continue with the user's answers in mind."
REJECTION_PREAMBLES = (
    "The user doesn't want to proceed with this tool use.",
    "The user rejected",
    "User rejected",
)
REJECTION_FEEDBACK_MARKERS = (
    "To tell you how to proceed, the user said:\n",
    "with the following feedback:\n",
    "and gave the following feedback:\n",
    "The user said:\n",
)


def _text_of_tool_result_content(content):
    """Returns plain text extracted from a tool_result item's content field (string or list of text blocks). Pure function."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for piece in content:
            if isinstance(piece, dict) and piece.get("type") == "text" and isinstance(piece.get("text"), str):
                parts.append(piece["text"])
        return "\n".join(parts)
    return ""


def _extract_dialog_answers_from_text(raw_text):
    """Extracts only the student's answer values from a Claude Code question-dialog tool_result text starting with DIALOG_ANSWER_PREFIX, never the AI's question strings. Handles internal unescaped double quotes inside answers. Pure function."""
    if not raw_text.startswith(DIALOG_ANSWER_PREFIX):
        return []
    body = raw_text[len(DIALOG_ANSWER_PREFIX):]
    if body.endswith(DIALOG_ANSWER_SUFFIX):
        body = body[: -len(DIALOG_ANSWER_SUFFIX)]
    body = body.strip()
    if not body:
        return []
    sep_positions = [match.start() for match in re.finditer(r'"="', body)]
    if not sep_positions:
        return []
    answers = []
    for idx, sep_pos in enumerate(sep_positions):
        ans_start = sep_pos + 3
        if idx + 1 < len(sep_positions):
            next_sep = sep_positions[idx + 1]
            # The boundary between this answer and the next question is the last '", "' before the next '"="'
            boundary = body.rfind('", "', ans_start, next_sep)
            if boundary == -1:
                ans_text = body[ans_start:next_sep]
            else:
                ans_text = body[ans_start:boundary]
        else:
            ans_text = body[ans_start:]
            if ans_text.endswith('"'):
                ans_text = ans_text[:-1]
        ans_text = ans_text.strip()
        if ans_text:
            answers.append(ans_text)
    return answers


def _extract_tool_result_student_text(record, tool_result_items):
    """Returns (kind, text) if a user record with tool_result items contains student feedback on a returned plan/rejected tool or student answers in a question dialog; returns None for ordinary tool outputs. Pure function."""
    tool_use_result = record.get("toolUseResult")
    if isinstance(tool_use_result, dict):
        answers_map = tool_use_result.get("answers")
        annotations_map = tool_use_result.get("annotations")
        if isinstance(answers_map, dict) and answers_map:
            dialog_parts = []
            for value in answers_map.values():
                if isinstance(value, str) and value.strip():
                    dialog_parts.append(value.strip())
            if isinstance(annotations_map, dict):
                for note_obj in annotations_map.values():
                    if isinstance(note_obj, dict):
                        note_text = note_obj.get("notes")
                        if isinstance(note_text, str) and note_text.strip() and note_text.strip() not in dialog_parts:
                            dialog_parts.append(note_text.strip())
            if dialog_parts:
                return KIND_QUESTION_DIALOG, "\n".join(dialog_parts)
        for feedback_key in ("userFeedback", "feedback"):
            fb = tool_use_result.get(feedback_key)
            if isinstance(fb, str) and fb.strip():
                return KIND_RETURNED_PLAN_OR_FEEDBACK, fb.strip()

    dialog_parts = []
    feedback_parts = []
    for item in tool_result_items:
        raw_text = _text_of_tool_result_content(item.get("content"))
        if not raw_text:
            continue
        if raw_text.startswith(DIALOG_ANSWER_PREFIX):
            dialog_parts.extend(_extract_dialog_answers_from_text(raw_text))
            continue
        is_rejection = item.get("is_error") is True or raw_text.startswith(REJECTION_PREAMBLES)
        if is_rejection:
            for marker in REJECTION_FEEDBACK_MARKERS:
                pos = raw_text.find(marker)
                if pos != -1:
                    extracted = raw_text[pos + len(marker):].strip()
                    if extracted:
                        feedback_parts.append(extracted)
                    break

    if dialog_parts:
        return KIND_QUESTION_DIALOG, "\n".join(dialog_parts)
    if feedback_parts:
        return KIND_RETURNED_PLAN_OR_FEEDBACK, "\n".join(feedback_parts)
    return None


def student_text_of_record(record):
    """Returns {"kind", "text", "sent_at", "source_id"} for a transcript record that holds text typed by the student, or None for any other record. "sent_at" is the transcript's own time stamp text (UTC), "" when the record has none. "source_id" is the identifier under which a message sent during a turn may appear a second time, "" otherwise. Pure function."""
    if not isinstance(record, dict):
        return None
    if record.get("type") == "attachment":
        attachment = record.get("attachment")
        if not isinstance(attachment, dict) or attachment.get("type") != "queued_command":
            return None
        origin = attachment.get("origin")
        if not isinstance(origin, dict) or origin.get("kind") != "human":
            return None
        prompt = attachment.get("prompt")
        if not isinstance(prompt, str) or not prompt:
            return None
        sent_at = attachment.get("timestamp") or record.get("timestamp") or ""
        source_id = attachment.get("source_uuid") if isinstance(attachment.get("source_uuid"), str) else ""
        return {"kind": KIND_DURING_A_TURN, "text": prompt, "sent_at": sent_at if isinstance(sent_at, str) else "", "source_id": source_id}
    if record.get("type") != "user":
        return None
    if record.get("isMeta") or record.get("isSidechain") or record.get("isCompactSummary"):
        return None
    message = record.get("message")
    if not isinstance(message, dict) or message.get("role") != "user":
        return None
    content = message.get("content")
    sent_at = record.get("timestamp") if isinstance(record.get("timestamp"), str) else ""
    text = None
    if isinstance(content, str):
        text = content
    elif isinstance(content, list):
        tool_result_items = [item for item in content if isinstance(item, dict) and item.get("type") == "tool_result"]
        if tool_result_items:
            extracted = _extract_tool_result_student_text(record, tool_result_items)
            if extracted is None:
                return None
            extracted_kind, extracted_text = extracted
            return {"kind": extracted_kind, "text": extracted_text, "sent_at": sent_at, "source_id": ""}
        parts = []
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text" and isinstance(item.get("text"), str):
                parts.append(item["text"])
        if parts:
            text = "\n".join(parts)
    if not text:
        return None
    kind = KIND_LOCAL_COMMAND if "<command-name>" in text else KIND_MESSAGE
    return {"kind": kind, "text": text, "sent_at": sent_at, "source_id": ""}


def local_time_text(timestamp_text, zone=None):
    """Turns a time stamp of the transcript (ISO form, "Z" for UTC) into the time of `zone` (default: this computer's local zone), written with its UTC offset. Returns "no time in record" for an empty text and "time not readable" for a text that is no time stamp. Pure function when a zone is given."""
    if not timestamp_text:
        return "no time in record"
    try:
        moment = datetime.datetime.fromisoformat(timestamp_text.replace("Z", "+00:00"))
    except ValueError:
        return "time not readable"
    if moment.tzinfo is None:
        return "time not readable"
    return moment.astimezone(zone).strftime(CLOCK_FORMAT)


def one_space(text):
    """Returns the text with every run of spaces, tabs and line breaks as one space, and none at the ends. Pure function."""
    return " ".join(text.split())


def passages_in_curly_marks(text):
    """Returns the passages between “ and ” in the order of the text, each with runs of white space as one space. Pure function."""
    return [one_space(match.group(1)) for match in PASSAGE_PATTERN.finditer(text)]


def student_texts_of_transcript(path, counts):
    """Yields the dictionaries of student_text_of_record for the records of a transcript, in the order of the file. A message sent during a turn that the transcript holds a second time as a record of type "user" under the same identifier is yielded once. Adds to counts["lines_read"] and counts["lines_skipped_as_too_long"]."""
    queued_ids = set()
    with open(path, "r", encoding="utf-8", errors="replace") as handle:
        while True:
            line = handle.readline(LONGEST_LINE_READ_IN_CHARACTERS)
            if not line:
                return
            counts["lines_read"] += 1
            if not line.endswith("\n") and len(line) >= LONGEST_LINE_READ_IN_CHARACTERS:
                counts["lines_skipped_as_too_long"] += 1
                while True:
                    rest = handle.readline(LONGEST_LINE_READ_IN_CHARACTERS)
                    if not rest or rest.endswith("\n"):
                        break
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            found = student_text_of_record(record)
            if found is None:
                continue
            if found["kind"] == KIND_DURING_A_TURN:
                if found["source_id"] and len(queued_ids) < MOST_QUEUED_MESSAGE_IDS_KEPT:
                    queued_ids.add(found["source_id"])
            elif isinstance(record.get("uuid"), str) and record["uuid"] in queued_ids:
                continue
            yield found


def run_list(arguments):
    counts = {"lines_read": 0, "lines_skipped_as_too_long": 0}
    kept_last = collections.deque(maxlen=arguments.last if arguments.last > 0 else 1)
    count_matching = 0
    printed_first = 0

    def show(number, found_kind, sent_at, length, shown_text):
        print(f"=== student text {number} | {found_kind} | sent {local_time_text(sent_at)} | {length} characters | first {arguments.cut} shown ===")
        print(shown_text)

    for found in student_texts_of_transcript(arguments.transcript, counts):
        if found["kind"] == KIND_LOCAL_COMMAND and not arguments.with_local_commands:
            continue
        if arguments.contains and arguments.contains not in found["text"]:
            continue
        count_matching += 1
        entry = (count_matching, found["kind"], found["sent_at"], len(found["text"]), found["text"][: arguments.cut])
        if arguments.first > 0 and printed_first < arguments.first:
            printed_first += 1
            show(*entry)
        if arguments.last > 0:
            kept_last.append(entry)
    if arguments.last > 0:
        for entry in kept_last:
            show(*entry)
    print(f"lines_read\t{counts['lines_read']}")
    print(f"lines_skipped_as_too_long\t{counts['lines_skipped_as_too_long']}")
    print(f"student_texts_matching\t{count_matching}")
    return 0


def run_check_quotes(arguments):
    counts = {"lines_read": 0, "lines_skipped_as_too_long": 0}
    parts = []
    kept = 0
    for found in student_texts_of_transcript(arguments.transcript, counts):
        if found["kind"] == KIND_LOCAL_COMMAND:
            continue
        text = one_space(found["text"])
        if kept + len(text) > MOST_CHARACTERS_OF_TYPED_TEXT_KEPT:
            print("stopped\tthe student's messages hold more text than this check keeps")
            return 2
        kept += len(text)
        parts.append(text)
    typed = "\n@@next message@@\n".join(parts)

    other = ""
    paths_to_read = list(arguments.text_files) + ([arguments.other_source] if arguments.other_source else [])
    for path in paths_to_read:
        if Path(path).stat().st_size > MOST_BYTES_OF_A_FILE_READ:
            print(f"stopped\tthis file is larger than the check reads\t{Path(path).name}")
            return 2
    if arguments.other_source:
        other = one_space(Path(arguments.other_source).read_text(encoding="utf-8"))

    count = 0
    count_not_passed = 0
    for text_file in arguments.text_files:
        text = Path(text_file).read_text(encoding="utf-8")
        if text.count("“") != text.count("”"):
            count_not_passed += 1
            print(f"unequal_counts_of_opening_and_closing_marks\t{Path(text_file).name}\t{text.count('“')}\t{text.count('”')}")
        for passage in passages_in_curly_marks(text):
            count += 1
            in_typed = passage in typed
            in_other = bool(other) and passage in other
            if not in_typed and not in_other:
                count_not_passed += 1
            print(f"{Path(text_file).name}\tin_student_messages={'yes' if in_typed else 'no'}\tin_other_source={'yes' if in_other else 'no'}\t{passage[:90]}")
    print(f"student_messages_read\t{len(parts)}")
    print(f"lines_skipped_as_too_long\t{counts['lines_skipped_as_too_long']}")
    print(f"passages_checked\t{count}")
    print(f"passages_found_in_no_source_or_files_with_unequal_marks\t{count_not_passed}")
    return 0 if count_not_passed == 0 else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description="Lists what the student typed in a session transcript, or checks quoted passages against it. Writes no file.")
    commands = parser.add_subparsers(dest="command", required=True)
    list_parser = commands.add_parser("list")
    list_parser.add_argument("transcript")
    list_parser.add_argument("--last", type=int, default=0)
    list_parser.add_argument("--first", type=int, default=0)
    list_parser.add_argument("--cut", type=int, default=1500)
    list_parser.add_argument("--contains", default="")
    list_parser.add_argument("--with-local-commands", action="store_true")
    check_parser = commands.add_parser("check-quotes")
    check_parser.add_argument("--transcript", required=True)
    check_parser.add_argument("--other-source")
    check_parser.add_argument("text_files", nargs="+")
    arguments = parser.parse_args(argv)
    if arguments.command == "list":
        return run_list(arguments)
    return run_check_quotes(arguments)


if __name__ == "__main__":
    sys.exit(main())
