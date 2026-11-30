# Task for a helper agent: official sources of economy series, part 1 (Asia and the Pacific)

Written by the AI (Claude Fable 5.2) on 2026-11-27 for one helper agent (Sonnet 5.5 at maximum effort; row C of the agent assignment guide: research on the web with quotes). The task is given whole in this file.

## What the job is for

A student's course project relates the share prices and profits of companies to measures of the economy of the country a company belongs to, for January 2010 to December 2025. For the United States and for most member countries of the OECD the series are known. For the economies below, some series were not found in the international data sets that were read (BIS, OECD, IMF, Eurostat, World Bank). Your job is to find out, at official sources, **whether each missing series exists, where, at which frequency and for which periods**. You find and describe sources. You download no data.

## The economies and the questions

**Group 1: Philippines, Taiwan, China, Malaysia.** For each, answer questions A to G.
**Group 2: Hong Kong, Singapore, South Korea, India, Indonesia.** For each, answer question A only, and question G.

- **A. Income of households by the quarter.** Does an official source publish, by the quarter (or by the month), the disposable income of the household sector from the national accounts, or household income per person from a regular survey? If only a yearly series exists, say so and name it.
- **B. Output by the quarter:** real gross domestic product (chain-linked or at constant prices), by the quarter.
- **C. Consumer spending by the quarter:** real final consumption expenditure of households, by the quarter.
- **D. Consumer prices by the month,** and the central bank's policy rate.
- **E. Government debt:** the outstanding debt of the central or general government, by the quarter or the month.
- **F. Private debt:** credit of banks (or of all lenders) to the private sector, to households or to companies, by the quarter or the month.
- **G. Publication dates:** does the source publish a release calendar or keep earlier editions of its figures (so that one can know what was published on a given date)?

## Where to look

Official sources only: the national statistics office, the central bank, the finance ministry or treasury of the economy. Known starting points (check them; they may have moved):

- Philippines: Philippine Statistics Authority (psa.gov.ph and its table service openstat.psa.gov.ph), Bangko Sentral ng Pilipinas (bsp.gov.ph), Bureau of the Treasury (treasury.gov.ph). Already known and on disk: the yearly "Consolidated Accounts and Income and Outlay Accounts" 2000 to 2025 at current prices. The page psa.gov.ph answered an automated browser with HTTP 403 and a check against bots this morning.
- Taiwan: DGBAS (dgbas.gov.tw, eng.stat.gov.tw, nstatdb.dgbas.gov.tw), the Central Bank of the Republic of China (cbc.gov.tw), the Ministry of Finance.
- China: National Bureau of Statistics (stats.gov.cn, data.stats.gov.cn), the People's Bank of China (pbc.gov.cn).
- Malaysia: Department of Statistics Malaysia (dosm.gov.my, open.dosm.gov.my, data.gov.my), Bank Negara Malaysia (bnm.gov.my).
- Hong Kong: Census and Statistics Department (censtatd.gov.hk). Singapore: SingStat (singstat.gov.sg). South Korea: Bank of Korea (bok.or.kr, ecos.bok.or.kr), KOSIS (kosis.kr). India: MOSPI (mospi.gov.in), Reserve Bank of India (rbi.org.in). Indonesia: BPS (bps.go.id), Bank Indonesia (bi.go.id).

If the skill `preferred-source-search` is available to you, you may use it; the sites above are of the kind it prefers.

## What to write

Write exactly one file and nothing else:

`/home/joachim/Documents/GitHub/Code-in-Place-2026---Probability-for-AI/Final Project/AI-designed Investment Models/Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/national sources, part 1, Asia and the Pacific (by a helper agent, Sonnet 5.5).md`

Its first line: `# National sources of economy series, part 1 (written by a helper agent, Claude Sonnet 5.5, on 2026-11-27; not checked yet by the main session)`.

For each economy one markdown table, one row per question, with these columns:

1. question (A to G)
2. answer: "found", "yearly only", "not found at the sites searched", or "the site refused access"
3. agency, and the name of the table or series as the site writes it
4. frequency; first and last period shown; whether the values are real or nominal, and seasonally adjusted or not, where the page says so
5. the address (URL) of the page or of the data file or of the API call; whether a file can be downloaded without an account, and its kind (CSV, Excel, JSON, PDF)
6. evidence: one short exact quote from the page (at most 20 words, in the page's language, in quotation marks) that shows the series, with the address where the quote stands if it is another page
7. how you know it: "read on the page", "from a search result's summary only", or "from memory, not read"

After the tables: a list "Pages that refused access or could not be read" with the address and what happened; and a list "Terms of use" with one line per agency if you saw a statement on the reuse of its data (with its address).

## Rules

- Mark honestly how you know each point (column 7). A point from memory is allowed only if it is marked so. Do not present a search summary as a page you read.
- "Not found" means: say which sites and which search words you tried.
- If a site asks for a sign-in, shows a CAPTCHA or a check against bots, or its robots file refuses the fetch tool: do not try to get around it. Record it in the list of refusals and go on with another official page or a search limited to the site.
- Create no account, accept no terms, submit no form that sends anything to a site. Send no personal data and no name of a person or project to any site or search.
- Download nothing and save nothing to disk except the one output file. Reading a page or the answer of a public API in your fetch tool is allowed. Do not use the browser pane; use the web search and web fetch tools (load them with ToolSearch if they are listed as deferred).
- Do not read or change any file of the project other than this task file. Start no other agent. Run no program.
- Keep to the questions. Do not add advice on which economy to keep.
- Your last message to the main session is at most ten lines: the path of the file, per economy the number of questions answered "found", and anything that stopped you.
