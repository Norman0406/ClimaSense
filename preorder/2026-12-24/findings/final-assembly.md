# Blind review: placement, soldering, mechanics, order files, case

Candidate `e8367a7a`, reviewed 25 December 2026. Frame: x from the U4 end, y down from the top edge, mm (KiCad = x+100, y+60).

**Result: A 0, B 0, C 2.** Neither C finding needs a board, Gerber, BOM or placement change; both are order-text corrections.
Everything I could reconstruct in my area (every placement, land, polarity, mask, paste, drill, slot and radar/panel mating) agrees with
the makers' documents or with a stated reason. Gaps are in section 7.

## 1. What was reviewed

- **Intended use.** Indoor sensor, USB powered, wall or desk. Two assembled prototypes out of five boards, powered first under supervision;
  unattended use only after a later release. So an assembly defect is exposed first on the bench, on at most two units.
- **Placed parts.** 115 per board, all on the top side: U1 to U8 and U11 to U16, D1 to D6, Q1, L1, L2, F1, J1, J5, SW1, SW2, and the resistors and
  capacitors. BOM and CPL hold the same 115 references.
- **Not placed by the supplier.** J6 (owner fits HLK-LD2412 or HLK-LD2410S, one at most), H1 to H4, FH1, FH2, the test pads and two drawing helpers.
- **Modes that matter here.** Three J6 options (empty, LD2412 on pins 1 to 7, LD2410S on pins 8 to 12); the panel tail in J5; one reflow pass;
  rails cut off by the owner.
- **Unrepairable after reflow by the order's own rule.** U6, U7, U8, U11. A fault there costs that sensor function on that unit. I found no route from
  these to a safety hazard.

## 2. Findings

### C1. The order PDF puts the SCD41 keep-out in the wrong place

- **Anchor.** `order/climasense-2.0-order-notes.pdf`, page 2, table row U6: "The round 0.60 mm area in the middle pad stays free of solder and flux."
- **Source.** Sensirion SCD4x datasheet v1.7 (April 2025), page 24, section 4.2, Figures 3 and 4b:
  https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf. The Ø 0.6 area lies 2.94 / 2.94 mm from the
  package centre, around the Ø 0.25 thermal relief hole. "In any case, the keep-free area ... must be respected."
- **Calculation.** U6 is at (109.0, 7.5), KiCad -90°. The top-view offset (+2.94, +2.94) becomes (-2.94, +2.94), so the hole is at **(106.06, 10.44)**.
  The middle pad ends at x 106.6 / y 9.9 (4.8 mm square). The area is therefore outside the middle pad, in the corner between pins 10 and 11.
- **What is right.** The paste layer respects the true area: the nearest paste edge is 0.574 mm from the hole centre (0.30 mm needed). The same
  row's sentence about pins 10 and 11 describes the shifted openings correctly, but not why they are shifted.
- **Trigger and effect.** An assembler who follows the text checks the middle pad, may ask a needless question or change that opening, and is not told
  about the place that matters. Solder or flux at the relief hole could affect CO2 accuracy on that unit.
- **Evidence against harm.** The PDF orders the U6 openings exactly as drawn and forbids added flux and rework. The files alone give the right result.
- **Exposure.** Both assembled units (shared text). Loss of function only. U6 may not be reworked. X-ray would show stray solder, not flux; a CO2
  comparison on the bench shows a gross fault, after the fact.
- **Smallest correction.** Replace the sentence: "Keep the round 0.60 mm area under the sensor's relief hole, in the corner between pins 10 and 11
  (2.94 mm from the centre in both directions, outside the middle pad), free of solder and flux. That is why these two openings are shifted."

### C2. The serial number setting leaves "Unique Number" open

- **Anchor.** `order/ORDER.md`, row "Mark on PCB"; placeholder on the back silkscreen, solid 10.0 x 2.0 mm at x 8.2 to 18.2, y 3.0 to 5.0.
- **Source.** JLCPCB, "How to mark on PCB?", last updated 22 May 2026: https://jlcpcb.com/help/article/How-to-mark-on-PCB. The serial has three elements:
  prefix, a randomly generated unique number, and the incrementing number. "Please select the 'Remove' option if you do not need it." All characters
  go into one row of the 2 x 10 mm area; more characters make the font smaller, "which may result in vague and unidentifiable text".
- **Trigger and effect.** The row gives prefix, digits and start value, but not this third element. If it stays on, the mark is longer and smaller than intended.
- **Evidence against.** Cosmetic only. The production file is confirmed before manufacture and shows the mark layer.
- **Exposure.** All five boards, no functional effect.
- **Smallest correction.** Add "unique number: remove" to the row. Do not rely on consecutive numbers: the same page says they are not guaranteed.
- The placeholder itself is right: 2 x 10 mm is exactly what JLCPCB asks for number-only printing. No via, back track or mask opening lies under it.

## 3. Checked and found right

### 3.1 Order files, read independently

- I regenerated Gerbers and drills from the `.kicad_pcb`: all 11 files match `fab/gerbers/` apart from dates and attributes. `analyze_gerbers` reports a complete,
  aligned set with no findings. I also read them with my own parser.
- **Outline:** closed, 127 x 34 mm, with two inner slots (x 100 to 101.5; y 3 to 14.5 and 19.5 to 31), the L-shaped cut and the cut at y 25.5 to 27.
- **Drills:** metric. Plated: 270 vias 0.3 mm, 12 x 1.1 mm (J6), four slots 0.6 mm wide (J1). Unplated: 1 x 0.5 (U11), 2 x 0.6 (J1), 2 x 2.2, 4 x 3.2 mm.
- Mask is negative, back paste is empty, nothing is mirrored or missing. Back text is correctly mirrored.
- DRC with schematic parity and refilled zones: 0 errors, 0 unconnected, 0 parity. The 136 warnings are all library differences (descriptions removed from the footprints).
- `ORDER.md`, both remarks and the PDF agree with the files: layers, size, ENIG, 0.10 mm stencil, tab ranges, the unplated U11 hole, J6 empty, 115 placements.

### 3.2 Placement reconstruction

Each part was rebuilt from its record in `supplier-footprints/`, the CPL position and rotation, then compared with the board pads by pin number.

- All 115 match in pin position, rotation and side. The largest offsets (D6 0.24, J1 0.20, U15 corner pads 0.20, U3 0.19, U1 0.15 mm) come from different land lengths, not position.
- U1 at 90 and U3 at 180 give the orientation drawn in the PDF. Placing them by drawing is a sound safeguard.
- Diodes: D2 to D5 (MBR0530) and D6 (PMEG3020EP) have pin 1 = cathode. The nets fit: D5 +5V to GND, D6 cathode +5V and anode +3V3, D2 to D4 as boost and negative pump.

### 3.3 JLCPCB limits

Source: https://jlcpcb.com/capabilities/Capabilities, https://jlcpcb.com/capabilities/pcb-assembly-capabilities and
https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order.

| Item | Board | JLCPCB limit |
|---|---|---|
| Mask bridge, green | 0.15 mm minimum | 0.10 mm |
| Copper to routed edge or slot | 0.30 mm minimum (slot near C9), SW pads 0.40 | 0.20 mm |
| Unplated hole to copper | 0.25 mm (FH1, FH2) | 0.20 mm |
| Plated slot, width and length/width | 0.6 mm, 2.3 or more | 0.5 mm, 2 |
| Unplated slot width | 1.5 mm | 1.0 mm |
| Ring at J1 slots | 0.20 mm | 0.18 mm absolute minimum, 0.25 recommended; the PDF asks to keep them |
| Mouse-bite tab / hole | 6 mm range at 103 to 109 / 0.60 mm | 5 mm / 0.5 to 0.8 mm |
| Panel size | 34 mm board, rails "as wide as you need" | 70 x 70 mm minimum: correctly handled in the PDF |
| Profile | U6, U7 at most 245 °C | Standard PCBA 240 ± 5 °C. Economic (255 ± 5) would not do; Standard is ordered |
| Silkscreen to mask opening | no case below 0.12 mm | supplier clips silkscreen |

### 3.4 Soldering yield

- **Pad balance.** For every two-terminal part I measured the copper leaving each pad 0.12 mm outside it, the own copper within 1 mm and the nearest via.
  No 0402 has a solid pour on one side only. Worst 0402 ratios: R40 0.59 against 0.20 mm, C30 0.77 against 0.28, R20 0.57 against 0.22, C34 1.06 against 0.46.
  Worst 0603: C21 and C23, 0.59 against 0.20. L1 is 1.6 against 0.48, on a heavy 4 x 4 mm part. These are ordinary values for spoke-connected pads. No tombstoning finding.
- **Vias.** None in a soldered pad except U4's ground vias between its nine thermal pads (hole edge 0.075 mm from the opening, same net, uncritical).
  The next nearest are at C5 (0.225 mm), C37 (0.232) and U3 (0.25), all tented. 17 back test pads contain a via, open on the back and tented on top: cosmetic.
- **Stencil 0.10 mm.** Smallest area ratios: U8 0.78, U15 and U11 0.92, U5 0.94, J5 1.05. All are above the usual 0.66.
- **Finish.** ENIG suits the leadless sensors and 0.5 mm pitch parts.
- **Washing, coating, packing, X-ray.** The PDF's bans agree with the sensor and switch makers. The bans on pink or blue polyethylene bags and on tape are Sensirion's own rules.

### 3.5 Mechanics and depanelling

- **Tabs.** All ceramic capacitors lie 3 mm or more from every permitted tab range. C45 and C47 are 1.5 mm from the bottom edge but parallel to it, 3.5 mm from the nearest range.
  I treat them as standard terminations: TDK's catalogue shows no soft termination for this series. Even a cracked, shorted part would not short VBUS: C45 and C47 are in series, with R45 and R46 (nets
  `/USB_DAMP`, `/DAMP_PAIR`), and C42 and C46 are in series too (`/IN_PAIR`). The rails are cut off, not snapped. The mandatory tab at 103 to 109 is 3.6 mm or more from U11 and about 8 mm from U8.
- **Copper at the tabs.** Tracks run 0.7 mm inside the edge (MIC_SCK at y 33.2 on the back crosses the mandatory tab). With holes at most 0.40 mm inside, 0.30 mm remains nominally, about 0.16 mm at worst tolerance.
  The PDF states both numbers. A cut into the board there would lose the microphone only.
- **Overhang.** J1 0.5 mm, buttons up to 0.7 mm: outside the tab ranges and inside a 1.6 to 2 mm routed gap.
- **Holes.** H1 and H2 have 1.9 mm of clear board round the hole. H3 has a GND track 0.30 mm and I2C tracks 0.35 mm from the hole edge, so it is not fit for a metal screw head.
  The case uses 3.0 mm plastic posts in H3 and H4 (`back-shell.step`), so this is not a defect.

### 3.6 Case, own collision check

`gen_case.py` was not supplied. I converted the front shell, back shell and bracket to a 0.1 mm voxel model and tested 119 part boxes (all of `DIMENSIONS.md`, low parts at 1.45 mm).

- **No collision** of any part with any shell or the bracket. Closest: C10, R22, U12 within 0.2 mm of the front shell; J1, SW1, SW2 within 0.3 mm of the bracket deck.
- The assumed 1.45 mm covers the real maxima: 0805 capacitors 1.45, SOD-123 1.35, SOT-23-5 1.25, SOD128 and SC-70 1.1, U11 0.98 mm.
- Back-shell posts match H3 and H4, bracket pins match FH1 and FH2. No shell or post touches a component or test pad.
- LED duct over D1, button tongues opposite SW1 and SW2, microphone port and the J1 opening are at the right places.
- J1 opening: about 12.9 mm wide, z -1.6 to 5.6. With the socket centre near z 1.7, a very tall plug housing (about 6.5 mm) has almost no room at the bottom. A new print absorbs this: try the intended cable, no order action.

## 4. Datasheet comparison

| Part | Maker data | Board or order | Verdict |
|---|---|---|---|
| U1 TPD2E2U06-Q1 DCK | TI SLLSEJ9E p3 and DCK0003A 4220745/F: lands 0.4 x 0.95, 2.2 apart; IO1, IO2, GND | same | match |
| U2 TPS62932 DRL | TI DRL0008A 4224486/G: 0.67 x 0.3, 1.48 apart, 0.5 pitch, 0.1 mm stencil | same | match |
| U3 SGM2210-3.3 XN5 | SG Micro p2 and p14: IN, GND, EN, NC, OUT; lands 0.69 x 0.99, 2.59 apart | same | match |
| U4 ESP32-C6-WROOM-1 | Espressif v1.4 p44 Fig. 11-1: 28 pads 1.5 x 0.9, 17.5 apart, 9 thermal pads 0.8 at 12.29 / 7.495 | same | match |
| U4 profile | p46: single reflow; peak 235 to 250 °C; 60 to 90 s above 217 °C in the figure, soldering time > 30 s; MSL 3, 168 h | one pass, at most 245 °C, < 60 s above 220 °C (U6) | compatible but narrow: about 60 s above 217 °C. U6's limit governs |
| U5 SHT45 | SHT4x v7.3 p16 Fig. 17: lands 0.5 x 0.3; no copper under the sensor except its pins; no die pad | copper under body 0.36 mm², exactly the pads; back copper 0 | match |
| U6 SCD41 | v1.7 p24 Fig. 3 and 4: lands 1.5 x 0.8 and 4.8 square, mask +0.1, paste 1.25 x 0.55 and four of 1.8 | same, except paste at pins 10 and 11 (1.10 x 0.625, same area, moved away from the relief hole) | justified departure |
| U6 keep-out | p24: Ø 0.6 at 2.94 / 2.94 | layers right, PDF text wrong | **C1** |
| U6 profile | section 4.5: 245 °C at most 30 s, < 60 s above 220 °C, < 3 °C/s up, < 4 °C/s down, no vapour phase, no wash | PDF page 2 the same | match |
| U7 SGP41 | v1.0 p18 Fig. 18: lands; stencil 125 to 150 µm; 245 °C at most 30 s | openings 125 % at 100 µm = volume of a 125 µm stencil; stays inside the mask | justified departure |
| U7 handling | Sensirion SGPxx handling instructions p2 and p3: nozzle opening > 2 mm, centre 1.5 mm untouched, 4 N, no wash | PDF the same | match. The maker prefers vacuum bags for loose sensors; "no vacuum" for boards with a microphone and pressure sensor is right |
| U8 BMP581 | DS004-13 Fig. 29 to 32, section 8.4.2: lands 0.325 x 0.30, 25 µm solder; HS000: no overprint, 50 µm body gap, 5 N, low acceleration | lands same; mask opening 2.30 against 2.2 mm, about 0.225 mm of trace exposed per pad | match, small harmless departure |
| U11 ICS-43434 | DS-000069 v1.2 Fig. 13 to 15: land and 0.5 mm unplated port | same | match |
| U11 paste | Fig. 14 (suggested): ring gaps about 0.10 mm | gaps 0.34 mm, 75 % of the area at 0.10 mm | departure, see section 5 |
| U12 VEML6031X00 | Doc 80007 Rev 1.4 p12: land and pins; MSL 2a, 4 weeks | same | match |
| U13, U14 TPS25200 DRV | TI DRV0006A 4222173/D: 0.45 x 0.3, 1.95 apart; pad 1.0 x 1.6; paste two of 1.0 x 0.7 (88 %, 0.125 mm stencil); vias optional | same openings at 0.10 mm; no via in the pad | match |
| U15 TPS259474L RPW | TI RPW0010A 4225183/A: L-shaped corner lands, two of 0.3 x 2.4; split paste, 0.100 mm stencil | same | match |
| U16 TLV803EA30DBZR | TI: no pinout letter means pin 1 = GND, 2 = RESET, 3 = VDD | same | match. The R and V variants would be wrong; "no substitutions" is needed |
| Q1 SI1308EDL | Vishay AN813: 1 gate, 2 source, 3 drain | GDR, RESE, SW | match |
| D1 Everlight 19-337 | Rev. 4 (DSE-0002657) p9: 1 blue, 2 red, 3 green cathodes, 4 to 6 anodes; land | same at -90° | match |
| D1 use | p12: 260 °C at most 10 s, at most two reflows, no repair after soldering | one pass, 245 °C | met |
| D2 to D5 MBR0530 | onsemi case 425: lands 0.91 x 1.22, 3.27 apart; pin 1 cathode; height 1.35 | same | match |
| D6 PMEG3020EP | Nexperia Fig. 14 and 15: SOD128, 1.4 x 2.1, 4.4 apart | same | match |
| L1 XAL4020-222 | Coilcraft 806-4: 0.98 x 3.4, 2.37 apart; height 2.1 | same | match |
| L2 SWPA4030S | Sunlord SWPA p2: 1.9 gap, 1.1 x 3.7; height 3.0 max | same | match |
| F1 MF-FSMF010X | Bourns p2: 0.70 x 1.00, 1.00 gap; reflow only, hand soldering not recommended | same | match |
| SW1, SW2 SKRTLBE010 | Alps SKRT catalogue, drawing 2: land, 2.0 x 1.2 mm area without copper | same; copper in that area 0 | match. The supplier record is drawn for SKRTLAE010 (with bosses); the ordered SKRTLBE010 has none, so no holes is right |
| SW1, SW2 profile | KRT-701 p4: at most 40 s above 230 °C, 260 °C 3 s; paste 0.10 to 0.15 mm; no solvent cleaning | 0.10 mm, no washing; the 40 s is not in the PDF | gap without finding: U6's < 60 s above 220 °C and 245 °C peak already bring it near 40 s |
| J1 TYPE-C-31-M-12 | HRO drawing Rev A: pads, pegs, slots 8.65 apart, edge 5.79; 260 °C 10 s; legs 1.01 mm | same; legs end inside the 1.6 mm board, 0.5 mm overhang | match. Slots only partly filled; the PDF asks for inspection of all four legs |
| J5 KH-FPC0.5-H2.0 | Kinghelm 8.01A0-C Rev L: 0.25 x 1.30, anchors 1.60 x 2.80; do not close without FPC; 20 cycles | same; "leave as delivered" | match |
| Panel tail | GDEY0213B74 specification p7: pitch 0.5, thickness 0.30 ± 0.03, width 12.5, tail 14.3 | folded once, contact 1 at y 22.55 against J5 pin 1 at 22.50, contact 24 at 11.05 against 11.00; loop to x about 75.4, 76 allowed | right order and side |
| J6, LD2412 | Hi-Link manual V1.01 p7 and p8: 11 x 28 mm, rows 26.20 apart, 2.54 pitch, 1.69 margin; TX RX GND 3V3 / OUT GND 5V | pins 1 to 7 at the same places with the antenna side up | match |
| J6, LD2410S | Hi-Link manual V1.04 p4 and p13: 20 x 20 mm, 2.54 pitch, first hole 1.62 from the edge; 3V3, GND, OT1 = TX, RX, OT2 | pins 8 to 12 the same, antenna side up | match |
| C42, C45 to C47 | TDK C series catalogue, May 2025, p3: C2012 is 1.25 ± 0.20 high, layers Cu / Ni / Sn, no soft termination shown | at most 1.45 | match in size; the suffix `T0A0S` is not explained in the catalogue |

Maker documents not named in section 2: ti.com/lit/ds/symlink (tps62932, tps25200, tps25947, tlv803e, tpd2e2u06-q1), espressif.com, vishay.com/docs/80007 and /63399, bosch-sensortec.com
(bst-bmp581-ds004, bst-bmp5xy-hs000), sensirion.com (SGP41, SHT4x, SGPxx handling), onsemi.com (mbr0530t1-d), bourns.com (mffsmf), tech.alpsalpine.com (SKRTLBE010, SKRT),
d.hlktech.net (LD2412 V1.01), r0.hlktech.com (LD2410S V1.04). Copies hosted by distributors: HRO, Kinghelm, SG Micro, Nexperia, Samsung, TDK, Sunlord (LCSC), ICS-43434 (SparkFun), Everlight (Octopart).

## 5. Concerns tested and rejected

- **U11 sound ring not closing.** The four paste arcs are 0.34 mm apart instead of 0.10 mm. The copper ring and the package ring are continuous, so solder can wet across, and less paste protects the port.
  The PDF makes "ring closed all round" the X-ray criterion on both boards. A failed ring would cost sound level accuracy on one unit. Nothing smaller helps before the first build.
- **U4 and U6 profiles exclude each other.** They do not; see the table.
- **U15 or U2 mask bridges.** 0.15 mm against 0.10 mm possible, and the PDF asks to keep them.
- **U8 trace exposed in the common mask opening.** The maker also draws a common opening; the difference is 0.05 mm per side.
- **Radar behind the front.** The LD2412 manual gives half-wave spacing (6.2 mm) and thickness as ideal values. The 0.9 mm front is thin; I estimate about 0.5 dB loss each way
  (assumed permittivity 2.8). A new print could change it.
- **Board thickness 1.44 to 1.76 mm.** +0.16 mm stays inside the case's 0.2 mm hook play. The J1 and J5 joints do not depend on it.

## 6. Inherited hints

- `AGENTS.md` and `CLAUDE.md` were loaded automatically: workflow rules only, no engineering conclusion. I did not open `PROJECT.md`.
- `CONTEXT.md` mentions an earlier board revision. The order PDF marks several features as intentional. I checked these against maker documents instead of accepting them.
- The automatic skill and agent lists mention a pre-order check and a second reviewer model. No finding of theirs was visible.

## 7. Not checked, and missing evidence

- **One file outside `scratch/` was written by a tool I ran:** `hardware/climasense.kicad_prl`, KiCad's local view settings, dated 25 December 01:53. My first file listing did not show it, so it is
  probably new; I left it in place. It holds no design data. All other files in `hardware/` keep their original date. A folder `analysis/` made by `analyze_gerbers` is now in `scratch/`.
- `gen_fab.py`, `check_fab.py`, `audit_pcb.py` and `gen_case.py` are not in the folder. I used my own equivalents, so their own pass results are unconfirmed.
- The voxel check has 0.1 mm resolution and nominal sizes. It does not cover print sag, the panel's real position or the cable.
- U6 nozzle limits (4.4 mm, 5 N) agree with a search extract of Sensirion's SCD4x handling instructions; I did not open that document. The SHT4x handling instructions were not read either.
- InvenSense notes AN-1003 and AN-1068 (microphone mounting and stencil) could not be downloaded. The U11 paste assessment rests on the datasheet alone.
- D1 was checked against Everlight Rev. 4 (2013); Rev. 6 (2016) could not be downloaded.
- JLCPCB's live part library, stock and DFM result were not queried. No upload was made.
- No measurements exist, as this revision has not been built. Solder results, warpage and sensor accuracy after reflow are open until the prototypes.
- Circuit function, firmware, radio performance and power margins belong to other areas and were not assessed.
