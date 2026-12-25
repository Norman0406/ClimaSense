"""Add an agent row to STATE.md after the last row whose first column starts with <after>. usage: add_agent.py <run> <after> <first column> <model, effort> <uuid>"""
import sys
from pathlib import Path
p = Path(sys.argv[1]) / "STATE.md"; L = p.read_text(encoding="utf-8").split("\n")
i = max(k for k, l in enumerate(L) if l.startswith("| " + sys.argv[2]))
L.insert(i + 1, f"| {sys.argv[3]} | {sys.argv[4]} | T3 delegate_task {sys.argv[5]} (prefix 94a6dd3a) | running |")
p.write_text("\n".join(L), encoding="utf-8", newline="\n"); print(L[i + 1])
