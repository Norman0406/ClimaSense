# Blind review 7503d55c: ClimaSense 2.0 display branch (C091 to C104)

Reviewer: independent blind review. Inputs: only this folder and maker or supplier documents fetched by part number.
All downloads, renders and scripts are in `scratch/`. The supplied files were not changed.

## 0. Scope, inputs, inherited hints, missing inputs

**Parts inventoried in the display branch** (from `hardware/parts.csv`, `nets.csv`, `netlist.net`, and the board read with my own
pcbnew script, `scratch/scripts_out/board.txt`):

- Connector and controller: J5 Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF (C3249999). Panel GDEY0213B74 with SSD1680Z8 (chip on glass).
- Booster: F1 Bourns MF-FSMF010X-2 (0.1 A PTC) from +3V3 to /EPD_3V3F, then C25 4.7 µF/25 V (CL21A475KAQNNNE) and
  L2 47 µH (Sunlord SWPA4030S470MT). Q1 is Vishay Si1308EDL-T1-GE3: G=/EPD_GDR, S=/EPD_RESE, D=/EPD_SW.
  R18 1 MΩ 0603 (RC0603FR-071ML) from GDR to GND. R19 2.2 Ω 0805 (CRCW08052R20FKEAHP) from RESE to GND.
- Rectifier and charge pump: D2 MBR0530T1G from SW to VGH. C26 4.7 µF/50 V (CL21A475KBQNNNE) from SW to /EPD_PUMP.
  D3 from PUMP to GND (cathode at GND). D4 from VGL to PUMP (cathode at PUMP).
- Rail capacitors, all 1 µF/50 V X5R 0603 (CL10A105KB8NNNC):
  - C17 on +3V3 (VCI/VDDIO)
  - C18 on VDD
  - C19 on VSH1
  - C20 on VSH2
  - C21 on VSL
  - C22 and C27 on VGH
  - C23 and C28 on VGL
  - C24 on VCOM
- Logic lines from U4 ESP32-C6-WROOM-1:
  - SCK on IO15 (pin 23)
  - MOSI on IO20 (pin 18)
  - CS on IO17/RXD0 (pin 24), with R20 100 kΩ pull-up
  - D/C on IO16/TXD0 (pin 25)
  - RES# on IO8 (pin 10), with R8 10 kΩ pull-up
  - BUSY on IO6 (pin 6)
- J5 pin 8 (BS1) is tied to GND, which selects 4-wire SPI.
- J5 pins 1, 4, 6, 7 and 19 are not connected (NC, TSCL, TSDA, VPP).
- Test points TP5 to TP8, TP11, TP17 to TP22, TP24, TP27, TP29 and TP31.

**Modes** (firmware, `firmware/components/display/`):

- 4 MHz, SPI mode 0, write only. There is no MISO line (`esp_panel_bus.h:18`, `esp_panel_bus.cpp` device config lines 70 to 75).
- Hardware reset, then software reset 0x12. The waveform comes from OTP with the internal temperature sensor (0x18 = 0x80).
- Full update uses 0x22 = 0xF7, partial uses 0xFF. Deep sleep mode 1 follows every refresh (`ssd1680.cpp` lines 51 to 133 of the file).
- VGH, VSH1, VSH2, VSL and the booster soft start stay at their POR values: VGH 20 V, VSH1 15 V, VSH2 5 V, VSL −15 V.
  Soft start A/B/C/D = 8Bh/9Ch/96h/0Fh (SSD1680 command table, p. 21 to 22).
- Refresh at most every 60 s by default (10 s minimum), with a full refresh after 5 partials or after 1 h.
- After 3 failures, or once panel shutdown is uncertain, the display stays off until restart (`display.cpp`).

**Fitted options:** one panel only. J5 has no DNP parts. F1 is not in either maker reference: it is a departure (section C091).

**Inherited hints, reported before assessment:**

- `AGENTS.md` and `CLAUDE.md` were loaded automatically by the harness. They contain process rules, no engineering content.
- The brief's question texts name the fuse as being in the booster feed and ask about specific faults. I treated these as questions, not facts.
- `CONTEXT.md` describes the use. The schematic titles ("E-PAPER DISPLAY – GDEY0213B74 (SSD1680), 4-WIRE SPI") are claims.
- `ORDER.md` says "Do not operate the flip lock of FPC connector J5".
- `mechanical/DIMENSIONS.md` says the tail is "folded once into J5". I used it as the designed geometry.
- No earlier report or project notes were opened.

**Missing inputs** (not defects):

- SSD1680 GDR output amplitude, RESE current-limit threshold, switching frequency, and whether VGH is the only feedback.
- SSD1680 limits on its VGH, VGL and VSH pins. The datasheet's absolute maximum table lists only VCI, VIN and VOUT.
- An avalanche rating for Si1308EDL (none in the datasheet).
- ESP-IDF 6.1.1 source, needed to confirm chip-select timing.
- Any measurement of a board. None exists, and the only instrument is a multimeter.
- A 3D model of the panel tail from the maker. The `.wrl` in `hardware/lib` is the designer's.
- Samsung's per-part datasheet service answered "Server Error". The DC-bias data was taken from Samsung's product pages instead.
- The JLCPCB/LCSC datasheet link for the inductor was refused. The Sunlord series PDF was used.

## Sources used (all fetched by part number or document name)

| Key | Document |
|---|---|
| GD | Good Display GDEY0213B74 Product Specification Rev 1.0, 2021-03-17 (`mechanical/`): p.7 drawing, p.8 pins, p.9 abs max, p.10 DC, p.13 SPI timing, p.29 reference circuit, p.37 precautions |
| SSD | Solomon Systech SSD1680 Rev 0.14, Jun 2019 (copy at cdn-learn.adafruit.com/assets/assets/000/097/631/original/SSD1680_Datasheet.pdf): p.8 to 9 pins, p.12 booster, p.21 to 22 cmd 0x0C, p.40 abs max and DC, p.41 operating levels and regulators, p.42 SPI, p.43 application circuit and Table 13-1 |
| SI | Vishay Si1308EDL, doc 63399, S14-1997 Rev C, 06-Oct-14, p.1 and 2 (vishay.com/docs/63399/si1308edl.pdf) |
| MBR | onsemi MBR0530T1 data sheet, p.2 (onsemi.com/download/data-sheet/pdf/mbr0530t1-d.pdf) |
| PTC | Bourns MF-FSMF series, Rev K 09/26: p.1 table, p.2 derating, p.3 ordering, p.4 time-to-trip curve (bourns.com/docs/Product-Datasheets/mf-fsmf.pdf) |
| SW | Sunlord "SWPA series of SMD Power Inductor" (sunlordinc.com/uploads/files/20221122/…pdf), p.8 SWPA4030S table |
| HP | Vishay CRCW-HP e3, doc 20043, rev 17-Mar-2026: p.1 ratings, p.5 single-pulse chart |
| SEM | Samsung product pages product.samsungsem.com/mlcc/CL10A105KB8NNN.do, CL21A475KBQNNN.do, CL21A475KAQNNN.do and CL21B105KBFNNN.do (embedded DC-bias data, 1 kHz, 25 °C) |
| KH | Kinghelm drawing KH-FPC0.5-H2.0SMT-24P-QCHF, 8.01A0-C rev L, 2019-01-16 (link in supplier record C3249999: atta.szlcsc.com/…/633C83565BE24A7B3CAFADDB9ED0C8B1.pdf) |
| ESP | Espressif ESP32-C6-WROOM-1 datasheet v1.4, Table 6-3 |
| TPS | TI TPS6293x SLUSEA4D, Aug 2022: VFB, OVP, Fig. 8-13 |
| JLC | `supplier-footprints/` C3249999, C469327, C82046, C54731, C210355 |

---

## C091 Reference circuit, pin by pin

**Answer.** Every panel pin is connected as in Good Display's reference circuit (GD p.29), with the same part types and polarities.
The capacitors meet or exceed the voltage requirement. There is one departure: F1, a 0.1 A PTC in series with the booster feed,
placed ahead of C25 and L2. A second capacitor on VGH and on VGL is also additional. The SSD1680 sheet's own list (SSD Table 13-1)
is stricter in two places: Q1's threshold (≤1.3 V) and C8 (X7R, with at least 0.25 µF effective at 18 V). The design follows the
panel maker in both, which allows them for this module.

**Evidence, pin by pin** (GD p.8 and p.29 against `nets.csv`):

| Pin | Panel function | Good Display reference | Design | Result |
|---|---|---|---|---|
| 1, 4 | NC | keep open | NC | ✓ |
| 2 GDR | MOSFET gate | Q1 G, R1 1 MΩ to GND | Q1 pin 1, R18 1 MΩ 0603 1 % | ✓ |
| 3 RESE | current sense | Q1 S, R2 2.2 Ω to GND | Q1 pin 2, R19 2.2 Ω 0805 1 %, 0.5 W | ✓ (GD needs ≥0.05 W, 1 %) |
| 5 VSH2 | cap | C2 1 µF/25 V | C20 1 µF/50 V | ✓ |
| 6, 7 TSCL/TSDA | ext. sensor | not connected | NC; firmware uses internal sensor | ✓ |
| 8 BS1 | interface select | GND (4-wire) | GND | ✓ |
| 9 to 14 | BUSY, RES#, D/C#, CS#, SCL, SDA | MCU | U4 IO6, IO8, IO16, IO17, IO15, IO20 | ✓, plus R8 and R20 pull-ups (harmless, keep RES# and CS# defined during ESP reset) |
| 15, 16 VDDIO, VCI | 3.3 V | joined, C6 1 µF | +3V3, C17 1 µF/50 V | ✓ |
| 17 VSS | GND | GND | GND | ✓ |
| 18 VDD | cap | C7 1 µF | C18 | ✓ |
| 19 VPP | test | open | NC | ✓ |
| 20 to 24 | VSH1, VGH, VSL, VGL, VCOM | 1 µF/25 V each (C9, C5, C10, C11, C12) | C19; C22 + C27; C21; C23 + C28; C24 (all 1 µF/50 V) | ✓, two capacitors each on VGH and VGL |
| booster | | L1 47 µH 500 mA; Q1 Si1308EDL; D1 to D3 MBR0530; C3 4.7 µF/25 V; C4 4.7 µF/25 V at 3.3 V | L2 47 µH (Isat 0.95 A, Irms 0.72 A); Q1 Si1308EDL; D2 to D4 MBR0530T1G; C26 4.7 µF/50 V; C25 4.7 µF/25 V **behind F1** | ✓, with F1 the departure |

**Diode polarities match the reference:**

| Design | Reference | Connection |
|---|---|---|
| D2 | D3 | anode SW, cathode VGH |
| D3 | D2 | anode PUMP, cathode GND |
| D4 | D1 | anode VGL, cathode PUMP |

**Requirements versus examples.** GD's "Requirements for spare part" table is the requirement. The part numbers in it are examples
that meet it:

| Item | GD requirement |
|---|---|
| C1 to C12 | 0603/0805, X5R/X7R, ≥25 V |
| R1, R2 | 1 %, ≥0.05 W |
| D1 to D3 | ≥30 V, ≥0.5 A, VF ≤430 mV |
| Q1 | ≥30 V, VGS(th) ≤1.5 V, RDS(on) ≤400 mΩ |
| L1 | Io 500 mA |

SSD Table 13-1, remark 1, says its values are "subject to change depending on panel loading". For this module the panel maker's
table governs.

**Why the F1 departure is justified.** Its benefit and its effect on normal use were checked independently (C097 to C099):

- Without F1, a shorted Q1 or a shorted VGH capacitor draws 1.2 to 2.5 A from +3V3. That overloads R19 or L2 continuously.
- With F1, these faults are cut to about 0.18 A within milliseconds.
- In normal use F1 drops about 20 to 90 mV and never comes near its hold current.

**Polarity, rotation and land, second method.** I compared JLC's own footprints with `fab/climasense-2.0-cpl.csv`:

- **Q1.** In JLC's footprint at 0°, pad 3 is left, pad 1 lower right and pad 2 upper right. The CPL gives 0°, and the board has the
  same arrangement: pad 1 at (158.696, 85.623), pad 2 at (158.696, 84.377), pad 3 at (156.905, 85.0).
- **D2 to D4.** JLC's SOD-123 has pad 1 (the cathode bar) on the left, as KiCad does. The CPL rotations equal the board's
  (270°, 180°, 180°).
- **J5.** The CPL centre 165.125 equals JLC's origin, midway between the signal row and the anchors. The rotation is 90°, the same
  in both frames.
- **Land sizes.** The supplier lands match KiCad's within 0.05 to 0.12 mm (J5 exactly: 0.25 × 1.3 mm, anchors 1.6 × 2.8 mm,
  ±7.75 mm, 3.08 mm row offset).
- **DRC and ERC** (kicad-cli 10.0.8): 0 unconnected items, 0 parity errors. The 136 DRC entries are all "library footprint
  differs" warnings, as expected after the per-pad mask edits.

**Unproven.** Q1's gate-drive amplitude is not published. Q1's VGS(th) max of 1.5 V exceeds the SSD1680 sheet's 1.3 V but meets
the panel maker's own requirement (C094).

## C092 Flex fold and pin order

**Answer.** Yes. With the tail folded once 180° over a fold line parallel to y, as in `DIMENSIONS.md`, panel contact *n* lands on
J5 pad *n*. Panel pin 1 is at board y = 82.5 and pin 24 at y = 71.0. The contact side cannot be wrong because J5 is a dual-contact
(top and bottom) connector.

**Evidence**

- **Panel (GD p.7).** In the front view the IC and the tail contacts are drawn solid, so they are visible from the viewing side.
  With the tail pointing away from the body, pin 1 is on the side 8.15 ± 0.3 mm from the panel's long edge. The tail is
  12.50 mm wide, the contacts are at 0.50 mm pitch, and pin 1 is 0.50 mm in from the tail edge (23 × 0.5 = 11.5 mm).
- **Case geometry** (`DIMENSIONS.md`): the panel lies face up at x 12.5 to 71.7 and y 2.0 to 31.2. The tail end is at x = 71.7,
  where the panel margin is 8.0 mm against 1.85 mm at the other end, which is the ledge side. The fold room is x 71.7 to 76.0.
- **Rotating the drawing's front view 180°** puts pin 1 toward high y. The tail's pin-1 edge is at y = 31.2 − 8.15 = 23.05.
  Contacts run from y = 22.55 (pin 1) to 11.05 (pin 24), centred at 16.80.
- **Folding** about an axis parallel to y keeps every y coordinate. It turns the contacts toward the board and reverses the
  tail's direction to −x.
- **J5.** KH drawing: the FPC enters at the front, the cover is a back flip, the solder tails are at the rear, pin 1 is at the
  "A" mark, and it is a "0.5 mm FFC/FPC dual contact side connector". Footprint: signal pads at local y −2.67 and anchors at
  +0.41, so the opening faces local +y. At 90° the opening faces +x, toward the fold room.
- **Pads** (pcbnew): pad 1 at (163.58, 82.50) and pad 24 at (163.58, 71.00), frame y 22.50 and 11.00. That is 0.05 mm from the
  panel's pin positions, well inside ±0.3 mm.
- **Tail length** (calculated):
  - 14.30 ± 0.3 mm long with a 6.0 ± 0.5 mm stiffener, leaving about 8.3 mm of flexible length.
  - A U-bend from the glass (z ≈ 4.75) down to the slot (z ≈ 0.5 to 1) needs about π × 2.15 ≈ 6.8 mm, plus 0.9 mm to the
    stiffener end at x ≈ 72.6 (2.1 mm insertion from the face at x ≈ 68.7). That is about 7.7 mm, inside 8.3 mm.

**Second method.** I parsed the J5 flashes in `fab/gerbers/climasense-F_Cu.gtl` (`scratch/` script `gerb.py`): 24 rectangles of
1.300 × 0.250 mm at x = 163.580, y = 71.000 to 82.500 in 0.5 mm steps, and anchors of 2.8 × 1.6 mm at y = 69.0 and 84.5. This
matches the pcbnew read and `pads.txt` line 196 onward. Pad-to-net assignment comes from the board file, `nets.csv` and the netlist,
which agree.

**Shared assumption.** The drawing's front view is the viewing side. This rests on the IC and contacts being drawn solid, and the
panel side has only that one source.

**Finding C092-1 (C).**
- Anchor: J5 / panel tail.
- Source: KH "Recommended FFC/FPC" (contact 0.35 ± 0.03 mm, thickness 0.30 ± 0.02 mm) against GD p.7 (contact 0.25 mm, thickness
  0.30 ± 0.03 mm). The panel's contacts are narrower and its thickness tolerance wider than the connector recommends.
- Check: look at the tail after insertion (straight, fully seated, lock closed).

**Foreseeable misuse.** Inserting the tail twisted, without the designed fold, reverses pins 1 to 24. That puts +3V3 onto the
panel's BUSY and RES# pins and the GDR/RESE lines onto VSL and VGL. The designed single fold allows only the correct orientation.

**Unproven.** That the fold fits the case (no STEP check of the bracket), and the exact bend radius.

## C093 Panel logic supply

**Answer.** VCI and VDDIO (pins 15 and 16) come straight from the +3V3 buck. They stay at 3.26 to 3.36 V in regulation, inside the
operating range of 2.2 to 3.7 V and below the panel's absolute maximum of 4.0 V. The buck's overvoltage protection, at 112 to 118 %,
limits the worst transient to about 3.96 V. That is still below 4.0 V but above 3.7 V.

The decoupling matches the maker's: 1 µF at VCI/VDDIO and 1 µF at VDD. The maker forbids connecting or disconnecting the panel while
it operates (GD p.37, precaution 2). This design cannot switch VCI off, so the panel may only be connected or removed with USB
unplugged.

**Numbers**

- Output: VFB 788 to 812 mV over 0 to 85 °C (TPS p.6). Vout = VFB × (1 + 470/150) = 3.257 to 3.356 V (R3 and R4 are 0.1 % parts,
  PTFR0402B).
- Panel ratings (GD p.9 and 10): operating VCI 2.2 / 3.0 / 3.7 V, absolute maximum −0.5 to 4.0 V, VIN up to VCI + 0.5 V.
  The SSD1680 alone tolerates 6.0 V (SSD p.40), but the panel's 4.0 V limit governs.
- States:
  - Before boot: the panel is powered while the ESP holds its pins at high impedance. CS# is held high by R20 and RES# by R8.
  - Setup-only mode: the display is not started (`main.cpp:641`). The panel draws its sleep current (20 to 35 µA, SSD p.41).
  - Normal: deep sleep 1 after each refresh.
  - USB removed: everything is unpowered together.
- Decoupling: C17 is 1 µF/50 V, about 0.82 µF effective at 3.3 V (SEM: −18.4 %). It sits about 6.4 mm from J5 pins 15/16
  (C17 pad 1 at 157.22/73.80, pins at 163.58/75.0 to 75.5). C18 is about 0.95 µF at 1.8 V (−4.9 %) and 2.7 mm from pin 18.
  GND pours cover both layers: F.Cu 1704 mm², B.Cu 2041 mm².
- Shared cause: a failed buck (high side shorted) would put 5 V on the panel and on the ESP32 together. That is outside the
  display branch. The buck's OVP only limits transients.

**Finding C093-1 (C).**
- Anchor: J5 pins 15 and 16 on +3V3 (`nets.csv` lines 13 and 14). No switch.
- Source: GD p.37 precaution 2.
- Smallest correction: tell the owner to connect or remove the panel only with USB unplugged, and to confirm with the multimeter
  that TP18 and TP20 read about 0 V before unplugging the tail. No hardware change.

**Unproven.** The buck's real ripple and load-step behaviour.

## C094 Booster transistor and diode ratings

**Answer.** Adequate, and identical to the panel maker's named parts. Q1 and the diodes have 30 V against about 21 V in operation
(about 30 % margin). Currents are below a third of the continuous ratings. VF and RDS(on) meet the maker's limits. Two things cannot
be shown from documents: the SSD1680's gate-drive amplitude, and the switch-node slew against the diode's 1000 V/µs dv/dt rating.

**Numbers**

- **Switch node.** VSW,pk = VGH + VF = 20.5 V (SSD p.41 VGH max) + 0.43 V = 20.9 V.
- **Diode reverse voltages:**
  - D2 sees up to 20.5 V when SW is low.
  - D3 sees about VC26 ≈ 20.5 V when PUMP sits at −20 V.
  - D4 sees about 0.4 − VGL ≈ 20.9 V.
  - Against MBR VRRM 30 V.
- **Q1** (SI p.1 and 2):
  - VDS 30 V, VGS ±12 V, VGS(th) 0.6 to 1.5 V, RDS(on) ≤0.185 Ω at 2.5 V.
  - ID 1.5 A continuous (TA 25 °C), 6 A pulsed.
  - GD's requirement is ≥30 V, ≤1.5 V and ≤400 mΩ. Met.
  - SSD Table 13-1 asks for VGS(th) ≤1.3 V and RDS(on) ≤2.1 Ω at 2.5 V. The threshold is not met; the panel maker overrides it.
- **Gate drive.** If GDR swings to VCI (3.3 V), the overdrive is at least 1.8 V. If it swung only to VDD (1.8 V), the worst-case
  overdrive would be 0.3 V. The level is not published.
- **Current.** The peak cannot exceed 3.3 V / (0.9 + 0.40 + 0.185 + 2.2 Ω) ≈ 0.9 A even with no current limit. The expected peak
  is about 0.5 A, judging by the maker's 500 mA inductor requirement.
- **MBR0530** (MBR p.2): VF ≤0.375 V at 0.1 A and ≤0.43 V at 0.5 A (GD needs ≤430 mV: met exactly). IF(AV) 0.5 A, IFSM 5.5 A,
  TJ max 125 °C.
- **Reverse leakage** (MBR Fig. 2): about 20 µA at 20 V and 25 °C, about 150 µA at 75 °C. This is negligible for VGH.
- **Slew** (estimate): node capacitance is about 23 pF (Coss) plus about 3 × 50 pF (diodes at 20 V). At 0.5 A the edge could
  reach about 3 V/ns if the MOSFET switched instantly. In practice Q1's switching time sets the edge: 20 V in 10 to 50 ns is
  400 to 2000 V/µs. The MBR dv/dt rating is 1000 V/µs. This is unproven and cannot be measured without an oscilloscope. Both
  makers' references use the same diode and MOSFET.

**Second method.** None applies to the slew or the gate level without an oscilloscope. The ratings were read from two sources:
the maker datasheets and both reference tables.

## C095 One booster diode open

**Answer**, case by case:

- **D3 or D4 open:** VGL is not generated, so the image is poor or absent. No part goes beyond its rating, because the peaks stay
  at about 21 V. This is a harmless loss of function in one unit.
- **D2 open:** the inductor's energy can only flow through C26, D3 and D4 into VGL, which the SSD1680 does not regulate. VGH (the
  feedback) never rises, so the controller keeps switching at maximum. VGL, the switch node, and D3/D4 can then exceed 30 V, and
  the panel's VGL pin can go beyond −20 V (SSD p.40, gate output −20 to +20 V, 40 V p-p). This is plausible, not proven: it depends
  on undocumented SSD1680 behaviour.

**Numbers**

- **D3 open.** PUMP is not clamped at the low end, so C26 has no charge restore. VGL settles near 0 V. D4's reverse voltage is
  at most VSW,pk ≈ 20.9 V.
- **D4 open.** D3 clamps PUMP. C26 charges to about 20.5 V. D3's reverse voltage is about 20.5 V. VGL is about 0 V.
- **D2 open.** At steady state VSW,pk ≈ |VGL| + 2 VF. The only loads are the SSD1680's VSL/VCOM regulators (≤0.9 mA, SSD
  Table 11-2) and diode leakage. Even 50 mW of booster power would need |VGL| ≫ 30 V to balance. So VGL, Q1's VDS and the D3/D4
  reverse voltages run up to breakdown: Si1308EDL 30 V minimum with no avalanche rating, MBR0530 30 V.
- **Energy bound.** F1 does not reliably stop this. Booster input is below about 0.2 A, near Ihold and Itrip, and the exposure
  per refresh is about 3 s at most (full refresh, GD p.10). Total power is under 1 W: no fire or shock hazard, but contained
  damage to Q1, D3, D4 or the panel of one unit.
- **Exposure begins** at the first refresh with the panel fitted. Without the panel, R18 holds Q1 off and nothing switches.

**Finding C095-1 (B).**
- Anchor: D2 (pads.txt line 139; netlist SW to VGH, `nets.csv` lines 134 and 145).
- Source: SSD p.40 (no VGL/VSW limit), SI p.1, MBR p.2, calculation above.
- Not a design error: the maker's reference behaves the same way.
- Smallest correction: a check before the panel is ever connected.
  - Unpowered, multimeter diode test TP31(+) → TP18(−): expect about 0.1 to 0.3 V. This detects D2 or L2 open, or D2 reversed.
  - Unpowered, diode test TP20(+) → GND(−): expect about 0.3 to 0.6 V, two Schottkys in series. This detects D3/D4 open or
    reversed.
  - Powered, panel unplugged: TP18 ≈ 3.0 to 3.2 V and TP31 ≈ TP2.
  - Decision: if any reading is wrong, do not connect the panel; rework first.
- An overvoltage clamp would be a departure with an unproven net benefit. Not recommended for the supervised prototypes.

## C096 Shorted capacitor on each high-voltage rail

**Answer, rail by rail:**

| Rail and capacitor | Current path | What interrupts it |
|---|---|---|
| VGH (C22 or C27) | A direct DC path +3V3 → F1 → L2 → D2 → short. Present even with Q1 off and with no panel. | F1 trips within milliseconds. |
| VGL (C23 or C28) | The pump discharges C26 through Q1 and R19 on each cycle. The current limit at RESE truncates every pulse. | Booster input bounded by booster and F1. |
| VSH1, VSH2, VSL, VCOM (C19, C20, C21, C24) | Loads the SSD1680's internal regulators. | Only the SSD1680's own limiting (undocumented); the energy source is the booster behind F1. |
| VDD (C18) | Shorts the internal LDO from VCI. | Not behind F1 (see C099). |
| Pump capacitor C26 | Makes SW and PUMP one node: when Q1 turns on, the PUMP clamp diodes D3 and D4 conduct through Q1 and R19, so current is limited per pulse. | Booster current limit; VGH can no longer build. |

**Numbers for the VGH short** (PTC p.1 and p.4; SW p.8; MBR p.2):

- Initial current = (3.3 − 0.45) / (RF + DCR) = 2.85 / (0.9 + 0.445) ≈ 2.1 A (cold, Rmin), or 2.85 / (6.0 + 0.579) ≈ 0.43 A
  at R1max.
- Typical trip: about 3 ms at 2 A, about 0.05 s at 0.45 A. Maximum: 1.0 s at 0.5 A.
- The 2.1 A briefly exceeds L2's Isat of 0.95 A (no harm in milliseconds) and is within D2's IFSM of 5.5 A.
- Tripped state, with 0.5 W typical tripped power and about 3.3 V across: about 0.15 to 0.18 A continuous. D2 then dissipates
  about 0.06 W.
- F1 hot spot about 0.5 W at (158.8, 82.35), under the panel, which is rated for 50 °C operating and 70 °C storage. This is
  contained damage at worst.
- Detection without the panel: TP31 reads below 0.5 V and TP18 reads 0 V.

**Numbers for a VGL short.** The energy per cycle is at most ½·L·Ipk² ≈ 6 µJ at 0.5 A. It is dissipated in D3, D4, Q1 and R19
for about 3 s per refresh. The input stays at or below about 0.2 A (estimate; frequency unknown).

**Unproven.** The SSD1680's regulator short-circuit behaviour, and the booster's maximum repetition rate.

## C097 Booster transistor or gate drive stuck on

**Answer.** The current through F1, L2, Q1 and R19 is 0.37 to 0.93 A depending on F1's resistance. R19 takes 0.3 to 1.9 W for
roughly 0.01 to 0.1 s (typical) until F1 trips. After that about 0.18 A flows continuously: R19 about 0.07 W, L2 about 0.015 W,
F1 about 0.5 W. All of this is within ratings except one corner: if F1 took its maximum specified 1 s, R19's 1.9 W would exceed its
single-pulse chart, which shows about 0.9 W at 1 s. That chart's criterion is resistance drift, not destruction.

**Numbers** (PTC p.1 and 4; SW p.8; SI p.2; HP p.1 and 5):

| Case | Total R | I | R19 | L2 | F1 | Q1 |
|---|---|---|---|---|---|---|
| Q1 D–S short, F1 cold min | 0.9 + 0.445 + 0 + 2.2 = 3.55 Ω | 0.93 A | 1.91 W | 0.38 W | 0.78 W | 0 |
| Gate stuck on, F1 Rmin | + 0.185 → 3.73 Ω | 0.885 A | 1.72 W | 0.35 W | 0.70 W | 0.145 W |
| Gate stuck on, F1 R1max, DCR max | 6 + 0.579 + 0.185 + 2.2 = 8.96 Ω | 0.37 A | 0.30 W | 0.08 W | 0.81 W | 0.025 W |
| after trip (all cases) | — | ≈0.17 to 0.18 A | ≈0.07 W | ≈0.015 W | ≈0.5 W | <0.01 W |

- Trip times (typical curve): about 0.012 s at 0.9 A and about 0.1 s at 0.37 A. Maximum: 1.0 s at 0.5 A.
- R19 is a CRCW0805-HP: P70 = 0.5 W, 1.5 W at a 105 °C terminal. Single-pulse limit about 7 W at 10 ms, about 2.5 W at 0.1 s,
  about 0.9 W at 1 s.
- L2's Irms of 0.72 A is exceeded only for that short time.
- The RESE pin sees at most 0.93 × 2.2 = 2.05 V, below its VDDIO + 0.5 V limit.
- Q1 at 0.885 A is within its 1.5 A continuous rating.
- Without F1, the same fault would run continuously at 1.25 A: R19 about 3.4 W against a 1.5 W maximum, L2 about 0.7 W above
  Irms. F1's benefit is therefore real.

**Check.** A drain–source short is present even without the panel: TP31 then reads well below TP2. Gate-drive stuck on needs the
panel; TP31 dropping below 3 V after a refresh shows it. Either way the action is to unplug and inspect Q1.

**Unproven.** The real trip time at the board's temperature, and the real tripped power at 3.3 V.

## C098 Fuse rating against normal, start-up and fault currents

**Answer.** Yes, with wide margin:

- **Normal:** the booster input averages a few mA. Ihold is 0.11 A at 0 °C, 0.07 A at 50 °C and 0.03 A at 85 °C.
- **Start-up:** the soft start averages at most about 15 to 50 mA over 10 ms or more.
- **Drop:** 20 to 90 mV at R1max.
- **Fault:** every fault that pulls current through the booster path gives at least 0.37 A, above Itrip (about 0.33 A at 0 °C,
  0.30 A at 23 °C, lower when warm).

The exception is a feedback-loss runaway (C095, C102). There the booster input sits near Ihold, so F1 trips late or not at all.

**Numbers**

- **Normal current.** The panel's typical operating current is 3.5 mA at VCI = 3.0 V, for the whole module including the booster
  (GD p.10). The SSD1680's analog-on current is 1 mA (SSD p.41).
- **Start-up energy** (calculated from the effective capacitances in C101):
  - VGH 0.30 µF to 20 V: 60 µJ. VGL: 60 µJ.
  - VSH1 0.21 µF to 15 V, drawn linearly from VGH: 64 µJ. VSL: 64 µJ.
  - VSH2 0.66 µF to 5 V: 66 µJ. VCOM 0.94 µF to 2 V: 38 µJ.
  - Total about 0.35 mJ. At 70 % efficiency, about 0.5 mJ from 3.3 V.
  - Over the shortest soft-start phase (10 ms, command 0x0C D = 0Fh) that is about 15 mA.
- **Plug-in inrush** charges C25 and the VGH capacitors to 3.3 V (under 30 µJ), limited by the buck's soft start. No trip.
- **Voltage drop.** 3.5 mA × 6 Ω = 21 mV. Pulse droop is buffered by C25 (3.9 µF effective at 3.3 V, SEM −16.5 %), with RC about
  6 Ω × 3.9 µF = 23 µs.
- **Ratings.** PTC Vmax 15 V and Imax 40 A, against 3.3 V and at most 2.1 A.
- **Fault currents:** see C096 and C097.

**Second method.** The trip judgment was cross-checked between the derating table (p.2) and the typical time-to-trip curve (p.4).
They agree within the curve's resolution.

**Unproven.** The booster's peak current and EPD_3V3F's switching ripple, which need an oscilloscope.

## C099 Faults the fuse does not interrupt

**Answer.** F1 protects only the booster feed. It does not interrupt:

1. Faults on +3V3 at J5 pins 15 and 16: a C17 short, a 3V3-to-GND bridge at the connector or in the tail (for example a skewed
   tail bridging pins 16 and 17), or an internal panel short on VCI.
2. A VDD (pin 18) short, fed from VCI through the SSD1680's internal LDO.
3. Faults on the logic lines.
4. A feedback-loss runaway (C095, C102). F1 cannot stop it because the current stays near Ihold.

**Consequences**

- **Item 1:** limited only by the buck's high-side current limit, about 3.3 A typical (TPS Fig. 8-13), and by the USB input eFuse
  U15. Neither was checked here. The 3V3 rail collapses, the ESP32 resets, and the device loses function. A partial short of about
  1 Ω in the tail or a contact (the connector is rated 0.5 A per pin, KH 3.1) could dissipate several watts locally. Under
  supervision this is visible at once: no boot, a hot spot. Unattended, it is a local heating risk bounded by the buck.
- **Item 2:** loss of the panel controller only; current limited inside the chip (undocumented).
- **Item 3:** limited by GPIO drive. ESP IOH and IOL are 40 and 28 mA at the strongest drive (ESP Table 6-3); here the firmware
  uses drive capability 1. No damage beyond the pin.
- **Bridges at 0.5 mm pitch:** the solder-mask web is 0.15 mm (pads 0.25 mm, mask +0.05 mm per side) and the paste area ratio is
  1.05, so the risk is low. JLC's AOI covers bridges.

**Finding C099-1 (C).**
- Anchor: J5 pins 15 to 18 (`nets.csv` lines 13 and 14).
- Source: calculation; TPS Fig. 8-13; KH 3.1.
- No change for the supervised prototypes, because the net benefit of a second fuse is unproven: the panel draws only a few mA,
  and the main credible cause is handling. Re-assess before the unattended release.

## C100 Inductor and sense-resistor currents

**Answer.** The average current is a few mA. The peak is set by the SSD1680's sense threshold, which is not published. It is
expected around 0.5 A, and it is bounded at about 0.93 A by circuit resistance even without any limit. Both values are below
L2's Isat (0.95 A rated, 1.0 A typical) and Irms (0.72 A). R19 sees about 0.55 W peak for microseconds, with an average in the mW
range. Its single-pulse limit is above 7 W at 10 ms, so it is within rating.

**Numbers**

- L2 SWPA4030S470MT (SW p.8): 47 µH ± 20 %; DCR 0.445 Ω typical, 0.579 Ω maximum; SRF ≥8.4 MHz; Isat 0.95 A rated; Irms
  0.72 A rated. GD requires Io 500 mA: met.
- On-time to 0.5 A: L·I/V = 47 µH × 0.5 / 3.2 V ≈ 7.3 µs.
- Average input at the 3.5 mA module current. Irms in Q1 and R19 is about Ipk·√(D/3), so R19 averages well under 10 mW.
- The worst DC case is in C097.

**Unproven.** The real peak current and switching frequency, which need an oscilloscope.

## C101 Effective capacitance and voltage margin

**Answer.** The voltage margin is ample: 50 V parts on rails of at most ±20.5 V, against GD's ≥25 V requirement. The effective
capacitance is low. Samsung's data shows CL10A105KB8NNNC keeps only 0.15 µF at 20 V and 0.21 µF at 15 V. At 18 V a single part
has 0.18 µF, below the SSD1680 sheet's "effective > 0.25 µF at 18 V DC bias". The Good Display requirement, X5R/X7R ≥25 V, is met,
and its own 1 µF/25 V example parts would hold even less at 20 V.

**Numbers** (SEM DC-bias data, 25 °C, 1 kHz):

| Rail | Operating V | Part(s) | ΔC | Effective |
|---|---|---|---|---|
| VGH | 20 V (≤20.5) | C22 + C27, 1 µF/50 V 0603 X5R | −84.9 % | 2 × 0.151 = 0.30 µF |
| VGL | −20 V | C23 + C28 | −84.9 % | 0.30 µF |
| VSH1 | 15 V | C19 | −78.7 % | 0.21 µF |
| VSL | −15 V | C21 | −78.7 % | 0.21 µF |
| VSH2 | 5 V | C20 | −34.4 % | 0.66 µF |
| VCOM | about −2 V (range −0.2 to −3) | C24 | −6.4 % | 0.94 µF |
| VDD | 1.8 V | C18 | −4.9 % | 0.95 µF |
| VCI | 3.3 V | C17 | −18.4 % | 0.82 µF |
| pump | about 20 V | C26, 4.7 µF/50 V 0805 X5R | −84.1 % | 0.75 µF |
| booster input | 3.3 V | C25, 4.7 µF/25 V 0805 X5R | −16.5 % | 3.9 µF |

- **Which capacitor the SSD1680 note covers.** SSD Table 13-1 prints the 0.25 µF at 18 V note in the C8 row, which is VCOM, X7R.
  It is unclear whether it is meant for the high-voltage rails.
  - Read literally: C24 is X5R, not X7R, but holds 0.94 µF at its real voltage.
  - Read as covering the high-voltage rails: C19 (VSH1) and C21 (VSL) fall short at 0.21 µF at 15 V. VGH and VGL pass with two
    parts each (0.36 µF at 18 V).
- **Effect.** Smaller effective capacitance means more ripple per booster pulse. An estimate: 6 µJ / 20 V ≈ 0.3 µC per pulse,
  about 1 V on VGH's 0.30 µF. On VSH1/VSL it also means weaker regulator stabilisation, against ±200 mV allowed (SSD p.40). The
  likely result is image-quality or regulator-stability problems, not damage.

**Finding C101-1 (B).**
- Anchor: C19 (pads.txt line 51; schematic `climasense.kicad_sch` line 39154) and C21 (line 57; schematic line 33438). Optionally
  C22, C23, C27 and C28.
- Source: SEM CL10A105KB8NNN DC-bias data; SSD Table 13-1 note; GD p.29 table.
- Smallest correction, keeping the recommended 1 µF:
  - For the prototypes, keep as is and judge the full and partial refresh images.
  - For the next board, use 1 µF/50 V X7R 0805 (Samsung CL21B105KBFNNNE: −25.3 % at 18 V, −30.5 % at 20 V, about 0.70 µF). The
    maker allows 0805, but this needs new lands.
- C24 X5R against the SSD1680 sheet's X7R for C8: C, no action, since Good Display allows X5R.

**Second method.** Two independent Samsung datasets agree: the 0603 and 0805 X5R parts lose 84 to 85 % at 20 V.

**Unproven.** Ageing, temperature, and small-signal ripple frequency. The data is at 1 kHz.

## C102 Open contacts at the booster lines or the connector

**Answer:**

- **GDR contact open:** R18 holds Q1 off and the booster never runs. The image does not change, but the firmware still reports
  success because BUSY behaves normally. Harmless loss of function.
- **RESE contact open:** R19 stays on the board, but the controller loses its current sense. On-times are then limited only by the
  circuit, at most about 0.93 A, which is within L2's Isat and Q1's rating. VGH ripple and overshoot grow by about 1 V. Plausibly
  no damage.
- **VGH contact (pin 21) open:** the controller loses its feedback while the board-side booster keeps charging the board's VGH
  capacitors. The same runaway as D2 open (C095): VGH and SW go past 30 V, and VGL at the still-connected pin 23 goes past −20 V.
  This is plausible and can damage Q1, D2 and the panel.
- **Other pins open:**
  - VGL: an unloaded pump stays bounded at about −19.6 V by VGH's regulation. Image fails.
  - VSH1, VSH2, VSL, VCOM or VDD: missing stabilising capacitors. Malfunction is possible; damage is unlikely; BUSY time-outs are
    handled by the firmware.
  - VCI/VDDIO: two pins in parallel; one open still carries a few mA. Both open means the panel is back-powered through its input
    clamps (VIN above VCI + 0.5 V), limited by GPIO drive and the 10 kΩ and 100 kΩ pull-ups. Contained.
  - VSS (pin 17): the panel ground floats through its clamps. BS1 stays on GND, so 4-wire mode is kept.
  - BUSY: the ESP pull-up makes it read high, so `start()` times out three times and stops. The booster is never activated.
  - CS#, SCK, SDA, D/C#, RES#: no communication, no damage.

**Credibility.** A skewed or partly inserted tail can open the edge contacts (pins 21 to 24, or 1 to 3) while the rest connect.
That is a credible handling defect by the owner. With 0.25 mm panel contacts against the connector's recommended 0.35 mm, the
lateral margin is small.

**Finding C102-1 (B).**
- Anchor: J5 pin 21 /EPD_VGH (`nets.csv` line 146), with D2, Q1 and J5 pin 23.
- Source: SSD p.8 to 9 and p.12 (VGH is both the booster output and the only regulated rail; no FB pin); calculation as in C095.
- Not a design error: the reference circuit is identical.
- Smallest correction:
  - Inspect the insertion: tail straight, fully seated against the 2.1 mm depth, lock closed.
  - During the first full refresh, the owner watches TP18 and TP20 with the multimeter. Expect about +20 V and −20 V during the
    roughly 3 s BUSY phase, falling afterwards. If either reads beyond about ±22 V, unplug at once.
  - A firmware check is not possible, because the bus is write-only.
- **Exposure:** every refresh (every 60 s by default) until someone notices. That is acceptable under bench supervision, but it
  should be closed (for example by confirming the image) before unattended use.

## C103 Logic levels

**Answer.** Every line has margin except module-to-panel high level. There, ESP VOH minimum (0.8 × VDD) equals panel VIH minimum
(0.8 × VDDIO) at the same 3.3 V rail, so the guaranteed margin is 0 V on paper. In practice it is about 0.6 V or more, because both
are CMOS loads at nA levels. The low level has 0.33 V margin. BUSY, from panel to ESP, has 0.5 V margin both ways.

**Numbers**

| Direction and level | Driver | Receiver | Margin |
|---|---|---|---|
| ESP → panel, low | ESP VOL ≤0.1 × VDD = 0.33 V | panel VIL ≤0.2 × VDDIO = 0.66 V | 0.33 V |
| ESP → panel, high | ESP VOH ≥2.64 V (high-Z load) | panel VIH ≥2.64 V | 0 V |
| panel → ESP (BUSY), high | VOH ≥0.9 × VCI = 2.97 V at −100 µA | ESP VIH ≥0.75 × VDD = 2.475 V | 0.50 V |
| panel → ESP (BUSY), low | VOL ≤0.33 V at 100 µA | ESP VIL ≤0.825 V | 0.50 V |

- Panel inputs (SCL, SDA, CS#, D/C#, RES#) load at most about 1 µA. The ESP's VOH, measured at high-impedance load, is
  effectively VDD minus a few mV, so physically there is about 0.6 V of margin.
- On BUSY low, the ESP's 45 kΩ pull-up drives about 73 µA into the panel, below the 100 µA test condition.
- Both ends share +3V3, so the levels track.
- Sources: GD p.10, SSD p.40, ESP Table 6-3.

**Finding C103-1 (C).** Anchor: U4 IO15, IO16, IO17, IO20 to J5 pins 11 to 14. Spec-level zero margin at the high level. No action:
matching rails and CMOS loading make it a paper limit.

## C104 Bus clock and timing

**Answer.** The 4 MHz SCL is 5 times below the 20 MHz write limit. The high and low phases (125 ns), data setup (about 125 ns
against 10 ns) and data hold (about 125 ns against 40 ns) have large margin. Line delay and skew are negligible (traces 56 to 78 mm,
under 1 ns). Read mode is not used. CS# setup is met (125 ns against 60 ns).

CS# hold after the last falling SCL edge (≥65 ns) is **not shown**. The device configuration leaves `cs_ena_posttrans` at its
default of 0 (`esp_panel_bus.cpp` lines 70 to 75), and I could not confirm what ESP-IDF 6.1.1's hardware chip select does then.

**Numbers**

- Timing limits (GD p.13 and SSD p.42): fSCL ≤20 MHz; tCSSU ≥60 ns; tCSHLD ≥65 ns; tCSHIGH ≥100 ns; tSCLHIGH/LOW ≥25 ns;
  tSISU ≥10 ns; tSIHLD ≥40 ns.
- Mode 0: data changes on the falling edge and is sampled on the rising edge, so setup and hold are about half a period.
- D/C# is set while CS# is high, between separate transactions (`command()`), and the gap between transactions is microseconds
  against tCSHIGH ≥100 ns.
- Traces (pcbnew): SCK 62.7 mm, MOSI 55.7 mm, CS 78.1 mm, D/C 66.9 mm, each with 2 to 3 vias, plus about 15 mm of tail.
  Capacitance is about 10 to 20 pF. At drive capability 1 (about 10 mA) the rise time is about 5 to 7 ns, far below the 125 ns
  half period.
- Critical length for reflections is about tr / (2 × 6.5 ps/mm) ≈ 200 mm or more, so the lines are electrically short.
- Firmware delays: reset low 10 ms, then 10 ms; 10 ms after SW reset; BUSY polled every 10 ms. These match GD's operating sequence
  (p.31).

**Finding C104-1 (B).**
- Anchor: `firmware/components/display/src/esp_panel_bus.cpp` lines 70 to 75 (`spi_device_interface_config_t device`).
- Source: GD p.13, SSD p.42 (tCSHLD ≥65 ns).
- Smallest correction: set `device.cs_ena_posttrans = 1` (250 ns at 4 MHz). No hardware change, no effect on normal use other
  than about 250 ns per transaction.
- Optionally also `cs_ena_pretrans = 1`. ESP-IDF documents pretrans as effective only in half-duplex, so that would also need
  `SPI_DEVICE_HALFDUPLEX`, which is fine for this write-only bus.
- **Unproven.** The actual chip-select hold with default settings. It needs the IDF source or a logic analyser.

---

## Datasheet findings (matches, gaps, rejected options)

| Part | Value or bound | Conditions | Source | Status |
|---|---|---|---|---|
| Panel VCI | 2.2 / 3.0 / 3.7 V; absolute maximum 4.0 V; VIN ≤VCI + 0.5 V; Topr 0 to 50 °C | 25 °C | GD p.9 and 10 | match (3.26 to 3.36 V) |
| Panel current | 3.5 mA typical operating; deep sleep 1 to 5 µA; full / fast / partial update 3 / 1.5 / 0.42 s | 3.0 V, 25 °C | GD p.10 | used |
| Panel handling | no connect or disconnect while operating | — | GD p.37 | owner rule (C093) |
| SSD1680 | VCI absolute maximum 6.0 V; VGH 19.5 to 20.5 V; VSH1 14.8 to 15.2; VSL −15.2 to −14.8; VCOM −2.2 to −1.8 V; gate ±20 V and 40 V p-p; IVSH/IVSL ≤800 µA, IVCOM ≤100 µA | POR settings | SSD p.40 and 41 | used |
| SSD1680 | no published GDR level, RESE threshold, frequency or limits on VGH/VGL/VSH pins | — | SSD | **gap** |
| SSD1680 C8 | X7R, at least 0.25 µF effective at 18 V | — | SSD Table 13-1 | C24 is X5R; the high-voltage rails do not meet it (C101) |
| SSD1680 Q1 | VGS(th) ≤1.3 V, RDS(on) ≤2.1 Ω at 2.5 V | — | SSD Table 13-1 | Si1308EDL 1.5 V maximum; rejected in favour of the panel maker's ≤1.5 V |
| Si1308EDL | VDS 30 V; VGS ±12 V; VGS(th) 0.6 to 1.5 V; RDS(on) ≤0.185 Ω at 2.5 V and 0.5 A; ID 1.5 A (TA 25 °C), IDM 6 A; Qg 1.4 nC typical at 4.5 V; no avalanche rating | TJ 25 °C | SI p.1 and 2 | match / gap (avalanche) |
| MBR0530T1G | VRRM 30 V; IF(AV) 0.5 A; IFSM 5.5 A; VF ≤0.375 V at 0.1 A, ≤0.43 V at 0.5 A; IR 130 µA at 30 V, 20 µA at 15 V; dv/dt 1000 V/µs; TJ ≤125 °C | 25 °C | MBR p.2 | match; dv/dt unverified |
| MF-FSMF010X-2 | Ihold 0.10 A, Itrip 0.30 A (23 °C); Vmax 15 V; Imax 40 A; R 0.9 to 6.0 Ω; trip ≤1.0 s at 0.5 A; tripped 0.5 W typical; Ihold 0.13 / 0.11 / 0.10 / 0.08 / 0.07 / 0.06 / 0.05 / 0.03 A at −40 / 0 / 23 / 40 / 50 / 60 / 70 / 85 °C; reflow only, not hand solder | still air | PTC p.1 to 4 | match |
| SWPA4030S470MT | 47 µH ± 20 %; DCR 0.445 Ω typical, 0.579 Ω maximum; SRF ≥8.4 MHz; Isat 0.95 A (1.00 typical); Irms 0.72 A (0.80 typical) | 100 kHz, 1 V | SW p.8 | match (GD: 500 mA) |
| CRCW08052R20FKEAHP | 0.5 W P70; 1.5 W at 105 °C terminal; 150 V; single pulse about 7 W at 10 ms, about 2.5 W at 0.1 s, about 0.9 W at 1 s | — | HP p.1 and 5 | match |
| CL10A105KB8NNNC | ΔC −4.9 / −18.4 / −34.4 / −78.7 / −84.9 % at 1.8 / 3.3 / 5 / 15 / 20 V | 25 °C, 1 kHz | SEM | margin (C101) |
| CL21A475KBQNNNE | −16.5 % at 3.3 V; −84.1 % at 20 V | same | SEM | adequate |
| CL21A475KAQNNNE | −16.5 % at 3.3 V (25 V part) | same | SEM | adequate |
| CL21B105KBFNNNE (option) | −25.3 % at 18 V; −30.5 % at 20 V | same | SEM | proposed for the next board |
| CL10A225KB8NNNC (option) | −85.2 % at 20 V | same | SEM | **rejected**: no gain |
| KH-FPC0.5-H2.0SMT-24P | dual contact; insertion depth 2.1 mm; FPC 0.30 ± 0.02 mm, contact 0.35 ± 0.03 mm, stiffener ≥4.5 mm; 0.5 A per pin; 50 V; 20 mating cycles; "FPC not mating condition banned closure" | — | KH | match / C092-1 |
| ESP32-C6 I/O | VIH ≥0.75 VDD, VIL ≤0.25 VDD, VOH ≥0.8 VDD, VOL ≤0.1 VDD (high-Z); RPU 45 kΩ | 3.3 V, 25 °C | ESP Table 6-3 | C103 |
| TPS62932 | VFB 788 to 812 mV (0 to 85 °C); OVP 112 to 118 %; HS limit about 3.3 A typical (Fig. 8-13) | — | TPS | C093 and C099 |

## Checked and found right

- Every J5 pin's function and net. Diode polarities. Q1 pinout (G1, S2, D3). R18 and R19 values and placement.
- BS1 tied to GND for 4-wire SPI, matching the firmware.
- The pull-ups keep CS# and RES# defined during ESP reset. The ROM log on TXD0 (D/C) toggles only while CS# is high: harmless.
- Firmware sequence against GD p.31, including deep sleep after each refresh and the maker's "full after 5 partials" advice.
- The firmware stops retrying on BUSY faults, so it never activates the booster without a healthy BUSY handshake.
- CPL rotations and centroids against JLC footprints for Q1, D2 to D4 and J5. J5 pads checked against the Gerber.
- No unrouted nets. GND pours on both layers. SW traces 0.3 mm and EPD_3V3F traces 0.4 mm wide (enough for under 1 A).
- Paste area ratio 1.05 on the J5 contacts.

## Could not check

- Q1 gate amplitude, booster peak current and frequency, switch-node slew and ringing, VGH/VGL ripple (oscilloscope or SSD1680
  internals).
- The SSD1680's response to feedback loss (C095, C102).
- Actual chip-select hold with ESP-IDF 6.1.1.
- Fold fit in the printed case (no STEP analysis of bracket and tail).
- PTC tripped power at 3.3 V.
- Temperature of the F1 hot spot under the panel.

## Findings by priority

| Priority | ID | Anchor | Short statement | Smallest check or correction |
|---|---|---|---|---|
| A | — | — | none | — |
| B | C095-1 | D2 (SW → VGH) | D2 open plausibly drives VGL, SW, Q1, D3 and D4 beyond 30 V and beyond −20 V at the panel; F1 does not stop it | unpowered diode tests TP31 → TP18 and TP20 → GND; powered TP18 ≈ 3.0 to 3.2 V before the panel is ever connected |
| B | C102-1 | J5 pin 21 VGH | an open VGH contact loses feedback, with the same runaway | inspect the insertion; watch TP18/TP20 during the first refresh and unplug beyond ±22 V |
| B | C101-1 | C19, C21 (and C22, C23, C27, C28) | 1 µF/50 V 0603 X5R keeps 0.15 to 0.21 µF at 15 to 20 V, below the SSD1680's 0.25 µF at 18 V | prototypes: judge the image; next board: 1 µF/50 V X7R 0805 (CL21B105KBFNNNE) |
| B | C104-1 | `esp_panel_bus.cpp` lines 70 to 75 | CS# hold ≥65 ns not shown with `cs_ena_posttrans = 0` | set `cs_ena_posttrans = 1` |
| C | C092-1 | J5 / tail | panel contact 0.25 mm and 0.30 ± 0.03 mm against the connector's 0.35 ± 0.03 and 0.30 ± 0.02 mm | visual check after insertion |
| C | C093-1 | J5 pins 15/16 | panel always powered; maker forbids hot plugging | connect or remove only unpowered, with TP18/TP20 at about 0 V |
| C | C099-1 | J5 pins 15 to 18 | VCI and VDD faults bypass F1, bounded only by the buck and the eFuse | none for the prototypes; review before unattended use |
| C | C103-1 | U4 to J5 pins 11 to 14 | VOH minimum equals VIH minimum on paper | none |
| C | C101 (C24) | C24 | X5R where the SSD1680 sheet lists X7R; Good Display allows X5R | none |

Totals: A 0, B 4, C 5.

Batch exposure: both prototypes share every design-level item (C101-1, C104-1, C093-1, C099-1, C103-1). C095-1 and C102-1 are
per-unit assembly or handling defects, contained to the affected unit. All are detectable or bounded with the multimeter checks
above, under bench supervision and before unattended use.

## Summary table

| ID | Answer in a few words | Evidence class | Second method |
|---|---|---|---|
| C091 | matches the panel maker's reference pin by pin; F1 is a justified addition | read | yes (JLC footprints, CPL, DRC/ERC) |
| C092 | pin n lands on pad n; dual-contact connector | read, measured (board file) | yes (Gerber flashes) |
| C093 | 3.26 to 3.36 V, below the 4.0 V maximum; decoupled as the maker requires; plug only unpowered | read, calculated | no (single sources) |
| C094 | 30 V parts at about 21 V; meet the maker's limits; slew and gate level unknown | read, calculated | no (needs parts and an oscilloscope) |
| C095 | D3/D4 open harmless; D2 open plausibly passes 30 V | calculated | no (cannot be shown without parts) |
| C096 | VGH short tripped by F1 within ms; other rails bounded by booster/F1; VDD not behind F1 | calculated | partly (derating and curve) |
| C097 | 0.37 to 0.93 A, R19 up to 1.9 W for about 0.01 to 0.1 s; then about 0.18 A | calculated | partly (derating and curve) |
| C098 | mA in use, under 50 mA at start, above 0.37 A on faults; fits 0 to 85 °C | read, calculated | yes (table and curve) |
| C099 | VCI, VDD, logic and runaway faults not interrupted | calculated | no |
| C100 | average mA; peak under 0.93 A, below Isat 0.95 A and Irms 0.72 A; R19 within pulse rating | read, calculated | no (peak needs parts) |
| C101 | voltage margin ample; effective 0.15 to 0.21 µF on high-voltage rails | read (maker data), calculated | yes (two Samsung datasets) |
| C102 | GDR open safe; RESE open plausibly safe; VGH open plausibly runs away | calculated | no (cannot be shown without parts) |
| C103 | margin on all lines except a paper 0 V at ESP high level | read | no |
| C104 | 4 MHz ample; CS# hold unproven | read, calculated | no (needs IDF source or a logic analyser) |
