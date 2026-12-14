# File and Folder Catalog — AI-designed Investment Models

Repository-relative index of all reusable, non-temporary files and folders under `Final Project/AI-designed Investment Models/`. Every `.py` description is taken from its module docstring (first line where present; factual summary where a historical check file has no docstring). Updated on 2026-12-14.

*Excluded by design:*
- `Final Project/AI-designed Investment Models/Secrets/` — git-ignored credentials directory (never opened, listed, or indexed).
- Cached raw HTTP bodies and extracted plain-text dumps under `Final Project/AI-designed Investment Models/Data Downloads/Reference pages/Pages as fetched/` and `Pages as text/` (indexed via `fetch record.tsv` and the round address `.tsv` files listed below).
- Git-ignored local raw and processed pipeline data under `Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/raw/` and `processed/` (indexed via tracked `Download index.tsv` and `Dataset index.tsv` listed below).

## Top-level project files and records

| Path (repository-relative) | Role / Description |
| :- | :- |
| `Final Project/AI-designed Investment Models/File_and_Folder_Catalog.md` | This catalog of reusable, non-temporary files and folders in the project. |
| `Final Project/AI-designed Investment Models/Log of analysis and data processing decisions, begun 2026-12-07.md` | Append-only decision and analysis log (maintained exclusively via `Record tools/add_log_entry.py`). |
| `Final Project/AI-designed Investment Models/Running list of AI use, begun 2026-12-07.md` | Student-owned running list of AI use (AI does not edit this file; log entry 52). |
| `Final Project/AI-designed Investment Models/References.md` | APA 7th edition bibliography of verified project references (checked with `Reference tools/check_reference_list.py`). |
| `Final Project/AI-designed Investment Models/Data Sources.md` | APA 7th edition bibliography and complete Stage 0 verified terms-of-use summary across 30 verified primary legal/API documents covering 28 primary-verified sources (17 confirmed open sources including OECD & IMF, 11 primary-verified excluded; validated with `Reference tools/check_reference_list.py`). |
| `Final Project/AI-designed Investment Models/Record of helper agent calls, begun 2026-12-07.tsv` | Append-only TSV record of helper-agent runs, models, timestamps, and outcomes. |

## Data collection plan and numerical checks (`Data collection plan/`)

| Path (repository-relative) | Role / Description |
| :- | :- |
| `Final Project/AI-designed Investment Models/Data collection plan/README.md` | Overview of plan versions, audit documents, and numerical check programs in this folder. |
| `Final Project/AI-designed Investment Models/Data collection plan/Data collection plan, fourth version, proposed 2026-12-10.md` | **APPROVED plan in force (approved 2026-12-11, log entry 149; updated 2026-12-14).** Standalone fourth version of the data collection plan replacing Version 3 in full (Choice C1, log entry 142), incorporating locked Gate 1 parameters (`gate1_parameters_v1.json`), verified audit errata, Stage 3 empirical split/reused-ticker guards, and Section 20 governance & open-decisions index (`D-01`–`D-07`, `D-09`, `D-10`). Original untouched baseline preserved at commit `3d476af`. |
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
| `Final Project/AI-designed Investment Models/Record tools/student_messages.py` | Reads what the student typed in one Claude Code session transcript (`.jsonl`): lists the messages (including returned-plan feedback and question-dialog answers stored in `tool_result` records) with the time each was sent, and checks that passages quoted in a text stand word for word in those messages. |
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

### Pipeline provenance indexes (`Data Downloads/Pipeline data/`)

| Path (repository-relative) | Role / Description |
| :- | :- |
| `Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/Download index.tsv` | Append-only tracked provenance index of all pipeline fetches, replacement rows, and read-once raw deletions (URL query keys redacted). |
| `Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/Dataset index.tsv` | Append-only tracked index of processed pipeline tables, row counts, SHA-256 hashes, fetch dates, and keeping classes. |

## Reusable data pipeline (`Data pipeline/`)

| Path (repository-relative) | Role / Description |
| :- | :- |
| `Final Project/AI-designed Investment Models/Data pipeline/__init__.py` | Reusable data collection and verification pipeline for the AI-designed Investment Models final project. |
| `Final Project/AI-designed Investment Models/Data pipeline/run_data_pipeline.py` | Centralized 16-segment CLI orchestrating Stage 0 through Stage 6 data collection, verification, replay, and catalog checks with retain-by-default and gated overwrite rules. |
| `Final Project/AI-designed Investment Models/Data pipeline/verify_reproducible_claims.py` | Reusable offline replication and corroboration verifier recomputing every Stage 0-3 empirical figure, G1-07 diversity cut, G1-21 stability table, non-material break check, Gate 1 frozen split/draw replay, and Stage 3 Checkpoint 2 aggregate fetch count directly from files on disk (zero network calls; zero individual prices emitted). |
| `Final Project/AI-designed Investment Models/Data pipeline/Replication snapshots/REPLICATION_README.md` | Reviewer guide listing exact offline verification commands, committed aggregate replication snapshots, and boundaries of git-ignored private/bulk caches. |
| `Final Project/AI-designed Investment Models/Data pipeline/Replication snapshots/reproducible_claims_audit_output.json` | Deterministic JSON snapshot of all 5 Stage 0–3 empirical claim audits produced by `verify_reproducible_claims.py` (verifiable byte-for-byte via `--verify-snapshot`; zero individual prices or secrets). |
| `Final Project/AI-designed Investment Models/Data pipeline/Replication snapshots/split_manifest_v1.json` | Public tracked copy of frozen Gate 1 `split_manifest_v1.json` holding all 26 stratum rules, exact train/test/fold counts, master seed `20261211`, and SHA-256 lock hashes. |
| `Final Project/AI-designed Investment Models/Data pipeline/Replication snapshots/opening_ledger.tsv` | Public tracked copy of immutable `opening_ledger.tsv` recording Gate 1 lock creation (`LOCK_CREATED_GATE1`). |
| `Final Project/AI-designed Investment Models/Data pipeline/Replication snapshots/stage0_endpoint_probe_report.tsv` | Public tracked copy of schema-only Stage 0 endpoint probe table (`21/22` OK + `bea_dataset_list` missing key; zero individual prices). |
| `Final Project/AI-designed Investment Models/Data pipeline/Replication snapshots/stage1_survivorship_gauge.tsv` | Public tracked copy of annual `1993`–`2026` SEC filer vs. US listing survivorship gauge. |
| `Final Project/AI-designed Investment Models/Data pipeline/Replication snapshots/stage1_frame_census_report.json` | Public tracked copy of aggregate Stage 1 frame census, skew, balance SMD table, and collapsed strata scenarios (zero individual company tickers or prices). |
| `Final Project/AI-designed Investment Models/Data pipeline/Replication snapshots/stage2_measure_census.tsv` | Public tracked copy of the `37`-dataset Stage 2 macro & TWSE measure census with spans, 9-field unit checks, and closeness ranks. |
| `Final Project/AI-designed Investment Models/Data pipeline/Replication snapshots/run_records_digest.json` | Consolidated public digest of Stage 0–3 run records from git-ignored `processed/run_records/` plus verified 0-diff Gate 1 lock replay hashes and candid note on the initial `lock-splits` run-record bug. |
| `Final Project/AI-designed Investment Models/Data pipeline/Source registry.tsv` | Machine-readable Stage 0 source registry holding terms status, SHA-256 hashes, keeping class, rate limits, allowances, `read_once` tag, and verified clause records for all 31 candidate US, non-US advanced-economy, entity-resolution, and macroeconomic sources (17 verified and student-confirmed open sources including OECD & IMF, 12 excluded by terms, 1 fallback, 1 anti-bot PoW blocked). |
| `Final Project/AI-designed Investment Models/Data pipeline/Verified_API_Endpoints_and_Docs.md` | Crash-safe tracked handbook of verified latest API versions, live documentation URLs, document dates, base endpoints, rate limits, live Alpha Vantage Premium pricing, TWSE historical `FMSRFK`/`TWT49U` endpoints, Closeness prioritization, and provider instructions for all 17 confirmed open data sources. |
| `Final Project/AI-designed Investment Models/Data pipeline/stage0_confirmed_decisions.json` | Tracked Stage 0 Group A configuration recording the student's confirmed `PRE-1`–`PRE-5` decisions (log entries 153, 154, 156, 159) for `run_data_pipeline.py --config`. |
| `Final Project/AI-designed Investment Models/Data pipeline/gate1_decisions_draft.json` | *(Expected one-time-use draft, superseded by frozen `gate1_parameters_v1.json`; retained for pre-Stage-3 Git history commit and scheduled for deletion after Stage 3 completes per log entry 164.)* Editable Gate 1 Group B draft capturing Entry 161 choices prior to empirical `G1-21` resolution. |
| `Final Project/AI-designed Investment Models/Data pipeline/gate1_parameters_v1.json` | **UNCONDITIONALLY FROZEN Gate 1 parameter lock (v1, authorized by Entries 153–163).** Machine-readable immutable configuration locking all 25 Gate 1 choices (`G1-01`–`G1-25`) including `G1-07` (`26` strata at `min_pop=150`), free-only nested-prefix `G1-08`, `G1-19` formulas/diagnostics, and empirically verified `G1-21` 3-tier deflation + non-material break guards. |
| `Final Project/AI-designed Investment Models/Data pipeline/G1_19_and_G1_21_Methodology_and_Assumption_Audit.md` | Crash-safe tracked methodology reference and Gate 1 assumption self-assessment recording all exact `G1-19` formulas, real-data `G1-21` stability tables across 20 currencies & 5 US deflators, observed structural breaks (Fed H.6 M1, BIS credit, SEC ASC 842/606, TWSE 2015 price limits), and scheduled milestone self-assessment checkpoints. |
| `Final Project/AI-designed Investment Models/Data pipeline/Stage2_Research_Register.md` | Stage 2 primary-source Research Register mapping all candidate measure families to 17 Crossref-verified peer-reviewed journal references published on or before `2018-12` (supporting `G1-18` Option 2; validated with `Reference tools/check_reference_list.py`). |
| `Final Project/AI-designed Investment Models/Data pipeline/Gate1_Census_and_Diagnostics_Report.md` | Crash-safe tracked Gate 1 report summarizing all Stage 0–2 measurements, live TWSE historical `FMSRFK`/`TWT49U` probes, 72-hour free-vs-paid (`Alpha Vantage Premium` / `Tiingo Power`) proof, `G1-07` diversity comparisons (`>= 9/12 @ 80%` -> `3,299` issuers, `26` strata), and exact `G1-19`/`G1-21` mathematical explanations. |
| `Final Project/AI-designed Investment Models/Data pipeline/core/__init__.py` | Core pure-function validation, provenance, lock, unit, stream, retention, and catalog modules for the data pipeline. |
| `Final Project/AI-designed Investment Models/Data pipeline/core/endpoints.py` | Pure Stage 0 PRE-1 endpoint probe specifications and schema-only response summarizers (status, field names, row counts, and date spans only; never emits individual prices). |
| `Final Project/AI-designed Investment Models/Data pipeline/core/paths.py` | Runtime repository-root discovery (via git, else nearest parent holding .git) and canonical project path resolution without hardcoded home paths. |
| `Final Project/AI-designed Investment Models/Data pipeline/core/registry.py` | Pure validation and bounded TSV loader for Source registry.tsv enforcing terms-verified fetches and keeping-class rules. |
| `Final Project/AI-designed Investment Models/Data pipeline/core/indexes.py` | Bounded readers and append-only writers for Download index.tsv (with mandatory URL key redaction) and Dataset index.tsv. |
| `Final Project/AI-designed Investment Models/Data pipeline/core/fetch_guard.py` | Bounded chunked and paced HTTP fetch helper reusing Data Downloads/Download tools/fetch_pages.py pacing and redirect primitives, with runtime-only Secrets/ loading and SEC-host-only User-Agent guard. |
| `Final Project/AI-designed Investment Models/Data pipeline/core/locks.py` | Gated data loader, calendar-window validator, unconditional lock/parameter freeze guard, opening ledger, and entity_master invariance checker. |
| `Final Project/AI-designed Investment Models/Data pipeline/core/units.py` | Pure functions for the 9-field unit record, canonical long-table schema, exact Decimal ROUND_HALF_UP counts, ADR conversion, post-cutoff split-invariant market cap, FX/deflator chains, and individual-price stdout redaction. |
| `Final Project/AI-designed Investment Models/Data pipeline/core/retention.py` | Retain-by-default, single-file and batch-coverage --overwrite confirmation (PRE-2), and strict --delete-raw-after-processing guards. |
| `Final Project/AI-designed Investment Models/Data pipeline/core/streams.py` | Deterministic named independent seeded random stream generator and canonical sorting helpers. |
| `Final Project/AI-designed Investment Models/Data pipeline/core/run_record.py` | Deterministic run-record JSON writer (excluding clock times from compared content) and replay-run comparator. |
| `Final Project/AI-designed Investment Models/Data pipeline/core/stratification.py` | Pure implementation of Version 4 Section 5.2 deterministic 7-dimension stratum collapsing algorithm, survivorship gauge, balance/skew diagnostics, and uncertainty summaries. |
| `Final Project/AI-designed Investment Models/Data pipeline/core/catalog.py` | Pure directory walker and exact-bijection verifier for File_and_Folder_Catalog.md excluding Secrets/ and git-ignored data caches. |
| `Final Project/AI-designed Investment Models/Data pipeline/core/deflation_stability.py` | Pure-function G1-21 tiered deflation engine and empirical stability / non-material break audit over downloaded Stage 2 macro datasets. |
| `Final Project/AI-designed Investment Models/Data pipeline/core/scoring.py` | Pure-function G1-19 scoring, invertible (m, w) target decomposition, IPW per-company mean log10 likelihood Score, realized partial-batch IPW weights, exact integer/Fraction BH/BY FDR, cheapest-within-50%-bound winner selection, and log-return percentage-point MAE/RMSE diagnostics. |
| `Final Project/AI-designed Investment Models/Data pipeline/stages/__init__.py` | Stage modules dispatched by run_data_pipeline.py for Stages 0 through 6 and pipeline utilities. |
| `Final Project/AI-designed Investment Models/Data pipeline/stages/stage0.py` | Stage 0 execution and verification segments: init-workspace, fetch-terms-and-check-registry, test-endpoints, verify-pipeline, replay-run, and build-catalog. |
| `Final Project/AI-designed Investment Models/Data pipeline/stages/stage1.py` | Stage 1 (`census-frame`) execution: builds the unsplit multi-jurisdiction entity catalog, SEC bulk filing/XBRL anchor-item census, survivorship gauge, balance table, and 7-dimension collapsed strata proposals (zero prices fetched, zero split labels assigned). |
| `Final Project/AI-designed Investment Models/Data pipeline/stages/stage2.py` | Stage 2 (`census-measures`) execution: catalogs verified primary and permitted secondary macroeconomic and company-fundamental measure families, validates 9-field unit records, computes 971-month coverage curves, cross-checks BLS vs DBnomics agreement, inspects Taiwan fundamental endpoints, and builds the primary-source Research Register (zero equity prices analysed, zero split labels touched). |
| `Final Project/AI-designed Investment Models/Data pipeline/stages/stage3_lock_and_fetch.py` | Stage 3 Gate-1 locking (`lock-splits`), training-side stratified sampling (`draw-samples`), and resumable free-source Batch-1 collection (`fetch-batch-1`). |
| `Final Project/AI-designed Investment Models/Data pipeline/stages/stage3_align.py` | Stage 3 (`align-entries`) execution: split-only monthly price alignment, intra-month split and partial-month detection, historical cutoff-safe SEC filer status, ASC 842/606 fundamentals, G1-21 macro alignment, and Tier 1 / Tier 2 canonical `aligned_base/` tables (strictly train_company only, zero canonical imputation, zero individual prices printed). |
| `Final Project/AI-designed Investment Models/Data pipeline/stages/stage3_evaluate.py` | Stage 3 / Stage 5 (`evaluate-value`) execution: gated open-training value testing using Gaussian(m) + Hurdle-LogNormal(w) joint log10 likelihood Score, dual Company-Split & Time-Block CV, two-step placebo floors (BH primary + BY diagnostic), built-in controls, realized partial-batch IPW pooling, adaptive Grid-Bayes unsampled ranges, and Section 7.5 cheapest-within-50%-bound set selection (zero locked test access, zero individual prices printed). |
| `Final Project/AI-designed Investment Models/Data pipeline/stages/gated_stages.py` | Gate-enforced stage stubs for Stages 1 through 6 refusing execution until prerequisite gates, verified terms, and locked manifests exist. |
| `Final Project/AI-designed Investment Models/Data pipeline/tests/__init__.py` | Unit test package using SIMULATED and MADE-UP fixtures for Data pipeline/. |
| `Final Project/AI-designed Investment Models/Data pipeline/tests/test_data_pipeline.py` | Comprehensive stdlib unit tests on SIMULATED and MADE-UP fixtures verifying Stage 0 Data pipeline/ modules and every planted fault in Version 4 Section 18. |
