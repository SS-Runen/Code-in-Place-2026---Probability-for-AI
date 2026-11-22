"""Test of the replication steps and tools in a sandbox: a rehearsal of what a newcomer does (2026-11-19).

Use (the sandbox folder must not exist yet and must lie outside the project; it is deleted at the end):
    python -I -B test_replication_tools.py --sandbox /tmp/replication-sandbox

What the test does, in the sandbox only:
    T1  Puts there what a newcomer has: the fifteen data files of the two studies (copied from this project's
        "Data downloads"), the pipeline code, the Analysis folder, and the project's record files in a folder
        named "Data splits (project records)". Then runs baseline, build (two datasets) and verify.
    T2  compare_split_records.py must report SAME: the rebuilt files have the project's recorded SHA-256.
    T3  replication_check.py must end with no script DIFFERENT or FAILED, and must run every script that reads
        only the two studies.
    T4  Damage 1: one digit is changed in a saved output. replication_check.py must report that script DIFFERENT.
        The saved output is then put back.
    T5  Damage 2: one value of the sandbox's training copy is changed. replication_check.py must report scripts
        DIFFERENT, and compare_split_records.py must name the changed file.
The damaged files are corrupted copies made for this test. They exist only in the sandbox and are never part of the
project. The sandbox holds copies of the original data, test rows included, so it is deleted when the test ends.
This file is test code, not analysis code: it copies original files and does not read a value from them, except
that damage 2 reads the sandbox's training copy of one file to change one cell. It prints no data value.
Memory: files are copied and hashed by streaming; the one table that is read whole (damage 2) is refused above
MAX_DAMAGE_BYTES.
"""
from __future__ import annotations

import argparse
import csv
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
METHOD = HERE.parent.parent                       # the folder of this analysis method
PROJECT = METHOD.parent                           # the folder "Healthcare interventions", which holds "Data downloads"
ILL = "Illinois Workplace Wellness Study (GitHub)/reifjulian-illinois-wellness-data-d94e43c/data/stata"
ORE = "oregon_puf/OHIE_Public_Use_Files/OHIE_Data"
VOTE = "oregon_puf/OHIE_Public_Use_Files/OHIE_QJPS_Voting_Replication_Data_Code/Data"
DATA_FILES = ([f"{ILL}/{n}.dta" for n in ("biometrics", "claims", "firm_admin", "marathon", "online_surveys", "participation")]
              + [f"{ORE}/oregonhie_{n}_vars.dta" for n in ("descriptive", "stateprograms", "survey0m", "survey6m", "survey12m", "inperson", "ed", "patterns")]
              + [f"{VOTE}/oregon_voting_vars.dta"])
RECORDS = ("build_info.json", "file_tags.csv", "originals.sha256", "split_files.csv", "Split summary.md", "test_set_opening_log.csv")
TIMEOUT_SECONDS = 1800
MAX_DAMAGE_BYTES = 64_000_000


def run(args: list[str], cwd: Path, log: Path) -> int:
    """Run a Python script in a new process (-I -B); what it prints goes to the file log. Returns the exit status."""
    with open(log, "wb") as fh:
        return subprocess.run([sys.executable, "-I", "-B", *args], cwd=cwd, stdin=subprocess.DEVNULL, stdout=fh, stderr=subprocess.STDOUT, timeout=TIMEOUT_SECONDS).returncode   # no input since 2026-11-22: a question of a program counts as denied at once and nothing waits for a person who could not see it


def lines_starting(log: Path, start: str) -> list[str]:
    """The lines of a log that begin with the given text."""
    with open(log, encoding="utf-8", errors="replace") as fh:
        return [ln.rstrip("\n") for ln in fh if ln.startswith(start)]


def report(ok: bool, test: str, claim: str, numbers: str) -> bool:
    print(f"{'PASS' if ok else 'FAIL'} | {test} | {claim} | {numbers}", flush=True)
    return ok


def main() -> int:
    ap = argparse.ArgumentParser(description="Test of the replication steps and tools in a sandbox.")
    ap.add_argument("--sandbox", type=Path, required=True)
    sandbox = ap.parse_args().sandbox.resolve()
    if sandbox.exists():
        raise SystemExit("STOP: the sandbox folder exists already; name a folder that does not exist")
    if sandbox == PROJECT or PROJECT in sandbox.parents or sandbox in PROJECT.parents:
        raise SystemExit("STOP: the sandbox must lie outside the project")
    top = sandbox / "Healthcare interventions"
    root = top / METHOD.name                      # the method folder of the sandbox; the originals lie beside it, as in the project
    logs = sandbox / "logs"
    results = []
    try:
        logs.mkdir(parents=True)
        for rel in DATA_FILES:
            (top / "Data downloads" / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(PROJECT / "Data downloads" / rel, top / "Data downloads" / rel)
        (root / "Data pipeline").mkdir(parents=True)
        for p in sorted((METHOD / "Data pipeline").glob("*.py")):
            shutil.copyfile(p, root / "Data pipeline" / p.name)
        shutil.copytree(METHOD / "Analysis", root / "Analysis")
        (root / "Data splits (project records)").mkdir()
        for name in RECORDS:
            shutil.copyfile(METHOD / "Data splits" / name, root / "Data splits (project records)" / name)
        pipeline, tools = root / "Data pipeline", root / "Analysis" / "22 Replication check"

        # T1 baseline, build of the two datasets, verify
        s1 = run(["split_pipeline.py", "baseline"], pipeline, logs / "baseline.txt")
        s2 = run(["split_pipeline.py", "build", "--only", "illinois_wellness,oregon_health_insurance"], pipeline, logs / "build.txt")
        s3 = run(["split_pipeline.py", "verify"], pipeline, logs / "verify.txt")
        checks = (lines_starting(logs / "verify.txt", "checks |") or ["no line"])[-1]
        results.append(report(s1 == 0 and s2 == 0 and s3 == 0, "T1", "baseline, build and verify end without a failed check, from fifteen data files",
                              f"data files={len(DATA_FILES)} exit status baseline={s1} build={s2} verify={s3} | {checks}"))

        # T2 the rebuilt files are the project's files
        s = run(["compare_split_records.py", str(root / "Data splits (project records)"), str(root / "Data splits")], tools, logs / "compare.txt")
        results.append(report(s == 0 and lines_starting(logs / "compare.txt", "result |") == ["result | SAME"], "T2", "the rebuilt copies have the SHA-256 the project recorded",
                              f"exit status={s} | {(lines_starting(logs / 'compare.txt', 'generated files, hashed again') or ['no line'])[0]}"))

        # T3 every saved output comes out again
        s = run(["replication_check.py"], tools, logs / "check.txt")
        total = (lines_starting(logs / "check.txt", "scripts |") or ["no line"])[-1]
        not_run = lines_starting(logs / "check.txt", "NOT RUN |")
        only_other_data = all("01 training descriptions/" in ln or "03 Effectiveness measures/" in ln for ln in not_run)
        results.append(report(s == 0 and "different=0" in total and "failed=0" in total and only_other_data, "T3",
                              "no script is DIFFERENT or FAILED, and the only scripts not run are those that read the seven other datasets", f"exit status={s} | {total}"))

        # T4 damage 1: one digit of a saved output
        target = root / "Analysis" / "19 Adopted versions" / "adopted_versions output.txt"
        text = target.read_text(encoding="utf-8")
        place = next(i for i, ch in enumerate(text) if ch.isdigit() and i > len(text) // 2)
        target.write_text(text[:place] + ("1" if text[place] != "1" else "2") + text[place + 1:], encoding="utf-8")
        s = run(["replication_check.py"], tools, logs / "check damage 1.txt")
        different = lines_starting(logs / "check damage 1.txt", "DIFFERENT |")
        results.append(report(s == 1 and len(different) == 1 and "19 Adopted versions/adopted_versions.py" in different[0], "T4",
                              "one changed digit in a saved output is reported, for that script alone", f"exit status={s} scripts reported DIFFERENT={len(different)}"))
        target.write_text(text, encoding="utf-8")

        # T5 damage 2: one value of a training copy in the sandbox
        copy = root / "Data splits" / "training" / "illinois_wellness" / "biometrics.csv"
        if copy.stat().st_size > MAX_DAMAGE_BYTES:
            raise SystemExit(f"STOP: {copy.name} is above {MAX_DAMAGE_BYTES} bytes")
        with open(copy, encoding="utf-8", newline="") as fh:
            rows = list(csv.reader(fh))
        col = rows[0].index("systolic_2017")
        cell = next(r for r in rows[1:] if r[col] != "")
        cell[col] = repr(float(cell[col]) + 1.0)
        with open(copy, "w", encoding="utf-8", newline="") as fh:
            csv.writer(fh, lineterminator="\n").writerows(rows)
        s = run(["replication_check.py"], tools, logs / "check damage 2.txt")
        different = lines_starting(logs / "check damage 2.txt", "DIFFERENT |")
        named = any("19 Adopted versions/adopted_versions.py" in ln for ln in different) and any("22 Replication check/reference_results.py" in ln for ln in different)
        results.append(report(s == 1 and named, "T5a", "one changed value in a training copy changes the results, and the check reports it", f"exit status={s} scripts reported DIFFERENT={len(different)}"))
        s = run(["compare_split_records.py", str(root / "Data splits (project records)"), str(root / "Data splits")], tools, logs / "compare damage 2.txt")
        other = lines_starting(logs / "compare damage 2.txt", "    other content or missing |")
        results.append(report(s == 1 and len(other) == 1 and other[0].endswith("training/illinois_wellness/biometrics.csv"), "T5b",
                              "the comparison of hashes names the changed copy, and only it", f"exit status={s} files named={len(other)}"))
    finally:
        shutil.rmtree(sandbox, ignore_errors=True)   # the sandbox was created by this run (it did not exist before) and holds copies of the original data
    print(f"tests | total={len(results)} passed={sum(results)} failed={len(results) - sum(results)} | sandbox deleted={not sandbox.exists()}")
    return 0 if results and all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
