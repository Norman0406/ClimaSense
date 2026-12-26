# Blind review 00c3e243: C033–C048 (power rails, sensor rail, radar switches, source classes)

ClimaSense rev 2.0, batch of 2 assembled prototypes. Reviewer worked only from this folder and
primary sources downloaded into `scratch/`. No supplied file was changed. Nothing was committed.

## 0. Inherited hints and inputs

**Inherited hints.** The session auto-loaded `AGENTS.md`/`CLAUDE.md` from the launching worktree. They hold process rules only
(language, isolation, download rules). They give no engineering facts or earlier conclusions. The calling agent's message
named this brief and gave no technical content. No project guide, repository history, sibling folder or earlier
report was opened. Code comments, CONTEXT.md and order notes are treated as claims.

**Inputs used:** BRIEF.md, CONTEXT.md, ORDER.md and the order-notes PDF, `hardware/` (parts.csv, nets.csv, pads.txt,
schematic.pdf, board file via pcbnew), `mechanical/` (DIMENSIONS.md, panel spec PDF), `supplier-footprints/C5151474.json`,
and `firmware/` (board, sensors, main, source_current, sdkconfig.defaults).

**Primary sources downloaded** (one folder each under `scratch/`):

| Part | Document |
|---|---|
| SGM2210 | Rev B.2, Oct 2025 |
| SCD4x | Datasheet v1.7 Apr 2025; design-in guide v1.1; Operation Guide D1 v1 |
| SHT4x | v7.3, Jun 2026 |
| SGP41 | v1.0, Dec 2021 |
| BMP581 | BST-BMP581-DS004-13 |
| VEML6031X00 | Vishay 80007 |
| TPS25200 | SLVSCJ0F, Jul 2025 |
| TPS25947/TPS259474L | SLVSFC9C, May 2026 |
| TPS62932 | SLUSEA4D, Aug 2022 |
| TLV803E | SLVSES2J, May 2021 |
| ESP32-C6-WROOM-1 | Datasheet v1.4; ESP32-C6 chip datasheet v1.6 |
| LD2410S | User manual V1.2. The Hi-Link page did not serve it; a distributor mirror was used. |
| Samsung MLCC | Product pages with DC-bias and temperature curves for CL21A475KBQNNNE, CL05A105KA5NQNC, CL05B104KO5NNNC, CL10A106MA8NRNC and CL21A226MAQNNNE |

**Missing inputs (gaps):**
- **ICS-43434 datasheet.** TDK returned HTTP 503 twice.
- **LD2412.** No Hi-Link document was found. Only a secondary wiki was available ("3.3 V or 5 V, capacity >200 mA, ~90 mA typ"); manuals.plus refused (403).
- **LD2410S peak current.** The maker does not specify it.
- **SCD41 pulse width and current edge rate.** Not specified.
- **VEML6031.** No supply ramp limit and no maximum active current.
- **SGM2210.** No ILIMIT over temperature and no identification of silicon or lot revision.
- **Coilcraft XAL4020-222 saturation current.** Not fetched.
- **MLCC ageing rate.** Not given by Samsung; −10 % was assumed.
- **GDEY0213B74 panel.** Peak current not given.

**Method.**
- Copper resistances were extracted from the board with KiCad 10 pcbnew scripts (`scratch/scripts/rnet*.py`, 35 µm, ρ 1.72e-5 Ω·mm) and checked by hand on two nets.
- The other numbers come from `scratch/scripts/calc.py` and `calc2.py`.
- Nothing was measured on hardware.

## 1. Answers

### C033 – U3 SGM2210 ratings over all supply states
**Answer.** Yes. The input range, output current, dropout, EN thresholds and thermal limits all hold for every supply state the eFuse admits. The thinnest margin is dropout at the lowest +5V: 0.29 V.

**Evidence:**
- **Input range.** +5V is held by U15 between UVLO falling and OVLO.
  - UVLO falling is 3.90–4.03 V. R44+R34 = 392k, R35 = 150k, threshold 1.09–1.116 V.
  - OVLO is 6.27–6.48 V. R36 43k, R37 10k, threshold 1.183–1.223 V (SLVSFC9C).
  - SGM2210 operates from 2.5 to 20 V; IN abs max is 22 V (Rev B.2 p.2–3). ✓
- **Output current.** The worst load is 217 mA (C034), against 300 mA rated and ILIMIT 550 mA minimum at 25 °C. ✓
- **Dropout.**
  - Full-range maximum: 130 mV at 100 mA and 380 mV at 300 mA. Interpolated, that gives 261 mV at 205 mA.
  - The input must therefore be ≥ 3.35 + 0.26 = 3.61 V.
  - The lowest +5V while loads run is 3.90 V. Below that, PG pulls BUCK_EN low, the ESP stops and U15 turns off. Margin 0.29 V. ✓
- **EN thresholds.**
  - VIL 0.4 V, VIH 1.3 V.
  - Driven high, IO10 gives ≥ 0.8 × VDD = 2.58 V. ✓
  - Held low by R21 100k, IEN ≤ 1 µA gives ≤ 0.1 V. ✓
- **Thermal.** θJA = 166.6 °C/W.
  - Average load about 30 mA at 5.0–5.5 V: 52–68 mW, a rise of 9–11 °C.
  - At the 217 mA peak:

    | Input | Dissipation | Rise |
    |---|---|---|
    | 5.0 V | 0.38 W | 63 °C |
    | 5.5 V | 0.49 W | 81 °C |
    | 6.4 V | 0.68 W | 114 °C |

  - A sustained peak at 6.4 V and 40 °C ambient would reach about 154 °C, at the 155 °C shutdown threshold. That is not reachable: the SCD41 peak is a short pulse (low-power mode averages 3.5 mA), and a SOT-23 needs seconds to heat. ✓

**Second method.** Dropout was cross-read from the typical dropout-versus-current curve (about 0.2 V at 200 mA) and agrees.

**Unproven:**
- ILIMIT and dropout over temperature for this lot; θJA on this board.
- Thermal shutdown during an output short. Contained.

### C034 – Peak simultaneous current on +3V3_SENS
**Answer.** About 217 mA worst-case. That is within U3's 300 mA rating (28 % margin) and its 550 mA minimum limit (61 %). The only heater the firmware can switch on is the SGP41 hotplate. It is cut off after 9.5 s, inside the maker's 10 s damage limit.

**Numbers (maker maximum figures):**

| Load | Current |
|---|---|
| SCD41 peak, maximum | 205 mA (v1.7, "sustained current" during a measurement) |
| SGP41 conditioning | 7.2 mA |
| SHT45 measuring | 0.5 mA |
| BMP581 peak | 0.26 mA |
| VEML6031, typical (no maximum found) | 0.28 mA |
| ICS-43434 allowance | 1 mA (gap) |
| I2C pull-ups R12/R13 2.2k, both lines low | 3.0 mA |
| **Total** | **217 mA** |

**Heater duty:**
- **SGP41** conditioning runs 9.0 s (`sensors/sgp41.h:44`). A hardware-timer cutoff at 9.5 s (`sgp41.h:45`, `board.cpp:388` `heater_cutoff_isr`) drops SENS_EN and RADAR_EN. SGP41 v1.0 says "10 s must not be exceeded to avoid damage", so the margin is 0.5 s. After conditioning the hotplate runs continuously during measure_raw, at 4.8 mA maximum.
- **SHT45.** The firmware sends only 0xFD, 0x89 and 0x94, so the heater (100 mA maximum at 200 mW) cannot be reached. A future firmware that uses it would add about 100 mA, for a total of about 317 mA. That is above the 300 mA rating but below ILIMIT. Note it for later firmware.

**Second method.** The average was checked: low-power mode gives 3.5 + 4.8 + about 2 ≈ 10 mA, so the peak dominates only briefly.

**Unproven:**
- SCD41 pulse duration and duty (not specified).
- ICS-43434 and VEML6031 maximum currents.

### C035 – Effective capacitance on U3 IN/OUT
**Answer.** The output has 7.1–13.2 µF effective, inside the 1.5–22 µF stable range. C4 next to U3 has at least 3.0 µF by itself. The input has at least 3.0 µF effective from C3 alone (≥ 1 µF required), plus C1 and C44 on +5V.

**Evidence:**
- **Requirements.** SGM2210 Rev B.2: C_IN effective ≥ 1 µF; C_OUT effective 1.5–22 µF.
- **Bias derating** (Samsung curves at 25 °C):
  - CL21A475KBQ (C4, C9): −16.1 % at 3.3 V.
  - CL05A105KA5 (C12): −27.1 %.
  - CL05B104KO5 (6 × 100 nF): −3.9 %.
  - CL10A106MA8 (C3): −52.8 % at 5 V, and −11.9 % at 85 °C.
- **Output minimum.** With −10 % tolerance (K), −5 % temperature and −10 % ageing (assumed), the total is 7.07 µF, of which C4 contributes 3.04 µF.
- **Output maximum.** Unbiased at +10 %, including C11 behind R14 4.7 Ω: 13.2 µF.
- **Input.** C3: 10 × 0.8 × 0.472 × 0.881 × 0.9 ≈ 3.0 µF. Copper from U3.1 to the +5V caps is 42 mΩ.

**Second method.** A capacitance-per-volume cross-check (0805 X5R 4.7 µF/50 V parts typically lose 15–20 % at 3.3 V) agrees.

**Unproven.** Ageing is assumed; Samsung gives no figure.

### C036 – Sensor voltages and slew during CO2 pulses
**Answer.**
- The voltages stay between about 3.17 V and 3.40 V at every sensor, inside all operating ranges and at least 0.2 V below the lowest absolute maximum (3.6 V).
- The slew rate at the SHT45 during an SCD41 current step cannot be bounded without parts. If the SCD41 current edge is faster than about 2.5 µs, the dip exceeds SHT4x's 20 V/ms limit and may reset the SHT45. The result is a lost reading, not damage (finding F3).

**Minimum voltage** (U6/U7, 205 mA pulse):

| Term | Value |
|---|---|
| U3 output minimum (3.3 V −1.5 %) | 3.25 V |
| Load regulation (≤ 0.003 %/mA × 205 mA) | −20 mV |
| Copper drop, U3.5 → U6.19 | −17.8 mV |
| GND rise at U6 | −5.7 mV |
| Transient (Rev B.2 load-step graph, about 0.1 div at 500 mV/div) | about −35 mV |
| **Result** | **≈ 3.17 V** |

Limits: SCD41 2.4 V, VEML 2.5 V, SGP41/BMP581 1.7 V, SHT45 1.08 V. ✓

**Maximum voltage.** 3.35 V + about 50 mV overshoot at release ≈ 3.40 V.
- SGP41 abs max 3.6 V, VEML6031 3.6 V, BMP581 4.3 V, SCD41 6.0 V. ✓
- SHT45 operating maximum 3.6 V. ✓

**Slew.**
- The step at U5 is about 14 mV DC plus the transient share, roughly 50 mV.
- SHT4x v7.3 allows ≤ 20 V/ms "between VDD,min and VDD,max".
- 50 mV at 20 V/ms corresponds to 2.5 µs.
- The SCD41 edge rate is not specified, so whether the limit is exceeded is unknown.

**Second method.** The copper drop was checked by hand: 46 mm × 0.4 mm ≈ 56 mΩ trunk, consistent with the pcbnew result.

**Unproven:**
- The real transient: the SGM2210 graph is typical, and the SCD41 edge is unknown.
- The SHT45 reset behaviour.

### C037 – Ripple from other loads at the SCD41 pins
**Answer.** About 1–3 mV p-p, far below the 30 mV limit.

**Contributions:**
- SGP41 7.2 mA step: U3 load regulation about 0.7 mV, plus shared copper and GND about 0.5 mV.
- Pull-ups, 3 mA at I2C rate: about 0.3 mV.
- +5V disturbances through U3 PSRR (100 dB at 1 kHz, 82 dB at 10 kHz, about 55 dB at 100 kHz, Rev B.2):
  - a 150 mV +5V step from a 0.5 A load step on a USB cable gives < 0.3 mV;
  - about 6 mV p-p of 1.2 MHz buck input ripple gives < 0.1 mV, even at 40 dB.
- U3 is never in dropout while loads run (C033), so the PSRR stays valid.

**Second method.** None (the estimate rests on PSRR and load-regulation figures).

**Unproven.** PSRR above 100 kHz, and the ICS-43434 clock-edge currents.

### C038 – Rail rise, slew and charging current
**Answer.**
- At turn-on, +3V3_SENS rises in about 0.1–0.2 ms. The 10–90 % time is never shorter than about 21 µs, even if U3 runs at its current limit.
- That meets BMP581's 0.01–10 ms ramp with a 2× margin on the fast side.
- The charging current is about 0.29 A, below ILIMIT (0.55 A minimum).
- The SHT45's 20 V/ms is exceeded at turn-on (22–128 V/ms). That is harmless: it only adds a reset during a power-up, and the firmware waits 1 s.

**Numbers.**
- Graph-based turn-on (Rev B.2 start-up plot, 2.2 µF, 300 mA): 0.15 ms.
- Charging current: 13.2 µF × 3.3 V / 0.15 ms ≈ 0.29 A.
- Bounding cases when current-limited:

  | Capacitance | Current | 10–90 % ramp | Slew |
  |---|---|---|---|
  | 7.1 µF | 0.9 A | 21 µs | 127 V/ms |
  | 7.1 µF | 0.55 A | 34 µs | 78 V/ms |
  | 13.2 µF | 0.55 A | 63 µs | 42 V/ms |

- For ramps under 10 µs, BMP581 DS004-13 requires a 10 Ω series resistor; this design never reaches that.
- Load steps: see C036.

**Second method.** Two methods: the graph-derived ramp and the current-limit bound.

**Unproven.** ICS-43434 and VEML6031 ramp limits (no data), and the start-up time across temperature.

### C039 – Input collapsing faster than the rail
**Answer.** U3 sees at most about 3.4 V of reverse voltage (OUT above IN). That is inside the maker's ≤ 5 V limit for reverse-current protection and inside the OUT abs max of VIN + 5.5 V. Reverse current is µA-level, typically 22 µA. Rev B.2 permits this, but the fitted part's revision cannot be identified.

**Evidence:**
- When VBUS drops, U15 blocks reverse current (VREVTH ≈ −29 mV).
- +5V then decays under the buck and radar loads (0.1–0.6 A on about 19 µF). +3V3_SENS decays slowly (mA on 7–13 µF).
- D6 PMEG3020EP (+3V3 → +5V) holds +5V near +3V3 − Vf until the buck stops.
- Worst case, with both collapsed to 0, VOUT − VIN ≈ 3.35 V.
- Rev B.2 p.11: protection works for VOUT − VIN ≤ 5 V; above that the device is damaged.

**Second method.** A bound: OUT can never exceed its own last value of 3.40 V, so VOUT − VIN ≤ 3.40 V whatever VIN does.

**Unproven:**
- Reverse current at VIN = 0 (only VIN = 15 V / VOUT = 20 V is specified).
- Earlier silicon: A.3 → A.4 changed the absolute maximum ratings, and no die revision is marked.
- **Side path.** While +3V3_SENS outlives +3V3, the I2C pull-ups can feed ≤ about 1.3 mA per line into the unpowered ESP's pin diodes for a few ms. No injection limit was found in the ESP32-C6 documents. Low risk, not a finding.

### C040 – Overshoot on recovery from dropout
**Answer.** No overshoot reaches any absolute maximum. U3 can only enter dropout below +5V ≈ 3.6 V, which is below U15's UVLO and PG cutoff. Recovery then comes through U15's dVdt soft start at 0.07–0.35 V/ms, so overshoot is negligible. The worst-case rail is ≈ 3.40 V, against 3.6 V.

**Evidence:**
- Dropout needs VIN < 3.61 V (C033).
- U15 UVLO falling is 3.90–4.03 V, and the PG divider drops BUCK_EN at the same level.
- A sag that stays above UVLO keeps +5V ≥ 3.9 V (reverse blocking holds the caps), so U3 never drops out.
- Start-up slew is set by R43/C43: SR = 2000 / 10000 pF = 0.2 V/ms typical, 0.073–0.346 V/ms over IdVdt.
- The SGM2210 line-transient graph shows tens of mV.

**Second method.** Dropout threshold compared against the UVLO window (two independent datasheets).

**Unproven.** Overshoot for a fast VBUS step while U15 is still on (OVLO edge); the typical graph only.

### C041 – Rail-off time and power-up wait
**Answer.** Yes for every sensor with data. The rail is off for 1 s and discharges to < 0.1 V in ≤ 4.4 ms. The 1 s wait is ≥ 33× the slowest specified power-up time (SCD41, 30 ms). The ICS-43434 cannot be shown, because its datasheet is missing.

**Evidence:**
- Off time: `sensor_task.cpp:98` kRailOffMs = 1000, and `board.cpp:336` waits 1000 ms + 1 tick before `set_sensor_rail(true)`.
- Power-up wait: `devices.h:35` kPowerUpMs = 1000, counted from `g_sensor_rail_on_since_us`.
- Discharge: RDIS 95 Ω × 7.1–13.2 µF gives τ = 0.67–1.25 ms, so < 0.1 V within 2.4–4.4 ms.
- Nothing holds the rail up: ESP I2C pins are inputs, internal pull-ups are off (`esp_i2c_bus.cpp:49`) and the microphone clocks are held low.
- Reset thresholds: the SHT4x VPOR (0.6–1.08 V) is reached.
- Power-up times: SCD41 30 ms, BMP581 2 ms, SHT4x 1 ms, SGP41 0.6 ms.

**Second method.** None.

**Unproven:**
- ICS-43434 and VEML6031 POR thresholds and start-up times.
- A minimum SCD41 off time, which is not specified.

### C042 – U13 current limit, off state, short behaviour
**Answer.**
- **Limit.** R28 330k ±1 % sets IOS to 238 / 293 / 353 mA (min / typ / max).
- **Off state.** EN low keeps U13 off. EN reaches ≤ 0.2 V against a 0.6 V off threshold, and the disabled switch blocks reverse current. The radar UART pins stay inputs, so there is no back-feed.
- **Sustained short** at J6.7:
  - U13 dissipates 1.6–1.9 W and cycles thermally at 135 °C. That is contained, not a hazard.
  - FAULT (pin 3) is not connected and the input eFuse does not trip, so nothing detects it (finding F1).
  - The same holds for U14 (C043).

**Evidence:**
- SLVSCJ0F equation 1 (R in kΩ): IOSmin = 97399/R^1.015 − 30, IOSmax = 96754/R^0.985 + 30. Spot-checked against the table at 150k (590/647/710): the equation gives 566/646/732 with ±1 % R, consistent.
- EN: VIL 0.6 V, VIH 1.9 V; IEN ±2 µA × R15 100k = 0.2 V.
- IREV ≤ 5 µA while disabled.
- J6.4 (LD2412 3V3) is not connected, and no radar UART driver exists (pins configured as inputs, `board.cpp:321`).
- Short: 5.5 V × 0.353 A = 1.94 W, θJA 66.5 °C/W → OTSD1 at 135 °C and OTSD2 at 155 °C, so the part cycles.
- The eFuse then carries ≤ 1.2 A, below its 1.78 A minimum trip, so it does not trip.
- J6 pin 6 (GND) sits next to pin 7 (5V) at 2.54 mm pitch, and J6 is hand-soldered. A solder bridge is therefore a foreseeable assembly defect.
- Exposure starts only when the radar is commanded on by MQTT (`main.cpp:~450`).

**Second method.** Dissipation was bounded two ways, by IOS × VIN and by θJA × ΔT to OTSD, and both give thermal cycling.

**Unproven.** The real temperature of U13 on this board, and its lifetime under thermal cycling (unattended use).

### C043 – U14 at 3.3 V, limit, drop
**Answer.** Yes. U14 is specified for 2.5–6.5 V (UVLO 2.35/2.45 V), so 3.3 V is inside the range, and rDS(on) is specified for VIN 2.5–5 V. R32 ∥ R33 = 248.1k sets IOS to 328 / 390 / 458 mA (assuming ±1 % on both resistors).

**Drop to J6.8:**
- Path: 99 mΩ (rDS(on) at 125 °C) + 33.6 mΩ (U14.1 → J6.8) + 37.1 mΩ (L1 → U14.6).
- At the LD2410S 0.6 mA maximum average: 0.1 mV.
- At an assumed 50 mA peak: 6.6 mV.
- At IOS minimum: 43 mV.

**Second method.** The trace resistance was checked by hand: 0.4 mm × 24.9 mm ≈ 30.6 mΩ + vias, against 33.6 mΩ extracted.

**Unproven.**
- The LD2410S peak current is not given by the maker.
- A short at J6.8–J6.9 (adjacent, hand-soldered) gives 1.3–1.6 W in U14 and up to 0.46 A extra on +3V3, which the buck tolerates. It is not detected (F1).
- The short-circuit response spike on +3V3 at the instant of a hot short, against the TLV803 2.94 V threshold, cannot be bounded without parts.

### C044 – Enable pins in reset and boot
**Answer.** Yes. In reset and boot every switch or regulator enable stays below its off threshold, and above its on threshold when driven.

**Evidence:**
- **GPIO state.** The ESP32-C6 chip datasheet v1.6 Table 2-1 lists GPIO3 and GPIO10 without pulls at reset, so R15 and R21 (100k) set the level.
- **Off, worst leakage:**
  - TPS25200: 2 µA × 100k = 0.2 V < 0.6 V.
  - SGM2210: 1 µA × 100k = 0.1 V < 0.4 V.
  - ESP pin leakage, 50 nA: adds 5 mV.
- **On, driven high:** VOH ≥ 0.8 × 3.21 V = 2.57 V, above 1.9 V (TPS25200) and 1.3 V (SGM2210).
- **Firmware.** `prepare_rev2_pins` drives both enables low early. `heater_cutoff_isr` keeps them low under LP hold across a software reset.
- **Analog enables:**
  - U2 BUCK_EN, high: 5 V × 33/80 = 2.06 V, and at least 1.76 V at the lowest PG-high input of 4.27 V. Threshold is 1.28 V maximum. ✓ (PG is open-drain low when off.)
  - U15 EN/UVLO: C033.
  - U16 TLV803EA30: open-drain, VIT− 2.94–3.06 V, 200 ms delay.

**Second method.** The off margins were derived from datasheet leakage and checked against the ESP pin leakage separately.

**Unproven.** Glitches during the ROM boot are not documented beyond Table 2-1.

### C045 – USB input current by radar option
**Answer.**

| Option | Typical at 5 V | Worst at 5 V | Worst at 3.9 V |
|---|---|---|---|
| No radar | ≈ 0.10 A | 0.62 A (ESP 382 mA peak) to 0.71 A (0.5 A ESP supply bound) | 0.85 A |
| LD2412 | ≈ 0.19 A | 0.82–0.91 A (200 mA planning); bounded by U13 IOSmax at 1.06 A | 1.05–1.20 A |
| LD2410S | ≈ 0.10 A | same as no radar, +1 mA | same as no radar, +1 mA |

**Radio modes (WROOM-1 v1.4, 25 °C peaks):**
- 802.11b TX: 382 mA. The maker asks for a supply of ≥ 0.5 A, which is used as the bound.
- BLE TX: 309 mA, but the firmware uses only the NimBLE observer role.
- RX: 78 mA.
- There is no TX-power limit in `sdkconfig.defaults`.

**Other terms in the worst case:**
- Panel 100 mA allowance (F1 hold current; the maker gives 3.5 mA typical, no maximum).
- LED 19 mA, FB divider 6.7 mA, sensor rail 217 mA.
- Buck efficiency 85 % assumed.

**Second method.** None. The typical figures were checked against maker typical currents (ESP about 80 mA, SCD41 LP 3.2 mA, LD2412 90 mA secondary).

**Unproven:**
- LD2412 maker current (no official document); the panel peak.
- ESP current above 25 °C; the real buck efficiency.

### C046 – Coincident peak at the lowest input
**Answer.** At +5V = 3.9 V, the lowest level at which the buck still runs, with Wi-Fi TX, a full panel refresh, an SCD41 measurement and an LD2412 all at once:
- **eFuse current:** 1.05 A (radar at 200 mA), up to 1.20 A (radar at U13 IOSmax).
- **Margin to U15's minimum trip of 1.78 A:** 0.58–0.73 A (32–41 %).
- **Buck input:** 0.63 A.
- **Inductor peak:** 0.73 A at 3.9 V. The highest inductor peak occurs at the maximum input (6.4 V, larger ripple): ≤ 0.99 A, against the TPS62932 high-side limit of 2.8 A minimum.

**Evidence:**
- RILM 1.65k (+1 % tolerance) gives ILIM 1.78–2.20 A (SLVSFC9C, RILM = 3334/ILIM).
- IO2's internal pull-down in parallel raises the limit to 1.86 A minimum. The 100 µs pull-up phase of the ID read stays far below steady state (τ = 0.63 ms), so its effect is negligible.
- Inductor ripple: ΔI = (VIN − VOUT) × D / (L × f), with f = 1.0 MHz minimum.
- Adding a shorted LD2410S switch (F1) gives 1.31 A, a 0.47 A margin.

**Second method.** The eFuse current was computed two ways, by power balance and by summing currents per branch, and agrees within 2 %.

**Unproven:**
- **L1 XAL4020-222 saturation current** (not fetched). Its rated current is believed to be well above 1 A, but that is unverified.
- The effect of C49 on the trip timing (F2).

### C047 – Lowest and highest voltages at the ESP and the radar 3.3 V pin
**Answer.**
- **ESP (U4):** 3.21–3.46 V. That is above VDD minimum 3.0 V and the TLV803 reset of 2.94–3.06 V, and 0.14 V below the 3.6 V absolute maximum.
- **J6.8 (LD2410S):** 3.20–3.46 V, inside the 3.0–3.6 V range.

**Evidence:**
- **Buck output:** VFB 0.784–0.816 V × (1 + 383/120) gives 3.286–3.420 V (SLUSEA4D, full temperature).
- **Load-step droop:**
  - SLUSEA4D eq. 21, 0.5 A step: 10–42 mV with 30 µF effective.
  - Scaled to 20 µF minimum (2 × 22 µF, M ±20 %, −32 % bias): ≤ 63 mV.
  - Release overshoot: same magnitude, ≤ 42 mV typical.
- **Copper:** L1 → U4.2 33.5 mΩ × 0.4 A = 13 mV.
- **Radar pin:** additional U14 drop, ≤ 7 mV at 50 mA.

**Second method.** Two methods: the equation, and the TI design table (L 2.2 µH, COUT typical 30 µF, minimum 10 µF), which the design meets.

**Unproven.** The real loop response (no Bode or bench data), and the LD2410S peak current.

### C048 – Source classes and load admission
**Answer.** Yes for every advertised class. For the user-selected dedicated USB-A charger, the guarantee rests only on the user's claim (finding F6).

| Class (`source_current.h:78–135`) | Loads admitted | Worst current | Guarantee | Within? |
|---|---|---|---|---|
| USB-C 3 A (TypeC) | all + radar | ≤ 1.20 A | 3.0 A | ✓ |
| USB-C 1.5 A + no_radar (TypeC) | sensors; radar blocked; LD2410S still powered via SENS_EN (+1 mA) | ≤ 0.85 A | 1.5 A | ✓ |
| USB-C 1.5 A (SetupOnly) | ESP + portal only (`main.cpp:498`) | ≈ 0.6 A | 1.5 A | ✓ |
| Default USB with host seen, or not dedicated (Restricted) | none; loops before Wi-Fi start (`main.cpp:561`) | < 0.1 A | 0.5 A | ✓ |
| Default USB + dedicated override, no host seen (DedicatedUsbA) | all + radar | ≤ 1.20 A | only the user's claim of a 5 V / 2 A charger; the source advertises 0.5/0.9 A | user-dependent |

**Further points:**
- The CC thresholds match the USB Type-C vRd ranges halved by the R26/R27 divider.
- Sources are polled every 10 ms; on withdrawal the unit sheds loads and restarts.
- **Misuse.** On a charge-only cable to a PC or hub, the portal text itself admits the host may go undetected (`portal/src/page.cpp:401`). The result is port OCP or droop → brownout or reset loop. That is a harmless loss of function, not a hazard.

**Second method.** Thresholds were checked against the Type-C specification ranges and against the firmware table separately.

**Unproven.** The behaviour of a specific dedicated charger.

## 2. Findings

No priority-A findings: no absolute maximum is exceeded, and no wrong pin, polarity or land was found within C033–C048.

**F1 – B. Radar switch output shorts are undetected and are a foreseeable hand-solder defect.**
- **Anchor:**
  - U13 pin 3 FAULT and U14 pin 3 FAULT are not connected.
  - J6.6 GND sits next to J6.7 RADAR_5V; J6.9 GND sits next to J6.8 RADAR_3V3 (2.54 mm pitch, hand-soldered).
- **Source:** SLVSCJ0F (thermal cycling at OTSD1 135 °C; FAULT has an 8 ms deglitch); calculation C042/C043.
- **Effect:**
  - A sustained short puts 1.6–1.9 W into U13, or 1.3–1.6 W into U14, with indefinite thermal cycling.
  - The eFuse does not trip and the firmware cannot see it. The U14 case is live whenever the sensor rail is on.
- **Class:** an assembly defect giving a contained loss of one unit. No hazard in supervised bench use; a lifetime concern for later unattended use.
- **Check:** after hand-soldering J6, measure J6.6–J6.7 and J6.8–J6.9 with an ohmmeter (expect > 1 kΩ) before first power. On the bench, read RADAR_3V3 with the DMM (≈ 3.3 V).
- **Correction for a later revision:** route FAULT to a GPIO, or use the planned IO2 current reading.

**F2 – B. A 100 nF capacitor sits on U15's ILM pin through 4.7 kΩ, against TI's "< 50 pF for stable operation".**
- **Anchor:** U15 ILM: R42 1.65k to GND, plus R22 4.7k to BOARD_ID/IO2 with C49 100 nF to GND.
- **Source:** SLVSFC9C §7.3.6 note (p.35) and the layout guidance (p.43); calculation in `calc2.py`.
- **Effect:**
  - Above about 300 Hz, ILM sees 1.22 kΩ instead of 1.65 kΩ. The short-term trip rises to 2.43–2.97 A for τ ≈ 0.63 ms, about the same as the ITIMER blanking of 0.54–1.06 ms, so a breaker trip is delayed by roughly 1 ms.
  - Loop stability is not proven, though the network is resistive at the pin.
  - IO2's state moves ILIM: pull-down +3 %; driven low → 2.43–2.97 A; driven high → 0.86 V on ILM, a trip and latch-off.
  - This is a design item shared by both units. Protection margin only; the USB source limits remain.
- **Check:** with a supervised bench load, step +5V from 0 to 2.5 A and confirm that U15 latches off and +5V shows no hiccup. A DMM can only read the steady state, so rely on the trip event.
- **Smallest correction:** fit C49 as DNP (IO2 still reads low on rev 2.0), or move it to the IO2 side behind a larger resistor.

**F3 – B (missing evidence). SHT45 may reset during SCD41 current steps (20 V/ms limit).**
- **Anchor:** +3V3_SENS at U5 VDD. The dip is about 50 mV when U6 draws 205 mA.
- **Source:** SHT4x v7.3 (supply slew ≤ 20 V/ms; "Faster slew rates may lead to a reset"); SCD4x v1.7 (peak 205 mA, no edge rate).
- **Effect:** a possible missing or NACKed reading. Harmless loss of function, shared across both units.
- **Check:** run the bench for several hours in Periodic mode and count SHT45 errors and soft-reset recoveries in the log.
- **Correction if seen:** an RC filter on U5 VDD (for example 10 Ω + 1 µF), or a retry policy.

**F4 – B. U13's current-limit margin against the LD2412 requirement is thin and rests on secondary data.**
- **Anchor:** R28 330k gives IOS of 238 mA minimum. The LD2412 needs "> 200 mA supply capacity" (secondary wiki only).
- **Source:** SLVSCJ0F eq. 1; openelab wiki.
- **Effect:** about 19 % margin. A higher LD2412 inrush or peak would fold back, and the radar would brown out (loss of function).
- **Check:** with the LD2412 fitted and active, measure RADAR_5V with the DMM (≥ 4.75 V expected) and confirm that radar frames arrive once a driver exists.
- **Correction:** R28 270k gives about 300 mA minimum.

**F5 – C. The LD2410S 3.3 V supply (U14 EN) follows SENS_EN, not RADAR_EN or the radar policy.**
- **Anchor:** U14 pin 4 EN on net SENS_EN; `set_radar_supply` / `radar_power_allowed` (`board.cpp:538`) gate only U13.
- **Effect:**
  - no_radar and MQTT radar-off do not remove LD2410S power (about 0.6 mA, negligible for any source class).
  - The radar power-cycles with every sensor-rail reset.
  - The F1 exposure follows the sensor rail.
- **Check:** decide whether this is intended, and document it. Otherwise move U14 EN to RADAR_EN in the next revision.

**F6 – C. The DedicatedUsbA override admits ≤ 1.2 A on a source that advertises only Default USB power.**
- **Anchor:** `source_current.h:96`, `main.cpp:530–577`.
- **Effect:** the guarantee is the user's claim. Misuse (PC port, charge-only cable) gives a harmless brownout or OCP.
- **Check:** keep the existing portal warning. Consider a later firmware that caps loads (no radar) in this mode until IO2 current reading exists.

**F7 – C. The FB divider R3/R4 (383 Ω / 120 Ω) draws 6.7 mA continuously.**
- **Anchor:** U2 FB.
- **Source:** SLUSEA4D (example 31.6k/10k). VOUT is still 3.286–3.420 V.
- **Effect:** about 22 mW of loss, and more no-load current on USB. It also gives D6 leakage a sink. Quality only.
- **Check:** none needed for the prototypes. Use about 10k/3.1k later if standby current matters.

**F8 – C. The board-ID read cannot detect an open R22.**
- **Anchor:** IO2 / C49. `board.cpp:37` kIdSettleUs = 100 µs; `board.cpp:247–283`.
- **Effect:** with 100 nF on IO2, the pull-up phase reaches only about 0.07 V in 100 µs whether or not R22 is fitted. Rev 2.0 always reads "low/low", so the ID gives no assembly check of that path.
- **Check:** for the prototypes, measure IO2 → GND (≈ 6.35 kΩ) with the DMM before power.

**Counts:** A 0, B 4 (F1–F4), C 4 (F5–F8).

## 3. Datasheet findings
- **Matches:**
  - SGM2210: input range, current, dropout, capacitance window and reverse-voltage limit.
  - TPS25200: works at a 3.3 V input; EN levels.
  - TPS62932: 2.2 µH / ≥ 10 µF table and duty-cycle extension.
  - TPS259474L: UVLO, OVLO and PG divider thresholds.
  - SCD41: VDD range and ripple limit.
  - BMP581: ramp window.
  - SGP41: 10 s conditioning limit, held by the 9.5 s hardware cutoff.
  - ESP32-C6: VDD window and no GPIO pulls at reset.
  - TLV803EA30: 3.0 V threshold and 200 ms delay, below the ESP minimum rail.
- **Gaps:**
  - SGM2210: no ILIMIT over temperature; no reverse current at VIN = 0; no die revision.
  - SCD41: no pulse width or edge rate.
  - VEML6031: no ramp limit or maximum current.
  - ICS-43434: datasheet not obtained.
  - LD2412: no maker document.
  - LD2410S: no peak current.
  - Panel: no peak current.
  - L1: Isat not fetched.
  - MLCC: no ageing data.
- **Deviations against maker guidance:**
  - TPS259474L ILM capacitance note (F2).
  - SHT4x slew limit not shown to be met (F3).
- **Rejected options:** none were offered as alternatives within this scope.

## 4. Checked and found right
- U3 EN pull-down and drive levels.
- U3 thermal state at average load.
- U3 capacitor windows, including bias.
- The 1 s rail-off and 1 s power-up waits.
- The SGP41 heater cutoff timing.
- The SHT45 heater cannot be reached by the current firmware.
- U13 and U14 off state and reverse blocking; no radar UART back-feed.
- The eFuse limit margin at the worst coincident load (≥ 32 %).
- Buck current limit and output window.
- The ESP rail stays above the reset threshold.
- CC thresholds against Type-C ranges.
- Restricted and SetupOnly modes stay within their classes.
- Rail copper drops (pcbnew extraction with hand checks).

## 5. Could not be checked
- ICS-43434 power-up, limits and current.
- LD2412 and LD2410S peak currents.
- SCD41 edge rate, and so the SHT45 reset (F3).
- Real transient responses: SGM2210 and TPS62932 are graph and equation only.
- L1 saturation.
- TPS25200 hot-short current spike on +3V3.
- U15 trip timing with C49 (F2).
- Thermal behaviour on this board.
- The fitted SGM2210 silicon revision.

## 6. Summary table

| ID | Answer (short) | Evidence class | Second method |
|---|---|---|---|
| C033 | Ratings sufficient; dropout margin 0.29 V | calculated (from read data) | yes |
| C034 | ≈ 217 mA peak; SGP41 heater cut at 9.5 s < 10 s; SHT45 heater unreachable | calculated | yes |
| C035 | OUT 7.1–13.2 µF (1.5–22 OK); IN ≥ 3.0 µF | calculated | yes |
| C036 | 3.17–3.40 V OK; SHT45 slew unproven (F3) | calculated / cannot be shown without parts | yes |
| C037 | ≈ 1–3 mV ≪ 30 mV | calculated | no |
| C038 | ≈ 0.15 ms ramp, ≥ 21 µs; 0.29 A < 0.55 A; BMP581 OK | calculated | yes |
| C039 | ≤ 3.4 V reverse, µA; permitted in Rev B.2; fitted revision unknown | read / calculated | yes |
| C040 | No overshoot; dropout only below UVLO | calculated | yes |
| C041 | Yes for all sensors with data; ICS-43434 unknown | read / calculated | no |
| C042 | 238–353 mA; off OK; short undetected (F1) | calculated | yes |
| C043 | Yes at 3.3 V; 328–458 mA; drop < 7 mV at 50 mA | calculated | yes |
| C044 | Off ≤ 0.2 V, on ≥ 2.57 V: OK | read / calculated | yes |
| C045 | Typical 0.10 / 0.19 / 0.10 A; worst 0.71 / 0.91–1.06 / 0.71 A at 5 V | calculated / cannot be shown without parts (LD2412) | no |
| C046 | ≤ 1.20 A at 3.9 V; ≥ 0.58 A (32 %) to the 1.78 A trip | calculated | yes |
| C047 | ESP 3.21–3.46 V; J6.8 3.20–3.46 V | calculated | yes |
| C048 | All classes OK; DedicatedUsbA relies on user claim (F6) | read / calculated | yes |
