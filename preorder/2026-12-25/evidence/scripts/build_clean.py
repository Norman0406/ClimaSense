"""Build the blind export (phase 3) from the reproduced candidate.

usage: python build_clean.py <repro> <out>
Redactions: first-party comments out of the firmware (line numbers kept), footprint descriptions and tags blanked,
explanatory schematic notes replaced by section titles, 3D model comment lines, generators, tests, READMEs left out.
"""
import ast, json, math, re, shutil, subprocess, sys
from pathlib import Path

repro, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
src = repro / "hardware/rev-2.0"
RUN = Path(__file__).resolve().parents[2]
log = []


def write(p, t):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(t, encoding="utf-8", newline="\n")


def read(p):
    return p.read_text(encoding="utf-8").replace("\r\n", "\n")


def blank_descr(t):
    t, a = re.subn(r'\(descr "(?:[^"\\]|\\.)*"\)', '(descr "")', t)
    t, b = re.subn(r'\(tags "(?:[^"\\]|\\.)*"\)', '(tags "")', t)
    log.append(f"descr {a}, tags {b}")
    return t


def strip_c(t):
    """Remove // and /* */ comments outside strings, characters and raw strings; keep line breaks."""
    o, i, n = [], 0, len(t)
    while i < n:
        c = t[i]
        m = re.compile(r'(?:u8|u|U|L)?R"([^()\\\s]{0,16})\(').match(t, i)
        if m and (i == 0 or not (t[i - 1].isalnum() or t[i - 1] == "_")):
            e = t.index(")" + m[1] + '"', m.end()) + len(m[1]) + 2
            o.append(t[i:e]); i = e
        elif c == '"' or (c == "'" and not (i and (t[i - 1].isalnum() and t[i + 1:i + 2].isalnum()) and t[i + 2:i + 3] != "'")):
            j = i + 1
            while t[j] != c:
                j += 2 if t[j] == "\\" else 1
            o.append(t[i:j + 1]); i = j + 1
        elif t.startswith("//", i):
            while i < n and t[i] != "\n":
                i += 2 if t.startswith("\\\n", i) else 1
        elif t.startswith("/*", i):
            e = t.index("*/", i) + 2
            o.append(" " + "\n" * t.count("\n", i, e)); i = e
        else:
            o.append(c); i += 1
    return re.sub(r"[ \t]+(?=\n)", "", "".join(o))


def strip_hash(t):
    keep = []
    for line in t.split("\n"):
        if re.match(r"\s*# CONFIG_\w+ is not set", line):
            keep.append(line); continue
        q, k = None, len(line)
        for i, ch in enumerate(line):
            if q:
                q = None if ch == q else q
            elif ch in "\"'":
                q = ch
            elif ch == "#":
                k = i; break
        keep.append(line[:k].rstrip())
    return "\n".join(keep)


# --- hardware sources ---------------------------------------------------------------
hw = out / "hardware"
TITLES = {  # explanatory note -> section title
    "Board ID:": "BOARD ID", "VOUT =": "3V3 CONVERTER", "SENS_EN (IO10)": "SENSOR RAIL ENABLE", "U11: SD": "",
    "Active low": "STATUS LED", "TP1 measures": "USB INPUT", "J6: fit ONE": "RADAR MODULE (ONE FITTED BY HAND)",
    "SENS_EN switches": "RADAR 3V3 SWITCH", "USB INPUT PROTECTION": "USB INPUT PROTECTION",
    # missed in the export of phase 4, added afterwards:
    "Values from the GDEY": "DISPLAY SUPPLY", "Boot: IO9": "BOOT AND USB", "I2C addresses": "I2C BUS"}
sch = read(src / "climasense.kicad_sch")


def note(m):
    for k, v in TITLES.items():
        if m[1].startswith(k):
            log.append(f"schematic note: {m[1][:60]!r} -> {v!r}")
            return f'(text "{v or "MICROPHONE AND LIGHT SENSOR"}"'
    return m[0]


write(hw / "climasense.kicad_sch", re.sub(r'\(text "((?:[^"\\]|\\.)*)"', note, sch))
write(hw / "climasense.kicad_pcb", blank_descr(read(src / "climasense.kicad_pcb")))
for f in ("climasense.kicad_pro", "climasense.kicad_dru", "fp-lib-table", "sym-lib-table"):
    write(hw / f, read(src / f))
write(hw / "lib/climasense.kicad_sym", read(src / "lib/climasense.kicad_sym"))
for f in sorted((src / "lib/climasense.pretty").glob("*.kicad_mod")):
    write(hw / "lib/climasense.pretty" / f.name, blank_descr(read(f)))
for f in sorted((src / "lib/climasense.3dshapes").glob("*.wrl")):
    lines = read(f).split("\n")
    write(hw / "lib/climasense.3dshapes" / f.name,
          "\n".join(x for i, x in enumerate(lines) if i == 0 or not x.lstrip().startswith("#")))

# --- supplier drawings ---------------------------------------------------------------
for f in sorted((src / "jlc").glob("C*.json")):
    d = json.loads(read(f))
    for k in ("lcsc", "szlcsc"):
        for s in ("stock", "price", "min", "step"):
            (d["result"].get(k) or {}).pop(s, None)
    write(out / "supplier-footprints" / f.name, json.dumps(d, ensure_ascii=False))

# --- order ---------------------------------------------------------------------------
o = read(repro / "docs/hardware/ordering.md").split("\n")
quote = lambda head: next(x.strip()[2:] for x in o[next(i for i, l in enumerate(o) if l.startswith(head)):] if x.startswith("  > "))
pcb = quote("- **PCB remark**")
notes = src / "fab/climasense-2.0-order-notes.pdf"      # since 25 December: attached to the assembly remark
asm = quote("- **Assembly remark**" if notes.exists() else "- **Remark.**")
if notes.exists():
    (out / "order").mkdir(parents=True, exist_ok=True); shutil.copyfile(notes, out / "order" / notes.name)
    asm += f"\n\nAttached to this remark: `{notes.name}` (two pages)."
write(out / "order/ORDER.md", f"""# Order settings

Supplier: JLCPCB, bare boards plus Standard PCBA from the files in `fab/`.

| Setting | Value |
|---|---|
| Layers, size, thickness | 2, 127 x 34 mm, 1.6 mm |
| Quantity | 5 boards, 2 of them assembled |
| Material, outer copper | FR-4, 1 oz |
| Finish | ENIG |
| Solder mask, silkscreen | green, white |
| Via covering | tented |
| Confirm production file | yes |
| Mark on PCB | 2D barcode (serial number), serial number only, position specified, prefix `S/N `, 4 digits, starting at 0001 |
| Assembly | Standard PCBA, top side only |
| Stencil | 0.10 mm |
| Edge rails, fiducials | added by the assembler |
| Confirm parts placement | yes, no automatic confirmation |
| Substitutions | none |
| Not assembled by the supplier | J6 |

## PCB remark

{pcb}

## Assembly remark

{asm}
""")

# --- mechanical ----------------------------------------------------------------------
case = repro / "hardware/case/rev-2.0"
for f in sorted(case.glob("*.step")):
    (out / "mechanical").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(f, out / "mechanical" / f.name)
shutil.copyfile(repro / "docs/datasheets/GDEY0213B74-specification-2021-03-17.pdf",
                out / "mechanical/GDEY0213B74-specification-2021-03-17.pdf")
env, dims = {"math": math, "OUT": None}, {}
for node in ast.parse(read(case / "gen_case.py")).body:
    if isinstance(node, (ast.Import, ast.ImportFrom)) and "build123d" not in ast.unparse(node) or \
            isinstance(node, ast.FunctionDef) and node.name == "grid" or isinstance(node, (ast.Assign, ast.For)):
        try:
            exec(compile(ast.Module([node], []), "dims", "exec"), env)
        except Exception as e:
            log.append(f"case constant skipped: {ast.unparse(node)[:60]} ({type(e).__name__})")
        if isinstance(node, ast.Assign):
            for t in (y for x in node.targets for y in (x.elts if isinstance(x, ast.Tuple) else [x])):
                if isinstance(t, ast.Name) and t.id.isupper() and t.id in env and t.id not in ("OUT", "LOW_PARTS", "BACK_PADS"):
                    dims[t.id] = env[t.id]
rows = "\n".join(f"| {k} | {json.dumps(v, default=str)} |" for k, v in dims.items() if not isinstance(v, dict))
parts = "\n".join(f"| {k} | {list(v[:4])} | {v[4]} |" for k, v in env["PARTS"].items())
subprocess.run([r"C:\Program Files\KiCad\10.0\bin\python.exe", str(RUN / "evidence/scripts/courtyards.py"), str(src / "climasense.kicad_pcb"), str(RUN / "evidence/courtyards.json")], check=True, capture_output=True)
cy = json.loads((RUN / "evidence/courtyards.json").read_text())   # measured on the board: the case script's own list lags behind it
low = "\n".join(f"| {k} | {v[:4]} |" for k, v in sorted(cy.items()) if k not in env["PARTS"] and v[4] == "front")
write(out / "mechanical/DIMENSIONS.md", f"""# Case and mating geometry

Millimetres. Frame: x from the antenna end of the board, y down from its top edge as seen from the component side,
z up from the component side (the board is z -1.6 to 0). In the KiCad files the board's top left corner is at (100, 60).
STEP files: `front-shell`, `back-shell` and `bracket` (each lying as printed), `stand`. Printed in PETG, 0.4 mm nozzle.
The panel is a GDEY0213B74 lying on the bracket above the board, its tail folded once into J5. The radar module is
soldered into J6 from the component side.

## Parts as the case sees them (x0, y0, x1, y1; height above the board)

| Part | Rectangle | Height |
|---|---|---|
{parts}

Courtyard rectangles of the other parts on the component side, measured on the board file. The case model counts them as
{env["LOW_HEIGHT"]} mm high at most; the real heights are in the makers' documents:

| Part | Rectangle |
|---|---|
{low}

## Case constants (names as in the case model)

| Name | Value |
|---|---|
{rows}
""")

# --- firmware ------------------------------------------------------------------------
fw = repro / "firmware"
for f in sorted(fw.rglob("*")):
    r = f.relative_to(fw)
    if not f.is_file() or r.parts[0] in ("test", "tools") or f.name in ("README.md", "sdkconfig.defaults.local.example") \
            or ".local" in f.name:
        continue
    d = out / "firmware" / r
    if "vendor" in r.parts:
        d.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(f, d); continue
    t = read(f)
    s = strip_c(t) if f.suffix in (".c", ".cpp", ".h", ".hpp") else strip_hash(t)
    assert s.count("\n") == t.count("\n"), r
    write(d, s)

shutil.copyfile(RUN / "briefs/CONTEXT.md", out / "CONTEXT.md")
r = subprocess.run([sys.executable, str(RUN / "calibration/tools/exports.py"), str(out)], capture_output=True, text=True)
print(r.stdout, r.stderr)
print("\n".join(log))
sys.exit(r.returncode)
