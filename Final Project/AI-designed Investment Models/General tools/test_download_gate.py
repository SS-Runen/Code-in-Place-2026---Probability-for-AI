#!/usr/bin/env python3
"""Tests of the download gate (download_gate.py).

Written by the AI (Claude Fable 5.2) on 2026-11-25.

Every file these tests use is MADE UP by the test itself ("simulated"): small byte strings that have the
marks of a kind of file. No real data and no real program is involved, and nothing is fetched from the network.

The files are written into a new temporary folder outside the project. By default that folder is kept and its
path is printed; with --remove-temporary-files (input of the person who runs the tests) it is removed at the end.
The gate's own folders are not touched: for the tests that accept, unpack and verify files, the gate's folder
constants are pointed at the temporary folder.

Run:  python -I -B test_download_gate.py
Output: one line per test: id | what is tested | expected | got | pass or FAIL. Exit code 1 if any test fails.
"""
from __future__ import annotations

import argparse
import contextlib
import gzip
import importlib.util
import io
import os
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("download_gate", HERE / "download_gate.py")
gate = importlib.util.module_from_spec(spec)
sys.modules["download_gate"] = gate
spec.loader.exec_module(gate)


def simulated_pdf(catalog_extra: bytes = b"", extra_objects: tuple[bytes, ...] = ()) -> bytes:
    """Build a very small PDF with a correct table of object positions. Made up for the tests."""
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R " + catalog_extra + b">>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] >>",
        *extra_objects,
    ]
    body = b"%PDF-1.4\n"
    positions = []
    for number, content in enumerate(objects, start=1):
        positions.append(len(body))
        body += str(number).encode() + b" 0 obj\n" + content + b"\nendobj\n"
    table_at = len(body)
    body += b"xref\n0 " + str(len(objects) + 1).encode() + b"\n0000000000 65535 f \n"
    for position in positions:
        body += f"{position:010d} 00000 n \n".encode()
    body += b"trailer\n<< /Size " + str(len(objects) + 1).encode() + b" /Root 1 0 R >>\nstartxref\n" + str(table_at).encode() + b"\n%%EOF\n"
    return body


def simulated_zip(members: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, content in members.items():
            archive.writestr(name, content)
    return buffer.getvalue()


def main() -> int:
    parser = argparse.ArgumentParser(description="Tests of the download gate. All test files are made up (simulated).")
    parser.add_argument("--remove-temporary-files", action="store_true", help="remove the temporary folder of test files at the end")
    arguments = parser.parse_args()

    folder = Path(tempfile.mkdtemp(prefix="download gate tests (simulated files) "))
    failures = 0

    def report(test_id: str, what: str, expected, got) -> None:
        nonlocal failures
        ok = expected == got
        failures += 0 if ok else 1
        print(f"{test_id} | {what} | expected {expected} | got {got} | {'pass' if ok else 'FAIL'}")

    def verdict_of(name: str, content: bytes):
        path = folder / name
        path.write_bytes(content)
        return gate.screen_file(path)

    compressed_launch = zlib.compress(b"<< /Type /Action /S /Launch /F (simulated) >>")
    stream_object = b"<< /Length " + str(len(compressed_launch)).encode() + b" /Filter /FlateDecode >>\nstream\n" + compressed_launch + b"\nendstream"
    office_parts = {"[Content_Types].xml": b"<Types></Types>", "xl/workbook.xml": b"<workbook/>"}

    screening_cases = [
        ("T01", "plain CSV text passes", "table.csv", b"company,year,value\nA,2020,1.5\nB,2021,2.5\n", True),
        ("T02", "a script named like a CSV file fails", "data.csv", b"#!/bin/sh\necho simulated\n", False),
        ("T03", "the first bytes of a Linux program fail", "tool.bin", b"\x7fELF\x02\x01\x01" + b"\x00" * 32, False),
        ("T04", "the first bytes of a Windows program fail", "report.dat", b"MZ\x90\x00" + b"\x00" * 32, False),
        ("T05", "a zipped Office file without macro parts passes", "sheet.xlsx", simulated_zip(office_parts), True),
        ("T06", "a zipped Office file with a macro part fails", "sheet with macro.xlsx", simulated_zip({**office_parts, "xl/vbaProject.bin": b"simulated"}), False),
        ("T07", "an archive whose member path leaves the folder fails", "archive.zip", simulated_zip({"../outside.txt": b"simulated"}), False),
        ("T08", "an archive that holds a member named like a program fails", "archive with program.zip", simulated_zip({"notes.txt": b"simulated", "tool.exe": b"simulated"}), False),
        ("T09", "a PDF without scripts passes", "clean.pdf", simulated_pdf(), True),
        ("T10", "a PDF with a JavaScript action fails", "with javascript.pdf", simulated_pdf(b"/OpenAction 4 0 R ", (b"<< /Type /Action /S /JavaScript /JS (app.alert\\('simulated'\\);) >>",)), False),
        ("T11", "a PDF with a launch action fails", "with launch.pdf", simulated_pdf(b"/OpenAction 4 0 R ", (b"<< /Type /Action /S /Launch /F (simulated) >>",)), False),
        ("T12", "a PDF with a launch action hidden in a packed stream fails", "with packed launch.pdf", simulated_pdf(b"", (stream_object,)), False),
        ("T13", "a web page fails", "page.txt", b"<!DOCTYPE html><html><body>simulated</body></html>", False),
        ("T14", "an old-format Office container fails", "old.xls", b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\x00" * 64, False),
        ("T15", "bytes of an unknown kind fail", "unknown.dat", b"simulated \x01\x02\x03 bytes", False),
        ("T16", "a GZIP file passes, to be screened when unpacked", "table.csv.gz", gzip.compress(b"a,b\n1,2\n"), True),
        ("T17", "a PostScript file fails", "paper.ps", b"%!PS-Adobe-3.0\n% simulated\n", False),
        ("T18", "a macro-enabled name ending fails whatever the content", "sheet.xlsm", b"a,b\n1,2\n", False),
        ("T19", "XML that declares entities fails", "entities.xml", b"<?xml version=\"1.0\"?><!DOCTYPE a [<!ENTITY b \"simulated\">]><a>&b;</a>", False),
        ("T20", "plain XML passes", "plain.xml", b"<?xml version=\"1.0\"?><a><b>simulated</b></a>", True),
        ("T21", "the first bytes of a PNG picture pass", "picture.png", b"\x89PNG\r\n\x1a\n" + b"\x00" * 16, True),
        ("T22", "an empty file fails", "empty.csv", b"", False),
    ]
    for test_id, what, name, content, expected in screening_cases:
        report(test_id, what, expected, verdict_of(name, content).passed)

    raw_has_launch = b"/Launch" in simulated_pdf(b"", (stream_object,))
    report("T12b", "in T12 the word /Launch is not in the raw bytes, only in the packed stream", False, raw_has_launch)

    host_cases = [("sec.gov", True), ("www.sec.gov", True), ("data.sec.gov", True), ("fred.stlouisfed.org", True), ("notsec.gov", False), ("sec.gov.evil.example", False), ("evil.example", False)]
    for number, (host, expected) in enumerate(host_cases, start=1):
        report(f"T23.{number}", f"host rule for {host}", expected, gate.host_is_trusted(host))
    report("T23.8", "sec.gov asks for a contact", True, gate.host_asks_for_contact("www.sec.gov"))
    report("T23.9", "stlouisfed.org does not ask for a contact", False, gate.host_asks_for_contact("fred.stlouisfed.org"))

    gigabyte = 1024**3
    report("T24.1", "room rule: 10 GB free, 6 GB needed, 3 GB reserve fits", (True, 4 * gigabyte), gate.room_decision(10 * gigabyte, 6 * gigabyte, 3 * gigabyte))
    report("T24.2", "room rule: 10 GB free, 8 GB needed, 3 GB reserve does not fit", (False, 2 * gigabyte), gate.room_decision(10 * gigabyte, 8 * gigabyte, 3 * gigabyte))
    cleaned_name = gate.safe_file_name("../../etc/passwd")
    report("T25", "a cleaned file name holds no path separator and is not a dot name", True, "/" not in cleaned_name and "\\" not in cleaned_name and cleaned_name not in (".", ".."))
    report("T26.1", "the PDF name /JS is counted when it stands alone", 1, gate.count_name_tokens(b"<< /JS (x) >>", b"/JS"))
    report("T26.2", "the PDF name /JS is not counted inside /JSON", 0, gate.count_name_tokens(b"<< /JSON 1 >>", b"/JS"))
    report("T26.3", "the PDF name /JS is not counted inside /JavaScript", 0, gate.count_name_tokens(b"<< /S /JavaScript >>", b"/JS"))

    sandbox = folder / "sandbox Data downloads"
    gate.DOWNLOADS, gate.INCOMING = sandbox, sandbox / "_incoming"
    gate.MANIFEST, gate.HASH_LIST = sandbox / "Download manifest.md", sandbox / "originals.sha256"
    gate.INCOMING.mkdir(parents=True)
    first = gate.INCOMING / "first" / "table.csv"
    first.parent.mkdir()
    first.write_bytes(b"a,b\n1,2\n")
    done_first, _ = gate.accept_file(first, "Simulated source", "https://example.invalid/table.csv", gate.screen_file(first), "simulated", "test", "table.csv")
    accepted = sandbox / "Simulated source" / "table.csv"
    report("T27.1", "a screened file is accepted into its source's folder", True, done_first and accepted.is_file())
    report("T27.2", "an accepted file is read-only", "0o444", oct(accepted.stat().st_mode & 0o777))
    report("T27.3", "the manifest holds one row after one accepted file", 1, gate.count_manifest_rows(gate.MANIFEST.read_text(encoding="utf-8")))
    second = gate.INCOMING / "second" / "table.csv"
    second.parent.mkdir()
    second.write_bytes(b"OTHER CONTENT\n")
    done_second, _ = gate.accept_file(second, "Simulated source", "https://example.invalid/table.csv", gate.screen_file(second), "simulated", "test", "table.csv")
    report("T27.4", "a second file of the same name is not accepted", False, done_second)
    report("T27.5", "the first accepted file keeps its content", b"a,b\n1,2\n", accepted.read_bytes())
    report("T27.6", "the refused second file is still in the waiting folder", True, second.is_file())

    captured = io.StringIO()
    with contextlib.redirect_stdout(captured):
        code_same = gate.command_verify(argparse.Namespace())
    report("T28.1", "verify finds the accepted file unchanged", True, "same 1 | differing 0 | missing 0" in captured.getvalue() and code_same == 0)
    os.chmod(accepted, 0o644)
    accepted.write_bytes(b"a,b\n1,3\n")
    captured = io.StringIO()
    with contextlib.redirect_stdout(captured):
        code_changed = gate.command_verify(argparse.Namespace())
    report("T28.2", "verify warns when an accepted file was changed (the test changed its own made-up file)", True, "WARNING | the file differs" in captured.getvalue())
    report("T28.3", "verify returns 0 after the warning: it stops nothing", 0, code_changed)

    good_archive = sandbox / "Simulated source" / "good.zip"
    good_archive.write_bytes(simulated_zip({"one.csv": b"a\n1\n", "inner/two.txt": b"simulated\n"}))
    captured = io.StringIO()
    with contextlib.redirect_stdout(captured):
        code_good = gate.command_unpack(argparse.Namespace(archive=str(good_archive)))
    unpacked = good_archive.parent / "good.zip (unpacked)"
    report("T29.1", "an archive of two text members is unpacked beside itself", (0, True, True), (code_good, (unpacked / "one.csv").is_file(), (unpacked / "inner" / "two.txt").is_file()))
    bad_archive = sandbox / "Simulated source" / "bad.zip"
    bad_archive.write_bytes(simulated_zip({"notes.txt": b"#!/bin/sh\necho simulated\n"}))
    captured = io.StringIO()
    with contextlib.redirect_stdout(captured):
        code_bad = gate.command_unpack(argparse.Namespace(archive=str(bad_archive)))
    report("T29.2", "an archive with a script member is not unpacked beside itself", (1, False), (code_bad, (bad_archive.parent / "bad.zip (unpacked)").exists()))
    captured = io.StringIO()
    with contextlib.redirect_stdout(captured):
        code_again = gate.command_unpack(argparse.Namespace(archive=str(good_archive)))
    report("T29.3", "unpacking a second time is refused: the folder is never overwritten", 2, code_again)

    # A key that must go into the address replaces the placeholder for the request only (made-up key, "simulated").
    report("T30.1", "the placeholder is replaced by the key, percent-encoded", "https://example.org/q?apikey=SIMULATED%2FKEY&x=1", gate.address_with_key("https://example.org/q?apikey=KEY_FROM_FILE&x=1", "SIMULATED/KEY"))
    for case_id, address, key, what in (("T30.2", "https://example.org/q?x=1", "SIMULATEDKEY", "an address without the placeholder is refused"), ("T30.3", "https://example.org/q?apikey=KEY_FROM_FILE", "two words", "a key file with more than one word is refused")):
        try:
            gate.address_with_key(address, key)
            outcome = "accepted"
        except ValueError:
            outcome = "refused"
        report(case_id, what, "refused", outcome)

    # One fetch at a time (added 2026-11-27): a second caller waits until the first has let go of the lock, and two fetches start at least the gap apart.
    lock_folder = folder / "lock test"
    holder_code = ("import importlib.util, sys, time; from pathlib import Path; "
                   f"spec = importlib.util.spec_from_file_location('gate_for_lock_test', {str(gate.__file__)!r}); g = importlib.util.module_from_spec(spec); sys.modules[spec.name] = g; spec.loader.exec_module(g); "
                   f"h = g.take_fetch_lock(Path({str(lock_folder)!r}), 0.0); print('held', flush=True); time.sleep(1.5)")
    holder = subprocess.Popen([sys.executable, "-I", "-B", "-c", holder_code], stdout=subprocess.PIPE, text=True)
    holder.stdout.readline()
    started = time.time()
    handle = gate.take_fetch_lock(lock_folder, 0.5)
    waited = time.time() - started
    handle.close()
    holder.wait(timeout=30)
    report("T31.1", "a second fetch waits until the first has ended", True, waited >= 1.0)
    started = time.time()
    again = gate.take_fetch_lock(lock_folder, 0.5)
    second_wait = time.time() - started
    again.close()
    report("T31.2", "two fetches start at least the gap apart", True, 0.3 <= second_wait < 1.5)

    print(f"tests | {len(screening_cases) + 1 + len(host_cases) + 2 + 2 + 1 + 3 + 6 + 3 + 3 + 3 + 2} | failures | {failures}")
    if arguments.remove_temporary_files:
        for path in folder.rglob("*"):
            if path.is_file():
                os.chmod(path, 0o644)
        shutil.rmtree(folder)
        print("temporary folder | removed")
    else:
        print(f"temporary folder | kept | {folder}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
