#!/usr/bin/env python3
"""Tests of `run_pipeline.py`: its order of steps, its tests of prerequisites and outputs, its messages, its handling of errors, its setting aside of outputs and its checks.
Written by the AI (Claude Opus 5.5) on 2026-12-02 (decision record, entry 509).

The runner is tested on made-up programs in two temporary folders (made-up steps, never the steps of the pipeline), so no table of the project is read or written. The order of
the real steps is tested as data only. Prints labels and data only. With `--plant-error` one expected value is made wrong, to show that the tests can fail. When every test
passes, the two temporary folders are removed; after a failure they are kept and named.
Added on 2026-12-02 at the student's order of 15:40:25 (decision record, entry 522): tests of the switch of the price collection (R04, R05, Q01 to Q07, C01, C09 to C13) and of a
step's own time limit (S09). They use a third temporary folder with a made-up `Price collection settings.tsv` and made-up stand-ins of the price loop's inputs, key files
included (the text "made up"); no request is sent, since the price loop is only ever reached as a dry run. R05 reads the variant's own settings file and checks only that it is valid. R07 (added 2026-12-02 at the student's answers of entry 530) does the same for `Heavy collection settings.tsv`. R08 and R09 (added 2026-12-02 at the student's authorization of entry 533) test the place and the inputs of the three steps of stage 16.
"""
import contextlib
import gzip
import io
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_pipeline as pipeline  # noqa: E402
from run_pipeline import EXIT, Need, PipelineError, Run, Step  # noqa: E402

PLANT = "--plant-error" in sys.argv
WRITER = "import sys, pathlib\npath = pathlib.Path(sys.argv[1]); path.parent.mkdir(parents=True, exist_ok=True)\npath.write_text('a\\tb\\n1\\t2\\n' if sys.argv[2] == 'row' else 'a\\tb\\n')\nprint('written', path.name)\n"
FAILER = "import sys\nprint('the input is wrong')\nsys.exit(1)\n"
SLEEPER = "import time\ntime.sleep(5)\n"
LABELLER = ("import pathlib\nfor archive in sorted(pathlib.Path('Data downloads/SEC financial statement data sets').glob('20??q?.zip')):\n"
            "    table = pathlib.Path('Processed data/L') / (archive.stem + '.tsv')\n    if not table.exists():\n        table.write_text('a\\nwritten again\\n')\n")


def made_up_root() -> Path:
    root = Path(tempfile.mkdtemp(prefix="run pipeline tests "))
    (root / "General tools").mkdir()
    (root / "General tools" / "writer.py").write_text(WRITER)
    (root / "General tools" / "failer.py").write_text(FAILER)
    (root / "General tools" / "sleeper.py").write_text(SLEEPER)
    (root / "Data downloads").mkdir()
    (root / "Data downloads" / "Download manifest.md").write_text(
        "| # | Folder and file | Bytes | Source | Address | Type found | Screening | Terms | Who | When (local) | SHA-256 |\n|---|---|---|---|---|---|---|---|---|---|---|\n"
        "| 1 | `Source A/raw.csv` | 10 | Source A | https://example.org/raw.csv | plain text | passed | none | AI (Claude) | 2026-11-25 15:08 | `abc` |\n"
        "| 2 | `PSA/table.csv` | 10 | PSA | https://example.org/psa.csv | plain text | passed | none | the student downloaded it in their own browser on 2026-11-27; copied in by the AI | 2026-11-27 10:00 | `def` |\n")
    return root


def new_run(root: Path, **options) -> Run:
    return Run(root=root, folder=root / "Processed data" / "Pipeline runs" / "test", stamp="2026-12-02 00.00", **options)


def outcome(function):
    """The exit code of a PipelineError raised by function, or 'done', 'skipped' or the name of another exception."""
    try:
        return function()
    except PipelineError as error:
        return error.code
    except Exception as error:   # the tests report what was raised
        return type(error).__name__


def message(function) -> str:
    try:
        function()
    except PipelineError as error:
        return str(error)
    return ""


root = made_up_root()
cases = []

# the order of the real steps, as data
cases.append(("R01", "no real step needs an input that only a later step writes", pipeline.order_problems([step for step in pipeline.STEPS if step.kind == "local"]), []))
first = Step("first", "1", "first", ("General tools/writer.py", "Processed data/x.tsv", "row"), writes=("Processed data/x.tsv",))
second = Step("second", "2", "second", ("General tools/writer.py", "Processed data/y.tsv", "row"), needs=(Need("Processed data/x.tsv", "x", "run first"),), writes=("Processed data/y.tsv",))
cases.append(("R02", "an order with a step before the step that writes its input is found", pipeline.order_problems([second, first]), ["second needs Processed data/x.tsv, which only a later step writes"]))
cases.append(("R03", "every step id is used once", len({step.id for step in pipeline.STEPS + pipeline.FETCHES + pipeline.CHECKS}), len(pipeline.STEPS + pipeline.FETCHES + pipeline.CHECKS)))
cases.append(("R04", "the price fetch is a fetch step whose state comes from the settings file, not from the code (changed 2026-12-02, entry 522)",
              [(step.kind, step.argv) for step in pipeline.FETCHES if step.id == "prices"], [("fetch", ("General tools/price_collection.py", "collect"))]))
real_settings, real_problems = pipeline.price_settings(pipeline.VARIANT)
cases.append(("R05", "the variant's own `Price collection settings.tsv` is read without a problem (whether it says open or closed)", (real_problems, real_settings.get("state") in ("open", "closed")), ([], True)))
import price_collection  # noqa: E402  (only its loading of the switch is used; nothing is fetched)
cases.append(("R06", "this program and `price_collection.py` read the settings file with one and the same module, `price_collection_switch.py` (added 2026-12-02, entry 525)",
              (pipeline.read_price_settings.__module__, price_collection.collection_switch() is pipeline.SWITCH, pipeline.price_settings is pipeline.SWITCH.price_settings),
              ("price_collection_switch", True, True)))
heavy_settings, heavy_problems = pipeline.SWITCH.heavy_settings(pipeline.VARIANT)
cases.append(("R07", "the variant's own `Heavy collection settings.tsv` is read without a problem and its bound is a whole number of bytes (added 2026-12-02, entry 530)",
              (heavy_problems, heavy_settings.get("state") in ("open", "closed"), heavy_settings.get("largest file while closed", "").isdigit()), ([], True, True)))
local_ids = [step.id for step in pipeline.STEPS if step.kind == "local"]
cases.append(("R08", "stage 16 (added 2026-12-02, entries 533 and 534): its three steps stand in the order in which each writes what the next reads, directly before the steps of stages 17 and 18, which are the last two of the end-to-end run "
                      "(stage 17 added 2026-12-02, entry 559; stage 18, entry 563), and none of the steps of stage 16 writes into the folder of the tables of measures",
              (local_ids[-5:-2], [any(path.startswith(pipeline.TABLES) for path in step.writes + step.also_writes) for step in pipeline.STEPS if step.stage == "16"],
               sorted(check.id for check in pipeline.CHECKS if check.stage == "16")),
              (["16-comparatives", "16-company-forms", "16-economy-forms"], [False, False, False], ["non-material-changes"])))
cases.append(("R10", "stage 17 (added 2026-12-02, entry 559): its one step is the last but one of the end-to-end run, reads the company table and the SEC filer labels, and writes into a folder of its own, not into the folder of the tables of measures",
              (local_ids[-2], [step.id for step in pipeline.STEPS if step.stage == "17"], [any(path.startswith(pipeline.TABLES) for path in step.writes + step.also_writes) for step in pipeline.STEPS if step.stage == "17"],
               [sorted(need.path for need in step.needs) for step in pipeline.STEPS if step.stage == "17"]),
              ("17-home-economy", ["17-home-economy"], [False], [sorted([pipeline.COMPANY_TABLE, pipeline.LABELS])])))
cases.append(("R11", "stage 18 (added 2026-12-02, entry 563): the step of the table of keys is the last of the end-to-end run, reads the company table, the price table, the home economy of each row and its settings file, which is a file in git, "
                      "and writes into a folder of its own",
              (local_ids[-1], [sorted(need.path for need in step.needs) for step in pipeline.STEPS if step.stage == "18"],
               [any(need.path == "Presentation settings.tsv" and need.how == pipeline.IN_GIT for need in step.needs) for step in pipeline.STEPS if step.stage == "18"],
               [any(path.startswith(pipeline.TABLES) for path in step.writes + step.also_writes) for step in pipeline.STEPS if step.stage == "18"]),
              ("18-keys", [sorted([pipeline.COMPANY_TABLE, pipeline.PRICES, pipeline.HOME_BY_ROW, "Presentation settings.tsv"])], [True], [False])))
cases.append(("R09", "the settings of stage 16 are an input of its two building steps, and a file in git", [any(need.path == "Non-material changes settings.tsv" and need.how == pipeline.IN_GIT for need in step.needs) for step in pipeline.STEPS if step.stage == "16"],
              [False, True, True]))

# the settings of the price collection (pure functions; added 2026-12-02, entry 522)
HEADING = "setting\tvalue\tallowed values\twhat the value does\tset by\n"
def settings_text(state="closed", queue="Processed data/Price collection/price queue of the keyed draw.tsv", second="yes", providers="Tiingo,Alpha Vantage", set_by="a test") -> str:
    return HEADING + f"state\t{state}\t\t\t{set_by}\nqueue\t{queue}\t\t\t\nsecond provider takes next\t{second}\t\t\t\nproviders\t{providers}\t\t\t\n"


def state_and_count(text):
    settings, problems = pipeline.read_price_settings(text)
    return pipeline.price_collection_state(settings, problems), len(problems)


cases.append(("Q01", "an absent settings file counts as closed, with one problem", state_and_count(None), ("closed", 1)))
cases.append(("Q02", "a valid file that says closed is closed, without a problem", state_and_count(settings_text()), ("closed", 0)))
cases.append(("Q03", "a valid file that says open is open, without a problem; a byte-order mark before the heading is ignored", (state_and_count(settings_text("open")), state_and_count("﻿" + settings_text("open"))),
              (("open", 0), ("open", 0))))
cases.append(("Q04", "open with an empty column set by, an unknown state, an unknown provider, a provider named twice, a queue outside the folder, a queue that is no table, "
                     "and a rule of the second provider that is neither yes nor no: each keeps the collection closed with one problem",
              [state_and_count(text) for text in (settings_text("open", set_by=""), settings_text("opened"), settings_text("open", providers="Tiingo,Yahoo"),
                                                   settings_text("open", providers="Tiingo,Tiingo"), settings_text("open", queue="../queue.tsv"), settings_text("open", queue="/queue.tsv"),
                                                   settings_text("open", queue="Processed data/queue.csv"), settings_text("open", second="maybe"))],
              [("closed", 1)] * 8))
cases.append(("Q05", "a missing row, two rows of one setting, and a file without the heading keep the collection closed",
              [state_and_count(text) for text in (settings_text("open").replace("providers\tTiingo,Alpha Vantage\t\t\t\n", ""), settings_text("open") + "state\topen\t\t\tagain\n", "state\topen\n")],
              [("closed", 1), ("closed", 1), ("closed", 1)]))
base_step = next(step for step in pipeline.FETCHES if step.id == "prices")
open_settings, _none = pipeline.read_price_settings(settings_text("open"))
built = pipeline.price_fetch_step(base_step, open_settings, 8)
cases.append(("Q06", "the step as it runs, from the settings of the last run: the hours, both providers, the queue of the draw as --queue-file, the second provider taking the next symbols; "
                     "a time limit of 8 hours and one more",
              (list(built.argv), built.time_limit),
              (["General tools/price_collection.py", "collect", "--hours", "8", "--providers", "Tiingo,Alpha Vantage", "--queue-file", "Processed data/Price collection/price queue of the keyed draw.tsv",
                "--second-provider-takes-next"], 9 * 3600)))
own_settings, _none = pipeline.read_price_settings(settings_text("open", queue=pipeline.OWN_QUEUE, second="no", providers="Tiingo"))
own = pipeline.price_fetch_step(base_step, own_settings, 2.5)
cases.append(("Q07", "with the tool's own queue: no --queue-file (the loop orders its queue anew), no rule of the second provider, only Tiingo's key file and the inputs of step 13-price-queue among the needs",
              (list(own.argv), own.time_limit, [need.path for need in own.needs if need.path.startswith("Keys")], pipeline.COVERAGE in [need.path for need in own.needs],
               pipeline.COVERAGE in [need.path for need in built.needs]),
              (["General tools/price_collection.py", "collect", "--hours", "2.5", "--providers", "Tiingo"], int(2.5 * 3600) + 3600, ["Keys (never commit)/tiingo auth header.txt"], True, False)))

# presence and data
(root / "empty.txt").write_text("")
(root / "full.txt").write_text("x")
(root / "folder").mkdir()
(root / "folder" / "file.txt").write_text("x")
(root / "heading only.tsv").write_text("a\tb\n")
(root / "with a row.tsv").write_text("a\tb\n1\t2\n")
with gzip.open(root / "small.tsv.gz", "wt") as handle:
    handle.write("a\n")
cases.append(("P01", "present: an empty file is absent, a file with a byte and a folder with a file are present, a pattern without a match is absent",
              [pipeline.present(root, name) for name in ("empty.txt", "full.txt", "folder", "nothing*.csv")], [False, True, True, False]))
cases.append(("P02", "data: a table with only its heading holds none; a table with a row holds some; a packed file of a few bytes holds none",
              [pipeline.has_a_row(root, name) for name in ("heading only.tsv", "with a row.tsv", "small.tsv.gz")], [False, True, False]))
cases.append(("P03", "a pattern of outputs counts each file it matches", pipeline.existing_paths(root, ["*.tsv", "full.txt", "absent.txt"]), ["heading only.tsv", "with a row.tsv", "full.txt"]))

# messages for a missing input
raw = Need("Data downloads/Source A/raw.csv", "a raw file", "fetch it again")
cases.append(("M01", "a missing downloaded file: the message names it, says how to get it, gives its address and the command of the gate",
              all(part in pipeline.how_to_get(root, raw) for part in ("Data downloads/Source A/raw.csv", "a raw file", "fetch it again", "https://example.org/raw.csv", "download_gate.py\" fetch")), True))
cases.append(("M02", "a file downloaded by hand: the message says that no program can repeat it",
              "by hand in a browser" in pipeline.how_to_get(root, Need("Data downloads/PSA/table.csv", "a table", "download it")), True))
needy = Step("needy", "9", "a step with a missing input", ("General tools/writer.py", "Processed data/z.tsv", "row"), needs=(raw, Need("Processed data/x.tsv", "x", "written by the step first")))
text = message(lambda: pipeline.run_step(new_run(root), needy, 1))
cases.append(("M03", "a step with missing inputs stops with code 2 and names each input", (outcome(lambda: pipeline.run_step(new_run(root), needy, 1)), "raw.csv" in text, "written by the step first" in text),
              (EXIT["prerequisite"], True, True)))

# running steps
run = new_run(root)
cases.append(("S01", "a step whose program writes a table with a row is done", outcome(lambda: pipeline.run_step(run, first, 1)), "done"))
cases.append(("S02", "the run remembers what it wrote", str((root / "Processed data/x.tsv").resolve()) in run.written, True))
empty_step = Step("empty", "9", "writes a heading only", ("General tools/writer.py", "Processed data/e.tsv", "heading"), writes=("Processed data/e.tsv",))
cases.append(("S03", "a program that ends without an error but writes no row stops the run with code 4", outcome(lambda: pipeline.run_step(new_run(root), empty_step, 2)), EXIT["empty"]))
failing = Step("failing", "9", "fails", ("General tools/failer.py",))
failing_text = message(lambda: pipeline.run_step(new_run(root), failing, 3))
cases.append(("S04", "a program that fails stops the run with code 3, and the message gives its last line", (outcome(lambda: pipeline.run_step(new_run(root), failing, 3)), "the input is wrong" in failing_text),
              (EXIT["failed"], True)))
slow = Step("slow", "9", "sleeps", ("General tools/sleeper.py",))
slow_text = message(lambda: pipeline.run_step(new_run(root, timeout=1), slow, 4))
cases.append(("S05", "a program past its time limit stops the run with code 3, and the message says so", (outcome(lambda: pipeline.run_step(new_run(root, timeout=1), slow, 4)), "time limit" in slow_text),
              (EXIT["failed"], True)))
own_limit = Step("own-limit", "9", "sleeps, with a time limit of its own", ("General tools/sleeper.py",), time_limit=1)
own_limit_text = message(lambda: pipeline.run_step(new_run(root, timeout=100), own_limit, 40))
cases.append(("S09", "a step with a time limit of its own is stopped at that limit, not at the run's (added 2026-12-02, entry 522)",
              (outcome(lambda: pipeline.run_step(new_run(root, timeout=100), own_limit, 41)), "time limit of 1 seconds" in own_limit_text), (EXIT["failed"], True)))
broken = Step("broken", "9", "a step whose command is not text", (None,))
broken_text = message(lambda: pipeline.guarded(new_run(root), broken, 5))
cases.append(("S06", "an unexpected error inside a step is caught with code 70 and names the step", (outcome(lambda: pipeline.guarded(new_run(root), broken, 5)), "step broken" in broken_text),
              (EXIT["unexpected"], True)))
optional = Step("optional", "9", "skips without its input", ("General tools/writer.py", "Processed data/o.tsv", "row"), needs=(Need("Processed data/never.tsv", "never", "no program writes it"),),
                writes=("Processed data/o.tsv",), skip_without=("Processed data/never.tsv",))
cases.append(("S07", "the end-to-end run skips a step that may be skipped; a run by name stops", (outcome(lambda: pipeline.run_step(new_run(root), optional, 6, skip_allowed=True)),
                                                                                                   outcome(lambda: pipeline.run_step(new_run(root), optional, 6))), ("skipped", EXIT["prerequisite"])))
dry = Step("dry", "9", "dry", ("General tools/writer.py", "Processed data/d.tsv", "row"), writes=("Processed data/d.tsv",))
pipeline.run_step(new_run(root, dry_run=True), dry, 7)
cases.append(("S08", "a dry run runs nothing", (root / "Processed data/d.tsv").exists(), False))
first_dry = Step("first-dry", "9", "writes dry1", ("General tools/writer.py", "Processed data/dry1.tsv", "row"), writes=("Processed data/dry1.tsv",))
second_dry = Step("second-dry", "9", "needs dry1", ("General tools/writer.py", "Processed data/dry2.tsv", "row"), needs=(Need("Processed data/dry1.tsv", "dry1", "written by the step first-dry"),),
                  writes=("Processed data/dry2.tsv",))
dry_run = new_run(root, dry_run=True)
cases.append(("D01", "a dry run takes the output of an earlier step of the same run as written: a step that needs it would run, and nothing is written",
              ([outcome(lambda: pipeline.run_step(dry_run, first_dry, 30)), outcome(lambda: pipeline.run_step(dry_run, second_dry, 31))],
               (root / "Processed data/dry1.tsv").exists(), (root / "Processed data/dry2.tsv").exists()), (["done", "done"], False, False)))
(root / "Processed data" / "dry3.tsv").write_text("a\tb\n1\t2\n")
first_build = Step("first-build", "9", "writes dry3", ("General tools/writer.py", "Processed data/dry3.tsv", "row"), writes=("Processed data/dry3.tsv",))
second_build = Step("second-build", "9", "writes dry3 again in the same run", ("General tools/writer.py", "Processed data/dry3.tsv", "row"), writes=("Processed data/dry3.tsv",))
aside_run = new_run(root, dry_run=True, set_aside=True)
pipeline.run_step(aside_run, first_build, 32)
pipeline.run_step(aside_run, second_build, 33)
cases.append(("D02", "a dry run with --set-aside sets an output aside once: a later step of the same run that writes it again finds it written by the run, as a real run would",
              (sum("would set aside | Processed data/dry3.tsv" in line for line in aside_run.report), (root / "Processed data" / "dry3.tsv").read_text()), (1, "a\tb\n1\t2\n")))

# outputs that exist
cases.append(("O01", "a step whose outputs exist and were not written by this run is not run (code 5)", outcome(lambda: pipeline.run_step(new_run(root), first, 8)), EXIT["outputs exist"]))
cases.append(("O02", "with --set-aside the step runs", outcome(lambda: pipeline.run_step(new_run(root, set_aside=True), first, 9)), "done"))
aside = root / "Processed data, set aside on 2026-12-02 00.00 before step first of run_pipeline.py" / "x.tsv"
cases.append(("O03", "the earlier output stands in a folder beside its own whose name says when and before which step; nothing was deleted", (aside.is_file(), (root / "Processed data/x.tsv").is_file()), (True, True)))
same_run = new_run(root, set_aside=True)
twice = Step("twice", "9", "writes y again", ("General tools/writer.py", "Processed data/y2.tsv", "row"), writes=("Processed data/y2.tsv",))
pipeline.run_step(same_run, twice, 10)
cases.append(("O04", "an output written earlier in the same run may be written again without setting it aside", outcome(lambda: pipeline.run_step(Run(**{**same_run.__dict__, "set_aside": False}), twice, 11)), "done"))

# the guard of the coverage
coverage = root / pipeline.COVERAGE
coverage.parent.mkdir(parents=True, exist_ok=True)
earlier = pipeline.set_aside_folder(coverage, "2026-12-02 00.00", "3-coverage") / coverage.name
earlier.parent.mkdir(parents=True, exist_ok=True)
earlier.write_text("company_number\tcovered\n1\tyes\n2\tyes\n")
coverage.write_text("company_number\tcovered\n1\tyes\n2\tno\n")
guard_step = next(step for step in pipeline.STEPS if step.id == "3-coverage")
cases.append(("G01", "the coverage built again with another covered set stops the run", outcome(lambda: pipeline.guard_of_the_coverage(new_run(root), guard_step)), EXIT["failed"]))
coverage.write_text("company_number\tcovered\n2\tyes\n1\tyes\n")
cases.append(("G02", "the same covered set passes", outcome(lambda: pipeline.guard_of_the_coverage(new_run(root), guard_step)), None))

# the statement files
(root / "Data downloads" / "SEC financial statement data sets").mkdir(parents=True)
for quarter in ("2010q1", "2010q2"):
    (root / "Data downloads" / "SEC financial statement data sets" / f"{quarter}.zip").write_text("x")
per_file = next(step for step in pipeline.STEPS if step.id == "5-statement-files")
cases.append(("F01", "a step per statement file gives one run for each statement file on disk, with its quarter", [runs[0][-1] for runs in pipeline.expanded(per_file, root)], ["2010q1", "2010q2"]))
labels_step = next(step for step in pipeline.STEPS if step.id == "1-labels")
cases.append(("F02", "the outputs of the labels are the label tables of the statement files on disk", pipeline.expanded(labels_step, root)[0][2],
              ["Processed data/SEC filer labels/2010q1.tsv", "Processed data/SEC filer labels/2010q2.tsv"]))
(root / "General tools" / "labeller.py").write_text(LABELLER)
(root / "Processed data" / "L").mkdir(parents=True)
(root / "Processed data" / "L" / "2009q4.tsv").write_text("a\nfrom a statement file no longer on disk\n")
(root / "Processed data" / "L" / "2010q1.tsv").write_text("a\nearlier\n")
labeller = Step("labeller", "1", "a table for each statement file on disk that has none", ("General tools/labeller.py",), writes=("Processed data/L/{quarter}.tsv",))
cases.append(("F03", "with --set-aside, a step run once whose outputs are named by quarter sets aside only the tables of the statement files on disk, and writes them again; "
                     "the table of a quarter without its statement file stays where it stands",
              (outcome(lambda: pipeline.run_step(new_run(root, set_aside=True), labeller, 12)), (root / "Processed data" / "L" / "2009q4.tsv").read_text().endswith("no longer on disk\n"),
               sorted(path.name for path in (root / "Processed data" / "L, set aside on 2026-12-02 00.00 before step labeller of run_pipeline.py").iterdir()),
               sorted(path.name for path in (root / "Processed data" / "L").iterdir())),
              ("done", True, ["2010q1.tsv"], ["2009q4.tsv", "2010q1.tsv", "2010q2.tsv"])))

# the main method's commands and refusals (their printed lines are kept out of the output of the tests)
def quiet_main(arguments: list[str]):
    printed = io.StringIO()
    with contextlib.redirect_stdout(printed):
        code = pipeline.main(arguments)
    return code, printed.getvalue()


bare = made_up_root()
code, printed = quiet_main(["fetch", "prices", "--allow-requests", "--hours", "1", "--root", str(bare)])
cases.append(("C01", "without the settings file the price fetch counts as closed and is refused (code 7), even with --allow-requests; the message names the file",
              (code, "Price collection settings.tsv" in printed and "is absent" in printed), (EXIT["refused"], True)))
opened = made_up_root()
(opened / pipeline.PRICE_SETTINGS).write_text(settings_text("closed", set_by="the student, entry 431"))
code, printed = quiet_main(["fetch", "prices", "--allow-requests", "--hours", "1", "--root", str(opened)])
cases.append(("C09", "a settings file that says closed refuses the price fetch (code 7); the message says who closed it and how to open it",
              (code, "entry 431" in printed, "To open it" in printed), (EXIT["refused"], True, True)))
(opened / pipeline.PRICE_SETTINGS).write_text(settings_text("open"))
cases.append(("C10", "open, but without --allow-requests: refused (code 7)", quiet_main(["fetch", "prices", "--hours", "1", "--root", str(opened)])[0], EXIT["refused"]))
code, printed = quiet_main(["fetch", "prices", "--allow-requests", "--root", str(opened)])
cases.append(("C11", "open, with --allow-requests but without --hours: code 2, and the message names --hours", (code, "--hours" in printed), (EXIT["prerequisite"], True)))
code, printed = quiet_main(["fetch", "prices", "--allow-requests", "--hours", "2", "--root", str(opened)])
cases.append(("C12", "open, but the queue and the key files are absent: code 2, and the message names the queue and each key file; nothing runs",
              (code, "price queue of the keyed draw.tsv" in printed, "tiingo auth header.txt" in printed, "alpha vantage key.txt" in printed), (EXIT["prerequisite"], True, True, True)))
for need in pipeline.price_fetch_step(base_step, open_settings, 2).needs:   # made-up stand-ins of every input, inside the temporary folder only
    (opened / need.path).parent.mkdir(parents=True, exist_ok=True)
    (opened / need.path).write_text("made up\n")
code, printed = quiet_main(["fetch", "prices", "--allow-requests", "--hours", "2", "--dry-run", "--root", str(opened)])
cases.append(("C13", "open, with every input present, as a dry run: it says what it would run (the hours, the providers, the queue, the rule of the second provider) and runs nothing (code 0)",
              (code, "would run | prices | " in printed, "collect --hours 2 --providers 'Tiingo,Alpha Vantage' --queue-file" in printed, "--second-provider-takes-next" in printed,
               "time limit 10800 seconds" in printed, (opened / "Processed data" / "Price collection" / "fetch log.tsv").read_text()),
              (EXIT["ok"], True, True, True, True, "made up\n")))
cases.append(("C02", "a fetch without --allow-requests is refused (code 7)", quiet_main(["fetch", "economy-series", "--root", str(bare)])[0], EXIT["refused"]))
cases.append(("C03", "an unknown step is named in the message (code 2)", quiet_main(["run", "no-such-step", "--root", str(bare)])[0], EXIT["prerequisite"]))
cases.append(("C04", "--from with an unknown step (code 2)", quiet_main(["all", "--from", "no-such-step", "--root", str(bare)])[0], EXIT["prerequisite"]))
code, printed = quiet_main(["all", "--root", str(bare)])
cases.append(("C05", "the end-to-end run in a folder without raw files stops at the first step with code 2, naming the statement files and how to get them",
              (code, "SEC financial statement data sets" in printed, "download_gate.py" in printed), (EXIT["prerequisite"], True, True)))
cases.append(("C06", "the list of steps ends without an error", quiet_main(["list", "--root", str(bare)])[0], EXIT["ok"]))
cases.append(("C07", "each run writes its report into a folder of its own, also when two runs of the same command start in the same minute (C04 and C05: two runs of all, two reports)",
              len(list((bare / "Processed data" / "Pipeline runs").glob("* all*/report of the run.txt"))), 2))
code, printed = quiet_main(["check", "tables", "--root", str(bare)])
cases.append(("C08", "a check whose tables are absent is not run; the command ends with code 2 and names the company table and the step that writes it",
              (code, "company measures by fiscal year.tsv" in printed, "14-company-tables-with-c19" in printed), (EXIT["prerequisite"], True, True)))

# checks
absent_check = Step("absent-check", "—", "needs a table that is absent", ("General tools/writer.py", "Processed data/never written.tsv", "row"), kind="check", group="data",
                    needs=(Need("Processed data/absent.tsv", "a table", "written by the step x"),))
absent_run = new_run(root)
cases.append(("K01", "a check whose prerequisite is missing is not run, and the report names the missing input",
              (pipeline.run_check(absent_run, absent_check, 20), any("absent.tsv" in line for line in absent_run.report), (root / "Processed data/never written.tsv").exists()),
              ("not run", True, False)))
(root / "Processed data" / "profile.tsv").write_text("a\tb\nearlier\t1\n")
rewriting_check = Step("rewriting-check", "—", "writes its profile again", ("General tools/writer.py", "Processed data/profile.tsv", "row"), kind="check", group="data",
                       also_writes=("Processed data/profile.tsv",))
rewriting_run = new_run(root)
outcome_of_the_check = pipeline.run_check(rewriting_run, rewriting_check, 21)
kept_copy = rewriting_run.folder / "profile (as it stood before the check rewriting-check).tsv"
cases.append(("K02", "before a check writes a file again, a copy of the earlier file is kept in the folder of the run",
              (outcome_of_the_check, kept_copy.is_file() and "earlier" in kept_copy.read_text(), (root / "Processed data" / "profile.tsv").read_text()), ("passed", True, "a\tb\n1\t2\n")))
cases.append(("K03", "the code of a set of checks: a failed check before a check not run, a check not run before a pass",
              [pipeline.checks_code(outcomes) for outcomes in ({"a": "FAILED", "b": "not run"}, {"a": "passed", "b": "not run"}, {"a": "passed", "b": "would run"})],
              [EXIT["check failed"], EXIT["prerequisite"], EXIT["ok"]]))
cases.append(("M04", "the gate's options for the hosts that need a contact or a key: the files are named, never read",
              [pipeline.gate_options(address) for address in ("https://www.sec.gov/x", "https://api.tiingo.com/x", "https://www.alphavantage.co/query?apikey=KEY_FROM_FILE", "https://example.org/x")],
              [' --contact "$(cut -d\' \' -f2- \'Keys (never commit)/sec contact header.txt\')"', ' --auth-header-file "Keys (never commit)/tiingo auth header.txt" --skip-size-request',
               ' --key-in-address-file "Keys (never commit)/alpha vantage key.txt" --skip-size-request', ""]))

failed = 0
for identifier, what, got, expected in cases:
    if PLANT and identifier == "S03":
        expected = EXIT["ok"]
    ok = got == expected
    failed += not ok
    print(f"{identifier} | {what} | {got!r} | {expected!r} | {'pass' if ok else 'FAIL'}")
if failed:   # the made-up folders are kept for a look at what failed
    print(f"tests | {len(cases)} | failed | {failed} | temporary folders | kept | {root} | {bare} | {opened}")
else:        # every test passed: the three made-up folders that this program made are removed, so that no run leaves data behind (the student's order of entry 510)
    shutil.rmtree(root)
    shutil.rmtree(bare)
    shutil.rmtree(opened)
    print(f"tests | {len(cases)} | failed | {failed} | temporary folders | removed")
sys.exit(1 if failed else 0)
