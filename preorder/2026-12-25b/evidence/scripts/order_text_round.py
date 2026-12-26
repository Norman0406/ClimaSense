"""Extra text round of 25 December 2026: order texts and four points for the owner's own pages.
order_text_round.py <repo> [--write]   without --write it only checks that every passage is found exactly once.
"""
import sys
from pathlib import Path

repo, write = Path(sys.argv[1]), "--write" in sys.argv
O, D, B, C, R = ("docs/hardware/ordering.md", "docs/decisions.md", "docs/hardware/rev-2.0-bring-up.md",
                 "docs/hardware/rev-2.0-case.md", "docs/hardware/rev-2.0-system.md")
E = []


def edit(page, old, new):
    E.append((page, old, new))


# --- PCB remark
edit(O, "> Rails on long edges only, NO V-cut. Mouse-bite tabs only at (mm from U4 end) top 7-24,40-48,78-97; bottom 18-26,57-68,85-92,103-109 (1 tab must), holes max 0.4mm in. Notch stays open. Mask as drawn.",
     "> Rails long edges only, NO V-cut. Mouse-bite tabs only (mm from notch end) top 7-24,40-48,78-97; bottom 18-26,57-68,85-92,103-109 (1 needed). Holes max 0.4mm inside edge. Keep notch open. Mask as drawn")
# --- assembly remark: U15 on the X-ray line (its two long pads carry the input before and after the protection)
edit(O, "X-ray U6 U7 U8 U11 on every board; NO rework", "X-ray U6-U8 U11 U15 on every board; NO rework")
# --- message
edit(O, "It says what the two remarks have no room for.", "It says what the two remarks have no room for. If the chat field cuts it off, send points 1 to 4 and 5 to 8 as two messages.")
edit(O, "3. Please place the tabs only inside the stretches named in the PCB remark, neighbouring tabs on a long edge at most 60 mm apart. Tracks run 0.7 to 0.9 mm inside the edge there by design. If you want to move a tab, please ask first.",
     "3. Please place the tabs only inside the stretches named in the PCB remark, neighbouring tabs on a long edge at most 60 mm apart. One tab must stand at 103 to 109 mm of the bottom edge. The numbers are mm along the long edge, counted from the short edge with the notch. Seen from the component side with the notch at the left, \"top\" is the upper long edge (SW1, SW2), \"bottom\" the lower one (J1).\n"
     "   \"Holes max 0.4mm inside edge\" means: mouse-bite holes of 0.5 to 0.8 mm centred on the outline are fine, but no hole may reach more than 0.40 mm inside the outline or come closer than 0.30 mm to copper. Tracks run 0.7 to 0.9 mm inside the edge there by design. If you want to move a tab, please ask first. The two rails may be as wide as your 70 mm minimum needs.")
edit(O, "on purpose: C8 0.75 mm, R13 1.6, D1 1.7, C9 2.0, C6 2.3, U5 2.45 mm. J1, SW1 and SW2 overhang the long edges. Please do not move any of them. J6 stays empty. Leave the lock of J5 as delivered.",
     "on purpose: U4 0.3 mm (its antenna end reaches over the notch), C8 0.75 mm, R13 1.6, D1 1.7, C9 2.0, C6 2.3, U5 and U6 2.45 mm. J1, SW1 and SW2 overhang the long edges. Please do not move any of them, and do not shift J1 to match a library footprint: its two pegs locate it. U5 has no centre pad on our board, on purpose. J6 stays empty. Leave the lock of J5 as delivered.")
edit(O, "5. Please do not bake U6 and U7: both are MSL 1 and need no drying (do not store or dry them above 70 C, not even briefly).",
     "5. Please do not bake U6 and U7: both are MSL 1 and need no drying (do not store or dry them above 70 C, not even briefly). Sensirion changed the SCD41 (U6) from MSL 3 to MSL 1 in 2024; your part page and an older reel label may still say 3. Have the parts in your stock been baked before?")
edit(O, "U12 is MSL 2a: if you must dry it on its tape, at most 45 C.", "U12 is MSL 2a, not 3: if you must dry it on its tape, at most 45 C.")
edit(O, "   Reflow at U6 and U7: at most 245 C everywhere, also on the cap of U6; less than 30 s at the peak, less than 60 s above 220 C, heating below 3 C/s, cooling below 4 C/s.",
     "   Stencil 0.10 mm, openings exactly as our paste layer for the parts named in the assembly remark.\n"
     "   Reflow in a convection oven, one pass, no extra flux. Fixed limits at U6 and U7: at most 245 C everywhere, also on the cap of U6; less than 30 s at the peak, less than 60 s above 220 C, heating below 3 C/s, cooling below 4 C/s. Please aim for a peak of 235 to 245 C, about 60 s above 217 C (U4 needs it) and at most 40 s above 230 C (SW1, SW2). If not everything fits, the fixed limits come first. Which peak and which times will you set, and where on the board do you measure them?")
edit(O, "U11: no air into its hole and no vacuum on it, at most 9.8 N.\n```",
     "U11: normal vacuum pick-up on its flat lid is fine; no air into and no vacuum on the hole in its underside or the 0.5 mm hole in the board, at most 7.8 N.\n"
     "   Polarity: the bands of D5 and D6 point to the bottom edge (J1), the band of D2 to the top edge, the bands of D3 and D4 to the right. U1 and U3 as in the assembly remark.\n"
     "8. Before you ship, please send us for both boards, each picture with the board's number:\n"
     "   the X-ray pictures of U6, U7, U8, U11 and U15, and if you can also of U13, U14, U2 and L2, whose joints lie underneath;\n"
     "   photos, sharp enough to judge each solder joint, of U15 (both rows), U2, J5, R43 and C43, and of the four shell legs of J1, taken obliquely from the left and from the right;\n"
     "   the feeder list or a photo of the reel labels for U2, R3, R4, R18, R22, R42, R43, R53 and C50.\n"
     "   Can you do this? If something costs extra, please tell us the price first.\n```")
# --- stop paragraph
edit(O, "If JLCPCB cannot do one of the lines of point 7, do not approve either: that is an engineering question first (the standard profile was [accepted](../decisions.md#revision-20-jlcpcbs-reflow-profile-and-drying-taken-as-they-are) on 13 December, a stated breach of Sensirion's times was not).",
     "If JLCPCB cannot do one of the lines of point 7, do not approve either: that is an engineering question first (the standard profile was [accepted](../decisions.md#revision-20-jlcpcbs-reflow-profile-and-drying-taken-as-they-are) on 13 December, a stated breach of Sensirion's times was not). The times for U4 and the buttons are wishes: an answer that keeps the fixed limits and misses one of them is no reason to stop. If point 8 is refused in part or costs extra, decide before approving what replaces the missing picture ([records](#cold-inspection-records)).")
edit(O, "On the production file measure all tabs from the U4 end, seen from the top.", "On the production file measure all tabs from the notch end (U4), seen from the component side.")
# --- records
edit(O, "evidence for the [unpowered checks](rev-2.0-unpowered.md). Send the following\nrequest alongside the assembly remark during authorized supplier review.",
     "evidence for the [unpowered checks](rev-2.0-unpowered.md). Point 8 of the\n[message](#revision-20) asks for it in short. This is the long form for later questions.")
edit(O, "confirm that U6, U7, U8 and U11 will be X-rayed.", "confirm that U6, U7, U8, U11 and U15 will be X-rayed.")
# --- decision
edit(D, "- **Risk left:** heating rates, nozzle forces and the unplated hole under the microphone now stand only in the message",
     "- **Reworded the same evening** after the last blind reviews (Norman: \"yes, do the extra text round\"), text only: the tabs are counted from the notch, because U4's name stands in no Gerber file; the sentence on the holes cannot be read as a hole size; the message also names U4 and U6 among the parts near an edge, the direction of the diodes, one reflow window for all parts, and asks for the pictures and reel labels that the check before first power needs. The assembly remark also asks for an X-ray of the input switch (U15): solder between its two long pads would bypass the protection without any other sign.\n"
     "- **Risk left:** heating rates, nozzle forces and the unplated hole under the microphone now stand only in the message")
# --- bring-up
edit(B, "Hold the boards by the edges, nothing on the sensors' openings or the SCD41's vent.",
     "Hold the boards by the edges, nothing on the sensors' openings or the SCD41's vent. Wear an ESD wrist strap: for the CO₂ sensor (U6) Sensirion calls that protection mandatory. No alcohol, cleaner or other solvent on the board or near it: it spoils the humidity part inside U6, \"in most cases, irreversibly\" (SCD4x handling instructions 2.0, pp. 2, 3).")
edit(B, "First put a thin felt-pen mark on the back of the tail (the stiffener's side) 2.1 mm from its end:",
     "The gold contacts at the ribbon's end face the board, the stiffener faces up: that is so when the panel is folded over the board as in the case, or lies face down beside J5. J5 has contacts on both sides, so a ribbon put in the other way round connects as well, with the pin order reversed, and can destroy the panel. First put a thin felt-pen mark on the back of the tail (the stiffener's side) 2.1 mm from its end:")
edit(B, "use no hot air and keep the SCD41 below 200 °C (Sensirion handling instructions §2.2).",
     "use no hot air and keep the SCD41 below 200 °C (Sensirion handling instructions §2.2). The same holds for any touch-up at J1. Wrist strap on, no-clean solder wire, no extra flux, no cleaner afterwards, fresh air.")
edit(B, "(the remark asks for U6, U7, U8 and U11 on every board) belong in the results table below. At U11 look also at",
     "(the remark asks for U6, U7, U8, U11 and U15 on every board) belong in the results table below. At U15 no solder may join the two long pads in the middle (5 and 6): it would bypass the input protection without any other sign. At U11 the solder ring must be closed all round and touch no pad. Look there also at")
# --- case
edit(C, "With today's files keep sun and lamps off the grille when the pressure matters.",
     "With today's files keep sun and lamps off the grille when the pressure matters. Shades over the CO₂ sensor (U6, four open slots above it) and the humidity sensor (U5, one) as well, with the air path left open: Sensirion recommends to protect the SCD4x from direct sunlight, which shifts its readings and ages it (SCD4x design-in guide, p. 4). The display window 0.45 mm further right and 0.50 mm lower: the model leaves out the step from the glass's edge to the film, so the visible area is x 14.80 to 64.15, y 4.35 to 28.85 and not 14.35 to 63.70, 3.85 to 28.35 (`VISIBLE` in `gen_case.py`; GDEY0213B74 specification, p. 7).")
# --- register
edit(R, "C8 0.75, R13 1.6, D1 1.7, C9 2.0, C6 2.3, U5 2.45 mm at edges without a rail: kept, named in the order (F464) |",
     "U4 0.3 (over the notch), C8 0.75, R13 1.6, D1 1.7, C9 2.0, C6 2.3, U5 and U6 2.45 mm at edges without a rail: kept, named in the order (F464). On the ordered board of revision 1.0 13 parts stood closer than 2.5 mm to an edge |")
edit(R, "| U6 SCD41 | handling instructions 2.0 p. 3 | No \"strong air blasts\": they damage the membrane for good | In the remark (F509) |",
     "| U6 SCD41 | handling instructions 2.0 p. 3 | No \"strong air blasts\": they damage the membrane for good | In the remark (F509) |\n"
     "| U6 SCD41 | handling instructions 2.0 pp. 2, 3, 5; design-in guide 1.1 p. 4 | \"Protection against ESD is mandatory\". Ethanol, isopropyl alcohol, acetone and the like spoil the humidity part, \"in most cases, irreversibly\". No vapour phase, no extra flux, at most 200 °C when other parts are soldered by hand. Direct sunlight: \"recommended to protect\" | Message to JLCPCB, bring-up page, list before the first print of the case |\n"
     "| U11 ICS-43434 | AN-1068 (sister types) at most 800 g, AN-100 at most 1 kg | Force at pick-up | 7.8 N in the message satisfies both |\n"
     "| U12 VEML6031X00 | 80007 rev. 1.4, figure 12 | \"Max. 260 °C\", at most 30 s in the band from 240 / 245 °C up. 245 °C is the band's lower line, not a limit | Not named among the 245 °C parts |")
edit(R, "3.9 kΩ on the same lands is the fallback if U15 does not switch off at all |",
     "3.9 kΩ on the same lands is the fallback if U15 does not switch off at all. The other way, 6.8 kΩ (C25917) would latch up to about 2.4 A typical, 1.9 A worst, but forces only 0.635 V at least without load, 4 to 7 % above the trip point; a slow rise of IO2 over some 20 ms does the same by firmware and keeps the margin (F446) |")

texts, bad = {}, 0
for page, old, new in E:
    p = repo / page
    t = texts.setdefault(page, p.read_text(encoding="utf-8"))
    n = t.count(old)
    if n != 1:
        bad += 1
        print(f"{page}: found {n} times: {old[:90]!r}")
    texts[page] = t.replace(old, new) if n == 1 else t
print(len(E), "passages,", bad, "not found once")
if write and not bad:
    for page, t in texts.items():
        crlf = b"\r\n" in (repo / page).read_bytes()       # keep the file's own line ends
        (repo / page).write_text(t, encoding="utf-8", newline="\r\n" if crlf else "\n")
    print("written")
