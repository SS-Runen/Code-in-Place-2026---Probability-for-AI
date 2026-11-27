<!-- Plan version 3, as the AI handed it over for approval at 2026-11-25 14:22:50 (transcript line 734). Rebuilt by `General tools/extract_log_evidence.py` from the AI's successful Write and Edit calls on the plan file. Not edited by hand. -->

# Plan: find the measures and the data sources for the variant "Evaluation of AI-designed Investment Models", and lay out its folders, splits and checks

Written by the AI (Claude Fable 5.2) on 2026-11-25 for your approval; third version, after your orders on the first and the second. No one but me has checked it: a second agent that I started unasked gave no report in about 25 minutes and I stopped it.

Marks used in this plan: **C** = I read it at the source today. **G** = named in the Gemini report, not checked by me. **M** = from my memory, not checked. Nothing marked G or M is a fact of this project yet.

## 1. Context

**What you asked.** A plan for how to find data sources for the research described in the section "Evaluation of AI-designed Investment Models" of `W6 Alignment. Beyond PAI.ipynb`, and to find out which measures are appropriate for company profitability and for the economy of the jurisdictions a company depends on. Your goal: "model or simulate the relationships and interactions between the share price or stock price of a publicly traded company and the underlying fundamental drivers of share price: company profitability and economic conditions."

**What exists, from files (2026-11-25).**

- `Final Project/AI-designed Investment Models/` holds one file: `Gemini Deep Research Report.pdf` (375,698 bytes, 14 pages, saved 10:53, SHA-256 begins `bc968f51`, untracked). No data, code, record or source list exists for this variant.
- Cells 36 to 39 of the W6 notebook are uncommitted text (four cells, 32 added lines, nothing removed). They describe work in the past tense; none of it is on disk.
- The PDF is a second report. It speaks of a "first report" and "earlier drafts". By your answer today, neither they nor your prompts are available; the record will say so.
- The disk has 7.7 GB free of 99 GB (`df`, today). The latest quarter of the SEC's statement files is 62 MB, and a file of its notes sets is up to 810 MB (C).

**Your answers to my four questions.**

| Decision | Your answer |
|---|---|
| Question (yours; the wordings are mine) | "How much": the size of the price change over H months, as a distribution. "Price per profit": market value per dollar of cash flow, and how it moves. "Strategy contest": which AI-designed strategy gains most in simulation under equal rules. Not chosen: "Up or down". |
| Companies | U.S.-listed, broad (all companies that file with the SEC, including later failures), and companies in other countries. Not chosen: a small hand-picked set; groups instead of firms. |
| Cost | Free sources; free accounts or keys are allowed and you create them. |
| Gemini files | Nothing more than the PDF. |

**Your orders on the first two versions of this plan** (quoted in full in the record; in short):

1. Downloads need no asking, "provided they are not executable nor contain any vectors for malware like programs or scripts in PDFs and macros in document files"; a login is reported to you.
2. The built-in browser may keep sessions for pages read again and again; scripts may fetch an address where that is faster or costs fewer tokens.
3. Numeric checks are required for conclusions expressed as numbers and for analysis that rests on computations; known facts need none.
4. A folder hierarchy or guide for scripts, code, training and test splits of models not yet decided; downloads are never changed; splits are made from processed data.
5. All downloads in one folder; files of one model in that model's folder; general-use and ad hoc scripts apart from them.
6. When and how to use stratified random sampling, with criteria; other sampling methods at my discretion.
7. How it is determined and enforced that models use data sources or splits in common.
8. A separate detailed log of your actions and mine; the short running list in its own file; the submission form allows 300 words.
9. The healthcare data pipeline need not be studied for reuse. Before that message I had read its split rule and its lock; this plan copies no code from it.
10. Other measures of likelihood and other scores are allowed at my discretion, "e.g., square root of the mean squared error if you optimize a model to predict prices".
11. Scripts may overwrite or delete data, never automatically: only on input that the person running the script gives, such as a typed y or n, or a flag.
12. A model or simulation gets "a centralized script with a main method", so that other people or AI agents can run and check it.
13. Models may differ in sampling, processing and other steps. To be compared they "must have comparable training data and an identical test set", identical in format and in data. Subsets of the training data may change; a different test set must be noted in the documentation and helper files.
14. You approved one master split for comparing models, with a model's own split inside it, and permitted fully separate splits for other models where I believe that is informative.
15. "I must be the one to direct the analysis. For now, I only permit you to perform limited and incomplete analysis, not a full pipeline from data gathering to model or simulation method planning, scoring, and ranking or selection."
16. I must understand and record the boundaries of what I proposed, the order of my proposals, and what you decided.

**Outcome of this plan.** Two catalogues that you can decide from (measures; data sources); a detailed log and a short list of who did what; an index of files; a source list fit for APA references; a folder guide; and the tools that the search needs (a gate that screens downloads, a search tool, checks).

## 2. Who directs, and the limits of my part

**You direct the analysis.** Under this plan my part is:

- **Search and definitions:** find and describe data sources; find and define measures, with the source of each definition.
- **Set-up:** the records, the folder guide, the download gate, the search tool, the checks.
- **Description of data, limited and incomplete:** what a source holds; counts of rows, companies, years and missing values; its fields; a measure recomputed for a few real filings to show that its definition works; counts of companies per candidate stratum.

**I do not, unless you direct it:** relate any measure to share prices in data (no correlation, fit or chart of price against a measure); choose, plan or fit a model or simulation; build the split tool, the loader, scoring or the compliance checker of sections 5 and 6; score; rank or select models, strategies, measures or sources. I describe each source against stated needs and say which needs it meets; you choose.

**My proposals.** Each proposal is logged before your decision, with its options in the order I showed them, any option I recommended, and what the proposal did not cover (section 8). The folder guide, the split rules and the compliance rules below are such proposals, except where section 1 says you approved them.

**Also out:** a guess; the decision on which data is locked away; editing a course notebook; a commit or push; creating an account; sending your e-mail address in a request. Logins, keys, payments and terms of use stay yours; I tell you when one is needed.

**Always:** no data is invented; anything simulated or made up for a test is labelled "simulated"; the course's words are used (a model is a story with parameters; "score" is the log10 likelihood, higher is better; "locked test set"; "calibrated", "overconfident", "underconfident").

## 3. Folder guide

Everything lies in `Final Project/AI-designed Investment Models/`. Folders are made when first needed; `Folder guide.md` holds this section and is kept current.

```
Gemini Deep Research Report.pdf     where you put it; not moved
AI use and decision record.md       the detailed log (section 8)
AI-NOTES.md                         the short running list, at most 300 words (section 8)
File index.md                       where the work stands; one row per file or folder, with pointers
SOURCES.md                          one block per source, fit for APA references
Folder guide.md                     this guide
Measures catalogue.md               result 1
Data source catalogue.md            result 2
Data downloads/                     every downloaded file of every source, as downloaded; never changed
    Download manifest.md            one row per file: source, address, size, SHA-256, type found, screening result, terms, who, when
    originals.sha256                the hashes, for re-checking
    _incoming/                      where a download waits until it is screened
    <source name>/                  one folder per source
Processed data/                     tables made from the downloads by code; shared by all models; can be rebuilt
    <table name>/                   the table and its record: inputs with hashes, code hash, rows, columns
Data splits/                        training copies and locked test copies of processed tables
    Split register.md               every split: unit, method, strata, share, seed text, tables, who decided, state
    Test set openings.csv           one line per opening, written at your decision
    <split name>/units.csv          which unit is on which side
    <split name>/training/          copies
    <split name>/test (locked)/     copies
General tools/                      code used by more than one model, with tests
Source search/                      the search tool of section 9, its tests, its query log, the texts it searches
Ad hoc/<date> <purpose>/            one-off scripts with their outputs; nothing imports from here
Checks/                             numeric checks of the documents at this level (section 7)
Models and simulations/
    Comparison register.md          which results are compared, and what they must share (section 6)
    <model or simulation name>/     everything of one model: its code; one central script with a main
                                    method, so that one command runs it; settings; outputs; its own
                                    checks; `README.md` and `Data use.md`
```

**Rules of the guide.**

1. **One direction.** `Data downloads` → `Processed data` → `Data splits` → a model. No step writes backwards.
2. **Downloads are never changed.** Only the download gate writes into `Data downloads`, and only new files. A newer version of a file gets its own dated folder. After screening a file is set read-only; `originals.sha256` lets any later run re-check it. A difference gives a warning and stops nothing.
3. **Processed tables are made by code only**, never edited by hand. Each has a record that names its inputs by hash, so it can be rebuilt and compared.
4. **Splits are copies of processed tables**, made only by the split tool. A check counts that the copies together hold exactly the rows the split rule covers, that no unit is on both sides, and how many rows the rule leaves out and why.
5. **A model reads data only through the one loader** in `General tools`. Its code holds no path into `Data downloads`, `Processed data` or `test (locked)`; a test scans for that.
6. **Specific against general.** Code that one model uses lives in that model's folder. When a second model needs it, it moves to `General tools` with tests, and the log says so. One-off work goes to `Ad hoc` and is never imported.
7. **One central script per model or simulation, with a main method.** One command runs the model from the copies to its results; `--help` lists its steps; its `README.md` gives the command and what to expect, so that another person or AI agent can repeat and check it.
8. **A model may use its own sampling, processing and subsets of the training data**, kept in its folder with a record. If a model uses other test data than the master test set, that is written into its `README.md` and `Data use.md`, the split register, the comparison register, the file index, and beside each of its results.
9. **No overwrite or delete happens by default.** A script that can overwrite or delete does so only on input from the person who runs it: a typed y or n, or a flag. When I run such a script I ask you first and give that input only after your yes; that part is my reading of your rule. Downloaded files are outside this: they are never overwritten (rule 2).

## 4. Downloads: screening, and room on the disk

Your permission, in your words: "I permit you to download files without asking for permission provided they are not executable nor contain any vectors for malware like programs or scripts in PDFs and macros in document files. If you need a login, inform me." How I keep to it:

1. **Where from.** The publisher's own site, or an established repository. A file offered anywhere else is not downloaded; I tell you. This limit is mine.
2. **Size first.** The size is read before the download and set against the disk rule below.
3. **Waiting folder.** A file lands in a new, empty folder under `Data downloads/_incoming/`. Scripts never lie in, or run from, a folder of downloads; Python that reads downloads runs with `-I`.
4. **Screening, by the type found in the file's content, not by its name:**
   - Refused: programs, libraries, installers and script files.
   - PDF: `pdfinfo -js` must print no JavaScript and `pdfdetach -list` must list no embedded file; launch actions and rich media fail it. Both tools are installed, and a trial on the one PDF on disk found no JavaScript and no embedded file (both run today).
   - Office files: one with a macro part, an embedded object or a macro-enabled type fails. An old-format `.xls` or `.doc` that I cannot clear with certainty counts as failed.
   - Archives: members are listed before anything is unpacked; a path that leaves the folder, a link, an encrypted member or an unpacked size beyond the disk rule fails it; each member is screened the same way.
   - Web pages are kept as extracted text, not as HTML.
5. **Outcome.** A file that passes moves to its source's folder and gets its manifest row and hash. A file that fails, or that I cannot clear, stays unopened in the waiting folder; I tell you and delete nothing.
6. **Tests of the gate.** Small made-up files (labelled "simulated"), one per rule, must each be refused.

**Room on the disk (my rule; change it if you wish).** At least 3 GB stays free. Before a download I add up its size, its unpacked size and the copies it leads to. What does not fit is not downloaded: I tell you how much room it needs, and you free space or name another place. Small files per company or per series are preferred to bulk archives, and processed tables are stored compressed.

## 5. Training and test data

**What you have decided, and what is still yours to decide.**

- **Approved by you today:** one master split, used to compare models and simulations under identical conditions; a model may have its own split inside it.
- **Permitted by you today:** fully separate splits for other models, where I believe that is informative. Before I make one I say so in the log with the reason. Then a test unit of one model can be a training unit of another; the checker reports how many, and results of such models are marked "not comparable".
- **Still yours:** which units and which dates are on the master test side, the test share, the strata, and when a test set is opened. Stage 5 brings you options with counts.

**How a split is made (my proposal).**

- Every split is made by the one split tool from processed tables and written into `Split register.md` with its unit, method, strata, share, seed text, tables and your decision's entry number.
- A unit's side is a function of a seed text, the split's name, the unit's identifier and its stratum: units of a stratum are ordered by a keyed SHA-256 and the stated share goes to the test side. No random generator state and no clock is used, and no outcome is read unless you decide to balance by one (criteria table below). The idea is the one the healthcare split used; no code is copied.
- **Inside the master split** means: a model's training side lies inside the master training side and its test side inside the master test side. The checker counts that no unit of the master test side is in any training copy.
- The test copies are read only through the loader, and only after `Test set openings.csv` holds a line for the split, written at your decision.

**Which unit, for data of companies over time** (options for your decision):

| Lock by | Meaning | Reason |
|---|---|---|
| Company | All rows of a company are on one side | Rows of one group depend on each other; a group should not be on both sides (scikit-learn user guide, C) |
| Time | Test rows lie after a cut date; rows whose outcome window crosses the cut are left out and counted | Random splits of time-ordered data give "unreasonable correlation between training and testing instances" (scikit-learn user guide, C). The test set should ideally be at least as long as the longest horizon forecast (Hyndman and Athanasopoulos, C) |
| Both | Test rows are test companies after the cut date | Tests a new company in a new period; costs the most rows |

A consequence to weigh with stage 2's findings: by that advice, a holding period of five years calls for a test period of at least five years.

**When stratified random sampling helps** (Australian Bureau of Statistics, "Sample Design", C, unless marked):

| Criterion | What can be computed before strata are set |
|---|---|
| Strata differ from each other and are alike inside; a factor unrelated to the subject gives no gain | Share of the variation of a design variable (for example size) that lies between strata; no outcome is read before the lock |
| A separate result is wanted for a group, or a small group must be present | Units per stratum on each side; small groups can be given a larger share, with weights that restore the population's proportions (the weights: M) |
| Not too fine | Units per stratum; strata are merged until each side has the minimum you set after seeing the counts |
| The label is known for every unit | Missing labels per variable; units without one form their own stratum |
| The label is known at the time, not from the future | "Later failed" is known only afterwards and is a coarse outcome; whether to balance by it is put to you (M) |
| Units are independent (scikit-learn user guide, C) | If not, the group is the unit (table above) |

Under this plan I compute only the counts per stratum; the rest waits for your direction.

**Where I would propose it:** (1) drawing a sample of companies from the complete list of filers, by industry and size, which the bureau uses for its business surveys (C), and by first year of filing (my addition); (2) putting companies on the test side, one stated share per stratum. **Where not:** rows of one company or one date are never dealt to the two sides at random.

**Other methods, named in the log with the reason when used:** simple random sampling where no label helps; a cut date; one date per period for each company, to limit overlapping windows; redraws of whole companies or whole periods for uncertainty; sampling in proportion to size where a value-weighted picture is wanted.

**Checks of every split (numbers):** no unit on both sides; shares per stratum; rows in the copies equal rows covered; another seed text gives another split of the same sizes; weights reproduce the stratum totals of the full list.

## 6. Data and splits in common

**Your rule.** Models may differ in sampling, processing and other steps. Models that are compared "must have comparable training data and an identical test set"; format and data are identical.

**How it is determined.** `Comparison register.md` holds one entry per comparison, decided by you; I may propose entries. An entry names:

- its members;
- **the identical test set:** the same files, equal in format and in data, shown by equal SHA-256;
- **comparable training data.** My proposed meaning, for your ruling: taken from the master training side and from the same processed tables; subsets and further processing are allowed and declared;
- the definition of the outcome, and the rule for what a model may know on a date;
- **the measures of quality.** The course's "score", the log10 likelihood, keeps its name. Other measures are allowed by your order and carry their own names, for example root mean squared error for a model that predicts prices. Every member is measured by the same code;
- for a contest, its rules.

Sharing is required when results are placed side by side, ranked, subtracted or combined; for a model and its baselines; for a model whose output feeds another; and for runs of one model with different settings.

**How it is enforced.**

1. Each model's `Data use.md` declares its split, tables, outcome and comparisons, and says so plainly if its test data is not the master test set.
2. The loader hands out data with a receipt (split, side, table, SHA-256 of the copy, rows); the model's central script stores the receipts beside each result.
3. The compliance checker compares declarations, receipts and the two registers for every comparison: same processed tables by hash (and through their records the same downloaded files), identical test files, same outcome and measure code, no test unit in a training copy. It prints, per comparison, "same data" or the differences.
4. A difference warns and stops nothing. A table of results marks a member that differs as "not comparable" and does not rank it.
5. All members of a comparison are measured in one run after one opening of the test set.
6. For AI-designed strategies: every AI tool gets the same package of information (a folder with a hash) and the same rules text; the log names the tool, the package and the prompt; one simulator in `General tools` runs every strategy.

## 7. Numeric checks

- A number that states a conclusion, or that an analysis rests on, is either quoted from a source with a pointer (mark C) or computed by a script, with the check's id beside it in the document.
- Checks cover: counts of rows, files, companies and units per stratum; sizes and date ranges; formulas (a measure recomputed from its raw items for a real filing; unit conversions); properties of distributions computed from the data wherever a statement relies on them (expected value, variance, values after standardising); and the split checks of section 5.
- Known facts are not recomputed, by your words.
- A check script prints labels and data only (id, what, value, compared with, pass or fail); the explanation is in the document.
- Each check is run once against a planted wrong value, to show that it can fail.

## 8. The records

| File | Content |
|---|---|
| `AI use and decision record.md` | The detailed log of your actions and mine. Parts: how to read it; the rules you set, quoted in full; the table of proposals and decisions; the numbered record in time order; decisions still open. |
| `AI-NOTES.md` | The short running list: what you decided and did, what I did, what other AI tools contributed, each with entry numbers. At most 300 words, counted by the checker, so that it fits the submission form. The form's text is yours to write. |

**The numbered record.** Columns: number; local time; who (You, AI, AI helper agent, Gemini run by you); kind (order, decision, question, information, proposal, action, advice, finding, correction); weight; what, with your words quoted exactly; which entries it rests on.

**Proposals and decisions**, so that a reviewer can see what I put in front of you before you decided. One row per proposal:

- when, and in answer to what;
- the options, word for word, **in the order I showed them**;
- which option I marked as recommended, if any, and my reason as I gave it;
- **the limits of the proposal:** what it covered and what it left open;
- your decision, in your words, with its entry number;
- what in the decision was yours alone: an option of your own, a change to mine, or a refusal.

The first rows will be: my four questions of today with their options in order (I marked none as recommended; the wordings of the question forms were mine); the three versions of this plan with your orders on each; the split proposal with my recommendation of one common lock and the alternative, and your approval and permission.

**Weight.** **A** = one of the five decisions your rules reserve for you (question, guess, model, locked test set, meaning of results), or a change to one. **B** = decides which data, measure, source, method or working rule is used or dropped, or is a proposal, advice or a finding that such a decision rests on. **C** = carrying out and checking. I assign weights by these definitions; you can change any. A script counts entries by who and weight.

**Evidence marks on every fact in the catalogues:** **C** = I read it at the source. **R** = a helper agent fetched it. **S** = search summary only. **M** = AI memory. **G** = Gemini report only. A row carries its weakest mark. No source is marked as meeting a need on a fact marked S, M or G.

## 9. How the search is done: deterministic first

| Task | Method |
|---|---|
| A short document (the 14-page Gemini report) | Read whole. |
| Long documents and catalogues (lists of accounting tags with definitions, lists of statistical series, handbooks, filings) | Keyword ranking (BM25) over passages, with the FTS5 module of SQLite in Python's standard library. Checked today: `/home/joachim/Downloads/python_venv/.venv-3.14` has Python 3.14.10, SQLite 3.53.1, FTS5 present. A hit returns file, page or line, and a snippet. |
| Exact names (series codes, tag names) | ripgrep. |
| Catalogues with their own search (statistical agencies, Crossref for papers) | Their search, with query and date logged. |
| Counting availability (how many filers report a tag in a year; which years and countries a series covers) | Code on the providers' machine-readable lists. |
| Pages read again and again | Tabs kept open in the built-in browser. |
| Single addresses, and many addresses of one kind | A script, where that is faster or costs fewer tokens. |
| Finding sources that no catalogue lists, judging documentation, checking claims | Web search and reading by me, logged; your list of preferred sites is searched first. |

- BM25 in plain words: a passage ranks higher the more often it holds the query's words, more so for rare words, less so for long passages. SQLite fixes the two parameters at k1 = 1.2 and b = 0.75 (C: `https://www.sqlite.org/fts5.html`).
- Tag names written as one word are split before indexing, so that "repurchase common stock" can find `PaymentsForRepurchaseOfCommonStock` (M).
- Tests before use: queries with a known right answer, and the ranking compared with a plain-Python BM25 on a small made-up corpus (labelled "simulated").
- No embedding search. Every query and its top hits go into `Source search/Query log.md`.
- Code follows `.claude/rules/Coding Standards for Any Language.md`: pure functions, files read in chunks, explicit caps, index on disk, standard library only, no new package. Scratch runs get a memory cap and a time limit.

## 10. Stages

After each stage: a plain-English explanation in the chat, new entries in the log, the short list, index and source list brought up to date, the checks run. I stop for your direction after stages 2, 3 and 5.

**Stage 0. Set-up.** The detailed log with today's entries (your orders with their quoted parts; what I read, on disk and on the web; my proposals and your decisions as in section 8; the second agent that I started unasked and stopped without a report). `AI-NOTES.md`. `File index.md` with the PDF's page map. `SOURCES.md` with the Gemini report, the pages read today (section 11.4) and the three links you gave on BM25. `Folder guide.md`. The download gate, the search tool and the checker of the helper files, each with tests.

**Stage 1. Take stock of the Gemini report.** By script and by reading: its 66 references with links, its series codes, the data sources it names (about 28) and its measures; each entered with mark G. A claim is checked at its own source before anything rests on it. Two cautions from my reading:
- Its citations are attached loosely. Example: reference 11, a SimFin price page, is the only citation for a sentence about five vendors.
- Its "computational checks" have no code or data on disk. They cannot be checked from files and are recorded as "simulated by Gemini, not reproduced".
Its strategy design is recorded, not adopted.

**Stage 2. Share prices first.** All three of your question forms need share prices, and your broad set includes companies that later failed. The Gemini report says that the free tiers it looked at do not hold 20 or more years of such prices (G). So this is checked before the rest: a bounded pass over free sources, with and without accounts, for the U.S. and for other countries, and over two fallbacks of my own (M): quarter-end prices implied by the SEC's holdings data sets, and the market value of public float on annual-report cover pages. **Stop and report:** what exists, what it would need from you, and what it means for the three question forms and for the holding periods.

**Stage 3. Measures.** `Measures catalogue.md` in five parts: (A) company profitability and cash flow; (B) the economy of a jurisdiction; (C) the share-price side; (D) the link from a company to its jurisdictions; (E) "non-material changes" per measure. For each measure: plain-words definition; formula; unit; what it captures and leaves out; raw items needed; who proposed it; source of the definition; and a worked example from a real filing or series, recomputed by a check.
- Definitions come first from standard-setters and statistical agencies (M: FASB and IFRS standards, SEC rules on "adjusted" measures, BEA and BLS handbooks, the System of National Accounts, IMF, BIS, OECD), then from peer-reviewed papers that define a measure.
- Your eight guesses are the first rows (section 11.1).
- Published findings on how measures relate to prices go into a marked section, and the log says what you had seen before any guess. I compute no such relation myself.
- A short list of terms that the course notes do not teach (for example accrual, chained dollars, split-adjusted price), each tied to the nearest term of your W2 and W3 maps.
- **Stop for your decisions:** the criteria for "appropriate" (options: defined by a standard; measures what is meant; robust to non-material changes; available for the chosen companies and years; public on a recorded date; comparable across industries and countries; few enough for the amount of data), and measures to add or strike.

**Stage 4. The other data sources.** By data kind: (1) shares outstanding and market value; (2) financial statements with filing dates; (3) revenue by geography; (4) company facts: industry, listing and delisting dates, bankruptcies; (5) economy series per jurisdiction with release dates; (6) exchange rates; (7) benchmarks: risk-free rate, market return; (8) the list of companies that existed at each past date, with the labels that could serve as strata.
- Candidates come from: the Gemini report; my memory; sweeps of registries and catalogues with logged queries; the data sections of papers; web search for the gaps.
- Each candidate gets a check sheet: coverage; fields; a company key that stays the same over time (the SEC's CIK is not recycled, C; a ticker symbol can pass to another company, M); splits, dividends and spin-offs; numbers as first filed against later restatements; fiscal-year ends and year-to-date figures; units, signs and currency; what was public when (filing and release dates, revisions); whether failed companies are kept; format and size; access and limits; cost; terms (may numbers be published, may files be committed); freshness; known errors; evidence mark with pointer and date.
- Depth rule: per data kind I check sources fully until two meet the needs or five were checked; the rest stay as leads.
- Other countries in tiers: foreign companies that file with the SEC; then jurisdictions with open machine-readable filings; then PDF-only ones.
- Sample files are downloaded through the gate to confirm fields and joins, within the disk rule.
- Then the availability columns of the measures catalogue are filled in: how many companies or countries and which years each source holds per measure, each count by a check.

**Stage 5. Report.** For each data kind: the sources that meet the stated needs and the ones that do not, with the facts; the gaps; what needs you; the room on the disk that each choice needs. Options for your next decisions, among them the lock of section 5 with counts per candidate stratum. I plan no model or simulation method there. Two issues I will lay out and not decide: AI tools that design strategies have read market history up to their training cut-off, so a test period inside that history is not unseen by them; and overlapping multi-year windows and same-date price moves break the independence that multiplying likelihoods assumes (W3, cell 8).

## 11. Starting lists

Sections 11.1 to 11.3 are unchecked unless marked C.

### 11.1 Your eight guesses

| Your guess | What I expect it maps to (M unless marked) | Open point for you |
|---|---|---|
| Debt-to-GDP ratio | General government gross debt as % of GDP; U.S. federal total public debt as % of GDP (`GFDEGDQ188S`, C) | Gross or net; whole government or central only |
| Real personal disposable income | U.S.: real disposable personal income in chained 2017 dollars, monthly from 1959 (`DSPIC96`, C), and per person (`A229RX0`, C). Elsewhere: real household disposable income | A change of the reference year is a non-material change |
| Company cash flows | Cash from operations, capital expenditure, free cash flow | One year or the last four quarters |
| Cash flows after off-balance-sheet items and buybacks that offset stock-based compensation | Free cash flow minus stock-based compensation; buybacks net of shares issued; change in share count; purchase obligations, guarantees, pension shortfalls, and leases before 2019 from the notes | What counts as the cost of paying staff in shares: the expense, or the buybacks that keep the share count level |
| Private debt levels | Credit to households and to non-financial companies as % of GDP; debt service ratios (G: BIS). U.S. household debt to GDP (`HDTGPDUSQ163N`, C; IMF data under IMF copyright) | none yet |
| Private GDP generation | Candidates: final sales to private domestic purchasers; gross value added of the business sector; GDP minus government spending | The term has no single official meaning; you choose among candidates |
| Real consumer spending by category | U.S.: real personal consumption expenditures by type of product. Elsewhere: household consumption by purpose | none yet |
| Real wages | Real average hourly earnings; real median weekly earnings; real average annual wages | Mean or median; which price index |

### 11.2 Further families

- Company: margins; returns on assets, equity and invested capital; gross and cash-based operating profitability (G); accruals; "adjusted" against standard-rule earnings; dividends and net buybacks; debt and interest cover. Banks and insurers need their own rows.
- Economy: real GDP; employment; consumer and producer prices; interest rates and the gap between long and short rates; credit spreads (G); exchange rates; corporate profits in the national accounts; confidence surveys; commodity prices (G); forecasts published at the time.
- Share-price side: price adjusted for splits; dividends; market value; enterprise value.
- Link from a company to jurisdictions: revenue by geography from the notes; where it is listed and where it reports; the currencies it earns and pays in; the countries its inputs come from, where disclosed.
- Non-material changes: accounting-rule changes with their dates; splits and share-count changes; fiscal-year changes; restatements; currency translation; reference-year changes; data revisions; mergers and spin-offs; one-off items.

### 11.3 Seed sources

1. Prices including failed companies. G: Stooq, Tiingo, Alpha Vantage (paid ones are listed and not pursued). M: the two fallbacks of stage 2.
2. Statements with filing dates. C: the SEC's Financial Statement Data Sets, Financial Statement and Notes Data Sets and `data.sec.gov` interfaces (section 11.4). M: Form 25 for delistings; dates of earnings releases from Form 8-K.
3. Other countries. C: Forms 20-F and 40-F are in the same SEC interfaces. M: these are the annual reports of foreign companies listed in the U.S.; Japan (EDINET), Korea (Open DART), Brazil (CVM). G: the EU repository `filings.xbrl.org` (from about 2021). M: Philippines (PSE EDGE, PDF only).
4. Revenue by geography. C: the SEC interfaces leave out facts that apply to a part of a company. M: the dimensions of the Notes data sets; U.S. statistics on multinational companies by country (BEA).
5. Economy. G: FRED and ALFRED, Federal Reserve Z.1, BIS, World Bank, IMF, OECD, BLS, Census, commodity price sheets. M: BEA, Eurostat, UN national accounts, IMF outlook vintages and Global Debt Database, Jordà-Schularick-Taylor macrohistory, DBnomics.
6. Benchmarks. G: Ken French data library. M: Shiller's long series, Goyal-Welch predictor data.
7. Company keys. C: the SEC's CIK. G: GLEIF, OpenFIGI.

### 11.4 Checked at the source today (C)

- SEC, "Accessing EDGAR Data": at most 10 requests a second; automated clients are asked to declare a User-Agent, and the sample holds a company name and a contact e-mail; indexes of all filings from 1994 Q3; CIK numbers are not recycled.
- SEC, Financial Statement Data Sets: January 2009 to September 2026, one ZIP a quarter, numbers "as filed". Sizes: 13.22 KB for 2009 Q1, 14.31 MB for 2011 Q2, 55.26 MB for 2011 Q3, 62.13 MB for 2026 Q3. My reading of the sizes, to be counted: few companies are in the files before mid-2011.
- SEC, Financial Statement and Notes Data Sets: January 2009 to October 2026; the files I saw are 41 MB to 810 MB each.
- SEC, Form 13F Data Sets: July 2013 to August 2026; the files I saw are 54 MB to 96 MB a quarter. That prices can be derived from them is my idea (M).
- SEC, "EDGAR Application Programming Interfaces": no key needed; they hold each filer's filing history (names, former names, exchanges, ticker symbols) and the tagged numbers of Forms 10-Q, 10-K, 8-K, 20-F, 40-F and 6-K; only numbers with a standard tag that apply to the whole company; tagging was first required in 2009; all of it is also offered as two bulk ZIP files rebuilt nightly.
- FRED: the four series codes of section 11.1.
- SQLite: the two BM25 parameters.
- Australian Bureau of Statistics, "Basic Survey Design: Sample Design" (page last updated 1 March 2023, archived): the criteria of section 5.
- scikit-learn user guide, "Cross-validation": grouped data, time-ordered data, and stratification for rare classes.
- Hyndman and Athanasopoulos, "Forecasting: Principles and Practice", 3rd edition (online, modified 20 November 2026), chapter 5, on evaluating accuracy: the test set is typically about 20% of the sample and ideally at least as long as the longest horizon.

## 12. What I will need from you

- **Your direction at each stop** (after stages 2, 3 and 5), and your rulings on my proposals.
- **Room on the disk**, if a choice needs more than 7.7 GB allows; I name the amount.
- **For SEC files fetched by script:** a contact string that I may send, since the SEC asks for one. Until then I read SEC pages in the browser and fetch no SEC file by script.
- **Logins, free accounts or keys**, only where a source that meets the needs requires one, each named with its reason. Terms of use that must be accepted are yours.
- **Rulings that sharpen your question:** the open points of section 11.1; what "price change" includes (dividends or not); and, once stage 2 shows how many years of prices exist, which holding periods H are measured.
- **Any country that matters to you in particular.** My default: find where open machine-readable filings exist, then you choose.

## 13. Rules I carry over from the healthcare variant

My reading, not your words for this variant; strike any that should not hold here.

- No commit or push without your order; downloaded data and third-party documents are never committed.
- A hash mismatch warns and stops nothing.
- Your words are quoted exactly in the log; the entry for your order is written before long work on it.
- Some analysis comes before any guess; numbers are shown before a threshold is set.
- You write the writeup and the form's text; anything I write is marked as mine.
- A second reader of code is started only at your request (healthcare entry 186). Today's second agent read a plan, not code, and I started it unasked; say if the rule should cover plans and catalogues too. Until you say otherwise I start none.
- Not carried over, because you ruled anew today: the healthcare rules on deletes and overwrites (now rule 9 of section 3) and on who directs the analysis (now section 2).

## 14. How the result is checked

- The tests of the download gate, of the search tool and of the checker pass; each numeric check has failed once on a planted wrong value.
- The checker of the helper files reports no missing key, no dead pointer, no file on disk that the index lacks, and at most 300 words in `AI-NOTES.md`. It warns and blocks nothing.
- Every file under `Data downloads` has a manifest row, a hash and a screening result; a re-hash matches.
- Every source marked as meeting a need has mark C on coverage, access and terms, with pointer and date.
- Each of your eight guesses has a row with a definition source, raw items, a recomputed example and availability, or the words "not found" with what was searched.
- Every number in the two catalogues and in the report carries a source pointer or a check id.
- Every source block has the fields an APA reference needs; DOIs resolve at Crossref.
- Each of your messages has a log entry that quotes it; each step of mine has an entry; every proposal of mine has its row with the options in the order shown, and each decision of yours points to the proposal it answered; the tally matches the table.
- No file of the project holds a fit, a score, a ranking or a chart of price against a measure made by me without an order of yours in the log.
- `git status` shows only new untracked files under the variant's folder; no notebook is changed by me.
