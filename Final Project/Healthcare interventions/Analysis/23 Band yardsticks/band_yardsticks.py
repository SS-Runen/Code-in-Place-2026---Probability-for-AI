"""What the training copies offer for setting the bands, and the twelve differences stated without a band (2026-11-20).

Asked by the student (decision record, entries 123 and 124). A band says how large a difference between the lever
group and the control group must be before it is called "lower" or "higher" instead of "about the same". This script
calculates, on the training copies, numbers a band could be tied to. It sets no band and changes no result.

Parts:
    1. Level and spread. For each outcome, on the rows its adopted comparison uses and with the same weights, all
       study groups together (the lever column is not read for these numbers): the average and the spread between
       people (standard deviation, here the square root of the weighted average squared distance from the average).
       Then what three rules would give as a band: FRACTION_OF_SPREAD of the spread, FRACTION_OF_LEVEL of the
       average, and for yes-or-no outcomes the change of the share that equals Cohen's h = H, where
           h = 2 asin(sqrt(share after)) - 2 asin(sqrt(share before))        (shares as fractions)
       This is the rule Healthy People 2030 uses for targets in percentage points.
    2. What the locked test set can tell apart. Standard error expected for the test difference = TEST_SE_FACTOR x
       the training standard error (size rule checked in folder 15, part 1). Beside it: the present band in such
       standard errors, the chance that the test difference falls inside the band if the true difference is zero
       (normal curve), half the width of the 95 percent range of the test difference, and the smallest true
       difference that would come out beyond 1.96 test standard errors four times in five.
    3. Who was reached. Illinois: share of the eligible, among the rows used, who completed the first step of the
       programme (a column of the same file; no two files are linked). Oregon: by how many points being drawn
       raised the share ever on Medicaid, among the rows used, combined within household size as the outcomes are.
       The present band divided by that share is the band per person reached.
    4. Yardsticks inside the data. (a) The gap in each outcome between men and women and between the oldest and
       the youngest age group, all study groups together. (b) Illinois control group: how far its average moved from
       one year to the next. (c) By how many points the share with high blood pressure (130/80 rule) would change
       if every systolic value were lower by SHIFTS mm Hg, with the diastolic value lower by half as much or left
       as it is; arithmetic on the values, not an effect of anything. Below it: how many values lie exactly on the
       two cut-offs, and how many diastolic values are even numbers or end in 0 (a sign of rounding by the person
       who measured).
    5. The twelve differences without a band: in the outcome's units with the 95 percent range, in standard errors,
       in spreads between people, as percent of the control group's level, and per person reached (the difference
       divided by the share reached, which assumes that the offer changes an outcome only through being reached).
       Last columns: where the whole 95 percent range lies against the present band, and whether it holds zero.
    6. The category of each training difference under the present band and under the three rules of part 1.

The differences and their standard errors come from adopted_jobs.py of folder 22: the same functions and the same
seeds as the reference results. Training copies only, through health_data; no test copy is read. No new random numbers.
Writes "Band yardsticks from the data.md" beside this file (replacing the earlier one).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "22 Replication check"))
import adopted_jobs as aj   # also puts the pipeline folder and the two method folders on the import path
import numpy as np
import pandas as pd
from scipy.stats import norm

import chance_check as cc
import health_data as hd

ILL, ORE = "illinois_wellness", "oregon_health_insurance"
YES_NO = (2, 4, 5, 6, 8, 10, 11, 12)
TEST_SE_FACTOR = 2.0                      # a test set with one quarter of the units: folder 15, part 1, and the last lines of part A in folder 13
Z95, Z80 = float(norm.ppf(0.975)), float(norm.ppf(0.8))
FRACTION_OF_SPREAD, FRACTION_OF_LEVEL, H = 0.1, 0.1, 0.1
SHIFTS = (2.0, 5.0)                       # mm Hg
UNIT = {1: "mm Hg", 2: "points", 3: "dollars a month", 4: "points", 5: "points", 6: "points", 7: "mm Hg", 8: "points", 9: "dollars a year", 10: "points", 11: "points", 12: "points"}
# Illinois: what the earlier and the later column cover (from the labels of the columns)
WINDOWS = {3: "7/15 to 7/16, then 8/16 to 7/17; dollars a month", 4: "7/15 to 7/16 (13 months), then 8/16 to 7/17 (12 months)",
           5: "10/15 to 7/16 (10 months), then 8/16 to 7/17 (12 months)", 6: "survey of 2016, then survey of 2017"}


def wavg(y, w) -> float:
    """Weighted average. Pure."""
    return float((w * y).sum() / w.sum())


def wsd(y, w) -> float:
    """Spread between people: square root of the weighted average squared distance from the weighted average. Pure."""
    m = wavg(y, w)
    return math.sqrt(float((w * (y - m) ** 2).sum() / w.sum()))


def h_change(share: float, h: float) -> tuple[float, float]:
    """Points by which a share (in percent) falls, and rises, for a change of Cohen's h of the given size. Pure."""
    a = math.asin(math.sqrt(share / 100.0))
    down = 100.0 * math.sin(max(a - h / 2.0, 0.0)) ** 2
    up = 100.0 * math.sin(min(a + h / 2.0, math.pi / 2.0)) ** 2
    return share - down, up - share


def category(d: float, band_down: float, band_up: float) -> str:
    """The student's three categories; the edges of the band count as inside. Pure."""
    return "lower" if d < -band_down else ("higher" if d > band_up else "same")


def illinois_tables() -> dict[int, pd.DataFrame]:
    """Rows 1 to 6: one line per person the adopted comparison uses.

    Columns: y later value, x earlier value (NaN where the comparison uses none), w weight, g lever (1 eligible,
    0 control), male, old (50 and over), young (under 37), reached (completed the first step of the programme: the
    health risk assessment of 2016; the biometrics file does not hold that column, so for rows 1 and 2 it is the
    screening of 2016, which came before the assessment), and for the biometrics file sys, dia (2017) and
    sys_next, high_next (2018). Same row rule as chance_check.build_jobs (rows 1, 2) and
    illinois_revisions.adjusted_jobs (rows 3 to 6).
    """
    bio = hd.load_training(ILL, "biometrics.csv")
    claims = hd.load_training(ILL, "claims.csv")
    surv = hd.load_training(ILL, "online_surveys.csv")
    spec = {1: (bio, "systolic_2017", None, None, "completed_screening_nomiss_2016"), 2: (bio, "high_bp_2017", None, None, "completed_screening_nomiss_2016"),
            3: (claims, "spend_0816_0717", "spend_0715_0716", "covg_0816_0717", "hra_c_yr1"), 4: (claims, "nonzero_spend_0816_0717", "nonzero_spend_0715_0716", None, "hra_c_yr1"),
            5: (claims, "pcp_any_visits_0816_0717", "pcp_any_visits_1015_0716", None, "hra_c_yr1"), 6: (surv, "cursmk_0717", "cursmk_0716", None, "hra_c_yr1")}
    out = {}
    for row, (t, ycol, xcol, wcol, reach) in spec.items():
        y = cc.yes_no(t[ycol]) if row in YES_NO else t[ycol].astype("float64")
        nothing = pd.Series(np.nan, index=t.index)
        x = (cc.yes_no(t[xcol]) if row in YES_NO else t[xcol].astype("float64")) if xcol else nothing
        w = t[wcol].astype("float64") if wcol else pd.Series(1.0, index=t.index)
        keep = y.notna() & w.notna() & (x.notna() if xcol else True)
        is_bio = "systolic_2017" in t.columns
        d = pd.DataFrame({"y": y, "x": x, "w": w, "g": t.treat, "male": t.male.astype("float64"), "old": (t.age50 == 1).astype("float64"),
                          "young": ((t.age50 == 0) & (t.age37_49 == 0)).astype("float64"), "reached": t[reach].astype("float64"),
                          "sys": t.systolic_2017.astype("float64") if is_bio else nothing, "dia": t.diastolic_2017.astype("float64") if is_bio else nothing,
                          "sys_next": t.systolic_2018.astype("float64") if is_bio else nothing, "high_next": cc.yes_no(t.high_bp_2018) if is_bio else nothing})
        out[row] = d[keep].reset_index(drop=True)
    return out


def oregon_tables() -> dict[int, pd.DataFrame]:
    """Rows 7 to 12: one line per person the adopted comparison uses (same row rule as chance_check.build_jobs, and
    without the household sizes of adopted_jobs.EXCLUDED_HOUSEHOLD_SIZES: three names on the list, student, entry 138).

    Columns as for Illinois (x is NaN), and: household, size (names on the lottery list), sys and dia. old is 50 and
    over, young is 19 to 34 (age at the interview). male comes from the lottery list (female_list).
    reached = ever on Medicaid until the interview (state records, ohp_all_ever_inperson).
    """
    inp = cc.oregon_table()
    listed = hd.load_training(ORE, "oregonhie_descriptive_vars.csv")[["person_id", "female_list"]]
    ever = hd.load_training(ORE, "oregonhie_stateprograms_vars.csv")[["person_id", "ohp_all_ever_inperson"]]
    inp = inp.merge(listed, on="person_id", how="left", validate="one_to_one").merge(ever, on="person_id", how="left", validate="one_to_one")
    spec = {7: "bp_sar_inp", 8: "high_bp", 9: "tot_med_spend_other_inp", 10: "any_oop_spending_inp", 11: "needmet_med_inp", 12: "chl_chk_inp"}
    age = inp.age_inp.astype("float64")
    out = {}
    for row, col in spec.items():
        y = cc.yes_no(inp[col]) if row in YES_NO else inp[col].astype("float64")
        w = inp.weight_total_inp.astype("float64")
        keep = y.notna() & w.notna() & ~inp.numhh_list.isin(aj.EXCLUDED_HOUSEHOLD_SIZES)
        d = pd.DataFrame({"y": y, "x": np.nan, "w": w, "g": inp.treatment, "male": 1.0 - inp.female_list.astype("float64"), "old": (age >= 50).astype("float64"),
                          "young": ((age >= 19) & (age <= 34)).astype("float64"), "reached": inp.ohp_all_ever_inperson.astype("float64"),
                          "household": inp.household_id, "size": inp.numhh_list, "sys": inp.bp_sar_inp.astype("float64"), "dia": inp.bp_dar_inp.astype("float64")})
        out[row] = d[keep].reset_index(drop=True)
    return out


def same_rows(table: pd.DataFrame, job: dict) -> bool:
    """True if the person table holds the rows of the adopted job: same number of persons, same sum of weights, same sum of weight x value. Pure."""
    if job["kind"] == "cells":   # a cell is (S1, W1, S0, W0): per unit the sum of weight x value and the sum of weights
        sw = sum(float(c[1].sum() + c[3].sum()) for c in job["data"])
        swy = sum(float(c[0].sum() + c[2].sum()) for c in job["data"])
    else:                        # {group: (later values, earlier values, weights)}
        sw = sum(float(job["data"][g][2].sum()) for g in (1, 0))
        swy = sum(float((job["data"][g][2] * job["data"][g][0]).sum()) for g in (1, 0))
    return len(table) == sum(job["persons"]) and math.isclose(float(table.w.sum()), sw, rel_tol=1e-9) and math.isclose(float((table.w * table.y).sum()), swy, rel_tol=1e-9)


def take_up(row: int, t: pd.DataFrame) -> tuple[float, float, float, int]:
    """(share reached in the lever group, in the control group, their difference, lever-group rows without a value), shares in percent.

    Weights as in the comparison. A row without a value counts as not reached (the Illinois control group was not
    offered the programme and has no value). Oregon: the difference is combined within household size as the
    outcomes are; the two shares beside it are plain weighted shares.
    """
    r = 100.0 * t.reached.fillna(0.0)
    a, b = t.g == 1, t.g == 0
    lever, control = wavg(r[a], t.w[a]), wavg(r[b], t.w[b])
    without = int(t.reached[a].isna().sum())
    if row >= 7:
        cells = [cc.cell(r[t["size"] == s], t.w[t["size"] == s], t.g[t["size"] == s], t.household[t["size"] == s]) for s in sorted(t["size"].unique())]
        return lever, control, float(cc.combined(cells, None)), without
    return lever, control, lever - control, without


def gap(t: pd.DataFrame, a: pd.Series, b: pd.Series) -> tuple[float, int, int]:
    """Weighted average of y in the rows a minus that in the rows b, and the number of rows in each. Pure."""
    return wavg(t.y[a], t.w[a]) - wavg(t.y[b], t.w[b]), int(a.sum()), int(b.sum())


def high_share(sys: pd.Series, dia: pd.Series, w: pd.Series, lower_sys: float, lower_dia: float) -> float:
    """Share (percent) with systolic >= 130 or diastolic >= 80 after every value is lowered by the given amounts. Pure."""
    return wavg(100.0 * ((sys - lower_sys >= 130) | (dia - lower_dia >= 80)).astype("float64"), w)


def f(x: float, digits: int = 2) -> str:
    """A number with a fixed count of decimals. Pure."""
    return f"{x:.{digits}f}"


def main() -> None:
    ref = {job["row"]: {"job": job, "label": job["label"], "d": aj.difference(job), "se": float(aj.redraws(job).std(ddof=1))} for job in aj.jobs()}
    tables = {**illinois_tables(), **oregon_tables()}
    rows = sorted(ref)

    print("=== 1 level and spread, all study groups together, and what three rules would give as a band")
    print("row | outcome | unit | rows used | same rows as the adopted comparison | average | spread between people | present band | present band in spreads | present band as percent of the average"
          f" | {FRACTION_OF_SPREAD} of the spread | {FRACTION_OF_LEVEL} of the average | yes-or-no: {FRACTION_OF_LEVEL} of the share that says no | yes-or-no: change of the share for Cohen's h of {H}, downward | upward")
    rule = {}
    for row in rows:
        t, band = tables[row], cc.BAND[row]
        avg, sd = wavg(t.y, t.w), wsd(t.y, t.w)
        down, up = h_change(avg, H) if row in YES_NO else (float("nan"), float("nan"))
        rule[row] = {"avg": avg, "sd": sd, "spread": FRACTION_OF_SPREAD * sd, "level": FRACTION_OF_LEVEL * avg, "h_down": down, "h_up": up}
        print(row, "|", ref[row]["label"], "|", UNIT[row], "|", len(t), "|", same_rows(t, ref[row]["job"]), "|", f(avg), "|", f(sd), "|", band, "|", f(band / sd, 3), "|", f(100 * band / avg, 1),
              "|", f(rule[row]["spread"]), "|", f(rule[row]["level"]), "|", f(FRACTION_OF_LEVEL * (100 - avg)) if row in YES_NO else "not a share", "|", f(down) if row in YES_NO else "not a share", "|", f(up) if row in YES_NO else "not a share")

    print("=== 2 what the locked test set can tell apart (standard error of the test difference taken as", TEST_SE_FACTOR, "x the training one)")
    print("row | outcome | training standard error | expected test standard error | present band in test standard errors | chance that the test difference is inside the band if the true difference is zero, percent"
          " | half the width of the 95 percent range of the test difference | is that half width smaller than the band | smallest true difference beyond 1.96 test standard errors four times in five")
    test = {}
    for row in rows:
        band, se_test = cc.BAND[row], TEST_SE_FACTOR * ref[row]["se"]
        inside = 100 * float(norm.cdf(band / se_test) - norm.cdf(-band / se_test))
        test[row] = {"se": se_test, "band_in_se": band / se_test, "inside": inside, "detect": (Z95 + Z80) * se_test}
        print(row, "|", ref[row]["label"], "|", f(ref[row]["se"], 3), "|", f(se_test, 3), "|", f(band / se_test), "|", f(inside, 1), "|", f(Z95 * se_test), "|", "yes" if Z95 * se_test < band else "no", "|", f(test[row]["detect"]))

    print("=== 3 who was reached, among the rows used, and the present band per person reached")
    print("row | outcome | what counts as reached | lever group reached, percent | control group reached, percent | difference, points | lever-group rows without a value | present band | present band per person reached")
    reach = {}
    for row in rows:
        lever, control, diff, without = take_up(row, tables[row])
        reach[row] = diff
        what = "ever on Medicaid until the interview" if row >= 7 else ("completed the 2016 screening" if row <= 2 else "completed the 2016 health risk assessment")
        print(row, "|", ref[row]["label"], "|", what, "|", f(lever, 1), "|", f(control, 1), "|", f(diff, 2), "|", without, "|", cc.BAND[row], "|", f(cc.BAND[row] / (diff / 100)))

    print("=== 4a gaps between known groups, all study groups together (weights as in the comparison)")
    print("row | outcome | men minus women | rows men | rows women | oldest minus youngest age group | rows oldest | rows youngest | present band as percent of the gap between men and women | of the gap between the age groups")
    for row in rows:
        t = tables[row]
        g_sex, n_m, n_f = gap(t, t.male == 1, t.male == 0)
        g_age, n_o, n_y = gap(t, t.old == 1, t.young == 1)
        print(row, "|", ref[row]["label"], "|", f(g_sex), "|", n_m, "|", n_f, "|", f(g_age), "|", n_o, "|", n_y, "|", f(100 * cc.BAND[row] / abs(g_sex), 0), "|", f(100 * cc.BAND[row] / abs(g_age), 0))
    print("age groups | Illinois: 50 and over against under 37 (columns of the assignment strata) | Oregon: 50 and over against 19 to 34 (age at the interview)")

    print("=== 4b Illinois control group: movement from one year to the next (rows used, weights as in the comparison)")
    print("row | outcome | what the two columns cover | control rows | earlier | later | later minus earlier | yes-or-no: share of control rows whose answer changed, percent")
    for row in (3, 4, 5, 6):
        c = tables[row][tables[row].g == 0]
        earlier, later = wavg(c.x, c.w), wavg(c.y, c.w)
        changed = f(100 * wavg((c.y != c.x).astype("float64"), c.w), 1) if row in YES_NO else "not a share"
        print(row, "|", ref[row]["label"], "|", WINDOWS[row], "|", len(c), "|", f(earlier), "|", f(later), "|", f(later - earlier), "|", changed)
    b = tables[1]
    c = b[(b.g == 0) & b.sys_next.notna()]
    change = c.sys_next - c.sys
    print("1 | Illinois systolic blood pressure, mm Hg | screening of 2017, then screening of 2018; control rows with both |", len(c), "|", f(float(c.sys.mean())), "|", f(float(c.sys_next.mean())), "|", f(float(change.mean())),
          "| spread of the change within a person", f(float(change.std(ddof=0))))
    b = tables[2]
    c = b[(b.g == 0) & b.high_next.notna()]
    print("2 | Illinois high blood pressure, points | screening of 2017, then screening of 2018; control rows with both |", len(c), "|", f(float(c.y.mean())), "|", f(float(c.high_next.mean())), "|", f(float((c.high_next - c.y).mean())),
          "|", f(100 * float((c.high_next != c.y).mean()), 1))

    print("=== 4c arithmetic: change of the share with high blood pressure (130/80 rule) if every value were lower, all study groups together")
    print("study | rows | share now, percent | systolic lower by, mm Hg | diastolic lower by, mm Hg | share then, percent | change, points")
    for study, t in (("Illinois", tables[2]), ("Oregon", tables[8])):
        now = high_share(t.sys, t.dia, t.w, 0.0, 0.0)
        for s in SHIFTS:
            for part in (0.5, 0.0):
                then = high_share(t.sys, t.dia, t.w, s, part * s)
                print(study, "|", len(t), "|", f(now), "|", s, "|", part * s, "|", f(then), "|", f(then - now))
    print("share now equal to the average of the outcome column | Illinois", math.isclose(high_share(tables[2].sys, tables[2].dia, tables[2].w, 0, 0), rule[2]["avg"], rel_tol=1e-12),
          "| Oregon", math.isclose(high_share(tables[8].sys, tables[8].dia, tables[8].w, 0, 0), rule[8]["avg"], rel_tol=1e-12))
    print("values at the two cut-offs | study | rows | diastolic exactly 80, percent | systolic exactly 130, percent | diastolic values that are even numbers, percent | diastolic values that end in 0, percent | high only through the diastolic value, percent")
    for study, t in (("Illinois", tables[2]), ("Oregon", tables[8])):
        share = lambda flag: f(wavg(100.0 * flag.astype("float64"), t.w), 1)
        print("values at the two cut-offs |", study, "|", len(t), "|", share(t.dia == 80), "|", share(t.sys == 130), "|", share(t.dia % 2 == 0), "|", share(t.dia % 10 == 0), "|", share((t.sys < 130) & (t.dia >= 80)))

    print("=== 5 the twelve training differences stated without a band, and the whole 95 percent range against the present band")
    print("row | outcome | difference | standard error | 95 percent range | difference in standard errors | difference in spreads between people | control group's level | difference as percent of that level"
          " | difference per person reached | present band | the 95 percent range against the band | zero inside the range")
    for row in rows:
        t, d, se, band = tables[row], ref[row]["d"], ref[row]["se"], cc.BAND[row]
        lo, hi = d - Z95 * se, d + Z95 * se
        control = wavg(t.y[t.g == 0], t.w[t.g == 0])
        where = "inside the band" if (lo >= -band and hi <= band) else ("beyond the band" if (hi < -band or lo > band) else "crosses an edge of the band")
        print(row, "|", ref[row]["label"], "|", f(d, 3), "|", f(se, 3), "|", f(lo), "to", f(hi), "|", f(d / se), "|", f(d / rule[row]["sd"], 3), "|", f(control), "|", f(100 * d / control, 1),
              "|", f(d / (reach[row] / 100)), "|", band, "|", where, "|", "yes" if lo <= 0 <= hi else "no")

    print("=== 6 category of each training difference under the present band and under the three rules")
    print("row | outcome | difference | present band: category | band", FRACTION_OF_SPREAD, "of the spread: category | band", FRACTION_OF_LEVEL, "of the average: category | yes-or-no, band by Cohen's h of", H, ": category")
    L = ["# Band yardsticks from the data", "",
         "Made by `band_yardsticks.py` on the training copies; no test copy was read. It sets no band. \"Spread\" is the standard deviation between people, all study groups together. "
         "The test standard error is taken as twice the training one. \"Per person reached\" is the band divided by the share of the lever group that was reached beyond the control group.", "",
         "| # | Outcome | Present band | Average | Spread | 0.1 of the spread | 0.1 of the average | Share change for Cohen's h of 0.1 (down / up) | Present band in test standard errors | Present band per person reached |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for row in rows:
        d, band, r = ref[row]["d"], cc.BAND[row], rule[row]
        by_h = category(d, r["h_down"], r["h_up"]) if row in YES_NO else "not a share"
        print(row, "|", ref[row]["label"], "|", f(d, 3), "|", band, ":", category(d, band, band), "|", f(r["spread"]), ":", category(d, r["spread"], r["spread"]), "|", f(r["level"]), ":", category(d, r["level"], r["level"]),
              "|", (f(r["h_down"]) + " down, " + f(r["h_up"]) + " up : " + by_h) if row in YES_NO else by_h)
        h_text = f"{r['h_down']:.2f} / {r['h_up']:.2f}" if row in YES_NO else "not a share"
        L.append(f"| {row} | {ref[row]['label']} | {band:g} | {r['avg']:.2f} | {r['sd']:.2f} | {r['spread']:.2f} | {r['level']:.2f} | {h_text} | {test[row]['band_in_se']:.2f} | {band / (reach[row] / 100):.2f} |")
    (HERE / "Band yardsticks from the data.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
