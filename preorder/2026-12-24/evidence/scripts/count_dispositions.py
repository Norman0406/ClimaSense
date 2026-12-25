"""Counts one disposition per cause: count_dispositions.py <RUN>"""
import re, sys, collections
run = sys.argv[1]
t = open(f"{run}/analysis/DISPOSITIONS.md", encoding="utf-8").read(); s = t.split("## Checks proposed")[0]
late = t.split("## Last reviews: the prosecutor's causes")[1].split("\n## ")[0]      # F330 to F335; its row on F324 only repeats the first one
s += "\n".join(l for l in late.splitlines() if not l.startswith("| F324"))
kinds = collections.OrderedDict((k, []) for k in ("Hold", "Correct", "Check at order", "Test on prototype", "Defer", "Closed"))
for l in s.splitlines():
    if not re.match(r"\| F\d+", l): continue
    p = [x.strip() for x in l.split("|")]
    ids = re.findall(r"F\d{3}", p[1]); d = p[2].replace("*", "")
    k = next(k for k in kinds if d.startswith(k)); kinds[k] += ids
allids = [i for v in kinds.values() for i in v]
reg = re.findall(r"^\| (F\d{3}) ", open(f"{run}/findings/FINDINGS.md", encoding="utf-8").read(), flags=re.M)
for k, v in kinds.items(): print(f"{k}: {len(v)}: {' '.join(sorted(v))}")
print("total", len(allids), "register", len(reg), "twice", [i for i, n in collections.Counter(allids).items() if n > 1], "missing", sorted(set(reg) - set(allids)), "unknown", sorted(set(allids) - set(reg)))
