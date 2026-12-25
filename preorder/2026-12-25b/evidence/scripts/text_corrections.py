"""Text corrections of the pre-order check of 25 December 2026, last round.

usage: python text_corrections.py <repo copy> [group ...]     apply all groups, or only the named ones
       python text_corrections.py --table <file>              write the list as Markdown

Every old text has to occur exactly once. The groups are the later commits, in this order: remarks, c50, vias, corners,
r53, charger, pages.
"""
import shutil
import sys
from pathlib import Path

NEW = Path(__file__).resolve().parents[2] / "analysis/new-files"
BU, UN, CSV = "docs/hardware/rev-2.0-bring-up.md", "docs/hardware/rev-2.0-unpowered.md", "docs/hardware/rev-2.0-unpowered.csv"
CASE, ORD, DEC = "docs/hardware/rev-2.0-case.md", "docs/hardware/ordering.md", "docs/decisions.md"
SYS, REV, LAY = "docs/hardware/rev-2.0-system.md", "docs/hardware/rev-2.0.md", "docs/hardware/layout.md"
FOOT, REC, STATUS = "docs/hardware/footprints.md", "docs/research/rev-2.0-recovery.md", "docs/hardware/current-status.md"
RSYS, RBOUNDS, RREC = (f"docs/research/rev-2.0-{n}.py" for n in ("system", "hardware-bounds", "recovery"))
RRESET, NEXT = "docs/research/rev-2.0-reset.py", "docs/hardware/next-revision.md"
GROUPS = ("remarks", "c50", "vias", "corners", "r53", "charger", "pages")
E, OPS = [], []


def e(no, group, finding, f, old, new):
    E.append((no, group, finding, f, "text", old, new))


def line(no, group, finding, f, start, new):
    """The whole line that begins with `start` becomes `new`."""
    E.append((no, group, finding, f, "line", start, new))


def after(no, group, finding, f, start, new):
    """`new` goes below the line that begins with `start`."""
    E.append((no, group, finding, f, "after", start, new))


# ----------------------------------------------------------------- the order's text, without a PDF
R = "remarks"
line("T1", R, "F464, F508, F509, PDF", ORD, "  > Attached PDF is part of this order:",
     "  > Open sensors: no washing, cleaning or coating; no air on U6/U11. Do not bake U6/U7. Stencil 0.10 mm, openings of all U parts, J1, J5, D1, D6 exactly as our paste layer. ONE reflow pass, U6/U7 max 245 C. X-ray U6 U7 U8 U11 on every board; NO rework of these, ask us. Leave J5 lock as delivered. J1 flat, solder on all 4 shell legs; ask before hand soldering. U1: single pin points to J1. U3: side with 3 pins points to top edge. Parts near edges/slots intended. Metallised ESD bags, no foam or tape.")
e("T1", R, "PDF", ORD, "- **Assembly remark**, with the order notes attached. The previous", "- **Assembly remark** (at most 500 characters, nothing attached). The previous")
line("T2", R, "PDF", ORD, "  > Rails on long edges only, mouse bites, NO V-cut.",
     "  > Rails on long edges only, NO V-cut. Mouse-bite tabs only at (mm from U4 end) top 7-24,40-48,78-97; bottom 18-26,57-68,85-92,103-109 (1 tab must), holes max 0.4mm in. Notch stays open. Mask as drawn.")
line("T2", R, "PDF", ORD, "- **PCB remark** (replaces revision 1.0's;",
     "- **PCB remark** (at most 200 characters; replaces revision 1.0's). \"The remark\" in the notes below means these two short remarks, in the older notes the long ones before them:")
line("T3", R, "PDF", ORD, "**The message for JLCPCB's order chat.**",
     "**The message for JLCPCB's order chat.** Paste it right after placing the order: JLCPCB takes such points only then. It says what the two remarks have no room for. No file goes with the order but the three order files ([decision](../decisions.md#rev-20-order-remarks-without-a-pdf-on-25-december-2026)).")
line("T3", R, "PDF", ORD, "1. Have you read the attached PDF",
     "1. Have you read the PCB remark and the assembly remark to the end, and can you follow every sentence? If not, which one?")
line("T3", R, "PDF", ORD, "2. The notch in the short edge at 0 mm,",
     "2. The notch in the short edge at 0 mm, under the antenna end of U4 (6.3 x 20.0 mm, 7 to 27 mm from the top edge), is intentional. Will you mill it exactly as drawn, with no bridge, tab or rail in it?")
line("T3", R, "PDF, F464", ORD, "3. Please place the tabs only inside the given stretches",
     "3. Please place the tabs only inside the stretches named in the PCB remark, neighbouring tabs on a long edge at most 60 mm apart. Tracks run 0.7 to 0.9 mm inside the edge there by design. If you want to move a tab, please ask first.\n"
     "4. Some parts stand closer than 2.5 mm to a milled slot, to the notch or to a short edge, on purpose: C8 0.75 mm, R13 1.6, D1 1.7, C9 2.0, C6 2.3, U5 2.45 mm. J1, SW1 and SW2 overhang the long edges. Please do not move any of them. J6 stays empty. Leave the lock of J5 as delivered.")
e("T3", R, "PDF", ORD, "\n4. Please do not bake U6 and U7: both", "\n5. Please do not bake U6 and U7: both")
e("T3", R, "PDF", ORD, "\n5. Please pack the assembled boards in", "\n6. Please pack the assembled boards in")
after("T3", R, "PDF, F411, F479, disposition-1", ORD, "6. Please pack the assembled boards in",
      "7. Please confirm these points, or tell us which one you cannot do:\n"
      "   Board: the 0.5 mm hole under U11 stays unplated (it is in the NPTH drill file). The 0.20 mm copper rings at the shell legs of J1 stay as drawn. Tooling holes and fiducials only in the rails.\n"
      "   Reflow at U6 and U7: at most 245 C everywhere, also on the cap of U6; less than 30 s at the peak, less than 60 s above 220 C, heating below 3 C/s, cooling below 4 C/s.\n"
      "   Pick-up: U6 at the centre of its white membrane, plastic-faced nozzle below 4.4 mm outer diameter, at most 5 N. U7: nozzle opening over 2 mm, nothing on the middle 1.5 mm, at most 4 N. U8: rubber collet on the closed middle of the lid, not on its two small holes, at most 5 N, low acceleration. U11: no air into its hole and no vacuum on it, at most 9.8 N.")
e("T3", R, "disposition-1", ORD, "or a tab stands elsewhere, do not approve: ask JLCPCB to correct it or to cancel.",
  "or a tab stands elsewhere, do not approve: ask JLCPCB to correct it or to cancel. If JLCPCB cannot do one of the lines of point 7, do not approve either: that is an engineering question first (the standard profile was [accepted](../decisions.md#revision-20-jlcpcbs-reflow-profile-and-drying-taken-as-they-are) on 13 December, a stated breach of Sensirion's times was not).")
line("T4", R, "PDF, own reading", ORD, "**Ready to prepare order, 2026-12-25.**",
     "**Order only the set that [current hardware status](current-status.md) names as cleared for the present board,** if it names one. The report linked there has the short table for order day; the following steps are its long form. Use the [supplier gates](rev-2.0-preorder-evidence-2026-12-15.md#order-and-receipt-gates) for payment, production approval and receipt. If a critical check is only available after payment, first establish a way to prevent production and resolve a mismatch or stop with an agreed remedy.")
e("T4", R, "PDF", ORD, "Check SHA-256 of the four actual attachments (these three and the order notes, a PDF) against that review. Stop at any mismatch. Counts alone cannot identify them. The present board has **57 BOM lines and 117 top placements** (the set frozen on 24 December: 56 and 115, on 23 December: 55 and 111). The order notes belong to the set they are frozen with: never attach them to another one. Take the frozen PDF, do not write it again on order day: every run gives another hash. Match every",
  "Check SHA-256 of these three files against that review. Stop at any mismatch. Counts alone cannot identify them. The present board has **58 BOM lines and 117 top placements** (57 lines until the evening of 25 December; the set frozen on 24 December: 56 and 115, on 23 December: 55 and 111). The frozen folder also holds both remarks as text. Match every")
e("T4", R, "PDF", ORD, "Enter the two short remarks below and attach the order notes (`climasense-2.0-order-notes.pdf`, two pages, from the frozen set) to the assembly remark with \"Attach\". The order page takes no attachment for the PCB remark, so that remark carries the tab positions itself and points to the PDF. **Stop** if the assembly remark takes no PDF.",
  "Enter the two short remarks below and leave \"Attach\" empty: the remarks are complete as they are. **Stop** if a field cuts one off.")
e("T4", R, "PDF", ORD, "If the form has no option for it, point 1 of the message covers it (PDF, part 2, item 4), and the answer comes after the order.",
  "If the form has no option for it, the assembly remark asks for it and point 1 of the message for an answer, which comes after the order.")
e("T4", R, "PDF", ORD, "Read both remarks back to their last word in the order's details and open the attached PDF there. Approve neither production file nor placement before the answer. **Stop** if a point is refused or the production file differs from the notes. If JLCPCB takes no tab positions from the remark or the PDF, the rails",
  "Read both remarks back to their last word in the order's details. Approve neither production file nor placement before the answer. **Stop** if a point is refused or the production file differs from the list under [Board options](#board-options). If JLCPCB takes no tab positions from the remark, the rails")
e("T4", R, "PDF", ORD, "leave \"Bake Components\" at No. Point 4 of the message asks for the rest.", "leave \"Bake Components\" at No. The assembly remark says it for U6 and U7, point 5 of the message asks for the rest.")
e("T4", R, "PDF", ORD, "The remark still names the peak at U6 and U7, the time above 220 °C and the cooling rate (it has no sentence on drying; corrected 2026-12-13, pre-order check, delta run), but the order",
  "The remark names the peak at U6 and U7 (until 25 December also the time above 220 °C and the cooling rate, for which the form has no room), but the order")
e("T5", R, "F464, F508, F509", ORD, "Why J1 has its own stencil openings (Norman, 23 December 2026,",
  "Why the remark names all U parts, both connectors, D1 and D6 (25 December 2026, pre-order check, F508): by its [stencil standard](https://jlcpcb.com/help/article/opening-process-standard-of-stencil) JLCPCB reshapes the opening of every part the order does not name, unless a remark asks for \"apertures exactly the same as your paste layer\". Until then the remark named eight parts, and U1 to U5, U12, U16, D1, D6 and J5 would have got JLCPCB's own openings (U5 a longer one, U2 and U4 narrower ones). \"All U parts\", not \"all ICs\": JLCPCB may not count the sensors U5, U6, U8 and U11 as ICs, and theirs are the most special openings. D6's are 0.10 mm smaller on every side than its lands, on purpose. Q1's equal its lands, so it needs no word. The chip parts stay out of the list: there JLCPCB's shapes help against solder beads. No air on U6, because Sensirion's SCD4x handling instructions (2.0, page 3) keep \"strong air blasts\" off its membrane (F509). \"Parts near edges/slots intended\", because JLCPCB's assembly terms (2.3) want 2.5 mm from a part's body to an edge; six parts at the slots, the notch and the sensors' short edge stand closer on purpose (F464, point 4 of the message). On the long edges the rails give the distance.\n\nWhy J1 has its own stencil openings (Norman, 23 December 2026,")
line("T35", R, "PDF", ORD, "- **The form's limits.**",
     "- **The form's limits.** JLCPCB's order page takes 200 characters as PCB remark and 500 as assembly remark (read in the page's script on 25 December 2026). **Both remarks have to stand by themselves: Norman sends no PDF with the order** ([decision](../decisions.md#rev-20-order-remarks-without-a-pdf-on-25-december-2026)). `python hardware/rev-2.0/tools/check_order_remarks.py` checks their length and that the PCB remark names exactly the tab stretches of the list above. Run it after every change to either. Earlier versions: the long remarks of up to 4,229 characters, `git show f6cc6ee:docs/hardware/ordering.md`; the two-page PDF of 25 December, `git show aa674ed:hardware/rev-2.0/fab/climasense-2.0-order-notes.pdf`.\n"
     "\n"
     "**What the remarks no longer say, and who covers it** (25 December 2026). The reasons further below were written for the longer versions; they still give the makers' sources.\n"
     "\n"
     "| Left out | Covered by |\n"
     "| --- | --- |\n"
     "| Tooling holes and fiducials only in the rails, the 0.5 mm hole under U11 unplated, the narrow copper rings at J1's legs, the slots, single mask openings (U8, U2, U15) | the [list for the production file](#board-options); point 7 of the message for the first three; the PCB remark says \"Mask as drawn\" |\n"
     "| Pictures of U1 and U3 | one sentence each in the assembly remark, the table of the [placement preview](#placement-preview-what-is-new) |\n"
     "| Heating and cooling rates, time above 220 °C, no wave or vapour phase | \"ONE reflow pass\", point 7 of the message for the times and rates; JLCPCB's standard profile as [accepted on 13 December](../decisions.md#revision-20-jlcpcbs-reflow-profile-and-drying-taken-as-they-are) |\n"
     "| Nozzles, forces and pick points of U6, U7, U8 and U11 | point 7 of the message; the reasons stand below |\n"
     "| J6 empty, U12's drying, bags without polyethylene, no vacuum | the message for the order chat |\n"
     "| When the X-ray of the microphone passes: solder ring closed all round, hole free, five small pads soldered, nothing bridged | whoever reads the pictures on receipt |")
e("T36", R, "PDF", ORD, "is open: no bridge, tab or rail in it (PDF, part 1, item 5).",
  "is open: 6.3 × 20.0 mm, 7 to 27 mm from the top edge, inner corners round (R 1.0 mm), no bridge, tab or rail in it.\n"
  "  - The two closed slots and the cut round the humidity sensor (U5) are 1.5 mm wide and drawn with round inner corners (R 0.75 mm, since 25 December). None is filled, bridged or missing.\n"
  "  - The 0.5 mm hole under the microphone (U11) is not plated. The four copper rings at J1's shell legs are still 0.20 mm wide.")
e("T36", "corners", "F465", ORD, "- The outline with two closed slots, the cut round the SHT45 tongue and the notch", "- The outline with two closed slots with round ends, the cut round the SHT45 tongue with round inner corners, and the notch")
e("T6", "pages", "own reading", ORD, "  R3, R4, R18, R42 and R43 tied to the placements and production lot.", "  R3, R4, R18, R22, R42, R43, R53 and C50 tied to the placements and production lot.")
e("T37", R, "PDF", CASE, "and the rails' stubs: the order notes ask for the holes on the outline.", "and the rails' stubs: the PCB remark lets the holes reach at most 0.4 mm into the board.")
e("T37", R, "PDF", SYS, "| Two short remarks and a two-page PDF (F289) |", "| Two short remarks and, since the evening of 25 December, no file with them (F289) |")
e("T37", R, "F508", SYS, "| The remark names eight parts and the 0.10 mm stencil (F205, F276) |", "| The remark names all U parts, J1, J5, D1 and D6 and the 0.10 mm stencil (F205, F276, F508) |")
OPS += [(R, "delete", "hardware/rev-2.0/tools/gen_order_notes.py"), (R, "delete", "hardware/rev-2.0/fab/climasense-2.0-order-notes.pdf"),
        (R, "copy", "hardware/rev-2.0/tools/check_order_remarks.py")]

# ----------------------------------------------------------------- decisions
TOP = "## Rev 2.0 USB test pad away from the socket's legs on 25 December 2026\n"
e("T38", "corners", "F442, F465, F518", DEC, TOP, """## Rev 2.0 small layout corrections on 25 December 2026

Three points of the pre-order check where the board broke the wording of a maker or of JLCPCB. No fault was shown in any of them. Norman on the first: "this should be fixable", on the
second: "let's fix it", then "yes, start the last correction round". [Picture](images/rev-2.0/preorder-2026-12-25b/last-corrections.png).

- **C50, the timer capacitor at the input switch:** its solder lands are 0.45 × 0.55 mm with a gap of 0.50 mm instead of 0.40 × 0.50 with 0.40. They now reach 0.20 mm out beyond the part, like
  those of the board's small resistors, and stay inside Fenghua's ranges. JLCPCB does not support "high density" lands.
- **The two buttons (SW1, SW2):** the four ground holes of their metal frames stand beside the switches, not under them. Alps asks for that so that flux from soldering the back cannot creep into a
  switch. This order solders the front only.
- **The milled slots and the cut round the humidity sensor (U5):** their inner corners are drawn round, 0.75 mm, as the cutter leaves them anyway. JLCPCB takes no slots with sharp corners, and the
  remark has no room for a sentence on it.
- **Price:** 271 vias instead of 272. No part moves. Parts list and placement file are not touched by these three.
- **Left alone:** the solder amount under the gas sensor (U7). It equals Sensirion's own recipe, and more would bring bridges
  ([facts](hardware/rev-2.0-system.md#second-look-at-binding-sentences--25-december-2026)).
- **Revisit if:** the slots, the buttons or the setting parts of the input switch (U15) move, or the back is ever soldered by wave.

""" + TOP)
e("T39", "r53", "F471", DEC, TOP, """## Rev 2.0 larger reset resistor R53 on 25 December 2026

Norman: "fix?", answered with a proposal, then "yes, start the last correction round". Changes one value of the
[reset line](#rev-20-capacitor-and-resistor-in-the-reset-line-on-24-december-2026).

- **Decision:** R53 is 750 Ω (UniRoyal, C25132) instead of 330 Ω, on the same lands.
- **Reason:** at every switch-off the reset chip (U16) empties the capacitor C48 through R53. That was a pulse of up to 10.4 mA. TI recommends at most 5 mA and makes no exception for short pulses
  (SLVSES2J, section 7.3); 20 mA is its absolute limit. Now it is at most 4.6 mA.
- **Price:** one more line in the parts list, 58 in all, for an extended part. When the 3.3 V supply collapses steeply, the processor is stopped 8 to 9 µs later than with 330 Ω: after up to 39 µs
  below the 2.7 V its flash needs instead of 30, in the five cases calculated ([values](research/rev-2.0-recovery.md#reset-line--24-december-2026)).
- **Unchanged:** the RESET button, the release delay, the filtering. `RST` (TP33) reads about 0.25 V instead of 0.1 V while the reset is held; the module takes up to 0.75 V as low.
- **Alternatives:** 680 Ω (5.04 mA in the worst corner); 4.7 nF for C48 as well, which would win the 8 to 9 µs back for another line in the parts list and half the filtering.
- **Revisit if:** a unit restarts for no known reason, TP33 does not fall below 0.5 V with RESET held, or U16 is replaced.

""" + TOP)
e("T40", R, "PDF, F464, F508, F509", DEC, TOP, """## Rev 2.0 order remarks without a PDF on 25 December 2026

Norman: "we are not going to submit a PDF. Our order remarks need to fit in the field". Replaces the
[decision of the same day](#rev-20-order-remarks-shortened-instructions-in-a-pdf-on-25-december-2026).

- **Decision:** the order is the three order files, a PCB remark of at most 200 characters and an assembly remark of at most 500. No other file.
- **Where the rest went:** into the message for the order chat, and into the list Norman goes through on the production file and the placement picture.
  [What the remarks no longer say](hardware/ordering.md#assembly-options).
- **New in the remarks:** stencil openings of all U parts, both connectors, the LED (D1) and the diode D6 exactly as drawn, no air on the CO₂ sensor (U6) and the microphone (U11), the notch stays open, parts near edges are intended.
- **Check:** `hardware/rev-2.0/tools/check_order_remarks.py` stops if a remark is too long or the PCB remark names other tab stretches than the page. The generator of the PDF is gone.
- **Risk left:** heating rates, nozzle forces and the unplated hole under the microphone now stand only in the message (point 7), which JLCPCB reads after the order. Nothing is approved before it has answered. Single mask openings show in the production file.
- **Revisit if:** the form's limits change, or JLCPCB refuses a point.

""" + TOP)
e("T41", "charger", "F517", DEC, TOP, """## Rev 2.0 no fixed charger on 25 December 2026

Asked which charger the units will run on, Norman: "I don't know. We should have a system that automatically adapts to different chargers." Then "yes, start the last correction round and
instruct the firmware thread" to the following.

- **Decision:** no particular charger is prescribed. The limit of the input switch (U15) stays at 2 A (R42 1.65 kΩ, R22 4.7 kΩ). The firmware adapts the load to the charger; the board already has
  what that needs.
- **How:** `CC` (IO1) shows what a USB-C source offers, 0.5, 1.5 or 3 A. IO2 reads the board's own current. A USB-A charger shows nothing special on `CC`; it can perhaps be told from a computer by its
  joined data lines, which go straight to the processor (IO12, IO13). That part is an idea from data sheets, not tested.
- **Departs from:** TI's advice that a supply be rated above U15's limit (SLVSFC9C, section 8.3, a part TI excludes from its specification). Only a 3 A charger meets it.
- **What that means:** on a 1.5 or 2 A charger an overload can pull the charger down before U15 trips. The unit then restarts again and again instead of staying off. It does not get hotter for that:
  a fault behind U15 never gets more than the weaker of charger and U15 lets through.
- **Alternatives:** 1.87 kΩ with 5.36 kΩ covers 2 A chargers, 2.61 kΩ with 7.5 kΩ also 1.5 A sources. The second leaves too little room for normal use and for reading the board ID.
- **Not covered:** a short ahead of U15, at the USB socket. Only the charger limits it ([before unattended use](hardware/rev-2.0-bring-up.md#before-unattended-use), point 4).
- **Revisit if:** a unit restarts in a loop, or USB-A chargers cannot be told from computers.

""" + TOP)
e("T40", R, "PDF", DEC, "Engineering decision of the [pre-order check](hardware/rev-2.0-preorder-check-2026-12-24.md) (F289, F290, F311). Replaces the long remarks of 12 to 24 December.",
  "**Replaced on the same evening:** [no PDF goes with the order](#rev-20-order-remarks-without-a-pdf-on-25-december-2026).\n\nEngineering decision of the [pre-order check](hardware/rev-2.0-preorder-check-2026-12-24.md) (F289, F290, F311). Replaces the long remarks of 12 to 24 December.")
e("T39", "r53", "F471", DEC, "and left the choice to the requesting agent, which chose 10 nF.\n",
  "and left the choice to the requesting agent, which chose 10 nF.\n\n**R53 is 750 Ω since the evening of 25 December** ([decision](#rev-20-larger-reset-resistor-r53-on-25-december-2026)). The figures below belong to 330 Ω.\n")
e("T41", "charger", "F517", DEC, "- **The 2 A limit stays,** set by R42 alone. It works without the processor and is what a hard short needs. Firmware covers the range below it.",
  "- **The 2 A limit stays,** set by R42 alone. It works without the processor and is what a hard short needs. Firmware covers the range below it, also for\n  [weaker chargers](#rev-20-no-fixed-charger-on-25-december-2026).")

# ----------------------------------------------------------------- C50, button vias, corners
e("T42", "c50", "F442", REV, "Lands 0.40 × 0.50 mm, gap 0.40, the middle of Fenghua's ranges |", "Lands 0.45 × 0.55 mm, gap 0.50, inside Fenghua's ranges and 0.20 mm out beyond the part at each end |")
line("T42", "c50", "F442", FOOT, "| C50, Fenghua 0402B102K500NT (C1523)",
     "| C50, Fenghua 0402B102K500NT (C1523), since 2026-12-25 | 0.45 × 0.55 mm, gap 0.50 mm, 1.40 over all (0.40 × 0.50, gap 0.40 for some hours) | Fenghua's reflow lands: gap 0.30–0.50, length 0.35–0.45, width 0.40–0.60. 0.20 mm beyond the part at each end, as the board's 0402 resistors: JLCPCB's assembly terms (2.1) want no \"high density\" lands | within 0.2 mm |")
e("T42", "c50", "F442", SYS, "| Lands 0.40 × 0.50 mm, gap 0.40, the middle of all three. JLCPCB basic part |", "| Lands 0.45 × 0.55 mm, gap 0.50, inside all three (the middle of each until the evening of 25 December). JLCPCB basic part |")
after("T43", "c50", "F442", LAY, "- **USB test pad (TP1, 2026-12-25).**",
      "- **C50 (2026-12-25).** Its lands are 0.45 × 0.55 mm with a gap of 0.50 mm, inside the maker's ranges and as far out as those of the 0402 resistors. Part and place are the same.")
after("T43", "vias", "F518", LAY, "- **USB test pad (TP1, 2026-12-25).**",
      "- **Button frames (2026-12-25).** The ground vias of SW1's and SW2's frame lands stand beside the switches at y 1.5 (x 24.7, 31.4, 32.6 and 39.3), none under a body. Alps wants no through hole there because of flux from soldering the back. The stitching via at 32.2 / 3.0 went.")
after("T43", "corners", "F465", LAY, "- **USB test pad (TP1, 2026-12-25).**",
      "- **Slot corners (2026-12-25).** The inner corners of the two slots and of the cut round U5 are drawn with R 0.75 mm (`CUT_R`), half their width. JLCPCB takes no slots with sharp corners, and the cutter leaves about this radius anyway. The case's fins stay clear of it.")
e("T43", "corners", "F465", REV, "| Milled slot to the sensor island, with three bridges (x 76 to 77.5 until 2026-12-09) |", "| Milled slot to the sensor island, with three bridges (x 76 to 77.5 until 2026-12-09); inner corners R 0.75 mm since 2026-12-25 |")
e("T43", "vias", "F518", REV, "so a discharge from a finger or a plunger onto the frame goes to ground (review, finding 9).",
  "so a discharge from a finger or a plunger onto the frame goes to ground (review, finding 9). Each frame land has a via of its own beside the switch, none under it, since 2026-12-25.")

# ----------------------------------------------------------------- R53
G = "r53"
line("T44", G, "F471", REV, "| R53 | UniRoyal 0402WGF3300TCE",
     "| R53 | UniRoyal 0402WGF7500TCE, 750 Ω, 1 %, 0402 | C25132 | in the reset line at 28.0 / 7.5, between `EN` (module, R6, C48, TP33) and `RESET` (U16 and the RESET button SW1), since 2026-12-24; 330 Ω until 2026-12-25. Keeps U16 and the button from discharging C48 with more than 4.6 mA, inside TI's 5 mA ([calculation](../research/rev-2.0-recovery.md#reset-line--24-december-2026)) |")
e("T44", G, "F471", REV, "behind R53 (330 Ω, both since 2026-12-24) U16's", "behind R53 (750 Ω, 330 Ω until 2026-12-25) U16's")
e("T44", G, "F471", REV, "3.3 V when released, about 0.1 V while U16 or the button holds it low.", "3.3 V when released, about 0.25 V while U16 or the button holds it low.")
line("T44", G, "F471", FOOT, "| R51, R52, R53, UniRoyal (C25104)",
     "| R51, R52 (C25104) and R53 (C25132, 750 Ω; C25104 until 2026-12-25), UniRoyal | the board's 0402 resistor land | as R9 | within 0.2 mm |")
e("T44", G, "F471", SYS, "  Since 24 December 2026 R53 (330 Ω) limits both to 10.4 mA even with R6 bypassed,",
  "  Since 24 December 2026 R53 limits both even with R6 bypassed, to 4.6 mA with its\n  750 Ω of 25 December (10.4 mA with the 330 Ω before),")
line("T44", G, "F471", SYS, "| C48, 10 nF (C15195), and R53, 330 Ω (C25104) |",
     "| C48, 10 nF (C15195), and R53, 330 Ω (C25104), since 25 December **750 Ω (C25132)** | TLV803E SLVSES2J pp. 6, 8, 9, 12; ESP32-C6-WROOM-1 v1.4 pp. 16, 26 to 28, 40 and Fig. 9-1, which has both places (capacitor at the button, resistor drawn as 0 Ω) | C48 0.4 mm below U4's pin 3, its ground via 0.8 mm from the land's centre. R53 divides the line: 36.6 mm `EN` to the module, 12.7 mm `RESET` to U16 and SW1 (one net of 49.7 mm before) | With 750 Ω: peak 4.6 mA through U16, inside its recommended 5 mA. EN at most 0.52 V when held low against 0.75 V. In a falling supply the reset takes hold 15 to 17 µs later than without the parts in the cases calculated (with 330 Ω 10.4 mA, 0.40 V and 7 to 9 µs) ([values](../research/rev-2.0-recovery.md#reset-line--24-december-2026)) |")
e("T44", G, "F471", REC, "module's pin, and R53 (330 Ω) between that track and the two parts that pull it low, U16 and SW1\n([decision](../decisions.md#rev-20-capacitor-and-resistor-in-the-reset-line-on-24-december-2026)).\n",
  "module's pin, and R53 between that track and the two parts that pull it low, U16 and SW1\n([decision](../decisions.md#rev-20-capacitor-and-resistor-in-the-reset-line-on-24-december-2026)). R53 is **750 Ω** since the evening of\n25 December, 330 Ω before ([why](../decisions.md#rev-20-larger-reset-resistor-r53-on-25-december-2026)).\n")
line("T44", G, "F471", REC, "| Peak current when U16 or the button discharges C48 |",
     "| Peak current when U16 or the button discharges C48 | 4.6 mA at 3.434 V and R53 1 % low, less with U16's own resistance (10.4 mA with 330 Ω) | U16: ±20 mA absolute maximum, **±5 mA recommended** (SLVSES2J p. 6), with no exception for short pulses. Button: 50 mA |")
e("T44", G, "F471", REC, "| EN while held low | 0.13 V, at most 0.40 V if U16", "| EN while held low | 0.26 V, at most 0.52 V if U16")
e("T44", G, "F471", REC, "| Reset takes hold later on a steady supply | 6 µs, 9 µs with U16 as 150 Ω |", "| Reset takes hold later on a steady supply | 13 µs, 18 µs with U16 as 150 Ω |")
e("T44", G, "F471", REC, """| Load, output capacitance | Rail falls by | No capacitor | **10 nF, fitted** | 100 nF, first choice |
| --- | ---: | ---: | ---: | ---: |
| 90 mA, 35.4 µF | 2.5 V/ms | 50 µs / 2.89 V / 0 | **57 µs / 2.87 V / 0** | 124 µs / 2.70 V / 0 |
| 90 mA, 17.9 µF | 5.0 V/ms | 50 µs / 2.77 V / 0 | **57 µs / 2.73 V / 0** | 131 µs / 2.36 V / 67 µs |
| 205 mA, 35.4 µF | 5.8 V/ms | 50 µs / 2.73 V / 0 | **57 µs / 2.69 V / 2 µs** | 133 µs / 2.25 V / 78 µs |
| 355 mA, 35.4 µF | 10.0 V/ms | 50 µs / 2.52 V / 18 µs | **58 µs / 2.44 V / 26 µs** | 152 µs / 1.49 V / 120 µs |
| 205 mA, 17.9 µF | 11.5 V/ms | 50 µs / 2.45 V / 22 µs | **58 µs / 2.36 V / 30 µs** | 166 µs / 1.12 V / 138 µs |
""", """| Load, output capacitance | Rail falls by | No capacitor | **10 nF and 750 Ω, fitted** | 10 nF and 330 Ω, until 25 December | 100 nF and 330 Ω, first choice |
| --- | ---: | ---: | ---: | ---: | ---: |
| 90 mA, 35.4 µF | 2.5 V/ms | 50 µs / 2.89 V / 0 | **65 µs / 2.85 V / 0** | 57 µs / 2.87 V / 0 | 124 µs / 2.70 V / 0 |
| 90 mA, 17.9 µF | 5.0 V/ms | 50 µs / 2.77 V / 0 | **66 µs / 2.69 V / 2 µs** | 57 µs / 2.73 V / 0 | 131 µs / 2.36 V / 67 µs |
| 205 mA, 35.4 µF | 5.8 V/ms | 50 µs / 2.73 V / 0 | **66 µs / 2.64 V / 11 µs** | 57 µs / 2.69 V / 2 µs | 133 µs / 2.25 V / 78 µs |
| 355 mA, 35.4 µF | 10.0 V/ms | 50 µs / 2.52 V / 18 µs | **67 µs / 2.35 V / 35 µs** | 58 µs / 2.44 V / 26 µs | 152 µs / 1.49 V / 120 µs |
| 205 mA, 17.9 µF | 11.5 V/ms | 50 µs / 2.45 V / 22 µs | **67 µs / 2.25 V / 39 µs** | 58 µs / 2.36 V / 30 µs | 166 µs / 1.12 V / 138 µs |
""")
e("T44", G, "F471", REC, "the rail is below 2.7 V for 44 to 49 µs without a capacitor and 51 to 57 µs with 10 nF. All three columns shift alike.",
  "the rail is below 2.7 V for 44 to 49 µs without a capacitor and 59 to 67 µs with 10 nF and 750 Ω. All columns shift alike.")
e("T44", G, "F471", REC, "- With U16 as 150 Ω the 10 nF column is about 1 µs later, as 600 Ω 10 to 12 µs later and the rail up to 0.14 V lower. With 100 nF the",
  "- With U16 as 150 Ω the fitted column is 1 to 2 µs later, as 600 Ω 12 to 14 µs later and the rail up to 0.17 V lower. With 100 nF the")
e("T44", G, "F471", REC, "35 µs below 2.7 V without a capacitor, 44 µs with 10 nF, no reset", "35 µs below 2.7 V without a capacitor, 56 µs with 10 nF, no reset")
e("T44", G, "F471", REC, "Espressif's usual 1 µF serves the start-up delay, which U16 provides here. A smaller R53 would gain\nabout 3 µs and raise the peak current.",
  "Espressif's usual 1 µF serves the start-up delay, which U16 provides here. **What 750 Ω costs** against 330 Ω is\n8 to 9 µs in a steep fall. 4.7 nF for C48 would win them back, for one more line in the parts list and half the filtering.")
e("T44", G, "F471", RRESET, "R6, R53, C48 = 10e3, 330., 10e-9 ", "R6, R53, C48 = 10e3, 750., 10e-9 ")
e("T44", G, "F471", RRESET, "    return peak * 1e3, R53 * 1.01 * c * C_HIGH * log(peak / limit) * 1e6", "    return peak * 1e3, max(0., R53 * 1.01 * c * C_HIGH * log(peak / limit) * 1e6)")
e("T45", G, "F471", BU, "RESET at TP33: about 330 Ω pressed,", "RESET at TP33: about 750 Ω pressed,")
e("T45", G, "F471", BU, "TP33 stands on the module's side of the 330 Ω resistor R53,", "TP33 stands on the module's side of the 750 Ω resistor R53,")
e("T45", G, "F471", BU, "Hold RESET: about 0.1 V, not 0, because R53 (330 Ω) and R6 (10 kΩ) divide the supply.", "Hold RESET: about 0.25 V, not 0, because R53 (750 Ω) and R6 (10 kΩ) divide the supply.")
e("T45", G, "F471", BU, "About 0.1 V with RESET released: U16 or a stuck button holds the reset,", "About 0.25 V with RESET released: U16 or a stuck button holds the reset,")
e("T45", G, "F471", UN, "about 330 Ω to U16 or the RESET button behind R53.", "about 750 Ω to U16 or the RESET button behind R53.")
e("T45", G, "F471", UN, "**Third pair:** expect about 330 Ω both ways. Clearly more:",
  "**Third pair:** expect about 750 Ω both ways. About 330 Ω is the value of the parts lists before the evening of 25 December: the wrong part is fitted, stop. Clearly more:")
e("T45", G, "F471", CSV, "F5,R53.bottom,R53.top,~330 Ohm both ways. Stop near 0 Ohm or clearly more,", "F5,R53.bottom,R53.top,~750 Ohm both ways. Stop near 0 Ohm - near 330 Ohm (wrong part) - or clearly more,")
e("T45", G, "own reading", UN, "U2, R3, R4, R18, R22, R42, R43 and C50 against the approved BOM.", "U2, R3, R4, R18, R22, R42, R43, R53 and C50 against the approved BOM.")
e("T45", G, "own reading", CSV, "Setup,,,Feeder evidence - U2 R3 R4 R18 R22 R42 R43 C50,", "Setup,,,Feeder evidence - U2 R3 R4 R18 R22 R42 R43 R53 C50,")
e("T46", G, "own reading", RSYS, '("R3", "470R", "+3V3 BUCK_FB"), ("R4", "150R", "BUCK_FB GND"),', '("R3", "383R", "+3V3 BUCK_FB"), ("R4", "120R", "BUCK_FB GND"),')
e("T46", G, "F471", RSYS, '("R53", "330R", "EN RESET"),', '("R53", "750R", "EN RESET"),')
e("T46", G, "own reading", RSYS, "            for v in (3.3857, 3.463):\n", "            for v in (3.434, 3.463):\n")
e("T46", G, "own reading", RSYS, "overhead = v/(.620*.9975) + .0012 + added", "overhead = v/(.503*.9975) + .0012 + added")
e("T46", G, "F471", RBOUNDS, '("R51 R52 R53", "0402WGF3300TCE"),', '("R51 R52", "0402WGF3300TCE"), ("R53", "0402WGF7500TCE"),')
e("T46", G, "own reading", RBOUNDS, "    for rail in (3.3857, 3.463):\n        extra = rail/(.62*.9975)+.0012\n", "    for rail in (3.434, 3.463):\n        extra = rail/(.503*.9975)+.0012\n")
e("T46", G, "own reading", RREC, "o*(1/(620*(1+TOL))-1/62000)", "o*(1/(503*(1+TOL))-1/50300)")

# ----------------------------------------------------------------- register, status, next revision

# ----------------------------------------------------------------- bring-up, cold checks, case
e("T7", "pages", "own reading", BU, "R3 (383 Ω, C852748), R4 (120 Ω, C852502), R18, R42 and R43.", "R3 (383 Ω, C852748), R4 (120 Ω, C852502), R18, R22, R42, R43, R53 and C50.")
e("T8", "pages", "all below", BU, " **Read first:** a few places on this page still need the [corrections of 25 December](rev-2.0-preorder-check-2026-12-24.md#corrections-to-the-instructions). Where they differ, the corrections count.", "")
e("T9", "pages", "F475", BU, "- **USB operating limits.** Use an awake computer only for active programming.",
  "- **USB operating limits.** Use an awake computer only for active programming, at one of its own ports: behind a hub without its own supply the voltage can be too low for the board to start.")
e("T10", "pages", "F490", BU, "Press lightly with the probes, the board bends between the spacers.",
  "Press lightly with the probes, the board bends between the spacers. TP32 (`5V`) stands 1.9 mm from TP8 (`BSY`), an input of the processor module that takes 3.6 V at most: set the tip on TP32 before switching on, and never let it touch both.")
e("T11", "pages", "F329", BU, "   - Look at both ends of the milled slots, also on the bare boards: one ends 0.30 mm from a track.\n",
  "   - All five joints of the sensors' regulator (U3), above all the middle one of the three: solder joins lead and land. Otherwise no power.\n"
  "   - Look at both ends of the milled slots, also on the bare boards: one ends 0.30 mm from a track.\n")
e("T12", "pages", "own reading", BU, "each read with red toward 3.3 V, fit 470 Ω and 150 Ω and not 100 Ω at R4, 560 Ω at R3 or swapped parts;",
  "each read with red toward 3.3 V, fit 383 Ω and 120 Ω and not 100 Ω at R4, 560 Ω at R3 or swapped parts;")
e("T13", "pages", "F489", BU, "Expect a clear response without constant readings, clipping or missing frames.",
  "Expect a clear response without constant readings, clipping or missing frames: a quiet room reads about 30 to 45 dBA, speech clearly more, both units alike at 16 and at 48 kHz.")
e("T14", "pages", "F335", BU, "correct it in the system that receives the MQTT values and recalculate the humidity there.",
  "correct it in the system that receives the MQTT values and recalculate the humidity there: humidity of the room = humidity of the unit × p(T of the unit) / p(T of the unit − own heat), with p(T) = exp(17.62 × T / (243.12 + T)) and T in °C. For more accuracy measure on two days and take the mean.")
e("T15", "pages", "F486", BU, "\n    MQTT is not encrypted: anyone on the same network",
  "\n       - **With the LD2412,** the panel's limit: after two to three hours in the closed case, radar on, the air at the back of the panel is at most 15 °C warmer than the room (the panel takes 50 °C at most). It needs a thin temperature probe. Without one, a chip temperature at most 15 °C above the room passes as well; more than that decides nothing.\n"
  "\n    MQTT is not encrypted: anyone on the same network")
e("T16", "pages", "F448", BU, "Check TP28 or J6.7 against J6.6 follows the 5 V switch.",
  "Check TP28 or J6.7 against J6.6 follows the 5 V switch. With the radar running, TP32 to TP28 reads about 20 mV; above 100 mV stop: the switch (U13) limits or a joint is bad.")
e("T17", "pages", "F446", BU, "If U15 does not switch off at all, stop: 3.9 kΩ for R22 is the fallback, after a review.",
  "The result holds for the load of that moment only: by calculation U15 may restart instead of staying off once the board draws more than about 1.6 A (0.9 A at worst). If U15 does not switch off at all, stop: 3.9 kΩ for R22 is the fallback, after a review.")
e("T18", "pages", "F402, F446", BU, "reading IO2 after the board ID, a test command and a record of the last cut-off that survives without power.",
  "reading IO2 after the board ID, a test command and a record of the last cut-off that survives without power. It may drive IO2 high only to cut off, never at start, and has to raise it over about 20 ms, not at once: in the calculation U15 then stays off at a high load too.")
e("T19", "pages", "F446", BU, "The same must happen as by wire, within a second, and the board must stay dark for ten minutes.",
  "The same must happen as by wire, within a second, and the board must stay dark for ten minutes. Do it at rest and again with everything the board can run at once; how a load near 1.7 A is added needs a review first.")
e("T20", "pages", "F444", BU, "A display that stopped updating with TP31 well below 3.3 V while the board still runs has a tripped fuse:",
  "A display that stopped updating with TP31 clearly below TP2 (also near 0 V) while the board still runs has a tripped fuse:")

# --- unpowered page and sheet
e("T21", "pages", "all below", UN, "**Read first:** a few places on this page still need the [corrections of 25 December](rev-2.0-preorder-check-2026-12-24.md#corrections-to-the-instructions). Where they differ, the corrections count. The same goes for the reading sheet.\n\n", "")
e("T22", "pages", "F458", UN, "Below 10 kΩ: stop, only the charger would limit a short there.",
  "Below 10 kΩ: stop, only the charger would limit a short there. Red on TP3 to ground below about 105 Ω: stop, that is the pattern of a weak short behind the gas sensor's filter resistor (R14), which would heat unnoticed.")
e("T23", "pages", "F334", UN, "This checks protected 5 V to ground even if the input switch is open. With red on C1 right a good board reads from about 0.6 kΩ up to overload, because D6 leaks into the divider of the 3.3 V rail: stop below 0.3 kΩ. With the tips reversed D5 conducts, and the reading is lower and depends on the meter: only below about 10 Ω is a stop.",
  "This checks protected 5 V to ground even if the input switch is open. Set a fixed range of 40 kΩ or more. With red on C1 right a good board settles between about 0.6 and 15 kΩ, because D6 leaks into the divider of the 3.3 V rail. **Stop below 0.3 kΩ.** From 0.3 to 0.6 kΩ compare with the other board; a clear difference is a stop. Above about 15 kΩ D6 may be open: look at both joints and do P4a. Overload on this range: a tip has no contact; place both again, and stop if it stays. On a smaller or automatic range overload is normal. With the tips reversed D5 conducts, and the reading is lower and depends on the meter: stop only below 10 Ω.")
e("T24", "pages", "F414", UN, "These are the front equivalents of TP1 and protected 5 V.", "TP1 to TP32 on the back is the same pair.")
e("T25", "pages", "F335", CSV, "P1,TP1,TP4,Investigate low resistance,", "P1,TP1,TP4,Red on TP1: near 48 kohm; stop below 10 kohm,")
e("T26", "pages", "F458", CSV, "P1,TP3,TP4,Investigate low resistance,", "P1,TP3,TP4,Red on TP3: stop below about 105 ohm,")
e("T27", "pages", "F334", CSV, "P1,C1.R,C1.L,Protected 5 V to ground - red on C1.R: stop below 0.3 kohm; reversed: stop below 10 ohm,",
  "P1,C1.R,C1.L,Protected 5 V to ground - fixed range of 40 kohm or more; red on C1.R: 0.6 to 15 kohm; stop below 0.3 kohm; 0.3 to 0.6 kohm = compare the boards; above 15 kohm = look at D6 and do P4a; reversed: stop below 10 ohm,")

# --- case page
e("T28", "pages", "all below", CASE, "**Read first:** a few places on this page still need the [corrections of 25 December](rev-2.0-preorder-check-2026-12-24.md#corrections-to-the-instructions). Where they differ, the corrections count.\n\n", "")
e("T29", "pages", "F331", CASE, "on a dark start read TP2 before anything else. About 3.3 V points to download mode, so BOOT is held: trim or reprint the tab. About 0 V is a supply fault: stop, [fault isolation](rev-2.0-bring-up.md#fault-isolation). |",
  "on a dark start check that the plug is fully in and try once more. If it stays dark, unplug the unit, let it cool and take off the back shell; the board stays in the front shell. Read both buttons without power as the [bring-up page](rev-2.0-bring-up.md) says in its second paragraph (TP36 and TP33). A held button: trim the BOOT tab, or take 0.3 mm off the wall at RESET, and read again. If both are free, start the bare board on the bench. If it stays dark, stop: [fault isolation](rev-2.0-bring-up.md#fault-isolation). If it starts, look for what the back shell presses. **One more check:** on a cold closed unit that has run for at least a minute on the 3 A USB-C charger and sends readings, hold BOOT firmly for 5 s. The setup portal opens; that is normal: close it with a short press. If the unit restarts instead, or opens no portal and stops sending, the wall presses RESET as well: take 0.3 mm off it, and do not use BOOT on that unit while it is warm. |")
e("T30", "pages", "F335", CASE, "5. On the wall: screw heads 6 to 7 mm wide and at most 2.3 mm thick, shank at most 3.5 mm.",
  "5. On the wall: screw heads 6 to 7 mm wide and at most 2.3 mm thick, flat underneath (no countersunk screws), shank at most 3.5 mm. The underside of the head stands 1.6 to 1.7 mm from the wall. Measure it with the calipers' depth rod: wall to top of the head = thickness of the head plus 1.6 to 1.7 mm.")
e("T31", "pages", "F331, F308, F335, F510 to F512", CASE, "- **For the next print:** the lower edge of the USB opening 0.6 mm lower (its upper edge stays) and the opening 13.4 mm wide, with the vents below it adapted; a recess of 0.3 mm opposite RESET; the grille closed over 8 × 8 mm above the pressure sensor (U8), because Bosch wants no direct light on its lid and about a quarter of the sky above it shows through.",
  "- **Before the first print** (a change of the case model, a task of its own): the lower edge of the USB opening 0.6 mm lower (its upper edge stays) and the opening 13.4 mm wide, with the vents below it adapted; a recess of 0.45 mm opposite RESET, which clears the worst case of 0.73 mm above too; the gap at the buttons, given as 0.15 mm in one place of this page and as 0.08 mm in others, settled with the model; an opaque hood over the pressure sensor (U8) like the one at the SGP41: closed towards the grille, its walls down close to the board, air through a labyrinth, at least 0.1 mm above the lid. Bosch: the hole in the lid \"shall not be exposed to direct light during operation\". Closing the two slots above it is not enough, slanting light still comes through the neighbouring slots and the lower vents (pre-order check of 25 December, F512).")
e("T32", "pages", "F492", CASE, "If either falls short, the raised window of the research note (\"The front over the radar\") is the next step.",
  "If either falls short, the raised window of the research note (\"The front over the radar\") is the next step: the front 2 to 4 mm further out over the radar. Do not raise the module itself, that shortens the distance the maker wants.")

# --- older figures that a reader could take for today's
e("T33", "pages", "own reading", "docs/hardware/rev-2.0-sensor-supply.md", "## Decision and exposure\n",
  "**The figures here belong to 14 December.** They use a 3.3 V rail of 3.307 V. Since 25 December it is 3.353 V ([decision](../decisions.md#rev-20-main-33-v-rail-raised-to-335-v-on-25-december-2026), [new limits](../research/rev-2.0-recovery.md#higher-33-v-rail--25-december-2026)).\n\n## Decision and exposure\n")
e("T34", "pages", "own reading", "docs/research/rev-2.0-usb-input.md", "to 50 pF. Leave it alone and use a USB meter that passes through data and CC",
  "to 50 pF. (Since 25 December 2026 the firmware can read it through R22, and TP34 shows it.) Leave the pin itself alone and use a USB meter that passes through data and CC")

# ----------------------------------------------------------------- register, status, next revision
e("T47", "pages", "F442 to F518", SYS, "### Right-hand sensor island\n", """### Second look at binding sentences · 25 December 2026

The [pre-order check](../../preorder/2026-12-25b/findings/FINDINGS.md) of 25 December looked again at every open point for a sentence of a maker or of JLCPCB that is an instruction or a limit, not advice.
Read or calculated, nothing measured on a board.

| Part | Source | The sentence | Consequence |
|---|---|---|---|
| U16 TLV803EA30 | SLVSES2J §7.3 p. 6, pp. 20, 21 | RESET pin current 0 to ±5 mA recommended, no exception for short pulses. ±20 mA absolute | R53 750 Ω, at most 4.6 mA instead of 10.4 (F471) |
| U15 TPS259474L | SLVSFC9C §8.3 p. 60 | The supply "must be rated higher than the set current limit". Section 8 is outside TI's specification, and TI's own example sets 6 A at a 6 A source | Met with a 3 A charger only; kept on [Norman's decision](../decisions.md#rev-20-no-fixed-charger-on-25-december-2026) (F517) |
| C50 | JLCPCB assembly terms 2.1 (8 December 2026); Fenghua's general specification p. 28 | Lands of medium or low density by IPC-7351B, "high density is not supported". Fenghua: gap 0.30 to 0.50, length 0.35 to 0.45, width 0.40 to 0.60. **Gap:** IPC-7351B itself was not read | Lands 0.45 × 0.55 mm, gap 0.50: inside Fenghua's ranges, 0.20 mm beyond the part (F442) |
| Outline | JLCPCB capabilities, drilling; its blog on outlines | "Rectangular holes and slots without rounded corners are not supported". Smallest cutter 0.8 mm | Inner corners R 0.75 mm in the outline (F465) |
| Parts at edges | JLCPCB assembly terms 2.3 | Body to board edge at least 2.5 mm | C8 0.75, R13 1.6, D1 1.7, C9 2.0, C6 2.3, U5 2.45 mm at edges without a rail: kept, named in the order (F464) |
| SW1, SW2 SKRTLBE010 | Alps specification pp. 4, 5 | No through hole under or around the switch, because flux from soldering the back could creep in | The four ground vias stand beside the switches (F518) |
| Stencil | JLCPCB, opening process standard | Reshapes the opening of every part the order does not name | The remark names all U parts, J1, J5, D1 and D6 (F508) |
| U6 SCD41 | handling instructions 2.0 p. 3 | No "strong air blasts": they damage the membrane for good | In the remark (F509) |
| U7 SGP41 | data sheet 1.0 pp. 9, 19 | Conditioning "must not" exceed 10 s. Stand-off 50 to 75 µm; Sensirion's own stencil recipe gives about 48 µm by the same calculation as ours | Met in normal use, a crash in the last second is a firmware task (F459). Paste unchanged, X-ray (F498) |
| U8 BMP581 | BST-BMP5xy-HS000-00 p. 11 | The hole in the lid "shall not be exposed to direct light during operation" | The case needs a hood over U8 [before the first print](rev-2.0-case.md) (F512) |
| U5 SHT45 | SHT4x 7.3 p. 9, figure 17 | No copper under the sensor other than its pads. Supply slope at most 20 V/ms, else a reset | None there; `audit_pcb.py` fails on it. The slope at switch-on cannot be shown, a reset there does nothing (F449) |
| U4 ESP32-C6, USB pins | data sheet 1.6, pin notes; USB Battery Charging 1.2 as cited by [Microchip](https://developerhelp.microchip.com/xwiki/bin/view/applications/usb/power-delivery/battery-charging/) | With the USB function off, IO12 and IO13 are ordinary pins with pulls. A charging-only port joins D+ and D− with at most 200 Ω | Perhaps a way to recognise USB-A chargers without a new part. Not tested (F517) |

### Right-hand sensor island
""")
e("T48", "pages", "status", STATUS, "**25 December, last change - The test pad `USB` stands away from the USB socket.**", """**25 December, evening - Last corrections of the pre-order check.** Small changes on the board, the order without a PDF, and the pages for bring-up and cold checks brought in line.
Decisions: [layout](../decisions.md#rev-20-small-layout-corrections-on-25-december-2026) · [reset resistor](../decisions.md#rev-20-larger-reset-resistor-r53-on-25-december-2026) ·
[order remarks](../decisions.md#rev-20-order-remarks-without-a-pdf-on-25-december-2026) · [chargers](../decisions.md#rev-20-no-fixed-charger-on-25-december-2026) ·
[picture](../images/rev-2.0/preorder-2026-12-25b/last-corrections.png)

- **Do not order yet.** The full pre-order check goes on with this board. No verdict yet.
- **Changed on the board:** one resistor in the reset line (R53, 750 Ω instead of 330), the solder lands of one small capacitor (C50), four ground holes that now stand beside the two buttons, round
  corners in the milled slots. 58 part types, 117 parts, 271 vias. No part moved. The project's own checks pass, also for a board routed from scratch.
- **Changed for the order:** both remarks say everything in JLCPCB's own fields. No PDF.
- **Open:** the case program has not run with the changed outline; the case's fins keep clear of the round corners by calculation.

**25 December, before that - The test pad `USB` stands away from the USB socket.**""")
e("T48", "pages", "status", STATUS, "**25 December, before that - Shorter ground path for the USB input capacitors.**", "**25 December, earlier - Shorter ground path for the USB input capacitors.**")
e("T48", "pages", "status", STATUS, "  long for JLCPCB's form; they are short now, and a two-page PDF carries the instructions\n  ([decision](../decisions.md#rev-20-order-remarks-shortened-instructions-in-a-pdf-on-25-december-2026)).",
  "  long for JLCPCB's form; they are short now, and a two-page PDF carried the instructions\n  ([decision](../decisions.md#rev-20-order-remarks-shortened-instructions-in-a-pdf-on-25-december-2026), dropped the same evening).")
e("T48", "pages", "status", STATUS, "- **Before the boards arrive:** the [corrections to the instructions](rev-2.0-preorder-check-2026-12-24.md#corrections-to-the-instructions)\n  have to be put into the pages.",
  "- **Before the boards arrive:** the [corrections to the instructions](rev-2.0-preorder-check-2026-12-24.md#corrections-to-the-instructions)\n  are in the pages since the evening of 25 December.")
e("T49", "pages", "F417, F421, F482, F497, F498", NEXT, "- Still deferred from before: battery operation, 5 GHz Wi-Fi.",
  "- **From the pre-order check of 25 December 2026** ([findings](../../preorder/2026-12-25b/findings/FINDINGS.md)), none worth a change now: the two short ground tracks to the gas sensor's (U7) middle pad could go, they take some of the gap under it (F498); the microphone's clock and data could run further apart and over unbroken ground (F417, F482); the two USB data lines could run as a pair with ground vias beside them (F421, F497).\n- Still deferred from before: battery operation, 5 GHz Wi-Fi.")


def apply(root, groups):
    root, texts = Path(root), {}
    todo = [x for x in E if x[1] in groups]
    for no, group, finding, f, kind, old, new in todo:
        if f not in texts:
            b = (root / f).read_bytes().decode("utf-8")
            texts[f] = [b.replace("\r\n", "\n"), "\r\n" in b]
        t = texts[f][0]
        if kind == "text":
            n = t.count(old)
            if n == 1:
                t = t.replace(old, new)
        else:
            lines = t.split("\n")
            hits = [i for i, row in enumerate(lines) if row.startswith(old)]
            n = len(hits)
            if n == 1:
                lines[hits[0]] = new if kind == "line" else lines[hits[0]] + "\n" + new
                t = "\n".join(lines)
        if n != 1:
            sys.exit(f"{no} {finding} {f}: found {n} times: {old[:90]}")
        texts[f][0] = t
    for f, (t, crlf) in texts.items():
        (root / f).write_bytes((t.replace("\n", "\r\n") if crlf else t).encode("utf-8"))
    for group, what, f in OPS:
        if group in groups:
            if what == "delete":
                (root / f).unlink(missing_ok=True)
            else:
                shutil.copyfile(NEW / Path(f).name, root / f)
    print(len(todo), "corrections in", len(texts), "files")


def table(out):
    rows = ["# Text corrections of the last round", "",
            "Made by `evidence/scripts/text_corrections.py`, tried on a copy of the repository (`corrections.patch` shows the result). Old and new text are shortened here.", "",
            "| No. | Commit | Finding | Page | Was | Is |", "|---|---|---|---|---|---|"]
    short = lambda s, n: " ".join(s.replace("|", "\\|").split())[:n] + ("…" if len(" ".join(s.split())) > n else "")
    for no, group, finding, f, kind, old, new in E:
        rows.append(f"| {no} | {group} | {finding} | `{Path(f).name}` | {'(new below) ' if kind == 'after' else ''}{short(old, 150)} | {short(new, 420)} |")
    for group, what, f in OPS:
        rows.append(f"| T35 | {group} | PDF | `{Path(f).name}` | {'removed' if what == 'delete' else 'new'} | |")
    Path(out).write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    print(len(E) + len(OPS), "rows")


if __name__ == "__main__":
    if sys.argv[1] == "--table":
        table(sys.argv[2])
    else:
        unknown = set(sys.argv[2:]) - set(GROUPS)
        if unknown:
            sys.exit(f"unknown group: {unknown}")
        apply(sys.argv[1], sys.argv[2:] or GROUPS)
