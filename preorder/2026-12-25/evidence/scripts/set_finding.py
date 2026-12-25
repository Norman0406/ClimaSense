"""Fill columns of the register: set_finding.py <run> <file>
Lines of the file: ID|priority|cause|verified|disposition (an empty field keeps what is there)."""
import sys
from pathlib import Path
p = Path(sys.argv[1]) / "findings" / "FINDINGS.md"; L = p.read_text(encoding="utf-8").split("\n")
for u in Path(sys.argv[2]).read_text(encoding="utf-8").strip().split("\n"):
    f = [x.strip() for x in u.split("|")]
    assert len(f) == 5, u
    for k, line in enumerate(L):
        if line.startswith(f"| {f[0]} |"):
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            assert len(c) == 7, line
            for col, new in ((1, f[1]), (2, f[2]), (5, f[3]), (6, f[4])):
                if new: c[col] = new
            L[k] = "| " + " | ".join(c) + " |"; break
    else: raise SystemExit("no " + f[0])
p.write_text("\n".join(L), encoding="utf-8", newline="\n")
