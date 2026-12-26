import re,io,sys
sys.stdout.reconfigure(encoding='utf-8')
base='<repo>/preorder/2026-12-25b/findings/'
cache={}
def lines(n):
    if n not in cache: cache[n]=io.open(base+n+'.md',encoding='utf-8').read().split('\n')
    return cache[n]
def norm(s): return s.replace(',','.').replace('−','-').replace('\u202f',' ')
for row in io.open('../HARVEST.md',encoding='utf-8'):
    if not row.startswith('|'): continue
    c=[x.strip() for x in row.strip().strip('|').split('|')]
    if len(c)!=5 or c[0] in('Part','---'): continue
    refs=re.findall(r'((?:blind|clean|final|loss|redteam|second|verified|claims)[a-z0-9-]*):(\d+)',c[4])
    txt=''
    for f,n in refs:
        L=lines(f); n=int(n)
        if n>len(L) or not L[n-1].strip(): print('BADLINE',c[0],f,n); continue
        txt+=' '+L[n-1]
    t=norm(txt)
    fact=re.sub(r'\(L\d+[^)]*\)|L\d{3,4}','',c[2])
    nums=sorted(set(re.findall(r'\d+(?:\.\d+)?',norm(fact))))
    miss=[x for x in nums if x not in t and x.rstrip('0').rstrip('.') not in t]
    quotes=re.findall(r'"([^"]{8,})"',c[2])
    nq=[q for q in quotes if norm(q.split('…')[0]).lower()[:30] not in t.lower()]
    if miss or nq: print('ROW',c[0],'|',c[4][:80],'\n    nums',miss,'\n    quotes',[q[:60] for q in nq])
