# Coverage and spreads: what each group of companies reports, and how far apart the groups lie

Written by the AI (Claude Fable 5.2) on 2026-11-25 at 19:41, on the student's order of 19:38 (decision record, entries 173 and 174). Nobody but the AI has checked it.

> **Pointer added at 09:06 on 2026-11-26 (nothing else in this document was changed):** the one list of the measures in use, with what was dropped and what is still open, is section 13 of `Measures catalogue.md`. Where this document says something else about which measures are in use, section 13 and the later rulings it cites count; an audit of the links between the measure documents is in `Ad hoc/2026-11-26 Audit of measure documentation (by a helper agent).md`.

How to read it:

- **No share price is used anywhere.** The analysis describes the data. It cannot say which treatment of banks and insurers predicts better.
- **The data:** every annual report (form 10-K) in the 18 [V0] SEC statement files on disk: the first quarter of each year from 2010 to 2026, and the third quarter of 2026. Most companies file their annual report in the first quarter, so each company appears about once a year. The figures of each report were extracted by `Ad hoc/2026-11-25 Coverage and spreads/extract_annual_items.py`.
- **Checked numbers.** Every number followed by an id such as [V12] is computed again by `Checks/check_coverage_and_spreads.py`.
- **Groups** by the first two digits of the industry code: banks and lenders (60, 61); insurers (63, 64); other finance (62, 65, 67); all other companies; no code.

## 1. Your rulings of 19:38

- **"Analyze coverage and spreads."** Done below.
- **"Restore the share count as a column."** The number of shares is an item again; this reverses your answer of 19:31. The company items are now ten: net income, total assets, equity, cash from operations, share pay, buybacks, capital expenditure, purchase obligations off the balance sheet, lease liabilities, and the number of shares. With it, a company's market value can be formed again where the number is reported, so the question form "Price per profit" is answerable for those companies.
- **Your goal, in your words:** "to include as many unique and independent or informative features as possible." The AI records it as the aim that the choice of treatment serves. Whether features are unique or independent of each other was not analysed; section 5 says what such an analysis would be.

## 2. How many annual reports there are

| | Banks and lenders | Insurers | Other finance | All other companies | No code |
|---|---|---|---|---|---|
| Annual reports, all files | 7,324 [V1] | 2,284 [V2] | 10,148 [V3] | 46,845 [V4] | 492 [V5] |
| Of these, in the file of early 2012 | 617 [V6] | 164 [V7] | 700 [V8] | 3,296 [V9] | 1 [V10] |
| Of these, in the file of early 2026 | 441 [V11] | 131 [V12] | 709 [V13] | 2,826 [V14] | 155 [V15] |

## 3. Coverage: the percentage of a group's annual reports that hold each item

**Note added by the AI at 23:30 on 2026-11-25 (decision record, entries 232 and 244).** These percentages count one exact tag on the face of the statements, per annual report. They are not the share of companies that disclose the item: a company that states the item under another tag, under a tag of its own, or only in the text has no figure here. The AI's table of entry 226 was read as the second and should not be. Counted per company over every tag of an item, the gaps are far smaller: `Essential items by company.md`, sections 1 and 2.

| | Banks and lenders | Insurers | Other finance | All other companies | No code |
|---|---|---|---|---|---|
| Net income | 90 [V16] | 88 [V17] | 80 [V18] | 91 [V19] | 78 [V20] |
| Total assets | 100 [V21] | 99 [V22] | 96 [V23] | 99 [V24] | 99 [V25] |
| Shareholders' equity | 94 [V26] | 93 [V27] | 81 [V28] | 91 [V29] | 85 [V30] |
| Cash from operations | 80 [V31] | 86 [V32] | 77 [V33] | 84 [V34] | 93 [V35] |
| Share-pay expense | 68 [V36] | 52 [V37] | 42 [V38] | 78 [V39] | 4 [V40] |
| Buybacks | 53 [V41] | 58 [V42] | 32 [V43] | 35 [V44] | 31 [V45] |
| Capital expenditure | 76 [V46] | 48 [V47] | 18 [V48] | 71 [V49] | 0 [V50] |
| Lease liabilities | 11 [V51] | 5 [V52] | 8 [V53] | 0 [V54] | 1 [V55] |
| Purchase obligations off the balance sheet | 0 [V56] | 0 [V57] | 0 [V58] | 0 [V59] | 0 [V60] |
| Number of shares | 72 [V61] | 64 [V62] | 58 [V63] | 72 [V64] | 87 [V65] |
| Revenue (either of two tags) | 13 [V66] | 96 [V67] | 50 [V68] | 60 [V69] | 1 [V70] |
| Gross profit | 2 [V71] | 1 [V72] | 3 [V73] | 42 [V74] | 0 [V75] |
| Operating income | 6 [V76] | 16 [V77] | 50 [V78] | 89 [V79] | 3 [V80] |
| Net interest income | 90 [V81] | 2 [V82] | 10 [V83] | 8 [V84] | 0 [V85] |
| Provision for loan losses | 25 [V86] | 1 [V87] | 2 [V88] | 0 [V89] | 0 [V90] |
| Non-interest income | 87 [V91] | 0 [V92] | 2 [V93] | 0 [V94] | 2 [V95] |
| Non-interest expense | 87 [V96] | 0 [V97] | 3 [V98] | 0 [V99] | 0 [V100] |
| Deposits | 82 [V101] | 2 [V102] | 1 [V103] | 0 [V104] | 1 [V105] |
| Premiums earned | 1 [V106] | 68 [V107] | 0 [V108] | 0 [V109] | 0 [V110] |
| Claims and benefits to policyholders | 1 [V111] | 58 [V112] | 0 [V113] | 0 [V114] | 0 [V115] |

**Coverage of whole sets of items** (a report counts only if it holds every item of the set):

| | Banks and lenders | Insurers | Other finance | All other companies | No code |
|---|---|---|---|---|---|
| The four items nearly all report | 71 [V116] | 73 [V117] | 58 [V118] | 72 [V119] | 68 [V120] |
| Those four with share pay and buybacks (your six) | 29 [V121] | 26 [V122] | 15 [V123] | 23 [V124] | 1 [V125] |
| The four with capital expenditure (free cash flow can be computed) | 56 [V126] | 37 [V127] | 12 [V128] | 52 [V129] | 0 [V130] |
| Measures of ordinary companies: revenue, gross profit, operating income | 1 [V131] | 1 [V132] | 1 [V133] | 25 [V134] | 0 [V135] |
| Bank items: net interest income, non-interest income and expense, deposits | 79 [V136] | 0 [V137] | 0 [V138] | 0 [V139] | 0 [V140] |
| Insurer items: premiums earned, claims and benefits | 1 [V141] | 50 [V142] | 0 [V143] | 0 [V144] | 0 [V145] |

What the tables show:

- **The four core items are each reported by most, but all four together by six to seven reports in ten.** A treatment that needs all four at once loses the rest, in every group.
- **Your six items together are held by 15% to 29% of the reports in the four groups with a code, and by almost none without a code,** because share pay and buybacks are often not reported. Whether "not reported" means zero decides how much is lost here; that reading is still open.
- **The measures of ordinary companies** (revenue, gross profit, operating income) are held together by a quarter of ordinary companies' reports and by about 1% of banks' and insurers'.
- **The bank items are held together by about eight in ten bank reports** and by no one else; the insurer items by half of the insurers' reports.
- **"Other finance" has neither set.** It is covered by the core items only.

**A limit that changes how two rows must be read.** The statement files hold only the numbers on the face of the financial statements, not those in the notes. Lease liabilities in total and purchase obligations off the balance sheet are mostly given in the notes. Their rows above are therefore near zero, although the SEC's wider interface showed 4,076 and 287 companies reporting them for 2024 (`Measures catalogue.md`, checks F20 and F21). **The two off-balance-sheet items you ruled must stay in cannot be taken from these files;** they would have to come from the SEC's notes files or its interface for single facts.

## 4. Spreads: the same ratio in each group

For each ratio the table gives the middle value and the two values that fence in the middle half of a group's reports.

| Ratio, in percent of total assets | Group | Annual reports | A quarter lie below | Middle value | Three quarters lie below |
|---|---|---|---|---|---|
| Net income (return on assets) | banks and lenders | 6,603 [V146] | 0.5 [V147] | 0.9 [V148] | 1.2 [V149] |
| Net income (return on assets) | insurers | 2,011 [V150] | 0.3 [V151] | 1.7 [V152] | 3.7 [V153] |
| Net income (return on assets) | other finance | 7,735 [V154] | -2.0 [V155] | 0.9 [V156] | 3.7 [V157] |
| Net income (return on assets) | all other companies | 42,068 [V158] | -29.5 [V159] | -0.5 [V160] | 5.5 [V161] |
| Cash from operations | banks and lenders | 5,856 [V162] | 0.8 [V163] | 1.3 [V164] | 1.8 [V165] |
| Cash from operations | insurers | 1,959 [V166] | 1.0 [V167] | 3.0 [V168] | 6.1 [V169] |
| Cash from operations | other finance | 7,555 [V170] | -0.4 [V171] | 2.7 [V172] | 5.9 [V173] |
| Cash from operations | all other companies | 38,897 [V174] | -15.2 [V175] | 4.9 [V176] | 10.8 [V177] |
| Net income less cash from operations (accruals) | banks and lenders | 5,429 [V178] | -1.0 [V179] | -0.4 [V180] | -0.1 [V181] |
| Net income less cash from operations (accruals) | insurers | 1,770 [V182] | -3.5 [V183] | -1.5 [V184] | -0.1 [V185] |
| Net income less cash from operations (accruals) | other finance | 6,554 [V186] | -4.9 [V187] | -2.3 [V188] | 0.6 [V189] |
| Net income less cash from operations (accruals) | all other companies | 36,309 [V190] | -13.8 [V191] | -6.2 [V192] | -2.1 [V193] |
| Shareholders' equity | banks and lenders | 6,856 [V194] | 8.9 [V195] | 10.6 [V196] | 12.6 [V197] |
| Shareholders' equity | insurers | 2,120 [V198] | 12.2 [V199] | 23.0 [V200] | 33.3 [V201] |
| Shareholders' equity | other finance | 7,960 [V202] | 3.1 [V203] | 31.1 [V204] | 51.7 [V205] |
| Shareholders' equity | all other companies | 42,152 [V206] | 20.9 [V207] | 43.2 [V208] | 67.2 [V209] |
| Share-pay expense, where reported | banks and lenders | 4,986 [V210] | 0.0 [V211] | 0.0 [V212] | 0.1 [V213] |
| Share-pay expense, where reported | insurers | 1,194 [V214] | 0.1 [V215] | 0.2 [V216] | 0.5 [V217] |
| Share-pay expense, where reported | other finance | 4,230 [V218] | 0.1 [V219] | 0.2 [V220] | 0.6 [V221] |
| Share-pay expense, where reported | all other companies | 36,226 [V222] | 0.5 [V223] | 1.2 [V224] | 4.4 [V225] |
| Buybacks, where reported | banks and lenders | 3,874 [V226] | 0.0 [V227] | 0.1 [V228] | 0.4 [V229] |
| Buybacks, where reported | insurers | 1,325 [V230] | 0.1 [V231] | 0.5 [V232] | 1.7 [V233] |
| Buybacks, where reported | other finance | 3,246 [V234] | 0.1 [V235] | 0.5 [V236] | 2.5 [V237] |
| Buybacks, where reported | all other companies | 16,526 [V238] | 0.2 [V239] | 1.5 [V240] | 4.9 [V241] |
| Capital expenditure, where reported | banks and lenders | 5,586 [V242] | 0.1 [V243] | 0.1 [V244] | 0.2 [V245] |
| Capital expenditure, where reported | insurers | 1,093 [V246] | 0.1 [V247] | 0.2 [V248] | 0.8 [V249] |
| Capital expenditure, where reported | other finance | 1,778 [V250] | 0.2 [V251] | 0.6 [V252] | 1.6 [V253] |
| Capital expenditure, where reported | all other companies | 33,060 [V254] | 0.8 [V255] | 2.1 [V256] | 4.6 [V257] |
| Free cash flow, where capital expenditure is reported | banks and lenders | 4,506 [V258] | 0.8 [V259] | 1.2 [V260] | 1.7 [V261] |
| Free cash flow, where capital expenditure is reported | insurers | 952 [V262] | 1.4 [V263] | 3.7 [V264] | 6.6 [V265] |
| Free cash flow, where capital expenditure is reported | other finance | 1,498 [V266] | -1.6 [V267] | 3.4 [V268] | 9.5 [V269] |
| Free cash flow, where capital expenditure is reported | all other companies | 27,933 [V270] | -14.6 [V271] | 1.4 [V272] | 7.3 [V273] |
| Net income in percent of equity (return on equity), where equity is positive | banks and lenders | 6,215 [V274] | 5.3 [V275] | 8.4 [V276] | 11.0 [V277] |
| Net income in percent of equity (return on equity), where equity is positive | insurers | 1,869 [V278] | 3.0 [V279] | 8.7 [V280] | 13.4 [V281] |
| Net income in percent of equity (return on equity), where equity is positive | other finance | 5,248 [V282] | -3.3 [V283] | 3.7 [V284] | 10.6 [V285] |
| Net income in percent of equity (return on equity), where equity is positive | all other companies | 33,388 [V286] | -37.9 [V287] | 1.6 [V288] | 13.4 [V289] |

What the table shows:

- **Banks are packed closely together; ordinary companies are spread wide.** For net income against assets, the middle half of banks lies within less than one percentage point; for ordinary companies it spans from a large loss to a modest profit.
- **The same number means different things.** A return on assets of 1% is typical for a bank and low for a profitable ordinary company. Put on one scale, the two groups would not be compared like with like.
- **Equity against assets** has its middle value near a tenth for banks and near four tenths for ordinary companies. Return on equity, which divides by equity, is therefore lifted for banks by how they are financed.
- **Share pay, buybacks and capital expenditure are tiny against a bank's assets,** because a bank's assets are so large.
- **Many ordinary companies in the files lose money:** the middle value of their return on assets is below zero. The files include very small companies.

## 5. What this says about the treatments

The AI recommends none. The numbers are facts; the weighing is yours.

| Treatment | What coverage shows | What the spreads show |
|---|---|---|
| In, on one set of items for all | only the four core items are widely held; sets with more items lose most reports | the groups lie on different scales, so one scale mixes them |
| A group apart, or separate columns | bank and insurer items are well filled inside their groups; "other finance" has none | inside a group the reports lie close together, most of all for banks |
| Left out | the list loses the three finance groups, about three reports in ten | the remaining group is the widest spread of all |

**For your goal of many unique and informative features:** separate columns keep the most items, since each group keeps its own. Whether those items are unique, that is, whether one repeats what another already says, is analysed in section 7, which you ordered afterwards.

## 6. Limits

- **One quarter in four.** Companies whose annual report falls in another quarter are missing. Fetching the other 49 files again would complete it.
- **One tag per item.** A company that reports an idea under another tag counts as not reporting it. Net income and cash from operations each have variants that were not counted.
- **Face of the statements only,** as section 3 says.
- **Pooled over 17 years.** Tags changed over time; the tables do not show that.
- **The grouping and the choice of items and ratios are the AI's.**
- **The first fact of each item was taken** where a report held more than one for the same date.

## 7. How much the items repeat each other

Added at 19:44, on your order of 19:42 (decision record, entries 177 and 178). No share price is used. Numbers with ids such as [X1] are computed again by `Checks/check_item_overlap.py`.

**What was measured.** Each item was first divided by the company's total assets, so that the size of the company does not drive everything; size itself is kept as one feature. For every pair of features, among the annual reports of a group that hold both, the script computes how far the two put the reports in the same order: the **rank agreement**. It runs from −1 (one rises exactly as the other falls) through 0 (no agreement) to 1 (the same order). A pair near 1 or −1 mostly repeats itself; a pair near 0 tells two different things.

| Group | Features | Pairs computed | Agreement of 0.8 or more | 0.5 to 0.8 | Below 0.5 |
|---|---|---|---|---|---|
| All other companies | 12 [X1] | 66 [X2] | 4 [X3] | 10 [X4] | 52 [X5] |
| Banks and lenders | 13 [X22] | 78 [X23] | 1 [X24] | 3 [X25] | 74 [X26] |
| Insurers | 11 [X43] | 55 [X44] | 2 [X45] | 5 [X46] | 48 [X47] |
| Other finance | 11 [X64] | 55 [X65] | 1 [X66] | 7 [X67] | 47 [X68] |

**All other companies: the eight pairs that agree most**

| Pair of features | Rank agreement | Annual reports with both | Note |
|---|---|---|---|
| cash from operations and free cash flow | 0.94 [X6] | 27,933 [X7] | one is computed from the other |
| net income and operating income | 0.93 [X8] | 38,044 [X9] |  |
| cash from operations and operating income | 0.83 [X10] | 35,170 [X11] |  |
| free cash flow and operating income | 0.81 [X12] | 25,970 [X13] |  |
| net income and cash from operations | 0.79 [X14] | 36,309 [X15] |  |
| net income and free cash flow | 0.78 [X16] | 26,086 [X17] |  |
| revenue and gross profit | 0.66 [X18] | 12,298 [X19] |  |
| size (total assets) and operating income | 0.58 [X20] | 41,500 [X21] |  |

**Banks and lenders: the eight pairs that agree most**

| Pair of features | Rank agreement | Annual reports with both | Note |
|---|---|---|---|
| cash from operations and free cash flow | 0.97 [X27] | 4,506 [X28] | one is computed from the other |
| cash from operations and accruals | -0.67 [X29] | 5,429 [X30] | one is computed from the other |
| free cash flow and accruals | -0.66 [X31] | 4,299 [X32] |  |
| non-interest income and non-interest expense | 0.61 [X33] | 6,276 [X34] |  |
| net interest income and non-interest expense | 0.45 [X35] | 6,321 [X36] |  |
| net income and cash from operations | 0.38 [X37] | 5,429 [X38] |  |
| net income and free cash flow | 0.38 [X39] | 4,299 [X40] |  |
| equity and deposits | -0.37 [X41] | 5,743 [X42] |  |

**Insurers: the eight pairs that agree most**

| Pair of features | Rank agreement | Annual reports with both | Note |
|---|---|---|---|
| cash from operations and free cash flow | 0.99 [X48] | 952 [X49] | one is computed from the other |
| premiums earned and claims and benefits | 0.93 [X50] | 1,140 [X51] |  |
| net income and free cash flow | 0.61 [X52] | 889 [X53] |  |
| net income and cash from operations | 0.61 [X54] | 1,770 [X55] |  |
| equity and premiums earned | 0.58 [X56] | 1,468 [X57] |  |
| cash from operations and accruals | -0.54 [X58] | 1,770 [X59] | one is computed from the other |
| cash from operations and premiums earned | 0.50 [X60] | 1,352 [X61] |  |
| net income and equity | 0.49 [X62] | 1,909 [X63] |  |

**Other finance: the eight pairs that agree most**

| Pair of features | Rank agreement | Annual reports with both | Note |
|---|---|---|---|
| cash from operations and free cash flow | 0.97 [X69] | 1,498 [X70] | one is computed from the other |
| cash from operations and operating income | 0.77 [X71] | 4,318 [X72] |  |
| free cash flow and operating income | 0.77 [X73] | 1,016 [X74] |  |
| net income and operating income | 0.70 [X75] | 4,302 [X76] |  |
| net income and free cash flow | 0.66 [X77] | 1,343 [X78] |  |
| size (total assets) and operating income | 0.59 [X79] | 4,891 [X80] |  |
| net income and cash from operations | 0.53 [X81] | 6,554 [X82] |  |
| share pay and revenue | 0.52 [X83] | 2,994 [X84] |  |

What the tables show:

- **Most pairs agree weakly.** In every group, more than three quarters of the pairs lie below 0.5. By this measure most of the features tell different things.
- **Free cash flow mostly repeats cash from operations** in every group, with agreement of 0.94 or more. That is partly by construction: free cash flow is cash from operations less capital expenditure, and capital expenditure is small against it for most companies. You ruled that free cash flow stays in; as a feature beside cash from operations it adds little that is new.
- **For ordinary companies, operating income mostly repeats net income** and, less strongly, cash from operations.
- **For insurers, claims mostly repeat premiums:** an insurer with many premiums against its assets has many claims too. Their ratio would carry what the pair does not.
- **Banks' features repeat each other least.** Apart from free cash flow, no pair reaches 0.8.

What this does not show:

- **Independent is not the same as informative.** A feature that agrees with no other may still say nothing about share prices; that needs prices and was not analysed.
- **Agreement across companies, not over time.** The reports of all years are pooled. Two features can order companies alike and still move apart from year to year within one company.
- **Only pairs.** A feature can repeat a combination of several others without agreeing strongly with any single one.
- **Limits of section 6 hold here too:** one quarter in four, one tag per item, the face of the statements only. The economy series and the price features are not part of this table.
- **The features, the division by total assets and the thresholds of 0.5 and 0.8 are the AI's choices.**

