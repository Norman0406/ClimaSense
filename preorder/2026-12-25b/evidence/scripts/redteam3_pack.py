"""Folder of the third red team: redteam3_pack.py <run> <export now> <export before> <commit before>
The changed working instructions are given as pairs of before and after, links and reasons in the decision log left out."""
import difflib, json, re, shutil, subprocess, sys
from pathlib import Path
run, now, before, old = Path(sys.argv[1]).resolve(), *sys.argv[2:5]
root = run.parents[1]
subprocess.run([sys.executable, str(run / "evidence/scripts/new_copy.py"), str(run), now, "redteam-3", str(run / "briefs/redteam-3.task.md")], check=True, cwd=run)
d = run / "blind" / json.loads((run / "calibration/copies.json").read_text())["redteam-3"]
shutil.copytree(run / before, d / "before")
F = [("ordering.md", "Ordering and rail removal"), ("rev-2.0-bring-up.md", "Bring-up"), ("rev-2.0-case.md", "Case assembly"),
     ("rev-2.0-unpowered.md", "Unpowered check, explanations"), ("rev-2.0-unpowered.csv", "Unpowered check, reading sheet")]
g = lambda c, f: subprocess.run(["git", "-C", str(root), "show", f"{c}:docs/hardware/{f}"], capture_output=True, check=True).stdout.decode("utf-8").replace("\r\n", "\n").split("\n")
s = lambda L: re.sub(r"(!?)\[([^\]]+)\]\([^)]*\)", r"[\2]", "\n".join(L))
t, n = "# Working instructions: every changed place, before and after\n", 0
for f, name in F:
    a, b = g(old, f), g("HEAD", f)
    ops = [o for o in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o[0] != "equal"]
    if ops: t += f"\n## {name}\n"
    for _, i, j, k, l in ops:
        n += 1; t += f"\n### Change {n}\n\n**Before:**\n\n{s(a[i:j]) or '(nothing)'}\n\n**After:**\n\n{s(b[k:l]) or '(nothing)'}\n"
(d / "INSTRUCTION-CHANGES.md").write_text(t, encoding="utf-8", newline="\n")
for f, _ in F[1:]:   # the ordering page in full is history and earlier verdicts
    (d / "instructions").mkdir(exist_ok=True); (d / "instructions" / f).write_text(s(g("HEAD", f)), encoding="utf-8", newline="\n")
print(d.name, n, "changes", len(t), "characters")
