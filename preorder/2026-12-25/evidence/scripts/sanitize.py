"""Before a commit: take the account folder and signed links out of the run's versioned files: sanitize.py <RUN> [--write]
Locked reports (findings/) are never changed, only checked."""
import json, re, subprocess, sys
from pathlib import Path
run = Path(sys.argv[1]).resolve(); repo = run.parents[1]; write = "--write" in sys.argv
files = subprocess.run(["git", "-C", str(repo), "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", str(run)], capture_output=True, check=True).stdout.decode("utf-8").split("\0")
acct = Path.home().name; sep = r"(?:\\\\|\\|/)"
root = r"(?:[A-Za-z]:|/[a-z])" + sep
home = root + "Users" + sep + re.escape(acct)
subs = [(re.compile(home + sep + "Documents" + sep + "climasense", re.I), "<repo>"),
        (re.compile(home + sep + r"AppData" + sep + "Local" + sep + "Temp", re.I), "<temp>"), (re.compile(home, re.I), "<home>")]
query = re.compile(r"(https?://[^\s\"'?<>]+)\?[^\s\"'<>]*(?:oss-|Signature|X-Amz|security-token|Expires=)[^\s\"'<>]*")
left = re.compile(re.escape(acct) + r"|security-token|x-oss-|Signature=|X-Amz|[\w.]+@(?:outlook|gmail)\.\w+", re.I)
n = 0
for f in filter(None, files):
    p = repo / f
    try: t = p.read_bytes().decode("utf-8")
    except (UnicodeDecodeError, FileNotFoundError): continue
    u = t
    if "/findings/" not in f and p.name != "sanitize.py":
        for a, b in subs: u = a.sub(lambda m: b, u)
        u = query.sub(r"\1", u)
    if u != t:
        n += 1
        if f.endswith(".json"): json.loads(u)
        if write: p.write_bytes(u.encode("utf-8"))
    for m in left.finditer(u):
        if p.name != "sanitize.py": print("LEFT", f, repr(u[max(0, m.start() - 40):m.end() + 40])); break
print(n, "files", "changed" if write else "would change", "of", len(files) - 1)
