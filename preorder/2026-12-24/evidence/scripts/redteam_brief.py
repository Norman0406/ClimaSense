"""Task text of a red team on instruction changes: redteam_brief.py <repo> <old commit> <head brief> <out>"""
import difflib, re, subprocess, sys
from pathlib import Path
repo, old, head, out = Path(sys.argv[1]).resolve(), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
F = [("ordering.md", "Ordering and rail removal instructions"), ("rev-2.0-bring-up.md", "Bring-up instructions"), ("rev-2.0-case.md", "Case assembly instructions"),
     ("rev-2.0-unpowered.md", "Unpowered check, explanations"), ("rev-2.0-unpowered.csv", "Unpowered check, reading sheet")]
g = lambda c, f: subprocess.run(["git", "-C", str(repo), "show", f"{c}:docs/hardware/{f}"], capture_output=True, check=True).stdout.decode("utf-8").replace("\r\n", "\n").split("\n")
s = lambda L: re.sub(r"(!?)\[([^\]]+)\]\([^)]*\)", r"[\2]", "\n".join(L))
t = head.read_text(encoding="utf-8").split("# Changes")[0] + "# Changes\n"
n = 0
for f, name in F:
    a, b = g(old, f), g("HEAD", f)
    ops = [o for o in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o[0] != "equal"]
    if ops: t += f"\n### {name}\n"
    for _, i, j, k, l in ops:
        n += 1; t += f"\n**Change {n}, before:**\n\n{s(a[i:j])}\n\n**Change {n}, after:**\n\n{s(b[k:l])}\n"
def sec(f, start, end):
    L = g("HEAD", f); i = next(x for x, y in enumerate(L) if y.startswith(start)); j = next(x for x in range(i + 1, len(L)) if L[x].startswith(end)); return s(L[i:j])
t += "\n# Unchanged text around them\n"
t += "\n**Unpowered check, meter section and first rows**\n\n" + sec("rev-2.0-unpowered.md", "## 2", "## 4") + "\n"
t += "\n**Case, putting it together**\n\n" + sec("rev-2.0-case.md", "## Putting it together", "## Desk easel") + "\n"
t += "\n**Conditions before unattended use**\n\n" + sec("rev-2.0-bring-up.md", "    1. Every supervised test on this page", "    MQTT is not encrypted") + "\n"
out.write_text(t, encoding="utf-8", newline="\n"); print(n, "changes,", len(t), "characters")
