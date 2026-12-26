# Blind review 50b01a8e: ClimaSense 2.0, Parts and BOM (checklist item 2)

Date: 2026-12-23. Reviewer worked only from this folder and maker, standard and assembler sources it fetched by
part number or document name. No supplied file was changed. Scratch files and downloads are in `scratch/`
(one folder per download under `scratch/dl/`).

## Summary

| Priority | Count | Findings |
|---|---|---|
| A | 1 | A1: C27 is a 16 V capacitor on the e-paper VGH rail (20 V by default); the panel maker requires at least 25 V |
| B | 2 | B1: SCD41 (U6) reflow has zero margin, and JLCPCB holds a superseded datasheet (235 °C, MSL 3); B2: U1 TPD2E2U06DCKR has only 27 in stock |
| C | 6 | C1: SCD41 stock and alternatives; C2: three Extended lines could be Basic; C3: U7 X-ray is not a JLCPCB-flagged service; C4: U15 is the latch-off variant; C5: D1 blue/green brightness at 3.3 V; C6: SW1/SW2 single-source |

No finding is a safety hazard for the two supervised prototypes. A1 is a shared design defect. Its worst outcome is loss
of the display on a unit. The PTC F1 limits the fault current.

## 1. Inherited hints and inputs

- **Inherited hints:** none of engineering substance. The task message from the parent agent only pointed to BRIEF.md.
  The auto-loaded AGENTS.md has working rules and no engineering facts. The session's skill list names a "ClimaSense
  hardware" skill. It was not opened and gives no facts.
- **Inputs used:**
  - BRIEF.md, CONTEXT.md;
  - `fab/` (BOM, CPL, Gerbers and drills);
  - `hardware/` (parts.csv, nets.csv, pads.txt);
  - `order/ORDER.md`;
  - `mechanical/GDEY0213B74-specification-2021-03-17.pdf`;
  - `firmware/` (display driver, sensor drivers, sdkconfig.defaults);
  - `supplier-footprints/*.json`.
- **Missing inputs:**
  - Nothing required is missing for this area.
  - There are no measurements (no board exists yet).
  - No JLCPCB quote or order screenshot exists, so the order form's actual options could not be compared with
    ORDER.md (see §7).

## 2. Intended operation (as far as it bears on part ratings)

- **Power path:**
  - USB-C J1 VBUS feeds the eFuse U15 TPS259474L. It has adjustable UVLO and OVLO, ILIM from R42 1.65 kΩ, which gives
    1.80/2.03/2.20 A (min/typ/max), and latch-off on overcurrent faults.
  - U15 drives +5V, and its PG output enables the buck U2 TPS62932.
  - U2 runs at 1.2 MHz (RT = GND) with L1 2.2 µH. It makes +3V3 = 0.8 V × (1 + 470/150) = 3.307 V.
  - U16 TLV803EA30 holds ESP32 /EN low until +3V3 > 3.08 V (2 % accuracy), plus 200 ms.
  - U3 SGM2210 makes 3V3_SENS from +5V. It is switched by SENS_EN.
  - U13 and U14 TPS25200 switch radar 5 V and 3.3 V (ILIM about 287 mA and about 385 mA).
  - The e-paper boost (Q1, L2, D2–D4, C26) is fed from +3V3 through PTC F1.
- **Startup:** VBUS → U15 soft start (dVdt C43) → PG → U2 soft start (C39) → +3V3 → U16 releases /EN.
- **Recovery:** after an overcurrent or thermal fault, U15 latches off and needs a re-plug. Over-voltage on VBUS is
  blocked by OVLO.
- **E-paper rails:** the firmware does not set the gate voltage (`ssd1680.cpp` `start()`, lines 52–90, sends no
  command 0x03 or 0x04). So the SSD1680 power-on defaults apply: VGH 20 V, VSH1 15 V, VSH2 5 V and VSL −15 V
  (panel spec p.14–15). The boost runs only during a refresh.
- **Exposure:** the first two units run on the bench under supervision. Unattended use starts only after a later release.

## 3. Findings

### A1: C27 voltage rating below the operating voltage and below the panel maker's requirement

- **Design anchor:**
  - C27, pin 1 on net /EPD_VGH, pin 2 on GND (`hardware/nets.csv` line 142);
  - the same net reaches J5 pin 21 VGH (line 144), D2 cathode and TP18;
  - BOM line 9: `"CL10A105KO8NNNC","C27",...,"C1592"` (`fab/climasense-2.0-bom.csv`);
  - `hardware/parts.csv` line 26 (value "1uF" with no voltage, unlike C22 on line 21 and C28 on line 27: "1uF/50V").
- **Facts:**
  - CL10A105KO8NNNC is 1 µF ±10 %, **16 V** ("O" = 16 V in Samsung's code), X5R, 0603. Sources: JLCPCB part C1592
    ("16V 1uF X5R ±10% 0603", Extended) and the Samsung datasheet (LCSC copy, see `scratch/ds_urls.txt`).
  - Panel pin 21 is "Power Supply pin for Positive Gate driving voltage and VSH1" (GDEY0213B74 spec rev 1.0,
    2021-03-17, p.8 pin table).
  - VGH defaults to 20 V (command 03h, A[4:0] = 00h [POR] gives 20 V; range 10–20 V; spec p.14). The firmware
    never changes it.
  - The panel's reference circuit (spec p.29, §12) lists "Requirements for spare part" for C1–C12:
    "0603/0805; X5R/X7R; Voltage Rating: ≥25V". The 1 µF values in the drawing are example values. The ≥ 25 V rating
    is a stated requirement.
- **Calculation:** 20 V / 16 V = 125 % of the rated voltage during every refresh. This is outside the part's rating
  in normal use, and the margin against the maker's required ≥ 25 V is negative.
- **Trigger:** any panel refresh. The boost brings /EPD_VGH up to the VGH level.
- **Why it could occur:**
  - a 16 V part was picked for a rail the BOM treats as low voltage;
  - the eight other 1 µF caps on e-paper rails use the 50 V part C15849.
- **Evidence against:**
  - Samsung's reliability table tests 200 % of the rated voltage for 1000 h at the maximum temperature, and the
    withstand test is 250 % for 60–120 s (Samsung CL10A105KO8NNNC sheet, LCSC copy, reliability table);
  - the stress is intermittent, a few seconds per refresh;
  - so early failure is unlikely. The finding stands because it breaks the part's rating and the panel maker's
    requirement in normal use.
  - Whether the panel's OTP waveform loads a lower VGH than the default could not be checked. Even then the ≥ 25 V
    requirement applies.
- **Units exposed:** both assembled units (shared BOM). Exposure starts at the first refresh on the bench.
- **Consequence:**
  - The likely failure mode is MLCC degradation or a short.
  - The short current path is +3V3 → F1 MF-FSMF010X-2 → L2 → D2 → C27. F1 holds 0.10 A, trips at 0.30 A and
    trips within 1.0 s at 0.50 A (Bourns MF-FSMF datasheet table, 23 °C).
  - The buck limit is 2.8 A minimum (TPS62932 IHS_LIMIT, SLUSEA4D p.6), so +3V3 stays up and the rest of the unit
    keeps working.
  - Result: loss of the display on that unit only. No hazard during supervised use. The display is lost, not the unit.
- **Recovery:** practical. C27 is an ordinary 0603 chip that the owner can swap with an iron. It is not one of the
  sensors that must not be reworked.
- **Prototype test:**
  - With a multimeter on TP18 to GND during a full refresh, a DC reading above 16 V confirms the overstress.
  - The test does not detect slow degradation. It does not change the action, because the fix costs nothing.
  - Do not wait for a test result to decide.
- **Smallest correction (keeps the maker's recommended circuit):**
  - Change BOM line 9 to **C15849 CL10A105KB8NNNC** (1 µF ±10 %, 50 V, X5R, 0603, Basic, stock 11 891 125). It is
    the part already used on C17–C24 and C28: same footprint, same value, rating ≥ 25 V.
  - Normal-use effect: none, apart from higher remaining capacitance under 20 V bias. It also removes one Extended line.
  - Fix the parts.csv value to "1uF/50V".

### B1: U6 SCD41 reflow margin is zero, and JLCPCB's record carries a superseded datasheet

- **Design anchor:**
  - U6 SCD41-D-R1, BOM line 50, C3659362;
  - `order/ORDER.md` line 28 (assembly remark: "Keep U6 (SCD41) and U7 (SGP41) at or below 245 C everywhere including
    the U6 cap... keep your standard profile (240 +-5 C) within that, and tell us if you cannot").
- **Sources:**
  - Sensirion SCD4x datasheet v1.7 (April 2025), §4.4 p.25: "must be treated according to Moisture Sensitivity Level 1
    (MSL1)".
  - Same, §4.5 p.25–26: peak 245 °C for up to 30 s; "the temperature within the sensor cap can be higher than the
    temperature measured at the pad... 245 °C is not exceeded at any time in any part of the sensor". Also: no vapour
    phase, no extra flux, one reflow only, no board wash. Accuracy "is restored after at most five days after the
    soldering process".
  - URL: https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf
  - The revision history of the same document records the increase to 245 °C (earlier versions: 235 °C) and the
    change from MSL3 to MSL1.
  - JLCPCB's linked datasheet for C3659362 is an older copy (v1.3) with 235 °C and MSL 3, and JLCPCB's record says
    "MSL 3" with the X-ray flag set.
  - SCD4x Handling Instructions v2.0 (February 2025): one reflow, no extra flux, no wash, nozzle under 4.4 mm OD and
    under 5 N. The remark repeats these correctly.
  - JLCPCB Standard PCBA reflow is "240+/-5 °C" (JLCPCB PCB Assembly Capabilities page). Economic PCBA is 255 ± 5 °C
    and not adjustable.
- **Calculation:** the upper end of JLCPCB's profile (245 °C) equals Sensirion's absolute limit, so the margin is 0 K.
  JLCPCB's measurement point is unknown, and Sensirion warns that the cap can run hotter than the pads.
- **Trigger:** a peak at the top of JLCPCB's band, or measured at the pads while the cap runs hotter.
- **A second trigger:** JLCPCB applies its MSL 3 record (from the old datasheet) and bakes or limits the floor life
  of the reel. That is unnecessary under v1.7, and the bake conditions might not suit the tape or the membrane. Not
  proven; it depends on JLCPCB's internal handling.
- **Evidence against:**
  - The SCD41 is a large part with high thermal mass that usually lags the board.
  - JLCPCB stocks and places this part routinely.
  - The remark already asks JLCPCB to say if it cannot comply.
- **Units exposed:** both (one oven run).
- **Consequence:** CO2 offset or a dead CO2 function. Harmless loss of function, no hazard.
- **Recovery:** possible but delicate. The remark rightly forbids hot-air rework by JLCPCB. Replacing the part needs a
  new SCD41 (about USD 21) and local reheating.
- **Prototype test:**
  - Wait at least 5 days after assembly (Sensirion).
  - Read both units side by side in outdoor or well-ventilated air (about 420 ppm).
  - An offset well beyond ±(50 ppm + 5 %) on one unit points to damage. Act with FRC (forced recalibration) or by
    replacing the sensor.
  - The test catches functional damage but not lifetime loss.
- **Smallest correction:** add one sentence to the assembly remark: "SCD41: current Sensirion SCD4x datasheet v1.7
  (April 2025) §4.4–4.5 applies: MSL 1 (no baking needed), peak 245 °C ≤ 30 s including the cap; your linked copy
  (v1.3: 235 °C, MSL 3) is superseded. Please state your measured peak temperature at the U6 cap or tell us if
  you cannot measure it."

### B2: U1 TPD2E2U06DCKR stock is thin

- **Design anchor:** U1, BOM line 45, C1855726. Pins: 1 USB_DN, 2 USB_DP, 3 GND (`hardware/nets.csv`; pads.txt
  lines 439–441).
- **Data (JLCPCB part page, 2026-12-23):**
  - stock 27; need 5 (1 per board × 2 + 2 spares, minimum order quantity 5);
  - Extended; MSL 1.
- **Trigger:** other buyers take the remaining 27 before the order is placed. One recent buyer took 104. The order
  would then stop or wait.
- **Evidence against:** 27 ≥ 5 today.
- **Units exposed:** both (order delay, not a defect).
- **Recovery:** easy before ordering.
- **Prototype test:** none applies. This is a check at order time.
- **Alternative (verified):**
  - **C915089 TPD2E2U06QDCKRQ1**: the automotive-qualified version of the same device, SC-70-3 (DCK), stock 1906,
    Extended.
  - TI SLLSEJ9E (October 2022) shows the same DCK pinout: IO1 pin 1, IO2 pin 2, GND pin 3. Same ratings class
    (5.5 V working, 1.5 pF).
  - If used, update the C number in the U1 orientation remark (ORDER.md line 28). Check the placement preview
    again, because JLCPCB's footprint record for C915089 may use another rotation frame.

### C1: U6 SCD41 single-line stock and alternatives

- **Data:**
  - C3659362 stock 208; need 2; USD 21.09 each.
  - SCD41-D-R2 (C3659294, the same sensor on another reel): JLCPCB page 5, the jlcsearch mirror 238. The mirror is
    known to be stale, so 5 is used.
- **Rejected:**
  - SCD40-D-R1 (C3037696, stock 758): the firmware uses single-shot command 0x219D (`scd41.h:38`, `scd41.cpp:164`),
    which only SCD41 and SCD43 support (SCD4x datasheet v1.7, §3.10).
  - SCD43: no JLCPCB record found by part number (gap).
- **Action:** none needed for 2 units. Order soon. Keep SCD41-D-R2 as the fallback.

### C2: three Extended capacitor lines have Basic equivalents of equal or higher rating

Each change removes an Extended line and keeps the value, dielectric, package and a rating ≥ the current one:

- BOM line 9, C27: see A1 (C15849, Basic).
- BOM line 10, C34 and C37 (100 nF 25 V X7R 0402, C155422, Extended, on +5V): use **C307331 CL05B104KB54PNC**
  (100 nF 50 V X7R 0402, Basic, stock 20 930 710).
- BOM line 11, C39 (BUCK_SS) and C43 (SLEW_CAP) (10 nF 25 V X7R 0402, C318576, Extended): use **C15195
  CL05B103KB5NNNC** (10 nF 50 V X7R 0402, Basic, stock 4 340 255).

The normal-use effect is none (same nominal value, tolerance and dielectric). The soft-start and dVdt timing is
unchanged. These were checked by part number on jlcsearch, a mirror of JLCPCB's parts data. Confirm the Basic class
on the JLCPCB page at ordering.

### C3: X-ray request for U7 is outside JLCPCB's flagged parts

- **Anchor:** ORDER.md line 28 ("X-ray U6, U7 and U8 on every board", "please X-ray U11 on every board as well").
- **Facts:**
  - JLCPCB X-ray is "only for certain parts, such as BGA" (PCB Assembly Capabilities page).
  - JLCPCB records set the X-ray flag for U6 (C3659362), U8 (C5362283) and U11 (C5656610), not for U7 (C3659325
    SGP41).
- **Consequence:** JLCPCB may decline or charge for U7 X-ray. It is a quality and consistency matter.
- **Check:** read JLCPCB's answer in the production-file confirmation.

### C4: U15 is the latch-off variant

- **Anchor:** U15 TPS259474LRPWR, BOM line 56, C2864845.
- **Source:** TI SLVSFC9C (May 2026), device comparison. "L" = latch-off; TPS259474A = auto-retry.
- **Effect:** after an overcurrent or thermal trip (for example a radar fault or a cable short), the device stays off
  until it is re-plugged.
  - On the bench under supervision this is harmless and even helpful (the fault stays visible).
  - For later unattended use it means a silent loss of function, not a hazard.
- **Action:** none for the prototypes. Decide the variant at the release. The auto-retry part was not looked up at
  JLCPCB.

### C5: D1 blue and green may be dim, and brightness varies between units

- **Anchor:**
  - D1 19-337/R6GHBHC-A01/2T, anodes on +3V3;
  - R9 330 Ω (red), R10 and R11 100 Ω (green and blue).
- **Source:** Everlight 19-337/R6GHBHC-A01/2T datasheet Rev.6 (25 November 2016):
  - GH and BH Vf 2.7–3.8 V at 20 mA;
  - absolute maximum IF 25 mA (BH, GH).
- **Calculation:**
  - Red: (3.3 − about 2.0) / 330 ≈ 4 mA.
  - Blue and green: (3.3 − Vf) / 100 is at most about 6 mA. It can drop to about 1 mA or less for a high-Vf bin.
  - All currents are well below 25 mA.
- **Effect:** harmless; a cosmetic difference between units.

### C6: SW1 and SW2 SKRTLBE010 are single-source with no drop-in

- **Data:** C127481, stock 210, need 5 (2 per board × 2 + 1 spare; minimum order quantity 5). Extended.
- **Rejected:** SKRTLAE010 (C110293, stock 46 290). The Alps product page lists "Guide bosses: With", and the board
  has no boss holes (NPTH drill file: only 0.5, 0.6, 2.2 and 3.2 mm holes; SW pads are SMD only).
- **Action:** none for this order.

## 4. Per-line BOM table

- **Data:** JLCPCB part pages, 2026-12-23 (`overseasStockCount`, `lossNumber`, `leastPatchNumber`,
  `componentLibraryType`, `moistureSensitivityLevelEn`).
- **Need:** quantity per board × 2 + JLCPCB loss, but at least the minimum order quantity.
- **Line:** line number in `fab/climasense-2.0-bom.csv`.
- **Lookups:** every LCSC number exists and is on sale (`supplier-footprints/*.json`, jlcOnSale = 1). The MPN on each
  JLCPCB record matches the BOM comment. Footprints match the package class.
- **Classes:** 16 lines are Basic, 40 are Extended. No line is a pre-order or global-sourcing line. All are standard
  SMT parts from JLCPCB's library.

| Line | Refs | MPN / LCSC | Value, rating, package vs use | Class | Stock | Need | MSL (JLCPCB / maker) | Alternative |
|---|---|---|---|---|---|---|---|---|
| 2 | C1,C2,C5,C35 | CL21A226MAQNNNE / C45783 | 22 µF ±20 % 25 V X5R 0805 on 5 V / 3.3 V rails ✓ | Basic | 3 841 019 | 12 | 1 | multi-source MLCC; none needed |
| 3 | C3 | CL10A106MA8NRNC / C96446 | 10 µF ±20 % 25 V X5R 0603 on +5V ✓ | Basic | 4 328 863 | 20 | 1 | none needed |
| 4 | C4,C9,C26,C42,C44–C47 | CL21A475KBQNNNE / C98192 | 4.7 µF ±10 % 50 V X5R 0805; VBUS dampers, +5V, 3V3_SENS, EPD flying cap C26 (≥ 25 V required) ✓ | Ext | 280 928 | 22 | 1 | GRM21BR61H475KE51L C162420 (4.7 µF 50 V X5R 0805, stock 116 698) |
| 5 | C6,C8,C10,C13,C14,C30–C32,C38 | CL05B104KO5NNNC / C1525 | 100 nF 16 V X7R 0402 on 3.3 V and BST ✓ | Basic | 26 045 356 | 33 | 1 | none needed |
| 6 | C7,C11,C12,C40,C41 | CL05A105KA5NQNC / C52923 | 1 µF 25 V X5R 0402 ✓ | Basic | 12 250 446 | 22 | 1 | none needed |
| 7 | C17–C24,C28 | CL10A105KB8NNNC / C15849 | 1 µF 50 V X5R 0603 on EPD rails (≥ 25 V required) ✓ | Basic | 11 891 125 | 28 | 1 | none needed |
| 8 | C25 | CL21A475KAQNNNE / C1779 | 4.7 µF 25 V X5R 0805 on EPD_3V3F ✓ | Basic | 1 500 288 | 20 | 1 | none needed |
| 9 | C27 | CL10A105KO8NNNC / C1592 | **1 µF 16 V on /EPD_VGH (20 V): ✗, A1** | Ext | 6 337 772 | 20 | 1 | **C15849 (A1)** |
| 10 | C34,C37 | CL05B104KA5NNNC / C155422 | 100 nF 25 V X7R 0402 on +5V ✓ | Ext | 31 687 | 20 | 1 | C307331 CL05B104KB54PNC, Basic (C2) |
| 11 | C39,C43 | CL05B103KA5NNNC / C318576 | 10 nF 25 V X7R 0402, soft start / dVdt ✓ | Ext | 96 562 | 20 | 1 | C15195 CL05B103KB5NNNC, Basic (C2) |
| 12 | D1 | 19-337/R6GHBHC-A01/2T / C264519 | RGB 1.6 × 1.6 mm, pinout ✓ (§6) | Ext | 9 831 | 6 | – / floor life 1 year (Everlight) | single-source; no pin-compatible part verified |
| 13 | D2–D5 | MBR0530T1G / C82046 | 30 V 0.5 A Schottky SOD-123; EPD reverse ≈ 20–21 V; panel spec asks MBR0530 ✓ | Ext | 125 561 | 10 | 1 | MBR0530T3G C236079 (same die) rejected: stock 3 |
| 14 | D6 | PMEG3050EP,115 / C50603 | 30 V 5 A SOD-128, +3V3 → +5V clamp ✓ | Ext | 15 111 | 5 | 1 | none verified; stock ample |
| 15 | F1 | MF-FSMF010X-2 / C210355 | PTC 0603, 15 V, Ihold 0.10 A, Itrip 0.30 A, +3V3 → EPD ✓ (see §8) | Ext | 15 141 | 6 | 1 | none verified; stock ample |
| 16 | J1 | TYPE-C-31-M-12 / C165948 | USB-C 16P, 5 A, 20 V ✓ | Ext | 190 377 | 2 | 1 | footprint is HRO-specific; none needed |
| 17 | J5 | KH-FPC0.5-H2.0SMT-24P-QCHF / C3249999 | 24P 0.5 mm, dual contact, 0.5 A, 50 V (VGH–VSL adjacent ≈ 35 V) ✓ | Ext | 946 | 2 | – | none verified; stock 470 × need |
| 18 | L1 | XAL4020-222MEC / C3151182 | 2.2 µH, Isat 5.6 A > TPS62932 IHS_LIMIT max 4.0 A ✓ | Ext | 8 846 | 2 | – / MSL1 (Coilcraft) | none verified (XAL4020-222MEB: no record) |
| 19 | L2 | SWPA4030S470MT / C54731 | 47 µH, 720/950 mA ≥ 500 mA required ✓ | Ext | 15 677 | 6 | 1 | none verified |
| 20 | Q1 | SI1308EDL-T1-GE3 / C469327 | the panel's reference MOSFET ✓ | Ext | 19 649 | 5 | 1 | none needed |
| 21 | R1,R2 | 0402WGF5101TCE / C25905 | 5.1 kΩ 1 % ✓ | Basic | 8 662 779 | 20 | – | none needed |
| 22 | R3 | PTFR0402B470RP9 / C478872 | 470 Ω 0.1 % 25 ppm (FB top) ✓ | Ext | 46 365 | 5 | 1 | RT0402BRD07470RL C852799 (stock only 18) |
| 23 | R4 | PTFR0402B150RP9 / C2693064 | 150 Ω 0.1 % 25 ppm (FB bottom) ✓ | Ext | 4 215 | 5 | 1 | RT0402BRD07150RL C852539 (stock 28 289) |
| 24 | R6–R8,R37 | 0402WGF1002TCE / C25744 | 10 kΩ ✓ | Basic | 37 901 966 | 23 | – | none needed |
| 25 | R9 | 0402WGF3300TCE / C25104 | 330 Ω ✓ | Basic | 2 068 114 | 20 | – | none needed |
| 26 | R10,R11,R29,R30,R43,R47 | 0402WGF1000TCE / C25076 | 100 Ω ✓ | Basic | 8 005 349 | 27 | – | none needed |
| 27 | R12,R13 | 0402WGF2201TCE / C25879 | 2.2 kΩ ✓ | Basic | 2 826 395 | 20 | – | none needed |
| 28 | R14 | 0402WGF470KTCE / C25121 | 4.7 Ω ("470K" = 4.7 Ω, ±200 ppm), SGP41 VDD RC ✓ | Ext | 151 934 | 20 | – | RC0402FR-074R7L C137962 (stock 178 046) |
| 29 | R15,R20,R21,R25–R27 | 0402WGF1003TCE / C25741 | 100 kΩ ✓ | Basic | 15 058 430 | 24 | – | none needed |
| 30 | R18 | RC0603FR-071ML / C105578 | 1 MΩ 0603 (panel R1 1 M) ✓ | Ext | 3 116 029 | 20 | 1 | multi-source; not looked up |
| 31 | R19 | CRCW08052R20FKEAHP / C2078808 | 2.2 Ω 0.5 W 0805 (panel R2 ≥ 0.05 W) ✓ | Ext | 12 752 | 6 | 1 | none verified (ERJ-P06F2R2V: no record) |
| 32 | R22 | 0402WGF4701TCE / C25900 | 4.7 kΩ ✓ | Basic | 13 851 329 | 20 | – | none needed |
| 33 | R28,R32 | 0402WGF3303TCE / C25778 | 330 kΩ (TPS25200 ILIM) ✓ | Ext | 511 687 | 20 | – | RC0402FR-07330KL C138006 (402 218) |
| 34 | R33 | 0402WGF1004TCE / C26083 | 1 MΩ ✓ | Basic | 3 735 768 | 20 | – | none needed |
| 35 | R34,R44 | RT0402BRD07196KL / C852585 | 196 kΩ 0.1 % ✓ | Ext | 13 761 | 20 | 1 | none verified |
| 36 | R35 | RT0402BRD07150KL / C852538 | 150 kΩ 0.1 % ✓ | Ext | 58 761 | 20 | 1 | none verified |
| 37 | R36 | 0402WGF4302TCE / C8329 | 43 kΩ ✓ | Ext | 625 470 | 20 | – | RC0402FR-0743KL C185415 (113 711) |
| 38 | R38 | RT0402BRD0726K1L / C728557 | 26.1 kΩ 0.1 % ✓ | Ext | 6 054 | 20 | 1 | none verified |
| 39 | R39 | RT0402BRD0710KL / C190095 | 10 kΩ 0.1 % ✓ | Ext | 1 254 501 | 20 | 1 | none needed |
| 40 | R40 | 0402WGF4702TCE / C25792 | 47 kΩ ✓ | Basic | 3 798 588 | 20 | – | none needed |
| 41 | R41 | 0402WGF3302TCE / C25779 | 33 kΩ ✓ | Basic | 1 545 353 | 20 | – | none needed |
| 42 | R42 | 0402WGF1651TCE / C25869 | 1.65 kΩ (U15 ILIM) ✓ | Ext | 11 194 | 20 | – | RC0402FR-071K65L C185453 (11 686) |
| 43 | R45,R46 | CRCW08051R00FKEAHP / C313850 | 1 Ω 0.5 W 0805 (VBUS damper) ✓ | Ext | 4 780 | 6 | 1 | none verified (ERJ-P06F1R0V: no record) |
| 44 | SW1,SW2 | SKRTLBE010 / C127481 | side push, no guide boss ✓ | Ext | 210 | 5 | – | none (C6) |
| 45 | U1 | TPD2E2U06DCKR / C1855726 | 2-channel ESD, SC-70-3, pinout ✓ | Ext | **27** | 5 | 1 | **TPD2E2U06QDCKRQ1 C915089 (B2)** |
| 46 | U2 | TPS62932DRLR / C3032935 | 3.8–30 V 2 A buck, SOT-583 ✓ | Ext | 10 620 | 2 | 1 | TPS62933DRLR C3200405 rejected (§6) |
| 47 | U3 | SGM2210-3.3XN5G/TR / C5151474 | 3.3 V 300 mA LDO, SOT-23-5, pinout ✓ | Ext | 5 309 | 2 | 1 | none verified |
| 48 | U4 | ESP32-C6-WROOM-1-N8 / C5366877 | 8 MB flash = sdkconfig ✓ | Ext | 3 066 | 2 | 3 / 3 | N4 rejected (8 MB needed); N16: no record |
| 49 | U5 | SHT45-AD1B-R2 / C5221601 | I²C 0x44 = firmware ✓ | Ext | 3 900 | 2 | 1 | -R3: no record |
| 50 | U6 | SCD41-D-R1 / C3659362 | I²C 0x62, single-shot ✓ | Ext | 208 | 2 | **3 / 1 (v1.7), B1** | SCD41-D-R2 C3659294 (C1) |
| 51 | U7 | SGP41-D-R4 / C3659325 | I²C 0x59 ✓ | Ext | 1 332 | 2 | 1 | -R2: no record |
| 52 | U8 | BMP581 / C5362283 | I²C 0x47 ✓ | Ext | 16 195 | 2 | 1 | single-source |
| 53 | U11 | ICS-43434 / C5656610 | I²S microphone ✓ | Ext | 4 164 | 2 | 1 | single-source |
| 54 | U12 | VEML6031X00 / C3678616 | I²C 0x29 = firmware ✓ | Ext | 3 122 | 2 | 3 / 2a (Vishay) | VEML60311X00 rejected (address 0x10) |
| 55 | U13,U14 | TPS25200DRVR / C128401 | 2.5–6.5 V switch, U14 on 3.3 V > UVLO 2.35 V ✓ | Ext | 10 060 | 5 | – / MSL2-260C (TI) | TPS25200DRVT C2653855 (same device, stock 198) |
| 56 | U15 | TPS259474LRPWR / C2864845 | eFuse 2.7–23 V, pin map ✓ | Ext | 6 931 | 2 | – / MSL2-260C (TI) | TPS259474A (auto-retry) changes behaviour (C4) |
| 57 | U16 | TLV803EA30DBZR / C5218924 | 3.08 V, 200 ms, open drain, SOT-23-3 pinout ✓ | Ext | 11 469 | 5 | 1 | -DBZT: no record |

Notes:

- **Stock is a snapshot.** Apart from U1, the lowest ratios of stock to need are:
  - C3249999: 946 vs 2;
  - C728557: 6 054 vs 20;
  - C25869: 11 194 vs 20;
  - C852585: 13 761 vs 20;
  - U6: 208 vs 2.
- **Alternatives:** an MPN listed under "Alternative" was checked by part number on jlcsearch (stock and class as
  shown). "No record" means the lookup by part number found nothing.
- **Lifecycle:**
  - TI parts are Active on their datasheets' orderable addenda (TPS62932, TPS25200, TPS259474L, TPD2E2U06, TLV803E).
  - The ESP32-C6-WROOM-1 is not marked NRND (Espressif datasheet v1.4).
  - No JLCPCB record shows a no-buy reason.
  - Lifecycle for Sensirion, Bosch, TDK, Vishay, Alps, Kinghelm, HRO and Sunlord parts was not confirmed separately.

## 5. Temperature

- **Room use:** indoor. The prototypes run on the bench.
- **Self-heating:** the sensors sit in a separate chamber.
- **Narrowest ranges:**
  - panel: 0 to +50 °C operating, −25 to +70 °C storage (GDEY spec p.8–9);
  - SGP41: −10 to +50 °C recommended, −20 to +55 °C absolute (SGP41 datasheet v1.0, December 2021);
  - SCD41: −10 to +60 °C (SCD4x v1.7, Table 5; JLCPCB record).
- **Other parts:**
  - Everything else is rated −30 °C or lower to at least +80 °C.
  - TYPE-C-31-M-12 is the lowest at −30 to +80 °C. Also: ESP32-C6 module, BMP581 and ICS-43434 −40 to +85 °C;
    SKRTLBE010 −40 to +90 °C; VEML6031 −40 to +110 °C; F1 −40 to +85 °C; ICs −40 to +125 °C (Tj).
- **Assessment:** no conflict for indoor rooms. The panel's +50 °C limit is the bound for sun on the case. That is a
  use matter, not a BOM finding.

## 6. Datasheet findings (matches, gaps, rejected options)

**E-paper drive (GDEY0213B74 spec rev 1.0, p.29 reference circuit; "Requirements for spare part")**

| Item | Requirement | Design |
|---|---|---|
| C1–C12 | 0603/0805, X5R/X7R, ≥ 25 V | 50 V parts match, except C27 at 16 V (A1) |
| R1 | 1 MΩ | R18 1 MΩ ✓ |
| R2 | 2.2 Ω, ≥ 0.05 W | R19 2.2 Ω, 0.5 W ✓ |
| D1–D3 | MBR0530: ≥ 30 V, ≥ 500 mA | D2–D4 MBR0530T1G (30 V, 0.5 A, Vf 430 mV at 500 mA) ✓ |
| Q1 | Si1308EDL | Q1 Si1308EDL-T1-GE3 (30 V, 132 mΩ at 10 V, Vgs(th) ≤ 1.5 V) ✓ |
| L1 | 47 µH, ≥ 500 mA | L2 SWPA4030S470MT (47 µH, 579 mΩ, 720/950 mA from JLCPCB/LCSC; Sunlord sheet image-only) ✓ |

Calculated reverse voltages are about 20–21 V on D2, D3 and D4, below 30 V.

**Power**

- **TPS62932DRLR** (TI SLUSEA4D):
  - RT = GND gives 1.2 MHz; TI's examples use 2.2 µH at that frequency ✓.
  - Vref 0.8 V ±1 % ✓.
  - IHS_LIMIT 2.8/3.4/4.0 A (p.6) < L1 Isat 5.6 A ✓.
  - Rejected alternative: TPS62933DRLR (same datasheet, C3200405, stock 26 186). Its IHS_LIMIT of 4.2/5/5.8 A can
    exceed L1 Isat 5.6 A and raises the fault current, so it is not a drop-in with L1.
- **XAL4020-222MEC** (Coilcraft Doc 806-4):
  - DCR 35.2 mΩ; Isat 5.6 A; Irms 4.0 A (20 °C rise); −40 to +125 °C;
  - 3 reflows at 260 °C for 40 s; MSL1 ✓.
- **TPS259474LRPWR** (TI SLVSFC9C):
  - pin map matches nets.csv (1 EN/UVLO, 2 OVLO, 3 PG, 4 PGTH, 5 IN, 6 OUT, 7 dVdt, 8 GND, 9 ILM, 10 ITIMER);
  - ITIMER open is allowed ("leave this pin open for fastest response");
  - ILIM from R42 1.65 kΩ is about 1.80/2.03/2.20 A;
  - MSL2-260C, Active.
  - Latch-off: C4.
- **TPS25200DRVR** (TI SLVSCJ0F):
  - VIN 2.5–6.5 V; UVLO about 2.35 V, so U14 on 3.3 V is fine;
  - RILIM range 33 kΩ–1100 kΩ: R28 330 kΩ (about 287 mA) and R32 ∥ R33 = 248 kΩ (about 385 mA) are in range ✓;
  - MSL2-260C.
- **SGM2210-3.3** (SG Micro Rev A.1, December 2021):
  - VIN 2.5–20 V (absolute maximum 22 V); 300 mA; current limit 550–900 mA;
  - pinout 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT = nets ✓;
  - needs 1–22 µF effective output capacitance; about 11 µF fitted ✓; input ≥ 2.2 µF ✓;
  - SCD41 peak about 205 mA < 300 mA ✓.
- **TLV803EA30DBZR** (TI SLVSES2J):
  - open-drain, active-low; "A" = 200 ms; "30" = 3.08 V, ±2 %, so at most 3.14 V;
  - DBZ pinout 1 GND, 2 RESET, 3 VDD ✓;
  - margin to the worst-case static rail of 3.268 V is about 126 mV.
- **PMEG3050EP** (Nexperia): 30 V, Vf 360 mV at 5 A ✓.
- **MF-FSMF010X-2** (Bourns, LCSC copy): 15 V max; Ihold 0.10 A; Itrip 0.30 A; Rmin 0.9 Ω; R1max 6 Ω; 1.0 s at 0.5 A.

**Interface, ESD and USB**

- **TPD2E2U06DCKR** (TI SLLSEG9C): IO1 pin 1, IO2 pin 2, GND pin 3 = nets; MSL1, Active ✓.
- **TPD2E2U06QDCKRQ1** (TI SLLSEJ9E, October 2022): same DCK pinout. Accepted as the U1 alternative.
- **HRO TYPE-C-31-M-12:** 5 A, 20 V, −30 to +80 °C, 260 °C for 10 s ✓.
- **Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF** (drawing rev L, 2019): dual contact (either cable side), 0.5 A per pin, 50 V,
  −40 to +85 °C ✓. **Gap:** no reflow limit is given.

**Module and sensors**

- **ESP32-C6-WROOM-1-N8** (Espressif datasheet v1.4):
  - −40 to +85 °C; MSL3 (168 h floor life, then bake);
  - reflow peak 235–250 °C for 30–70 s, single reflow; JLCPCB's 240 ± 5 °C fits;
  - avoid ultrasonic cleaning ✓.
  - Rejected: the N4 variant (the firmware needs 8 MB flash).
- **SHT45-AD1B-R2** (Sensirion SHT4x datasheet v7.3, June 2026):
  - address 0x44 ✓; MSL1;
  - the central die pad should not be soldered, which matches the "NoCentralPad" footprint ✓;
  - handling note: 260 °C for 30 s ✓.
  - JLCPCB audit flag set.
- **SCD41-D-R1:** see B1. Address 0x62 ✓. The single-shot command 0x219D needs SCD41 or SCD43, so SCD40 is rejected.
- **SGP41-D-R4** (Sensirion v1.0, December 2021; SGPxx handling note v1.2):
  - 245 °C for 30 s (zero margin, as for U6; covered by the same remark), MSL1;
  - address 0x59 ✓;
  - VDD and VDDH −0.3 to 3.6 V on 3V3_SENS ✓;
  - needs an RC on VDD (R14 4.7 Ω with C11 1 µF) ✓ and 1 µF on VDDH ✓;
  - no wash, ≤ 4 N ✓.
- **BMP581** (Bosch, LCSC copy):
  - MSL1; 260 °C for 40 s, 3 reflows;
  - ≥ 25 µm solder height (the remark repeats it) ✓;
  - −40 to +85 °C ✓.
- **ICS-43434** (TDK, LCSC copy): 260 °C +0/−5 °C; −40 to +85 °C ✓.
- **VEML6031X00** (Vishay Rev 1.3, 26 May 2023):
  - address 0x29 = firmware ✓ (VEML60311X00 = 0x10, rejected);
  - VDD 2.5–3.6 V ✓;
  - MSL 2a (4 weeks; JLCPCB says MSL 3, which is stricter and harmless); peak 260 °C.

**LED and switches**

- **Everlight 19-337/R6GHBHC-A01/2T** (Rev.6; read from a distributor-hosted copy because everlight.com returned 404):
  - pins: Blue +1/−2, Red +3/−4, Green +5/−6.
  - This physically matches both the KiCad footprint (pins 1–3 cathodes B/R/G on one column, 4–6 anodes) and
    JLCPCB's EasyEDA record (pads 1–3 = −B/−R/−G, 4–6 = +B/+R/+G, same geometry) ✓.
  - Floor life 1 year; bake 60 ± 5 °C for 24 h if needed; 260 °C for 10 s.
- **Alps SKRTLBE010** (Alps product page and datasheet):
  - 1.6 N; 260 °C switch surface limit, at most 2 soldering passes; no wash; −40 to +90 °C ✓.
  - SKRTLAE010 rejected (guide bosses).

**Passives**

- Samsung MLCC codes were decoded and checked against JLCPCB descriptions (O = 16 V, A = 25 V, B = 50 V).
- UniOhm 0402WGF: 62.5 mW, 50 V.
- Vishay CRCW-HP: 0.5 W 0805; resistance to soldering heat (260 ± 5) °C.
- RESI PTFR and Yageo RT: 0.1 %, 25 ppm.
- Every value code was decoded and matches parts.csv.

## 7. Order settings (ORDER.md) against JLCPCB

| Setting | Assessment |
|---|---|
| Standard PCBA, top only (line 15) | Required. Standard reflow is 240 ± 5 °C. Economic is 255 ± 5 °C and not adjustable, which would exceed U6, U7 (245 °C) and the ESP32-C6 window (≤ 250 °C) ✓ |
| Board size, rails (line 7, 17, PCB remark) | 127 × 34 mm is below Standard PCBA's 70 × 70 mm minimum. JLCPCB adds rails to reach it, 5 mm on two sides by default (JLCPCB FAQ). The remark asks for long-edge rails with mouse bites, not V-cut, and Standard offers "Panel with mouse bites" ✓. Exact rail widths are JLCPCB's choice; "Confirm production file: yes" gates it ✓ |
| ENIG, 1.6 mm, 1 oz, 2 layers (lines 7–10) | ✓ ENIG suits U8's 0.5 mm LGA; 1.6 mm is within limits |
| Stencil 0.10 mm (line 16, remark) | **Gap:** whether the PCBA form lets the customer set the thickness could not be confirmed. JLCPCB's stencil service offers 0.10 mm. The remark asks for it explicitly. Check in the production-file confirmation |
| Confirm parts placement: yes (line 18) | ✓ Lets the owner check U1, U3 and D1 orientation before production. I checked the U1 and U3 orientation text: U1's single pin 3 faces J1 and U3's three-pin row faces the top edge with pin 1 on the right (pads.txt lines 439–441, 452–456). JLCPCB's EasyEDA footprints for C1855726 and C5151474 map to that with 180° ✓ |
| Substitutions: none (line 19) | **Gap:** no matching JLCPCB form control could be confirmed. With placement confirmation on, a changed part would show in the review |
| X-ray U6, U7, U8, U11 | C3 |
| No wash, one reflow, no rework, nozzle limits, ESD bags | Consistent with the SCD4x Handling Instructions v2.0 and the SGPxx handling note v1.2 ✓. JLCPCB uses no-clean flux ✓ |
| MSL handling | JLCPCB tracks MSL and bakes as needed (JLCPCB MSL help page). U4 is MSL 3 (Espressif and JLCPCB), so JLCPCB's normal handling applies ✓. U6: B1. U12: JLCPCB's MSL 3 is stricter than Vishay's 2a, which is harmless |
| JLCPCB audit flags | SHT45, SGP41, BMP581 and ICS-43434 are flagged for manual review (`needAuditFlag`). This may add lead time; no action needed |

## 8. Checked and found right (beyond the table)

- **BOM, CPL and netlist consistency:**
  - BOM (56 lines, 111 designators), CPL (111 designators, all Top) and parts.csv agree on references, MPNs, LCSC
    numbers and footprints.
  - J6 is DNP (no MPN or LCSC). TP pads are not placed.
- **Supplier records:** all 56 `supplier-footprints/*.json` records match the BOM MPNs and are on sale. C25121's
  record confirms 4.7 Ω.
- **Firmware matches the BOM:**
  - I²C addresses: SHT45 0x44, BMP58x 0x47, SGP41 0x59, SCD41 0x62, VEML6031 0x29 (`devices.h`);
  - flash size 8 MB (`sdkconfig.defaults`) for the N8 module.
- **F1 in normal use:** F1 is an addition outside the panel's reference circuit.
  - Its fault benefit is real: it limits a short on any boost-side part to well below the buck's limit.
  - Effect on normal use: series resistance of 0.9 Ω up to 6 Ω (Rmin to R1max) in front of C25 4.7 µF.
  - Not fully verified (see §9): the panel spec gives no supply current in text form.
- **Diode, MOSFET and connector voltage margins** on the e-paper side (≥ 30 V parts, 50 V connector) ✓.

## 9. Could not be checked (missing evidence, not defects)

- **Panel current vs F1:** the e-paper supply and boost input current during refresh is not given in text form in the
  panel spec. So F1's hold margin (0.10 A at 23 °C, derating with temperature) against normal refresh current was not
  calculated.
  - Bench check: with a multimeter in series with the +3V3 supply, a continuous reading during refresh well below
    100 mA means no nuisance trip. A blank panel after warm-up would point to F1.
- **JLCPCB process details:**
  - the actual peak at the U6 cap and JLCPCB's thermocouple position (B1);
  - whether JLCPCB would bake C3659362 under its MSL 3 record;
  - the stencil thickness option and a "no substitution" control.
- **Datasheets:**
  - Sunlord SWPA4030S470MT: the datasheet is image-only, so ratings come from JLCPCB/LCSC descriptions.
  - Kinghelm J5: no reflow limit.
  - TLV803EA30DBZR: the DBZ MSL row was not found in the text.
- **Copies used:** Everlight was read from a distributor-hosted maker PDF. LCSC-hosted maker copies were used for
  Samsung, UniOhm, onsemi, Nexperia, Bourns, Vishay, Yageo, RESI, Bosch, TDK, Vishay VEML and SG Micro parts.
- **Alternatives not resolved:** whether the panel's OTP waveform overrides the default VGH; SCD43 at JLCPCB; a
  second source for D1, SW1/SW2, J5 and U3.
- **Stock and class:** both change daily; recheck at ordering. jlcsearch disagrees with JLCPCB for SCD41-D-R2 (238 vs
  5); JLCPCB's figure is used.
