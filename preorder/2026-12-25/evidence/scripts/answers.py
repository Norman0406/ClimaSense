"""Print a claims report leanly: answers.py <report.md> [max chars per section]: findings whole, of every answer the text up to the evidence"""
import re, sys
t = open(sys.argv[1], encoding="utf-8").read(); n = int(sys.argv[2]) if len(sys.argv) > 2 else 900
for x in re.split(r"(?m)^(?=##+ )", t):
    h = x.split("\n")[0]
    if re.search(r"C\d{3}(?!-)", h) and not re.search(r"-\d", h):
        a = x[:n]; u = re.search(r"\*\*(?:What s|S)?[uU]nproven|\*\*Unproven|\*\*What stays", x); s = re.search(r"\*\*Second method", x)
        print(a.rstrip()); 
        for m in (s, u):
            if m and m.start() > n: print("  ...", x[m.start():m.start() + 350].replace("\n", " "))
        print("~~")
    elif re.search(r"[Ff]inding|^#+ [ABCF]?-?[A-Z]?\d|-\d", h): print(x.rstrip()[:3500]); print("~~")
