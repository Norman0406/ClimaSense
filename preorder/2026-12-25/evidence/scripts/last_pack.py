"""Input folder and brief of the disposition review of the last causes, when no correction round is left:
[HEAD=<head file>] last_pack.py <run> <role> <export> <built pages checkout> <reports, comma separated> <F-ID>..."""
import json, os, re, shutil, subprocess, sys
from pathlib import Path
run, role, export, built = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3], Path(sys.argv[4]).resolve()
reports, ids = sys.argv[5].split(","), sys.argv[6:]
root = run.parents[1]; docs = root / "docs"; hw = docs / "hardware"; nw = built / "docs/hardware"
task = run / f"briefs/{role}.task.md"; task.write_text("see BRIEF.md\n", encoding="utf-8")
subprocess.run([sys.executable, str(run / "evidence/scripts/new_copy.py"), str(run), export, role, str(task)], check=True, cwd=run)
d = run / "blind" / json.loads((run / "calibration/copies.json").read_text())[role]
def put(src, dst):
    (d / dst).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(src, d / dst)
def clean(l): return "| " + " | ".join(c.strip() for c in l.strip().strip("|").split("|")[:6]) + " |"
for f in ("rev-2.0-bring-up.md", "rev-2.0-unpowered.md", "rev-2.0-unpowered.csv", "rev-2.0-case.md", "ordering.md"): put(nw / f, f"plan/{f}")
for f in built.glob("hardware/rev-2.0/fab/*otes*.pdf"): put(f, f"plan/{f.name}")
put(built / "hardware/rev-2.0/tools/gen_order_notes.py", "plan/gen_order_notes.py")
if "HEAD" not in os.environ: put(run / "analysis/LOSS-COMPARISON.md", "reports/LOSS-COMPARISON.md")
else: put(nw / "rev-2.0-preorder-check-2026-12-24.md", "plan/rev-2.0-preorder-check-2026-12-24.md")
put(hw / "review-policy.md", "policy/review-policy.md")
secs = re.split(r"(?m)^(?=## )", (docs / "decisions.md").read_text(encoding="utf-8"))
keep = [s for s in secs if re.match(r"## (Rev 2\.0|Revision 2\.0|Revision 1\.0 hardware|Recording)", s)]
(d / "policy/decisions-rev-2.0.md").write_text("# Recorded requirements, decisions and accepted risks (extract of the project's decision log)\n\n" + "".join(keep), encoding="utf-8", newline="\n")
for n in reports: put(run / f"findings/{n}.md", f"reports/{n}.md")
r = (run / "findings/FINDINGS.md").read_text(encoding="utf-8").split("\n")
i = next(k for k, l in enumerate(r) if l.startswith("| ID |"))
rows = [clean(l) for l in r[i:] if re.match(r"\| ?(ID|---)", l) or (l.startswith("|") and l.split("|")[1].strip() in ids)]
assert len(rows) == len(ids) + 2, len(rows)
(d / "FINDINGS.md").write_text("# Causes in scope\n\nPriority is the first triage, \"Verified\" the result of a check so far. Reports are in `reports/`.\n\n" + "\n".join(rows) + "\n", encoding="utf-8", newline="\n")
t = (run / "analysis/DISPOSITIONS.md").read_text(encoding="utf-8")
sec = [s for s in re.split(r"(?m)^(?=## )", t) if s.startswith("## Last reviews")][-1]
(d / "DISPOSITIONS.md").write_text("# Proposed dispositions\n\n" + sec, encoding="utf-8", newline="\n")
ag = (root / ".agents/skills/preorder-check/agents.md").read_text(encoding="utf-8")
nof = ag.split("## Normal operation first")[1].split("## Independent disposition reviewer")[0].strip()
q = ag.split("## Independent disposition reviewer")[1].split("## Red team")[0]
q = "\n".join(re.sub(r"^> ?", "", x) for x in q.split("\n") if x.startswith(">"))
q = q.replace("<INPUTS>", f"the folder `{d}`").replace("<ASSEMBLED_COUNT>", "2").replace("<RESULT>", f"`{d}\\RESULT.md`")
b = (run / os.environ.get("HEAD", "briefs/disposition-last.head.md")).read_text(encoding="utf-8").replace("<DIR>", str(d)).replace("<NOF>", nof).replace("<TASK>", q).replace("<IDS>", ", ".join(ids))
(d / "BRIEF.md").write_text(b, encoding="utf-8", newline="\n"); (run / f"briefs/{role}.md").write_text(b, encoding="utf-8", newline="\n"); task.unlink()
print(d, len(ids), "causes", len(b), "characters"); print(sorted(x.relative_to(d).as_posix() for x in d.glob("plan-*/*")))
