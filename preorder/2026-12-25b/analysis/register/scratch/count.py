import re,io,glob
reg=io.open('<repo>/docs/hardware/rev-2.0-system.md',encoding='utf-8').read().split('\n')
n=ok=0; bad=[]
for line in io.open('scratch/already.tsv',encoding='utf-8'):
    line=line.rstrip('\n')
    if not line: continue
    k,p=line.split('\t'); n+=1
    if any(re.search(p,l) for l in reg): ok+=1
    else: bad.append(k)
print(n,ok,bad)
rows={};g=None
for l in io.open('HARVEST.md',encoding='utf-8'):
    if l.startswith('## '): g=l[3:].strip()
    elif l.startswith('|') and not l.startswith('|---') and not l.startswith('| Part') and not l.startswith('| Document'):
        rows.setdefault(g,[]).append([x.strip() for x in l.strip().strip('|').split('|')])
for g,r in rows.items():
    if len(r[0])!=5: print(g,len(r)); continue
    st={'new':0,'differs':0,'fills':0}
    for c in r:
        s=c[3]
        if s.startswith('**differs') or '**differs**' in s: st['differs']+=1
        elif '**fills gap**' in s: st['fills']+=1
        else: st['new']+=1
    print(g,len(r),st)
