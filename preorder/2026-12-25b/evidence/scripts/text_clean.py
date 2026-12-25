"""clean-<new>: the reviewed export with the order texts of the committed page, and the owner's changed steps as pages/

usage: python text_clean.py <repository> <old clean> <new clean>
Only order/ORDER.md and pages/ differ from the old export."""
import re, shutil, sys
from pathlib import Path
repo, old, out = (Path(a).resolve() for a in sys.argv[1:4])
assert not out.exists()
shutil.copytree(old, out)
src = (Path(__file__).parent / "build_clean.py").read_text(encoding="utf-8")
part = src.split("# --- order ---")[1].split("\n", 1)[1].split("# --- mechanical ---")[0]
def write(p, t): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(t, encoding="utf-8", newline="\n")
def read(p): return p.read_text(encoding="utf-8").replace("\r\n", "\n")
exec(part, {"repro": repo, "out": out, "write": write, "read": read})
hw = repo / "docs/hardware"
plain = lambda t: re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
o = read(hw / "ordering.md").split("\n")
stop = next(l for l in o if l.startswith("**Stop:** approve neither"))
i = next(k for k, l in enumerate(o) if l.startswith("2. Select Standard assembly")); j = next(k for k in range(i, len(o)) if o[k].startswith("**[Next build]"))
steps = "\n".join(o[i:j]).strip()
c = next(k for k, l in enumerate(o) if re.match(r"#+ .*[Cc]old", l)); lv = len(o[c]) - len(o[c].lstrip("#"))
rec = "\n".join(o[c:next((k for k in range(c + 1, len(o)) if re.match(r"#{1,%d} " % lv, o[k])), len(o))])
b = read(hw / "rev-2.0-bring-up.md")
arr = b.split("## When they arrive")[1].split("\n## ")[0]
st = {n: re.search(rf"(?ms)^{n}\. .*?(?=^{n + 1}\. |^## )", b.split("## Board 1, step by step")[1])[0] for n in (9, 10)}
st[9] = st[9].split("\n\n")[0]; st[10] = next(x for x in st[10].split("\n\n") if "Before using the iron" in x)
case = next(l for l in read(hw / "rev-2.0-case.md").split("\n") if l.startswith("- **Before the first print**"))
t = f"""# The owner's own steps that go with the order texts (extract of the project's pages)

The owner works alone, has a multimeter and no other instrument, solders only the radar module and prints the case at home.

## On the order day

{steps}

{stop}

{rec.strip()}

## When the boards arrive
{arr.rstrip()}

## Bring-up, step 9, first paragraph

{st[9].strip()}

## Bring-up, step 10, the paragraph on soldering the radar module

{st[10].strip()}

## Case, before the first print

{case}
"""
t = plain(t)
t = re.sub(r" ?\((?:pre-order check|review)[^()]*F\d{3}[^()]*\)", "", t)
assert not re.search(r"\bF[2345]\d\d\b", t), re.findall(r".{30}\bF[2345]\d\d\b.{20}", t)
write(out / "pages/OWNER-STEPS.md", t)
print(len((out / "order/ORDER.md").read_text(encoding="utf-8")), "characters in ORDER.md,", len(t), "in OWNER-STEPS.md")
