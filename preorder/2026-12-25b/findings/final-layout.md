# Blind review e2df3e73: layout (electrical), consistency and quality

Area: current paths, ground, decoupling, return paths, crosstalk, interference, antenna, heat at the humidity sensor, tidiness.
Checklist sections 6 and 7. Coordinates are board millimetres (x from the antenna end, y down; KiCad = +100, +60).

**Result: no priority A, 2 priority B, 5 priority C.** Nothing found in this area is a hazard or would stop the 2 prototypes from working.
Both B items are performance questions that a safe bench test on the first unit answers.

## 1. Inventory and intended operation

- Input: USB-C J1, 5 V. VBUS feeds eFuse U15 (TPS25947, ILM = R42 1.65 k), then `+5V`. `+5V` feeds U2 (TPS62932 buck, `+3V3`), U3 (sensor LDO, `+3V3_SENS`) and U13 (TPS25200, `RADAR_5V`). `+3V3` feeds U4 (ESP32-C6-WROOM-1), the panel through J5, and U14 for `RADAR_3V3`.
- Radar: one of two modules at J6, LD2412 (5 V) or LD2410S (3.3 V). Both cases considered.
- Sensors at the right end: U6 SCD41, U7 SGP41, U5 SHT45, U8 BMP581, U11 ICS-43434, U12 VEML6031X00.
- 2 layers, FR-4, 1 oz, tented vias (`order/ORDER.md:9,12`). Two units are assembled, five boards made.
- Real load is estimated at 0.6 to 0.7 A in total. This is an estimate, not a measurement. Path calculations below use 2 A, about the eFuse limit.

## 2. Findings

### B1. Antenna clearance inside the closed product is far below Espressif's 15 mm
- **Anchor:** U4 antenna end, module x 0.3 to 25.8, y 8 to 26 (`mechanical/DIMENSIONS.md`, "Parts as the case sees them"), `ANTENNA_NOTCH` [-1.0, 7.0, 6.3, 27.0]. Panel `PANEL` starts at x = 12.5, z about 4.75 to 5.75. Mounting holes `HOLES` at (3.5, 3.5) and (3.5, 30.5).
- **Fact:** the panel starts about 6.2 mm beside the antenna area. The back shell has a 3.4 mm bore and a head recess of about 6.2 mm diameter at both left holes (`back-shell.step`, centre (3.5, 3.5), z -6.6 to -1.7). That is the shape for an M3 screw. A head there would sit roughly 2 mm from the module edge in y, at the ends of the antenna. The supplied files I read do not state the fastener's material.
- **Source:** Espressif, ESP32-C6 Hardware Design Guidelines, PCB layout, "Positioning a Module on a Base Board": clearance of at least 15 mm recommended in all directions inside the housing, and the end product should be tested for throughput and range. https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/pcb-layout-design.html . The module datasheet v1.4 §11.2 p.45 refers to the same section. This is a recommendation, not a limit.
- **Trigger and exposure:** every closed unit, both prototypes, from first use.
- **Consequence:** shorter Wi-Fi/BLE range or more retries. Harmless loss of performance, no hazard.
- **Evidence against:** the board itself follows the advice. It has a notch under the antenna, the first copper is at x = 7.1, and the antenna end is at the product edge. Many products work with less than 15 mm. The size of the loss cannot be calculated from the files.
- **Smallest check:** on the first unit, compare RSSI and throughput at a fixed spot: bare board, closed case, closed case on the wall, each with and without the two left screws. If the screws matter, use nylon screws at those two holes. No board change is proposed. The test comes in time because it is safe and the remedy needs no new board.

### B2. SGP41 is about half the advised distance from the SHT45
- **Anchor:** U7 (centre 120.3, 9.3) and U5 (centre 123.8, 19.0): 10.3 mm.
- **Source:** Sensirion SGP4x Design-In Guide V1.0, Aug 2020, §5 p.4: about 2 cm plus milled slits "is sufficient"; separate volumes recommended; if not possible, the SHTxx goes below the SGP4x. https://cdn.sparkfun.com/assets/6/c/d/d/7/GAS_SGP4x_Design-In_Guide_D1.pdf . This is an experience value, not a limit.
- **Heat source:** SGP41 in VOC+NOx mode takes 3.0 mA typical, 3.4 mA maximum at 3.3 V (datasheet Table 2), so about 10 to 11 mW.
- **Consequence:** a positive temperature offset at the SHT45 and therefore a low humidity reading. As a scale, 0.1 K changes RH by about 0.3 %RH at 50 %RH. I could not bound the offset well; with 10 mW and natural convection a few tenths of a kelvin cannot be excluded. Contained loss of accuracy, same on both units, no hazard.
- **Evidence against:** U5 is on a tongue between slots (`TONGUE_CUTOUTS`). Only four 0.2 mm tracks reach it and there is no copper pour in the zone. U5 is below U7 in the wall orientation, and a partial hood separates them. These follow the maker's other advice in the same section.
- **Smallest check:** let the closed unit settle, then log the SHT45 with the SGP41 heater off and on, against a reference thermometer. Correct a stable offset in firmware. Move parts only in a later revision, and only if the offset varies.

### C1. USB D+/D- are not routed as the maker describes
- **Anchor:** `/USB_DP`, `/USB_DN` from J1 to U4. D+ is 24.9 mm with 5 vias, D- 24.4 mm with 2 vias, 0.2 mm wide, not coupled. There is no ground via within 1 mm of the layer changes. D- branches at (33.15, 21.15), about 0.6 mm before U1 pin 1.
- **Source:** Espressif layout guidelines, "USB": parallel, equal length, 90 Ω ±10 %, few vias, a pair of ground return vias at each transition.
- **Why only C:** full speed, 12 Mbit/s. Skew is 0.5 mm, about 3 ps. The whole line is about 0.15 ns long against edges of 4 ns or more, so impedance hardly matters. The 0.6 mm stub is negligible.
- **Smallest check:** flash both prototypes over USB with the intended cable, and once with a 2 m cable. In a later revision, route the pair together and add return vias.

### C2. Silkscreen: three text styles, one label far from its part
- **Anchor:** board labels 1.1 mm/0.19 mm; back test-pad labels 1.0 mm/0.15 mm; J6 labels 1.0 x 0.8 mm/0.15 mm. "ICS-43434" is centred at (106.6, 31.3), about 6 mm left of U11 and below U8 (BMP581), so it can be read as U8's label.
- **Source:** checklist section 7 ("one text size and line width", "each label clearly its part's"). JLCPCB's minimum of 1.0 mm height and 0.15 mm line is met, at the limit. https://jlcpcb.com/capabilities/pcb-capabilities
- **Smallest correction:** move that label next to U11 and use one style where space allows.

### C3. Small routing irregularities without electrical effect
- **Short segments:** 21 pieces under 0.12 mm, for example GND (37.17, 16.17), `+3V3` (35.26, 12.0), `/USB_DP` (33.0, 25.4).
- **Acute 45° joins away from pads:** GND (119.0, 4.1), (111.1, 23.9), (62.35, 14.5), (32.4, 7.5), (114.1, 5.0), (31.6, 6.7); `+3V3` (36.3, 9.0); `+3V3_SENS` (108.3, 26.5), (105.8, 23.5), (115.0, 31.8), (122.0, 9.3); `/VSH1` (56.8, 12.2); `RADAR_5V` (90.14, 28.5).
- **Widths:** `RADAR_5V` 0.3 mm but `RADAR_3V3` 0.4 mm. VBUS steps 0.6/0.7/0.3 near (39.6 to 41.3, 26.4). `+5V` steps 0.3/0.5 near (42, 22.7 to 26.3). `/BUCK_SW` is 0.5 mm at the 0.3 mm wide pad U2.5; this follows TI's "short and wide" and should stay.
- **Pad entries:** tracks leave diagonally through or near a pad corner at TP1, TP5, TP7, TP8, TP26, C43.1, C34.1, C39.1, R1.2, R42, R41, R37.1, R36.1, R20.2. Straight entries are off the centre line at C38.1 and C38.2 (0.21 mm), U6.6 and U6.20 (0.25 mm), U7.7 (0.75 mm on a 1.7 mm pad), C43.2 (0.15 mm).
- **Test pads:** the 37 pads are not on a common grid.
- **Consequence:** none expected. JLCPCB's limits are met everywhere (section 4). I would not reorder or delay for this.
- **Smallest correction:** clean up at the next layout change.

### C4. No test pad for `RADAR_3V3`, `SGP_VDD` or `/BUCK_SW`
- **Anchor:** test pads TP1 to TP37, all on the back. `RADAR_3V3` can be reached at plated hole J6.8 on the back. `SGP_VDD` is reachable only at C11.1, R14.2 or U7.1 on the front.
- **Source:** checklist section 6, "test pads for every rail and bring-up signal".
- **Consequence:** slower fault finding only. `/BUCK_SW` should not get a pad, because it would enlarge the noisy node.
- **Smallest correction:** note J6.8 and the R14/C11 node in the bring-up steps.

### C5. Module ground vias are tented and very close to the solder pads
- **Anchor:** U4 pin 28, 12 vias of 0.6/0.3 mm between the 0.8 mm pads. The hole edge is 0.075 mm from the solder opening.
- **Source:** ESP32-C6-WROOM-1 datasheet v1.4 Fig 11-1 p.44 uses the same 0.8/0.45 mm grid, and Espressif's guideline places vias in the gaps to limit solder loss. JLCPCB's via covering page says tented vias may hold tin beads and that vias closer than 0.35 mm to a pad cannot be ink-plugged. https://jlcpcb.com/help/article/pcb-via-covering
- **Consequence:** possible small solder loss or a void under the module. The module has other ground pins, and its heat load is small.
- **Why not changed:** the arrangement is the maker's own. Epoxy-filled vias would add cost for little gain.
- **Smallest check:** ask for or look at the X-ray image of U4 if JLCPCB provides one; otherwise compare module temperature on both units.

## 3. Datasheet comparison

| Part | Maker's statement (source) | Board | Verdict |
|---|---|---|---|
| U2 TPS62932 | RT to GND = 1.2 MHz (SLUSEA4D p.3, Table 9-1 p.20) | RT on GND | Match |
| U2 | Parts on one layer; 0.1 µF at VIN/GND; input loop small (§12.1 p.40) | C37 about 1.2 mm away, C1 behind it, same layer, GND vias at (37.2, 15.95), (37.9, 15.3) | Match |
| U2 | SW short and wide; BST and FB tracks over 10 mil | SW 0.5 mm, about 2 mm long; BST and FB 0.25 mm, FB about 2.3 mm | Match (10 mil = 0.254 mm) |
| U2 | 2 oz copper recommended (§12.1 p.40) | 1 oz | Departure, accepted: load well below the 2 A rating, drops calculated below. Changing the stack-up is not justified |
| U15 TPS25947 | RILM 1.65 k: 1.800 / 2.028 / 2.200 A (SLVSFC9C p.9); 3334/R (p.45) | R42 1.65 k | Match |
| U15 | RILM, timer and dVdt parts close; quiet ground island (§8.4.1 p.62-63, Fig 8-22) | About 4 mm; U15.8 and C43.2 on a local island with its own via | Match. R42.2 and C50.2 use a neighbouring island; difference 0.03 mV at 1 A |
| U15 | ILM sensitive to capacitance (§7.3.6 p.34-35) | R22 4.7 k separates the 56 mm `/BOARD_ID` line and C49 | Match |
| U15 | Power paths for at least twice full load (§8.4.1) | Right VBUS leg yes; left leg 0.4 mm | Met at the estimated load, not at 2 A. See section 4 |
| U13 TPS25200 | 0.1 µF at IN; RILIM tracks short; pad to ground plane (§8.4.1 p.21) | As advised | Match |
| U1 TPD2E2U06-Q1 | As close to the connector as possible (SLLSEJ9E §10.1 p.12) | In the line; D- stub 0.6 mm | Match in substance |
| U4 module | 15 mm clearance in the housing | About 6 mm to the panel | Gap, B1 |
| U4 | 10 µF class plus 0.1 µF at 3V3 (Espressif guidelines) | C5 22 µF, C6 100 nF | Match |
| U6 SCD41 | Peak 205 mA at 3.3 V; supply without the sensor's load may vary by 30 mV at most; separate LDO recommended (datasheet v1.7 Table 4 p.4, p.5) | Shares U3 with the other sensors; copper drop from other loads is a few mV | Copper part met; LDO part to be measured (section 5) |
| U5 SHT45 | No copper under the sensor except pin pads (V7.3 p.16) | Rule area present, no copper | Match |
| U7 SGP41 | VDDH and VDD from one supply with RC and 1 µF (datasheet §2) | C12 1 µF, R14/C11 | Match |
| U7 with U5 | 2 cm and slits (guide p.4) | 10.3 mm and slits | Gap, B2 |
| U11 ICS-43434 | Capacitor close to the supply pin (DS-000069 v1.2 p.15-17) | C30, one layer, no via in the loop | Match |
| Any | Teardrops | Off; no source I read asks for them | Right as it is |

Document links: TI `https://www.ti.com/lit/ds/symlink/` + `tps62932.pdf`, `tps25947.pdf`, `tps25200.pdf`, `tpd2e2u06-q1.pdf`; Sensirion [SCD4x](https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf), [SHT4x](https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf), [SGP41](https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf).

## 4. Checked and found right

**Rules and files**
- DRC with schematic parity (KiCad 10.0.8): 0 errors, 0 unconnected, 0 parity issues, 143 `lib_footprint_mismatch` warnings. ERC: 0. I did not trace the cause of those warnings.
- I regenerated the Gerbers from the board file. Copper, mask, paste and outline are identical line for line to `fab/gerbers`. The silkscreen files differ only by extra objects in the supplied set, as expected if the mask was subtracted. The drill files have the same tools and coordinates.
- JLCPCB limits, own measurement: track and space 0.15/0.15 (limit 0.10); vias 0.6/0.3, ring 0.15; hole to hole 0.50 (0.2); J1 peg to pads 0.219 (0.2); slots 1.5 (1.0); no mask web between different nets under 0.12 (0.10).
- From the clean DRC rules only: copper to edge 0.3 (limit 0.2), plated hole to foreign copper 0.28.

**Current paths** (own 0.1 mm grid solver, 35 µm copper, 20 °C; 20 µm via plating assumed)

| Path | Result |
|---|---|
| VBUS J1 to U15.5, 2 A | 19 mV |
| `+5V` U15.6 to U2.3 / U3.1 / U13.6 | 16 / 29 / 42 mΩ |
| `+3V3` L1.2 to U4.2 / U14.6 / F1 / J5.15 | 28 / 29 / 45 / 39 mΩ |
| `RADAR_5V` / `RADAR_3V3` | 16 / 31 mΩ |
| `+3V3_SENS` U3.5 to U6, 0.2 A | 12 to 13 mV |
| GND J6.6 to J1, 1 A | 3.3 mV; busiest via 0.23 A |

- Single points in series: vias at (30.1, 19.0) and (39.6, 26.4) on VBUS, (42.0, 22.7) and (42.7, 17.1) on `+5V`, (60.4, 15.4) and (60.0, 20.9) towards F1. The left VBUS leg (0.4 mm, 18 mm) carries about 1 A of 2 A. IPC-2221 formula: 1.2 A at 10 K rise. Safe even at the eFuse limit. A broken via there leaves the other connector leg on VBUS; on `+5V` it is an ordinary single failure without a hazard.
- Ground: every F.Cu island has at least one via. Some small ones have only one: C48.2; U15.8 with C43.2; R39.2; R2.2; R37.2; J5.8; two at C18.2. All carry small currents. The sensor end has two 0.4 mm ground tracks, a deliberate heat barrier.

**Interference**
- Long parallel runs at 0.2 mm gap: SCL/SDA 94 mm, MIC_SD/MIC_WS 85 mm, SDA/MIC_WS 64 mm, MIC_SCK/MIC_SD 64 mm. Hand estimate with 40 pF/m assumed: MIC_WS onto SDA about 0.16 V against about 1 V of margin; MIC_SCK onto MIC_SD about 0.5 V against a 0.825 V low limit. Series resistors R29, R30, R47, low drive strength, 275 kHz I2C and its glitch filter help. Acceptable.
- `/EN` has C48 10 nF at the pin. `/BOARD_ID` beside `/RADAR_EN` (0.154 mm) is slow and filtered by C49.

**EMC tool (66 findings, score 23.5/100), triaged.** None is taken over as a defect.

| Rules | Count | Judgement |
|---|---|---|
| GP-001 reference plane gaps | 30 | Real on a 2-layer board, mostly slow lines (radar serial, I2C, microphone). Only USB is worth improving, C1 |
| RP-001 no ground via at a layer change | 22 | Same; USB in C1, SPI at 4 MHz and microphone clock accepted |
| CK-002/003 clock length, near connectors | 4 | Series resistors and low drive present |
| IO-001/002 connectors without filter or grounds | 4 | Internal connections only, J5 pinout fixed by the panel |
| BE-002, EE-001 | 2 | Pour deliberately absent at the sensors; cavity resonance not relevant here |
| SW-001, EE-002 buck harmonics | 4 | Tool assumed 2.2 MHz; the real value is 1.2 MHz. Layout follows TI |

**Heat:** thermal tool gives U3 72 °C and U2 48 °C at the junction (heuristic power values). U3 is about 54 mm and the module about 100 mm from U5; the radar is 25 mm or more away, behind slots and the case partition.

**Light sensor in 3D:** U12 lies under a 45° surface of the front shell (x 116.8 to 120.8, from (y -0.3, z 6.1) to (y 4.3, z 1.5)). Light enters through the top vents and is reflected down. The path is open. The reading depends on the filament's colour, so it needs one calibration factor.

**Marks:** pin-1 or polarity marks are visible for U2, U4, U5, U6, U7, U8, U11, U12, U14, U15, D1, Q1 and J5.

## 5. Missing evidence (not defects)

- Radio performance in the closed case, and the material of the case screws (B1).
- SHT45 offset with the SGP41 running (B2).
- Supply at U6 during its current peaks and with the other sensors active. Check: oscilloscope on the `3V3_SENS` test pad. Variation caused by other loads must stay under 30 mV.
- Real current of the radar modules. No official HLK-LD2412 or LD2410S manual could be obtained; copies found by search give a supply of more than 200 mA and about 90 mA typical.
- Formal EMC measurement. The tool gives a risk ranking only.

## 6. Could not be checked

- `check_pcb.py` and `audit_pcb.py` are named in the checklist but were not supplied. I used my own scripts.
- IPC-2152 is not freely available; IPC-2221 was used instead.
- Silkscreen to pad distance at U11.3 and the J1 shell pads (geometry call failed). Everywhere else no violation was found.
- The ground calculation stopped at its iteration limit, so 3.3 mV is approximate. Only the 1 A radar case was run.
- TDK's site refused the ICS-43434 datasheet; a SparkFun copy was used. The GDEY0213B74 panel specification was not opened.
- Coupling voltages and the heat offset are hand estimates, not simulations.

## 7. Inherited hints

- The session loaded the project's general agent rules (`CLAUDE.md`, `AGENTS.md`). They hold working rules, no engineering conclusions.
- `order/ORDER.md` and the order PDF describe some choices as intended (tracks near the edge, mask openings, 0.20 mm rings at J1). I measured the limits independently.
- Net class patterns in `climasense.kicad_pro` still name nets not on this board (`+3V3_QWIIC`, `/5V_DAMP`). Harmless leftovers.
- I opened no project guide, sibling folder or earlier report. Supplied files were not changed.
