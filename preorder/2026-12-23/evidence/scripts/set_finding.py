"""Fill the 'Verified' and 'Disposition' columns: set_finding.py <FINDINGS.md> <file with lines ID|verified|disposition (empty keeps)>"""
import sys
p = sys.argv[1]; L = open(p, encoding="utf-8").read().split("\n")
for u in open(sys.argv[2], encoding="utf-8").read().strip().split("\n"):
    i, v, d = (x.strip() for x in u.split("|"))
    for k, line in enumerate(L):
        if line.startswith(f"| {i} |"):
            c = line.split(" | "); c = [x.strip() for x in line.strip().strip("|").split("|")]
            assert len(c) == 6, line
            if v: c[4] = v
            if d: c[5] = d
            L[k] = "| " + " | ".join(c) + " |"; break
    else: raise SystemExit("no " + i)
open(p, "w", encoding="utf-8", newline="\n").write("\n".join(L))
