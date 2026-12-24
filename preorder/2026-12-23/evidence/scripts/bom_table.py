"""BOM table of the evidence page from the verified BOM and the stock record: bom_table.py <RUN> <bom.csv> <out.md>"""
import csv, json, re, sys
run, bom, out = sys.argv[1:4]
stock = {}
for l in open(f"{run}/evidence/jlc-stock-2026-12-23.txt", encoding="utf-8"):
    m = re.match(r"(C\d+) .*\| stock (\d+) \| (\w+) \|.*min \S+ (\d+) \| loss (\d+)", l)
    if m: stock[m[1]] = (int(m[2]), m[3], int(m[4]), int(m[5]))
# reflow and moisture, temperature, alternative: blind-bom.md section 4 and 5, clean-bom.md section 3 (C27)
alt = {"C98192":"C162420","C155422":"C307331","C318576":"C15195","C478872":"C852799 (18)","C2693064":"C852539","C25121":"C137962",
 "C25778":"C138006","C8329":"C185415","C25869":"C185453","C1855726":"C915089, new placement check first","C3659362":"C3659294 (other reel)",
 "C128401":"C2653855","C127481":"none","C3249999":"none","C264519":"none","C5656610":"none, end of life at TDK","C5362283":"none","C3678616":"none (VEML60311X00 has another address)",
 "C5366877":"none (8 MB needed)","C2864845":"none (the A variant restarts by itself)"}
msl = {"C5366877":"3","C3659362":"1 (Sensirion v1.7), 3 in JLCPCB's record","C3678616":"2a (Vishay), 3 in the record","C128401":"2 (TI)","C2864845":"2 (TI)","C264519":"floor life 1 year","C3249999":"not stated","C127481":"not stated"}
rows = list(csv.DictReader(open(bom, encoding="utf-8-sig")))
L = ["| Part | LCSC | Places | Stock 23 Dec | Needed for 2 | Class | Moisture level | Alternative |", "|---|---|---|---:|---:|---|---|---|"]
low = []
for r in rows:
    c = r["LCSC Part #"]; n = len(r["Designator"].split(","))
    s, k, mn, loss = stock[c]; need = max(mn, 2*n + loss)
    assert s >= need, c
    low.append((s/need, r["Comment"], s, need))
    L.append(f"| {r['Comment']} | {c} | {r['Designator'].replace(',', ', ')} | {s:,} | {need} | {'basic' if k=='base' else 'extended'} | {msl.get(c,'1 or not limited')} | {alt.get(c,'not needed')} |")
open(out, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
print(len(rows), sum(len(r['Designator'].split(',')) for r in rows)); print(sorted(low)[:8])
