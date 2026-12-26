"""Text corrections of phase 8 (analysis/TEXT-CORRECTIONS.md). apply_text.py <repo> <diff out> [--write] [--skip T11,...]
Every old text must occur exactly once. Without --write only the diff is written."""
import difflib, sys
from pathlib import Path
root = Path(sys.argv[1]); out = Path(sys.argv[2]); write = "--write" in sys.argv
skip = set(sys.argv[sys.argv.index("--skip") + 1].split(",")) if "--skip" in sys.argv else set()
H = "docs/hardware/"
E = [
("T1", H+"rev-2.0-bring-up.md", "from above and from the back. The slots are only partly filled by design; solder must join leg and land on all four.",
 "from above and from the back. The fillet on the component side decides: it must join leg and land on all four. The stencil fills only about a tenth to a seventh of each slot, so a good joint can look almost empty from the back; that alone is no fault."),
("T2", H+"rev-2.0-unpowered.csv", "J1 four shell legs from the back - solder in every slot", "J1 four shell legs from above - fillet joins leg and land on all four"),
("T3", H+"ordering.md", "Separately, photograph the four shell legs of the USB socket (J1) in their plated slots from the bottom face of the board, the side without parts, so that the solder in each slot is visible. A leg need not protrude.",
 "Separately, photograph the four shell legs of the USB socket (J1) from the component side, so that the fillet between leg and land is visible on each. A second picture from the bottom face is welcome but decides nothing: the slots are only partly filled by design. A leg need not protrude."),
("T4", H+"ordering.md", "No tab, measured from the module end, on the top edge between 0 and 7 mm, 24 and 40 mm, 48 and 69 mm, and 103 and 127 mm; none on the bottom edge between 0 and 18 mm, 28 and 57 mm, 68 and 72 mm, 74 and 85 mm, 92 and 99 mm, 109 and 117 mm, and 120 and 127 mm (mounting holes, the connector and the buttons, ceramic capacitors, the switch U13 and the microphone U11 near the edge).",
 "No tab, measured from the module end, on the top edge between 0 and 7 mm, 24 and 40 mm, 48 and 78 mm, and 97 and 127 mm; none on the bottom edge between 0 and 18 mm, 28 and 57 mm, 68 and 85 mm, 92 and 103 mm, and 109 and 127 mm (mounting holes, the connector and the buttons, ceramic capacitors, the switches U13 and U14, the ends of the milled slots and the microphone U11 near the edge). Please place one tab on the bottom edge between 103 and 109 mm: it holds the sensor end."),
("T4", H+"ordering.md", "  - top 48–69: the display's seven 0603 capacitors", "  - top 48–78 (48–69 until 2026-12-24): C40 (0402 on +3V3, x 72, 4.77 mm from the edge, across it), the 3.3 V radar switch U14 and its resistors R32 and R33 (3.83 mm), and the display's seven 0603 capacitors"),
("T4", H+"ordering.md", "  - bottom 74–85: C34", "  - bottom 68–85 (68–72 and 74–85 until 2026-12-24; a tab of 5 mm never fitted into the 2 mm between): U3, C4 (0805, 3.93 mm), C34"),
("T4", H+"ordering.md", "  - bottom 92–99: C35", "  - bottom 92–103 (92–99 until 2026-12-24): the lower end of the milled slot with its 3 mm bridge and the microphone's three tracks, and C35"),
("T4", H+"ordering.md", "  - top 103–127 one stretch since the pre-order check of 2026-12-12 (blind assembly review):", "  - top 97–127 since 2026-12-24, for the slot's upper end and its 3 mm bridge; 103–127 one stretch since the pre-order check of 2026-12-12 (blind assembly review):"),
("T4", H+"ordering.md", "  - Left open for tabs: top 7–24, 40–48, 69–103; bottom 18–28, 57–68, 72–74 (38–45 too until 2026-12-13), 85–92, 99–109, 117–120. JLCPCB recommends a set every 50 to 60 mm, which fits.",
 "  - Left open for tabs since the [pre-order check of 2026-12-23](rev-2.0-preorder-check-2026-12-23.md): top 7–24, 40–48, 78–97; bottom 18–28, 57–68, 85–92, 103–109 (until then also top 69–78 and 97–103, bottom 72–74, 99–103 and 117–120). JLCPCB recommends a set every 50 to 60 mm, which fits. The tab at 103–109 stays because the last 35 mm with the finest paste prints would otherwise hang on the three slot bridges. Cut it, never snap it: U8 is about 8 mm away."),
("T4", H+"ordering.md", "  - No tab in any of the 11 stretches of the PCB remark: top 0–7, 24–40, 48–69, 103–127 mm; bottom 0–18, 28–57, 68–72, 74–85, 92–99, 109–117, 120–127 mm.\n  - Ask to move a tab that stands at 96–103 mm on either edge: it is beside the end of a slot of the sensor island. No set squeezed into the short gaps at 72–74 or 117–120 mm of the bottom edge.",
 "  - No tab in any of the 9 stretches of the PCB remark: top 0–7, 24–40, 48–78, 97–127 mm; bottom 0–18, 28–57, 68–85, 92–103, 109–127 mm. Ask to move any tab that stands there. One tab at 103–109 mm of the bottom edge."),
("T5", H+"ordering.md", "The acceptance of 13 December names the SCD41 only.", "The acceptance of 13 December names the SCD41 only. U6 needs no drying: Sensirion's current datasheet (1.7, section 4.4) rates it at MSL 1."),
("T13", H+"ordering.md", "   - **Drying:** leave \"Bake Components\" at No. Ask in the order chat whether", "   - **Packing:** JLCPCB's assembly terms (5.8) take packing wishes after the order. Repeat the remark's two packing sentences in the order chat, in the same message as the question on drying.\n   - **Drying:** leave \"Bake Components\" at No. Ask in the order chat whether"),
("T6", H+"rev-2.0-bring-up.md", "A CPU restart alone does not establish that the sensors lost power.\n", "A CPU restart alone does not establish that the sensors lost power. Do not hold RESET for long on a board that is hot to the touch: the bypass diode D6 leaks with heat and can lift the 3.3 V rail while the module draws nothing.\n"),
("T7", H+"rev-2.0-system.md", "plated slots (0.60 × 1.40 or 1.70 mm) have no paste. Require a separate\nsoldering plan and inspect wetting on all four.", "plated slots (0.60 × 1.40 or 1.70 mm) had no paste until the\n[stencil openings of 23 December](../decisions.md#rev-20-usb-socket-stencil-openings-on-23-december-2026),\nwhich replace the separate soldering plan. Inspect wetting on all four."),
("T8", H+"rev-2.0.md", "in the drilled holes H1 and H2, with nylon M2 screws from the back into them.", "in the drilled holes H1 and H2. Since the case was built, M3 × 8 screws from the back form their thread in bosses there, as on the [case page](rev-2.0-case.md) (the concept had nylon M2 screws)."),
("T10", H+"rev-2.0-case.md", "3. Foam strips (0.3 mm) on the glass's three closed edges, outside the visible area.\n",
 "3. Before the glass goes in, check its room: the pocket of the front shell is at least 59.5 × 29.5 mm, and in the closed case a 1.1 mm card (the panel's upper thickness) is loose. Else sand or reprint. Foam strips (0.3 mm) go on the glass's three closed edges, outside the visible area, only if a 1.35 mm card is loose too: in a smaller gap the foam would press on the glass.\n"),
("T10", H+"rev-2.0-case.md", "4. Front shell: tilt it,", "4. Before the first full closing, unpowered: a thin strip of paper (0.05 mm or less, such as tissue) under both ledges and under the hood's rest, the shells pressed together by hand until the seam closes, no screws. Each strip must pull out with light drag. If one holds or tears, sand that rest a little and repeat, 0.3 to 0.4 mm at most, never the ring of the microphone's channel: a board at 1.76 mm would otherwise be bent at the island. The USB cable that will be used clicks home with the board in the back shell, and again in the closed case.\n5. Front shell: tilt it,"),
("T10", H+"rev-2.0-case.md", "5. Turn the case over. Two M3 × 8 screws", "6. Turn the case over. Two M3 × 8 screws"),
("T10", H+"rev-2.0-case.md", "without a gap (the board in the front shell, looked at against the light along the slot),", "without a gap and without force (the paper strips of step 4 above),"),
("T11", H+"rev-2.0-bring-up.md", "On LD2412, pins 4 and 5 have no host trace", "Check that the module sits the right way round: its pin marked 5V to TP28 (LD2412) or GND to TP4 (LD2410S) is a link. On LD2412, pins 4 and 5 have no host trace"),
("T1", H+"rev-2.0-bring-up.md", "For the shell legs alone, your own clear view into all four slots from the back, before a cable is plugged in, counts as well: solder must be visible in every slot. A dry or doubtful slot means no plug.",
 "For the shell legs alone, your own clear view of all four leg fillets from the component side, before a cable is plugged in, counts as well: the fillet must join leg and land on each. A dry or doubtful leg means no plug."),
("T12", H+"rev-2.0-bring-up.md", "(S3 needs both faces; P4 is inconclusive on a meter whose test voltage leaves D6 off)", "(S3 needs both faces)"),
("T12", H+"rev-2.0-bring-up.md", "P4 in both polarities **with** the Setup row for D6's stripe (the bypass diode the right way round, no path from 5 V to 3.3 V, which is also the cold check for a bridged converter switch)",
 "P4 in both polarities (no short from 5 V to 3.3 V, which is also the cold check for a bridged converter switch, and not the pattern of a turned D6) **with** the Setup row for D6's stripe, which decides that the bypass diode sits the right way round"),
("T12", H+"rev-2.0-unpowered.md", "| Across C1, right end to left end. | This checks protected 5 V to ground even if the input switch is open. |",
 "| Across C1, right end to left end. | This checks protected 5 V to ground even if the input switch is open. With red on C1 right a good board reads from about 0.6 kΩ up to overload, because D6 leaks into the divider of the 3.3 V rail: stop below 0.3 kΩ. With the tips reversed D5 conducts, and the reading is lower and depends on the meter: only below about 10 Ω is a stop. |"),
("T12", H+"rev-2.0-unpowered.md", None, "| P4 · Main C | C1 right to C2 right, across the protected 5 V and main 3.3 V rails, in both polarities. | D6 lies between these rails and leaks so much that a good board can read about 0.1 to 1 kΩ in both directions, or lower with red on C2 right, depending on the meter. Neither is a fault. Stop below about 10 Ω. Stop if the reading with red on C1 right is clearly lower than with red on C2 right: that is the pattern of a turned D6. Then look at its stripe again under magnification. The stripe toward USB in step 1 decides the direction and is always required. |"),
("T12", H+"rev-2.0-unpowered.csv", "P1,C1.R,C1.L,Protected 5 V to ground - investigate low resistance,", "P1,C1.R,C1.L,Protected 5 V to ground - red on C1.R: stop below 0.3 kohm,"),
("T12", H+"rev-2.0-unpowered.csv", "P4,C1.R,C2.R,Investigate low resistance,", "P4,C1.R,C2.R,0.1 to 1 kohm both ways is normal - stop below 10 ohm or if clearly lower with red on C1.R,"),
]
new, old = {}, {}
for t, f, a, b in E:
    if t in skip: continue
    if f not in new: old[f] = new[f] = (root / f).read_bytes().decode("utf-8")
    s = new[f]; nl = "\r\n" if "\r\n" in s else "\n"
    if a is None:
        a = next(l for l in s.split(nl) if l.startswith("| P4 · Main C |"))
    a, b = a.replace("\n", nl), b.replace("\n", nl)
    assert s.count(a) == 1, (t, f, s.count(a), a[:70])
    new[f] = s.replace(a, b)
d = []
for f in new:
    d += difflib.unified_diff(old[f].splitlines(), new[f].splitlines(), "a/" + f, "b/" + f, n=0, lineterm="")
    if write: (root / f).write_bytes(new[f].encode("utf-8"))
out.write_text("\n".join(d) + "\n", encoding="utf-8", newline="\n")
r = new[H + "ordering.md"]; i = r.index("  > Parts overhang both long edges"); print("PCB remark", len(r[i + 4:r.index("\n", i)].rstrip("\r")), "characters;", len(new), "files;", "written" if write else "dry run")
