"""Folder and brief for the check of the last findings and their dispositions: python last_pack.py <run> <role> <clean copy>"""
import json, re, shutil, subprocess, sys
from pathlib import Path
run, role = Path(sys.argv[1]).resolve(), sys.argv[2]
root = run.parents[1]; docs = root / "docs"; hw = docs / "hardware"
task = run / f"briefs/{role}.task.md"; task.write_text("see BRIEF.md\n", encoding="utf-8")
subprocess.run([sys.executable, str(run / "evidence/scripts/new_copy.py"), str(run), sys.argv[3], role, str(task)], check=True, cwd=run)
d = run / "blind" / json.loads((run / "calibration/copies.json").read_text())[role]
def put(src, dst): (d / dst).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(src, d / dst)
for f in ("rev-2.0-bring-up.md", "rev-2.0-unpowered.md", "rev-2.0-case.md", "ordering.md"): put(hw / f, f"plan/{f}")
put(hw / "review-policy.md", "policy/review-policy.md")
secs = re.split(r"(?m)^(?=## )", (docs / "decisions.md").read_text(encoding="utf-8"))
(d / "policy/decisions-rev-2.0.md").write_text("# Recorded requirements, decisions and accepted risks (extract of the project's decision log)\n\n" + "".join(s for s in secs if re.match(r"## (Rev 2\.0|Revision 2\.0|Revision 1\.0 hardware|Recording)", s)), encoding="utf-8", newline="\n")
for f in ("text-reader", "prosecutor", "late-check", "disposition-1"): put(run / f"findings/{f}.md", f"reports/{f}.md")
r = (run / "findings/FINDINGS.md").read_text(encoding="utf-8").split("\n")
rows = [l for l in r if re.match(r"\| F\d+ ", l) and int(l[3:6]) >= 538]
(d / "FINDINGS.md").write_text("# The last findings (F538 and later)\n\n| ID | Prio | Cause | Source | Earlier | Verified | Disposition |\n|---|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n", encoding="utf-8", newline="\n")
s = (run / "analysis/DISPOSITIONS.md").read_text(encoding="utf-8")
(d / "DISPOSITIONS.md").write_text("# Proposed dispositions of the last findings\n\n## The fresh reader's points" + s.split("## The fresh reader's points")[1], encoding="utf-8", newline="\n")
diff = subprocess.run(["git", "-C", str(root), "diff", "51b6e13", "HEAD", "--", "docs/hardware/ordering.md", "docs/hardware/rev-2.0-bring-up.md", "docs/hardware/rev-2.0-unpowered.md", "docs/hardware/rev-2.0-case.md", "docs/hardware/next-revision.md", "docs/decisions.md"], capture_output=True, text=True, encoding="utf-8", check=True).stdout
put(run / "analysis/draft/report.md", "draft-report.md"); put(run / "evidence/closing-2/check_order_remarks.log", "checks/check_order_remarks.log")
for f in ("point_checks", "five_volt_neighbours"):
    put(run / f"evidence/scripts/{f}.py", f"checks/{f}.py"); put(run / f"evidence/closing-2/{f}.txt", f"checks/{f}.txt")
(d / "text-changes.patch").write_text(diff, encoding="utf-8", newline="\n")
ag = (root / ".agents/skills/preorder-check/agents.md").read_text(encoding="utf-8")
nof = ag.split("## Normal operation first")[1].split("## Independent disposition reviewer")[0].strip()
q = ag.split("## Independent disposition reviewer")[1].split("## Red team")[0]
q = "\n".join(re.sub(r"^> ?", "", x) for x in q.split("\n") if x.startswith(">"))
q = q.replace("<INPUTS>", f"the folder `{d}`").replace("<ASSEMBLED_COUNT>", "2").replace("<RESULT>", f"`{d}\\RESULT.md`")
b = (run / "briefs/last.head.md").read_text(encoding="utf-8")
b = b.replace("<DIR>", str(d)).replace("<NOF>", nof).replace("<TASK>", q).replace("<RATING>", (run / "briefs/rating-rule.md").read_text(encoding="utf-8").strip())
(d / "BRIEF.md").write_text(b, encoding="utf-8", newline="\n"); (run / f"briefs/{role}.md").write_text(b, encoding="utf-8", newline="\n"); task.unlink()
print(d.name, len(rows), "rows,", len(b), "characters")
