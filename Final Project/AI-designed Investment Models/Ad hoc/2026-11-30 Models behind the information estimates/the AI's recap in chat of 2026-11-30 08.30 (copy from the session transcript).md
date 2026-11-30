> Copy made by the AI (Claude Fable 5.2) on 2026-11-30 from the session transcript (file beginning 97b6682f, line 28512; time of the message in the transcript: 2026-11-30T00:30:51.359Z, which is 08:30:51 local time, UTC+8).
> It is the AI's answer in chat to the student's request of 08:16:08 (decision record, entry 406), word for word, and it is kept as evidence of what the AI said. It is not kept up to date: its numbers are those of 08:30 on 2026-11-30, before the coverage was widened that day.

---

I resumed from the files, not from memory, and three things differed from what I last told you.

- **The price loop of 27 November fetched nothing.** It was a background task of the session and ended when the app closed, before its first batch at 18:37.
- **It runs again since 08:22 today.** I restarted it under your order of 27 November to start the collection; that reading is mine (entry 407). So far 50 of 50 price files came from Tiingo and 24 of 25 from Alpha Vantage. It needs the app open until about 15:30 to use the 393 symbols left for November.
- **The scratchpad copy I pointed you to is gone.** The restart emptied `/tmp`. It was an identical duplicate of the register's readable view; the view in the project is untouched.

A third helper agent is still checking Anthropic's own documentation. I will add its result when it reports.

## 1. Resuming after a reset and a restart

I cannot inspect my parameters. What I recall about the app ends in June 2026, so I treated it as a lead and checked it against this session's own tools and files.

| Item | After the restart |
|---|---|
| Conversation file on disk | kept (one file, same session) |
| What I hold of it | a summary of the earlier part plus the recent messages |
| Memory files, helper files, the log | kept; this is what I re-read |
| Background tasks | ended with the app |
| Scratchpad under `/tmp` | emptied |
| Prompt cache | expired (it lasts one hour), so the first request re-read all 346,448 tokens of context |
| Session settings | unchanged: Fable 5.2 at effort max |
| Usage | weekly limit at 1 percent; next reset 6 December, about 06:00 |

What the five pages say, as two helper agents read them (I did not read them myself):

- **Anthropic's course lesson** [(Anthropic, n.d.-a)](https://academy.claude.com/courses/claude-code-101/context-management):
  - The context is compacted automatically near the limit: it is summarized and old tool results are dropped, and "this process can potentially lose details".
  - It advises `/compact` within one feature, `/clear` for a new one, `/context` to inspect, `CLAUDE.md` for what must outlast a session, and subagents to keep the main context small.
  - It says nothing about resuming after a break.
- **The interface page on context editing** [(Anthropic, n.d.-b)](https://platform.claude.com/docs/en/build-with-claude/context-editing): your reading fits. It is a developer feature that clears old tool results on the server past a token threshold. The part read does not mention Claude Code or the desktop app. Only the first 39,918 of 102,146 characters came back word for word.
- **The three posts of getclaudeskills.com** are third-party claims, not yet checked against Anthropic:
  - [Limits](https://www.getclaudeskills.com/blog/claude-code-auto-resume-usage-limit): since version 2.1.234 a session continues by itself when a limit resets. In the desktop app this is offered for the session limit and not for the weekly one.
  - [Routines and loops](https://www.getclaudeskills.com/blog/claude-code-routines-vs-loop): routines run in the cloud and survive a closed computer; `/loop` lives inside an open session; desktop scheduled tasks fire only while the computer is awake.
  - [Monitor](https://www.getclaudeskills.com/blog/claude-code-monitor-tool): a Monitor watch ends with the session.

On this computer, Claude Code 2.1.332 is installed, and your settings hold `idleCompaction: false`. I have not verified what that setting does.

None of these features would have kept the loop alive on 27 November. The loop is a program that needs no model; to survive a closed app it would have to run outside the session, which is your choice. The four working rules I now apply after a break are in [Work in progress.md](<Work in progress.md>), last section.

## 2. Assigning work

- **Myself:** Claude Fable 5.2 (`claude-fable-5-2`) at effort max, as the app reports. I keep the design of methods, statistics, code, the records, and every check of a helper's report.
- **Programs:** every rote step, such as fetching, counting, joining and loops.
- **Helper agents:** model and effort are passed with every call (your decision of 26 November, entry 328), by the [guide](<../../2026-11-26 13-46 Agent model selection for the investment-models project/Agent model assignment guide.md>):

| Job | Model and effort |
|---|---|
| Read values or facts from one document | Sonnet 5.5 at xhigh |
| Work over many documents; web research with quotes | Sonnet 5.5 (or Opus 5.5) at max |
| Judgement on tables | a program first, else Opus 5.5 or Fable 5.2 |
| Reasoning, statistics, method design | Fable 5.2; Opus 5.5 at max when Fable's limit is short |
| Code | my own session |
| Records | never an agent |

- **Mechanics**, from Anthropic's pages [(Anthropic, 2026)](https://code.claude.com/docs/en/sub-agents.md), saved on 26 November and re-read by me today:
  - A call takes a model alias and an effort from low to max.
  - A helper on another model does not take my effort; by the same pages the four current models default to medium.
  - A fork takes my model, effort and whole context; any other helper starts from my brief alone.
- **Today:** two readers on Sonnet at xhigh (35,383 and 34,296 tokens) and one researcher on Sonnet at max, still running.

## 3. The measures

| Group | Measures | On disk | Still to process |
|---|---|---|---|
| Company items by fiscal year | C01 to C12: net income, total assets, equity, cash from operations, share pay, buybacks, capital expenditure, purchase obligations, lease liabilities, number of shares, revenue, physical assets | 15,179 companies from tagged facts; 924 from report text | nothing to fetch; open rulings on share count, purchase obligations and the zero rule of capital expenditure |
| Built from them | C13 free cash flow, C14 return on assets, C15 return on equity, C16 equity against assets | same tables | none |
| Banks and insurers | B01 to B03, I01 | same tables | whether insurers are split |
| Economy | E01 government debt, E02 private debt, E03 real disposable income, E04 household income outside the U.S., E05 private GDP, E06 consumer spending, E07 real wages, E08 link to a jurisdiction | 40 economies; E01 for 39, E02 for 40, E04 for 22, E05 for 37; E03, E06, E07 are U.S. only | IMF columns of E01 and E02 have no file; E08 is an address or a currency only |
| Price side | P01 price change, P02 with dividends, holding periods of 1 to 60 months | 121 companies at the last build; 74 more files today | 8,414 companies with 10,162 symbols, at the providers' pace |
| Not ruled | P03 to P05 (market value, price per profit); N01 to N13 | not built | your rulings |

What I am about to process is the price side. Everything else is built for the covered set.

## 4. Strata and draws

Four mechanisms exist, and only the first is a random draw in force.

1. **Master split (yours).** The unit is the company and the strata are the 11 industry divisions. One in five of each stratum goes to the test side by a keyed hash, so it can be repeated. Of the covered companies, 12,870 are on the training side and 3,233 on the test side. Anything that shapes a method uses the training side only.
2. **Coverage (yours).** This is a cut, not a draw: economies of tiers A to C, companies processed by 27 November with a profit figure. That gives 16,103 companies in 40 economies.
3. **Price order (mine, at your order; not ruled).** This is an order, not a random draw.
   - **Strata:** the levels of five features known before any price: home economy, industry division, size, kind, listing.
   - **Information gain of a feature:** the share of the differences between companies that lies between its levels, measured on two profit outcomes on the training side. Size has 0.237, kind 0.170, industry 0.094, listing 0.060, home economy 0.034. A price outcome joins once 200 training companies have prices.
   - **Rule:** `F = sum of w · N / (N + h)`, with `h = (1 − w) / w`. The next company is the one with the largest gain of F per symbol.
   - **Result:** the first 500 symbols hold 468 companies in 37 economies and 91.0 percent of F. A random order holds 410 companies in 21 economies and 72.5 percent.
   - **Sources decide who can be drawn:** 7,320 covered companies have no symbol, and 148 have a symbol but no prices of their own at either provider.
4. **Sample for the correctness check.** The design and the draw program exist; nothing is drawn. Side, size and seed text are your choices.

Three cautions on the price order:

- A percent of F is not a percent of accuracy.
- F counts every level alike, however few companies it has. That puts rare economies first although home economy has the smallest measured weight.
- The order is fixed, so no company has a known chance of being drawn. Relations conditional on the features are unaffected; averages over all companies would need weights or a random draw within strata.

## 5. Fewer companies and jurisdictions: what it costs

The figures come from the analysis of 27 November, on the training side, for the 5,940 companies with profit, five or more years of a listed price and an operating business. The two kinds of relation call for opposite allocations.

- **Economy measure to company outcome.** The information on a slope is `I = sum of w · (x − mean)²`, with `w = 1 / (T2 + V1 / n)`, so the gain from one more company falls with the square of the cell's size.
  - One more company-year in a cell of 5 adds about 250 times what it adds in a U.S. cell of 4,500.
  - A tenth of the U.S. keeps 94 to 98 percent of this information.
  - Dropping tiers D and E cost 36 companies and 0 to 4.5 percent, once two extreme values of Macao are not trusted.
  - Dropping tier C as well would have cost 214 companies and 7.3 to 11.0 points, which is why it stays.
- **A company's own figures to its price.** Every company counts the same, and the standard error grows with the square root of the cut. All 923 companies outside the U.S. plus 500 U.S. companies give 2.04 times the standard error of the full set; plus 2,000 U.S. companies, 1.42 times.

How the resources follow from that:

- **Tokens:** none for collection. Agent reads stay paused, and no request of a covered company is open.
- **Economy series and company items:** all on disk by program, at no cost per company.
- **Prices:** the only scarce resource, at 500 symbols a month from Tiingo and 25 a day from Alpha Vantage.
  - The order serves the first kind of relation early and keeps going through the U.S. companies that the second kind needs.
  - 90 percent of F is reached within 336 symbols, 95 within 696 and 99 within 1,827.
  - The whole queue takes 21 months at Tiingo alone and 9 with Alpha Vantage.
- **Missing values:** a flag with a wider prediction, never a zero, as you preferred.

What is not measured:

- No loss in price prediction has been measured. Every figure rests on a profit outcome and straight lines.
- The first look found a relation in the U.S. only: 1.57 points more companies with rising profit per point of GDP growth, standard error 0.49. Nothing showed across the other economies.
- Coverage is not a random part of the list: the 715 companies that waited for a read are mostly filers of 2010 and 2011.

One option, not started: after today about 500 companies will have prices. A learning curve on the training side (the first k companies of the order against k random ones, scored by log10 likelihood) would measure the loss in the project's own score.

## 6. What happens next

- The loop fetches 50 symbols an hour and ends before midnight, so December stays your decision.
- When it has ended, I set the price tables aside, build them anew and run the two checks.
- Still yours: the open rulings, the IMF columns, the correctness check, and commits (nothing is committed since `9483b73`).
- The helper-file check shows 36 warnings; the one new warning comes from my wording in entry 407.

**References**

- Anthropic. (n.d.-a). *Context management* [Course lesson, Claude Code 101]. https://academy.claude.com/courses/claude-code-101/context-management
- Anthropic. (n.d.-b). *Context editing*. Claude API documentation. https://platform.claude.com/docs/en/build-with-claude/context-editing
- Anthropic. (2026). *Create custom subagents* and *Model configuration*. Claude Code documentation. https://code.claude.com/docs/en/sub-agents.md and https://code.claude.com/docs/en/model-config.md
- getclaudeskills.com. (2026, August 18 to 22). Three blog posts on continuing after a usage limit, routines and `/loop`, and the Monitor tool; no author shown. Linked in section 1.

Sources from your request: the five pages, read by helper agents on 30 November. Other sources: Anthropic's Claude Code documentation, in copies saved on 26 November.
