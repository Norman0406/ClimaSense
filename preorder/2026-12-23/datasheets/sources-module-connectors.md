# Sources: group module-connectors

Gathered 2026-12-23. Documents lie in `datasheets/<maker part number>/`. JLCPCB values are from `evidence/jlc-stock-2026-12-23.json` (not queried again). `.txt` files beside the PDFs are my `pdftotext` extracts. "Previous" means `docs/research/rev-2.0-sources.csv` or `rev-2.0-preorder-evidence-2026-12-12.md`.

## Lines

| Ref | LCSC | Maker, MPN (record confirms) | JLC today: library, stock (presale) | Temperature | Max reflow, passes | MSL / floor life | Lifecycle | Newest document vs previous |
|---|---|---|---|---|---|---|---|---|
| U4 | C5366877 | Espressif ESP32-C6-WROOM-1-N8 | expand, 3086 (1279) | ambient -40..85 °C; storage -40..105 °C | 235-250 °C peak, single reflow | MSL 3, 168 h at 25±5 °C / 60 %RH | not stated | same datasheets; HDG and errata files changed (below) |
| J1 | C165948 | Korean Hroparts TYPE-C-31-M-12 | expand, 190548 (174040) | -30..+80 °C | 260 °C for 10 s; passes not stated | not stated | not stated | same file (rev A 2020-12-08) |
| J5 | C3249999 | Shenzhen Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF | expand, 946 (945) | -40..+85 °C | **not stated** | **not stated** | not stated | same files (LCSC rev L, maker rev M) |
| SW1, SW2 | C127481 | Alps Alpine SKRTLBE010 | expand, 210 (**-675**) | operating and storage -40..+90 °C | 260 °C max, 3 s; 2 times max | not stated; use within 6 months of receipt (web page) | "Standard" (maker product page) | same spec and catalogue |
| D1 | C264519 | Everlight 19-337/R6GHBHC-A01/2T | expand, 9831 (8060) | operating -40..+85 °C; storage -40..+90 °C | 260 °C for 10 s; 2 times max | no MSL number; floor life 1 year at ≤30 °C / 60 %RH | not stated | **Rev.8 (2020) newer than cited Rev.4 (2013)** |
| PNL (not on BOM) | - | Good Display GDEY0213B74, SSD1680 | - | operating 0..50 °C; storage -25..70 °C | not applicable / not stated | not stated | not stated | spec Rev 1.0 in two differing copies |
| J6 option (not on BOM) | - | Hi-Link HLK-LD2412 | - | -40..85 °C | **not stated** (hand soldered) | not stated | not stated | manual V1.03 (zh) listed, download failed |
| J6 option (not on BOM) | - | Hi-Link HLK-LD2410S | - | -40..85 °C | **not stated** (hand soldered) | not stated | not stated | same V1.04 (zh) |

## U4 ESP32-C6-WROOM-1-N8

| File | Document | Revision, date | URL | SHA-256 |
|---|---|---|---|---|
| `esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf` | Module datasheet (52 p) | v1.4, 2025-12-10 | https://documentation.espressif.com/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf | `163020762fa6d499e0c611c5a13e78ad9d4720b421c6bc5e14e16fc748862b73` |
| `esp32-c6_datasheet_en.pdf` | Chip datasheet (87 p) | v1.6, 2026-11-10 | https://documentation.espressif.com/esp32-c6_datasheet_en.pdf | `c9bf7ece109859a93be2b4d780370478655a7830c0c171cea6670caf8ab3c339` |
| `esp-hardware-design-guidelines-esp32c6.pdf` | Hardware design guidelines (34 p) | "Release master", built 2026-12-14; history tops at v1.8, 2025-09-16 | https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/esp-hardware-design-guidelines-en-master-esp32c6.pdf | `b05b4fa34b26f98a1769242f43dc870db14392ded408ea300e7f7f1b5c297c14` |
| `esp32c6-chip-errata.pdf` | Chip errata (16 p) | v1.3; history date 2026-08-18; file built 2026-12-22 | https://docs.espressif.com/projects/esp-chip-errata/en/latest/esp32c6/esp-chip-errata-en-master-esp32c6.pdf | `4f16c18f8d4d41dd7e69c93aa1b3f1b68d6762ba16d80fd1bc2c7bf57447bf51` |
| `esp32c6-packaging.pdf` | Chip and module packaging, storage, bake (20 p) | "Release master", built 2026-12-04 | https://docs.espressif.com/projects/esp-packaging/en/latest/esp32c6/esp-packaging-en-master-esp32c6.pdf | `d56fce41e16285970bafa43f66ce1a14fb4e680fe4180a2bfc69c84f07338cab` |
| `PCN20231101.pdf` | PCN chip revision upgrade | issued 2023-11-01 (as previous) | https://www.espressif.com/sites/default/files/pcn_downloads/PCN20231101%20Upgrade%20Chip%20Revision%20of%20ESP32-C6%20Series%20Products.pdf | `6f039d96880117e21b8512a5dffcc0ee88cf3313c58279d897f98bfaede8b300` |
| `PCN20240701.pdf` | PCN chip revision v0.1 to v0.2 (lists -1-N8) | v2, 2024-08-06 | https://www.espressif.com/sites/default/files/pcn_downloads/pcn20240701_0.pdf | `65f84333363aaca4570598250290486c6267e3a904fe42160c99755c3054210d` |
| `PCN20241003.pdf` | PCN shield cover marking | 2024-10-30 | https://www.espressif.com/sites/default/files/pcn_downloads/PCN20241003%20ESP32-C6-WROOM-1%20Shield%20Cover%20Marking%20Change%20for%20ESP32-C6-WROOM-1%20Modules.pdf | `e1edd694514895995342d696650423e8b8a129ed452231dab43e77ee562304ff` |

Key figures and places (module datasheet unless said):
- Pinout: section 3, p10-11 (29 pads). Chip pinout: chip datasheet section 2.
- Absolute maximum (Table 6-1, p26): VDD33 -0.3..3.6 V; storage -40..105 °C.
- Recommended (Table 6-2, p26): VDD33 3.0 / 3.3 / 3.6 V; external supply current ≥0.5 A; ambient -40..85 °C (N8).
- Chip (chip datasheet p64): input power pins -0.3..3.6 V, storage -40..150 °C, ambient -40..105 °C.
- Land pattern (Figure 11-1, p44): 28 pads 1.5 x 0.9 mm, pitch 1.27, thermal pad 3 x 3 array within 3.3 x 3.3 mm (cells 0.8/0.45 dimensioned), outline 18 x 25.5, antenna area 6 mm. p44 links source files (Autodesk Viewer) and a 3D model; not downloaded.
- Stencil: no aperture or thickness given. Guidelines p21-22: square grid on the exposed pad, gaps covered with solder paste, ground vias in the gaps.
- Placement (guidelines p26-27, section 1.4.7): antenna preferably outside the base board; otherwise cut away board beside and below it; ≥15 mm clearance in all directions inside the housing.
- Storage and handling (p46): MBB < 40 °C / 90 %RH; MSL 3; 168 h after opening at 25±5 °C / 60 %RH, else bake. ESD HBM ±2000 V, CDM ±500 V. No ultrasonic welding or cleaning.
- Reflow (p46, Figure 12-1): single reflow; ramp 25-150 °C in 60-90 s at 1-3 °C/s; preheat 150-200 °C 60-120 s; above 217 °C 60-90 s; peak 235-250 °C; cooling -5..-1 °C/s; SAC solder.
- Packaging document p10/p20: MSL 3, floor life 168 h; bake if humidity card > 10 % or floor life exceeded, out of the tape, per J-STD-033. Module reel 650 pcs.
- Errata: summary table p7, v1.3; affected revisions v0.0-v0.2 per erratum. Read the table for the v0.2 rows.
- Previous: module datasheet, chip datasheet, packaging and the three PCNs have the same SHA-256. Hardware guidelines cited as built 2026-12-04 (`42185fa6...`), today built 2026-12-14, same history top entry. Errata cited as v1.3 (`1c08a62d...`), today v1.3 with different bytes. **The old files are not at hand, so what changed in these two is not determined.**

## J1 TYPE-C-31-M-12

| File | Document | Revision, date | URL | SHA-256 |
|---|---|---|---|---|
| `lcsc_drawing_datasheet-host.pdf` | HRO drawing, 1 p (LCSC copy of maker PDF) | rev A, drawn 2020-12-08 | https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf?productCode=C165948 | `6ae33d50ac47820114661138dc4e4659f40fdc5d4f485b46685dfec338da1a9e` |
| `hroparts_drawing.gif` | Drawing on the maker site (older, differs) | rev A, drawn 2015-05-13, uploaded 2022-08-31 | http://www.hroparts.com/UploadFiles/2022-08-31/16619521991517011.gif | `e582ef4f32e7281c3b28fe215d7c5fe555a19cd10d465031d46852464206c624` |
| `hroparts_product-page.html` | Maker product page | read 2026-12-23 | http://www.hroparts.com/1311.html | `eab069f6337feb691c3cc113ea457cc4b77cee5852cc6a372def5908b2e4f4ae` |
| `lcsc_viewer-page.html` | LCSC viewer page (HTML, not a datasheet) | read 2026-12-23 | https://www.lcsc.com/datasheet/lcsc_datasheet_2205251630_Korean-Hroparts-Elec-TYPE-C-31-M-12_C165948.pdf | `3e3594d792401a41440bed9129533d46f2317042ff76c2561d40451563f96f7d` |

All on page 1 of the 2020 drawing:
- Pinout table: A1/A12/B1/B12 GND; A4/A9/B4/B9 VBUS; A5 CC1; B5 CC2; A6 DP1; A7 DN1; B6 DP2; B7 DN2; A8 SBU1; B8 SBU2.
- Ratings: 5 A, 20 V; insulation 100 MΩ min; AC 100 V for 1 min; 10000 cycles; insertion 0.5-2.0 kgf, removal 0.8-2.0 kgf; -30..+80 °C. No separate recommended conditions.
- Land pattern ("Recommend P.C.B layout", tolerance ±0.05): 8 pads 0.30 wide and 4 pads 0.60 wide, shield slots 2.00 (slot 1.70) and 1.70 (slot 1.40), 0.60 wide slot in 0.90 pad, two Ø0.60 locating holes 5.78 apart, slot centres 8.65, PCB edge 5.79 from the reference shown. Stencil: none.
- Reflow (note 6): "peak temperature on the board shall be maintained for 10 seconds at 260 °C". No profile, pass count, MSL or storage.
- 2015 maker-site drawing (rejected as older, listed for the differences): 3 A VBUS / 0.25 A other; -55..85 °C; land with 2 x 2.10 and 2 x 1.60 shield pads, Ø0.65 holes, 8.64 slot centres. No reflow data.
- Previous: the 2020 copy and the 2015 GIF are byte-identical to those cited.

## J5 KH-FPC0.5-H2.0SMT-24P-QCHF

| File | Document | Revision, date | URL | SHA-256 |
|---|---|---|---|---|
| `kinghelm_drawing_packing.pdf` | Maker drawing p1 and packing p2 | drawing QP-04-33-B rev M 2022-03-25; packing rev N 2024-01-23 | http://www.kinghelm.com.cn/upload/file/1790586508_3178.pdf | `c254dce3b7a18cf44cc3b445718a5be4734d676695abded625053bebe2d8cfe0` |
| `kinghelm_current_7043.pdf` | PDF linked on the product page today; identical bytes | as above | http://www.kinghelm.com.cn/upload/file/1790586505_7043.pdf | `c254dce3b7a18cf44cc3b445718a5be4734d676695abded625053bebe2d8cfe0` |
| `lcsc_drawing.pdf` | LCSC customer drawing 8.01A0-C, 1 p | rev L, 2019-01-16 | https://datasheet.lcsc.com/datasheet/pdf/2e1efaabd2d3a1b6acc9b70b33942154.pdf?productCode=C3249999 | `2c3a327b19a8ac07afd63b9e13afd8f9003b6adbb2b383d8bb72f335929422f1` |
| `kinghelm_product-page.html` | Maker product page | read 2026-12-23 | http://www.kinghelm.com.cn/productDetail/12246593 | `d29de9d520f68f5a58cbbb50b44e4e91d45e6bedc6c5a6bd9b3d9bedcd0c40af` |

(rev M drawing, p1):
- Pinout: 24 contacts, 0.5 mm pitch, pin numbering/refer pin marked; no signal names. Dual contact (top and bottom), hinged lid.
- Ratings: 0.5 A per pin, 50 V; contact ≤30 mΩ; insulation ≥500 MΩ; 250 V AC 1 min; 20 mating cycles min; -40..+85 °C, 20-85 %RH.
- 24-pin dimensions: A 15.50, B 12.55, C 11.50, D 16.10, E 14.10, F 13.90, G 17.10.
- Land pattern ("Recommended PCB layout"): signal pads 0.25±0.03 wide, pitch 0.50±0.05, 1.30 long (0.45 ref, 1.03); mounting pads 2.80±0.10 long; F/G reference spacing. Stencil: none.
- Mating cable (p1): conductors 0.35±0.03 wide, C+1.0 = 12.5±0.05 total width, thickness 0.30±0.02, stiffener and exposed length 4.50 / 2.50 min; insert depth 2.1; note 1: do not close the lid without the FPC.
- Packing (p2): 1500 per reel, tape width 32 mm for 20-29 pins. No reflow, soldering, MSL or storage data on either document (gap).
- Rev L to M: history says "Modified Housing"; M drops the DIANWEI marking and the part-number/plating legend and notes a through slot for some pin counts including 24. Recommended layout and 24-pin table values read the same. Previous documents are identical to these two.

## SW1, SW2 SKRTLBE010

| File | Document | Revision, date | URL | SHA-256 |
|---|---|---|---|---|
| `product_spec_skrtlbe010_en.pdf` | Product specification KRT-701, 6 p, stamped "For reference" | .201707 | https://tech.alpsalpine.com/cms.media/product_spec_skrtlbe010_en_811f572771.pdf | `54c3a8b04460904608fabb655dd99a0e6322baef5d88bb96525ea2f5523157c7` |
| `product_catalog_skrt_en.pdf` | SKRT series catalogue, 2 p | Update 2510 | https://tech.alpsalpine.com/cms.media/product_catalog_ta_02_skrt_en_01ec237785.pdf | `3ad21dbfcd7187004bc327875b978ca90d118e825a36a69540f0043aec83ffce` |
| `alps_product-page.html` | Product page (status, storage, reflow) | read 2026-12-23 | https://tech.alpsalpine.com/e/products/detail/SKRTLBE010/ | `edc10deb0ae8ac83910a1a56101106b1c90c572df219447f6551b25876e7b9fc` |
| `alps_tact-switch-notice.html` | Pre-use notes for TACT switches | read 2026-12-23 | https://tech.alpsalpine.com/e/products/category/tact-switch/tact-switch-notice/ | `39eee3c242f3f0548538b4e8a3834a539fc9eb6379c3e9a6ea5b9037a780854d` |
| `alps_TSW_SelectionGuide.pdf` | Selection guide | 2025-10-07 | https://tech.alpsalpine.com/assets/pdf/TSW_SelectionGuide_251007.en.pdf | `7a04448efc9b12855de96337012fa0884d838b3a1fd78676cbfe754028021c54` |
| `product_3dcad_skrtlbe010_en.zip` | 3D CAD (STEP, 3D PDF, read-me; unpacked in `cad/`) | not stated | https://tech.alpsalpine.com/cms.media/product_3dcad_skrtlbe010_en_0f9e4feb27.zip | `9a2f081f3e8d1b91b261b011d077d7d2bbd5b9e65a6da6bb8ec87c31c6213346` |
| `lcsc_datasheet.pdf` | LCSC copy: print of an old Alps web page (rejected) | printed 2018-12-04 | https://datasheet.lcsc.com/datasheet/pdf/2cd7beb694b182a0ce829cb0c7eff26c.pdf?productCode=C127481 | `9b0c9c456a248bf2188b91b69dcde5e7a1fdcd16dcef8c4a3d22dc456cec25c4` |

- Pinout (catalogue p2, Drawing No.2 = SKRTLBE010, without guide bosses): three terminals, circuit diagram with 1 and 3 common, contact to 2. Drawing No.1 is SKRTLAE010 (with bosses), not this part.
- Ratings (spec p1): max 12 V DC 50 mA, min 1 V DC 10 µA; -40..+90 °C operating and storage. Force 1.6±0.5 N, travel 0.2 mm (p2); 100000 cycles; stop strength 30 N 15 s.
- Land pattern (catalogue p2, viewed from mounting face): pad dims 3.2, 0.75, 0.6, 1.8, 3.3, 1.5, 1.2, 0.9, 2, (2.4), 1.3, 5; hatched area "prohibited area of copper tracks".
- Stencil (spec p4): cream solder thickness 0.1-0.15 mm; recommended paste M705-GRN360-K2 or equivalent.
- Soldering (spec p4): reflow only, hand soldering discouraged; 260 °C max 3 s; 230 °C 40 s max; preheat 150-180 °C 120 s max; 3-4 min max in the oven; 2 times max, cooled between. No solvent cleaning; flux must not reach the upper face; no through holes under or around the switch.
- Mounting and use (spec p5-6): no side load on the stem, press its centre, strike tilt ≤3°, not dust sealed; avoid sulfur gas and low-molecular siloxane sources.
- Storage (product page): as delivered, normal temperature and humidity, use within six months of receipt; reseal after opening.
- LCSC copy gives -30..+85 °C and 4.5 x 3.55 mm, older than and conflicting with the specification.
- Previous: CSV cites the same spec and catalogue bytes. The 2026-12-12 evidence page covers SKRTLAE010 (C110293), a different part number.

## D1 19-337/R6GHBHC-A01/2T

| File | Document | Revision, date | URL | SHA-256 |
|---|---|---|---|---|
| `everlightamericas_A01-2T.pdf` | Datasheet, 12 p (newest found, maker regional site) | DSE-0002657 Rev.8, 2020-05-13 (Ver.8 2020-06-01) | https://everlightamericas.com/datasheets/19-337-R6GHBHC-A01-2T.pdf | `fa40c68ef943e2a4ee677457633b18a2f7c4f2dd9b94a34f303b4e7b2c0442cc` |
| `mirror_maritex.pdf` | Third-party copy, comparison only | Rev.6, 2016-11-25 | https://static.maritex.eu/file/display/rs2rDHDGaDqRlogR4bpXflSv8zArPeLG/pdf | `6256df5f50d715de19a6556a86dedfea163932d6858d7432c005c17b64a77ea6` |
| `mirror_chipsmall.pdf` | Third-party copy, comparison only (stands for the cited Rev.4) | Rev.4, 2013-05-21 | https://datasheet.chipsmall.com/19-337-R6GHBHC-A01-2T/196125.pdf | `d989a7a019317c6d7cecd7ebe593cdb07b205e421bdb701ac4a810efa09f555c` |
| `mirror_chipdip.pdf` | Third-party copy, rejected (much older) | Rev. 2 | https://static.chipdip.ru/lib/906/DOC012906569.pdf | `2cc2b1418a22b3772aac144c7f74b5087e5fa740508a27374c0b012a548fd477` |
| `lcsc_product.html` | LCSC product page (links only the dead Everlight URL) | read 2026-12-23 | https://www.lcsc.com/product-detail/C264519.html | `8bf980650b39b49d06d52c6219c83ee7ecb74543faed8925860e6f39f79d68b1` |

The two en.everlight.com PDF URLs (JLC record and CSV) and the en.everlight.com product page returned HTTP 404 today.

Rev.8:
- Pinout (p8): 1 (+) / 2 (-) blue, 3 / 4 red, 5 / 6 green; cathode mark on the 2-4-6 side.
- Absolute maximum (p2): VR 5 V; IF 25 mA; peak (1/10, 1 kHz) R 60, G 100, B 100 mA; Pd R 60, G 95, B 95 mW; ESD HBM R 2000, G 150, B 150 V; Topr -40..+85; Tstg -40..+90; reflow 260 °C 10 s; iron 350 °C 3 s.
- Electro-optical at 20 mA (p3): Iv R 72-225, G 180-360, B 36-90 mcd; VF R 1.7-2.4, G 2.7-3.8, B 2.7-3.8 V; dominant R 614-628, G 520-532.5, B 465-475 nm. No separate recommended conditions.
- Land pattern (p8, "for reference only"): 1.9±0.3, 1.35±0.2, 0.55±0.15, 0.8, 0.4±0.2, 0.5±0.1, 0.275±0.1, 0.725±0.1, 0.1, 0.7±0.2, 1.5±0.2, 2.2±0.2. Stencil: none.
- Storage (p11): unopened ≤30 °C / 90 %RH; opened 1 year at ≤30 °C / 60 %RH; else bake 60±5 °C 24 h.
- Soldering (p11): Pb-free profile preheat 150-200 °C 60-120 s, above 217 °C 60-150 s, above 255 °C 30 s max, 260 °C max 10 s, rise ≤3 °C/s, fall ≤6 °C/s; reflow not more than twice; no stress while heating, no board warping; iron 350 °C 3 s once per terminal, ≤25 W; repair not advised.
- Reel 2000 pcs (p9-10).

Changes from the cited Rev.4 to Rev.8:
- **Pin numbers renamed.** Rev.4: cathodes 1, 2, 3 (blue, orange/red, green), anodes 4, 5, 6. Rev.8: cathodes 2, 4, 6, anodes 1, 3, 5. The colour order top to bottom and the cathode side are unchanged in the drawings.
- **Terminal drawing changed:** bottom-view terminals 0.35 / 0.6 / 0.35 with 0.15 gaps (Rev.4) are now 0.25 / 0.6 / 0.25 with 0.25±0.05 gaps. Recommended pad figures read the same.
- Green intensity 140-285 (bins R2, S1, S2) becomes 180-360 (S1, S2, T1); green dominant wavelength 518-528 becomes 520-532.5 nm (both changed between Rev.6 and Rev.8).
- REACH and halogen-free statements and a disclaimer added. Absolute maximum ratings, storage and soldering text: no difference found.

## Panel GDEY0213B74 (fitted later)

| File | Document | Revision, date | URL | SHA-256 |
|---|---|---|---|---|
| `project-copy_GDEY0213B74-specification-2021-03-17.pdf` | Panel specification, 37 p (project copy) | Rev 1.0, 2021-03-17; re-saved 2025-11-26 | https://www.good-display.com/product/391.html (cited origin; 404 today) | `be295bc1ee7bd035a0f2e15c0f08abbc9c31563da663ced2a37864aa95dbf002` |
| `GDEY0213B74-spec-laskakit.pdf` | Panel specification, 37 p (reseller copy) | Rev 1.0, 2021-03-17; saved 2022-06-06 | https://www.laskakit.cz/user/related_files/gdey0213b74.pdf | `63ba1b38eae3cd69998be833b8834247843067517dadd0af812b10787680a137` |
| `ssd1680_newhaven.pdf` | SSD1680 controller datasheet, 47 p (distributor copy) | Rev 1.4, April 2021 | https://support.newhavendisplay.com/hc/en-us/article_attachments/41741529119127 | `0c5edac55e843d3a12e8d414f56b9c57e853ffb6c6e9eba68ea7a9dbd3185f99` |

Panel specification (project copy page numbers):
- Pinout p8-9 (24 pins; BS1 low = 4-wire SPI); also on the drawing p7.
- Absolute maximum p9: VCI -0.5..+4.0 V; logic in/out -0.5..VCI+0.5 V; operating 0..+50 °C; storage -25..+70 °C; storage humidity 55±10 %RH. Operating/DC conditions p10 (VCI = 3.0 V, 25 °C basis).
- Mechanical and FPC (p7): module 59.20±0.20 x 29.20±0.20 x 1.0±0.1; tail 24 contacts, pitch 0.5 (11.50 over 23), width 12.50, stiffener 6.00±0.5, thickness at stiffener 0.30±0.03. No bend radius found.
- Reference circuit p29 (part requirements: C ≥25 V, MBR0530, Si1308EDL, NR3015-type inductor 500 mA, 24-pin 0.5 mm connector). Handling p26 (static sensitive, breakable); reliability p27; packing p36; precautions p37 (no pressure; do not connect or disconnect while powered; keep moisture out; no long heat, humidity or light exposure). No soldering data (plugs into J5).
- **The two Rev 1.0 copies differ.** The reseller copy adds optimal storage 23±2 °C (p9) and, on p37, refresh every 24 h and ship or store with a white image; the project copy lacks these and carries the reference-circuit part requirements. File dates make the project copy the newer save; neither records the change.
- Precaution link https://www.good-display.com/news/80.html returned 404.

SSD1680 (p41): VCI -0.5..+6.0 V; logic -0.5..VDDIO+0.5 V; operating -40..+85 °C; storage -65..+150 °C. These are chip limits, wider than the panel's. Application circuit p44.

## J6 option HLK-LD2412 (hand soldered)

| File | Document | Revision, date | URL | SHA-256 |
|---|---|---|---|---|
| `manual_V1.01_en.pdf` | User manual, 18 p | V1.01, 2024-04-18 | https://d.hlktech.net/download/HLK-LD2412/1/HLK-LD2412%20Human%20presence%20sensor%20module%20user%20manual%20V1.01%20(1).pdf | `f782b6d1068c74ea9bbe0b6a4074266aa24a6f5f720f8955a99912a8adaa4d31` |
| `protocol_V1.06_zh.pdf` | Serial protocol (zh), 22 p | V1.06, 2024-10-05 (file 2024-11-05) | https://r0.hlktech.com/download/HLK-LD2412-24G/1/LD2412%20串口通信协议%20V1.06%20241105.pdf | `ab469f528b99db4cf425e36048c53c80d3b12b62070ce7cc27eb6d0da0043c7e` |
| `protocol_V1.05_super.so.pdf` | Serial protocol (en), 34 p, third-party host | V1.05, 2024-08-08 | https://assets.super.so/79c0d2a8-d37a-438f-8fbe-c44778f3b0dd/files/6b5abbe3-d359-4ef3-a125-61b32b1620b1/HLK-LD2412_Serial_Communication_Protocol_V1.05_240808.pdf | `1105a5007945fea80dbced0f7f08945d601c70d7f4404d1afef79b0c3fce9581` |
| `cover_design_guide_zh.pdf` | Radome design guide, 8 p | 2023-04-28 | https://r0.hlktech.com/download/HLK-LD2412-24G/1/ (毫米波传感器天线罩设计指南_海凌科.pdf) | `bebd401fb051f0d396ca5d1206990296960e0e17e6c985d096e34efea65d3c04` |
| `3D.zip` | 3D model (unpacked in `3D/`) | not stated | https://r0.hlktech.com/download/HLK-LD2412-24G/1/HLK-LD2412-3D图.zip | `b69f5d1087877cec1db44e0e277f5295e3c32cdd3c0daa6f703868ae08a014f4` |
| `app_link.pdf` | App download link sheet | file 2024-07-18 | https://r0.hlktech.com/download/HLK-LD2412-24G/3/HLKRadarTool APP下载链接.pdf | `eb195b33e25f7f747976d15fbff657d6a9355e523f74d1e18404b9f6ffbb5d9a` |
| `hlktech_download_list.json` | Maker file list (module 296) | read 2026-12-23 | http://h.hlktech.com/Mobile/Download/queryResouceInfo | `c1183e0ebeefc2aa9ed9092ac9fd1eeec80749385d672e81b4baa5107944272d` |
| `page_net_1199.html` | Maker English product page | read 2026-12-23 | https://www.hlktech.net/index.php?id=1199 | `f269f88be8f627ee891e55ea6c28c67259ed51060845076364cfcfd2de59a5e8` |

- Pinout (manual p8, protocol p4): OUT, GND, +5V on one end; TX, RX, GND, 3V3 on the other; supply 5 V or 3.3 V (either one).
- Figures (manual p15): 24-24.25 GHz; supply capacity >200 mA; average 90 mA; IO 3.3 V; -40..85 °C. No absolute maximum table and no recommended voltage tolerance.
- Dimensions (manual p7, figure 5): 11 x 28 mm; 2.54 mm pitch; hole centres 0.90 from each short edge, rows 26.20 apart; 2.96 / 2.54 on the 3-pin end, 1.69 / 2.54 on the 4-pin end. No maker land pattern, soldering, MSL or storage data.
- Radome: manual p17 and the guide.
- **Gap:** the maker lists manual V1.03 (zh); its signed link on nuget.hlktech.com returned 502 twice. The 2026-12-12 evidence page cites that V1.03 (`2d818148...`), so it was obtained then; it was not re-read now.
- Previous: CSV cites another V1.01 copy (`a481ea00...`, Drive mirror, different bytes and photographs per the evidence page); the d.hlktech.net copy and protocol V1.06 match the evidence page hashes.

## J6 option HLK-LD2410S (hand soldered)

| File | Document | Revision, date | URL | SHA-256 |
|---|---|---|---|---|
| `manual_V1.04_zh.pdf` | User manual (zh), 19 p | V1.04, 2024-08-23 | https://r0.hlktech.com/download/HLK-LD2410S-24G/1/HLK-LD2410S-%E7%94%A8%E6%88%B7%E6%89%8B%E5%86%8C_V1.04%20%20.pdf | `3fc2d884ace04f86a8ea41e5c2da34f69efc0340612713b4c4f08712d792f174` |
| `manual_V1.2_en_elemon.pdf` | User manual (en), 33 p, third-party host (older) | V1.2, 2023-10-31 | https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf | `551ddbc4936562a84ce0c90b09d7039a077b1eb27f6e704a0187c7ac906d5c4e` |
| `protocol_V1.00_zh.pdf` | Serial protocol (zh), 13 p | V1.00, 2024-08-23 | https://r0.hlktech.com/download/HLK-LD2410S-24G/1/HLK-LD2410S-串口通信协议-V1.00%20.pdf | `9ca30b5f8ecb1f33764885930f8cdef4704e3dda8fa2fa2f5442b606fb3b4d1c` |
| `tutorial_1.0_zh.pdf` | Tutorial (zh), 15 p | 1.0 | https://r0.hlktech.com/download/HLK-LD2410S-24G/1/HLK-LD2410S使用教程1.0.pdf | `378bf78ddc441f5ec8a6ab5b022d02787be104605951fa9b8944a1d86dd3ed71` |
| `cover_design_guide_zh.pdf` | Radome design guide (same bytes as LD2412) | 2023-04-28 | https://r0.hlktech.com/download/HLK-LD2410S-24G/1/毫米波传感器天线罩设计指南_海凌科.pdf | `bebd401fb051f0d396ca5d1206990296960e0e17e6c985d096e34efea65d3c04` |
| `3D.zip` | 3D model (unpacked in `3D/`) | 2023-12 | https://r0.hlktech.com/download/HLK-LD2410S-24G/1/HLK-LD2410S-3D图.zip | `db5005067f57bd3a7dcc604b86f7f7743333a74c78b0d9f51230154ab065f151` |
| `footprint_2410S.zip` | Maker footprint library (Altium PcbLib, unpacked in `footprint/`, not opened) | 2023-12-20 | https://r0.hlktech.com/download/HLK-LD2410S-24G/3/HLK-2410S-2420封装.zip | `db9554bea7d2677729564f6bf2a99a5bf98a6974f8d9c6e6b67cc5bfb8eac2da` |
| `goods_cn.html` | Maker Chinese product page | read 2026-12-23 | https://www.hlktech.com/Goods-224.html | `6f9a42c388ff88c4cbaa4d2b4e114a87f042e43ff6dd3532eede428f3a24ea9b` |
| `page_net_1176.html` | Maker English product page | read 2026-12-23 | https://www.hlktech.net/index.php?id=1176 | `f593dfb7f87da030e10a118b705efb70ee4a2c8faf95151978b9e040d81ad74d` |

(manual V1.04, PDF page numbers):
- Pinout p6: J2 (pins to use): 1 3V3, 2 GND, 3 OT1 (UART TX), 4 RX, 5 OT2 (presence output); J1 (SWD): GND, DIO, CLK, 3V3. All signals 0-3.3 V. The V1.2 English table labels J2 rows "J1Pin" and garbles the SWD descriptions.
- Figures p4: supply 3.0 / 3.3 / 3.6 V; ambient -40..85 °C; 20 x 20 mm; average 0.04 / 0.12 / 0.6 mA. No absolute maximum table.
- Mechanical p15: 20.00 x 20.00 mm, board 1.2 mm ±10 %, 2.54 mm pitch, first hole 1.62 from the edge in the top view and 1.54 in the bottom view. Land pattern only in the unopened PcbLib.
- Installation p16: radome must pass 24 GHz, no metal; antenna unobstructed; rigid mounting; supply 3.0-3.6 V without distinct ripple peaks below 100 kHz; user provides ESD and surge protection. No soldering, MSL or storage data.
- Previous: V1.04, protocol V1.00 and tutorial as cited.

## Gaps and refusals

- U4: earlier hardware-guideline and errata files not available, so their byte changes are not explained.
- J5: no reflow profile, peak temperature, pass count, MSL or storage from maker or LCSC. JLC's own datasheet link (wmsc.lcsc.com) returned an HTML stub, not the PDF.
- J1: no pass count, profile, MSL or storage.
- SW1/SW2: no MSL. JLC presale quantity is negative (-675) with stock 210.
- D1: en.everlight.com links dead (404); Rev.8 taken from everlightamericas.com. Whether a revision newer than 8 exists is not established.
- Panel: good-display.com product and news pages 404; the maker CDN copy cited in the CSV (v4.cecdn.yun300.cn, `8e9cff4c...`) refused with 403 "invalid referer" (not circumvented). No newer panel revision could be checked.
- Radar: LD2412 manual V1.03 not retrievable (502); neither module has soldering data.
