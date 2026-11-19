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
| 14 | 2026-11-19 | AI | The four subagent searches reported about 110 sources. The main AI checked eight load-bearing claims against the sources (all agreed) and resolved one conflict (the Cochrane review counts). Wrote `Wide data search catalogue.md` with every source marked as checked, read, search summary or memory, plus conflicts, terms of use, and the pages and downloads that need the student. One dataset (MHAS, Mexico) was excluded because its terms forbid processing with AI tools. Nothing was downloaded. |
| 15 | 2026-11-19 | You | Chose to download the shortlist files. |
| 16 | 2026-11-19 | AI | Downloaded four files from two sources (the Uganda trial data from Harvard Dataverse; three NHANES 2017–2018 files from the CDC) into `Data downloads`, each source in its own sub-folder, and recorded them in the manifest. Opened them: the Uganda file reproduces the published counts (33/180, 89/172, 28/172; 24/172 deposits); the NHANES cotinine file joins to the mortality file on `SEQN` (5,168 eligible adults with cotinine, 115 deaths, at most 37 months of follow-up). Did not download four others: two need the student's account or form (Anderson, CARES), two have terms the student must accept (Oregon, Illinois). No data was invented or simulated. |
| 17 | 2026-11-19 | You | Accepted the terms of use of the Oregon Health Insurance Experiment data and the Illinois Workplace Wellness Study data, and asked for both to be downloaded. |
| 18 | 2026-11-19 | AI | Downloaded and opened the Illinois data: six datasets of 4,834 rows each, with 3,300 treated and 1,534 control, equal to the published group sizes. Noted that the public files appear to have no identifier linking a person across the six datasets. The Oregon download failed: the link leads to an NBER login page, so it needs the student's own sign-in. Updated the manifest. |
| 19 | 2026-11-19 | You | Downloaded three datasets in the browser and gave their URLs: "In It To Quit" (Harvard Dataverse), CARES (openICPSR project 113767), and the Oregon public use files (NBER). Suggested two Singapore Ministry of Health pages as possible sources on insurance cost and out-of-pocket payment. |
| 20 | 2026-11-19 | AI | Opened the three datasets, counted groups and outcomes, and recorded them in the manifest. Made one coding mistake while counting (a sum over a category column), which stopped the script with an error; corrected it and re-ran. Read the two Singapore pages and reported that they give country-level access and outcome figures and scheme descriptions, not person-level data or cost figures. Pointed out that the Oregon files already hold out-of-pocket cost and unmet-need variables. No Stata script was run. No data was invented or simulated. |
| 21 | 2026-11-19 | You | Chose to search for more data before choosing the question. |
| 22 | 2026-11-19 | AI | Ran two more subagent searches: cost-sharing trials and natural experiments worldwide (25 studies), and Philippine and Singapore insurance rules and cost data (30 sources). Checked seven key claims against their sources (all agreed) and added section 15 to the catalogue. Read the documentation inside the downloaded files and settled three open points: the CARES group coding, that the Illinois files cannot be linked to each other, and how the Oregon files link and what the lottery means. Left out one subagent figure that was internally impossible. Nothing was downloaded in this step. |
| 23 | 2026-11-19 | You | Chose to download the three open cost-sharing datasets (RAND extract, Kenya, Mexico) before choosing the question. |
| 24 | 2026-11-19 | AI | Downloaded and opened two: the RAND Health Insurance Experiment teaching extract (20,190 person-years, 5,912 people) and the Seguro Popular data (32,515 households, 100 clusters in 50 matched pairs). Recorded both in the manifest, including that the Seguro Popular record grants no licence and asks users to contact the authors before use. The Kenya download was refused because Harvard Dataverse requires a guestbook form, which is the student's to fill in. No code from the folders was run. |

## Decisions still open (the student's to make)

- Which data the project builds on (options A, B, C or the Oregon experiment, in `Data sources explored.md`).
- The question.
- The guess before looking.
- The probability model: its story and parameters.
- Which data is the locked test set.
- What the results mean.
