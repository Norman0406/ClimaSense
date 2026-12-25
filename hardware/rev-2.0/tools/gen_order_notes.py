"""Write the notes that go with the order, hardware/rev-2.0/fab/climasense-2.0-order-notes.pdf.

JLCPCB's order page takes 200 characters as PCB remark and 500 as assembly remark (read 2026-12-25).
Everything longer goes into this PDF, attached to the assembly remark ("Attach": up to three files).
The two short remarks themselves are in docs/hardware/ordering.md; this script checks their length.

Run it with the normal Python:  python hardware/rev-2.0/tools/gen_order_notes.py
The pictures come from the board file, the tab stretches from ordering.md's list, so that neither
can differ from what was reviewed. Needs KiCad's kicad-cli and Microsoft Edge (prints the PDF).
"""
import csv
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HW = Path(__file__).resolve().parent.parent
PCB = HW / "climasense.kicad_pcb"
OUT = HW / "fab" / "climasense-2.0-order-notes.pdf"
CPL = HW / "fab" / "climasense-2.0-cpl.csv"
ORDERING = HW.parent.parent / "docs" / "hardware" / "ordering.md"
KICAD_CLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
W, H = 127.0, 34.0      # board, mm
LIMITS = {"PCB remark": 200, "Assembly remark": 500}
MUST = (103, 109)       # the one stretch of the bottom edge that needs a tab
DATE = "25 December 2026"   # of the notes' text


def stretches(text):
    """The no-tab stretches of ordering.md: {"top": [(0, 7), ...], "bottom": [...]}."""
    m = re.search(r"No tab in any of the \d+ stretches[^:]*: top ([^;]*) mm; bottom ([^.]*) mm\.", text)
    return {k: [tuple(int(v) for v in s.split("–")) for s in part.split(", ")]
            for k, part in zip(("top", "bottom"), m.groups())}


def gaps(red):
    ends = [0] + [v for s in red for v in s] + [int(W)]
    return [(a, b) for a, b in zip(ends[::2], ends[1::2]) if b > a]


def check_remarks(text):
    remarks = {}
    for name, limit in LIMITS.items():
        m = re.search(rf"\*\*{name}\*\*[^\n]*\n\n\s*> ([^\n]+)\n", text)
        if not m:
            sys.exit(f"{name}: not found in {ORDERING}")
        if len(m[1]) > limit or not m[1].isascii():
            sys.exit(f"{name}: {len(m[1])} characters, at most {limit}, plain ASCII only")
        print(f"{name}: {len(m[1])} of {limit} characters")
        remarks[name] = m[1]
    green = {k: ",".join(f"{a}-{b}" for a, b in gaps(v)) for k, v in stretches(text).items()}
    want, pcb = f"top {green['top']}; bottom {green['bottom']}", remarks["PCB remark"]
    if want not in pcb or re.search(r"\d+-\d+", pcb.replace(want, "")):
        sys.exit(f"PCB remark: must name exactly these tab stretches: {want}")


def layer(name, colour, folder):
    f = Path(folder) / f"{name}.svg"
    subprocess.run([KICAD_CLI, "pcb", "export", "svg", "--layers", name, "--mode-single", "--page-size-mode", "2",
                    "--exclude-drawing-sheet", "--black-and-white", "-o", str(f), str(PCB)],
                   check=True, capture_output=True)
    svg = f.read_text(encoding="utf-8")
    box = re.search(r'viewBox="([^"]+)"', svg)[1]
    body = svg[svg.index(">", svg.index("<svg")) + 1:svg.rindex("</svg>")]
    body = re.sub(r"<(title|desc)>.*?</\1>", "", body, flags=re.S)
    return [float(v) for v in box.split()], body.replace("#000000", colour)


def board(folder):
    parts = [layer(n, c, folder) for n, c in (("F.Mask", "#b9a26a"), ("F.SilkS", "#555555"), ("Edge.Cuts", "#000000"))]
    return parts[0][0], "".join(p[1] for p in parts)


def label(x, y, text, size=2.3, colour="#000", anchor="middle", weight="normal"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{colour}" text-anchor="{anchor}" '
            f'font-weight="{weight}">{text}</text>')


def panel(art, red):
    s = ['<svg viewBox="-6 -25 139 84" width="182mm" xmlns="http://www.w3.org/2000/svg" font-family="Arial">',
         f'<rect x="0" y="-20" width="{W}" height="18" fill="#eee" stroke="#999" stroke-width=".2"/>',
         f'<rect x="0" y="{H + 2}" width="{W}" height="18" fill="#eee" stroke="#999" stroke-width=".2"/>',
         label(W / 2, -14, "rail, yours: with your tooling holes and fiducials", 2.8),
         label(W / 2, H + 16.5, "rail, yours: with your tooling holes and fiducials", 2.8),
         art]
    for edge, y in (("top", -1.0), ("bottom", H + 1.0)):
        ty = y - 2.0 if edge == "top" else y + 3.7
        for a, b in red[edge]:
            s.append(f'<line x1="{a}" y1="{y}" x2="{b}" y2="{y}" stroke="#d00000" stroke-width="1.3"/>')
        for a, b in gaps(red[edge]):
            wide = (a, b) == MUST and edge == "bottom"
            s.append(f'<line x1="{a + .3}" y1="{y}" x2="{b - .3}" y2="{y}" stroke="#00a040" stroke-width="{2.6 if wide else 1.6}"/>')
            s.append(label((a + b) / 2, ty, f"{a}–{b}", 2.5, "#007030", weight="bold"))
            if wide:
                s.append(label((a + b) / 2, ty + 3.2, "ONE TAB MUST BE HERE", 2.5, "#007030", weight="bold"))
    for x, y, t in ((13, 18, "U4"), (32.8, 30.5, "J1"), (28, 5.6, "SW2"), (36, 5.6, "SW1"), (66.2, 17.5, "J5"),
                    (88, 17.5, "J6 empty"), (109, 8.2, "U6"), (120.3, 12.8, "U7"), (107, 28.8, "U8"),
                    (115.8, 30.2, "U11"), (28.8, 21.8, "U1"), (39.8, 17.8, "U2"), (36.8, 25.7, "U15"), (69.7, 32.7, "U3")):
        s.append(f'<text x="{x}" y="{y}" font-size="2.6" font-weight="bold" fill="#0030a0" text-anchor="middle" '
                 f'stroke="#fff" stroke-width=".7" paint-order="stroke">{t}</text>')
    s.append(label(0, -21.5, "0 mm = end with the large module U4", 2.5, anchor="start"))
    s.append(label(W, -21.5, "127 mm = sensor end", 2.5, anchor="end"))
    return "".join(s) + "</svg>"


def inset(art, x, y, name, part, pins):
    """A piece of the top view with everything but the part (x0, y0, x1, y1) faded, and its pin numbers."""
    r = 4.6
    x0, y0, x1, y1 = part
    fade = (f'<path fill="#fff" fill-opacity=".72" fill-rule="evenodd" d="M{x - r} {y - r}h{2 * r}v{2 * r}h{-2 * r}z'
            f'M{x0} {y0}V{y1}H{x1}V{y0}z"/>')
    marks = "".join(f'<text x="{px}" y="{py}" font-size="1.05" font-weight="bold" fill="#c00000" text-anchor="middle" '
                    f'stroke="#fff" stroke-width=".35" paint-order="stroke">{t}</text>' for t, px, py in pins)
    return (f'<div class="inset"><svg viewBox="{x - r} {y - r} {2 * r} {2 * r}" width="52mm" height="52mm" '
            f'xmlns="http://www.w3.org/2000/svg" font-family="Arial">{art}{fade}{marks}</svg><p>{name}</p></div>')


CSS = """@page{size:A4;margin:11mm 13mm}body{font:9.4pt/1.32 Arial,sans-serif;margin:0;color:#000}
h1{font-size:15pt;margin:0 0 1mm}h2{font-size:12pt;margin:3mm 0 1.5mm;border-bottom:.4mm solid #000}
ol{margin:1.5mm 0;padding-left:6mm}li{margin:.9mm 0}table{border-collapse:collapse;width:100%;font-size:8.9pt}
td,th{border:.2mm solid #888;padding:1mm 1.6mm;vertical-align:top;text-align:left}th{background:#eee}
.page{break-after:page}.row{display:flex;gap:6mm;align-items:flex-start}.inset{width:52mm}.inset svg{border:.3mm solid #888}
.inset p{margin:.8mm 0;font-size:8.6pt}.red{color:#d00000;font-weight:bold}.green{color:#007030;font-weight:bold}"""


def html(art, red):
    turn = {r["Designator"]: r["Rotation"] for r in csv.DictReader(CPL.open(encoding="utf-8-sig"))}
    green = {k: ", ".join(f"{a}–{b}" for a, b in gaps(v)) for k, v in red.items()}
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>ClimaSense 2.0: notes for the order</title>
<style>{CSS}</style><body><div class="page">
<h1>ClimaSense 2.0: panel and assembly notes</h1>
<p>These two pages are part of the order. Please follow every point. If you cannot, or something is unclear, please ask us
<b>before production</b>. All drawings show the top side.<br>Notes of {DATE}, for climasense-2.0-gerbers.zip, climasense-2.0-bom.csv and climasense-2.0-cpl.csv with {len(turn)} placements per board.</p>
<h2>1 Panel and board</h2>
{panel(art, red)}
<ol>
<li><b>Rails on the two long edges only. No V-cut.</b> Parts overhang both long edges: USB socket J1 by 0.5 mm (bottom), push buttons
SW1 and SW2 by up to 0.7 mm (top). Join the rails with routed slots and mouse-bite tabs. One board per panel; the rails may be as wide as you
need for your smallest panel (70 × 70 mm).</li>
<li><b>Tabs only in the <span class="green">green</span> stretches</b>, in mm from the U4 end: top {green["top"]}; bottom {green["bottom"]}.
No tab in a <span class="red">red</span> stretch. <b>One tab must be at {MUST[0]}–{MUST[1]} mm of the bottom edge</b>: it holds the sensor end.
The tracks near the edge there are intended: please do not move a tab out of the green stretches, ask us instead.</li>
<li>Mouse-bite holes: on the board outline, no hole edge more than 0.40 mm inside the outline, at least 0.30 mm from any hole edge to copper
(tracks run 0.7 mm inside the edges). Holes of 0.60 mm centred on the outline are fine. We cut the tabs and trim the stubs ourselves.</li>
<li>Please add tooling holes and fiducials to the rails, none on the board. The holes and milled slots inside the board are intentional.</li>
<li><b>The notch in the short edge at 0 mm is intentional</b> (6.3 × 20.0 mm, 7.0 to 27.0 mm from the top edge, inner corners R 1.0 mm): the antenna
end of U4 hangs over it. Please mill it exactly as drawn and leave no bridge, tab or rail in it.</li>
<li><b>Solder mask openings exactly as in our Gerber files</b>, neither larger nor smaller. Keep the 0.15 mm dams at U2 and U15.
Intentional: U8 has one opening of 2.30 × 2.30 mm over all ten pads (no mask under the part). The openings of J1, SW1, SW2, U4,
the two anchors of J5, U1 pin 3 and U3 pin 2 are as large as the pads.</li>
<li><b>The 0.5 mm hole under U11 is not plated</b> (sound port of a microphone). The four copper rings at the shell legs of J1 are 0.20 mm wide:
please keep them.</li>
</ol></div>
<h2>2 Assembly (top side only)</h2>
<ol>
<li><b>One reflow pass</b>, convection. No wave, dip or vapour-phase soldering. Your standard profile (240 ± 5 °C) is fine if it stays within:
<b>U6 and U7 at most 245 °C everywhere, including the cap of U6</b>; U6: average rise below 3 °C/s, less than 30 s at peak, less than 60 s above
220 °C, cooling below 4 °C/s; U7: at most 30 s at peak, cooling below 4 °C/s. If you cannot, please tell us.</li>
<li><b>Stencil 0.10 mm.</b> Openings of J1, U6, U7, U8, U11, U13, U14 and U15 exactly as in our paste layer, neither larger nor smaller.</li>
<li><b>No washing, no ultrasonic cleaning, no coating.</b> The board carries humidity, gas and pressure sensors and an open microphone.</li>
<li><b>X-ray U6, U7, U8 and U11 on every board.</b> <b>No rework of U6, U7, U8 or U11</b>: no added flux, no hot air, no soldering iron. If one
has a fault, please tell us first.</li>
<li><b>Packing:</b> metallised shielding ESD bags. No pink or blue polyethylene bags, no bubble foil or foam on the boards, no adhesive tape
inside, no vacuum.</li>
<li><b>Drying:</b> do not bake U6 and U7 (both MSL 1), not even at low temperature. U12 (MSL 2a) on its tape: at most 45 °C.</li>
</ol>
<div class="row">
{inset(art, 32.5, 21.2, "<b>U1</b> (C915089, SC-70-3): its <b>single pin</b> (3) points to USB socket J1 at the <b>bottom</b> edge, pin 1 is at the top right.",
       (31.15, 19.35, 33.85, 23.05), ((2, 31.85, 19.1), (1, 33.15, 19.1), (3, 32.5, 24.05)))}
{inset(art, 69.7, 28.4, "<b>U3</b> (C5151474, SOT-23-5): the side with <b>three pins</b> points to the <b>top</b> edge, pin 1 on the right, at the triangle.",
       (67.95, 26.3, 71.7, 31.0), ((3, 68.75, 26.1), (2, 69.7, 26.1), (1, 70.65, 26.1), (4, 68.75, 32.0), (5, 70.65, 32.0)))}
<div><p style="margin-top:0"><b>Place U1 and U3 as drawn here, not by the rotation number.</b> Both pictures are cut from the top view, top edge up.</p>
<p>Our placement file says {turn["U1"]} for U1 and {turn["U3"]} for U3. If your library draws the part in another position, change the number, not the
orientation. If your placement picture shows either part in any other way, please ask us before production.</p></div></div>
<table style="margin-top:2mm"><tr><th style="width:27mm">Part</th><th>Please note</th></tr>
<tr><td><b>J1</b> USB-C socket</td><td>Seat it flat, by its two pegs and four legs. Do not shift it to match your library pads: our signal pads follow the maker's
drawing and are shorter. The stencil openings at the four shell legs are larger than the pads on purpose (rear 1.00 × 3.00 mm; front, at the board edge, 1.525 × 1.85 mm).
The slots may be partly filled, but solder must wet the leg and the pad on <b>all four legs</b>: please inspect them, and ask us before any hand soldering.</td></tr>
<tr><td><b>J5</b> display socket</td><td>Do not open or move its flip lock. Leave it as delivered.</td></tr>
<tr><td><b>J6</b></td><td>Stays empty (12 plated holes and an outline). We fit this module ourselves.</td></tr>
<tr><td><b>U6</b> SCD41</td><td>Pick it at the centre of the white membrane with a plastic-faced nozzle, outer diameter below 4.4 mm, at most 5 N, no mark on the membrane.
Stencil: the two openings at pins 10 and 11 (1.10 × 0.625 mm) sit 0.05 mm further out on purpose. The round 0.60 mm area
beside them, at the corner between pins 10 and 11 (lower left in the top view), stays free of solder and flux. The middle pad gets paste as drawn.</td></tr>
<tr><td><b>U7</b> SGP41</td><td>Nozzle opening over 2 mm, nothing may touch the middle 1.5 mm of its top, at most 4 N.</td></tr>
<tr><td><b>U8</b> BMP581</td><td>Stencil openings as large as its pads (0.30 × 0.325 mm). After reflow: solder at least 25 µm high, body at least 50 µm above the board.
Small nozzle with a rubber collet, at most 5 N, on the closed middle of the lid, not on the two small holes 0.47 and 0.64 mm from the centre. <b>Low acceleration at
pick-up and placing.</b></td></tr>
<tr><td><b>U11</b> microphone</td><td>No paste or flux in the 0.5 mm hole, no air into it and no vacuum on it, placing force below 9.8 N (1 kg). X-ray: good if the solder ring is closed all round
(voids are fine, no gap through the ring), the hole is free, all five small pads are soldered and no pads are bridged.</td></tr>
<tr><td><b>U15</b></td><td>Two stencil openings on each of the middle pins 5 and 6.</td></tr></table>
</body></html>"""


def main():
    text = ORDERING.read_text(encoding="utf-8")
    check_remarks(text)
    red = stretches(text)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        (x, y, w, h), art = board(tmp)
        # the plotted area runs along the middle of the outline's line, or half a line outside it
        art = f'<g transform="translate({(W - w) / 2 - x} {(H - h) / 2 - y})">{art}</g>'
        page = Path(tmp) / "notes.html"
        page.write_text(html(art, red), encoding="utf-8")
        if "--html" in sys.argv:
            OUT.with_suffix(".html").write_text(html(art, red), encoding="utf-8")
        subprocess.run([EDGE, "--headless", "--disable-gpu", f"--user-data-dir={Path(tmp) / 'edge'}",
                        "--no-pdf-header-footer", f"--print-to-pdf={OUT}", page.as_uri()], check=True, capture_output=True)
    print("wrote", OUT, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
