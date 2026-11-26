#!/usr/bin/env python3
"""Write word-for-word copies of what was said in a Claude Code session, for the detailed log.

Written by the AI (Claude Fable 5.2) on 2026-11-25 for the variant "AI-designed Investment Models".

Why it exists: the detailed log quotes the student and describes what the AI proposed. A reviewer
must be able to compare the log with the exact words, and with the order in which the AI showed its
options. This script copies three things out of the session transcript without retyping them:

  1. every message of the student (typed messages, answers to the AI's questions, and the messages
     given when a plan was not approved), with the local time;
  2. every set of questions the AI asked through the question dialog, with the options in the order shown;
  3. the text of a plan file at each moment the AI handed it over for approval.

Run (from any folder; -I keeps Python from loading code out of the current folder):

    python -I -B extract_log_evidence.py --transcript SESSION.jsonl --out-dir "../Log evidence" \
        --plan-path /path/to/the/plan.md --utc-offset-hours 8 --label "2026-11-25"

Reads: the transcript, one JSON object per line. A line longer than --max-line-bytes is counted and
skipped; such lines hold images or large tool results, not typed messages.
Writes: files in --out-dir. A file that already exists with other content is replaced only when the
person who runs the script passes --overwrite. Nothing is ever deleted.
Prints: labels and data only (counts, file names, sizes, SHA-256).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Iterator

DEFAULT_MAX_LINE_BYTES = 6_000_000
MAX_KEPT_ITEMS = 5_000

SYSTEM_TEXT_PREFIXES = (
    "<system-reminder>",
    "[SYSTEM NOTIFICATION",
    "<task-notification>",
    "Base directory for this skill",
    "Called the ",
    "Result of calling",
    "[Request interrupted",
    "<local-command",
    "<command-name>",
)
NOT_APPROVED_MARK = "To tell you how to proceed, the user said:\n"
ANSWERS_MARKS = ("Your questions have been answered:", "The user answered:")  # the app used the first wording until about 13:00 on 2026-11-25 and the second in the afternoon
APPROVED_MARK = "User has approved your plan."
APPROVED_PLAN_MARK = "## Approved Plan:\n"
SUCCESS_MARKS = ("has been updated successfully", "File created successfully")


def local_time_text(timestamp_utc: str, offset_hours: float) -> str:
    """Turn '2026-11-25T04:35:15.302Z' into local 'YYYY-MM-DD HH:MM:SS' for the given offset from UTC."""
    moment = dt.datetime.fromisoformat(timestamp_utc.replace("Z", "+00:00"))
    local = moment.astimezone(dt.timezone(dt.timedelta(hours=offset_hours)))
    return local.strftime("%Y-%m-%d %H:%M:%S")


def read_bounded_lines(path: Path, max_line_bytes: int) -> Iterator[tuple[int, bytes | None]]:
    """Yield (line number, line) for each line of the file; the line is None when it is longer than the limit.

    A long line is never held in memory: its rest is read and dropped in pieces of the limit's size.
    """
    with open(path, "rb") as handle:
        line_number = 0
        while True:
            piece = handle.readline(max_line_bytes + 1)
            if not piece:
                return
            line_number += 1
            if len(piece) > max_line_bytes and not piece.endswith(b"\n"):
                while True:
                    rest = handle.readline(max_line_bytes + 1)
                    if not rest or rest.endswith(b"\n"):
                        break
                yield line_number, None
            else:
                yield line_number, piece


def text_parts_of_tool_result(part: dict) -> list[str]:
    """Return the text pieces of one tool_result part of a transcript entry."""
    inner = part.get("content")
    if isinstance(inner, str):
        return [inner]
    if isinstance(inner, list):
        return [piece.get("text", "") for piece in inner if isinstance(piece, dict) and piece.get("type") == "text"]
    return []


def student_inputs(entry: dict) -> list[dict]:
    """Return what the student said in one transcript entry, as items {kind, text}.

    Kinds: 'typed message'; 'answers to the AI's questions'; 'message given when a plan was not approved';
    'approval of a plan'. Text that the app or a tool wrote (reminders, notices, tool output) is left out.
    """
    # A message that the student sent while the AI was working is stored as an attachment of the kind "queued_command",
    # not as a "user" entry (added 2026-11-26 at 07:32, after such a message was missing from a copy). Notices of
    # background tasks are stored the same way and are not the student's words.
    if entry.get("type") == "attachment":
        attachment = entry.get("attachment", {})
        prompt = attachment.get("prompt") if isinstance(attachment, dict) else None
        if isinstance(attachment, dict) and attachment.get("type") == "queued_command" and isinstance(prompt, str) and prompt.strip() and not prompt.lstrip().startswith("<"):
            return [{"kind": "typed message, sent while the AI was working", "text": prompt}]
        return []
    if entry.get("type") != "user":
        return []
    # A summary that the app wrote when it shortened the conversation, and notes of the app, are stored
    # as "user" entries but are not the student's words.
    if entry.get("isCompactSummary") or entry.get("isMeta"):
        return []
    content = entry.get("message", {}).get("content")
    items: list[dict] = []
    if isinstance(content, str):
        parts: list = [{"type": "text", "text": content}]
    elif isinstance(content, list):
        parts = content
    else:
        return []
    for part in parts:
        if not isinstance(part, dict):
            continue
        if part.get("type") == "text":
            text = part.get("text", "")
            if text.strip() and not text.lstrip().startswith(SYSTEM_TEXT_PREFIXES):
                items.append({"kind": "typed message", "text": text})
        elif part.get("type") == "tool_result":
            for text in text_parts_of_tool_result(part):
                if NOT_APPROVED_MARK in text:
                    items.append({"kind": "message given when a plan was not approved", "text": text.split(NOT_APPROVED_MARK, 1)[1]})
                elif text.startswith(ANSWERS_MARKS):
                    items.append({"kind": "answers to the AI's questions", "text": text})
                elif text.startswith(APPROVED_MARK):
                    items.append({"kind": "approval of a plan", "text": APPROVED_MARK, "approved_plan": text.split(APPROVED_PLAN_MARK, 1)[1] if APPROVED_PLAN_MARK in text else ""})
    return items


def assistant_tool_uses(entry: dict) -> list[dict]:
    """Return the tool calls of one assistant entry of the transcript."""
    if entry.get("type") != "assistant":
        return []
    content = entry.get("message", {}).get("content")
    if not isinstance(content, list):
        return []
    return [part for part in content if isinstance(part, dict) and part.get("type") == "tool_use"]


def successful_tool_ids(entry: dict) -> set[str]:
    """Return the ids of file-writing tool calls that this user entry reports as successful."""
    if entry.get("type") != "user":
        return set()
    content = entry.get("message", {}).get("content")
    if not isinstance(content, list):
        return set()
    found: set[str] = set()
    for part in content:
        if isinstance(part, dict) and part.get("type") == "tool_result":
            if any(mark in text for text in text_parts_of_tool_result(part) for mark in SUCCESS_MARKS):
                found.add(part.get("tool_use_id", ""))
    return found


def apply_plan_operation(text: str, tool_name: str, tool_input: dict) -> str:
    """Return the plan text after one successful Write or Edit call. Raises ValueError if an Edit does not fit."""
    if tool_name == "Write":
        return tool_input.get("content", "")
    old, new = tool_input.get("old_string", ""), tool_input.get("new_string", "")
    if old not in text:
        raise ValueError("an Edit's old text is not in the replayed plan")
    return text.replace(old, new) if tool_input.get("replace_all") else text.replace(old, new, 1)


def strip_paste_ids(text: str) -> tuple[str, int]:
    """Remove the random ids that the app puts into the tags around pasted text. Returns (text, number of tags changed)."""
    cleaned, count = re.subn(r'<(/?)pasted_content id="[^"]*">', r"<\1pasted_content>", text)
    return cleaned, count


def read_secrets(folder: Path | None) -> list[tuple[str, str]]:
    """Return (file name, secret text) for the keys kept in the folder: every word of 12 or more characters
    without a space in its text files (at most 20 files of at most 4096 bytes are read)."""
    if folder is None or not folder.is_dir():
        return []
    found: list[tuple[str, str]] = []
    for path in sorted(folder.glob("*.txt"))[:20]:
        if path.name.lower().startswith("read me"):
            continue
        with open(path, "rb") as handle:
            raw = handle.read(4096)
        for word in raw.decode("utf-8", errors="replace").split():
            if len(word) >= 12:
                found.append((path.name, word))
    return found


def remove_secrets(text: str, secrets: list[tuple[str, str]]) -> tuple[str, int]:
    """Replace each secret in the text by a note that names the file that holds it. Returns (text, replacements)."""
    count = 0
    for file_name, secret in secrets:
        pieces = text.split(secret)
        count += len(pieces) - 1
        text = f"[key removed by the script; it is kept in the file \"{file_name}\"]".join(pieces)
    return text, count


def fenced(text: str) -> str:
    """Wrap text in a fence of tildes that is longer than any run of tildes inside it."""
    longest = max((len(run) for run in re.findall(r"~+", text)), default=0)
    fence = "~" * max(4, longest + 1)
    return f"{fence}text\n{text.rstrip(chr(10))}\n{fence}"


def messages_document(items: list[dict], label: str, transcript_name: str, tags_changed: int, keys_removed: int = 0) -> str:
    """Build the Markdown file of the student's messages."""
    lines = [
        f"# Your messages, word for word ({label})",
        "",
        "Written by the script `General tools/extract_log_evidence.py` from the session transcript "
        f"`{transcript_name}`. Not edited by hand. Each block holds the exact text of one message of the student.",
        "",
        f"- Messages: {len(items)}.",
        f"- The app marks pasted text with tags that carry a random id; the id was removed from {tags_changed} tag(s).",
        f"- Keys of the student for data accounts were replaced by a note in {keys_removed} place(s), so that no key is written into this file. Nothing else was changed.",
        "- The answers to the AI's questions are shown as the question dialog returned them: each question, then the option labels that were chosen.",
        "",
    ]
    for number, item in enumerate(items, start=1):
        lines += [f"## Message {number}: {item['local_time']} ({item['kind']}; transcript line {item['line']})", "", fenced(item["text"]), ""]
    return "\n".join(lines)


def questions_document(calls: list[dict], label: str, transcript_name: str) -> str:
    """Build the Markdown file of the AI's questions and options, in the order shown."""
    lines = [
        f"# The AI's questions and options, word for word and in the order shown ({label})",
        "",
        "Written by the script `General tools/extract_log_evidence.py` from the session transcript "
        f"`{transcript_name}`. Not edited by hand. The dialog also offers a free-text answer (\"Other\") with every question.",
        "",
    ]
    for call_number, call in enumerate(calls, start=1):
        lines += [f"## Set of questions {call_number}: asked at {call['local_time']} (transcript line {call['line']})", ""]
        for question_number, question in enumerate(call["questions"], start=1):
            choose = "several options may be chosen" if question.get("multiSelect") else "one option may be chosen"
            lines += [f"### Question {question_number} (short name \"{question.get('header', '')}\"; {choose})", "", fenced(question.get("question", "")), ""]
            for option_number, option in enumerate(question.get("options", []), start=1):
                lines += [f"Option {option_number}, label:", "", fenced(option.get("label", "")), "", f"Option {option_number}, description:", "", fenced(option.get("description", "")), ""]
    return "\n".join(lines)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def write_file(path: Path, text: str, overwrite: bool) -> str:
    """Write text to path. Returns what happened: 'written', 'unchanged', 'replaced' or 'kept (differs)'."""
    if path.exists():
        if path.read_text(encoding="utf-8") == text:
            return "unchanged"
        if not overwrite:
            return "kept (differs)"
        path.write_text(text, encoding="utf-8")
        return "replaced"
    path.write_text(text, encoding="utf-8")
    return "written"


def main() -> int:
    parser = argparse.ArgumentParser(description="Copy the student's messages, the AI's questions and the plan versions out of a session transcript.")
    parser.add_argument("--transcript", required=True, type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--plan-path", default="", help="path of the plan file as written in the transcript; empty = no plan versions")
    parser.add_argument("--utc-offset-hours", type=float, default=8.0)
    parser.add_argument("--label", required=True, help="text for titles and file names, for example the date")
    parser.add_argument("--max-line-bytes", type=int, default=DEFAULT_MAX_LINE_BYTES)
    parser.add_argument("--secrets-dir", type=Path, default=None, help="folder with the student's keys; a key found in a message is replaced by a note and never written out")
    parser.add_argument("--overwrite", action="store_true", help="replace an existing output file that has other content")
    arguments = parser.parse_args()

    messages: list[dict] = []
    question_calls: list[dict] = []
    pending_plan_calls: dict[str, tuple[str, dict]] = {}
    plan_text = ""
    plan_versions: list[dict] = []
    approved_plan_text = ""
    skipped_lines = unreadable_lines = total_lines = tags_changed = keys_removed = 0
    secrets = read_secrets(arguments.secrets_dir)

    for line_number, raw in read_bounded_lines(arguments.transcript, arguments.max_line_bytes):
        total_lines += 1
        if raw is None:
            skipped_lines += 1
            continue
        try:
            entry = json.loads(raw)
        except json.JSONDecodeError:
            unreadable_lines += 1
            continue
        moment = entry.get("timestamp", "")
        for tool_id in successful_tool_ids(entry):
            if tool_id in pending_plan_calls:
                tool_name, tool_input = pending_plan_calls.pop(tool_id)
                plan_text = apply_plan_operation(plan_text, tool_name, tool_input)
        for item in student_inputs(entry):
            item["text"], changed = strip_paste_ids(item["text"])
            tags_changed += changed
            item["text"], removed = remove_secrets(item["text"], secrets)
            keys_removed += removed
            item["local_time"] = local_time_text(moment, arguments.utc_offset_hours)
            item["line"] = line_number
            if item.get("approved_plan"):
                approved_plan_text = item["approved_plan"]
            if item["kind"].startswith("typed message") and any(earlier["kind"].startswith("typed message") and earlier["text"].strip() == item["text"].strip() and abs(earlier["line"] - line_number) <= 40 for earlier in messages[-6:]):
                continue  # the same message stored twice within a few transcript lines (once as an attachment, once as a "user" entry)
            messages.append(item)
        for call in assistant_tool_uses(entry):
            name, tool_input = call.get("name"), call.get("input", {})
            if name == "AskUserQuestion":
                question_calls.append({"local_time": local_time_text(moment, arguments.utc_offset_hours), "line": line_number, "questions": tool_input.get("questions", [])})
            elif name in ("Write", "Edit") and arguments.plan_path and tool_input.get("file_path") == arguments.plan_path:
                pending_plan_calls[call.get("id", "")] = (name, tool_input)
            elif name == "ExitPlanMode" and arguments.plan_path:
                plan_versions.append({"local_time": local_time_text(moment, arguments.utc_offset_hours), "line": line_number, "text": plan_text})
        if len(messages) + len(question_calls) + len(plan_versions) > MAX_KEPT_ITEMS:
            print(f"stopped | more than {MAX_KEPT_ITEMS} items")
            return 2

    transcript_name = arguments.transcript.name
    outputs: list[tuple[Path, str]] = [
        (arguments.out_dir / f"Your messages word for word ({arguments.label}).md", messages_document(messages, arguments.label, transcript_name, tags_changed, keys_removed)),
        (arguments.out_dir / f"AI questions and options word for word ({arguments.label}).md", questions_document(question_calls, arguments.label, transcript_name)),
    ]
    for number, version in enumerate(plan_versions, start=1):
        head = (
            f"<!-- Plan version {number}, as the AI handed it over for approval at {version['local_time']} (transcript line {version['line']}). "
            "Rebuilt by `General tools/extract_log_evidence.py` from the AI's successful Write and Edit calls on the plan file. Not edited by hand. -->\n\n"
        )
        outputs.append((arguments.out_dir / f"Plan version {number} handed over {version['local_time'].replace(':', '.')}.md", head + version["text"]))

    print(f"transcript lines | {total_lines}")
    print(f"lines skipped as longer than {arguments.max_line_bytes} bytes | {skipped_lines}")
    print(f"lines that are not JSON | {unreadable_lines}")
    print(f"messages of the student | {len(messages)}")
    for item in messages:
        print(f"message | {item['local_time']} | {item['kind']} | {len(item['text'])} characters")
    print(f"sets of questions of the AI | {len(question_calls)}")
    print(f"plan versions handed over | {len(plan_versions)}")
    if plan_versions and approved_plan_text:
        same = plan_versions[-1]["text"].strip() == approved_plan_text.strip()
        print(f"last plan version equals the plan in the approval notice | {same}")
    for path, text in outputs:
        outcome = write_file(path, text, arguments.overwrite)
        print(f"file | {outcome} | {path.name} | {len(text.encode('utf-8'))} bytes | sha256 {sha256_text(text)[:16]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
