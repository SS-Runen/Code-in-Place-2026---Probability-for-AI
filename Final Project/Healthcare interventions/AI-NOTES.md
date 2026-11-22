# AI notes

Short running list for the healthcare variant, state of 2026-11-22. The full
record, with the student's words quoted and every step numbered (entries 1
to 172), is `AI use and decision record.md` in this folder (`Healthcare
interventions`, where both files lie since entry 120). The numbers in
brackets below are entries of that record.

AI tool: Claude Code (model Claude Fable 5.2), working in this folder. It started
other AI agents (Claude Sonnet models) as independent checkers and used its tools
for searching and fetching web pages; the record names these uses where they
happened (for example 118, 122, 125, 131, 135, 139, 160 and 163).

For reviewers: `README.md` in this folder says where each thing is, what is not
in the repository and why, and how to check the numbers.

Data left out of the analysis: Oregon households with three names on the lottery
list, by the student's decision (138, 140, 142). What, why and how many is in
`Comparison of Aggregate Health Metrics/Data left out of the analysis.md`.

Since 2026-11-21 (147) everything of the present analysis method lies in the
folder `Comparison of Aggregate Health Metrics`: `Analysis/`, `Data pipeline/`,
`Data splits/`, the guide, the note and the central script. Paths below that
begin with `Analysis/` are inside that folder. See `Analysis methods.md`.

## What the student did or decided

- Set the goal: the effects of rewarding and punishing healthy or unhealthy habits on health outcomes and on healthcare cost, quality and access (2, 10, 51).
- Set the working rules: the student decides, the AI offers options; never invent data; check conclusions numerically; quote the student exactly in the record.
- Downloaded the data that needed terms to be accepted, and accepted the terms (Illinois, Oregon and others).
- Accepted the split into training copies and locked test sets (40).
- Chose the question: the Illinois Workplace Wellness Study (a reward) and the Oregon Health Insurance Experiment (coverage) (54), and later kept only these two with narrower claims (95).
- Chose the twelve outcomes, six per study, all with equal standing (55 to 60); set high blood pressure at 130/80; kept Oregon spending as a number (62).
- Limited the AI to advice and software engineering; the student directs the analysis (63).
- Typed twelve first guesses before any comparison of groups, then restated them as three chances per outcome (64, 66), and set the bands for "about the same" (68 to 72).
- Ordered each analysis step on the training copies: the plain comparison (75), Oregon household size and weights (77), Illinois missing values (79), weighting Illinois spending (81), the chance check (84).
- Chose the method for Oregon: survey weights within household size (86).
- Wrote the model's story: the difference between the two groups' averages or shares follows a normal distribution; the null hypothesis is no difference (89, 91).
- Decided to adjust four Illinois outcomes for their value before the programme (103).
- Asked the AI to explain its calculations (105) and to audit its own method (107).
- Asked the AI to check the project against `AGENTS.md` (109) and ordered Node.js 26.13 for the website check (111).
- Confirmed the AI's method with the audit's cautions attached to the results (116).
- Required that the project can be repeated and checked by other people with AI agents, and asked for the variables, calculations, assumptions and a pipeline summary in writing (117).
- Ordered the commit of the files needed for compliance checking and replication, and the move of the healthcare trackers into `Healthcare interventions`, so that a second project can sit in a folder beside it (119).
- Decided that the project is a PDF writeup, not a website, and told the AI to revert what was specific to the website check (114).
- Decided that no numbers are withheld from the published files, after the AI's review of numbers that rest on very few people (123).
- Asked whether the bands for "about the same" can be set by a better method, or are needed at all, and told the AI to look in the studies, in guidance of health bodies and in the data (123, 124).
- Decided that the test score uses the difference itself, not three categories; the bands stay as reference lines only (126).
- Decided on the AI's rewritten draft of the test rule (128): the bands are neither tested nor adjusted; the gaps of the twelve outcomes are not combined; no line for a clear result yet, because thresholds and guesses are to be set from data; the first guesses are compared with the results in words. Judged the first guesses, made without data analysis, to be of very low value.
- Wrote their own description of the two stories and of the method, and asked the AI to check it for gaps (128).
- Decided to keep the redraws as the scripts make them, each study group from itself, and ordered the description to be corrected instead (130).
- **Accepted the test rule without categories** (130): two stories per outcome, scored by log10 of the height of each curve at the test difference, compared by a gap; no total, and at that point no line for a clear result.
- Asked why redraws were chosen, what they assume, why each group is redrawn from itself and which group gives which number, and ordered the questions and the AI's findings to be recorded (130).
- **Set lines at 5% for a clear result** (134): one for the difference between the groups, one for the gap between the two stories' scores; "by chance" means if the story "no effect" is true. Ordered the AI to go on to the next steps.
- Decided that a result counts as clear only when both lines are crossed (136), and confirmed it after a correction by the AI (138).
- **Decided that households with three names on the lottery list are left out of the Oregon comparisons**, with no change to any downloaded file (138). Will give the AI instructions for the second round of guesses; nothing is run on the test side until all preliminaries are finished (138).
- Asked how many three-name households lie on the test side, gave a rule for when they are left out, and asked what the AI had meant by "group" (140).
- Decided that these households stay left out of both sides, and ordered a note for reviewers in a helper file that is committed (142).
- Ordered one central script for the present method, separated from future methods, with checks that the rearrangement changes no result; chose the folder layout (146).
- Ordered idempotence checks at the level of functions and as a whole, and set their scope: the data the analysis uses, no more, and more when the analysis uses more (148).
- Described a baseline (no effect, each outcome alone, a normal curve for chance), asked for a list of baselines and guess methods, and ruled that some analysis comes before every guess, also a preliminary one (150).
- Ordered all the calculations the AI had listed, with the results in untracked files and with no change to the analysis pipeline: new code imports the pipeline's functions (152).
- Downloaded the report of the Accelerated Benefits Demonstration, which the AI could not fetch, and saved it in `Data downloads` (154).
- After a restart of the computer, ordered a check of what was really done, from the files and records that exist, and then the baselines calculated on the pipeline's own data without a change to its scripts (156).
- Ordered a search of the rule files, memory notes, reviews and plan files for outdated or contradictory statements, the latest standing rules to be established, and the helper files to be brought into line (157).
- **Ordered the end of the work on this method** (159): the report stays in `Data downloads` for now; the baseline results are recorded; a last check of the methods against the goals, with repairs; the whole pipeline is run; then the AI may open the test sets of the two studies and check the methods and the pipeline on the held-out data.
- **Decided, before any test set was opened, that their own baseline ("no effect") is their second-round guess**, told the AI to write it into the form and to mark what the baseline does not cover, and ordered everything to be committed before the opening (161).
- Confirmed, after the opening and after seeing the results, that the spread of that guess (2 s, which their baseline does not name and the AI had taken from the accepted rule) stands as written (165).
- Ordered a report by the AI as an untracked notebook in the method folder, and said that they write the writeup themselves and ask the AI for proposals (167).
- Ordered the commit of all files that a person who clones the repository needs to check and repeat the pipeline and the baselines, without the report notebook, and added that it holds what reviewers of the project may need; after that step the AI waits for a prompt before any commit or push (169, 170).

## What the AI did

- Searched for datasets and wrote the catalogue; downloaded the files that needed no terms.
- Wrote the split pipeline, its tests and its documentation; wrote every analysis script (`Analysis/`, 31 folders) and ran them on the training copies only, until the student's opening of 2026-11-22 (163).
- Offered options for each decision above, and reviewed the student's guesses and story for errors and gaps (65, 67, 92).
- Filled gaps in the method and reported them for confirmation: 2,000 seeded redraws for the standard errors, one shared slope for the adjustment, how Oregon's household sizes are combined (104, 106).
- Drafted a completed story and a rule for scoring on the test set. The student did not accept those first versions. After the student's decision of entry 126 the AI rewrote the rule so that it scores the test difference itself, as formulas with tests, and checked two of its assumptions on the training copies (`Analysis/24 Test rule without categories/`, 127). The student changed three of its parts (128) and then accepted it (130).
- Filled `AI-NOTES.md` and `SOURCES.md` (110); set the nvm default to Node.js 26.13, added `.nvmrc`, and reran the course's website checker on the example site (112). After entry 114 it deleted `.nvmrc` and took the website wording out of this file and `SOURCES.md`; the nvm default stayed at 26.13, as the student had answered "Keep the default" (115).
- Wrote `Methods and replication guide.md` and tools that rerun and compare every result (`Analysis/22 Replication check/`); had a second AI agent recalculate the twelve results from the guide alone, with the same digits (118).
- Moved this file, `SOURCES.md` and the decision record into `Healthcare interventions` and committed the code, saved outputs, records and guide; no data was committed (120).
- Reviewed all tracked files for numbers that rest on very few people, with two other AI agents as independent readers; listed the places and withheld nothing (122).
- Reviewed the bands: read the studies' documents and published guidance, calculated what the training copies offer (`Analysis/23 Band yardsticks/`), had the numbers recalculated by another AI agent, and changed no band (125).
- Checked the student's description of the method against the scripts: listed twelve gaps or ambiguities and eight points in which a paragraph of the student's notes differs from the scripts, and calculated what the description would give at those points (`Analysis/25 Check of the description of the method/`, 129). Changed no result and set no rule.
- Answered the student's questions on the redraws with numbers (`Analysis/26 Which group gives which number/`), had three rows recalculated by a second AI agent, wrote the corrected description of the two stories and of the method into the decision record at the student's order, and marked the test rule as accepted in the files (131). Changed no result and no method.
- Replaced one paragraph of the student's course notebook with the corrected description, on the student's order (132, 133).
- Calculated the lines at 5% and saved them before any test set is opened (`Analysis/27 Lines at 5 percent/`), had them recalculated by a second AI agent, and wrote the program that applies the accepted rule (`Analysis/28 Program for the test rule/`); rehearsed it on the training copies only (135). Filled gaps the student has not ruled on: which chances the lines use, no joint verdict from the two lines, and a household size that lacks one of the two study groups.
- Built the student's decision that both lines must be crossed into the formulas and the program, and corrected a wrong sentence of its own about that rule (137).
- Left the three-name households out of rows 7 to 12 by one rule in the code, calculated the reference results of those rows, the lines and every dependent number again, and had the new results recalculated by a second AI agent from the guide alone (139). Changed no data file.
- Counted the three-name households on both sides from the split's record files, without reading the test copy, and calculated what including them does on the training copy (`Analysis/29 Three-name households/`, 141). Found that the test side of the interview file holds no not-drawn three-name household. Changed nothing in the method.
- Wrote the note for reviewers, `Data left out of the analysis.md`, and pointed to it from the guide and from `SOURCES.md` (143).
- Committed the work of entries 121 to 144 on `main` at the student's request (144, 145). No data was committed and nothing was pushed by the AI.
- Moved the method into its own folder and wrote the central script `aggregate_comparison.py`, a controller that runs the existing scripts in segments or end to end and describes what is on disk; no analysis script was edited and no result changed (147).
- Added the idempotence checks (`Analysis/30 Idempotence of the functions/`, the segment `idempotence`, `Central script/Idempotence checks.md`) and ran everything end to end: every check passed, 44 of 44 scripts gave their saved output twice, and no file changed (149). Committed on `main`; nothing pushed.
- Found that the student's baseline is the story "no effect" of the accepted rule and that its numbers exist; named four conditions for it; offered four baselines and one weighted guess method, with outside sources; ran no analysis on data (151).
- Ran the calculations for the second round of guesses in an untracked folder beside the method folder, `Baselines and guess methods/`: the table of weights, the before-programme differences of Illinois rows 3 to 6, a search for other randomised trials with start values from it, two bars per person for the planned methods, and a simulated check of the formulas. Every script ran twice with the same output, 27 of 27 of their checks passed, and no file of the pipeline or of the downloads changed (690 of 690 by SHA-256). Chose nothing (153).
- Read the report the student had downloaded and turned its numbers into start values for the Oregon outcomes 11 and 12, with two gap-fills (a conversion to the effect of an offer, and a standard error from shares and group sizes). The work was cut off before its output was saved and before it was recorded; that was put right the next day (155, 158).
- After the restart: checked every calculation against its saved output (four of five reproduced exactly; the fifth was the one cut off), put the actions in order from the session's log and the files' dates, and found the scratch folder with the fetched source texts empty. Calculated baselines 1 and 2 on the training copies themselves with imported pipeline functions, reproducing the pipeline's numbers, and wrote each baseline as a sheet in the form of the second round. Catalogued the rule files, memory notes, reviews and the plan file, corrected outdated statements in helper files and in its own notes, and wrote the standing rules into one list in the record (158). Changed no file of the pipeline and chose nothing.
- Before the opening (160): checked the methods against the goals, with a second AI agent as an independent reviewer of the code that runs on the test copies. No place was found where the calculation departs from the accepted rule. Repaired three defects of robustness in the program for the test rule and one test tool that left a cache folder; wrote checks for the test side whose content and pass marks were fixed in advance (`Analysis/31 Checks on the test side/`); made the central script save the output of the run on the test copies and compare later runs with it; ran the whole pipeline (every check passed, 45 of 45 scripts the same in both runs, no file changed); and recorded the baseline results with their hashes (`Baselines and guess methods/Recorded before the test.sha256`).
- Wrote the student's baseline into the form of the second round at the student's instruction: centre 0 and spread 2 s for all twelve outcomes, the curve of the story "no effect". The baseline's words name no number for the spread; the note `Analysis/28 Program for the test rule/How the form of the second round was filled.md` says where each number comes from and marks three outcomes whose training difference lies beyond the 5% line (162).
- Committed the state before the opening at the student's order (commit `bed51a9`, 2026-11-22 10:50; no data; not pushed by the AI; by the local record of git it was pushed at 11:09 the same day, after the opening of 10:51), then opened the test sets of the Illinois and Oregon studies at the student's order of entry 159 (10:51; the log says who decided and who typed), and ran the accepted rule and the checks fixed in advance on the test copies (163). The twelve results, the scores, the two lines and the verdict the student's rule gives are in section 11 of the guide; the AI reports them and draws no conclusion from them.
- Checked the run on the test copies: 10 of 10 checks fixed in advance passed; a second AI agent recalculated the twelve test differences from the guide alone and got the same numbers to six decimals; the run printed its saved output again in every repeat; the whole pipeline was run again with the test side included (163).
- Scored every baseline and guess sheet that was on record before the opening on the test differences, each outcome by itself (`Baselines and guess methods/7 Baselines scored on the test differences/`) (163).
- Wrote that report (168): `Comparison of Aggregate Health Metrics/Report on the analysis and its results.ipynb`, untracked. It marks every part as the student's decision, a number of the programs, a number the AI calculated new, or a proposal of the AI. Its conclusions and confidences are proposals; the student has accepted none.
- At the student's orders (169, 170): cloned the repository into a new folder outside the project and repeated the work there with copies of the fifteen data files of the two studies. The split came out with the recorded SHA-256; the analysis scripts, the run on the test copies and the baseline scripts printed their saved outputs. Repaired the one defect this showed, in the central script: it now says in one line that the tests of the pipeline need all nine datasets, where it had let them stop with a Python error, and `all` no longer lets a part that was not run hide a part that failed. Wrote `README.md` for reviewers; corrected statements in the record's summary, the guide and these notes that were out of date; and committed the files that a repeat and a review need, without data and without the report notebook (171; commit `305aadc`, 172). No result changed.
- Made mistakes, which it corrected and recorded; they are listed under "Mistakes of the AI" in the full record.

## Not done yet

- The second round of guesses is made (161, 162): the student's baseline, "no effect". The other baselines, weights and start values of entries 151, 153, 155 and 158 were not chosen; they are scored beside it after the opening, each outcome by itself.
- The folder `Baselines and guess methods/` was untracked until 2026-11-22 by the student's order (152). It is committed together with this file, at the student's order (161), before any test set was opened.
- The report of the Accelerated Benefits Demonstration lies in `Data downloads`, where the student saved it (154). It is not entered in the download manifest or in the pipeline's record of original files, so the pipeline's own fingerprint check reports one unrecorded file. Where it is kept and whether it is recorded is the student's decision.
- The course's instruction files (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `QWEN.md`, `PROMPT.md`, `README.md`) are no longer in `Final Project`. They were last seen there on 2026-11-19 at 22:58; the AI did not remove them. `AI-POLICY.md`, `writeup/` and `video/` are there. What those files asked for is recorded in entries 110, 115 and 120 of the record.
- The test sets of the two studies were opened on 2026-11-22 at 10:51, after commit `bed51a9` (163). The test sets of the seven other datasets are locked.
- What the test results mean has not been stated by the student. The AI's report of entry 168 holds proposals for it, at the student's order; they are not the student's conclusions. The report also sets the first guesses beside the results in words, as a proposal; the student's own comparison (128) has not been made.
- The work since commit `bed51a9` (the opening log, the saved outputs of the test side, section 11 of the guide, the scores of the baselines, the notes, the repair of the central script and `README.md`) is committed together with this file, at the student's order (169, 170). Not committed, by rule or by order: the data, the downloaded paper and report, the course's own files, and the AI's report notebook.
- A repeat from a fresh clone was tested on the student's computer only (171). Another computer, another operating system and other versions of Python or of the packages were not tried.
- The commit of entry 120 was pushed on 2026-11-19 at 23:13, not by the AI. The repository is not readable without signing in (checked in 122). By the local record of git every commit up to `bed51a9` was pushed, none of them by the AI; the AI did not check again whether the repository can be read by other people.
- No writeup, thumbnail or video exists. The starter bundle's website files and its thumbnail folder are no longer in `Final Project`; the AI did not remove them.
