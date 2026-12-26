# Blind review 52dbee77: 3.3 V converter, D6 and reset chain (C018 to C032)

Reviewer: independent blind review sub-agent, 2026-12-24. Inputs: only this folder and public maker or standards documents.
Scratch, downloads and scripts: `scratch/` (scripts in `scratch/scripts/`, each download in its own `scratch/dl/<name>/` folder).
No supplied file was changed. Nothing was committed.

## 0. Inherited hints, inputs and limits

**Inherited hints, reported before the assessment.**
- The launch message named only BRIEF.md. The harness also loaded the repository's `AGENTS.md`/`CLAUDE.md`, which contain process rules and no engineering content. I did not open the project guide, the repository, or any parent or sibling folder.
- The wording of the questions carries hints. C025 and C026 assume D6 sits between 3.3 V and protected 5 V. C027 assumes the converter is off during "supervisor hold or reset button". The board contradicts that last premise (see C027): in this design neither the supervisor nor SW1 switches the converter off.
- Net names (`BUCK_EN`, `PG_SENSE`, `IN_UV` and so on), the ORDER.md remarks and the CONTEXT.md text are treated as claims. Every conclusion below rests on the netlist, the board file and maker documents.

**Inputs that are missing or could not be obtained.**
- **Nexperia PMEG3020EP (SOD128) datasheet.** assets.nexperia.com returned 403. The Mouser, Farnell, JLCPCB-OSS and LCSC copies were also refused. Without it there are no maker VF or IR curves, IFSM or IFRM figures, or pinning drawing for D6. C025 to C027 are therefore bounded by calculation only.
- I rejected the PMEG3020EPAS datasheet (DFN2020D-3, 19 Jan 2015, from an ickey.cn mirror) as evidence because it is a different package and part. It serves only as a family indication.
- **Not fetched:**
  - SGM2210 datasheet (LDO dropout).
  - HLK-LD2412 and LD2410S supply ranges.
  - Alps SKRTLBE010 contact rating.
  - RESI PTFR0402B datasheet: the tolerance and TCR codes are inferred from the part number, not verified.
  - TI's "TPS62933 Thermal Performance with SOT583" application report, which TI cites for the maximum output capacitance.
  - ESP-IDF brownout threshold for the ESP32-C6.
- **No board exists**, so nothing was measured on hardware. There is also no oscilloscope, so transient and loop behaviour cannot be measured on the prototypes either.

## 1. Inventory and intended operation (from netlist, board and BOM)

**Power path** (nets.csv, parts.csv; BOM and CPL agree with parts.csv for every part used below):

| Stage | Parts and connections |
|---|---|
| Input | J1 VBUS. Damper: R45 ∥ R46 (0.5 Ω) in series with C45 + C47 (4.7 µF + 4.7 µF in series). Series input pair C42 + C46. |
| eFuse U15 TPS259474LRPWR | Adjustable OVLO, circuit breaker, latch-off. EN/UVLO = VBUS × 150k / (196k + 196k + 150k) via R44, R34, R35. OVLO via R36 43k / R37 10k. ILM: R42 1.65k. dVdt: R43 100 Ω + C43 10 nF. ITIMER open. PGTH from +5V via R38 26.1k / R39 10k. PG drives `BUCK_EN`. |
| +5V | C1 22 µF, C44 4.7 µF/50V, C3 10 µF/25V, C34 and C37 100 nF/50V. D5 MBR0530 (K = +5V, A = GND). |
| Converter U2 TPS62932DRLR | Pin 1 RT = GND. Pin 2 EN = `BUCK_EN` (R40 47k to +5V, R41 33k to GND, U15 PG open drain). Pin 3 VIN = +5V. Pin 4 GND. Pin 5 SW to L1 XAL4020-222MEC. Pin 6 BST: C38 100 nF/16V X7R to SW. Pin 7 SS: C39 10 nF/50V X7R. Pin 8 FB: R3 470 Ω (+3V3 to FB) and R4 150 Ω (FB to GND), RESI PTFR0402B (0.1 % inferred). |
| +3V3 caps | C2 and C5 22 µF X5R 0805, C17 1 µF/50V 0603, C7 and C40 1 µF 0402, C6 100 nF. |
| +3V3 loads | U4 ESP32-C6-WROOM-1-N8 (pin 2). Panel J5 pins 15/16 (VDDIO/VCI). F1 0.1 A PTC to the EPD boost (L2, Q1, C25). U14 TPS25200 to RADAR_3V3 (ILIM 330k ∥ 1M = 248 kΩ). D1 anodes. Pull-ups R6, R7, R8, R20. U16 VDD. |
| D6 PMEG3020EP | Pin 1 K = +5V, pin 2 A = +3V3. |
| Other rails | U3 SGM2210-3.3 from +5V to +3V3_SENS (EN = SENS_EN, R21 100k pull-down). U13 TPS25200 from +5V to RADAR_5V (EN = RADAR_EN, R15 100k pull-down). |
| Reset | U16 TLV803EA30DBZR: open drain, VIT− 3.08 V, 200 ms delay; pin 1 GND, 2 RESET, 3 VDD. RESET goes to SW1 (to GND) and through R53 330 Ω to EN. EN has R6 10k to +3V3, C48 10 nF to GND (at U4 pin 3) and TP33. |

**Intended operation and modes.**

1. **Start-up.** VBUS above 4.28 to 4.42 V turns on the eFuse, which ramps +5V under dVdt control. PG releases once +5V exceeds 4.27 to 4.42 V and the path is fully on (12 µs deglitch). BUCK_EN then sits at about 2.1 V and U2 soft-starts in 1.23 to 1.78 ms. U16 releases EN 130 to 270 ms after +3V3 exceeds VIT+. EN rises with τ = 100 µs and the module boots. Firmware holds SENS_EN low for 1 s, then enables the sensor rail (`firmware/components/board/src/board.cpp:331-336`). Radar 5 V is off at boot (`board.cpp:321`).
2. **Normal operation.** U2 regulates 3.3 V and D6 is reverse-biased at about 1.7 V.
3. **Supervisor hold and reset button.** Only the module's EN is driven low. U2 keeps running.
4. **Power-down.** VBUS falls. The eFuse blocks reverse current and +5V decays. PG falls at +5V = 3.88 to 4.03 V, which turns U2 off. D6 then passes +3V3 charge into +5V. +3V3 falls through VIT− and U16 resets the module.
5. **Fault states.**
   - eFuse OVLO above 6.27 to 6.48 V, or UVLO: automatic recovery.
   - eFuse circuit breaker at 1.8 to 2.2 A, or thermal shutdown: latch-off, cleared only by cycling VBUS or EN/UVLO.
   - U2 hiccup or thermal shutdown: automatic recovery.

**Supervised bench use first (CONTEXT.md).** Exposure to a defect starts at the first USB power-up of each of the two assembled boards. Unattended exposure starts only after a later release. The upstream energy is bounded by the eFuse breaker: at most 2.2 A at 5 V, then latched off.

## C018: converter, L1 and input/BST/SS capacitors against load and input

**Answer.** Yes. U2, L1, C37, C1, C38 and C39 meet TI's stated requirements and ratings for this load and input range with margin. The weakest point is the bulk input capacitance: C1 alone is 8.6 to 10.7 µF effective at 5 V, against TI's "typical 10 µF".

**Numbers and evidence.**

- **Load.** Worst-case +3V3 demand is about 1.1 A:
  - ESP32 peak 382 mA (802.11b at 20.5 dBm, ESP32-C6-WROOM-1 datasheet v1.4, Table 6-4, p.27).
  - U14 limit about 0.4 A. TPS25200 SLVSCJ0F §5.5 gives IOS 590 to 710 mA at 150 kΩ and 40 to 130 mA at 1100 kΩ; 248 kΩ is interpolated.
  - F1 hold 0.1 A, LED about 30 mA, divider 5.3 mA.
- **U2 ratings (TPS62932 datasheet SLUSEA4D, Aug 2022).**
  - Rated IOUT 2 A. IHS_LIMIT 2.8 to 4.0 A. ILS_LIMIT 2 to 3 A (§8.5, p.6-7).
  - VIN 3.8 to 30 V (§8.3, p.5). Abs max VIN 32 V, EN 6 V (§8.1, p.5).
  - RT = GND gives 1000 to 1350 kHz (§8.5, p.7).
- **L1 (Coilcraft XAL40xx, Document 806-1, revised 02/25/26; https://www.coilcraft.com/pdfs/xal4000.pdf).**
  - XAL4020-222: 2.2 µH ±20 %, DCR 35.2 typ / 38.7 max mΩ, Isat 5.6 A (30 % drop), Irms 4.0 A (20 K rise) / 5.5 A (40 K).
  - Isat 5.6 A ≥ IHS_LIMIT max 4.0 A, which meets TI's "ideally Isat ≥ IHS_LIMIT" (SLUSEA4D §10.2.2.7, p.30).
  - Ripple, calculated with `scratch/scripts/calc.py`: 0.25 to 0.75 A p-p over 4.5 to 5.5 V, L ±20 % and fSW 1.0 to 1.35 MHz. Peak current is at most 1.1 + 0.375 = 1.5 A, below both current limits.
  - The minimum ripple is 12.4 % of 2 A, which meets TI's ≥ 10 % rule against subharmonic oscillation (p.31).
  - Loss is I²R = 0.5² × 38.7 mΩ ≈ 10 mW, negligible.
  - The combination L = 2.2 µH at 1200 kHz for 3.3 V is the row TI recommends in Table 10-2 (p.32).
- **Input capacitors.**
  - C37 (100 nF, X7R, 50 V) sits 1.16 mm from VIN pin 3 and 0.6 mm from GND pin 4. TI: "Use a 100-nF capacitor connected directly to the VIN and GND pins" (§10.3, p.38); requirement met.
  - C1 CL21A226MAQNNNE: Samsung DC bias −51.3 % at 5.0 V (product.samsungsem.com/mlcc/CL21A226MAQNNN.do, typical curve) gives 10.7 µF typical and 8.6 µF at −20 % tolerance. TI's "typical recommended value … 10 µF" (§10.2.2.9, p.32) is a typical value, not a requirement.
  - C44 adds 3.2 µF effective at U15 OUT, 9.5 mm away.
  - Input RMS ripple is about 0.24 A at 0.5 A out. The 25 V rating exceeds the 6.48 V OVLO ceiling.
- **BST C38.** CL05B104KO5NNNC, X7R, 16 V; −9.5 % at 5 V gives about 90 nF. TI: 0.1 µF, X5R or better, ≥ 16 V (§10.2.2.5, p.29). This matches TI exactly, at TI's minimum voltage rating.
- **SS C39.** 10 nF X7R, Samsung DC bias −0.5 %. TI minimum is 6.8 nF (pin table, p.4; §10.2.2.4). tSS = C × 0.8 V / ISS, with ISS 4.5 to 6.5 µA, gives 1.23 to 1.78 ms.
- **Inrush.** Output inrush is C_out × 3.3 / tSS ≤ 0.12 A at 45 µF. During soft start the module is held in reset by U16, so the start-up load is small.
- **Thermal.** Estimated loss is 0.15 to 0.25 W at 0.5 A out. With RθJA(EVM) 60 °C/W (2-layer 2 oz) to about 90 °C/W on this 1 oz board, the rise is 10 to 25 K, far below the 150 °C TJ limit. The average load is lower still.

**Second method.** The part values come from three independent records (parts.csv, the fab BOM and the supplier JSON). The inductor ratings are confirmed both in the Coilcraft PDF table and on the LCSC/Coilcraft web listing found by search (5.6 A, 35.2 mΩ). Both methods share the same part numbers.

**Unproven.**
- Real efficiency and temperature on this board.
- The eFuse dVdt slew rate (formula not extracted).
- SGM2210 and radar input currents at start-up.

## C019: lowest compliant source voltage at peak load and supply margins

**Answer.**
- With a compliant USB-C source and cable, the board sees at least about 4.59 V at the receptacle at a 0.65 A peak, and about 4.53 V at U2 VIN.
- U2 then needs only about 75 % duty cycle, against at least 81 % available without frequency foldback, so it is far from dropout.
- The eFuse UVLO falling threshold (3.89 to 4.03 V) and the PG falling threshold (3.88 to 4.03 V) are both well below this level.
- Start-up needs VBUS ≥ 4.42 V worst case, which compliant sources meet.

**Numbers and evidence.**
- **Source and cable.** USB Type-C Spec R2.0 (Aug 2019), §4.8.1 and Figure 4-38 (p.226): a charger that advertises Type-C current "shall output 4.75 V – 5.5 V when no current is being drawn and between 4.0 V – 5.5 V at 3 A". The figure title states this is the output of the USB Type-C cable.
  - Taken as linear, this is Vmin = 4.75 V − 0.25 Ω × I. At 0.45, 0.55, 0.65 and 0.8 A it gives 4.64, 4.61, 4.59 and 4.55 V.
  - Cross-check: §4.4.1 (p.140) caps cable IR drop at 500 mV on VBUS plus 250 mV on GND at rated current, which is 0.25 Ω for a 3 A cable. Both clauses agree.
- **Board drops.** eFuse RON is 45 mΩ max (SLVSFC9C §6.5, p.9). +5V copper from U15 to U2 VIN is about 16 mΩ, calculated from the pcbnew track dump with 2 vias. I assumed about 25 mΩ for J1 and VBUS copper. Total is about 0.085 Ω, giving 4.53 V at 0.65 A.
- **Peak load estimate.**
  - ESP32 TX 0.38 A at 3.3 V, which is 0.30 A at 5 V with η ≈ 0.85.
  - Sensor LDO about 0.2 A peak (SCD41 measurement peak; not verified here).
  - Radar 5 V about 0.1 A (unverified).
  - LED and panel about 0.05 A.
- **eFuse and PG thresholds (SLVSFC9C §6.5, p.9-10).** VUVLO(R) 1.183 to 1.223 V, VUVLO(F) 1.076 to 1.116 V, VPGTH the same.
  - VBUS UVLO: 4.28 to 4.42 V rising, 3.89 to 4.03 V falling.
  - +5V PG: 4.27 to 4.42 V rising, 3.88 to 4.03 V falling.
  - OVLO: 6.27 to 6.48 V.
- **U2.**
  - The lowest VIN at which U2 is still enabled is 3.88 V. That is above the TPS62932 VIN minimum of 3.8 V (§8.3) and above UVLO falling (3.1 to 3.5 V, §8.5), so the PG divider keeps U2 inside its specified input range.
  - At 4.53 V and 0.6 A, the duty cycle needed is (3.3 + 0.6 × (0.11 + 0.039)) / 4.53 = 75 %. DMAX without foldback is 1 − 140 ns × 1.35 MHz = 81 % (§9.3.9, Eq. 8). Foldback extends this to about 98 % (§9.4.6, p.26-27), so U2 still regulates at 3.88 V (87 % needed).
- **Other supplies.**
  - U3 (3.3 V LDO from +5V) has 1.2 V of headroom at 4.53 V. Its dropout was not verified (no SGM2210 datasheet).
  - U13 delivers about 4.5 V to a 5 V radar module. The LD2412 minimum supply is unverified.
  - U14 runs from +3V3 and is unaffected.
  - The ESP32 sees regulated 3.3 V.

**Second method.** The Type-C load line (§4.8.1) and the cable IR-drop limit (§4.4.1) give the same 0.25 Ω. Both sit on the same assumption about the load current.

**Unproven.**
- The source here is a dedicated USB-A 5 V/2 A charger with a USB-A to C cable. Its drop is not covered by these clauses: BC1.2 says 4.75 V at the charger, and the cable resistance is assumed equal.
- The radar 5 V minimum and the SGM2210 dropout.
- Actual peak currents.

## C020: output voltage range against every load on +3V3

**Answer.**
- With 0.1 % resistors, Vout is 3.252 to 3.361 V over TJ 0 to 85 °C, and 3.236 to 3.378 V over −40 to 150 °C. Nominal is 3.307 V.
- This sits inside every load's limit: the ESP32 module's 3.0 to 3.6 V (abs max 3.6 V) is the tightest, with at least 222 mV of headroom to its abs max.
- If R3 and R4 were only 1 % parts, the range would be 3.192 to 3.424 V, still inside.

**Numbers and evidence.**
- Vout = VFB × (1 + R3/R4) + IFB × R3.
  - VFB: 788 to 812 mV at TJ 0 to 85 °C; 784 to 816 mV at −40 to 150 °C. IFB ≤ 0.15 µA, which adds 0.07 mV (SLUSEA4D §8.5, p.6).
  - R3 470 Ω and R4 150 Ω: RESI PTFR0402B, where "B" is taken as ±0.1 % (not verified). TCR is unknown; an assumed 25 ppm/K over 60 K adds about ±10 mV.
  - Calculation: `scratch/scripts/calc.py`.
- **Load limits.**

  | Load | Limit | Source |
  |---|---|---|
  | ESP32-C6-WROOM-1 | 3.0 to 3.6 V; abs max 3.6 V | Tables 6-1 and 6-2, p.26 |
  | GDEY0213B74 VCI | abs max 4.0 V | spec 2021-03-17, §6.1, p.9; operating range not read |
  | TPS25200 IN | 2.5 to 6.5 V | SLVSCJ0F §5.3 |
  | TLV803E VDD | 1.7 to 6 V | SLVSES2J §7.3 |
  | LD2410S | not obtained | |

- **Dynamic.**
  - Copper from the FB tap at (130.0, 76.4) to U4 pin 2 is 30.8 mΩ, plus 3.4 mΩ to the U16 tap. That is about 15 mV at 0.38 A and 60 °C.
  - Load-step undershoot and PFM ripple are not specified for this board; I estimate 25 to 50 mV.
  - The OVP (FB above 112 to 118 %) caps any reference-related overshoot at 3.70 to 3.90 V (§8.5, p.7). That is above the module's abs max (relevant to C021).

**Second method.** None by measurement (no board). The values appear identically in the BOM, parts.csv and the schematic image.

**Unproven.**
- The resistor tolerance and TCR (no RESI datasheet).
- Transient overshoot and undershoot.

## C021: single assembly faults that raise +3V3 or a pin above its rating, and which are visible before power

**Answer.**
- **Overvoltage faults.** These single faults can drive +3V3 above the module's 3.6 V abs max:
  - R3 open or tombstoned, or added resistance of at least 42 Ω in the R3 path.
  - R4 shorted.
  - U2 FB pin 8 bridged to RT/GND pin 1 under the body, or FB pin 8 unsoldered (floating; behaviour not specified).
  - FB pin 8 bridged to SS pin 7 (output then bounded only by OVP at 3.70 to 3.90 V).
  - D6 fitted reversed (+3V3 ≈ +5V − VF ≈ 4.7 V).

  Without FB control (FB at 0 V), U2 drives about 98 % duty and +3V3 rises to about 4.4 to 4.9 V. That damages the module, and probably the panel at its 4.0 V abs max. Current stays below the eFuse breaker limit (2.2 A), so this is loss of one unit on the supervised bench, not a demonstrated safety hazard.
- **Faults that only lose function (harmless):** R4 open, R3 shorted, R3 and R4 swapped (1.06 V), SW–BST bridge (no switching), RT–EN bridge (converter off).
- **Faults that damage U2 or another part but do not raise +3V3:** BST–SS bridge (SS sees up to about 10 V against a 6 V abs max), and EN–VIN bridge (fights U15 PG, defeats sequencing). The +3V3 outcome after U2 is damaged is undefined.
- **Contained fault:** VIN–GND bridge (eFuse breaker, latch-off).
- **Detection.** All of these except an open FB joint can be found before power with a multimeter. The open FB joint needs visual inspection or probing of the pin itself.

**Evidence.**
- U2 pin order, from the board pad file and the datasheet pinout (SLUSEA4D Fig. 7-1, p.3): 1 RT, 2 EN, 3 VIN, 4 GND | 5 SW, 6 BST, 7 SS, 8 FB.
  - pads.txt: pitch 0.5 mm, pad 0.67 × 0.30 mm, giving 0.20 mm gaps between neighbours.
  - Pins 8 and 1 face each other across the body with 0.81 mm between pad ends.
- FB = 0 removes regulation and OVP, because OVP is sensed at FB (§9.3.11, p.24).
- Series resistance in the top resistor shifts Vout by 0.8 V / 150 Ω = 5.3 mV/Ω. The 3.6 V limit is reached at +41.8 Ω (`calc.py`). That is why this low-value divider is sensitive to a bad joint, which TI's 10 kΩ / 31.3 kΩ example would not be.
- D6 reversed: see C025.

**Checks before the first power-up, and what each result changes.** Multimeter only. Measure both boards and compare them.

| Probe points | Expected | Indicates a fault | Action |
|---|---|---|---|
| TP2 (+3V3) to TP4 (GND), ohms, panel not connected | about 0.55 to 0.62 kΩ (R3 + R4 in parallel with unpowered loads) | Well above 1 kΩ: R3 or R4 open. About 470 Ω: R4 shorted. About 150 Ω: R3 shorted. | Do not power. Inspect and rework. |
| Across R4 pads, ohms | about 110 to 120 Ω | 0 Ω: FB grounded (R4 short, or pin 8 to pin 1 bridge). | Do not power. |
| Across C39, ohms | Open, slowly rising | About 100 to 150 Ω: SS–FB bridge. | Do not power. |
| C38 pad 1 to C39 pad 1 | Open | 0 Ω: BST–SS bridge. | Do not power. |
| Across C38 | Open | 0 Ω: SW–BST bridge (harmless). | Rework. |
| Diode test TP2(+) to TP32(−), then reversed | About 0.1 to 0.25 V forward, about 0.5 to 0.6 V or open reverse | Reading pattern swapped: D6 reversed. | Do not power. |
| Loupe on U2 pin 8 fillet and both R3 ends; optionally needle from the U2 pin 8 lead to R4 pad 1 | Visible fillets; 0 Ω | Open FB joint or tombstone. | Do not power. |

The first power-up should then be short and supervised, with +3V3 read at TP2 within the first seconds.

**Second method.** The pin adjacency was taken both from the measured pad coordinates (pads.txt and the pcbnew dump) and from the TI pinout and DRL0008A land pattern (p.49: 8× 0.67 × 0.3, row distance 1.48, pitch 0.5; it matches the footprint). The two methods agree.

**Unproven.**
- U2's behaviour with FB floating or with FB tied to SS. Both are bounded only by reasoning; the SS case is limited by OVP.
- The exact resistance readings with the module's ESD structures in parallel.

## C022: effective output capacitance against the stable range

**Answer.**
- Without a plug-in module, +3V3 carries about 32 µF effective (typical at 25 °C and 3.3 V). The minimum is about 22 µF (−20 % tolerance, −40 °C, −5 % ageing) and the maximum about 38 µF.
- With an LD2410S on U14, add C41 (about 0.7 µF effective) plus the module's own input capacitance, which is unknown (estimated 10 to 20 µF, behind about 0.1 Ω).
- TI's table for 3.3 V at 1200 kHz with 2.2 µH gives 30 µF typical and 10 µF minimum effective. The board is above the minimum and near typical.
- The datasheet gives no maximum. TI points to an application report I did not obtain, so stability above about 40 µF is not shown here.

**Numbers and evidence.**
- Samsung typical DC bias at 3.3 V (product.samsungsem.com pages, retrieved 2026-12-24):

  | Part | DC bias at 3.3 V | Effective value |
  |---|---|---|
  | CL21A226MAQNNN (C2, C5) | −32.8 % | 14.8 µF each |
  | CL10A105KB8NNN (C17) | −18.4 % | 0.82 µF |
  | CL05A105KA5NQN (C7, C40) | −27.6 % | 0.72 µF each |
  | CL05B104KO5NNN (C6) | −4.0 % | 0.096 µF |

- TCC for CL21A226 X5R: −9.1 % at −40 °C, −4.6 % at 65 °C.
- I assumed 5 % ageing per decade-hour for class 2 parts; no Samsung ageing figure was read.
- C25 (4.7 µF, behind the F1 PTC) is decoupled by F1's resistance and was not counted. C5 and C6 sit at the module, 33 mm of copper from L1; at loop frequencies they still count.
- TI: Table 10-2 (p.32) and §10.2.2.8 (p.31). TI also states "Large values of output capacitance can adversely affect the start-up behavior … as well as the loop stability", and refers to the thermal application report for the maximum.

**Second method.** None. A Bode or load-step measurement needs an oscilloscope, which is not available.

**Unproven.**
- Phase margin.
- The radar module's input capacitance.
- The real ageing figure.

## C023: layout against TI guidance (SLUSEA4D §12.1, p.40)

**Answer.** The critical items match TI's guidance: input loop, BST, SS, FB divider placement, a separate Vout trace to the top resistor, and SW length. The smaller departures are low-impact at this current:
- VIN traces 0.3 to 0.4 mm wide (TI: "as wide as possible").
- Bulk C1 about 3.7 mm from VIN.
- R4's ground return shares C1's GND trace instead of a quiet ground.
- FB tap in the middle of the module feed rather than at C2.
- 1 oz copper (TI recommends 2 oz).

**Evidence.** pcbnew scripts `scratch/scripts/dump_nets.py`, `pad_touch.py` and `pad_links.py` (outputs in `scratch/power_nets.txt`), board coordinates offset by (100, 60) mm.

| TI guideline | Board |
|---|---|
| 0.1 µF as close as possible to VIN and GND | C37: VIN trace 1.16 mm × 0.30 mm; GND trace 0.6 mm × 0.30 mm to pin 4; GND vias 0.73 and 0.87 mm from C37; F.Cu GND zone overlaps pin 4 (0.198 mm²). Meets. |
| GND pin with vias | Pin 4: vias at 0.80 and 1.74 mm, zone on F.Cu, B.Cu GND plane under U2 (rendered `scratch/u2area_B.png`). Meets. |
| SW short and wide | Pin 5 to L1: 2.1 mm × 0.5 mm. Meets. |
| BST capacitor close, trace over 10 mil | C38 adjacent, 0.25 mm traces of 1.2 mm. Matches (0.25 mm ≈ 9.8 mil). |
| FB divider close, separate Vout trace, away from SW, ground-shielded | R3/R4 within 1.4 mm of pin 8. Separate 0.2 mm, 5.5 mm sense trace from (130.0, 76.4). FB is south of U2; SW is north. Both layers carry GND. Meets. R4 pad 2 returns through C1's GND trace (no zone contact): C. |
| SS and RT close | C39 adjacent (1.5 mm). RT tied by a 0.25 mm trace to C1's GND and via the zone. Meets. |
| Input and output capacitors close; VIN/GND wide | C1 at 3.7 mm through 0.4/0.3 mm trace; C2 3 mm past L1. Partly met: C. |

**Second method.** Rendered copper images (`scratch/u2_F.Cu.png`, `scratch/u2area_B.png`) alongside the scripted pad and track geometry. Both come from the same board file. The Gerbers were not compared.

**Unproven.** EMI performance and the switching-node ringing.

## C024: U2 EN voltage in all states of the input switch U15

**Answer.**
- EN is 0 V while U15's PG is asserted, which covers start-up ramp, UVLO, OVLO, latch-off and thermal shutdown.
- EN is at most 1.0 V when VIN is below U15's internal UVP.
- Otherwise EN = 0.4125 × V(+5V) + 0.04 V:

  | +5V | EN |
  |---|---|
  | 3.88 V (lowest with PG high) | 1.64 V |
  | 5.0 V | 2.10 V |
  | 5.5 V | 2.31 V |
  | 6.48 V (highest below OVLO) | 2.75 V |

- That stays below the 5.5 V recommended limit and 6 V abs max, and above the enable threshold (1.28 V max) whenever PG is high.

**Evidence.**
- Divider R40 47k / R41 33k (1 %): worst-case ratio gives +0.03 V.
- The EN pull-up currents Ip 0.7 µA plus Ih 1.4 µA flow through the 19.4 kΩ Thevenin resistance, adding +0.04 V (SLUSEA4D §8.5, p.6; §9.3.6, p.20-21).
- TPS25947 PG (SLVSFC9C §6.5, p.10): 0 V while de-asserted with VIN above VUVP(R); 0.67 to 1.0 V while VIN is below VUVP(F). PG is asserted only when the path is fully on and PGTH is above 1.183 to 1.223 V; de-asserted on PGTH below 1.076 to 1.116 V or any fault except overcurrent (§7.3.11, p.39).
- U2 VEN_FALL minimum is 1.1 V, so 1.0 V reliably disables. U2 VIN is also below its own UVLO in that state.

**Second method.** None; this is a calculation from the netlist and datasheet values.

**Unproven.** None within the states listed. A shorted U15 combined with a non-compliant source above 14.5 V would exceed the EN abs max. That needs two faults and is not assessed.

## C025: D6 duty, orientation and ratings

**Answer.**
- **Duty.** D6 conducts only when +5V falls below +3V3 − VF: at unplug, when PG turns U2 off, or when +5V is shorted. It then carries the +3V3 output-capacitor discharge into the +5V loads, up to about 0.3 to 0.7 A for tens of µs at unplug. Into a +5V short, a brief peak of several amps carries only about 1 mA²s of I²t.
- **Orientation.** Correct on the board: pad 1, the cathode, is on +5V. The supplier footprint's cathode band and the CPL rotation agree with it.
- **Voltage rating.** Reverse voltage is at most 6.5 V (OVLO ceiling) against a 30 V rating; ample.
- **Current rating.** Cannot be confirmed: the maker datasheet was not obtained.

**Evidence.**
- **Netlist.** D6 pin 1 K = +5V, pin 2 A = +3V3.
- **Footprint** `hardware/lib/climasense.pretty/Nexperia_SOD128.kicad_mod`: pad 1 at (0, +2.2), pad 2 at (0, −2.2), 2.1 × 1.4 mm.
  - On the board, pad 1 is at (42.1, 13.4) on +5V and pad 2 at (42.1, 9.0) on +3V3 (pads.txt).
- **Supplier record** `supplier-footprints/C513108.json`: pad 1 at −1.96 mm with a silk bar at −0.88 mm and a circle beside pad 1. Pad 1 is therefore the cathode, on −x at 0°.
- **CPL** D6 at (142.1, −71.2) mm, rotation 90. Rotating JLC's −x pad 1 by 90° counter-clockwise puts it at the board's −y in y-up coordinates. That is the lower pad on the drawing, pad 1 on +5V, consistent.
- **Recommended circuit.** TI: "If the application allows for this possibility, then use a Schottky diode from VIN to VOUT" (SLUSEA4D §11, p.39). D6 follows this recommended circuit.
- **I²t into a +5V short.** C V² / (2R) = 32 µF × 3.3² / (2 × 0.15 Ω) ≈ 1.2 × 10⁻³ A²s.
- **Steady current.** None; this is not a power path.

**Second method for orientation.** Yes. Four independent records agree: netlist pin function, footprint pad position, the supplier's cathode marking and the CPL rotation. The physical check is the diode test in C021.

**Unproven.**
- IF, IFRM and IFSM, and VF at the discharge currents (no PMEG3020EP datasheet).
- Whether the board's two silk dashes beyond pad 1 read as a cathode mark for the owner's inspection (C-level, below).

## C026: how far +3V3 can stand above U2 VIN

**Answer.**
- +3V3 can exceed +5V only by D6's VF at the discharge current. This happens during power-down after PG turns U2 off, and with +5V faults.
- During power-up hold, supervisor hold or the reset button, U2 is running from a +5V above 4.27 V, so +3V3 is below VIN by at least about 1 V.
- TI asks that VIN not fall below VOUT by more than 0.3 V and recommends exactly this Schottky.
- Whether D6's VF stays at or below 0.3 V at 0.3 to 0.7 A and 0 to 40 °C cannot be shown without the PMEG3020EP datasheet. The sibling part's typical VF (0.29 V at 0.5 A, 0.335 V at 1 A, 25 °C) suggests it is near that limit at the high end of the current range. If VF ever exceeded about 0.5 V, U2's HS body diode would share the current.

**Evidence.** SLUSEA4D §11, p.39 ("must not be allowed to fall below the output voltage by more than 0.3 V") and §10.3, p.38. Discharge currents come from the +5V load estimate in C019.

**Second method.** None applies until the D6 data or a measurement exists. A multimeter cannot capture a 50 µs event.

**Unproven.** VF across temperature and current. The fix, if data shows VF above 0.3 V at the expected current, is a lower-VF diode in the same package. TI's recommended topology is already met.

## C027: lift of +3V3 by D6 reverse leakage with the converter off and 5 V present

**Answer.**
- The premise does not occur in this design for the two named cases. Supervisor hold (U16) and the reset button (SW1) act only on the module's EN; U2's EN comes from U15 PG. U2 therefore regulates 3.3 V during both, and D6 leakage is absorbed by the 5.3 mA divider bleed plus the module.
- The converter is off with 5 V present only in U2 thermal shutdown, hiccup (with +3V3 shorted, where leakage is irrelevant), or an assembly fault on U2 EN.
- In those states +3V3 ≈ I_R(D6, VR ≈ 5 V, TJ) × 620 Ω. Reaching the module's 3.6 V abs max needs 5.8 mA of leakage at VR ≈ 1.4 V. Reaching the panel's 4.0 V needs 6.5 mA.
- Without the maker's IR curves this cannot be closed. A web snippet of the Nexperia datasheet (unverified) gives 25 °C IR of 1 mA typical and 3 mA maximum at 30 V; scaled to 5 V or less that points to under about 1.9 V at room temperature.

**Evidence.**
- Netlist: U2 EN pin 2 = BUCK_EN from U15 PG, R40 and R41 only. U16 RESET goes to R53, EN and SW1 only.
- Bleed: R3 + R4 = 620 Ω from +3V3 to GND.
- Calculation: `calc.py`.

**Second method.** None; this cannot be shown without parts or the datasheet.

**Unproven.** IR versus VR and TJ for PMEG3020EP.

## C028: supervisor trip and release against the module minimum and the rail minimum

**Answer.**
- U16 trips at 3.018 to 3.142 V and releases at 3.046 to 3.189 V at its own pin.
- The rail's lowest regulated value is 3.252 V (0 to 85 °C), so release margin is at least 63 mV and static trip margin at least 110 mV. Load-step undershoot and PFM ripple reduce the trip margin; they are unmeasured, estimated at 25 to 50 mV.
- At the module pin, which is 34 to 39 mΩ further downstream, the voltage at trip is at least 3.018 − 0.015 = 3.003 V at a 0.38 A load. That just meets the 3.0 V minimum.
- The margins are positive but thin and unverified (finding B2).

**Numbers and evidence.**
- TLV803EA30: VIT− 3.08 V ±2 %, VHYS 0.9 to 1.5 %, tPD_HL 30 typ / 50 max µs, glitch immunity 10 µs at 5 % overdrive, delay variant A 130 to 270 ms (SLVSES2J §7.5, p.8; §7.6, p.9; Table 12-1, p.26).
- **Copper.**
  - U16 VDD branches off the main +3V3 trace at (132.9, 73.5), 2.6 mm from L1, through 0.2 and 0.4 mm traces that carry no load.
  - The module feed then runs 4.1 mm × 0.6 mm to the FB tap and about 36 mm of 0.6 and 0.4 mm trace to U4 pin 2.
  - R = 34.2 mΩ at 25 °C, 39 mΩ at 60 °C, using 0.49 mΩ/sq for 35 µm copper. Drop is 15 mV at 0.38 A.
- **Load step.** Assumed 0.36 A against about 30 µF at an assumed 80 kHz crossover: ΔV ≈ ΔI / (2π fc C) ≈ 24 mV, more on a step out of PFM.
- **If R3 and R4 were 1 %,** the rail minimum would be 3.208 V and the release margin 19 mV.

**Second method.** The copper resistance was computed from the pcbnew track list and checked against the rendered copper. There is no independent measurement.

**Unproven.** Undershoot, ripple and the resistor tolerance code. The check is the soak test in finding B2.

## C029: restart after short and long input interruptions, and persistent states

**Answer.** Yes for the module.
- Any interruption that takes +3V3 below VIT− holds EN low for 130 to 270 ms after recovery.
- An interruption long enough to take VBUS below UVLO (3.89 to 4.03 V) also restarts U15 and U2 from soft start, and U2 supports a pre-biased start.
- Interruptions shorter than about 50 to 60 µs at heavy load (the +5V hold-up from 5.0 V down to PG falling) ride through.
- After any module reset, the switched rails are forced off: SENS_EN and RADAR_EN have pull-downs, and firmware holds SENS_EN low for 1 s with the radar off.

**States that can persist.**
1. **U15 latch-off** after a circuit-breaker (1.8 to 2.2 A) or thermal trip. It persists until VBUS is cycled to 0 V or below UVP, or EN/UVLO is toggled. In practice that means unplugging. Only a supply interruption deep enough to pull VBUS below UVLO clears it.
2. **Radar module brown-out without a module reset.** +5V can sit at 3.9 to 4.5 V with PG still high. The LD2412 minimum supply is unknown, and recovery depends on firmware.
3. **+3V3_SENS may not discharge** to the sensors' power-on-reset level within the 1 s off-time. There is no SGM2210 output-discharge data and the leakage loads are tiny.
4. **The panel controller has no hardware reset** on module reset. It relies on firmware toggling EPD_RST, which was not checked.

**Evidence.**
- SLVSFC9C Table 7-2 and §7.3.5 (p.28): latch-off until "VIN cycled to 0V and then above VUVP(R) OR EN/UVLO toggle"; PG timing §6.6.
- `firmware/components/board/src/board.cpp:321, 331-336`.
- Hold-up: 18.6 µF effective on +5V (C1 10.7, C44 3.2, C3 4.7) at about 0.35 A gives 1.06 V in about 56 µs.

**Second method.** None; this is read from documents and calculated.

**Unproven.** Items 2 to 4 above, and the firmware's handling of radar and panel hangs.

## C030: EN level, timing and susceptibility

**Answer.**
- **EN low level.** With U16 asserting, EN = VOL + (V3V3 − VOL) × 330 / 10 330: 0.11 V with VOL = 0, at most 0.40 V with VOL = 0.3 V. With the button pressed, EN = 0.11 V.
- The module requires EN at or below 0.25 × VDD (0.75 to 0.83 V), so the margin is at least 0.35 V.
- **Timing.** tRST ≥ 50 µs is met: assertion lasts at least 130 ms from U16, and a button press lasts milliseconds. tSTBL ≥ 50 µs is met through the 130 to 270 ms delay. After release, EN reaches 0.75 × VDD in about 139 µs (τ = R6 × C48 = 100 µs).
- **Susceptibility** is low:
  - C48 sits at U4 pin 3 (1.5 mm).
  - R53 and C48 form a 48 kHz low-pass from the 10 mm RESET net.
  - SW1's shell is grounded.
  - The 33 mm EN trace runs on B.Cu under the module, outside the antenna keep-out.
  - TP33 is a bare EN pad on the back.
  - C48 is 10 nF against Espressif's example of 1 µF. With U16 providing the delay, this is a justified departure: faster reset, lower peak current.

**Evidence.**
- ESP32-C6-WROOM-1 datasheet v1.4: Table 4-8 (p.16), Table 6-3 (VIL_nRST and VIH_nRST, p.26-27), §9 ("usually R = 10 kΩ and C = 1 µF … adjusted based on the power-up timing", p.40).
- TLV803E VOL ≤ 0.3 V at 2 mA (§7.5).
- Routing: pcbnew dump of /EN and /RESET.

**Second method.** None; this is a calculation.

**Unproven.** Field ESD or EFT behaviour.

## C031: peak current through U16 RESET and SW1 when C48 discharges

**Answer.**
- About 9.3 to 10.9 mA peak (V(EN) / 330 Ω at 3.08 to 3.6 V, plus 0.3 mA through R6), decaying with τ ≈ 3.3 µs.
- For U16 this is below the 20 mA abs max but above the 5 mA recommended limit (finding B1).
- For SW1 the rating was not obtained. Tact switches of this type are typically rated 50 mA at 12 V, unverified.

**Evidence.** SLVSES2J §7.1 (output sink/source ±20 mA, p.6) and §7.3 (IRESET 0 to ±5 mA, p.6). Calculation: `calc.py`.

**Second method.** None; this is a calculation.

**Unproven.** U16 output on-resistance (it would reduce the peak), and the SKRTLBE010 rating.

## C032: delay to EN low on a fast collapse, and the risk

**Answer.**
- EN is below 0.25 × VDD at most about 57 µs after +3V3 crosses VIT−: tPD_HL ≤ 50 µs plus about 4.6 to 6.7 µs for (330 + Ron) × 10 nF to fall to 25 %.
- At unplug under heavy load, the rail falls at 13 to 18 V/ms once PG stops U2. D6 also feeds the +5V loads from the +3V3 capacitors. By the time EN is low, the rail is at about 2.1 to 2.35 V.
- So the module and its flash run below their 3.0 V minimum for roughly 15 to 40 µs.
- **Risk.** No damage to the chip (undervoltage only). The risk is corruption of a flash write or erase in progress at that moment (NVS, OTA, or coredump-to-flash, which is enabled in `sdkconfig.defaults:33`). This is a harmless or contained loss-of-data risk, not a hazard.
- **Existing mitigations.** The ESP-IDF brownout detector is not overridden in `sdkconfig.defaults`, threshold not verified. NVS and OTA are designed to tolerate power loss.
- An added warning circuit or more capacitance has no clear net benefit for two bench prototypes.

**Evidence.** SLVSES2J §7.6. Slopes: (0.4 to 0.65 A) / (22 to 48 µF), from `calc.py`. Hold-up path as in C029.

**Second method.** None; capturing it needs an oscilloscope.

**Unproven.** The actual load at unplug, the brownout threshold and the flash part's minimum voltage.

## Datasheet findings (matches, gaps, rejected options)

| Part | Value, bound or gap | Conditions | Source |
|---|---|---|---|
| TPS62932 | VIN 3.8 to 30 V; abs max 32 V | ROC / abs max | SLUSEA4D §8.1 and §8.3, p.5 |
| TPS62932 | EN abs max 6 V, ROC 5.5 V; VEN_RISE 1.21 to 1.28 V; VEN_FALL 1.1 to 1.17 V | | §8.1, §8.5, p.5-6 |
| TPS62932 | VFB 788 to 812 mV (0 to 85 °C), 784 to 816 mV (−40 to 150 °C); IFB ≤ 0.15 µA | | §8.5, p.6 |
| TPS62932 | IHS_LIMIT 2.8 to 4.0 A; ILS_LIMIT 2 to 3 A; IOUT 2 A | | §8.5, p.6-7 |
| TPS62932 | fSW 1000 to 1350 kHz with RT = GND (match) | | §8.5, p.7 |
| TPS62932 | ISS 4.5 to 6.5 µA; CSS ≥ 6.8 nF (match, 10 nF) | | p.4, §8.5 |
| TPS62932 | OVP 112 to 118 % of VREF; UVP 65 %; hiccup | | §8.5, p.7 |
| TPS62932 | tOFF_MIN 140 ns; foldback to about 98 % duty | | §9.3.9, §9.4.6 |
| TPS62932 | BST 0.1 µF X5R+, ≥ 16 V (match, at the minimum rating) | | §10.2.2.5, p.29 |
| TPS62932 | 3.3 V at 1200 kHz: 2.2 µH, COUT 30 µF typical / 10 µF minimum effective (match); maximum not given (gap) | | Table 10-2, p.32 |
| TPS62932 | 100 nF directly at VIN/GND (match); 10 µF typical (C1 8.6 to 10.7 µF effective) | | §10.3, §10.2.2.9 |
| TPS62932 | VIN no lower than VOUT − 0.3 V; Schottky VOUT to VIN (topology match; VF gap) | | §11, p.39 |
| TPS62932 | DRL0008A land 8 × 0.67 × 0.3 mm, row 1.48 mm, pitch 0.5 mm (match) | | p.49 |
| TLV803EA30DBZR | Open drain, VIT− 3.08 V ±2 %, VHYS 0.9 to 1.5 %, delay 130 to 270 ms, tPD_HL ≤ 50 µs; DBZ pin 1 GND, 2 RESET, 3 VDD (match) | | SLVSES2J §7.5, §7.6, Table 12-1, Table 6-1 |
| TLV803E | IRESET ROC ≤ ±5 mA (exceeded, about 10 mA peak, B1); abs max ±20 mA | | §7.1, §7.3, p.6 |
| TLV803E | DBZ land 3 × 1.3 × 0.6 mm, 0.95 mm pitch, 2.1 mm row (match) | | p.44 |
| TPS259474L | Circuit breaker, latch-off; UVLO, OVLO and PGTH thresholds 1.183 to 1.223 V rising / 1.076 to 1.116 V falling; RON ≤ 45 mΩ; ILIM 1.8 to 2.2 A at 1.65 kΩ; PG low 0 V (VIN > VUVP), ≤ 1 V (VIN < VUVP) | | SLVSFC9C §4, §6.5 |
| XAL4020-222 | 2.2 µH ±20 %; DCR 38.7 mΩ max; Isat 5.6 A; Irms 4.0 A | 25 °C | Coilcraft Document 806-1, revised 02/25/26 |
| ESP32-C6-WROOM-1 | VDD 3.0 to 3.6 V; abs max 3.6 V; VIL_nRST ≤ 0.25 × VDD; tSTBL and tRST ≥ 50 µs; TX peak 382 mA; RC example 10 kΩ / 1 µF (example, not a requirement) | | v1.4: Tables 6-1, 6-2, 6-3, 4-8, 6-4; §9 |
| GDEY0213B74 | VCI abs max 4.0 V | | spec 2021-03-17 §6.1 |
| TPS25200 | IN 2.5 to 6.5 V; IOS 590 to 710 mA at 150 kΩ, 40 to 130 mA at 1100 kΩ | | SLVSCJ0F §5.3, §5.5 |
| Samsung MLCC | DC bias at 3.3 V / 5 V: CL21A226 −32.8 % / −51.3 %; CL10A106 −34.5 % / −52.8 %; CL21A475 −16.5 % / −31.8 %; CL10A105KB8 −18.4 %; CL05A105 −27.6 %; CL05B104KO5 −4.0 % / −9.5 %; CL05B103 about 0 % | typical, 25 °C | product.samsungsem.com part pages |
| USB Type-C | Cable output 4.75 to 5.5 V at 0 A, 4.0 to 5.5 V at 3 A; IR drop 500 mV VBUS + 250 mV GND | | Type-C R2.0 §4.8.1 Fig 4-38, p.226; §4.4.1, p.140 |
| PMEG3020EP | **Gap:** VF, IR, IFSM and pinning not obtained (maker site and four distributors refused) | | — |
| PMEG3020EPAS | **Rejected** as evidence: different part and package (DFN2020D-3); family indication only (VF 290 mV at 0.5 A typical; IR 435 µA typical / 2.5 mA max at 30 V) | 25 °C | Nexperia datasheet, 19 Jan 2015 (mirror) |
| SGM2210, LD2412/LD2410S, SKRTLBE010, RESI PTFR | **Gap:** not obtained | | — |

## Findings

No A-level finding: in the intended use, no absolute maximum is passed, no pin, polarity, rotation or land is wrong, and no credible hazard was found. The C021 assembly faults can exceed the module's abs max, but they are detectable before power by the checks listed there. They are a check item, not a design fault.

| # | Priority | Anchor | Defect | Source / calculation | Smallest check or correction |
|---|---|---|---|---|---|
| B1 | B | U16 pin 2 RESET, R53 (330 Ω), C48 (10 nF), net /RESET and /EN | When asserting, U16 discharges C48 at 9.3 to 10.9 mA peak (τ 3.3 µs), above TLV803E's recommended IRESET of ±5 mA but within the ±20 mA abs max. SW1 sees the same peak. | SLVSES2J §7.3 and §7.1, p.6; `calc.py` | Accept with this rationale, or change R53 to 1 kΩ: peak 3.6 mA; EN low at most 0.57 V against 0.75 V needed; EN fall τ 10 µs, which adds about 10 µs to C032. Recommended value: R53 1 kΩ, only if a margin to the recommended limit is wanted. |
| B2 | B | U16 (sense at its +3V3 branch from (132.9, 73.5)); R3/R4; U4 pin 2 | Supervisor margins are positive but thin and unverified: release VIT+ max 3.189 V against rail minimum 3.252 V (63 mV); trip 110 mV static minus unmeasured undershoot and PFM ripple; module pin at trip at least 3.003 V. Depends on R3/R4 being 0.1 % (inferred). | C028 | Confirm the RESI tolerance code. On the prototypes, run a soak test of at least 1 h with continuous Wi-Fi TX, LD2410S on if fitted, and panel refreshes, logging unexpected resets (`esp_reset_reason`; CHIP_PU resets show as power-on resets) and the TP2 DC voltage. Any unexpected reset with USB held means the margin is insufficient. Correction then: raise Vout by about 1 % (R3 = 475 Ω) or add output capacitance. |
| C1 | C | U2 area: C1 (3.7 mm from VIN), VIN traces 0.3 to 0.4 mm, R4 pad 2 GND on C1's return trace, FB tap at (130.0, 76.4) | Departures from TI layout guidance; benign at under 1.1 A. | SLUSEA4D §12.1, p.40 | None needed for the prototypes. In a later revision: widen VIN, give R4 a direct via to the plane, and tap FB at C2. |
| C2 | C | D6 footprint silkscreen (`Nexperia_SOD128.kicad_mod`, two dashes at y = +3.35) | No conventional cathode band. The owner's visual inspection relies on a non-standard mark; JLC places by CPL, which is verified correct. | footprint file; C513108 supplier record | Add a cathode bar at the pad 1 end in a later revision. For the prototypes, use the diode test in C021. |

**Missing evidence (not defects):**
- PMEG3020EP VF and IR curves (C025 to C027).
- Maximum stable COUT (C022).
- SGM2210 dropout and output discharge.
- LD2412 and LD2410S supply ranges.
- SKRTLBE010 rating.
- ESP-IDF BOD level.
- All transient data (no oscilloscope).

## Checked and found right

- **U2 pinout and land.** Pinout, land pattern (DRL0008A) and placement rotation match: supplier pad 1 maps to board (36.74, 18.10).
- **U16 pinout and land.** Pinout (TLV803EA30 without pinout letter: 1 GND, 2 RESET, 3 VDD), land pattern (DBZ) and rotation match.
- **D6** orientation and placement.
- **L1:** saturation, RMS current, ripple and the TI-recommended value.
- **Capacitors:** BST, SS and VIN 100 nF meet TI's requirements.
- **Feedback divider** sets 3.307 V nominal.
- **Thresholds:** EN range in every U15 state; PG falling (≥ 3.88 V) keeps U2 above its 3.8 V VIN minimum. Start-up sequencing: U15 PG, then U2 soft start, then U16 (130 to 270 ms), then EN.
- **ESP32 timing:** tSTBL and tRST met; EN low level has margin.
- **Firmware** forces the switched rails off at boot.
- **DRC** (on a copy in `scratch/drc/`): 0 unconnected items. The only violations are library-mismatch items.
- **Values agree** between the BOM, CPL and parts.csv for every part used above.

## Could not check

- PMEG3020EP data.
- Loop stability and transients (no oscilloscope or board).
- Real IR of the cable and charger in use.
- Gerber-versus-board comparison for the converter area (not done).
- U2 behaviour with FB floating.
- Firmware handling of panel and radar hangs.

## Summary table

| ID | Answer | Evidence class | Second method |
|---|---|---|---|
| C018 | Parts suited to load and input; C1 about 10 µF effective | read, calculated | yes |
| C019 | At least 4.53 V at U2 VIN at 0.65 A; U2 at 75 % duty, far from dropout | read, calculated | yes |
| C020 | 3.236 to 3.378 V; inside all load limits | calculated | no |
| C021 | R3 open, R4 short, FB–GND or FB–SS bridge, FB open, or D6 reversed causes overvoltage; all but open FB found by DMM before power | measured (pads), read, calculated | yes |
| C022 | About 32 µF typical, 22 to 38 µF; at least TI's 10 µF minimum; maximum unproven | read, calculated | no |
| C023 | Critical loop items match; minor C-level departures | measured (pcbnew) | yes (render) |
| C024 | 0 V or ≤ 1 V when U15 off or faulted; 1.64 to 2.75 V when PG high; within ratings | calculated | no |
| C025 | Power-down and fault discharge only; orientation correct; 30 V ample; current rating not confirmed | read, measured (pads) | yes (orientation) |
| C026 | Up to VF(D6), only after PG stops U2; ≤ 0.3 V not proven | cannot be shown without parts | no |
| C027 | Premise does not occur (U16 and SW1 do not stop U2); fault-state lift needs IR data | calculated, cannot be shown without parts | no |
| C028 | Trip 3.018 to 3.142 V, release 3.046 to 3.189 V; rail minimum 3.252 V; module pin at least 3.003 V at trip; thin margin (B2) | calculated, measured (copper) | no |
| C029 | Module and switched rails restart cleanly; U15 latch-off persists until replug; radar, panel and sensor-rail residual states unproven | read, calculated | no |
| C030 | EN at most 0.40 V asserted; timing met; low susceptibility | calculated | no |
| C031 | About 10 mA peak; above the 5 mA recommended limit, within the 20 mA abs max (B1) | calculated | no |
| C032 | EN low at most 57 µs after trip; rail about 2.1 to 2.35 V by then; flash-write risk, no chip damage | calculated | no |
