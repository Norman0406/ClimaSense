"""Write BRIEF.md into a reviewer's private copy.

usage: python blind_brief.py <agents.md> <checklist.md> <area> <copy dir> [<file with the task text>]
"""
import re, sys
from pathlib import Path

ag, ck = (Path(p).read_text(encoding="utf-8") for p in sys.argv[1:3])
area, d = re.sub(r"^final-|-c5$", "", sys.argv[3]), Path(sys.argv[4]).resolve()   # final-<area>[-c5]: the blind review of phase 10


def quote(t):
    return "\n".join(re.sub(r"^> ?", "", x) for x in t.split("\n") if x.startswith(">"))


common = quote(ag.split("## Blind review instructions")[1].split("## Source gatherer")[0])
common = common.replace("<INPUT>", str(d)).replace("<ASSEMBLED_COUNT>", "2").replace("<RESULT>", str(d / "RESULT.md"))
search = ("Start every search in the input folder named here itself, never in a folder above it. A search from\n"
          "above skips these files without a message, so an empty result there proves nothing.")
sheets = ("In your assigned result include each distinct datasheet finding, including matches, gaps and\n"
          "rejected options. Give the part, value or missing bound, conditions and source page or figure.")
assert search.split("\n")[0] in ag and sheets.split("\n")[0] in ag
secs = {m[1]: m[0].strip() for m in re.finditer(r"## (\d+)\. .*?(?=\n## |\Z)", ck, re.S)}
rows = {m[1]: (m[2], m[3]) for m in re.finditer(r"^\| ([\w-]+) \| M[12] \| ([\d, ]+) \| (.+?) \|$", ag, re.M)}
rules = f"""Working rules: do the work yourself and start no subagents. Put scratch files and downloads only into `{d}\\scratch\\`, each download
in its own folder. Requests to outside services carry part numbers and document names only: no logins, no uploads, no accounts, no
browser impersonation, no installs. If a site refuses, note the gap and use another official source. JLCPCB's and LCSC's data service often
refuses scripts; `supplier-footprints/` holds its drawings. Do not commit and do not change the supplied files.
Scripts that import pcbnew: put `import wx; wx.DisableAsserts()` before `import pcbnew`, so that no warning window of KiCad's libraries stops them."""
loss = re.search(r"## Whole-board loss reviewers.*?(?=\n## )", ag, re.S)[0]
if area in rows:
    s, focus = rows[area]
    focus = focus.replace("Same as footprints-1, independently.", rows["footprints-1"][1])
    body = f"# Your area\n\n{focus}\n\n# Checklist for your area\n\n" + "\n\n".join(secs[x.strip()] for x in s.split(","))
elif area == "pre-mortem":
    body = "# Your task\n\n" + quote(ag.split("## Pre-mortem")[1].split("## Whole-board")[0]).split("then ", 1)[1]
elif area in ("loss-operation", "loss-assembly"):
    k = "- M1 starts" if area == "loss-operation" else "- M2 starts"
    b = loss.split(k)[1].split("\n- M2")[0].split("Write `")[0].strip()
    body = "# Your task\n\n" + quote(loss) + "\n\nStart " + re.sub(r"\s+", " ", b)
elif len(sys.argv) > 5:
    body = Path(sys.argv[5]).read_text(encoding="utf-8").strip()
else:
    raise SystemExit("unknown area")
text = f"# Assignment\n\n{common}\n\n{search}\n\n{sheets}\n\n{rules}\n\n{body}\n\nReturn at most ten lines: where the result is, the number of findings by priority, and gaps.\n"
(d / "BRIEF.md").write_text(text, encoding="utf-8", newline="\n")
print(area, d.name, len(text))
