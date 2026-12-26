"""Merge new audit rows, finding rows and extra sources: record_audit.py <RUN> <update file>
Sections of the update file: @audit (rows), @findings (rows), @sources (ID|text to append to Source)"""
import re, sys
run, upd = sys.argv[1:3]
sec, cur = {}, None
for l in open(upd, encoding="utf-8").read().split("\n"):
    if l.startswith("@"): cur = l[1:].strip(); sec[cur] = []
    elif l.strip(): sec[cur].append(l)
p = f"{run}/findings/AUDIT.md"; L = open(p, encoding="utf-8").read().rstrip("\n").split("\n")
i = next((k for k, l in enumerate(L) if l.startswith("| C")), len(L))
head, rows = L[:i], [l for l in L[i:] if l.startswith("| C")]
tail = [l for l in L[i:] if not l.startswith("| C")]
have = {r.split("|")[1].strip() for r in rows}
for r in sec.get("audit", []):
    c = [x.strip() for x in r.strip().strip("|").split("|")]; assert len(c) == 5, r
    assert c[0] not in have, c[0]; have.add(c[0]); rows.append("| " + " | ".join(c) + " |")
rows.sort(key=lambda r: int(re.match(r"\| C(\d+)", r)[1]))
open(p, "w", encoding="utf-8", newline="\n").write("\n".join(head + rows + tail) + "\n")
p = f"{run}/findings/FINDINGS.md"; L = open(p, encoding="utf-8").read().rstrip("\n").split("\n")
ids = {l.split("|")[1].strip(): k for k, l in enumerate(L) if re.match(r"\| F\d", l)}
for s in sec.get("sources", []):
    a, t = [x.strip() for x in s.split("|", 1)]
    c = [x.strip() for x in L[ids[a]].strip().strip("|").split("|")]; assert len(c) == 7, L[ids[a]]
    if t not in c[3]: c[3] += ", " + t
    L[ids[a]] = "| " + " | ".join(c) + " |"
last = max(ids.values())
new = []
for r in sec.get("findings", []):
    c = [x.strip() for x in r.strip()[1:-1].split("|")]; assert 5 <= len(c) <= 7, r
    assert c[0] not in ids, c[0]; new.append("| " + " | ".join(c + [""] * (7 - len(c))) + " |")
L[last+1:last+1] = new
open(p, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
print("audit rows", len(rows), "findings", len(ids) + len(new))
