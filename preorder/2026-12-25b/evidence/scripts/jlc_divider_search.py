import json,time,urllib.request,itertools
URL="https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList"
found={}
def q(kw):
    out=[]
    req=urllib.request.Request(URL,json.dumps({"keyword":kw,"currentPage":1,"pageSize":100}).encode(),{"Content-Type":"application/json"})
    try: d=json.loads(urllib.request.urlopen(req,timeout=20).read())
    except Exception as e: print(kw,e); return []
    for x in ((d.get("data") or {}).get("componentPageInfo") or {}).get("list") or []:
        if x.get("componentSpecificationEn")=="0402" and "0.1%" in (x.get("describe") or "") and x["stockCount"]>200: out.append((x["stockCount"],x["componentCode"],x["componentModelEn"],x["componentBrandEn"],x["componentLibraryType"],x["describe"][:80]))
    return sorted(out,reverse=True)
R4=[120,121,124,130,133,137,140,143,147,150,154,158,160,162,165]
R3=[383,390,392,402,412,422,430,432,442,453,464,470,475,487,499,510,511,523,536]
for v in sorted(set(R3+R4)):
    r=[x for x in q(f"{v}Ω 0402 0.1%") if f" {v}Ω " in " "+x[5]+" "]
    if r: found[v]=r; print(v,r[:3])
    time.sleep(.8)
print()
for a,b in itertools.product(R3,R4):
    v=.8*(1+a/b)
    if a in found and b in found and 3.335<=v<=3.375 and a+b<700:
        T=(.999,1.001); lo=min(.788*(1+a*x/(b*y)) for x in T for y in T); hi=max(.816*(1+a*x/(b*y)) for x in T for y in T)
        print(a,b,"nom %.3f lo %.3f hi(full T) %.3f trip margin %.0f stacked %.0f load %.2f mA at 3.6"%(v,lo,hi,(lo-3.1416)*1e3,(lo-3.1416)*1e3-57,3600/(a+b)))
