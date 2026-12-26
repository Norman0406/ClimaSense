# Blind review 6290791d: display and radar interfaces (C104–C120)

## Inherited hints and inputs

- **Inherited hints.** The process files loaded automatically (CLAUDE.md, AGENTS.md) contain process rules only, no engineering content. I treated CONTEXT.md, mechanical/DIMENSIONS.md, order/ORDER.md and all comments in the files as designer claims, not evidence. I opened no project guide, repository, parent or sibling directory, or earlier report.
- **Inputs used.** All inputs came from this folder:
  - `hardware/`: kicad_pcb, kicad_sch, nets.csv, parts.csv, pads.txt and schematic.pdf.
  - `fab/gerbers/climasense-PTH.drl`.
  - `mechanical/`: the STEP files and the GDEY0213B74 specification (Rev 1.0, 2021-03-17).
  - `firmware/`.
  - `order/ORDER.md`.
- **Measurement tools.** Board measurements were scripted with KiCad 10.0.8 pcbnew Python. The scripts are in `scratch/scripts/`: tracks.py, couple.py, xlayer.py, refplane.py, zones.py and fptext.py. The STEP faces were read with my own parser, `scratch/scripts/stepfaces*.py`.
- **Coordinates.** Board coordinates below are relative to the board origin (KiCad 100, 60). x runs from the antenna end, y down from the top edge, in mm.
- **Primary sources downloaded.** Each is in its own folder in `scratch/`:
  - ESP32-C6 datasheet v1.6 and ESP32-C6-WROOM-1 datasheet v1.4 (espressif.com).
  - SSD1680 datasheet Rev 1.4, Apr 2021 (Solomon Systech, copy hosted by Newhaven Display).
  - Good Display precautions page, https://www.good-display.com/news/80.html. Spec p37 links to it.
  - HLK-LD2412 user manual V1.01, 2024-04-18 (d.hlktech.net).
  - HLK-LD2410S user manual V1.2, 2023-10-31. This is a distributor mirror (elemon.com.ar); I found no Hi-Link copy.
  - TI TPS25200 SLVSCJ0F, Jul 2025.
  - TI TPS6293x SLUSEA4D.
- **Missing inputs and gaps:**
  - The Good Display "ePaper Display Usage Guidelines" PDF returned HTTP 403 (folder `dl_gd_guide`).
  - Hi-Link's "MMWAVE Sensor Radome Design Guide" was not obtained.
  - I found no official LD2410S manual and no maker 3D model for either radar module.
  - No pin cross-section, VOH/VIH or supply tolerance is published for either radar module. No peak current is published for the LD2410S.
  - No absolute maximum for VGH/VGL is published in the SSD1680 datasheet.
  - I did not read the datasheets for MBR0530, Si1308EDL or MF-FSMF010X. For their ratings I relied on the requirements in the panel spec p29.
  - The ESP32-C6 output rise time is unspecified.
  - PETG permittivity and the print tolerances are unknown.
  - No parts, oscilloscope or printed case were available, so nothing was measured on hardware.

## Intended operation (inventory)

- **Board.** ClimaSense rev 2.0, 127 × 34 mm, 2 layers, 1.6 mm. JLCPCB assembles 2 boards, top side only.
- **What the owner does** (CONTEXT.md:40): solders the radar module into J6 (12 plated holes), plugs the GDEY0213B74 panel into J5, then prints and closes the PETG case.
- **Supply chain.** +5V comes from U15, a TPS259474L eFuse on VBUS. +3V3 comes from U2, a TPS62932:
  - RT is tied to GND, so it runs at 1.2 MHz, in PFM at light load.
  - R3 470 Ω / R4 150 Ω set 3.307 V.
  - Its EN comes from U15's PG.
- **Display path.**
  - J5 is a 24-pin, 0.5 mm FPC connector at pad x 63.58.
  - Signals: SCK IO15, MOSI IO20, CS IO17 (U0RXD), DC IO16 (U0TXD), RST IO8, BUSY IO6 (firmware `components/board/include/board/pins.h:103-113`).
  - The booster F1 – L2 – Q1 – R19 – D2/D3/D4 – C26 is the maker's reference circuit (spec p29), plus the PTC F1 (MF-FSMF010X-2, 0.1 A hold).
  - The firmware uses SPI2 in mode 0 at 4 MHz (`components/display/src/esp_panel_bus.h:18`) with GPIO_DRIVE_CAP_1 (`esp_panel_bus.cpp:79`).
- **Radar path.**
  - J6 takes one module: LD2412 (7 pins, on RADAR_5V) or LD2410S (5 pins, on RADAR_3V3).
  - U13 TPS25200 switches +5V to RADAR_5V. EN is RADAR_EN (IO3), with R15 100k pull-down. R28 is 330k.
  - U14 TPS25200 switches +3V3 to RADAR_3V3. EN is SENS_EN (IO10), shared with the sensor LDO U3. ILIM is R32 ∥ R33 = 248.1k.
  - The serial lines are RADAR_TX (IO19) and RADAR_RX (IO18).

---

## C104 – Logic levels on the display lines

**Answer.** Every display line meets the other side's threshold, but on paper the processor-to-panel high level has zero guaranteed margin. The other directions and levels have about 0.33–0.50 V. Both sides share +3V3 (J5 pins 15/16 VDDIO/VCI and the ESP VDD are on the same net), so the thresholds track each other.

**Numbers and evidence.**

| Direction | Driver guarantee | Receiver threshold | Guaranteed margin at 3.3 V |
|---|---|---|---|
| ESP → panel high (SCK, MOSI, CS, DC, RST) | VOH ≥ 0.8 VDD (ESP32-C6 v1.6 Table 5-4, high-impedance load) | VIH ≥ 0.8 VCI (GDEY spec p10; SSD1680 Rev 1.4 Table 11-1, 0.8 VDDIO) | **0 V** |
| ESP → panel low | VOL ≤ 0.1 VDD | VIL ≤ 0.2 VCI | 0.33 V |
| Panel → ESP high (BUSY) | VOH ≥ 0.9 VCI at −100 µA (spec p10) | VIH ≥ 0.75 VDD | 0.495 V |
| Panel → ESP low (BUSY) | VOL ≤ 0.1 VCI at 100 µA | VIL ≤ 0.25 VDD | 0.495 V |

- **Load.** The panel inputs are CMOS gates, so the ESP output load is in the µA range. A CMOS output at that load sits within tens of mV of the rail, about 0.66 V above VIH; this is typical behaviour, not a guarantee.
- **BUSY pull-up.** The internal 45 kΩ pull-up on BUSY (`esp_panel_bus.cpp:56`) adds about 73 µA. That is within the panel's 100 µA VOH test current.
- **Conditions.** The ESP DC table is given only at 3.3 V, 25 °C. The panel table is at VCI 3.0 V, 25 °C, and expressed as a fraction of VCI. Over temperature, neither maker publishes values.
- **Boot and strapping behaviour, checked and found right:**
  - EPD_DC is U0TXD, so ROM boot logging toggles DC. CS stays high through R20 (100k) and the U0RXD weak pull-up, so the panel ignores it.
  - EPD_RST is GPIO8, a strapping pin, which must be high for download boot. R8 (10k pull-up) supplies that, and it keeps the panel out of reset.
  - SCK on GPIO15 (strapping) is not loaded by the panel input.
- **Finding C104-1 (priority C).** The ESP VOH minimum equals the panel VIH minimum: zero guaranteed margin.
  - Anchor: J5 pins 10–14, nets EPD_RST / EPD_DC / EPD_CS / EPD_SCK / EPD_MOSI.
  - Source: ESP32-C6 v1.6 Table 5-4 and GDEY0213B74 spec p10.
  - Smallest correction: none needed in hardware. If a check is wanted, read TP5/TP6/TP7 with a meter while static high (expect > 3.2 V).

**Second method.** None. A datasheet comparison does not have one; a meter at the TPs on the prototype would serve.

**Unproven.** Levels over temperature, and the panel's input hysteresis.

## C105 – Conductive layer behind the panel

**Answer.** The panel specification is silent, but the maker's precautions page, linked from spec p37, states the mid-frame between the module and the system PCBA "must be electrically conductive to mitigate EMI risks". This design puts a non-conductive PETG deck and air between the panel and the switching regulators and RF module.

**Numbers and evidence.**
- **Maker's statement.** Good Display, https://www.good-display.com/news/80.html (saved in `scratch/dl_gd_prec`): "The mid-frame material between the EPD module and system PCBA must be electrically conductive…". The spec itself (Rev 1.0, pp. 1–37) has no such clause. The full guideline PDF was refused (403).
- **Stack, from the STEP files:**
  - Panel back on the deck top at z 4.75.
  - bracket.step deck: 1.2 mm PETG from z 3.55 to 4.75, covering x 12.5–71.5, y 2.0–31.2.
  - 3.55 mm of air down to the board top.
  - No metal or foil part in hardware/parts.csv or the mechanical files.
- **Noise sources under the panel area** (x 12.5–71.7):
  - U4 ESP32-C6-WROOM-1 module, x ≤ 25.8 (Wi-Fi/BLE).
  - U2/L1 buck at x 32–38 (1.2 MHz, PFM bursts).
  - Display booster L2/Q1/D2–D4 at x 45–61.
- **Board ground.** The board does have GND pours on F.Cu and B.Cu over x 7.1–90.75 (zones.py). That ground is 4.75 mm below the panel and has components on top of it, so it is not a conductive mid-frame.
- **Finding C105-1 (priority B: EMC and image-quality margin, no hazard).** The design departs from the maker's mid-frame requirement.
  - Anchor: bracket.step deck top z 4.75; J5 / panel area x 12.5–71.7.
  - Source: Good Display precautions page, as above.
  - Smallest correction: add a GND-referenced conductive layer (Cu or Al foil tape with conductive adhesive) on the deck top under the panel. Insulate it from the FPC and the J5 contacts, for example with Kapton on its FPC-side edge, and tie it to a GND point such as TP4/TP13/TP30 or a mounting pad.
  - Effect on normal use: it adds about 0.05–0.1 mm to the stack. That uses part of the 0.25 mm nominal lip gap (see C106), so the deck or lip height must absorb it.
  - Check: display refresh tests with Wi-Fi transmitting and the buck under load, with and without the foil. A change in ghosting or a failed refresh tells you whether the foil is needed.

**Second method.** None needed; this is a document reading.

**Unproven.** Whether this panel and board actually show EMI artefacts. No measurement was possible.

## C106 – Case pressure on the glass

**Answer.** Nominally the front-shell lip clears the glass top by 0.25 mm, and the skirt pocket clears the panel outline by 0.1 mm per side. With worst-case tolerances, the lip can bear about 0.05 mm into the glass border and the pocket can pinch the edges. The force is then set by the screw clamp and is unbounded by design. The maker allows no pressure on the glass ("Never apply pressure to the glass area"; "Limit load to less than 1 kg"), so the worst case is outside the maker's limits.

**Numbers and evidence.**
- **Lip, from front-shell.step:**
  - The lip's bottom face is at z 6.0, spanning x 12.3–63.85, y 1.8–31.4. The window edges are at x 14.2 / 63.85 and y 3.7 / 28.5.
  - The panel top is deck 4.75 + panel 1.0 = 5.75, so the nominal gap is 0.25 mm.
  - The lip overlaps the glass border by 1.7 mm (left), 1.7 mm (top) and 2.7 mm (bottom).
  - On the FPC side (x 63.85–71.9) the shell underside is at z 6.6, which is clear.
  - VISIBLE [14.35 … 63.7] lies inside WINDOW [14.2 … 63.85], so the lip does not cover the active area.
- **Panel thickness.** 1.0 ± 0.1 mm (spec p7).
- **Pocket and outline.** The skirt inner walls at x 12.3 / 71.9 and y 1.8 / 31.4 give a 59.6 × 29.6 mm pocket. The panel outline is 59.2 ± 0.2 × 29.2 ± 0.2 (spec p7), so up to 59.4 × 29.4: a minimum clearance of 0.1 mm per side.
- **Stack-up.** I assumed ±0.1 mm for each printed height (shell lip and deck/posts) and the panel ±0.1 mm:
  - Worst case: 0.25 − 0.3 = −0.05 mm, a clamp.
  - RSS: ±0.17 mm, which stays positive.
  - FDM internal dimensions typically print 0.1–0.2 mm undersize, so the lateral pinch is the more likely contact.
- **Foam.** No foam or gasket part appears in parts.csv, although DIMENSIONS.md defines FOAM_MIN 0.25. Nothing compliant limits the force.
- **Maker limits.** Spec p37 (1): "Do not apply pressure to the EPD panel". Good Display news/80: "Never apply pressure to the glass area of the display", "Limit load to less than 1kg to prevent damage to bonds". No numeric pressure limit is given.
- **Finding C106-1 (priority B: yield / glass breakage of one panel in each of 2 units).**
  - Anchor: front-shell.step lip z 6.0 and skirt x 12.3–71.9 / y 1.8–31.4; bracket.step deck z 4.75.
  - Source: spec p7 and p37; Good Display news/80.
  - Smallest correction: before fitting the panel, measure the printed parts with calipers:
    - pocket width and height ≥ 59.5 × 29.5;
    - lip-underside height above the deck top ≥ 1.15 mm, using a feeler or a 1.1 mm test piece.
  - If a measurement fails, sand or reprint. Alternatively add a 0.2–0.3 mm compressible foam strip on the lip, as the constant FOAM_MIN implies.
  - The check detects the clamp before the glass is loaded, and its result decides between closing, sanding and reprinting.

**Second method.** The STEP face extraction gave the heights and walls; DIMENSIONS.md gives the same constants (designer claim). Both come from the same CAD, so this is a shared assumption.

**Unproven.** The actual print tolerances and the screw clamping force.

## C107 – Live insertion of the panel

**Answer.** The maker forbids connecting or disconnecting the panel while it is in operation (spec p37, precaution 2; news/80: "Insert FPC cables squarely", "Never remove flex cables without unlocking holding tabs"). Several J5 pins are live whenever USB is present. Only procedure prevents live insertion; nothing in hardware or firmware does.

**Live J5 pins whenever VBUS is present** (from nets.csv, pads.txt and firmware):
- 15/16 +3V3 (VDDIO, VCI).
- 10 EPD_RST, high via R8 10k.
- 12 EPD_CS, high via R20 100k.
- 11 EPD_DC (U0TXD), which toggles with ROM log output at boot.
- 9 BUSY, with the internal pull-up after init.
- 13/14 SCK/MOSI, driven after display init.
- 21 VGH at about 3.2 V through the DC path +3V3 – F1 – L2 – D2 (the booster is off).
- 2 GDR and 3 RESE are held at GND by R18 (1M) and R19 (2.2 Ω).
- 8 and 17 are GND.

**What bounds harm.** A skewed FPC can bridge pin 16 (+3V3) to pin 17 (GND). That is limited by the TPS62932 current limit and the U15 eFuse. It can damage contacts, the panel or the ESP I/O of the same unit; it is not a safety hazard. Exposure begins only during owner assembly; once the case is closed, J5 is not accessible.

**Finding C107-1 (priority C: procedure).**
- Anchor: J5 pins 9–16 and 21.
- Source: spec p37.
- Smallest correction: an assembly instruction. Unplug USB and confirm TP2 (3V3) reads 0 V before opening or closing the J5 latch. Note that ORDER.md asks the assembler not to operate the latch, so the owner operates it.
- A hardware interlock would not give a net benefit for 2 supervised prototypes.

**Second method.** Not applicable (document and netlist reading).

**Unproven.** Nothing material.

## C108 – Crosstalk on the display lines

**Answer.** The display lines run in long 0.2 mm-gap bundles of up to 40 mm. With drive cap 1 at 4 MHz, I estimate the coupled noise peaks at about ≤ 0.3 V. That is below the about 0.66 V threshold margins on actively driven victims, so it should not cross a threshold. This is an estimate only, with no second method.

**Numbers and evidence (measured with couple.py / xlayer.py / refplane.py).**
- **Main bundle.** B.Cu, 0.2 mm tracks at 0.4 mm pitch, at y 4.7–7.1, x ≈ 31–46. A second section runs at y 9.7–11.9, x 14–27. Order from the top: RADAR_RX, RADAR_TX, EPD_MOSI, EPD_SCK, EPD_CS, EPD_DC, RADAR_EN.
- **Same-layer parallel lengths at 0.2 mm gap:**
  - CS–SCK 40.0 mm, CS–DC 30.4 mm, MOSI–SCK 26.3 mm.
  - DC–RADAR_EN 26.5 mm, MOSI–RADAR_TX 20.7 mm.
- **F.Cu near J5, 0.3 mm gap:**
  - MOSI–SCK 11.7 mm, DC–RST 7.9 mm, CS–DC 6.2 mm, BUSY–RST 5.8 mm, CS–SCK 4.7 mm.
- **Reference plane.** The opposite-layer GND fill is 1.5 mm away and covers 50–82 % of each route (SCK 75 % on F.Cu / 82 % on B.Cu; BUSY about 50 %).
- **Estimate (calculated).** The ESP rise time is not specified; I assumed about 2 ns for drive cap 1 into about 10 pF.
  - Mutual coefficients for h 1.5 mm and pitch 0.4 mm: kL ≈ 0.5, kC ≈ 0.3.
  - The lines are electrically short (TD ≈ 0.26 ns for 40 mm), so the near-end crosstalk is about 0.075 V capacitive + 0.2 V inductive, and the far-end crosstalk about 0.03 V. Peak ≈ ≤ 0.3 V.
  - All victims are actively driven (or pulled up, in the case of BUSY), against a VIL of 0.66 V and a typical VIH margin of about 0.66 V.
- **Panel tail.** The tail is the maker's design and is rated for 20 MHz SPI (spec p13). 4 MHz is used.
- **Mode 0 timing.** Data changes on the falling SCK edge, so MOSI edges coincide with SCK falling edges. A glitch on a falling SCK edge would need to exceed the input hysteresis to double-clock. With the panel hysteresis unknown, this is the one plausible path; at ≤ 0.3 V it is unlikely.

**No fault found.**

**Second method.** None. This is an estimate only, with no oscilloscope. A single probe check of SCK at J5 (TP5) for monotonic edges on a prototype would settle it.

**Unproven.** The ESP rise time, the panel input hysteresis and the actual waveforms.

## C109 – Single opens at J5 and in the booster

**Answer.** Most single opens only stop the display: harmless loss of function. Three opens can push a panel or board part beyond its operating range, but no published absolute maximum is shown to be passed. These are VGH (J5 pin 21) or D2 open, VSS (pin 17) open, and VDDIO open with driven inputs. Damage stays within the one unit, bounded by F1 (0.1 A hold), the 30 V parts and the firmware busy timeouts. The topology equals the maker's reference circuit (spec p29), so the exposure is the same as in the maker's design. **No design fault found.**

**Reference requirements** (spec p29, read as requirements):
- Capacitors ≥ 25 V. The design uses 50 V rail capacitors and C26 4.7 µF/50 V. C25 is 4.7 µF/25 V on the 3.3 V side.
- MBR0530: ≥ 30 V, Io ≥ 500 mA, Vf ≤ 430 mV. The design uses MBR0530T1G for D2–D4.
- Si1308EDL: BV ≥ 30 V, Vgs(th) ≤ 1.5 V, Rds(on) ≤ 400 mΩ. Q1 is exactly that part.
- L1 per NR3015, 500 mA. L2 is SWPA4030S470MT, 47 µH.
- The reference has no fuse. F1 is a departure that limits sustained current only, and its resistance (about Ω level, not read) adds a small drop at booster start-up. Effect on normal use: the booster input sees about 3.2 V minus the PTC drop, still above VCI min 2.2 V. Not measured.

**Opens and their effect** (calculated from the circuit):

| Open | Effect |
|---|---|
| GDR (J5 pin 2) | R18 holds the gate low; boost off; no stress. |
| RESE (pin 3) or R19 | Current sense lost. The peak is limited by R19 / the inductor DCR and F1, about ≤ 0.5–0.8 A for short times; the Q1/MBR0530 pulse ratings were not read. |
| Q1 any pin, L2, F1, C26, D3, D4 | No boost or no VGL; loss of function. |
| One capacitor of a pair | Loss of margin only. |
| VGL pin 23 | The board-side VGL node is pumped to about −20 V; parts rated 30–50 V. |
| **VGH pin 21 or D2** | The controller loses its VGH feedback (assumed from the SSD1680 block diagram, where VGH is sensed on its own pin), so the boost runs at maximum duty during a refresh. The SW node rises until Q1 avalanches (BV ≥ 30 V). The pump can drive board VGL and panel pin 23 toward −30 V, beyond the SSD1680 operating range (VGL ≥ −20 V; VGATE p-p ≤ 40 V, Table 11-1). The datasheet gives no absolute maximum for VGL. D2/D3 and Q1 would sit at their 30 V ratings. The firmware busy timeouts end the refresh (`components/display/src/ssd1680.cpp:121-127`). |
| VSS pin 17 | The chip returns through BS1 (pin 8 GND) and the input ESD diodes. Input voltages exceed VIN limits; the panel could be damaged. |
| VDDIO pin 15 | Driven inputs back-feed VDDIO through the ESD diodes (VIN > VDDIO + 0.5, Table 10-1), limited by the ESP drive (drive cap 1, a few mA). |

**What bounds harm and when exposure begins.** Exposure starts only at the first refresh after a defective solder joint or FPC contact. The harm is bounded to one panel, Q1 or a diode, and F1 limits the input energy to the order of 1 W. There is no thermal or safety hazard on a supervised bench.

**Prototype check that catches it in time.** Before the first refresh, inspect the J5 joints with a magnifier. During the first refresh, read TP18 (VGH) and TP20 (VGL) with a meter: expect about +20 V and −20 V. A VGH reading above about 25 V, or a VGL reading below about −25 V, means stop and reinspect pin 21 / D2.

**Second method.** None. This is a circuit reading only.

**Unproven.**
- The SSD1680's internal VGH feedback path and its protection against VGH over-voltage.
- The Si1308EDL avalanche rating, the MBR0530 surge rating and the MF-FSMF010X resistance (those datasheets were not read).

## C110 – Radar footprint against each module

**Answer.** Both modules match the J6 holes and nets, seen from the component side with each module's antenna facing away from the board. This covers pin order, 2.54 mm pitch, the LD2412's 26.2 mm column spacing, and the supply pin (LD2412 on 5V, LD2410S on 3V3). The pin cross-section is not published by Hi-Link; with an assumed standard 0.64 mm square pin, the 1.1 mm drill fits.

**Numbers and evidence.**
- **J6 pads** (pads.txt, kicad_pcb): 12 PTH, drill 1.1 mm, pad 1.7 mm.
- **LD2412 (HLK-LD2412 manual V1.01, Fig 5, 11 × 28 mm):**
  - Columns are 26.2 mm apart, 0.9 mm from the ends. The 4-pin column (TX/RX/GND/3V3) has its first pin 1.69 mm from the edge; the 3-pin column (OUT/GND/5V) has its first pin 2.96 mm from the edge. Pitch 2.54 mm.
  - Board, top row at y 3.9: TX 84.19 (RADAR_TX), RX 86.73 (RADAR_RX), GND 89.27, 3V3 91.81 (NC).
  - Board, bottom row at y 30.1: OUT 85.46 (NC), GND 88.00, 5V 90.54 (RADAR_5V).
  - Row spacing 30.1 − 3.9 = 26.2 mm ✓. Pitch ✓. The rows are offset by 85.46 − 84.19 = 1.27 mm, which equals 2.96 − 1.69 ✓.
  - Fig 5 is drawn from the antenna side. With the antenna facing up, TX and OUT sit at the same end ✓.
  - Supply: Table 1 allows 5 V or 3.3 V; the 5V pin is fed and 3V3 is left NC, which is allowed.
- **LD2410S (manual V1.2, Fig 7-1 TOP view, 20 × 20 mm):**
  - J2 is at the right edge, first hole (OT2) 1.62 mm from the top, pitch 2.54 mm, about 1.54 mm from the right edge (scaled; not dimensioned).
  - Board column x 96.46: OT2 y 8.62 (NC), RX 11.16 (RADAR_RX), OT1/TX 13.70 (RADAR_TX), GND 16.24, 3V3 18.78 (RADAR_3V3).
  - With the outline at x 78–98, y 7–27: 98 − 96.46 = 1.54 ✓ and 8.62 − 7.0 = 1.62 ✓. Order ✓ (manual §: J2 pins 1 3V3, 2 GND, 3 OT1 = UART_TX, 4 RX, 5 OT2).
- **Cross-connections.** Module TX goes to RADAR_TX, which is ESP IO19 (the ESP's RX), and module RX goes to RADAR_RX (IO18), consistent for both modules. No UART is configured in the firmware anyway (C116).
- **Pin size.** A 0.64 mm square pin has a 0.905 mm diagonal. With a 1.1 mm drill and an assumed finished-hole tolerance of ±0.08 mm (JLCPCB capability figure; not re-verified for this order), the minimum hole is about 1.02 mm. That leaves ≥ 0.11 mm clearance on the diagonal ✓.
- **Silkscreen.** Pin names are printed at each hole (fptext.py): TX/RX/GND/3V3/OUT/GND/5V and OT2/RX/TX/GND/3V3.

**Second method.** Yes. The PTH drill file `fab/gerbers/climasense-PTH.drl` (tool T3 = 1.10 mm) has exactly 12 holes at the same 12 coordinates as the pads.

**Unproven.** The real pin cross-section and header type of both modules; this cannot be shown without parts.

## C111 – Which face of the LD2410S carries pins and antenna

**Answer.** The maker's manual puts the antenna on the front/TOP face (Fig 3-1a and Fig 7-1 TOP). The face from which the header pins exit is not shown unambiguously: the back photo shows J2 holes without pins. If the pins are fitted on the back face (antenna facing the room), the footprint gives the correct pin order and antenna direction.

**Evidence.**
- LD2410S manual V1.2, Fig 3-1 (front: antenna and J2 labels; back: J2 holes, no header) and Fig 7-1 (TOP view, J2 positions).
- I found no maker 3D model. The design's own `HiLink_LD2410S.wrl` model is not evidence.
- With pins on the back face, the footprint order matches the TOP view (C110).

**Second method.** None available; I found no second maker drawing.

**Unproven.** How the module ships (with or without a header, and on which face). This cannot be shown without parts. Check at receipt: hold the module antenna up over J6 and compare the silk labels.

## C112 – Wrong insertion

**Answer.**
- Rotating the LD2412 by 180° is blocked, because its two columns are offset by 1.27 mm.
- A mirrored LD2412 (antenna toward the board, which is possible only if the header is on the antenna face or the module is supplied loose) fits the holes. It puts RADAR_5V on the module's 3.3 V OUT pin and module 3V3 on ESP IO19.
- A reversed LD2410S puts RADAR_3V3 on OT2 and GND on module RX, so the module is powered through its I/O protection diodes at up to 454 mA.
- Cross-insertion is blocked.
- In every case the damage is contained to the module and, at worst, one ESP input of that unit.

**Mapping, from nets.csv and the J6 pad geometry.**
- **LD2412 mirrored** (the hole pattern is symmetric about x 88, y 17):

  | Module pin | Board net | Board pin position |
  |---|---|---|
  | TX | NC | 3V3, 91.81 |
  | RX | GND | 89.27 |
  | GND | RADAR_RX / IO18 | 86.73 |
  | 3V3 | RADAR_TX / IO19 | 84.19 |
  | OUT | RADAR_5V | 90.54 |
  | GND | GND | 88.0 |
  | 5V | NC | 85.46 |

  - Once RADAR_EN is on, 5 V (U13 limit 241–350 mA, output clamp 5.4 V) drives the module's 3.3 V output pin and back-powers its internal 3.3 V rail.
  - That rail then feeds IO19 through the module's 3V3 pin, above the ESP VIH max of VDD + 0.3 (ESP32-C6 Table 5-1/5-4).
  - Module GND on IO18 is harmless: the pin is a no-pull input.
  - Exposure begins only after the MQTT "radar":true command (`main/main.cpp:449-455`); the rail is off at every boot.
- **LD2410S reversed** (column order flipped):

  | Module pin | Board net | Board pin position |
  |---|---|---|
  | 3V3 | NC | 8.62 |
  | GND | RADAR_RX | 11.16 |
  | OT1 | RADAR_TX | 13.70, correct by symmetry |
  | RX | GND | 16.24 |
  | OT2 | RADAR_3V3 | 18.78 |

  - RADAR_3V3 enters via OT2's clamp diode to the module VDD and returns through its RX diode to GND. The current is limited only by U14 (331–454 mA) and the diodes.
  - This happens immediately at boot, because SENS_EN is turned on at startup (`main/main.cpp:673`).
- **LD2410S rotated with the antenna up but end-for-end:** its body hits U6 (6.8 mm tall). Impractical.
- **Cross-insertion:**
  - The LD2410S has 5 pins, and the LD2412's 4-hole rows do not take a 5-pin row.
  - An LD2412 placed with one column in the x 96.46 column leaves its other column on bare board.
  - Both are blocked.
- **Finding C112-1 (priority B: contained loss of one module, possibly ESP IO19, from a foreseeable owner assembly error).** LD2412 mirrored → 5 V into the module OUT pin.
  - Anchor: J6 pads 5 (85.46, 30.1, NC) and 7 (90.54, 30.1, RADAR_5V); pad 4 (91.81, 3.9, NC).
  - Source: LD2412 manual V1.01 Fig 5; nets.csv.
  - Smallest correction: an assembly check before soldering. The antenna patches face away from the board, and each printed module label sits over the same board silk label (TX over TX, 5V over 5V). On a later revision, a keyed or asymmetric hole (e.g. a 13th, unplated, offset hole) would block the mirror.
- **Finding C112-2 (priority B: contained loss of one module).** LD2410S reversed → module powered through its ESD diodes at up to 454 mA at boot.
  - Anchor: J6 pads 8 (96.46, 18.78, RADAR_3V3) and 12 (96.46, 8.62, NC); U14 ILIM R32 ∥ R33.
  - Source: LD2410S manual V1.2 Fig 7-1 and J2 table; TPS25200 SLVSCJ0F Eq. 1.
  - Smallest correction: the same silk-label check. Optionally, power the first boot with J6 fitted from a current-limited bench supply and read TP3 / U14 current. A reading above about 10 mA means the module is reversed.

**Second method.** Yes, partly. Hole symmetry was checked in both pads.txt and the drill file. The net mapping is from nets.csv.

**Unproven.** The modules' internal structure (whether OUT has a series resistor, the ESD diode ratings). This cannot be shown without parts.

## C113 – 5 V radar branch (LD2412)

**Answer.** The LD2412 needs a 5 V or 3.3 V supply (no tolerance published) with a supply capacity above 200 mA, average 90 mA and a measured peak of 191.7 mA. U13 delivers RADAR_5V with a current limit of 241 / 293 / 350 mA (min / nominal / max), so the minimum margin over 200 mA is about 20 %. The TPS25200 input survives 20 V (absolute maximum) and cuts off by OVLO at 6.8–8.45 V, clamping its output at 5.25–5.55 V.

**Numbers and evidence.**
- **LD2412 manual V1.01:** Table 1, 5 V or 3.3 V; §4.3.1, "supply capacity must exceed 200 mA", I/O 3.3 V, 115200 baud; Table 2, 90 mA average; Fig 9 measured average 92.4 mA, bursts about 150 mA, maximum 191.7 mA.
- **TPS25200 SLVSCJ0F:**
  - Absolute maximum: IN −0.3 to 20 V; OUT, EN, ILIM, FAULT −0.3 to 7 V.
  - Recommended VIN 2.5–6.5 V. OVLO 6.8/7.6/8.45 V. Output clamp 5.25/5.4/5.55 V.
  - rDS(on) 60–99 mΩ. Rise time 2.05–3.2 ms.
  - Eq. 1 with R28 = 330 kΩ: IOSmax = 96754/330^0.985 + 30 = 350 mA; IOSnom = 98322/330^1.003 = 293 mA; IOSmin = 97399/330^1.015 − 30 = 241 mA. R28 is within the recommended 33k–1100k.
- **Drop at 191.7 mA:** ≤ 19 mV across U13.
- **Inrush.** C35 is 22 µF; over a 2 ms rise that is about 55 mA ✓.
- **Upstream.** U15 eFuse on VBUS; IN is +5V. EN is RADAR_EN with R15 100k pull-down, so the switch is off during reset ✓. FAULT is not connected (status not read back; a C-level observation only).

**No fault found.**

**Second method.** The current limit was computed from all three forms of Eq. 1 (min/nom/max). That is not an independent method.

**Unproven.** The LD2412 supply tolerance (not published) and whether start-up peaks exceed 241 mA. Check on a prototype: the module starts and reports, with no FAULT and no droop at TP28.

## C114 – 3.3 V radar branch (LD2410S)

**Answer.**
- The LD2410S needs 3.0–3.6 V and supply ripple "with no obvious spectral peak within 100 kHz". No peak current is published; average figures are sub-mA.
- RADAR_3V3 delivers 3.307 V minus at most about 45 mV (U14 at its 454 mA limit), with a 331–454 mA current limit.
- The maker does not require decoupling at the module pin. C41 (1 µF) sits at U14, about 26 mm of track from J6 pin 8.
- The ripple requirement is not shown to be met, because +3V3 comes from a PFM buck that also feeds the ESP's Wi-Fi bursts.

**Numbers and evidence.**
- **LD2410S manual V1.2:** supply 3.3 V, range 3.0–3.6 V. Average current about 0.04–0.6 mA depending on mode (the table is garbled; power 45–446 µA). p27: "power supply ripple has no obvious spectral peak within 100 kHz".
- **U2 TPS62932 (SLUSEA4D):** PFM at light load. RT to GND gives 1.2 MHz in PWM. Vout = 0.8 × (1 + 470/150) = 3.307 V.
  - In PFM, and with the ESP32-C6 Wi-Fi TX/RX load steps (DTIM and beacon intervals of about 100 ms), the rail carries burst content below 100 kHz.
  - The amplitude was not measured.
- **U14:** ILIM R32 ∥ R33 = 248.1 kΩ gives IOS 331 / 390 / 454 mA (Eq. 1). rDS(on) ≤ 99 mΩ.
- **C41:** 1 µF X5R, 0402, 25 V (CL05A105KA5NQNC) at (76.6, 6.6). The route to J6 pin 8 (96.46, 18.78) is about 26 mm on F.Cu, 0.3/0.4 mm wide (tracks.py).
- **Finding C114-1 (priority B: false-detection margin).** The ripple requirement is not demonstrated on a rail shared with a PFM buck and Wi-Fi load.
  - Anchor: net RADAR_3V3, U14 pin OUT, C41, J6 pad 8.
  - Source: LD2410S manual V1.2 p27; TPS62932 SLUSEA4D (PFM operation).
  - Smallest correction: on a prototype, run an empty-room test with Wi-Fi active and compare the detection log against a quiet room. Only if false triggers appear, add a ferrite bead and 10 µF near J6 pin 8.
  - The firmware does not yet read the radar (C116), so this check depends on a bench tool that reads the module UART.

**Second method.** None.

**Unproven.** The actual ripple spectrum and the LD2410S peak current.

## C115 – Radar serial pins and back-powering

**Answer.** The ESP never drives either radar serial pin in any firmware state. IO18/IO19 are released as inputs without pulls (`components/board/src/board.cpp:108-117`), the heater cut-off ISR does the same (about line 400), and no UART driver exists. During chip reset, each pin carries its ROM-default weak pull-up (45 kΩ). That back-feeds an unpowered module by about 60–70 µA per pin, which is negligible and cannot raise a switched rail: the TPS25200 blocks reverse current and its 480 Ω output discharge holds the off rail low. When powered, the levels are compatible on the ESP side. The module levels are only stated as "3.3 V".

**Numbers and evidence.**
- **ESP32-C6 datasheet v1.6, Table 2-1 p17.** GPIO18 (SDIO_CMD) and GPIO19 (SDIO_CLK) have WPU at reset and IE after reset. RPU is 45 kΩ (Table 5-4), so at most (3.3 − Vdiode) / 45 k ≈ 60–70 µA per pin into an unpowered module.
- **Crash or watchdog:** the chip resets to the ROM default, the same as above.
- **Firmware:**
  - prepare_rev2_pins sets the enables low and the pins as inputs.
  - set_radar_supply (`board.cpp:538-562`) runs only when radar_power_allowed().
  - grep finds no uart or presence code in `firmware/`.
- **TPS25200 SLVSCJ0F:** reverse blocking while disabled (IREV 3–5 µA); output discharge 480 Ω when disabled.
  - 140 µA into 480 Ω gives at most 0.07 V on the off rail ✓.
- **Logic levels when powered:** ESP VIH 0.75 × 3.3 = 2.475 V, VIL 0.825 V. The modules state 3.3 V I/O (LD2412 §4.3.1; LD2410S).
- **The LD2412 on 5 V.** The LD2412's I/O is from its internal 3.3 V regulator, so its TX high is about 3.3 V, below the ESP's 3.6 V maximum ✓ (assuming the stated 3.3 V I/O).

**No fault found.**

**Second method.** Firmware read and datasheet read; no hardware measurement.

**Unproven.** The module VOH/VIH (not published). Behaviour with a future firmware that configures a UART TX on IO18 while the module is unpowered: about 3.3 V through the module's ESD diode, limited only by the ESP drive (about 10–40 mA). A later firmware should enable TX only while the rail is on.

## C116 – Firmware control of the radar supplies

**Answer.**
- RADAR_5V turns on only by the MQTT rail command "radar":true (`main/main.cpp:449-455`), and only if all of these hold:
  - the power mode is TypeC 3 A (or 1.5 A with no_radar) or DedicatedUsbA with the dedicated setting and no host seen;
  - no_radar is false;
  - there is no heater cut-off;
  - the source has not changed (`components/board/include/board/source_current.h:84-137`).
- RADAR_3V3 follows SENS_EN and is on from startup (`main/main.cpp:673`), independent of no_radar and the power policy.
- Both rails can be on together.
- The firmware reads no serial at all, so it neither assumes nor detects anything from the module.

**Wrong declaration:**
- no_radar = true with an LD2412 fitted: 5 V is refused and the module stays unpowered. Safe.
- no_radar = true with an LD2410S fitted: the module is powered anyway via SENS_EN (sub-mA load). Harmless, but the power budget does not include it.
- no_radar = false with J6 empty: a 1.5 A source is set to setup-only. Loss of function only.
- Both rails on with one module fitted: harmless. The unused branch is unloaded; the LD2412's 3V3 pin is NC and the LD2410S has no 5V pin.

**Finding C116-1 (priority C: function and consistency).**
- There is no radar UART or presence code. RADAR_3V3 is not gated by no_radar or radar_power_allowed().
- Anchor: `main/main.cpp:673`, net SENS_EN to U14 EN.
- Source: firmware reading.
- Smallest correction: in firmware, document that RADAR_3V3 rides on the sensor rail, or gate it. Implement the UART and a "no answer → rail off" fallback before relying on radar presence.

**Second method.** None. A firmware reading only.

**Unproven.** Runtime behaviour. No unit was run.

## C118 – Unprotected radar nets and touchability

**Answer.** All four used J6 nets reach the processor or rails without dedicated surge or ESD protection:
- RADAR_TX goes straight to ESP IO19 and RADAR_RX straight to IO18, with no series resistor or TVS.
- RADAR_5V and RADAR_3V3 connect only to the TPS25200 outputs (HBM 2 kV).
- U1 (TPD2E2U06) is the only TVS and sits on USB.

None of these nets can be touched with a finger once the case is closed (1.2 mm vents, 0.9 mm radar plate). However, RADAR_RX is the outermost copper on F.Cu, about 1.5–3.3 mm behind the top-wall vents. That leaves an air-discharge path from a charged finger at a vent.

**Numbers and evidence.**
- nets.csv: RADAR_TX connects J6 pads 1 and 10 to U4 IO19 and TP16; RADAR_RX connects J6 pads 2 and 11 to U4 IO18 and TP25.
- ESP32-C6-WROOM-1 v1.4: HBM 2 kV and CDM 500 V class (module ESD). TPS25200: HBM 2 kV.
- LD2410S manual V1.2 p27: "users need to consider the corresponding ESD and lightning surge electromagnetic compatibility design".
- **Geometry (tracks.py, front-shell.step):**
  - RADAR_RX runs on F.Cu at y 1.0 (copper edge 0.9 mm from the board edge) over x 41–86.
  - The top-wall vents are 1.2 mm wide at z 1.0–5.0, with the top wall at y −2.3 to −0.3: about 1.5 mm from the inner vent opening and 3.3 mm from the outer opening.
  - J6 pins 1–4 (x 84–91, y 3.9) sit 3.9–5.9 mm behind the vents.
  - A 1.2 mm slot does not admit a fingertip, but an 8 kV air discharge (IEC 61000-4-2 level 3) can jump about 3–5 mm.
- **Finding C118-1 (priority B: robustness margin).** A contained loss of one ESP input or module is possible from an ESD event at the vents.
  - Anchor: net RADAR_RX F.Cu track at y 1.0, x 41–86; front-shell.step top-wall vents around x 84.
  - Source: LD2410S manual p27; IEC 61000-4-2 air-discharge levels; geometry measured.
  - Smallest correction for this batch: none required for supervised prototypes. For the next revision, route RADAR_RX ≥ 3 mm inside the edge or move it to B.Cu under a GND guard, and add 100–330 Ω series resistors at IO18/IO19 or a TVS at J6.
  - Check: a bench ESD test at the vents if a gun is available.

**Second method.** None. Geometry from the board and STEP; no ESD test.

**Unproven.** The actual discharge path and the module's internal ESD robustness.

## C119 – Radome and surroundings

**Answer.**
- Hi-Link requires a cover that transmits well at 24 GHz, contains no metal or conductive coating, and runs parallel to the antenna. It recommends:
  - an air gap H = m·λ/2 (6.2 mm steps; 12.4 or 18.6 mm ± 1.2 mm recommended);
  - a cover thickness of m·λg/2 or "1/8 wavelength or thinner".
  - A metal back plate is optional.
- The case provides a 0.9 mm PETG plate, which meets the "≤ 1/8 λg" option for εr 2.5–3.0, at an air gap of only about 2.8–3.2 mm, which departs from the H recommendation.
- Behind the modules is the board's GND pour, up to x 90.75.
- The module fits with 1.9 mm to the plate and 1.35 mm to the partition.

**Numbers and evidence.**
- **HLK-LD2412 manual V1.01:**
  - §4.6: the shell must transmit 24 GHz and contain no metal; a back plate against the back lobe is optional.
  - §6.2/6.3: H = m·λ/2 (λ = 12.4 mm in air, so 6.2 mm steps), recommended 12.4 or 18.6 ± 1.2 mm; D = m·λg/2 ± 20 % or "1/8 wavelength or thinner".
  - Table 3: ABS εr 2.5, 1/8 λ = 0.98 mm; PC εr 3.0, 1/8 λ = 0.89 mm.
- **LD2410S manual V1.2 p27:** the housing must transmit 24 GHz with no metal. It refers to the Radome Design Guide, which I did not obtain.
- **Case, from front-shell.step:**
  - The radar plate underside is at z 6.9 and the front face at z 7.8 over x 78–98, y 3–31, so 0.9 mm thick.
  - PETG εr is not in the maker table. For 2.5–3.0, 1/8 λg = 0.89–0.98 mm ✓ (borderline at εr 3.0).
- **Air gap.** The module top is at about 3.7–4.1 mm above the board, assuming a standard 2.54 mm header with 2.5 mm plastic plus the module PCB of about 1.2 mm; the header is not specified. So H ≈ 6.9 − (3.7…4.1) ≈ 2.8–3.2 mm, against the recommended 12.4/18.6 mm or m·6.2 mm.
- **Behind.** The board GND pour (F.Cu and B.Cu) ends at x 90.75. The LD2412 (about x 82.5–93.5 from Fig 5 and the pad positions) and the LD2410S (x 78–98) partly extend beyond the pour. A back plate is only optional.
- **Fit.**
  - Plate clearance 6.9 − about 5.0 (RADAR_H) = 1.9 mm.
  - The partition (DIMENSIONS PARTITION x 100.35–101.15, also in the STEP) clears the modules laterally by more than 1.3 mm (measured earlier at 1.35 mm minimum).
  - The LD2410S hangs on a single row of 5 pins, so it can tilt out of parallel unless supported.
- **Finding C119-1 (priority C: performance).** The radome distance departs from the maker's recommended H, and the LD2410S is held by a single cantilevered row.
  - Anchor: front-shell.step plate z 6.9–7.8; J6 pads 8–12.
  - Source: LD2412 manual V1.01 §6.2/6.3, Table 3.
  - Smallest correction: test the detection range and false triggers through the closed case versus the open module. Support the LD2410S parallel (a printed shim under its free edge) when soldering. Print the plate solid (100 % infill, no conductive filler or metallic colour).

**Second method.** None. A reading plus STEP measurement.

**Unproven.** The header height and the PETG εr. Detection performance cannot be shown without parts.

## C120 – Radar serial traces

**Answer.**
- RADAR_TX and RADAR_RX run broadside-coupled across the board on opposite layers for 38.9 mm, and side by side in the B.Cu bundle for 28.4 mm at a 0.2 mm gap.
- RADAR_TX also runs 20.7 mm at a 0.2 mm gap beside EPD_MOSI and 20.3 mm at 0.6 mm beside EPD_SCK.
- The estimated coupled noise is ≤ 0.2–0.3 V, below the 0.66 V margins.
- RADAR_RX on F.Cu has only 10 % reference plane beneath it.
- No threshold crossing is expected.

**Numbers and evidence (couple.py, xlayer.py, refplane.py):**
- **Broadside.** RADAR_TX on B.Cu at y 1.4 and RADAR_RX on F.Cu at y 1.0, offset 0.4 mm horizontally and 1.6 mm vertically, over x 44.9–83.8 (38.9 mm).
- **Same layer:**
  - RX–TX 28.4 mm at 0.2 mm;
  - TX–MOSI 20.7 mm at 0.2 mm;
  - TX–SCK 20.3 mm at 0.6 mm;
  - RX–MOSI 15.2 mm at 0.6 mm;
  - RX–SCK 18 mm at 1.0 mm.
- **Opposite layer.** RX/TX overlap EN for about 4.3 mm.
- **Reference plane.** RADAR_RX on F.Cu is 10 % over B.Cu GND fill; RADAR_TX on B.Cu is 75 % over F.Cu fill.
- **Sources of edges.** The LD2412 streams continuously at 115200 baud once powered (manual §4.3.1); its TX edges (unspecified rise, assumed ≥ 5 ns) couple into MOSI and SCK. The SPI edges (≈ 2 ns assumed) couple into RADAR_RX, which is high-impedance at the ESP pin when not driven by a module.
- **Estimate (calculated, as in C108).** ≤ 0.2–0.3 V on driven victims. On RADAR_RX with no module fitted, the line floats (no pull) and a glitch is irrelevant, because no UART is configured.

**No fault found.** RADAR_RX's poor reference and edge position is covered under C118.

**Second method.** None. An estimate only.

**Unproven.** The module edge rates and real waveforms.

---

## Datasheet findings (matches, gaps and rejected options)

| Part | Value / bound | Conditions | Source | Status |
|---|---|---|---|---|
| ESP32-C6 | VOH ≥ 0.8 VDD, VOL ≤ 0.1 VDD, VIH 0.75 VDD, VIL 0.25 VDD, RPU/RPD 45 kΩ, IOH 40 mA (drive 3) | 3.3 V, 25 °C only | datasheet v1.6 Table 5-4 | match; no temperature range given (gap) |
| ESP32-C6 | power pins −0.3 to 3.6 V; I/O max VDD + 0.3 | absolute maximum | v1.6 Table 5-1/5-4 | match |
| ESP32-C6 | GPIO18/19 WPU at reset; U0TXD WPU; GPIO8/9/15 strapping | reset | v1.6 Table 2-1 p17; WROOM-1 v1.4 | match (R8 keeps GPIO8 high) |
| ESP32-C6 | output rise time | – | not given | gap |
| GDEY0213B74 | VCI 2.2/3.0/3.7 V; absolute maximum VCI −0.5 to 4.0, VIN −0.5 to VCI + 0.5 | 25 °C | spec Rev 1.0 p9–10 | match (+3V3 = 3.307 V) |
| GDEY0213B74 | VIH 0.8 VCI, VIL 0.2 VCI, VOH 0.9 VCI at −100 µA, VOL 0.1 VCI | VCI 3.0 V | p10 | match; 0 V guaranteed high margin (C104) |
| GDEY0213B74 | SPI write ≤ 20 MHz, tCSSU 60 ns | CL 20 pF | p13 | match (4 MHz used) |
| GDEY0213B74 | outline 59.2 ± 0.2 × 29.2 ± 0.2 × 1.0 ± 0.1 | – | p7 | used in C106 |
| GDEY0213B74 | VDDIO "should be connected with VCI" | – | p8 | match (pins 15/16 both +3V3) |
| GDEY0213B74 | reference booster and its part requirements | – | p29 | match; F1 added (departure, reviewed) |
| GDEY0213B74 | no pressure; no hot-plugging | – | p37 (1), (2) | departures possible (C106, C107) |
| Good Display | conductive mid-frame "must"; glass load < 1 kg; ESD < ±200 V; FPC bend 1.0–1.5 mm from glass | – | news/80.html | **not met** (C105); the full guideline PDF was refused (gap) |
| SSD1680 | VCI −0.5 to 6.0, VIN −0.5 to VDDIO + 0.5 | absolute maximum | Rev 1.4 Table 10-1 | match |
| SSD1680 | VGH 10–20 V, VSL −17 to −9 V, VGATE p-p ≤ 40 V | operating | Table 11-1 | used in C109; no VGH/VGL absolute maximum (gap) |
| TPS25200 | IN −0.3 to 20 V; OUT/EN/ILIM −0.3 to 7 V; VIN 2.5–6.5 V; OVLO 6.8/7.6/8.45; clamp 5.25/5.4/5.55 V | – | SLVSCJ0F | match |
| TPS25200 | Eq. 1 IOS; R 33k–1100k | – | SLVSCJ0F | 330k → 241/293/350 mA; 248.1k → 331/390/454 mA |
| TPS25200 | reverse blocking, IREV 3–5 µA; discharge 480 Ω; rDS(on) 60–99 mΩ; rise 2.05–3.2 ms | disabled / enabled | SLVSCJ0F | match (C115) |
| TPS62932 | PFM at light load; RT-GND 1.2 MHz (1.0–1.35) | – | SLUSEA4D | relevant to C114 ripple |
| HLK-LD2412 | 5 V or 3.3 V; capacity > 200 mA; average 90 mA; peak 191.7 mA measured; 3.3 V I/O, 115200 | – | manual V1.01 Table 1/2, §4.3.1, Fig 9 | match (U13 ≥ 241 mA); no supply tolerance (gap) |
| HLK-LD2412 | footprint 11 × 28, columns 26.2 mm apart, 2.54 mm pitch, 1.69 / 2.96 mm first pins | antenna view | Fig 5 | match |
| HLK-LD2412 | radome H = m·λ/2, D ≤ 1/8 λg, no metal, parallel | – | §6.2/6.3, Table 3 | thickness match; H departs (C119) |
| HLK-LD2410S | 3.0–3.6 V; ripple with no spectral peak < 100 kHz; ESD/surge design by user | – | manual V1.2 (mirror) p27 | ripple not shown (C114); ESD not provided (C118) |
| HLK-LD2410S | J2 1 3V3, 2 GND, 3 OT1/TX, 4 RX, 5 OT2; 1.62 mm, 2.54 mm pitch; 20 × 20 | TOP view | Fig 7-1 | match |
| HLK-LD2410S | pin face, peak current, pin size, official copy | – | – | gaps |
| MBR0530, Si1308EDL, MF-FSMF010X | own datasheets | – | not read | gap; relied on spec p29 |

**Rejected options.**
- No TVS was proposed for the J5 lines: there is no external exposure, and the maker's reference has none.
- No hardware live-insertion interlock was proposed for C107: no net benefit for 2 supervised units.
- No PCB change is proposed before this order for C118: only supervised prototypes are exposed.

## Checked and found right

- **Display booster.** The topology and all part values match the maker's reference (spec p29).
- **J5.** Pin map and BS1 (pin 8 to GND for 4-wire SPI).
- **Boot behaviour.** Strapping pins and boot logging on DC are safe, because CS is held high.
- **J6.** Positions of all 12 holes match both maker drawings. The drill file confirms them.
- **Supply assignment.** LD2412 on 5V, LD2410S on 3V3.
- **Current limits.** Both TPS25200 limits are within the recommended resistor range and above the LD2412's 200 mA requirement.
- **Radar enables.** Both default off in reset: RADAR_EN through R15, SENS_EN through R21.
- **Back-feed.** Reverse blocking and output discharge prevent back-feed into the switched rails.
- **Firmware pin handling.** The firmware never drives the radar serial pins.
- **Radome thickness.** It meets the maker's "≤ 1/8 λg" option.

## Could not check

- Real print tolerances, foam and the clamp force.
- Waveforms, rise times and crosstalk: no oscilloscope.
- The modules' pin face, pin size, levels and internal protection.
- Ripple at RADAR_3V3.
- ESD robustness.
- The MBR0530, Si1308EDL and MF-FSMF010X datasheets.
- The Good Display guideline PDF (403) and the Hi-Link radome guide.

## Findings by priority

- **A: none.**
- **B: 6.**
  - C105-1: no conductive mid-frame.
  - C106-1: possible glass clamp or pinch, no foam.
  - C112-1: mirrored LD2412.
  - C112-2: reversed LD2410S.
  - C114-1: ripple requirement not shown.
  - C118-1: unprotected RADAR_RX near the vents.
- **C: 4.**
  - C104-1: zero guaranteed VOH/VIH margin.
  - C107-1: live insertion prevented by procedure only.
  - C116-1: no radar UART; RADAR_3V3 not gated by no_radar.
  - C119-1: radome gap and LD2410S support.

## Summary table

| ID | Answer in a few words | Evidence class | Second method |
|---|---|---|---|
| C104 | Levels met; ESP high margin 0 V guaranteed, ≈ 0.66 V typical; others ≥ 0.33 V | read, calculated | no |
| C105 | Maker requires a conductive mid-frame; design has PETG deck + air over buck, booster, RF | read, measured (STEP) | no |
| C106 | 0.25 mm nominal gap; worst case −0.05 mm clamp and 0.1 mm/side pinch; no foam | measured (STEP), calculated | no (shared CAD) |
| C107 | Hot-plug forbidden; +3V3, RST, CS, DC, VGH live; only procedure prevents it | read | no |
| C108 | ≤ ~0.3 V coupled estimate, below 0.66 V margins | measured (board), calculated | no |
| C109 | Opens cause loss of function; VGH/D2 or VSS open overstress one panel; bounded by F1 / 30 V parts | calculated, read | no |
| C110 | Both modules match holes, pitch, spacing, nets; pin size unpublished | measured, read | yes (drill file) |
| C111 | Antenna on TOP face; pin face ambiguous; correct if pins exit the back | read; cannot be shown without parts | no |
| C112 | Rotation and cross blocked; mirrored LD2412 / reversed LD2410S damage the module | measured, calculated | yes (drill file symmetry) |
| C113 | Needs > 200 mA; U13 241–350 mA; IN survives 20 V, OVLO ≥ 6.8 V | read, calculated | no |
| C114 | 3.0–3.6 V met; ripple < 100 kHz not shown; pin decoupling not required | read, calculated | no |
| C115 | No drive; ≤ 70 µA weak pull-up in reset; rails block back-feed | read (firmware, datasheets) | no |
| C116 | 5V by MQTT plus policy; 3V3 always with sensors; both can be on; no serial read | read (firmware) | no |
| C118 | All four used nets unprotected; not finger-touchable; RX 1.5–3.3 mm behind vents | measured, read | no |
| C119 | 0.9 mm PETG meets ≤ 1/8 λg; H ≈ 3 mm vs 6.2·m recommended; GND pour behind | measured (STEP), read | no |
| C120 | 28–39 mm RX/TX coupling, 20 mm to MOSI; ≤ ~0.3 V estimate | measured, calculated | no |
