"""Update an agent's row in STATE.md: set_agent.py <run> <text in the row> <task uuid or -> <result text>"""
import sys
from pathlib import Path
p = Path(sys.argv[1]) / "STATE.md"; L = p.read_text(encoding="utf-8").split("\n"); n = 0
for i, l in enumerate(L):
    if l.startswith("| ") and sys.argv[2] in l.split("|")[1]:
        c = l.split("|"); n += 1
        if sys.argv[3] != "-": c[3] = f" T3 delegate_task {sys.argv[3]} (prefix 94a6dd3a) "
        c[4] = f" {sys.argv[4]} "; L[i] = "|".join(c)
assert n == 1, n
p.write_text("\n".join(L), encoding="utf-8", newline="\n")
