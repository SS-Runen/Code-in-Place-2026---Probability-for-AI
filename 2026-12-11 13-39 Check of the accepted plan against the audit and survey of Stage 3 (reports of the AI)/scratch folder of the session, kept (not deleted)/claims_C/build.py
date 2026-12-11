import sys
src, out = sys.argv[1], sys.argv[2]
rows = []
for raw in open(src, encoding="utf-8").read().split("\n"):
    if not raw.strip():
        continue
    f = raw.split("§§")
    assert len(f) == 9, (len(f), raw[:60])
    rows.append(f)
rows.sort(key=lambda f: int(f[1]))  # stable: keeps order within a line
ids = {}
for i, f in enumerate(rows, 1):
    ids[f[0]] = f"C-{i:03d}"
header = ["id", "line", "quote", "class", "what_is_claimed", "inputs_stated", "backing_named", "how_to_check", "repeats_id"]
lines = ["\t".join(header)]
for f in rows:
    rep = ids[f[8]] if f[8] else ""
    vals = [ids[f[0]]] + f[1:8] + [rep]
    for v in vals:
        assert "\t" not in v and "\n" not in v
    lines.append("\t".join(vals))
open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(len(rows))
