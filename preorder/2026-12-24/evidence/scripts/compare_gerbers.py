"""Compare two Gerber folders by geometry: flashes, draws and regions with apertures resolved to their definitions,
regions canonicalised (start vertex, direction, net attribute ignored). Drill files line by line without dates."""
import re, sys, collections
from pathlib import Path
def parse(path):
    txt = path.read_text(errors="replace").replace("\r", "")
    macros, aps, items = {}, {}, collections.Counter()
    pol = "D"; ap = None; x = y = 0; region = False; poly = []; inter = "G01"
    toks = re.findall(r"%[^%]*%|[^*%\n]+\*", txt)
    def flush():
        nonlocal poly
        if len(poly) > 2:
            p = poly[:-1] if poly[0] == poly[-1] else poly[:]
            if any(len(q) > 2 for q in p): key = tuple(p)
            else:
                i = p.index(min(p)); a = tuple(p[i:] + p[:i]); q = p[::-1]; i = q.index(min(q)); b = tuple(q[i:] + q[:i]); key = min(a, b)
            items[("R", pol, key)] += 1
        poly = []
    for t in toks:
        if t.startswith("%"):
            b = t.strip("%")
            if b.startswith("AM"):
                n, body = b[2:].split("*", 1); macros[n] = re.sub(r"\s", "", body)
            elif b.startswith("ADD"):
                m = re.match(r"ADD(\d+)([^,*]+),?([^*]*)", b); aps[int(m[1])] = (macros.get(m[2], m[2]), m[3])
            elif b.startswith("LP"): pol = b[2]
            elif b.startswith(("FS", "MO")): items[("H", b)] += 1
            continue
        t = t.rstrip("*").strip()
        if t.startswith("G04"): continue
        if t in ("G36", "G37"):
            flush(); region = t == "G36"; continue
        m = re.match(r"^(G0[123]|G7[45])", t)
        if m:
            if m[1] in ("G01", "G02", "G03"): inter = m[1]
            t = t[3:]
            if not t: continue
        m = re.fullmatch(r"D(\d+)", t)
        if m and int(m[1]) >= 10: ap = aps[int(m[1])]; continue
        m = re.fullmatch(r"(?:X(-?\d+))?(?:Y(-?\d+))?(?:I(-?\d+))?(?:J(-?\d+))?D0?([123])", t)
        if not m: continue
        nx = int(m[1]) if m[1] else x; ny = int(m[2]) if m[2] else y; op = m[5]
        arc = () if inter == "G01" else (inter, m[3], m[4])
        if region:
            if op == "2": flush(); poly = [(nx, ny)]
            else: poly.append((nx, ny) + ((arc,) if arc else ()))
        elif op == "3": items[("F", pol, ap, nx, ny)] += 1
        elif op == "1": items[("D", pol, ap, tuple(sorted([(x, y), (nx, ny)])) if not arc else (x, y, nx, ny), arc)] += 1
        x, y = nx, ny
    flush(); return items
a, b = Path(sys.argv[1]), Path(sys.argv[2]); total = 0
for f in sorted(p.name for p in a.iterdir()):
    if f.endswith(".drl"):
        g = lambda p: [l for l in p.read_text().splitlines() if "CreationDate" not in l and not l.startswith("; DRILL file")]
        n = g(a/f) != g(b/f); total += n; print(f"{f:34s} {'DIFFERENT' if n else 'equal'}"); continue
    A, B = parse(a/f), parse(b/f); x, y = A - B, B - A; n = sum(x.values()) + sum(y.values()); total += n
    kinds = collections.Counter(k[0] for k in A.elements())
    print(f"{f:34s} {dict(kinds)} only first {sum(x.values())} only second {sum(y.values())}")
    for k in list(x)[:2]: print("   <", str(k)[:200])
    for k in list(y)[:2]: print("   >", str(k)[:200])
missing = {p.name for p in b.iterdir()} ^ {p.name for p in a.iterdir()}
print("files only on one side:", missing or "none"); print("DIFFERENCES", total)
