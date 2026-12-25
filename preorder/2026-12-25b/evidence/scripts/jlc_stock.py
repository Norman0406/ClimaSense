"""Stock, tier and prices of every BOM line from JLCPCB's public parts search. Sends the part number only."""
import csv, json, sys, time, urllib.request, urllib.error, datetime
bom, out = sys.argv[1], sys.argv[2]
URL = "https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList"
rows = list(csv.DictReader(open(bom, encoding="utf-8")))
res = {"fetched": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "url": URL, "parts": {}}
extra = sys.argv[3:]
for num in [r["LCSC Part #"] for r in rows] + extra:
    body = json.dumps({"keyword": num, "currentPage": 1, "pageSize": 25}).encode()
    req = urllib.request.Request(URL, body, {"Content-Type": "application/json"})
    try:
        for attempt in range(4):
            try:
                d = json.loads(urllib.request.urlopen(req, timeout=20).read()); break
            except urllib.error.HTTPError:
                raise
            except Exception as e:
                print("retry", num, type(e).__name__, file=sys.stderr); time.sleep(4)
        else:
            res["parts"][num] = {"error": "no connection"}; continue
        lst = ((d.get("data") or {}).get("componentPageInfo") or {}).get("list") or []
        hit = [x for x in lst if x.get("componentCode") == num]
        res["parts"][num] = hit[0] if hit else {"missing": True, "n": len(lst)}
    except urllib.error.HTTPError as e:
        res["parts"][num] = {"error": e.code}
        if e.code in (401, 403, 429):
            print("refused", num, e.code); break
    time.sleep(0.7)
json.dump(res, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
byn = {r["LCSC Part #"]: r for r in rows}
for n, p in res["parts"].items():
    r = byn.get(n, {})
    q = len(r.get("Designator", "").split(","))
    print(n, r.get("Comment"), "| per board", q, "|", p.get("componentModelEn"), "|", p.get("componentBrandEn"), "|", p.get("componentSpecificationEn"), "| stock", p.get("stockCount"), "|", p.get("componentLibraryType"), "| preferred", p.get("preferredComponentFlag"), "| min", p.get("leastNumber"), p.get("leastPatchNumber"), "| loss", p.get("lossNumber"), p.get("error") or p.get("missing") or "")
