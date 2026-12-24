"""Assemble the report and the evidence page: build_docs.py <draft dir> <params.json> <out dir>"""
import json, re, sys
from pathlib import Path
d, prm, out = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")), Path(sys.argv[3])
rd = lambda n: (d / n).read_text(encoding="utf-8").strip() + "\n"
rep = rd("report.md")
sec = rep[rep.index("## Disposition by root cause"):rep.index("## Fixes")]
n = {}
for s in re.split(r"^### ", sec, flags=re.M)[1:]:
    n[s.split("\n")[0]] = sum(len(re.findall(r"\b[FL]\d+\b", l.split("|")[1])) for l in s.split("\n") if re.match(r"\| [FL]\d", l))
prm |= {"N_ORDER": n["Check at order"], "N_TEST": n["Test on prototype"], "N_DEFER": n["Deferred"], "N_CLOSED": n["Closed"], "N_DISP": sum(n.values()), "N_ALL": sum(n.values()) + 2}
st = rd("evidence-static.md").replace("@@BOM@@", rd("bom.md").strip())
ck = (d.parent / "CHECKLIST.md").read_text(encoding="utf-8").strip()
ck = re.sub(r"^#+ .*\n", "", ck, count=1)
ck = re.sub(r"^## ", "### ", ck, flags=re.M)
rq = rd("review-quality.md"); rq = re.sub(r"^## Review quality\s*", "", rq)
ev = "\n".join([rd("evidence-head.md"), "## Review quality\n", rd("roles.md"), rq, rd("claims.md"), "## Checklist status\n\n" + ck + "\n", st])
for name, t in (("rev-2.0-preorder-check-2026-12-23.md", rep), ("rev-2.0-preorder-evidence-2026-12-23.md", ev)):
    for k, v in prm.items(): t = t.replace(f"@@{k}@@", str(v))
    left = sorted(set(re.findall(r"@@\w+@@", t)))
    t = re.sub(r"\n{3,}", "\n\n", t)
    (out / name).write_text(t, encoding="utf-8", newline="\n")
    print(name, len(t), "open markers:", left)
print(n, sum(n.values()))
