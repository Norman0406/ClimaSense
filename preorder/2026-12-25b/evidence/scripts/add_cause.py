"""Edit the register: add_cause.py <run> src <ID> <extra source> | new <ID> <prio> <cause> <source> <earlier> [<verified> [<disposition>]]"""
import sys
from pathlib import Path
p = Path(sys.argv[1]) / "findings/FINDINGS.md"; L = p.read_text(encoding="utf-8").split("\n")
last = max(i for i, l in enumerate(L) if l.startswith("| F"))
if sys.argv[2] == "src":
    i = next(i for i, l in enumerate(L) if l.startswith(f"| {sys.argv[3]} |")); c = L[i].split("|"); c[4] = f" {c[4].strip()}, {sys.argv[4]} "; L[i] = "|".join(c); print(L[i][:200])
else:
    a = sys.argv[3:] + [""] * (7 - len(sys.argv[3:])); assert not any(l.startswith(f"| {a[0]} |") for l in L)
    L.insert(last + 1, "| " + " | ".join(a) + " |"); print(L[last + 1][:200])
p.write_text("\n".join(L), encoding="utf-8", newline="\n")
