# Essential items by company

Written by the AI (Claude Fable 5.2) on 2026-11-25 at 22:51, on the student's order of 22:42 (decision record, entry 231). Nobody but the AI has checked it.

> **Pointer added at 09:06 on 2026-11-26 (nothing else in this document was changed):** the one list of the measures in use, with what was dropped and what is still open, is section 13 of `Measures catalogue.md`. Where this document says something else about which measures are in use, section 13 and the later rulings it cites count; an audit of the links between the measure documents is in `Ad hoc/2026-11-26 Audit of measure documentation (by a helper agent).md`.

How to read it:

- **What it answers.** For total assets, equity, profit (net income), cash from operations, the number of shares and capital expenditure: for how many companies the item stands in the SEC's tagged facts, can be worked out from them, or is missing; who the companies without it are; and which companies are on the list of companies left out.
- **Checked numbers.** A number followed by an id such as [E1] is counted again by `Checks/check_essential_items.py`.
- **Limits.** "In tagged facts" means: under one of the tags listed at the top of `General tools/find_essential_items.py`, in any filing. The sets of tags are the AI's choice. The reasons given for a missing item are the AI's reading of kinds of company from their industry codes and names (M: accounting rules from memory, no standard read); no single company's report was read for this document. No company was cut from the list of companies; the master split is unchanged. No measure was related to a share price.

## 1. A correction to the table of entry 226

The percentages the student quoted (total assets 98.4%, equity 89.7%, net income 88.9%, cash from operations 82.5%) counted **one exact tag on the face of the statements, per annual report**. They are not the share of companies that disclose the item. A company that states equity as partners' capital, or a foreign company that reports under international standards, has no figure in that table and still discloses the item. Counted per company and over every tag of an item, the gaps are far smaller (section 2).

## 2. The items, for the 21,317 [E1] companies

4,177 [E3] companies have no tagged facts at all (they stopped filing before tagging was required of them, or they are issuers of asset-backed securities). For them every item below is unknown from tags. The table is for the 17,140 [E2] companies with tagged facts.

| Item | Tag | Can be worked out | Not in tagged facts |
|---|---|---|---|
| Total assets | 16,908 [E4] | 98 [E5] (the total of liabilities and equity equals it) | 134 [E6] |
| Equity (any legal form, or net assets) | 16,985 [E7] | 21 [E8] (assets minus liabilities) | 134 [E9] |
| Cash from operations | 16,860 [E10] | none | 280 [E11] |
| Number of shares or units | 16,946 [E12] | 25 [E13] (profit divided by earnings per share) | 169 [E14] |
| Capital expenditure | 13,418 [E15] | none | 628 [E16] that hold physical assets; 3,094 [E17] with no physical assets tagged |

Profit is in `Profit text search results.md`.

## 3. The student's questions, item by item

**Total assets.**
- **The meaning.** The tag's own description: "Sum of the carrying amounts as of the balance sheet date of all assets that are recognized." That is the student's meaning (money owed to the company, equipment, money, intellectual property), with one difference: intellectual property that a company developed itself is mostly not recognised as an asset; bought intellectual property is (M).
- **Plausible reasons for a missing value, and the pattern.** Of the companies that stay (section 4) and have tagged facts, 93 [E30] have no total assets in them. 59 [E36] of these have ten tags or fewer: their files hold cover-page facts only. Two kinds stand out among the names: subsidiaries that file one combined report with a parent (for example utilities), whose figures are tagged with a mark for the legal entity, and such marked facts are left out of the file of tagged facts (S006); and funding companies for asset-backed securities. The rest are trusts that hold one asset, shell companies and single cases.
- **Can it be deduced?** For 98 [E5] yes, from the total of liabilities and equity. For the others not from the files on disk. Publicly: the reports themselves state it, and the SEC's "Financial Statement and Notes" files (S004) hold the facts with the legal-entity mark. Neither was read for this.

**Equity.** The same picture: 94 [E31] of the companies that stay and have tagged facts lack it under every tag tried. The legitimate reasons the AI knows: the combined reports named above; trusts and funds that state "net assets"; partnerships and companies with members that state capital under their own names (all of these are in the set of tags, so they count as present). The AI knows no reason for a company with financial statements to have no equity figure at all (it can be negative); a missing tag here is a matter of how it was filed, not of what was disclosed.

**Net income.** Done in the profit search. 284 [E21] companies have no profit in tagged facts and none in the reports read; 1,800 [E22] issuers of asset-backed securities were not read one by one (in a sample of 30, none shows a profit). For 2,244 [E27] companies the profit stands in the text of a report and can be quoted from it, but no value was read out.

**Cash from operations.**
- **The student is right for an ordinary company:** a statement of cash flows is required, and the line is positive, negative or zero, never absent (M).
- **Legitimate reasons for a blank:** (1) investment funds that meet certain conditions may leave out the statement of cash flows; (2) trusts that hold one asset (gold, a currency, a digital coin) and royalty trusts report on a basis without that statement; (3) companies in liquidation report net assets in liquidation; (4) the combined reports named above. All M.
- **The pattern fits:** of 228 [E32] companies that stay, have tagged facts and lack it, 91 [E33] are commodity pools and one-asset trusts by industry code, and most of the rest are royalty and real-estate trusts, shell companies and files with ten tags or fewer.

**Number of shares.**
- **Can it be inferred?** From mandatory filings, yes: the cover page of every annual and quarterly report states it, the balance sheet states it, and it can be worked out from profit and earnings per share. 142 [E34] companies that stay and have tagged facts lack it; 53 [E35] are shell companies, which tag their share classes with a mark that the file of tagged facts leaves out. From the price sources on disk, no: the Tiingo files hold prices, dividends and split factors, not a number of shares.
- **Is it essential for attributing price changes?** For the price change of one share, no: the outcome is computed from prices alone. It is needed for three things: the market value of a company; the question form "Price per profit"; and telling a change in profit per share that comes from the business apart from one that comes from buybacks or newly issued shares.

**Capital expenditure.** The student's understanding is right for the tag counted: "The cash outflow associated with the acquisition of long-lived, physical assets". Spending on software and other assets without physical form has its own tags and is not in it. So a company without physical assets (3,094 [E17] show none in tagged facts) legitimately reports none. 628 [E16] show physical assets and no payment for them under the tags tried; whether they spent nothing or used another tag was not established.

## 4. Companies left out, as a list

**The student's rules (entry 231), as the AI applied them:**

| Item | The student's rule | Applied |
|---|---|---|
| Net income | companies without it are rejected | 2,084 [E20] companies are on the list: 284 [E21] with no profit found and 1,800 [E22] issuers of asset-backed securities not read one by one |
| Total assets, equity, cash from operations | removed if nothing discloses the item, or if there is no legitimate reason for it to be missing | **nobody put on the list.** For the companies of section 3 the item is missing from the tagged facts, not shown to be undisclosed, and the kinds of company have reasons (M) that the AI has not checked company by company |
| Number of shares, capital expenditure | questions; capital expenditure tolerated | no list |

- **The list:** `Processed data/Essential items/companies left out (list only, nothing was cut).tsv`. Putting the 1,800 unread issuers on it is the AI's reading of the rule; the student can take them off.
- **It is a list only** (decision record, entry 191): the list of companies is not cut and the master split is not made again.
- **Not on the list: 19,233 [E23] companies.** 17,085 [E24] have tagged facts; 16,811 [E26] of them have total assets, equity, profit and cash from operations in tagged facts. 2,148 [E25] have no tagged facts: their profit was seen in the text of a report, and no value of any item is on disk for them.
- **Every company's state per item:** `Processed data/Essential items/states by company.tsv`.

## 5. Banks, insurers and other finance companies (information only; no action)

Among the companies not on the list, by industry code. 2,421 [E50] companies that stay have no industry code and cannot be sorted this way.

| Kind | Companies | With all of their own items in tagged facts |
|---|---|---|
| Deposit banks (codes 602x, 603x) | 981 [E40] | 909 [E41] have all five: net interest income, non-interest income, non-interest expense, deposits, provision for loan losses |
| Other banking and lending (other codes 60xx, 61xx) | 352 [E42] | 28 [E43] |
| Insurance carriers (63xx) | 241 [E44] | 212 [E45] have premiums earned and claims |
| Insurance agents and brokers (64xx) | 48 [E46] | 9 [E47] |
| Other finance (62xx, 65xx, 67xx) | 2,751 [E48] | no items of their own; 2,598 [E49] have the four items of section 4 |

- **Legitimate reasons the AI sees (M):** lenders that take no deposits (car finance, mortgage companies) have no deposits and often no "non-interest" lines; agents and brokers earn commissions, not premiums; foreign banks that report under international standards use other names for interest income and expenses than the tags tried. In a keyed sample of six incomplete deposit banks, four are such foreign banks.
- **Where the AI sees no reason:** a deposit bank that reports under U.S. rules and lacks one of the five. The table of states names each; they were not read one by one.
- **Deducible from public sources not on disk:** the FDIC publishes every insured bank's figures (S062 names the FDIC; its figures per bank were not fetched); the SEC's notes files hold facts with marks. Neither was used here.

## 6. What changed after this document was written (added by the AI at 23:30 on 2026-11-25; decision record, entries 233 to 244)

Sections 1 to 5 and their checked numbers are left as written. They are overtaken or added to as follows; none of the numbers below is checked by the script yet, and each is in the decision record entry named.

- **Capital expenditure (section 2, last row).** A wider net of tags finds cash paid for physical assets for more companies than the tags of section 2. The student ruled (entry 234) that a missing value is set to zero only where the company has legitimately no long-lived physical assets, and that companies with a doubtful zero are removed. The classes and the reading of 971 reports: entry 239 and `Work in progress.md`, section 2.4. No zero is set and nobody is removed yet.
- **Total assets, equity, cash from operations (sections 3 and 4).** The student ordered the companies read before any is left out (entry 233). 236 of 255 reports were read; most lacked items stand in the text; 99 companies still lack one and 19 reports were not fetched (entry 239). A further SEC source holds figures of subsidiaries in combined reports and share counts by class (entry 239, point 2).
- **Revenue (not in this document).** The student ruled that a company with no revenue that can be found or worked out and no legitimate reason is removed, that a company before its first sale is kept, and that a wider set of tags and the text are searched first (entries 238, 240, 242). The first wide scan was faulty and was made again (entry 244).
- **The list of companies left out (section 4)** is unchanged: 2,084 companies under the rule on net income.
