# AI notes

Short running list for the healthcare variant, state of 2026-11-21. The full
record, with the student's words quoted and every step numbered (entries 1
to 149), is `AI use and decision record.md` in this folder (`Healthcare
interventions`, where both files lie since entry 120). The numbers in
brackets below are entries of that record.

AI tool: Claude Code (model Claude Fable 5.2), working in this folder.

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

## What the AI did

- Searched for datasets and wrote the catalogue; downloaded the files that needed no terms.
- Wrote the split pipeline, its tests and its documentation; wrote every analysis script (`Analysis/`, 30 folders) and ran them on the training copies only.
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
- Made mistakes, which it corrected and recorded; they are listed under "Mistakes of the AI" in the full record.

## Not done yet

- The second round of guesses waits for the student's instructions on what to calculate (138).
- No test set has been opened.
- The commit of entry 120 was pushed on 2026-11-19 at 23:13, not by the AI. The repository is not readable without signing in (checked in 122).
- No writeup, thumbnail or video exists. The starter bundle's website files and its thumbnail folder are no longer in `Final Project`; the AI did not remove them.
