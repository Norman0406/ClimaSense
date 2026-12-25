"""Folder and brief for the check of the late findings and their dispositions: python late_pack.py <run> <role>"""
import json, re, shutil, subprocess, sys
from pathlib import Path
run, role = Path(sys.argv[1]).resolve(), sys.argv[2]
root = run.parents[1]; docs = root / "docs"; hw = docs / "hardware"
task = run / f"briefs/{role}.task.md"; task.write_text("see BRIEF.md\n", encoding="utf-8")
subprocess.run([sys.executable, str(run / "evidence/scripts/new_copy.py"), str(run), "clean-6", role, str(task)], check=True, cwd=run)
d = run / "blind" / json.loads((run / "calibration/copies.json").read_text())[role]
def put(src, dst): (d / dst).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(src, d / dst)
for f in ("rev-2.0-bring-up.md", "rev-2.0-unpowered.md", "rev-2.0-case.md", "ordering.md"): put(hw / f, f"plan/{f}")
put(hw / "review-policy.md", "policy/review-policy.md")
secs = re.split(r"(?m)^(?=## )", (docs / "decisions.md").read_text(encoding="utf-8"))
(d / "policy/decisions-rev-2.0.md").write_text("# Recorded requirements, decisions and accepted risks (extract of the project's decision log)\n\n" + "".join(s for s in secs if re.match(r"## (Rev 2\.0|Revision 2\.0|Revision 1\.0 hardware|Recording)", s)), encoding="utf-8", newline="\n")
for f in ("redteam-3", "final-circuit-c5", "final-footprints-c5", "final-assembly-c5", "final-layout-c5", "final-bom-c5", "loss-operation", "loss-assembly", "verified-second-a", "verified-second-b", "disposition-1"):
    put(run / f"findings/{f}.md", f"reports/{f}.md")
old = ["F401", "F402", "F406", "F407", "F411", "F412", "F414", "F415", "F422", "F446", "F449", "F464", "F517"]
r = (run / "findings/FINDINGS.md").read_text(encoding="utf-8").split("\n")
rows = [l for l in r if re.match(r"\| F5(19|2\d|3\d) ", l) or l[2:6] in old and l.startswith("| F")]
(d / "FINDINGS.md").write_text("# Late findings (F519 to F535) and the older causes a late review rated again\n\n| ID | Prio | Cause | Source | Earlier | Verified | Disposition |\n|---|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n", encoding="utf-8", newline="\n")
s = (run / "analysis/DISPOSITIONS.md").read_text(encoding="utf-8")
(d / "DISPOSITIONS.md").write_text("# Proposed dispositions of the late findings" + s.split("## Late findings: the eight reviews of the last candidate")[1], encoding="utf-8", newline="\n")
put(run / "analysis/LOSS-COMPARISON.md", "LOSS-COMPARISON.md")
diff = subprocess.run(["git", "-C", str(root), "diff", "6eee0c5", "51b6e13", "--", "docs"], capture_output=True, text=True, encoding="utf-8", check=True).stdout
(d / "text-round.patch").write_text(diff, encoding="utf-8", newline="\n")
ag = (root / ".agents/skills/preorder-check/agents.md").read_text(encoding="utf-8")
nof = ag.split("## Normal operation first")[1].split("## Independent disposition reviewer")[0].strip()
q = ag.split("## Independent disposition reviewer")[1].split("## Red team")[0]
q = "\n".join(re.sub(r"^> ?", "", x) for x in q.split("\n") if x.startswith(">"))
q = q.replace("<INPUTS>", f"the folder `{d}`").replace("<ASSEMBLED_COUNT>", "2").replace("<RESULT>", f"`{d}\\RESULT.md`")
b = (run / "briefs/late.head.md").read_text(encoding="utf-8")
b = b.replace("<DIR>", str(d)).replace("<NOF>", nof).replace("<TASK>", q).replace("<RATING>", (run / "briefs/rating-rule.md").read_text(encoding="utf-8").strip())
(d / "BRIEF.md").write_text(b, encoding="utf-8", newline="\n"); (run / f"briefs/{role}.md").write_text(b, encoding="utf-8", newline="\n"); task.unlink()
print(d.name, len(rows), "rows,", len(b), "characters")
