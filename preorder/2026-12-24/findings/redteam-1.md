# Result: blind review 39ccd08f (order remarks, order notes PDF, working instructions)

Reviewed on 2026-12-25 from the supplied folder and public sources only. No subagents, no uploads, supplied files unchanged.
Planned batch: 5 boards, 2 assembled prototypes, first powered under supervision.

**Findings: A 0, B 2, C 11.** No instruction of the old remarks that protects a part, joint or person is lost once the PDF is read.
The PDF's drawing, stretches and angles are right. The main weakness is the route by which the tab positions reach the PCB engineer.

Inherited hints: the brief itself carries earlier conclusions (for example "By calculation a charger ... can look like a 1.5 A source",
the reasons for the C32 change, "form would have cut them"). I treated them as claims and checked those marked below. The session also loaded
a general project instruction file (`AGENTS.md`). It holds no engineering conclusion. I did not open the project guide or the repository.

## Findings

### B1. The tab positions reach the PCB engineer only through a file attached to the *assembly* remark

- **Anchor:** change 5 (PCB remark, `order/ORDER.md:24`), change 2, PDF page 1 points 1 to 4.
- **What happens:** the PCB remark holds no tab position. It says "Tabs, holes, fiducials: see PDF at assembly remark". The bare board and its rails
  are prepared from the PCB order. Somebody who sees only that remark knows "routed, no V-cut", and places tabs where the house rule puts them.
- **Sources:**
  - JLCPCB's order page script (`cart.jlcpcb.com/quote`, asset `shop-cart-static/js/31ac74f98fa3c93f7aeb.js`, read 2026-12-25). The assembly box says:
    "Enter Assembly-related notes here. For PCB requirement, please enter in PCB Remark box." The PDF puts PCB requirements into the assembly box.
  - JLCPCB, "Mouse Bite Panelization Guide" (updated 2026-11-10, https://jlcpcb.com/blog/mouse-bite-panelization-guide), non-standard panels, point 3:
    for panels specified "as text description or outline drawings without gerber files, we make our own adjustments for non-compliant positions (such as mouse
    bites, connection positions, clearances, etc.)". The same page says of too small hole spacing that it is changed "without notifying the customer".
    So even a PDF that is read does not bind the positions.
- **Harm if it goes wrong:** a tab in a red stretch lies at the USB socket (bottom 28 to 38 mm), at C45 and C47 (46.5 to 53.5 mm, courtyard 1.5 mm from the bottom edge) or
  at the push buttons (pads 0.40 mm from the edge). Likely results are cracked input capacitors, or no support at the sensor end. Both boards would share it.
- **Evidence against it:** production file confirmation is on. Change 2 says to approve nothing before JLCPCB confirms the PDF, and change 6 checks tabs against the
  stretches. If followed, these catch the fault before manufacture. That is why this is B and not A.
- **Smallest correction:** put the numbers into the PCB remark. This fits (198 of 200 characters, ASCII):
  > Rails: 2 long edges only, routed+mouse bites, NO V-cut. Tabs only here, mm from U4 end: top 7-24,40-48,78-97; bottom 18-28,57-68,85-92,103-109 (must). Mask as drawn. U11 0.5mm hole NPTH. PDF at PCBA

  Nothing is lost: JLCPCB adds tooling holes and fiducials to the rails it makes by default (https://jlcpcb.com/help/article/pcb-panelization, V-cut section, point 8),
  and the PDF still says "none on the board". Keep the check of the production file as the real gate, and name it as such: "compare every tab with the seven stretches; JLCPCB may move tabs without asking".

### B2. New row P6c passes a board on which one of D3 and D4 is shorted

- **Anchor:** change 19 (row P6c, second pair) and change 20 (second sheet row). Netlist: TP20 = /EPD_VGL, D4 pin 2 /EPD_VGL to pin 1 /EPD_PUMP, D3 pin 2 /EPD_PUMP to pin 1 GND, TP4 = GND.
- **What happens:** the pair is in series. With one diode shorted the other still blocks, so the swapped reading is overload as for a good board. The forward reading falls from two drops to one.
  The row's rule "a voltage in both directions means a shorted diode" therefore finds a short only if **both** are shorted.
- **Calculation:** onsemi MBR0530T1G data sheet, Figure 1 (page 2): about 0.30 V at 50 mA and 0.325 V at 100 mA, 25 °C, typical. Extrapolated to 0.5 to 2 mA this is about 0.15 to 0.21 V for one
  diode and 0.3 to 0.42 V for two. The limits are 0.2 to 0.7 V. A meter with 2 mA reads one good diode at about 0.2 V, on the limit. With less current it reads below 0.2 V, and the row gives no action for a value that is outside the range without being overload.
- **Harm:** no negative gate supply (D3), or an alternating voltage on the panel's VGL pin (D4). One display does not work, at worst one panel is lost. The display fuse F1 is upstream. No hazard to the user. One unit is exposed per solder or part fault.
  The first pair (D2 alone) does not have this gap: a short there shows in both directions.
- **Smallest correction:** add one comparison that cancels the meter's current: "The second reading must be about twice the first (1.5 to 2.5 times). About equal to the first: D3 or D4 is shorted. Any reading outside its range: stop, no panel."

### C1. USB plug size in the case instructions is wrong

- **Anchor:** change 16 ("USB Type-C allows plug bodies up to 12.85 × 7.0 mm, the opening as drawn is 0.23 mm short") and change 18 (next print 0.6 mm lower, 13.4 mm wide).
- **Source:** USB Type-C Specification Release 2.0 (August 2019, https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019.pdf), Figure 3-3, page 47: plug overmold **12.35 max × 6.5 max**. The Compliance Document Rev 1.2, page 38 (PDF page 46), says the same.
  12.85 and 7 mm are in Figure 3-79, page 136: the recommended *spacing between two connectors*.
- **Check on the model:** the opening in the STEP files is x 26.55 to 39.55 (13.0 mm) and z −1.6 to 5.6. With the plug axis implied by the text (z 1.67) a plug of 6.5 mm ends at z −1.58, just inside. With J1's axis at half its 3.26 mm height it ends at −1.62. So a plug at the limit has about zero clearance, not 0.23 mm too little.
- **Effect:** harmless, but it asks for more filing than needed and gives a false reason. The wall below the opening is 1.3 mm high down to the vents (top at z −2.9). Filing 0.6 mm leaves 0.7 mm.
- **Correction:** "USB Type-C allows 12.35 × 6.5 mm; as drawn the opening has no clearance to spare at its lower edge, and many cables are thicker than the standard." Add: "file with the board out, and remove the dust". Lowering the next print is still sensible.

### C2. "Rows P1 (TP1 to TP4)" can be read as "test points 1 to 4"

- **Anchor:** change 15. TP4 is ground (`pads.txt`), and P1 measures TP1, TP2, TP3 and others *each to ground*.
- **Correction:** "row P1, red on TP1 and black on TP4 (ground), and row P2". Also, "a cracked input capacitor shows only there" holds for a crack that has become a short. A crack that is still open shows nowhere. Say "a *shorted* input capacitor".

### C3. The PDF accepts a microphone with an unsoldered pad, the bring-up text does not

- **Anchor:** PDF page 2, table row U11 ("good if the solder ring is closed all round, the hole is free and no pads are bridged") against change 10 (five pads outside the ring must each show solder).
- **Check:** the five pads exist: U11 pins 1, 2, 4, 5 and 6 at 111.9/112.8/113.7 mm, 27.18 and 28.00 mm. The ring is pin 3.
- **Effect:** JLCPCB passes such a board, and it is found only at home. Loss of the sound level on one unit.
- **Correction:** add to the PDF "and all five small pads show solder". In change 10 note that the microphone is *on* by default (`firmware/components/sensors/include/sensors/settings.h:71`), so "switch off" can only follow the first start. The portal switch does stop the clocks (`page.cpp:487`, `microphone.cpp:120`).

### C4. The PDF does not say where U1, U2, U3 and U15 are

- **Anchor:** PDF page 1 picture and point 5 ("Keep the 0.15 mm dams at U2 and U15"), page 2 details of U1 and U3. The board's silkscreen has no reference designators, and the picture labels only U4, U6, U7, U8, U11, J1, J5, J6, SW1 and SW2.
- **Effect:** the assembler has the placement file, but the PCB engineer may not. The mask instruction for U2 and U15 cannot be located from the Gerbers. The same was true of the old remark.
- **Correction:** four more labels: U1 (32.5, 21.2), U2 (36.0, 17.35), U3 (69.7, 28.4), U15 (41.75, 24.65).

### C5. The PDF carries no date, revision of the notes or name of the Gerber file

- **Anchor:** PDF title. Change 1 warns that the notes must never go with the set of 23 December, but the PDF itself has nothing by which to tell. **Correction:** one line under the title with the date and the Gerber ZIP's name.

### C6. Overhang of the push buttons is overstated

- **Anchor:** PDF point 1 ("SW1 and SW2 by up to 0.7 mm"), taken over from the old remark.
- **Source:** Alps SKRT catalogue (Update 2510), page 2, drawing 2 (SKRTLBE010): button 0.84 mm in front of the body. Page 1, drawing 1 (sister type with bosses): 2.05 ± 0.1 mm from its end to the boss line. The supplied footprint and 3D model use the same 2.05 mm. The footprint origin is 1.90 mm from the edge. Nominal overhang 2.05 − 1.90 = **0.15 mm** (`DIMENSIONS.md:26` and `:28` agree). Outline and placement tolerance come on top, and the fitted type has no locating bosses, so 0.7 mm can only be a worst case. I found no source for it.
- **Effect:** none on the boards. The number is on the safe side, and a routed slot of 1.6 to 2 mm clears either. **Correction:** "0.15 mm, allow 0.7 mm", or leave it.

### C7. "3 to 4 mm of the stiffener stay outside"

- **Anchor:** change 12. **Sources:** Kinghelm drawing 8.01A0-C rev L: FFC insert depth 2.1 mm (one decimal: ±0.20), stiffener at least 4.50 mm. GDEY0213B74 specification rev 1.0, page 7: stiffener 6.00 ± 0.5 mm.
- **Calculation:** 3.4 to 4.4 mm nominal insertion, 3.2 to 4.6 mm with both tolerances. A good tail can show more than 4 mm. **Correction:** "about 3.2 to 4.6 mm", and "mark on the stiffener side with a felt pen, no pencil".

### C8. Tracks run along every bottom tab stretch

- **Anchor:** PDF points 2 and 3. JLCPCB's guide asks to avoid mouse bites where traces run along the edge.
- **Check:** in all four bottom stretches /MIC_SCK (back side) lies 0.70 mm from the edge. JLCPCB's standard hole (0.60 mm) on the outline reaches 0.30 mm in, which leaves 0.40 mm. The PDF's limits together (0.40 + 0.30) use up exactly 0.70 mm.
- **Effect:** feasible, but JLCPCB may ask or move the tab. The owner's trimming has 0.7 mm at most. **Correction:** in the PDF: "0.60 mm holes centred on the outline are fine". For the owner: cut and file from the back side in view, never past the outline.

### C9. P6c has no way out for an unsuitable meter

- **Anchor:** change 19. P4a says what to do without such a diode mode, P6c does not. Many meters exceed 3 V open circuit. **Correction:** "Without such a mode: check stripe and both joints of D2, D3 and D4 under magnification and leave the row unresolved."

### C10. Screw limits give only maximum values

- **Anchor:** change 17. **Check:** keyhole 8.0 mm, slot 4.0 mm wide, room behind it 2.6 mm (z −5.1 to −2.5). 7 mm and 2.3 mm are right.
- **Correction:** add "head at least 6 mm wide, shank at most 3.5 mm". A small head can pull through the 4 mm slot. Replace "a longer head" by "a thicker head".

### C11. Small wording points

- Change 2: "The order page takes no attachment for the PCB remark. **Stop** if it takes no PDF." The second "it" can be read as the PCB remark, which would stop every order. Write "if the *assembly* remark takes no PDF".
- Change 10, CO₂ sensor: right, but add "no forced recalibration in the first five days" (Sensirion SCD4x data sheet v1.7, page 3 footnote: "no less than 5 days after sensor assembly").
- Change 14: "correct it in software": the supplied firmware has no offset setting for the temperature sensor U5 (only for the microphone, and a command for the SCD41). Say where the correction is made.
- Change 13: the supplied firmware acts on one lower reading (`source_current.h`, `qualified_source`; `kReadingsToLower = 2`). The condition is therefore not met today, which it is meant to show. Step 7's charger test must be repeated with the new firmware; say so in step 7 too.

## Old remarks against the new ones and the PDF

| Old instruction | Now | Judgement |
|---|---|---|
| Rails on long edges, routed slots, no V-cut | remark + PDF 1.1 | kept |
| Overhang of J1, SW1, SW2 with position in mm | PDF 1.1 and picture | positions only in the picture; does not matter |
| Tooling holes, fiducials only in the rails | PDF 1.4 and picture | kept |
| No-tab stretches, tab at 103 to 109 mm | PDF 1.2, turned into allowed stretches | exact complement; clearer. Route: B1 |
| Hole edge ≤ 0.40 mm inside, ≥ 0.30 mm to copper, tracks | PDF 1.3 | kept |
| "Sensors at the other end must not be bent" | "it holds the sensor end" | weaker; no practical loss |
| We trim the stubs | PDF 1.3 | kept, now also "we cut the tabs" (JLCPCB ships rails attached by default) |
| Mask expansion in numbers per part | "exactly as in our Gerber files" | shorter and less ambiguous; numbers moved to the owner's check (change 6) |
| Zero-expansion pads, U8 window, dams at U2 and U15 | PDF 1.5 | kept |
| 0.5 mm hole not plated, inner slots intentional | remark, PDF 1.4 and 1.6 | kept |
| No washing, no ultrasonic, no vapour phase, wave or dip | PDF 2.1 and 2.3 | kept, "no coating" added |
| Stencil 0.10 mm, eight parts 1:1, U6, U15, J1 details | remark + PDF 2.2 and table | kept |
| U8: 25 µm and 50 µm; mask ≥ 20 µm outside body; "confirm measurement and capability" | first part in the table, rest gone | the mask window is 2.30 mm on a 2.0 mm body, so the 20 µm holds by design; the capability question is covered by "can follow every point" |
| X-ray U6, U7, U8, U11 | remark + PDF 2.4 | kept |
| No rework U6, U7, U8; U11 ask before rework | no rework of all four, ask us | stricter, clear |
| Reflow limits | PDF 2.1 | kept; U6 cooling limit now without "above 220 °C", so slightly stricter |
| Nozzles and forces U6, U7, U8, U11 | table | kept |
| J1 rings, seating, legs, no shift | PDF 1.6, table | kept; "confirm single-pass convection compatibility" gone, covered by 2.1 |
| U1 and U3 orientation | remark + pictures | clearer than before |
| J5 lock, J6 empty, packing | remark + PDF | kept |

**The remarks read alone.** Assembly remark: safe on its own. It holds the stencil list, one reflow pass, 245 °C, X-ray, no rework, J5, J6 and packing. Without the PDF the angles of U1 and U3 are open, but it says so.
PCB remark: safe for V-cut, mask and U11, not for the tabs (B1). "Holes" can be read as board holes; the proposed text avoids that.

## Checked and right

**PDF against board, Gerbers and placement file**

- Fresh Gerber and drill plots from `climasense.kicad_pcb` equal the supplied copper, mask, paste, outline, silkscreen and drill files (comments ignored; silkscreen plotted with the mask openings subtracted, as in the supplied files).
- Picture: top side, not mirrored, module end left at 0 mm, drawn to one scale. Measured bars: red 0–7, 24–40, 48–78, 97–127 (top) and 0–18, 28–57, 68–85, 92–103, 109–127 (bottom). Green fills the rest. These equal the old list and the numbers in the text. Fonts are embedded, two pages, 209 kB.
- Copper to edge in the green stretches: top 1.00, 0.90 and 0.90 mm, bottom 0.70 mm in all four.
- Parts near the green stretches (courtyard to edge): nearest R29 at 2.19 mm, J6 at 2.7 mm (empty), U3 at 3.5 mm. The nearest ceramic capacitor is C47, 3.8 mm from the corner of the stretch at 57 mm; next C34, 4.3 mm from the one at 85 mm. J1's courtyard starts at 27.69 mm, its body at 28.58 mm.
- Slots at x 100 to 101.5 mm lie outside every green stretch. A normal set of 5 holes is about 4.4 mm wide and fits into 103 to 109 mm.
- Spacing of the stretches meets JLCPCB's "every 50 to 60 mm". Top right of 97 mm has no tab, but the sensor end is held by three webs (3, 5 and 3 mm) and the required bottom tab.
- U1 at 90° and U3 at 180° equal the placement file. Pads: U1 pin 1 (33.15, 20.10), pin 2 (31.85, 20.10), pin 3 (32.50, 22.30). U3 pin 1 (70.65, 27.11), pins 1 to 3 toward the top edge. Both pictures and texts agree. JLCPCB's own drawings (C915089, C5151474) turned by these angles give the same orientation (drawing records: JLCEDA/EasyEDA Official Library, https://lceda.cn/ and https://easyeda.com).
- Mask expansion measured on all pads: 0.05 mm, 0.025 mm (U2, U15), 0.07 mm (U16), 0.10 mm (D6, U6), zero at J1, SW1, SW2, U4, J5's anchors, U1.3 and U3.2, and U8 2.30 mm square. All as in change 6 and PDF 1.5. Dams at U2 and U15 are 0.15 mm.
- Paste openings: J1 rear 1.00 × 3.00, front 1.525 × 1.85 mm; U6 pins 10 and 11 1.10 × 0.625 mm, 0.05 mm outward; U8 0.30 × 0.325 mm; U15 two each on pins 5 and 6. J1 rings 0.20 mm. The hole at U11 is in the NPTH file, 0.500 mm.
- 56 BOM lines, 115 placements, 230 for two boards. J6 is in neither file.
- Both remarks are ASCII, 192 and 476 characters.

**JLCPCB**

- Form limits: 200 characters for the PCB remark, 500 for the assembly remark; attachments jpg, png, pdf, zip, rar, three files, 10 MB (script named in B1). Change 9 is right.
- Standard assembly: at least 70 × 70 mm, panel to 250 × 250 mm, rails and fiducials necessary, 240 ± 5 °C, "panel with mouse bites" offered (https://jlcpcb.com/capabilities/pcb-assembly-capabilities). 34 mm + two rails of 18 mm gives 70 mm, so "as wide as you need" can be done.
- Its X-ray line says "only for certain parts, such as BGA". X-ray of U6, U7, U8 and U11 needs JLCPCB's answer; change 2 asks for it and stops on a refusal.
- Packing wishes are to be sent after the order (assembly terms, https://jlcpcb.com/help/article/61-Terms-and-Conditions-of-JLCPCB-Assembly-Service). Change 2 follows this.
- Nothing in the PDF contradicts `order/ORDER.md`.

**Data sheets**

| Part | Value and condition | Source | Result |
|---|---|---|---|
| SCD41 (U6) | ≤ 245 °C in every part of the sensor, < 30 s; > 220 °C < 60 s; rise < 3 °C/s; cooling < 4 °C/s above TL; one reflow; no extra flux; no wash; no vapour phase | SCD4x v1.7, section 4.5, page 26 | matches |
| SCD41 | full accuracy at most five days after soldering | same page | change 10 matches; see C11 |
| SCD41 nozzle | < 4.4 mm outside, plastic, < 5 N | Sensirion handling instructions 2021, search excerpt only | matches; newer v2.0 not read |
| SGP41 (U7) | 245 °C up to 30 s, cooling < 4 °C/s, no vapour phase or hand soldering, no wash | SGP41 data sheet, section 5.4, page 19 | matches |
| SGP41 | stencil 125 to 150 µm recommended | same page | gap: 0.10 mm used, partly offset by larger openings (0.605 × 0.455 on 0.55 × 0.40 mm); unchanged |
| SGP41 nozzle | 1.5 mm centre free, ≤ 4 N; > 2 mm opening | Sensirion SGPxx handling and SGPC3 data, search excerpts only | matches; no SGP41-specific value found |
| BMP581 (U8) | ≥ 50 µm to the board; no direct light on the lid hole; ≤ 5 N; rubber collet; low z acceleration; rework not recommended; stencil ≥ 60 µm | BST-BMP5xy-HS000-00, pages 5, 11, 15, 18 | matches, also change 18 (light) |
| BMP581 | vacuum "to the shoulders of the package" | same, page 18 | the PDF says "closed middle of the lid"; both avoid the holes; unchanged |
| BMP581 | solder height ≥ 25 µm | not found in that document | gap |
| MBR0530T1G (D2 to D4) | 0.375 V max at 0.1 A; about 1 µA reverse at 5 V, 25 °C (Figure 2) | onsemi, page 2 | ranges of P6c fit good parts; reversed reading is overload on every common meter; see B2 |
| J5 connector | insertion 2.1 mm; "FPC not mating condition banned closure" | Kinghelm 8.01A0-C rev L | 2.1 mm right; "leave the lock as delivered" agrees |
| USB sink | tSinkAdj 60 ms max (page 237); tRpValueChange 10 to 20 ms (page 239) | Type-C R2.0 | change 11 right |
| ICS-43434 (U11) | placement force, ring, reflow | maker's server refused (503) | not checked |

**Instructions for the owner**

- Change 11, C32 as 1 µF: source resistance about 52 kΩ (R26, R27), 0.84 V falling toward 0.46 V, threshold 0.63 V: 0.81 × 52 ms = 42 ms, about 46 ms with a +10 % capacitor, plus up to 10 ms sampling. "45 to 55 ms" is right, and dropping this option is right. With 0.1 µF, three readings at 10 ms need about 35 ms and stay inside 60 ms.
- P6c first pair: TP31 to L2 to D2 to TP18, polarity right, D2 turned or open is found. Second pair: polarity right, turned or open diodes are found. No parallel DC path with the panel unplugged. At most about 3 V does no harm to these parts.
- Change 17's reason is right: the closed box behind the right keyhole ends 0.1 mm under the sensor end of the board.
- Change 14's method cancels the offset between the two thermometers and is sound.
- Changes 1, 3, 4, 7 and 9 bring no regression.

## Not checked

- How JLCPCB handles the attachment inside its workflow, and whether its PCB engineers see it. Only its answer and the production file can show that.
- ICS-43434 data sheet, the latest SCD4x handling instructions, the HRO drawing of J1, TDK's product page (change 3).
- The CSV column count of change 20: the reading sheet itself was not supplied. The full bring-up page was not supplied either, so I cannot say when change 15's repeat takes place.
- Change 18's recess opposite RESET and its "a quarter of the sky above it" were not calculated.
- No board exists, so all of this is from documents.
