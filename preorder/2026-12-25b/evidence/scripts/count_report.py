"""Every cause of FINDINGS.md exactly once in the report's four tables: count_report.py <run> <report.md>"""
import re, sys, collections
run, rep = sys.argv[1:3]
t = open(rep, encoding='utf-8').read(); reg = re.findall(r"^\| (F\d{3}) ", open(f"{run}/findings/FINDINGS.md", encoding='utf-8').read(), flags=re.M)
def ids(cell):
    out = []
    for a, b in re.findall(r"F(\d{3})(?: to F(\d{3}))?", cell): out += [f"F{i}" for i in range(int(a), int(b or a) + 1)]
    return out
S = {}
for h in ("Check at order", "Test on prototype", "Deferred", "Closed"):
    sec = t.split(f"\n### {h}\n")[1].split("\n### ")[0].split("\n## ")[0]
    for l in sec.splitlines():
        c = l.split("|")
        if len(c) > 2 and re.match(r" F\d", c[1]):
            k = "Corrected" if h == "Closed" and c[2].strip().startswith("Corrected") else h
            S.setdefault(k, []); S[k] += ids(c[1])
al = [i for v in S.values() for i in v]
for k, v in S.items(): print(k, len(v))
print("total", len(al), "register", len(reg), "twice", [i for i, n in collections.Counter(al).items() if n > 1], "missing", sorted(set(reg) - set(al)), "unknown", sorted(set(al) - set(reg)))
