"""show_claims.py <from> <to>: print the project's claims of that range, short (run in the run folder)"""
import sys,re
a,b=int(sys.argv[1]),int(sys.argv[2])
for l in open("findings/claims.md",encoding="utf-8"):
    m=re.match(r"\| C(\d+) \|",l)
    if m and a<=int(m[1])<=b:
        c=[x.strip() for x in l.strip().strip("|").split("|")]
        print(f"{c[0]} [{'crit' if c[5].startswith('yes') else 'no'}; {c[2][:28]}] {c[1][:620]}")
