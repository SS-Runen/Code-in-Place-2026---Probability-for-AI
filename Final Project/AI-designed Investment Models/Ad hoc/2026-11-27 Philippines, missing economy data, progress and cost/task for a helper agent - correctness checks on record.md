# Task for a helper agent: which checks of correctness are on record for the company data

Written by the AI (Claude Fable 5.2) on 2026-11-27 for one helper agent (Sonnet 5.5 at maximum effort; row B of the agent assignment guide: knowledge work over many documents). The task is given whole in this file.

## What the job is for

A student's course project relates share prices to company profit and to economy measures. Company data were taken from filings of the U.S. Securities and Exchange Commission in several ways ("data products", listed below). The student asks how much of the processed company data has been checked for correctness. Your job is to find, in the project's own records, **every check that compared extracted or processed company data with something else** (a second reader, tagged values, the source text, a reference read, another table), and to report each with its numbers and the exact place where it is recorded.

You report what the records say. You do not judge whether the checks are enough, and you compute no new number.

## The folder

Everything is under `/home/joachim/Documents/GitHub/Code-in-Place-2026---Probability-for-AI/Final Project/AI-designed Investment Models/` (called "the variant" below), plus one guide outside it.

## What to read

1. `AI use and decision record.md`: section 4 is a numbered table, one entry per line, lines about 278 to 665. The lines are very long. Read all entries, in ranges of lines. This is the main source.
2. `Values from report text.md`, `Profit text search results.md`, `Essential items by company.md`, `Coverage and spreads.md` (sections 5 and 6), `Banks and insurers.md`, `Stage 5 report.md`, `Work in progress.md`.
3. `Ad hoc/2026-11-27 Extraction check preparation and jurisdiction scan/report (written by the AI, 2026-11-27).md` (sections 3, 4, 5.1, 7 and 8) and `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/report (written by the AI, 2026-11-27).md` (sections 3, 8 and 10).
4. `Ad hoc/2026-11-26 Search methods/`: the markdown files in this folder and in `run on the remaining reports/` and `run on the remaining reports/spot checks/` that describe tests, results or progress (not the answer files, not the request files, not the search hits, not the report texts).
5. `/home/joachim/Documents/GitHub/Code-in-Place-2026---Probability-for-AI/2026-11-26 13-46 Agent model selection for the investment-models project/Agent model assignment guide.md`, sections 7 and 12.
6. `File index.md`, to find a document you need that is not named here.

## The data products

Use these names. If the records name a product that is not in this list, add it.

- P1 the list of companies (21,317 companies) and the key from stock symbols to companies
- P2 profit by fiscal year from tagged facts (`Processed data/Company profit/`)
- P3 the other essential items from tagged facts: which company has which item (`Processed data/Essential items/`), size, revenue, physical assets and capital expenditure
- P4 commitments (`Processed data/Commitments/`)
- P5 the profit text search (`Processed data/Company profit/Text search/`)
- P6 the pattern reader's picks from report text (`Processed data/Values from report text/`)
- P7 values from report text that programs accepted without an agent (the "two-reader rule", the "identity rule") in the run on the remaining reports
- P8 the agents' spot-check answers of that run (1,013 answer files)
- P9 the reference reads (whole reports read by helper agents)
- P10 the master split (which company is on the training side and which on the test side)

## What to write

Write exactly one file and nothing else:

`/home/joachim/Documents/GitHub/Code-in-Place-2026---Probability-for-AI/Final Project/AI-designed Investment Models/Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/correctness checks on record (by a helper agent, Sonnet 5.5).md`

Its first line: `# Correctness checks on record (written by a helper agent, Claude Sonnet 5.5, on 2026-11-27; not checked yet by the main session)`.

Then three tables in markdown.

**Table 1, one row per check.** Columns:
1. id (K1, K2, …, in the order of time)
2. data product checked (P1 to P10)
3. what was compared with what (the yardstick)
4. who or what compared (a program; the AI's main session; a helper agent, with its model if the record names it)
5. the sample: how many companies, reports or values, and how they were chosen (all; a keyed sample; the training side; "not stated")
6. the result in the record's own numbers (for example "10 of 120 picks judged wrong")
7. where it is recorded: the file, and the entry number or the section, and the line number
8. limits that the record itself states for this check

A check of a document's own arithmetic (the scripts in `Checks/` and the scripts named `check_report_numbers.py`) is not a check of the company data: do not list each of those; say in one sentence under the table that they exist and what they check.
A check of form only (the number of cells in an answer line, a file that parses) is listed, and marked "form only" in column 3.

**Table 2, one row per data product.** Columns: product; how many companies and how many values it holds, as the records say (with the place); the ids of the checks of table 1 that cover it; a plain statement if you found no check of correctness for it ("no check of correctness found in the files read").

**Table 3, open points on record that bear on correctness.** One row per point: a ruling that is still open, a convention that differs between two products (for example the sign of a value), a definition that changed after a table was written, a known kind of error. Columns: the point; the products it touches; where it is recorded.

End the file with a short list "What I did not read", naming any file of the reading list you could not read in full.

## Rules

- Every row names its place: file, entry or section, and line. A point without a place is not written.
- Copy numbers exactly as the record writes them. If two places give different numbers for the same thing, give both with their places and say that they differ.
- Do not compute, estimate or round. Do not give an opinion or a recommendation.
- If you find nothing on a product, say so and say which files you searched for it.
- Read only. Do not change, move or delete any file. Do not run programs or scripts. Do not open `Data downloads/`, `Processed data/`, `Keys (never commit)/` or `Log evidence/`. Do not use the web. Download nothing.
- Use the Read and Grep tools for reading and the Write tool once, for the one output file. Start no other agent.
- Your last message to the main session is at most ten lines: the path of the file, the number of rows of each table, and anything that stopped you.
