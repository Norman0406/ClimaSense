# Blind review: placement, soldering, mechanics, order files, case

Scope: checklists §4, §5, §8 (independent part) and §11. Two assembled prototypes, first powered under supervision.
Coordinates are board millimetres (x from the antenna end, y down from the top edge); KiCad = +100 / +60.

**Findings: A 1, B 5, C 3.** Only A1 is to be settled before the order, and it needs a written answer, not a board change.
No wrong pin, polarity, rotation or land was found. No finding is a safety hazard.

## Intended use taken as the basis

Permanent USB supply, wall mounted, sensors open to room air, no washing. JLCPCB Standard PCBA, top side only, one reflow pass, 5 boards of
which 2 are assembled. The owner breaks off the rails, solders the radar by hand, mounts the panel and prints the case. The first power-up is
supervised. Unattended use needs a later release, so a poor solder joint, a wrong orientation or a case misfit shows up on the bench first.

## Findings

### A1. Parts stand closer to milled edges than the assembler's stated minimum

- **Anchor:** `order/ORDER.md:36`; `fab/climasense-2.0-cpl.csv` lines 7, 9, 10, 47, 70, 108-110. Nominal body to milled edge:
  C8 0.75 mm (right edge), R13 1.57 (lower slot), D1 1.7 (notch), C9 1.97 (upper slot), C6 2.3 (notch), U5 2.45 (right edge),
  **U6 2.45 (upper slot)** and **U4 0.3 (left edge; its antenna end overhangs the notch)**. On the long edges, next to the rails:
  U12 1.23; C45, C47 and R46 1.88; C34 2.35; R29 2.43; U6 2.45; J1, SW1 and SW2 overhang.
- **Source:** JLCPCB, Terms and Conditions of JLCPCB Assembly Service, notes on DFM, item 3: "The distance between the body of the components
  and the edge of the board **must** be equal or greater than 2.5mm."
  https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service
- **Priority: A**, only because the assembler states the limit as binding and this board breaks it.
- **Real effect is small.** The rule protects the conveyor clamp and separation. Rails hold the board on the long edges; the slots, notch and short edges
  touch no conveyor and carry no tabs. C8 lies parallel to its edge and C9 parallel to its slot, the lower-stress direction.
  Edge distance does not threaten these parts electrically. The risk is that JLCPCB rejects the order, asks late, or moves parts or tabs.
- **Before the order: yes.** The question now goes out "right after the order" (`ORDER.md:30`), when the terms are already accepted.
- **Smallest correction:** send point 4 of the message to JLCPCB support before paying and keep the written acceptance. Do not move parts.
  Add the two omitted cases: U6 2.45 mm to the upper slot, U4 0.3 mm to the left short edge. State that the long-edge parts rely on the rails.

### B1. J1 shell legs get far too little paste to fill their slots

- **Anchor:** J1 SH pads, `hardware/pads.txt:176,177,180,181` (paste) and `:198-201` (slots 0.6 x 1.4 and 0.6 x 1.7 mm).
- **Calculation:** 0.10 mm stencil. Front opening 1.525 x 1.85 mm and rear opening 1.0 x 3.0 mm give about 0.28-0.30 mm³ of paste, or 0.14-0.15 mm³
  of solder after reflow. The empty slots in a 1.6 mm board hold about 1.2 and 1.5 mm³. Even with the leg inside, only a small part of the barrel fills.
  The legs are 1.01 mm long, so they do not reach the back.
- **Source:** HRO TYPE-C-31-M-12 drawing (LCSC C165948), leg length and slots; `ORDER.md` stencil 0.10 mm.
- **Effect:** weaker hold against cable pull; the cable hangs from this connector on a wall unit. Loss of one unit, repairable. Twelve signal pads and two
  plastic pegs also hold the part, and top fillets still form.
- **Priority: B. Before the order: no.** The assembly remark already asks for solder on all four legs, and hand soldering from the back is possible later.
- **Smallest check:** look at all four slots from the back before the first cable is plugged in. If no solder is visible, fill them by hand from the back.
  This finds the material fault, a loose shell, before load is applied.

### B2. Reflow peak has no margin between JLCPCB's stated range and three sensors' limit

- **Anchor:** U6, U7, U12; `ORDER.md:28,41`.
- **Source:** JLCPCB assembly capabilities, Standard PCBA reflow "240+/-5 °C" (https://jlcpcb.com/capabilities/pcb-assembly-capabilities).
  Sensirion SCD4x v1.7: peak at most 245 °C, at most 30 s, below 60 s above 220 °C. SGP41 v1.0 p.19: 245 °C, up to 30 s.
  Vishay VEML6031X00 rev 1.4: 245 °C peak in the profile.
- **Effect:** the top of JLCPCB's range equals the sensors' limit. An overshoot could shift the CO2 or gas sensor on both boards.
  This is a margin, not a proven violation. The remark names 245 °C for U6/U7 but not U12.
- **Priority: B. Before the order: no.** The limit is already in the remark, and parts placement needs manual confirmation, so production can be held.
- **Smallest check:** ask with A1 whether the profile stays at or below 245 °C on U6, U7 **and U12**, and hold confirmation until answered.

### B3. U11 (microphone) paste is clearly smaller than TDK's suggested pattern

- **Anchor:** `hardware/pads.txt:582-591`.
- **Source:** TDK InvenSense ICS-43434, DS-000069 rev 1.2, p.17, Figures 13 and 14.
- **Comparison:** signal pads 0.439 x 0.361 mm (51 % of the land) against 0.422 x 0.500 mm (67 %). Ring paste, measured in the Gerber,
  0.76 mm² (61 % of the land) against about 0.98 mm² (78 %). Ring gaps about 0.34 mm against 0.10 mm.
- **Effect:** the ring is the acoustic seal as well as the ground pad. Less solder and wider gaps raise the chance of an incomplete ring, which leaks
  sound and shifts level readings. The reduction is even on all pads, area ratios are 0.92-0.99 and no paste is near the port, so opens are unlikely.
- **Priority: B** (maker's suggestion, not a requirement). **Before the order: no.** X-ray of U11 is already ordered.
- **Smallest check:** ask for the U11 X-ray image and look for a closed ring. If the files are reopened for another reason, use Figure 14's pattern.

### B4. Panel window is about 0.45 mm off the active area

- **Anchor:** `mechanical/DIMENSIONS.md:183` (VISIBLE) and `:235` (WINDOW); confirmed in `front-shell.step`
  (narrowest opening x 14.2-63.85, y 3.7-28.5).
- **Source:** GDEY0213B74 specification 2021-03-17, p.7. From the glass edge opposite the tail: 0.45 + 1.45 + 0.40 = 2.30 mm to the viewing area.
  From each long edge: 0.50 + 1.45 + 0.40 = 2.35 mm. VISIBLE uses 1.85 mm on both axes, i.e. the first term was left out.
- **Calculation:** with PANEL at x 12.5, y 2.0 (`:179`), the active area is x 15.20-63.75, y 4.75-28.45. The window leaves 1.0 mm on the left and top, but only
  **0.10 mm on the right and 0.05 mm at the bottom**. The glass tolerance alone is ±0.2 mm and one pixel is 0.194 mm.
- **Effect:** one or two pixel rows or columns can be hidden at the right or bottom, and the picture looks off centre. Harmless.
- **Priority: B. Before the order: no.** A new print absorbs it; no board feature changes.
- **Smallest correction:** set VISIBLE to [14.80, 4.35, 64.15, 28.85], regenerate the window and recheck the ledge and foam on the right and bottom.

### B5. Radar cover is far closer than Hi-Link recommends

- **Anchor:** `DIMENSIONS.md:185,187,191`; inner face of the front over the radar at z 6.9 mm in `front-shell.step`.
- **Source:** HLK-LD2412 user manual V1.01, section 6.3: antenna to cover 1 or 1.5 wavelengths "if there is enough space", for example 12.4 or
  18.6 mm, error ±1.2 mm. https://d.hlktech.net/download/HLK-LD2412/
- **Calculation:** the radar's top is at 5.0 mm, so the gap is about 2-3 mm. The 0.9 mm cover does fit the manual's "1/8 wavelength or thinner".
- **Effect:** possibly less range or false detections. Harmless; the radar is optional.
- **Priority: B. Before the order: no**; only the print is affected.
- **Smallest check:** compare detection range with and without the front fitted on the first unit.

### C1. F1 lands differ from Bourns' recommended layout

- **Anchor:** F1, `hardware/pads.txt:161,162`: pads 0.70 x 1.00 mm, gap 1.00 mm.
- **Source:** Bourns MF-FSMF series, p.2: pads 1.00 x 1.00 mm, gap 0.70 mm.
- **Effect:** the part's terminals (length 1.45-1.85 mm, at least 0.20 mm wide) still sit on the pads. The wider gap lowers the short risk Bourns
  warns about; heat spreading into copper is slightly lower.
- **Priority: C. Before the order: no.** Check: visual inspection of F1.

### C2. L1's marked side is not controlled

- **Anchor:** L1 pad 1 (/BUCK_SW), `hardware/pads.txt:243`; CPL line 56.
- **Source:** Coilcraft XAL40xx, document 806-4: "Connect high dv/dt here for lowest EMI" at the marked (start) terminal.
- **Effect:** both orientations work; only radiated noise differs. The placement file cannot show which way the reel carries the mark.
- **Priority: C. Before the order: no.** Check: note the mark's side on the two boards before comparing noise readings.

### C3. USB opening leaves no room below a thick plug

- **Anchor:** `front-shell.step` and `back-shell.step`: opening x 26.55-39.55, z -1.6 to 5.6 mm; J1 centre at z about 1.6 mm, recessed about 1.85 mm
  behind the outer face.
- **Calculation:** a plug body 6.5 mm thick reaches z about -1.6 mm, exactly the lower edge. A 6 mm body has 0.25 mm.
  The 6.5 mm figure for the largest plug body is my assumption; I could not open the USB-IF drawing.
- **Priority: C. Before the order: no**; file or reprint the back shell. Check: try the intended cable in the printed shell.

## Datasheet findings, including matches, gaps and rejected options

| Part | Value and source | Board | Result |
|---|---|---|---|
| U6 SCD41 | v1.7 (Apr 2025) p.24 Fig. 3-4: lands 0.8 x 1.5, centre 4.8, paste 4 x 1.8 squares; Ø0.6 mm around the relief hole **must** stay free of solder and flux | relief hole at (106.06, 10.44); nearest exposed copper 0.31, paste 0.57 mm from its centre; needed 0.30 | match |
| U6 | same: MSL 1, 245 °C / 30 s, single reflow, no wash | ORDER.md says the same | match; peak see B2 |
| U6 | older v1.5 (Jul 2023) states MSL 3 | – | rejected as superseded |
| U7 SGP41 | v1.0 p.19 Fig. 18: pads 0.55 x 0.40, centre 1.25 x 1.70; stencil 125-150 µm recommended | stencil 100 µm; pad paste 0.605 x 0.455, centre 1.197 x 1.647 | lands match; paste volume equals 125 µm (0.0275 and 0.197 mm³), so no finding |
| U5 SHT45 | V7.3 p.16 Fig. 17: pads 0.5 x 0.3, pitch 0.8 / 1.4; "There **shall be no copper** under the sensor other than at the pin pads"; centre pad not recommended | no track, via or pour under the body on either side; no centre pad | match |
| U8 BMP581 | DS004-13 p.69: land = pad + 25 µm, no vias or traces under the part, no solder mask under the part | pads match; one 2.3 mm mask opening; only the pads' own tracks enter from outside | match |
| U11 ICS-43434 | rev 1.2 p.17: lands 1:1; hole larger than the port, at least 0.5 mm recommended | lands match; 0.50 mm unplated hole, at the minimum | match; paste see B3 |
| U12 VEML6031X00 | rev 1.4 p.12 | lands and pins 1-6 | match; MSL 2a, 4 weeks floor life |
| U4 module | ESP32-C6-WROOM-1 v1.4 p.44 Fig. 11-1: nine 0.8 mm pads, vias in the 0.45 mm gaps | same pattern, twelve 0.3 mm vias, 0.075 mm hole edge to pad | match; via-wicking concern rejected because the maker draws it this way |
| U15 | TI RPW0010A 4225183/A, land and 0.100 mm stencil example | lands and split paste | match |
| U13, U14 | TI DRV0006A 4222173/D: stencil example for 0.125 mm | pad paste enlarged for 0.10 mm (0.0171 against 0.0169 mm³) | match |
| U2 | TI DRL0008A 4224486/G | 0.67 x 0.30, 1.48 / 0.5 pitch | match |
| U1 | TI DCK0003A 4220745/F | 0.95 x 0.40, 1.3 / 2.2 | match |
| U16 | TI DBZ0003A 4214838/F; TLV803E SLVSES2J Fig. 6-1: pin 1 GND, 2 RESET, 3 VDD (no R or V suffix) | same | match |
| U3 | SGM2210 p.14: 0.69 x 0.99, 0.95 / 2.59 | same | match |
| D6 | Nexperia PMEG3020EP p.8 Fig. 15: lands 1.4 x 2.1, paste 1.2 x 1.9, centres 4.4 | same | match; the 0.24 mm difference to EasyEDA is EasyEDA's |
| D1 | Everlight DSE-0002657 Rev. 6 p.8: pads 0.55 x 0.40 and 0.70 x 0.50 | same; cathodes B, R, G on the marked side | match. Rev. 2 (2010) shows other pads and pin numbers, same physical polarity |
| L1 | Coilcraft 806-4: 0.98 x 3.4, centres 2.37, height 2.1 max | same | match; mark see C2 |
| L2 | Sunlord SWPA (2022): gap 1.9, pad 1.1 x 3.7, height 3.0 max | same | match |
| F1 | Bourns p.2 | different | see C1 |
| J1 | HRO drawing: pegs, slots, 5.79 mm peg to board edge | edge at 33.99 of 34.00; pin order right | match |
| J5 | Kinghelm drawing: 0.25 x 1.30 pads, 13.90 / 17.10 spans; film 0.30 ±0.03 | same; panel tail 0.30 ±0.03; pin 1 to pin 1 | match |
| SW1, SW2 | Alps SKRTLBE010 drawing (LCSC copy) | lands match; copper-free area respected | match |
| J6, LD2412 | V1.01 p.7-8: rows 26.20 mm apart, pitch 2.54, offsets 1.69 / 2.96; TX RX GND 3V3 and OUT GND 5V | same positions and nets, chip side up | match |
| J6, LD2410S | V1.2 fig. 3-1 and 7-1: first hole 1.62 mm from the top; OT2, RX, OT1, GND, 3V3 downwards | same | match |
| MLCC | Samsung catalogue 2512 p.44: avoid bending when cutting; no distance given | nearest capacitor to a tab window 4.2 mm | match; no numeric limit from the maker |

## Checked and found right

- **Gerbers and drills:** re-exported all layers from the board file; difference 0.0 mm² on copper, mask, paste, silkscreen and outline. 287 plated and 9
  unplated holes identical. DRC: nothing unconnected, no schematic difference; 143 library-copy warnings only.
- **BOM and placement:** 117 parts in both, no duplicates, part numbers equal to the schematic. Only J6 and the test pads are left out, as intended.
- **Rotations:** every CPL line rebuilt with the EasyEDA record fits best at the given angle. Diode polarities follow the nets.
  The U1 and U3 orientation notes in the remark are right.
- **Board limits (JLCPCB):** mask dams at least 0.15 mm (0.10 needed); mask openings at least 0.12 mm from other-net tracks (0.09 needed); J1 slot rings
  0.20 mm (absolute minimum 0.18, recommended 0.25); 0.5 mm unplated hole at the minimum; slot length more than twice the width.
- **Vias:** none in a front pad. **Pad balance:** no 0402 has one pad on a solid pour.
- **Tabs:** every window is at least 6 mm wide; the nearest part body is SW1/SW2 at 1.5 mm, all capacitors at least 4.2 mm.
  The specified holes leave at least 0.3 mm to the edge tracks (0.2 mm needed).
- **Part spacing:** the smallest gap is 0.39 mm. **Silkscreen:** lines and text strokes at least 0.15 mm, text at least 1.0 mm high, about
  0.15 mm or more from every mask opening (0.15 needed). The one thinner line is the outline of a filled shape.
- **Case, measured from the STEP files:** U6 (6.8 mm maximum) has 0.50 mm to the front; U4, J1 and the switch bodies have 0.25-0.30 mm to the panel frame;
  U12 (0.6 mm high) has 1.1 mm to the light wedge; D1 has 0.45 mm; the other parts have at least 0.88 mm above the 1.45 mm assumed height. The partition clears both slots, the pins fit H3/H4, and the screw bosses at
  H1/H2 rest on empty board. The microphone port, LED guide and buttons line up. The board can be inserted with J1 protruding.
  Nothing in the case needs a board change.

## Not checked, and why

- `gen_fab.py`, `check_fab.py`, `gen_case.py` (with LOW_PARTS) and `audit_pcb.py` were not supplied. Their logic is unreviewed; I replaced them with my own
  comparisons.
- JLCPCB's final panel, rail and fiducial design and its real oven profile exist only after the order.
- USB-IF plug dimensions: no official drawing opened (C3).
- Nexperia, Alps, TDK, HRO and Kinghelm: only distributor-hosted copies of the makers' documents were reachable; the LD2410S manual too.
- No maker gives a number for capacitor distance from a tab or slot.
- Printed-part accuracy, screw length and torque, and the tail fold were checked by geometry only.
- Antenna clearance to the metal screws at H1/H2 is outside my area and was not assessed.

## Inherited hints

Only process rules came with the assignment (`AGENTS.md`), and folder and file names. ORDER.md itself argues that parts near edges are intended; I assessed A1 from
JLCPCB's text. No earlier review or conclusion was seen. No supplied file was changed: KiCad briefly created `hardware/climasense.kicad_prl`, which I removed.
Working files are in `scratch/`.
