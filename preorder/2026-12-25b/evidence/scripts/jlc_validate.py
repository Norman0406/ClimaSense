"""Validate saved EasyEDA records: number inside, title, pads, file date. Usage: jlc_validate.py <bom> <src jlc> [<dst jlc>]"""
import csv, json, sys, shutil, hashlib, datetime
from pathlib import Path
bom, src = Path(sys.argv[1]), Path(sys.argv[2])
dst = Path(sys.argv[3]) if len(sys.argv) > 3 else None
bad = 0
for r in csv.DictReader(open(bom, encoding="utf-8")):
    n = r["LCSC Part #"]; f = src / f"{n}.json"
    if not f.exists(): print(n, "MISSING"); bad += 1; continue
    raw = f.read_bytes(); d = json.loads(raw)["result"]
    pk = d["packageDetail"]; shapes = pk["dataStr"]["shape"]
    pads = [s.split("~") for s in shapes if s.startswith("PAD")]
    num = (d.get("lcsc") or {}).get("number") or (d["dataStr"]["head"].get("c_para") or {}).get("Supplier Part")
    ok = num == n and pads
    bad += not ok
    when = datetime.datetime.fromtimestamp(f.stat().st_mtime).strftime("%m-%d %H:%M")
    print(f"{n:10s} {'ok ' if ok else 'BAD'} lcsc={num} title={d.get('title')!r} pkg={pk['title']!r} pads={len(pads)} updated={pk.get('updateTime') or pk.get('updated_at')} saved={when} sha={hashlib.sha256(raw).hexdigest()[:12]} | BOM {r['Comment']}")
    if dst and ok: dst.mkdir(exist_ok=True); shutil.copy2(f, dst / f.name)
print("bad:", bad)
