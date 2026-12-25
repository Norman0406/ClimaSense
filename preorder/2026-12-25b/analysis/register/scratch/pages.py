import re,io,sys
sys.stdout.reconfigure(encoding='utf-8')
exec(open('check.py',encoding='utf-8').read().split('for row in')[0])
for row in io.open('../HARVEST.md',encoding='utf-8'):
    if not row.startswith('|'): continue
    c=[x.strip() for x in row.strip().strip('|').split('|')]
    if len(c)!=5 or c[0] in('Part','---','Group'): continue
    refs=re.findall(r'((?:blind|clean|final|loss|redteam|second|verified|claims)[a-z0-9-]*):(\d+)',c[4])
    txt=' '.join(lines(f)[int(n)-1] for f,n in refs)
    m=re.findall(r'pp?\.\s*((?:\d+(?:\s*(?:,|to|and|-|–|/)\s*)?)+)',c[1])
    pages=sorted(set(x for g in m for x in re.findall(r'\d+',g)),key=int)
    have=set()
    for g in re.findall(r'(?:pp?\.|p(?=\d)|[Pp]ages?|PDF p\.?)\s*((?:\d+(?:\s*(?:,|to|and|-|–|/)\s*p?\.?\s*)?)+)',txt):
        nums=re.findall(r'\d+',g); have.update(nums)
        for a,b in re.findall(r'(\d+)\s*(?:-|–|to)\s*(\d+)',g):
            if 0<int(b)-int(a)<20: have.update(str(i) for i in range(int(a),int(b)+1))
    miss=[p for p in pages if p not in have]
    if miss: print(c[0],'|',c[1][:70],'| missing',miss,'| on lines',sorted(have,key=int)[:20],'|',refs[0])
