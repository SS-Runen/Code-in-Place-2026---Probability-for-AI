# How the search works

Written by the AI (Claude Fable 5.2) on 2026-11-25. It explains `search_text.py`, the search tool of this variant. The student encouraged deterministic search where it is more efficient than search by an AI model (decision record, entry 8).

## 1. What the tool does

- **Files become passages.** A text file is cut into paragraphs, and a table into its rows. Each passage keeps a pointer to where it came from: the file, and the lines, the page or the row.
- **Passages go into an index.** The index is one file, `index/search.sqlite`, made by the full-text module (FTS5) of SQLite, which is part of Python's standard library. It can be deleted and rebuilt from the files at any time.
- **A query is a few words.** The tool returns the passages that hold them, best first, each with its pointer and a short piece of its text.
- **Every query is logged** in `Query log.md` with its date, its words and the passages it ranked highest, so that a search can be repeated and judged.
- **The same files and the same query always give the same list.** No AI model takes part in the search.

## 2. How passages are ranked: BM25

BM25 is a rule for scoring a passage against a query. In plain words: a passage scores higher the more often it holds the query's words; a word that few passages hold counts for more than a word that many hold; and a long passage needs more hits than a short one for the same score.

For a query with words q and a passage D:

score(D) = sum over the words q of IDF(q) × f(q, D) × (k1 + 1) / (f(q, D) + k1 × (1 − b + b × |D| / avgdl))

- f(q, D) is how often q stands in D.
- |D| is the number of words of D, and avgdl is the average number of words of all passages in the index.
- IDF(q) = ln((N − n(q) + 0.5) / (n(q) + 0.5)), where N is the number of passages and n(q) the number of passages that hold q.
- k1 = 1.2 and b = 0.75. SQLite fixes both (source S011 in `SOURCES.md`).
- A word that more than half of the passages hold would get an IDF of zero or below; SQLite then uses 0.000001 in its place. This is from the AI's memory of SQLite's code and agrees with test S3.2, in which five of eight passages hold the word "cash".
- SQLite returns the score with a minus sign, so that the best passage sorts first; the tool turns the sign, so that in its output **higher is better**.

**Checked by numbers:** test S3 of `test_search_text.py` computes this formula in plain Python for a made-up corpus of eight passages and three queries. The scores of SQLite and of the plain formula are equal to nine decimal places.

BM25 ranks by words, not by meaning. A passage that says the same with other words is not found; several queries with different words are then needed, and the log shows which were tried.

## 3. Two things done to the words

- **Word endings.** SQLite's "porter" setting reduces words to a stem, so that "repurchases" and "repurchase" count as the same word.
- **Names written as one word.** A name such as `PaymentsForRepurchaseOfCommonStock` is stored as it is and also split into "Payments For Repurchase Of Common Stock". The query "repurchase common stock" then finds it (tests S1 and S2).

## 4. Three ways to ask

| Mode | Meaning |
|---|---|
| `any` (the default) | passages that hold at least one of the words, ranked by BM25 |
| `all` | only passages that hold every word |
| `phrase` | only passages that hold the words side by side in this order |

## 5. Limits written into the tool

- A file larger than 300 MB is refused.
- A file is read line by line or row by row; passages are written to the index in batches of 2,000.
- A file that was indexed before with other content is indexed anew only with the flag `--replace`, given by the person who runs the tool.

## 6. Commands

```
python -I -B search_text.py add --corpus NAME --file PATH [--kind paragraphs|pages|rows] [--delimiter TAB|COMMA]
python -I -B search_text.py query --corpus NAME|all [--mode any|all|phrase] [--top N] WORDS...
python -I -B search_text.py list
python -I -B test_search_text.py
```
