# The student's answers of 21:02 on 2026-12-01, and what followed

**Written by the AI (Claude Opus 5.5) on 2026-12-01 from 21:41, for the student; section 6.1 was added after its sources were checked (21:51 to 21:55).** It reports what the AI did on the message of 21:02:33 (decision record, entries 490 and 491). The choices marked as the AI's are the AI's; the student has not ruled on them. Every number below stands in the table of section 9 with the saved output of this folder that printed it, or is a sum or difference of numbers there, as the text says. The exceptions are the dates, the numbers of paragraphs, rules and items, and the source keys of section 6.1, which belong to the sources: they stand in `SOURCES.md`, in the helper agent's report and in the table of the AI's lookups. `check_note_numbers_of_21.02.py` beside this note looks each number of the table up in its output.

## 0. In short

- **The 8 trusts are out** (section 2). Rule R8 found exactly them. They are out of the list of companies (20,901 rows), the master split (4,169 units on the test side) and the coverage (15,755 companies). After the stages ran again, R8 finds no company more.
- **The split of banks is a pair of measures of its own** (section 3): register rows B04 and B05, with items and columns of the same names.
- **The column of the row's own year** (section 4) filled 28 rows more of option C and 4 first years, from the readings' tables on disk; nothing was fetched.
- **Every check passes** (section 5); 585 tests, none failed.
- **Summed current liabilities** (section 6): the files on disk do not support it as a plain sum of tagged items. On the 93,614 rows that tag a total, such a sum lands within one percent of it in only 205. Each filing's own balance-sheet lines would be needed, and they are on disk for one quarter only. Section 6.1 sets out how far the measure carries outside the United States:
  - tagged filings (the EU, the UK, Japan) would allow the same sum, with the same need for each balance sheet's lines;
  - statements filed as documents (Canada) would not;
  - none of those filings is on disk;
  - under every set of rules read, it applies only to companies whose balance sheet has a current section.
- **The price run of 16:00** keeps its command; its first line will name 416 companies left out and 19 rows passed over, none in the stretch it can fetch.
- **Nothing is committed.**

## 1. The answers and the AI's reading

The student's words stand in the decision record, entry 490, and in `Log evidence/Your messages word for word (2026-12-01, fifty-sixth copy, transcript beginning 97b6682f).md`, message 87. The AI's reading, which the student may correct:
- **"Exclude these extremes."** The 8 trusts leave as the 407 of rule R7 did. The rule names the property the student was shown: an equity placed from report text below a thousandth of its row's total assets. A tagged equity is not judged by it.
- **"Only do it for files that are already on disk."** The tie by the column of the row's own year uses the readings' tables on disk, whose candidate rows keep every column's number as printed. The reports themselves were deleted after their reading, and none is fetched again.
- **"I permit renaming the measures."** The approximated split of banks gets register rows, items and columns of its own.
- **The question on proposal 2** is answered here; nothing of it is built.

## 2. The 8 trusts (rule R8)

- **Who.** MESABI TRUST (company 65172; "Trust corpus 3") and 7 CurrencyShares trusts (companies 1353611, 1353612, 1353613, 1353615, 1353616, 1353617 and 1433995; equity printed as dashes, read as 0). Rule R8 found 8 companies, all 8 not yet listed.
- **What was done**, by the tools of stage 6b:
  - `Companies left out of the collection.tsv` has 416 rows now.
  - The take-out left 20,901 rows in the list of companies and 20,901 units in force in the master split, 4,169 of them on the test side. Of all 416 units taken out, 95 were on the test side and 321 on the training side.
  - The coverage now covers 15,755 companies.
- **After the stages ran again**, rules R7 and R8 find no company more.
- **The price run.** Of the 8, only MESABI TRUST has a row in the run's queue, at rank 1,803. The run passes over 19 rows now. The run can fetch about 425 symbols (400 + 25 by the play-through of 14:20), so it fetches the same symbols as before.

## 3. The split of banks as measures of its own

| Before | Since 21:07 |
|---|---|
| inside register rows C17 and C18 | register rows B04 "Liabilities due on demand or within a year, approximated" and B05 "Liabilities due after a year, approximated", in the group of banks and lenders |
| items C17_approximation and C18_approximation of stage 6 | items B04 and B05 |
| columns C17_current_liabilities_approximated_from_maturities and C18_noncurrent_liabilities_approximated_as_total_less_that | columns B04_liabilities_due_on_demand_or_within_a_year_approximated and B05_liabilities_due_after_a_year_approximated_as_total_less_b04, each with its dollar column |

- **What did not change:** the formula, the rows (5,087 fiscal years in the build of 21:25), and that the split never fills C17 or C18.
- **What else changed:** the catalogue's section 13.3 has two rows more, rows C17 and C18 of the register point to B04 and B05, checks K27 and K29 and the raw-file check read the new names, and the tests of stages 6 and 14 were changed in step.
- **Not changed:** two one-off programs of this folder that read the old column names. They ran before the change and are kept as they ran.

## 4. The column of the row's own year

**The rule** (`General tools/build_measure_tables.py`, values_for_the_row; the rule is the AI's):
- Where the column that `choose` read (the latest year) does not tie a report to its row, the column whose heading names the row's own year is tried by the same tie.
- Fiscal years ending in January to March are left out: a company may head their column with the year of the end or with the year before.
- The balance sheet must balance in that column, and every value is taken from that column of its own row.
- The method and note of each value name the column, and check K30 explains such values by its own reading of the columns.

**What it gave** in the build of 21:25:

| Reading | Rows placed by the column of their own year | Tied in that column, nothing to fill | Tied, but the balance sheet does not balance in that column |
|---|---|---|---|
| option C | 28 | 162 | 3 |
| first years (G) | 4 | | |

Option C now fills current liabilities in 114 rows, and the first years fill 1,634 rows. Rows with current liabilities in the table by fiscal year: 96,025.

## 5. The rebuild and the checks

**The order**, from 21:15: R8 (`find --write`), take-out, the coverage, stage 4, stage 6, stage 14 (the build of 21:25, its tables written at 21:26), R7 and R8 as a dry run, then the price tool's own queue. The files replaced by each step stand in folders whose names say why.

**Checks** (item values of 21:20, company tables of 21:25):
- `Checks/check_measure_tables.py`: 30 of 30. K30 finds all 1,773 rows with placed values (5,728 values) explained, and a planted error makes it fail.
- **Raw-file check**, parts S and T, as at 16:31 and 17:55: 0 entries unverified, and no sample written.
- **Other checks:** column check the same 2 findings; price queue 18 of 18; split 0 failures; register 9 of 9.
- **Tests:** 585, none failed.

## 6. Current liabilities summed from their tagged line items: where it would apply

**What was measured on disk** (`measure_where_current_liabilities_could_be_summed.py`; counts only, nothing built):
- **The line items.** In the SEC's statement data set of 2026q3, 5,125 of 6,511 balance sheets show total assets and then a total of current liabilities. Between the two they present 190 tags of standard taxonomies in at least 5 balance sheets: 126 of us-gaap and 64 of ifrs-full. AccountsPayableCurrent is the most used.
- **The rows the measure was proposed for**: the rows whose report tags current assets but no total of current liabilities, 1,686 rows of 563 companies. Of them, 1,654 rows of 562 companies tag at least one current line item at the row's date:
  - by home economy: 1,037 United States, 617 other;
  - by form: 1,365 annual reports 10-K, 162 of form 20-F and 37 of form 40-F (the forms of foreign issuers), the rest amendments and transition reports;
  - by taxonomy: 1,552 us-gaap, 97 ifrs-full, 5 both.
- **Balance sheets without a current section** (24,457 rows of 2,985 companies, 20,495 of the rows with a line item in finance, insurance and real estate) are no case for the measure: they have no current section to sum, as a bank's. Their split is approximated by B04 and B05 where the tags allow it.
- **The test on the rows that tag a total**, 93,614 rows with line items: the plain sum of the listed line items tagged at the row's date lands within one percent of the total in 205 rows; one to ten percent below in 403; more than ten percent below in 17,975; more than one percent above in 75,031.
  - Above: a report tags a line and also its parts (in a note), and the plain sum counts both.
  - Below: items under a filer's own tags, which the file of tagged facts does not hold, or items not tagged.

**What follows for the files on disk.**
- The file of tagged facts gives the values but not which of them stand on the balance sheet's face. A sum that does not double count needs each filing's own lines: its presentation, which the SEC's statement data sets hold (table pre) for the filings of their quarter.
- On disk: the data set of 2026q3 and the notes data set of April 2026. They hold 4 of the reports of option C (counted on 2026-12-01 for the note on the orders of 17.24).
- The SEC publishes such data sets for every quarter since 2009. Fetching them would be new downloads from the SEC, which counts no request slots; it is the student's to decide.

**Across jurisdictions and filing formats**: see section 6.1 (sources read on 2026-12-01).

### 6.1 Across jurisdictions, filing formats, the files on disk and companies

**How the sources were read** (blocks S087 to S096 of `SOURCES.md`). A helper agent (Claude Sonnet 5.5) searched the rules and the filing systems and reported quotations with their addresses; its report is saved in this folder (S087). The AI then looked each quotation up in the text of its page in the app's browser (`look_up_quotations_in_the_open_page.js`; the answers are in the table `quotations of the helper agent looked up in the pages, 2026-12-01 21.51 to 21.55 …tsv`). Marks:
- **C**: the quotation stands in the page's text as the AI's browser showed it;
- **R**: known from the helper agent's report only (pages of ifrs.org did not open in the AI's browser, and the AI opened no PDF file);
- **M**: the AI's memory, not checked.

Two quotations of the agent differ from their pages in small things: the ESMA page has a space before a closing parenthesis, and the ASC page shows its heading in capitals. The quotations below are the pages' words.

**The measure needs three things of a filing.**
1. A balance sheet with a current section. Whether it has one depends on the accounting rules the company follows.
2. Numbers that are tagged, so that a program can read the line items.
3. The lines of the balance sheet's face, so that a sum counts each line once. On the SEC's files the plain sum comes within one percent of the total in only 205 of 93,614 rows (section 6).

**1. Does the balance sheet have a current section?**

| Rules | What they say | Mark |
|---|---|---|
| United States, Regulation S-X, rule 5-02 (commercial and industrial companies) | a heading "Current Liabilities, When Appropriate", and the caption "Total current liabilities, when appropriate." | C (S089) |
| United States, rules 9-03 (bank holding companies) and 7-03 (insurance companies) | no current section: the word "current" does not occur in either rule's text. Rule 9-03 has a caption "Short-term borrowing."; rule 7-03 asks that notes payable, bonds, mortgages and similar obligations be stated as "(1) short-term debt and (2) long-term debt including capitalized leases." | C (S089) |
| IFRS, IAS 1 paragraph 60, as adopted in the EU in 2008 | current and non-current liabilities as separate classifications, "except when a presentation based on liquidity provides information that is reliable and more relevant." Paragraph 63: "For some entities, such as financial institutions, a presentation of assets and liabilities in increasing or decreasing order of liquidity provides information that is reliable and more relevant" | C (S088) |
| IFRS, IAS 1 paragraph 69 | a liability is current if the entity expects to settle it in its normal operating cycle, holds it primarily for trading, must settle it within twelve months after the reporting period, or "does not have an unconditional right to defer settlement of the liability for at least twelve months after the reporting period." | C (S088) |
| IFRS 18, which replaces IAS 1 for annual periods beginning on or after 1 January 2027, paragraph 96 | the same two classifications, "except when a presentation based on liquidity provides a more useful structured summary." | R (S087, item 1c) |
| United Kingdom, companies whose accounts follow the Companies Act formats (Schedule 1 of the Regulations of 2008 on the accounts of large and medium-sized companies) | Format 1 has "Creditors: amounts falling due within one year", "Total assets less current liabilities" and "Creditors: amounts falling due after more than one year" | C (S093) |
| Japan | the agent could not tell whether the taxonomy of Japanese standards has an element for total current liabilities: its lists of accounts are spreadsheet downloads, which the agent did not open. EDINET's taxonomy for IFRS filers has separate trees for a current and non-current balance sheet and for one in order of liquidity. | R (S087, items 6b and 6c) |

What follows:
- **Who has a current section.** Under every set of rules read, a commercial or industrial company's balance sheet has a current section. Banks, insurers and other financial institutions may have none. So in every jurisdiction the measure applies only to companies with a current section. For the others the split of banks (B04, B05) is the counterpart, as it is in the SEC's files.
- **The definitions are worded differently.** IAS 1's four criteria include the operating cycle; the British format says "due within one year". The U.S. definition of a current liability was not read: it is set by the accounting standards, not by Regulation S-X. How far the totals differ in practice was not measured.
- **Which IAS 1 text was read.** It is the EU text of 2008; later amendments were not read. In IFRS 18's paragraph 101(d), as the agent quotes it, the right to defer settlement is no longer called "unconditional" (R).

**2. Are the numbers tagged?**

| Where | What the source says | Mark |
|---|---|---|
| United States, the SEC (forms 10-K, 20-F, 40-F) | tagged facts. The SEC's statement data sets also hold each filing's lines (table pre), one set every quarter since 2009 (section 6). | on disk |
| European Union, ESEF (the annual financial reports of issuers) | "All AFRs are prepared in XHTML (eXtensible HyperText Markup Language)". IFRS consolidated statements "are marked-up with the labels or tags contained in the ESEF taxonomy using Inline XBRL". The primary statements "are marked up in detail"; the notes are tagged in blocks. "The taxonomy used for ESEF is an extension of the IFRS Accounting Taxonomy." | C (S090) |
| | the rules apply from financial years beginning on or after 1 January 2020, a year later where a member state chose so | R (S087, items 3a-iii and 3a-iv) |
| United Kingdom, listed issuers (FCA) | IFRS group financials "must be in the tagged, structured digital format using iXBRL tags selected from a generally accepted taxonomy." | C (S091) |
| United Kingdom, accounts filed at Companies House | "From 1 April 2028, you’ll only be able to file accounts with Companies House using commercial software, in inline extensible Business Reporting Language (iXBRL) format." | C (S092) |
| Japan, EDINET | filers submit their financial statements in XBRL "for fiscal years starting in or after April 2008" (C, S094). They now file in Inline XBRL (R, S087, item 6a-ii). | C and R |
| Canada (filing system SEDAR+) | "Currently, voluntary XBRL filings are considered supplementary filings because issuers must continue to file their financial statements in PDF format as required by securities legislation." (an undated page that still names the older system SEDAR; S095). The CSA notice of the voluntary program is withdrawn, dated "06/09/2023" as printed (S096). | C |
| | in June 2026 the CSA called comments that asked for XBRL "out of scope for this policy project" | R (S087, item 7c) |
| Philippines (PSE EDGE) | `Data source catalogue.md` (section 9.8) says statements there are documents, not data files, "as far as seen", and marks the site as read in the browser. `SOURCES.md` (S027, S028) says the AI never accessed it, and no entry of the decision record tells of a reading. The two files disagree, and the AI did not read PSE EDGE on 2026-12-01, so this point is unconfirmed. | unconfirmed |

What follows:
- **Tagged filings** (the EU, British listed issuers, Japan, and foreign issuers at the SEC). A program can read the line items, so the same sum could be made. It meets the same problem as on the SEC's files: without the lines of each balance sheet's face, a sum counts a line together with its parts, or misses lines filed under a filer's own tags. No source read says whether those systems' filings carry their lines in a form a program can read, as the SEC's table pre does. From the AI's memory (M, not checked): an XBRL filing that has its own taxonomy extension carries a presentation linkbase, which holds those lines.
- **When the total is tagged.** Where the face of the balance sheet shows a total of current liabilities, a filing tagged "in detail" tags that total itself. In the IFRS taxonomy the tag is CurrentLiabilities, which stage 6 already reads for C17, together with us-gaap's LiabilitiesCurrent (`General tools/find_item_values.py`). The sum would be needed only where the face shows current lines without their total. This is the AI's inference from the ESMA page, not something a source states.
- **Statements filed as documents** (Canada, as the OSC page says). With no tags, no sum can be made by program. The numbers could be read only from the text, as stage 7 reads report text, which is a different method with errors of its own.
- **Under IFRS 18** (from 2027), the split into current and non-current carries on (R).

**3. What is on disk.**
- **Only filings with the SEC.** No filing from ESEF, the FCA, Companies House, EDINET, SEDAR+ or PSE EDGE is on disk. `Data downloads/Download manifest.md` names none of those systems; its one row of `filings.xbrl.org`, a public index of European filings, is the first page of that index, of which only the count and the first record were read (S059). EDINET was not opened (`Data source catalogue.md`, section 9.8).
- **Non-US companies** are on disk only as foreign issuers that file with the SEC. Of the 1,654 rows the measure was proposed for:
  - 617 are of companies with another home economy;
  - 162 are on form 20-F and 37 on form 40-F;
  - 97 tag with ifrs-full and 5 with both taxonomies.
  The measure would meet these rows as it meets the others.
- **The lines of each balance sheet** (table pre) are on disk only for the data set of 2026q3 and the notes data set of April 2026. They hold 4 of the reports of option C (section 6).

**4. Which companies.**
- **It applies to** a company whose balance sheet has a current section but whose filing tags no total of current liabilities for the row's date. On disk that is 1,654 rows of 562 companies that tag a current line item.
- **It does not apply to** balance sheets without a current section, such as those of banks and insurers: 24,457 rows of 2,985 companies, with 20,495 of the rows with a line item in finance, insurance and real estate. Under IFRS, financial institutions may order their balance sheet by liquidity (IAS 1, paragraph 63), so the same holds outside the United States.

**The answer to the question of 21:02, in short.**
- **Other jurisdictions and filing formats.** Where statements are tagged (the EU's ESEF, the UK's listed issuers, accounts at Companies House from 1 April 2028, Japan's EDINET), the measure can be calculated as a sum of tagged lines. It needs each balance sheet's lines, just as at the SEC. Where statements are filed as documents (Canada), it cannot be calculated by program.
- **Filings on disk.** None of those filings is on disk. On disk the measure is open only for SEC filers, and reliable only for the filings whose lines are on disk.
- **Companies.** In every jurisdiction read, it applies only to companies whose balance sheet has a current section.

**Not read** (the agent's list in S087, and the AI's own gaps):
- IAS 1 as now in force (ifrs.org asks for a subscription);
- Delegated Regulation (EU) 2019/815 as published;
- the FCA's rules after 27 July 2023;
- an element for total current liabilities in the taxonomy of Japanese standards;
- whether SEDAR+ accepts XBRL now (its pages refused the agent);
- the U.S. definition of a current liability;
- whether filings outside the SEC carry their balance sheet's lines in a form a program can read.

## 7. Faults of the AI

- **(a) A time written without the clock, twice.** "21:14" in four comments for a change made at 21:07, and "21:38" for a section written at 21:37. Both were corrected before anything ran on them.
- **(b) Message 86 not logged.** The student's question of 18:06:49 had no entry until message 87 came; entry 489 records it.
- **(c) A test helper missed by the renaming.** Test T54 picked the split's items by the end of their old names; it failed once and was changed to the new names.
- **(d) Times written without the clock, three more.** In the header of `look_up_quotations_in_the_open_page.js`, the AI wrote:
  - 21:55 for a file written at 21:51;
  - then 21:56 and 22:00 for the times of two corrections.

  They were corrected at 21:55 and 21:59 from the clock and the file's times of change. This is the same fault as (a), and it came back although the lesson was known.
- **(e) Two more times not taken from the clock, after entry 491 was written (which does not count them).**
  - The heading of the decision record's addition to section 5 said 22:05, although the clock read 22:04:32 just before.
  - A remark in `File index.md` said "until 22:06" for a change made at 22:05:55.

  Both were corrected at once from the clock and the files' times of change.
- **(f) A row of `File index.md` that the check could not read.** The AI had written the five folders set aside by the run of 21:15 as one row with five paths. `General tools/check_helper_files.py` reads a row only when its first cell holds one path, so it reported the files of four of those folders as covered by no row (its run of 22.05, saved as superseded). The row was split into five, and the run of 22.06 no longer reports them. That run's only new warnings since 20:24 are two program names in entry 491, written without their folder. The entry stays as written, since the record is append-only; the folder is the note's, which the entry names.

## 8. Who decided what; open

- **The student (entry 490):** the 8 trusts excluded; the column of the row's own year only from files on disk; the measures of the split renamed; a question on proposal 2.
- **The AI's choices, to be judged:**
  - rule R8 by the property the student was shown, not by a list of names;
  - the names B04 and B05 and their wording;
  - years ending in January to March left out of the column of the row's own year;
  - the reading of "files that are already on disk" as the readings' tables, since the reports were deleted;
  - for section 6.1:
    - the sources a helper agent was asked to search (the rules of the United States, IFRS, the EU, the United Kingdom, Japan and Canada);
    - its quotations looked up in their pages rather than taken as given;
    - its PDF files and the pages of ifrs.org not opened by the AI, so what they say is marked R.
- **Open, the student's to decide:**
  - proposal 2, now with the answer of sections 6 and 6.1;
  - whether to restore the committed version of the raw-file check's sample (entry 488);
  - **a disagreement between two helper files, found while writing section 6.1.** `Data source catalogue.md` (section 9.8) marks PSE EDGE as read in the browser (C, S027, S028). `SOURCES.md` says the AI never accessed it, and no entry of the decision record tells of a reading. The AI changed neither file.

## 9. The numbers and where each was printed

| Number | Value | File of this folder (beginning of its name) | Text on the line |
|---|---|---|---|
| companies found by R8 | 8 | search for companies to leave out, a dry run of 2026-12-01 21.13 | R8, an equity placed |
| rows of the list of companies left out | 416 | search for companies to leave out, run of 2026-12-01 21.15 | rows now |
| rows of the list of companies | 20901 | take-out of the companies left out under rule R8, run of | rows without them |
| units in force | 20901 | take-out of the companies left out under rule R8, run of | units in force |
| units on the test side | 4169 | take-out of the companies left out under rule R8, run of | on the test side |
| units taken out on the test side | 95 | check of the master split, run of 2026-12-01 21.15 | on the test side |
| units taken out on the training side | 321 | check of the master split, run of 2026-12-01 21.15 | on the training side |
| covered companies | 15755 | coverage, build of 2026-12-01 21.15 | by this build |
| companies found by R8 after the stages | 0 | search for companies to leave out, a dry run of 2026-12-01 21.26 | R8, an equity placed |
| rows passed over by the price run | 19 | rows the price run passes over | passed over because |
| rank of MESABI TRUST | 1803 | rows the price run passes over | lowest rank |
| symbols the run can fetch | 425 | rows the price run passes over | symbols |
| at the first provider | 400 | rows the price run passes over | requests of the run |
| at the second provider | 25 | rows the price run passes over | requests of the run |
| fiscal years with the split of banks | 5087 | company tables, build of 2026-12-01 21.25 | B04_liabilities_due_on_demand_or_within_a_year_approximated |
| rows of C by the column of their own year | 28 | company tables, build of 2026-12-01 21.25 | current liabilities read on 2026-12-01 \| placed by the column of the row's own year |
| rows of C tied in that column, nothing to fill | 162 | company tables, build of 2026-12-01 21.25 | current liabilities read on 2026-12-01 \| tied by total assets, nothing to fill in the column of the row's own year |
| rows of C whose balance sheet does not balance in that column | 3 | company tables, build of 2026-12-01 21.25 | does not balance in that column |
| first years by the column of their own year | 4 | company tables, build of 2026-12-01 21.25 | first years read on 2026-12-01 \| placed by the column of the row's own year |
| current liabilities placed from C | 114 | company tables, build of 2026-12-01 21.25 | current liabilities read on 2026-12-01 \| values placed \| C17 |
| first years placed | 1634 | company tables, build of 2026-12-01 21.25 | first years read on 2026-12-01 \| placed \| |
| rows with current liabilities | 96025 | company tables, build of 2026-12-01 21.25 | fiscal years with a value \| C17_current_liabilities |
| rows with placed values | 1773 | check of the tables of measures in force, run of 2026-12-01 21.26 | K30 |
| values placed | 5728 | check of the tables of measures in force, run of 2026-12-01 21.26 | K30 |
| checks passed | 30 | check of the tables of measures in force, run of 2026-12-01 21.26 | checks \| 30 |
| entries not verified | 0 | raw-file check on the item values of 21.20 | entries not verified |
| findings of the column check | 2 | column check on the item values of 21.20 | total \| findings |
| checks of the price queue | 18 | check of the price queue, run of 2026-12-01 21.26 | checks \| 18 |
| failures of the split check | 0 | check of the master split, run of 2026-12-01 21.35 | failures |
| checks of the register | 9 | check of the measures register, run of 2026-12-01 21.36 | checks \| 9 |
| tests | 585 | tests of the 18 programs with tests, run of 2026-12-01 21.35 | sum \| tests |
| balance sheets of 2026q3 | 6511 | where current liabilities could be summed | balance sheets in the statement data set |
| with total assets and then a total of current liabilities | 5125 | where current liabilities could be summed | with total assets and then a total of current liabilities |
| tags of current line items | 190 | where current liabilities could be summed | tags of current line items |
| of us-gaap | 126 | where current liabilities could be summed | us-gaap |
| of ifrs-full | 64 | where current liabilities could be summed | ifrs-full |
| rows the measure was proposed for | 1686 | where current liabilities could be summed | current assets tagged, current liabilities not tagged \| rows |
| their companies | 563 | where current liabilities could be summed | current assets tagged, current liabilities not tagged \| rows |
| of them with a current line item | 1654 | where current liabilities could be summed | current assets tagged, current liabilities not tagged \| rows |
| their companies | 562 | where current liabilities could be summed | current assets tagged, current liabilities not tagged \| rows |
| home economy United States | 1037 | where current liabilities could be summed | current assets tagged, current liabilities not tagged \| home economy \| United States |
| home economy other | 617 | where current liabilities could be summed | current assets tagged, current liabilities not tagged \| home economy \| other |
| form 10-K | 1365 | where current liabilities could be summed | current assets tagged, current liabilities not tagged \| form of the report \| 10-K |
| form 20-F | 162 | where current liabilities could be summed | current assets tagged, current liabilities not tagged \| form of the report \| 20-F |
| form 40-F | 37 | where current liabilities could be summed | current assets tagged, current liabilities not tagged \| form of the report \| 40-F |
| taxonomy us-gaap | 1552 | where current liabilities could be summed | current assets tagged, current liabilities not tagged \| taxonomy of the items \| us-gaap |
| taxonomy ifrs-full | 97 | where current liabilities could be summed | current assets tagged, current liabilities not tagged \| taxonomy of the items \| ifrs-full |
| both taxonomies | 5 | where current liabilities could be summed | current assets tagged, current liabilities not tagged \| taxonomy of the items \| ifrs-full+us-gaap |
| rows without a current section | 24457 | where current liabilities could be summed | no current section tagged \| rows |
| their companies | 2985 | where current liabilities could be summed | no current section tagged \| rows |
| of their rows with a line item, finance | 20495 | where current liabilities could be summed | no current section tagged \| industry division \| finance, insurance, real estate |
| rows of the test | 93614 | where current liabilities could be summed | of them with current line items tagged |
| within one percent | 205 | where current liabilities could be summed | within one percent |
| one to ten percent below | 403 | where current liabilities could be summed | one to ten percent below |
| more than ten percent below | 17975 | where current liabilities could be summed | more than ten percent below |
| more than one percent above | 75031 | where current liabilities could be summed | more than one percent above |
| reports of option C in the data set of 2026q3 | 4 | what the orders of 17.24 changed | 2026q3.zip |
