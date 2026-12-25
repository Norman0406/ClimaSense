"""Fresh private copy of an existing blind copy (same planted test, no results): python repeat_copy.py <run> <role of the source> <new role>"""
import datetime, hashlib, json, os, secrets, shutil, sys
from pathlib import Path
run, src, role = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3]
m = run / "calibration/copies.json"; ids = json.loads(m.read_text()); assert role not in ids, role
old = ids[src]; ids[role] = new = secrets.token_hex(4)
s, d = run / "blind" / old, run / "blind" / new
shutil.copytree(s, d, ignore=lambda p, n: [x for x in n if Path(p) == s and x in ("scratch", "RESULT.md")])
(d / "scratch").mkdir()
b = d / "BRIEF.md"; t = b.read_text(encoding="utf-8"); assert old in t
b.write_text(t.replace(old, new), encoding="utf-8", newline="\n")
h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
diff = [p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file() and h(p) != h(s / p.relative_to(d))]
left = [str(p.relative_to(d)) for p in d.rglob("*") if p.is_file() and p.suffix.lower() in (".md", ".txt", ".json", ".kicad_prl") and old in p.read_text(encoding="utf-8", errors="ignore")]
T = datetime.datetime(2026, 12, 25, 12, 0).timestamp()
with open(run / "calibration/copies.sha256", "a", encoding="utf-8", newline="\n") as out:
    for r, _, fs in os.walk(d, topdown=False):
        for x in fs:
            p = Path(r, x); out.write(h(p) + "  " + p.relative_to(run).as_posix() + "\n"); os.utime(p, (T, T))
        os.utime(r, (T, T))
m.write_text(json.dumps(ids, indent=1))
print(new, sum(1 for p in d.rglob("*") if p.is_file()), "files; differ from the source:", diff, "; old id left in:", left)
