# Healthcare variant of the final project: start here

Final project, Probability for AI (Code in Place 2026), healthcare variant. This file was written by the AI (Claude) on 2026-11-22 at the student's order (decision record, entries 169 and 170), for people who review the project and for people who want to repeat it.

It says where each thing is. It holds facts and pointers. **It is not the writeup and it holds no conclusion:** what the results mean is the student's to say, and the student writes the writeup. "The student" is the author of the project; "the AI" is Claude. Paths are written from this folder, `Final Project/Healthcare interventions/`.

## 1. The project in short

- **The student's goal:** the effects of rewarding and punishing healthy or unhealthy habits on health outcomes and on healthcare cost, quality and access (decision record, section "Project framing").
- **The question the student chose:** what an offer did in two randomised studies, measured on twelve outcomes of equal standing, six per study.
  - Illinois Workplace Wellness Study: employees who were offered a wellness programme with paid rewards, against employees who were offered nothing. The public files hold 4,834 people.
  - Oregon Health Insurance Experiment: people who were drawn in a lottery for the chance of public health coverage, against people who were not drawn. The public files hold 74,922 people on the lottery list; the interview file holds 20,745 of them.
  - Neither study measures a punishment.
- **The method,** named "Comparison of Aggregate Health Metrics": for each outcome, the average or share of the group that got the offer minus that of the control group, and how far chance alone moves such a difference.
- **The test:** one fifth of the units of every dataset was set aside as a locked test copy. The rule for scoring a test copy and the lines for a "clear result" were fixed on the training copies. The test copies of the two studies were opened once, on 2026-11-22.
- **The results** on the training copies and on the test copies are in the guide, sections 4 and 11.

## 2. State on 2026-11-22

| What | State |
|---|---|
| Analysis of the training copies | Done: twelve differences with their standard errors (guide, section 4). |
| Rule for the test copies | Accepted by the student on 2026-11-20 (entry 130). Lines at 5% for a clear result set by the student on the same day (entries 134 and 136). Both before any test copy was opened. |
| The student's guesses | A first guess on 2026-11-19, before the first comparison of the two groups on the training copies (entries 64, 66 and 75). A second-round guess, the student's own baseline "no effect", written into the form on 2026-11-22 at 10:44, before the opening (entries 161 and 162); its spread was confirmed by the student after the opening (entry 165). |
| Test copies of the two studies | Opened once, on 2026-11-22 at 10:51, by the student's decision; the AI typed the commands at the student's order (entries 159 and 163). The accepted rule was applied to them (guide, section 11). |
| Test copies of the seven other datasets | Locked. No result uses them. |
| What the results mean | Not stated yet by the student. |
| Writeup, thumbnail, video | Do not exist yet. The student writes the writeup (entry 167). |
| Other methods the student plans | A per-person model and a neural network. Nothing exists (`Analysis methods.md`). |

## 3. Where to find what

"The guide" is [Methods and replication guide.md](<Comparison of Aggregate Health Metrics/Methods and replication guide.md>). "The decision record" is [AI use and decision record.md](<AI use and decision record.md>). The names in brackets in the first column are the sections of the course's writeup template.

| What a reviewer may ask for | Where it is |
|---|---|
| The question, and how it was chosen ("The question") | Decision record, section "Project framing: who asked for what"; guide, section 1. |
| The data: where it came from, under which terms, who downloaded what ("The data") | [SOURCES.md](SOURCES.md); [Download manifest.md](<Data downloads/Download manifest.md>); the search for data: [Wide data search catalogue.md](<Wide data search catalogue.md>). |
| Which columns and rows are used, and which data the results leave out | Guide, section 2; [Data left out of the analysis.md](<Comparison of Aggregate Health Metrics/Data left out of the analysis.md>). |
| The model: its story and its parameters ("The model") | Decision record, section "The student's model" (the story in the student's words, the AI's review of it, the rule the student accepted); guide, section 3. |
| The guesses made in advance | Decision record, section "The student's guesses"; the form [second_round_guesses.csv](<Comparison of Aggregate Health Metrics/Analysis/28 Program for the test rule/second_round_guesses.csv>) and the note beside it, [How the form of the second round was filled.md](<Comparison of Aggregate Health Metrics/Analysis/28 Program for the test rule/How the form of the second round was filled.md>). |
| The test: how the test copies were set aside, what was fixed before they were opened, when they were opened ("The test") | Guide, section 6 (the split), section 9 (the accepted rule and the lines at 5%) and section 11.1 (the order of events); the lines: [thresholds.csv](<Comparison of Aggregate Health Metrics/Analysis/27 Lines at 5 percent/thresholds.csv>); the log of openings: [test_set_opening_log.csv](<Comparison of Aggregate Health Metrics/Data splits/test_set_opening_log.csv>); the split in full: [Data pipeline/README.md](<Comparison of Aggregate Health Metrics/Data pipeline/README.md>). |
| The results ("Results") | Training copies: guide, section 4, and [reference_results.csv](<Comparison of Aggregate Health Metrics/Analysis/22 Replication check/reference_results.csv>). Test copies: guide, section 11, and what the two programs printed: [apply_test_rule test side output.txt](<Comparison of Aggregate Health Metrics/Analysis/28 Program for the test rule/apply_test_rule test side output.txt>), [test_side_checks test side output.txt](<Comparison of Aggregate Health Metrics/Analysis/31 Checks on the test side/test_side_checks test side output.txt>). |
| The baselines, and how they scored | [Baselines and guess methods/README.md](<Baselines and guess methods/README.md>); guide, section 11.7. |
| How sure one can be ("How sure are you?") | The facts for it: assumptions and what the checks found (guide, section 5); what is open, and limits (guide, section 9); facts written down before the opening that bear on reading the numbers (guide, section 11.9). The student's own statement is not written yet. |
| Sources ("Sources") | [SOURCES.md](SOURCES.md): datasets with their terms, and every outside source. |
| Which AI tools were used, for what, and what is the student's own | Section 4 below; [AI-NOTES.md](AI-NOTES.md) (short list); the decision record (full account). |
| How to repeat the work, with or without an AI agent | Section 5 below; guide, sections 7, 10 and 11.8; [requirements.txt](requirements.txt). |
| What was tested about the repeat | Guide, section 8. |
| Which folder holds what | [Analysis methods.md](<Analysis methods.md>). |

## 4. Use of AI

The course's policy asks which AI tools were used, for what, and which parts are the student's own work. This is the short answer; [AI-NOTES.md](AI-NOTES.md) is the running list, and the decision record is the full account: it begins with a summary for graders, numbers every step (entries 1 to 171 on the day this file was written) and quotes the student's words.

**AI tools.** Claude (model Claude Fable 5.2), used through Claude Code. That AI started other AI agents (Claude Sonnet models) as independent checkers, and used its tools for searching and fetching web pages. The record names these uses where they happened.

**The student's own:** the topic, the goal and the question; the two studies and the twelve outcomes with their cut-offs; both guesses; the story of the model; which version of each comparison is used; the acceptance of the split into training and test copies; the form of the test score, the acceptance of the test rule, the lines at 5% and the rule that both lines must be crossed; which households are left out; the baseline that became the second-round guess; the decision to open the test copies; and the working rules for the AI. The student downloaded the data that needs a sign-in and accepted the providers' terms.

**The AI's:** the search for data and the catalogue; the design of the split, which the student accepted; all code and all tests; the calculations the student ordered; options and reviews for the student's decisions; gap-fills in the method, each marked as the AI's in the record; the two curves of the test rule and their spreads, which the student accepted; the typing of the commands that opened the test copies, at the student's order; every document in this folder, this one included, written from the conversation and from the files (the student's own texts are quoted in them); and a report with proposals for conclusions, which is not in the repository (section 6).

**What the AI did not do:** it did not choose the question, state a guess or say what a result means; it accepted no terms of use, signed in nowhere and created no account; it pushed nothing to GitHub. The record names two qualifications (section "What the AI did not do"): the AI wrote the student's second-round guess into the form at the student's instruction and took the spread of that guess from the accepted rule, which the student confirmed after the opening; and the AI's report holds proposals for conclusions, of which the student has accepted none.

**Mistakes of the AI** are listed in the decision record, under "Mistakes of the AI that are recorded here".

## 5. How to check the numbers

The full instructions are the guide, sections 7 (training side), 11.8 (test side) and 10 (notes for an AI agent that helps). This is the short version, with what a fresh clone printed on 2026-11-22.

1. **Software.** Python 3.14.10 with numpy 2.5.4, pandas 3.1.1 and scipy 1.18.1 ([requirements.txt](requirements.txt)), on Linux. `python` below stands for that Python.
2. **Data.** The repository holds no data (section 6). Download the fifteen files of the two studies yourself and accept the providers' terms yourself; the guide, section 7.1, gives the addresses, the terms and the SHA-256 of every file, and section 7.2 the folders to put them in.
3. **Training side.** In `Comparison of Aggregate Health Metrics/`, rename the folder `Data splits` to `Data splits (project records)`. Then, from inside `Comparison of Aggregate Health Metrics/`:

   ```bash
   python -I -B aggregate_comparison.py extract --only illinois_wellness,oregon_health_insurance
   ```

   ```bash
   python -I -B "Analysis/22 Replication check/replication_check.py"
   ```

   What you should see: the first command ends with `checks | total=63 passed=63 failed=0` and `result | SAME` (62 generated files with the project's SHA-256, 15 original files with the same SHA-256). The second ends with `scripts | listed=45 same=41 different=0 not run=4 failed=0`; the four scripts that are not run read datasets that no result uses.
4. **Test side.** Opening a test copy is your own decision, made once (guide, section 10, note 8). Before it, `python -I -B aggregate_comparison.py final-test` reads no test copy and ends with status 2. After your own opening of the two test sets (guide, section 11.8, step 2):

   ```bash
   python -I -B aggregate_comparison.py final-test
   ```

   What you should see: two lines that begin with `SAME`, one for each program, and `checks | total=10 passed=10 failed=0`. The twelve differences it prints are those of the guide, section 11.2.
5. **Baselines.** From inside `Baselines and guess methods/`, after step 4:

   ```bash
   python -I -B run_all.py
   ```

   What you should see: seven lines of scripts with `yes` three times each, and `result | everything the same`.
6. **Everything in one command.** From inside `Comparison of Aggregate Health Metrics/`, after steps 3 and 4:

   ```bash
   python -I -B aggregate_comparison.py all
   ```

   It compares the data files with their records, builds the copies of the two studies a second time in a temporary folder, runs every script twice and the test side twice, and looks after each part whether any file changed. What you should see at the end: `idempotence | no result differs and no file changed` and `all | exit status status=0 idempotence=0`, after about six minutes on the student's computer. The tests of the pipeline's code are a further part, asked for with `--sandbox <new folder>`. They need the data of all nine datasets; with fewer they are not started, one line names the absent datasets, and the exit status is 2 (guide, section 7.6).
7. **With your own code.** The strongest check does not use the project's code: the guide, section 7.4.

**What was tested, and what was not.** On 2026-11-22 the AI cloned the repository into a new folder outside the project, on the student's computer, put the fifteen data files in place and ran the steps above; each line under "what you should see" is what that clone printed (decision record, entry 171; guide, section 8). Not tested: another computer, another operating system, other versions of Python or of the packages, and the two download addresses since the student's first download. The data files of the test were copies of the student's downloads.

## 6. What is not in this repository, and why

| Not in the repository | Why | Instead |
|---|---|---|
| The data: the downloaded files, the training and test copies, the row maps, unit tables and schemas | The providers' terms. Each person downloads the data and accepts the terms personally. | The sources and terms are in [SOURCES.md](SOURCES.md). The SHA-256 of every file is recorded (guide, section 7.1; `Comparison of Aggregate Health Metrics/Data splits/`), so that anyone can show that they hold the same bytes. |
| The paper and the report the student downloaded (the paper of the Illinois study; the report of the Accelerated Benefits Demonstration) | They are other people's works. | They are cited in [SOURCES.md](SOURCES.md). |
| `Comparison of Aggregate Health Metrics/Report on the analysis and its results.ipynb` | The student's order (entries 167 and 169). It is a report written by the AI; its conclusions are proposals of the AI, and the student has accepted none. | Its parts and its new numbers are listed in the decision record, entry 168. |
| The course's own files in `Final Project/` (`AI-POLICY.md`, the writeup template, the video script) | They are the course's material, and the AI does not know their licence. | The course. |
| The writeup, the thumbnail and the video | They do not exist yet. | |

## 7. Limits a reviewer should know

The decision record lists them under "Limits a grader should know". In short:

- The decision record and the other documents were written by the AI from the conversation and the files. Where they say what the student "decided", they rest on the student's messages, which the record quotes.
- The lock on the test copies is a rule kept by the loader and a log, not a barrier: the downloaded files hold the test rows too.
- The commands that opened the test copies were typed by the AI at the student's order. The log of openings says so.
- The state before the opening is commit `bed51a9` (2026-11-22, 10:50, by the clock of the student's computer). By the local record of git it was pushed at 11:09, eighteen minutes after the opening of 10:51.
- What stood before the test is listed with SHA-256 values in `Baselines and guess methods/Recorded before the test.sha256` (51 files), and it is the content of commit `bed51a9`. Three of the 51 files have other content now: the log of openings, which the opening wrote; the note on the form of the second-round guess, changed for the student's confirmation of the spread; and the central script `aggregate_comparison.py`, which the AI repaired on 2026-11-22 after the test, in a part that does not run the test side (decision record, entry 171).
- The student's second-round guess is the curve of the story "no effect", so it cannot score differently from that story. Its spread was confirmed by the student after the results had been shown.
- The published files hold summaries: averages, shares, differences, standard errors, counts and, in some places, a smallest or largest value. Some of these numbers rest on very few people, and 23 printed smallest or largest values are held by exactly one training row. The guide lists the places (section 9, "Numbers that rest on very few people"). The student decided that no numbers are withheld from the published files (entry 123).
- The repeat was tested on one computer only (section 5).
