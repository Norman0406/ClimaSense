"""Private copy and brief for a finding verifier. usage: [EXPORT=clean-2] verify_brief.py <run> <batch name> <ID=report:heading prefix>..."""
import os, re, subprocess, sys
from pathlib import Path
run = Path(sys.argv[1]).resolve(); name = sys.argv[2]; out = []
for a in sys.argv[3:]:
    i, _, rest = a.partition("="); rep, _, pre = rest.partition(":")
    q = run / f"findings/blind-{rep}.md"; q = q if q.exists() else run / f"findings/{rep}.md"
    t = q.read_text(encoding="utf-8"); parts = []
    for one in pre.split("+"):                      # several findings of one cause: B1+B2
        m = re.search(r"^### " + re.escape(one) + r"[.:, ].*?(?=^##+ |\Z)", t, re.M | re.S)
        if m: parts.append(re.sub(r"^### [A-Z]-?\d+[.:,] *", "**Title.** ", m[0].strip(), count=1)); continue
        m = re.search(r"^##+ " + re.escape(one) + r"(?:[.:,]| –) .*?(?=^---$|^##+ |\Z)", t, re.M | re.S) if re.match(r"C\d+$", one) else None   # a whole answer
        m = m or re.search(r"^(?:- )?\*\*Finding " + re.escape(one) + r" .*?(?=^---$|^##+ |^- \*\*|\Z)", t, re.M | re.S)      # an inline finding
        if m and not m[0].startswith("- "):         # its own paragraph: the bullets after it belong to it
            m = re.search(r"^\*\*Finding " + re.escape(one) + r" .*?(?=^---$|^##+ |^\*\*(?:Finding|Second|Unproven)|\Z)", t, re.M | re.S)
        m = m or re.search(r"^\*\*" + re.escape(one) + r" [—–] .*?(?=^---$|^##+ |^\*\*[A-Z]-?\d+ [—–] |\Z)", t, re.M | re.S)   # "**B2 — title**" and its text
        if m: parts.append(re.sub(r"^##+ C\d+(?:[.:,]| –) (.*)", r"**Question.** \1", m[0].strip(), count=1)); continue
        m = re.search(r"^- \*\*" + re.escape(one) + r" \([ABC]\).*?(?=^- \*\*[A-Z]-?\d+ |^---$|^##+ |^\*\*|\Z)", t, re.M | re.S)      # "- **F3 (B), title.**" and its sub-points
        if m: parts.append(m[0].strip()); continue
        m = re.search(r"^\| " + re.escape(one) + r" \|.*$", t, re.M); assert m, (a, one)   # a table row, with its header
        h = [l for l in t[:m.start()].split("\n") if l.startswith("|")]; k = len(h) - 1
        while k and not re.match(r"\|[-| ]+\|$", h[k]): k -= 1
        H, C = ([x.strip() for x in l.strip().strip("|").split(" | ")] for l in (h[k - 1].strip("| "), m[0]))
        parts.append("\n".join(f"- **{x}.** {y}" for x, y in list(zip(H, C))[1:]))
    if out and out[-1].startswith(f"## {i}\n"): out[-1] += "\n\nThe same cause, as another reviewer wrote it:\n\n" + "\n\n".join(parts)
    else: out.append(f"## {i}\n\n" + "\n\n".join(parts))
head = (run / "briefs/finding-verifier.head.md").read_text(encoding="utf-8")
f = run / f"briefs/verify-{name}.md"
f.write_text(head + "\n\n".join(out) + "\n", encoding="utf-8", newline="\n")
subprocess.run([sys.executable, str(run / "evidence/scripts/new_copy.py"), str(run), os.environ.get("EXPORT", "clean"), f"verify-{name}", str(f)], check=True, cwd=run)
