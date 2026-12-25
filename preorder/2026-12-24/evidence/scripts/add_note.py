"""Put a source key in front of the findings of a verifier brief and its private copy, refresh the checksum. usage: add_note.py <run> <batch> <copy id> <note file>"""
import hashlib, sys
from pathlib import Path
run, batch, cid, note = Path(sys.argv[1]), sys.argv[2], sys.argv[3], Path(sys.argv[4]).read_text(encoding="utf-8").strip()
rel = f"blind/{cid}/BRIEF.md"
for f in (run / f"briefs/verify-{batch}.md", run / rel):
    t = f.read_text(encoding="utf-8"); assert t.count("\n# Findings\n") == 1 and note not in t
    f.write_text(t.replace("\n# Findings\n", "\n" + note + "\n\n# Findings\n"), encoding="utf-8", newline="\n")
p = run / "calibration/copies.sha256"; L = p.read_text(encoding="utf-8").split("\n")
i = next(k for k, l in enumerate(L) if l.endswith("  " + rel)); L[i] = hashlib.sha256((run / rel).read_bytes()).hexdigest() + "  " + rel
p.write_text("\n".join(L), encoding="utf-8", newline="\n"); print(L[i])
