# Ordering at JLCPCB

This page was written for revision 1.0 (ordered 2026-11-20) and describes that order. What differs for revision 2.0 is in [its own section](#revision-20) at the end; everything else carries over.

The three files JLCPCB asks for are written by one script:

```
python hardware/rev-1.0/tools/gen_fab.py
```

It runs the board check first and writes nothing if the board does not pass. Output, in `hardware/rev-1.0/fab/`:

| File | What it is | Where it goes on the order page |
| --- | --- | --- |
| `climasense-1.0-gerbers.zip` | The board itself: copper, solder mask, paste, silkscreen, outline, drill files | "Add gerber file", the first upload |
| `climasense-1.0-bom.csv` | Parts list: one line per part type with JLCPCB's part number | PCB Assembly → "Add BOM File" |
| `climasense-1.0-cpl.csv` | Placement: position and rotation of every part | PCB Assembly → "Add CPL File" |

`hardware/rev-1.0/fab/gerbers/` holds the same files as the zip, unpacked. They are kept in the repository as the record of what was ordered; KiCad writes them in a different order on every run, so a diff of them says little.

Stock changes daily. Check the parts list on the order page: every one of the 28 lines must be ticked and have a quantity. On 2026-11-20 the SHT45 line came up unticked with quantity 0; ticking it by hand was enough, and it was then priced like the others. If JLCPCB reports a part as short, do not let it pick a substitute for a sensor, a regulator or the module; ask first.

## Board options

Leave everything at its default except:

- **Layers 2, size 75 × 34 mm, thickness 1.6 mm** — read from the files; just confirm.
- **Surface finish: ENIG** rather than the default HASL. The BMP580 and SHT45 have pads a quarter of a millimetre wide with no leads; the flat gold finish solders them more reliably than the slightly domed tin of HASL. This costs extra; lead-free HASL usually works too, with a higher risk on those two parts.
- **Quantity 5** (the minimum for boards). Assembly is ordered for **2 of the 5** in the first run (decided 2026-11-20): a design fault would be on every board, so more assembled boards add cost at risk and no information. The other three stay bare.
- **PCB remark:** "USB-C connector J1 overhangs the bottom board edge by 0.45 mm. Please make sure the added edge rails do not interfere with it. The milled slots inside the board are intentional." JLCPCB adds edge rails for the assembly (see below), and the connector sticks out over the edge they attach to.

## Assembly options

- Assembly side: **top**. Everything is on the top.
- PCBA type: **Standard**. The page starts with Economic; the SCD41, SGP41 and BMP580 are marked "Standard Only" in the parts list, and the link there switches the order over. Standard costs a 25 USD setup fee, and JLCPCB adds edge rails that bring the panel to 75 × 70 mm.
- PCBA quantity: **2**.
- Tooling holes: added by JLCPCB.
- **Confirm parts placement: yes**, with **"Do not confirm automatically"** ticked in the dialog that follows. An engineer then checks the placement before production; without the tick the order goes into production by itself after 72 hours.
- Remark for the assembly: **"Do not wash or clean the boards after soldering: humidity and gas sensors on board."** Sensirion's handling instructions forbid cleaning agents on the SHT45, SGP41 and SCD41.
- **Board cleaning: no. Conformal coating: no.** Both are offered as extras on the order page; either would ruin the sensors.

The SCD41 can read slightly off after soldering; its datasheet says full accuracy is back after at most five days, whether it is powered or not. Do not judge the CO2 readings on the day the boards arrive.

### The SCD41 and the reflow temperature

After its review JLCPCB puts the assembly on hold and asks what to do with the SCD41 (C3659294): it calls the part "not fully resistant" to its standard reflow profile, which peaks at 240 ± 5 °C. It offers three ways out: medium-temperature solder paste (about 210 °C peak, 32.12 USD per order, mechanically weaker joints), another part, or leaving the part off. Loose parts are not shipped along.

Sensirion's SCD4x datasheet (version 1.7, April 2025, section 4.5) allows a peak of 245 °C for up to 30 seconds, so the standard profile is inside the limit, but at its edge, and the datasheet warns that the sensor's cap can get hotter than its pads. The limit was 235 °C in older datasheet versions.

**First order (decided 2026-11-22):** soldered with the standard paste and profile at our own risk, with no claim on the part. JLCPCB confirmed this. The reply also asked for the peak at the lower end of their range and repeated that the boards must not be washed.

What follows from it:

- **When the boards arrive,** wait the five days above, then compare the CO2 readings of the two boards with each other and with outdoor air (about 420 ppm). Two sensors that agree and read outdoor air correctly came through the oven unharmed.
- **Later orders:** expect the same hold. The paste fee is per order, not per board (about 6.40 USD a board at five), so the medium-temperature paste is the easy choice there unless the first two sensors show that the standard profile does no harm.
- Do not solder or rework the SCD41 by hand: the datasheet allows one reflow pass and no added flux.

## The placement preview: check this before paying

After the BOM and placement files are read, the page draws every part on the board. This is the one place where a mistake in rotation is visible before it is soldered. A part turned by 180° usually destroys it or the board.

The silkscreen marks pin 1 of every chip with a small triangle or a missing corner. In the preview, the pin-1 dot of each part must sit at that mark. Go through all of these:

| Part | What to look for |
| --- | --- |
| U4, ESP32 module | Antenna (the end without pads) at the **left** end of the board, pads on the footprint's pads on all three sides |
| J1, USB-C | Opening at the **bottom** edge, the row of small pads towards the inside of the board |
| J2, Qwiic | Opening at the **top** edge |
| U1, ESD protection (6 pins) | Pin-1 dot at the silkscreen mark |
| U2, buck converter (6 pins, tiny) | Pin-1 dot at the silkscreen mark |
| U3 and U9, regulators (5 pins) | The side with three pins on the three pads, pin-1 dot at the mark |
| U5 SHT45, U7 SGP41, U8 BMP580 | Pin-1 dot at the silkscreen mark. A wrong turn here swaps supply and bus pins |
| U6, SCD41 | Pin-1 corner at the silkscreen mark (the part is square, so it fits in four ways). **On revision 2.0 the mark is at the top right corner** (the sensor is turned a quarter turn clockwise against revision 1.0, where it is at the top left; the placement file has 270 instead of 0). Look at this one in both previews: a wrong turn here leaves all five boards without CO2 sensor |
| D1, LED | Pin-1 mark at the silkscreen mark |
| L1, F1, capacitors, resistors, buttons | Sitting on their pads; direction does not matter |
| J3, J4, TP1–TP4 | **Empty.** The two rows of holes (top left, bottom right) and the four round pads are not populated and must not appear in the parts list |

The rotation and centre of J1, J2, U1, U3, U4 and U9 are corrected in the placement file, because JLCPCB draws those parts differently from KiCad (table `CORRECTIONS` in `gen_fab.py`, measured against JLCPCB's own footprints). The preview is the confirmation that the corrections are right; if one of these six looks turned or shifted, fix the table rather than the order page, and tell JLCPCB's engineer in the remark what you saw.

If anything looks wrong and you cannot tell why, stop there. Nothing is charged until the order is placed.

## After the review: confirming the placement

After its review JLCPCB places the parts again itself and asks for the result to be confirmed: order history → "Confirm Parts Placement". The page shows the parts as the engineer placed them, with a magenta dot on pin 1 of each; "Show Revised Items" under the picture lists the parts whose rotation the engineer changed. Go through the table above once more there. On 2026-11-23 the order page showed a countdown ("please confirm parts placement within 2d19h, or your order will be produced directly"), so do not count on the order waiting.

**First order (checked 2026-11-23):** 49 parts placed, none left out; J3, J4 and the test pads are not in the list. The engineer changed two things, and both are right:

- **U3 and U9 (regulators): rotation 270° → 0°.** The parts are not turned on the board. JLCPCB has two drawings of this part (C404027): the EasyEDA data of the part number has pins 1-2-3 up the right side ("…-BR"), the data the part is placed by has them along the bottom ("…-BL"), a quarter turn apart. `CORRECTIONS` was measured against the first. In the second, 0° is exactly how U3 and U9 sit on the board, pin 1 at the bottom left.
- **J1 (USB-C): moved 0.064 mm** towards the board edge.

The other 46 parts were left exactly as in the placement file. This was checked in the picture and in the numbers: the page loads the engineer's position and rotation of every part, and JLCPCB's footprints laid over the board's pads at those values match pin for pin.

Another order of revision 1.0 from the same files will come back with the same two changes; that is expected. Revision 2.0's `gen_fab.py` has both values taken over (SOT-23-5: 270 instead of 180; USB-C centre −1.507 instead of −1.571 mm), so its placement should come back unchanged.

## Cost and import (Switzerland)

**Ordered on 2026-11-20** with the settings on this page: 187.64 USD paid, which is the quote below plus shipping, less a 30 USD coupon. The order then waits for JLCPCB's file review and for the placement drawing to be approved in the order history.

Quote of 2026-11-20 for 5 boards with ENIG, 2 of them assembled: boards 21.20 USD (17.20 of it the ENIG finish), assembly 173.04 USD (parts 86.42, feeder loading 43.40, setup 25.75, stencil 8.27, X-ray 6.60, the rest small), together 194.24 USD; DHL Express about 23.40 USD on top, before any coupon, Swiss VAT (8.1 %) and the carrier's clearance fee. JLCPCB may add a charge after its review for the assembly remark and for the four sensors, which it marks as difficult to process. The customs description chosen on the order page is "Temperature Sensor" (HS code 902590).

## Revision 2.0

Not ordered yet. Assembled by JLCPCB like revision 1.0 (decided 2026-11-25), **all five boards** (Norman, 2026-12-04; revision 1.0 had two of five). Everything above holds, with `rev-2.0` and `climasense-2.0-…` in the paths and names, except for what follows. What was checked before the order, and what only an assembled board can show: [`rev-2.0-preorder-check-2.md`](rev-2.0-preorder-check-2.md) (second check, 2026-12-07, for the board with microphone and light sensor; it supersedes the first, [`rev-2.0-preorder-check.md`](rev-2.0-preorder-check.md)).

```
python hardware/rev-2.0/tools/gen_fab.py
python hardware/rev-2.0/tools/check_fab.py --jlc=<folder with JLCPCB's footprints>
```

`check_fab.py` reads the files back and compares them with the board, pad by pad: paste, solder mask, copper, drill files, parts list, and the placement file against JLCPCB's own footprint of every part number (how to fetch those is in the script's head). Since 2026-12-07 it also reads KiCad's aperture macros (the SGP41's chamfered centre land, the microphone's ring and paste segments). Since 2026-12-08 (the review of the second pre-order check had made it pass six kinds of wrong files) it compares every aperture's outline with the pad's, not only its box (a chamfer on the wrong corner fails), takes a mask opening only at its designed size, no larger, and fails a part whose pads lie more than 0.05 mm off ours on average or one pad more than 0.2 mm off.

**The files in `hardware/rev-2.0/fab/` describe the board as it is** (the radar board, written in the overnight review of 2026-12-10, [`../../REVIEW-2026-12-10.md`](../../REVIEW-2026-12-10.md)): written by `gen_fab.py` from a full routing run (seed 12; `check_pcb.py --require-routed` and `audit_pcb.py` pass) and read back by `check_fab.py` with JLCPCB's footprints of all 42 part numbers: they agree with the board. If the board changes again, both have to run again before anything is uploaded. Before the radar (second pre-order check, 2026-12-08, morning): written by `gen_fab.py` from the closing board (a full routing run, seed 4; `check_pcb.py --require-routed` and `audit_pcb.py` pass) and read back by `check_fab.py` with JLCPCB's footprints of all 39 part numbers: they agree with the board. Written again the same day for the serial number's field on the back silkscreen (a full run, seed 4 again: the same 779 tracks and 217 vias, only the field added; the board check, the audit and `check_fab.py` pass; parts list and placement file unchanged). If the board changes again, both have to run again before anything is uploaded.

**On the day, check the stock** (2026-12-07, 21:40 UTC): SCD41 C3659294 251 (the lowest; 281 on 2026-12-04), display connector C3249999 971 (one maker), SGP41 2,007, light sensor C3678616 3,133, protection switch C128401, module and buck converter. The Schottky diode MBR0530T1G (C82046, D2 to D4) is marked "Last Shipments" by onsemi; JLCPCB holds 125,721.

**On 2026-12-10** (JLCPCB's parts API, the review's table in [`../../REVIEW-2026-12-10.md`](../../REVIEW-2026-12-10.md)): all 42 lines orderable except the SCD41 (C3659294: 236 in stock, none orderable, "Pre-order"); C3659362 269 in stock, 74 orderable. The lowest of the rest: J5 970, SGP41 1,206, SHT45 1,732, U1 3,272 (C2969755, since 2026-12-10: C7519 was offered only as a pre-order of 67), the module 3,127. Parts for five boards 253.23 USD at JLCPCB's prices for those quantities, before the assembly fees.

**The SCD41 on 2026-12-09.** All 43 lines were in stock at JLCPCB (the table is in [`../../REVIEW-2026-12-09.md`](../../REVIEW-2026-12-09.md)). The SCD41's page (C3659294) showed 257 in stock but a "Pre-order" button instead of an orderable quantity; every other part offered "Add to My Part Lib for Assembly".

- **If the order cannot take C3659294 from stock,** either pre-order five, or switch U6 to **C3659362** (SCD41-D-R1).
- **C3659362** is the same sensor on a 60-piece reel: 74 orderable on 2026-12-09, 21.21 USD instead of 19.45. Its JLCPCB footprint matches C3659294's (21 pads, the same numbers and rotations).
- **To switch:** put the number in U6's `LCSC` field in the schematic and in `gen_schematic.py`, then run `gen_fab.py` and `check_fab.py`. JLCPCB's footprint `C3659362.json` is in the folder with the others.

**What the files hold** (2026-12-09, the radar board after the minor points: C5 22 µF, R29 and R30): 127 × 34 mm; 261 plated holes of 0.3 mm (one per via; the count changes with every routing run; 259 before TP27 and TP28), 12 plated holes of 1.0 mm (J6, the radar module's, fitted by Norman), 4 plated slots (USB shell), 13 unplated holes (as below); 43 part types, 83 parts, all on the top (16 basic, 27 extended, 2 of them preferred: C36871, C25774). R29 and R30 are C25105 (33 Ω, 0402), a basic part new on 2026-12-09: tick its line and check its stock with the others on the day. On 2026-12-10, before them: 42 part types, 80 parts (15 basic). J6, the 28 test pads on the back, the mounting and frame holes and the panel are in neither the parts list nor the placement file. Before the radar: 103 × 34 mm; 225 plated holes of 0.3 mm, 4 plated slots (USB shell), 13 unplated holes (1 × 0.5 mm, the microphone's sound port; 2 × 0.65, 4 × 0.9, 2 × 2.2, 4 × 3.2 mm); 43 part types, 83 parts, all on the top (16 basic, 27 extended parts; since 2026-12-08 with C96446 for C3 and C15, a basic part, and C913904 for C24 and C98192 for C26, extended: 5,423,817, 362,346 and 298,421 in stock on JLCPCB's part pages that day; and C43534 for R23, 71.5 kΩ, extended, 110,500 in stock at LCSC that day; R26, R27 (C25741) and C32, C33 (C1525) are part numbers the board had already). The 24 test pads on the back, the mounting and frame holes and the panel are in neither the parts list nor the placement file.

### Board options

- 2 layers, 127 × 34 mm (103 × 34 before the radar), 1.6 mm, **ENIG**, quantity 5.
- **Solder mask green**, silkscreen white (the defaults; 2026-12-09, risk review): JLCPCB's least mask dam is 0.10 mm in green and 0.13 mm in black or white, and the narrowest dams on the board are 0.15 mm, at U7, U10 and U13 ([`rev-2.0-preorder-evidence.md`](rev-2.0-preorder-evidence.md), "Mask dam between pads").
- **Via covering: Tented**, not plugged. Most of the test pads on the back stand on a via that has to stay open inside the pad.
- **Confirm production file: yes.**
- **Mark on PCB: "2D barcode (serial number)", serial number only, position specified** (decided 2026-12-08, Norman): prefix `S/N ` (with the space), unique string removed, 4 digits starting at 0001. Each board gets its own number, `S/N 0001` and on. JLCPCB prints it into the white 2 × 10 mm field on the back, behind the module, beside the board's name (`SERIAL_FIELD` in `gen_pcb.py`), and then prints no order number. It is free. From JLCPCB's help page ("How to remove order number from your PCB", updated 2025-05-28):
  - "Specify position" must be selected. Without it the field is printed as a plain white bar and the number goes wherever JLCPCB finds room, or nowhere.
  - The page gives no font size: everything goes on one line in the field, and more characters print smaller. If the order page drops the trailing space or refuses the "/", take `S/N` or `SN`.
  - The numbers may have gaps: JLCPCB makes spare boards and does not ship them all.
  - **One sequence across all orders and revisions** (2026-12-09, Norman): no revision in the prefix. A reorder starts again at its original value (JLCPCB's help page "How to mark on PCB"): set the starting value of every later order, or of a reorder in "Edit Order" in the cart, above the highest number of the boards received before, with room for the gaps.
  - "Remove Mark" (no marking at all) would also be free on two layers; with neither option, the order number goes on the rails or anywhere on the board.
- **PCB remark** (replaces revision 1.0's):

  > Parts overhang both long edges: USB-C connector J1 over the bottom edge by 0.5 mm (28 to 38 mm from the end with the large module U4), push buttons SW1 and SW2 over the top edge by up to 0.7 mm (25 to 39 mm from that end). Please join the edge rails with routed slots and mouse-bite tabs, not with a V-cut, as your V-cut standard asks ("Board edges with arcs or protrusions should not be V-cut", and empty CNC slots on the process edge for components protruding from the board): the push buttons' pads are 0.33 mm from the top edge, and the sensors at the other end of the board must not be bent. The milled slots inside the board are intentional. Please place the mouse-bite holes so that they reach into the board edge, so that no stub stands past the board outline (the board sits in a case with 0.3 mm of room round it). No tab, measured from the module end, on the top edge between 0 and 7 mm, 24 and 40 mm, 48 and 69 mm, 103 and 112 mm, and 114 and 127 mm; none on the bottom edge between 0 and 18 mm, 28 and 38 mm, 45 and 57 mm, 68 and 72 mm, 74 and 85 mm, 92 and 99 mm, 109 and 117 mm, and 120 and 127 mm (mounting holes, the connector and the buttons, ceramic capacitors, the switch U13 and the microphone U11 near the edge). Do not modify the solder mask openings: they are drawn as they must be (most 1:1 with the pads; larger round U2, U6, U7, U10 and U13 on purpose, as their makers ask). U8 has one solder mask opening of 2.2 x 2.2 mm over all ten pads on purpose (its maker asks for no solder mask under the part): please keep it as it is. The 0.5 mm hole under U11 is unplated on purpose (a microphone's sound port): please do not plate it.

Why, from JLCPCB's pages as read on 2026-12-04 (sources in the pre-order check):

- **The remark's no-tab stretches since the risk review of 2026-12-09** ([`../../REVIEW-2026-12-09-risk.md`](../../REVIEW-2026-12-09-risk.md), mechanical pass). JLCPCB's mouse-bite guide (updated 2026-11-10) asks to keep the tabs away from "vias, traces, mounting holes, or protruding components along the board edge", and Murata's layout article on MLCC cracking names a capacitor across the break line, near a tab, as the one at risk. Measured from the module end; pad copper to the edge:
  - top 0–7 and 114–127, bottom 0–18 and 120–127: the mounting holes H1 to H4 (3.2 mm at x 3.5 and 123.5, 1.9 mm of board to the edge), FH1 (x 15.5, 1.6 mm to the bottom edge; with C5 to C7 at 7 to 13 as before), top 114–122 and 122–127 joined;
  - top 24–40: the buttons' stretch 1 mm wider on each side for the ground vias 0.45 mm from the edge at its ends;
  - top 48–69: the display's seven 0603 capacitors C17 to C19 and C21 to C24 (x 49.9 to 60.5, 5.37 mm from the edge, across it; C17 on +3V3) and FH2 (x 66.5, 2.9 mm);
  - bottom 45–57: C26 (0805, 5.55 mm, across) and C28 (0603, 4.72 mm);
  - bottom 74–85: C34 (0402 on +5V at U13) and U13, 76–82 before: a tab at 82 stood 2.3 mm from C34. C34 lay 1.32 mm from the edge with its axis across it; since the same review's board change (Norman, after a to-scale picture) it lies along the edge, 2.29 mm from it.
  - bottom 92–99: C35 (0805, 22 µF on the radar's 5 V, added in the same change; 4.77 mm from the edge, along it), as C28 at 4.72 mm.
  - Left open for tabs: top 7–24, 40–48, 69–103, 112–114; bottom 18–28, 38–45, 57–68, 72–74, 85–92, 99–109, 117–120. JLCPCB recommends a set every 50 to 60 mm, which fits. Along the open stretches the microphone's clock runs 0.7 mm inside the bottom edge (x 18 to 115) and the radar's RX 0.9 mm inside the top edge (x 41 to 87): cut the tabs as "The rails" says below.
- **The remark's distances since the radar (2026-12-10):** everything from the slot on lies 24 mm further right; the island's two top-edge stretches and the microphone's moved by 24 mm, the Qwiic connector's stretch went with it (the top edge's first stretch is the buttons' alone, 25 to 39 mm), and the bottom edge has a new one, 76 to 82 mm, for the radar's switch U13 and its 0402 capacitor C34, whose land ends 1.3 mm from the edge.
- Standard assembly needs a panel of at least 70 × 70 mm, so JLCPCB adds two rails of 18 mm to the long edges (127 × 70 mm since the radar, 103 × 70 mm before; revision 1.0's panel was 75 × 70 mm), the edges the connector and the buttons hang over.
- Rails are joined by V-cut by default, and revision 1.0's were: a scored line, snapped off by hand (Norman, 2026-12-05). A V-cut wants copper 0.4 mm from its line, "recommended 1.0 mm", and is placed to ±0.4 mm. For boards under 70 × 70 mm JLCPCB "will select a suitable production method for edge rail, for instance, mouse bite method": the remark asks for that, it cannot demand it.
- **The board is made to stand a V-cut all the same** (2026-12-05): the ground pours keep 1.0 mm from both long edges, and the ceramic capacitors that stood near the top edge are further in (C10 4.3 mm, the seven 1 µF capacitors of the display 5.4 mm). Nearer than 1.0 mm are still the buttons' holding pads (0.33 mm; a V-cut can nick them, they are ground), the Qwiic connector's holding pads (0.53 mm, gone with the port on 2026-12-09), the sensor bus along the bottom edge (0.7 mm), the radar's two serial lines along the top edge (RX on the top layer from x 41 to 87 since 2026-12-10, TX on the bottom from x 45 to 84; 0.9 mm, since 2026-12-09) and a few ground vias (0.5 mm). What a V-cut still does is bend the board when the rail is snapped: see "The rails" below.
- Where the tabs go is JLCPCB's choice. The remark keeps them away from the buttons and the Qwiic connector (top, 25 to 47 mm), from the CO2 sensor, whose lands start 2.4 mm from the top edge of the sensor island (79 to 88 mm; C10, which stood 1.1 mm from that edge, was moved on 2026-12-05), from the light sensor U12 and its capacitor C31, whose lands start 1.0 and 2.7 mm from the top edge, with C10 below them (90 to 98 mm, 114 to 122 since the radar: from 92 on 2026-12-06, from 90 since the second pre-order check, 2026-12-07, so that C31, which then stood across the edge, had 2.1 mm on its left; it lies along the edge since 2026-12-09), and from the USB connector. A ceramic capacitor next to a tab can crack when the rail is broken off.
- The buttons do not collide with a rail: their underside is 0.7 mm above the board. (This page said until 2026-12-04 that a rail would hold them pressed.)
- **In the production file, before releasing it:** the rails joined by tabs, none in the remark's no-tab stretches; no V-cut line along the board's long edges (if there is one, ask for tabs once more before releasing; if JLCPCB cannot, the board stands it, with the care below); the solder mask layer at U8 one square opening, at J5 a bridge between every two pads; the serial number in JLCPCB's own layer for it ("qrb", on the back) inside the 2 × 10 mm field, readable, with its prefix.
- **The rails** come attached; if the order page offers to remove them, leave that off (how JLCPCB removes them is not stated, and U11 forbids snapping, below). **With tabs:** cut them with flush cutters, the ones on the sensor island first and without bending the island: it hangs on three narrow bridges, and the BMP581 on it reacts to board stress. Cut each tab twice (2026-12-09, risk review): first through the middle of the tab or at the rail, so that the rail comes away without load on the board, then the stub at the board edge with the flat face of the cutter towards the board, square, without twisting. Do not cut into the board: the microphone's clock runs 0.7 mm inside the bottom edge and the radar's RX 0.9 mm inside the top edge, and a crushed edge can sever them. A tab leaves a stub of a few tenths of a millimetre; the case has 0.3 mm of room round the board, so file the stubs flat at the BOOT tab, the buttons and the USB opening, filing along the edge, not into it. **With a V-cut:** do not snap the rail by bending the board in the hand, as on revision 1.0. Clamp the board flat between two straight bars right along the scored line (a vice with smooth jaws, or two steel rulers and clamps), parts up, so that only the rail sticks out, score the line deeper from both sides with a sharp knife, and bend the rail down and away from the parts in several small steps along its length. The sensor island's end last, and held the same way. Revision 1.0's board 2, whose BMP581 never answered, had its rails snapped by hand; whether that played a part cannot be told any more.
- **The microphone U11 forbids snapping** (2026-12-06): TDK's handling guide AN-100 (page 4) says boards with mounted MEMS microphones "should not be separated by manually snapping apart" (shocks above 10,000 g). U11 sits on the sensor island 3.8 mm from the bottom edge. So at the island's end cut the tabs, do not break them; with a V-cut, cut through the rest of the web along the island with a knife from both sides instead of bending it off.

### Assembly options

- Standard, top side, **5 of 5**, "Confirm parts placement" with "do not confirm automatically".
- **Remark:**

  > Do not wash or clean the boards after soldering: humidity and gas sensors and a bottom-port microphone on board. Do not open the lid of FPC connector J5. U8 (BMP581, LGA-10, 0.5 mm pitch, pads 0.30 x 0.325 mm) had open joints on our last order: please cut the stencil apertures of U6, U7, U8, U10, U11 and U13 exactly as in our paste layer, without reduction or enlargement (U8: the full size of its pads; U11: the ring in four segments, nothing in the hole; U7, U10, U11 and U13 are already sized for a 0.10 mm stencil), use a stencil of 0.10 mm, and X-ray U6, U7 and U8 on every board. U11 (ICS-43434 microphone) has its sound port through the board: no paste or flux in the 0.5 mm hole, no ultrasonic cleaning, no vapour-phase soldering, no air blown into and no vacuum on the port, placement force under 1 kg; please X-ray U11 on every board as well. U6, U7 and U8 (CO2, gas and pressure sensors): one reflow pass, no added flux, no hot-air or hand rework; if X-ray shows a fault on one of them, tell us instead of reworking it. U7 (SGP41): nozzle opening over 2 mm, nothing touching the centre 1.5 mm of its top, at most 4 N; U8 (BMP581): low-stress nozzle with a rubber collet, at most 5 N. Pack the assembled boards in metallised shielding ESD bags, not in pink or blue polyethylene bags, with no bubble foil or foam against them. Leave the flip lock of J5 open as delivered. J6 (twelve plated holes and an outline for a radar module) stays empty: we fit the module ourselves.

- No board cleaning, no conformal coating. No substitutes for the sensors, the regulators, the module or J5.
- Expect the hold for the SCD41's reflow temperature again. Which of its three ways to take depends on revision 1.0's CO2 check five days after arrival ("When the boards arrive" above): fill that in before ordering.
- **Both remarks are long** (the PCB remark about 1,650 characters, this one about 1,480; JLCPCB publishes no limit): on the order page, and in the order's details once it is placed, check that each remark is there to its last sentence. Cut off, the J5 and J6 instructions at the end would be lost.

Why the rework, nozzle and packaging sentences (2026-12-09, risk review, BOM pass): the X-ray the remark asks for invites a rework when it finds a fault, and the makers of three sensors forbid or advise against it. Sensirion's SCD4x datasheet (1.7, section 4.5): no extra flux, no second reflow; Sensirion's SGPxx handling instructions (1.2, November 2020): no manual soldering, a nozzle opening over 2 mm that stays off the sensor's centre 1.5 mm, at most 4 N when placing; Bosch's BMP5xy handling instructions (BST-BMP5xy-HS000-00): "Re-work is generally not recommended", a low-stress nozzle, a rubber collet, at most 5 N. A report lets us decide per board. Packaging: Sensirion's SGPxx instructions say not to use antistatic polyethylene bags ("light blue, pink or rose color") and to be careful with bubble foil and foam, its SHTxx instructions (9, June 2025) name metal-in shielding bags, paper or cardboard instead; such plastics outgas and offset the humidity and gas sensors. The SHT45 is left out of the rework sentence: Sensirion allows a rework of up to five seconds at 350 °C.

Why the remark about U11: TDK's handling guide AN-100 (page 3) keeps water, flux, solvents, blowing and ultrasonic cleaning away from the port, and JLCPCB lists X-ray inspection as required for this part anyway; its ring land and five lands are all under the package. Its paste layer follows TDK's figure 14 (the ring in four segments, nothing in the hole), scaled for the stencil (next paragraph).

Why U2, U6, U7, U10 and U13 in it (2026-12-07 and 08; U13, the radar's 5 V switch, since 2026-12-09: the same TPS25200 with the same footprint as U10, named here since the review of 2026-12-09): U2's openings are 0.05 mm larger a side, TI's preferred land for the TPS62A01 (since the third independent review); the SCD41's lands, mask and paste follow Sensirion's figure since the second pre-order check, the SGP41's and the TPS25200's paste is their makers', scaled as below; a reduction by JLCPCB's own rules would undo that. X-ray: JLCPCB lists it as required for the SCD41, the BMP581 and the ICS-43434 anyway; the SGP41 is the fourth leadless sensor.

**The stencil (2026-12-08).** One stencil serves the whole board, and the makers do not agree on its thickness: Bosch asks at least 60 µm and warns of too much paste (BMP5xy handling HS000, 3.2), TDK prints the microphone with 3 mils, about 75 µm (AN-100), Sensirion names 125 to 150 µm for the SGP41 (datasheet 1.0, 5.3), TI's stencil example for the TPS25200 is "based on 0.125 mm thick stencil"; the others name none. JLCPCB publishes no thickness and offers 0.10 to 0.20 mm at no cost; its assembly capabilities say a step stencil is how "each component type receives the appropriate solder paste volume". The remark asks for 0.10 mm, because U8 is the part that failed and needs the thinner foil for its release (area ratio 0.78 at 0.10, 0.65 at 0.12). A joint gets the paste's volume, so where a maker names a thickness other than 0.10 mm, that part's apertures carry the maker's volume at 0.10 mm (`STENCIL` in `gen_footprints.py`): the SGP41's pins and centre land 125 % of Sensirion's apertures (its 125 µm), the TPS25200's pins 125 % of TI's (the centre land stays TI's two apertures: 80 % of TI's volume, a B finding of the second pre-order check), the microphone's lands and ring 75 % of TDK's (its 75 µm; the ring's four gaps widened from 0.10 to 0.34 mm, its edges TDK's). Area ratios at 0.12 / 0.10 mm: SGP41 pins 1.10 / 1.32, TPS25200 pins 0.89 / 1.07, microphone lands 0.82 / 0.98 and ring 0.77 / 0.92, all above 0.66. Should JLCPCB cut 0.12 mm anyway, the SGP41 gets 150 µm's volume (the top of Sensirion's range) and the microphone 90 µm's. Ask in the order's chat which thickness they used.

Why the remark about U8: JLCPCB makes the assembly stencil itself, not from the paste layer ("Stencil apertures are not identical to pad sizes"), publishes no thickness, and its standard for 0.5 mm pitch narrows an aperture to 0.24 mm. For U8's lands that gives a paste area ratio of 0.58 on a 0.12 mm stencil and 0.69 on 0.10 mm; with the aperture at the size of the land it is 0.65 and 0.78. Below about 0.66 paste tends to stay in the stencil. Revision 1.0's lands had 0.55 at 0.12 mm, and one of two boards came with open joints. Whether JLCPCB follows the remark is not known until they answer; ask in the order's chat which thickness and aperture they used.

**Vias beside lands (2026-12-08).** No via of the router stands nearer than 0.09 mm to a land's solder mask opening (JLCPCB's capabilities: "at least 0.09 mm clearance between soldermask openings and neighboring traces"); until the second pre-order check 14 stood 0.06 to 0.09 mm from a passive's opening. Only U4's twelve thermal vias stand inside its centre land's gaps, as Espressif draws them and as on revision 1.0.

**The microphone's lifecycle (2026-12-08).** The ICS-43434 is being discontinued: TDK lists it as obsolete, Mouser as scheduled for obsolescence, Octopart as not for new designs, with a last-time buy of 2026-06-15 and last shipments 2027-01-15 [R, secondary sources: TDK's own pages answered 403 and 503]. JLCPCB's parts library holds C5656610 as an extended part, 5118 in stock on 2026-12-08, minimum 1: five boards and their attrition are covered. Norman's decision (2026-12-08, [`../decisions.md`](../decisions.md)): keep it for this order; a successor is a question for a later revision. TDK's T5848 (MMICT5848-00-012, C20344623) is not a drop-in: it runs from 1.62 to 1.98 V (absolute maximum 1.98 V) and has eight pins, so on this board's 3.3 V it would be destroyed (DS-000479 1.0, 2.1 and table 10). Check the stock again on the day of the order. The paid option "User-specified stencil file" (about 24 USD) is the way to force the paste layer.

### Placement preview: what is new

In addition to the table above (J3 and J4 do not exist on 2.0):

| Part | What to look for |
| --- | --- |
| J5, display connector | Opening towards the sensors (right), pin 1 at the triangle at the lower end of its pad row |
| SW1, SW2 | Buttons over the top edge; the two drawn holes on the board's holes |
| Q1 (3 pins) | The single pin towards the inductor L2 on its left |
| D2, D3, D4 | Cathode at the bar on the silkscreen |
| D1, LED | Pin 1 at the top right of the part, the three colour pads towards the top edge (the part is turned by half a turn against revision 1.0) |
| U3, sensor regulator | Now at the lower right, turned by half a turn against revision 1.0: three pins towards the top edge, pin 1 at the top right |
| U11, microphone (3.5 × 2.65 mm, on the island near the bottom edge) | Its sound port (the round land) at the lower end, over the 0.5 mm hole; pin 1 at the upper left, at the square on the silkscreen. The placement file turns it by 270 against KiCad's angle (JLCPCB draws the part with its port to the right, "…-BL"): a microphone a quarter turn off in the preview has its port off the hole and no function; only the preview and the engineer's picture show which drawing JLCPCB places by |
| U12, light sensor (2.67 × 2.45 mm, on the island at the top edge) | Pin 1 at the lower middle, towards the SGP41; the two ground lands at the top and bottom middle, the four signal lands at the corners |
| C30, C31, R25 | Sitting on their pads; direction does not matter |
| U10, protection switch (2 × 2 mm, right of the USB connector) | Pin 1 at the top right, at the triangle on the silkscreen; three lands on the upper and three on the lower side, the large land in the middle. A part turned by half a turn leaves the board without supply |
| L2, C17–C29, R18–R24 | Sitting on their pads; direction does not matter |
| U13, the radar's 5 V switch (2 × 2 mm, near the bottom edge left of the radar's outline, since 2026-12-09) | As U10: pin 1 at the triangle on the silkscreen, three lands on each side and the large one in the middle |
| U1, USB protection (SOT-23-6, above the USB connector) | Since 2026-12-10 C2969755, the USBLC6-2SC6Y: JLCPCB's drawing of it lies as C7519's did, so the correction is the same |
| TP1–TP28, J6, H1–H4, FH1, FH2 | **Empty**, and not in the parts list; J6 is the radar module Norman fits |

The placement file corrects J1, U1, U3, U4 as before (J2 and U9 until they went, 2026-12-09) and Q1, J5, SW1, SW2 and, since 2026-12-07, U11 in addition (`CORRECTIONS` in `gen_fab.py`). On the radar board of 2026-12-10 (80 parts) `check_fab.py` lays JLCPCB's footprint of every part number at the file's position and rotation: every pad lands on ours (largest offset between pad centres 0.168 mm, L1; of a part's mean 0.033 mm, U3), U13 like U10. On the board of 2026-12-08 (83 parts, with R23 71.5 kΩ, the CC sensing and C33) `check_fab.py` lays JLCPCB's footprint of every part number at the file's position and rotation: every pad lands on ours (largest offset between pad centres 0.168 mm, L1; of a part's mean 0.033 mm, U9), U3 and U9 judged by JLCPCB's second drawing as explained here; U12 needs no correction. The second pre-order check also re-derived the file blind from JLCPCB's drawings and the board's pads, without the generator or its reasons: 78 of the then 80 parts agree, and U3 and U9 differ exactly as explained here. In the pre-order check JLCPCB's own footprint of every part number (EasyEDA data) was laid at the file's position and rotation, twice and independently: every pad of 74 of the then 76 parts lands on our pad of the same number. On the board of 2026-12-06 (75 parts) `check_fab.py` repeated that: all land, U3 and U9 judged by JLCPCB's second drawing as explained here. U10 needs no correction: JLCPCB draws it with pin 1 at the same corner and its origin in the middle.

**The two that do not are the regulators U3 and U9, and that is expected** (U9 is gone since 2026-12-09; what follows holds for U3). JLCPCB has two drawings of the TLV75533PDBVR (C404027), a quarter turn apart. The published one (EasyEDA, "…-BR") would need 90 for U3 and 270 for U9. The file has 180 and 0: the rule the engineer applied to revision 1.0's order (KiCad's rotation plus 270), which placed U3 and U9 correctly on both 1.0 boards. So:

- In the **first preview on the order page**, U3 and U9 may be drawn a quarter turn off their pads. Do not correct the file for it.
- In **"Confirm Parts Placement"** after the engineer's review, the three-pin side of each must lie on the three pads, pin 1 at the mark. That picture counts. If "Show Revised Items" lists U3 or U9 with a change of a quarter turn and the picture is right, it is the other drawing again; take the value over into `CORRECTIONS`.
- **Q1 may come back turned by a quarter turn in the numbers** for the same reason (its drawing is of the same "…-BR" kind). If the pin-1 dot is still on the triangle, it is right. Anything else is an error.

### In the Gerber viewer

- The outline with two closed slots and the cut round the SHT45 tongue.
- Exactly 24 round test pads open on the back, plus holes; no via open on the front; no paste on the test pads.
- On the back silkscreen, top right of the back view beside "Up" and the board's name: the solid 2 × 10 mm field for the serial number.
- The four USB shell slots plated; pegs, switch bosses, 2.2 mm and 3.2 mm holes not plated, and the microphone's 0.5 mm sound port under U11 not plated, with no paste in it.
- At U8 (BMP581, on the sensor island): one square solder mask opening of 2.2 mm with ten pads in it, each with one thin track leaving it, and ten paste apertures of 0.30 × 0.325 mm.
- At U6 (SCD41): openings 1.7 × 1.0 mm round the 20 small lands and 5.0 mm round the centre; at U7, U10 and U13 a thin rim of bare laminate round every land.
