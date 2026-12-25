"""Release a prepared private copy: counts of differences only (never names), brief, scratch folder, neutral dates, hashes.
usage: python finalize_copy.py <run> <role> [<role> ...]"""
import datetime, hashlib, json, os, subprocess, sys
from pathlib import Path
run = Path(sys.argv[1]).resolve()
ids = json.loads((run / "calibration/copies.json").read_text())
S = run.parents[1] / ".agents/skills/preorder-check"
h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
tree = lambda d: {p.relative_to(d).as_posix(): h(p) for p in d.rglob("*") if p.is_file()}
clean = tree(run / "clean")
T = datetime.datetime(2026, 12, 25, 12, 0).timestamp()
log = run / "calibration/copies.sha256"
for role in sys.argv[2:]:
    d = run / "blind" / ids[role]
    assert not (d / "BRIEF.md").exists(), role
    t = tree(d)
    odd = [x for x in t if x.lower().endswith((".kicad_prl", ".bak", ".lck", ".pyc", ".tmp", ".orig")) or "backup" in x.lower() or "#auto" in x.lower()]
    print(role, "files", len(t), "changed", sum(t[k] != clean[k] for k in t if k in clean), "added", len(set(t) - set(clean)),
          "missing", len(set(clean) - set(t)), "leftovers", len(odd))
    if odd or t == clean:
        print("  NOT RELEASED"); continue
    subprocess.run([sys.executable, str(run / "evidence/scripts/blind_brief.py"), str(S / "agents.md"), str(S / "checklist.md"), role, str(d)], check=True, stdout=subprocess.DEVNULL)
    (d / "scratch").mkdir()
    with open(log, "a", encoding="utf-8", newline="\n") as out:
        for r, _, fs in os.walk(d, topdown=False):
            for x in fs:
                p = Path(r, x)
                out.write(h(p) + "  " + p.relative_to(run).as_posix() + "\n")
                os.utime(p, (T, T))
            os.utime(r, (T, T))
