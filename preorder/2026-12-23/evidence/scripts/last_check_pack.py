"""Input folder of the check of the prosecutor's points: last_check_pack.py <run>  (role last-check)"""
import json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
run, role = Path(sys.argv[1]).resolve(), "last-check"
root = run.parents[1]; docs = root / "docs"; hw = docs / "hardware"
b0 = (run / "briefs/last-check.head.md").read_text(encoding="utf-8")
task = run / f"briefs/{role}.task.md"; task.write_text("see BRIEF.md\n", encoding="utf-8")
F = ("rev-2.0-bring-up.md", "rev-2.0-unpowered.md", "rev-2.0-unpowered.csv", "rev-2.0-case.md", "ordering.md")
with tempfile.TemporaryDirectory() as t:
    for s in ("a", "b"):
        (Path(t) / s / "docs/hardware").mkdir(parents=True)
        for f in F: shutil.copyfile(hw / f, Path(t) / s / "docs/hardware" / f)
    subprocess.run([sys.executable, str(run / "evidence/scripts/apply_text5.py"), str(Path(t) / "b"), "--write"], check=True)
    diff = subprocess.run(["git", "diff", "--no-index", "--word-diff=plain", "-U0", "a", "b"], cwd=t, capture_output=True).stdout
    plan = {f: (Path(t) / "b/docs/hardware" / f).read_bytes() for f in F}
subprocess.run([sys.executable, str(run / "evidence/scripts/new_copy.py"), str(run), "clean-3", role, str(task)], check=True, cwd=run)
d = run / "blind" / json.loads((run / "calibration/copies.json").read_text())[role]
def put(src, dst):
    (d / dst).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(src, d / dst)
(d / "plan").mkdir()
for f, x in plan.items(): (d / "plan" / f).write_bytes(x)
(d / "CHANGES.diff").write_bytes(diff)
put(hw / "rev-2.0.md", "plan/rev-2.0.md"); put(hw / "review-policy.md", "policy/review-policy.md")
secs = re.split(r"(?m)^(?=## )", (docs / "decisions.md").read_text(encoding="utf-8"))
(d / "policy/decisions-rev-2.0.md").write_text("# Recorded requirements, decisions and accepted risks (extract of the project's decision log)\n\n" + "".join(s for s in secs if re.match(r"## (Rev 2\.0|Revision 2\.0|Revision 1\.0 hardware|Recording)", s)), encoding="utf-8", newline="\n")
for f in ("rev-2.0-recovery.md", "rev-2.0-recovery.py"): put(docs / "research" / f, f"study/{f}")
put(run / "findings/prosecutor.md", "PROSECUTOR.md"); put(run / "analysis/PROSECUTOR-ANSWERS.md", "ANSWERS.md")
for n in ("verify-power", "disposition-2", "redteam-1", "redteam-2", "redteam-3", "claims-verified-02"): put(run / f"findings/{n}.md", f"reports/{n}.md")
b = b0.replace("<DIR>", str(d)); (d / "BRIEF.md").write_text(b, encoding="utf-8", newline="\n"); (run / f"briefs/{role}.md").write_text(b, encoding="utf-8", newline="\n"); task.unlink()
print(d, len(diff), "bytes diff", len(b), "characters")
