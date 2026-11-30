# Task for a helper agent: official sources of economy series, part 2 (Americas, Europe, Middle East, Africa, and three international sources)

Written by the AI (Claude Fable 5.2) on 2026-11-27 for one helper agent (Sonnet 5.5 at maximum effort; row C of the agent assignment guide: research on the web with quotes). The task is given whole in this file.

## What the job is for

A student's course project relates the share prices and profits of companies to measures of the economy of the country a company belongs to, for January 2010 to December 2025. For the United States and for most member countries of the OECD the series are known. For the economies below, a quarterly series of household income was not found in the international data sets that were read (the OECD's household dashboard, Eurostat's quarterly key indicators of households). Your job is to find out, at official sources, **whether such a series exists, where, at which frequency and for which periods**, and to answer three questions on international sources. You find and describe sources. You download no data.

## Part I: eight economies

Brazil, Mexico, Argentina, Colombia, Switzerland, Luxembourg, Israel, South Africa. For each, answer:

- **A. Income of households by the quarter.** Does an official source publish, by the quarter (or by the month), the disposable income of the household sector from the national accounts (quarterly accounts by institutional sector), or household income per person from a regular survey? If only a yearly series exists, say so and name it.
- **G. Publication dates:** does the source publish a release calendar or keep earlier editions of its figures (so that one can know what was published on a given date)?

Official sources only: the national statistics office, the central bank, the finance ministry of the economy. Known starting points (check them; they may have moved): Brazil IBGE (ibge.gov.br, sidra.ibge.gov.br) and Banco Central do Brasil (bcb.gov.br; it is said to publish a monthly series of the gross disposable national income of households, "RNDBF"); Mexico INEGI (inegi.org.mx) and Banco de México; Argentina INDEC (indec.gob.ar); Colombia DANE (dane.gov.co) and Banco de la República; Switzerland Federal Statistical Office (bfs.admin.ch), SECO (seco.admin.ch), Swiss National Bank (data.snb.ch); Luxembourg STATEC (statistiques.public.lu) and Eurostat (ec.europa.eu/eurostat); Israel Central Bureau of Statistics (cbs.gov.il) and Bank of Israel (boi.org.il); South Africa Statistics South Africa (statssa.gov.za) and the South African Reserve Bank (resbank.co.za; its Quarterly Bulletin is said to carry the disposable income of households).

## Part II: three questions on international sources

- **H. The euro area as one economy.** Some companies report in euros and have no address in a euro-area member, so their economy is taken to be the euro area as a whole. At the ECB's data portal (data.ecb.europa.eu) and at Eurostat: is there, for the euro area aggregate, a quarterly series of the gross disposable income of households (real or nominal), of real GDP, and of real household consumption, and a monthly series of consumer prices (HICP)? Give the name of each data set or series key and the first and last period shown.
- **I. The IMF's data after "International Financial Statistics".** The copy of International Financial Statistics at DBnomics was last updated on 2025-08-25. At the IMF's own data portal (data.imf.org) and its documentation: which data sets now hold (1) quarterly national accounts (real GDP, household consumption), (2) consumer prices, (3) government debt and private debt (the Global Debt Database), and how are they reached by a public API without an account (the address pattern of a call)? Does the quarterly national accounts data set include China and Malaysia? Taiwan is not an IMF member; say what the portal shows for it, if anything.
- **J. The OECD's quarterly accounts by institutional sector.** At the OECD's Data Explorer (data-explorer.oecd.org) or its API documentation: which data set holds quarterly non-financial accounts by institutional sector (household gross disposable income, transaction code B6G, sector households and NPISH), what is its identifier, and which countries does it cover? In particular: are South Korea, Mexico, Colombia, Brazil, South Africa, Switzerland, Israel, Luxembourg in it?

## What to write

Write exactly one file and nothing else:

`/home/joachim/Documents/GitHub/Code-in-Place-2026---Probability-for-AI/Final Project/AI-designed Investment Models/Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/national sources, part 2, other regions and international (by a helper agent, Sonnet 5.5).md`

Its first line: `# National sources of economy series, part 2 (written by a helper agent, Claude Sonnet 5.5, on 2026-11-27; not checked yet by the main session)`.

For Part I, one markdown table per economy, one row per question (A, G). For Part II, one table per question (H, I, J), one row per series or data set. Columns in every table:

1. question, or the series
2. answer: "found", "yearly only", "not found at the sites searched", or "the site refused access"
3. agency, and the name of the table, data set or series as the site writes it (with its identifier or series key where there is one)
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
- Your last message to the main session is at most ten lines: the path of the file, per economy and per question of Part II whether the answer is "found", and anything that stopped you.
