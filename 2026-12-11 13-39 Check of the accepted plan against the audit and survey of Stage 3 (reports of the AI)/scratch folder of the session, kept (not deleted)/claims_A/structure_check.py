import sys, csv, collections
path, cpath = sys.argv[1], sys.argv[2]
lines = open(path, encoding="utf-8").read().split("\n")
assert lines[-1] == ""
lines = lines[:-1]
header = lines[0].split("\t")
print("header_ok", header == ["id","line","quote","class","what_is_claimed","inputs_stated","backing_named","how_to_check","repeats_id"])
classes = {"closed-form","simulation","measured","rule","threshold-with-reason"}
hows = ["arithmetic","probability formula","count of cases","replay of the named program","new simulation","count from files or pages","program test","cannot be checked"]
bad = 0; ids = []; byclass = collections.Counter(); byhow = collections.Counter(); prev_line = 0; words_bad = 0; rep_bad = 0
for raw in lines[1:]:
    f = raw.split("\t")
    if len(f) != 9: bad += 1; continue
    ids.append(f[0])
    ln = int(f[1])
    if not (1 <= ln <= 168): bad += 1
    if ln < prev_line: bad += 1
    prev_line = ln
    if f[3] not in classes: bad += 1
    h = [x for x in hows if f[7].startswith(x)]
    if not h: bad += 1
    else: byhow[h[0]] += 1
    byclass[f[3]] += 1
    n = len(f[2].split())
    if not (3 <= n <= 45): words_bad += 1; print("words", f[0], n)
    if f[8] and (f[8] not in ids[:-1]): rep_bad += 1
    if not f[5].startswith(("yes", "partly", "no")): bad += 1
print("rows", len(lines) - 1, "field_or_value_errors", bad, "quote_length_errors", words_bad, "repeat_errors", rep_bad)
print("ids_unique", len(ids) == len(set(ids)), "ids_in_order", ids == [f"A-{i:03d}" for i in range(1, len(ids) + 1)])
print("by_class", dict(byclass))
print("by_how", dict(byhow))
print("repeats", sum(1 for raw in lines[1:] if raw.split("\t")[8]))
cl = open(cpath, encoding="utf-8").read().split("\n")[:-1]
print("contradictions_rows", len(cl) - 1, "fields", set(len(x.split("\t")) for x in cl))
for raw in cl[1:]:
    f = raw.split("\t"); print("x", f[0], len(f[2].split()), len(f[4].split()))
lines_with_rows = sorted({int(r.split("\t")[1]) for r in lines[1:]})
print("lines_with_rows", " ".join(map(str, lines_with_rows)))
