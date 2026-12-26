"""Lead's own placement reconstruction, written without check_fab.py: EasyEDA pads (raw JSON) laid at the CPL's position and rotation against the
measured pads of the board. Usage: lead_place.py <jlc dir> <pads.json> <cpl.csv> <bom.csv>"""
import csv, json, math, sys, collections
from pathlib import Path
jlc, pads, cpl, bom = Path(sys.argv[1]), json.load(open(sys.argv[2])), sys.argv[3], sys.argv[4]
num = {r: row["LCSC Part #"] for row in csv.DictReader(open(bom, encoding="utf-8")) for r in row["Designator"].split(",")}
place = {r["Designator"]: r for r in csv.DictReader(open(cpl, encoding="utf-8"))}
def easy(n):
    d = json.load(open(jlc / f"{n}.json", encoding="utf-8")); res = d.get("result", d)
    pk = res["packageDetail"]["dataStr"]; ox, oy = float(pk["head"]["x"]), float(pk["head"]["y"])
    P, H = [], []
    for s in pk["shape"]:
        f = s.split("~")
        if f[0] == "PAD": P.append((f[8], (float(f[2]) - ox) * .254, (float(f[3]) - oy) * .254, float(f[4]) * .254, float(f[5]) * .254, f[1], float(f[11] or 0)))
        if f[0] == "HOLE": H.append(((float(f[1]) - ox) * .254, (float(f[2]) - oy) * .254, float(f[3]) * .508))
    return P, H, pk["head"].get("c_para", {}).get("package", "")
ours = collections.defaultdict(list)
for p in pads: ours[p["ref"]].append(p)
def place_pt(x, y, r, X, Y):           # EasyEDA y down; CPL y up, counter-clockwise rotation
    a = math.radians(r); return X + x * math.cos(a) + y * math.sin(a), Y - x * math.sin(a) + y * math.cos(a)
worst = []; seen = set()
for ref, r in place.items():
    n = num[ref]; P, H, pkg = easy(n)
    X, Y = float(r["Mid X"][:-2]) - 100.0, -float(r["Mid Y"][:-2]) - 60.0; rot = float(r["Rotation"])
    off = []; bad = []
    for name, x, y, w, h, shp, pr in P:
        q = place_pt(x, y, rot, X, Y)
        near = min((o for o in ours[ref] if "F.Cu" in o["layers"] or "*.Cu" in o["layers"] or o["layers"][:1] == ["F.Cu"]), key=lambda o: math.dist(q, (o["x"], o["y"])))
        d = (q[0] - near["x"], q[1] - near["y"]); off.append(d)
        if near["pad"] != name: bad.append(f"{name}->{near['pad']}")
        if math.hypot(*d) > .1: bad.append(f"{name}:{d[0]:+.3f}/{d[1]:+.3f}")
    m = (sum(a for a, _ in off) / len(off), sum(b for _, b in off) / len(off))
    hol = []
    for x, y, dia in H:
        q = place_pt(x, y, rot, X, Y); c = [o for o in ours[ref] if o["type"] == "npth" or (o.get("drill") and not o["net"])]
        if c:
            o = min(c, key=lambda o: math.dist(q, (o["x"], o["y"]))); hol.append("%+.3f/%+.3f" % (q[0] - o["x"], q[1] - o["y"]))
        else: hol.append("no hole of ours")
    worst.append((math.hypot(*m), max(math.hypot(*d) for d in off), ref, n, rot, m, bad, hol, pkg))
for w in sorted(worst, reverse=True):
    if w[0] > .02 or w[1] > .1 or w[6] or w[7]: print(f"{w[2]:5s}{w[3]:10s} rot {w[4]:5g} mean {w[5][0]:+.3f}/{w[5][1]:+.3f} worst pad {w[1]:.3f}  {w[8]}  {w[6]}  holes {w[7]}")
print("parts:", len(worst), "with nothing to say:", sum(1 for w in worst if not (w[0] > .02 or w[1] > .1 or w[6] or w[7])))
