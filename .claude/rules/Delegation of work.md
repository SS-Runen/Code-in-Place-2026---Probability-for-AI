# Delegation of work: who does a task (the main conversation, a helper agent, or a program)

Written by the AI (Claude Fable 5.2) on 2026-12-07 at the student's order. Section 1 is the student's rule, in the student's meaning (entries 6, 15, 16, 18 and 20 of `Final Project/AI-designed Investment Models/Log of analysis and data processing decisions, begun 2026-12-07.md`). Sections 2 to 7 are how the AI carries it out; where the student's words leave something open, the text says "AI's choice", and the student has not ruled on those. "Helper" means a helper agent (Claude Code calls it a subagent), started with the Agent tool. Claude Code loads this file into every conversation in this repository and into every helper. Row 7 of the table of section 2, with the points on it in sections 2, 5 and 6, was added on 2026-12-07 at the student's order to integrate the benchmark LiveBench 2.0 (entry 35 of the same log).

## 1. The student's rule

1. Accuracy and correctness come first. A method that is not an agent (a program, a text search) is preferred when it is equal to or better than an agent. An agent is used only where the creativity, decision-making, code-writing or reasoning of AI is necessary; rote work and work that parameters describe go to programs.
2. The best score is the highest score on the evaluation that is most appropriate for the task. Where several evaluations are equally applicable, their scores are normalized so that they can be combined.
3. Scores are taken as normally distributed unless a source says otherwise. Scores that a 50% bound cannot separate are equal: a score is equal to the best when it lies inside the range around the best score that holds 50% of the probability.
4. The order is fixed. First the accuracy filter: keep the methods whose score is equal to the best. Then the cost filter, among those only: choose the cheapest. A method outside the range is never chosen, however cheap it is.
5. Cheapest means the lowest cost of the tokens that the task consumes. It does not mean the fewest tokens, and it does not mean the lowest price per token.
6. Every call to a helper names the model and the effort, where the tool allows it.
7. A helper's report is not the result. It is checked against files or sources, and the note on the work says which model and effort produced it.
8. The model and effort of the main conversation are the student's setting in the application. The AI leaves them as they are.

## 2. Who does a task

Ask in this order; the first point that fits decides.

1. The task is rote, or parameters describe it fully (fetching, converting, counting, comparing, checking a form, repeating a step over many files): a program does it. The programs on disk are listed in `Final Project/AI-designed Investment Models/Data Downloads/README.md`; a missing one is written and tested first.
2. The task is finding passages in files on disk: `Data Downloads/Download tools/find_passages.py` finds them (`exact`, then `ranked` by BM25); the conversation that needs them reads what was found and searches again. No helper is started only to search.
3. The task is a fact that a source states: the source is fetched with the fetch tools and read. It is not answered from memory.
4. Otherwise the task needs a model, and its kind of work decides which:

| Kind of work | Judged by the evaluation | Chosen row (model and effort of the helper) | Helper | Is the main conversation's row, Fable 5.2 max, equal to the best? |
| :- | :- | :- | :- | :- |
| 1. Reasoning: a derivation in mathematics, probability or statistics | CritPt v2 (hard subset) and HLE-Diamond, combined | Fable 5.2 max | `blind-checker` | yes; it is the only equal row |
| 2. Writing or changing programs, with tests | FrontierCode-AA 2.0 | Fable 5.2 high | `program-writer` | yes, at a higher cost per task |
| 3. Data analysis or a research workflow in a terminal | Terminal-Bench-Science 0.1 | Fable 5.2 high | `data-analyst` | yes, at a higher cost per task |
| 4. Operating the computer through a terminal | Terminal-Bench 4.1 | Sonnet 5.5 max | `terminal-operator` | yes, at a higher cost per task |
| 5. Many source files to one written deliverable | AA-Briefcase v1.1 (Elo) | Sonnet 5.5 max | `many-files-reader` | no |
| 6. Answers from one long document against stated criteria | GDP.pdf (all-pass) | Opus 5.5 high | `long-document-reader` | no |
| 7. Long end-to-end work with tools that fits none of the six kinds above or mixes several of them | LiveBench 2.0, overall score (release 20261106) | not decided: an equal row has no published cost | none | yes; its cost is not published |

Rows 1 to 6 were computed on 2026-12-07 from the pages of Artificial Analysis fetched that day: 20 rows (four Claude models at five effort levels each), level 0.50, the spread of a share taken by tasks, the range taken around the best score. Row 7 was computed on the same day, with the same level and the same range, from the files of LiveBench 2.0 (release 20261106) fetched that day; LiveBench lists 5 of the 20 rows. The scores, the ranges, the equal rows and the costs per task of all seven rows stand in `Data Downloads/Delegation tools/Rows equal to the best and the cheapest of them, per kind of work, seven kinds with LiveBench 2.0, computed 2026-12-07.tsv`.

- Kind 1: the main conversation's row is the chosen row, so the main conversation does the reasoning itself. A second derivation that must not see the first goes to `blind-checker`.
- Kinds 2 to 4: the helper's row is equal to the best and costs less per task than the main conversation's row, so a task of its own goes to the helper: one that a brief can state completely. The main conversation keeps a step of a few tool calls, and a task that needs what only this conversation holds and a brief cannot carry (AI's choice). The reason: the costs that the sources measure hold no cost of writing the brief, of the helper's start and of checking the report. In the calls measured on 2026-12-07 a helper of this repository read about 20,000 tokens before any work, and a `general-purpose` helper about 50,000.
- Kinds 5 and 6: the main conversation's row is not equal to the best, so cost is not asked and the task goes to the helper. What counts is the kind of work of the evaluation: one deliverable made from many files; answers from one long document against criteria. Reading passages that a search found is point 2.
- Kind 7 (LiveBench 2.0, taken as one benchmark by its overall score; that is the student's opinion, and the AI's advice agrees): three rows are equal to the best, on LiveBench's scale from 0 to 100: Fable 5.2 xhigh (84.88, the best), Fable 5.2 max (84.2) and Opus 5.5 max (83.44). The main conversation's row is one of them, so the main conversation does such a task and says so. Step 2, the cost, is not decided: LiveBench publishes no cost for its run of Fable 5.2 at max. Of the two equal rows that have a cost, Opus 5.5 max is the cheaper (5.61 against 8.36 US dollars per task). Asked whether a helper on Opus 5.5 max is set up for this kind, the student answered "No helper yet" on 2026-12-07 (entries 41 and 43 of the log named at the head of this file). So the kind has no helper, and one is set up only at a new word of the student. LiveBench judges none of the kinds 1 to 6: it ran each model at one effort setting, so 15 of the 20 rows have no score on it, among them the chosen rows of kinds 2, 3 and 6. What each of its seven suites alone would give is kept for information and is not in force (`Data Downloads/README.md` names the file).
- A task that fits none of the seven kinds: the main conversation does it and says so. A new kind needs an evaluation; which evaluation is most appropriate is put to the student.
- A helper type without a file in `.claude/agents/` (for example `web-fetch` or `general-purpose`) is used only when none of the six helpers fits, and its call names the model and effort of the chosen row of the task's kind of work. Kind 7 has no chosen row; the main conversation does such a task itself.
- A fork runs on the main conversation's model and effort, and the tool ignores both names there, so this rule does not choose it. The AI starts a fork only when the student asks for one.

## 3. Calling a helper and checking its report

1. The call names `subagent_type`, `model` (the family word: fable, opus, sonnet or haiku) and `effort` (low, medium, high, xhigh or max): those of the helper's file, which its description states.
2. The brief is complete on its own. A helper sees the rule files and its own instructions; it sees nothing of the conversation and nothing of the AI's memory notes. The brief states the goal, the files, what done looks like, what is already ruled out, and what must not be touched. For a blind check it holds the statement and the form of the answer wanted, and never the answer, a hint at it, or the path of a file that holds it.
3. The report is checked before anything in it is used or told to the student: the commands it names are run again, the files it wrote are opened, its quotations are compared with the place they come from. What could not be checked is said.
4. The note on the work (a log entry, the running list, or the document that uses the result) names the helper, the model and the effort that produced it. They are copied from the record of helper calls (columns `model_the_helper_started_on` and `effort_level_at_the_helpers_end`), not written from memory.

## 4. What the hooks do

The entries stand in `.claude/settings.json`; the program is `.claude/hooks/delegation_hooks.py`.

- Before a helper call: a call that names no model or no effort is refused. So is a call whose model family or effort differs from the helper's file. A fork is let through.
- After a helper call, a line `called` is appended to `Final Project/AI-designed Investment Models/Record of helper agent calls, begun 2026-12-07.tsv`, and a line `stopped` each time a helper stops (the time, the helper, the model and effort named, the model it started on, the effort level at its end; never the task text or the report). The two lines of one call share the value of `helper_run_id`. A helper can stop more than once, and for a call that waits for the helper the line `stopped` stands before the line `called`. A call that was refused or that failed leaves no line. When the model that started is not the model of the helper's file, the hook says so: say it in the note on the work and tell the student.
- Only the hook writes the record. Edit, Write and NotebookEdit on it are refused. It is not changed with a shell command either; a correction is a new entry in the log.
- A fault of the hook program blocks nothing. When a hook reports an error, tell the student, and name model and effort in every call all the same.

## 5. When the choice is computed again

When the pages of Artificial Analysis are fetched anew; when LiveBench publishes a new release (row 7); when the kinds file changes; when the student changes a parameter (the level, the spread, the evaluation of a kind of work); when the student changes the main conversation's model or effort (`echo $CLAUDE_EFFORT` shows the effort). The steps are in the section on the delegation tools of `Final Project/AI-designed Investment Models/Data Downloads/README.md`: `livebench_rows.py` writes the table of LiveBench's overall scores, `rows_equal_to_best.py kinds` writes the table of the choice, `check_helper_files.py` compares the helper files with it. A helper file is changed only after the table was computed again, and the table of section 2 is changed with it. Both changes go into the log.

A session that was running when a helper file or a rule file was added does not know that file. Seen on 2026-12-07: the session that wrote the six helper files could not start them ("agent type not found"), and helpers started there did not have this file in their context; a new session had both, and the hooks worked at once. After such a change, tell the student that work with the helpers needs a new session. Until then a task for one of the six goes to `general-purpose` with the model and effort of the helper's file, and the brief carries the text of the helper's file and of section 7.

## 6. The AI's choices inside the rule

The student has not ruled on these. Each is described where it is carried out: the docstrings of `Data Downloads/Delegation tools/rows_equal_to_best.py` and `livebench_rows.py`, and `Data Downloads/Delegation tools/Kinds of work and their evaluations.tsv`.

- The spread of a score that is a share: sqrt(p × (1 − p) / n) over the n tasks of the evaluation.
- The range is taken around the best score alone, with the spread of the best row.
- Two evaluations are combined by standard scores with equal weights; the cost is the mean of the two costs per task.
- Which evaluation stands for which kind of work.
- A row at the edge of the range (a further decimal of its score could decide) is not chosen when another equal row is not at the edge.
- The spread of an Elo rating is taken from the 95% interval of the page.
- Costs are those of Artificial Analysis' own runs at list prices. The cost per task of a single evaluation is computed by `claude_models_from_aa_pages.py` from the page's weighted cost and the evaluation's weight in the index; token counts and list prices confirm it for the four rows at max, and the other rows could not be checked that way.
- A helper only for a task of its own; no fork unless the student asks.
- For LiveBench 2.0 (row 7): what kind 7 is, and that LiveBench judges no other kind. The spread of its overall score: LiveBench states none, so each suite score is treated as a share over the suite's tasks and carried through the site's weights, the suites taken as independent; for tasks that give partial credit this is an upper bound. The cost per task as the site defines it: the cost of the whole run divided by its 466 tasks. For the run of Fable 5.2 at max, of which the site states the overall score only: the spread of the xhigh run as a stand-in. LiveBench's highest setting of Opus 5.5, Sonnet 5.5 and Haiku 5.5 is read as the effort max of the table of models.

## 7. Rules for every helper agent

You are a helper when a brief from the main conversation started you. Then these rules hold for you, together with your own instructions and the other rule files.

1. You cannot ask the student. When the brief lacks something that you need, do not guess: do the part that is clear, and name in your report what is missing.
2. These decisions are the student's and never yours: the research question, the guess before test data is looked at, the probability model (its story and its parameters), which data is locked away as a test set, and what the results mean. When your task touches one of them, report options and what each would do. Do not choose.
3. Never open, list, search or print anything inside a folder named `Secrets`.
4. Never read data that the brief or the project's records call a locked test set, and use nothing derived from it.
5. Never invent data. Label simulated data "simulated" wherever it appears.
6. Do not delete, move or overwrite a file that existed before you started, unless the brief names that file and that action. Write a new file beside it.
7. Run no git command that changes the repository or sends anything (add, commit, push, checkout, switch, restore, reset, stash, rebase, merge, tag, clean, rm, mv). Commands that only read (status, diff, log, show) are allowed.
8. Run Python as `~/Downloads/python_venv/.venv-3.14/bin/python -I -B`, under `ulimit -v 4000000` and `timeout`. Install nothing. Send no request to the internet unless the brief says so.
9. Start no other helper.
10. Your report, in this order: the result first; what you did, in plain English; what you checked and how, with the commands; what you did not do or could not check; every file that you wrote or changed, with its path. Every number says the set it is counted in and its unit. Never describe a check that you did not run.
