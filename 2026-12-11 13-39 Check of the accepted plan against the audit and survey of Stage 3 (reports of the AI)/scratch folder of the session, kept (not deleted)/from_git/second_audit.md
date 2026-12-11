# Second audit of the revised fourth version of the data collection plan (a report of the AI)

Written by the AI (Claude Fable 5.2, main conversation, effort max) on 2026-12-10. This file was last written at 2026-12-10 23:22:50 +0800 (the time was read from this computer's clock by the command that wrote this line). It answers the student's order of 2026-12-10 21:28:59 +0800 (log entry 138): “The report was revised with your output files given as part of the context. Perform another audit to see if any errors were resolved and to check that all requirements and plans are present and properly specified in the new plan, such that the third version is safe to delete.”

This file is a report of mine. Its results are logged as entry 139 (the findings), entry 140 (corrections of my own mistakes) and entry 141 (my advice on the deletion). It is not a plan and not a version of the plan. It changes no other file, and it is not added to git unless the student orders that by name. Which plan text is approved, and whether the third version is deleted, are the student's decisions. I deleted nothing, and I edited no plan file, no README and no catalog.

After those three entries the student decided choice C1 (log entry 142, message of 2026-12-10 22:45:05 +0800): the fourth version is to stand alone. Section 11 was added after that decision. It says what the revised plan needs in order to be usable alone, and it is logged as entry 143. Sections 0 to 10 are left as they were written before the decision, except where a sentence that begins with "Since then" says otherwise. Section 4.5 was written when the helper's inventory arrived, and with it the items ff to vv of section 11.4 and three further places (no. 33 to 35), which log entry 144 records.

## 0. What was audited, and the words used here

| Short name in this file | File, under `Final Project/AI-designed Investment Models/` | The state that was audited |
| :- | :- | :- |
| the revised plan; its lines are cited as [4th n] | `Data collection plan/Data collection plan, fourth version, proposed 2026-12-10.md` | 715 lines, 137,526 bytes, sha256 2efa18cd42b3c09d2dc5fa9cf2931459278c286b7545bb8c72124354c39f9014, file time 2026-12-10 21:20:56 +0800; not in git |
| the third version; its lines are cited as [3rd n] | `Data collection plan/Data collection plan, third version, approved 2026-12-07.md` | 481 lines, 72,763 bytes, sha256 189736d11e1bab85d8dfca3f5e61fb2691eb947608be5c42b19a509c99dfe9c2; in git since commit 6990397; the working file equals the committed one |
| the check program | `Data collection plan/Checks of the numbers in the plan/plan_check_4_reconciled_checks.py` | 790 lines, 49,028 bytes, sha256 2c96e43f96db9d22bcb8cbc1f5dbb6a00f1e94650401df23bfea520917141622; not in git |
| its saved output | `Data collection plan/Checks of the numbers in the plan/plan_check_4_reconciled_checks, output of the saved program.txt` | 94 lines, 10,380 bytes, sha256 0cc5a4a9bcbf6f8d8a567e418b0e987d838773115c0254dde4f6808fe18c221c; not in git |
| the README of the plan folder | `Data collection plan/README.md` | 57 lines, 9,775 bytes, sha256 e8e6a00413f971168c33d7c7f05af52199a57c7c39a84d3ce199c0a7bbf5ede0; changed, the change is not committed |
| the catalog | `File_and_Folder_Catalog.md` | 115 lines, 18,451 bytes, sha256 47e557b26ec75bd15564d180d880f97239f03d0791b26408ff5660a35983d1df; committed by the student in 2d15096 at 2026-12-10 22:03:04 +0800, while this audit ran |
| my revision proposal | `Data collection plan/Revision proposal for the fourth version, written 2026-12-10.md` | 628 lines, 86,529 bytes, sha256 2039eba12610db48ee02dd49ef98ef88884ee44cd6f27ceb15565bb89565b447; not in git |

"A revision" means one of the 60 numbered proposals (A1 to G9) of my revision proposal. "The other tool" means Gemini 4 Neon in Antigravity, which wrote the fourth version and revised it (its log entries 133 to 137). What the student said to the other tool is known to me only from that tool's log entries.

## 1. The answers in short

1. **Were the errors resolved?** For the most part, yes. Of my 60 revisions, 37 are made in the text, 20 are put to the student as choices with the options that I proposed (the text decides none of them any more), and 3 are made in part (A11, D9, F4). None was refused. The three defects that the other tool reported as mended (its entries 133 to 137) are mended: the names of the priors agree with what the check program computes; the double deflation is gone and two valid chains stand at [4th 502 to 504]; a rule for an exact tie stands at [4th 448] (one point on it is open: no. 5 of section 3). Every number of the revised plan that I computed again agrees with my own calculation, the simulated ones within their simulation error (section 8), with one small exception (no. 27 of section 3).
2. **Are all requirements and plans present and properly specified?** Not yet.
   - Present: every section of the third version has a counterpart; all 18 protective rules that my revision C2 listed stand in the text; every decision of the student that the log records for 2026-12-07 and 2026-12-10 and that concerns the plan stands in it (section 5), with one exception: the student's question itself is not written in the plan (no. 23 of section 3).
   - Absent: 31 items of the third version (section 4). 11 of them are rules, commitments or named steps, 8 are facts read from sources, 5 are records of what the student said or chose, 7 are explanations or evidence.
   - Not properly specified: 32 places (section 3). 10 are errors (a sentence that is wrong, or two places that contradict each other), 13 leave something undecided or undefined, 9 are small.
   - Since then (section 4.5): the helper's inventory led to 17 further absent items and to 3 further places. The totals are 48 absent items (12 needed to carry the plan out, 14 needed to read it truthfully or to decide what it puts to the student, 22 history, evidence or remarks that the plan does not need) and 35 places (10 errors, 14 undecided or undefined, 11 small).
3. **Is the third version safe to delete?** My advice is: not yet (section 7). No text would be lost, because git holds the third version. But the third version is still the approved plan in force, by the revised plan's own first paragraph; two of the three options of choice C1 keep it as the text that holds where the fourth is silent; and the revised plan does not yet stand alone (sections 3 and 4). Since then: the student decided C1 on 2026-12-10 at 22:45:05 +0800 (log entry 142): the fourth version is to stand alone, and it may mark what it took from the third. The advice "not yet" stands, because the revised plan is not yet usable alone and is not yet approved; section 11 says what is needed.

## 2. The 60 revisions and what became of each

"Made" means: the text now says what the revision asked. "Choice" means: the text puts the matter to the student with the options that I proposed. Numbers in the third column are lines of the revised plan. "No." points to section 3.

| Revision | Status | [4th] lines | What remains |
| :- | :- | :- | :- |
| A1 | made | 9, 33, 93 | |
| A2 | made | 107 to 112 | |
| A3 | choice | 137, 664 | |
| A4 | choice | 139, 140, 665 | "all completed eras" has no definition (no. 16) |
| A5 | choice | 45 to 48, 666, 702 | |
| A6 | choice | 142, 667 | |
| A7 | made | 119, 130, 342 | |
| A8 | choice | 143, 339, 341, 668 | |
| A9 | made | 137, 138 | one sentence that came from my own proposal is inexact (no. 10) |
| A10 | choice | 146, 669 | the count "18 to 27" (no. 27) |
| A11 | in part | 131, 155, 308 | Part (b) is made: the student sets a smallest number of end-to-end holding periods, and one period gives no range. Part (a): the widest of three spreads is used for economy-level families and for distances of more than one month, not for company-level families in the same-month pass or at one month. The third version had the rule for economy-level families only ([3rd 71]), so nothing of the third version is lost here. |
| A12 | choice | 50 to 53, 670 | |
| B1 | made | 11, 91, 335, 337 | |
| B2 | choice | 99 to 102, 671 | no. 4, no. 22 |
| B3 | choice | 104, 105, 672 | no. 3 |
| B4 | made | 351 to 353, 436, 702 | detail (no. 29) |
| B5 | choice | 366 to 380, 673 | no. 4 |
| B6 | choice | 144, 674 | |
| B7 | made | 86, 139 | the permission it needs is not in the checklist (no. 21) |
| B8 | made | 145, 338 | |
| B9 | made | 340, 385 | |
| C1 | choice | 5, 652 | decides whether the third version can go (section 7) |
| C2 | made, all 18 rows | a: 81, 289; b: 258, 289; c: 64 to 70, 72, 84 to 89; d: 334; e, f: 599; g: 598; h: 597; i: 558 to 569; j: 596; k: 312 to 324; l: 139, 144, 324, 639; m: 626; n: 602 to 610; o: 586; p: 705; q: 711; r: 256 | row d is loosened and ambiguous (no. 17) |
| C3 | made, all 10 rows | 337 | the allocation of the first batch across strata is not named as a decision in those words; the example mix stands at [4th 299] |
| C4 | made | 287, 293, 339 | |
| C5 | choice | 337, 341, 675 | |
| D1 | choice, changed | 306, 426, 676, 696 | no. 6, no. 14 |
| D2 | choice | 166 to 170, 303, 677 | no. 2, no. 13; the count 2,201 is right and my 2,390 was wrong (section 9) |
| D3 | made | 172 to 184 | |
| D4 | made | 19, 298, 299 | no. 18 |
| D5 | made | 386 to 391, 678 | the exponent is now a choice of the student at Gate 1 (an addition of the other tool) |
| D6 | choice | 307, 679 | no. 28 |
| D7 | made, all 8 rows | 156 to 164, 323, 418 to 420, 625, 692 to 696 | row h (no. 28) |
| D8 | made | 300 | |
| D9 | in part | 16, 445, 446 | no. 1 |
| E1 | made | 299, 544 to 546 | |
| E2 | choice | 299, 680 | |
| E3 | made | 507 to 509, 699 | |
| E4 | choice | 57 to 60, 681 | no. 15 |
| E5 | made | 506, 700 | the third version's rule on numbers per share is gone (section 4.1, c) |
| E6 | made | 32 | no. 15 |
| E7 | made | 510, 518 | the new sentence on Form 10-Q agrees with the rule as fetched (section 8) |
| E8 | choice | 334, 653 | no. 17 |
| E9 | made | 335, 537, 714 | |
| E10 | made | 334, 585 | |
| E11 | made | 208, 210 | |
| F1 | choice | 587 to 589, 654 | |
| F2 | made | 94, 590 | no. 3 |
| F3 | made | 585 and the table of section 4: 15 segment names, the same in both | no. 20 |
| F4 | in part | 688 | no. 30 |
| F5 | made | 690 | verified: 25 checks are executed (section 8) |
| G1 | made in another way | 291, 539 | a section 3.4 now exists, and the table of 11.2 is back |
| G2 | made | 91 | |
| G3 | made | 169 | |
| G4 | made | 558 | |
| G5 | made | 447 | |
| G6 | made | 443 | |
| G7 | made | | the words "1,700", "oracle", "longevity" and "fixed multiplier" stand nowhere in the revised plan |
| G8 | made | 42, 49, 91, 167, 195, 288, 297, 459 | three terms still have no definition (no. 15, 16, 19); two of the options that the student did not choose are described wrongly (no. 8) |
| G9 | made | 55 | |

Counts: 37 made (A1, A2, A7, A9, B1, B4, B7, B8, B9, C2, C3, C4, D3, D4, D5, D7, D8, E1, E3, E5, E6, E7, E9, E10, E11, F2, F3, F5, G1 to G9); 20 choices (A3, A4, A5, A6, A8, A10, A12, B2, B3, B5, B6, C1, C5, D1, D2, D6, E2, E4, E8, F1); 3 in part (A11, D9, F4).

The helper `long-document-reader` graded the same 60 revisions and 36 rows of the three tables (section 8). Its grades: 52 made as proposed, 6 made in another way, 2 partly made, none not made. I took its line numbers after checking its quotations. My grades differ from its in one place: it grades D9 "made in another way", I grade it "in part" because of no. 1.

## 3. Places of the revised plan that are wrong, undecided or undefined (32)

Each point says where it stands, what stands there, why it is a defect, and what would mend it. Where the mending is a decision of the student, I name options and choose none. Since then: section 4.5 adds three places (no. 33 to 35), which makes 35.

### 3.1 Errors (10)

1. **Sets with economy-level families: two places disagree, and nothing decides for company-level sets.** [4th 16] says that where validation by blocks of time is not enabled, "placebo-set subtraction applies". [4th 445] says for the same case that such sets "either still use time-block validation for set selection or use placebo-set subtraction", and names nobody who decides. [4th 446] says that for sets of company-level families the score by held-out companies "is used alongside" the score by blocks of time, and does not say which of the two decides when they disagree, or what is done when blocks of time are not enabled. Mending: one rule in both places, or a choice of the student at Gate 1 with these two options, and one sentence on which score decides for company-level sets.
2. **[4th 303] puts figures into the wrong sentence.** The parenthesis is about the lowest rank that can pass with 2,200 placebo copies (ranks 4, 7 and 14 for 800, 1,440 and 2,880 tests). It then says this raises the gain that the first rank finds with 30 companies "from `0.737` to `0.822, 0.849, 0.880` spreads". Those three figures are what the first rank needs when there are 800, 1,440 and 2,880 tests and enough copies (my calculation: 0.8223, 0.8493, 0.8800). With 2,200 copies the first rank cannot pass at all at those numbers of tests (smallest p value 1 ÷ 2,201 = 0.000454, against 0.10 ÷ 800 = 0.000125). Mending: two sentences, one for each fact.
3. **Files called immutable that the plan itself requires to change.** [4th 91] calls four files "immutable". Of these, `opening_ledger.tsv` is appended to ([4th 95]), and `entity_master.parquet` must change in three cases that the plan states: companies found later are added ([4th 92], [4th 99]); under option 3 of choice B2 the label `reserve` becomes a side ([4th 92], [4th 101]); under option 1 of choice B3 a merged company leaves the test set ([4th 104]). [4th 590] refuses `--overwrite` on `entity_master.parquet` always and gives it no version number, while the manifest and the calendar have numbered versions. So the text does not say how the three allowed changes are written. Mending: say for each file what may never change (the side and the fold of a company that has them) and how an allowed change is written (a new numbered file, or appended rows with a line in the ledger).
4. **[4th 378] promises more than two of the three draw methods give.** The smallest size of a stratum is said to be "guaranteeing at least `30` companies on both the training side and the test side inside every stratum". That holds for the exact draw (choice B2, option 1). Under the draw by hash (option 2) the number of test companies of a stratum is random: the plan's own [4th 100] gives 7 to 17 test companies (5th to 95th percentile) for a stratum of 60 at a test share of 0.20, and a stratum of 150, the smallest size that [4th 378] gives for that share, gets fewer than 30 test companies with a chance of 0.47 (Binomial(150, 0.20), my calculation). Under option 3 it depends on the second draw. Mending: "under option 1 of B2" added to the sentence, or a larger smallest size for options 2 and 3.
5. **The rule for an exact tie names a winner that the selection tool does not name without doubt.** [4th 448] (way a) says that with spread 0 for the best set and for the tied set, the cheaper tied set "wins", and the test of [4th 703] has the tool select `Set_T_tied`. I ran the real tool `Data Downloads/Delegation tools/rows_equal_to_best.py methods --around difference --level 0.5` on a made-up table of three sets (best: difference 0, spread 0, cost 100; tied: difference 0, spread 0, cost 90; far: difference −0.00180, spread 0.00200, cost 40). Its output has three lines that matter: `cheapest_equal_row Set_T_tied`, then `at_the_edge Set_T_tied (equal, margin +0.00000)`, then `cheapest_equal_row_not_at_the_edge Set_A_best`. A tied set passed with spread 0 always lies exactly at the edge. The delegation rule (`.claude/rules/Delegation of work.md`, section 6) does not choose a row at the edge when another equal row is not at the edge; by that rule the dearer set would be taken. The check program's test reads the first of the three lines only. Mending: the plan says which output line decides in this case and why (the differences are exact, so "a further decimal could decide" does not apply; then the tie must be a tie at full precision, not at 5 decimals as [4th 448] has it), or way (b), a tested paired mode, is taken.
6. **The bar of [4th 696] is set by the text and lies inside the noise of the simulation for one of the two rules it judges.** The test requires a coverage of at least 0.88 for the 90% range of a stratum that was not sampled. For the HalfCauchy(0.05) rule at a true spread between strata of 0.030 the check program gets 0.888 (10,000 SIMULATED draws; spread of such a share about 0.003). My own runs (SIMULATED, 20,000 draws, spread about 0.002) give 0.879 on the program's grid and 0.882 on a fine grid. So this test can pass or fail by the seed alone. Whether 0.88 is the right bar for a range called "90%" is also not the text's to set: every threshold is the student's ([4th 293]). Mending: the bar and the number of draws become part of choice D1, and the test compares with the bar minus a stated allowance for simulation noise, or uses enough draws to make the noise small against the margin.
7. **Two attributions to the student that the record does not support.** (a) [4th 302] gives the form "Inside `50%` paired-difference interval" as the "Student's delegation convention". The student's convention is the 50% bound around the best score. Taking paired differences was the AI's choice; the third version said so ([3rd 216]: "Pairing is my choice"). (b) [4th 223] puts Stooq, Finnhub, Nasdaq Data Link and the price ranges in SEC annual reports inside the parenthesis "student decision 2026-12-10". The student's decision (log entry 74) names stock exchanges of advanced economies. Those four were candidates that I named from memory in the third version ([3rd 133]). Mending: the words "Pairing is the AI's choice" back in the row; the four sources outside the parenthesis.
8. **Two options that the student did not choose are described wrongly (a, b), and two citations of log entries are wrong (c, d).** (a) [4th 49] says the option A that the student did not choose "required publication date `<= t`". By log entry 70 both options ignored publication dates; option A was the alignment by the period covered, with a flag where a measure's period runs past the sell month. This matters because the student's rule is that publication dates never gate the inputs. (b) [4th 42] calls option 1 the same-month pass alone and option 2 the buy-sell pass alone. Log entry 70 has them the other way round. (c) [4th 91] places the options on the master company index in "log entries 78–80"; they stand in entry 85 (the student chose in entry 94). (d) [4th 9] cites log entry 117 for the decision on the months of 2026; the decision is entry 116 (117 is the order to check the plan, from the same message). Mending: the four places corrected from the log.
9. **[4th 5] says that "no protection depends on a cross-file pointer".** 15 marks of the form `[3rd n]` remain, and 13 lines name the third version in words while they state content (no. 11); 137 lines carry identifiers of my revision proposal (no. 12). In all but one of these places the content stands beside the pointer, so the sentence is nearly true in substance; as written it is not true. Mending: no. 11 and no. 12.
10. **[4th 137] "Only view that preserves the student's strict no-post-cutoff training condition across the entire test window."** Under options 2 and 3 of choice A4 the cutoff forms of View 3 (fitted on Q1(c)) and of View 4 (blocks inside the months up to c) keep that condition too. The sentence comes from my own revision proposal (its line 124, written about View 1 against View 2 only); the mistake is mine (section 9). Mending: "Unlike View 2, it never fits on a month after the cutoff."

### 3.2 Undecided or undefined (13)

11. **Pointers to the third version without a legend.** 15 marks `[3rd n]` stand on 14 lines ([4th 139, 144 (twice), 321, 323, 324, 334, 341, 357, 385, 420, 599, 639, 674, 711]); nothing in the plan says what `[3rd n]` means. I checked all 10 different lines they name ([3rd 235, 237, 243, 250, 258, 262, 366, 423, 447, 477]): each holds what the revised plan says it holds. The words "third version" or "Version 3" stand on 17 lines. Four of these are the plan's own account of how it relates to the third version ([4th 3, 5, 7, 652]). The other 13 name it while they state content: [4th 37, 101, 164, 186, 210, 307, 312, 357, 443, 552, 558, 679, 689] ([4th 357] also carries a mark, so 30 lines of the revised plan name the third version in one of the two ways). One of the 13 points to content that the revised plan does not hold: [4th 164] (the demonstration that the old "no gain" rule was faulty; the saved output of `plan_check_2b` holds its numbers). If the third version's file is deleted, the marks and [4th 3] point to a file that is only in git. Mending: a legend, and "third version, in git at commit 6990397" where the file is meant.
12. **Identifiers of my revision proposal without a legend.** 137 lines of the revised plan hold an identifier such as "A3", "C2 row b", "C3 #6" or "D7 row h". Section 17 explains those that are choices. The others (for example A2, A7, B1, B4, C4, D3, D9, E3, E5, F2, G5) and the rows "C2 row x" and "D7 row x" are explained only in my revision proposal, which the README calls a "historical audit artifact". "C3 #2", "C3 #3" and "C3 #9" are never used; the row "C3-misc (`C3 #4–#10`)" at [4th 682] also lists four things that are not rows of that table (the wording of the question, the price sources, the rule for the smallest gain worth collecting, the smallest number of holding periods). Mending: the labels removed where they explain nothing, or one table that says what each label stands for.
13. **The trigger of the two-step placebo rule is neither fixed nor a choice.** [4th 167] writes `k_max` and gives it no value; [4th 169] shows the values 5 and 10; [4th 303] says "Trigger `X1 <= 5` (or `X1 <= 10`)"; choice D2 ([4th 170], [4th 677]) does not include it. The rule keeps its level for every trigger (section 8, with a short proof), so this is a choice between compute and power, and the text should say who makes it.
14. **Option 2 of choice D1 holds two different rules.** [4th 306] and [4th 676] offer under one option an adaptive HalfNormal prior "or" a HalfCauchy(0.05) prior. They give different ranges, and nobody is named who picks. Mending: two options.
15. **Two lists name the same states, and one state has no meaning.** [4th 32] gives `target_status` the values `observed_full_month`, `target_unobserved_future`, `target_partial_month_excluded`, `target_delisted_during_hold`. [4th 55] gives `missing_reason` the values `sell_month_beyond_window` and `delisted_before_sell_month`, among others. The second and fourth value of the first list say the same as these two of the second list; which column is the record is not said. `target_partial_month_excluded` is explained nowhere (December 2026 is outside the window, so the partial month it means must be another one). Mending: one list, or a sentence on how the two relate, and a definition.
16. **"all completed eras" and "optionally" in the table of views.** [4th 139] and [4th 140] fit the form without a cutoff on "all completed eras" of the training-side companies; the term is not defined. If it includes the months from 2019-01 to 2026-11, the months of 2026 of training-side companies are fitted on in that form. The student's words were that these months are included “to augment the test set” (log entry 116). Whether the form without a cutoff may fit on them is therefore a point for the student under choice A4, and the text should say what the term includes. [4th 140] scores "optionally" the test-side companies in held-out blocks, and names nobody who decides.
17. **"at most one test request per key / endpoint" ([4th 334]).** The third version allowed [3rd 243] "One test request per key (status only)". The new wording can mean one per key or one per endpoint of each key, which are different numbers of requests. Its content now follows choice E8, which is as I proposed. Mending: one of the two, in words.
18. **Three figures on the power of the tests stand without their conditions.** (a) n = 12,880 ([4th 298], [4th 544]) is 0.8 × 16,100: it presupposes a test share of 0.20, which is the student's choice at Gate 1, and it counts stock rows as companies. The third version said both ([3rd 381]). (b) The correlation of 0.05 between companies ([4th 298]) is an assumed value: it comes from the other tool's audit (log entry 64), and nothing has measured it. (c) "~6x wider" ([4th 298]) names no source; it is my log entry 105 (6.3 and 6.1 times, SIMULATED). Mending: the conditions and the sources beside the figures.
19. **"month-tag" and "month-tagging" are used and never explained** ([4th 16, 159, 187, 419, 445, 461]). The third version explained it ([3rd 285]): with a split by company, the training-side and the held-out companies share the same months, so any series with one value per month can act as a tag of the month; validation by blocks of time removes this at the price of fewer independent months. Mending: that explanation back in section 7.2.
20. **The draws of the samples have no segment.** The third version had a stage "draw" ([3rd 409]). The 15 segments of [4th 585] hold none: `lock-splits` writes the sides, `fetch-batch-1` downloads. Which segment draws the first batch's sample of training-side companies, the test-side sample ([4th 385]) and the samples of later batches is not said. The student asked for segments that run in isolation and retain what exists; a drawn sample is exactly such a retained output. Mending: a segment for the draws, or a sentence that names the segment which makes them and the file that holds them.
21. **Section 17 calls itself the "complete checklist" and is not.** Not in it, though the text leaves them open or calls every threshold a proposal until the student locks it ([4th 293]): the trigger (no. 13); the pick inside option 2 of D1 (no. 14); the bar 0.88 (no. 6); "optionally" in View 4 (no. 16); the base-year exchange rate or the rate of purchasing power parity (no. 22); the student's permission for a published index ([4th 139]); and the fixed numbers of section 3.4: 30 companies, the exploration share of 20%, 10% false discoveries, the 95th percentile.
22. **Two small rules that decide numbers.** (a) [4th 99] assigns the first `round(p * size)` companies of a stratum to the test side and does not say how a half is rounded. Python's `round` rounds a half to the even number (`round(2.5)` is 2 and `round(0.5)` is 0 under Python 3.14.10); other tools round a half up. For the same seed two programs can then draw different test sets. (b) [4th 504] converts at the exchange rate of the fixed base year "(or PPP rate". An exchange rate and a rate of purchasing power parity are two different conversions with different results; the text names nobody who picks.
23. **The student's question is not in the plan.** Log entry 68 records it (given to the other tool on 2026-12-10). The revised plan asks for the "final research question wording" at Gate 1 ([4th 337], [4th 682]) and does not state the question as it stands. The third version did not state it either: it was given after the third version. A plan that stands alone should say which question it serves.

### 3.3 Small (9)

24. [4th 78] says that analysis of training-side values may guide `model_stratum_id(c)`. The student's permission ([4th 72]) and the reading at [4th 89] speak of the strata of the sampling; [4th 89] names `model_stratum_id(c)` only for the rule that it is computed from facts up to the cutoff. The two places should say the same.
25. [4th 37] says the student confirmed the reading of "generally applicable" for "the target population of publicly traded companies". What the student confirmed on 2026-12-07 was that it means applicable to the frame, and the frame then was the stock rows of the price source's lists ([3rd 27], [3rd 170]). The new rule for the frame is open (Gate 1), so the confirmation does not cover it yet. The same line goes on to say what the frame was under the third version and that the new rule is open, so a careful reader can see this; the parenthesis alone reads as if the wider population had been confirmed.
26. [4th 39] defines a cell by family, stratum and "horizon_or_pass". The third version defined it by family, stratum and period ([3rd 28]). The change is not announced, and the cutoff and the era are not part of the new definition although verdicts are computed for each.
27. [4th 146] says a view gives "up to `18`–`27` scores". My count: 18 with two scored quadrants; with three, 27 under option 2 of choice A12 and 28 under its option 1.
28. Two pairs of places use different words for one thing: [4th 323] says a blind second derivation "is offered", [4th 625] says AI subagents are "performing" them, and neither names the helper; [4th 281] speaks of a "cost-calibrated bar" where [4th 307] gives fixed steps.
29. The list of the seven dimensions ([4th 358 to 364]) says what holds for `model_stratum_id(c)` at dimensions 4 (left out) and 5 (restricted to the months up to the cutoff) only. For dimensions 3 (tagged reporter), 6 (domestic or foreign filer) and 7 (size class) the rule of [4th 352], facts valid on or before the cutoff, has to be read into the list.
30. [4th 688] still allows "system Python with `-B`", without `-I`, for numeric checks in one stated case (a system Python that keeps numpy and scipy only in the user's own packages); the README gives its four commands (its lines 48 to 51) as `python3 -B`. My revision F4 asked for `-I -B` everywhere.
31. [4th 712] lists as a step after approval to place the SEC declaration in `Secrets/`. Log entry 61 records that this file was written, and entry 52 says where it stands. (I did not open the folder for this audit.)
32. [4th 577] has OpenFIGI in Stages 1 and 2. The third version had it at Stage 3 ([3rd 409]). The change is sensible (issuers are deduplicated in Stage 1) and is not announced; OpenFIGI then needs its terms record before Stage 1.

## 4. What the third version holds and the revised plan does not (31 items)

Found by reading both texts in full, section by section, and confirmed by a program that searched the revised plan for the key words of each item (section 8). Three items also stand in section 3 (d, f, g). Since then: section 4.5 adds 17 items (ff to vv), which makes 48.

### 4.1 Rules, commitments and named steps (11)

| | Third version | What it says | In the revised plan |
| :- | :- | :- | :- |
| a | [3rd 254] | where the plan differs from the student's own outline: list counts before the first collection; a random draw inside the very complete stratum plus small draws from the rest, instead of the most complete companies alone; a value test before the widening | absent |
| b | [3rd 115] | the section "Context": what the student asked the plan for (measures as complete, accurate and precise as possible, for as many jurisdictions and companies and as long a period as possible; one script; criteria before many tokens are spent) and the two difficulties the student named | absent; the plan no longer says what it is for |
| c | [3rd 362] | "totals and ratios instead of numbers per share" | absent; the new rules on splits ([4th 506]) do not say how reported numbers per share are handled |
| d | [3rd 216] | "Pairing is my choice" | absent; see no. 7 |
| e | [3rd 390] | a paid Tiingo plan: all analysis of entries must fall inside the paid months, or the data is fetched again in a later paid month | absent; [4th 552] keeps the five conditions and drops this consequence |
| f | [3rd 381] | the conditions of the figure of 12,900 rows | absent; see no. 18 |
| g | [3rd 285] | why a series with one value per month can act as a tag of the month, and what blocks of time cost | absent; see no. 19 |
| h | [3rd 250] | Stage 5 holds a "second value analysis" | absent; no stage or segment after the scale-up computes verdicts again ([4th 340], [4th 341]) |
| i | [3rd 241 to 250], [3rd 436] | who does each stage, and the helpers with model and effort | replaced by a pointer to the delegation rule ([4th 627]); that rule is in force on its own |
| j | [3rd 453] | the student is asked to correct, if wrong, the reading that the AI adds nothing more to the running list | absent from [4th 657]; the rule itself stands at [4th 258] and [4th 711] |
| k | [3rd 244] | Stage 1 holds, as a step of its own, the join of the price list's symbols to SEC companies | not named as a step; [4th 335] deduplicates issuers, and dimension 3 of the strata ([4th 360]: a reporter with tagged facts or not) cannot be filled without that join |

### 4.2 Facts read from sources (8)

| | Third version | What it says | In the revised plan |
| :- | :- | :- | :- |
| l | [3rd 131] | PSE EDGE: nothing may be obtained by means the website does not intentionally offer; the page names an address for requests | absent from [4th 222] |
| m | [3rd 128] | Tiingo: exceptions only for accounts from 250 US dollars a month; the limits of the free plan; fundamentals not on the free plan | absent from [4th 219] |
| n | [3rd 127] | Alpha Vantage: daily prices in full length for paid keys only; "No clause on saving data, on deleting it, or on training models" | the first is absent; the second became "no clause forbidding saving, requiring deletion, or forbidding model training" ([4th 218]), which no longer says that the terms are silent |
| o | [3rd 133] | the candidates were named from memory; Brazil; Finnhub: a key is on hand and its price candles are marked premium | absent from [4th 223] |
| p | [3rd 144] | DBnomics: 94 providers, marked as not found again in the transcript | absent; [4th 234] says the count is measured in Stage 0 |
| q | [3rd 457] | the earlier variant's tables in git: column names of 70 of 94 tables were read, not their rows; by the column names they hold no price values | absent from [4th 656] |
| r | [3rd 426] | the names of the earlier variant's programs that are read as references | absent from [4th 610] |
| s | [3rd 319] | what research found comes from a document the student saved, which is another model's answer | [4th 471] says "student notes" |

### 4.3 Records of what the student said or chose (5)

| | Third version | What it says | In the revised plan |
| :- | :- | :- | :- |
| t | [3rd 171, 172, 174] | three sentences of the student, word for word: on the running list, on installing libraries, on reproduction within the terms | the rules stand in other words ([4th 258], [4th 600], [4th 711], [4th 556 to 569]); the sentences themselves are in the log (entries 52 and 55). Since then: for the rule on libraries this was not complete; one condition of it is missing (item vv of section 4.5) |
| u | [3rd 173] | the student named Yahoo Finance, PSE EDGE and Google Finance as candidates | absent |
| v | [3rd 170] | the student confirmed the reading of "implement the delegation methods" | absent |
| w | [3rd 440] | the one contradiction that needed the student's choice and has it (the free plan whose terms forbid saving) | absent from section 16 |
| x | [3rd 162] | the struck counts remain in the conversation's transcript, which the AI cannot change | absent from [4th 250]; the README of the plan folder keeps the sentence (its line 36) |

### 4.4 Explanations and evidence (7)

| | Third version | What it says | In the revised plan |
| :- | :- | :- | :- |
| y | [3rd 91] | the faulty "no gain" rule gave its verdict in shares of 0.0588, 0.0401 and 0.0425 of cases; the corrected rule in 78%, 80% and 80% | absent; [4th 164] points to the third version and to `plan_check_2b`, whose saved output holds the numbers |
| z | [3rd 290] | the range of the mean alone held a new stratum's gain in 48% of cases where 90% was claimed | absent |
| aa | [3rd 217] | with 200 copies the true share above the estimated floor lay between 2.8% and 9.0%; with 2,200 between 4.2% and 6.0% | absent; [4th 689] names the check `plan_check_2a` that holds them |
| bb | [3rd 387] | the answer to the student's question which stages gain most from a larger allowance: 4, then 3 | absent as a sentence; the table of [4th 541 to 546] shows it |
| cc | [3rd 157] | the share of the frame with tagged SEC facts "is the size of the skew the student described" | absent |
| dd | [3rd 269] | the metric "share of values that agree between two sources" | [4th 400] keeps the distribution of differences only |
| ee | [3rd 398] | a source that may not be kept: "The recipe is recorded; the result is not", and the report says so | absent from [4th 564] |

Checked and found present in other words (so not listed above): one thread for compared runs ([4th 565]); two gates in a row before the exploration share falls ([4th 301], [4th 465]); the standardized difference of 0.1 ([4th 310], [4th 428]); the effective number of at least 30 ([4th 309]); "from memory" ([4th 240]); reusable scripts only ([4th 258]); the stop at a contradiction ([4th 258], [4th 289]); 1.87 and 64% ([4th 278]); 0.00017 and 16 times ([4th 187]); 2.49 ([4th 305]); 0.140 and 0.052 ([4th 425]); FRED's limit of 2 requests a second ([4th 231]); census counts with a line in the download index ([4th 691]).

### 4.5 The helper's inventory

The helper `many-files-reader` was started at 2026-12-10 21:33:42 +0800 to write an inventory of the third version against the revised plan, line by line: what is dropped, what is only pointed to, what is changed, what is restated. Sections 0 to 4.4 and 5 to 10 were written before it delivered, and they rest on my own reading and on my own program search alone. This section 4.5 was written after it delivered and after the student's decision of log entry 142; it is logged as entry 144. An earlier paragraph that stood here, written after log entry 139 from the helper's unfinished working list, is replaced by what follows; its text is kept in the session's transcript only.

**The helper and its file.** The record of helper calls gives for this call: model named sonnet, effort named max, model the helper started on `claude-sonnet-5-5` (the model of the helper's file), effort level at the helper's end max, stopped at 2026-12-10 23:11:46 +0800. The helper read three files: the third version, the revised plan and the earlier inventory of the plan folder, of which it left out lines 422 to 572. By its report the revised plan had 715 lines and the sha256 of section 0 at its start and at its end; the command that wrote the time at the head of this file read the same hash again. By its brief the helper read neither the log nor my revision proposal nor this file. It rebuilt its inventory several times while it corrected itself; the last three states that I saw were written at 23:01:00, 23:07:36 and 23:09:56 +0800 (the file's times). Every number below is of the last state, read after the helper had stopped: 1,036 lines, 115,754 bytes, sha256 ee3047d65987efd1d96d0071b7dd2ecce055dc185752d0fc13084aa870f36099. The helper wrote it into the session's scratch folder, which does not outlive a restart of the computer. So I put a copy, byte for byte, into the plan folder: `Inventory of the third version against the revised fourth version, written by a helper agent 2026-12-10.md`. The copy is not in git, and neither the README nor the catalog names it; both are not mine to edit.

**What the inventory holds.** Each count is a number of rows of a table of that file. Part A: 56 rows of the third version that the revised plan neither restates nor covers by a pointer. Part B: 5 lines of the revised plan that cover content of the third version by a pointer only. Part C: 96 places where both texts hold an item with different content; for 53 of them the revised plan says, at that place or in its list of changes ([4th 7 to 22]), that it changes the third version, and for 43 it does not. Part D: 40 mentions of the third version in the revised plan, on 33 different lines, each put into one of three classes. Part E: 17 places inside the revised plan that dangle: a label, a term or a count without its counterpart. Part F: 211 rows of the earlier inventory whose main item the revised plan now restates (175 rows say "same content", 36 say "restated with a difference").

**How I checked it.** By a program of my own, run on the last state (one-time code that stood in the scratch folder and was removed after use): all 537 quoted pieces of parts A to F stand on the line of the text that their row cites (asterisks and backticks removed, white space collapsed, capitals ignored); none of the 118 words that part A reports as not found stands in the revised plan; the 244 rows of the earlier inventory are each accounted for exactly once (31 in part A, 2 in part B, 211 in part F). The helper's own check program reports the same 537 pieces. I read every row of parts A, B, C, D and E: in full in an earlier state of the file, and again in the last state (there with long cells of parts C and D cut at about 200 characters). I compared with both texts every row that goes beyond this file or against it. Part F was checked by the program only: whether "same content" holds for each of its 175 rows is the helper's judgement. A row of part F says that the main item of an earlier row is restated; a further clause of the same line can still be missing, as three of the four items in the next paragraph show.

**Part A against my 31 items.** 31 of its 56 rows are 24 of my items (a, b, d, e, f, i, j, l, m, n, o, p, q, r, t, u, v, w, x, z, aa, bb, cc, dd). Three more of my items stand in its other parts: s in part C, y in part B, g in part E. Four of my items stand in none of its parts: c, h, k and ee. Each is one clause of a line that the helper cites for another content: the line of c stands in part C for the check on splits; the lines of h and ee stand in part F as restated, for another clause; the line of k stands in parts A, C and F, each time for another clause. I searched the revised plan again for each of the four (for "per share", "second value", "join" and "recipe"), and they are absent, as sections 4.1 and 4.4 say. The other 25 rows of its part A go beyond my items:

- 5 of the 25 are present in the revised plan in other words, so they are not items: [3rd 247] (the price fetchers come at Stage 3: [4th 577]; the 30 days: [4th 544]), [3rd 369] ([4th 336] counts the anchor items in every reporting unit of measure, and [4th 232] says why), [3rd 430] (the repository root is found at run time: [4th 577]), [3rd 432] (the folder `Delegation tools` stays where it is, with the reason: [4th 618]; how many files a move would change is no longer said) and [3rd 480] (the key check stands as the segment `test-endpoints` of Stage 0: [4th 334], [4th 713]).
- 20 of the 25 are absent, as the helper says. They make 15 further items. Two more items come from its parts C and E (hh and ii). The table gives all 17; their labels go on from section 4.4. The last column is the group of section 11.4.

| | Third version | What it says | In the revised plan | Group |
| :- | :- | :- | :- | :- |
| ff | [3rd 413] | the columns of the long tables that every source module writes: source, series, kind and code of the entity, period start and end, value as published, the unit record, publication date if stated, status flag | [4th 581] names a "canonical long table" and no line says what its columns are | 1 |
| gg | [3rd 423] | a source that only a browser reaches gets a module whose fetch step is done by hand in the built-in browser, by the AI or by the student | [4th 599] keeps how such pages are saved and that a script is used where one reaches the content; who fetches, and how, is gone | 1 |
| hh | [3rd 477] | what the change to `student_messages.py` is for: it is to see the words the student gives when a plan is returned, and answers typed into a question dialog | [4th 711] says "if needed for any transcript format updates". The tool has not got that change: by its docstring it does not count tool results, and that is where the transcript keeps both kinds of words (the tool's file read on 2026-12-10) | 1 |
| ii | [3rd 245] | what the research register is: the register of measure families with what research found, each source fetched and read | [4th 144] and [4th 336] use the term, and no line says what the register holds | 1 |
| jj | [3rd 181], [3rd 244] | what the census of the frame costs: a few hundred requests | absent; the word "hundred" stands nowhere in the revised plan, and the table of stages has no column for the cost any more ([4th 332]) | 2 |
| kk | [3rd 215] | where the exploration share of 20% comes from: five probes of 30 in a batch of 750 | [4th 301] gives the share and no origin | 2 |
| ll | [3rd 218] | what a lower percentile for the noise floor does: more families pass | [4th 304] says only what a lower rate of false discoveries does | 2 |
| mm | [3rd 62] | the split in two steps uses the student's permission fully and costs one more guarded set | [4th 101] and [4th 671] state the option without what it gives and costs | 2 |
| nn | [3rd 5 to 14], [3rd 53], [3rd 81], [3rd 436], [3rd 477] | how the third version came to be: what changed since the second version, the faults of two earlier sentences, that no helper was started for it, the mistakes to be logged first | absent; the log keeps it (entries 45 to 58) | 3 |
| oo | [3rd 123] | how the first readings of terms were made: in the built-in browser and from the file the student attached | [4th 214] keeps that they are first readings without fetch records | 3 |
| pp | [3rd 131] | the other reading of one sentence of PSE EDGE's page (storage forbidden only when contents pass to a third person) | [4th 222] says only that the stricter reading is taken | 3 |
| qq | [3rd 249], [3rd 250] | the cost column of Stages 4 and 5: "By budget", "Analysis folder" | absent, with the column | 3 |
| rr | [3rd 347] | why comparable forms are preferred: fewer conversion steps mean fewer sources of error | the rule stands; the reason is gone | 3 |
| ss | [3rd 381] | with an unlimited key, thin strata are thin only where the frame is thin | absent | 3 |
| tt | [3rd 455] | the AI's offer to draft the request to the Philippine Stock Exchange | gone from [4th 656]; the same offer for Alpha Vantage stands at [4th 655] | 3 |
| uu | [3rd 419] | why no program prints a price value: this serves the lock, the providers' terms and the transcript alike | [4th 596] keeps the rule and gives no reason | 3 |
| vv | [3rd 424] | a further library is installed only when a module needs it; the student's permission is for “libraries necessary for the pipeline” | [4th 258] and [4th 600] keep the other conditions (compatible with Python 3.14.X; package, version and source named beforehand; the project's environment only; logged), and [4th 258] calls such installs "pre-approved"; that the library must be needed is gone. My item t said that this rule stands in other words; that was not complete (section 9) | 1 |

With these 17, the items of the third version that are absent from the revised plan are 48.

**Part C (changed).** For 43 of the 96 places the revised plan does not say that it changes the third version. Among those 43 rows: 10 stand in this file already (the row of [3rd 28] on the cell, no. 26; of [3rd 71], revision A11; of [3rd 241] and the four rows of [3rd 436], item i; of [3rd 243], no. 17; of [3rd 319], item s; of [3rd 409] on OpenFIGI, no. 32); one is item hh; one is small: the three restrictions of Tiingo that hold on every plan ([3rd 128]) now stand inside the sentence on the Power plan ([4th 219]), which changes nothing while Tiingo is a fallback. Of the other 31 rows, 13 make a rule stricter or add to it; 5 widen a rule from the United States to other exchanges and filings; 3 add an option or a choice for the student (one of them, option 2 of choice D6 at [4th 307], offers lower bars for funding); 8 reword; one names the new author ([4th 3]); and one states a version less exactly ([4th 688] says "Python 3.10+", where the third version named 3.10.12). I found no rule among them that the revised plan loosens without saying so. The 53 announced places are changes that sections 2 and 3 of this file already judge; reading their rows gave me no further defect.

**Part D (mentions of the third version).** Its 40 rows stand on 33 lines of the revised plan. These are the 30 lines of section 11.3 and three that mean the third version without naming it ([4th 208], [4th 212], [4th 539]: headings that say "carried forward" or "restored"); those three only say where text comes from. The helper finds a rule or a decision depending on the pointer at [4th 3, 5, 164, 210, 652], which are lines that 11.2 and 11.3 name for mending. In the class of one line we differ: the helper calls the mark at [4th 674] history only, because [4th 144] describes the caveat; I keep it as a mark that stands in place of the content in that row (11.3), which is a small point. The helper also notes that the revised plan does not say what becomes of the third version's file under option 2 of choice C1; 11.6 gives the steps.

**Part E (dangling inside the revised plan).** I checked each row against the revised plan. It gives three more places for section 3 and details for three that stand there:

- no. 33 (small): [4th 11] names the calendar file `calendar_master.parquet`; [4th 93] and [4th 337] name it `calendar_master_v1.parquet`.
- no. 34 (small): [4th 133] calls A9, B7 and B8 "Choices". Section 17 holds no row for them, and [4th 138, 139, 145] hold rules under these labels, without options.
- no. 35 (undefined): "pilot" measure families and jurisdictions are chosen at Gate 1 ([4th 337], [4th 682]); no line says what makes a family or a jurisdiction a pilot, or how many there are. The third version did not say it either ([3rd 246]). The words "guess" and "story" ([4th 82], [4th 337]) are the course's words for two of the student's decisions; neither plan text defines them.
- to no. 3: [4th 337] has `lock-splits` write and freeze the four files "and pre-logged parameters file", a fifth thing; whether it is the parameters file of [4th 569] is not said.
- to no. 5: `best_entry()`, `spread_below` and `spread_above` ([4th 448]) are parts of the selection tool that the plan uses and does not explain.
- to no. 12: the label D4 marks no text ([4th 291], [4th 323]); G6 and F3 stand in headings only ([4th 440], [4th 573], [4th 583]); rows d and o of C2 are named only in the heading at [4th 573]; rows e and f of D7 are named nowhere.

The helper leaves two counts of the revised plan open. One is the "`18`–`27` scores" of [4th 146], which is no. 27 of section 3. The other is "the three Gate 2+ rules" at [4th 443] against the five numbered points under it. That one is no mismatch: the parenthesis names the three rules of the third version (the selection of sets, the order of the budget, the stop), which are points 3 to 5, and points 1 and 2 are new.

So the places of section 3 are 35: 10 errors, 14 undecided or undefined, 11 small.

**What the inventory does not change:** the answers of section 1 and the advice of section 7. It adds to what the revised plan needs before it is usable alone (11.4, 11.6).

## 5. The student's decisions and rules, and where they stand in the revised plan

| Decision or rule of the student | Log entry of the student | [4th] lines | Found? |
| :- | :- | :- | :- |
| The question | 68 | 337, 682 ask for its final wording | the question itself is not written (no. 23) |
| Two evaluation passes, reported apart | 74 | 10, 42 to 53, 257 | yes |
| Inputs of a buy month: measures whose period ends on or before that month; publication dates are ignored | 74 | 10, 49, 256 | yes (the option not chosen is described wrongly, no. 8) |
| Between 1 month and 5 years from buy to sell | 68 | 49, 256 | yes |
| A master list of companies over four quadrants | 94 | 11, 91 to 95, 107 to 111 | yes |
| Accuracy of prediction is scored; no buy-sell strategies | 94 (as the other tool records it) | 12, 257 | yes |
| Stock exchanges of advanced economies, each source's terms first | 74 | 13, 223, 257, 537 | yes |
| 2019-01 as the bonus option cutoff (the student's term as log entry 108 records it; it was given to the other tool) | 108 | 11, 107, 257 | yes |
| The window runs into 2026; what is missing or incalculable is marked | 113 | 9, 33, 54 to 56 | yes |
| One central script; segments run alone; existing data is kept by default | 113 | 22, 585 to 590 | yes (no. 20) |
| All months of 2026 except December join the test set | 116 | 9, 33, 118, 119 | yes; for the form without a cutoff see no. 16 |
| Two cutoffs for all applicable quadrants (training ends at 2018-12 or at 2022-12) | 116 | 11, 107 to 112, 257 | yes |
| The window starts in 1946 | 45 | 33, 634 | yes |
| At a contradiction that cannot be reconciled: pause and explain | 45 | 258, 289 | yes |
| The permission on the test set, word for word | 51 | 72 | yes, word for word (compared by program) |
| Tiingo as a fallback only; none of its data saved | 55 | 219, 250, 552 | yes |
| No request to Alpha Vantage with the student's key before the student's word on the commercial-use criteria (a condition of the third version, [3rd 252], which the student approved) | 59 | 218, 334, 536, 655, 713 | yes |
| Reproduction within the terms of each source | 55 | 258, 556 to 569 | yes |
| The running list is the student's | 52 | 258, 711 | yes |
| Libraries may be installed if compatible with Python 3.14.X | 52 | 258, 600 | yes |
| The SEC declaration is sent to SEC hosts only and kept in `Secrets/` | 52 | 599, 712 | yes |
| Never push without the student's word | 16 | 705 | yes |
| No scripts for one use only | 72 | 258 | yes |
| Implementation is not started | 60 | 3 | yes |
| The five big decisions are the student's, with options offered | 1 | 258, 337, 646 to 682 | yes |

## 6. What else names the third version

Counted by program on 2026-12-10 (lines that hold "third version", "Version 3" or "[3rd "; in brackets the lines that hold the file's name):

- the revised plan: 30 lines (1);
- my revision proposal: 102 lines (2); the earlier inventory of differences: 25 lines (1). Both describe the earlier state of the fourth version (373 lines), which is no longer on disk and never was in git;
- the README of the plan folder: 7 lines (1). Its line 8 says the third version remains in force until the student approves the fourth; its line 21 says the third version "is not changed; a later version gets a new file";
- the catalog: 5 lines (1). Its line 25 says the third version remains in force until a new version is approved;
- the log: 31 lines (5). The log is history and is only appended to;
- five memory notes of mine, outside the repository; I change them after the student's decision;
- `~/.claude/plans/silly-wiggling-reef.md`, the application's own copy of the plan that was approved on 2026-12-07: byte for byte the same as the third version (compared with `cmp` during this audit). It is outside the repository and belongs to the application.

The four earlier check programs (`plan_check_1`, `2a`, `2b`, `3`) and their saved outputs do not name the third version. The two matches in `References.md` are versions of papers.

## 7. My advice on deleting the third version

Not yet, for five reasons.

1. **It is the plan in force.** The revised plan's first paragraph ([4th 3]), the README (line 8) and the catalog (line 25) all say that the third version stays the approved plan until the student approves a new text. The revised plan is a proposal. Deleting the file now would take the plan in force out of the working folder.
2. **Choice C1 is open, and two of its three options need the file.** Under options 1 and 3 the third version holds wherever the fourth is silent ([4th 5], [4th 652]). Only under option 2 does the third version become history. Since then: the student chose option 2, with the addition that the text may mark what it took from the third version (log entry 142). This reason no longer holds. Reasons 1, 3, 4 and 5 hold, and section 11.6 replaces the list of steps below.
3. **Under option 2 the revised plan must stand alone, and it does not yet.** 31 items of the third version are absent (section 4), 11 of them rules, commitments or named steps; the plan names the third version on 30 of its lines and carries identifiers of my proposal on 137 lines (no. 11, no. 12). Since then: with the 17 items of section 4.5 the absent items are 48, and 12 of them are needed to carry the plan out (11.4).
4. **The revised plan still has 10 errors and 13 undecided or undefined places** (section 3). A plan that replaces the approved one should not be weaker than it at any point; at no. 3, 4, 5 and 6 it promises something that it does not deliver as written. Since then: section 4.5 adds one undefined place and two small ones (no. 33 to 35).
5. **Two other files would become untrue**: the README and the catalog (section 6). Both are the other tool's or the student's to change.

What a deletion would not lose: the text. Git holds the third version in commit 6990397, and by this computer's record of the remote (I did not contact the remote) `origin/main` contains that commit. `git show 6990397:"Final Project/AI-designed Investment Models/Data collection plan/Data collection plan, third version, approved 2026-12-07.md"` prints it at any time.

What would make a deletion safe, in this order (options for the student; none of it is done):

1. The student decides C1. If option 1 or 3: the file stays. If option 2: steps 2 to 6.
2. For each of the 11 items of section 4.1: taken into the revised plan, or dropped knowingly. For sections 4.2 to 4.4: the same, or a sentence in the revised plan that these stand in the third version in git.
3. The 10 errors of section 3.1 are mended; the 13 places of section 3.2 are decided, defined, or listed in section 17 as choices.
4. The marks `[3rd n]` and the identifiers of my proposal get a legend or are removed.
5. The student approves the resulting text (a log entry), and the README and the catalog are brought in line.
6. The file is removed with `git rm` in a commit of its own, so that the removal can be found and undone.

A second way, with less work: the file stays as history beside the new plan, as the README's rule "a later version gets a new file" already provides, and the README says which file is in force. The price of that way is two plan files in one folder.

## 8. What was checked, and how

All programs ran under the project's Python 3.14.10 with `-I -B` (numpy 2.5.4, scipy 1.18.1), under `ulimit -v 4000000` and `timeout`. My own calculations were fed to Python on standard input, so they left no file.

1. **Read in full:** the revised plan (twice; the second time against the third version, section by section); the third version; the README of the plan folder; my revision proposal. **Read in part:** the check program (its docstring, the function that writes the output, the self-test, the two functions that simulate the coverage, `main`); the catalog (its lines 1 to 38).
2. **The check program run again.** `--segments all`: the output is byte for byte the saved output (compared with `cmp`; exit code 0, nothing on the error stream). `--segments self-test`: it prints "All 25 executed self-test checks PASSED". Both runs wrote into a scratch folder, not into the project.
3. **Numbers computed again by my own code, all equal to the revised plan's:** the calendar table [4th 118 to 125] (8 rows, 72 numbers); 971 and 323 months; Binomial(60, 0.20) (7 and 17; 0.0308); the smallest stratum sizes 300, 150, 120, 100, 60; the power figures of [4th 298] and [4th 299] (0.454, 0.465, 0.777, 0.794; 69, 155, 619 and 71, 156, 620; 0.7373; 16.31; 2.64; 12.2, 18.4, 20.0 with 0.711, 1.154, 0.580, 0.941, 0.556, 0.904; 0.168, 0.272; 0.022, 0.036); the numbers on false discoveries of [4th 170] and [4th 303] (1,439, 7,999, 14,399, 28,799; ranks 1, 4, 7, 14; 0.000454; 0.822, 0.849, 0.880); the overlap of the verdicts [4th 177] (3.2897, 4.8418; 97.43%, 93.90%); the requests and days of [4th 299] and [4th 544 to 546]; 0.349, 0.978, 0.64, 1.87 of [4th 278] and [4th 297]; 2.49 with 0.45, 0.19, 0.10 of [4th 305].
4. **The two-step placebo rule, by exact enumeration** (fractions and the hypergeometric distribution, 200 copies and then 2,000 more): 2,201 different attainable p values for triggers at 0, 5, 10, 20 and 199 of the first 200 copies; the largest difference between the chance of a p value at or below a level and that level is 0 at the attainable levels; smallest p value 0.000454; power at a true exceedance probability of 0.003 and the level 0.006944: 0.9967 with 2,200 copies at once, 0.5476, 0.9966 and 0.9967 with triggers 0, 5 and 10. This agrees with [4th 18], [4th 168], [4th 169] and [4th 303]. **A short proof that the rule keeps its level for every trigger k and every total number of copies** (my derivation; no second, blind derivation exists): let X1 be the number of the first n copies that reach the real gain, and let a be a level. Without information, X1 takes each value from 0 to n with chance 1 ÷ (n + 1). If a is below (k + 2) ÷ (n + 1), only the second step can give a p value at or below a, and the p value of the whole set of copies is at or below a with chance at most a. Otherwise the first step contributes the values of X1 from k + 1 to j − 1, where j is the largest whole number not above a × (n + 1): chance (j − 1 − k) ÷ (n + 1); the second step contributes at most the chance that X1 is at most k: (k + 1) ÷ (n + 1). The sum is at most j ÷ (n + 1), which is at most a. The check program verifies the case of 2,200 copies only; the proof covers the other totals of choice D2.
5. **The coverage of the 90% range for a stratum that was not sampled (SIMULATED; my own code; 20,000 draws for each number; the spread of such a share is about 0.002; 12 strata, one with standard error 0.00739 and eleven with 0.02).** The true spreads between strata are 0.001, 0.005, 0.010, 0.030, 0.060, 0.100, 0.200.

   | Prior | Source | 0.001 | 0.005 | 0.010 | 0.030 | 0.060 | 0.100 | 0.200 |
   | :- | :- | -: | -: | -: | -: | -: | -: | -: |
   | HalfNormal(0.05) | the revised plan [4th 306] (10,000 draws) | 1.000 | 0.991 | 0.947 | 0.892 | 0.884 | 0.855 | 0.778 |
   | | mine, the program's grid | 1.000 | 0.991 | 0.944 | 0.882 | 0.882 | 0.859 | 0.772 |
   | | mine, a fine grid | 0.999 | 0.990 | 0.943 | 0.885 | 0.885 | 0.857 | 0.778 |
   | adaptive HalfNormal (5 times) | the revised plan [4th 306] | 1.000 | 0.992 | 0.947 | 0.898 | 0.911 | 0.913 | 0.914 |
   | | mine, 80 grid points | 1.000 | 0.992 | 0.945 | 0.897 | 0.913 | 0.908 | 0.910 |
   | | mine, 800 grid points | 1.000 | 0.991 | 0.950 | 0.898 | 0.913 | 0.913 | 0.913 |
   | HalfCauchy(0.05) on 0 to 1 | the revised plan [4th 306] | 1.000 | 0.991 | 0.944 | 0.888 | 0.892 | 0.891 | 0.888 |
   | | mine, 200 grid points | 0.999 | 0.989 | 0.937 | 0.879 | 0.890 | 0.887 | 0.890 |
   | | mine, 8,000 grid points | 1.000 | 0.991 | 0.940 | 0.882 | 0.890 | 0.886 | 0.885 |

   The largest difference between a number of the revised plan and mine is 0.010, which is inside the error of the simulation and of the grid. For HalfNormal(0.20) I get 0.896 at 0.200 where [4th 306] says 0.900. The run of 200 SIMULATED datasets on bloated sets gives 1.000, 0.000 and 0.025, as [4th 16] says.
6. **The selection tool on a made-up table** (no. 5): the real `rows_equal_to_best.py`, run from its command line, with the output quoted there.
7. **One source fetched** (no key, no personal data, with `Data Downloads/Download tools/fetch_pages.py` into a scratch folder): `https://www.ecfr.gov/api/renderer/v1/content/enhanced/current/title-17?section=240.13a-13`, status 200, 68,773 bytes, sha256 f27f6ab4f8f1498486e51aa5662eec74e65d412551ea4bfbe0665c6886af68fa, requested 2026-12-10 22:00:40 +0800. Its paragraph (a) requires a quarterly report on Form 10-Q for each of the first three quarters of each fiscal year from issuers that file annual reports on Form 10-K. This supports the new sentence at [4th 510]. The sentences on Form 20-F and Form 6-K there come from my revision proposal, which names their sources (log entry 126).
8. **The catalog, by program:** its 66 paths all exist, and before this file was written no file of the project folder was missing from it (the folder `Secrets` and the cached pages were not opened). This file is not in the catalog and not in the README; both are not mine to edit.
9. **The log:** the passages of entries 64, 70, 74, 85, 94, 105, 108, 113, 116, 117 and 123 that no. 8, no. 18 and section 5 rest on were read, and those of entries 1, 52, 59 and 61 for no. 31 and section 5. The student's sentences in curly quotes in this file were compared with the student's messages in my transcript by `Record tools/student_messages.py check-quotes`.
10. **Git, read by the command that wrote the time at the head of this file:** HEAD is 2d15096; this computer's record of `origin/main` is 2d15096 (the same commit); commit 6990397 is an ancestor of that record; the third version's working file equals the committed one; files staged for a commit: none. The student committed 2d15096 during this audit (the catalog, the running list and two helper files). I committed nothing and pushed nothing.

**Helpers** (model and effort are copied from the record of helper calls):

- `long-document-reader`, called 2026-12-10 21:33:42 +0800, model named opus, effort named high, model the helper started on claude-opus-5-5, effort level at the helper's end high, stopped 21:41:17 +0800. It graded the 60 revisions and 36 rows of the three tables against the revised plan. I checked its report by program: all 332 quoted pieces of its 96 rows stand on the line of the revised plan that it cites. Its grades are judgements; where I differ, section 2 says so.
- `many-files-reader`, called 2026-12-10 21:33:42 +0800, model named sonnet, effort named max, model the helper started on claude-sonnet-5-5. It had not stopped when sections 0 to 10 were written, and nothing of its work is used in them. Since then: it stopped at 2026-12-10 23:11:46 +0800, effort level at the helper's end max. Its inventory is used in section 4.5 and in 11.3, 11.4 and 11.6, after the checks that section 4.5 describes. Its sortings are judgements; where I differ, section 4.5 says so.

**Not checked:** the remote repository (I did not fetch from it); anything inside `Secrets`; the check program line by line (see point 1); whether the other tool's log entries render the student's words to that tool exactly.

## 9. Mistakes of my own that this audit found

1. **2,390 should be 2,201.** My revision proposal (D2, its line 343) and my log entry 118 say the two-step placebo rule has 2,390 attainable p values for a trigger at up to 10 of the first 200 copies. The right count is 2,201 for every trigger: with a trigger at k, the first step gives 200 − k values of the form (X + 1) ÷ 201, the second gives 2,001 + k values of the form (T + 1) ÷ 2,201, and the two steps share no value: because 201 = 3 × 67 and 2,201 = 31 × 71 have no common factor, the only value that both forms can take is 1, and the second step cannot reach it (its largest total is 2,000 + k of 2,200 copies). I had counted totals that cannot occur. The conclusion (the rule keeps its level; largest excess 0) is unchanged. The other tool's entry 136 and the revised plan have the right number.
2. **"Only View 1 keeps the student's condition through the whole test window"** (my revision proposal, line 124). I wrote it about View 1 against View 2. As a general sentence it is wrong, and the revised plan took it over as one ([4th 137]; no. 10).
3. **A wrong note that reached no file.** In my working notes of this audit I had FRED's limit of 2 requests a second as absent from the revised plan. It stands at [4th 231]. I found this on the second reading, before this file was written.
4. **Three cells of a table of mine.** The row for the scale 0.05 in the table of D1 in my revision proposal (1.000, 0.988, 0.937, 0.890, 0.884, 0.855, 0.778) differs from the revised plan's row in three cells, by at most 0.010. I had computed my row with the earlier check program's function (same strata, same seed, same number of draws); the revised program computes the integral differently. My own fine-grid runs of today lie between the two rows. Neither row is shown wrong; the earlier program is no longer on disk, so I cannot run it again.
5. **Item t of section 4.3 was not complete.** Since then (this point was added with section 4.5): I wrote that the three rules whose sentences the student gave word for word stand in the revised plan in other words. For the rule on libraries one condition is missing: that a library is installed only when a module needs it (the student allowed “libraries necessary for the pipeline”). The helper's inventory has it as a row of its part A ([3rd 424]); it is item vv of section 4.5 now. I found this when I checked the helper's inventory, after entries 139 to 143 were logged.

## 10. Limits of this audit

- The grades of section 2 and the sorting of section 3 into errors, undecided and small are my judgements.
- My reasoning (the proof in section 8, the readings of the texts) has no second, blind derivation.
- Every simulated number is marked SIMULATED and has simulation error; the spreads are given beside them.
- I read the two plan texts in full; I can still have missed a sentence. The helper's inventory (section 4.5) is the second pass. Since then: it led to 17 items that I had missed, and it lacks 4 that I had found. A third reader could find more.
- What the student told the other tool is known to me only from that tool's log entries.

## 11. After the student's decision on choice C1: what the revised plan needs to be usable alone

This section was added after sections 0 to 10 were written and logged (entries 139 to 141). It is logged as entry 143. Nothing in it is done: I edited no plan file, no README and no catalog, and I deleted nothing.

### 11.1 The decision, and how I read it

On 2026-12-10 at 22:45:05 +0800 the student answered my question whether the fourth version should stand alone, so that the third version can be deleted later (log entry 142): “Yes. When the sub-agent finishes, know that the fourth version should be able to stand alone. It may state or mark text or concepts taken from the third version, but it must be usable alone.”

How I read it. This is my reading, not the student's wording, and the student can correct each point.

1. It is option 2 of choice C1 ([4th 5], [4th 652]): the fourth version replaces the third in full, and the third becomes history. The student added one thing: the text may say or mark what it took from the third version.
2. “usable alone” means: every rule, step, definition and condition that the plan needs can be read and carried out from the fourth version without the text of the third version. A mark that says only where something comes from is allowed. A place that can be understood or carried out only with the third version open is a defect.
3. Other files that the plan names and that stay on disk are not the third version: the log, the rule on delegation, the check programs with their saved outputs, the README of the plan folder. The plan may go on naming them.
4. The decision sets a requirement for the text. It does not approve the fourth version, and it does not order the deletion of the third version's file. The third version stays the approved plan in force until the student approves another text.

### 11.2 Places of the revised plan that the decision makes out of date

| Place | What stands there | What the decision asks for |
| :- | :- | :- |
| [4th 5] | three open options for C1, to be chosen before the text is approved; and the sentence that the text restates the third version's content in full, "so that no protection depends on a cross-file pointer" | the decision stated instead (the text stands alone; log entry 142; the student's sentence on marks). The sentence on restating in full is the requirement now, and it is not met yet (11.3, 11.4) |
| [4th 652] | the row C1 of section 17, with three options and a recommendation of option 2 or 3 | the row leaves Group A, or shows the decision |
| [4th 711] | C1 named among the decisions of Group A that are recorded after the approval | C1 is recorded already (entry 142) |
| [4th 3] | the third version's file named as the approved plan in force | true until the student approves a new text; it changes with the approval and not before |
| [4th 7 to 22] | a list of what changed since the third version | allowed by the student's rule, as long as no rule stands only in that list. One does, in one of its two forms: [4th 16] (no. 1 of section 3) |

### 11.3 The 30 lines that name the third version, sorted by the student's rule

The lines are those of no. 11 of section 3. I read each of them again with the text around it.

| Kind | Lines of the revised plan | Under the student's rule |
| :- | :- | :- |
| A mark of origin; the content stands beside it | 13 of the 15 marks `[3rd n]`: [4th 139, 144 (twice), 321, 323, 324, 334, 341, 385, 420, 599, 639, 711]. In words: [4th 37, 101, 186, 307, 443, 552, 679, 689] | allowed. They need one sentence of legend (what `[3rd n]` means, that it names an origin and need not be followed, and that the third version is in git at commit 6990397) |
| A mark used in place of the content | [4th 674]: the row B6 names its caveat by the mark alone ("`[3rd 447]` caveat") | the content stands at [4th 144] of the same file; the row should name the caveat in words |
| A statement that something is carried over in full | [4th 5] (all protections, in full), [4th 210] (each item keeps the exact status recorded in the third version), [4th 312] (section 3.5 restated in full), [4th 357] with its mark (the dimension `home_economy_group` restored), [4th 558] (every safeguard of section 12 retained in full) | allowed as statements of origin, if they are true. [4th 312] and [4th 357] are: all 10 points of [3rd 228 to 237] and all 7 dimensions of [3rd 258] stand in the revised plan. Three are not exactly true: [4th 5] (section 4 of this file), [4th 210] (two notes on status are lost: items o and s of section 4.2), [4th 558] (item ee of section 4.4) |
| The third version's text is needed | [4th 164]: the comparison that must never be made is called "demonstrated in Version 3 Section 0.3 and `plan_check_2b`" | the only line of the 30 that needs the other text. The numbers of that demonstration stand in the saved output of `plan_check_2b` (its lines 5, 8 and 11), a file that stays. Mending: name the saved output alone, or restate the three shares (item y) |
| The plan's own account of how it relates to the third version | [4th 3, 5, 7, 652] | 11.2 |

Counts: 13 + 1 + 1 marks are the 15 marks (the last one is the mark of [4th 357]); 8 + 4 + 1 lines in words are the 13 lines of no. 11 ([4th 5], which the third row also names, is counted in the last row); with the 4 lines of the last row and the 13 lines that hold only marks, these are the 30 lines.

The helper's inventory, which arrived after this section was first written, names the same 30 lines (section 4.5, part D) and agrees with this sorting, except that it calls the mark at [4th 674] history only. It adds three lines that mean the third version without naming it, [4th 208], [4th 212] and [4th 539]; all three only say where text comes from.

### 11.4 The 48 absent items of sections 4 and 4.5, sorted by the student's rule

The sorting into three groups is my judgement. Whether an item is taken in or dropped is decided by the student, through the text that the student approves. The items a to ee are those of sections 4.1 to 4.4. The items ff to vv came with the helper's inventory (section 4.5) and were added to the three tables when it arrived.

**Group 1: needed to carry the plan out (12 items).** Without them a step, a rule or a metric of the approved plan is missing from the fourth version, or a term that the fourth version uses has no meaning in it.

| Item | What is missing | Where it belongs in the revised plan |
| :- | :- | :- |
| c | how reported numbers per share are handled: totals and ratios are used instead of them | the unit rules of section 10, beside the rule on splits ([4th 506]) |
| g | what a tag of the month is, and what validation by blocks of time costs (no. 19) | section 7.2, before the first use of the term; [4th 16, 159, 187, 419, 445, 461] use it |
| h | the second value analysis of Stage 5 | the row of Stage 5 ([4th 341]), with the segment that computes the verdicts again |
| k | the join of the price lists' symbols to SEC companies, as a step of Stage 1 | the row of Stage 1 ([4th 335]); dimension 3 of the strata ([4th 360]) cannot be filled without it |
| dd | the metric "share of values that agree between two sources" | the metrics of accuracy ([4th 400]), which keep the distribution of differences only |
| e | under a paid Tiingo plan all analysis of entries falls inside the paid months, or the data is fetched again in a later paid month | [4th 552]; it matters only if the student returns to Tiingo |
| ee | for a source that may not be kept: the recipe is recorded, the result is not, and the report says so | [4th 564]; it matters only if such a source is ever used, and none is planned |
| ff | the columns of the long tables that every source module writes | [4th 581], where the four functions of a source module stand |
| gg | that a source which only a browser reaches gets a module whose fetch step is done by hand in the built-in browser, by the AI or by the student | [4th 599], in the sentence on sources fetched through a browser |
| hh | what the change to `student_messages.py` is for: the words given with a returned plan, and answers typed into a question dialog | the first step after approval ([4th 711]) |
| ii | what the research register holds | the row of Stage 2 ([4th 336]), or the definitions of section 0 |
| vv | that a further library is installed only when a module needs it, which is the condition of the student's permission | the rule on libraries ([4th 600]) and the rule of [4th 258] |

**Group 2: needed to read the plan truthfully, or to decide what it puts to the student (14 items).** The plan can be carried out without them. But then it states something more firmly, or as coming from someone else, than the record supports, or it does not say what it is for, or it leaves out something that a choice of the student rests on.

| Item | What is missing | Where it belongs in the revised plan |
| :- | :- | :- |
| a | where the plan differs from the student's own outline (log entry 45 records the outline; the three differences stand in the third version only) | section 4, after the table of stages |
| b | what the student asked the plan for, and the two difficulties the student named; with it the student's question, which the plan does not state (no. 23) | a short section before section 1 |
| d | that taking paired differences is the AI's choice, not the student's convention (no. 7) | the row at [4th 302] |
| f | that the figure of 12,880 presupposes a test share of 0.20 and counts stock rows as companies (no. 18) | [4th 298] and [4th 544] |
| l | PSE EDGE: nothing may be obtained by means that the website does not intentionally offer; the page names an address for requests | the row at [4th 222] |
| n | Alpha Vantage: its terms hold no clause at all on saving, on deleting or on training, which says less than "no clause forbidding"; and daily prices in full length are for paid keys only | the row at [4th 218] |
| o | that the further candidates (Stooq, Finnhub, Nasdaq Data Link, the price ranges in SEC annual reports) were named by the AI from memory; they also stand outside the student's decision (no. 7) | the row at [4th 223] |
| q | that of the earlier variant's 94 tables in git the column names of 70 were read, and not their rows | the row S17-2 at [4th 656], as the basis of the question that is put to the student there |
| s | that the statements on what research found come from a document which the student saved and which is another model's answer | [4th 471] and [4th 322], which say "student notes" and "prior notes" |
| cc | that the share of the frame with tagged SEC facts measures the skew which the student described | with item k, at Stage 1 |
| jj | what the census of the frame costs: a few hundred requests | the row of Stage 1 ([4th 335]); approval of the plan starts this stage |
| kk | where the exploration share of 20% comes from | the row at [4th 301]; the share is the student's to set |
| ll | what a lower percentile for the noise floor does | the row at [4th 304]; the percentile is the student's to set |
| mm | what the split in two steps gives and costs | option 3 of choice B2 ([4th 101], [4th 671]) |

**Group 3: history, evidence or remarks that the plan does not need (22 items).** The plan stays usable without them. For 12 of them another file of the project keeps the content (the log, the rule on delegation, the README, a saved output of a check program, or the revised plan itself); for r, git keeps the programs at commit f1b663c; 9 are kept in git only, with the third version (m, nn in part, oo, pp, qq, rr, ss, tt, uu). Two of the 22 are the reasons of rules that stand (rr, uu): the plan can be carried out without them, and they could guide a programmer where a rule does not cover a case. Where the revised plan points to the third version for one of them, the pointer should name the file in the right column instead.

| Item | What it is | Where it is kept |
| :- | :- | :- |
| i | who does each stage, with the helpers | `.claude/rules/Delegation of work.md`, which is in force on its own and which [4th 627] names |
| j | the request to correct the reading on the running list | settled; the rule stands at [4th 258] and [4th 711], the student's words in log entry 52 |
| m | Tiingo: the limits of the free plan, the exception for accounts from 250 US dollars a month, fundamentals | not kept outside git; Tiingo is a fallback only, and Stage 0 reads its terms again with a record before any use |
| p | the count of 94 providers at DBnomics | log entry 57 says that it was not found again; the revised plan states no count, so nothing unverified stands in it |
| r | the names of the earlier variant's programs | git, commit f1b663c |
| t, u, v | the student's sentences and confirmations of 2026-12-07, word for word, and the student's three picks of price sources | log entries 52 and 55 |
| w | the one contradiction that needed the student's choice and has it | log entries 53 and 55 |
| x | that the struck counts remain in the transcript | the README of the plan folder, its line 36; log entry 57 |
| y | the shares for the faulty and for the corrected "no gain" rule | the saved output of `plan_check_2b`, its lines 5, 8 and 11 |
| z | the 48% where 90% was claimed | the saved output of `plan_check_1`, its line 33 |
| aa | the precision of a floor taken from 200 and from 2,200 copies | the saved output of `plan_check_2a`, its lines 2 and 4 |
| bb | which stages gain most from a larger allowance | the table at [4th 541 to 546] shows it |
| nn | how the third version came to be | the log, entries 45 to 58, for what was found and corrected; the list of changes since the second version is in git only |
| oo | how the first readings of terms were made | git only; Stage 0 reads every terms document again with a record |
| pp | the other reading of one sentence of PSE EDGE's page | git only; the stricter reading is the one in force |
| qq | the cost column of Stages 4 and 5 | git only |
| rr | why fewer conversion steps are better | git only; the rule itself stands in section 10 |
| ss | the remark on thin strata under an unlimited key | git only |
| tt | the AI's offer to draft the request to the Philippine Stock Exchange | git only; the question to the student stands at [4th 656] |
| uu | why no program prints a price value | git only; the rule itself stands at [4th 596] |

### 11.5 Places of section 3 that bear on standing alone

All 32 places of section 3 need mending for the plan to be properly specified, whatever was decided on C1. Ten of them bear on standing alone in particular, because the third version held what is missing, or because a reader can no longer look it up there: no. 1 (a rule that stands, in one of its two forms, only in the list of changes), no. 7 (two attributions), no. 9 (the sentence of [4th 5]), no. 11 (the legend for the marks), no. 12 (the identifiers of my revision proposal, which no legend in the plan explains), no. 17 (one test request per key or per endpoint), no. 18 (the conditions of three figures), no. 19 (the tag of the month), no. 20 (no segment for the draws, where the third version had a stage "draw"), no. 23 (the student's question). Since then: the three places of section 4.5 (no. 33 to 35) need mending too. None of them bears on standing alone in particular, because the third version did not hold what is missing there.

### 11.6 What a deletion of the third version needs now

This list replaces the list of steps in section 7. The order matters: before step 2 a deletion would take the plan in force out of the working folder.

1. The revised plan is revised once more: the places of 11.2; of 11.3, the legend, [4th 164], [4th 674] and the three statements that are not exactly true; the 12 items of group 1 and the 14 items of group 2 of 11.4, each taken in, or dropped by the student knowingly; and the 35 places of sections 3 and 4.5 (the 10 errors mended; the 14 open places decided, defined or listed as choices; the 11 small points).
2. The student approves the resulting text (a log entry). Only from then on is the fourth version the plan in force.
3. The README of the plan folder (its lines 8 and 21) and the catalog (its line 25) are brought in line, and [4th 3] says that the text is approved and where the third version is kept (git, commit 6990397).
4. The third version's file is removed with `git rm` in a commit of its own, so that the removal can be found and undone.

Not affected by a deletion: `~/.claude/plans/silly-wiggling-reef.md`, the application's own copy outside the repository.
