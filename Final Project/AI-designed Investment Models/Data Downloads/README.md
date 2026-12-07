# Data Downloads: what this folder holds, and the one list of tools

*Written by the AI (Claude Fable 5.2) on 2026-12-07. On that day the student allowed the AI to put files that will be used repeatedly into this folder and its sub-folders (entry 7 of the log `Log of analysis and data processing decisions, begun 2026-12-07.md`, one folder up). The student has not reviewed this file.*

## Whose files

| Path | Whose | What |
| :- | :- | :- |
| `Business Fundamentals and Macroeconomic Data Sources.md` | the student's | the student's own notes; the AI did not write or change the file |
| `Download tools/` | written by the AI | programs that fetch web pages, turn them into text, and search the text |
| `Reference tools/` | written by the AI | programs for reference lists in APA form |
| `Delegation tools/` | written by the AI | programs and tables that carry out the student's rule on who does a task: the main conversation, a helper agent, or a program (section "The delegation tools" below) |
| `Reference pages/` | made by the AI's programs | the lists of addresses and the record of every request; and, on this computer only, copies of the web pages and papers read for `References.md`, for the delegation guide and for the hooks (the copies are not in git, see the last section) |
| `README.md` | written by the AI | this file |

Outside this folder, written by the AI unless said otherwise:

- In the project folder: `Record tools/`; `References.md` (the student made the file, the AI filled it at the student's order, entry 6); `Record of helper agent calls, begun 2026-12-07.tsv` (written by a hook, never by hand).
- At the root of the repository, in `.claude/`: `rules/Delegation of work.md` (the rule), `agents/` (six helper files), `hooks/delegation_hooks.py` with its test program, and `settings.json` (four hook entries). All were set up at the student's order (entry 15).

## The tools

Every program is run with the Python of the student's environment and two switches: `-I` keeps Python from loading code from the working folder, `-B` writes no cache files.

```
PY="$HOME/Downloads/python_venv/.venv-3.14/bin/python"
"$PY" -I -B "<program>" <arguments>
```

The first lines of each program describe its steps, its limits on memory and its exit codes in full. "Planted faults" in the tables means: the AI changed one line of a copy of the program at a time and ran the tests; a fault is caught when the tests then fail. The counts are those of 2026-12-07.

| Program | What it does | Call | Test program |
| :- | :- | :- | :- |
| `../Record tools/add_log_entry.py` | Appends one entry to the log. It reads the clock itself, numbers the entry, and never changes a line that is already there. | `add_log_entry.py --log "<log>" --who AI\|Student --kind <kind> --what-file "<text file>" [--big-decision <one of the five>] [--message-sent-at "<time from the transcript>"] [--rests-on "6, 7"] [--dry-run]` | `test_add_log_entry.py`, 39 tests |
| `../Record tools/student_messages.py` | `list` prints the student's messages of a session transcript with the time each was sent. `check-quotes` says for every passage between the curly marks “ and ” of a text file whether it stands word for word in the student's messages. | `student_messages.py list <transcript.jsonl> [--last N] [--first N] [--cut CHARS] [--contains TEXT] [--with-local-commands]` and `student_messages.py check-quotes --transcript <transcript.jsonl> [--other-source <file>] <text file> ...` | `test_student_messages.py`, 19 tests; 26 of 26 planted faults caught |
| `Download tools/fetch_pages.py` | Fetches each address of a list once: one GET request with a plain client name, no cookies and no personal data; at least 1.5 seconds between requests to the same host (3.5 for the arXiv interface); at most 8 redirects; a body is cut at 40,000,000 bytes. It never overwrites an earlier download and writes one line per request into a record (status, final address, size, SHA-256, time, error). A refusal (403, 401) is recorded as such and is never worked around. | `fetch_pages.py --list "<list.tsv>" --output-folder "<folder>" --record "<record.tsv>" [--only-keys key1,key2]`; the list has the columns key, address, what | `test_page_tools.py`, 15 tests (for this program and the next) |
| `Download tools/pages_to_text.py` | Turns each fetched body into a text file (web page, PDF, JSON or plain text) and writes the page's own details (title, first heading, canonical address, meta fields, JSON-LD) beside it. It never overwrites. | `pages_to_text.py --fetched-folder "<folder>" --text-folder "<folder>" [--only-keys key1,key2]` | `test_page_tools.py` |
| `Download tools/aa_embedded_data.py` | Reads the data that a page of Artificial Analysis carries inside its code: `arrays` lists the arrays of records, `dump` prints chosen fields of one array. | `aa_embedded_data.py arrays <body file>` and `aa_embedded_data.py dump <body file> --array <name> [--occurrence N] [--where key=text] [--fields a,b.c,d]` | none |
| `Download tools/find_passages.py` | Finds where something stands in text files. `exact` prints every place of a phrase with the heading above it. `ranked` splits the files into passages and prints the passages that rank highest for a free wording by BM25 (k1 = 1.2, b = 0.75). It writes no file. | `find_passages.py exact "<phrase>" <file or folder> ... [--ignore-case] [--around CHARS] [--most N] [--suffixes .txt,.md]` and `find_passages.py ranked "<words>" <file or folder> ... [--top K] [--passage-chars CHARS] [--show CHARS] [--k1 X] [--b X] [--suffixes .txt,.md]` | `test_find_passages.py`, 13 tests; 28 of 28 planted faults caught |
| `Reference tools/apa_authors.py` | Writes the author element of an APA reference from a registry record (DataCite), a citation file of a code repository, or the arXiv interface. For arXiv it splits a name at its last space and prints a warning, because that is wrong for family names of several words. | `apa_authors.py datacite\|cff\|arxiv <body file> [--entry N]` | `test_apa_authors.py`, 6 tests |
| `Reference tools/check_reference_list.py` | Checks a Markdown file whose sources are cited by author and date: form of every entry, the final address, the form of retrieval dates and of identifiers, alphabetical order, equal author and date, that every citation leads to exactly one entry and links to that entry's address, that every entry is cited, and citations without a link. It prints one line per finding and a count per criterion. It does not check italics, capital letters, or whether a source says what the text claims. | `check_reference_list.py <file.md> [--list-heading "Reference list"] [--print-addresses]` | `test_check_reference_list.py`, 18 tests; 34 of 34 planted faults caught |

The test programs are run the same way (`"$PY" -I -B "<test program>"`); they write only into temporary folders. The programs of the delegation rule and their tests are in the next section. On 2026-12-07 all ten test programs of the two sections passed.

Three more programs of the AI's side task stand outside the project, in the folder `2026-12-07 10-55 Delegation of work to agents and scripts/` at the root of the repository. That folder is the AI's report to the student, with the delegation guide; it is not in git, and its `README.md` lists its files. The programs: `Benchmark tables/rows_close_to_the_best.py`, the AI's first way of comparing rows, which the rule does not use; `numbers_on_the_50_percent_level.py`, a calculation for the AI's objection to the level 0.50; and `cost_per_task_against_token_counts.py`, a second calculation of the costs per task. None of the three has a test program.

## The delegation tools

The student's rule of 2026-12-07 (log entries 15, 16, 18 and 20) is written in `.claude/rules/Delegation of work.md` at the root of the repository. In short: first the methods are filtered by accuracy (a score is equal to the best when a 50% bound cannot separate the two), then the cheapest of the equal ones is chosen, by the cost of the tokens that a task consumes. The programs below do the rote parts of that rule. The parameters that the student's words leave open are the AI's choices; the student has not ruled on them, and each can be changed by an argument or in a file (section 6 of the rule file lists them).

### Programs

| Program | What it does | Call | Test program |
| :- | :- | :- | :- |
| `Delegation tools/claude_models_from_aa_pages.py` | Reads the data that the four model pages of Artificial Analysis carry (Claude Fable 5.2, Opus 5.5, Sonnet 5.5, Haiku 5.5) and writes one row per model and effort level: the scores of nine evaluations, the prices and the costs per task. It refuses to write when the output file exists. | `claude_models_from_aa_pages.py --tool-folder "<Download tools>" --output "<new table.tsv>" <body of a model page> ...` | none; it checks one sum itself (the nine cost parts against the reported total) |
| `Delegation tools/briefcase_elo_intervals.py` | Copies, from the saved AA-Briefcase page, the Elo rating and its 95% interval for every row of the table of models. It computes nothing and refuses to write when the output file exists. | `briefcase_elo_intervals.py --tool-folder "<Download tools>" --table "<table of models.tsv>" --output "<new table.tsv>" <body of the AA-Briefcase page>` | `test_briefcase_elo_intervals.py`, 9 tests; 27 of 28 planted faults caught |
| `Delegation tools/rows_equal_to_best.py` | The choice by the student's rule, in two steps that are kept apart. Step 1 reads scores only and keeps the rows whose score is equal to the best score. Step 2 compares the cost among the rows that step 1 kept, and among those only. `kinds` does this per kind of work of the kinds file and can write the result as a table; `evaluations` for evaluations that are named; `methods` for a table of methods of any kind whose scores come from a source (for example the studies of text search); `band` for one share that is typed in; `names` prints the evaluations it knows. `--output` refuses a file that exists. | `rows_equal_to_best.py kinds --table "<table of models.tsv>" --elo-intervals "<table of Elo intervals.tsv>" --kinds "<kinds of work.tsv>" [--level 0.5] [--spread tasks\|attempts] [--around best\|difference] [--main-model "Claude Fable 5.2" --main-effort max] [--output "<new table.tsv>"]`; `rows_equal_to_best.py evaluations "<name> [+ <name>]" --table ...`; `rows_equal_to_best.py methods "<table of methods.tsv>"`; `rows_equal_to_best.py band --best 0.588 --tasks 51 [--other 0.510]`; `rows_equal_to_best.py names` | `test_rows_equal_to_best.py`, 44 tests; 71 of 72 planted faults caught |
| `Delegation tools/check_helper_files.py` | Compares the six helper files in `.claude/agents/` with the rows that `rows_equal_to_best.py` chooses for the kinds of work, so that no helper file keeps a model or an effort that the rule no longer chooses. It reads the helper files with the function of the hooks program, so both read a file in the same way. Exit code 0: all agree; 1: a helper differs or has no file; 2: stopped. | `check_helper_files.py --table "<table of models.tsv>" --elo-intervals "<table of Elo intervals.tsv>" --kinds "<kinds of work.tsv>" --agents-folder "<.claude/agents>" --hooks-program "<.claude/hooks/delegation_hooks.py>" [--level 0.5] [--spread tasks\|attempts] [--around best\|difference]` | `test_check_helper_files.py`, 11 tests; 44 of 44 planted faults caught |
| `.claude/hooks/delegation_hooks.py` (at the root of the repository) | The hooks. Claude Code starts it by itself; it is not called by hand. Before a helper call it refuses a call that names no model or no effort, or whose model family or effort differs from the helper's file. After a helper call and at each stop of a helper it appends one line to the record of helper calls. It refuses the tools Edit, Write and NotebookEdit on that record. A fault of the program blocks nothing. | started by the four entries of `.claude/settings.json`: `check-helper-call`, `record-helper-call`, `record-helper-stop`, `refuse-direct-edit` | `.claude/hooks/test_delegation_hooks.py`, 24 tests; 80 of 81 planted faults caught |

The three faults that the tests do not catch change nothing that can be observed. In `rows_equal_to_best.py` and in `briefcase_elo_intervals.py` it is the file mode that refuses an existing output file, which stands behind an earlier check that already refuses. In the hooks program it is a check that the folder of helper files exists, and a missing folder holds no files either way.

The hooks program is started with the computer's own `python3` (version 3.10.12 on 2026-12-07) and uses the standard library alone. The tests of the hooks program and of `check_helper_files.py` passed with that Python and with the Python of the student's environment (3.14.10); the tests of `rows_equal_to_best.py` and of `briefcase_elo_intervals.py` passed with both too (entry 21 of the log).

### Tables and saved outputs in `Delegation tools/`

| File | What it is | Made by |
| :- | :- | :- |
| `Claude models on the Artificial Analysis pages fetched 2026-12-07.tsv` | 20 rows (4 Claude models at 5 effort levels) and 41 columns: the scores of nine evaluations, prices, costs per task in US dollars, and an earlier bound of the AI that the rule does not use. The scores, the prices and the cost per task of the whole index are Artificial Analysis' as its pages showed them on 2026-12-07. Two groups of columns are computed by the program. The cost per task of a single evaluation is the page's weighted cost per task of that evaluation divided by the evaluation's weight in the index; that reading of the field is the program's, and a second calculation from token counts and list prices supports it for the four rows at max (the other 16 rows have no token counts on the pages; see point 7 of section 0.5 of the delegation guide). The bound columns are the AI's calculation. | `claude_models_from_aa_pages.py` |
| `AA-Briefcase Elo intervals of the Claude models, page fetched 2026-12-07.tsv` | The Elo rating and its 95% interval for the same 20 rows, in Elo points. | `briefcase_elo_intervals.py` |
| `Kinds of work and their evaluations.tsv` | Six kinds of work; for each the evaluation that judges it, the helper that does it, and the AI's reason for that evaluation. Which evaluation is most appropriate for a kind of work is the AI's choice. | the AI, by hand |
| `Rows equal to the best and the cheapest of them, per kind of work, computed 2026-12-07.tsv` | The result for the six kinds of work at the level 0.50: the best row, the limit, the rows equal to the best with their costs, the cheapest of them, the rows at the edge, the main conversation's row, and the cheapest row under the other settings of the spread and of the range. | `rows_equal_to_best.py kinds --output` |
| `Methods compared in two studies of text search.tsv` | 20 lines in 4 comparisons: the scores and costs of the systems that two papers on text search compared, copied by the AI from the saved texts of the papers. | the AI, by hand |
| `Text search studies under the rule, output of 2026-12-07.txt` | What `rows_equal_to_best.py methods` printed for that table. | `rows_equal_to_best.py methods`, output kept as a file |

On 2026-12-07 the AI ran the commands that write the four files made by a program again, with output names in its scratch folder: each result was identical, byte for byte, to the file here.

### When the choice is computed again, and how

The choice is computed again when the pages of Artificial Analysis are fetched anew, when the kinds file changes, when the student changes a parameter (the level, the spread, the evaluation of a kind of work), and when the student changes the model or effort of the main conversation. From the root of the repository:

```
PY="$HOME/Downloads/python_venv/.venv-3.14/bin/python"
DD="Final Project/AI-designed Investment Models/Data Downloads"
D="$DD/Delegation tools"
F="$DD/Reference pages/Pages as fetched"
```

1. Only when the pages are to be fetched anew: write a new list of addresses with new keys (the fetch program never overwrites a key that exists) and run `fetch_pages.py` and `pages_to_text.py` as the section on the reference pages describes. The keys of 2026-12-07 are `aa-model-claude-fable-5-2`, `aa-model-claude-opus-5-5`, `aa-model-claude-sonnet-5-5`, `aa-model-claude-haiku-5-5` and `aa-briefcase`.
2. The table of models, under a new name: `"$PY" -I -B "$D/claude_models_from_aa_pages.py" --tool-folder "$DD/Download tools" --output "$D/<new table of models.tsv>" "$F/<key of a model page>/body" ...` (the four model pages).
3. The Elo intervals, under a new name: `"$PY" -I -B "$D/briefcase_elo_intervals.py" --tool-folder "$DD/Download tools" --table "$D/<table of models.tsv>" --output "$D/<new table of Elo intervals.tsv>" "$F/<key of the AA-Briefcase page>/body"`
4. The choice, under a new name: `"$PY" -I -B "$D/rows_equal_to_best.py" kinds --table "$D/<table of models.tsv>" --elo-intervals "$D/<table of Elo intervals.tsv>" --kinds "$D/Kinds of work and their evaluations.tsv" --main-model "<model of the main conversation>" --main-effort <its effort> --output "$D/<new result table.tsv>"`
5. The comparison with the helper files: `"$PY" -I -B "$D/check_helper_files.py" --table "$D/<table of models.tsv>" --elo-intervals "$D/<table of Elo intervals.tsv>" --kinds "$D/Kinds of work and their evaluations.tsv" --agents-folder .claude/agents --hooks-program .claude/hooks/delegation_hooks.py`. On 2026-12-07 it printed `helpers_compared 6 agreeing 6`.
6. Where a helper differs: its file in `.claude/agents/` is changed (the lines `model:` and `effort:`, and the description, which states both), and the table of section 2 of the rule file with it. Both changes go into the log. A session that was running when a helper file was added does not know that file (seen on 2026-12-07); whether a change to an existing helper file reaches a running session was not tried. A new session reads the files as they stand, so work with the helpers after such a change is done in a new session.

A model that is not in the table (a new model, or a model of another maker) needs its page fetched and its rows in the table of models first. `claude_models_from_aa_pages.py` reads the Claude models only.

### The record of helper calls

`Record of helper agent calls, begun 2026-12-07.tsv` in the project folder gets a line `called` after every helper call and a line `stopped` at every stop of a helper: the time, the session, the helper's run identifier, the helper's type, the model and effort named in the call, the model the helper started on, whether that is the model of the helper's file, the effort level of the caller, the effort level at the helper's end, the status, the short description of the call, and the names of the fields of the call. It never holds the task text or the helper's report. The two lines of one call share the value of `helper_run_id`. A helper can stop more than once, and for a call that waits for the helper the line `stopped` stands before the line `called`. A call that was refused or that failed leaves no line. Only the hook writes this file. The note on a helper's work copies model and effort from the columns `model_the_helper_started_on` and `effort_level_at_the_helpers_end`.

## Reference pages: how the copies were made

1. The addresses stand in six lists, `Reference pages/addresses round 1.tsv` to `addresses round 6.tsv` (34, 16, 19, 3, 28 and 2 addresses; columns key, address, what). The fifth is named `addresses round 5 (link check of References.md).tsv`. The sixth holds two pages of the Claude Code documentation (the hooks reference and the tools reference), read to write the hooks.
2. `fetch_pages.py` fetched each address once on 2026-12-07 and wrote the body to `Reference pages/Pages as fetched/<key>/body` and one line to `Reference pages/fetch record.tsv`. The record has 102 lines: 100 requests were answered with status 200, 1 with 401 (the description page of the HLE-Diamond data set, which asks for a sign-in) and 1 with 404 (a citation file that the Stirrup repository does not have).
3. `pages_to_text.py` wrote `Reference pages/Pages as text/<key>.txt` and `<key>.page-details.json` for each body.

Two of the 100 answers with status 200 are not the pages asked for: the APA Style site answered the program with a short bot-check notice (keys `apa-citations` and `apa-reference-examples`, 84 bytes of text each). The AI did not try to get past that check. It read the APA pages in the built-in browser of the application instead, which showed them without a check; those pages are not saved as files.

To add a page: write a new list with its key and address, run the two programs with the same folders and the same record. Neither program overwrites, so a key that exists is skipped.

To find something in the copies:

```
"$PY" -I -B "Download tools/find_passages.py" exact "<phrase>" "Reference pages/Pages as text"
"$PY" -I -B "Download tools/find_passages.py" ranked "<words of a question>" "Reference pages/Pages as text" --top 5
```

## What is in git and what is not

The student decided on 2026-12-07 (entries 15 and 16 of the log): the copies of pages are kept only so that a page need not be fetched or viewed again, not to reproduce the sources, and they are not committed or pushed.

- **Not in git:** `Reference pages/Pages as fetched/` and `Reference pages/Pages as text/` (250 files, 34,440,428 bytes on 2026-12-07). Two lines of the ignore file at the root of the repository name the two folders; the AI added those two lines to carry out the student's decision. Any folder named `Secrets` is ignored too, at the student's order.
- **In git:** the six lists of addresses and the fetch record, so that anyone can fetch the pages again. A page that changed since will differ from the copy read on 2026-12-07; the SHA-256 values of the record show whether it does.
- The copies belong to their publishers and authors (Artificial Analysis, Anthropic, the authors of the arXiv papers, Cognition, the Center for AI Safety and Scale AI, Hugging Face, the GitHub projects, Zenodo, DataCite, PyPI). The AI has not read the publishers' terms and cannot say that publishing the copies would be allowed.

The student's general rules of the same day: downloaded sources do not have to be committed; files in their finalized form that are not expected to change much may be committed at the AI's discretion; nothing is pushed without the student's word.
