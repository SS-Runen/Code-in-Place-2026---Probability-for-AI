"""Test of the central script in a sandbox: it must give what the scripts give when started by hand, and nothing outside its folder may matter to it (2026-11-21).

Use (the sandbox folder must not exist yet and must lie outside the project; it is deleted at the end):
    python -I -B test_central_script_sandbox.py --sandbox /tmp/central-script-sandbox

What the test does, in the sandbox only. It puts there what a newcomer has: the fifteen data files of the two studies
(copied from the project's "Data downloads"), the code of this method (pipeline, Analysis folder, central script) and
the project's record files in a folder named "Data splits (project records)". Then:
    C1   extract through the central script builds the copies where none exist, and they have the project's SHA-256.
    C2   extract a second time describes the copies, skips, and changes no file.
    C3   extract --rebuild-into builds a second time elsewhere; the result equals the first build; the first is untouched.
    C4   verify through the central script prints, byte for byte, what split_pipeline.py verify prints when started by hand.
    C5   analysis through the central script gives, line for line, the results of replication_check.py started by hand.
    C6   analysis --group adopted runs the scripts of the folders 22, 27 and 28, and no other.
    C7   Isolation: a made-up folder of another method is put beside this method's folder, with files of the same names,
         one of which stops any program that imports it. The results of C6 come out again, line for line. The made-up
         folder is then changed; the results come out again. Over C1 to C7 no file outside this method's folder changed.
    C8   idempotence: verify, a second build of the datasets in use and two runs of the adopted chain; the second build
         equals the copies and no file changed.
    C9   Damage 1: one digit of a saved output is changed. The central script reports that script, and only it.
    C10  Damage 2: one value of a training copy is changed. status --hash counts one file with another SHA-256, verify
         fails, and the analysis reports scripts as DIFFERENT.
The damaged files are corrupted copies made for this test; they exist only in the sandbox. The sandbox holds copies of
the original data, test rows included, so it is deleted when the test ends. This file is test code, not analysis: it
copies and hashes files and reads no value from them, except that damage 2 reads the sandbox's training copy of one
file to change one cell. It prints no data value.
Memory: files are copied and hashed by streaming; logs are read line by line; the one table read whole (damage 2) is
refused above MAX_DAMAGE_BYTES.
"""
from __future__ import annotations

import argparse
import csv
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
METHOD = HERE.parent                       # the folder of this analysis method
PROJECT = METHOD.parent                    # the folder that holds "Data downloads"
sys.path.insert(0, str(HERE))
import disk_state as ds

ILL = "Illinois Workplace Wellness Study (GitHub)/reifjulian-illinois-wellness-data-d94e43c/data/stata"
ORE = "oregon_puf/OHIE_Public_Use_Files/OHIE_Data"
VOTE = "oregon_puf/OHIE_Public_Use_Files/OHIE_QJPS_Voting_Replication_Data_Code/Data"
DATA_FILES = ([f"{ILL}/{n}.dta" for n in ("biometrics", "claims", "firm_admin", "marathon", "online_surveys", "participation")]
              + [f"{ORE}/oregonhie_{n}_vars.dta" for n in ("descriptive", "stateprograms", "survey0m", "survey6m", "survey12m", "inperson", "ed", "patterns")]
              + [f"{VOTE}/oregon_voting_vars.dta"])
RECORDS = ("build_info.json", "file_tags.csv", "originals.sha256", "split_files.csv", "Split summary.md", "test_set_opening_log.csv")
TWO = "illinois_wellness,oregon_health_insurance"
RESULT_WORDS = ("SAME |", "DIFFERENT |", "NOT RUN |", "FAILED |", "scripts |")
TIMEOUT_SECONDS = 1800
MAX_DAMAGE_BYTES = 64_000_000


def run(args: list[str], cwd: Path, log: Path) -> int:
    """Run a Python script in a new process (-I -B); what it prints goes to the file log. Returns the exit status."""
    with open(log, "wb") as fh:
        return subprocess.run([sys.executable, "-I", "-B", *args], cwd=cwd, stdout=fh, stderr=subprocess.STDOUT, timeout=TIMEOUT_SECONDS).returncode


def lines_starting(log: Path, starts: tuple[str, ...] | str) -> list[str]:
    """The lines of a log that begin with one of the given texts."""
    with open(log, encoding="utf-8", errors="replace") as fh:
        return [ln.rstrip("\n") for ln in fh if ln.startswith(starts)]


def same_bytes(a: Path, b: Path) -> bool:
    return a.stat().st_size == b.stat().st_size and ds.sha256_file(a) == ds.sha256_file(b)


def report(ok: bool, test: str, claim: str, numbers: str) -> bool:
    print(f"{'PASS' if ok else 'FAIL'} | {test} | {claim} | {numbers}", flush=True)
    return ok


def main() -> int:
    ap = argparse.ArgumentParser(description="Test of the central script in a sandbox.")
    ap.add_argument("--sandbox", type=Path, required=True)
    sandbox = ap.parse_args().sandbox.resolve()
    if sandbox.exists():
        raise SystemExit("STOP: the sandbox folder exists already; name a folder that does not exist")
    if sandbox == PROJECT or PROJECT in sandbox.parents or sandbox in PROJECT.parents:
        raise SystemExit("STOP: the sandbox must lie outside the project")
    top = sandbox / "Healthcare interventions"
    root = top / METHOD.name
    logs = sandbox / "logs"
    results = []
    try:
        logs.mkdir(parents=True)
        for rel in DATA_FILES:
            (top / "Data downloads" / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(PROJECT / "Data downloads" / rel, top / "Data downloads" / rel)
        for folder in ("Data pipeline", "Central script"):
            (root / folder).mkdir(parents=True)
            for p in sorted((METHOD / folder).glob("*.py")):
                shutil.copyfile(p, root / folder / p.name)
        shutil.copyfile(METHOD / "aggregate_comparison.py", root / "aggregate_comparison.py")
        shutil.copytree(METHOD / "Analysis", root / "Analysis")
        (root / "Data splits (project records)").mkdir()
        for name in RECORDS:
            shutil.copyfile(METHOD / "Data splits" / name, root / "Data splits (project records)" / name)
        central = lambda arguments, log: run(["aggregate_comparison.py", *arguments], root, logs / log)
        outside = lambda: ds.fingerprint({"downloads": top / "Data downloads", "other method": top / "Another method (made up)"})
        splits_state = lambda: ds.fingerprint({"splits": root / "Data splits"})
        outside_at_start = outside()

        # C1 the first build, through the central script
        s = central(["extract", "--only", TWO], "c1.txt")
        results.append(report(s == 0 and lines_starting(logs / "c1.txt", "decision |") == ["decision | build | no copies and no records exist in the split folder"] and lines_starting(logs / "c1.txt", "result |") == ["result | SAME"], "C1",
                              "extraction through the central script builds where nothing exists, and the copies have the SHA-256 the project recorded",
                              f"exit status={s} | {(lines_starting(logs / 'c1.txt', 'generated files, hashed again') or ['no line'])[0]}"))
        built = splits_state()

        # C2 a second request describes and skips
        s = central(["extract", "--only", TWO, "--hash"], "c2.txt")
        skipped = [ln for ln in lines_starting(logs / "c2.txt", "decision |") if ln.startswith("decision | skip")]
        hashed = (lines_starting(logs / "c2.txt", "generated files | hashed now") or ["no line"])[0]
        results.append(report(s == 0 and len(skipped) == 1 and hashed.endswith("with another SHA-256 than recorded=0") and splits_state() == built, "C2",
                              "a second request for extraction describes the copies, skips the build and changes no file", f"exit status={s} files in the split folder={len(built)} | {hashed}"))

        # C3 a second build elsewhere equals the first
        s = central(["extract", "--only", TWO, "--rebuild-into", str(sandbox / "rebuilt")], "c3.txt")
        results.append(report(s == 0 and lines_starting(logs / "c3.txt", "result |") == ["result | SAME"] and splits_state() == built, "C3",
                              "a rebuild into a separate folder gives files with the same SHA-256 as the first build, and the first build is untouched",
                              f"exit status={s} | {(lines_starting(logs / 'c3.txt', 'generated files, hashed again') or ['no line'])[0]}"))

        # C4 verify: by hand and through the central script
        s1 = run(["split_pipeline.py", "verify"], root / "Data pipeline", logs / "c4 by hand.txt")
        s2 = central(["verify"], "c4 central.txt")
        results.append(report(s1 == 0 and s2 == 0 and same_bytes(logs / "c4 by hand.txt", logs / "c4 central.txt"), "C4", "verify through the central script prints, byte for byte, what verify started by hand prints",
                              f"exit status by hand={s1} central={s2} bytes={(logs / 'c4 by hand.txt').stat().st_size} | {(lines_starting(logs / 'c4 by hand.txt', 'checks |') or ['no line'])[-1]}"))

        # C5 analysis: by hand and through the central script
        s1 = run(["replication_check.py"], root / "Analysis" / "22 Replication check", logs / "c5 by hand.txt")
        s2 = central(["analysis"], "c5 central.txt")
        by_hand, through = lines_starting(logs / "c5 by hand.txt", RESULT_WORDS), lines_starting(logs / "c5 central.txt", RESULT_WORDS)
        total = (by_hand or ["no line"])[-1]
        results.append(report(s1 == 0 and s2 == 0 and by_hand == through and "different=0" in total and "failed=0" in total, "C5",
                              "the analysis through the central script gives, line for line, the result lines of replication_check.py started by hand", f"exit status by hand={s1} central={s2} result lines={len(by_hand)} | {total}"))

        # C6 a named chain
        s = central(["analysis", "--group", "adopted"], "c6.txt")
        adopted = lines_starting(logs / "c6.txt", RESULT_WORDS)
        folders = sorted({ln.split(" | ")[1][:2] for ln in adopted[:-1]})
        expected = [ln for ln in by_hand[:-1] if ln.split(" | ")[1][:2] in ("22", "27", "28")]
        results.append(report(s == 0 and adopted[:-1] == expected and folders == ["22", "27", "28"], "C6", "the chain 'adopted' runs the scripts of the folders 22, 27 and 28 and no other, with the results of the full run",
                              f"exit status={s} scripts={len(adopted) - 1} | {adopted[-1] if adopted else 'no line'}"))

        # C7 isolation from another method's folder
        other = top / "Another method (made up)"
        poison = 'raise SystemExit("STOP: a file of another method was imported")\n'
        for rel in ("Data pipeline/health_data.py", "Data pipeline/split_pipeline.py", "Analysis/22 Replication check/replication_check.py", "Analysis/22 Replication check/adopted_jobs.py", "Central script/disk_state.py", "aggregate_comparison.py"):
            (other / rel).parent.mkdir(parents=True, exist_ok=True)
            (other / rel).write_text(poison, encoding="utf-8")
        (other / "Data splits" / "training").mkdir(parents=True)
        (other / "Data splits" / "split_files.csv").write_text("made up\n", encoding="utf-8")
        with_other = outside()
        s1 = central(["analysis", "--group", "adopted"], "c7 first.txt")
        untouched_1 = outside() == with_other
        for p in sorted(other.rglob("*.py")):
            p.write_text(poison + "# changed\n", encoding="utf-8")
        (other / "Data splits" / "split_files.csv").unlink()
        changed_other = outside()
        s2 = central(["analysis", "--group", "adopted"], "c7 second.txt")
        untouched_2 = outside() == changed_other
        downloads_now = {k: v for k, v in changed_other.items() if k[0] == "downloads"}
        results.append(report(s1 == 0 and s2 == 0 and lines_starting(logs / "c7 first.txt", RESULT_WORDS) == adopted and lines_starting(logs / "c7 second.txt", RESULT_WORDS) == adopted and untouched_1 and untouched_2 and downloads_now == outside_at_start, "C7",
                              "with a made-up folder of another method beside this one, and again after that folder was changed, the results are the same line for line; no file outside this method's folder changed since the start",
                              f"exit status={s1},{s2} files of the made-up method={len(changed_other) - len(downloads_now)} original files unchanged since the start={len(downloads_now)}"))

        # C8 idempotence
        s = central(["idempotence", "--group", "adopted", "--runs", "2"], "c8.txt")
        results.append(report(s == 0 and lines_starting(logs / "c8.txt", "idempotence |") == ["idempotence | no result differs and no file changed"] and len(lines_starting(logs / "c8.txt", "fingerprints |")) == 4 and lines_starting(logs / "c8.txt", "result |") == ["result | SAME"], "C8",
                              "verify, a second build of the datasets in use and two runs of the adopted chain: the second build equals the copies, no result differs, and no file of the method and no data file changed", f"exit status={s} | {(lines_starting(logs / 'c8.txt', 'fingerprints |') or ['no line'])[-1]}"))

        # C9 damage 1: one digit of a saved output
        target = root / "Analysis" / "22 Replication check" / "reference_results output.txt"
        text = target.read_text(encoding="utf-8")
        place = next(i for i, ch in enumerate(text) if ch.isdigit() and i > len(text) // 2)
        target.write_text(text[:place] + ("1" if text[place] != "1" else "2") + text[place + 1:], encoding="utf-8")
        s = central(["analysis", "--group", "adopted"], "c9.txt")
        different = lines_starting(logs / "c9.txt", "DIFFERENT |")
        results.append(report(s == 1 and len(different) == 1 and "22 Replication check/reference_results.py" in different[0], "C9", "one changed digit in a saved output is reported, for that script alone", f"exit status={s} scripts reported DIFFERENT={len(different)}"))
        target.write_text(text, encoding="utf-8")

        # C10 damage 2: one value of a training copy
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
        s1 = central(["status", "--hash"], "c10 status.txt")
        hashed = (lines_starting(logs / "c10 status.txt", "generated files | hashed now") or ["no line"])[0]
        s2 = central(["verify"], "c10 verify.txt")
        s3 = central(["analysis", "--group", "adopted"], "c10 analysis.txt")
        different = lines_starting(logs / "c10 analysis.txt", "DIFFERENT |")
        results.append(report(hashed.endswith("with another SHA-256 than recorded=1") and s2 == 1 and s3 == 1 and any("22 Replication check/reference_results.py" in ln for ln in different), "C10",
                              "one changed value in a training copy: the description counts one file with another SHA-256, verify fails, and the analysis reports scripts as DIFFERENT",
                              f"exit status status={s1} verify={s2} analysis={s3} scripts reported DIFFERENT={len(different)} | {hashed}"))
    finally:
        shutil.rmtree(sandbox, ignore_errors=True)   # the sandbox was created by this run (it did not exist before) and holds copies of the original data
    print(f"tests | total={len(results)} passed={sum(results)} failed={len(results) - sum(results)} | sandbox deleted={not sandbox.exists()}")
    return 0 if results and all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
