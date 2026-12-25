"""Compare fresh JLCPCB drawings with the stored ones: number, title, pads, origin. usage: jlc_compare.py <fresh dir> <stored dir>"""
import json, sys
from pathlib import Path
def shape(p):
    r = json.loads(p.read_text(encoding="utf-8"))["result"]; d = r["packageDetail"]["dataStr"]
    pads = sorted(s for s in d["shape"] if s.startswith("PAD~"))
    # a pad's id (field 7) can change between saves without a change of geometry
    norm = sorted("~".join(x for i, x in enumerate(s.split("~")) if i not in (7, 12)) for s in pads)
    return r["lcsc"]["number"], r["title"], (d["head"]["x"], d["head"]["y"]), norm, r["packageDetail"].get("updateTime"), r.get("updateTime")
fresh, stored = Path(sys.argv[1]), Path(sys.argv[2]); bad = 0
for f in sorted(fresh.glob("*.json")):
    a = shape(f); assert a[0] == f.stem, f
    g = stored / f.name
    if not g.exists(): print(f.stem, a[1], "NOT STORED"); bad += 1; continue
    b = shape(g); diff = [n for n, x, y in zip(("number", "title", "origin", "pads"), a, b) if x != y]
    if diff: bad += 1
    print(f"{f.stem:10s} {a[1][:32]:32s} {len(a[3]):3d} pads  {'EQUAL' if not diff else 'DIFFERENT: ' + ', '.join(diff)}")
print("files", len(list(fresh.glob('*.json'))), "different", bad)
