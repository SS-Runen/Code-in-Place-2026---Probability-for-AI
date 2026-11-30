#!/usr/bin/env python3
"""Tests of `run_agent_reads.py` with a stand-in for the command-line tool (SIMULATED: no agent is started, no company's file is read). Written by the AI (Claude Fable 5.2) on 2026-11-27.

Each test builds a small made-up data folder in a temporary folder of the system. Prints labels and data only. With `--plant-error` one expected value is made wrong, to show that the tests can fail.
"""
import contextlib
import io
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_agent_reads as R  # noqa: E402

PLANT = "--plant-error" in sys.argv
HEADER = "item\tstatus\tnumber_as_printed\tsign\tscale\tcurrency\tperiod_end\tmonths\trow\tnote\n"
GOOD = HEADER + "total_assets\tfound\t100\tpositive\tthousands\tUSD\t2010-12-31\t\t12\tsimulated\n" + "revenue\tnot disclosed\t\t\t\t\t\t\t\tsimulated\n"
FAULTY = HEADER + "total_assets\tfound\t100\tpositive\tthousands\tUSD\t2010-12-31\t\t12\n" + "revenue\tnot disclosed\t\t\t\t\t\t\t\tsimulated\n"


def tree(base: Path, companies: list[str], answered: list[str], covered: list[str]) -> tuple[Path, Path]:
    data = base / "method" / "run on the remaining reports"
    (data / "spot checks" / "requests").mkdir(parents=True)
    (data / "spot checks" / "answers").mkdir()
    (data / "spot checks" / "order of the spot checks.txt").write_text("\n".join(companies) + "\n", encoding="utf-8")
    (data / "other file.txt").write_text("simulated\n", encoding="utf-8")
    for company in companies:
        (data / "spot checks" / "requests" / f"{company}.md").write_text("# simulated request\n\n## total_assets\n\n## revenue\n", encoding="utf-8")
    for company in answered:
        (data / "spot checks" / "answers" / f"{company}.tsv").write_text(GOOD, encoding="utf-8")
    coverage = base / "coverage.tsv"
    coverage.write_text("company_number\tcovered\n" + "".join(f"{company}\t{'yes' if company in covered else 'no'}\n" for company in companies), encoding="utf-8")
    return data, coverage


def stand_in(data: Path, behaviours: list[str], calls: list[str]):
    """A launch function that acts like an agent: per call it writes a good answer, a faulty one, none, changes another file, or reports a usage limit."""
    def launch(command: list[str], timeout_seconds: int) -> dict:
        company = re.search(r"N is (\d+)", command[2]).group(1)
        behaviour = behaviours[len(calls)] if len(calls) < len(behaviours) else "good"
        calls.append(company)
        answer = data / "spot checks" / "answers" / f"{company}.tsv"
        if behaviour == "good":
            answer.write_text(GOOD, encoding="utf-8")
        elif behaviour == "faulty":
            answer.write_text(FAULTY, encoding="utf-8")
        elif behaviour == "other":
            answer.write_text(GOOD, encoding="utf-8")
            (data / "other file.txt").write_text("changed by the stand-in\n", encoding="utf-8")
        if behaviour == "limit":
            return {"is_error": True, "result": "You have reached your usage limit", "total_cost_usd": 0, "usage": {}}
        return {"is_error": False, "result": "done", "total_cost_usd": 1.0, "usage": {"input_tokens": 2, "output_tokens": 3}, "num_turns": 4}
    return launch


def run(companies, answered, covered, behaviours, arguments):
    """Build a tree, run the program with a stand-in, and return what happened."""
    with tempfile.TemporaryDirectory() as name:
        data, coverage = tree(Path(name), companies, answered, covered)
        calls: list[str] = []
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            code = R.main(arguments + ["--data-folder", str(data), "--coverage", str(coverage)], launch=stand_in(data, behaviours, calls))
        spot = data / "spot checks"
        aside = spot / "answers (faulty form, moved aside by the program)"
        log = spot / "runs by the program" / "log.tsv"
        return {"code": code, "calls": calls, "answers": sorted(path.stem for path in (spot / "answers").glob("*.tsv")), "aside": len(list(aside.glob("*.tsv"))) if aside.exists() else 0,
                "log rows": len(log.read_text(encoding="utf-8").strip().split("\n")) - 1 if log.exists() else 0, "lock left": (spot / "runs by the program" / "RUNNING").exists(), "printed": printed.getvalue()}


go = ["--max-companies", "5", "--max-cost-usd", "100", "--run"]
dry = run(["11", "12"], [], ["11", "12"], [], ["--max-companies", "5"])
two = run(["11", "12"], [], ["11", "12"], ["good", "good"], go)
retry = run(["11"], [], ["11"], ["faulty", "good"], go)
twice = run(["11"], [], ["11"], ["faulty", "faulty"], go)
other = run(["11", "12"], [], ["11", "12"], ["other"], go)
outside = run(["11", "12", "13"], ["11"], ["11", "13"], ["good"], go)
cost = run(["11", "12"], [], ["11", "12"], ["good", "good"], ["--max-companies", "5", "--max-cost-usd", "1", "--run"])
limit = run(["11", "12"], [], ["11", "12"], ["limit"], go)
none = run(["11", "12", "13", "14"], [], ["11", "12", "13", "14"], ["none"] * 8, go)
CASES = [
    ("G01", "next companies: answered and uncovered ones are passed over, in the order's sequence", R.next_companies(["a", "b", "c", "d"], {"a"}, {"b", "d"}, 5), ([(2, "b"), (4, "d")], 1)),
    ("G02", "next companies: the limit", R.next_companies(["a", "b", "c", "d"], set(), {"a", "b", "c", "d"}, 1), ([(1, "a")], 0)),
    ("G03", "the prompt names the company twice and the root once", (R.prompt_for("77", Path("/root")).count("77"), R.prompt_for("77", Path("/root")).count("/root/")), (2, 1)),
    ("G04", "the command: tools, model, effort, no MCP servers, no skills", [R.command_for("p", "sonnet", "high", Path("/m"))[index] for index in (0, 1, 3, 4, 5, 6, 7, 8)] + [flag in R.command_for("p", "sonnet", "high", Path("/m")) for flag in ("--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence")],
     ["claude", "-p", "--model", "sonnet", "--effort", "high", "--tools", "Read,Write", True, True, True]),
    ("G05", "changes between two snapshots, without the allowed path", R.changes({"a": (1, 1), "b": (1, 1)}, {"a": (1, 2), "b": (2, 1), "c": (1, 1)}, {"a"}), ["b", "c"]),
    ("G06", "dry run: nothing started, nothing written", (dry["code"], dry["calls"], dry["answers"], dry["log rows"]), (0, [], [], 0)),
    ("G07", "two good answers: both written, two log rows, lock removed", (two["code"], two["calls"], two["answers"], two["log rows"], two["lock left"]), (0, ["11", "12"], ["11", "12"], 2, False)),
    ("G08", "faulty then good: one answer, one file moved aside, two attempts logged", (retry["code"], retry["calls"], retry["answers"], retry["aside"], retry["log rows"]), (0, ["11", "11"], ["11"], 1, 2)),
    ("G09", "faulty twice: no answer, two files moved aside", (twice["calls"], twice["answers"], twice["aside"]), (["11", "11"], [], 2)),
    ("G10", "another file changed: the run stops with code 1 after one agent", (other["code"], other["calls"]), (1, ["11"])),
    ("G11", "a company outside coverage is not read; an answered company is not read again", (outside["calls"], outside["answers"]), (["13"], ["11", "13"])),
    ("G12", "the cost limit stops the run before the second company", (cost["calls"], cost["answers"]), (["11"], ["11"])),
    ("G13", "a usage limit reported by the tool stops the run", (limit["code"], limit["calls"], limit["answers"]), (1, ["11"], [])),
    ("G14", "three companies in a row without an answer stop the run", (none["code"], none["calls"]), (1, ["11", "11", "12", "12", "13", "13"])),
    ("G15", "--run without a cost limit is refused", run(["11"], [], ["11"], [], ["--max-companies", "1", "--run"])["code"], 2),
]
failed = 0
for index, (identifier, what, got, expected) in enumerate(CASES):
    if PLANT and index == 6:
        expected = (0, ["11"], ["11"], 1, False)
    ok = got == expected
    failed += not ok
    print(f"{identifier} | {what} | {got!r} | {expected!r} | {'pass' if ok else 'FAIL'}")
print(f"tests | {len(CASES)} | failed | {failed}")
sys.exit(1 if failed else 0)
