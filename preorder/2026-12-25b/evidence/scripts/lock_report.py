"""Lock a blind report: copy RESULT.md to findings/blind-<role>.md, record its hash, and check the supplied files are unchanged.
usage: python lock_report.py <run> <role>"""
import hashlib, json, sys, time
from pathlib import Path
run, role = Path(sys.argv[1]), sys.argv[2]
i = json.loads((run / "calibration/copies.json").read_text())[role]
b = (run / "blind" / i / "RESULT.md").read_bytes()
h = hashlib.sha256(b).hexdigest()
(run / "findings" / f"blind-{role}.md").write_bytes(b)
with open(run / "findings/LOCKED.md", "a", encoding="utf-8", newline="\n") as f:
    f.write(f"- blind-{role}.md, {len(b)} bytes, SHA-256 {h}, locked {time.strftime('%Y-%m-%d %H:%M')}\n")
bad = 0
for line in (run / "calibration/copies.sha256").read_text(encoding="utf-8").splitlines():
    s, p = line[:64], line[66:]
    if p.startswith(f"blind/{i}/"):
        q = run / p
        bad += not q.exists() or hashlib.sha256(q.read_bytes()).hexdigest() != s
print(role, h[:16], len(b), "supplied files changed:", bad)
