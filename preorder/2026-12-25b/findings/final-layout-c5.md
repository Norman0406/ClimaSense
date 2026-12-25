# Blind review d4dfd7c6: layout, electrical (ClimaSense rev 2.0)

Area: current paths, ground, decoupling, return paths, crosstalk, interference, antenna, heat reaching the humidity
sensor, consistency and tidiness. Coordinates are in the case frame of `mechanical/DIMENSIONS.md` (mm from the
antenna end, y down from the top edge). Board file coordinates are these values plus (100, 60).

Result: **no A findings. 4 B, 2 C.** Nothing in my area has to be corrected before the order. Two of the B items
(F2, F3) can be fixed cheaply if the layout is opened again anyway.

## 0. Inputs, inherited hints, method

**Inputs used:** only this folder (`CONTEXT.md`, `order/ORDER.md`, `hardware/*`, `fab/*`, `mechanical/DIMENSIONS.md`,
`firmware/` for the sensor modes and bus speeds), plus maker documents that I downloaded into `scratch/dl/`
(part numbers and document names only).

**Inherited hints, reported as the brief requires:**
- The project `AGENTS.md` loaded automatically. It has rules only, no engineering content.
- The brief gives the area and the checklist.
- `ORDER.md` contains design-intent claims: tracks 0.7 to 0.9 mm inside the edge "by design", the part-to-edge
  distances, and the notch "intentional". I checked these on the board rather than taking them as given.
- I did not open the repository, the worktree, the project guide or any earlier report.

**Missing inputs:**
- `check_pcb.py` and `audit_pcb.py`, named in the checklist, are not supplied. I used `kicad-cli` DRC with
  schematic parity, my own pcbnew scripts, and kicad-happy `analyze_emc` / `analyze_thermal` in their place.
- The IPC-2152 charts are paywalled. I used the IPC-2221 external-layer formula, which is more conservative.
- I could not download these:
  - Espressif's *ESP32-C6 Hardware Design Guidelines* (docs.espressif.com and espressif.com refused the scripted
    request).
  - The Sensirion SHT4x datasheet (the server returned XML, not the PDF).
  - The HLK-LD2412 / LD2410S current data (not attempted).
- I did not check in 3D against the STEP files. The `DIMENSIONS.md` rectangles were used instead.

**Tools run (outputs in `scratch/`):**
- `kicad-cli pcb drc --schematic-parity` gives 0 errors, 0 unconnected items and 0 parity problems. Its only
  warnings are 143 `lib_footprint_mismatch`, which match CONTEXT ("descriptions removed from the footprints").
- A second DRC with JLCPCB's 0.15 mm silk-to-pad rule added found only 2 silk-to-edge clips on J1.
- Regenerated Gerbers and drills equal `fab/gerbers` byte for byte once the attribute lines are stripped. The
  silkscreen matches when exported with `--subtract-soldermask`. **So `fab/` is the board as reviewed.**
- `kh/emc.json` and `kh/thermal.json` (triage in §4).
- Renders: `scratch/img/*.png`.

## 1. Intended operation in my area

- **Power chain:** VBUS → U15 TPS259474L eFuse → +5V.
  - +5V → U2 TPS62932 buck → +3V3 for U4, the panel through F1 and the boost, D1, and U14 → RADAR_3V3.
  - +5V → U3 SGM2210 LDO → +3V3_SENS for every sensor.
  - +5V → U13 → RADAR_5V.
- **Buck operating point:**
  - RT (pin 1) is tied to GND, so f_sw = 1.2 MHz. Source: TPS6293x SLUSEA4D, Table 7-1 and Table 9-1.
    `analyze_emc` assumed 2.2 MHz, which is wrong.
  - Vout = 0.8 V × (1 + 383/120) = 3.353 V.
- **eFuse limit:** R42 = 1.65 kΩ, so I_LIM = 2.03 A typical (1.80 to 2.20 A). Source: TPS25947 SLVSFC9C, overcurrent
  threshold table at R_ILM = 1.65 k.
- **Peak loads:**
  - ESP32-C6 module: 382 mA at 802.11b 20.5 dBm. Source: ESP32-C6-WROOM-1 datasheet v1.4, Table 6-4.
  - SCD41: 205 mA peak (max) at 3.3 V. Source: SCD4x datasheet v1.7, Table 4.
  - Panel boost: at most F1 = 0.1 A.
  - Sensor firmware defaults: SCD41 in low-power periodic mode (3.2 to 3.5 mA average), I2C at 275 kHz, microphone
    at 16 kHz (BCLK ≈ 1.0 MHz; 3.07 MHz at 48 kHz). Source: `firmware/components/sensors/include/sensors/settings.h:61-73`
    and `devices.h:27`.
- **Board:**
  - 2 layers, with GND pours on both sides from x 7.1 to 90.75 and y 1 to 33.
  - The antenna end x 0 to 6.9 is a keep-out on both layers.
  - The sensor end x > 90.75 has **no pour at all**. Grounds there are tracks.
  - The sensor chamber is cut off by slots at x 100 to 101.5. Its necks are at y 0 to 3, 14.5 to 19.5 and 31 to 34.
  - U5 (SHT45) sits on a tongue x 118 to 127, y 15.5 to 25.5, joined by a 4 mm neck at y 21.5 to 25.5.

## 2. Findings

### F1 (B): the sensor end has no reference plane, and the I2S/I2C bundle runs at minimum spacing along the board edge

**Anchors:**
- GND zones on F.Cu and B.Cu end at x = 90.75 (`climasense.kicad_pcb`, zone bounding box (7.1, 1.0) to (90.75, 33.0)).
- On B.Cu, five lines run side by side at 0.4 mm pitch (0.2 mm width, 0.2 mm gap): /I2C_SCL y 31.6, /I2C_SDA 32.0,
  /MIC_WS 32.4, /MIC_SD 32.8 and /MIC_SCK 33.2.
  - x 58 to 98 for SCL/SDA, x 47.4 to 111.4 for SD, x 43.6 to 114.1 for SCK.
  - MIC_SCK is 0.7 mm from the bottom edge.
- Beyond x 90.75, the returns are only these tracks:
  - GND F.Cu 0.4 mm (89.9, 15) → (102, 15) through the middle neck.
  - GND F.Cu and B.Cu 0.4 mm at y 31.7 through the bottom neck to via (99.6, 31.7).
  - Thin trees inside the chamber, e.g. the SHT45 tongue with one 0.2 mm GND track (122.6, 18) → (118.2, 22.4).

**Trigger and why it could matter:**
- Returns for I2C/I2S edges in the chamber flow 1 to 3 mm sideways in single tracks, not under the signal.
- The bundle runs with no ground line between the clock and its neighbours.
- `analyze_emc` reports this as GP-001 on SCL, SDA, MIC_SCK/WS/SD and RADAR_TX/RX, CK-002 (MIC_SCK 100 mm long) and
  BE-002.

**Crosstalk bound (calculation):**
- MIC_SCK, the aggressor, is driven through R29 100 Ω at the MCU end. MIC_SD, the victim, is driven from the
  microphone end through R47 100 Ω, and its receiver is the high-impedance IO5 at the MCU end, i.e. the near end.
- Geometry: microstrip over the F.Cu plane at h ≈ 1.5 mm, centre spacing 0.4 mm, coupled length ≈ 64 mm.
- Timing: Td ≈ 64 mm × 5.6 ps/mm ≈ 0.36 ns, and tr ≥ 1.5 ns. The coupling is not saturated: 2Td/tr ≈ 0.48.
- Backward coefficient ≈ 0.23 (rule-of-thumb 1/(1+(D/h)²) ≈ 0.93, times ¼). The near-end glitch is
  ≈ 0.23 × 0.48 × launched swing ≈ 1.8 V (100 Ω into ≈ 150 Ω) ≈ 0.2 V, and ≈ 0.4 V after doubling at the open
  receiver.
- Threshold: V_IL max = 0.25 × VDD = 0.825 V and V_IH min = 0.75 × VDD = 2.475 V (ESP32-C6-WROOM-1 v1.4, DC
  characteristics table). Margin is about 2× on a ±2× estimate.
- I2C victims sit next to WS (16/48 kHz) and 1.2 to 1.6 mm from SCK:
  - Capacitive divider ≈ 1.4 pF coupled over ≈ 90 pF bus capacitance (210 mm of trace plus 6 devices) ≈ 50 mV,
    against V_IL of 0.3 VDD. Negligible.
  - Bus rise time 0.85 × 2.2 kΩ × 90 pF ≈ 170 ns, which is below the Fast-mode limit of 300 ns.

**Classification:**
- At worst a **harmless loss of function**: noise in the sound level, or retried I2C transfers, on one unit. It is a
  margin and EMC issue (radiated emission near 1 to 3 MHz harmonics, CISPR 32), not a hazard.
- It is a shared design property, so both prototypes are exposed.
- No safety path: no power is carried.

**Evidence against:** BCLK edges are slowed by the 100 Ω series resistors, the estimated margin is about 2×, and
I2C has 50 ns spike filters in the sensors.

**Prototype test:** a safe bench test can show the functional part. With the microphone at 48 kHz in a quiet room,
the level should be steady, and the firmware I2C error counters should stay at zero while I2S runs. Emission needs a
pre-compliance scan, which cannot be done with a multimeter.

**Before the order: no.** Margin and EMC only, with harmless loss of function and no binding maker rule.

**Smallest correction (next revision):**
- Put a GND track between MIC_SCK and MIC_SD, or open the bundle to ≥ 0.4 mm gaps at x 47 to 98 (there is room in
  y 26 to 31).
- Extend a GND pour or tracks under the bundle from x 90.75 to the bottom neck.

### F2 (B): ground pour fragments tied by one via

**Anchors:** zone fills with island removal "always", so every fragment shown is connected
(`scratch/scripts/islands.py`).
- F.Cu fragments with exactly one GND via and no GND pad:
  - #17, 19.7 mm², x 38.9 to 57.0, y 12.2 to 17.2. It is 18 mm long, close to λ/4 at 2.4 GHz in FR-4.
  - #26, 12.3 mm², x 60.3 to 65.3, y 6.9 to 10.7.
  - #3, 10.3 mm², x 11.4 to 19.0, y 26.6 to 29.4, below the module pins.
  - #28, 7.2 mm²; #30, 5.2 mm²; #27, 5.1 mm²; #22, 3.4 mm².
- B.Cu fragments with one via:
  - #8, 19.4 mm², x 84.0 to 90.8, y 1.0 to 5.6, under the radar.
  - #7, 11.8 mm², x 43.8 to 45.7, y 6.6 to 16.1.
  - #6, 5.8 mm².

**Effect:** a fragment tied at one point is a resonant stub, not a return path. The effect is EMC and RF margin
(re-radiation, Wi-Fi pickup). Neither DC current nor safety is involved.

**Classification:** shared design property, both units, harmless.

**Evidence against:** none of these fragments carries the return of a fast signal crossing it as its only reference.
The opposite pour is solid at each.

**Before the order: no.** Margin only.

**Correction:** add one or two GND vias at the far end of each listed fragment. This is zero-cost if the layout is
touched for anything else.

### F3 (B): the buck's bulk input capacitor C1 returns to U2 GND only through vias

**Anchors:**
- Connection of the parts:
  - U2 pin 4 GND (36.74, 16.6) and C37 pin 2 (37.9, 16.17) are on F.Cu fragment #19.
  - C1 pin 2 GND (38.59, 18.70) is on fragment #13 and is tracked only to U2 pin 1 RT (36.74, 18.1). RT is an input,
    so it carries no return current.
  - C1 pin 1 +5V reaches VIN pin 3 (36.74, 17.1) through a 0.4 mm track of 3.7 mm.
- The bulk return path is via (39.5, 17.8) → B.Cu plane (solid here, checked in `scratch/img/buck_B.png`) →
  vias (37.2, 15.95) and (37.9, 15.3) → pin 4.

**Source:**
- TPS6293x SLUSEA4D, Table 7-1, VIN pin: "Input bypass capacitors must be directly connected to this pin and GND."
- Same table, GND pin: "The path to CIN must be as short as possible."
- §12.1: place a 0.1 µF as close as possible to VIN and GND for EMI.

**Why B and not A:**
- The fast-edge loop is carried by C37 (100 nF), which sits 0.56 mm from VIN with a 0.8 mm GND track to pin 4. That
  meets the text.
- C1 handles the 1.2 MHz ripple current: at most ≈ 0.6 A × 3.35 / 5 / 0.88 ≈ 0.46 A input.
- Input ripple ≈ I·D(1−D)/(f·C) = 0.6 × 0.67 × 0.33 / (1.2 MHz × ≈ 9 µF effective at 5 V) ≈ 12 mV, plus ≈ 1 nH of
  via inductance. +3V3_SENS sits behind the LDO U3, so the SCD41 limit of < 30 mV variation is not endangered.
- The effect is EMI and ripple margin only. I read "directly" as satisfied for the decoupling capacitor and
  departed from only for the bulk one. A stricter reading would make it A; I state that openly.

**Units exposed:** both prototypes. Harmless.

**Test:** none practical without an oscilloscope.

**Before the order: no.**

**Correction (keeps all values):** connect C1 pad 2 to U2 pin 4 on F.Cu. Swap the +5V tap so it reaches C1 pad 1
from the right (x 40.4) and pour GND from C1 pad 2 to the C37 pad-2 island. Alternatively rotate C1 by 180° so its
GND pad faces C37.

### F4 (B): MIC_SCK and RADAR_RX run 0.7 to 0.9 mm from the edge inside the requested mouse-bite stretches

**Anchors:**
- /MIC_SCK B.Cu, copper edge 0.7 mm from the bottom edge, inside every bottom tab stretch (18 to 26, 57 to 68, 85 to 92
  and 103 to 109).
- /MIC_SD 1.1 mm.
- /RADAR_RX F.Cu 0.9 mm at the top stretches 40 to 48 and 78 to 97.
- `ORDER.md`: "holes max 0.4mm in". This leaves ≥ 0.3 mm of laminate between the hole and the copper.

**Source:** JLCPCB PCB capabilities, Mouse bites: copper ≥ 0.2 mm from non-mouse-bite edges, recommended hole
0.5 to 0.8 mm, "serrated edges will remain".

**Assessment:**
- The ≥ 0.2 mm rule is met. JLCPCB names no separate limit for mouse-bite edges.
- Snapping or sanding the tabs could nick a 0.2 mm track. The result would be loss of the microphone or the radar
  UART on that unit: contained and harmless.
- The order already says this is intended.

**Check:** after the owner removes the rails, measure continuity from TP12 to U11 pin 4 and from TP25 to J6 pin 2/11
with the multimeter, and look at the tab edges under a loupe. A failed check means a wire repair on that unit; the
design is not changed.

**Before the order: no.**

(Edge rails and tabs belong to the DFM reviewer. This is flagged here only because it affects my signal paths.)

### F5 (C): silkscreen is inconsistent and slightly thin

**Anchors:** text exists in two sizes:
- 1.0 mm / 0.15 mm (F 14, B 37 items).
- 1.1 mm / 0.19 mm (F 9, B 3).

**Source:** JLCPCB capabilities, Legend: minimum line ≥ 0.15 mm (met), height ≥ 1.0 mm (met), "preferred" width to
height ratio 1:6. 0.15/1.0 is 1:6.7, so slightly thin. It is a preference, not a limit.

**Other observations:**
- The J1 outline crosses the bottom edge at (28.35, 32.9) and (37.75, 32.9). KiCad `silk_edge_clearance` flags it,
  and it will be clipped.
- Silk-to-pad clearance is ≥ 0.15 mm everywhere (my DRC run with the JLCPCB rule).
- Text runs in two directions only (0°/90° on the front, 0°/270° on the back).

**Before the order: no.**

**Correction:** use one size, 1.0 mm / 0.17 mm.

### F6 (C): test pads are off-grid and two rails have no pad on the back

**Anchors:**
- TP1 to TP38 sit at irregular positions, e.g. TP30 (60.9, 22.808) and TP35 (25.3, 25.4), so they are not on a grid.
- There are no back pads for:
  - /RADAR_3V3. It can still be measured on J6 pin 8, a through-hole pad on the back, when the LD2410S is fitted.
  - /SGP_VDD (C11 on the front).
- All other rails have back pads: VBUS, +5V, 3V3, 3V3_SENS, EPD_3V3F, the panel rails and RADAR_5V. So do EN, BOOT,
  BUCK_EN and SENS_EN.

**Effect:** convenience only. With the board component side down on the bench, SGP_VDD cannot be read. The
fallback is 3V3_SENS minus I_SGP × 4.7 Ω (≈ 15 mV), which is not needed.

**Before the order: no.**

## 3. Checked and found right (with the numbers)

**Current capacity and voltage drop.** Copper is 0.49 mΩ per square (1 oz, 35 µm), and a 0.3 mm via is ≈ 1.5 mΩ.

| Path | Narrowest | R | Drop at normal peak | At eFuse limit 2.2 A |
|---|---|---|---|---|
| VBUS J1 A9/B4 → U15 IN (0.6/0.7 mm, 0.3 mm × 1.75 mm neck into the 0.3 mm pad) | 0.3 neck | ≈ 10 mΩ | 6 mV at 0.6 A | 22 mV; neck 14 mW |
| VBUS A4/B9 branch (0.4 mm F + B, 2 vias) | 0.4 | parallel path | — | shares |
| +5V U15 OUT → U2 VIN (B.Cu 0.4 mm, 2 vias in series) | 0.4 | ≈ 17 mΩ | 8 mV at 0.46 A | IPC-2221 ΔT ≈ 37 °C worst case |
| +5V → U3/U13 (0.4 mm, ≈ 32 mm) | 0.4 | ≈ 39 mΩ | 16 mV at ≈ 0.4 A | ΔT ≈ 37 °C worst case |
| +3V3 L1 → C5/C6 → U4 pin 2 (0.6 mm ≈ 32 mm, 0.4 mm 3 mm) | 0.4 | ≈ 30 mΩ | 11 mV at 0.38 A | n/a (buck-limited) |
| +3V3_SENS U3 → U6 (0.4 + 0.3 mm) | 0.3 | ≈ 70 mΩ, plus ≈ 36 mΩ of GND tracks | ≈ 21 mV at the 205 mA SCD41 peak | — |
| RADAR_5V (0.3 mm) / RADAR_3V3 (0.4 mm) | 0.3 | 21 / 33 mΩ | small | U13/U14 limited |

- IPC-2221 for 0.4 mm at 1 A gives ≈ 10 °C. No supply path has a 0.2 mm segment in series: every 0.2 mm segment on
  VBUS, +5V and +3V3 feeds a divider, pull-up or test pad (checked segment by segment).
- At a sub-limit fault of ≤ 2.2 A, the 0.4 mm +5V tracks warm by at most ≈ 37 °C (conservative). That is not a
  hazard for FR-4 and is bounded by the eFuse.
- Reset margin: TLV803EA30 threshold 3.0 V ±2 %, so 3.06 V at most (SLVSES2J, V_IT− accuracy; open-drain output),
  against 3.32 V minimum output (0.8 V ±1 % reference). The budget of ≈ 0.26 V is far above the ≈ 11 mV track drop
  and the expected load-step droop.

**Decoupling** (distance from supply pin to nearest capacitor; `scratch` table):
- U2 VIN to C37: 1.16 mm. U3 input/output to C3/C4: 1.7/1.7 mm. U4 pin 2 to C6/C5: 2.0/3.9 mm (22 µF + 100 nF, as
  in the Espressif peripheral schematic). U5 to C8: 1.5 mm.
- U6 VDDH pin 19 to C10: 2.0 mm. VDD pin 7 is joined to VDDH under the package by a 0.3 mm loop, which meets SCD4x
  v1.7 §2.2 "VDD and VDDH must be connected to each other close to the sensor". SCD4x Figure 1 shows no capacitor.
- U7 to C11/C12: 1.6/2.4 mm. U8 to C14: 1.9 to 2.2 mm. U11 to C30: 2.1 mm. U12 to C31: 1.25 mm.
- U13 to C34: 1.3 mm. U14 to C40/C41: 1.05/1.7 mm. U15 IN to C42: 2.9 mm. U15 OUT to C44: 2.7 mm. U16 to C7: 1.5 mm.

**Buck switching loop:**
- SW node is 0.5 mm × 2.1 mm, U2 pin 5 to L1 pin 1.
- BST capacitor C38 sits at the pins.
- The FB divider R3/R4 is 1.4 mm from FB, on the side away from SW. FB is sensed through its own 0.2 mm trace from
  the 3V3 feed at (30, 16.4), as TI §12.1 asks.
- L1 is a shielded XAL4020.

**SCD41 supply rule** ("supply without the sensor's load must not vary > 30 mV", SCD4x v1.7 §2.2):
- Other loads on +3V3_SENS step by ≤ 5 mA, giving ≈ 0.3 mV across ≈ 70 mΩ.
- Radar return currents share ≈ 8 to 9 mΩ of the sensor GND feeds at (96.46 → 89.9, y 15) and (96.66 → 89.6, y 31.7),
  i.e. ≈ 1 mV at 0.1 A.
- +5V ripple passes through U3. The rule holds.

**SCD41 thermal-relief keep-free circle** (SCD4x v1.7 §4.2, Fig. 4b: Ø 0.6 mm "free from solder and flux"):
- It sits at ≈ (106.06, 10.44).
- The VDD–VDDH loop is necked to 0.15 mm there. Its copper edge is ≈ 0.34 mm from the circle centre (just outside
  r = 0.3) and under mask. The pad-11 paste is reduced in the footprint.
- No solder or flux reaches it. Respected.

**Heat reaching the humidity sensor** (installed: wall, landscape, component side to the room, up = −y):
- **Heat sources in the chamber:**
  - SCD41 in low-power periodic mode: 3.5 mA × 3.3 V ≈ 12 mW (single shot is lower).
  - SGP41 heater ≈ 11 mW (≈ 3.4 mA).
  - Microphone ≈ 1.6 mW. U8, U12 and R14 are negligible.
- **Placement:** U6 and U7 lie above U5 (y 2 to 12 against 18 to 20), so their plumes rise away from it. Below U5
  only sub-2 mW parts sit.
- **Conduction from the main board** (radar, module, buck, LDO) into the chamber:
  - FR-4 necks: 11 mm × 1.6 mm, k = 0.3.
  - Crossing copper: 4 × 0.4 mm and 5 × 0.2 mm tracks.
  - Total ≈ 4 mW/K over ≈ 10 mm. Convective loss of the chamber board ≈ 18 mW/K.
  - So the chamber board rises about 20 % of the main board's rise.
- **The SHT45 tongue:**
  - Joined through a 4 mm neck with 4 × 0.2 mm tracks: ≈ 3.5 mW/K against ≈ 1.8 mW/K convective. This is
    partial isolation.
  - Expected U5 offset is ≲ 1 K at a main-board rise of 5 K (estimate ±2×).
- **Assessment:** adequate. It is a calibration item (compare U5 with a reference thermometer after 1 h powered in
  the case), not a defect.
- U3 (LDO, the hottest part per `analyze_thermal`: 72 °C at its pessimistic load) is at x 70, outside the chamber.

**Antenna** (ESP32-C6-WROOM-1 v1.4, Fig. 11-1: antenna area ≈ 6 mm at the module end; pin 1 centre 7.49 mm from
that end):
- The module starts at x 0.3, so the antenna area spans x 0.3 to 6.3. The notch spans x 0 to 6.3 and y 7 to 27.
  The antenna therefore lies over air, as in the "antenna outside the base board" placement.
- Copper keep-out runs x 0 to 6.9 on both layers. The nearest pour is at x 7.1.
- H1 and H2 are plain NPTH holes (no copper), carrying printed pins per the case model. Nothing metallic is in the
  keep-out.
- The panel starts at x 12.5, which is 6 mm past the antenna area, and 4.75 to 5.75 mm above the board.
- **Not verified:** the Espressif placement and clearance guideline (download refused), and the effect of the panel
  glass/TFT and of the wall. **Check on the prototypes:** read Wi-Fi RSSI and compare the open board with the closed
  case on the wall.

**USB 2.0 full speed:**
- D+ is 24.9 mm and D− 24.4 mm, a skew of about 3 ps. Via counts are 5 and 2.
- U1 ESD is inline between J1 and the module. Both receptacle rows are joined at the connector.
- At 12 Mb/s (edges ≥ 4 ns) this is uncritical. The `analyze_emc` RP-001/GP-001 errors on USB_DP are rated as not
  material.

**Reset and strap lines:**
- EN has C48 10 nF at the module pin, so coupled charge ≈ 2 pF × 3.3 V / 10 nF ≈ 0.7 mV.
- BOOT is 8 mm on F.Cu.
- CC_SENSE and BOARD_ID are held by 100 nF (C32, C49) at the MCU end.
- **BOARD_ID / ILM:** TPS25947 §(IMON) says parasitic capacitance on ILM must be < 50 pF. The direct node IN_LIM is
  4.6 mm of track (< 1 pF). C49 is behind R22 = 4.7 kΩ, which looks resistive above ≈ 340 Hz, so the requirement is
  met. Side effect for the circuit reviewer: above ~1 kHz R_ILM is effectively 1.65 k ∥ 4.7 k = 1.22 kΩ while IO2
  floats.

**Fab and design rules:**
- Track/space minimum 0.15/0.15 mm against JLCPCB's 0.10/0.10.
- Vias 0.6/0.3 mm, annular ring 0.15 mm.
- Copper to edge and slots ≥ 0.3 mm (rule) against JLCPCB's ≥ 0.2.
- Slots are 1.5 mm, routed, with rounded ends.
- PTH-to-track 0.28 mm (custom rule) against JLCPCB's minimum of 0.28.
- Silk ≥ 0.15 mm line and ≥ 1.0 mm text.
- Teardrops are disabled, which is correct since no source asks for them.
- `fab/` equals the board.

## 4. `analyze_emc` triage (68 findings, score 23.5; CISPR 32 class B)

- **GP-001, 32 findings:** the sensor-end nets (I2C, MIC_*, RADAR_*) are real and become F1. The DC and slow nets
  (USB_DAMP, DAMP_PAIR, UV_MID, IN_UV, BUCK_FB 2.3 mm, BUCK_EN, CC*, EPD rails, RADAR_3V3/5V) are not material on a
  2-layer board with pours on both sides.
- **RP-001, 22 findings:** layer changes without a GND via within 1 mm. There are 167 GND vias, typically ≤ 5 mm
  apart. For EPD_SCK (≤ 20 MHz SPI) and MIC_SCK, the return detour is ≤ 5 mm, so this is low risk and covered by F1/F2.
- **SW-001, 3 findings:** computed for 2.2 MHz. The real f_sw is 1.2 MHz and the envelope is as stated. This is
  information for a pre-compliance scan, not a defect.
- **CK-003:** MIC_SCK near J1, EPD_SCK near J5. Low risk at 1 to 20 MHz.
- **BE-002:** part of F1.
- **IO-001, IO-002, EE-xxx:** information only.

## 5. Datasheet comparison summary

- **TPS6293x (SLUSEA4D):**
  - RT = GND gives 1.2 MHz: match.
  - SS capacitor ≥ 6.8 nF: C39 = 10 nF, match.
  - BST 100 nF: C38, match.
  - Input 0.1 µF close to the pins: match.
  - Bulk input GND not direct: F3.
- **TPS25947 (SLVSFC9C):**
  - R_ILM 1.65 k gives 2.03 A: match.
  - ILM capacitance < 50 pF: met (§3).
- **ESP32-C6-WROOM-1 v1.4:**
  - Antenna area over the notch: match.
  - 22 µF + 0.1 µF at 3V3: match.
  - VIH/VIL 0.75/0.25 VDD: used in F1.
  - EN RC "usually" 10 k / 1 µF: the board has 10 k / 10 nF plus the U16 supervisor through R53. This is a departure
    from the example, not from a requirement. The power-up timing belongs to the circuit reviewer and was not
    checked by me.
- **SCD4x v1.7:**
  - VDD/VDDH joined close: match.
  - Separate LDO recommended: U3 is shared with the other sensors only, which is acceptable.
  - < 30 mV supply variation: met.
  - Keep-free circle: respected.
  - Self-heating: SCD41 is in low-power mode by default.
- **JLCPCB capabilities page (fetched 2026-12-25):** limits as listed in §3. F4 and F5 refer to it.

## 6. Not checked

- 3D check of keep-outs and fields of view against the STEP case files.
- Espressif's hardware design guideline and the SHT4x datasheet text (downloads refused).
- Radar module current profiles, and the panel boost loop against Good Display's reference layout (L2/Q1/D2 to D4
  appear compact: EPD_SW is 0.3 mm × 6.4 mm).
- Acid traps, 45° corners and via-row tidiness across the whole board. `audit_pcb.py` was not supplied; I did only a
  visual sample on the renders and saw no acid traps there.
- **Outside my area, for the assembly reviewer:** CPL rotation and offsets. J1, J5, SW1, SW2, U4 and U11 have CPL
  positions that differ from the footprint origins (e.g. U4 x 116.045 against 113.05; J1 y −89.406 against −90.8),
  probably body-centre offsets for JLCPCB, but not verified.
