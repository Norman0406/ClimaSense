"""Split findings/claims-questions.md into batches and make a private copy with a brief for each.
usage: claim_batch.py <run> plan            print the batches found
       claim_batch.py <run> make <n> <IDs>  one batch: IDs like C001-C015,C020 -> role claims-<n>"""
import re, subprocess, sys
from pathlib import Path
run = Path(sys.argv[1]).resolve(); txt = (run / "findings/claims-questions.md").read_text(encoding="utf-8")
q = {}; heads = []
for line in txt.split("\n"):
    if line.startswith("#"): heads.append((line, []))
    m = re.match(r"^\W*(C\d{3}[a-z]?)\b\W*(.+)", line)
    if m:
        q[m[1]] = m[2].strip().strip("|").strip()
        if heads: heads[-1][1].append(m[1])
if sys.argv[2] == "plan":
    for h, ids in heads: print(len(ids), h, ids[:1], ids[-1:])
    print("questions", len(q)); sys.exit()
ids = []
for part in sys.argv[4].split(","):
    a, _, b = part.partition("-")
    ks = list(q); ids += ks[ks.index(a):ks.index(b or a) + 1]
head = (run / "briefs/claim-verifier.head.md").read_text(encoding="utf-8")
f = run / f"briefs/claims-{sys.argv[3]}.md"
f.write_text(head + "\n".join(f"- **{i}** {q[i]}" for i in ids) + "\n", encoding="utf-8", newline="\n")
subprocess.run([sys.executable, str(run / "evidence/scripts/new_copy.py"), str(run), __import__("os").environ.get("EXPORT", "clean"), f"claims-{sys.argv[3]}", str(f)], check=True, cwd=run)
print(len(ids), "questions")
