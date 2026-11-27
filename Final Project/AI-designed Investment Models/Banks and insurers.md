# Banks and insurers: how their measures differ

Written by the AI (Claude Fable 5.2) on 2026-11-25 at 19:26, on the student's request of 19:24:28 (decision record, entries 153 and 159). Nobody but the AI has checked it.

> **Pointer added at 09:06 on 2026-11-26 (nothing else in this document was changed):** the one list of the measures in use, with what was dropped and what is still open, is section 13 of `Measures catalogue.md`. Where this document says something else about which measures are in use, section 13 and the later rulings it cites count; an audit of the links between the measure documents is in `Ad hoc/2026-11-26 Audit of measure documentation (by a helper agent).md`.

How to read it:

- **The explanations in sections 1 and 3 are from the AI's memory (M).** No standard or textbook was read for them.
- **The counts in section 2 are from data** (C, S053): the SEC's statement file for the third quarter of 2026. A number followed by an id such as [K1] is computed again by `Checks/check_banks_and_insurers.py`. Each count is the percentage of a group's companies that report the item for the whole company in their quarterly or annual report of that quarter.
- **Nothing here relates a measure to a share price.** The ruling on banks and insurers is yours.

## 1. Why they differ, in plain words (M)

**An ordinary company** buys or makes things, sells them, and borrows money on the side. Its statements separate the business (sales, costs, operating profit) from the financing (debt, interest). Most of the catalogue's measures lean on that separation.

**A bank** has no such separation. Money is what it sells.

- **Borrowing is its raw material.** Deposits and other borrowings are what a bank works with, as steel is for a carmaker. So "debt" is not a side matter to be set apart, and a measure such as debt against profit says something else.
- **Interest is its sales and its cost of goods.** A bank earns interest on loans and pays interest on deposits. The gap between the two, net interest income, is its nearest thing to gross profit. A bank has no "cost of goods sold" and usually reports no gross profit and no operating income.
- **Its main risk shows up as a guess about the future.** A bank sets aside money for loans it expects not to be repaid (the provision for loan losses). That figure is an estimate by management and can move profit a great deal from one year to the next.
- **Cash flow means something else.** For a bank, taking deposits and making loans are cash flows of the business itself. "Cash from operations" is reported, but it swings with the volume of lending and does not show cash that owners could take out. "Free cash flow", cash from operations less spending on buildings and machines, measures little for a bank.
- **Its balance sheet is very large against its equity,** and rules set by regulators say how much equity it must hold. Return on assets is therefore small in number, and return on equity depends strongly on how thinly the bank is financed.

**An insurer** is different again.

- **It is paid first and pays later.** Premiums come in now; claims are paid over years. The amount set aside for future claims is an estimate, like a bank's loan-loss provision.
- **It earns twice:** from underwriting (premiums less claims and costs) and from investing the premiums until claims fall due.
- **Its usual measures** are the share of premiums paid out in claims and costs, not margins on sales.

**"Other finance"** in the SEC's codes is a mixed group: brokers, real-estate companies, investment offices and shell companies. They are neither banks nor insurers and follow no single pattern.

## 2. What the data show

Companies that filed a quarterly or annual report in the third quarter of 2026: 505 [K1] banks and lenders, 131 [K2] insurers, 894 [K3] other finance, 3,954 [K4] all other companies. Each cell is the percentage of the group that reports the item.

**Items that the catalogue's measures use:**

| Item | Banks and lenders | Insurers | Other finance | All other companies |
|---|---|---|---|---|
| Revenue from contracts with customers | 13 [K14] | 14 [K15] | 14 [K16] | 50 [K17] |
| Revenue (older tag) | 16 [K10] | 89 [K11] | 31 [K12] | 29 [K13] |
| Cost of goods and services sold | 3 [K18] | 8 [K19] | 4 [K20] | 34 [K21] |
| Gross profit | 7 [K22] | 3 [K23] | 3 [K24] | 47 [K25] |
| Operating income | 20 [K26] | 24 [K27] | 57 [K28] | 88 [K29] |
| Net income | 94 [K30] | 92 [K31] | 90 [K32] | 95 [K33] |
| Cash from operations | 99 [K34] | 98 [K35] | 91 [K36] | 98 [K37] |
| Capital expenditure | 67 [K38] | 45 [K39] | 12 [K40] | 65 [K41] |
| Total assets | 99 [K42] | 100 [K43] | 98 [K44] | 100 [K45] |
| Shareholders' equity | 93 [K46] | 95 [K47] | 83 [K48] | 93 [K49] |
| Share-pay expense | 70 [K86] | 56 [K87] | 34 [K88] | 76 [K89] |
| Buybacks | 57 [K90] | 65 [K91] | 27 [K92] | 35 [K93] |

**Items of banks and of insurers:**

| Item | Banks and lenders | Insurers | Other finance | All other companies |
|---|---|---|---|---|
| Net interest income | 73 [K54] | 1 [K55] | 8 [K56] | 5 [K57] |
| Interest and dividend income | 68 [K58] | 2 [K59] | 5 [K60] | 0 [K61] |
| Non-interest income | 70 [K70] | 1 [K71] | 2 [K72] | 0 [K73] |
| Non-interest expense | 70 [K74] | 0 [K75] | 2 [K76] | 0 [K77] |
| Deposits | 65 [K66] | 1 [K67] | 1 [K68] | 0 [K69] |
| Provision for loan losses | 36 [K62] | 3 [K63] | 2 [K64] | 1 [K65] |
| Premiums earned | 1 [K78] | 73 [K79] | 0 [K80] | 0 [K81] |
| Claims and benefits to policyholders | 2 [K82] | 60 [K83] | 0 [K84] | 0 [K85] |
| Interest expense (general tag) | 6 [K50] | 30 [K51] | 9 [K52] | 14 [K53] |

What the tables show, without interpretation of causes:

- **Gross profit and operating income are mostly absent for banks and insurers.** Measures built on them (gross margin, operating margin, gross profitability) cannot be computed for most of these companies.
- **Net income, total assets, equity and cash from operations are reported by nearly all** in every group. Measures built on them can be computed everywhere; whether they mean the same is the point of section 1.
- **Banks and insurers each have items of their own** that other companies hardly ever report.
- **Revenue sits under different tags by group:** insurers mostly use the older revenue tag, other companies the newer one; banks often use neither.
- **One quarter, one tag each.** A company can report an idea under another tag than the one counted, so a low percentage does not prove that the item is missing.

## 3. What this means for the catalogue's measures (M, with the counts above)

| Measure of the catalogue | For banks | For insurers |
|---|---|---|
| Gross margin, operating margin, gross profitability | mostly cannot be computed | mostly cannot be computed |
| Net margin | computable only where a revenue figure exists; "revenue" is not one clear number for a bank | computable; revenue includes investment income |
| Return on assets | computable; much smaller in number than for other companies | computable |
| Return on equity | computable; depends strongly on how much equity regulators require | computable |
| Cash from operations, free cash flow | reported, but not cash that owners could take out | reported; shaped by the timing of premiums and claims |
| Share-pay expense, buybacks | computable as for others | computable as for others |
| Debt and its cost | not comparable: borrowing is the business | partly comparable |

**Measures commonly used for them instead** (not in the catalogue; named from memory, none defined from a source): for banks, net interest income against earning assets, costs against income, loan-loss provisions against loans, and equity against assets; for insurers, claims and costs against premiums.

## 4. The choice that is yours

The AI recommends none.

1. **Keep them in with the current measures.** Then measures that cannot be computed for them are missing, and those that can are not comparable in meaning. Your criterion "comparable across industries" is the one at stake.
2. **Keep them as a group apart.** They stay in the data and are reported separately. They are already their own stratum in the master split. With their own measures, the AI would first have to define those from sources.
3. **Leave them out.** In the master split that is 4,383 companies of the division "finance, insurance, real estate" (`Data source catalogue.md`, check D132), of which banks and insurers are a part; "other finance" would need its own ruling. Leaving a stratum out changes no other company's side.
4. **Use for all companies only what all report:** net income, assets, equity, cash from operations, share pay and buybacks.

A finer cut is possible: banks, insurers and other finance each ruled on its own.

## 5. Your ruling of 19:29:38, and what it changes

Added at 19:30 (decision record, entries 162 and 163).

**Your ruling, in your words:** "Use for all companies only what all report: net income, assets, equity, cash from operations, share pay and buybacks." The sentence is the AI's fourth option, word for word.

**A fault in the AI's wording of that option.** It says "what all report" and then lists six items. Four of them are reported by nearly all companies. Two are not:

| Item | Banks and lenders | Insurers | Other finance | All other companies |
|---|---|---|---|---|
| Share-pay expense | 70 [K86] | 56 [K87] | 34 [K88] | 76 [K89] |
| Buybacks | 57 [K90] | 65 [K91] | 27 [K92] | 35 [K93] |

(Percentage of each group's companies that report the item in the quarter.) A company that reports no share pay or no buyback may simply have had none; the data do not tell "none" from "not reported". The AI should have said so in the option. The six items stand as you ruled; whether a missing value for these two is read as zero is open.

**What the ruling does, as the AI reads it:**

- **Banks and insurers stay in,** measured like every other company, on these six items.
- **For every company, the company measures are the six items and what can be built from them alone:** net income; total assets; shareholders' equity; cash from operations (over one fiscal year and over the last four quarters, as you ruled); share-pay expense; buybacks as one measure; return on assets; return on equity; accruals (net income less cash from operations, against assets); buybacks against share pay. Whether such ratios count as "what all report" is the AI's reading; say if only the six raw items are meant.
- **No longer used for any company:** revenue; gross profit, gross margin, gross profitability; operating income and operating margin; net margin; capital expenditure and free cash flow, with free cash flow after share pay; dividends and "paid out to owners"; earnings per share; long-term debt and interest; lease liabilities and purchase obligations off the balance sheet.
- **Unchanged:** the measures of the economy, the two price outcomes, the holding periods, the master split.

**Two consequences for your earlier choices:**

- **Your fourth guess of measures** ("cash flows after off-balance-sheet items and buybacks that offset stock-based compensation") loses its off-balance-sheet part and free cash flow. What is left of it is cash from operations set beside share pay and buybacks.
- **"Price per profit",** one of your three forms of the question, needs a company's market value: its price times its number of shares. The number of shares is not among the six items. Without it, that form of the question can use the price of one share only, not the value of the company.

**Ruled at 19:31:34 (decision record, entry 165): the number of shares is not kept. Six items only.**

- **What follows for "Price per profit".** A company's market value cannot be formed. The price of one share set against the profit of the whole company is not comparable between companies, because companies have different numbers of shares: the same company with twice as many shares would show half the price. So this form of the question cannot be answered as it was worded. Changes in a share's price over time remain comparable, since they do not depend on the number of shares; your two price outcomes are of that kind.
- **Not ruled by this answer, in the AI's reading:** whether ratios built from the six items count, and whether a missing share-pay or buyback value is read as zero. The button answered the question about shares only.

## 6. Your ruling of 19:32:09: free cash flow and the off-balance-sheet measures stay in

Added at 19:32 (decision record, entries 168 and 169).

**Your ruling:** the off-balance-sheet and free cash flow measures must stay in. This changes section 5: they are no longer among the measures dropped.

**What is back in, as the AI reads it** (the measures of `Measures catalogue.md`, section 2.2, that your fourth guess rests on):

- **Free cash flow:** cash from operations less capital expenditure.
- **Free cash flow after pay in shares.**
- **Obligations off the balance sheet:** fixed future purchase payments that are not shown as debt, and lease liabilities.

> **Note added at 09:20 on 2026-11-26:** the next sentence is overtaken. The company items are ten since the ruling of 19:38 on 2026-11-25 (`Coverage and spreads.md`, section 1; `Measures catalogue.md`, section 13.2; `Measures register.tsv`).

**So the company items are now nine:** the six of section 5, plus capital expenditure, purchase obligations off the balance sheet, and lease liabilities.

**Facts to hold beside the ruling:**

| Item | Who reports it |
|---|---|
| Capital expenditure | 67 [K38] % of banks and lenders, 45 [K39] % of insurers, 12 [K40] % of other finance, 65 [K41] % of all other companies, in one quarter |
| Purchase obligations off the balance sheet | 287 companies for 2024 (`Measures catalogue.md`, check F21) |
| Lease liabilities | 4,076 companies for 2024; the tag exists only from 2019 (same document, check F20) |

- **These three are not reported by all.** The rule "only what all report" now has three exceptions that you made on purpose. For a company that does not report capital expenditure, free cash flow cannot be computed unless a missing value is read as zero; that reading is open, as it is for share pay and buybacks.
- **For banks, free cash flow measures little** (section 1, from the AI's memory): their cash flows are the business itself.
- **Off-balance-sheet obligations are reported by few companies.** A measure built on them covers a small part of the list.
- **Guarantees and pension shortfalls,** which the plan also named under this guess, have tags that the AI never looked up.

**Still dropped for every company:** revenue; gross profit and the margins; operating income; net margin; dividends; earnings per share; long-term debt and interest.

**Still open:** what becomes of "Price per profit"; whether ratios built from the items count; whether a missing value is read as zero.

## 7. Your two questions of 19:35:02

Added at 19:35 (decision record, entries 170 and 171). The AI recommends no option.

### 7.1 Can the effect of different treatments be quantified?

Yes, in three ways. The first two need no share price and are within what the AI may do now. The third relates measures to prices and needs your permission.

| Analysis | What it would show | Needs prices? | Data |
|---|---|---|---|
| **A. Coverage** | For each treatment, how many companies have a value for each measure, by group and by year. It shows what each treatment loses: companies, or measures. | no | the 18 statement files on disk, one per year and the latest |
| **B. Spreads** | For the measures that every group reports (for example profit against assets), the typical value and the spread in each group. It shows how far apart the groups lie, so whether one scale fits all. | no | the same files |
| **C. A trial on the training side** | The same simple model under each treatment, compared by its error or score on training companies that it was not fitted on. It shows whether a treatment changes predictions. | **yes** | prices, the key, and the training side of the master split; never the test side |

- **A and B describe the data.** They cannot say which treatment predicts better.
- **C is the only one that measures an effect on predictions.** It would be the first time a measure is related to a price in this project. By your rule for the test set it has to be done on training companies only, because the choice of treatment is a setting of the model.
- **A limit that holds for all three:** the 18 files cover one quarter in four. All quarters would mean fetching the other 49 again.

### 7.2 Can measures that only banks, insurers and other finance companies have be separate columns?

Yes. One table can hold three kinds of columns:

- **Columns for all companies:** the items every group reports.
- **Columns for ordinary companies:** revenue, the margins, operating income and the like. For a bank or an insurer these cells are empty.
- **Columns for banks, and columns for insurers:** for example net interest income, deposits and the provision for loan losses; premiums earned and claims. For every other company these cells are empty.
- **One column that says which group a company is in,** so that a model can tell an empty cell that means "does not apply" from one that means "not reported".

What this would mean:

- **It reverses your ruling of 19:29** ("Use for all companies only what all report"). Ordinary companies would get back the measures that ruling removed; that is yours to decide.
- **It works with your criterion "comparable across industries" in a different way:** a column that exists for one group only is not compared across groups at all; it is used inside its group.
- **Empty by design is not the same as missing.** Three states have to be kept apart: does not apply; applies but was not reported; reported as zero. The data give the third directly and the first from the group column; the second is what remains.
- **A model must be able to use such a table.** Some kinds of model handle empty cells and a group column by themselves; others need a separate fit for each group, or a rule for filling empty cells. Which kind is used is part of your model, which the AI does not propose.
- **More columns against the same sixteen years.** Each added column gives a model more freedom to fit chance patterns. The trial C above is what would show whether the added columns help or hurt.
- **How well the special columns are filled** (section 2): 65 [K66] % to 73 [K54] % of banks and lenders report the bank items counted; 60 [K83] % to 73 [K79] % of insurers report the two insurer items; "other finance" has no items of its own.
- **The definitions of the special measures** are not in the catalogue; they would have to be read from sources first.

## 8. Your ruling of 19:45:30: separate columns

Added at 19:46 (decision record, entries 180 and 181).

**Your ruling:** separate columns. It replaces "Use for all companies only what all report" (section 5). Banks, insurers and other finance companies stay in.

**The layout, as the AI reads the ruling:**

| Columns | Filled for | Holds |
|---|---|---|
| For all companies | every company | net income, total assets, equity, cash from operations, share pay, buybacks, capital expenditure and free cash flow, the two off-balance-sheet items, the number of shares |
| For ordinary companies | companies outside finance | the other company measures of `Measures catalogue.md`, section 2.2, that you have not dropped: revenue, gross profit and the margins, operating income, dividends, earnings per share, long-term debt |
| For banks and lenders | banks and lenders | their own items, for example net interest income, non-interest income and expense, deposits, the provision for loan losses |
| For insurers | insurers | their own items, for example premiums earned, claims and benefits |
| Group | every company | which of the four groups a company is in |

- **Other finance** has no columns of its own; it has the columns for all companies only.
- **An empty cell has three possible meanings,** which are kept apart: the item does not apply to the company's group; it applies and was not reported; it was reported as zero.
- **Dropped measures stay dropped:** research spending, revenue by geography, and the seven measures of the Gemini report.

**What is not settled by the ruling:**

1. **The bank and insurer measures have no definitions from sources.** Done afterwards: section 9.
2. **Where the group of a company comes from when it has no industry code** (4,490 companies in the list).
3. **Whether a missing value is read as zero,** for share pay, buybacks and capital expenditure.
4. **Where the two off-balance-sheet items come from,** since the statement files do not hold them.
5. **Features that repeat each other** (`Coverage and spreads.md`, section 7) stay in unless you remove them: free cash flow beside cash from operations; operating income beside net income; claims beside premiums.

**Facts to hold beside the ruling:**

- **More columns against the same sixteen years.** Whether the added columns help a model or let it fit chance can only be shown with prices, on the training side.
- **A model must be able to use such a table.** Which kind of model is yours to choose; the AI proposes none.
- **The master split is not affected.** Sides were set by company and industry division.

## 9. The bank and insurer measures, defined from sources

Added at 19:51, on your order of 19:49 (decision record, entries 183 and 184). Definitions are quoted from the sources read; what the data on disk can and cannot give is said beside each. The AI recommends no measure.

### 9.1 Banks

**Source read** (C, S062): Federal Deposit Insurance Corporation, "QBP Notes to Users", second quarter of 2026, the glossary of its Quarterly Banking Profile. It defines the measures for banks it insures.

| Measure | The source's definition | From the items counted in this project |
|---|---|---|
| Net interest margin | "the difference between interest and dividends earned on interest-bearing assets and interest paid to depositors and other creditors, expressed as a percentage of average earning assets" | **only in part.** Net interest income is an item; "earning assets" ("all loans and other investments that earn interest or dividend income") and their average over the period are not among the items. Net interest income against total assets can be computed and is a different, smaller number |
| Efficiency ratio | "Noninterest expense less amortization of intangible assets as a percent of net" interest income plus noninterest income (the end of the sentence was cut at a page break in the text read; the completion is from a search summary, S) | **nearly.** Non-interest expense, net interest income and non-interest income are items; the amortization of intangible assets is not, so the computed ratio is slightly higher than the source's |
| Return on equity | "bank net income (including gains or losses on securities and extraordinary items) as a percentage of average total equity capital" | **nearly.** Net income and equity are items; the source uses the average of the period, the items give the value at its end |
| Return on assets | begins "bank net income (including gains or"; the rest was cut in the text read. By the search summary (S) it is net income against average total assets | **nearly,** with the same remark on averages |
| Yield on earning assets | "total interest, dividend, and fee income earned on loans and investments as a percentage of average earning assets" | no: earning assets are missing |
| Cost of funding earning assets | "total interest expense paid on deposits and other borrowed money as a percentage of average earning assets" | no |
| Net charge-offs | "total loans and leases charged off (removed from balance sheet because of uncollectability), less amounts recovered on loans and leases previously charged off" | no: not among the items counted |
| Reserves for losses | "the allowance for loan and lease losses on a consolidated basis" | no: the provision of the year was counted (reported by a quarter of bank reports), not the allowance |

**Worked example:** JPMorgan Chase, company number 19617 [K200], fiscal 2025, in millions of dollars. It is the bank with the largest total assets among those whose annual report in the file of early 2026 holds every item needed; the rule picked it, not the AI.

- Net interest income 95,443 [K201]; non-interest income 87,004 [K202]; non-interest expense 95,640 [K203]; total assets 4,424,900 [K204].
- Net interest income against total assets: 2.16 [K205] %. This is **not** the net interest margin, which divides by average earning assets.
- Efficiency ratio without the amortization: 95,640 / (95,443 + 87,004) = 52.4 [K206] %.
- Net income against total assets at the year's end: 1.29 [K207] %; against equity: 15.7 [K208] %.
- Deposits are 57.8 [K209] % of total assets; equity is 8.2 [K210] %.

### 9.2 Insurers

**Source read** (C, S063): National Association of Insurance Commissioners, "Glossary of Insurance Terms". The association is the body of the U.S. state insurance regulators.

| Measure | The source's definition | From the items counted in this project |
|---|---|---|
| Loss ratio | "the percentage of incurred losses to earned premiums" | **yes, with a caution.** Claims and benefits to policyholders against premiums earned |
| Expense ratio | "percentage of premium income used to attain and service policies. Derived by subtracting related expenses from incurred losses and dividing by written premiums." | no: neither the expenses of writing policies nor written premiums are among the items. The source's second sentence reads oddly (it subtracts expenses from losses); the AI quotes it as it stands and does not correct it |
| Combined ratio | "an indication of the profitability of an insurance company, calculated by adding the loss and expense ratios" | no, since the expense ratio is missing |

Related terms in the same source: "Incurred Losses - sustained losses, paid or not, during a specified time period"; "Earned Premium - portion of insured's prepaid premium allocated to the insurance company's loss experience, expenses, and profit year-to-date".

**Worked example:** Prudential Financial, company number 1137774 [K211], fiscal 2025, in millions of dollars; picked by the same rule among insurers. Premiums earned 30,797 [K212]; claims and benefits 35,224 [K213]; their ratio is 114.4 [K214] %.

**The caution, shown by the example.** A ratio above 100% would mean, for an insurer of cars or houses, that claims exceeded premiums. Prudential is mainly a life insurer: its "claims and benefits" include what it pays out on savings-like policies, which are financed by investment income and not by the year's premiums (M). So the same ratio means different things for a life insurer and for a property insurer. The industry code separates the two (63 and its sub-codes); this project's groups do not.

### 9.3 What follows

- **Computable from items already counted:** for banks, the efficiency ratio (nearly), return on assets and on equity (nearly), net interest income, deposits and equity each against total assets; for insurers, claims against premiums.
- **Not computable without more items:** the net interest margin and the two yields (they need earning assets); net charge-offs; the allowance for loan losses; the expense ratio and the combined ratio.
- **Whether more tags exist for the missing items** was not looked up.
- **The sources define measures for regulated banks and insurers as legal entities.** The companies in this project are holding companies that file with the SEC; their statements follow accounting rules, not the regulators' report forms. The definitions carry over in meaning, not in every detail (M).
- **Yours to rule:** which of these measures become columns; whether "nearly" is good enough where an average or a small item is missing; whether insurers are cut into life and property.

## 10. Your ruling of 19:51:54: all computable ones become columns

Added at 19:52 (decision record, entries 186 and 187).

| Columns for banks and lenders | Built from | Remark |
|---|---|---|
| Efficiency ratio | non-interest expense / (net interest income + non-interest income) | without the amortization of intangibles; slightly higher than the FDIC's |
| Net interest income against total assets | net interest income / total assets | not the net interest margin |
| Deposits against total assets | deposits / total assets | |
| Equity against total assets | equity / total assets | built from two items that all companies have; it can stand among the columns for all |

| Column for insurers | Built from | Remark |
|---|---|---|
| Claims against premiums | claims and benefits to policyholders / premiums earned | means different things for life and for property insurers |

- **Return on assets and return on equity** are built from items that every company has, so they are columns for all companies, at the value of the year's end and not the average.
- **The AI's reading:** "computable" includes the measures marked "nearly" in section 9; you accepted them by choosing this option.
- **Not columns, because they cannot be computed from the items counted:** the net interest margin, the two yields, net charge-offs, the allowance for loan losses, the expense ratio and the combined ratio.

**Still open:** whether insurers are cut into life and property; the group of the companies without an industry code; whether a missing value is read as zero; where the two off-balance-sheet items come from; the features that repeat each other.

**No table has been built.** Building the table of companies and measures is a piece of work you have not permitted yet.

