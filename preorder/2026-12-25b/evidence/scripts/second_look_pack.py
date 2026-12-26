"""Private copy and brief for the second look at every cause: does it break a binding requirement? python second_look_pack.py <run> <export> <role>"""
import json, re, shutil, subprocess, sys
from pathlib import Path
run, exp, role = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3]
task = run / f"briefs/{role}.md"
head = (run / "briefs/second-look.head.md").read_text(encoding="utf-8").replace("<RULE>", (run / "briefs/rating-rule.md").read_text(encoding="utf-8").replace("# Rating rule\n\n", "").strip())
task.write_text(head, encoding="utf-8", newline="\n")
subprocess.run([sys.executable, str(run / "evidence/scripts/new_copy.py"), str(run), exp, role, str(task)], check=True, cwd=run)
d = run / "blind" / json.loads((run / "calibration/copies.json").read_text())[role]
rows = []
for l in (run / "findings/FINDINGS.md").read_text(encoding="utf-8").split("\n"):
    m = re.match(r"\| (F\d+) \| ([^|]*) \| ([^|]*) \| ([^|]*) \|", l)
    if not m: continue
    src = ", ".join(s.strip() for s in m[4].split(",") if re.match(r"\s*(clean-|claims-)", s)) or "-"
    cause = re.sub(r"\s*Reviewer'?s? (check|change|option).*$", "", m[3].strip())
    rows.append(f"| {m[1]} | {cause} | {re.sub(r' .[ABC] there.', '', src).replace('claims-', 'claims-verified-')} |")
(d / "CAUSES.md").write_text("# Causes collected so far\n\nThe order means nothing. No priority is given on purpose. \"Report\" names a file in `reports/` where one exists.\n\n| ID | Cause | Report |\n|---|---|---|\n" + "\n".join(rows) + "\n", encoding="utf-8", newline="\n")
(d / "reports").mkdir()
for f in sorted((run / "findings").glob("*.md")):
    if re.match(r"(claims-verified-|clean-)", f.name): shutil.copyfile(f, d / "reports" / f.name)
b = (d / "BRIEF.md"); t = b.read_text(encoding="utf-8")
m = re.search(r"a priority \(A: credible hazard.*?consistency\)", t, re.S)
if m: t = t.replace(m[0], "a priority (A, B or C by the rating rule\nbelow)"); b.write_text(t, encoding="utf-8", newline="\n")
print(d.name, len(rows), "causes;", sum(1 for _ in (d / "reports").iterdir()), "reports;", len(t), "characters")
