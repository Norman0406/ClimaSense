# Blind review d59eb522: parts and BOM

Reviewer area: every BOM line (part number against value, rating and package; stock; lifecycle; temperature; reflow and MSL; alternatives) and the order settings. Candidate: ClimaSense 2.0, 2 assembled prototypes out of 5 boards at JLCPCB, Standard PCBA, top side only.

Date of all supplier queries: 2026-12-25.

## 0. Inherited hints, inputs and method

**Inherited hints.** No engineering hints or earlier conclusions reached me. The session loaded the repository's `CLAUDE.md`/`AGENTS.md`, which hold process rules only (blind-review isolation, allowed downloads) and no engineering facts. The message that relayed the assignment named the brief and nothing else. I did not open any parent or sibling directory, history or project notes. `CONTEXT.md` is the only description of intent I used.

**Inputs used.** `fab/climasense-2.0-bom.csv`, `fab/climasense-2.0-cpl.csv`, `hardware/parts.csv`, `hardware/nets.csv`, `hardware/pads.txt`, `hardware/climasense.kicad_sch` (property lines only), `order/ORDER.md`, `order/climasense-2.0-order-notes.pdf`, `mechanical/GDEY0213B74-specification-2021-03-17.pdf`, `firmware/components/display/src/ssd1680.cpp`, `firmware/partitions.csv`, `firmware/sdkconfig.defaults` and `supplier-footprints/*.json`. The supplier records are JLCEDA/EasyEDA official library data (https://lceda.cn/, https://easyeda.com).

**Primary sources fetched.** Part data came from the JLCPCB parts API (`selectSmtComponentList`) and the LCSC product-detail API, one request per part number. The maker datasheets are listed in §8. Downloads are in `scratch/dl/<name>/`, scripts in `scratch/tools/`, and the per-line extract in `scratch/summary.psv`.

**Missing inputs.**
- Samsung DC-bias curves were not obtained, so effective capacitances are estimates only.
- No Everlight datasheet for `19-337/R6GHBHC-A01/2T`: the maker URL in the LCSC record returns 404 and no JLC copy is linked.
- The TDK product center and the InvenSense site refused scripted requests, so I used the LCSC copy of DS-000069.
- Sensirion's "Handling Instructions" documents for SHT4x and SCD4x were not fetched.
- The Kinghelm, HRO and Sunlord PDFs are image-only and give no text for MSL or reflow.
- No measurements exist: no board of this revision has been built.

## 1. Intended operation in this area

- Permanent USB power indoors. The first power-up is supervised on the bench, and unattended use starts only after a later release.
- Supply chain: VBUS → U15 eFuse TPS259474L → +5V.
  - +5V → U2 TPS62932 buck → +3V3. Feedback 470 Ω / 150 Ω gives 0.8 V × 4.133 = 3.307 V nominal.
  - +5V → U3 SGM2210-3.3 → +3V3_SENS (sensors).
  - +5V → U13 TPS25200 → RADAR_5V, and +3V3 → U14 → RADAR_3V3.
  - +3V3 → F1 PTC → L2/Q1/D2–D4: the e-paper booster of the SSD1680 in the panel.
- The e-paper driver makes VGH +20 V, VGL −20 V, VSH1 +15 V and VSL −15 V only while a refresh runs (about 3 s full, 0.42 s partial; panel spec p.10).
- The firmware never sends command 0x03, so VGH stays at its power-on value of 20 V (panel spec p.14) unless the panel's OTP waveform loads another value.
- Process: one convection reflow of the top side with no-clean paste and no wash. J6 stays empty. The owner fits the panel and the radar.

## 2. Findings

### A1. C27 is a 16 V capacitor on the 20 V gate rail EPD_VGH, against the panel maker's ≥25 V requirement

- **Anchor.**
  - C27, pads 1/2 = `/EPD_VGH` / GND: `hardware/pads.txt:75-77`, `hardware/nets.csv:145`.
  - BOM `fab/climasense-2.0-bom.csv:9` (`CL10A105KO8NNNC`, C1592).
  - `hardware/parts.csv:26` (value "1uF/16V").
  - Schematic `hardware/climasense.kicad_sch:21996`.
  - The part sits in parallel with C22 (1 µF/50 V) on J5 pin 21 (VGH).
- **Source.**
  - GDEY0213B74 specification 2021-03-17, §12 reference circuit, p.29: "C1–C12: 0603/0805; X5R/X7R; Voltage Rating ≥25V". This is in the table "Requirements for spare part", so it is a requirement, not an example value.
  - Command 0x03, p.14: VGH POR value A[4:0] = 00h = 20 V.
  - `firmware/components/display/src/ssd1680.cpp:11-25` and `:51-89` define and send no 0x03 command.
  - LCSC/JLC records for C1592: 16 V X5R ±10 % 0603. Samsung code "O" = 16 V.
- **Calculation.** 20 V / 16 V = 125 % of rated voltage at the POR setting. Every other capacitor on the EPD rails is rated 25 V or 50 V. C27 is also the only VGH/VGL capacitor that differs from its counterpart: C28 on VGL is 1 µF/50 V.
- **What triggers it, and evidence against.**
  - Every panel refresh applies about 20 V across C27, from the first bench refresh onwards.
  - Against: VGH is present only during refreshes (seconds per update), so the stress duty is low and an immediate failure is unlikely. The OTP waveform might set a lower VGH, but I could not verify that.
  - Neither point removes the breach of the rating or of the maker's requirement.
- **Consequence and bounds.**
  - This is a lifetime and dielectric-wear risk on both units. At 20 V the 16 V part also gives little effective capacitance.
  - If C27 degrades to a short, VGH collapses and refreshes fail (loss of the display function, contained to one unit). The current path from +3V3 is F1 → L2 → D2 → short.
  - F1 bounds the energy: MF-FSMF010X, Ihold 0.10 A, Itrip 0.30 A, ≤1 s at 0.5 A, tripped dissipation 0.5 W typical (Bourns MF-FSMF Rev. I, rating table and derating chart).
  - So the power available to a fault is limited to roughly 1 W or less, and less once F1 trips. I found no evidence that this becomes a hazard beyond damage to C27 itself.
  - Exposure during the bench phase is supervised.
- **Can a test catch it in time?** No. A multimeter on TP18 (EPD_VGH) during a refresh would show the about +20 V stress, which confirms the condition, but it cannot show latent dielectric wear. The correction costs nothing, so make it before the order.
- **Priority: A** (part rating passed; departure from the maker's stated requirement).
- **Smallest correction.** Change C27 to `CL10A105KB8NNNC` / **C15849**: 1 µF, 50 V, X5R, 0603, a Basic part already used for C17–C24 and C28 (JLC stock 11.95 M).
  - The value and footprint stay the same, and the recommended capacitance is kept.
  - It also removes one Extended-part line.
  - Update the schematic value to "1uF/50V" and regenerate the BOM and parts list.

### B1. The reflow window is 235–245 °C with no margin at either end; JLCPCB's Standard setting is 240 ± 5 °C

- **Anchor.** U4 ESP32-C6-WROOM-1-N8 (BOM line 50), U6 SCD41 (line 52), U7 SGP41 (line 53). The order notes PDF, page 2, item 2.1, and `order/ORDER.md:28`.
- **Sources.**
  - **Espressif ESP32-C6-WROOM-1/1U datasheet v1.4, §12.3, Fig. 12-1, p.46.** Peak 235–250 °C, 60–90 s above 217 °C, single reflow. This is the recommended profile.
  - **Sensirion SCD4x datasheet v1.5 (July 2023), §4.5 and Table 39, p.24.**
    - Peak 245 °C for at most 30 s.
    - Below 60 s above 220 °C.
    - Ramp-up below 3 °C/s, ramp-down below 4 °C/s.
    - "245 °C is not exceeded at any time in any part of the sensor", and the cap can run hotter than the pads.
    - One reflow only, no extra flux, no wash. These are limits.
  - **Sensirion SGP41 datasheet v1.0, §5.4, p.19.** Recommended TP = 245 °C for up to 30 s, TL 220 °C, tL < 150 s, ramp-down below 4 °C/s, no-clean paste, no wash.
  - **TDK ICS-43434 DS-000069 v1.2, Table 7, p.9.** The recommended Pb-free peak is 260 °C +0/−5. This is an example profile ("also compatible with the J-STD-020 profile"), so I reject it as a conflict.
  - **JLCPCB PCB Assembly Capabilities** (https://jlcpcb.com/capabilities/pcb-assembly-capabilities): reflow temperature is 240 ± 5 °C for Standard PCBA and 255 ± 5 °C, not adjustable, for Economic.
- **Assessment.**
  - The combined window is 235 °C (U4 recommended minimum) to 245 °C (U6 hard limit), so JLCPCB's Standard tolerance fills it exactly.
  - Time above liquidus also conflicts: Espressif recommends ≥60 s above 217 °C, while Sensirion allows less than 60 s above 220 °C. With ramps of about 1–2 °C/s near 217–220 °C, the two can be met only in a band of a few seconds. Espressif's figure is a recommendation and Sensirion's is a limit, so the Sensirion limit governs.
  - The order already chooses Standard PCBA, which is correct: Economic at 255 °C would exceed U6/U7 on every board. The order notes also state the U6/U7 limits and ask JLCPCB to tell the owner if they cannot meet them. That is evidence against a defect.
- **What remains.** JLCPCB's actual time above liquidus and the temperature at U6's cap are unknown, and nothing in the order asks for the profile to be shown. Both units are exposed.
- **Recovery.** Practical but costly: U6 is the most expensive line at USD 21.17 each, and the order forbids rework by JLCPCB, so the owner would have to replace it by hot air. Sensirion notes that a temporary CO2 offset after reflow recovers within 5 days (§4.5).
- **Prototype check.** After 5 days, run the SCD41 self-test (`perform_self_test`) and take a fresh-air reading, which should be about 420 ppm.
  - This detects a U6 damaged by over-temperature before any unattended release.
  - A failure means replacing U6 on that unit and asking JLCPCB for the profile used, rather than treating it as a design fault.
- **Priority: B** (process margin).
- **Smallest action.** In the "confirm production file" step that the order already enables, ask JLCPCB to confirm the Standard profile's peak and its time above 217/220 °C, ideally with a thermocouple on U6.

### B2. Moisture-sensitive parts with low bake limits; the remarks say nothing about baking

- **Anchor.** U6 (BOM line 52), U12 VEML6031X00 (line 56), U4 (line 50). Assembly remark `order/ORDER.md:28`.
- **Sources.**
  - **SCD4x datasheet v1.5, §4.4 and Table 38, p.23.**
    - MSL 3: 168 h floor life at 30 °C / 60 %RH.
    - Bake 90 °C for 48 h out of tape, or 40 °C for 23 days in tape.
    - "The maximum allowed baking temperature is 40 °C if the sensors are inside the reel."
  - **VEML6031X00 datasheet Rev. 1.4 (18-Dec-2025), p.1 and p.14.** MSL 2a, 4 weeks floor life. Taped parts are dried at 40 °C (+5 °C) for 192 h.
  - **ESP32-C6-WROOM-1 v1.4, §12.1.** MSL 3, 168 h.
  - **JLCPCB "Moisture Sensitivity Level" help page** (https://jlcpcb.com/help/article/moisture-sensitivity-level-msl-for-electronic-parts): parts past their exposure limit "are re-dried". No temperature is stated.
  - **JLCPCB assembly terms** (https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service): baking of moisture-sensitive LEDs is arranged on request.
- **Trigger.** JLCPCB's stock of these parts has exceeded its floor life and is re-dried by a generic bake, for example 125 °C or 60 °C, on tape.
- **Evidence against.** JLCPCB states that it keeps MSL parts in dry storage, and the packages are small. I have no proof that JLCPCB would bake U6 or U12 at all.
- **Consequence.** A U6 baked in tape above 40 °C is outside Sensirion's limit; I found no stated effect. The result would be loss of function or accuracy on the affected units, with no hazard. Both units are exposed.
- **Test.** The same SCD41 self-test and fresh-air check as B1. For U12, check that the lux reading is plausible.
- **Priority: B** (yield).
- **Smallest correction.** Add one sentence to the assembly remark: "If U6 (SCD41, MSL 3) or U12 (VEML6031X00, MSL 2a) exceed floor life, do not bake them in tape above 40 °C; ask us."
- U4 at MSL 3 tolerates a standard bake and needs no special remark.

### B3. U11 ICS-43434 is end-of-life, and no drop-in replacement exists

- **Anchor.** U11, BOM line 55, `hardware/parts.csv:146`.
- **Source.**
  - TDK InvenSense PCN-000772, EOL notification of 15 Jan 2026 (https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8884/PCN-000772_.pdf). ICS-43434 is listed. Last-time buy was 15 Jun 2026 and last-time ship is 15 Jan 2027. The named alternates are T5837, T5838 and T5848.
  - The LCSC record still says "normal", which is stale.
  - JLC data for the named alternates: T5838 C7230692 and T5848 C20344623 are 1.62–1.98 V parts in different packages (5- or 8-pad), so they are not drop-ins on +3V3_SENS or the 6-pad land.
- **Units exposed.** None for this order: JLC holds 3,158 and the order needs 2.
- **Effect.** Future revisions lose a required function unless the sound circuit is redesigned.
- **Priority: B** (lifetime and lifecycle).
- **Action.** Order as planned. Before any further build, buy spares or plan a new microphone with its own supply and land pattern.

### C1. TDK `C2012X7R1H475KT0A0S` (C42, C45, C46, C47) cannot be confirmed in TDK's documents

- **Anchor.** BOM line 12, `hardware/parts.csv:38,41-43`. Nets: C42/C46 form a series pair from VBUS to GND, and C45/C47 a series pair in the R45/R46 damping branch.
- **Source.**
  - LCSC/JLC C49296963 lists 4.7 µF X7R ±10 % 50 V 0805 (stock 3,995).
  - The TDK general MLCC catalogue of May 2025 (LCSC copy for C49296963, X7R tables p.35/38) lists no 0805 X7R 50 V 4.7 µF part. The highest 0805 X7R entries are 4.7 µF/35 V (`C2012X7R1V475K125AC`) and 2.2 µF/50 V. The "KT0A0S" suffix does not appear anywhere in the catalogue.
  - The TDK product center refused scripted requests.
- **Assessment.** This is missing evidence, not a proven defect. The voltage stress is only about 2.5–6 V per capacitor, so even a mislabelled lower-voltage part would be within rating. The risk is a mismatch of value or dielectric.
- **Priority: C.**
- **Check or correction.** Confirm the part number on the TDK product center by hand. Otherwise use Murata `GRM21BZ71H475KE15L` / **C437557** (4.7 µF 50 V X7R 0805, stock 138,373, Extended), whose part number appears on Murata's own system. Samsung `CL21A475KBQNNNE` / C98192 (X5R) is already in the BOM if X7R is not needed.

### C2. Packaging: JLCPCB's default is bubble wrap, and the order table selects no ESD-bag option

- **Anchor.** `order/ORDER.md:5-20` has no packaging row. The remark at `:28` and order notes PDF §2.5 ask for metallised ESD bags with no bubble foil or foam.
- **Source.**
  - JLCPCB "SMT After-Sales Customer Self-Inspection Guide" (https://jlcpcb.com/help/article/smt-after-sales-customer-self-inspection-guide): "By default, PCBA orders are packaged using bubble wrap. If ESD bag packaging was selected for your order…"
  - SHT4x datasheet v6.5, Table 1 note 8 (p.4): response and values are affected by "out-gassing tapes, adhesives, packaging materials".
- **Effect.** Transient sensor offsets (SHT45, SGP41) that are recoverable, and less ESD protection. Harmless, and contained to the shipment.
- **Priority: C.**
- **Correction.** Select the ESD-bag packaging option in the order form and keep the remark.

### C3. Consistency of design fields

- J6 has no DNP attribute (`hardware/parts.csv:56`: DNP column empty). It drops out of the BOM and CPL only because it lacks an LCSC number. Set DNP on J6 so that a later BOM export cannot pick it up.
- Value fields omit the voltage on 22 µF, 100 nF and 1 µF lines (for example `hardware/parts.csv:2-15`), while other lines carry it. Add voltages so that the value field shows a rating mismatch like A1 at a glance.
- **Priority: C.**

## 3. Datasheet findings: matches, gaps and rejected options

| Part (ref) | Requirement / bound and conditions | Design | Result | Source |
|---|---|---|---|---|
| Panel caps C17–C26, C28 | ≥25 V, X5R/X7R, 0603/0805 | 25 V (C25) or 50 V | match | GDEY spec p.29 |
| C27 | ≥25 V | 16 V | **fails (A1)** | GDEY spec p.29, p.14 |
| L2 SWPA4030S470MT | 47 µH, "refer to NR3015, Io = 500 mA" | 47 µH, 720/950 mA, 579 mΩ (JLC data) | match | GDEY p.29; JLC C54731 |
| R18 / R19 | 0603/0805, 1 %, ≥0.05 W; reference values 1 MΩ / 2.2 Ω | 1 MΩ 0603 1 % 0.1 W; 2.2 Ω 0805 1 % 0.5 W | match | GDEY p.29 |
| D2–D4 MBR0530T1G | VR ≥30 V, Io ≥500 mA, VF ≤430 mV | 30 V, 0.5 A, 430 mV at 0.5 A; reverse stress ≈20–21 V | match. Rejected alternates: C77336 (550 mV) and C18863 (450 mV) break the VF requirement | GDEY p.29; JLC data |
| Q1 Si1308EDL | VDS ≥30 V, Vth ≤1.5 V, RDS(on) ≤400 mΩ | named part: 30 V, 1.5 V, 132 mΩ at 10 V | match | GDEY p.29; JLC C469327 |
| F1 MF-FSMF010X-2 | Vmax 15 V; Ihold 0.10 A at 23 °C, 0.08 A at 40 °C, 0.07 A at 50 °C; R 0.9–6 Ω | 3.3 V; panel 3.5 mA typical (spec p.10); drop ≤21 mV | match, wide margin | Bourns MF-FSMF Rev. I |
| U3 SGM2210-3.3 | pins 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT; VIN 2.5–20 V (abs max 22 V); 300 mA; ILIMIT ≥550 mA; COUT effective 1–22 µF; CIN ≥1 µF | netlist identical; +5 V in; load = SCD41 peak 205 mA max (SCD4x Table 4) plus less than 20 mA; COUT nominal 11.0 µF | match | SGM2210 Rev. A.1, pin configuration, abs max, EC table |
| U16 TLV803EA30DBZR | open-drain, 200 ms (A), VIT− 3.0 V ±2 %, hysteresis ≤1.5 %; DBZ without suffix: 1 GND, 2 RESET, 3 VDD | netlist identical; release ≤3.106 V vs +3V3 minimum 3.252 V (FB 788 mV minimum, 0.1 % resistors) | match, ≈150 mV margin | TLV803E SLVSES2J §5, §6, §7.5; TPS62932 SLUSEA4D §7.5 |
| U2 TPS62932DRLR | VFB 788–812 mV (0–85 °C); RT = GND → 1.2 MHz | 3.25–3.36 V out; RT = GND | match | SLUSEA4D §7.5 |
| U7 SGP41 | VDD needs an RC; die pad soldering recommended; VDD ≤3.6 V | R14 4.7 Ω + C11 1 µF; EP to GND; +3V3_SENS | match | SGP41 v1.0 §2.4, §2.5 |
| U5 SHT45 | do not solder the die pad; MSL 1 | footprint `..._NoCentralPad` | match | SHT4x v6.5 §5.1, §5.3 |
| SW1/SW2 SKRTLBE010 | "Guide bosses: Without"; switch surface ≤260 °C; at most 2 reflows; no washing; −40…+90 °C; supply status "Standard" | footprint has no holes; 1 reflow; no wash | match. Rejected alternate: SKRTLAE010 C110293 (different boss variant, not a drop-in) | Alps SKRTLBE010 product page |
| J5 KH-FPC0.5-H2.0SMT-24P-QCHF | 24 pins, 0.5 mm pitch; JLC data "Double-Sided Contacts, Top and Bottom Entry", hinged lid | 24 pins, 0.5 mm | match (contact side not critical) | GDEY p.29; JLC C3249999 |
| J1 TYPE-C-31-M-12 | 20 V 5 A, −30…+80 °C | VBUS ≤ OVLO | match | JLC C165948 |
| U4 ESP32-C6-WROOM-1-N8 | 8 MB flash, −40…85 °C, MSL 3 | firmware needs 8 MB (`firmware/sdkconfig.defaults:7`, `partitions.csv` to 0x800000) | match. Rejected alternate: N4 C6034714 (4 MB) | Espressif v1.4 |
| U11 ICS-43434 | recommended peak 260 +0/−5 °C (example); do not blow or vacuum into the port | 235–245 °C limit from U6; remark covers port | example rejected as a requirement; port handling matches | DS-000069 v1.2 Table 7 p.9, p.18 |
| U8 BMP581 | MSL 1; up to 3 reflows tested; solder ≥25 µm after reflow | 1 reflow; order notes ask for ≥25 µm | match | BMP581 DS rev. 1.13 §8.4 |
| TI U1/U2/U13–U15 | MSL / peak: TPS62932DRLR L1-260C; TPS25200DRVR L2-260C-1yr; TPS259474LRPWR L2-260C-1yr; TPD2E2U06QDCKRQ1 L2-260C-1yr; all Active | peak ≤245 °C | match | TI package addenda: SLUSEA4D, SLVSCJ0F, SLVSFC9C, SLLSEJ9E |
| U16 MSL | DBZ row of TLV803EA30DBZR has an empty MSL field; sibling DBZ rows read L1-260C-UNLIM | — | gap (minor) | SLVSES2J addendum |
| Samsung / Uniroyal / Yageo / RESI / Vishay passives | value, tolerance, voltage, dielectric, size decoded from the part number and confirmed against LCSC/JLC attributes | all lines | match (apart from A1 and C1) | JLC/LCSC records |

## 4. Stock, class and lifecycle per line (JLCPCB, 2026-12-25)

"Needed" is 2 × quantity per board plus JLC's attrition count (API field `lossNumber`). Every line is in stock at JLCPCB and none is a pre-order. Four lines are not sold on LCSC and are held by JLCPCB only: L2, U5, U6, U7.

| BOM line | Designators | MPN | LCSC | JLC class | JLC stock | Needed | LCSC stock | LCSC lifecycle |
|---|---|---|---|---|---|---|---|---|
| 2 | C1, C2, C5, C35 | CL21A226MAQNNNE | C45783 | Basic | 3,844,608 | 12 | 140 | normal |
| 3 | C3 | CL10A106MA8NRNC | C96446 | Basic | 4,268,129 | 10 | 169,740 | normal |
| 4 | C4, C9, C26, C44 | CL21A475KBQNNNE | C98192 | Extended | 242,251 | 14 | 39,130 | normal |
| 5 | C6, C8, C10, C13, C14, C30, C31, C32, C38, C49 | CL05B104KO5NNNC | C1525 | Basic | 41,414,587 | 35 | 10,059,600 | normal |
| 6 | C7, C11, C12, C40, C41 | CL05A105KA5NQNC | C52923 | Basic | 11,670,762 | 22 | 2,839,200 | normal |
| 7 | C17–C24, C28 | CL10A105KB8NNNC | C15849 | Basic | 11,954,078 | 28 | 775,200 | normal |
| 8 | C25 | CL21A475KAQNNNE | C1779 | Basic | 1,484,097 | 12 | 2,020 | normal |
| 9 | C27 | CL10A105KO8NNNC | C1592 | Extended | 5,855,859 | 12 | 5,428,950 | normal (see A1) |
| 10 | C34, C37 | CL05B104KB54PNC | C307331 | Basic | 20,026,596 | 16 | 981,900 | normal |
| 11 | C39, C43, C48 | CL05B103KB5NNNC | C15195 | Basic | 4,013,985 | 21 | 247,700 | normal |
| 12 | C42, C45, C46, C47 | C2012X7R1H475KT0A0S | C49296963 | Extended | 3,995 | 8 | 3,995 | normal (see C1) |
| 13 | C50 | 0402B102K500NT | C1523 | Basic | 4,126,066 | 17 | 1,291,300 | normal |
| 14 | D1 | 19-337/R6GHBHC-A01/2T | C264519 | Extended | 8,341 | 6 | 5,010 | normal |
| 15 | D2–D5 | MBR0530T1G | C82046 | Extended | 123,702 | 10 | 120,150 | normal |
| 16 | D6 | PMEG3020EP,115 | C513108 | Extended | 29,391 | 2 | 29,390 | normal |
| 17 | F1 | MF-FSMF010X-2 | C210355 | Extended | 13,909 | 6 | 13,900 | normal |
| 18 | J1 | TYPE-C-31-M-12 | C165948 | Extended | 184,823 | 2 | 167,235 | normal |
| 19 | J5 | KH-FPC0.5-H2.0SMT-24P-QCHF | C3249999 | Extended | 946 | 2 | 945 | normal |
| 20 | L1 | XAL4020-222MEC | C3151182 | Extended | 8,708 | 2 | 8,708 | normal |
| 21 | L2 | SWPA4030S470MT | C54731 | Extended | 16,818 | 6 | not listed | not listed |
| 22 | Q1 | SI1308EDL-T1-GE3 | C469327 | Extended | 19,418 | 4 | 19,415 | normal |
| 23 | R1, R2 | 0402WGF5101TCE | C25905 | Basic | 8,447,679 | 19 | 5,125,700 | normal |
| 24 | R3 | PTFR0402B470RP9 | C478872 | Extended | 46,061 | 4 | 46,060 | normal |
| 25 | R4 | PTFR0402B150RP9 | C2693064 | Extended | 4,215 | 4 | 1,620 | normal |
| 26 | R6, R7, R8, R37 | 0402WGF1002TCE | C25744 | Basic | 36,587,822 | 23 | 14,111,800 | normal |
| 27 | R9, R51, R52, R53 | 0402WGF3300TCE | C25104 | Basic | 2,010,796 | 18 | 1,052,200 | normal |
| 28 | R10, R11, R29, R30, R43, R47 | 0402WGF1000TCE | C25076 | Basic | 7,642,670 | 27 | 2,762,300 | normal |
| 29 | R12, R13 | 0402WGF2201TCE | C25879 | Basic | 4,702,609 | 14 | 2,932,500 | normal |
| 30 | R14 | 0402WGF470KTCE (4.7 Ω) | C25121 | Extended | 137,854 | 12 | 98,600 | normal |
| 31 | R15, R20, R21, R25, R26, R27 | 0402WGF1003TCE | C25741 | Basic | 14,599,555 | 24 | 6,144,300 | normal |
| 32 | R18 | RC0603FR-071ML | C105578 | Extended | 2,991,635 | 12 | 2,827,000 | normal |
| 33 | R19 | CRCW08052R20FKEAHP | C2078808 | Extended | 12,573 | 6 | 10,440 | normal |
| 34 | R22 | 0402WGF4701TCE | C25900 | Basic | 13,288,035 | 12 | 4,998,100 | normal |
| 35 | R28, R32 | 0402WGF3303TCE | C25778 | Extended (preferred) | 506,747 | 14 | 273,400 | normal |
| 36 | R33 | 0402WGF1004TCE | C26083 | Basic | 3,540,714 | 17 | 1,311,900 | normal |
| 37 | R34, R44 | RT0402BRD07196KL | C852585 | Extended | 13,610 | 12 | 13,600 | normal |
| 38 | R35 | RT0402BRD07150KL | C852538 | Extended | 47,975 | 10 | 42,240 | normal |
| 39 | R36 | 0402WGF4302TCE | C8329 | Extended | 620,836 | 14 | 565,900 | normal |
| 40 | R38 | RT0402BRD0726K1L | C728557 | Extended | 5,996 | 10 | 5,750 | normal |
| 41 | R39 | RT0402BRD0710KL | C190095 | Extended | 1,600,673 | 14 | 889,500 | normal |
| 42 | R40 | 0402WGF4702TCE | C25792 | Basic | 3,678,964 | 14 | 1,652,500 | normal |
| 43 | R41 | 0402WGF3302TCE | C25779 | Basic | 1,497,802 | 12 | 860,000 | normal |
| 44 | R42 | 0402WGF1651TCE | C25869 | Extended | 1,074 | 12 | 1,000 | normal |
| 45 | R45, R46 | CRCW08051R00FKEAHP | C313850 | Extended | 4,154 | 6 | 4,150 | normal |
| 46 | SW1, SW2 | SKRTLBE010 | C127481 | Extended | 192 | 5 (JLC minimum purchase 40) | 0 | normal; Alps "Standard" |
| 47 | U1 | TPD2E2U06QDCKRQ1 | C915089 | Extended | 1,627 | 2 | 1,295 | TI Active |
| 48 | U2 | TPS62932DRLR | C3032935 | Extended | 10,418 | 2 | 10,418 | TI Active |
| 49 | U3 | SGM2210-3.3XN5G/TR | C5151474 | Extended | 5,170 | 2 | 70 | normal |
| 50 | U4 | ESP32-C6-WROOM-1-N8 | C5366877 | Extended | 2,814 | 2 | 0 | normal |
| 51 | U5 | SHT45-AD1B-R2 | C5221601 | Extended | 3,792 | 2 | not listed | not listed |
| 52 | U6 | SCD41-D-R1 | C3659362 | Extended | 186 | 2 | not listed | not listed |
| 53 | U7 | SGP41-D-R4 | C3659325 | Extended | 1,326 | 2 | not listed | not listed |
| 54 | U8 | BMP581 | C5362283 | Extended | 25,424 | 2 | 24,972 | normal |
| 55 | U11 | ICS-43434 | C5656610 | Extended | 3,158 | 2 | 3,158 | "normal" on LCSC; **EOL per TDK (B3)** |
| 56 | U12 | VEML6031X00 | C3678616 | Extended | 3,116 | 2 | 3,116 | normal |
| 57 | U13, U14 | TPS25200DRVR | C128401 | Extended | 9,858 | 4 | 8,863 | TI Active |
| 58 | U15 | TPS259474LRPWR | C2864845 | Extended | 7,240 | 2 | 7,240 | TI Active |
| 59 | U16 | TLV803EA30DBZR | C5218924 | Extended | 11,344 | 2 | 9,495 | TI Active |

The BOM has 19 Basic and 39 Extended lines. Extended lines add JLCPCB's per-part fee, which is a cost and not a defect. A1's correction removes one Extended line.

**Lowest stock against need:** U6 (186 for 2), SW1/SW2 (192 for 5, with no LCSC stock), J5 (946), R42 (1,074). All are sufficient for this order, and the risk exists only if the order is delayed.

### Alternatives for low-stock, Extended or single-source lines (checked in JLC data unless marked)

| Line | Alternative | Status |
|---|---|---|
| C27 | C15849 CL10A105KB8NNNC | recommended (A1) |
| C42–C47 | C437557 GRM21BZ71H475KE15L, or C98192 | acceptable (C1) |
| D6 | C50603 PMEG3050EP,115 (SOD-128, 30 V 5 A, stock 15,147) | drop-in |
| D2–D5 | C236079 MBR0530T3G (3 pcs), C89633 MBR0530G-CA2-R (19 pcs), both VF 430 mV | drop-in, low stock; C77336 and C18863 rejected (VF) |
| U1 | C1855726 TPD2E2U06DCKR (143 pcs, JLC minimum 76) | drop-in electrically; its EasyEDA drawing has a different pin-1 corner (BL vs BR), which the U1 orientation remark already handles |
| U2 | C3200405 TPS62933DRLR (3 A, same datasheet SLUSEA4D, stock 9,883) | drop-in |
| U13/U14 | C2653855 TPS25200DRVT (small reel, 197) | drop-in |
| U15 | C3662807 TPS259474ARPWR (79) | rejected as automatic: auto-retry instead of latch-off changes fault behaviour |
| U5 | C2909890 SHT40-AD1B-R2 (6,244; same address 0x44 and package; lower accuracy) | fallback |
| U6 | C3659294 SCD41-D-R2 (3 pcs) | same part, too few |
| U4 | C6034714 -N4 | rejected (needs 8 MB); -N16 C5445014 has 0 stock |
| U3 | C404027 TLV75533PDBVR (same pinout) | rejected: 5.5 V input maximum is below the +5 V rail's overvoltage limit; no drop-in with ≥20 V input found |
| U7, U8, U11, U12, U16, J5, SW1/SW2, D1, L1, L2, Q1, F1 | none verified as drop-in | single-source for this footprint. XAL4020-222MEB C41344912 has 0 stock; SKRTLAE010 has a different boss variant. Stock is sufficient now. |
| Thin-film and other Extended resistors (lines 24, 25, 30, 32, 33, 37–41, 44, 45) | not searched individually | generic values with many makers; stock sufficient |

## 5. Temperature ranges against room and self-heating

- The narrowest upper limits are:
  - SGP41 (U7): recommended operation −10…50 °C, absolute −20…55 °C (SGP41 v1.0 Table 4 p.6, Table 5 p.7).
  - The panel (not on the BOM): 0…50 °C (spec p.9).
  - SCD41: −10…60 °C (SCD4x v1.5 specifications table, p.4).
- Every other line is rated ≥80 °C: HRO −30…80 °C; ESP32-C6, F1, Everlight, BMP581, ICS-43434 −40…85 °C; Alps −40…90 °C; VEML −40…110 °C; TI and SGMICRO parts to 125 °C TJ or more; passives to 155 °C.
- Indoor rooms plus the self-heating of the buck, eFuse and module stay far below 80 °C, and the sensors sit in a separate chamber.
- No finding. Ambient above 50 °C (direct sun on a wall unit) would degrade the panel and SGP41 performance only, which is harmless.

## 6. Order settings

| Setting | Assessment |
|---|---|
| Standard PCBA | Correct and necessary. Economic reflows at 255 ± 5 °C, not adjustable, which would pass U6/U7's 245 °C limit (JLCPCB capabilities page). |
| Reflow "one pass", "240 ± 5 °C" (notes 2.1) | Matches JLCPCB's Standard value; margin is zero (B1). |
| Stencil 0.10 mm | A free standard JLCPCB option (https://jlcpcb.com/capabilities/pcb-stencil-manufacturing). Not assessed for paste volume. |
| ENIG, 1.6 mm, FR-4, 2 layers | Within JLCPCB PCBA limits (thickness 0.8–1.6 mm); ENIG suits the LGA/DFN sensors. Whether J1's shell legs suit 1.6 mm was not checked (HRO drawing is image-only). |
| No washing, no coating | JLCPCB uses no-clean paste and does not wash by default (assembly terms §3), consistent with SCD4x, SGP41, SHT4x and Alps. |
| X-ray of U6, U7, U8, U11 | JLCPCB says it X-rays BGA/QFN/LGA as a required step (capabilities FAQ), so the remark is consistent. |
| Confirm production file / parts placement = yes; substitutions none | Correct controls. Use the confirmation step for B1. |
| J6 not assembled | Consistent: J6 is in neither the BOM nor the CPL (117 placements in both; the order notes also say 117). |
| Packaging | ESD-bag option not selected (C2). |
| Baking constraints | Missing (B2). |
| Edge rails, tabs, mouse bites, serial marking | Outside this area; not assessed. |

## 7. Checked and found right

- **BOM, CPL and parts list agree.** The BOM, CPL and `parts.csv` agree on all 117 placements: same designators, part numbers, LCSC numbers and footprints. Every fitted part has an LCSC number, and J6 is the only part without one. All parts are on the top side.
- **Part numbers decode correctly.** Every part number matches its LCSC/JLC record, and the decoded value, tolerance, voltage, dielectric and size match the schematic values. The one exception is the rating mismatch of C27 (A1).
- **Voltage ratings, net by net:**
  - VBUS and +5 V: ≥25 V on every capacitor, and the series pairs are 50 V.
  - +3V3 and +3V3_SENS: ≥16 V.
  - EPD rails: 50 V (C25 25 V; C27 excepted).
  - C26 (pump, about 20 V): 50 V.
  - Diodes: D2–D4 at about 20 V reverse against 30 V; D5 and D6 at ≤5 V against 30 V.
  - Q1: VDS about 21 V against 30 V.
- **Current and power:** LDO load and current limit, PTC hold current, R19/R45/R46 power ratings, and the supervisor and buck threshold margin (§3).
- **MSL and reflow** for U4, U5, U6, U7, U8, U11, U12, the TI parts and SW1/SW2 against the combined profile (B1, B2, §3).

## 8. Could not check

- The Everlight LED's MSL and reflow limits (datasheet unavailable). JLCPCB recommends asking for a bake of moisture-sensitive LEDs, and there is only one LED.
- Kinghelm J5, HRO J1 and Sunlord L2 MSL and reflow (image-only PDFs).
- Samsung DC-bias derating of C1/C2/C5/C35 and C4/C9. TPS62932's design example needs ≥25 µF effective output capacitance for its stated transient; the +3V3 nominal total is about 47 µF, but the effective value under bias is not established.
- SHT4x/SCD4x handling-instruction documents.
- TDK's own record for `C2012X7R1H475KT0A0S` (C1).
- The meaning of JLC's `componentProductType = 2` and of negative `canPresaleNumber` values (U5, U6, SW1/SW2). These were not interpreted.
- JLCPCB's actual time above liquidus and its remark-length limits.

## 9. Sources

- GDEY0213B74 specification 2021-03-17 (supplied `mechanical/`), pp.9, 10, 14, 15, 29.
- Espressif ESP32-C6-WROOM-1 & WROOM-1U Datasheet v1.4, §12, p.46: https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf
- Sensirion SCD4x Datasheet v1.5, July 2023, §4.4–4.5, Tables 38–39: https://sensirion.com/media/documents/48C4B7FB/64C134E7/Sensirion_SCD4x_Datasheet.pdf
- Sensirion SGP41 Datasheet v1.0, Dec 2021: https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf
- Sensirion SHT4x Datasheet v6.5, Apr 2024: https://sensirion.com/media/documents/33FD6951/661CD142/HT_DS_Datasheet_SHT4x.pdf
- Vishay VEML6031X00 Rev. 1.4, doc 80007: https://www.vishay.com/docs/80007/veml6031x00.pdf
- Bosch BMP581 datasheet rev. 1.13: https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf
- TDK InvenSense ICS-43434 DS-000069 v1.2 (LCSC copy): https://datasheet.lcsc.com/datasheet/pdf/71ad5077f354aad3d252d8bdaf2401d5.pdf?productCode=C5656610
- TDK InvenSense PCN-000772 (EOL, 15 Jan 2026): https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8884/PCN-000772_.pdf
- TI TPS62932 SLUSEA4D: https://www.ti.com/lit/ds/symlink/tps62932.pdf
- TI TPS25200 SLVSCJ0F: https://www.ti.com/lit/ds/symlink/tps25200.pdf
- TI TPS25947 SLVSFC9C: https://www.ti.com/lit/ds/symlink/tps25947.pdf
- TI TPD2E2U06-Q1 SLLSEJ9E: https://www.ti.com/lit/ds/symlink/tpd2e2u06-q1.pdf
- TI TLV803E SLVSES2J: https://www.ti.com/lit/ds/symlink/tlv803e.pdf
- SGMICRO SGM2210 Rev. A.1 (LCSC copy): https://datasheet.lcsc.com/datasheet/pdf/d589a34f01b8bb9352bea60f52593223.pdf?productCode=C5151474
- Bourns MF-FSMF Rev. I (LCSC copy): https://datasheet.lcsc.com/datasheet/pdf/d6481420c56876eac2ee67681100c848.pdf?productCode=C210355
- Alps Alpine SKRTLBE010 product page: https://tech.alpsalpine.com/e/products/detail/SKRTLBE010/
- TDK MLCC commercial general catalogue, May 2025 (LCSC copy): https://datasheet.lcsc.com/datasheet/pdf/2579435632603beb889b4c10c7caa0cd.pdf?productCode=C49296963
- JLCPCB PCB Assembly Capabilities: https://jlcpcb.com/capabilities/pcb-assembly-capabilities
- JLCPCB Stencil Capabilities: https://jlcpcb.com/capabilities/pcb-stencil-manufacturing
- JLCPCB SMT After-Sales Self-Inspection Guide: https://jlcpcb.com/help/article/smt-after-sales-customer-self-inspection-guide
- JLCPCB Assembly Terms: https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service
- JLCPCB MSL help page: https://jlcpcb.com/help/article/moisture-sensitivity-level-msl-for-electronic-parts
- JLCPCB parts API and LCSC product-detail API, per part number, 2026-12-25 (raw responses in `scratch/dl/jlc_*` and `scratch/dl/lcsc_*`).
- Supplier footprint records: JLCEDA/EasyEDA official library, supplied in `supplier-footprints/`.
