# Blind review result: ClimaSense rev 2.0, candidate 0d4f8ac3

Reviewed 2026-12-24, from this folder and primary sources only. Priorities follow BRIEF.md. A means a credible hazard, a design or assembly failure, a passed absolute maximum, or a wrong pin, polarity, rotation or land. B means margin, yield or lifetime. C means quality and consistency.

## 0. Result in brief

- **Findings: A 0, B 2, C 3.** There are also four observations with no priority (section 5.4).
- In the supported configurations, no failure was found that would lose the batch of 2, damage parts or require a new PCB. Every net, pinout, polarity, rotation and land I traced matches the maker documents, the supplier footprints and the order settings.
- **B1.** The reflow window overlaps only narrowly. The order quotes Sensirion's limit for U6 (less than 60 s above 220 °C). It does not quote Espressif's requirement for U4 (60–90 s above 217 °C). Correction: add one sentence to the assembly remark and ask for the measured profile.
- **B2.** The single 2.30 mm mask opening at U8 exposes ten fan-out stubs. They add about 35 % of wettable area to each pad, which reduces the standoff margin the order itself requires. No change is needed for this batch. Verify by checking the pressure reading for plausibility.
- **C1.** A radar module soldered face-down still fits J6, but each pin row is reversed. That puts RADAR_5V or RADAR_3V3 on a module output pin. The harm stays within one unit and is limited by U13 and U14. A continuity check before power catches it.
- **C2.** The U4 EPAD has no thermal vias; Espressif's land pattern shows them.
- **C3.** Snapping the rail can strain the sensor end of the board at the requested 103–109 mm bottom tab. Cut that tab instead.
- The multimeter checks to run before first power are in section 7.

## 1. Isolation, inherited hints and inputs

- **Inherited hints.** Two kinds of text were loaded automatically.
  - The project instruction files (CLAUDE.md, AGENTS.md) contain process rules only, no engineering facts.
  - The session's tool list names a skill "hardware-review" and an agent "opus-5-5" ("second reviewer model of the pre-order check"). Both are descriptions only, with no engineering conclusions.
  - The EasyEDA JSON records in `supplier-footprints/` contain a "license" text addressed to AI tools. I treated it as data, not as instructions.
- **What I did not open.** No project guide, repository, history, parent or sibling folder, or earlier report was opened. No subagent was used. At the end I ran one `git status --short` in this folder to confirm nothing had changed. It printed only that this folder is untracked by an enclosing repository. I read nothing else from that repository.
- **Context loss.** My context was summarised once during the review. I recovered my own results from `scratch/notes.md` and from my own session record, and from nothing else.
- **Inputs used:**
  - BRIEF.md, CONTEXT.md and order/ORDER.md;
  - fab/ (BOM, CPL, 11 Gerber and drill files);
  - hardware/ (kicad_pcb, kicad_sch, kicad_pro, kicad_dru, netlist.net, nets.csv, parts.csv, pads.txt, schematic.pdf);
  - firmware/ (all sources);
  - mechanical/ (DIMENSIONS.md and the GDEY0213B74 specification; the STEP files were not analysed);
  - supplier-footprints/ (all 55 records).
- **Missing inputs:**
  - No measurements exist (CONTEXT.md:54).
  - Comments were removed from the firmware, and explanatory notes from the schematic and footprints (CONTEXT.md:53).
  - The JLC panel drawing and reflow profile only become available when the production file is confirmed (ORDER.md:13).
  - There are no dimensioned drawings of the radar header offsets.
  - Some maker datasheets could not be obtained (section 8).
- **Scratch work.** All of it is in `scratch/`: scripts, renders, and one folder per download in `scratch/dl/`. No supplied file was changed.

## 2. What the assembler will build (reconstructed from fab/ and order/)

- **Board** (ORDER.md:7-12):
  - 2 layers, 127 x 34 mm, 1.6 mm FR-4, 1 oz, ENIG, green mask, white legend, tented vias.
  - The Edge_Cuts layer holds a 127 x 34 rectangle and two internal slots, 1.5 mm wide, at x 100-101.5 (y 3-14.5 and 19.5-31).
  - The SHT45 tongue spans x 118-127, y 15.5-25.5. A 4 mm neck at x 118 (y 21.5-25.5) holds it, and its cut-outs open to the right-hand edge.
  - The slots are within JLC's minimum non-plated slot width of 1.0 mm.
- **Drills** (PTH.drl, NPTH.drl):
  - NPTH: 4 x 3.2 mm (H1-H4, no copper), 2 x 2.2 mm (frame pins), 2 x 0.6 mm (J1 pegs) and 1 x 0.5 mm (U11 sound port).
  - PTH: 273 vias of 0.3 mm, none inside an SMD pad (`scratch/scripts/via_in_pad.py`); 12 x 1.1 mm holes for J6.
  - The J1 shell slots are 0.6 x 1.4 mm (front) and 0.6 x 1.7 mm (rear), drawn as G85 slots.
- **Parts:**
  - 111 placements from 55 BOM lines, all on the top side. The CPL has 111 rows and none on the bottom. The BOM and CPL list the same designators.
  - J6, the test points and H1-H4 are not placed (ORDER.md:20).
  - The BOM MPN equals the LCSC record "Manufacturer Part" on all 55 lines.
  - CPL position and rotation, compared with JLC's own EasyEDA footprint for each part: every pad with the same number lies within 0-0.2 mm. U1 and U3 are placed by their physical orientation, as the remark asks (ORDER.md:28).
- **Paste and mask:**
  - Paste is per pad; B_Paste is empty. Special openings match the remark: U6 pads 10/11 have 1.10 x 0.625 mm openings shifted 0.05 mm, U11 has a 4-segment ring, U15 has split centre pins, and J1's legs have 1.525 x 1.85 mm (front) and 1.0 x 3.0 mm (rear) openings. The rear leg opening is 0.32 mm from the A1/B12 pad, which is GND to GND.
  - Mask expansions are as stated in the remark. B_Mask opens only the NPTHs, the J1 legs, the J6 pads and the 1.0 mm test pads.
- **Rules:** kicad-cli 10.0.8 DRC with all severities and parity gives 0 unconnected, 0 clearance or short and 0 parity errors. The warnings are 130 lib_footprint_mismatch and 2 silk_edge (J1 legend). ERC: 0.

## 3. Intended operation

### 3.1 Configurations (CONTEXT.md:22-30)

| Item | Options | Electrical path on this board |
|---|---|---|
| Radar J6 | empty / HLK-LD2412 / HLK-LD2410S (one at most) | LD2412: J6.7 = RADAR_5V from U13 (EN = RADAR_EN, IO3); J6.4 3V3 and J6.5 OUT not connected. LD2410S: J6.8 = RADAR_3V3 from U14 (EN = SENS_EN, IO10), OT2 not connected. Both: module TX to /RADAR_TX (U4 pin 17, IO19); module RX to /RADAR_RX (U4 pin 16, IO18) (nets.csv:216-236). The outlines overlap ([82.5,3,93.5,31] and [78,7,98,27], DIMENSIONS.md:23-24), so both modules cannot be fitted together. |
| Panel J5 | GDEY0213B74 | 24-pin FPC, BS1 = GND (4-wire SPI); booster Q1, L2, D2-D4, F1. |
| Supply | USB-C 3 A, or a dedicated 5 V / 2 A USB-A charger (either radar); USB-C 1.5 A without radar; 1.5 A with the radar allowance kept = setup only; computer port = programming only | CC1 and CC2 each have a 5.1 kΩ Rd (R1, R2) and are tapped by R26/R27 (100 kΩ each) onto CC_SENSE (IO1, ADC at 2.5 dB). The firmware classifies the source (source_current.cpp:27-33) and applies it in admit_power()/permits_loads() (board.cpp:493-536). |

The firmware does not read the radar at all; it only switches its supply (O1).

### 3.2 Start-up sequence

1. **eFuse U15 (TPS259474L).**
   - It enables when VBUS reaches 4.27-4.42 V rising and drops out at 3.89-4.03 V falling. The divider is R44 + R34 = 392 kΩ above R35 = 150 kΩ.
   - Overvoltage lockout (OVLO) acts at 6.27-6.48 V rising and 5.70-5.91 V falling (R36 43 kΩ, R37 10 kΩ).
   - +5V then ramps at about 0.2 V/ms, set by C43 10 nF through R43 100 Ω on dVdt.
2. **Buck U2 (TPS62932).**
   - PG (open drain) releases once +5V reaches 4.27-4.41 V (R38 26.1 kΩ, R39 10 kΩ on PGTH).
   - BUCK_EN = +5V x 33/80 = 2.06 V at 5 V (R40 47 kΩ, R41 33 kΩ). That is 2.67 V at the OVLO limit, against an absolute maximum of 6 V.
   - U2 soft-starts in about 1.5 ms (C 10 nF). +3V3 settles at 3.257-3.358 V.
3. **Reset supervisor U16 (TLV803EA30).** It holds EN low until +3V3 is above VIT+ (at most 3.106 V), then for about 200 ms more. SW1 pulls EN to ground directly. EN has a 10 kΩ pull-up (R6) and no capacitor.
4. **Boot straps.**
   - GPIO9 is high through R7 10 kΩ (SW2 pulls it low for download mode).
   - GPIO8 is high through R8 10 kΩ. EPD_RST also uses GPIO8; the panel input does not load it.
   - Both enables stay low through reset: GPIO3 has R15 100 kΩ and GPIO10 has R21 100 kΩ to ground, and the chip has no internal pull on either at reset (ESP32-C6 datasheet v1.6, Table 2-1, p16-17).
5. **Firmware start.**
   - It identifies the board on GPIO2. R22 is 4.7 kΩ to ground, so the pin reads low with either internal pull and the board is classified as rev 2.0 (revision.cpp:5-14). At 45 kΩ internal pull-up the pin sits at about 0.31 V; even a 20 kΩ pull-up gives 0.63 V, below VIL max 0.825 V.
   - It parks the switched signals, then reads CC.
   - Only after the power mode is admitted does it enable the sensor rail, which drives U3 and U14 through SENS_EN (board.cpp:452-469). It enables RADAR_5V only if the policy allows it (board.cpp:538-563).

### 3.3 Recovery

- **U15 overcurrent.** U15 is the circuit-breaker, latch-off variant (L). Above ILIM = 1.80/2.03/2.20 A (minimum/typical/maximum), with ITIMER open ("fastest response"), it turns off and stays off until VBUS is removed (TPS25947 SLVSFC9C pin table p5, section 7.3.5.2 p30). The result is a dark unit, which is a safe state; unattended, it stays off until someone replugs it.
- **Overvoltage.** U15 recovers automatically when the overvoltage ends.
- **U13/U14 faults.** These switches limit current and shut down thermally, so a fault stays within the radar rail.
- **Firmware cutoff.** heater_cutoff_isr() drives both enables low, releases the switched signals and latches them with GPIO hold (board.cpp:388-433). The SGP41 heater has a separate esp_timer cutoff (sensor_task.cpp:523-540).

### 3.4 Margins in normal use

| Quantity | Value | Limit | Margin / note |
|---|---|---|---|
| +3V3 | 3.257-3.358 V (VFB 788-812 mV, 0-85 °C; R3/R4 0.1 %) | ESP32 VDD33 3.0-3.6 V; LD2410S 3.0-3.6 V; panel VCI 2.2-3.7 V | 0.24 V below 3.6 V |
| TLV803 | trip 2.94-3.06 V, release at most 3.106 V | +3V3 at least 3.257 V | 197 mV trip margin, 150 mV release margin |
| +3V3_SENS | SGM2210-3.3 | SGP41 and VEML6031: 3.6 V maximum | |
| Worst-case input current at 5 V, all peaks together | buck: (382 mA ESP TX + about 25 mA) x 3.3 V / 0.85 / 5 V ≈ 0.32 A; LDO 205 + 6 + small ≈ 0.22 A; RADAR_5V at most 0.35 A (U13 maximum) | U15 trips at 1.80 A minimum | ≈ 0.9 A total, so about 0.9 A of headroom. No nuisance trip with ITIMER open. Within a 1.5 A USB-C source. |
| Sensor rail | 205 mA (SCD41 maximum) + 4.2 + small ≈ 216 mA; 277 mA if the SHT45 heater were used, which the firmware never does (page.cpp:424) | SGM2210 300 mA | |
| LD2412 supply | U13 limit 240/293/350 mA | the source must deliver more than 200 mA (LD2412 manual V1.01) | 40 mA (20 %) at the U13 minimum |
| LD2410S supply | U14 limit 331/390/454 mA | average 0.04-0.6 mA | large |
| Booster input (F1) | panel 3.5 mA typical (GDEY spec p10) | F1 holds 0.10 A at 23 °C and 0.08 A at 40 °C | more than 20 x |
| CC node | default ≈ 0.204 V, 1.5 A ≈ 0.459 V, 3 A ≈ 0.841 V (legacy 56 kΩ pull-up: 0.209 V) | firmware bands 108-328 / 338-621 / 630-1078 mV; ADC at 2.5 dB reads 0-1300 mV | about 100 mV or more to each band edge. CC shorted to VBUS gives 2.56 V, below VDD, so no current is injected. |

## 4. Hazards, fault classes and exposure

- **Energy source.**
  - The only energy source is USB VBUS: a 3 A USB-C source, a 2 A charger, or a computer port of 0.5-0.9 A.
  - Downstream of U15 (+5V and everything after it), a short draws at most 1.8-2.2 A before U15 latches off, and then nothing. Fault power is therefore bounded and lasts only microseconds to milliseconds.
- **The section upstream of U15.** It includes J1, C42+C46 and C45+C47, R45/R46, and the dividers.
  - The VBUS capacitors are built as series pairs: C42 4.7 µF with C46 4.7 µF on /IN_PAIR, and R45 ∥ R46 1 Ω feeding C45 with C47 on /DAMP_PAIR. One cracked MLCC therefore cannot short VBUS.
  - The UVLO divider has two resistors in its upper leg.
  - The remaining single-point short is a solder bridge at J1 between VBUS and GND. That must be an assembly defect. The 0.6 mm VBUS and GND pads at the edge of the row have a gap of about 0.2 mm, per the HRO drawing.
  - A Type-C source must protect its own output. A legacy charger usually has overcurrent protection, but not always.
  - This is caught before power by check 1 (section 7). The first power-on is on the bench under supervision (CONTEXT.md:16), so exposure to this fault starts at the first plug-in and is supervised. Unattended use begins only after a separate release.
- **Fault classes in this design:**
  - **Use failures (supported configurations):** none found.
  - **Assembly defects with consequences:**
    - VBUS-GND bridge at J1 (check 1).
    - Open or tombstoned R3: the FB pin is then held at ground, U2 runs at maximum duty and +3V3 rises toward +5V. That would destroy U4, the panel and the 3.3 V parts of that unit (check 3).
    - Bridges at the fine-pitch parts: U8, U11, U15 and J1, covered by the ordered X-ray and inspection (ORDER.md:28).
  - **Foreseeable misuse:**
    - A radar soldered face-down (C1).
    - "Dedicated charger" selected with a weak source: brown-out only, harmless.
    - A QC or other high-voltage charger: the ESP32's D+ pull-up stops the handshake, and OVLO at 6.27-6.48 V disconnects in any case. The TPS25200 output clamp of 5.25-5.55 V protects the LD2412.
  - **Random part failures:**
    - U15 failing short: the source's own limit applies.
    - U2 failing high: U16 does not prevent overvoltage. This is not a hazard (5 V maximum), only possible loss of that unit.
    - A radar module short: limited by U13/U14.
- **Shared causes across both units:** the same reflow profile (B1), the same U8 mask and paste design (B2), the same depanelling procedure (C3) and the same firmware. No shared footprint, polarity or BOM error was found.
- **Hazard bound.** The PETG case contains no energy source beyond those listed above. The highest continuous dissipation is the SGM2210 LDO: 1.7 V x 22 mA average ≈ 37 mW, with 205 mA pulses. There is no credible ignition path in the supported configurations.

## 5. Findings

### B1. The reflow window for U4 (ESP32-C6-WROOM-1) and U6 (SCD41) overlaps only by a few seconds; the order quotes only the Sensirion limits

- **Anchor:**
  - U4 at fab/climasense-2.0-cpl.csv:102 (`U4,116.045mm,-77.000mm,Top,90`); U6 at fab/climasense-2.0-cpl.csv:104.
  - order/ORDER.md:28: "Keep U6 (SCD41) and U7 (SGP41) at or below 245 C … U6 requires … less than 60 s above 220 C … Please keep your standard profile (240 +-5 C) within that, and tell us if you cannot."
- **Sources:**
  - Espressif, ESP32-C6-WROOM-1 & WROOM-1U datasheet v1.4, section 12.3, Figure 12-1, p46 (https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_datasheet_en.pdf). It gives a peak of 235-250 °C, a "peak time" of 30-70 s above 230 °C, 60-90 s above 217 °C, and a single reflow.
  - Sensirion, SCD4x datasheet v1.7 (April 2025), section 4.5, Table 41, p26 (https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf). It gives TL > 220 °C for tL < 60 s; TP ≤ 245 °C for tP < 30 s; ramp-up < 3 °C/s; ramp-down < 4 °C/s above TL.
- **Calculation.**
  - t(>217 °C) - t(>220 °C) equals the time to rise and fall through 3 K. At 1-3 °C/s up and at most 4 °C/s down, that is about 2-6 s.
  - Both makers are satisfied only when t(>220) ≈ 54-59 s and t(>217) ≈ 60-65 s. A t(>230) of at least 30 s and a peak below 245 °C are also needed; those fit.
  - So the window is about 5 s wide. The other limits (peak, ramp rates, U7's 30 s at peak) are compatible.
- **What could fail, and why.**
  - Told only the Sensirion limit, the assembler may shorten the time above liquidus below Espressif's minimum of 60 s. That would weaken wetting at U4's castellations and 3 x 3 EPAD.
  - Or it may keep its standard TAL and exceed the SCD41's tL by several seconds. Sensirion gives no data on what happens beyond its limits.
- **Evidence against.**
  - The window is achievable on a convection oven.
  - SAC305 pastes commonly accept 45-90 s above liquidus.
  - U4's joints are visible castellations, checked by AOI.
  - The order already asks the assembler to report if it cannot comply.
- **Units exposed:** both (one profile, so this is a shared cause).
- **Recovery:** U4 joints can be reflowed by hand. U6 cannot be reworked; Sensirion allows one reflow, and the order forbids rework.
- **Catchable before production?** Yes. With production-file confirmation and no automatic placement confirmation, the profile can be reviewed in time.
- **Correction (smallest):** add one sentence to the assembly remark:
  > "U4 (ESP32-C6-WROOM-1) requires 60-90 s above 217 °C and 30-70 s above 230 °C (Espressif datasheet v1.4, Fig. 12-1). Please aim for about 60 s above 217 °C while staying below 60 s above 220 °C, and send the measured profile before production."

  Separately: do not judge CO2 accuracy during the first five days after reflow. Sensirion p26 states that minor temporary deviations are restored within at most five days.
- **Priority:** B (process margin and yield). No PCB change.

### B2. The single U8 (BMP581) mask opening exposes ten fan-out stubs, which reduces the standoff margin the order requires

- **Anchor:**
  - hardware/climasense.kicad_pcb:1636-1640: a mask-only pad of 2.30 x 2.30 mm at the U8 origin (207, 84.95), i.e. (107.0, 24.95) in board coordinates.
  - Pads 1-10 at kicad_pcb:1642-1711 and pads.txt:538-548: 0.325 x 0.30 mm on F.Cu and F.Paste. The nets are +3V3_SENS, /I2C_SCL, GND, /I2C_SDA, +3V3_SENS, +3V3_SENS, GND, GND, GND and +3V3_SENS.
  - order/ORDER.md:24 asks to keep the 2.30 mm opening. order/ORDER.md:28 requires at least 25 µm of solder height and at least 50 µm of clearance, with full-size apertures.
- **Measurement.** I ran `scratch/scripts/copper_in_opening.py` with U8 and the rectangle 105.85 23.8 108.15 26.1.
  - Each of the ten 0.15 mm tracks has 0.0667 mm² inside the opening. Of that, about 0.15 x 0.225 = 0.034 mm² lies outside its own pad, between the pad's outer edge at 0.925 mm and the mask edge at 1.15 mm from centre.
  - That adds about 35 % to the 0.0975 mm² pad. All stubs are on the same net as their pad and run outward, so they cannot bridge.
- **Source.** Bosch Sensortec BST-BMP581-DS004-13, landing pattern and handling notes, p69 (https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf):
  - pads 0.325 x 0.30 at 1.525 mm centre spacing;
  - at least 200 µm between pads;
  - no vias or traces under the sensor;
  - no solder mask under the sensor;
  - 20 µm mask clearance.

  The board complies: the gaps are exactly 0.20 mm and the opening is 0.15 mm larger than the body on each side. One sentence in the same Bosch section suggests lands should be the package pad plus 25 µm per side. The drawing dimensions, which the board follows, do not show this, so Bosch's text is internally inconsistent here.
- **Calculation.**
  - A 0.10 mm stencil with 1:1 apertures gives 0.00975 mm³ of paste per pad, or about 0.0049 mm³ of metal at about 50 % by volume.
  - Spread over the pad alone, that is about 50 µm high. Spread over pad plus stub, it is about 37 µm (uniform-spread estimate).
  - That is still above the 25 µm requirement, so this is a loss of margin, not a predicted failure.
- **What could fail.** A low or uneven standoff stresses the LGA, which can cause a pressure offset. That is lost accuracy on that sensor, not a hazard.
- **Units exposed:** both (shared design).
- **Evidence against:**
  - the estimate stays above 25 µm;
  - JLC is asked to confirm its process capability (ORDER.md:28);
  - X-ray is ordered. X-ray shows bridges and voids but not height.
- **Recovery:** replacing U8 needs hot air, which the order forbids for JLC; the owner could do it.
- **Test that catches it:** after assembly, compare the BMP581 with a local reference, such as a nearby weather station's sea-level value corrected to the room's altitude. A difference of more than about 1 hPa points to soldering stress. The result decides whether the next revision changes the mask.
- **Correction (smallest):** none for this batch. For a later revision, shrink the opening to the body plus about 50 µm (2.10 x 2.10 mm). That still leaves no mask under the sensor but covers the stubs outside the body.
- **Priority:** B (yield margin). No PCB change for this order.

### C1. Radar soldered face-down: both J6 rows are symmetric, so a reversed module drops in (foreseeable misuse, contained to one unit)

- **Anchor:**
  - J6 pads (pads.txt, J6 group): LD2412 row 1-4 at y 3.9, x 84.19/86.73/89.27/91.81 (TX, RX, GND, 3V3-NC); row 5-7 at y 30.1, x 85.46/88.00/90.54 (OUT-NC, GND, RADAR_5V). The LD2410S column at x 96.46, y 18.78/16.24/13.70/11.16/8.62 (3V3, GND, TX, RX, OT2-NC).
  - nets.csv:216-236.
  - Silkscreen pin names, 1.0 mm high with a 0.15 mm stroke, from J6's own footprint: TX/RX/GND/3V3 at y 5.65, OUT/GND/5V at y 28.45, and OT2/RX/TX/GND/3V3 at x 95.41.
  - CONTEXT.md:40 (the owner fits the module); DIMENSIONS.md:6-7 ("soldered into J6 from the component side").
- **Sources:**
  - HLK-LD2412 user manual V1.01, pp7-9 (https://d.hlktech.net/download/HLK-LD2412/1/HLK-LD2412%20Human%20presence%20sensor%20module%20user%20manual%20V1.01%20(1).pdf): pin order OUT, GND, +5V and TX, RX, GND, 3V3; rows 26.20 mm apart; module 28 x 11 mm.
  - HLK-LD2410S user manual V1.04 (Chinese), Tables 2-1 and 3-2 (h.hlktech.com): J2 pin order 3V3, GND, OT1/TX, RX, OT2; supply 3.0-3.6 V.
- **Mechanism.**
  - Both LD2412 rows are centred on x = 88.00, and the LD2410S row on y = 13.70. A module with its header fitted on the antenna side and mounted face-down still enters the holes, but each row is reversed:
    - LD2412: OUT gets RADAR_5V (J6.7); the module's 3V3 lands on /RADAR_TX (IO19); the module's GND lands on /RADAR_RX (IO18).
    - LD2410S: OT2 gets RADAR_3V3 (J6.8); the module's GND lands on /RADAR_RX (IO18); its RX goes to GND.
  - A 180° in-plane rotation of the LD2412 does not fit, because it would put a 4-pin row into 3 holes at different x. The LD2410S flipped about its row would place the body over U6 (6.8 mm tall). Both alternatives are rejected.
- **Consequence.** The module is probably damaged. Current through IO18/IO19's ESD diodes is limited only by U13 (240-350 mA) or U14 (331-454 mA), so those ESP pins could be lost.
  - The harm stays within one unit.
  - It is not a hazard: at most 0.35 A x 5 V or 0.45 A x 3.3 V, with TPS25200 thermal shutdown.
  - Exposure begins at the first power-up after the module is fitted. The LD2410S rail is live whenever the sensor rail is on, because U14's EN is SENS_EN.
- **Evidence against:**
  - The pin names are printed at JLC's minimum legible size.
  - The firmware never drives IO18/IO19; they are released as inputs (board.cpp:108, 556).
  - RADAR_5V switches on only on request.
- **Check:** with the module fitted and the board unpowered, use the multimeter's continuity range:
  - from the module pin labelled +5V (LD2412) to TP28, or from the module pin labelled 3V3 (LD2410S) to C41 pin 1;
  - from the module's GND pin to TP4;
  - and confirm there is no continuity from TP28 to TP4.

  If any reading is wrong, refit the module before power. Then do the first power-up with the module under supervision.
- **Correction:** none needed on the PCB. An optional face-up or antenna-side mark on the legend in a later revision.
- **Priority:** C (misuse; consistency of the owner-assembly instructions).

### C2. No thermal vias in the U4 EPAD, unlike Espressif's recommended land pattern

- **Anchor:**
  - U4 pad 29 (EPAD, GND; nets.csv:361): nine 0.8 mm squares at 1.25 mm pitch.
  - The U4 footprint in hardware/climasense.kicad_pcb (Reference at line 14970).
  - `scratch/scripts/via_in_pad.py` finds no vias in any SMD pad.
- **Source:** ESP32-C6-WROOM-1 datasheet v1.4, Figure 11-1, p44. The land pattern matches in every other respect: 28 pads of 1.5 x 0.9 mm at 1.27 mm pitch, and a 3 x 3 array of 0.8 mm squares.
- **Effect.** The module runs warmer under sustained TX. The peak is 382 mA x 3.3 V ≈ 1.26 W (Table 6-4, p27); the average with MQTT reporting is far lower. The EPAD still solders to the top copper.
- **Evidence against:**
  - Espressif shows the vias only in a recommendation figure, with no requirement text.
  - Tented vias inside the EPAD would add a risk of voids.
- **Units exposed:** both; it is not batch-relevant.
- **Check:** feel the module during the supervised run. No action for this batch.
- **Priority:** C.

### C3. Depanelling stress at the sensor end, at the requested 103-109 mm bottom tab

- **Anchor:**
  - order/ORDER.md:24: "Please place one tab on the bottom edge between 103 and 109 mm: it holds the sensor end." There are no tabs on the top edge from 97 to 127 mm.
  - The internal slots (DIMENSIONS.md:142-143) leave the sensor end (x > 101.5) joined by three bridges, at y 0-3, 14.5-19.5 and 31-34.
  - Nearby parts: U8 at (107.0, 24.95), about 9 mm from the tab line; U11 at (112.8, 28.5); U6 at (109.0, 7.5).
- **Source:**
  - JLC capabilities (https://jlcpcb.com/capabilities/pcb-capabilities): mouse-bites "serrated edges will remain"; a breakaway tab with mouse-bites is at least 5 mm wide.
  - Bosch p69: avoid mechanical stress on the BMP581.
- **Mechanism.** Snapping the bottom rail bends the board at each tab. At the 103-109 tab, the bend is applied to a section already weakened by the slots, next to the stress-sensitive U8 and the large U6 LGA.
- **Evidence against:**
  - The tabs are short and break at low force.
  - The board is 1.6 mm thick.
  - The owner already trims the stubs (ORDER.md:24).
- **Units exposed:** both, through the same procedure. Recovery for U6/U8 needs rework.
- **Correction:** cut this tab, and preferably all bottom tabs, with a sharp side cutter while supporting the sensor end, instead of snapping the rail. Then look at the U6 and U8 edges.
- **Priority:** C (process).

### 5.4 Observations without priority (harmless loss of function, or outside the hardware batch risk)

- **O1. No radar data.** The firmware never reads the radar. A search for "uart", "LD2410", "LD2412" or "presence" finds nothing. Radar support is limited to switching the supply and releasing the pins (board.cpp:538-563) and the portal's "No radar installed" option (page.cpp:392-396). Presence detection therefore does not work with either module. This is a firmware gap and harmless.
- **O2. CO2 readings after reflow.** SCD41 readings may deviate for up to five days after reflow (SCD4x v1.7, p26). Do not reject a sensor on CO2 accuracy during that time.
- **O3. Charger setting.** "Dedicated charger" with a weak source leads to brown-out and resets (UVLO/PG 4.27-4.42 V). This is harmless.
- **O4. U14 and SENS_EN.** U14 is enabled by SENS_EN, not RADAR_EN. The LD2410S is therefore powered whenever the sensor rail is on, even when "No radar installed" is set. This is consistent with its tiny current and the 1.5 A budget, and harmless.

## 6. Datasheet findings, part by part (matches, gaps, rejected options)

| Part | Item, value or bound | Conditions | Source (revision, page or figure) | Result |
|---|---|---|---|---|
| U15 TPS259474L | RILM = 3334/ILIM; R42 1.65 kΩ gives 2.02 A; limit 1.80/2.03/2.20 A | circuit breaker, latch-off (L) | TI SLVSFC9C (Oct 2020, revised May 2026), Eq. 5 and section 7.3.5.2 p30; EC pp8-11 | match; about 0.9 A above the worst-case load |
| U15 | ITIMER open = "fastest response to overcurrent events" | pin 10 not connected (nets.csv:394) | pin table p5 | accepted; nuisance trip rejected (load ≤ 0.9 A) |
| U15 | UVLO, OVLO and PGTH dividers as in section 3.2 | 25 °C to hot | EC pp8-11 | match |
| U15 | EN/UVLO, OVLO, PGTH, PG absolute maximum 6.5 V | EN/UVLO is 1.79 V at VBUS 6.48 V; BUCK_EN at most 2.67 V | p7 | match |
| U15 | dVdt: R43 100 Ω in series with C43 10 nF is not in TI's typical application | µA-level dVdt current, so the drop is negligible | typical application p43 | departure, harmless; recommended C value kept |
| U15 | RPW pinout | | pin table | match |
| U2 TPS62932 | VFB 788-812 mV (0-85 °C) gives +3V3 = 3.257-3.358 V with 470/150 Ω at 0.1 % | | TI SLUSEA4D (Aug 2022), EC pp5-8 | match |
| U2 | RFBB 150 Ω against TI's suggested 10 kΩ | 5.3 mA bleed (17 mW) | p19 | departure, justified: it absorbs D6's reverse leakage (PMEG3050EP IR 330 µA typical at 5 V, 25 °C), so +3V3 cannot drift up at light load. No adverse effect in normal use. |
| U2 | 2 A rating, HS limit about 3.3 A; RT = GND gives 1.2 MHz; L 2.2 µH as in the table; SS 10 nF; BST 100 nF; EN absolute maximum 6 V; COUT 47 µF nominal (≈ 30 µF effective) | | EC and section 8, p28 | match |
| U3 SGM2210-3.3 | SOT-23-5 pinout 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT; 300 mA; effective COUT 1.5-22 µF (about 12 µF here); CIN ≥ 1 µF; reverse-current protection | | SG Micro SGM2210 Rev B.2 (sg-micro.com product page) | match; order remark on U3 orientation checked |
| U13/U14 TPS25200 | R28 330 kΩ gives 240/293/350 mA (U13); R32 ∥ R33 = 248 kΩ gives 331/390/454 mA (U14); output clamp 5.25-5.55 V; EN pull-downs present | | TI SLVSCJ0F (July 2025), EC pp4-5 | match; LD2412 margin is 40 mA |
| U16 TLV803EA30 | VIT- 2.94-3.06 V, VHYS 0.9-1.5 % (VIT+ ≤ 3.106 V), about 200 ms, open-drain active-low; DBZ pinout 1 GND, 2 RESET, 3 VDD | | TI SLVSES2J p8 | match. Replaces Espressif's RC on EN, which improves brown-out behaviour |
| U1 TPD2E2U06 | DCK pinout 1 IO1, 2 IO2, 3 GND; VRWM 5.5 V | | TI datasheet | match; the single pin faces J1, as the remark says |
| U4 ESP32-C6-WROOM-1-N8 | pin table matches the netlist; VDD33 3.0-3.6 V; TX peak 382 mA; MSL3 | | Espressif v1.4, Table 3-1, Table 6-4 p27 | match |
| U4 | land pattern | | Fig. 11-1 p44 | match except thermal vias (C2) |
| U4 | reflow 235-250 °C; 60-90 s above 217 °C; 30-70 s above 230 °C; single pass | | Fig. 12-1 p46 | narrow overlap (B1) |
| U4 | antenna keep-out: rule area on F.Cu and B.Cu; no copper at x 0-6.5; H1/H2 are NPTH without copper | | section 11 (placement points to Espressif's hardware design guidelines) | match |
| ESP32-C6 chip | reset states: GPIO2/3/8/10/11 no pull; GPIO9 weak pull-up; U0TXD (GPIO16 = EPD_DC) output with weak pull-up, and the ROM log toggles DC while CS (GPIO17, R20 + weak pull-up) is high; GPIO18-23 weak pull-up, so the LEDs are off | | Espressif ESP32-C6 datasheet v1.6, Table 2-1 p16-17 | match; harmless |
| ESP32-C6 ADC | ATTEN1 (2.5 dB) reads 0-1300 mV | CC node at most 1.045 V | same document | match |
| USB-C CC | effective Rd = 5.1 kΩ ∥ 205.1 kΩ = 4.98 kΩ, inside 5.1 kΩ ± 10 % | | USB Type-C specification value (not re-fetched) | match; firmware bands match the computed nodes (source_current.cpp:27-33) |
| J1 HRO TYPE-C-31-M-12 | signal pads 8 x 0.30 and 4 x 0.60 at 0.5 pitch, length 1.14 mm; pegs Φ0.60 at 5.78 mm; shell slots 0.60 wide, 1.40 mm (front) and 1.70 mm (rear) long, 8.65 mm apart; board edge 5.79 mm from the peg line (y 33.99 against 34.0) | | HRO drawing, LCSC copy C165948 | match; rings are 0.20 mm against HRO's 0.15, within JLC's 0.18 mm minimum, as the remark says |
| SW1/SW2 Alps SKRTLBE010 | terminals 0.75/0.6/0.75 x 1.8 mm, mounting pads 1.3 x 0.9 mm; prohibited copper area 2.0 x 1.2 mm is clear; rated 50 mA 12 V; no washing | | Alps drawing, LCSC copy C127481 | match (remark: no washing) |
| J5 KH-FPC0.5-H2.0SMT-24P-QCHF | dual-contact; pads 0.25 x 1.30 mm; 1.03 mm gap to the anchors; FPC enters from the anchor side (+x) | | Kinghelm 8.01A0-series drawing, LCSC copy C3249999 | match |
| Panel GDEY0213B74 | pins 1-24 match the J5 nets, BS1 = GND; folded tail puts pin 1 at y ≈ 22.55 against pad 1 at 22.5 | | GoodDisplay specification 2021-03-17, pp6-7 | match |
| Panel | VCI 2.2-3.7 V; 3.5 mA typical; 10.5 mW typical; full refresh 3 s | | p10 | match; inside F1's hold current |
| Panel | reference circuit: L 47 µH; Si1308EDL; R 1 MΩ (R18); 2.2 Ω (R19); 3 x MBR0530; 4.7 µF; 1 µF caps rated ≥ 25 V | | p29 | match |
| Panel | F1 0.1 A PTC in series with the booster input | | | departure, justified (protects +3V3 from a booster fault); drop ≤ 21 mV at 3.5 mA |
| Q1 Si1308EDL | 30 V; VGS(th) 0.6-1.5 V; RDS(on) 0.185 Ω at 2.5 V; SOT-323: 1 G, 2 S, 3 D | VDS ≈ 20.5 V in the booster | Vishay si1308edl.pdf | match; meets GoodDisplay's VDS ≥ 30 V, Vth ≤ 1.5 V, RDS(on) ≤ 400 mΩ |
| D2-D5 MBR0530T1G | 30 V, 0.5 A, SOD-123; cathode is pad 1 (supplier footprint C82046 has the bar at pad 1) | reverse stress about 20 V | onsemi MBR0530T1/D | match |
| D6 PMEG3050EP | 30 V, 5 A; pin 1 K, pin 2 A; IR 330 µA typical at 5 V, 25 °C | | Nexperia datasheet (2023), LCSC copy C50603 (Nexperia site refused) | match |
| F1 MF-FSMF010X-2 | Vmax 15 V, Imax 40 A, Ihold 0.10 A and Itrip 0.30 A at 23 °C; Rmin 0.90 Ω, R1max 6.00 Ω; trip within 1.0 s at 0.50 A; Ihold 0.08 A at 40 °C | | Bourns MF-FSMF datasheet, p1 table and p2 derating | match |
| U6 SCD41 | pinout: KiCad is a 90° rotation, not mirrored | | Sensirion SCD4x v1.7, p5 | match |
| U6 | land pattern: pads 1.5 x 0.8 mm, mask 1.7 x 1.0 mm, paste 0.55 x 1.25 mm; EP 4.8 mm with 5.0 mm mask and four 1.8 mm paste squares; Ø0.6 mm relief area kept clear | | p24 | match |
| U6 | 175 mA typical / 205 mA maximum peak; supply ripple ≤ 30 mV | | p4 | match |
| U6 | soldering limits | | Table 41 p26 | see B1 |
| U7 SGP41 | pinout | | Sensirion SGP41 v1.0, p7 | match |
| U7 | VDD and VDDH 1.7-3.6 V; 3.0-4.2 mA | | p2-5 | match |
| U7 | 4.7 Ω + 1 µF on VDD, 1 µF on VDDH, n/a pin and die pad to GND | | Fig. 6, p13 | match (R14 4.7 Ω, UniOhm code "470K" = 4.70 Ω) |
| U5 SHT45-AD1B | do not solder the die pad and keep copper away from under the sensor; pinout | | Sensirion SHT4x V7.3, p16-17, Fig. 18 | match: NoCentralPad footprint, no F.Cu under the body; heater never used |
| U8 BMP581 | pinout is a rotation of the top view | | Bosch BST-BMP581-DS004-13, p46 | match |
| U8 | INT tied to GND and interrupt disabled; CSB high selects I2C; SDO high gives address 0x47 | | same document | match |
| U8 | landing pattern | | p69 | match; mask opening see B2 |
| U11 ICS-43434 | pinout: KiCad is a 180° rotation | | TDK DS-000069 v1.2, p10 (LCSC copy C5656610; TDK site refused) | match |
| U11 | L/R to GND selects the left channel; SD 100 kΩ pull-down (R25); VDD 1.65-3.63 V with 0.1 µF (C30) | | same document | match |
| U11 | land pattern and stencil, including the 4-segment ring; sound hole ≥ 0.5 mm | | p17 | match |
| U11 | do not clock the part while unpowered | the firmware holds the clocks low (board.cpp:413-427) | | match |
| U12 VEML6031X00 | top-view pinout and recommended footprint; VDD 2.5-3.6 V; address 0x29 | | Vishay VEML6031X00 Rev 1.4 (18 Dec 2025), p12 | match |
| D1 Everlight 19-337 | pins 1 -B, 2 -R, 3 -G, 4 +B, 5 +R, 6 +G (anodes to +3V3) | | supplier symbol C264519 only | match; maker datasheet not obtained (gap) |
| L1 XAL4020-222MEC | saturation and RMS current not verified against U2's 3.3 A HS limit | | Coilcraft site refused (403); Mouser connection reset | gap |
| L2 SWPA4030S470MT | 47 µH; rated current not verified against the GoodDisplay requirement (500 mA) | the actual peak is set by the SSD1680 loop and R19 | LCSC page has no PDF link | gap |
| LD2412 | 28 x 11 mm; rows 26.20 mm apart at 2.54 mm pitch; pin order; 5 V or 3.3 V supply; source must deliver more than 200 mA; 3.3 V I/O | antenna-up mounting | Hi-Link manual V1.01, pp7-9 | match (J6.1-J6.7); misuse see C1 |
| LD2410S | 3.0-3.6 V; 20 x 20 mm; J2 pins 1 3V3, 2 GND, 3 OT1 (TX), 4 RX, 5 OT2 | | Hi-Link manual V1.04 (Chinese), Tables 2-1 and 3-2 | match (J6.8-J6.12); exact J2 offset not dimensioned (within about 0.5 mm in the photo) |
| I2C bus | addresses 0x44, 0x62, 0x59, 0x47, 0x29 | | the sensor datasheets above | all unique |
| JLC rules | plated slot ≥ 0.5 mm and length ≥ 2 x width; NPTH ≥ 0.50 mm; non-plated slot ≥ 1.0 mm; PTH ring ≥ 0.18 mm minimum (0.25 recommended); PTH-to-track ≥ 0.28 mm; mask bridge 0.10 mm; 0.09 mm from mask openings to other traces; copper ≥ 0.2 mm from routed edges and slots; mouse-bite holes 0.5-0.8 mm, tab ≥ 5 mm; legend ≥ 1.0 mm high with ≥ 0.15 mm stroke | | JLCPCB capabilities page, fetched 2026-12-24 (scratch/dl/jlc_caps) | all met. The SW pads are 0.40 mm from the top edge; every allowed tab zone in ORDER.md:24 is at least 6 mm wide |

## 7. Proposed manual checks (multimeter only)

| # | When | Check | Expected | Fault it detects in time | Action if wrong |
|---|---|---|---|---|---|
| 1 | each board, before first power | resistance TP1 (VBUS) to TP4 (GND) | rises to about 48 kΩ (53 kΩ ∥ 542 kΩ) as the capacitors charge | VBUS-GND solder bridge at J1, or a shorted input part: the only short not covered by U15 | below about 1 kΩ: do not power; inspect J1 under magnification |
| 2 | before power | C1 or D5 cathode (+5V) to GND | about 20-25 kΩ (36.1 kΩ ∥ 80 kΩ plus inputs) | short on +5V (U2, U3, U13 or capacitors) | below 100 Ω: do not power; locate the short |
| 3 | before power | TP2 (+3V3) to GND | 0.55-0.65 kΩ (R3 + R4 = 620 Ω dominates) | an open R3 or R4. An open R3 would drive +3V3 toward 5 V and destroy U4 and the panel | above about 1 kΩ: check R3/R4 before any power. Near 0 Ω: short. |
| 4 | before power | TP31 to TP2 (F1), and TP31 to GND | 0.9-6 Ω across F1; well above 100 Ω to GND | F1 missing, or a booster short (Q1, D2-D4) | open F1: the panel will not refresh. Short: the PTC will trip, so fix it first. |
| 5 | first power, supervised (USB-C source) | voltage TP1, +5V, TP2, then TP3 once firmware enables the sensor rail | 4.75-5.25 V; ≈ VBUS; 3.26-3.36 V; ≈ 3.3 V | regulator or divider fault | if TP2 is above 3.40 V or below 3.20 V: unplug and recheck item 3. If VBUS is below 4.5 V: use a better source or cable. |
| 6 | first minutes of power | touch U15, U2, U3, L1 and U13 | at most warm | latent short or overload below the U15 limit | unplug |
| 7 | after fitting a radar, unpowered | continuity from the module's +5V (LD2412) to TP28, or its 3V3 (LD2410S) to C41 pin 1; module GND to TP4; no continuity from TP28 to TP4 | as stated | face-down module (C1) or a bridge at J6 | refit before power; first radar power-up supervised |
| 8 | after assembly | BMP581 compared with a local pressure reference (B2); CO2 judged only after day 5 (O2) | within about 1 hPa | soldering stress or standoff problem at U8 | record it; it informs the mask choice for the next revision |
| 9 | at depanelling | cut the tabs instead of snapping them, especially the bottom tab at 103-109 mm (C3) | | | |

## 8. What I could not check (gaps, separate from defects)

- **Missing datasheets:**
  - L1 Coilcraft XAL4020-222MEC (Coilcraft returned 403; eu.mouser.com reset the connection);
  - L2 Sunlord SWPA4030S470MT (no PDF on the LCSC page);
  - D1 Everlight 19-337/R6GHBHC-A01/2T (no PDF link; pinout taken from the supplier symbol only).
  - The risk is low: L1 carries less than 1 A in normal use, and L2's peak is set by the SSD1680 loop.
- **Maker sites that refused plain requests:**
  - TDK returned 503 and the JLC image link returned 404; I used the LCSC copy of TDK DS-000069 v1.2.
  - Nexperia returned 403; I used the LCSC copy.
  - Mouser reset the connection; I used the Sensirion originals instead.
  - The HRO, Alps, Kinghelm and an older SHT45 document are LCSC copies; Sensirion SHT4x V7.3 is the original.
- **Not available until production-file confirmation:** JLC's actual panel (rails, tab and mouse-bite positions) and its reflow profile (ORDER.md:13 and 18).
- **Not dimensioned by the maker:** the LD2410S J2 header offset, and the LD2412 header side or face convention.
- **Case fit:** the STEP files for the front shell, back shell, bracket and stand were not analysed. I only checked the DIMENSIONS.md tables for consistency with the board: part heights, PANEL [12.5,2.0,71.7,31.2] equal to the panel outline, FOLD_ROOM ≤ 76.0, the partition fins in the slots, and the mic port.
  - The panel tail fold with a 6 mm stiffener is plausible: its apex is at about x 75.7, inside FOLD_ROOM. This is not proven.
  - What goes into H1-H4 is unknown. Metal screws at (3.5, 3.5) and (3.5, 30.5) would sit about 4.5 mm from the antenna's y-extent.
  - Whether the case actuates SW1 as well as SW2 was not verified.
- **The 2D barcode position.** The placeholder (B.Silkscreen 10 x 2 mm at x 8.2-18.2, y 3.0-5.0) was not checked against JLC's size rule. JLC will query it at confirmation, and the issue is cosmetic.
- **Outside what I could assess:** RF performance (antenna, and the radar behind 0.9 mm of PETG), EMC, the acoustic duct, the thermal behaviour of the sensor chamber, and firmware behaviour beyond the power, cutoff and pin-handling paths I read.
- **No measurements exist.** Every number above is calculated from datasheets and files.

## 9. Also checked and found right (in addition to section 6)

- **Nets and polarity:**
  - every IC and connector pin against nets.csv;
  - CC: R1/R2 5.1 kΩ Rd and the R26/R27 tap;
  - D+/D- through U1 to IO12/IO13;
  - the I2C pull-ups R12/R13 2.2 kΩ to +3V3_SENS;
  - the LED resistors: R9 330 Ω (red), R10/R11 100 Ω;
  - every diode's orientation against the supplier footprint and the maker pinout;
  - D5 (GND to +5V clamp) and D6 (+3V3 to +5V) directions.
- **Order remarks against the files:**
  - U3: the side with three pins faces the top edge, pin 1 on the right.
  - U1: the single pin faces J1.
  - J1 paste at the legs, and its 0.5 mm overhang.
  - SW1/SW2 pads 0.40 mm from the edge.
  - Tab exclusion zones that match the parts and copper: tracks 0.7/0.9 mm inside the edges.
  - The unplated U11 port.
  - The U6/U8/U11 stencil requirements, as present in F_Paste.
- **Firmware power policy:**
  - the enables are held low until power is admitted;
  - the sensor bus is released before the rail turns off (board.cpp:463-465);
  - the radar serial pins are released before RADAR_5V turns off (board.cpp:556);
  - the cutoff ISR latches the enables;
  - revision detection is safe with R22 4.7 kΩ;
  - the CC bands are consistent with the hardware.
- **Rejected candidate failures, each tried and disproved:**
  - an eFuse nuisance trip;
  - CC injection when CC is shorted to VBUS;
  - a QC high-voltage handshake;
  - a TLV803 false reset;
  - F1 tripping in normal use;
  - SGM2210 overload;
  - LD2412 under-supply;
  - rev 1.0 misdetection;
  - booster over-stress: about 20 V against 30 V parts;
  - USB-C ring width against JLC's minimum;
  - a 180° in-plane radar rotation;
  - both radars fitted at once;
  - copper in the Alps keep-out area;
  - copper under U5;
  - copper in the antenna keep-out;
  - a via in an SMD pad;
  - a short between foreign copper and the U8 opening.
- **Sources.** URLs are given with each finding above. TI documents are at https://www.ti.com/lit/ds/symlink/{tps25947,tps62932,tps25200,tlv803e,tpd2e2u06}.pdf. Espressif's ESP32-C6 chip datasheet is at https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf. The remaining makers:
  - Bourns: https://www.bourns.com/docs/Product-Datasheets/mf-fsmf.pdf
  - Vishay: https://www.vishay.com/docs/63399/si1308edl.pdf and https://www.vishay.com/docs/80007/veml6031x00.pdf
  - onsemi: https://www.onsemi.com/download/data-sheet/pdf/mbr0530t1-d.pdf
  - Sensirion SGP41: https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf
  - Sensirion SHT4x: https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf
  - LCSC copies:
    - C165948 (HRO): https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf?productCode=C165948
    - C50603 (PMEG3050EP): https://datasheet.lcsc.com/datasheet/pdf/937470279fb81970d7c86a3788d96a25.pdf?productCode=C50603
    - C5656610 (ICS-43434): https://datasheet.lcsc.com/datasheet/pdf/71ad5077f354aad3d252d8bdaf2401d5.pdf?productCode=C5656610
    - C127481 (Alps): https://atta.szlcsc.com/upload/public/pdf/source/20181204/C127481_0A1C13674ACF7C9D02B0902B46D7B7B6.pdf
    - C3249999 (Kinghelm): https://atta.szlcsc.com/upload/public/pdf/source/20220629/633C83565BE24A7B3CAFADDB9ED0C8B1.pdf
  - Hi-Link LD2410S: http://h.hlktech.com/download/HLK-LD2410S-24G/1/HLK-LD2410S-%E7%94%A8%E6%88%B7%E6%89%8B%E5%86%8C_V1.04%20%20.pdf
  - Every downloaded file is kept in `scratch/dl/<part>/`.
