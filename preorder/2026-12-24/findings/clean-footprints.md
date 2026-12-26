# Review result: footprints, pinouts, placement and joints

Date: 2026-12-24. Area: D6, U16, Q1, U1, U2, U3, U13, U14, D1 to D5, J1, and every hole of the board.

## 1. Result

- **All 14 parts are right as built and as ordered.** Pin functions, nets, lands, polarity and pin 1 agree with the makers' drawings.
  Placed from the placement file with the supplier's own drawings, all 68 terminals of these parts land on the right land.
- **The vias and holes are right as built and as ordered.** No hole lies in a soldered land, mask opening or paste opening, except the
  four shell slots of J1, where that is intended. Twelve vias under the module U4 have no reserve against tolerances, with harmless effect.
- **Findings: 0 of priority A, 2 of priority B, 1 of priority C.** None needs a change of the board or of the order files.

| No. | Priority | Finding | Smallest useful action |
|---|---|---|---|
| 1 | B | 12 vias between the thermal lands of U4 are only 0.075 mm from the solder | When confirming the production file, look that the mask still covers them |
| 2 | B | The four shell legs of J1 get only about 13 to 14 % solder fill | Have JLCPCB confirm the four stencil openings; look at all four legs before a cable is plugged in for the first time |
| 3 | C | The pin numbers of D1 follow an old datasheet revision | One note in the library; do not renumber |

Section 8 lists five short checks for the time between order and first power, with the reason for each.

## 2. Basis

- **Files used:** `CONTEXT.md`, `order/ORDER.md`, everything in `fab/`, the board file, rules, libraries, `pads.txt`, `nets.csv` and `parts.csv`
  in `hardware/`, and `supplier-footprints/`. "Order files" below means the Gerber, drill, BOM and placement files in `fab/`.
- **Positions** are in millimetres in the board file's own coordinates: x to the right, y down. The left edge is x = 100, the top edge (buttons) y = 60,
  the bottom edge (USB) y = 94. The order files use the same x and the negative of y. `pads.txt` uses x − 100 and y − 60.
- **Inherited hints:** none about faults. `order/ORDER.md` line 24 names the mask expansion of each part. Line 28 names the orientation of U1 and U3, the
  shorter contact lands of J1 and the accepted partial fill of its shell slots. I measured all of these myself before relying on them; they agree.
- **Missing inputs:** none that I needed. Gaps in evidence are in section 11.
- The supplier records carry a licence text that asks any AI tool to show a notice. I treated it as file content.
- No supplied file was changed.

## 3. Intended operation of these parts

- **Startup:** 5 V enters at J1 (/VBUS), passes the input switch U15 and becomes +5V. U15 releases the buck converter U2 over /BUCK_EN.
  U2 makes +3V3 (3.307 V from R3 470 Ω and R4 150 Ω at 0.8 V reference) for the module U4.
  U16 holds /RESET low until +3V3 has passed 3.08 V ± 2 % and releases it about 200 ms later.
- **Switched supplies:** U3 makes +3V3_SENS and U14 switches /RADAR_3V3, both under /SENS_EN. U13 switches /RADAR_5V under /RADAR_EN.
  R21 and R15 (100 kΩ to GND) keep both signals low until the firmware drives them.
- **Recovery:** if +3V3 dips, U16 resets the module again. When the input collapses faster than +3V3, D6 conducts from +3V3 to +5V.
  In normal use D6 blocks about 1.7 V. D5 conducts only if +5V goes below GND.
- **Panel supply:** Q1, L2 and D2 make the positive voltage /EPD_VGH. C26, D3 and D4 make the negative voltage /EPD_VGL.
- **Light and data:** D1 has its three anodes on +3V3. U1 clamps discharges on the two USB data lines.
- **Exposure begins** for solder joints and polarity at the first supervised power-up on the bench, for the strength of J1 at the first plug-in.
  Unattended use comes only after a separate release (`CONTEXT.md` lines 16 and 17).

## 4. Findings

### Finding 1 (B): twelve vias under U4 have no reserve against losing solder

- **Where:** U4 pad 29 (GND). Twelve vias, hole 0.30 mm, pad 0.60 mm, lie in the gaps between the nine 0.8 × 0.8 mm lands, x 112.26 to 114.76, y 77.255 to 79.755.
  `hardware/climasense.kicad_pcb` lines 33036, 33076, 33212, 33356, 33404, 33412, 33516, 33580, 33692, 33740, 33844, 34188;
  `fab/gerbers/climasense-PTH.drl` lines 33, 34, 41 to 43, 46 to 50, 54, 55; lands in `hardware/pads.txt` lines 502 to 510.
- **Measured:** each hole edge is 0.075 mm from two mask openings, which are also the lands and paste openings. Board file and order files give the same value.
- **Compared with:**
  - JLCPCB allows ± 0.075 mm hole position (capabilities page). That alone can use up the whole 0.075 mm. For the diameter of vias JLCPCB gives no tolerance;
    its +0.13 / −0.08 mm holds for component holes (via covering page). Taken as an example, it lets the hole reach 0.065 mm into the opening (0.075 − 0.075 − 0.13 / 2).
  - JLCPCB says that a tented via cannot be covered fully where the spacing between via pad and mask opening is insufficient, and that the mask can be thinner on its ring
    (via covering page, no number given). These twelve via pads reach 0.075 mm into the openings. At the other 258 vias the whole pad lies under mask, with 0.075 mm or more to spare.
  - Espressif draws the same twelve vias with 0.25 mm holes, so 0.10 mm away. The datasheet figure prints no diameter. I took it from the maker's
    land pattern source file (12 circles of radius 0.125 mm). This is a recommendation, not a requirement.
- **Trigger and cause:** a shifted hole or a thin mask ring lets solder run into the via during reflow. One via holds 0.113 mm³, as much
  as the solder of 3.5 of these lands (0.8 × 0.8 × 0.10 mm paste at half metal = 0.032 mm³).
- **Evidence against harm:** Espressif states that soldering this pad "is not a must", and its warning is about too much paste, not too little
  (module datasheet v1.4, p. 40). The ground pins 1 and 28 have their own joints. All twelve vias are GND and covered by mask on the bottom side.
  The worst result is a slightly warmer module. This is a harmless loss, not a hazard.
- **Units and recovery:** both assembled boards are exposed. Repair under the module is not practical and not needed.
- **Would a prototype test catch it:** no functional test would show it, and none is needed.
- **Smallest action:** when confirming the production file, look that the top mask still covers these twelve holes and that they are still 0.30 mm.
  If they were opened or enlarged, ask JLCPCB to restore them. If the board is changed for another reason, use 0.25 mm holes with 0.50 mm pads:
  that is the maker's hole size, costs nothing extra at JLCPCB (its surcharge starts below 0.45 mm pad) and has no effect on normal use.
- **Rejected:** ink plugging (JLCPCB does not plug vias nearer than 0.35 mm to a pad), filled and capped vias (extra process for a harmless effect),
  uncovered vias (certain solder loss), leaving the vias out (departs from the maker's pattern).

### Finding 2 (B): the shell legs of J1 are held by little solder

- **Where:** J1, the four pads SH, GND: front slots at (128.725, 91.88) and (137.375, 91.88), rear slots at (128.73, 87.67) and (137.37, 87.67).
  `hardware/climasense.kicad_pcb` lines 11301 to 11345; `fab/gerbers/climasense-PTH.drl` lines 303, 305, 307, 309;
  paste openings in `hardware/pads.txt` lines 170, 171, 174, 175; `order/ORDER.md` line 28.
- **Calculation** (board 1.6 mm, stencil 0.10 mm, half of the paste volume is metal, leg thickness about 0.30 mm inferred from 8.94 − 8.64 in the HRO drawing):

| Leg | Slot volume | Leg in the slot | Free volume | Paste | Solder | Fill |
|---|---|---|---|---|---|---|
| Rear, slot 0.6 × 1.7, leg 1.10 wide, 1.01 long | 1.51 mm³ | 0.33 mm³ | 1.18 mm³ | 0.30 mm³ | 0.15 mm³ | about 13 % |
| Front, slot 0.6 × 1.4, leg 0.80 wide, 1.01 long | 1.22 mm³ | 0.24 mm³ | 0.98 mm³ | 0.28 mm³ | 0.14 mm³ | about 14 % |

  This is a lower bound: paste pressed into the slot while printing adds to it, by an amount I cannot state.
- **What it means:** the solder forms a collar of about 0.25 mm around each leg. With an assumed 20 MPa shear strength that is about 14 N per rear leg
  and 12 N per front leg, together about 50 N, without counting the contacts and pegs. HRO gives at most 2.0 kgf (19.6 N) removal force, so a straight pull has a
  margin of about 2.5, but only if all four legs are wetted.
- **Shared cause:** JLCPCB makes the stencil by its own rules and by default cuts openings only for SMD parts, not for through-hole pads (stencil data page, part II, rule 1). The paste at these legs
  therefore depends on the remark in `order/ORDER.md` line 28 being followed. If it were missed, all legs on both boards would have no solder at all.
- **Trigger:** plugging, pulling, and above all a sideways pull on the plug (someone trips over the cable). I did not calculate a limit for the sideways case.
- **Evidence against:** the order forbids reducing these openings, asks for wetting of leg and land on all four legs and asks for an inspection. In use the cable stays
  plugged in, and its weight is well below 1 N.
- **Effect:** the connector loosens and the unit stops. Harm is bounded by 5 V, a current-limited source and a housing of UL94 V-0 plastic (HRO drawing, note 1.1).
  This is a contained loss of one unit.
- **Units and recovery:** both assembled boards. Recovery is practical: the slots are open in the bottom mask, so solder can be added by hand from below.
  The shell lands join solid copper on both sides, so this needs a strong iron.
- **Would a prototype test catch it in time:** yes, by looking, before the first plug-in.
- **Smallest action, in two steps.** First: when approving the placement picture, ask JLCPCB to confirm that the four openings at the legs are cut as drawn. This costs nothing and comes before printing.
  Second: on each delivered board, unpowered, look at all four legs from above with a magnifier: solder must join the leg and the land.
  If one leg is not wetted, add solder from below before any cable is plugged in. If all four are wetted, change nothing.
- **Rejected:** a thicker stencil (the openings of U7, U11, U13 and U14 are sized for 0.10 mm), wave soldering (excluded because of the sensors),
  adding solder to good legs as a routine (heat and flux near the sensors without a benefit). A 75 % fill cannot be reached with a 0.10 mm stencil.

### Finding 3 (C): the pin numbers of D1 follow an old datasheet revision

- **Where:** D1, `hardware/pads.txt` lines 133 to 138; `hardware/climasense.kicad_pcb` line 16255; `hardware/nets.csv` lines 8 to 10, 383, 385, 387.
- **Fact:** the board uses 1, 2, 3 = cathodes blue, red, green and 4, 5, 6 = anodes, as in Everlight Rev. 2 (07-May-2010, p. 2) and in JLCPCB's drawing C264519.
  Everlight Rev. 6 (25-Nov-2016, p. 8) numbers the cathodes 2, 4, 6 and the anodes 1, 3, 5.
- **Evidence against a fault:** both revisions show the same colours, polarity and cathode mark at the same physical places in the top view. The board matches them, and it is not mirrored.
- **Risk:** someone who checks by number against Rev. 6 would see a fault that does not exist, and could "correct" a right part.
- **Smallest action:** a note at the symbol or footprint. Do not renumber: the supplier's drawing would then no longer match by number.

## 5. Part by part

### 5.1 Pad, function and net

Every maker's drawing used here is a view from above, onto the component side.

| Part | Maker's drawing | Pad = function → net on the board |
|---|---|---|
| D6 PMEG3020EP,115 | Nexperia Table 2 p. 1, Fig. 14 p. 8 | 1 = cathode, bar → +5V; 2 = anode → +3V3 |
| U16 TLV803EA30DBZR | TI Fig. 6-1 p. 4, Table 6-1 p. 5 | 1 = GND → GND; 2 = RESET, active low → /RESET; 3 = VDD → +3V3 |
| Q1 SI1308EDL-T1-GE3 | Vishay p. 1 | 1 = gate → /EPD_GDR; 2 = source → /EPD_RESE; 3 = drain → /EPD_SW |
| U1 TPD2E2U06QDCKRQ1 | TI Fig. 5-2, Table 5-1 p. 3 | 1 = IO1 → /USB_DN; 2 = IO2 → /USB_DP; 3 = GND → GND |
| U2 TPS62932DRLR | TI Fig. 7-1, Table 7-1 p. 3 and 4 | 1 = RT → GND; 2 = EN → /BUCK_EN; 3 = VIN → +5V; 4 = GND → GND; 5 = SW → /BUCK_SW; 6 = BST → /BUCK_BST; 7 = SS → /BUCK_SS; 8 = FB → /BUCK_FB |
| U3 SGM2210-3.3XN5G/TR | SG Micro p. 3, fixed-voltage version | 1 = IN → +5V; 2 = GND → GND; 3 = EN → /SENS_EN; 4 = NC, open; 5 = OUT → +3V3_SENS |
| U13 TPS25200DRVR | TI Fig. 4-1, Table 4-1 p. 3 | 1 = OUT → /RADAR_5V; 2 = ILIM → /RADAR_ILIM; 3 = FAULT, open; 4 = EN → /RADAR_EN; 5 = GND → GND; 6 = IN → +5V; 7 = thermal pad → GND |
| U14 TPS25200DRVR | same | 1 = OUT → /RADAR_3V3; 2 = ILIM → /ILIM_3V3; 3 = FAULT, open; 4 = EN → /SENS_EN; 5 = GND → GND; 6 = IN → +3V3; 7 = thermal pad → GND |
| D1 19-337/R6GHBHC-A01/2T | Everlight Rev. 2 p. 2 and Rev. 6 p. 8 | 1 = blue cathode → R11 100 Ω; 2 = red cathode → R9 330 Ω; 3 = green cathode → R10 100 Ω; 4, 5, 6 = anodes → +3V3 |
| D2 MBR0530T1G | onsemi case 425 style 1, p. 4 | 1 = cathode → /EPD_VGH; 2 = anode → /EPD_SW |
| D3 MBR0530T1G | same | 1 = cathode → GND; 2 = anode → /EPD_PUMP |
| D4 MBR0530T1G | same | 1 = cathode → /EPD_PUMP; 2 = anode → /EPD_VGL |
| D5 MBR0530T1G | same | 1 = cathode → +5V; 2 = anode → GND |
| J1 TYPE-C-31-M-12 | HRO layout "COMPONENT SIDE", board edge at the bottom | from left: A1/B12 GND, A4/B9 /VBUS, B8 open, A5 /CC1, B7 /USB_DN, A6 /USB_DP, A7 /USB_DN, B6 /USB_DP, A8 open, B5 /CC2, B4/A9 /VBUS, B1/A12 GND; shell GND |

### 5.2 Position of pin 1 and polarity as ordered

Rebuilt for every terminal: the supplier's drawing, turned counter-clockwise by the angle in the placement file, with its origin at the ordered position.
JLCPCB defines the angle as positive counter-clockwise and the position as the component centroid (pick and place page).
"Seen from above" means: component side up, USB edge at the bottom, module U4 on the left. Use this table for JLCPCB's placement picture.

| Part | Line in `fab/climasense-2.0-cpl.csv` | Position, angle | Pin 1 or cathode ends at | Seen from above | Terminal to land centre |
|---|---|---|---|---|---|
| D6 | 50 | 142.100, −71.200, 90 | cathode (142.10, 73.16) on +5V | bar toward the USB edge | 0.24 mm |
| U16 | 116 | 130.600, −66.650, 90 | pin 1 (131.55, 65.65) | side with two pins at the top, pin 1 on the right | 0.05 mm |
| Q1 | 56 | 157.800, −85.000, 0 | pin 1 (158.60, 85.65) | side with two pins on the right, pin 1 the lower one | 0.10 mm |
| U1 | 103 | 132.500, −81.200, 90 | pin 1 (133.15, 80.25) | side with two pins at the top, pin 1 on the right, single pin toward J1 | 0.15 mm |
| U2 | 104 | 136.000, −77.350, 90 | pin 1 (136.63, 78.10) | pin 1 at the lower right | 0.11 mm |
| U3 | 105 | 169.700, −88.400, 180 | pin 1 (170.65, 87.30) | side with three pins at the top, pin 1 on the right | 0.20 mm |
| U13 | 113 | 177.950, −90.400, 270 | pin 1 (178.60, 89.37) | pin 1 at the upper right | 0.05 mm |
| U14 | 114 | 174.025, −65.350, 180 | pin 1 (175.05, 66.00) | pin 1 at the lower right | 0.05 mm |
| D1 | 45 | 108.300, −65.600, 270 | pin 1 (109.03, 64.90) | cathode marks toward the top edge, pin 1 at the upper right | 0.03 mm |
| D2 | 46 | 154.900, −82.385, 270 | cathode (154.90, 80.69) | bar up | 0.07 mm |
| D3 | 47 | 158.365, −88.800, 180 | cathode (160.07, 88.80) | bar on the right | 0.07 mm |
| D4 | 48 | 151.200, −88.800, 180 | cathode (152.90, 88.80) | bar on the right | 0.07 mm |
| D5 | 49 | 144.100, −80.750, 90 | cathode (144.10, 82.45) on +5V | bar toward the USB edge | 0.07 mm |
| J1 | 52 | 133.050, −89.406, 0 | A1/B12 (129.85, 86.93) | mouth over the bottom edge | contacts 0.20 mm, shell 0.03 mm |

- All offsets are symmetric. They come from different land lengths in the supplier's drawings, not from a shifted part.
- The polarity and pin 1 marks in the supplier's drawings sit at the same pad as the pin names. The marks on the ordered silkscreen sit at the right pad for all 14 parts.
- No footprint is mirrored.
- The supplier's drawing for D6 (C513108) is titled SMAF and has its lands 0.24 mm further in. The ordered part number is right, and the board has the maker's SOD128 lands.
- The same method applied to all 115 placed parts puts all terminals on the right lands. Remaining differences are names only, the unused pads of U6, the corner pads of U15 and a centre pad in the
  drawing of U5 that the board does not have.
- BOM line and supplier record title agree with the ordered part number for all 14 parts (`fab/climasense-2.0-bom.csv` lines 12, 13, 14, 16, 20, 45, 46, 47, 55, 57).

### 5.3 Lands, mask and paste, measured in the ordered Gerbers

| Part | Land (mm) | Maker's land | Mask per side | Paste | Nearest other copper to the opening |
|---|---|---|---|---|---|
| D6 | 2.1 × 1.4, 4.4 apart | equal | 0.10 | 1.9 × 1.2, equal to the maker | 0.100 (GND) |
| U16 | 0.6 × 1.3, rows 2.1, ± 0.95 | equal | 0.07 | land size, equal | 0.130 |
| Q1 | 0.648 × 0.559, 2.438 overall | equal | 0.05 | land size | 0.150 |
| U1 | 0.95 × 0.40, rows 2.2, 1.3 apart | equal | 0.05, pin 3 zero | land size, equal | 0.150 |
| U2 | 0.67 × 0.30, rows 1.48, 0.5 apart | equal | 0.025, dams 0.150 | land size, equal | 0.171 |
| U3 | 0.99 × 0.69, rows 2.59, 0.95 apart | equal | 0.05, pin 2 zero | land size | 0.150 |
| U13, U14 pins | 0.45 × 0.30, rows 1.95, 0.65 apart | equal | 0.05 | 0.495 × 0.345 | 0.150 |
| U13, U14 thermal pad | 1.0 × 1.6 | equal | 0.05 | two of 1.0 × 0.7, equal | 0.200 |
| D1 | corners 0.55 × 0.40, middle 0.70 × 0.50 | equal | 0.05, dams 0.175 | land size | 0.125 |
| D2 to D5 | 0.91 × 1.22, 3.27 apart | equal | 0.05 | land size | 0.150 |
| J1 contacts | 0.30 × 1.14 and 0.60 × 1.14 | equal | zero, dams 0.200 | land size | 0.200 |
| J1 shell | 1.0 × 1.8 front, 1.0 × 2.1 rear | 0.9 × 1.7, 0.9 × 2.0 | zero | 1.525 × 1.85, 1.0 × 3.0 | 0.330 (+3V3, rear left) |

- Smallest distance from a mask opening to foreign copper on the whole board: 0.100 mm (D6). JLCPCB asks for at least 0.09 mm.
- Smallest mask dam on the whole board: 0.150 mm (U2, U13, U14, U15). JLCPCB needs 0.10 mm for green. U8 has one common opening by design.
- Every expansion, dam and opening size that `order/ORDER.md` names for these parts agrees with the ordered Gerbers.
- The larger pin openings of U13 and U14 keep TI's paste volume with the thinner stencil: 0.0166 mm³ against 0.0169 mm³ (0.45 × 0.30 × 0.125).

### 5.4 What happens electrically, and verdict

The third column asks which wrong orientation would matter. It is not a finding, because the ordered orientation is right.

| Part | Placed as ordered | If a unit came turned by 180° | Verdict |
|---|---|---|---|
| D6 | blocks in normal use, discharges +3V3 when the input collapses | +5V reaches +3V3: about 4.7 V on the module, absolute maximum 3.6 V. Loss of the unit at first power | right |
| D5 | blocks, clamps +5V against GND | conducts +5V to GND, input switch limits or trips, board does not start | right |
| D2, D3, D4 | positive and negative panel supply | panel supply fails, damage limited to the panel stage | right |
| D1 | three colours, each at the right GPIO resistor | stays dark; 3.3 V reverse, limit 5 V | right |
| U2 | 3.3 V converter at 1.2 MHz | does not start, +3V3 stays off, U2 may be damaged | right |
| U13, U14 | radar supplies with current limit | radar has no supply | right |
| U16 | resets the module below 3.08 V | misses its lands, visible | right |
| Q1 | switch of the panel converter | misses its lands, visible | right |
| U1 | clamps both data lines | misses its lands, visible | right |
| U3 | 3.3 V for the sensors | GND pin finds no land, the other pins lie on wrong lands, visible; sensors have no supply | right |
| J1 | both plug orientations, shell on GND | cannot be placed, pegs | right, joints see finding 2 |

- D6 is the only one of these parts whose wrong polarity would destroy healthy parts at the first power-up. Section 8, check 3 covers it.
- Leakage of D6 in normal use is about 0.1 mA at 1.7 V and 25 °C (Nexperia Fig. 5). It flows into a rail that draws far more, so it has no effect.

## 6. Vias and holes, whole board

**Method.** All 295 holes: 270 vias of 0.30 mm, 12 plated holes of 1.1 mm (J6), 4 plated slots (J1), 9 unplated holes. The distance runs from the hole edge to the
nearest top mask opening, soldered land and paste opening. I measured it once with KiCad's own geometry on the board file, and once with my own reader on the ordered Gerbers and drill files.
The two agree within 0.0021 mm for mask and paste. All 295 lines are in [hole_distances.csv](C:/Users/Norman%20Link/Documents/climasense/preorder/2026-12-24/blind/a4eb0f39/scratch/hole_distances.csv).

| Hole edge to nearest top mask opening | Vias | Which |
|---|---|---|
| inside an opening | 0 | |
| 0.075 mm | 12 | between the thermal lands of U4 (finding 1) |
| 0.22 to 0.25 mm | 2 | C5.2 0.225 at (107.94, 90.65); C37.2 0.232 at (137.2, 75.95) |
| 0.25 to 0.30 mm | 22 | among them 0.250 at U3.2, at the anchors of SW1, SW2 and J5, and at U4.1 |
| 0.30 to 0.35 mm | 26 | |
| 0.35 to 0.50 mm | 35 | |
| above 0.50 mm | 173 | |

| Other holes | Nearest top opening | Could it take solder |
|---|---|---|
| J1 pegs, unplated 0.60 mm | 0.219 mm to A1/B12 and A12/B1, as HRO draws it | no, unplated |
| U11 sound port, unplated 0.50 mm | 0.212 mm to mask, 0.262 mm to land, 0.311 mm to paste | no, unplated; the order asks for a clean port |
| J1 shell slots, plated | 0 by design, paste over the slot; 0.520 mm or more to the contacts | yes, intended (finding 2) |
| J6, plated 1.1 mm | 1.140 mm to its own neighbours, 3.4 mm or more to any paste | no |
| Mounting and fixing holes 2.2 and 3.2 mm | 1.510 mm or more | no |

Nearest hole to each part of my list (hole edge to mask opening): U3.2 0.250; U2.4 0.352; D5.2 0.360, two vias; U1.1 0.375; D3.1 0.390; J1.A1 0.219 (peg) and 0.410 (via); U13.3 0.430;
D4.2 0.469; Q1.2 0.594; U14.6 0.650; D6.2 1.050; D2.1 1.106; U16.1 1.430; D1.2 2.324 mm.

- **Which could draw solder:** the 12 vias under U4 (harmless) and the four shell slots of J1 (by design). No other hole can. At the next nearest via,
  C5.2, 0.085 mm of mask remain even with the hole position at JLCPCB's limit and the hole 0.13 mm too large (the limit for component holes; none is given for vias).
- The pads of the 12 vias under U4 are also the only via pads that reach into a mask opening. All other via pads (0.60 mm, all 258) lie fully under mask; the closest are C5.2 with 0.075 mm and C37.2 with 0.082 mm.
- No via lies in the thermal pads of U13 and U14, so no solder is lost there. TI calls such vias optional.
- 17 vias lie in bottom test pads and are open on the bottom side only. No solder is applied there. Their nearest top opening is 0.295 mm away.
- 62 vias are nearer than 0.35 mm to an opening. JLCPCB could not plug them with ink, so "tented" is the right choice in the order.
- **Verdict: right as built and ordered.** Only the 12 vias at U4 have no reserve.

## 7. How ground and supply lands are joined to copper

Measured on the ordered top copper: width of copper that crosses the edge of each land.

| Land | Joined by | Nearest ground via, centre to centre |
|---|---|---|
| U3.2, U1.3 GND | solid all round; mask opening equal to the land, so it stays a defined land | 0.9 mm; 1.1 mm |
| J1 shell GND, four | solid all round | |
| J1 A1/B12 and A12/B1 GND | 1.94 of 3.22 mm | 1.1 mm; 1.6 mm |
| U2.1 and U2.4 GND | 1.2 of 1.85 mm | 2.2 mm; 0.8 mm |
| U16.1 GND | four spokes, 1.30 mm | 2.4 mm |
| D5.2 GND | four spokes of 0.30 mm | 1.1 mm, two vias |
| D3.1 GND | one track 0.40 mm | 1.2 mm |
| U13.7 GND, thermal pad | one neck 0.50 mm wide and 0.2 mm long to the copper area, plus 0.20 mm to pin 5 | 2.3 mm |
| U13.5 GND | only the 0.20 mm track to the thermal pad | |
| U14.7 GND, thermal pad | one neck 0.50 mm, plus 0.20 mm to pin 5 | 1.8 mm |
| U14.5 GND | 0.20 mm to the thermal pad and 0.20 mm to C40.2 | |
| U4.29 GND, nine lands | spokes and vias, 1.5 to 1.8 of 3.2 mm each | in the gaps |
| D6.1 +5V, D6.2 +3V3 | one track 0.60 mm each | |
| D5.1 +5V | one track 0.50 mm | |
| U2.3 +5V | one track 0.30 mm | |
| U3.1 +5V; U3.5 +3V3_SENS | two tracks 0.40 mm; one track 0.40 mm | |
| U13.6 +5V, U14.6 +3V3, U13.1, U14.1 | one track 0.30 mm each | |
| U16.3 +3V3 | one track 0.20 mm to C7 | |
| D1.4, D1.5, D1.6 +3V3 | links 0.20 mm | |
| J1 A4/B9 /VBUS | one track 0.40 mm, about 26 mm long over the bottom layer, about 33 mΩ | |
| J1 A9/B4 /VBUS | one track 0.60 mm, about 7 mm long, about 6 mΩ | |

- **Verdict: right.** All small ground lands are either fully or evenly joined. No two-terminal part has one solid land and one land on a track; the largest ratio of joined
  widths over all 95 two-terminal parts is 3.2 (L1) and 2.8 among capacitors (C42), so I see no tilting risk. KiCad reports no starved thermal connection.
- U13 and U14: TI wants the thermal pad joined "using wide and short copper trace". The 0.50 mm neck is 0.2 mm long and adds about 30 K/W by calculation. Normal loss is a few milliwatts.
  In a short circuit the switch limits to about 0.3 A and 0.4 A and shuts down thermally, which is its purpose.
- J1: the two /VBUS contact pairs share the current unequally, about two to one with 40 mΩ assumed per contact. At 3 A that is about 1 A per contact at most, below the 1.25 A that follows from HRO's 5 A for four contacts.

**Copper as ordered.** I rebuilt the connections from the ordered copper and drill files alone and compared them with `hardware/nets.csv`: 419 pads, no short, no open. The only isolated lands are 14 unused pads of U6.
A fresh plot of the board file gives the same copper, mask, paste, outline and drill data as the order files. KiCad's rule check with schematic parity shows 0 unconnected items,
0 parity problems and 136 library warnings. I compared the footprints of J1, D6, U16, D1, U13 and U14 with the library: lands, mask, paste and holes are identical; only the way some ground pads join the copper area differs.

## 8. Checks worth doing before first power

| No. | Check | Fault it detects | What the result changes |
|---|---|---|---|
| 1 | Compare JLCPCB's placement picture with the table in 5.2 | A different zero angle in JLCPCB's library. It would hit both boards in the same way. This and check 2 are the two shared causes in my area | Any difference: do not approve, have the angle corrected |
| 2 | With the same reply, ask JLCPCB to confirm that the four stencil openings at the shell legs of J1 are cut as drawn | Legs without paste on both boards, because its default rule cuts none for through-hole pads (finding 2) | If they are missing, have them added before printing |
| 3 | Board unpowered, multimeter on the diode range, bottom test pads. Red on TP2 (+3V3), black on TP32 (+5V): about 0.1 V. Leads swapped: clearly higher or open. Red on TP4 (GND), black on TP32: about 0.1 to 0.3 V | D6 turned, missing or shorted; D5 turned. Wait until the reading is steady, the capacitors charge first | 0.4 V or more, or near 0 V both ways: do not power the board, correct D6 (first reading) or D5 (second reading). For D6 this saves the module, which a measurement at first power would not |
| 4 | Look at the four shell legs of J1 | Leg not wetted (finding 2) | Add solder from below before the first plug-in |
| 5 | At the first supervised power-up, plug the cable in both ways round | Open contact at J1. HRO allows 0.10 mm height deviation of the contacts, and the paste is 0.10 mm high | If only one way works, resolder the contact; it is visible and reachable behind the shell |

Test pads, bottom side: TP2 (161.0, 77.0), TP32 (142.7, 79.5), TP4 (144.6, 84.2).

## 9. Examined, not counted as findings

- **D6, mask opening 0.100 mm from GND copper.** Nexperia draws the same opening, and JLCPCB's limit is 0.09 mm. A bridge would show as a short to GND in the unpowered resistance check.
- **U13, U14 near 0402 parts.** 0.65 mm to C34, 0.78 mm to R15, 0.52 mm to C40, 0.56 mm to R32. JLCPCB recommends 1.0 mm between a QFN and a chip part. TI wants the capacitors as close as possible, so keep them.
  If JLCPCB asks, the answer is "keep as drawn". It only makes repair harder.
- **J1 contacts and the 0.10 mm stencil.** The usual rule is that the height deviation must not exceed the stencil thickness; it is just met (0.10 and 0.10 mm). Samtec and Phoenix Contact soldered connectors with 0.15 mm deviation
  using a 0.10 mm stencil and larger openings. Check 5 above is enough.
- **Thermal pads of U13 and U14** get 20 % less solder than TI's example, because the openings are the same and the stencil is 0.10 instead of 0.125 mm. No via takes any of it, and the loss in the part is small.
- **Shell rings of J1** are 0.20 mm instead of HRO's 0.15 mm. This departure is needed: JLCPCB's absolute minimum is 0.18 mm. It has no effect on normal use.
- **Reference point of J1.** If JLCPCB centred the part on the outline of its lands instead of their centres, it would sit 0.125 mm off. The pegs and the remark in the order prevent that.
- **Green and blue of D1** have little voltage headroom at 3.3 V (2.7 to 3.8 V at 20 mA), so brightness can differ between units. Harmless.

## 10. Datasheet findings

"Match" means that the board and the order files agree with the source.

| Part | Statement, value, condition | Source | Result |
|---|---|---|---|
| D6 | Pin 1 cathode, marked by the bar; pin 2 anode | [N1] Table 2 p. 1, Fig. 14 p. 8 | match |
| D6 | Reflow lands 1.4 × 2.1 mm at 4.4 mm, paste 1.2 × 1.9 mm | [N1] Fig. 15 p. 8 | match |
| D6 | Solder resist is drawn without a number; measured in the figure 0.10 mm per side | [N1] Fig. 15 p. 8 | match, printed value missing |
| D6 | Wave soldering footprint | [N1] p. 9 | rejected, reflow only |
| D6 | Forward voltage 250/280 mV at 0.5 A, 275/310 mV at 1 A, 310/360 mV at 2 A, typical/maximum, 25 °C; about 0.08 V at 1 mA | [N1] Table 7 p. 4, Fig. 4 p. 5 | used for check 3 |
| D6 | Reverse current 130 µA typical at 5 V, 25 °C, no maximum at 5 V; 1 mA typical and 3 mA maximum at 30 V; 30 V maximum | [N1] Table 7 p. 4, p. 1 | fits 1.7 V; maximum at low voltage missing |
| U16 | Standard pinout 1 GND, 2 RESET, 3 VDD for DBZ without suffix letter | [T1] Fig. 6-1 p. 4, p. 26 | match |
| U16 | Pinouts "R" (1 RESET, 2 GND) and "V" (1 RESET, 2 VDD, 3 GND) | [T1] Fig. 6-3, 6-4 p. 4, p. 26 | rejected, other order codes |
| U16 | A = 200 ms, 30 = 3.08 V; accuracy ± 2 % over temperature; hysteresis 0.9 to 1.5 % | [T1] p. 26, p. 8 | fits 3.307 V |
| U16 | At least 0.1 µF close to VDD | [T1] p. 24 | match, C7 1 µF next to it |
| U16 | Lands 0.6 × 1.3 mm, ± 0.95, rows 2.1 mm; mask 0.07 mm maximum; stencil example equals the land at 0.125 mm | [T1] DBZ0003A p. 43, 44 | match; stencil 0.10 mm gives 20 % less paste, sufficient for a gull-wing lead |
| U1 | 1 IO1, 2 IO2, 3 GND; the two channels are equal | [T2] Fig. 5-2, Table 5-1 p. 3 | match |
| U1 | Lands 0.95 × 0.4 mm, 1.3 apart, rows 2.2 mm; mask 0.07 mm maximum | [T2] DCK0003A p. 19, 20 | match |
| U2 | Pinout of the version with SS at pin 7 | [T3] Fig. 7-1 p. 3 | match |
| U2 | Version with PG at pin 7 (P and O types) | [T3] Fig. 7-2 p. 3 | rejected, other order codes |
| U2 | RT to GND = 1.2 MHz; BST capacitor 100 nF; SS capacitor at least 6.8 nF | [T3] Table 7-1 p. 3, 4 | match (C38 100 nF, C39 10 nF) |
| U2 | Lands 0.67 × 0.3 mm, 0.5 apart, rows 1.48 mm; mask 0.05 mm maximum; stencil example 0.1 mm | [T3] DRL0008A p. 49, 50 | match; mask 0.025 mm keeps 0.15 mm dams |
| U3 | 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT for the fixed version; ADJ at pin 4 in the adjustable version | [S1] p. 3 | match; adjustable version rejected |
| U3 | Lands 0.99 × 0.69 mm, 0.95 apart, rows 2.59 mm | [S1] p. 13 | match; no mask or paste given |
| U13, U14 | Pinout; thermal pad to be connected to the GND pin outside the part | [T4] Fig. 4-1, Table 4-1 p. 3 | match |
| U13, U14 | Thermal pad must be soldered; lands 0.45 × 0.3 mm, rows 1.95 mm, pad 1.0 × 1.6 mm; mask 0.07 mm maximum | [T4] DRV0006A p. 28 note 3, p. 29 | match |
| U13, U14 | Two paste openings 1.0 × 0.7 mm, 88 % coverage, 0.125 mm stencil | [T4] p. 30 | match in size, stencil 0.10 mm |
| U13, U14 | Vias in the thermal pad are optional | [T4] p. 29 note 6 | not used, allowed |
| U13, U14 | 0.1 µF or more from IN to GND, as close as possible; wide and short copper at the thermal pad | [T4] § 8.4.1 p. 21 | match (C34 100 nF, C40 1 µF) |
| U13, U14 | Current-limit resistor 33 to 1100 kΩ; limits minimum/typical/maximum from the formulas: 241/293/350 mA for 330 kΩ, 331/390/454 mA for 248 kΩ, without resistor tolerance | [T4] p. 3, p. 16 | in range |
| Q1 | 1 G, 2 S, 3 D; 30 V, gate ± 12 V | [V1] p. 1 | match |
| Q1 | Lands 0.559 × 0.648 mm, 2.438 and 1.803 mm overall, gap 1.143 mm ("recommended minimum") | [V1] AN826, PDF p. 10 | match |
| D2 to D5 | Pin 1 cathode; lands 0.91 × 1.22 mm at 3.27 mm | [O1] case 425 issue H, p. 4 | match |
| D1 | Numbering 1, 2, 3 cathodes and 4, 5, 6 anodes | [E1] p. 2 | match |
| D1 | Numbering 2, 4, 6 cathodes and 1, 3, 5 anodes, same places | [E2] p. 8 | finding 3 |
| D1 | Lands: corners 0.55 × 0.4, middle 0.7 × 0.5, 0.725 apart, gap 0.8 mm, "just for reference only" | [E2] p. 8 | match |
| D1 | Older lands 0.6 × 0.5 and 0.6 × 0.6 mm | [E1] p. 2 | rejected, replaced by Rev. 6 |
| D1 | Reverse voltage 5 V; green and blue 2.7 to 3.8 V, red 1.7 to 2.4 V at 20 mA | [E2] p. 2, 3 | fits |
| J1 | Contact order, seen from the component side | [H1] layout and pin table | match |
| J1 | Contacts 8 × 0.30 and 4 × 0.60 mm, 1.14 long; peg holes 0.60 at 5.78; slots 0.60 × 1.40 and 0.60 × 1.70; 8.65; 4.18; 5.79 from peg to edge; tolerance ± 0.05 mm | [H1] layout | match, largest deviation 0.03 mm (4.21 instead of 4.18) |
| J1 | Shell lands 0.90 mm wide, ring 0.15 mm | [H1] layout | departure to 0.20 mm, needed for JLCPCB |
| J1 | Surface profile 0.10 mm at the contacts | [H1] side view | just meets the 0.10 mm stencil |
| J1 | Legs 1.01 mm long, 0.80 mm wide front, 1.10 mm rear; thickness not given | [H1] side view | used in finding 2; thickness missing |
| J1 | Insertion 0.5 to 2.0 kgf, removal 0.8 to 2.0 kgf, 10,000 cycles, 5 A, 20 V, housing UL94 V-0, reflow peak 260 °C for 10 s | [H1] notes 1, 3, 4, 6 | fits; the ordered profile is 240 ± 5 °C |
| J1 | Stencil thickness, paste for the legs, required solder fill, permitted sideways force | [H1] | missing |
| U4 | Nine lands 0.8 × 0.8 mm, gaps 0.45 mm, 12 vias in the gaps | [M1] Fig. 11-1 p. 44 | match |
| U4 | Via hole 0.25 mm | [M2] 12 circles, radius 0.125 | departure, 0.30 mm (finding 1) |
| U4 | Soldering the thermal pad is not a must; too much paste can lift the module | [M1] p. 40 | supports finding 1 |
| U4 | Absolute maximum supply 3.6 V | [M1] Table 6-1 p. 26 | used in 5.4 |
| JLCPCB | Hole position ± 0.075 mm; diameter +0.13 / −0.08 mm for component holes, none given for vias ([J2]); ring of plated holes 0.18 mm minimum, 0.25 mm recommended; plated slot at least 0.5 mm wide and twice as long; unplated hole at least 0.50 mm; mask 1:1, at least 0.09 mm to neighbouring traces, dam 0.10 mm for green | [J1] | met; no reserve in finding 1 |
| JLCPCB | Tented vias: cannot be covered fully where the spacing between via pad and mask opening is insufficient (no number), mask can be thinner on the ring, solder beads can remain in the hole; holes at most 0.5 mm, ideally 0.4 mm or less | [J2] | basis of finding 1; hole size 0.30 mm fits; number for the spacing missing |
| JLCPCB | Vias nearer than 0.35 mm to a pad cannot be plugged with ink | [J2] | plugging rejected, see finding 1 |
| JLCPCB | Stencil openings are adapted by engineers and are not identical to the pads; the page promises to follow order remarks only for battery contacts | [J4] | the remark for J1, U13 and U14 is needed and present |
| JLCPCB | Stencil openings only for SMD parts; through-hole parts need none | [J4] part II, rule 1 | shared cause in finding 2; check 2 |
| JLCPCB | Paste is about half metal by volume; barrel fill is measured after reflow, 75 % is quoted as a usual criterion | [J5] | basis of finding 2 |
| JLCPCB | Spacing: SOT to 0402 0.2 mm, QFN to 0402 1.0 mm, "minimum recommended" | [J6] | SOT met (at least 0.44 mm); QFN see section 9 |
| Connectors | Common practice: height deviation of the contacts not above the stencil thickness; 0.15 mm passed with 0.10 mm stencil and larger openings | [C1] | J1 just meets it |

**Sources**

- [N1] Nexperia PMEG3020EP, product data sheet, 1 January 2023, LCSC copy: https://datasheet.lcsc.com/datasheet/pdf/db3c26fb8168b3dcc21e766ca91fcf60.pdf?productCode=C513108
- [T1] TI TLV803E, SLVSES2J, May 2021: https://www.ti.com/lit/ds/symlink/tlv803e.pdf
- [T2] TI TPD2E2U06-Q1, SLLSEJ9E, October 2022: https://www.ti.com/lit/ds/symlink/tpd2e2u06-q1.pdf
- [T3] TI TPS62932, SLUSEA4D, August 2022: https://www.ti.com/lit/ds/symlink/tps62932.pdf
- [T4] TI TPS25200, SLVSCJ0F, July 2025: https://www.ti.com/lit/ds/symlink/tps25200.pdf
- [S1] SG Micro SGM2210, Rev. B.2, October 2025: https://www.sg-micro.com/rect/assets/6bb1abb1-c17e-4934-9e77-2645d4f07767/SGM2210.pdf
- [V1] Vishay Si1308EDL, document 63399 Rev. C, with application notes AN813 and AN826: https://www.vishay.com/docs/63399/si1308edl.pdf
- [O1] onsemi MBR0530T1/D, Rev. 9, October 2024: https://www.onsemi.com/pdf/datasheet/mbr0530t1-d.pdf
- [E1] Everlight 19-337/R6GHBHC-A01/2T, Rev. 2, 07-May-2010: https://static.mercateo.com/11/6996b3ad28464d939bc17e037ed63c99/pdf/19-337-R6GHBHC-A01-2T_eng_tds.pdf?v=324
- [E2] Everlight 19-337/R6GHBHC-A01/2T, Rev. 6, 25-Nov-2016: https://static.chipdip.ru/lib/601/DOC012601422.pdf
- [H1] HRO TYPE-C-31-M-12, drawing Rev. A, 2020.12.08, LCSC copy: https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf?productCode=C165948
- [M1] Espressif ESP32-C6-WROOM-1 datasheet v1.4: https://documentation.espressif.com/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf
- [M2] Espressif land pattern source file, linked from [M1] p. 44: https://www.espressif.com/sites/default/files/modules-dxf/ESP32-C6-WROOM-1%20PCB%20Footprint.dxf
- [J1] JLCPCB board capabilities: https://jlcpcb.com/capabilities/pcb-capabilities
- [J2] JLCPCB via covering, 10 November 2026: https://jlcpcb.com/help/article/pcb-via-covering
- [J3] JLCPCB pick and place file, 9 September 2026: https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly
- [J4] JLCPCB stencil data, 9 September 2026: https://jlcpcb.com/help/article/smt-stencil-data-prepared-for-smt-orders
- [J5] JLCPCB pin in paste: https://jlcpcb.com/blog/pin-in-paste-through-hole-reflow-stencil-guide
- [J6] JLCPCB spacing of SMD parts: https://jlcpcb.com/help/article/minimum-spacing-for-smd-components
- [J7] JLCPCB assembly capabilities: https://jlcpcb.com/capabilities/pcb-assembly-capabilities
- [C1] Samtec, study with Phoenix Contact on contact height and stencil thickness: https://blog.samtec.com/post/solder-15-mm-coplanarity-connectors-with-10-mm-stencil/

## 11. Not checked, and gaps in the evidence

These are missing evidence, not defects.

- **JLCPCB, internal:** its own zero angle per part, the real placement picture, the stencil as it will be cut, and its tolerances for the position of the mask and the diameter of vias (not published).
- **Real joints:** no board exists. The solder fill at J1 is calculated; the leg thickness is inferred, and the shear strength is an assumption.
- **Sideways force on J1:** neither HRO nor I give a limit.
- **Sources:** Nexperia's and HRO's own sites refused my requests, so I used LCSC's copies. I found no Everlight revision newer than Rev. 6 and cannot rule one out.
- **Outside my list:** I did not compare the lands of the other parts with their makers' drawings. For U4 only the thermal pad and its vias were checked.

**Seen in passing, for others to judge**

- JLCPCB lists 70 × 70 mm as the smallest board for Standard PCBA [J7]. This board is 34 mm wide; with two rails of 5 mm it would be about 44 mm. The assembler may ask about wider rails or a panel.
- The ordered position of J5 would shift by 0.375 mm if JLCPCB centred on the outline of the lands. Look at J5 in the placement picture.

## 12. Evidence files

All in `scratch/`: `hole_distances.csv` (all 295 holes, both sources), `terminals.txt` (supplier terminals on the ordered copper), `joins_all.txt` (joined width of every land),
`openings_all.txt` (mask, paste and neighbours of every land), `drc.json` (KiCad rule check), `img/v-*.png` (supplier drawings over the ordered copper), `img/s-*.png` (silkscreen marks),
`scripts/` (all measuring scripts), `dl/` (downloads, one folder each).
