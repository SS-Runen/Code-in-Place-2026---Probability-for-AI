# File and Folder Catalog — AI-designed Investment Models

Repository-relative index of all reusable, non-temporary files and folders under `Final Project/AI-designed Investment Models/`. Every `.py` description is taken from its module docstring (first line where present; factual summary where a historical check file has no docstring). Updated on 2026-12-11.

*Excluded by design:*
- `Final Project/AI-designed Investment Models/Secrets/` — git-ignored credentials directory (never opened, listed, or indexed).
- Cached raw HTTP bodies and extracted plain-text dumps under `Final Project/AI-designed Investment Models/Data Downloads/Reference pages/Pages as fetched/` and `Pages as text/` (indexed via `fetch record.tsv` and the round address `.tsv` files listed below).

## Top-level project files and records

| Path (repository-relative) | Role / Description |
| :- | :- |
| `Final Project/AI-designed Investment Models/File_and_Folder_Catalog.md` | This catalog of reusable, non-temporary files and folders in the project. |
| `Final Project/AI-designed Investment Models/Log of analysis and data processing decisions, begun 2026-12-07.md` | Append-only decision and analysis log (maintained exclusively via `Record tools/add_log_entry.py`). |
| `Final Project/AI-designed Investment Models/Running list of AI use, begun 2026-12-07.md` | Student-owned running list of AI use (AI does not edit this file; log entry 52). |
| `Final Project/AI-designed Investment Models/References.md` | APA 7th edition bibliography of verified project references (checked with `Reference tools/check_reference_list.py`). |
| `Final Project/AI-designed Investment Models/Data Sources.md` | Placeholder for APA 7th edition data-source entries and terms-of-use records (populated in Stage 0–2). |
| `Final Project/AI-designed Investment Models/Record of helper agent calls, begun 2026-12-07.tsv` | Append-only TSV record of helper-agent runs, models, timestamps, and outcomes. |

## Data collection plan and numerical checks (`Data collection plan/`)

| Path (repository-relative) | Role / Description |
| :- | :- |
| `Final Project/AI-designed Investment Models/Data collection plan/README.md` | Overview of plan versions, audit documents, and numerical check programs in this folder. |
| `Final Project/AI-designed Investment Models/Data collection plan/Data collection plan, third version, approved 2026-12-07.md` | Third version of the data collection plan (approved 2026-12-07; superseded in full by Version 4 on 2026-12-11 per log entries 142 and 149; preserved untouched as historical baseline in git commit `6990397`). |
| `Final Project/AI-designed Investment Models/Data collection plan/Data collection plan, fourth version, proposed 2026-12-10.md` | **APPROVED plan in force (approved 2026-12-11, log entry 149).** Standalone fourth version of the data collection plan replacing Version 3 in full (Choice C1, log entry 142), transferring all useful Version 3 content with origin marks, incorporating student 2026-12-10 decisions, resolving all verified audit findings, and mapping all 30 open student choices 1-to-1 in Section 17 (`PRE-1`–`PRE-5`, `G1-01`–`G1-25`). |
| `Final Project/AI-designed Investment Models/Data collection plan/Inventory of differences between the third and the fourth version, written by a helper agent 2026-12-10.md` | One-time-use line-by-line comparison of Version 3 and the initial draft of Version 4 produced by a helper agent on 2026-12-10 (to be deleted immediately after archival planning commit; log entry 149). |
| `Final Project/AI-designed Investment Models/Data collection plan/Revision proposal for the fourth version, written 2026-12-10.md` | One-time-use 60-item audit and revision proposal for the initial draft of Version 4 written on 2026-12-10 (to be deleted immediately after archival planning commit; log entry 149). |
| `Final Project/AI-designed Investment Models/Data collection plan/Inventory of the third version against the revised fourth version, written by a helper agent 2026-12-10.md` | One-time-use line-by-line comparison of Version 3 against the revised 715-line Version 4 produced by a helper agent on 2026-12-10 (to be deleted immediately after archival planning commit; log entry 149). |
| `Final Project/AI-designed Investment Models/Data collection plan/Second audit of the revised fourth version, written 2026-12-10.md` | One-time-use second audit of the revised 715-line Version 4 covering 35 defects/open items, 48 absent Version 3 items, and Section 11 standalone requirements, written on 2026-12-10 (to be deleted immediately after archival planning commit; log entry 149). |
| `Final Project/AI-designed Investment Models/Data collection plan/Checks of the numbers in the plan/plan_check_1_formulas_and_skew_adjustments.py` | Checks of formulas that the data collection plan cites: sample sizes (item 1), the range that holds 50% (2), the largest of several estimates (3), complete cases (4), allocation over strata (5), pooling across strata (6), the range for a stratum that is not sampled (7), the effective number of companies (8), the funding rule (9). All data is SIMULATED or MADE UP; nothing is read from or written to disk. |
| `Final Project/AI-designed Investment Models/Data collection plan/Checks of the numbers in the plan/plan_check_1_formulas_and_skew_adjustments, output of the saved program.txt` | Saved deterministic output of `plan_check_1_formulas_and_skew_adjustments.py`. |
| `Final Project/AI-designed Investment Models/Data collection plan/Checks of the numbers in the plan/plan_check_2a_precision_of_the_noise_floor.py` | Historical Version 3 check program simulating precision of the 95th-percentile noise floor at 200 vs. 2,200 placebo copies (no module docstring). |
| `Final Project/AI-designed Investment Models/Data collection plan/Checks of the numbers in the plan/plan_check_2a_precision_of_the_noise_floor, output as printed in the session.txt` | Saved session output of `plan_check_2a_precision_of_the_noise_floor.py`. |
| `Final Project/AI-designed Investment Models/Data collection plan/Checks of the numbers in the plan/plan_check_2b_placebo_and_verdict_rules.py` | Historical Version 3 check program simulating economy/company placebo centres and comparing Version 2 vs. Version 3 verdict rules (no module docstring). |
| `Final Project/AI-designed Investment Models/Data collection plan/Checks of the numbers in the plan/plan_check_2b_placebo_and_verdict_rules, output as printed in the session.txt` | Saved session output of `plan_check_2b_placebo_and_verdict_rules.py`. |
| `Final Project/AI-designed Investment Models/Data collection plan/Checks of the numbers in the plan/plan_check_3_formulas_recomputed.py` | Historical Version 3 check program recomputing sample-size, power, and allocation formulas (no module docstring). |
| `Final Project/AI-designed Investment Models/Data collection plan/Checks of the numbers in the plan/plan_check_3_formulas_recomputed, output as printed in the session.txt` | Saved session output of `plan_check_3_formulas_recomputed.py`. |
| `Final Project/AI-designed Investment Models/Data collection plan/Checks of the numbers in the plan/plan_check_4_reconciled_checks.py` | Centralized, reusable, pure-function verification script for the fourth version of the data collection plan (revised against the 2026-12-10 revision proposal, second audit, helper inventory, and independent sanity checks). |
| `Final Project/AI-designed Investment Models/Data collection plan/Checks of the numbers in the plan/plan_check_4_reconciled_checks, output of the saved program.txt` | Saved deterministic output of `plan_check_4_reconciled_checks.py --segments all`. |

## Reusable recording and audit tools (`Record tools/`)

| Path (repository-relative) | Role / Description |
| :- | :- |
| `Final Project/AI-designed Investment Models/Record tools/add_log_entry.py` | Adds one entry to the log of analysis and data processing decisions of the final project. |
| `Final Project/AI-designed Investment Models/Record tools/test_add_log_entry.py` | Tests of `add_log_entry.py`, the program that adds entries to the log of analysis and data processing decisions. |
| `Final Project/AI-designed Investment Models/Record tools/student_messages.py` | Reads what the student typed in one Claude Code session transcript (`.jsonl`): lists the messages with the time each was sent, and checks that passages quoted in a text stand word for word in those messages. |
| `Final Project/AI-designed Investment Models/Record tools/test_student_messages.py` | Tests of `student_messages.py`. Every transcript used here is a small made-up one that the test writes itself into a temporary folder; none is a real conversation. |

## Reusable download, search, reference, and delegation tools (`Data Downloads/`)

### Overview docs and research notes

| Path (repository-relative) | Role / Description |
| :- | :- |
| `Final Project/AI-designed Investment Models/Data Downloads/README.md` | Documentation for the `Data Downloads/` tools, fetch conventions, and delegation tables. |
| `Final Project/AI-designed Investment Models/Data Downloads/Business Fundamentals and Macroeconomic Data Sources.md` | Candidate business-fundamentals and macroeconomic data sources surveyed for the project. |
| `Final Project/AI-designed Investment Models/Data Downloads/Economic or business metrics that affect stock prices - Gemini 4 Neon.md` | Initial unverified research survey of economic and business metrics linked to stock prices (to be verified against primary sources in Stage 2). |

### Download and text-search tools (`Data Downloads/Download tools/`)

| Path (repository-relative) | Role / Description |
| :- | :- |
| `Final Project/AI-designed Investment Models/Data Downloads/Download tools/fetch_pages.py` | Fetches the web addresses of a list, once each, and keeps what came back together with a record of each request. *(Reused in pipeline for pacing, redirect caps, and fetch provenance.)* |
| `Final Project/AI-designed Investment Models/Data Downloads/Download tools/pages_to_text.py` | Turns the pages that `fetch_pages.py` kept into plain text, so that they can be read and searched without a browser. *(Reused for Stage 0 terms-of-use text extraction.)* |
| `Final Project/AI-designed Investment Models/Data Downloads/Download tools/find_passages.py` | Finds passages in text files by fixed steps, without a language model: either every place where an exact phrase stands ("exact"), or the passages that rank highest for a query under BM25 ("ranked"). *(Reused for deterministic text lookup.)* |
| `Final Project/AI-designed Investment Models/Data Downloads/Download tools/aa_embedded_data.py` | Reads the data that a page of `artificialanalysis.ai` carries inside itself, so that model results need not be read off charts by eye. |
| `Final Project/AI-designed Investment Models/Data Downloads/Download tools/test_page_tools.py` | Tests of `fetch_pages.py` and `pages_to_text.py`. They send no request to any site: they test the functions that need no network, and the text maker on small pages written here. |
| `Final Project/AI-designed Investment Models/Data Downloads/Download tools/test_find_passages.py` | Tests of `find_passages.py`. Every text used here is a small made-up one that the test writes itself into a temporary folder. |

### Reference verification tools (`Data Downloads/Reference tools/`)

| Path (repository-relative) | Role / Description |
| :- | :- |
| `Final Project/AI-designed Investment Models/Data Downloads/Reference tools/apa_authors.py` | Writes the author element of an APA (7th edition) reference from a saved record, so that long author lists are not typed by hand. *(Reused for `Data Sources.md` and `References.md`.)* |
| `Final Project/AI-designed Investment Models/Data Downloads/Reference tools/check_reference_list.py` | Checks, by fixed steps, a Markdown file that cites sources in APA (7th edition) author-date form and lists them under one heading: that citations and entries match both ways, that entries stand in order, and that addresses and identifiers have the right form. *(Reused in Stage 0–2 and verification.)* |
| `Final Project/AI-designed Investment Models/Data Downloads/Reference tools/test_apa_authors.py` | Tests of `apa_authors.py`. Every record used here is a small made-up one written in this file; none is a real publication. |
| `Final Project/AI-designed Investment Models/Data Downloads/Reference tools/test_check_reference_list.py` | Tests of `check_reference_list.py`. Every reference file used here is a small made-up one; its authors, titles and addresses do not exist. |

### Delegation and selection tools (`Data Downloads/Delegation tools/`)

| Path (repository-relative) | Role / Description |
| :- | :- |
| `Final Project/AI-designed Investment Models/Data Downloads/Delegation tools/rows_equal_to_best.py` | Names, for a kind of work or for a set of methods, the rows whose score is treated as equal to the best score, and then the cheapest of those rows. A "row" is one model at one effort level (for example "Fable 5.2 high") or, in a table of methods, one method (for example "BM25 search, then the model reads"). *(Reused directly in Gate 2+ candidate-set selection, Section 7.5.)* |
| `Final Project/AI-designed Investment Models/Data Downloads/Delegation tools/test_rows_equal_to_best.py` | Tests of `rows_equal_to_best.py`. |
| `Final Project/AI-designed Investment Models/Data Downloads/Delegation tools/briefcase_elo_intervals.py` | Reads, from the AA-Briefcase page of Artificial Analysis as fetched, the Elo rating and its interval for every row (model and effort level) of the table of models, and writes them as one table. |
| `Final Project/AI-designed Investment Models/Data Downloads/Delegation tools/test_briefcase_elo_intervals.py` | Tests of `briefcase_elo_intervals.py`. Every page, table and number used here is a small made-up one that the test writes itself into a temporary folder. |
| `Final Project/AI-designed Investment Models/Data Downloads/Delegation tools/check_helper_files.py` | Compares the helper definition files of Claude Code (the files `.claude/agents/*.md`; Claude Code calls a helper a subagent) with the rows that `rows_equal_to_best.py` chooses for the kinds of work. It is run after the table of models was fetched anew, after the kinds file changed, or after the student changed a parameter of the rule, so that no helper file keeps a model or an effort that the rule no longer chooses. |
| `Final Project/AI-designed Investment Models/Data Downloads/Delegation tools/test_check_helper_files.py` | Tests of `check_helper_files.py`. Every table of models, kinds file and helper file used here is a small made-up one that the test writes itself into a temporary folder; the model names "Claude Alpha 1.5" and "Claude Beta 2.0" are made up. |
| `Final Project/AI-designed Investment Models/Data Downloads/Delegation tools/claude_models_from_aa_pages.py` | Builds one table of the Claude models, at every effort level that the Artificial Analysis model pages carry, from the data embedded in those pages. |
| `Final Project/AI-designed Investment Models/Data Downloads/Delegation tools/livebench_rows.py` | Turns the files that the benchmark LiveBench 2.0 publishes for one release into two tables for the delegation tools of this folder: a table of the overall score per row (model and effort) that `rows_equal_to_best.py` reads with `--other-evaluations`, and a table of methods that `rows_equal_to_best.py methods` reads. |
| `Final Project/AI-designed Investment Models/Data Downloads/Delegation tools/test_livebench_rows.py` | Tests of `livebench_rows.py`. |
| `Final Project/AI-designed Investment Models/Data Downloads/Delegation tools/AA-Briefcase Elo intervals of the Claude models, page fetched 2026-12-07.tsv` | Extracted AA-Briefcase Elo intervals table (fetched 2026-12-07). |
| `Final Project/AI-designed Investment Models/Data Downloads/Delegation tools/Claude models on the Artificial Analysis pages fetched 2026-12-07.tsv` | Extracted Artificial Analysis Claude model benchmark table (fetched 2026-12-07). |
| `Final Project/AI-designed Investment Models/Data Downloads/Delegation tools/Kinds of work and their evaluations.tsv` | Mapping of delegation work kinds to benchmark evaluations. |
| `Final Project/AI-designed Investment Models/Data Downloads/Delegation tools/LiveBench 2.0 overall per row, release 20261106, computed 2026-12-07.tsv` | Computed LiveBench 2.0 overall scores per model/effort row (release 20261106). |
| `Final Project/AI-designed Investment Models/Data Downloads/Delegation tools/LiveBench 2.0 rows and the rows of the table of models.tsv` | Crosswalk aligning LiveBench 2.0 rows to the Artificial Analysis model table. |
| `Final Project/AI-designed Investment Models/Data Downloads/Delegation tools/LiveBench 2.0 suite by suite as a table of methods, release 20261106, computed 2026-12-07.tsv` | LiveBench 2.0 suite-by-suite scores formatted as a methods table. |
| `Final Project/AI-designed Investment Models/Data Downloads/Delegation tools/LiveBench 2.0 suite by suite under the rule, for information and not in force, output of 2026-12-07.txt` | Informational `rows_equal_to_best.py` output for LiveBench 2.0 suites (not in force). |
| `Final Project/AI-designed Investment Models/Data Downloads/Delegation tools/Methods compared in two studies of text search.tsv` | Methods comparison table from two text-search studies. |
| `Final Project/AI-designed Investment Models/Data Downloads/Delegation tools/Rows equal to the best and the cheapest of them, per kind of work, computed 2026-12-07.tsv` | Computed delegation-rule outputs per kind of work (Artificial Analysis). |
| `Final Project/AI-designed Investment Models/Data Downloads/Delegation tools/Rows equal to the best and the cheapest of them, per kind of work, seven kinds with LiveBench 2.0, computed 2026-12-07.tsv` | Computed delegation-rule outputs across seven kinds of work including LiveBench 2.0. |
| `Final Project/AI-designed Investment Models/Data Downloads/Delegation tools/Text search studies under the rule, output of 2026-12-07.txt` | Saved `rows_equal_to_best.py` output on the text-search studies table. |

### Reference-page fetch records (`Data Downloads/Reference pages/`)

| Path (repository-relative) | Role / Description |
| :- | :- |
| `Final Project/AI-designed Investment Models/Data Downloads/Reference pages/fetch record.tsv` | Master provenance record (URL, HTTP status, bytes, SHA-256, timestamp) of all fetched reference pages. |
| `Final Project/AI-designed Investment Models/Data Downloads/Reference pages/addresses round 1.tsv` | Input address list for reference fetch round 1. |
| `Final Project/AI-designed Investment Models/Data Downloads/Reference pages/addresses round 2.tsv` | Input address list for reference fetch round 2. |
| `Final Project/AI-designed Investment Models/Data Downloads/Reference pages/addresses round 3.tsv` | Input address list for reference fetch round 3. |
| `Final Project/AI-designed Investment Models/Data Downloads/Reference pages/addresses round 4.tsv` | Input address list for reference fetch round 4. |
| `Final Project/AI-designed Investment Models/Data Downloads/Reference pages/addresses round 5 (link check of References.md).tsv` | Input address list for round 5 (`References.md` link verification). |
| `Final Project/AI-designed Investment Models/Data Downloads/Reference pages/addresses round 6.tsv` | Input address list for reference fetch round 6. |
| `Final Project/AI-designed Investment Models/Data Downloads/Reference pages/addresses round 7 (LiveBench).tsv` | Input address list for round 7 (LiveBench 2.0 data/paper fetches). |
