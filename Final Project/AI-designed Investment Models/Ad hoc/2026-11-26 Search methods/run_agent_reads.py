#!/usr/bin/env python3
"""Starts the agent reads of the fixed order one after another, without a main session: the rote loop of the run as a program.

Written by the AI (Claude Fable 5.2) on 2026-11-27 under the student's permission of 14:38 (decision record, entry 385): rote tasks that need no judgement are done by code, so that an agent spends tokens only on reading a report.
Until now a main session did this loop by hand for each company: choose the next company of the fixed order, start a helper agent with the task file, check the form of its answer, move a faulty file aside and start again.
Measured on 2026-11-27, the main session cost about as much as the agents it started, and each answer of an agent started from the app read 60,000 to 70,000 tokens from the cache again, most of it context that such an agent carries.
This program does the loop itself and starts each agent with the command-line tool (`claude -p`) in an empty working folder, with the tools Read and Write only, no MCP servers and no skills; a one-word test call in that setting loaded 5,254 tokens of context.

What the agent is told is unchanged: PROMPT is, word for word, the prompt of lines 879 to 1,013 of the fixed order, and the task file and instruction files are the same. Only who starts the agent changes.

For each company, in the fixed order (`<data folder>/spot checks/order of the spot checks.txt`), that has no answer file and is in the collection coverage (`Processed data/Collection coverage/companies.tsv`, written by `General tools/collection_coverage.py`):
  1. start one agent (model and effort from the command line; the agent assignment guide, section 2.2, row A, names Sonnet at effort high or above for this kind of job);
  2. look at every file of the method folder before and after: the only change allowed is the new answer file `spot checks/answers/<company>.tsv`; any other change stops the run;
  3. check the form of the answer with the run's own check (`check_spot_check_answers.py`, function faults_of);
  4. a faulty answer is moved aside (never deleted, never overwritten) and one new agent is started for the company; a second faulty answer is moved aside too and the company stays without an answer;
  5. write one line to the log of the run and keep the tool's own record of the call (cost, tokens, turns) as a file.
It never starts two agents at once, never overwrites an answer, deletes nothing in the project, and downloads nothing.

It stops after --max-companies companies, when the tool's reported cost of this run reaches --max-cost-usd, when a file named STOP lies in the data folder, after three companies in a row without an answer, or when the tool reports a usage limit.
Without the flag --run it is a dry run: it prints which companies would be read and the command, and starts nothing.

Use:
  python -I -B run_agent_reads.py --max-companies 20                                (dry run)
  python -I -B run_agent_reads.py --max-companies 20 --max-cost-usd 3 --run         (starts agents)
Output: one labelled line per step; the explanations are in this text.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_spot_check_answers import faults_of  # noqa: E402

VARIANT = HERE.parent.parent
REPOSITORY = VARIANT.parent.parent
DATA = HERE / "run on the remaining reports"
COVERAGE = VARIANT / "Processed data" / "Collection coverage" / "companies.tsv"
PROMPT = ('Your company number N is {company} (use {company} wherever the task file says N). Read "Final Project/AI-designed Investment Models/Ad hoc/2026-11-26 Search methods/run on the remaining reports/task for a spot check (one company at a time, with search hits).md" '
          '(full path under {root}/) and follow it exactly. Use only the Read and Write tools. Write an answer file with exactly the lines of the search-hit file\'s list, 10 tab-separated cells per line (9 tabs), unused cells empty. Final message: two lines at most.')
LOG_COLUMNS = ["time", "line_of_the_order", "company", "attempt", "model", "effort", "outcome", "faults", "seconds", "cost_usd_reported_by_the_tool", "input_tokens", "cache_write_tokens", "cache_read_tokens", "output_tokens", "turns", "prompt_sha256_first_12", "tool_version"]
FAILURES_IN_A_ROW = 3


def next_companies(order: list[str], answered: set[str], covered: set[str], limit: int) -> tuple[list[tuple[int, str]], int]:
    """Pure. Return (the next companies as (line of the order counted from 1, company), how many lines without an answer were passed over because the company is outside coverage)."""
    chosen, outside = [], 0
    for line, company in enumerate(order, start=1):
        if company in answered:
            continue
        if company not in covered:
            outside += 1
            continue
        if len(chosen) < limit:
            chosen.append((line, company))
    return chosen, outside


def prompt_for(company: str, root: Path) -> str:
    return PROMPT.format(company=company, root=str(root))


def command_for(prompt: str, model: str, effort: str, method_folder: Path) -> list[str]:
    """The call of the command-line tool for one agent: tools Read and Write only, no MCP servers, no skills, access to the method folder, one JSON record as output."""
    return ["claude", "-p", prompt, "--model", model, "--effort", effort, "--tools", "Read,Write", "--allowedTools", "Read,Write", "--output-format", "json",
            "--no-session-persistence", "--strict-mcp-config", "--disable-slash-commands", "--add-dir", str(method_folder)]


def snapshot(folder: Path) -> dict[str, tuple[int, int]]:
    """{path relative to the folder: (size, time of last change in nanoseconds)} for every file under the folder."""
    result = {}
    for directory, _folders, files in os.walk(folder):
        for name in files:
            path = Path(directory) / name
            try:
                status = path.stat()
            except FileNotFoundError:
                continue
            result[str(path.relative_to(folder))] = (status.st_size, status.st_mtime_ns)
    return result


def changes(before: dict, after: dict, allowed: set[str]) -> list[str]:
    """Pure. Paths that were added, removed or changed between two snapshots, without the allowed ones."""
    return sorted(path for path in set(before) | set(after) if before.get(path) != after.get(path) and path not in allowed)


def launch_with_the_tool(command: list[str], timeout_seconds: int) -> dict:
    """Start one agent and return the tool's JSON record, with the exit code and the seconds measured here. The working folder is a new empty folder outside the project, removed afterwards if it is still empty."""
    environment = {key: value for key, value in os.environ.items() if key not in ("CLAUDE_CODE_EFFORT_LEVEL", "CLAUDE_CODE_SUBAGENT_EFFORT")}
    work = Path(tempfile.mkdtemp(prefix="agent read "))
    started = time.time()
    try:
        finished = subprocess.run(command, cwd=work, env=environment, capture_output=True, text=True, timeout=timeout_seconds, stdin=subprocess.DEVNULL)
        output, code = finished.stdout, finished.returncode
    except subprocess.TimeoutExpired:
        output, code = "", -9
    finally:
        try:
            work.rmdir()
        except OSError:
            pass
    try:
        record = json.loads(output)
    except json.JSONDecodeError:
        record = {"is_error": True, "result": "", "raw_output_start": output[:2000]}
    record["exit_code"], record["seconds_measured_by_the_runner"] = code, round(time.time() - started, 1)
    return record


def read_one_company(line: int, company: str, data: Path, method_folder: Path, runs: Path, model: str, effort: str, root: Path, launch, timeout_seconds: int, say) -> tuple[str, float]:
    """Run up to two agents for one company. Returns (outcome, cost reported by the tool). Outcomes: "answer written", "left without an answer", "STOP: ...".

    launch(command, timeout_seconds) -> record is given from outside, so that the tests can stand in for the tool."""
    answer = data / "spot checks" / "answers" / f"{company}.tsv"
    request_items = re.findall(r"^## (\S+)", (data / "spot checks" / "requests" / f"{company}.md").read_text(encoding="utf-8"), re.M)
    prompt = prompt_for(company, root)
    aside = data / "spot checks" / "answers (faulty form, moved aside by the program)"
    cost = 0.0
    for attempt in (1, 2):
        if answer.exists():
            return "STOP: an answer file appeared that this program did not expect", cost
        before = snapshot(method_folder)
        record = launch(command_for(prompt, model, effort, method_folder), timeout_seconds)
        after = snapshot(method_folder)
        runs.mkdir(parents=True, exist_ok=True)
        record_path = runs / f"{company} attempt {attempt} {time.strftime('%Y-%m-%d %H.%M.%S')}.json"
        record_path.write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        usage = record.get("usage") or {}
        cost += float(record.get("total_cost_usd") or 0)
        other = changes(before, after, {str(answer.relative_to(method_folder))})
        faults: list[str] = []
        if other:
            outcome = "STOP: files other than the answer changed"
            faults = other[:5]
        elif record.get("is_error") and "limit" in str(record.get("result", "")).lower():
            outcome = "STOP: the tool reports a usage limit"
        elif not answer.exists():
            outcome = "no answer file"
        else:
            faults, _warnings = faults_of(answer.read_text(encoding="utf-8"), request_items)
            outcome = "faulty form, moved aside" if faults else "answer written"
            if faults:
                aside.mkdir(parents=True, exist_ok=True)
                target = aside / f"{company} attempt {attempt} {time.strftime('%Y-%m-%d %H.%M.%S')} ({len(faults)} faults).tsv"
                if target.exists():
                    return "STOP: a file of that name already lies in the folder of faulty answers", cost
                shutil.move(str(answer), str(target))
        say({"time": time.strftime("%Y-%m-%d %H:%M:%S"), "line_of_the_order": line, "company": company, "attempt": attempt, "model": model, "effort": effort, "outcome": outcome, "faults": "; ".join(faults)[:300],
             "seconds": record.get("seconds_measured_by_the_runner", ""), "cost_usd_reported_by_the_tool": record.get("total_cost_usd", ""), "input_tokens": usage.get("input_tokens", ""), "cache_write_tokens": usage.get("cache_creation_input_tokens", ""),
             "cache_read_tokens": usage.get("cache_read_input_tokens", ""), "output_tokens": usage.get("output_tokens", ""), "turns": record.get("num_turns", ""), "prompt_sha256_first_12": hashlib.sha256(PROMPT.encode("utf-8")).hexdigest()[:12], "tool_version": record.get("tool_version", "")})
        if outcome == "answer written" or outcome.startswith("STOP"):
            return outcome, cost
    return "left without an answer", cost


def main(argv: list[str], launch=launch_with_the_tool) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--max-companies", type=int, required=True, help="how many companies at most in this run")
    parser.add_argument("--max-cost-usd", type=float, default=None, help="stop when the cost that the tool reports for this run reaches this; required with --run")
    parser.add_argument("--run", action="store_true", help="start agents; without it nothing is started and nothing is written")
    parser.add_argument("--model", default="sonnet")
    parser.add_argument("--effort", default="high", choices=["low", "medium", "high", "xhigh", "max"])
    parser.add_argument("--data-folder", default=str(DATA))
    parser.add_argument("--coverage", default=str(COVERAGE), help="the table of companies with the column covered (yes or no)")
    parser.add_argument("--timeout-seconds", type=int, default=900)
    arguments = parser.parse_args(argv)
    data = Path(arguments.data_folder).resolve()
    method_folder = data.parent
    coverage = Path(arguments.coverage)
    if not coverage.is_file():
        print(f"refused | the coverage table is not on disk: {coverage} | build it with General tools/collection_coverage.py build")
        return 2
    with open(coverage, encoding="utf-8", newline="") as handle:
        covered = {row["company_number"] for row in csv.DictReader(handle, delimiter="\t") if row["covered"] == "yes"}
    order = [line.strip() for line in (data / "spot checks" / "order of the spot checks.txt").read_text(encoding="utf-8").split("\n") if line.strip()]
    answered = {path.stem for path in (data / "spot checks" / "answers").glob("*.tsv")}
    chosen, outside = next_companies(order, answered, covered, arguments.max_companies)
    without_answer = sum(1 for company in order if company not in answered)
    print(f"fixed order | lines {len(order)} | with an answer {len(order) - without_answer} | without {without_answer} | of these outside coverage, passed over {outside} | in coverage {without_answer - outside} | chosen for this run {len(chosen)}")
    root = REPOSITORY if data == DATA else data.parent.parent
    if not arguments.run:
        for line, company in chosen:
            print(f"would read | line {line} | company {company}")
        if chosen:
            command = command_for(prompt_for(chosen[0][1], root), arguments.model, arguments.effort, method_folder)
            print("command for the first | " + " ".join(part if index != 2 else '"<prompt>"' for index, part in enumerate(command)))
            print(f"prompt for the first | {command[2]}")
        print("dry run | nothing was started and nothing was written; pass --run and --max-cost-usd to start agents")
        return 0
    if arguments.max_cost_usd is None:
        print("refused | --run needs --max-cost-usd")
        return 2
    runs = data / "spot checks" / "runs by the program"
    runs.mkdir(parents=True, exist_ok=True)
    lock = runs / "RUNNING"
    try:
        lock.touch(exist_ok=False)
    except FileExistsError:
        print(f"refused | a file named RUNNING lies in {runs.name}: another run is at work, or an earlier run was broken off; remove the file by hand if no run is at work")
        return 2
    log = runs / "log.tsv"

    def say(row: dict) -> None:
        new = not log.exists()
        with open(log, "a", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=LOG_COLUMNS, delimiter="\t", lineterminator="\n")
            if new:
                writer.writeheader()
            writer.writerow(row)
        print(" | ".join(f"{key} {row[key]}" for key in ("line_of_the_order", "company", "attempt", "outcome", "seconds", "cost_usd_reported_by_the_tool")), flush=True)

    spent, written, failed_in_a_row, code = 0.0, 0, 0, 0
    try:
        for line, company in chosen:
            if (data / "STOP").exists():
                print("stopped | a file named STOP lies in the data folder")
                break
            if spent >= arguments.max_cost_usd:
                print(f"stopped | the cost reported by the tool, {spent:.2f} U.S. dollars, has reached the limit")
                break
            outcome, cost = read_one_company(line, company, data, method_folder, runs, arguments.model, arguments.effort, root, launch, arguments.timeout_seconds, say)
            spent += cost
            if outcome.startswith("STOP"):
                print(f"stopped | {outcome} | company {company}")
                code = 1
                break
            written += outcome == "answer written"
            failed_in_a_row = 0 if outcome == "answer written" else failed_in_a_row + 1
            if failed_in_a_row >= FAILURES_IN_A_ROW:
                print(f"stopped | {FAILURES_IN_A_ROW} companies in a row without an answer")
                code = 1
                break
    finally:
        lock.unlink(missing_ok=True)
    print(f"run ended | answers written {written} | cost reported by the tool, U.S. dollars {spent:.2f} | log {log.relative_to(method_folder)}")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
