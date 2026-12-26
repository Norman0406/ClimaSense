# Blind review: footprints, pinouts, lands, placement, leadless joints (checklist sections 3 and 10)

Candidate: ClimaSense revision 2.0, the files in this folder. Review date 2026-12-24. One reviewer, no other agents.
Coordinates are board coordinates in mm (KiCad minus (100, 60); x from the antenna end, y down, seen from the component side) unless stated.

**Result: do not order this file set. One A finding: U16 is drawn mirrored, and both assembled units would stay in reset.**
The correction is small and was tried on a scratch copy. The other 114 placed parts and J6 have the right pins, polarity, rotation and lands.

| Priority | Number | Subject |
|---|---|---|
| A | 1 | A1: U16 pads 1 and 2 swapped (mirrored SOT-23-3) |
| B | 0 | |
| C | 1 | C1: panel tail against the FFC that J5's maker recommends; check at first fit, no change |

## 1. Before the assessment

**Inherited hints.** The launch message and `AGENTS.md` held working rules only. `BRIEF.md` hints that some placement rotations carry corrections.
`order/ORDER.md` and `mechanical/DIMENSIONS.md` contain the project's own conclusions (mask list, stencil sizes, BMP581 port positions,
J1 rings and partial slot fill, orientation of U1 and U3). I treated these as claims and tested them. I saw no earlier report.

**Missing inputs.** `list_pads.py`, `check_fab.py` and `fetch_jlc.py` are not in the folder; I wrote my own checks (`scratch/tools/`).
Of the makers' documents only the panel specification was supplied; I fetched the rest (section 9).

**A side effect of my work, already undone.** My first Gerber re-export ran on the supplied board file, and KiCad wrote its view settings to
`hardware/climasense.kicad_prl`. The file was not in my first inventory of the delivered folder. I deleted it; a copy is in `scratch/hw/`.
All 119 files in `hardware`, `mechanical`, `order`, `supplier-footprints` and `fab` are present with their original sizes, and every supplied file keeps its delivered time stamp.

## 2. Inventory and intended operation

- 115 placed parts, 56 part numbers, all on the top: 43 C, 44 R, 14 U, 6 D, 2 L, F1, Q1, J1, J5, SW1, SW2. J6 is fitted by hand. BOM, placement file and supplier records agree.
- Leadless or bottom-terminated: U4, U5, U6, U7, U8, U11, U12, U13, U14, U15, D1, F1, L1, L2. Test pads are on the bottom, without paste.
- Start-up, as far as pins matter here: +3V3 rises, U16 holds `/RESET` low until 200 ms after 3.08 V, then R6 (10 kΩ) lifts `/EN`.
  R53 (330 Ω) links `/EN` to `/RESET`; C48 is 10 nF. Recovery: U16 pulls `/RESET` low again on a supply dip, SW1 does it by hand.
- This works only if U16's open-drain output is on `/RESET` and its ground on GND. On this board they are exchanged.

## 3. Findings

### A1. U16 (TLV803EA30DBZR, C5218924): pads 1 and 2 are swapped, so both units stay in reset

**Anchor**

| Where | What |
|---|---|
| `hardware/lib/climasense.pretty/TI_DBZ0003A_Reset.kicad_mod:172-195` | pad "1" at (-0.95, -1.05), pad "2" at (+0.95, -1.05), pad "3" at (0, +1.05): numbering runs **clockwise** from above |
| `hardware/climasense.kicad_pcb:7651, 7660, 7669` | U16.1 GND at (29.650, 5.600); U16.2 `/RESET` at (31.550, 5.600); U16.3 +3V3 at (30.600, 7.700) |
| `hardware/nets.csv:23, 245, 365` | 3 = VDD, 2 = RESET, 1 = GND: the schematic is right, the footprint is wrong |
| `fab/climasense-2.0-cpl.csv:116`, `fab/climasense-2.0-bom.csv:57` | 130.600, -66.650, rotation 90; TLV803EA30DBZR |

**Source.** TI SLVSES2J: p.4 Fig. 6-1, **top view**, pin 1 GND upper left, 2 RESET lower left, 3 VDD right (counter-clockwise); p.5 Table 6-1;
p.26 Table 12-1 (no pinout suffix means pin 1 = GND); p.43 land pattern DBZ0003A 4214838/F with the same numbering.
Turned so that pins 1 and 2 point to the top edge, as here, TI's pin 1 is the **right-hand** pin. The board has it on the left.

**What the assembler will do.** JLCEDA record C5218924 at the ordered 90° puts its pin 1 (GND) at (31.550, 5.650), on our `/RESET` pad,
and pin 2 (RESET#) at (29.650, 5.650), on our GND pad. Pin 3 is right. No rotation can repair a mirrored pattern.

**Trigger and effect.** Every power-up, in both units. The chip's ground sits on `/RESET` and its output on board ground.
Current flows from +3V3 through R6 and R53 into the chip's ground pin and out of its output through the output transistor or its body diode:

- I ≈ (3.3 - 0.6) V / 10.33 kΩ = 0.26 mA, so `/RESET` ≤ about 0.6 V and `/EN` ≤ about 0.69 V.
- The module stays in reset below 0.25 × VDD = 0.825 V (ESP32-C6 Series Datasheet v1.6, p.65, Table 5-4).
- Result: no start, no USB, no programming.
- The output is then about 0.6 V below the chip's own ground; the absolute maximum is -0.3 V (SLVSES2J p.6, 7.1). At 0.26 mA damage is unlikely, but the limit is passed.

**Attempts to disprove it**

- A different variant? The "R" pinout (p.4 Fig. 6-3: 1 RESET, 2 GND, 3 VDD) would fit this layout. The ordered number has no R.
- A bottom-view drawing? No. p.4 says "Top View", and TI's land pattern agrees.
- An error in my method? The same script passes the three-pin parts U1 and Q1. A second script using only the raw files gives the same result; of 115 parts only U16 fails.
- The footprint contradicts itself: its pin-1 line (`.kicad_mod:60-67`, at x = +1.70) stands beside pad **"2"**, where TI's pin 1 really is.

**Hazard.** None found. With `/EN` low the module's outputs are inactive, and R15 and R21 (100 kΩ to GND) keep U13, U14 and U3 off. Harmless loss of function, but a shared defect: 2 of 2 units. Exposure starts at the first supervised power-up; a unit with this fault never reaches unattended use.

**Why the other checks miss it.** ERC, DRC and netlist parity are clean, because names and nets agree. In the assembler's placement picture the part covers all three lands and its
pin-1 mark meets our silkscreen mark. The orientation remark (`order/ORDER.md:28`) covers U1 and U3 only.

**Would the prototype test catch it in time?** Safely, but not in time. At the first supervised power-up TP33 (`/EN`, bottom, (24.0, 14.5)) reads below about 0.7 V instead of 3.3 V.
By then both units are paid for.

**Smallest correction (recommended; keeps part, 3.08 V threshold, delay and placement line)**

1. In the footprint put pad "1" at (+0.95, -1.05) and pad "2" at (-0.95, -1.05); update U16 on the board.
2. Move the `/RESET` stub (31.55, 4.10)-(31.55, 5.60) to x = 29.65. The `/RESET` track already passes above both pads at y = 4.10. The right-hand pad joins the GND pour.
3. Refill, then export Gerbers and placement file again.

Tried in `scratch/fix/`: DRC shows the same 136 library warnings as the original, 0 unconnected, 0 parity errors. The record's pins 1, 2, 3 then land on GND, `/RESET`, +3V3 within 0.05 mm at the unchanged 90°.
Normal use is unaffected. Worth adding to the remark: "U16: the single pin faces the USB edge; pin 1 is the right-hand pin of the pair facing the top edge."

**Second choice.** Order the R pinout and leave the layout alone. The orderable list (p.28-31) has TLV803EA29RDBZR but no A30R.
Its threshold is 2.93 V, below the module's 3.0 V minimum supply, so margin is lost. I did not check stock or the supplier's record.

**Rescue if boards already exist.** Fit an R-pinout part on the same lands. Or remove U16 **and** raise C48 from 10 nF to 1 µF: without a supervisor Espressif recommends 10 kΩ with 1 µF at EN
(module datasheet v1.4, p.40), and 10 nF gives only 0.1 ms. U16 is about 70 mm from the no-rework sensors.

### C1. J5 and the panel tail: slightly outside the connector maker's recommended FFC

| Item | Panel GDEY0213B74 (2021-03-17, p.7) | J5 KH-FPC0.5-H2.0SMT-24P-QCHF (8.01A0-C rev L) |
|---|---|---|
| Tail thickness | 0.30 ± 0.03 | 0.30 ± 0.02 |
| Contact finger width | 0.25 | 0.35 ± 0.03 |
| Exposed fingers / stiffener | 3.66 ± 0.3 / 6.0 ± 0.5 | ≥ 2.50 / ≥ 4.50 (met) |
| Width, pitch, count | 12.50 (general tolerance ± 0.2), 0.50, 24 | 12.50 ± 0.05, 0.50, 24 (met at nominal) |

**Anchor.** J5 pads 1-24 at x = 63.58, y = 22.50 to 11.00 (`hardware/pads.txt`).
**Effect.** In the worst case the tail is 0.01 mm outside the recommended thickness. The contact, taken as wide as its 0.15 mm solder tail, has 0.05 mm of side reserve on the finger (0.10 mm on the recommended one).
A short to the next finger needs a 0.30 mm shift, which the 12.55 mm opening does not allow. At worst one panel shows nothing or faulty lines; this is harmless and can be reseated.
**Check.** At first fit the lock must close with firm resistance and the tail must not slide out under a light pull; then show a full test pattern. If it is loose, reseat or replace the panel. No board change.

## 4. The planned batch of two

- As supplied: 2 of 2 units fail deterministically at A1. The three bare boards carry the same error.
- After the A1 correction I know of no footprint, polarity, rotation or land error in the batch.
- What remains is ordinary single-unit assembly risk at the leadless sensors. The X-ray in `ORDER.md` covers it, and JLCPCB says it X-rays QFN and LGA parts as a required step.
- One manual check is worth its effort: in the placement picture of the **corrected** files, U16's pin-1 dot must be on the right-hand pin and that pad must be GND. If not, stop production.

## 5. Checked and found right, part by part

"Record" = all supplier pads fall on our pads of the same number at the ordered position and rotation. Where a record names its pins (diodes, Q1 and the ICs), the names also agree with our nets.

| Ref | Part | Pinout and view | Lands, mask, paste against the maker | Record |
|---|---|---|---|---|
| U1 | TPD2E2U06QDCKRQ1 | SLLSEJ9E p.3, top: 1 IO1, 2 IO2, 3 GND | DCK0003A p.19: 0.95 × 0.40, 1.30, 2.20: exact | yes |
| U2 | TPS62932DRLR | SLUSEA4D p.3, top | DRL0008A p.49: 0.67 × 0.30, 1.48, 0.50: exact | yes |
| U3 | SGM2210-3.3XN5G/TR | rev A.1 p.3, top | p.14: 0.99 × 0.69, 2.59, 0.95: exact | yes |
| U4 | ESP32-C6-WROOM-1-N8 | v1.4 p.10-11, top; USB D- = IO12, D+ = IO13; all 20 firmware pins agree (`pins.h`) | p.44 Fig. 11-1: exact | yes |
| U5 | SHT45-AD1B-R2 | v7.3 p.17, transparent top view | p.16 Fig. 17: exact; no centre pad and no copper below, as demanded | yes |
| U6 | SCD41-D-R1 | v1.7 p.5 and p.24, top | Fig. 4: lands and mask exact; paste exact except pins 10 and 11 (section 7) | yes |
| U7 | SGP41-D-R4 | v1.0 p.7, p.18 | p.19 Fig. 18: lands exact; paste resized for 0.10 mm | yes |
| U8 | BMP581 | DS004-13 p.46, p.68 (top and bottom views agree) | p.69 Fig. 32: 0.325 × 0.30, window 2.30 × 2.30: exact | yes |
| U11 | ICS-43434 | DS-000069 v1.2 p.10, top | p.17 Fig. 13: exact; port hole 0.50, unplated | yes |
| U12 | VEML6031X00 | 80007 rev 1.4 p.12, top | 0.85 × 0.79, gaps 1.50 and 1.28, pitch 1.20: exact | yes |
| U13, U14 | TPS25200DRVR | SLVSCJ0F p.3, top | DRV0006A p.29: 0.45 × 0.30, 1.95, pad 1.0 × 1.6: exact | yes |
| U15 | TPS259474LRPWR | SLVSFC9C p.5, top | RPW0010A p.73-74: lands and stencil exact | yes |
| Q1 | SI1308EDL-T1-GE3 | 63399: 1 G, 2 S, 3 D | 0.648 × 0.559: exact | yes |
| D1 | 19-337/R6GHBHC-A01/2T | DSE-0002657 rev 4, printed p.9 | 0.55 × 0.40 and 0.70 × 0.50: exact | yes |
| D2-D5 | MBR0530T1G | p.4: pin 1 = cathode; polarity agrees with the panel's reference circuit (p.29) | 0.91 × 1.22: exact | yes |
| D6 | PMEG3020EP | cathode on +5V, anode on +3V3 | p.8 Fig. 15: land 2.1 × 1.4, paste 1.9 × 1.2, spacing 4.4: exact | yes |
| F1 | MF-FSMF010X-2 | no polarity | rev K p.2: 0.70 × 1.00, gap 1.00: exact | yes |
| L1 | XAL4020-222MEC | no polarity | Doc 806-4: 0.98 × 3.40, spacing 2.37: exact | yes |
| L2 | SWPA4030S470MT | no polarity | p.2: 1.10 × 3.70, gap 1.90: exact | yes |
| SW1, SW2 | SKRTLBE010 | p.2-3, from the mounting face: 1-3 common, 2 signal | lands exact; the 2.0 × 1.2 no-copper area is free on both layers | yes |
| J1 | TYPE-C-31-M-12 | rev A, component side, all 16 contacts | pads, pegs, slots, edge distance exact; shell rings 0.20 instead of 0.15 | yes |
| J5 | KH-FPC0.5-H2.0SMT-24P-QCHF | rev L: pin 1 at the "refer pin" mark | 0.25 × 1.30, anchors 1.60 × 2.80: exact | yes |
| J6 | HLK-LD2412 | V1.01 p.7-8, antenna side: pure rotation, not mirrored | rows 26.20 apart, offsets 1.69 and 2.96: exact; holes 1.1 | by hand |
| J6 | HLK-LD2410S | V1.2 p.5, front: OT2, RX, OT1, GND, 3V3 from top | row matches; supply is `/RADAR_3V3`, not 5 V | by hand |
| R, C | 87 parts | - | inside every maker range found (section 7) | yes |

**Panel tail, rebuilt from the installed side.** Display up, tail leaves on the right, one fold under the panel. The fold keeps the order in y.
Panel pin 1 comes to y = 31.20 - 8.15 - 0.50 = 22.55; J5 pin 1 is at 22.50. J5 opens to the right and has contacts on both sides, so the contact side after folding does not matter.
All 24 functions agree with the panel's table (p.8).

**Radar modules.** The LD2412 cannot be inserted turned by 180°: the rows have four and three pins. All J6 joints are soldered from the bottom, which carries no parts.

**Record details that are not errors.** Supplier pad names differ only in name for J1, J5, SW1, SW2 and U4. The U11 ring centre is a drawing artefact. U5's record has a centre pad that we rightly omit.

## 6. Leadless joints (section 10)

Stencil 0.10 mm, apertures read from the ordered `climasense-F_Paste.gtp`. Heights assume 50 % metal by volume and full release.

| Ref | Aperture (mm) | Area ratio | Solder against the maker | Below the part | Remaining risk |
|---|---|---|---|---|---|
| U4 | 28 × 1.50 × 0.90; 9 × 0.80 sq. | 2.8; 2.0 | about 50 µm at pins and pad, so the pad does not lift the pins | 12 tented vias in the webs between openings | low; centre pad is optional (p.40) |
| U5 | 4 × 0.50 × 0.30 | 0.94 | 50 µm; the maker asks for 50-75 µm stand-off | nothing | low |
| U6 | 18 × 1.25 × 0.55; 2 × 1.10 × 0.625; 4 × 1.80 sq. | ≥ 1.9 | 28-29 µm at pins and pad, balanced | relief area Ø 0.6 is free | low; X-ray |
| U7 | 6 × 0.605 × 0.455; pad 1.93 mm² | 1.33; 3.5 | pins equal 1:1 at 125 µm; pad 73 % of that, so pins stay in contact | nothing | low; X-ray |
| U8 | 10 × 0.325 × 0.30 | **0.78** (lowest) | about 37 µm including the wetted trace, 31 µm at 85 % release; ≥ 25 µm needed | nothing inside the pad ring; one 0.15 mm trace leaves each pad outward, symmetric | low to moderate; X-ray |
| U11 | 5 × 0.439 × 0.361; ring in 4 parts | 0.99; 0.92 | same volume as the maker's openings with a 75 µm stencil | covered tracks only | ring gaps of 0.34 mm must close by wetting; X-ray |
| U12 | 6 × 0.85 × 0.79 | 2.05 | 50 µm | covered tracks only | low |
| U13, U14 | 6 × 0.495 × 0.345; 2 × 1.0 × 0.7 | 1.07; 2.1 | pins 98 %, pad 80 % of TI's volume | no vias, no foreign tracks | low |
| U15 | as TI: corners 93 %, bars 82 % | ≥ 0.92 | TI's drawing is for 0.10 mm: identical | no vias on the top side | low |
| D1, F1, L1, L2 | 1:1 | ≥ 1.16 | about 50 µm | - | low |

- All area ratios exceed 0.66 (TI SLUA271C p.11). Lands cover the full nominal terminal.
- Mask webs are 0.143 mm or more (U15 corners lowest), against JLCPCB's 0.10 mm for green. Openings are at least 0.100 mm from foreign copper (rule 0.09 mm).
- No via lies in any pad or mask opening except at U4's optional centre pad, where the rings overlap the openings by 0.075 mm. Losing a little solder there is harmless.
- Copper at the two ends of the 0402 parts differs by a factor of at most 2.4. I see no tombstoning concern.
- Board flex: U11 is 4.7 mm and the nearest ceramic capacitor (C47) 4.3 mm from an allowed break-off tab. Cut the tabs, do not bend the board (SLUA271C p.9).

## 7. Datasheet findings: matches, departures, conflicts, gaps, rejected options

M match, D departure judged acceptable, X mismatch, K conflict between makers, G gap, R rejected option.

| | Part | Value and condition | Source | Board or order |
|---|---|---|---|---|
| X | U16 | pin 1 GND, 2 RESET, 3 VDD, top view | SLVSES2J p.4 Fig. 6-1, p.26 | pads 1 and 2 swapped: A1 |
| X | U16 | RESET pin -0.3 to 6.5 V, ±20 mA, absolute maximum | p.6, 7.1 | about -0.6 V in fault A1 |
| M | U16 | lands 1.3 × 0.6, 1.9, 2.1; mask ≤ 0.07 | p.43 | exact, 0.07 |
| D | U16, U1 | stencil example 0.125 mm | p.44; SLLSEJ9E p.20 | 0.10 mm, 80 % volume; fine for gull-wing leads |
| M | U2, U15 | stencil example 0.10 mm | SLUSEA4D p.50; SLVSFC9C p.74 | 0.10 mm |
| D | U13, U14 | stencil 0.125 mm, pad 88 %, vias optional | SLVSCJ0F p.29-30 | pins enlarged to 98 % volume; pad 87.5 %, no vias in the pad |
| K | U13, U14 | pad coverage "approximately 50 % to 70 %" | SLUA271C p.11 | the device drawing governs; 87.5 % at 0.10 mm equals 70 % at 0.125 mm |
| M | U13-U15 | keep vias and routing away from pin 1 | SLUA271C p.8 | nothing foreign on the top side below the parts |
| M | U4 | centre pad optional; too much paste lifts the module | v1.4 p.40 | 50 µm, equal to the pins |
| M | U4 | EN: 10 kΩ with 1 µF without a supervisor | v1.4 p.40 | 10 nF is right only while U16 works |
| K | U4, U6 | U4: 60-90 s above 217 °C, 30-70 s at peak; U6: < 60 s above 220 °C, < 30 s at peak, ≤ 245 °C | v1.4 p.46; SCD4x v1.7 p.26 Table 41 | the windows barely overlap; the sensor's limit must win, as `ORDER.md` says. No change |
| M | U4 | MSL 3, 168 h; one reflow | v1.4 p.46 | single-sided, one pass |
| M | U5 | no copper below, no centre pad, 50-75 µm stand-off | v7.3 p.16; SHTxx Handling v9 p.5 | met |
| D | U6 | paste 1.25 × 0.55 at all pins | v1.7 p.24 Fig. 4b | pins 10, 11: 1.10 × 0.625 moved 0.05 outward, equal area; gap to the relief area 0.27 instead of 0.17 |
| M | U6 | ramps < 3 and < 4 °C/s, no wash, no vapour phase, one reflow | v1.7 p.26 | `ORDER.md:28` says the same |
| K | U6, U7 | SGP: packing "preferably under vacuum"; SCD: do not evacuate | SGPxx Handling v1.2 p.2; SCD4x Handling v2.0 p.2 | order follows the SCD4x: right |
| D | U7 | stencil 125-150 µm | v1.0 p.19 | 100 µm with larger pin openings, same pin volume |
| M | U7 | ≤ 245 °C for ≤ 30 s, cooling < 4 °C/s | v1.0 p.19 | same in the order |
| M | U8 | solder ≥ 25 µm; sensor to board ≥ 50 µm; stencil ≥ 60 µm, no overprint | DS004-13 p.71; HS000 p.15, p.5 | 31-37 µm; at least 66 µm with the pad copper; 100 µm, 1:1 |
| M | U8 | ports 0.47 and 0.64 mm from the centre | DS004-13 p.68 Fig. 29 | the order's figures are right |
| M | U8 | INT may go to GND if its output stays disabled | DS004-13 p.46 | pin 7 on GND; the firmware writes only 0x36, 0x37 and 0x7E |
| M | U11 | hole ≥ 0.5 mm, larger than the 0.375 mm port | v1.2 p.17 | 0.50 unplated; also JLCPCB's minimum |
| D | U11 | openings 0.500 × 0.422, ring gaps 0.10; **no stencil thickness given** | v1.2 p.17 Fig. 14 | 75 % area, gaps 0.34 |
| R | U11 | Fig. 14 openings at 0.10 mm | - | a third more solder than with 75 µm |
| R | U12 | "VDD (pin 4)" | 80201 p.2 text | text error; its Fig. 2 and 80007 p.12 give pin 6 |
| M | D6 | separate paste size 1.9 × 1.2 | PMEG3020EP p.8 | exact |
| G | L1 | connect the high dv/dt side to the start (short) lead | Doc 806-4 | `/BUCK_SW` is on pad 1; how the reel lies is not documented. EMI only |
| D | J1 | shell rings 0.15; rear legs 1.10 and front legs 0.80 wide, all 1.01 long | HRO rev A | 0.20 (JLCPCB: 0.18 minimum, 0.25 recommended); see below |
| M | J5 | do not close the lock without a tail | 8.01A0-C, note 1 | the order says leave it as delivered |
| M | SW1, SW2 | 260 °C for ≤ 3 s, ≥ 230 °C for ≤ 40 s, no washing | Alps p.4 | JLCPCB peak 240 ± 5 °C; no washing ordered |
| D | SW1, SW2 | button tip 3.55 from the terminal end | Alps p.2 | real overhang 0.15 mm; the order says "up to 0.7", which is safe |
| M | C 0402 ±0.05 | a 0.36-0.44, b 0.49-0.57, c 0.51-0.59 | Samsung MLCC manual, 5-4 (C96446, PDF p.33) | 0.40, 0.53, 0.55 |
| M | C 0402 ±0.10 | 0.38-0.46, 0.50-0.58, 0.56-0.64 | same | 0.42, 0.54, 0.60 |
| M | C 0603 ±0.10 | 0.63-0.73, 0.71-0.81, 0.80-0.90 | same | 0.68, 0.76, 0.85 |
| M | C3 0603 ±0.20 | 0.67-0.77, 0.74-0.84, 0.95-1.05 | same | 0.72, 0.79, 1.00 |
| M | C 0805 ±0.15 | 0.81-0.91, 0.90-1.00, 1.30-1.40 | same | 0.86, 0.95, 1.35 |
| M, G | C42, C45-C47 | PA 0.90-1.20, PB 0.70-0.90, PC 0.90-1.20 (general C2012 table) | TDK C2012 PDF, 2022-02-03 | 0.98, 0.88, 1.20 (PC at the limit); no document found for the exact suffix KT0A0S |
| M | R34, R35, R38, R39, R44; R18 | 0402: 1.5, 0.5, 0.5, 0.6; 0603: 2.6, 0.8, 0.9, 0.8 | Yageo mounting V.10 p.4 | exact |
| M | R3, R4 | 1.60, 0.60, 0.50 (±0.2) | RESI PTFR V8, PDF p.3 | exact |
| M | R19, R45, R46 | 0805: 1.00, 0.95, 1.45, 2.90 | Vishay 20043 p.9 | exact |
| G | other 0402 R | **no land drawing** in the UNI-ROYAL datasheet; terminal 0.25 ± 0.10 | V.3, 2019-02-12 | 0.45 × 0.50 at ±0.475 covers the nominal terminal, 0.20 toe |
| D | J6 | either 5 V or 3.3 V supply | LD2412 V1.01 p.8 | 5 V used, 3V3 pin open: allowed |

**J1 shell legs.** The legs end 0.59 mm inside the 1.6 mm board, so no fillet can form on the bottom. The paste gives 0.14 to 0.15 mm³ of solder for about 1.0 to 1.2 mm³ of free slot:
14 % (front) and 13 % (rear), roughly a 0.25 mm deep ring round each leg. That is about 2.5 mm² for four legs, or some 60 N at an assumed 25 MPa. HRO gives at most 2.0 kgf (20 N) to remove a plug,
and the slot walls and pegs take the sideways load. I agree with the order's choice to accept it. Its check that solder wets leg and land on all four is the useful one.

## 8. Board and fabrication checks

- Gerbers and drills match the board file: 9 layers and 2 drill files exported again, no differing line apart from dates.
- DRC with schematic parity (scratch copy): 0 unconnected, 0 parity errors, 136 library-copy warnings. ERC: 0. Courtyard and mask-bridge rules are active as errors, with no exclusions.
- The mask openings agree with the list in `ORDER.md:24`. Every placed SMD pad has paste; no unplaced part has any.
- Courtyards touch but never overlap. Pads of different parts are at least 0.35 mm apart.
- Silkscreen pin-1 marks: right everywhere except U16, where the mark contradicts the pad number.
- The order's orientation text for U1 and U3 is right.
- The tab zones in the order allow at least one tab of 5 mm or more per zone. J1 slots (0.6 × 1.7, 0.6 × 1.4), the 0.50 hole and the milled slots meet JLCPCB's limits.

**Outside my area, not assessed:** U14 (3.3 V for the LD2410S) is enabled by `/SENS_EN` together with the sensor regulator U3, not by `/RADAR_EN` (`hardware/nets.csv:247-248`). The power reviewer may want to confirm this is intended.

## 9. Could not check, and sources

**Gaps in evidence (not defects)**

- JLCPCB's live placement picture, its centre convention and whether the supplied records are still current. Its placement accuracy is not stated on the page I captured.
- InvenSense AN-100, AN-1003 and AN-1068: all sites refused or no longer hold them. For AN-100 I saw search excerpts only (about 75 µm stencil, force below 1 kg). ST AN4211 supports the range (75-100 µm). The U11 volume comparison rests on this.
- A UNI-ROYAL land drawing, a TDK document for the exact suffix, and the 2023 edition of the SGPxx handling guide (I used v1.2, 2020).
- Everlight, HRO, Kinghelm, Alps, Sunlord, SG Micro and Nexperia documents are distributor copies; newer revisions may exist.
- LD2410S: the distance of the pin row from the module edge is not dimensioned. I scaled it (1.54 mm); it affects only the outline.
- No board exists, so there are no measurements of solder height, seal or fit.

**Sources**

| Part | Document, revision | URL |
|---|---|---|
| U16 | TI SLVSES2J | ti.com/lit/ds/symlink/tlv803e.pdf |
| U1 | TI SLLSEJ9E | ti.com/lit/ds/symlink/tpd2e2u06-q1.pdf |
| U2 | TI SLUSEA4D | ti.com/lit/ds/symlink/tps62932.pdf |
| U13, U14 | TI SLVSCJ0F | ti.com/lit/ds/symlink/tps25200.pdf |
| U15 | TI SLVSFC9C | ti.com/lit/ds/symlink/tps25947.pdf |
| QFN, SON | TI SLUA271C (second document) | ti.com/lit/an/slua271c/slua271c.pdf |
| U3 | SGM2210 rev A.1, Dec 2021 | datasheet.lcsc.com/datasheet/pdf/d589a34f01b8bb9352bea60f52593223.pdf?productCode=C5151474 |
| U4 | module datasheet v1.4; ESP32-C6 Series v1.6 | espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf; .../esp32-c6_datasheet_en.pdf |
| U5 | SHT4x v7.3; SHTxx Handling v9 | sensirion.com/resource/datasheet/sht4x; sensirion.com/media/documents/6D95AA80/6840311F/HT_Handling_Instructions_SHTxx.pdf |
| U6 | SCD4x v1.7; Handling v2.0 | sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf; .../170361AA/67AB03AA/Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf |
| U7 | SGP41 v1.0; SGPxx Handling v1.2 | sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf; .../D9292B2F/6164519A/Sensirion_Gas_Sensors_SGPxx_Handling_and_Assembly_Instructions_1.pdf |
| U8 | BST-BMP581-DS004-13; BST-BMP5xy-HS000-00 | bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf; .../handling_soldering_mounting_instructions/bst-bmp5xy-hs000.pdf |
| U11 | DS-000069 v1.2; ST AN4211 | cdn.sparkfun.com/assets/a/9/c/9/1/DS-000069-ICS-43434-v1.2.pdf; st.com/resource/en/application_note/an4211-guidelines-for-soldering-mems-microphones-stmicroelectronics.pdf |
| U12 | Vishay 80007 rev 1.4; 80201 | vishay.com/docs/80007/veml6031x00.pdf; vishay.com/docs/80201/designingveml6031x00.pdf |
| Q1; R19, R45, R46 | Vishay 63399 rev C; 20043 | vishay.com/docs/63399/si1308edl.pdf; vishay.com/docs/20043/crcwhpe3.pdf |
| D1 | Everlight DSE-0002657 rev 4 | datasheet.chipsmall.com/19-337-R6GHBHC-A01-2T/196125.pdf |
| D2-D5; D6 | onsemi MBR0530T1-D; Nexperia PMEG3020EP, 2023-01-01 | onsemi.com/pdf/datasheet/mbr0530t1-d.pdf; lcsc.com/datasheet/C513108.pdf |
| F1; L1; L2 | Bourns MF-FSMF rev K; Coilcraft Doc 806, 02/25/26; Sunlord SWPA, 2019-04-01 | bourns.com/docs/Product-Datasheets/mffsmf.pdf; coilcraft.com (xal4000.pdf); atta.szlcsc.com/upload/public/pdf/source/20260722/2E1AF3DDC73E718387934E6B7AB7AF01.pdf |
| J1; J5; SW1, SW2 | HRO rev A, 2020-12-08; Kinghelm 8.01A0-C rev L; Alps web print 2018-12-04 | lcsc.com/datasheet/C165948.pdf; C3249999.pdf; C127481.pdf |
| J6 | HLK-LD2412 V1.01; HLK-LD2410S V1.2 | linked from openelab.io (Google Drive 1Cyo6qLncQhKfhwuvFvEXnBl8ixf0N6sT); elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf |
| R, C | Samsung; TDK; Yageo V.10; RESI V8; UNI-ROYAL V.3 | lcsc.com/datasheet/C96446.pdf; docs.rs-online.com/fdfe/A700000008627207.pdf; yageogroup.com (yageo_PYu-R_Mount_10_19050818_343.pdf); lcsc.com/datasheet/C478872.pdf; C25905.pdf |
| Fabrication | JLCPCB capability pages, read 2026-12-24 | jlcpcb.com/capabilities/pcb-capabilities; /capabilities/pcb-assembly-capabilities |
| Footprints | JLCEDA/EasyEDA Official Library records | `supplier-footprints/C*.json` (supplied) |

Evidence in this folder: `scratch/tools/rederive3.py` and `rederive_all.py` (pin check), `scratch/fix/` (tried correction), `scratch/out/tlv803e_p4.png` and `tlv803e_p43.png` (TI drawings).
