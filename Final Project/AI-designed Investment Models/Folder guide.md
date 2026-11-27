# Folder guide

Variant "Evaluation of AI-designed Investment Models". Written by the AI (Claude Fable 5.2) on 2026-11-25 from section 3 of the plan that the student approved (decision record, entry 37). It says where each kind of file lies and which rules hold for the folders. It is kept current: a new folder is entered here when it is made.

Parts of this guide are proposals of the AI that the student approved with the plan. The student's own orders behind it are quoted in the decision record, section 2 (folders, downloads and splits; data and splits in common; overwrites and deletes; a central script per model).

## 1. What lies where

Everything lies in `Final Project/AI-designed Investment Models/`. A folder marked "not made yet" is made when it is first needed.

```
Gemini Deep Research Report.pdf     where the student put it; not moved
AI use and decision record.md       the detailed log of the student's actions and the AI's
AI-NOTES.md                         the short running list, at most 300 words
File index.md                       where the work stands; one row per file or folder, with pointers
SOURCES.md                          one block per source, fit for APA references
Folder guide.md                     this guide
Measures catalogue.md               result 1 of the search (not made yet)
                                    [added 09:06 on 2026-11-26: the file exists since stage 3; its section 13 is the one list of the measures in use]
Measures register.tsv               [added 09:20 on 2026-11-26] one row per measure: definition, ruling, program, values, use; start here for any question on a measure
Measures register (readable view).md the same as a page to read, written by a program
Data source catalogue.md            result 2 of the search
Gemini report stock-take.md         what the Gemini report names: sources, measures, codes, references
Log evidence/                       word-for-word copies, written by a script from the session transcript:
                                    the student's messages, the AI's questions with their options in the
                                    order shown, and each plan version as it was handed over
Keys (never commit)/                the student's keys for data accounts; git ignores the folder; no script prints them
Data downloads/                     every downloaded file of every source, as downloaded; never changed
    Download manifest.md            one row per file: source, address, size, SHA-256, type found,
                                    screening result, terms, who, when
    originals.sha256                the hashes, for re-checking
    _incoming/                      where a download waits until it is screened
    <source name>/                  one folder per source
Processed data/                     tables made from the downloads by code; shared by all
                                    models; can be rebuilt
    <table name>/                   the table and its record: inputs with hashes, code hash, rows, columns
Data splits/                        (not made yet) training copies and locked test copies of processed tables
    Split register.md               every split: unit, method, strata, share, seed text, tables, who decided, state
    Test set readings.csv           one line per opening, written at the student's decision
    <split name>/units.csv          which unit is on which side
    <split name>/training/          copies
    <split name>/test (locked)/     copies
General tools/                      code used for more than one purpose, with tests
Source search/                      the search tool, its tests, its query log, the texts it searches
Ad hoc/<date> <purpose>/            (not made yet) one-off scripts with their outputs; nothing imports from here
Checks/                             numeric checks of the documents at this level
Models and simulations/             (not made yet)
    Comparison register.md          which results are compared, and what they must share
    <model or simulation name>/     everything of one model: its code; one central script with a main
                                    method, so that one command runs it; settings; outputs; its own
                                    checks; `README.md` and `Data use.md`
```

Two entries were added while the plan was carried out and are not in the plan's tree: `Log evidence/` (2026-11-25, for the student's order that proposals, their order and decisions are recorded) and `Gemini report stock-take.md` (2026-11-25, stage 1).

## 2. Rules

1. **One direction.** `Data downloads` → `Processed data` → `Data splits` → a model. No step writes backwards.
2. **Downloads are never changed.** Only the download gate (`General tools/download_gate.py`) writes into `Data downloads`, and only new files. A newer version of a file gets its own dated folder. After screening a file is set read-only; `originals.sha256` lets any later run re-check it. A difference gives a warning and stops nothing.
3. **Processed tables are made by code only**, never edited by hand. Each has a record that names its inputs by hash, so it can be rebuilt and compared.
4. **Splits are copies of processed tables**, made only by the split tool. A check counts that the copies together hold exactly the rows the split rule covers, that no unit is on both sides, and how many rows the rule leaves out and why.
5. **A model reads data only through the one loader** in `General tools`. Its code holds no path into `Data downloads`, `Processed data` or `test (locked)`; a test scans for that.
6. **Specific against general.** Code that one model uses lives in that model's folder. When a second model needs it, it moves to `General tools` with tests, and the log says so. One-off work goes to `Ad hoc` and is never imported.
7. **One central script per model or simulation, with a main method.** One command runs the model from the copies to its results; `--help` lists its steps; its `README.md` gives the command and what to expect, so that another person or AI agent can repeat and check it.
8. **A model may use its own sampling, processing and subsets of the training data**, kept in its folder with a record. If a model uses other test data than the master test set, that is written into its `README.md` and `Data use.md`, the split register, the comparison register, the file index, and beside each of its results.
9. **No overwrite or delete happens by default.** A script that can overwrite or delete does so only on input from the person who runs it: a typed y or n, or a flag. When the AI runs such a script it asks the student first and gives that input only after the student's yes; that part is the AI's reading of the student's rule. Downloaded files are outside this: they are never overwritten (rule 2).

## 3. What is not built yet, and why

The split tool, the loader, scoring and the compliance checker are described in the approved plan (sections 5 and 6) and are **not built**. The student directs the analysis (decision record, entry 34); the AI builds them when the student directs a model or a comparison.

## 4. Downloads in short

The student permitted downloads without asking under a condition (decision record, entry 18). The download gate keeps to it: the source must be the publisher's own site or an established repository; the size is read first; a file waits in `Data downloads/_incoming/` until it is screened by the type found in its content; a file that fails stays there unopened and the student is told; nothing is deleted. At least 3 GB of the disk stays free (the AI's own rule). The full rules are in section 4 of the approved plan and in the gate's own text.

## Added 2026-11-25, 18:36

- **Made:** `Processed data/Company list/` and `Processed data/Ticker to company key/`, each a table with its record, written by `General tools/build_company_list.py`.
- **Not made yet:** `Data splits/`. The split tool and the loader exist and are tested; no split has been made.
- **Changed by the student's ruling of 18:23 (decision record, entry 144):** the test set may be read by the AI for tests, and nothing measured on it may influence the training side. The list that the plan called "Test set openings" is therefore a list of readings, `Data splits/Test set readings.csv`, written by the loader at every reading of the test side. The earlier rule that the test copies are read only after an opening line no longer holds.

## Added 2026-11-25, 18:57

- **Made:** `Data splits/master/` (the list of sides, `units.csv`, and its entry) and `Data splits/Split register.md`; `Processed data/SEC filer labels/` (one small table per quarter).
- **Rule 2 changed by the student's order of 18:44 (decision record, entry 153):** a downloaded file is still never changed, but one that is no longer needed may be deleted on the student's order. Each deletion is written into `Data downloads/Deleted files.tsv`; the manifest row with the address stays. The gate's command `retire` does this and deletes nothing without the flag `--yes-delete`.
- **A superseded processed table is kept** beside the new one under a name that says so; nothing was overwritten.

## Added 2026-11-25, 20:10

- **Made:** `Processed data/Company profit/` (written by `General tools/find_company_profit.py`), with `Processed data/Company profit/Text search/` inside it (written by `General tools/search_filing_text_for_profit.py`); `Data downloads/SEC company facts/` (one bulk file, read as a stream); `Ad hoc/2026-11-25 Profit search/` (the scripts and tables that sorted the companies without a profit by cause).
- **Rule 2 as applied to the profit search (student's order of 19:52, decision record, entry 189):** reports fetched for one company may be deleted after they were read. The search tool deletes only when it is started with the flag `--delete-after-reading`, and only through the gate's `retire` command, so every deleted file is in `Data downloads/Deleted files.tsv` and its address stays in the manifest.
- **The gate's limit on unpacked size** was raised by a flag for the one bulk file of company facts (19.6 GB unpacked, never unpacked).

## Added 2026-11-25, 22:05 (student's order of 22:00, decision record, entry 214)

**The tree of section 1 shows the plan's layout. What exists on disk beyond it, and where it belongs:**

- At the top level: `Work in progress.md` (methods and state for going on after a shutdown; entry 208); the result documents `Gemini report stock-take.md`, `Rulings on measures and what followed.md`, `Stage 5 report.md`, `Banks and insurers.md`, `Coverage and spreads.md`; `Keys (never commit)/`; `Log evidence/`.
- `Processed data/Commitments/` (written by `General tools/find_commitment_facts.py` and `General tools/choose_commitment_tags.py`).
- A processed folder that was replaced is kept beside the new one with "(superseded)" in its name: `Processed data/Company profit, first run 20.00 (superseded)/`, `Processed data/Commitments, first pass 21.33 (superseded)/`. Rule 9 stands: nothing is overwritten without the student's input, so the AI moves the old tables aside.
- `Ad hoc/2026-11-25 Commitment search trial/`.
- Still not made: `Models and simulations/`, `Checks/` for the profit and commitment searches, and any copy of a table under `Data splits/master/` (the split itself exists).
- What every file is for: `File index.md`. What is running and what comes next: `Work in progress.md`.

## Added 2026-11-27 (student's order of 09:40, decision record, entry 368)

- **Made:** `General tools/economy_files.py`, the one reader of the downloaded economy files (World Bank, BIS, the BEA's monthly file, Kenneth French's factors), with `General tools/test_economy_files.py`. New code reads these files through it. The older check scripts and one-off scripts that read them with their own lines are left as they were run.
- **Made:** `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/` (analysis for the student's decision on the scope of collection; nothing imports from it). Its report holds a map of the pipeline: which program serves which stage, and which stages have no program yet.
- **Still not made:** any table of economy measures under `Processed data/`; any program that fetches prices or economy series for all companies; `Models and simulations/`.
- **Rule 9 as applied on 2026-11-27:** the AI gave its own new scripts the flag to replace their own outputs of the same job, written minutes before and cited nowhere. No table of the project and no file written before that job was replaced. The readable view of the measures register was written anew after the old one was moved aside under a name that says so.
