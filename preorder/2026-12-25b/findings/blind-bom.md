# Blind review 666cb4fb: parts and BOM, ClimaSense 2.0

Date: 2026-12-25. Area: every BOM line against value, rating and package; stock for the order plus attrition;
lifecycle; temperature; reflow and MSL; alternatives; order settings (BRIEF checklist §2).
Order under review: JLCPCB, 5 boards, 2 assembled (Standard PCBA, top side), J6 not fitted.

## 0. Summary

| Priority | Count | Findings |
|---|---|---|
| A | 1 | A1: BOM line 7 (C26413, CL10A105KP8NNNC) is a **10 V** capacitor on the panel's +/-15 to 20 V rails. Replace it with C15849 CL10A105KB8NNNC (1 uF 50 V X5R 0603, JLCPCB basic). That part matches the schematic value "1uF/50V". |
| B | 1 | B1: the reflow window between the U6/U7 limits and the U4 module's profile is narrow. JLCPCB's "240 +/- 5 C" reaches U6's 245 C maximum at its upper edge. |
| C | 4 | C1: JLCPCB's records list MSL 3 for SCD41 and VEML6031. C2: the TPS62932 divider is 470/150 ohm against TI's 10 kohm guidance. C3: thin or single-source lines. C4: 39 of 57 lines are extended. |

All 57 lines are in JLCPCB stock for 2 boards plus attrition, and none needs pre-order. LCSC shows lifecycle "normal" for every
line with data, and TI lists all five TI parts as Active. Every other value, rating and package matches its nets. The CPL rotations
place correctly with JLCPCB's library, and the order settings are coherent.

## 1. Inputs, isolation, inherited hints

- **Read:** `BRIEF.md`, `CONTEXT.md`, `fab/climasense-2.0-bom.csv`, `fab/climasense-2.0-cpl.csv`, `hardware/parts.csv`,
  `hardware/nets.csv`, `hardware/pads.txt`, `order/ORDER.md`, `order/climasense-2.0-order-notes.pdf`,
  `mechanical/DIMENSIONS.md`, `mechanical/GDEY0213B74-specification-2021-03-17.pdf`,
  `firmware/components/display/src/ssd1680.cpp` and `supplier-footprints/*.json`.
- **Not opened:** parent or sibling folders, history and project notes. No supplied file was changed. Scratch files are only in `scratch/`.
- **Isolation note:** at the end, I ran one `git status` in this folder by mistake. It showed only that the folder sits in a
  repository on branch `main`, ahead of origin by 77 commits. I saw no file names, no content and no history, and it did not
  affect any finding.
- **Outside requests:** part numbers and document names only, sent to the LCSC and JLCPCB parts endpoints and to the makers' sites
  (TI, Sensirion, Espressif, Vishay, Bourns, Alps, Samsung via LCSC). No login, upload, account or install was used.
- **Inherited hints:** none with engineering content. The launch message and the auto-loaded AGENTS.md contain only process rules.
  The inputs themselves contain the designer's own claims, which I checked independently:
  - The order notes say "U6 and U7 both MSL 1" and "U12 MSL 2a". The makers' documents confirm both.
  - The notes give JLCPCB's standard profile as "240 +/- 5 C". I could only compare this with JLCPCB's article, which gives 230 to 250 C.
  - `supplier-footprints/` holds four records for parts that are not on the BOM:
    - C155422 CL05B104KA5NNNC (100 nF 25 V)
    - C318576 CL05B103KA5NNNC (10 nF 25 V)
    - C1855726 TPD2E2U06DCKR
    - C50603 PMEG3050EP

    They look like alternatives someone considered. I did not treat them as conclusions.
- **Missing inputs:**
  - Schematic notes and footprint descriptions (removed, as CONTEXT says).
  - Any measurement, because no board exists.
  - A maker datasheet for the Everlight LED D1: the Everlight URL returned 404, and JLCPCB's copy is an 808-byte stub.
  - JLCPCB's real oven profile for this board.
  - Samsung DC-bias curves (not fetched).
  - The SCD4x "Handling Instructions", which hold the stencil and land guidance: Sensirion's URL redirected to the home page.
  - The room temperature range: CONTEXT says only "indoor rooms".

## 2. Intended operation (as far as it matters for the parts)

- **Input path:** USB-C VBUS goes through the U15 TPS259474L eFuse to +5V. The eFuse settings are:
  - UVLO about 4.34 V (R44+R34 / R35)
  - OVLO about 6.36 V (R36 / R37); OVLO pin 0.94 V at 5 V
  - PGTH about 4.33 V (R38 / R39)
  - current limit R42 1.65 k, giving 1.80 to 2.20 A
  - latch-off after a fault
- **3.3 V rail:** U2 TPS62932 turns +5V into +3V3 (1.2 MHz, L1 2.2 uH, 3.307 V).
- **Switched rails:**
  - U3 SGM2210 supplies 3V3_SENS, enabled by SENS_EN.
  - U13 and U14 TPS25200 supply the radar rails; J6 is empty in this batch.
- **Panel booster:**
  - +3V3 feeds F1 (net /EPD_3V3F), then L2 (net /EPD_SW).
  - Q1 switches /EPD_SW, with R19 as current sense.
  - D2 rectifies into /EPD_VGH; C26 with D3 and D4 forms a charge pump for /EPD_VGL.
  - The SSD1680 in the panel makes VSH1, VSH2, VSL and VCOM.
  - The booster switches only during a refresh (full update 3 s, GDEY p.10). However, the DC path +3V3 -> F1 -> L2 -> D2 -> /EPD_VGH
    exists whenever +3V3 is up (`nets.csv`: F1, L2, D2 rows).
- **Reset:** U16 TLV803EA30 holds the U4 EN pin low until +3V3 passes VIT- plus hysteresis, then waits 200 ms.
- **Startup:** VBUS rises, the eFuse switches on above UVLO, the buck soft-starts, and reset releases 200 ms later.
- **Exposure:** the two prototypes run first on the bench under supervision. Unattended use starts only after a later release (CONTEXT).
  The owner connects the panel after delivery, so the booster rails are first stressed on the bench.

## 3. Findings

### A1. 10 V capacitors on the panel's high-voltage rails (BOM line 7, C26413)

**Anchor**
- `fab/climasense-2.0-bom.csv:7` lists "CL10A105KP8NNNC", C17, C18, C19, C20, C21, C22, C23, C24, C27, C28, C26413.
- `hardware/parts.csv:16-23, 26-27` give the value "1uF/50V" with the same MPN.
- Nets (`hardware/nets.csv`):

| Net | Capacitors | nets.csv lines | Panel pin |
|---|---|---|---|
| /EPD_VGH | C22, C27 | 148-149 | J5 pin 21 |
| /EPD_VGL | C23, C28 | 153-154 | J5.23 |
| /EPD_VSH1 | C19 | 158 | J5.20 |
| /EPD_VSH2 | C20 | 161 | J5.5 |
| /EPD_VSL | C21 | 164 | J5.22 |
| /EPD_VCOM | C24 | 142 | J5.24 |
| /EPD_VDD | C18 | 145 | |
| +3V3 | C17 | 2 | |

**Part data**
- C26413 is Samsung CL10A105KP8NNNC: 1 uF +/-10 % **10 V** X5R 0603.
- Both the JLCPCB and LCSC records say "10V 1uF X5R +/-10% 0603", and Samsung's voltage letter "P" means 10 V.
- It is an extended part with 83,552 in stock.

**Requirement (maker's recommended circuit)**
- GDEY0213B74 specification, Rev 1.0, 2021-03-17, p.29: the reference circuit's component list gives the 1 uF capacitors as
  "0603/0805; X5R/X7R; Voltage Rating: 25V".
- SSD1680 datasheet Rev 1.4 (Apr 2021), p.44, Table 13-1: C2-C7 are 1 uF, "Voltage Rating: 25V". The note says values may
  depend on the panel, but the rating is a minimum, not an example.

**Stress**

| Rail | Range (SSD1680 p.5) | POR value (SSD1680 p.21-22) | Caps above 10 V at POR |
|---|---|---|---|
| VGH | 10 to 20 V | 20 V (command 0x03, A = 00h) | C22, C27 (2x rating) |
| VGL | -VGH | -20 V | C23, C28 (2x rating) |
| VSH1 | 2.4 to 17 V | 15 V (command 0x04) | C19 (1.5x rating) |
| VSL | -5 to -17 V | -15 V | C21 (1.5x rating) |
| VSH2 | 2.4 to 17 V | 5 V | depends on OTP waveform |
| VCOM (AC mode) | up to VSH1+DCVCOM and VSL+DCVCOM | | depends on OTP waveform |

- The firmware never sends command 0x03 or 0x04. It defines only the commands in `ssd1680.cpp:11-25`. Line 108 sends update
  sequence 0xF7 (defined at `ssd1680.cpp:34`), which loads the panel's OTP settings. The rails therefore run at POR or OTP values.
- Even the lowest legal VGH, 10 V, equals the capacitor's rating.
- C17 (3.3 V) and C18 (1.8 V) are within 10 V, but they are still below the panel's 25 V requirement.

**Cause**
- The MPN's voltage letter is P (10 V) where the value field says 50 V, which would be letter B.
- The BOM, the CPL and the supplier record all carry C26413, so JLCPCB will fit exactly this part.

**Effect, and the case against it**
- Against: MLCCs usually break down well above their rating, so failure at the first refresh is not certain.
- For: the rating is the maker's limit, and three effects follow from exceeding it:
  - X5R DC-bias loss on the thinnest dielectric leaves only a fraction of 1 uF at 15 to 20 V. Ripple rises and refreshes may fail.
  - Insulation degradation speeds up, so the lifetime is unknown.
  - A short in C22 or C27 is a permanent DC path +3V3 -> F1 -> L2 -> D2 -> GND, whether or not the panel is refreshing.

**What bounds harm**
- F1 is a Bourns MF-FSMF010X (datasheet p.1 table; p.2 derating):
  - Ihold 0.10 A and Itrip 0.30 A at 23 C
  - trips within 1.0 s at 0.50 A
  - 0.5 W typical when tripped; Vmax 15 V
  - Ihold falls to 0.07 A at 50 C
- After a trip, about 0.5 W stays in F1, which is its rated tripped state. By my estimate (0.5 W / 3.3 V), about 0.15 A
  flows into the short.
- +3V3 stays up, because the buck is rated 2 A.
- The worst case is therefore loss of the display on that unit plus a warm F1. I see no rail collapse and no fire path.
- Exposure starts at the first refresh on the supervised bench. On an unattended unit, a tripped F1 would stay at 0.5 W until
  power is removed.

**Units exposed and recovery**
- Both units: it is a shared BOM line.
- Replacing ten 0603 capacitors by hand is possible but tedious, so fixing this before the order is far cheaper.
- No unpowered test detects it. A multimeter at TP18 (VGH) during a refresh confirms the stress level but not damage.

**Correction (smallest)**
- Change BOM line 7, and the MPN and LCSC fields of these ten references in `parts.csv`, to **C15849 CL10A105KB8NNNC**
  (1 uF +/-10 % 50 V X5R 0603). It is JLCPCB basic with 11,929,788 in stock.
- This keeps the recommended 1 uF and the 0603 land, exceeds the panel's 25 V minimum and matches the schematic value. It also
  removes one extended line.
- 25 V alternatives (all extended):
  - C29936 CL10B105KA8NNNC (X7R), 4.26 M in stock
  - C5673 CL10A105KA8NNNC, 6.0 M in stock
  - C77046 GRM188R61E105KA12D, 134,951 in stock
- I prefer 50 V: at 20 V a 25 V part runs at 80 % of its rating and loses more capacitance to DC bias.
  This is the usual MLCC behaviour; I have not checked it against Samsung's curves.

**Priority A:** a maker rating is exceeded in intended use, on both units.

### B1. Narrow reflow window: U6/U7 limits against the U4 module profile

**Anchor**
- `order/ORDER.md:28` asks for one reflow pass with U6/U7 at most 245 C.
- Order notes p.2 §2.1: "Your standard profile (240 +/- 5 C) is fine if it stays within: U6 and U7 at most 245 C everywhere,
  including the cap of U6; U6 < 3 C/s rise, < 30 s at peak, < 60 s above 220 C, cooling < 4 C/s".
- BOM lines 49 (U4), 51 (U6) and 52 (U7).

**Sources**

| Part | Document | Profile limits |
|---|---|---|
| SCD41 (U6) | SCD4x datasheet v1.7, Apr 2025, §4.5, p.26, Table 41 | peak 245 C for < 30 s; > 220 C for < 60 s; ramp up < 3 C/s; ramp down < 4 C/s; "the temperature within the sensor cap can be higher than the temperature measured at the pad ... 245 C is not exceeded at any time in any part of the sensor"; one reflow only |
| SGP41 (U7) | SGP41 datasheet v1.0, Dec 2021, §5.4, p.19 | TP 245 C, tp <= 30 s; ramp down < 4 C/s |
| ESP32-C6 module (U4) | ESP32-C6-WROOM-1 datasheet v1.4, §12.3, p.46, Fig. 12-1 | peak 235-250 C; 60-90 s above 217 C; preheat 150-200 C for 60-120 s; cooling 1-5 C/s; single reflow |
| JLCPCB process | blog "reflow-soldering-profile-explained" | peak 230-250 C; 45-90 s above liquidus |

**The window**
- U4 wants at least 60 s above 217 C and a peak of at least 235 C.
- U6 must stay under 60 s above 220 C and at or below 245 C, including inside its cap.
- Near liquidus at about 1 C/s, 60 s above 217 C is roughly 54 s above 220 C. That is feasible, but only a few seconds wide.
- The peak window is 235 to 245 C at the parts. The notes accept 240 +/- 5 C at JLCPCB's measuring point, whose top equals U6's
  limit with nothing left for the hotter cap.
- U4 sits at the 0 mm end and U6 at about 110 mm.

**Requirement against example**
- U6's 245 C is a maker limit. U4's figures are a recommended profile.
- The notes correctly put U6 first.
- The residual risk is either U6/U7 overheated (Sensirion p.25: "yield loss and reliability degradation") or U4 under-reflowed.
  U4's bottom ground pad is not on the X-ray list.

**Units, recovery and case against**
- Both units go through the same profile run.
- U6, U7, U8 and U11 must not be reworked (notes p.2 §2.4). A damaged sensor means losing that function on the unit, which is
  harmless. U4's castellations can be touched up with an iron; its bottom pad cannot.
- Against: JLCPCB regularly solders SCD4x and ESP32 modules together, and the notes ask JLCPCB to say so if it cannot comply.

**Check or correction**
- In the assembly remark, ask JLCPCB for a peak in the low half of its tolerance (about 235 to 240 C) and to report the measured
  time above 217 C and the peak. Alternatively, accept the risk for two prototypes.
- After delivery, run the SCD41 self-test and compare CO2 against outdoor air after the 5-day recovery (SCD4x p.26).
  Inspect U4's castellations, then flash it over USB.

**Priority B:** margin and yield.

### C1. JLCPCB records list MSL 3 for SCD41 and VEML6031

**Anchor:** BOM lines 51 (C3659362) and 55 (C3678616). Order notes p.2 §2.6: "do not bake U6 and U7 (both MSL 1) ... U12 (MSL 2a)
on its tape: at most 45 C".

**Sources**

| Part | Maker's level | JLCPCB record | Other maker data |
|---|---|---|---|
| SCD41 (U6) | MSL1 (SCD4x v1.7 §4.4, p.25) | MSL 3 | short-term storage -40 to 70 C (p.4) |
| SGP41 (U7) | MSL1 (v1.0, p.8) | MSL 1 | |
| VEML6031X00 (U12) | MSL 2a, floor life 4 weeks (Rev 1.4, 18-Dec-2025, p.1) | MSL 3 | drying on reel 192 h at 40 C +5 C (p.14) |

**Risk:** JLCPCB's floor follows its own database. An MSL 3 flag could start a standard bake above SCD41's 70 C storage limit.
The remark already says the right thing; what remains is a process slip.

**Check:** at the production confirmation, ask JLCPCB to confirm that U6 and U7 are not baked and U12 stays at or below 45 C.
Optionally, cite "SCD4x datasheet v1.7 §4.4, MSL1" in the remark. **Priority C.**

### C2. TPS62932 feedback divider far below TI's recommended impedance

**Anchor:** BOM lines 23-24 (R3 470 ohm, R4 150 ohm, 0.1 %). `nets.csv:17, 78, 79, 355` (+3V3 - R3 - /BUCK_FB - R4 - GND).

**Source:** TPS62932 datasheet SLUSEA4D (Aug 2022), p.19: "Setting RFBB = 10 kohm and RFBT in the range of 10 kohm to
300 kohm is recommended for most applications"; Vref 0.8 V +/-1 %.

**Calculation**
- Vout = 0.8 x (1 + 470/150) = 3.307 V.
- Divider current = 3.307 / 620 = 5.33 mA.
- R3 dissipates 13.4 mW (of 60 mW), R4 4.3 mW, 17.6 mW in total, all the time.

**Assessment**
- This is guidance, not a requirement, and the circuit works.
- It costs about 5 mA standby and two 0.1 % extended parts (R4 has only 4,215 in stock).
- If it is intentional, for example as a minimum load, document it. Otherwise 47 kohm / 15 kohm keeps the same ratio and
  3.307 V within TI's range.

**Priority C.**

### C3. Thin or single-source lines (no problem for this order)

All lines cover the 2-board need; the details are in §5. For repeat builds:

| Line | Part | JLCPCB stock | Note |
|---|---|---|---|
| 51 | SCD41-D-R1 | 186 | the R2 reel has 3 |
| 45 | SKRTLBE010 | 192 | LCSC 0; JLCPCB minimum purchase 40 against 5 needed; no drop-in, since SKRTLAE010 C110293 has guide bosses per the Alps catalogue and the buttons are a product requirement |
| 18 | J5 KH-FPC | 946 | single source |
| 52 | SGP41 | 1,326 | |
| 46 | U1 | 1,627 | |
| 49 | U4 | 2,808 | LCSC 0 |
| 43 | R42 1.65 k | 1,074 | alternative C185453 RC0402FR-071K65L, 21,566 |
| 11 | TDK 4.7 uF | 3,995 | alternative C437557 |

**Correction:** none for this order. For repeat builds, pre-order SCD41 and SKRTLBE010 through JLCPCB's parts service, or use the
fallbacks in §5. **Priority C.**

### C4. 39 of 57 lines are extended

- Each unique extended part carries JLCPCB's extended-part loading fee (amount not verified).
- Basic swaps that keep value and rating:
  - line 7 -> C15849 (the A1 fix)
  - line 31, R18 1 Mohm 0603 -> C22935 0603WAF1004T5E (100 mW, 75 V, the same rating)
- Not recommended without checking pulse rating: R19 2.2 ohm and R45/R46 1 ohm. These are CRCW...HP 500 mW parts; the basic
  C17521 and C25271 are 125 mW.

**Priority C:** cost only.

## 4. Manual checks: what each one catches, and what changes

1. **Before payment, BOM-matching page.**
   - Check: C17 to C28 show 1 uF 50 V (C15849).
   - Catches: A1 not fixed.
   - Action: if C26413 still appears, do not order.
2. **Placement confirmation** (ordered "yes, no automatic confirmation").
   - Check every polarised part, in particular those whose CPL rotation already includes a library offset:
     - D6 (+90): the cathode band, pad 1 on +5V at y 13.4, must face the bottom (J1) edge. Pad 2 (+3V3) is at y 9.0 (`pads.txt:158-159`).
     - U2 (270, SOT-583, nearly symmetric): pin 1 (GND) must be at the part's lower-right in the top view (`pads.txt:475`).
     - U16 (+90) and Q1 (180).
     - U1 and U3 as in the notes' pictures.
   - Catches: rotation errors before production.
   - Action: correct the rotation in the confirmation, or ask JLCPCB.
3. **Unpowered, on receipt: diode test, red on TP32 (+5V) and black on TP2 (+3V3).**
   - Expected: open, apart from capacitors charging.
   - Fault: about 0.2 to 0.35 V means D6 is reversed.
   - Action: do not power the board. +3V3 would reach about 4.6 V, above U4's 3.6 V maximum (ESP32-C6-WROOM-1 v1.4 p.26) and
     close to the panel's VCI absolute maximum of 4.0 V (GDEY p.9). Replace D6 by hand.
   - The reverse polarity should read the D6 forward drop, which shows D6 is fitted.
4. **Supervised first power with the panel connected.**
   - Check:
     - C25 (/EPD_3V3F) should equal +3V3, which shows F1 has not tripped.
     - During a full refresh (3 s), TP18 (VGH) should read about +20 V and TP17 (VSH1) about +15 V.
   - Catches: a booster fault or a tripped F1. It also confirms the stress the A1 part must take.
   - Action: if F1 trips or gets hot, remove power and inspect C22 and C27.
5. **SCD41 self-test, then CO2 against outdoor air after 5 days (B1).**
   - Catches: reflow damage to U6.
   - Action: if it fails, record it and do not rework. The unit only loses CO2.
6. **U4 castellation inspection under magnification, plus flashing over USB and a Wi-Fi check (B1).**
   - Catches: an under-reflowed module. It does not catch voids under the ground pad.
   - Action: touch up the castellations with an iron.

## 5. Per-line stock, type, lifecycle and alternatives (JLCPCB/LCSC data of 2026-12-25)

Notes on the columns:
- "Needed" = 2 boards x quantity per board + JLCPCB attrition (lossNumber).
- Every line shows componentStatus "yes". None needs pre-order or substitution.
- LCSC returned no record for L2, U5, U6 and U7; JLCPCB data was used for those.
- TI lists TPS25200DRVR, TPS259474LRPWR, TPS62932DRLR, TLV803EA30DBZR and TPD2E2U06QDCKRQ1 as Active (ti.com product pages).
- I did not check lifecycle at maker level for the non-TI parts.

| BOM line | Refs (per board) | Schematic value | Maker part | LCSC | JLCPCB type | JLCPCB stock | Needed (2 boards + attrition) | MSL in JLCPCB data | LCSC cycle / LCSC stock | Alternative (JLCPCB stock) |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | C1,C2,C5,C35 (4) | 22uF | CL21A226MAQNNNE | C45783 | basic | 3,829,402 | 12 | MSL 1 | normal / 20 | basic, stock ample |
| 3 | C3 (1) | 10uF/25V | CL10A106MA8NRNC | C96446 | basic | 4,246,085 | 10 | MSL 1 | normal / 169520 | basic, stock ample |
| 4 | C4,C9,C26,C44 (4) | 4.7uF/50V | CL21A475KBQNNNE | C98192 | extended | 242,175 | 14 | MSL 1 | normal / 39010 | C49296963 (same BOM, X7R) or C437557 GRM21BZ71H475KE15L, 138,500 |
| 5 | C6..C49 (10) | 100nF | CL05B104KO5NNNC | C1525 | basic | 41,376,559 | 35 | MSL 1 | normal / 10058900 | basic, stock ample |
| 6 | C7..C41 (5) | 1uF | CL05A105KA5NQNC | C52923 | basic | 11,667,439 | 22 | MSL 1 | normal / 2838400 | basic, stock ample |
| 7 | C17..C28 (10) | 1uF/50V | CL10A105KP8NNNC | C26413 | extended | 83,552 | 30 | MSL 1 | normal / 57190 | **replace**: C15849 CL10A105KB8NNNC 50 V basic, 11.9 M; or C29936 CL10B105KA8NNNC 25 V X7R; C5673 CL10A105KA8NNNC 25 V; C77046 GRM188R61E105KA12D 25 V |
| 8 | C25 (1) | 4.7uF/25V | CL21A475KAQNNNE | C1779 | basic | 1,450,232 | 12 | MSL 1 | normal / 2000 | basic, stock ample |
| 9 | C34,C37 (2) | 100nF/50V | CL05B104KB54PNC | C307331 | basic | 20,034,058 | 16 | MSL 1 | normal / 981400 | basic, stock ample |
| 10 | C39,C43,C48 (3) | 10nF/50V | CL05B103KB5NNNC | C15195 | basic | 4,011,089 | 21 | MSL 1 | normal / 247500 | basic, stock ample |
| 11 | C42,C45,C46,C47 (4) | 4.7uF/50V | C2012X7R1H475KT0A0S | C49296963 | extended | 3,995 | 8 | none | normal / 3995 | C437557 GRM21BZ71H475KE15L (4.7 uF 50 V X7R 0805), 138,500 |
| 12 | C50 (1) | 1nF/50V | 0402B102K500NT | C1523 | basic | 4,126,122 | 17 | MSL 1 | normal / 1291100 | basic, stock ample |
| 13 | D1 (1) | 19-337/R6GHBHC-A01/2T | 19-337/R6GHBHC-A01/2T | C264519 | extended | 8,341 | 6 | none | normal / 5010 | C131204 19-337/R6GHBHC-M01/2T, 45,626 (same body; bin not verified, no maker sheet) |
| 14 | D2,D3,D4,D5 (4) | MBR0530 | MBR0530T1G | C82046 | extended | 123,692 | 10 | MSL 1 | normal / 120140 | C77336 MBR0530, 43,656; C18863 LMBR0530T1G, 26,990 |
| 15 | D6 (1) | PMEG3020EP | PMEG3020EP,115 | C513108 | extended | 29,391 | 2 | MSL 1 | normal / 29390 | C50603 PMEG3050EP,115 (SOD-128, 30 V 5 A), 15,139 |
| 16 | F1 (1) | 0.1A | MF-FSMF010X-2 | C210355 | extended | 13,909 | 6 | MSL 1 | normal / 13900 | none in stock found (C9900033344 = 0) |
| 17 | J1 (1) | USB-C | TYPE-C-31-M-12 | C165948 | extended | 184,893 | 2 | MSL 1 | normal / 167170 | C5337088 TYPE-C-31-M-12A, 1,481 (land not compared) |
| 18 | J5 (1) | GDEY0213B74 | KH-FPC0.5-H2.0SMT-24P-QCHF | C3249999 | extended | 946 | 2 | none | normal / 945 | none found |
| 19 | L1 (1) | 2.2uH | XAL4020-222MEC | C3151182 | extended | 8,703 | 2 | none | normal / 8703 | none in stock (C3039735, C41344912 = 0) |
| 20 | L2 (1) | 47uH | SWPA4030S470MT | C54731 | extended | 16,727 | 6 | MSL 1 | no data / no data | none in stock (C5363795 = 0) |
| 21 | Q1 (1) | Si1308EDL | SI1308EDL-T1-GE3 | C469327 | extended | 19,420 | 4 | MSL 1 | normal / 19420 | keep (GDEY reference part); NX3008NBKW C282548 not equivalent (1.4 ohm at 4.5 V) |
| 22 | R1,R2 (2) | 5.1k | 0402WGF5101TCE | C25905 | basic | 8,440,209 | 19 | none | normal / 5125000 | basic, stock ample |
| 23 | R3 (1) | 470R | PTFR0402B470RP9 | C478872 | extended | 46,061 | 4 | MSL 1 | normal / 46060 | C351698 PTFR0402B470RN9, 3,113 |
| 24 | R4 (1) | 150R | PTFR0402B150RP9 | C2693064 | extended | 4,215 | 4 | MSL 1 | normal / 1620 | C852539 RT0402BRD07150RL, 17,293 |
| 25 | R6,R7,R8,R37 (4) | 10k | 0402WGF1002TCE | C25744 | basic | 36,550,926 | 23 | none | normal / 14103900 | basic, stock ample |
| 26 | R9,R51,R52,R53 (4) | 330R | 0402WGF3300TCE | C25104 | basic | 2,010,719 | 18 | none | normal / 1051800 | basic, stock ample |
| 27 | R10..R47 (6) | 100R | 0402WGF1000TCE | C25076 | basic | 7,637,286 | 27 | none | normal / 2761300 | basic, stock ample |
| 28 | R12,R13 (2) | 2.2k | 0402WGF2201TCE | C25879 | basic | 4,702,240 | 14 | none | normal / 2931900 | basic, stock ample |
| 29 | R14 (1) | 4.7R | 0402WGF470KTCE | C25121 | extended | 137,824 | 12 | none | normal / 98600 | not searched; stock ample |
| 30 | R15..R27 (6) | 100k | 0402WGF1003TCE | C25741 | basic | 14,589,251 | 24 | none | normal / 6143200 | basic, stock ample |
| 31 | R18 (1) | 1M | RC0603FR-071ML | C105578 | extended | 2,991,390 | 12 | MSL 1 | normal / 2827000 | C22935 0603WAF1004T5E basic, 5.1 M (same 100 mW, 75 V) |
| 32 | R19 (1) | 2.2R | CRCW08052R20FKEAHP | C2078808 | extended | 12,573 | 6 | MSL 1 | normal / 10440 | C17521 0805W8F220KT5E basic, 125 mW (pulse rating not checked) |
| 33 | R22 (1) | 4.7k | 0402WGF4701TCE | C25900 | basic | 13,273,093 | 12 | none | normal / 4997600 | basic, stock ample |
| 34 | R28,R32 (2) | 330k | 0402WGF3303TCE | C25778 | extended | 505,237 | 14 | none | normal / 273200 | extended "preferred"; stock ample |
| 35 | R33 (1) | 1M | 0402WGF1004TCE | C26083 | basic | 3,539,114 | 17 | none | normal / 1310600 | basic, stock ample |
| 36 | R34,R44 (2) | 196k | RT0402BRD07196KL | C852585 | extended | 13,610 | 12 | MSL 1 | normal / 13600 | not found; stock 13,610 |
| 37 | R35 (1) | 150k | RT0402BRD07150KL | C852538 | extended | 47,975 | 10 | MSL 1 | normal / 42240 | not searched; stock ample |
| 38 | R36 (1) | 43k | 0402WGF4302TCE | C8329 | extended | 620,878 | 14 | none | normal / 565900 | stock ample |
| 39 | R38 (1) | 26.1k | RT0402BRD0726K1L | C728557 | extended | 5,996 | 10 | MSL 1 | normal / 5750 | not found; stock 5,996 |
| 40 | R39 (1) | 10k | RT0402BRD0710KL | C190095 | extended | 1,600,053 | 14 | MSL 1 | normal / 889350 | stock ample |
| 41 | R40 (1) | 47k | 0402WGF4702TCE | C25792 | basic | 3,679,546 | 14 | none | normal / 1652300 | basic, stock ample |
| 42 | R41 (1) | 33k | 0402WGF3302TCE | C25779 | basic | 1,497,822 | 12 | none | normal / 860000 | basic, stock ample |
| 43 | R42 (1) | 1.65k | 0402WGF1651TCE | C25869 | extended | 1,074 | 12 | none | normal / 1000 | C185453 RC0402FR-071K65L, 21,566 |
| 44 | R45,R46 (2) | 1R | CRCW08051R00FKEAHP | C313850 | extended | 4,154 | 6 | MSL 1 | normal / 4150 | C25271 0805W8F100KT5E basic, 125 mW (pulse rating not checked; keep HP part) |
| 45 | SW1,SW2 (2) | BOOT / USER; RESET | SKRTLBE010 | C127481 | extended | 192 | 5 (buy min 40) | none | normal / 0 | none drop-in: SKRTLAE010 C110293 (45,660) has guide bosses; GT-TC108A C778156 other body |
| 46 | U1 (1) | TPD2E2U06QDCKRQ1 | TPD2E2U06QDCKRQ1 | C915089 | extended | 1,627 | 2 | none | normal / 1295 | C1855726 TPD2E2U06DCKR, 142 (min 76); C5350871 TPD2E2U06DCKR-TP (MCC), 36,179 |
| 47 | U2 (1) | TPS62932DRLR | TPS62932DRLR | C3032935 | extended | 10,418 | 2 | MSL 1 | normal / 10418 | none (single source) |
| 48 | U3 (1) | SGM2210-3.3 | SGM2210-3.3XN5G/TR | C5151474 | extended | 5,170 | 2 | MSL 1 | normal / 70 | none found (LCSC 70) |
| 49 | U4 (1) | ESP32-C6-WROOM-1-N8 | ESP32-C6-WROOM-1-N8 | C5366877 | extended | 2,808 | 2 | MSL 3 | normal / 0 | none (N4 C6034714 has 4 MB flash, 329) |
| 50 | U5 (1) | SHT45-AD1B | SHT45-AD1B-R2 | C5221601 | extended | 3,792 | 2 | MSL 1 | no data / no data | SHT45-AD1B-R3 C6705435 = 0; SHT45-AD1F-R2 C5360602 = 1 |
| 51 | U6 (1) | SCD41-D-R1 | SCD41-D-R1 | C3659362 | extended | 186 | 2 | MSL 3 | no data / no data | SCD41-D-R2 C3659294 = 3; SCD40-D-R2 C3659421, 1,897 (400-2000 ppm only) |
| 52 | U7 (1) | SGP41-D-R4 | SGP41-D-R4 | C3659325 | extended | 1,326 | 2 | MSL 1 | no data / no data | none (single source) |
| 53 | U8 (1) | BMP581 | BMP581 | C5362283 | extended | 25,424 | 2 | MSL 1 | normal / 24972 | none (single source) |
| 54 | U11 (1) | ICS-43434 | ICS-43434 | C5656610 | extended | 3,138 | 2 | MSL 1 | normal / 3138 | none (single source) |
| 55 | U12 (1) | VEML6031X00 | VEML6031X00 | C3678616 | extended | 3,116 | 2 | MSL 3 | normal / 3116 | none in stock (VEML60311X00 C17315001 = 1) |
| 56 | U13,U14 (2) | TPS25200DRV | TPS25200DRVR | C128401 | extended | 9,858 | 4 | none | normal / 8863 | C2653855 TPS25200DRVT, 197 |
| 57 | U15 (1) | TPS259474LRPWR | TPS259474LRPWR | C2864845 | extended | 7,235 | 2 | none | normal / 6239 | TPS259474ARPWR C3662807, 79: auto-retry, not equivalent |
| 58 | U16 (1) | TLV803EA30DBZR | TLV803EA30DBZR | C5218924 | extended | 11,344 | 2 | MSL 1 | normal / 9495 | C52817317 TPTLV803EA30DBZR (3PEAK), 189; C53100574 240 ms, 185 |

basic lines: 18, extended lines: 39

## 6. Datasheet findings: matches, gaps, rejected options

| Part | Item | Value and conditions | Source | Result |
|---|---|---|---|---|
| CL10A105KP8NNNC (C26413) | rating | 10 V X5R 0603 | JLCPCB/LCSC record | **fails**: 25 V minimum (GDEY p.29, SSD1680 p.44), see A1 |
| CL10A105KB8NNNC (C15849) | rating | 1 uF 50 V X5R 0603, basic | JLCPCB/LCSC record | proposed fix |
| CL10B105KA8NNNC, CL10A105KA8NNNC, GRM188R61E105KA12D | rating | 25 V | JLCPCB records | acceptable fallbacks, less margin |
| SSD1680 | rail ranges | VGH 10-20 V, VGL = -VGH, VSH 2.4-17 V, VSL -5 to -17 V, DCVCOM -3 to -0.2 V, ACVCOM up to VSH1/VSL + DCVCOM | SSD1680 Rev 1.4, p.5 | used for A1 |
| SSD1680 | POR values | VGH 20 V; VSH1 15 V; VSH2 5 V; VSL -15 V | p.21-22 | firmware keeps POR/OTP |
| GDEY0213B74 | reference circuit | L 47 uH, Si1308EDL, R 1 M, R 2.2 ohm, 3x MBR0530, 1 uF >= 25 V, 4.7 uF 25 V | p.29 | board matches all except the 1 uF rating |
| GDEY0213B74 | supply and limits | VCI 2.2-3.7 V; abs. max -0.5 to 4.0 V; operating 0-50 C; storage -25 to 70 C | p.9-10 | +3V3 within limits |
| GDEY0213B74 | power | 10.5 mW typ; 3.5 mA typ at VCI 3.0 V; full update 3 s | p.10 | F1 margin large |
| MF-FSMF010X-2 (F1) | ratings | Vmax 15 V; Ihold 0.10 A / Itrip 0.30 A at 23 C; R 0.90-6.00 ohm; 1.0 s at 0.50 A; 0.5 W tripped; Ihold 0.07 A at 50 C, 0.06 A at 60 C | Bourns MF-FSMF p.1-2 | OK on 3.3 V; at least 7x above the panel's average current |
| SWPA4030S470MT (L2) | ratings | 47 uH, 720 / 950 mA, DCR 579 mohm | JLCPCB record | meets GDEY's 47 uH, >= 500 mA |
| SI1308EDL (Q1) | ratings | 30 V N-MOSFET, Vth about 1.5 V, SOT-323 | LCSC sheet | matches the reference; NX3008NBKW rejected (1.4 ohm at 4.5 V) |
| MBR0530T1G (D2-D5) | ratings | 30 V, 0.5 A, 430 mV at 0.5 A | onsemi/LCSC sheet | about 20 V in the pump: 1.5x margin |
| PMEG3020EP (D6) | ratings | 30 V, 2 A, SOD-128 | Nexperia/LCSC sheet | OK; reversed placement would be serious (check 3 in §4) |
| TPS259474L (U15) | variant and pins | adjustable OVLO, circuit breaker, latch-off, PG/PGTH; OVLO pin 0.5-1.5 V window, 0.94 V at 5 V; RILM 1.65 k gives 1.80-2.20 A; EN pull-up 392 k meets the >= 350 k guidance | SLVSFC9C (May 2026) | OK; the auto-retry TPS259474ARPWR is not equivalent |
| TPS25200 (U13/U14) | ILIM | RILIM 330 k and 248 k, inside the recommended 33 k-1.1 M, 1 % | TPS25200 datasheet | OK |
| TPS62932 (U2) | frequency, inductor, divider | RT to GND gives 1.2 MHz; 2.2 uH as in TI's example; 100 nF bootstrap; divider departs from guidance | SLUSEA4D p.19 | C2 |
| TLV803EA30DBZR (U16) | threshold and pins | VIT- 3.08 V +/-2 % max; VHYS 1.2 % typ / 1.5 % max; tD 200 ms; open-drain; DBZ pin 1 GND, 2 RESET, 3 VDD | SLVSES2J p.1, p.8 | pinout matches; margin to the 3.27-3.34 V buck output is about 125 mV falling and about 80 mV rising, not measured (see §11) |
| SGM2210-3.3 (U3) | ratings | VIN 2.5-20 V, abs. max 22 V; COUT effective 1-22 uF | SGMicro/LCSC sheet | OK (about 10 uF on the rail) |
| TPD2E2U06QDCKRQ1 (U1) | pins | DCK pin 1 IO1, 2 IO2, 3 GND; 5.5 V working | TI datasheet | matches |
| ESP32-C6-WROOM-1-N8 (U4) | supply, temperature, MSL | 3.0-3.6 V; -40 to 85 C; MSL 3 / 168 h; peak 235-250 C, 60-90 s above 217 C | v1.4 p.3, p.26, p.46 | B1; EN RC 10 k / 1 uF is only an example, and the supervisor replaces it |
| SCD41 (U6) | temperature, MSL, reflow | -10 to 60 C; storage -40 to 70 C short-term, 10-50 C recommended; MSL1; 245 C / 30 s, < 60 s above 220 C, no wash, one reflow | v1.7 p.4, p.25-26 | B1, C1 |
| SGP41 (U7) | temperature, MSL, stencil | operating -10 to 50 C; MSL1; 245 C / 30 s; stencil 125-150 um | v1.0 p.6, p.8, p.19 | 0.10 mm stencil compensated, see §8 |
| SHT45 (U5) | MSL, pad | MSL1; centre pad not to be soldered | v7.3 (Jun 2026) | NoCentralPad land correct |
| VEML6031X00 (U12) | MSL, temperature | MSL 2a, 4 weeks; peak 260 C; -40 to 110 C | Rev 1.4 p.1, p.14 | C1 |
| BMP581 (U8) | MSL | MSL1 | Bosch/LCSC sheet | OK |
| ICS-43434 (U11) | reflow | peak 260 C | TDK/LCSC sheet | MSL not found (gap) |
| XAL4020-222MEC (L1) | ratings | 2.2 uH, 5.5/5.6 A, 35.2 mohm; MSL1; 3 reflows at 260 C | Coilcraft/LCSC sheet | OK |
| TYPE-C-31-M-12 (J1) | temperature | -30 to 80 C | JLCPCB/LCSC | OK; MSL not given (gap) |
| KH-FPC0.5-24P (J5) | contacts | double-sided contacts, 50 V, -40 to 85 C | LCSC sheet | OK; reflow limit not given (gap) |
| SKRTLBE010 (SW1/SW2) | pins, reflow | terminals 1 and 3 common, 2 is the contact (KiCad pads match); -40 to 90 C; <= 260 C at the top, 2 reflows | Alps spec and catalogue | OK; prohibited-copper area between the legs not checked |
| 19-337/R6GHBHC-A01/2T (D1) | all | | Everlight sheet not obtainable | gap |

## 7. Temperature: room plus self-heating

- **Lowest upper limits:** the panel (0 to 50 C, GDEY p.9) and the SGP41 (operating -10 to 50 C, Table 4 p.6). Next come the
  SCD41 at 60 C, F1's derating to 0.07 A at 50 C (still far above the panel's few mA average), and J1 at 80 C.
- **The rest:**

| Part | Range |
|---|---|
| U4 module | -40 to 85 C |
| LED | -40 to 85 C (JLCPCB data) |
| ICS-43434 | -40 to 85 C |
| BMP581 | -40 to 85 C |
| VEML6031 | -40 to 110 C |
| SHT45 | -40 to 125 C |
| Passives | at least 125 C |

- **Assessment:** in an indoor room of 30 to 35 C, the panel and the SGP41 leave 15 to 20 K for self-heating and sun. That is
  plausible but not measured. CONTEXT gives no room range and no board temperature data exists, so this is missing evidence,
  not a defect. Measure in the closed case before unattended release.

## 8. Reflow, MSL and handling

- **Profile:** see B1. One pass, convection, no wash (notes p.2 §2.1-2.3). This is consistent with SCD4x §4.5 and the ESP32 single-reflow rule.
- **MSL:**

| Part | MSL | Handling |
|---|---|---|
| U4 | 3 (168 h) | JLCPCB's normal handling |
| U12 | 2a (4 weeks) | at most 45 C on tape (notes); Vishay allows drying at 40 C +5 C |
| U6, U7 | 1 | do not bake (notes match the maker) |
| U5, U8, L1, D2-D6, Q1 | 1 | none |
| TPS25200, TPS259474L, TPD2E2U06-Q1 | 2 at 260 C (TI) | none |
| TPS62932 | 1 (TI) | none |
| TLV803E | likely 1 (TI table garbled) | none |
| ICS-43434, Everlight LED, J1, J5 | not found | gap |

  JLCPCB's database disagrees on SCD41 and VEML6031 (C1).
- **Stencil 0.10 mm against SGP41's 125-150 um:** the board enlarges U7's apertures to compensate.
  - Pads are 0.55 x 0.40 mm; apertures are 0.605 x 0.455 mm (`pads.txt:562-567`), 1.25x the pad area.
  - The paste volume therefore equals a 1:1 aperture in a 0.125 mm stencil, the low end of Sensirion's range.
  - The area ratio is 1.33, above IPC-7525's 0.66.
  - The EP paste covers 93 % of its pad.
  - Accepted, not a finding.
- **Other parts:** the SCD41's paste is 1:1 on the signal pads, with the exposed pad split into 4 windows of 1.8 mm. I found no
  Sensirion stencil figure to compare (the handling instructions are a gap).

## 9. Order settings (`order/ORDER.md`)

| Setting | Assessment |
|---|---|
| Surface finish | ENIG: good for flat LGA/DFN lands (U6, U7, U8, U11, U12) |
| Board | 1.6 mm, 1 oz: fine for the TYPE-C-31-M-12 shell legs |
| Vias | tented: fine |
| Confirm production file / confirm placement | "yes, no automatic confirmation": needed for checks 1 and 2 in §4 |
| Substitutions | "none": right for sensors; any stock gap stops the order instead of swapping |
| J6 | not assembled: consistent with BOM and CPL |
| Stencil | 0.10 mm, set in the remark; JLCPCB normally chooses the PCBA stencil itself, so confirm at DFM (not verified) |
| Remarks | the no-wash, one-pass, U6/U7 <= 245 C, X-ray, no-bake and U12 <= 45 C rules agree with the makers' documents. The U1/U3 "as in PDF" pictures agree with the CPL numbers under JLCPCB's library orientation (simulated), so either reading gives the same placement. JLCPCB's records flag X-ray for SCD41, BMP581 and ICS-43434 but not SGP41; JLCPCB may ask about U7. |

## 10. Checked and found right

- **BOM, CPL and parts list:** 117 placements in both BOM and CPL, all on the top layer. MPN and LCSC number are identical in
  BOM and `parts.csv` for all 117. J6 and 37 test points are excluded as intended.
- **Values against nets and ratings:**
  - 22 uF / 25 V and 10 uF / 25 V on <= 5 V
  - 4.7 uF / 50 V X5R, and 4.7 uF / 50 V X7R TDK (LCSC confirms the TDK part: 4.7 uF X7R +/-10 % 50 V 0805)
  - 100 nF / 16 V only on <= 5 V nets
  - 100 nF / 50 V, 1 uF / 25 V 0402, 10 nF / 50 V, 1 nF / 50 V
  - the dVdt capacitor needs >= 4 V and the ITIMER capacitor >= 5 V; both are met
  - every resistor value matches; R3 and R4 dissipate 13.4 and 4.3 mW; the LED current is about 4 mA
- **Placement:** I simulated JLCPCB's library pads at each CPL position and rotation (`scratch/tools/cplsim.py`), and every part
  lands on its board pads. The library offsets are already applied:

| Part | Offset |
|---|---|
| D6 | +90 |
| U2 | 270 |
| U16 | +90 |
| Q1 | 180 |
| U11 | 270 |
| U1 | 180 |
| U3 | 270 |

  The remaining differences are land sizes only: D6 pads at +/-2.2 mm against the record's +/-1.96 mm, U1 0.15 mm, U3 0.195 mm,
  J1's signal pads 0.198 mm shorter (intended per the notes), and the custom anchors on U11 and U15. The SHT45 record has an
  exposed pad, while the board correctly follows Sensirion's no-centre-pad land.
- **Stock:** every line covers 2 boards plus attrition at JLCPCB (§5). The smallest margins are SCD41 (186 against 2) and
  SKRTLBE010 (192 against 5, minimum purchase 40).

## 11. Not checked, and missing evidence

- I have no Everlight D1 datasheet, so the pinout, maximum IF and MSL are not checked against the maker. The JLCPCB stub is not a datasheet.
- I found no MSL or reflow limit for ICS-43434, J1 (HRO) or J5 (Kinghelm).
- JLCPCB's actual profile and thermocouple positions are unknown (B1). So is JLCPCB's stencil choice (§9).
- I did not fetch Samsung DC-bias curves, so the A1 capacitance retention is not quantified.
- Lifecycle at maker level was checked for TI parts only.
- The SSD1680 datasheet used is Rev 1.4 from a distributor-hosted copy, not Solomon's own site.
- I did not check the Alps prohibited-copper area between the SKRTLBE010 legs, or the SGP41 land figure values.
- The TLV803 reset margin against buck ripple and load steps (about 125 mV falling) needs an oscilloscope, which the bench does not have.
- The board's self-heating in the closed case is unknown (§7).
- Topics outside this area (layout, EMC, firmware IO2 function) were not reviewed.
