#!/usr/bin/env python3
"""Tests of `find_scales_in_report_text.py` on made-up texts. Written by the AI (Claude Opus 5.5) on 2026-12-01 (decision record, entry 484).
Each line: test id | what is tested | value found | value expected | pass or FAIL. The last line counts the tests and the failures. Exit code 1 if a test fails.
S01 writes one made-up text into a temporary folder, which is removed at the end.
"""
import importlib.util
import shutil
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


tool = load("find_scales_in_report_text")
reader = load("read_values_from_report_text")
results = []


def check(identifier: str, what: str, found, expected) -> None:
    results.append((identifier, what, found, expected))


TEXT = """=== DOCUMENT 10-K ===
1\tFORM 10-K
2\tSome Company Inc.
=== DOCUMENT EX-13 ===
3\tCONSOLIDATED BALANCE SHEETS
4\t(in thousands)
5\tDecember 31, 2010 2009
6\tCash $ 1,200 $ 1,000
7\tTotal assets $ 5,000 $ 4,000
8\tTotal liabilities 3,000 2,500
9\tTotal stockholders' equity 2,000 1,500
10\tTotal liabilities and stockholders' equity $ 5,000 $ 4,000
11\tCONSOLIDATED STATEMENTS OF OPERATIONS
12\t(Expressed in U.S. dollars)
13\tYear ended December 31, 2010 2009
14\tRevenue 900,000 800,000
15\tNet loss (250,000) (300,000)
16\tNet loss per share, basic $ (0.05) $ (0.06)
"""
folder = Path(tempfile.mkdtemp(prefix="test of find_scales_in_report_text "))
try:
    (folder / "7.txt").write_text(TEXT, encoding="utf-8")
    rows, documents = tool.read_text(folder / "7.txt")
    check("S01", "a text: rows numbered on through the documents, and the first row of each document", (len(rows), documents), (16, [("10-K", 1), ("EX-13", 3)]))
finally:
    shutil.rmtree(folder)

check("S02", "a row holds a printed number in size, with or without separators and brackets",
      (tool.holds(rows[7], 5000.0, reader.numbers_in), tool.holds(rows[15], -250000.0, reader.numbers_in), tool.holds(rows[7], 500.0, reader.numbers_in)), (True, True, False))
check("S03", "words on the scale by the reader's patterns; none in a row without them", (tool.words_scale(rows[4], reader), tool.words_scale(rows[6], reader)), ({"thousands"}, set()))
check("S04", "earnings per share against the cover's share count: the one scale within a factor of 3; none for a tiny or an opposite-signed figure",
      (tool.eps_scale(-250000.0, -0.05, 5_000_000), tool.eps_scale(-250.0, -0.05, 5_000_000), tool.eps_scale(-250000.0, -0.004, 5_000_000), tool.eps_scale(-250000.0, 0.05, 5_000_000)),
      ("units", "thousands", None, None))
found, extent = tool.evidence_for(rows, 7, "total_assets", reader, [], [], None, exclude_own=False)
check("S05", "total assets: the words of the balance sheet give thousands (E2w) and the consensus (C); the extent runs from its heading to the row before the next heading",
      (found["E2w"], found["C"], found["U"], extent), ("thousands", "thousands", None, (3, 10, "BS")))
found, extent = tool.evidence_for(rows, 15, "net_income", reader, [], [], 5_000_000, exclude_own=False)
check("S06", "net loss: words that state whole dollars (U) and the consensus give units, and so does earnings per share against the share count (W3)", (found["U"], found["C"], found["W3"], extent[2]), ("units", "units", "units", "IS"))
found, _extent = tool.evidence_for(rows, 7, "total_assets", reader, [{"row": 9, "scale": "units"}], [], None, exclude_own=False)
check("S07", "an agent's scale for another row of the same statement that differs from its words gives no consensus", (found["E2w"], found["E2a"], found["C"]), ("thousands", "units", None))
found, _extent = tool.evidence_for(rows, 7, "total_assets", reader, [{"row": 15, "scale": "units"}], [(9, "equity", "thousands")], None, exclude_own=False)
check("S08", "an agent's row of another statement does not count; a reader's row of the same statement does", (found["E2a"], found["E2r"], found["C"]), (None, "thousands", "thousands"))

failed = 0
for identifier, what, found, expected in results:
    ok = found == expected
    failed += not ok
    print(f"{identifier} | {what} | {found} | {expected} | {'pass' if ok else 'FAIL'}")
print(f"tests | {len(results)} | failed | {failed}")
sys.exit(1 if failed else 0)
