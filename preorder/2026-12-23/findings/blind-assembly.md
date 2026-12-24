# Blind review: placement, mating, soldering, mechanics, order files

Candidate: ClimaSense revision 2.0, 2 assembled units out of 5 boards. Reviewed 2026-12-23.
Board frame: x from the antenna end, y down from the top edge, mm (KiCad minus 100 / 60).

**Findings: A 1, B 1, C 8.** Do not order before A1 is corrected. Everything else is text, a new print or a decision.

## 0. Inherited hints and missing inputs

Hints seen before my own assessment:
- `order/ORDER.md` carries earlier conclusions: "Seat J1 flat by both pegs", "four shell rings at 0.20 mm instead of 0.15 mm", "its signal pads follow HRO", "U7, U11 ... already sized for a 0.10 mm stencil", the physical-orientation text for U1 and U3.
- `hardware/climasense.kicad_dru` has a rule "USB connector: peg holes to its own pads" (0.20 mm).
- I treated these as claims. One is contradicted (A1), one is not supported by the maker drawing (C1).

Missing inputs:
- `gen_fab.py`, `check_fab.py`, `audit_pcb.py`, `gen_case.py` are named in the checklist but not supplied. I replaced them with my own checks (section 4), so their pass state is unknown.
- No measurements exist, because no board of this revision exists.

## 1. Intended operation in this area

Inventory: 110 placed parts, all top side. The owner fits J6 (twelve 1.1 mm plated holes, one of two radar modules) and the panel at J5. J1, SW1 and SW2 overhang the long edges. Two milled slots and a tongue relieve the sensor end.

- JLCPCB solders the top side in one convection pass, with added rails.
- The owner removes the rails, then does unpowered checks, supervised bench power, panel, radar and case. Unattended use comes only after a later release.
- The faults below act during assembly or on the bench. None creates a heat, shock or fire path that I could substantiate.

## 2. Findings

### A1. USB connector J1: locating-peg holes are 0.28 mm too close together; the part does not fit (A, shared design defect)

**Anchor**
- `hardware/lib/climasense.pretty/USB_C_Receptacle_HRO_TYPE-C-31-M-12.kicad_mod` lines 216-229: `np_thru_hole` at (-2.75, -2.6) and (2.75, -2.6), drill 0.6.
- `hardware/pads.txt` lines 169-170: holes at x 30.300 and 35.800, y 28.200.
- `fab/gerbers/climasense-NPTH.drl` tool T2: X130.3 Y-88.2 and X135.8 Y-88.2. Spacing as ordered: **5.50 mm**.

**Source**
- HRO drawing TYPE-C-31-M-12, rev. A, 2020-12-08, sheet 1. The part has two pegs of diameter 0.50 at **5.78**. The recommended layout has two 0.60 holes at **5.78**, tolerance +-0.05. <https://www.lcsc.com/datasheet/C165948.pdf>
- Independent second source: `supplier-footprints/C165948.json`, HOLE records at 1013.275 and 1019.075 mm, i.e. **5.80 mm**.

**Calculation**

| Per side, distance from connector centre | mm |
|---|---|
| Hole | 2.45 to 3.05 |
| Peg | 2.64 to 3.14 |
| Interference | 0.09 |

- Total spacing error is 0.28 mm; total hole-to-peg clearance is 0.10 mm.
- A hole at JLCPCB's largest finished size (+0.13 mm) still interferes by about 0.025 mm per side.
- With the peg spacing at the low end of the drawing's general tolerance (5.63 mm), nominal holes still interfere by about 0.015 mm per side.

**Trigger and effect.** Every placement of J1. The connector rides on its pegs, or the pegs are forced or shaved. The 16 contacts and 4 shell legs can then stand off the paste, or the assembler stops the order. This contradicts the remark "Seat J1 flat by both pegs and four legs". J1 is the only supply and the wired programming port.

**Evidence against**
- The pegs are plastic, and a determined operator could press them in.
- All other J1 dimensions match the drawing: pads 0.60 / 0.30 x 1.14, pad positions, slot spacing 8.64, 5.79 mm from pegs to board edge. So the error is confined to the two holes. Neither point makes the fit acceptable.

**Exposure.** All 5 boards and both assembled units. Harm is loss of function, not a safety hazard.

**Would a prototype test catch it in time?** No. It shows at assembly, after the boards are made. KiCad DRC passes, and a production-file check does not compare the connector.

**Recovery.** Poor on assembled units. Bare boards could be opened by hand, but only 0.2 mm from the ground pads.

**Smallest correction.** Move both holes to x = +-2.89 (y unchanged) in the library and board, refill the zones, export the drills, masks and copper again.
- I checked the surroundings. The hole edge to pads A1 and A12 becomes 0.20 mm, which is exactly HRO's own geometry and still meets the project rule and JLCPCB's 0.20 mm.
- Only the ground pour is closer (0.11 mm on both layers before a refill). No track has to move.
- Do not enlarge the holes instead; that gives up the location.

### B1. The remark permits rail tabs directly at the weak bridges beside the milled slots (B)

**Anchor.** `order/ORDER.md`, PCB remark, list of forbidden tab zones. The zones left open are:
- top: 7-24, 40-48, 69-103
- bottom: 18-28, 57-68, 72-74, 85-92, **99-109**, 117-120

The slots are at x 100-101.5, y 3-14.5 and 19.5-31. They leave bridges of 3, 5 and 3 mm.

**What crosses the bridges** (board file, at x 100.75)

| Bridge | Nets |
|---|---|
| Middle, y 14.5-19.5 | +3V3_SENS, GND, I2C_SCL, I2C_SDA |
| Bottom, y 31-34 | GND, MIC_WS, MIC_SD, MIC_SCK at y 31.7-33.2, B.Cu |

**Why it could occur**
- A tab on the bottom at 99-104, or on the top up to 103, puts the breaking force on a 3 mm neck.
- The remark itself says the sensor end must not be bent.
- Nearest ceramics to the slots: C9 (0805, 1.93 mm), C35 (0805, 2.87 mm), C14 (0402, 3.63 mm).
- Samsung's MLCC catalogue, application manual section 7, asks for a separation method that minimises bending. It gives no distance. <https://www.lcsc.com/datasheet/C98192.pdf>

**Evidence against**
- C9 lies parallel to its slot and more than 13 mm from any open tab zone.
- FR-4 bridges 1.6 mm thick usually survive careful cutting.
- JLCPCB may place no tab there.

**Second part of the same text.** Bottom zones 72-74 (2 mm) and 117-120 (3 mm) cannot hold a tab. JLCPCB asks for at least 5 mm for a mouse-bite tab. <https://jlcpcb.com/capabilities/pcb-capabilities>, "Mouse bites Panel", item 6.

**Exposure.** Both assembled units, once, when the owner removes the rails. The result is an open track or a cracked capacitor in one unit. A sensor or microphone test finds an open track; a cracked ceramic can stay hidden.

**Smallest correction (text only)**
- Bottom edge: replace the open zone 99-109 by 104.5-109.5. That still gives the sensor end one 5 mm tab, 3 mm clear of the slot and 1.7 mm short of U11.
- Top edge: end the open zone at 97 instead of 103.
- Delete the 72-74 and 117-120 openings.
- Owner: cut the tabs with flush cutters or a saw. Do not snap the rail.

### C1. U11 microphone: paste is about a quarter below the maker's pattern, while the remark calls it "already sized for a 0.10 mm stencil" (C)

- **Anchor.** `fab/gerbers/climasense-F_Paste.gtp` around (112.8, 29.25); ORDER.md, assembly remark.

| Opening | Board | TDK DS-000069 v1.2, suggested stencil |
|---|---|---|
| Ring | 0.758 mm2 in four parts, gaps about 0.4 mm | about 0.98 mm2 (1.625 / 1.125, gaps 0.10) |
| Pins | 0.439 x 0.361 (0.158 mm2) | 0.500 x 0.422 (0.211 mm2) |

- **Source.** <https://cdn.sparkfun.com/assets/a/9/c/9/1/DS-000069-ICS-43434-v1.2.pdf>. TDK's site refused (503), so this is a mirror. The sheet states no stencil thickness.
- **Effect.** The ring is ground and also the acoustic seal. Less paste raises the chance of a gap at the four splits. That changes the sound level reading and has no safety effect.
- **Evidence against.** The land matches the drawing. Less paste protects the 0.5 mm port from solder. X-ray of U11 is ordered.
- **Smallest action.** Enlarge the pin openings to TDK's size and shorten the ring gaps, or accept it and delete the claim "already sized". X-ray acceptance: all four ring segments wetted, hole free.

### C2. The case window is offset by 0.45 / 0.50 mm against the panel's visible area (C, new print)

- **Anchor.** `mechanical/DIMENSIONS.md` VISIBLE [14.35, 3.85, 63.7, 28.35], WINDOW [14.2, 3.7, 63.85, 28.5], PANEL [12.5, 2.0, 71.7, 31.2]. I measured the same window edges in `front-shell.step`.
- **Source.** GDEY0213B74 specification 2021-03-17, page 7. From the edge opposite the tail: 0.45 to the PS film, then 1.45 to the EPL, 0.40 to the viewing area, 0.40 to the active area. The 1.45 is measured **from the film, not from the glass**. I confirmed this by scaling the drawing. Across the panel the first step is 0.50.
- **Calculation.**

| Area | x | y |
|---|---|---|
| Viewing area, true | 14.80-64.15 | 4.35-28.85 |
| Active area, true | 15.20-63.75 | 4.75-28.45 |

  Margins from window to active pixels: left 1.00, top 1.05, **right 0.10, bottom 0.05**. The glass is +-0.20 and the pocket adds 0.20 play, so one to two pixel rows can disappear at the right or bottom.
- **Correction.** Shift VISIBLE and WINDOW by +0.45 in x and +0.50 in y. No board change. A paper or printed trial fit shows it.

### C3. BMP581 (U8) sits under open grille slots; Bosch asks for no direct light on its port (C)

- **Anchor.** U8 at (107.0, 24.95). `front-shell.step` slots at x 105.0-106.2 and 107.4-108.6 run directly in front of the body (x 106-108).
- **Source.** Bosch BST-BMP5xy-HS000-00, page 11: the hole in the top lid "shall not be exposed to direct light during operation". <https://www.bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bmp5xy-hs000.pdf>
- **Effect.** Possible pressure offset in sun or lamp light. Reversible, no damage.
- **Check.** Bench: read the pressure, shine a torch through the slots, read again. If it moves, close or roof the two slots above U8 in the next print; other slots keep the chamber vented.

### C4. Radar cover is much closer to the antenna than Hi-Link prefers (C)

- **Anchor.** DIMENSIONS RADAR_H 5.0, FRONT 7.8, RADAR_PLATE 0.9. Air gap about 1.9 mm (inner face at z 6.9 in the STEP).
- **Source.** HLK-LD2412 manual V1.01, section 6.3: "if there is enough space", 12.4 or 18.6 mm +-1.2; if half-wave thickness is not possible, 1/8 wavelength or thinner. <https://d.hlktech.net/download/HLK-LD2412/1/HLK-LD2412%20Human%20presence%20sensor%20module%20user%20manual%20V1.01%20(1).pdf>
- **Assessment.** A preference, not a limit. The 0.9 mm thickness fits the 1/8 wavelength advice (about 0.9 mm for a permittivity near 3, my assumption for PETG). Range or false detections may change; the front can be printed again.
- **Check.** Compare detection distance with the cover on and off before settling the thresholds.

### C5. Rail width: board plus normal rails is below JLCPCB's Standard PCBA minimum (C, clarification)

- **Anchor.** ORDER.md: 127 x 34 mm, "Edge rails added by the assembler", rails on the two long edges only.
- **Source.** <https://jlcpcb.com/capabilities/pcb-assembly-capabilities>: Standard PCBA 70 x 70 mm minimum. Normal rails are 5 mm, so 34 + 10 = 44 mm.
- **Evidence against.** JLCPCB's assembly terms, item 14, say it chooses a suitable rail method below 70 x 70 mm.
- **Action.** Add "make the rails wide enough for your 70 mm minimum". Check the rail drawing in the production file: rails only on the long edges, clear of J1, SW1 and SW2, tabs as in B1.

### C6. Reflow: ESP32-C6 and SCD41 recommendations barely overlap; only the SCD41 side is in the remark (C)

- **SCD41** (datasheet v1.7, April 2025, section 4.5, Table 41): less than 60 s above 220 C, peak 245 C for less than 30 s, the cap can be hotter than the pads.
- **ESP32-C6-WROOM-1** (v1.4, section 12.3, Figure 12-1): 60-90 s above 217 C, peak 235-250 C, 30-70 s peak time.
- JLCPCB's Standard profile is 240 +-5 C, so its upper tolerance sits exactly on the SCD41, SGP41 limit of 245 C.
- **Assessment.** The SCD41 limit is a survival limit, the ESP32 values are a recommended profile. Giving SCD41 priority, as the remark does, is right.
- **Action.** Obtain JLCPCB's written answer on time above 220 C and cap temperature before production. "Tell us if you cannot" needs an answer, not silence. Include the U4 ground pad and castellations in the visual or X-ray check.

### C7. Button overhang in the remark differs from the design (C)

- ORDER.md says SW1 and SW2 overhang "by up to 0.7 mm". DIMENSIONS and the Alps geometry give 0.15 mm (button face at y -0.15).
- The larger value is the safe side for rail clearance. Correct the number so that a query about the wrong footprint does not arise.

### C8. D1 LED lands are smaller than Everlight's recommendation (C)

- Board and the JLCPCB library: middle pads 0.50 wide, corner pads 0.55 x 0.40. Everlight 19-337, DSE-0002657 rev. 2: 0.6 x 0.6 and 0.6 x 0.5, gaps 0.2.
- A smaller fillet, no wrong connection. It equals the assembler's own land for C264519. No change needed; inspect D1 at first light-up.

## 3. Datasheet findings, part by part

"Match" means I compared board copper, mask or paste with the drawing or text.

| Part | Requirement or value | Board or order | Result |
|---|---|---|---|
| J1 HRO TYPE-C-31-M-12, rev A | pegs 0.50 at 5.78, holes 0.60 | 5.50 | **A1** |
| J1 | pads 0.60/0.30 x 1.14, slots at 8.65, edge 5.79 from pegs, legs 1.01 long | same; ring 0.20 instead of 0.15 | match; legs end inside the 1.6 mm board, accepted in the order |
| J1 | 260 C for 10 s | 240 +-5 C | match |
| J5 Kinghelm 8.01A0-C rev L | pads 0.25 x 1.30, anchors 1.6 x 2.8, F 13.9, G 17.1, gap 1.03 | same | match |
| J5 | dual-side contact; "FPC not mating condition banned closure" | contact face irrelevant; remark leaves the lock alone | match |
| J5 | FPC 0.30 +-0.02, width 12.5, stiffener at least 4.5, insertion 2.1 | panel 0.30 +-0.03, 12.50, 6.00 +-0.5 | match; 0.01 mm thickness tolerance beyond the drawing, not significant |
| J5 | conductor width 0.35 | panel fingers 0.25 | narrower; common for this pitch, contact still centred (0.05 mm offset). First panel insertion test covers it |
| J5 | reflow limit | none stated | gap |
| Panel GDEY0213B74, p. 7-8 | pin 1 side, 24 pins | see section 4 | match |
| U4 ESP32-C6-WROOM-1 v1.4 | land, vias between the EP sub-pads, MSL 3, single reflow, no ultrasonics | same; vias tented, hole edge 0.075 mm from sub-pads | match; C6 |
| U6 SCD41 v1.7 | land 4.8 mm centre pad, 1.5 x 0.8 pins, height up to 6.8, MSL 1, no wash, no vapour phase, one reflow, no added flux | same; remark repeats all | match |
| U6 | full CO2 accuracy at most five days after soldering | not in the order | note: do not judge CO2 accuracy earlier |
| U7 SGP41 v1.0 | pins 0.55 x 0.40, EP 1.25 x 1.7, copper-defined; stencil 125-150 um; 245 C, 30 s, less than 4 C/s down | 0.10 mm stencil with larger openings; same volume (EP 0.197 mm3, pin 0.0275 mm3) | match by volume |
| U7 | SGPxx handling: metallised ESD bags, no force on the centre 1.5 mm, no wash, no vapour phase | in the remark | match |
| U5 SHT45 V7.3 | pads 0.5 x 0.3 at 0.8 / 1.4, no copper below, MSL 1, no wash | same | match; body height in DIMENSIONS 0.5, drawing up to about 0.63 with membrane, no effect on the case |
| U8 BMP581 DS004-13, 8.4.2 | at least 25 um solder height | 0.10 mm paste at pad size gives about 50 um | match by calculation |
| U8 BMP5xy HS000-00, p. 6 | stencil at least 60 um, no overprint, 200 um between pads, no vias or tracks below, no rework | 0.10 mm, no overprint, 0.20 mm, none | match; light: **C3** |
| U8 | up to 3 (datasheet) or 6 (handling note) reflows | one pass | match |
| U11 ICS-43434 v1.2 | ring 1.625/1.025, pads 0.600 x 0.522, hole at least 0.5, no wash at port, no blow-off, no ultrasonics | same, hole unplated 0.5 | match; paste **C1** |
| U11 | profile Table 7 up to 260 C, "also compatible with J-STD-020" | 240 +-5 C | match |
| U12 VEML6031X00, 80007 rev 1.4 | land; MSL 2a, 4 weeks; J-STD-020 profile, 260 C max | same | match |
| U15 TPS259474 RPW0010A | 0.1 mm stencil example, split centre pins | same, dams 0.15 | match |
| U2 TPS62932 DRL0008A | land, dams | same, dams 0.15 | match |
| U13, U14 TPS25200 DRV0006A | EP paste 88 % at 0.125 mm | at 0.10 mm about 70 % by volume; pin openings enlarged | acceptable, X-ray not needed |
| U16, U1, Q1, D2-D5, D6, U3, F1, L1 | maker lands | same | match |
| D1 | reflow 260 C 10 s, at most twice | one pass | match; land **C8** |
| SW1, SW2 Alps SKRTLBE010 | land 3.2 / 5.0 / 3.3; no copper zone 2.0 x 1.2; no washing; 260 C at the switch | same; zone touched by 0.0001 mm2 of GND | match |
| L2 SWPA4030S470MT | maker land | equals the JLCPCB library only | gap: Sunlord drawing not obtainable |
| MLCC, Samsung | no bending at separation, no numeric distance | see B1 | no bound given |
| LD2412 manual V1.01, Fig. 5-6 | 11 x 28, rows 26.20 apart, 1.69 and 2.96 from the edge | same, orientation correct | match |
| LD2410S manual V1.2, Fig. 7-1, Table 3-2 | 20 x 20, five pins, first 1.62, column 1.54 from the edge | same, orientation correct | match |

Rejected options: larger peg holes for J1 (A1); 150 um stencil for U7 (would over-paste U8, U15 and J5); washing (forbidden by U5-U8 and the switches).

## 4. Checked and found right

**Order files**
- KiCad 10.0.8 DRC on a copy: 0 errors, 0 unconnected, 0 schematic differences. The 130 library warnings come from the stripped descriptions.
- I plotted Gerbers and drills again and compared them as images: 0 pixels different on copper, mask, silkscreen, paste and outline. Drill data are identical.
- Two layers, 127.0 x 34.0, metric, closed outline, mask polarity right, bottom side reads correctly. 273 vias 0.30 / 0.60. Plated and unplated holes are separated correctly. Bottom paste is empty, as it should be.
- BOM: every line has the same LCSC number and MPN as `parts.csv` and the supplier record. BOM and CPL list the same references. J6, test points and holes are absent.

**Placement**
- I rotated the supplier pads of all 110 placements by the CPL angle and compared them with the board pads by number. Largest difference 0.2 mm (different land shapes), no 90 or 180 degree error, no mirroring.
- I checked pin 1 or polarity against maker top views for all ICs, D1-D6, Q1, J1 and J5. The U1 and U3 orientation text in the remark is right.

**Mating**
- Panel: rotated with the tail to the right, FPC pin 1 falls at y 22.55; J5 pin 1 is at y 22.50. Pin order agrees with the panel's pin list. One fold needs x up to about 75.2; the reserved room ends at 76.0.
- Both radar modules: position, pin order and side agree with the makers' front views.

**Soldering**
- Mask dams: the smallest are 0.15 mm (J5, U2, U7, U13, U14, U15). JLCPCB's minimum is 0.10. All mask expansion statements in the remark agree with the files.
- Vias: apart from the U4 ground pad, no via hole lies within 0.20 mm of a mask opening. All are tented.
- Silkscreen: none within 0.10 mm of a mask opening. A few arcs at J6 and TP pads are between 0.10 and 0.15.
- Pad balance (copper leaving each pad 0.12 mm outside its edge):
  - No 0402 pad is flooded on all sides.
  - Largest 0402 differences: R41 0.58 / 0.20, R32 0.51 / 0.21, R35, R37 and R40 about 0.5 / 0.2, R14 0.21 / 0.51, C11 0.32 / 0.74, C10 0.73 / 0.37 mm.
  - These are spokes and tracks, in a full convection profile with SPI and AOI. I see a small tombstoning risk and propose no change.
  - 0603 and 0805 parts with wide copper on one side (C1, C2, C5, C17, C25) are heavy enough not to matter.
- ENIG is flat enough for U7, U8, U11 and U15.
- Bottom side has no parts, so no tall part goes through reflow upside down. Tall parts (U6 6.8, U4 3.25, J1 3.26, L2 3.0) are clear of the rails.

**Mechanics**
- Copper to edge: at least 0.39 at the switch pads, 0.70 to tracks. To slots: at least 0.29. JLCPCB asks for 0.20. The track distances in the remark are right. With tab holes up to 0.40 inside the outline, the 0.30 to copper is just met.
- H1 and H2: 1.9 mm from hole edge to copper; the screw clamps plastic bosses of 6.2 mm diameter, not the head on the board. H3 and H4 (copper 0.30 away) and FH1 and FH2 (0.25) take plastic pins only.
- Ceramics near the edge: C45 and C47 1.83, C6 2.12, C34 2.33, C30 2.62, C31 2.77; all lie parallel to the long edge, in zones without tabs. C42 and C46 are 1.23 mm from J1; J1 is held by four legs through the board. C8 is 0.72 mm from the right edge, which has no rail.

**Case** (own mesh of the four STEP files, 0.1 mm voxels)
- Board, all listed parts, glass, FPC fold room and either radar: no collision between front, back, bracket and parts. Only the intended pins pass through their holes.
- `LOW_PARTS` agrees with the board courtyards and leaves out no part.
- Present and aligned: USB opening (13.0 x 7.2), BOOT key, RESET pin hole, LED hole, microphone channel to (112.8, 29.25), sensor vents, wall separating the sensors, keyholes. No case fault needs a board change.

## 5. Could not be checked

- The project's own scripts (not supplied).
- Sunlord SWPA4030S drawing; Nexperia (403), TDK (503) and Alps PDF (403) sites. I used the LCSC or mirror copies for D6, U11 and the switches.
- Sensirion's separate handling notes for SCD4x and SHT4x. The nozzle, force and conditioning figures in the remark for U6 are therefore not verified; those for U7 are.
- JLCPCB's real oven profile, X-ray acceptance and rail drawing. All three need its answer.
- USB plug fit: the opening is centred 0.4 mm above the connector centre and leaves about 3.2 mm below it. A plug body with half its height above 3.2 mm would touch. I could not obtain the USB-IF body limit. Try the intended cable in the first print.
- Schematic, currents, heat, radio and firmware are outside this area.

## 6. Manual checks worth doing

| Check | Fault it finds in time | What changes |
|---|---|---|
| After the A1 fix, measure the two peg holes in the final NPTH file: 5.78 | the wrong library geometry returning | no order if it is not 5.78 |
| JLCPCB rail and placement pictures before approval | tab at a slot bridge; wrong orientation | reject and restate |
| Look at J1 on both units: flat, all 16 contacts and 4 legs wetted | open or lifted contacts before power | no power; return the unit |
| Multimeter: VBUS to GND and +3V3 to GND at the test points before first power | solder bridge at J1, U15 or U2 | no power until cleared |
| After removing the rails: continuity of +3V3_SENS, GND, SCL, SDA and the three MIC nets across the slots | cracked track at a bridge | repair before fitting the case |
