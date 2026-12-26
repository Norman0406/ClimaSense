import subprocess,re,sys
def fps(rev):
    t=subprocess.run(["git","show",f"{rev}:hardware/rev-2.0/{NAME}"],capture_output=True).stdout.decode("utf-8")
    out={}
    for b in re.split(r"\n\t\(footprint ",t)[1:]:
        ref=re.search(r'\(property "Reference" "([^"]+)"',b).group(1)
        at=re.search(r"\n\t\t\(at ([^)]+)\)",b).group(1); lay=re.search(r'\n\t\t\(layer "([^"]+)"',b).group(1)
        out[ref]=(b.split('"')[1],at,lay)
    edge=sorted(re.findall(r"\(gr_(?:line|arc)(?:(?!\n\t\)).)*Edge\.Cuts(?:(?!\n\t\)).)*",t,re.S))
    return out,[re.sub(r"\(uuid[^)]*\)","",e) for e in edge]
NAME=[l for l in subprocess.run(["git","ls-files","hardware/rev-2.0"],capture_output=True,text=True).stdout.split() if l.endswith(".kicad_pcb")][0].split("hardware/rev-2.0/")[1]
a,ea=fps("50e761d"); b,eb=fps("95c2111")
print(NAME,len(a),len(b),"placement differences:",[(k,a.get(k),b.get(k)) for k in sorted(set(a)|set(b)) if a.get(k)!=b.get(k)],"outline equal:",ea==eb,len(ea))
