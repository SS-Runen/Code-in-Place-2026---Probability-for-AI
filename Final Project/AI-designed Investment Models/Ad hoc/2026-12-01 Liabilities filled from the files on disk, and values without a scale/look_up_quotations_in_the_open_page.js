// Looks up, in the text of the page that is open in the app's built-in browser, the quotations that a helper agent (Claude Sonnet 5.5) reported on 2026-12-01 for section 6.1 of
// "note on the answers of 21.02 (written by the AI, 2026-12-01).md" beside this file. Written by the AI (Claude Opus 5.5) on 2026-12-01 at 21:51 (decision record, entry 491).
// Three times in this header were first written without reading the clock: 21:55 for the writing of the file (it was written at 21:51), then 21:56 and 22:00 for two corrections. They were corrected at 21:55 and 21:59 from the clock and the file's times of change.
// Meant to be run in each page of PAGES (navigate to the address, then run this file's text as one program in the page). It changes nothing in the page and sends nothing.
// How it was run on 2026-12-01 from 21:51 to 21:55: this whole text in the first page only; in each later page a shortened copy that held only that page's quotation items and the same normalization, with the "around" items written out as a slice of the text after or around the word.
// The answers are saved beside this file in "quotations of the helper agent looked up in the pages, 2026-12-01 21.51 to 21.55 (answers of look_up_quotations_in_the_open_page.js).tsv".
// Both the page's text and each quotation are compared after the same normalization: Unicode NFKC, soft hyphens dropped, hyphens and dashes read as "-", curly quotation marks read as straight ones, runs of white space read as one space.
// An item "count:WORD" counts the places where WORD stands in the page's text, in any case and also inside longer words, and names the words found there.
// An item "around:WORD" returns 300 characters of the page's text around the first place of WORD, so that a date or a heading near it can be read.
// Output: the page's address as the browser shows it, the number of characters of its text, and one line per item: found | NOT FOUND | count N (...) | around (...), then a tab, then the item.
(() => {
  const PAGES = {
    "https://www.legislation.gov.uk/eur/2008/1274/annex/adopted/data.xht": [
      "An entity shall present current and non-current assets, and current and non-current liabilities, as separate classifications in its statement of financial position",
      "except when a presentation based on liquidity provides information that is reliable and more relevant.",
      "For some entities, such as financial institutions, a presentation of assets and liabilities in increasing or decreasing order of liquidity provides information that is reliable and more relevant",
      "An entity shall classify a liability as current when",
      "it expects to settle the liability in its normal operating cycle;",
      "it holds the liability primarily for the purpose of trading;",
      "the liability is due to be settled within twelve months after the reporting period; or",
      "the entity does not have an unconditional right to defer settlement of the liability for at least twelve months after the reporting period.",
      "around:17 December 2008",
    ],
    "https://www.ifrs.org/content/dam/ifrs/publications/html-standards/english/2026/issued/ifrs18.html": [
      "This Standard supersedes IAS 1.",
      "An entity shall apply this Standard for annual reporting periods beginning on or after 1 January 2027.",
      "An entity shall present current and non-current assets, and current and non-current liabilities, as separate classifications in its statement of financial position",
      "except when a presentation based on liquidity provides a more useful structured summary.",
      "it does not have the right at the end of the reporting period to defer settlement of the liability for at least 12 months after the reporting period",
    ],
    "https://www.govinfo.gov/content/pkg/CFR-2025-title17-vol3/xml/CFR-2025-title17-vol3-sec210-5-02.xml": [
      "Current Liabilities, When Appropriate",
      "Total current liabilities, when appropriate.",
    ],
    "https://www.govinfo.gov/content/pkg/CFR-2025-title17-vol3/xml/CFR-2025-title17-vol3-sec210-9-03.xml": [
      "Short-term borrowing.",
      "count:current",
    ],
    "https://www.govinfo.gov/content/pkg/CFR-2025-title17-vol3/xml/CFR-2025-title17-vol3-sec210-7-03.xml": [
      "(1) short-term debt and (2) long-term debt including capitalized leases.",
      "count:current",
    ],
    "https://www.esma.europa.eu/policy-activities/corporate-disclosure/european-single-electronic-format": [
      "All AFRs are prepared in XHTML (eXtensible HyperText Markup Language)",
      "Where AFRs contain IFRS consolidated financial statements, these are marked-up with the labels or tags contained in the ESEF taxonomy using Inline XBRL",
      "The taxonomy used for ESEF is an extension of the IFRS Accounting Taxonomy.",
      "Primary financial statements (statement of financial position, statement of profit or loss and other comprehensive income, statement of changes in equity and statement of cash flows) are marked up in detail",
      "while the Notes to the financial statements are, as of 1 January 2022, marked up by applying mark-ups to larger pieces of information (block tagging)",
    ],
    "https://www.ifrs.org/issued-standards/ifrs-taxonomy": [
      "The IFRS Accounting Taxonomy includes elements for tagging financial statements prepared in accordance with IFRS Accounting Standards.",
    ],
    "https://www.fca.org.uk/markets/company-annual-financial-reporting-electronic-format": [
      "Group financials within those reports that have been prepared in accordance with International Financial Reporting Standards (IFRS) must be in the tagged, structured digital format using iXBRL tags selected from a generally accepted taxonomy.",
      "around:Last updated",
    ],
    "https://www.gov.uk/government/publications/life-of-a-company-annual-requirements/life-of-a-company-part-1-accounts": [
      "From 1 April 2028, you’ll only be able to file accounts with Companies House using commercial software, in inline extensible Business Reporting Language (iXBRL) format.",
      "around:Updated",
    ],
    "https://www.legislation.gov.uk/uksi/2008/410/schedule/1": [
      "Creditors: amounts falling due within one year",
      "Total assets less current liabilities",
      "Creditors: amounts falling due after more than one year",
    ],
    "https://www.fsa.go.jp/en/news/2008/20080317.html": [
      "All filers are, in principle, mandated to submit in XBRL (eXtensible Business Reporting Language) format the financial statements included in their Annual Securities Reports",
      "around:fiscal year",
    ],
    "https://www.osc.ca/en/xbrl": [
      "Currently, voluntary XBRL filings are considered supplementary filings because issuers must continue to file their financial statements in PDF format as required by securities legislation.",
    ],
    "https://www.asc.ca/securities-law-and-policy/regulatory-instruments/51-323": [
      "51-323 XBRL Filing Program and Request for Volunteers [CSA Notice] - Withdrawn",
      "around:06/09/2023",
    ],
  };
  const norm = (s) => s.normalize("NFKC").replace(/­/g, "").replace(/[‐-―−]/g, "-").replace(/[‘’‛′]/g, "'").replace(/[“”‟″]/g, '"').replace(/\s+/g, " ").trim();
  const path = (address) => { const u = new URL(address); return u.host + u.pathname.replace(/\/$/, ""); };
  const key = Object.keys(PAGES).find((k) => path(k) === path(location.href));
  const raw = document.body ? document.body.innerText : document.documentElement.textContent;
  const text = norm(raw || "");
  if (!key) return { address: location.href, characters: (raw || "").length, lines: ["no item list for this address"] };
  const lines = PAGES[key].map((item) => {
    if (item.startsWith("count:")) {
      const word = item.slice(6);
      const found = text.match(new RegExp("\\S*" + word + "\\S*", "gi")) || [];
      return `count ${found.length} (${[...new Set(found)].slice(0, 10).join(", ")})\t${item}`;
    }
    if (item.startsWith("around:")) {
      const at = text.indexOf(norm(item.slice(7)));
      return `around (${at < 0 ? "not found" : text.slice(Math.max(0, at - 100), at + 200)})\t${item}`;
    }
    return `${text.includes(norm(item)) ? "found" : "NOT FOUND"}\t${item}`;
  });
  return { address: location.href, characters: (raw || "").length, lines };
})()
