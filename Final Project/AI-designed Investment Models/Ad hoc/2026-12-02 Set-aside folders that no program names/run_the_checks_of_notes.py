#!/usr/bin/env python3
"""Runs every check program of `Ad hoc/` (files named check_*.py) on the files of this computer as they stand, one at a time, and prints for each its exit code, its time, the lines
that say a check failed or was refused, and its last line. Labels and data only. The checks of notes write nothing; the column check
(`Ad hoc/2026-11-30 Partial run and data quality check/check_columns.py`) writes a profile into a file that git holds, so it is left out; so is this folder.

Written by the AI (Claude Opus 5.5) on 2026-12-02 for the student's question of 12:18:55 (decision record, entry 513): a check that fails on the tables in force may need
a table that was set aside, if its note describes an earlier state. Each check runs under a cap on its address space (4 GB) and a time limit (600 seconds), with the
variant folder as its working folder. Two checks start other programs: `General tools/test_economy_files.py` (a temporary folder that removes itself) and
`Ad hoc/2026-11-27 Extraction check preparation and jurisdiction scan/allocation_and_draw.py` without a seed text (it writes nothing then).
"""
from __future__ import annotations

import resource
import subprocess
import sys
import time
from pathlib import Path

VARIANT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
LEFT_OUT = {VARIANT / "Ad hoc" / "2026-11-30 Partial run and data quality check" / "check_columns.py"}
CAP, LIMIT = 4 * 1024 ** 3, 600
MARKS = ("FAIL", "fail |", "| fail", "refused", "Traceback", "Error", "error:")


def cap() -> None:
    _soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    resource.setrlimit(resource.RLIMIT_AS, (CAP if hard == resource.RLIM_INFINITY else min(CAP, hard), hard))


def main() -> int:
    checks = sorted(path for path in (VARIANT / "Ad hoc").rglob("check_*.py") if path not in LEFT_OUT and HERE not in path.parents)
    print(f"checks | {len(checks)} | left out | {', '.join(str(path.relative_to(VARIANT)) for path in sorted(LEFT_OUT))}")
    summary = {"0": 0, "other": 0}
    for path in checks:
        start = time.monotonic()
        try:
            done = subprocess.run([sys.executable, "-I", "-B", str(path)], cwd=VARIANT, capture_output=True, text=True, timeout=LIMIT, preexec_fn=cap)
            code, output = str(done.returncode), (done.stdout + done.stderr)
        except subprocess.TimeoutExpired:
            code, output = "time limit", ""
        lines = [line for line in output.splitlines() if line.strip()]
        summary["0" if code == "0" else "other"] += 1
        print(f"check | {path.relative_to(VARIANT)} | exit {code} | seconds {time.monotonic() - start:.0f} | last line | {lines[-1][:300] if lines else '(none)'}")
        for line in [line for line in lines if any(mark in line for mark in MARKS)][:8]:
            print(f"  says | {line[:400]}")
    print(f"total | exit 0 | {summary['0']} | other | {summary['other']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
