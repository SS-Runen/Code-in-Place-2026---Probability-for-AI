#!/usr/bin/env python3
"""Tests of the checks in split_pipeline.py.

Part 1  independent recomputation on the built splits
    I1  the side of every unit, computed again with separate code (standard library only)
    I2  every row map agrees with the unit table, and numbers its rows 1..n
    I3  each CSV copy holds, line for line, the text pandas writes for those rows of the original
    I4  the assignment does not depend on the order of the input rows

Part 2  mutation test in a sandbox
    Four small datasets (the largest file is 6 MB) are copied to a sandbox, split there, and then damaged in one way at a
    time. Every damage must make "verify" fail with the expected check. For some damages part 1
    is run on the damaged sandbox as well and must fail with the expected check (I1, I2 or I3; I4
    has no damage of its own). After the last one the sandbox is restored and "verify" must pass
    again. Nothing in the project is written.

    python -I test_split_checks.py --sandbox <new empty folder outside the project>
    python -I test_split_checks.py --part 1
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import json
import random
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
PIPELINE = HERE / "split_pipeline.py"
DOWNLOADS = HERE.parent.parent / "Data downloads"   # the originals lie beside the method folder, shared by all analysis methods
SPLITS = HERE.parent / "Data splits"
SIDE_DIR = {"training": "training", "test": "test (locked)"}
CHUNK_CELLS = 1_000_000           # cells of the original held in memory at a time in I3
MAX_SANDBOX_FILE_BYTES = 64 << 20   # the damage helpers read a sandbox file whole; larger files are refused

RESULTS: list[bool] = []


def report(ok: bool, check_id: str, sample: str, label: str, data: str = "") -> None:
    RESULTS.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'} | {check_id} | {sample} | {label} | {data}", flush=True)


def read_rows(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


# ---------------------------------------------------------------------------------------------
# Part 1: independent recomputation
# ---------------------------------------------------------------------------------------------
def part1(downloads: Path, splits: Path) -> None:
    info = json.loads((splits / "build_info.json").read_text(encoding="utf-8"))
    salt = info["salt"]
    num, den = (int(x) for x in info["test_fraction"].split("/"))
    recorded = read_rows(splits / "split_files.csv")

    # I1: the rule of the README, written again without pandas and without the pipeline's functions.
    for name in info["datasets"]:
        units = read_rows(splits / "units" / f"{name}.units.csv")
        key = lambda u: hashlib.sha256((salt + "|" + name + "|" + u["unit_id"]).encode("utf-8")).hexdigest()
        wrong_key = sum(1 for u in units if key(u) != u["key_sha256"])
        strata: dict[str, list[dict]] = {}
        for u in units:
            strata.setdefault(u["stratum"], []).append(u)
        wrong_side = 0
        for members in strata.values():
            members.sort(key=lambda u: (key(u), u["unit_id"]))
            n_test = (2 * len(members) * num + den) // (2 * den)
            wrong_side += sum(1 for i, u in enumerate(members) if u["split"] != ("test" if i < n_test else "training"))
        report(wrong_key == 0 and wrong_side == 0, "I1", name, "side of every unit equals a separate computation of the rule",
               f"units={len(units)} strata={len(strata)} keys that differ={wrong_key} sides that differ={wrong_side}")

    # I2: row maps against unit tables.
    for name in info["datasets"]:
        side_of = {u["unit_id"]: (u["stratum"], u["split"]) for u in read_rows(splits / "units" / f"{name}.units.csv")}
        maps = sorted((splits / "row_maps" / name).glob("*.rows.csv"))
        rows = bad = misnumbered = 0
        for m in maps:
            for i, r in enumerate(read_rows(m), start=1):
                rows += 1
                bad += side_of.get(r["unit_id"]) != (r["stratum"], r["split"])
                misnumbered += r["orig_row"] != str(i)
        report(bad == 0 and misnumbered == 0, "I2", name, "every row of every row map has the stratum and side of its unit; rows are numbered 1..n",
               f"row maps={len(maps)} rows={rows} rows that disagree={bad} rows numbered otherwise={misnumbered}")

    # I3: text identity of the CSV copies. The original is read again here and written to text in
    # memory; the copies are read as plain text, without any parsing.
    for rec in recorded:
        if rec["role"] != "data copy" or rec["split"] != "training":
            continue
        name, out_name = rec["dataset"], Path(rec["path"]).name
        schema = json.loads((splits / "schemas" / name / (out_name + ".schema.json")).read_text(encoding="utf-8"))
        if schema["copy_format"] != "CSV of stored values":
            continue
        src = downloads / schema["source_file"]
        dtypes = {c["name"]: c["dtype"] for c in schema["columns"]}
        numeric = {n: t for n, t in dtypes.items() if t != "str"}
        chunk_rows = max(1, CHUNK_CELLS // len(dtypes))   # bounded memory: one chunk of the original at a time
        if src.suffix.lower() == ".dta":
            reader = pd.read_stata(src, convert_categoricals=False, convert_dates=False, chunksize=chunk_rows)
        else:
            reader = pd.read_sas(src, format="xport", encoding="latin-1", chunksize=chunk_rows)
        sides = [r["split"] for r in read_rows(splits / "row_maps" / name / (out_name + ".rows.csv"))]
        copies = {side: open(splits / SIDE_DIR[side] / name / out_name, encoding="utf-8", newline="") for side in ("training", "test")}
        try:
            header = ",".join(dtypes) + "\n"
            ok = all(fh.readline() == header for fh in copies.values())
            i = 0
            with reader:
                for chunk in reader:
                    lines = chunk.astype(numeric).to_csv(index=False, header=False, lineterminator="\n").split("\n")[:-1]
                    ok = ok and len(lines) == len(chunk)   # false if a text cell held a line break
                    for ln in lines:
                        ok = ok and i < len(sides) and copies[sides[i]].readline() == ln + "\n"
                        i += 1
            ok = ok and i == len(sides) and all(fh.readline() == "" for fh in copies.values())
        finally:
            for fh in copies.values():
                fh.close()
        report(ok, "I3", f"{name}/{out_name}", "both copies hold, line for line, the text written for their rows of the original",
               f"rows={i} columns={len(dtypes)}")

    # I4: order independence, using the pipeline's own assignment function on shuffled input.
    spec = importlib.util.spec_from_file_location("split_pipeline", PIPELINE)
    sp = importlib.util.module_from_spec(spec)
    sys.modules["split_pipeline"] = sp
    spec.loader.exec_module(sp)
    for name in info["datasets"]:
        pairs = []
        for m in sorted((splits / "row_maps" / name).glob("*.rows.csv")):
            pairs += [(r["unit_id"], r["stratum"]) for r in read_rows(m)]
        random.Random(20261119).shuffle(pairs)
        fresh = sp.assign_units(pd.DataFrame(pairs, columns=["unit_id", "stratum"]).astype("object"), name, salt, num, den)
        stored = read_rows(splits / "units" / f"{name}.units.csv")
        same = [tuple(r.values()) for r in stored] == [tuple(map(str, t)) for t in fresh.itertuples(index=False)]
        report(same, "I4", name, "assignment from rows in shuffled order equals the stored unit table", f"rows={len(pairs)} units={len(stored)}")


# ---------------------------------------------------------------------------------------------
# Part 2: mutation test
# ---------------------------------------------------------------------------------------------
SANDBOX_DATASETS = {
    "uganda_hiv_retesting": "Chamie 2021 Uganda (Harvard Dataverse)",
    "in_it_to_quit": "I2Q - Dataverse Files",
    "nhanes_2017_2018": "NHANES 2017-2018 (CDC NCHS)",
    "rand_hie_extract": "RAND HIE teaching extract (Rdatasets)",
}


def pipeline(command: str, dl: Path, sp: Path, *extra: str) -> tuple[int, set[str], str]:
    r = subprocess.run([sys.executable, "-I", "-B", str(PIPELINE), command, "--downloads", str(dl), "--splits", str(sp), *extra],   # -B since 2026-11-22: without it this left a cache folder in the pipeline folder
                       capture_output=True, text=True, stdin=subprocess.DEVNULL)   # no input since 2026-11-22: a question of the build counts as denied at once and nothing waits for a person who could not see it
    failed = {line.split(" | ")[1] for line in r.stdout.splitlines() if line.startswith("FAIL")}
    return r.returncode, failed, r.stdout + r.stderr


def part1_failures(dl: Path, sp: Path) -> set[str]:
    r = subprocess.run([sys.executable, "-I", "-B", str(Path(__file__).resolve()), "--part", "1", "--downloads", str(dl), "--splits", str(sp)],
                       capture_output=True, text=True)
    return {line.split(" | ")[1] for line in r.stdout.splitlines() if line.startswith("FAIL")}


def text_lines(p: Path) -> list[str]:
    """Lines of a small sandbox file. Refuses files above MAX_SANDBOX_FILE_BYTES."""
    if p.stat().st_size > MAX_SANDBOX_FILE_BYTES:
        raise SystemExit(f"STOP: {p} is larger than {MAX_SANDBOX_FILE_BYTES} bytes")
    return p.read_text(encoding="utf-8").split("\n")


def put_lines(p: Path, lines: list[str]) -> None:
    p.write_text("\n".join(lines), encoding="utf-8", newline="")


def set_field(line: str, index: int, value: str) -> str:
    fields = line.split(",")
    fields[index] = value
    return ",".join(fields)


def rehash(sp: Path, *paths: Path, rows_delta: dict | None = None) -> None:
    """Update the recorded SHA-256, size and row count of generated files (used by the 'consistent' damages)."""
    p = sp / "split_files.csv"
    rows = read_rows(p)
    for r in rows:
        for q in paths:
            if r["path"] == q.relative_to(sp).as_posix():
                r["sha256"] = hashlib.sha256(q.read_bytes()).hexdigest()
                r["bytes"] = str(q.stat().st_size)
                if rows_delta and q in rows_delta:
                    r["rows"] = str(int(r["rows"]) + rows_delta[q])
    with open(p, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def mutations(dl: Path, sp: Path) -> list[dict]:
    ug_dir = dl / SANDBOX_DATASETS["uganda_hiv_retesting"]
    ug_dta = ug_dir / "aim3trial_final.dta"
    mort = dl / SANDBOX_DATASETS["nhanes_2017_2018"] / "NHANES_2017_2018_MORT_2019_PUBLIC.dat"
    rand = dl / SANDBOX_DATASETS["rand_hie_extract"] / "RandHIE.csv"
    cot = {s: sp / SIDE_DIR[s] / "nhanes_2017_2018" / "COT_J.csv" for s in SIDE_DIR}
    mort_copy = {s: sp / SIDE_DIR[s] / "nhanes_2017_2018" / mort.name for s in SIDE_DIR}
    rand_copy = {s: sp / SIDE_DIR[s] / "rand_hie_extract" / "RandHIE.csv" for s in SIDE_DIR}
    ug_copy = {s: sp / SIDE_DIR[s] / "uganda_hiv_retesting" / "aim3trial_final.csv" for s in SIDE_DIR}
    ug_units = sp / "units" / "uganda_hiv_retesting.units.csv"
    ug_map = sp / "row_maps" / "uganda_hiv_retesting" / "aim3trial_final.csv.rows.csv"
    cot_schema = sp / "schemas" / "nhanes_2017_2018" / "COT_J.csv.schema.json"
    cot_map = sp / "row_maps" / "nhanes_2017_2018" / "COT_J.csv.rows.csv"
    i2q_test = sp / SIDE_DIR["test"] / "in_it_to_quit" / "I2Q_Tables_Data.csv"
    i2q_codes = sp / SIDE_DIR["training"] / "in_it_to_quit" / "I2Q_Tables_Data.csv.missing_codes.csv"
    baseline = sp / "originals.sha256"
    build_info = sp / "build_info.json"
    recorded = sp / "split_files.csv"
    extra_note = sp / SIDE_DIR["test"] / "uganda_hiv_retesting" / "notes.txt"
    extra_data = ug_dir / "extra_copy.dta"
    dictionary = ug_dir / "IBIS Health AIM3 Data Dictionary_12apr2021_PLOSupload.xlsx"

    def flip_byte(p: Path) -> None:
        b = bytearray(p.read_bytes())
        b[len(b) // 2] ^= 0x01
        p.write_bytes(bytes(b))

    def mort_status(p: Path) -> None:   # first line of an eligible adult: mortstat 0 <-> 1 (column 16)
        lines = p.read_bytes().splitlines(keepends=True)
        i = next(k for k, ln in enumerate(lines) if ln[14:15] == b"1" and ln[15:16] in (b"0", b"1"))
        lines[i] = lines[i][:15] + (b"1" if lines[i][15:16] == b"0" else b"0") + lines[i][16:]
        p.write_bytes(b"".join(lines))

    def edit(p: Path, fn) -> None:
        lines = text_lines(p)
        fn(lines)
        put_lines(p, lines)

    def change_cell(lines):   # second data row, second column (LBXCOT)
        lines[2] = set_field(lines[2], 1, "999.5")

    def swap(lines):
        assert lines[2] != lines[3]
        lines[2], lines[3] = lines[3], lines[2]

    def move_row() -> None:   # last row of the test copy goes to the end of the training copy
        te, tr = text_lines(cot["test"]), text_lines(cot["training"])
        row = te.pop(-2)
        tr.insert(-1, row)
        put_lines(cot["test"], te)
        put_lines(cot["training"], tr)

    def flip_unit_side(lines):   # unit table columns: unit_id, stratum, key_sha256, split
        lines[1] = set_field(lines[1], 3, "training" if lines[1].endswith(",test") else "test")

    def change_key(lines):
        f = lines[2].split(",")
        f[2] = ("0" if f[2][0] != "0" else "1") + f[2][1:]
        lines[2] = ",".join(f)

    def schema_type(p: Path) -> None:
        sc = json.loads(p.read_text(encoding="utf-8"))
        col = next(c for c in sc["columns"] if c["name"] == "LBXCOT")
        assert col["dtype"] == "float64"
        col["dtype"] = "float32"
        p.write_text(json.dumps(sc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    def baseline_digit(lines):
        lines[0] = ("0" if lines[0][0] != "0" else "1") + lines[0][1:]

    def code_letter(lines):
        assert lines[1].endswith(".r")
        lines[1] = lines[1][:-2] + ".a"

    def rand_field(column: str, value_fn):   # change one field of the second data line of the original text file
        def fn(lines):
            names = lines[0].replace('"', "").split(",")
            i = names.index(column)
            f = lines[2].split(",")
            f[i] = value_fn(f[i])
            lines[2] = ",".join(f)
        return fn

    def consistent_cell() -> None:   # a changed cell, with the recorded hash changed to match
        edit(cot["training"], change_cell)
        rehash(sp, cot["training"])

    def consistent_move() -> None:   # one training unit moved to the test side everywhere, hashes updated
        units = text_lines(ug_units)
        k = next(i for i in range(1, len(units)) if units[i].endswith(",training"))
        unit = units[k].split(",")[0]
        units[k] = set_field(units[k], 3, "test")
        put_lines(ug_units, units)
        rows = text_lines(ug_map)   # columns: orig_row, unit_id, stratum, split
        body = [r.split(",") for r in rows[1:-1]]
        j = next(i for i, r in enumerate(body) if r[1] == unit)
        pos_train = sum(1 for r in body[:j] if r[3] == "training")
        pos_test = sum(1 for r in body[:j] if r[3] == "test")
        body[j][3] = "test"
        put_lines(ug_map, [rows[0]] + [",".join(r) for r in body] + [""])
        tr, te = text_lines(ug_copy["training"]), text_lines(ug_copy["test"])
        line = tr.pop(1 + pos_train)
        te.insert(1 + pos_test, line)
        put_lines(ug_copy["training"], tr)
        put_lines(ug_copy["test"], te)
        rehash(sp, ug_units, ug_map, ug_copy["training"], ug_copy["test"],
               rows_delta={ug_copy["training"]: -1, ug_copy["test"]: +1})

    def cut_in_half(p: Path) -> None:
        b = p.read_bytes()
        p.write_bytes(b[: len(b) // 2])

    def M(mid, label, targets, apply, expect, forbid=(), part1=()):
        return {"id": mid, "label": label, "targets": targets, "apply": apply,
                "expect": set(expect), "forbid": set(forbid), "part1": set(part1)}

    return [
        M("M01", "original Stata file: one bit changed", [ug_dta], lambda: flip_byte(ug_dta), {"O1"}),
        M("M02", "original fixed-width file: one mortality status changed", [mort], lambda: mort_status(mort), {"O1", "S2"}),
        M("M03", "original text file: one spending value changed", [rand],
          lambda: edit(rand, rand_field("meddol", lambda v: "123456.5")), {"O1", "S2"}),
        M("M04", "original text file: the plan of one row changed", [rand],
          lambda: edit(rand, rand_field("plan", lambda v: "2" if v != "2" else "3")), {"O1", "A"}),
        M("M05", "original file removed", [dictionary], lambda: dictionary.unlink(), {"O1"}),
        M("M06", "data file added to the originals without a tag", [extra_data], lambda: shutil.copyfile(ug_dta, extra_data), {"O3"}),
        M("M07", "baseline: one recorded hash changed", [baseline], lambda: edit(baseline, baseline_digit), {"O1"}),
        M("M08", "training copy: one number changed", [cot["training"]], lambda: edit(cot["training"], change_cell), {"S2", "S6"}, {"S1"}, part1={"I3"}),
        M("M09", "test copy: one number changed", [cot["test"]], lambda: edit(cot["test"], change_cell), {"S2", "S6"}, {"S1"}),
        M("M10", "training copy: one row removed", [cot["training"]], lambda: edit(cot["training"], lambda l: l.pop(3)), {"S1", "S2", "S6"}),
        M("M11", "training copy: one row repeated", [cot["training"]], lambda: edit(cot["training"], lambda l: l.insert(3, l[3])), {"S1", "S2", "S6"}),
        M("M12", "training copy: two rows swapped", [cot["training"]], lambda: edit(cot["training"], swap), {"S2", "S6"}, {"S1"}),
        M("M13", "one row moved from the test copy to the training copy", [cot["training"], cot["test"]], move_row, {"S1", "S6"}),
        M("M14", "fixed-width test copy: one mortality status changed", [mort_copy["test"]], lambda: mort_status(mort_copy["test"]), {"S2", "S6"}, {"S1"}),
        M("M15", "text training copy: header changed", [rand_copy["training"]],
          lambda: edit(rand_copy["training"], lambda l: l.__setitem__(0, l[0].replace("plan", "plam", 1))), {"S2", "S6"}),
        M("M16", "text training copy: two rows swapped", [rand_copy["training"]], lambda: edit(rand_copy["training"], swap), {"S2", "S6"}, {"S1"}),
        M("M17", "copy file removed", [i2q_test], lambda: i2q_test.unlink(), {"S1", "S2", "S6"}),
        M("M18", "file added to the test folder", [extra_note], lambda: extra_note.write_text("note\n", encoding="utf-8"), {"S7"}),
        M("M19", "missing-code file: one code changed", [i2q_codes], lambda: edit(i2q_codes, code_letter), {"S2m", "S6"}),
        M("M20", "schema: stored type of one column changed", [cot_schema], lambda: schema_type(cot_schema), {"S2", "S6"}),
        M("M21", "unit table: side of one unit changed", [ug_units], lambda: edit(ug_units, flip_unit_side), {"S5", "S4", "S6"}, part1={"I1", "I2"}),
        M("M22", "unit table: one key changed", [ug_units], lambda: edit(ug_units, change_key), {"S5", "S6"}, part1={"I1"}),
        M("M23", "row map: side of one row changed", [ug_map],
          lambda: edit(ug_map, lambda l: l.__setitem__(1, set_field(l[1], 3, "training" if l[1].endswith(",test") else "test"))), {"S5", "S1", "S6"}, part1={"I2"}),
        M("M24", "row map: unit of one row changed to the next row's unit", [ug_map],
          lambda: edit(ug_map, lambda l: l.__setitem__(1, set_field(l[1], 1, l[2].split(",")[1]))), {"S5", "S6"}),
        M("M25", "copy changed and its recorded hash changed to match", [cot["training"], recorded], consistent_cell, {"S2"}, {"S6", "S1"}),
        M("M26", "one unit moved to the other side in every file, recorded hashes changed to match",
          [ug_units, ug_map, ug_copy["training"], ug_copy["test"], recorded], consistent_move, {"S5", "S4"}, {"S1", "S2", "S3", "S6"}, part1={"I1"}),
        M("M27", "row map of one file of a three-file dataset: side of one person changed", [cot_map],
          lambda: edit(cot_map, lambda l: l.__setitem__(1, set_field(l[1], 3, "training" if l[1].endswith(",test") else "test"))),
          {"S3", "S5", "S6"}, part1={"I2"}),
        M("M28", "original Stata file cut in half", [ug_dta], lambda: cut_in_half(ug_dta), {"O1", "E"}),
        M("M29", "build record: the seed text of the split changed", [build_info],
          lambda: build_info.write_text(build_info.read_text(encoding="utf-8").replace('-split-v1"', '-split-v2"'), encoding="utf-8"), {"S0", "S5"}, part1={"I1"}),
    ]


def part2(downloads: Path, sandbox: Path) -> None:
    project = HERE.parent.resolve()
    sandbox = sandbox.resolve()
    if sandbox == project or project in sandbox.parents or sandbox in project.parents:
        raise SystemExit("STOP: the sandbox must be outside the project folder")
    if sandbox.exists() and any(sandbox.iterdir()):
        raise SystemExit("STOP: the sandbox folder must be new or empty")
    dl, sp = sandbox / "downloads", sandbox / "splits"
    for folder in SANDBOX_DATASETS.values():
        shutil.copytree(downloads / folder, dl / folder)
    code, _, out = pipeline("baseline", dl, sp)
    report(code == 0, "P0", "sandbox", "baseline command exits with status 0", f"exit={code}")
    code, failed, out = pipeline("build", dl, sp, "--only", ",".join(SANDBOX_DATASETS))
    report(code == 0 and not failed, "P0", "sandbox", "build command exits with status 0 and no failed check", f"exit={code} failed={sorted(failed)}")
    code, failed, out = pipeline("verify", dl, sp)
    n_checks = sum(1 for line in out.splitlines() if line.startswith(("PASS", "FAIL")))
    report(code == 0 and not failed, "P1", "sandbox, undamaged", "verify passes before any damage", f"exit={code} checks={n_checks} failed={sorted(failed)}")

    detected = 0
    muts = mutations(dl, sp)
    for m in muts:
        for t in m["targets"]:
            assert sandbox in t.resolve().parents, t
        before = {t: (t.read_bytes() if t.exists() else None) for t in m["targets"]}
        m["apply"]()
        code, failed, out = pipeline("verify", dl, sp)
        failed1 = part1_failures(dl, sp) if m["part1"] else set()
        for t, data in before.items():   # restore
            if data is None:
                t.unlink(missing_ok=True)
            else:
                t.write_bytes(data)
        ok = code != 0 and m["expect"] <= failed and not (m["forbid"] & failed) and m["part1"] <= failed1
        detected += ok
        RESULTS.append(ok)
        print(f"{'DETECTED' if ok else 'MISSED'} | {m['id']} | {m['label']} | exit={code} | failed checks={','.join(sorted(failed))} "
              f"| must fail={','.join(sorted(m['expect']))} | must pass={','.join(sorted(m['forbid'])) or '-'} "
              f"| part 1 failed={','.join(sorted(failed1)) or '-'} | part 1 must fail={','.join(sorted(m['part1'])) or '-'}", flush=True)
    code, failed, out = pipeline("verify", dl, sp)
    report(code == 0 and not failed, "P2", "sandbox, restored", "verify passes again after the last damage was undone", f"exit={code} failed={sorted(failed)}")
    print(f"mutations | total={len(muts)} detected={detected} missed={len(muts) - detected}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--part", choices=["1", "2", "both"], default="both")
    ap.add_argument("--downloads", type=Path, default=DOWNLOADS)
    ap.add_argument("--splits", type=Path, default=SPLITS)
    ap.add_argument("--sandbox", type=Path)
    a = ap.parse_args()
    if a.part in ("1", "both"):
        part1(a.downloads.resolve(), a.splits.resolve())
    if a.part in ("2", "both"):
        if not a.sandbox:
            raise SystemExit("STOP: part 2 needs --sandbox <new empty folder outside the project>")
        part2(a.downloads.resolve(), a.sandbox)
    print(f"results | total={len(RESULTS)} passed={sum(RESULTS)} failed={len(RESULTS) - sum(RESULTS)}")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
