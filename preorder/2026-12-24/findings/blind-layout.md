# Blind review 95739361: current paths, ground, decoupling, return paths, crosstalk, antenna, thermal against the humidity sensor, consistency

Reviewer area: as in `BRIEF.md` "Your area" with checklist sections 6 and 7. I worked only from this folder and from public maker or supplier documents.
I changed no supplied files. All scripts, renders, downloads and analyzer outputs are in `scratch/`.

## 0. Inputs, inherited hints and method

**Inherited hints.** The request that started this review said only "carry out BRIEF.md". It carried no engineering conclusions.
Some files state design intent, and I treated each statement as a claim to test, not as a fact:
- `order/ORDER.md`: mask and paste intent, edge distances, tab exclusions.
- `mechanical/DIMENSIONS.md`: the case model.
- `CONTEXT.md`: supply configurations and the bench-only start.

The board also contains keep-out zones named as intent: "No copper under the fuse", "No tracks under the button", "No tracks under the pressure sensor" and "No copper under the sensor's centre strip".
The repository's AGENTS.md was loaded automatically. It contains process rules only, no engineering facts. I did not open the project guide.

**Missing inputs.**
- The checklist names `check_pcb.py --require-routed` and `audit_pcb.py`. Neither is in this folder.
  I used instead: `kicad-cli pcb drc --schematic-parity`, the kicad-happy 3.0.2 analyzers (`analyze_schematic`, `analyze_pcb --full`, `analyze_emc`, `analyze_thermal`) and my own pcbnew scripts (`scratch/py/*.py`).
- I found no datasheet or current profile for HLK-LD2412 or HLK-LD2410S in the folder, and I did not fetch one. The radar's heat and current are therefore not quantified.
- My guessed URL for the SHT4x datasheet or design guide returned no PDF. The thermal design-in of U5 is judged from geometry and general Sensirion practice, not from a cited page.
- No boards and no measurements exist. The case STEP files were not ray-traced. The 3D antenna clearance uses the rectangles in `mechanical/DIMENSIONS.md`.

**Coordinates.** All positions below are in the DIMENSIONS frame: x in mm from the antenna (module) end, y in mm down from the top edge. KiCad coordinates are these plus (100, 60).

**Primary sources used**
- [ESP-DS] Espressif, ESP32-C6-WROOM-1 & WROOM-1U Datasheet v1.4:
  - §11.1, Fig. 11-1 (land pattern, "Antenna Area").
  - §11.2 (module placement).
  - Table 6-4 (Wi-Fi TX peak 382 mA).
  - https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf
- [ESP-HDG] Espressif, ESP32-C6 Hardware Design Guidelines, release "master", "General Principles of PCB Layout for Modules", pp. 23–25:
  - Fig. 24 and Fig. 25 "Keepout Zone for ESP32-C6 Module's Antenna".
  - §1.4.8 USB.
  - https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/esp-hardware-design-guidelines-en-master-esp32c6.pdf
- [TPS6293x] TI, SLUSEA4D (Aug 2022):
  - Table 7-1 pin functions (p. 3).
  - Electrical characteristics: RT=GND → 1.0–1.35 MHz.
  - §12.1 Layout Guidelines and Fig. 12-1 (p. 40).
- [TPS25947] TI, SLVSFC9C (May 2026):
  - Electrical characteristics: ILIM with RILM = 1.65 kΩ is 1.800 / 2.028 / 2.200 A.
  - §8.4.1 Layout Guidelines (pp. 62–63).
- [TPS25200] TI datasheet, IOS table: 150 kΩ → 590/647/710 mA; 1100 kΩ → 40/83/130 mA.
- [SCD4x] Sensirion SCD4x Datasheet v1.7 (Apr 2025):
  - Table 4: Ipeak 175/205 mA at 3.3 V; average 15/18 mA; supply ripple without the sensor's load ≤ 30 mV.
  - §2.3: VDD and VDDH "must be connected to each other close to the sensor"; a separate LDO is recommended.
- [JLC] JLCPCB PCB capabilities page, https://jlcpcb.com/capabilities/pcb-capabilities (fetched 2026-12-24):
  - Tracks 0.10/0.10 mm (1 oz, 2 layers).
  - Via diameter ≥ hole + 0.1 mm.
  - PTH ring on 2 layers, 1 oz: recommended 0.25 mm, absolute minimum 0.18 mm.
  - Copper to routed edge or slot ≥ 0.2 mm; non-plated slot ≥ 1.0 mm.
  - Silkscreen line ≥ 0.15 mm, text ≥ 1.0 mm, pad to silkscreen 0.15 mm.

## 1. Intended operation, as far as it concerns my area

**Power path**
- USB-C J1 VBUS (A4/B9 at x 30.65 and A9/B4 at x 35.45) feeds eFuse U15 TPS259474L (IN pin 5, OUT pin 6). The output is the `+5V` rail.
- U15's current limit is set by R42 = 1.65 kΩ: **2.03 A typical, 1.80–2.20 A** [TPS25947]. Its PG pin drives `/BUCK_EN`.
- `+5V` feeds:
  - Buck U2 TPS62932 to `+3V3`. RT is tied to GND, giving **1.2 MHz**. Feedback divider R3 470 Ω / R4 150 Ω: 0.8 × (1 + 470/150) = **3.307 V**. L1 is 2.2 µH; C1 22 µF in, C37 100 nF in, C2 22 µF out.
  - LDO U3 SGM2210-3.3 to `+3V3_SENS` (enabled by `/SENS_EN`).
  - Radar switch U13 TPS25200 to `/RADAR_5V`. R28 = 330 kΩ; interpolating the IOS table gives about **0.29 A**.
- `+3V3` feeds:
  - Module U4 (C5 22 µF, C6 100 nF).
  - Radar switch U14 TPS25200 to `/RADAR_3V3`. R32 ∥ R33 = 248 kΩ, about **0.39 A**.
  - The e-paper boost through F1 (0.1 A).
  - Supervisor U16 TLV803EA30, which drives `/RESET` and, through R53 330 Ω, `/EN`.

**Peak loads in normal use**
- Module: 382 mA at 3.3 V [ESP-DS T6-4].
- SCD41: 205 mA at 3.3 V [SCD4x T4].
- Radar: unknown (missing evidence).
- The VBUS limit of about 2 A sits well above these.

**Buses**
- I2C at **275 kHz** (`firmware/components/sensors/include/sensors/devices.h:27`), with a 7-cycle glitch filter (`esp_i2c_bus.cpp:48`). Pull-ups are R12/R13 2.2 kΩ to `+3V3_SENS` at the sensor end.
- I2S microphone with SCK = fs × 64: **1.024 MHz** by default (16 kHz), 3.07 MHz at 48 kHz (`sensors/settings.h:55,72`, `ics43434.h:19`). Series resistors R29/R30 100 Ω are at the MCU; R47 100 Ω is at the microphone.
- Wi-Fi is the only data path: MQTT, the captive portal and OTA. The firmware publishes `rssi_dbm` (`telemetry/src/payload.cpp:79,419`).

**Ground**
- Two pours, "GND top" (`hardware/climasense.kicad_pcb:40917`) and "GND bottom" (`:43731`), both drawn as the rectangle x 1.0–90.75, y 1.0–33.0.
- There is **no pour at x > 90.75** (the right part of the radar footprint and the whole sensor end).
- After the fill, the top pour has 31 islands and the bottom pour 8. Every pad on GND is connected (one connected group; `scratch/py/gnd3.txt`).

**Sensor end**
- Slots at x 100–101.5 (y 3–14.5 and 19.5–31) leave a 5 mm neck plus the edge bridges.
- U5 SHT45 sits on a tongue at x 118–127, y 15.5–25.5. The tongue is joined to the board only along x = 116.5–118, y 21.5–25.5 (Edge.Cuts, verified).

## 2. Findings

### F1 – A – Ground copper on both layers directly under the ESP32-C6 PCB antenna, and no keep-out

**Anchor**
- U4 `climasense:ESP32-C6-WROOM-1` at KiCad (113.05, 77), 90° (`hardware/climasense.kicad_pcb:13509`).
- The footprint marks the antenna area only as a comment, "Antenna - no copper", at local y −12.75 to −6.75 (`lib/climasense.pretty/ESP32-C6-WROOM-1.kicad_mod:132-170, 272`). It contains no rule area.
- That area maps to **x 0.3–6.3, y 8–26**.
- Zones "GND top" (`:40917`) and "GND bottom" (`:43731`) start at x = 1.0. A filled-polygon point test (`scratch/py/ant.py`) shows solid copper on **both** layers over x 1.0–6.3 for all of y 8–26. There are no tracks or vias in it; the copper is pour only.
- Gerbers `fab/gerbers/climasense-F_Cu.gtl` / `-B_Cu.gbl` match (render `scratch/img/top.png`, `botx.png`).

**Source**
- [ESP-DS] Fig. 11-1 marks the "Antenna Area" separately from the copper land pattern. §11.2 refers to [ESP-HDG].
- [ESP-HDG] p. 24, Fig. 24 and Fig. 25:
  - Place the antenna outside the base board.
  - Otherwise, cut the board away beside and below the antenna: clearance area min. 15 mm beside it, max. 1 mm from the board edge.
  - "A clearance of at least 15 mm is recommended in all directions" inside the housing.
  - "sufficient ground copper and dense ground vias ... near the antenna".
- Here the module sits mid-edge (Fig. 24 position "2", not recommended), with board and ground copper under the antenna on both layers.

**Trigger and why.** The ground plane 1.6 mm and 0 mm under the radiating trace detunes the antenna and shorts its near field. This is a design condition present from the first power-up, not an assembly or random fault.

**Effect.**
- Wi-Fi range and throughput drop: captive portal setup, MQTT and OTA. BLE scanning drops too.
- Typical loss for a printed inverted-F antenna over a plane is large (order 10 dB or more). This is an engineering estimate, not a measured figure for this board.

**Evidence against.** None in the files. The module and the 127 × 34 mm outline are product requirements, but they do not require copper under the antenna.

**Classification.** Harmless loss of function: the unit still measures and displays. It is a shared design defect, present on both prototypes and on every later unit. It is not a safety hazard.

**Recovery on the 2 prototypes.** Partial at most. The bottom pour at x < 6.8 can be scraped off by hand. The top pour is under the module body and cannot be reached without removing U4.

**Prototype test (catches it in time, before release).**
- Bench, in and out of the case: compare `rssi_dbm` at the same spot with a reference ESP32-C6 board whose PCB antenna sits over no copper, at 1 m and through one wall.
- A deficit above about 6 dB, or failure to hold the link through one wall, confirms the defect and calls for the layout fix before any further order. Similar values do not prove margin in all rooms.

**Smallest correction (before ordering).**
- Add a rule area on F.Cu and B.Cu: no copper pour, no tracks, no vias. It spans x 0–6.8 over the **full board height** y 0–34; at minimum y 6–28. Then refill the zones and regenerate the Gerbers.
- Add a row of GND stitching vias along x ≈ 7.3 between y 9 and 25. This follows the "ground near the antenna" advice.

**Check of effects on normal use.**
- U4 pads 1 and 28 (x 7.04–8.54) and the GND via at (7.8, 9.8) stay in the pour.
- No net runs at x < 6.8. D1 and R22 lie at x ≥ 6.87.
- H1 and H2 are NPTH with no copper.
- No electrical or thermal function is lost.

**Remaining limits (missing evidence, not separate defects).**
- The panel (PANEL x ≥ 12.5, z 4.75–5.75) sits **6.2 mm** from the antenna end, against the 15 mm housing recommendation. Its conductive layers are unknown.
- A wall-mounting screw head (KEYHOLES_X 18) lies about 12 mm from the antenna.
- The wall itself is about 6.6 mm behind the board.
- Only the RSSI test above can bound these.

### F2 – B – Sensor end has no ground plane; I2C, I2S and supply return on 0.2–0.4 mm traces, fed at two points

**Anchor**
- Both GND zones end at x = 90.75 (`:40917`, `:43731`).
- The sensor ground is fed only by two F.Cu 0.40 mm tracks:
  - From via (89.9, 15.0) along y = 15.0, through the neck, to C9.2 (104.1, 14.29). From there 0.3 mm to U6.6 / EP U6.21 / U6.20, then on to U12, U7, U5 and U8.
  - From (89.6, 31.7) along y = 31.7 to C35.2, then via (99.6, 31.7) onto B.Cu 0.40 mm to via (110.3, 30.0), then to U11 and C30.
- The two feeds form a loop round the radar and slot area.
- `/I2C_SCL` is 195 mm long and `/I2C_SDA` 213 mm, mostly on B.Cu.
- `/MIC_SCK` (100 mm), `/MIC_WS` (105 mm) and `/MIC_SD` (110 mm) run on B.Cu along the bottom edge (y ≈ 31–33). The top pour ends at y = 33 there.
- kicad-happy `analyze_emc` (CISPR 32 B) GP-001: I2C_SCL has 36 % reference coverage, MIC_SCK 72 % (`scratch/analysis/emc.json`).

**Calculation (bounds, from `scratch/py/path.py` and segment data)**
- Ground from via (89.9, 15) to U6 is about 27 mm of 0.3/0.4 mm copper: about 39 mΩ. At the SCD41 Ipeak of 205 mA that is about 8 mV.
- Supply from U3.5 to U6.7 is 78 mΩ: about 16 mV.
- The sensor's own dip is therefore about 24 mV. SCD41 runs from 2.4 V, so this costs no function.
- Ripple caused by the other `+3V3_SENS` loads (SGP41, microphone, VEML, SHT45, BMP581, a few mA in total) is below 1 mV, against the 30 mV limit in [SCD4x] T4.
- I2C rise time: 0.85 × 2.2 kΩ × about 60–80 pF (about 13 pF of trace plus 6 devices and pads) gives **110–150 ns**, under the 300 ns fast-mode limit.

**Why it could matter.** Return currents of the I2C and I2S edges have no plane under the traces in the sensor end, and partly along the bottom edge. Those loops radiate (MIC_SCK harmonics) and pick up the 2.4 GHz Wi-Fi and the radar.

**Evidence against**
- All Sensirion sensors check CRC-8. A corrupted read is dropped and is a harmless lost sample.
- The I2C edges are slow (open drain, 2.2 kΩ).
- The missing pour appears deliberate for thermal isolation of U5 (see "checked" below).

**Classification.** EMC and immunity margin, both units. There is no hazard.

**Prototype test.** Run 24 h with Wi-Fi traffic (OTA download) and the radar fitted. Count I2C NACK/CRC errors per sensor in the diagnostics or log. More than an occasional error points to coupling. Repeat with the radar off to separate the causes.

**Correction.** No change for the prototypes. Adding a bottom pour at x 102–116 is not clearly a net benefit, because it spreads heat from U6. Reconsider it only if the test shows errors or an EMC pre-scan fails.

### F3 – B – I2S and I2C lines run 65–98 mm side by side at 0.20 mm gap on B.Cu

**Anchor** (`scratch/py/xt.py`)

| Aggressor | Victim | Parallel length | Gap |
|---|---|---|---|
| `/MIC_WS` | `/MIC_SD` | 98 mm | 0.20 mm |
| `/MIC_SCK` | `/MIC_SD` | 67 mm | 0.20 mm |
| `/MIC_WS` | `/I2C_SDA` | 65 mm | 0.20 mm |
| `/MIC_WS` | `/I2C_SCL` | 62 mm | 0.60 mm |

All four runs are on B.Cu, with h = 1.6 mm to the (broken) top pour, so s/h is about 0.13.

**Bound**
- SCK to SD near-end crosstalk at the ESP32: k_b about 0.15–0.2, 2·Td about 1.2 ns, t_r about 2–3 ns after R29 100 Ω. This gives about 0.3 V, against about 0.8 V margin to V_IL = 0.25·VDD [ESP-DS §6 input levels].
- WS edges occur half an SCK period before SD is sampled, so they settle first.
- WS to SDA by charge sharing: 3.3 V × about 2.3 pF / about 100 pF gives about 0.1 V, against 0.3·VDD thresholds and the 7-cycle glitch filter.

**Classification.** Margin only. A failure would be a noisy sound level, which is harmless loss of function.

**Prototype test.** Quiet-room noise floor and the 16 kHz / 48 kHz settings. Random spikes or a floor well above the ICS-43434 noise level indicate bit errors. The 48 kHz setting is the worst case.

**Correction (next layout pass, optional).** Increase these gaps to ≥ 0.5 mm or put GND between SCK and SD. Keep R29, R30 and R47 at 100 Ω.

### F4 – B – Buck U2: bulk input and output capacitors return to U2 GND only through vias; FB and RT grounds sit at the C1 node

**Anchor**
- U2 (`:15077`), pin 4 GND at (36.74, 16.6) sits on top island F17 (2.0 mm², 2 vias). C37.2 (100 nF) is joined directly by a 0.3 mm track. That HF loop is good: C37 is 1.2 mm from VIN pin 3.
- C1.2 (22 µF, `:7690`) at (38.59, 18.7) sits on island F11. It reaches U2 pin 4 only through 2 vias, the bottom plane and 2 vias.
- C1.1 is 4 mm of 0.4 mm track from VIN.
- C2.2 (output, `:11358`) is on island F23, again via the bottom.
- R4.2, the FB divider low side (`:24792`), and U2.1 (RT = GND) are tied by 0.25 mm tracks to C1.2, not to pin 4.

**Source.** [TPS6293x] Table 7-1 GND: "the path to CIN must be as short as possible". §12.1: same layer, wide short VIN and GND, the FB divider close to FB with a quiet ground.

**Bound**
- The C37 / path inductance resonance is about 7 MHz, so C1 carries the 1.2 MHz ripple through about 5 nH.
- That gives a ground offset of about 10–20 mV spikes at the C1 node. About 0.76 of it appears at FB, filtered by the loop.
- No regulation failure is expected. This is EMI margin.

**Classification.** B, margin, both units.

**Prototype test.** A multimeter can only confirm 3.30 V ± 2 % at TP2 under Wi-Fi load. Ripple needs an oscilloscope, which is not available: missing evidence.

**Correction (optional).**
- Route R4.2 to U2 pin 4 / C37.2.
- Add 2 more GND vias at C1.2 and C2.2.
- No value changes.

### F5 – C – Radar bulk capacitor C35 sits outside the pour; its return shares the sensor ground feed

**Anchor**
- C35 (22 µF, `:4125`) at (94.8–96.7, 28.5).
- C35.1 is 4.3 mm of 0.3 mm to J6.7.
- C35.2 returns along 3.2 mm + 7 mm of 0.4 mm track (y = 31.7) to the pour at x 89.6. That is the same track that feeds the sensor ground (F2).

**Effect.** A larger loop. Part of the radar's pulse current flows in the sensor ground feed. The amount is unknown because the radar current profile is missing.

**Correction (next pass).** Place C35 next to J6.6/J6.7 (x 88–90.5, y 31–32), with its own GND via into the pour.

### F6 – C – Consistency and tidiness

**Width steps without reason** (`scratch/py/tidy.py`):
- `/VBUS` 0.6 → 0.7 → 0.3 at (39.6, 26.4) and (41.3, 26.4).
- `+3V3` 0.4 → 0.2 at (38.8, 14.3), 0.6 → 0.4 at (70.5, 6.0), 0.3 → 0.6 at (49.8, 7.3).
- `/BUCK_SW` 0.5 → 0.3 (0.1 mm piece) → 0.25 at (35.26, 16.5–16.6).
- `+3V3_SENS` mixes 0.15/0.2/0.3/0.4. This includes a 0.15 mm neck about 0.8 mm long in the U6 VDD–VDDH link at (106.2–106.7, 9.8–10.3), which is about 3 mΩ and harmless.

**90° corners outside pads:**
- `+3V3_SENS` at (106.5, 23.5), (108.4, 25.2), (107.5, 26.4), (105.6, 24.7), around U8.
- GND at (108.4, 24.7) and (38.59, 17.8).
- `/SGP_VDD` at (124.0, 9.3).
- `/EPD_3V3F` at (49.6, 21.4).
- `/EPD_RST` at (26.2, 19.7).

**Tiny jogs (< 0.15 mm, outside pads):** 18, for example:
- `/USB_DN` at (33.45–33.6, 24.6–24.7) and (32.3–32.5, 24.6–25.8).
- GND at (31.55, 6.65).
- `/EPD_VGH` at (59.15, 20.75).

**Off-centre pad entries:**
- C42.1 by 0.50 mm.
- R18.1 by 0.45 mm.
- R32.1, R40.2, R44.1 and C43.1 by 0.25 mm.
- C48.1 by 0.18 mm.

**USB.** D+ has 5 vias and D− has 2. Length mismatch is 0.6 mm (about 4 ps). This is harmless at full speed, but [ESP-HDG] §1.4.8 asks for few vias and return vias at each transition.

**Silkscreen:**
- Two text styles: 1.0/0.15 mm (46 texts) and 1.1/0.19 mm (12 texts).
- A B.Silkscreen rectangle with 0 mm line width at (8.2–18.2, 3–5). If it is not filled, it will not print. Is it the S/N position mark?
- The arrow polygon has a 0.10 mm stroke, below the JLC 0.15 mm minimum unless it is filled.

**Project:**
- Net-class patterns `+3V3_QWIIC`, `/5V_DAMP` and `VBUS` match no net (`hardware/climasense.kicad_pro:326,342,358`).
- U4's 3D model points to `ESP32-S3-WROOM-1.step` (`:14100`, footprint `:528`).

**Test pads.** None for `/RADAR_3V3`, `/SGP_VDD`, `/BUCK_EN` (eFuse PG to buck EN, useful when 3V3 is missing), `/BOOT` or `/RESET`. The TPs are not on a grid. All TPs are on the back, as required.

**Correction.** Tidy these in the next layout pass. Add TPs for `/RADAR_3V3` and `/BUCK_EN` if there is room. None of these blocks the prototype order.

## 3. Checked and found right

**DRC.** `kicad-cli pcb drc --schematic-parity`:
- 0 errors, 0 unconnected items, 0 parity problems.
- 136 `lib_footprint_mismatch` warnings, consistent with descriptions having been removed (CONTEXT). I did not compare these pad by pad.

**JLC limits, checked independently of the KiCad rules:**

| Item | This board | JLC limit | Result |
|---|---|---|---|
| Track width / clearance | min 0.15 / 0.15 mm | 0.10 / 0.10 mm | OK |
| Vias | 0.3 / 0.6 mm | dia ≥ hole + 0.1 | OK |
| J6 PTH ring | 0.30 mm | min 0.18, rec. 0.25 | OK |
| J1 shell ring | 0.20 mm | min 0.18, rec. 0.25 | Above the 0.18 minimum, below the 0.25 recommendation; as stated in ORDER.md |
| Copper to edge | rule 0.3 mm | ≥ 0.2 mm | OK |
| Internal slots | 1.5 mm | ≥ 1.0 mm | OK |
| Silkscreen lines | 0.15 mm | ≥ 0.15 mm | OK (except the F6 items) |
| Text height | ≥ 1.0 mm | ≥ 1.0 mm | OK |
| Silkscreen to pad | 0 overlaps within 0.15 mm (`scratch/py/silkpad.py`) | 0.15 mm | OK |

**Current capacity.** IPC-2221 external-layer estimate:
- 0.4 mm × 35 µm carries about 1.2 A at ΔT 10 K and about 2 A at 30 K.
- Normal peaks are below 1 A. Only at the 2.2 A eFuse limit would a 0.4 mm `+5V` or `/VBUS` segment rise about 30 K. That is not a hazard for FR-4.
- Path resistances (`scratch/py/path.py`):

| Path | Resistance | Drop at peak |
|---|---|---|
| J1.A9 → U15.5 | 10 mΩ | – |
| J1.A4 → U15.5 | 37 mΩ | – |
| U15.6 → U2.3 | about 18 mΩ, 2 vias (hand sum) | 9 mV at 0.5 A |
| L1.2 → U4.2 | 37 mΩ | 14 mV at 382 mA |
| U13.1 → J6.7 | 23 mΩ | – |
| U14.1 → J6.8 | 34 mΩ | – |
| U3.5 → U6.7 | 78 mΩ | – |

- No ground island is fed by a single neck in a high-current path.

**Supply dips against reset.**
- The buck setpoint is 3.307 V with 0.1 % feedback resistors.
- U16 TLV803EA30 is a 3.0 V-class supervisor (from the part number; I did not check the threshold against its datasheet). It senses near C2, giving about 0.25 V margin against about 15 mV IR drop.
- Transient droop is not measurable without an oscilloscope. A practical substitute: after 1 h of OTA traffic plus e-paper refreshes with the radar fitted, the firmware reset-reason log shows no brown-out or external reset.

**Decoupling distances** (`scratch/py/dec.py`):

| Pin | Nearest capacitor | Distance |
|---|---|---|
| U4.2 | C6 / C5 | 2.0 / 3.9 mm |
| U2.3 | C37 | 1.2 mm |
| U3 in / out | C3 / C4 | 1.7 / 1.7 mm |
| U5 | C8 | 1.5 mm |
| U6.19 | C10 | 2.0 mm |
| U6.7 | C9 (4.7 µF), via a 14 mm route | – |
| U7.5 / U7.1 | C12 / C11 | 2.4 / 1.6 mm |
| U8 | C14 | 1.9 mm |
| U11 | C30 | 2.1 mm |
| U12 | C31 | 1.3 mm |
| U13 | C34 | 1.3 mm |
| U14 | C40 | 1.1 mm |
| U16 | C7 | 1.5 mm |
| U4 EN | C48 | about 2 mm |

U6 VDD and VDDH are tied under the sensor, as [SCD4x] §2.3 requires.

**Buck layout.** SW node is 2.1 mm of 0.5 mm copper. The BST capacitor C38 is next to the pins. The FB divider is 1.4 mm from FB. Inductor, capacitors and IC are on one layer.

**Antenna region.** No tracks or vias are in the antenna rectangle; only the pour (F1).

**Thermal against U5 (SHT45).**
- The tongue and slot geometry is good practice.
- Only 0.2 mm traces (`+3V3_SENS`, GND, SDA, SCL) cross the 4 mm attachment.
- There is a footprint keep-out under U5.
- The slots at x 100–101.5 and the case partition separate the radar chamber.
- With no pour past x 90.75, little heat is conducted along copper from the radar or LDO.
- Sources near U5:

| Source | Distance from U5 | Heat |
|---|---|---|
| SGP41 hotplate | 7.5 mm, across slot | about 10 mW |
| SCD41 | about 10 mm | about 50–60 mW (15–18 mA × 3.3 V) |
| LDO U3 | 50 mm | about 40 mW at about 25 mA (kicad-happy assumed 110 mA, 0.19 W) |

- In the installed orientation, convection from the radar rises towards y = 0, away from the sensor chamber.

**EMC analyzer triage** (score 23.5, 66 findings):
- GP-001 and RP-001 are expected on a 2-layer board with signals on both layers. The real items are F2 and F3; the USB items are covered in F6.
- CK-003 (EPD_SCK near J5/PNL) concerns an internal board-to-panel link.
- SW-001 / EE-002 (1.2 MHz harmonics) is generic; target a later pre-scan.
- IO-001 / IO-002 (J5 / J6 unfiltered) are internal connectors.
- TH-001 / TP-001 (C3, C4 near U3) are based on the 0.19 W overestimate; no action.
- None indicates a defect beyond F2 and F3.

**Other checks.**
- Test pads exist for VBUS, +5V, +3V3, +3V3_SENS, all EPD rails, the buses, EN and GND (3×). All are on the back and all are labelled.
- The "No copper under the fuse" keep-out is present.

## 4. Not checked or open

- Radar current and heat (no data). This also leaves the C35 loop (F5) and the radar's share of the sensor temperature offset unquantified.
- 3D field of view and case effects on the antenna beyond the rectangles.
- A temperature offset measurement at U5 with the radar fitted. A two-unit bench comparison against a reference thermometer is the useful check.
- Ripple, droop and edge rates (no oscilloscope).
- A pad-by-pad comparison of the 136 standard footprints against the libraries.
- Teardrops: none present, and no source asks for them. Nothing to do.
- Mouse-bite and tab geometry and the mask and paste details: other reviewers' areas.
