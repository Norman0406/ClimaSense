"""Evidence page from its hand-written parts, the checklist and the parts table: build_evidence_page.py <RUN> <bom.csv> <out.md>"""
import re, subprocess, sys, pathlib
run, bom, out = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]
d = run / "analysis-work/draft"
rd = lambda p: p.read_text(encoding="utf-8")
subprocess.run([sys.executable, str(pathlib.Path(__file__).with_name("bom_table.py")), str(run), bom, str(d / "bom.md")], check=True)
c = rd(run / "analysis/CHECKLIST.md").split("\n", 2)[2]
c = c.replace("`../findings/FINDINGS.md`", "`findings/FINDINGS.md`").replace("../datasheets/", "datasheets/")
c = re.sub(r"^## (\d+\. )", r"### \1", c, flags=re.M)
page = rd(d / "part-a.md") + "## Checklist status\n\n" + c.strip() + "\n\n" + rd(d / "part-c.md") + rd(d / "part-d.md") + rd(d / "bom.md") + rd(d / "part-e.md")
open(out, "w", encoding="utf-8", newline="\n").write(page)
print(len(page.splitlines()), "lines; open places:", re.findall(r"\{\{[^}]*\}\}", page))
