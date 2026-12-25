# Blind review result: ClimaSense rev 2.0, parts review

Area of review: every capacitor, inductor and diode, the fuse, and the resistors that set a limit.
Candidate: this folder (`7abf7c8f`). Date: 2026-12-25. Reviewer: the assigned blind-review agent.

## 0. Statements made before the assessment

- **Inherited hints: none.** The parent message only named the brief. The harness loaded the project's `AGENTS.md` automatically; it holds process rules only, with no engineering content. All engineering statements about intended use come from the supplied `CONTEXT.md`, for example that IO2 will later measure USB current and switch the unit off, that use is supervised on a bench, and that a multimeter is the only instrument.
- **Isolation.** I did not open parent or sibling folders, the project guide, the repository or its history, or other reports. I read only the supplied files and public maker or supplier documents.
- **Process disclosure.** The first download batch (TI, onsemi, Nexperia, Bourns, Vishay) used `curl -A "Mozilla/5.0"`. That user-agent string may count as browser impersonation under the working rules. All later requests used curl's default user agent. Requests carried only part numbers or document names. There were no logins, accounts, uploads or installs.
- **Files.** No supplied file was changed and nothing was committed. Downloads and scripts are under `scratch/`, with each download in its own folder.

## 1. Result in brief

| Priority | Count | Findings |
|---|---|---|
| A (credible hazard; failure in intended use; absolute maximum exceeded; wrong pin, polarity, rotation or land) | **0** | none |
| B (margin, yield, lifetime) | **2** | F-1: C49 adds delay to the ILM current limit. F-2: R36 is below TI's reverse-polarity recommendation. |
| C (quality, consistency) | **4** | F-3: the IO2 state shifts the current limit. F-4: the buck FB divider impedance. F-5: the D6 supplier record is mislabelled. F-6: land sizes are inconsistent. |

- No part in the reviewed area is wrong as ordered. No absolute maximum is exceeded in any supported mode.
- All values, part numbers, LCSC numbers and footprints agree. Every diode's polarity and every land checked out.
- For the batch of 2 supervised prototypes, none of the findings needs a change before ordering.
- F-2 has a cheap correction that keeps the threshold (R36 430 kΩ, R37 100 kΩ). It can be made before ordering or before the unattended release.
- Two unpowered multimeter checks are worth doing (section 8): the D6 orientation, and reading TP34 as a free current monitor at first power-up.

## 2. Missing inputs and evidence gaps (not defects)

1. **Nexperia PMEG3020EP (D6) datasheet.** nexperia.com refused the request ("Access Denied"). The LCSC record C513108 links to an unrelated SS12F document. Missing values: VF, IR against VR and temperature, and IF(AV). Ratings used here come from the part name only (30 V, 2 A), plus the working voltage.
2. **TDK C2012X7R1H475KT0A0S (C42, C45, C46, C47).** product.tdk.com and the Farnell copy (4464535) were refused or reset. There is no DC-bias data. These parts sit in series pairs at 2.5–5.5 V each, against a 50 V rating, so the rating question is settled. Only the effective capacitance is unknown.
3. **Sunlord SWPA4030S470MT (L2).** The maker's sheet was refused. Distributor figures only: 47 µH, DCR about 0.58 Ω, current ratings 0.72 A / 0.95 A.
4. **SSD1680 boost current-sense threshold.** It is not in the panel specification. Good Display states only "Io ≤ 500 mA" for the inductor (GDEY0213B74 spec p.29). The RMS current through F1 and L2 is therefore an estimate.
5. **Radar supply currents.** HLK-LD2412 (about 90 mA typical) and HLK-LD2410S figures come only from third-party copies of the manuals.
6. **Resistor and capacitor maker datasheets not fetched.** Uniroyal 0402WGF, Yageo RT0402 and RC0603, and FH 0402B102K500NT were not fetched. Values, tolerances and the 1/16 W (0402) and 1/10 W (0603) class come from the supplier records and the part-number codes. Dissipation is under 20 mW everywhere except as noted.
7. **Samsung DC-bias and TCC curves.** These were read from the maker's weblib data (`weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=…`, saved under `scratch/dl-samsung-*`). The data served does not state the measurement conditions.
8. **Hot-plug overshoot.** This is the reviewer's own lumped estimate, not a measurement: a 5.5 V step, cable 0.5–2 µH and 0.1 Ω, with the input network as designed. There is no board, so there are no measurements (CONTEXT).
9. **ESP32-C6-WROOM-1 module datasheet.** Not fetched. The SoC datasheet v1.6 was used for pin states, pulls, I/O levels and reset timing.
10. **USB 2.0 §7.2.4.1 limit (10 µF at the device's VBUS).** Quoted from reviewer knowledge; the document was not fetched in this review.

## 3. Intended operation, modes and margins (established first)

### 3.1 Inventory relevant to the area

USB-C J1 supplies VBUS. The input network has two damped series MLCC pairs: C42+C46, and R45∥R46 → C45+C47.

The eFuse is U15, a TPS259474L. It is the circuit-breaker variant with latch-off, adjustable OVLO and PGTH. Its settings:

- UVLO divider: R44+R34 / R35.
- OVLO divider: R36 / R37.
- dVdt: R43 + C43.
- ILM: R42, with R22 → BOARD_ID (IO2) and C49.
- ITIMER: C50.
- PGTH divider from +5V: R38 / R39.
- PG drives BUCK_EN, set by R40 / R41.
- D5 is the output Schottky.

On +5V:

- The U2 TPS62932 buck (RT = GND, 1.2 MHz) feeds +3V3 through L1 XAL4020-222, with FB set by R3 / R4.
- The U3 SGM2210-3.3 LDO feeds +3V3_SENS when SENS_EN is high.
- The U13 TPS25200 feeds RADAR_5V when RADAR_EN is high (R28).

On +3V3:

- U14 TPS25200 feeds RADAR_3V3 when SENS_EN is high (R32 ∥ R33).
- F1 PTC feeds the e-paper boost: L2, Q1, R19, D2, and the D3/D4/C26 negative pump.
- D6 runs from +3V3 (anode) to +5V (cathode).
- The RGB LED D1 has its anodes on +3V3; R9, R10 and R11 go to the GPIOs.
- The TLV803EA30 supervisor (open drain, 3.08 V, 200 ms) pulls EN low through R53. EN has R6 and C48.

Fitted options:

- J6 radar: empty, LD2412 (5 V) or LD2410S (3.3 V).
- J5 panel: GDEY0213B74.

No part in the area is marked DNP.

### 3.2 Start-up and recovery (numbers from section 5)

1. **Plug-in.** VBUS overshoot is at most about 8.9 V for microseconds, or about 10.2 V without the damping branch. U15 is still off, and OVLO (6.17–6.59 V) would hold it off anyway.
2. **UVLO and insertion.** Once VBUS is above 4.34 V (4.27–4.42 V), the dVdt ramp of 0.2 V/ms takes about 25 ms to reach 5 V. Inrush is about 7 mA into about 37 µF nominal, far below ILIM.
3. **Power good.** When +5V passes 4.33 V, PG releases BUCK_EN, which rises to 0.4125 × V(+5V), about 2.1 V. The buck soft-starts in about 1.45 ms to 3.353 V.
4. **Reset release.** When +3V3 passes about 3.12 V (VIT+), the TLV803E releases EN after 130–270 ms. The ESP32-C6 needs at least 50 µs (tSTBL and tRST, Table 2-15, p.31).
5. **Firmware start-up.**
   - Firmware reads IO2 twice: with the pull-up, then with the pull-down (board.cpp:247–268). It leaves IO2 as an input with the pull-down enabled.
   - For rev 2.0 it parks the switched signals and turns the loads off (board.cpp:306–325, load_interlock.h).
   - SENS_EN later enables U3 and U14; RADAR_EN enables U13.
6. **Recovery.**
   - An overload above ILIM latches U15 off after ITIMER. Recovery needs a replug.
   - OVLO recovers by itself below 5.78 V.
   - F1 resets after the fault is removed and power is cycled.
   - The planned firmware shutdown (IO2 driven high, CONTEXT) uses the same latch.

### 3.3 Highest voltage and current per rail and mode

| Rail | Normal running (all loads) | Start-up / hot plug | Faults, misuse | Firmware settings that matter |
|---|---|---|---|---|
| VBUS | 4.75–5.5 V. ≤ ILIM 2.02 A (1.82–2.22 A); legitimate peak about 0.7–0.8 A, short transients to about 1.5 A | ≤ 8.9 V for µs (≤ 10.2 V undamped) | Defective source: up to U15 IN abs max 28 V, with U15 held off by OVLO. Reverse polarity only by misuse (U15 limit −15 V) | IO2 state shifts ILIM (F-3) |
| +5V | ≤ 5.5 V. Above that U15 turns off at OVLO, so the worst steady value is ≤ 6.59 V | 0 → 5 V in 25 ms | Overload: latch-off after 0.60–0.97 ms (+ up to about 1.8 ms, F-1) | — |
| +3V3 | 3.29–3.42 V. Load ≤ about 0.5 A | OVP 115 % → ≤ 3.86 V transient | Buck current limit 2.8–4.0 A | — |
| +3V3_SENS | ≤ 3.37 V | — | LDO limit 550–900 mA | SENS_EN |
| RADAR_5V | ≤ 5.5 V (clamped 5.25–5.55 V) | — | ≤ 350 mA (U13) | RADAR_EN |
| RADAR_3V3 | ≤ 3.42 V | — | ≤ 454 mA (U14) | SENS_EN |
| EPD_3V3F | ≤ 3.42 V, a few mA mean | — | Q1 short: about 0.8–0.9 A until F1 trips, then about 0.15 A | — |
| EPD rails | VGH +20 V, VGL −20 V, VSH1 +15 V, VSL −15 V, VSH2 ≤ +15 V, VDD about 1.8 V, VCOM a few volts negative. SW node 0 → about 20.4 V; PUMP node −20 → +0.4 V | — | Open VGH (panel not seated) bounded by F1 (section 7) | The driver does not set 0x03/0x04, so the panel's OTP defaults apply (display/src/ssd1680.cpp) |
| LED | Red ≤ 5.2 mA; green and blue ≤ 9.2 mA | — | — | LEDC 4 kHz, inverted output (led.cpp) |

## 4. Findings

### F-1 (B): C49 (100 nF on BOARD_ID) slows the TPS25947 ILM current limit through R22

- **Anchor.**
  - C49 (`hardware/parts.csv:45`, `pads.txt:132`): net /BOARD_ID, at (10.5, 6.6) next to U4 pin 27 = IO2.
  - R22 (`parts.csv:78`, `pads.txt:306`): /BOARD_ID to /IN_LIM.
  - R42 (`parts.csv:95`, `pads.txt:357`): /IN_LIM to GND.
  - U15 pin 9 (ILM).
  - Firmware: `pins.h:17`, `board.cpp:247–268`.
- **Source.** TI SLVSFC9C (Oct 2020, revised May 2026), https://www.ti.com/lit/ds/symlink/tps25947.pdf:
  - Note in §7.3.6, p.35: "The ILM pin is sensitive to capacitive loading … parasitic capacitive loading on the ILM pin is < 50pF for stable operation". The same note appears on p.43, and in the layout guide, p.63.
  - Eq. 5, p.30: R_ILM = 3334 / I_LIM.
  - Electrical characteristics, p.10: G_IMON 165/182/200 µA/A, I_SC 201 % of I_LIM, I_FT 22.2 A, I_ITIMER 1.8–2.5 µA, ΔV_ITIMER 1.51–1.741 V.
  - §7.3.5.2 p.30 (circuit breaker) and §7.3.5.4 p.33 (fast trip).
- **Calculation.**
  - The static limit is 3334 / 1650 = 2.02 A.
  - For a current step, C49 first holds BOARD_ID, so ILM sees 1650 ∥ 4700 = 1221 Ω. The trip current is then 2.73 A. It relaxes to 2.02 A with τ = 100 nF × (4.7 k + 1.65 k) ≈ 0.64 ms (0.56 ms with the IO2 pull-down on). That is a pole at 251 Hz and a zero at 339 Hz.
  - Worst case, starting from no load, an overload of 2.05 A reaches the threshold after about 1.85 ms, 2.2 A after 0.74 ms, and 2.5 A after 0.19 ms. Above 2.73 A there is no delay.
  - ITIMER blanking (0.60–0.97 ms) starts only after that.
  - If the 2× scalable fast trip compares the ILM voltage, it sits near 5.5 A instead of 4.0 A for the first ~0.6 ms. TI does not describe how it is derived.
  - The fixed 22.2 A fast trip, thermal shutdown and latch-off are not affected.
- **Trying to disprove it.**
  - TI's 50 pF limit addresses capacitance directly on the pin. Here 4.7 kΩ isolates C49, and the pin sees only short traces (R22 and R42 are within 5 mm of U15).
  - A pole–zero pair 1.35× apart adds at most about 9° of phase to the start-up current-limit loop. Start-up inrush (about 7 mA) never reaches that loop in normal use.
  - So this is a timing and margin departure, not an instability shown by evidence.
- **Hazard assessment.** It is not a hazard. The extra overload is at most 2.73 A for at most about 2 ms, far inside I_MAX 5.5 A, and the breaker still trips and latches. Both units share it (same design). It is a loss of margin only.
- **Prototype assessment.** The trigger is an overload between 2.02 and 2.73 A. A multimeter cannot observe it, and no safe bench test is needed.
- **Smallest correction (optional).** Change C49 to 10 nF, using CL05B103KB5NNNC (C15195), which is already on the BOM. Then τ = 64 µs, and a 2.05 A overload trips within about 0.19 ms. Normal-use effects, checked separately:
  1. The ID read still gives low/low for rev 2.0. With 100 nF and the pull-up, the node settles toward 0.41 V with τ = 0.56 ms; with 10 nF, τ = 56 µs. Both stay below VIL max 0.825 V (ESP32-C6 Table 5-4, p.65), and kIdSettleUs = 100 (board.cpp:37) is enough.
  2. The planned ADC reading still has a 10 nF reservoir, far larger than the ADC sample capacitance. The filter corner moves from about 250 Hz to about 2.5 kHz; firmware averaging covers this.
  3. The IO2-high shutdown is unchanged.
- **Alternative.** Keep C49 and record the accepted departure.

### F-2 (B): R36 (43 kΩ) from VBUS to OVLO is below TI's ≥ 350 kΩ recommendation for reverse polarity

- **Anchor.**
  - R36 (`parts.csv:89`, `pads.txt:339`): /VBUS to /IN_OV.
  - R37 (`parts.csv:90`, `pads.txt:342`): /IN_OV to GND.
  - U15 pin 2 (OVLO).
- **Source.** SLVSFC9C:
  - Absolute maximum ratings, note (2), p.7: "If this pin has a pull-up up to VIN, it is recommended to use a resistance of 350k or higher to limit the current under conditions where IN can be exposed to reverse polarity."
  - Recommended operating conditions, note (4), p.8.
  - §7.3.1 p.26: the input withstands −15 V, and signal pins tied to the input "must have a sufficiently large pull-up resistor".
  - OVLO absolute maximum −0.3 V to 6.5 V, p.7.
- **Calculation.** At −15 V on VBUS, the OVLO pin is pulled toward −2.8 V and its clamp conducts about (15 − 0.7) V / 43 kΩ ≈ 0.33 mA. With 430 kΩ it would be about 33 µA.
  - The UVLO divider (392 kΩ) complies.
  - PGTH is taken from +5V (the output), so it is not exposed.
- **Trigger.** A negative voltage on VBUS. A compliant USB-C cable or source cannot produce this. It needs misuse, such as a reversed bench supply on TP1 or J1, or a home-made cable.
- **Exposure.** The bench has a multimeter only (CONTEXT), so neither prototype is exposed.
- **Bound.** U15 blocks the reverse voltage from the load (§7.3.1). At worst U15 is damaged, which is a contained loss of one unit with no heat source. Replacing the 10-pin RPW package by hand is impractical, so the unit would be lost.
- **Correction (keeps the threshold).** Use R36 = 430 kΩ and R37 = 100 kΩ. The ratio is still 5.30, so OVLO stays at 6.36 V rising and 5.78 V falling.
  - 100 kΩ is already on the BOM: 0402WGF1003TCE, C25741.
  - 430 kΩ needs a 1 % 0402 resistor from the same series; its supplier number was not checked.
- **Normal-use check.** The source impedance becomes 81 kΩ.
  - Every 0.1 µA of OVLO leakage would shift the threshold by about 8 mV (0.7 %). TI's leakage figure was not extracted.
  - The RC with about 5 pF of pin capacitance is about 0.4 µs, against t_OVLO 1.2 µs.
  - Hot-plug overshoot still reaches OVLO before the output is enabled.
- **Decision.** Optional before ordering. Otherwise change it before the unattended release.

### F-3 (C): the IO2 state shifts the hardware current limit, and firmware leaves the pull-down enabled

- **Anchor.** R22 and R42 as in F-1; U4 pin 27 (IO2).
  - `board.cpp:252–253`: the pull-down is enabled for the second read.
  - `board.cpp:267–268` and `281–283`: detect() runs twice. IO2 is not reconfigured afterwards (no other `kBoardIdPin` use: `board.cpp:250, 257, 270`).
- **Source.**
  - ESP32-C6 Series Datasheet v1.6 (https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf):
    - Table 2-1, p.16: GPIO2 has no pull at reset or after reset.
    - Table 5-4, p.65: R_PU = R_PD = 45 kΩ typical; VOH ≥ 0.8 × VDD into a high-impedance load; VIL ≤ 0.25 × VDD.
  - SLVSFC9C Eq. 5 and G_IMON, as in F-1.
- **Calculation.**

  | IO2 state | When | Effective limit |
  |---|---|---|
  | Hi-Z | Reset and boot | 2.02 A |
  | Pull-down | Left on after detect | 2.09 A (1650 ∥ 49.7 kΩ), +3.3 % |
  | Pull-up | About 2 × 100 µs during detect | 1.72 A |
  | Output low | Not used | 2.73 A (2.46–3.00 A) |
  | Output high | Planned shutdown | ILM = 0.84–0.86 V, above the worst-case threshold of 0.667 V, so it trips and latches. The planned shutdown therefore works electrically. |

- **Effect.** Harmless today (+3 %). It sets a constraint for the planned current-reading firmware: IO2 must never be driven low, and after detection it should be an input with no pulls, or the ADC.
- **Correction.** Firmware only: after detect(), set IO2 to input with both pulls disabled. No hardware change.

### F-4 (C): the TPS62932 FB divider (R3 383 Ω / R4 120 Ω) departs from TI's recommended impedance

- **Anchor.** R3 (`parts.csv:62`, `pads.txt:258`): +3V3 to /BUCK_FB. R4 (`parts.csv:63`, `pads.txt:261`). U2 pin 8.
- **Source.** TI SLUSEA4D (Aug 2022), https://www.ti.com/lit/ds/symlink/tps62932.pdf, p.19: "Setting RFBB = 10 kΩ and RFBT in the range of 10 kΩ to 300 kΩ is recommended for most applications." "Lower RFBB increases the divider current and reduces efficiency at very light load." The TPS62932 runs in PFM at light load (device table p.3, §9.3.2 p.18).
- **Calculation.**
  - VOUT = 0.8 × (1 + 383/120) = 3.353 V. With 0.8 V ±2 % over temperature and 0.1 % resistors, the range is 3.29–3.42 V.
  - The divider current is 6.7 mA, 22 mW continuous. R3 dissipates 17 mW, about 27 % of a 1/16 W 0402.
  - The output is correct and the tolerance is good.
- **Possible purpose.** A 6.7 mA preload that absorbs D6 reverse leakage from +5V into +3V3 at light load, since a PFM buck cannot sink. D6 leakage data is missing (gap 1), so whether the preload is needed cannot be confirmed.
- **Action.** Keep the values and document the reason. No check is needed.

### F-5 (C): the D6 supplier record C513108 is mislabelled. Polarity is right as ordered

- **Anchor.**
  - D6 (`parts.csv:52`, `pads.txt:157`): pad 1 = K = +5V at (42.1, 13.4); pad 2 = A = +3V3 at (42.1, 9.0).
  - `fab/climasense-2.0-bom.csv:15`.
  - `fab/climasense-2.0-cpl.csv:52`: rotation 90.
  - `supplier-footprints/C513108.json`.
  - `order/ORDER.md:18`: "Confirm parts placement: yes, no automatic confirmation".
- **Source.** The supplier record gives the package as "SMAF_L3.8-W2.5-LS4.7-RD" and links to an unrelated SS12F datasheet. The KiCad Nexperia_SOD128 land is vertical: pad 1 at +2.2 mm and pad 2 at −2.2 mm, each 2.1 × 1.4 mm.
- **Evidence it is placed right.**
  - The record's geometry (body 3.8 × 2.5 mm, lead span 4.7 mm) is that of SOD-128.
  - The record has pin 1 = cathode, with the band on pad 1.
  - A CPL rotation of 90° maps the record's pad 1 onto KiCad pad 1 (+5V). The polarity is right.
- **Why check anyway.** If JLC's internal footprint differed, a reversed D6 would forward-bias +5V into +3V3 at first power-up, putting about 4.6 V on U4 and all sensors. Both units would be affected, because the cause is in the shared placement data.
- **Check.**
  1. In JLC's placement confirmation, verify that D6's band lies at the +5V pad end (y = 13.4 mm, toward TP32 and U2).
  2. Before first power-up, put the multimeter in diode mode with red on TP32 (+5V) and black on TP2 (+3V3).
     - Correct: OL or above 1 V.
     - A reading of 0.15–0.4 V means D6 is reversed: do not power the board; rework D6.
     - The opposite direction normally reads 0.15–0.35 V (D6 forward).

### F-6 (C): land sizes are inconsistent within the same package size

- **Anchor.** `hardware/pads.txt` (sizes as measured):

  | Package | Variant used here | Other lands of the same package |
  |---|---|---|
  | 0805 | C42, C45, C46, C47: 0.88 × 1.20 at ±0.93 | C1, C2, C4, C5, C9, C25, C26, C35, C44: 0.95 × 1.35 at ±0.905 |
  | 0402 C | C50: 0.40 × 0.50 at ±0.40 | 0.53 × 0.55 at ±0.465 (15 parts); 0.54 × 0.60 at ±0.48 (C7, C11, C12, C40, C41) |
  | 0402 R | R3, R4, R34, R35, R38, R39, R44: 0.50 × 0.60 | 0.45 × 0.50 (others) |
  | 0603 C | C17–C24, C27, C28: 0.76 × 0.85 at ±0.72 | C3: 0.79 × 1.00 at ±0.755 |

  R18 (0603) is 0.90 × 0.80 at ±0.85.
- **Assessment.** Every variant fully covers the part's terminations, so none is wrong for assembly. This is a consistency matter only. The smallest variant is C50's land; it carries the most tombstoning risk, which is slight.
- **Check.** JLC's DFM review. **Correction.** Unify the lands at the next revision; no change for this order.

## 5. Per-part review (every C, L, D, F and limit-setting R)

**Effective values.** Effective value = nominal × (1 + DC-bias change at the working voltage), taken from Samsung's weblib curves. The TCC change at 85 °C is given separately. Samsung values used:

| Part | DC-bias change | TCC at 85 °C |
|---|---|---|
| CL21A226MAQNNN | −33.0 % at 3.35 V, −51.3 % at 5 V, −55.5 % at 5.5 V | −8.1 % |
| CL10A106MA8NRN | −52.8 % at 5 V, −57.0 % at 5.5 V | −11.9 % |
| CL21A475KBQNNN | −16.6 % at 3.35 V, −31.8 % at 5 V, −76.9 % at 15 V, −83.8 % at 20 V | −6.8 % |
| CL21A475KAQNNN | −16.6 % at 3.35 V | −6.8 % |
| CL05B104KO5NNN | −4.1 % at 3.35 V, −9.5 % at 5 V | −5.9 % |
| CL05B104KB54PN | −7.6 % at 5 V, −9.4 % at 5.5 V | −5.3 % |
| CL05A105KA5NQN | −27.7 % at 3.35 V | −5.5 % |
| CL10A105KB8NNN | −5 % at 1.8 V, −18.9 % at 3.35 V, −78.2 % at 15 V, −84.7 % at 20 V | −8.5 % |
| CL05B103KB5NNN | about 0 % | +0.5 % |

**"Agreement"** means that the value in parts.csv, the MPN, the LCSC record's MPN and the footprint all match. All LCSC records were opened, and KiCad and EasyEDA pads were compared by script (`scratch/scripts/fpcompare.py`). Pad numbering and orientation agree for every C, R, L, D and F part.

### 5.1 USB input and eFuse U15

| Ref | Net | Highest working value, all modes | Part ordered, rating | Margin | Effective value | Dielectric, package | Agreement | Verdict |
|---|---|---|---|---|---|---|---|---|
| C42 + C46 (series) | /VBUS–/IN_PAIR–GND | 5.5 V steady; ≤ 8.9 V hot plug (10.2 V undamped); ≤ 28 V defective source. One cap may carry the full VBUS if leakage splits unevenly | TDK C2012X7R1H475KT0A0S, 4.7 µF 50 V | ≥ 4.9× at hot plug; 9× steady | Gap 2. Pair nominal 2.35 µF | X7R 0805 | ✓ C49296963 (land: F-6) | Right as ordered. The series pair survives one cracked MLCC. Total VBUS capacitance is ≤ 4.7 µF nominal, below the 10 µF USB limit |
| C45 + C47 (series) | /USB_DAMP–/DAMP_PAIR–GND | Same | Same | Same | Same | X7R 0805 | ✓ | Right as ordered |
| R45 ∥ R46 | /VBUS–/USB_DAMP | No DC. About 36 µJ per plug-in, over µs | Vishay CRCW08051R00FKEAHP, 1 Ω 1 % 0.5 W, pulse-proof | Single-pulse curve about 100 W at 10 µs (Vishay 20043, rev 17-Mar-2026, p.5) | 0.5 Ω, slightly below the about 0.7–1.3 Ω optimum; damping adequate | Thick film 0805 HP | ✓ C313850 | Right as ordered |
| R44 + R34 / R35 | /VBUS–/UV_MID–/IN_UV–GND (EN/UVLO) | Pin 1.52 V at 5.5 V and 2.46 V at 8.9 V. It reaches the 6.5 V absolute maximum only at VBUS 23.5 V | Yageo RT0402BRD07196KL ×2 and RT0402BRD07150KL, 0.1 % | UVLO 4.34 V rising (4.27–4.42), 3.94 V falling. Margin about 0.3 V to a 4.7 V light-load supply; about 0.6 V to 4.55 V at 1 A | — | Thin film 0402 | ✓ C852585, C852538 | Right as ordered. 392 kΩ meets TI's ≥ 350 kΩ |
| R36 / R37 | /VBUS–/IN_OV–GND (OVLO) | Pin 1.04 V at 5.5 V; 1.68 V at 8.9 V; 5.28 V at 28 V (< 6.5 V). R36 dissipates 12 mW at 28 V | Uniroyal 0402WGF4302TCE 43 kΩ 1 %; 0402WGF1002TCE 10 kΩ 1 % | OVLO 6.36 V rising (6.17–6.59), 5.78 V falling; ≥ 0.67 V above 5.5 V | — | Thick film 0402 | ✓ C8329, C25744 | **Fault F-2 (B)**: below 350 kΩ for reverse polarity |
| R42 | /IN_LIM–GND | V_ILM ≤ 0.667 V at the trip point; 0.86 V when IO2 is high | 0402WGF1651TCE 1.65 kΩ 1 % | ILIM 2.02 A (1.82–2.22 A, TI ±10 %), against a legitimate peak of about 0.7–0.8 A | — | Thick film 0402 | ✓ C25869 | Right as ordered. IO2 network: F-1, F-3 |
| R22 | /BOARD_ID–/IN_LIM | ≤ 2.45 V across, 0.52 mA, 1.3 mW (IO2 high) | 0402WGF4701TCE 4.7 kΩ 1 % | Shutdown: 0.84 V against a 0.667 V maximum threshold. With the datasheet's 0.8 × VDD floor for VOH (specified only into a high-impedance load) it would be only about 7 mV; at 0.5 mA real VOH ≈ VDD | — | 0402 | ✓ C25900 | Right as ordered (F-3) |
| C49 | /BOARD_ID | ≤ 3.3 V | Samsung CL05B104KO5NNNC, 100 nF 16 V | 4.8× | ≈ 100 nF (≤ 0.9 V) | X7R 0402 | ✓ C1525 | **Fault F-1 (B)**: slows the current limit |
| C43 + R43 | /IN_SLEW–/SLEW_CAP–GND | dVdt pin, internally limited (a few V) | CL05B103KB5NNNC 10 nF 50 V; 0402WGF1000TCE 100 Ω | ≥ 10× | 10 nF | X7R 0402 | ✓ C15195, C25076 | Right as ordered: 0.2 V/ms (Eq. 4, p.30), 25 ms ramp. R43 follows the TI note for C > 10 nF (p.30) |
| C50 | /IN_TIMER | ITIMER pin, internally limited | FH 0402B102K500NT, 1 nF 50 V | ≥ 10× | 1 nF (gap 6) | X7R 0402 | ✓ C1523 (land: F-6) | Right as ordered: t_ITIMER 0.60–0.97 ms (Eq. 6) |
| C44 | +5V at U15 OUT (2.6 mm) | 5.5 V; ≤ 6.59 V | CL21A475KBQNNNE 4.7 µF 50 V | 7.6× | 3.2 µF at 5 V; 3.0 µF at 85 °C | X5R 0805 | ✓ C98192 | Right as ordered. TI requires ≥ 1 µF ceramic close to OUT (p.63) |
| D5 | K +5V, A GND | VR ≤ 6.59 V. Conducts only for negative transients | onsemi MBR0530T1G: VRRM 30 V, IF(AV) 0.5 A, IFSM 5.5 A, TJ 125 °C (Rev 9, Oct 2024, p.1–2) | 4.5× | — | Schottky SOD-123 | ✓ C82046. Pad 1 = K in both libraries; CPL rotation = KiCad | Right as ordered. TI recommends a Schottky at OUT (p.60, p.63); it is 3 mm from the OUT pin |

### 5.2 +5V loads, radar 5 V

| Ref | Net | Highest working value | Part, rating | Margin | Effective | Dielectric, package | Agreement | Verdict |
|---|---|---|---|---|---|---|---|---|
| C1 | +5V at U2 VIN | 5.5 V (≤ 6.59 V). Ripple ≈ 0.25 A RMS at 0.5 A load, 1 A at 2 A | Samsung CL21A226MAQNNNE 22 µF 25 V | 3.8× | 10.7 µF at 5 V; 9.8 µF at 5.5 V; ×0.92 at 85 °C | X5R 0805 | ✓ C45783 | Right as ordered. TI: 10 µF typical + 0.1 µF (SLUSEA4D Table 10-2, p.29) |
| C37 | +5V at U2 VIN (1 mm) | 5.5 V | CL05B104KB54PNC 100 nF 50 V | 9× | 92 nF | X7R 0402 | ✓ C307331 | Right as ordered |
| C34 | +5V at U13 IN (2.5 mm) | 5.5 V | Same | 9× | 92 nF | X7R 0402 | ✓ C307331 | Right as ordered (TPS25200 needs ≥ 0.1 µF, SLVSCJ0F p.15) |
| C3 | +5V at U3 IN | 5.5 V | CL10A106MA8NRNC 10 µF 25 V | 3.8× | 4.7 µF at 5 V; 4.3 µF at 5.5 V; −11.9 % at 85 °C | X5R 0603 | ✓ C96446 | Right as ordered (SGM2210 CIN ≥ 1 µF, Rev A.1 p.2–3, p.12) |
| R28 | /RADAR_ILIM (U13) | Pin level only | 0402WGF3303TCE 330 kΩ 1 % | IOS 241/293/350 mA (Eq. 1, SLVSCJ0F p.16). Within 33–1100 kΩ. Above the LD2412's about 90 mA (gap 5) | — | 0402 | ✓ C25778 | Right as ordered |
| C35 | /RADAR_5V | ≤ 5.55 V (U13 clamp) | CL21A226MAQNNNE 22 µF 25 V | 4.5× | 10.7 µF | X5R 0805 | ✓ C45783 | Right as ordered. Charged at ≤ 350 mA for about 0.2 ms |

Total effective capacitance on +5V is about 18.8 µF.

### 5.3 3V3 buck U2

| Ref | Net | Highest working value | Part, rating | Margin | Effective | Dielectric, package | Agreement | Verdict |
|---|---|---|---|---|---|---|---|---|
| L1 | /BUCK_SW–+3V3 | SW 0–6.59 V. Ipk ≈ 0.75 A typical, 2.25 A at 2 A load, ≤ 4.0 A in a fault (IHS_LIMIT 2.8/3.4/4.0 A). Ripple 0.42–0.50 A | Coilcraft XAL4020-222MEC: 2.2 µH ±20 %, DCR 35.2/38.7 mΩ, Isat 5.6 A, Irms 4.0 A (20 °C rise) / 5.5 A (40 °C rise) (Doc 806, revised 02/25/26, p.1; https://www.coilcraft.com/pdfs/xal4000.pdf) | Isat / IHS_LIMIT max = 1.4×. Irms 2× at 2 A | 2.2 µH | Molded, 4 × 4 mm | ✓ C3151182, Coilcraft footprint | Right as ordered (= TI value for 3.3 V at 1.2 MHz, Table 10-2) |
| C38 | /BUCK_BST–/BUCK_SW | ≈ 5 V (BST–SW absolute maximum 6 V) | CL05B104KO5NNNC 100 nF 16 V | 2.7× against the absolute maximum | ≈ 90 nF | X7R 0402 | ✓ C1525 | Right as ordered (TI: 0.1 µF, X5R or better, ≥ 16 V, p.16, p.29) |
| C39 | /BUCK_SS | ≤ about 1 V | CL05B103KB5NNNC 10 nF 50 V | ≫ | 10 nF | X7R 0402 | ✓ C15195 | Right as ordered: t_SS ≈ 1.45 ms (1.23–1.78 ms) |
| R3 / R4 | +3V3–/BUCK_FB–GND | 3.42 V; R3 dissipates 17 mW | Yageo RT0402BRD07383RL, RT0402BRD07120RL, 0.1 % | 3.353 V (3.29–3.42 V) | — | Thin film 0402 | ✓ C852748, C852502 | Right as ordered. **F-4 (C)**: impedance departure |
| C2, C5 | +3V3 | 3.42 V (≤ 3.86 V at OVP) | CL21A226MAQNNNE 22 µF 25 V | 6.5× | 14.7 µF each; ×0.92 at 85 °C | X5R 0805 | ✓ C45783 | Right as ordered |
| C6 | +3V3 | 3.42 V | CL05B104KO5NNNC 100 nF 16 V | 4.7× | 96 nF | X7R 0402 | ✓ C1525 | Right as ordered |
| C7, C40 | +3V3 | 3.42 V | CL05A105KA5NQNC 1 µF 25 V | 7.3× | 0.72 µF | X5R 0402 | ✓ C52923 | Right as ordered. C40 also serves as U14's IN capacitor (2 mm) |
| C17 | +3V3 | 3.42 V | CL10A105KB8NNNC 1 µF 50 V | 14.6× | 0.81 µF | X5R 0603 | ✓ C15849 | Right as ordered |
| D6 | A +3V3, K +5V | VR = V(+5V) − V(+3V3) = 1.1–3.3 V. Forward only at power-down or latch-off (+3V3 caps feed +5V) | Nexperia PMEG3020EP,115 (30 V, 2 A from the part name; gap 1) | ≈ 9× | — | Schottky SOD-128 | MPN and LCSC ✓ C513108. Record mislabelled (F-5). Land ✓ | Right as ordered (polarity verified) |

Total effective capacitance on +3V3 is about 32 µF (about 29 µF at 85 °C). TI gives 30 µF typical and 10 µF minimum (Table 10-2, p.29). Right.

### 5.4 Sensor LDO U3, SGP41 filter

| Ref | Net | Highest working value | Part, rating | Margin | Effective | Dielectric, package | Agreement | Verdict |
|---|---|---|---|---|---|---|---|---|
| C4, C9 | +3V3_SENS | ≤ 3.37 V | CL21A475KBQNNNE 4.7 µF 50 V | 15× | 3.9 µF each | X5R 0805 | ✓ C98192 | Right as ordered |
| C8, C10, C13, C14, C30, C31 | +3V3_SENS | ≤ 3.37 V | CL05B104KO5NNNC 100 nF 16 V | 4.7× | 96 nF | X7R 0402 | ✓ C1525 | Right as ordered |
| C12 | +3V3_SENS at U7 VDDH (pin 5, 2.4 mm) | ≤ 3.37 V | CL05A105KA5NQNC 1 µF 25 V | 7.4× | 0.72 µF | X5R 0402 | ✓ C52923 | Right as ordered (Sensirion recommends 1 µF; SGP41 datasheet v1.0 Dec 2021, §2.5, Fig. 6, p.7–8) |
| R14 + C11 | +3V3_SENS–/SGP_VDD (U7 pin 1)–GND | ≤ 4.8 mA, so 23 mV drop and 0.1 mW | 0402WGF470KTCE 4.7 Ω 1 % (LCSC record: 4.7 Ω); CL05A105KA5NQNC 1 µF 25 V | SGP41 VDD minimum 1.7 V | 0.72 µF (corner 47 kHz instead of 34 kHz) | 0402 | ✓ C25121, C52923 | Right as ordered. Required RC on VDD; Fig. 6 example values are 4.7 Ω and 1 µF |

Total on +3V3_SENS is about 9.1–9.9 µF effective (12.0 µF nominal). The SGM2210 allows 1–22 µF (Rev A.1 p.2–3, p.12). Right.

### 5.5 Radar 3.3 V switch U14

| Ref | Net | Highest working value | Part, rating | Margin | Effective | Dielectric, package | Agreement | Verdict |
|---|---|---|---|---|---|---|---|---|
| R32 ∥ R33 | /ILIM_3V3 | Pin level | 0402WGF3303TCE 330 kΩ; 0402WGF1004TCE 1 MΩ; 1 % | 248.1 kΩ → IOS 331/390/454 mA (Eq. 1). Within range. Far above the LD2410S's < 1 mA (gap 5) | — | 0402 | ✓ C25778, C26083 | Right as ordered |
| C41 | /RADAR_3V3 | ≤ 3.42 V | CL05A105KA5NQNC 1 µF 25 V | 7.3× | 0.72 µF | X5R 0402 | ✓ C52923 | Right as ordered |

### 5.6 E-paper boost

The maker's reference circuit is GDEY0213B74 specification 2021-03-17, p.29. It requires:

- L1: 47 µH, Io 500 mA ("refer NR3015").
- 4.7 µF/25 V for the boost input and pump capacitors.
- 1 µF ≥ 25 V X5R/X7R, 0603 or 0805, for the panel capacitors.
- R1 1 MΩ, and R2 2.2 Ω 1 % ≥ 0.05 W.
- Diodes MBR0530 (VR ≥ 30 V, Io ≥ 500 mA, VF ≤ 430 mV).
- Q1 Si1308EDL.

It has no fuse. Panel limits: VCI absolute maximum 4.0 V (p.9); VCI 2.2–3.7 V, typical current 3.5 mA (p.10).

| Ref | Net | Highest working value | Part, rating | Margin | Effective | Dielectric, package | Agreement | Verdict |
|---|---|---|---|---|---|---|---|---|
| F1 | +3V3–/EPD_3V3F | ≤ 3.42 V. Mean a few mA; RMS estimated ≤ 45 mA if peaks are 0.5 A (gap 4, smoothed by C25). Fault: ≈ 0.8–0.9 A until trip | Bourns MF-FSMF010X-2: Vmax 15 V, Imax 40 A, Ihold 0.10 A (0.08 A at 40 °C, 0.07 A at 50 °C, 0.03 A at 85 °C), Itrip 0.30 A, R 0.90–6.00 Ω, trips at 0.5 A within ≤ 1.0 s, 0.5 W tripped (p.1–2, https://www.bourns.com/docs/Product-Datasheets/mf-fsmf.pdf) | V 4.4×. Ihold / RMS ≥ 1.6× at 50 °C | — | PTC 0603 | ✓ C210355. Land 0.70 × 1.00 with a 1.0 mm gap = Bourns pad layout | Right as ordered. A departure from the reference circuit with a net benefit (section 7). Only L2 is fed through it; panel VCI and VDDIO (J5 pins 15–16) are on +3V3 |
| C25 | /EPD_3V3F | ≤ 3.42 V | CL21A475KAQNNNE 4.7 µF 25 V | 7.3× | 3.9 µF | X5R 0805 | ✓ C1779 | Right as ordered (= reference) |
| L2 | /EPD_3V3F–/EPD_SW | SW 0–20.4 V. Ipk ≤ the SSD1680 sense limit (Good Display: ≤ 500 mA) | Sunlord SWPA4030S470MT, 47 µH; distributor 0.72 / 0.95 A (gap 3) | ≥ 1.4× | 47 µH | Ferrite, 4 × 4 mm | ✓ C54731 | Right as ordered (= reference 47 µH) |
| D2 | A /EPD_SW, K /EPD_VGH | VR ≈ 20 V (when Q1 is on). IF peak ≤ 0.5 A | MBR0530T1G 30 V / 0.5 A | 1.5× | — | SOD-123 | ✓ C82046, pad 1 = K | Right as ordered (= reference) |
| D3 | K GND, A /EPD_PUMP | VR ≈ 20 V (PUMP at −20 V) | MBR0530T1G | 1.5× | — | SOD-123 | ✓ | Right as ordered |
| D4 | K /EPD_PUMP, A /EPD_VGL | VR ≈ 20.4 V | MBR0530T1G | 1.47× | — | SOD-123 | ✓ | Right as ordered |
| C26 | /EPD_SW–/EPD_PUMP | ≈ 20 V across | CL21A475KBQNNNE 4.7 µF 50 V | 2.5× | 0.76 µF at 20 V | X5R 0805 | ✓ C98192 | Right as ordered (≥ the reference 25 V part) |
| C22, C27 | /EPD_VGH | +20 V (OTP default) | CL10A105KB8NNNC 1 µF 50 V | 2.5× | 0.15 µF each | X5R 0603 | ✓ C15849 | Right as ordered (better than the reference 25 V part) |
| C23, C28 | /EPD_VGL | −20 V | Same | 2.5× | 0.15 µF each | X5R 0603 | ✓ | Right as ordered |
| C19 | /EPD_VSH1 | +15 V | Same | 3.3× | 0.22 µF | X5R 0603 | ✓ | Right as ordered |
| C20 | /EPD_VSH2 | ≤ +15 V | Same | ≥ 3.3× | ≥ 0.22 µF | X5R 0603 | ✓ | Right as ordered |
| C21 | /EPD_VSL | −15 V | Same | 3.3× | 0.22 µF | X5R 0603 | ✓ | Right as ordered |
| C24 | /EPD_VCOM | A few volts | Same | ≥ 10× | ≈ 0.8 µF | X5R 0603 | ✓ | Right as ordered |
| C18 | /EPD_VDD | ≈ 1.8 V | Same | 28× | 0.95 µF | X5R 0603 | ✓ | Right as ordered |
| R19 | /EPD_RESE–GND | mW normally. Q1 short: ≈ 1.3–1.8 W until F1 trips, then 0.05 W | Vishay CRCW08052R20FKEAHP 2.2 Ω 1 % 0.5 W at 70 °C, pulse-proof (20043, rev 17-Mar-2026) | Normal ≫. In the fault, above the 0805-HP single-pulse curve (≈ 0.6 W at 1 s, ≈ 1.5 W at 0.1 s, p.5), so it may drift or open: display loss only | — | Thick film 0805 HP | ✓ C2078808 | Right as ordered (= reference 2.2 Ω 1 % ≥ 0.05 W) |
| R18 | /EPD_GDR–GND | Logic-level gate drive | Yageo RC0603FR-071ML 1 MΩ 1 % | ≫ | — | 0603 | ✓ C105578 | Right as ordered (= reference R1 1 MΩ) |

### 5.7 LED, USB CC, reset, series limiters

| Ref | Net | Highest working value | Part, rating | Margin | Effective | Dielectric, package | Agreement | Verdict |
|---|---|---|---|---|---|---|---|---|
| D1 | Anodes +3V3 (pins 4–6). Cathodes BK/RK/GK (pins 1–3) via R11/R9/R10 to IO23/IO22/IO21 | IF red ≤ 5.2 mA; green and blue ≤ 9.2 mA (PWM). VR 0 V | Everlight 19-337/R6GHBHC-A01/2T: IF 25 mA, VR 5 V; VF R6 1.7–2.4 V, GH/BH 2.7–3.8 V at 20 mA (DSE-0002657 Rev.6, 25-Nov-2016, p.2–3) | ≥ 2.7× | — | 1.6 × 1.6 mm 6-pad | ✓ C264519. The maker's pinout (1 B+ … 6 G−) maps geometrically onto KiCad and EasyEDA (cathodes left; blue, red, green top to bottom) | Right as ordered |
| R9 | /LED_R–D1 RK | ≤ 5.2 mA, 9 mW | 0402WGF3300TCE 330 Ω | — | — | 0402 | ✓ C25104 | Right as ordered |
| R10, R11 | /LED_G, /LED_B | ≤ 9.2 mA, 8.5 mW. GPIO sink ≤ 28 mA (ESP32-C6 Table 5-4) | 0402WGF1000TCE 100 Ω | 3× | — | 0402 | ✓ C25076 | Right as ordered |
| R1, R2 | /CC1, /CC2–GND (Rd) | ≤ 2.45 V when attached. If a CC pin shorts to adjacent VBUS (A4/A5): 5.5 V, 5.9 mW | 0402WGF5101TCE 5.1 kΩ 1 % | — | Rd 4.98 kΩ with the 205 kΩ path through R26/R27 (−2.4 %, inside ±10 %) | 0402 | ✓ C25905 | Right as ordered |
| R26, R27 + C32 | /CC1, /CC2–/CC_SENSE (IO1) | CC_SENSE ≤ 1.25 V attached; ≤ 2.82 V with CC shorted to 5.5 V. ≤ 0.16 mA into IO1 even at 20 V | 0402WGF1003TCE 100 kΩ; CL05B104KO5NNNC 100 nF 16 V | ≥ 5.6× | ≈ 100 nF | X7R 0402 | ✓ C25741, C1525 | Right as ordered (node = 0.512 × V_CC, matching the firmware thresholds) |
| C48 + R6 + R53 | /EN (CHIP_PU) | ≤ 3.42 V. Discharge peak 10 mA through R53 | CL05B103KB5NNNC 10 nF 50 V; 10 kΩ; 330 Ω | 14.6× | 10 nF | X7R 0402 | ✓ C15195, C25744, C25104 | Right as ordered. TLV803EA30: open drain, VIT− 3.08 V, tD 130–270 ms (SLVSES2J p.3 nomenclature, p.8 thresholds, p.9 timing, p.26 code table; https://www.ti.com/lit/ds/symlink/tlv803e.pdf). ESP32-C6 needs tSTBL and tRST ≥ 50 µs (p.31). Rise τ = 100 µs |
| R51, R52 | Radar UART series | ≤ 9.5 mA injection into an unpowered radar. Firmware sets the pins as inputs when the radar is off | 330 Ω | — | — | 0402 | ✓ C25104 | Right as ordered |
| R29, R30, R47 | Microphone SCK/WS/SD series | Firmware holds SCK and WS low and SD as input when the rail is off (board.cpp:309, 323) | 100 Ω | — | — | 0402 | ✓ C25076 | Right as ordered |

## 6. Datasheet findings: matches, gaps, rejected options

### TI TPS25947 (SLVSFC9C, rev May 2026)

**Matches**

- IN absolute maximum 28 V, minimum −15 V; recommended 2.7–23 V; I_MAX 5.5 A (p.7–8). Margin ≥ 2.7× over the 10.2 V worst hot plug.
- EN/UVLO, OVLO and PGTH absolute maximum 6.5 V (p.7). All are met in every supported mode.
- Thresholds 1.183/1.20/1.223 V rising, 1.09 V falling (p.9).
- ILIM ±10 % above 1 A (p.1). G_IMON 165/182/200 µA/A (p.10).
- t_ITIMER from Eq. 6 is 0.60–0.97 ms. The circuit-breaker response t_SC is 400 µs (p.11).
- ≥ 1 µF at OUT: met by C44 (p.63).
- ≥ 0.1 µF at IN: met by C42 and C46 (p.62).
- Schottky at OUT: met by D5 (p.60).
- 100 Ω with C_dVdt > 10 nF: met by R43 (p.30).
- ≥ 350 kΩ from IN for EN/UVLO: met (392 kΩ).

**Gaps and departures**

- ILM < 50 pF: F-1.
- ≥ 350 kΩ from IN for OVLO: F-2.
- How the scalable fast trip is derived is not described.

### TI TPS62932 (SLUSEA4D)

**Matches**

- fSW 1.2 MHz with RT = GND (1.0–1.35 MHz).
- VREF 0.8 V.
- IHS_LIMIT 2.8/3.4/4.0 A.
- OVP 115 %.
- EN thresholds 1.21/1.28 V rising, 1.1/1.17 V falling; EN absolute maximum 6 V, recommended ≤ 5.5 V. BUCK_EN reaches 2.72 V at most.
- Bootstrap capacitor 0.1 µF ≥ 16 V (p.16, p.29).
- Table 10-2 (p.29): 2.2 µH, COUT 30 µF typical and 10 µF minimum, CIN 10 µF.
- PFM at light load (p.3; §9.3.2, p.18).

**Departure**

- RFBB of 10 kΩ recommended (p.19): F-4.

### TI TPS25200 (SLVSCJ0F, Jul 2025)

**Matches**

- Eq. 1 (p.16): IOS_nom = 98322 / R^1.003; IOS_max = 96754 / R^0.985 + 30; IOS_min = 97399 / R^1.015 − 30 (R in kΩ). R_ILIM range 33–1100 kΩ.
- ≥ 0.1 µF at IN (p.15, p.21).
- Output clamp 5.25–5.55 V; IN absolute maximum 20 V.

**Rejected option**

- None; output capacitance is not bounded (Fig. 8-3 is guidance).

### TI TLV803E (SLVSES2J, May 2021)

**Matches**

- Open drain; delay "A" = 130–270 ms; code "30" = 3.08 V; VIT− accuracy ±2 %; hysteresis 0.8–1.5 %.
- DBZ pinout: 1 GND, 2 RESET, 3 VDD. This matches the U16 pad nets.

**Observation outside the area, not assessed**

- VIT+ ≤ 3.19 V against +3V3 ≥ 3.29 V leaves about 0.1–0.2 V for load-step droop.

### SG Micro SGM2210 (Rev A.1, Dec 2021; LCSC-hosted copy on atta.szlcsc.com)

**Matches**

- 300 mA; IN 2.5–20 V (absolute maximum 22 V).
- Current limit 550/900 mA; dropout ≤ 130 mV at 300 mA.
- CIN ≥ 1 µF; COUT 1–22 µF effective.

### Sensirion SGP41 (v1.0, Dec 2021; https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf)

**Requirement and match**

- "VDD pin must be decoupled with an RC element" (§2.5, p.7): R14 and C11.

**Example values and match**

- Fig. 6, p.8: 4.7 Ω and 1 µF on VDD; 1 µF on VDDH; pin 4 to GND. All match the netlist.

**Note (not a gap)**

- "VDD and VDDH must be connected to the same power supply, see Figure 6" (electrical specifications table, p.5). VDD fed through 4.7 Ω from the VDDH rail is exactly the Figure 6 arrangement, so the design matches.

### Good Display GDEY0213B74 (2021-03-17)

**Matches**

- The reference circuit, as listed in 5.6.

**Departures with net benefit**

- F1 is added.
- 50 V capacitors are used instead of 25 V.

**Gap**

- The SSD1680 sense threshold is not given.

### onsemi MBR0530T1G (Rev 9, Oct 2024)

**Matches**

- VRRM 30 V; IF(AV) 0.5 A; IFSM 5.5 A; TJ 125 °C; RθJA 206 °C/W.
- Within the GD bounds (VR ≥ 30 V, Io ≥ 0.5 A).

### Nexperia PMEG3020EP

- **Gap:** the maker's site refused, and the LCSC link points to the wrong document.

### Coilcraft XAL4020-222

**Matches**

- 2.2 µH ±20 %; DCR 35.2/38.7 mΩ; SRF 52 MHz; Isat 5.6 A; Irms 4.0 / 5.5 A.

### Sunlord SWPA4030S470MT

- **Gap:** maker data was refused (TI e2e and Sunlord copies). Distributor figures only.

### Bourns MF-FSMF010X

**Matches**

- The ratings in 5.6 and the derating table on p.2.
- The recommended pad layout matches the KiCad land.

### Vishay CRCW-HP (doc 20043, rev 17-Mar-2026)

**Matches**

- 0805-HP: 0.5 W at 70 °C.
- Single-pulse curve on p.5 (R45/R46: met; R19 fault: exceeded, bounded).

### Everlight 19-337 (Rev.6)

**Matches**

- IF 25 mA, VR 5 V, VF ranges, pinout.

### Espressif ESP32-C6 (v1.6)

**Matches**

- GPIO2 has no pull at reset (p.16).
- R_PU and R_PD 45 kΩ; VIL ≤ 0.25 × VDD; IOL 28 mA (p.65).
- tSTBL and tRST ≥ 50 µs (p.31).
- This settles GPIO2's reset state: no pull, so the limit during reset and boot is the plain 2.02 A.

### Samsung MLCCs

**Matches**

- The DC-bias and TCC values in section 5.

**Gaps**

- TDK C2012X7R1H475KT0A0S and FH 0402B102K500NT: no curves.

### Rejected options and unused records

- **Unused supplier records in the folder:**
  - C155422 CL05B104KA5NNNC (100 nF 25 V)
  - C318576 CL05B103KA5NNNC (10 nF 25 V)
  - C1855726 TPD2E2U06DCKR (non-automotive U1)
  - C50603 PMEG3050EP (3 A in SOD-128)

  None is referenced by the BOM. All 57 BOM LCSC numbers have records.
- **Rejected remedies, considered by the reviewer:**
  - Removing C49 entirely: it loses ADC and noise filtering on a long trace from U15 (at 47, 23) to U4 (at 10.5, 6.6). 10 nF is preferred.
  - Lowering ILIM for the prototypes: no net benefit under supervision. CONTEXT assigns sub-limit faults to the planned firmware.
  - Dropping F1 to match the reference circuit: rejected, because F1 bounds the Q1, L2 and R19 faults.

## 7. Hazards, shared causes and exposure

- **Energy available.** A 3 A USB-C source can deliver up to 15 W. Through U15, at most about 2.2 A × 5 V ≈ 11 W can flow indefinitely into a fault that draws less than the limit. Above the limit, the breaker latches off within about 0.6–1 ms (+ up to about 1.8 ms, F-1). Faults the hardware does not bound (below ILIM) are assigned in CONTEXT to the planned IO2 firmware function, before any unattended use. F-3 records the hardware conditions for that function.
- **Credible single faults in the area.**
  1. **A cracked MLCC on +5V or +3V3 (random part failure).** Up to about 11 W into a hot spot below ILIM. Exposure starts only in unattended use. The prototypes are supervised, and the multimeter check of TP34 (section 8) reveals abnormal current at first power. The VBUS input capacitors are series pairs, so a single crack there is harmless.
  2. **Q1 drain–source short.** Without F1, about 1.1 A flows continuously and R19 dissipates about 2.5–3 W (hot spot). With F1, the fault lasts ≤ 1 s, then 0.15 A, R19 0.05 W, and the outcome is loss of the display only. This is F1's net benefit.
  3. **Panel FPC partly seated with VGH open.** This could run the boost open-loop and avalanche Q1 or D2. It needs a chain of events (mis-seated connector plus a lost feedback path), F1 bounds it, and the outcome is display loss. Considered, not a finding.
  4. **D6 or D5 placed reversed (assembly).** D6 reversed would overvoltage every 3.3 V part. D5 reversed would short +5V, held by the U15 start-up current limit and then thermal latch. The CPL and the records show correct polarity. The section 8 checks catch either error before power.
- **Shared causes.** Both prototypes share the design, the BOM lots and the placement data. Any placement-data error (F-5) would affect both. No design defect of A level was found.
- **Supervised versus unattended use.** All B and C findings have bounded, non-hazardous outcomes. Exposure to F-2 needs misuse that is not possible with the bench equipment.

## 8. Prototype batch (2 units, supervised bench, multimeter only)

| Finding | Trigger | Why it could occur | Evidence against | Units exposed | Recovery | Caught by a safe prototype test? |
|---|---|---|---|---|---|---|
| F-1 | Overload between 2.02 and 2.73 A | C49 placed for IO2 filtering | Delay ≤ about 2 ms; breaker still trips | Both, design-wide; consequence only a longer overload | Automatic (latch, replug) | No; not needed |
| F-2 | Reverse voltage on VBUS | Misuse with a bench supply | No supply on the bench; USB-C cannot reverse VBUS | None in planned use | Impractical (U15 replacement) | Not applicable |
| F-3 | Future firmware drives IO2 low | Firmware choice | Current code never drives IO2 | None now | Firmware change | Yes: read TP34 (below) |
| F-4 | — | Design choice | Output correct | — | — | — |
| F-5 | JLC library orientation differs from the record | Mislabelled record | Geometry and pin 1 are consistent; CPL maps correctly | Both | Rework D6 before power | **Yes:** placement preview plus diode test |
| F-6 | Solder defects on the small lands | Land variants | All cover the terminations | Low | Rework | Visual inspection |

### Useful manual checks (each detects a material fault in time and changes the action)

1. **D6 orientation (F-5), unpowered.**
   - Diode mode, red on TP32 (+5V), black on TP2 (+3V3).
   - Expected: OL or above 1 V.
   - 0.15–0.4 V means D6 is reversed. Do not power the board; rework D6. Otherwise first power-up would put about 4.6 V on the 3.3 V rail.
2. **D5 orientation, unpowered.**
   - Diode mode, red on TP32 (+5V), black on TP4 (GND).
   - Expected: OL, or a slow rise from capacitor charging.
   - A steady 0.2–0.4 V means D5 is reversed, a short at power-up. Rework it before power.
3. **First power-up current via TP34, supervised.**
   - Measure TP34 (BOARD_ID) to TP4 with a DC voltmeter while IO2 is high-impedance or has the pull-down only. TP34 ≈ I_in × 182 µA/A × 1.6 kΩ ≈ **0.29–0.30 V per ampere** (±10 %).
   - Idle about 0.1–0.2 A reads 30–60 mV.
   - A steady reading above about 0.15 V (≈ 0.5 A) at idle with the radar off means an abnormal load, such as a resistive short. Unplug before heat builds.
   - This also confirms the planned current-reading path.
4. **F1 state, if the panel does not update.**
   - Measure TP2 to TP31 while powered.
   - A few mV is normal. About 3 V means F1 is tripped, which points to a boost-stage fault (Q1, L2, D2–D4). Unplug, inspect, and let F1 cool.

## 9. Checked and found right (summary)

- Every capacitor, inductor, diode and the fuse: value, MPN, LCSC record, footprint, pad numbering and polarity agree. Ratings exceed the highest working voltage and current in every supported mode, with the margins listed in section 5.
- Effective capacitance on +5V (18.8 µF), +3V3 (32 µF) and +3V3_SENS (9–10 µF) meets TI's and SG Micro's bounds. The panel capacitors meet or exceed the reference circuit.
- Every limit-setting resistor:
  - UVLO 4.34 / 3.94 V; OVLO 6.36 / 5.78 V; PG 4.33 / 3.94 V.
  - BUCK_EN ≤ 2.72 V.
  - ILIM 2.02 A; U13 293 mA; U14 390 mA.
  - LED currents ≤ 9.2 mA.
  - Rd 4.98 kΩ effective; CC_SENSE scaling 0.512.
  - EN RC with the supervisor.
  - SGP41 RC.
  - R19, R45 and R46 pulse duty.
- Supply margins:
  - USB-C 4.75 V minus cable drop stays above the falling UVLO and PG (3.94 V).
  - OVLO sits above vSafe5V maximum 5.5 V by ≥ 0.67 V.
  - The hot-plug peak stays below the 28 V absolute maximum.
  - The USB VBUS capacitance is ≤ 10 µF.
- Start-up sequencing (dVdt, then PG, then buck soft-start, then supervisor delay) and recovery (latch-off, OVLO auto-recovery, PTC reset).
- The planned IO2 shutdown path works electrically (F-3).

## 10. Could not be checked

- PMEG3020EP characteristics, especially reverse leakage against temperature (gap 1). Whether F-4's preload is needed depends on it.
- TDK C2012X7R1H475KT0A0S effective capacitance (gap 2).
- SWPA4030S470MT maker ratings (gap 3), and the SSD1680 boost peak current (gap 4). Hence the F1 RMS margin is an estimate.
- Radar currents from the maker (gap 5).
- How TI derives the scalable fast trip internally (F-1).
- Hot-plug behaviour of a real cable and source (no oscilloscope, no board).
- Thermal behaviour of the assembled board in the case.
