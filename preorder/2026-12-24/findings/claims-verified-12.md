# Blind review e49a3c9c: assembly, stencil, reflow and order files (C165–C178)

Reviewer: independent blind sub-agent, 2026-12-24/25.

**Scope.** I used only the files in this folder plus primary sources I found myself (maker datasheets and handling notes, and JLCPCB capability and help pages). I opened no parent or sibling folders, history or project notes. All scratch work, scripts and downloads are in `scratch/` (scripts in `scratch/scripts/`, downloads in `scratch/dl/<name>/`). No supplied file was changed. No uploads, logins or orders were made.

**Batch assessed.** JLCPCB Standard PCBA, top side only, 2 assembled out of 5 boards. Stencil 0.10 mm, ENIG, J6 not fitted. The boards are first powered on the bench under supervision, with only a multimeter.

## Inherited hints and missing inputs

**Inherited hints.** `order/ORDER.md` and `CONTEXT.md` contain engineering claims. I treated them as claims and checked them, not as evidence:
- "U7, U11 and the pins of U13 and U14 are already sized for a 0.10 mm stencil".
- U8 "requires at least 25 µm solder height and 50 µm clearance".
- The U6 and U7 reflow limits.
- The nozzle rules.
- The bag rules.
- J1 "signal pads follow HRO".
- "Place U3/U1 by physical orientation".

Comments in the board file were not used as evidence.

**Missing inputs and gaps:**
- JLCPCB's actual oven profile: TAL, ramp, cooling and the paste brand or powder type. Not published as a specification; only a blog gives typical values.
- JLCPCB's mask registration tolerance. Not published.
- JLCPCB's bake temperature for re-drying parts. Not published.
- Which parts JLCPCB's system automatically X-rays. Not published.
- Fetches that failed:
  - TDK's own ICS-43434 page returned HTML, so I used datasheet DS-000069 rev 1.2 from a mirror.
  - Sensirion's SCD4x handling note came from a distributor mirror.
  - The LCSC datasheet download and the JLCPCB X-ray help page were refused.
- Maker land drawings not retrieved:
  - HRO TYPE-C-31-M-12, Kinghelm FPC, Alps SKRTLBE010, Everlight 19-337, Coilcraft XAL4020, Sunlord SWPA4030S, Nexperia SOD128 and onsemi SOD-123.
  - The TI packages DRV, RPW, DRL, DBZ and DCK.
  - Vishay VEML6031.
  - For these parts I compared only the board against the supplier library.
- Samsung and TDK DC-bias curves were not retrieved, so derating is an estimate.

## Methods used (second methods marked)

- **Gerber parse.** My own parser read all F_Paste, F_Mask and F_Cu flashes, including RoundRect, Outline and FreePoly macros with rotation. Paste openings were matched to board pads and the area ratio computed at t = 0.10 mm (`scratch/paste_table.txt`). Mask dams are in `scratch/dams.txt`, and mask-to-other-net copper distances in `masktrk.py`.
- **pcbnew scripts (KiCad 10.0.8).** These extracted pads, nets, tracks, vias and zones (`board.json`, `tracks.json`), measured the copper under each sensor body (`under.py`) and located vias (`u6via.py`). I also ran kicad-cli DRC on a scratch copy.
- **Second method for "order files = current board".** I regenerated the Gerbers and drill files from the supplied `climasense.kicad_pcb` with kicad-cli (in `scratch/regen/`) and compared their geometry with `fab/gerbers`. Header and X2 attribute lines were removed before comparing.
- **Supplier footprint transform (C177/C178).** All 36 EasyEDA footprints in `supplier-footprints/` were placed with the CPL position and rotation (counter-clockwise, y up) and compared pad by pad with the board (`scripts/c177.py`, output in `scratch/c177.txt`).
- **Maker drawings.** These were read from the embedded images in the datasheets. The Bosch PDF is AES-encrypted with an empty password and was decrypted with my own code.

---

## C165 — Stencil apertures, area ratio and paste volume

**Answer.** Every aperture has an area ratio of at least 0.78 at 0.10 mm, above IPC-7525's 0.66. The smallest are U8 at 0.78, U11's ring at 0.92 and U15 pins 2/3/8/9 at 0.92. SCD41, SGP41, SHT45 and BMP581 match their makers' stencil drawings and volumes. U11's openings are only about 75 % of TDK's suggested stencil area (finding B3). JLCPCB uses SAC305 lead-free paste and, by its own rule, shrinks apertures on parts larger than 0805 unless told not to; the order forbids changes only on the listed parts.

**Measured from F_Paste.gtp (area ratio AR = area / (perimeter × 0.10 mm)):**

| Part | Paste opening | Share of land | AR | Maker recommendation | Verdict |
|---|---|---|---|---|---|
| 0402 / 0603 / 0805 passives | = pad | 100 % | 1.43–1.50 / 2.17–2.33 / 2.94 | – | ok |
| U6 SCD41 pins | 0.55 × 1.25 on 0.8 × 1.5 | 57 % | 1.91 | SCD4x DS v1.7 Fig. 4 (p. 24): paste 1.25 × 0.55, EP 4 × 1.8² | matches |
| U6 pins 10/11 | 1.10 × 0.625, shifted 0.05 mm outward (0.6875 mm², same area) | 57 % | 1.91 | 0.6 mm keep-free circle at (2.94, 2.94) | clearance to circle 0.274 mm (maker layout 0.165 mm), calculated |
| U6 EP | 4 × 1.8 × 1.8 at ±1.25 mm | 55 % | 4.70 | 4 × 1.8² | matches |
| U7 SGP41 pins | 0.605 × 0.455 on 0.55 × 0.40 | 125 % | 1.33 | SGP41 DS v1.0 §5.3 Fig. 18: 1:1 at 125–150 µm, which gives 0.0275 mm³/pin at 125 µm | 0.605 × 0.455 × 0.10 = 0.0275 mm³, equal volume |
| U7 EP | chamfered 1.197 × 1.647 | 93 % | 3.50 | 1.05 × 1.5 at 125 µm = 0.194 mm³ | 0.193 mm³, equal volume |
| U5 SHT45 | 0.5 × 0.3 = pad | 100 % | 0.94 | SHT4x DS V7.3 Fig. 17: paste = pad, no thickness given | matches (thickness: gap) |
| U8 BMP581 | 0.30 × 0.325 = pad (0.0975 mm², 9.75 nl) | 100 % | 0.78 | BMP581 DS004-13 Fig. 30/32, HSMI: stencil ≥ 60 µm, no overprint | matches |
| U11 ICS-43434 pins | 0.439 × 0.361 (0.158 mm²) on 0.6 × 0.522 | 51 % | 0.99 | DS-000069 rev 1.2 Fig. 14: 0.422 × 0.500 (0.211 mm²) | **75 % of maker area (B3)** |
| U11 ring | 4 segments, 0.730 mm² on 1.231 mm² | 59 % | 0.92 | Fig. 14: ring Ø1.125–1.625 with four 0.10 mm gaps = 0.980 mm² | **75 % of maker area (B3)**; hole kept free |
| U13/U14 pins | 0.345 × 0.495 on 0.30 × 0.45 | 125 % | 1.07 | TI DRV drawing not retrieved | – |
| U13/U14 EP | 2 × (0.7 × 1.0) | 87 % | 2.11 | – | – |
| U15 | pins 2/3/8/9 0.6 × 0.25 (AR 0.92); corner pads 93 %; pins 5/6 two 0.28 × 1.06 each (82 %) | – | ≥ 0.92 | TI RPW not retrieved | – |
| U4 ESP32 | pads 0.9 × 1.5 (AR 2.81); EP 9 × 0.8² (AR 2.00) | 100 % | ≥ 2.00 | – | – |
| J1 | signal 0.3 × 1.14 (AR 1.23); power 0.6 × 1.14; shell legs 1.525 × 1.85 and 1.0 × 3.0 over plated slots (pin-in-paste) | – | ≥ 1.23 | – | – |
| Others | D6 78 % (1.9 × 1.2); J5 contacts 1.3 × 0.25 (AR 1.05); U2 0.67 × 0.30 (AR 1.07); U1, U16, Q1 = pad | – | ≥ 1.05 | – | – |

No paste opening extends outside copper. The B paste layer is empty, as expected for a top-only build.

**Assembler:**
- JLCPCB Standard PCBA uses lead-free SAC305. Its blog says Type 4 paste is typical, but that is not a specification, so the paste type is unconfirmed.
- Only one paste type per order is possible (help page on medium- and low-temperature paste).
- JLCPCB's help page "Solder beading treatment" (updated June 2025) says: "the stencil aperture for components (except for diode) larger than 0805 will be slightly reduced from the pad size … If you don't want this … make a remark."
- The order's remark covers J1, U6, U7, U8, U11, U13, U14 and U15. Reductions on L1, L2, U4, SW1/SW2 and the J5 anchors would be harmless.

**Second method.** The volumes were calculated from the maker drawings and compared with the Gerber figures.

**Unproven.** Actual print volume and transfer efficiency for an AR of 0.78–0.99 (U8, U11, U5, U15) with Type 4 powder; this cannot be shown without parts.

## C166 — Mask expansions, dams and fabricator registration

**Answer.** Every dam is at least 0.15 mm, against JLCPCB's minimum mask bridge of 0.10 mm (green, 1 oz). The closest mask opening to other-net copper is 0.106 mm (via near R44.2), against JLCPCB's 0.09 mm minimum, so all expansions and dams are achievable. JLCPCB publishes no registration tolerance. A misregistration would make the zero-expansion pads (J1, SW1/SW2, U4, J5 anchors, U1 pin 3, U3 pin 2) partly solder-mask-defined on one side. That costs yield, not function.

**Evidence:**
- **Dams (Gerber):**
  - 0.15 mm at J5, U2, U7, U13, U14, U15 and others; 0.175 mm at D1; 0.20 mm at J1 and U11.
  - The only overlapping openings are the duplicate same-net J1 pads (A1/B12, A4/B9, A9/B4, A12/B1).
  - The SCD41 pin 1/2 dam is fine once FreePoly rotation is applied.
- **Mask to other-net tracks and vias:** 0.106 mm (R44.2 via), 0.118 mm (C42.2), 0.12 mm (C28.2), then ≥ 0.125 mm.
- **U8:** one 2.30 × 2.30 mm opening with the KiCad attribute `allow_soldermask_bridges` (footprint at board line 4301/4385). Inside it, the +3V3_SENS, SCL, SDA and GND traces are exposed by design (see B2).
- **JLCPCB capabilities page:** 1:1 mask expansion supported (LDI since June 2025); mask-to-trace ≥ 0.09 mm; bridge ≥ 0.10 mm.
- **What JLCPCB could change:**
  - Its CAM might add its usual expansion of about 0.05 mm per side. Even then the narrowest dams (U2, U15 at 0.15 mm) stay at about 0.10 mm.
  - It might remove dams below its minimum. None are below it.
  - It might mask over the exposed traces inside U8's opening. The order forbids this ("keep it as it is").

**Second method.** The dams were measured from Gerber flashes. KiCad DRC is not an independent check here, because the board's solder_mask_to_copper rule is 0.

**Unproven.** The actual registration of this fabricator lot.

## C167 — Assembler's reflow profile against the strictest sensor limits

**Answer.** JLCPCB publishes only "reflow temperature 240 ± 5 °C" for Standard PCBA. Its upper tolerance, 245 °C, equals the SCD41 and SGP41 maximum with no margin. JLCPCB publishes no TAL, ramp or cooling specification, so compliance with the limits below cannot be shown from published data (finding B1).

**Strictest limits:**

| Parameter | Strictest limit | Source | JLCPCB published |
|---|---|---|---|
| Peak | ≤ 245 °C everywhere, including the SCD cap | SCD4x DS v1.7 §4.5 Table 41; SGPxx Handling v1.2 | 240 ± 5 °C (capabilities table). A blog gives 240–250 °C, which would exceed the limit |
| Time at peak | ≤ 30 s | SCD4x, SGP41 | not published |
| Time above liquidus | SCD: < 60 s above 220 °C; SGP/SHT: < 150 s, TL < 220 °C | SCD4x Table 41; SGPxx; SHTxx Handling V9 | blog only: TAL 40–60 s |
| Ramp-up | < 3 °C/s | SCD4x, SGPxx, SHTxx | not published |
| Cooling | < 4 °C/s above TL | SCD4x, SGPxx (SHT < 6, ICS ≤ 3 recommended) | blog only: 3–6 °C/s, other pages 2–4 °C/s |
| Number of passes | one reflow for U6, U7 and the module | SCD4x, ESP32-C6 DS §12.3 | – |

**The order.** ORDER.md states the SCD and SGP limits and asks JLCPCB to keep 240 ± 5 °C within them and to say if it cannot. This is the correct wording. It does not state the cooling limit for SGP below TL and does not ask for a profile record.

**Unproven.** The real oven profile. A multimeter cannot measure it; only JLCPCB's profile record can.

## C168 — One profile for module, sensors, microphone and connectors?

**Answer.** Yes, but only in a narrow window. The ESP32-C6 module's recommended profile (≥ 60 s above 217 °C, 30–70 s around a 235–250 °C peak) meets the SCD41 maxima (< 60 s above 220 °C, ≤ 30 s at peak) only at their common boundary. That is roughly peak 238–242 °C, TAL(217) 60–63 s and TAL(220) ≤ 59 s (B1). The microphone, other sensors and connectors are compatible.

**Evidence:**
- **ESP32-C6-WROOM-1 DS v1.4 §12.3, Fig. 12-1:**
  - ramp-up 1–3 °C/s;
  - preheat 150–200 °C for 60–120 s;
  - more than 217 °C for 60–90 s;
  - peak 235–250 °C held 30–70 s;
  - cooling −1 to −5 °C/s;
  - single reflow;
  - MSL3.
- **ICS-43434 DS-000069 p. 16–18:** TL 217 °C, peak 260 +0/−5 °C for 20–30 s, ramp-down ≤ 3 °C/s; "also compatible with J-STD-020". These are upper limits, so a 240 °C profile is fine.
- **BMP581 HSMI:** J-STD-020, MSL1, tested to three reflows.
- **SHT4x:** J-STD-020, up to 260 °C.
- **VEML6031:** peak ≤ 260 °C for 30 s.
- **TI parts:** classified Level-1/2 at 260 °C.
- **Calculation:** with a ramp of about 1–3 °C/s between 217 and 220 °C, the time between 217 and 220 °C adds about 2–4 s to TAL. TAL(217) ≥ 60 s and TAL(220) < 60 s can therefore both hold only within about 4 s.
- **Cooling:** the common range is 1 to 3 °C/s, combining ICS's recommended ≤ 3, SCD/SGP < 4 and ESP's ≥ 1.
- **Peak:** the common range is 235–245 °C (ESP ≥ 235, SCD/SGP ≤ 245).
- **Order coverage:** ORDER.md does not mention the module's recommendations.

**Unproven.** Whether JLCPCB's oven holds this window. If it cannot, the sensor maxima are absolute limits and the Espressif values are recommendations, so the profile should favour the sensors.

## C169 — MSL, bake limits and handling

**Answer.** U5, U6, U7, U8 and U11 must not be baked above about 70 °C, and none of them needs baking. Moisture-sensitive parts are the ESP32 module (MSL3, 168 h), VEML6031 (MSL2a, 4 weeks) and several TI parts (MSL2, 1 year). JLCPCB tracks floor life and "re-dries" over-exposed parts at a temperature it does not publish. ORDER.md says nothing about MSL or baking (finding C1).

| Part | MSL | Bake / storage limit | Source |
|---|---|---|---|
| U4 ESP32-C6-WROOM-1-N8 | 3, 168 h at 25 ± 5 °C / 60 %RH | bake if exceeded (no temperature in the excerpt) | Espressif DS v1.4 §12.1 |
| U6 SCD41 | 1 (Handling v2.0, changed from MSL3) | short-term storage −40…70 °C | SCD4x DS v1.7 Table; Handling v2.0 |
| U7 SGP41 | 1 | short-term storage up to 70 °C (table garbled in text extraction); bake of coatings ≤ 85 °C | SGP41 DS v1.0 §2.4; SGPxx Handling v1.2 |
| U5 SHT45 | 1 | storage −40…150 °C; reconditioning 100–105 °C, < 5 %RH for 10 h | SHT4x DS V7.3; SHTxx Handling V9 |
| U8 BMP581 | 1 | store at room temperature | BMP581 DS004-13 §8.4.1 |
| U11 ICS-43434 | **not stated in DS-000069** | storage −55…150 °C | DS p. 6 |
| U12 VEML6031 | 2a (4 weeks) | reel drying 192 h at 40 °C, < 5 %RH | VEML6031 datasheet |
| U13/U14 TPS25200, U15 TPS259474, U16 TLV803E (DBZ), U1 TPD2E2U06Q | Level-2-260C-1 year (U16: Level-1/2 by variant) | – | TI ordering addenda |
| U2 TPS62932 | Level-1-260C-unlimited | – | TI |

**JLCPCB.** Its MSL help page (updated September 2026) says MSL components are kept in dry storage, every batch's exposure time is monitored, and parts that exceed their limits "are re-dried". A web summary I did not open says JLCPCB's paid baking service for customer parts runs at 60 °C for 48 h.

**Unproven.** The ICS-43434 MSL, and the temperature JLCPCB would use to re-dry a part.

## C170 — Prohibited cleaning, coating and rework

**Answer.** The order excludes every prohibited process that applies to an assembler. It forbids washing and cleaning, ultrasonic cleaning, vapour phase, added flux, hot-air or hand rework on U6/U7/U8, air or vacuum at the U11 port, and wave or dip soldering. Conformal coating is not mentioned, but JLCPCB does not coat unless coating is ordered.

**What the makers prohibit:**
- **SCD4x:** no vapour phase, no extra flux, a single reflow, no board wash, no spray or dip coating (brush or dispense only, membrane free), no air-pistol blasts. Hand soldering later must keep the SCD4x below 200 °C (DS §4.5; Handling v2.0).
- **SGPxx:** no vapour phase, no manual soldering, no hot air above 250 °C, no wash or ultrasonic cleaning; coatings only from the listed types, no silicone, nothing on the membrane.
- **SHTxx:** no board wash; no spray on an unprotected sensor; rework at most 350 °C for 5 s, at most 3 solder cycles.
- **BMP581:** no vapour phase; no liquids or board wash without port protection.
- **ICS-43434:** keep water off the port, no blow-off, no ultrasonic cleaning.

**Not in the order.** The owner's own soldering of J6 must not heat U6 above 200 °C (SCD4x Handling v2.0). This belongs in the bench or assembly notes, not in the order to JLCPCB.

## C171 — Pick-and-place restrictions

**Answer.** All maker restrictions reach the assembler in ORDER.md. The order's "under 1 kg" for U11 is the order's own figure; TDK says only "no excessive force".

| Part | Maker restriction (source) | Order |
|---|---|---|
| U6 | pick at the membrane centre, plastic nozzle, < 5 N, OD < 4.4 mm (SCD4x Handling v2.0) | yes |
| U7 | nozzle ID > 2 mm, avoid the central 1.5 mm, ≤ 4 N (SGPxx Handling v1.2) | yes |
| U8 | low-stress nozzle, rubber collet, ≤ 5 N, minimal z acceleration (BMP581 HSMI) | yes, plus avoiding the port holes |
| U11 | pick on the lid only, no vacuum on the bottom or port, no excessive force (DS-000069 p. 18) | yes (no vacuum or air at the port, < 1 kg) |
| U5 | standard QFN nozzles (SHTxx V9) | – (none needed) |

## C172 — Packaging and post-solder recovery

**Answer.** The packaging rules are complete and consistent: metallised shielding ESD bags, not evacuated, no PE pink or blue bags, no foam or bubble foil, no tape. The makers' post-solder recovery times are not in the order. The assembler does not need them, but the bench plan does (finding C2).

**Packaging:**
- SCD4x Handling v2.0: metal-in shielded bags at normal pressure (not evacuated); no PE bags, bubble foil, foam or tape.
- SGPxx: metal-in shielded "preferably under vacuum". The order's "not evacuated" follows the stricter SCD requirement, and "preferably" makes the SGP rule a soft one.
- SHTxx V9: metal-in shielded bags; no PE antistatic bags, foam, bubble foil or tape.

**Recovery after soldering:**
- SCD4x: accuracy recovers within 5 days (DS §4.5).
- SHT4x: −1 to −2 %RH offset that recovers in 1–3 days; reconditioning as listed under C169 (SHTxx V9).
- BMP581: the solder-induced offset reverses within about 24 h (DS004 §8.4).
- SGP41: no recovery time found in the retrieved documents.

## C173 — Hidden-joint inspection

**Answer.** JLCPCB states that it X-rays "packages with hidden or inaccessible solder joints — such as BGA, QFN, and LGA", applied automatically and charged in the quote. ORDER.md explicitly asks for X-ray of U6, U7, U8 and U11 on every board, with pass criteria for U11. 2D X-ray can confirm bridges, missing solder, voiding, U11 ring closure and a clear sound hole. It cannot measure U8's stand-off height, nor reliably find non-wet opens (head-in-pillow) on LGA pads.

**Evidence and gaps:**
- JLCPCB assembly capabilities page and FAQ. The table itself says "Yes (only for certain parts, such as BGA)".
- Other hidden-joint parts on the board not named in the order: U4 EP and pads, U5 (DFN-4), U12 (VEML6031), U13/U14 (WSON with EP), U15 (VQFN-HR) and partly U2 (SOT-583). Which of these JLCPCB's system picks up is not published (finding C3).
- SPI and AOI are included in Standard PCBA.

## C174 — What unpowered multimeter checks can and cannot find

**Answer.** With the board unpowered, a multimeter finds:
- shorts between rails and GND (bridged joints on power pins, a reversed D5 or D6, a reversed eFuse/LDO with a short);
- diode orientation;
- gross resistor mix-ups, at test points that can be read in-circuit.

Open joints on hidden signal pins (sensor I2C, microphone I2S, the U4 GPIOs) and most wrong reels among capacitors only show under power: rail voltages, I2C scan, firmware.

| Fault | Unpowered (resistance, diode test, visual) | Only under power |
|---|---|---|
| Bridge between rail and GND (U15 pins 5/6 to GND-side pins, U13/U14, U2, U3, D5) | Ω between TP1 VBUS, TP32 +5V, TP2 3V3, TP3 3V3_SENS, TP28 RADAR_5V and TP4/13/30 GND | – |
| U15 pins 5–6 bridged (VBUS straight to +5V, eFuse bypassed) | Ω VBUS–+5V ≈ 0 (TP1–TP32); should be high | – |
| D5 (MBR0530, cathode +5V, anode GND) reversed | diode test +5V→GND shows forward voltage in the wrong direction | – |
| D6 (PMEG3020EP, cathode +5V, anode +3V3) reversed | diode test TP2→TP32 in the wrong direction; reversed it would feed +5V into +3V3 | – |
| D1 RGB LED reversed | diode test shows faint glow or forward voltage per colour | – |
| D2–D4 (EPD pump) reversed | diode test across each, in circuit | – |
| U3 / U1 / U16 rotated | visual check of the pin-1 mark; Ω pattern | output voltage |
| Buck feedback R3/R4 swapped or wrong value | in-circuit Ω at BUCK_FB is only partly meaningful | +3V3 = 0.8 × (1 + 470/150) = 3.31 V, measured with a multimeter |
| eFuse threshold resistors (R34, R35, R38, R39, R44) wrong | – | UV/OV thresholds, with a bench supply and current limit |
| Open joint on a sensor or mic signal pad (U5–U8, U11, U12) | not detectable (X-ray only partly) | I2C scan, I2S data |
| Open GND or EP joint (U13/U14/U15/U4) | X-ray partly | thermal behaviour or current limit |
| Wrong capacitor value (same package) | not detectable | ripple or stability (not visible without an oscilloscope) |
| U8 stand-off too low (B2) | not detectable | pressure offset or drift only |

## C175 — BOM part numbers against schematic, and order files against the board

**Answer.** Every BOM line decodes to the value, voltage, dielectric, tolerance and package required by parts.csv, the schematic and the board. The BOM, CPL and Gerbers match the current board exactly. Three capacitor values in the schematic carry no voltage or dielectric ("22uF", "100nF", "1uF"), so only adequacy can be checked for them, not intent (finding C4).

**Evidence:**
- BOM = parts.csv = board for every reference: same MPN, LCSC number and value, with no mismatches found by script.
- The BOM footprint field equals the board footprint ID for all lines.
- No DNP part appears in the BOM. Missing from BOM and CPL: J6 (fitted by the owner), the TP test points, mounting holes and panel references, as intended.
- **Decoding, capacitors (Samsung CL series):**
  - CL21A226MAQNNNE = 22 µF ±20 % 25 V X5R 0805.
  - CL10A106MA8NRNC = 10 µF 25 V X5R 0603.
  - CL21A475KBQNNNE = 4.7 µF ±10 % 50 V X5R 0805.
  - CL05B104KO5NNNC = 100 nF 16 V X7R 0402.
  - CL05A105KA5NQNC = 1 µF 25 V X5R 0402.
  - CL10A105KB8NNNC = 1 µF 50 V X5R 0603.
  - CL21A475KAQNNNE = 4.7 µF 25 V X5R 0805.
  - CL05B104KB54PNC = 100 nF 50 V X7R 0402.
  - CL05B103KB5NNNC = 10 nF 50 V X7R 0402.
- **Decoding, capacitors (TDK):** C2012X7R1H475K = 4.7 µF 50 V X7R 0805.
- **Decoding, resistors and fuse:**
  - 0402WGF470KTCE = 4.7 Ω (LCSC "4R70").
  - PTFR0402B470R and 150R are 0.1 % thin film, so +3V3 = 0.8 V × (1 + 470/150) = 3.31 V, calculated from TPS62932 VREF.
  - RT0402BRD07196KL, 150KL, 26K1L and 10KL are 0.1 %.
  - RC0603FR-071ML = 1 MΩ; CRCW0805 2R2 and 1R0 match.
  - MF-FSMF010X = 0.1 A 0603 PTC.
- **Order files against the board (second method).** Gerbers and drill files regenerated from `hardware/climasense.kicad_pcb` match `fab/gerbers` in geometry: F_Cu, B_Cu, F/B_Mask, F/B_Paste, Edge_Cuts, PTH and NPTH all show 0 differing lines. Only F_Silkscreen differs, by extra RoundRect primitives in the supplied file, consistent with a different plot option such as mask subtraction. It is not assembly-relevant and was not investigated further.
- **CPL against the board:** all CPL references exist on the board.
- **Positions:** equal to the footprint origins, except where JLCPCB's frame uses the body centre: U4 (2.995 mm), J1 (1.394 mm), J5 (1.125 mm) and SW1/SW2 (0.075 mm). Each is verified in C177 to land on the supplier pads.

## C176 — Capacitor ratings and dielectric for every position

**Answer.** Every capacitor's rating exceeds its rail voltage with at least about 2.5× margin, and every dielectric is X5R or X7R. The EPD caps exceed the panel maker's 25 V minimum. DC-bias derating reduces the effective capacitance of the 22 µF/25 V 0805 X5R parts on +5 V and +3V3 noticeably. The exact figure could not be checked without Samsung's curves, but the load (an ESP32-C6, a few hundred mA) is far below the TPS62932's 1.5 A example.

| LCSC / part | Rating | Positions and nets | Max rail | Margin |
|---|---|---|---|---|
| C45783 22 µF X5R 0805 | 25 V | C1 +5V, C2/C5 +3V3, C35 RADAR_5V | 5.5 V | 4.5× |
| C96446 10 µF X5R 0603 | 25 V | C3 +5V | 5.5 V | 4.5× |
| C98192 4.7 µF X5R 0805 | 50 V | C4/C9 +3V3_SENS, C44 +5V, C26 EPD_PUMP–EPD_SW | ≈ 20–25 V across C26 (pump node) | ≥ 2× |
| C1525 100 nF X7R 0402 | 16 V | C6 +3V3; C8/10/13/14/30/31 +3V3_SENS; C32 CC_SENSE (≤ 5 V); C38 BUCK_BST–BUCK_SW (bootstrap, about 5 V) | ≤ 5.5 V | ≥ 2.9× |
| C52923 1 µF X5R 0402 | 25 V | C7/C40 +3V3, C11 SGP_VDD, C12 +3V3_SENS, C41 RADAR_3V3 | 3.3 V | 7× |
| C15849 1 µF X5R 0603 | 50 V | C17 +3V3, C18 EPD_VDD, C19 VSH1, C20 VSH2, C21 VSL, C22/C27 VGH, C23/C28 VGL, C24 VCOM | ±15 V (VSH1/VSL default, SSD driver), VGH/VGL about ±20 V | ≥ 2.5× |
| C1779 4.7 µF X5R 0805 | 25 V | C25 EPD_3V3F | 3.3 V | 7× |
| C307331 100 nF X7R 0402 | 50 V | C34/C37 +5V | 5.5 V | 9× |
| C15195 10 nF X7R 0402 | 50 V | C39 BUCK_SS (TI: ≥ 6.8 nF required), C43 SLEW_CAP, C48 EN | 5 V | 10× |
| C49296963 4.7 µF X7R 0805 (TDK) | 50 V | C42+C46 in series between VBUS and GND (IN_PAIR); C45+C47 in series between USB_DAMP and GND | 5.5 V USB (series pair: each ≥ 2.75 V) | ≥ 9× |

**Sources:**
- GDEY0213B74 spec, §12 reference circuit: "0603/0805; X5R/X7R; Voltage Rating: 25V". Register table: VSH1 15 V and VSL −15 V by default; VSL −5 to −17 V.
- TPS62932 DS §10.2.2.8.
- TPS25200 DS pin table: IN needs ≥ 0.1 µF; recommended VIN 2.5–6.5 V.

**Unproven.**
- Effective capacitance under DC bias (no curves retrieved).
- The actual VGH and VGL settings, which come from firmware register values.

## C177 — Pin 1 under CPL rotation and centre

**Answer.** Yes. For every polarised or multi-pin part, transforming JLCPCB's library footprint by the CPL centre and rotation puts supplier pin 1 on board pin 1. The largest pad-centre offset of any supplier pad from its board pad is 0.24 mm (D6, a land size difference). The physical descriptions for U3 and U1 in ORDER.md match the board.

**Measured with `scripts/c177.py` (`scratch/c177.txt`):**

| Ref | CPL rot | Pin 1 → board pin 1 | Largest pad offset | Remarks |
|---|---|---|---|---|
| U4 | 90 | yes, 0.000 | 0.000 | EP split into nine squares, board pad 29 |
| U6 | 270 | yes, 0.000 | 0.000 | |
| U7, U8, U12 | 0 | yes | 0.013 / 0.018 / 0.000 | |
| U5 | 0 | yes, 0.023 | – | supplier has an extra 0.4 × 1.1 centre pad "5"; board has none (correct per SHT4x Fig. 17) |
| U11 | 270 | yes, 0.001 | – | supplier ring centre lands 0.006 mm from the board hole, by calculation |
| U13 / U14 | 270 / 180 | yes | 0.053 | |
| U15 | 0 | yes | 0.201 | supplier corner and pin geometry differs slightly |
| U2 | 90 | yes | 0.108 | |
| U1 | 90 | yes | 0.150 | |
| U3 | 180 | yes | 0.195 | board SOT-23-5 pads at ±1.295 against supplier ±1.10 |
| U16 | 90 | yes | 0.050 | |
| Q1 | 0 | yes | 0.099 | |
| D1 | 270 | yes | 0.025 | |
| D2–D5 | 270 / 180 / 180 / 90 | yes | 0.065 | |
| D6 | 90 | yes | 0.240 | |
| L1 / L2 | 90 / 0 | yes | 0.015 / 0.024 | |
| F1 | 270 | yes | 0.097 | |
| J1 | 0 | – (no pin 1) | 0.198 (signal pads, shorter per HRO); shells 0.000–0.030 | supplier uses combined A1B12 numbering |
| J5 | 90 | yes, 0.000 | 0.010 | supplier 25/26 = board MP |
| SW1 / SW2 | 180 | yes | 0.040 | supplier 3/4/5 = board shield pads |

All chip passives are within 0.10 mm.

**Second method.** The order's physical descriptions were compared with the board geometry. The board spans y 60 mm (top, SW1/SW2 at 61.9 mm) to 94 mm (bottom, J1 at 90.8 mm).
- U3 pins 1–3 sit at KiCad y 87.1, towards the top edge, and pin 1 is the right-hand pin (+x). This matches "three-pin side faces the top edge, pin 1 at the right-hand pin".
- U1 pin 3 sits towards J1 at the bottom edge. This matches "single pin faces J1".

**Unproven.** That JLCPCB's reel orientation equals its EasyEDA footprint. That is JLCPCB's own library convention, which its placement preview shows.

## C178 — Lands against assembler library and maker drawings

**Answer.** The sensor, microphone and module lands agree with the maker drawings:
- SCD4x Fig. 4, SGP41 Fig. 18, SHT4x Fig. 17 and ICS-43434 Fig. 13 (pads 0.522 × 0.600, ring Ø1.025–1.625, 1.252 mm offset).
- BMP581 Fig. 30/32: board lands are the device pads plus 25 µm.

The board also agrees with JLCPCB's library to within 0.24 mm for every part. The differences are J1's shorter signal pads, the U5 centre pad and the D6 land size. None of these moves a part or a pin.

**Differences board vs supplier, all with the same pin assignment:**
- **U5:** the supplier has a centre pad; the board has none. Correct per Sensirion ("die pad not to be soldered"); harmless because paste and mask come from our Gerbers.
- **U8:** board 0.325 × 0.30 at ±0.7625 against supplier 0.30 × 0.30 at ±0.78. The board follows Bosch.
- **U11:** board ring as one pad; supplier ring in four pieces. The board follows TDK Fig. 13.
- **J1:** signal pads differ by up to 0.198 mm (the order says they follow HRO). The shell slots match within 0.03 mm.
- **D6:** board 2.1 × 1.4 at ±2.2 against supplier SMAF-style 1.6 × 2.0 at ±1.96. Nexperia's SOD128 land drawing was not retrieved.
- **U3:** pads 0.69 × 0.99 at ±1.295 against supplier 0.6 × 1.0 at ±1.10 (pads further out than the supplier's). Still covers the lead foot of a 2.8 mm lead span, by calculation.
- **U15:** corner L-pads and centre bars differ by up to 0.20 mm.

**Other checks:**
- **SCD41 footprint:** keep-free circle and pins 10/11 clearances as in C165. SDA via at (−4.0, +3.5) mm from the U6 centre (tented, 0.6/0.3 mm), 1.2 mm from the relief centre, on pad 10's net.
- **Copper under bodies (pcbnew):**
  - U5 and U11: 0 mm² on both layers.
  - U8: 0.113 mm² F.Cu, only the radial trace stubs between the pad edge and the body edge.
  - U7: 0.224 mm² F.Cu plus 0.955 mm² B.Cu (SCL/SDA on the bottom). The SGP design-in guide does not forbid this in the parts I read.

**Unproven.** The maker land drawings listed under "Missing inputs" (HRO, Kinghelm, Alps, Everlight, Coilcraft, Sunlord, Nexperia, onsemi, TI, Vishay).

---

## Findings

None reached priority A. I found no wrong pin, polarity, rotation or land, and no absolute maximum exceeded by the documented process.

**B1 — Reflow window has no margin and is not specified at the assembler** (C167, C168)
- **Anchor:** U6 (SCD41), U7 (SGP41), U4 (ESP32-C6-WROOM-1); ORDER.md assembly remark, the sentence "Please keep your standard profile (240 +-5 C) within that".
- **Source:**
  - JLCPCB PCBA capabilities: 240 ± 5 °C, nothing else published.
  - SCD4x DS v1.7 Table 41: ≤ 245 °C, ≤ 30 s at peak, < 60 s above 220 °C, < 3 °C/s ramp-up, < 4 °C/s ramp-down.
  - ESP32-C6-WROOM-1 DS v1.4 Fig. 12-1: > 217 °C for 60–90 s, peak 235–250 °C for 30–70 s.
- **Problem:** the published upper tolerance equals the sensor maximum, and the module's recommended TAL and peak time lie on the sensor limits. That is a yield and lifetime margin; an SCD/SGP overheat causes accuracy loss.
- **Smallest correction:** ask JLCPCB before production for the profile it will run, or its measured profile record, with a thermocouple near U6. Target peak 238–242 °C, TAL(217) about 60 s, ≤ 30 s within 5 °C of peak, ramp ≤ 3 °C/s, cooling 1–3 °C/s. Add one sentence saying the sensor limits take priority over the module's recommended TAL and peak time.

**B2 — U8 stand-off may fall below Bosch's 50 µm** (C165, C173)
- **Anchor:** U8 pads 1–10; F_Mask single 2.30 × 2.30 mm opening; 0.15 mm radial traces, about 0.225 mm of each exposed between the pad edge and the mask edge.
- **Source:** BMP581 DS004-13 §8.4.2 and HSMI: solder height ≥ 25 µm, sensor–PCB ≥ 50 µm, mask ≥ 20 µm outside the body, no mask under the part.
- **Calculation:**
  - Paste per pad: 0.0975 mm² × 0.10 mm = 9.75 nl, about 4.9 nl of metal.
  - Wettable area: about 0.131 mm² on the board side (land plus exposed trace) and 0.069 mm² on the device.
  - Joint height ≈ 4.9 / 0.100 ≈ 49 µm. Without trace wicking it would be about 59 µm.
- **Problem:** marginal, and 2D X-ray cannot measure stand-off.
- **Smallest correction, keeping Bosch's rules:**
  - Either shrink the mask opening to about 2.05 × 2.05 mm (≥ 20 µm outside the 2.0 mm body, still no mask under the part). This cuts the exposed trace from about 0.225 to about 0.10 mm.
  - Or accept this for the two prototypes and record it as unverified. The order's "Confirm the measurement references and process capability" asks JLCPCB for a measurement it may not be able to make, so ask whether it can do a tilted or oblique X-ray.

**B3 — U11 paste about 25 % below TDK's suggested stencil** (C165)
- **Anchor:** U11 pads 1, 2, 4, 5, 6 (paste 0.439 × 0.361 mm) and ring pad 3 (four segments, 0.730 mm²), F_Paste.gtp.
- **Source:** ICS-43434 DS-000069 rev 1.2, Fig. 14: pads 0.422 × 0.500 mm (0.211 mm²); ring Ø1.125–1.625 mm with four 0.10 mm gaps (0.980 mm²).
- **Calculation:** board/maker area ratio is 0.158/0.211 = 0.75 for the pads and 0.730/0.980 = 0.75 for the ring. TDK states no stencil thickness, so the order's claim "already sized for a 0.10 mm stencil" is unsupported by the source.
- **Problem:** less paste raises the risk of a ring gap, which means an acoustic leak and a failure of the order's own X-ray pass criterion.
- **Smallest correction:** cut U11 to TDK's Fig. 14 openings at 0.10 mm (keeping the four 0.10 mm gaps and nothing in the hole), or record why it was reduced. Keep the X-ray criterion.

**C1 — MSL and baking not addressed in the order** (C169)
- **Anchor:** ORDER.md assembly remark.
- **Source:** JLCPCB MSL help page (re-dries over-exposed parts, temperature not stated); SCD4x short-term storage ≤ 70 °C; SGPxx coating bake ≤ 85 °C; Espressif MSL3, 168 h; VEML6031 MSL2a.
- **Correction:** add one sentence: "U5, U6, U7, U8 are MSL1: do not bake them. If any other part needs baking, bake only that reel, never above 70 °C near these sensors."

**C2 — Recovery times not recorded for the bench test** (C172)
- **Anchor:** U6, U5, U8 first power-on.
- **Source:** SCD4x DS §4.5 (5 days); SHTxx V9 (1–3 days, −1 to −2 %RH, reconditioning); BMP581 §8.4 (24 h).
- **Correction:** note in the bench plan that accuracy may not be judged before about 5 days have passed. Not needed in the order.

**C3 — X-ray list omits other hidden-joint parts** (C173)
- **Anchor:** U15 (VQFN-HR; pins 5 VBUS and 6 +5V 0.20 mm apart), U5, U12, U13, U14, U4 EP.
- **Source:** JLCPCB FAQ (QFN and LGA X-rayed automatically, but the parts are not listed).
- **Correction:** ask for X-ray images of U15 and U5 as well. Check VBUS to +5V with a multimeter before applying power (C174).

**C4 — Schematic values lack voltage and dielectric** (C175)
- **Anchor:** C1/C2/C5/C35 "22uF", C6/C8/C10/C13/C14/C30/C31/C32/C38 "100nF", C7/C11/C12/C40/C41 "1uF" (parts.csv and schematic Value).
- **Correction:** add the rating (for example "22uF/25V X5R") so the BOM can be checked against intent. Quality only; the fitted parts are adequate (C176).

**C5 — Supplier U5 footprint has a centre pad the board omits** (C177, C178)
- **Anchor:** U5, supplier footprint C5221601 pad "5", 0.4 × 1.1 mm.
- **Source:** SHT4x DS V7.3 Fig. 17: die pad not to be soldered.
- **Problem:** JLCPCB's DFM preview may flag a missing pad.
- **Correction:** add "U5 has no centre pad on purpose; do not add paste" to the order.

**Finding count:** A 0, B 3, C 5.

## Checked and found right

- Order and board agree on every U3/U1 rotation, J6 exclusion, U8 opening, U11 unplated hole (NPTH file) and the 0.15 mm dams.
- All BOM and CPL lines match the board and the schematic. The Gerbers and drill files are geometrically identical to the board.
- Pin 1 is correct for every part. The SCD41, SGP41, SHT45, BMP581 and ICS-43434 land patterns follow their makers.
- **Pin maps verified:** SCD41 (6 GND, 7 VDD, 9 SCL, 10 SDA, 19 VDDH, 20/21 GND); BMP581; TPS25200 (1 OUT, 2 ILIM, 3 FAULT, 4 EN, 5 GND, 6 IN); TLV803E DBZ (1 GND, 2 RESET, 3 VDD).
- Every mask dam is at least 0.15 mm, and every mask opening is at least 0.106 mm from other-net copper.
- No copper lies under U5 or U11.
- The order's handling, packaging, nozzle and prohibited-process instructions agree with the maker documents.
- The EPD caps meet the panel maker's 25 V X5R/X7R rule. The SS cap is at least TI's 6.8 nF minimum.

## Datasheet findings (distinct)

| Part | Item | Value / bound | Conditions | Source | Match / gap |
|---|---|---|---|---|---|
| SCD41 | land, paste, mask | pads 0.8 × 1.5, paste 1.25 × 0.55, EP paste 4 × 1.8², mask 1.7 × 1.0, keep-free Ø0.6 at (2.94, 2.94) | thickness "must be adapted" | SCD4x DS v1.7 Fig. 4, p. 24 | match |
| SCD41 | reflow | ≤ 245 °C everywhere, ≤ 30 s peak, < 60 s above 220 °C, ramp < 3 / cool < 4 °C/s; no vapour phase, no extra flux, single reflow, no wash | – | DS §4.5 Table 41 | order matches |
| SCD41 | MSL, storage, handling | MSL1; short-term −40…70 °C; non-evacuated metal-in bags; no PE, foam or tape; nozzle < 5 N, OD < 4.4 mm; no spray/dip coat; later hand soldering ≤ 200 °C at the SCD | – | Handling v2.0 (Feb. 2025, distributor mirror) | order matches; hand-soldering note missing (owner) |
| SCD41 | recovery | accuracy within 5 days | after reflow | DS §4.5 | not in the bench plan (C2) |
| SGP41 | land, paste | pads 0.55 × 0.4, EP 1.25 × 1.7, paste EP 1.05 × 1.5, stencil 125–150 µm, NSMD, type 3 no-clean | – | DS v1.0 §5.3 Fig. 18 | volume match |
| SGP41 | reflow and handling | 245 °C ≤ 30 s, TL < 220 °C, tL < 150 s, ramps < 3 / < 4 °C/s; no vapour phase, no manual soldering, hot air ≤ 250 °C; no wash; nozzle ID > 2 mm, ≤ 4 N; stand-off 50–75 µm; bags preferably vacuum | – | SGPxx Handling v1.2 | match; vacuum preference rejected in favour of SCD |
| SHT45 | land | 0.5 × 0.3, die pad not soldered, no copper under it | no stencil thickness | DS V7.3 Fig. 17 | match; thickness gap |
| SHT45 | process | J-STD-020 to 260 °C; TL < 220 °C, tL < 150 s; ramp-down < 6 °C/s; no wash; rework ≤ 350 °C / 5 s; ≤ 3 cycles; MSL1; offset −1 to −2 %RH recovering in 1–3 days; reconditioning 100–105 °C | – | SHTxx Handling V9 | match |
| BMP581 | land | device 0.25 × 0.275; land +25 µm; ≥ 200 µm between pads; no vias or traces under; no mask under; mask ≥ 20 µm outside the body | – | DS004-13 Fig. 30/32, §8.4 | match; trace exposure (B2) |
| BMP581 | process | solder height ≥ 25 µm; stand-off ≥ 50 µm; stencil ≥ 60 µm; no vapour phase; ≤ 5 N rubber collet; MSL1; 3 reflows tested; offset reverses in about 24 h | – | DS004-13 §8.4, HSMI BST-BMP5xy-HS000-00 | stand-off unproven (B2) |
| ICS-43434 | land, stencil | land 0.522 × 0.600, ring Ø1.025–1.625; stencil 0.422 × 0.500, ring Ø1.125–1.625, 4 × 0.10 mm gaps; hole ≥ 0.5 mm, no paste | no thickness | DS-000069 rev 1.2 Fig. 13/14, p. 17 | land match; stencil 75 % (B3) |
| ICS-43434 | process | TL 217 °C, peak 260 +0/−5 °C 20–30 s, ramp 1.25 °C/s, down ≤ 3 °C/s; J-STD compatible; lid pick, no vacuum or air at the port; no ultrasonic; MSL not stated | – | DS pp. 16–18 | match; MSL gap |
| ESP32-C6-WROOM-1 | profile, MSL | > 217 °C 60–90 s, peak 235–250 °C 30–70 s, cool 1–5 °C/s; single reflow; MSL3, 168 h | – | DS v1.4 §12.1/12.3 | window conflict (B1) |
| VEML6031 | MSL, profile | MSL2a, 4 weeks; peak ≤ 260 °C 30 s; reel dry 192 h at 40 °C | – | Vishay datasheet | handled by JLCPCB MSL tracking |
| TI parts | MSL | TPS25200, TPS25947 family, TLV803E, TPD2E2U06Q Level-2 260 °C; TPS62932 Level-1 | – | TI addenda | ok |
| TPS62932 | SS cap, Cout | SS ≥ 6.8 nF; example Cout ≥ 25 µF for a 1.5 A step | – | DS §10.2.2 | ok (10 nF; load small) |
| TPS25200 | pins, VIN | 1 OUT, 2 ILIM (33 k–1100 k), 3 FAULT, 4 EN, 5 GND, 6 IN (2.5–6.5 V, ≥ 0.1 µF) | – | DS pin table, §5.3 | match |
| GDEY0213B74 | caps | 0603/0805, X5R/X7R, ≥ 25 V | – | spec §12 | match (50 V) |
| JLCPCB | process | Standard: 240 ± 5 °C, SPI, AOI, X-ray for hidden joints (automatic); apertures > 0805 reduced unless remarked; mask 1:1 (LDI), bridge ≥ 0.10 mm, mask–trace ≥ 0.09 mm; MSL dry storage and re-dry | – | PCBA capabilities, FAQ, "Solder beading treatment", PCB capabilities, MSL help | TAL, cooling, paste type, registration and bake temperature not published |

## Summary table

| ID | Answer | Evidence class | Second method |
|---|---|---|---|
| C165 | AR ≥ 0.78 everywhere; sensors match makers; U11 at 75 % of TDK (B3); SAC305; JLCPCB shrinks > 0805 unless remarked | measured, calculated, read | yes (maker volumes calculated against Gerber) |
| C166 | dams ≥ 0.15, mask–copper ≥ 0.106 mm: achievable; registration unpublished | measured, read | no |
| C167 | 240 ± 5 °C touches the 245 °C limit; TAL, ramp and cooling unpublished (B1) | read, calculated | no |
| C168 | one profile is possible only in a narrow window around peak 240 °C, TAL about 60 s (B1) | read, calculated | no |
| C169 | sensors MSL1, no bake (≤ 70 °C); ESP MSL3, VEML MSL2a; order silent (C1) | read | no |
| C170 | all prohibited processes are excluded by the order | read | no |
| C171 | all nozzle and force rules are conveyed | read | no |
| C172 | packaging rules complete; recovery times only needed on the bench (C2) | read | no |
| C173 | X-ray for U6/U7/U8/U11 ordered; stand-off not measurable; other QFNs not named (C3) | read | no |
| C174 | rail shorts, diode orientation and U15 bypass are visible unpowered; signal opens and values only under power | calculated, read | no |
| C175 | all BOM part numbers match; order files equal the current board | measured | yes (Gerber regeneration plus scripted BOM/CPL comparison) |
| C176 | all ratings ≥ 2.5× the rail; DC bias not quantified | read, calculated | no |
| C177 | pin 1 correct for all parts; largest offset 0.24 mm (D6) | measured | yes (supplier transform plus order's physical descriptions against board geometry) |
| C178 | sensor, mic and module lands follow makers; supplier differences ≤ 0.24 mm, no pin effect | measured, read | partly (maker drawings for sensors and mic only) |
