import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
reg = open(sys.argv[1], encoding='utf-8').read().split('\n')
terms = open(sys.argv[2], encoding='utf-8').read().split('\n')
for t in terms:
    if not t.strip(): continue
    key, pat = t.split('\t', 1)
    rx = re.compile(pat)
    hits = [(i+1, l, rx.search(l)) for i, l in enumerate(reg) if rx.search(l)]
    print('## %s [%d]' % (key, len(hits)))
    for n, l, m in hits[:5]:
        a = max(0, m.start()-80); print('  %d: %s' % (n, l[a:m.end()+90]))
    if len(hits) > 5: print('  more:', [n for n,_,_ in hits[5:25]])
