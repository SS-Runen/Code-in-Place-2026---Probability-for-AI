"""Lists the measures that can be used to calculate or infer the effect of each lever, and counts what is available.

Reads: measures.py (the list and its sorting), the schema files, the build records, the unit tables and row maps
(tags only), and the training copies through health_data, in bounded chunks.

Computes
    1. that every listed column exists in its file;
    2. for every listed column, the number of training rows with a value;
    3. the sizes of the groups formed by the study, in the training copies and, from the tags, in the locked test sets;
    4. from group sizes alone, the smallest difference between two groups that would stand out from chance;
    5. for the RAND extract, whether the health measures change within a person from year to year;
    6. the number of listed measures per dataset and kind of outcome.

Does not compute: any value, average or share of an outcome column, in total or by group. No test copy is read,
and no file in "Data downloads" is read.

A count of filled cells can itself be a result: a follow-up answer exists only for people who came back. For the
columns named in measures.WITHHOLD the count is in effect an outcome count. The script computes it, because it must
know that the column is not empty, but writes "withheld" instead of the number and never prints it.

Writes: "Effectiveness measures by dataset.md" and "effectiveness_measures.csv" beside this script.
Prints: labels and numbers that map to the sections of that document.
"""
from __future__ import annotations

import csv
import math
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent.parent / "Data pipeline"))
sys.path.insert(0, str(HERE))
import pandas as pd

import health_data as hd
import measures as M

OUT_MD = HERE / "Effectiveness measures by dataset.md"
OUT_CSV = HERE / "effectiveness_measures.csv"
MAX_GROUPS = 500             # most distinct groups a design table may have
MAX_UNITS_READ = 1_000_000   # most lines read from one unit table or row map
# Whole-file group sizes of the Illinois study, from the manifest ("treat is 1 for 3,300 people and 0 for 1,534").
ILLINOIS_WHOLE = {1: 3300, 0: 1534}
FAMILIES = ("habit", "health", "cost", "access", "quality", "work")


# ------------------------------------------------------------------------------------------- pure helpers
def present_in_chunk(chunk: pd.DataFrame, columns: list[str]) -> dict[str, int]:
    """Cells with a value, per column. A number is present if it is not missing; a text is present if it is not empty. Pure."""
    out = {}
    for c in columns:
        s = chunk[c]
        if pd.api.types.is_numeric_dtype(s.dtype):
            out[c] = int(s.notna().sum())
        else:
            out[c] = int((s.notna() & (s.astype("str").str.strip() != "")).sum())
    return out


def dot_cells_in_chunk(chunk: pd.DataFrame, columns: list[str]) -> dict[str, int]:
    """Cells of text columns that hold only a dot, the sign some files use for 'no value'. They count as present. Pure."""
    out = {}
    for c in columns:
        s = chunk[c]
        if not pd.api.types.is_numeric_dtype(s.dtype):
            n = int((s.astype("str").str.strip() == ".").sum())
            if n:
                out[c] = n
    return out


def two_se_worst_case(n1: int, n2: int) -> float:
    """Twice the standard error of the difference of two shares when both shares are 50%, in percentage points. Pure.

    It is the largest value the standard error can take for these two group sizes. A difference smaller than
    this cannot be told from chance by these groups; a difference well above it can.
    """
    return 100.0 * 2.0 * math.sqrt(0.25 / n1 + 0.25 / n2)


def canon(value) -> str:
    """A group value as text without a trailing .0. Pure."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "missing"
    if isinstance(value, float) and value == int(value):
        return str(int(value))
    return str(value)


def md_cell(text) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def md_table(header: list[str], rows: list[list]) -> list[str]:
    """Markdown table lines. Pure."""
    return ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)] + ["| " + " | ".join(md_cell(x) for x in r) + " |" for r in rows]


# ------------------------------------------------------------------------------------------- reading (bounded)
def column_info(dataset: str, name: str) -> dict[str, str]:
    """Column name -> label in the file ('' if none), from the schema only."""
    sc = hd.schema(dataset, name)
    if "columns" in sc:
        return {c["name"]: c.get("label", "") for c in sc["columns"]}
    if "fields_first_last_from_1" in sc:
        return {n: "" for n, _, _ in sc["fields_first_last_from_1"]}
    return {n.strip().strip('"'): "" for n in sc["header_line"].split(",")}


def present_counts(dataset: str, name: str, columns: list[str]) -> tuple[dict[str, int], dict[str, int], int]:
    """Present cells per listed column, cells holding only a dot, and the number of rows, over the chunks of a training copy."""
    total: Counter = Counter()
    dots: Counter = Counter()
    rows = 0
    for chunk in hd.iter_training(dataset, name):
        total.update(present_in_chunk(chunk, columns))
        dots.update(dot_cells_in_chunk(chunk, columns))
        rows += len(chunk)
    return {c: total[c] for c in columns}, dict(dots), rows


def group_sizes(dataset: str, name: str, columns: list[str], keep=None) -> Counter:
    """Rows of a training copy per combination of the design columns. keep(chunk) may select rows by a non-outcome column."""
    out: Counter = Counter()
    for chunk in hd.iter_training(dataset, name):
        if keep is not None:
            chunk = chunk[keep(chunk)]
        for key, n in chunk.groupby(columns, dropna=False).size().items():
            key = key if isinstance(key, tuple) else (key,)
            out[tuple(canon(k) for k in key)] += int(n)
        if len(out) > MAX_GROUPS:
            raise SystemExit(f"STOP: more than {MAX_GROUPS} groups in {dataset}/{name} {columns}")
    return out


def tag_counts(path: Path, key_fields: list[str]) -> Counter:
    """Lines of a unit table or row map per combination of tag fields. Reads tags only, line by line."""
    out: Counter = Counter()
    with open(path, newline="", encoding="utf-8") as fh:
        for i, r in enumerate(csv.DictReader(fh)):
            if i >= MAX_UNITS_READ:
                raise SystemExit(f"STOP: more than {MAX_UNITS_READ} lines in {path}")
            out[tuple(r[k] for k in key_fields)] += 1
    return out


def distinct_within_person(dataset: str, name: str, person: str, columns: list[str]) -> tuple[int, dict[str, int]]:
    """Persons, and per column the number of persons with more than one distinct non-missing value over their rows.

    Memory: one first value and one flag per person and column.
    """
    first: dict = {}
    changed: dict = {c: set() for c in columns}
    for chunk in hd.iter_training(dataset, name):
        for row in chunk[[person] + columns].itertuples(index=False):
            pid = row[0]
            seen = first.setdefault(pid, {})
            for c, v in zip(columns, row[1:]):
                if isinstance(v, float) and math.isnan(v):
                    continue
                if c not in seen:
                    seen[c] = v
                elif seen[c] != v:
                    changed[c].add(pid)
    return len(first), {c: len(changed[c]) for c in columns}


# ------------------------------------------------------------------------------------------- 1 and 2: the list
measures = M.build_measures()
files = sorted({(d, f) for d, f, *_ in measures}, key=lambda x: (list(M.DATASETS).index(x[0]), x[1]))
rows_out: list[dict] = []
missing_columns: list[tuple] = []
file_rows: dict = {}
dot_cells: dict = {}
empty_columns: list[tuple] = []
unknown_withheld = [k for k in M.WITHHOLD if k not in {(d, f, c) for d, f, c, *_ in measures}]
if unknown_withheld:
    raise SystemExit(f"STOP: measures.WITHHOLD names a column that is not in the list: {unknown_withheld[0]}")
for dataset, name in files:
    info = column_info(dataset, name)
    mine = [x for x in measures if x[0] == dataset and x[1] == name]
    absent = [x[2] for x in mine if x[2] not in info]
    missing_columns += [(dataset, name, c) for c in absent]
    cols = [x[2] for x in mine if x[2] in info]
    counts, dots, nrows = present_counts(dataset, name, cols)
    dot_cells.update({(dataset, name, c): n for c, n in dots.items()})
    file_rows[(dataset, name)] = nrows
    for d, f, c, family, how, when, note in mine:
        if c in info:
            if counts[c] == 0:
                empty_columns.append((d, f, c))
            held = (d, f, c) in M.WITHHOLD
            rows_out.append({"dataset": d, "file": f, "column": c, "family": family, "how": how, "when": when,
                             "label_in_file": info[c], "note_by_ai": note, "training_rows": nrows, "present": "" if held else counts[c],
                             "present_withheld_because": M.WITHHOLD.get((d, f, c), ""), "cells_holding_only_a_dot": dots.get(c, 0)})
print("=== 1 list")
print("measures listed", len(measures), "found in the files", len(rows_out), "not found", len(missing_columns))
for x in missing_columns:
    print("NOT FOUND", *x)
if missing_columns:
    raise SystemExit("STOP: a listed column does not exist; correct measures.py")
print("listed text columns with cells that hold only a dot (counted as present)", sorted(dot_cells.items()))
print("counts withheld (see measures.WITHHOLD)", len(M.WITHHOLD))
empty = empty_columns
print("listed columns that are empty in the training copy", len(empty), empty)
if empty:
    raise SystemExit("STOP: a listed column has no value in the training copy; remove it from measures.py and say so there")
print("=== 2 measures per dataset and family (all, after the lever from record or test, after the lever reported or mixed, before the lever, timing unknown)")
map_rows = []
for dataset in M.DATASETS:
    mine = [r for r in rows_out if r["dataset"] == dataset]
    line = [dataset]
    for fam in FAMILIES:
        a = [r for r in mine if r["family"] == fam]
        hard = sum(r["when"] == "after" and r["how"] in ("record", "test") for r in a)
        soft = sum(r["when"] == "after" and r["how"] in ("reported", "mixed") for r in a)
        before = sum(r["when"] == "before" for r in a)
        unknown = sum(r["when"] == "unknown" for r in a)
        line.append((len(a), hard, soft, before, unknown))
    map_rows.append(line)
    print(dataset, {fam: v for fam, v in zip(FAMILIES, line[1:])})

# ------------------------------------------------------------------------------------------- 3: group sizes
print("=== 3 group sizes, training copies")
G: dict[str, Counter] = {}
G["uganda"] = group_sizes("uganda_hiv_retesting", "aim3trial_final.csv", ["studygroup"])
G["i2q"] = group_sizes("in_it_to_quit", "I2Q_Tables_Data.csv", ["treatment"])
G["cares6m"] = group_sizes("cares_philippines", "cares6m.combined4_preanalysis.csv", ["group3"])
G["cares6m_new_forms"] = group_sizes("cares_philippines", "cares6m.combined4_preanalysis.csv", ["group3"], keep=lambda c: c["old_new"] == "new")
G["cares1yr"] = group_sizes("cares_philippines", "cares1yr_preanalysis.csv", ["group3"])
illinois_files = ["participation.csv", "biometrics.csv", "claims.csv", "firm_admin.csv", "marathon.csv", "online_surveys.csv"]
for f in illinois_files:
    G[f"illinois {f}"] = group_sizes("illinois_wellness", f, ["treat"])
illinois_same_order_possible = len({tuple(sorted(G[f"illinois {f}"].items())) for f in illinois_files}) == 1
print("illinois: the six files have the same group sizes in their training rows", illinois_same_order_possible)
G["oregon_persons"] = group_sizes("oregon_health_insurance", "oregonhie_descriptive_vars.csv", ["treatment", "numhh_list"])
# In-person responders by lottery group and household size: the in-person file has no lottery column, so the
# two design columns come from the descriptive file by person_id (59,937 persons: three small dicts).
lottery: dict = {}
for chunk in hd.iter_training("oregon_health_insurance", "oregonhie_descriptive_vars.csv"):
    for pid, t, n in chunk[["person_id", "treatment", "numhh_list"]].itertuples(index=False):
        lottery[float(pid)] = (canon(float(t)), canon(float(n)))
resp: Counter = Counter()
unmatched = 0
for chunk in hd.iter_training("oregon_health_insurance", "oregonhie_inperson_vars.csv"):
    for pid, r in chunk[["person_id", "sample_resp_inp"]].itertuples(index=False):
        if r == 1:
            if float(pid) in lottery:
                resp[lottery[float(pid)]] += 1
            else:
                unmatched += 1
G["oregon_inperson_responders"] = resp
print("oregon: in-person responders without a row in the descriptive file", unmatched)
G["kenya"] = group_sizes("kenya_malaria_subsidy", "ACT_AllMain_FINAL_pub.csv", ["coartemprice", "rdt_any"])
G["rand_person_years"] = group_sizes("rand_hie_extract", "RandHIE.csv", ["coins"])
persons: dict = {}
for chunk in hd.iter_training("rand_hie_extract", "RandHIE.csv"):
    for z, c in chunk[["zper", "coins"]].itertuples(index=False):
        persons.setdefault(z, canon(float(c)))
G["rand_persons"] = Counter((v,) for v in persons.values())
G["nhanes"] = group_sizes("nhanes_2017_2018", "NHANES_2017_2018_MORT_2019_PUBLIC.dat", ["eligstat"])
for k, v in G.items():
    print(k, sorted(v.items()), "total", sum(v.values()))

print("=== 3 group sizes, locked test sets, from the tags (unit tables and row maps); no test copy read")
T: dict[str, Counter] = {}
units_dir, maps_dir = hd.SPLITS / "units", hd.SPLITS / "row_maps"
for key, dataset in (("uganda", "uganda_hiv_retesting"), ("i2q", "in_it_to_quit"), ("cares", "cares_philippines"), ("illinois", "illinois_wellness"),
                     ("oregon_households", "oregon_health_insurance"), ("kenya", "kenya_malaria_subsidy"), ("rand_family_groups", "rand_hie_extract"), ("nhanes", "nhanes_2017_2018")):
    T[key] = tag_counts(units_dir / f"{dataset}.units.csv", ["stratum", "split"])
T["oregon_persons"] = tag_counts(maps_dir / "oregon_health_insurance" / "oregonhie_descriptive_vars.csv.rows.csv", ["stratum", "split"])
T["cares6m_rows"] = tag_counts(maps_dir / "cares_philippines" / "cares6m.combined4_preanalysis.csv.rows.csv", ["stratum", "split"])
T["kenya_main_rows"] = tag_counts(maps_dir / "kenya_malaria_subsidy" / "ACT_AllMain_FINAL_pub.csv.rows.csv", ["stratum", "split"])
for k, v in T.items():
    print(k, sorted(v.items()))
ill_test = {f: {a: ILLINOIS_WHOLE[a] - G[f"illinois {f}"][(str(a),)] for a in (1, 0)} for f in illinois_files}
for f in illinois_files:
    print("illinois test rows by subtraction from the manifest's whole-file sizes", f, ill_test[f], "sum", sum(ill_test[f].values()),
          "test rows in the unit table", T["illinois"][("all rows", "test")])


def n_train(key: str, *group: str) -> int:
    return sum(n for g, n in G[key].items() if g[:len(group)] == tuple(group))


def n_test(key: str, stratum_prefix: str) -> int:
    return sum(n for (s, side), n in T[key].items() if side == "test" and s.startswith(stratum_prefix))


# ------------------------------------------------------------------------------------------- 4: what group sizes can show
print("=== 4 smallest difference that stands out from chance (2 x worst-case standard error), percentage points")
comparisons = [
    ("Uganda", "incentive against control", n_train("uganda", "2"), n_train("uganda", "1"), n_test("uganda", "studygroup=2"), n_test("uganda", "studygroup=1")),
    ("Uganda", "deposit against control", n_train("uganda", "3"), n_train("uganda", "1"), n_test("uganda", "studygroup=3"), n_test("uganda", "studygroup=1")),
    ("Uganda", "incentive against deposit", n_train("uganda", "2"), n_train("uganda", "3"), n_test("uganda", "studygroup=2"), n_test("uganda", "studygroup=3")),
    ("In It To Quit", "rewards only against usual care", n_train("i2q", "1"), n_train("i2q", "0"), n_test("i2q", "treatment=1"), n_test("i2q", "treatment=0")),
    ("In It To Quit", "all three incentive groups against usual care", n_train("i2q", "1") + n_train("i2q", "2") + n_train("i2q", "3"), n_train("i2q", "0"),
     n_test("i2q", "treatment=1") + n_test("i2q", "treatment=2") + n_test("i2q", "treatment=3"), n_test("i2q", "treatment=0")),
    ("In It To Quit", "two commitment groups against rewards only", n_train("i2q", "2") + n_train("i2q", "3"), n_train("i2q", "1"),
     n_test("i2q", "treatment=2") + n_test("i2q", "treatment=3"), n_test("i2q", "treatment=1")),
    ("CARES, 6 months", "offered CARES against control", n_train("cares6m", "1"), n_train("cares6m", "0"), n_test("cares6m_rows", "group3=1"), n_test("cares6m_rows", "group3=0")),
    ("CARES, 6 months", "cue cards against control", n_train("cares6m", "2"), n_train("cares6m", "0"), n_test("cares6m_rows", "group3=2"), n_test("cares6m_rows", "group3=0")),
    ("Illinois, claims file", "eligible against control", n_train("illinois claims.csv", "1"), n_train("illinois claims.csv", "0"), ill_test["claims.csv"][1], ill_test["claims.csv"][0]),
    ("Illinois, biometrics file", "eligible against control", n_train("illinois biometrics.csv", "1"), n_train("illinois biometrics.csv", "0"),
     ill_test["biometrics.csv"][1], ill_test["biometrics.csv"][0]),
    ("Oregon, all persons", "drawn against not drawn", n_train("oregon_persons", "1"), n_train("oregon_persons", "0"),
     n_test("oregon_persons", "treatment=1"), n_test("oregon_persons", "treatment=0")),
    ("Oregon, in-person responders", "drawn against not drawn", n_train("oregon_inperson_responders", "1"), n_train("oregon_inperson_responders", "0"), None, None),
    ("Kenya", "price 40 against price 500", n_train("kenya", "40"), n_train("kenya", "500"), n_test("kenya_main_rows", "price=40"), n_test("kenya_main_rows", "price=500")),
    ("Kenya", "price 40 against price 100", n_train("kenya", "40"), n_train("kenya", "100"), n_test("kenya_main_rows", "price=40"), n_test("kenya_main_rows", "price=100")),
    ("Kenya", "any test voucher against none, prices 40 to 100", sum(n for (p, r), n in G["kenya"].items() if r == "1"),
     sum(n for (p, r), n in G["kenya"].items() if r == "0" and p != "500"), None, None),
    ("RAND, persons", "free care against 95 percent", n_train("rand_persons", "0"), n_train("rand_persons", "95"), None, None),
    ("RAND, persons", "free care against 25 percent", n_train("rand_persons", "0"), n_train("rand_persons", "25"), None, None),
]
res_rows = []
for study, what, a, b, ta, tb in comparisons:
    train = two_se_worst_case(a, b)
    test = two_se_worst_case(ta, tb) if ta and tb else None
    res_rows.append([study, what, f"{a:,} and {b:,}", f"{train:.1f}", f"{ta:,} and {tb:,}" if test is not None else "not computed", f"{test:.1f}" if test is not None else "not computed"])
    print(study, "|", what, "| training", a, b, f"{train:.1f}", "| test", ta, tb, f"{test:.1f}" if test is not None else "not computed")

# ------------------------------------------------------------------------------------------- 5: RAND health measures
print("=== 5 RAND: persons whose value changes from one study year to another")
rand_cols = ["ghindx", "mhi", "disea", "physlm", "hlthg", "hlthf", "hlthp", "xage", "income", "meddol", "mdvis"]
rand_persons, rand_changed = distinct_within_person("rand_hie_extract", "RandHIE.csv", "zper", rand_cols)
years_per_person = Counter()
person_years: Counter = Counter()
for chunk in hd.iter_training("rand_hie_extract", "RandHIE.csv"):
    person_years.update(chunk["zper"].tolist())
years_per_person = Counter(person_years.values())
more_than_one_year = sum(n for y, n in years_per_person.items() if y > 1)
print("persons", rand_persons, "with more than one row", more_than_one_year)
for c in rand_cols:
    print(c, rand_changed[c])

# ------------------------------------------------------------------------------------------- write the files
with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows_out[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows_out)

L: list[str] = []
L += ["# Measures for calculating or inferring the effect of a lever", "",
      "Made by `list_effectiveness_measures.py` on the training copies. The list of columns and its sorting are in `measures.py` and were written by the AI (Claude) from the column labels and the documentation named below.",
      "",
      "- **Computed:** whether each listed column exists; how many training rows have a value in it; sizes of the groups the studies formed; what those sizes can show; one check on the RAND extract.",
      "- **Not computed:** any value, average or share of an outcome column, in total or by group.",
      f"- **Withheld:** for {len(M.WITHHOLD)} columns the number of filled cells is in effect an outcome count, because the cell is filled only for people who did something (came back, opened an account, took a test). The script computes these counts and the AI saw them; they are written as \"withheld\" here and in the CSV file, and the student can ask for them.",
      "- **For the other columns measured after the lever**, the number of filled cells tells how many people have that measure (for example how many answered a follow-up survey), over all study groups together.",
      "- **Not read:** any test copy, and any file in `Data downloads`. Test-set group sizes come from the tags (unit tables and row maps).",
      "- **\"Present\"** means the cell is not empty. A cell can hold a code for \"no answer\" and still count as present."
      + (" Listed text columns where some cells hold only a dot: " + "; ".join(f"`{c}` in `{f}`, {n:,} cells" for (d, f, c), n in sorted(dot_cells.items())) + "." if dot_cells else ""),
      "", "## 1. Words used", "",
      "| Word | Meaning here |", "|---|---|",
      "| lever | what the study changed for some people and not for others, by chance |",
      "| taken up | whether a person took what was offered |",
      "| habit | the behaviour itself (retesting, not smoking, exercising) |",
      "| health | state of health |",
      "| cost | money: to the person, to the payer, or of the programme |",
      "| access | reaching and using care |",
      "| quality | whether the care was the right care, or was rated well |",
      "| record | from clinic, shop, claims, employer, state or death records |",
      "| test | laboratory test or measuring device |",
      "| reported | the person's own answer |",
      "| mixed | calculated by the study team from more than one kind of source |",
      "| before, after | measured before or after the lever was applied |",
      "| unknown | one value per person, and the documentation does not say when it was taken |",
      "", "## 2. How an effect is calculated from these measures", "",
      "These apply to any dataset where chance decided who got the lever.", "",
      "1. **Difference in chances.** Chance of the outcome with the lever minus the chance without it. For amounts such as spending or blood pressure: difference in averages.",
      "2. **Ratio of chances.** The same two chances divided.",
      "3. **People offered per extra success** = 1 / difference in chances.",
      "4. **Cost per extra success** = cost of the lever per person offered / difference in chances.",
      "5. **Effect per step of the lever**, where the lever has levels (four drug prices in Kenya, five coinsurance rates in RAND).",
      "6. **Effect of what was actually received**, when only the offer was random = difference in the outcome by offer / difference in receiving it by offer. It needs the assumption that the offer changes the outcome only through receiving the thing.",
      "7. **In the course's words:** two stories. Story \"no effect\": one chance for everyone. Story \"effect\": each group has its own chance. Both are scored (log10 likelihood, higher is better) on the locked test set. A story is calibrated if the chances it states match the shares seen in the test set.",
      "",
      "An effect can only be **inferred**, with more assumptions, when groups were not formed by chance (smokers and non-smokers), when a short-run measure stands in for long-run health, or when one study's result is carried to another population.",
      "", "## 3. Which lever has measures of which kind", "",
      "Each cell: listed columns measured **after** the lever, as \"from records or tests + reported or mixed\". In brackets: columns of the same kind measured **before** the lever. A dash means none is listed.", ""]
table = []
for line in map_rows:
    dataset = line[0]
    cells = []
    for total, hard, soft, before, unknown in line[1:]:
        cells.append("–" if total == 0 else f"{hard} + {soft}" + (f" ({before} before)" if before else "") + (f" ({unknown} of unknown timing)" if unknown else ""))
    table.append([M.DATASETS[dataset]["title"], "; ".join(M.DATASETS[dataset]["kinds"])] + cells)
L += md_table(["Dataset", "Kind of lever"] + [f.capitalize() for f in FAMILIES], table)
L += ["",
      "No dataset on disk has a penalty that someone else imposes on an unhealthy habit (a surcharge, or exclusion by habit). The deposit contracts are penalties people choose for themselves. Price and coverage levers are not tied to any habit.",
      "", "## 4. Group sizes, and what they can show", "",
      "\"Stands out\" is twice the largest standard error the two group sizes allow (both shares at 50%), in percentage points. As a rule of thumb, a difference below it cannot be told apart from chance with these group sizes; real shares far from 50% make it smaller. It treats people as independent, which is slightly optimistic where households or families were assigned together (Oregon, Kenya, RAND). Missing outcomes make it larger.",
      ""]
L += md_table(["Study", "Comparison", "Training group sizes", "Stands out in training (points)", "Test group sizes", "Stands out in test (points)"], res_rows)
L += ["",
      f"- Illinois test sizes are the whole-file sizes in the manifest ({ILLINOIS_WHOLE[1]:,} and {ILLINOIS_WHOLE[0]:,}) minus the training sizes.",
      "- Oregon in-person responders, the Kenya voucher comparison and RAND are given for training only: their test-set sizes cannot be counted from the tags.",
      "- For a subgroup that is a share f of both groups, multiply by 1/sqrt(f). Example: a subgroup of 43% gives 1.52 times the number.",
      ("- The six Illinois files have the same group sizes in their training rows, so they may list people in the same order." if illinois_same_order_possible else
       "- **Illinois:** the training rows of the six files hold different numbers of eligible people (table below). The same row numbers were taken from every file, so the files do not all list people in the same order. "
       "The test rows of one file are therefore other people than the test rows of another file. Each file has a valid test set of its own; no analysis can join two files in any case."),
      "", "### Group sizes in the training copies", ""]
labels = {"uganda": "Uganda, `studygroup` (1 control, 2 incentive, 3 deposit)", "i2q": "In It To Quit, `treatment` (0 usual care, 1 rewards only, 2 commitment, 3 pre-commitment)",
          "cares6m": "CARES 6 months, `group3` (0 control, 1 offered CARES, 2 cue cards)", "cares6m_new_forms": "CARES 6 months, new survey forms only",
          "cares1yr": "CARES 1 year, `group3`", **{f"illinois {f}": f"Illinois, `treat` in `{f}`" for f in illinois_files}, "oregon_persons": "Oregon, all persons: `treatment`, `numhh_list`",
          "oregon_inperson_responders": "Oregon, in-person responders: `treatment`, `numhh_list`", "kenya": "Kenya households: `coartemprice`, `rdt_any`",
          "rand_person_years": "RAND person-years, `coins`", "rand_persons": "RAND persons, `coins`", "nhanes": "NHANES, `eligstat` (1 = eligible for death follow-up)"}
L += md_table(["Groups", "Sizes", "Total"], [[labels[k], "; ".join(f"{' / '.join(g)}: {n:,}" for g, n in sorted(v.items())), f"{sum(v.values()):,}"] for k, v in G.items()])
L += ["", "### Units in the locked test sets, by split stratum (from the tags)", ""]
tlabels = {"uganda": "Uganda participants", "i2q": "In It To Quit rows", "cares": "CARES persons (all files)", "illinois": "Illinois rows", "oregon_households": "Oregon households",
           "kenya": "Kenya households (all files)", "rand_family_groups": "RAND family-like groups", "nhanes": "NHANES persons", "oregon_persons": "Oregon persons (descriptive file rows)",
           "cares6m_rows": "CARES rows of the 6-month file", "kenya_main_rows": "Kenya rows of the main household file"}
L += md_table(["Units", "Test units per stratum"], [[tlabels[k], "; ".join(f"{s}: {n:,}" for (s, side), n in sorted(v.items()) if side == "test")] for k, v in T.items()])
L += ["", "## 5. Check on the RAND extract: were the health measures taken before or after?", "",
      f"Of {rand_persons:,} persons in the training copy, {more_than_one_year:,} have more than one study year. The table gives the number of persons whose value differs between their years.", ""]
L += md_table(["Column", "Persons whose value changes"], [[f"`{c}`", f"{rand_changed[c]:,}"] for c in rand_cols])
static = [c for c in ("ghindx", "mhi", "disea", "physlm", "hlthg", "hlthf", "hlthp") if rand_changed[c] == 0]
L += ["",
      ("The health columns " + ", ".join(f"`{c}`" for c in static) + " never change within a person, while age, spending and visits do. So this extract holds one value per person for each of them. "
       "The documentation does not say when that value was taken. Until that is known, these columns cannot be read as results of the insurance plan; if they were taken at enrolment, they are starting characteristics.") if static else
      "The health columns change within persons, so they are not a single enrolment value."]
L += ["", "## 6. Measures by dataset", ""]
for dataset, meta in M.DATASETS.items():
    mine = [r for r in rows_out if r["dataset"] == dataset]
    L += [f"### {meta['title']}", "", f"**Kind of lever:** {'; '.join(meta['kinds'])}.", "", f"**Design:** {meta['design']}", "", f"**Source of this description:** {meta['source']}", ""]
    calc = M.CALCULATIONS[dataset]
    if calc["direct"]:
        L += ["**Can be calculated directly** (groups formed by chance):", ""] + [f"- {x}" for x in calc["direct"]] + [""]
    else:
        L += ["**Can be calculated directly:** nothing, because no groups were formed by chance.", ""]
    L += ["**Can only be inferred** (needs more assumptions):", ""] + [f"- {x}" for x in calc["infer"]] + [""]
    for name in [f for d, f in files if d == dataset]:
        sub = [r for r in mine if r["file"] == name]
        L += [f"`{name}`: {file_rows[(dataset, name)]:,} training rows.", ""]
        L += md_table(["Kind", "Column", "Source", "When", "Present", "Label in the file", "Note by the AI"],
                      [[r["family"], f"`{r['column']}`", r["how"], r["when"], "withheld" if r["present"] == "" else f"{r['present']:,}", r["label_in_file"],
                        (r["note_by_ai"] + ". " if r["note_by_ai"] and r["present"] == "" else r["note_by_ai"]) + ("Count withheld: " + r["present_withheld_because"] + "." if r["present"] == "" else "")] for r in sub])
        L += [""]
OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")
print("=== written")
print(OUT_MD.name, "lines", len(L))
print(OUT_CSV.name, "rows", len(rows_out))
