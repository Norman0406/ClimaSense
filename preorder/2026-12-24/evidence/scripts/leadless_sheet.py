"""Picture sheet of the leadless parts and the USB socket: lands (red), mask openings (outlined), paste (white), from the board file.
leadless_sheet.py <board.kicad_pcb> <out folder>   (normal Python; uses kicad-cli, KiCad's Python and Edge)"""
import json, re, subprocess, sys
from pathlib import Path
pcb, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(); out.mkdir(parents=True, exist_ok=True)
CLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"; KPY = r"C:\Program Files\KiCad\10.0\bin\python.exe"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
REF = ["U4", "U6", "U7", "U8", "U5", "U11", "U12", "U13", "U14", "U15", "U2", "J1"]
code = """import wx,sys,json;wx.DisableAsserts();import pcbnew
b=pcbnew.LoadBoard(sys.argv[1]);o={}
for r in sys.argv[2].split(','):
    f=b.FindFootprintByReference(r);x=[(p.GetBoundingBox().GetLeft()/1e6,p.GetBoundingBox().GetTop()/1e6,p.GetBoundingBox().GetRight()/1e6,p.GetBoundingBox().GetBottom()/1e6) for p in f.Pads()]
    o[r]=(min(a[0] for a in x),min(a[1] for a in x),max(a[2] for a in x),max(a[3] for a in x),[(p.GetNumber(),p.GetPosition().x/1e6,p.GetPosition().y/1e6) for p in f.Pads() if p.GetNumber()])
print('JSON'+json.dumps(o))"""
r = subprocess.run([KPY, "-c", code, str(pcb), ",".join(REF)], capture_output=True, text=True).stdout
box = json.loads(r.split("JSON")[1])
def svg(name, layers, theme=None):
    f = out / f"{name}.svg"
    subprocess.run([CLI, "pcb", "export", "svg", "--output", str(f), "--layers", layers, "--mode-single", "--page-size-mode", "0", "--black-and-white", "--exclude-drawing-sheet", "--drill-shape-opt", "2" if name == "cu" else "0", str(pcb)], check=True, capture_output=True)
    t = f.read_text(encoding="utf-8"); f.unlink()
    return re.search(r"<svg[^>]*>(.*)</svg>", t, re.S)[1]
cu, mask, paste = svg("cu", "F.Cu"), svg("mask", "F.Mask"), svg("paste", "F.Paste")
col = lambda s, c, op: re.sub(r"#000000", c, s).join((f'<g opacity="{op}">', "</g>"))
cells = ""
for ref in REF:
    a, b, c, d, pads = box[ref]; m = 0.6; w, h = c - a + 2 * m, d - b + 2 * m; k = 330 / max(w, h)
    num = "".join(f'<text x="{x}" y="{y}" font-size="{12 / k}" text-anchor="middle" dominant-baseline="central" fill="#003" font-family="Arial">{n}</text>' for n, x, y in pads)
    cells += f'<div><b>{ref}</b> {w:.1f} x {h:.1f} mm<br><svg width="{w * k:.0f}" height="{h * k:.0f}" viewBox="{a - m} {b - m} {w} {h}" style="background:#0b3d1e">{col(mask, "#d8c060", 1)}{col(cu, "#d03030", .75)}{col(paste, "#ffffff", .6)}{num}</svg></div>'
html = out / "leadless.html"
html.write_text(f'<body style="margin:8px;font:13px Arial;display:grid;grid-template-columns:repeat(4,345px);gap:8px">{cells}</body>', encoding="utf-8")
subprocess.run([EDGE, "--headless", "--disable-gpu", "--window-size=1440,1130", f"--screenshot={out / 'leadless.png'}", html.as_uri()], check=True, capture_output=True)
html.unlink(); print(out / "leadless.png")
