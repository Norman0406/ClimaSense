# Blind review 9189ab7d: footprints, pinouts, placement, joints and vias

Date: 25 December 2026. Scope: D6, U16, Q1, U1, U2, U3, U13, U14, D1 to D5, J1, and for the whole board every via and hole, the mask openings and the ground and supply joins.
Positions are board coordinates in mm (board file, y downwards; left edge x = 100, top edge y = 60, bottom edge y = 94). "Turned" means placed 180 degrees wrong.

## 1. Verdict

**No priority A or B finding. Four priority C findings. No change to the board, Gerbers or placement file is needed for this order.**

| Item | As built and as ordered |
|---|---|
| D6 PMEG3020EP | right (C1: weak polarity mark, notes silent) |
| U16 TLV803EA30DBZR | right |
| Q1 SI1308EDL | right |
| U1 TPD2E2U06QDCKRQ1 | right |
| U2 TPS62932DRLR | right |
| U3 SGM2210-3.3XN5G/TR | right |
| U13, U14 TPS25200DRVR | right (C4: thin copper from the ground pad) |
| D1 19-337/R6GHBHC-A01/2T | right (C2: maker changed the pin numbering) |
| D2, D3, D4, D5 MBR0530T1G | right |
| J1 TYPE-C-31-M-12 | right |
| 271 vias, 16 plated part holes, 9 non-plated holes | right. No via lies in or touches a front mask opening, land or paste. Only the 12 vias under U4 are close to one (C3, harmless) |

The most useful action is small: compare the assembler's placement picture with the table in section 5, and do the two-minute diode test in C1 before the first power-on.

## 2. Inputs, hints, method

**Inherited hints.** The session loaded the project's general agent rules (permissions, names of review workflows). They hold no engineering facts and no earlier findings. The brief names D6 and U16 first, which suggests they are new or changed; I treated them like the others. The order notes state the wanted orientation of U1 and U3 and the intent for J1, mask and paste, and `hardware/pads.txt` is a supplied measurement. I measured everything again and used these only for comparison. They agree with my results.

**Missing inputs.** No maker drawings were supplied for these parts, so I fetched them (section 12). There is no placement picture from the assembler and no board.

**Method.**
- Board: every pad, mask, paste and hole read from `hardware/climasense.kicad_pcb`, distances calculated on the real shapes with my own code.
- Order files: Gerbers and drill files read by my own reader, without KiCad.
- Placement: every terminal calculated from `fab/climasense-2.0-cpl.csv` and the supplier drawing in `supplier-footprints/`. JLCPCB defines the rotation as "Positive values are counter clockwise" and X/Y as the component centroid [J3]. I tried all four rotations for each part.
- Every maker drawing was read by eye, including which side it is viewed from.

**Intended operation.** USB 5 V passes U15 to +5V. U2 makes +3V3 (3.35 V from R3 383 R and R4 120 R). U16 holds the module in reset until 3.08 V plus 200 ms. D6 lets +3V3 empty into +5V at power-off. D5 catches negative swings on +5V. U3, U13 and U14 are switched by the firmware. Q1 and D2 to D4 make the panel voltages during a refresh. First power is on the bench under supervision after unpowered checks; unattended use needs a later separate release. Harm from a placement fault therefore begins at the first supervised power-on.

**Shared cause.** All orientations depend on the same chain: placement file, assembler's library, assembler's reading of the silkscreen. A mistake there hits both assembled units in the same way. That is why the picture check and the unpowered test are worth more here than on a single part.

## 3. Findings

### C1 (priority C): D6 is right, but it is the one diode where a turned part would cost both units, and its mark is the weakest

- **Anchor:** D6 pad 1 (+5V) and pad 2 (+3V3); `fab/climasense-2.0-cpl.csv` line 52, `fab/climasense-2.0-bom.csv` line 15, `hardware/pads.txt` lines 158-159, `hardware/climasense.kicad_pcb` line 6598; `fab/gerbers/climasense-F_Silkscreen.gto`: only two dashes of 0.75 mm at y = 74.47 to 74.62 (x 140.97 to 141.72 and 142.47 to 143.22). D2 to D5 have a closed bar.
- **Source:** JLCPCB "PCB Assembly FAQs Part 2" [J4], item 10: polarity is judged "according to your silk layer"; if the mark is "inconsistent with your CPL file … we will make the placement according to the silkscreen layer by default"; without a mark they ask by e-mail. Item 1 adds: "our engineers will review and fix the rotation and polarity of the components based on the silkscreen markings before assembly". So the silkscreen can overrule the placement file. For diodes the page recommends a triangle or a band on the cathode side. The order notes fix the orientation of U1 and U3 only, and these two fit only one way.
- **What a turned D6 would do:** it conducts from +5V to +3V3. +3V3 = 5 V minus 0.2 to 0.3 V, about 4.7 to 4.8 V. The module's absolute maximum is 3.6 V (ESP32-C6-WROOM-1 v1.4, Table 6-1, p. 26). FB of U2 would see 4.7 V x 120/503 = 1.1 V, so U2 only stops switching and cannot help.
- **Evidence against it happening:** placement file, supplier drawing and silkscreen all agree. Only the ordered 90 degrees fits. The two dashes are at the right (cathode) end. The order asks for placement confirmation without automatic release (`order/ORDER.md` line 18). So this is a missing safeguard, not an error.
- **Exposure and harm:** both assembled units, at the first supervised power-on. Loss of electronics, no safety hazard. It could not reach unattended use unnoticed.
- **A powered test finds it too late. An unpowered test finds it in time.**
- **Smallest correction (no new Gerbers):**
  1. In the placement picture, D6's minus sign or band must point to the bottom edge, where J1 is. If not, do not release.
  2. Optional line for the notes PDF: "D5, D6: band to the bottom edge. D2: band to the top edge. D3, D4: band to the right. D1: side with the cathode marks to the top edge."
  3. Before first power, nothing plugged in, meter in diode mode, on the round pads on the back:

| Red lead | Black lead | Good board | Meaning if not |
|---|---|---|---|
| TP2 (+3V3) | TP32 (+5V) | about 0.03 to 0.1 V | D6 missing or turned |
| TP32 (+5V) | TP2 (+3V3) | clearly above 0.3 V, or open | the low value here means D6 is turned: **do not power**, turn D6 first |
| TP4 (GND) | TP32 (+5V) | about 0.15 to 0.25 V | D5 missing or turned |
| TP32 (+5V) | TP4 (GND) | clearly above 0.3 V, or open | the low value here means D5 is turned: do not power |

  About 0.000 V in both directions is a short. Two readings that look wrong but are normal: many meters may beep in the first direction, because D6 drops only about 0.07 V at 1 mA (Nexperia Fig. 4, p. 5), and +3V3 to GND shows about 500 ohm through R3 and R4. The D5 value is extrapolated from onsemi Fig. 1, which starts at 50 mA.
- **Recovery:** practical before power. D6 has two large lands and the next part (R20) is 1.1 mm away.

### C2 (priority C): D1's maker changed the pin numbering, so "pin 1" is ambiguous

- **Anchor:** D1 pads 1 to 6; `fab/climasense-2.0-cpl.csv` line 47, `fab/climasense-2.0-bom.csv` line 13, `hardware/pads.txt` lines 139-144; silkscreen triangle at x 108.65 to 109.40, y 63.72 to 64.27, pointing at pad 1.
- **Source:** Everlight DSE-0002657. Rev. 2 (p. 2) and Rev. 4 (p. 9): 1 B-, 2 R-, 3 G-, then the anodes 4 to 6. Rev. 6 (p. 8): 1 B+, 2 B-, 3 R+, 4 R-, 5 G+, 6 G-. In Rev. 6 pin 1 is on the anode side. The body, the cathode marks and the position of each LED are the same in all three.
- **Status:** board, silkscreen and JLCPCB's drawing C264519 all use the older numbering and match the real part. The risk is only a person who puts the Rev. 6 pin 1 at our triangle, because JLCPCB follows the silkscreen (see C1).
- **If turned:** the LED stays dark on both units. Each LED sees at most 3.3 V in reverse; the limit is 5 V (Rev. 6, p. 2). Harmless loss of a status light, found at the first LED test.
- **Smallest check:** in the placement picture the minus side, with the cathode marks, must point to the top edge. No change needed.

### C3 (priority C): the 12 ground vias under U4 have only 0.075 mm of mask before the nearest solder opening

- **Anchor:** GND vias at x 112.26 to 114.76, y 77.255 to 79.755 (hole 0.30, ring 0.60) between the nine 0.80 x 0.80 squares of U4 pad 29; `hardware/pads.txt` lines 518-526. Same value on the board file and in `climasense-F_Mask.gts` with `climasense-PTH.drl`.
- **Source:** JLCPCB capabilities [J2]: solder mask bridge at least 0.10 mm (green), hole position +/-0.075 mm. JLCPCB via covering [J1]: tented vias with "Insufficient spacing between through-hole pads and solder mask openings, cannot fully cover". It gives no number for this strip.
- **What may happen:** the mask over some of these holes opens and solder runs in. One square holds about 0.032 mm3 of solder (0.8 x 0.8 x 0.10 mm, half of it metal); one via can hold 0.113 mm3. The ground pad may then have voids or thin joints.
- **Evidence against harm:** Espressif's own pattern (Fig. 11-1, p. 44) has the same squares, gaps and 12 vias, with slightly smaller holes (drawn about 0.25 mm, so about 0.10 mm of mask). Espressif also writes that soldering this pad "is not a must, however, it can optimize thermal performance" (p. 40). Ground reaches the module through pads 1 and 28. The vias are covered on the back.
- **Exposure:** all five boards the same way. Effect: slightly warmer module at most. No electrical fault, no hazard.
- **Smallest correction:** none now. If the board is exported again for another reason: 0.20 mm holes with 0.45 mm rings for these 12 vias (0.125 mm of mask, no extra cost by [J2]).

### C4 (priority C): the ground pads of U13 and U14 leave through one 0.5 mm track

- **Anchor:** U13 pad 7: 0.50 mm track to the vias (180.10, 89.50) and (181.20, 90.40), about 2.3 mm long. U14 pad 7: 0.50 mm track to the via (174.025, 63.60), about 1.1 mm long. Plus 0.20 mm to pad 5 on each. No via under either part; zone connection off. `hardware/pads.txt` lines 606-624.
- **Source:** TI TPS25200, SLVSCJ0F, section 8.4.1, p. 21: "The PowerPAD must be directly connected to PCB ground plane using wide and short copper trace." Vias under the pad are optional (p. 29).
- **Normal use:** 60 to 90 mohm and about 0.1 A make about 1 mW. No effect.
- **Radar supply shorted:** at most 5.25 V x 0.35 A = 1.8 W. With TI's own board (66.5 K/W) that is already 120 K of rise, so the switch would reach its 135 degC shutdown there too. On this board it only gets there sooner. The fault stays bounded by the current limit and the thermal shutdown.
- **Exposure:** both units, only with a second fault on the radar side.
- **Smallest correction:** none for this order. If the layout is opened again: widen the track to about 1 mm. A via under the pad would only create a new solder-loss path.

## 4. Part by part

### 4.1 Pad to function to net (maker's drawing against the board file)

| Part | Pad: function, net, centre |
|---|---|
| D6 | 1 cathode, +5V (142.10, 73.40); 2 anode, +3V3 (142.10, 69.00) |
| U16 | 1 GND, GND (131.55, 65.60); 2 /RESET, /RESET (129.65, 65.60); 3 VDD, +3V3 (130.60, 67.70) |
| Q1 | 1 gate, /EPD_GDR (158.696, 85.623); 2 source, /EPD_RESE (158.696, 84.378); 3 drain, /EPD_SW (156.905, 85.000) |
| U1 | 1 IO1, /USB_DN (133.15, 80.10); 2 IO2, /USB_DP (131.85, 80.10); 3 GND, GND (132.50, 82.30) |
| U2 | 1 RT, GND (136.74, 78.10); 2 EN, /BUCK_EN (136.74, 77.60); 3 VIN, +5V (136.74, 77.10); 4 GND, GND (136.74, 76.60); 5 SW, /BUCK_SW (135.26, 76.60); 6 BST, /BUCK_BST (135.26, 77.10); 7 SS, /BUCK_SS (135.26, 77.60); 8 FB, /BUCK_FB (135.26, 78.10) |
| U3 | 1 IN, +5V (170.65, 87.105); 2 GND, GND (169.70, 87.105); 3 EN, /SENS_EN (168.75, 87.105); 4 NC, open (168.75, 89.695); 5 OUT, +3V3_SENS (170.65, 89.695) |
| U13 | 1 OUT, /RADAR_5V (178.60, 89.425); 2 ILIM, /RADAR_ILIM (177.95, 89.425); 3 /FAULT, open (177.30, 89.425); 4 EN, /RADAR_EN (177.30, 91.375); 5 GND (177.95, 91.375); 6 IN, +5V (178.60, 91.375); 7 pad, GND (177.95, 90.40) |
| U14 | 1 OUT, /RADAR_3V3 (175.00, 66.00); 2 ILIM, /ILIM_3V3 (175.00, 65.35); 3 /FAULT, open (175.00, 64.70); 4 EN, /SENS_EN (173.05, 64.70); 5 GND (173.05, 65.35); 6 IN, +3V3 (173.05, 66.00); 7 pad, GND (174.025, 65.35) |
| D1 | 1 blue cathode (109.025, 64.925); 2 red cathode (108.30, 64.85); 3 green cathode (107.575, 64.925); 4 blue, 5 red, 6 green anode, all +3V3 (y 66.275 to 66.35) |
| D2 | 1 cathode, /EPD_VGH (154.90, 80.75); 2 anode, /EPD_SW (154.90, 84.02) |
| D3 | 1 cathode, GND (160.00, 88.80); 2 anode, /EPD_PUMP (156.73, 88.80) |
| D4 | 1 cathode, /EPD_PUMP (152.835, 88.80); 2 anode, /EPD_VGL (149.565, 88.80) |
| D5 | 1 cathode, +5V (144.10, 82.385); 2 anode, GND (144.10, 79.115) |
| J1 | y 87.13, from left: A1/B12 GND 129.85; A4/B9 VBUS 130.65; B8 open 131.30; A5 CC1 131.80; B7 D- 132.30; A6 D+ 132.80; A7 D- 133.30; B6 D+ 133.80; A8 open 134.30; B5 CC2 134.80; B4/A9 VBUS 135.45; B1/A12 GND 136.25; four shell legs GND |

### 4.2 Maker's drawing, lands, mask, paste

| Part | Maker's drawing and view | Lands on the board | Mask and paste |
|---|---|---|---|
| D6 | Data sheet p. 1 Table 2; SOD128 drawing p. 2 Fig. 1, top view: pin 1 = cathode = marking bar | 2.10 x 1.40 at 4.40: equal to Nexperia Fig. 14/15, p. 8 | mask +0.10, paste 1.90 x 1.20: as the maker. Lead toe 0.40 to 0.70 |
| U16 | TI p. 4 Fig. 6-1, top view | 0.60 x 1.30 at 0.95 and 2.10: equal to TI p. 43 | mask +0.07 (TI: 0.07 max). Paste as land; 0.10 mm stencil gives 80 % of TI's 0.125 mm example |
| Q1 | Vishay p. 1, top view | 0.648 x 0.559, span 2.438 outside, 1.143 inside: equal to Vishay "minimum pads", p. 10 | mask +0.05, paste as land. Toe 0.02 to 0.32 |
| U1 | TI p. 3 Fig. 5-2, top view | 0.95 x 0.40 at 1.30 and 2.20: equal to TI p. 19 | pins 1, 2 mask +0.05 (TI 0.07 max); pin 3 mask-defined in the plane (TI allows it). Paste as TI p. 20, 80 % volume |
| U2 | TI p. 3 Fig. 7-1, top view | 0.67 x 0.30 at 0.50 and 1.48: equal to TI p. 49 | mask +0.025 (TI 0.05 max), dam 0.15. Paste as TI p. 50 at the same 0.10 mm |
| U3 | SG Micro p. 3, fixed-voltage version, top view | 0.99 x 0.69 at 0.95 and 2.59: equal to p. 13 | mask +0.05, pin 2 mask-defined in the plane. Paste as land |
| U13, U14 | TI p. 3 Fig. 4-1, top view | 0.45 x 0.30 at 0.65 and 1.95, pad 1.00 x 1.60: equal to TI p. 29 | mask +0.05, dams 0.15. Small lands get 101 % and the pad 80 % of TI's paste volume (p. 30) |
| D1 | Everlight package drawing, top view | 0.55 x 0.40 and 0.70 x 0.50: equal to Rev. 4 p. 9 and Rev. 6 p. 8 | mask +0.05, dam 0.175, paste as land |
| D2 to D5 | onsemi p. 1 and p. 4, Style 1: band = pin 1 = cathode | 0.91 x 1.22 at 3.27: equal to p. 4 | mask +0.05, paste as land. Toe 0.16 to 0.31 |
| J1 | HRO drawing Rev. A, layout seen from the component side | 8 x 0.30 and 4 x 0.60, all 1.14 long, same order and positions; pegs 0.60 at 5.78 | mask as land, gap 0.20. Paste on the four shell slots enlarged on purpose, as the notes say |

Departures at J1: copper rings at the shell slots 0.20 mm (HRO 0.15; JLCPCB minimum 0.18, recommended 0.25), rear slot centres 0.03 mm off the drawing, slot spacing 8.64 instead of 8.65. All smaller than JLCPCB's position tolerance of 0.075 mm. Legs and pegs still fit at the tolerance limits.

### 4.3 Placed as ordered

For every part exactly one of the four rotations puts each terminal on its own pad, and it is the ordered one. The remaining offsets are symmetrical, so no part is shifted; they come only from different land lengths in the two drawings.

| Part | Line in placement file: X, Y, rotation | Largest terminal offset | Works as | If turned |
|---|---|---|---|---|
| D6 | 52: 142.100, -71.200, 90 | 0.24 | blocks 1.7 V in use, conducts at power-off | +3V3 rises to about 4.7 V, see C1 |
| U16 | 118: 130.600, -66.650, 90 | 0.05 | pulls the reset line through R53 below 3.08 V | cannot sit turned |
| Q1 | 58: 157.800, -85.000, 0 | 0.10 | panel boost switch | cannot sit turned |
| U1 | 105: 132.500, -81.200, 90 | 0.15 | USB data line protection | cannot sit turned |
| U2 | 106: 136.000, -77.350, 90 | 0.11 | 3.35 V at 1.2 MHz | no 3.3 V, U2 may be lost; contained, first power-on |
| U3 | 107: 169.700, -88.400, 180 | 0.20 | sensor supply | cannot sit turned |
| U13 | 115: 177.950, -90.400, 270 | 0.05 | radar 5 V, limit 240 to 350 mA | no radar supply |
| U14 | 116: 174.025, -65.350, 180 | 0.05 | radar 3.3 V, limit 331 to 454 mA | no radar supply |
| D1 | 47: 108.300, -65.600, 270 | 0.03 | status light | dark, see C2 |
| D2 | 48: 154.900, -82.385, 270 | 0.07 | panel gate-high rectifier | panel does not refresh |
| D3 | 49: 158.365, -88.800, 180 | 0.07 | charge pump to GND | panel does not refresh |
| D4 | 50: 151.200, -88.800, 180 | 0.07 | charge pump to gate-low | panel does not refresh |
| D5 | 51: 144.100, -80.750, 90 | 0.07 | catches negative +5V | shorts +5V, U15 limits it; found by the test in C1 |
| J1 | 54: 133.050, -89.406, 0 | 0.20 | USB socket, opening at the bottom edge | cannot sit turned |

The directions of D2, D3, D4 and all three pins of Q1 also match the panel maker's circuit (GDEY0213B74 specification, section 12, p. 29: its D3, D2, D1 and Q1), which names the same parts MBR0530 and Si1308EDL. My reconstruction of U1 and U3 matches the two pictures in the order notes.

### 4.4 J1 shell legs

Solder per slot at a 0.10 mm stencil, half of the paste being metal: 0.14 mm3 (front), 0.15 mm3 (rear). That fills about 13 to 14 % of the free slot over the full board thickness, or about 25 % along the leg, not counting paste pressed into the slot. So it is a joint at the top side only, as the notes expect ("The slots may be partly filled, but solder must wet the leg and the pad on all four legs"). Estimated strength: about 0.6 mm2 of joint per leg x 30 MPa = 18 N, about 70 N for four legs, against 20 N maximum plug force (HRO). Good enough, and the ordered inspection of all four legs is the right check. Not a finding.

At the first powered test plug the cable in both ways round. This uses the A and the B contacts and both CC pins, and shows an open contact at once.

## 5. What the placement picture must show

Board with the top edge up, J1 at the bottom. JLCPCB marks diodes with + and - (minus = cathode) and ICs with a red dot [J4].

| Part | Must show |
|---|---|
| **D6**, D5 | minus or band at the **bottom** |
| D2 | minus or band at the top |
| D3, D4 | minus or band at the right |
| D1 | minus side (cathode marks) at the top; blue right, red middle, green left |
| U2 | dot at the bottom right |
| U13 | dot at the top right |
| U14 | dot at the bottom right |
| U16, U1 | the single pin at the bottom |
| Q1 | the single pin at the left |
| U3 | three pins at the top |
| J1 | opening at the bottom edge |

Only D1 to D6, U2, U13 and U14 could sit turned and still look plausible. The order notes do not mention any of these.

## 6. Vias and holes, whole board

Measured twice: on the board file, and in the ordered Gerbers with `climasense-PTH.drl` and `climasense-NPTH.drl`. All 296 holes match one to one, with the same position and size; distances agree within 0.001 mm. Every hole is listed in `scratch/holes_all.csv`.

| Hole wall to nearest front mask opening | Vias |
|---|---|
| in, or touching, an opening, land or paste | 0 |
| 0.075 mm: the 12 under U4 (C3) | 12 |
| 0.10 to 0.225 mm | 0 |
| 0.225 mm (107.94, 90.65) at C5; 0.232 mm (137.20, 75.95) at C37 | 2 |
| 0.25 to 0.30 mm | 23 |
| 0.30 to 0.35 mm | 26 |
| 0.35 mm and more | 208 |

- **Could draw solder:** only the 12 under U4, with the harmless result in C3. The next closest via has 0.225 mm; with the hole 0.075 mm off position, 0.15 mm of mask still remains.
- **Closest at the parts in scope:** U3 pad 2, 0.250 mm at (169.70, 88.00). The via at (133.15, 81.15) under the body of U1 is covered and 0.425 mm from the land.
- **Back side:** 18 vias lie in round test pads, open on the back and covered on the front. No paste is printed there, and each is at least 0.295 mm from any front opening, so no joint can lose solder. JLCPCB states no objection to this.
- **Lands soldered by hand or through a slot** (J6, J1 shell): nearest via 0.93 mm.
- **Non-plated holes:** J1 pegs 0.220 mm to the lands A1 and A12; U11 sound port 0.262 mm to its solder ring; mounting and keyhole openings 0.25 mm or more to any copper. JLCPCB's minimum is 0.2 mm. Solder does not wet these holes.
- **J1 shell slots** take paste on purpose, see 4.4.

## 7. How ground and supply lands are joined

| Land | Join on the ordered copper |
|---|---|
| D6 pad 1, pad 2 | one 0.60 mm track each, equal at both ends |
| D5 pad 1 +5V; pad 2 GND | 0.50 mm track; four 0.30 mm spokes |
| D3 pad 1 GND | one 0.40 mm track |
| D1 pads 4 to 6 +3V3 | 0.20 mm tracks |
| U16 pad 1 GND; pad 3 +3V3 | four spokes (0.40 and 3 x 0.30); one 0.20 mm track |
| U1 pad 3 GND | solid, all sides |
| U2 pads 1, 4 GND; pad 3 +5V | solid over 67 % of the edge; 0.30 mm track |
| U3 pad 2 GND; pad 1 +5V; pad 5 | solid, all sides; 2 x 0.40 mm; 0.40 mm |
| U13, U14 pad 7, pad 5 GND | see C4; pad 5 joined to pad 7 by 0.20 mm, as TI asks (p. 3) |
| U13 pad 6 +5V, pad 1; U14 pad 6 +3V3, pad 1 | one 0.30 mm track each |
| J1 A1/B12, A12/B1 GND; VBUS; shell | solid over 62 % of the edge; one 0.40 and one 0.60 mm track; solid |

Whole board: 118 ground lands (17 solid, 39 with spokes, 62 with tracks only). All supply lands are joined by tracks. No ground or supply land is unconnected. No two-terminal part has one end solid in a plane and the other on a thin track. The largest ratio of joined widths is 3.2 at L1 (a heavy inductor), then 2.8 at C42, 2.5 at R3 and 2.4 at D5, all with joins of 1.6 mm or less. So the copper gives no strong push for a part to stand up during soldering. Solid lands exist only at U1, U2, U3, J1, the two buttons and one square of U4. In a convection oven these heat with the board; only hand rework there needs more heat. Full list: `scratch/s08_out.txt`.

## 8. Order files against the board, mask

- All 405 copper lands, 405 mask openings and 403 paste openings on the top side of the Gerbers equal the board file within 0.001 mm. Nothing is missing and nothing is extra.
- Narrowest mask web between openings: 0.15 mm (U2, U7, U13, U14, U15, J5). JLCPCB needs 0.10 mm for green.
- Mask opening to copper of another net: smallest 0.100 mm (D6 to the GND plane), next 0.106 mm (R44). JLCPCB asks for 0.09 mm. U8's single opening is intended and stated in the notes.
- In the ordered top copper no connected area carries two nets.
- No part in scope overlaps another part's outline. The nearest foreign land is 0.525 mm away (U14 to C40).
- All pin 1 and cathode marks of these parts are in the ordered silkscreen, on the correct side.

## 9. Datasheet findings

"Match" means the board or order agrees. Sources are in section 12.

| Part | Value and condition | Page | Status |
|---|---|---|---|
| D6 | pin 1 cathode, marking bar at the cathode | p. 1; SOD128 p. 2 | match |
| D6 | VR 30 V, IF(AV) 2 A, IFSM 50 A (8 ms) | p. 2 | match; about 1.7 V reverse in use |
| D6 | VF typ/max at 25 degC: 250/280 mV at 0.5 A, 275/310 at 1 A, 310/360 at 2 A | p. 4 Table 7 | used in C1 |
| D6 | VF about 0.07 V at 1 mA, 25 degC (typical curve) | p. 5 Fig. 4 | used for the meter test |
| D6 | IR 130 uA typ at 5 V, 25 degC; at 2 V about 0.1 mA at 25 degC and 5 to 6 mA at 85 degC (typical curves) | p. 4; p. 5 Fig. 5 | match for indoor use: this leaks from +5V into +3V3, but R3 + R4 alone draw 6.7 mA from +3V3, so it cannot lift the rail up to about 85 degC (typical values). **Gap:** no maximum at 5 V |
| U16 | pinout without suffix: 1 GND, 2 /RESET, 3 VDD | p. 4 Fig. 6-1; p. 3 | match. Rejected: "R" (1 /RESET, 2 GND) and "V" (3 GND), Fig. 6-3, 6-4 |
| U16 | "A30": 3.08 V, 200 ms; open drain, needs a pull-up | p. 3 Fig. 5-1; p. 26 Table 12-1; p. 18 | match, R6 10 k |
| Q1 | 1 G, 2 S, 3 D | p. 1 | match |
| Q1 | lands are the maker's "recommended minimum pads" | p. 10 | match; an example, no larger pattern required |
| Q1, D2 to D4 | panel maker names Si1308EDL (30 V or more) and MBR0530 (30 V or more, 500 mA or more, 430 mV or less) | panel p. 29 | match; onsemi p. 2: 30 V, 0.5 A, 0.43 V at 0.5 A |
| U1 | 1 IO1, 2 IO2, 3 GND | p. 3 | match; the two IO pins are equal |
| U1 | mask: metal-defined preferred (0.07 max), mask-defined allowed | p. 19 | match; pin 3 uses the allowed option |
| U2 | pin 1 RT to GND = 1.2 MHz | p. 3 | match |
| U2 | pin 7 is SS on TPS62932, at least 6.8 nF required | p. 3; p. 29 | match, C39 10 nF. Rejected: TPS62933P and TPS62933O, power-good on pin 7 |
| U2 | 2 oz copper recommended | p. 40 | departure: 1 oz. A recommendation, not a requirement; heat was not in my scope |
| U3 | fixed version: pin 4 not connected | p. 3 | match. Rejected: adjustable version |
| U3 | input 2.5 to 20 V, absolute maximum 22 V | p. 2 | match at 5 V |
| U13, U14 | GND pin 5 "connect externally to PowerPAD" | p. 3 | match, 0.20 mm track |
| U13, U14 | pad must be soldered | p. 28 note 3 | match, 80 % of TI's paste volume |
| U13, U14 | pad needs a "wide and short" copper path to the plane | p. 21 | **departure**, C4 |
| U13, U14 | vias under the pad optional | p. 29 | match, none used |
| U13, U14 | IN 20 V; OUT, EN, ILIM, /FAULT 7 V absolute maximum | p. 3 | match |
| U13, U14 | limit from TI's equations: R28 330 k gives 240/293/350 mA; R32 330 k with R33 1 M parallel gives 331/390/454 mA (min/typ/max) | p. 16-17 | calculated, used in C4 |
| U13, U14 | 66.5 K/W; shutdown 135 degC in current limit, 155 degC otherwise | p. 4; p. 5, p. 12 | used in C4 |
| D1 | pin numbers: Rev. 2 and 4 differ from Rev. 6 | see C2 | **conflict between revisions**, C2 |
| D1 | suggested lands "for reference only" | Rev. 6 p. 8 | match |
| D1 | reverse voltage limit 5 V | Rev. 6 p. 2 | match, 3.3 V at most even if turned |
| D5 | VRRM 30 V; IFSM 5.5 A | p. 2 | match |
| J1 | contact order, lands, pegs, slots; layout tolerance 0.05 | drawing Rev. A | match, small departures in 4.2 |
| J1 | plug force up to 2.0 kgf, 5 A, 20 V, coplanarity 0.10 | drawing Rev. A | match. **Gap:** no board thickness, stencil or minimum slot fill given |
| U4 | VDD33 absolute maximum 3.6 V | p. 26 Table 6-1 | used in C1 |
| U4 | ground pad soldering "is not a must" | p. 40 | used in C3 |
| U4 | nine squares, 12 vias | p. 44 Fig. 11-1 | match except hole size, C3 |

## 10. Concerns I tested and dropped

- **D6's supplier drawing is a generic SMAF outline, not SOD128.** Polarity, centre and direction are right, and the ordered part number is right. Only the drawn lands are shorter. No effect.
- **Q1 and U1 use the same footprint name with different lands.** Each was measured on its own; each equals its own maker's drawing.
- **J1's placement point is 1.394 mm away from the footprint's origin.** That is intended: the supplier drawing has another origin. With the ordered point the shell legs land within 0.031 mm and the pegs within 0.010 mm.
- **U1's silkscreen triangle sits between pins 1 and 2.** U1 fits only one way.
- **Bare plane under U1 pin 3 and U3 pin 2.** The opening is exactly the land, so solder cannot spread.
- **Paste apertures too small to release.** Smallest area ratio in scope is about 1.0 at 0.10 mm, well above the usual 0.66.

## 11. What I could not check

- JLCPCB's internal machine library. I had only its public drawings, so the placement picture is a needed step.
- Nexperia and Everlight originals: the sites refused or had no file. I used distributor copies. A revision newer than Everlight Rev. 6 may exist; JLCPCB's page for C264519 links to a file that is no longer there.
- HRO's drawing exists for me only as LCSC's copy.
- JLCPCB publishes no figure for the mask strip beside a tented hole and none for mask alignment.
- J1's solder fill and strength are estimates. There is no maker's limit to compare with.
- No board, stencil, reel or sample was seen. Stock was not checked.
- Lands and pinouts of other parts (U4 to U8, U11, U12, U15, J5, J6) are outside this assignment. For them I checked only holes, mask, joins and order files.

## 12. Sources

Parts:
- PMEG3020EP, 1 January 2023, LCSC copy: https://datasheet.lcsc.com/datasheet/pdf/db3c26fb8168b3dcc21e766ca91fcf60.pdf?productCode=C513108
- Nexperia SOD128 package, 14 June 2017, mirror: https://sigma.octopart.com/138897360/technical_drawing/Nexperia-PMEG4030EP.pdf
- TLV803E, SLVSES2J, May 2021: https://www.ti.com/lit/ds/symlink/tlv803e.pdf
- Si1308EDL, document 63399, S14-1997 Rev. C, 6 October 2014: https://www.vishay.com/docs/63399/si1308edl.pdf
- TPD2E2U06-Q1, SLLSEJ9E, October 2022 (package drawing 4220745/F): https://www.ti.com/lit/ds/symlink/tpd2e2u06-q1.pdf
- TPS62932, SLUSEA4D, August 2022: https://www.ti.com/lit/ds/symlink/tps62932.pdf
- SGM2210, Rev. B.2, October 2025: https://www.sg-micro.com/rect/assets/6bb1abb1-c17e-4934-9e77-2645d4f07767/SGM2210.pdf
- TPS25200, SLVSCJ0F, July 2025: https://www.ti.com/lit/ds/symlink/tps25200.pdf
- MBR0530T1/D, Rev. 9, October 2024: https://www.onsemi.com/pdf/datasheet/mbr0530t1-d.pdf
- Everlight 19-337, DSE-0002657, Rev. 2: https://static.mercateo.com/11/6996b3ad28464d939bc17e037ed63c99/pdf/19-337-R6GHBHC-A01-2T_eng_tds.pdf?v=324
- same, Rev. 4: https://datasheet.chipsmall.com/19-337-R6GHBHC-A01-2T/196125.pdf
- same, Rev. 6: https://static.chipdip.ru/lib/601/DOC012601422.pdf
- HRO TYPE-C-31-M-12, drawing Rev. A, 8 December 2020, LCSC copy: https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf?productCode=C165948
- ESP32-C6-WROOM-1, v1.4: https://documentation.espressif.com/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf
- GDEY0213B74 specification: supplied, `mechanical/GDEY0213B74-specification-2021-03-17.pdf`

JLCPCB (read 25 December 2026):
- [J1] via covering, updated 10 November 2026: https://jlcpcb.com/help/article/pcb-via-covering
- [J2] board capabilities: https://jlcpcb.com/capabilities/pcb-capabilities
- [J3] placement file, updated 9 September 2026: https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly
- [J4] PCB Assembly FAQs Part 2, updated 9 September 2026: https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2

## 13. Evidence files in `scratch/`

`holes_all.csv` every hole, both measurements; `s03_out.txt` placement reconstruction; `s08_out.txt` joins; `s10_out.txt` order files against board; `s11_out.txt` marks and directions; `s12_out.txt` mask to copper; `s14_out.txt` hand-soldered lands; `s*.py`, `gbr.py` the programs; `dl/` the downloaded sources. No supplied file was changed and nothing was committed.
