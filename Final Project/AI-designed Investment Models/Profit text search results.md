# Profit text search: results

Written by the AI (Claude Fable 5.2) on 2026-11-25 at 22:41, on the student's orders of 19:52 (decision record, entry 189) and 22:30 (entry 229). Nobody but the AI has checked it.

How to read it:

- **What it answers.** For which companies a profit, as the student defined it ("Define profit for a period as profits after all deductions for the period are applied."), can be found in what the company disclosed.
- **Checked numbers.** A number followed by an id such as [P1] is counted again from the tables by `Checks/check_profit_text_search.py`.
- **Limits.** For a company found by the text search, the tables hold the row of the report that shows the bottom line, not a profit value per period. No company was removed from any data set. No measure was related to a share price.

## 1. Where profit was found

| | Companies |
|---|---|
| In the list of companies | 21,317 [P1] |
| Profit in tagged facts for at least one fiscal year | 15,572 [P2] |
| Profit in tagged facts for other periods only | 1,412 [P3] |
| Together, by tags | 16,984 [P4] |
| No profit in tagged facts | 4,333 [P5] |
| Of these, searched in the text of their reports | 2,533 [P6] |
| Of these, not searched: issuers of asset-backed securities, of which only a sample of 30 was read | 1,800 [P7] |

## 2. The text search, in three passes

1. **First run** (20:12 to 22:26): up to four reports per company, in a fixed order. Bottom line found for 2,236 [P10]; none found for 283 [P11]; not fetched for 14 [P12].
2. **Second fetch** (22:31): the reports that the first run could not fetch, for 15 [P13] companies; a bottom line was found for 8 [P14] of them. Two reports are larger than the limit of 80 MB and were not read.
3. **Reading** (22:33 to 22:40): the AI read the kept rows of every "found" company whose rows did not pass a stricter rule, and fetched 53 reports again (35 of them a third time for the rows of their income statements, 5 opened by hand). Each judgement, with its basis, is a row of `Ad hoc/2026-11-25 Profit search/judgements after reading.tsv` (128 [P51] rows).

## 3. Result, by class

Table: `Processed data/Company profit/Text search/companies by class.tsv` (one row per company, with the class, its basis and the address of the report).

| Class | Companies |
|---|---|
| Bottom line in the text, plain row (by rule) | 2,148 [P21] |
| Bottom line in the text, confirmed by the AI's reading | 79 [P22] |
| Bottom line under another name (distributable income; change in net assets or capital from operations; profit after taxation), confirmed by reading | 12 [P23] |
| Bottom line under a name the search missed, seen on reading again | 5 [P24] |
| **Together: a bottom line stands in a report** | **2,244 [P20]** |
| No bottom line seen; trusts, certificates and issuers of asset-backed securities by name, report without the words of an income statement; not opened one by one | 255 [P31] |
| No bottom line seen in the report read again | 20 [P32] |
| Statements on the liquidation basis (no income statement) | 5 [P33] |
| The report holds no financial statements | 3 [P34] |
| The bottom-line row holds no amount | 1 [P35] |
| Not settled | 3 [P36] |
| Not read: report larger than 80 MB | 2 [P37] |
| **Together: no profit found** | **289 [P30]** |

With the companies found by tags, a profit is disclosed, by tag or in the text, for 19,228 [P50] of the 21,317 [P1] companies.

## 4. The list of companies with no profit found

**Note added by the AI at 23:30 on 2026-11-25:** a second, wider list exists since 22:50: `Processed data/Essential items/companies left out (list only, nothing was cut).tsv`, 2,084 companies under the student's rule on net income (decision record, entries 231 and 232). It holds 284 of the 289 below (not the 3 not settled and the 2 too large to read) and the 1,800 unread issuers of asset-backed securities. Where the two lists differ, the wider one is the list of companies left out; this one stays as the record of the text search.

`Processed data/Company profit/Text search/companies with no profit found (list only, nothing was cut).tsv`, 289 [P38] rows. By group: 199 [P40] file annual reports and have no tagged facts; 57 [P41] have tagged facts without a profit; 30 [P42] are the sample of asset-backed issuers; 3 [P43] are foreign filers or file quarterly reports only.

**It is a list only.** The student's order is to remove a company whose profit cannot be calculated from disclosed figures. The AI did not remove any: the list of companies is not cut and the master split is not made again (decision record, entry 191). Whether these 289, and the 1,800 [P7] unread issuers of asset-backed securities, are left out is the student's decision.

## 5. Doubts and limits

- **No profit values from the text.** For the 2,244 [P20] companies the search shows that a bottom line is disclosed. Reading the amount of each period out of the text was not built.
- **One to four reports per company.** A company in the list of section 4 may show a profit in a report that was not read.
- **255 were not opened one by one.** They were sorted by their names and by the lack of the words of an income statement in the report read. A keyed sample of 14 was listed by name earlier (entry 226) and all were trusts that pass on payments.
- **The plain-row rule can be wrong.** 2,148 companies were accepted by rule, not by reading. The rule was checked only on the 96 companies it did not accept.
- **Names the search missed:** "Profit" alone, "Profit after taxation", "Net decrease in assets resulting from operations", "Increase (decrease) in net assets from operations", "Total comprehensive loss", "Net increase/(decrease) in capital resulting from operations". The search tool was not changed.
- **Three companies are not settled** (a royalty trust and two funds), and two reports were too large to fetch.
- **A fault of the AI's script at 22:35:** it did not find 53 files it had just fetched and wrote "not fetched" for all. The wrong table is kept under a name that says so; the files were read from disk in a second run and deleted through the gate.
