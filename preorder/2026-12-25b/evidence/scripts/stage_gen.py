"""Generators of one stage: stage_gen.py <final copy> <target repo> <group>  (groups in ORDER, cumulative)"""
import difflib, subprocess, sys
from pathlib import Path
fin, tgt, grp = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
ORDER = ["remarks", "c50", "vias", "corners", "r53", "charger", "pages"]   # as committed: the PDF goes first
def group(new, old):
    t = "".join(new) + "".join(old)
    if any(k in t for k in ("CUT_R", "rounded_edge", "The cutter leaves", "SetArcGeometry")): return "corners"
    if any(k in t for k in ("SW1.SH", "SW2.SH", "The frames of the two buttons", "their vias are drawn by hand")): return "vias"
    if any(k in t for k in ('"C1523"', "Fenghua", "43.775", "44.725", "specification,", "0.45 x 0.55")): return "c50"
    if any(k in t for k in ("750", "330R", "4.6 mA", "0.26 V", "15 to 21 us", "0.10 to 0.18", "C39 and C43", "100 nF")): return "r53"
    raise SystemExit("no group: " + t[:200])
for f in ("gen_pcb.py", "gen_schematic.py"):
    rel = f"hardware/rev-2.0/tools/{f}"
    a = subprocess.run(["git", "-C", str(fin), "show", f"HEAD:{rel}"], capture_output=True, check=True).stdout.decode("utf-8").replace("\r\n", "\n").splitlines(True)
    b = (fin / rel).read_bytes().decode("utf-8").replace("\r\n", "\n").splitlines(True)
    out, n = [], 0
    for op, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal": out += a[i:j]; continue
        g = group(b[k:l], a[i:j])
        on = ORDER.index(g) <= ORDER.index(grp)
        if len(sys.argv) > 4: print(f, g, i + 1, "".join(b[k:l])[:90].strip().replace("\n", " | "))
        out += b[k:l] if on else a[i:j]; n += on
    p = tgt / rel; crlf = b"\r\n" in p.read_bytes()
    p.write_bytes("".join(out).replace("\n", "\r\n" if crlf else "\n").encode("utf-8")); print(f, n, "changes in")
