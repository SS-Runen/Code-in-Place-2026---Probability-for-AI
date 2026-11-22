"""Illinois rows 3 to 6: how far apart were the two study groups BEFORE the programme, in standard errors? (2026-11-21)

Ordered by the student (decision record, entry 152), from the list the AI had offered in entry 151. Not part of the
analysis pipeline: this script imports the pipeline's functions and changes nothing there.

Why: the programme cannot have changed a value that was measured before it began. A difference between the lever
group and the control group in such a value is therefore not an effect of the offer. It shows how large a difference
can be without any effect, for the same people, the same kind of outcome and the same calculation of the standard
error. Four outcomes of the Illinois study have a value from before the programme in their file: the "earlier value"
that the adopted comparison of rows 3 to 6 adjusts for. Rows 1 and 2 have none (the 2016 screening was offered to the
lever group only), and the six Oregon outcomes have none in the interview file.

Two versions, both a plain difference of two averages (lever group minus control group):
    A  "rows the method uses"       the persons of the adopted comparison (they have the earlier AND the later value),
                                    with the weights of the adopted comparison (row 3: months of coverage in the later
                                    period). These are the earlier averages inside the adopted results: A's difference
                                    times the slope is what the adjustment removes.
                                    Who has a later value may itself depend on the offer (for row 6: who answered the
                                    survey of 2017), so A is not guaranteed to be chance alone.
    B  "every person with an        every person of the training copy whose file holds the earlier value, whether or not
        earlier value"              a later value exists. Row 3 is weighted by the months of coverage in the EARLIER
                                    period (column covg_0715_0716; a gap-fill by the AI, by analogy with the student's
                                    decision for row 3). An earlier value that was recorded before the groups were
                                    drawn differs between the groups by chance alone. The study's paper on disk
                                    (Jones, Molitor and Reif, 2019; read by the AI for these dates only) says that
                                    employees were assigned to the groups after they had completed the online
                                    baseline survey of July 2016, and that the programme began in August 2016. The
                                    claims columns run to 7/16.
Standard error: as in the pipeline, 2,000 seeded redraws, each study group redrawn from itself with replacement
(chance_check.redraw), and the standard deviation of the 2,000 redrawn differences. "Chance" is the chance, if the
true difference is zero, of a difference at least this far from zero, from the normal curve.
Part 2 sets the later differences of the same rows beside them: plain and adjusted, with the project's own seeds
(the numbers of folder 18 and of the reference results).

Reads the training copies of the Illinois study only, through health_data. No test copy is read. Prints group
summaries only. Seeded: a rerun gives the same numbers. Memory: redraws in batches of 100 (chance_check).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import pipeline_access as pa   # puts the pipeline's folders on the import path; writes nothing
import adopted_jobs as aj
import pandas as pd

import chance_check as cc
import health_data as hd
import illinois_revisions as ir

ILL = "illinois_wellness"
PURPOSE = "baselines 2026-11-21, before-programme difference"
# row -> (file, column of the earlier value, weight column for version B or None, yes-or-no outcome, what the column covers)
EARLIER = {3: ("claims.csv", "spend_0715_0716", "covg_0715_0716", False, "7/15 to 7/16, dollars a month"),
           4: ("claims.csv", "nonzero_spend_0715_0716", None, True, "7/15 to 7/16"),
           5: ("claims.csv", "pcp_any_visits_1015_0716", None, True, "10/15 to 7/16"),
           6: ("online_surveys.csv", "cursmk_0716", None, True, "survey of 2016")}
RESULTS = []


def f(x: float, digits: int = 3) -> str:
    """A number with a fixed count of decimals. Pure."""
    return f"{x:.{digits}f}"


def report(ok: bool, test: str, claim: str, numbers: str) -> None:
    RESULTS.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'} | {test} | {claim} | {numbers}", flush=True)


def chance_at_least(z: float) -> float:
    """The chance that a standard normal value lies at least |z| from zero. Pure."""
    return math.erfc(abs(z) / math.sqrt(2.0))


def summary(cells: list, purpose: str) -> dict:
    """Averages, difference, standard error (2,000 seeded redraws) of one comparison given as cells of chance_check."""
    s1, w1, s0, w0 = cells[0]
    difference = float(cc.combined(cells, None))
    se = float(cc.redraw(cells, purpose).std(ddof=1))
    return {"persons": (len(s1), len(s0)), "lever": float(s1.sum() / w1.sum()), "control": float(s0.sum() / w0.sum()), "difference": difference, "se": se, "z": difference / se}


def main() -> int:
    labels = {r["row"]: (r["outcome"], r["unit"]) for r in pa.reference_rows()}
    jobs = {job["row"]: job for job in aj.jobs()}
    tables = {name: hd.load_training(ILL, name) for name in ("claims.csv", "online_surveys.csv")}

    print("=== 1 differences before the programme, lever group minus control group, in standard errors")
    print("row | outcome | unit | earlier value: column, what it covers | version | persons: lever group, control group | earlier average, lever group | control group | difference | its standard error, 2000 redraws | difference in standard errors | chance, if the true difference is zero, of a difference at least this far from zero, percent")
    found = {}
    for row, (name, col, wcol, yes_no, covers) in EARLIER.items():
        groups = jobs[row]["data"]   # {group: (later values, earlier values, weights)} on the rows the method uses
        a = summary([(groups[1][2] * groups[1][1], groups[1][2], groups[0][2] * groups[0][1], groups[0][2])], f"{PURPOSE}, row {row}, rows the method uses")
        t = tables[name]
        v = cc.yes_no(t[col]) if yes_no else t[col].astype("float64")
        w = t[wcol].astype("float64") if wcol else pd.Series(1.0, index=t.index)
        keep = v.notna() & w.notna()
        b = summary([cc.cell(v[keep], w[keep], t.treat[keep], None)], f"{PURPOSE}, row {row}, every person with an earlier value")
        found[row] = {"A": a, "B": b, "all": (int((t.treat == 1).sum()), int((t.treat == 0).sum()))}
        for version, r, weights in (("A rows the method uses", a, "weights of the adopted comparison" if row == 3 else "no weights"), ("B every person with an earlier value", b, f"weighted by {wcol}" if wcol else "no weights")):
            print(row, "|", labels[row][0], "|", labels[row][1], "|", col + ",", covers, "|", version + ",", weights, "|", r["persons"][0], r["persons"][1], "|", f(r["lever"]), "|", f(r["control"]), "|", f(r["difference"]), "|", f(r["se"]), "|",
                  f(r["z"], 2), "|", f(100 * chance_at_least(r["z"]), 1))
    print("row | outcome | persons of the training copy: lever group, control group | with an earlier value (version B), percent of the lever group | of the control group")
    for row in EARLIER:
        n1, n0 = found[row]["all"]
        b = found[row]["B"]["persons"]
        print(row, "|", labels[row][0], "|", n1, n0, "|", f(100 * b[0] / n1, 1), "|", f(100 * b[1] / n0, 1))

    print("=== 2 beside them: the differences AFTER the programme began, same rows as version A (the project's own seeds: the numbers of folder 18 and of the reference results)")
    print("row | outcome | plain difference of the later averages | its standard error | in standard errors | slope on the earlier value | adjusted difference (the adopted result) | its standard error | in standard errors")
    later = {}
    for row in EARLIER:
        plain, adjusted = ir.differences(jobs[row]["data"], None)
        rp, ra = ir.redraw_both(jobs[row]["data"], row)
        later[row] = {"plain": float(plain), "adjusted": float(adjusted), "se plain": float(rp.std(ddof=1)), "se adjusted": float(ra.std(ddof=1)), "slope": aj.slope(jobs[row])}
        x = later[row]
        print(row, "|", labels[row][0], "|", f(x["plain"]), "|", f(x["se plain"]), "|", f(x["plain"] / x["se plain"], 2), "|", f(x["slope"], 4), "|", f(x["adjusted"]), "|", f(x["se adjusted"]), "|", f(x["adjusted"] / x["se adjusted"], 2))

    print("=== 3 checks")
    saved = {}
    for text in pa.section(pa.saved_output("26 Which group gives which number", "which_group output.txt"), "=== 1 "):
        parts = [p.strip() for p in text.split("|")]
        if parts[0] in ("3", "4", "5", "6"):
            saved[int(parts[0])] = float(parts[2].split()[2]) - float(parts[3].split()[2])   # earlier average, lever group minus control group, each printed with 3 decimals
    worst = max(abs(found[row]["A"]["difference"] - saved[row]) for row in EARLIER)
    report(len(saved) == 4 and worst <= 0.00101, "B1", "version A's difference equals the difference of the earlier averages printed in the saved output of folder 26, part 1 (each printed with 3 decimals)", f"rows={len(saved)} largest difference={worst:.4f}")
    worst = max(abs(later[row]["plain"] - later[row]["slope"] * found[row]["A"]["difference"] - later[row]["adjusted"]) for row in EARLIER)
    report(worst < 1e-9, "B2", "plain later difference - slope x (version A's difference) = the adjusted difference", f"rows=4 largest difference={worst:.1e}")
    ref = {r["row"]: (r["d"], r["s"]) for r in pa.reference_rows()}
    equal = sum(f(later[row]["adjusted"], 6) == f(ref[row][0], 6) and f(later[row]["se adjusted"], 6) == f(ref[row][1], 6) for row in EARLIER)
    report(equal == 4, "B3", "the adjusted difference and its standard error of part 2 equal reference_results.csv to 6 decimals", f"rows equal={equal} of 4")
    counts = sum(found[row]["A"]["persons"] == jobs[row]["persons"] for row in EARLIER)
    report(counts == 4, "B4", "version A uses the persons of the adopted comparison", f"rows with equal counts={counts} of 4")

    L = ["# Illinois rows 3 to 6: the difference between the study groups before the programme", "",
         "Made by `before_programme.py` on 2026-11-21 on the training copies of the Illinois study. No test copy was read. Difference = lever group minus control group. Standard error: 2,000 seeded redraws, each study group from itself. Nothing here is a result of the project.", "",
         "The programme cannot have changed a value from before it began. Version A uses the persons of the adopted comparison (they also have the later value). Version B uses every person with an earlier value. \"Chance\" is the chance, if the true difference is zero, of a difference at least this far from zero (normal curve).", "",
         "| # | Outcome | Version | Persons: lever, control | Earlier average: lever, control | Difference | Standard error | In standard errors | Chance |", "|---|---|---|---|---|---|---|---|---|"]
    for row in EARLIER:
        for version in ("A", "B"):
            r = found[row][version]
            L.append(f"| {row} | {labels[row][0]} | {version} | {r['persons'][0]:,}, {r['persons'][1]:,} | {r['lever']:.3f}, {r['control']:.3f} | {r['difference']:+.3f} | {r['se']:.3f} | {r['z']:+.2f} | {100 * chance_at_least(r['z']):.1f}% |")
    L += ["", "## The later differences of the same rows, for comparison", "", "| # | Outcome | Plain later difference | In standard errors | Adjusted difference (adopted) | In standard errors |", "|---|---|---|---|---|---|"]
    for row in EARLIER:
        x = later[row]
        L.append(f"| {row} | {labels[row][0]} | {x['plain']:+.3f} | {x['plain'] / x['se plain']:+.2f} | {x['adjusted']:+.3f} | {x['adjusted'] / x['se adjusted']:+.2f} |")
    (HERE / "Before-programme differences.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    print(f"checks | total={len(RESULTS)} passed={sum(RESULTS)} failed={len(RESULTS) - sum(RESULTS)}")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
