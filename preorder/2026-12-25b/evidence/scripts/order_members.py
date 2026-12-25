"""The order ZIP, parts list and placement file against the files the last reviewers had, but for the plot's date:
order_members.py <reviewed fab folder> <order folder>"""
import hashlib, re, sys, zipfile
from pathlib import Path
fab, order = Path(sys.argv[1]), Path(sys.argv[2])
n = lambda b: re.sub(rb"(?m)^.*(?:CreationDate|date 20\d\d-).*$", b"", b.replace(b"\r\n", b"\n"))
z = zipfile.ZipFile(order / "climasense-2.0-gerbers.zip"); bad = z.testzip() is not None
ref = {p.name: p for p in (fab / "gerbers").iterdir() if p.is_file()}
names = [i.filename for i in z.infolist()]
print(len(names), "members;", "missing", sorted(set(ref) - set(names)), "extra", sorted(set(names) - set(ref)))
for m in names:
    same = m in ref and n(z.read(m)) == n(ref[m].read_bytes()); bad |= not same
    print("same" if same else "DIFFERENT", m)
for f in ("bom", "cpl"):
    a, b = order / f"climasense-2.0-{f}.csv", fab / f"climasense-2.0-{f}.csv"; same = n(a.read_bytes()) == n(b.read_bytes()); bad |= not same
    print("same" if same else "DIFFERENT", a.name)
for p in sorted(order.iterdir()): print(hashlib.sha256(p.read_bytes()).hexdigest(), p.name)
sys.exit(bad)
