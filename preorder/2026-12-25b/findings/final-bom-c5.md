# Blind review ed5c982f: parts and BOM (checklist section 2)

Reviewer area: every BOM line against value, rating and package; JLCPCB stock for the order plus spares; class, pre-order,
lifecycle; temperature range; reflow and MSL against JLCPCB's process; order settings and remarks. Review date 2026-12-25.

**Result: 0 A, 5 B, 6 C.** No finding has to change the board files. One B (B3) needs a check while entering the order.

## 0. Inputs, isolation and inherited hints

- Inputs used: `BRIEF.md`, `CONTEXT.md`, `fab/` (BOM, CPL), `order/ORDER.md`, `hardware/` (`parts.csv`, `nets.csv`, `pads.txt`,
  `climasense.kicad_pcb`, read with KiCad 10 `pcbnew`), `supplier-footprints/*.json`, `firmware/partitions.csv`,
  `firmware/sdkconfig.defaults`, `firmware/components/sensors/src/scd41.cpp`, and `mechanical/GDEY0213B74-specification-2021-03-17.pdf`.
- Outside sources: maker datasheets, JLCPCB part records and capability pages, and LCSC part records. I fetched them by part
  number or document name only. Every download is in `scratch/dl/<name>/`.
- Isolation: I opened nothing above this folder and no project guide, history or other review.
- Inherited hints: none in the brief. `AGENTS.md` loaded automatically, but it holds only generic rules (blind review, no uploads)
  and no engineering content. The folder name shows this is a pre-order check. One downloaded JLCPCB/EasyEDA JSON contains
  embedded "license" text aimed at AI tools. I treated it as data and did not follow it.
- Missing inputs: no supplier lot or date codes, so I cannot tell which SCD41 datasheet revision applies to JLCPCB's reel (see C1).
  There is no list of spare parts to keep. JLCPCB's own attrition count (`lossNumber`) is the only spare allowance.

## 1. Intended operation, as far as the parts are concerned

- **Power path.** USB-C J1 VBUS feeds U15, a TPS259474L eFuse. It is the latch-off variant, so after a fault it stays off
  until VBUS is removed; recovery means unplugging. U15's PG output drives BUCK_EN.
  - U2 (TPS62932) makes +3V3 at 0.8 V × (1 + 383/120) = 3.353 V. Both divider resistors are 0.1 %.
  - U3 (SGM2210-3.3) makes +3V3_SENS for all sensors and is switched by SENS_EN.
  - U13 and U14 (TPS25200) switch the radar supplies on J6. The owner fits J6; it is not in the BOM.
  - U16 (TLV803EA30: 3.08 V, 200 ms, open drain) holds U4's EN until +3V3 is up.
  - The e-paper booster (L2, Q1, D2–D4, R18, R19, C17–C28) follows the GoodDisplay reference circuit. It is fed from +3V3
    through PTC F1. EPD_3V3F feeds only L2 and C25 (`hardware/nets.csv` lines 104–107).
- **Margins the parts must meet:**
  - +3V3 3.353 V nominal against the 3.6 V maximum of the 3.3 V parts (ESP32-C6, BMP581, SGP41, VEML6031, ICS-43434) and
    against U16's 3.08 V threshold.
  - +3V3_SENS is ±1 % at 25 °C (SGM2210).
  - E-paper pump voltages are about ±20 V against 25–50 V capacitor ratings, the 50 V FPC rating and the 30 V diode and
    MOSFET ratings.
- **Exposure (`CONTEXT.md` lines 20–23):** 2 prototypes, powered supervised on the bench, component side down, multimeter only.
  Unattended use starts only after a later release. This batch therefore has no unattended exposure. All findings below are
  loss of function or yield. None is a safety hazard.

## 2. Findings

| # | Priority | Before the order | Subject |
|---|---|---|---|
| B1 | B | no | JLCPCB reflow peak 240±5 °C leaves no margin to the SCD41's binding 245 °C limit |
| B2 | B | no | ESP32-C6 module's time above 217 °C and the U6 limit of <60 s above 220 °C leave a window of only a few seconds |
| B3 | B | **yes** | Missing evidence: 127 × 34 mm board against Standard PCBA's 70 × 70 mm minimum; rails' effect not confirmed |
| B4 | B | no | TPS62932 feedback divider 383 Ω/120 Ω departs from TI's recommended 10 kΩ bottom resistor |
| B5 | B | no | F1 PTC added to GoodDisplay's reference booster; departure checked and net benefit shown |
| C1 | C | no | SCD41 MSL: JLCPCB record MSL 3, maker MSL 1 since v1.7; a bake above 70 °C would harm it (order already forbids baking) |
| C2 | C | no | ICS-43434 pick-up sentence is ambiguous, and its "9.8 N" has no maker source |
| C3 | C | no | JLCPCB MSL fields are blank or differ from the maker for several lines |
| C4 | C | no | U5: JLCPCB's footprint has a centre pad, the board deliberately has none |
| C5 | C | no | D6: JLCPCB's package model is SMAF-named for a SOD128 part, with pads up to 0.24 mm off |
| C6 | C | no | Single-source lines with small distributor stock; re-check stock when entering the order |

### B1. Reflow peak: no margin to the SCD41's 245 °C limit

- **Design anchor:** U6 SCD41-D-R1 and U7 SGP41-D-R4 (`fab/climasense-2.0-bom.csv` lines 52–53). `order/ORDER.md` line 15
  selects Standard PCBA. Line 28 says "U6/U7 max 245 C", and line 41 asks for "at most 245 C everywhere, also on the cap of U6".
- **Sources:**
  - Sensirion SCD4x datasheet v1.7 (April 2025), §4.5 and Table 41, pp. 25–26
    (https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf): peak 245 °C for at most 30 s.
    "the temperature within the sensor cap can be higher than the temperature measured at the pad … Care must be taken that a
    temperature of 245 °C is not exceeded at any time in any part of the sensor." Reflow only once, no extra flux, no board wash.
  - Sensirion SGP41 datasheet v1.0 (Dec 2021), §5.4, p. 19: peak 245 °C for up to 30 s.
  - JLCPCB PCB Assembly Capabilities (https://jlcpcb.com/capabilities/pcb-assembly-capabilities), "Reflow temperature" row:
    Standard 240 ± 5 °C; Economic 255 ± 5 °C, not adjustable.
- **Calculation:** the upper end of JLCPCB's tolerance, 240 + 5 = 245 °C, equals the maker's limit at the measuring point, so
  the margin is 0 K. The maker states the cap can run hotter than the measuring point, so the profile allowed by JLCPCB's own
  tolerance can exceed the limit inside U6.
- **Trigger and cause:** an oven running in the upper half of its tolerance band. One oven pass for both boards, so this is a
  shared cause: both U6 (and both U7) are exposed.
- **Evidence against:** the nominal 240 °C is 5 K below the limit. The remark and chat item 7 state the limit, and the order is
  held for answers before production (`ORDER.md` line 32).
- **Effect:** CO2 offset or a failed sensor on both units. That is a harmless loss of function, not a hazard.
- **Recovery:** not practical. Replacing a 10 × 10 mm LGA needs reflow equipment, and the remark (line 28) rules out rework by
  JLCPCB.
- **Smallest correction:** add to chat item 7: "Please set the peak to 235–240 °C and send the measured profile, or name your
  setpoint and where the thermocouple sits." 235 °C still meets the ESP32-C6 module's 235–250 °C peak (see B2).
- **Prototype check:** at least 5 days after soldering (SCD4x §4.5 says accuracy recovers within 5 days), read CO2 near an
  open window, where about 420 ppm is expected. A reading off by more than about 100 ppm, or no reading, shows gross reflow
  damage. It does not prevent the damage on these two units. It does decide whether the next batch needs a different profile
  or assembler.
- **Before the order: no.** The answer can be requested in the chat message that already holds production.

### B2. ESP32-C6 module time above liquidus against the U6 limit

- **Design anchor:** U4 ESP32-C6-WROOM-1-N8 (BOM line 50) and `order/ORDER.md` line 41, "less than 60 s above 220 C".
- **Sources:**
  - Espressif ESP32-C6-WROOM-1 & WROOM-1U Datasheet v1.4, §12.3, Fig. 12-1, p. 46
    (https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf): above 217 °C for
    60–90 s, peak 235–250 °C, single reflow, ramp 1–3 °C/s, MSL 3 with 168 h floor life.
  - SCD4x v1.7 Table 41, p. 26: TL 220 °C, tL < 60 s.
- **Calculation:** near liquidus the slope is about 1–2 °C/s. Going from 217 to 220 °C therefore adds roughly 1.5–3 s on each
  ramp, so at one spot the time above 217 °C exceeds the time above 220 °C by about 3–6 s. Meeting both means U4's time above
  217 °C must land near 60–65 s while U6's time above 220 °C stays under 60 s. That window is a few seconds wide and also shifts
  with the temperature difference between the U4 and U6 positions.
- **Trigger and effect:** JLCPCB shortens the time above liquidus to satisfy item 7. U4's ground pad and castellations then wet
  less well (voids or opens) on both boards. The result is loss of function or intermittent Wi-Fi, not a hazard.
- **Evidence against:** Espressif's figure is a recommended profile, while the SCD41 value is a specified limit. A profile at
  about 60 s above 217 °C at U4 is achievable.
- **Recovery:** U4 can be reflowed by a rework shop. It is not practical on the owner's bench.
- **Smallest correction:** none required. Optionally:
  - Add to item 7: "U6/U7 limits take priority. At U4 please aim for about 60 s above 217 °C."
  - Add U4 to the X-ray list (line 28) to catch ground-pad voiding, which no multimeter test reveals.
- **Prototype check:** power-up, USB programming and a Wi-Fi/MQTT session catch opens. They do not catch voiding.
- **Before the order: no.**

### B3. Missing evidence: board size against Standard PCBA's minimum

- **Design anchor:** `order/ORDER.md` line 7 (127 × 34 mm), line 15 (Standard PCBA), line 17 (rails by the assembler) and
  line 24 (rails on the long edges only, with tab positions).
- **Source:** JLCPCB PCB Assembly Capabilities, "Dimension" row and FAQ: Standard PCBA single PCB 70 × 70 mm to
  460 × 500 mm; edge rails "Necessary".
- **Gap:** the board's 34 mm width is below the 70 mm minimum. I found nothing that says whether JLCPCB's added rails count
  towards the 70 mm (they would need about 18 mm each) or whether JLCPCB will turn the job into a panel. A panel would change
  the edge and tab arrangement fixed in the PCB remark and chat items 2–4.
- **Effect if it goes wrong:** an order hold or a panel proposal. That is delay, not damage.
- **Smallest check:** while entering the order, confirm that the Standard PCBA form accepts a single 127 × 34 mm board with
  "Edge rails: added by JLCPCB" and shows the rail width it uses. If it requires a panel, decide the layout and update the
  PCB remark before paying.
- **Before the order: yes.** It is decided in the order form itself and costs nothing to check.

### B4. TPS62932 feedback divider departs from TI's recommendation

- **Design anchor:** R3 383 Ω (RT0402BRD07383RL, BOM line 23) and R4 120 Ω (RT0402BRD07120RL, BOM line 24) on U2 FB.
- **Source:** TI TPS62932 datasheet SLUSEA4D, §9.2.2 feedback resistors, p. 19 (https://www.ti.com/lit/ds/symlink/tps62932.pdf):
  "Setting RFBB = 10 kΩ and RFBT in the range of 10 kΩ to 300 kΩ is recommended for most applications. Lower RFBB increases
  the divider current and reduces efficiency at very light load." This is a recommendation, not a requirement.
- **Calculation:**
  - Divider current 0.8 V / 120 Ω = 6.7 mA, which is 22 mW from 3.353 V.
  - R3 dissipates 17 mW and R4 5 mW, both within the 62.5 mW rating of these 0402 parts.
  - Output 3.353 V, correct for 3.3 V parts with the 0.1 % parts chosen.
- **Assessment:** the low impedance looks deliberate. It is a standing load that sinks the reverse leakage of D6 (PMEG3020EP,
  anode +3V3, cathode +5V, about 130 µA typical at 5 V and 25 °C, more when warm), which a PFM buck cannot sink. It also
  makes FB less noise-sensitive. The only cost in normal use is 22 mW, insignificant on USB power.
- **Correction:** none. Keep the values.
- **Before the order: no.**

### B5. F1 PTC added to GoodDisplay's reference booster

- **Design anchor:** F1 MF-FSMF010X-2 (BOM line 16) between +3V3 and EPD_3V3F, and C25 4.7 µF/25 V (`nets.csv` lines 104–107).
- **Sources:**
  - GDEY0213B74 specification (2021-03-17), reference circuit, p. 29 (`mechanical/`). L1 is fed directly from 3.3 V with C4
    4.7 µF/25 V. This is an example circuit.
  - Bourns MF-FSMF datasheet (https://www.bourns.com/docs/Product-Datasheets/mf-fsmf.pdf), pp. 1–3: Ihold 0.10 A and Itrip
    0.30 A at 23 °C; Ihold 0.08 A at 40 °C and 0.06 A at 60 °C; Vmax 15 V; Rmin 0.9 Ω; R1max 6 Ω; trips at 0.5 A within 1 s;
    260 °C reflow; hand soldering not recommended.
- **Calculation:**
  - If Q1 fails short, the current without F1 would be about 3.3 V / (2.2 Ω R19 + 0.58 Ω L2) ≈ 1.2 A, which is about 3 W in R19.
  - With F1 (Rmin 0.9 Ω) the current is about 0.8–0.9 A until it trips. The rated time at 0.5 A is 1 s; at this current it
    trips faster.
  - Normal booster input averages a few mA (refresh energy of a 2.13" panel), so the drop across R1max is below 0.1 V.
    C25 covers the peaks.
- **Assessment:** a departure from the example with a net benefit. It contains a booster fault to that unit, and its effect on
  normal use is negligible.
- **Correction:** none.
- **Before the order: no.**

### C1. SCD41 MSL data conflict

- **Anchor:** U6 (BOM line 52); `ORDER.md` line 28 "Do not bake U6/U7" and line 37 (chat item 5).
- **Sources:**
  - SCD4x v1.7 §4.4, p. 25: "must be treated according to MSL1". Table 5, p. 4: short-term storage −40…70 °C. The revision
    history (v1.7) says "Updated moisture sensitivity level specification from MSL3 to MSL1". The ordering code is unchanged
    (SCD41-D-R1 = 3.000.960, Table 42).
  - SCD4x v1.5 (Jul 2023) §4.4 still said MSL 3 with bake conditions.
  - JLCPCB record C3659362 lists `MSL 3`.
- **Risk:** a reel bagged under v1.5 or earlier may carry an MSL 3 label, and JLCPCB's floor-life tracking could schedule a
  bake. A bake above 70 °C would exceed the maker's storage limit on both U6.
- **Evidence against:** the remark and item 5 forbid baking and ask how JLCPCB dries. A 60-piece tape reel is normally dried
  at low temperature. This needs a chain of events, so it is rated C.
- **Correction:** optional; add "maker changed SCD41 to MSL 1 in datasheet v1.7" to item 5.
- **Before the order: no.**

### C2. ICS-43434 pick-up wording

- **Anchor:** `ORDER.md` line 42, "U11: no air into its hole and no vacuum on it, at most 9.8 N".
- **Source:** TDK InvenSense ICS-43434 datasheet DS-000069 Rev 1.2, p. 18 (LCSC copy for C5656610):
  - "Use a standard pickup tool … the pickup tool can make contact with any part of the lid surface."
  - "Do not pick up the microphone with a vacuum tool that makes contact with the bottom side."
  - "Do not pull air out of or blow air into the microphone port." "Do not use excessive force."
  - The datasheet gives no force value.
- **Issue:** "no vacuum on it" can be read as "no vacuum nozzle at all", which could lead to a query or hand placement.
- **Correction:** "U11: vacuum pick-up on the lid is fine. No vacuum or air at the sound hole on the bottom." Drop "9.8 N" or
  mark it as your own limit.
- **Before the order: no.** It is chat text.

### C3. JLCPCB MSL fields blank or different from the maker

These are JLCPCB records against maker data:

| Part | JLCPCB record | Maker | Maker source |
|---|---|---|---|
| TPS25200DRVR, TPS259474LRPWR, TPD2E2U06QDCKRQ1 | blank | Level-2-260C-1 YEAR | TI addenda |
| TPS62932DRLR, TLV803EA30DBZR | MSL 1 or blank | Level-1 | TI addenda |
| VEML6031X00 | MSL 3 | MSL 2a, 4 weeks, dry 192 h at 40 °C on reel | Vishay doc 80007 Rev 1.4, p. 14 |
| LED, FPC, Alps switch | blank | not checked | — |

- **Effect:** none for this order. A 1-year or 4-week floor life is not reached, and item 5 already states U12's maker values.
- **Correction:** none.
- **Before the order: no.**

### C4. U5: JLCPCB footprint has a centre pad, the board has none

- **Anchor:** U5 footprint `Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad` (BOM line 51) has 4 pads. JLCPCB record
  C5221601 has 5 pads, including the EP.
- **Source:** Sensirion SHT4x datasheet v7.3 (June 2026), §5.3, p. 16 (https://sensirion.com/resource/datasheet/sht4x):
  "Soldering of the central die pad, as well as an exposed copper pad underneath it, is not recommended … due to it acting as
  a heat sink". The board follows the maker.
- **Issue:** JLCPCB's DFM or placement check may flag a "missing pad".
- **Correction:** add to remark item 4: "U5 has no centre pad on purpose (Sensirion SHT4x §5.3)."
- **Before the order: no.**

### C5. D6 package model

- **Anchor:** D6 PMEG3020EP,115 (BOM line 15), footprint `Nexperia_SOD128`.
- **Issue:** JLCPCB record C513108 names the package SMAF. Its pad centres differ from the board's by up to 0.24 mm.
- **Checked:** the rotation offset is 90°, and the CPL value 90 = board 0 + 90 is consistent. Polarity matches: pad 1 is the
  cathode on +5V.
- **Correction:** none. Look at D6 in the placement preview.
- **Before the order: no.**

### C6. Single-source lines with small distributor stock

All lines are in stock for 2 boards plus JLCPCB's attrition. The smallest ratios:

| Part | Line | JLCPCB stock / need | Notes |
|---|---|---|---|
| SCD41-D-R1 C3659362 | 52 | 186 / 2 | LCSC record empty; only alternative SCD41-D-R2 C3659294 has 3 |
| SKRTLBE010 C127481 | 46 | 192 / 5 | LCSC stock 0; JLCPCB minimum purchase 40; no alternative verified |
| KH-FPC0.5-H2.0SMT-24P-QCHF C3249999 | 18 | 946 / 2 | |
| 0402WGF1651TCE C25869 | 43 | 1054 / 12 | CQ02WGF1651TCE C50670487 is an alternative |
| TPD2E2U06QDCKRQ1 C915089 | 47 | 1627 / 2 | |

- **Effect if stock vanishes:** an order delay.
- **Correction:** re-check these five when entering the order.
- **Before the order: no.**

## 3. Per-line table (58 lines, 117 parts; J6 intentionally absent)

Notes on the table:

- **Need** = 2 boards × refs + JLCPCB `lossNumber` (attrition). JLCPCB stock is from the part record retrieved on 2026-12-25.
- **"260 °C (class)"** means the usual lead-free capability. I did not open that passive maker's sheet (see §6).
- **"−"** in the MSL column means I did not check the maker document. The JLCPCB value follows it.
- **Lifecycle** is LCSC `productCycle`. "No LCSC record" means LCSC returned an empty record; for those lines the maker
  ordering tables were checked instead (§4).
- **Alternatives:** "unverified" means equivalence was not checked.

| BOM line | Refs | MPN / LCSC | Value, rating, package | JLC | JLC stock / need | MSL maker; JLC | Max reflow | Temp °C | Lifecycle | Alternative |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | C1,C2,C5,C35 | CL21A226MAQNNNE / C45783 | 22 uF 25 V X5R ±20 % 0805 ok | basic | 3852842 / 12 | -; JLC MSL 1 | 260 °C (class) | X5R −55…85 | normal; LCSC stock 0 | any 22 uF/25 V X5R 0805, e.g. TDK C2012X5R1E226M (C338078) |
| 3 | C3 | CL10A106MA8NRNC / C96446 | 10 uF 25 V X5R ±20 % 0603 ok | basic | 4272311 / 10 | -; JLC MSL 1 | 260 °C (class) | X5R −55…85 | normal; LCSC stock 0 | basic; Taiyo Yuden TMK107BBJ106MA-T (C386081) |
| 4 | C4,C9,C26,C44 | CL21A475KBQNNNE / C98192 | 4.7 uF 50 V X5R ±10 % 0805 ok | ext | 242066 / 14 | -; JLC MSL 1 | 260 °C (class) | X5R −55…85 | normal; LCSC stock 34740 | Murata GRM21BR61H475KE51L (C162420) |
| 5 | C6,C8,C10,C13,C14,C30,C31,C32,C38,C49 | CL05B104KO5NNNC / C1525 | 100 nF 16 V X7R ±10 % 0402 ok | basic | 41829714 / 35 | -; JLC MSL 1 | 260 °C (class) | X7R −55…125 | normal; LCSC stock 9641400 | basic; Murata GRM155R71C104KA88D (C71629) |
| 6 | C7,C11,C12,C40,C41 | CL05A105KA5NQNC / C52923 | 1 uF 25 V X5R ±10 % 0402 ok | basic | 11791185 / 22 | -; JLC MSL 1 | 260 °C (class) | X5R −55…85 | normal; LCSC stock 2685700 | basic; Murata GRM155R61E105KA12J (C2186557) |
| 7 | C17,C18,C19,C20,C21,C22,C23,C24,C27,C28 | CL10A105KB8NNNC / C15849 | 1 uF 50 V X5R ±10 % 0603 ok (GoodDisplay ≥25 V) | basic | 11950368 / 30 | -; JLC MSL 1 | 260 °C (class) | X5R −55…85 | normal; LCSC stock 582050 | basic; Yageo CC0603KRX5R9BB105 (C128624) |
| 8 | C25 | CL21A475KAQNNNE / C1779 | 4.7 uF 25 V X5R ±10 % 0805 ok (GoodDisplay C4 4.7 uF/25 V) | basic | 2487886 / 12 | -; JLC MSL 1 | 260 °C (class) | X5R −55…85 | normal; LCSC stock 983520 | basic; Yageo CC0805KKX5R8BB475 (C132173) |
| 9 | C34,C37 | CL05B104KB54PNC / C307331 | 100 nF 50 V X7R ±10 % 0402 ok | basic | 20102478 / 16 | -; JLC MSL 1 | 260 °C (class) | X7R −55…125 | normal; LCSC stock 667500 | basic; Yageo CC0402KRX7R9BB104 (C131394) |
| 10 | C39,C43,C48 | CL05B103KB5NNNC / C15195 | 10 nF 50 V X7R ±10 % 0402 ok | basic | 4060850 / 21 | -; JLC MSL 1 | 260 °C (class) | X7R −55…125 | normal; LCSC stock 220000 | basic; Murata GRM155R71H103KA88D (C77019) |
| 11 | C42,C45,C46,C47 | C2012X7R1H475KT0A0S / C49296963 | 4.7 uF 50 V X7R ±10 % 0805 ok (TDK delivery code of C2012X7R1H475K125AC, catalog p.2) | ext | 3995 / 8 | -; JLC – | 260 °C (class) | X7R −55…125 | normal; LCSC stock 3995 | Murata GRM21BZ71H475KE15L (C437557, X7R 50 V) |
| 12 | C50 | 0402B102K500NT / C1523 | 1 nF 50 V X7R ±10 % 0402 ok | basic | 4129258 / 17 | -; JLC MSL 1 | 260 °C (class) | X7R −55…125 | normal; LCSC stock 1227800 | basic; FH 0402B102J500NT (C574056) |
| 13 | D1 | 19-337/R6GHBHC-A01/2T / C264519 | RGB 1.6x1.6 common anode; pins 1-3 cathodes B/R/G, 4-6 anodes, matches nets and supplier symbol | ext | 8341 / 6 | not verified (datasheet 404); JLC – | not verified | −40…85 | normal; LCSC stock 4800 | none verified; do NOT use 19-337C/RSBHGHC (different colour order) |
| 14 | D2,D3,D4,D5 | MBR0530T1G / C82046 | 30 V 0.5 A Schottky SOD-123 ok (GoodDisplay ≥30 V, ≥0.5 A) | ext | 123692 / 10 | 1; JLC MSL 1 | 260 °C | Tj −65…125 | normal; LCSC stock 119750 | TECH PUBLIC MBR0530 (C53100353), unverified |
| 15 | D6 | PMEG3020EP,115 / C513108 | 30 V 2 A Schottky SOD128 ok | ext | 29396 / 2 | 1; JLC MSL 1 | 260 °C | Tj ≤150 | normal; LCSC stock 29395 | PMEG3020EP-QX (C5829102) or PMEG3030EP,115 (C255587) |
| 16 | F1 | MF-FSMF010X-2 / C210355 | PTC 0.10 A hold / 0.30 A trip, 15 V, 0603 ok on 3.3 V | ext | 13909 / 6 | -; JLC MSL 1 | 260 °C; no hand solder | −40…85 (Ihold 0.08 A at 40 °C) | normal; LCSC stock 13900 | Littelfuse 0603L010YR (C207010) |
| 17 | J1 | TYPE-C-31-M-12 / C165948 | USB-C 16P, 5 A 20 V; land matches drawing | ext | 194544 / 2 | -; JLC MSL 1 | 260 °C 10 s | −30…80 | normal; LCSC stock 168420 | none verified (HRO -12A variant unverified) |
| 18 | J5 | KH-FPC0.5-H2.0SMT-24P-QCHF / C3249999 | 24P 0.5 mm FPC, 0.3 mm FPC, 50 V 0.5 A | ext | 946 / 2 | -; JLC – | not stated (gap) | −40…85 | normal; LCSC stock 945 | none verified |
| 19 | L1 | XAL4020-222MEC / C3151182 | 2.2 uH 5.5 A, Isat 5.6 A, 35 mΩ, 4x4 ok | ext | 8698 / 2 | 1 (Coilcraft); JLC – | 260 °C | −40…125 | normal; LCSC stock 8698 | Coilcraft XGL4020-222MEC (C6012410) |
| 20 | L2 | SWPA4030S470MT / C54731 | 47 uH ±20 %, 0.72 A rated, Isat 0.95 A ok (GoodDisplay 47 uH, 0.5 A) | ext | 16727 / 6 | -; JLC MSL 1 | not verified (datasheet not retrievable) | not verified | no LCSC record; LCSC stock None | none verified |
| 21 | Q1 | SI1308EDL-T1-GE3 / C469327 | N-MOSFET 30 V SOT-323 = GoodDisplay Si1308EDL | ext | 19420 / 4 | 1; JLC MSL 1 | 260 °C | −55…150 | normal; LCSC stock 19420 | SI1308EDL-T1-BE3 (C3289597, stock 40) |
| 22 | R1,R2 | 0402WGF5101TCE / C25905 | 5.1 kΩ thick film 1 % 0402, 62.5 mW, ok | basic | 8473761 / 19 | -; JLC – | 260 °C (class) | −55…155 | normal; LCSC stock 5093900 | same value in UNI-ROYAL CQ02WGF/TC0225 series (see LCSC list) |
| 23 | R3 | RT0402BRD07383RL / C852748 | 383 Ω thin film 0.1 % 0402 ok | ext | 47869 / 10 | 1; JLC MSL 1 | 260 °C (class) | −55…155 | normal; LCSC stock 47850 | none in stock found (LCSC list all 0) |
| 24 | R4 | RT0402BRD07120RL / C852502 | 120 Ω thin film 0.1 % 0402 ok | ext | 33971 / 10 | 1; JLC MSL 1 | 260 °C (class) | −55…155 | normal; LCSC stock 28700 | Yageo RT0402BRE07120RL (C853003) |
| 25 | R6,R7,R8,R37 | 0402WGF1002TCE / C25744 | 10 kΩ thick film 1 % 0402, 62.5 mW, ok | basic | 36683108 / 23 | -; JLC – | 260 °C (class) | −55…155 | normal; LCSC stock 13739100 | same value in UNI-ROYAL CQ02WGF/TC0225 series (see LCSC list) |
| 26 | R9,R51,R52 | 0402WGF3300TCE / C25104 | 330 Ω thick film 1 % 0402, 62.5 mW, ok | basic | 2051745 / 16 | -; JLC – | 260 °C (class) | −55…155 | normal; LCSC stock 1065100 | same value in UNI-ROYAL CQ02WGF/TC0225 series (see LCSC list) |
| 27 | R10,R11,R29,R30,R43,R47 | 0402WGF1000TCE / C25076 | 100 Ω thick film 1 % 0402, 62.5 mW, ok | basic | 7684181 / 27 | -; JLC – | 260 °C (class) | −55…155 | normal; LCSC stock 2730800 | same value in UNI-ROYAL CQ02WGF/TC0225 series (see LCSC list) |
| 28 | R12,R13 | 0402WGF2201TCE / C25879 | 2.2 kΩ thick film 1 % 0402, 62.5 mW, ok | basic | 4764119 / 14 | -; JLC – | 260 °C (class) | −55…155 | normal; LCSC stock 2956500 | same value in UNI-ROYAL CQ02WGF/TC0225 series (see LCSC list) |
| 29 | R14 | 0402WGF470KTCE / C25121 | 4.7 Ω thick film 1 % 0402, 62.5 mW, ok | ext | 137824 / 12 | -; JLC – | 260 °C (class) | −55…155 | normal; LCSC stock 96800 | same value in UNI-ROYAL CQ02WGF/TC0225 series (see LCSC list) |
| 30 | R15,R20,R21,R25,R26,R27 | 0402WGF1003TCE / C25741 | 100 kΩ thick film 1 % 0402, 62.5 mW, ok | basic | 14735666 / 24 | -; JLC – | 260 °C (class) | −55…155 | normal; LCSC stock 6151100 | same value in UNI-ROYAL CQ02WGF/TC0225 series (see LCSC list) |
| 31 | R18 | RC0603FR-071ML / C105578 | 1 MΩ 1 % 0603 ok (GoodDisplay R1 1M) | ext | 2991204 / 12 | 1; JLC MSL 1 | 260 °C (class) | −55…155 | normal; LCSC stock 2823800 | Vishay CRCW06031M00FKEA (C844922) |
| 32 | R19 | CRCW08052R20FKEAHP / C2078808 | 2.2 Ω 1 % 0805 0.5 W ok (GoodDisplay R2 2.2 Ω ≥0.05 W) | ext | 12573 / 6 | 1; JLC MSL 1 | 260 °C | −55…155 | normal; LCSC stock 10450 | any 2.2 Ω 1 % 0805, e.g. ROHM SDR10EZPF2R20 (C20109495), unverified |
| 33 | R22 | 0402WGF4701TCE / C25900 | 4.7 kΩ thick film 1 % 0402, 62.5 mW, ok | basic | 13321357 / 12 | -; JLC – | 260 °C (class) | −55…155 | normal; LCSC stock 4804600 | same value in UNI-ROYAL CQ02WGF/TC0225 series (see LCSC list) |
| 34 | R28,R32 | 0402WGF3303TCE / C25778 | 330 kΩ thick film 1 % 0402, 62.5 mW, ok | ext | 505047 / 14 | -; JLC – | 260 °C (class) | −55…155 | normal; LCSC stock 271000 | same value in UNI-ROYAL CQ02WGF/TC0225 series (see LCSC list) |
| 35 | R33 | 0402WGF1004TCE / C26083 | 1 MΩ thick film 1 % 0402, 62.5 mW, ok | basic | 3549059 / 17 | -; JLC – | 260 °C (class) | −55…155 | normal; LCSC stock 1269400 | same value in UNI-ROYAL CQ02WGF/TC0225 series (see LCSC list) |
| 36 | R34,R44 | RT0402BRD07196KL / C852585 | 196 kΩ thin film 0.1 % 0402 ok | ext | 13610 / 12 | 1; JLC MSL 1 | 260 °C (class) | −55…155 | normal; LCSC stock 13600 | none in stock found |
| 37 | R35 | RT0402BRD07150KL / C852538 | 150 kΩ thin film 0.1 % 0402 ok | ext | 47917 / 10 | 1; JLC MSL 1 | 260 °C (class) | −55…155 | normal; LCSC stock 42120 | Yageo RT0402BRE07150KL (C853042) |
| 38 | R36 | 0402WGF4302TCE / C8329 | 43 kΩ thick film 1 % 0402, 62.5 mW, ok | ext | 620834 / 14 | -; JLC – | 260 °C (class) | −55…155 | normal; LCSC stock 564100 | same value in UNI-ROYAL CQ02WGF/TC0225 series (see LCSC list) |
| 39 | R38 | RT0402BRD0726K1L / C728557 | 26.1 kΩ thin film 0.1 % 0402 ok | ext | 5996 / 10 | 1; JLC MSL 1 | 260 °C (class) | −55…155 | normal; LCSC stock 5700 | Yageo AT0402BRD0726K1L (C850915) |
| 40 | R39 | RT0402BRD0710KL / C190095 | 10 kΩ thin film 0.1 % 0402 ok | ext | 1599821 / 14 | 1; JLC MSL 1 | 260 °C (class) | −55…155 | normal; LCSC stock 878850 | Vishay TNPW040210K0BEED (C844452) |
| 41 | R40 | 0402WGF4702TCE / C25792 | 47 kΩ thick film 1 % 0402, 62.5 mW, ok | basic | 3680553 / 14 | -; JLC – | 260 °C (class) | −55…155 | normal; LCSC stock 1618100 | same value in UNI-ROYAL CQ02WGF/TC0225 series (see LCSC list) |
| 42 | R41 | 0402WGF3302TCE / C25779 | 33 kΩ thick film 1 % 0402, 62.5 mW, ok | basic | 1498643 / 12 | -; JLC – | 260 °C (class) | −55…155 | normal; LCSC stock 849200 | same value in UNI-ROYAL CQ02WGF/TC0225 series (see LCSC list) |
| 43 | R42 | 0402WGF1651TCE / C25869 | 1.65 kΩ thick film 1 % 0402, 62.5 mW, ok | ext | 1054 / 12 | -; JLC – | 260 °C (class) | −55…155 | normal; LCSC stock 1000 | same value in UNI-ROYAL CQ02WGF/TC0225 series (see LCSC list) |
| 44 | R45,R46 | CRCW08051R00FKEAHP / C313850 | 1 Ω 1 % 0805 0.5 W ok | ext | 4154 / 6 | 1; JLC MSL 1 | 260 °C | −55…155 | normal; LCSC stock 4150 | Panasonic ERJ-HP6F1R00V (C4271856, stock 110), unverified |
| 45 | R53 | 0402WGF7500TCE / C25132 | 750 Ω thick film 1 % 0402, 62.5 mW, ok | ext | 843807 / 12 | -; JLC – | 260 °C (class) | −55…155 | normal; LCSC stock 787000 | same value in UNI-ROYAL CQ02WGF/TC0225 series (see LCSC list) |
| 46 | SW1,SW2 | SKRTLBE010 / C127481 | side push, terminals 1-3 common, 2 switched; land and no-copper area match Alps | ext | 192 / 5 | -; JLC – | 260 °C at surface, ≤2 reflows | −40…90 | normal; LCSC stock 0 | none verified |
| 47 | U1 | TPD2E2U06QDCKRQ1 / C915089 | 2-ch ESD 5.5 V SC-70 | ext | 1627 / 2 | L2 260 °C 1 yr (TI); JLC – | 260 °C | −40…125 | normal; LCSC stock 1287 | TPD2E2U06DCKR (C1855726, 145, min buy 76) |
| 48 | U2 | TPS62932DRLR / C3032935 | 2 A sync buck SOT-583 | ext | 11418 / 2 | L1 (TI); JLC MSL 1 | 260 °C | Tj −40…150 | normal; LCSC stock 11418 | TPS62933DRLR (C3200405), pin/function check needed |
| 49 | U3 | SGM2210-3.3XN5G/TR / C5151474 | LDO 3.3 V 300 mA SOT-23-5, pinout matches; COUT 1-22 uF met | ext | 5170 / 2 | 1; JLC MSL 1 | 260 °C | Tj −40…125 | normal; LCSC stock 60 | SGM2211-3.3 (C3294707), unverified |
| 50 | U4 | ESP32-C6-WROOM-1-N8 / C5366877 | 8 MB flash needed by partitions.csv | ext | 2787 / 2 | 3 (168 h); JLC MSL 3 | 235-250 °C, 1 reflow | −40…85 | normal; LCSC stock 0 | ESP32-C6-WROOM-1-N16 (C5445014, stock 0); N4 too small |
| 51 | U5 | SHT45-AD1B-R2 / C5221601 | ±1 %RH, ±0.1 °C, 0x44; no centre pad per Sensirion | ext | 3792 / 2 | 1; JLC MSL 1 | 260 °C (class) | −40…125 | no LCSC record; LCSC stock None | SHT45-AD1B-R3 (C6705435, stock 0); SHT40-AD1B-R3 (C2848306) lower accuracy |
| 52 | U6 | SCD41-D-R1 / C3659362 | CO2, single shot needed (scd41.cpp:164) | ext | 186 / 2 | 1 (v1.7); JLC: 3; JLC MSL 3 | 245 °C ≤30 s, 1 reflow, must | −10…60; storage ≤70 | no LCSC record; LCSC stock None | SCD41-D-R2 (C3659294, stock 3); SCD40 not usable |
| 53 | U7 | SGP41-D-R4 / C3659325 | VOC/NOx DFN-6 | ext | 1326 / 2 | 1; JLC MSL 1 | 245 °C ≤30 s | −10…50 rec., −20…55 abs. | no LCSC record; LCSC stock None | none |
| 54 | U8 | BMP581 / C5362283 | pressure LGA-10 2x2 | ext | 25424 / 2 | 1; JLC MSL 1 | 260 °C, ≤3 reflows | −40…85 | normal; LCSC stock 24962 | BMP580 (C22391138) suggested, unverified |
| 55 | U11 | ICS-43434 / C5656610 | I2S mic, bottom port | ext | 3150 / 2 | 1; JLC MSL 1 | 260 °C | −40…85 | normal; LCSC stock 3150 | none |
| 56 | U12 | VEML6031X00 / C3678616 | ALS | ext | 3116 / 2 | 2a (4 weeks); JLC: 3; JLC MSL 3 | 260 °C | −40…110 | normal; LCSC stock 3116 | VEML6031X00-GS15 (C17259818, stock 0) |
| 57 | U13,U14 | TPS25200DRVR / C128401 | load switch WSON-6 | ext | 9853 / 4 | L2 260 °C 1 yr (TI); JLC – | 260 °C | Tj −40…125 | normal; LCSC stock 8788 | none verified |
| 58 | U15 | TPS259474LRPWR / C2864845 | eFuse, latch-off L variant | ext | 7131 / 2 | L2 260 °C 1 yr (TI); JLC – | 260 °C | Tj −40…125 | normal; LCSC stock 6239 | none (TPS259474A is auto-retry) |
| 59 | U16 | TLV803EA30DBZR / C5218924 | supervisor 3.08 V, 200 ms, open drain | ext | 11348 / 2 | L1 (TI); JLC MSL 1 | 260 °C | −40…125 | normal; LCSC stock 9474 | TLV803EC30DBZR (C2877924, 10 ms delay) |

Totals: 19 basic and 39 extended lines. No line is pre-order and none has stock below its need. JLCPCB lists every line as
SMT, with no hand-solder fee. JLCPCB itself flags U6, U8 and U11 for X-ray, and the remark adds U7.

## 4. Datasheet findings: matches, gaps and rejected options

**Matches:**

- **GoodDisplay p. 29 reference (requirements in its parts table):**

  | Part | Reference requires | Board |
  |---|---|---|
  | Capacitors | X5R/X7R ≥25 V, 0603/0805 | C17–C24, C27, C28 1 µF/50 V X5R 0603; C26 4.7 µF/50 V (ref. C3 4.7 µF/25 V); C25 4.7 µF/25 V (ref. C4) |
  | R1 | 1 MΩ | R18 1 MΩ 1 % 0603 |
  | R2 | 2.2 Ω, 1 %, ≥0.05 W | R19 2.2 Ω 1 % 0805, 0.5 W |
  | D1–D3 | ≥30 V, ≥0.5 A, VF ≤430 mV | MBR0530 |
  | Q1 | Si1308EDL | SI1308EDL-T1-GE3 |
  | L1 | 47 µH, Io 500 mA | SWPA4030S470MT: 47 µH, 0.72 A rated, Isat 0.95 A |

- **SGP41 v1.0:** the Fig. 6 supply filter matches: 4.7 Ω (R14) with 1 µF on VDD, 1 µF on VDDH, both from one supply
  (+3V3_SENS), as p. 7 requires. MSL 1 (§2.6, p. 8).
  Operating −10…50 °C recommended, −20…55 °C absolute (pp. 6–7). VDD and VDDH maximum 3.6 V against 3.3 V supplies.
  §5.3 (p. 19) recommends a 125–150 µm stencil. The board uses 0.10 mm with U7 apertures of 0.605 × 0.455 mm on
  0.55 × 0.40 mm pads (`hardware/pads.txt`), which gives the same paste volume as 0.125 mm on the pad. That meets the
  recommendation in substance, so I did not count it as a finding. The EP is soldered (1.197 × 1.647 mm aperture on
  1.25 × 1.70 mm), as p. 7 recommends for mechanical stability.
- **SCD41:** v1.7 MSL 1. Single shot (firmware `scd41.cpp` line 164) is supported by SCD41 but not SCD40 (§3.11), so SCD40
  is rejected as an alternative. Peak supply 175/205 mA fits SGM2210's 300 mA.
- **SHT45-AD1B-R2:** address 0x44, 2,500-piece reel (SHT4x v7.3 Table 12, p. 22). MSL 1 (p. 15). No centre pad (p. 16).
- **BMP581:** BST-BMP581-DS004-13. MSL 1, 260 °C, up to 3 reflows (p. 71).
- **ICS-43434:** DS-000069 Rev 1.2. 260 °C (p. 9). Handling rules p. 18 (see C2). Sound hole at least 0.5 mm (p. 17); the
  board has a 0.5 mm NPTH (`ORDER.md` line 40).
- **VEML6031X00:** Vishay doc 80007 Rev 1.4. MSL 2a, 260 °C, −40…110 °C (pp. 1, 14). `ORDER.md` item 5 matches.
- **ESP32-C6-WROOM-1-N8:** 8 MB flash is needed. `partitions.csv` places ota_1 at 0x400000 + 0x3E0000 and coredump at
  0x7E0000 + 0x20000, and `sdkconfig.defaults` line 7 sets 8 MB. N4 is rejected; N16 (C5445014) has 0 stock. MSL 3,
  168 h floor life; JLCPCB's record agrees.
- **TI parts:** TPS259474LRPWR is Active, Level-2-260C-1 YEAR, latch-off "L" variant. TPS259474A is auto-retry and rejected
  as an alternative. TPS25200DRVR, TPD2E2U06QDCKRQ1, TPS62932DRLR and TLV803EA30DBZR (3.08 V, Level-1) are Active in the TI
  addenda.
- **SGM2210-3.3:** pinout 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT matches the nets. VIN 2.5–20 V; output ±1 %; COUT 1–22 µF
  effective. +3V3_SENS carries about 11 µF nominal, which is within range. θJA 170 °C/W.
- **Alps SKRTLBE010:** circuit diagram has terminals 1 and 3 common and 2 switched. Board: both pads "1" on GND and pad 2 on
  /RESET. Land matches the recommended pattern: outer signal pads at ±1.225 mm, centre 0.6 mm, shell pads 1.3 × 0.9 mm at
  ±1.85 mm, 1.95 mm row pitch. The "prohibited area of copper tracks" is covered by a footprint keepout on F.Cu and B.Cu, and
  no track, via or fill lies in it (`scratch/scripts/swzone.py`).
- **HRO TYPE-C-31-M-12:** 5 A, 20 V; −30…+80 °C; reflow 260 °C for 10 s. Recommended land matches the supplier record.
- **Kinghelm FPC:** 50 V, 0.5 A, 0.3 mm FPC, −40…85 °C. Drawing note forbids closing the lock without an FPC, which supports
  "leave J5 lock as delivered". The 20 mating cycles are ample for an owner-fitted panel.
- **Everlight LED:** pin map (cathodes B, R, G on 1–3, anodes on 4–6) matches the nets and JLCPCB's symbol. LCSC's suggested
  19-337C/RSBHGHC parts use a different colour order and are rejected.
- **Coilcraft XAL4020-222:** 5.5 A, Isat 5.6 A, 35 mΩ. Buck ripple about 0.42 A at 1.2 MHz, well inside.
- **Vishay CRCW…HP:** 0.5 W in 0805, pulse-proof. R45/R46 (VBUS snubber) and R19 are within rating.
- **TDK C2012X7R1H475KT0A0S:** TDK MLCC catalog (May 2025), p. 2, explains that delivery codes differ from catalog codes in
  the last 5 characters. The matching catalog part is C2012X7R1H475K125AC: 4.7 µF, 50 V, X7R, ±10 %, 0805, 1.25 mm.

**Gaps:**

- Everlight 19-337/R6GHBHC-A01/2T datasheet: the official URL returns 404, so MSL and reflow are unverified. JLCPCB's record
  is blank.
- Sunlord SWPA4030S470MT: no maker datasheet was retrievable (LCSC returned HTML). Values come from the JLCPCB record only.
- Kinghelm FPC: no reflow limit is stated in the LCSC copy of its drawing.
- No maker sheets were opened for the Samsung, UNI-ROYAL, Yageo and FH passives.

**Rejected options:** SCD40 (no single shot); ESP32-C6-WROOM-1-N4 (flash too small); TPS259474A (auto-retry);
19-337C LEDs (pinout); TLV803EA29 (2.93 V threshold, below the ESP32-C6's 3.0 V minimum).

## 5. What I checked and found right

- **BOM, CPL and parts list:** all 58 BOM lines carry an LCSC number. BOM, CPL and `parts.csv` agree on all 117 references;
  J6 is absent as intended and there are no DNP conflicts. Every MPN matches the `parts.csv` value, tolerance, voltage,
  dielectric and package.
- **Footprints against JLCPCB's records:** checked every line with `scratch/scripts/orient.py`.
  - The pin-1 to rotation offset is 0° except for D6 (+90°), Q1 (+180°), U1 (+180°), U2 (+270°), U3 (+270°), U11 (+270°) and
    U16 (+90°).
  - For every part, the CPL rotation equals the board rotation plus that offset, so polarity and rotation are consistent.
  - The remark's orientation notes are right: U1's single pin points towards J1, and U3's 3-pin side faces the top edge.
- **Stencil:** 0.10 mm. Minimum area ratio 0.78 (U8) against IPC-7525's 0.66. At 0.12 mm U8 would fall to 0.65, so 0.10 mm
  is the right choice.
- **Order settings:**
  - Substitutions "none" and placement confirmation without automatic approval keep control of every part and rotation.
  - Production-file confirmation is on. ENIG gives a flat finish for 0.5 mm pitch LGA, DFN and FPC parts.
  - 1.6 mm FR-4 is within Standard PCBA limits.
  - The serial-number mark (number only, position given) needs a solid 2 × 10 mm silkscreen box. One is on B.SilkS at
    (108.2, 63)–(118.2, 65) mm in `hardware/climasense.kicad_pcb`.
- **Remarks against maker rules:** one reflow pass (SCD4x, ESP32-C6); no washing (SCD4x, SGP41, ICS-43434); no air on U6 or
  U11; no baking of U6/U7 (MSL 1, storage ≤70 °C); U12 dried at ≤45 °C (Vishay 40 °C, +5 °C allowed); X-ray of U6, U7, U8 and
  U11. All are consistent with the maker documents.
- **Temperature:** the lowest-rated parts are the SGP41 (50 °C recommended) and the SCD41 (60 °C). Both have 20–30 K margin
  over an indoor room at up to 30 °C. All other parts are rated to 80 °C or more.

## 6. What I could not check

- JLCPCB's actual oven profile and peak measuring point (B1, B2), its rail width for a 34 mm board (B3), its bake method and
  temperature, and the SCD41 reel date code (C1).
- Self-heating near U7 and U6. There is no board, no thermal data, and the bench has only a multimeter. **Suggested check:**
  after 1 h with Wi-Fi active, compare U5's reading with a room thermometer. More than 15 K above room means the SGP41
  margin is used up, so improve venting before unattended use.
- Data sources that were unavailable: the Everlight LED datasheet (404); the Sunlord inductor datasheet; the TDK product page
  (403); LCSC keyword search (403); LCSC records for L2, U5, U6 and U7 (empty).
- Maker datasheets for the generic passives; maker lifecycle status for passives (only LCSC "normal" is known); and the
  Kinghelm FPC reflow limit.
- Equivalence of LCSC-suggested alternatives marked "unverified".

Scratch files: `scratch/dl/` (downloads, one folder each), `scratch/text/`, `scratch/img/`, and `scratch/scripts/`
(`orient.py`, `swzone.py`, `mktable.py`, `table.py`, `cpara.py`, `attrs.py`), plus `scratch/bomtable.md`.
