#!/usr/bin/env python3
"""Tests of `keep_page_text.py` on made-up page texts (SIMULATED; no text comes from a real page, and no request is sent). Written by the AI (Claude Fable 5.2) on 2026-12-02 (decision record, entry 541).
Each line: test id | what is tested | value found | value expected | pass or FAIL. The last line counts the tests and the failures. Exit code 1 if a test fails.
Every file is written into a temporary folder, which is removed at the end. The time of the keeping is handed in as a fixed made-up time, so that the tests give the same lines on every day.
With `--plant-error` one expected value is made wrong, to show that the tests can fail.
"""
import hashlib
import importlib.util
import shutil
import sys
import tempfile
import time
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("keep_page_text", TOOLS / "keep_page_text.py")
tool = importlib.util.module_from_spec(spec)
sys.modules["keep_page_text"] = tool
spec.loader.exec_module(tool)

PLANT = "--plant-error" in sys.argv
NOW = time.strptime("2031-02-03 04:05", "%Y-%m-%d %H:%M")           # a made-up time
LATER = time.strptime("2031-02-03 04:06", "%Y-%m-%d %H:%M")
TEXT = "Simulated calendar\n1 March 2031\tDebt of a simulated land, fourth quarter of 2030\nvalues below 5 % and above 3 > 2 stay as they are\n"
WHO, HOW = "a simulated reader, in a simulated browser", "the rows of the first table, one row a line, cells parted by a tab"
results = []


def check(identifier: str, what: str, found, expected) -> None:
    results.append((identifier, what, found, expected))


def refusal(root: Path, **changes) -> str:
    """The words of the refusal of keep() for the standard page with some arguments changed, or "kept" if it was kept. The first reason only, up to its first parenthesis."""
    arguments = {"source": "Simulated office", "title": "release calendar", "address": "https://example.org/calendar", "text": TEXT, "read_by": WHO, "how": HOW, "part": "whole", "page_sha256": "", "now": LATER}
    arguments.update(changes)
    try:
        tool.keep(root, **arguments)
    except ValueError as error:
        return str(error).split(" (")[0].split(";")[0]
    except FileExistsError:
        return "a file of this name exists"
    return "kept"


root = Path(tempfile.mkdtemp(prefix="keep_page_text_test_"))
try:
    row = tool.keep(root, "Simulated office", "release calendar", "https://example.org/calendar", TEXT, WHO, HOW, "excerpt: the rows of the first table", hashlib.sha256(TEXT.encode("utf-8")).hexdigest(), NOW)
    path = root / row["file"]
    content = path.read_text(encoding="utf-8")
    check("G01", "a text is kept under the source's folder, with the time of the keeping in the name of the file, as the clock value that was handed in gives it",
          row["file"], "Pages kept as extracted text/Simulated office/release calendar (kept on 2031-02-03 at 04.05).txt")
    check("G02", "the text below the marker line is the text that was handed over, character for character (compared as a whole; the count of characters is shown)",
          (tool.text_of_a_kept_file(content) == TEXT, len(tool.text_of_a_kept_file(content))), (True, len(TEXT)))
    check("G03", "the head names the address, the time, who read the page, how the text was taken out and that it is an excerpt",
          [line.split(" | ", 1)[1].split(" (")[0] for line in content.split("\n")[3:8]], ["https://example.org/calendar", "2031-02-03 at 04:05", WHO, HOW, "excerpt: the rows of the first table"])
    check("G04", "the list holds one row with the SHA-256 and the bytes of the file and of the text",
          [(entry["sha256_of_the_file"], entry["bytes_of_the_file"], entry["sha256_of_the_text"], entry["bytes_of_the_text"], entry["kept_on"]) for entry in tool.read_list(root)],
          [(hashlib.sha256(path.read_bytes()).hexdigest(), str(path.stat().st_size), hashlib.sha256(TEXT.encode("utf-8")).hexdigest(), str(len(TEXT.encode("utf-8"))), "2031-02-03 04:05")])
    check("G05", "the kept file is read-only", oct(path.stat().st_mode & 0o777), "0o444")
    before = path.read_bytes()
    check("G06", "a second keeping under the same name in the same minute is refused, and the first file stays as it was",
          (refusal(root, now=NOW), path.read_bytes() == before, len(tool.read_list(root))), ("a file of this name exists", True, 1))
    check("G07", "a text with a mark-up tag is refused (a kept text has none); a lone angle bracket in running text is not a tag",
          (refusal(root, title="with a script", text="dates\n<script>alert(1)</script>\n"), refusal(root, title="with a frame", text="dates <iframe src='x'>\n"), tool.problems_of_the_text("3 < 5 and 7 > 2\n")),
          ("the text holds a mark-up tag", "the text holds a mark-up tag", []))
    check("G08", "a text with a carriage return or another control character is refused; a tab and a line end are not",
          (refusal(root, title="with a return", text="a\r\nb\n"), refusal(root, title="with a bell", text="a\x07b\n"), tool.problems_of_the_text("a\tb\nc\n")),
          ("the text holds a control character", "the text holds a control character", []))
    check("G09", "an address that does not begin with https:// is refused",
          (refusal(root, title="plain", address="http://example.org/calendar"), refusal(root, title="file", address="file:///etc/passwd"), refusal(root, title="spaced", address="https://example.org/a b")),
          ("the address must begin with https:// and hold no space, quotation mark or angle bracket",) * 3)
    check("G10", "a SHA-256 from the page that differs from the text's is refused: a slip in copying is seen; one that is not 64 hexadecimal digits is refused too",
          (refusal(root, title="slip", text=TEXT + "x", page_sha256=hashlib.sha256(TEXT.encode("utf-8")).hexdigest()), refusal(root, title="short", page_sha256="abc")),
          ("the SHA-256 computed inside the page", "--page-sha256 must be 64 hexadecimal digits"))
    check("G11", "an empty text and a text above the largest size are refused",
          (refusal(root, title="empty", text=" \n"), refusal(root, title="large", text="a" * (tool.MAX_TEXT_BYTES + 1))), ("the text is empty", f"the text is larger than {tool.MAX_TEXT_BYTES} bytes"))
    check("G12", "a source or a title with a slash, with two dots alone or with a space at an end is refused, so that no file lands outside the folder",
          (refusal(root, source="../outside"), refusal(root, title="a/b"), refusal(root, title=".."), refusal(root, title=" spaced")),
          (f"the source must be a name of 1 to {tool.MAX_NAME_CHARACTERS} characters without a slash, a control character or a space at either end",)
          + (f"the title must be a name of 1 to {tool.MAX_NAME_CHARACTERS} characters without a slash, a control character or a space at either end",) * 3)
    check("G13", "nothing was written by the refused calls: the folder holds one kept file and the list one row",
          (sorted(str(found.relative_to(root)) for found in root.rglob("*.txt")), len(tool.read_list(root))), ([row["file"]], 1))
    second = tool.keep(root, "Simulated office", "release calendar", "https://example.org/calendar", TEXT + "one more line\n", WHO, HOW, "whole", "", LATER)
    listed = tool.read_list(root)
    check("G14", "a later keeping of the same page gets a file of its own and a second row; the first row stays as it was", ([entry["file"] for entry in listed], listed[0] == row, listed[1]["whole_or_excerpt"]),
          ([row["file"], "Pages kept as extracted text/Simulated office/release calendar (kept on 2031-02-03 at 04.06).txt"], True, "whole"))
    check("G15", "verify gives no warning while the files are as listed", tool.verify(root), [])
    path.chmod(0o644)
    path.write_text(content.replace("1 March 2031", "2 March 2031"), encoding="utf-8")
    (root / second["file"]).chmod(0o644)
    (root / second["file"]).unlink()
    check("G16", "verify warns of a file whose text was changed and of a missing file, and names them",
          tool.verify(root), [f"the file differs from the list (size or SHA-256) | {row['file']}", f"the text below the marker line differs from the list | {row['file']}", f"missing | {second['file']}"])
    code = (TOOLS / "keep_page_text.py").read_text(encoding="utf-8")
    check("G17", "the program loads no module that could send a request or start another program",
          [name for name in ("urllib", "http.client", "socket", "requests", "subprocess", "ssl", "ftplib", "os.system") if f"import {name}" in code or f"from {name}" in code or f"{name}(" in code], [])
finally:
    for found in root.rglob("*"):
        if found.is_file():
            found.chmod(0o644)
    shutil.rmtree(root)

failed = 0
for index, (identifier, what, found, expected) in enumerate(results):
    if PLANT and index == 1:
        expected = None
    ok = found == expected
    failed += not ok
    print(f"{identifier} | {what} | {found} | {expected} | {'pass' if ok else 'FAIL'}")
print(f"tests | {len(results)} | failed | {failed}")
sys.exit(1 if failed else 0)
