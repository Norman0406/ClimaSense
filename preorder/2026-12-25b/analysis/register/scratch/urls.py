import re, glob, os, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
reg = open(sys.argv[1], encoding='utf-8').read().lower()
pats = ['blind-*.md','clean-*.md','final-*.md','loss-*.md','redteam-*.md','second-look.md','verified-*.md','claims-verified-*.md']
seen = {}
for p in pats:
    for f in glob.glob(os.path.join(sys.argv[2], p)):
        for i, l in enumerate(open(f, encoding='utf-8'), 1):
            for u in re.findall(r'https?://[^\s\)\]>`"|;,]+', l):
                u = u.rstrip('.:')
                seen.setdefault(u, []).append('%s:%d' % (os.path.basename(f)[:-3], i))
for u in sorted(seen):
    k = u.lower().split('?')[0].rstrip('/')
    k = re.sub(r'#.*', '', k)
    if k not in reg:
        print(u, '|', seen[u][0], '(%d)' % len(seen[u]))
