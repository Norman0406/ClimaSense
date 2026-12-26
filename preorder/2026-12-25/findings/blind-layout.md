# Blind review 91c4ccf0: ClimaSense 2.0 layout (current paths, ground, decoupling, return paths, crosstalk, antenna, thermal, tidiness)

Reviewer: review sub-agent, 2026-12-25. Scope as in `BRIEF.md` ("Your area" plus checklists 6 and 7).

## 0. Inputs, inherited hints, missing inputs

- Used: `CONTEXT.md`, `hardware/` (board, schematic export lists, rules), `fab/gerbers/`, `order/ORDER.md` and its PDF,
  `mechanical/DIMENSIONS.md` and the panel specification, `firmware/` (I2C/I2S rates, sensor modes only).
  Nothing outside this folder was opened. No subagents were used.
- Inherited hints: none. The automatically loaded `AGENTS.md` holds process rules only; the lead's message held no
  engineering content. No earlier conclusions were seen.
- Missing inputs:
  - The checklist names `check_pcb.py --require-routed` and `audit_pcb.py`. Neither is in the folder. I used KiCad 10.0.8
    `kicad-cli pcb drc --schematic-parity --refill-zones` on a copy in `scratch/drc/`, plus my own pcbnew scripts in
    `scratch/scripts/` (geometry dump, islands, crosstalk, tidiness, silk, antenna probe, Gerber point test).
  - No Hi-Link LD2412 or LD2410S documents, so radar current and the radar's cover requirements are not known.
  - The SHT4x datasheet download failed (the server returned an XML error page instead of the PDF). The SHT45 statements
    below are about layout only.
  - I did not open the case STEP files in 3D. The case geometry comes from `DIMENSIONS.md` only.
  - No board exists, so there are no measurements.
- Coordinates: "board" = the `DIMENSIONS.md` frame (mm from the antenna end and the top edge). KiCad absolute = board + (100, 60).
  Board file: `hardware/climasense.kicad_pcb`. Its GND zones start at lines 41380 (F.Cu) and 44210/44241 (B.Cu).

## 1. Intended operation, as far as it matters to this area

USB-C J1 delivers VBUS to the eFuse U15 (TPS259474L). U15 provides UV/OV protection, a dV/dt start (C43/R43) and a
current limit set by R42 = 1.65 kΩ. Its PG output drives BUCK_EN. U15 OUT is +5V, which feeds:
- U2 (TPS62932, RT tied to GND, so 1.2 MHz) to make +3V3 for the module U4, LED D1, the panel boost through F1 0.1 A, the
  radar 3V3 switch U14 and U16;
- U3 (SGM2210-3.3 LDO, enabled by SENS_EN) to make +3V3_SENS for all sensors;
- U13 (TPS25200) to make RADAR_5V.

Start-up: the eFuse ramps VBUS onto +5V, PG enables the buck, and the TLV803 supervisor U16 releases EN through R53, with
R6/C48 at the module pin. Recovery after an over-current: the latching eFuse version stays off until the supply is cycled.

| Load / limit | Value | Source |
|---|---|---|
| U15 over-current threshold, R_ILM = 1.65 kΩ | 1.80 / 2.03 / 2.20 A (min / typ / max) | TPS25947 SLVSFC9C (rev. May 2026), Electrical Characteristics, "ILIM ... RILM = 1.65k" |
| U15 current monitor gain | 165 / 182 / 200 µA/A | same table, G_IMON |
| ESP32-C6-WROOM-1 peak current | 382 mA (802.11b, 20.5 dBm) | ESP32-C6-WROOM-1 datasheet v1.4, Table 6-4 |
| SCD41 peak current at 3.3 V | 175 typ, 205 max mA (sustained) | SCD4x datasheet v1.7, Table 4, p. 4 |
| SCD41 unloaded supply ripple | ≤ 30 mV p-p, i.e. the change caused by other loads | same, Table 4 and note 10, p. 4–5 |
| I2C | 275 kHz (100 kHz in low-power mode) | `firmware/components/sensors/include/sensors/devices.h:26-31` |
| I2S BCLK | 32-bit slots, 16 or 48 kHz → up to ≈ 3.07 MHz | `microphone.cpp:72-82`, `settings.h:55` |

## 2. Findings

### A1 — Ground copper on both layers under the module's PCB antenna (A: design failure, keep-out wrong)

- Anchor: U4 ESP32-C6-WROOM-1 at KiCad (113.05, 77.0), rotation 90° (`climasense.kicad_pcb` line 22106). The footprint's
  `Cmts.User` antenna box is local y −12.75…−6.75, which is board x 0.3–6.3, y 8–26. The GND zones on F.Cu and B.Cu
  (outline board (1,1)–(90.75,33), lines 41380 and 44210) fill that box. They cover 95.4 mm² of its 113.4 mm² on each
  layer; the rest is the 1 mm edge margin. The ordered Gerbers agree: in `fab/gerbers/climasense-F_Cu.gtl` and `-B_Cu.gbl`
  the points (2,10), (3.5,17), (5.5,24), (6,12) and (1.5,20) all lie inside a copper region. No rule area covers the
  antenna, and the footprint has no keep-out zone.
- Source: ESP32-C6-WROOM-1 datasheet v1.4, §3.1 (p. 10, "Keepout Zone" drawn over the antenna) and Fig. 11-1 (p. 44,
  "Antenna Area", 6 mm). ESP32-C6 Hardware Design Guidelines (release master, 14 Dec 2026), §1.4.7, pp. 23–25 and
  Figs. 23–25. The guidelines say to put the antenna outside the base board, or at its edge with the base board cut away
  below and beside it, and to keep ≥ 15 mm clearance inside the housing. Requirement versus example: the keep-out over
  the antenna is part of the module drawing and is a requirement. The cut-outs and placement figures are recommendations.
- Effect in intended use: the antenna sits about 1.6 mm (board thickness) over a ground plane, plus a top-layer plane
  directly under it. This detunes the antenna and cuts its radiation. Expect much shorter Wi-Fi/BLE range, up to failure
  to join or hold the access point across a room. This is harmless loss of function, not a hazard: no current, voltage or
  heat changes. It is a shared design defect, so both units have it.
- Evidence against: none in the files. The pour is the board-wide default (it also runs to 1 mm from every other edge).
  Placement is otherwise as recommended: the antenna is at the short board edge (module edge at x 0.3), and there are no
  tracks or vias under it. I checked that no via has x < 7 and no track has x < 6.6.
- Recovery after assembly is not practical. The F.Cu copper lies under the soldered module. B.Cu copper could be scraped
  off by hand, but that is a partial and uncontrolled fix.
- Prototype test: an RSSI or throughput check would show it, but only after the order. A fix in the files costs nothing.
- Smallest correction: add a rule area (no copper fill, no tracks, no vias) on F.Cu and B.Cu from the board edge to
  x = 6.6 over the full height y 0–34 (KiCad x 100–106.6). Then refill and regenerate the Gerbers.
- Side effects checked: nothing is routed there. H1 and H2 are NPTH without copper (`MountingHole_3.2mm_M3`). LED D1 and
  its tracks start at x ≥ 6.87. The GND stitching vias nearest the new pour edge stay (x ≈ 7.5). The module pads are
  unaffected: pins 1 and 28 sit at x 7.79. Silkscreen "ClimaSense / Rev 2.0 / Up" on B.Silk under the antenna is ink only
  and can stay.

### B1 — The antenna's surroundings in the installed case are inside Espressif's 15 mm clearance (B: margin / range)

- Anchor: `DIMENSIONS.md` PANEL [12.5, 2.0, 71.7, 31.2] at z 4.75–5.75. The e-paper panel ends 6.2 mm from the antenna box
  and lies about 1.5 mm above the module top. KEYHOLES_X 18.0 puts a wall screw behind the module, about 12 mm from the
  antenna, and the wall itself is about 7 mm behind the board (Z_BACK −6.6). The case wall at X0 = −0.3 is PETG.
- Source: HDG §1.4.7, p. 24 ("A clearance of at least 15 mm is recommended in all directions").
- Effect: further range loss when mounted on a wall, especially masonry, metal studs or cables. This is loss of function
  only. It cannot be fixed within the 127 × 34 mm outline and the panel position, which are product requirements.
- Check (after A1 is fixed): log the RSSI the firmware sees (ESP-IDF) at the intended spot, first on the desk stand and then
  on the wall. Accept or move the access point. No change to the design is proposed.

### B2 — Sensor end has no reference plane; long, tightly coupled I2C/I2S runs (B: margin; no failing case computed)

- Anchor: both GND zones stop at board x = 90.75, so x 90.75–127 has no pour on either layer. The scan
  (`scratch/scripts/xtalk.py`, same layer, edge gap ≤ 0.5 mm) found these parallel runs:
  - I2C_SCL / I2C_SDA, 143.8 mm at 0.20 mm gap on B.Cu, e.g. from board (105.2,1.6) and along y≈1–2 and x≈114;
  - MIC_SD / MIC_WS, 85.8 mm at 0.20 mm (B.Cu, from (13.5,27.9));
  - MIC_SCK / MIC_SD, 64.0 mm at 0.20 mm (B.Cu bottom edge, y≈32–33.5);
  - I2C_SDA / MIC_WS, 64.7 mm at 0.20 mm (B.Cu).
  The EMC analyser gives I2C SCL and SDA 36 % and 42 % reference-plane coverage. Sensor returns run on 0.2–0.4 mm GND
  tracks: F.Cu at y 15 and y 31.7, B.Cu at y 31.7.
- Calculation: the worst coupled glitch is from a fast falling SCL edge (open-drain, ns) onto SDA held high by 2.2 kΩ.
  Taking the capacitive coupling ratio as ≤ 0.3 without a plane, the dip is ≤ 1 V from 3.3 V, i.e. ≥ 2.3 V. The VIL limit
  is 0.3·VDD ≈ 1.0 V (SCD4x Table 4), and VIH is about 0.7·VDD ≈ 2.3 V, so the margin is thin but the dip does not cross VIL.
  SCK-to-SD near-end crosstalk at the MCU, with R29 100 Ω source series and a ≈ 1.3 ns pulse, is ≲ 0.3–1 V on a low SD;
  VIL is 0.8 V. The worst case is close to that threshold on the 33.2–33.5 mm stretches outside the F.Cu pour (which ends
  at y = 33). Rise-time check: 0.847 · 2.2 kΩ · ≈ 70 pF ≈ 130 ns, well under the 300 ns fast-mode limit.
- Effect if it happened: CRC or NACK errors on I2C, or wrong sound levels. That is harmless loss of function in both units.
- Evidence against: Sensirion sensors check a CRC on every word, the ESP32 I2C has a glitch filter, the series resistors
  R29/R30/R47 are in place, and the coupled pulses last ns, far shorter than one bit.
- Check (no oscilloscope available): run the firmware at 275 kHz I2C with 48 kHz I2S for ≥ 1 h with the radar fitted, and
  count I2C CRC/NACK errors in the log. Any error → use the existing 100 kHz bus setting (`kRev1SensorBusHz`). That is a
  net benefit and needs no hardware change.
- Rejected: pouring copper into the sensor chamber. It would undo the deliberate thermal isolation (see §4).

### B3 — +5V copper at the eFuse limit: two single 0.3 mm vias in series and 0.3–0.4 mm tracks (B: margin; not a hazard)

- Anchor: from U15 OUT (pad 6, KiCad (142.0, 84.65)) the +5V net runs over a 0.3 mm track (142.0, 82.7–86.2) to one via
  at (142.0, 82.7). It then runs on B.Cu 0.4 mm to one via at (142.7, 77.1), and from there feeds C1, C37, D6 and U2 VIN
  (the last 1.16 mm at 0.3 mm). The U3 and U13 feed is 0.4 mm and 21.3 mm long along board y = 30.
- Trigger: a fault below the limit on +5V, for example a cracked MLCC (C1, C3, C34, C37, C44), D5, or U2 or U3 failing
  short. It draws up to I_LIM max 2.2 A continuously without tripping.
- Calculation, IPC-2221 external, 1 oz, conservative: 0.4 mm at 2.2 A gives ΔT ≈ 37 K. 0.3 mm gives ≈ 59 K, but those
  stretches are ≤ 3.5 mm, lie mostly over the 0.3 × 2.4 mm pad and are heat-sunk. One 0.3 mm via with 18–25 µm plating,
  1.6 mm long, gives ≈ 28 K.
- Harm bound: 2.2 A × 5 V = 11 W goes mainly into the faulty part, not the copper. The copper stays below FR-4 limits. The
  eFuse limit and timer bound currents above I_LIM. The below-limit case is what `CONTEXT.md` assigns to the future IO2
  current monitor, so it belongs to the circuit/safety review. Exposure starts only with unattended use, after the later
  release.
- Correction (cheap, optional): add a second via next to (142.0, 82.7) and next to (142.7, 77.1). No effect on normal use.

### B4 — J1 shell-leg plated rings 0.20 mm (B: yield)

- Anchor: J1 SH pads 1.00 × 2.10 / 1.80 mm around 0.60 × 1.70 / 1.40 mm plated slots, giving a 0.200 mm ring at
  KiCad (128.72, 91.88), (128.73, 87.67), (137.37, 87.67) and (137.38, 91.88).
- Source: JLCPCB PCB capabilities page (fetched 2026-12-25, `scratch/dl/jlc/`): "PTH annular ring … 2-layer 1 oz:
  recommended 0.25 mm, absolute minimum 0.18 mm".
- Assessment: the ring meets JLCPCB's minimum but not its recommendation. The order notes ask JLCPCB to keep these rings.
  I did not compare them against the HRO drawing (assembly area). Action: none, except to watch the "confirm production
  file" step for a DFM remark.

### C1 — USB D+/D− routing (C)

- Anchor: D+ has 5 vias, at board (24.3,24.3), (33.0,25.3), (34.0,23.8), (30.8,22.8) and (30.8,21.3). D− has 2, at (23.03,24.3)
  and (33.15,21.15). Lengths are D+ 24.95 mm and D− 24.34 mm, so the skew is 0.6 mm ≈ 4 ps. D+ runs through U1's pad.
  D− leaves for the module at its via (33.15,21.15), 1 mm before U1 pin 1 (33.15,20.1), so U1 sits on a 1 mm stub.
  Width and gap of 0.2/0.4 mm on 1.6 mm FR-4 are not 90 Ω.
- Source: HDG §1.4.8, p. 24 (90 Ω ± 10 %, minimise vias, ground vias at each transition).
- Assessment: the ESP32-C6 USB Serial/JTAG is full speed (12 Mbit/s, edges ≥ 4 ns), so none of this matters at that rate.
  Recommendation: on a later revision, route D− through U1's pad as D+ is. No change for this order.

### C2 — Return of the buck's bulk input capacitor C1 runs through vias (C)

- Anchor: the GND of C1 (pad 2, board (38.59,18.7)) is tracked to U2 pin 1 (RT, not power ground) and reaches U2 pin 4
  (GND) only through F.Cu island 13 (2 vias), B.Cu and island 19 (2 vias). The 100 nF C37 is close: VIN 1.16 mm, and its GND
  is tracked straight to pin 4.
- Source: TPS62932 SLUSEA4D §12.1, p. 40 ("Place a 0.1-µF ceramic … as close as possible to VIN and GND pins").
- Assessment: the high-frequency loop meets TI's text, so only the bulk loop is longer. Low impact at 5 V in and
  ≤ 0.3 A in. No change.

### C3 — Panel high-voltage rails closer than IPC-2221B guidance (C)

- Anchor, F.Cu: EPD_VGH (≈ +20 V) runs 0.30 mm from EPD_VSL (−15 V, panel spec p. "8Eh/VSL POR −15 V") near board
  (59.5,12.5). EPD_VGH and EPD_VGL are 0.40 mm apart on B.Cu at (59.7,11.3). The GND zone keeps 0.20 mm from VGH.
- Source: IPC-2221B Table 6-1, B4 (coated, external): 31–50 V → 0.4 mm and 16–30 V → 0.25 mm. These values are quoted
  from memory; the standard is not freely available and I did not re-check it.
- Assessment: the panel's charge pump has very little energy and the board is coated with solder mask indoors. This is a
  consistency and reliability guideline, not a hazard. Option for the next revision: widen to 0.4 mm and set a net-class
  clearance for the EPD_V* nets.

### C4 — Track tidiness (C)

From `scratch/scripts/tidy.py`:
- There are no off-45° segments.
- 9 right-angle corners are away from pads: +3V3_SENS at board (106.5,23.5), (108.4,25.2), (107.5,26.4) and (105.6,24.7);
  GND at (38.59,17.8) and (108.4,24.7); SGP_VDD at (124.0,9.3); EPD_RST at (26.2,19.7) on B.Cu; EPD_3V3F at (49.6,21.4).
- 13 width steps are away from pads. The one that matters is a 0.15 mm neck in the SCD41 VDD–VDDH link:
  +3V3_SENS (106.2,9.8)–(106.7,10.3) sits inside a 0.3 mm run.
- 46 segments are shorter than 0.15 mm, i.e. jogs. Examples: +3V3 (35.26,12.0)–(35.26,12.015) is 15 µm, GND
  (118.8,1.415)–(118.8,1.4) is 15 µm, and GND (37.17,16.17)–(37.2,16.17) is 30 µm.
- One kind of net uses several widths: GND tracks 0.15–0.6 mm, +3V3_SENS 0.15–0.4 mm, +5V 0.2–0.6 mm.

Clean these up on the next revision. None of them is electrical.

### C5 — Test pads and silkscreen (C)

- There are no test pads for RADAR_3V3, BUCK_EN (eFuse PG) or IN_LIM. IN_LIM is the eFuse current monitor:
  V_ILM = I · 182 µA/A · 1.65 kΩ ≈ 0.30 V/A. With only a multimeter at bring-up, the R42 pads (top side) can be probed
  instead. Next revision: add a test pad on IN_LIM.
- The test pads on B.Cu are not on a common grid. The label "SCK" at board (50.2,15.5) is 2.0–2.6 mm from TP11 (DC), TP6
  (MOSI) and TP5 (SCK), so it is ambiguous.
- Silkscreen uses two text classes, 1.0/0.15 mm (test-pad labels) and 1.1/0.19 mm (part labels), and 0.15 mm lines. All are
  within JLCPCB's limits (line ≥ 0.15 mm, height ≥ 1.0 mm). No silkscreen comes within 0.15 mm of any mask-opened pad
  (`silkpad.py`).

### C6 — SGP41 VDDH capacitor reached through two vias (C)

- Anchor: from U7 pin 5 (board (121.45,9.3)) to C12 (123.42,7.9) the path runs over via (122.3,8.8), B.Cu 0.6 mm, via
  (122.7,7.6) and back to F.Cu. That is ≈ 2.5 mm with two vias.
- Assessment: the load is a steady heater current of a few mA, so this is low impact. Next revision: route on F.Cu directly.

### C7 — For the circuit reviewer, outside my area: IO2/C49 behind R22 on the ILM pin

- The ILM trace itself is short (/IN_LIM 4.65 mm), and the 56 mm BOARD_ID route has no aggressor running parallel for
  ≥ 3 mm. That meets TI's "< 50 pF on ILM" note (SLVSFC9C §7.3.6, p. 35).
- However, C49 (100 nF) behind R22 (4.7 kΩ) lowers the effective R_ILM to 1.65 k ∥ 4.7 k ≈ 1.22 kΩ for events shorter than
  τ ≈ (4.7 k + 1.65 k) · 100 nF ≈ 0.6 ms, i.e. about 2.7 A instead of 2.0 A, including at start-up. Please assess this in
  the circuit review.

## 3. EMC analyser (kicad-happy `analyze_emc`, CISPR 32 B): triage of all 66 findings

| Rule (count) | Triage |
|---|---|
| GP-001 (30) | Real for I2C, MIC and RADAR lines in the sensor end and along the bottom edge (see B2). The others (USB_DAMP, DAMP_PAIR, MIC_SD_SRC, EPD_PUMP, IN_UV, the CC lines, the panel rails) are short, DC or slow nets, so there is no fast return-current concern. USB_DP/MIC_SCK_MCU crossings are short; see C1. |
| RP-001 (21+) | Layer changes without a GND via within 1 mm. GND vias are dense (169, pitch ≈ 4–5 mm), so this matters only for USB, which is full speed (C1). No action. |
| SW-001 / EE-002 (4) | The tool assumed 2.2 MHz. With RT tied to GND, U2 runs at 1.2 MHz (TPS62932 Table 5-1, RT pin). The hot loop is small (C37, SW trace 2.1 mm × 0.5 mm, shielded XAL4020). Informational. |
| CK-002/003 (4) | Long MIC_SCK (100 mm) and EPD_SCK near J5. B2 covers MIC_SCK. EPD_SCK is short-lived (refresh only). Informational. |
| IO-001/002 (4) | J5 and J6 are internal connectors (panel FPC, radar), and the ground pins are fixed by the panel. Accepted. |
| BE-002, EE-001 (2) | Edge-pour gaps at the sensor end are intentional for thermal isolation. Cavity resonances are informational. |

Pre-compliance testing is out of scope for 2 prototypes, and there is no lab.

## 4. Thermal path to the humidity sensor (installed: wall, landscape, sensor end at the right, top edge up)

- Heat sources (estimates): module U4 about 0.1–0.3 W average at board x 0–26; buck U2 0.15 W (analyser); LDO U3
  (5 − 3.3) V × ≈ 20 mA average ≈ 34 mW (the analyser's 0.187 W assumes a much larger load); radar on J6 at x 78–98
  (current unknown, a gap); SCD41 ≈ 50 mW average in periodic mode (3.3 V × 15 mA); SGP41 heater a few mA.
- Found right:
  - The GND pours stop at x 90.75, so no copper plane conducts heat into the chamber.
  - The board slots (x 100–101.5, y 3–14.5 and 19.5–31) leave three bridges about 11 mm wide in total. Only 0.2–0.4 mm
    tracks cross them. Estimate: FR-4 ≈ 280 K/W in parallel with the tracks, ≈ 100 K/W overall.
  - SHT45 U5 sits on a tongue (board x 118–127, y 15.5–25.5) joined by a 4 mm neck at x 116.5–118, y 21.5–25.5, about
    2600 K/W through FR-4. Only 0.2 mm tracks enter it, coming from the BMP581 and microphone area, which has no heat source.
  - In the installed orientation the SCD41 (y 2–13) and SGP41 (y 9) sit above U5 (y 18–20), so their warm air rises away.
    The radar and module are to the side, not below.
  - The board slots match the case's TONGUE_CUTOUTS and SLOT_X.
- `analyze_thermal` result: score 100; U3 Tj 72 °C, U2 48 °C. It does not model the sensor chamber, so it adds nothing to the
  SHT45 question.
- Missing evidence (not a defect): the real temperature offset of U5 in the closed case. Check: after ≥ 2 h powered in the
  closed case on the wall, with Wi-Fi active and the radar fitted, compare the SHT45 and SCD41 temperatures with an
  independent thermometer next to the vents. Repeat without the radar. Use the result for the firmware offsets. The
  firmware sets the SCD41 offset to 0 (`sensor_task.cpp:356`).

## 5. Datasheet and limit findings

| Part / item | Value or bound | Conditions | Source | Result |
|---|---|---|---|---|
| U4 antenna keep-out | 6 mm antenna area, no copper | — | WROOM-1 v1.4 §3.1 p. 10, Fig. 11-1 p. 44 | **Violated (A1)** |
| U4 clearance in housing | ≥ 15 mm all directions | recommendation | HDG §1.4.7 p. 24 | Not met (B1) |
| U4 supply | 3.0–3.6 V, ≥ 0.5 A source; 382 mA peak | — | WROOM-1 v1.4 §5, Table 6-4 | Copper 0.6 mm, ≈ 35 mm long, ≈ 33 mΩ → 13 mV at 382 mA; C5 22 µF + C6 100 nF 2 mm from pin 2: **match** |
| U4 USB | 90 Ω ± 10 %, few vias, GND vias | recommendation | HDG §1.4.8 p. 24 | Not met; irrelevant at full speed (C1) |
| U2 layout | 0.1 µF close to VIN/GND; short wide SW; FB away from SW; separate VOUT trace to FB | — | TPS62932 SLUSEA4D §12.1 p. 40 | C37 1.16 mm with direct GND; SW 2.1 × 0.5 mm; FB top resistor tapped at (30.0,16.4) by its own 0.2 mm trace: **match**; bulk loop C2 note |
| U2 frequency | RT to GND → 1.2 MHz | — | TPS62932 Table 5-1 (RT pin) | Used for the EMC triage |
| U2 copper | TI recommends 2 oz | recommendation | §12.1 p. 40 | 1 oz ordered; currents ≤ 0.4 A, so accepted |
| U15 I_LIM, R_ILM = 1.65 kΩ | 1.80 / 2.03 / 2.20 A | — | SLVSFC9C Elec. Char. | Copper sized for it (B3) |
| U15 ILM pin capacitance | < 50 pF | for stability | SLVSFC9C §7.3.6 p. 35 | Layout match; C49 note for the circuit review (C7) |
| U15 G_IMON | 182 µA/A typ | 0.5–5.5 A | SLVSFC9C Elec. Char. | Used in C5 |
| U6 SCD41 supply | 2.4–5.5 V; 205 mA peak; ≤ 30 mV change from other loads; VDD and VDDH joined near the sensor | — | SCD4x v1.7 Table 4, p. 4–5 | Loop ≈ 0.12 Ω → ≈ 25 mV own drop (allowed). Other loads on the shared trunk are < 5 mA → < 1 mV. VDD/VDDH joined under the part: **match** |
| U6 temperature offset | default 4 °C, set per design-in | — | SCD4x v1.7 §3.7 | Firmware writes 0; offset measurement missing (§4) |
| JLCPCB track/space | ≥ 0.10 mm 1 oz | — | JLCPCB capabilities (2026-12-25) | Board min 0.15/0.15: match |
| JLCPCB via | 0.15/0.25 mm min (2-layer) | — | same | 0.3/0.6 mm: match |
| JLCPCB PTH ring | min 0.18, rec. 0.25 mm | 2-layer 1 oz | same | J1 0.20 mm (B4); J6 0.30 mm: match |
| JLCPCB PTH / via hole to track | ≥ 0.28 / ≥ 0.20 mm | — | same | Rules 0.28 / 0.25; DRC clean: match |
| JLCPCB copper to routed edge or slot | ≥ 0.20 mm | — | same | Rule 0.30; DRC clean: match |
| JLCPCB mask dam | ≥ 0.10 mm (green, 1 oz) | — | same | 0.15 mm dams kept per order: match |
| JLCPCB silkscreen | line ≥ 0.15 mm, height ≥ 1.0 mm, ≥ 0.15 mm from pads | — | same | 0.15 lines, 1.0/0.15 and 1.1/0.19 text, no pad within 0.15 mm: match |
| Rejected option | copper pour in the sensor chamber for EMC | — | — | Rejected: undoes the thermal isolation (B2, §4) |

## 6. Checked and found right

- KiCad DRC with zone refill and schematic parity: 0 errors, 0 unconnected items, 0 parity problems. There are 138
  `lib_footprint_mismatch` warnings, all "local override" (modified library footprints), which are not electrical.
- Ground: F.Cu and B.Cu pours carry 169 GND vias. Small islands on a single via carry only spoke-less slivers or signal-pad
  grounds with little current (C48, R2, R19, J5 pins 8 and 17). No power-path island hangs on one via. The two big B.Cu islands overlap and are stitched. The sensor-end ground
  joins the main pour twice: F.Cu y 15, and F/B.Cu y 31.7.
- Decoupling: every sensor and IC supply pin has its capacitor within ≈ 1–2.5 mm. Examples: C8–U5 1.5 mm, C31–U12 1.3 mm,
  C30–U11 2 mm, C14/C13–U8, C10–U6 pin 19 2 mm, C40–U14 1.05 mm, C34–U13 1.3 mm, C7–U16 1.5 mm, C48–U4 EN 2 mm. The SCD41's
  4.7 µF C9 sits 13 mm away but with tightly paired VDD/GND tracks, which is fine for a sustained 175 mA load.
- Supply dips against reset: U16 (3.0 V) taps the buck output at C7. The module's 13 mV copper drop is outside its sense
  path. Nominal output is 0.8 · (1 + 470/150) = 3.307 V.
- Switching stages: L1 is a shielded XAL4020 with a 2.1 mm SW trace. The panel boost L2/Q1/D2 loop is compact
  (EPD_SW ≤ 2.3 mm segments). No switching node runs parallel to any sensitive line (crosstalk scan).
- Sensitive and strap lines (EN, BOOT, BOARD_ID/IN_LIM, CC_SENSE, BUCK_FB, IN_UV/IN_OV, PG_SENSE): no AC aggressor runs
  parallel for ≥ 3 mm at ≤ 0.5 mm gap. EN has C48 10 nF at the pin.
- Current paths at normal load: +3V3 module feed 0.6 mm; VBUS 0.6/0.7 mm from both J1 VBUS pairs; RADAR_5V 0.3 mm and
  RADAR_3V3 0.4 mm. All are adequate.
- Mouse-bite and edge notes in the order PDF agree with the copper-to-edge geometry (0.3 mm rule, tracks 0.7 mm inside).

## 7. Could not check

- The radar current and Hi-Link's cover or field-of-view guidance for the 0.9 mm PETG plate.
- The SHT4x datasheet contents.
- 3D antenna and radar clearances against the STEP models.
- IPC-2152 charts (I used the IPC-2221 formula instead).
- The JLCPCB slot-width and NPTH-size minimums (not extracted from the page).
- Any measurement.

## Summary by priority

A: 1 (A1). B: 4 (B1–B4). C: 7 (C1–C7, C7 being a note for the circuit review).
