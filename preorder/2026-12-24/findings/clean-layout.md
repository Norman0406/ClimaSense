# Blind review 2d62c056: electrical layout (U4 radio and its 15 mm surroundings, ground system, /RESET, /EN, /BOOT, I2C, microphone and radar lines)

Reviewer: independent sub-agent. Inputs: only the folder `blind/2d62c056` and public primary sources.
The supplied files were not changed. Scratch work is in `scratch/`, with each download in its own folder under `scratch/dl/`.

Result: **A 0, B 4, C 7.** No credible hazard, absolute-maximum violation, or wrong pin, polarity, rotation or land was found in the three assigned regions.

## 0. Inherited hints and missing inputs

**Inherited hints** (designer statements I read before assessing; each was checked independently and is not taken as evidence):
- `CONTEXT.md` gives the intended use, the case concept and the radar option.
- `order/ORDER.md` l.24 gives the panel remarks:
  - edge rails on the long edges;
  - track copper 0.7 mm inside the bottom edge (22–115 mm) and 0.9/0.7 mm inside the top edge;
  - mouse-bite hole edge no more than 0.40 mm inside the outline and at least 0.30 mm from copper;
  - a single tab on the bottom edge at 103–109 mm;
  - zero mask expansion at U4;
  - "U8's maker asks for no solder mask under the part".
- `order/ORDER.md` l.28: J6 stays empty, and the designer fits the radar later.
- `mechanical/DIMENSIONS.md` gives the frame, holes, keyholes and case wall dimensions.
- The firmware in the folder has its comments removed. Nothing else carried a prior conclusion.
- I did not open PROJECT.md, the repository, other reviews or any parent or sibling folders.

**Missing inputs and gaps:**
1. **TDK ICS-43434 datasheet:** both official URLs returned HTML, not the PDF. The microphone's input thresholds and capacitance are therefore assumed to be generic CMOS (0.25/0.75·VDD, 5 pF).
2. **HLK-LD2412 / LD2410S manuals:** not obtained. The radar UART levels, the pin map of J6 and the module's own ground use come from the footprint and netlist only.
3. **Espressif land-pattern figure 11-1:** could not be rendered, because no PDF rasteriser was available and installs are forbidden. I checked the text dimensions and supplier record C5366877. The datasheet's "12.29" dimension is unverified.
4. **RF and EMC:** cannot be measured. The bench has a multimeter only, so all RF statements are layout-against-guidance statements.
5. **Case material near the antenna:** the case STEP files were not parsed. I used the numbers in DIMENSIONS.md (PETG, WALL 2.0, GAP 0.3, FRONT 7.8, PLATE 1.2, Z_BACK −6.6). The material of the wall the device hangs on is unknown.
6. **Sensor and microphone input capacitances** are datasheet typicals or assumptions. The crosstalk bounds below state the values used.

## 1. Intended operation, startup, recovery, margins (as relevant to the assigned regions)

**Use and exposure:**
- Indoor USB-powered sensor (5 V on J1). The TPS62932 (U2) makes +3V3 at 1.2 MHz, with RT tied to GND and spread spectrum.
- Mounting is either on a wall, component side to the room, in a PETG case, or on a desk stand.
- The two JLCPCB-assembled prototypes are first powered on the bench under supervision. Unattended use only follows a later release.
- The highest voltage on board is 5 V USB and the energy is limited by the USB source. Nothing in the assigned regions can create a shock or fire hazard on its own. The worst outcomes in these regions are loss of radio range, resets, wrong sensor or sound readings, or a damaged trace on one unit.

**Startup and reset chain:**
- Parts: U16 TLV803EA30DBZR (open drain, pin 2) → /RESET → R53 330 Ω → /EN (U4.3). EN has R6 10 kΩ to +3V3 and C48 10 nF; SW1 pulls /RESET.
- U16 values (SLVSES2J, §7.5/7.6):
  - V_IT− 3.08 V ±2%, hysteresis 0.9–1.5%;
  - t_D 130–270 ms (typ 200 ms), glitch immunity 10 µs;
  - abs max output current ±20 mA (§7.1).
- Pressing SW1 discharges C48 through R53 at a peak of 3.3 V / 330 Ω = 10 mA. That is within U16's 20 mA and within SW1's rating, and EN then sits at about 0.1 V.
- On release, EN rises with τ = 10 kΩ · 10 nF = 100 µs. Espressif's minimum is t_STBL ≥ 50 µs after VDD is stable. Espressif's example RC (R 10 kΩ, C 1 µF, ESP32-C6-WROOM-1 DS v1.4 §"Peripheral schematic" and the reset timing figure) is a suggestion, not a requirement, because the supervisor replaces it. That departure is acceptable and improves brown-out recovery.
- Strapping:
  - GPIO9 (/BOOT) has R7 10 kΩ to +3V3 and SW2 to GND, so it boots from flash unless SW2 is held.
  - GPIO8 has R8 10 kΩ to +3V3, as required for download mode.
  - MTMS/MTDI only matter for the SDIO/JTAG-source eFuse, which is not set.
- The firmware pin map (`firmware/components/board/include/board/pins.h`, `kPinsRev2_0`) matches the netlist for every assigned line.

**Rail margin:**
- +3V3 = 0.8 V · (1 + 470/150) = 3.307 V nominal. The TPS62932 V_FB is 788–812 mV for T_J 0–85 °C (SLUSEA4D §7.5, ±1.5%), and R3/R4 are 0.1% thin-film parts (PTFR0402B…, `hardware/parts.csv`). The worst-case low DC value is therefore 0.788 · (1 + 470·0.999/(150·1.001)) ≈ 3.252 V.
- U16 worst-case high trip points are 3.142 V falling and 3.189 V rising.
- Falling margin: 3.252 − 3.142 = 110 mV. Release margin: 3.252 − 3.189 = 63 mV. Nominal margin is about 0.2 V. See finding B2.

**Recovery:**
- Every fault in the assigned regions is recoverable on a prototype by firmware, a rework wire, or swapping U16 to a lower-threshold variant on the same footprint.
- Nothing requires a re-spin before bench testing.

## 2. Findings

Each finding gives priority, anchor, source or calculation, and the smallest useful check or correction. Coordinates are in the board frame of DIMENSIONS.md (x from the antenna end, y down from the top edge). KiCad coordinates are those values plus (100, 60).

### B1: Antenna placement departs from Espressif's recommended placement; FR-4 under and beside the antenna; case and wall within 15 mm

- **Anchor:**
  - U4 at (13.05, 17.0), rotated 90°, `hardware/climasense.kicad_pcb` l.13515.
  - Rule area "Antenna keep-out", l.43712–43740 (footprint-level copy at l.14099–14102).
  - Outline in Edge_Cuts / `fab/gerbers/climasense-Edge_Cuts.gm1`.
- **Guidance:** Espressif, *ESP32-C6 Hardware Design Guidelines*, "PCB Layout Design → Positioning a Module on a Base Board" (current HTML, downloaded to `scratch/dl/esp_hdg/`), and ESP32-C6-WROOM-1 Datasheet v1.4 §"Module placement for PCB design".
  - **Required:** no copper, tracks, vias or parts under or in the antenna area on any layer.
  - **Recommended:**
    - Antenna outside the base board, or base board cut out under it.
    - Module along an edge with the feed toward a corner: position 1 or 2 in Espressif's figure, where the feed side board edge extends at most 2 mm and the open side has at least 15 mm of no board.
    - At least 15 mm clearance from metal and housing in all directions.
    - Ground copper and stitching vias around the module.
    - UART, USB and high-frequency lines away from the antenna.
- **As built:**
  - The antenna area (x 0.3–6.3, y 8.0–26.0) lies on FR-4; the board edge is 0.3 mm past the antenna end.
  - There is 8 mm of FR-4 on both sides (y 0–8 and 26–34). The module is centred on the short edge, so neither long side is open by 15 mm.
  - The copper requirement **is met** in both the KiCad file and the ordered Gerbers.
    - The rule area covers x 0–6.9, y 0–34 on F.Cu and B.Cu (no tracks, vias or pour).
    - Rasterised `climasense-F_Cu.gtl` and `climasense-B_Cu.gbl` show no copper at x < 6.9.
    - The nearest copper is the pour edge at x ≈ 7.08, 0.78 mm from the antenna area.
    - The only mask openings are at NPTH H1/H2. Silkscreen in the area is non-conductive: F silk has the module outline; B silk has the text "ClimaSense Rev 2.0" and an "Up" arrow.
  - Holes H1 and H2 are NPTH 3.2 mm at (3.5, 3.5) and (3.5, 30.5), inside the keepout and about 2.9 mm from the antenna's y-range. The case uses printed PETG pins (PIN_D 2.0), not metal.
  - The case wall is PETG 2 mm at a 0.3 mm gap beyond the antenna end. The front plate is about 1.2 mm thick and the back sits at Z_BACK −6.6.
  - The display panel edge (GDEY0213B74, 1.0 mm glass with no metal frame found in its spec) is at x = 12.5, about 6 mm from the antenna and 1.5 mm above the module.
  - The wall screws at keyhole x = 18 are about 12 mm away, behind the module.
- **Consequence:** detuning and reduced efficiency of the PCB antenna. FR-4 and PETG raise the effective permittivity, and the wall adds further loading. The expected effect is a few dB less range in the closed case, especially on a wall. This is loss of function, not a hazard, and affects both units equally (a shared design cause).
- **Trigger and evidence against:** the board meets the hard requirement and keeps 0.78 mm of copper clearance. Many products work with the antenna over a 0.3 mm edge margin. The 8 mm side strips are the main departure from the recommendation.
- **Check (bench, multimeter only):** with the firmware's Wi-Fi scan, log RSSI to the same access point:
  - case open versus closed versus held against a wall;
  - against a reference ESP32 board at the same spot.
  A drop of more than about 6 dB against the reference shows the placement matters.
- **Correction (only if the check fails):** route an FR-4 notch under the antenna (x 0–6.6, y ≈ 7–27) on the next spin. Keep the copper keepout as it is, and move H1 and H2 out of the 15 mm zone if the case allows. No change is needed before ordering the two prototypes.

### B2: U16 supervisor threshold leaves 63–110 mV worst-case margin against the 3.3 V rail

- **Anchor:**
  - U16 (TLV803EA30DBZR) pin 3 VDD = +3V3 with C7 1 µF at (30.6, 9.2), `climasense.kicad_pcb` l.7458.
  - U2 feedback R3 470 Ω / R4 150 Ω.
- **Source:**
  - TI SLVSES2J (May 2021) §7.5: V_IT− 3.08 V ±2%, V_HYS 0.9–1.5%, glitch immunity 10 µs. Table 12-1 lists the variants.
  - TI SLUSEA4D (Aug 2022) §7.5: TPS62932 V_FB 788/800/812 mV at T_J 0–85 °C (784–816 mV at −40 to 150 °C).
- **Calculation:** worst-case low rail is 3.252 V, against trip points of 3.142 V falling and 3.189 V rising (§1).
  - Wi-Fi TX bursts draw about 350 mA peak (ESP32-C6-WROOM-1 DS v1.4, current consumption table). With U2's load-step response, the 22 µF output, and about 10 mV of trace drop (0.6 mm × 35 mm ≈ 29 mΩ), the dips are tens of mV. They last longer than the 10 µs glitch immunity during PFM-to-PWM transitions.
- **Consequence:** on a unit near both tolerance limits, spurious resets during Wi-Fi bursts or a failure to come out of reset. This is harmless loss of function and recoverable.
- **Units exposed:** a tolerance coincidence, so probably neither of the two units. It is not a defect unless measured.
- **Check:** measure the TP2 or +3V3 DC level with the multimeter on each unit at idle and during continuous Wi-Fi. Read the reset-reason counter after one hour. Anything below 3.25 V, or any brown-out or external-reset entries, triggers the correction.
- **Correction:** TLV803EA29DBZR (2.93 V, same SOT-23 footprint and pinout, Table 12-1) keeps the recommended circuit and roughly doubles the margin. It still resets well above the ESP32's 3.0 V minimum operating level.

### B3: Microphone SCK couples into SD over 68.5 mm at 0.2 mm spacing; the margin to V_IL is about 0.35 V

- **Anchor:**
  - The bottom-edge bundle on B.Cu: SCL y = 31.6, SDA 32.0, MIC_WS 32.4, MIC_SD 32.8, MIC_SCK 33.2. These are 0.2 mm tracks at 0.4 mm pitch, `climasense.kicad_pcb` l.40420–40444 for the MIC_SCK segments.
  - /MIC_SD_SRC (U11.6, R25 100 kΩ pull-down) → R47 100 Ω → /MIC_SD (U4.5, IO5).
- **Calculation:**
  - Coupled length SCK–SD is 68.5 mm with C_m ≈ 0.04 pF/mm, about 2.7 pF.
  - Victim when SD is tristated (the right slot, unused in mono-left mode): pin, trace and the 100 kΩ pull-down make about 16 pF.
  - ΔV ≤ 2.7/(2.7 + 16) · 3.3 V ≈ 0.48 V while SD is undriven. With U11 actively driving (output impedance a few hundred ohms, 100 Ω series), the peak is about 0.3 V and decays within about 5 ns.
  - The ESP32-C6 V_IL max is 0.25·VDD = 0.825 V (DS v1.4, Table "DC characteristics").
  - Firmware: `microphone.cpp` uses I2S Philips, 32-bit, mono, left slot, with GPIO_DRIVE_CAP_1 on BCLK and WS. SCK runs at 1.024 or 3.072 MHz.
- **Consequence:** the spike coincides with the SCK edge on which the ESP32 samples. With a weak U11 drive, a stretched rise or a ground offset at the sensor end, bit errors appear as noise or offset in the sound level. This is harmless loss of function on both units (shared design cause) and is software-visible.
- **Evidence against:** the bound is below V_IL with about 0.35 V to spare, SD is sampled half a bit after U11 changes it, and drive-cap 1 slows the aggressor edges.
- **Check:** quiet-room noise floor at 16 kHz and 48 kHz; compare with the ICS-43434 nominal −87 dBFS self-noise once the datasheet is obtained. Toggle 48 k versus 16 k: a floor that depends on rate points to crosstalk.
- **Correction (next spin):** put a GND track or MIC_WS between SCK and SD, or route SD on the other side of the bundle. If needed now, R47 could go up to 330 Ω to filter the spike: ESP32-side RC about 3 ns, still far below the 163 ns half-bit at 3.072 MHz. That is a departure from the recommended 100 Ω series value, but the effect on normal use is negligible.

### B4: The single bottom tab at 103–109 mm sits on the three microphone lines 0.7–1.5 mm from the edge

- **Anchor:**
  - The B.Cu tracks MIC_SCK, MIC_SD and MIC_WS have copper edges 0.7, 1.1 and 1.5 mm inside the bottom edge at x = 103–109.
  - `order/ORDER.md` l.24 sets the hole edge at no more than 0.40 mm inside and at least 0.30 mm to copper.
- **Calculation:** 0.7 − 0.40 = 0.30 mm, which is exactly the stated minimum. Tab breakout and flush trimming put mechanical stress on the laminate 0.3 mm from MIC_SCK.
- **Consequence:** a cracked or lifted MIC_SCK trace on one unit: microphone loss, harmless, and contained to that unit. The tab is the only one holding the sensor end, so breakout forces concentrate there.
- **Evidence against:** JLCPCB mouse bites with a 0.3 mm copper clearance are within their published capability, and the designer trims the stub flush.
- **Check:** after depaneling, inspect under a loupe and continuity-test R29.2 → U11.4 (MIC_SCK), R47 → U11.6 and R30.2 → U11.1 with the multimeter. That takes 2 minutes and catches it before any sound test.
- **Correction (if a crack is found):** a rework wire. Next spin: move the tab to 92–103 mm, beyond U11, or move the three lines 0.5 mm inward.

### C1: MIC_SCK_MCU, a continuous 1–3 MHz clock, runs 5.4 mm from the antenna area

- **Anchor:** U4.4 (11.6, 25.75) → via at (11.6, 26.95) (`climasense.kicad_pcb` l.40492) → B.Cu (12.6, 29.8) → (17.8, 29.8) → (19.3, 31.3). R29 is 9 mm from the pin.
- **Guidance:** Espressif HDG "keep high-frequency signals away from the antenna" (recommendation).
- **Consequence:** at most minor desense. The 2.4 GHz content of a 3 MHz clock with drive-cap 1 edges is weak. Loss of function only.
- **Check:** run the B1 RSSI or throughput test with the mic clock on and off (firmware `stop_clocks`).
- **Correction:** on the next spin, place R29 at U4.4 and route the clock away from the antenna end.

### C2: SDA runs beside MIC_WS for about 60–68 mm at 0.2 mm spacing

- **Anchor:** bottom bundle, SDA y = 32.0 next to MIC_WS y = 32.4, x ≈ 58–98.6, B.Cu.
- **Calculation:**
  - About 2.4 pF of coupling against about 55 pF of bus load gives ≈ 0.14 V, ≤ 0.3 V allowing for distribution.
  - High state: about 1 V margin to V_IH.
  - Low state: SCD41 V_OL ≤ 0.66 V at 3 mA (SCD4x v1.7, Table 4), about 0.33 V at the 1.5 mA of a 2.2 kΩ pull-up. Adding 0.3 V gives about 0.63 V, below V_IL 0.825 V.
  - SCL beside SDA for 167 mm gives about a 0.36 V dip, still above V_IH.
  - The ESP32 I2C glitch filter adds margin.
- **Result:** right by bound. The finding is about consistency, since a clock signal sits beside a data line.
- **Check:** none needed beyond normal sensor reads, though a CRC error counter on the SCD41 and SGP41 frames is cheap.
- **Correction (next spin):** reorder the bundle so a GND track or MIC_SD lies between SDA and MIC_WS.

### C3: MIC_SCK, the outermost track at y = 33.2 on B.Cu, lies outside the F.Cu pour, which ends at y = 33.0

- **Anchor:** the B.Cu segment at y = 33.2 (`climasense.kicad_pcb` l.40420–40444) and the "GND top" zone (l.40947).
- **Consequence:** the return path shifts sideways to the pour edge. The clock harmonics have a slightly larger loop and the trace sits right on the board edge, so there is some edge radiation. This is an EMC margin only, with no functional fault.
- **Check:** none possible with a multimeter. Note it for any pre-compliance scan.
- **Correction (next spin):** swap SCK inward (for example with SCL) or extend the F pour to the edge clearance.

### C4: H1 and H2 use an M3 footprint inside the antenna keepout

- **Anchor:** H1 (`climasense.kicad_pcb` l.17473) and H2 (l.4024), NPTH 3.2 mm at (3.5, 3.5) and (3.5, 30.5).
- **As built:** non-plated, no copper, and the case uses printed pins. That is right as built.
- **Risk:** later fitting of metal M3 screws or standoffs would put metal 2.9 mm from the antenna. This is a consistency and documentation point.
- **Correction:** mark "plastic only" on the silkscreen or in the assembly notes.

### C5: Ground via fence along the module's pour edge at about 4–5 mm pitch

- **Anchor:** GND vias at x 7.5–7.94, y = 2.0, 9.8, 12.0, 16.0, 21.0, 26.9, 27.95, 30.65.
- **Guidance:** Espressif HDG recommends dense ground vias around the module. λ/20 at 2.45 GHz in FR-4 is about 3 mm.
- **Consequence:** only a small effect on the antenna ground reference. F0 and B0 are already tied by 34 vias.
- **Correction (next spin):** use about a 2.5–3 mm pitch along x ≈ 7.5.

### C6: The +3V3 feed to U4 is a 0.6 mm track about 35 mm long

- **Anchor:** the +3V3 track from L1/C2 to C5/C6/U4.2.
- **Guidance:** Espressif HDG calls for "≥ 25 mil (0.635 mm)" main power traces.
- **Calculation:** about 29 mΩ, so ≈ 10 mV at 350 mA. This is negligible, but it adds to B2.
- **Correction:** widen to 0.8 mm on the next spin.

### C7: The sensor end (x > 90.75, beyond the slots) has no ground pour and is grounded by two traces

- **Anchor:**
  - The "GND top" and "GND bottom" zones end at x = 90.75 (`climasense.kicad_pcb` l.40947, l.43743).
  - GND link 1: a 0.4 mm F.Cu track from the via at (89.9, 15.0) through J6.9 and (102, 15), over the middle bridge, to U6 at x = 102.1.
  - GND link 2: a 0.4 mm F.Cu track at y = 31.7 (89.6–99.6), then B.Cu at y = 31.7 (99.6–108.6), to U11, U8 and U7.
- **Calculation:** about 40 mΩ total. The SCD41 205 mA peak (SCD4x v1.7, Table 4) gives about 8 mV of ground offset, far below the I2C and I2S thresholds. The I2C and I2S return paths at the sensor end run over no reference plane (0% overlay), so the loop area is larger.
- **Result:** functionally right as built. The design intent is plausibly thermal isolation for the sensors.
- **Not checked:** ESD robustness and the radiated susceptibility of that loop.
- **Correction:** none needed for the prototypes. If ESD or EMC issues appear later, add a hatched pour there.

## 3. Checked and right as built

**Ordered Gerbers versus the KiCad file:**
- F_Cu, B_Cu, F_Mask, B_Mask, Edge_Cuts and F_Paste were rasterised at 40 px/mm. They show 0 differing pixels against Gerbers regenerated from `hardware/climasense.kicad_pcb` with kicad-cli (KiCad 10.0.8 headers, created 2026-12-24 21:16).
- The zone fills are current: refilling a copy gave 0 difference.

**DRC (copy, before and after refill):**
- 151 violations, all lib_footprint_issues or lib_footprint_mismatch.
- 0 unconnected items and 0 clearance errors.

**Antenna keepout:** honoured on both layers in both data sets (see B1). No vias, tracks, pour or parts are under the antenna. The only items in the keepout are the NPTHs, non-conductive silkscreen and the board edge.

**U4 land:**
- 1.5 × 0.9 mm pads at 1.27 mm pitch, columns 17.5 mm apart, pin 1 7.49 mm from the top, 6 mm antenna area.
- The EPAD (9 squares of 0.8 mm at 1.25 mm pitch, centred 7.495 mm from the pin-1 edge) matches the datasheet text and supplier record C5366877.
- It has 12 tented vias in the gaps of the EPAD paste grid, with no mask opening at those vias, as Espressif suggests.
- Zero mask expansion as ordered.

**U4 decoupling:** C6 100 nF is 2 mm from pin 2 and C5 22 µF is 3.8 mm away, both with their own GND vias. This matches Espressif's 22 µF + 0.1 µF.

**Module ground:**
- The F.Cu under the module (piece F0) is mostly solid.
- Module-region pieces are tied to the main ground: F0–B0 34 vias, F0–B3 12, F2–B3 22, F16–B3 15, F12–B3 14.
- B0 and B3 are split only by diagonal track bundles and are well stitched across.

**Buck U2 hot loop:**
- C37 100 nF is about 1.2 mm from VIN/GND. U2.4 has 2 vias to B0, and the C1 return goes through U2.1 (RT = GND) and vias.
- This follows SLUSEA4D §12.1: input capacitors close, 0.1 µF at VIN/GND, short SW node.
- L1 is 26 mm from the antenna, and J1 USB is 21 mm away.

**Other ground items:**
- EPD boost return: R19.2 on F8 with 2 vias to B3, loop about 35 mm².
- U13 and U14 PowerPADs connect by 0.5 mm tracks.
- The J1 GND and shell pins are fully connected to F0/B1.

**Radar returns:**
- LD2412 GND pins J6.3 and J6.6 are inside the pour.
- LD2410S S_GND (J6.9) uses a 0.4 mm track to the via at (89.9, 15).
- C35 GND reaches the pour at y = 31.7.

**Line by line:**

| Line | Route and surroundings | Result |
|---|---|---|
| **/RESET** (U16.2–SW1.2–R53.2) | 12.7 mm on F.Cu, 100% over B.Cu GND, no aggressor neighbours. | Right as built. |
| **/EN** (R53.1, R6, C48, TP33, U4.3) | 9.6 mm F.Cu + 26.9 mm B.Cu, 95% referenced. Beside it: +3V3 for 4 mm at 0.4 mm. Crossings: about 9 single crossings (EPD SCK/MOSI/DC/CS, radar, MIC_SCK_MCU) of about 0.02–0.05 pF each, under 0.5 pF in total. Bound: 0.5 pF against 10 nF is under 1 mV, against V_IL(EN) 0.25·VDD. The 10 nF swamps any crossing. | Right as built. |
| **/BOOT** (R7, SW2, U4.15/IO9) | 8.1 mm on F.Cu, only +3V3 nearby. | Right as built. |
| **I2C SCL/SDA** (U4.7/IO7 and U4.12/IO11; R13 and R12 2.2 kΩ to +3V3_SENS; U5, U6, U7, U8, U12; TP10, TP9) | 178 and 187 mm, mostly B.Cu with 41–67% F.Cu GND overhead. Rise time with 2.2 kΩ and 50–80 pF is 95–150 ns, under the 300 ns Fast-mode limit at 275 kHz (`devices.h` kRev2SensorBusHz). Crosstalk bounds are in C2. | Right as built. |
| **Mic WS** (U4.8/IO0 → R30 → U11.1) | Beside SCK at 0.6 mm: about 0.13 V. | Right. |
| **Mic SCK** (U4.4 → R29 → U11.4) | Series 100 Ω at the source end. | Right, apart from C1, C3 and B4. |
| **Mic SD** (U11.6 → R47 → U4.5) | | See B3. |
| **RADAR_RX_MCU** (U4.16/IO18 → R51 330 Ω → J6.2/J6.11) | F.Cu at y = 1.0 (x 41–86), pour on one side, no B.Cu GND under it. | Right at UART speeds. |
| **RADAR_TX** (J6.1/J6.10 → R52 330 Ω → U4.17/IO19) | B.Cu at y = 1.4, 100% under F GND. RX/TX broadside about 0.4 pF, so about 0.1 V. Beside EPD_MOSI for 22 mm: about 0.07 V when driven by the radar. With J6 empty the input floats and picks up about 0.27 V: harmless, and the firmware has no radar UART driver yet. The 330 Ω resistors limit injection current if the module is powered first. The J6.10/11 stubs do not matter at UART rates. A TX/RX swap can be fixed in the GPIO matrix. Closest approach to the antenna is about 14.6 mm. | Right as built. |

## 4. Datasheet findings (matches, gaps, rejected options)

| Part | Value or bound | Conditions | Source | Verdict |
|---|---|---|---|---|
| ESP32-C6-WROOM-1 | Antenna area keep-free on all layers | Base-board design | DS v1.4 §"Module placement", Espressif HDG "Positioning a module" (HTML, current) | Required; **met** |
| ESP32-C6-WROOM-1 | Antenna off-board or cut-out; ≥ 15 mm open side; feed-side edge ≤ 2 mm | Recommended positions 1/2 | HDG figure "placement of module on base board" | Recommended; **not met** (B1) |
| ESP32-C6-WROOM-1 | ≥ 15 mm clearance to housing and metal | Recommended | HDG | Not met by the PETG case (B1) |
| ESP32-C6-WROOM-1 | Land 1.5 × 0.9 mm, 1.27 mm pitch; EPAD centred 7.495 mm | Recommended land | DS v1.4 Fig. 11-1 (text), LCSC C5366877 | Matches; "12.29" unverified (gap 3) |
| ESP32-C6-WROOM-1 | 22 µF + 0.1 µF at 3V3 | Peripheral schematic | DS v1.4 §"Peripheral schematic" | Matches |
| ESP32-C6-WROOM-1 | EN RC 10 kΩ / 1 µF | Example | DS v1.4 p. 40 | Example only; replaced by supervisor plus 10 kΩ/10 nF; t_STBL ≥ 50 µs is met with τ = 100 µs |
| ESP32-C6-WROOM-1 | V_IL ≤ 0.25·VDD, V_IH ≥ 0.75·VDD | VDD 3.3 V | DS v1.4 Table "DC characteristics" (6-3) | Used for all bounds |
| ESP32-C6-WROOM-1 | Main power trace ≥ 25 mil | Recommended | HDG "Power supply" | 0.6 mm, slightly below (C6) |
| ESP32-C6-WROOM-1 | GPIO8 high and GPIO9 high for flash boot | Strapping | DS v1.4 §"Strapping pins" | Matches (R8, R7) |
| TLV803EA30 | V_IT− 3.08 V ±2%, V_HYS 0.9–1.5%, t_D 130–270 ms, 10 µs glitch immunity | −40 to 125 °C | SLVSES2J §7.5–7.6 | Margin is thin (B2) |
| TLV803EA30 | Open drain, I_OUT abs max ±20 mA | | SLVSES2J §7.1 | 10 mA peak; **matches** |
| TLV803EA29 | V_IT− 2.93 V | | SLVSES2J Table 12-1 | Proposed option (B2) |
| TPS62932 | RT to GND gives 1.2 MHz with spread spectrum | | SLUSEA4D pin table | Matches |
| TPS62932 | V_FB 788–812 mV | T_J 0–85 °C | SLUSEA4D §7.5 | Used with 0.1% R3/R4: 3.307 V nominal, 3.252 V worst-case low |
| TPS62932 | Input-capacitor loop small; 0.1 µF at VIN/GND; same layer | Layout guidelines | SLUSEA4D §12.1 | Matches |
| TPS62932 | 2-oz copper recommended | Layout guidelines | SLUSEA4D §12.1 | 1 oz ordered: recommendation only; acceptable at about 0.5 A |
| SCD41 | 205 mA peak supply; V_OL 0.66 V max at 3 mA | | SCD4x datasheet v1.7 (Apr 2025), Table 4 | Used in C2 and C7 |
| TPS25200 | | | Downloaded; outside the assigned regions | Not assessed |
| ICS-43434 | | | Datasheet not obtained | **Gap** (1) |
| HLK-LD2412 / LD2410S | | | Manuals not obtained | **Gap** (2) |
| GDEY0213B74 | 29.2 × 59.2 × 1.0 mm panel; no metal frame found in the text | | Supplied spec PDF (`mechanical/`) | Used in B1 |

**Rejected options:**
- **Moving U4 to a corner or adding an FR-4 cut-out before the prototypes:** rejected for now. The copper requirement is met, so this is a margin question that the RSSI test answers.
- **Raising C48 to 1 µF (Espressif's example):** rejected. It slows the supervisor-driven reset and adds discharge current through R53 for no benefit.
- **Adding TVS or ESD parts to the lines:** rejected. No net benefit was shown for an indoor device whose lines are not on connectors, apart from J6, which the designer fits.

## 5. Not checked

- RF performance, antenna return loss and EMC emissions: no instruments.
- The case STEP geometry and materials beyond DIMENSIONS.md.
- The ICS-43434 and radar module electrical limits.
- ESD behaviour of the ungrounded sensor end.
- The rendered land-pattern figure (DS Fig. 11-1).
- Thermal effects on the sensors, and regions outside the brief's scope (the power path beyond the returns, the display, USB).
