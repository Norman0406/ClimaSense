"""Put a verifier's verdict in front of the lead's note in findings/FINDINGS.md. usage: set_verified.py <run> <report> <file of ID|new priority or -|text>"""
import sys
from pathlib import Path
run = Path(sys.argv[1]); rep = sys.argv[2]; f = run / "findings/FINDINGS.md"
L = f.read_text(encoding="utf-8").split("\n")
for row in Path(sys.argv[3]).read_text(encoding="utf-8").strip().split("\n"):
    i, pr, t = row.split("|", 2)
    k = next(n for n, l in enumerate(L) if l.startswith(f"| {i} |"))
    c = [x.strip() for x in L[k].strip()[1:-1].split("|")]; assert len(c) == 7, (i, len(c))
    if pr != "-": c[1] = pr
    head = t.replace(":", f" ({rep}):", 1) if ":" in t else f"{t} ({rep})"
    assert f"({rep})" not in c[5], i
    c[5] = head + (". " + c[5] if c[5] else "")
    L[k] = "| " + " | ".join(c) + " |"
f.write_text("\n".join(L), encoding="utf-8", newline="\n"); print("rows with a verdict:", sum("(verified-" in l for l in L))
