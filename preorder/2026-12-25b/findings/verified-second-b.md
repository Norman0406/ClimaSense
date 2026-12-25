# Verification of findings F459, F471, F449, F517 (N1), with rows F402 and F446

Blind verification, 2026-12-25. Inputs: this folder only (`CONTEXT.md`, `hardware/`, `fab/`, `firmware/`) and public maker documents
downloaded into `scratch/dl_*` (one folder each). The supplied files were not changed. Calculations: `scratch/tools/calc.py`; page renders: `scratch/img/`.

## Inherited hints and missing inputs

- **Inherited hints.** The brief itself gives the other reviewers' findings, numbers and proposed fixes (R53 750 Ω, R42/R22 pairs,
  panic-handler wrap, 100 Ω + 2.2 µF at U5). I treated them as claims to test. The auto-loaded `AGENTS.md` and `CLAUDE.md` hold
  working rules only, no engineering content. I did not open the project guide, the parent folders or other reports.
- **Missing inputs (not defects).** No radar module datasheets (HLK-LD2412 and LD2410S currents). No TPS62932 efficiency curve, so I
  assumed 85 to 90 %. No USB Type-C or BC 1.2 text on how a source behaves when overloaded. JLCPCB/LCSC stock and basic/extended
  status of the proposed values were not checked. There is no measured board and no oscilloscope. The time the ESP-IDF 6.1.1 panic handler and
  flash core dump take on this module is unknown.

Documents used (all fetched with curl, default identification):

| Short name | Document | Revision checked |
|---|---|---|
| TPS25947 | TI SLVSFC9C | Oct 2020, revised May 2026 (matches the brief) |
| TLV803E | TI SLVSES2J | Aug 2018, revised May 2021 (matches) |
| SHT4x | Sensirion datasheet SHT4x | v7.3, June 2026 (matches) |
| SGP41 | Sensirion datasheet SGP41 | v1.0, Dec 2021 (matches) |
| SGM2210 | SG Micro, REV.B.2 (Oct 2025) and REV.A.1 copy | as in the brief |
| SCD4x | Sensirion datasheet SCD4x | v1.7, April 2025 (`.../48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf`) |
| TPS25200 | TI SLVSCJ0F | July 2025 (for the radar switch limits U13/U14) |
| ESP32-C6 | Espressif ESP32-C6 Series Datasheet | v1.6 |
| WROOM-1 | ESP32-C6-WROOM-1/1U Datasheet | v1.4 |
| HDG | ESP32-C6 Hardware Design Guidelines | "Release master" (fetched today) |

## Design inventory relevant to these findings (checked against `hardware/nets.csv` and `hardware/parts.csv`)

- **Input path.** J1 VBUS → U15 TPS259474LRPWR (circuit breaker, latch-off). UVLO divider R44 196k + R34 196k / R35 150k: VBUS rising
  4.27 to 4.42 V, falling 3.89 to 4.03 V (TPS25947 p. 9 thresholds). OVLO R36/R37 6.36 V. ITIMER C50 1 nF gives 0.60 to 0.97 ms of
  blanking. dVdt R43 + C43 10 nF. PG drives BUCK_EN (U2 TPS62932, 3V3 = 0.8 V × (1 + 383/120) = 3.32 to 3.39 V).
- **ILM / IO2.** `nets.csv:186-188`: U15 pin 9 ILM to R42 1.65k (to GND) and R22 4.7k. `nets.csv:63-66`: R22 to U4 pin 27 (IO2,
  BOARD_ID), C49 100 nF and TP34. ILM gain 182 µA/A (165 to 200), giving 0.300 V/A across R42. The limit is ILIM = 3334/RILM, so the trip
  level at ILM is about 0.607 V typical.
- **Reset.** `nets.csv:99-103, 251-253`: U4 EN (pin 3) has R6 10k to +3V3 and C48 10 nF to GND. R53 330 Ω runs from EN to /RESET.
  /RESET goes to U16 TLV803EA30 pin 2 (open drain, VIT− 3.08 V ±2 %) and to SW1 (to GND).
- **Sensor rail.** U3 SGM2210-3.3 runs from +5V, with EN = SENS_EN (IO10, pull-down R21 100k). +3V3_SENS feeds U5 SHT45, U6 SCD41, U7 SGP41
  (through R14 4.7 Ω), U8, U11 and U12. The capacitance on +3V3_SENS is C4 + C9 4.7 µF, C12 1 µF and 6 × 100 nF: 11.0 µF nominal, about 9 µF at 3.3 V.
- **Radar supplies.** U13 (5 V, R28 330k) and U14 (3.3 V, R32‖R33 = 248k). From the TPS25200 table (33k → 2.95 A, 150k → 0.65 A), the
  limits are about 0.29 A and 0.39 A typical. These cap the radar's draw, even in a fault.

---

## F459: SGP41 heater conditioning beyond 10 s after a crash

**Verdict: confirmed as a fault-path exposure. I rate it B, not A. The limit is met in intended operation, and the 10 s are passed only after a firmware crash in roughly the last second, if the panic handling outlasts the time left.**

1. **The sentence.** SGP41 v1.0, §3.1 Conditioning, p. 9: "It is recommended to execute the conditioning for 10 s, but 10 s must not be
   exceeded to avoid damage to the sensing material." It is quoted correctly and it is binding ("must not"). The stated reason is damage to the sensing
   material, so the loss is the sensor, not a hazard. The same page says conditioning continues across repeated
   `execute_conditioning` commands, so the NOx hotplate stays in conditioning until a measure or heater-off command arrives, or the power is removed.
2. **Does it apply?** Yes. Conditioning runs at every start of the sensor rail.
3. **Is it broken?**
   - Normal use: met. `firmware/components/sensors/include/sensors/sgp41.h:42-45` sets `kMeasureUs = 9'000'000` and
     `kCutoffUs = 9'500'000`. `sensor_task.cpp:575-578` starts the clock before the first conditioning command, so the real heater time is
     at most these values. The first `measure_raw` is written at about 9.0 s, which ends conditioning. The timer is stopped only after a
     successful first measurement (`sensor_task.cpp:638`). If the task hangs but interrupts still run, the IRAM ISR timer
     (`board.cpp:388` `heater_cutoff_isr`, sdkconfig `CONFIG_ESP_TIMER_SUPPORTS_ISR_DISPATCH_METHOD=y`) clears SENS_EN at 9.5 s.
     Margin: 1.0 s in normal use, 0.5 s on the cutoff.
   - Crash path: confirmed. The shutdown handlers (`sensor_task.cpp:1374`, `board.cpp:316`) run only on an ordered `esp_restart`, not in
     the panic path. `sdkconfig.defaults:33` `CONFIG_ESP_COREDUMP_ENABLE_TO_FLASH=y` writes to a 128 KB `coredump` partition
     (`partitions.csv`) while IO10 keeps its output state. During panic handling interrupts are off, so the 9.5 s timer cannot fire.
     After the panic, the system reset returns IO10 to an input and R21 (100k) pulls SENS_EN low, which switches U3 off. Exposure therefore
     equals the time of the crash plus the panic time. The limit is passed only if the crash happens after about 9.0 s minus the panic time,
     and before the measure command at about 9.0 s.
   - Not shown: the actual panic and core-dump duration. Flash erase plus write of tens of kB is typically a few hundred ms and can be
     longer, and console output over USB-Serial-JTAG adds time. A single exceedance is a fraction of a second over 10 s.
4. **Priority: B.** It is a lifetime/margin issue under a single firmware fault, and the effect is contained to one sensor in one unit. The
   board does not break the sentence in the use it is designed for. If the owner counts single-fault exposure of a "must not" as binding, it
   becomes A, but in either case the fix is firmware only.

- **Anchor.** `sgp41.h:42-45`; `sensor_task.cpp:528-560, 575-578, 638, 1374`; `board.cpp:316, 388-433`; `sdkconfig.defaults:33`;
  U4 pin 11 IO10 / net `/SENS_EN` (`nets.csv:258`), R21, U3 pin 3.
- **Smallest correction.** Call the existing IRAM-safe `board::heater_cutoff_isr()` at the start of the panic path. The author proposes
  `-Wl,--wrap=esp_panic_handler`; check that symbol on IDF 6.1.1 (`dependencies.lock:15`). The function already writes registers and sets
  the GPIO hold, and `board.cpp:330-337` already releases the hold at the next start. This keeps Sensirion's sequence and the 9.0 s
  conditioning. Alternatives are worse. Disabling the core dump loses the crash reason that `diagnostics.cpp:189-191` reads. Shortening conditioning
  moves further from Sensirion's recommended 10 s.
- **New risks of the change.** The wrapper must not touch flash or locks. `heater_cutoff_isr` meets that. Bench test: trigger a
  deliberate panic about 8.9 s into conditioning and check in the log that the rail was off (with the hold set) before the core dump.
- **Before the order: no.** The fix is firmware, loaded over USB. Do it before the first run with U7 fitted and powered.
- **Lost by finding out on the prototype?** Nothing for the hardware. At worst one SGP41 degrades if a crash hits the window during bench
  sessions, which is unlikely.

## F471: current into U16 /RESET when EN is discharged

**Verdict: confirmed. The literal ±5 mA maximum is passed at every reset assertion with EN high. The peak is 6.3 to 10.4 mA, not a flat 10.4 mA. Priority A by the rating rule. The effect is negligible, and the fix is one resistor value.**

1. **The sentence.** TLV803E SLVSES2J p. 6, §7.3 Recommended Operating Conditions: "I_RESET RESET pin and RESET pin current: 0 … ±5 mA"
   (render `scratch/img/tlv_p6.png`). The absolute maximum is "Output sink and source current −20 … 20 mA". The table gives no time or duty
   qualifier. p. 20, §9.2.1 asks that the "I_RESET/RESET spec of ±5 mA is not violated", and p. 21, §9.2.2 calls it the "I_RESET recommended limit".
   Section 9 opens with TI's note that the application text "is not part of the TI component specification", but the ±5 mA is in §7.3 itself.
   - **Pulses.** No TI table, note or timing figure exempts a µs pulse, and none treats one. TI's own typical curve, Fig. 7-11 (p. 12), plots VOL up to
     10 mA at VDD = 1.7 V (about 0.58 to 0.76 V, so R_on about 60 to 75 Ω). This is typical characterization, not permission. Fig. 9-2 note 2 (p. 21) shows TI expects /RESET
     to sit near VDD when the FET turns on, with only pin capacitance discharged.
2. **Does it apply?** Yes. U16 pin 2 (`nets.csv:253`) discharges C48 (10 nF, `parts.csv:44`) through R53 330 Ω (`parts.csv:103`) at each assertion
   while EN is high: every unplug and every brown-out. There is no discharge at power-up, because EN was never charged, and none from SW1, because U16 is off then.
3. **Is it broken? Own calculation.** I = V_EN/(R53 + R_on). Spec R_on ≤ 150 Ω follows from VOL ≤ 300 mV at 2 mA, VDD 3.3 V (p. 8).
   - Slow brown-out, EN tracking VDD at VIT− 3.02 to 3.14 V: 6.3 to 9.6 mA.
   - Fast dip, EN still at the rail maximum of 3.39 V, R53 −1 %, R_on 0: 10.4 mA, which is the author's figure.
   - τ = (R53 + R_on) × C48 = 3.3 to 4.8 µs, so the current is above 5 mA for about 1.7 to 2.4 µs.
   - Peak 1.3 to 2.1 times the 5 mA limit. Absolute maximum (20 mA) met by at least 1.9 times.
   - **Consequence.** Within the absolute maximum, TI's note (1) on p. 6 warns only about reliability under "extended periods". A 2 µs pulse at each
     power-down is not that. No hazard, no shared defect.
4. **Priority: A.** It is a specified maximum with no duration exemption, and the board passes it, so A even though the effect is very small.

- **Corrections compared** (`calc.py`):

| R53 | Peak, worst case (3.39 V, R −1 %, R_on 0) | EN low while U16 holds (3.39 V, R_on 150 Ω) | EN with SW1 pressed | EN 3.1 V → 0.825 V |
|---|---|---|---|---|
| 330 Ω (now) | 10.4 mA | 0.16 V | 0.11 V | 4.4 to 6.4 µs |
| 680 Ω | 5.04 mA (only this corner fails; 4.1 to 4.7 mA otherwise) | 0.26 V | 0.22 V | 9.0 to 11.0 µs |
| 698 Ω (E96) | 4.91 mA | 0.27 V | 0.23 V | 9.2 to 11.2 µs |
| 750 Ω | 4.57 mA | 0.29 V | 0.24 V | 9.9 to 11.9 µs |

   The limits it has to meet: ESP32-C6 VIL_nRST max is 0.25 × VDD = 0.825 V (ESP32-C6 datasheet v1.6, Table 5-4, p. 65), and tRST is at
   least 50 µs (Table 2-15). The extra 5 µs of delay sits behind TLV803E t_PD_HL (about 25 to 30 µs typical, Fig. 9-2) and is irrelevant.
   A button press lasts milliseconds.
- **A smaller C48 does not help.** The peak current is V_EN/(R53 + R_on) and does not depend on C48. A smaller C48 only shortens the pulse. Espressif's HDG (§1.3.3,
  p. 10) "advises" an RC of "usually" 10 kΩ / 1 µF and allows a supervisor instead. That is an example, not a requirement. With U16 fitted, 10 nF is
  reasonable, and a larger C48 would lengthen the pulse.
- **Smallest remedy over all tolerances.** R53 = 698 Ω (E96) or 750 Ω (E24), 0402, same pads. 680 Ω relies on an unspecified R_on
  minimum. The function is kept: reset level, button and timing all have wide margin. **New risks:** R53 now shares a BOM line with R9/R51/R52
  (`fab/climasense-2.0-bom.csv:26`), so it needs its own line and LCSC part (stock and basic/extended status unchecked). Update the schematic, BOM and CPL together.
- **Before the order: yes.** It is a specified maximum, and the change is one value with no copper or stencil change.
- **Detectable on a prototype in time?** No. It is a µs event and there is no oscilloscope. Nothing would be lost functionally if it were left, but
  the deviation cannot be removed afterwards without 0402 rework on both units.

## F449: supply slew rate at U5 SHT45

**Verdict: rejected as a breach in operation. At switch-on it is uncertain whether the row applies and whether the rate is exceeded, and either way it is harmless. Priority C.**

1. **The sentence.** SHT4x v7.3 p. 9, Table 4: "Slew rate of the supply voltage, V_DD,slew, max 20 V/ms. Voltage changes on the supply between
   V_DD,min and V_DD,max. Faster slow [sic] rates may lead to a reset" (render `scratch/img/sht_p9.png`). The quote is correct. It is a specified
   maximum, but its stated consequence is functional (a reset), not damage.
2. **Does it cover switch-on from zero?** I read it as not covering it. The comment covers changes while V_DD is within 1.08 to 3.6 V. Power-up is handled by separate rows
   on the same page: V_POR 0.6 to 1.08 V "Power-up/down, static power supply", and t_PU 0.3 to 1 ms "after hard reset, V_DD ≥ V_POR".
   During the ramp the sensor is in its power-on reset anyway, so a "reset" there changes nothing. The firmware waits `kPowerUpMs = 1000` ms
   (`devices.h:35`, used at `sensor_task.cpp:960` and `:1225`) before the first command. Even on the strict reading, the stated effect cannot appear.
3. **Is it broken?**
   - **Switch-on: not shown.** The SGM2210 REV.B.2 p. 6 curve "Start-Up with Enable" is at 1 ms/div, with C_OUT 2.2 µF and 300 mA load. My crop at
     600 dpi (`scratch/img/sgmB_startup.png`) gives about 146 px per ms with a trace about 5 px wide (about 34 µs). A reading of "1.14 to 1.60 V in
     15.6 µs" is below what the plot can resolve. I read a 10 to 90 % rise of about 0.12 to 0.2 ms, which is 13 to 22 V/ms average. The steepest part
     cannot be fixed better than about 15 to 40 V/ms. The 300 mA plus 2.2 µF case would rise in about 30 µs if only the current limit (550 mA min, p. 5)
     set the ramp. The observed rise is slower, so the ramp is set internally and should be similar with about 9 µF here (needs about 0.2 A, below the limit).
     "About 30 V/ms ± 15 %" is not supported. "Around the limit, typical data only" is the honest reading.
   - **CO2 step: no breach shown.** SCD4x v1.7 Table 4 (p. 4) gives a peak current of 175/205 mA at 3.3 V. Section 2.3 (p. 5) says
     "higher transient currents (on the timescale of microseconds) may be observed. These transient currents can be neglected in typical
     design-in scenarios due to … the load regulation characteristics of the supply." That supports fast edges but also says they are negligible.
     0.205 A / 9 to 11 µF = 18.6 to 22.8 V/ms is only the initial slope of an ideal step before U3 reacts. The SGM2210 load-step plot
     (p. 7, 1 → 300 mA, 2.2 µF) shows a dip of roughly 0.1 V lasting microseconds, so with about 9 µF here it would be about 30 mV. A 30 mV dip lasting
     about 1 µs is a change between V_DD,min and V_DD,max only in the most literal sense.
4. **Priority: C.** Nothing is shown broken in operation, the switch-on case is outside the row on my reading, and the stated consequence is a lost reading.

- **Anchor.** U5 pin 3 VDD on `+3V3_SENS` (`nets.csv:41`), U3 pin 5 (`nets.csv:40`), TP3 (`nets.csv:37`), C8 at U5, C4/C9 (`parts.csv:5, 9, 10`).
- **Proposed remedy rejected.** A 100 Ω series resistor with C8 = 2.2 µF needs a new part and copper, and it rules out the SHT45 heater (60 to 100 mA ×
  100 Ω), which the firmware does not use today. It fixes no shown fault, and a copper change brings new failure risk.
- **Safe check instead.** No oscilloscope is available, so log SHT45 NACKs and CRC errors against SCD41 measurement times over a day of bench running. A
  sensor reset shows up as a NACK on the read. This is reversible, needs no change and detects the only stated consequence.
- **Before the order: no.**
- **Lost by finding out on the prototype?** Nothing.

## F517 (N1): U15 current limit above the rating of two supported sources

**Verdict: confirmed as a literal deviation (2 A charger and 1.5 A source). Not confirmed as an A: the sentence sits in a section TI excludes from the component specification, and TI's own reference design departs from it by the same margin as the 2 A case. Priority B.**

1. **The sentence.** TPS25947 SLVSFC9C §8.3 Power Supply Recommendations, p. 60: "The power supply must be rated higher than the set current
   limit to avoid voltage droops during overcurrent and short-circuit conditions." The quote is correct.
   - Context: §8 opens on p. 42 with "Information in the following applications sections is not part of the TI component specification".
     §8.3 falls under it in this template.
   - TI's own §8.2 example on pp. 42 to 45 (TPS259474L, the same variant) gives the slot capacity as "up to 6A", sets ILIM to 6 A, and picks RILM 549 Ω.
     By the p. 9 table that is 5.40/6.07/6.60 A: typical 1 % and maximum 10 % above the source. The same paragraph uses "TI recommends"
     for the bypass capacitor, so "must" is stronger wording. But the reason TI gives is source droop, not device stress. I count it as maker guidance with a stated purpose, not a specified limit.
2. **Does it apply?** It applies to the supported 5 V / 2 A USB-A charger and the 1.5 A USB-C source (`CONTEXT.md:31-32`), and only during an overload between the source's
   capability and U15's limit, or a short. U15's limit with R42 1.65 kΩ (`parts.csv:95`) is 1.800/2.028/2.200 A (p. 9).
3. **Is it broken?**
   - 2 A charger: 2.028 A typical and 2.2 A maximum against 2.0 A. It deviates by +1.4 % / +10 %, the same proportion as TI's example.
   - 1.5 A source: +35 % / +47 %.
   - 3 A source: met.
   - **What each source and the board then do.** In an overload above the source's rating and below U15's limit, either the source supplies it (U15 does nothing, same as with a 3 A source) or the
     source limits and VBUS droops. Once VBUS falls below 3.89 to 4.03 V, U15 turns off on UVLO, which is not latched, and PG drops BUCK_EN. U15 restarts
     at 4.27 to 4.42 V with dVdt. The result is a hiccup or brown-out loop instead of a clean latch-off. The firmware turns repeated brown-outs into
     `Lockout`/`Restricted` (`source_current.h:150-161`). A hard short still makes the cable and source capacitance deliver a fast-trip current.
   - **Hazard bound.** The power into a fault is at most min(source capability, U15 limit). A weaker source can only lower it. The worst
     unlatched overload is 2.2 A × 5 V ≈ 11 W with any source. The planned IO2 switch-off is meant to cover faults below the limit. Prototypes are supervised.
     The result is loss of function, not a hazard.
4. **Priority: B.** A maker recommendation is not followed, with a possible functional effect (hiccup instead of latch-off on weak sources).
   If the owner reads the "must" as binding, it is A, and then for the 1.5 A source only a deeper value change would satisfy it (below).

**The highest coincident 5 V load** (my bound, not from the author):

| Load on 5 V | Estimate |
|---|---|
| U3 linear: SCD41 205 mA peak + SGP41 + others; SHT45 heater unused | ≈ 0.22 A |
| Buck 3V3: module 382 mA peak (WROOM-1 v1.4, 802.11b 20.5 dBm), plus panel, LED and supervisor ≈ 0.42 A at 3.3 V, η 85 to 90 % | ≈ 0.31 to 0.33 A |
| Radar at its own switch limit: U13 ≈ 0.29 A at 5 V, or LD2410S via U14 ≈ 0.39 A at 3.3 V | ≤ ≈ 0.30 A |
| Start-up inrush: C43 10 nF gives 0.2 V/ms × about 40 µF | ≈ 0.01 A |
| **Coincident peak, radar at its limit** | **≈ 0.85 to 0.9 A** |
| Normal peak, radar at normal draw (radar data missing) | ≈ 0.6 to 0.8 A |

At start-up U15 regulates at ILIM rather than tripping (p. 33, note 3), so start-up cannot cause a false trip. Overcurrent must also outlast ITIMER
(0.60 to 0.97 ms) plus the R22–C49 lag on ILM (τ ≈ 0.6 to 1.0 ms).

**R42/R22 pairs** (TI spread interpolated between the 1.65k and 3.32k rows of p. 9, plus 1 % resistors):

| R42 / R22 | ILIM min / typ / max | False trip possible (vs ≈0.9 A)? | V/A at ILM | IO2 forced-off level (threshold ≈ 0.61 V typ) | ID read with 45 kΩ pull-up, steady (VIL 0.825 V) | Meets "rated higher" for |
|---|---|---|---|---|---|---|
| 1.65k / 4.7k (now) | 1.78 / 2.02 / 2.21 A | no (≥ 2×) | 0.300 | 0.857 V | 0.41 V | 3 A only |
| 1.87k / 5.36k | 1.55 / 1.78 / 1.97 A | no | 0.340 | 0.854 V | 0.46 V | 3 A, 2 A (just) |
| 2.49k / 7.15k | 1.14 / 1.34 / 1.51 A | not expected, margin ≈ 0.25 A | 0.453 | 0.852 V | 0.58 V (0.80 V if R_PU were 30 kΩ) | not reliably the 1.5 A source |
| 2.61k / 7.5k | 1.09 / 1.28 / 1.45 A | not expected, margin ≈ 0.2 A | 0.475 | 0.852 V | 0.61 V (0.83 V at 30 kΩ) | all three |

- **IO2 levels.** Scaling R22 with R42 keeps the forced-off level (3.3 V × R42/(R22+R42)), so the IO2 switch-off works the same. The revision read
  (`board.cpp:247-273`, `revision.cpp:76-85`, R2.0 = low with both pulls) depends on R_PU. The ESP32-C6 datasheet v1.6 gives only 45 kΩ typical, with no
  minimum, so the deeper pairs lose a guaranteed margin. In practice C49 (100 nF) with `kIdSettleUs = 100` (`board.cpp:37`) never lets IO2 settle,
  so the read is low anyway. That masks the level rather than proving it.
- **Current reading.** The scale rises from 0.30 to 0.34/0.45/0.48 V/A. No firmware constant depends on it yet (`CONTEXT.md:11-13`).
- **Comparison.** Keeping 1.65 kΩ gives the widest false-trip margin, a proven revision level, and the same fault power bound. 1.87k/5.36k meets the
  text for the 2 A charger at no measurable cost, apart from two possibly extended parts. Covering the 1.5 A source needs 2.61k/7.5k (2.49k/7.15k is at the
  edge at 1.51 A maximum). That costs false-trip margin and the guaranteed ID level, which is a net loss for no safety gain.
- **Smallest remedy.** Record the owner's decision that overload on the 2 A charger and the 1.5 A source ends in source fold-back and U15 UVLO hiccup, not
  latch-off, and keep 1.65 kΩ. If the owner wants the 2 A charger covered literally, use 1.87k/5.36k. The JLCPCB order text plays no part here: the
  sentence concerns the user's source, not assembly.
- **Before the order: no.** No board change is needed; a written decision is. If the owner takes the strict reading, yes: two values, no copper change.
- **Detectable on a prototype in time?** No. That needs a controlled overload on a weak source, and only a multimeter is available. Changing later would mean
  0402 rework on two boards.

## F402 and F446 (table rows only)

No finding text was supplied, only table rows.

- **F402.** I confirm that SLVSFC9C does not describe external current fed into ILM. ILM is "Analog Output" (p. 6), VILM is "Internally Limited" (p. 7),
  and the ROC limits only RILM (549 to 6650 Ω). The layout text (p. 63) says the ILM bias "directly controls the overcurrent protection behavior" and must be kept
  away from noisy (switching) signals. The IO2 drive is a deliberate DC level of at most 0.5 mA. Nothing binding is broken.
- **F446.** There is nothing to verify.

## Observations outside the findings (not rated as findings; for the owner's check)

- **ILM network.** R22 and C49 put 100 nF behind 4.7 kΩ on U15 ILM. TI "recommends" below 50 pF of parasitic capacitance on ILM (pp. 43, 63). Above
  about 340 Hz the branch looks like 4.7 kΩ resistive, so the ILM response is delayed (τ about 0.64 ms) rather than capacitively loaded. Its effect on
  U15's loop stability is not shown either way.
- **Board ID.** With C49 100 nF and a 100 µs settle time, an open R22 would still read as "R2.0". The ID read cannot detect that assembly defect.

## What I checked and found right

- Every quotation and page in the four findings matches the stated document revisions.
- Net connections for U15/R42/R22/C49/IO2, U16/R53/C48/R6/SW1/EN, and U3/U5/U6/+3V3_SENS/SENS_EN/R21 are as the findings assume.
- The author's TLV803E absolute-maximum figure, the 0.25 V EN level for 750 Ω, the SCD41 step bound, the ILIM table values, and the "about 1.95 A" and "lowest 1.18 A" figures for the R42 pairs.
- The firmware conditioning times, and that the shutdown handler does not run on panic.

## What I could not check

- Panic and core-dump duration on the module.
- Real slew rate of the 3V3_SENS rail (no oscilloscope, typical plot only).
- Radar currents.
- USB-source overload behaviour from the standards.
- JLCPCB stock for 698/750 Ω, 1.87k, 5.36k, 2.61k and 7.5k.
- Whether `esp_panic_handler` can be wrapped in IDF 6.1.1.

## Summary table

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F459 | confirmed (crash path only; limit met in normal use) | B | Call `heater_cutoff_isr()` at entry of the panic path (firmware) | yes: firmware change before the first sensor run, testable with a forced panic |
| F471 | confirmed (peak 6.3 to 10.4 mA, above 5 mA for about 2 µs) | A | R53 330 Ω → 698 or 750 Ω, same pads, own BOM line | no (µs event, no oscilloscope) |
| F449 | rejected for operation; switch-on uncertain and harmless | C | none; log SHT45 errors on the bench | yes (the functional effect, by logging) |
| F517 | confirmed as a deviation; guidance, not a specified limit | B | owner's written decision, keep 1.65k/4.7k; if strict: 1.87k/5.36k for the 2 A charger | no |
| F402 | confirmed: no TI statement exists, nothing broken | — | none | — |
| F446 | no content supplied | — | none | — |
