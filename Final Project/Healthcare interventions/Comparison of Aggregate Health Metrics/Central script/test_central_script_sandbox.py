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
         fails, and the analysis reports scripts as DIFFERENT. The scripts of the chain write their tables from the
         damaged copy, which gives earlier tables other content; the central script asks whether that may stand, no
         answer can be read, and the earlier tables are put back (since 2026-11-22; decision record, entry 176): no
         file of the Analysis folder differs afterwards from before the damage. The copy is then put back from a
         copy made before.
    C11  A hash mismatch of an original file does not stop the build for good (added 2026-11-22; decision record,
         entries 174 and 176). In a second split folder a baseline is recorded and one hex digit of one recorded
         SHA-256 is changed. The build prints a warning and asks. Without an answer, and after the typed answer no,
         it writes nothing and ends with status 2; after the typed answer yes it builds every file, and its own
         checks report the mismatch (O1 and O4, the two comparisons of the original files with the baseline) and
         nothing else.
    C12  A hash mismatch of a file of code warns and stops nothing. The list of hashes in force is written in the
         sandbox; a comment line is added to one file that the chain 'adopted' imports; the chain prints a warning
         that names the file, runs in full and gives the results of C6, and 'hashes' names the file. With the file
         put back, no warning is printed.
    C13  Earlier output is overwritten only after a typed yes (added 2026-11-22; decision record, entry 176). One
         table of the sandbox is given other content than its script writes. The central script runs the script and
         asks: without an answer and after the answer no, the table has its earlier content again; after the answer
         yes it has the content the script wrote; a further run asks nothing. The list of hashes in force is not
         replaced without a yes either.
The answers are typed by this test: it gives each program it starts a made-up input, which is empty unless a test
names an answer, so no program waits for a person.
The damaged files are corrupted copies made for this test; they exist only in the sandbox. The sandbox holds copies of
the original data, test rows included, so it is deleted when the test ends. This file is test code, not analysis: it
copies and hashes files and reads no value from them, except that damage 2 reads the sandbox's training copy of one
file to change one cell. It prints no data value.
Memory: files are copied and hashed by streaming; logs are read line by line; the one table read whole (damage 2) is
refused above MAX_DAMAGE_BYTES; C11 and C12 read two small texts whole (the recorded hashes of the sandbox's fifteen
original files, and one file of code).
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


def run(args: list[str], cwd: Path, log: Path, typed: str = "") -> int:
    """Run a Python script in a new process (-I -B); what it prints goes to the file log. Returns the exit status.

    typed: what the program finds on its standard input, as if a person had typed it; after it the input ends. The default is no input at all, so a question of the program is never waited on.
    """
    with open(log, "wb") as fh:
        return subprocess.run([sys.executable, "-I", "-B", *args], cwd=cwd, stdout=fh, stderr=subprocess.STDOUT, timeout=TIMEOUT_SECONDS, input=typed.encode("utf-8")).returncode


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
        central = lambda arguments, log, typed="": run(["aggregate_comparison.py", *arguments], root, logs / log, typed)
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
        shutil.copyfile(copy, sandbox / "the training copy before the damage.csv")
        analysis_before = ds.fingerprint({"Analysis": root / "Analysis"})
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
        asked, put_back = lines_starting(logs / "c10 analysis.txt", "confirmation needed |"), lines_starting(logs / "c10 analysis.txt", "earlier output put back |")
        tables_back = ds.fingerprint({"Analysis": root / "Analysis"}) == analysis_before
        results.append(report(hashed.endswith("with another SHA-256 than recorded=1") and s2 == 1 and s3 == 1 and any("22 Replication check/reference_results.py" in ln for ln in different)
                              and len(asked) >= 1 and len(put_back) == len(asked) and all(ln.endswith("=yes") for ln in put_back) and tables_back, "C10",
                              "one changed value in a training copy: the description counts one file with another SHA-256, verify fails, and the analysis reports scripts as DIFFERENT; "
                              "where a script wrote a table with other content from the damaged copy, a confirmation was asked for, no answer could be read, and the earlier table was put back: no file of the Analysis folder differs from before the damage",
                              f"exit status status={s1} verify={s2} analysis={s3} scripts reported DIFFERENT={len(different)} questions put={len(asked)} earlier tables put back after them={len(put_back)} Analysis folder as before the damage={tables_back} | {hashed}"))
        shutil.copyfile(sandbox / "the training copy before the damage.csv", copy)   # the damaged copy is replaced by the copy made before the damage

        # C11 a hash mismatch of an original file: the build warns and asks; only after the typed answer yes it builds, and then in full
        pipeline, second = root / "Data pipeline", sandbox / "split with a changed record"
        place = ["--splits", str(second)]
        s0 = run(["split_pipeline.py", "baseline", *place], pipeline, logs / "c11 baseline.txt")
        recorded = (second / "originals.sha256").read_text(encoding="utf-8")
        (second / "originals.sha256").write_text(("0" if recorded[0] != "0" else "1") + recorded[1:], encoding="utf-8")   # the first hex digit of the first recorded SHA-256
        s1 = run(["split_pipeline.py", "build", *place, "--only", "illinois_wellness"], pipeline, logs / "c11 not confirmed.txt")
        s1b = run(["split_pipeline.py", "build", *place, "--only", "illinois_wellness"], pipeline, logs / "c11 denied.txt", "no\n")
        nothing_built = not (second / "build_info.json").exists() and not any((second / name).exists() for name in ds.GENERATED)
        warned_1 = lines_starting(logs / "c11 not confirmed.txt", "warning | hash mismatch")
        questions = [lines_starting(logs / name, "confirmation needed |") for name in ("c11 not confirmed.txt", "c11 denied.txt")]
        endings = [(lines_starting(logs / name, "confirmation |") or ["no line"])[-1] for name in ("c11 not confirmed.txt", "c11 denied.txt")]
        s2 = run(["split_pipeline.py", "build", *place, "--only", "illinois_wellness"], pipeline, logs / "c11 confirmed.txt", "yes\n")
        warned_2 = lines_starting(logs / "c11 confirmed.txt", "warning | hash mismatch")
        failed = sorted({ln.split(" | ")[1] for ln in lines_starting(logs / "c11 confirmed.txt", "FAIL |")})
        copies = sum(1 for r in ds.read_records(second) if r["role"] == "data copy" and (second / r["path"]).is_file())
        results.append(report(s0 == 0 and s1 == 2 and s1b == 2 and nothing_built and len(warned_1) == 1 and "the build goes on only with the person's confirmation" in warned_1[0]
                              and [len(q) for q in questions] == [1, 1] and "no input could be read" in endings[0] and endings[1].endswith("answer read=no | denied")
                              and all(lines_starting(logs / name, "decision | not built |") for name in ("c11 not confirmed.txt", "c11 denied.txt"))
                              and s2 == 1 and len(warned_2) == 1 and len(lines_starting(logs / "c11 confirmed.txt", "decision | build | the person confirmed")) == 1
                              and lines_starting(logs / "c11 confirmed.txt", "built |") == ["built | illinois_wellness | files=6"] and failed == ["O1", "O4"] and copies == 12, "C11",
                              "an original file that does not have its recorded SHA-256: the build warns and asks; without an answer and after the typed answer no it writes nothing and ends with status 2; "
                              "after the typed answer yes it builds every file, and its own checks report the mismatch (O1 before the build's checks of the copies, O4 after them) and no other failure",
                              f"exit status without an answer={s1} after no={s1b} files written without a yes={0 if nothing_built else 'SOME'} exit status after yes={s2} checks that failed={failed} data copies written={copies} | {(lines_starting(logs / 'c11 confirmed.txt', 'checks |') or ['no line'])[-1]}"))

        # C12 a hash mismatch of a file of code: a warning, and the chain runs in full with the same results
        s0, s1 = central(["hashes", "--write"], "c12 write.txt"), central(["hashes"], "c12 compare.txt")
        target = root / "Analysis" / "27 Lines at 5 percent" / "threshold_rule.py"
        original = target.read_text(encoding="utf-8")
        target.write_text(original + "# a line added by the test: it changes the SHA-256 of this file and nothing that the file does\n", encoding="utf-8")
        s2 = central(["analysis", "--group", "adopted"], "c12 run.txt")
        warned = lines_starting(logs / "c12 run.txt", "warning | hash mismatch")
        s3 = central(["hashes"], "c12 compare changed.txt")
        target.write_text(original, encoding="utf-8")
        s4 = central(["analysis", "--group", "adopted"], "c12 run put back.txt")
        results.append(report(s0 == 0 and s1 == 0 and s2 == 0 and lines_starting(logs / "c12 run.txt", RESULT_WORDS) == adopted and len(warned) == 2 and "Analysis/27 Lines at 5 percent/threshold_rule.py" in warned[0] and "the run goes on" in warned[1]
                              and s3 == 1 and lines_starting(logs / "c12 compare changed.txt", "    other content |") == ["    other content | Analysis/27 Lines at 5 percent/threshold_rule.py"]
                              and s4 == 0 and lines_starting(logs / "c12 run put back.txt", RESULT_WORDS) == adopted and lines_starting(logs / "c12 run put back.txt", "warning |") == [], "C12",
                              "a file of code that does not have its SHA-256 of the list of hashes in force: the chain 'adopted' prints a warning that names the file, runs in full and gives the same results line for line; 'hashes' names the file; with the file put back no warning is printed",
                              f"exit status list written={s0} compared={s1} run with the changed file={s2} warning lines={len(warned)} 'hashes' with the changed file={s3} run with the file put back={s4} | {(lines_starting(logs / 'c12 compare.txt', 'hashes in force |') or ['no line'])[0]}"))
        # C13 earlier output is overwritten only after a typed yes: a table that has other content than its script writes, and the list of hashes in force
        table = root / "Analysis" / "08 Plain first comparison" / "Plain first comparison.md"
        written_by_the_script = table.read_bytes()
        earlier = written_by_the_script + b"\nA line added by the test: with it this table has other content than its script writes.\n"
        table.write_bytes(earlier)
        step = ["analysis", "--steps", "8/plain_comparison.py"]
        s1 = central(step, "c13 no input.txt")
        kept_1 = table.read_bytes() == earlier
        s2 = central(step, "c13 no.txt", "no\n")
        kept_2 = table.read_bytes() == earlier
        s3 = central(step, "c13 yes.txt", "perhaps\nyes\n")
        replaced = table.read_bytes() == written_by_the_script
        s4 = central(step, "c13 again.txt")
        count = lambda log, start: len(lines_starting(logs / log, start))
        asked = lines_starting(logs / "c13 no input.txt", "confirmation needed |")
        runs = (s1 == 1 and s2 == 1 and s3 == 1 and s4 == 0 and kept_1 and kept_2 and replaced
                and len(asked) == 1 and "08 Plain first comparison/plain_comparison.py has given earlier output other content" in asked[0] and "files=1: Plain first comparison.md" in asked[0]
                and any("no input could be read" in ln for ln in lines_starting(logs / "c13 no input.txt", "confirmation |")) and count("c13 no input.txt", "earlier output put back |") == 1 and count("c13 no input.txt", "DIFFERENT |") == 1
                and any(ln.endswith("answer read=no | denied") for ln in lines_starting(logs / "c13 no.txt", "confirmation |")) and count("c13 no.txt", "earlier output put back |") == 1
                and sum("not an answer" in ln for ln in lines_starting(logs / "c13 yes.txt", "confirmation |")) == 1 and any(ln.endswith("| approved") for ln in lines_starting(logs / "c13 yes.txt", "confirmation |")) and count("c13 yes.txt", "earlier output put back |") == 0
                and count("c13 again.txt", "SAME |") == 1 and count("c13 again.txt", "confirmation") == 0)
        list_path = root / "Central script" / "records" / "hashes in force.sha256"
        l0 = central(["hashes", "--write"], "c13 list unchanged.txt")                    # the files are as the list of C12 says: nothing to write, no question
        first = ds.sha256_file(list_path)
        target = root / "Analysis" / "27 Lines at 5 percent" / "threshold_rule.py"
        target.write_text(target.read_text(encoding="utf-8") + "# a line added by the test: it changes the SHA-256 of this file and nothing that the file does\n", encoding="utf-8")
        l1 = central(["hashes", "--write"], "c13 list no input.txt")
        l2 = central(["hashes", "--write"], "c13 list no.txt", "n\n")
        list_kept = ds.sha256_file(list_path) == first
        l3 = central(["hashes", "--write"], "c13 list yes.txt", "YES\n")
        l4 = central(["hashes"], "c13 list compare.txt")
        lists = (l0 == 0 and count("c13 list unchanged.txt", "confirmation") == 0 and count("c13 list unchanged.txt", "list unchanged") == 1 and l1 == 2 and l2 == 2 and list_kept
                 and count("c13 list no input.txt", "confirmation needed | the list of hashes in force exists with other content") == 1 and count("c13 list no input.txt", "list NOT written") == 1 and count("c13 list no.txt", "list NOT written") == 1
                 and l3 == 0 and ds.sha256_file(list_path) != first and count("c13 list yes.txt", "list written anew after the person's yes") == 1 and l4 == 0)
        results.append(report(runs and lists, "C13",
                              "earlier output is overwritten only after a typed yes. A table that has other content than its script writes: the central script runs the script, names the table and asks; without an answer and after the answer no the table has its earlier content again; "
                              "after a line that is no answer and then the answer yes it has the content the script wrote; a further run writes the same content and asks nothing. The list of hashes in force: writing it from unchanged files writes nothing and asks nothing; "
                              "once a file differs, without an answer and after the answer no the list is as it was, with status 2, and after the answer yes it is written anew and no file differs from it",
                              f"exit status of the four runs={(s1, s2, s3, s4)} table kept without an answer={kept_1} after no={kept_2} replaced after yes={replaced} | exit status of the writings of the list={(l0, l1, l2, l3)} list kept without a yes={list_kept} comparison after the yes={l4}"))
    finally:
        shutil.rmtree(sandbox, ignore_errors=True)   # the sandbox was created by this run (it did not exist before) and holds copies of the original data
    print(f"tests | total={len(results)} passed={sum(results)} failed={len(results) - sum(results)} | sandbox deleted={not sandbox.exists()}")
    return 0 if results and all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
