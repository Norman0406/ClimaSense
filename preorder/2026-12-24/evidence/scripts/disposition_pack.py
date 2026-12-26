"""Input folder and brief of the independent disposition review: python disposition_pack.py <run> <role> (role e.g. disposition-1)"""
import re, shutil, subprocess, sys
from pathlib import Path
run, role = Path(sys.argv[1]).resolve(), sys.argv[2]
root = run.parents[1]; docs = root / "docs"; hw = docs / "hardware"
task = run / f"briefs/{role}.task.md"; task.write_text("see BRIEF.md\n", encoding="utf-8")
subprocess.run([sys.executable, str(run / "evidence/scripts/new_copy.py"), str(run), "clean", role, str(task)], check=True, cwd=run)
import json
d = run / "blind" / json.loads((run / "calibration/copies.json").read_text())[role]
def put(src, dst):
    (d / dst).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(src, d / dst)
for f in ("rev-2.0-bring-up.md", "rev-2.0-unpowered.md", "rev-2.0-unpowered.csv", "rev-2.0-case.md", "ordering.md"): put(hw / f, f"plan/{f}")
put(hw / "review-policy.md", "policy/review-policy.md")
# accepted risks and requirements of revision 2.0, as recorded
t = (docs / "decisions.md").read_text(encoding="utf-8")
secs = re.split(r"(?m)^(?=## )", t)
keep = [s for s in secs if re.match(r"## (Rev 2\.0|Revision 2\.0|Revision 1\.0 hardware|Recording)", s)]
(d / "policy/decisions-rev-2.0.md").write_text("# Recorded requirements, decisions and accepted risks (extract of the project's decision log)\n\n" + "".join(keep), encoding="utf-8", newline="\n")
for f in sorted((run / "findings").glob("*.md")):
    if re.match(r"(verified-|claims-verified-|clean-|lead-findings)", f.name): put(f, f"reports/{f.name}")
r = (run / "findings/FINDINGS.md").read_text(encoding="utf-8").split("\n")
i = next(k for k, l in enumerate(r) if l.startswith("| ID |"))
rows = [l for l in r[i:] if l.startswith("|")]
rows = [l.replace(' ("remaining limits"; the copper there was planted)', "") for l in rows]   # no word about test faults
rows = ["| " + " | ".join(c.strip() for c in l.strip().strip("|").split("|")[:6]) + " |" for l in rows]
(d / "FINDINGS.md").write_text("# Findings by cause\n\nPriority is the first triage, \"Verified\" the result of the check by a second model. Reports are in `reports/`. A source named without a file there is an earlier blind report; its point is contained in the verifying report.\n\n" + "\n".join(rows) + "\n", encoding="utf-8", newline="\n")
for f in sorted((run / "analysis/order-notes").glob("*")): put(f, f"order-notes/{f.name}")
put(run / "evidence/jlc-order-page/README.md", "order-notes/JLCPCB-REMARK-FIELDS.md")
put(run / "analysis/DISPOSITIONS.md", "DISPOSITIONS.md"); put(run / "analysis/TEXT-CORRECTIONS.md", "TEXT-CORRECTIONS.md"); put(run / "analysis/corrections.patch", "corrections.patch")
ag = (root / ".agents/skills/preorder-check/agents.md").read_text(encoding="utf-8")
nof = ag.split("## Normal operation first")[1].split("## Independent disposition reviewer")[0].strip()
q = ag.split("## Independent disposition reviewer")[1].split("## Red team")[0]
q = "\n".join(re.sub(r"^> ?", "", x) for x in q.split("\n") if x.startswith(">"))
q = q.replace("<INPUTS>", f"the folder `{d}`").replace("<ASSEMBLED_COUNT>", "2").replace("<RESULT>", f"`{d}\\RESULT.md`")
b = (run / "briefs/disposition.head.md").read_text(encoding="utf-8").replace("<DIR>", str(d)).replace("<NOF>", nof).replace("<TASK>", q)
(d / "BRIEF.md").write_text(b, encoding="utf-8", newline="\n"); (run / f"briefs/{role}.md").write_text(b, encoding="utf-8", newline="\n"); task.unlink()
print(d.name, len(rows) - 2, "causes", len(b), "characters;", sum(1 for _ in d.rglob("*.md")), "md files")
