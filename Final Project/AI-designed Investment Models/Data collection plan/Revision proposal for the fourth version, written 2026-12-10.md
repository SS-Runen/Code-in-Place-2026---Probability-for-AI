# Revision proposal for the fourth version of the data collection plan

Written by the AI (Claude Fable 5.2, the main conversation, effort max) on 2026-12-10, at the student's order of 2026-12-10 19:35:57 +0800 (log entry 125): “Only when the sub-agent finishes. Write it down as a revision proposal, not as a fifth version.”

**What this file is.** A list of revisions that I propose for the text `Data collection plan, fourth version, proposed 2026-12-10.md`, which Gemini 4 Neon in Antigravity wrote. It is not a plan and not a version of the plan. It has no version number, it replaces neither the third nor the fourth version, and it changes no file. Until the student approves another text, the third version (approved 2026-12-07) is the plan in force. Nothing of either plan is carried out; the student's order of 2026-12-07 21:40:16 +0800 (“Don't start implementation yet.”) stands.

**The files it refers to, in the state they had when this file was written.**

| File (in this folder) | Lines | Bytes | SHA-256 | File time |
| :- | :- | :- | :- | :- |
| `Data collection plan, fourth version, proposed 2026-12-10.md` | 373 | 67,283 | 4732a67f3f3f390ac1cbf3c441bf20924a7489baaa436fa39f8e9ac9dd117956 | 2026-12-10 18:32:32 +0800 |
| `Data collection plan, third version, approved 2026-12-07.md` | 481 | 72,763 | 189736d11e1bab85d8dfca3f5e61fb2691eb947608be5c42b19a509c99dfe9c2 | 2026-12-07 21:45:33 +0800 |
| `Inventory of differences between the third and the fourth version, written by a helper agent 2026-12-10.md` | 682 | 133,714 | 5b1e7fda6f9ec12d9b954b4346263e7eaa710104335aea0905648d93d3193c9f | a copy, unchanged, of the helper's file |

**How places are named.** `[4th 30]` is line 30 of the fourth version; `[3rd 246]` is line 246 of the third version. Text in straight double quotes right after such a mark is copied from that line, with the markdown marks (asterisks, backticks) left out. Curly quotes hold the student's exact words.

**How a revision is written.** Each has an identifier (a letter for its section and a number), a kind, the place, what stands there, the change I propose, and why. Where the decision is the student's, the options are listed with what each does; "my pick" is my judgement and decides nothing. The kinds:

- **error**: the text contradicts a decision of the student, itself, or a fact that was checked.
- **gap**: a rule or a decision of the third version is missing, and nothing says that it still holds.
- **unclear**: the wording can be read in more than one way, or a term is used without a definition.
- **choice**: the student's decision; options are offered.

**Where the findings come from.** My audit of the fourth version (log entries 118 to 122), my second reading of it (log entry 126), and the inventory of a helper agent that compared the two versions line by line (helper `many-files-reader`, model `claude-sonnet-5-5`, effort `max`; copied from the record of helper calls, run `a6a93e29d3e773c54`, called 2026-12-10 18:45:11 +0800, stopped 19:56:09 +0800). What I checked of the inventory, and what I did not, stands in section J. A revision marked **new** is in none of those log entries: I found it while writing this file.

**Words used here.** "Same-month pass" is the fourth version's Tier 1 (the price range of a month explained by measures that cover that month). "Buy-sell pass" is its Tier 2 (the price range of a sell month, 1 to 60 months after a buy month, predicted from measures whose period ended by the buy month). "Cutoff" is the last month of a training set: 2018-12 or 2022-12. "Spreads between companies" is the unit of the power figures: the standard deviation of the per-company gains. Numbers from simulations are labelled SIMULATED; they describe made-up data and depend on how the simulation was set up.

---

## Summary

**What is in this file.** 60 proposed revisions: 51 with a section of their own (12 in A, 9 in B, 5 in C, 9 in D, 11 in E, 5 in F) and 9 slips in the table of G. Of the 51, by their first kind: 17 errors, 4 gaps, 11 unclear places and 19 choices; one of the errors (A5) also carries a choice, so the student is asked for 20 decisions, which section I lists in one table. Section H says what I checked and found in order. Section J says what was checked, how, and what was not.

**My advice, which is a judgement and decides nothing** (unchanged from log entry 122): the fourth version is not approved as it stands. It holds the student's decisions of 2026-12-10 and several sound corrections (section H). The reasons against approving it unchanged, in the order of their weight as I see it:

1. Under a cutoff its training sets still hold data from after the cutoff: through yearly measures in the same-month pass (A5) and through strata built from facts of 2026 (B4). Two of its four views have no cutoff at all, and one refits past the cutoff (A4, A9). The student's two conditions are conditions on the training set.
2. It lets a program fix which companies are locked away before the student has decided the test share, the way of drawing and the strata (B1, B2, B5).
3. Read by the letter, it ends rules of the third version that protect the student, other parties and the locked test set, because it "supersedes" the third version and does not restate them (C1, C2); and it takes or drops decisions that the third version put before the student at Gate 1 (C3).
4. It lets the window move to December 2026, against the student's words (A1).
5. Several of its numbers and rules do not hold as printed: the placebo copies against its own count of tests (D2), the power figures (D4), the allocation exponent (D5), the size of the first batch in requests (E1), the direction of the receipt ratio (E3), the rhythm of Form 20-F (E7).

**What this file does not do.** It changes no file and starts nothing. Who writes the next plan text from it, and when, is the student's decision.

---

## A. The student's decisions of 2026-12-10: the window and the two cutoffs

The student's words of 2026-12-10 18:34:56 +0800 (log entry 117): “I want to include all months of 2026 except December to augment the test set.” And: “I also want the additional capability to explore two cutoffs for all applicable quadrants: one that excludes all data on 2023 and later years from the training set and another that excludes data from 2019 onward from the training set”.

### A1. The window ends at 2026-11 and does not move

- **Kind:** error.
- **Place:** [4th 8], [4th 30], [4th 123]; compare [4th 52], [4th 312].
- **Stands there:** [4th 30] "advancing to 2026-12 = 972 months after 2026-12-31"; [4th 8] "advancing to 2026-12 = 972 months after 2026-12-31"; [4th 123] "advancing to 2026-12 after month-end".
- **Proposed change:** strike the three clauses. Write instead: the window is 1946-01 to 2026-11 (971 months); December 2026 and every later month are outside it; a later end is a new decision of the student and a new version of the calendar table and of the manifest (F2).
- **Why:** the student said all months of 2026 except December. The fourth version's own calendar table has [4th 52] "one row per calendar month (1946-01 to 2026-11)", and [4th 312] refuses to overwrite that table "once locked at Gate 1". A window that advances cannot be carried out under those two lines.

### A2. Define the four quadrants for each cutoff, and the pairs that cross a cutoff

- **Kind:** unclear.
- **Place:** [4th 49], [4th 59], [4th 61], [4th 70].
- **Stands there:** [4th 49] "over four quadrants". The quadrants are then used ([4th 59] "(Q4 primary)", "(Q3 secondary)"; [4th 61] "(Q2 + Q4;"; [4th 70] "active Quadrant 1") and never listed.
- **Proposed change:** add to section 0.2, for a cutoff month c: Q1(c) is the training-side companies in the months up to c; Q2(c) the test-side companies in the months up to c; Q3(c) the training-side companies in the months after c; Q4(c) the test-side companies in the months after c. A buy-sell pair lies "up to c" when its sell month is c or earlier, and "after c" when its buy month is later than c. A pair with a buy month up to c and a sell month after c lies in neither; it is used neither to fit nor to score under that cutoff. For one company and a distance of h months these are the h buy months from c − h + 1 to c. Because there are two cutoffs, the months 2019-01 to 2022-12 are "after" the cutoff 2018-12 and "up to" the cutoff 2022-12.
- **Why:** the definition exists only in the log (entry 91, which names entry 76). The plan has to be readable without the log, and the student's words “all applicable quadrants” need the quadrants to be defined for each cutoff.

### A3. Which quadrants are scored under each cutoff

- **Kind:** choice.
- **Place:** [4th 59], [4th 61].
- **Stands there:** a model fitted up to a cutoff is scored on [4th 59] "locked_test_company & buy > T_cut (Q4 primary) + train_company & buy > T_cut (Q3 secondary)". The test-side companies in the months up to the cutoff are scored only in View 3, by a model fitted on [4th 61] "all completed eras".
- **Why:** under a cutoff the fourth version scores Q3 and Q4 and never Q2. My reading of “all applicable quadrants”, to correct if wrong: every quadrant is defined by a cutoff, Q1 is what a model is fitted on, and each of Q2, Q3 and Q4 can be scored under each cutoff.
- **Options:** (1) As written: Q3 and Q4. (2) View 1 also scores Q2(c) under each cutoff, with the same frozen model. It needs no new data. Per cutoff it shows what new companies alone cost (Q2: other companies, same months), what new months alone cost (Q3) and what both cost (Q4). Because Q1(c) and Q2(c) share their months, a set of economy-level measures can score well in Q2 by marking the month ([3rd 94]; [4th 250]); so the Q2 score is reported with the correction of [4th 221] or by blocks of months.
- **My pick:** (2).

### A4. Views 3 and 4 have no cutoff: say so, or give them one

- **Kind:** choice.
- **Place:** [4th 61], [4th 62], [4th 177].
- **Stands there:** View 3 is fitted on [4th 61] "all completed eras"; View 4 on [4th 62] "train_company outside each held-out multi-year block"; the final stage scores [4th 177] "(A1, A2, B, A3) for both Q1_pre_covid and Q1_through_2022".
- **Why:** a model of View 3 or View 4 is fitted on training-side months after 2018-12 and after 2022-12. Neither of the student's two conditions on the training set holds for it. [4th 177] still lists both views "for both" cutoffs, and no line says what a cutoff means for them.
- **Options:** (1) Views 3 and 4 are named "no cutoff", reported apart, and never called a result under a cutoff; [4th 177] is corrected. (2) Each gets a form with a cutoff: View 3 fitted on Q1(c) alone and scored on Q2(c), Q3(c) and Q4(c); View 4 with its held-out blocks taken only from the months up to c. This costs model fits and no data. (3) Both: the forms without a cutoff stay (View 3 without a cutoff is the split by company of the student's first design, [3rd 33]) and the forms with a cutoff are added; every score names which it is.
- **My pick:** (3).

### A5. Under a cutoff, the same-month pass puts business of later months into training rows

- **Kind:** error, with a choice.
- **Place:** [4th 32], [4th 55], [4th 173], [4th 359].
- **Stands there:** [4th 32] "every measure whose validity period covers month t is attached to month t"; the cutoff rule is [4th 55] "sell_month = t + h <= T_cut < buy_month_test"; the loader test refuses [4th 359] "any sell_month > T_cut"; the first tests run [4th 173] "strictly inside Q1_pre_covid (<= 2018-12) first".
- **Why:** a value for a fiscal year from 2018-07 to 2019-06 is attached to the training months 2018-07 to 2018-12 and holds six months of 2019. The cutoff rule and the loader test look at sell months only. So a training set that is meant to end in 2018-12 holds data on 2019, and one that is meant to end in 2022-12 holds data on 2023, against both of the student's conditions and against the plan's own rule [4th 67] "no value inside a closed future time block". The buy-sell pass does not have this fault: its inputs are limited to a period that [4th 33] "ends on or before month t", and the buy month of a training pair lies before its sell month.
- **Options:** (1) Under a cutoff c, a training row of the same-month pass takes only measures whose period ends in c or earlier. Any other is marked missing with a reason of its own (for example `period_ends_after_cutoff`) in the tables of that cutoff, never in the canonical tables; a loader test checks that no training input under c has a period that ends after c. The price: in the last months before c (up to 11 for a yearly measure, up to 2 for a quarterly one) such measures are missing. (2) The same-month pass is fitted and scored only without a cutoff (A4), never under one. (3) As written, with the limit said beside every such score.
- **My pick:** (1).

### A6. What the comparison of the two cutoffs measures; one frozen design under both

- **Kind:** choice.
- **Place:** [4th 59], [4th 65], [4th 337].
- **Stands there:** [4th 59] "directly measures the effect of excluding vs. including 2019–2022"; the first family's design is [4th 65] "completed and frozen first while 2019–2022 remains closed", and the months are then opened [4th 65] "to build Q1_through_2022 models".
- **Why:** the two families then differ in three things at once: the design (the second is designed with 2019 to 2022 in view), 48 more months of data to fit on, and what happened in those months. The difference of their scores cannot be given to one of the three.
- **Options:** (1) As written, with the sentence of [4th 59] corrected: it compares two families that differ in design and in data. (2) In addition, every frozen design of the first family is fitted a second time, unchanged, on the months up to 2022-12. The difference between the two fits of one design is free of design; it still holds "more months" and "these months" together. (3) In addition to (2), a third fit of the same design on a training window of the same length as the first, ending in 2022-12 (so starting 48 months later); it separates "these months" from "more months" as far as a moved window can. Options (2) and (3) cost model fits only.
- **My pick:** (2); (3) can be added at no cost in data.

### A7. The comparison on the shared months exists at 1, 12 and 36 months only

- **Kind:** error.
- **Place:** [4th 9], [4th 59], [4th 177], [4th 337]; compare [4th 54].
- **Stands there:** [4th 177] "head-to-head comparison on 2023-01–2026-11"; the fourth version's own count for that block is [4th 54] "46, 3, 1, 0 back-to-back periods".
- **Proposed change:** wherever the comparison is named, add: it exists for buy months from 2023-01 whose sell month is 2026-11 or earlier. These are 46, 35 and 11 buy months at 1, 12 and 36 months apart and none at 60 months; end to end they are 46, 3 and 1 holding periods. At 36 months the comparison rests on one holding period; at 60 months there is none.
- **Why:** the counts are those of [4th 54], recomputed (section J).

### A8. The order of opening 2019 to 2022 against the freezing of the first family (new)

- **Kind:** choice.
- **Place:** [4th 65], [4th 174], [4th 176].
- **Stands there:** at Gate 2 the student [4th 174] "decides whether to open 2019–2022 in opening_ledger.tsv"; Stage 5, after that gate, will [4th 176] "widen or freeze all candidate models".
- **Why:** if the months are opened at Gate 2, the first family is still widened and selected in Stages 4 and 5 by people and tools that have by then analysed 2019 to 2022 on the training side. Those months are then not new to the development of the first family, and the tag of [4th 64] would be wrong for it.
- **Options:** (1) The first family is frozen, with its hash in the ledger, at the moment the months are opened; whatever is selected or changed for it later is a new model, and its scores say "designed after 2019 to 2022 was opened". Opened at Gate 2, the first family rests on the first batch alone. (2) The months are opened only after the last gate at which the first family is selected; the second family is developed after that, from files already on disk. (3) No development on 2019 to 2022 at all: only frozen designs are fitted under both cutoffs (A6, option 2), by the frozen program, and the months stay closed to analysis until the final test.
- **My pick:** (2); (3) if the student takes option 2 of A6 without a second family.

### A9. View 2 refits past the cutoff: say so in its label, and make its rule on months strict

- **Kind:** error.
- **Place:** [4th 60], [4th 55], [4th 71].
- **Stands there:** [4th 60] "parameters automatically refit on train_company & sell <= t as t advances past T_cut"; the rule for all forward views is [4th 55] "sell_month = t + h <= T_cut < buy_month_test".
- **Proposed change:** (a) The refit for a test buy month t uses pairs whose sell month is earlier than t (`sell < t`), as the strict sign of [4th 55] asks. If the anchor price is the close of the month's last day ([4th 29] leaves this to Gate 1), pairs that end in month t are complete at the buy time; then `sell <= t` can stay, and the text says why. (b) The label of View 2 says: the training set grows past the cutoff month by month; the cutoff fixes the design only. A score of View 2 is not the score of a model trained without data from 2019 on (or from 2023 on). Only View 1 keeps the student's condition through the whole test window.
- **Why:** the student's two conditions are conditions on the training set. If View 2 became the primary view ([4th 71]), the main result would not be a result under those conditions. The student should choose the primary view knowing this.

### A10. "One primary view" has to name the cutoff, the pass, the horizon and the quadrant (new)

- **Kind:** choice.
- **Place:** [4th 71], [4th 346].
- **Stands there:** [4th 71] "the student designates ONE primary locked-test view".
- **Why:** a view is not one number. View 1 alone gives, for one model, a score for each of two cutoffs, each of five passes and distances (same month; 1, 12, 36 and 60 months; none at 60 months under the cutoff 2022-12) and each scored quadrant: up to 18 scores with two quadrants, up to 27 with three (A3, option 2). If only the view is fixed beforehand, the number that is called the result can still be picked afterwards.
- **Proposed change:** at Gate 1 the student names the primary result as one combination of view, cutoff, quadrant, pass and distance, and the rule that picks the model. Everything else is reported and called secondary.

### A11. Long distances rest on few holding periods: say which spread a range uses, and what is reported from one period

- **Kind:** unclear.
- **Place:** [4th 53], [4th 54], [4th 78]; dropped: [3rd 71].
- **Stands there:** [4th 53] "94, 7, 2, 1 back-to-back non-overlapping periods"; [4th 78] "Both are reported for both economy-level and company-level families".
- **Why:** buy months that are 12 or more months from their sell month overlap. End to end the test months hold 94, 7, 2 and 1 holding periods under the first cutoff and 46, 3, 1 and 0 under the second (at 1, 12, 36 and 60 months). From one period no spread across periods can be estimated, and from two or three hardly. The fourth version reports two spreads and does not say which one a range, a verdict or a comparison uses, nor what is reported when one period exists. The training side is thin as well. If prices begin in 2000-01 (an assumption until Stage 1), the months up to 2018-12 hold 18, 6 and 3 holding periods end to end at 12, 36 and 60 months, and the months up to 2022-12 hold 22, 7 and 4. If tagged company facts begin in 2009-01 (an assumption), they hold 9, 3 and 1, and 13, 4 and 2.
- **Proposed change:** (a) restore the rule of the third version in general form: a range uses [3rd 71] "the widest of three spreads" that apply (between companies, across blocks of months, of the placebo gains). (b) A score at a distance with fewer end-to-end holding periods than a threshold that the student sets is reported as a description of those months, with the count of periods beside it, and enters no verdict. With one period no range across periods is given at all.

### A12. The distances of the buy-sell pass

- **Kind:** choice.
- **Place:** [4th 33], [4th 155], [4th 172]; [3rd 246].
- **Stands there:** [4th 33] "h in {1, 12, 36, 60} months".
- **Why:** the student's question names the span from one month to five years. The four distances stood as examples in the option the student chose (log entries 70 and 74, as quoted in log entry 121). The third version left the horizons to the student at Gate 1 ([3rd 246]); the Gate 1 row of the fourth version does not list them ([4th 172]). The counts of A7 and A11 show what the choice costs: under the cutoff 2022-12 the test months hold no buy month at 60 months and one holding period at 36 months.
- **Options:** (1) 1, 12, 36 and 60 months, as written. (2) The same, with 60 months scored under the cutoff 2018-12 only and said to be so. (3) Another set, for example with a distance between 1 and 12 months. The choice belongs in the Gate 1 row (C3).
- **My pick:** (2), because it is what the months allow; which distances matter for the question is the student's to say.

---

## B. The locked test set, the master list and the strata

### B1. The master list is written after the student's decisions at Gate 1, not before

- **Kind:** error.
- **Place:** [4th 51], [4th 170], [4th 172], [4th 312].
- **Stands there:** Stage 1, before Gate 1, will [4th 170] "write immutable entity_master.parquet, calendar_master.parquet, split_manifest.json"; the same files are frozen [4th 312] "once locked at Gate 1"; at Gate 1 the [4th 172] "Student locks: final wording if any edits remain, approved price source(s) per jurisdiction, primary locked-test view under Option 1, daily vs. monthly preference, Gate 1 thresholds of section 3.2, baseline probability model (its story and parameters), and guess before looking".
- **Why:** which data is locked away is one of the student's decisions (the student's first message: “which data to lock away as a test set”). The third version put [3rd 246] "the split (0.2)" before the student at Gate 1 and offered [3rd 62] "Two ways to split, for Gate 1." In the fourth version a program fixes the sides in Stage 1 from a hash, with a test share that no line states, before the student has seen the census; the list of Gate 1 decisions holds nothing on sides, share or strata. "Immutable" in Stage 1 and "locked at Gate 1" also cannot both hold.
- **Proposed change:** Stage 1 writes the table of companies without sides, and a proposal of strata with their sizes. Gate 1 shows both. After the student has set the test share, the way sides are drawn and the strata rule (B2, B5), a segment draws the sides and writes the locked files; from then on they are never overwritten.

### B2. The test share and the way sides are drawn

- **Kind:** choice.
- **Place:** [4th 51]; [3rd 33], [3rd 62], [3rd 381].
- **Stands there:** [4th 51] "ID-hashed deterministic random keys"; the sides are called [4th 51] "stratified inside strata".
- **Why:** a side taken from a hash of the identifier is an independent draw for each company, so the share inside a stratum varies by chance. In a stratum of 60 companies with a test share of 0.20 the number of test-side companies is 12 in expectation, between 7 and 17 from the 5th to the 95th percentile, and 6 or fewer with probability 0.031 (binomial distribution). In the student's design the split rule [3rd 33] "puts companies on sides at random inside strata", which gives exactly 12. The fourth version states no test share; in the third [3rd 381] "the share is the student's decision at Gate 1".
- **Options:** (1) An exact stratified draw: inside each stratum a seeded random order, the first share × size companies (rounded) go to the test side, and the draw is recorded in the table. Companies that join later are drawn among themselves by the same rule, so no existing label changes. (2) The hash, as written: no record of draws is needed; the shares vary as shown. (3) Two steps, as the third version's second way ([3rd 62]): a first part of every stratum goes to the training side for good, the rest is a reserve that is treated like a test set and is split later by a stratified draw, after training-side analysis has shown which list characteristics matter.
- **My pick:** (1), with the share set after the census has shown the sizes of the strata.
- **Also missing in either case:** who sets `master_seed` and where it is recorded; the number of folds K in [4th 51] "train_cv_fold (1..K, for train_company only)".

### B3. Identifiers that are joined or stay unresolved after the sides are drawn

- **Kind:** choice.
- **Place:** [4th 42], [4th 51], [4th 359].
- **Stands there:** adding companies [4th 51] "never changes any existing company's side or fold".
- **Why:** two cases have no rule. (a) A later resolution joins an identifier of the training side and one of the test side into one company; the values of the training-side part have been analysed by then. (b) A symbol cannot be assigned to a company; treated as a company of its own, two symbols of one issuer can land on opposite sides.
- **Options for (a):** (1) the joined company leaves the test set for good and is counted in a report; whether it is used for training is the student's decision. (2) It stays on the test side and its scores are reported apart as partly seen. **For (b):** unresolved symbols stay out of both sides until they are resolved, and their number is reported per stratum.
- **My pick:** (1) for (a).

### B4. A stratum that enters a model must not hold facts from after the cutoff

- **Kind:** error.
- **Place:** [4th 69], [4th 151], [4th 185], [4th 186], [4th 189], [4th 238], [4th 359].
- **Stands there:** the two list attributes of [4th 69] are "strictly forbidden as model input features"; the strata are built from, among others, [4th 186] "active_or_delisted (active vs. delisted)" and from completeness, measured as [4th 151] "present in at least 90% of fiscal years"; a family of the class Mixed is [4th 238] "retained with stratum/jurisdiction interaction".
- **Why:** the status active or delisted is the status in 2026; completeness is counted over all fiscal years, also those after the cutoff; the size class is that of today's lists. A model that takes the stratum as an input ([4th 238]) takes these facts, among them whether the company was still listed in 2026, into a fit that is meant to end in 2018-12 or 2022-12. [4th 69] forbids exactly this for the two attributes it names.
- **Proposed change:** two kinds of strata. A sampling stratum, used for the draw, the weights and the survivorship reports, may use any list fact. A stratum that enters a model as an input is computed from facts up to the cutoff only: exchange group, period of first listing, completeness over the fiscal years that end in the cutoff month or earlier, size as of the cutoff where a source gives it. The loader test of [4th 359] also refuses the sampling stratum as an input.
- **A limit to state:** the first batch takes more companies from the stratum that is very complete up to 2025. The weights undo that for weighted numbers only.

### B5. The strata rule: exact wording and the smallest size

- **Kind:** choice, with errors of wording.
- **Place:** [4th 170], [4th 183], [4th 184], [4th 189], [4th 190]; [3rd 258].
- **Stands there:** a stratum is split [4th 190] "only if every resulting child stratum has at least MIN_STRATUM_POPULATION = 60 companies", with the reason [4th 190] "(so both training and locked test sides stay populated)", and the rule yields [4th 190] "roughly 10 to 18 strata"; its name is [4th 183] "Deterministic 7-dimension collapsing rule".
- **Why:** (a) The rule is not exact. It does not say whether a split is dropped as a whole when one part is too small or whether only the small parts are merged, nor whether the next attribute is tried on a stratum that the current one could not split. Two programs written from this text can build different strata. (b) With 60 companies and a test share p, a stratum holds 60 × p test-side companies: 6, 12, 15, 18 and 30 at p = 0.10, 0.20, 0.25, 0.30 and 0.50. The plan's own least number for a sampled stratum is 30 ([4th 152]). For 30 test-side companies a stratum needs 300, 150, 120, 100 and 60 companies. (c) How many strata the rule yields cannot be known before the census. (d) Lines 184 to 189 list six attributes, not seven; the third version had seven, among them [3rd 258] "home economy group".
- **Options:** (1) The smallest size is 30 divided by the smaller of the test share and the training share, rounded up, set once the share is set. (2) 60 stays, and the plan says that a statement about one stratum on the test side is made only where that stratum holds at least 30 test-side companies; elsewhere only pooled statements are made. (3) Another rule of the student.
- **My pick:** (1).
- **Proposed change in every case:** write the rule as steps (the attributes in their fixed order; what happens to a part that is too small; what happens to a stratum that an attribute cannot split) and test it on made-up lists; replace "roughly 10 to 18 strata" by "the number is counted in Stage 1"; write six for seven, or restore the seventh attribute.

### B6. The tag `new_to_development` promises more than a procedure can keep

- **Kind:** choice.
- **Place:** [4th 64], [4th 65]; dropped: [3rd 447].
- **Stands there:** the tag marks [4th 64] "(companies and months excluded from feature selection and model design)".
- **Why:** programs can keep months closed. But the student and the AI tools that design models in 2026 know what happened from 2019 on, and the research that names the measure families was written with that knowledge. The third version said so for indexes and research: [3rd 447] "Market indexes and published research rest on prices of all companies, also of the test side." The fourth version dropped the sentence.
- **Options:** (1) The tag is defined narrowly: no value of these companies or months was read in this project's selection or design. Beside every such score stands the limit: the designers and the research knew the period. The sentence of [3rd 447] is restored. (2) In addition, the family trained up to 2018-12 uses only measure families and forms named in research published by 2018-12; that needs dated sources in the register. (3) In addition, measures are selected by a program rule fixed beforehand (the ladder of [4th 249]), with no judgement after the freeze.
- **My pick:** (1) and (3).

### B7. The monthly average of View 3: over which companies (new)

- **Kind:** unclear.
- **Place:** [4th 61], [4th 70].
- **Stands there:** [4th 61] "excess envelope relative to monthly market/jurisdiction average".
- **Why:** no line says which companies the average of a month is taken over. If it holds test-side companies, their values are analysed before the test is ordered, and the training targets depend on them. A published index rests on all companies ([3rd 447]).
- **Proposed change:** the average of a month is taken over the training-side companies of that month (and jurisdiction), also when it is subtracted for a test-side company, as [4th 70] rules for reference groups. A published index is used only if the student allows it, with the limit stated.

### B8. Closed months are in the raw files from the first batch on (new)

- **Kind:** unclear.
- **Place:** [4th 70], [4th 173], [4th 175].
- **Stands there:** Stage 4 will [4th 175] "download locked_test_company + 2023-01–2026-11 raw/aligned data strictly as bookkeeping reads".
- **Why:** the line reads as if the months after the cutoffs arrive in Stage 4. A price request for one symbol can return the symbol's whole history; then the files of the training-side companies fetched in Stage 3 already hold the months after both cutoffs. Whether a source lets a request end at a chosen month is not known; Stage 0 can find out.
- **Proposed change:** say that, wherever a source returns whole histories, the months after the cutoff in force are in the raw files from Stage 3 on; that every read of them before they are opened is a bookkeeping read; and that analysis programs read entries only through the loader of [4th 359].

### B9. The test-side sample

- **Kind:** gap.
- **Place:** [4th 175]; [3rd 249], [3rd 262].
- **Stands there:** as in B8. The third version: [3rd 262] "The test side gets a sample by the same design".
- **Why:** the fourth version does not say which test-side companies are downloaded: all of them, or a sample drawn by the same design with recorded draw probabilities. With 25 requests a day all of them cannot be had; without a design the test scores cannot be weighted to the frame.
- **Proposed change:** restore the sentence of [3rd 262]: the test side gets a sample by the same design, drawn by the same program under the same seed rules, downloaded before the final test, and touched by bookkeeping reads only until the student orders the test.

---

## C. What holds where the fourth version is silent

### C1. One sentence on what is in force

- **Kind:** choice.
- **Place:** [4th 3]; pointers into the third version at [4th 99], [4th 100], [4th 106], [4th 232], [4th 271], [4th 299], [4th 348].
- **Stands there:** [4th 3] "It supersedes Data collection plan, third version, approved 2026-12-07.md upon approval"; examples of the pointers: [4th 100] "carried forward unchanged from Version 3", [4th 299] "Preserves Version 3 section 12 verbatim in spirit".
- **Why:** the fourth version has 373 lines against 481. The helper's inventory lists 188 items of the third version that the fourth neither restates nor covers by a pointer, and 56 items that only a pointer sentence covers. If the fourth version "supersedes" the third, then, read by the letter, every rule that it does not restate ends at approval, among them the rules of C2. The seven pointers work only while the third version stays in force for the parts they point to.
- **Options:** (1) One sentence in the head: where this text states a rule, that rule holds; where it is silent, the third version holds; the changes are those of the list "What changed since the third version". The two files are then read together. (2) The fourth version restates every rule and stands alone; the third version becomes history. This is longer, and safer for a reader or a tool that opens one file only. (3) The sentence of (1), and in addition the rules of C2 restated in full, because they protect the student, other parties and the locked test set and should not hang on a pointer.
- **My pick:** (3).

### C2. Rules of the third version that the fourth does not restate

- **Kind:** gap.
- **Place:** the lines of the third version named below; the nearest lines of the fourth version are named where there are any.
- **Proposed change:** restate these in full (options 2 and 3 of C1), or cover them by the sentence of C1 (option 1).

| | The rule (third version) | Nearest in the fourth version |
| :- | :- | :- |
| a | On a defect of the test side that the fixed rules do not cover, [3rd 50] "the work stops and the student decides". | none |
| b | Inside a stage the work stops by itself on a refusal by a host, a term that forbids the step, a failed accuracy filter, a reached budget, or [3rd 204] "a contradiction I cannot reconcile". This carries the student's rule of 2026-12-07 17:16:38 +0800: “pause work and explain what the contradiction is so I can make an informed choice or deferment.” | none |
| c | The student's permission in the student's words ([3rd 41]); the three points where the stricter reading is taken, which [3rd 55] "the student can loosen each" ([3rd 56], [3rd 57], [3rd 58]); the reading [3rd 60] "to correct if wrong"; the definitions of value, list data and availability count ([3rd 34], [3rd 35], [3rd 36]), on which the lock rule rests. | [4th 67] restates the rule and [4th 70] the bookkeeping reads, in other words; [4th 44] uses "list data and availability counts" without the definitions |
| d | No request to Alpha Vantage with the student's key before the student has said that the commercial-use criteria do not apply; [3rd 252] "until then Stage 1 runs on the SEC's lists alone". In Stage 0: [3rd 243] "One test request per key (status only), only for sources whose terms record is written, and none to Tiingo while it is a fallback". | [4th 291] "subject to student confirming non-commercial status" names the condition; no line makes the requests wait |
| e | Keys are read at the moment of a request and never printed or recorded; [3rd 422] "an address that carries a key is recorded with the key replaced". The name and address the student gave for the SEC are [3rd 422] "sent to SEC hosts only" and appear in no tracked file, log entry or index. | [4th 313] "Secrets/ reader (never printed/logged)"; [4th 363] "key-in-URL refusal"; nothing on the SEC declaration |
| f | [3rd 421] "a refusal is recorded and never worked around". [3rd 423] "A bot check or a sign-in is never worked around: the student is told and decides." Sources that only a browser reaches ([3rd 423]). | none |
| g | Pacing per host from the registry; [3rd 421] "one run per host at a time"; the allowance of 25 requests a day counted across runs; [3rd 421] "An answer that reports a used-up allowance is recognised and not stored as data." | [4th 313] "bounded chunked/paced fetcher" |
| h | Deleting raw files is off by default and allowed only for datasets marked read-once, only inside `raw/`, only after the processed table passed its checks; [3rd 420] "No other program deletes anything." The fetch step [3rd 417] "refuses to write raw files for a source of the class no-keep". | none |
| i | Reproduction: [3rd 397] "Someone who clones the repository fetches the files with their own key" and compares counts and hashes; where exact equality cannot be had, [3rd 400] "the comparison uses a stated tolerance"; a difference found by a replay is a warning and [3rd 401] "it never blocks a run"; [3rd 399] "Clock times are never part of compared content."; thresholds and rules are written to a parameters file and [3rd 403] "logged before the numbers they judge are computed". | [4th 299] lists the run record, the keeping classes, the seeded streams, the sorted inputs and the replay; [4th 143] names a parameters file with a hash |
| j | [3rd 419] "No program prints a price provider's value or a series of one security". | [4th 363] "no printed individual price values", as a check only |
| k | The list [3rd 226] "What I am not confident about" (lines 228 to 237 of the third version). | single caveats in [4th 108], [4th 112], [4th 152] |
| l | [3rd 447] "Market indexes and published research rest on prices of all companies, also of the test side." | none |
| m | Who does which work under the delegation rule; [3rd 436] "Every helper report is checked against files before use." | [4th 333] says the pipeline has "zero dependency" on assistant-specific files and that the delegation rule file governs Claude Code sessions |
| n | Existing tools are [3rd 426] "Reused, not rewritten" (`fetch_pages.py`, `find_passages.py`, `check_reference_list.py`, `add_log_entry.py`, `student_messages.py`, `rows_equal_to_best.py`), and [3rd 426] "no earlier file is restored". | [4th 332] and [4th 251] name four of the six; `fetch_pages.py` and `find_passages.py` are not named |
| o | The arguments include [3rd 415] "a dry run that prints the request plan", [3rd 415] "start and end month (refused outside the window)", limits on requests and bytes, and the least free disk. | [4th 363] "byte-cap refusal" |
| p | Before any commit: [3rd 473] "nothing else staged". | [4th 363] has a scan before a commit for keys, home paths and e-mail addresses, and the rule on pushing; it does not ask that nothing else is staged |
| q | The rules are written to the log first, [3rd 477] "so that they are logged before any number is seen". | none in [4th 369] to [4th 373] |
| r | [3rd 166] "Small, interpretable models are preferred when they do as well (cell 46)." and [3rd 166] "Measures are adjusted for changes that are not material, such as accounting rules and reporting currency (cell 40)." (rules of the student's notebook). | none |

### C3. Decisions that the third version put before the student and the fourth version takes itself or leaves out

- **Kind:** gap.
- **Place:** [4th 172]; [3rd 246].
- **Stands there:** the list of [4th 172], quoted in B1.
- **Why:** the student makes the big decisions and is offered options for each (the student's first message: “For each one, offer me options.”). The third version's Gate 1 listed the decisions below; the fourth version's Gate 1 does not, and the text settles several of them itself.
- **Proposed change:** the Gate 1 row lists each of these, and the text says for each that what it states is a proposal until then.

| | The decision | Third version | What the fourth version does |
| :- | :- | :- | :- |
| 1 | Which rows the frame holds | [3rd 246] "the frame (which rows count)"; the frame was [3rd 27] "every stock row of the price source's lists", a reading the student confirmed | changes it to [4th 43] "every deduplicated company listed on the price sources that pass Stage 0 terms-of-use review"; not in the Gate 1 list |
| 2 | The split: test share and way of drawing | [3rd 246] "the split (0.2)" | fixed by a hash in Stage 1 (B1, B2) |
| 3 | Strata and the first allocation | [3rd 246] "strata and the first allocation" | the strata rule is applied in Stage 1 ([4th 170]); the first batch stands among the thresholds ([4th 153]) |
| 4 | Months before 2010 | [3rd 246] "what to do with months before 2010"; [3rd 443] "Options at Gate 1: analyse from 2010 on; use earlier months with the flag and the survivor replay." | takes the second option: [4th 335] "pre-2010 survivorship flagged and quantified by survivor replay" |
| 5 | Measure families and jurisdictions of the pilot, and how they are ranked before values exist | [3rd 246] "measure families and jurisdictions of the pilot"; [3rd 304] "Before values exist (Gate 1): rank by frame entries covered per unit of cost, after the filters." | not in the Gate 1 list; the selection rules of its section 7.5 begin at Gate 2 |
| 6 | Validation by company, by blocks of months, or both | [3rd 246] "validation by company, by blocks of time, or both" | sets both for the same-month pass ([4th 221] "evaluated both by held-out companies") and walk-forward folds for the buy-sell pass ([4th 220]) |
| 7 | Which jurisdiction mapping feeds the entries | [3rd 340] "Which mapping feeds the entries is a documented rule the student chooses at Gate 1." | has the mapping as a test only ([4th 232] "home-vs-listing jurisdiction mapping test") |
| 8 | What is predicted, and at which distances | [3rd 66] "Which function of the month's highest and lowest price is predicted is part of the student's probability model (Gate 1)." | fixes the pairs of logarithms and the four distances ([4th 32], [4th 33]) under the heading [4th 31] "Two-tier targets (Option 3, student decision of 2026-12-10)". Whether that decision of the student covered the exact form and the four distances I cannot tell: the student's words to the other tool are known to me only as its log entries quote them (A12) |
| 9 | Named for Gate 1 elsewhere in the fourth version, missing in its Gate 1 row | | the anchor price ([4th 29] "selected at Gate 1"); the allocation exponent ([4th 194]); set nowhere: the number of folds and the seed ([4th 51]) |
| 10 | Further decisions the text takes | | the rule for a stock delisted before the sell month (E4); the prior scale (D1); the order of exchange rate and deflator ([4th 284] "Fixed order:"); the funding bars (D6) |

### C4. Thresholds that depend on measured spreads cannot be numbers at Gate 1

- **Kind:** error.
- **Place:** [4th 147]; [3rd 208].
- **Stands there:** [4th 147] "Every threshold below is a proposal until the student locks it at Gate 1".
- **Why:** Gate 1 stands before any price value is read. Several thresholds need measured spreads or gains: the smallest gain worth collecting in its form [4th 159] "(a) 5% or 10% of positive-control gain in that stratum", the prior scale (D1), and the composite spread of the allocation, [4th 193] "the median across active non-set-aside measure families of the stratum's per-company excess-gain spread". The third version said: [3rd 208] "Those that depend on measured spreads are computed after the first batch and shown first."
- **Proposed change:** at Gate 1 the student locks the rule for every threshold. A number that depends on measured spreads is computed by that rule after the first batch and shown before any verdict is computed.

### C5. The guess

- **Kind:** choice.
- **Place:** [4th 172], [4th 176], [4th 349].
- **Stands there:** [4th 349] "At Gate 1 (before reading any price values)" the student gives the [4th 349] "guess before looking"; Stage 5 will [4th 176] "record final guesses before opening locked test quadrants".
- **Why:** the course asks for the guess before test data is looked at (the student's first message: “my guess before looking at test data”). The fourth version asks for a guess before any price value at all, and for final guesses later, and does not say which of the two is the guess of the course. For the earlier variant of this project the student said that a guess made without any analysis of data is of very low value (my memory note "Preliminary analysis before any guess", widened on 2026-11-21; I did not read that variant's log again for this file). Whether that holds here is the student's to say.
- **Options:** (1) One guess, after analysis of the training side and before the locked test is opened. (2) Two guesses, both recorded: a first one at Gate 1 and the final one before the test is opened; the report names the final one as the guess of the course. (3) As written.
- **My pick:** (2): it costs nothing and keeps both.

---

## D. Statistics

### D1. The prior scale of the range for a stratum that is not sampled, and the test of that range

- **Kind:** choice.
- **Place:** [4th 230], [4th 231], [4th 361]; [3rd 466].
- **Stands there:** [4th 230] "default tau_prior_scale = 0.05 Score/entry, checked via sensitivity analysis"; the test asks that the range [4th 361] "does not collapse at small tau under unequal SEs".
- **Why:** the scale is set before any data exists, it is not in the table of thresholds, and the check program holds no sensitivity analysis: it runs the scale 0.05 only (its function takes the scale as an argument). How often the 90% range holds the gain of a new stratum depends on the scale against the true spread between strata. SIMULATED (the check program's function `simulate_grid_bayes_unsampled_coverage`, 12 strata, 10,000 simulated draws per case, seed 20261210; the spread of such a share is 0.003; log entries 120 and 123), the share of draws in which the 90% range held the new stratum's gain:

| Prior scale (score per entry) | True spread between strata 0.001 | 0.005 | 0.010 | 0.030 | 0.060 | 0.100 | 0.200 |
| :- | :- | :- | :- | :- | :- | :- | :- |
| 0.01 | not run | 0.961 | 0.850 | 0.708 | 0.659 | not run | not run |
| 0.05 (the default) | 1.000 | 0.988 | 0.937 | 0.890 | 0.884 | 0.855 | 0.778 |
| 0.20 | not run | 0.975 | 0.917 | 0.900 | 0.914 | not run | 0.900 |

  Under the scales 0.01 and 0.05 the range is too wide at the smallest true spreads that were run and overconfident at the larger ones (down to 0.659 and 0.778). Under the scale 0.20 the share lies between 0.900 and 0.975 at the five true spreads that were run.
- **Options:** (1) The scale stays fixed at 0.05, and this table goes into the plan. (2) The scale is a threshold of the student: its rule is set at Gate 1, its number at Gate 2 as a multiple of the measured spread between the sampled strata, and the table is computed again for that rule before the range is used. (3) A rule without a prior, whose multiplier is checked at the actual numbers of strata and companies.
- **My pick:** (2).
- **Proposed change in every case:** the test of [4th 361] names the true spreads it is run at and the share required at each. The third version asked that [3rd 466] "the wider range holds a new stratum in about 90% of cases"; "does not collapse" is passed by any range that is wide enough at one point.

### D2. The number of placebo copies against the number of tests

- **Kind:** choice, with one error of wording.
- **Place:** [4th 83], [4th 152], [4th 156], [4th 157], [4th 190], [4th 271].
- **Stands there:** 2,200 copies give [4th 83] "empirical p-values down to 1/2201 = 0.00045 for BH FDR across 144+ tests"; the control of false discoveries runs [4th 157] "across all (family, stratum, horizon) tests at a gate"; the copies come [4th 156] "with zero power loss".
- **Why:** under that control at 10%, the first-ranked of m tests passes when its p value is 0.10 ÷ m or smaller. With 144 tests that is 0.000694, which 2,200 copies reach (their smallest p value is 0.000454). The fourth version's own numbers give more tests: 16 families ([4th 271]) × 10 to 18 strata ([4th 190]) × 5 passes and distances (same month; 1, 12, 36 and 60 months) = 800 to 1,440 tests, and 2,880 if both cutoffs are tested at one gate. Then the smallest p value of 2,200 copies passes only from rank 4, 7 or 14 on: one strong family cannot be shown unless 3, 6 or 13 other tests are as extreme. For rank 1 to pass, 7,999, 14,399 or 28,799 copies are needed. For 30 companies and a probability of 0.80 (normal approximation), the gain that the first rank finds grows from 0.737 spreads between companies at 144 tests to 0.822, 0.849 and 0.880 at 800, 1,440 and 2,880 tests. The number 144 is derived in neither version.
- **Options:** (1) Copies by formula: at least 10 × m − 1 for the m tests of a gate; this costs computing time and no request. (2) Fewer tests per gate: a small set of primary tests fixed at Gate 1 (for example one test per family, with strata pooled, at one distance), and the rest counted apart as secondary. (3) As written, with the loss stated.
- **My pick:** (2), with the number of tests set at Gate 1 from the counted number of strata, and the formula of (1) applied to that number.
- **Error of wording:** the two-step rule [4th 83] "is strictly conservative". By exact calculation at every attainable p value (2,390 values for a trigger at up to 10 of the first 200 copies) the chance of a p value at or below a level never exceeds the level, and the largest difference is 0.0000000 (log entry 118). The rule is valid; it is not strictly conservative. The −0.000002 of [4th 83] and [4th 156] is the largest difference on that program's grid of levels.

### D3. The name of the first verdict, and the range that the verdicts use

- **Kind:** unclear.
- **Place:** [4th 88], [4th 92]; dropped: [3rd 68], [3rd 70], [3rd 71], [3rd 79].
- **Stands there:** [4th 88] "below_min = (upper_90_bound < placebo_centre + delta_min)"; the first verdict is named [4th 92] "Gain shown & worth collecting".
- **Why:** (a) `upper_90_bound` is defined nowhere in the fourth version. The third version defined the estimated gain ([3rd 68]), the spread of an estimate ([3rd 70]), the range ([3rd 71]) and the probability worth collecting ([3rd 79]); none of the four is restated. (b) The first verdict holds when a gain is shown and the upper end of the range is not below the bar. That shows a gain. It does not show that the gain is large enough: for that the lower end, or the probability of [4th 160], decides. The third version's name was [3rd 87] "gain shown".
- **Proposed change:** restore the four definitions; say which spread the range uses (A11); name the first verdict "gain shown" and leave "worth collecting" to the funding bar of Step D.

### D4. The power figures in the table of thresholds

- **Kind:** error.
- **Place:** [4th 152], [4th 153], [4th 231].
- **Stands there:** [4th 152] "Single-test 5% observed-month power = 0.78 at 0.45 spreads between companies (n = 30), 0.74 spreads for BH rank-1 across 144 tests ((3.197+0.842)^2 / 30 = 16.31 / 30, 2.64x the single-test sample size)"; the stratum of very complete companies is sized 220 in the examples of [4th 152] and [4th 231], while the first batch has [4th 153] "~200 companies very complete".
- **Why:** (a) The printed expression equals 0.544; the 0.74 beside it is its square root (0.737), and no square root is shown. (b) Two footings stand side by side. 0.78 is the power of a one-sided t test for 30 companies at 0.45 spreads (0.777; the normal approximation gives 0.794). 0.74 spreads is the gain found with probability 0.80 by the normal approximation. On one footing (probability 0.80, normal approximation) a single test finds 0.454 spreads and the first rank among 144 tests finds 0.737; by the t test a single test finds 0.465. (c) Two sizes for the same stratum: 220 and about 200 (at a correlation of 0.05 between companies their effective numbers are 18.41 and 18.26).
- **Proposed change:** one footing for both figures, the square root shown, one size.

### D5. The allocation exponent

- **Kind:** error.
- **Place:** [4th 17], [4th 194], [4th 254].
- **Stands there:** [4th 17] "alpha in [0, 0.5]"; [4th 194] "adjustable in [0, 1] at Gate 1; alpha = 0 = equal precision per stratum".
- **Why:** two ranges for one exponent. And the description of the exponent 0 is wrong. With it (and equal cost) a stratum gets companies in proportion to its spread S. The spread of the stratum's estimate, S ÷ √(number of companies), is then in proportion to √S and not equal across strata. Example: spreads 1 and 4 with 100 and 400 companies give 0.1 and 0.2. Equal precision needs companies in proportion to S²: 100 and 1,600 companies give 0.1 and 0.1.
- **Proposed change:** one range; describe the exponent 0 as "the size of the stratum is ignored; companies in proportion to spread ÷ √cost"; define N_h and c_h, which the text uses without a definition; put the exponent into the Gate 1 row (C3).

### D6. The funding bars

- **Kind:** choice.
- **Place:** [4th 160], [4th 254]; [3rd 221].
- **Stands there:** [4th 160] "Calibrated to actual cell cost-to-value ratio rather than fixed 0.90/0.95 bars", then the rule [4th 160] "max(0.50, cost_share_tier)" with the bars 0.60, 0.75 and 0.90.
- **Why:** `cost_share_tier` is defined nowhere. The bars that follow are three fixed numbers by share of the budget, so nothing is calibrated to a ratio of cost to value. They are lower than the third version's ([3rd 221] "0.75 for a cell under 1% of the stage's budget, 0.90 up to 10%, 0.95 above"), and no derivation is given. The third version called its steps a judgement and said that an exchange rate between score and cost from the student would replace them.
- **Options:** (1) The third version's bars. (2) The fourth version's bars. (3) An exchange rate between score and cost, set by the student, from which the bar of each cell is computed (fund when the probability exceeds cost ÷ value). What the choice does: lower bars fund thin strata sooner, and fund more cells that later prove empty.
- **My pick:** (1) until measured costs per cell exist, because the lowering has no derivation; this is a judgement of value and the student's.

### D7. Tests and guards of the third version that the fourth does not restate

- **Kind:** gap.
- **Place:** the lines of the third version named below; nearest in the fourth: [4th 79] to [4th 82], [4th 220], [4th 299], [4th 361].
- **Proposed change:** restate them, or cover them by the sentence of C1.

| | The test or guard (third version) |
| :- | :- |
| a | [3rd 465] "The draw is reproduced from its seed; the weights of a stratum sum to the stratum's size; adding a random step leaves the other streams unchanged." ([4th 299] states the last as a rule, not as a test.) |
| b | The placebo builders: [3rd 467] "copies have the persistence of the original within a stated tolerance and no correlation with it on average; a reassigned copy keeps every series intact". |
| c | On simulated data: [3rd 466] "no-information families rise above their floor in about 5% of cases"; the rule for no gain [3rd 466] "sets aside about 80% of them at the design size". ([4th 361] keeps "planted gain detected" and the false alarms of about 5%.) |
| d | The positive control: [3rd 283] "the test must show its gain". The negative control: [3rd 76] "It is a warning sign only, not a placebo."; if it works, [3rd 312] "suspect a tag of the month before a discovery". ([4th 220] names both controls and gives no rule for what follows.) |
| e | A placebo [3rd 72] "is not chosen from real measures believed to be useless; a belief can be wrong." [3rd 75] "A real series shifted in time is not used for the floor". |
| f | [3rd 81] "Two collections of numbers that must not be mixed." (the placebo gains, and the range of a real family's gain). |
| g | [3rd 284] "Gain by decade (stability)". [3rd 366] "Each verdict is computed for more than one comparable form". |
| h | [3rd 436] "a second derivation by blind-checker (fable, max) where a gate decision rests on a derivation". |

### D8. The distances tested in the first batch

- **Kind:** unclear.
- **Place:** [4th 155], [4th 173], [4th 263].
- **Stands there:** the first batch screens 1, 12 and 36 months, [4th 155] "with 60m included on pre-2019 training windows"; Stage 3 runs [4th 173] "Tier 2 (h in {1, 12, 36, 60}) value tests"; the exploration budget holds [4th 263] "remaining horizons (60m where covered)".
- **Why:** three statements on whether 60 months is tested in the first batch. The number of tests at Gate 2 (D2) depends on it.
- **Proposed change:** one statement, in the table of thresholds.

### D9. The correction by a placebo set: its limit

- **Kind:** unclear.
- **Place:** [4th 12], [4th 221], [4th 250].
- **Stands there:** for the same-month pass, [4th 250] "subtract matched placebo-set Score", which [4th 250] "reduces bloated 1-signal+10-noise win rate from 1.000 to 0.000 across 200 simulated datasets".
- **Why:** I reproduced that check (SIMULATED, 200 datasets: a set of one real and ten no-information series beat the real series alone in 1.000 of datasets by raw score, in 0.000 after the placebo set was taken off, in 0.025 under blocks of months; log entry 118). Its limit: in another simulation a set of 20 no-information series reached, by the median, 68% of the gain that the part shared by all companies in a month gives by itself (SIMULATED, with a new dataset for every draw; log entry 104; log entry 118 states the same share as 0.684). So the correction also takes credit away from a large set of real series.
- **Proposed change:** for sets of economy-level families the result under blocks of months decides in the same-month pass too; the corrected score by company stands beside it.

---

## E. Data rules

### E1. The first batch, counted in requests

- **Kind:** error.
- **Place:** [4th 153], [4th 173], [4th 281]; [3rd 214].
- **Stands there:** [4th 153] "Example under a 750-symbol/month allowance"; section 10 now requires to [4th 281] "Read explicit split events (SPLITS endpoint".
- **Why:** the 750 of the third version were [3rd 214] "30 days of 25 requests", with one request per symbol. The parts of the example add up to 730 companies (200 + 12 × 30 + 5 × 30 + 20). Split events need a request of their own: Alpha Vantage's split function takes one symbol per request (its documentation page, fetched without a key on 2026-12-10 18:51:47 +0800; log entry 123). With two requests per company the example needs 1,460 requests, which is 59 days at 25 a day. With a third request for the dividend function it needs 2,190 requests, 88 days. A company with several symbols needs more. In 30 days the allowance covers 375 companies at two requests each and 250 at three.
- **Proposed change:** the batch is stated as companies × symbols per company × requests per symbol against requests per day; Gate 1 shows the trade between days and companies. Whether the dividend column of the monthly series makes the dividend request unnecessary is tested in Stage 0 (E8).

### E2. "20 for repeats"

- **Kind:** choice.
- **Place:** [4th 15], [4th 153]; [3rd 214], [3rd 260]; [3rd 58], [3rd 128].
- **Stands there:** [4th 153] "20 companies reserved for cross-source accuracy checks".
- **Why:** the third version did not define its [3rd 214] "20 for repeats". The session record of 2026-12-07 shows them as 20 of the 750 requests kept for repeats, which I read as requests held back to repeat a request that failed (log entry 120). The fourth version makes them 20 companies for a comparison between two sources. That is a new rule. It needs a second price source, and the terms of both sources must allow the comparison. No such pair is known: Tiingo's terms, as read on 2026-12-07, list it as prohibited ([3rd 128] "using the data to confirm another price dataset is listed as prohibited").
- **Options:** (1) 20 requests in reserve for repeats. (2) 20 companies for a comparison between sources, once two sources whose terms allow it are named; on the test side such a check counts as a quality check [3rd 58] "only when it reports pass or fail against a tolerance fixed beforehand".
- **My pick:** (1) now; (2) when such a pair of sources exists.

### E3. Depositary receipts: define the ratio and write the formula

- **Kind:** error.
- **Place:** [4th 282].
- **Stands there:** [4th 282] "multiplying ADR prices by the documented ADR-to-ordinary-share conversion ratio".
- **Why:** the direction of the ratio is not stated. If one receipt stands for r ordinary shares, the price of one ordinary share is the receipt's price divided by r, and the market value is (receipt price ÷ r) × ordinary shares outstanding. Multiplying by r instead is wrong by the factor r². A made-up example: 50 per receipt, r = 10 and 1,000,000,000 ordinary shares give an ordinary price of 5 and a market value of 5,000,000,000; the wrong direction gives 500,000,000,000, which is 100 times too much. The check of the same line ([4th 282] "flag jumps > 5x") finds changes over time and not a constant factor.
- **Proposed change:** define r where the ratio is first named and write the formula; add a test with a made-up receipt, labelled simulated.

### E4. A stock that is delisted before the sell month

- **Kind:** choice.
- **Place:** [4th 35], [4th 39].
- **Stands there:** such a target is [4th 39] "handled by a pre-registered delisting/terminal-return rule, never silently dropped"; missing values are [4th 35] "never imputed in canonical tables".
- **Why:** the rule is announced and not given. A terminal return puts a value where none was observed, which is an imputation; the student decided that what is missing or cannot be calculated is marked, and [4th 35] says the same.
- **Options:** (1) Such pairs are left out of the score, and their share is reported per stratum, distance, cutoff and view. Nothing is imputed. The score then describes stocks that lasted the holding time, and the share says how many did not. (2) Delisting is an outcome of its own: the model gives a probability of delisting within the holding time and a density for the price range of the stocks that last; every pair is scored. This changes the probability model, which is the student's. (3) A terminal value (the last traded price, or a delisting value from a source) as a variant under `model_preprocessed/`, never in the canonical tables; it needs a source for that value.
- **My pick:** (1) as the base; (2) added if the share is large.

### E5. Split adjustment under a cutoff, and the price basis of market value

- **Kind:** unclear. The reasoning is mine and no second person or helper has checked it.
- **Place:** [4th 29], [4th 281], [4th 282].
- **Stands there:** [4th 281] "apply cumulative split factors uniformly to open, high, low, close"; market value is computed by [4th 282] "summing price_class * shares_class".
- **Why:** a cumulative factor that holds splits made after the cutoff changes the level of the adjusted prices of training months. A ratio of two adjusted prices, such as the targets of [4th 32] and [4th 33], does not change. An input does change if it is built from an adjusted price level, from a number per share, or from a market value computed as an adjusted price times the shares as reported at the time: it carries the later split into the training row, and such a market value is also wrong by the split factor. The text does not say which price and which share count make the market value.
- **Proposed change:** the market value of a month is the unadjusted close of that month times the shares outstanding in that month; no input uses an adjusted price level; a test plants a split after the cutoff and requires every training row, inputs and targets, to stay the same.

### E6. The entry and its table

- **Kind:** unclear.
- **Place:** [4th 29], [4th 322].
- **Stands there:** an entry is defined as [4th 29] "holding split-adjusted and raw open, high, low, close, volume"; its table lists [4th 322] "[open, high, low, close, split_factor, dividend_amount, anchor_price, target_status]".
- **Why:** the table has one set of the four prices, without saying which, and no volume. The target status depends on the distance and on the pass, so it belongs to a pair of buy month and distance and not to a month's entry.
- **Proposed change:** name both sets of columns and the volume in the table; move the target status to the aligned tables.

### E7. Form 20-F is an annual report

- **Kind:** error.
- **Place:** [4th 283]; compare [4th 110].
- **Stands there:** [4th 283] "semi-annual 20-F/6-K".
- **Why:** fetched from eCFR on 2026-12-10 (log entry 126, which holds the addresses, sizes and hashes): 17 CFR 249.220f names Form 20-F for registration, for annual and transition reports and for shell company reports, and its paragraph (b), as served that day, says that an annual report on the form is filed within six months after the end of the fiscal year; 17 CFR 240.13a-16, paragraph (b), says that reports on Form 6-K are transmitted promptly after the information is made public by the issuer, by its country or by a foreign exchange. Neither of the two texts names a half-yearly report. I did not fetch the form's own instructions.
- **Proposed change:** "annual reports on Form 20-F; reports on Form 6-K at the rhythm of the issuer's home country or exchange". Rules for half-years apply where half-year statements exist as data; otherwise the measure is yearly.

### E8. Tests of price functions in Stage 0, against "no price values read"

- **Kind:** choice, with an error.
- **Place:** [4th 49], [4th 167], [4th 169], [4th 291]; [3rd 243].
- **Stands there:** the stage table is headed [4th 167] "no price values read in Stages 0–2"; yet [4th 291] "Stage 0 also tests SPLITS/DIVIDENDS, delisted coverage".
- **Why:** a test of those functions asks a provider for data of a real symbol before any side exists, and that symbol's company can later be on the test side. The third version allowed one test request per key, for the status only ([3rd 243], quoted in C2, row d).
- **Options:** (1) A test reads the status of the answer, the names of its fields and the number of its rows; no value is printed or stored. (2) A test uses a symbol that can never be in the frame, for example an exchange-traded fund: the frame holds companies and their stocks ([4th 42], [4th 43]).
- **My pick:** (2) together with (1).
- **In every case:** no request with the student's key goes to Alpha Vantage before the student's word on the commercial-use criteria (C2, row d).

### E9. Sources that are "approved" before the gate that approves them

- **Kind:** error.
- **Place:** [4th 170], [4th 172].
- **Stands there:** Stage 1 fetches listing files [4th 170] "from every Stage 0 approved price source"; the student approves [4th 172] "approved price source(s) per jurisdiction" at Gate 1, after Stage 1.
- **Why:** no line says who approves a source in Stage 0.
- **Proposed change:** Stage 1 fetches list files only from sources whose terms reading the student has confirmed for list data; every other source waits for Gate 1.

### E10. `terms-review` as a segment of the program

- **Kind:** unclear.
- **Place:** [4th 169], [4th 315]; [3rd 243].
- **Stands there:** [4th 169] "terms-review" stands in the column of segments that the script runs.
- **Why:** what a provider's terms allow is a reading and a judgement, not a step that parameters describe. A program can fetch the terms documents, record their hashes and refuse a source that has no terms record. Under the third version every terms document is saved as text and read by the helper for one long document against stated criteria, and my first readings are checked against that ([3rd 243]); which price source is used is the student's decision at Gate 1 ([3rd 246]).
- **Proposed change:** name the segment for what the program does (fetch the terms documents; check that every source has a terms record) and say who reads the terms and who confirms the reading.

### E11. "Verified facts" in the heading of section 1

- **Kind:** unclear.
- **Place:** [4th 104], [4th 106]; [3rd 123], [3rd 150].
- **Stands there:** [4th 104] "Evidence so far (verified facts carried forward)"; the same facts [4th 106] "will be re-verified with recorded fetch hashes in Stage 0".
- **Why:** the third version called its readings of terms [3rd 123] "first readings by me", made without fetch records, and marked other items as [3rd 150] "From my own knowledge, not checked in this session".
- **Proposed change:** "facts and first readings carried forward; each keeps the status the third version gave it until Stage 0 has fetched it with a record".

---

## F. The pipeline and its records

### F1. Who may pass `--overwrite`, and what happens to what is replaced

- **Kind:** choice.
- **Place:** [4th 311], [4th 312].
- **Stands there:** the flag [4th 311] "regenerates and replaces outputs".
- **Why:** the text does not say who may pass the flag, nor what happens to a replaced raw file whose hash a line of the download index holds. For the earlier variant of this project the student ruled that a program asks before earlier output gets other content, that no answer means no, and that the AI never types the yes for the student (my memory note of 2026-11-22; whether the rule holds here is the student's to say).
- **Options:** (1) With `--overwrite` the program asks for a typed yes for every target that exists, and the AI asks the student in chat first; the old line of the index stays, and a new line says what replaced the file. (2) As written: the flag alone is enough.
- **My pick:** (1).

### F2. A further cutoff or view needs a new manifest, and the manifest may not be overwritten

- **Kind:** error.
- **Place:** [4th 55], [4th 312].
- **Stands there:** the flag is refused on [4th 312] "frozen locked-split assignments (entity_master.parquet, calendar_master.parquet, split_manifest.json) once locked at Gate 1".
- **Why:** the student asked for the capability to explore cutoffs. A third cutoff, a further view, or one of the forms of A4 added later changes the manifest, which the lock forbids, and versions side by side are not described.
- **Proposed change:** the manifest holds the cutoffs and the views as data. A new one is added by writing a new numbered version beside the old, at the student's order, with a line in the ledger; no version is ever changed; every score names the version of the manifest it was computed under.

### F3. Names of segments

- **Kind:** error.
- **Place:** [4th 176], [4th 177], [4th 315], [4th 332].
- **Stands there:** the stage table names the segments [4th 176] "analyze-gaps" and [4th 177] "score-locked-test"; the list of segments at [4th 315] has neither, and it has [4th 315] "catalog", which no row of the stage table names.
- **Proposed change:** one list, and every segment in one row of the stage table.

### F4. The flags of the Python interpreter

- **Kind:** error.
- **Place:** [4th 355]; [3rd 462].
- **Stands there:** checks run [4th 355] "under both Python 3.10+ and 3.14 (-B)".
- **Why:** this project runs Python as `-I -B` (the rule file `.claude/rules/Delegation of work.md`, section 7, item 8; [3rd 462] "under Python 3.14.10 (-I -B)"). The flag `-I` keeps the user's own packages and environment variables out of a run, which reproduction needs.
- **Proposed change:** `-I -B`.

### F5. "10 assertions"

- **Kind:** error.
- **Place:** [4th 357].
- **Stands there:** the self-test [4th 357] "passes all 10 assertions".
- **Why:** the check program holds 11 assert statements (counted on 2026-12-10 with `grep -c`), and 13 are executed in a run (log entry 120).
- **Proposed change:** the number that the program counts and prints itself.

---

## G. Slips of wording, numbers and pointers

Each is an error or an unclear place and needs no decision of the student.

| | Place | Stands there | Proposed change |
| :- | :- | :- | :- |
| G1 | [4th 15], [4th 16], [4th 84], [4th 153] | [4th 15] "(3.4, 11.2)"; [4th 16] "Placebo copies (3.4)"; [4th 84] "(options in 3.4)"; [4th 153] "(section 11)" | The fourth version has the sections 3.1 and 3.2 only; its section 11 has no parts and nothing on what a larger allowance changes. Write 3.2 for 3.4; restore the table of the third version's section 11.2 (the lines after [3rd 376]) or strike the two pointers to it. |
| G2 | [4th 47], [4th 49] | [4th 47] "Common Locked Core"; [4th 49] "Common-Locked-Core Split Manifest" | The term is defined nowhere. Define it (A2 gives the quadrants) or strike it. |
| G3 | [4th 83] | [4th 83] "recovers 99.7%–100% of uniform-2,200 power" | The saved output of the check program has 0.9966 and 0.9967 against 0.9967 for triggers at up to 5 and up to 10 copies: 99.99% and 100%. With a trigger at 0 copies it has 0.5476 against 0.9967. Write the numbers. |
| G4 | [4th 299] | [4th 299] "Preserves Version 3 section 12 verbatim in spirit" | A text is kept in its words or in its meaning, not both. Say which rules are kept (C2, row i). |
| G5 | [4th 17], [4th 249] | [4th 17] "(< 1,000 rows)" for the ladder; [4th 249] "<= 200 sets" | One bound for the ladder: 200 sets. The 1,000 rows are the limit of the program that reads the table. |
| G6 | [4th 17], [4th 244] | [4th 17] "the three overlapping Gate 2 rules"; [4th 244] "the three unintegrated rules of Version 3" | The third version's section 7.5 has four points ([3rd 304], [3rd 305], [3rd 306], [3rd 307]), the first of them for Gate 1. Say which three are meant. |
| G7 | [4th 14], [4th 17], [4th 183], [4th 231] | [4th 183] "Version 3's 1,700-cell ambiguity"; [4th 14] "fragile fixed multiplier / oracle normal interval"; [4th 231] "fixed DerSimonian-Laird multiplier"; [4th 17] "longevity-weighted entries / cost" | These describe the third version in words and numbers that its text does not hold (none of 1,700, multiplier, oracle, DerSimonian, longevity occurs in it). Name the log entry each comes from, or strike the description. |
| G8 | [4th 16], [4th 86], [4th 143], [4th 149], [4th 151], [4th 152], [4th 161], [4th 170], [4th 220], [4th 230], [4th 262], [4th 265], [4th 277] | Used without a definition: [4th 16] "X1 == 0"; [4th 86] "Finding 3's overlap bug"; [4th 152] "Critical caveat (Finding 5)"; [4th 277] "9-field unit record"; [4th 170] "survivorship gauge"; [4th 151] "anchor items"; [4th 143] "positive control"; [4th 220] "Negative control"; [4th 230] "tau^2 + s_h^2"; [4th 265] "Gate 3+"; [4th 262] "UCB exploration"; [4th 149] "plan_check_1..3"; [4th 161] "meets its minimum" (new) | Define each where it is first used, or point to the line of the third version that defines it (for example the survivorship gauge in [3rd 244]). Name the options that were not chosen beside "Option 3" ([4th 31]), "Option B" ([4th 33]) and "Option 1" ([4th 49]), or the log entries that hold them. |
| G9 | [4th 39] | [4th 39] "e.g., 2028+" (new) | The first sell month past the window is 2026-12; an example that begins at 2028 can be read as if 2027 were inside. |

---

## H. What I checked in the fourth version and found in order

So that the list above is not read as the whole picture (log entry 118):

1. The student's decisions of 2026-12-10 that the log records are in the text: two passes that are reported apart; inputs of the buy-sell pass limited to periods that ended by the buy month; scoring of prediction accuracy and no buy-sell strategies; a master list; two cutoffs; the months of 2026 (apart from A1); missing and incalculable values marked and not imputed; the further exchanges permitted, each after its terms are read; one script whose segments run alone, which keeps existing data unless a flag says otherwise.
2. The counts of the calendar in [4th 30], [4th 53] and [4th 54] are right (recomputed).
3. The check program reproduces its saved output byte for byte under Python 3.14.10 and 3.10.12.
4. All seven corrections of my earlier counter-audit (log entries 104 to 106) are taken in.
5. The two-step rule for placebo copies is valid at every attainable p value (D2).
6. The check of the placebo-set correction reproduces (D9).

---

## I. The student's choices in one list

Each choice can be answered by its identifier and the number of an option. For a choice marked "Gate 1" the plan text only has to list it as open (in the row of Gate 1) before the text is approved; the decision itself can wait for the numbers of the census. The picks are my judgement.

| Choice | The decision | Options, in short | My pick | Needed |
| :- | :- | :- | :- | :- |
| C1 | What is in force where the fourth version is silent | (1) one sentence: the third version holds there; (2) the fourth restates everything; (3) the sentence, and the rules of C2 restated | (3) | before a text is approved |
| A3 | Quadrants scored under each cutoff | (1) Q3 and Q4; (2) also Q2 | (2) | Gate 1 |
| A4 | Views 3 and 4 | (1) named "no cutoff"; (2) forms with a cutoff; (3) both | (3) | Gate 1 |
| A5 | Same-month pass under a cutoff | (1) only measures whose period ends by the cutoff; (2) no same-month pass under a cutoff; (3) as written, limit stated | (1) | Gate 1 |
| A6 | One frozen design under both cutoffs | (1) no; (2) yes; (3) yes, and a moved window of equal length | (2) | Gate 1 |
| A8 | When 2019 to 2022 is opened | (1) at Gate 2, first family frozen then; (2) after the first family's last selection; (3) never for development | (2) | Gate 1 |
| A10 | The primary result | one combination of view, cutoff, quadrant, pass and distance, and the rule that picks the model | none: the student's | Gate 1 |
| A12 | Distances of the buy-sell pass | (1) 1, 12, 36, 60 months; (2) the same, 60 months under the first cutoff only; (3) another set | (2) | Gate 1 |
| B2 | Test share and way of drawing sides | (1) exact stratified draw, recorded; (2) hash; (3) two steps with a reserve; the share itself | (1); share after the census | Gate 1 |
| B3 | A company joined from both sides after the draw | (1) leaves the test set; (2) stays, reported apart | (1) | Gate 1 |
| B5 | Smallest size of a stratum | (1) 30 ÷ the smaller share; (2) 60, with statements per stratum only from 30 test-side companies; (3) another rule | (1) | Gate 1 |
| B6 | The tag for months and companies new to development | (1) narrow definition with the limit stated; (2) also research published by 2018-12 only; (3) also selection by a fixed program rule | (1) and (3) | Gate 1 |
| C5 | The guess | (1) one, after training-side analysis; (2) two, the final one counts; (3) as written | (2) | Gate 1 at the latest |
| D1 | Prior scale of the range for a stratum not sampled | (1) fixed 0.05; (2) rule at Gate 1, number at Gate 2 from measured spreads; (3) a rule without a prior | (2) | Gate 1 |
| D2 | Placebo copies against tests | (1) copies by formula; (2) fewer primary tests per gate; (3) as written, loss stated | (2), with the formula | Gate 1 |
| D6 | Funding bars | (1) the third version's; (2) the fourth version's; (3) an exchange rate between score and cost | (1) for now | Gate 1 |
| E2 | The 20 of the first batch | (1) requests in reserve; (2) companies for a comparison of sources | (1) | Gate 1 |
| E4 | A stock delisted before the sell month | (1) left out, share reported; (2) an outcome of its own; (3) a terminal value as a variant | (1); (2) if the share is large | Gate 1 |
| E8 | Tests of price functions in Stage 0 | (1) status, field names and row counts only; (2) a symbol outside the frame | (2) with (1) | before Stage 0 |
| F1 | The flag `--overwrite` | (1) a typed yes for each existing target; (2) the flag alone | (1) | before Stage 0 |

The decisions of C3 that have no revision of their own (the frame, the months before 2010, the pilot's families and jurisdictions, validation by company or by blocks of months, the jurisdiction mapping, the anchor price, the allocation exponent, the number of folds, the order of exchange rate and deflator) belong in the row of Gate 1 as well.

---

## J. What was checked, how, and what was not

1. **The two plan files.** Their sizes and hashes were read with `wc` and `sha256sum` on 2026-12-10 at 20:05:27 +0800 and again, after the sections A to J of this file were written, at 20:28:57 +0800 (the clock was read by `date` in the same command each time); both times they equal the table at the head. I read the fourth version in full for the audit and again in full for this file.
2. **The helper's inventory.** A program of mine (typed on the command line; no file is left) read its tables: 188, 56, 119, 35 and 93 rows in its parts A, B, C, D and E. It compared 851 quoted pieces with the lines that the inventory cites (256 in A, 126 in B, 311 in C, 52 in D, 106 in E): all stand on the cited lines of the cited file, 848 as written and 3 once italic marks were removed. It searched the fourth version for the 455 search words of part A: none occurs there. The helper's own check counts 902 quoted pieces in the tables; my program read the cells that hold the items and the wordings, so the 51 pieces in cells of remarks, and the 25 in the notes, were not checked by me.
3. **The rules that this file calls missing** (C2, C3, D7). Beyond point 2, I searched the fourth version for 65 key words and phrases of those rules (for example "defect", "contradiction", "bot check", "sign-in", "SEC hosts", "dry", "clone", "tolerance", "interpretable") and read the lines that were found. (Corrected on 2026-12-10: this point said 66 when log entry 129 recorded this file. The command, run at 19:58:35 +0800, and its output stand in the record of the session and hold 65 key words; log entry 131.)
4. **Not checked in the inventory:** which part an item is put in (dropped, covered by a pointer, changed) is the helper's reading, and so are its remarks on the nearest line of the fourth version. A check of what the inventory holds cannot show that no item is missing from it. This file uses the inventory for the counts in C1, for G6 to G8 and for rows of C2, C3 and D7, each of which I compared with both plan files myself.
5. **The quotations and line references in this file.** A program (typed on the command line; no file is left) compared every quotation that follows a place mark with the line that the mark names, with asterisks and backticks removed and capitals and spacing ignored: 519 place marks, all inside the files; 221 quoted pieces, all on the line named. For the 153 different line references that carry no quotation the program printed the first 175 characters of the line or more, and I compared each with what this file says about it; for 31 pairs of a line and a word it also reported whether the word stands on the line (29 do; the 2 that do not led to corrections of this file's wording). A reference to a long line whose words lie beyond those 175 characters, and that is neither among the 31 pairs nor quoted elsewhere in this file, was compared only that far. The student's words in curly quotes were compared with the record of the session (`Record tools/student_messages.py check-quotes`: 10 passages, all found in the student's messages). The corrections made to this file after these checks stand in the log entry that records it (129) and in log entry 131, which corrects one of them and names six changes that entry 129 leaves out.
6. **The numbers.** Recomputed on 2026-12-10 by commands typed on the command line (Python 3.14.10 with `-I -B` under a memory cap; scipy for the binomial, normal and noncentral t distributions): the counts of months, buy months and holding periods (A7, A11); the figures of B2 and B5; the figures of D2, D4 and D5; the arithmetic of E1 and E3. Not run again for this file: the simulations and the exact calculation that D1, D2 and D9 cite; their numbers are copied from log entries 104, 118 and 120, and I compared the copies with the text of those entries.
7. **Facts from sources.** The rule texts of E7 were fetched on 2026-12-10 (log entry 126) and the documentation page behind E1 on the same day (log entry 123). The instructions of Form 20-F itself were not fetched. No provider's terms were read anew for this file.
8. **No second, blind derivation** was made for any reasoning here. The reasoning of A5, A8, B4, B7, B8 and E5 is mine alone. The helper `blind-checker` can derive D2, D4, D5 and E5 a second time without seeing these results, if the student wants that.
9. **Assumptions.** That prices begin in 2000-01 and tagged company facts in 2009-01 (A11) is assumed until Stage 1 has counted them.
10. **What the student told the other tool** I know only from the log entries in which that tool quotes it.
11. **A mistake of mine found on the way.** Log entry 121 listed the threshold of an effective number of at least 30 companies as missing from the fourth version. It is there, at [4th 161]. Log entry 127 corrects this; this file does not list it as missing.
12. **Not done.** No plan file, no README and no catalog was changed. The README of this folder does not list this file or the inventory. This file and the inventory are not tracked by git; nothing was committed or pushed. No stage of the plan was started.
