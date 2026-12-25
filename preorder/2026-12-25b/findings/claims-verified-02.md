# Blind review e1255c59: ClimaSense 2.0, 3.3 V converter, supervisor and EN chain

Reviewer: blind review sub-agent. Inputs: only this folder (`BRIEF.md`, `CONTEXT.md`, `hardware/`, `fab/`, `order/`,
`mechanical/`, `firmware/`, `supplier-footprints/`) and the public maker documents listed in section 3. No parent or sibling
folder, project guide, history or earlier report was opened.

## 0. Inherited hints and missing inputs

- **Inherited hints:** none. The parent message only named the brief. `AGENTS.md` and `CLAUDE.md` contain process rules
  only, with no engineering content.
- **Comments in the files** were treated as claims. The firmware comments had been removed. Nothing a designer stated was
  used as a source.
- **Missing inputs:**
  - **No measurements exist.** `CONTEXT.md` says no board of this revision has been built.
  - **PMEG3020EP (D6) datasheet: not obtained.** Every Nexperia URL returned a refusal page; LCSC and Digi-Key returned
    HTML or Cloudflare pages. Only the title "30 V, 2 A low VF Schottky barrier rectifier" was seen. D6 VF, IR and IFSM
    curves are therefore unknown.
  - **Samsung CL21A226MAQNNNE:** no DC-bias curve. Only the product page was available (X5R, 22 µF ±20 %, 25 V, status NRND).
  - **Yageo RT datasheet:** the PDF was refused. TC (D = ±25 ppm/K) and 0402 power (62.5 mW) come from a search snippet of
    the v15 sheet only.
  - **Espressif hardware design guidelines:** the site did not connect. The module datasheet v1.4 and chip datasheet v1.6
    were used instead.
  - **Radar modules (HLK-LD2412, HLK-LD2410S):** no supply-range, input-capacitance or inrush data.
  - **TI application note on large output capacitance and loop stability:** not obtained.
  - **ESP-IDF brown-out threshold for the ESP32-C6, and the module flash's minimum voltage:** not obtained.

All scratch work is in `scratch/` (one folder per download, scripts in `scratch/scripts/`, calculations in
`scratch/calc/margins.py` with output `margins.txt`).

Coordinates: `pads.txt` gives board coordinates; pcbnew and Gerber coordinates are board + (100, 60) mm.

## 1. Findings summary

No priority A findings.

| # | Prio | Topic | Anchor | Smallest check or correction |
|---|---|---|---|---|
| F-B1 | B | A single feedback fault (R3 open, R4 short, FB bridged to GND, FB pin open) drives +3V3 to about 0.98·VIN, up to 5.4 V. OVP cannot see it and nothing clamps 3V3 below 5 V. | U2 pin 8 /FB; R3 (`parts.csv:62`); R4 (`parts.csv:63`); +3V3 net | Before first power: measure TP2 to GND resistance and run a diode test across D6 (C021). Do not power on an out-of-range reading. |
| F-B2 | B | The supervisor sinks 6.5–9.8 mA peak when it discharges C48 through R53 = 330 Ω. TI's recommended RESET current is ±5 mA (absolute maximum 20 mA). | U16 pin 2 /RESET; R53 (`parts.csv:103`); C48 (`parts.csv:44`) | R53 → 680 Ω gives ≤ 4.9 mA peak. EN-low level and timing stay well within spec. |
| F-B3 | B | Worst-case trip (3.018 V at U16) less the copper drop to U4 (17 mV at 0.5 A, 21 mV at 85 °C) is about 3.00 V at the module pin: zero margin to the module's 3.0 V minimum. | U16 pin 3 VDD (tap 3.4 mV/A above the regulation point); U4 pin 2 (30.9 mΩ below it) | Accept for prototypes. For the next layout, take U16 VDD from U4 pin 2 (a Kelvin trace) so the supervisor senses the module voltage. No 3.1 V TLV803E variant exists (section C028). |
| F-C1 | C | A 0.6 mm +3V3 trunk trace runs under the L1 body, 0.195 mm (copper) from the L1 SW pad. The mask web is 0.145 mm. Any bridge would be hidden and cannot be found with a meter. | Trace 134.8,73.4 → 133.0,73.4 (pcbnew) on F.Cu; L1 pad 1 at 135.26,74.385 | Next layout: route the trunk outside the L1 pads, or keep ≥ 0.3 mm. |
| F-C2 | C | Input capacitor C1 (22 µF) sits about 3 mm from U2. Its GND pad, R4's GND and U2 pin 1 return through tracks (pad zone connection NONE) to vias. The 100 nF C37 is correctly at the pins. | C1 pad 2; R4 pad 2; U2 pins 1, 4 | Next layout: pour GND solidly under C1, U2 pin 4 and the divider; add vias at C1 GND. |
| F-C3 | C | CL21A226MAQNNNE is marked NRND by Samsung (replacement CL21A226MAYNNN). | C1, C2, C5, C35 (`parts.csv:2,3,6,32`) | Check stock at order; same value and size. |
| F-C4 | C | The firmware brown-out history (`Brownout`, `Lockout`) only advances on `ESP_RST_BROWNOUT`. Every supervisor-driven EN (CHIP_PU) reset gives a power-on reason and clears it, so the two-brown-out lockout is rarely reachable. | `firmware/components/board/include/board/source_current.h:37-54`; `board.cpp:66,220-222` | Confirm the intended behaviour. If the lockout is wanted, also count POWERON resets with an RTC-valid marker, or log through NVS. |
| F-C5 | C | A computer port behind a bus-powered hub may give only 4.40 V (USB 2.0 low-power port; the standard was not downloaded). That is below the worst-case eFuse UVLO and PG rising thresholds (4.426 V, 4.421 V), so a unit may not start for programming. | R44/R34/R35 (UVLO); R38/R39 (PGTH) | Note in the programming instructions: use a direct root port. |

Missing evidence, which is not a defect, is listed in section 4.

---

## 2. Answers by question

### C018: suitability of U2, L1 and the input, bootstrap and soft-start capacitors

**Answer.** U2, L1, C38 (BST) and C39 (SS) match TI's requirements, and L1 is TI's table value. L1 cannot saturate even at
U2's maximum high-side current limit. Thermal rise and soft-start inrush are small. The input capacitors meet TI's
10 µF + 0.1 µF requirement.

**Numbers and evidence**
- **U2 TPS62932DRLR** (TI SLUSEA4D, Aug 2022):
  - The input range used, 4.06–5.5 V, lies within the recommended 3.8–30 V (§8.3).
  - Rated IOUT 2 A. The board's 3V3 peak is about 0.5–0.6 A (module 0.5 A minimum supply capability, §8.3 of the module
    datasheet, plus sensors).
- **Thermal:**
  - Estimated U2 loss at 0.5 A is ≤ 0.2 W (conduction 0.25 A²·(0.7·76 + 0.3·32 mΩ) ≈ 16 mW plus switching and
    quiescent).
  - Temperature rise is ≤ 22 °C with RθJA 112.2 °C/W (JEDEC; the EVM value is 60.2 °C/W, §8.4).
  - Thermal shutdown is at 165 °C. Large margin.
- **L1 XAL4020-222MEC** (Coilcraft Doc 806-1, rev 02/25/26):
  - 2.2 µH ±20 % equals TI Table 10-2 for 3.3 V at 1200 kHz.
  - Isat 5.6 A (30 % drop) > U2 high-side current limit maximum 4.0 A (§8.5). Saturation is excluded even in overload or
    short circuit.
  - Irms 4.0 A (20 °C rise) against ≤ 0.6 A of load. DCR loss ≤ 0.6²·38.7 mΩ = 14 mW.
  - Ripple 0.15–0.74 A over 4.0–5.5 V input, L ±20 % and f 1.0–1.35 MHz (`margins.txt`). Peak IL ≤ 0.6 + 0.37 ≈ 1 A,
    below the low-side current limit minimum of 2.0 A, so normal load cannot trip a current limit.
  - SRF 52 MHz ≫ 1.2 MHz.
- **C38 BST 100 nF 16 V X7R 0402:** TI asks for 100 nF, X5R or better, ≥ 16 V. Matches. BST−SW absolute maximum is 6 V
  against about 5 V across the capacitor.
- **C39 SS 10 nF 50 V X7R:** TI requires ≥ 6.8 nF and that SS not float. Matches.
  - tSS = C·VREF/ISS = 1.23–1.78 ms (1.11–1.96 ms with ±10 % capacitance).
  - Inrush into Cout = C·3.35 V/tSS: 41 mA (15 µF), 82 mA (30 µF), 164 mA (60 µF with the radar), all ≪ 2 A.
- **Input capacitors:**
  - TI requires 10 µF + 0.1 µF at VIN/GND (§10.2).
  - Fitted: C37 100 nF 50 V directly at pins 3/4 (1.16 mm trace). C1 22 µF 25 V X5R about 3 mm away. C3 10 µF 25 V and
    C44 4.7 µF 50 V on +5V.
  - At 5 V bias the 22 µF part keeps an estimated ≥ 10 µF, so the requirement is met on C1 alone.
  - Input RMS current is about IOUT·√(D(1−D)) = 0.5·0.46 ≈ 0.23 A, trivial for 0805 MLCCs.

**Second method.**
- Saturation: compared directly against the datasheet table (Isat versus ILIM_HS,max) instead of the ripple calculation.
- Soft-start: the time was cross-checked by charge balance (Q = C·V against ISS).

**Unproven.**
- Actual U2 junction temperature on this 1 oz board (no thermal measurement).
- The bias-derated value of C1 (no Samsung curve).

### C019: lowest compliant source and cable voltage at peak load; converter and other supply input needs

**Answer.**
- At the worst compliant Type-C source and cable, U2 VIN stays ≥ 4.44 V at 1.0 A total and ≥ 4.28 V at 1.5 A.
- That is well above what the buck needs (≤ 4.13 V even without frequency foldback), what the LDO needs (3.68 V) and the
  eFuse PG falling threshold (≤ 4.035 V).
- PG margin becomes thin (57 mV) only at the eFuse current limit of 2.2 A.

**Numbers and evidence**
- **Source model:** USB Type-C R2.0 §4.4.1 (cable IR drop ≤ 500 mV VBUS + 250 mV GND at rated current) and §4.8.1
  Fig 4-38 (4.75–5.5 V at 0 A, 4.0 V minimum at 3 A).
  - Modelled as V_J1,min = 4.75 V − 0.25 Ω·I at the device receptacle (lower edge of the envelope).
- **Board copper** (scripted nodal solver `netres.py`, 25 °C):
  - J1 to U15: 4 mΩ. U15 RON: 45 mΩ maximum (TPS25947 SLVSFC9C). +5V U15 OUT to U2 VIN: 21.6 mΩ.

| Total current | J1 | +5V | U2 VIN |
|---|---|---|---|
| 0.5 A | 4.625 V | 4.601 V | 4.594 V |
| 1.0 A | 4.500 V | 4.451 V | 4.438 V |
| 1.5 A | 4.375 V | 4.301 V | 4.282 V |
| 2.2 A (eFuse ILIM max) | 4.200 V | 4.092 V | 4.064 V |

- **Buck input needs:**
  - Duty: 3.35 V at 0.5 A with RDSon 76 mΩ, DCR 38.7 mΩ and copper; Dmax 98 % with foldback (tON_max 7 µs) gives
    VIN ≥ 3.51 V.
  - Without foldback, tOFF_min 140 ns at 1.35 MHz gives Dmax 81 %, so VIN ≥ 4.13 V. Covered from 1.5 A down.
  - The U2 UVLO falling maximum of 3.5 V and rising maximum of 3.8 V are not limiting.
- **eFuse thresholds** (R38 26.1 k/R39 10 k for PGTH; R44 + R34 196 k, R35 150 k for UVLO; 1.183–1.223 V reference):
  - PG falling at +5V: 3.879–4.035 V. PG rising: 4.264–4.421 V.
  - VBUS UVLO rising: 4.268–4.426 V. VBUS UVLO falling: 3.882–4.038 V.
  - Startup therefore needs ≥ 4.43 V at J1 at the startup current. A compliant source gives ≥ 4.75 V at no load.
- **U3 SGM2210-3.3** (Rev B.2): dropout 380 mV at 300 mA over full temperature, so VIN ≥ 3.68 V. Margin ≥ 0.6 V.
- **U13/U14 TPS25200:** IN 2.5–6.5 V recommended, so no constraint. Each adds ≤ 99 mΩ·I of drop to its load.
- **Dedicated 5 V / 2 A USB-A charger:** treated as 4.75 V minimum at the port with the same 0.25 Ω cable. BC 1.2 and
  USB 2.0 were not downloaded. Same table as above.

**Second method.** Hand check of the +5V copper path by counting squares (agreed with the solver within 5 %). The
supply-current points were also checked against the TPS25947 ILIM band (1.80–2.20 A at 1.65 kΩ).

**Unproven.**
- The real peak board current (radar, CO2 sensor and e-paper peaks not quantified). A realistic peak of ≤ 1 A is assumed.
- BC 1.2 and USB 2.0 port minimums.
- The radar's own supply minimum.

### C020: Vout range over tolerance, temperature and feedback current against the load limits

**Answer.** Vout = VFB·(1 + 383/120) is 3.353 V nominal, 3.2905–3.4167 V over 0–85 °C and 3.2657–3.4420 V over
−40–150 °C. With load-step and ripple allowances it stays within the module's 3.0–3.6 V range and well below the panel's
4.0 V absolute maximum.

**Numbers and evidence**
- **VFB** (§8.5): 792–808 mV at 25 °C; 788–812 mV at 0–85 °C; 784–816 mV at −40–150 °C.
- **Resistors:** R3/R4 0.1 %, ±25 ppm/K (Yageo RT, snippet only). The ratio error is ≤ ±0.2 % plus ≤ 0.33 % over 65 K
  worst case (included).
- **IFB** ≤ 0.15 µA × R3 (383 Ω) = 0.06 mV, negligible. The low divider impedance makes feedback current irrelevant.
- **Allowances:**
  - Load-step ≈ ΔI/(2π·fc·C): 0.38 A with about 50 kHz and 28 µF gives about 43–48 mV (estimate; loop not measured).
  - Ripple ≤ 0.74 A/(8·1.2 MHz·15.5 µF) ≈ 5 mV plus ESL; 15 mV allowed.
- **Module pin (U4 pin 2)** is 30.9 mΩ·I below the regulation tap (scripted solver), i.e. 15–19 mV at 0.5 A.
  - Lowest: 3.2905 − 0.019 − 0.048 − 0.015 ≈ 3.21 V ≥ 3.0 V.
  - Highest: 3.4167 + 0.048 + 0.015 ≈ 3.48 V ≤ 3.6 V (U4 absolute maximum 3.6 V, ESP32-C6-WROOM-1 v1.4).
- **Panel** VCI absolute maximum 4.0 V (GDEY0213B74 spec in `mechanical/`). Satisfied.

**Second method.** Corner values recomputed by hand from the extreme VFB values (0.788·4.1948 = 3.3055 before
resistor tolerance), consistent with the script.

**Unproven.**
- Loop crossover and load-step amplitude (no oscilloscope).
- The individual sensor supply ranges (not in scope documents).

### C021: single assembly faults that raise +3V3 or a pin above its maximum; pre-power detectability

**Answer.**
- Four single faults drive +3V3 close to VIN (≈ 4.4–5.4 V), destroying U4 and possibly the panel and sensors of one unit:
  R3 open, R4 short, an FB-to-GND bridge, or U2 FB pin open (uncertain).
- D6 fitted reversed raises +3V3 to about 4.6–4.8 V.
- All except a lifted FB pin can be found before power with a multimeter (**F-B1**).
- This is a contained loss of one unit and not a safety hazard: the source is 5 V and the eFuse limits current to ≤ 2.2 A.

**Numbers and evidence**
- **Why OVP does not help:**
  - TPS62932 OVP compares FB with 112–118 % of VREF (§9.3). In these faults FB is at or near 0 V (R4 short, FB–GND
    bridge) or carries no output information (R3 open, FB open).
  - The converter then runs at maximum duty (98 %), so Vout ≈ 0.98·VIN.
  - D6 conducts only when 3V3 > +5V + VF. U14 clamps only its output (5.25–5.55 V). No zener or TVS exists on +3V3
    (`nets.csv` +3V3 member list).
- **Parts overstressed:**
  - U4 VDD33 absolute maximum 3.6 V.
  - Panel VCI absolute maximum 4.0 V (only if fitted).
  - U16 VDD (6.5 V) survives.
  - R3 at R4-short: 5.4²/383 = 76 mW for as long as power stays on, against 62.5 mW rated. Secondary.
- **D6 reversed (rotation error):** +5V forward through D6 gives +3V3 ≈ +5V − VF ≈ 4.6–4.8 V. The CPL rotation is correct
  (`orient.py`: pad 1 = cathode = +5V matches JLC C513108), so this needs a placement error.
- **Bridges at U2 SOT583** (pins 1–4: RT, EN, VIN, GND; 5–8: SW, BST, SS, FB):
  - Pin 7–8 (SS–FB) is the only FB neighbour. Outcome uncertain: regulation reference equals feedback.
  - RT–EN, EN–VIN, VIN–GND, BST–SW and 3V3–BUCK_EN bridges only cause loss of function.
  - An EN–VIN bridge puts EN at VBUS (≤ 5.5 V from a compliant source, ≤ 6.54 V at OVLO). The 6 V absolute maximum is
    passed only with a non-compliant source above 6 V.
  - BST–SS overstresses SS (6 V absolute maximum). Damage confined to U2.
- **Gap scan** (`gaps.py`, Collide at 0.1–0.5 mm):
  - No +3V3 to +5V copper within 0.5 mm.
  - No FB copper within 0.3 mm of GND or 3V3. Closest are SS and pin 7, ≤ 0.20 mm (the package pitch).
  - +3V3 is within 0.2–0.25 mm of EPD_VSH2 (C20:1) and EPD_VGH. Those rails come from the panel's boost, which is fed from
    3V3, so a bridge there only causes loss of function.
  - +3V3 trunk at 0.195 mm from the L1 SW pad (**F-C1**). A bridge there bypasses L1. The likely result is output current
    pulses limited by OVP, near 3.7–3.96 V (115 % ±3 %), above 3.6 V. This is a hidden but improbable bridge under a
    0.145 mm mask web.

**Pre-power check (the smallest useful check)**
- **Check 1 — resistance.** Unpowered, measure TP2 (+3V3) to TP4/GND, both meter polarities.
  - Expected ≈ 470–503 Ω: R3 + R4 = 503 Ω in parallel with IC paths that are high at meter voltages.
  - < 420 Ω points to an R4 short or a 3V3 short. > 600 Ω means R3 is open.
  - Action: outside 420–520 Ω, do not power. Inspect R3/R4 and U2 pins 7–8 under magnification and rework, then
    re-measure. Compare the two units.
  - This detects R3 open and R4 short (the material faults) before any exposure.
- **Check 2 — diode test across D6** on the top-side SOD128 pads.
  - Red on +3V3 pad 2, black on +5V pad 1 must read the Schottky drop (about 0.1–0.3 V).
  - Reversed probes must read high or ≥ 0.5 V (the U2 high-side body-diode path).
  - A low reading in the reversed direction means D6 is reversed: do not power.
- **Not detectable by meter:**
  - A lifted FB pin and an SS–FB bridge: only visual inspection, angled, under magnification.
  - The hidden L1 bridge.
- **Exposure:** begins at the first plug-in. The board lies component side down on spacers, supervised, so exposure is
  bounded to one unit's ICs.
- **First-power check:** read TP2 immediately. If > 3.45 V, unplug at once.

**Second method.**
- Netlist reading (`nets.csv`) of the +3V3 and /FB members.
- Independent scripted copper-gap scan on the board file.
- Gerber F_Cu parse of the L1 area (pads `R 3.4×0.98` at 135.26/74.385 and 72.015; 0.6 mm draw at y = 73.4).
- KiCad DRC on a scratch copy: 0 unconnected, 0 parity errors.
- Shared assumption: the Gerbers match the board file (they agree at every point checked).

**Unproven.**
- Behaviour with FB floating or bridged to SS.
- The voltage with L1 bypassed.
- The meter reading of unpowered IC paths on the 3V3 net.

### C022: effective output capacitance over bias, ageing and temperature; with and without the plug-in module

**Answer.**
- About 15.5 µF minimum, about 28 µF typical and about 37 µF maximum on the board, not counting the module's internal
  capacitors.
- This is above TI's 10 µF minimum and close to TI's typical 30 µF for 3.3 V at 1.2 MHz with 2.2 µH.
- With the radar behind U14 it can reach about 60 µF. That is outside TI's table, so stability is unproven, but the
  capacitance is decoupled by U14's ≤ 99 mΩ.

**Numbers and evidence**
- **Estimates at 3.35 V bias:**
  - C2, C5 (22 µF 0805 25 V X5R): minimum 7.1 µF, typical 13.2 µF each. Assumed 50–60 % retained under bias, −20 %
    tolerance, −15 % X5R at 85 °C, ageing about 2.5 % per decade-hour. Samsung curve not obtained.
  - C17 (1 µF 0603 50 V): 0.47/0.8 µF.
  - C40, C7 (1 µF 0402 25 V): 0.33/0.5 µF each.
  - C6 (100 nF X7R): 0.07/0.09 µF.
  - Total: 15.5/28 µF, about 37 µF maximum.
- **TI SLUSEA4D Table 10-2** (3.3 V, 1200 kHz, 2.2 µH): typical effective Cout 30 µF, minimum 10 µF. Values outside the
  table need a stability study.
- **Plug-in module (radar J6) behind U14:** its input capacitance is unknown. Assumed ≤ 20 µF plus C41 (0.33–0.5 µF).
- **Large Cout:** in peak-current-mode control this mainly lowers crossover and slows the transient response. The series
  resistance of U14 adds damping.

**Second method.** None that is independent without parts. Capacitance can only be shown with a bias curve or a
measurement (cannot be shown without parts).

**Unproven.**
- The DC-bias curve.
- The module's internal and the radar's input capacitance.
- Phase margin.

### C023: layout against the maker's guidance

**Answer.** It mostly follows TI §12.1:
- C37 at VIN/GND, short BST and SS loops, the divider at FB away from SW, and a separate Kelvin sense trace.
- Deviations:
  - The 22 µF input capacitor is about 3 mm away with track-only ground returns (**F-C2**).
  - 1 oz instead of TI's recommended 2 oz copper.
  - The +3V3 trunk runs under L1 near SW (**F-C1**).

**Numbers and evidence** (`u2area.py`, `gndtrk.py`, `zones.py`)
- "Same layer": U2, L1, C1, C2, C5, C37 and C38 are all on F.Cu. Matches.
- "0.1 µF as close as possible to VIN and GND": C37 connects to pin 3 by 1.16 mm of 0.3 mm trace and to pin 4 by about
  1 mm. Matches.
- "Input capacitors as close as possible, wide traces, sufficient vias":
  - C1 is about 3 mm away. Its GND pad has zone connection NONE and returns through tracks to vias at 139.5,77.8 and
    139.5,80.0.
  - U2 pin 4 has a FULL zone connection and 2 vias (137.2,75.95; 137.9,75.3).
  - Partial match (F-C2).
- "BST cap close, > 10 mil": C38 is about 1.2 mm away on 0.25 mm (9.8 mil) traces. Matches, essentially.
- "Feedback divider close to FB, separate VOUT trace, away from SW, ground shield":
  - R3 and R4 sit directly below pin 8 (1.4 + 0.9 mm, 0.25 mm traces), on the side away from SW.
  - A 0.2 mm sense trace taps the trunk 4 mm downstream of L1.
  - R4's ground joins C1's GND pad (input-loop current), not a quiet ground (F-C2).
- "SS and RT close": C39 is about 1.2 mm away. RT (pin 1) goes by track to C1:2. Matches.
- 2 oz is only recommended. At ≤ 0.6 A, 1 oz is adequate (+3V3 trunk 31 mΩ to the module).
- Only GND zones exist (F.Cu and B.Cu); +3V3 and +5V are tracks.

**Second method.** Gerber F_Cu and F_Mask parse in the U2/L1 window confirmed the copper geometry and mask openings
(L1 mask roundrect 3.5 × 1.08 mm).

**Unproven.** EMI and switching-node ringing; ground-pour drops (not modelled).

### C024: EN pin voltage in all input-switch states and at the highest input

**Answer.** U2 EN (/BUCK_EN = U15 PG with R40 47 k to +5V and R41 33 k to GND) is:
- ≤ 1.0 V whenever U15 is off or PG is low (below EN falling minimum 1.1 V);
- 1.80–2.31 V in normal operation;
- 2.74 V at the highest input the eFuse passes (OVLO 6.54 V).

All are within the recommended ≤ 5.5 V and the absolute maximum 6 V.

**Numbers and evidence**
- **U15 off** (UVLO, OVLO, latched fault, VBUS absent): +5V decays toward 0 and PG is low, so EN ≈ 0 V.
- **VIN below U15 UVP:** VPGD is 0.67–1.0 V (TPS25947 §7.5). That is below EN falling 1.1 V, and +5V < 2.64 V is also
  below U2's UVLO, so the buck stays off twice over.
- **PG low, +5V between 3.88 and 4.42 V:** EN = PG VOL ≈ 0.1–0.3 V (with 41 mV from the EN pull-up currents Ip + Ih into
  19.4 kΩ).
- **PG released:** EN = +5V·33/80 + 19.4 kΩ·2.1 µA.
  - 1.80 V at 4.27 V (PG rising minimum), 2.10 V at 5.0 V, 2.31 V at 5.5 V, 2.74 V at 6.54 V.
  - Every value exceeds the EN rising maximum of 1.28 V. Margin ≥ 0.48 V.
- **PG pin absolute maximum 6.5 V,** recommended 5 V: the pin sees the same ≤ 2.74 V. Matches.

**Second method.** Hand calculation of the divider alone, without the pull-up currents (2.062 V at 5 V), plus a reading of
the eFuse PG state table. The two agree.

**Unproven.** None material.

### C025: D6 duty in power-down and faults, orientation, ratings

**Answer.**
- D6 (PMEG3020EP, cathode on +5V, anode on +3V3) is the Schottky bypass TI recommends.
- It conducts only after VBUS loss, once +5V decays below 3V3 − VF, carrying the +5V loads from the 3V3 capacitors
  (≤ about 0.2 mJ).
- Orientation is correct by three methods. The 30 V / 2 A ratings far exceed the duty (≤ 6.5 V reverse, ≤ 0.5 A
  forward).

**Numbers and evidence**
- **Power-down sequence:**
  - VBUS removed: PG falls at +5V 3.88–4.04 V (tPGD 12 µs), and the buck stops with 3V3 still about 3.35 V.
  - 3V3 decays at its load rate. +5V decays with U3, U13 and the dividers.
  - When +5V < 3V3 − VF, D6 shares the 3V3 charge with the +5V loads: tens to hundreds of mA for µs to ms.
- **Faults:**
  - +5V shorted while 3V3 is up: discharge of ≤ ½·37 µF·3.4² ≈ 0.21 mJ through D6, with a peak limited only by ESR and
    copper (estimated tens of A for µs). IFSM unknown (gap).
  - Overvoltage: reverse voltage ≤ +5V maximum = 6.54 V at OVLO (VBUS higher is disconnected by U15), against 30 V.
  - Buck feedback fault (3V3 ≈ 0.98·VIN): D6 stays reverse-biased by about 0.1 V, does not clamp and is not stressed.
- **Orientation:**
  - (1) `nets.csv:11,55`: D6 pin 1 K = +5V, pin 2 A = +3V3.
  - (2) `orient.py`: CPL rotation 90° rotated against the JLC C513108 EasyEDA footprint. The cathode band is at JLC pad 1
    at the +5V pad (42.1, 13.4 board).
  - (3) Gerber F_Silkscreen: the bar segments at y = 74.55 (pcbnew) sit on the pad-1 end (pad 1 flash at 142.1,73.4).

**Second method.** Yes: netlist, supplier-footprint geometry and Gerber silk/pad positions, independently.

**Unproven.** VF at 10 mA–0.5 A, reverse leakage and IFSM. The datasheet was not obtained.

### C026: how far 3V3 can stand above VIN and what the maker allows

**Answer.**
- TI allows VIN below VOUT by at most 0.3 V and otherwise requires a Schottky from VIN to VOUT (§11). §10.3 also says not
  to let the output exceed the input.
- D6 implements exactly that remedy. 3V3 can exceed +5V only by D6's VF, estimated 0.2–0.35 V at the power-down currents
  above, but unverified.

**Numbers and evidence**
- **Normal power-down:** see C025. The high-side body diode (about 0.6–0.7 V) is in parallel with D6, so D6 takes most of
  the current while its VF stays below about 0.5 V.
- **Foreseeable misuse:** an external 3.3 V applied at the back pads (for example a USB-UART adapter supplying TP2) feeds
  +5V through D6 at about 3.0 V.
  - That is below U2's UVLO and the eFuse PG threshold, so the buck stays off. VIN − VOUT ≈ −VF, still protected.
  - The adapter supplies U3/U13 loads. Harmless.

**Second method.** No independent method without D6's datasheet or a part (cannot be shown without parts).

**Unproven.** Whether D6's VF stays ≤ 0.3 V at the power-down current. TI does not set a VF bound for the Schottky remedy.

### C027: D6 leakage lifting 3V3 with the converter off and +5V present

**Answer.**
- The supervisor and SW1 do not switch the converter off, so this premise does not occur in reset.
- The real "+5V present, converter off" states are PG low during the ramp (ms), hiccup or thermal shutdown, and TP38 held
  low on the bench.
- In those states D6 reverse leakage flows into R3 + R4 (503 Ω) and lifts 3V3 by IR·503 Ω: about 5–50 mV at 10–100 µA,
  and ≤ 0.5 V even at 1 mA (hot). That is far below every threshold and maximum.

**Numbers and evidence**
- **Leak path:** with the converter off, U2 SW is high-impedance (both FETs off), so the only bleed is R3 + R4 = 503 Ω
  plus loads.
- **Departure from TI:** with TI's recommended RFBB = 10 k (RFBT ≈ 31.9 k, about 42 kΩ total), 1 mA would give 3V3 near
  its regulated value and partly power U4 out of sequence.
  - The 120/383 Ω divider therefore works as a bleed.
  - It costs 6.7 mA (22 mW standing loss).
- **0.5 V on 3V3:** below the TLV803 VPOR of 0.7 V and below any IC turn-on. No phantom-powering.

**Second method.** Bounds calculation using a leakage range typical for 2 A low-VF Schottkys (assumption; no datasheet).

**Unproven.** The actual IR of PMEG3020EP at 4–5 V and temperature (cannot be shown without parts or the datasheet).

### C028: supervisor trip and release against the module minimum, the rail minimum and the copper drop

**Answer.**
- Release (VIT+ ≤ 3.189 V) is ≥ 92 mV below the lowest DC rail (3.281 V at the U16 tap, full temperature), so the
  supervisor cannot hold the module in reset in normal use.
- Trip is so low that, at worst-case tolerance and 0.5 A, the module pin is at about 3.00 V when reset asserts: zero
  margin to its 3.0 V minimum (**F-B3**).

**Numbers and evidence**
- **TLV803EA30** (SLVSES2J): VIT− 3.08 V ±2 % = 3.018–3.142 V; hysteresis 0.9–1.5 %, so VIT+ = 3.046–3.189 V.
- **Rail at U16:** U16 VDD is 3.4 mV/A above the regulation point; the module is 30.9 mΩ below it. The supervisor sees
  34.3 mV/A more than the module: 17.1 mV at 0.5 A (21.4 mV at 85 °C).
- **Release margin:** 3.281 − 3.189 = 92 mV DC (100 mV at 0–85 °C). After about 48 mV transient and 15 mV ripple about
  30 mV is left. Glitch immunity (10 µs at 5 % overdrive) helps further.
- **Trip at the module:** 3.018 − 0.017 = 3.001 V (at 85 °C, 2.997 V).
- **Variants:** the orderable thresholds are 1.7, 1.8, 2.2, 2.4, 2.6, 2.9, 3.0, 3.3, 3.6, 3.8, 4.2, 4.3 and 4.6 V
  (datasheet ordering list).
  - A33 (3.234–3.366 V) would trip at the normal rail: rejected.
  - A29 trips lower: rejected.
  - So the smallest correction is the sense location, not the part.

**Second method.** The copper drop was computed by the scripted nodal solver and independently by hand from square
counting (62.8 squares × 0.5 mΩ = 31.4 mΩ against 30.9 mΩ).

**Unproven.** Ground-return drop (ground pour not modelled). It could shift the module-referenced values by a few mV
either way.

### C029: restart after short and long interruptions; which states persist

**Answer.**
- **Long interruptions:** a clean sequence — UVLO, then eFuse dV/dt, then PG, then buck soft-start (1.2–1.8 ms), then
  the supervisor (130–270 ms), then EN rise.
- **Short ones:** any +5V dip below the PG falling threshold (3.88–4.04 V) longer than about 20–250 µs stops the buck and
  forces a clean supervisor reset. Shallower or shorter dips ride through.
- **Persisting states:**
  - The eFuse latch-off: circuit breaker or overtemperature, including a deliberate IO2-driven trip. Cleared only by
    unplugging until VBUS < about 2.4 V, or EN/UVLO < 0.45 V.
  - The firmware `Lockout` and `Brownout` history in RTC no-init memory. Cleared by any power-on or EN reset.

**Numbers and evidence**
- **Ride-through:** 3V3 falls from 3.35 V to the VIT− maximum of 3.142 V in Δt = C·ΔV/I. With 28 µF this is about
  20 µs at 0.38 A and about 250 µs at 30 mA.
- **Clean reset:** RESET asserts in 30–50 µs (tPD_HL), and after 3V3 > VIT+ the delay is 130–270 ms, giving a clean EN
  reset.
- **eFuse latch** (TPS25947 SLVSFC9C): latched faults clear only when VIN falls below UVP (2.35–2.55 V) or EN/UVLO falls
  below VSD(F) 0.45–0.74 V.
  - EN/UVLO = 0.277·VBUS (R44 + R34 / R35), so the second condition needs VBUS < 1.6 V.
  - Practical recovery: unplug for several seconds (VBUS bleed through about 48 kΩ of dividers; the VBUS capacitance
    value was not checked).
- **IO2 path:** IO2 drives ILM via R22 4.7 k (`nets.csv:64,186-188`). Driving it high trips the breaker. The latch then
  persists until unplug. The firmware for this is not yet written.
- **Firmware** (`source_current.h:37-54`):
  - The history advances only on `ESP_RST_BROWNOUT` or `ESP_RST_SW`. Any other reset reason returns `Clear`.
  - A CHIP_PU reset by U16 or SW1 is reported as power-on, so it clears the history.
  - In a slow sag U16 (3.08 V) acts before the chip's internal brown-out, so `Lockout` after two brown-outs is rarely
    reached (**F-C4**).
  - With RTC no-init memory undefined after power-on, the code still returns `Clear`, which is safe.
- **Radar:** a +5V or 3V3 dip could brown out the radar without an MCU reset. The radar supply minimum is unknown. The rev 2
  init holds RADAR_EN low and SENS_EN low for 1 s at boot; R15/R21 100 k keep them off during reset (GPIO3/GPIO10 have no
  pull at reset, ESP32-C6 v1.6).

**Second method.** Firmware reading cross-checked against the hardware thresholds by calculation. No dynamic test is
possible without an oscilloscope.

**Unproven.**
- Retention of RTC no-init memory across CHIP_PU low.
- The ESP32-C6 internal brown-out level.
- VBUS bleed time.

### C030: module EN voltage when held low, low-level and timing requirements, transient susceptibility

**Answer.**
- EN is held at 0.11–0.14 V against VIL ≤ 0.25·VDD (≥ 0.75 V).
- The reset pulse is ≥ 130 ms against tRST ≥ 50 µs.
- EN rises (τ = 100 µs, 0.75·VDD at 139 µs) only after the supply has been stable for ≥ 130 ms against tSTBL ≥ 50 µs.
- The low-impedance 10 nF node with R53 isolation is not susceptible to plausible transients.

**Numbers and evidence**
- **EN held low:** R6 10 k pull-up current 0.33 mA through R53 330 Ω and the supervisor output (≤ 150 Ω): 0.137 V; by
  button 0.110 V.
- **Module requirements** (ESP32-C6-WROOM-1 v1.4): tSTBL ≥ 50 µs, tRST ≥ 50 µs, VIL_nRST ≤ 0.25·VDD,
  VIH_nRST ≥ 0.75·VDD. Espressif's example EN RC is "usually" 10 k / 1 µF.
- **Departure (C48 = 10 nF):** acceptable because U16 provides the delay. A 1 µF capacitor would slow discharge to
  0.35–0.48 ms and worsen C032.
- **SW1:** the Alps SKRT circuit diagram has terminals 1 and 3 common and switches them to 2. The board has 1 = GND
  (both outer pads) and 2 = /RESET (`pads.txt:384-389`). Correct.
  - The 180° CPL rotation is electrically symmetric.
  - The land matches Alps's recommended pattern (0.75/0.6/0.75 × 1.8 mm, 1.225 mm pitch; mounting pads 1.3 × 0.9 mm at
    ±1.85 mm).
  - The copper-free area under the switch is clear on F.Cu (`swkeep.py`).

**Second method.** The SW1 mapping was checked against both the Alps circuit diagram (fig skrt_d_3) and the land drawing
(fig skrt_d_22). The voltage levels were checked by hand.

**Unproven.** ESD performance at the side-push button.

### C031: peak current through the supervisor output and the button on EN capacitor discharge

**Answer.**
- Supervisor: 6.5–9.8 mA peak. This exceeds TI's recommended ±5 mA but stays below the 20 mA absolute maximum
  (**F-B2**).
- Button: 10.4 mA + 0.34 mA, well below the Alps 50 mA rating.

**Numbers and evidence**
- **Supervisor:** I = VDD/(R53 + Ron). Ron is estimated at 20–150 Ω from VOL 300 mV at 2 mA. 3.14–3.43 V/(330 + 20…150 Ω)
  = 6.5–9.8 mA, decaying with τ = 3.5–4.8 µs.
- **Button:** through R53 only (SW1 on /RESET): 3.43/330 = 10.4 mA, plus R6 0.34 mA.
  - Alps SKRTLBE010: 12 V DC 50 mA maximum; 1 V 10 µA minimum; contact resistance ≤ 500 mΩ.
- **Correction:** R53 = 680 Ω gives ≤ 3.43/700 = 4.9 mA.
  - Hold-low level 0.33 mA × 830 Ω ≈ 0.27 V ≤ 0.75 V.
  - Discharge to 0.25·VDD in about 10–12 µs instead of 5–7 µs. Negligible for C032.

**Second method.** Hand formula against the scripted RC computation. The two agree.

**Unproven.** The actual Ron of the TLV803 output at 3.1 V (only VOL at 2 mA is given).

### C032: delay from threshold to EN low on a fast collapse; rail voltage then; flash and chip risk

**Answer.**
- EN falls below 0.25·VDD 37–57 µs after 3V3 crosses VIT− (30–50 µs tPD_HL plus 4.9–6.7 µs discharge).
- With the typical 28 µF at a 0.38 A Wi-Fi peak the rail is then about 2.3–2.6 V (3.08 V − 0.50…0.77 V). In the worst
  case it is about 1.6–1.7 V (15 µF, 0.38 A, 57 µs).
- The module runs for tens of µs below its 3.0 V minimum. Protection then relies on the ESP32-C6 internal brown-out
  detector (IDF default enabled; `sdkconfig.defaults` does not change it) and on power-fail-safe NVS writes.
- Contained risk: one unit, data and flash content only.

**Numbers and evidence** (`margins.txt`)
- **Collapse slope** I/C: 0.8–25 mV/µs.
- **Drop after the threshold:**
  - At 37–57 µs: 0.04–0.11 V at 30 mA; 0.13–0.20 V at 0.1 A; 0.50–0.77 V at 0.38 A (28 µF).
  - At 15 µF and 0.38 A: 0.94–1.44 V.
- **Rail at EN low:** from about 3.08 V, 2.3–3.0 V in realistic cases (≥ 28 µF); 1.6 V in the worst case.
- **Fast-collapse trigger:** unplug under load. PG falls at +5V 3.88–4.04 V, then the buck stops with 3V3 at 3.35 V.
  3V3 reaches VIT− after 0.2–0.3 V more drop.

**Second method.** Independent bound: the charge-balance calculation by hand (ΔV = I·t/C) gave the same ranges.

**Unproven.**
- The ESP32-C6 brown-out threshold and reaction time.
- The flash minimum voltage.
- The firmware's flash-write timing against unplug events (cannot be shown without parts).

### C429: suitability of the feedback resistors

**Answer.**
- R3 383 Ω / R4 120 Ω, 0.1 %, ±25 ppm/K, 0402 (RT0402BRD07) are accurate and run at 17.0 mW and 5.3 mW, against 62.5 mW.
- The 10 kΩ-to-120 Ω departure from TI's RFBB = 10 k (RFBT 10–300 k) costs 22 mW and 6.7 mA standing load. It provides
  the D6-leakage bleed (C027) and has no expected stability effect, since the divider ratio sets the loop gain.

**Numbers and evidence**
- **Power:** 3.353²/503 = 22.3 mW in total. Fault (R4 short, 5.4 V): R3 76 mW (above rating, short-lived, secondary to
  the U4 damage).
- **Feedback current:** IFB 0.15 µA × 383 Ω = 0.06 mV, negligible.
- **Effect on normal use:** 6.7 mA is about 20 % of a 30 mA idle load. That means more PFM switching and lower light-load
  efficiency, but no functional issue.
- **Tolerance:** 0.1 % plus TC gives ≤ 0.5 % worst case on the ratio (C020).

**Second method.** Hand power calculation against the script. A datasheet reading of TI §10.2 for the recommended
divider range.

**Unproven.** The Yageo power rating and TC are taken from a search snippet, not the PDF.

### C430: what limits 3V3 in a converter overvoltage fault

**Answer.**
- For a fault that keeps FB connected (for example a control error), TPS62932 OVP limits Vout to 112–118 % of the set
  point, i.e. 3.76–3.96 V. That already exceeds U4's 3.6 V absolute maximum by a small amount.
- For faults that remove FB information (F-B1), nothing on the board limits 3V3 below VIN (about 4.4–5.4 V) except the
  eFuse OVLO on VBUS (6.21–6.54 V) and, at > +5V + VF, D6.

**Numbers and evidence**
- **OVP:** 112/115/118 % of VFB (§8.5), high side off until FB < 110 %. 3.353 × 1.12–1.18 = 3.76–3.96 V.
- **No clamp on +3V3:** no zener or TVS among the +3V3 members (`nets.csv`). U14's output clamp (5.25–5.55 V) protects
  only the radar rail.
- **High-side short of U2** (random part failure) behaves the same: 3V3 ≈ +5V.
- **Exposure:** begins with any powered operation. Harm is bounded to one unit's 3V3 parts. No fire hazard: 5 V, ≤ 2.2 A,
  eFuse thermal shutdown at 154 °C.

**Second method.** Netlist reading of all +3V3 members, and an independent check that no clamp part exists (`parts.csv`
search for TVS or zener on 3V3).

**Unproven.** Behaviour of U4 and the panel between 3.6 and 4 V.

---

## 3. Datasheet findings (matches, gaps, rejected options)

- **TPS62932** (TI SLUSEA4D, Aug 2022, https://www.ti.com/lit/ds/symlink/tps62932.pdf)
  - Absolute maximum: VIN 32 V; EN, FB, SS 6 V; BST−SW 6 V (§8.1).
  - Recommended: VIN 3.8–30 V, EN ≤ 5.5 V (§8.3).
  - UVLO rising 3.4/3.6/3.8 V, falling 3.1–3.5 V.
  - EN rising 1.21 typical / 1.28 maximum; falling 1.1 minimum / 1.17 typical. Ip 0.7 µA, Ih 1.4 µA.
  - VFB 792–808 / 788–812 / 784–816 mV (25 °C / 0–85 °C / full).
  - IFB ≤ 0.15 µA.
  - ILIM high side 2.8–4.0 A, low side 2–3 A.
  - ISS 4.5–6.5 µA; SS ≥ 6.8 nF.
  - tON_min 70 ns, tOFF_min 140 ns, Dmax 98 %.
  - OVP 112–118 %; UVP 65 %, hiccup; thermal shutdown 165 °C.
  - RθJA 112.2 °C/W (JEDEC), 60.2 °C/W (EVM).
  - Table 10-2: 2.2 µH; Cout 30 µF typical, 10 µF minimum. All matched.
  - §10.3 / §11: VIN < VOUT − 0.3 V needs a Schottky. Matched by D6.
  - §12.1 layout: partly matched (F-C1, F-C2).
- **TLV803E** (TI SLVSES2J, May 2021)
  - VIT− ±2 %; hysteresis 0.9–1.5 %; tD 130–270 ms; tPD_HL 30/50 µs; tGI 10 µs at 5 %.
  - VOL 300 mV at 2 mA. RESET recommended ±5 mA (exceeded transiently, F-B2), absolute maximum 20 mA.
  - VDD and RESET 6.5 V absolute maximum.
  - DBZ pinout 1 GND / 2 RESET / 3 VDD: matches the board.
  - Rejected variants: A33, A29 (C028).
- **TPS25947** (TI SLVSFC9C)
  - UVLO, OVLO and PGTH reference 1.183/1.20/1.223 V rising, 1.076–1.116 V falling.
  - VSD(F) 0.45–0.74 V. RON 28.2 mΩ typical, 45 mΩ maximum. ILIM 1.80–2.20 A at 1.65 kΩ.
  - PG 6.5 V absolute maximum. VPGD 0.67–1 V while VIN < UVP. tPGA and tPGD 12 µs.
  - UVP 2.35–2.64 V. Thermal shutdown 154 °C. Latched faults as in C029.
- **TPS25200:** IN 2.5–6.5 V recommended, 20 V absolute maximum; output clamp 5.25–5.55 V; rDS(on) ≤ 99 mΩ.
- **SGM2210** (Rev B.2, Oct 2025): dropout 240/280 mV at 300 mA, 25 °C; 380 mV over full temperature.
- **XAL4020-222ME** (Coilcraft 806-1, 02/25/26): 2.2 µH ±20 %; DCR 35.2 typical / 38.7 maximum mΩ; Isat 5.6 A;
  Irms 4.0 A; SRF 52 MHz. Matches.
- **ESP32-C6-WROOM-1** (v1.4)
  - VDD33 absolute maximum 3.6 V, recommended 3.0–3.6 V; supply ≥ 0.5 A.
  - tSTBL, tRST ≥ 50 µs; VIL/VIH 0.25/0.75·VDD; EN RC example 10 k / 1 µF (example, not requirement).
  - TX peak 382 mA.
- **ESP32-C6** (v1.6): GPIO3 and GPIO10 have no pull at reset (R15/R21 needed and present).
- **USB Type-C R2.0** (Aug 2019): §4.4.1 cable drop; §4.8.1 Fig 4-38 source envelope; vSinkDisconnect 3.67 V.
- **GDEY0213B74:** VCI absolute maximum −0.5 to +4.0 V.
- **Alps SKRTLBE010** (product spec KRT-701; web figures skrt_d_21, d_22, d_3): 1-pole 1-throw; terminals 1 and 3
  common. 12 V 50 mA maximum; 1 V 10 µA minimum; ≤ 500 mΩ; −40 to 90 °C. Land and copper-free area matched.
- **Samsung CL21A226MAQNNNE:** X5R, 22 µF ±20 %, 25 V, NRND. Gap: DC-bias curve.
- **Yageo RT0402BRD07:** ±25 ppm/K, 62.5 mW (snippet only). Gap: PDF.
- **PMEG3020EP:** gap (refused). Ratings 30 V / 2 A only from the title.

## 4. What was checked and found right; what could not be checked

**Checked and found right**
- Orientation of D6, U2, U16 and L1 (CPL against the JLC footprints; D6 also by Gerber silk).
- SW1 terminal mapping and land (Alps drawing).
- U16 pinout.
- KiCad DRC: 0 unconnected, 0 schematic-parity errors, no clearance violations. The 158 messages are only library
  mismatches caused by the scratch copy.
- EN levels and thresholds (C024).
- Soft-start, BST and SS values; inductor saturation margin.
- Vout range; feedback resistor power.
- Supervisor release margin.
- Module EN timing and levels.
- R15/R21 rail-off during reset.
- The firmware history default to `Clear` on power-on.
- Supply chain margins at realistic load.
- Copper resistances (solver plus hand).

**Could not be checked**
- D6 VF, IR and IFSM.
- MLCC bias curves.
- Loop stability and transient amplitude (no oscilloscope, no TI stability note).
- Radar supply range and capacitance.
- ESP32-C6 brown-out level and flash minimum voltage.
- Retention of RTC memory under CHIP_PU low.
- Ground-pour drops.
- VBUS capacitance and bleed time.
- BC 1.2 and USB 2.0 port minimums.
- JLC CPL rotation convention: assumed counter-clockwise, as used by `orient.py`.
- U2 junction temperature on the real board.

## 5. Closing table

| ID | Answer (short) | Evidence class | Second method |
|---|---|---|---|
| C018 | U2, L1, BST, SS and input capacitors suitable; no saturation even at ILIM | read + calculated | yes |
| C019 | U2 VIN ≥ 4.44 V at 1 A worst source; all inputs met; PG margin thin only at 2.2 A | calculated + measured (scripted copper) | yes |
| C020 | 3.29–3.42 V (0–85 °C); within 3.0–3.6 V with allowances | calculated | yes |
| C021 | R3 open, R4 short, FB–GND bridge or D6 reversed drive 3V3 to 4.4–5.4 V; meter-detectable before power (F-B1) | read + measured (scripted, Gerber) | yes |
| C022 | About 15.5/28/37 µF; ≥ TI minimum; radar adds up to about 60 µF (unproven stability) | calculated; cannot be shown without parts | no |
| C023 | Mostly per TI; C1 far and track-returned, trunk under L1 (F-C1, F-C2) | measured (scripted board + Gerber) | yes |
| C024 | ≤ 1 V off; 1.8–2.3 V on; 2.74 V at OVLO, all within limits | calculated + read | yes |
| C025 | Correct orientation; duty tiny; ratings ample | read + measured (Gerber, footprint) | yes |
| C026 | Limited to D6 VF; matches TI remedy; VF ≤ 0.3 V unproven | read; cannot be shown without parts | no |
| C027 | Premise does not occur in reset; leakage lift ≤ 0.5 V, harmless | calculated; cannot be shown without parts | no |
| C028 | Release margin 92 mV; trip leaves 0 mV at the module (F-B3) | calculated + measured (scripted copper) | yes |
| C029 | Clean restart; eFuse latch and firmware history persist; Lockout rarely reachable (F-C4) | read + calculated | yes |
| C030 | EN low 0.14 V; timing met; SW1 mapping correct | read + calculated | yes |
| C031 | Supervisor 6.5–9.8 mA > 5 mA recommended (F-B2); button 10.7 mA OK | calculated | yes |
| C032 | 37–57 µs; rail about 2.3–3.0 V (1.6 V worst); relies on internal brown-out detector | calculated; cannot be shown without parts | yes (hand) |
| C429 | Suitable; low-value divider is a deliberate bleed, 22 mW | calculated + read | yes |
| C430 | OVP limits to 3.76–3.96 V only if FB is intact; otherwise nothing below about VIN | read | yes |
