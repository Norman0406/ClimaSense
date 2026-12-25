# Blind review result: current paths, ground, decoupling, return paths, crosstalk, interference, antenna, sensor thermal, consistency

Reviewer area (BRIEF.md): current paths, ground, decoupling, return paths, crosstalk,
interference, antenna, thermal against the humidity sensor, consistency and tidiness.
Candidate: `hardware/climasense.kicad_pcb` (KiCad 10.0.8, 2 layers, 1.6 mm, 1 oz, ENIG, 127 × 34 mm,
origin (100, 60)). All coordinates below are absolute board mm, with y increasing downwards. In the
installed orientation (wall, landscape, components facing the room, USB at the bottom), lower y means up.

**Summary: 0 A, 4 B, 9 C.** Within this area I found no hazard, no wrong land and no
design failure. The B findings are margins and missing evidence that a safe prototype test can resolve.

## 0. Inherited hints, missing inputs, method

- **Inherited hints.** AGENTS.md, which loads automatically, holds no engineering hints. CONTEXT.md states the
  IO2/BOARD_ID dual-use intent: firmware reads the eFuse current and switches off, so that a fault below the
  hardware limit does not heat an unattended unit. I treated this as the designer's claim, not as evidence.
- **Missing inputs.**
  - `check_pcb.py` and `audit_pcb.py`, named in the checklist, are not in the folder.
  - There are no bench measurements, scope captures or thermal images.
  - There is no case STEP for a 3D antenna check. Only the numbers in `mechanical/DIMENSIONS.md` were available.
- **Source gaps.**
  - docs.espressif.com refused TLS. I used the same Espressif HDG source from
    github.com/espressif/esp-hardware-design-guidelines (`en_pcb-layout-design.rst`, module clearance figure).
  - I did not fetch the HLK-LD2412 datasheet. Radar dissipation of about 0.4–0.5 W is an assumption.
- **Method.**
  - KiCad DRC with schematic parity ran on a copy.
  - I repeated DRC with JLCPCB-tightened rules.
  - pcbnew scripts covered per-net width, length and vias; resistance-weighted shortest paths for every
    supply; GND pour islands and the vias that link them; reference-plane coverage per signal; decoupling
    distances; silkscreen; and track geometry.
  - I ran kicad-happy `analyze_emc` (CISPR B, with `--full`) and `analyze_thermal`.
  - Primary datasheets: TI TPS25947 (SLVSFC9C), TPS62932, TPS25200, TLV803E; Espressif ESP32-C6-WROOM-1
    v1.4 and HDG; Sensirion SCD4x v1.7, SHT4x V7.3, SGP41, SGP4x design-in guide, and Humidity &
    Temperature Design Guide v2 (Mar 2024); JLCPCB PCB capabilities page.
  - Scripts and outputs are in `scratch/`.
- **Calculation basis.**
  - 1 oz copper is 0.5 mΩ/sq. A 0.3 mm via is 1.5 mΩ.
  - Temperature rise uses IPC-2221 external-layer curves as a conservative bound. IPC-2152 gives lower
    rises for short segments that sit near copper and pads.

## 1. Intended operation assumed

- USB-C 5 V feeds U15 TPS259474L, a latch-off circuit breaker. R42 1.65 kΩ sets ILIM to 1.8 / 2.03 / 2.2 A
  (min / typ / max). ITIMER is C50 1 nF, about 0.8 ms.
- U15 drives +5V, which feeds:
  - U2 TPS62932 at 1.2 MHz (RT = GND), producing +3V3 for U4 ESP32-C6, the EPD and U14.
  - U3 SGM2210, producing +3V3_SENS for the sensors.
  - U13 TPS25200, switching RADAR_5V.
- Estimated normal peak input current is about 0.62 A: the buck about 0.31 A at 5 V, the SCD41 205 mA peak, and the radar about 0.1 A.
- Signal frequencies (firmware): I2C 275 kHz, I2S BCLK 1.024 MHz (3.072 MHz at 48 kHz), EPD SPI 4 MHz, USB full speed.

## 2. Findings

### B1 — Reset threshold margin against +3V3 dips during Wi-Fi TX (missing evidence)
- **Anchor.** U16 TLV803EA30DBZR (`climasense.kicad_pcb:24252`, at 130.6, 66.65), pin 3 VDD on +3V3, with
  RESET driving U4 EN. The +3V3 source is U2 TPS62932 (`:12781`) with an FB divider of 383 Ω / 120 Ω.
- **Source and calculation.**
  - TLV803E datasheet, Table 12-1: code 30 sets VIT- = 3.08 V. The electrical-characteristics table gives
    threshold accuracy of ±2% max, so VIT- can be as high as 3.142 V. Hysteresis is about 1.2%.
  - TPS62932 datasheet: VFB is 788–812 mV over 0–85 °C. Vout = VFB × (1 + 383/120) = 3.30–3.40 V,
    or about 3.29–3.42 V with 1% resistors.
  - The copper drop L1:2 → U16:3 is 13 mV or less at peak.
  - Worst-case headroom is therefore about 0.13 V for the load-step dip when the ESP32-C6 starts a TX burst
    (about 0.3–0.35 A step).
  - The TPS62932 datasheet design example (§10.2.2.8) quotes about 250 mV for a 1.5 A step. Scaled to
    0.35 A this gives roughly 60 mV, but output capacitance here is smaller: only C2 22 µF at the buck plus
    C5 22 µF at the module, both 0805 parts derated at 3.3 V. Margin is plausible but unproven.
  - The A30 threshold choice itself is correct. It keeps the module above its 3.0 V minimum (min VIT- = 3.018 V).
- **Exposure.** Both prototypes, from the first Wi-Fi use.
- **Effect.** Spurious resets: a harmless loss of function, which recovers by itself.
- **Smallest check.** No scope is available, so:
  1. Run 1 h of continuous Wi-Fi TX (iperf or repeated MQTT) with the EPD refreshing and the radar on.
  2. Log `esp_reset_reason()` and count resets.
  3. Expect zero unexpected EXT/POWERON resets. A DMM min/max reading at TP2 adds a coarse check.
- **Correction, only if resets appear.** Add a second 22 µF on +3V3 at C2, or raise the set point to about
  3.40 V. That still stays below the 3.6 V module maximum.

### B2 — Antenna clearance is below Espressif's guidance (Wi-Fi margin)
- **Anchor.** U4 ESP32-C6-WROOM-1 (`:22141`). The antenna end sits in the notch at x 100–106.3, y 67–87.
  - The "Antenna keep-out" rule area covers F.Cu and B.Cu (`:44925`). The footprint keep-out covers
    100.3–106.3 × 68–86. Pours start at x 107.1.
  - FR4 strips 7 mm wide remain beside the antenna, about 1 mm from it, on both sides (y 60–67 and 87–94).
    They carry NPTH H2 (`:7633`) and H1 (`:13273`).
  - Case (DIMENSIONS.md): ANTENNA_NOTCH [-1, 7, 6.3, 27]. PANEL starts at x = 12.5 relative, which is
    6.2 mm from the antenna, with a frame height of 4.75 mm and a 2 mm PETG wall nearby.
- **Source.** Espressif HDG, `en_pcb-layout-design.rst`, section "Positioning a Module on a Base Board", and the
  module-clearance figure:
  - The antenna should overhang the board edge, or have at least 15 mm of clear area on each side.
  - The feed-side board edge should be no more than 2 mm away.
  - Housing material and metal should stay at least 15 mm from the antenna.
  - The design meets the "no copper under the antenna" and "edge placement" parts. It does not meet the 15 mm
    lateral clearance: about 1 mm to the FR4 strips and about 6 mm to the EPD panel and frame.
- **Effect.** Reduced and detuned radiation leading to shorter range or dropouts. This is loss of function, not a hazard. The outline is a product requirement, not a layout error.
- **Smallest check.**
  1. In the assembled case, compare RSSI at about 3 m and 10 m with an ESP32-C6 devkit at the same position.
  2. Accept the design if the difference is 6 dB or less and the link holds at the installation distance.
  3. If it fails, the cheapest change is to trim the FR4 strips beside the antenna. Note that this touches
     mounting holes H1/H2 and is a mechanical decision.

### B3 — Power traces between the eFuse and loads are narrower than the eFuse limit (fault margin, not a hazard)
- **Anchor.**
  - **+5V U15:6 → U2:3 (21.5 mΩ).** The path is F.Cu 0.3 mm at x = 142.0, y 82.7–86.2
    (`climasense.kicad_pcb:37045`), then one via, then B.Cu 0.4 mm along x = 142.7, then a single via at
    (142.7, 77.1) (`:37117`), then F.Cu 0.4/0.3 mm.
  - **VBUS left pin pair.** One via at (130.1, 79), then B.Cu 0.4 mm along y = 79, then the TP1 via. This runs
    in parallel with the right pair on F.Cu 0.6/0.7 mm.
  - **+5V to U13:6.** F.Cu 0.4 mm along y = 90 and y = 92.4, 57 mΩ.
- **Calculation (IPC-2221 external, 1 oz).**
  - At the normal peak of about 0.62 A, the rise is under 4 °C and every drop is 16 mV or less. This is fine in
    intended use.
  - In a fault that stays below the breaker limit (up to ILIM max 2.2 A, held indefinitely because no timer
    starts), the conservative rise is about 60 °C on 0.3 mm, 37 °C on 0.4 mm and 19 °C on 0.6 mm. Single
    0.3 mm vias carry the full current in series.
  - The segments are short and end on pads, so IPC-2152 rises will be lower. The bound is below FR4 Tg and the
    eFuse caps the energy, so this is not a hazard.
  - In such a fault (for example a resistive MLCC failure on +3V3 behind the buck), the failed part dissipates
    far more than the trace. The trace is not the weak link.
- **Why B.** Good practice is to size copper behind a protector for the protector's limit, so that the eFuse
  stays the defined weak element. Exposure starts only after a random part failure, and affects one unit.
- **Smallest correction.** Widen the +5V spur at x = 142 and the B.Cu run to 0.6 mm or more where space allows,
  and double the two single vias on the U2 feed (and the VBUS via at 130.1, 79). Otherwise accept the
  conservative bound and record it.

### B4 — The ILM node carries an RC network that TI does not characterise (missing evidence; mainly a schematic matter)
- **Anchor.**
  - U15 TPS259474L ILM (`:7000`, at 141.75, 84.65). R42 1.65 kΩ (`:2326`, at 146.0, 83.35) sets ILIM.
  - R22 4.7 kΩ (`:19349`, at 147.05, 83.35) runs from ILM to BOARD_ID. BOARD_ID is about 56 mm of track to
    C49 100 nF (`:18069`, at 110.98, 66.6) and U4 IO2 pin 27.
- **Source.** TPS25947 datasheet SLVSFC9C, ILM pin description and §8.4.1: keep the ILM parasitic capacitance
  below 50 pF, and route ILM away from switching signals.
- **Layout.** R22 and R42 sit at the pin, so the direct pin parasitic is small. Above about 340 Hz, however,
  C49 appears through R22, giving an effective RILM of 1.65 k ∥ 4.7 k = 1.22 kΩ. ILM transients are therefore
  filtered with a τ of about 0.6 ms. This may change the over-current timer start or the fast-trip behaviour
  by up to about 1 ms. Thermally the effect is negligible, but TI's data does not cover it.
- **Smallest check.**
  1. Apply a resistive load step on +5V to about 1.5 × ILIM.
  2. Confirm latch-off, then confirm that a load at 0.9 × ILIM does not trip.
  3. Keep IO2 configured as an input or ADC at all times.
- **Correction.** The design of this RC belongs to the schematic review. Layout-wise, R22 is placed correctly at ILM.

### C1 — J1 silkscreen sits 0.10 mm from the board edge
- **Anchor.** J1 (`:8282`). F.Silk segments at (128.35, 92.903) and (137.75, 92.903).
- **Source.** JLCPCB capabilities give a minimum silk-to-edge distance of 0.15 mm (confirmed with JLC-tightened DRC).
- **Effect.** The fab will clip these lines. Harmless.
- **Correction.** Trim the two lines or move them inward by 0.05 mm.

### C2 — Buck input bulk capacitor returns through vias
- **Anchor.** C1 22 µF (`:10325`, at 139.5, 78.7). U2 GND pin 4 sits on a 2 mm² F.Cu island with C37:2.
  C1:2 reaches it only through via (139.5, 77.8), then B.Cu island 34, then vias (137.2, 75.95) and (137.9, 75.3).
- **Source.** TI TPS62932 layout guidelines and Fig 12-2: input capacitors share top-layer GND with the IC.
  C37 100 nF sits 1.16 mm from VIN/GND and meets TI's 0.1 µF HF-cap guidance, so the high-di/dt loop is covered.
- **Correction (optional).** Give C1:2 a direct top-copper connection to the U2 GND island, or add vias next to C1:2 and U2:4.

### C3 — VBUS input capacitor pair has a long GND return
- **Anchor.** C42 + C46, each 4.7 µF, in series (2.35 µF): C42 at 140.15, 87.5 (`:9845`), C46 at 140.15, 89.7
  (`:13870`). They are about 3 mm from U15:5 IN, but the GND return to U15 GND is about 15 mm.
- **Source.** TPS25947 SLVSFC9C layout section: a 0.1 µF or larger IN cap close to the device with a short GND.
- **Effect.** The hot-plug spike, about 2 × 5 V, stays far below the 23 V IN rating. No risk.
- **Correction (optional).** Add a GND via at C46:2.

### C4 — The SHT45 tongue carries GND pour on both layers
- **Anchor.** U5 SHT45 (`:881`, at 223.8, 79) sits on the tongue at x 218–227, y 75.5–85.5. It has two F.Cu GND
  islands and a B.Cu pour, linked by 4 vias. Its only GND feed is a 0.2 mm F.Cu track.
- **Source.** Sensirion Humidity & Temperature Design Guide v2 (Mar 2024), p. 8: remove unnecessary metal near
  the sensor and keep connecting tracks thin.
- **Thermal effect.** The pour is not thermally linked to the main board, except through the thin tracks. It adds
  thermal mass and slows the response, but adds no offset.
- **Correction (optional).** Remove the tongue pours and keep only the tracks.

### C5 — Edge-bundled clocks with little reference plane (EMC margin)
- **Anchor.** A B.Cu bundle at 0.4 mm pitch runs from x ≈ 155 to 205 along the bottom edge (edge at y = 94):
  - SCL at y = 91.6, SDA 92.0, MIC_WS 92.4, MIC_SD 92.8, MIC_SCK 93.2.
  - Fraction of each net's length without GND on the opposite layer: MIC_SCK 94% of 100 mm, I2C about 73% of
    about 200 mm, WS 51%, SD 45%, RADAR_RX 74%.
- **Calculation.** Glitches stay well inside the thresholds:
  - I2C capacitive coupling is about 0.28 V against VIL 1.0 V.
  - SCK → SD backward crosstalk is about 0.1–0.2 V against about 0.8 V margin.
- **Analyzer.** kicad-happy agrees on CK-002 (long MIC_SCK), BE-002 (pour covers only 49% of the edge) and GP-001.
- **Effect.** Radiated-emission margin only.
- **Correction (zero cost).** Set the ESP32-C6 GPIO drive strength for MIC_SCK (IO4), MIC_WS (IO0) and
  EPD_SCK (IO15) to level 0–1 with `gpio_set_drive_capability`.

### C6 — Many F.Cu GND pour fragments hang on a single via
- **Anchor.** F.Cu GND has 34 islands and B.Cu 9. Islands 3–8, 11, 12, 15, 17, 18, 21–23, 26–28, 30, 38, 40,
  41 and 42 each connect through exactly one via (`scratch/` islands output). None of them carries a supply
  return that I could identify.
- **Correction.** Remove fragments under about 4 mm², or stitch them with a second via. Tidiness and EMC hygiene only.

### C7 — Track geometry details
- **Anchor.**
  - 11 segments are shorter than 0.1 mm (fragments left by the router).
  - 22 junctions meet at a 45° acute angle, mostly T-joints.
  - A +5V hairpin into U13 at (179.87, 91.4) (`:37006`, `:37053`) forms an acid-trap angle and a detour.
- **Source.** The brief's §7 quality list (acid traps, detours).
- **Correction.** Run cleanup ("Clean up tracks & vias"). Reroute the U13 entry straight.

### C8 — USB pair via count is asymmetric
- **Anchor.** USB_DP has 5 vias and USB_DN has 2. Lengths are 24.9 and 24.3 mm.
- **Effect.** At full speed (12 Mb/s) the impact is negligible.
- **Correction.** Match the via count when the pair is next touched.

### C9 — Test pads are off-grid, and RADAR_3V3 has no pad
- **Anchor.** TP1–TP38 on B.Cu are placed at irregular coordinates (for example TP30 at 160.9, 82.808 and TP29
  at 160.7, 85.34). Every other rail and bring-up signal (VBUS, +5V, 3V3, 3V3_SENS, RADAR_5V, EPD_3V3F,
  EN, BOOT, BOARD_ID, CC_SENSE, BUCK_EN) has a 1 mm pad on the back.
- **Correction.** RADAR_3V3 can be probed at J6 pin 8 from the back, which is acceptable for 2 units. A grid
  matters only for a future fixture.

## 3. Checked and found right

- **DRC.** Run with schematic parity on a copy: 0 unconnected, 0 parity errors, no exclusions.
  - 143 lib_footprint_mismatch warnings remain. CONTEXT explains them (descriptions were removed).
  - With JLC-tightened rules (silk 0.15, text 1.0/0.15, PTH annular 0.18, edge 0.3), only C1 remains.
- **JLCPCB limits (capabilities page), all met:**
  - Track and clearance 0.15 mm against JLC's 0.10 mm.
  - Vias 0.6/0.3 mm, all 276 of them.
  - PTH-to-track 0.28 mm (in the dru).
  - Via hole to track 0.2 mm; NPTH to track 0.2 mm.
  - Pad to silk 0.15 mm.
  - Text 1.0/0.15 and 1.1/0.19 mm.
  - J1 shell PTH annular ring 0.2 mm. This meets the 0.18 mm minimum but is below the 0.25 mm recommended value.
- **Supply drops at peak, all 16 mV or less:**
  - VBUS J1 → U15 10.3 mΩ; +5V → U2 21.5 mΩ, → U3 44 mΩ, → U13 57 mΩ.
  - +3V3 L1 → U4 37 mΩ.
  - +3V3_SENS → U6:7 81 mΩ, → U5 174 mΩ.
  - RADAR_5V 23 mΩ, RADAR_3V3 34 mΩ, EPD_3V3F 14 mΩ.
  - BUCK_SW is 0.5 mm wide and 2.1 mm long.
- **SCD41 supply (SCD4x v1.7, pp. 4–5):**
  - It has a separate LDO, as recommended.
  - VDD/VDDH are tied locally at U6:7 and U6:19 (27 mΩ).
  - C10 100 nF sits 2.0 mm from pin 19.
  - The 205 mA peak × about 0.08 Ω gives an IR step of about 17 mV. The ≤30 mV p-p spec covers unloaded
    supply ripple, which the LDO meets.
- **Sensor-area GND.** It joins the main board through F.Cu 0.4 mm at y = 75 and B.Cu 0.4 mm at y = 91.7.
  With only sensor currents, the GND shift is 15 mV or less, which does not matter for digital I2C sensors.
- **Decoupling distances.**
  - Capacitor to pin: C6 2.0 mm, C5 3.9 mm (U4); C37 1.16 mm, C1 4.0 mm (U2); C2 3.0 mm (L1).
  - Further distances: C11 1.55, C12 2.42, C13 3.42, C14 2.17, C8 1.5, C30 2.13, C31 1.25, C3 1.7,
    C4 1.68, C34 1.27, C40 1.05, C41 1.71, C7 1.5 and C44 2.66 mm.
  - C35 sits at J6 as the load-side cap.
  - EPD caps C17–C24 sit 2.7–9.9 mm from the J5 pins, each with a GND via within about 1.1 mm, which is
    consistent with an FPC-side reference layout.
  - D5 and C44 sit at U15 OUT.
- **Antenna keep-outs.** Copper-free on both layers across the full notch height; the feed edge is at the board edge.
- **Thermal against the SHT45 (installed orientation; heat rises towards lower y).**
  - The SHT45 at (223.8, 79) sits on a slotted tongue. Slots run at x 200–201.5 and the case partition runs at
    x 200.35–201.15.
  - The main sources are the radar (J6 at 188, 77, about 25 mm away behind the slot and partition), U2 at
    136, 77 and U3 at 169.7, 88.4. They are all left of the partition.
  - The SCD41 at (209, 67.5) and the SGP41 hotplate at (220.3, 69.3) sit above the SHT45, so their heat
    rises away from it. Pours end at x 190.8, and no firmware uses the SHT45 heater.
  - Remaining risk is only conduction through the bridges at y 60–63, 74.5–79.5 and 91–94.
  - Check after a 2 h warm-up: SHT45 T compared with the SCD41 T, or with a reference thermometer
    beside the case.
- **Track angles.** No non-45° segments. Track widths are consistent per class (0.2 signal; 0.3–0.7 power).
- **Test pads.** Every rail and bring-up signal is reachable on the back, except as noted in C9.

## 4. Datasheet findings (matches, gaps, rejected options)

- **TLV803EA30.** VIT- is 3.08 V ±2% (Table 12-1; EC table). Matches the 3.0 V module minimum. I rejected the A29
  (2.93 V) because it falls below that minimum. See B1.
- **TPS62932.**
  - VFB is 0.8 V ±1% at 25 °C and 788–812 mV over 0–85 °C. The 383/120 divider gives 3.353 V nominal.
  - TI recommends RFBB = 10 kΩ. The 120 Ω used draws about 6.7 mA through the divider, wasting about 22 mW. This is efficiency only, not a fault; the schematic owns it.
  - RT = GND gives 1.2 MHz. Matches the layout loop, and corrects kicad-happy, which assumed 2.2 MHz.
- **TPS25947 / TPS259474L.**
  - ILIM 1.8/2.03/2.2 A with R42 1.65 kΩ.
  - Gap: ILM < 50 pF and no RC network covered (B4).
  - IN cap close with a short GND (C3).
  - The datasheet recommends a quiet GND island and IN/OUT copper with thermal vias. U15 dissipation at
    0.6 A × about 40 mΩ is about 15 mW, so the copper is adequate.
- **TPS25200.** RILIM table (33 k → 2.95 A typ … 150 k → 1.74 A). It bounds the radar rail current. Its OUT
  cap sits at the load (C35), which is acceptable.
- **SCD4x v1.7.** Peak 175/205 mA; ripple ≤ 30 mV p-p; separate LDO recommended; VDD/VDDH tied close. All met.
- **SHT4x V7.3 and Sensirion design guide v2.** Thermal decoupling by slots and a thin connection is met. The
  "remove unnecessary metal" advice is not met (C4).
- **Espressif HDG.** 15 mm lateral clearance (not met, B2); antenna at the board edge with no copper beneath (met).

## 5. Analyzer triage (kicad-happy)

- **`analyze_emc`, CISPR B / EU.** 19 findings, or 73 with `--full`.
  - **Rejected:**
    - SW-001 and EE-002 assume U2 runs at 2.2 MHz; it actually runs at 1.2 MHz.
    - XT-001 uses H = 0.2 mm; the actual H on this 2-layer board is about 1.5 mm. My own calculation is in C5.
    - IO-001 flags missing filters on J5, J6 and PNL2, but these are internal connectors.
  - **Accepted into C5:** CK-002, BE-002 and the GP-001 return-path items, which duplicate my reference-plane analysis.
  - **IO-002** (J5 ground-pin count) is informational, since the FPC pinout is fixed by the panel.
- **`analyze_thermal`.** Score 100.
  - It assumes about 110 mA through U3, giving 0.187 W. The actual average is about 25 mA, about 43 mW.
  - It reports 0.154 W for U2.
  - It does not model the radar, the ESP32 or the sensor heat paths, so I made my own assessment (section 3).

## 6. Could not check

- **3D antenna clearance against the case model.** No STEP was supplied; I used DIMENSIONS.md numbers only.
- **Transient dips, thermal images and RSSI.** No measurements exist; B1 and B2 give the checks.
- **Radar dissipation.** I did not fetch the HLK datasheet; the 0.4–0.5 W figure is an assumption.
- **`check_pcb.py` and `audit_pcb.py`.** Absent from the folder.
- **J1 lib_footprint_mismatch.** Not diffed against the climasense library.
- **Board-versus-STEP placement and panel FPC bend.** Outside the supplied data.
