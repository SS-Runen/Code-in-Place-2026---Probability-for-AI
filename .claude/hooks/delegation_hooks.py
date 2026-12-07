"""Hooks that carry out the rote parts of the rule on the delegation of work (`.claude/rules/Delegation of work.md`). Claude Code starts this program by itself around tool calls; the entries that start it stand in `.claude/settings.json`. "Helper" means a helper agent (Claude Code calls it a subagent), started with the Agent tool.

Written by the AI (Claude Fable 5.2) on 2026-12-07 at the student's order (entry 15 of the log `Final Project/AI-designed Investment Models/Log of analysis and data processing decisions, begun 2026-12-07.md`). The student's rules that it carries out: every call to a helper names the model and the effort where the tool allows it; the note on a helper's work says which model and effort produced it.

One use per call; each reads from standard input the one JSON object that Claude Code hands to a hook:

    python3 -I -B delegation_hooks.py check-helper-call --agents-folder "<.claude/agents>"
    python3 -I -B delegation_hooks.py record-helper-call --agents-folder "<.claude/agents>" --record "<record.tsv>"
    python3 -I -B delegation_hooks.py record-helper-stop --record "<record.tsv>"
    python3 -I -B delegation_hooks.py refuse-direct-edit --name-pattern "<pattern of a file name>" [--name-pattern "<pattern>" ...]

`check-helper-call` (event PreToolUse, tool Agent) refuses a call to a helper that names no model or no effort. A fork is let through, because a fork runs on the model and effort of the conversation that starts it and the tool ignores both names there. For a helper that has a definition file in the agents folder, the call must also name the model family and the effort of that file (for example model `fable` for a file with `model: claude-fable-5-2`); a field that the file does not set is not compared, and `model: inherit` is not compared. Two definition files with the same name make the call refused, because it cannot be told which of them Claude Code loads.

`record-helper-call` (event PostToolUse, tool Agent) appends one line with the event "called" to the record: the time read from this computer's clock, the session, the helper's run identifier, its type, the model and effort named in the call, the model the helper started on as Claude Code reports it, whether that model is the one of the definition file, the effort level of the caller, the status, the short description of the call, and the names of the fields of the call. The task text of the call and the helper's report are not written. When the model that started is not the model of the definition file, the program also tells Claude so (exit code 2 after a tool ran shows the message to Claude and blocks nothing).

`record-helper-stop` (event SubagentStop) appends one line with the event "stopped": the time, the session, the helper's run identifier, its type and the effort level that Claude Code reports at the helper's end. An event without a helper type (Claude Code's own internal agents) writes no line.

`refuse-direct-edit` (event PreToolUse, tools Edit, Write, NotebookEdit) refuses a call whose file name fits one of the patterns (shell patterns as in `fnmatch`, compared with the file name alone, letter case counted). It keeps a record that only a program writes from being changed by hand with those three tools. It does not see what a shell command does.

The record is a tab-separated table that this program creates with a header line when it is missing and to which it only appends. A record whose header line differs from the one this program writes is left untouched.

Exit codes: 0 no objection, or the line was written. 2 the call is refused (`check-helper-call`, `refuse-direct-edit`), with the reason on standard error, which Claude Code shows to Claude; for `record-helper-call` 2 is the warning described above. 1 the input or the arguments could not be used, or the record could not be written; Claude Code treats 1 as an error that blocks nothing, so a fault of this program does not stop the work.

Memory: at most MOST_BYTES_OF_THE_INPUT bytes of input are read; at most MOST_DEFINITION_FILES definition files are looked at, each only in its first MOST_BYTES_READ_OF_A_DEFINITION bytes; a line of the record is cut to a fixed length. Runs with Python 3.10 or later and the standard library alone, because Claude Code starts it with the computer's own `python3`.
"""
import argparse
import datetime
import fnmatch
import itertools
import json
import re
import sys
from pathlib import Path

MOST_BYTES_OF_THE_INPUT = 20_000_000
MOST_DEFINITION_FILES = 500
MOST_BYTES_READ_OF_A_DEFINITION = 50_000
MOST_CHARACTERS_OF_A_DESCRIPTION = 200
MOST_CHARACTERS_OF_A_VALUE = 300
FAMILY_WORDS = ("fable", "opus", "sonnet", "haiku")
FIELD_PATTERN = re.compile(r"^([A-Za-z][A-Za-z0-9_-]*):[ \t]*(.*)$")
RECORD_COLUMNS = ("time_on_this_computer", "event", "session_id", "helper_run_id", "helper_type", "model_named_in_the_call", "effort_named_in_the_call", "model_the_helper_started_on", "started_model_is_the_one_of_the_definition", "effort_level_of_the_caller", "effort_level_at_the_helpers_end", "status", "description_of_the_call", "fields_of_the_call")


class Stopped(Exception):
    """Raised with the reason when the input or the arguments cannot be used."""


class Parser(argparse.ArgumentParser):
    """An argument parser whose errors end with exit code 1, not 2, because exit code 2 of a hook refuses the tool call."""

    def error(self, message):
        raise Stopped(f"arguments: {message}")


def fields_of_frontmatter(text):
    """Returns {field: value} for the lines `field: value` between a first line `---` and the next line `---`. Comment lines and indented lines are skipped; quotation marks around a value are removed; a comment after an unquoted value is removed. A text without both lines gives {}. Pure function."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    fields = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        match = FIELD_PATTERN.match(line)
        if match:
            value = match.group(2).strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            else:
                value = re.sub(r"\s+#.*$", "", value)
            fields[match.group(1)] = value
    return {}


def definitions_of_texts(texts):
    """Returns {helper name: {"model", "effort", "file", "ambiguous"}} from pairs (file name, start of the file's text). A name that two files declare is marked ambiguous and keeps both file names. Pure function."""
    found = {}
    for file_name, text in texts:
        fields = fields_of_frontmatter(text)
        name = fields.get("name", "")
        if not name:
            continue
        if name in found:
            found[name]["ambiguous"] = True
            found[name]["file"] = f"{found[name]['file']} and {file_name}"
        else:
            found[name] = {"model": fields.get("model", ""), "effort": fields.get("effort", ""), "file": file_name, "ambiguous": False}
    return found


def definitions_in_folder(agents_folder):
    """Reads the starts of at most MOST_DEFINITION_FILES Markdown files below the folder and returns their definitions. A folder that does not exist gives {}."""
    folder = Path(agents_folder)
    if not folder.is_dir():
        return {}
    texts = []
    for path in sorted(itertools.islice(folder.rglob("*.md"), MOST_DEFINITION_FILES)):
        try:
            with open(path, "rb") as handle:
                texts.append((str(path), handle.read(MOST_BYTES_READ_OF_A_DEFINITION).decode("utf-8", errors="replace")))
        except OSError:
            continue
    return definitions_of_texts(texts)


def model_fits(model_named_in_the_call, model_of_the_definition):
    """True when the model named in a call fits the model of a definition: the same text, or a family word (fable, opus, sonnet, haiku) that is one of the words of the definition's model. A definition without a model, or with `inherit`, fits every name. Pure function."""
    if not model_of_the_definition or model_of_the_definition == "inherit":
        return True
    if model_named_in_the_call == model_of_the_definition:
        return True
    return model_named_in_the_call in FAMILY_WORDS and model_named_in_the_call in re.split(r"[^a-z0-9]+", model_of_the_definition.lower())


def started_model_agreement(model_started_on, model_of_the_definition):
    """Returns "yes", "no" or "not compared" for the model a helper started on against the model of its definition. A full model name of the definition agrees with the same name and with that name followed by "-" or "[" and more (a dated or a long-context form); a family word agrees with a name that holds it as a word. Pure function."""
    if not model_started_on or not model_of_the_definition or model_of_the_definition == "inherit":
        return "not compared"
    started, defined = model_started_on.lower(), model_of_the_definition.lower()
    if defined in FAMILY_WORDS:
        return "yes" if defined in re.split(r"[^a-z0-9]+", started) else "no"
    return "yes" if started == defined or started.startswith(defined + "-") or started.startswith(defined + "[") else "no"


def text_of(value):
    """Returns a value as text when it is a text, else "". Pure function."""
    return value if isinstance(value, str) else ""


def helper_type_of_call(tool_input):
    """Returns the helper type of a call; a call that names none starts the general-purpose helper. Pure function."""
    return text_of(tool_input.get("subagent_type")).strip() or "general-purpose"


def verdict_of_helper_call(tool_input, definitions):
    """Returns (allowed, reason) for one call of the Agent tool. Pure function."""
    helper_type = helper_type_of_call(tool_input)
    if helper_type == "fork":
        return True, ""
    named = {name: text_of(tool_input.get(name)).strip() for name in ("model", "effort")}
    missing = [name for name in ("model", "effort") if not named[name]]
    if missing:
        return False, f"This call to the helper `{helper_type}` names no {' and no '.join(missing)}. The student's rule: every call to a helper names the model and the effort. Add `model` (sonnet, opus, haiku or fable) and `effort` (low, medium, high, xhigh or max) to the call, chosen as `.claude/rules/Delegation of work.md` says."
    definition = definitions.get(helper_type)
    if definition is None:
        return True, ""
    if definition["ambiguous"]:
        return False, f"Two definition files declare the helper name `{helper_type}`: {definition['file']}. It cannot be told which of them Claude Code loads. Remove one of the two names before calling this helper."
    differing = []
    if not model_fits(named["model"], definition["model"]):
        differing.append(f"model `{named['model']}` where the file has `{definition['model']}`")
    if definition["effort"] and named["effort"] != definition["effort"]:
        differing.append(f"effort `{named['effort']}` where the file has `{definition['effort']}`")
    if differing:
        return False, f"This call to the helper `{helper_type}` names {' and '.join(differing)} ({definition['file']}). The file holds the model and effort that the student's rule chose for this kind of work. Name the file's model family and effort in the call. If the choice itself is to change, recompute the table and change the file first, as `.claude/rules/Delegation of work.md` says."
    return True, ""


def cleaned(text, most):
    """Returns a text on one line without tabs, cut to `most` characters. Pure function."""
    return " ".join(text_of(text).split())[:most]


def effort_level_of(hook_input):
    """Returns the effort level that Claude Code reports with a hook's input, or "". Pure function."""
    effort = hook_input.get("effort")
    return cleaned(effort.get("level"), MOST_CHARACTERS_OF_A_VALUE) if isinstance(effort, dict) else ""


def line_of_call(hook_input, definitions, time_text):
    """Returns the record line of one finished call of the Agent tool, as a list in the order of RECORD_COLUMNS. Pure function."""
    tool_input = hook_input.get("tool_input") if isinstance(hook_input.get("tool_input"), dict) else {}
    response = hook_input.get("tool_response") if isinstance(hook_input.get("tool_response"), dict) else {}
    helper_type = helper_type_of_call(tool_input)
    definition = definitions.get(helper_type)
    started = cleaned(response.get("resolvedModel"), MOST_CHARACTERS_OF_A_VALUE)
    agreement = "not compared" if definition is None or definition["ambiguous"] else started_model_agreement(started, definition["model"])
    return [time_text, "called", cleaned(hook_input.get("session_id"), MOST_CHARACTERS_OF_A_VALUE), cleaned(response.get("agentId"), MOST_CHARACTERS_OF_A_VALUE), cleaned(helper_type, MOST_CHARACTERS_OF_A_VALUE), cleaned(tool_input.get("model"), MOST_CHARACTERS_OF_A_VALUE), cleaned(tool_input.get("effort"), MOST_CHARACTERS_OF_A_VALUE), started, agreement, effort_level_of(hook_input), "", cleaned(response.get("status"), MOST_CHARACTERS_OF_A_VALUE), cleaned(tool_input.get("description"), MOST_CHARACTERS_OF_A_DESCRIPTION), cleaned(", ".join(sorted(str(name) for name in tool_input)), MOST_CHARACTERS_OF_A_VALUE)]


def line_of_stop(hook_input, time_text):
    """Returns the record line of a helper's end, or None when the event names no helper type. Pure function."""
    helper_type = cleaned(hook_input.get("agent_type"), MOST_CHARACTERS_OF_A_VALUE)
    if not helper_type:
        return None
    return [time_text, "stopped", cleaned(hook_input.get("session_id"), MOST_CHARACTERS_OF_A_VALUE), cleaned(hook_input.get("agent_id"), MOST_CHARACTERS_OF_A_VALUE), helper_type, "", "", "", "", "", effort_level_of(hook_input), "", "", ""]


def protected_name(tool_input, patterns):
    """Returns the file name of an Edit, Write or NotebookEdit call when it fits one of the patterns, else None. Pure function."""
    path = text_of(tool_input.get("file_path")) or text_of(tool_input.get("notebook_path"))
    if not path:
        return None
    name = path.replace("\\", "/").rsplit("/", 1)[-1]
    return name if any(fnmatch.fnmatchcase(name, pattern) for pattern in patterns) else None


def hook_input_of_bytes(data):
    """Returns the JSON object of a hook's input. Pure function."""
    if len(data) > MOST_BYTES_OF_THE_INPUT:
        raise Stopped(f"the input has more than {MOST_BYTES_OF_THE_INPUT} bytes")
    try:
        hook_input = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as reason:
        raise Stopped(f"the input is not JSON: {reason}")
    if not isinstance(hook_input, dict):
        raise Stopped("the input is not a JSON object")
    return hook_input


def time_on_this_computer():
    """Reads this computer's clock and returns the time with its offset from UTC."""
    return datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")


def append_to_record(record_path, values):
    """Appends one line to the record; creates the record with its header line when it is missing. Leaves a record with another header line untouched and stops."""
    path = Path(record_path)
    header = "\t".join(RECORD_COLUMNS)
    try:
        if not path.exists():
            if not path.parent.is_dir():
                raise Stopped(f"the folder of the record does not exist: {path.parent}")
            try:
                with open(path, "x", encoding="utf-8", newline="") as handle:
                    handle.write(header + "\n")
            except FileExistsError:
                pass
        with open(path, encoding="utf-8", newline="") as handle:
            first_line = handle.readline(100_000).rstrip("\n")
        if first_line != header:
            raise Stopped(f"the record has another header line than this program writes; nothing was appended: {path}")
        with open(path, "a", encoding="utf-8", newline="") as handle:
            handle.write("\t".join(values) + "\n")
    except OSError as reason:
        raise Stopped(f"the record could not be written: {reason}")


def main(argv=None, input_bytes=None):
    parser = Parser(description="Hooks for the rule on the delegation of work.")
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check-helper-call")
    check.add_argument("--agents-folder", required=True)
    record = commands.add_parser("record-helper-call")
    record.add_argument("--agents-folder", required=True)
    record.add_argument("--record", required=True)
    stop = commands.add_parser("record-helper-stop")
    stop.add_argument("--record", required=True)
    refuse = commands.add_parser("refuse-direct-edit")
    refuse.add_argument("--name-pattern", action="append", required=True)
    command = "(arguments not read)"
    try:
        arguments = parser.parse_args(argv)
        command = arguments.command
        hook_input = hook_input_of_bytes(sys.stdin.buffer.read(MOST_BYTES_OF_THE_INPUT + 1) if input_bytes is None else input_bytes)
        tool_input = hook_input.get("tool_input") if isinstance(hook_input.get("tool_input"), dict) else {}
        if command == "check-helper-call":
            allowed, reason = verdict_of_helper_call(tool_input, definitions_in_folder(arguments.agents_folder))
            if not allowed:
                print(reason, file=sys.stderr)
                return 2
            return 0
        if command == "refuse-direct-edit":
            name = protected_name(tool_input, arguments.name_pattern)
            if name is not None:
                print(f"The file `{name}` is a record that only its program writes, and that program only appends. This call would change it by hand, so it is refused. A correction goes into the record as a new line or into the log as a new entry.", file=sys.stderr)
                return 2
            return 0
        if command == "record-helper-stop":
            values = line_of_stop(hook_input, time_on_this_computer())
            if values is not None:
                append_to_record(arguments.record, values)
            return 0
        definitions = definitions_in_folder(arguments.agents_folder)
        values = line_of_call(hook_input, definitions, time_on_this_computer())
        append_to_record(arguments.record, values)
        if values[RECORD_COLUMNS.index("started_model_is_the_one_of_the_definition")] == "no":
            definition = definitions[values[RECORD_COLUMNS.index("helper_type")]]
            print(f"The helper `{values[RECORD_COLUMNS.index('helper_type')]}` started on the model `{values[RECORD_COLUMNS.index('model_the_helper_started_on')]}`, but its definition names `{definition['model']}` ({definition['file']}). The scores that chose this helper belong to the model of the definition. Say so in the note on this helper's work, and tell the student.", file=sys.stderr)
            return 2
        return 0
    except Stopped as reason:
        print(f"delegation_hooks.py {command}: {reason}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
