# Rulings on measures and what followed

Written by the AI (Claude Fable 5.2) on 2026-11-25, after the student's rulings of 15:31 to 15:42 (decision record, entries 61 to 64). Nobody but the AI has checked it. It adds to `Measures catalogue.md` and changes none of its numbers.

> **Pointer added at 09:06 on 2026-11-26 (nothing else in this document was changed):** the one list of the measures in use, with what was dropped and what is still open, is section 13 of `Measures catalogue.md`. Where this document says something else about which measures are in use, section 13 and the later rulings it cites count; an audit of the links between the measure documents is in `Ad hoc/2026-11-26 Audit of measure documentation (by a helper agent).md`.

How to read it:

- **Evidence marks.** **C** = the AI read it at the source on 2026-11-25 (key in `SOURCES.md`). **M** = from the AI's memory, not read at a source. **G** = said by the Gemini report only.
- **Checked numbers.** A number followed by an id such as [R1] is computed again by `Checks/check_rulings_follow_up.py`. For values read in the browser (IMF, FRED) the script can check only the arithmetic built on them.
- **Limits of this work.** No measure was related to any share price. No model, split, score or ranking was made. Counts are for one year (2024) unless a row says otherwise.

## 1. Your rulings, and what was done on each

| Point | Your ruling (entry) | What the AI did | Where |
|---|---|---|---|
| Criteria for "appropriate" | Three hold: measures what is meant; available for the companies and years; comparable across industries and countries (61) | Used the three in section 5. Whether a measure "measures what is meant" is yours to say; the AI reports the facts for the other two | 5 |
| The seven Gemini measures | First check overlap with current sources, then pare down by the criteria (61) | Done, from memory definitions and counted tags | 5 |
| Measures to strike or add | Decide later (61) | Nothing | |
| Government debt | Check for double counting; whole government if the two cannot be separated; both if they can (62) | Counted at the IMF | 2 |
| Income outside the U.S. | Search a household series (62) | Searched through DBnomics | 6 |
| Span of company cash flows | Both: one fiscal year and the last four quarters (62) | Recorded; nothing computed | |
| Cost of share pay | Keep both measures if buybacks can be told apart by purpose (62) | Counted the tags that could tell them apart | 3 |
| Private debt | Keep all three and track each source's definition (63) | Table of definitions | 4 |
| Private GDP generation | Keep all three for now (63) | Recorded | |
| Spending categories | Search finer categories (63) | Searched at FRED and Eurostat | 7 |
| Real wages | Both, unless one series covers part-time and farm workers (63) | Searched at FRED | 8 |
| Alpha Vantage | Key may go into the address for this case (64) | Trial run | 9 |
| Companies ended before 2010 | Decide with holding periods (64) | Nothing; section 9 adds a fact | 9 |
| SEC notes files | Decide later (64) | Nothing | |
| SEC contact text | Given (64) | SEC counts fetched by script | 3, 5 |

## 2. Government debt: whole government and central government

**What the IMF holds** (read in the browser, C, S040; counts copied by the AI):

| Series | What it is, in the IMF's words | Areas |
|---|---|---|
| `GGXWDG_NGDP` (World Economic Outlook) | general government gross debt: "all liabilities that require payment or payments of interest and/or principal by the debtor to the creditor at a date or dates in the future" | 226, of which 194 are countries; from 1980 |
| `GG_DEBT_GDP` (Global Debt Database) | "Total stock of debt liabilities issued by the general government as a share of GDP" | 88; from 1950 |
| `CG_DEBT_GDP` (Global Debt Database) | the same for the central government | 174; from 1950 |

- **Both series for one country:** 72 [R70] areas are in both lists of the Global Debt Database; 71 of them have at least one year in common. 102 [R71] areas have the central series only.
- **They overlap.** Central government is a part of general government (C, World Bank definition, S033). Adding the two would count central debt twice. Neither the catalogue nor this document adds them.
- **The part is not always smaller in the data.** For 2023, 64 areas have both values; in 15 of them, 23 [R73] %, the central value is the larger one. Why was not established. So the two series cannot be treated as "whole" and "part" by subtraction.
- **United States, 2023:** general 119.0 [R74] % of GDP, central 100.2 [R75] %; the difference is 18.8 [R72] points.
- **A net-debt series exists** at the IMF (`GGXWDN_G01_GDP_PT`, Fiscal Monitor: "Gross debt minus financial assets corresponding to debt instruments"). The AI did not count its countries. In the dialog the AI wrote "No net-debt series was read"; that was true, and one exists.

**How the AI applies your rule, for your confirmation:**

1. General government gross debt is the measure for every jurisdiction (`GGXWDG_NGDP`; yearly).
2. Central government debt stays as a second, separately named measure only where both exist, and is never added to the first.
3. **A consequence for the United States:** the catalogue's U.S. series `GFDEGDQ188S` is federal debt, which is central government. Under your rule the U.S. row would use a general-government series instead: the IMF's yearly one, or the BIS's quarterly "credit to general government" (catalogue, 3.3).

## 3. Buybacks and the cost of paying staff in shares

**No tag read states why shares were bought back.** The AI looked for tags that would let the purpose be estimated and counted their filers for 2024 (SEC frames files fetched by script with your contact text, C, S039).

| What | Tag | Filers, 2024 |
|---|---|---|
| Cash paid for buybacks | `PaymentsForRepurchaseOfCommonStock` | 2,505 [R1] |
| Share-pay expense | `ShareBasedCompensation` | 4,583 [R2] |
| Both of the above | | 2,045 [R3] |
| Cash paid for taxes when share awards are settled | `PaymentsRelatedToTaxWithholdingForShareBasedCompensation` | 1,653 [R4] |
| Buyback cash and that tax cash | | 1,000 [R5], which is 39.9 [R21] % of buyback filers |
| Number of shares bought back | `StockRepurchasedDuringPeriodShares` | 504 [R6] |
| Number of shares bought back and retired | `StockRepurchasedAndRetiredDuringPeriodShares` | 253 [R7] |
| Buyback cash and a number of shares under either tag | | 581 [R8] |
| Shares issued when options were exercised | `StockIssuedDuringPeriodSharesStockOptionsExercised` | 1,754 [R11] |
| Shares issued as share pay | `StockIssuedDuringPeriodSharesShareBasedCompensation` | 123 [R12] |
| Restricted shares issued | `StockIssuedDuringPeriodSharesRestrictedStockAwardGross` | 67 [R13] |
| Share awards other than options that vested | `ShareBasedCompensationArrangement…OtherThanOptionsVestedInPeriod` | 363 [R14] |
| Buyback cash, a number of shares bought, and a number of shares issued to staff under any of the four tags | | 232 [R9], which is 9.3 [R10] % of buyback filers |

**What this means for your condition** ("If it is possible to tell how much cash was spent on buybacks just to keep share prices stable or to compensate employees versus buybacks done to return value to shareholders"):

- **Not as a reported fact.** The purpose is not in the tagged data that the AI read.
- **As an estimate, for few companies.** One could call "offsetting" the part of the bought shares that equals the shares issued to staff, valued at the average buyback price (M; the AI's construction, not a standard). The tags tried allow that for 9.3 [R10] % of the companies that report buyback cash. Other tags may exist; the AI tried six.
- **Worked example, Apple, fiscal 2024:** buybacks 94,949 [R15] million dollars; 499.0 [R18] million shares retired; so 190.3 [R19] dollars a share on average. Share-pay expense 11,688 [R16] million; tax cash on settled awards 5,441 [R17] million, which is 46.6 [R20] % of the expense. Apple has no value under any of the four "shares issued to staff" tags, so the estimate cannot be made for Apple from these tags.
- **Still yours:** which measure stays where the split cannot be made. The two measures of the catalogue (free cash flow minus share-pay expense; buybacks per dollar of share pay) remain computable for 2,045 [R3] companies.

## 4. Private debt: how each source defines it

| | BIS, "credit to the private non-financial sector" | IMF, `PVD_LS` | World Bank, `FS.AST.PRVT.GD.ZS` |
|---|---|---|---|
| Who owes | non-financial corporations and households, the latter "including non-profit institutions serving households" | "households and nonfinancial corporations" | "the private sector"; "For some countries these claims include credit to public enterprises" |
| Who lent | "all sources, including domestic banks, other domestic financial corporations, non-financial corporations and non-residents" | not stated in the indicator's text | "financial corporations" only: monetary authorities, deposit money banks, and other financial corporations "where data are available" |
| Which instruments | "currency and deposits (which are mostly zero in the case of credit to the private non-financial sector), loans and debt securities" | "loans and debt securities" | "loans, purchases of nonequity securities, and trade credits and other accounts receivable" |
| Valuation | market value (the file's series title) | not stated | not stated |
| How often | quarter | year | year |
| Coverage | 48 areas (catalogue, check B1a) | 160 areas | 151 countries with long series (catalogue, check W10b) |
| Evidence | C: overview page of the data set (S041) and the titles in the downloaded file (S034) | C: the IMF's list of indicators (S040) | C: the indicator's own description in the downloaded file (S033) |

- **Differences that would matter when reconciling:** the World Bank series leaves out lending by non-residents and by non-financial companies, and counts trade credit, which the other two do not name. The BIS series is the widest by lender.
- **A fourth series** exists at the IMF: `Privatedebt_all`, "including all debt instruments". Its countries were not counted.
- **Sub-series:** households and non-financial corporations separately at the BIS (48 areas each) and at the IMF (`HH_LS`, `NFC_LS`, 86 each).
- **United States:** the catalogue's `QUSPAM770A` is the BIS series itself; `CMDEBT`, `BCNSDODNS` and `TDSP` are Federal Reserve series whose definitions were not compared here.

## 5. The seven measures that the Gemini report names

Every definition in this section is from the AI's memory (M); no paper was read. "Current" means a measure or tag that the catalogue already has.

**Step 1, your order: overlap with current sources.**

| Gemini's measure | What it is (M) | Overlap with what the catalogue has | Extra tags it would need, with filers for 2024 |
|---|---|---|---|
| Cash-based operating profitability | operating profit with the non-cash parts taken out, per dollar of assets | Large: "cash from operations" over assets uses two current tags and aims at the same thing | selling and administration costs 1,977 [R30]; receivables 3,268 [R31]; inventory 2,596 [R32]; payables 3,776 [R33]; prepaid expenses 1,670 [R34]; accrued liabilities 2,617 [R35]; deferred revenue 2,042 [R36] |
| Return on invested capital | operating profit after tax per dollar of debt plus equity less cash | Partial: the catalogue has return on assets and on equity, not this one | cash 5,163 [R37]; debt is split over tags (`LongTermDebtNoncurrent` 1,821 [R38]; `LongTermDebt` 2,219 in the catalogue) |
| Cost of capital | the return that lenders and owners require | None, and no source holds it: it is the output of a model of returns, not a reported number | prices, an interest rate and a model |
| Economic value added | operating profit after tax minus cost of capital times invested capital | Fully made of the two rows above | as above |
| "Quality minus junk" | one score built from many measures of profit, growth, safety and payout | Its parts overlap with the catalogue's margins, returns and accruals; the score itself adds a weighting rule | many |
| Drift after earnings announcements | prices keep moving in the direction of an earnings surprise | Not a measure: it is a relation between a price and a measure. The measure inside it is "earnings surprise" | earnings per share is current (5,553 filers); what was expected is not in any free source read |
| Research spending treated as investment | profit with research spending spread over several years | Uses the current tag `ResearchAndDevelopmentExpense` (2,552 filers) | an assumed number of years |

**Step 2, your order: pare down by your three criteria.** For comparison, net income is reported by 6,087 [R40] filers.

| Gemini's measure | Available for companies and years | Comparable across industries and countries | Result of the two steps |
|---|---|---|---|
| Cash-based operating profitability | for fewer companies than the current cash measure: its scarcest tag has 1,670 [R34] filers | banks and insurers lack several of these items (M) | **dropped as redundant**; the current "cash from operations" stands in |
| Return on invested capital | limited by the debt tags | banks and insurers: debt is their raw material, so the ratio means something else (M) | **kept as a candidate**; not yet defined from a source |
| Cost of capital | not available as data | — | **dropped**: computing it means choosing a model, which is yours |
| Economic value added | inherits the row above | — | **dropped** with it |
| "Quality minus junk" | parts are current | the weighting is the authors' | **dropped as redundant** |
| Drift after earnings announcements | — | — | **not a measure**; "change of earnings per share from the same quarter a year before" is kept as a candidate measure of surprise |
| Research spending as investment | 2,552 filers report research spending, against 6,087 [R40] for net income | companies that report none cannot be told from companies that have none | **kept as a candidate**; needs your choice of years |

"Measures what is meant" is not judged here: it is your criterion and your judgement. The words "dropped" and "kept" are the AI's application of your two steps; you can reverse any.

## 6. Household income outside the United States

Searched through DBnomics (C, S043), which the download gate reaches.

| Series | Source | What | How often | Areas |
|---|---|---|---|---|
| `nasq_10_ki` | Eurostat | key indicators, among them "Gross disposable income of households in real terms per capita" and the adjusted form | quarter | 23 [R64] European areas; 242 [R63] series |
| `tec00113` | Eurostat | "Adjusted gross disposable income of households per capita in PPS" | year | 34 [R65] |
| `DSD_HHDASH@DF_HHDASH_INDIC` | OECD | "Household indicators dashboard" | not read | 869 [R66] series; its content could not be read, the request timed out |

- **Found for Europe only.** No household series was found for the Philippines or for other countries outside Europe; the OECD data set may hold some of its member countries.
- **Not the same as the U.S. series.** "PPS" compares price levels between countries; it is not the same as "real" over time (M).
- **Not done:** no values were downloaded; first years per country were not read.

## 7. Real consumer spending by finer categories

**United States** (read in the browser, C, S042):

| Table of the Bureau of Economic Analysis, as FRED lists it | Lines | How often | From |
|---|---|---|---|
| 2.8.3 and 2.8.6, "by Major Type of Product" | ten: total, goods, durable goods, nondurable goods, services, food, energy goods and services, and three "excluding" lines | month | quantity indexes from January 1959; chained dollars from January 2007 |
| 2.3.3 and 2.3.6, "by Major Type of Product" | not counted | quarter and year | not read |
| 2.4.3 and 2.4.6, "by Type of Product" | not counted | year (as FRED lists it) | not read |
| 2.5.3 and 2.5.6, "by Function" | not counted | year (as FRED lists it) | not read |

- **A correction to the catalogue's row.** The catalogue says the three broad categories exist "from 2007 only". That holds for the chained-dollar series. The quantity indexes of the same categories begin in 1959.
- **Finer than "major type" exists only yearly** in what FRED lists; the monthly detail tables of the Bureau itself were not opened.

**Europe** (C, S043): Eurostat `nama_10_co3_p3`, "Household final consumption expenditure by purpose", yearly, 61 [R61] purpose categories (for example food, alcoholic beverages, tobacco), 43 [R62] areas, 64,239 [R60] series, with chain-linked volume units among them. No values were downloaded.

## 8. Real wages for part-time and farm workers

Read at FRED in the browser (C, S042).

| Series | Who is covered, by the series' own text | Kind | From |
|---|---|---|---|
| `LES1252881600Q` (in the catalogue) | full-time wage and salary workers, private and public; "excludes all self-employed persons" | median, real | 1979 |
| `LEU0262881500Q` | **part-time** wage and salary workers, same survey | median, **nominal** | 2000 |
| `COMPRNFB` (in the catalogue) | all workers of nonfarm business | mean, real, all compensation | 1947 |
| `CES0500000003` | "all private employees", from the establishment survey | mean, nominal | March 2006 |
| `ECIALLCIV` | "All Civilian" workers | index of total compensation | 2001 |
| `A576RC1` | all wage and salary payments in the economy | a total in dollars, not a wage per worker | 1959 |

**Answer to your reservation** ("unless there is another way to monitor wages for non-full-time workers and farm business without needing both"):

- **No single series read covers both groups per worker.** So, by your ruling, both catalogue series stay.
- **Part-time workers** have their own median series, but only in nominal dollars and only from 2000; a price index would have to be applied.
- **Farm workers:** the median series' text excludes only the self-employed; whether hired farm workers are inside it was not established. The mean series excludes farms by its name. The total `A576RC1` would cover every paid worker only as a total; a wage per worker would need a count of workers that the AI did not look up.

## 9. The Alpha Vantage trial

Run with your key in the address, as you permitted for this case (entry 64). The key is in no record: the manifest holds the placeholder `KEY_FROM_FILE` in its place. Data: C, S044.

- **The list of delisted symbols** has 9,651 [R50] rows: 7,599 [R51] stocks and 2,052 [R52] funds.
- **Few early failures, as at Tiingo:** 49 [R53] stocks were delisted before 2010, which is 0.6 [R56] % of the stocks. The earliest delisting date is in 1997. A search of the names for Enron, WorldCom, Washington Mutual and Sears Holdings found nothing; for Lehman and Bear Stearns it found five rows, all trust certificates or preferred issues that carry the name and ended in 2016 to 2018, not the firms that failed in 2008.
- **An ended ticker is served:** `TWTR` returned 107 [R54] months, December 2013 to October 2022.
- **Recycled symbols are unsafe here too:** the list names `MON` as Monsanto, 2000 to 2018, but the price request for `MON` returned 21 [R55] months from April 2021 to December 2022, the later company.
- **Requests used:** 10 of the 25 a day. The first six were wasted by a fault of the AI's gate: it asked for the size and then for the file within one second, which the free plan refuses. Three answers of two or a few hundred bytes (two empty lists, one rate notice) are kept as downloaded. The list of active symbols was not fetched again.
- **For your open point on companies before 2010:** both free sources tried lack almost all of them. The fact does not change with Alpha Vantage.

## 10. Decisions for you

The AI recommends none of the options.

1. **Government debt:** confirm or change the application in section 2, including the switch of the U.S. series from federal to general government.
2. **Share pay:** which measure stays, given that the purpose of buybacks can be estimated for 9.3 [R10] % of buyback filers and is reported for none.
3. **The Gemini measures:** confirm or reverse the three kept candidates and the four dropped ones (section 5). The kept ones would still need a definition from a source.
4. **Household income:** whether Europe alone is enough; whether the AI reads the OECD data set in the browser.
5. **Real wages:** whether the part-time median series is added, and with which price index.
6. **Spending:** whether yearly detail is fine enough, or the Bureau's monthly detail tables are opened.
7. **Left open by you:** measures to strike or add; companies before 2010; the SEC's notes files.

## 11. What was not done, and limits

- **Definitions from memory:** all of section 5 and the "offsetting" estimate of section 3.
- **Tags tried, not all tags:** the counts of section 3 rest on the tags the AI thought of; the full list of accounting tags was not searched.
- **One year:** the SEC counts are for 2024 only.
- **Browser readings:** the IMF and FRED values were read in the browser and copied by the AI; the IMF counts were computed by a short program inside the page.
- **Terms of use** of Alpha Vantage, DBnomics, Eurostat and the IMF were not read.
- **No values of the newly found series were downloaded**, and none was related to a price.

---

# Second round: your rulings of 16:21 to 16:29 and what followed

Added by the AI on 2026-11-25 at 16:36 (decision record, entries 76, 77 and 80). Sections 1 to 11 above are left as written; where a statement above is overtaken, the section below says so.

## 12. Your rulings of the second round

| Point | Your ruling (entry) | What the AI did | Where |
|---|---|---|---|
| Government debt | Whole-government gross debt everywhere, if it is the measure with the least chance of counting a debt twice (76) | Read what the BIS says on netting within government | 13 |
| Share pay and buybacks | All buybacks as one measure of total cost; see how far the share-pay expense can be computed (76) | Computed the shares | 14 |
| The Gemini measures | The AI explains its selection; you decide (76) | Reasoning in section 5 and in 15 | 15 |
| Household income | Europe and the OECD, as wide as possible (76) | Read the OECD data set once | 16 |
| Price index for wages | The more stable and comparable one; your opinion: the PCE index (77) | Read both indexes' descriptions | 17 |
| Spending categories | Monthly tables of the BEA and other agencies where possible (77) | Fetched the BEA's monthly file | 18 |
| Measures to strike or add | Decide later (80) | Nothing | |
| Companies before 2010 | Not acceptable: search further (80) | One web search | 19 |
| Revenue by geography | Confirm other sources, relevance and comparability first (80) | Answered from memory only; not verified | 20 |

## 13. Government debt: is whole-government debt counted once?

- **At the BIS, yes, by its own statement** (C, S041): "for the general government sector, data are consolidated, eg credit from the central government to the local government is netted out, ie excluded from the debt figures." The same page: the data are "on a gross basis, ie their own assets are not subtracted."
- **At the IMF, not stated** in the indicator texts that the AI read.
- **Across series:** with one whole-government series per country, nothing is added to anything else, so no debt is counted twice between measures.
- **Applied:** whole-government gross debt is the only government-debt measure. Central government debt, including the U.S. federal series `GFDEGDQ188S`, is no longer a measure. Points 2 and 3 of section 2 are overtaken by this.
- **Sources for it:** the BIS quarterly series (47 areas; catalogue, check B4a) and the IMF's yearly `GGXWDG_NGDP` (194 countries). Where a country is in both, one must be chosen; the two were not compared.

## 14. Share pay and buybacks under your 50% rule

- **Buyback purpose:** reported by no company in the tags read; an estimate is possible for 9.3 [R10] % of the companies that report buyback cash. That is below your 50%, so **all buybacks are one measure**: the cash paid, tag `PaymentsForRepurchaseOfCommonStock`, 2,505 [R1] filers for 2024.
- **How far the share-pay expense can be computed:** 4,583 [R2] filers report it for 2024, which is 75.3 [R80] % of the 6,087 [R40] filers that report net income. Among the companies that report buyback cash, 81.6 [R81] % also report it.
- **Footnotes:** you ask that buybacks disclosed only in footnotes count too. The frames files hold whole-company tagged facts from the statements and from tagged notes; a buyback mentioned only in untagged text would be missed. How often that happens was not measured.
- **Overtaken:** the estimate of "offsetting" buybacks in section 3 is not used.

## 15. The Gemini measures: the AI's reasoning, for your decision

The table of section 5 holds the reasoning; in short, and all on definitions from the AI's memory:

- **Dropped because the catalogue already measures the same thing with more companies:** cash-based operating profitability (the current "cash from operations" uses tags of more than 6,000 filers; the Gemini form needs seven more tags, the scarcest with 1,670 [R34] filers); "quality minus junk" (a weighted mix of measures the catalogue already has).
- **Dropped because no source holds it:** cost of capital is the output of a model, and choosing a model is yours; economic value added needs it.
- **Kept, because nothing current covers it:** return on invested capital; research spending treated as investment.
- **Changed:** drift after earnings announcements is a relation between price and earnings, which the AI may not compute; only its input, the change in earnings per share, is kept.
- **What could make you decide otherwise:** the AI read no paper on any of the seven; your first criterion, "measures what is meant", was not applied; and the filer counts are for 2024 only.

**Your decision is open.**

## 16. Household income: the OECD data set

Read once in the browser (C, S045); a second request was refused (HTTP 403) and the AI did not try again.

- **The data set** ("Household indicators dashboard") had values for 2024 for 42 areas: 37 countries shown by code, Costa Rica, and four groups (G7, euro area, European Union, OECD).
- **Real household gross disposable income per person** (the AI's reading of the code `B6GS1M_R_POP`; the label was not delivered): 24 areas had a value for 2024. Which areas, and from which year, was not read.
- **Real household consumption per person** (`P3S1M_R_POP`, same caveat): 41 areas.
- **Together with Eurostat** (section 6): coverage is Europe plus some OECD members. Which non-European countries are among the 24 is not established. The Philippines are not an OECD member (M) and are in neither source.

## 17. The price index for real wages

What the two series' own texts say (read at FRED, C, S042):

| | PCE price index (`PCEPI`) | Consumer price index (`CPIAUCSL`) |
|---|---|---|
| What it prices | "the prices that people living in the United States, or those buying on their behalf, pay for goods and services" | "a basket of goods and services paid by urban consumers"; "roughly 88 percent of the total population" |
| Do the weights move | yes: "Chain-type"; it reflects "changes in consumer behavior. For example, if the price of beef rises, shoppers may buy less beef and more chicken" | not said in the text read |
| How often, from when | month, January 1959 | month, January 1947 |

- **On your two reasons.** (1) The PCE index is wider than the CPI by its own text, and it includes spending by others on a household's behalf, so it is not only households' own cash spending. (2) The PCE index's weights change every period by design; so "the basket changed at times" applies to it as well, more often. Whether that makes it more or less "stable" depends on what stable should mean; the AI cannot settle that from the texts.
- **Across countries:** both are U.S. series. Whether other countries publish a like-for-like index was not searched.
- **Applied, following your opinion:** the PCE price index. To keep the two wage medians comparable, both nominal medians (full-time `LEU0252881500Q`, part-time `LEU0262881500Q`) would be divided by it, in place of the Bureau of Labor Statistics' own CPI-adjusted series. Nothing was computed.

## 18. Monthly spending by category

**Overtaken:** section 7 said that detail finer than "major type" exists only yearly in what FRED lists. The Bureau of Economic Analysis's own monthly flat file holds it (downloaded through the gate, C, S046).

| Table | Series in the table | Of these with monthly values | From |
|---|---|---|---|
| 2.4.3, real spending "by Type of Product", quantity indexes | 111 [R83] | 111 [R84] | January 1959 (some from January 1987) |
| 2.5.3, real spending "by Function", quantity indexes | 132 [R85] | 99 [R86] | the same |
| 2.8.3, "by Major Type of Product", monthly | 31 | 31 [R87] | the same |

- The monthly file holds 2,668 [R82] series in all, through September 2026. The chained-dollar forms of these tables begin in January 2007; the quantity indexes go back to 1959.
- **Other agencies:** the Eurostat table by purpose (section 7) is yearly. No monthly table of household spending by category was found for another country; none was searched beyond Eurostat.

## 19. Prices of companies that ended before 2010: the further search

One web search; the AI read only the search summary, no source page (mark S). Nothing below is confirmed.

- **No free source was found that is shown to hold them.** The summary named paid sources (CRSP through a university library; Norgate, with a yearly fee quoted from a forum post) and two vendors that advertise free access to delisted prices (EODHD, Eulerpool) without stating what the free plan covers before 2010.
- **Group level, not company level:** Kenneth French's data library is free and built from CRSP; whether its portfolio returns include the last returns of delisted firms was not confirmed by the search.
- **Earlier findings stand:** Tiingo and Alpha Vantage, both tried with your keys, lack almost all such companies.
- **What a next step would need from you:** an account at one of the two vendors (yours to create), or access to CRSP through a library, or a decision to work at group level for the years before 2010.

## 20. Revenue by geography: your three questions

**Not verified.** Everything in this section is from the AI's memory (M); no standard, filing or data file was read for it.

- **Is it tracked by other free sources?** Per company: the AI knows none besides the companies' own filings; commercial data sets exist. For all U.S. multinational companies together, by country, the Bureau of Economic Analysis publishes yearly statistics, which say nothing about a single company.
- **Are the regions comparable between companies?** The U.S. and the international accounting standards both let management define the segments, and ask for revenue of the home country and of all foreign countries, with single countries only where material. So one company may report "Americas, Europe, Greater China", another "United States, EMEA, APAC"; the regions do not line up, for SEC filers and for others alike.
- **Is it relevant to profit?** It is revenue, not profit, by region; costs are often not split the same way.
- **The AI does not decide** whether the measure is kept: the facts above are unverified. The check that would verify them is the one you left open: one SEC notes file, or reading the notes of a few filings. Your alternative, country-level indicators for the country of listing or reporting, needs no such file.

## 21. Decisions for you after the second round

The AI recommends none.

1. **The Gemini measures** (section 15).
2. **Government debt:** where a country is in both the BIS and the IMF series, which one is used.
3. **Companies before 2010:** which of the three ways of section 19, or none.
4. **Revenue by geography:** whether the AI verifies section 20 (and how: a notes file, or a few filings), or the measure is dropped unverified.
5. **Measures to strike or add:** left open by you.

---

# Third round: your rulings of 16:56 and what followed

Added by the AI on 2026-11-25 at 17:00 (decision record, entries 87 and 88).

## 22. Your rulings of the third round

> **Note added at 09:20 on 2026-11-26:** the row below that says return on invested capital "stays a candidate" is overtaken; it was dropped with the other Gemini measures (section 31 of this document; `Measures catalogue.md`, section 13.5; `Measures register.tsv`, row D01).

| Point | Your ruling (entry) | Result |
|---|---|---|
| Gemini measures, part 1 | Keep return on invested capital only (87) | Cash-based operating profitability, cost of capital and economic value added are dropped. Return on invested capital stays a candidate; it still has no definition from a source |
| Gemini measures, part 2 | Keep the change in earnings per share; drop research spending if 50% or fewer companies disclose it, unless the AI finds evidence against your reasons (87) | Section 23: dropped. "Quality minus junk" is dropped, since you did not select it |
| Government debt where both sources have a country | Decide later (87) | Open |
| Prices before 2010 | Decide later (87) | Open |
| Revenue by geography | Verify with a notes file (88) | Section 24 |

## 23. Research spending: your 50% test

Counted in SEC frames files for 2024 (C, S039).

- **Main tag:** 2,552 [R90] filers report `ResearchAndDevelopmentExpense`, which is 41.9 [R92] % of the 6,087 [R40] filers that report net income.
- **With four related tags** (research spending without acquired projects; the same for software; cash paid to develop software; software costs capitalised): 2,790 [R91] filers report at least one, which is 45.8 [R93] %. The two software tags together have 358 [R94] filers.
- **Result under your rule:** 50% or fewer, so the measure is **dropped**.
- **Evidence against your reasons:** none found, so the AI proposes no restoring. On your second reason (software research mixed into ordinary costs) the AI found nothing either way; the 358 [R94] filers show only that few companies tag software development separately.
- **One fact about the base, for your information:** the 6,087 include companies of every kind, among them banks and funds that may do no research. The share among companies that could do research is higher and was not computed, because it needs an industry label for each filer.

## 24. Revenue by geography: verified in one notes file

**The file:** the SEC's "Financial Statement and Notes" data set for April 2026 (178 MB; C, S048), read by script as a stream, nothing unpacked. The AI first fetched February 2026 (329 MB), which has more annual reports of large companies; it failed the AI's own screening rule (2.153 GB unpacked against a limit of 2.147 GB) and waits unopened.

| What | Count |
|---|---|
| Annual reports in the file (forms 10-K, 20-F, 40-F) | 725 [R100] |
| Of these, with a revenue fact under one of four revenue tags | 511 [R101] |
| Of these, with revenue split by geography alone | 149 [R102], which is 29.2 [R103] % |
| Of the 149, every region is a two-letter country code | 35 [R104], which is 23.5 [R105] % |
| Of the 149, at least one region is a country code | 129 [R106] |
| Different region names in the 149 filings | 153 [R107] |
| Region names used by a single filing only | 97 [R108] |

- **How regions are named:** "US" appears in 70 [R109] filings and "Europe" in 24 [R110]. Other names used include "NorthAmerica", "AsiaPacific", "EMEA", "NonUs", "Others", "OtherCountries" and "RestOfWorld". These do not map to countries.
- **Your three questions, now with evidence:**
  - **Comparable regions?** Mostly not: in about three of four filings that split revenue by geography, at least one region is not a country. This holds for foreign filers too (form 20-F: 94 of 249 filings with revenue split it by geography, by the script's output).
  - **Tracked by other sources?** Not checked beyond what section 20 says from memory.
  - **Relevant to profit?** Not tested; that would relate a measure to an outcome.
- **Limits of this count.** One month of filings, and April is not when large calendar-year companies file. The count is a lower bound: the script counted only facts split by geography alone, not facts split by geography together with something else. The revenue tags are four that the AI chose.
- **Applied, and yours to reverse:** you wrote that you had wanted to remove the measure and told the AI to verify before deciding. On this evidence the AI treats **revenue by geography as dropped** as a general measure. Country-level indicators then attach to a company through its country of listing or reporting, as you suggested.

## 25. What is open after three rounds

1. **Government debt:** BIS or IMF where a country is in both.
2. **Prices of companies that ended before 2010:** you called the gap not acceptable and left the way forward open.
3. **Measures to strike or add:** left open twice.
4. **Return on invested capital and the change in earnings per share:** kept as candidates; neither has a definition from a source yet.
5. **Four files that failed screening** wait unopened in `Data downloads/_incoming/`, one of them 329 MB. The AI deletes nothing without your yes.

## 26. Can geographical data compare businesses that file with no U.S. agency?

Added at 17:01, on your message of 17:00:47 (decision record, entry 91).

- **What the evidence of section 24 covers:** only companies that file with the SEC. Among them are foreign companies (form 20-F), and their regions line up no better: region names such as "Europe" or "Others" stand beside country codes.
- **What it does not cover:** a company that files with no U.S. agency is in none of the SEC's files, so nothing in this project's data shows its revenue by geography.
- **From the AI's memory, not verified (M):** the international accounting standard on segments asks for the same kind of disclosure as the U.S. one, with regions chosen by each company's management; so the same lack of common regions is to be expected. The European Union's electronic filings tag the main statements in detail and the notes only as blocks of text, so revenue by geography would not be available there as numbers. Japan, Korea and other countries were not looked at.
- **Answer, as far as it can be given:** on the evidence for SEC filers and on memory for the rest, geographical revenue data is **not usable to compare such businesses**: it is not available as numbers in a source this project has, and where it exists the regions are each company's own. This supports dropping the measure; it rests on memory for non-U.S. filers.
- **What would verify it:** opening a sample of filings in one non-U.S. repository (for example the EU's `filings.xbrl.org`, named in the plan) and looking for tagged revenue by region. Not done; yours to order.

---

# Fourth round: your rulings of 17:08 and what followed

Added by the AI on 2026-11-25 at 17:09 (decision record, entry 96).

## 27. Your rulings of the fourth round

| Point | Your ruling | Result |
|---|---|---|
| Government debt: BIS or IMF | First find out which areas the BIS covers | Section 28; the choice is still yours |
| Prices before 2010 | "Accept the gap: start in 2010" | The study covers companies from 2010 on. This reverses your "not acceptable" of entry 80 |
| Measures to strike or add | "Strike none, add none" | The catalogue stays, with the changes of your earlier rulings |
| Waiting files | "Delete all five" | Deleted by the AI at 17:08; the waiting folder holds no file |

## 28. Which areas the BIS covers for government debt

From the downloaded BIS file of credit to general government, nominal value (C, S034). It has 47 [R120] areas with values: 42 [R121] countries and 5 [R124] groups of countries.

| You asked about | In the BIS file? | From |
|---|---|---|
| Philippines | **no** | |
| United States | yes | fourth quarter of 1947 |
| China | yes | fourth quarter of 1995 |
| Japan | yes | fourth quarter of 1997 |
| South Korea | **no** | |
| Taiwan | **no** | |
| European Union members | 17 [R122] of 27: Austria, Belgium, Czechia, Denmark, Finland, France, Germany, Greece, Hungary, Ireland, Italy, Luxembourg, the Netherlands, Poland, Portugal, Spain, Sweden | mostly 2000; Hungary 1970 |
| Other Asian areas | Hong Kong, India, Indonesia, Malaysia, Singapore, Thailand | 1967 to 2001 |

- **So 3 [R123] of the areas you named are missing at the BIS:** the Philippines, South Korea and Taiwan.
- **At the IMF:** the yearly series covers 194 countries; the Philippines are in it (56.5% of GDP for 2023, section 2). Whether South Korea and Taiwan are in it was not looked up.
- **What the choice turns on:** the BIS series is quarterly and states that it is consolidated, but leaves out three areas you named. The IMF series is yearly and wider. Mixing them puts two definitions into one measure.

## 29. What is open after four rounds

1. **Government debt:** settled for now, see section 30.
2. **Return on invested capital and the change in earnings per share:** dropped by you (entry 107); section 31 is kept as a record.

## 30. Government debt: both sources kept as two columns

Added at 17:16, on your message of 17:16:00 (decision record, entry 100).

- **Your ruling:** both the BIS and the IMF series are kept for now, as two separate columns; you decide later, after modelling and simulation attempts, whether one is dropped.
- **How they are kept:** two columns with their own names, each with its source, its clock (BIS: quarter; IMF: year) and its coverage (BIS: 42 countries; IMF: 194). They are never added, averaged or used to fill each other's gaps, so no debt is counted twice.
- **Three facts to keep in view when you decide later:**
  - The two measure nearly the same thing, so a model that gets both may not be able to tell their effects apart. How closely they move together was not computed.
  - A country without a BIS value (the Philippines, South Korea, Taiwan and others) has only the IMF column.
  - The IMF series as read runs to 2031: its last years are forecasts, and it shows today's figures, not what was published at an earlier date.
- **A point of the course's rules:** choosing which column to drop by how models perform is part of fitting. It would be done on training data, before the locked test set is opened.

## 31. The two kept measures, defined from sources

**Overtaken at 17:32:55:** the student dropped both measures (decision record, entry 107). The definitions below stay as a record of what was read; neither measure is in use. With this, none of the seven measures of the Gemini report is kept.

Added at 17:27, on your order of 17:18 (decision record, entry 103).

### 31.1 Return on invested capital

**Source read** (C, S049): an investment-research article of 2006 by Elizabeth Collins, as reposted on a New York University professor's page. It is a practitioner's article, not a standard and not a peer-reviewed paper. No accounting standard defines this measure (M).

**The definition, in the source's words:**

- "Aftertax income = (operating income) x (1 - tax rate)"
- "Invested capital = total assets - (current liabilities - short-term debt)"
- "ROIC = aftertax income / invested capital"

**In plain words:** profit from operations after tax, before interest, per dollar of money tied up in the business by lenders and owners.

**Worked example, Apple, fiscal 2025, in millions of dollars** (SEC company-concept files fetched by script, C, S051):

- Tax rate: tax expense 20,719 over profit before tax 132,729 = 15.6 [R130] %.
- After-tax income: 133,050 × (1 − tax rate) = 112,281 [R131].
- Short-term debt: commercial paper 7,979 + current part of long-term debt 12,350 = 20,329 [R132]. Reading "short-term debt" as these two tags is the AI's choice.
- Invested capital: 359,241 − (165,631 − 20,329) = 213,939 [R133].
- Return on invested capital: 52.5 [R134] %.

**What is open inside the definition, and yours to choose:**

- **Adjustments.** The source itself says: "you can make any adjustments that you think are necessary", and names taking out cash not used in operations. With adjustments, two people get two numbers for one company.
- **Which capital.** The source uses capital at the year's end. A search summary (S, not read) says other authors use capital at the start of the year or the year's average.
- **Tax rate.** The source does not say which; the example uses the year's tax expense over profit before tax.
- **Banks and insurers.** Borrowed money is their raw material, so this ratio means something else for them (M).

**Not read:** a paper by A. Damodaran on these return measures; the download timed out twice and the AI did not go around it. A summary page of the CFA Institute was read and holds no formula.

### 31.2 Change in earnings per share from the same quarter a year before

**Source read** (C, S050): J. Livnat, "Post-Earnings-Announcement Drift: The Role of Revenue Surprises and Earnings Persistence", working paper, New York University, draft of 12 June 2003. A working paper is not peer reviewed when posted.

**What the source defines.** It calls the measure the earnings surprise, "SUE", and describes "the typical approach" of earlier studies:

- Expected earnings come "from a rolling seasonal random walk with a drift model": this quarter's earnings are expected to equal those of the same quarter a year before, plus a drift.
- "The SUE is defined as actual earnings minus expected earnings, scaled by the standard deviation of forecast errors during the estimation period."
- Its equation: "Xjt = δjt + Xjt-4 + εjt", estimated "using quarters t-21 through t-1", where X is "income before extraordinary items", not earnings per share.

**How your measure relates to it.** The measure you kept, the plain change in earnings per share from the same quarter a year before, is the source's measure without the drift and without the scaling. Whether to add either is yours to choose; the scaling needs about five years of quarters per company.

**Worked example, Apple** (C, S051): diluted earnings per share for the quarter ended 27 June 2026 were 2.02 dollars, against 1.57 a year before. Change: 0.45 [R135] dollars, which is 28.7 [R136] %.

**Two facts from the data:**

- **The fourth fiscal quarter has no value of its own.** Apple's file holds three quarters a year; the fourth is only inside the annual figure. Earnings per share cannot be subtracted exactly, because the share count changes.
- **The paper's form relates earnings to later price moves.** The AI computed the change in earnings only, not its relation to any price.

---

# Fifth round: rulings of 2026-12-01 on items, units and missing values

Added by the AI (Claude Opus 5.5) on 2026-12-01 at 13:18 (decision record, entries 465, 470 and 474). Sections 1 to 31 above are left as written. Where a ruling below changes a measure, `Measures catalogue.md`, section 13, and `Measures register.tsv` were changed in step; how the pipeline carries it out is `Data collection pipeline.md`, sections 10 and 11.

## 32. The rulings

| Point | The student's ruling (entry) | What the AI did |
|---|---|---|
| An item that a row's report lacks | taken from another filing that reports on the same company, jurisdiction and time window (465) | stage 6 reads it from another filing that states the same main values for the same day and period, in the row's currency |
| Values that cannot be converted into one measure | the company leaves (465); changed: “Only the value” leaves, flagged (474) | the value is set aside and named in the column values_not_convertible; its company stays |
| Total liabilities | “Total liabilities should be included as a measure since it affects companies' profitability ratings.” (470) | register row H03 is in use; where the report tags no total it is calculated and marked (the AI's rule) |
| Items off the balance sheet | “All off-balance-sheet items should be counted.” (470) | every family of commitments counts under C08; how they enter a measure stays open |
| A universal unit | values “should be converted to a universal unit (e.g., approximated or exact US dollar values) or removed if that is impossible to engineer into the pipeline.” (470) | conversion through the U.S. dollar at the BIS's rates by the month; every money level also in U.S. dollars |
| Companies whose reporting currency changed (R1, R3) | back “Only if they have no other defects and if the values they hold can be converted.” (474) | 161 came back on 2026-12-01 (156 listed under R1, 5 under R3), each with every value convertible; R1 and R3 now hold only for a company with a value that cannot be converted |
| Short-term and long-term liabilities | “If possible, include short term and long-term liabilities in the list of measures for businesses and companies.” (474) | register rows C17 and C18; non-current liabilities calculated as total less current where untagged, marked |
| Missing values | “I permit the use of flags to differentiate missing, unknown, or otherwise undefined values from zeroes.” (474) | an empty cell is no value, never a zero; four columns of the company table say why; the loader gives None with a mask |

## 33. What stays open

- Whether the calculated liabilities (from total assets less total equity, or total less current liabilities) are kept, or only tagged values count. They are marked, so either is possible without collecting anything again.
- How commitments enter a measure (open since 2026-11-25).
- Current and non-current liabilities of the companies read from report text: not read; their cells are empty and flagged.

---

# Sixth round: rulings of 2026-12-02 on zeros, on non-material changes and on the presentation to models

Added by the AI (Claude Fable 5.2) on 2026-12-02 at 17:37 (decision record, entries 522, 533 and 534). Sections 1 to 33 above are left as written. Where a ruling below changes what a measure document says, `Measures register.tsv`, its readable view and `Measures catalogue.md` (sections 6, 13.2, 13.7, 13.8 and 13.13) were changed in step; how the pipeline carries the rulings out is `Data collection pipeline.md`, section 20.

## 34. The rulings

| Point | The student's ruling (entry) | What the AI did |
|---|---|---|
| A reported zero and a value not found | “I am content with the models being able to tell the difference between a reported zero and a value not found regardless of the reason a value was not found.” (522) | recorded on 2026-12-02: an empty cell stays "not found", whatever the reason, and nothing is filled in |
| Rules that put a zero where no value was found | “If any rules permit or require a zero value to be placed in a cell, row, or column for which a value could not be found by the current pipeline, I declare that such rules are superseded so that models can differentiate between true zero values declared by information sources versus values for which a measure or quantity could not be found, derived, or calculated.” (533) | looked for every such rule in the programs and the helper files; section 35 lists what was found and what was done |
| Non-material changes | “I authorize you to extend or update the pipeline to include sections or modules for resolving all currently known non-material changes so that companies or businesses and economic information values reflect changes to the underlying measured idea or concept.” and “If you believe such a reconciliation is impossible, take note and explain.” (533) | stage 16 of the pipeline: forms of the measures in which each known change is taken out, estimated or flagged, in tables of their own; what cannot be reconciled and why is section 20.4 of the pipeline document. No measure was added, dropped or redefined |
| The presentation to models | “Plan how company values and economic metrics can be presented to models. If it is possible to keep them in separate tables while still allowing models to know the economic metric associated with the company or business information and the time window for the economic measure, that is an acceptable solution.” (533) | a plan with five decisions for the student, `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/plan for presenting company values and economy measures to models (written by the AI, 2026-12-02).md`; nothing of it is built |

## 35. Rules that put a zero where no value was found, or counted a part that was not found as nothing

Counts name their set. "Training-side rows" are rows of the company table whose company is on the training side of the master split.

| # | Rule | Where it stands | How often it acted on a value on disk | What was done |
|---|---|---|---|---|
| 1 | A missing capital expenditure is set to zero where the company has legitimately no long-lived physical assets; a doubtful zero puts the company on the list of companies left out (the student's order of 23:02 on 2026-11-25, entry 234; the register names entries 234 and 239) | register row C07; `Measures catalogue.md`, section 13.2 | never: no program applied it, and the company table has an empty cell for every missing capital expenditure | **superseded.** The register and the catalogue say so. The column shows_physical_assets_in_any_filing stands beside the empty cell |
| 2 | An empty dividend cell of a price file is read as 0, and an empty split factor as 1 | `General tools/build_measure_tables.py`, the price reader | never: in the 976 files of the two price folders the reader before and the reader after the change give the same months, dividends, split factors and split test. Every dividend of 0 and every split factor of 1 of the price table is stated by its provider | **changed in the program:** an empty cell is not stated (None), and its cell of the price table would be empty. The price table in force was not built again |
| 3 | The parts of the approximated split of a bank that the report does not tag (short-term borrowings; long-term debt due within a year) count as nothing inside the sum B04 | `General tools/find_item_values.py`, with_the_split_approximated | in 3,361 of the 3,989 training-side rows with B04 at least one of the two parts is not found | B04 and B05 are unchanged: they are approximations by their definition. **New column** B04_parts_not_found in the adjusted company table names the parts, so that a part not found is not taken for a part of zero |
| 4 | A dash that stands alone in a column of a statement is read as 0 | `General tools/read_values_from_report_text.py`, tokens_in | of the 5,728 values that the company table places from report text (both sides together), 231 are 0. In the three readings of 2026-12-01 that feed them, 2,086 chosen values are 0: 1,892 printed as a dash, 190 as a digit 0, 3 as both, and 1 not in the kept text. In the table of values from report text, 201 of 4,831 rows are 0 (44 accepted by the two program readers, 19 read again on 2026-12-01, 138 by agents); for those the tables do not keep how the zero was printed | **not changed.** The AI reads a dash that a report prints in the item's own column as the report's mark for nil: a zero that the source states. This reading is the AI's; the student may rule that a dash is a value not found, and the cells would then be emptied |
| 5 | The efficiency ratio of a bank takes out the amortization of intangibles only where it is tagged | `General tools/build_measure_tables.py` (B01) | wherever B01 is built without the tag | not changed: the column B01_amortization_of_intangibles_taken_out already says "no: not tagged" |
| 6 | Income from continuing operations is taken as the profit where no discontinued operations are tagged | `General tools/find_company_profit.py`, method 6 | wherever the profit's method is 6 | not changed: the method stands beside the profit (C01_method) |
| 7 | Current liabilities summed from the lines of a balance sheet that are marked current | `General tools/current_liabilities_from_balance_sheet_lines.py` (C19, third kind) | wherever C19_how names the third kind | not changed: C19_how says that the value is a lower bound |

- **A calculated zero is kept.** Where a report states total and current liabilities as the same amount, non-current liabilities are calculated as 0. The ruling names a value that could not be "found, derived, or calculated"; this one is derived from two stated values, and the column values_calculated lists it.
- **Stage 16 puts in no zero.** Every form is empty where an input was not found; the check of the stage counts that no adjusted level stands where the company table has no value (`Checks/check_non_material_changes.py`, K05 and K09).
- **The loader fills nothing** (`General tools/data_loader.py`): an empty cell is None with a mask.

## 36. What stays open after the sixth round

- Whether a dash in a statement column counts as a zero that the source states (row 4 of section 35).
- The parameters and rules of stage 16, all of them the AI's: the base year 2017; the consumer price index of the area that issues a currency; the interpolation of one missing month of a price index; the lease ratio and its bounds; the two tolerances; the tag patterns that mark an accounting rule.
- The five decisions of the plan for the presentation to models (D1 to D5 of the plan).
- From before: how commitments enter a measure; whether the calculated liabilities are kept; whether insurers are cut in two.

# Seventh round: rulings of the evening of 2026-12-02 on how data are aligned and presented to models

Written by the AI (Claude Fable 5.2) on 2026-12-02 at 21:25 (a time that the writing program read from the clock). Decision record, entries 553 to 562.

## 37. The rulings

- **The general rule (entry 561):** “Alignment of economic and business information is more important than restricting model knowledge to the knowledge accessible to economic and business entities. That is my general rule. Remember it and write it down if needed.”
- **Economy values (entries 553, 556, 560):** a value is aligned with the period that it measures and a model may read it for that period, whenever it was published; a value of a year may be read for months inside that year; where a series has no value for the period of the month, the latest earlier value may be read if it is at most 24 months old, with its period and age.
- **The month of publication (entries 553, 559):** a data point beside the value, masked or marked as missing where no well-sourced month can be given; no rhythm is assumed.
- **Company values (entry 559):** a row is handed to a model by the row's own report, with the values in it that were read from a later filing; the 9,816 rows filed more than 24 months after their fiscal year end stay in the tables and never apply; a model is told the age of company values by three numbers.
- **Estimates (entry 559):** “I order you to replace estimates of measures required in the future with features or features with a corresponding flag that marks the measure as absent or unknown, similar to the treatment of measures that could not be calculated or determined by the data pipeline.”
- **The home economy (entry 559):** worked out for each row where the data on disk allow it; a home economy holds until a newer one is known.
- **Stage 16 (entry 559):** the base year 2017 stays; the columns that use later reports may stay.
- **Layout (entry 559):** both forms of a measure side by side in separate columns; one economy table for both sides; the keys as a table; the split tool may read and make the copies as long as no model can use test data for training.

## 38. What followed

- **No estimate of the lease liability** (measures C09 and H03): the estimated liability before the lease rule and total liabilities with it are taken out of the adjusted table; C09_operating_lease_liability_state says whether the liability is stated, absent or unknown (`Data collection pipeline.md`, section 20.8). This also removes the lease ratio and its two bounds from the parameters of stage 16 that section 36 lists as the AI's.
- **A home economy for each row** (measure E08): a new table beside the company table (`Data collection pipeline.md`, section 22). Of the 104,230 training-side rows, 3,356 have another home economy than the company table gives their company.
- **Release calendars and release notes** are kept as text for the month of publication (`Data collection pipeline.md`, section 21); they decide nothing about what a model may read.
- **Not built yet:** the table of publication months, the table of keys, the copies for models and the loader function.

## 39. What stays open after the seventh round

- Whether a company's month reads the latest fiscal year whose report was filed by then (entry 539) or the fiscal year that the month lies in; the AI asks because of the general rule.
- Under which calendar year the IMF files the fiscal years of Hong Kong, Singapore and Thailand (the IMF's page of frequently asked questions does not say).
- The AI's proposal that the 49 rows with a day filed before their fiscal year end and the one row without a day never apply.
- From before: whether a dash in a statement column is a stated zero; whether the outcomes on the price side get a form in real terms; how commitments enter a measure; whether the calculated liabilities are kept; whether insurers are cut in two.

## 40. The ruling on dashes of 2026-12-02 and what followed (added 2026-12-02 at 22:40 by Claude Fable 5.2; decision record, entries 564 and 565)

**The ruling:** “If it is possible to infer whether a dash means zero, not applicable to the business, etc., infer the correct treatment agentically, using scripts and code, or both methods. When the meaning of a dash is ambiguous, treat it as a value that is not found or unknown.” It settles the open point of row 4 of section 35 and of sections 36 and 39.

- **What followed:** stage 14 takes a zero read from a dash only where a sum of the same balance sheet confirms it; otherwise the cell is empty. The rule and its sums are the AI's; `Data collection pipeline.md`, section 24, gives them with the counts.
- **In numbers, both sides together:** of 54 such zeros in the company table 43 stay, and 9 of its 130,816 rows changed; of 15 among the liabilities read again for the table from report text 2 stay.
- **The numbers of row 4 of section 35** (231 zeros among 5,728 values placed from report text) describe the tables as they were before this ruling.
- **Open:** 182 further zeros of the table from report text, for which the tables do not record how the report prints them; the 23 dashes without a sum, which a reading of their reports could settle.

## 41. The student's words of 22:53 and 22:55 on 2026-12-02 on dashes that a program cannot resolve, and what followed (added 2026-12-02 at 23:55 by Claude Fable 5.2; decision record, entries 567, 568 and 570)

**The ruling:** “If you cannot work through what a dash means, treat it as an unknown value but keep track in an appropriate helper file or new file of which dashes you could not resolve in a token-efficient way.”

- **What followed:** the 182 zeros of the text run were looked up in the report texts on disk. 27 are written with a digit and stay; 11 dashes are confirmed by a sum and stay; 144 dashes are unknown values now. With the 24 of section 40 that makes 168 dashes not taken as zero, listed in `Dashes not resolved.tsv`. `Data collection pipeline.md`, section 25.
- **This closes** the first open point of section 40. The second stays: a reading of the reports could settle the 168; no agent reads them unless the student orders it.
