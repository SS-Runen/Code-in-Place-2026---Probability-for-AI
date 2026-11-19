# AI notes

Short running list for the healthcare variant, state of 2026-11-19. The full
record, with the student's words quoted and every step numbered (entries 1
to 120), is `AI use and decision record.md` in this folder (`Healthcare
interventions`, where both files lie since entry 120). The numbers in
brackets below are entries of that record.

AI tool: Claude Code (model Claude Fable 5.2), working in this folder.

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

## What the AI did

- Searched for datasets and wrote the catalogue; downloaded the files that needed no terms.
- Wrote the split pipeline, its tests and its documentation; wrote every analysis script (`Analysis/`, 22 folders) and ran them on the training copies only.
- Offered options for each decision above, and reviewed the student's guesses and story for errors and gaps (65, 67, 92).
- Filled gaps in the method and reported them for confirmation: 2,000 seeded redraws for the standard errors, one shared slope for the adjustment, how Oregon's household sizes are combined (104, 106).
- Drafted a completed story and a rule for scoring on the test set. The student has not accepted either.
- Filled `AI-NOTES.md` and `SOURCES.md` (110); set the nvm default to Node.js 26.13, added `.nvmrc`, and reran the course's website checker on the example site (112). After entry 114 it deleted `.nvmrc` and took the website wording out of this file and `SOURCES.md`; the nvm default stayed at 26.13, as the student had answered "Keep the default" (115).
- Wrote `Methods and replication guide.md` and tools that rerun and compare every result (`Analysis/22 Replication check/`); had a second AI agent recalculate the twelve results from the guide alone, with the same digits (118).
- Moved this file, `SOURCES.md` and the decision record into `Healthcare interventions` and committed the code, saved outputs, records and guide; no data was committed (120).
- Made mistakes, which it corrected and recorded; they are listed under "Mistakes of the AI" in the full record.

## Not done yet

- The student has not accepted a test rule or made the second round of guesses.
- No test set has been opened.
- The commit of entry 120 is not published (pushed) by the AI. Before publishing, the saved outputs need a look for numbers that rest on very few people (118, 120).
- No writeup, thumbnail or video exists. The starter bundle's website files and its thumbnail folder are no longer in `Final Project`; the AI did not remove them.
