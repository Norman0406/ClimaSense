"""Make a private copy of an export for a blind role: python new_copy.py <run> <export> <role> [<task file>]"""
import datetime, hashlib, json, os, secrets, shutil, subprocess, sys
from pathlib import Path
run, exp, role = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3]
m = run / "calibration/copies.json"
ids = json.loads(m.read_text())
assert role not in ids, role
ids[role] = secrets.token_hex(4)
d = run / "blind" / ids[role]
shutil.copytree(run / exp, d)
S = run.parents[1] / ".agents/skills/preorder-check"
subprocess.run([sys.executable, str(run / "evidence/scripts/blind_brief.py"), str(S / "agents.md"), str(S / "checklist.md"), role, str(d), *sys.argv[4:]], check=True)
(d / "scratch").mkdir()
T = datetime.datetime(2026, 12, 25, 12, 0).timestamp()
with open(run / "calibration/copies.sha256", "a", encoding="utf-8", newline="\n") as out:
    for r, _, fs in os.walk(d, topdown=False):
        for x in fs:
            p = Path(r, x)
            out.write(hashlib.sha256(p.read_bytes()).hexdigest() + "  " + p.relative_to(run).as_posix() + "\n")
            os.utime(p, (T, T))
        os.utime(r, (T, T))
m.write_text(json.dumps(ids, indent=1))
