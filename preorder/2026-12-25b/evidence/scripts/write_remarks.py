"""order/remarks.txt from the committed ordering.md: write_remarks.py <repo> <run>"""
import re, sys, pathlib, hashlib, subprocess
repo, run = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
t = subprocess.run(['git', '-C', str(repo), 'show', 'HEAD:docs/hardware/ordering.md'], capture_output=True, check=True).stdout.decode('utf-8').replace('\r\n', '\n')
r = {n: re.findall(rf"\*\*{n}\*\*[^\n]*\n\n\s*> ([^\n]+)\n", t) for n in ('PCB remark', 'Assembly remark')}
assert all(len(v) == 1 for v in r.values())
p, a = r['PCB remark'][0], r['Assembly remark'][0]
m = re.search(r"```\n(Please answer these points before production:\n.*?)\n```", t, re.S).group(1)
s = (f"PCB remark ({len(p)} of 200 characters)\n\n{p}\n\nPCBA remark ({len(a)} of 500 characters), nothing attached\n\n{a}\n\n"
     f"Message for the order chat, right after the order\n\n{m}\n")
assert s.isascii()
(run / 'order/remarks.txt').write_bytes(s.encode('ascii'))
print(len(p), len(a), len(m), hashlib.sha256(s.encode()).hexdigest())
