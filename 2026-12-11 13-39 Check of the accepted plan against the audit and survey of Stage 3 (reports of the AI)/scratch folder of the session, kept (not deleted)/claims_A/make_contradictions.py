"""Writes the contradictions table (lines 1 to 168 of D against all of D). Scratch, one use."""
import sys
from pathlib import Path
rows = [
("A-X01", 21, r'''Gate 1 (`G1-22`) sets both `k_max` and the copy-scaling rule `N_total >= 10 * m - 1`''',
 196, r'''`(2)` **(Recommended)** pre-register a small set of primary tests `m_primary` at Gate 1 (for example, one pooled test per family at the primary horizon) and apply `N_total >= 10 * m_primary - 1`''',
 "Line 21 names one copy-scaling rule, N_total >= 10m - 1 over the m gate tests; line 196 (also lines 356 and 781) offers three options for G1-22, recommends N_total >= 10 m_primary - 1 over pre-registered primary tests only, and option (3) keeps 2,200 fixed copies."),
("A-X02", 33, r'''or buy in November 2010 and sell in December 2015''',
 64, r'''holding horizon `h` (between `1` month and `60` months)''',
 "Line 33 gives buy 2010-11 and sell 2015-12 as an example inside the 1-to-60-month range; line 64 bounds h at 60 months; by month arithmetic 2015-12 minus 2010-11 is 61 months (to be recounted by the main conversation)."),
("A-X03", 61, r'''Any covering measure whose period ends after `c` is masked as missing with `missing_reason = period_ends_after_cutoff` inside that cutoff's view only''',
 806, r'''any Tier 1 training input under cutoff `c` with `input_period_end > c` (under `G1-13` Option 1)''',
 "Under G1-13 Option 1, line 61 keeps such a Tier 1 input in the cutoff view as a missing value with missing_reason = period_ends_after_cutoff, while line 806 says the gated loader refuses it; D does not say whether masking and refusal are meant as one behaviour."),
]
out = ["id\tline_1\tquote_1\tline_2\tquote_2\twhat_differs"]
for r in rows:
    fields = [r[0], str(r[1]), r[2], str(r[3]), r[4], r[5]]
    for f in fields:
        assert "\t" not in f and "\n" not in f
    out.append("\t".join(fields))
Path(sys.argv[1]).write_text("\n".join(out) + "\n", encoding="utf-8")
print("rows", len(rows))
