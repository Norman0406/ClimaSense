"""Input folder and brief of the prosecutor: prosecutor_pack.py <run> <built docs dir> <candidate commit> <export> <closing log folder>"""
import json, re, shutil, subprocess, sys
from pathlib import Path
run, built, cand, export, logs, role = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), *sys.argv[3:6], "prosecutor"
root = run.parents[1]; docs = root / "docs"; hw = docs / "hardware"
task = run / f"briefs/{role}.task.md"; task.write_text("see BRIEF.md\n", encoding="utf-8")
subprocess.run([sys.executable, str(run / "evidence/scripts/new_copy.py"), str(run), export, role, str(task)], check=True, cwd=run)
d = run / "blind" / json.loads((run / "calibration/copies.json").read_text())[role]
def put(src, dst):
    (d / dst).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(src, d / dst)
for f in ("rev-2.0-bring-up.md", "rev-2.0-unpowered.md", "rev-2.0-unpowered.csv", "rev-2.0-case.md", "ordering.md", "rev-2.0.md", "rev-2.0-system.md"): put(hw / f, f"plan/{f}")
for f in ("ordering.md", "rev-2.0-system.md"): put(built / f, f"plan/{f}")  # with the header and the section this run adds
put(hw / "review-policy.md", "policy/review-policy.md")
secs = re.split(r"(?m)^(?=## )", (docs / "decisions.md").read_text(encoding="utf-8"))
(d / "policy/decisions-rev-2.0.md").write_text("# Recorded requirements, decisions and accepted risks (extract of the project's decision log)\n\n" + "".join(s for s in secs if re.match(r"## (Rev 2\.0|Revision 2\.0|Revision 1\.0 hardware|Recording)", s)), encoding="utf-8", newline="\n")
for f in built.glob("rev-2.0-preorder-*2026-12-24.md"): put(f, f"draft/{f.name}")
put(run / "findings/FINDINGS.md", "record/FINDINGS.md"); put(run / "analysis/DISPOSITIONS.md", "record/DISPOSITIONS.md")
for f in ("CHECKLIST.md", "TEXT-CORRECTIONS.md", "CORNERS.md", "LOSS-COMPARISON.md"): put(run / "analysis" / f, f"record/{f}")
old = subprocess.run(["git", "-C", str(root), "show", "f6cc6ee:docs/hardware/ordering.md"], capture_output=True, check=True).stdout.decode("utf-8")
q = re.findall(r"^  > (.+)$", old.replace("\r", ""), flags=re.M); assert [len(x) for x in q] == [2399, 4229], [len(x) for x in q]
(d / "record/former-remarks.md").write_text("# The two order remarks before 25 December (too long for JLCPCB's form)\n\n## PCB remark\n\n" + q[0] + "\n\n## Assembly remark\n\n" + q[1] + "\n", encoding="utf-8", newline="\n")
n = 0
for f in sorted((run / "findings").glob("*.md")):
    if re.match(r"(verified-|claims-verified-|clean-|final-|lead-|loss-|redteam-|disposition-)", f.name): put(f, f"reports/{f.name}"); n += 1
for x in (run / "order").iterdir(): put(x, f"order-files/{x.name}")
for f in (logs,):
    for x in (run / "evidence" / f).glob("*"):
        if x.is_file() and x.suffix in (".txt", ".log") and x.stat().st_size < 400000: put(x, f"logs/{f}/{x.name}")
b = (run / "briefs/prosecutor.head.md").read_text(encoding="utf-8").replace("<DIR>", str(d)).replace("<CAND>", cand)
(d / "BRIEF.md").write_text(b, encoding="utf-8", newline="\n"); (run / f"briefs/{role}.md").write_text(b, encoding="utf-8", newline="\n"); task.unlink()
print(d, n, "reports", len(b), "characters")
