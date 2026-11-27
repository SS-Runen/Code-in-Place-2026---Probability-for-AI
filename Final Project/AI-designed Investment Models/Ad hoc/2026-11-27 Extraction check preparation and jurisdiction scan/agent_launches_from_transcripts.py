"""List every helper-agent launch and every message sent to a helper agent, from Claude Code session transcripts.

Written by the AI (Claude Opus 5.5) on 2026-11-27 for the student's order to find out which companies were processed under which version of the extraction method without reviewing companies one by one.

What it reads: the transcript files named on the command line (JSON lines, one event per line), read as a stream, one line at a time.
What it writes: two tab-separated files, given on the command line.
  1. launches: one row per Agent call or SendMessage call, with the session, the time (local time of this computer), the model, the effort, the description, the agent id that the tool result names, the company number found in the prompt, and the id of the prompt template.
  2. templates: one row per prompt template: the prompt with every company number replaced by {company}, so that prompt versions can be told apart.
What it does not do: it prints no prompt text other than the templates, no tool result text, and nothing from user messages. It never overwrites an existing output file unless --overwrite is given.

Usage:
  python -I -B agent_launches_from_transcripts.py --out-launches L.tsv --out-templates T.tsv TRANSCRIPT [TRANSCRIPT ...]
"""

import argparse
import datetime
import hashlib
import json
import os
import re
import sys

TASK_FILES = (
    ("task for a spot check (one company at a time, with search hits).md", "v3 with search hits"),
    ("task for a spot check (one company at a time, no limit on the search).md", "v2 one at a time, no limit"),
    ("task for a spot check.md", "v1 first task file"),
    ("instructions for a spot check.md", "v0 method tests"),
    ("instructions for a reference read.md", "reference read"),
)


def task_file_of(prompt):
    """Return the label of the first task or instruction file that the prompt names, or 'other'."""
    for name, label in TASK_FILES:
        if name in prompt:
            return label
    if "reference read" in prompt:
        return "reference read"
    return "other"


COMPANY_PATTERNS = (
    re.compile(r"[Cc]ompany number N = (\d+)"),
    re.compile(r"[Cc]ompany number: (\d+)"),
    re.compile(r"company number N is (\d+)"),
    re.compile(r"company number \d+ is (\d+)"),
    re.compile(r"[Yy]our company number is (\d+)"),
    re.compile(r"requests/(\d+)\.md"),
    re.compile(r"report (\d+)\b"),
    re.compile(r"company (\d{3,8})\b"),
)
AGENT_ID = re.compile(r"agentId: ([0-9a-f]{8,})")


def company_in_text(text):
    """Return the first company number that one of the patterns finds in the text, or an empty string."""
    for pattern in COMPANY_PATTERNS:
        match = pattern.search(text)
        if match:
            return match.group(1)
    return ""


def template_of(prompt, company):
    """Return the prompt with the company number and the line number of the order replaced by placeholders."""
    text = prompt
    if company:
        text = re.sub(r"\b" + re.escape(company) + r"\b", "{company}", text)
    text = re.sub(r"company number \d+ is", "company number {line} is", text)
    return text


def template_id(template):
    """Return a short stable id for a template text."""
    return hashlib.sha256(template.encode("utf-8")).hexdigest()[:12]


def local_time(timestamp):
    """Turn an ISO time with a zone into local time of this computer, as text to the second."""
    if not timestamp:
        return ""
    moment = datetime.datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    return moment.astimezone().strftime("%Y-%m-%dT%H:%M:%S")


def tool_uses(event):
    """Yield the tool-use blocks of an assistant event."""
    message = event.get("message") or {}
    content = message.get("content")
    if isinstance(content, list):
        for block in content:
            if isinstance(block, dict) and block.get("type") == "tool_use":
                yield block


def tool_results(event):
    """Yield (tool_use_id, text) for the tool-result blocks of a user event."""
    message = event.get("message") or {}
    content = message.get("content")
    if not isinstance(content, list):
        return
    for block in content:
        if isinstance(block, dict) and block.get("type") == "tool_result":
            inner = block.get("content")
            if isinstance(inner, list):
                text = " ".join(part.get("text", "") for part in inner if isinstance(part, dict))
            else:
                text = str(inner or "")
            yield block.get("tool_use_id", ""), text


def scan_transcript(path, seen_tool_uses):
    """Read one transcript as a stream and return (rows, agent ids by tool-use id).

    seen_tool_uses is the set of tool-use ids already listed from earlier transcripts; a session that was
    continued from another carries the other's history, so the same call can stand in two files. It is
    updated in place; that is the one side effect of this function."""
    session = os.path.basename(path).split(".")[0]
    rows = []
    agent_by_tool_use = {}
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if '"tool_use"' not in line and '"tool_result"' not in line:
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            # Only events that happened count: "assistant" events hold the calls, "user" events the results.
            # Other event types (for example "api-request-blob") repeat earlier messages without a time.
            kind_of_event = event.get("type")
            when = local_time(event.get("timestamp", ""))
            for block in (tool_uses(event) if kind_of_event == "assistant" else ()):
                if block.get("id", "") in seen_tool_uses:
                    continue
                seen_tool_uses.add(block.get("id", ""))
                name = block.get("name")
                given = block.get("input") or {}
                if name == "Agent":
                    prompt = str(given.get("prompt", ""))
                    company = company_in_text(prompt)
                    template = template_of(prompt, company)
                    rows.append({
                        "session": session, "time": when, "kind": "launch", "tool_use_id": block.get("id", ""),
                        "agent_id": "", "company": company, "model": given.get("model", "") or "(not given)",
                        "effort": given.get("effort", "") or "(not given)", "subagent_type": given.get("subagent_type", ""),
                        "description": str(given.get("description", "")), "template_id": template_id(template),
                        "template": template, "to": "", "task_file": task_file_of(prompt),
                    })
                elif name == "SendMessage":
                    summary = str(given.get("summary", ""))
                    rows.append({
                        "session": session, "time": when, "kind": "message", "tool_use_id": block.get("id", ""),
                        "agent_id": "", "company": company_in_text(summary + " " + str(given.get("message", ""))),
                        "model": "", "effort": "", "subagent_type": "", "description": summary,
                        "template_id": "", "template": "", "to": str(given.get("to", "")), "task_file": "",
                    })
            for tool_use_id, text in (tool_results(event) if kind_of_event == "user" else ()):
                match = AGENT_ID.search(text)
                if match:
                    agent_by_tool_use[tool_use_id] = match.group(1)
    return rows, agent_by_tool_use


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out-launches", required=True)
    parser.add_argument("--out-templates", required=True)
    parser.add_argument("--overwrite", action="store_true", help="allow replacing existing output files")
    parser.add_argument("transcripts", nargs="+")
    arguments = parser.parse_args(argv)
    for out in (arguments.out_launches, arguments.out_templates):
        if os.path.exists(out) and not arguments.overwrite:
            sys.exit(f"refused: {out} exists; give --overwrite to replace it")
    all_rows = []
    seen_tool_uses = set()
    agent_by_tool_use_all = {}
    for path in arguments.transcripts:
        rows, agent_by_tool_use = scan_transcript(path, seen_tool_uses)
        agent_by_tool_use_all.update(agent_by_tool_use)
        all_rows.extend(rows)
    for row in all_rows:
        row["agent_id"] = agent_by_tool_use_all.get(row["tool_use_id"], "")
    company_by_agent = {row["agent_id"]: row["company"] for row in all_rows if row["kind"] == "launch" and row["agent_id"]}
    for row in all_rows:
        if row["kind"] == "message" and not row["company"]:
            row["company"] = company_by_agent.get(row["to"], "")
    columns = ["session", "time", "kind", "company", "model", "effort", "subagent_type", "task_file", "description", "agent_id", "to", "template_id"]
    with open(arguments.out_launches, "w", encoding="utf-8") as out:
        out.write("\t".join(columns) + "\n")
        for row in sorted(all_rows, key=lambda r: r["time"]):
            out.write("\t".join(str(row[c]).replace("\t", " ").replace("\n", " ") for c in columns) + "\n")
    templates = {}
    for row in all_rows:
        if row["kind"] == "launch":
            entry = templates.setdefault(row["template_id"], {"template": row["template"], "launches": 0, "first": row["time"], "last": row["time"]})
            entry["launches"] += 1
            entry["first"] = min(entry["first"], row["time"])
            entry["last"] = max(entry["last"], row["time"])
    with open(arguments.out_templates, "w", encoding="utf-8") as out:
        out.write("template_id\tlaunches\tfirst\tlast\ttemplate\n")
        for key, entry in sorted(templates.items(), key=lambda item: item[1]["first"]):
            out.write(f"{key}\t{entry['launches']}\t{entry['first']}\t{entry['last']}\t{entry['template'].replace(chr(9), ' ').replace(chr(10), ' / ')}\n")
    launches = sum(1 for row in all_rows if row["kind"] == "launch")
    messages = sum(1 for row in all_rows if row["kind"] == "message")
    print(f"launches | {launches} | messages | {messages} | templates | {len(templates)}")


if __name__ == "__main__":
    main(sys.argv[1:])
