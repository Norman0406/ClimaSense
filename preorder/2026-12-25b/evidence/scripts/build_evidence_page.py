"""Evidence page from its hand-written parts, the checklist and the parts table: build_evidence_page.py <RUN> <bom.csv> <out.md>"""
import re, subprocess, sys, pathlib
run, bom, out = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]
d = run / "analysis/draft"
rd = lambda n: (d / n).read_text(encoding="utf-8").strip() + "\n\n"
subprocess.run([sys.executable, str(pathlib.Path(__file__).with_name("bom_table.py")), str(run), bom, str(d / "bom.md")], check=True)
c = (run / "analysis/CHECKLIST.md").read_text(encoding="utf-8").split("\n", 2)[2]
c = re.sub(r"^## (\d+\. )", r"### \1", c, flags=re.M)
page = rd("evidence-head.md") + rd("evidence-audit.md") + "## Checklist status\n\n" + c.strip() + "\n\n" + rd("evidence-tables.md").replace("{{BOM}}", rd("bom.md").strip())
open(out, "w", encoding="utf-8", newline="\n").write(page.rstrip("\n") + "\n")
print(len(page.splitlines()), "lines; open places:", re.findall(r"\{\{[^}]*\}\}", page))
