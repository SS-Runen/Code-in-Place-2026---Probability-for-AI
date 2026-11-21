#!/usr/bin/env python3
"""Check the numbers written in README.md and in the download manifest against the generated files and the saved run outputs.

Each line names the statement that is tested and the value computed from the files.
Exit status 1 if any statement does not match. All files read here are small tables and logs
whose sizes are limited by the limits of split_pipeline.py.

    python -I check_readme_numbers.py
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPLITS = HERE.parent / "Data splits"
RECORDS = HERE / "records"
README = (HERE / "README.md").read_text(encoding="utf-8")
MANIFEST = (HERE.parent.parent / "Data downloads" / "Download manifest.md").read_text(encoding="utf-8")
SUMMARY = (SPLITS / "Split summary.md").read_text(encoding="utf-8")
RESULTS: list[bool] = []


def rows(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def check(ok: bool, label: str, data: str) -> None:
    RESULTS.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'} | {label} | {data}")


def readme_row(start: str) -> str:
    """The one table row of the README that begins with the given text ('' if none or several)."""
    found = [ln for ln in README.splitlines() if ln.startswith(start)]
    return found[0] if len(found) == 1 else ""


# README section 3: units per dataset (training / test).
units = {p.name.removesuffix(".units.csv"): rows(p) for p in sorted((SPLITS / "units").glob("*.units.csv"))}
for name, u in units.items():
    tr, te = sum(r["split"] == "training" for r in u), sum(r["split"] == "test" for r in u)
    want = f"| {tr:,} / {te:,} |"
    check(readme_row(f"| `{name}` |").endswith(want), f"README section 3, row {name}: units training / test", want)


def stratum(name: str, text: str) -> tuple[int, int, int]:
    g = [r for r in units[name] if r["stratum"] == text]
    return len(g), sum(r["split"] == "training" for r in g), sum(r["split"] == "test" for r in g)


n, tr, te = stratum("cares_philippines", "deposit account not in the survey files")
check(f"{n} accounts appear only in the deposit files" in README, "README section 3: CARES accounts only in the deposit files", str(n))
n, tr, te = stratum("seguro_popular_mexico", "matched pairs of study clusters")
check(f"The {n} study pairs are split {tr} / {te}." in README, "README section 3: Seguro Popular study pairs", f"{n}: {tr} / {te}")
check(f"{te} test pairs" in README, "README sections 3 and 10: Seguro Popular test pairs", str(te))
n, tr, te = stratum("seguro_popular_mexico", "clusters outside the 100 study clusters")
check(f"{n} clusters outside the study; they are split {tr} / {te}" in README, "README section 3: Seguro Popular clusters outside the study", f"{n}: {tr} / {te}")
n, tr, te = stratum("kenya_malaria_subsidy", "household not in the main file")
check(f"{n} household numbers occur only in the follow-up file" in README and f"{n} of its 2,660 household numbers are not in the main file" in MANIFEST,
      "README section 3 and manifest: Kenya households only in the follow-up file", str(n))
te_i2q = sum(r["split"] == "test" for r in units["in_it_to_quit"])
te_ug = sum(r["split"] == "test" for r in units["uganda_hiv_retesting"])
check(f"{te_i2q} participants (In It To Quit) and {te_ug} (Uganda)" in README and f"In It To Quit has {te_i2q} test participants, Uganda {te_ug}" in README,
      "README sections 3 and 10: the two smallest test sets", f"{te_i2q}, {te_ug}")

# The family-like groups of the RAND extract, from the saved verify output.
verify_out = (RECORDS / "verify output.txt").read_text(encoding="utf-8")
m = re.search(r"rand_hie_extract \| every person \(zper\) falls in exactly one family-like group \| persons=(\d+) in two groups=0 groups=(\d+)", verify_out)
persons, groups = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
check(f"{groups:,} such groups for {persons:,} people" in README and f"{groups:,} family-like groups for {persons:,} people" in MANIFEST,
      "README section 3 and manifest: RAND family-like groups and people", f"{groups:,} groups, {persons:,} people")
m = re.search(r"oregon_health_insurance \| lottery result is the same for all members of a household \| households=(\d+) with two results=0", verify_out)
check(bool(m) and f"{int(m.group(1)):,} households. Lottery result" in MANIFEST, "manifest: Oregon households", m.group(1) if m else "not found")
m = re.search(r"seguro_popular_mexico \| ALL.csv: every household's cluster is in the pair list \| households=(\d+) not found=0", verify_out)
check(bool(m) and f"for all {int(m.group(1)):,} households" in MANIFEST, "manifest: Seguro Popular households", m.group(1) if m else "not found")

# README section 4: files split, and the extended missing codes.
tags = rows(SPLITS / "file_tags.csv")
n_split = sum(r["tag"] == "data: split into training and test copies" for r in tags)
check(f"{n_split} of the {len(tags)} original files are split" in README, "README section 4: files split of all original files", f"{n_split} of {len(tags)}")
codes = []
for p in sorted(SPLITS.glob("*/in_it_to_quit/I2Q_Tables_Data.csv.missing_codes.csv")):
    codes += rows(p)
others = sorted(p.as_posix() for p in SPLITS.glob("*/*/*.missing_codes.csv") if "in_it_to_quit" not in p.parts)
check(f"{len(codes)} cells with `.r`, all in `b_smk_quit_times`" in README and {r["code"] for r in codes} == {".r"}
      and {r["variable"] for r in codes} == {"b_smk_quit_times"} and not others,
      "README section 4: extended missing codes", f"cells={len(codes)} codes={sorted({r['code'] for r in codes})} variables={sorted({r['variable'] for r in codes})} other files with codes={len(others)}")

# README sections 2 and 8: generated files and the checks of a verify run.
generated = rows(SPLITS / "split_files.csv")
check(f"({len(generated)} in all)" in README and f"all {len(generated)} generated files OK" in README and f"1 ({len(generated)} files)" in README,
      "README sections 2 and 8: number of generated files", str(len(generated)))
check(f"all {len(tags)} original files and" in README and f"1 ({len(tags)} files)" in README, "README section 8: number of original files", str(len(tags)))
run_checks = Counter(m.group(1) for m in re.finditer(r"^(?:PASS|FAIL) \| (\w+) \|", verify_out, flags=re.M))
for cid, count in sorted(run_checks.items()):
    check(bool(re.search(rf"\| {count}(?: \(\d+ files\))? \|$", readme_row(f"| {cid} |"))), f"README section 8, row {cid}: checks in a verify run", str(count))
check(readme_row("| E |").endswith("| 0 |") and "E" not in run_checks, "README section 8, row E: checks in a verify run", "0")
total = sum(run_checks.values())
failed = len(re.findall(r"^FAIL \|", verify_out, flags=re.M))
check(f"`verify`: {total - failed} of {total} checks passed" in README and failed == 0, "README section 8: verify result", f"{total - failed} of {total}")
built = len(re.findall(r"^\| (?:PASS|FAIL) \|", SUMMARY, flags=re.M))
check(f"The build of {json.loads((SPLITS / 'build_info.json').read_text(encoding='utf-8'))['built_at'][-5:]} ran {built}" in README, "README section 8: checks run at build time", str(built))

# README section 8: results of the saved test runs.
tests_out = (RECORDS / "test output.txt").read_text(encoding="utf-8")
ind = Counter(m.group(1) for m in re.finditer(r"^PASS \| (I\d) \|", tests_out, flags=re.M))
for cid, count in sorted(ind.items()):
    check(readme_row(f"| {cid} |").endswith(f"| {count} |"), f"README section 8, row {cid}: independent recomputations", str(count))
n_ind = sum(ind.values())
check(f"Independent recomputation: {n_ind} of {n_ind} passed." in README and not re.search(r"^FAIL \| I\d", tests_out, flags=re.M),
      "README section 8: independent recomputation result", f"{n_ind} of {n_ind}")
det, miss = len(re.findall(r"^DETECTED \|", tests_out, flags=re.M)), len(re.findall(r"^MISSED \|", tests_out, flags=re.M))
check(f"Damages: {det} of {det + miss} detected." in README and miss == 0 and f"| M01–M{det + miss:02d} |" in README and f"{det + miss} kinds of damage" in README,
      "README section 8: damages detected", f"{det} of {det + miss}")
seen = set()
for line in tests_out.splitlines():
    if line.startswith("DETECTED"):
        for part in line.split(" | "):
            if part.startswith("failed checks=") or part.startswith("part 1 failed="):
                seen |= {x for x in part.split("=", 1)[1].split(",") if x and x != "-"}
all_ids = {"S0", "O1", "O2", "O3", "O4", "A", "E", "S1", "S2", "S2m", "S3", "S4", "S5", "S6", "S7", "I1", "I2", "I3", "I4"}
check(all_ids <= seen, "README section 8: every check id failed under at least one damage", f"ids seen to fail={len(seen & all_ids)} of {len(all_ids)} never seen to fail={sorted(all_ids - seen)}")
i4 = sum(1 for line in tests_out.splitlines() if line.startswith("DETECTED") and re.search(r"part 1 failed=[^|]*I4", line))
check(i4 == 4 and "it failed under four damages to the unit table or the build record" in README, "README section 8: damages under which I4 failed", str(i4))

# README sections 8, 12 and 13: the function tests.
fun = (RECORDS / "function test output.txt").read_text(encoding="utf-8")
groups_found = Counter(m.group(1)[0] for m in re.finditer(r"^PASS \| ([UDBL]\w*) \|", fun, flags=re.M))
for g, count in sorted(groups_found.items()):
    check(readme_row(f"| {g} |").endswith(f"| {count} |"), f"README section 8, group {g}: function tests", str(count))
f_total, f_fail = sum(groups_found.values()), len(re.findall(r"^FAIL \|", fun, flags=re.M))
check(f"Function tests: {f_total} of {f_total} passed." in README and f_fail == 0 and "SKIP" not in fun, "README section 8: function test result", f"{f_total} of {f_total}, skipped=0")
m = re.search(r"D3 \|.*runs=(\d+) runs that differ=0", fun)
check(bool(m) and f"({m.group(1)} runs)" in README, "README section 12, D3: runs", m.group(1) if m else "not found")
m = re.search(r"D4 \|.*units=(\d+) changed side=(\d+) expected about=(\d+)", fun)
check(bool(m) and f"{int(m.group(2)):,} of {int(m.group(1)):,} Oregon households change side" in README and f"about {int(m.group(3)):,}" in README,
      "README section 12, D4: units that change side under another seed", f"{m.group(2)} of {m.group(1)}, expected about {m.group(3)}" if m else "not found")
m = re.search(r"B1 \|.*chunks=(\d+) largest chunk cells=(\d+) limit=(\d+)", fun)
check(bool(m) and f"({m.group(1)} chunks, the largest {int(m.group(2)):,} cells)" in README and f"at most {int(m.group(3)):,} cells (`MAX_CHUNK_CELLS`)" in README,
      "README section 13, B1: chunks and the cell limit", f"chunks={m.group(1)} largest={m.group(2)} limit={m.group(3)}" if m else "not found")
m = re.search(r"B3 \|.*most rows in a file=(\d+) limit=(\d+) \| most columns=(\d+) limit=(\d+) \| most rows in a dataset=(\d+) limit=(\d+)", fun)
ok = bool(m) and all(s in README for s in (f"{int(m.group(5)):,} rows over nine files", f"The largest file has {int(m.group(1)):,} rows and the widest {m.group(3)} columns",
                                         f"at most {int(m.group(2)):,} rows (`MAX_ROWS_PER_FILE`)", f"{int(m.group(4)):,} columns (`MAX_COLUMNS`)", f"at most {int(m.group(6)):,} rows (`MAX_ROWS_PER_DATASET`)"))
check(ok, "README section 13, B3: largest file and dataset, and the limits", " ".join(m.groups()) if m else "not found")
m = re.search(r"B4 \|.*peak memory=(\d+) MB budget=(\d+) MB", fun)
check(bool(m) and f"peaks at {m.group(1)} MB, against a stated budget of {int(m.group(2)):,} MB" in README, "README section 13, B4: measured peak memory and budget",
      f"{m.group(1)} MB of {m.group(2)} MB" if m else "not found")

# Manifest: the table of numbers seen before the split is in the manifest and no longer in the README.
check("| Dataset | Computed from the whole file |" in MANIFEST and "| Dataset | Computed from the whole file |" not in README,
      "the table of numbers seen before the split is in the manifest only", f"in manifest={'| Dataset | Computed from the whole file |' in MANIFEST}")

print(f"results | total={len(RESULTS)} passed={sum(RESULTS)} failed={len(RESULTS) - sum(RESULTS)}")
sys.exit(0 if all(RESULTS) else 1)
