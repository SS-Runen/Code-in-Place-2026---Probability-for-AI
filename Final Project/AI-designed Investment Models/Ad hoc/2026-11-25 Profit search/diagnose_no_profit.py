import csv, collections, json, sys, zipfile, datetime as dt, gzip, glob
rows=list(csv.DictReader(open("Processed data/Company profit/companies and profit.tsv",encoding="utf-8"),delimiter="\t"))
B={int(r["company_number"]):r for r in rows if r["state"].startswith("tagged")}
A={int(r["company_number"]):r for r in rows if r["state"].startswith("no file")}
ANNUAL=("10-K","10-K/A","10-KT","10-K405","20-F","20-F/A","40-F","40-F/A","10-KT/A")
PROFIT=("NetIncomeLoss","ProfitLoss","NetIncomeLossAvailableToCommonStockholdersBasic","IncomeLossFromContinuingOperations","NetIncreaseDecreaseInNetAssetsResultingFromOperations","ComprehensiveIncomeNetOfTax","IncomeLossAttributableToParent","NetIncomeLossAllocatedToLimitedPartners","IncomeLossIncludingPortionAttributableToNoncontrollingInterest","DevelopmentStageEnterpriseDeficitAccumulatedDuringDevelopmentStage","NetIncomeLossIncludingPortionAttributableToNonredeemableNoncontrollingInterest")
cls=collections.Counter(); out=[]
with zipfile.ZipFile("Data downloads/SEC company facts/companyfacts.zip") as z:
    for cik,r in sorted(B.items()):
        with z.open(f"CIK{cik:010d}.json") as h: data=json.loads(h.read(200_000_000))
        forms=collections.Counter(); prof=collections.Counter(); anyprofit_tags=set()
        for tax,tags in data.get("facts",{}).items():
            for tag,body in tags.items():
                isp = tag in PROFIT or tag=="ProfitLossAttributableToOwnersOfParent"
                for unit,facts in body.get("units",{}).items():
                    for f in facts:
                        forms[f.get("form")]+=1
                        if isp and "start" in f:
                            d=(dt.date.fromisoformat(f["end"])-dt.date.fromisoformat(f["start"])).days+1
                            b="annual" if 350<=d<=380 else "quarter" if 80<=d<=100 else "half/9m" if 100<d<350 else "short" if d<80 else "long"
                            prof[(b, "annual form" if f.get("form") in ANNUAL else "other form")]+=1
                            anyprofit_tags.add(tag)
        has_annual_form=any(f in ANNUAL for f in forms)
        if prof.get(("annual","other form")): c="annual profit, but in another form (e.g. registration statement)"
        elif has_annual_form and any(k[1]=="annual form" for k in prof): c="annual report with profit facts of another length only"
        elif has_annual_form and prof: c="annual report tagged, profit facts only in other forms"
        elif has_annual_form: c="annual report tagged, no profit tag of my list"
        elif prof: c="no tagged annual report; profit facts for shorter periods"
        else: c="no tagged annual report; no profit tag of my list"
        cls[c]+=1
        out.append([cik,r["latest_name"],r["industry_division"],r["first_quarter"],r["last_quarter"],c,";".join(f"{k}:{v}" for k,v in forms.most_common(6)),";".join(f"{k[0]}/{k[1]}:{v}" for k,v in prof.most_common()),";".join(sorted(anyprofit_tags))])
with open(sys.argv[1]+"/group B diagnosis.tsv","w",encoding="utf-8",newline="") as h:
    w=csv.writer(h,delimiter="\t",lineterminator="\n"); w.writerow(["cik","name","division","first","last","class","forms","profit facts","tags"]); w.writerows(out)
for k,v in cls.most_common(): print("B class |",k,"|",v)
# group A: forms in the full index
formsA={c:collections.Counter() for c in A}
for path in sorted(glob.glob("Data downloads/SEC full index/*form.gz")):
    with gzip.open(path,"rt",encoding="latin-1") as h:
        for n,line in enumerate(h):
            if n<10: continue
            form=line[:12].strip()
            if form not in ("10-K","10-Q","20-F","40-F","10-D","ABS-15G","10-K/A","10-KT","N-CSR","S-1","ABS-EE"): continue
            parts=line[12:].split()
            # cik is the token before the date
            for i,t in enumerate(parts):
                if len(t)==10 and t[4]=="-" and t[7]=="-" and i>0 and parts[i-1].isdigit():
                    c=int(parts[i-1])
                    if c in formsA: formsA[c][form]+=1
                    break
clsA=collections.Counter(); outA=[]
for c,r in sorted(A.items()):
    f=formsA[c]
    if f["10-D"] or f["ABS-15G"] or f["ABS-EE"]: k="asset-backed issuer (files form 10-D or ABS forms)"
    elif f["20-F"] or f["40-F"]: k="foreign filer (20-F/40-F) without tagged facts"
    elif f["10-K"]: k="10-K filer without tagged facts"
    elif f["10-Q"]: k="10-Q only, no annual report in the study years"
    else: k="other"
    clsA[(k, "last report 2010-2011" if r["last_quarter"][:4] in ("2010","2011") else "last report 2012 or later")]+=1
    outA.append([c,r["latest_name"],r["first_quarter"],r["last_quarter"],k,";".join(f"{a}:{b}" for a,b in f.most_common())])
with open(sys.argv[1]+"/group A diagnosis.tsv","w",encoding="utf-8",newline="") as h:
    w=csv.writer(h,delimiter="\t",lineterminator="\n"); w.writerow(["cik","name","first","last","class","forms"]); w.writerows(outA)
for k,v in sorted(clsA.items()): print("A class |",k[0],"|",k[1],"|",v)
