"""Write the reviewed drafts into docs/hardware: finish.py <run> <built docs> <params.json> [--write]"""
import json, re, sys
from pathlib import Path
run, built, P = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), json.loads(Path(sys.argv[3]).read_text(encoding="utf-8"))
write = "--write" in sys.argv; hw = run.parents[1] / "docs/hardware"; dr = run / "analysis/draft"; out = {}
def one(t, a, b):
    assert t.count(a) == 1, (t.count(a), a[:70]); return t.replace(a, b)
for f in built.glob("rev-2.0-preorder-*2026-12-23.md"):
    t = f.read_text(encoding="utf-8"); assert "@@" not in t, (f.name, re.findall(r"@@\w+@@", t)); out[f.name] = t
s = (hw / "current-status.md").read_text(encoding="utf-8")
head = (dr / "status-head.md").read_text(encoding="utf-8").replace("@@CAND@@", P["CAND"]).replace("@@DATESHORT@@", P["DATE"].replace(" 2026", ""))
i = s.index("**19 December, later - Pre-order check stopped"); out["current-status.md"] = head + s[i:]
o = (hw / "ordering.md").read_text(encoding="utf-8")
a = o.index("**Ready to prepare order, 2026-12-22.**"); b = o.index(" does not order or pay", a); p = o[a:b]
o = o[:a] + f"**Ready to prepare order, {P['ISO']}.** The [pre-order check](rev-2.0-preorder-check-2026-12-23.md) cleared the files named in [current status](current-status.md), for five PCBs with two assembled, and nothing else. It" + o[b:]
o = one(o, "rev-2.0-preorder-check-2026-12-19.md#for-norman-at-the-order", "rev-2.0-preorder-check-2026-12-23.md#for-norman-at-the-order")
o = one(o, "not in `hardware/rev-2.0/fab/`: the ZIP there holds the same board but has another hash.", "not in `hardware/rev-2.0/fab/`: the ZIP there gets another hash with every new export.")
out["ordering.md"] = o
b = (hw / "rev-2.0-bring-up.md").read_text(encoding="utf-8")
out["rev-2.0-bring-up.md"] = one(b, "**For the design cleared for order on 22 December 2026** ([review](rev-2.0-preorder-check-2026-12-19.md)).", f"**For the design cleared for order on {P['DATE']}** ([review](rev-2.0-preorder-check-2026-12-23.md)).")
x = (hw / "next-revision.md").read_text(encoding="utf-8"); m = "- Still deferred from before: battery operation"
out["next-revision.md"] = one(x, m, "- **Revision 2.0's deferred points** are in the [pre-order check of 23 December 2026](rev-2.0-preorder-check-2026-12-23.md#deferred). First of all the bypass diode D6: a part that leaks less when hot, together with a look at the converter's switch-off margin ([register](rev-2.0-system.md#pre-order-check--23-december-2026)).\n" + m)
y = (hw / "rev-2.0-system.md").read_text(encoding="utf-8"); reg = (dr / "register.md").read_text(encoding="utf-8").strip() + "\n\n"
m = "### Right-hand sensor island"; assert y.count(m) == 1; assert reg.split("\n")[0] not in y, "register is in already"
for k, v in P.items():
    if isinstance(v, str): reg = reg.replace(f"@@{k}@@", v)
assert "@@" not in reg, re.findall(r"@@\w+@@", reg)
out["rev-2.0-system.md"] = y.replace(m, reg + m)
was = {n: (hw / n).read_text(encoding="utf-8") for n in out if (hw / n).exists()}
for n, t in out.items():
    old = (hw / n).read_text(encoding="utf-8") if (hw / n).exists() else ""
    print(n, len(old), "->", len(t));
    if write: (hw / n).write_bytes(t.encode("utf-8"))
# links and anchors of the new texts
def anchors(t):
    r = set()
    for h in re.findall(r"(?m)^#+ (.+?)\s*$", t):
        h = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", h); h = re.sub(r"[`*]", "", h).lower(); r.add(re.sub(r"[^\w\- ]", "", h).replace(" ", "-"))
    return r | set(re.findall(r'(?:id|name)="([^"]+)"', t))
bad = 0
for n, t in out.items():
    old = was.get(n, "")
    for l in re.findall(r"\]\(([^)\s]+)\)", t):
        if re.match(r"[a-z]+:", l) or f"]({l})" in old: continue  # only links this script brings in
        f, _, h = l.partition("#"); q = (hw / f).resolve() if f else hw / n
        body = out.get(q.name) if q.parent == hw.resolve() or not f else None
        if body is None:
            if not q.exists(): bad += 1; print("missing", n, l); continue
            body = q.read_text(encoding="utf-8") if q.suffix == ".md" else ""
        if h and q.suffix == ".md" and h not in anchors(body): bad += 1; print("anchor", n, l)
print("bad links", bad)
