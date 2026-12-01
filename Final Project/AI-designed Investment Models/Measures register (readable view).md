# Measures register: readable view

Written by the program `Checks/check_measures_register.py --write-view` from `Measures register.tsv`; do not edit this view by hand, edit the register and write the view anew (move this file aside first). The register is the one list of measures of the project: what each is, whether it is in use, who decided it, which program reads it and where its values are. Rulings are the student's; definitions marked as the AI's are the AI's reading. Narrative, worked examples and counts stay in `Measures catalogue.md` (section 13 is the list of rulings in force; sections 2 to 4 hold the examples).

## Status: in use (34)

### C01 Net income (profit) (company item)

- **Definition:** The student's words: "Define profit for a period as profits after all deductions for the period are applied." The AI's reading: the bottom line of the income statement; where several, the one attributable to the owners
- **Built from:** tagged facts; statement lines; report text
- **Decided in:** decision record, entries 189 to 191 and 219; `Measures catalogue.md`, section 2.3
- **Source of the definition:** the student's definition; tags S029
- **Program:** `General tools/find_company_profit.py` (nine methods); `General tools/search_filing_text_for_profit.py`; readers of report text as for total assets UPDATE 2026-11-27 (entry 401): values by fiscal year by `General tools/find_item_values.py`; table by `General tools/build_measure_tables.py`.
- **Values on disk:** `Processed data/Company profit/profit by company and year.tsv`, `Processed data/Company profit/companies and profit.tsv` UPDATE 2026-11-27 (decision record, entry 401), which replaces what this cell says above about tables or files that do not exist: profit stands with the other measures in `Processed data/Tables of measures/company measures by fiscal year.tsv`; for the companies read from report text in `Processed data/Tables of measures/company measures from report text.tsv`.
- **Used in the project:** the profit of the goal; a company without it goes on `Processed data/Essential items/companies left out (list only, nothing was cut).tsv`; numerator of return on assets and return on equity

### C02 Total assets (company item)

- **Definition:** the balance-sheet total of all assets at the balance sheet date
- **Built from:** tagged facts; statement lines; report text
- **Decided in:** `Coverage and spreads.md`, section 1 (ruling of 19:38 on 2026-11-25); decision record, entry 233 ("Read them first")
- **Source of the definition:** S029, S051, S053
- **Program:** `General tools/find_essential_items.py`; `General tools/extract_from_statement_files.py`, `General tools/join_statement_files.py`; from report text `General tools/read_values_from_report_text.py` and, since 2026-11-26, `Ad hoc/2026-11-26 Search methods/independent_reader.py` UPDATE 2026-11-27 (entry 401): values by fiscal year by `General tools/find_item_values.py`; table by `General tools/build_measure_tables.py`.
- **Values on disk:** `Processed data/Essential items/items by company.tsv`, `Processed data/Statement files joined/states by company.tsv`, `Processed data/Values from report text/chosen values.tsv` (picks from text, error rates in `Values from report text.md`) UPDATE 2026-11-27 (decision record, entry 401), which replaces what this cell says above about tables or files that do not exist: values by fiscal year in `Processed data/Company item values/item values by company and fiscal year.tsv.gz` and `Processed data/Tables of measures/company measures by fiscal year.tsv`.; since 2026-12-01 (entry 484) a row of the company table whose cell is empty may get the value read from the text of a report at the SEC and tied to the row (since 2026-12-01 at 21:10, entry 490, also from the column of the row's own year where the report read is of a later year: the readings' tables on disk keep every column's number as printed; nothing is fetched for it) (column values_read_from_report_text; `Processed data/Values from report text/readings for the company table.tsv` names the readings)
- **Used in the project:** one of the ten items; denominator of return on assets, of the bank columns and of equity against total assets; a company is left out only if nothing discloses it directly or indirectly

### C03 Equity (company item)

- **Definition:** total equity of the balance sheet; where a total including non-controlling interests and one for the owners are both printed, the readers of report text take the total including them (AI's rule for reading, `Ad hoc/2026-11-26 Search methods/instructions for a reference read.md`; not ruled by the student)
- **Built from:** tagged facts; statement lines; report text
- **Decided in:** `Coverage and spreads.md`, section 1; decision record, entry 233
- **Source of the definition:** S029, S051, S053
- **Program:** `General tools/find_essential_items.py`; `General tools/extract_from_statement_files.py`, `General tools/join_statement_files.py`; from report text `General tools/read_values_from_report_text.py` and, since 2026-11-26, `Ad hoc/2026-11-26 Search methods/independent_reader.py` UPDATE 2026-11-27 (entry 401): values by fiscal year by `General tools/find_item_values.py`; table by `General tools/build_measure_tables.py`.
- **Values on disk:** `Processed data/Essential items/items by company.tsv`, `Processed data/Statement files joined/states by company.tsv`, `Processed data/Values from report text/chosen values.tsv` (picks from text, error rates in `Values from report text.md`) UPDATE 2026-11-27 (decision record, entry 401), which replaces what this cell says above about tables or files that do not exist: values by fiscal year in `Processed data/Company item values/item values by company and fiscal year.tsv.gz` and `Processed data/Tables of measures/company measures by fiscal year.tsv`.; since 2026-12-01 (entry 484) a row of the company table whose cell is empty may get the value read from the text of a report at the SEC and tied to the row (since 2026-12-01 at 21:10, entry 490, also from the column of the row's own year where the report read is of a later year: the readings' tables on disk keep every column's number as printed; nothing is fetched for it) (column values_read_from_report_text; `Processed data/Values from report text/readings for the company table.tsv` names the readings)
- **Used in the project:** one of the ten items; denominator of return on equity; numerator of equity against total assets

### C04 Cash from operations (company item)

- **Definition:** net cash provided by or used in operating activities; where a statement shows a line for continuing operations and a total including discontinued operations, the total including discontinued operations
- **Built from:** tagged facts; statement lines; report text
- **Decided in:** `Coverage and spreads.md`, section 1; decision record, entries 233 and 302
- **Source of the definition:** S029, S051, S053
- **Program:** `General tools/find_essential_items.py`; `General tools/extract_from_statement_files.py`, `General tools/join_statement_files.py`; from report text `General tools/read_values_from_report_text.py` and, since 2026-11-26, `Ad hoc/2026-11-26 Search methods/independent_reader.py` UPDATE 2026-11-27 (entry 401): values by fiscal year by `General tools/find_item_values.py`; table by `General tools/build_measure_tables.py`.
- **Values on disk:** `Processed data/Essential items/items by company.tsv`, `Processed data/Statement files joined/states by company.tsv`, `Processed data/Values from report text/chosen values.tsv` (picks from text, error rates in `Values from report text.md`) UPDATE 2026-11-27 (decision record, entry 401), which replaces what this cell says above about tables or files that do not exist: values by fiscal year in `Processed data/Company item values/item values by company and fiscal year.tsv.gz` and `Processed data/Tables of measures/company measures by fiscal year.tsv`.
- **Used in the project:** one of the ten items; first term of free cash flow. The ruling of entry 302 is applied in the independent reader and in the instructions for agents; the tagged-fact tables and the pattern reader were made before it and do not apply it

### C05 Share pay (company item)

- **Definition:** the share-based pay expense of the period
- **Built from:** tag `ShareBasedCompensation`
- **Decided in:** `Rulings on measures and what followed.md`, sections 3 and 14; `Coverage and spreads.md`, section 1
- **Source of the definition:** S029
- **Program:** `General tools/find_item_values.py` (values by fiscal year); `General tools/build_measure_tables.py` (table); counts by `Ad hoc/2026-11-25 Coverage and spreads/extract_annual_items.py`
- **Values on disk:** `Processed data/Company item values/item values by company and fiscal year.tsv.gz` (item C05) and `Processed data/Tables of measures/company measures by fiscal year.tsv`, since 2026-11-27 (decision record, entry 401)
- **Used in the project:** one of the ten items; the student's fourth guess (`Measures catalogue.md`, section 7)

### C06 Buybacks (company item)

- **Definition:** all cash paid to buy back the company's own shares, as one measure of total cost
- **Built from:** tag `PaymentsForRepurchaseOfCommonStock`
- **Decided in:** `Rulings on measures and what followed.md`, sections 3 and 14; `Coverage and spreads.md`, section 1
- **Source of the definition:** S029
- **Program:** `General tools/find_item_values.py` (values by fiscal year); `General tools/build_measure_tables.py` (table); counts by `Ad hoc/2026-11-25 Coverage and spreads/extract_annual_items.py`
- **Values on disk:** `Processed data/Company item values/item values by company and fiscal year.tsv.gz` (item C06) and `Processed data/Tables of measures/company measures by fiscal year.tsv`, since 2026-11-27 (decision record, entry 401)
- **Used in the project:** one of the ten items

### C07 Capital expenditure (company item)

- **Definition:** cash paid for long-lived physical assets. A missing value is set to zero only where the company has legitimately no such assets; a doubtful zero puts the company on the list of companies left out
- **Built from:** tagged facts; statement lines; report text
- **Decided in:** decision record, entries 234 and 239; `Coverage and spreads.md`, section 1
- **Source of the definition:** S029, S053
- **Program:** `General tools/find_physical_assets_and_capex.py`; readers of report text as for total assets UPDATE 2026-11-27 (entry 401): values by fiscal year by `General tools/find_item_values.py`; table by `General tools/build_measure_tables.py`.
- **Values on disk:** `Processed data/Essential items/physical assets and capital expenditure by company.tsv`; the zero rule is not yet applied UPDATE 2026-11-27 (decision record, entry 401), which replaces what this cell says above about tables or files that do not exist: values by fiscal year in `Processed data/Company item values/item values by company and fiscal year.tsv.gz` and `Processed data/Tables of measures/company measures by fiscal year.tsv`; the zero rule is still not applied (a missing value stays empty).
- **Used in the project:** one of the ten items; second term of free cash flow

### C08 Purchase obligations off the balance sheet (company item)

- **Definition:** commitments disclosed outside the balance sheet; how they enter a measure is open (the student's to decide) UPDATE 2026-12-01 (decision record, entries 470 and 474): every family of commitments counts (the student's words: “All off-balance-sheet items should be counted.”); a total that the report states in another currency than its row's is converted into the row's currency, and one that cannot be converted is set aside and named in the column values_not_convertible of the company table; how commitments enter a measure is still open
- **Built from:** commitment tags sorted into families; passages of report text
- **Decided in:** `Banks and insurers.md`, section 6; `Coverage and spreads.md`, section 1; `Work in progress.md`, section 3
- **Source of the definition:** S029
- **Program:** `General tools/find_commitment_facts.py`, `General tools/choose_commitment_tags.py`, `General tools/search_filing_text_for_commitments.py` UPDATE 2026-11-27 (entry 401): values by fiscal year by `General tools/find_item_values.py`; table by `General tools/build_measure_tables.py`.
- **Values on disk:** `Processed data/Commitments/commitment tags.tsv`; no values table UPDATE 2026-11-27 (decision record, entry 401), which replaces what this cell says above about tables or files that do not exist: the values of the total tags of each family are in `Processed data/Company item values/item values by company and fiscal year.tsv.gz` (items named C08 total); no measure is built from them. UPDATE 2026-12-01: the purchase obligations also in U.S. dollars (column C08_purchase_obligations_total_usd); the totals of the other families stay in the table of item values, each in its row's currency
- **Used in the project:** one of the ten items

### C09 Lease liabilities (company item)

- **Definition:** lease liabilities of the balance sheet (from 2019) and lease commitments before
- **Built from:** tag `OperatingLeaseLiability` and notes before 2019
- **Decided in:** `Coverage and spreads.md`, section 1; `Measures catalogue.md`, sections 2.1 and 6
- **Source of the definition:** S029
- **Program:** `General tools/find_item_values.py` (values by fiscal year); `General tools/build_measure_tables.py` (table); counts by `Ad hoc/2026-11-25 Coverage and spreads/extract_annual_items.py`
- **Values on disk:** four items that are not combined (operating lease liability, lease liabilities under international standards, finance lease liability, future minimum operating lease payments of the notes) in `Processed data/Company item values/item values by company and fiscal year.tsv.gz` and as columns of `Processed data/Tables of measures/company measures by fiscal year.tsv`, since 2026-11-27 (decision record, entry 401)
- **Used in the project:** one of the ten items

### C10 Number of shares (company item)

- **Definition:** shares outstanding. Which count and date is not ruled: the balance-sheet count or the cover-page count dated near the filing (`Measures catalogue.md`, section 4.2, caution)
- **Built from:** tagged facts (family "shares"); cover page of a report
- **Decided in:** `Coverage and spreads.md`, section 1
- **Source of the definition:** S029
- **Program:** `General tools/find_essential_items.py`; `General tools/read_values_from_report_text.py` (cover page; 2 of 13 sampled picks wrong, `Values from report text.md`) UPDATE 2026-11-27 (entry 401): values by fiscal year by `General tools/find_item_values.py`; table by `General tools/build_measure_tables.py`.
- **Values on disk:** `Processed data/Essential items/items by company.tsv`, `Processed data/Values from report text/chosen values.tsv` UPDATE 2026-11-27 (decision record, entry 401), which replaces what this cell says above about tables or files that do not exist: five candidates by fiscal year (balance-sheet count, cover-page count with its date, weighted average basic and diluted, shares issued) are in `Processed data/Company item values/item values by company and fiscal year.tsv.gz` and `Processed data/Tables of measures/company measures by fiscal year.tsv`; which one counts is not ruled.
- **Used in the project:** one of the ten items; with a price it gives market value

### C13 Free cash flow (built from company items)

- **Definition:** cash from operations less capital expenditure
- **Built from:** C04 − C07
- **Decided in:** `Banks and insurers.md`, section 6 (stays in, also for banks and insurers)
- **Source of the definition:** S031 (SEC staff: the typical calculation; "does not have a uniform definition")
- **Program:** `General tools/build_measure_tables.py` (command companies); raw items by `General tools/find_item_values.py`
- **Values on disk:** `Processed data/Tables of measures/company measures by fiscal year.tsv`, since 2026-11-27 (decision record, entry 401); for the companies read from report text `Processed data/Tables of measures/company measures from report text.tsv`, there only in a column that names its assumption on the sign of capital expenditure
- **Used in the project:** column for all companies; possible denominator of Price per profit (P04)

### C14 Return on assets (built from company items)

- **Definition:** net income / total assets, assets at the value of the year's end
- **Built from:** C01 / C02
- **Decided in:** `Banks and insurers.md`, section 10
- **Source of the definition:** common formula from the AI's memory, no source read (`Measures catalogue.md`, section 2.2)
- **Program:** `General tools/build_measure_tables.py` (command companies); raw items by `General tools/find_item_values.py`
- **Values on disk:** `Processed data/Tables of measures/company measures by fiscal year.tsv`, since 2026-11-27 (decision record, entry 401); for the companies read from report text `Processed data/Tables of measures/company measures from report text.tsv`
- **Used in the project:** column for all companies

### C15 Return on equity (built from company items)

- **Definition:** net income / equity, equity at the value of the year's end
- **Built from:** C01 / C03
- **Decided in:** `Banks and insurers.md`, section 10
- **Source of the definition:** common formula from the AI's memory, no source read
- **Program:** `General tools/build_measure_tables.py` (command companies); raw items by `General tools/find_item_values.py`
- **Values on disk:** `Processed data/Tables of measures/company measures by fiscal year.tsv`, since 2026-11-27 (decision record, entry 401); for the companies read from report text `Processed data/Tables of measures/company measures from report text.tsv`
- **Used in the project:** column for all companies

### C16 Equity against total assets (built from company items)

- **Definition:** equity / total assets at the year's end
- **Built from:** C03 / C02
- **Decided in:** `Banks and insurers.md`, section 10
- **Source of the definition:** the AI's formula
- **Program:** `General tools/build_measure_tables.py` (command companies); raw items by `General tools/find_item_values.py`
- **Values on disk:** `Processed data/Tables of measures/company measures by fiscal year.tsv`, since 2026-11-27 (decision record, entry 401); for the companies read from report text `Processed data/Tables of measures/company measures from report text.tsv`
- **Used in the project:** column for all companies

### C17 Current liabilities (company item)

- **Definition:** the balance-sheet total of current liabilities (due within a year or the operating cycle) Since 2026-12-01 (entry 479, option A): where the report tags total and non-current liabilities and no current ones, stage 6 calculates it as total liabilities less non-current liabilities, marked as calculated (the AI's rule). A balance sheet without a current section (a bank's) gets an approximated split of its own, never in C17 (option F, the AI's construction; register rows B04 and B05 since 2026-12-01 at 21:07, entry 490); the column current_section_tagged_in_the_report says whether the row's report tags a current section (option B)
- **Built from:** tagged facts (`LiabilitiesCurrent`; ifrs-full `CurrentLiabilities`); H03, C18 (option A)
- **Decided in:** decision record, entry 474 (the student's words: “If possible, include short term and long-term liabilities in the list of measures for businesses and companies.”); entry 479 (the student's order: “Attempt all options to fill in liability information using a synthesis of options A to G”)
- **Source of the definition:** S029
- **Program:** `General tools/find_item_values.py` (values by fiscal year); `General tools/build_measure_tables.py` (table, and in U.S. dollars)
- **Values on disk:** `Processed data/Company item values/item values by company and fiscal year.tsv.gz` (item C17) and `Processed data/Tables of measures/company measures by fiscal year.tsv` (columns C17_current_liabilities and C17_current_liabilities_usd); for the companies read from report text, since 2026-12-01 (entry 477), `Processed data/Tables of measures/company measures from report text.tsv` (column C17_current_liabilities_as_read: the row "total current liabilities" of the report's balance sheet read again by `General tools/read_values_from_report_text.py`); since 2026-12-01 (entry 479) also the column current_section_tagged_in_the_report (from `Processed data/Company item values/current section of each report.tsv`, option B); the approximated split of option F stood here as the columns C17_current_liabilities_approximated_from_maturities and its dollar column (item C17_approximation) until 2026-12-01 at 21:07, and is register rows B04 and B05 since (entry 490); since 2026-12-01 (entry 484) a row of the company table whose cell is empty may get the value read from the text of a report at the SEC and tied to the row (since 2026-12-01 at 21:10, entry 490, also from the column of the row's own year where the report read is of a later year: the readings' tables on disk keep every column's number as printed; nothing is fetched for it) (column values_read_from_report_text; `Processed data/Values from report text/readings for the company table.tsv` names the readings)
- **Used in the project:** a measure since 2026-12-01; a missing value is an empty cell, and its id stands in the column missing of the company table (the student's permission of entry 474 to flag missing values)

### C18 Non-current liabilities (company item)

- **Definition:** the balance-sheet total of liabilities not due within a year. Where the report tags none, stage 6 calculates it as total liabilities less current liabilities, marked as calculated (the AI's rule; the student can turn it off) Since 2026-12-01 (entry 479): a balance sheet without a current section gets the approximated non-current part in a column of its own (option F, total liabilities less the approximated current part), never in C18; register row B05 since 2026-12-01 at 21:07 (entry 490)
- **Built from:** tagged facts (`LiabilitiesNoncurrent`; ifrs-full `NoncurrentLiabilities`); H03, C17
- **Decided in:** decision record, entry 474; entry 479
- **Source of the definition:** S029
- **Program:** `General tools/find_item_values.py` (values by fiscal year); `General tools/build_measure_tables.py` (table, and in U.S. dollars)
- **Values on disk:** `Processed data/Company item values/item values by company and fiscal year.tsv.gz` (item C18) and `Processed data/Tables of measures/company measures by fiscal year.tsv` (columns C18_noncurrent_liabilities and C18_noncurrent_liabilities_usd); for the companies read from report text, since 2026-12-01 (entry 477), `Processed data/Tables of measures/company measures from report text.tsv` (columns C18_noncurrent_liabilities_as_read, the row "total non-current" or "total long-term liabilities" read again, and C18_noncurrent_liabilities_calculated_as_total_less_current); the approximated non-current part of option F stood here as the column C18_noncurrent_liabilities_approximated_as_total_less_that and its dollar column (item C18_approximation) from 2026-12-01 (entry 479) until 21:07, and is register row B05 since (entry 490); since 2026-12-01 (entry 484) a row of the company table whose cell is empty may get the value read from the text of a report at the SEC and tied to the row (since 2026-12-01 at 21:10, entry 490, also from the column of the row's own year where the report read is of a later year: the readings' tables on disk keep every column's number as printed; nothing is fetched for it) (column values_read_from_report_text; `Processed data/Values from report text/readings for the company table.tsv` names the readings)
- **Used in the project:** a measure since 2026-12-01; a missing value is flagged as for C17

### C19 Current liabilities from the lines of the balance sheet (company item)

- **Definition:** for a row whose report tags current assets but no total of current liabilities (column current_section_tagged_in_the_report): from the lines of the report's balance sheet as the SEC's financial statement data sets present them, (1) the balance sheet's own line of total current liabilities, under any tag; else (2) total liabilities, where every line of the liabilities is marked current by its tag or label; else (3) the lines marked current, summed: a lower bound. Column C19_how names the kind. The kinds, the marks and the subtotals left out are the AI's rules (entry 493). Never in C17; a row may hold both
- **Built from:** the SEC's financial statement data sets of the quarters in which the reports were filed (members sub.txt, pre.txt and num.txt: the lines of each balance sheet, with their tags, labels and values, the filer's own tags included)
- **Decided in:** decision record, entry 482 (proposal 2: a new measure is built only after the student is consulted); entry 490 (the student's question on where it applies); entry 493 (the student's order: “If the proposal 2 costs exceed that of scripts and code execution, skip it. Otherwise, build it”)
- **Source of the definition:** S003
- **Program:** `General tools/current_liabilities_from_balance_sheet_lines.py` (targets, statement files, kinds); `General tools/build_measure_tables.py` (table, and in U.S. dollars)
- **Values on disk:** `Processed data/Current liabilities from balance-sheet lines/current liabilities from the lines of the balance sheet.tsv` (one row per target row, with the lines used and left out) and `Processed data/Tables of measures/company measures by fiscal year.tsv` (columns C19_current_liabilities_from_the_lines_of_the_balance_sheet, C19_current_liabilities_from_the_lines_of_the_balance_sheet_usd and C19_how)
- **Used in the project:** a separate column beside C17 for the rows whose report tags current assets but no total of current liabilities; a value of kind 3 is a lower bound, not a total

### B01 Efficiency ratio (banks and lenders)

- **Definition:** non-interest expense / (net interest income + non-interest income), without the amortization of intangibles
- **Built from:** tag families "bank_nonint_exp", "bank_interest", "bank_nonint_inc"
- **Decided in:** `Banks and insurers.md`, sections 8 and 10
- **Source of the definition:** S062 (FDIC), `Banks and insurers.md`, section 9
- **Program:** `General tools/build_measure_tables.py` (command companies); raw items by `General tools/find_item_values.py`
- **Values on disk:** the ratio in `Processed data/Tables of measures/company measures by fiscal year.tsv`, since 2026-11-27 (decision record, entry 401); its raw items in `Processed data/Company item values/item values by company and fiscal year.tsv.gz`
- **Used in the project:** separate column for banks and lenders

### B02 Net interest income against total assets (banks and lenders)

- **Definition:** net interest income / total assets (not the net interest margin)
- **Built from:** family "bank_interest"; C02
- **Decided in:** `Banks and insurers.md`, sections 8 and 10
- **Source of the definition:** S062
- **Program:** `General tools/build_measure_tables.py` (command companies); raw items by `General tools/find_item_values.py`
- **Values on disk:** the ratio in `Processed data/Tables of measures/company measures by fiscal year.tsv`, since 2026-11-27 (decision record, entry 401); its raw items in `Processed data/Company item values/item values by company and fiscal year.tsv.gz`
- **Used in the project:** separate column for banks and lenders

### B03 Deposits against total assets (banks and lenders)

- **Definition:** deposits / total assets
- **Built from:** family "bank_deposits"; C02
- **Decided in:** `Banks and insurers.md`, sections 8 and 10
- **Source of the definition:** S062
- **Program:** `General tools/build_measure_tables.py` (command companies); raw items by `General tools/find_item_values.py`
- **Values on disk:** the ratio in `Processed data/Tables of measures/company measures by fiscal year.tsv`, since 2026-11-27 (decision record, entry 401); its raw items in `Processed data/Company item values/item values by company and fiscal year.tsv.gz`
- **Used in the project:** separate column for banks and lenders

### B04 Liabilities due on demand or within a year, approximated (banks and lenders)

- **Definition:** for a balance sheet that shows no current section (a bank's): deposits less time deposits (payable on demand), plus time deposits due within a year, plus the larger of short-term borrowings and the sum of their tagged kinds, plus long-term debt due within a year (option F; the AI's construction: the firm states no such split). Liabilities due on demand or within twelve months count as due within a year, the test of a current liability in IAS 1.69 as the AI recalls it, not checked against the text. Never in C17
- **Built from:** tagged facts of the bank's notes: `Deposits` (family "bank_deposits"), `TimeDeposits`, `TimeDepositMaturitiesYearOne` or `TimeDepositMaturitiesNextRollingTwelveMonths`, `ShortTermBorrowings` and its tagged kinds (securities sold under agreements to repurchase, federal funds purchased, other short-term borrowings), `LongTermDebtMaturitiesRepaymentsOfPrincipalInNextTwelveMonths`; H03
- **Decided in:** decision record, entry 479 (option F, the AI's construction, under the student's order “Attempt all options to fill in liability information using a synthesis of options A to G”); entry 482 (the split of banks kept apart from values of other meaning); entry 490 (the student's permission: “I permit renaming the measures.”)
- **Source of the definition:** S029
- **Program:** `General tools/find_item_values.py` (values by fiscal year, item B04); `General tools/build_measure_tables.py` (table, and in U.S. dollars)
- **Values on disk:** `Processed data/Company item values/item values by company and fiscal year.tsv.gz` (item B04; item C17_approximation until 2026-12-01 at 21:07) and `Processed data/Tables of measures/company measures by fiscal year.tsv` (columns B04_liabilities_due_on_demand_or_within_a_year_approximated and B04_liabilities_due_on_demand_or_within_a_year_approximated_usd; until 21:07 C17_current_liabilities_approximated_from_maturities and its dollar column)
- **Used in the project:** a separate column for banks and lenders, apart from C17 and C18, whose meaning it does not share (the student's answer of entry 482); a row with current or non-current liabilities gets none

### B05 Liabilities due after a year, approximated (banks and lenders)

- **Definition:** total liabilities less B04, for the rows that have B04 (option F; the AI's construction: the firm states no such split). Never in C18
- **Built from:** H03; B04
- **Decided in:** decision record, entry 479 (option F, the AI's construction, under the student's order “Attempt all options to fill in liability information using a synthesis of options A to G”); entry 482 (the split of banks kept apart from values of other meaning); entry 490 (the student's permission: “I permit renaming the measures.”)
- **Source of the definition:** S029
- **Program:** `General tools/find_item_values.py` (values by fiscal year, item B05); `General tools/build_measure_tables.py` (table, and in U.S. dollars)
- **Values on disk:** `Processed data/Company item values/item values by company and fiscal year.tsv.gz` (item B05; item C18_approximation until 2026-12-01 at 21:07) and `Processed data/Tables of measures/company measures by fiscal year.tsv` (columns B05_liabilities_due_after_a_year_approximated_as_total_less_b04 and B05_liabilities_due_after_a_year_approximated_as_total_less_b04_usd; until 21:07 C18_noncurrent_liabilities_approximated_as_total_less_that and its dollar column)
- **Used in the project:** a separate column for banks and lenders, apart from C17 and C18, whose meaning it does not share (the student's answer of entry 482); a row with current or non-current liabilities gets none

### I01 Claims against premiums (insurers)

- **Definition:** claims and benefits to policyholders / premiums earned; means different things for life and for property insurers (whether insurers are cut in two is open)
- **Built from:** families "ins_claims", "ins_premiums"
- **Decided in:** `Banks and insurers.md`, sections 8 and 10
- **Source of the definition:** S063 (NAIC), `Banks and insurers.md`, section 9
- **Program:** `General tools/build_measure_tables.py` (command companies); raw items by `General tools/find_item_values.py`
- **Values on disk:** the ratio in `Processed data/Tables of measures/company measures by fiscal year.tsv`, since 2026-11-27 (decision record, entry 401); its raw items in `Processed data/Company item values/item values by company and fiscal year.tsv.gz`
- **Used in the project:** separate column for insurers

### E01 Government debt (economy)

- **Definition:** whole-government gross debt as a share of GDP, from the BIS and from the IMF as two columns that are never combined
- **Built from:** BIS total credit to general government; IMF `GGXWDG_NGDP`
- **Decided in:** `Rulings on measures and what followed.md`, sections 13 and 30 (entry 62)
- **Source of the definition:** S034, S041 (BIS); S040 (IMF)
- **Program:** reader of the downloaded file: `General tools/economy_files.py` (since 2026-11-27); no program builds a table yet UPDATE 2026-11-27 (entry 401): fetched by `General tools/fetch_economy_series.py`; table by `General tools/build_measure_tables.py` (command economies).
- **Values on disk:** BIS: `Data downloads/BIS/total credit_ general government nominal_ all countries.csv`; IMF: read in the browser, no file; no table under `Processed data/` UPDATE 2026-11-27 (decision record, entry 401), which replaces what this cell says above about tables or files that do not exist: the values for the covered economies are in `Processed data/Tables of measures/economy measures.tsv`, each row with its source and series. The IMF's column has no file on disk. UPDATE 2026-11-30 (decision record, entry 412), which replaces the last sentence: the IMF's column is on disk and in the table. File: `Data downloads/IMF/WEO general government gross debt as a share of GDP_ all areas_ by the year (2026-11-30).xml` (World Economic Outlook of October 2026, from the IMF's interface for programs, source S079). In the table: the rows with the source IMF and the series GGXWDG_NGDP, by the year, for every covered economy (40 when this was written; 64 since the coverage was widened on 2026-11-30, decision record, entry 413); years after an economy's latest actual year in the file are projections and are left out.
- **Used in the project:** economic condition of a company's jurisdiction

### E02 Private debt (economy)

- **Definition:** three definitions kept side by side, each as its source defines it (`Rulings on measures and what followed.md`, section 4)
- **Built from:** BIS credit to the private non-financial sector; IMF `PVD_LS`; World Bank `FS.AST.PRVT.GD.ZS`
- **Decided in:** decision record, entry 63; `Rulings on measures and what followed.md`, section 4
- **Source of the definition:** S034, S041; S040; S033
- **Program:** reader of the downloaded file: `General tools/economy_files.py` (since 2026-11-27); no program builds a table yet UPDATE 2026-11-27 (entry 401): fetched by `General tools/fetch_economy_series.py`; table by `General tools/build_measure_tables.py` (command economies).
- **Values on disk:** `Data downloads/BIS/total credit_ private non-financial_ all countries.csv`, `Data downloads/World Bank/data FS.AST.PRVT.GD.ZS 1990-2025.json`; no table under `Processed data/` UPDATE 2026-11-27 (decision record, entry 401), which replaces what this cell says above about tables or files that do not exist: the values for the covered economies are in `Processed data/Tables of measures/economy measures.tsv`, each row with its source and series. The IMF's column has no file on disk. UPDATE 2026-11-30 (decision record, entry 412), which replaces the last sentence: the IMF's column is on disk and in the table. File: `Data downloads/IMF/Global Debt Database_ all series_ all areas_ by the year (2026-11-30).xml` (source S079). In the table: the rows with the source IMF and the series F3T4_PS_POGDP_PT (debt securities and loans of the private sector, percent of GDP: the series that this register calls PVD_LS, which is its code in the IMF's DataMapper), by the year to 2024, for every covered economy but the euro area as a whole (39 of 40 when this was written; 63 of 64 since the coverage was widened on 2026-11-30, decision record, entry 413).
- **Used in the project:** economic condition of a company's jurisdiction

### E03 Real disposable personal income (United States) (economy)

- **Definition:** real disposable personal income, total and per person, as the series pages define it
- **Built from:** FRED `DSPIC96`, `A229RX0`
- **Decided in:** `Measures catalogue.md`, sections 3.1 and 7
- **Source of the definition:** S007, S008
- **Program:** reader of the downloaded file: `General tools/economy_files.py` (since 2026-11-27); no program builds a table yet UPDATE 2026-11-27 (entry 401): fetched by `General tools/fetch_economy_series.py`; table by `General tools/build_measure_tables.py` (command economies).
- **Values on disk:** `Data downloads/BEA/NipaDataM.txt` holds, by the month, the BEA's series A067RX (disposable personal income, chained dollars) and A229RX (the same per person, chained 2017 dollars), found on 2026-11-27 under the order of decision record entry 368; that these are the series behind FRED's `DSPIC96` and `A229RX0` is the AI's reading of codes and labels, not compared value by value; the FRED pages were read in the browser; no table under `Processed data/` UPDATE 2026-11-27 (decision record, entry 401), which replaces what this cell says above about tables or files that do not exist: the values for the covered economies are in `Processed data/Tables of measures/economy measures.tsv`, each row with its source and series.
- **Used in the project:** economic condition; named in the project description

### E04 Household income outside the United States (economy)

- **Definition:** series for Europe and OECD members, as wide as possible
- **Built from:** Eurostat, OECD
- **Decided in:** `Rulings on measures and what followed.md`, sections 6 and 16
- **Source of the definition:** see those sections
- **Program:** `General tools/economy_files.py` (functions psa_yearly_table and psa_series) for the Philippine yearly accounts; none yet for the other areas UPDATE 2026-11-27 (entry 401): fetched by `General tools/fetch_economy_series.py`; table by `General tools/build_measure_tables.py` (command economies).
- **Values on disk:** no values downloaded (data set descriptions only in `Data downloads/DBnomics/`); read on 2026-11-27 (S075): the OECD's household dashboard has the series by the quarter for 25 areas; added 2026-11-27 (entry 378): on disk for the Philippines only, the yearly income and outlay account of households of the Philippine Statistics Authority, 2000 to 2025, at current prices, in `Data downloads/PSA/` (S076; downloaded by the student); the lists of areas of the data sets are on disk as files (S077): the OECD's household dashboard has the series by the quarter for 23 of the areas that the project's codes cover, and Eurostat's quarterly accounts by sector have it for 20 UPDATE 2026-11-27 (decision record, entry 401), which replaces what this cell says above about tables or files that do not exist: the values for the covered economies are in `Processed data/Tables of measures/economy measures.tsv`, each row with its source and series.
- **Used in the project:** economic condition outside the United States

### E05 Private GDP generation (economy)

- **Definition:** three U.S. candidates kept for now: real final sales to private domestic purchasers; real gross value added of business; GDP less government consumption and investment
- **Built from:** FRED `LB0000031Q020SBEA`; `A195RX1Q020SBEA`; `GDP`, `GDPC1` with `GCE`, `GCEC1`
- **Decided in:** decision record, entry 63
- **Source of the definition:** series pages, S032
- **Program:** none yet UPDATE 2026-11-27 (entry 401): fetched by `General tools/fetch_economy_series.py`; table by `General tools/build_measure_tables.py` (command economies).
- **Values on disk:** United States: read in the browser; no file. Other economies, read on 2026-11-27 (S075), nothing downloaded: GDP by the quarter in the OECD's quarterly national accounts (57 areas) and in the IMF's International Financial Statistics as DBnomics holds them (71 areas); no table under `Processed data/` UPDATE 2026-11-27 (decision record, entry 401), which replaces what this cell says above about tables or files that do not exist: the values for the covered economies are in `Processed data/Tables of measures/economy measures.tsv`, each row with its source and series. The U.S. candidates are in `Data downloads/BEA/NipaDataQ.txt` (fetched 2026-11-27); outside the United States the table holds whole GDP, marked as not private.
- **Used in the project:** economic condition

### E06 Real consumer spending by category (economy)

- **Definition:** monthly real consumer spending by type of product and by function
- **Built from:** BEA monthly tables
- **Decided in:** `Rulings on measures and what followed.md`, sections 7 and 18
- **Source of the definition:** see those sections
- **Program:** reader of the downloaded file: `General tools/economy_files.py` (since 2026-11-27); no program builds a table yet UPDATE 2026-11-27 (entry 401): fetched by `General tools/fetch_economy_series.py`; table by `General tools/build_measure_tables.py` (command economies).
- **Values on disk:** `Data downloads/BEA/NipaDataM.txt`; no table under `Processed data/` UPDATE 2026-11-27 (decision record, entry 401), which replaces what this cell says above about tables or files that do not exist: the values for the covered economies are in `Processed data/Tables of measures/economy measures.tsv`, each row with its source and series.
- **Used in the project:** economic condition

### E07 Real wages (economy)

- **Definition:** median and mean weekly earnings, made real with the PCE price index applied to the nominal series
- **Built from:** `LEU0252881500Q`, `LEU0262881500Q`; `PCEPI`
- **Decided in:** `Rulings on measures and what followed.md`, section 17
- **Source of the definition:** S042 and the series pages
- **Program:** reader of the BEA's monthly file for the price index: `General tools/economy_files.py` (since 2026-11-27); no program builds a table yet UPDATE 2026-11-27 (entry 401): fetched by `General tools/fetch_economy_series.py`; table by `General tools/build_measure_tables.py` (command economies).
- **Values on disk:** the PCE price index is in `Data downloads/BEA/NipaDataM.txt` (the BEA's series DPCERG, by the month); the two earnings series were read in the browser and are not on disk; no table under `Processed data/` UPDATE 2026-11-27 (decision record, entry 401), which replaces what this cell says above about tables or files that do not exist: the values for the covered economies are in `Processed data/Tables of measures/economy measures.tsv`, each row with its source and series. The two earnings series are on disk through DBnomics in `Data downloads/DBnomics/` (fetched 2026-11-27).
- **Used in the project:** economic condition

### E08 Link from a company to a jurisdiction (economy)

- **Definition:** a company gets the indicators of its country of listing or reporting
- **Built from:** company list
- **Decided in:** `Rulings on measures and what followed.md`, sections 24 and 26
- **Source of the definition:** the student's ruling
- **Program:** `General tools/build_company_list.py`; for analysis only, a home economy from reporting currency and address by the AI's rule, not ruled by the student: `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/scope_of_collection.py`
- **Values on disk:** `Processed data/Company list/companies.tsv`
- **Used in the project:** joins the economy measures to a company

### P01 Price change (price side)

- **Definition:** price at the end of the holding period / price at the start − 1
- **Built from:** month-end prices
- **Decided in:** `Stage 5 report.md`, sections 9 and 10
- **Source of the definition:** the AI's formula (`Measures catalogue.md`, section 4.2)
- **Program:** `General tools/price_collection.py` (fetch inside the providers' limits); `General tools/build_measure_tables.py` (command prices)
- **Values on disk:** `Processed data/Tables of measures/month-end prices and price changes.tsv.gz`: holding periods of 1 to 60 months for the companies whose prices are fetched (121 covered companies had a row at 18:21 on 2026-11-27; the fetch goes on inside the providers' limits, and the count of the last build stands in `Processed data/Tables of measures/record of the price tables.json`; entry 401 wrote 126, which counted companies with a price file, also where the file held no prices of the company), only from Tiingo files that pass a test of their split factors; since 2026-11-27 (decision record, entry 401)
- **Used in the project:** one of the two outcomes, each scored on its own

### P02 Price change with dividends (price side)

- **Definition:** the same on prices adjusted for dividends and splits: what an owner received
- **Built from:** adjusted month-end prices
- **Decided in:** `Stage 5 report.md`, section 10
- **Source of the definition:** S022 (how Tiingo adjusts); formula the AI's
- **Program:** `General tools/price_collection.py` (fetch inside the providers' limits); `General tools/build_measure_tables.py` (command prices)
- **Values on disk:** `Processed data/Tables of measures/month-end prices and price changes.tsv.gz`: as P01, from the files of both providers; since 2026-11-27 (decision record, entry 401)
- **Used in the project:** the second of the two outcomes

### H03 Total liabilities (company item)

- **Definition:** the balance-sheet total of liabilities. Where the report tags no total, stage 6 calculates it from current plus non-current liabilities, or from total assets less total equity (less a non-controlling interest that the report tags, where the equity read is the owners' alone); such a value is marked as calculated (the AI's rule; the student can turn it off). The id H03 is kept from the time when it was a helper item of the readers Since 2026-12-01 (entry 479, option D): where a tagged total is smaller than the current liabilities of the same row and no non-current liabilities are tagged, total assets less equity take its place if they reach current liabilities, marked as calculated, and the note in the item values names the tagged value; otherwise the tagged total stays and its note says that it is doubtful
- **Built from:** tagged facts (`Liabilities` in us-gaap and ifrs-full); C17, C18; C02, C03
- **Decided in:** decision record, entries 470 and 474 (the student's ruling of 2026-12-01: “Total liabilities should be included as a measure since it affects companies' profitability ratings.”); entry 479 (option D)
- **Source of the definition:** S029
- **Program:** `General tools/find_item_values.py` (values by fiscal year, with the calculation); `General tools/build_measure_tables.py` (table, and in U.S. dollars); before 2026-12-01 also `General tools/find_essential_items.py`, `General tools/extract_from_statement_files.py`
- **Values on disk:** `Processed data/Company item values/item values by company and fiscal year.tsv.gz` (item H03) and `Processed data/Tables of measures/company measures by fiscal year.tsv` (columns H03_total_liabilities and H03_total_liabilities_usd); for the companies read from report text `Processed data/Tables of measures/company measures from report text.tsv` (column H03_total_liabilities_calculated_as_total_assets_less_equity; since 2026-12-01, entry 477, also H03_total_liabilities_as_read, the row "total liabilities" of the report's balance sheet read again by `General tools/read_values_from_report_text.py`); since 2026-12-01 (entry 484) a row of the company table whose cell is empty may get the value read from the text of a report at the SEC and tied to the row (since 2026-12-01 at 21:10, entry 490, also from the column of the row's own year where the report read is of a later year: the readings' tables on disk keep every column's number as printed; nothing is fetched for it) (column values_read_from_report_text; `Processed data/Values from report text/readings for the company table.tsv` names the readings)
- **Used in the project:** a measure since 2026-12-01. The student's reason (entry 470): “High profit and high liabilities could indicate healthy aggressive growth or the use of liabilities to prop up a failing company.” Also used by stage 6 to correct an equity that stands above total assets

## Status: used by a rule (2)

### C11 Revenue (company item used by a rule)

- **Definition:** total revenue or net sales of the period (AI's reading for the readers; the student's rule concerns its absence). For banks, lenders, insurers, funds, trusts and similar businesses a missing line of total revenue is a legitimate missing item: the company is kept and no revenue is worked out from other lines (the student's ruling of 15:27 on 2026-11-26, decision record, entry 344).
- **Built from:** tagged facts under a wide net of tags; statement lines; report text
- **Decided in:** decision record, entries 238, 240, 242, 344
- **Source of the definition:** S029, S053
- **Program:** `General tools/find_revenue.py`; readers of report text as for total assets UPDATE 2026-11-27 (entry 401): values by fiscal year by `General tools/find_item_values.py`; table by `General tools/build_measure_tables.py`.
- **Values on disk:** `Processed data/Essential items/revenue by company.tsv` UPDATE 2026-11-27 (decision record, entry 401), which replaces what this cell says above about tables or files that do not exist: values by fiscal year in `Processed data/Company item values/item values by company and fiscal year.tsv.gz` and `Processed data/Tables of measures/company measures by fiscal year.tsv`.
- **Used in the project:** a company with no revenue that can be found or worked out, and no legitimate reason, goes on the list of companies left out; a company before its first sale is kept. Also the denominator of the margins (N02 to N04), which are not ruled on. For banks, lenders, insurers, funds, trusts and similar businesses a missing line of total revenue is a legitimate missing item: the company is kept and no revenue is worked out from other lines (the student's ruling of 15:27 on 2026-11-26, decision record, entry 344).

### C12 Physical assets (company item used by a rule)

- **Definition:** property, plant and equipment and the like, net, as one balance-sheet line
- **Built from:** tagged facts (family "ppe"); statement lines; report text
- **Decided in:** decision record, entry 234
- **Source of the definition:** S029, S053
- **Program:** `General tools/find_physical_assets_and_capex.py`; readers of report text UPDATE 2026-11-27 (entry 401): values by fiscal year by `General tools/find_item_values.py`; table by `General tools/build_measure_tables.py`.
- **Values on disk:** `Processed data/Essential items/physical assets and capital expenditure by company.tsv` UPDATE 2026-11-27 (decision record, entry 401), which replaces what this cell says above about tables or files that do not exist: values by fiscal year in `Processed data/Company item values/item values by company and fiscal year.tsv.gz` and `Processed data/Tables of measures/company measures by fiscal year.tsv`.
- **Used in the project:** evidence for the rule on capital expenditure: whether a company legitimately has no long-lived physical assets

## Status: helper, no measure (2)

### H01 Total liabilities and equity (helper item of the readers)

- **Definition:** the closing total of the balance sheet (liabilities plus equity)
- **Built from:** statement lines; report text
- **Decided in:** no ruling; the readers use it to find the balance sheet and to deduce total assets (`Essential items by company.md`, section 2)
- **Source of the definition:** S053
- **Program:** `General tools/find_essential_items.py`; `General tools/extract_from_statement_files.py`, `General tools/join_statement_files.py`; from report text `General tools/read_values_from_report_text.py` and, since 2026-11-26, `Ad hoc/2026-11-26 Search methods/independent_reader.py`
- **Values on disk:** `Processed data/Statement files joined/states by company.tsv`, `Processed data/Values from report text/chosen values.tsv`
- **Used in the project:** check that a balance sheet was found; stands in for total assets where only it is tagged

### H02 Interest or investment income (helper item of the readers)

- **Definition:** a line of interest, investment or dividend income of the period, if the income statement shows one
- **Built from:** statement lines; report text
- **Decided in:** no ruling makes it a measure; read beside revenue for companies whose income is of this kind
- **Source of the definition:** S053
- **Program:** `General tools/extract_from_statement_files.py`; readers of report text
- **Values on disk:** `Processed data/Statement files joined/states by company.tsv`, `Processed data/Values from report text/chosen values.tsv`
- **Used in the project:** evidence for the revenue rule (C11); raw item of the bank columns

## Status: defined, not ruled on (16)

### P03 Market value (price side)

- **Definition:** price × shares outstanding
- **Built from:** price; C10
- **Decided in:** none; needed by the question form "Price per profit" (decision record, entry 15)
- **Source of the definition:** the AI's formula
- **Program:** none yet
- **Values on disk:** not built
- **Used in the project:** numerator of Price per profit

### P04 Price per profit, on free cash flow (price side)

- **Definition:** market value / free cash flow
- **Built from:** P03 / C13
- **Decided in:** question form chosen in entry 15; which profit stands under the price is not ruled
- **Source of the definition:** the AI's formula
- **Program:** none yet
- **Values on disk:** not built
- **Used in the project:** the question form "Price per profit"

### P05 Price per profit, on cash from operations (price side)

- **Definition:** market value / cash from operations
- **Built from:** P03 / C04
- **Decided in:** as P04
- **Source of the definition:** the AI's formula
- **Program:** none yet
- **Values on disk:** not built
- **Used in the project:** the question form "Price per profit"

### N01 Gross profit (defined in the catalogue)

- **Definition:** revenue − cost of goods and services sold
- **Built from:** tags of `Measures catalogue.md`, section 2.1
- **Decided in:** none: `Rulings on measures and what followed.md`, section 27, records "strike none, add none"; no ruling names it as kept or dropped
- **Source of the definition:** S029
- **Program:** none
- **Values on disk:** not built
- **Used in the project:** no use in force

### N02 Gross margin (defined in the catalogue)

- **Definition:** gross profit / revenue
- **Built from:** N01 / C11
- **Decided in:** none: `Rulings on measures and what followed.md`, section 27, records "strike none, add none"; no ruling names it as kept or dropped
- **Source of the definition:** AI's memory, no source read
- **Program:** none
- **Values on disk:** not built
- **Used in the project:** no use in force

### N03 Operating margin (defined in the catalogue)

- **Definition:** operating income / revenue
- **Built from:** N12 / C11
- **Decided in:** none: `Rulings on measures and what followed.md`, section 27, records "strike none, add none"; no ruling names it as kept or dropped
- **Source of the definition:** AI's memory, no source read
- **Program:** none
- **Values on disk:** not built
- **Used in the project:** no use in force

### N04 Net margin (defined in the catalogue)

- **Definition:** net income / revenue
- **Built from:** C01 / C11
- **Decided in:** none: `Rulings on measures and what followed.md`, section 27, records "strike none, add none"; no ruling names it as kept or dropped
- **Source of the definition:** AI's memory, no source read
- **Program:** none
- **Values on disk:** not built
- **Used in the project:** no use in force

### N05 Gross profitability (defined in the catalogue)

- **Definition:** gross profit / total assets
- **Built from:** N01 / C02
- **Decided in:** none: `Rulings on measures and what followed.md`, section 27, records "strike none, add none"; no ruling names it as kept or dropped; named by the Gemini report but not among its seven dropped measures
- **Source of the definition:** the paper it comes from was not read
- **Program:** none
- **Values on disk:** not built
- **Used in the project:** no use in force

### N06 Free cash flow after pay in shares (defined in the catalogue)

- **Definition:** free cash flow − share pay
- **Built from:** C13 − C05
- **Decided in:** one reading of the student's fourth guess; `Banks and insurers.md`, section 6, has it "back in"; `Measures catalogue.md`, section 12: no ruling strikes it
- **Source of the definition:** the AI's formula
- **Program:** none
- **Values on disk:** not built
- **Used in the project:** the student's fourth guess (`Measures catalogue.md`, section 7)

### N07 Buybacks against pay in shares (defined in the catalogue)

- **Definition:** buybacks / share pay
- **Built from:** C06 / C05
- **Decided in:** second reading of the student's fourth guess; `Measures catalogue.md`, section 12: no ruling strikes it
- **Source of the definition:** the AI's formula
- **Program:** none
- **Values on disk:** not built
- **Used in the project:** the student's fourth guess

### N08 Paid out to owners (defined in the catalogue)

- **Definition:** dividends + buybacks
- **Built from:** N13 + C06
- **Decided in:** none: `Rulings on measures and what followed.md`, section 27, records "strike none, add none"; no ruling names it as kept or dropped
- **Source of the definition:** the AI's formula
- **Program:** none
- **Values on disk:** not built
- **Used in the project:** no use in force

### N09 Accruals (defined in the catalogue)

- **Definition:** (net income − cash from operations) / total assets (one common form)
- **Built from:** (C01 − C04) / C02
- **Decided in:** none: `Rulings on measures and what followed.md`, section 27, records "strike none, add none"; no ruling names it as kept or dropped; named by the Gemini report but not among its seven dropped measures
- **Source of the definition:** AI's memory, no source read
- **Program:** none
- **Values on disk:** not built
- **Used in the project:** no use in force

### N10 Earnings per share (defined in the catalogue)

- **Definition:** net income / diluted weighted shares. The CHANGE in earnings per share is dropped (D01); the level is not ruled on
- **Built from:** tagged facts (family "eps")
- **Decided in:** none: `Rulings on measures and what followed.md`, section 27, records "strike none, add none"; no ruling names it as kept or dropped
- **Source of the definition:** S029
- **Program:** `General tools/find_essential_items.py` (counts)
- **Values on disk:** counts in `Processed data/Essential items/items by company.tsv`
- **Used in the project:** no use in force

### N11 Debt and its cost (defined in the catalogue)

- **Definition:** long-term debt; interest expense
- **Built from:** tags `LongTermDebt` and interest expense
- **Decided in:** none: `Rulings on measures and what followed.md`, section 27, records "strike none, add none"; no ruling names it as kept or dropped
- **Source of the definition:** S029
- **Program:** none
- **Values on disk:** not built
- **Used in the project:** no use in force

### N12 Operating income (defined in the catalogue)

- **Definition:** the operating income line (raw item)
- **Built from:** tags of `Measures catalogue.md`, section 2.1
- **Decided in:** named in `Banks and insurers.md`, section 5, among columns "not dropped"; no ruling keeps it
- **Source of the definition:** S029
- **Program:** none
- **Values on disk:** not built
- **Used in the project:** numerator of operating margin

### N13 Dividends (defined in the catalogue)

- **Definition:** cash paid as dividends
- **Built from:** tag `PaymentsOfDividends`
- **Decided in:** as N12
- **Source of the definition:** S029
- **Program:** none
- **Values on disk:** not built
- **Used in the project:** part of paid out to owners; the price outcome P02 counts dividends on the price side

## Status: dropped (4)

### D01 The seven measures of the Gemini report (dropped)

- **Definition:** among them return on invested capital and the change in earnings per share; listed in `Rulings on measures and what followed.md`, section 5
- **Decided in:** `Rulings on measures and what followed.md`, sections 22 and 31; decision record, entries 87 and 107
- **Used in the project:** none

### D02 Research spending (dropped)

- **Definition:** research and development spending treated as a measure
- **Decided in:** `Rulings on measures and what followed.md`, section 23
- **Used in the project:** none

### D03 Revenue by geography (dropped)

- **Definition:** revenue by country or region as a measure
- **Decided in:** `Rulings on measures and what followed.md`, sections 24 and 26
- **Used in the project:** none as a measure

### D04 Central-government debt (dropped)

- **Definition:** debt of the central government only
- **Decided in:** `Rulings on measures and what followed.md`, section 13
- **Used in the project:** none
