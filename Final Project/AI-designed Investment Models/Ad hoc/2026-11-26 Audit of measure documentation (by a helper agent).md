# Audit of measure documentation — written by a helper agent (Claude Sonnet) on 2026-11-26 at the AI's request; findings not yet checked by the main AI

Scope: read-only. Read in full: `Measures catalogue.md` sections 2.2, 2.3, 4.2, 7, 12, 13. Read in part (by section headings, Grep and the cited passages): the other documents named in the request. Not read: the whole decision record (only entries 15, 62, 63, 64, 87, 107, 190, 226, 234, 238, 239, 240, 242, 263 were located by Grep and their first lines seen). Not checked: the contents of any table on disk (only file names and, for `units.csv`, its first lines); whether any program really computes what section 13 says; whether numbers in documents are right. "Section 13" below means `Measures catalogue.md` section 13 (lines 358 to 456).

## 1. Section 13, measure by measure

Columns: D = definition in section 13; R = ruling or source link; P = program link; T = table on disk, or a statement that none exists.
"Yes" means a link is written in the section's row; "partial" means it points to a whole section or folder, or only part of the row.

### 13.2 Ten company items (lines 373 to 398)

| Measure | D | R | P | T | What is missing |
|---|---|---|---|---|---|
| Net income (profit) | yes (student's words plus AI's reading) | yes (section 2.3; entries only inside 2.3: 189 to 191, 219) | yes (`General tools/find_company_profit.py`; text search program `search_filing_text_for_profit.py` is in 2.3, not in 13) | yes (`Processed data/Company profit/`, folder only; file names are in 2.3) | no direct entry number in section 13 (the row gives section 2.3 only) |
| Total assets | yes ("the balance-sheet total") | partial (section 2.1 and `Coverage and spreads.md` section 1; no entry) | partial (`find_essential_items.py` only; the programs behind `Statement files joined/` are not named) | partial (folders `Essential items/` and `Statement files joined/`, no file names) | the SEC definition source is not in the row (13.6 gives S029, S051, S053 for the kind) |
| Equity | yes ("total equity of the balance sheet"; does not say whether it includes non-controlling interest) | partial (as above) | partial | partial | same as total assets |
| Cash from operations | yes | partial | partial | partial | same |
| Share pay | yes | yes (`Rulings...` sections 3, 14) | no | yes: states "counted, not built into a table" | no program named; the counts are in no named table |
| Buybacks | yes | yes (same) | no | yes: "counted, not built into a table" | same |
| Capital expenditure | yes | yes (entries 234, 239) | partial (the table named is made by a program not named in the row; `General tools/find_physical_assets_and_capex.py` exists) | yes (`Processed data/Essential items/physical assets and capital expenditure by company.tsv`; "rule is not yet applied") | program not named |
| Purchase obligations off the balance sheet | yes ("commitments disclosed outside the balance sheet") | partial (`Work in progress.md` section 3, no entry) | no (`find_commitment_facts.py`, `choose_commitment_tags.py`, `search_filing_text_for_commitments.py` exist; none named) | yes (`commitment tags.tsv`; "no values table") | programs |
| Lease liabilities | yes | partial (sections 2.1 and 6 of the catalogue; no entry) | no | yes: "counted, not built into a table" | program; ruling that made it one of the ten is only in `Coverage and spreads.md` section 1 (named in the header line above the table, not in the row) |
| Number of shares | partial ("shares outstanding"; which tag, and which date, is not said; the catalogue's example in 4.2 uses the balance-sheet date and says a careful version uses the cover-page count) | partial (section 2.1) | no | partial (`Processed data/Essential items/`, folder only) | program; the date question |

### 13.2 Further items and the ratio paragraph (lines 389 to 398)

| Measure | D | R | P | T | What is missing |
|---|---|---|---|---|---|
| Revenue | partial (a use, not a definition; revenue tags not named) | yes (entries 238, 240, 242) | no (`General tools/find_revenue.py` exists, not named) | yes (`revenue by company.tsv`) | definition; program |
| Physical assets | no (a use only) | yes (entry 234) | no | no | everything but the entry |
| Free cash flow | yes | yes (S031; `Banks and insurers.md` section 6) | no | no (not stated whether any table holds it) | table statement |
| Return on assets, return on equity, equity against total assets | partial: "each at the value of the year's end"; the formulas themselves are only in section 2.2 and `Banks and insurers.md` section 10, not in section 13 | yes (`Banks and insurers.md` section 10) | no | no statement | formulas, program, table statement. These three are in a paragraph, not in a table row |

### 13.3 Banks, lenders and insurers (lines 400 to 411)

| Measure | D | R | P | T | What is missing |
|---|---|---|---|---|---|
| Efficiency ratio (banks) | yes (formula) | yes (`Banks and insurers.md` sections 8, 10; section 9, S062) | no | no statement (the section 13.1 text says only that the table of companies and measures "has not been built") | program, table statement; no entry number (the section says the AI could not find the entry of one ruling again) |
| Net interest income against total assets | yes | yes | no | no statement | same |
| Deposits against total assets | yes | yes | no | no statement | same |
| Claims against premiums | yes | yes (S063) | no | no statement | same |

The ruling that banks, insurers and other finance companies with incomplete items are "reported to the student and nothing is done to them" has no entry number in section 13 (the section says so itself).

### 13.4 Economy (lines 413 to 424)

| Measure | D | R | P | T | What is missing |
|---|---|---|---|---|---|
| Government debt | yes | yes (`Rulings...` sections 13, 30) | no (none of the programs in `General tools/` is for economic series; I did not search them for BIS or IMF reading and cannot say) | no statement (the downloads are in `Data downloads/BIS/` and others; no `Processed data/` table for economy series exists, see part 4) | table statement; program |
| Private debt | yes (three sources named, "each with its source's definition" but the definitions are not in section 13; they are in `Rulings...` section 4) | yes | no | no statement | same |
| Real disposable personal income (US) | partial ("kept as in the catalogue"; series ids only) | partial (section 3.1 and 7) | no | no statement | definition in words in section 13; data table |
| Household income outside US | partial | yes | no | yes: "no values downloaded" | program |
| Private GDP generation | no ("all three U.S. candidates kept for now"; the three are not named in section 13) | yes (entry 63 is cited in section 13; entry 63 as I saw it begins with private debt, "Dialog C". I did not read the rest of it, so I cannot say whether it also rules on private GDP) | no | no statement | the three candidates; table statement |
| Real consumer spending by category | partial (two table types named) | yes (sections 7, 18) | no | partial ("BEA monthly file"; no path) | path, program |
| Real wages | yes (series, price index) | yes (section 17) | no | no statement | table statement |
| Link company to jurisdiction | yes | yes | no | yes (`companies.tsv`) | program (`build_company_list.py` exists, not named) |

Not one of the 8 economy rows names a program or says whether a table of values exists, except "no values downloaded" (household income abroad) and the company link.

### 13.1 Frame
All six rows point to a place. "Holding periods: 1 month to 5 years" is a range; the ruling in `Stage 5 report.md` section 9 lists 1 month, 3 months, 1, 2, 3, 4 and 5 years (2 months and 6 months are not in the list). Read as a list of every month count it would be wrong; read as the end points it is true.

## 2. Statements elsewhere that conflict with section 13 or are not in it

| # | Where | What it says | Where section 13 stands |
|---|---|---|---|
| 2.1 | `Banks and insurers.md` section 5, line 137 to 151 | "So the company items are now nine" | Section 13.2: ten. `Coverage and spreads.md` section 1 (line 14) also says ten and section 12 lists it as the later ruling. `Banks and insurers.md` section 5 carries no note in the lines I read that it is overtaken. |
| 2.2 | `Banks and insurers.md` section 5 (lines 137 to 140) and section 6 | "Free cash flow after pay in shares" presented as "back in" | Section 13.2 lists free cash flow only; section 12 says "No ruling strikes the two built rows" (free cash flow after pay in shares; buybacks against pay in shares). Section 13 neither lists them as chosen nor as dropped. Status unstated in section 13. |
| 2.3 | `Banks and insurers.md` section 5 (line 210): "For ordinary companies ... revenue, gross profit and the margins, operating income, dividends, earnings per share, long-term debt" | Columns for companies outside finance, "that you have not dropped" | None of these appears in section 13. They are in `Measures catalogue.md` section 2.2 (as are accruals, gross profitability, paid out to owners, net margin). "Strike none, add none" (`Rulings...` section 27) means they were not struck, yet section 13 ("the measures chosen so far, in one list") omits them without a note. |
| 2.4 | `Rulings on measures and what followed.md` section 22, line 329 | "Return on invested capital stays a candidate" | Section 13.5: dropped. The `Rulings...` section 31 opening line says it was overtaken at 17:32:55; section 22's own row carries no note (section 12's table does not list it). A reader of section 22 alone would see it as a candidate. |
| 2.5 | `Measures catalogue.md` section 2.2 (Gemini overlap, "Gross profitability", "Accruals" marked "G names the measure") | Gross profitability and accruals are defined in the catalogue | Section 13 does not say whether they are kept or dropped. Section 12's row on "the seven measures of the Gemini report" covers seven others (see `Rulings...` section 5 table); gross profitability and accruals are not among the seven listed there. Status of these two: not stated anywhere I read. |
| 2.6 | `Measures catalogue.md` section 4.2 | Market value, "Price per profit on free cash flow", "Price per profit on cash from operations" | Section 13.1 names the question form "Price per profit" and 13.2 says the number of shares "gives market value", but the two ratio definitions are not in section 13. Section 12 overtakes only the "Price change, raw" row. |
| 2.7 | `Stage 5 report.md` section 9 (line 175 region): foreign companies "U.S. dollars as the baseline, adjusted for inflation" with open points (which exchange rate, which price index) | A ruling on how foreign company figures are expressed | Not in section 13 (13.1 has no row; 13.4 has the PCE index for wages only). Section 13 also omits the other price-side rulings of that section (the lock by company, strata by industry division, "enough disclosures"), which are study frame rather than measures; I did not decide which side of the line they fall. |
| 2.8 | `Stage 5 report.md` section 1 | Profit row: "Measures needed for it are essential; a company whose profit cannot be calculated ... is removed from all data sets." | Section 13.2 says companies without profit are on the list of companies left out. The wording "removed from all data sets" versus "on the list ... left out (list only, nothing was cut)" differs; the first is the ruling's, the second is the state. Both are consistent only if a reader knows that nothing was cut. I did not check entries 189 to 191 for the exact wording. |
| 2.9 | `Values from report text.md` section 2 | A fourth table type: `chosen values.tsv` (picks of items for 2,013 companies) | Section 13.2 "State of the values" does not name `Processed data/Values from report text/` for any item; it is named only in section 12, last row (pointing to `Values from report text.md`, not to the folder). Which items the picks cover is not stated in section 13. |
| 2.10 | `Essential items by company.md` section 2 and `Coverage and spreads.md` | Counts per item; "Profit" in `Essential items by company.md` is listed among "total assets, equity, profit, cash from operations, number of shares and capital expenditure" (File index line) | Not a conflict; section 13 does not name that document as the place for counts. See part 3. |

I found no case in the files I read where a measure section 13 marks as dropped is presented as in use elsewhere without a note, except 2.4 (the note exists in section 31, not in section 22).

## 3. Links

**Do File index.md and Folder guide.md point to section 13?**
- `File index.md` line 41: yes, in the row for `Measures catalogue.md`: "the measures chosen so far in one list, kept current: section 13 (written 07:30 on 2026-11-26)".
- `Folder guide.md` line 18: no. It reads "Measures catalogue.md  result 1 of the search (not made yet)". This is wrong on the file's existence (the file exists, 456 lines) and does not mention section 13. The folder guide's intro says it is kept current.
- `Work in progress.md` line 116: yes, names section 13 and says to keep it current at every later ruling on a measure (added after entry 263).
- `AI-NOTES.md`: no mention of section 13 (line 27 only "Wrote the measures catalogue (54)").

**Do the other measure documents point to section 13?** I searched each for "Measures catalogue" and for "section 13":
- `Rulings on measures and what followed.md`: line 3 names the catalogue generally; no pointer to section 13.
- `Stage 5 report.md`: line 29 and line 45 point to the catalogue (section 2.3 and no section); no pointer to section 13.
- `Banks and insurers.md`: lines 137, 150, 210 point to catalogue sections 2.2 and a check id; no pointer to section 13.
- `Coverage and spreads.md`: line 72 area names the catalogue (check F20, F21); no pointer to section 13.
- `Essential items by company.md`: no mention of the catalogue found by Grep.
- `Values from report text.md`: no mention found.
- `Data source catalogue.md`: lines 80 and 121 point to catalogue sections 4.1 and 2.1; no pointer to section 13.
- `Profit text search results.md`: not searched by me.
So the only documents that point to section 13 are `File index.md` and `Work in progress.md`. Not one of the documents that rule on measures says "the list of measures in force is in section 13".

**Does section 13 point back?** Yes to: `Rulings...` (sections), `Stage 5 report.md`, `Banks and insurers.md`, `Coverage and spreads.md`, `Work in progress.md`, `SOURCES.md`, the decision record. No pointer in section 13 to: `Essential items by company.md` (the counts per company over every tag; named only in section 12), `Values from report text.md` (named only in section 12), `Data source catalogue.md`, `File index.md`, `Folder guide.md`, `Profit text search results.md`. Section 13.6 gives definition sources by S-number only for the kind of definition, not per measure.

**Paths named in section 13 (backticked paths in lines 358 to 456) that do not exist:** none. I tested each backticked `.md`, `.py`, `.tsv` file and folder named; all exist. Not tested: S-numbers in `SOURCES.md` (S029, S031, S033, S034, S040, S041, S042, S051, S053, S062, S063, S064, S003, S006, S007 to S010); not tested: the decision record entry numbers 189 to 191, 219 and 246, 251, 252, 258, 261 (I looked up only the ones listed in the scope line above; entry 63's content versus its use for private GDP generation is flagged in part 1).
Paths that exist on disk but are never named in section 13: programs `find_revenue.py`, `find_physical_assets_and_capex.py`, `find_commitment_facts.py`, `choose_commitment_tags.py`, `search_filing_text_for_commitments.py`, `search_filing_text_for_profit.py`, `extract_from_statement_files.py`, `join_statement_files.py`, `read_values_from_report_text.py`, `sort_companies_by_essential_items.py`; tables `Processed data/Values from report text/chosen values.tsv`, `Processed data/Essential items/items by company.tsv`, `Processed data/Essential items/size by company.tsv`, `Processed data/Company profit/profit by company and year.tsv` (named in 2.3, not in 13), `Processed data/Statement files joined/items by company.tsv`. I did not check which of these produce which measure.

## 4. Machine-readable list of measures

- No file in `Processed data/` or in the top folder (I listed both, and searched the tree for `.json` and `.csv` outside `Ad hoc/`, `Log evidence/`, `Source search/`, `Data downloads/`) names measures with a definition and source.
- What exists: `record.json` files in `Processed data/Company profit/`, `Essential items/`, `Commitments/`, `Company list/` (record of inputs and code, per table; I did not open them and cannot say whether they hold column definitions); `Data splits/master/units.csv` and `split entry.json` (company units and sides, not measures); `Processed data/Commitments/commitment tags.tsv` and `tag catalogue.tsv` (tag families for commitments only); `Checks/*last values.json` (check results). `Ad hoc/2026-11-25 Measures catalogue readings/` holds four .tsv tables of raw readings (SEC counts, FRED, IMF), not a list of chosen measures.
- The only list of chosen measures is Markdown prose tables (section 13). `Checks/check_measures_catalogue.py` does not mention section 13 (I searched it for "13" and found nothing relevant), so no script checks section 13 against the files.
- I did not search `Ad hoc/` subfolders for lists of measures; not checked.

## 5. Gaps most likely to cause mistakes, in order of seriousness

1. **Section 13 omits measures that are still in the catalogue with no drop note.** Section 2.2 measures not in 13: gross profit, gross margin, operating margin, net margin, gross profitability, accruals, paid out to owners, earnings per share, debt and its cost, and the two built share-pay rows. `Banks and insurers.md` section 5 (line 210) lists revenue, gross profit and margins, operating income, dividends, EPS, long-term debt as columns "you have not dropped". A reader who takes section 13 as complete gets a shorter list than the rulings give; a reader who takes section 2.2 as in force gets measures that section 13 never confirms. (part 2, items 2.2, 2.3, 2.5)
2. **`Folder guide.md` line 18 says the catalogue is "not made yet" and does not name section 13.** The file a reader opens first for "where things lie" gives a wrong state and no pointer. (part 3)
3. **No measure document except `File index.md` and `Work in progress.md` points to section 13**, and the measure documents (`Rulings...`, `Stage 5 report.md`, `Banks and insurers.md`, `Coverage and spreads.md`) point only to older catalogue sections (2.2, 2.3) or to nothing. A reader landing in `Banks and insurers.md` section 5 meets "nine" company items and an unmarked "free cash flow after pay in shares" without being sent to section 13. (parts 2.1, 2.2, 3)
4. **Section 13 names a program for only two rows (net income, and in part the essential-items families) and, for the 8 economy rows, neither a program nor a statement whether a table exists** (only "no values downloaded" for one). The programs that exist but are unnamed are listed in part 3. Bank and insurer columns have no statement on tables (only the global "table of companies and measures has not been built"). (part 1)
5. **Overtaken text is left in place with no note at the point of reading** in at least three places: `Banks and insurers.md` section 5 ("nine"), `Rulings...` section 22 (ROIC "stays a candidate"), and section 12's "Free cash flow after pay in shares" status ("No ruling strikes"). Only section 12 and the section 31 headline fix these, and a reader who stops at the first hit does not see them. (part 2)
6. **Ruling links are by section only for many rows and entry numbers are missing for others.** Total assets, equity, cash from operations, number of shares, lease liabilities and purchase obligations cite sections or folders, not entries; the bank-and-lender incomplete-items ruling has no entry number at all (section 13 says so). Entry 63 is cited for private GDP generation but, as far as I saw (first line only), that entry begins with private debt; not checked further. (part 1)
7. **Definitions are in other places in several rows**: private debt's three definitions (`Rulings...` section 4), return on assets/equity formulas (section 2.2), the three private-GDP candidates (section 3.1), "number of shares" date and tag (section 2.1 and the 4.2 caution). The pointer "section 3.1/7" exists but not the definition. (part 1)
8. **No machine-readable measure list and no check of section 13.** A script cannot test whether a measure in section 13 has a path that exists or a column in a table; paths were tested here by hand only. (part 4)
