import csv, sys, gzip, glob, hashlib, collections
S=sys.argv[1]
rows=list(csv.DictReader(open(S+"/group A diagnosis.tsv",encoding="utf-8"),delimiter="\t"))
def grp(r):
    early=r["last"][:4] in ("2010","2011")
    c=r["class"]
    if c.startswith("asset"): return "asset-backed"
    if c.startswith("foreign"): return "foreign"
    if c.startswith("10-Q"): return "10-Q only"
    if c.startswith("10-K"): return "10-K, last report 2010-2011" if early else "10-K, last report 2012 or later"
    return "other"
want={"10-K, last report 2010-2011":10,"10-K, last report 2012 or later":6,"foreign":4,"asset-backed":4,"10-Q only":3}
by=collections.defaultdict(list)
for r in rows: by[grp(r)].append(r)
picked={}
for g,n in want.items():
    for r in sorted(by[g],key=lambda r: hashlib.sha256(("text trial 20.05|"+r["cik"]).encode()).hexdigest())[:n]:
        picked[int(r["cik"])]=(g,r["name"])
latest={}
for path in sorted(glob.glob("Data downloads/SEC full index/*form.gz")):
    with gzip.open(path,"rt",encoding="latin-1") as h:
        for n,line in enumerate(h):
            if n<10: continue
            form=line[:12].strip()
            if form not in ("10-K","20-F","40-F","10-Q"): continue
            parts=line.split()
            fn=parts[-1]; date=parts[-2]; cik=parts[-3]
            if not cik.isdigit() or int(cik) not in picked: continue
            c=int(cik); annual=form!="10-Q"
            prev=latest.get(c)
            if prev is None or (annual,date)>(prev[0],prev[1]): latest[c]=(annual,date,form,fn)
with open(S+"/text trial picks.tsv","w",encoding="utf-8",newline="") as h:
    w=csv.writer(h,delimiter="\t",lineterminator="\n"); w.writerow(["cik","group","name","form","date","file"])
    for c,(g,name) in sorted(picked.items(),key=lambda kv: kv[1]):
        a,d,f,fn=latest[c]; w.writerow([c,g,name,f,d,fn]); print(c,g,name,f,d,fn,sep=" | ")
