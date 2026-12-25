# Blind review result: assembly, startup, operation and measurement failures

Candidate: `a8783022`, ClimaSense revision 2.0, 5 boards of which 2 assembled. Date: 2026-12-24.
Paths are relative to this folder. "p." is the PDF page of the named document. Nothing supplied was changed.

## 1. Summary

| Priority | Count | Findings |
|---|---|---|
| A | 1 | A1: a 3 A USB-PD charger can make the unit refuse to start, restart or lock out (firmware) |
| B | 1 | B1: the supplied firmware has no radar presence detection |
| C | 3 | C1 LED brightness spread, C2 microphone sourcing and paste area, C3 narrow heat path of U13 and U14 |

- I found no safety hazard and no wrong pin, polarity, rotation or land. No finding needs a change to the board, the
  fabrication files or `order/ORDER.md`.
- A1 is a design failure in a supported normal use. It is corrected in firmware, so it does not depend on the board order. It must
  be corrected before unattended use.
- No board exists, so every electrical statement here is from documents, files, calculation or simulation, not measurement.

## 2. Inherited hints

- The project instruction file loaded into my session (`AGENTS.md`), together with the agent list, shows that a pre-order check with more than one reviewer
  exists. It gave no engineering conclusion. I did not open the project guide, the repository or other reports.
- `CONTEXT.md` and `order/ORDER.md` state intentions that point at sensitive places: the U8 mask window, the shifted U6 paste, the
  shorter J1 pads and enlarged shell-leg paste, the U1 and U3 rotation, and the U11 port. I checked these independently (section 6).
- The firmware shows that an earlier revision 1.0 existed. No earlier finding was visible.

## 3. Inventory and intended operation

**Power.** J1 USB-C VBUS → U15 TPS259474L (latch-off circuit breaker, 3334 / 1650 = about 2.0 A from R42) → +5V.
+5V → U2 TPS62932 (1.2 MHz) → +3V3 for U4, the panel and the LED.
+5V → U3 SGM2210-3.3 → +3V3_SENS (enable IO10).
+5V → U13 TPS25200 → RADAR_5V (enable IO3).
+3V3 → U14 TPS25200 → RADAR_3V3 (enable IO10).
D6 clamps +3V3 to +5V at power-down. D5 clamps negative +5V.

**Reset.** U16 (3.0 V, 200 ms) and SW1 pull EN low through R53 330 R.

**Source sensing.** R1/R2 5.1 k set the sink. R26/R27 100 k and C32 100 nF average both CC pins into IO1.

**Modes in firmware.** Restricted (programming only), SetupOnly (1.5 A with radar allowance), TypeC, DedicatedUsbA.
Loads are allowed only while the CC reading keeps qualifying. Otherwise the firmware removes them and restarts.

**Normal start.** VBUS → U15 ramp → buck → U16 releases EN → 200 ms wait → one power decision (`firmware/main/main.cpp`,
`qualify_power`) → panel → sensor rail → 1 s → sensors → Wi-Fi.

**Sensors.** SHT45 0x44, BMP581 0x47, SGP41 0x59, SCD41 0x62 and VEML6031X00 0x29 on one I2C bus with 2.2 k pull-ups.
ICS-43434 on I2S. Panel on SPI through J5.

**Fitted options.** J6 empty, LD2412 (pins 1 to 7) or LD2410S (pins 8 to 12).

**What bounds harm.** A USB source, the 2 A breaker, the limits of U2, U3, U13 and U14, and the resettable fuse F1 in the panel boost supply.
Exposure begins on the bench under supervision. Unattended use follows only after a separate release.

## 4. Findings

### A1. USB-PD messages from a normal 3 A charger disturb the CC reading (priority A, function only, no hazard)

**Anchors**
- Net `/CC_SENSE`: R26.2, R27.2, C32.1, U4.9 (`hardware/nets.csv:88-91`; `hardware/pads.txt:88`, `:308`, `:311`).
- `firmware/components/board/src/source_current.cpp:22-37`: 3 A needs 630 to 1078 mV; 622 to 629 mV is Unknown.
- `source_current.cpp:39-48`: four samples in different classes give Unknown. `:75-78`: one Unknown clears the tracker.
- `firmware/components/board/include/board/source_current.h:141-153`: one lower reading takes effect at once.
- `firmware/components/board/src/board.cpp:187-206`: one unqualified 10 ms poll removes loads and restarts.
- `firmware/main/main.cpp`, `qualify_power` (from line 530): one decision about 200 ms after start. If it fails with clear history,
  the code waits with `portMAX_DELAY` and does not try again.
- `source_current.h:99-108`: a second withdrawal before a clean start gives Lockout.

**Trigger.** The unit has Rd but no PD receiver, so it never answers. A PD source therefore sends its Source_Capabilities message, repeats it
after each missing GoodCRC, and starts again every 100 to 200 ms, at least nCapsCount times (50 in PD; about 5 to 10 s).
Source: USB PD Compliance Test Specification r1.4, TEST.PD.PROT.SRC3.1, p. 129-130, and p. 157. While it transmits, CC is driven at about
0 to 1.125 V, so its average falls to about 0.56 V instead of 1.68 V at 3 A.

**Calculation** (`scratch/cc_pd.py`). Node filter 100 k ∥ 105 k × 100 nF ≈ 5.1 ms. Undisturbed node 842 mV at 330 µA.

| Rp current | Message objects (PDO) / transmissions | Lowest node voltage | Time below 630 mV per burst |
|---|---|---|---|
| nominal | 2 / 3 | 675 mV | 0 |
| nominal | 4 / 3 | 630 mV | at the limit |
| nominal | 5 / 3 | 610 mV | 0.8 ms |
| nominal | 4 / 4 | 600 mV | 1.2 ms |
| nominal | 7 / 4 | 542 mV | 5.5 ms |
| −8 % | 2 / 3 | 628 mV | 0.1 ms |
| −8 % | 5 / 3 | 571 mV | 3.7 ms |
| +8 % | 5 / 3 | 649 mV | 0 |
| +8 % | 7 / 3 | 608 mV | 0.8 ms |

PD 3.0 sources send 3 times in all, PD 2.0 sources 4 times.

**Effect** (`scratch/cc_fw.py`, 60 trials per case, a copy of the supplied firmware logic):
- 2 PDOs at nominal or +8 % Rp: no disturbance.
- 5 PDOs, nominal Rp, 50 repeats: 90 to 93 % of the starts show at least one restart. 95 to 100 % end up running after the source stops
  repeating. The rest stay in programming mode until RESET, or lock out.
- If a source repeats without end: 3 to 10 % end up running. Most wait for ever for 5 s of unchanged readings.
- The "no radar" setting does not help, because the 621/630 mV gap and mixed samples still read as Unknown.
- After a mains outage charger and unit start together, so the condition returns on every such start.
- A stuck unit gives no sign of it. The panel and the LED status start only after the power decision (`main.cpp`, after `qualify_power`), and
  e-paper keeps its last picture. **Old readings then stay visible as if they were current.**

**Requirement missed.** USB Type-C Specification R2.0 section 4.5.2.3 (p. 193-194): for any change in vRd the port "shall not transition until
the new vRd has been stable for at least tRpValueChange". Table 4-31 (p. 239): 10 to 20 ms where the port cannot detect BMC idle.
A sink then has 60 ms (tSinkAdj, p. 237) to reduce its load. The RC filter alone is an example circuit, not a substitute.

**Evidence against, and uncertainty**
- Chargers with 1 to 3 PDOs and nominal or higher Rp are not affected. USB-A chargers and non-PD USB-C sources send nothing.
- The intended charger, its PDO count and its real Rp are not known. That multi-voltage chargers commonly offer 4 to 7 PDOs is my general knowledge.
- The BMC level is from a search summary of the PD specification. The "without end" case is my assumption, not a documented behaviour.
- The start time used in the simulation (0.45 to 0.55 s after VBUS) is an estimate. The ADC error of ±12 mV is not included and could act either way.

**Units exposed.** Both, a shared design cause. **Recovery.** Practical: RESET or a power cycle clears the state, and new firmware can be loaded by USB.
Nothing is damaged, and the radar and sensor loads go off, which is the safe direction.

**Can a prototype test catch it?** Yes, safely. Power each unit 20 times from the intended 3 A charger through its wall switch. Each time
check that the start picture appears on the panel, then read "Previous USB shutdown" in the portal (`components/portal/src/page.cpp:591`) or
`previous_cc_withdrawal` in the MQTT boot report. It holds the four mV values. There is no USB log while a charger supplies the unit. A pass with one charger does not prove others, so the correction is needed anyway.
A multimeter cannot show the dip.

**Smallest correction (firmware only)**
1. Accept a lower or Unknown reading only after 3 consecutive 10 ms polls (at least 20 ms), instead of one.
2. Repeat the first power decision while the mode is Restricted, instead of waiting for ever.

Checked in `scratch/cc_fix.py`: 1200 of 1200 simulated starts were admitted, with no withdrawal, for 2 to 7 PDOs, 3 or 4 transmissions, ±8 % Rp, both
repeat cases. *Effect on normal use:* a real reduction is followed 20 to 30 ms later, inside the 60 ms allowed. U15 still protects the input meanwhile.

*Rejected alternative:* C32 = 1 µF. It reduces the dip but makes the filter 51 ms. A real 3 A to 1.5 A change would then need about 44 ms to
be seen, which uses up most of the 60 ms, and the start decision would come before the node has settled. All resistor and capacitor values can stay.

### B1. The supplied firmware cannot detect presence (priority B, missing function)

- **Anchor:** `CONTEXT.md` ("detects presence with an optional radar module"). In `firmware/`, `radar_tx` and `radar_rx` are used only to
  release the pins as inputs (`components/board/src/board.cpp:322`, `:556`). No UART driver is used anywhere. The only caller of
  `set_radar_supply` is the MQTT rail command (`main/main.cpp:450`).
- **Effect:** the radar stays off after every start until an MQTT command switches it on, and even then no presence result is read.
- **Consequence for the prototypes:** the J6 serial path (R51, R52, IO18, IO19) cannot be proved with this image. I checked its wiring by document
  only (section 6). Both units are exposed. No hazard.
- **Evidence against:** the function may be planned for a later image. The context names this image as the one in use.
- **Smallest check:** add a minimal UART read before the radar is soldered, and test one module by wires at TP16, TP25 and TP28 with a ground point.
  If the test fails, the module is not soldered in and stays reusable.

### C1. Green and blue LED brightness will vary between units

- **Anchor:** D1 pins 1 and 3, R10 and R11 100 R (`hardware/nets.csv:383-386`), supply +3V3.
- **Source:** Everlight 19-337/R6GHBHC-A01/2T, DSE-0002657 Rev 6, electro-optical table p. 3: green and blue VF 2.7 to 3.8 V at 20 mA, red 1.7 to 2.4 V.
- **Calculation:** only 3.3 V − VF is left across 100 R, so the current is a few mA and depends strongly on the part. A part at the upper VF limit
  can be visibly dim. The current is always below the rating.
- **Check:** compare both units in all colours at the first start. If they differ too much, adjust the PWM duty per colour in `led.cpp`. No hardware change.

### C2. ICS-43434: sourcing status and smaller paste openings

- **Anchor:** U11, LCSC C5656610 (`hardware/parts.csv:144`); paste `hardware/pads.txt:566-575`.
- **Sourcing:** a web search summary says TDK marks the part end-of-life. I did not see the maker's notice itself. This does not matter for 2 units if the part
  is in stock when ordering. `ORDER.md` allows no substitution, which is right for this pinout.
- **Paste:** the openings are 0.439 × 0.361 mm. The maker suggests 0.500 × 0.422 mm (DS-000069 rev 1.2, p. 17-18), so ours have 75 % of that area. The document calls it a
  suggestion. Less paste near the port lowers the risk of blocking it but leaves thinner joints.
- **Check:** the X-ray of U11 on every board with the stated acceptance rule, already in `ORDER.md`. Nothing more is needed.

### C3. Exposed pads of U13 and U14 have a narrow heat path

- **Anchor:** U13 pad 7 (`hardware/pads.txt:598`), U14 pad 7 (`:608`). Each connects by one 0.5 mm track about 1.8 mm long and one 0.2 mm track. The
  nearest GND via is 2.33 mm (U13) and 1.75 mm (U14) from the pad centre (`scratch/thr.py`).
- **Source:** TPS25200 datasheet section 8.4.1, p. 21: PowerPAD "directly connected to PCB ground plane using wide and short copper trace".
- **Normal use:** at 0.2 A the loss is a few mW, so there is no effect.
- **Fault only:** a shorted radar output gives up to 0.35 A × 5 V ≈ 1.75 W in U13. The part then cycles on its own thermal shutdown. U13 could be lost, with
  the energy bounded by its current limit and by U15. This needs a radar or soldering fault first.
- **Check:** measure RADAR_5V (TP28) and the U14 output to GND for a short after soldering the radar, before power. A short means do not power the unit. Wider copper is worth adding only in a
  later revision.

## 5. Datasheet findings

### 5.1 Matches

| Part | Value and condition | Design | Source |
|---|---|---|---|
| TPS62932 | 3.3 V, 1.2 MHz: 2.2 µH, 30 µF typical, 10 µF minimum effective | L1 2.2 µH, C2 and C5 22 µF | SLUSEA4D, Table 10-2, p. 32 |
| TPS259474L | above 10 nF at dVdt, 100 R in series is recommended | R43 100 R with C43 10 nF | SLVSFC9C, p. 30 |
| TPS259474L | Schottky from OUT to ground, at least 1 µF at OUT | D5, C44 and more | p. 60, 63 |
| TPS259474L | IN absolute maximum 28 V, operation to 23 V | overvoltage cut-off about 6.36 V rising | p. 1, 7 |
| TPS25200 | limit equations for 33 k to 1100 k | U13 330 k: 241/293/350 mA; U14 248 k: 331/390/454 mA | SLVSCJ0, p. 16 |
| TLV803EA30DBZR | pin 1 GND, 2 RESET, 3 VDD; 3.0 V ±2 %; 130/200/270 ms | U16 pins match | SLVSES2J, p. 5, 9 |
| SGM2210-3.3 | 300 mA; limit at least 550 mA; output 1 to 22 µF effective | C4 and C9 2 × 4.7 µF plus small capacitors | December 2021, p. 2, 4-5 |
| ESP32-C6 | ADC at the 2.5 dB step: 0 to 1300 mV, ±12 mV | highest valid CC reading 1078 mV | ESP32-C6 datasheet, p. 66 |
| SCD41 | 205 mA peak at 3.3 V; at most 30 mV unloaded ripple; own LDO recommended | U3 supplies only the sensor rail | V1.7, p. 4-5 |
| SCD41 | 245 °C at most, one reflow, no washing | order remark | p. 25-26 |
| SGP41 | circuit: 4.7 R and 1 µF at VDD, 1 µF at VDDH | R14, C11, C12 | V1.0, Figure 6 |
| SGP41 | conditioning must not exceed 10 s | measured at 9.0 s, hardware cut-off at 9.5 s (`sgp41.h:44-45`) | p. 9 |
| SHT45 | address 0x44; soldering the die pad and copper below it not recommended | centre pad left out | V7.3, p. 3, 16 |
| BMP581 | INT may be tied to GND while interrupts stay off; CSB to VDDIO; SDO high = 0x47 | matches; firmware leaves int_en at 0 | DS004-13, p. 47 |
| BMP581 | no mask, tracks or vias under the part; 50 µm stand-off | layout and remark match | BST-BMP5xy-HS000-00, section 8.2, p. 15 |
| VEML6031X00 | 0x29, identity bytes, resolution, pads | match | Rev 1.4, tables 9, 11, 12 |
| ICS-43434 | pins, land, port; low-power mode from 6.25 to 18.75 kHz | 16 kHz; 0.5 mm port | DS-000069 rev 1.2, p. 10, 17 |
| GDEY0213B74 | 24-pin table and reference circuit: 47 µH, Si1308EDL, 3 × MBR0530, 1 M, 2.2 R, 4.7 µF, 1 µF | same values and diode directions | specification 2021-03-17, p. 7, 8, 29 |
| KH-FPC0.5-H2.0SMT-24P | contacts on both sides, 0.30 mm tail, 2.1 mm insertion | contact side cannot be wrong | drawing 8.01A0-C Rev L |
| MF-FSMF010X | 15 V, 0.10 A hold, 0.30 A trip, 0.90 to 6.00 R | F1 in the panel boost supply | p. 1 |
| LD2412 | supply able to give more than 200 mA; pin order and hole pattern | U13 minimum 241 mA; J6 pins 1-7 match | Hi-Link manual, p. 7-9, 15 |
| LD2410S | pin order | J6 pins 8-12 match | V1.2 |
| SKRTLBE010 | version without guide bosses, land drawing 2 | lands match | Alps catalogue 2510 |

### 5.2 Departures and their effect

| Part | Maker's value | Design | Effect |
|---|---|---|---|
| TPS62932 divider | 31.3 k / 10 k (p. 32) | 470 R / 150 R | same ratio; about 5.3 mA and 17 mW more; harmless |
| ESP32-C6-WROOM-1 EN | usually 10 k and 1 µF (p. 40), an example | 10 k and 10 nF with U16 | the 130 ms minimum supervisor delay covers it |
| SGP41 stencil | 125 to 150 µm (p. 19) | 100 µm, signal openings enlarged | 0.605 × 0.455 × 0.10 = 0.0275 mm³, equal to 0.55 × 0.40 × 0.125; compensated |
| ICS-43434 paste | 0.500 × 0.422 mm | 0.439 × 0.361 mm | see C2 |
| TPS25200 PowerPAD | wide and short copper | 0.5 mm track | see C3 |
| CC sensing | change stable for 10 to 20 ms | one 10 ms poll | see A1 |

### 5.3 Missing bounds

- **SGM2210:** reverse current with OUT more than 0.3 V above IN damages it (p. 12). At unplugging this is not reached: U15 PG and the divider stop
  the buck near 4.3 V, then U16 resets U4 and R21 disables U3, which discharges its output through 95 R while +5V stays higher.
- **LD2410S:** no serial protocol document was obtained, so its data format is not checked.
- **ESP32-C6:** the brownout level is not given in the pages I read. U16 at 2.94 to 3.06 V normally acts first, so the firmware's brownout history will rarely be used.
- **USB PD:** a maximum number of capability repeats was not found. Only the minimum is in the test specification.

## 6. Checked and found right

- **Rules:** KiCad 10.0.8 ERC 0 errors, 0 warnings. DRC with refilled zones and parity: 0 unconnected, 0 parity faults, 136 library-difference messages only.
- **Fabrication data:** a fresh export equals the supplied copper, mask, paste, edge and drill files. The silkscreen strokes are the same. The supplied silkscreen files carry extra
  aperture macros, probably from the "subtract mask" option.
- **Placement:** every part fits its supplier drawing in `supplier-footprints/` with the rotation in the placement file. The remarks on U1 and U3 describe the board correctly.
- **Panel tail:** in the maker's front view (p. 7) pin 1 is 8.65 mm from the panel edge. Turned to the case position, pin 1 is at y = 31.2 − 8.65 = 22.55 mm. J5 pin 1
  is at 22.50 mm. The 14.3 mm tail reaches full insertion with one fold inside FOLD_ROOM.
- **Radar:** hole pitch, row spacing 26.20 mm and pin order match without mirroring. Module TX goes to IO19 and module RX to IO18, as in `pins.h:107`.
- **Pin map:** all U4 nets agree with `kPinsRev2_0` (`pins.h:103-113`). R15 and R21 keep both load enables off during reset. Strapping pins are safe.
- **Main current path:** +5V passes one 0.4 mm track (about 1.2 A for 10 °C rise by IPC-2221) and single vias. The estimated peak is about 0.8 A.
  At the 2 A breaker level the track warms by roughly 30 °C, which is no hazard.
- **I2C:** estimated rise time about 170 ns at 275 kHz, inside the 300 ns limit.
- **J1:** plated slots 0.6 mm (JLCPCB minimum 0.5), peg hole to pad 0.20 mm (minimum 0.2), 0.20 mm rings. At the limit but allowed.
- **Order text:** the stated copper distances of 0.7 and 0.9 mm agree with the board. No via hole lies in a solder pad.
- **Bracket:** underside at 3.55 mm against 3.25 to 3.3 mm for U4, J1 and the switches. No clash found.

## 7. Considered and rejected

| Concern | Why rejected |
|---|---|
| No surge clamp on VBUS, no ESD part on CC | 28 V rating of U15, damped input capacitors, 100 k with 100 nF before IO1; added parts have no shown benefit here |
| Panel tail reversed or wrong contact side | position calculation above; connector has contacts on both sides |
| LD2412 or U11 land mismatch | resolved against the maker's drawings |
| SCD41 current above U3's limit | 205 mA against 300 mA rated and at least 550 mA limit |
| Too little SGP41 solder with the 0.10 mm stencil | volume is compensated; X-ray is ordered |
| SGP41 heater left on after a firmware stop | hardware timer at 9.5 s; the restart path also switches the rail off |
| Bracket foot touching C7 | the real foot in `bracket.step` is smaller than the rectangle in `DIMENSIONS.md` |
| Microphone clock coupling into I2C | about 0.1 V estimated, below the input threshold |
| `ESP_ERROR_CHECK(set_sensor_rail(true))` (`main.cpp:673`) stopping the unit if the source changes at that moment | gives one restart with clear history; contained, and rarer once A1 is corrected |
| Reverse current through U2 at power-down | D6 clamps it |

## 8. Could not be checked

- **No measurements.** In particular: sensor self-heating and temperature error in the closed case, CO2 and sound accuracy, radar through the 0.9 mm front, Wi-Fi range,
  real CC levels.
- **Documents not obtained:** HRO TYPE-C-31-M-12 drawing, Nexperia PMEG3020EP, Coilcraft XAL4020, Sunlord SWPA4030, LD2410S protocol, USB PD base specification.
  For these parts I compared only with `supplier-footprints/` or secondary values.
- **Secondary sources:** the LD2412 manual came from a reseller's copy. The JLCPCB mouse-bite and assembly rules and the microphone's status were seen only as search summaries.
- **Firmware not reviewed in detail:** `portal`, `net`, `telemetry`, `ble`, `diagnostics` and part of `ota.cpp`. I searched them only for power, pin and radar use.
- **Case:** only `bracket.step` was measured. Front shell, back shell and stand were not checked for clearance or vent area.
- **Stock and exact revision** of the parts JLCPCB will fit.

## 9. Useful prototype checks

Each one changes a decision. A multimeter is enough.

1. **Before power:** resistance to GND at TP1 (VBUS), TP32 (+5V), TP2 (3V3), TP3 (3V3_SENS) and TP28 (RADAR_5V). A short means no power until the cause is found.
2. **First power, no panel and no radar, supervised:** 3V3 at TP2 between 3.2 and 3.4 V. Outside this, disconnect.
3. **A1 test:** 20 power cycles from the intended charger. A missing start picture or a recorded "Previous USB shutdown" confirms A1 on that charger.
4. **Before soldering the radar:** serial test by wires (B1). A failure keeps the module off the board.

Scripts are in `scratch/`: `cc_pd.py` (voltage dip), `cc_fw.py` (supplied logic), `cc_fix.py` (corrected logic), `thr.py` and `vb.py` (copper).
