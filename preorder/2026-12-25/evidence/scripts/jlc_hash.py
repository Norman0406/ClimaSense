"""Hash of what check_fab.py reads of a stored EasyEDA record (title, origin, pads, holes), to compare with the same hash taken in a real browser."""
import json,sys,hashlib,pathlib
for f in sorted(pathlib.Path(sys.argv[1]).glob("C*.json")):
    d=json.loads(f.read_text(encoding="utf-8"))["result"]; p=d["packageDetail"]
    s="\n".join(sorted(x for x in p["dataStr"]["shape"] if x.split("~")[0] in("PAD","HOLE")))
    h=p["dataStr"]["head"]
    print(f.stem,p.get("updateTime"),hashlib.sha256(f'{p["title"]}|{h["x"]}|{h["y"]}\n{s}'.encode()).hexdigest()[:16],p["title"])
