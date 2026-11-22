"""Tests of the confirmations of this folder: run_all.py and hashes_in_force.py replace earlier output only after a typed yes (2026-11-22; decision record, entries 176 and 177).

    python -I -B test_confirmations.py

The student's order: "request confirmation in case of actions that would overwrite previous output. Confirmation means
the user must enter input to approve or deny an action."

Everything in B1 to B6 is made up: a folder with one made-up script that writes a table and a sheet in a sub-folder, in a
temporary folder outside the project, which is deleted at the end. No script of this folder is run, no data file is
read, and no file of the project is written. The functions of run_all.py and hashes_in_force.py are the real ones; for
the tests their places (the folder, the table of scripts, the two lists) are pointed at the made-up folder and put back
afterwards. Where a test needs an answer, a made-up input stands in the place of the standard input, so no test waits
for a person.

    B1  The runner, where the script writes what its table holds already: everything the same, and no question.
        A made-up warning of a hash mismatch is printed first, and the runs go on and end the same; so they do where the
        comparison with the list cannot be made at all.
    B2  The runner, where the earlier table and the earlier sheet have other content than the script writes: the files
        are named and a question is put; without an answer and after the answer no they have their earlier content
        again, and the run counts as a difference.
    B3  After the answer yes the new content stays (and the run still counts as a difference); a further run asks nothing.
    B4  run_all.py --write: a saved output with the same text is left; one with other text is replaced only after a yes.
    B5  A script that says a test set is locked is reported as not run, without a question.
    B6  hashes_in_force.py --write: the list is written where none exists, left where it holds the content already,
        kept without an answer and after a no where a file differs, and written anew after a yes. Before the question
        the file that differs is named with its listed SHA-256 and its SHA-256 now.
    B7  The file checks apply to analysis steps and not to commentary (added 2026-11-22; decision record, entries 181
        to 183). This test alone looks at the folder itself: it reads the folder's programs as text, to find the lines
        that write a document, and it hashes the folder's files as hashes_in_force.py does. It prints no value of a
        file. README.md and the document named as commentary are exactly the documents that no program writes, and
        the list does not hold them; every document that a script writes is held. On a made-up folder: the list does
        not hold a file named as not listed, a change of it gives no difference and no warning, each run names it in
        one line, a change of its neighbour is reported, and a listed file that is removed is called absent. At the
        moment a file leaves the list, the list that still
        names it is reported as out of date, the file is said to exist and is not called absent, and the list is written
        anew only after the typed answer yes.
    B8  Of a script's printed text at most a set number of characters is read into memory (added 2026-11-22): a made-up
        script that prints more is cut and counts as failed.
Exit status 1 if a test fails. Memory: the made-up files are a few lines each.
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_all
import hashes_in_force as hif

RESULTS = []
SCRIPT = ("from pathlib import Path\n"
          "import sys\n"
          "if Path('locked.txt').exists():\n"
          "    print('not run | a made-up test set is locked')\n"
          "    sys.exit(2)\n"
          "text = Path('what the script writes.txt').read_text(encoding='utf-8')\n"
          "Path('table.md').write_text(text, encoding='utf-8')\n"
          "Path('sheets').mkdir(exist_ok=True)\n"
          "(Path('sheets') / 'one.csv').write_text(text, encoding='utf-8')\n"
          "print('row | made up')\n"
          "print('checks | total=1 passed=1 failed=0')\n")
PRINTED = "row | made up\nchecks | total=1 passed=1 failed=0\n"


def report(ok: bool, test: str, claim: str, numbers: str) -> None:
    RESULTS.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'} | {test} | {claim} | {numbers}")


def writers(file_name: str, sources: list[str]) -> int:
    """The number of sources that write a file of this name. A source counts where the text ("name").write_text( stands in it, or where a line gives a path of that name to a variable (X = ... / "name") and a line begins with X.write_text( . Pure."""
    count = 0
    for source in sources:
        variables = [line.split("=")[0].strip() for line in source.splitlines() if "=" in line and line.rstrip().endswith(f'/ "{file_name}"')]
        count += f'"{file_name}").write_text(' in source or any(f"\n{variable}.write_text(" in source for variable in variables)
    return count


def typed(text: str, call) -> tuple[int, str]:
    """(exit status, printed text) of a call, with the given text in the place of the standard input."""
    out, saved = io.StringIO(), sys.stdin
    try:
        sys.stdin = io.StringIO(text)
        with contextlib.redirect_stdout(out):
            status = call()
    finally:
        sys.stdin = saved
    return status, out.getvalue()


with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp).resolve()
    folder = tmp / "1 made up"
    (folder / "sheets").mkdir(parents=True)
    (tmp / "outside").mkdir()
    (tmp / "outside" / "a file.txt").write_text("outside\n", encoding="utf-8")
    (folder / "made_up.py").write_text(SCRIPT, encoding="utf-8")
    (folder / "made_up output.txt").write_text(PRINTED, encoding="utf-8")
    table, sheet, source, saved_output = folder / "table.md", folder / "sheets" / "one.csv", folder / "what the script writes.txt", folder / "made_up output.txt"

    def state(earlier: str, written: str) -> None:
        table.write_text(earlier, encoding="utf-8")
        sheet.write_text(earlier, encoding="utf-8")
        source.write_text(written, encoding="utf-8")

    both = lambda: (table.read_text(encoding="utf-8"), sheet.read_text(encoding="utf-8"))
    count = lambda text, start: sum(1 for line in text.splitlines() if line.startswith(start))
    saved = (run_all.HERE, run_all.SCRIPTS, run_all.OUTSIDE, run_all.hif.warning_lines)
    try:
        run_all.HERE, run_all.SCRIPTS, run_all.OUTSIDE, run_all.hif.warning_lines = tmp, (("1 made up", "made_up.py"),), {"outside": tmp / "outside"}, lambda: []

        # B1
        state("the table\n", "the table\n")
        s, text = typed("", lambda: run_all.main([]))
        run_all.hif.warning_lines = lambda: ["warning | hash mismatch | a made-up file | made up"]      # a made-up warning of a hash mismatch: it is printed first, and the runs go on (added after a mutation check found that no test looked at this)
        sw, text_w = typed("", lambda: run_all.main([]))
        run_all.hif.warning_lines = lambda: sys.exit("STOP: made up")                                      # the comparison with the list stops the program: one warning says so, and the runs go on (added after a second reader's point)
        sx, text_x = typed("", lambda: run_all.main([]))
        run_all.hif.warning_lines = lambda: []
        warned = (sw == 0 and text_w.splitlines()[0] == "warning | hash mismatch | a made-up file | made up" and text_w.splitlines()[1:] == text.splitlines() and count(text, "warning") == 0
                  and sx == 0 and text_x.splitlines()[0].startswith("warning | hash mismatch | the files of this folder could not be compared with the list of hashes in force (SystemExit: STOP: made up)") and text_x.splitlines()[1:] == text.splitlines())
        report(s == 0 and "confirmation" not in text and text.splitlines()[-1] == "result | everything the same" and both() == ("the table\n", "the table\n") and warned, "B1",
               "the runner, where the script writes what its table and its sheet hold already: everything the same, and no question is put; a warning of a hash mismatch is printed before the runs, which then go on and end the same, also where the comparison with the list could not be made",
               f"exit status={s} lines that begin with 'confirmation'={count(text, 'confirmation')} with a made-up warning, and with a comparison that cannot be made: exit status={sw}, {sx} the warning is the first line and the rest is the same={warned}")

        # B9 (added 2026-11-23; decision record, entry 186): the comparisons of SHA-256 values leave the documents that no program writes out
        state("the earlier table\n", "another table\n")
        saved_commentary, saved_left_out = run_all.hif.COMMENTARY, run_all.OUTSIDE_LEFT_OUT
        try:
            run_all.hif.COMMENTARY, run_all.OUTSIDE_LEFT_OUT = ("1 made up/table.md", "2 other/table.md"), (("outside", "a file.txt"),)      # the table is named as commentary for this test; the sheet is not
            s9, text9 = typed("no\n", lambda: run_all.main([]))
        finally:
            run_all.hif.COMMENTARY, run_all.OUTSIDE_LEFT_OUT = saved_commentary, saved_left_out
        asked9 = [line for line in text9.splitlines() if line.startswith("confirmation needed |")]
        report(s9 == 1 and len(asked9) == 1 and "files=1: sheets/one.csv" in asked9[0] and both() == ("another table\n", "the earlier table\n") and "outside this folder, before the runs | files fingerprinted | 0 |" in text9
               and saved_left_out == tuple(("method folder", name) for name in run_all.ds.COMMENTARY) and len(saved_left_out) == 4, "B9",
               "the comparisons of SHA-256 values leave the documents that no program writes out: where a file of a script's folder is named as commentary, the runner asks about the other changed file only and puts only that one back after a no; a file outside the folder that is named as left out is not fingerprinted; the runner leaves the four documents of the method out",
               f"exit status={s9} questions put={len(asked9)} files of the method left out by the runner={len(saved_left_out)}")

        # B2
        state("the earlier table\n", "another table\n")
        s1, text1 = typed("", lambda: run_all.main([]))
        kept_1 = both() == ("the earlier table\n", "the earlier table\n")
        s2, text2 = typed("no\n", lambda: run_all.main([]))
        kept_2 = both() == ("the earlier table\n", "the earlier table\n")
        asked = [line for line in text1.splitlines() if line.startswith("confirmation needed |")]
        ok = (s1 == 1 and s2 == 1 and kept_1 and kept_2 and len(asked) == 1 and "1 made up/made_up.py has given earlier output other content" in asked[0] and "files=2: sheets/one.csv; table.md" in asked[0]
              and "no input could be read" in text1 and count(text1, "earlier output put back | 1 made up/made_up.py | files=2 | each with its content of before the run=yes") == 1
              and "confirmation | answer read=no | denied" in text2 and count(text2, "earlier output put back |") == 1
              and all("EARLIER FILES GIVEN OTHER CONTENT BY THE RUNS: 2 | the person's answer: denied" in t and t.splitlines()[-1] == "result | SOMETHING DIFFERS" for t in (text1, text2)))
        report(ok, "B2", "the runner, where the earlier table and the earlier sheet in a sub-folder have other content than the script writes: both files are named and one question is put; without an answer and after the answer no both have their earlier content again, and the run counts as a difference",
               f"exit status={(s1, s2)} earlier content there again without an answer={kept_1} after no={kept_2} questions put in the first run={len(asked)}")

        # B3
        s3, text3 = typed("yes\n", lambda: run_all.main([]))
        new = both() == ("another table\n", "another table\n")
        s4, text4 = typed("", lambda: run_all.main([]))
        report(s3 == 1 and new and "confirmation | answer read=yes | approved" in text3 and count(text3, "earlier output put back |") == 0 and "the person's answer: approved" in text3
               and s4 == 0 and "confirmation" not in text4 and text4.splitlines()[-1] == "result | everything the same", "B3",
               "after the answer yes the new content stays, and that run still counts as a difference; a further run writes the same content, asks nothing and finds everything the same", f"exit status={(s3, s4)} new content kept={new}")

        # B4
        s5, text5 = typed("", lambda: run_all.main(["--write"]))                                      # the saved output holds the printed text already
        saved_output.write_text(PRINTED.replace("made up", "made up, another text"), encoding="utf-8")
        other = saved_output.read_text(encoding="utf-8")
        s6, text6 = typed("", lambda: run_all.main(["--write"]))                                      # other text, no answer
        kept = saved_output.read_text(encoding="utf-8") == other
        s7, text7 = typed("y\n", lambda: run_all.main(["--write"]))                                   # other text, the answer yes
        replaced = saved_output.read_text(encoding="utf-8") == PRINTED
        saved_output.unlink()
        s8, text8 = typed("", lambda: run_all.main(["--write"]))                                      # no saved output: it is created
        report(s5 == 0 and "saved output | 1 made up/made_up.py | unchanged" in text5 and "confirmation" not in text5
               and s6 == 1 and kept and "confirmation needed | the saved output of 1 made up/made_up.py exists with other content" in text6 and "saved output | 1 made up/made_up.py | denied" in text6
               and s7 == 0 and replaced and "saved output | 1 made up/made_up.py | replaced" in text7 and s8 == 0 and "saved output | 1 made up/made_up.py | created" in text8 and saved_output.read_text(encoding="utf-8") == PRINTED, "B4",
               "run_all.py --write: a saved output with the printed text is left and no question is put; a saved output with other text is kept where no answer can be read, and replaced after the answer yes; where none exists it is created",
               f"exit status={(s5, s6, s7, s8)} kept without an answer={kept} replaced after yes={replaced}")

        # B5
        (folder / "locked.txt").write_text("made up\n", encoding="utf-8")
        s9, text9 = typed("", lambda: run_all.main([]))
        (folder / "locked.txt").unlink()
        report(s9 == 0 and "1 made up/made_up.py | 2 | not run: a test set is locked | not run | not run | no line of checks" in text9 and "confirmation" not in text9, "B5",
               "a script that says a test set is locked is reported as not run, is not run a second time, and no question is put", f"exit status={s9}")
    finally:
        run_all.HERE, run_all.SCRIPTS, run_all.OUTSIDE, run_all.hif.warning_lines = saved

    # B6
    lists = tmp / "a folder with lists"
    (lists / "sub").mkdir(parents=True)
    (lists / "one.py").write_text("one\n", encoding="utf-8")
    (lists / "sub" / "two.csv").write_text("two\n", encoding="utf-8")
    (lists / "README.md").write_text("not listed\n", encoding="utf-8")
    saved = (hif.HERE, hif.BEFORE, hif.IN_FORCE)
    try:
        hif.HERE, hif.BEFORE, hif.IN_FORCE = lists, lists / hif.BEFORE.name, lists / hif.IN_FORCE.name
        h = [typed("", lambda: hif.main(["--write"]))]                                                 # no list: written
        first = hif.IN_FORCE.read_bytes()
        h.append(typed("", lambda: hif.main(["--write"])))                                            # the same content: left, no question
        (lists / "one.py").write_text("one, changed\n", encoding="utf-8")
        h.append(typed("", lambda: hif.main(["--write"])))                                            # a file differs, no answer
        h.append(typed("no\n", lambda: hif.main(["--write"])))                                        # the answer no
        kept = hif.IN_FORCE.read_bytes() == first
        h.append(typed("", lambda: hif.main([])))                                                     # the comparison names the file; status 1
        h.append(typed("yes\n", lambda: hif.main(["--write"])))                                       # the answer yes
        anew = hif.IN_FORCE.read_bytes() != first
        h.append(typed("", lambda: hif.main([])))
    finally:
        hif.HERE, hif.BEFORE, hif.IN_FORCE = saved
    status = [s for s, _ in h]
    sha = lambda text: hashlib.sha256(text.encode("utf-8")).hexdigest()
    named = f"confirmation context | the list of hashes in force of the side calculations | other content | one.py | SHA-256 listed {sha('one' + chr(10))} | SHA-256 now {sha('one, changed' + chr(10))}"
    report(status == [0, 0, 2, 2, 1, 0, 0] and all(named in h[i][1].splitlines() for i in (2, 3, 5)) and h[0][1].startswith("list written | Hashes in force.sha256 | files=2 |") and "list unchanged" in h[1][1] and "confirmation" not in h[1][1]
           and "confirmation needed | the list of hashes in force of the side calculations exists with other content" in h[2][1] and "list NOT written" in h[2][1] and "confirmation | answer read=no | denied" in h[3][1] and kept
           and "warning | hash mismatch | one.py |" in h[4][1] and "list written anew after the person's yes" in h[5][1] and anew and "other content=0 absent=0" in h[6][1], "B6",
           "hashes_in_force.py --write: the list is written where none exists (README.md and the two lists are not listed), left where it holds the content already, kept without an answer and after the answer no where a file differs, with status 2, and written anew after the answer yes, after which no file differs; before each question the file that differs is named with its listed SHA-256 and its SHA-256 now",
           f"exit status={status} list kept without a yes={kept} written anew after yes={anew}")

    # B7 (added 2026-11-22; decision record, entries 181 to 183)
    sources = [p.read_text(encoding="utf-8") for p in sorted(HERE.rglob("*.py")) if "__pycache__" not in p.parts and p.name != "test_confirmations.py"]   # the programs of this folder, a few thousand lines in all; this file is left out because it writes a made-up README.md
    documents = sorted(p.relative_to(HERE).as_posix() for p in HERE.rglob("*.md"))
    by_program = [name for name in documents if writers(Path(name).name, sources)]
    by_no_program = [name for name in documents if not writers(Path(name).name, sources)]
    now = hif.files_now()
    detector = writers("a.md", ['(HERE / "a.md").write_text(text)', 'OUT = HERE / "a.md"\nOUT.write_text(text)', 'OUT = HERE / "a.md"\nprint(OUT)', 'see "a.md"', 'OUT = HERE / "b.md"\nOUT.write_text(text)']) == 2   # made-up sources: the two ways of writing count, naming alone does not
    notes = tmp / "a folder with a note"
    (notes / "sub").mkdir(parents=True)
    (notes / "step.py").write_text("step\n", encoding="utf-8")
    (notes / "sub" / "table.md").write_text("table\n", encoding="utf-8")
    (notes / "sub" / "note.md").write_text("note\n", encoding="utf-8")
    saved = (hif.HERE, hif.BEFORE, hif.IN_FORCE, hif.NOT_LISTED)
    try:
        hif.HERE, hif.BEFORE, hif.IN_FORCE = notes, notes / hif.BEFORE.name, notes / hif.IN_FORCE.name
        hif.NOT_LISTED = ("README.md", hif.BEFORE.name, hif.IN_FORCE.name)
        m = [typed("", lambda: hif.main(["--write"]))]                                              # at first every file is listed: no list yet, so it is written
        earlier_names = sorted(hif.read_list(hif.IN_FORCE.read_text(encoding="utf-8")))
        earlier_bytes = hif.IN_FORCE.read_bytes()
        hif.NOT_LISTED = ("README.md", hif.BEFORE.name, hif.IN_FORCE.name, "sub/note.md")                # from here on the note is not listed; the list still names it
        m.append(typed("", lambda: hif.main([])))
        moved_warned = hif.warning_lines()
        m.append(typed("", lambda: hif.main(["--write"])))                                           # writing the list anew would replace it: asked, not answered, not written
        kept_list = hif.IN_FORCE.read_bytes() == earlier_bytes
        n = [typed("yes\n", lambda: hif.main(["--write"]))]                                         # the typed answer yes: the list is written anew, without the note
        names = sorted(hif.read_list(hif.IN_FORCE.read_text(encoding="utf-8")))
        (notes / "sub" / "note.md").write_text("note, changed\n", encoding="utf-8")                  # the file named as not listed is changed
        n.append(typed("", lambda: hif.main([])))
        quiet = hif.warning_lines()
        (notes / "sub" / "table.md").write_text("table, changed\n", encoding="utf-8")                # its neighbour, a document that counts as a result, is changed
        n.append(typed("", lambda: hif.main([])))
        loud = hif.warning_lines()
        (notes / "step.py").unlink()                                                                 # a listed file is removed: that one is called absent
        n.append(typed("", lambda: hif.main([])))
    finally:
        hif.HERE, hif.BEFORE, hif.IN_FORCE, hif.NOT_LISTED = saved
    named_line = "not in the file checks | README.md, the two lists, and the document that no program writes: the file checks apply to analysis steps, not to commentary | files=2 | Hashes in force.sha256; sub/note.md"
    still = "no longer among the checked files (the file exists)"
    leaving = ([s for s, _ in m] == [0, 1, 2] and m[0][1].startswith("list written | Hashes in force.sha256 | files=3 |") and earlier_names == ["step.py", "sub/note.md", "sub/table.md"]
               and "other content=0 absent=0 listed and no longer checked=1 | files not in the list=0" in m[1][1] and f"warning | hash mismatch | sub/note.md | named in the list of hashes in force, and {still}" in m[1][1].splitlines() and "absent now" not in m[1][1]
               and len(moved_warned) == 2 and "listed and absent=0 listed and no longer checked=1 |" in moved_warned[1]
               and "confirmation needed | the list of hashes in force of the side calculations exists with other content" in m[2][1] and "list NOT written" in m[2][1] and kept_list
               and any(line.startswith(f"confirmation context | the list of hashes in force of the side calculations | listed, and {still} | sub/note.md | SHA-256 listed ") for line in m[2][1].splitlines()) and "listed and absent now" not in m[2][1])
    behaviour = (leaving and [s for s, _ in n] == [0, 0, 1, 1] and "warning | hash mismatch | step.py | named in the list of hashes in force, and absent now" in n[3][1].splitlines() and "other content=1 absent=1 | files not in the list=0" in n[3][1] and "list written anew after the person's yes | Hashes in force.sha256 | files=2 |" in n[0][1] and names == ["step.py", "sub/table.md"]
                 and "other content=0 absent=0" in n[1][1] and "files not in the list=0" in n[1][1] and named_line in n[1][1].splitlines() and named_line in n[0][1].splitlines() and quiet == []
                 and "warning | hash mismatch | sub/table.md |" in n[2][1] and len(loud) == 2 and loud[0].startswith("warning | hash mismatch | sub/table.md |"))
    report(len(hif.COMMENTARY) == 1 and detector and by_no_program == sorted(("README.md",) + hif.COMMENTARY) and not any(name in now for name in by_no_program) and len(by_program) >= 1 and all(name in now for name in by_program)
           and "run_all.py" in now and all(name in hif.NOT_LISTED for name in by_no_program) and behaviour, "B7",
           "the file checks apply to analysis steps and not to commentary: README.md and the document named as commentary are exactly the documents of this folder that no program writes, and the list does not hold them; "
           "every document that a script writes is held, and so is the runner; on a made-up folder the list does not hold the file named as not listed, a change of it gives no difference and no warning, each run names it in one line, a change of its neighbour is reported, and a listed file that is removed is called absent; at the moment a file leaves the list, the list that still names it is reported as out of date, the file is said to exist and is not called absent, and the list is written anew only after the typed answer yes",
           f"commentary named={len(hif.COMMENTARY)} documents of the folder={len(documents)} written by no program={len(by_no_program)} written by a program={len(by_program)} of them listed={sum(name in now for name in by_program)} "
           f"detector right on made-up sources={detector} files the list would hold={len(now)} a file that leaves the list is reported right={leaving} behaviour on the made-up folder right={behaviour}")

    # B8 (added 2026-11-22, after a second reader's point): of a script's printed text at most MAX_PRINTED characters are read into memory
    loud = tmp / "a loud script"
    loud.mkdir()
    (loud / "loud.py").write_text("import sys\nprint('a' * 30)\nprint('b' * 30)\nprint('e' * 10, file=sys.stderr)\n", encoding="utf-8")
    whole = run_all.run(loud, "loud.py")
    saved_limit = run_all.MAX_PRINTED
    try:
        run_all.MAX_PRINTED = 40
        cut = run_all.run(loud, "loud.py")
    finally:
        run_all.MAX_PRINTED = saved_limit
    report(whole == (0, "a" * 30 + "\n" + "b" * 30 + "\n" + "[error output]\n" + "e" * 10 + "\n") and cut[0] == 1 and cut[1].startswith("a" * 30 + "\n" + "b" * 9 + "[error output]\n" + "e" * 10 + "\n\n[the text was cut here") and len(cut[1]) < 300, "B8",
           "of a script's printed text at most a set number of characters is read into memory: a script that prints less is returned whole, with its error output after it; one that prints more is cut, counts as failed, and a last line says so",
           f"whole text: exit status={whole[0]} characters={len(whole[1])} | with a limit of 40: exit status={cut[0]} characters returned={len(cut[1])}")

print(f"tests | total={len(RESULTS)} passed={sum(RESULTS)} failed={len(RESULTS) - sum(RESULTS)}")
sys.exit(0 if all(RESULTS) else 1)
