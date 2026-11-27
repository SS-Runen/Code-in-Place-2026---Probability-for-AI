<!-- Plan version 1, as the AI handed it over for approval at 2026-11-25 13:18:39 (transcript line 511). Rebuilt by `General tools/extract_log_evidence.py` from the AI's successful Write and Edit calls on the plan file. Not edited by hand. -->

# Plan: find the measures and the data sources for the variant "Evaluation of AI-designed Investment Models"

Written by the AI (Claude Fable 5.2) on 2026-11-25 for your approval. No one but me has checked it: I started a second agent to look for gaps in a draft, it gave no report in about 25 minutes, and I stopped it.

Marks used in this plan: **C** = I read it at the source today. **G** = named in the Gemini report, not checked by me. **M** = from my memory, not checked. Nothing marked G or M is a fact of this project yet.

## 1. Context

**What you asked.** A plan for how to find data sources for the research described in the section "Evaluation of AI-designed Investment Models" of `W6 Alignment. Beyond PAI.ipynb`, and to find out which measures are appropriate for company profitability and for the economy of the jurisdictions a company depends on. Your goal: "model or simulate the relationships and interactions between the share price or stock price of a publicly traded company and the underlying fundamental drivers of share price: company profitability and economic conditions."

**What exists, from files (2026-11-25).**

- `Final Project/AI-designed Investment Models/` holds one file: `Gemini Deep Research Report.pdf` (375,698 bytes, 14 pages, saved 10:53, SHA-256 begins `bc968f51`, untracked). No data, code, record or source list exists for this variant.
- Cells 36 to 39 of the W6 notebook are uncommitted text (four cells, 32 added lines, nothing removed). They describe work in the past tense; none of it is on disk.
- The healthcare variant's record says of this project: "For the finance project: everything. No data has been looked at yet." (`Final Project/Healthcare interventions/AI use and decision record.md`, section "Decisions still open").
- The PDF is a second report. It speaks of a "first report" and "earlier drafts". By your answer today, neither they nor your prompts are available; the record will say so.

**Your answers today.**

| Decision | Your answer |
|---|---|
| Question (yours; the wordings are mine) | "How much": the size of the price change over H months, as a distribution. "Price per profit": market value per dollar of cash flow, and how it moves. "Strategy contest": which AI-designed strategy gains most in simulation under equal rules. Not chosen: "Up or down". |
| Companies | U.S.-listed, broad (all companies that file with the SEC, including later failures), and companies in other countries. Not chosen: a small hand-picked set; groups instead of firms. |
| Cost | Free sources; free accounts or keys are allowed and you create them. |
| Gemini files | Nothing more than the PDF. |

**Outcome of this plan.** Two catalogues that you can decide from (measures; data sources), one record of who did or decided what, an index of files, and a source list fit for APA references.

## 2. What is in and out

- **In:** set up the trackers; take stock of the Gemini report; find out whether share prices can be had under your cost answer; write the measures catalogue; search and check the other data sources; report with options for your next decisions.
- **Out:** modelling, a guess, the split into training and locked test set, strategy simulation, bulk downloads.
- **Never without your order or yes:** editing a course notebook; a commit or push; creating an account, accepting terms, paying; downloading a data file (I ask with name, source and size); sending your e-mail address in a request; deleting or overwriting a file.
- **Reading against downloading:** with your approval of this plan I open web pages and documentation PDFs to read them without asking each time; a PDF read through the fetch tool is kept as a copy in the session's own folder, outside the repository. Data files, lists of series or tags, and archives are downloads: I ask for each one.
- **Always:** no data is invented; anything simulated or made up for a test is labelled "simulated"; the course's words are used (a model is a story with parameters; "score" is the log10 likelihood, higher is better; "locked test set"; "calibrated", "overconfident", "underconfident").

## 3. Files to create

All new, all in `Final Project/AI-designed Investment Models/`.

| File | What it is for |
|---|---|
| `AI use and decision record.md` | The single central record (details below). |
| `File index.md` | Starts with "Where the work stands" (a few lines, kept current). Then one row per file or folder of like files on disk: path; what it holds in one to three sentences; "look here for" pointers (page, section, line); where it came from, who made it, when; size; SHA-256. The Gemini PDF gets a page map. I read this index instead of the files, and open a file only at a pointer. |
| `SOURCES.md` | One block per source with fixed fields: key, kind, author or organisation, date, title, publisher, DOI or URL, date accessed, how it was read (evidence mark), licence or terms, who first named it (you, Gemini, me, a paper), where it is used. APA in-line citations and full references are produced from these fields when you ask. |
| `Measures catalogue.md` | Result 1 (stage 3). |
| `Data source catalogue.md` | Result 2 (stages 2 and 4), with sections for leads not yet checked, dead ends, conflicts between sources, terms that limit use, and **downloads, accounts and keys that need you**. |
| `Source search/` | The search tool, its tests, the checker of the helper files, a log of every query, the text copies searched, and a short document on how the search works. |

**The record.** Parts, in this order: how to read it; the rules you set, quoted in full; the short running list (what you did or decided, what I did, what other AI tools contributed); a table "Influence of AI on each big decision" (who proposed the options, who worded them, who chose); the numbered record in time order; decisions still open.
- Columns of the numbered record: number; local time; who (You, AI, AI helper agent, Gemini run by you); kind (order, decision, question, information, action, advice, finding, correction); weight; what, with your words quoted exactly; which earlier entries it rests on.
- Weight **A** = one of the five decisions your rules reserve for you (question, guess, model, locked test set, meaning of results), or a change to one. **B** = decides which data, measure, source, method or working rule is used or dropped, or is advice or a finding that such a decision rests on. **C** = carrying out and checking. I assign weights by these definitions; you can change any. A script counts entries by who and weight, so the tally in the file cannot drift from the table.

**Evidence marks on every fact in the catalogues** (the healthcare catalogue's marks, plus G): **C** = I read it at the source. **R** = a helper agent fetched it. **S** = search summary only. **M** = AI memory. **G** = Gemini report only. A row carries its weakest mark. Nothing marked S, M or G is shortlisted before it is re-read at the source.

## 4. How the search is done: deterministic first

| Task | Method |
|---|---|
| A short document (the 14-page Gemini report) | Read whole. |
| Long documents and catalogues (lists of accounting tags with definitions, lists of statistical series, handbooks, filings) | Keyword ranking (BM25) over passages, with the FTS5 module of SQLite in Python's standard library. Checked today: `/home/joachim/Downloads/python_venv/.venv-3.14` has Python 3.14.10, SQLite 3.53.1, FTS5 present. A hit returns file, page or line, and a snippet. |
| Exact names (series codes, tag names) | ripgrep. |
| Catalogues with their own search (statistical agencies, Crossref for papers) | Their search, with query and date logged. |
| Counting availability (how many filers report a tag in a year; which years and countries a series covers) | Code on the providers' machine-readable lists, after your yes to each download. |
| Finding sources that no catalogue lists, judging documentation, checking claims | Web search and reading by me, logged. Helper agents only for reading pages in parallel; their facts are marked R. |

- BM25 in plain words: a passage ranks higher the more often it holds the query's words, more so for rare words, less so for long passages. SQLite fixes the two parameters at k1 = 1.2 and b = 0.75 (C: `https://www.sqlite.org/fts5.html`).
- Tag names written as one word are split before indexing, so that "repurchase common stock" can find `PaymentsForRepurchaseOfCommonStock` (M).
- Tests before use: queries with a known right answer, and the ranking compared with a plain-Python BM25 on a small made-up corpus (labelled "simulated").
- No embedding search. Every query and its top hits go into `Source search/Query log.md`.
- Code follows `.claude/rules/Coding Standards for Any Language.md`: pure functions, files read in chunks, explicit caps, index on disk, standard library only, no new package. Scratch runs get a memory cap and a time limit.

## 5. Stages

After each stage: a plain-English explanation in the chat, new entries in the record, the index and source list brought up to date, the checker run.

**Stage 0. Trackers.** Create the record with today's entries (your order with its quoted parts; what I read, on disk and on the web; my four questions and your answers; the second agent that I started unasked and stopped without a report; this plan and your decision on it). Create `File index.md` with the PDF's page map, and `SOURCES.md` with the Gemini report, the pages read today (section 6.4) and the three links you gave on BM25. Build and test the search tool.

**Stage 1. Take stock of the Gemini report.** By script and by reading: its 66 references with links, its series codes, the data sources it names (about 28) and its measures; each entered with mark G. A claim is checked at its own source before anything rests on it. Two cautions from my reading:
- Its citations are attached loosely. Example: reference 11, a SimFin price page, is the only citation for a sentence about five vendors.
- Its "computational checks" have no code or data on disk. They cannot be checked from files and are recorded as "simulated by Gemini, not reproduced".
Its strategy design is recorded, not adopted.

**Stage 2. Share prices first.** All three of your question forms need share prices, and your broad set includes companies that later failed. The Gemini report says that the free tiers it looked at do not hold 20 or more years of such prices (G). So this is checked before the rest: a bounded pass over free sources, with and without accounts, for the U.S. and for other countries, and over two fallbacks of my own (M): quarter-end prices implied by the SEC's holdings data sets, and the market value of public float on annual-report cover pages. **Stop and report:** what exists, what it would need from you, and what it means for the three question forms.

**Stage 3. Measures.** `Measures catalogue.md` in five parts: (A) company profitability and cash flow; (B) the economy of a jurisdiction; (C) the share-price side; (D) the link from a company to its jurisdictions; (E) "non-material changes" per measure. For each measure: plain-words definition; formula; unit; what it captures and leaves out; raw items needed; who proposed it; source of the definition.
- Definitions come first from standard-setters and statistical agencies (M: FASB and IFRS standards, SEC rules on "adjusted" measures, BEA and BLS handbooks, the System of National Accounts, IMF, BIS, OECD), then from peer-reviewed papers that define a measure.
- Your eight guesses are the first rows (section 6.1).
- Published findings on how measures relate to prices go into a marked section, and the record says what you had seen before any guess.
- A short list of terms that the course notes do not teach (for example accrual, chained dollars, split-adjusted price), each tied to the nearest term of your W2 and W3 maps.
- **Stop for your decisions:** the criteria for "appropriate" (options: defined by a standard; measures what is meant; robust to non-material changes; available for the chosen companies and years; public on a recorded date; comparable across industries and countries; few enough for the amount of data), and measures to add or strike.

**Stage 4. The other data sources.** By data kind: (1) shares outstanding and market value; (2) financial statements with filing dates; (3) revenue by geography; (4) company facts: industry, listing and delisting dates, bankruptcies; (5) economy series per jurisdiction with release dates; (6) exchange rates; (7) benchmarks: risk-free rate, market return; (8) the list of companies that existed at each past date.
- Candidates come from: the Gemini report; my memory; sweeps of registries and catalogues with logged queries; the data sections of papers; web search for the gaps.
- Each candidate gets a check sheet: coverage; fields, among them those that can serve as strata for your split (industry, size, country, year); a company key that stays the same over time (the SEC's CIK is not recycled, C; a ticker symbol can pass to another company, M); splits, dividends and spin-offs; numbers as first filed against later restatements; fiscal-year ends and year-to-date figures; units, signs and currency; what was public when (filing and release dates, revisions); whether failed companies are kept; format and size; access and limits; cost; terms (may numbers be published, may files be committed); freshness; known errors; evidence mark with pointer and date.
- Depth rule: per data kind I check sources fully until two meet the needs or five were checked; the rest stay as leads.
- Other countries in tiers: foreign companies that file with the SEC; then jurisdictions with open machine-readable filings; then PDF-only ones.
- For the broad U.S. set I will describe, as an option for you, a seeded random sample drawn from the complete list of filers, so that rate-limited free sources suffice.
- Probes (small sample downloads that confirm fields and joins) only after your yes per item.
- Then the availability columns of the measures catalogue are filled in: how many companies or countries and which years the shortlisted sources hold per measure.

**Stage 5. Report.** Shortlists, gaps, what needs you, and options for your next decisions; the aim is the smallest set of sources that serves your three question forms. Two issues I will lay out there and not decide: AI tools that design strategies have read market history up to their training cut-off, so a test period inside that history is not unseen by them; and overlapping multi-year windows and same-date price moves break the independence that multiplying likelihoods assumes (W3, cell 8).

## 6. Starting lists

Sections 6.1 to 6.3 are unchecked unless marked C.

### 6.1 Your eight guesses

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

### 6.2 Further families

- Company: margins; returns on assets, equity and invested capital; gross and cash-based operating profitability (G); accruals; "adjusted" against standard-rule earnings; dividends and net buybacks; debt and interest cover. Banks and insurers need their own rows.
- Economy: real GDP; employment; consumer and producer prices; interest rates and the gap between long and short rates; credit spreads (G); exchange rates; corporate profits in the national accounts; confidence surveys; commodity prices (G); forecasts published at the time.
- Share-price side: price adjusted for splits; dividends; market value; enterprise value.
- Link from a company to jurisdictions: revenue by geography from the notes; where it is listed and where it reports; the currencies it earns and pays in; the countries its inputs come from, where disclosed.
- Non-material changes: accounting-rule changes with their dates; splits and share-count changes; fiscal-year changes; restatements; currency translation; reference-year changes; data revisions; mergers and spin-offs; one-off items.

### 6.3 Seed sources

1. Prices including failed companies. G: Stooq, Tiingo, Alpha Vantage (paid ones are listed and not pursued). M: the two fallbacks of stage 2.
2. Statements with filing dates. C: the SEC's Financial Statement Data Sets, Financial Statement and Notes Data Sets and `data.sec.gov` interfaces (section 6.4). M: Form 25 for delistings; dates of earnings releases from Form 8-K.
3. Other countries. C: Forms 20-F and 40-F are in the same SEC interfaces. M: these are the annual reports of foreign companies listed in the U.S.; Japan (EDINET), Korea (Open DART), Brazil (CVM). G: the EU repository `filings.xbrl.org` (from about 2021). M: Philippines (PSE EDGE, PDF only).
4. Revenue by geography. C: the SEC interfaces leave out facts that apply to a part of a company. M: the dimensions of the Notes data sets; U.S. statistics on multinational companies by country (BEA).
5. Economy. G: FRED and ALFRED, Federal Reserve Z.1, BIS, World Bank, IMF, OECD, BLS, Census, commodity price sheets. M: BEA, Eurostat, UN national accounts, IMF outlook vintages and Global Debt Database, Jordà-Schularick-Taylor macrohistory, DBnomics.
6. Benchmarks. G: Ken French data library. M: Shiller's long series, Goyal-Welch predictor data.
7. Company keys. C: the SEC's CIK. G: GLEIF, OpenFIGI.

### 6.4 Checked at the source today (C)

- SEC, "Accessing EDGAR Data": at most 10 requests a second; automated clients are asked to declare a User-Agent, and the sample holds a company name and a contact e-mail; indexes of all filings from 1994 Q3; CIK numbers are not recycled.
- SEC, Financial Statement Data Sets: January 2009 to September 2026, one ZIP a quarter, numbers "as filed". Sizes: 13.22 KB for 2009 Q1, 14.31 MB for 2011 Q2, 55.26 MB for 2011 Q3, 62.13 MB for 2026 Q3. My reading of the sizes, to be counted: few companies are in the files before mid-2011.
- SEC, Financial Statement and Notes Data Sets: January 2009 to October 2026; the files I saw are 41 MB to 810 MB each.
- SEC, Form 13F Data Sets: July 2013 to August 2026; the files I saw are 54 MB to 96 MB a quarter. That prices can be derived from them is my idea (M).
- SEC, "EDGAR Application Programming Interfaces": no key needed; they hold each filer's filing history (names, former names, exchanges, ticker symbols) and the tagged numbers of Forms 10-Q, 10-K, 8-K, 20-F, 40-F and 6-K; only numbers with a standard tag that apply to the whole company; tagging was first required in 2009; all of it is also offered as two bulk ZIP files rebuilt nightly.
- FRED: the four series codes of section 6.1.
- SQLite: the two BM25 parameters.

## 7. What I will need from you

- A yes or no on each download request as it comes.
- For SEC files: a contact string that I may send, or you download the files in your browser.
- Free accounts or keys only where the catalogue shortlists a source that needs one, each named with its reason.
- Rulings that sharpen your question: the open points of section 6.1; what "price change" includes (dividends or not); and, once stage 2 shows how many years of prices exist, which holding periods H are scored.
- Any country that matters to you in particular. My default: find where open machine-readable filings exist, then you choose.

## 8. Rules I carry over from the healthcare variant

My reading, not your words for this variant; strike any that should not hold here.

- No commit or push without your order; downloaded data and third-party documents are never committed.
- No automatic deletes; replacing earlier output needs your typed yes.
- Your words are quoted exactly in the record; the entry for your order is written before long work on it.
- Conclusions are checked numerically where possible; some analysis comes before any guess.
- You write the writeup; anything I write is marked as mine.
- Helper agents are named in the record with what they were asked and what I adopted.
- A second reader of code is started only at your request (healthcare entry 186). Today's second agent read a plan, not code, and I started it unasked; say if the rule should cover plans and catalogues too.
- Not carried over: in the healthcare variant you directed the analysis and I advised and wrote software (its entry 63). This plan covers the search only, which you ordered from me; who does the later analysis here is yours to say.

## 9. How the result is checked

- The search tool's tests pass (known-answer queries; ranking against the plain-Python BM25).
- `check_helper_files.py` reports no missing key, no dead pointer and no file on disk that the index lacks. It warns and blocks nothing.
- Every shortlisted source has mark C on coverage, access and terms, with pointer and date.
- Each of your eight guesses has a row with a definition source, raw items and availability, or the words "not found" with what was searched.
- Every source block has the fields an APA reference needs; DOIs resolve at Crossref.
- Each of your messages has an entry that quotes it; each step of mine has an entry; the tally matches the table.
- `git status` shows only new untracked files under the variant's folder; no notebook is changed by me.
