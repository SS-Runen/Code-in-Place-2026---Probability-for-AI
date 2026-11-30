#!/usr/bin/env python3
"""Tokens, time and effort of every helper agent of the project's sessions, read from the helper agents' own transcripts.

Written by the AI (Claude Fable 5.2) on 2026-11-27 for the student's question of that day (decision record, entry 378): how long would the remaining work take and what would it cost. The earlier report had left this open ("The tokens and the time that the run used per company are in the transcripts and were not extracted").

What it reads: for each session folder named on the command line, the files `subagents/agent-<id>.jsonl` (one JSON object per line) and `subagents/agent-<id>.meta.json`; and the table of launches that `agent_launches_from_transcripts.py` wrote on 2026-11-27 (which agent was started for which company, with which task file, model and effort).
From a transcript it takes only: the time of each line, and from the lines of the kind "assistant" the model, the effort level written there, the id of the answer and its token counts. An answer that stands on several lines (one per block) is counted once, by its id.
It reads no prompt text into its output and prints no text of any message.

What it writes: one table with a row per helper agent (refuses to replace it unless --overwrite is given), and printed sums by kind of job.
Token kinds, as the interface counts them: fresh input; input written to the cache (kept 5 minutes or 1 hour); input read from the cache; output (thinking included).
Cost in U.S. dollars at the list prices of the table `prices used for the estimate.tsv` of this folder is a computed figure for comparison; under the student's plan no such bill exists.

Bounds: one line is read at a time; a line of another kind than "assistant" is not parsed (only its time is cut out by a pattern).
Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
LAUNCHES = VARIANT / "Ad hoc" / "2026-11-27 Extraction check preparation and jurisdiction scan" / "agent launches from transcripts.tsv"
PRICES = HERE / "prices used for the estimate.tsv"
TIME_PATTERN = re.compile(r'"timestamp":"(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})')
COLUMNS = ["session", "agent_id", "description", "kind_of_job", "company", "model_asked", "effort_asked", "model_in_transcript", "effort_in_transcript", "finished", "answers", "tool_calls",
           "fresh_input_tokens", "cache_write_5m_tokens", "cache_write_1h_tokens", "cache_read_tokens", "output_tokens", "all_tokens", "first_time_utc", "last_time_utc", "seconds", "cost_usd_at_list_prices"]


def read_prices(path: Path) -> dict[str, dict[str, float]]:
    """Return {model id: {"input", "cache_write_5m", "cache_write_1h", "cache_read", "output"}} in U.S. dollars per million tokens."""
    prices = {}
    with open(path, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            prices[row["model_id"]] = {key: float(row[key]) for key in ("input", "cache_write_5m", "cache_write_1h", "cache_read", "output")}
    return prices


def cost_usd(tokens: dict[str, int], price: dict[str, float]) -> float:
    return (tokens["fresh_input_tokens"] * price["input"] + tokens["cache_write_5m_tokens"] * price["cache_write_5m"] + tokens["cache_write_1h_tokens"] * price["cache_write_1h"]
            + tokens["cache_read_tokens"] * price["cache_read"] + tokens["output_tokens"] * price["output"]) / 1_000_000


def read_agent(path: Path) -> dict:
    """Return the counts of one helper agent's transcript."""
    answers: dict[str, dict] = {}
    efforts, models = Counter(), Counter()
    tool_calls = 0
    first = last = None
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            found = TIME_PATTERN.search(line[-400:]) or TIME_PATTERN.search(line[:4000])
            if '"type":"assistant"' not in line:
                if found:
                    first = first or found.group(1)
                    last = found.group(1)
                continue
            entry = json.loads(line)
            stamp = str(entry.get("timestamp", ""))[:19]
            if stamp:
                first = first or stamp
                last = stamp
            if entry.get("type") != "assistant":
                continue
            message = entry.get("message") or {}
            usage = message.get("usage") or {}
            if entry.get("effort"):
                efforts[str(entry["effort"])] += 1
            if message.get("model"):
                models[str(message["model"])] += 1
            tool_calls += sum(1 for block in (message.get("content") or []) if isinstance(block, dict) and block.get("type") == "tool_use")
            identifier = message.get("id") or entry.get("uuid") or str(len(answers))
            creation = usage.get("cache_creation") or {}
            counted = {"fresh_input_tokens": int(usage.get("input_tokens") or 0), "cache_write_5m_tokens": int(creation.get("ephemeral_5m_input_tokens") or 0), "cache_write_1h_tokens": int(creation.get("ephemeral_1h_input_tokens") or 0),
                       "cache_read_tokens": int(usage.get("cache_read_input_tokens") or 0), "output_tokens": int(usage.get("output_tokens") or 0)}
            if not creation and usage.get("cache_creation_input_tokens"):
                counted["cache_write_5m_tokens"] = int(usage["cache_creation_input_tokens"])
            earlier = answers.get(identifier)
            if earlier is None or counted["output_tokens"] >= earlier["output_tokens"]:
                answers[identifier] = counted
    totals = {key: sum(answer[key] for answer in answers.values()) for key in ("fresh_input_tokens", "cache_write_5m_tokens", "cache_write_1h_tokens", "cache_read_tokens", "output_tokens")}
    seconds = ""
    if first and last:
        seconds = int((datetime.fromisoformat(last) - datetime.fromisoformat(first)).total_seconds())
    return {**totals, "all_tokens": sum(totals.values()), "answers": len(answers), "tool_calls": tool_calls, "first_time_utc": first or "", "last_time_utc": last or "", "seconds": seconds,
            "model_in_transcript": " ".join(f"{name}:{count}" for name, count in models.most_common()), "effort_in_transcript": " ".join(f"{name}:{count}" for name, count in efforts.most_common()) or "(not written)",
            "main_model": models.most_common(1)[0][0] if models else ""}


def quantile(values: list[float], share: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(share * len(ordered)))]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("session_folders", nargs="+", help="folders of sessions, each with a subfolder subagents")
    parser.add_argument("--out", default=str(HERE / "helper agents - tokens, time and effort.tsv"))
    parser.add_argument("--overwrite", action="store_true")
    arguments = parser.parse_args()
    out = Path(arguments.out)
    if out.exists() and not arguments.overwrite:
        print(f"refused | the table exists; pass --overwrite to replace it | {out.name}")
        return 2
    prices = read_prices(PRICES)
    launches = {}
    with open(LAUNCHES, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["kind"] == "launch" and row["agent_id"]:
                launches[row["agent_id"]] = row
    rows = []
    for folder_text in arguments.session_folders:
        folder = Path(folder_text)
        files = sorted((folder / "subagents").glob("agent-*.jsonl"))
        print(f"session | {folder.name} | helper agent transcripts | {len(files)}")
        for path in files:
            agent_id = path.stem.removeprefix("agent-")
            meta_path = path.parent / f"{path.stem}.meta.json"
            meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.is_file() else {}
            counts = read_agent(path)
            launch = launches.get(agent_id, {})
            price = prices.get(counts["main_model"])
            rows.append({"session": folder.name, "agent_id": agent_id, "description": " ".join(str(meta.get("description", "")).split())[:80], "kind_of_job": launch.get("task_file") or "not in the table of launches",
                         "company": launch.get("company", ""), "model_asked": launch.get("model") or str(meta.get("model", "")), "effort_asked": launch.get("effort", "(not in the table of launches)"), "finished": str(meta.get("finished", "")),
                         **{key: counts[key] for key in counts if key != "main_model"}, "cost_usd_at_list_prices": "" if price is None else f"{cost_usd(counts, price):.4f}"})
    with open(out, "w" if arguments.overwrite else "x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    print(f"table | {out.name} | rows {len(rows)}")
    groups = defaultdict(list)
    for row in rows:
        groups[(row["kind_of_job"], row["model_asked"], row["effort_asked"])].append(row)
    for (kind, model, effort), members in sorted(groups.items(), key=lambda pair: -len(pair[1])):
        tokens = [member["all_tokens"] for member in members]
        output = [member["output_tokens"] for member in members]
        seconds = [member["seconds"] for member in members if member["seconds"] != ""]
        costs = [float(member["cost_usd_at_list_prices"]) for member in members if member["cost_usd_at_list_prices"]]
        print(f"kind | {kind} | model asked {model} | effort asked {effort} | agents | {len(members)} | effort written in the transcripts (agents by level) | {dict(Counter(member['effort_in_transcript'].split(':')[0] for member in members))} | "
              f"all tokens: sum {sum(tokens)} median {int(statistics.median(tokens))} mean {int(statistics.fmean(tokens))} ninth decile {int(quantile(tokens, 0.9))} | output tokens: median {int(statistics.median(output))} mean {int(statistics.fmean(output))} | "
              f"seconds: median {int(statistics.median(seconds)) if seconds else '-'} mean {int(statistics.fmean(seconds)) if seconds else '-'} ninth decile {int(quantile(seconds, 0.9)) if seconds else '-'} | "
              f"cost at list prices, USD: sum {sum(costs):.2f} median {statistics.median(costs) if costs else 0:.3f} mean {statistics.fmean(costs) if costs else 0:.3f} ninth decile {quantile(costs, 0.9) if costs else 0:.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
