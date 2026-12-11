import sys, collections
f1, f2, D = sys.argv[1], sys.argv[2], sys.argv[3]
classes = {"closed-form","simulation","measured","rule","threshold-with-reason"}
hows = ["arithmetic","probability formula","count of cases","replay of the named program","new simulation","count from files or pages","program test","cannot be checked"]
rows = [l.split("\t") for l in open(f1, encoding="utf-8").read().rstrip("\n").split("\n")]
hdr, body = rows[0], rows[1:]
problems = 0
ids = []
for r in body:
    if len(r) != 9: print("fields", r[0], len(r)); problems += 1; continue
    ids.append(r[0])
    if not 616 <= int(r[1]) <= 822: print("line", r[0]); problems += 1
    if r[3] not in classes: print("class", r[0]); problems += 1
    if not any(r[7].startswith(h) for h in hows): print("how", r[0]); problems += 1
    if not (r[5].startswith("yes") or r[5].startswith("partly") or r[5].startswith("no")): print("inputs", r[0]); problems += 1
    if r[8] and r[8] not in ids[:-1]: print("repeat", r[0]); problems += 1
print("header", hdr)
print("rows", len(body), "unique_ids", len(set(ids)), "in_order", ids == ["D-%03d" % (i+1) for i in range(len(ids))])
print("lines_nondecreasing", [int(r[1]) for r in body] == sorted(int(r[1]) for r in body))
print("by_class", dict(collections.Counter(r[3] for r in body)))
print("by_how", dict(collections.Counter(next(h for h in hows if r[7].startswith(h)) for r in body)))
print("repeats", sum(1 for r in body if r[8]))
x = [l.split("\t") for l in open(f2, encoding="utf-8").read().rstrip("\n").split("\n")]
print("x_rows", len(x)-1, "x_fields_ok", all(len(r)==6 for r in x), "x_part", all(616<=int(r[1])<=822 or 616<=int(r[3])<=822 for r in x[1:]))
lines = open(D, encoding="utf-8").read().split("\n")
used = {int(r[1]) for r in body}
nodigit_rows = sorted(l for l in used if not any(c.isdigit() for c in lines[l-1]))
print("rows_on_lines_without_digit", nodigit_rows)
print("digit_lines_without_row", [n for n in range(616, 823) if any(c.isdigit() for c in lines[n-1]) and n not in used])
print("problems", problems)
