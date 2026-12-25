"""Round 3 of the text corrections (red team 2: F316 to F320). apply_texts_3.py <checkout>"""
import sys
from pathlib import Path
R = Path(sys.argv[1]); H = R / "docs/hardware"
def edit(p, pairs):
    raw = p.read_bytes(); crlf = b"\r\n" in raw; t = raw.decode("utf-8").replace("\r\n", "\n")
    for a, b in pairs:
        assert t.count(a) == 1, (p.name, t.count(a), a[:70]); t = t.replace(a, b)
    p.write_bytes((t.replace("\n", "\r\n") if crlf else t).encode("utf-8")); print(p.name, len(pairs), "crlf" if crlf else "lf")

edit(H / "ordering.md", [
 ("> 2 long-edge rails with fiducials+tooling holes, mouse bites, NO V-cut. Tabs ONLY (mm from left, top view): top 7-24,40-48,78-97; bottom 18-28,57-68,85-92,103-109 (must). Mask as drawn. 0.5mm hole NPTH",
  "> Rails on long edges only, mouse bites, NO V-cut. Tabs only within (mm from left): top 7-24,40-48,78-97; bottom 18-26,57-68,85-92,103-109 (1 tab must). Mask as drawn. 0.5mm hole NPTH. See PDF at PCBA"),
 ("The order page takes no attachment for the PCB remark, so that remark carries the tab positions itself.",
  "The order page takes no attachment for the PCB remark, so that remark carries the tab positions itself and points to the PDF."),
 ("Disable automatic approval. Enter the two short remarks below", "Disable automatic approval. Leave JLCPCB's depaneling service off: the rails are cut at home. Enter the two short remarks below"),
 ("top 7–24, 40–48, 78–97; bottom 18–28, 57–68, 85–92, 103–109 (until then also", "top 7–24, 40–48, 78–97; bottom 18–26 (18–28 until 2026-12-25), 57–68, 85–92, 103–109 (until 23 December also"),
 ("and can follow every point. If not, which one?\"",
  "and can follow every point. If not, which one? Please place the tabs only inside the given stretches. Tracks run 0.7 to 0.9 mm inside the edge there by design. If you want to move a tab, please ask first.\""),
 ("Tooling holes and fiducials are there, only in the rails, none on the board. By its guide JLCPCB adds nothing to a described panel that was not asked for.",
  "Tooling holes and fiducials are there, only in the rails, none on the board: the form says that JLCPCB adds them by default when the design has none, its mouse-bite guide leaves them to the customer when a panel is only described."),
 ("bottom 0–18, 28–57, 68–85, 92–103, 109–127 mm. Ask to move any tab that stands there. One tab at 103–109 mm of the bottom edge. Measure every tab: by its",
  "bottom 0–18, 26–57, 68–85, 92–103, 109–127 mm. Ask to move any tab that stands there. One tab at 103–109 mm of the bottom edge. Measure every tab: at least 5 mm long ([JLCPCB's minimum](https://jlcpcb.com/capabilities/Capabilities) with mouse bites) and wholly inside its stretch. By its"),
 ("  - bottom 28–57 remains one continuous no-tab stretch for the USB connector, the `+5V` tracks and C26.",
  "  - bottom 26–57 (28–57 until 2026-12-25, which reached over the copper ring of the USB connector's front leg and left 0.6 mm to its shell for cutting and filing) is one continuous no-tab stretch for the USB connector, the `+5V` tracks and C26."),
 ("Keep the back in view at the bottom edge: the microphone's clock runs there 0.7 mm inside the edge.",
  "Never cut or file past the outline: the microphone's clock runs on the back 0.7 mm inside the bottom edge, the radar's receive line on the front 0.9 mm inside the top edge."),
 ("and stops if a remark is too long or the PCB remark names other stretches.",
  "and stops if a remark is too long or the PCB remark does not name exactly these stretches."),
])
edit(H / "rev-2.0-case.md", [
 ("and the rails' stubs: JLCPCB's mouse bites reach into the edge.",
  "and the rails' stubs: the order notes ask for the holes on the outline. File flush what stands out; the case leaves 0.3 mm."),
])
edit(H / "rev-2.0-unpowered.md", [
 ("For each Setup and F3 inspection row, use the two status columns and identify",
  "For each Setup and F3 inspection row, and for P4a and P6c where they are done\nby eye, use the two status columns and identify"),
])
edit(H / "rev-2.0-system.md", [
 ("Keep the [28–57 no-tab span and supported cutting](ordering.md). Nearest", "Keep the [no-tab span](ordering.md) (28–57, since 25 December 2026 26–57) and\n  supported cutting. Nearest"),
])
edit(R / "hardware/rev-2.0/tools/gen_order_notes.py", [
 ('''    if f"top {green['top']}; bottom {green['bottom']}" not in remarks["PCB remark"]:
        sys.exit(f"PCB remark: names other tab stretches than top {green['top']}; bottom {green['bottom']}")
''', '''    want, pcb = f"top {green['top']}; bottom {green['bottom']}", remarks["PCB remark"]
    if want not in pcb or re.search(r"\\d+-\\d+", pcb.replace(want, "")):
        sys.exit(f"PCB remark: must name exactly these tab stretches: {want}")
'''),
 ('label(W / 2, -14, "rail (yours): tooling holes and fiducials here only", 2.8)', 'label(W / 2, -14, "rail, yours: with your tooling holes and fiducials", 2.8)'),
 ('label(W / 2, H + 16.5, "rail (yours): tooling holes and fiducials here only", 2.8)', 'label(W / 2, H + 16.5, "rail, yours: with your tooling holes and fiducials", 2.8)'),
 ('(29.2, 22.2, "U1")', '(28.8, 21.8, "U1")'),
 ('(39.3, 18.3, "U2"), (45.2, 25.6, "U15"), (74.2, 29.4, "U3")', '(39.8, 17.8, "U2"), (36.8, 25.7, "U15"), (69.7, 32.7, "U3")'),
 ('it holds the sensor end.</li>', 'it holds the sensor end.\nThe tracks near the edge there are intended: please do not move a tab out of the green stretches, ask us instead.</li>'),
 ('<li>Tooling holes and fiducials in the rails only, none on the board.', '<li>Please add tooling holes and fiducials to the rails, none on the board.'),
])
