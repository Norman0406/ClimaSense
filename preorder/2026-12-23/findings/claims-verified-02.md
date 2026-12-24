# Blind review f329a82c: power rails, reset and sensor supply (C018 to C032)

Reviewer: independent blind review. Scope is limited to `BRIEF.md`, the files in this folder and primary sources I downloaded myself. Date: 2026-12-23/24.

## 0. Inputs, conduct and inherited hints

- **Read.** `BRIEF.md`, `CONTEXT.md` and `order/ORDER.md`; `hardware/parts.csv`, `nets.csv` and `pads.txt`; the board file (through KiCad 10 `pcbnew`); the D6/U3 footprint and the resistor records in `supplier-footprints/`; the panel specification in `mechanical/`; and the firmware (`board.cpp`, `pins.h`, `sensor_task.cpp`, `sht45.cpp`, `recovery.h`, `devices.h`, `sdkconfig.defaults`).
- **Inherited hints.** The question wording itself carries hints: "the protected 5 V net", "the switched 3.3 V rail" and "the module's minimum supply". `ORDER.md` contains claims about U3/U1 orientation. I treated all of these as claims to check, not as evidence. I saw no earlier conclusions or review reports.
- **Conduct note.** For the first batch of downloads (TI, Espressif, Coilcraft, Sensirion SCD41, SGMICRO, Vishay, Bosch, and the Samsung sheet via a distributor CDN) I passed curl the generic header `-A "Mozilla/5.0"`. That may count as browser impersonation under the working rules. I noticed it and used curl's default client string for every later download. Requests carried only document names and part numbers. There were no logins and no uploads.
- **Refused or missing sources.**
  - Nexperia (assets.nexperia.com) refused scripts with HTTP 403. I used the Nexperia PMEG3050EP data sheet (1 January 2023) from a distributor copy (store.comet.bg).
  - TDK InvenSense returned HTTP 503 twice, so I have no ICS-43434 data sheet.
  - Samsung's product site returned HTTP 500. I used Samsung's CL21A226MAQNNNE characteristic sheet from a distributor CDN. I found no DC-bias sheet for CL21A475KBQNNNE (4.7 µF/50 V) or for the 1 µF 0402/0603 parts.
  - I did not obtain a RESI PTFR series data sheet, so the tolerance code "B" of R3/R4 is unverified.
  - HLK-LD2410S/LD2412 supply data were not sought. The radar is not on the sensor rail.
- **Scratch.** Downloads, renders and scripts are under `scratch/`. The copper solver is `scratch/scripts/export_copper.py` plus `solve_copper.py`, and its geometry is in `scratch/copper.json`.

### Primary sources used

| ID | Document | Where |
|---|---|---|
| S1 | TI TPS6293x data sheet, SLUSEA4D (Aug 2022) | ti.com/lit/ds/symlink/tps62932.pdf |
| S2 | TI SLUAAG4, *Stability Analysis … TPS62933 Part I: Output Capacitor* (Feb 2022) | ti.com/lit/pdf/sluaag4 |
| S3 | TI TPS25947 data sheet, SLVSFC9C (May 2026) | ti.com/lit/ds/symlink/tps25947.pdf |
| S4 | TI TLV803E/809E/810E, SLVSES2J (May 2021) | ti.com/lit/ds/symlink/tlv803e.pdf |
| S5 | TI TPS25200, SLVSCJ0F (Jul 2025) | ti.com/lit/ds/symlink/tps25200.pdf |
| S6 | SGMICRO SGM2210, Rev. B.2 (Oct 2025) | sg-micro.com/rect/assets/6bb1abb1-…/SGM2210.pdf (linked from sg-micro.com/product/SGM2210) |
| S7 | Coilcraft XAL40xx, Doc 806-1 (rev. 02/25/26) | coilcraft.com/…/xal4000.pdf |
| S8 | Samsung EM CL21A226MAQNNNE characteristics sheet | cdn.soselectronic.com/productdata/ba/6a/c533108f/cl21a226maqnnne.pdf |
| S9 | Nexperia PMEG3050EP product data sheet (1 Jan 2023) | distributor copy: store.comet.bg/download-file.php?id=14509 |
| S10 | Espressif ESP32-C6-WROOM-1 data sheet v1.4; ESP32-C6 Series data sheet v1.6 | espressif.com/…/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf; …/esp32-c6_datasheet_en.pdf |
| S11 | Sensirion SCD4x data sheet v1.7 (Apr 2025) | sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf |
| S12 | Sensirion SHT4x data sheet v7.3 (Jun 2026) | sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf |
| S13 | Sensirion SGP41 data sheet | sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf |
| S14 | Bosch BMP581 data sheet (bst-bmp581-ds004) | bosch-sensortec.com/…/bst-bmp581-ds004.pdf |
| S15 | Vishay VEML6031X00 data sheet (doc 80007) | vishay.com/docs/80007/veml6031x00.pdf |
| S16 | Good Display GDEY0213B74 specification 2021-03-17 (supplied) | `mechanical/` |

## 1. Inventory and intended operation (established first)

**Power path.** This is from `nets.csv` and `pads.txt`.

```
J1 VBUS ─ U15 TPS259474L eFuse (IN 5, OUT 6) ─ +5V ─┬─ U2 TPS62932 buck (VIN 3) ─ L1 2.2 µH ─ +3V3
   UVLO R44+R34 (2×196k 0.1 %) / R35 150k 0.1 %     ├─ U3 SGM2210-3.3 LDO (IN 1) ─ +3V3_SENS (EN = SENS_EN, IO10)
   OVLO R36 43k / R37 10k                           ├─ U13 TPS25200 ─ RADAR_5V (EN = RADAR_EN, IO3, R15 100k pull-down)
   ILM R42 1.65k, dVdt R43 100R + C43 10 nF         └─ D6 PMEG3050EP: cathode (pad 1) +5V, anode (pad 2) +3V3
   PGTH R38 26.1k / R39 10k (0.1 %) on +5V
   PG (open drain) → BUCK_EN, with R40 47k to +5V and R41 33k to GND
+3V3 loads: U4 module pin 2, U16 TLV803EA30 VDD, J5 15/16 (panel VCI/VDDIO), F1 → EPD booster, D1 LED, U14 TPS25200 → RADAR_3V3 (EN = SENS_EN), R6/R7/R8/R20 pull-ups, FB divider R3 470R / R4 150R
+3V3_SENS loads: U5 SHT45, U6 SCD41 (pins 7/19), U7 SGP41 (VDDH direct, VDD via R14 4.7R + C11 1 µF), U8 BMP581, U11 ICS-43434, U12 VEML6031, I2C pull-ups R12/R13 2.2k
Reset: U16 RESET (open drain) → /EN = U4 EN, R6 10k to +3V3, SW1 to GND; no EN capacitor
```

**Fitted values.**
- U2: RT tied to GND, so it switches at 1.2 MHz (S1 Table 7-1). SS uses C39 10 nF, BST uses C38 100 nF, FB uses R3/R4.
- +3V3 capacitors: C2 and C5 are 22 µF/25 V 0805 X5R. C17 is 1 µF/50 V 0603, C40 and C7 are 1 µF 0402, C6 is 100 nF. Behind F1 sits C25 4.7 µF; behind U14 sits C41 1 µF.
- +3V3_SENS capacitors: C4 4.7 µF/50 V 0805 sits 3.5 mm from U3. C9 4.7 µF/50 V sits at the sensors, about 37 mm of track away. There are six 100 nF parts (C8, C10, C13, C14, C30, C31), C12 1 µF 0402, and C11 1 µF behind R14.
- Power nets are tracks only. The only pours are GND on both layers (pcbnew survey).

**Intended start-up.** This is derived from S1, S3 and the firmware.
1. VBUS rises. Above the UVLO setpoint of 4.27–4.42 V the eFuse turns on. With CdVdt = 10 nF its output ramps at about 0.2 V/ms, so roughly 25 ms to 5 V (S3 Eq. 4).
2. PG releases when the HFET is fully on and +5V ≥ 4.27–4.42 V (PGTH). BUCK_EN then rises to 0.4125 × V5 ≈ 2.06 V and the buck soft-starts in t_SS = 10 nF × 0.8 V / 5.5 µA ≈ 1.45 ms (1.23–1.78 ms).
3. U16 releases EN 130–270 ms after +3V3 passes V_IT+.
4. Firmware: on rev 2.0 boards it holds SENS_EN and RADAR_EN low at boot. The sensor task then switches the rail on and waits `kPowerUpMs` = 1000 ms (`devices.h:35`, `sensor_task.cpp:256,960`). Rail recovery switches it off for `kRailOffMs` = 1000 ms (`sensor_task.cpp:98,977`). The pauses between recoveries grow from 2 min to 4 h (`recovery.h:147–181`).
5. GPIO10 and GPIO3 have no pull-up or pull-down at or after reset (S10 Series DS v1.6, Table 2-1, p. 16). R21 and R15 therefore hold both rails off whenever the module is in reset.

**Intended stop.**
1. VBUS falls below 3.88–4.03 V (UVLO falling, S3 VUVLO(F) 1.076–1.116 V × 3.613) and the eFuse turns off. Reverse current blocking keeps +5V from back-feeding VBUS.
2. PG goes low. It goes low on UVLO, and in any case once +5V falls below 3.88–4.03 V (PGTH falling). The buck is then disabled.
3. +3V3 decays and U16 asserts reset at V_IT-.

---

## C018: Main buck input range, output current, frequency, inductor saturation and current limit

**Answer.** Yes, with wide margins. U2 only ever sees 3.88–6.55 V on its input, which is inside its 3.8–30 V range. The worst coincident +3V3 load is about 0.7 A typical and at most about 1.2 A when every downstream limiter sits at its maximum, against a 2 A rating. The L1 peak current at full rating is about 2.5 A, and the high-side current limit of at most 4.0 A stays below L1's 5.6 A saturation current.

**Numbers and evidence.**
- **Input range at U2 VIN.**
  - Lowest: PG drops BUCK_EN once +5V < V_PGTH(F) × (26.1k + 10k)/10k = (1.076 to 1.116 V) × 3.61 = **3.885–4.03 V** (S3 §6.5 p. 10, R38/R39 0.1 %). That is at or above V_IN min 3.8 V (S1 §8.5 p. 6).
  - Dropout at 3.885 V: the required V_IN ≈ (3.3 + 1.2 A × (0.076 × 1.5 + 0.0387))/0.98 ≈ 3.55 V < 3.885 V. This uses max duty 98% (S1 Features) and the L1 DCR max of 38.7 mΩ (S7).
  - Highest: the OVLO trips at 1.183–1.223 V × 5.3 = **6.21–6.55 V**, using R36/R37 at 1 % (S3 p. 10). The response time is t_OVLO ≤ 1.2 µs (S3 §6.6).
- **Frequency.** RT is tied to GND, giving 1.0–1.35 MHz (S1 §8.5 p. 7). The minimum on-time limit applies only above V_OUT/(t_ON_MIN × f) = 3.3/(70 ns × 1.35 MHz) ≈ 35 V, which never occurs here.
- **Worst coincident +3V3 load.**
  - Module Wi-Fi TX: 382 mA (802.11b at 20.5 dBm; S10 Table 6-4).
  - RADAR_3V3 through U14: R_ILIM = 330k ∥ 1M = 248k, which by S5 Eq. 1 (p. 16) gives I_OS 0.33 / 0.39 / 0.45 A (min/nom/max).
  - EPD path: F1 MF-FSMF010X-2 is a 0.1 A hold polyfuse; I took 0.1 A continuous and up to roughly 0.3 A briefly (trip value not verified).
  - LED D1 ≈ 15 mA; FB divider 5.3 mA; pull-ups ≈ 1 mA.
  - Realistic sum ≈ 0.55–0.7 A. With every limiter at its maximum, ≈ 1.2 A. Both are below the TPS62932's I_OUT rating of 2 A (S1 §8.3).
- **Inductor.**
  - XAL4020-222: 2.2 µH ±20 %, I_sat 5.6 A at 30 % drop, I_rms 4.0 A at +20 °C rise, DCR 35.2/38.7 mΩ (S7 p. 1).
  - Ripple ΔI_L = (V_in − V_out)·V_out/(V_in·L·f). At 5.25 V nominal it is 0.46 A. At the worst corner (6.55 V, L −20 %, f = 1.0 MHz) it is 0.93 A.
  - I_peak at 1.2 A load is at most 1.67 A; at the 2 A rating it is at most 2.47 A.
  - I_HS_LIMIT max is 4.0 A (TPS62932, S1 p. 6), below I_sat 5.6 A. This meets TI's "ideally I_sat ≥ I_HS_LIMIT" (S1 §10.2.2.7 p. 30).
  - Minimum ripple for peak-current-mode stability: at 5 V nominal, 0.46 A ≥ 10 % of rated current (S1 p. 31 rule of thumb).
  - TI's table recommends 2.2 µH for 3.3 V at 1.2 MHz (S1 Table 10-2 p. 32). This matches.
- **Upstream limit.**
  - The eFuse circuit breaker trips at I_LIM = 3334/1.65k = 1.80–2.20 A (S3 Eq. 5 and p. 9). ITIMER is open (U15 pin 10 unconnected), which gives the minimum blanking time (S3 §7.3.5.2 Note 1). It is a latch-off part ("L").
  - Estimated +5V load: buck input ≈ 0.4–0.95 A + U3 ≤ 0.22 A + U13 ≤ 0.35 A, giving ≤ 1.5 A.
  - Only an all-limits-at-maximum coincidence approaches 1.8 A. If that happens the result is a latched-off unit that needs a re-plug, not damage.

**Second method.** None applies for the datasheet values. The +5V copper solution shows a 9 mV drop from U15 OUT to U2 VIN at 0.45 A, so the input range is not changed by the routing.

**Unproven.** I_out at 1.2 A was not measured. The F1 trip current was not checked. The eFuse load estimate assumes the radar 5 V draw stays below U13's limit.

---

## C019: Effective output capacitance and inductance on +3V3 against the maker's limits

**Answer.** Yes. The effective capacitance is about 20 µF minimum, about 31 µF typical and at most about 55 µF. TI's range at 3.3 V, 1.2 MHz and 2.2 µH is 10 µF minimum and 30 µF typical, with an upper limit of about 150–180 µF from TI's stability app note. The inductance matches TI's recommended 2.2 µH.

**Numbers and evidence.**
- **Maker's limits.**
  - S1 Table 10-2 (p. 32): V_OUT 3.3 V at 1200 kHz → L 2.2 µH, typical effective C_OUT 30 µF, minimum 10 µF. The text calls these effective figures and says larger values need a start-up and stability study.
  - S2 Eq. 12 (−20 dB/dec crossing, p. 5): C_O < 5.98 × 10⁻⁴/(I·R_ESR + V_OUT) = **181 µF** at R_ESR ≈ 0.
  - S2 §A, 45° phase-margin expression, which I re-validated against S2's 131 µF example: **152–178 µF** over V_in 3.9–6.5 V, I_out 0.05–2 A, L ±20 % and f 1.0–1.35 MHz.
  - Assumption: S1 Table 10-2 and S2 are written for the TPS62933. I assume the TPS62932 uses the same internal compensation. They share S1 and one recommended table, but this is not proven.
- **C2 and C5 (CL21A226MAQNNNE, 22 µF/25 V X5R 0805).**
  - DC bias at 3.3 V is −34 % (S8 graph 3, read from a 250 dpi render).
  - TCC is −12 % at 85 °C (S8 graph 2). I took ageing as −7.5 % (X5R, assumed).
  - Per part: minimum 22 × 0.8 × 0.66 × 0.88 × 0.925 = 9.5 µF; typical 14.5 µF; maximum 22 × 1.2 × 0.66 = 17.4 µF.
- **Small parts.** C17, C40, C7 and C6 add about 0.9–3.4 µF. I assumed 50–100 % of nominal because I have no maker DC-bias data for them.
- **Upper-bound extras.**
  - C25 4.7 µF sits behind F1; the polyfuse resistance largely decouples it at the loop crossover.
  - C41 1 µF sits behind U14.
  - The module's internal decoupling is unknown. I allowed ≤ 12 µF.
- **Totals.** Minimum ≈ 20 µF; typical ≈ 31 µF; maximum ≈ 55 µF.
- **L1.** 2.2 µH ±20 %. The composite core saturates softly, and at ≤ 1.7 A peak it is far below I_sat.

**Second method.** S1 Table 10-2 (TI's empirical recommendation) and S2's analytic limits are two separate TI methods. They agree: 20–55 µF lies between 10 µF and about 150 µF. Both share the same-compensation assumption, and both share my capacitance estimate.

**Unproven.** No Bode or load-step measurement is possible without an oscilloscope. The module's internal capacitance and the 1 µF parts' DC bias are unknown.

---

## C020: +3V3 output voltage range over all tolerances, against every load's supply range

**Answer.** **3.236–3.378 V** over T_J −40 to 150 °C, or 3.252–3.361 V over 0–85 °C, taking R3/R4 as 0.1 %. If the resistors are only 1 %, the range is 3.192–3.424 V. Every +3V3 load accepts this range. The tightest are the module (3.0–3.6 V, absolute maximum 3.6 V) and the panel (2.2–3.7 V).

**Numbers and evidence.**
- V_OUT = V_FB × (1 + R3/R4).
  - V_FB is 784–816 mV over T_J −40 to 150 °C, or 788–812 mV over 0–85 °C (S1 p. 6).
  - R3 = 470 Ω and R4 = 150 Ω. The supplier records C478872 and C2693064 give 470 Ω and 150 Ω (RESI PTFR0402B). I took "B" to mean 0.1 %, but that is unverified.
  - The ratio is 4.1270–4.1396 at 0.1 %, or 4.0713–4.1966 at 1 %.
  - The FB leakage error is ≤ 0.15 µA × 113 Ω, which is negligible.
- **Load ranges.**
  - ESP32-C6-WROOM-1: 3.0–3.6 V, absolute maximum 3.6 V (S10 Tables 6-1 and 6-2, p. 26).
  - GDEY0213B74: V_CI 2.2–3.7 V, absolute maximum 4.0 V (S16 §6.1–6.2, pp. 9–10).
  - TLV803E: 1.7–6 V (S4).
  - TPS25200 IN: 2.5–6.5 V (S5 §7.3).
  - Radar 3V3 load: not checked.
- **Copper offsets** (my solver, 35 µm Cu, 25 °C).
  - At a 382 mA module peak, the module pin is 10.6 mV below the FB tap R3.1, so it sees at least 3.225 V.
  - During a load release the overshoot is limited by the loop. The OVP at 112–118 % (3.62–3.81 V) only stops the high-side FET (S1 §9.3.11). It is not a 3.6 V guarantee.

**Second method.** The supplier records confirm the resistor values independently of the BOM. Tolerance is not covered.

**Unproven.** The R3/R4 tolerance and TCR. Transient overshoot.

---

## C021: Protection of +3V3 loads against the converter's output rising, and a lower-voltage or limited-energy first power-up

**Answer.** Nothing on +3V3 limits its voltage. There is no clamp or crowbar, and the converter's OVP senses FB only. The following faults would put about 5 V on the module (absolute maximum 3.6 V) and on the panel (absolute maximum 4.0 V):
- R3 open, R4 shorted, or the U2 FB pin floating;
- a U2 high-side short;
- a +5V/+3V3 short across D6, or D6 reversed.

Energy is bounded only by the eFuse: 5 V, with a latch at 1.8–2.2 A. The usual outcome is loss of the module or panel on that unit, not a hazard. First power cannot be applied at a lower voltage through J1, because the UVLO blocks anything below 4.27–4.42 V. Unpowered multimeter checks catch the assembly-caused variants before exposure.

**Numbers and evidence.**
- **TPS62932 OVP** compares FB against 115 % (S1 §9.3.11). With R3 open, FB = 0 V and no OVP is possible.
- **Hiccup** needs both FB < 65 % and an active current limit (S1 §9.3.12). In this fault the output sits near V_IN at maximum duty without current limit, so there is no hiccup and the overvoltage is **sustained**.
- **D6.** Pad 1 (cathode) is on +5V and pad 2 (anode) on +3V3, so D6 conducts only if +3V3 exceeds +5V + V_F. It provides no protection against a rising +3V3.
- **eFuse.** The breaker latches at ≥ 1.8 A after minimum blanking (S3 §7.3.5.2). A damaged load drawing < 1.8 A at 5 V (≤ 9 W) is not cut off.
- **Exposure.** It begins within milliseconds of the first plug-in. On the bench under supervision, a visible or thermal symptom can be caught and the cable pulled. Unattended use begins only after release, by which time these defects would have shown on the bench.
- **Units exposed.** Each fault is per unit, triggered by an assembly or part defect. The design (no clamp) is shared by both units.

**Smallest useful checks** (unpowered, multimeter; they change the action from "plug in" to "do not power"):
1. **TP2 (+3V3) to TP4 (GND) resistance.** Expect about 620 Ω (R3 + R4) in parallel with the unpowered loads, so somewhat lower but well above 470 Ω.
   - A reading ≤ 470 Ω means R4 is shorted.
   - Open-circuit or kΩ readings mean R3 or R4 is missing or open.
   - Either means **do not power**.
2. **D6 with the meter's diode test**, red lead on TP2 (+3V3) and black lead on the D6 cathode pad or C1 pad 1 (+5V). There is no +5V test point.
   - Expect about 0.1–0.25 V forward, and open when reversed. A reading of 0 Ω in both directions means a short. Forward the other way round means D6 is reversed.
3. **Resistance between C1 pad 1 (+5V) and TP2.** It must not be near 0 Ω.
4. **First power.** Use a computer USB port or a USB power meter, read TP2 within seconds, and unplug if TP2 > 3.45 V.
   - This does not prevent damage from a U2 die short or a floating FB pin. Those are not detectable unpowered.

**Rejected option.** A TVS or zener crowbar on +3V3 does not pay for itself. The normal maximum is 3.378 V against the 3.6 V absolute maximum. A device that conducts below 3.6 V at the ~2 A needed to trip the eFuse would leak or conduct in normal operation. A device that clamps above it does not protect. There is no net benefit for 2 supervised prototypes.

**Unproven.** How the module or panel actually fails at 5 V.

---

## C022: How the main converter's EN pin is driven and the voltage it sees

**Answer.** EN is driven by the eFuse PG (open drain) through R40 47k from +5V and R41 33k to GND. With PG released, EN = 0.4125·V5 + I_p·R_th: 1.80 V at the PG release point and at most 2.74 V at the OVLO edge. That is above V_EN_RISE max 1.28 V and below the 5.5 V recommended (6 V absolute) maximum. Before start-up and on shutdown PG holds EN at 0 V, or at most 1.0 V when the eFuse VIN is below its UVP. That is below V_EN_FALL min 1.10 V.

**Numbers and evidence.**
- **Thevenin source.** 2.06 V at V5 = 5.00 V, R_th = 47k ∥ 33k = 19.4 kΩ. The internal pull-up I_p + I_h = 0.7 + 1.4 µA (S1 p. 6) adds 41 mV.
- **Voltage at the PG release point** (V5 = 4.27–4.42 V): EN = 1.80–1.86 V. Margin to V_EN_RISE max 1.28 V is ≥ 0.52 V.
- **Voltage at maximum V5 before OVLO** (6.55 V): EN = 2.74 V. That respects S1 §8.3 (EN ≤ 5.5 V) and S1 Eq. 5 (V_EN < 5.5 V at maximum V_IN).
- **PG pin.** Absolute maximum 6.5 V, recommended ≤ 5 V (S3 §6.1/§6.3). It only ever sees ≤ 2.74 V.
- **Stop.**
  - PG de-asserts on UVLO, or when PGTH < V_PGTH(F) (S3 Table 7-5).
  - Where V_IN < V_UVP, PG ≤ 1.0 V with up to 242 µA pull-up (S3 p. 10, V_PGD). Here the divider sources at most (2.06 − 1)/19.4k ≈ 55 µA, so EN ≤ 1.0 V. That is under the 1.1 V threshold, and V_IN is also below the buck's own UVLO in that state.
- **EN divider without PG** (if PG were open): EN alone would enable at V5 ≥ 1.28/0.4125 = 3.1 V. The PG gate is therefore what sets the 3.9–4.4 V window.

**Second method.** None; this is a calculation from S1 and S3.

**Unproven.** The PG de-assert de-glitch time (t_PGD; the value in S3's timing table was illegible in my extraction).

---

## C023: D6 direction; behaviour at power-off, power-on and high temperature

**Answer.** D6 is fitted as drawn: cathode on +5V, anode on +3V3. The netlist, the footprint, JLC's footprint record with the CPL rotation, and the Nexperia pinning all agree.
- **Power-off.** It conducts only if +3V3 exceeds +5V by about 0.25–0.34 V, so +3V3 can never stay above +5V + V_F during collapse. This is harmless.
- **Power-on and steady state.** It is reverse-biased by 1.7–5 V and leaks from +5V into +3V3. The leakage rises steeply with temperature: typically 0.25 mA at 25 °C, about 12 mA at 85 °C and about 0.1 A at 125 °C at V_R ≈ 1.7 V (S9 Fig. 5, typical). The datasheet's maximum is about 3× the typical value at 25 °C/30 V (8 mA against 2.6 mA, S9 Table 7). See **Finding F1**.

**Evidence.**
- **Pin mapping.** `nets.csv`: D6.1 = K → +5V, D6.2 = A → +3V3. S9 Table 2: pin 1 is the cathode, marked by the bar.
- **KiCad footprint and placement.** Pad 1 is at local (0, +2.2) and the silk bar at y = +3.35 beside pad 1 (`Nexperia_SOD128.kicad_mod`). On the board, pad 1 is at (42.10, 13.40) on +5V and pad 2 at (42.10, 9.00) on +3V3 (`pads.txt`).
- **JLC record and CPL.** JLC/EasyEDA record C50603: pad 1 sits at −X with the cathode marks beside it. The CPL gives rotation 90 (counter-clockwise), which turns −X into the lower side of the board (`fab/climasense-2.0-cpl.csv:49`). That matches pad 1 at y = 13.4. The symbol pin 1 is "K".
- **Power-on interval.** During the ~25 ms +5V ramp before PG, the buck is off and the leakage pre-biases +3V3. The only fixed sink is the FB divider (620 Ω). At 25 °C: 0.33 mA × 620 Ω ≈ 0.2 V. At 60 °C ambient (about 3 mA typical): ≈ 1.9 V. Both are below U16's threshold, so reset holds. The TPS62932 supports a pre-biased start (S1 §9.3.7).
- **High temperature in operation.** The TPS62932 cannot sink current in PFM or DCM (S1 §9.3.2). If D6 leakage exceeds the +3V3 load, +3V3 rises above regulation. The load is 5.3 mA from the divider, plus at least 14 mA while the module runs (S10 Table 6-7), but only about 1 µA while EN is held low (S10 Table 6-8).

**Second method.** For orientation, yes: two independent chains, (a) netlist with KiCad footprint and Nexperia pinning, and (b) JLC's own footprint record with the CPL rotation, agree. For leakage, no: there is one datasheet curve (typical) and one tabulated maximum at 25 °C. The shared assumption is that the board temperature at D6 is close to ambient plus self-heating.

**Unproven.** Leakage at temperature for a maximum part (no tabulated value). The design purpose of D6 (not documented in the supplied inputs).

---

## C024: Reset supervisor release and assert points against the converter's lowest output and the module's minimum

**Answer.** U16 (TLV803EA30) asserts at V_IT- = **3.018–3.142 V** and releases at V_IT+ = **3.042–3.189 V**, after 130–270 ms. The buck's lowest regulated output is 3.236 V (0.1 % resistors), so release is guaranteed with ≥ 47 mV margin and normal operation stays ≥ 94 mV above assertion. Reset asserts before the module falls below its 3.0 V minimum, by ≥ 18 mV at the supervisor pin. That shrinks to about 6 mV at the module pin under a 382 mA load because of copper offset (C026). See **Finding F4** (C).

**Numbers and evidence.**
- **Supervisor.**
  - The code "30" means V_IT- = 3.08 V (S4 device nomenclature table; "30 → 3.08 V").
  - Accuracy ±2 % at −40 to 125 °C, typically 0.5 %; hysteresis 0.8–1.5 % (S4 §7.5).
  - Delay variant A: 130–270 ms (S4 §7.6).
  - Open drain, V_POR ≤ 0.7 V.
  - DBZ pinout without the R/V suffix: pin 1 GND, pin 2 RESET, pin 3 VDD (S4 Fig. 6-1). This matches `nets.csv`.
- **Converter.** Minimum 3.236 V (C020). With 1 % resistors it would be 3.192 V, and the release margin would fall to about 3 mV.
- **Module.** Minimum 3.0 V (S10 Table 6-2). That is an operating limit, not a damage limit.
- **Transients.** A 0.3 A load step with about 30 µF and a crossover around 50–100 kHz (estimated) gives roughly 15–30 mV. That is inside the 94 mV assert margin. U16's propagation delay of 30–50 µs (S4 §7.6) filters short dips.

**Second method.** None; this is a calculation from data sheets.

**Unproven.** The R3/R4 tolerance code; the actual load-step dip; the ESP32 internal brownout setting (not set in `sdkconfig.defaults`, so the ESP-IDF default applies).

---

## C025: Rail fall and restart order after dips and outages

**Answer.** Yes, for every dip length that actually interrupts anything.
- Any VBUS dip below UVLO (3.88–4.03 V), or a +5V sag below the PG falling threshold (3.885–4.03 V), disables the buck. +3V3 then falls below V_IT- within about 0.1–1 ms at the module's load and U16 holds the module in reset.
- While the module is in reset, GPIO10 and GPIO3 float and R21 and R15 switch off U3 and U13 (and U14). The SGM2210 then actively discharges +3V3_SENS through 95 Ω.
- The restart order is: +5V (dVdt ramp about 25 ms), then +3V3 (soft-start about 1.5 ms), then EN after 130–270 ms, then firmware, then the sensor rail with a 1000 ms wait.
- Shorter or shallower dips (+5V staying ≥ 3.9 V) disturb no rail: the LDO dropout is at most 0.38 V and the buck needs ≤ 3.55 V.

**Numbers and evidence.**
- **+3V3 decay.**
  - Running module (≥ 14–80 mA) on about 30 µF: ≥ 0.5–2.7 V/ms, so V_IT- is reached in 0.1–0.6 ms.
  - Module in reset: the 620 Ω divider gives τ ≈ 19 ms, so ≤ 0.1 V after about 0.1 s. D6 leakage is subtracted (C023).
- **+3V3_SENS.** R_DIS is 95 Ω typical (S6 p. 5, p. 11 "Enable Operation"), so τ ≈ 95 Ω × 6–13 µF ≈ 0.6–1.2 ms. The rail is below the SHT45 V_POR minimum of 0.6 V (S12 §3) within about 5 ms. The off time is at least 130 ms (U16 delay) plus boot time.
  - This assumes the U3 discharge works while U3's input is still present. If +5V is also gone, the sensors' own load drains the rail.
- **Firmware.**
  - Recovery keeps the rail off for 1000 ms (`sensor_task.cpp:98,977`) and waits 1000 ms after switching it on (`devices.h:35`).
  - SCD41 needs ≤ 30 ms (S11 Table 7), SGP41 ≤ 0.6 ms (S13 Table 3), SHT45 ≤ 1 ms (S12 Table 5) and BMP581 ≤ 2 ms (S14).
  - Bus pins are released before the rail goes off (`board.cpp:463–465`).
- **No back-power path when the rail is off and the module is running.** The I²C pull-ups go to +3V3_SENS. The firmware turns SDA/SCL into inputs before switching off (`board.cpp:463–465`) and holds the microphone clocks low. GPIO4/5 have no reset pull-up (S10 Series DS Table 2-1).

**Second method.** None; this is a timing analysis from data sheets and firmware.

**Unproven.** Real decay curves (no oscilloscope); whether the SGM2210 discharge works with V_IN < 2.5 V; a brown-out that holds +5V for a long time between 3.9 and 4.0 V (all states there are regulated, so I do not expect a problem).

---

## C026: Supply-voltage difference between the supervisor and the module on the routed copper

**Answer.** At the module's 382 mA TX peak, U16's VDD pin sits about 1.1 mV above the FB tap R3.1 and the module's pin 2 sits about 10.6–11.6 mV below it. The supervisor therefore reads about 12 mV high relative to the module. Normal operation is unaffected, with ≥ 94 mV margin to V_IT-. In a slow brown-out it reduces the guarantee "reset before the module is below 3.0 V" from 18 mV to about 6 mV, before ground offsets.

**Numbers and evidence.**
- I built a nodal resistance solve of all +3V3 tracks and vias from `climasense.kicad_pcb`: 85 segments, 4 vias, one connected net. I assumed ρ = 1.72 × 10⁻⁸ Ω·m, 35 µm copper, and 25 µm via plating over 1.6 mm.
- Current injected at L1.2; only the module draws (0.35 A): U16.3 −0.97 mV, R3.1 −2.18 mV, U4.2 −12.82 mV.
- With radar 0.1 A, EPD 0.1 A and LED 15 mA added: U16.3 −1.11 mV, R3.1 −2.23 mV, U4.2 −12.86 mV.
- About 33 mΩ separates R3.1 from U4.2. At 0.382 A that is a 12.5 mV difference to U16. At 60 °C copper resistance is +14 %.
- The GND return through the two pours was not solved. I estimate ≤ 1–3 mV from sheet resistance 0.49 mΩ/□ per layer.

**Second method.** A hand estimate with the same assumptions: about 40 mm of 0.5–0.6 mm-wide track gives ≈ 33–39 mΩ. That is consistent but shares the copper-thickness assumption.

**Unproven.** Finished copper thickness; the GND pour offset.

---

## C027: Sensor regulator current, dropout and thermal capability against the worst coincident load

**Answer.** Yes. The worst coincident +3V3_SENS load is about 0.22 A peak and about 30 mA average, against 300 mA rated and a 550 mA minimum limit. The dropout is at most 0.38 V at 300 mA, against ≥ 3.885 − 3.3 = 0.585 V of headroom. The junction temperature rise is about 10 °C average, or ≤ 70 °C if the 205 mA SCD41 peak were sustained at 5.25 V input. Note that RADAR_3V3, although switched by the same SENS_EN, is fed from +3V3 through U14, not from U3.

**Numbers and evidence.**
- **Loads.**
  - SCD41 peak 205 mA max at 3.3 V, average 18 mA max (S11 Table 4).
  - SGP41 ≤ 7.2 mA (conditioning), 4.8 mA (measuring) (S13 Table 2).
  - SHT45 ≤ 0.5 mA (S12 Table 4). The heater is never used: there are no heater commands in `sht45.cpp`.
  - BMP581 about 1 mA; ICS-43434 about 0.5 mA (assumed, no data sheet); VEML6031 about 0.2 mA; I²C pull-ups 2 × 1.5 mA.
  - Total: ≈ 218 mA peak.
- **SGM2210-3.3** (S6 pp. 2, 5, 12).
  - 300 mA output, I_LIMIT 550 mA min and 900 mA typ, short-circuit 600 mA.
  - Dropout ≤ 0.38 V at 300 mA over −40 to 125 °C.
  - θ_JA 166.6 °C/W (JEDEC), T_J max 125 °C (recommended), 150 °C (absolute), TSD 155 °C with recovery at 135 °C.
- **Dissipation.** (5.25 − 3.3) × 0.03 A = 0.06 W average, a 10 °C rise. Peak 0.42 W.

**Second method.** None.

**Unproven.** The SCD41 pulse duty cycle; the ICS-43434 current; the real θ_JA on this board.

---

## C028: Effective capacitance on the sensor regulator's output, local and total

**Answer.** It is within the maker's 1.5–22 µF stable range at every corner I can bound. Local (C4 alone, 3.5 mm from U3.5): about 1.7–5.2 µF. Total: about 4–14 µF. Most of the total sits 37–55 mm of track away (about 50–90 mΩ, roughly 40 nH), which adds damping rather than harm.

**Numbers and evidence.**
- **Requirement.** C_OUT effective 1.5–22 µF, "as close as possible to OUT" (S6 §RECOMMENDED OPERATING CONDITIONS p. 2 and pin description p. 3).
- **C4 and C9 (CL21A475KBQNNNE, 4.7 µF/50 V X5R 0805).** I have no maker DC-bias data. I used −15 % typical and −50 % worst at 3.3 V, the latter as a deliberately pessimistic bound.
  - Minimum per part: 4.7 × 0.9 × 0.5 × 0.88 × 0.925 = 1.72 µF.
  - Maximum per part: 4.7 × 1.1 = 5.2 µF (at 0 % bias).
- **Others.** C12 1 µF 0402 (0.4–1.1), C11 1 µF behind 4.7 Ω (0.4–1.1), six 100 nF parts (0.3–0.66), plus sensor-internal capacitance (unknown, small).
- **Totals.** Minimum ≈ 4.1 µF; maximum ≈ 13.3 µF.
- **Copper.** From my solver, C4 sits 0.45 mV from U3.5 and C9 sits 10.3 mV away at 0.205 A, i.e. about 50 mΩ.

**Second method.** None. A worst-case bound replaces missing DC-bias data.

**Unproven.** The real DC-bias derating of CL21A475KBQNNNE and of the 1 µF parts. The local worst case of 1.72 µF only just clears 1.5 µF, under a bias assumption I chose to be pessimistic.

---

## C029: Sensor regulator on a sustained output short or overload

**Answer.** It neither latches nor stays off. It limits current (about 900 mA typical in overload, about 600 mA into a short), then cycles in thermal shutdown between 155 °C and 135 °C junction for as long as EN is high. The firmware keeps EN high except for 1 s off-cycles separated by pauses of 2 min, doubling up to 4 h. See **Finding F2** (B).

**Numbers and evidence.**
- S6 p. 12: "When the OUT pin is shorted to ground, the short-circuit protection will limit the output current to 600 mA (TYP)." It "will be in shutdown state and it will remain in this state until the die temperature decreases to +135 °C".
- Peak dissipation 5 V × 0.6 A = 3 W. Average while cycling ≈ (145 − T_amb)/θ_JA ≈ 0.7 W at θ_JA 166.6 °C/W. That is the JEDEC value; the real board value differs.
- The eFuse does not trip: the added load is 0.6–0.9 A, while the breaker sits at 1.8–2.2 A.
- The firmware has no current sensing. `RailRecovery::due` (`recovery.h:147–181`) only reacts to "stuck" sensors and re-enables the rail each time (`sensor_task.cpp:974–1002`).

**Second method.** None.

**Unproven.** The board's θ_JA and the PCB and case temperature at U3.

---

## C030: Ripple from other loads at the CO₂ sensor's supply against its limit

**Answer.** The estimate is about 2–5 mV, against SCD41's 30 mV peak-to-peak limit, which is defined on the supply without the sensor's own load. It is plausibly compliant, but it cannot be shown without an oscilloscope.

**Numbers and evidence.**
- **Limit.** V_RPP ≤ 30 mV, "determined on the supply voltage without the load of the sensor". The sensor recommends a separate LDO (S11 Table 4 note 10, §2.3).
- **Other-load steps on the shared trace.**
  - SGP41 0–7.2 mA, through about 40–80 mΩ of shared copper: ≤ 0.6 mV.
  - SGM2210 load regulation ≤ 0.003 %/mA (S6 p. 5): 10 mA gives 1 mV.
  - I²C pull-up current (3 mA switching): ≤ 0.3 mV plus the LDO transient.
  - SHT45 heater: not used.
- **Input ripple on +5V.**
  - Buck: I·D(1−D)/(C·f) ≈ 0.5 × 0.22/(6.3 µF × 1.0 MHz) ≈ 18 mV p-p at 1–1.35 MHz worst case, with C1 effective 9.7 µF typical and 6.3 µF minimum at 5 V (S8, −56 %).
  - Radar 5V load steps through U13.
  - PSRR is ≥ 50 dB up to 100 kHz (S6 PSRR graph, 3.8 V/10 mA). At 1.2 MHz it is unspecified; I assumed ≥ 20 dB, giving ≤ 2 mV.

**Second method.** None. The datasheet curve does not cover 1.2 MHz.

**Unproven.** Everything above 100 kHz; the radar module's current profile.

---

## C031: Rate of change of the humidity sensor's supply at turn-on and during CO₂ pulses

**Answer.** SHT4x specifies VDD slew ≤ **20 V/ms** for changes between V_DD,min and V_DD,max, and says "faster slew rates may lead to a reset" (S12 §3, p. 8).
- **At turn-on.** The SGM2210's ramp appears to be about 0.1–0.2 ms for 3.3 V (S6 p. 6, start-up scope plot at 1 ms/div; there is no numerical soft-start specification). That is about 15–30 V/ms, so it may exceed 20 V/ms. The consequence is a reset at power-up, which is the intended state anyway. The firmware waits 1000 ms and soft-resets the SHT45 before use (`sensor_task.cpp:265`).
- **During SCD41 pulses.** The SHT45 pin sees about 10.5 mV of copper drop (C026 solver, 205 mA), plus the LDO's microsecond-scale transient. The initial slope ΔI/C_local can exceed 20 V/ms for microseconds, but the step is only tens of mV. A reset would cost one reading, which the firmware health logic records. See **Finding F5** (C).

**Numbers and evidence.**
- The SGM2210 load-transient plot (S6 p. 7, 1→300 mA with 2.2 µF) shows a dip of roughly 100–150 mV. With this board's 4–13 µF and a 205 mA step it should be smaller. That is an estimate, not a measurement.
- C8 100 nF sits beside U5 at 2.2 mm.
- SCD41's current rise time is unspecified ("higher transient currents on the timescale of microseconds", S11 §2.3).

**Second method.** None.

**Unproven.** All slew values. They cannot be shown without an oscilloscope or the parts.

---

## C032: Sensor-rail turn-on ramp against every part's rise-time requirement

**Answer.** The requirements I found are met or only harmlessly at risk.
- **BMP581.** Its 10–90 % ramp must be between 0.01 ms and 10 ms, otherwise a 10 Ω series resistor is required (S14 Table, t_VDDramp, note a). The SGM2210 ramp of about 0.1–0.2 ms is inside that window, with a factor of 10 margin each way.
- **SHT45.** ≤ 20 V/ms in range; it may be exceeded at turn-on, giving a harmless reset (C031).
- **SCD41.** No slew limit; power-up ≤ 30 ms after V_DD ≥ 2.25 V.
- **SGP41.** No slew limit found; power-up 0.6 ms after 1.7 V.
- **VEML6031.** No ramp requirement found in S15; supply 2.5–3.6 V.
- **ICS-43434.** Not checked (data sheet refused).

**Second method.** None.

**Unproven.** The real ramp (no soft-start specification in S6; no oscilloscope). ICS-43434.

---

## 2. Findings (faults or margins)

| ID | Priority | Anchor | Finding | Source or calculation | Smallest check or correction |
|---|---|---|---|---|---|
| F1 | B | D6 (pad 2 +3V3 at 42.10/9.00, pad 1 +5V at 42.10/13.40); R3/R4 (620 Ω, the only fixed +3V3 sink); U2 (cannot sink in PFM) | D6 reverse leakage is a large, strongly temperature-dependent current pushed into +3V3. It is typically 0.25 mA at 25 °C, about 12 mA at 85 °C and about 0.1 A at 125 °C at V_R 1.7 V, and up to about 3× that for a maximum part. When the module is held in reset (SW1 held, or a long reset), the load is only the 5.3 mA divider. Above about 70 °C T_J for a typical part, or about 55–60 °C for a maximum part, leakage exceeds the load and +3V3 drifts above regulation toward +5V while the module is in reset. During normal running (≥ 14 mA) there is no effect, and indoor ambient keeps D6 well below these temperatures. Before PG, +3V3 is pre-biased (0.2 V at 25 °C, about 1.9 V at 60 °C), which is harmless. This is a margin and lifetime point, not a hazard. | S9 Fig. 5 (p. 5) and Table 7; S1 §9.3.2; S10 Table 6-8 | **Check:** after 30 min running closed in the case at the warmest expected room temperature, hold SW1 for 10 s and read TP2. It must stay ≤ 3.40 V. If it rises, the leakage exceeds the load: do not hold the module in reset at temperature, and revisit D6 (documented purpose, or a lower-leakage part at ≤ 1 mA at 2 V and 60 °C). No change needed for the 2 bench prototypes. |
| F2 | B | U3 SGM2210 (69.70/28.40), +3V3_SENS; `sensor_task.cpp:974–1002`; `recovery.h:147–181` | A sustained short or overload on +3V3_SENS makes U3 cycle in thermal shutdown (155 → 135 °C junction, above its 150 °C absolute maximum and 125 °C recommended T_J) for as long as SENS_EN is high. The firmware re-enables the rail after every 1 s recovery and otherwise leaves it on, so the hot spot persists indefinitely: about 0.7 W average, 3 W peak, next to the PETG case. The eFuse does not trip. This is a contained loss of one unit (U3 lifetime, possible local case softening), bounded in energy. It is not a credible fire hazard and needs a prior fault, for example a cracked 0805 MLCC (C4/C9) or a solder bridge at U8/U6. | S6 pp. 2, 5, 12; firmware lines cited | **Correction (firmware, keeps the recommended LDO circuit):** if, after a rail-on, no sensor acknowledges on the bus for two consecutive recoveries, leave SENS_EN low and report a rail fault instead of retrying. **Check (prototypes):** unpowered resistance TP3 to TP4 (expect kΩ or more, not near 0 Ω). On first enable, read TP3 = 3.25–3.35 V. |
| F3 | C | R3/R4 (`parts.csv`: PTFR0402B470RP9 / PTFR0402B150RP9) | This departs from TI's recommended R_FBB = 10 kΩ and R_FBT = 10–300 kΩ (S1 §9.3.4). The 620 Ω divider draws 5.3 mA (17 mW, about 0.5 % efficiency at light load). It is otherwise harmless and is the only minimum load absorbing D6 leakage (F1), so it should be kept, but documented. The tolerance code "B" (taken as 0.1 %) is unverified. | S1 p. 19; supplier records | Confirm the RESI tolerance code. With 1 % parts the V_IT+ release margin falls to 3 mV (C024). |
| F4 | C | U16 TLV803EA30 (30.60/6.65) against U4 pin 2 | Worst-case margin between reset assertion (V_IT- min 3.018 V) and the module minimum (3.0 V) is 18 mV at U16, and about 6 mV at the module pin under a 382 mA load (C026). The 3.0 V limit is functional, not a damage limit, so this is documentation only. | S4 §7.5; S10 Table 6-2; copper solve | No change. Keep R3/R4 at 0.1 %. |
| F5 | C | U5 SHT45 VDD (+3V3_SENS, C8) | The SHT45 limit of ≤ 20 V/ms in range is probably exceeded briefly at LDO turn-on, and possibly at SCD41 current edges. The only consequence is a sensor reset; firmware waits 1000 ms and soft-resets the sensor. It is unproven without an oscilloscope. | S12 §3; S6 p. 6 | Run 24 h and read the `sht45` failures counter in the diagnostics snapshot. It must be 0 or not grow with SCD41 measurement cycles. |

**Recommended checks that are not defects (C021):** the unpowered TP2–GND reading, the D6 diode-test polarity and the +5V/+3V3 short check, then first power from a computer port or a USB power meter while reading TP2. Each check's purpose and decision rule is given in C021.

No priority-A finding. The pin, polarity and rotation checks of U2, U3, U15, U16 and D6 all agreed (§3).

## 3. Checked and found right

- **U2 TPS62932 pins.** RT 1 → GND, EN 2, VIN 3, GND 4, SW 5, BST 6, SS 7, FB 8, matching S1 Table 7-1. C38 is 100 nF from BST to SW, as recommended. C39 is 10 nF ≥ 6.8 nF minimum. C37 100 nF sits 1.3 mm from VIN.
- **U15 TPS259474LRPW pins.** EN/UVLO 1, OVLO 2, PG 3, PGTH 4, IN 5, OUT 6, dVdt 7, GND 8, ILM 9, ITIMER 10, matching S3 Fig. 5-1. R_ILM 1.65k is inside the recommended range (≤ 6.65k). dVdt is 10 nF with the recommended 100 Ω series resistor for C > 10 nF (S3 §7.3.5.1 Note).
- **U3 SGM2210-3.3 pins.** IN 1, GND 2, EN 3, NC 4, OUT 5, matching S6 p. 3.
- **U3 placement.** JLC record C5151474 at 0° has pins 1–3 at the bottom with pin 1 on the left. The CPL rotation of 180 puts them at the top with pin 1 on the right, which matches `pads.txt` (pins 1–3 at y = 27.105, pin 1 at x = 70.65) and the claim in `ORDER.md`.
- **U16 TLV803EA30DBZR pins.** Standard DBZ pinout (no R/V suffix): 1 GND, 2 RESET, 3 VDD, matching the netlist.
- **D6 polarity.** Correct by two independent chains (C023).
- **Load supply ranges against the +3V3 output range.** Module, panel and supervisor (C020).
- **Rail control at reset.** GPIO10 and GPIO3 have no reset pull-up, so R21 and R15 keep U3, U13 and U14 off in reset (S10 Series DS Table 2-1).
- **LDO stability range against the fitted capacitors (C028), and buck L/C against TI's table and app note (C019).**
- **BMP581 ramp window (C032).**

## 4. Could not check

- ICS-43434 data (TDK refused).
- DC bias of the 4.7 µF/50 V and 1 µF capacitors.
- RESI resistor tolerance and TCR.
- PMEG3050EP maximum leakage at temperature (only a typical curve).
- The TPS62932-specific compensation (I assumed it is equal to the TPS62933's).
- Whether the SGM2210 discharges its output with V_IN < 2.5 V.
- SGM2210 soft-start time (none specified).
- t_PGD/t_PGA values in S3 (table illegible in my extraction).
- Ground-pour voltage offsets.
- HLK-LD2410S/LD2412 supply ranges and current profile.
- Any oscilloscope-dependent quantity: ripple, slew, transient dip, ramps.

## 5. Datasheet findings (matches, gaps and rejected options)

| Part | Value or bound | Conditions | Source | Result |
|---|---|---|---|---|
| TPS62932 | V_IN 3.8–30 V; I_OUT ≤ 2 A; EN ≤ 5.5 V recommended / 6 V absolute | — | S1 §8.1, §8.3 | match |
| TPS62932 | V_FB 784–816 mV; I_HS_LIMIT 2.8–4.0 A; I_LS 2.0–3.0 A; f_SW 1.0–1.35 MHz (RT = GND) | T_J −40…150 °C | S1 §8.5 pp. 6–7 | used |
| TPS62932 | V_EN rise ≤ 1.28 V, fall ≥ 1.10 V; I_p 0.7 µA, I_h 1.4 µA | — | S1 p. 6 | match |
| TPS62932 | OVP 112–118 % by FB only; hiccup needs FB < 65 % and current limit | — | S1 §9.3.11–12 | gap: no protection when FB is lost (C021) |
| TPS62932/33 | L 2.2 µH, C_OUT typical 30 / minimum 10 µF effective at 3.3 V, 1.2 MHz | — | S1 Table 10-2 p. 32 | match |
| TPS62933 | C_O < 5.98 × 10⁻⁴/(I·ESR + V_OUT) = 181 µF; 45° PM limit 152–178 µF | assumed valid for TPS62932 | S2 Eq. 12, App. A | match |
| TPS62932 | R_FBB 10k recommended | — | S1 §9.3.4 | departure (F3) |
| XAL4020-222 | I_sat 5.6 A (−30 %), I_rms 4.0 A, DCR ≤ 38.7 mΩ | 25 °C | S7 p. 1 | match |
| TPS259474L | UVLO/OVLO/PGTH thresholds 1.183/1.20/1.223 V rising, 1.076/1.09/1.116 V falling | −40…125 °C | S3 p. 10 | used |
| TPS259474L | I_LIM = 3334/R_ILM → 1.80–2.20 A at 1.65k; latch-off; ITIMER open → minimum blanking | — | S3 p. 9, §7.3.5.2 | used |
| TPS259474L | SR = 2000/C_dVdt(pF) V/ms → 0.2 V/ms at 10 nF; 100 Ω series for > 10 nF | — | S3 Eq. 4 | match |
| TPS259474L | PG ≤ 1 V de-asserted at V_IN < V_UVP; PG absolute maximum 6.5 V | — | S3 p. 10, §6.1 | match |
| TLV803EA30 | V_IT- 3.08 V ±2 %, hysteresis 0.8–1.5 %, t_D 130–270 ms, open drain | −40…125 °C | S4 §7.5–7.6, Table 12-1 | used (F4) |
| TPS25200 | I_OS by Eq. 1: 248k → 0.33–0.45 A; 330k → 0.24–0.35 A | — | S5 p. 16 | used |
| SGM2210-3.3 | 300 mA; I_LIMIT ≥ 550 mA; short 600 mA; dropout ≤ 380 mV at 300 mA; C_OUT effective 1.5–22 µF; θ_JA 166.6 °C/W; TSD 155/135 °C; R_DIS 95 Ω | −40…125 °C | S6 pp. 2, 5, 11–12 | match (C027/C028); F2 |
| SGM2210 | No soft-start or turn-on time specification | — | S6 | gap |
| PMEG3050EP | Pin 1 = cathode; I_R 2.6 mA typical / 8 mA maximum at 30 V, 25 °C; 330 µA typical at 5 V | — | S9 Tables 2, 7 | match / F1 |
| PMEG3050EP | I_R vs V_R and T_J, typical only | 25/85/125 °C | S9 Fig. 5 | F1 |
| CL21A226MAQNNNE | DC bias −34 % at 3.3 V, −56 % at 5 V; TCC −12 % at 85 °C | 120 Hz, 0.5 V_rms | S8 | used |
| CL21A475KBQNNNE, 1 µF parts | DC bias | — | — | gap |
| ESP32-C6-WROOM-1 | VDD33 3.0–3.6 V; absolute maximum 3.6 V; ≥ 0.5 A supply; TX peak 382 mA | 25 °C | S10 Tables 6-1, 6-2, 6-4 | match |
| ESP32-C6 | GPIO3/GPIO10 no pull at or after reset | — | S10 Series DS Table 2-1 | match |
| SCD41 | 2.4–5.5 V; peak 205 mA at 3.3 V; ripple ≤ 30 mV p-p unloaded; power-up ≤ 30 ms | — | S11 Tables 4, 7 | match (C027, C030) |
| SHT45 | 1.08–3.6 V; slew ≤ 20 V/ms; V_POR 0.6–1.08 V; t_PU ≤ 1 ms | — | S12 §3 | F5 |
| SGP41 | 1.7–3.6 V; ≤ 7.2 mA; power-up 0.6 ms | — | S13 Tables 2, 3 | match |
| BMP581 | Ramp 0.01–10 ms (10–90 %), else 10 Ω series; absolute maximum 4.3 V | — | S14 | match |
| VEML6031X00 | V_DD 2.5–3.6 V; no ramp requirement found | — | S15 | match / gap |
| GDEY0213B74 | V_CI 2.2–3.7 V; absolute maximum 4.0 V | 25 °C | S16 pp. 9–10 | match |
| ICS-43434 | — | — | refused | gap |
| Rejected option | TVS or zener crowbar on +3V3 | — | C021 | rejected: no net benefit |
| Rejected option | Changing R3/R4 to TI's 10k values | — | F3 | rejected: would remove the D6 leakage sink |

## 6. Summary table

| ID | Answer in a few words | Evidence class | Second method |
|---|---|---|---|
| C018 | Adequate: V_IN 3.88–6.55 V, ≤ 1.2 A of 2 A, I_HS ≤ 4.0 A < I_sat 5.6 A | calculated, read | no (copper solve for input drop only) |
| C019 | 20–55 µF effective, within 10 µF minimum and about 150 µF maximum; 2.2 µH as recommended | calculated, read | yes (TI table and TI app note) |
| C020 | 3.236–3.378 V (0.1 %); all loads OK | calculated | partial (supplier records for values) |
| C021 | No clamp; about 5 V possible on faults; unit loss, not a hazard; unpowered checks; UVLO prevents low-V start | calculated, read | no |
| C022 | PG-gated divider: 0 V → 1.80–2.74 V; within ratings and thresholds | calculated | no |
| C023 | Correct direction; clamps 3V3 ≤ 5V + V_F; leakage grows steeply with temperature (F1) | read, calculated | yes for orientation (2 chains); no for leakage |
| C024 | Assert 3.018–3.142 V, release 3.042–3.189 V; ≥ 47 mV release margin; ≥ 6–18 mV above 3.0 V | calculated | no |
| C025 | Clean: PG cuts buck, U16 resets, R21 cuts sensor rail with active discharge, 1 s waits | read, calculated | no |
| C026 | Module about 12 mV below U16 at 382 mA; matters only at the 3.0 V corner | measured (board-file solve), calculated | yes (hand estimate, shared assumptions) |
| C027 | Adequate: about 0.22 A peak of 0.3 A; dropout headroom ≥ 0.2 V; cool on average | calculated, read | no |
| C028 | Local about 1.7–5.2 µF, total about 4–13 µF, within 1.5–22 µF | calculated | no |
| C029 | Current limit plus thermal cycling; no latch; firmware keeps it on (F2) | read | no |
| C030 | About 2–5 mV estimated against 30 mV | calculated; cannot be shown without parts | no |
| C031 | Limit 20 V/ms; may be exceeded briefly; harmless reset (F5) | read; cannot be shown without parts | no |
| C032 | BMP581 window met; SHT45 see C031; others no requirement; ICS-43434 unknown | read; cannot be shown without parts | no |
