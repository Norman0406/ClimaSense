# RESULT: blind review 986290dc, circuit and firmware fit

Scope (from BRIEF.md): four functions. (1) The +3V3 converter and everything on that rail. (2) Reset and start. (3) Display supply and interface. (4) Radar and sensor supplies and their serial lines.
Candidate: ClimaSense revision 2.0, 2 prototypes assembled by JLCPCB. The owner fits the radar (J6) and the panel (J5).
Date: 2026-12-24. Reviewer: review sub-agent, blind assignment. No board exists, so every number here is from documents or calculation.

## 0. Result at a glance

| Function | Works as built? | Tightest margin | Faults |
|---|---|---|---|
| 1. +3V3 converter and rail | Yes | Rail 3.252–3.361 V (0–85 °C) against ESP32 3.0–3.6 V: about 0.24 V each side | none in design. Assembly screening proposed (section 6) |
| 2. Reset and start | Yes | Supervisor release at most 3.189 V against rail minimum 3.252 V: about 60 mV. Trip under a 0.35 A load step: about 65 mV | C3 (future eFuse burning) |
| 3. Display supply and interface | Yes | 30 V diode and FET ratings against about 20–21 V in use (×1.45) | C2 (handling: J5 is always live) |
| 4. Radar and sensor supplies, serial lines | Yes, for the fitted parts and both radar options. Radar firmware does not exist yet | U13 minimum current limit against the LD2412's ">200 mA": 1–26 % by estimate | B1, B2, C1, C4 |

Findings: **A 0, B 2, C 4.**

| ID | Prio | Finding | Anchor | Smallest check or correction |
|---|---|---|---|---|
| B1 | B | LD2410S option: the buck's light-load pulse rate (about 50–170 kHz) and the Wi-Fi load steps put spectral lines below 100 kHz on the radar supply. Hi-Link asks for none | J6 pad 8 /RADAR_3V3 ← U14 ← +3V3 (pads.txt:231, nets.csv:218-220, 22) | Before relying on LD2410S data, compare false presence on board power against a clean 3.3 V source. If worse on the board, filter the supply in the next revision or use the LD2412 |
| B2 | B | LD2412 option: U13's minimum current limit (R28 = 330 kΩ) is only 1–26 % above the module's ">200 mA" supply requirement in the worst case. Typical is about 290 mA | U13 pin 2, R28 (nets.csv:229-230); /RADAR_5V, J6 pad 7 (nets.csv:221-224, pads.txt:230) | With the LD2412 running, compare TP28 with TP32 and watch for module resets. Only if it limits, fit R28 = 270 kΩ 1 % (298/358/424 mA) |
| C1 | C | An LD2412 fitted antenna-down (mirrored) still enters all seven holes and puts 5 V on its OUT pin | J6 pads 1-7 (pads.txt:224-230), footprint lib/climasense.pretty/HiLink_LD2412_LD2410S.kicad_mod:629-683 | Before the first radar-on command, confirm the antennas face away from the board and the module's labels sit over the board's labels. Optional later: mark pad 1 or "antenna up" |
| C2 | C | J5 VCI/VDDIO is permanently on +3V3. The panel maker forbids plugging or unplugging while powered | J5 pins 15/16 (pads.txt:211-212, nets.csv:13-14) | Unplug USB before opening the J5 lock or handling the FPC. Never close the lock without an FPC. Keep insertions few (20-cycle rating) |
| C3 | C | ESP32-C6: VDDPST2 should not exceed 3.3 V while eFuses are written. The rail is 3.307 V nominal (up to 3.361 V) | R3/R4 (nets.csv:17, 74-76); sdkconfig.defaults:75-78 | None now: the firmware writes no eFuses. If eFuses are ever burned, use a unit reading ≤ 3.30 V at TP2, or re-check the margins before lowering Vout |
| C4 | C | The LD2410S supply (U14) follows SENS_EN, but the firmware releases the radar serial pins only when RADAR_EN changes | /SENS_EN → U3 EN and U14 EN (nets.csv:246-249); board.cpp:463-466 against 555-558 | When a radar UART driver is written, stop it and release IO18/IO19 whenever SENS_EN goes low too, and start it only after U14 is on |

## 1. Isolation, inherited hints and inputs

- Isolation: I worked only in this folder and its `scratch/`, plus public maker documents. I opened no parent or sibling folder, repository file, history, project guide or other report.
  - One unneeded `git status` ran inside this folder after the result was written. Its only output was that this folder is untracked in an enclosing repository. No file, history or content outside the folder was read, and nothing was committed.
- Inherited hints:
  - The assignment message contained no engineering hints.
  - AGENTS.md, loaded automatically by the tool, holds only process rules for blind reviews. It has no engineering content.
  - The supplied inputs make claims, and I treated them as claims, not facts. CONTEXT.md: "no board of this revision exists yet, so there are no measurements"; the supported supplies and radar options; supervised bench first, unattended only after a later release; multimeter only; component side facing the room. order/ORDER.md: U3 and U1 placed by physical orientation; J5 lock left as delivered; J6 left empty. I checked those claims inside my scope: U3 orientation against pads.txt and the SGM2210 pinout, the J5 lock against the Kinghelm note, J6 as not assembled. All are consistent.
  - The firmware comments and the schematic's explanatory notes were removed, so no design intent was inherited from them.
- Inputs used:
  - BRIEF.md and CONTEXT.md.
  - hardware/: schematic.pdf, climasense.kicad_sch and .kicad_pcb, netlist.net, nets.csv, parts.csv, pads.txt, lib/climasense.pretty.
  - fab/: climasense-2.0-bom.csv and -cpl.csv.
  - supplier-footprints/*.json (EasyEDA records).
  - order/ORDER.md.
  - mechanical/: DIMENSIONS.md and GDEY0213B74-specification-2021-03-17.pdf.
  - firmware/ (sources and sdkconfig.defaults).
- Inputs not used: the case STEP files (fold room taken from DIMENSIONS.md only); the Gerbers (pads came from pads.txt and the board file); parts outside my four functions.
- Missing inputs, which are evidence gaps and not defects:
  - Any measurement: load step, ripple, start-up, temperatures.
  - A radar firmware driver: none exists, because there is no UART code.
  - MLCC DC-bias data for the Samsung parts.
  - The PMEG3020EP datasheet (refused, see section 8).
  - LD2410S peak current and LD2412 5 V tolerance (the maker states neither).
  - The panel FPC width tolerance.

## 2. Inventory (as built, from nets.csv, parts.csv, pads.txt and the BOM/CPL)

**Function 1: +3V3 converter.**
- U15 TPS259474LRPWR eFuse, from /VBUS to +5V:
  - UVLO divider R44 + R34 (196 kΩ + 196 kΩ, 0.1 %) over R35 150 kΩ.
  - OVLO divider R36 43 kΩ over R37 10 kΩ.
  - PGTH divider R38 26.1 kΩ over R39 10 kΩ, sensing +5V.
  - ILM R42 1.65 kΩ. dVdt through R43 100 Ω to C43 10 nF. ITIMER open. PG drives /BUCK_EN.
- U2 TPS62932DRLR buck:
  - 1 RT = GND; 2 EN = /BUCK_EN (R40 47 kΩ from +5V, R41 33 kΩ to GND, U15 PG open drain); 3 VIN = +5V; 4 GND.
  - 5 SW to L1 XAL4020-222ME 2.2 µH; 6 BST via C38 100 nF/16 V X7R; 7 SS with C39 10 nF.
  - 8 FB from R3 470 Ω over R4 150 Ω, both 0.1 % thin film.
- +5V rail parts: C1 22 µF, C3 10 µF, C44 4.7 µF, C34 and C37 100 nF; D5 MBR0530 (K = +5V, A = GND); TP32.
- On +3V3:
  - Capacitors: C2 and C5 22 µF/25 V X5R 0805; C7 and C40 1 µF; C17 1 µF/50 V; C6 100 nF.
  - D6 PMEG3020EP (A = +3V3, K = +5V).
  - Pull-ups: R6 10 kΩ (EN), R7 10 kΩ (GPIO9), R8 10 kΩ (GPIO8/EPD_RST), R20 100 kΩ (EPD_CS).
  - LED D1 anodes; F1 to the panel booster; J5 pins 15/16.
  - Loads: U14 IN, U16 VDD, U4 3V3 (pin 2); TP2.

**Function 2: reset and start.**
- U16 TLV803EA30DBZR: 1 GND, 2 RESET (open drain) = /RESET, 3 VDD = +3V3.
- SW1 from /RESET to GND. R53 330 Ω from /RESET to /EN.
- /EN: R6 10 kΩ to +3V3, C48 10 nF, TP33, U4 EN (pin 3).
- Straps: GPIO9 = /BOOT (R7, SW2 to GND); GPIO8 = /EPD_RST (R8); GPIO15 = EPD_SCK; GPIO4/GPIO5 = mic SCK/SD (R47, R25 100 kΩ pull-down); GPIO16 = U0TXD = EPD_DC; GPIO17 = U0RXD = EPD_CS (R20).

**Function 3: display.**
- J5 Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF (dual contact):
  - Pins 1 NC, 2 GDR, 3 RESE, 4 NC, 5 VSH2, 6–7 NC, 8 GND (BS1), 9 BUSY, 10 RES#, 11 D/C#, 12 CS#, 13 SCL, 14 SDA.
  - 15 and 16 +3V3, 17 GND, 18 VDD, 19 NC (VPP), 20 VSH1, 21 VGH, 22 VSL, 23 VGL, 24 VCOM; MP GND.
- Booster:
  - F1 MF-FSMF010X-2 from +3V3 to /EPD_3V3F, with C25 4.7 µF/25 V and TP31.
  - L2 SWPA4030S470MT 47 µH from /EPD_3V3F to /EPD_SW.
  - Q1 Si1308EDL: G = GDR, S = RESE, D = SW. R18 1 MΩ from GDR to GND; R19 2.2 Ω from RESE to GND.
  - D2, D3, D4 MBR0530. C26 4.7 µF/50 V pump capacitor.
  - VGH: C22 + C27; VGL: C23 + C28 (2 × 1 µF/50 V each).
  - C18 VDD, C19 VSH1, C20 VSH2, C21 VSL, C24 VCOM: 1 µF/50 V each.
- Firmware: SPI2, mode 0, 4 MHz; pins MOSI 20, SCK 15, CS 17, DC 16, RST 8, BUSY 6 (pins.h:112).

**Function 4: radar and sensors.**
- U13 TPS25200DRV (5 V radar switch):
  - IN = +5V, OUT = /RADAR_5V (C35 22 µF, TP28) to J6 pad 7.
  - EN = /RADAR_EN = IO3, with R15 100 kΩ pull-down and TP26. ILIM R28 330 kΩ. FAULT NC.
- U14 TPS25200DRV (3.3 V radar switch):
  - IN = +3V3, OUT = /RADAR_3V3 (C41 1 µF) to J6 pad 8.
  - EN = /SENS_EN = IO10, with R21 100 kΩ pull-down. ILIM R32 330 kΩ ‖ R33 1 MΩ = 248 kΩ. FAULT NC.
- J6 (owner-fitted):
  - LD2412 position: pads 1 TX, 2 RX, 3 GND, 4 NC (module 3V3); 5 NC (OUT), 6 GND, 7 5V.
  - LD2410S position: pads 8 3V3, 9 GND, 10 TX (OT1), 11 RX, 12 NC (OT2).
  - Serial: /RADAR_TX → R52 330 Ω → IO19; IO18 → R51 330 Ω → /RADAR_RX. TP16 and TP25.
- Sensor supply:
  - U3 SGM2210-3.3: IN = +5V, EN = /SENS_EN, OUT = +3V3_SENS (C4 and C9 4.7 µF/50 V, C12 1 µF, 100 nF parts, TP3).
  - R14 4.7 Ω with C11 1 µF feeds the SGP41. I²C pull-ups R12 and R13 2.2 kΩ to +3V3_SENS. Mic series resistors R29, R30, R47 100 Ω.
- Firmware pins: radar_tx = 18, radar_rx = 19, radar_en = 3, sens_en = 10 (pins.h:104-108).

## 3. Intended operation, established first

1. **Plug-in.**
   - The eFuse turns on when VBUS reaches 4.336 V (4.28–4.42 V with UVLO 1.183–1.223 V, TPS25947 p9). It turns off below 3.939 V (3.89–4.03 V).
   - +5V then rises at about 0.2 V/ms: Eq. 4, p30, CdVdt (pF) = 2000/SR; IdVdt spread 0.81–3.82 µA (p11) gives about 0.07–0.35 V/ms. That is about 25 ms (14–68 ms) to 5 V, with about 7 mA of inrush.
2. **Buck enable.** PG releases /BUCK_EN when +5V reaches 4.332 V (4.27–4.42 V; PGTH p10). The R40/R41 divider then gives EN = 2.06 V, above VEN_RISE max 1.28 V and below the 6 V absolute maximum.
3. **Soft start.** tSS = 10 nF × 0.8 V / ISS (4.5–6.5 µA, p7) = 1.23–1.78 ms. Start into a pre-biased output is monotonic (p16, p21-22).
4. **Reset release.** TLV803E releases /RESET 130–270 ms after +3V3 passes VIT+. EN rises with τ = R6 × C48 = 100 µs. ESP32 needs tSTBL ≥ 50 µs (module Table 4-8, p16).
5. **Boot.**
   - GPIO9 high gives SPI boot.
   - During reset all loads are off: GPIO3 and GPIO10 have no pull at reset, and R15/R21 hold U13, U14 and U3 off. CS is high (R20 plus the U0RXD pull-up), so ROM traffic on U0TXD = EPD_DC is ignored by the panel.
   - prepare_rev2_pins parks and releases the switched pins (board.cpp:306-326; load_interlock.h:20-40).
6. **Normal running.**
   - Wi-Fi in min-modem power save (wifi.cpp:239-242). +3V3 load is about 20–45 mA idle (modem-sleep 14–38 mA, Table 5-10 p67, plus 5.3 mA divider) and up to about 354 mA peaks (Table 5-7 p66).
   - The panel is in deep sleep between updates and gets a hardware reset at every update (ssd1680.cpp:51-88).
   - The sensor rail is switched on by firmware (sensor_task.cpp:955-960) and waits 1000 ms before use (devices.h:35; SCD41 needs 30 ms).
   - Radar 5 V only on an MQTT command, gated by radar_power_allowed (main.cpp:450; board.cpp:532-561).
7. **Short interruption.**
   - +5V hold-up of about 25 µF at a 0.08–0.27 A input lasts about 0.1–0.3 ms to the PG fall (3.88–4.03 V). +3V3 (about 40 µF) then reaches VIT− in about 25–180 µs.
   - Once PG falls, a restart always goes through the new soft-start ramp (1.2–1.8 ms), during which the rail falls below VIT−. So every dip longer than about 0.1–0.5 ms ends in one clean supervisor reset (200 ms). Shorter dips ride through.
   - Recovery is automatic. Only an overcurrent of 1.80–2.20 A (RILM 1.65 kΩ, p9) latches the TPS259474L (L = latch-off, p4), and that needs a replug.
8. **Power-down.**
   - PG falls first, then the supervisor resets the ESP32 at 3.018–3.142 V. U13, U14 and U3 enables fall, and their discharge paths (TPS25200 OUT discharge, SGM2210 RDIS 95 Ω) empty the switched rails.
   - D6 keeps +3V3 ≤ +5V + VF.
   - Between PG fall and UVLO, the buck stays in regulation: 98 % duty with on-time extension (p16), so it needs VIN ≈ 3.5 V at 0.35 A, below the PG fall of ≥ 3.88 V. The buck's own UVLO (3.1–3.5 V falling, p6) is never the first to act.

## 4. Function verdicts

### 4.1 +3V3 converter and rail: works as built

- **Output voltage.** Vout = 0.8 V × (1 + 470/150) = 3.307 V.
  - VFB 788–812 mV (0–85 °C, p6) and the resistor ratio ±0.15 % (two 0.1 % parts) give 3.252–3.361 V.
  - Over −40 to 150 °C (784–816 mV) it is 3.236–3.378 V.
- **Limits of every device on the rail.**
  - ESP32-C6-WROOM-1: 3.0–3.6 V, absolute maximum 3.6 V (Tables 6-1/6-2, p26).
  - Panel VCI: 2.2–3.7 V, absolute maximum 4.0 V (GD p9/p10). The SSD1680 die itself allows −0.5 to 6.0 V (p41).
  - LD2410S (through U14): 3.0–3.6 V.
  - TPS25200 IN: 2.5–6.5 V. TLV803E VDD: up to 6 V. F1 Vmax: 15 V. Capacitors are rated 25 or 50 V.
  - Every limit is met with ≥ 0.24 V of margin.
- **Switch and inductor.** HS current limit 2.8–4.0 A (TPS62932, p6) against about 0.5 A peak demand. L1 Isat (30 % drop) 5.6 A > 4.0 A, Irms 4.0 A, DCR 35.2/38.7 mΩ.
- **Copper drop** (scratch/scripts/irdrop.py, 0.5 mΩ/sq): from L1 to R3 20 mΩ, to U16 13 mΩ, to U4 37 mΩ, to J5 49 mΩ, to F1 54 mΩ. That is ≤ 13 mV at U4 for a 0.35 A peak.
- **Light load (PFM).** Charge per pulse ≈ ½ × 0.53 A (IPEAK_MIN, p7) × (0.69 + 0.35 µs) = 0.275 µC. The pulse rate is 73 kHz at 20 mA, 164 kHz at 45 mA and about 280 kHz at 78 mA (Wi-Fi RX). Ripple is about Q/Ceff ≈ 7 mV p-p (estimate).
- **Load steps.** A 0.35 A Wi-Fi TX step droops about 23–40 mV. This is my estimate, not a TI figure (gap).
- **Output capacitance.** About 35–45 µF effective (estimate) against TI's typical 30 µF and minimum 10 µF for 3.3 V / 1.2 MHz / 2.2 µH (Table 10-2, p32, written for the TPS62933 family member). TI asks for load-transient and Bode validation when moving off the table (p32). That is not possible with a multimeter; the soak test in section 11 is the proxy.
- **Other paths by which current enters or leaves the rail.** All are bounded:
  - D6 leakage from +5V, unknown (data gap). It is absorbed by the 5.3 mA FB divider, which is a guaranteed sink in PFM.
  - CC_SENSE input through 100 kΩ: ≤ 20 µA.
  - GPIO pull-ups.
  - Radar TX from a 5 V-powered LD2412 into IO19 during power-down: ≤ 8 mA through R52, transient only.
  - Sensor I²C pull-ups into the ESP32 pins during power-down: ≤ 1.2 mA each, transient. The firmware releases the pins before switching the rail off (board.cpp:463-466).
  - U14: reverse blocking while disabled (TPS25200 p1).
  - F1 into the booster: average 3.5 mA (GD p10).
  - U16: µA.
- **Random failure.** A U2 high-side short or a D6 short would put +5V on +3V3 and destroy U4 and the panel. It is bounded by the eFuse (1.8–2.2 A, latch) and is a contained loss of one unit. Exposure starts at power-on; on the supervised bench it is noticed. A crowbar or TVS would add leakage near the 3.36 V maximum output, and its net benefit is not shown, so none is proposed. Revisit before the unattended release.

### 4.2 Reset and start: works as built

- **Supervisor thresholds.** VIT− = 3.08 V ±2 % (3.018–3.142 V, p8). Hysteresis 0.9–1.5 %, so VIT+ ≤ 3.189 V.
- **Margins against the rail minimum (3.252 V).**
  - Release: 63 mV (47 mV over −40 to 150 °C).
  - Trip, rail minimum less 5 mV copper and less 40 mV droop: about 65 mV.
  - Positive in all cases.
- **Timing.** tD 130–270 ms (variant A, p9). tPD_HL 30–50 µs. Glitch immunity 10 µs (p9). VPOR 0.7 V (p1/p8). ESP32 needs tSTBL and tRST ≥ 50 µs (module Table 4-8, p16).
- **EN low level.** About 0.3 V + 0.32 mA × 330 Ω ≈ 0.4 V, below VIL_nRST = 0.25 × VDD = 0.825 V (chip Table 5-4, p65). SW1 gives EN = 3.3 V × 330/10.33k = 0.105 V.
- **C48 discharge through R53.** About 10 mA peak, τ 3.3 µs. That is within the TLV803E ±20 mA absolute maximum (p5) but above its ±5 mA recommended level (p6) for microseconds only. Acceptable.
- **Slow rise and fall.** VBUS between the UVLO start (4.28 V) and the PG threshold (4.42 V) keeps the buck off until PG asserts. Hysteresis is 0.4 V on both UVLO and PGTH. A falling supply always ends in a supervisor reset before 3.0 V is reached at the U16 pin.
  - During tPD_HL (≤ 50 µs) a fast collapse (up to about 9 V/ms at 0.35 A) can take U4 to about 2.6–2.8 V before RESET asserts. This is inherent in any loss of power and is not a defect.
- **Warm restart.** The supervisor and VFB are specified over temperature. LP_AON holds keep SENS_EN and RADAR_EN low through warm resets until prepare_rev2_pins releases them (board.cpp:308-311). The shutdown handler stops the loads (board.cpp:316).
- **Straps and download mode** (chip Tables 3-1 to 3-3, p33-34):
  - GPIO9 has R7 plus its internal pull-up, giving SPI boot. SW2 low at reset gives joint download boot, with GPIO8 = 1 through R8.
  - GPIO15 matters only with EFUSE_JTAG_SEL_ENABLE set (default 0).
  - MTMS and MTDI are ignored for SPI boot; MTDI is pulled low by R25 through R47.
  - Hold ≥ 3 ms is met: the straps are static during the 130–270 ms reset.
  - Console is USB-Serial-JTAG (sdkconfig.defaults:24-25), so programming needs no button.
- **eFuse writes.** None in the firmware (no esp_efuse* calls). Signed apps without secure boot (sdkconfig.defaults:75-78). See C3.

### 4.3 Display supply and interface: works as built

- **Booster parts against the GD reference circuit and component requirements (p29).** All match the requirements:
  - L2: 47 µH, Isat 0.95 A against ≥ 0.5 A.
  - MBR0530 ×3: VRRM 30 V, IO 0.5 A, VF 0.43 V at 0.5 A.
  - Si1308EDL: 30 V, VGS ±12 V, Vth 0.6–1.5 V, RDS(on) 0.144 Ω at 4.5 V.
  - R19 2.2 Ω; R18 1 MΩ; capacitors 50 V (25 V required); C25 4.7 µF; C26 4.7 µF.
- **Working voltages.** VGH +20 V and VGL −20 V (GD p14/15; SSD1680 VGATE ±20 V, p41).
  - D2, D3 and D4 each see about 20–21 V reverse, and Q1 VDS about 20.4 V: ×1.45 margin on 30 V parts.
  - Capacitors at 20 V on 50 V: ×2.5.
  - F1 Ihold 0.07 A at 50 °C against 3.5 mA typical: ×20.
- **Departures.** F1 and the second 1 µF on VGH/VGL: see section 7 (net benefit shown).
- **Interface.**
  - 4-wire SPI with BS1 = GND (SSD1680 p10). VDDIO = VCI = +3V3 (GD p8; SSD1680 p5/p7).
  - Levels: SSD1680 VIH ≥ 0.8 VDDIO, VIL ≤ 0.2 VDDIO, BUSY VOH ≥ 0.9 VDDIO (p41). ESP32 on the same rail: compatible.
  - 4 MHz against fSCL ≤ 20 MHz write (Table 12-1, p43), mode 0 (esp_panel_bus.cpp:71-72; esp_panel_bus.h:18).
  - BUSY input has the internal pull-up (esp_panel_bus.cpp:55-56).
- **Firmware sequence** against the SSD1680 flow (p39-40) and the GD flow (p31):
  - VCI is on long before the first command (boot plus 200 ms reset ≫ 10 ms).
  - HW reset: RES# low 10 ms, then high 10 ms (esp_panel_bus.cpp:84-89). Then 0x12, 10 ms, wait BUSY.
  - Init: 0x01, 0x11 0x03, 0x44/0x45, 0x3C (0x05 full, 0x80 partial), 0x21 {0x00, 0x80}, 0x18 0x80 (internal sensor, p25).
  - Update 0x22: 0xF7 for full, 0xFF for partial. Both are documented sequences: clock and analog on, load temperature, load LUT mode 1 or mode 2, display, analog and oscillator off (p27). Then 0x20 and wait BUSY.
  - Then 0x10 0x01, deep sleep 1. BUSY stays high there and exit needs a HW reset (p24), which start() always does (ssd1680.cpp:51-56, 103-131).
- **Voltages come from OTP.** The firmware never sends 0x03, 0x04, 0x2C or 0x32, so VGH, VSH and VCOM are the panel's OTP values with the GD-documented POR values. 0x0C (booster soft start) is not sent and the POR default applies; the GD flow omits it too.
- **Refresh policy** (refresh_policy.h:19-22, 54): full refresh after 5 partials or each hour, plus a static full refresh every 23 h. This matches GD's "full refresh after 5 partials" (p10).
- **Pin order after folding.**
  - The panel's FPC (pitch 0.5, 24 contacts, 0.30 ± 0.03 mm thick, 14.30 ± 0.30 mm outside the panel, GD p7) leaves the panel edge at x ≈ 71.7. It makes a U-turn into the fold room (DIMENSIONS.md FOLD_ROOM 71.7–76.0) and enters J5 from +x.
  - Rotating the panel 180° in-plane and then making the U-turn about the y axis puts panel pin 1 at high y, which is J5 pin 1 at y = 22.5 (pads.txt:197). Pin order matches.
  - J5 is dual contact, so the contact side does not matter.
  - The 14.3 mm length fits with about 1.5 mm straight runs. This is a mechanical estimate only.
- **Connector land pattern** (pads.txt:197-222): signal pads 0.25 × 1.30 at 0.5 pitch; MP pads 1.6 × 2.8, about 3.04–3.08 mm behind the signal row, 15.5 mm apart. This matches Kinghelm drawing 8.01A0-C rev L.

### 4.4 Radar and sensor supplies and serial lines: works as built (both radar options), with B1, B2, C1, C4

- **U13 current limit** (330 kΩ, 1 %), from Eq. 1 (p16): 238 / 293 / 353 mA.
  - From the EC table (p4): the minimum is 201–252 mA depending on interpolation, typical ≈ 290 mA, maximum 338–366 mA. TI's table has no point between 150 kΩ and 1100 kΩ. At 1100 kΩ Eq. 1's minimum (50 mA) is optimistic against the table (40 mA). See B2.
- **U14 current limit** (248 kΩ): Eq. 1 gives 328 / 390 / 458 mA; the table-based estimate is 295–348 / 381–393 / 438–466 mA. Ample for the LD2410S (0.04–0.6 mA average).
- **LD2412 pin mapping, antenna side up.** The front view (manual p8 Fig. 6) rotated 90° counter-clockwise lands TX, RX, GND, 3V3 on pads 1–4 and OUT, GND, 5V on pads 5–7. This matches the board.
  - The module's 3V3 pin is left open. That is right when it is fed at 5 V, because the manual offers 5 V or 3.3 V supply (Table 1, p8).
  - Its I/O is at 3.3 V, so it connects directly to the ESP32.
- **LD2410S pin mapping.** The front-side photo (Fig. 3-1a, PDF p6) shows OT2 at the top and 3V3 at the bottom, with the row on the right. In the footprint, seen from above, pad 12 (OT2) is 1.62 mm from the outline's top edge and pad 8 (3V3) at the bottom, with the row 1.54 mm from the right edge (Fig. 6-1, PDF p15). This matches.
- **SGM2210 sensor LDO.**
  - Peak load: SCD41 205 mA maximum (175 typical), plus SGP41 about 4 mA, mic about 1 mA, and the rest under 3 mA, so about 215 mA. That is within the 300 mA rating and well below the current limit (550 mA minimum).
  - The SHT45 heater is never used: only commands 0xFD, 0x89 and 0x94 are sent (sht45.h:28-32).
  - Dropout: 380 mV at 300 mA over temperature, against more than 1.2 V of headroom.
  - Peak dissipation about 0.35 W; average about 34 mW.
  - Output capacitance about 9–10 µF effective, inside the 1.5–22 µF range. CIN C3 10 µF.
- **Serial and I²C lines with either side unpowered.**
  - At reset IO18/IO19 have the default weak pull-ups (about 45 kΩ), giving ≤ 70 µA into an unpowered module through R51/R52. Afterwards they are floating inputs (release_pins, board.cpp:108-117).
  - Nothing ever drives them, because no UART driver exists.
  - With the module powered and the ESP32 off: only during power-down. The 5 V module drops quickly because U13's EN falls with the rail (R15) and its OUT discharge empties C35. Current is bounded by 330 Ω to ≤ 8 mA.
  - I²C pins are released before the sensor rail goes off (board.cpp:463-466).
  - Mic clocks are held low while the rail is off; mic SD is a high-impedance input with the R25 pull-down.
  - The heater cutoff ISR stops all switched signals, including IO18/IO19, and holds both enables low (board.cpp:388-433; load_interlock.h:9-12).
  - A mismatch for the future LD2410S driver is C4.

## 5. Findings in detail

### B1: LD2410S supply ripple has spectral content below 100 kHz (priority B: margin, optional part)
- **Anchor:**
  - J6 pad 8 /RADAR_3V3 (pads.txt:231; nets.csv:218-220) is fed by U14 straight from +3V3 (nets.csv:22). The only filtering is C41 1 µF (parts.csv C41).
  - The minimum load is set by R3/R4 (nets.csv:74-76) plus the ESP32.
  - Wi-Fi power save: wifi.cpp:239-242.
- **Source:**
  - HLK-LD2410S user manual V1.04 (2024-08-23), §7 power notes, PDF p16: "电源输入电压范围为3.0 V~3.6 V，电源纹波在100 kHz 以内无明显谱峰", i.e. 3.0–3.6 V input, and the ripple should show no obvious spectral peak below 100 kHz.
  - TPS62932 SLUSEA4D: IPEAK_MIN 0.53 A typical (p7); PFM bursts give variable frequency and larger ripple (p18-19).
  - ESP32-C6 datasheet v1.6, Table 5-10 (p67): modem-sleep 14–38 mA.
- **Calculation:** pulse rate = I/0.275 µC. That is 73 kHz at 20 mA and 164 kHz at 45 mA, so it crosses 100 kHz at the expected idle loads. Beacon and TX activity add steps of about 20–40 mV at roughly 10 Hz (estimate).
- **Trigger and exposure:** an LD2410S is fitted and SENS_EN is on. None of the 2 units has one from the assembler; the owner may fit 0–2.
- **Evidence against:** the ripple amplitude is small (about 7 mV p-p). The module may filter internally. Hi-Link gives no amplitude bound.
- **Effect:** false or unstable presence only. No hazard, no damage.
- **Recovery:** practical. Use the LD2412 option (5 V supply, own regulator), or add an LC/RC filter in the next revision (e.g. a series ferrite bead or a few ohms ahead of ≥ 10 µF at J6 pad 8).
- **Check:** once a radar driver or a USB-UART adapter is available, run the LD2410S in an empty room on the board supply, then on a clean 3.3 V source, and compare the presence and energy outputs. A difference means filtering is needed.

### B2: U13's current limit is close to the LD2412's ">200 mA" supply requirement (priority B: margin)
- **Anchor:** U13 pin 2 ILIM to R28 330 kΩ 1 % (nets.csv:229-230; parts.csv R28). U13 OUT to /RADAR_5V, C35 22 µF, TP28 and J6 pad 7 (nets.csv:221-224; pads.txt:230).
- **Source:**
  - TPS25200 SLVSCJ0F (Jul 2025): RILIM recommended 33–1100 kΩ (p4, p15). IOS table: 150 kΩ gives 590/647/710 mA, 1100 kΩ gives 40/83/130 mA (p4). Eq. 1 (p16): IOSmin = 97399/R^1.015 − 30, IOSnom = 98322/R^1.003, IOSmax = 96754/R^0.985 + 30, R in kΩ.
  - HLK-LD2412 manual V1.01: "the power supply capacity of the input power supply must be greater than 200mA" (p9, p15). Fig. 9 shows one measured trace with 191.7 mA maximum and 92.4 mA average; the supply voltage is not stated.
- **Calculation** (scratch, 1 % resistor):
  - Eq. 1 minimum at 333.3 kΩ: 238 mA (+19 % over 200 mA).
  - Table-based minimum: 201–252 mA (+1 % to +26 %).
  - Typical: about 290 mA (+45 %).
- **Trigger:** an LD2412 is fitted and RADAR_EN is on, with peaks near 200 mA meeting a U13 at its low tolerance (hot die).
- **Evidence against:** at room temperature the part sits near typical. C35 bridges short peaks. The measured peak is 192 mA.
- **Effect if it limits:** /RADAR_5V sags during peaks and the module may reset, so radar data is lost. No hazard: U13 caps the current at ≤ 0.37 A and has thermal shutdown.
- **Exposure:** only units where the owner fits an LD2412.
- **Recovery:** practical (one 0402 resistor).
- **Check:** with the module running, compare TP28 and TP32 on the multimeter; they should be within a few tens of mV. Watch for module resets.
- **Correction:** only if the check fails, fit R28 = 270 kΩ 1 %. Eq. 1 gives 298/358/424 mA, so the cap stays under 0.43 A and is still covered by the 2 A and 3 A supply cases.

### C1: An LD2412 can be fitted mirrored (antenna down) (priority C: foreseeable fitting error, bounded)
- **Anchor:**
  - J6 pads 1–7 (pads.txt:224-230). All pads are round, 1.7 mm, with no pad-1 marking (kicad_mod:629-683).
  - Labels TX/RX/GND/3V3 and OUT/GND/5V are on the board (kicad_mod:432-516).
  - Nets: /RADAR_5V pad 7, /RADAR_TX pad 1, /RADAR_RX pad 2 (nets.csv:221-240).
- **Source:** HLK-LD2412 manual V1.01: p7 Fig. 5 (pins 0.90 mm from the ends, rows symmetric about the long axis) and p8 Fig. 6/Table 1 (front-view pinout).
- **Calculation:** mirroring about x = 88.00 maps pad 1↔4, 2↔3, 5↔7 and 6↔6, so every pin still finds a hole. The result:
  - module OUT gets /RADAR_5V;
  - module 3V3 goes to /RADAR_TX, R52 and IO19;
  - module GND goes to /RADAR_RX;
  - module RX goes to GND;
  - module 5V is left open.
  - Rotated-only fits are impossible, because the 4-pin end would meet the 3-hole row.
- **Bounds:**
  - Nothing happens until a radar-on command: U13 is off by R15 and firmware default (board.cpp:321).
  - Then at most 0.35 A at 5 V flows into the module's OUT pin. The module is lost.
  - IO19 sees about 1–2 mA through R52. No other board part is stressed beyond its rating. U13 has thermal shutdown.
  - Exposure is during supervised bench work by the owner.
  - The case puts the component side toward the room (CONTEXT.md), so antenna-up is the only orientation that works at all. That lowers the likelihood.
- **Check:** before the first radar-on command, confirm the patch antennas face away from the board and the module's printed labels lie over the board labels.
- **Optional (next revision):** a square pad 1 or 7, or an "antenna up" silkscreen note.

### C2: J5 is always live; panel handling must be done unpowered (priority C)
- **Anchor:** J5 pins 15/16 are on +3V3 (pads.txt:211-212; nets.csv:13-14). There is no switch for VCI/VDDIO; F1 is only in the booster path. ORDER.md leaves the J5 lock as delivered for the owner to fit the panel.
- **Source:**
  - GDEY0213B74 specification (2021-03-17), p37 handling precautions: do not connect or disconnect the panel while it is operating.
  - Kinghelm drawing 8.01A0-C rev L: note 1 "FPC NOT MATING CONDITION BANNED CLOSURE"; durability 20 cycles minimum.
- **Risk:** connecting live can latch or damage the SSD1680 inputs; closing the lock empty can damage the connector. Contained to one panel or connector. No hazard.
- **Correction (procedure only):** unplug USB before opening the lock or inserting or removing the FPC. Never close the lock without an FPC. Keep insertions few.

### C3: VDDPST2 should be ≤ 3.3 V while eFuses are written (priority C: future)
- **Anchor:** R3 470 Ω and R4 150 Ω (nets.csv:17, 74-76; parts.csv) give 3.307 V nominal and 3.252–3.361 V worst case. sdkconfig.defaults:75-78. No esp_efuse* code exists in firmware/.
- **Source:** ESP32-C6 datasheet v1.6, Table 5-2 note 3 (p64): "If writing to eFuses, the voltage on VDDPST2 should not exceed 3.3 V as the circuits responsible for burning eFuses are sensitive to higher voltages."
- **Effect today:** none.
- **Action:** if eFuses are ever burned (secure boot, flash encryption), do it on a unit that reads ≤ 3.30 V at TP2. Lowering Vout instead (e.g. R3 = 464 Ω gives 3.275 V nominal, 3.221–3.329 V) would cut the supervisor release margin to about 32 mV and the trip margin under load to about 34 mV. So weigh that first; I do not recommend it now.

### C4: The LD2410S supply follows SENS_EN, but serial-line protection is tied to RADAR_EN (priority C: consistency, future driver)
- **Anchor:**
  - /SENS_EN drives U3 EN and U14 EN (nets.csv:246-249).
  - set_sensor_rail(false) releases only the I²C pins (board.cpp:463-466). set_radar_supply_locked releases IO18/IO19 before RADAR_EN goes low (board.cpp:555-558).
  - Sensor-rail cycling also power-cycles an LD2410S (sensor_task.cpp:955-968, rail_cycled), and radar_power_allowed does not gate it.
- **Source:** calculation: if a future UART drives IO18 high while U14 is off, (3.3 − about 0.5 V)/330 Ω ≈ 8 mA flows into the unpowered LD2410S RX pin. LD2410S Table 3-2 (PDF p6) gives I/O 0–3.3 V and no injection limit. TPS25200 blocks reverse current only when disabled (p1).
- **Effect today:** none, because no code drives IO18/IO19.
- **Action:** in the radar driver, stop the UART and release IO18/IO19 whenever SENS_EN goes low (as well as RADAR_EN), and start the UART only after the relevant switch is on.

## 6. Failure-mode screen (assembly defects, misuse, random failures)

I tried to disprove each failure mode. A "shared" cause would affect both prototypes.

| Mode | Class | Trigger and consequence | Evidence against / bound | Screening that catches it in time |
|---|---|---|---|---|
| R3 open or missing, or U2 FB (pin 8) open | Assembly, per board | FB is pulled low, so the buck runs at 98 % duty and +3V3 reaches about +5V. U4 (absolute maximum 3.6 V) and a fitted panel (4.0 V) are destroyed. TPS62932 OVP senses FB (p7) and cannot see it | 0402 thin film; AOI at JLCPCB; not shared (BOM values correct) | Unpowered TP2 to GND must read ≤ 620 Ω (R3 + R4 in parallel with the loads, settles in about 25 ms). Reading > 620 Ω: do not power; inspect R3/R4 and U2 pins 7–8. The low-value divider is what makes this check decisive |
| D6 rotated (cathode on +3V3) | Assembly; shared only via a library or CPL error | +5V − VF reaches +3V3 (about 4.6 V) and destroys U4 | Shared error disproved: the CPL rotation (90°) puts the cathode on board pad 1, the same as the EasyEDA record C513108 (scratch/scripts/rotcheck.py) | Diode test, red on TP32 (+5V), black on TP2 (+3V3): expect OL or high. About 0.2–0.4 V means D6 reversed or a U2 VIN–SW short: do not power. (Red on TP2 to TP32 reads forward in either case, through D6 or the buck's body diode) |
| R3/R4 swapped or values exchanged | Assembly | Vout = 0.8 × (1 + 150/470) = 1.06 V: no boot | Harmless | First power-up: TP2 3.25–3.36 V |
| D2–D5, Q1, U13, U14, U15, U16, U3 or L1 rotated | Assembly | Various, contained | All land pin-for-pin on the EasyEDA footprints at the CPL rotations; worst offset 0.24 mm (rotcheck.py). U3 also matches ORDER.md's physical-orientation note | Visual check of diode bands against the silkscreen |
| C38 or C39 missing | Assembly | No output, or a fast start | Harmless | First power-up reading |
| U16, R53 or R6 missing | Assembly | The RC alone starts the ESP32, or EN floats | Harmless (no boot at worst) | TP33 ≈ 3.3 V after boot |
| Panel FPC hot-plugged; lock closed empty | Misuse | Panel or connector damage | Contained | C2 procedure |
| LD2412 mirrored | Misuse | Module lost | ≤ 0.35 A through U13 | C1 check |
| Wrong USB source (over 5.5 V) | Misuse | — | eFuse OVLO opens at 6.27–6.48 V rising and closes again below 5.70–5.91 V (thresholds p9, R36/R37). The parts directly on +5V tolerate ≥ 20 V (TPS62932 VIN 30 V, SGM2210 22 V absolute, TPS25200 IN 20 V tolerant) | — |
| U2 high-side or D6 short in use | Random | +5V on +3V3 | eFuse 1.8–2.2 A latch. Up to about 9 W can sit in a damaged part below the trip level. Supervised now; revisit before the unattended release | First power-up and soak test |
| Q1 D–S short, booster short | Random | Without F1, about 1.2 A and 3.2 W in R19 (0805) | F1 trips (≤ 1 s at 0.5 A) and holds about 0.15 A (0.5 W in F1, 0.05 W in R19) | TP31 ≈ TP2. A much lower TP31 means F1 tripped: inspect the booster |
| MLCC crack on +3V3 or +5V | Random | Short | Buck hiccup or eFuse latch | — |
| U3 IN–OUT short | Random | 5 V on +3V3_SENS; sensors lost; about 0.5 mA into the ESP32 I²C pins through 2.2 kΩ | Contained | TP3 3.27–3.33 V when the rail is on |

## 7. Manufacturer reference circuits: requirements, examples and departures

| Item | Maker's guidance | Requirement or example | Board | Assessment |
|---|---|---|---|---|
| TPS62932 FB divider | RFBB = 10 kΩ, RFBT 10–300 kΩ "recommended for most applications"; a lower RFBB "reduces efficiency at very light load" (p19) | Recommendation (example) | 150 Ω / 470 Ω, 5.33 mA, 17.6 mW (R3 13.4 mW, R4 4.3 mW) | Keep. It is a guaranteed sink for back-feed in PFM, makes the unpowered R3/R4 check decisive, and keeps FB stiff. Cost is 18 mW on a permanently USB-powered device. The R3/R4 power ratings were not looked up (gap); dissipation is small for 0402 thin film |
| TPS62932 LC | Table 10-2 (TPS62933 rows), p32: 2.2 µH, COUT 30 µF typical, 10 µF minimum effective | Example; TI requires validation if moving off it | 2.2 µH; about 35–45 µF effective (estimate) | OK. Validate by soak test |
| TPS62932 BST, SS, input caps | 0.1 µF BST (p29) required; CSS ≥ 6.8 nF; 10 µF + 0.1 µF at VIN (p32, p40) | Requirements | 100 nF X7R; 10 nF; 22 µF + 100 nF | Match |
| ESP32-C6 EN | "RC delay … usually R = 10 kΩ and C = 1 µF … adjust" (module §9, p40); requirement tSTBL/tRST ≥ 50 µs (p16) | Example, with a timing requirement | TLV803EA30 (200 ms) + R53 330 Ω, R6 10 kΩ, C48 10 nF | Keep. Meets the timing with large margin and adds brown-out and slow-ramp reset. C48 still filters EN. No effect on normal use |
| ESP32-C6 3V3 decoupling | 22 µF + 0.1 µF (Fig. 9-1, p40) | Example | 2 × 22 µF + 1 µF parts + 100 nF | Match or above |
| GDEY0213B74 booster | Reference circuit and component requirements (p29); no fuse | Requirements for parts; circuit is the reference | All values kept; F1 added; 2 × 1 µF on VGH and on VGL | F1: net benefit (Q1 short 3.2 W becomes about 0.5 W bounded) for about 21 mV of drop at 3.5 mA (≤ 6 Ω). Extra 1 µF: restores about 1 µF effective at 20 V DC bias; GD values are minimums; no effect on normal use. Keep both |
| TPS25947 eFuse | Divider equations, Eq. 4 for dVdt | Requirements | R34/R44/R35, R36/R37, R38/R39, R42, C43 | Thresholds as section 3. R43 100 Ω in series with the dVdt capacitor is not in TI's example; at 2.2 µA it is negligible |

## 8. Datasheet findings (matches, gaps, rejected sources)

| Part | Item and value or bound | Conditions | Board value / result | Source (rev, page/fig) |
|---|---|---|---|---|
| TPS62932 | Pinout 1 RT, 2 EN, 3 VIN, 4 GND, 5 SW, 6 BST, 7 SS, 8 FB | SOT-583 | Match | SLUSEA4D (Aug 2022) p3 |
| TPS62932 | fSW 1000/1200/1350 kHz | RT = GND | Used | p7 |
| TPS62932 | VFB 792–808 / 788–812 / 784–816 mV | 25 °C / 0–85 °C / −40–150 °C | Vout 3.252–3.361 V (0–85 °C) | p6 |
| TPS62932 | VEN_RISE 1.21/1.28 V, VEN_FALL 1.1/1.17 V, Ip 0.7 µA, Ih 1.4 µA | — | EN 2.06 V at 5 V, ≤ 6 V absolute maximum | p6 |
| TPS62932 | VIN_UVLO 3.4–3.8 V rising, 3.1–3.5 V falling | — | Below the PG fall (≥ 3.88 V) | p6 |
| TPS62932 | IHS_LIMIT 2.8/3.4/4.0 A; ILS_LIMIT 2.0/2.5/3.0 A | TPS62932 | Load ≤ 0.5 A | p6-7 |
| TPS62932 | IPEAK_MIN 0.53 A typical | PFM | 0.275 µC per pulse (calc) | p7 |
| TPS62932 | tON_MIN 70 ns, tOFF_MIN 140 ns, max on-time 7 µs, 98 % duty | — | Regulates to VIN ≈ 3.5 V at 0.35 A | p16, p22 |
| TPS62932 | ISS 4.5/5.5/6.5 µA; CSS ≥ 6.8 nF | — | 10 nF, tSS 1.23–1.78 ms | p7, p29 |
| TPS62932 | Monotonic start into pre-bias | — | OK | p16, p21-22 |
| TPS62932 | OVP on FB > 115 % VREF | — | Does not cover R3 open (section 6) | p7, p22 |
| TPS62932 | BST 0.1 µF ceramic required | — | C38 100 nF/16 V X7R | p29 |
| TPS62932 | RFBB 10 kΩ recommended | Guidance | Departure, kept (section 7) | p19 |
| TPS62932 | LC table 2.2 µH, 30 µF typical / 10 µF minimum effective | 3.3 V, 1.2 MHz; table titled TPS62933 | L1 2.2 µH; about 35–45 µF (estimate) | p32, Table 10-2 |
| TPS62932 | VIN decoupling 10 µF + 0.1 µF close to the pins | — | C1 22 µF + C37 100 nF | p32, p40 |
| XAL4020-222ME | 2.2 µH; DCR 35.2/38.7 mΩ; Isat 5.6 A (30 % drop); Irms 4.0 A | 20 °C rise | > IHS_LIMIT max | Coilcraft Doc 806 (rev. 02/25/26) |
| TPS259474L | Pinout 1 EN/UVLO, 2 OVLO, 3 PG, 4 PGTH, 5 IN, 6 OUT, 7 dVdt, 8 GND, 9 ILM, 10 ITIMER (open allowed) | RPW | Match | SLVSFC9C (May 2026) p5-6, Table 5-1 |
| TPS259474L | UVLO 1.183/1.20/1.223 V rising, 1.076/1.09/1.116 V falling | — | VBUS 4.28–4.42 V on, 3.89–4.03 V off | p9 |
| TPS259474L | PGTH 1.183/1.20/1.223 V rising, 1.076/1.09/1.116 V falling | — | +5V 4.27–4.42 V / 3.88–4.03 V | p10 |
| TPS259474L | Overcurrent 1.800/2.028/2.200 A; L = latch-off | RILM 1.65 kΩ | Replug to recover | p9, p4 |
| TPS259474L | CdVdt (pF) = 2000/SR; IdVdt 0.81/2.21/3.82 µA | — | 0.2 V/ms (0.07–0.35) | p30 Eq. 4; p11 |
| TPS259474L | OVLO 1.183/1.20/1.223 V rising, 1.076/1.09/1.116 V falling | R36 43 kΩ / R37 10 kΩ | VBUS off above 6.36 V (6.27–6.48), back on below 5.78 V (5.70–5.91) | p9 |
| TLV803EA30 | VIT− 3.08 V ±2 %; VHYS 0.9/1.2/1.5 % | −40–125 °C | 3.018–3.142 V; VIT+ ≤ 3.189 V | SLVSES2J (May 2021) p8 |
| TLV803EA30 | tD 130/200/270 ms (variant A); tPD_HL 30/50 µs; tGI 10 µs | — | OK | p9 |
| TLV803EA30 | VPOR 0.7 V | — | OK | p1, p8 |
| TLV803EA30 | Output current ±20 mA absolute; RESET current ±5 mA recommended | — | C48 discharge 10 mA for about 3 µs: absolute OK, recommended exceeded briefly | p5, p6 |
| ESP32-C6 (chip) | VDDPST2 ≤ 3.3 V when writing eFuses | Note 3 | C3 | Datasheet v1.6, Table 5-2 note 3, p64 |
| ESP32-C6 (chip) | VIL_nRST 0.25 × VDD | — | EN low about 0.4 V | Table 5-4, p65 |
| ESP32-C6 (chip) | Strapping GPIO8/9/15, MTMS/MTDI; hold timing | — | OK | Tables 3-1 to 3-3, p33-34 |
| ESP32-C6 (chip) | Wi-Fi TX peak 354 mA (11b, 21 dBm); RX 78 mA | — | Load-step basis | Table 5-7, p66-67 |
| ESP32-C6 (chip) | Modem-sleep 14–38 mA | — | PFM basis | Table 5-10, p67 |
| ESP32-C6-WROOM-1 | VDD33 3.0/3.3/3.6 V; absolute maximum 3.6 V; supply ≥ 0.5 A | — | 3.252–3.361 V; buck ≥ 2.8 A | Datasheet v1.4, Tables 6-1/6-2, p26 |
| ESP32-C6-WROOM-1 | tSTBL ≥ 50 µs, tRST ≥ 50 µs | — | 130–270 ms | Table 4-8, p16 |
| ESP32-C6-WROOM-1 | Peripheral schematic: 22 µF + 0.1 µF, EN RC 10 kΩ / 1 µF (adjustable) | Example | Departure, kept | §9, Fig. 9-1, p40 |
| GDEY0213B74 | 24-pin assignment; VDDIO tied to VCI | — | Match | Spec 2021-03-17, p8 |
| GDEY0213B74 | VCI absolute maximum 4.0 V | — | 3.361 V maximum | p9 |
| GDEY0213B74 | VCI 2.2–3.7 V; VIH 0.8 VCI; operating current 3.5 mA typical; full refresh after 5 partials | — | OK | p10 |
| GDEY0213B74 | VGH 20 V (POR), VSH1 15 V, VSH2 5 V, VSL −15 V | OTP | Not overridden by firmware | p14-15 |
| GDEY0213B74 | FPC: P0.5 × 23 = 11.50; width 12.50; contacts 0.25 × 3.66; thickness 0.30 ± 0.03; stiffener 6.00 ± 0.5; length 14.30 ± 0.30 | — | Fits J5 (see Kinghelm row) | p7 |
| GDEY0213B74 | Reference circuit and component requirements | — | All met; departures in section 7 | p29 |
| GDEY0213B74 | Command flow | — | Firmware matches | p31 |
| GDEY0213B74 | Do not connect or disconnect while operating | — | C2 | p37 |
| SSD1680 | VCI 2.2/3.0/3.7 V; VDDIO to VCI | — | OK | Solomon Systech Rev 1.4 (Apr 2021) p5, p7, p41 |
| SSD1680 | Absolute VCI −0.5 to 6.0 V; VIN up to VDDIO + 0.5 V | — | Panel 4.0 V binds | Table 10-1, p41 |
| SSD1680 | VIH ≥ 0.8 VDDIO, VIL ≤ 0.2 VDDIO, VOH ≥ 0.9 VDDIO | −100 µA | OK | p41 |
| SSD1680 | fSCL ≤ 20 MHz write; tCSSU 60 ns; tCSHLD 65 ns; tCSHIGH 100 ns | — | 4 MHz | Table 12-1, p43 |
| SSD1680 | 0x22: 0xF7 = full sequence with LUT mode 1, 0xFF = mode 2 | — | Firmware constants match | p27 |
| SSD1680 | 0x10 0x01 deep sleep 1; BUSY stays high; exit by HW reset | — | Firmware resets every update | p24 |
| SSD1680 | 0x18 0x80 internal sensor | — | Used | p25 |
| SSD1680 | Operation flow (10 ms waits, 0x12, 0x0C soft start) | — | 0x0C omitted, POR default; GD flow omits it too | p39-40 |
| SSD1680 | GDR = N-FET gate drive; RESE = booster current sense | — | Q1 G/S wiring OK | p9 |
| Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF | Dual contact; note 1 no closure without FPC; 0.5 A/pin, 50 V; 30 mΩ; 250 V AC; 20 cycles minimum; −40–85 °C | — | Compatible; C2 | Drawing 8.01A0-C rev L (2019-01-16) |
| Kinghelm | Recommended FPC thickness 0.30 ± 0.02, contact width 0.35 ± 0.03, stiffener ≥ 4.5 | — | Panel: 0.30 ± 0.03, 0.25 wide, 6.0. Narrower fingers and a slightly wider thickness tolerance: considered, not raised as a finding (slot-guided FPC, larger finger gap); covered by the functional check | Same drawing |
| Kinghelm | Land pattern 0.25 × 1.30 at P0.5; MP 1.6 × 2.8; DIM C 11.5 | — | Match | Same drawing; pads.txt:197-222 |
| Si1308EDL | VDS 30 V; VGS ±12 V; VGS(th) 0.6–1.5 V; RDS(on) 0.132/0.144/0.185 Ω | 10/4.5/2.5 V | Meets GD requirements | Vishay S14-1997 Rev C (06-Oct-14) |
| MBR0530 (D2–D5) | VRRM 30 V; IO 0.5 A; VF 0.375 V at 0.1 A, 0.43 V at 0.5 A; IR 130 µA at 30 V, 20 µA at 15 V | 25 °C | About 21 V reverse; meets GD requirements | onsemi Rev 9 (Oct 2024) |
| SWPA4030S470MT | 47 µH; DCR 0.445/0.579 Ω; Isat 0.95 A (1.00 typical); Irms 0.72 A (0.80 typical) | — | ≥ 0.5 A GD | Sunlord SWPA (rev. 2022/05/15), PDF p8 |
| MF-FSMF010X | Vmax 15 V; Imax 40 A; Ihold 0.10 A at 23 °C (0.08 at 40 °C, 0.07 at 50 °C, 0.05 at 70 °C, 0.03 at 85 °C); Itrip 0.30 A; Rmin 0.90 Ω; R1max 6.00 Ω; trip ≤ 1.0 s at 0.5 A; 0.5 W tripped | — | 3.5 mA load; net benefit | Bourns Rev K (09/26) |
| PMEG3020EP (D6) | VF, IR | — | **Gap**: Nexperia PDF refused (HTTP 403) | — |
| PMEG3020EP (D6) | LCSC C513108 linked PDF | — | **Rejected source**: it is a Panjit SS12F–SS16F datasheet (Rev.03, 2016), not this part. The EasyEDA record C513108 (cathode at pad 1) was used only for the footprint | — |
| TPS25200 | Pinout 1 OUT, 2 ILIM, 3 FAULT, 4 EN, 5 GND, 6 IN, PAD | DRV | Match (U13, U14) | SLVSCJ0F (Jul 2025) Table 4-1 |
| TPS25200 | RILIM 33–1100 kΩ recommended; IN 2.5–6.5 V | — | 330 kΩ, 248 kΩ inside the range | p4, p15 |
| TPS25200 | IOS 590/647/710 mA at 150 kΩ; 40/83/130 mA at 1100 kΩ | −40–125 °C | Basis for B2 | p4 |
| TPS25200 | Eq. 1 IOS min/nom/max | — | U13 238/293/353; U14 328/390/458 mA | p16 |
| TPS25200 | OUT discharge 480–625 Ω; reverse blocking when disabled; UVLO 2.35 V | VOUT = 5 V, VEN = 0 V | Discharges radar rails | p1, p4 |
| SGM2210-3.3 | Pinout IN, GND, EN, NC, OUT | SOT-23-5 | Match; ORDER.md orientation verified | SG Micro Rev B.2 (Oct 2025) p3 |
| SGM2210-3.3 | VIN 2.5–20 V; IN/EN absolute 22 V; 300 mA; dropout 240/280 mV (380 mV over temperature) at 300 mA; current limit 550 minimum / 900 typical mA; short-circuit 600 mA; IQ 36 µA; EN VIL 0.4 V, VIH 1.3 V, IEN ≤ 1 µA; RDIS 95 Ω; reverse-current protection; TSD 155 °C; ±1 % / ±1.5 % | — | About 215 mA peak; EN 3.3 V / 0.1 V | Same document |
| SGM2210-3.3 | CIN ≥ 1 µF effective; COUT 1.5–22 µF effective | — | C3 10 µF; about 9–10 µF | Same document |
| SCD41 | VDD 2.4–5.5 V; ripple ≤ 30 mV p-p; peak 175/205 mA at 3.3 V; average 15/18 mA; VIH 0.65 VDD, VIL 0.3 VDD; SDA/SCL absolute VDD + 0.3; separate LDO recommended; power-up 30 ms | — | LDO-fed; firmware waits 1000 ms | Sensirion v1.7 (Apr 2025) |
| HLK-LD2412 | Pins OUT, GND, 5V / TX, RX, GND, 3V3; 11 × 28 mm; 0.90 mm from the ends | Front view | Match, antenna up; C1 | Manual V1.01 (2024-04-18) p7 Fig. 5, p8 Fig. 6, Table 1 |
| HLK-LD2412 | 5 V or 3.3 V supply, capacity > 200 mA; average 90 mA; Fig. 9 maximum 191.7 mA, average 92.4 mA; I/O 3.3 V; 115200 baud | — | B2 | p9, p15-16 |
| HLK-LD2412 | 5 V tolerance | — | **Gap** (not stated) | — |
| HLK-LD2410S | J2: 1 3V3, 2 GND, 3 OT1/TX, 4 RX, 5 OT2; front photo order | — | Match | Manual V1.04 (2024-08-23) PDF p6, Table 3-2, Fig. 3-1 |
| HLK-LD2410S | 20 × 20 mm; row 1.54 mm from the edge; first hole 1.62 mm; pitch 2.54 | — | Match | PDF p15, Fig. 6-1 |
| HLK-LD2410S | 3.0/3.3/3.6 V; average 0.04–0.6 mA; ripple without obvious peaks below 100 kHz | — | B1 | PDF p6, p16 |
| HLK-LD2410S | Peak current | — | **Gap** (not stated) | — |
| JLCPCB/EasyEDA records | Rotation and pin-1 checks against CPL | — | All parts in scope match; worst offset 0.24 mm; J5/U4 differ only in MP/EPAD naming | supplier-footprints/*.json; scratch/scripts/rotcheck.py |

## 9. Checked and found right

- All pin maps in scope:
  - U2, U3, U13, U14, U15, U16 and U4 against their maker pinouts.
  - J5 against the GD 24-pin assignment.
  - J6 against both Hi-Link pinouts (antenna side up).
  - Diode polarity of D2–D6 against the symbols and the EasyEDA cathode pads.
- Every placement rotation in scope against the supplier's footprint records.
- Output voltage and tolerance; every rail device's operating and absolute limits; buck current limits and inductor; start-up, UVLO, PG and EN chain; soft start; behaviour in dropout and at power-down; back-feed paths and their bounds.
- Supervisor thresholds, timing and margins; EN levels; strap pins and download mode; LP_AON hold handling; no eFuse writes.
- Booster parts against GD requirements; working voltages; the F1 benefit; SPI mode, clock and levels; command sequence; OTP voltage use; refresh policy; fold pin order; connector land pattern.
- U13 and U14 limits; both radar mappings; sensor LDO load, dropout and capacitors; serial and I²C behaviour with either side unpowered; firmware rail sequencing.

## 10. Not checked or not checkable (gaps)

- No measurements of any kind (CONTEXT.md). Load-step droop, PFM ripple and effective output capacitance are estimates. TI asks for load-transient and Bode validation that a multimeter cannot provide.
- Samsung MLCC DC-bias curves not used.
- PMEG3020EP VF and IR not verified (maker site refused; supplier copy is the wrong part).
- R3/R4 power ratings not looked up.
- TPS25200 has no table point at 248 kΩ or 330 kΩ (B2 rests on Eq. 1 plus interpolation).
- LD2410S peak current, LD2412 5 V input tolerance, and the real effect of ripple on the LD2410S are not stated by the maker.
- No radar firmware, so radar function cannot be tested end to end.
- FPC fold and actuator clearance checked against DIMENSIONS.md only, not the STEP files. The panel FPC width tolerance is unknown.
- Thermal behaviour of U3, U13 and U14 in fault or limit conditions only bounded, not computed.

## 11. Bench checks (multimeter only), with what each detects and how the result changes the action

1. **Unpowered, TP2 (+3V3) to GND, ohms.** Expect ≤ 620 Ω after it settles.
   - Detects R3 or R4 open or missing (R3 open would put about 5 V on U4 at first power) and hard shorts (≈ 0 Ω).
   - Above 620 Ω or ≈ 0 Ω: do not power; inspect R3, R4 and U2 pins 7–8.
2. **Unpowered, diode test, red TP32 (+5V), black TP2 (+3V3).** Expect OL or high.
   - Detects D6 reversed or a U2 VIN–SW short, either of which would put about 4.6–5 V on +3V3.
   - A forward reading (about 0.2–0.4 V): do not power.
3. **First supervised power-up** (panel and radar not fitted).
   - TP2 3.25–3.36 V, TP33 (EN) ≈ TP2 after boot, TP32 ≈ VBUS, TP28 ≈ 0 V (radar off).
   - TP2 above 3.40 V: unplug at once. TP2 below 3.22 V: the supervisor margin is gone; investigate before further use.
4. **Soak with Wi-Fi active** (several hours, supervised). Log reset reasons through the firmware diagnostics.
   - Any unexpected power-on or brown-out reset shows a load-step or hold-up margin problem (proxy for TI's load-transient test).
5. **Panel** (fitted with USB unplugged, see C2).
   - One full refresh completes with no BUSY timeout logged, and the image is complete.
   - TP31 ≈ TP2 at idle. A much lower TP31 means F1 tripped: inspect Q1 and D2–D4.
6. **Sensor rail on.** TP3 3.27–3.33 V.
7. **Radar** (later): C1 orientation check before the first radar-on command; B2 comparison of TP28 and TP32; B1 comparison for the LD2410S.

## 12. Sources and scratch artefacts

- TI:
  - TPS62932 SLUSEA4D: https://www.ti.com/lit/ds/symlink/tps62932.pdf
  - TPS25947 SLVSFC9C: https://www.ti.com/lit/ds/symlink/tps25947.pdf
  - TLV803E SLVSES2J: https://www.ti.com/lit/ds/symlink/tlv803e.pdf
  - TPS25200 SLVSCJ0F: https://www.ti.com/lit/ds/symlink/tps25200.pdf
- Espressif:
  - ESP32-C6 datasheet v1.6: https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf
  - ESP32-C6-WROOM-1 datasheet v1.4: https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf
- Solomon Systech SSD1680 Rev 1.4. The maker's own document, served as a distributor copy: https://support.newhavendisplay.com/hc/en-us/article_attachments/41741529119127
- Good Display GDEY0213B74 specification (supplied): mechanical/GDEY0213B74-specification-2021-03-17.pdf
- Kinghelm drawing 8.01A0-C rev L: https://atta.szlcsc.com/upload/public/pdf/source/20220629/633C83565BE24A7B3CAFADDB9ED0C8B1.pdf
- Vishay Si1308EDL: https://www.vishay.com/docs/63399/si1308edl.pdf
- onsemi MBR0530: https://www.onsemi.com/download/data-sheet/pdf/mbr0530t1-d.pdf
- Sunlord SWPA: https://www.sunlordinc.com/uploads/files/20221122/SWPA%20series%20of%20SMD%20Power%20Inductor.pdf
- Bourns MF-FSMF: https://www.bourns.com/docs/product-datasheets/mf-fsmf.pdf
- Coilcraft XAL4000: https://www.coilcraft.com/getmedia/6adcb47d-8b55-416c-976e-1e22e0d2848c/xal4000.pdf
- SG Micro SGM2210: https://www.sg-micro.com/rect/assets/6bb1abb1-c17e-4934-9e77-2645d4f07767/SGM2210.pdf
- Sensirion SCD4x: https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf
- Hi-Link:
  - HLK-LD2412 V1.01: https://d.hlktech.net/download/HLK-LD2412/1/HLK-LD2412%20Human%20presence%20sensor%20module%20user%20manual%20V1.01%20(1).pdf
  - HLK-LD2410S V1.04: http://h.hlktech.com/download/HLK-LD2410S-24G/1/HLK-LD2410S-%E7%94%A8%E6%88%B7%E6%89%8B%E5%86%8C_V1.04%20%20.pdf
- Refused or rejected:
  - Nexperia PMEG3020EP: https://assets.nexperia.com/documents/data-sheet/PMEG3020EP.pdf (HTTP 403).
  - LCSC C513108 PDF: https://atta.szlcsc.com/upload/public/pdf/source/20190614/C398784_329CFB91499AC7242C1099D877867DFD.pdf (wrong part).
- Scratch (all under `scratch/`):
  - Downloads, one folder each: `dl/<part>/`.
  - Scripts: `scripts/pdf2txt.py`, `pagegrep.py`, `rotcheck.py`, `tracks.py` and `irdrop.py` (the pcbnew scripts use `import wx; wx.DisableAsserts()`).
  - Renders: `radar/`, `conn/`, `panel/`, `sch/`.
- No supplied file was changed.
