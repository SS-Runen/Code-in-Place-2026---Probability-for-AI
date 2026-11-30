#!/usr/bin/env python3
"""How much of the plan's limits the agent runs used: the app's usage readings in the session transcripts, set beside the agent launches and the main session's own tokens between two readings.

Written by the AI (Claude Fable 5.2) on 2026-11-27 for the student's question of that day (decision record, entry 378) on the time and cost of the remaining work. Under the student's plan a run is not billed in money; it draws on a 5-hour limit and on weekly limits. The app's usage tool reports the percent used of each. Whenever a session called that tool, the answer stands in its transcript with the time.

What it reads: the transcripts named on the command line (JSON lines, read one line at a time), and the table of agent launches of 2026-11-27.
From a transcript it takes (a) every answer of the usage tool (the three percentages and their reset times) with the time of the line, and (b) from the lines of the kind "assistant" the model and the token counts of each answer of the main session, counted once per answer id.
It prints no text of any message.

What it writes: a table of readings, and a table of intervals between two consecutive readings of one transcript that lie in the same 5-hour window and the same week (same reset times): minutes, points of each limit used, agent launches by kind in between, tokens of the main session in between by model.
Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
LAUNCHES = VARIANT / "Ad hoc" / "2026-11-27 Extraction check preparation and jurisdiction scan" / "agent launches from transcripts.tsv"
LOCAL_OFFSET = timedelta(hours=8)
READING = re.compile(r'"label":\s*"([^"]+)",\s*"percentUsed":\s*(\d+),\s*"resetsAt":\s*"([^"]+)"')


def texts_of(content: object):
    """Yield every text held in a tool result's content, however it is nested."""
    if isinstance(content, str):
        yield content
    elif isinstance(content, list):
        for block in content:
            yield from texts_of(block)
    elif isinstance(content, dict):
        for key in ("text", "content"):
            if key in content:
                yield from texts_of(content[key])


def read_transcript(path: Path) -> tuple[list[dict], list[tuple[datetime, str, str, dict]]]:
    """Return (usage readings, answers of the main session as (time, id, model, token counts))."""
    readings, answers = [], {}
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            is_assistant = '"type":"assistant"' in line
            if not is_assistant and "5-hour limit" not in line:
                continue
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            stamp = str(entry.get("timestamp", ""))[:19]
            if not stamp:
                continue
            moment = datetime.fromisoformat(stamp)
            message = entry.get("message") or {}
            if entry.get("type") == "assistant":
                usage = message.get("usage") or {}
                creation = usage.get("cache_creation") or {}
                counted = {"fresh_input": int(usage.get("input_tokens") or 0), "cache_write": int(usage.get("cache_creation_input_tokens") or 0) or int(creation.get("ephemeral_5m_input_tokens") or 0) + int(creation.get("ephemeral_1h_input_tokens") or 0),
                           "cache_read": int(usage.get("cache_read_input_tokens") or 0), "output": int(usage.get("output_tokens") or 0)}
                identifier = message.get("id") or entry.get("uuid")
                earlier = answers.get(identifier)
                if earlier is None or counted["output"] >= earlier[3]["output"]:
                    answers[identifier] = (moment, identifier, str(message.get("model", "")), counted)
                continue
            if entry.get("type") != "user" or not isinstance(message.get("content"), list):
                continue
            for block in message["content"]:
                if not isinstance(block, dict) or block.get("type") != "tool_result":
                    continue
                for text in texts_of(block.get("content")):
                    found = {label: (int(percent), resets) for label, percent, resets in READING.findall(text)}
                    if "5-hour limit" in found:
                        weekly = next((value for label, value in found.items() if label.startswith("Weekly") and "all" in label), (None, ""))
                        fable = next((value for label, value in found.items() if label.startswith("Weekly") and "Fable" in label), (None, ""))
                        readings.append({"transcript": path.stem[:8], "time_utc": moment, "five_hour_percent": found["5-hour limit"][0], "five_hour_resets": found["5-hour limit"][1][:16],
                                         "weekly_all_percent": weekly[0], "weekly_resets": weekly[1][:16], "weekly_fable_percent": fable[0]})
    return readings, sorted(answers.values(), key=lambda item: item[0])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("transcripts", nargs="+")
    parser.add_argument("--overwrite", action="store_true")
    arguments = parser.parse_args()
    outputs = (HERE / "usage readings in the transcripts.tsv", HERE / "usage between two readings.tsv")
    if any(path.exists() for path in outputs) and not arguments.overwrite:
        print("refused | a table exists; pass --overwrite to replace this command's own tables")
        return 2
    launches = []
    with open(LAUNCHES, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["kind"] == "launch":
                launches.append((datetime.fromisoformat(row["time"]) - LOCAL_OFFSET, row["session"][:8], f"{row['task_file']} ({row['model']}, effort {row['effort']})"))
    all_readings, intervals = [], []
    for name in arguments.transcripts:
        path = Path(name)
        readings, answers = read_transcript(path)
        print(f"transcript | {path.stem[:8]} | usage readings | {len(readings)} | answers of the main session | {len(answers)}")
        all_readings.extend(readings)
        for earlier, later in zip(readings, readings[1:]):
            if earlier["five_hour_resets"] != later["five_hour_resets"] or earlier["weekly_resets"] != later["weekly_resets"]:
                continue
            between = Counter(kind for moment, session, kind in launches if earlier["time_utc"] < moment <= later["time_utc"] and session == path.stem[:8])
            tokens: dict[str, Counter] = {}
            for moment, _identifier, model, counted in answers:
                if earlier["time_utc"] < moment <= later["time_utc"]:
                    tokens.setdefault(model, Counter()).update(counted)
            intervals.append({"transcript": path.stem[:8], "from_local": (earlier["time_utc"] + LOCAL_OFFSET).strftime("%Y-%m-%d %H:%M:%S"), "to_local": (later["time_utc"] + LOCAL_OFFSET).strftime("%Y-%m-%d %H:%M:%S"),
                              "minutes": f"{(later['time_utc'] - earlier['time_utc']).total_seconds() / 60:.1f}",
                              "five_hour_points": later["five_hour_percent"] - earlier["five_hour_percent"],
                              "weekly_all_points": "" if None in (later["weekly_all_percent"], earlier["weekly_all_percent"]) else later["weekly_all_percent"] - earlier["weekly_all_percent"],
                              "weekly_fable_points": "" if None in (later["weekly_fable_percent"], earlier["weekly_fable_percent"]) else later["weekly_fable_percent"] - earlier["weekly_fable_percent"],
                              "agent_launches": sum(between.values()), "agent_launches_by_kind": "; ".join(f"{kind}: {count}" for kind, count in between.most_common()),
                              "main_session_tokens_by_model": "; ".join(f"{model}: fresh input {c['fresh_input']}, cache write {c['cache_write']}, cache read {c['cache_read']}, output {c['output']}" for model, c in sorted(tokens.items()))})
    reading_rows = [{**row, "time_local": (row["time_utc"] + LOCAL_OFFSET).strftime("%Y-%m-%d %H:%M:%S"), "time_utc": row["time_utc"].strftime("%Y-%m-%d %H:%M:%S")} for row in all_readings]
    for path, rows in ((outputs[0], reading_rows), (outputs[1], intervals)):
        if not rows:
            print(f"no rows | {path.name}")
            continue
        with open(path, "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        print(f"table | {path.name} | rows {len(rows)}")
    for row in intervals:
        if row["agent_launches"] >= 10:
            print(f"interval | {row['from_local']} to {row['to_local']} | minutes {row['minutes']} | 5-hour points {row['five_hour_points']} | weekly points {row['weekly_all_points']} | weekly Fable points {row['weekly_fable_points']} | launches {row['agent_launches']} | {row['agent_launches_by_kind']} | main session: {row['main_session_tokens_by_model'][:400]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
