"""Check every hash in findings/LOCKED.md against the files (run in the run folder)."""
import re,hashlib,pathlib
bad=0
for l in open("findings/LOCKED.md",encoding="utf-8"):
    m=re.match(r"- (\S+), \d+ bytes, SHA-256 (\w{64})",l) or None
    if m: n,h=m[1],m[2]
    else:
        m=re.match(r"(\w{64}) \*findings/(\S+)",l)
        if not m: continue
        h,n=m[1],m[2]
    p=pathlib.Path("findings")/n; ok=p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==h; bad+=not ok
    print("ok " if ok else "BAD",n)
print("bad:",bad)
