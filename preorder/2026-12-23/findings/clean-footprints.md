# Blind review result: USB connector J1, D6, U16 and the small parts Q1, U1, U3, U13, U14, D1

Area: footprints, pinouts, placement and mechanical seating. Batch: 5 boards, 2 of them assembled. Finished 2026-12-24.

## 1. Result

**All nine parts are right as built and right as ordered.** I rebuilt the position of every terminal from the placement file and the supplier's own drawing. Each one lands on the pad that carries its function. No pin, polarity, rotation or land is wrong, and no absolute maximum is passed in the intended use. I found no safety hazard in this area.

**Findings: A 0, B 1, C 3.** None needs a change of the order files. B1 concerns the printed case. C1 is worth one extra sentence in the assembly remark.

| ID | Finding | Smallest action |
|---|---|---|
| B1 | The case opening at J1 leaves 0.03 mm under the largest USB-C plug body the standard allows | Lower the back shell's rim there by 0.3 to 0.5 mm, or use a cable with a body up to about 6 mm high |
| C1 | D6 is ordered the right way round, but it is the one part here whose reversal would damage the whole unit (about 4.7 V on the 3.3 V rail), and the order remark does not name its direction | Look at D6's band on the placement picture and on each board before first power |
| C2 | D1's pads carry the pin numbers of an old Everlight drawing; the newer drawing numbers the same terminals differently | Judge D1 by its cathode marks, not by pin number |
| C3 | The maker-specific lands of Q1, U1 and U3, and J1's solid ground connection, exist only in the board file | After the order, save them as own footprints |

| Part | Verdict | What decides it |
|---|---|---|
| J1, TYPE-C-31-M-12 | right as built and ordered | Contacts, peg holes and slots follow HRO's layout. Overhang 0.48 mm, HRO 0.49 mm. The fit of the two pegs cannot be proven from HRO's tolerances (section 9) |
| D6, PMEG3050EP | right as built and ordered | Cathode on +5V, at the end facing J1 |
| U16, TLV803EA30DBZR | right as built and ordered | This order code has pin 1 = GND, as on the board |
| Q1, SI1308EDL-T1-GE3 | right as built and ordered | Gate, source and drain sit as in the panel maker's circuit |
| U1, TPD2E2U06DCKR | right as built and ordered | Single lead is GND and faces J1 |
| U3, SGM2210-3.3XN5G/TR | right as built and ordered | Three-lead side toward the top edge, pin 1 (IN) on the right |
| U13, TPS25200DRVR | right as built and ordered | Pin 1 (OUT) upper right |
| U14, TPS25200DRVR | right as built and ordered | Pin 1 (OUT) lower right |
| D1, 19-337/R6GHBHC-A01/2T | right as built and ordered | Cathodes toward the top edge: blue right, red middle, green left |

Coordinates in this report are millimetres in the board frame of `mechanical/DIMENSIONS.md`: x from the module end, y down from the top edge, seen from the component side, z up from the component side.

## 2. Findings

### B1 (B): the case opening at J1 leaves 0.03 mm under the largest permitted plug body

- **Anchor:** `mechanical/front-shell.step`, opening x 26.55 to 39.55, z −1.6 to 5.6, through the wall from y 34.3 to 36.3. Its lower edge is the rim of `mechanical/back-shell.step` at z −1.6. J1 is centred at x 33.05.
- **Source:** USB Type-C Specification R2.0, Figure 3-3, p. 47: plug body up to 12.35 x 6.5 mm. HRO drawing: height 3.26, shell opening 2.56 high, shell 8.94 wide outside and 8.34 inside.
- **Calculation:** the shell is (8.94 − 8.34) / 2 = 0.30 thick, so the connector's axis lies 3.26 − (2.56 + 0.60) / 2 = 1.68 above the board. The rim is 1.68 + 1.60 = 3.28 below the axis; half the plug body is 3.25. That leaves 0.03 mm below, against 0.67 mm above and 0.325 mm at each side. The body must enter the opening: with the plug seated it starts at about y 34.93, which is 1.37 mm inside the outer face of the wall (plug length 6.65, Figure 3-3; receptacle depth 6.20, Figure 3-1, p. 42; J1's front at y 34.48).
- **Why it could fail:** 0.03 mm is the best case, with the board against the front posts (z 0.0). The case lets it drop 0.1 mm to the back posts (z −1.7), and then the largest plug body overlaps the rim by 0.07 mm. J1's height has another ±0.10, and both shells are printed.
- **Evidence against:** a plug body up to about 6 mm high keeps about 0.2 mm even with the board at its lowest. A thicker one can lift the board back by its play. Bench use has no case.
- **Harm and exposure:** harmless loss of fit. A thick plug rubs or does not seat fully. It shows when the cable is first plugged into the closed case, before unattended use. Each printed case is affected on its own; boards and order are not.
- **Smallest correction:** lower the back shell's rim by 0.3 to 0.5 mm between x 26.55 and 39.55. The vents below start at z −2.9, so at least 0.8 mm of wall remains. Normal use is not affected. The alternative is a cable with a lower body.

### C1 (C): D6's direction is right but not named in the order

- **Anchor:** D6 pad 1 (cathode, +5V) at (42.100, 13.400), pad 2 (anode, +3V3) at (42.100, 9.000); `fab/climasense-2.0-cpl.csv` line 49, rotation 90; `order/ORDER.md` line 28, which fixes the physical direction of U1 and U3 only.
- **As ordered it is correct.** The finding covers only a rotation changed at the assembler, by hand or in a library that differs from the drawing supplied here.
- **Effect if turned by 180°:** D6 would conduct from +5V to +3V3 at first power. Its forward voltage is at most 0.275 V at 1 A and 25 °C (Nexperia Table 7, p. 4), so +3V3 would sit at about 4.7 V. The module U4 allows 3.6 V (Espressif v1.4, Table 6-1, p. 26).
- **Harm and exposure:** a shared defect, because both units come from the same placement run. The module and other 3.3 V parts would be overstressed, and repair is not practical. It is not a safety hazard: 5 V, behind the input switch U15, under supervision. Exposure begins with first power.
- **Evidence against:** placement file, supplier drawing and JLCPCB's rotation rule agree. The same rule places ten other turned parts of this board correctly (section 5). Placement confirmation is switched on (`ORDER.md` line 18).
- **Check:** on the placement picture, and on each board before first power, D6's printed band must be at the end facing J1, beside the silkscreen bar at y 14.55. If it is not, do not apply power and have the part turned. This is in time, because damage starts only with power. A functional test would be too late.
- **If the band cannot be read:** with the board unpowered, use the meter's diode test across D6's two lands in both directions. The lower reading, near 0.05 V, must come with red on the land away from J1 and black on the land nearer J1. The value is my estimate from Figure 5; the comparison of the two directions is what counts.
- **Optional correction:** add to the assembly remark: "D6 (SOD128, C50603): the cathode band faces the USB connector J1 at the bottom edge, next to the silkscreen bar." It costs nothing and changes no recommended value.

### C2 (C): D1's pad numbers follow an old Everlight drawing

- **Anchor:** D1 pads 1 to 6, footprint `climasense:LED_RGB_Everlight_19-337_1.6x1.6mm`; CPL line 44.
- **Source:** Everlight Rev. 2 (07-May-2010), p. 2: cathodes 1 blue, 2 red, 3 green; anodes 4, 5, 6. Everlight Rev. 6 (25-Nov-2016, DSE-0002657), p. 8: cathodes 2 blue, 4 red, 6 green; anodes 1, 3, 5. The terminals themselves are in the same places. The board and the supplier's drawing use the Rev. 2 numbers with the Rev. 6 lands.
- **Trigger:** somebody inspects or reworks D1 by pin number with the current data sheet. Its pin 1 is the blue anode; the board's pad 1 is the blue cathode.
- **Harm and exposure:** harmless loss of function in one unit. Turned by 180° the LED stays dark with 3.3 V in reverse, and 5 V is allowed (Rev. 6, p. 2). It can be reworked.
- **Evidence against:** JLCPCB places by position, and its drawing has the same numbers as the board.
- **Would a test catch it:** yes. With the status LED enabled the firmware shows red, green, blue and white at every start (`firmware/main/main.cpp:257-264`, called at `:736-738`).
- **Smallest correction:** inspect by the marks: D1's two cathode tabs face the top edge. A note in the footprint can follow in a later revision.

### C3 (C): maker-specific lands exist only in the board file

- **Anchor:** Q1 and U1 both name `Package_TO_SOT_SMD:SOT-323_SC-70`, U3 names `Package_TO_SOT_SMD:SOT-23-5`; J1 pads A1, B12, A12, B1 and the four shell legs.

| Part | Pads on the board (size, position from centre) | Pads in the KiCad library under that name |
|---|---|---|
| Q1 | 0.648 x 0.559 at ±0.895 / ±0.623 | 0.925 x 0.450 at ±0.887 / ±0.650 |
| U1 | 0.950 x 0.400 at ±1.100 / ±0.650 | the same library footprint as Q1 |
| U3 | 0.990 x 0.690 at ±1.295 / ±0.950 | 1.325 x 0.600 at ±1.137 / ±0.950 |
| J1 | same lands; ground pads and shell legs joined solidly to the copper area | same lands; connection type left to the default |

- **Trigger:** "Update footprints from library" in KiCad would replace the maker's lands and mask settings with the standard ones. The design rule check already lists 130 `lib_footprint_mismatch` warnings, so these differences do not stand out.
- **Harm and exposure:** none in this order; the board file and the Gerbers carry the right lands. The risk is a later revision.
- **Smallest correction:** after the order, save the four as own footprints in `hardware/lib/climasense.pretty` and point the parts to them. No land changes.

## 3. Inputs and inherited hints

I used only `CONTEXT.md`, `order/`, `fab/`, `hardware/`, `mechanical/`, `firmware/` and `supplier-footprints/` of this folder, plus the primary sources in section 14. No project guide, repository file, earlier report or other reviewer's input was opened. Two repository instruction files were loaded into my session automatically; they hold no engineering facts.

The supplied files contain earlier conclusions. I noted them first and then measured without relying on them:

- `order/ORDER.md` lines 24 and 28: J1's lands follow HRO, its rings are 0.20 instead of 0.15 mm, the paste at its legs is enlarged and partial filling is accepted; directions of U1 and U3; mask expansion per part.
- `hardware/climasense.kicad_dru` names clearances at J1's peg holes and plated holes.
- Footprint names point at maker drawings, for example `TI_DBZ0003A_Reset`.
- `hardware/pads.txt` is a prepared measurement. My own measurement of the board file and of the Gerbers agrees with it.
- `CONTEXT.md` mentions an earlier board revision that is outside this review.

## 4. Intended operation

The unit gets 5 V through J1 and runs permanently. J1 shows 5.1 kΩ to ground on both CC pins (R1, R2), so a USB-C source turns on in either plug direction. The input switch U15 feeds +5V, and the converter U2 makes +3V3.

**Start-up.** U16 holds the module's reset line /EN low until +3V3 has been above about 3.12 V (3.08 V plus 1.2 % typical hysteresis) for 200 ms. Meanwhile R21 and R15 (100 kΩ to ground) hold /SENS_EN and /RADAR_EN low, so U3, U14 and U13 stay off. The firmware first keeps them low (`firmware/components/board/src/board.cpp:306-327`) and raises them later (`:452-469` for the sensors, `:538-560` for the radar). R18 keeps Q1 off until the panel drives its gate.

**Recovery.** After a supply dip U16 resets the module again without help. The RESET button SW1 pulls the same line. At power-off D6 conducts as soon as +5V falls below +3V3, so the 3.3 V side never stays much above the 5 V side.

**Margins in this area.** J1 is rated 5 A and 20 V, against at most 3 A at 5 V. D6 blocks 1.7 V of its 30 V. U13 and U14 allow 20 V at IN and 7 V at the other pins. Q1 is a 30 V part, as the panel maker asks.

**Exposure.** The first two units are powered on the bench under supervision after unpowered checks. Unattended use starts only after a separate release.

## 5. Terminals: function, net and position as placed

**Method.** I took each supplier drawing (`supplier-footprints/`), turned it by the rotation in the placement file, moved it to the placement position and compared it with the pads in the board file. JLCPCB defines positive rotation as counter-clockwise ([help page](https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly)). I did not rely on that page alone: for D1, D2, D5, D6, F1, J5, L1, U2, U6, U13 and U16, which are placed at 90° or 270°, counter-clockwise rotation puts every terminal within 0.11 mm of its pad, while clockwise rotation misses by 1.6 to 11.9 mm. The two other turned parts, U4 and U11, also fit far better counter-clockwise (3.5 against 24.1 mm and 0.5 against 3.1 mm). Their remaining offsets are outside my area.

The function column is the supplier's name. It equals the maker's drawing for every terminal. All maker pinouts were read from top views; section 6 names the figures.

**J1**, order line 15, C165948, CPL line 51 (33.050, 29.406, 0°). The 0.198 mm at the contacts is not a misplacement: the supplier draws longer lands (1.30 instead of 1.14) further from the edge, while the part itself is located by its pegs, and those match within 0.010 mm.

| Terminal | Function | Net | Board pad x, y | Supplier terminal as placed x, y | Offset |
|---|---|---|---|---|---|
| A1/B12 | GND | GND | 29.850, 27.130 | 29.850, 26.932 | 0.20 |
| A4/B9 | VBUS | /VBUS | 30.650, 27.130 | 30.650, 26.932 | 0.20 |
| B8 | SBU2 | open | 31.300, 27.130 | 31.300, 26.932 | 0.20 |
| A5 | CC1 | /CC1 | 31.800, 27.130 | 31.800, 26.932 | 0.20 |
| B7 | DN2 | /USB_DN | 32.300, 27.130 | 32.300, 26.932 | 0.20 |
| A6 | DP1 | /USB_DP | 32.800, 27.130 | 32.800, 26.932 | 0.20 |
| A7 | DN1 | /USB_DN | 33.300, 27.130 | 33.300, 26.932 | 0.20 |
| B6 | DP2 | /USB_DP | 33.800, 27.130 | 33.800, 26.932 | 0.20 |
| A8 | SBU1 | open | 34.300, 27.130 | 34.300, 26.932 | 0.20 |
| B5 | CC2 | /CC2 | 34.800, 27.130 | 34.800, 26.932 | 0.20 |
| B4/A9 | VBUS | /VBUS | 35.450, 27.130 | 35.450, 26.932 | 0.20 |
| B1/A12 | GND | GND | 36.250, 27.130 | 36.250, 26.932 | 0.20 |
| Front left leg | shell | GND | 28.725, 31.880 | 28.725, 31.880 | 0.00 |
| Rear left leg | shell | GND | 28.730, 27.670 | 28.725, 27.700 | 0.03 |
| Rear right leg | shell | GND | 37.370, 27.670 | 37.375, 27.700 | 0.03 |
| Front right leg | shell | GND | 37.375, 31.880 | 37.375, 31.880 | 0.00 |
| Left peg | locating | none | 30.160, 28.200 | 30.150, 28.200 | 0.01 |
| Right peg | locating | none | 35.940, 28.200 | 35.950, 28.200 | 0.01 |

**All other parts.** Order lines in `fab/climasense-2.0-bom.csv`: D1 11, D6 13, Q1 19, U1 44, U3 46, U13 and U14 54, U16 56. The supplier's part number equals the ordered one in every case.

| Pad | Function | Net | Board pad x, y | Supplier terminal as placed x, y | Offset |
|---|---|---|---|---|---|
| D6.1 | K | +5V | 42.100, 13.400 | 42.100, 13.400 | 0.00 |
| D6.2 | A | +3V3 | 42.100, 9.000 | 42.100, 9.000 | 0.00 |
| U16.1 | GND | GND | 31.550, 5.600 | 31.550, 5.650 | 0.05 |
| U16.2 | RESET# | /EN | 29.650, 5.600 | 29.650, 5.650 | 0.05 |
| U16.3 | VDD | +3V3 | 30.600, 7.700 | 30.600, 7.650 | 0.05 |
| Q1.1 | G | /EPD_GDR | 58.696, 25.623 | 58.600, 25.650 | 0.10 |
| Q1.2 | S | /EPD_RESE | 58.696, 24.377 | 58.600, 24.350 | 0.10 |
| Q1.3 | D | /EPD_SW | 56.905, 25.000 | 57.000, 25.000 | 0.10 |
| U1.1 | IO1 | /USB_DN | 33.150, 20.100 | 33.150, 20.250 | 0.15 |
| U1.2 | IO2 | /USB_DP | 31.850, 20.100 | 31.850, 20.250 | 0.15 |
| U1.3 | GND | GND | 32.500, 22.300 | 32.500, 22.150 | 0.15 |
| U3.1 | IN | +5V | 70.650, 27.105 | 70.650, 27.300 | 0.20 |
| U3.2 | GND | GND | 69.700, 27.105 | 69.700, 27.300 | 0.20 |
| U3.3 | EN | /SENS_EN | 68.750, 27.105 | 68.750, 27.300 | 0.20 |
| U3.4 | NC | open | 68.750, 29.695 | 68.750, 29.500 | 0.20 |
| U3.5 | OUT | +3V3_SENS | 70.650, 29.695 | 70.650, 29.500 | 0.20 |
| U13.1 | OUT | /RADAR_5V | 78.600, 29.425 | 78.600, 29.372 | 0.05 |
| U13.2 | ILIM | /RADAR_ILIM | 77.950, 29.425 | 77.950, 29.372 | 0.05 |
| U13.3 | FAULT# | open | 77.300, 29.425 | 77.300, 29.372 | 0.05 |
| U13.4 | EN | /RADAR_EN | 77.300, 31.375 | 77.300, 31.428 | 0.05 |
| U13.5 | GND | GND | 77.950, 31.375 | 77.950, 31.428 | 0.05 |
| U13.6 | IN | +5V | 78.600, 31.375 | 78.600, 31.428 | 0.05 |
| U13.7 | EP | GND | 77.950, 30.400 | 77.950, 30.400 | 0.00 |
| U14.1 | OUT | /RADAR_3V3 | 75.000, 6.000 | 75.053, 6.000 | 0.05 |
| U14.2 | ILIM | /ILIM_3V3 | 75.000, 5.350 | 75.053, 5.350 | 0.05 |
| U14.3 | FAULT# | open | 75.000, 4.700 | 75.053, 4.700 | 0.05 |
| U14.4 | EN | /SENS_EN | 73.050, 4.700 | 72.997, 4.700 | 0.05 |
| U14.5 | GND | GND | 73.050, 5.350 | 72.997, 5.350 | 0.05 |
| U14.6 | IN | +3V3 | 73.050, 6.000 | 72.997, 6.000 | 0.05 |
| U14.7 | EP | GND | 74.025, 5.350 | 74.025, 5.350 | 0.00 |
| D1.1 | -B | Net-(D1-BK) | 9.025, 4.925 | 9.025, 4.900 | 0.03 |
| D1.2 | -R | Net-(D1-RK) | 8.300, 4.850 | 8.300, 4.850 | 0.00 |
| D1.3 | -G | Net-(D1-GK) | 7.575, 4.925 | 7.575, 4.900 | 0.03 |
| D1.4 | +B | +3V3 | 9.025, 6.275 | 9.025, 6.300 | 0.03 |
| D1.5 | +R | +3V3 | 8.300, 6.350 | 8.300, 6.350 | 0.00 |
| D1.6 | +G | +3V3 | 7.575, 6.275 | 7.575, 6.300 | 0.03 |

The offsets up to 0.20 mm at U3, U1 and Q1 come from different land sizes in the two drawings. They are symmetrical about the part's centre, so the part itself sits in the middle.

**What a correct board looks like,** seen from the component side with the push buttons at the top. At all parts except J1, which has no such mark, the supplier's polarity dot and the printed mark on the board stand at the same terminal.

| Part | Look for |
|---|---|
| J1 | Opening over the bottom edge, shell flat on the board, all four legs in their slots |
| D6 (marked A7) | Band at the end facing J1, beside the silkscreen bar |
| U16 | Single lead toward the bottom edge |
| Q1 (marked KG) | Single lead toward the module end |
| U1 | Single lead toward J1 |
| U3 (marked MWD..) | Side with three leads toward the top edge, pin 1 on the right at the triangle |
| U13 | Pin-1 dot upper right |
| U14 | Pin-1 dot lower right |
| D1 | Both cathode tabs toward the top edge |

## 6. Lands, mask and paste against the maker's drawing

| Part | Maker's drawing and view | Maker's lands | Board lands | Mask opening per side | Paste |
|---|---|---|---|---|---|
| J1 | HRO Rev. A, "Recommend P.C.B layout (component side)" | 4 of 0.60 and 8 of 0.30 wide, 1.14 long | equal | 0 | Contacts 1:1; legs in section 7 |
| D6 | Nexperia Table 2, p. 1 (pins); Figure 14, p. 8 (footprint) | 1.4 x 2.1, centres 4.4 apart | equal | 0.10, as Nexperia | 1.2 x 1.9, as Nexperia |
| U16 | TI Figure 6-1, p. 4, top view; DBZ0003A, p. 42 to 44 | 0.6 x 1.3, pitch 1.9, rows 2.1 apart | equal | 0.07 (TI: 0.07 at most) | 1:1 |
| Q1 | Vishay p. 1, top view; AN826, p. 10 | 0.559 x 0.648, overall 2.438 x 1.803 | equal | 0.05 | 1:1 |
| U1 | TI p. 3, top view; DCK0003A, p. 20 to 22 | 0.95 x 0.40, pitch 1.3, rows 2.2 apart | equal | 0.05; pad 3 none | 1:1 |
| U3 | SG Micro p. 3, top view; p. 14 | 0.99 x 0.69, pitch 0.95, rows 2.59 apart | equal | 0.05; pad 2 none | 1:1 |
| U13, U14 | TI Figure 4-1, p. 3, top view; DRV0006A, p. 28 to 30 | Pins 0.45 x 0.30, pitch 0.65; centre pad 1.0 x 1.6 | equal | 0.05 | Pins 0.495 x 0.345 at 0.10 mm, which is TI's volume; centre pad two openings 1.0 x 0.7, 80 % of TI's volume |
| D1 | Everlight Rev. 6, p. 8, "Top" and "Recommend soldering pad" (for reference only) | Corners 0.55 x 0.40, middle 0.70 x 0.50, gap 0.8, pitch 0.725 | equal | 0.05 | 1:1 |

- The Gerber flashes for copper, mask and paste have the same positions and sizes as the board file for all nine parts. The mask values are those the PCB remark states.
- Narrowest mask web: U13 and U14 0.15, D1 0.175, J1 0.20, U3 0.21 mm. JLCPCB needs 0.10.
- Smallest distance from a mask opening to copper of another net: 0.10 mm at D6. JLCPCB needs 0.09.
- Printing keeps at least 0.15 mm from every mask opening of these parts.

## 7. J1: holes, slots, pegs, legs, seating and overhang

| Feature | HRO drawing (layout ±0.05) | Board and order files | Result |
|---|---|---|---|
| Contact order | A1/B12 at the left to B1/A12 at the right, board edge at the bottom | same, not mirrored | right |
| Contact spacing | 6.40, 4.80, 3.50, 2.50, 1.50, 0.50 | equal | right |
| Peg holes | two Ø0.60, 5.78 apart, 0.50 beyond the lands | two Ø0.60 unplated at (30.160, 28.200) and (35.940, 28.200) | right |
| Pegs | two Ø0.50, 5.78 apart | 0.05 of play on each side | right at nominal size; see section 9 |
| Rear slots | 0.60 x 1.70, 8.65 apart, centre at y 27.70 | 0.60 x 1.70, 8.64 apart, centre at y 27.67 | 0.03 off, inside ±0.05 |
| Front slots | 0.60 x 1.40, 8.65 apart, centre at y 31.88 | equal | right |
| Copper rings | 0.15 wide | 0.20 wide | wanted departure; JLCPCB makes no less than 0.18 |
| Rear legs | 1.10 x 0.30, 8.64 apart, centre 6.77 from the front | play 0.34 toward the contacts, 0.26 toward the edge, 0.15 sideways | fits |
| Front legs | 0.80 x 0.30, centre 2.60 from the front | play 0.30 both ways, 0.15 sideways | fits |
| Leg length | 1.01 below the seating plane | ends 0.59 above the underside of a 1.60 board; 0.43 at 1.44 and 0.75 at 1.76 | nothing protrudes; the joint is inside the slot |
| Contact feet | tips 0.40 ±0.10 behind the body | land reaches 0.17 past the tip (0.07 to 0.27) and 0.15 behind the heel | right |
| Board edge | 5.79 from the peg line, so y 33.99 | y 34.00 | right |
| Overhang | 6.28 − 5.79 = 0.49 | 0.48; 0.28 to 0.68 with JLCPCB's ±0.2 routing | right; `ORDER.md` says 0.5 |
| Height | 3.26 | 0.29 below the bracket rib above it | fits |

**Seating.** The shell's underside is 0.10 mm above the contact plane. No silkscreen and no track or via of another net lies under the shell on the top side, so nothing stops it from sitting flat.

**Leg tolerances.** Lengthwise the rear legs need 0.25 mm of the 0.26 mm available and the front legs 0.22 of 0.30 (root sum of squares of HRO's and JLCPCB's tolerances). Sideways they need 0.11 of 0.145. The plain sum of all extremes is larger than the play in each case. HRO's own layout has the same property.

**Solder at the legs.** The order prints 1.00 x 3.00 mm at each rear leg and 1.525 x 1.85 mm at each front leg. At 0.10 mm and half metal by volume this fills about 0.24 and 0.27 mm of the 1.01 mm legs, roughly a quarter. The supplier's default pattern on its wider 0.80 mm slots would give 14 to 16 %. The order declares and accepts partial filling and asks for an inspection of all four legs on each board, which is the right check: a leg that is not wetted shows before the cable first pulls on it. By my estimate four such joints hold about 75 N; HRO gives at most 19.6 N to pull the plug out.

**Distances.** Slot edges to copper of other nets: at least 0.395 mm (/SENS_EN on the back); JLCPCB asks for 0.28 and recommends 0.35. Peg holes to copper: at least 0.22 mm; JLCPCB asks for 0.20. The nearest foreign paste is 0.40 mm from the front right leg (C46 pad 1). A bridge there would only bypass one of the two capacitors in series.

## 8. What happens electrically as ordered

| Part | Placed as ordered | If it were turned by 180° |
|---|---|---|
| J1 | Power and USB data work in both plug directions: A6 and B6 go to IO13 (D+), A7 and B7 to IO12 (D−). SBU pins open, shell on GND | Not possible, pegs and legs prevent it |
| D6 | Blocks 1.7 V in use. At power-off it holds +3V3 within 0.275 V of +5V at 1 A, 25 °C. SG Micro allows U3's enable pin only VIN + 0.3 V, so a diode with this low a forward voltage is needed | Would put about 4.7 V on every 3.3 V part, on both units (C1) |
| U16 | Releases reset 200 ms after +3V3 is good | Not possible without visibly missing the pads |
| Q1 | Switches the panel's boost circuit as in the panel maker's drawing: gate to GDR with 1 MΩ, source to RESE with 2.2 Ω, drain to the 47 µH coil | Not possible without visibly missing the pads |
| U1 | Clamps D− and D+ to GND, 5.5 V stand-off | Not possible without visibly missing the pads |
| U3 | 3.3 V for the sensors once /SENS_EN is high. Pin 4 is open, as the maker's fixed version has no connection there | No supply, sensors stay dead, no damage expected |
| U13 | 5 V for the radar once /RADAR_EN is high, limited to about 0.3 A by 330 kΩ (scaled from TI's 33 kΩ row, p. 4) | No supply; the open FAULT pin sees 5 V of its 7 V; radar dead, no damage expected |
| U14 | 3.3 V for the radar once /SENS_EN is high, limited to about 0.4 A by 330 kΩ parallel to 1 MΩ | As U13 |
| D1 | Common anodes on +3V3, lit when the pin is low: IO22 red, IO21 green, IO23 blue. This matches `pins.h` line 110 and the inverted output in `led.cpp:42` | Dark, no damage expected (C2) |

**D6's leakage current.** D6 is a 5 A diode with a low forward voltage, so it leaks noticeably from +5V into +3V3 all the time. If the converter U2 does not pull its output down at light load, the rail could rise, so I checked the balance.

- Nexperia Figure 5 (typical) gives about 0.22 mA at 25 °C and 13 mA at 85 °C at 1.7 V.
- The feedback divider R3 + R4 (470 Ω + 150 Ω) always draws 5.3 mA, and a running module draws much more.
- With the module held in reset, +3V3 would reach 3.6 V only with D6 at about 74 °C. For a diode as leaky as the data sheet's maximum allows (3.1 times typical) it would be about 57 °C.
- Indoor use with short resets stays below that, so this is right. **R3 and R4 must stay this low in later revisions:** larger values would remove the margin.

## 9. Missing evidence, not defects

1. **Fit of J1's pegs.** HRO leaves 0.05 mm on each side (Ø0.50 in Ø0.60). HRO's general tolerances (±0.10 on the peg, ±0.15 on the spacing) and JLCPCB's (hole +0.13/−0.08, position ±0.075) add up to 0.12 mm as root sum of squares and 0.24 mm as plain sum. Even a board made exactly within HRO's own ±0.05 would need 0.10 mm. The drawing therefore cannot prove the fit for any board.
   - Evidence for it: this is the maker's layout, and the supplier's drawing has the same Ø0.60 holes at 5.80 spacing.
   - If a peg did not enter, J1 would sit visibly high and its contacts would be open: harmless, and visible before power.
   - The order already asks for J1 to be seated flat by both pegs and four legs. That is the right check; no change is needed.
2. **J1's contacts against the stencil.** HRO allows 0.10 mm of unevenness and names no stencil thickness. The order's stencil is 0.10 mm. A contact at the limit could stay open. The feet are visible behind the body and can be touched up.
3. **HRO gives no** paste pattern, board thickness or peg length. From the front view the pegs scale to about 0.56 mm, less than the legs.
4. **D6 leakage:** no maximum below 30 V or above 25 °C. The bounds in section 8 rest on typical curves.
5. **Everlight:** which drawing revision current stock follows is unknown, and there is no forward voltage limit below 20 mA. Green and blue run at a few milliamperes from 3.3 V, so their brightness may vary between units.
6. **The unpowered checks** planned before first power are mentioned in `CONTEXT.md` but not described. The look at D6 (C1) belongs among them.

## 10. Data sheet findings

| Part | Value and condition | Source | On the board | Status |
|---|---|---|---|---|
| J1 | Rated 5 A, 20 V, −30 to +80 °C | HRO notes 4 and 5 | at most 3 A at 5 V, indoors | match |
| J1 | Reflow 260 °C for 10 s | HRO note 6 | JLCPCB 240 ±5 °C | match |
| J1 | Pull-out force 0.8 to 2.0 kgf | HRO note 3 | leg joints about 75 N (estimate) | match |
| J1 | Ring 0.15 | HRO layout | 0.20 | departure needed by JLCPCB's 0.18 minimum |
| J1 | Unevenness of contacts 0.10 | HRO side view | stencil 0.10 | gap, section 9 |
| J1 | Peg Ø0.50 ±0.10, spacing 5.78 ±0.15 | HRO front view and title block | hole Ø0.60 | gap, section 9 |
| D6 | Pin 1 cathode, band at the cathode | Nexperia Table 2, p. 1 | pad 1 on +5V | match |
| D6 | Reverse voltage 30 V at 25 °C | Table 5, p. 2 | 1.7 V | match |
| D6 | Forward voltage 240 mV typical, 275 mV maximum at 1 A, 25 °C | Table 7, p. 4 | below U3's 0.3 V limit | match |
| D6 | Reverse current 330 µA typical at 5 V; 2.6 mA typical, 8 mA maximum at 30 V; all 25 °C | Table 7, p. 4; Figure 5, p. 5 | absorbed by R3 + R4 | match with a missing bound |
| U16 | No letter after "30" means pin 1 = GND, 2 = RESET, 3 = VDD | TI Table 6-1, p. 5; Table 12-1, p. 26 | same | match |
| U16 | Threshold 3.08 V, delay 200 ms; hysteresis 0.9, 1.2, 1.5 % | Figure 5-1, p. 3; p. 8 | +3V3 is 3.3 V nominal | match |
| U16 | At least 0.1 µF close to VDD | p. 24 | C7, 1 µF, 1.5 mm away | match |
| U16 | Pull-up required, "as close to the pin as possible" | p. 24 | R6, 10 kΩ, 29 mm away | value matches; distance departs from layout advice without a limit. No effect on a slow reset line |
| Q1 | Needs 30 V or more, threshold up to 1.5 V, resistance up to 400 mΩ; Si1308EDL named | panel specification, p. 29 | 30 V; 0.6 to 1.5 V; 185 mΩ at 2.5 V (Vishay p. 1 and 2) | match |
| Q1 | Leads 1.80 to 2.40 across, 2.10 nominal | Vishay 71153, p. 7; AN826, p. 10 | land passes the lead tip by 0.17, or 0.02 at the largest part | match; Vishay calls these the minimum pads |
| U1 | "As close to the connector as possible" | TI p. 3 and 11 | about 6 mm from J1's lands | match, no limit given |
| U1 | Stand-off voltage 5.5 V | TI p. 4 | USB data lines, 3.3 V | match |
| U3 | Pin 4 without connection in the fixed version; marking MWDXX | SG Micro p. 2 and 3 | open | match |
| U3 | Enable at most VIN + 0.3 V | p. 2 | kept by D6 at power-off | match |
| U3 | 2.2 µF or more at IN and OUT, 1 µF effective for stability | p. 3 and 12 | C3 10 µF and C4 4.7 µF, both 1.7 mm away | match |
| U13, U14 | IN 20 V; OUT, EN, ILIM, FAULT 7 V | TI p. 3 | 5 V and 3.3 V | match |
| U13, U14 | Required: 0.1 µF or more at IN, centre pad on ground, limit resistor 33 to 1100 kΩ and close | TI p. 3, 15 and 21 | C34 100 nF at 1.3 mm, C40 1 µF at 1.1 mm; 330 kΩ and 248 kΩ within 2.2 mm | match |
| U13, U14 | Example only: 22 µF at OUT; no minimum given | TI Figure 8-2, p. 14; p. 15 | U13: C35 22 µF at the radar connector; U14: C41 1 µF | U14 departs from an example, not from a requirement |
| U13, U14 | FAULT pull-up only if the output is used; thermal vias optional | TI p. 3; p. 29, note 6 | FAULT open, no vias | match |
| U13, U14 | Stencil example 0.125 mm, 88 % of the centre pad | TI p. 30 | 0.10 mm, 87.5 % | 80 % of TI's volume at the centre pad, full volume at the pins |
| D1 | Pin numbers differ between Rev. 2 and Rev. 6 | Everlight Rev. 2, p. 2; Rev. 6, p. 8 | Rev. 2 numbers | C2 |
| D1 | Reverse voltage 5 V, forward current 25 mA, series resistors required | Rev. 6, p. 2 and 11 | 330 Ω red, 100 Ω green and blue; below 10 mA | match |
| U4 | Supply at most 3.6 V | Espressif v1.4, Table 6-1, p. 26 | basis of C1 | used |
| USB-C | Plug body up to 12.35 x 6.5 | USB Type-C R2.0, Figure 3-3, p. 47 | opening 13.0 x 7.2, off centre by 0.32 in height | B1 |
| JLCPCB | Plated slots from 0.5 wide and twice as long; unplated holes from 0.50; ring from 0.18, 0.25 recommended; mask 1:1 allowed | capability page | 0.60 x 1.40 and 1.70; 0.60; 0.20; 1:1 at J1 | match; the ring is below the recommendation |

## 11. Rejected options

| Option | Why not |
|---|---|
| HRO's 0.15 mm rings at J1 | Below JLCPCB's 0.18 mm minimum |
| JLCPCB's recommended 0.25 mm rings | The rear ring would come within 0.15 mm of the /SENS_EN track on the back, which would have to move |
| Peg holes of 0.65 mm | Gains 0.025 mm on each side, but leaves only 0.195 mm to the ground land (JLCPCB: 0.20) and departs from both HRO and the supplier's drawing |
| Shifting J1 onto the supplier's lands | A 0.198 mm shift; the pegs allow 0.05 |
| The supplier's 0.80 mm wide slots | More room for the legs, but the solder would fill even less |
| A thicker or stepped stencil for J1 | Would work against the small sensor packages that set 0.10 mm |
| Vias under U13 and U14 | Optional for TI. At 0.3 to 0.4 A the switches lose less than 20 mW in normal use |
| TLV803EA30**R**DBZR or **V**DBZR for U16 | Other pin order (1 RESET, 2 GND; or 2 VDD, 3 GND). The order's "Substitutions: none" keeps them out |
| KiCad's standard lands for Q1, U1, U3 | They differ from what the makers recommend for these parts |

## 12. Checked and right

- Order files: 111 references in the parts list and the same 111 in the placement file, no duplicates, all on the top side.
- Connections rebuilt from Gerbers and drill files alone, for the whole board: 85 nets give 85 separate copper areas, no open, no short; all 289 plated holes have copper.
- The netlist exported afresh from the schematic equals `hardware/netlist.net`. KiCad's design rule check with schematic comparison on a copy: 0 errors, 0 unconnected items, 0 differences to the schematic. Of 132 warnings, 130 are library differences (C3) and 2 are J1's printed outline crossing the board edge, which the board maker trims.
- J1's drill files: two unplated holes of 0.600 and four plated slots 0.600 wide, 1.40 and 1.70 long.
- Every printed pin-1 or cathode mark stands at the right terminal.
- The assembly remark's text on U1 and U3 agrees with the makers' drawings, the board and the placement file.

## 13. Not checked

- JLCPCB's live library, placement picture and part direction on the reel. The drawings in `supplier-footprints/` may differ from what the line uses. C1's look at the placement picture covers the one part where a wrong direction would do damage.
- A tolerance JLCPCB applies to round unplated holes in particular; its page gives one value for through-holes.
- No board or part was at hand. Leg strength, solder filling and D6's leakage margin are calculated or estimated.
- The maker's servers were not usable for two parts. Nexperia's site refused the download, so I used its data sheet as hosted by LCSC. Everlight's data sheets came from distributors.
- Circuit design beyond these nine parts, other footprints and the firmware's behaviour are outside my area.

**Note on the supplied folder.** While measuring, I once opened the supplied board file directly. KiCad created and removed a lock file, so the folder `hardware/` itself now shows 2026-12-23 23:34. No supplied file changed: all still carry 12:00:00, and `climasense.kicad_pcb` has SHA-256 `bdfff931e2fed86f1ba26fdece6a832097d1ae9d2131319381df273789857e33`. After that I worked on a copy in `scratch/`.

## 14. Sources

- HRO, TYPE-C-31-M-12, drawing Rev. A, 2020-12-08, 1 sheet: https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf?productCode=C165948
- Nexperia, PMEG3050EP, 1 January 2023: https://datasheet.lcsc.com/datasheet/pdf/937470279fb81970d7c86a3788d96a25.pdf?productCode=C50603
- Texas Instruments, TLV803E, SLVSES2J, May 2021: https://www.ti.com/lit/ds/symlink/tlv803e.pdf
- Vishay, Si1308EDL, document 63399, S14-1997 Rev. C, with outline 71153 and AN826: https://www.vishay.com/docs/63399/si1308edl.pdf
- Texas Instruments, TPD2E2U06, SLLSEG9C, December 2019: https://www.ti.com/lit/ds/symlink/tpd2e2u06.pdf
- SG Micro, SGM2210, REV.A.1, December 2021: https://datasheet.lcsc.com/datasheet/pdf/d589a34f01b8bb9352bea60f52593223.pdf?productCode=C5151474
- Texas Instruments, TPS25200, SLVSCJ0F, July 2025: https://www.ti.com/lit/ds/symlink/tps25200.pdf
- Everlight, 19-337/R6GHBHC-A01/2T, Rev. 6, 25-Nov-2016, DSE-0002657: https://static.chipdip.ru/lib/601/DOC012601422.pdf
- Everlight, 19-337/R6GHBHC-A01/2T, Rev. 2, 07-May-2010: https://static.mercateo.com/11/6996b3ad28464d939bc17e037ed63c99/pdf/19-337-R6GHBHC-A01-2T_eng_tds.pdf?v=324
- Good Display, GDEY0213B74 specification, 2021-03-17, p. 29: supplied in `mechanical/`
- Espressif, ESP32-C6-WROOM-1 data sheet v1.4: https://documentation.espressif.com/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf
- USB Type-C Cable and Connector Specification R2.0, August 2019: https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019.pdf
- JLCPCB, board capabilities and assembly capabilities, read 2026-12-23: https://jlcpcb.com/capabilities/pcb-capabilities and https://jlcpcb.com/capabilities/pcb-assembly-capabilities
- Supplier drawings C165948, C50603, C5218924, C469327, C1855726, C5151474, C128401, C264519: JLCEDA/EasyEDA Official Library (https://lceda.cn/, https://easyeda.com), as supplied in `supplier-footprints/`

My measuring scripts are in `scratch/tools/`; their saved outputs are in `scratch/check/` (`compare.txt` terminals, `conv.txt` rotation direction, `j1stack.txt` J1 tolerances, `d6leak.txt` D6 leakage, `libcmp.txt` library differences, `drc.json` design rule check).
