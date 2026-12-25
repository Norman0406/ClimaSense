import re,glob,os,sys
files=[]
for p in ['blind-circuit','blind-footprints-1','blind-footprints-2','blind-assembly','blind-layout','blind-bom','blind-pre-mortem','clean-*','final-*','loss-*','redteam-*','second-look','verified-*','claims-verified-*']:
    files+=sorted(glob.glob(p+'.md'))
tot=0
rows=[]
for f in files:
    L=open(f,encoding='utf-8').read().split('\n')
    secs=[]
    i=0
    n=len(L)
    while i<n:
        m=re.match(r'^(#{1,3}) (.*)',L[i])
        if m and re.search(r'datasheet|data sheet|Sources',m.group(2),re.I):
            lvl=len(m.group(1));j=i+1
            fence=False
            while j<n:
                if L[j].startswith('```'): fence=not fence
                mm=re.match(r'^(#{1,3}) ',L[j])
                if mm and not fence and len(mm.group(1))<=lvl: break
                j+=1
            secs.append((i+1,j,m.group(2),sum(len(x)+1 for x in L[i:j])))
            i=j;continue
        i+=1
    rows.append((f,n,sum(len(x)+1 for x in L),secs))
for f,n,sz,secs in rows:
    s=sum(x[3] for x in secs);tot+=s
    print(f,n,sz,s,[(a,b,t[:30],c) for a,b,t,c in secs])
print('total',tot,len(rows))

out=[];cur=[];curlen=0;k=1
def flush():
    global cur,curlen,k
    if cur:
        open(f'../analysis/register/scratch/sec{k:02d}.txt','w',encoding='utf-8').write('\n'.join(cur))
        print('sec%02d'%k,curlen)
        k+=1;cur=[];curlen=0
for f,n,sz,secs in rows:
    L=open(f,encoding='utf-8').read().split('\n')
    for a,b,t,c in secs:
        chunk=['#### %s:%d-%d'%(f,a,b)]+['%d\t%s'%(i+1,L[i]) for i in range(a-1,b) if L[i].strip()]
        cl=sum(len(x)+1 for x in chunk)
        if curlen+cl>48000: flush()
        cur+=chunk;curlen+=cl
flush()
