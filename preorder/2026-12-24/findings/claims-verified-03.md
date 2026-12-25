# Blind review 64b0f412: ClimaSense rev 2.0 power paths (C033 to C048)

Reviewer: blind sub-agent. Date: 2026-12-24. Inputs: only this folder plus public maker documents.
Scratch, downloads and scripts: `scratch/` (`dl_*` downloads, `txt/` text extracts, `img/` page renders, `scripts/` calculations).

## 0. Inherited hints, inputs and isolation

- **Inherited hints:** the delegating message held no engineering content. The auto-loaded `CLAUDE.md` and `AGENTS.md` of the launching worktree hold process rules only. Nothing else was opened outside this folder.
- **Claims, not evidence:** `CONTEXT.md` and `order/ORDER.md` remarks. They were used only to learn the intended use: 2 prototypes, first supervised on the bench, multimeter only, owner hand-solders J6, and the supported supplies.
- **Inputs used:** `hardware/` (parts.csv, nets.csv, pads.txt, KiCad board via pcbnew scripts), `fab/` BOM and CPL, `firmware/`, `mechanical/GDEY0213B74` spec, `supplier-footprints/`.
- **Maker documents downloaded** (each in `scratch/dl_*`):

  | Part | Document |
  |---|---|
  | SGM2210 | Rev B.2, Oct 2025 |
  | TPS25200 | SLVSCJ0F |
  | TPS25947 | SLVSFC9C. Covers TPS259474L; the TPS259474L-only URL returned 404. |
  | TPS62932 | SLUSEA4D |
  | TLV803E | Downloaded; not needed for these questions |
  | SCD4x | Datasheet v1.7 |
  | SGP41 | Datasheet v1.0, and the SGP4x design guide |
  | SHT4x | v7.3 |
  | BMP581 | BST-BMP581-DS004-13 |
  | VEML6031X00 | Vishay doc 80007 |
  | ESP32-C6 | v1.6 |
  | ESP32-C6-WROOM-1 | v1.4 |
  | XAL4020 | Coilcraft doc 806 |
  | LD2412 | Manual V1.01 |
  | LD2410S | Hi-Link product page and user manual V1.2 |
  | Samsung MLCCs | DC-bias data from product.samsungsem.com |

- **Missing inputs and gaps:**
  1. ICS-43434 datasheet. TDK returned 503 and the LCSC copy 404. The mic current is taken as ≤ 1 mA, unverified.
  2. LD2410S manual: only a third-party mirror (elemon.com.ar), not Hi-Link-hosted.
  3. LD2412: neither a supply tolerance nor a maximum current is specified, only "capacity > 200 mA" and one measured trace.
  4. SCD41: the length of its current pulse is not specified.
  5. Sensor-internal input capacitance is unknown for all sensors.
  6. SGM2210: soft-start time, start-up overshoot and recovery overshoot from dropout are not specified.
  7. USB Type-C vRd voltage windows: recalled from the Type-C specification (Table 4-36). The specification was not downloaded.
  8. No measurement of any kind; CONTEXT says there is no oscilloscope.

## 1. Findings (priority A = hazard or failure, B = margin, yield or lifetime, C = quality)

No priority-A finding.

### F1 (B): a sustained short at either radar switch output is neither detected nor reported, and the LD2410S switch U14 is always on with the sensor rail

- **Anchor:**
  - U13 pad 3 (`unconnected-(U13-~{FAULT}-Pad3)`) and U14 pad 3 (`unconnected-(U14-~{FAULT}-Pad3)`) in `hardware/pads.txt`.
  - U14 pad 4 is on `/SENS_EN`, not on `/RADAR_EN`.
  - Shorts are likely at J6 pins 6–7 (GND / `/RADAR_5V`) and 8–9 (`/RADAR_3V3` / GND), which are adjacent pads.
  - The firmware has no radar driver; RADAR_EN is switched only in `main/main.cpp` around line 449.
- **Source and calculation:** TPS25200 SLVSCJ0F, equation 1 (IOS versus RILIM), OTSD1 135 °C in current limit, OTSD2 155 °C, and FAULT deglitch 8 ms.

  | Switch | Limit setting | IOS min / nom / max | Short at full input voltage dissipates |
  |---|---|---|---|
  | U13 | R28 330 kΩ | 238 / 293 / 353 mA | 1.2–1.8 W at 5 V |
  | U14 | R32 ∥ R33 = 248 kΩ | 328 / 390 / 458 mA | 1.1–1.5 W at 3.3 V |

  At θJA 66.5 °C/W either die thermally cycles between OTSD and recovery, indefinitely.
- **Classification:**
  - Cause: an assembly defect, most likely the owner's hand-soldered J6, or a damaged radar module (random part failure).
  - Effect: loss of function of one unit (no radar, plus about 1.5 W of local heat, and about 0.4 A of extra input). Contained.
  - It is not a fire hazard. The current limit and thermal shutdown are inside the IC and stay active on a short. The input stays far below U15's trip, so U15 never latches and the heat persists. Local board temperature near U13/U14 can rise by tens of kelvin. The board will not char, but the case near the radar header may soften during unattended use.
  - U14 starts dissipating as soon as the sensor rail first turns on (boot), not on a radar command.
- **Batch view (2 prototypes):**
  - Trigger: a solder bridge or swapped module at J6.
  - Why it could occur: the J6 joints are hand-soldered at 2.54 mm pitch, and both prototypes share the same process.
  - Evidence against: the joints are visible and easy to inspect.
  - Units exposed: both.
  - Recovery: practical (remove the bridge). The parts have internal protection and no damage is expected.
  - A safe bench test catches it in time if done first.
- **Smallest check:** before first power-up, measure the resistance from J6.7 and J6.8 to GND; it should read well above 1 kΩ. On the bench, after boot, measure J6.8 ≈ 3.3 V. After the radar-on command, measure J6.7 ≈ VBUS.
- **Correction for the next revision:**
  - Wire-OR both FAULT pins to a spare GPIO with a pull-up, and have the firmware turn off the rail on FAULT.
  - Either give U14 its own enable, or accept that it follows SENS_EN.
  - This keeps the maker's recommended circuit, which uses FAULT with a pull-up. FAULT is optional in TI's example, so its absence is not a datasheet violation.

### F2 (B): SCD41 pulse edges may exceed the SHT45's 20 V/ms supply slew limit at U5.3

- **Anchor:** U5 pin 3 (`+3V3_SENS`), 165 mΩ of trace from U3.5. U6 pins 7 and 19, the SCD41 load. No local series filter at U5.
- **Source:** SHT4x v7.3: "VDD slew rate ≤ 20 V/ms; faster changes may reset the sensor." SCD4x v1.7, Table 4: peak current 175 typ / 205 max mA at 3.3 V.
- **Calculation:**
  - A 205 mA edge on the effective rail capacitance (6.1 µF minimum to 13 µF maximum) gives an initial dV/dt of 16–34 V/ms, before the LDO loop responds.
  - The step amplitude is only about 20–40 mV: SGM2210 load-transient plot (1→300 mA on 2.2 µF ≈ 150 mV), scaled by capacitance and current.
  - The SCD41's current-edge rate is not published, so the real slew may be lower.
- **Classification:**
  - Failure in intended use, if it happens at all. It would cause a harmless loss of function (one lost SHT45 reading or a re-init) and is contained. It is a shared design property.
  - The firmware's health and retry logic in `sensor_task.cpp` already absorbs a reset.
- **Batch view:**
  - Trigger: each CO2 measurement, every 5 s.
  - Evidence against: small amplitude, far above the SHT45 POR range of 0.6–1.08 V.
  - Units exposed: both.
  - Recovery: automatic.
  - A bench test catches it: watch the SHT45 failure and retry counters for 1 h of periodic SCD41 measurement.
- **Correction only if the counters rise:** add 100 nF at U5. Sensirion's example shows 100 nF; check whether it is fitted. Or use an R-C (for example 10 Ω + 1 µF) on the SHT45 VDD in the next revision. Added protection is not justified without evidence.

### F3 (C): very low-value buck feedback divider

- **Anchor:** R3 470 Ω / R4 150 Ω, 0.1 %, U2 FB.
- **Source:** TPS62932 SLUSEA4D, Table 10-2 (example values 31.3 kΩ / 10 kΩ for 3.3 V). VFB 788–812 mV.
- **Effect:**
  - Vout is 3.307 V nominal, and the output setting is correct.
  - The divider wastes 5.3 mA (17.6 mW) continuously. This only matters for efficiency.
  - It is not a maker requirement; the table values are an example.
- **Correction (optional, next revision):** the 31.3 k / 10 k example, or a 10 k / 3.16 k scale with 0.1 % parts. Not needed for the prototypes.

### F4 (C): two power-switch enables share one net, so policy and hardware disagree

- **Anchor:** U14.4 and U3.3 are both on `/SENS_EN` (IO10).
- **Firmware:**
  - `permits_loads(..., radar)` in `components/board/include/board/source_current.h` lines 133–136 and the `no_radar` setting suggest the radar can be withheld.
  - For an LD2410S fitted on J6.8, it cannot be withheld independently of the sensors.
  - The current budget still fits every admitted class (see C048), so this is consistency only.
- **Correction:** document the behaviour, or give U14 its own enable in the next revision.

## 2. Answers per question

### C033: U3 ratings over all supply states

**Answer.** Yes. The U3 SGM2210-3.3 ratings cover every reachable supply state. Its input never exceeds VBUS, and U15's OVLO trips at about 6.2–6.6 V, far below the 20 V operating and 22 V absolute-maximum limits. Its dropout headroom holds whenever U15 conducts.

**Numbers and evidence**
- SGM2210 Rev B.2, p. 2–4:
  - VIN 2.5–20 V; absolute maximum IN and EN 22 V; OUT ≤ min(VIN + 5.5 V, 22 V).
  - Output accuracy ±1.5 % over 1–300 mA and temperature.
  - Dropout at 300 mA: 380 mV maximum hot; at 100 mA: 130 mV maximum hot.
  - Current limit 550 mA minimum (25 °C); thermal shutdown 155 °C; θJA 166.6 °C/W.
- Supply states:
  - **Normal:** +5V 4.3–5.25 V.
  - **Lowest operating:** U15 UVLO falling, VBUS 3.888–4.032 V, computed from R44 + R34 = 392 k over R35 150 k and the TPS25947 threshold 1.076–1.116 V (`scratch/scripts/calc.py`). With RON ≤ 45 mΩ and +5V wiring of ≈ 40 mΩ at ≤ 1.3 A, +5V ≥ 3.83 V. U3 needs 3.35 V + 0.38 V = 3.73 V worst at 300 mA, and about 3.6 V at the real peak of 216 mA.
  - **Overvoltage:** OVLO from R36 43 k / R37 10 k with 1.183–1.223 V gives 6.17–6.59 V. Beyond that U15 disconnects.
  - **Collapse:** see C039.
  - **EN:** driven by IO10 at 3.3 V maximum, rating 22 V.
- **Dissipation:**
  - Average ≈ (5.0 − 3.3) × ≈ 34 mA ≈ 57 mW: SCD41 18 mA average, SGP41 4.6 mA, pull-ups and others. That gives ≈ +9.5 K.
  - The 216 mA peak at 5.25 V gives 0.42 W only for the pulse length (< 1 s); the thermal time constant of SOT-23-5 is seconds.
  - Note: θJA is a JEDEC value; the actual copper is small, which is acceptable for pulsed load.

**Second method.** The pin-out was checked twice. pads.txt gives pin 1 +5V, 2 GND, 3 SENS_EN, 4 NC, 5 +3V3_SENS, which matches the SGM2210 SOT-23-5 pin table (p. 2). The pad geometry places pins 1–3 on one side (y = 27.105) and 4–5 on the other (y = 29.695), matching the package drawing.

**Unproven.** The current limit is specified only at 25 °C (550 mA minimum). The lot and date code of the fitted parts are not known.

### C034: peak simultaneous sensor-rail current

**Answer.** The peak is ≈ 216 mA when the SCD41 measurement pulse coincides with the SGP41 post-command peak and all other sensors. That is below U3's 300 mA rating and 550 mA minimum limit. The SHT45 heater is never used.

**Numbers and evidence**

| Load | Current | Source |
|---|---|---|
| SCD41 | 205 mA max peak (175 typ) | SCD4x v1.7, Table 4 |
| SGP41 | 4.6 mA max conditioning at 3.3 V, ×1.2 for 5 ms after a command = 5.5 mA | SGP41 v1.0, Table 2, p. 5 |
| SHT45 | 0.5 mA | SHT4x v7.3, Table 2 |
| BMP581 | 0.26 mA peak | BMP581 DS004-13 |
| VEML6031 | ≈ 0.5 mA | Vishay 80007 |
| ICS-43434 | ≈ 1 mA (assumed) | no datasheet |
| I2C pull-ups R12/R13 2.2 kΩ, both low | 3.0 mA | calculated |
| **Total** | **≈ 216 mA** | |

- **Duty and pulse length:**
  - SCD41 periodic mode: 18 mA maximum average over a 5 s period. If every pulse is at 205 mA, the on-time is ≤ 18/205 × 5 s ≈ 0.44 s per 5 s (≤ 9 % duty). Pulse length is not specified by Sensirion.
  - SGP41 heater: continuous while active; conditioning ≤ 10 s (firmware cutoff timer 9.5 s, `sgp41.h` line 45).
  - SHT45 heater: not used. The firmware sends only 0xFD, 0x89 and 0x94.

**Second method.** Average current check: SCD41 18 mA + SGP41 4.6 mA + others ≈ 3 mA ≈ 26 mA average. That is consistent with the energy implied by the pulse figure.

**Unproven.** The ICS-43434 current and the true SCD41 pulse length. Neither changes the conclusion: margin ≥ 84 mA to the rating.

### C035: effective capacitance at U3 input and output

**Answer.** Worst-case effective output capacitance ≈ 6.1 µF total (C4 alone ≈ 2.6 µF); maximum ≈ 13 µF. Both lie within the SGM2210's required 1.5–22 µF. Worst-case effective input capacitance at C3 alone is ≈ 2.6 µF, above the required ≥ 1 µF; C44 and C1 add to it.

**Numbers and evidence**
- **Requirement:** SGM2210 Rev B.2, application section: Cin effective ≥ 1 µF; Cout effective 1.5–22 µF. These are requirements, not examples.
- **DC bias** (Samsung product pages, `scratch/scripts/dcbias.py`):

  | Part | Location | 3.3 V | 5 V | 5.5 V |
  |---|---|---|---|---|
  | CL21A475KBQNNNE | C4, C9 | −16.1 % | −31.8 % | −36.1 % |
  | CL10A106MA8NRNC | C3 | −34.0 % | −52.8 % | −57.0 % |
  | CL05A105KA5NQNC | C12 | −27.1 % | −44.8 % | — |
  | CL21A226MAQNNNE | C1 | −32.3 % | −51.3 % | −55.5 % |

- **Output, minimum:** C4, C9: 4.7 µF × 0.9 (tolerance) × 0.839 (bias) × 0.85 (X5R at temperature) × 0.875 (ageing, 2.5 %/decade, assumed) ≈ 2.64 µF each. C12 ≈ 0.42 µF. Six 100 nF ≈ 0.4 µF. Total ≈ 6.1 µF.
  - C9 sits 50 mΩ away and its ESL is not negligible, but it is still "output capacitance" at the frequencies that matter for loop stability.
- **Output, maximum:** at +10 %, no ageing, 25 °C: ≈ 11.5–13.2 µF, plus the unknown sensor-internal capacitance. That is below 22 µF.
- **Input:** C3 10 µF × 0.9 × 0.43 (bias at 5.5 V) × 0.85 × 0.875 ≈ 2.6–2.8 µF. C44 4.7 µF (≈ 1.9 µF effective) is 39.5 mΩ away.

**Second method.** The DC-bias data are the maker's measured curves, not a generic rule. Locality was checked with the trace-resistance script (`netres.py`): C4 is 2.3 mΩ from U3.5.

**Unproven.** The ageing figure (Samsung does not publish one for these parts; 2.5 %/decade is the usual X5R value). Sensor-internal capacitance.

### C036: minimum and maximum sensor voltages and slew during CO2 pulses and release

**Answer.** During an SCD41 pulse every sensor stays between ≈ 3.19 V and ≈ 3.39 V. The lowest supply limit is 2.4 V (SCD41) and the lowest absolute maximum is 3.6 V (SGP41, VEML6031, SHT4x). Edge slew can reach 16–34 V/ms for ≈ 1–2 µs, which may exceed the SHT45's 20 V/ms limit (F2).

**Numbers and evidence**
- **Static:** U3 output 3.250–3.350 V (±1.5 %).
- **Transient amplitude:** ≈ 20–40 mV dip on the attack and a similar overshoot on release. This comes from the SGM2210 typical load-transient plot (1→300 mA on 2.2 µF ≈ 150 mV), scaled by 205/299 and 2.2/6.1–13 µF.
- **Trace drop at 205 mA from U3.5** (`scratch/scripts/netxfer.py`, ρ = 1.72e-8 Ωm, 35 µm; the model ignores T-junctions, so it errs high):

  | Pins | Drop |
  |---|---|
  | U6.19 (SCD41 VDDH), U7.5 (SGP41 VDDH), U12.6 (VEML6031) | 20.5 mV |
  | U6.7 (SCD41 VDD) | 15 mV |
  | U5.3 (SHT45), U8.10 (BMP581), U11.5 (ICS-43434) | 10.5 mV |

  Ground return is < 5 mV (pours on both layers, 171 GND vias; not modelled).
- **Per-sensor range** (minimum = 3.250 − 0.040 − drop − 0.005; maximum = 3.350 + 0.040):

  | Sensor | Pin | Range | Supply limit | Absolute maximum |
  |---|---|---|---|---|
  | SCD41 | U6.7 / U6.19 | 3.18–3.39 V | 2.4–5.5 V | — |
  | SGP41 | U7.5 VDDH | 3.18–3.39 V | 1.7–3.6 V | 3.6 V |
  | SGP41 | U7.1 VDD (via R14 4.7 Ω) | ≈ 3.18 V min | 1.7–3.6 V | 3.6 V |
  | VEML6031 | U12.6 | 3.18–3.39 V | 2.5–3.6 V | 3.6 V |
  | SHT45 | U5.3 | 3.19–3.39 V | 1.08–3.6 V | VDD + 0.3 V |
  | BMP581 | U8.10 | 3.19–3.39 V | 1.71–3.6 V | 4.3 V |
  | ICS-43434 | U11.5 | 3.19–3.39 V | unverified (no datasheet) | — |

  The SGP41 VDD pin has an R14 + C11 1 µF filter (τ = 4.7 µs) and draws < 1 mA, so it sees an additional < 5 mV.
- **Slew:** initial dV/dt = 0.205 A / 6.1–13 µF = 16–34 V/ms (before loop response). BMP581 and SCD41 publish no load-step slew limit. SHT4x: ≤ 20 V/ms (F2).

**Second method.** The trace drop was computed both by the nodal pcbnew script and by a hand width × length estimate on the dominant 0.3 mm segments; they agree within ≈ 20 %.

**Unproven.** The transient amplitude is scaled from a typical plot, not measured, and there is no oscilloscope. The SCD41 current edge rate is unknown. The ICS-43434 limits are unknown.

### C037: ripple at the SCD41 pins caused by other loads

**Answer.** Estimated ≤ 5 mVpp, well below the SCD41's 30 mVpp limit. Shared-trace coupling from the other sensors is < 1 mV. Disturbances from +5V (buck input ripple, Wi-Fi and radar steps) are attenuated by U3's PSRR and line rejection to ≈ 2–4 mV.

**Numbers and evidence**
- **SCD4x v1.7, Table 4:** supply ripple ≤ 30 mVpp. A dedicated LDO is recommended; U3 is one. This is a requirement.
- **Other sensors:** together ≤ 11 mA (C034), mostly DC. Over the ≤ 100 mΩ shared trace that is < 1.1 mV.
- **Buck input ripple on +5V:** ΔV ≈ I·D(1−D)/(f·C) = 0.6 A × 0.66 × 0.34 / (1.2 MHz × ≈ 10.7 µF effective C1) ≈ 10.5 mV, plus ESR. SGM2210 PSRR is 100 dB at 1 kHz, 82 dB at 10 kHz and ≈ 50–55 dB at 100 kHz (typical curve); at 1.2 MHz it is not given, assume ≥ 30 dB. That leaves < 0.4 mV.
- **Wi-Fi TX steps:** up to 382 mA on +3V3, about 0.3 A on +5V. Radar steps: about 140 mA (LD2412, Fig. 9).
  - +5V step = I × (cable + U15 RON + traces). An assumed 0.3–0.5 Ω round-trip cable gives ≈ 0.10–0.15 V.
  - SGM2210 line transient (typical, 1 V step → ≈ 15 mV) gives ≈ 1.5–2.3 mV at the output.
- **Total:** ≈ 2–4 mVpp (+ 1 mV shared trace).

**Second method.** None independent. The estimate is calculated only.

**Unproven.** The PSRR above 100 kHz, the cable resistance and the actual ripple. Measuring them needs an oscilloscope; cannot be shown without parts.

### C038: rail rise time, slew and charging current at turn-on and under load steps

**Answer.** At turn-on, +3V3_SENS rises in ≈ 0.15–0.25 ms (SGM2210 typical start-up plot), i.e. ≈ 13–22 V/ms. The charging current is ≈ 110–165 mA, below U3's 550 mA minimum current limit. This is inside the BMP581's 0.01–10 ms ramp window, just within or slightly above the SHT45's 20 V/ms, with no limit published for the SCD41. Load-step slew is covered in C036 and F2.

**Numbers and evidence**
- **Rise:** SGM2210 Rev B.2 typical start-up waveform (no soft-start time specified). Slew = 3.3 V / 0.15–0.25 ms = 13–22 V/ms. Charging current = C × dV/dt = 6.1–13 µF × 13–22 V/ms = 80–290 mA. With the 13 µF maximum and the fastest rise it would hit the limit, so the rise becomes current-limited.
- **Worst bound if current-limited at 550–900 mA:** 13 µF → ≥ 48 µs (≈ 69 V/ms); 6.1 µF → ≥ 22 µs. The BMP581 10–90 % ramp would still be ≥ ≈ 13 µs, above its 10 µs minimum. Its datasheet asks for a 10 Ω series resistor only below 10 µs.
- **SHT4x:** 20 V/ms is stated for any VDD change. A fast first power-up, which ends in POR anyway, is benign; the concern is during operation (F2).
- **SCD4x:** no ramp requirement; power-up time 30 ms maximum.
- **U15 at plug-in:** dVdt C43 10 nF → SR = 2000/C(pF) ≈ 0.2 V/ms (range ≈ 0.07–0.35 V/ms from IdVdt tolerance). Inrush into ≈ 20 µF on +5V ≈ 4 mA. The sensor rail is enabled later, by firmware, after qualify_power (`main/main.cpp` line 673).

**Second method.** The charge-current bound was computed from C × dV/dt, and the rise-time bound from the current-limit minimum. Both bracket the typical plot.

**Unproven.** Real rise time and overshoot on the fitted parts; there is no oscilloscope.

### C039: reverse voltage and current at U3 during input collapse

**Answer.** When VBUS collapses, U3's VOUT − VIN is at most ≈ 3.35 V. The SGM2210's reverse-current protection is specified as valid for VOUT − VIN ≤ 5 V (Rev B.2, p. 11), so the condition is permitted.

**Numbers and evidence**
- After U15 opens, +5V decays through the buck and loads. D6 (PMEG3020EP, anode +3V3, cathode +5V) holds +5V at least +3V3 − Vf while +3V3 is still up.
- U3's output is held only by its own capacitors (≈ 54 µJ at 13 µF) and is discharged by its loads.
- Worst case: +5V reaches 0 V while +3V3_SENS is still at 3.35 V, so VOUT − VIN = 3.35 V < 5 V.
- Reverse current is blocked by the internal protection. The output-capacitor energy is too small to harm the part.

**Second method.** Energy bound: ½CV² = ½ × 13 µF × 3.35² ≈ 73 µJ. Even with no protection this is harmless to an LDO body diode.

**Unproven.** Behaviour at VIN ≈ 0 V (below the UVLO of the protection circuit itself) is not characterised. The fitted lot and date code.

### C040: overshoot when recovering from dropout

**Answer.** Dropout can only occur after U15 has turned off for UVLO, so recovery is a fresh soft-started turn-on of U15 at ≈ 0.2 V/ms. A brief sag above UVLO keeps U3 in regulation (≥ 3.83 V on +5V versus ≤ 3.73 V needed), so the recovery is a line step (≈ 15–20 mV). An overshoot beyond the 3.6 V absolute maximum would need > 0.25 V; nothing supports that, but the SGM2210 does not specify it.

**Numbers and evidence**
- From C033: headroom holds above UVLO. U15 UVLO falling threshold is 3.888–4.032 V at VBUS.
- U15 restart slew is 0.07–0.35 V/ms (dVdt), far slower than U3's loop.
- Line transient: 1 V step → ≈ 15 mV (typical plot).

**Second method.** None. The analysis rests on the supply-state logic only.

**Unproven.** SGM2210 overshoot coming out of dropout. Cannot be shown without parts and an oscilloscope.

### C041: rail-off time and power-up wait for sensor reset

**Answer.** Yes. The rail is off for 1000 ms and discharges to < 0.1 V within ≈ 10 ms (SGM2210 active discharge 95 Ω). That is far below every POR threshold (SHT4x 0.6 V minimum). The 1000 ms power-up wait exceeds the longest sensor start-up (SCD41 30 ms).

**Numbers and evidence**
- **Firmware:**
  - `kRailOffMs = 1000` (`components/sensors/src/sensor_task.cpp` line 98) and `cycle_rail` (line 977).
  - `kPowerUpMs = 1000` (`components/sensors/include/sensors/devices.h` line 35), used in `switch_rail_on` (line 960) and `wait_for_power_up` (line 256).
  - A user rail-off/on via MQTT goes through the 1 s task tick (`vTaskDelayUntil(&last_wake, kTick)`, lines 1271 and 1280–1290). Off time is therefore ≈ 1 s.
- **Discharge:** RDIS 95 Ω (EN low, Rev B.2) × ≤ 13 µF gives τ ≈ 1.2 ms, < 0.1 V after ≈ 4.5τ ≈ 6 ms.
- **No back-feed:**
  - I2C bus closed before the rail is turned off (`switch_rail_off`, line 941).
  - Mic clocks stopped (`mic::before_rail_off`).
  - BMP581 SDO and CSB are tied to the rail itself, not to MCU pins.
  - The radar UART pins are MCU inputs.
- **Power-up times:** SCD41 30 ms; SHT4x 1 ms; SGP41 0.6 ms; BMP581 2 ms. All < 1000 ms.
- **Reset of the MCU:** board init drives SENS_EN low (`components/board/src/board.cpp` init), and R21 100 kΩ holds it low during reset. Off time is ≥ the qualify delay (≥ 200 ms) plus boot.

**Second method.** The R21 hold-off during reset was checked against the ESP32-C6 GPIO10 reset state: no pull, input (ESP32-C6 v1.6, Table 2-1).

**Unproven.** None material.

### C042: U13 limit range, off state, back-feed, and sustained short

**Answer.**
- **Limit:** R28 330 kΩ sets U13 to 238–353 mA. That covers the LD2412's "> 200 mA" requirement and its measured 192 mA maximum (manual V1.01, Fig. 9, p. 15).
- **Off state:** EN is held ≤ 0.21 V by R15 against leakage, below the 0.6 V off threshold.
- **Back-feed:** none. The UART pins are inputs, J6.4 (3V3) is unconnected, and reverse blocking applies when disabled.
- **Sustained short:** U13 cycles through thermal shutdown at ≈ 1.2–1.8 W. Nothing detects it because FAULT is unconnected (F1).

**Numbers and evidence**
- TPS25200 SLVSCJ0F, equation 1: IOS max = 96754/R^0.985 + 30; min = 97399/R^1.015 − 30, with R28 ±1 %.
- EN on ≥ 1.9 V, off ≤ 0.6 V; IEN ±2 µA.
- Reverse blocking when disabled (IREV 3–5 µA); RDCHG 480–625 Ω.
- OTSD1 135 °C (in current limit); OTSD2 155 °C.
- Pins: `/RADAR_5V` U13.1 → J6.7 (23 mΩ), EN U13.4 `/RADAR_EN` (IO3, R15 100 kΩ to GND).
- Firmware: RADAR_EN is driven only by `handle_rails_request` (`main/main.cpp` ≈ line 449). The radar must be admitted with `permits_loads(..., radar = true)`.
- J6 row order matches LD2412 manual V1.01, Fig. 6, p. 8, as a rotation (not a mirror), assuming the antenna faces the room.

**Second method.** None independent. The limit range comes from equation 1 alone; it was not cross-checked against the typical curve.

**Unproven.** LD2412 peak current at start-up and its voltage tolerance; Hi-Link publishes neither.

### C043: U14 at 3.3 V input, limit range, radar pin drop

**Answer.**
- **Input:** yes, the TPS25200 is specified for 2.5–6.5 V, so a 3.3 V input is covered.
- **Limit:** R32 ∥ R33 = 248 kΩ sets 328–458 mA.
- **Drop:** at the LD2410S's measured 118.5 mA maximum, the drop to J6.8 is ≈ 15 mV, so the radar sees ≥ 3.18 V. It requires 3.0–3.6 V.

**Numbers and evidence**
- TPS25200 SLVSCJ0F: recommended VIN 2.5–6.5 V; rDS(on) 90 mΩ maximum (2.5–5 V). The parallel ±1 % resistors give 245.6–250.6 kΩ.
- Drop: 118.5 mA × 90 mΩ = 10.7 mV, plus 33.8 mΩ of trace (U14.1 → J6.8) = 4 mV.
- LD2410S manual V1.2, p. 4: maximum 118.5 mA at 3.34 V. Hi-Link product page: input 3.0–3.6 V.
- The U14 input sits on +3V3, whose minimum is ≈ 3.20 V during coincident steps (C047). So J6.8 ≥ 3.18 V.

**Second method.** The trace resistance comes from the pcbnew script and is consistent with hand calculation.

**Unproven.** The LD2410S manual is from a third-party mirror.

### C044: enable pins against leakage and drive

**Answer.** Yes for all four enables.
- **Reset and boot:** the 100 kΩ pull-downs hold RADAR_EN and SENS_EN ≤ 0.21 V against ≤ 2.05 µA of leakage. That is below the off thresholds (SGM2210 0.4 V; TPS25200 0.6 V).
- **Driven high:** the ESP32 gives ≥ 2.64 V, above the on thresholds (1.3 V; 1.9 V).
- **BUCK_EN:** stays ≤ 1.0 V while U15 is unpowered, below the TPS62932's 1.1 V off threshold.

**Numbers and evidence**
- **Leakage:** ESP32-C6-WROOM-1 v1.4: IIL/IIH 50 nA. TPS25200: IEN ±2 µA. SGM2210: IEN 1 µA maximum. Worst ≈ 2.05 µA × 100 kΩ (R15, R21) = 0.21 V.
- **Reset state:** ESP32-C6 v1.6, Table 2-1, p. 16. GPIO3 is IE with no pull at reset. GPIO10 has no setting at reset and is IE with no pull after reset. Neither is pulled up, so nothing opposes the pull-downs.
- **Drive:** VOH ≥ 0.8 × VDD = 0.8 × 3.20 V = 2.56–2.64 V. Load: 3.3 V / 100 kΩ = 33 µA.
- **BUCK_EN:** PG (U15) via R40 47 kΩ to +5V and R41 33 kΩ to GND. PG released: 5 V × 33/80 = 2.06 V; at 3.9 V, 1.61 V. Both are above the TPS62932's 1.28 V maximum on threshold. TPS25947: PG ≤ 1.0 V while unpowered.

**Second method.** The thresholds were checked against the numbers in two independent datasheets (enable-side IC and MCU side).

**Unproven.** None material.

### C045: typical and worst-case USB input currents per radar option

**Answer.**

| Radar option | At 5 V: typical peak / bound | At 3.9 V: typical peak / bound |
|---|---|---|
| None | 0.49 / 0.70 A | 0.58 / 0.84 A |
| LD2412 | 0.68 / 1.06 A | 0.77 / 1.19 A |
| LD2410S | 0.58 / 1.06 A | 0.70 / 1.30 A |

Wi-Fi TX at peak power is included. BLE TX is not used: NimBLE is observer-only (`sdkconfig.defaults`).

**Numbers and evidence** (`scratch/scripts/budget.py`, η = 0.85 assumed for the buck)
- **ESP32-C6-WROOM-1 v1.4:** Wi-Fi TX peak 382 mA (802.11b, 20.5 dBm, typical); RX 78–82 mA; BLE TX 309 mA, not used. Bound: the maker's "supply ≥ 0.5 A" figure.
- **E-paper:** 3.5 mA typical (GDEY0213B74, p. 10). No maximum is given, so the bound is the F1 hold current of 0.1 A.
- **LED D1:** ≤ 20 mA.
- **Buck feedback divider (F3):** 5.3 mA.
- **Sensor rail:** 182 mA typical, 216 mA bound (C034).
- **LD2412:** 191.7 mA measured (Fig. 9); bound is the U13 maximum, 353 mA.
- **LD2410S:** 118.5 mA measured; bound is the U14 maximum, 458 mA.

**Second method.** The average current check (ESP32 average × duty) was not attempted; the bound uses fixed maxima, so it is conservative.

**Unproven.** The radars' real worst-case figures (only measured traces exist). Buck efficiency at low load.

### C046: currents in U15, U2 and L1 at the lowest input with everything on

**Answer.** At VBUS 3.9 V with Wi-Fi TX, display, CO2 and radar together:
- **U15:** ≤ 1.30 A (LD2410S) or ≤ 1.19 A (LD2412), against its 1.8 A minimum trip. Margin ≥ 0.50 A.
- **U2 output:** ≤ 1.08 A, against its 2 A rating.
- **L1 peak:** ≤ 1.30 A (≤ 1.18 A at 3.9 V), against 2.8 A minimum high-side limit and 7.1 A Isat.

**Numbers and evidence**
- TPS25947 SLVSFC9C: RILM 1.65 kΩ → ILIM 1.8 / 2.028 / 2.2 A (circuit-breaker trip). ITIMER open gives the minimum delay.
- TPS62932 SLUSEA4D: 2 A; IHS limit 2.8 A minimum; ILS 2.0 A minimum.
- XAL4020-222 (Coilcraft doc 806): Isat 7.1 A; Irms 6.7 A; DCR 38.7 mΩ maximum.
- L1 ripple: Vout(1 − D)/(L·f) = 3.307 × 0.15 / (2.2 µH × 1.2 MHz) ≈ 0.19 A at 3.9 V; 0.29 A at 5 V.
- Wi-Fi TX and radar pulse peaks are added as if simultaneous, which is worst case.

**Second method.** Two operating points (3.9 V and 5 V) were checked and both bounds are inside the trip with margin.

**Unproven.** Measured input current; a USB meter on the bench would give a cheap confirmation.

### C047: ESP32 and radar 3.3 V pin voltages during coincident load steps

**Answer.**
- **ESP32 module:** ≈ 3.20–3.40 V during coincident steps (Wi-Fi TX + LD2410S + display), within its 3.0–3.6 V range.
- **LD2410S at J6.8:** ≈ 3.18–3.40 V, within 3.0–3.6 V.

**Numbers and evidence**
- **Static:** VFB 788–812 mV with R3/R4 0.1 % → Vout 3.257–3.358 V.
- **Transient:** ≈ 15–40 mV for a 0.5 A step. This is from TPS62932 equation 21 with ≈ 19.5 µF worst effective COUT: C2 and C5 at 22 µF each, bias −32.3 % at 3.3 V, plus tolerance and temperature. That is above the 10 µF minimum effective in Table 10-2.
- **Trace drop:** L1.2 → U4.2 36.8 mΩ, L1.2 → U14.6 37.2 mΩ. At ≤ 1.1 A: ≤ 40 mV.
- **Result:** minimum ≈ 3.257 − 0.040 − 0.020 ≈ 3.20 V at the ESP32; ≈ 3.18 V at J6.8 after U14 (C043). Maximum ≈ 3.358 + 0.040 ≈ 3.40 V.

**Second method.** The capacitance check against the maker's minimum effective COUT table.

**Unproven.** Loop behaviour (Equation 21 is a first-order estimate). Cannot be measured without an oscilloscope.

### C048: worst-case current per admitted source class and the user override

**Answer.** Every class the firmware admits loads on has its worst-case current inside its guarantee. The exception is the user override "dedicated USB-A charger", which trusts the user. If the user enables it with a weaker supply, the outcome is a brownout followed by lockout, contained.

| Class | Firmware mode | Loads admitted | Bound | Guarantee |
|---|---|---|---|---|
| Type-C 3.0 A | TypeC | all | ≤ 1.30 A | 3 A ✓ |
| Type-C 1.5 A, no_radar | TypeC | sensors, display, Wi-Fi; RADAR_EN blocked; LD2410S still powered via SENS_EN (F4) | ≤ 0.84 A; 1.30 A with LD2410S | 1.5 A ✓ |
| Type-C 1.5 A, radar | SetupOnly | portal only, no rails | ≤ 0.6 A | 1.5 A ✓ |
| Default, dedicated setting, no host seen | DedicatedUsbA | all | ≤ 1.30 A | user-claimed 2 A ✓ |
| Default without setting, or host seen | Restricted | none (Wi-Fi not started) | ESP32 idle < 0.1 A | 0.5 A USB 2.0 ✓ |

**Numbers and evidence**
- `components/board/include/board/source_current.h` lines 78–136: power_mode, still_powered, permits_loads.
- `main/main.cpp` lines 530–580: qualify_power waits 5 s for a long-press cancel in dedicated mode, otherwise 200 ms, then admit_power. Restricted loops forever and never reaches Wi-Fi start (line 683) or the rail (line 673).
- Withdrawal leads to shed and restart (`board.cpp` lines 177–200); repeated brownout leads to Lockout (`on_withdrawal`).
- **CC classification:** the R26/R27 divider gives ≈ 0.5124 × V_CC. Class windows are None < 100 mV, Default 108–328, 1.5 A 338–621, 3.0 A 630–1078 mV. These map to the Type-C sink boundaries 0.66 V and 1.23 V (Type-C vRd windows recalled, not downloaded). Misclassification needs > 15–27 mV of error versus the ESP32-C6's ±12 mV ADC specification (ATTEN1, v1.6).

**Second method.** The firmware policy table was cross-checked against the hardware enables: RADAR_EN gates only U13, and SENS_EN gates U3 and U14.

**Unproven.**
- The user override cannot be verified by hardware. A Default-class Type-C source (≤ 0.9 A) with the override set would brown out under full load. CONTEXT supports only dedicated USB-A chargers in this mode.
- The ADC error under Wi-Fi activity is not specified.

## 3. Checked and found right

- **U3:** pin-out and orientation (pads versus SGM2210 table); input and output capacitance within the maker's requirements; EN and RDIS behaviour.
- **SGP41:** VDD filter R14 4.7 Ω + C11 1 µF and VDDH C12 1 µF match SGP41 v1.0, Fig. 6 (recommended circuit).
- **J6:** pin-out versus the LD2412 manual photo; no mirror.
- **U15:** UVLO, OVLO, PG and dVdt values computed and consistent. U15 trip margin ≥ 0.5 A.
- **U2 and L1:** buck output setpoint 3.307 V; inductor and COUT meet Table 10-2; L1 Isat margin large.
- **Pull-downs:** R15 and R21 hold the enables off through reset.
- **Firmware timing:** rail-off and power-up waits are long enough. The SHT45 heater is unused. The SGP41 heater has a cutoff ISR.
- **Connectivity:** KiCad reports 0 unconnected items (`scratch/scripts/conn.py`).

## 4. Could not be checked

- ICS-43434 supply limits and current (no datasheet).
- Measured ripple, transients, overshoot and rise time; there is no oscilloscope.
- SCD41 pulse length and current edge rate.
- LD2412 supply tolerance and start-up peak.
- Sensor-internal capacitance.
- SGM2210 start-up and dropout-recovery overshoot.
- Thermal behaviour of U13 and U14 in a sustained short, and of the case.

## 5. Summary table

| ID | Answer | Evidence class | Second method |
|---|---|---|---|
| C033 | U3 ratings sufficient in all supply states | read + calculated | yes |
| C034 | ≈ 216 mA peak, ≤ 9 % CO2 duty | read + calculated | yes |
| C035 | Cout 6.1–13 µF, Cin ≥ 2.6 µF; within spec | read + calculated | yes |
| C036 | 3.18–3.39 V; slew may reach 34 V/ms (F2) | calculated | yes |
| C037 | ≈ 2–5 mVpp versus 30 mVpp | calculated; cannot be shown without parts | no |
| C038 | ≈ 0.15–0.25 ms rise, 80–290 mA; within limits | read + calculated | yes |
| C039 | ≤ 3.35 V reverse, permitted (≤ 5 V) | read + calculated | yes |
| C040 | No credible overshoot; unspecified | cannot be shown without parts | no |
| C041 | 1 s off and 1 s wait are sufficient | read + calculated | yes |
| C042 | 238–353 mA; off and no back-feed; short undetected (F1) | read + calculated | no |
| C043 | 3.3 V covered; 328–458 mA; ≈ 15 mV drop | read + calculated | yes |
| C044 | All enables hold off and drive on | read + calculated | yes |
| C045 | 0.49–0.77 A typical, ≤ 1.30 A bound | read + calculated | no |
| C046 | ≤ 1.30 A versus 1.8 A trip; L1 ≤ 1.30 A | read + calculated | yes |
| C047 | ESP32 3.20–3.40 V; radar ≥ 3.18 V | calculated | yes |
| C048 | All admitted classes in guarantee; override trusts the user | read + calculated | yes |
