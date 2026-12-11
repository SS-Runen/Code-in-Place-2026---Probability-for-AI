"""Write the verdict and evidence TSV files for the 48 items and test every quote against its cited line of D."""
import csv
import sys
from pathlib import Path

D_PATH = Path(sys.argv[1])
OUT_DIR = Path(sys.argv[2])

ITEM_IDS = ["item_" + c for c in "abcdefghijklmnopqrstuvwxyz"] + ["item_" + c * 2 for c in "abcdefghijklmnopqrstuv"]

V = {}
V["item_a"] = ("present", "Section 4 states the three differences from the student's own outline: list counts before the first price collection, a random draw inside the very complete stratum plus minimum draws from the rest instead of the most complete companies alone, and a value test before widening. marked: yes")
V["item_b"] = ("present", "The section Context states what the student asked the plan for (complete, accurate and precise measures for as many jurisdictions, companies and as long a period as possible; one centralized script; criteria before many tokens are spent) and the two difficulties the student named. marked: yes")
V["item_c"] = ("present", "Section 10 rule 4 states that company measures use totals and ratios instead of reported per-share figures and that a source's per-share number is never used directly as a model input; the list of changes and the check matrix repeat it. marked: yes")
V["item_d"] = ("present", "The row Equal to the best of Section 3.4 says the 50% bound is the student's delegation convention and that pairing is the AI's choice because all candidate sets are scored on the same entries. marked: yes")
V["item_e"] = ("present", "Section 11.3 on a paid Tiingo plan states that all analysis of entries must fall inside the paid months, or the data must be fetched again in a later paid month. marked: yes")
V["item_f"] = ("present", "The row n_min of Section 3.4 says that n = 12,880 presupposes a Gate-1 test share p = 0.20 and counts US stock rows before deduplication (companies are fewer); the table of Section 11.2 repeats both conditions. The figure is 12,880 where the third version said about 12,900. marked: yes (row label at line 351 says from Version 3, updated; the clause itself carries no mark)")
V["item_g"] = ("present", "The definition Month-tagging in Section 0.3 explains why any month-level series can act as a tag of the month under a split by company, and says validation by blocks of time removes it at the cost of fewer independent months; Section 7.2 repeats it. marked: yes")
V["item_h"] = ("present", "The row of Stage 5 in Section 4 runs the second value analysis via evaluate-value to recompute verdicts on the expanded sample. marked: yes")
V["item_i"] = ("present in part", "Section 15 names which helper does which kind of work (long-document-reader, many-files-reader, program-writer, data-analyst, terminal-operator, blind-checker) and the Stage 0 row names a long-document reader, but D gives no model and no effort for any helper (it points to the delegation rule instead) and has no per-stage column of who does the work. marked: yes")
V["item_j"] = ("absent", "D states the running-list rule as confirmed (line 299) but nowhere asks the student to correct that reading if wrong; the only request to correct readings (PRE-5, line 109) covers the lock readings. Searched for: running list, Running list, correct, if wrong.")
V["item_k"] = ("present", "The row of Stage 1 holds, as a step of its own, Join price-list symbols to SEC companies, populating sec_tagged_reporter; Section 19 step 4 repeats it. marked: yes")
V["item_l"] = ("present", "The PSE EDGE row of Section 1.1 says nothing may be obtained by means the website does not intentionally offer and that the page names an address for written requests. marked: yes")
V["item_m"] = ("present", "The Tiingo row of Section 1.1 states the exceptions only for accounts from 250 US dollars a month, the limits of the free plan (500 symbols a month, 50 requests an hour, 1,000 a day, 1 GB) and that fundamentals are not on the free plan. marked: yes")
V["item_n"] = ("present", "The Alpha Vantage row of Section 1.1 says No clause on saving data, on deleting it, or on training models (terms are silent on these points) and that daily prices in full length are for paid keys only. marked: yes")
V["item_o"] = ("present", "The row of Section 1.1 on further candidates says they were named by AI from memory, are not part of the student's exchange decision, and names Brazil and Finnhub (a key is on hand; its price candles are marked premium). marked: yes")
V["item_p"] = ("present", "Section 1.2 names the DBnomics provider count of 94 as unverified and omitted, and its DBnomics row says the earlier note of a count was not verified in the transcript and is measured anew in Stage 0. marked: yes")
V["item_q"] = ("present", "Choice PRE-4 (c) says that of the earlier variant's tables in git the column names of 70 of 94 were read, not their rows, and that by column names they hold no price values. marked: no")
V["item_r"] = ("present", "Section 13.4 names the earlier variant's programs in git f1b663c (download_gate.py, price_collection.py, split_tool.py, collection_coverage.py, exchange_rates.py, resolve_non_material_changes.py and others) as design references. marked: yes")
V["item_s"] = ("present", "Section 3.5 and the provenance note of Section 9 say the research summaries come from a document the student saved, an answer generated by another AI model, and AI memory; the words student notes and prior notes do not occur in D. marked: yes")
V["item_t"] = ("present in part", "Section 2 states the content of all three student statements (running list, libraries necessary for the pipeline, reproduction without violating terms) with log entries, but in other words; the student's three sentences word for word are not in D (only the phrase libraries necessary for the pipeline matches). Searched for: Leave the running, I authorize, Adjust the plan. marked: yes")
V["item_u"] = ("present", "Section 2 says the student named Yahoo Finance, PSE EDGE and Google Finance as candidates. marked: yes")
V["item_v"] = ("present", "Section 2 records the confirmed reading that implement the delegation methods means following the delegation rule for who does the work and using rows_equal_to_best.py for data selection decisions. marked: yes")
V["item_w"] = ("present", "Section 16 says one contradiction already required and received the student's choice: the price side rested on Tiingo's free plan whose terms forbid saving, and the student chose another source. marked: yes")
V["item_x"] = ("present", "Section 1.5 says the struck Tiingo counts remain in the conversation's transcript, which the AI cannot change. marked: yes")
V["item_y"] = ("present", "Section 0.3 gives the shares 0.0588, 0.0401 and 0.0425 for the faulty rule and 78.4%, 79.8% and 80.2% for the corrected rule (the third version rounded these to 78%, 80%, 80%). marked: yes")
V["item_z"] = ("present", "Section 7.3 item 3 says the 90% range of the mean alone held a new stratum's gain in only 48% of cases where 90% was claimed. marked: yes")
V["item_aa"] = ("present", "The row Placebo copies of Section 3.4 says with 200 copies the true share above the estimated floor lay between 2.8% and 9.0%, and 4.2% to 6.0% with 2,200 copies. marked: yes")
V["item_bb"] = ("present", "Section 11.2 states that the stages that gain most from a larger allowance are Stage 4 and then Stage 3; D does not frame it as the answer to a question of the student. marked: yes")
V["item_cc"] = ("present", "Section 1.4 item 3 says the share of the frame with tagged SEC facts is the size of the skew the student described; the Stage 1 row repeats it. marked: yes")
V["item_dd"] = ("present", "The metrics of Section 6 list under Accuracy the share of values that agree between two sources, shown alongside the distribution of relative differences. marked: yes")
V["item_ee"] = ("present", "Section 12 rule 2 says for no-keep sources the recipe is recorded, the result is not, and the report states that reproducibility holds only while the source serves identical content. marked: yes (section note at line 644; the passage itself has no mark)")
V["item_ff"] = ("present", "Section 13.1 lists the fixed columns of every canonical long table: source, series, entity_kind, entity_code, period_start, period_end, value_as_published, the 9-field unit_record, publication_date if stated, status_flag. marked: yes")
V["item_gg"] = ("present", "Section 13.3 says a source that only a browser reaches gets a module whose fetch step is done by hand in the built-in browser, by the AI or by the student. marked: yes")
V["item_hh"] = ("present", "Section 19 step 1 says student_messages.py gets a tested update so it also reads words typed when a plan is returned and answers typed into a question dialog. marked: yes")
V["item_ii"] = ("present", "Section 0.5 defines the research register as the register of candidate measure families recording what research found for each family, with every cited source fetched, read and dated. marked: yes")
V["item_jj"] = ("present", "The Stage 1 row gives its cost as programs and a few hundred requests, and rule 1 of Section 3.1 says list data costs a few hundred requests. marked: yes")
V["item_kk"] = ("present", "The row Exploration share of Section 3.4 gives its origin: five probes of 30 in a 750-unit batch (150 / 750 = 20%). marked: yes")
V["item_ll"] = ("present", "The row Noise floor and BH FDR of Section 3.4 says a lower noise-floor percentile lets more families pass. marked: yes")
V["item_mm"] = ("present", "Option 3 of the draw method in Section 0.2 says the two-step split uses the student's training-analysis permission fully at the cost of one more guarded set; G1-05 in Section 17 repeats it. marked: yes")
V["item_nn"] = ("present in part", "D explains why the earlier no gain comparison was invalid (line 190, the old rule) and mentions the Version 2 Tiingo counts (line 288), but for the list of changes since the second version it only points to git and log entries 45 to 58; the fault of the earlier sentence on the test set, that no helper was started for the third version, and the mistakes to be logged first are not stated. Searched for: second version, Version 2, no helper, mistake, test set. marked: yes")
V["item_oo"] = ("present", "Section 1.1 says the first readings were made in plan mode in the built-in browser and from the Alpha Vantage terms file the student attached, without fetch records. marked: yes")
V["item_pp"] = ("present", "The PSE EDGE row says one sentence can also be read as forbidding storage only when contents pass to a third person, and that the stricter reading is taken. marked: yes")
V["item_qq"] = ("present in part", "The Stage 4 row carries the cost note bounded by Gate 2 budget, which matches By budget; the Stage 5 row says analysis & widening budget, which is not the third version's Analysis folder. Searched for: Analysis folder, By budget. marked: yes (line 385 says cost notes are carried over; the rows themselves have no mark)")
V["item_rr"] = ("present", "Section 10 rule 2 gives the reason: fewer conversion steps mean fewer sources of error; an exchange rate adds noise of its own. marked: yes")
V["item_ss"] = ("present", "The table of Section 11.2, column of an unlimited key, says thin strata are thin only where the frame is thin. marked: yes")
V["item_tt"] = ("present", "The PSE EDGE row of Section 1.1 says the AI can draft the request, and choice PRE-4 (a) says AI can draft; student sends. marked: yes (the row at line 254 is marked; line 753 is not)")
V["item_uu"] = ("present", "Section 13.3 gives the rule that no program prints a price value and the reason: this serves the lock, the providers' terms, and the transcript alike. marked: yes")
V["item_vv"] = ("present", "Section 13.3 and Section 2 say a further library is installed only when a module needs it, under the student's authorization for libraries necessary for the pipeline. marked: yes")

E = [
("item_a", 400, r"""**Where this plan differs from the student's initial outline (given as opinion, carried over from Version 3 Section 4):** (1) free list counts come before the first price collection;"""),
("item_a", 400, r"""(2) Batch 1 is a designed random draw inside the very complete stratum plus minimum draws from the rest of the frame, instead of collecting the most complete companies alone; and (3) a formal value test comes before widening collection."""),
("item_b", 34, r"""A plan that finds which measures of economic and business performance are as complete, accurate, and precise as possible for as many jurisdictions and companies and as long a period as possible,"""),
("item_b", 34, r"""a flexible pipeline run from one centralized script with parameters passed by a human or an AI; and the timing, tests, metrics, and criteria that decide where collection effort goes before many tokens are spent."""),
("item_b", 35, r"""**Two structural difficulties named by the student (from Version 3 Context):** (1) Data is needed in the first place to judge which data is worth collecting."""),
("item_b", 35, r"""(2) The initial complete-data sweep will come from companies and jurisdictions with very complete records, so any value found there is skewed toward them;"""),
("item_c", 589, r"""**Totals and ratios instead of numbers per share *(from Version 3 Section 10)*:** Company fundamental measures use whole-entity **totals and ratios** (net income / assets, book equity / market cap, net share issuance) rather than reported per-share figures (`EPS`, book value per share),"""),
("item_c", 24, r"""reported per-share numbers are replaced by totals and ratios (from Version 3)"""),
("item_d", 355, r"""The `50%` bound around the best score is the student's delegation convention; **pairing is the AI's choice** *(from Version 3)* because all candidate sets are scored on the same entries;"""),
("item_e", 638, r"""every raw price and entry must be deleted when the subscription ends — **so all analysis of entries must fall inside the paid months, or the data must be fetched again in a later paid month**"""),
("item_f", 351, r"""where `n = 12,880 = 0.80 * 16,100` presupposes a Gate-1 test share `p = 0.20` and counts US stock rows before deduplication; actual companies are fewer where one issuer has multiple symbols, measured in Stage 1)"""),
("item_f", 630, r"""if `4/5` go to training (`p = 0.20`, a Gate 1 student choice) and treating stock rows as companies before deduplication, `n = 12,880` (`rho = 0`) detects `0.022` spreads single-5%"""),
("item_g", 181, r"""Any economy-level (month-level) series — even pure random noise unrelated to fundamentals — can therefore act as a **tag of the month**, letting a model memorize the common market move of each shared calendar month on training companies"""),
("item_g", 181, r"""Matched placebos measure this bias for a single family; validation by blocks of time removes it at the cost of fewer independent months"""),
("item_g", 483, r"""validation by blocks of time removes month-tagging at the price of fewer independent months."""),
("item_h", 396, r"""fetch any funded widening additions, and run the **second value analysis *(from Version 3)*** via `evaluate-value` to recompute verdicts on the expanded sample."""),
("item_i", 719, r"""Reading long terms documents against Section 0.5 criteria (`long-document-reader` in Claude Code), synthesizing primary literature across many files into the research register (`many-files-reader`),"""),
("item_i", 721, r"""Claude Code sessions follow `.claude/rules/Delegation of work.md` for Claude model and effort selection,"""),
("item_i", 389, r"""have a long-document reader check every clause against Section 0.5 and verify Section 1.1 first readings."""),
("item_k", 390, r"""**Join price-list symbols to SEC companies *(from Version 3)*** (populating `sec_tagged_reporter` and measuring the share of the frame with tagged SEC facts — the size of the skew the student described)"""),
("item_l", 254, r"""Storing contents in an electronic retrieval system or making derivative works needs prior written consent (the page names an address for written requests). **Nothing may be obtained by means the website does not intentionally offer.**"""),
("item_m", 251, r"""**Free:** `500` symbols/mo, `50` req/hr, `1,000`/day, `1` GB. Fundamentals via API: **not on the free plan**; add-on priced on request on Power"""),
("item_m", 251, r"""showing data to an AI tool requires an AI provider that does not train on user inputs. **Exceptions only for accounts from \$250/month**"""),
("item_n", 250, r"""**No clause on saving data, on deleting it, or on training models** (terms are silent on these points)."""),
("item_n", 250, r"""active & delisted listing CSVs (delisted queryable after `2010-01-01`); **daily prices in full length are for paid keys only**."""),
("item_o", 256, r"""**Additional candidate sources named by AI from memory** *(carried over from Version 3 Section 1.1; NOT part of student's 2026-12-10 exchange decision: Brazil exchange open data, Stooq, Finnhub [a key is on hand; its price candles are marked premium], Nasdaq Data Link,"""),
("item_p", 260, r"""*(Carried over from Version 3 Section 1.2, omitting the unverified DBnomics provider count of 94 that Stage 0 measures anew;"""),
("item_p", 269, r"""(provider count measured anew in Stage 0; earlier note of a count was not verified in transcript, log entry 57)"""),
("item_q", 753, r"""`(c)` Earlier variant git history (`f1b663c`): column names of `70` of `94` tables were read (not their rows; by column names they hold symbol/date metadata, no price values)"""),
("item_r", 700, r"""Earlier variant scripts in git history (`f1b663c`: `download_gate.py`, `price_collection.py`, `split_tool.py`, `collection_coverage.py`, `exchange_rates.py`, `resolve_non_material_changes.py`, and others; from Version 3) are consulted only as design references for solved problems;"""),
("item_s", 377, r"""All research summaries in Section 9 come from a document the student saved (an answer generated by another AI model,"""),
("item_s", 551, r"""*Provenance (from Version 3): All `"Said by research"` statements below come from a document the student saved (an answer generated by another AI model,"""),
("item_t", 299, r"""Running list of AI use (log entry 52): maintained solely by the student; AI adds nothing to `Running list of AI use, begun 2026-12-07.md`"""),
("item_t", 300, r"""Library installation (log entry 52): authorized for **libraries necessary for the pipeline** (installed **only when a module needs it**, compatible with Python `3.14.X`),"""),
("item_t", 302, r"""Reproducibility (log entry 55): calculations, criteria, and analysis methods reproducible perfectly and deterministically whenever possible without violating provider terms (Section 12)."""),
("item_u", 301, r"""Price-source route (log entry 55): look for another price source than Tiingo (keeping Tiingo as fallback only); student named Yahoo Finance, PSE EDGE, and Google Finance as candidates,"""),
("item_v", 298, r"""`"implement the delegation methods"` means following the delegation rule for who does the work and using `rows_equal_to_best.py` for data selection decisions"""),
("item_w", 729, r"""One contradiction already required and received the student's choice *(from Version 3)*: the plan's price side previously rested on Tiingo's free plan whose terms forbid saving its data; the student chose to look for another price source"""),
("item_x", 288, r"""remain permanently struck and play zero role in this plan. They remain in the conversation's transcript, which the AI cannot change."""),
("item_y", 190, r"""a family with zero true gain received the `"no gain"` verdict in shares of only **`0.0588`, `0.0401`, and `0.0425`**"""),
("item_y", 190, r"""whereas the corrected rule comparing `upper_90_bound < placebo_centre + delta_min` gives `"no gain"` in **`78.4%`, `79.8%`, and `80.2%`** of null cases"""),
("item_z", 495, r"""in **SIMULATED** data, the `90%` range of the mean alone held a new stratum's gain in only **`48%`** of cases where `90%` was claimed; from Version 3)"""),
("item_aa", 356, r"""with `200` copies the true share of null measures above the estimated 95th-percentile floor lay between `2.8%` and `9.0%` in `95%` of cases (`min p = 0.00498`), tightening to `4.2%`–`6.0%` with `2,200` copies"""),
("item_bb", 634, r"""**So the stages that gain most from a larger allowance are Stage 4 (scale-up and test-side sample) and Stage 3 (first batch)** *(from Version 3)*."""),
("item_cc", 283, r"""is measured in Stage 1 by joining the price listing files' symbols to the SEC company list; **its share of the frame is the size of the skew the student described**."""),
("item_dd", 461, r"""**Accuracy:** **share of values that agree between two sources** within pre-stated tolerance *(from Version 3)*, shown alongside the full distribution of relative differences"""),
("item_ee", 650, r"""*no-keep*: streamed in memory only, nothing written to disk, only terms-allowed aggregates printed; **the recipe is recorded; the result is not**, and the report explicitly states that reproducibility holds only while the source serves identical content"""),
("item_ff", 669, r"""Every canonical long table written by `process` carries the fixed columns: `source`, `series`, `entity_kind`, `entity_code`, `period_start`, `period_end`, `value_as_published`, the **9-field `unit_record`** (Section 0.4), `publication_date` (if stated by the source, else `NULL`), and `status_flag`."""),
("item_gg", 689, r"""A source that only a browser reaches gets a module whose **fetch step is done by hand in the built-in browser, by the AI or by the student**, strictly where the terms record allows saving;"""),
("item_hh", 818, r"""Give `Record tools/student_messages.py` a tested update so it also reads student words stored inside `tool_result` records (specifically words typed when a plan is returned and answers typed into a question dialog,"""),
("item_ii", 236, r"""the structured register of candidate measure families built in Stage 2 recording what peer-reviewed or institutional research found for each family, with every cited source fetched, read, and dated"""),
("item_jj", 390, r"""**1. Census of the frame** *(cost: programs; a few hundred requests, from Version 3)*"""),
("item_jj", 315, r"""Cut work where cost jumps (list data costing a few hundred requests -> sampled Batch 1 bound by allowance -> scaled collection)"""),
("item_kk", 354, r"""Origin *(from Version 3)*: five probes of `30` in a `750`-unit batch (`150 / 750 = 20%`)."""),
("item_ll", 357, r"""**Lower noise-floor percentile -> more families pass** *(from Version 3)*"""),
("item_mm", 122, r"""Trade-off *(from Version 3)*: Option (3) uses the student's training-analysis permission fully, at the cost of one more guarded set."""),
("item_nn", 7, r"""whose own changes from the second version are recorded in git commit `6990397` and log entries 45 to 58)"""),
("item_nn", 190, r"""Comparing the ends of a real family's 90% range directly against $\pm$ the noise floor is mathematically invalid"""),
("item_nn", 288, r"""Tiingo ticker-list counts taken before reading Tiingo's free-plan terms in Version 2 remain permanently struck"""),
("item_oo", 246, r"""First readings by Claude Fable 5.2 in plan mode on 2026-12-07 in the built-in browser and from the Alpha Vantage terms file the student attached (layperson readings, no fetch records yet;"""),
("item_pp", 254, r"""One sentence can also be read as forbidding storage only when contents pass to a third person; the stricter reading is taken"""),
("item_qq", 395, r"""**4. Scale-up & test-side bookkeeping** *(bounded by Gate 2 budget)*"""),
("item_qq", 396, r"""**5. Gaps, biases, widening, & Gate 3+** *(analysis & widening budget)*"""),
("item_rr", 583, r"""**Fewer conversion steps mean fewer sources of error; an exchange rate adds noise of its own.**"""),
("item_ss", 630, r"""**Thin strata are thin only where the frame is thin *(from Version 3)*.**"""),
("item_tt", 254, r"""Usable only with exchange's written consent (`PRE-4`; AI can draft the request)"""),
("item_tt", 753, r"""`(a)` PSE EDGE: decide whether to ask the exchange for written consent (AI can draft; student sends);"""),
("item_uu", 686, r"""No program ever prints a price provider's individual price value or single-security series; stdout reports aggregate counts and multi-company statistics only. **This serves the lock, the providers' terms, and the transcript alike.**"""),
("item_vv", 690, r"""**A further library is installed ONLY when a module needs it**, strictly under the student's authorization for libraries necessary for the pipeline (compatible with Python `3.14.X`),"""),
("item_vv", 300, r"""authorized for **libraries necessary for the pipeline** (installed **only when a module needs it**, compatible with Python `3.14.X`)"""),
]

ALLOWED = {"present", "present in part", "absent", "cannot tell"}
lines = D_PATH.read_text(encoding="utf-8").split("\n")
problems = []
assert len(ITEM_IDS) == 48 and len(set(ITEM_IDS)) == 48
if set(V) != set(ITEM_IDS):
    problems.append(("verdict ids differ", sorted(set(V) ^ set(ITEM_IDS))))
for item_id in ITEM_IDS:
    verdict, note = V[item_id]
    if verdict not in ALLOWED:
        problems.append((item_id, "bad verdict"))
    if "\t" in note or "\n" in note:
        problems.append((item_id, "tab or newline in note"))
    if verdict in ("present", "present in part") and not any(e[0] == item_id for e in E):
        problems.append((item_id, "no evidence row"))
for item_id, line_no, quote in E:
    words = len(quote.split())
    if not (5 <= words <= 45):
        problems.append((item_id, line_no, "word count", words))
    if quote not in lines[line_no - 1]:
        problems.append((item_id, line_no, "quote not on line"))
    if "\t" in quote or "\n" in quote:
        problems.append((item_id, line_no, "tab or newline in quote"))
if problems:
    for p in problems:
        print("problem", p)
    sys.exit(1)
with open(OUT_DIR / "items verdicts.tsv", "w", encoding="utf-8", newline="") as f:
    f.write("id\tverdict\tnote\n")
    for item_id in ITEM_IDS:
        f.write(f"{item_id}\t{V[item_id][0]}\t{V[item_id][1]}\n")
with open(OUT_DIR / "items evidence.tsv", "w", encoding="utf-8", newline="") as f:
    f.write("id\tline\tquote\n")
    for item_id, line_no, quote in sorted(E, key=lambda e: ITEM_IDS.index(e[0])):
        f.write(f"{item_id}\t{line_no}\t{quote}\n")
print("written verdict rows", len(ITEM_IDS), "evidence rows", len(E))
