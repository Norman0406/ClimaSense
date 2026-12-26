# Blind review c0a3a231: order texts for ClimaSense 2.0 (JLCPCB)

Reviewed on 2026-12-25 using only this folder and public maker or supplier documents. No supplied file was changed. Scratch scripts, renders and downloads are in `scratch/`.

## 0. Inherited hints, missing inputs, method

**Inherited hints.**
- `CLAUDE.md` and `AGENTS.md` loaded automatically. They contain only process rules (blind isolation, no uploads) and no engineering hints.
- The task message contained no engineering content. The project guide, the repository and earlier reports were not opened.
- The order texts and the owner page contain prior conclusions of their own: distances, MSL claims, "acceptance of 13 December", decisions by "Norman". They were treated as claims to check, not as evidence.

**Missing inputs.** These are referenced by the texts but were not supplied:
- `ordering.md`;
- `gen_case.py`;
- "the acceptance of 13 December";
- "the list under Board options";
- "the cap marking as described below";
- the owner page steps 1, 5–8 and the rest of the bring-up;
- Sensirion's SCD4x design-in guide (p. 4 is quoted; not obtained);
- the GDEY0213B74 specification p. 7 (the supplied PDF's text cannot be extracted on that page: CMap error);
- the J5 maker drawing;
- live JLCPCB order-form field limits;
- JLCPCB part pages (LCSC/JLCPCB data service refused scripts).

**Method.**
- **Board file.** `hardware/climasense.kicad_pcb` was read with KiCad 10 pcbnew (`scratch/scripts/dump.py`, `near.py`, `edgecu.py`).
- **Gerbers and drills.** These were parsed and rendered (`scratch/scripts/gerb.py`, images in `scratch/img/`).
- **Coordinates.**
  - Board x 100–227, y 60–94 (KiCad, y down).
  - "mm from notch end" = x − 100.
  - "top" = y 60 (SW1/SW2), "bottom" = y 94 (J1).
- **CPL mapping.** The CPL was mapped onto JLCPCB's own footprints in `supplier-footprints/`, through the CPL rotation (`scratch/scripts/orient.py`).

## 1. Result in short

| Priority | Count | Findings |
|---|---|---|
| A | 0 | – |
| B | 6 | B1 tab reference "notch end"; B2 SCD41 product number is never asked; B3 U5 missing from "no air"; B4 SGP41 stencil 0.10 mm vs 0.125–0.15 mm; B5 Alps 40 s above 230 °C treated as a wish; B6 no instruction for removing the rails at home next to 0.70 mm tracks |
| C | 8 | C1 serial "Unique Number" not removed; C2 parts < 2.5 mm from the long edges not named; C3 "Mask as drawn" unexplained; C4 "top edge" in the assembly remark; C5 U8 pick-up rules taken from the BMP580 table; C6 U11 "7.8 N" unsourced; C7 U15 land differs 0.2 mm from JLCPCB's footprint; C8 owner-page wording (attribution, stop rule, D6 mark) |

No sentence of the remarks or the message is wrong about the board. Every number measured on the board agrees within 0.05 mm (section 3).

The findings concern how a non-native reader may take two references, three maker items, one request that is never made, and the owner's own steps.

## 2. Findings

### B1 – "(mm from notch end)" can be read from the notch's inner end or from the other end

- **Anchor.** `order/ORDER.md:24`, PCB remark. Edge_Cuts notch x 100.0–106.3, y 67–87.
- **Source (calculation from the board file).**
  - If "notch end" is read as the inner end of the notch (+6.3 mm):
    - top 7–24 becomes 13.3–30.3 mm and overlaps SW2 (25.7–30.3 mm, overhanging the edge by 0.20 mm);
    - bottom 18–26 becomes 24.3–32.3 mm and overlaps J1 (28.5–37.6 mm, overhang 0.50 mm).
  - If it is counted from the right end:
    - top 78–97 lands at 30–49 mm, which is SW1 (33.7–38.3 mm);
    - top 7–24 lands at 103–120 mm, which is U12 (1.17 mm from the top edge).
  - The definition in message point 3 reaches the chat clerk only, not the board-house engineer who reads the PCB remark.
  - "(1 needed)" may be read as "one tab in total".
- **Priority B.** A tab on SW1, SW2 or J1 is an assembly risk. It is caught only by the owner's production-file check.
- **Before the order: yes.** The remark is entered in the order form.
- **Correction.** New PCB remark, 199 characters, ASCII:

  `Rails long edges only, NO V-cut. Mouse-bite tabs only (mm from notched end) top 7-24,40-48,78-97; bottom 18-26,57-68,85-92,103-109 (1 tab here). Holes max 0.4mm inside edge. Notch open. Mask as drawn`

  Changes:
  - "notch end" → "notched end" (+2);
  - "(1 needed)" → "(1 tab here)" (+2);
  - "Keep notch open." → "Notch open." (−5).

  The smallest check is still the owner's measurement on the production file, which step 4 already requires.

### B2 – The owner must establish Sensirion product number 3.000.960, but no text asks JLCPCB for it

- **Anchor.** `pages/OWNER-STEPS.md:8` (step 3: "Establish Sensirion product number 3.000.960 for C3659362 from the label or an unambiguous supplier answer", "Before payment"). `order/ORDER.md:38` (point 5 asks about baking, not about the label).
- **Source.**
  - SCD4x datasheet v1.7 (April 2025), Table 42: SCD41-D-R1 = 3.000.960. The earlier 3.000.497/498 products are obsolete.
  - MSL 1 in §4.4 applies to the current product.
- **Priority B.** The MSL 1, no-bake and 245 °C reasoning holds only for the current product. As written, the check has no channel.
  - In addition, the message goes "right after the order", so after payment. The step's "before payment" therefore cannot be met unless the question is asked in the chat before ordering.
- **Before the order: yes.** The owner's own step makes it a condition for payment.
- **Correction.** Two parts:
  - Add at the end of message point 5: "Please send a photo of the label of the U6 reel (C3659362) before placement: we need the Sensirion product number (we expect 3.000.960, SCD41-D-R1)."
  - Owner step 3: either ask this in the chat before paying, or change "Before payment" for this item to "before approving the placement", with a stop if the label shows another number.

### B3 – Humidity sensor U5 is missing from "no air"

- **Anchor.** `order/ORDER.md:28`, first sentence of the assembly remark: "no air on U6/U11". Also message point 7, pick-up and cleaning.
- **Source.** Sensirion Handling Instructions for humidity sensors SHTxx (revision ≥ 4, copy at Farnell 3815650), p. 1: sensors must not be exposed to "board wash after soldering) or strong air blasts from an air-pistol". The SCD4x and ICS-43434 rules are already covered.
- **Priority B.** It is a maker recommendation that is not passed on. U5 sits in the same sensor chamber, where an operator may blow off dust or flux.
- **Before the order: yes.** It is part of the remark.
- **Correction.** New assembly remark, 498 characters (old 499), ASCII:

  `Open sensors: no washing, cleaning or coating; no air on U5/U6/U11. Do not bake U6/U7. Stencil 0.10 mm, openings of all U parts, J1, J5, D1, D6 exactly as our paste layer. ONE reflow pass, U6/U7 max 245 C. X-ray U6-U8 U11 U15 each board; NO rework of these, ask us. Leave J5 lock as delivered. J1 flat, solder on all 4 shell legs; ask before hand soldering. U1: single pin points to J1. U3: side with 3 pins faces SW1/SW2 edge. Parts near edges/slots intended. Metallised ESD bags, no foam or tape.`

  Changes:
  - "no air on U6/U11" → "no air on U5/U6/U11" (+3);
  - "on every board" → "each board" (−4);
  - "points to top edge" → "faces SW1/SW2 edge" (±0, see C4).

  If the owner page quotes "on every board" (line 45), that is unaffected.

### B4 – The SGP41 (U7) maker recommends a 125–150 µm stencil; the order uses 0.10 mm everywhere

- **Anchor.** `order/ORDER.md:16` and `:28` ("Stencil 0.10 mm"); `OWNER-STEPS.md:7` ("a uniform 0.10 mm stencil").
- **Source.**
  - SGP41 datasheet v1.0 (December 2021), p. 19: "Recommended solder paste stencil thickness is 125-150 µm".
  - For comparison:
    - BMP5xy HSMI v1.0 (BST-BMP5xy-HS000-00), stencil section: ≥ 60 µm, so 0.10 mm is fine;
    - SCD4x v1.7 §4.5: thickness "must be adapted to the customer soldering processes";
    - ICS-43434: pattern only.
  - The order is about 20–33 % thinner than the SGP41 recommendation. The finer parts (U15, U2, U11, J5) argue for 0.10 mm.
- **Priority B.** This is a maker recommendation that is not followed. The risk is yield: thin joints or open pads on the 6-pad DFN.
- **Before the order: no.** It is a deliberate trade-off. The X-ray of U7 on each board is already requested and checks the result.
- **Smallest correction.** Note in the owner page that 0.10 mm is below Sensirion's SGP41 recommendation and was chosen for the fine-pitch parts. In point 8, "joints of U7 complete on X-ray" becomes a pass criterion. No change to the remark.

### B5 – Alps' "40 s above 230 °C" for SW1/SW2 is a maker maximum, but the texts treat it as a wish

- **Anchor.** `order/ORDER.md:43` ("at most 40 s above 230 C (SW1, SW2). If not everything fits, the fixed limits come first"). `OWNER-STEPS.md:14` ("The times for U4 and the buttons are wishes").
- **Source.** Alps Alpine SKRTLBE010 product page, "Condition for Reflow" (https://tech.alpsalpine.com/e/products/detail/SKRTLBE010/, profile figure, measured at the switch top):
  - peak 260 °C max for 3 s;
  - above 230 °C for 40 s max;
  - preheat 150–180 °C for 120 s max;
  - soldering 2 times max; no washing; no flux on the terminals before soldering.
- **Comparison.**
  - The text is weaker than the source. A profile that passes 40 s would be accepted.
  - The ESP32-C6-WROOM-1 v1.4 §12 "60–90 s above 217 °C" is a recommended profile, so it is rightly a wish.
  - A JLCPCB profile with 240 ± 5 °C peak can meet all three time limits together. Above 220 °C must stay < 60 s while above 217 °C stays ≈ 60 s; at 1–2 °C/s around 217–220 °C that adds only about 2–4 s on each side.
- **Priority B.** The texts would accept a breach of a maker limit. Damage would be to switch lifetime, not a hazard.
- **Before the order: yes.** The message is sent right after the order and must be final.
- **Correction.** Two changes:
  - Message point 7, third paragraph, new wording: "Fixed limits: at U6 and U7 at most 245 C everywhere, also on the cap of U6; less than 30 s at the peak, less than 60 s above 220 C, heating below 3 C/s, cooling below 4 C/s. At SW1 and SW2 at most 40 s above 230 C. Please aim for a peak of 235 to 245 C and about 60 s above 217 C (U4). If not everything fits, the fixed limits come first. Which peak, which times and which preheat (Alps: 150 to 180 C, at most 120 s) will you set, and where on the board do you measure them?"
  - Owner page line 14: "The time for U4 is a wish; the 40 s above 230 °C at the buttons is an Alps limit."

### B6 – Removing the rails at home: no method given, and tracks run 0.70 mm from the edge at the tabs

- **Anchor.**
  - `OWNER-STEPS.md:7` ("the rails are cut at home"); `CONTEXT.md` ("The owner removes the edge rails").
  - B.Cu MIC_SCK runs at 0.70 mm from the bottom edge from 24 to 115 mm, so it lies in or next to the tab stretches 18–26, 57–68, 85–92 and 103–109.
  - The top GND track is 0.70 mm from the edge at 119–121 mm. Vias 0.70–0.74 mm from the edge at 116–117 mm are outside the top tab stretches.
  - R29 is 2.38 mm from the bottom edge inside stretch 18–26.
- **Source (calculation).** A 0.8 mm hole centred on the outline leaves 0.30 mm to MIC_SCK, as message point 3 intends. Snapping a tab by bending puts the break line wherever the web is weakest, which can be inside the outline. Filing flush also works within 0.3 mm of the track.
- **Priority B.** A cut MIC_SCK disables the sound level. A cracked R29 is a yield issue. Neither is a hazard.
- **Before the order: no.** It is needed before the boards arrive.
- **Correction.** Owner page, "When the boards arrive", new step:
  - "Cut each tab with a fine saw or flush cutter on the rail side; do not bend the rails off. File only to the outline, never past it: the bottom edge has a track 0.7 mm inside. Afterwards check continuity of MIC_SCK from U11 to U4 with the meter."
  - The full pages may already contain this; the extract does not.

### C1 – Serial number: "Unique Number" is not removed

- **Anchor.** `order/ORDER.md:14`. B.Silkscreen has a solid box at x 108.2–118.2, y 63–65 (10 × 2 mm).
- **Source.** JLCPCB, "How to mark on PCB" (https://jlcpcb.com/help/article/how-to-mark-on-pcb):
  - "Unique Number: a randomly generated string ... Please select the 'Remove' option if you do not need it."
  - For Number-only with Specify Position, a 2 × 10 mm solid square is needed. "The more characters you fill in, the smaller the font".
  - The box size matches; "Number only" and "4 digits" are valid options.
- **Priority C.** Readability only. "S/N ABCDE0001" in one 10 mm row is small.
- **Before the order: yes.** It is a form field.
- **Correction.** Add to the settings row: "Unique Number: Remove". Check the "qrb" layer in the production file.

### C2 – Parts closer than 2.5 mm to the long edges are not named

- **Anchor.** Distances from F.Fab to the long edges:
  - U12 1.17 mm (top, 118 mm);
  - C45, C47 and R46 1.83 mm (bottom);
  - R29 2.38 mm (bottom, in stretch 18–26);
  - U6 2.40 mm (top).
  - Message point 4 names only distances to slots, the notch and short edges, plus the overhangs of J1, SW1 and SW2.
- **Source.** JLCPCB, "How to Add Edge Rails and Fiducials" (https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order): rails "are added to increase the distance between components and the board edge", minimum 5 mm. With rails on both long edges the rule is met. The remark's "Parts near edges/slots intended" covers the rest in general terms.
- **Priority C.** Completeness. An engineer may still query them.
- **Before the order: no.**
- **Correction (optional).** Add to point 4: "Near the long edges, also on purpose: U12 1.2 mm, C45, C47 and R46 1.8 mm, R29 and U6 2.4 mm."

### C3 – "Mask as drawn" does not say what it protects

- **Anchor.** PCB remark, last sentence.
  - 16 vias lie inside back-side round test pads with mask openings (for example TP36 at 128.0/64.2); `CONTEXT.md` says voltages are read at the round pads on the back.
  - No front via is exposed.
  - "Via covering: tented" in the settings could lead the engineer to cover these via holes, or to query them.
- **Source.** Gerbers B_Mask/F_Mask compared with PTH.drl (`scratch/img/back.png`).
- **Priority C.** Clarity. The test pads stay usable either way, because a tented hole still leaves the pad ring.
- **Before the order: no.** It can be explained in the message.
- **Correction.** Message point 7, "Board", add: "The vias inside the round test pads on the back stay open, as in our mask layer; all other vias tented." The remark itself stays unchanged.

### C4 – "points to top edge" in the assembly remark relies on a definition the assembler may not see

- **Anchor.** Assembly remark: "U3: side with 3 pins points to top edge".
  - On the board, U3 pins 1–3 face y 60 (SW1/SW2 side), with a pin-1 triangle in the silkscreen. This is right.
  - The CPL rotation differs from JLCPCB's library by +270°.
- **Source.** `scratch/scripts/orient.py` (all U3 pads within 0.10 mm after rotation); render `scratch/img/u3.png`. "Top" is defined only in message point 3.
- **Priority C.** The CPL is correct. The remark is only a cross-check, but a reader viewing the panel rotated could "correct" it.
- **Before the order: yes, only because the remark is entered at the order.** The change costs no characters.
- **Correction.** "points to top edge" → "faces SW1/SW2 edge" (18 → 18 characters, included in the B3 text).

### C5 – U8 pick-up rules are taken from the BMP580 table of the family document

- **Anchor.** `order/ORDER.md:44`: "U8: rubber collet on the closed middle of the lid, not on its two small holes, at most 5 N, low acceleration".
- **Source.**
  - BMP5xy HSMI v1.0 (July 2021), p. 18 §7.2: "recommended settings ... when handling BMP580":
    - rubber collet;
    - vacuum "to the shoulders of the package and not on the gel";
    - minimise z-axis acceleration;
    - "Do not apply more than 5N".
  - The BMP581 datasheet (BST-BMP581-DS004-13) has no pick-up force and no hole count.
  - "Two small holes" could not be verified from the documents.
  - The rules are stricter than needed (BMP580 table, not BMP581) and therefore safe. However, "rubber collet" may be refused, and the owner's rule then stops the order ("If JLCPCB cannot do one of the lines of point 7, do not approve").
- **Priority C.** Consistency of sources.
- **Before the order: no.**
- **Correction.** "U8: low-stress nozzle on the lid, away from its vent hole, at most 5 N, low z-acceleration (Bosch BMP5xy handling instructions)." Also tell the owner that a refusal of the collet material alone is not a stop.

### C6 – U11 "at most 7.8 N" has no source

- **Anchor.** `order/ORDER.md:44`.
- **Source.** TDK/InvenSense ICS-43434 datasheet DS-000069 rev 1.2, handling section:
  - standard pick-up tools on the lid; no vacuum on the bottom side; do not blow air into or pull a vacuum on the port;
  - "do not use excessive force", with no number;
  - no ultrasonic cleaning;
  - PCB sound hole larger than the port.
  - The rest of the point is right.
- **Priority C.**
- **Before the order: no.**
- **Correction.** Delete ", at most 7.8 N", or give its source.

### C7 – U15 land differs from JLCPCB's footprint by 0.2 mm at the corner pads

- **Anchor.** U15 pads 1, 4, 7 and 10 are 0.20 mm from the corresponding pads of the supplier-footprints record after CPL rotation. The other pads match within 0.10 mm.
- **Source.** `scratch/scripts/orient.py`, `supplier-footprints/`.
- **Priority C.** JLCPCB places by centroid, and the stencil follows our paste layer, so there is no effect on the joints. The engineer's placement preview may, however, show the pads offset and lead to a query or a "correction".
- **Before the order: no.**
- **Correction (optional).** Add to point 4: "U15: our land differs from your library drawing at the corner pads by 0.2 mm; please place by our pads, do not shift."

### C8 – Owner-page wording

All of these are "Before the order: no" (they are owner-side and read later):
- **Line 43.** It says pink polyethylene bags, bubble foil and foam "outgas and offset the SHT45 and the SGP41 (Sensirion's handling instructions for both)". The SHTxx handling instructions (p. 1) and SGPxx v1.2 (p. 2) only say "be very careful with bubble foils and foams". The prohibition is in the SCD4x handling instructions v2.0. New: "(forbidden by Sensirion's SCD4x handling instructions 2.0; the SHTxx and SGPxx instructions warn against them)".
- **Line 10 vs line 14.** "Stop if a point is refused" conflicts with the later exceptions (point 8 refused in part: decide; U4 time: a wish). New for line 10: "Stop if one of points 1 to 7 is refused (for point 8 see below) ...".
- **D6 silkscreen.** The polarity mark next to pad 1 is only two 0.6 mm dashes (`scratch/img/d6.png`). The board and CPL are right (cathode toward the bottom edge), and message point 7 states it. Improve the mark in the next revision; for this order there is no change.

## 3. Sentence by sentence

Verdict "right" means it was measured or checked against the source given.

### Order settings (ORDER.md:5–20)

| Text | Verdict, evidence |
|---|---|
| 2 layers, 127 × 34 × 1.6 mm | Right. Edge_Cuts x 100–227, y 60–94. Two copper layers in the Gerbers. |
| 5 boards, 2 assembled; FR-4 1 oz; ENIG; green/white | Consistent with the files. Not checkable against the form. |
| Via covering tented | Right in general, but see C3 (back test-pad vias). |
| Confirm production file: yes | Right. JLCPCB recommends it for marking (mark page). |
| Mark on PCB … | Options exist as named (mark page), and the 10 × 2 mm box is present. See C1. |
| Standard PCBA, top only | Right. No B.Paste content. All CPL parts are top. |
| Stencil 0.10 mm | Feasible. See B4. |
| Edge rails/fiducials by the assembler | Right. JLCPCB rails guide: rails and fiducials are required; minimum 5 mm. |
| Confirm placement, no substitutions, J6 not assembled | Right. J6 is marked DNP in the board file and is absent from the CPL/BOM assembly list. |

### PCB remark (200/200 characters)

| Sentence | Verdict, evidence |
|---|---|
| "Rails long edges only, NO V-cut." | Right and feasible. The notch and the right-end slots need the short edges free. JLCPCB offers mouse-bite delivery (capabilities page). |
| "Mouse-bite tabs only (mm from notch end) top 7-24,40-48,78-97; bottom 18-26,57-68,85-92,103-109 (1 needed)." | Positions are right for the intended reading. See the parts in each stretch below. Wording: see B1. |
| "Holes max 0.4mm inside edge." | Right. A 0.8 mm hole centred on the outline reaches 0.40 mm inside. Copper is ≥ 0.70 mm from the edge in every stretch, so ≥ 0.30 mm remains. |
| "Keep notch open." | Right. The notch is 6.3 × 20.0 mm at x 100–106.3, y 67–87 (7–27 mm from top), with R1 inner corners. No outline segment is inside it. |
| "Mask as drawn" | Right, but unexplained. See C3. |

**Each stretch: what stands in it and how close** (F.Fab and pads to the edge; copper to the edge from `edgecu.txt`):

- **Top 7–24.** GND zone 1.00 mm from the edge. D1 and its resistors about 4.8 mm. No pad within 3 mm.
- **Top 40–48.** F.Cu RADAR_RX 0.90 mm; B.Cu RADAR_TX 1.30 mm. No part within 3 mm. SW1 ends at 38.3 mm, 1.7 mm away.
- **Top 78–97.** RADAR_RX 0.90 mm (to 86 mm); nothing within 3 mm from 92 to 97 mm. J6 is 2.95 mm from the edge (empty).
- **Bottom 18–26.** F zone 1.00 mm; B.Cu MIC_SCK 0.70 mm from 24 mm. R29 2.38 mm from the edge. J1 starts at 28.5 mm.
- **Bottom 57–68.** Zone 1.00 mm, MIC_SCK 0.70 mm. D3 2.67 mm.
- **Bottom 85–92.** Zone 1.00 mm (to 91 mm), MIC_SCK 0.70 mm. J6 2.95 mm.
- **Bottom 103–109.** This is the only bottom tab on the sensor island (x > 201.5, joined by 3/5/3 mm bridges). MIC_SCK 0.70 mm. No part within 2.5 mm.

**Gaps between stretches.** Top 16 and 30 mm; bottom 31, 17 and 11 mm. All are ≤ 60 mm, so point 3 can be met. No MLCC is within about 5 mm of any stretch.

### Assembly remark (499/500 characters)

| Sentence | Verdict, evidence |
|---|---|
| "Open sensors: no washing, cleaning or coating; no air on U6/U11." | Right for U6 (SCD4x handling v2.0: no board wash, no strong air blasts) and U11 (ICS-43434: no air into the port). U5 is missing: B3. |
| "Do not bake U6/U7." | Right. SCD4x v1.7 §4.4 MSL 1; SGP41 v1.0 §2.6 MSL 1. |
| "Stencil 0.10 mm, openings of all U parts, J1, J5, D1, D6 exactly as our paste layer." | Feasible. J1 has paste-only pads over the shell legs (pin-in-paste). D1 uses a custom SOD-128 land. B4 for U7. |
| "ONE reflow pass, U6/U7 max 245 C." | Right. SCD4x v1.7 §4.5: 245 °C max, "not more than once"; SGP41 245 °C recommended peak. JLCPCB standard 240 ± 5 °C is compatible. |
| "X-ray U6-U8 U11 U15 on every board; NO rework of these, ask us." | Right. JLCPCB applies X-ray automatically to BGA/QFN/LGA (capabilities page). BMP5xy: rework not recommended. "U6-U8" is explained by point 8. |
| "Leave J5 lock as delivered." | Right. The flip lock is per the JLCPCB/LCSC listing. The maker drawing was not obtained. |
| "J1 flat, solder on all 4 shell legs; ask before hand soldering." | Right. 4 plated slots 0.6 × 1.4 / 0.6 × 1.7 in 1.0 × 1.8 / 1.0 × 2.1 pads. Pegs 0.6 mm NPTH at 130.16/135.94, 88.2. |
| "U1: single pin points to J1." | Right. U1 pin 3 (GND per the supplier record) faces y 94, the J1 side (`scratch/img/d6u1.png`). |
| "U3: side with 3 pins points to top edge." | Right on the board. See C4. |
| "Parts near edges/slots intended." | Right. See section 3 point 4 and C2. |
| "Metallised ESD bags, no foam or tape." | Right. SCD4x handling v2.0: no PE bags, bubble foil or foam, no adhesive tape. |

### Message (ORDER.md:32–50)

| Point | Verdict, evidence |
|---|---|
| 1 | Right and useful. It is the channel through which B1 misreadings are caught. |
| 2 | Right. 6.3 × 20.0 mm, 7–27 mm from the top edge, U4's antenna overhangs it. |
| 3 | Right. The definitions match the Gerber view (notch left, SW1/SW2 top, J1 bottom). Gaps ≤ 60 mm are possible. 103–109 is the only island tab. Hole 0.5–0.8 mm centred ⇒ ≤ 0.40 mm inside ⇒ ≥ 0.30 mm to copper (0.70 mm). The 70 mm minimum is JLCPCB's Standard PCBA minimum; 34 mm + 2 rails ⇒ about 18 mm each. |
| 4 | Right. Measured to the edge feature (F.Fab): U4 0.30, C8 0.75, R13 1.58, D1 1.72, C9 2.01, C6 2.34, U5 2.45, U6 2.45 mm. No other assembled part is < 2.5 mm from a slot, the notch or a short edge (next: R14 2.58, C12 2.6, C5 2.88 mm). Overhangs: J1 0.50 mm (courtyard 0.94 mm), SW1/SW2 0.20 mm. J1 pegs NPTH 0.6 mm. J1's shell legs match JLCPCB's footprint exactly while its signal pads differ by 0.198 mm, so "do not shift" is right. U5 has no centre pad (SHT4x v7.3 §5.3: soldering the die pad is not recommended). J6 is DNP. |
| 5 | Right. MSL 1 for U6/U7. Short-term storage −40…70 °C (SCD4x v1.7 Table 5; SGP41 v1.0). MSL 3→1: v1.5 (July 2023) still MSL 3, v1.6 (September 2024) MSL 1, so "in 2024" is right. U12 VEML6031X00 rev 1.4: MSL 2a; drying on reel 192 h at 40 °C (+5 °C), RH < 5 %, so "at most 45 C" is right. See B2. |
| 6 | Right. SCD4x handling v2.0: bags not evacuated, no PE bags, no bubble foil, no foam, no tape. SGPxx v1.2 prefers bags "under vacuum"; the message follows the stricter SCD4x rule. |
| 7, board | Right. The 0.5 mm hole at 212.8/89.25 under U11 is in NPTH.drl. J1 ring (1.0 − 0.6)/2 = 0.20 mm. Fiducials on rails: JLCPCB guide, ≥ 3.35 mm from the edge. |
| 7, stencil | Right, consistent with the remark. |
| 7, reflow | The fixed limits match the SCD4x v1.7 §4.5 / Table 41 values. "Less than 30 s at peak" is slightly stricter than "up to 30 s"; the others are equal. No extra flux and convection are right (no vapour phase). "235–245" lies inside ESP32-C6 v1.4 §12 (235–250 °C). "About 60 s above 217" is the low end of 60–90 s. See B5. |
| 7, pick-up | U6 right: SCD4x handling v2.0, membrane centre, plastic-faced nozzle OD < 4.4 mm, typically < 5 N. U7 right: SGPxx v1.2, inner diameter > 2 mm, avoid the central 1.5 mm, ≤ 4 N. U8: C5. U11: C6. |
| 7, polarity | Right on board pads and silkscreen. D5/D6 cathode toward the bottom; D2 toward the top; D3/D4 to the right. Pad 1 = cathode per the supplier records (C82046 pad 1 = C; C513108 pad 1 = K). |
| 8 | Feasible to ask. The parts list matches the owner's cold-inspection list. U13/U14 are WSON-6 with a thermal pad (TPS25200DRV); U2 is SOT-583-8 (TPS62932DRL); L2 is SWPA4030S. All have terminations underneath or flush, so X-ray is a sensible request. Costs: asked first, which is right. |

## 4. Owner's steps

| Line | Verdict |
|---|---|
| 7 | Right (rails delivered attached by default, per the rails guide). "Bubble wrap by default (its guide)" not verified (gap). "Stop if a field cuts one off" is right and important: the PCB remark is 200/200 today, 199 with B1. |
| 8 | B2. "Cap marking as described below" is not in the extract (gap). |
| 9 | Right. X-ray is automatic for LGA/QFN. Point 1 and the remark ask for it. |
| 10 | Right: JLCPCB assembly terms §5 item 8 take packing wishes after the order. "List under Board options" missing (gap). Stop rule: C8. |
| 11 | Right. Vishay 192 h at 40 °C on reel; Tstg 110 °C; MSL 2a, 4 weeks < 30 °C / 60 %RH. "Off the tape 110 °C" is the owner's conservative inference: Vishay refers to J-STD-020 or the label, and 110 °C is the storage maximum. Stricter than the source, so fine. |
| 12, 14 | Right in substance. "Measure all tabs from the notch end (U4)" is consistent with point 3. See B5 and C8. |
| 18–38 | Consistent with point 8. U2 pin 8 = BUCK_FB (net check). J5 has 24 signal tails + 2 MP pads. U15 pads 5/6 = VBUS/+5V. L2 has 2 underside terminations. |
| 43 | ESD mandatory and "in most cases, irreversibly" are right (SCD4x handling v2.0, p. 3). Attribution: C8. |
| 44 | Right. SHTxx reconditioning 100–105 °C / 10 h exceeds SCD4x 70 °C (Table 5). |
| 45 | Right. U11 has five pads outside the ring. The sound level is on by default (`firmware/components/sensors/include/sensors/settings.h:71`). |
| 46 | Right. SCD4x v1.7: accuracy restored after up to 5 days. |
| 50 | Right. C24 = EPD_VCOM, 1 µF in the BOM. CL10A225KB8NNNC is 0603, the same land. Q1 drain on EPD_SW and source on EPD_RESE, so unplugging J5 cannot isolate a shorted Q1. "Contacts on both sides" matches the supplier listing. The 2.1 mm insertion mark is not verified (no maker drawing). |
| 54 | Right. SCD4x handling v2.0 §2.2: not above 200 °C, no extra flux, no board wash. |
| 58 | Right: the Bosch quote "shall not be exposed to direct light during operation" (BMP581 DS-13) and ≥ 0.1 mm above the lid. `VISIBLE` = [14.35, 3.85, 63.7, 28.35] in `mechanical/DIMENSIONS.md` matches the "current" values quoted. Not verified: the corrected 14.80–64.15 / 4.35–28.85 (spec p. 7 unreadable), the SCD4x design-in guide p. 4, the RESET 0.73 mm figure and the button gap. |

## 5. Contradictions found

- **Packing.** SGPxx v1.2 ("preferably under vacuum") against SCD4x handling v2.0 ("not evacuated"). The texts follow SCD4x, which is right because the stricter rule wins. No change.
- **Payment timing.** Owner step 3 ("before payment") against the message being sent "right after the order" (B2).
- **Stop rule.** "Stop if a point is refused" (line 10) against the exceptions on line 14 (C8).
- **Alps limit.** "Fixed limits first" (point 7) against the Alps 40 s maximum (B5).
- **Button gap.** 0.15 mm against 0.08 mm, as the owner page itself states. Not checkable here.

No contradiction exists between the remarks and the message on any number.

## 6. Checked and found right (summary)

- Outline, notch, slots, bridges; all drill files.
  - NPTH: 0.5 mm under U11; 0.6 mm J1 pegs; 2.2 mm at 115.5/91.3 and 166.5/64; 3.2 mm corners.
  - PTH: vias 0.3 mm; J1 slots.
- Copper-to-edge along both long edges (1 mm bins).
- All named distances, overhangs and the tab-stretch contents.
- CPL against board: positions and rotations of all parts. Mapped onto JLCPCB footprints, all pins match within 0.10–0.24 mm except the U15 corners (C7) and the J1 signal pads (intended).
- Polarity of D2–D6, U1 and U3 on pads and silkscreen.
- Net checks for U1, U2, U3, U15, Q1 and C24.
- The serial-number box.
- The firmware default for the sound level.
- All maker limits quoted in the message, against: SCD4x DS v1.7 and v1.5; SCD4x handling v2.0; SGP41 DS v1.0; SGPxx handling v1.2; SHTxx handling; SHT4x DS v7.3; VEML6031X00 rev 1.4; ESP32-C6-WROOM-1 v1.4; Alps SKRTLBE010; BMP5xy HSMI v1.0; BMP581 DS-13; ICS-43434 DS-000069 rev 1.2.
- JLCPCB pages: capabilities, rails, marking, assembly terms.

## 7. Could not be checked

- Live JLCPCB form: remark field limits (200/500), whether tab positions are accepted from a remark, packing options, default bubble wrap.
- JLCPCB minimum annular ring and mouse-bite hole sizes (the pages render by script).
- JLCPCB/LCSC part pages: the MSL shown for C3659362; stock and the actual reel product number.
- J5 maker drawing (2.1 mm insertion mark, contact sides).
- BMP581 lid hole count; any BMP581-specific pick-up force.
- GDEY0213B74 specification p. 7; SCD4x design-in guide p. 4; the case model (`gen_case.py`).
- Missing referenced documents: the 13 December acceptance, `ordering.md`, the Board options list, the cap-marking instructions.
- The actual reflow profile, pin-in-paste fill of J1, and X-ray quality: these exist only after production.
