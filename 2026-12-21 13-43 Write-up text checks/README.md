# Write-up text checks (tools of the AI; untracked)

The AI (Claude Opus 5.5 in Claude Code) wrote these tools on 2026-12-21. They serve the AI's own checks of proposed edits to `Final Project/AI-designed Investment Models/Write-up Text.md`. They are not part of the project's analysis. They are not added to git unless the student orders it.

## Tools

### `compare_text_versions.py`

**What it does.** It has four subcommands:

- `compare` checks a proposed version of a text against its original. It looks at:
  - the line count;
  - whether a range of lines has only insertions (every word and punctuation token of the old line stays, in order);
  - whether a range of lines is byte-identical;
  - whether a range of lines keeps its numbers (the multiset of number tokens, with their signs);
  - curly quotes added;
  - an odd count of `$` signs;
  - with `--mathtext`, whether each `$...$` span parses in matplotlib's mathtext.
- `concordance` lists every use of the given words, with line, column and context, in the order of the text.
- `changes` prints, for each line that differs, each insertion, deletion or replacement with its old and new text and a few words before it, so that every change can be read without reading whole lines.
- `replace` (added on 2026-12-21 for the AI's corrections of a helper's proposal) applies a list of exact-text replacements, in order, from a JSON file of `{"old": ..., "new": ...}` objects. Each old text must occur exactly once in the text at the moment its replacement is applied; if any does not, every such pair is reported and nothing is written. It writes the result to a new file and refuses a file that already exists. Line ends are kept as they are.

**Reads.** Two text files (`compare`, `changes`), one (`concordance`), or a text file and a JSON file of pairs (`replace`). Each file must be at most 20,000,000 bytes long.

**Writes.** Only `replace` writes, and only a new file; the other subcommands only print.

**How to run.** Write-up check:

```bash
~/Downloads/python_venv/.venv-3.14/bin/python -I -B compare_text_versions.py compare OLD NEW --expect-lines 168 --insert-only 1-30 --identical 62-168 --numbers-kept 32-60 --mathtext
```

Word uses:

```bash
~/Downloads/python_venv/.venv-3.14/bin/python -I -B compare_text_versions.py concordance FILE --words baseline,reference --lines 1-60 --around 8
```

Corrections onto a new copy:

```bash
~/Downloads/python_venv/.venv-3.14/bin/python -I -B compare_text_versions.py replace OLD NEW --pairs PAIRS.json
```

### `test_compare_text_versions.py`

**What it does.** 23 unit tests on short made-up lines (simulated text, not project data).

**Reads and writes.** Nothing outside a temporary folder: the tests of `replace` write there, and the folder is deleted at their end.

**How to run:**

```bash
~/Downloads/python_venv/.venv-3.14/bin/python -I -B test_compare_text_versions.py
```

## Notes

- The insertion check works on tokens: words, and single punctuation characters. A parenthesis inserted after a word that is followed by a comma is an insertion. A changed or dropped comma is not.
- The number check compares multisets per line. A number moved within its line passes, while a changed sign or digit does not. It cannot tell whether a number still refers to the same thing.
- The mathtext parser is matplotlib's, not KaTeX or MathJax. A span it accepts may still render differently in another renderer.
