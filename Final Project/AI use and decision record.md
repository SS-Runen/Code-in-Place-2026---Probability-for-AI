# AI use and decision record

Final project, Probability for AI. This file records who did or decided what, so the use of AI can be described honestly at submission.

- "You" is the student (Joachim Rives).
- "AI" is Claude (model Claude Fable 5.2, used through Claude Code).
- The record is written by the AI from the chat conversation. It is updated after each step.

## Working rules set by the student (2026-11-19)

- The student makes the big decisions: the question, the guess before looking, the probability model (its story and parameters), which data to lock away as a test set, and what the results mean. The AI offers options for each.
- After each step the AI explains what it did in plain English.
- The AI keeps this running record.
- Data is never invented. Simulated data is labelled "simulated".
- The course's words are used: a model is a story with parameters; "score" means log10 likelihood and higher is better; a "locked test set" is opened once; "calibrated", "overconfident", "underconfident".

## Record

| # | Date | Who | What |
|---|---|---|---|
| 1 | 2026-11-19 | You | Set the working rules above. |
| 2 | 2026-11-19 | You | Proposed two topics: (a) healthcare interventions that reward measurable healthy habits and punish unhealthy actions or negligence, through resource allocation by providers and policy makers; (b) value investing focused on real profitability instead of adjusted metrics. |
| 3 | 2026-11-19 | AI | Narrowed each topic into three candidate questions (1A, 1B, 1C and 2A, 2B, 2C). Pointed out that survey data shows prediction, not cause, and that investing data needs a time-based split and must keep bankrupt companies. Recommended the investing topic (2B or 2C). No data was looked at. |
| 4 | 2026-11-19 | You | Overrode the AI's recommendation: chose to explore healthcare data first. |
| 5 | 2026-11-19 | You | Set the data rules: publicly accessible sources (providers, government sites, official statistics); regions including and beyond the U.S. and the Philippines; prefer sources that link measurable actions to consequences by measurement (for example chemical traces or organ damage) over surveys; watch for data sets that intersect. Gave four starter sites (CDC Preventing Chronic Disease article, NCI PLCO lung data, PSA NDHS catalog, PSA OpenSTAT API). |
| 6 | 2026-11-19 | AI | Read or searched the four starter sites and about a dozen other sources. Two PSA pages, the Cochrane full text and one FNRI page refused or failed automated access, so those were covered through search results only. Reported the sources, their access conditions, three sets of intersecting data (A, B, C) and what was not confirmed. Recommended option B (randomised incentive trials with lab-verified quitting). No data was downloaded, invented or simulated. Details: `Data sources explored.md`. |
| 7 | 2026-11-19 | AI | Corrected one premise: a measured chemical proves exposure, not cause; the causal link comes from the study design (randomised trial, or a cohort measured first and followed afterwards). |
| 8 | 2026-11-19 | You | Asked for the final project files to be kept in a sub-folder, separate from the course notes and demo files. |
| 9 | 2026-11-19 | AI | Created the folder `Final Project` with this file and `Data sources explored.md`. No existing file was moved or changed. |
| 10 | 2026-11-19 | You | Stated the policy idea behind the project: a "healthy habits only" policy, similar to a "careful drivers only" car insurance policy, and whether it would give equal or better health outcomes while improving healthcare quality measures (lower costs, more accessibility). Asked whether option B can predict health outcomes with the Oregon data added to complement it. |
| 11 | 2026-11-19 | AI | Answered: only in part. The option B trials measure a habit (verified quitting), not health outcomes. The Oregon data measures what gaining coverage does, not what habit rules do. Neither tests a "healthy habits only" policy directly. Offered three project shapes (one scored model; two scored models plus a comparison labelled "simulated"; a three-part chain that adds NHANES) and asked the student to define whose health outcomes count: enrolled members only, or everyone including people the policy excludes. Nothing was downloaded. |
| 12 | 2026-11-19 | You | Decided to postpone the model decision until after a wide search of U.S., Philippine and other countries' data. Offered to open websites in the built-in browser and to download files for the AI to organise and tag by URL or source. |
| 13 | 2026-11-19 | AI | Started the wide search as four parallel AI subagent searches (incentive and penalty trials; real policies that tie coverage or money to habits; open datasets with measured habits and later outcomes; official cost, access and outcome statistics). Created `Data downloads/Download manifest.md` for tagging downloaded files. Nothing was downloaded. |

## Decisions still open (the student's to make)

- Which data the project builds on (options A, B, C or the Oregon experiment, in `Data sources explored.md`).
- The question.
- The guess before looking.
- The probability model: its story and parameters.
- Which data is the locked test set.
- What the results mean.
