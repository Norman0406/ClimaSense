# Blind review c1c1b205: circuit and firmware fit for four functions

Date: 2026-12-25. Scope: the four functions in `BRIEF.md` "Area":

1. the +3V3 converter and rail;
2. reset and start;
3. display supply and interface;
4. radar and sensor supplies and their serial lines.

Result: **A 0, B 2, C 5**. All four functions work as built for the intended use, with the margins given below. No pin, polarity, rotation or land error was found in these functions, and no absolute maximum is exceeded in intended use. Both B findings are a firmware-to-hardware fit gap and a margin. Neither is a hazard.

---

## 0. Inherited hints, inputs and method

### 0.1 Inherited hints (reported before the assessment)

- **Delegating message.** It contained no technical content. It said only: carry out BRIEF.md, blind review, work only from the folder and allowed public sources, start no agents.
- **Auto-loaded `AGENTS.md`.** It held process rules only: blind-review isolation, no uploads, no ordering. No engineering facts, conclusions or earlier findings.
- **Folder name** `preorder/2026-12-25b`. It suggests that this is a second pre-order check that day. It carries no technical content.
- **BRIEF.md wording.** It is an authorised input. It points at three topics: an FPC fold, panel voltages set by firmware, and radar and sensor switches. Each was checked independently. The brief does not say whether any of them is faulty.
- I opened no parent or sibling directory, project guide, repository history or other report.

### 0.2 Inputs used

| Input | Used for |
|---|---|
| `BRIEF.md`, `CONTEXT.md` | Task; intended use: indoor, permanently USB powered, wall mounted in a PETG case, 2 prototypes first powered supervised on the bench, multimeter only |
| `hardware/parts.csv`, `nets.csv`, `pads.txt`, `climasense.kicad_pcb` | Inventory, connections, lands. A copy was used for DRC. |
| `fab/climasense-2.0-bom.csv`, `-cpl.csv` | Placement rotations |
| `order/ORDER.md`, `order/climasense-2.0-order-notes.pdf` | Assembly instructions (U3 orientation, J5 latch, J6 not fitted) |
| `mechanical/GDEY0213B74-specification-2021-03-17.pdf`, `mechanical/DIMENSIONS.md` | Panel requirements, FPC geometry, fold |
| `supplier-footprints/*.json` | Land and pin-number cross-check against LCSC/EasyEDA footprints |
| `firmware/` | Rail control, reset-reason handling, board ID, display driver, sdkconfig |
| Maker datasheets, downloaded into `scratch/dl/<part>/` | See §9 |

### 0.3 Missing inputs (separate from defects)

1. **Radar module per unit.** J6 has no MPN: `parts.csv:56` says "HLK-LD2412 or HLK-LD2410S". Which module goes on which prototype is not stated, and B-2 depends on it.
2. **Radar firmware.** There is no UART driver for either module. Only the 5 V switch is commanded, at `main/main.cpp:449-456`. The radar serial lines can only be judged statically.
3. **IO2 current read and switch-off.** `CONTEXT.md` says this function is planned but not written. Its effect on U15 was judged from the circuit (C-1).
4. **eFuse or secure-boot plans.** None are stated. They are relevant to C-3.
5. **Maker datasheets that could not be fetched**, with the gaps they leave:
   - PMEG3020EP (Nexperia returned 403; the LCSC copy is a different part): D6 leakage and forward voltage.
   - SWPA4030S470MT (Sunlord; the LCSC and TI-e2e copies were refused): L2 ratings.
   - Everlight 19-337 LED: not fetched; outside the four functions apart from being a +3V3 load.
   - The ESP-IDF brownout threshold for the ESP32-C6: it is not in the chip datasheet.
6. **Measurements.** None exist (no oscilloscope). Every ripple, transient and hold-up figure below is a calculation.

### 0.4 Method and tools

- **Netlist and lands.** Nets were read from `nets.csv`. Pads were read from `pads.txt` and from a parse of the board file.
- **DRC.** KiCad 10.0.8 `kicad-cli pcb drc --schematic-parity --severity-all` was run on a **copy** in `scratch/drc/hw/`. The supplied files were not changed. Result:
  - **0 unconnected items** and **0 schematic-parity problems**;
  - 143 warnings, all `lib_footprint_mismatch` (the board copy of a footprint differs from the library copy);
  - checks ignored by the designer: missing courtyard, track not centred on via, footprint filters, footprint type, tuning profile.
- **Land comparison.** The lands of U2, U3, U13, U15, U16, L1, L2, Q1, D2, D6, F1 and R19 were compared with the supplier footprints, using `scratch/tools/fpcmp.py`. They were also compared with the maker land patterns where these exist (TI DRL/DRV/RPW/DBZ, Coilcraft XAL4020, Kinghelm). All pin numbers agree, and all pad sizes are within normal land-design variation (§5).
- **Datasheet reading.** PDFs were converted to text and pages were rendered to PNG with PyMuPDF. Garbled TI tables were cross-checked against their own equations.

---

## 1. Summary by function

| Function | Works as built? | Key margins | Findings |
|---|---|---|---|
| 1. +3V3 converter and rail | **Yes** | VOUT 3.298–3.409 V (0–85 °C, 0.1 % resistors) against ESP 3.0–3.6 V, panel VCI 2.2–3.7 V (abs max 4.0 V) and U16 VIT− max 3.142 V. Margin is ≥ 0.156 V static and roughly ≥ 0.09 V after an estimated load step. The buck runs only when PG is high, so never near dropout or VIN UVLO. | C-2 (departures D6, low-ohm divider), C-3 (eFuse write voltage), B-2 (PFM spectrum, LD2410S option only) |
| 2. Reset and start | **Yes** | U16 releases at ≤ 3.19 V, 0.11 V below the lowest regulated rail. Reset delay 130–270 ms ≫ tSTBL 50 µs. EN reaches VIH about 0.14 ms after release. Straps are correct, and download mode works with SW2 + SW1 or over USB. | **B-1** (brownout lockout unreachable), C-1 (IO2 on the eFuse ILM pin) |
| 3. Display supply and interface | **Yes** | The circuit matches Good Display's reference circuit (p. 29) part for part, plus F1 (PTC, with a net benefit). Caps are rated 50 V against VGH/VGL of about ±20 V. Q1 and D2–D4 meet GD's minimums. Pin order after the fold is correct to 0.05 mm. Firmware leaves all voltages at the OTP values. | C-5 (FPC thickness tolerance) |
| 4. Radar and sensor supplies and serial lines | **Yes** (radar data path not yet in firmware) | U13 limit 241–350 mA against LD2412 "> 200 mA". U14 limit 331–454 mA. LDO U3 limit ≥ 550 mA against about 0.22 A peak. Serial and I2C lines are released or held before a rail goes off, and no back-powering was found. | B-2, C-4 |

### Findings index

| ID | P | Title | Main anchor |
|---|---|---|---|
| B-1 | B | The supervisor always causes a chip (power-on) reset, so the firmware's "two brownouts → lockout" path can never fire. A weak source gives an endless restart loop, with a full panel refresh on each boot. | U16 `nets.csv:23,251-253`; `board.cpp:220-222`; `source_current.h:37-54` |
| B-2 | B | LD2410S option: the PFM bursts of the TPS62932 (about 36–130 kHz, about 10 mV) reach the module unfiltered through U14. Hi-Link asks for no obvious spectral peak below 100 kHz. | U14 `nets.csv:22,226-228`; J6.8 |
| C-1 | C | ILM pin of U15: 100 nF (C49) through 4.7 kΩ (R22) and a 56 mm track to IO2, where TI asks for < 50 pF. IO2 pull-ups shift the trip current, and driving IO2 high latches U15 off. | U15.9 `nets.csv:186-188`, `63-66` |
| C-2 | C | Two departures from TI's buck circuit: D6 (PMEG3020EP, +3V3 → +5V) and a 120 Ω / 383 Ω divider (6.7 mA). Both are acceptable and both should be recorded. The D6 maker data was not obtained. | D6 `nets.csv:11,55`; R3/R4 `nets.csv:17,78-80` |
| C-3 | C | +3V3 is 3.35 V nominal, but the ESP32-C6 allows at most 3.3 V on VDDPST2 while eFuses are written. No eFuse writes are configured today. | U4.2 `nets.csv:24`; `sdkconfig.defaults:75-82` |
| C-4 | C | The LD2410S supply (U14) follows SENS_EN rather than RADAR_EN. The TPS25200 FAULT outputs are unused. The radar serial pins are not released when the sensor rail goes off. | `nets.csv:256,412-413`; `board.cpp:452-469` |
| C-5 | C | GD FPC thickness is 0.30 ± 0.03 mm; Kinghelm recommends 0.30 ± 0.02 mm. | J5 `parts.csv:55` |

---

## 2. Inventory as built (four functions only)

**Input and eFuse (feeds +5V)**
- J1 USB-C with R1/R2 5.1 kΩ Rd on CC.
- **U15 TPS259474LRPWR** (latch-off variant, `parts.csv:155`).
  - EN/UVLO: R44 + R34 196 kΩ (0.1 %) over R35 150 kΩ.
  - OVLO: R36 43 kΩ over R37 10 kΩ.
  - PGTH: R38 26.1 kΩ (0.1 %) over R39 10 kΩ.
  - PG drives /BUCK_EN through R40 47 kΩ to +5V and R41 33 kΩ to GND.
  - ILM: R42 1.65 kΩ to GND, plus R22 4.7 kΩ to IO2, which has C49 100 nF and TP34.
  - dVdt: R43 100 Ω in series with C43 10 nF. ITIMER: C50 1 nF.
- VBUS caps: C42 + C46 as a series pair, and a damper of R45 ∥ R46 (1 Ω each) in series with C45 + C47.
- +5V: C1 22 µF/25 V, C3 10 µF/25 V, C44 4.7 µF/50 V, C34 and C37 100 nF/50 V, D5 MBR0530 (cathode on +5V) and TP32.

**+3V3 converter**
- **U2 TPS62932DRLR**: RT (pin 1) to GND for 1.2 MHz, EN = /BUCK_EN, BST C38 100 nF, SS C39 10 nF.
- **L1 XAL4020-222MEC**.
- Feedback divider **R3 383 Ω / R4 120 Ω, 0.1 %**.
- **D6 PMEG3020EP**, anode +3V3, cathode +5V.

**+3V3 rail** (`nets.csv:2-24`)
- Caps: C2 22 µF (at L1), C5 22 µF + C6 100 nF (at the module), C7 1 µF, C40 1 µF, C17 1 µF/50 V (panel VCI).
- Loads and connections:
  - U4 ESP32-C6-WROOM-1-N8 (3V3 pin 2);
  - J5.15/J5.16, panel VDDIO/VCI;
  - F1 → L2, the panel boost;
  - U16 VDD;
  - U14 IN;
  - D1 RGB LED anodes, with cathodes through R9 330 Ω, R10 100 Ω and R11 100 Ω to IO21–IO23;
  - pull-ups R6, R7, R8 (10 kΩ) and R20 (100 kΩ);
  - R3 and TP2.

**Reset and start**
- U16 TLV803EA30DBZR: pin 1 GND, pin 2 RESET, pin 3 VDD.
- /RESET connects U16.2, SW1 and R53 330 Ω, which leads to /EN.
- /EN has R6 10 kΩ, C48 10 nF, U4 EN and TP33.
- /BOOT has R7 10 kΩ, SW2, IO9 and TP36.
- IO8 (/EPD_RST) has an R8 10 kΩ pull-up.
- SW1 and SW2 are Alps SKRTLBE010.

**Display** (J5 Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF)
- Pin map:
  - pins 1, 4, 6, 7 and 19 are not connected;
  - 2 GDR, 3 RESE;
  - 8 BS1 to GND (4-wire SPI);
  - 9 BUSY (IO6), 10 RES# (IO8), 11 D/C (IO16 = TXD0), 12 CS (IO17 = RXD0, R20 pull-up), 13 SCK (IO15), 14 SDI (IO20);
  - 15/16 +3V3, 17 GND.
- Pin caps: 18 VDD (C18), 20 VSH1 (C19), 5 VSH2 (C20), 22 VSL (C21), 21 VGH (C22 + C27), 23 VGL (C23 + C28), 24 VCOM (C24). All are CL10A105KB8NNNC, 1 µF/50 V X5R 0603.
- Boost:
  - F1 MF-FSMF010X-2 (0.1 A PTC) from +3V3 to /EPD_3V3F, which has C25 4.7 µF/25 V;
  - L2 SWPA4030S470MT 47 µH to /EPD_SW;
  - Q1 Si1308EDL (G = GDR, S = RESE, D = SW);
  - R18 1 MΩ from GDR to GND;
  - R19 2.2 Ω from RESE to GND;
  - D2 MBR0530 from SW to VGH;
  - charge pump: C26 4.7 µF/50 V, D3 from PUMP to GND, D4 from VGL to PUMP.

**Radar** (J6 not fitted by the assembler; the owner fits LD2412 *or* LD2410S)
- **U13 TPS25200DRV**: +5V → /RADAR_5V (J6.7 and C35 22 µF), ILIM R28 330 kΩ, EN = IO3 with R15 100 kΩ to GND, FAULT not connected.
- **U14 TPS25200DRV**: +3V3 → /RADAR_3V3 (J6.8 and C41 1 µF), ILIM R32 330 kΩ ∥ R33 1 MΩ = 248 kΩ, EN = /SENS_EN, FAULT not connected.
- Serial: /RADAR_RX (J6.2 and J6.11) through R51 330 Ω to IO18 (MCU TX); /RADAR_TX (J6.1 and J6.10) through R52 330 Ω to IO19 (MCU RX).
- Not connected: J6.4 (LD2412 3V3), J6.5 (OUT) and J6.12 (OT2).

**Sensors**
- **U3 SGM2210-3.3**: IN +5V, EN /SENS_EN (IO10, R21 100 kΩ to GND), OUT +3V3_SENS.
- +3V3_SENS caps: C4 and C9 4.7 µF/50 V, C12 1 µF, and six 100 nF (C8, C10, C13, C14, C30, C31).
- Loads: SHT45, SCD41, SGP41 (VDD through R14 4.7 Ω with C11 1 µF; VDDH direct), BMP581, ICS-43434 and VEML6031.
- I2C pull-ups R12/R13 2.2 kΩ to +3V3_SENS. Mic lines have 100 Ω series resistors (R29, R30, R47) and an R25 100 kΩ pull-down on SD.

**Modes and fitted options in firmware**
- Board revision comes from IO2 (`board.cpp:247-274`). Rev 2.0 reads low/low.
- Power modes are Restricted, SetupOnly, TypeC and DedicatedUsbA, chosen from the CC reading and settings (`source_current.h:78-137`).
- The radar 5 V supply is switched by an MQTT command (`main.cpp:449-456`) under the USB power policy (`board.cpp:532-549`).
- The sensor rail is switched by SENS_EN (`board.cpp:452-469`). It also powers the LD2410S through U14.
- An SGP41 heater cut-off ISR drops SENS_EN and RADAR_EN and holds them low (`board.cpp:388-433`).
- Display refresh: a full refresh first after boot, after 5 partial refreshes and hourly (`refresh_policy.h:19-22,37,54`).

---

## 3. Intended operation: start, run, interruptions, power-down, recovery

All figures are calculated from datasheet values. Sources are listed in §6.

| Step | Mechanism | Value |
|---|---|---|
| VBUS turn-on | U15 EN/UVLO 1.20 V (1.183–1.223) × 542/150 | VBUS **4.34 V** (4.27–4.42) on; **3.94 V** off |
| VBUS over-voltage | OVLO 1.20 V × 53/10 | **6.36 V** (6.27–6.48), output off |
| +5V ramp | dVdt: CdVdt = 2000/SR (pF, V/ms) → 10 nF gives 0.2 V/ms (0.073–0.35 from IdVdt 0.81–3.82 µA). Load capacitance about 20 µF effective → inrush about 4 mA. | 0 → 5 V in about **25 ms** (14–68 ms) |
| PG → /BUCK_EN | PGTH 1.20 V × 36.1/10 → PG high at +5V **4.33 V**; low at **3.93 V** (≤ 4.03 V). /BUCK_EN = 0.4125 × +5V = 1.79–2.06 V. | Above the TPS62932 EN rising maximum of 1.28 V |
| Buck soft start | tSS = 10 nF × 0.8 V / 5.5 µA (4.5–6.5 µA) | **1.45 ms** (1.23–1.78) |
| +3V3 steady | 0.8 V × (1 + 383/120), VFB 788–812 mV over 0–85 °C, 0.1 % resistors | **3.353 V** (3.298–3.409). Full temperature range about 3.29–3.42 V. |
| Supervisor release | VIT+ ≤ 3.142 × 1.015 ≈ 3.19 V, then tD | **200 ms** (130–270) |
| CHIP_PU rise | τ = (10 kΩ + 330 Ω) × 10 nF = 0.10 ms; VIH = 0.75 × VDD reached after about 1.4τ | about **0.14 ms** (tRST and tSTBL ≥ 50 µs are met) |
| Firmware | The board ID is read, then SENS_EN and RADAR_EN are driven low and their holds released (`board.cpp:306-327`), then CC is watched. The sensor and radar rails come on only by policy or command. | — |
| Plug to CHIP_PU high | Sum of the steps above | about **0.23 s** (0.15–0.34 s) |

**Running.**
- The buck is in PFM at light load. Each pulse carries about 0.28 µC (IPEAK_MIN 0.53 A, 2.2 µH, 5 V → 3.35 V). That gives roughly 36–130 kHz bursts at 10–37 mA (B-2), with about 10 mV ripple on about 30 µF effective.
- The 6.7 mA divider keeps a minimum load.
- The estimated coincident peak at the input is about 0.7 A: ESP Wi-Fi + SCD41 + LD2412 + panel + LEDs. That is far below the U15 limit of 1.8 A minimum.
- At 0.7 A with a compliant 3 A cable, VBUS stays at or above about 4.6 V, which is about 0.6 V above PG falling (≤ 4.03 V).

**Short interruptions.**
- U15 reverse blocking (VIN − VOUT < −22…−36 mV) holds +5V on about 20 µF.
- PG drops after about 0.05–0.2 ms at 0.1–0.3 A. +3V3 then reaches 3.08 V after a further roughly 0.02–0.08 ms, and U16 pulls CHIP_PU low within 30–50 µs.
- **Any VBUS break longer than roughly 0.1–0.3 ms gives a complete, clean restart** after about 0.23 s. Shorter breaks are bridged.
- The +3V3 rail never runs below regulation while the ESP runs. +3V3 is either regulated or the ESP is held in reset.

**Power-down.** PG removes the buck at a +5V of at least 3.93 V, before the TPS62932 VIN UVLO (3.1–3.5 V falling). +3V3 decays, and U16 asserts at 3.02–3.14 V. With CHIP_PU low the ESP32-C6 is powered down and its memory is lost (B-1). Once the ESP is in reset, R21 and R15 switch U3, U13 and U14 off.

**Restart while warm.**
- The TPS62932 supports a pre-biased start.
- U15 re-runs its dVdt ramp. U16 re-times its full delay.
- The straps are re-latched from pull-ups that do not depend on temperature. Nothing holds state across a power cycle except NVS.

**What bounds harm.**
- The USB source and U15 together bound the energy: U15 trips at 1.8–2.2 A, after a delay set by C50 (1 nF on ITIMER; the delay value was not read, see §8), and latches off. The upper bound is therefore about 10 W into the +5V and +3V3 domains for a partial short just below the trip level.
- Further limits apply inside: U3 at 550–900 mA, U13/U14 at ≤ 0.35/0.45 A, and F1 at 0.3 A trip for the panel boost.
- The main +3V3 rail itself is limited only by U15. That is the residual exposure to a random part failure, such as a cracked 22 µF MLCC on +3V3. It is the same as for any USB-powered board.
- Exposure starts only with **unattended** use, which `CONTEXT.md` defers to a later release. On the supervised bench, the TP34 check in §7 shows excess current early.

---

## 4. Findings

### B-1 — Supervisor-forced chip resets make the firmware brownout lockout unreachable (P = B)

**Anchors**
- U16 TLV803EA30: VDD on +3V3 at `nets.csv:23`; RESET at `nets.csv:251-253`.
- R53/R6/C48 to U4 EN: `nets.csv:99-103`.
- `firmware/components/board/src/board.cpp:66` (`RTC_NOINIT_ATTR g_retained_power`), `:220-222`.
- `firmware/components/board/include/board/source_current.h:37-54`.
- `firmware/components/display/include/display/refresh_policy.h:37`.

**Sources**
- ESP32-C6 datasheet v1.6:
  - §4.1.3.2 p. 41: "Except for Chip Reset, all reset types preserve the data stored in internal memory."
  - Pin table p. 28: CHIP_PU "Low: off, disables the chip (powered down)".
  - Table 5-11 p. 68: "CHIP_PU is set to low level, the chip is powered off".
- TLV803E SLVSES2J p. 8–9: VIT− 3.08 V ± 2 %, tPD_HL 30–50 µs.
- GDEY0213B74 spec p. 25: life "1000000 times or 5 years"; p. 10: full update time 3 s.

**What happens**
- `recovery_state()` moves to Lockout only when `esp_reset_reason() == ESP_RST_BROWNOUT` twice in a row, with the history kept in RTC no-init memory.
- On this board, +3V3 is either regulated (the buck runs only while PG is high) or collapsing quickly after PG drops. During the collapse, U16 asserts at 3.02–3.14 V and drives CHIP_PU low. Whatever the internal brownout detector does first (its threshold is not in the chip datasheet), the sequence always ends with CHIP_PU low.
- A CHIP_PU reset is a chip reset: memory is lost and the reason is POWERON. So `Brownout` is never recorded, and `Lockout` after brownouts can never be reached.
- The CC-withdrawal paths still work, because `shed_and_restart` uses `esp_restart`, a software reset that keeps RTC memory (`board.cpp:175-184`).

**Trigger and why it could occur**
- The trigger is a source that collapses under load: a weak or fake "dedicated 5 V/2 A" USB-A charger, a thin cable, or a charger that folds back.
- `power_mode()` allows the radar on a Default-CC source declared "dedicated" (`source_current.h:95-96`), with no measurement of its capability.
- Each collapse below UVLO (3.94 V) or PG (3.93 V) gives a power-on reset. The firmware then starts fresh, can grant the radar again, and loops.
- Each boot starts with a full refresh (`refresh_policy.h:37`). At one loop per 10 s that is about 8,600 full refreshes a day, against a panel life of 1,000,000.

**Evidence against**
- With the supplies listed in `CONTEXT.md` (USB-C 3 A, or a real 2 A dedicated charger), the estimated peak input of about 0.7 A leaves more than 0.6 V of headroom. No brownout is expected.
- The loop is a foreseeable-misuse case, not normal use.

**Classification and exposure**
- Category: foreseeable misuse (weak supply), made worse by a firmware/hardware fit gap.
- Harm: harmless loss of function (restart loop) plus panel wear. No hazard.
- Units exposed: both prototypes, only with a weak supply.
- Recovery: easy. Change the supply or update the firmware.

**Prototype test (safe, catches it at once).** On the bench, unplug and replug USB, or break VBUS briefly. Then read the reset reason that the firmware logs at boot (`main/main.cpp:87-88`) or sends in telemetry (`main/main.cpp:185`). Expect POWERON, never BROWNOUT. That confirms the lockout path cannot fire.

**Smallest correction (firmware only; keep U16).**
- Count rapid power-on restarts in NVS instead: for example, a POWERON within N seconds of granting radar or sensor power counts as a brownout, and two in a row mean Lockout.
- Alternatively, derive the decision from the CC/source classification alone, and remove the dead brownout branch.
- No hardware change is advised. The external supervisor is the better protection for the module.

### B-2 — LD2410S option: PFM burst spectrum of +3V3 lies in the band Hi-Link asks to keep clean (P = B)

**Anchors**
- U2 TPS62932 (PFM device): `parts.csv:144`.
- U14 IN on +3V3 and OUT on /RADAR_3V3, with C41 1 µF and J6.8: `nets.csv:22,226-228`.
- `parts.csv:56` (J6, either module).

**Sources and calculation**
- LD2410S user manual V1.2, "Power supply precautions", printed p. 27 (PDF p. 29): "input voltage range … 3.0 V ~ 3.6 V, and the power supply ripple has no obvious spectral peak within 100 kHz".
- TPS62932 SLUSEA4D:
  - p. 7: IPEAK_MIN 0.53 A;
  - §9.4 p. 18: in PFM "the switching frequency decreases to maintain regulation".
- Per pulse: t_on = 2.2 µH × 0.53 A / (5 − 3.35) V = 0.71 µs; t_off = 2.2 µH × 0.53 / 3.35 = 0.35 µs. Q = ½ × 0.53 A × 1.06 µs = 0.28 µC.
- Burst rate = I_load / Q: **36 kHz at 10 mA, 71 kHz at 20 mA, 132 kHz at 37 mA**. Amplitude is about Q / C_eff ≈ 0.28 µC / 30 µF ≈ 10 mV.
- U14 is a switch with no filtering, and C41 (1 µF) is the only capacitor at J6.8.

**Trigger and why it could occur**
- The LD2410S is fitted, and the board is at light load: the ESP is idle between Wi-Fi bursts, plus the 6.7 mA divider.
- The buck is then in PFM with bursts below 100 kHz.
- The LD2410S is a 24 GHz FMCW radar running directly from 3.3 V. Supply ripple at its IF frequencies can raise its noise floor or create false targets.

**Evidence against**
- Hi-Link gives no amplitude limit. About 10 mV may be tolerated.
- During Wi-Fi bursts the buck leaves PFM.
- The LD2412 is the other option. It runs from 5 V through its own regulator, and Hi-Link states only "> 200 mA" for it.

**Classification and exposure**
- Category: intended use (margin).
- Harm: degraded presence detection (false or missed presence), a harmless loss of function. No hazard.
- Units exposed: only units fitted with the LD2410S.
- Recovery: easy.

**Prototype test.** No multimeter test can see this. Once a UART driver or the Hi-Link PC tool is used through TP16/TP25, compare the LD2410S engineering-mode gate energies in an empty room against an LD2412, or against the LD2410S on a clean bench 3.3 V supply. Prototype radar evaluation would catch it in time, before release.

**Smallest corrections, in order of preference.**
1. Fit the LD2412 on the prototypes. No change is needed.
2. If the LD2410S is chosen, filter J6.8, for example with a ferrite bead plus 10 µF placed after U14. A wire change on the prototype is enough to test this.
3. Optional board-level alternative: the **TPS62933F**, covered by the same datasheet (same SOT-583 pinout, FCCM, SS pin). TI's Table 10-2 (p. 32) is titled "Recommended LC Combination for TPS62933", so the fitted 2.2 µH and about 30 µF stay as recommended. The ripple moves to 1.2 MHz at all loads, and the part can sink current (ILS_NOC 1.2–3.6 A, p. 7), which also makes D6 leakage irrelevant (C-2). Its high-side limit is higher (4.2–5.8 A against 2.8–4.0 A, p. 6). That is still below L1's 7.1 A saturation, and U15 bounds the input anyway. The cost is light-load efficiency, which does not matter for a permanently USB-powered unit. It was rejected as a requirement, because the LD2412 avoids the issue.

### C-1 — U15 ILM pin carries C49 (100 nF) through R22 (4.7 kΩ) and a 56 mm track; IO2 shifts the trip current (P = C)

**Anchors**
- U15.9 ILM (/IN_LIM: R42 1.65 kΩ, R22): `nets.csv:186-188`.
- /BOARD_ID (R22, C49, TP34, U4.27 IO2): `nets.csv:63-66`.
- Positions (`pads.txt`): R42 at x = 46.0 and R22 at x = 47.05 (pads at y 22.9 and 23.8), 3.4–4.5 mm from the ILM pad at (42.65, 24.43). C49 is at (10.98, 6.6), at the far end of a 56 mm, 0.2 mm track.
- `board.cpp:37` (100 µs settle), `:247-274` (ID read: pull-up, then pull-down, which is left enabled).

**Sources**
- TPS25947 SLVSFC9C:
  - §7.3.6 Note p. 35 ("parasitic capacitive loading on the ILM pin is < 50 pF for stable operation"); also p. 43 and layout p. 63;
  - p. 42 ("ILM pin can be connected to the MCU ADC input for current monitoring");
  - p. 9: ILIM with RILM 1.65 kΩ is 1.800 / 2.028 / 2.200 A;
  - p. 10: GIMON 165 / 182 / 200 µA/A; scalable fast trip 201 % of ILIM.
- ESP32-C6 datasheet v1.6, Table 2-1 p. 16: GPIO2 is "IE, WPU" at reset.

**Calculation**
- V_ILM at ILIM = 2.028 A × 182 µA/A × 1.65 kΩ ≈ 0.61 V.
- Impedance at the pin: 1.65 kΩ at DC, and 1.65 kΩ ∥ 4.7 kΩ = 1.22 kΩ above about 340 Hz (pole about 251 Hz, zero about 339 Hz).
- So for overloads shorter than about 0.5 ms the effective trip rises by 1.35×, to **about 2.7 A** (2.4–3.0 A), and the fast trip correspondingly.
- With the IO2 weak pull-up (at reset and during the ID read; about 45 kΩ typical for this family, not stated by Espressif), about 0.1 V is injected. **ILIM falls by about 16 %**, to about 1.7 A typical.
- With the pull-down left on after detection: +3 %.
- IO2 driven high: V_ILM ≈ 3.35 × 1.65 / 6.35 ≈ 0.87 V, above the trip level. U15 (L = latch-off variant) turns off and stays off until VBUS is cycled.

**Why it is only C**
- The capacitance directly on the pin is small: the parts are about 5 mm from the pin. The 100 nF is isolated by 4.7 kΩ and looks resistive above about 1 kHz.
- The phase lag added to the ILM node is ≤ about 10°.
- The current-limit loop of the circuit-breaker variant is active only at start-up, where inrush is about 4 mA.
- All the shifts stay between about 1.5 and 3 A. The worst coincident load is about 0.7 A, and the USB source limits current anyway.
- The board-ID read is unaffected: with the pull-up, IO2 sits at about 0.41 V, below VIL = 0.84 V, and the node has already settled since reset.

**Classification and exposure**
- Category: a design departure, not a fault in intended use.
- Harm: none. A future IO2 switch-off is a deliberate latch that needs a replug. That is acceptable supervised, but must be a conscious choice before unattended use.
- Units: both.

**Check (bench, useful anyway).** TP34 doubles as an **input-current monitor**: about 0.30 V/A at ILM, or about 0.27 V/A at TP34 with the IO2 pull-down. Expect ≲ 0.05 V idle. A reading above 0.3 V with radar and sensors off means more than about 1 A: unplug. GIMON accuracy is specified only from 0.5 A, so this is a coarse check.

**Correction (next revision, optional).**
- To meet TI's rule strictly, move C49 off this net, or raise R22 to ≥ 47 kΩ. The ILIM shift then falls below 4 %, but IO2 can no longer trip U15.
- For the planned switch-off, drive EN/UVLO instead, which TI documents (p. 42), for example with a small NMOS from the UV mid-point to GND.
- For the prototypes, no change.

### C-2 — Departures from TI's buck circuit: D6 and the 120 Ω / 383 Ω divider (P = C)

**Anchors**
- D6 PMEG3020EP: anode +3V3 at `nets.csv:11`, cathode +5V at `nets.csv:55`; `parts.csv:52`; pads at `pads.txt:157-159`.
- R3/R4: `nets.csv:17,78-80`; `parts.csv:62-63`.

**Sources**
- TPS62932 SLUSEA4D:
  - §9.3 p. 19: "Setting RFBB = 10 kΩ and RFBT in the range of 10 kΩ to 300 kΩ is recommended"; lower RFBB only "increases the divider current and reduces efficiency at very light load";
  - p. 7: OVP 112–118 %. The PFM part cannot sink current.
- SGM2210 Rev A.1 p. 3: abs max EN and OUT are −0.3 V to VIN + 0.3 V.
- The PMEG3020EP maker datasheet was **not obtained** (Nexperia returned 403).

**Effects in normal use, checked independently of the faults the parts address**
- **Divider.**
  - It draws 6.67 mA continuously: 22 mW, about 5 mA from 5 V.
  - Accuracy is better than TI's example (0.1 % parts, low noise pick-up).
  - It is a useful bleeder: the PFM converter cannot sink, so any current pushed into +3V3 must be absorbed by loads.
- **D6.**
  - It is reverse-biased by 1.65 V, so it never conducts while running.
  - Its Schottky leakage flows into +3V3. Its value is unknown and rises steeply with temperature. The 6.7 mA bleeder plus the ESP absorb it, even with the ESP held in reset (SW1 pressed), unless the leakage exceeds about 6.7 mA.
  - At power-down it keeps +5V ≥ +3V3 − about 0.3 V. In the window between PG falling and U16 asserting (about 0.1 ms, while SENS_EN may still be high), that keeps U3 EN inside VIN + 0.3 V. Without D6, the TPS62932 high-side body diode (about 0.6 V) would allow about 0.6 V of excess.
  - It also takes the reverse current that would otherwise flow through the U2 body diode.
- **Net benefit:** small but positive. Keep both parts.

**Random failure considered.**
- A shorted D6 puts 5 V on +3V3, above the ESP's 3.6 V and the panel's 4.0 V abs max. The result is loss of that unit, bounded by U15's 2 A trip.
- This is the same class as a high-side FET short in U2, which exists anyway, and D6 is stressed at 1.65 V of 30 V. No action.

**Classification.** A design departure with no fault. Units: both.

**Check (optional, bench).** Hold SW1 and read TP2. It must stay at 3.30–3.41 V, which shows that the leakage is below the bleeder.

**Correction.**
- None needed.
- Record the reason for both departures in the design notes.
- Obtain the PMEG3020EP datasheet. Confirm that IR at VR = 1.65 V stays below about 3 mA up to the highest board temperature.

### C-3 — +3V3 (3.35 V nominal) exceeds the ESP32-C6 eFuse-programming limit of 3.3 V (P = C)

**Anchors**
- U4.2 3V3 on +3V3: `nets.csv:24`.
- R3/R4: `nets.csv:78-80`.
- `firmware/sdkconfig.defaults:75-82`: signed apps without secure boot, no flash encryption, rollback without anti-rollback.

**Source.** ESP32-C6 datasheet v1.6, Table 5-2 note 3, p. 64: "If writing to eFuses, the voltage on VDDPST2 should not exceed 3.3 V as the circuits responsible for burning eFuses are sensitive to higher voltages."

**Trigger.**
- Any eFuse burn, whether manual (`espefuse`), by secure boot, by flash encryption or by anti-rollback.
- The rail is 3.30–3.41 V, so it is above the limit by up to 0.11 V.
- The current configuration and code burn no eFuses: no `esp_efuse_write*` call was found.

**Classification.** Category: future misuse or configuration. Harm: possible unreliable eFuse programming (contained to one unit). No hazard. Units: both, only if eFuses are burned.

**Test.** Not needed now.

**Correction.**
- Do not burn eFuses on these boards.
- If a release needs secure boot, flash encryption or anti-rollback, choose the rail setting and the supervisor threshold together. With VFB at ±1.5 %, a fixed divider cannot keep +3V3 at or below 3.30 V and also stay clear of U16's release level (up to 3.19 V). For example, R3 = 374 Ω gives 3.24–3.34 V: that still exceeds 3.30 V and leaves only 0.05 V above 3.19 V. The TLV803E family offers lower thresholds (1.7–4.63 V, SLVSES2J Fig. 5-1 p. 3).

### C-4 — LD2410S supply follows SENS_EN; FAULT outputs unused; radar serial pins not released with the sensor rail (P = C)

**Anchors**
- U14.4 EN on /SENS_EN: `nets.csv:256`.
- U13.3 and U14.3 FAULT not connected: `nets.csv:412-413`.
- `board.cpp:452-469`: `set_sensor_rail` releases only the I2C pins.
- `board.cpp:538-561`: `set_radar_supply` releases the radar pins but switches only RADAR_EN.
- `load_interlock.h:9-12`.

**Source.** TPS25200 SLVSCJ0F: FAULT is an "active-low open-drain output, asserted during overcurrent, overvoltage or overtemperature" (pin table p. 3). Leaving it open is allowed.

**Effects.**
- With an LD2410S fitted:
  - its power is not governed by `radar_power_allowed()` or by the radar command. That is acceptable for its 0.1 mA average draw.
  - when the sensor rail is switched off (`sensor_task.cpp:938-957`), IO18 and IO19 are not released. Today there is no UART driver, so they are inputs. A future driver that idles TX high while U14 is off would back-feed the LD2410S RX pin through R51 330 Ω. The current is at most about 8 mA, which is bounded. U14 blocks reverse current, so it cannot reach +3V3.
- Overcurrent on either radar supply goes unreported.

**Classification.** Consistency. No present fault. Units: both, depending on the module fitted.

**Test.** None needed now.

**Correction (firmware).**
- In `set_sensor_rail(false)`, also release `radar_tx`/`radar_rx` when the LD2410S variant is configured.
- Document that U14 follows SENS_EN.
- Optionally, route FAULT to a spare GPIO in a later revision.

### C-5 — FPC thickness tolerance wider than the connector's recommendation (P = C)

**Anchor.** J5 KH-FPC0.5-H2.0SMT-24P-QCHF: `parts.csv:55`, `pads.txt:202-`.

**Sources**
- GDEY0213B74 spec p. 7, FPC side view: "0.30 ± 0.03" at the stiffener; stiffener 6.00 ± 0.5 mm.
- Kinghelm drawing 8.01A0 rev L (2019-01-16), "Recommended FFC/FPC":
  - 0.30 ± 0.02 thick;
  - contacts 0.35 ± 0.03 wide at 0.50 ± 0.03 pitch;
  - width DIM C + 1.0 = 12.50 ± 0.05;
  - stiffener ≥ 4.50 mm;
  - durability "20 times min";
  - "FPC not mating condition banned closure".

**Effect.** At the GD extremes (0.27 or 0.33 mm), contact force or insertion force is slightly outside the connector maker's window. The connector is dual-contact, so the FPC face is irrelevant. The other GD FPC dimensions match: width 12.50, contact span 11.50, stiffener longer than 4.5 mm.

**Classification and exposure.**
- Category: assembly and mechanical margin.
- Harm: intermittent panel contact, a harmless loss of function, contained to one unit.
- Units: both, at the extremes only.
- Recovery: re-seat the FPC (≤ 20 cycles).

**Test.** After seating, check that the lock closes flat and that the FPC sits square and fully inserted. A failed refresh or a BUSY timeout would show a poor contact at once (`ssd1680.cpp:119-132` reports the failed step).

**Correction.** None for the prototypes. Keep re-insertions low. Do not close the actuator without an FPC; the order already says "do not open J5 latch".

---

## 5. Function details: checked and found right

### 5.1 The +3V3 converter and everything on the rail

**Parts around U2**
- **Pinout.** U2 pins 1 RT/GND, 2 EN, 3 VIN, 4 GND, 5 SW, 6 BST, 7 SS, 8 FB (`pads.txt:474-482`) match TI.
- **Land.** 8 × 0.67 × 0.30 mm, 0.5 mm pitch, 1.48 mm row spacing: identical to TI's DRL0008A example board layout (package pages). The CPL rotation (90) agrees with the supplier footprint orientation.
- **Inductor.** L1 2.2 µH meets TI Table 10-2 for 3.3 V at 1.2 MHz. XAL4020-222: DCR 35.2 / 38.7 mΩ, Isat 7.1 A, Irms 6.7 A (20 °C rise), against a U2 high-side limit of 2.8–4.0 A. The land of 0.98 × 3.40 mm at 2.37 mm centres equals Coilcraft's recommended land.
- **Output capacitance.** About 30 µF effective (C2, C5 22 µF/25 V; C7, C40, C17 1 µF; C6), against TI's 30 µF typical and 10 µF minimum. Not too large for start-up.
- **Input.** C1 22 µF plus C37 100 nF/50 V, whose +5V pad is 1.2 mm from the VIN pad (TI asks for 10 µF + 0.1 µF, p. 32). BST C38 100 nF/16 V. SS C39 10 nF ≥ 6.8 nF minimum (§10.2.2.4, p. 31).

**Behaviour**
- **Start and soft start:** see §3. The rail rises monotonically in about 1.5 ms. Pre-bias is supported (p. 16).
- **Light load:** PFM, about 10 mV ripple and bursts of 36–130 kHz (B-2 only). The bleeder ensures the PFM converter never has to sink current.
- **Load steps:** not measured. My estimate is 30–70 mV undershoot for a 0.3 A Wi-Fi step, which still leaves ≥ about 0.09 V to U16 VIT− max.
- **Interruptions and power-down:** see §3.

**Devices on the rail and their limits**

| Device | Limit | Status at 3.29–3.42 V |
|---|---|---|
| ESP32-C6-WROOM-1 | 3.0–3.6 V, abs max 3.6 V (module datasheet v1.4 p. 26) | OK |
| Panel VCI/VDDIO | 2.2–3.7 V, abs max 4.0 V (GD p. 9–10) | OK |
| TLV803 | VDD 1.7–6 V (SLVSES2J p. 6) | OK |
| TPS25200 (U14) IN | 2.5–6.5 V (SLVSCJ0F p. 4) | OK |
| LED and pull-ups | — | Passive |
| F1 | 15 V maximum | OK |

**Every other path into or out of +3V3**
1. D6: leakage in, forward out at power-down (C-2).
2. R3/R4: 6.7 mA out.
3. U14: switch out; blocks reverse current while disabled (IREV 3–5 µA, p. 5).
4. I2C: open-drain to pull-ups on +3V3_SENS. The ESP releases the pins before the sensor rail is switched off (`board.cpp:463-465`).
5. Mic clocks: driven from +3V3 into ICS-43434 inputs, VDD + 0.3 V = 3.55 V minimum against 3.42 V maximum. They are held low before the sensor rail is switched (`sensor_task.cpp:938-944`).
6. Radar UART: released when the radar is off (`board.cpp:555-557`). See C-4 for the LD2410S.
7. CC_SENSE (IO1), fed from CC1 and CC2 through R26/R27 (100 kΩ each): at most about 17 µA into an unpowered pin.
8. IO2 into ILM: at most about 0.5 mA (C-1).
9. Test pads:
   - **TP2** fed from outside: D6 lifts +5V to about 3.0 V. That is below the TPS62932 VIN UVLO of ≥ 3.4 V, so the buck stays off. U15 blocks reverse current (IREVLKG about 4.9 µA). A 5 V supply on TP2 would be foreseeable misuse that destroys that unit only.
   - **TP7/TP11** (UART0 used for programming) on an unpowered board: back-power through ESD diodes. U16 holds the ESP in reset below 3.08 V, which is benign.

**Assembly-defect sensitivity**
- An open or tombstoned **R3** gives FB = 0, so the buck drives toward VIN and **5 V reaches the 3.3 V domain**. OVP cannot see it, because OVP senses FB.
- A reversed **D6** puts about 4.7 V on +3V3.
- Both are single assembly defects, and both are caught by the unpowered checks P0-c and P0-d in §7 before first power. The CPL rotation of D6 (90) agrees with the supplier SMAF footprint, with the cathode toward +5V, and placement confirmation is required by `ORDER.md`.

### 5.2 Reset and start

**Supervisor and button**
- **U16 part and land.** DBZ standard pinout (no "R" or "V" letter in the part number), pin 1 GND, pin 2 RESET, pin 3 VDD (Fig. 6-1, p. 4). The land equals TI's DBZ land: 3 × 1.3 × 0.6 mm, 0.95 / 2.1 mm spacing. The CPL rotation (90) agrees with the supplier footprint.
- **Pull-up.** The open-drain RESET is pulled up by R6 + R53 = 10.33 kΩ, so it sinks 0.32 mA when asserted. /EN then sits at VOL + 0.1 V, below VIL = 0.25 × VDD.
- **SW1.** It shorts /RESET to GND directly. The supervisor output is open-drain, so there is no contention. On release, EN rises with τ = 0.10 ms. Holding the button longer than 50 µs meets tRST.
- **SW1/SW2 pins and land.** Alps (C127481 copy, p. 2–3): ① and ③ are common, ② is switched. On the board, ① and ③ are pad 1 (GND), ② is pad 2 (/RESET or /BOOT) and the frame pads are GND (`nets.csv:68,252,358-361`). Pads 0.75/0.6 × 1.8 mm across 3.2 mm and frame pads 1.3 × 0.9 mm across 5 mm equal Alps' land (`pads.txt:384-391`). No track or via lies in Alps' 2 × 1.2 mm prohibited copper area (`scratch/tools/swkeepout.py`). The contact load of 0.32 mA at 3.3 V lies inside the 10 µA/1 V to 50 mA/12 V rating (p. 1).

**Levels and times**
- **Power-up:** U16 holds RESET low from VPOR 0.7 V until 130–270 ms after VDD exceeds VIT+ (≤ 3.19 V).
- **Slowly rising supply:** it cannot occur on +3V3, because the buck starts only after PG, at full VIN.
- **Slowly falling VBUS:** +3V3 stays regulated until PG removes the buck. Then it falls quickly, and U16 trips at 3.02–3.14 V (tPD_HL 30–50 µs; glitches shorter than about 10 µs are ignored).
- **Short dip:** a full restart once longer than about 0.1–0.3 ms (§3).
- **Warm restart:** identical to a cold start.

**Espressif's EN advice.** Espressif suggests 10 kΩ / 1 µF "usually" and says it "should be adjusted" to the power-up timing (WROOM-1 datasheet v1.4 §9 p. 40). 10 kΩ / 10 nF is acceptable here because U16 provides the 200 ms delay. This departure is justified, and no finding is raised.

**Strap pins (ESP32-C6 datasheet v1.6 §3, p. 33–35)**
- **GPIO9:** R7 pull-up, so SPI boot by default. SW2 pulls it low for download mode.
- **GPIO8:** R8 pull-up, which is required high for download mode. It is also EPD RES#. The panel side is an input.
- **GPIO15** (EPD SCK): JTAG source only if EFUSE_JTAG_SEL_ENABLE is burned. It is not burned.
- **MTMS = GPIO4** (mic SCK) and **MTDI = GPIO5** (mic SD, R25 pull-down): these only choose the SDIO sampling edges. SDIO is unused, so they are harmless.
- **ROM print:** goes on TXD0 = EPD D/C. CS stays high through R20 100 kΩ, so the panel ignores it.
- **Download mode:** reached by holding SW2 while tapping SW1, or by the USB-Serial/JTAG host-controlled reset. The console is USB-Serial/JTAG (`sdkconfig.defaults:24`).

**Board ID read.** IO2 reads low with the pull-up (about 0.41 V) and low with the pull-down, so the board is detected as rev 2.0. The 100 µs settle is shorter than τ ≈ 0.56 ms, but both the initial and final levels are on the same side of VIL.

**Firmware start sequence.**
- `prepare_rev2_pins` parks the mic clocks low, drives SENS_EN and RADAR_EN low, then releases the holds (`load_interlock.h:19-44`, `board.cpp:306-327`).
- The cut-off ISR and the restart hook drop both enables and hold them (`board.cpp:168-173,388-433`).
- This is correct.

### 5.3 Display supply and interface

**Reference circuit, GD p. 29.** Requirements versus examples:

| Part | GD requirement (parts table) | GD example value | Design | Result |
|---|---|---|---|---|
| Caps | ≥ 25 V, X5R/X7R, 0603/0805 | 1 µF | 1 µF/50 V X5R 0603 (C17–C24, C27, C28); C26 pump 4.7 µF/50 V; C25 4.7 µF/25 V | Better than required. Count is at least the reference count (VGH and VGL have two each). |
| R1, R2 | 1 %, ≥ 0.05 W | R1 1 MΩ (GDR to GND), R2 2.2 Ω (RESE to GND) | R18 1 MΩ 0603 1 %; R19 2.2 Ω 0805 1 % | Equal values, same positions |
| Diodes | MBR0530, VR ≥ 30 V, Io ≥ 500 mA, VF ≤ 430 mV | — | MBR0530T1G (onsemi): VRRM 30 V, IF 0.5 A, VF 0.375 V at 0.1 A and 0.43 V at 0.5 A | Match. Polarities match: D2 SW→VGH, D3 PUMP→GND, D4 VGL→PUMP. Reverse stress about 20–22 V of 30 V. |
| Q1 | Si1308EDL, VDS ≥ 30 V, VGS(th) ≤ 1.5 V, RDS(on) ≤ 400 mΩ | — | Si1308EDL: VDS 30 V, VGS(th) ≤ 1.5 V, RDS(on) 0.185 Ω at 2.5 V, VGS ±12 V | Match. G-S-D pins 1-2-3 match; CPL rotation agrees with the footprint. |
| L1 | "refer to NR3015, Io = 500 mA (max)" | 47 µH | SWPA4030S470MT, 47 µH; distributor data: about 0.72 A rated, about 0.95 A Isat, 0.58 Ω | Meets the requirement on distributor data. Maker datasheet is a gap. |
| P1 | 24 pins, 0.5 mm | — | Kinghelm 24P 0.5 mm, dual contact, 50 V, 0.5 A per pin | Match. The largest adjacent-pin difference, VGH (pin 21) to VSL (pin 22), is at most 37 V, below 50 V. |

- **Departure: F1 PTC** in series with the boost inductor, with C25 behind it.
  - *Normal use:* GD's typical supply current is about 3.5 mA (p. 10). Through 0.9–6 Ω that drops ≤ 21 mV. Charge-up currents of tens of mA drop ≤ about 0.1–0.3 V. Pulses come from C25. Ihold 0.10 A at 23 °C (0.06 A at 60 °C) is never approached.
  - *Fault addressed:* a Q1 short or a GDR stuck high would put about 3.3 V across L2 and R19, which is about 1.2 A, about 3 W in R19 and an overload on L2. F1 limits this to below 0.3 A.
  - Net benefit for unattended use: positive.
- **Working voltages.** The SSD1680 can set VGH to 10–20 V (VGL correspondingly negative), VSH1/VSH2 to 2.4–17 V and VSL to −5…−17 V (SSD1680 Rev 1.4 p. 5); GD's OTP waveform picks the actual values. The worst cases are therefore 20 V on the VGH/VGL caps, about 20.4 V on Q1's drain and about 20–22 V reverse on D2–D4. With 50 V caps, a 30 V Q1 and 30 V diodes, the margin is at least about 25 %.
- **Logic and timing.**
  - VCI 3.29–3.42 V. VIH = 0.8 × VCI ≤ 2.74 V and VIL = 0.2 × VCI ≥ 0.66 V, both against ESP push-pull outputs.
  - BS1 is at GND, which selects 4-wire SPI. SPI mode 0 at 4 MHz (`esp_panel_bus.h:18`, `esp_panel_bus.cpp:70-75`), far below the SSD1680 limit.
  - RES# is held low 10 ms, then high 10 ms (`esp_panel_bus.cpp:84-90`).
  - BUSY has a pull-up and is polled.
  - In deep sleep, BUSY stays high, and the firmware checks this (`ssd1680.cpp:125-128`; SSD1680 0x10 description).
- **Firmware settings that set voltages.**
  - The firmware never writes 0x03, 0x04, 0x2C or 0x32. So VGH, VSH and VCOM all come from GD's OTP with each LUT load (0x22 0xF7 full, 0xFF partial). GD guarantees its optical data only with its own waveform (p. 10 note 3).
  - 0x18 0x80 selects the internal temperature sensor, consistent with TSCL/TSDA being left open.
  - 0x0C (booster soft start) is listed in GD's "typical" flow (p. 31) but is not sent, so the POR defaults 8Bh/9Ch/96h/0Fh apply (SSD1680 Rev 1.4 command table). That is an example step, and no finding is raised.
  - 0x01 (F9h, 00h, 00h), 0x11 = 03h, 0x44 (00h, 0Fh), 0x45 (0, F9h), 0x3C 05h/80h and 0x21 (00h, 80h) match a 122 × 250 panel.
  - A full refresh follows 5 partials (`refresh_policy.h:22,54`), as GD asks on p. 10.
- **Pin order after the fold.**
  - In GD p. 7 front view, pin 1 is left. The FPC edge is 8.15 ± 0.3 mm from the panel's left edge, 12.50 mm wide, with contacts spanning 11.50 mm.
  - The panel lies display-up over x 12.5–71.7 and y 2.0–31.2 (`mechanical/DIMENSIONS.md:179`). The FPC leaves toward +x into the fold room at x 71.7–76.0 (`DIMENSIONS.md:184`) and folds about an axis parallel to y, which keeps y. Seen from above, GD's front view is turned so that its bottom (the FPC) points to +x; its left edge, where pin 1 lies, is then the y = 31.2 edge.
  - Pin 1 therefore lands at y = 31.2 − 8.15 − 0.5 = 22.55, against J5 pad 1 at y = 22.5. Pin 24 lands at 11.05, against pad 24 at 11.0.
  - The FPC enters J5 from +x, the side opposite the SMT leads, as in the Kinghelm section view. Dual contact makes the face irrelevant. **Correct.**
- **J5 land.** 24 × 0.25 × 1.30 mm at 0.50 mm pitch. MP pads 1.6 × 2.8 mm at ±7.75 mm, consistent with Kinghelm's DIM F 13.90 and G 17.10.

### 5.4 Radar and sensor supplies and serial lines

**Radar switches**
- **Lands.** U13 and U14 pins 1 OUT, 2 ILIM, 3 FAULT, 4 EN, 5 GND, 6 IN, plus the exposed pad, match the TPS25200 pin table. The land is TI's DRV land: 0.45 × 0.30 mm, 1.95 mm row spacing, exposed pad 1.0 × 1.6 mm. CPL rotations agree with the supplier footprints.
- **Current limits.** From TPS25200 Eq. 1 (p. 15): typ 98322 / R^1.003, min 97399 / R^1.015 − 30, max 96754 / R^0.985 + 30, with R in kΩ. The equation agrees with the table (150 kΩ → 647 mA typ, p. 4).
  - U13 (330 kΩ): **241 / 293 / 350 mA**. LD2412 needs "supply capacity > 200 mA" (manual V1.01 p. 9/15), so the margin is +20 %.
  - U14 (248 kΩ): **331 / 390 / 454 mA**. LD2410S draws about 0.1 mA average.
- **Other TPS25200 features.**
  - The 5.25–5.55 V output clamp protects the LD2412 up to U15's OVLO of 6.36 V.
  - Discharge is 480–625 Ω when off.
  - EN switches on at ≤ 1.9 V and off at ≥ 0.6 V. R15 and R21 hold both switches off while the ESP is in reset.
  - Abs max is 7 V on OUT and EN.
- **Inrush.** An LD2412 behind 22 µF charges at the current limit within about 0.5 ms.

**Radar serial lines**
- Both modules are 3.3 V I/O (LD2412 manual p. 9/15; LD2410S 3.0–3.6 V).
- R51 and R52 (330 Ω) limit any contention to ≤ 10 mA.
- *Radar unpowered, ESP running:* the pins are released, as inputs (`board.cpp:555-557`, `load_interlock.h`). At reset, IO18/IO19 have at most weak pulls, giving ≤ about 0.07 mA of back-feed.
- *ESP unpowered, radar powered:* impossible. Both switches need an ESP GPIO high.
- **Footprint.** The J6 footprint matches both modules:
  - LD2412 4-pin row: TX, RX, GND, 3V3 (not connected). 3-pin row: OUT (not connected), GND, 5V.
  - LD2410S J2: 3V3, GND, OT1/TX, RX, OT2 (not connected).
  - Silkscreen labels are present.
  - Mounting a module upside down would apply 5 V to its OUT pin, or 3.3 V to OT2. That is foreseeable owner misuse and would destroy only the module. The labels mitigate it.

**Sensor supply (U3 SGM2210-3.3)**
- **Output.** ±1 % at 25 °C and ±1.5 % over temperature and load, so 3.25–3.35 V.
- **Current.** Limit ≥ 550 mA and short-circuit 600 mA, against a peak of about 0.22 A (SCD41 175/205 mA plus the others).
- **Dropout and heat.** Dropout ≤ 95 mV at 100 mA and about 130 mV at 300 mA, against a headroom of ≥ 1.2 V. Average dissipation is about 35 mW.
- **Enable and discharge.** EN VIH 1.3 V, VIL 0.4 V, with the R21 pull-down. Discharge resistance 95 Ω.
- **Output capacitance.** About 10 µF effective, inside the 1–22 µF range.
- **Pinout and orientation.** 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT. The order-notes orientation ("three-pin side to the top edge, pin 1 on the right") matches the pads: pins 1–3 at y = 27.1, pin 1 at x = 70.65.

**Sensor limits** (all against 3.25–3.35 V)

| Sensor | Supply range | Source |
|---|---|---|
| SCD41 | VDD 2.4–5.5 V; unloaded ripple ≤ 30 mV p-p; LDO advised; VDD and VDDH tied | SCD4x v1.5 Table 4 |
| SGP41 | VDD and VDDH 1.7–3.6 V from one supply; RC (4.7 Ω + 1 µF) on VDD as in Fig. 6 | v1.0 |
| SHT45 | 1.08–3.6 V | — |
| BMP581 | VDD 1.71–3.6 V; VDDIO 1.08–3.6 V | — |
| VEML6031 | 2.5–3.6 V | — |
| ICS-43434 | 1.65–3.63 V | — |

Their I/O pins are rated relative to their own VDD. The I2C pull-ups go to +3V3_SENS, and the mic lines are held low while the rail is off.

**Sequencing.** I2C is released before SENS_EN goes low (`board.cpp:463-466`). The mic is stopped first (`sensor_task.cpp:938-944`), and its clocks are held low while the rail is off. No line drives an unpowered sensor.

---

## 6. Datasheet register (every distinct datasheet finding)

"Match" means the design meets the item. "Gap" means it could not be verified. "Rejected" means an option was considered and not required.

| Part | Item and conditions | Value | Design | Result | Source |
|---|---|---|---|---|---|
| TPS62932 | VFB, TJ 0–85 °C | 788 / 800 / 812 mV | VOUT 3.298–3.409 V | match | SLUSEA4D (Aug 2022) p. 6 |
| TPS62932 | VIN UVLO rising / falling | 3.4–3.8 / 3.1–3.5 V | PG cuts EN at +5V ≥ 3.93 V | match | p. 6 |
| TPS62932 | EN rising (typ / max); falling (min / typ); EN pull-up current | 1.21 / 1.28 V; 1.1 / 1.17 V; 0.7 µA | /BUCK_EN 1.79–2.06 V | match | p. 6 |
| TPS62932 | fSW with RT = GND | 1000 / 1200 / 1350 kHz | RT pin 1 to GND | match | p. 7 |
| TPS62932 | IHS limit; IPEAK_MIN | 2.8 / 3.4 / 4.0 A; 0.53 A typ | L1 Isat 7.1 A; PFM burst calculation | match; used in B-2 | p. 6–7 |
| TPS62932 | ISS; Eq. 6; SS minimum | 4.5 / 5.5 / 6.5 µA; tSS = CSS × VREF / ISS; ≥ 6.8 nF | 10 nF → 1.23–1.78 ms | match | p. 7, 22, 31 |
| TPS62932 | OVP | 112–118 % | Converter cannot sink current | note (C-2) | p. 7 |
| TPS62932 | RFBB recommendation | 10 kΩ (RFBT 10–300 kΩ) | 120 Ω / 383 Ω | departure (C-2) | p. 19 |
| TPS62932 | L and COUT for 3.3 V at 1.2 MHz | 2.2 µH; 30 µF typ, 10 µF min effective | 2.2 µH; about 30 µF | match | Table 10-2 (titled for TPS62933), p. 32 |
| TPS62932 | CIN | 10 µF + 0.1 µF | 22 µF + 100 nF | match | p. 32 |
| TPS62932 | Pre-biased start-up | supported | Warm restart | match | p. 16 |
| TPS62932 | DRL land | 0.67 × 0.3 mm, 1.48 mm row spacing | identical | match | land example (package pages) |
| TPS62933F | FCCM, sinks current (ILS_NOC 1.2–3.6 A) | — | not used | rejected as a requirement; option for B-2 | p. 1, 6–7 |
| TPS259474L | EN/UVLO rising / falling | 1.183 / 1.20 / 1.223; 1.09 / 1.116 V | VBUS 4.34 V on, 3.94 V off | match | SLVSFC9C (May 2026) p. 9 |
| TPS259474L | OVLO rising | 1.183 / 1.20 / 1.223 V | 6.36 V | match | p. 9 |
| TPS259474L | PGTH rising / falling | 1.20 V; 1.09 / 1.116 V | +5V 4.33 V / 3.93–4.03 V | match | p. 10 |
| TPS259474L | ILIM with RILM 1.65 kΩ | 1.800 / 2.028 / 2.200 A | peak about 0.7 A | match | p. 9 |
| TPS259474L | Scalable fast trip; fixed fast trip | 201 % ILIM; 22.2 A | — | note (C-1) | p. 10 |
| TPS259474L | GIMON, 0.5–5.5 A | 165 / 182 / 200 µA/A | TP34 monitor about 0.3 V/A | match (coarse) | p. 10 |
| TPS259474L | ILM capacitance | < 50 pF | 100 nF behind 4.7 kΩ | departure (C-1) | p. 35, 43, 63 |
| TPS259474L | ILM to MCU ADC | allowed | Driven by GPIO | partly outside TI's description (C-1) | p. 42 |
| TPS259474L | IdVdt; Eq. 4; series resistor | 0.81 / 2.21 / 3.82 µA; CdVdt = 2000 / SR; 100 Ω for CdVdt > 10 nF | 10 nF + 100 Ω | match | p. 11, 30 |
| TPS259474L | PG and PGTH abs max | 6.5 V | 2.06 V / 1.39 V | match | p. 7 |
| TPS259474L | Reverse blocking threshold; leakage | −22 … −36 mV; 4.86 µA | Dip hold-up; TP2 case | match | p. 10 |
| TPS259474L | L variant latch-off | — | IO2-high switch-off needs a replug | note (C-1) | Device comparison |
| TPS259474L | RPW land | L-shaped corner pads; 0.28 × 1.06 mm | Custom pads plus paste apertures | match | land example |
| TPS259474L | PG deglitch tPGA / tPGD; circuit-breaker delay set by ITIMER | unreadable in extracted text | C50 1 nF | gap | p. 11 |
| TLV803EA30 | DBZ pinout without a letter | 1 GND, 2 RESET, 3 VDD | same | match | SLVSES2J (May 2021) Fig. 5-1 p. 3, Fig. 6-1 p. 4 |
| TLV803EA30 | VIT− accuracy; VHYS | ± 2 %; about 1.2 % (≤ 1.5 %) | 3.018–3.142 V; VIT+ ≤ 3.19 V | match; ≥ 0.156 / 0.11 V margin | p. 8 |
| TLV803EA30 | tD (A); tPD_HL; tGI; VPOR | 130 / 200 / 270 ms; 30 / 50 µs; 10 µs; 0.7 V | — | match | p. 8–9 |
| TLV803EA30 | DBZ land | 3 × 1.3 × 0.6 mm, 0.95 / 2.1 mm | identical | match | land example |
| TPS25200 | Pinout DRV | 1 OUT … 6 IN, exposed pad | same | match | SLVSCJ0F (Jul 2025) p. 3 |
| TPS25200 | IOS, Eq. 1 | — | 241 / 293 / 350 mA (330 kΩ); 331 / 390 / 454 mA (248 kΩ) | match | p. 4, 15 |
| TPS25200 | VOVC clamp | 5.25 / 5.4 / 5.55 V | Protects LD2412 | match | p. 5 |
| TPS25200 | EN on / off | ≤ 1.9 V / ≥ 0.6 V | GPIO with 100 kΩ pull-down | match | p. 4 |
| TPS25200 | RDCHG; IREV disabled | 480–625 Ω; 3–5 µA | — | match | p. 4–5 |
| TPS25200 | Abs max OUT, EN, ILIM, FAULT; IN | 7 V; 20 V | — | match | p. 3 |
| TPS25200 | FAULT | open drain, optional | not connected | note (C-4) | p. 3 |
| TPS25200 | DRV land | 0.45 × 0.3 mm, 1.95 mm; exposed pad 1.0 × 1.6 mm | identical | match | land example |
| SGM2210-3.3 | Accuracy | ± 1 % at 25 °C; ± 1.5 % over temperature and load | 3.25–3.35 V | match | Rev A.1 (Dec 2021) p. 4 |
| SGM2210-3.3 | Dropout | 80 / 95 mV at 100 mA; about 130 mV at 300 mA | ≥ 1.2 V headroom | match | p. 4 |
| SGM2210-3.3 | ILIMIT; ISHORT | ≥ 550 mA (900); 600 mA | about 0.22 A peak | match | p. 4 |
| SGM2210-3.3 | EN VIL / VIH; IEN | 0.4 / 1.3 V; ≤ 1 µA | R21 100 kΩ | match | p. 4 |
| SGM2210-3.3 | RDIS | 95 Ω | — | match | p. 4 |
| SGM2210-3.3 | Effective COUT | 1–22 µF | about 10 µF | match | p. 3 |
| SGM2210-3.3 | Abs max EN, OUT | VIN + 0.3 V | D6 keeps it during power-down | match (C-2) | p. 3 |
| ESP32-C6-WROOM-1 | VDD33 | 3.0–3.6 V; abs max 3.6 V | 3.29–3.42 V | match | v1.4 p. 26 |
| ESP32-C6-WROOM-1 | tSTBL, tRST | ≥ 50 µs | 200 ms; 0.14 ms | match | p. 16 |
| ESP32-C6-WROOM-1 | EN RC | 10 kΩ / 1 µF "usually", adjust to timing | 10 kΩ / 10 nF + supervisor | justified departure | §9 p. 40 |
| ESP32-C6 | CHIP_PU VIH / VIL | 0.75 / 0.25 × VDD | — | match | v1.6 p. 65 |
| ESP32-C6 | CHIP_PU low means powered down; chip reset loses memory | — | U16 | basis of B-1 | p. 28, 41, 68 |
| ESP32-C6 | eFuse write | VDDPST2 ≤ 3.3 V | 3.35 V | C-3 | Table 5-2 note 3, p. 64 |
| ESP32-C6 | Straps GPIO8/9/15, MTMS/MTDI | — | pull-ups and button | match | p. 33–35 |
| ESP32-C6 | GPIO2 at reset | IE + WPU | ILM shift | note (C-1) | Table 2-1 p. 16 |
| ESP32-C6 | Brownout detector threshold | not specified | — | gap | — |
| GDEY0213B74 | Pin assignment | — | J5 map | match | Spec 2021-03-17 p. 7–8 |
| GDEY0213B74 | Abs max VCI; logic inputs | −0.5…4.0 V; −0.5…VCI + 0.5 V | — | match | p. 9 |
| GDEY0213B74 | VCI; VIH / VIL; current | 2.2–3.7 V; 0.8 / 0.2 × VCI; 3.5 mA typical operating current at VCI 3.0 V | — | match | p. 10 |
| GDEY0213B74 | Reference circuit and parts table | — | §5.3 | match (+ F1) | p. 29 |
| GDEY0213B74 | FPC: pin 1 position, width, thickness | 8.15 ± 0.3; 12.50; 0.30 ± 0.03 | — | match; thickness C-5 | p. 7 |
| GDEY0213B74 | Full refresh after 5 partial or fast refreshes | — | kMaxPartials = 5 | match | p. 10 |
| GDEY0213B74 | Operating flow incl. 0x0C | "typical" | 0x0C not sent (POR) | example; acceptable | p. 31 |
| GDEY0213B74 | Life; update time | 1,000,000 times or 5 years; 3 s | — | used in B-1 | p. 25 |
| SSD1680 | 0x0C POR; 0x10 BUSY high in sleep; flows | 8B / 9C / 96 / 0F | — | match | Rev 1.4 (Apr 2021), command table |
| SSD1680 | Voltage ranges | VGH 10–20 V; VSH1/VSH2 2.4–17 V; VSL −5…−17 V | caps 50 V; Q1 and diodes 30 V | match | Rev 1.4 p. 5 |
| Si1308EDL | VDS; VGS; VGS(th); RDS(on) | 30 V; ± 12 V; ≤ 1.5 V; 0.185 Ω at 2.5 V | GD minimums | match | Vishay 63399 Rev C p. 1–2 |
| MBR0530T1G | VRRM; IF; VF | 30 V; 0.5 A; 0.375 V at 0.1 A, 0.43 V at 0.5 A | GD minimums | match | onsemi MBR0530T1/D p. 1–2 |
| MF-FSMF010X | Ihold / Itrip at 23 °C; Vmax; R; derating | 0.10 / 0.30 A; 15 V; 0.9–6 Ω; 0.06 A at 60 °C | 3.5 mA typ | match (net benefit) | Bourns MF-FSMF datasheet |
| XAL4020-222 | L; DCR; Isat; Irms; land | 2.2 µH; 35.2 / 38.7 mΩ; 7.1 A; 6.7 A; 0.98 × 3.40 mm at 2.37 mm | identical land | match | Coilcraft Doc 806-1 (rev. 02/25/26) |
| SWPA4030S470MT | Rating | maker datasheet not obtained | distributor about 0.72 A rated | gap | — |
| PMEG3020EP | IR at 1.65 V up to temperature; VF | maker datasheet not obtained | — | gap (C-2) | Nexperia returned 403 |
| Kinghelm 24P | Recommended FPC; ratings; durability | 0.30 ± 0.02; 0.5 A, 50 V; 20 cycles | GD 0.30 ± 0.03 | C-5; land match | Drawing 8.01A0 rev L |
| Alps SKRTLBE010 | Terminal map; land; contact rating | ①③ common, ② switched; pads 0.75/0.6 × 1.8 mm plus frame pads 1.3 × 0.9 mm; 10 µA/1 V to 50 mA/12 V | identical land; 0.32 mA | match | Alps page, LCSC C127481 copy, p. 1–3 |
| HLK-LD2412 | Supply; IO | 5 V or 3.3 V, > 200 mA; 3.3 V IO | 5 V through U13 | match | Manual V1.01 p. 9, 15 |
| HLK-LD2410S | Supply; ripple; current | 3.0–3.6 V; no spectral peak < 100 kHz; 0.1 mA avg | through U14 from the buck | B-2 | Manual V1.2 p. 27 (PDF 29) |
| SCD41 | VDD; ripple; peak current; LDO | 2.4–5.5 V; ≤ 30 mV; 175 / 205 mA; advised; VDD and VDDH tied at the sensor | U3; U6 pins 7 and 19 both on +3V3_SENS | match | SCD4x v1.5 (Jul 2023) Table 4, §2.3 |
| SGP41 | VDD, VDDH; decoupling | 1.7–3.6 V from one supply; RC on VDD, 1 µF on VDDH recommended (Fig. 6) | R14 4.7 Ω + C11 1 µF on VDD; VDDH on +3V3_SENS | match | v1.0 (Dec 2021) p. 5, 7 |
| SHT45 / BMP581 / VEML6031 / ICS-43434 | Supply ranges | see §5.4 | 3.25–3.35 V | match | SHT4x V1 (Oct 2020); BMP581 rev 1.13; VEML6031 Rev 1.4; DS-000069 v1.2 |

---

## 7. Bench checks for the two prototypes (multimeter only)

Each check names the material fault it catches before harm, and the action that follows.

**P0, unpowered (ohms or diode test, on the back pads)**

| Check | Expected | Fault it catches | Action if it fails |
|---|---|---|---|
| a. TP1–TP4 | ≈ 48 kΩ (UVLO ∥ OVLO dividers) | Short on VBUS: J1 bridge, or both caps of a series pair shorted | Do not plug in |
| b. TP32–TP4 | ≈ 20–25 kΩ one way; about 0.3 V diode reading red-on-GND (D5) | Short or reversed D5 on +5V | Do not plug in (a reversed D5 latches U15 off) |
| c. TP2–TP4 | **0.45–0.52 kΩ** (R3 + R4 = 503 Ω) | **R3 or R4 open or tombstoned**: an open R3 gives FB = 0 and puts up to 5 V on the 3.3 V domain. Below about 100 Ω means a short. | **Do not power.** Rework R3/R4. |
| d. Diode test TP2(+) → TP32(−), then reverse | 0.1–0.35 V forward; open in reverse | **D6 reversed**, which puts about 4.7 V on +3V3 | **Do not power.** Rotate D6. |
| e. TP31–TP2 | ≤ about 6 Ω | F1 missing or open | Panel boost will not run; refit |

**P1, first power** (supervised, USB-C 3 A, J6 empty)

| Check | Expected | Meaning or action |
|---|---|---|
| a. TP1 / TP32 | 4.75–5.25 V; TP32 within about 50 mV of TP1 | U15 on |
| b. TP38 | ≈ 0.41 × TP32 (2.0–2.1 V) | PG asserted |
| c. TP2 | 3.30–3.41 V | Above 3.45 V: unplug (divider or D6 fault) |
| d. TP33 | ≈ TP2 | Supervisor released. Near 0 V: U16 or SW1 fault. |
| e. TP34 | ≲ 0.05 V idle (about 0.27 V/A) | **Above 0.3 V with sensors and radar off: unplug** (partial short drawing more than 1 A) |
| f. TP3 | 0 V until the firmware enables the rail, then 3.25–3.35 V | Sensor rail control works |
| g. TP31 during a full refresh (BUSY high for about 3 s) | within about 0.1 V of TP2 | F1 not tripped |
| h. During a full refresh: TP17 (VSH1), TP19 (VSL), TP18 (VGH), TP20 (VGL), TP24 (VDD) | VSH1 positive and VSL negative (within ±17 V), VGH positive and VGL negative (within ±20 V), VDD 1.7–1.9 V | Boost, pump and core regulator work. Exact values follow GD's OTP; meter readings are averages. |
| i. TP28 with LD2412 fitted | 0 V off; ≈ TP32 on; TP34 rises by about 0.03 V | U13 works |

**P2, restart**

| Check | Expected | Action |
|---|---|---|
| a. Unplug and replug, or a short break | Log shows POWERON, not BROWNOUT | Confirms B-1; plan the firmware fix |
| b. SW1 | Clean reset | — |
| c. Hold SW2 and tap SW1 | esptool connects (download mode) | Straps correct |

---

## 8. What I could not check

- **No measurements.** The PFM ripple and its spectrum, load-step undershoot, dip hold-up and boost voltages are calculated or estimated only.
- **PMEG3020EP maker data** (leakage over temperature, VF). **SWPA4030S470MT maker data.** The LED forward voltage (Everlight 19-337), which bears on green and blue brightness at 3.35 V with 100 Ω.
- **The ESP-IDF brownout level for the ESP32-C6.** B-1 holds whatever its value, because CHIP_PU low always ends in a chip reset.
- **TPS25947 PG deglitch and ITIMER delay values** (garbled extraction). They do not change any conclusion: the trip current, not the delay, bounds the harm, and the dip analysis rests on capacitor hold-up.
- **Panel OTP voltages** (actual VGH, VSH and VCOM).
- **FPC length and fold radius** against the case. This is mechanical and outside the four functions.
- **Radar data path at runtime**: there is no UART driver.
- **Hi-Link abs max** for the UART pins and the 5 V input: not stated in either manual.
- **pcbnew scripting** was not used. Connectivity was established by kicad-cli DRC with schematic parity on a copy: 0 unconnected, 0 parity issues.
- **Thermal behaviour** inside the PETG case.

---

## 9. Sources (downloaded into `scratch/dl/<part>/`, part numbers and document names only)

**TI**
- https://www.ti.com/lit/ds/symlink/tps62932.pdf (SLUSEA4D)
- https://www.ti.com/lit/ds/symlink/tps25947.pdf (SLVSFC9C)
- https://www.ti.com/lit/ds/symlink/tlv803e.pdf (SLVSES2J)
- https://www.ti.com/lit/ds/symlink/tps25200.pdf (SLVSCJ0F)

**Espressif**
- https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf (v1.6)
- https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf (v1.4)

**Passives and discretes**
- Coilcraft XAL4000: https://www.coilcraft.com/getmedia/6adcb47d-8b55-416c-976e-1e22e0d2848c/xal4000.pdf (Document 806-1, revised 02/25/26)
- Vishay Si1308EDL: https://www.vishay.com/docs/63399/si1308edl.pdf
- onsemi MBR0530: https://www.onsemi.com/download/data-sheet/pdf/mbr0530t1-d.pdf
- Bourns MF-FSMF: https://www.bourns.com/docs/Product-Datasheets/mf-fsmf.pdf

**Regulator, controller and connectors**
- SG Micro SGM2210, LCSC-hosted copy: https://atta.szlcsc.com/upload/public/pdf/source/20220928/808BA7917380B7C92775D16A10930CC7.pdf (Rev A.1)
- Solomon Systech SSD1680 Rev 1.4, Newhaven-hosted: https://support.newhavendisplay.com/hc/en-us/article_attachments/41741529119127
- Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF: https://atta.szlcsc.com/upload/public/pdf/source/20220629/633C83565BE24A7B3CAFADDB9ED0C8B1.pdf (rev L)
- Alps SKRTLBE010: https://atta.szlcsc.com/upload/public/pdf/source/20181204/C127481_0A1C13674ACF7C9D02B0902B46D7B7B6.pdf

**Radar modules**
- Hi-Link LD2412 user manual V1.01: https://d.hlktech.net/download/HLK-LD2412/1/HLK-LD2412%20Human%20presence%20sensor%20module%20user%20manual%20V1.01%20(1).pdf
- LD2410S V1.2: https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf

**Sensors**
- Sensirion SCD4x v1.5, SparkFun-hosted: https://cdn.sparkfun.com/assets/9/7/5/7/0/Sensirion_SCD4x_Datasheet.pdf
- SGP41: https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf
- SHT4x, LCSC copy: https://atta.szlcsc.com/upload/public/pdf/source/20210720/C2848306_34971E33C77B50764797513792751601.pdf
- Bosch BMP581: https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf
- Vishay VEML6031: https://www.vishay.com/docs/80007/veml6031x00.pdf
- TDK ICS-43434 v1.2, SparkFun-hosted: https://cdn.sparkfun.com/assets/a/9/c/9/1/DS-000069-ICS-43434-v1.2.pdf

**Panel.** Good Display GDEY0213B74 specification 2021-03-17, supplied in `mechanical/`.

**Refused or failed**
- Nexperia PMEG3020EP (403, both URL forms)
- Sunlord SWPA4030S (LCSC returned HTML; e2e returned 403)
- Sensirion direct SHT4x and SCD4x URLs (404)
- TDK direct (503)
- Mouser (connection failed)

**Scratch work**
- Tools: `scratch/tools/` (render.py, crop.py, dl.sh, pageof.py, espage.py, fpcmp.py)
- Renders: `scratch/render/`
- DRC: `scratch/drc/drc.json`

The supplied files were not changed.
