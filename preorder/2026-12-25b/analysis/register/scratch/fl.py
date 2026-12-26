import re,sys,os,glob,io
sys.stdout.reconfigure(encoding='utf-8')
base=r'<repo>/preorder/2026-12-25b/findings/'
# tsv: tag <TAB> fileglob(,sep) <TAB> regex
width=int(sys.argv[2]) if len(sys.argv)>2 else 300
for line in io.open(sys.argv[1],encoding='utf-8'):
    line=line.rstrip('\n')
    if not line.strip(): continue
    tag,fg,rx=line.split('\t')
    print('=== '+tag)
    r=re.compile(rx)
    for g in fg.split(','):
        for p in sorted(glob.glob(base+g+'.md')):
            n=0
            for i,l in enumerate(io.open(p,encoding='utf-8',errors='replace'),1):
                m=r.search(l)
                if m:
                    s=max(0,m.start()-width//3)
                    print('%s:%d: %s'%(os.path.basename(p)[:-3],i,l.rstrip()[s:s+width]))
                    n+=1
                    if n>=3: break
