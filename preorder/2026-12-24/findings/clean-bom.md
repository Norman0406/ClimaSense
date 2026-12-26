# Blind review f6107111: capacitors, inductors, diodes, fuse and limit-setting resistors

Reviewer: blind review sub-agent. Date: 2026-12-24. Scope as set in `BRIEF.md`: every capacitor, inductor, diode, the fuse and the resistors that set a limit. Other parts appear only where they set the working voltage or current of a part in scope.

## Result in brief

| Priority | Count | Items |
|---|---|---|
| A | 0 | No rating is exceeded, and no pin, polarity, rotation or land is wrong among the parts that could be checked. |
| B | 1 | B1: the eFuse current limit (R42) gives no transient blanking and latches off, with about 0.35 A of headroom over the worst-case load bound. |
| C | 2 | C1: green and blue LED current depends on VF. C2: VGH and VGL have twice the reference capacitance, and the controller's limit for it is not checked. |
| Missing evidence | 10 | M1 to M10 (section 6). These are kept separate from defects. |

Every line in scope is **right as ordered**, apart from the three findings. Four lines are right as ordered but rest partly on unverified maker data: D6, L2, the TDK part C42/C45/C46/C47, and the radar current limits R28/R32/R33.

## 0. Inputs, isolation and inherited hints

- **Supplied inputs used:**
  - `CONTEXT.md` and `order/ORDER.md`;
  - `fab/climasense-2.0-bom.csv` and `fab/climasense-2.0-cpl.csv`;
  - `hardware/parts.csv`, `nets.csv`, `pads.txt`, `schematic.pdf` and `climasense.kicad_pcb` (footprint properties, board outline, mounting holes);
  - `supplier-footprints/*.json`;
  - `mechanical/GDEY0213B74-specification-2021-03-17.pdf`;
  - `firmware/` (`pins.h`, `source_current.*`, `load_interlock.h`, `cc_diagnostics.h`, `board.cpp`, `led.cpp`, `ssd1680.cpp`).
- **Outside the folder:** the reference footprints shipped with KiCad 10.0.8 (`C:\Program Files\KiCad\10.0\share\kicad\footprints`). These were read only to compare pad sizes.
- **Not opened:** parent or sibling directories, history, the project guide and the repository. No files were changed, nothing was committed and no subagents were used. Scratch files and downloads are in `scratch\`, one folder per download.
- **Inherited hints: none.** The instructing message held no engineering content, and the auto-loaded agent instructions contain no design facts. `ORDER.md` contains the designer's assembly notes (tabs kept away from ceramic capacitors, mask expansions, U1 and U3 orientation). It is a supplied input and was treated as such.
- **Measurements:** none. No board of this revision exists yet.

## 1. Intended operation, as derived for the parts in scope

1. **Plug-in.** VBUS reaches U15 IN (TPS259474L) through two series capacitor pairs:
   - C42 + C46 directly across the input;
   - C45 + C47 in a damping branch through R45 ∥ R46 (0.5 Ω).
   A hot-plug simulation (`scratch/calc/hotplug.py`: 1 µH cable, 0.05 Ω, step input) gives a VBUS peak of about 8.1 V with the damping branch and about 9.4 V without it. U15 is still off at that moment, so the peak passing the overvoltage threshold has no effect.
2. **U15 turn-on.** U15 turns on when VBUS rises above 4.275 / 4.336 / 4.419 V (UVLO, set by R44 + R34 and R35, 0.1 %). It stays on down to 3.89 / 3.94 / 4.03 V.
   - +5V then ramps under dVdt control (C43 10 nF + R43 100 Ω): 0.08–0.38 V/ms, so 13–62 ms to 5 V.
   - No load is on during the ramp. The buck is held off by PG, SENS_EN by R21 and RADAR_EN by R15, so inrush is ≤ 15 mA into about 37 µF.
3. **Buck enable.** PG releases at +5V = 4.27–4.42 V (rising) and pulls BUCK_EN low again at 3.88–4.03 V (falling), using R38/R39 at 0.1 %.
   - BUCK_EN = 0.4125 × +5V through R40/R41, which is ≥ 1.76 V at release.
   - U2 soft-starts in 1.45 ms (C39 10 nF), giving +3V3 = 3.307 V (range 3.255–3.360 V).
   - The falling PG threshold (≥ 3.88 V) stays above the TPS62932 minimum VIN of 3.8 V.
4. **Reset release.** U16 (TLV803EA30) holds `/RESET` low until +3V3 > VIT+ (2.94–3.06 V plus 1.2 % hysteresis), then waits a further 130–270 ms. EN then rises through R6/C48 (τ = 100 µs).
5. **Firmware.** The firmware classifies the source from CC_SENSE (R26/R27/C32) and only then enables SENS_EN (U3 LDO and U14 3.3 V radar switch) and RADAR_EN (U13 5 V radar switch). Both switches have current limits.
6. **Panel.** The panel boost (L2, Q1, R19, D2–D4, C26) runs only during refresh. The controller goes into deep sleep after every refresh.
7. **Recovery:**
   - U15 overcurrent: latched off until VBUS is removed. EN/UVLO is driven only by VBUS, so there is no firmware reset.
   - U15 over- or undervoltage: automatic restart through dVdt.
   - TPS25200: current limit with thermal auto-retry.
   - F1: resets once power is removed and the part cools.
   - SGM2210: current limit at 550–900 mA.

## 2. Findings

### B1: U15 trips at 1.80 A minimum with no blanking and latches off; the transient headroom is only about 0.35 A

- **Anchor:**
  - R42 1.65 kΩ (`/IN_LIM`, U15 pin 9), `hardware/pads.txt` line 351 (`-- R42`);
  - U15 pin 10 ITIMER unconnected (`unconnected-(U15-ITIMER-Pad10)`);
  - BOM line `0402WGF1651TCE, R42, C25869`; U15 = TPS259474LRPWR.
- **Source:**
  - TI TPS25947, SLVSFC9C (revised May 2026):
    - Eq. 5: RILM = 3334 / ILIM;
    - electrical table: 1.800 / 2.028 / 2.200 A at 1.65 kΩ;
    - §7.3.5.2 Circuit-Breaker and its note 1: "Leave the ITIMER pin open to allow the part to break the circuit with the minimum possible delay";
    - the L variant "stay[s] latched off";
    - ITIMER values: IITIMER 1.8–2.5 µA, ΔVITIMER 1.51–1.741 V, Eq. 6.
  - URL: https://www.ti.com/lit/ds/symlink/tps25947.pdf
- **Calculation (upper bound at +5V, every switch at its maximum limit):**

  | Load | Bound |
  |---|---|
  | ESP32 module (Espressif's supply sizing) | 0.5 A at 3.3 V |
  | U14 radar 3.3 V limit | 0.454 A |
  | LED, panel average, FB divider | about 50 mA |
  | +3V3 total | about 1.0 A, which is ≈ 0.76 A at 5 V with η ≈ 0.87 |
  | U3 LDO (SCD41 0.205 A peak, SHT45 heater 0.1 A, others) | ≈ 0.32 A |
  | U13 radar 5 V limit | 0.35 A |
  | **Sum** | **≈ 1.43 A against 1.80 A minimum trip** |

  The largest transient identified is U3 starting into about 12 µF when SENS_EN rises: up to 0.9 A (SGM2210 limit) for ≤ 50 µs. Typical load is about 0.5–0.9 A.
- **Trigger and exposure:** any coincidence of peaks above 1.80 A lasting longer than about a microsecond. Both prototypes are exposed in every supply mode, because the eFuse does not depend on the source.
- **Evidence against:**
  - only one radar is fitted, and a single radar uses one or both rails (current data missing, M5);
  - the switches are current-limited, and the firmware sequences loads and holds them off at boot.
- **Consequence:** harmless loss of function. The unit goes dark until it is replugged. Nothing is damaged, and the source is protected by its own limit.
- **Prototype test can catch it:** yes (P5 in section 5). A latch shows as TP32 (+5V) at 0 V while TP1 (VBUS) is at 5 V.
- **Smallest action:**
  - **Now:** order as is and run P5 on both units with each radar.
  - **If any trip is seen:** in the next revision, add a capacitor footprint at U15 pin 10 (1 nF gives 0.60–0.97 ms blanking by Eq. 6), and in the meantime stagger SENS_EN and RADAR_EN in firmware.
  - **Rejected:** raising ILIM through R42. It would weaken protection on the 2 A USB-A charger and raise the fault energy.

### C1: D1 green and blue current is set by VF rather than by R10/R11

- **Anchor:** D1 pins 4/5/6 on +3V3; R10 and R11 are 100 Ω (`/LED_G`, `/LED_B`); `firmware/.../led.cpp` `set_full` drives 100 % duty (DC).
- **Source:** Everlight 19-337/R6GHBHC-A01/2T, DSE-0002657 Rev. 2 (07-May-2010):
  - p.4: VF for GH and BH is 3.3 V typical and 3.9 V maximum at 20 mA; R6 is 2.0 V typical and 2.4 V maximum;
  - p.3: IF 25 mA, Pd 60 / 95 / 95 mW.
  - This copy comes from a distributor mirror (M9): https://static.mercateo.com/11/6996b3ad28464d939bc17e037ed63c99/pdf/19-337-R6GHBHC-A01-2T_eng_tds.pdf
- **Calculation:** I = (3.30 − VF − VOL) / 100 Ω. With VF of about 2.7–3.2 V at a few mA (estimate), this gives about 1–6 mA. Red is about 4 mA through R9 (330 Ω).
- **Effect:** brightness and colour balance differ between units. There is no hazard, and every rating has ≥ 4× margin.
- **Check:** on both units at 100 % duty, measure the voltage across R10 and R11 (I = V / 100 Ω) and judge the colours by eye. If a channel is too dim, the fix is a design change (drive from +5V through a transistor). Changing the resistor value gains little.

### C2: VGH and VGL each carry 2 × 1 µF, against 1 µF in Good Display's reference circuit

- **Anchor:** C22 + C27 on `/EPD_VGH` and C23 + C28 on `/EPD_VGL` (CL10A105KB8NNNC, 50 V X5R 0603).
- **Source:** `mechanical/GDEY0213B74-specification-2021-03-17.pdf`, p.29 reference circuit: one 1 µF/25 V capacitor on each of VGH and VGL.
- **Calculation (estimate):**
  - Board at 20 V: two 50 V parts at 35–50 % retention give about 0.7–1.0 µF.
  - Reference: one 25 V part at 20 V gives roughly 0.2–0.4 µF.
  - So the board has about 2–4× the reference's effective capacitance.
- **Effect:**
  - Benefit: less ripple on VGH and VGL.
  - Possible cost: slower booster ramp at every refresh, since deep sleep follows each refresh.
  - The SSD1680 limits for this were not checked, because the SSD1680 datasheet was not fetched (M6).
- **Check:** on the bench, confirm full and partial refresh complete with normal BUSY times, and read TP18 ≈ +20 V and TP20 ≈ −20 V during a full refresh. If refresh misbehaves, leave C27 and C28 unfitted, which restores the reference values.

## 3. Line-by-line verdicts

**Notes that apply to every table:**

- **Effective values** are estimates from typical class-2 MLCC behaviour. The maker curves were not obtained (M4 Samsung, M3 TDK). Every pass/fail below holds even at the pessimistic end of the stated range.
- **Temperature:** X5R ±15 % from −55 to 85 °C; X7R ±15 % from −55 to 125 °C. Indoor use stays well inside both.
- **Value, part number, supplier number and footprint agree** for every line, checked across `parts.csv`, the BOM, the CPL and the supplier records (script check: no mismatch, no missing part, no in-scope part marked DNP).
- **Lands** are adapted per part number and used consistently. They equal the maker lands where those were obtained: onsemi SOD-123, Coilcraft XAL4020, Bourns MF-FSMF, and Vishay CRCW0805-HP (G 1.00, Y 0.95, X 1.45, Z 2.90 mm). They differ from the KiCad library defaults; for example the 0402 capacitors are 0.53 × 0.55 or 0.54 × 0.60 mm against KiCad's 0.56 × 0.62 mm. C7 matches the other CL05A105KA5NQNC lines (C11, C12, C40, C41), so it is not an anomaly.

### 3.1 Capacitors

| Ref | Net / position | Highest working value (all modes) | Part as ordered | Rating margin | Effective value (est.) | Requirement and source | Verdict |
|---|---|---|---|---|---|---|---|
| C1 | +5V, U2 VIN | ≤ 5.5 V normal, ≤ 6.59 V at the OVLO maximum; ripple ≈ 0.47 A rms at 1 A out | CL21A226MAQNNNE, 22 µF ±20 %, 25 V X5R 0805, C45783 | 25 V vs 6.59 V (×3.8) | 9–12 µF at 5 V | 10 µF + 0.1 µF (TPS62932 SLUSEA4D §10.2.2.9; TI's own example has 6.9 µF effective) | Right as ordered |
| C2 | +3V3 at L1 | 3.36 V | same part | ×7 | 12–15 µF | Table 10-2 (3.3 V, 1.2 MHz): 2.2 µH, 30 µF effective typical, 10 µF minimum. Total with C5, C7, C17 and C40 is about 27–33 µF | Right as ordered |
| C3 | +5V, U3 IN | ≤ 6.59 V | CL10A106MA8NRNC, 10 µF ±20 %, 25 V X5R 0603, C96446 | ×3.8 | 3.5–5 µF | SGM2210 (Rev B.2): CIN ≥ 1 µF effective, 2.2 µF recommended | Right as ordered |
| C4 | +3V3_SENS, U3 OUT | 3.37 V | CL21A475KBQNNNE, 4.7 µF ±10 %, 50 V X5R 0805, C98192 | ×15 | 3.8–4.3 µF | SGM2210 COUT 1.5–22 µF effective. Rail total is 12.0 µF nominal (≤ 13.2 µF at +10 %) and ≥ 8 µF effective | Right as ordered |
| C5 | +3V3 at U4 pin 2 | 3.36 V, Wi-Fi bursts | CL21A226MAQNNNE | ×7 | 12–15 µF | Espressif WROOM-1 v1.4 Fig. 9-1: 22 µF + 0.1 µF at 3V3 | Right as ordered |
| C6 | +3V3 at U4 | 3.36 V | CL05B104KO5NNNC, 100 nF ±10 %, 16 V X7R 0402, C1525 | ×4.8 | ≈ 90 nF | Fig. 9-1: 0.1 µF | Right as ordered |
| C7 | +3V3 at U16 | 3.36 V | CL05A105KA5NQNC, 1 µF ±10 %, 25 V X5R 0402, C52923 | ×7 | 0.6–0.75 µF | Supply bypass; TLV803E needs no particular value | Right as ordered |
| C8 | +3V3_SENS at U5 | 3.37 V | C1525 | ×4.7 | ≈ 90 nF | SHT4x v7.3 Fig. 1 p.3: 100 nF | Right as ordered |
| C9 | +3V3_SENS near U6 | 3.37 V; SCD41 pulses 175 / 205 mA | C98192 | ×15 | 3.8–4.3 µF | SCD4x v1.7: VDD tied to VDDH, ripple < 30 mV; also inside the LDO window | Right as ordered |
| C10 | +3V3_SENS at U6 | 3.37 V | C1525 | ×4.7 | ≈ 90 nF | SCD4x Fig. 1 gives no value | Right as ordered |
| C11 | /SGP_VDD after R14 | ≤ 3.37 V | C52923 | ×7 | 0.6–0.75 µF | SGP41 v1.0 Fig. 6 p.8: 4.7 Ω + 1 µF on VDD (nominal match) | Right as ordered |
| C12 | +3V3_SENS, U7 VDDH | 3.37 V, heater pulses | C52923 | ×7 | 0.6–0.75 µF | SGP41 Fig. 6: 1 µF on VDDH | Right as ordered |
| C13 | +3V3_SENS, 3.1 mm from U8 | 3.37 V | C1525 | ×4.7 | ≈ 90 nF | BMP581 BST-BMP581-DS004-13 Fig. 26 p.48: 100 nF on VDD and 100 nF on VDDIO. Both pins are on +3V3_SENS, so C13 and C14 cover them | Right as ordered |
| C14 | +3V3_SENS, 2.5 mm from U8 | 3.37 V | C1525 | ×4.7 | ≈ 90 nF | as C13 | Right as ordered |
| C17 | +3V3 at J5 (VCI, VDDIO) | 3.36 V | CL10A105KB8NNNC, 1 µF ±10 %, 50 V X5R 0603, C15849 | ×15 | ≈ 0.9 µF | GD p.29: 1 µF, ≥ 25 V | Right as ordered |
| C18 | /EPD_VDD | ≈ 1.8 V | C15849 | ×27 | ≈ 0.95 µF | GD: 1 µF | Right as ordered |
| C19 | /EPD_VSH1 | +15 V (POR default; the driver never sends 0x04) | C15849 | ×3.3 | 0.45–0.6 µF | GD: 1 µF/25 V. A 50 V part keeps more of its value at 15 V | Right as ordered |
| C20 | /EPD_VSH2 | +5 V | C15849 | ×10 | 0.8–0.9 µF | GD: 1 µF | Right as ordered |
| C21 | /EPD_VSL | −15 V | C15849 | ×3.3 | 0.45–0.6 µF | GD: 1 µF | Right as ordered |
| C22 | /EPD_VGH | ≈ +20 V | C15849 | ×2.5 | 0.35–0.5 µF | GD: 1 µF/25 V (one part) | Right as a part; doubling with C27 is C2 |
| C23 | /EPD_VGL | ≈ −20 V | C15849 | ×2.5 | 0.35–0.5 µF | as C22 | Right as a part; see C2 |
| C24 | /EPD_VCOM | a few volts (VCOM from OTP; SSD1680 range not checked) | C15849 | ≥ ×10 | ≈ 0.9 µF | GD: 1 µF | Right as ordered |
| C25 | /EPD_3V3F (after F1) | 3.36 V; boost input ripple | CL21A475KAQNNNE, 4.7 µF ±10 %, 25 V X5R 0805, C1779 | ×7.4 | 3.3–4.0 µF | GD C4: 4.7 µF/25 V (exact match) | Right as ordered |
| C26 | /EPD_SW to /EPD_PUMP (pump) | ≈ 20 V DC plus switching | C98192 (50 V X5R 0805) | ×2.5 | 1.4–2.1 µF | GD C3: 4.7 µF/25 V. Value kept, rating raised, so more capacitance is retained at 20 V | Right as ordered |
| C27 | /EPD_VGH, second part | ≈ +20 V | C15849 | ×2.5 | 0.35–0.5 µF | not in the reference | Right as a part; see C2 |
| C28 | /EPD_VGL, second part | ≈ −20 V | C15849 | ×2.5 | 0.35–0.5 µF | not in the reference | Right as a part; see C2 |
| C30 | +3V3_SENS, 2.3 mm from U11 | 3.37 V | C1525 | ×4.7 | ≈ 90 nF | ICS-43434 recommendation not obtained (M7) | Right as ordered; requirement unverified |
| C31 | +3V3_SENS, 2.9 mm from U12 | 3.37 V | C1525 | ×4.7 | ≈ 90 nF | VEML6031X00 doc 80007 Rev 1.4 p.6: "≥ 100 nF and placed close to the VDD pin" | Right as ordered |
| C32 | /CC_SENSE (ADC IO1) | 0.85 V at 3 A; ≤ 1.1 V normal; 2.6 V if CC is shorted to VBUS | C1525 (16 V) | ×6 | ≈ 95 nF | τ ≈ 5 ms with about 51 kΩ. A 1 ms PD BMC burst moves CC_SENSE by ≲ 0.1 V (est.), inside the firmware windows | Right as ordered |
| C34 | +5V, U13 IN | ≤ 6.59 V | CL05B104KB54PNC, 100 nF ±10 %, 50 V X7R 0402, C307331 | ×7.6 | ≈ 95 nF | TPS25200 SLVSCJ0F: ≥ 0.1 µF at IN | Right as ordered |
| C35 | /RADAR_5V, U13 OUT | ≤ 5.55 V (U13 output clamp 5.25–5.55 V) | CL21A226MAQNNNE (25 V) | ×4.5 | 9–12 µF | No value mandated. Start-up current ≈ 22 µF × 5 V / 2.05–3.2 ms ≈ 35–55 mA | Right as ordered |
| C37 | +5V at U2 | ≤ 6.59 V | C307331 | ×7.6 | ≈ 95 nF | TPS62932: 0.1 µF HF bypass | Right as ordered |
| C38 | /BUCK_BST to /BUCK_SW | ≈ 5 V (internal driver supply) | C1525 (16 V X7R) | ×3 | ≈ 90 nF | TPS62932: 0.1 µF, ≥ 16 V, X5R or better | Right as ordered |
| C39 | /BUCK_SS | ≤ about 1 V | CL05B103KB5NNNC, 10 nF ±10 %, 50 V X7R 0402, C15195 | ≫ | 10 nF | ≥ 6.8 nF; tSS = 1.45 ms | Right as ordered |
| C40 | +3V3, U14 IN | 3.36 V | C52923 | ×7 | 0.6–0.75 µF | TPS25200: ≥ 0.1 µF | Right as ordered |
| C41 | /RADAR_3V3, U14 OUT | ≤ 3.36 V | C52923 | ×7 | 0.6–0.75 µF | no value mandated | Right as ordered |
| C42 | /VBUS to /IN_PAIR (series with C46) | Each part can see the full VBUS if leakage splits it unevenly: 5.5 V normal, 8.1–9.4 V hot-plug peak (sim), 28 V misuse | C2012X7R1H475KT0A0S (TDK), 4.7 µF ±10 %, 50 V X7R 0805, C49296963, land 0.88 × 1.20 mm at 1.86 mm pitch | ×5.3 at 9.4 V; ×1.8 at 28 V | 4.2–4.6 µF each, pair ≈ 2.2 µF | TPS25947 §8.3.1: CIN ≥ 0.1 µF, rated ≥ 2 × VIN. The pair gives 100 V; one shorted part leaves the other in place | Right as ordered; the part number is unverified at TDK (M3) |
| C43 | /SLEW_CAP (dVdt, through R43) | dVdt pin is internally limited (a few volts) | C15195 | ≫ | 10 nF | CdVdt (pF) = 2000 / SR, so 0.2 V/ms. "For CdVdt > 10 nF, TI recommends … 100 Ω": R43 is fitted | Right as ordered |
| C44 | +5V, 3.2 mm from U15 OUT | ≤ 6.59 V | C98192 | ×7.6 | 3.5–4.0 µF | TPS25947: COUT ≥ 1 µF close to the device | Right as ordered |
| C45 | /USB_DAMP to /DAMP_PAIR | ≤ VBUS (peaks as C42) | C49296963 | as C42 | as C42 | Damping branch: 0.5 Ω vs √(L/C) ≈ 0.46–0.65 Ω for a 1 µH cable | Right as ordered; M3 |
| C46 | /IN_PAIR to GND | as C42 | C49296963 | as C42 | as C42 | as C42 | Right as ordered; M3 |
| C47 | /DAMP_PAIR to GND | as C45 | C49296963 | as C42 | as C42 | as C45 | Right as ordered; M3 |
| C48 | /EN (ESP32 CHIP_EN) | 3.36 V | C15195 | ×15 | 10 nF | Espressif v1.4 §9 p.40: RC "usually R = 10 kΩ and C = 1 µF … adjusted based on the power-up timing". The departure is justified by U16: TLV803E SLVSES2J, delay variant A, 130 / 200 / 270 ms | Right as ordered (departure explained) |

Total VBUS-side capacitance is 4.7 µF nominal. An 8 kV / 150 pF ESD charge raises VBUS by only about 0.26 V across it. C29, C33 and C36 do not exist in this design.

### 3.2 Inductors

| Ref | Net | Highest working value | Part as ordered | Rating and margin | Effective value | Requirement and source | Verdict |
|---|---|---|---|---|---|---|---|
| L1 | /BUCK_SW to +3V3 | ≤ 1.0 A average (bound); ripple 0.43 A p-p at 5 V and 0.62 A at 6.59 V; fault peak ≤ high-side limit of 2.8–4 A | XAL4020-222MEC, 2.2 µH ±20 %, C3151182; land 0.98 × 3.40 mm at 2.37 mm pitch (equals Coilcraft's) | Isat 5.6 A (30 % drop) > 4 A maximum limit; Irms 4.0 A (20 °C rise); DCR 35.2 / 38.7 mΩ | ≈ 2.2 µH at ≤ 1.3 A | TPS62932 Table 10-2: 2.2 µH at 1.2 MHz; Isat ≥ IHS_LIMIT maximum. Coilcraft Doc 806 (revised 02/25/26) | Right as ordered |
| L2 | /EPD_3V3F to /EPD_SW | Peak set by the SSD1680 through R19; reference class 500 mA | SWPA4030S470MT, 47 µH ±20 %, C54731; land 1.10 × 3.70 mm at 3.00 mm pitch (supplier record 1.2 × 4.0 mm at 3.05 mm) | LCSC listing "720 mA … 950 mA" (Sunlord document not obtained) | — | GD p.29: 47 µH, Io 500 mA | Right as ordered by value, part number and supplier number; rating, DCR and land unverified (M2) |

### 3.3 Diodes

| Ref | Net (A → K) | Highest working value | Part as ordered | Rating and margin | Polarity / rotation / land | Verdict |
|---|---|---|---|---|---|---|
| D1 | anodes 4/5/6 on +3V3; cathodes 1 B, 2 R, 3 G through R11/R9/R10 to IO23/IO22/IO21 | IF red ≈ 4 mA, green and blue 1–6 mA (DC at 100 % duty); VR ≈ 0 V | 19-337/R6GHBHC-A01/2T, C264519 | IF 25 mA; Pd 60/95/95 mW; VR 5 V; ESD HBM 2000/150/150 V (green and blue are ESD-sensitive) | Everlight Rev 2 p.2: 1 B−, 2 R−, 3 G−, 4 B+, 5 R+, 6 G+, which matches `nets.csv`. Board −90° and CPL 270° use the same zero orientation as the supplier record. Board land equals the supplier record (0.55 × 0.40 and 0.70 × 0.50 mm), close to Everlight's 0.6 mm wide pads | Right as ordered; C1 |
| D2 | /EPD_SW → /EPD_VGH | VR ≈ 20 V while Q1 is on; peak IF ≤ inductor peak, average a few mA | MBR0530T1G, C82046 | VRRM 30 V (×1.5); IF(AV) 0.5 A; IFSM 5.5 A; VF 0.43 V at 0.5 A (onsemi Rev 9) | pad 1 = K. Land 0.91 × 1.22 mm at 3.27 mm equals the onsemi SOD-123 footprint. CPL rotation matches the supplier record orientation | Right as ordered (GD: ≥ 30 V, ≥ 500 mA, VF ≤ 430 mV) |
| D3 | /EPD_PUMP → GND | VR ≈ 20 V | MBR0530T1G | ×1.5 | as D2 | Right as ordered |
| D4 | /EPD_VGL → /EPD_PUMP | VR ≈ 20 V | MBR0530T1G | ×1.5 | as D2 | Right as ordered |
| D5 | GND → +5V | VR ≤ 6.59 V; forward only in turn-off kicks | MBR0530T1G | ×4.5; IR ≤ 20 µA at 15 V, 25 °C | as D2 | Right as ordered (TPS25947 §8.4: Schottky from OUT to GND recommended) |
| D6 | +3V3 → +5V | VR 1.7 V nominal, ≤ 3.3 V; forward only at power-down or in faults (keeps +3V3 ≤ +5V + VF) | PMEG3020EP,115, C513108; land 2.1 × 1.4 mm at 4.4 mm pitch | Nexperia data not obtained (M1) | pad 1 = K = +5V. CPL 90° turns the supplier SMAF record (pad 1 on the left, lead span 4.7 mm) to pad 1 at the bottom, as on the board | Polarity and rotation right; ratings and land unverified (M1) |
| U1 (TVS array, for completeness) | pin 1 /USB_DN, pin 2 /USB_DP, pin 3 GND | ≤ 3.6 V | TPD2E2U06QDCKRQ1, C915089 | VRWM 5.5 V; 1.5 pF (SLLSEJ9E) | pins match Table 5-1. Orientation is fixed in `ORDER.md` | Right as ordered |

### 3.4 Fuse

| Ref | Net | Highest working value | Part as ordered | Rating and margin | Verdict |
|---|---|---|---|---|---|
| F1 | +3V3 → /EPD_3V3F (boost input only; VCI and VDDIO bypass it) | ≤ about 30 mA average (est.; panel 3.5 mA typical at 3.0 V, spec p.10) at 3.36 V | MF-FSMF010X-2, C210355; land 0.70 × 1.00 mm at 1.70 mm (equals Bourns) | Vmax 15 V (×4.5); Ihold 0.10 A, derating to 0.08 A at 40 °C and 0.07 A at 50 °C (≥ 2.5×); Itrip 0.30 A; R 0.9–6 Ω; tripped dissipation 0.5 W (Bourns Rev. K) | Right as ordered. A departure from GD (no fuse there) with a net benefit: a shorted Q1 draws ≈ 0.8 A and trips F1 within 1 s. Without F1, about 1.1–1.5 A would heat R19 to 2.7–5 W |

### 3.5 Resistors that set a limit

| Ref | Net | Function and value set | Part as ordered | Dissipation / rating | Verdict |
|---|---|---|---|---|---|
| R1, R2 | /CC1, /CC2 → GND | Rd. Effective 4.98 kΩ (∥ 205 kΩ) inside 4.59–5.61 kΩ | 0402WGF5101TCE, 5.1 kΩ 1 %, C25905 | ≤ 5 mW | Right as ordered |
| R26, R27 | /CC1, /CC2 → /CC_SENSE | Ratio 0.512. vRd windows 128–313 / 359–594 / 671–1045 mV, consistent with firmware 108–328 / 338–621 / 630–1078 mV | 100 kΩ 1 %, C25741 | µW | Right as ordered |
| R3, R4 | +3V3 → /BUCK_FB → GND | VOUT 3.307 V (3.255–3.360 V with VFB 788–812 mV and 0.1 %) | PTFR0402B470RP9 C478872; PTFR0402B150RP9 C2693064; 0.1 % | 13.3 and 4.3 mW (rating not obtained, M8) | Right as ordered. A departure from TI's 31.3 k / 10 k (Table 10-2) with the same ratio. Cost ≈ 18 mW. Benefits: a 5.3 mA minimum load that absorbs D6 reverse leakage, which the buck cannot sink in PFM, and a clear unpowered check (P1). Changing it was considered and rejected |
| R9 | /LED_R → D1 RK | ≈ 4 mA | 0402WGF3300TCE, 330 Ω, C25104 | < 1 mW | Right as ordered |
| R10, R11 | /LED_G, /LED_B | 1–6 mA, set by VF | 0402WGF1000TCE, 100 Ω, C25076 | ≤ 4 mW | Right as ordered; C1 |
| R12, R13 | +3V3_SENS → SDA, SCL | Sink current 1.5 mA | 2.2 kΩ, C25879 | — | Right as ordered (SHT4x Table 4: Rp ≥ 390 Ω at VDD ≥ 1.62 V) |
| R14 | +3V3_SENS → /SGP_VDD | RC element with C11 | 0402WGF470KTCE = 4.7 Ω (supplier record C25121 confirms) | ≪ 1 mW | Right as ordered (SGP41 Fig. 6) |
| R15, R21 | RADAR_EN, SENS_EN → GND | Hold the load switches and the LDO off at boot | 100 kΩ, C25741 | 33 µA | Right as ordered (TPS25200 EN on ≥ 1.9 V maximum) |
| R18 | /EPD_GDR → GND | Q1 off when the driver is off | RC0603FR-071ML, 1 MΩ, C105578 | µW | Right as ordered (GD R1 = 1 MΩ) |
| R19 | /EPD_RESE → GND | Boost current sense | CRCW08052R20FKEAHP, 2.2 Ω 1 %, C2078808; Vishay land | ≤ about 55 mW average (est.) against 0.5 W | Right as ordered (GD R2 = 2.2 Ω, ≥ 0.05 W) |
| R28 | /RADAR_ILIM → GND | U13 limit 241 / 293 / 350 mA (SLVSCJ0F Eq. 1, R in kΩ) | 330 kΩ 1 %, C25778 | µW | Right as ordered; adequacy against radar current unverified (M5) |
| R32, R33 | /ILIM_3V3 → GND | 248 kΩ combined, U14 limit 331 / 390 / 454 mA. Fails low: R33 missing gives 241–350 mA, R32 missing gives 58–137 mA | 330 kΩ C25778 ∥ 1 MΩ C26083 | µW | Right as ordered; adequacy unverified (M5) |
| R44, R34, R35 | /VBUS → /UV_MID → /IN_UV → GND | UVLO 4.275–4.419 V rising, 3.89–4.03 V falling. Pin at 1.38 V at 5 V. Top resistance 392 kΩ ≥ 350 kΩ (TPS25947 note 2) | RT0402BRD07196KL ×2 C852585, RT0402BRD07150KL C852538, 0.1 % | µW | Right as ordered |
| R36, R37 | /VBUS → /IN_OV → GND | OVLO 6.17–6.59 V rising (6.36 V nominal), about 5.6–6.0 V falling. Margin ≥ 0.67 V over USB vSafe5V maximum of 5.5 V. Response 1.2 µs | 43 kΩ C8329, 10 kΩ C25744, 1 % | µW | Right as ordered |
| R38, R39 | +5V → /PG_SENSE | PG 4.27–4.42 V rising, 3.88–4.03 V falling, ≥ TPS62932 VIN minimum of 3.8 V | 26.1 kΩ C728557, 10 kΩ C190095, 0.1 % | µW | Right as ordered |
| R40, R41 | +5V → /BUCK_EN | 1.76 V at PG release (≥ 1.28 V maximum threshold); 2.72 V at 6.59 V (≤ 5.5 V recommended, 6 V absolute) | 47 kΩ C25792, 33 kΩ C25779 | µW | Right as ordered |
| R42 | /IN_LIM → GND | ILIM 1.80 / 2.03 / 2.20 A, inside the 549–6650 Ω range. Open or shorted ILM pin fails safe (off) | 0402WGF1651TCE, 1.65 kΩ, C25869 | µW | Right as ordered; B1 |
| R43 | /IN_SLEW → /SLEW_CAP | Series 100 Ω for CdVdt ≥ 10 nF | 100 Ω, C25076 | µW | Right as ordered |
| R45, R46 | /VBUS → /USB_DAMP | Damping, 0.5 Ω combined. Per plug-in: ≈ 2 A and ≈ 4 W peak per resistor, 20–45 µJ total (sim) | CRCW08051R00FKEAHP, 1 Ω, C313850; Vishay land | 0.5 W (P70), pulse-rated (CRCW-HP doc 20043) | Right as ordered |
| R51, R52 | radar UART series | Back-feed into an unpowered radar ≤ about 8.5 mA (est.); clamp current into the ESP32 ≤ about 4 mA from 5 V logic | 330 Ω, C25104 | ≤ 25 mW short-term | Right as ordered (radar input tolerance unverified, M5) |
| R53 | /EN to /RESET | C48 discharge ≤ 10 mA for about 3 µs; EN 0.105 V with SW1 pressed | 330 Ω, C25104 | — | Right as ordered |
| R6 | +3V3 → /EN | τ = 100 µs with C48 | 10 kΩ, C25744 | — | Right as ordered (Espressif 10 kΩ) |

R7, R8, R20, R22, R25, R29, R30 and R47 are pull-ups, straps and series damping that set no limit. They were not assessed.

## 4. Datasheet findings: matches, gaps and rejected options

| Document | Finding |
|---|---|
| **TI TPS25947, SLVSFC9C (May 2026)** | **Matches:**<br>• IN abs max 28 V; recommended 2.7–23 V; IN slew ≤ 100 V/µs rising and ≤ 10 V/µs falling. The simulated hot-plug edge is a few V/µs.<br>• EN/UVLO, OVLO and PGTH abs max 6.5 V. The PGTH and BUCK_EN levels are within limits.<br>• UVLO/OVLO thresholds 1.183/1.20/1.223 V rising and 1.076/1.09/1.116 V falling; tOVLO 1.2 µs.<br>• Eq. 5 and the ILIM table; CdVdt = 2000/SR and the 100 Ω note.<br>• §8.3.1/§8.4: CIN ≥ 0.1 µF, COUT ≥ 1 µF, Schottky at OUT recommended, input TVS optional (not fitted, acceptable at the 8–9.4 V peaks).<br>• Note 2: pull-up ≥ 350 kΩ; 392 kΩ used.<br>**Rejected as a finding:** the EN/UVLO pin would reach 6.5 V at VBUS ≈ 23.5 V. This only happens with a source above the device's own 23 V recommended range, and the 392 kΩ series resistance limits the pin current as note 2 intends.<br>**B1:** ITIMER open means minimum delay, and the L variant latches. |
| **TI TPS62932, SLUSEA4D (Aug 2022)** | **Matches:**<br>• VIN 3.8–30 V, abs max 32 V; EN rising maximum 1.28 V; VFB 788–812 mV.<br>• SS ≥ 6.8 nF; BST 0.1 µF ≥ 16 V.<br>• Table 10-2: 2.2 µH; 30 µF typical and 10 µF minimum effective output capacitance.<br>• CIN 10 µF + 0.1 µF; Isat ≥ IHS_LIMIT maximum of 4 A.<br>• Frequency foldback gives 98 % maximum duty (§9.3.9), so dropout is no concern above the PG falling point.<br>**Departure:** RFB 470/150 Ω instead of 31.3 k/10 k, explained above. |
| **TI TPS25200, SLVSCJ0F (Jul 2025)** | **Matches:**<br>• IN recommended 2.5–6.5 V, abs max 20 V; output clamp 5.25–5.55 V; own OVLO 6.8–8.45 V.<br>• Eq. 1 current limits (R in kΩ, result in mA), checked against the table (33 k gives 2952 mA nominal; 150 k gives 647 mA).<br>• ≥ 0.1 µF at IN; rise time 2.05–3.2 ms.<br>**Rejected:** the U15 OVLO upper tolerance of 6.59 V is 90 mV above U13's recommended maximum. This occurs only in misuse and stays far below the 20 V absolute maximum. |
| **TI TLV803E, SLVSES2J** | VIT− accuracy ±2 % maximum; hysteresis 1.2 % typical; delay variant A 130/200/270 ms. Margin from the +3V3 minimum (3.255 V) to 3.06 V is about 0.2 V. |
| **TI TPD2E2U06-Q1, SLLSEJ9E (Oct 2022)** | VRWM 5.5 V; 1.5 pF; pins IO1/IO2/GND = 1/2/3. Matches the board. |
| **Espressif ESP32-C6-WROOM-1/1U v1.4** | **Matches:** VDD33 3.0–3.6 V; supply ≥ 0.5 A; Fig. 9-1 shows 22 µF + 0.1 µF (C5, C6).<br>**Departure:** §9 EN RC 10 kΩ/1 µF; C48 is 10 nF, justified by U16. |
| **SGMICRO SGM2210, Rev B.2 (Oct 2025)** | 300 mA output; current limit 550–900 mA; VIN abs max 22 V; CIN ≥ 1 µF effective; COUT 1.5–22 µF effective. All met. |
| **Sensirion SHT4x v7.3, SCD4x v1.7, SGP41 v1.0** | **Matches:** SHT4x Fig. 1: 100 nF; SGP41 Fig. 6: 4.7 Ω + 1 µF on VDD and 1 µF on VDDH; SGP41 abs max 3.6 V against 3.37 V; SCD41 175/205 mA peak and ripple < 30 mV.<br>**Gap:** SCD4x gives no capacitor value. |
| **Bosch BMP581, BST-BMP581-DS004-13** | Fig. 26 (p.48): 100 nF on each of VDD and VDDIO. Matches C13 and C14. |
| **Vishay VEML6031X00, doc 80007 Rev 1.4 (18-Dec-2025)** | p.6: ≥ 100 nF close to VDD. Matches C31. |
| **Vishay CRCW-HP e3, doc 20043 (17-Mar-2026)** | CRCW0805-HP: 0.5 W, pulse-proof; reflow land G 1.00, Y 0.95, X 1.45, Z 2.90 mm. Equals R19, R45 and R46. |
| **onsemi MBR0530, Rev 9 (Oct 2024)** | VRRM 30 V; IF(AV) 0.5 A; IFSM 5.5 A; VF 0.375 V at 0.1 A and 0.43 V at 0.5 A; IR 130 µA at 30 V and 20 µA at 15 V (25 °C); TJ maximum 125 °C; land 0.91 × 1.22 mm at 3.27 mm, pin 1 = K. Matches. |
| **Bourns MF-FSMF, Rev. K** | **Matches:** MF-FSMF010X: 15 V; Ihold 0.10 A; Itrip 0.30 A; Imax 40 A; R 0.9–6 Ω; tripped Pd 0.5 W; Ihold derating table; land 0.70 × 1.00 mm at 1.70 mm.<br>**Gap:** tripped surface temperature not stated (it is a fault state only). |
| **Coilcraft XAL4000, Doc 806 (revised 02/25/26)** | XAL4020-222: Isat 5.6 A; Irms 4.0 and 5.5 A; DCR 35.2/38.7 mΩ; land matches. |
| **Everlight 19-337/R6GHBHC-A01/2T, DSE-0002657 Rev 2 (2010), distributor mirror** | **Matches:** pinout and absolute maximum ratings.<br>**Gap:** VF at low current is only in the curves, which were not digitized (C1).<br>**Note:** green and blue ESD rating is 150 V HBM, so they need careful handling. |
| **Good Display GDEY0213B74 spec (2021-03-17)** | **Matches the p.29 reference:** L 47 µH/500 mA; 4.7 µF/25 V pump and input capacitors; 1 µF/25 V elsewhere; R 1 MΩ and 2.2 Ω; MBR0530 (≥ 30 V, ≥ 500 mA, VF ≤ 430 mV); Si1308EDL.<br>**Departures:** 50 V parts (benefit); F1 (benefit); doubled VGH/VGL capacitance (C2).<br>p.10: VCI 2.2–3.7 V, abs max 4.0 V. |
| **Not obtained** | Nexperia PMEG3020EP, Sunlord SWPA4030S, TDK C2012X7R1H475KT0A0S, Samsung DC-bias curves, TDK ICS-43434, HiLink LD2412/LD2410S, SSD1680, RESI PTFR0402, UniOhm 0402WGF, Yageo RT/RC. See section 6. |

## 5. Hazards, fault classes, prototype exposure and checks

**What bounds harm:**

- **Downstream of U15:**
  - a hard fault latches U15 off within microseconds;
  - a resistive fault below the trip point is bounded by the 1.80–2.20 A threshold, about 10–12 W at 5 V;
  - the panel boost is bounded by F1 (0.30 A trip, then about 0.5 W while tripped);
  - the radar rails by the TPS25200 limits and thermal shutdown;
  - the sensor rail by the SGM2210 limit (550–900 mA).
- **Upstream of U15:** only the source limit applies (≤ 3 A). Every capacitor there is in a series pair, so a single shorted part does not short VBUS.
- **When exposure begins:** at the first supervised bench power-up. Unattended exposure starts only after a later release.

**Fault classes in scope:**

| Class | Cases | Outcome |
|---|---|---|
| Intended use | none of the parts in scope exceeds a rating | B1 is a margin item; C1 and C2 are quality items |
| Assembly defects (single) | **R3 open, or the U2 FB joint open:** the buck drives +3V3 to about +5V, beyond the ESP32 (3.6 V) and the panel VCI absolute maximum (4.0 V) | Contained loss of one unit (module and panel). Caught by P1 |
| | **D6 reversed:** +5V feeds +3V3 at about 4.7 V before the buck starts | Same consequence. Caught by P2 |
| | **D5 reversed:** shorts +5V | U15 latches; harmless. Optional P3 |
| | **D1 to D4 rotated** | Wrong LED colours or no panel; harmless, and F1 bounds the boost |
| | **R42 open or shorted, or a UV/PG divider part open** | U15 stays off (harmless) |
| | **R36 open** | OVLO is lost. Latent; matters only with an overvoltage source; cannot be tested with a multimeter |
| Shared defects (both units) | CPL rotations for D1 to D6 are consistent with the supplier records | No shared placement error found. B1, C1 and C2 are design-level and affect both units |
| Foreseeable misuse | non-compliant source up to 28 V: OVLO blocks; VBUS capacitors are 2 × 50 V in series; the OVLO pin reaches only 5.3 V at 28 V | Covered |
| | computer port | Classified as Default by CC; power policy applies (firmware) |
| | 1.5 A source | Radar denied by firmware |
| Random failures | one shorted MLCC on VBUS | Its series partner holds |
| | MLCC short on +5V | U15 latches |
| | Q1 short | F1 trips |
| | shorted damping parts | Two faults needed |

**Shared mechanical cause considered:** C42 and C46 sit 2.2 mm apart, as do C45 and C47 (3.6 mm). Both pairs lie along X, 2.5–6.5 mm from the bottom edge and 7–19 mm from J1.

- One bend could crack both parts of a pair, but a VBUS short would also need two low-resistance cracks.
- `ORDER.md` keeps panel tabs out of the 28–57 mm span of the bottom edge, which covers these capacitors, and J1 is anchored by four soldered shell legs.
- This is not raised as a finding: no primary source was read for an orientation rule. The mechanical arrangement is worth a look before unattended release.

**Multimeter-only checks.** Each states the fault it catches in time and what the result changes.

- **P1 (unpowered).** Measure resistance from TP2 (+3V3) to TP4 (GND) after the reading settles. Expect about 0.6 kΩ: R3 + R4 = 620 Ω, in parallel with about 25 kΩ through D6 and the +5V dividers.
  - Catches R3, R4 or an FB joint open.
  - A reading ≫ 1 kΩ means do not power; inspect and rework R3, R4 and U2 pin FB.
- **P2 (unpowered, diode mode).** Red probe on TP2 (+3V3), black on TP32 (+5V). Expect about 0.1–0.3 V (D6 Schottky). The U2 body-diode path in parallel reads about 0.5–0.7 V.
  - If about 0.2 V appears only with the probes swapped, D6 is reversed: do not power; rework.
- **P3 (unpowered, optional).** Red probe on TP4 (GND), black on TP32. Expect about 0.15–0.3 V, which confirms D5's orientation. If wrong, rework before power to avoid a latch at first power.
- **P4 (first power, supervised, 3 A USB-C source, no radar).** Expect:
  - TP1 ≈ TP32 ≈ 5 V;
  - TP2 3.26–3.36 V;
  - TP33 (EN) high;
  - TP3 3.3 V once SENS_EN is high;
  - TP31 ≈ TP2 (F1 drop ≪ 0.1 V);
  - during a full refresh: TP18 ≈ +20 V, TP20 ≈ −20 V, TP17/TP19 ≈ ±15 V.

  Catches a wrong VOUT, a tripped F1 or a dead boost. Any deviation stops further powering.
- **P5 (B1).** With each radar fitted, run the worst firmware state: Wi-Fi TX, SCD41 measurement, SHT45 heater, panel refresh, and SENS_EN/RADAR_EN toggled about 20 times. TP32 must stay ≈ 5 V.
  - A latch means stagger the enables in firmware and add an ITIMER capacitor footprint in the next revision.
- **P6 (C1).** Voltage across R10 and R11 at 100 % duty, plus a visual colour check on both units. The result decides whether the LED drive changes in the next revision.
- **P7 (C2).** Full and partial refresh complete with normal BUSY times on both units. If not, leave C27 and C28 unfitted.

**Prototype batch (2 units):**

- No hazard in intended use was found in scope.
- The two assembly defects that would cause damage (R3 open, D6 reversed) are caught by P1 and P2 before power.
- B1 is visible on the bench and recovered by replugging.
- Recovery from P1/P2 faults is rework of an 0402 or SOD128 part, which is practical.

## 6. Missing evidence (kept separate from defects)

| ID | What is missing | Effect | Smallest step |
|---|---|---|---|
| M1 | Nexperia PMEG3020EP data sheet (all URLs "Access Denied") | D6 VR, IF, IFSM, IR and the SOD128 land are unverified. Board land 2.1 × 1.4 mm at 4.4 mm; supplier SMAF record 1.6 × 2.0 mm at 3.92 mm (lead span 4.7 mm). Polarity is verified from the nets and CPL | Compare against Nexperia's SOD128 soldering footprint; check the cathode band in JLC's placement preview |
| M2 | Sunlord SWPA4030S data sheet (no official source found; the LCSC PDF link returned HTML) | L2 Isat, Irms, DCR and land unverified; only the LCSC listing (0.72 A / 0.95 A) | Get the Sunlord specification and confirm ≥ 0.5 A saturation |
| M3 | TDK page for C2012X7R1H475KT0A0S (HTTP 403) | Part-number validity, thickness, DC bias and land unverified. Value, voltage, X7R and 0805 decode consistently; JLC and LCSC list the part under TDK | Confirm on TDK's product page before ordering |
| M4 | Samsung DC-bias curves (HTTP 500) | Effective values are estimates; all requirements pass with margin at the pessimistic end | none needed |
| M5 | HiLink LD2412 and LD2410S supply current and I/O tolerance | Adequacy of U13 (241–350 mA) and U14 (331–454 mA), the B1 budget, and R51/R52 back-feed tolerance | Get HiLink data; measure at P5 if a current meter is available |
| M6 | SSD1680 data sheet (not fetched) | VGH/VGL capacitance limits and boost current limit through R19 (GD reference followed) | Read the SSD1680 capacitor and booster sections; P7 |
| M7 | TDK ICS-43434 data sheet (HTTP 503) | Decoupling value for C30 unverified | Read TDK DS-000069 |
| M8 | RESI PTFR0402, UniOhm 0402WGF and Yageo RT0402/RC0603 data sheets | Power and voltage ratings assumed typical for their size; all dissipations ≤ 13 mW | none needed |
| M9 | Everlight document only from a distributor mirror (Rev 2, 2010); everlight.com URLs failed | Pinout and ratings taken from that copy | Compare with a current Everlight revision |
| M10 | No measurements; board not yet built | Everything above is derived from design data | Run P1–P7 |

**Other limits:** the radar firmware behaviour (enable order) and SSD1680 OTP voltages were taken from the supplied firmware and panel specification, not measured. The OVLO and UVLO function cannot be checked without an adjustable supply.

## 7. Sources

- TI: https://www.ti.com/lit/ds/symlink/tps25947.pdf (SLVSFC9C), https://www.ti.com/lit/ds/symlink/tps62932.pdf (SLUSEA4D), https://www.ti.com/lit/ds/symlink/tps25200.pdf (SLVSCJ0F), https://www.ti.com/lit/ds/symlink/tlv803e.pdf (SLVSES2J), https://www.ti.com/lit/ds/symlink/tpd2e2u06-q1.pdf (SLLSEJ9E)
- Espressif: https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf (v1.4)
- SGMICRO: https://www.sg-micro.com/rect/assets/6bb1abb1-c17e-4934-9e77-2645d4f07767/SGM2210.pdf (Rev B.2)
- Sensirion: https://sensirion.com/resource/datasheet/sht4x (v7.3), .../scd4x (v1.7), .../sgp41 (v1.0)
- Bosch: https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf
- Vishay: https://www.vishay.com/docs/80007/veml6031x00.pdf, https://www.vishay.com/docs/20043/crcwhpe3.pdf
- onsemi: https://www.onsemi.com/download/data-sheet/pdf/mbr0530t1-d.pdf
- Bourns: https://www.bourns.com/docs/Product-Datasheets/mf-fsmf.pdf
- Coilcraft: https://www.coilcraft.com/pdfs/xal4000.pdf. The product and files pages returned a Cloudflare challenge.
- Everlight (mirror): https://static.mercateo.com/11/6996b3ad28464d939bc17e037ed63c99/pdf/19-337-R6GHBHC-A01-2T_eng_tds.pdf
- Calculations: `scratch/calc/hotplug.py`, `scratch/inventory.txt`; text extracts in `scratch/text/`; rendered pages in `scratch/img/`.
