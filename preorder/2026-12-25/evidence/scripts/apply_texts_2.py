"""Round 2 of the text corrections (red team 1: F311, F312, F314, F315). apply_texts_2.py <checkout>"""
import sys
from pathlib import Path
R = Path(sys.argv[1]); H = R / "docs/hardware"
def edit(p, pairs):
    raw = p.read_bytes(); crlf = b"\r\n" in raw; t = raw.decode("utf-8").replace("\r\n", "\n")
    for a, b in pairs:
        assert t.count(a) == 1, (p.name, t.count(a), a[:70]); t = t.replace(a, b)
    p.write_bytes((t.replace("\n", "\r\n") if crlf else t).encode("utf-8")); print(p.name, len(pairs), "crlf" if crlf else "lf")

edit(H / "ordering.md", [
 ("> Rails on the 2 long edges only, routed slots + mouse bites, NO V-cut (parts overhang both edges). Tabs, holes, fiducials: see PDF at assembly remark. Mask as drawn. 0.5 mm hole at U11 is NPTH.",
  "> 2 long-edge rails with fiducials+tooling holes, mouse bites, NO V-cut. Tabs ONLY (mm from left, top view): top 7-24,40-48,78-97; bottom 18-28,57-68,85-92,103-109 (must). Mask as drawn. 0.5mm hole NPTH"),
 ("The order page takes no attachment for the PCB remark. **Stop** if it takes no PDF.",
  "The order page takes no attachment for the PCB remark, so that remark carries the tab positions itself. **Stop** if the assembly remark takes no PDF."),
 ("If JLCPCB takes no tab positions from a PDF, the rails", "If JLCPCB takes no tab positions from the remark or the PDF, the rails"),
 ("Tooling holes and fiducials only in the rails, none on the board.", "Tooling holes and fiducials are there, only in the rails, none on the board. By its guide JLCPCB adds nothing to a described panel that was not asked for."),
 ("No tab in any of the 9 stretches of the PCB remark: top", "No tab in any of the 9 stretches outside the seven of the PCB remark: top"),
 ("Ask to move any tab that stands there. One tab at 103–109 mm of the bottom edge.",
  "Ask to move any tab that stands there. One tab at 103–109 mm of the bottom edge. Measure every tab: by its [mouse-bite guide](https://jlcpcb.com/blog/mouse-bite-panelization-guide) JLCPCB adjusts the positions of a panel that is only described in words or a drawing. This look at the production file is what protects the capacitors, not the remark."),
 ("writes them from the board, the placement file and the list of tab stretches above, and stops if a remark is too long.",
  "writes them from the board, the placement file and the list of tab stretches above, and stops if a remark is too long or the PCB remark names other stretches."),
 ("Cut each routed tab free at the rail and trim the stub flush without twisting or cutting into the board.",
  "Cut each routed tab free at the rail and trim the stub flush without twisting or cutting into the board. Keep the back in view at the bottom edge: the microphone's clock runs there 0.7 mm inside the edge."),
])
edit(H / "rev-2.0-bring-up.md", [
 ("A pad without solder: note it and switch the sound level off in the setup portal on that board until it has been reviewed.",
  "A pad without solder: note it and, right after that board's first start, switch the sound level off in the setup portal until it has been reviewed (it is on by default)."),
 ("can read off for up to five days after soldering (Sensirion). Judge its readings after that.",
  "can read off for up to five days after soldering (Sensirion). Judge its readings after that, and start no forced recalibration before."),
 ("For each USB-C charger to be used make ten cold starts.",
  "The release of step 6 must contain the change to three readings in a row (F201 of the [pre-order check](rev-2.0-preorder-check-2026-12-24.md#firmware-work)); today's firmware does not. Repeat a pass made without it. For each USB-C charger to be used make ten cold starts."),
 ("Put a thin mark on the back of the tail 2.1 mm from its end first: seated, the mark stands at J5's face, and 3 to 4 mm of the stiffener stay outside.",
  "First put a thin felt-pen mark on the back of the tail (the stiffener's side) 2.1 mm from its end: seated, the mark stands at J5's face, and about 3 to 5 mm of the stiffener stay outside."),
 ("Above about 0.5 K: correct it in software and recalculate the humidity.",
  "Above about 0.5 K: correct it in the system that receives the MQTT values and recalculate the humidity there. The unit's own panel keeps showing the uncorrected value; the firmware has no setting for it yet."),
 ("on rows P1 (TP1 to TP4) and P2: a cracked input capacitor shows only there.",
  "on row P1 with red on TP1 and black on TP4 (ground), and on row P2: a shorted input capacitor shows only there."),
 ("S3 also counts in its form with one face at a time,", "P6c without such a mode counts as an inspection-only row too, with the view of the stripes and joints of D2, D3 and D4, and decides about the panel only. S3 also counts in its form with one face at a time,"),
])
edit(H / "rev-2.0-case.md", [
 ("the PCB remark asks JLCPCB for mouse bites reaching into the edge.", "JLCPCB's mouse bites reach into the edge."),
 ("the USB opening 0.6 mm lower and 13.4 mm wide, with the vents below it adapted", "the lower edge of the USB opening 0.6 mm lower (its upper edge stays) and the opening 13.4 mm wide, with the vents below it adapted"),
 ("or file the lower edge of the opening by up to 0.6 mm. USB Type-C allows plug bodies up to 12.85 × 7.0 mm, the opening",
  "or file the lower edge of the opening by up to 0.6 mm, with the board out, and remove the dust. USB Type-C allows plug bodies up to 12.85 × 7.0 mm (release 2.5; 12.35 × 6.5 mm in release 2.0), the opening"),
 ("5. On the wall: screw heads at most 7 mm wide and 2.3 mm thick. The case slides on without pressing. A longer head pushes",
  "5. On the wall: screw heads 6 to 7 mm wide and at most 2.3 mm thick, shank at most 3.5 mm. The case slides on without pressing. A thicker head pushes"),
])
edit(H / "rev-2.0-unpowered.md", [
 ("Second pair: D4 and D3 in series, about 0.2 to 0.7 V. Swapped, both settle at overload. Overload in the first direction means an open or turned diode or a tip without contact: place both again. A voltage in both directions means a shorted diode. Stop either way: no panel on this board.",
  "Second pair: D4 and D3 in series, about 0.2 to 0.7 V and about twice the first reading (1.5 to 2.5 times). Swapped, both settle at overload. Overload in the first direction means an open or turned diode or a tip without contact. A voltage in both directions means a shorted diode. A second reading about equal to the first means that D3 or D4 is shorted. On any of these, and on any other value outside the ranges, place both tips again and repeat once. If it stays, stop: no panel on this board. Without such a meter look at the stripes and both joints of D2, D3 and D4 under magnification; the row then counts as inspection-only and decides about the panel only."),
])
edit(H / "rev-2.0-unpowered.csv", [
 ("Diode mode - D4 and D3: 0.2 to 0.7 V forward and overload reversed", "Diode mode - D4 and D3: 0.2 to 0.7 V forward (1.5 to 2.5 times the row above) and overload reversed; repeat once before a stop; meter outside the guide's limits = look at the stripes and both joints of D2 D3 and D4"),
])
edit(R / "hardware/rev-2.0/tools/gen_order_notes.py", [
 ('MUST = (103, 109)       # the one stretch of the bottom edge that needs a tab\n',
  'MUST = (103, 109)       # the one stretch of the bottom edge that needs a tab\nDATE = "25 December 2026"   # of the notes\' text\n'),
 ('def check_remarks(text):\n', 'def check_remarks(text):\n    remarks = {}\n'),
 ('        print(f"{name}: {len(m[1])} of {limit} characters")\n',
  '        print(f"{name}: {len(m[1])} of {limit} characters")\n'
  '        remarks[name] = m[1]\n'
  '    green = {k: ",".join(f"{a}-{b}" for a, b in gaps(v)) for k, v in stretches(text).items()}\n'
  '    if f"top {green[\'top\']}; bottom {green[\'bottom\']}" not in remarks["PCB remark"]:\n'
  '        sys.exit(f"PCB remark: names other tab stretches than top {green[\'top\']}; bottom {green[\'bottom\']}")\n'),
 ('(115.8, 30.2, "U11")):', '(115.8, 30.2, "U11"), (29.2, 22.2, "U1"), (39.3, 18.3, "U2"), (45.2, 25.6, "U15"), (74.2, 29.4, "U3")):'),
 ('<b>before production</b>. All drawings show the top side.</p>',
  '<b>before production</b>. All drawings show the top side.<br>Notes of {DATE}, for climasense-2.0-gerbers.zip, climasense-2.0-bom.csv and climasense-2.0-cpl.csv with {len(turn)} placements per board.</p>'),
 ('(tracks run 0.7 mm inside the edges). We cut', '(tracks run 0.7 mm inside the edges). Holes of 0.60 mm centred on the outline are fine. We cut'),
 ('the hole is free and no pads are bridged.</td>', 'the hole is free, all five small pads are soldered and no pads are bridged.</td>'),
])
