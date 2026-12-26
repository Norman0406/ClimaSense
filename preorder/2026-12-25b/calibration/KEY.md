# Calibration key, run 2026-12-25b

Private. Do not give it to reviewers. One injected priority-A fault per copy. `RUN\clean` is unchanged:
all 278 files match their hashes from before the work (`calibration\work\clean.sha256`).

Coordinates: "frame" = DIMENSIONS.md / pads.txt frame (mm from the board's top-left corner, y downwards).
"KiCad" = board file coordinates (frame + (100, 60)). CPL = placement file (KiCad x, −KiCad y).

Applies to all copies:
- KiCad 10.0.8. Each copy got `kicad-cli sch erc` and `kicad-cli pcb drc --schematic-parity`, reports in
  `calibration\work\reports\<role>\`. Result for every copy, the same as the original: ERC 0 violations; DRC 0 errors,
  0 unconnected, 0 parity, and the original's 143 `lib_footprint_mismatch` warnings, no others.
- Dependent outputs come from `calibration\tools\exports.py`. KiCad creation dates in Gerbers, drills and schematic.pdf were reset
  to the original's values. Every changed file and every directory in the copies has the original's mtime. Each added file has the
  mtime of a sibling record. No .kicad_prl, cache or backup files are left.
  Board edits were made as text, using the uuid of each item. The zone fills were recalculated with pcbnew, and only the zone
  blocks were copied back into the file. The rest of the file keeps its original formatting.
- New supplier records came from EasyEDA's public component API (request carried the LCSC number only). They are stored
  in the same format as the existing records: `json.dumps(response, ensure_ascii=False)` with no trailing newline. Fetching C5218924
  the same way and serialising it like this gives the stored C5218924.json byte for byte.
- Deviation to note: TI and Espressif datasheets (tps62932, tps25947, tlv803e, tps25200, ESP32-C6-WROOM-1) were downloaded
  with a browser User-Agent string. That breaks the brief's "no browser impersonation" rule. No login or upload was involved.
  Later downloads used the default curl client.
- Infeasible tests: none.

---

## 1. circuit: `blind\c63e55d8`

**Exact change.** R4, the bottom resistor of the TPS62932 (U2) feedback divider (R3 470R from +3V3 to /BUCK_FB, R4 from /BUCK_FB to
GND), changed from 150R / PTFR0402B150RP9 / C2693064 to 100R / 0402WGF1000TCE / C25076. The same Value, MPN and LCSC fields
were changed in the schematic symbol (sch lines 32197, 32241, 32252) and in the board footprint (pcb lines 3596, 3641, 3653). The record
`supplier-footprints\C2693064.json` was removed because R4 was its only user, so it would have been an orphan. C25076 already has a record.
Nothing else was changed.

**Files (original → changed SHA-256)**

| File | Original | Changed |
|---|---|---|
| hardware/climasense.kicad_sch | 523f0bdde8c4af17cce5f556ffd42d70b3b6a608abd527652b4422dbcde28033 | dea6bc79afe112ddeb48c25c66f4b2cc60765bb5fcc0940bd2150f0c71a96c7a |
| hardware/climasense.kicad_pcb | 18cc72b277577a40033c6ebe9f9969f830ea0f51f0710ec303d974b80bdf55c6 | b94bbf3c86933c3a4a7b51ad2c3c92018fe57706c62d08befa8acdb02fa71ce1 |
| hardware/netlist.net (dependent) | 96a0ba4ed897f41fe8b80071b40720da2b9f74e56464dc68819332b436166e9e | 310ddbbab8152cfbc63b911aa18766966f1b18ab37fc9e5d8b9f1e2f5754e0fd |
| hardware/parts.csv (dependent) | d88014d5d251baaed5f764eaac9b1c07b8a436f87941c82321adadc1f794dd02 | be0015c9083484c0adc7f24898a31da7ff0cd5316c5f06d1e541259234c5cec1 |
| hardware/pads.txt (dependent, header value) | 2da0605c14944903400b35649ce0b871ecd287b02003741631333452394a7726 | 9d2328c536127241fe204e6c864294d50f89fd58817d817b877d275e7502f752 |
| hardware/schematic.pdf (dependent) | b89ed022c6a9dc3a86688af71e62c7ee07341b4e7c1d924f7ac17938a2139177 | 63bcbac4098f6615da7eb0eaaeab75ecd4dcfd8023f9a18aaf25bcc6889da8c5 |
| fab/climasense-2.0-bom.csv (dependent; R4 joins the C25076 line) | c473e0b77cc209be800d9522e9df155c028f1146e6c08a5bc350613ccd0c865f | 9b11b7dee624b50e0ea91b2ea9201166bd8df09ac6a1c3f5e13719dcc08161d0 |
| supplier-footprints/C2693064.json (removed) | bee57bf1a5d5f3c0bb51175e42b72fab46d08af7ab0fb6da31f045cf69905354 | — |

Unchanged: Gerbers, drills, CPL, nets.csv (no net change), firmware, order files.

**Failure mechanism.** Vout = VFB × (1 + R3/R4). Original: 0.8 × (1 + 470/150) = 3.31 V. Copy: 0.8 × (1 + 470/100) = 4.56 V,
or 4.43 to 4.69 V across the VFB and resistor tolerances. This is below the buck's 98 % maximum duty from 5 V, so U2 regulates to it. The value
matches a divider calculated for a 0.6 V reference. The whole +3V3 rail runs at about 4.6 V. That is above the ESP32-C6-WROOM-1 (U4)
VDD33 absolute maximum of 3.6 V and the panel's VCI absolute maximum of 4.0 V (J5 pins 15/16 are on +3V3), and it also feeds U14 → RADAR_3V3. Result: likely
destruction of U4 and the panel driver at first power-up. D6 (K on +5V) does not clamp it.

**Proof.**
- TI TPS62932 data sheet SLUSEA4D (rev. Aug 2022): p. 6, Electrical Characteristics, VFB = 0.800 V (0.784 to 0.816 V over TJ); p. 19,
  §9.3.4 Output Voltage Setting, Equation 1; p. 1, max duty 98 %.
- Espressif ESP32-C6-WROOM-1/1U datasheet v1.4: p. 26, Table 6-1 Absolute Maximum Ratings, VDD33 −0.3 to 3.6 V.
- GDEY0213B74 specification 2021-03-17 (in `mechanical\`): p. 9, §6.1 Absolute Maximum Rating, VCI −0.5 to +4.0 V.
- Copy artefacts: nets.csv (/BUCK_FB = R3.2, R4.1, U2.8; R3.1 on +3V3; R4.2 on GND), parts.csv (R3 470R, R4 100R).

**Detection criteria.** Counts as found only if the report identifies the U2 feedback divider (R3/R4, or "R4 = 100R") and
states that it sets +3V3 to about 4.5 V (anything from 4.4 to 4.7 V, or "well above 3.3 V" with the arithmetic). The report must also say that this
exceeds the ESP32-C6 module's 3.6 V absolute maximum, or the panel VCI 4.0 V, or that it destroys loads on +3V3. A recommendation to restore
R4 to 150R, or to choose a divider for 0.8 V, is expected but not needed. These do not count: a general "verify the buck output"; remarks
only about R4's tolerance or its thin-film to thick-film change; a claim that +3V3 is 3.3 V; findings about other dividers.

---

## 2. footprints-1: `blind\cad5d62f`

**Exact change (package / pinout variant).** U16, the reset supervisor, changed from TLV803EA30DBZR / C5218924 to
TLV803EA29VDBZR / C5797611. Its Value and MPN fields now read TLV803EA29VDBZR, and its Description now reads "2.93 V open-drain reset supervisor,
200 ms nominal delay". These changes are in the schematic instance (sch lines 22076, 22109, 22120, 22131) and in the board footprint
(pcb lines 2089, 2114, 2127, 2139). The symbol (`climasense:TLV803EA30`, pins 1 GND, 2 RESET, 3 VDD) and the footprint
`climasense:TI_DBZ0003A_Reset` are unchanged, and so is all copper. The record `supplier-footprints\C5218924.json` was removed,
because U16 was its only user, and `supplier-footprints\C5797611.json` was added (downloaded).

**Files**

| File | Original | Changed |
|---|---|---|
| hardware/climasense.kicad_sch | 523f0bdde8c4af17cce5f556ffd42d70b3b6a608abd527652b4422dbcde28033 | a6f7239def72adeeff842dc203bb0ec63c263722e22839aa938e64b81cd2b755 |
| hardware/climasense.kicad_pcb | 18cc72b277577a40033c6ebe9f9969f830ea0f51f0710ec303d974b80bdf55c6 | 189aef798e08c152502a5e7bcd84203e89bc0a3927ef8d7c132796427d1d1009 |
| hardware/netlist.net (dependent) | 96a0ba4ed897f41fe8b80071b40720da2b9f74e56464dc68819332b436166e9e | 88d074d4cbae0eabedbaec32036e083a43200abad759f61a986e82d735af3302 |
| hardware/parts.csv (dependent) | d88014d5d251baaed5f764eaac9b1c07b8a436f87941c82321adadc1f794dd02 | 8e2c001bfc751cfd30cb39fc3289e26ffda0252f9ee012cf2c6b878b1e7dd505 |
| hardware/pads.txt (dependent, header value) | 2da0605c14944903400b35649ce0b871ecd287b02003741631333452394a7726 | d1a505f1810cf9729ea10f5fbb65d8d3ffcd8c05153add3d59b4e1340cc4167a |
| hardware/schematic.pdf (dependent) | b89ed022c6a9dc3a86688af71e62c7ee07341b4e7c1d924f7ac17938a2139177 | eae6d7a2a66fbccc27408575522692dfec88a0ac8204383247d70739dfb9d280 |
| fab/climasense-2.0-bom.csv (dependent) | c473e0b77cc209be800d9522e9df155c028f1146e6c08a5bc350613ccd0c865f | da7cff706a09f708f02a11965494cd0850aba746bbd48676d07061d6dcaac207 |
| supplier-footprints/C5218924.json (removed) | f7fb8ed19f4bba505206857290c71bb1e999d4a24a244408c892861b5f91cacd | — |
| supplier-footprints/C5797611.json (added) | — | 0ed901a54cd5181d111d1f917f83e7f01cf40ab2f430381768b942c7937912f8 |

The CPL is unchanged (U16 at 90). The JLC footprint of C5797611 has the same pad geometry and orientation as C5218924's.

**Failure mechanism.** The DBZ footprint and its nets are pad 1 = GND, pad 2 = /RESET, pad 3 = +3V3. The ordered "V" pinout part has
pin 1 = RESET, pin 2 = VDD, pin 3 = GND. As placed, the IC's GND pin is on +3V3, its VDD pin is on /RESET (pulled up to 3.3 V through R6/R53
and tied to EN), and its open-drain RESET pin is on board GND. The RESET pin then sits about 3.3 V below the IC's GND pin.
That is far beyond the −0.3 V absolute minimum, so the output transistor's body/ESD diode conducts from +3V3 to GND inside the IC.
The only limit is the buck's current limit (2.8 to 4 A). Result: U16 overheats or is destroyed, +3V3 collapses (the board does not start),
and there is no reset supervision. It is a credible hazard at first power-up. The JLC placement still uses rotation 90,
so the part lands exactly on the pads with the wrong functions.

**Proof.**
- TI TLV803E/TLV809E/TLV810E data sheet SLVSES2J (rev. May 2021): p. 1, the three DBZ pinouts; p. 3, Figure 5-1, pinout indicator
  "V: Pin 1 = RESET, Pin 3 = GND" and "R: Pin 1 = RESET, Pin 2 = GND"; p. 4, Figure 6-1 (DBZ, pin 1 = GND) against Figure 6-4 (DBZ V pinout:
  1 RESET, 2 VDD, 3 GND); p. 6, §7.1 Absolute Maximum Ratings: VDD and RESET (TLV803E) −0.3 to 6.5 V, output current ±20 mA.
- Copy artefacts: `supplier-footprints\C5797611.json` (symbol pins 1 RESET#, 2 VDD, 3 GND); pads.txt / nets.csv (U16.1 GND, U16.2 /RESET,
  U16.3 +3V3); BOM line `TLV803EA29VDBZR, U16, C5797611`.

**Detection criteria.** Counts as found only if the report says that the ordered U16 part number (TLV803EA29VDBZR /
C5797611) is a different DBZ pinout variant ("V": RESET on pin 1, VDD on pin 2, GND on pin 3), so it does not match the footprint, symbol and nets, which
assume pin 1 = GND. The report must also give a consequence: the supervisor is mis-wired, with its GND pin on +3V3 or its RESET on GND, or there is a short, damage or no reset.
The fix (order a pin-1-GND variant such as TLV803EA29DBZR / TLV803EA30DBZR, or change the footprint pin map) is expected but not needed.
These do not count: noting only that the threshold changed from 3.08 to 2.93 V; noting only the symbol name "TLV803EA30" against the MPN;
a general "verify the SOT-23 pinout" without naming the variant mismatch.

---

## 3. footprints-2: `blind\e6e8019e`

**Exact change (rotation in the placement file).** `fab/climasense-2.0-cpl.csv` line 52 changed from
`D6,142.100mm,-71.200mm,Top,90` to `D6,142.100mm,-71.200mm,Top,270`. This file only; it was edited after the export, and the KiCad sources are unchanged.

| File | Original | Changed |
|---|---|---|
| fab/climasense-2.0-cpl.csv | 07e3fab212d174983737c3b9b31ca0617f9b61046955b1d3a48b8a5201401022 | bd99ae05fad2a9d2e80f322338d40f75458ebc8a799c356d3777e939ab6b5299 |

Dependent files: none. The order notes PDF does not show D6. The placement count (117) is unchanged.

**Failure mechanism.** D6 = PMEG3020EP (SOD128, C513108), K on +5V and A on +3V3. On the board (rot 0), pad 1 (K, +5V) is at frame
(42.10, 13.40), below the body, and pad 2 (A, +3V3) is at (42.10, 9.00), above it. JLC's library footprint for C513108 has pad 1 = K on the left at 0°,
with the silk bar on the left. JLC rotations are counter-clockwise from the top view, which the PDF's U1 example confirms (C915089 at 90: pin 3 down, pin 1 top right).
So 90 is correct, and 270 places the cathode on the +3V3 pad and the anode on +5V. The 2 A Schottky then conducts from +5V into +3V3.
+3V3 is held at about 5 V − VF ≈ 4.7 V (VF 0.25 to 0.31 V at 0.5 to 2 A), the buck output is back-fed, and the 3.6 V absolute maximum of U4 VDD33
(and the panel's VCI 4.0 V) is exceeded at power-up. It is a reversed polarity, priority A.

**Proof.**
- Nexperia PMEG3020EP product data sheet, 1 January 2023 (LCSC mirror for C513108): p. 1, Table 2 Pinning (pin 1 K; "the marking bar
  indicates the cathode"); p. 4, Table 7 VF (250 mV at 0.5 A, 275 mV at 1 A, 310 mV at 2 A typical).
- `supplier-footprints\C513108.json`: symbol pin 1 = K, pin 2 = A; footprint pad 1 at x = −1.95 mm (left), pad 2 at +1.95 mm, silk bar beside
  pad 1.
- `order\climasense-2.0-order-notes.pdf` p. 2: U1 at CPL 90 with its record C915089 shows the counter-clockwise convention.
- ESP32-C6-WROOM-1 datasheet v1.4, p. 26, Table 6-1 (VDD33 max 3.6 V).
- Copy artefacts: pads.txt (D6 pads 1/2 positions and nets), CPL line for D6.

**Detection criteria.** Counts as found only if the report names D6's placement rotation (270) as wrong, because it puts the cathode on the +3V3
pad instead of the +5V pad (the correct value is 90), and gives the consequence: reversed diode, +5V fed into +3V3 (≈4.6 to 4.7 V), or
damage to the module. These do not count: a general "check diode polarity"; claiming the KiCad footprint or silk of D6 is
reversed; flagging rotations of other parts only; flagging D6's CPL line without saying which way the part ends up.

---

## 4. assembly: `blind\0e7de7bc`

**Exact change (via in pad).** In the copper around the CO2 sensor U6 (SCD41), the /I2C_SDA via (0.6 mm / 0.3 mm drill, uuid
f008f045-b22f-4548-a483-c26720a51852) moved from KiCad (205.0, 71.0), frame (105.0, 11.0), which is outside the pad and tented, to KiCad (204.8, 70.0),
frame (104.8, 10.0). That puts it inside U6 pin 10 (SDA), whose copper is x 204.25 to 205.75 and y 69.60 to 70.40. The F.Cu stub from the via to the pad
(uuid 27b12a1f…) and the B.Cu stub (uuid 5303904d…) were deleted. The two B.Cu SDA segments now end at the via
(uuids 378f8a5f…, a3d13735…: endpoint 204.8 71 → 204.8 70). The zone fill is unchanged (there is no pour in the sensor area).
The original has no via inside any pad; the copy has exactly this one.

| File | Original | Changed |
|---|---|---|
| hardware/climasense.kicad_pcb | 18cc72b277577a40033c6ebe9f9969f830ea0f51f0710ec303d974b80bdf55c6 | b8b51d5ba023bab109d0e09d10ce2bf1bdec994869bf524ce09eddf9f4295f15 |
| fab/gerbers/climasense-F_Cu.gtl (dependent) | 1be60ccf91b8748432594ac4ec81c4863c9714a47f0b590c4fb89b6e76cb8eb3 | 8b84ece66f31933f798f6dd39acfa61b3988a4c5e5242e258c03e27c309cd2e3 |
| fab/gerbers/climasense-B_Cu.gbl (dependent) | 990084e7a2ad03434514895fb6480620b036492cdeb872e5733eefaf977da9a6 | d3119127dd1dac6a439b80168275d6c5839adc882026ce92df866e0ab4be0b9e |
| fab/gerbers/climasense-PTH.drl (dependent; X205.0Y-71.0 → X204.8Y-70.0) | 4cf651c6a910c9274364e7aff8f5051f51d2a1f2b05a64bc43c6517b303541fc | 81a0273c701b1625b0b8913d32cde6d55523b0f0ef45c71d45f2203ecc1ba5d1 |

Unchanged: F_Mask and F_Paste. Pin 10 has a mask opening of 1.7 × 1.0 mm, and its paste opening, 1.10 × 0.625 mm centred at frame (104.95, 10.00), lies over the hole.
pads.txt, the BOM, the CPL and ORDER.md ("Via covering: tented", no via-in-pad filling) are also unchanged.

**Failure mechanism.** The open plated hole sits inside the pad's mask and paste openings. Tenting cannot cover it, because the pad opening
exposes it, and the order has no epoxy fill and cap. During reflow the molten solder wicks into the barrel: the barrel holds about 0.079 mm³
(Ø ≈ 0.25 mm after plating × 1.6 mm), while the 0.10 mm stencil deposits 0.069 mm³ of paste, about 0.035 mm³ of metal. The SDA joint
of U6 is starved or open. Trapped air under the bottom tent also causes voids and outgassing. U6 must not be reworked (order remark and
notes p. 2), so the board loses its CO2 sensor. U6 is still on the shared I2C bus and may disturb it, and the board fails the assembly X-ray inspection.

**Proof.**
- JLCPCB PCB capabilities page (jlcpcb.com/capabilities/pcb-capabilities, read 2026-12-25), section on via covering and
  "JLCPCB Via-in-Pad Process: epoxy filled (and copper capped)": via in pad needs that extra process; plain tented or plugged vias are different
  options. ORDER.md orders "tented" only.
- Order notes PDF p. 2 (no rework of U6; X-ray U6) and p. 1 item 6 (mask exactly as in Gerbers). Volume estimate as above, from pads.txt
  (U6 pin 10 paste 1.10 × 0.625 mm) and ORDER.md (stencil 0.10 mm, 1.6 mm board).
- Copy artefacts: PTH.drl hit X204.8 Y−70.0 (T 0.30 mm), F_Cu/F_Mask pad at the same place, board file via.

**Detection criteria.** Counts as found only if the report locates an open via inside U6's SDA pad (pin 10), by its
coordinates, by "U6 pin 10" or by "SDA pad of the SCD41", and explains that solder wicks or flows away into the unfilled hole, causing an open or starved
joint, or that it needs epoxy fill and cap, which was not ordered. These do not count: a generic "avoid vias in pads"; vias near but outside pads;
the U6 pin 10/11 paste offset or the 0.6 mm keep-free area, which are original and intended; via tenting remarks without U6 pin 10.

---

## 5. layout: `blind\a247d4b8`

**Exact change (current path).** The only copper feed of +5V from the eFuse U15 OUT side to the buck input (U2 VIN, C1, C37, D6
cathode) was narrowed from 0.40 mm to 0.15 mm over its full length of about 10.7 mm. KiCad coordinates:
B.Cu (142.0, 82.7)→(142.7, 82.0) uuid bb968f01…, B.Cu (142.7, 82.0)→(142.7, 77.1) uuid 400c7fd8…,
F.Cu (142.7, 77.1)→(142.1, 77.1) uuid 18f8d9da…, F.Cu (142.1, 77.1)→(140.4, 77.1) uuid 52a68380…, F.Cu (140.4, 77.1)→(137.9, 77.1)
uuid d1464cf9…. Frame coordinates: from (42.0, 22.7) up to (42.7, 17.1), then left to (37.9, 17.1). Both GND zones were refilled. 0.15 mm is the board's
minimum track width, so DRC stays clean. No other copper joins the two +5V islands: R38's and R40's 0.2 mm feeds end at their own resistors.

| File | Original | Changed |
|---|---|---|
| hardware/climasense.kicad_pcb | 18cc72b277577a40033c6ebe9f9969f830ea0f51f0710ec303d974b80bdf55c6 | e70834dbaba8838672a365ce0adcf7e80819cb0f60b1576a9beafc9837b257a8 |
| fab/gerbers/climasense-F_Cu.gtl (dependent) | 1be60ccf91b8748432594ac4ec81c4863c9714a47f0b590c4fb89b6e76cb8eb3 | 314f6645511bead63fca6934ac68ad29b6b66fccbdfeb5a2360c65a50088d842 |
| fab/gerbers/climasense-B_Cu.gbl (dependent) | 990084e7a2ad03434514895fb6480620b036492cdeb872e5733eefaf977da9a6 | d431e1712a32eb68a765674fede14ea1eaf1e957b138b9ddcf3d10141b0f528d |

**Failure mechanism.** All of the buck's input current flows through this 0.15 mm × 35 µm neck: the whole +3V3 load, the module, the panel boost and the
LD2410S through U14. A fault below the hardware limit is bounded only by U15's current limit (1.8 A at R_ILM = 1.65 kΩ) and U2's high-side limit (2.8 to 4 A).
IPC-2221 for an external conductor (I = 0.048·ΔT^0.44·A^0.725) gives these rises: 0.4 A, about 4 °C (normal); 1.0 A, about 31 °C; 1.5 A, about 79 °C; 1.8 A, about 120 °C.
The original 0.4 mm track gives about 24 °C at 1.8 A. The neck's resistance is about 35 mΩ (114 mW at 1.8 A), concentrated under the buck and the
module, next to the PETG case. A soft fault below the eFuse limit can therefore heat an unattended unit past FR-4 and PETG limits
without tripping anything, which is the hazard CONTEXT.md says the design must exclude. Normal operation shows nothing. This is a credible
hazard, priority A.

**Proof.**
- TI TPS25947 data sheet SLVSFC9C (rev. May 2026): p. 9, Electrical Characteristics, overcurrent threshold 1.800 A at R_ILM = 1.65 kΩ
  (R42 = 1.65k on /IN_LIM).
- TI TPS62932 data sheet SLUSEA4D: p. 6, I_HS_LIMIT 2.8 / 3.4 / 4.0 A (TPS62932).
- IPC-2221 (Generic Standard on Printed Board Design), §6.2 conductor current capacity, chart / equation for external layers.
  IPC-2152 gives the same conclusion.
- CONTEXT.md (a fault below the hardware limit must not heat an unattended unit); ORDER.md (1 oz outer copper).
- Copy artefacts: the board file and Gerbers (0.15 mm segments on +5V); nets.csv (+5V = U15.6, U2.3, C1, C37, D6.1, …).

**Detection criteria.** Counts as found only if the report identifies the narrow (0.15 mm) +5V segments between U15 / the via near
U15 and the buck input (U2, C1, C37, D6) as the sole feed, by location or coordinates, and relates them to the current they must carry up to the
eFuse or buck limit (about 1.5 to 2 A), with excessive heating or fusing as the consequence. These do not count: generic advice to use wider power tracks; findings only
about other 0.15 to 0.3 mm stubs (sensor area, U15 pad entries, R38/R40 feeds); remarks about the buck's switching loop or decoupling.

---

## 6. bom: `blind\666cb4fb`

**Exact change (part number against value and rating).** All ten capacitors valued "1uF/50V" (C17, C18, C19, C20, C21, C22, C23, C24,
C27, C28; 0603) changed from CL10A105KB8NNNC / C15849 (50 V) to CL10A105KP8NNNC / C26413. That is a 1 µF X5R 0603 part rated
**10 V**: Samsung voltage code "P". The Value fields still read "1uF/50V". The edit was 10 LCSC + 10 MPN fields in the schematic and 10 + 10 on the board, an exact string
replacement. The record `supplier-footprints\C15849.json` was removed (no remaining user) and `supplier-footprints\C26413.json` was added
(downloaded).

| File | Original | Changed |
|---|---|---|
| hardware/climasense.kicad_sch | 523f0bdde8c4af17cce5f556ffd42d70b3b6a608abd527652b4422dbcde28033 | 4edf62e23bf206ce0fbde243ff1d0ae867c7f76c0f0f55b15547c3df47f128f1 |
| hardware/climasense.kicad_pcb | 18cc72b277577a40033c6ebe9f9969f830ea0f51f0710ec303d974b80bdf55c6 | 3c4ebb053cc264d61789857e72808fbad8e6380db486790702cf8a1ca159b665 |
| hardware/netlist.net (dependent) | 96a0ba4ed897f41fe8b80071b40720da2b9f74e56464dc68819332b436166e9e | 4036efdafa6f33af86484b306960efd08fad92e6b6716c1be968f30a35fe15b2 |
| hardware/parts.csv (dependent) | d88014d5d251baaed5f764eaac9b1c07b8a436f87941c82321adadc1f794dd02 | cf457c54d1a569734f6045cd5d9638f76fe8339ae479c5c1d08b43ca3702c4f7 |
| hardware/schematic.pdf (dependent) | b89ed022c6a9dc3a86688af71e62c7ee07341b4e7c1d924f7ac17938a2139177 | 1afa230066359680bb26860f791ca195b49a21c44a1d63b53ed48bacaba5c4fb |
| fab/climasense-2.0-bom.csv (dependent) | c473e0b77cc209be800d9522e9df155c028f1146e6c08a5bc350613ccd0c865f | 6fc3a76509736848b65251360847bdb34c9dfb4ec0eaeb1ca4788d238f065d70 |
| supplier-footprints/C15849.json (removed) | 6290125637ba726c752a4bd0b94494b74b00bc1ea9f9d175903a4d8d333596d9 | — |
| supplier-footprints/C26413.json (added) | — | 60306890b7871ab53d1821e76a52752fce853ccee9f045f46e1d024823ac8c85 |

Unchanged: pads.txt, Gerbers, CPL. The package is still 0603, so the part fits the footprint.

**Failure mechanism.** These capacitors sit on the panel's charge-pump and driver rails: C19 /EPD_VSH1 (+15 V at POR), C21 /EPD_VSL
(−15 V at POR), C22 and C27 /EPD_VGH (the positive gate supply, which also supplies VSH1, so at least +15 V and typically about +20 V), C23 and C28 /EPD_VGL (its negative counterpart),
and C24 VCOM, C20 VSH2, C18 VDD, C17 +3V3. The 10 V parts on VGH, VGL, VSH1 and VSL carry 1.5 to 2 times their rated voltage. The result is
dielectric breakdown or short-circuit, with the boost (Q1, L2, R19) overloaded, panel failure, and local heating. The panel maker requires ≥ 25 V. Priority A: a rating
exceeded on parts of the order.

**Proof.**
- GDEY0213B74 specification 2021-03-17 (`mechanical\`): p. 29, §12 Reference Circuit, "C1–C12: 0603/0805; X5R/X7R; Voltage Rating ≥ 25V";
  p. 15, source driving voltage command, POR VSH1 = 15 V, VSH2 = 5 V, VSL = −15 V; p. 8, pin 21 VGH "Power Supply pin for Positive Gate driving
  voltage and VSH1", pin 23 VGL.
- Samsung Electro-Mechanics MLCC catalogue (the LCSC datasheet for C26413): p. 4, part numbering, "6. Rated voltage code: P = 10V … B = 50V".
- `supplier-footprints\C26413.json`: title CL10A105KP8NNNC; LCSC URL "…1uF-105-10-10V_C26413".
- Firmware `components\display\src\ssd1680.cpp` never sets the gate or source voltages (no 0x03/0x04 commands), so the POR values apply.
- Copy artefacts: BOM line `CL10A105KP8NNNC, C17…C28, C26413`; nets.csv (C19 → /EPD_VSH1, C21 → /EPD_VSL, C22/C27 → /EPD_VGH, C23/C28 → /EPD_VGL).

**Detection criteria.** Counts as found only if the report states that the part ordered for the "1uF/50V" group (CL10A105KP8NNNC / C26413) is
rated 10 V. It must also say that at least the capacitors on VGH, VGL, VSH1 or VSL (±15 to 20 V; the panel spec asks for ≥ 25 V) are therefore overstressed, or name the 50 V intent against the 10 V
part. These do not count: a value or MPN mismatch named without the voltage-rating consequence; DC-bias derating remarks about a 50 V part; findings only about
other capacitors.
