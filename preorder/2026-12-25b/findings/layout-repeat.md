# Blind review e3380438: layout electrical, thermal, antenna, consistency

Area: current paths, ground, decoupling, return paths, crosstalk, interference, antenna, heat at the humidity sensor,
consistency and tidiness (checklist sections 6 and 7).

**Result: 0 findings of priority A, 3 of priority B, 9 of priority C.** No hazard, no exceeded absolute maximum and no
assembly blocker was found in this area. B1 is a cheap copper correction worth making before the order.

Coordinates are in board millimetres (origin = top left corner of the board, y down). KiCad file coordinates are these plus (100, 60).
"PCB" means `hardware/climasense.kicad_pcb`; numbers after it are file lines. Calculated values are marked as such: no
board exists, so nothing here is measured.

---

## 1. Inventory and intended operation

- Two copper layers, 127 x 34 x 1.6 mm, 1 oz, ENIG, parts on one side. 271 vias, all 0.6/0.3 mm. Ground pour on both
  layers from x = 7.1 to 90.75; none at the antenna end and none at the sensor end.
- Power path: J1 (USB-C) → VBUS → U15 (TPS259474L eFuse) → `+5V` → U2 (TPS62932 buck, 1.0/1.2/1.35 MHz, L1 2.2 µH) →
  `+3V3`. `+5V` also feeds U3 (SGM2210-3.3 → `+3V3_SENS`) and U13 (TPS25200 → `/RADAR_5V`). U14 (from `+3V3`) feeds `/RADAR_3V3`.
  The e-paper boost (L2, Q1, D2-D4) runs from `+3V3` and works only during a panel refresh.
- U15 limit with R42 = 1.65 kΩ: 1.8 / 2.028 / 2.2 A (min/typ/max).
- Peak loads used: U4 382 mA (802.11b transmit, module datasheet Table 6-4, PDF p. 27; 400 mA used), U6 205 mA (SCD4x Table 4, p. 4),
  radar 150 mA on 5 V or 100 mA on 3.3 V (assumption, see section 7), panel 200 mA (assumption), buck input 0.40 A, LDO input 0.215 A.
- Start and recovery: U15 ramps the output, U2 and U3 follow. Nothing in this area depends on order. An eFuse fault is latched
  by the L version until power or EN is cycled; that is loss of function, recovered by replugging.
- Installed: wall, landscape, USB at the bottom. The sensors are beside the electronics, not above them, so warm air
  does not rise from the electronics to the sensors.
- Exposure: first power is supervised on the bench. Unattended use needs a later release. The planned software current monitor is
  not written yet (`CONTEXT.md`), so today the only bound on a fault on `+5V` is U15 at about 2 A.

---

## 2. Findings

### B1. The `+5V` feed of the buck converter is narrowed to 0.15 mm for its whole load

- **Anchor:** net `+5V`, U15 pin 6 → via (42.0, 22.7) → U2 pin 3 (VIN). Five segments with width 0.15 mm:
  - B.Cu (42.0, 22.7)→(42.7, 22.0), PCB 36359
  - B.Cu (42.7, 22.0)→(42.7, 17.1), PCB 36327
  - F.Cu (42.7, 17.1)→(42.1, 17.1), PCB 35975
  - F.Cu (42.1, 17.1)→(40.4, 17.1), PCB 36047
  - F.Cu (40.4, 17.1)→(37.9, 17.1), PCB 36223

  The same width is in the F.Cu and B.Cu Gerbers in `fab/`.
  Every other `+5V` track is 0.3 to 0.6 mm, and `+5V` is in the "Power" net class of 0.4 mm (`climasense.kicad_pro` 303-330).
  DRC is silent because the class width is a routing default; the rule minimum is 0.15 mm.
- **Second effect:** the bulk capacitor C1 (22 µF) joins at (40.4, 17.1). It reaches VIN through the last 2.5 mm of
  0.15 mm track (about 2 nH and 8 mΩ, calculated). C37 (100 nF) is correctly 1.2 mm from the pins.
- **Requirement or recommendation:**
  - TI TPS62932, SLUSEA4D, section 12 layout guidelines, p. 40: traces in the input loop "must be wide and short"; the 0.1 µF goes
    as close as possible to VIN/GND. p. 32: 10 µF typical plus 0.1 µF at the input. <https://www.ti.com/lit/ds/symlink/tps62932.pdf>
  - TI TPS25947, SLVSFC9C (May 2026), p. 62: power-path connections "must be sized to carry at least twice the full-load current".
    <https://www.ti.com/lit/ds/symlink/tps25947.pdf>. This is written for the eFuse's own connections; I apply it to the branch as a guide.
- **Calculation** (1 oz, 0.49 mΩ/square, IPC-2221 external-conductor formula):

  | Case | Current | Drop to U2 | Against the 10 K current of 0.15 mm (0.60 A) |
  |---|---|---|---|
  | Highest normal peak | 0.40 A | 17 mV | 0.66 |
  | Twice the normal peak | 0.80 A | 34 mV | 1.3 |
  | Fault in the buck branch just below the U15 limit | 2.0 A | 85 mV | 3.3 |

  JLCPCB's track tolerance of ±20 % allows 0.12 mm.
- **Attempt to disprove:** normal use is safe, below 10 K rise and with a negligible drop. For the 2 A fault the formula gives about 150 K for
  an isolated track, but this one lies between pours. My conduction estimate with the neighbouring copper is only 15 to 25 K. So I
  do **not** claim a fire or burn hazard, and priority A is not justified. What remains is missing margin on the main supply for no benefit.
- **Trigger, units, recovery:** a sustained partial short in U2 or on `+3V3`. The track is the same on all 5 boards, so both assembled units are
  exposed. It is hard to rework after assembly (a wire from the back via to C1). A normal bench test would not reveal it: 17 mV looks healthy.
- **Smallest correction:** set these five segments to 0.4 mm, refill, run DRC, export the Gerbers again. I tried this on a scratch copy:
  0.3 mm and 0.4 mm both give 0 new DRC violations and 0 open connections. No component moves and no recommended value changes.

### B2. Self-heating bias at the SHT45 is not bounded, and the firmware has no correction for it

- **Anchor:** U5 at (123.8, 19.0). Main sources: radar in J6 (x 78-98), U6 (109, 7.5), U4 (13, 17), U7 (120.3, 9.3).
- **Source:** Sensirion SHT4x datasheet V7.3 (June 2026), accuracy figures p. 4-8: SHT45 typically ±0.1 °C and ±1 %RH.
  <https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf>.
  Sensirion design guide Rev 1.1, p. 2-5: decouple the sensor from heat sources; milled slits are the advised measure.
  <https://sensirion.com/media/documents/FC5BED84/61644655/Sensirion_Temperature_Sensors_Design_Guide_V1.pdf>
- **Calculation:** 2-D board conduction model with slots and copper. All source power goes into the board, so these are **upper bounds**.
  h is per side; 8 W/m²K is open air, 4 W/m²K a closed case.

  | Source | Power | Rise at U5, h = 8 | Rise at U5, h = 4 |
  |---|---|---|---|
  | Radar (power assumed) | 0.45 W | 2.0 K | 6.6 K |
  | U4 module | 0.25 W | 0.20 K | 1.28 K |
  | U6 at 50 mW (periodic mode) | 0.05 W | 0.90 K | 2.39 K |
  | U6 in low-power mode (firmware default, about 10.6 mW) | 0.0106 W | 0.19 K | 0.51 K |
  | U7 SGP41 | 0.015 W | 0.27 K | 0.74 K |
  | U2 | – | 0.06 K | 0.35 K |
  | U3 | 0.035 W | 0.08 K | 0.33 K |

  At 50 %RH near 23 °C, 1 K of warming lowers the reading by about 3 %RH.
- **Evidence against a defect:** the layout does what the guide asks: tongue with three cut-outs, two slots at x = 100-101.5, no pour
  beyond x = 90.75, a 4 mm neck with only four 0.2 mm tracks, a case partition at the slots, and vents. The radar sits
  above the board, so much of its heat goes to the front and not into the board.
- **Consequence:** wrong temperature and humidity readings, contained and harmless. It is likely in both units, especially with a radar.
  `firmware/` has a temperature offset only for U6 (`scd41.h` 45-87); I found none for U5.
- **Smallest useful check:** on a prototype in the closed case, compare U5 with a reference thermometer after two hours, with radar
  off and then on. If the error is above about 0.5 K, add an offset setting for U5 (firmware only). The test is safe and catches the problem in time;
  it is not a reason to hold the board order.

### B3. The antenna clearance recommended by Espressif is not reached inside the case

- **Anchor:** U4 antenna, x 0.3-6.3, y 8-26, over the notch x < 6.3, y 7-27.
- **Source:** Espressif hardware design guidelines for ESP32-C6, "PCB layout design", module on base board (source file
  `docs/en/pcb-layout-design.rst` lines 341-375): place the antenna outside the base board, otherwise cut the board at both sides and below it; "a clearance of at least
  15 mm is recommended in all directions" in the housing.
  <https://raw.githubusercontent.com/espressif/esp-hardware-design-guidelines/master/docs/en/pcb-layout-design.rst>.
  Also the ESP32-C6-WROOM-1 datasheet, section 11.2.
- **What is met:** the notch is cut below and beside the antenna; no copper on either layer for x < 6.9.
- **What is nearer than 15 mm:**
  - FR4 corner arms without copper, about 1 mm beside the module; the case wall, 0.3 mm away
  - the ground pour and D1's `+3V3` track, starting at x = 7.0-7.1, and the e-paper panel, starting at x = 12.5
  - two case screw posts at (3.5, 3.5) and (3.5, 30.5) with 2.8 mm pilot holes (`front-shell.step`, circles of radius 1.4 mm, z 0 to 6.6).
    If steel screws are used, their shanks end about 3 mm from the module's long edges. The screw material is not stated in the inputs.
- **Assessment:** a recommendation, not a limit; the module's own ground plane and the pour behind it are normal. The likely effect is some dB of range and
  detuning, in both units alike. No damage, no hazard.
- **Smallest useful check:** on the first prototype compare the RSSI at one place with the board bare, in the case without the two left
  screws, and in the case with them. If the screws cost more than about 3 dB, use nylon screws at the antenna end. No board change needed.

### C1. Ground strip on F.Cu with one via

- **Anchor:** GND pour on F.Cu, x 38.9-57.0, y 12.2-17.2 (19.8 mm²), joined only by the via at (40.7, 16.0).
- **Reason:** an open copper stub of about 16-18 mm, roughly a quarter wave at 2.4 GHz with an effective permittivity of 3 (calculated), beside signals of the
  panel. At low frequency it is harmless. No supply return uses it.
- **Correction:** one more GND via near its right end (x about 56), or remove the island. Similar small islands with one via on B.Cu: (28.5, 19.5),
  (44.7, 8.5). These are shorter and can stay.

### C2. Redundant `+3V3_SENS` path through the test pad

- **Anchor:** TP3 (72.3, 30.6) → B.Cu → via (76, 26.2) → (76, 21), PCB 35400, 35719, 35903, in parallel with the main track.
- **Reason:** it closes a supply loop and carries about 94 of 211 mA, so a "test pad branch" is really a supply path. It saves only a few millivolts.
- **Correction:** remove it, or keep it deliberately. No functional effect either way.

### C3. Doubled ground tracks at U16 pin 1

- **Anchor:** GND, F.Cu, x = 31.55/31.60, y 5.6-6.7: a 0.2 mm track beside a 0.4 mm one with 0.05 mm offset. A similar unneeded GND loop runs round pins 1-4 of U12.
- **Correction:** delete the 0.2 mm piece. Cosmetic.

### C4. BMP581 capacitor on the far side of the part

- **Anchor:** C13 (110.0, 25.7) at pins 5/6 of U8, supply loop about 12 mm. C14 (105.9, 22.7) is close to pins 1/10.
- **Reason:** the supply is served by C14, so there is no failure. The part draws under 1 mA. I could not confirm Bosch's capacitor
  text by search; it appears only in the figure of the connection diagram (DS004).
- **Correction:** none needed for this batch; move C13 when the area is next edited.

### C5. Test-pad labels "SCK" and "CS" are ambiguous

- **Anchor:** back silkscreen. "SCK" (TP5) is 0.96 mm from TP11 (DC) and 1.13 mm from TP6; "CS" (TP7) is 0.98 mm from TP5. Every label is still nearest to its own pad (0.70-0.88 mm).
- **Correction:** move the two labels to the free side. Until then follow the drawing when probing.

### C6. High-voltage panel pads are close to each other

- **Anchor:** test pads VGH, VGL, VSL, SH1, COM on the back, 1.6-3.2 mm apart, not on a grid.
- **Reason:** a slipping meter tip can join two boost rails or a rail and a logic line. This is foreseeable misuse with contained loss of
  the panel or one unit; the energy is small and there is no danger to a person.
- **Useful check:** measure these pads only if the panel stays blank, with one hook or clip on GND and one tip. No layout change is justified for two units.

### C7. Off-centre pad entries

- **Anchor:** U4 pin 2 (0.50 mm) and pin 17 (0.49), C42 pin 1 (0.35), TP29 (0.35), R18 pin 1 (0.32), R45 pin 1 (0.30), C25 pin 2 (0.28), C38 (0.21), C18 pin 2 (0.20), U15 pin 10 (0.20).
- **Reason:** tidiness only. All joints are wide enough, and none enters in a way that would lift a chip part.

### C8. Unequal widths for the same kind of net

- **Anchor:** `/RADAR_5V` 0.3 mm but `/RADAR_3V3` 0.4 mm; panel rails VGH/VGL 0.2 and 0.3 mm; entries at C42, L1, L2 (0.4 against 0.3 mm) and R3.
- **Reason:** all are far below their current limits. The only width step that matters is B1.

### C9. Smaller alignment and light-path remarks

- R44 is at y = 20.80, while its row (R34, R35, R40) is at 20.75. Cosmetic.
- U12 (118.8, 2.45) has no opening in front of it. `front-shell.step` shows a 45° surface over it (from y -0.3, z 6.1 to y 4.3, z 1.5) and two top slots
  (x 117.0-118.2 and 119.4-120.6). It therefore sees light from above, reflected by the plastic; the lux value depends on filament colour. Check once against a
  known light level, with the final filament, and apply a factor if needed. Not a board defect.

---

## 3. Datasheet findings

| Part | Value or recommendation | Condition | Source | Design | Verdict |
|---|---|---|---|---|---|
| U2 TPS62932 | 0.1 µF as close as possible to VIN/GND | always | SLUSEA4D p. 40, Fig. 12-2 p. 41 | C37 1.2 mm | match |
| U2 | 10 µF typical plus 0.1 µF at the input | typical | p. 32 | C1 22 µF, behind 2.5 mm of 0.15 mm track | value matches, path: **B1** |
| U2 | input loop traces wide and short | layout | p. 40 | 0.15 mm feed | **B1** |
| U2 | SW short and wide; BST trace over 10 mil | layout | p. 40 | SW copper short, C38 close | match |
| U2 | 2 oz copper on both layers recommended | layout | p. 40 | 1 oz | departure, acceptable: Tj about 48 °C at 25 °C ambient (calculated) |
| U15 TPS259474L | power path for at least twice full load | layout | SLVSFC9C p. 62 | VBUS 0.6-0.7 mm, 0.3 mm stub of 1.2 mm on the pad | VBUS acceptable; branch to U2: **B1** |
| U15 | ILM/ITIMER parts close, little stray capacitance (50 pF) | layout | p. 62-63 | track 4.6 mm; R22 4.7 kΩ separates C49 | match |
| U13, U14 TPS25200 | at least 0.1 µF at IN, close | always | TPS25200 section 8.4.1, p. 21 | C34, C40 adjacent | match |
| U1 TPD2E2U06-Q1 | close to the connector, signal through the part | layout | TPD2E2U06-Q1 section 10.1, p. 12 | D+/D- pass U1 | match |
| U16 TLV803E | bypass capacitor near VDD | layout | section 11.1, p. 24 | C7 adjacent | match |
| U4 ESP32-C6-WROOM-1 | 382 mA peak | 802.11b, 20.5 dBm, 3.3 V, 25 °C | Table 6-4, PDF p. 27 | 14 mV drop at 0.40 A; C5 22 µF, C6 100 nF at pin 2 | match |
| U4 | 15 mm clearance in the housing | recommendation | Espressif guidelines, lines 341-375 | not reached | **B3** |
| U6 SCD41 | 175 typ. / 205 max. mA peak | 3.3 V | v1.7 Table 4, p. 4 | own LDO; 20.4 mV drop in tracks | match |
| U6 | unloaded supply ripple ≤ 30 mV peak-peak | operation | Table 4, p. 4 | LDO supply | plausible, must be measured; not possible with a multimeter |
| U6 | low-noise supply such as an LDO that carries the peak | always | p. 5 | U3 | match |
| U6 | VDD and VDDH joined close to the sensor | always | p. 5, section 2.3 | pins 7 and 19 joined locally | match |
| U6 | keep-free area at the thermal relief hole | layout | p. 24, Fig. 4 | 0.15 mm neck, edge 0.335 mm from the hole centre (hole radius 0.30), covered by mask | match, tight |
| U5 SHT45 | ±0.1 °C, ±1 %RH typ. | 25 °C | V7.3 p. 4-8 | self-heating may exceed it | **B2** |
| U5 | do not solder the centre pad, no copper below it | layout | V7.3 p. 16 | footprint without centre pad | match |
| U5 | capacitor required by Table 4 | always | V7.3 p. 9, 11 | C8 100 nF adjacent; value not readable as text in the PDF | presence confirmed, value not confirmed |
| U7 SGP41 | RC at VDD; 1 µF recommended at VDDH; same supply | always | section 2.5, p. 7 | R14 4.7 Ω with C11, C12 | match in structure |
| U11 ICS-43434 | 0.1 µF X7R close to VDD | always | DS-000069 v1.2 p. 10, 15 | C30 adjacent | match |
| U11 | SD load up to 85 pF; 100 kΩ pull-down on SD | always | p. 10, 15 | line 60-85 mm, well below 85 pF; R25 on SD | match |
| U12 VEML6031X00 | at least 100 nF close to VDD; 10 µF and 10 Ω optional | always; option for a noisy supply | Vishay 80007 p. 6 | C31 adjacent | match; option rightly omitted |
| U8 BMP581 | solder gap at least 25 µm under the part | assembly | DS004 p. 71 | assembler process | cannot be checked here |
| U3 SGM2210-3.3 | – | – | datasheet not obtained | 0.22 A load; Tj about 72 °C (calculated) | gap |

Rejected options:

- **Wider track beyond 0.4 mm or a second layer in parallel for B1:** no benefit; 0.4 mm carries 1.23 A at 10 K.
- **Software or hardware thermal cut-off for B1:** not justified by any hazard shown.
- **Teardrops:** I found no maker or assembler source that asks for them on this board. Vias have 0.15 mm rings and pads are far above minimum.
- **Ground pour at the sensor end** (as the EMC tool wants): would carry heat to U5 and U6. Rejected.
- **Thermal vias under U6 and U7** (as the PCB tool wants): same reason. Rejected.
- **Filters on J5/J6** (EMC tool): both are internal connections of a few centimetres. Rejected.

---

## 4. kicad-happy `analyze_emc`, all 66 findings triaged

Score 23.5/100: 26 errors, 29 warnings, 11 info. This is a rule-based risk screen and not a compliance prediction. The score is dominated by the two-layer board and the
missing pour at the sensor end.

| Rule | Count | Triage |
|---|---|---|
| GP-001 signal over a gap in the reference plane | 21 error, 9 warning | Real geometry, accepted. Two layers with routing on both; no plane at the sensor end by design. Signals are I2C at 275 kHz, I2S below about 3 MHz, SPI at 4 MHz, static lines, and USB full speed. No fast edge depends on a continuous plane. |
| RP-001 layer change without a nearby ground via | 4 error, 13 warning, 5 info | Same signals, accepted. |
| CK-002 long clock, `/MIC_SCK` | 1 warning | 100 Ω series resistor and low drive strength in firmware. Accepted. |
| CK-003 clock near connector: `/EPD_SCK` at J5 and PNL1, `/MIC_SCK` at J1 | 3 warnings | J5/PNL1 is the clock's destination. `/MIC_SCK` near J1 is the only one near an external cable; slow and damped. Accepted. |
| IO-001 J5, J6, PNL2; IO-002 J5 | 4 info | Internal connections. No action. |
| BE-002 incomplete edge pour | 1 warning | Intended at antenna and sensor end. |
| SW-001 U2 harmonics in three bands; EE-002 | 1 error, 2 warnings, 1 info | True of any 1.2 MHz converter. Input capacitor and SW node are compact; B1 improves the feed a little. |
| EE-001 cavity resonance | 1 info | No action. |

No formal emission measurement is implied or replaced by this.

---

## 5. Checked and found right

**Rules and fabrication**
- DRC after refill: 0 electrical or spacing violations, 0 open connections, 0 differences between board and schematic, no exclusions.
  143 `lib_footprint_mismatch` warnings come from the stripped descriptions. ERC: 0/0.
- The Gerbers in `fab/` (both copper, both mask, front paste, outline, silkscreen) equal my own export of the supplied board.
- JLCPCB limits (<https://jlcpcb.com/capabilities/Capabilities>), measured independently of KiCad's rules:
  - track and space 0.15 mm against 0.10; routed edge to copper 0.7 mm against 0.2; slots 1.5 mm against 1.0; mask dams 0.15 mm against 0.10
  - via hole to track, plated hole to track (0.28) and unplated hole to track (0.2): pass
  - silkscreen: height at least 1.0 mm, line at least 0.15 mm, no print within 0.15 mm of a pad; it covers only tented vias
  - tightest item: J1 shell ring 0.20 mm against 0.25 recommended, 0.20 stated and 0.18 absolute. It passes, and the order notes already mention it.

**Current and voltage drop** (network calculation, tracks and vias)

| Path | Current | Drop | Share of the 10 K current |
|---|---|---|---|
| VBUS J1 → U15 | 2 A | 15.8 mV | 1.04-1.2; 2.0 on a 1.2 mm stub at the U15 pad (cooled by the pad) |
| `+5V` → U2 / U3 / U13 | 0.40 / 0.215 / 0.15 A | 17.0 / 14.4 / 15.9 mV | 0.66 (B1) |
| `+3V3` → U4 | 0.40 A | 14.3 mV | ≤ 0.34 |
| `+3V3` → U14, F1, J5, D1 | peaks | 3.0-3.8 mV | ≤ 0.34 |
| `+3V3_SENS` → U6 / U7 / U11 / U5 | 205 mA on U6 | 20.4 / 20.5 / 10.6 / 10.7 mV | 0.35 at the 0.15 mm neck (106.2, 9.8) |
| `/RADAR_5V`, `/RADAR_3V3` | 0.15 / 0.10 A | 3.3 / 3.2 mV | low |
| Ground U4 / U6 / U5 / U11 → J1 | same | 0.97 / 9.8 / 9.85 / 1.6 mV | highest via current 0.205 A |

- VBUS sharing in J1 is uneven: the right pair of contacts carries 1.72 A (0.86 A each) and the left pair 0.28 A. Within the usual rating, no action.
- The sensor ground reaches the main ground by two tracks, not one neck. All drops are far below any logic threshold.

**Decoupling:** each capacitor is beside its supply pin, except C13 (C4). The loops of the buck, the eFuse and the e-paper boost are compact.

**Crosstalk and control lines** (calculated)
- SCL, SDA, `/MIC_WS`, `/MIC_SD`, `/MIC_SCK` run in parallel on B.Cu for 60-85 mm at 0.4 mm pitch: 2.3-3.5 pF mutual. Glitch on SDA 0.13-0.25 V against at least 0.69 V margin.
  The firmware also uses the glitch filter. I2C rise time about 112 ns at 2.2 kΩ, against 300 ns.
- `BUCK_EN` passes 0.6 mm from SW: glitch 0.2-0.3 V against about 0.86 V margin.
- USB D+/D-: 24.9 and 24.3 mm, not a controlled pair. At full speed (12 Mbit/s) the 0.6 mm difference is irrelevant.

**Radar and case in 3D:** I aligned `front-shell.step` with the board.
- The 0.9 mm front recess covers the outlines of both modules, with no metal between them and the front; the panel ends at x = 71.7 and the radar starts at 78.
- The window clears the panel's visible area. The vents lie over U5, U6, U8 and U11. The case partition matches the milled slots.

**Heat:** kicad-happy thermal gives 4 info entries only: U3 72 °C, U2 48 °C at 25 °C ambient, 0.339 W on the board.

**Tidiness:** all tracks at 45° or 90°, no acid traps beyond ordinary tees, passive rows aligned (R9-R11, C21-C24, the divider block except R44), pin-1 and polarity marks present.

**Test pads:** all supply rails and bring-up signals are reachable on the back. Exceptions: `/RADAR_3V3` (use J6 pin 8, a plated hole), `/SGP_VDD`, and `/RESET` (through TP33 on the module's enable).

---

## 6. Batch of two

| Finding | Units exposed | Visible in a safe prototype test | Recovery |
|---|---|---|---|
| B1 | both, same copper | no, normal behaviour looks healthy | poor after assembly, trivial before the order |
| B2 | both, more with radar | yes, thermometer comparison | firmware offset |
| B3 | both | yes, RSSI comparison | nylon screws, placing |
| C1-C9 | both | not needed, or during bring-up | next revision |

---

## 7. Not checked, missing inputs and evidence gaps

- **Missing inputs:** `check_pcb.py` and `audit_pcb.py` named in the checklist were not supplied. I replaced them with DRC, my own geometry scripts and the kicad-happy tools.
- **No measurements:** ripple at U6, real temperatures, RF range and emissions are open. Ripple and switching noise cannot be measured with the available multimeter.
- **Radar current:** the maker's LD2412 manual download was empty and no LD2410S data was found. Resellers state from about 90 mA typical to "above 200 mA". My 150 mA and 0.45 W are assumptions.
  At 200 mA the `/RADAR_5V` tracks are still lightly loaded, and B2 becomes more likely.
- **Datasheets not obtained:** SGM2210 (U3), PMEG3020EP (Nexperia refused), LD2412, LD2410S. The ICS-43434 datasheet came from a distributor mirror, because TDK returned a web page.
- **Espressif's guideline web page and PDF refused the script.** I used the maker's public source text; its figures were not seen.
- **IPC-2152 charts were not available.** I used the IPC-2221 formula, which is conservative for tracks beside copper. My B1 fault temperature is a conduction estimate, not a chart value.
- **Fields of view:** checked on aligned renderings and STEP coordinates. No optical, radar or antenna simulation. The stand and bracket were only checked for size.
- **Screw material and filament** are not stated (B3, C9).
- **Bosch and Sensirion capacitor values** shown only in drawings were not confirmed as text.

**Inherited hints:** the general working rules of the project (`AGENTS.md`, `CLAUDE.md`) and the names of installed skills were loaded automatically. They contain no engineering
conclusions. `CONTEXT.md` and the order notes state design intentions (current monitoring, the J1 ring); I treated them as claims. No earlier report, history or other reviewer's input was opened.

**Scratch material:** `scratch/` holds scripts, downloads, tool output, the trial boards for B1 (`wid0.3`, `wid0.4`) and the case renderings (`case`). No supplied file was changed.
