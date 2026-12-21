# Check of undefined terms in `Write-up Text.md`

Written by the AI (Claude Opus 5.5 in Claude Code, main conversation, effort max) on 2026-12-21; the file was created at 12:27:50 +0800 (clock read by the writing step). It is a report of the AI, untracked, and the student's to keep, change or delete.

## 1. What was checked, by whom, and how it was verified

- **Audit:** the helper agent `long-document-reader` (Claude Sonnet 5.5, effort xhigh; kind of work 6 of `.claude/rules/Delegation of work.md`) read lines 1 to 61 of the write-up and nothing else. It found 59 terms used without a sufficient definition (30 certain, 29 judgement calls) and 25 similar failures (the same thing under different names, symbols used inconsistently, numbers without a clear set or unit, sentences that depend on documents the reader cannot see, comparisons with one side unnamed: 15 certain, 10 judgement calls).
- **Verification by the main conversation:** the meanings below were read in the code (`Data pipeline/stages/stage6_locked_test.py`, `Data pipeline/core/stage5_nonlinear_mitigation_diagnostics.py`, `Data pipeline/core/scoring.py`, `Data pipeline/stages/stage6_measure_attribution_by_month.py`, `Data pipeline/stages/stage6_guess_scoring_and_confidence.py`) and in `Data analysis/Stage6_Guess_Scoring_and_Confidence_Report_by_Claude.md`. The first uses of the terms were checked with `grep -n` on the write-up.
- **What changed:** only the paragraphs that AI programs drafted (lines 32, 36, 38, 40, 44, 52, 54, 56, 58, 60). The student's lines 1 to 30 and the reference list are unchanged (`diff` against the copy taken before the edits: the changed lines are exactly the ten listed). No number of a result was changed or added; the numbers added are parameters already used elsewhere in the text (dates, counts of measures, the shift steps 12 to 84 months).
- **Re-check (same helper, resumed, same model and effort):** of its 21 term findings in the AI lines, 18 resolved and 3 partly resolved. Of its 20 other findings that touch AI lines, 8 resolved, 8 partly resolved and 4 not resolved; the 4 depend on the student's lines 14, 24 and 26. It found 20 new small problems (2 certain, 18 judgement calls) and no malformed `$` expression. The main conversation then made 22 more exact replacements in the same AI lines, each checked against the code or the saved reports first:
  - "prediction month" (ambiguous) is gone;
  - the opening ledger is named as a second file beside the lock file (`stage6_roster_lock_v1.json` and `opening_ledger.tsv`);
  - the 20 models are 10 designs × 2 horizons (from the roster table of the guess-scoring report);
  - GRU and EWMA are expanded;
  - the market value is converted to US dollars and adjusted for inflation to 2025 prices;
  - the two thresholds of the smallest gain worth collecting carry their settings;
  - the probability of $w = 0$ and its role in the score are given;
  - a measure's baseline is given exactly (two centres per measure, from the docstring of `stage6_measure_attribution_by_month.py`, item 3a), and line 56 now says that the gate's centre for share issuance is the training median, not the baseline-period mean;
  - setting 2 says that the constant spread is what keeps price information out;
  - the cross-validation blocks are told apart from the 5 blocks of the standard error;
  - a wrong pointer is corrected, and the two counts and p-values are labelled.

  After every batch, `diff` against the copy taken before the edits shows changes in the ten AI lines only; matplotlib's math parser reads all 11 math expressions; no curly quote was added.

## 2. The three terms the student named

- **Setting 1** (code name `het_locked_d4c_uses_lag1_w_in_scale_only`, fixed before the test as the primary one): the spread of the predicted distribution depends on the company's price range w of the month before the month in which the prediction is made, and on the company's size (log10 of the market value of its shares in US dollars of 2025), each with a flag for a missing value. The dependence is a penalised (ridge) regression of the log of the spread on these inputs, fitted on the model's errors on its calibration rows (a part of its training data). The same rule is applied to the compared model and to its reference. Question it answers: do the measures add anything once last month's range and the company's size are known?
- **Setting 2** (code name `homo_no_lag`): one constant spread for all companies and months, fitted on the same errors; no price information enters the spread. Question: do the measures do better than a constant?
- **Reference** (code names `null_ref`, and `intercept_only_null`, which is the same thing in setting 2): a model whose centre uses no inputs. It predicts for every company-month the average m and the average ln w of the model's calibration rows; its spread is fitted to its own errors in the same way as the compared model's (setting 1 or 2). In setting 2 it is entirely constant.
- **Predicted distribution** (needed for all three): a Student-t distribution for m; for w, a probability that w = 0 (estimated from the training data) and a log-normal distribution for w > 0. The model's two outputs are its centre (predicted m and predicted ln w).

## 3. Changes in the AI-drafted paragraphs

| Line | What was undefined or unclear | Change |
| :- | :- | :- |
| 32 | "the 20 models"; hashes; opening ledger; company-month; "frame" | each defined in place |
| 36 | m and w (never defined in the write-up); the predicted distribution, its centre and spread; "reference" (first used here); "the scoring run"; "rows" | formulas of m and w; the distribution; centre and spread; reference defined at first use; "rows" replaced by "company-months" |
| 38 | "fixed measures"; "the model's baseline"; "selection program" | defined; the network predicts one constant centre when all 8 measures are at their baselines |
| 40 | settings 1 and 2 (thin); "the company's price range of the previous month" (ambiguous: in the code it is the month before the prediction month); "the company's size"; "the AI's recurrent model"; the unnamed third model with past prices; "saw no past prices" (false for the spread in setting 1) | the two settings described as fits of the spread, with the question each asks; the GRU described; third model named; "whose inputs include no past prices" |
| 44 | "rows"; "may use past prices" | "company-months"; "whose inputs may include past prices" |
| 52 | "one-sided confidence"; the control for multiple comparisons; the 2 sets of measures and 6 evaluation sets; the verdict words; "smallest gain worth collecting"; "find it with 80% probability"; the finance ratios; "US variant" (clashes with the student's "variants") | each defined; Benjamini-Hochberg at 5% over the 48 comparisons named; the threshold explained as a tenth of the training-data gain of last month's price range; "the version of my network for US companies" |
| 54 | method of the interval of a share of months; "families of measures" and the yes-or-no guesses | Wilson interval with an effective number of months; guesses described |
| 56 | the range 57.9% to 69.1%; "its 95% intervals"; which network "can learn" | the two cross-validation splits; "central 95% intervals of its predicted distributions"; the network with the 3 selected inputs |
| 58 | "blocks of months"; what the consistency checks check; the gap between "saved results cannot count" and the next paragraph | the two standard errors described; an example check; a pointer to the next paragraph |
| 60 | "the student's network" (voice); "test subset A" and "the slot" (project labels); "the centre of the model's own standardisation"; the shifted versions and 11.8 | "my network"; "the company-months of the primary result" (the same 248 companies and 20,078 company-months, checked in the code and the summaries); a back-reference to the baseline; the shifts described (12, 24, ..., 84 months earlier, wrapping around) and 11.8 as one month in 8 |

## 4. Findings in the student's own text (lines 1 to 30): proposals only, nothing changed

Note added in the second round (section 6): since entries 341 and 342, explanations may be inserted into the student's lines, and most of the proposals below are now inserted as explanations. Section 6.6 lists what is still open.

Most important first. Where the project's exact meaning was not looked up, the row says so instead of guessing.

| Line | Term or problem | Proposal |
| :- | :- | :- |
| 22 | m and w are named but never defined; the first definition is now in Results (line 36) | Add after "denoted $m$ and $w$": the formulas of line 36, or "(defined in Results)". |
| 24 | "$(m, n)$" twice, for the pair $(m, w)$ | Replace both with $(m, w)$. |
| 24 | "I did not choose a distribution", while the scoring uses a predicted distribution (now explained in line 36) | Optional: "For scoring, the AI's pipeline turned the network's two outputs into a probability distribution (see Results)." |
| 14 | "Kish effective companies" used before its definition (line 32) | Add: "(the number of equally weighted companies that would give the same precision)". |
| 14, 16 | acronyms: SEC and EDGAR, FRED, IEX, SDMX, FIGI; "HF" | SEC = U.S. Securities and Exchange Commission; EDGAR = Electronic Data Gathering, Analysis, and Retrieval; FRED = Federal Reserve Economic Data; IEX = Investors Exchange; SDMX = Statistical Data and Metadata Exchange; FIGI = Financial Instrument Global Identifier. "HF" was not looked up. |
| 14 | "SHA-256 proof-of-work gate" | "a bot check that makes the visitor's computer solve a hashing puzzle" (the project's log has the details; not looked up again). |
| 14 | project labels: "clean" issuers, "non-common U.S. derivatives", "26 strata", "feasible" denominator, "open" companies, "aligned" rows, "bars", "test targets", "bookkeeping", "home economies", "measure families", "complete" companies with "confirmatory" and "exploratory", "canonical tables" | Define each in a few words or drop it; the project's exact meanings are in the data collection plan and the log and were not looked up for this check. |
| 14 | the row counts do not reconcile on the page (35,173 raw rows, 35,138 aligned records, 34,336 observed full-month rows, 30 bars dropped; 802 records are not explained) | Say what the other records are (for example partial months), or keep only the counts the reader needs. |
| 16 | finance terms: "point-in-time" values, "implied shares", "corporate actions", "current account" | point-in-time: values as known at that date, without later revisions; corporate actions: events such as splits and dividends that change a company's shares or their price; current account: a country's balance of trade in goods and services plus income and transfers from abroad. "Implied shares" was not looked up. |
| 16 | dataset codes FMSRFK/MI_INDEX/... | They belong to the mandatory licence notice and may stay; optional note: "(codes of the Taiwan Stock Exchange datasets)". |
| 18 | documents the reader cannot see (Week 6 notebook, Stage 5 notebook and readiness report, decision log); "Stage 5"; "ablation tables"; "baseline overlap window" | Name them as optional further reading with their place in the repository; say what a stage is; "ablation" = removing one input at a time to see its effect. |
| 8, 10 | "screening"; "failure months" defined loosely in line 8 and differently in line 54; "anti-jurisdiction-leakage stance" (= the ban of line 18); "data lock"; "data hazards"; "path and privacy guards"; "synthetic-fixture unit tests"; "orchestrator" | Define in a few words or shorten; tie line 8's failure months to the definition of line 54. |
| 26 | "multiple" (what it multiplies) | Say that it multiplies the measure's input to the network, if that is the design (not checked). |
| 30 | "Orchestrator mode" | A mode of the Gemini tool; one clause or drop it. |
| 24 | "the target values to predict, $(m, n)$, were also continuous values", while $w$ can be exactly 0 and the scoring gives that a probability of its own (line 36) | For example: "$m$ is continuous; $w$ is continuous above 0 and is exactly 0 when the price did not move". |
| 14, 32 | the test-side counts are not connected: 2,337 test-side companies, 398 test targets, 263 + 15 stored and 120 deferred, 248 in the primary result | One sentence that says what each step removed. |
| 14, 32 | two thresholds of 30: "30 complete companies" (line 14) and the minimum of 30 for the Kish number (line 32) | Say whether they are the same rule. |
| 14, 60 | "exploratory" means "fewer than 30 complete companies" in line 14 and "method chosen after the results were known" in line 60 | Use another word in one of the two places. |
| 14, 32 | "universe" (line 14) against "population" and "frame" (line 32) | One word for one thing. |
| 18, 26, 38 | "baseline overlap window" (line 18), "baseline period of economic stability" (line 26) and a measure's baseline (line 38) | Say whether the window of line 18 is the period 2004-01 to 2018-12; the AI lines now say "baseline period" for the period and "baseline" for a measure's value. |
| 26, 56 | line 26 gives a percentage and a threshold; line 56 gives two thresholds that the fit chose | Say how the two relate (not checked by the AI). |

## 5. Still open

- The two programs that wrote the offered paragraphs (`stage6_guess_scoring_and_confidence.py`, `build_writeup_text`, and `stage6_measure_attribution_by_month.py`, `build_writeup_paragraph`) still produce the old wording; their reports and summaries in the project hold the old text. Closed by entry 341: the student decided that a helper writes the text instead of the programs, so the programs are not updated.
- What the results mean stays the student's decision. In particular, line 60 counts 6 failure months of 94 in setting 2 and 12 of 94 in setting 1, under one reading of "useful". The guess was 10% of the months or fewer. Whether these counts confirm or refute that guess is not stated in the write-up and is left to the student.
- Not added to the AI lines (judgement calls of the re-check):
  - the degrees of freedom of the Student-t distribution and the fitting method of the spread;
  - how many months the GRU reads;
  - how much the number of months was reduced for the Wilson interval;
  - the list of all 12 consistency checks;
  - the reason for the project's rule on Python 3.14.

## 6. Second round (log entries 341 to 343): every term explained at the first use of each of its meanings

The orders of entries 341 and 342:

- A helper chosen by the delegation rule writes the text.
- Every term that is not self-explanatory is explained at its first use, starting from the top.
- A word with more than one meaning is explained at the first use of each meaning.
- No explanation may stand before a later use with another meaning unless that use is marked. In the student's lines the mark is an inserted bracket; in the AI's lines it is other words or a qualifier.

The result was applied to the write-up. Nothing was committed or pushed.

### 6.1 Who did what

- **Helper `many-files-reader`** (Claude Sonnet 5.5, effort max; kind of work 5), run `af71de923a533d79d`: called 13:43:21 +0800, stopped 14:52:32 +0800, as recorded in the record of helper calls. It wrote a proposal with 193 edits:
  - 152 insertions in the student's lines 8, 10, 14, 16, 18, 22, 24, 26 and 30;
  - 41 rewordings in the AI's lines 32 to 60.

  Its report holds walk tables for 42 words, 9 terms left unexplained and 20 problems.
- **Earlier helper run** (`a330bd7bd714da1ec`, called 13:27:36): it ended with the restart of the application and left no output.
- **Main conversation** (Claude Opus 5.5, effort max):
  - checked the proposal mechanically and read every change against the project's files;
  - made 21 corrections (section 6.4);
  - applied the result to the write-up.

### 6.2 The two meanings of "baseline"

| Meaning | Where it is used | Where it is explained |
| :- | :- | :- |
| A, the student's: the period from 2004-01 to each cutoff over which a measure's mean and standard deviation are computed ("baseline overlap window", "baseline period") | lines 18 and 26 | line 18, at its first use; line 26 points back to it |
| B, the AI's: the point of the model's inputs at which both standardised values of a measure are zero (a measure "at its baseline") | lines 38 and 60 | line 38, at its first use, marked there as not meaning A |

After line 38 no use of meaning A remains: the AI's lines now say "2004-01 to 2018-12" or "the overlap window of "The data"". Line 60 had two uses of "the baseline" in the sense of "the scoring with the measures at their baselines"; they now say exactly that.

### 6.3 The other words checked in the same way

| Word | Meanings, each explained or marked at its first use |
| :- | :- |
| reference | one meaning (22 uses in lines 1 to 60), defined at its first use in line 36 |
| benchmark | not used in lines 1 to 60 (only in the Sources) |
| "subset A", "the slot", "prediction month" | 0 uses |
| month in which the prediction is made | one meaning (5 uses) |
| primary | sources (line 14); stock exchanges (line 14); result (line 32) |
| alignment, aligned | data (lines 14 and 16); the course notebook (line 18) |
| open | companies not locked (line 14); publicly available sources (line 16); opening locked data (line 32) |
| test | the scoring rounds and the verb (line 30); hypothesis test (line 52, marked by its qualifier) |
| target | data still to be fetched (line 14); the quantity to predict (line 22); counted events (line 26) |
| measure, metric | an input quantity (line 8); how a price change is quantified (lines 22 and 24) |
| gap | forecast gap (line 8); missing data (lines 10 and 14); credit gap (line 16) |
| spread | difference between interest rates (line 16); width of the predicted distribution (line 36) |
| gate | website check (line 14); part of the model (line 38); gates of the GRU (line 40) |
| bar | price record of a month (line 14); mark of a chart (lines 44 and 48) |
| network | the two-layer network (lines 24 and 38); "my network" = the whole model with its gate (explained at its first use in line 38) |
| normal | inside the threshold, as opposed to the normal distribution (line 26) |

### 6.4 The AI's 21 corrections of the helper's proposal

Each row names the helper's text, what was wrong, and the source that was checked.

| Line | Helper's text | Problem | Correction (source) |
| :- | :- | :- | :- |
| 10 | no input may "reveal" a company's jurisdiction | too strong: economy-level measures differ by economy | no input may mark the jurisdiction nor lead the model to estimate prices differently for each jurisdiction (log entry 272) |
| 10 | the data lock fixes "which companies' data" stay sealed | incomplete | also the months after each cutoff (the plan's lock rule) |
| 14 | "HF" not explained | missing | HF = high-frequency (title in the readme of the HF Data Library) |
| 14 | strata "formed beforehand from listing data" | incomplete | formed by a fixed rule from listing data and counts of available data (the plan's definition) |
| 14 | "with one exchange per country in the data" | false for the U.S. (several exchanges); "primary" unmarked as a new meaning | the two stock markets of the data, marked as another meaning of "primary"; a lasting difference between the two countries cannot be told apart from how the two markets work (governance, section 3) |
| 16 | "open" = "verified as permitted and active" | not the ordinary meaning | publicly available and permitted for the project's use |
| 16 | the TWSE notice "is quoted unchanged" | not verified | removed |
| 16 | "one fixed period" | there is one period per cutoff | "a fixed period" |
| 18 | the window is where "my model takes each measure's mean and standard deviation" | false for the network's offset of M2 and for share issuance | the months over which a measure's mean and standard deviation are computed |
| 18 | Stage 5 is "the fifth stage" of stages 0 to 6 | it is the sixth by count | stage 5 of stages numbered 0 to 6 |
| 18 | "Week 6 course alignment notebook" not explained | a second meaning of "alignment" | explained as the course notebook whose subjects include the alignment of AI models (the notebook's headings) |
| 22 | m and w: only a pointer to Results | not an explanation at first use | short explanation, pointer kept |
| 30 | a new sentence defining "the test" | a heavier change than an inserted bracket | the same text in brackets |
| 32 | "frozen" explained at its second use | not at its first use | explained at its first use |
| 32 | "primary" marked against "primary sources" only | a third meaning was added in line 14 | marked against both |
| 32 | company-month "one row of the one-month-forward rows" | could be read as the 20,349 training rows | one company in one month in which a prediction is made for it, here for the following month |
| 36 | H and L "the month's" highest and lowest price | with that definition of a company-month, wrong for predictions of the following month | the predicted month, with "predicted month" explained |
| 38 | "its network" (a part) and "my network" (the whole) | two meanings unmarked | "two-layer network" for the part; "my network" explained at its first use |
| 38 | the gate's offset of M2 is "the average over the same months" | ambiguous | the economy's average over 2004-01 to 2018-12 (docstring of `stage6_measure_attribution_by_month.py`) |
| 56 | the same "each measure" parenthesis | as in line 18 | a pointer to the overlap window |
| 60 | "the baseline" meaning the scoring at the baselines | a shifted meaning | "the measures at their baselines" (2 places) |

The replacements are in `/tmp/claude-1000/s/139470203768/scratchpad/terms_rescan/corrections_by_the_main_conversation.json`. That scratch folder may be cleared, and the log entry 343 lists every correction.

### 6.5 Checks on the final text

The checks were run with `compare_text_versions.py` against the copy taken at the start:

- **Lines.** 168 lines in both versions.
- **Student's words.** In lines 1 to 30 every word and punctuation mark of the student stays, in its order, with insertions only (0 failures).
- **Unchanged lines.** The Sources and every unchanged line are byte-identical (0 failures).
- **Numbers in lines 32 to 60.** None was changed or removed. The only numbers added are the dates written on purpose in lines 38 and 56.
- **Numbers added by explanations** in lines 14, 16, 18 and 24, each checked against its source:
  - SHA-256;
  - the forecast gaps 1, 12, 36 and 60;
  - 2004 and 2018;
  - the 20 characters of an LEI;
  - the S&P 500;
  - an indicator's values 0 and 1;
  - stages 0 to 6, stage 5 and week 6;
  - 2 to the power 7 is 128.
- **Quotes and math.** 0 curly quotes added; 0 lines with an odd count of `$`; 0 refusals of matplotlib's math parser.
- **Hash.** The SHA-256 of the write-up began `38c7854fc00150e3` before and begins `7a56e73298f73330` after. The live file was byte-identical to the start copy just before the copy over it.
- **Catalog check.** `build-catalog --check`: 206 files, 0 missing, exit 0. 0 `__pycache__` folders.

### 6.6 For the student (not changed)

- **Terms whose meaning only the student knows:**
  - "course Coding Agent" (line 10);
  - "Orchestrator mode" (line 30);
  - "multiple" (line 26: what it multiplies);
  - "complete companies" (line 14).
- **Typos in the student's lines:**
  - "would could" (line 22);
  - "thershold", "the a mean" and "low lower" (line 26);
  - "$(m, n)$" twice in line 24, where the targets are $(m, w)$.
- **Counts in line 14:**
  - 35,173 raw rows minus 30 dropped December 2026 bars is 35,143, not 35,138;
  - 802 of the 35,138 records are not full-month rows.

  Neither difference is explained.
- **Taiwan start date:** Taiwan rows start in February 2004, while the window starts in January 2004.
- **Two wordings of a failure month:**
  - line 8: combinations of two or more metrics failed;
  - line 54: no selected metric was useful or highly correlated (entry 327).

  Line 54 now says that the two differ, without choosing. Which one states the guess is the student's decision.
- **Figure labels:** the helper reports that the figures use labels the text does not use ("selector", "Student's network", "AI gated linear model"). The AI did not check this.

### 6.7 A breach of scope by the helper

The helper reported this itself.

- **What happened.** One of its commands ran `find_passages.py exact` on the whole project folder for five phrases. From a folder, that tool reads every `.txt` and `.md` file below it and does not leave out folders named `Secrets`. Each search read 242 files, the running list of AI use among them.
- **What reached the helper.** Its printed output named only files outside `Secrets`. With `--around 0` each window held only the phrase.
- **Whether `Secrets` was opened.** The project folder now holds 242 `.txt` and `.md` files outside `Secrets`. If no such file was added or removed in between, nothing inside `Secrets` was opened. The AI did not look inside `Secrets` to confirm.
- **Proposal.** `find_passages.py` should skip any folder named `Secrets`.
- **Correction, added after log entry 345.** To find the `.txt` and `.md` files, the tool as it was then listed the entries of every folder below the project folder. That included `Secrets`, and for each entry it checked whether it was a file, in its own memory; it printed none of them. So the helper's searches did list the entries of `Secrets`; the bullets above did not say so. Since 13:40 +0800, no `.txt` or `.md` file was created outside `Secrets` except `Data Downloads/README.md`, which existed before and was rewritten by the AI. Together with the equal counts, this makes it very likely that no file inside `Secrets` was opened. The exception would be an untracked file removed in that time, and no record shows one.
- **Done.** At the student's word, the tool now skips every folder named `Secrets`. It asks the file system nothing about any name inside one (log entries 344 and 345).
