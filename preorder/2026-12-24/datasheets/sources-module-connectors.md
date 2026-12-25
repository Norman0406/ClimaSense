# Sources: group module-connectors

Gathered 2026-12-24. Documents lie in `datasheets/<maker part number>/`. JLCPCB values are from `evidence/jlc-stock-2026-12-24.json` (not queried again). "Previous" means `docs/research/rev-2.0-sources.csv`. Status: **current** = re-fetched today from the listed URL, identical bytes (no newer revision seen there); **new** = downloaded today and not in the cache; **not checked** as stated.

## Lines

| Ref | LCSC | Maker, MPN (record confirms) | JLC: library, stock (presale); price USD at 1 / 50 (U4: 1 / 10) | Temperature | Max reflow, passes | MSL / floor life | Lifecycle | Newest vs previous |
|---|---|---|---|---|---|---|---|---|
| J1 | C165948 | Korean Hroparts TYPE-C-31-M-12 | expand, 193289 (176753); 0.186 / 0.147 | -30..+80 °C | 260 °C for 10 s; passes not stated | not stated | not stated | same rev A |
| J5 | C3249999 | Shenzhen Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF | expand, 946 (945); 0.263 / 0.206 | -40..+85 °C | **not stated** | **not stated** | not stated | same rev M |
| SW1, SW2 | C127481 | Alps Alpine SKRTLBE010 | expand, 210 (**-689**, min. purchase 40); 0.228 / 0.177 | -40..+90 °C operating and storage | 260 °C max 3 s; 2 times max | not stated; use within 6 months of receipt | "Standard" (maker product page) | same spec |
| U4 | C5366877 | Espressif ESP32-C6-WROOM-1-N8 | expand, 2887 (1070); 4.306 / 3.777 | ambient -40..85 °C; storage -40..105 °C | 235-250 °C peak, single reflow | MSL 3; 168 h at 25±5 °C / 60 %RH | chip series: longevity ≥12 years from 2023-01-01 (maker page; module not listed by name) | datasheets same; hardware guidelines and errata bytes differ from the CSV; new PCN202600201 |
| Panel (not on BOM) | - | Good Display GDEY0213B74 (SSD1680) | - | operating 0..50 °C; storage -25..70 °C | no soldering (FPC into J5) | not stated | not stated | spec Rev 1.0; no newer one checkable |
| J6 option (not on BOM) | - | Hi-Link HLK-LD2412 | - | -40..85 °C | **not stated** | **not stated** | not stated | **manual V1.03 (2026-09-10), newer than CSV's V1.01** |
| J6 option (not on BOM) | - | Hi-Link HLK-LD2410S | - | -40..85 °C | **not stated** | **not stated** | not stated | same V1.04 |

## J1 TYPE-C-31-M-12

| File | Document | Revision, date | URL | SHA-256 | Status |
|---|---|---|---|---|---|
| `lcsc_drawing_datasheet-host.pdf` | HRO drawing, 1 p (LCSC copy) | A, 2020-12-08 | https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf?productCode=C165948 | `6ae33d50ac47820114661138dc4e4659f40fdc5d4f485b46685dfec338da1a9e` | current |
| `hestore_revA.pdf` | Distributor copy cited in the CSV, 2 p | A, 2020-12-08 | https://www.hestore.hu/prod_getfile.php?id=21618 | `a035e379fcb676bccde9f09645c3ef1703b3f4b6d19b3efd57262fdbfa9d329a` | new to cache; equals CSV hash |
| `hroparts_drawing.gif` | Older maker-site drawing (rejected) | A, 2015-05-13 | http://www.hroparts.com/UploadFiles/2022-08-31/16619521991517011.gif | `e582ef4f32e7281c3b28fe215d7c5fe555a19cd10d465031d46852464206c624` | current |
| `hroparts_product-page.html` | Maker product page | read today | http://www.hroparts.com/1311.html | `eab069f6337feb691c3cc113ea457cc4b77cee5852cc6a372def5908b2e4f4ae` | current |
| `lcsc_viewer-page.html` | LCSC viewer page (not a datasheet) | read 2026-12-23 | https://www.lcsc.com/datasheet/lcsc_datasheet_2205251630_Korean-Hroparts-Elec-TYPE-C-31-M-12_C165948.pdf | `3e3594d792401a41440bed9129533d46f2317042ff76c2561d40451563f96f7d` | not checked (not a document) |
| `easyeda_C165948.json` | Supplier footprint record (second document) | fetched today | https://easyeda.com/api/products/C165948/components?version=6.4.19.5 | `45364ca401c597473ca47d5c80e6e63ae22cff6face4dba6dba8cf7eda723f2c` | new |

All on p1 of the 2020 drawing:
- Pinout table: A1/A12/B1/B12 GND; A4/A9/B4/B9 VBUS; A5 CC1; B5 CC2; A6 DP1; A7 DN1; B6 DP2; B7 DN2; A8 SBU1; B8 SBU2.
- Absolute / rated: 5 A, 20 V; insulation 100 MΩ min; withstand AC 100 V 1 min. No absolute-maximum table. Recommended operating: only -30..+80 °C.
- Land pattern ("Recommend P.C.B layout", ±0.05): 8 pads 0.30 wide, 4 pads 0.60 wide; shield pads 0.90 wide with 0.60 slot, lengths 2.00 (slot 1.70) and 1.70 (slot 1.40); 2 holes Ø0.60, 5.78 apart; slot centres 8.65 across, 4.18 along; PCB edge 5.79. Stencil: none.
- Mounting/mechanical: insertion 0.5-2.0 kgf, removal 0.8-2.0 kgf, 10000 cycles, coplanarity 0.10. Soldering (note 6): "peak temperature on the board shall be maintained for 10 seconds at 260 °C". No profile, passes, MSL, storage or handling text.
- Supplier record differs from the drawing: its shield pads are 1.2 wide (2.0 and 1.8 long) with slot fields radius 0.4 (0.8 wide) and length 1.5 / 1.2; drawing says 0.90 pad, 0.60 slot, 1.70 / 1.40 slot length. Signal pads 0.3/0.6 x 1.3, holes Ø0.6 at ±2.9, shield centres ±4.325 and 4.18 apart agree. (Values read from the JSON; not rendered.)
- 2015 maker-site drawing differs (3 A VBUS, -55..85 °C, other shield pads and holes).

## J5 KH-FPC0.5-H2.0SMT-24P-QCHF

| File | Document | Revision, date | URL | SHA-256 | Status |
|---|---|---|---|---|---|
| `kinghelm_drawing_packing.pdf` | Maker drawing p1, packing p2 | drawing M 2022-03-25; packing N 2024-01-23 | http://www.kinghelm.com.cn/upload/file/1790586508_3178.pdf | `c254dce3b7a18cf44cc3b445718a5be4734d676695abded625053bebe2d8cfe0` | current |
| `kinghelm_current_7043.pdf` | Product-page link, identical bytes | as above | http://www.kinghelm.com.cn/upload/file/1790586505_7043.pdf | `c254dce3b7a18cf44cc3b445718a5be4734d676695abded625053bebe2d8cfe0` | product page unchanged |
| `lcsc_drawing.pdf` | LCSC customer drawing, 1 p | L, 2019-01-16 | https://datasheet.lcsc.com/datasheet/pdf/2e1efaabd2d3a1b6acc9b70b33942154.pdf?productCode=C3249999 | `2c3a327b19a8ac07afd63b9e13afd8f9003b6adbb2b383d8bb72f335929422f1` | current |
| `kinghelm_product-page.html` | Maker product page | read today | http://www.kinghelm.com.cn/productDetail/12246593 | `d29de9d520f68f5a58cbbb50b44e4e91d45e6bedc6c5a6bd9b3d9bedcd0c40af` | current |
| `easyeda_C3249999.json` | Supplier footprint record (second document) | fetched today | https://easyeda.com/api/products/C3249999/components?version=6.4.19.5 | `40f2c33374e11813bdde6117c99ef846b27ca8add9dd52c81be8cac79a0033ad` | new |

Rev M drawing, p1:
- Pinout: 24 contacts, 0.5 mm pitch, reference-pin mark; no signal names. Dual contact (top and bottom), hinged lid.
- Ratings: 0.5 A/pin, 50 V; contact ≤30 mΩ; insulation ≥500 MΩ; 250 V AC 1 min; ≥20 matings. Operating -40..+85 °C, 20-85 %RH. No separate absolute-maximum table.
- 24-pin table: A 15.50, B 12.55, C 11.50, D 16.10, E 14.10, F 13.90, G 17.10.
- Land pattern ("Recommended PCB layout"): signal pads 0.25±0.03 x 1.30, pitch 0.50±0.05 (0.45 ref); gap 1.03 to mounting pads; mounting pads 2.80±0.10 long; F/G reference. Mounting pad width is not dimensioned directly ((G-F)/2 = 1.6). Stencil: none.
- Mounting/handling: FPC conductor 0.35±0.03, width C+1.0 = 12.5±0.05, thickness 0.30±0.02, stiffener ≥4.50, exposed ≥2.50, R0.10; insert depth 2.1; height 2.00 (3.1 ref lid open); coplanarity 0.10; note 1: do not close the lid without the FPC.
- Packing p2: 1500/reel, 32 mm tape for 20-29 pins. **No reflow, soldering, MSL or storage data** (gap).
- Supplier record: signal pads 0.25 x 1.3 at 0.5 pitch, mounting pads 1.6 x 2.8 at ±7.75, 3.09 between pad-row centres; agrees with the drawing.

## SW1, SW2 SKRTLBE010

| File | Document | Revision, date | URL | SHA-256 | Status |
|---|---|---|---|---|---|
| `product_spec_skrtlbe010_en.pdf` | Product specification KRT-701, 6 p, "For reference" | .201707 | https://tech.alpsalpine.com/cms.media/product_spec_skrtlbe010_en_811f572771.pdf | `54c3a8b04460904608fabb655dd99a0e6322baef5d88bb96525ea2f5523157c7` | current |
| `product_catalog_skrt_en.pdf` | SKRT catalogue, 2 p | Update 2510 | https://tech.alpsalpine.com/cms.media/product_catalog_ta_02_skrt_en_01ec237785.pdf | `3ad21dbfcd7187004bc327875b978ca90d118e825a36a69540f0043aec83ffce` | current |
| `alps_product-page.html` | Product page | read today | https://tech.alpsalpine.com/e/products/detail/SKRTLBE010/ | `edc10deb0ae8ac83910a1a56101106b1c90c572df219447f6551b25876e7b9fc` | current |
| `alps_tact-switch-notice.html` | Pre-use notes for TACT switches | read today | https://tech.alpsalpine.com/e/products/category/tact-switch/tact-switch-notice/ | `39eee3c242f3f0548538b4e8a3834a539fc9eb6379c3e9a6ea5b9037a780854d` | current |
| `alps_TSW_SelectionGuide.pdf` | Selection guide | 2025-10-07 | https://tech.alpsalpine.com/assets/pdf/TSW_SelectionGuide_251007.en.pdf | `7a04448efc9b12855de96337012fa0884d838b3a1fd78676cbfe754028021c54` | current |
| `product_3dcad_skrtlbe010_en.zip` | 3D CAD | not stated | https://tech.alpsalpine.com/cms.media/product_3dcad_skrtlbe010_en_0f9e4feb27.zip | `9a2f081f3e8d1b91b261b011d077d7d2bbd5b9e65a6da6bb8ec87c31c6213346` | current |
| `lcsc_datasheet.pdf` | LCSC print of an old web page (rejected) | 2018-12-04 | https://datasheet.lcsc.com/datasheet/pdf/2cd7beb694b182a0ce829cb0c7eff26c.pdf?productCode=C127481 | `9b0c9c456a248bf2188b91b69dcde5e7a1fdcd16dcef8c4a3d22dc456cec25c4` | not re-fetched |
| `easyeda_C127481.json` | Supplier footprint record | fetched today | https://easyeda.com/api/products/C127481/components?version=6.4.19.5 | `35c5e0effe1df5e1b2a593021183b76f92d615dbc5cbf0aec246ffef75b45d4a` | new |

- Pinout (catalogue p2, Drawing No.2): terminals 1, 2, 3; 1 and 3 common, contact to 2.
- Ratings (spec p1): max 12 V DC 50 mA; min 1 V DC 10 µA; -40..+90 °C operating and storage. These are the only absolute/operating limits. p2: force 1.6±0.5 N, travel 0.2 mm; 100000 cycles; stop strength 30 N 15 s.
- Land pattern (catalogue p2, viewed from mounting face): 3.2, 0.75, 0.6, 1.8, 3.3, 1.5, 1.2, 0.9, 2, (2.4), 1.3, 5; hatched "prohibited area of copper tracks".
- Stencil (spec p4): cream solder thickness 0.1-0.15 mm; M705-GRN360-K2 or equivalent.
- Soldering (spec p4): reflow; hand soldering discouraged; 260 °C max 3 s; 230 °C 40 s max; preheat 150-180 °C 120 s max; 3-4 min max in oven; 2 times max. No solvent washing.
- Mounting and handling (spec p5-6, notice page): no side load on stem, press centre, strike tilt ≤3°, not dust sealed; avoid sulfur gas and low-molecular siloxane. Storage (product page): use within six months of receipt, reseal.
- Rejected: the LCSC print (-30..+85 °C, 4.5 x 3.55 mm) conflicts with the specification.
- Supplier record is titled **SKRTLAE010-1** (sister part with bosses) although listed for C127481; its 5 pads agree with catalogue Drawing No.2 and it has no holes.

## U4 ESP32-C6-WROOM-1-N8

| File | Document | Revision, date | URL | SHA-256 | Status |
|---|---|---|---|---|---|
| `esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf` | Module datasheet, 52 p | v1.4 | https://documentation.espressif.com/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf | `163020762fa6d499e0c611c5a13e78ad9d4720b421c6bc5e14e16fc748862b73` | current |
| `esp32-c6_datasheet_en.pdf` | Chip datasheet, 87 p | v1.6, 2026-11-10 | https://documentation.espressif.com/esp32-c6_datasheet_en.pdf | `c9bf7ece109859a93be2b4d780370478655a7830c0c171cea6670caf8ab3c339` | current |
| `esp32-c6_technical_reference_manual_en.pdf` | TRM, 1394 p | v1.2 | https://documentation.espressif.com/esp32-c6_technical_reference_manual_en.pdf | `e08d5b61ebcfa2a78f9735e3f721817cb1dc2df9cf05096d2f0399eaba9f1734` | current; equals CSV |
| `esp-hardware-design-guidelines-esp32c6.pdf` | Hardware design guidelines, 34 p | built 2026-12-14 | https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/esp-hardware-design-guidelines-en-master-esp32c6.pdf | `b05b4fa34b26f98a1769242f43dc870db14392ded408ea300e7f7f1b5c297c14` | current |
| `esp32c6-chip-errata.pdf` | Chip errata, 16 p | v1.3 | https://docs.espressif.com/projects/esp-chip-errata/en/latest/esp32c6/esp-chip-errata-en-master-esp32c6.pdf | `4f16c18f8d4d41dd7e69c93aa1b3f1b68d6762ba16d80fd1bc2c7bf57447bf51` | current |
| `esp32c6-packaging.pdf` | Packaging, storage, bake, 20 p | built 2026-12-04 | https://docs.espressif.com/projects/esp-packaging/en/latest/esp32c6/esp-packaging-en-master-esp32c6.pdf | `d56fce41e16285970bafa43f66ce1a14fb4e680fe4180a2bfc69c84f07338cab` | current |
| `PCN20231101.pdf` | Chip revision PCN | 2023-11-01 | https://www.espressif.com/sites/default/files/pcn_downloads/PCN20231101%20Upgrade%20Chip%20Revision%20of%20ESP32-C6%20Series%20Products.pdf | `6f039d96880117e21b8512a5dffcc0ee88cf3313c58279d897f98bfaede8b300` | current |
| `PCN20240701.pdf` | Revision v0.1 to v0.2 (lists -1-N8) | v2, 2024-08-06 | https://www.espressif.com/sites/default/files/pcn_downloads/pcn20240701_0.pdf | `65f84333363aaca4570598250290486c6267e3a904fe42160c99755c3054210d` | current |
| `PCN20241003.pdf` | Shield cover marking | 2024-10-30 | https://www.espressif.com/sites/default/files/pcn_downloads/PCN20241003%20ESP32-C6-WROOM-1%20Shield%20Cover%20Marking%20Change%20for%20ESP32-C6-WROOM-1%20Modules.pdf | `e1edd694514895995342d696650423e8b8a129ed452231dab43e77ee562304ff` | current |
| `PCN202600201.pdf` | Product label change (all modules); notification only | 2026-04-21, first shipment 2026-05-06 | https://documentation.espressif.com/PCN202600201_Product_Label_Change_for_Espressif_Products.pdf | `6985596db211285db245a2f2753e55c1f521de1b2f26a9ca9de9856707654391` | new; not in CSV |
| `ESP32-C6-WROOM-1_PCB_Footprint.dxf` | Maker land-pattern source (linked on datasheet p44) | not stated | https://www.espressif.com/sites/default/files/modules-dxf/ESP32-C6-WROOM-1%20PCB%20Footprint.dxf | `451b0bd79fd37d9bac8eb0971118bf7a0ed299f3faf9438fded89c509a070cbf` | new; not parsed |
| `espressif_kicad_ESP32-C6-WROOM-1.kicad_mod` | Maker KiCad footprint | main branch today | https://raw.githubusercontent.com/espressif/kicad-libraries/main/footprints/Espressif.pretty/ESP32-C6-WROOM-1.kicad_mod | `801e051393f57c7e45523b91de1c1b61f595a923c9a02b8fae846c4af4a926b1` | new |
| `easyeda_C5366877.json` | Supplier footprint record | fetched today | https://easyeda.com/api/products/C5366877/components?version=6.4.19.5 | `604a663f28a773a28f8de4e42a108ff7218b3939c58f3ec1e777051f6e840870` | new |

Key figures (module datasheet unless said):
- Pinout: section 3, p10-11; chip pins: chip datasheet section 2.
- Absolute maximum (Table 6-1, p26): VDD33 -0.3..3.6 V; storage -40..105 °C. No per-GPIO absolute maximum in that table. Chip (chip datasheet p64): input power -0.3..3.6 V, storage -40..150 °C, ambient -40..105 °C.
- Recommended (Table 6-2, p26): VDD33 3.0/3.3/3.6 V; supply ≥0.5 A; ambient -40..85 °C (N8). Logic (Table 6-3, p26): VIH 0.75·VDD..VDD+0.3, VIL -0.3..0.25·VDD, VOH ≥0.8·VDD, VOL ≤0.1·VDD.
- Land pattern (Fig. 11-1, p44): 28 pads 1.5 x 0.9, pitch 1.27, rows 17.5 apart, pin 1 to 14 16.51, 7.49 from antenna edge; thermal pad 3 x 3 squares (0.8, gap 0.45) in 3.3 x 3.3; outline 18 x 25.5, antenna area 6. KiCad footprint and supplier record show 28 pads 1.5 x 0.9 at ±8.75 and nine 0.8 squares.
- Stencil: no aperture or thickness given. Guidelines p21-22: square grid on EPAD, cover gaps with solder paste, ground vias in gaps.
- Mounting (guidelines p26-27): antenna outside the base board if possible, else board cut away beside and below; ≥15 mm clearance in all directions in the housing.
- Handling (p46): sealed bag <40 °C / 90 %RH; MSL 3, 168 h at 25±5 °C / 60 %RH, else bake; ESD HBM ±2000 V, CDM ±500 V.
- Reflow (p46, Fig. 12-1): single reflow; 25-150 °C 60-90 s at 1-3 °C/s; 150-200 °C 60-120 s; >217 °C 60-90 s; peak 235-250 °C, peak time 30-70 s; cooling -5..-1 °C/s; SAC305.
- Packaging document p10/p20: MSL 3, 168 h; bake if humidity card >10 % or floor life exceeded (J-STD-033), out of tape; reel 650.
- Errata v1.3, Table 2.1 (p7 of file): **affecting v0.2: CPU-863, CLK-8588, RMT-176**; the others only v0.0/v0.1.
- Revisions vs CSV: hardware guidelines CSV `42185fa6...`, errata CSV `1c08a62d...` (v1.3); today's bytes differ, same version labels. The old files are not available, so **what changed is not determined**.

## Panel GDEY0213B74

| File | Document | Revision, date | URL | SHA-256 | Status |
|---|---|---|---|---|---|
| `project-copy_GDEY0213B74-specification-2021-03-17.pdf` | Specification, 37 p (repository copy `docs/datasheets/`) | Rev 1.0, 2021-03-17; re-saved 2025-11-26 | cited origin https://www.good-display.com/product/391.html | `be295bc1ee7bd035a0f2e15c0f08abbc9c31563da663ced2a37864aa95dbf002` | not checked: page 404 |
| `GDEY0213B74-spec-laskakit.pdf` | Specification, 37 p (reseller copy; Seeed serves the same bytes) | Rev 1.0; saved 2022-06-06 | https://www.laskakit.cz/user/related_files/gdey0213b74.pdf | `63ba1b38eae3cd69998be833b8834247843067517dadd0af812b10787680a137` | current |
| `ssd1680_newhaven.pdf` | SSD1680 datasheet, 47 p (distributor copy) | 1.4, April 2021 | https://support.newhavendisplay.com/hc/en-us/article_attachments/41741529119127 | `0c5edac55e843d3a12e8d414f56b9c57e853ffb6c6e9eba68ea7a9dbd3185f99` | current at this URL; no Solomon Systech source checked |
| `e-paper-display_precautions.html` | "Precautions for E-paper Display" (Good Display-branded site) | 2019-01-22 | https://www.e-paper-display.com/news_detail/newsId=53.html | `144ec6f1d57313179a9057ca810189ed6c93c65e2847b6e488d137baa113c03a` | new; general, not panel-specific |
| `buy-lcd_usage-guidelines.html` | "ePaper Display Usage Guidelines" (Good Display-branded shop) | undated | https://buy-lcd.com/blog/epaper-display-usage-guidelines-32 | `c31a89da57ba995853be80a03b29ded0a7f88f85fdf451e802b5515d3577578d` | new; general |

The CSV also cites the maker CDN copy https://v4.cecdn.yun300.cn/100001_1909185147/GDEY0213B74.pdf (`8e9cff4c...`): 403 today, not circumvented, so **not checked**.

Specification page numbers:
- Pinout p8-9 and drawing p7: 24 pins (1 NC, 2 GDR, 3 RESE, 4 NC, 5 VSH2, 6 TSCL, 7 TSDA, 8 BS1, 9 BUSY, 10 RES#, 11 D/C#, 12 CS#, 13 SCL, 14 SDA, 15 VDDIO, 16 VCI, 17 VSS, 18 VDD, 19 VPP, 20 VSH1, 21 VGH, 22 VSL, 23 VGL, 24 VCOM); BS1 low = 4-wire SPI.
- Absolute maximum p9: VCI -0.5..+4.0 V; logic -0.5..VCI+0.5 V; operating 0..+50 °C; storage -25..+70 °C, 55±10 %RH. Recommended/DC p10 (VCI 3.0 V at 25 °C).
- Dimensions p7: module 59.20±0.20 x 29.20±0.20 x 1.0±0.1; FPC 24 contacts, 0.5 pitch (11.50), width 12.50, stiffener 6.00±0.5, thickness 0.30±0.03, tail 14.30±0.30. Land pattern/stencil: not applicable.
- Handling p26-27, packing p36, precautions p37 (no pressure; do not connect or disconnect powered; keep moisture out). Reference circuit p29.
- The two Rev 1.0 copies differ: reseller copy adds storage 23±2 °C (p9), 24 h refresh and white-image storage (p37); project copy adds reference-circuit part requirements.
- General web pages (not the panel specification): FPC bend about 1 mm from the glass, 1 mm bend radius, other parts not to be flexed, ESD below ±200 V (buy-lcd); storage below 30 °C, below 55 %RH, refresh at least every 6 months (precautions page, monochrome); the latter also names a 10 µH 1 A inductor and Si1304BDL/Si1308EDL.
- SSD1680 (p41): VCI -0.5..+6.0 V; logic -0.5..VDDIO+0.5 V; operating -40..+85 °C; storage -65..+150 °C (chip limits, wider than panel). Application circuit p44.

## J6 option HLK-LD2412 (hand soldered)

| File | Document | Revision, date | URL | SHA-256 | Status |
|---|---|---|---|---|---|
| `manual_V1.03_zh.pdf` | User manual (zh), 16 p | **V1.03, 2026-09-10** | signed link from http://h.hlktech.com/Mobile/Download/queryResouceInfo (POST id=296), host nuget.hlktech.com:8443, file 19441; the link expires | `2d8181482869a9acdc05d447bc88cf2534c865239ad5ca13b0ce1b3f7dd904f0` | new (failed on 2026-12-23); hash starts as the one cited on the 2026-12-12 evidence page |
| `manual_V1.01_en.pdf` | User manual (en), 18 p | V1.01, 2024-04-18 | https://d.hlktech.net/download/HLK-LD2412/1/HLK-LD2412%20Human%20presence%20sensor%20module%20user%20manual%20V1.01%20(1).pdf | `f782b6d1068c74ea9bbe0b6a4074266aa24a6f5f720f8955a99912a8adaa4d31` | current at URL; superseded by V1.03 |
| `protocol_V1.06_zh.pdf` | Serial protocol, 22 p | V1.06, 2024-11-05 | https://r0.hlktech.com/download/HLK-LD2412-24G/1/ (LD2412 串口通信协议 V1.06 241105.pdf) | `ab469f528b99db4cf425e36048c53c80d3b12b62070ce7cc27eb6d0da0043c7e` | current (one 404, succeeded on retry) |
| `protocol_V1.05_super.so.pdf` | Protocol (en), third-party host | V1.05, 2024-08-08 | https://assets.super.so/79c0d2a8-d37a-438f-8fbe-c44778f3b0dd/files/6b5abbe3-d359-4ef3-a125-61b32b1620b1/HLK-LD2412_Serial_Communication_Protocol_V1.05_240808.pdf | `1105a5007945fea80dbced0f7f08945d601c70d7f4404d1afef79b0c3fce9581` | current at URL; older |
| `cover_design_guide_zh.pdf` | Radome design guide, 8 p | 2023-04-28 | https://r0.hlktech.com/download/HLK-LD2412-24G/1/ (毫米波传感器天线罩设计指南_海凌科.pdf) | `bebd401fb051f0d396ca5d1206990296960e0e17e6c985d096e34efea65d3c04` | current |
| `3D.zip` | 3D model | not stated | https://r0.hlktech.com/download/HLK-LD2412-24G/1/HLK-LD2412-3D图.zip | `b69f5d1087877cec1db44e0e277f5295e3c32cdd3c0daa6f703868ae08a014f4` | current |
| `app_link.pdf` | App link sheet | 2024-07-18 | https://r0.hlktech.com/download/HLK-LD2412-24G/3/HLKRadarTool APP下载链接.pdf | `eb195b33e25f7f747976d15fbff657d6a9355e523f74d1e18404b9f6ffbb5d9a` | current |

The folder also holds the cached maker product page and download list (`page_net_1199.html` bytes differ today, a web page). No LD2412 footprint file is published in the maker's list.

Figures (V1.03, page numbers):
- Pinout p7-8: 3-pin end OUT, GND, +5V; 4-pin end TX, RX, GND, 3V3. Supply 5 V **or** 3.3 V (either one).
- Supply p9/p14: >200 mA capacity; average 90 mA; IO 3.3 V; UART 115200 8N1. -40..85 °C. **No absolute maximum table, no voltage tolerance.**
- Dimensions p7 (fig. 5): 11 x 28; pitch 2.54; holes 0.90 from the short edges, rows 26.20 apart; 3-pin end 2.96 from each long edge; 4-pin end 1.69 from each long edge. No maker land pattern, stencil, soldering, MSL or storage.
- Mounting p11-13: antenna facing the area, rigid, no metal in front, rear may sense motion (metal backplate suggested). Radome p15 and guide.
- Change V1.01 to V1.03 (history p16): V1.02 (2024-11-05) module pictures; V1.03 "distance gates changed": settable range 1-14 becomes 1-13, only gates 1-12 effective, maximum 9 m. Dimensions, supply and temperature figures read the same.

## J6 option HLK-LD2410S (hand soldered)

| File | Document | Revision, date | URL | SHA-256 | Status |
|---|---|---|---|---|---|
| `manual_V1.04_zh.pdf` | User manual (zh), 19 p | V1.04, 2024-08-23 | https://r0.hlktech.com/download/HLK-LD2410S-24G/1/HLK-LD2410S-%E7%94%A8%E6%88%B7%E6%89%8B%E5%86%8C_V1.04%20%20.pdf | `3fc2d884ace04f86a8ea41e5c2da34f69efc0340612713b4c4f08712d792f174` | current; still the one on the maker page |
| `manual_V1.2_en_elemon.pdf` | User manual (en), third-party host, older | V1.2, 2023-10-31 | https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf | `551ddbc4936562a84ce0c90b09d7039a077b1eb27f6e704a0187c7ac906d5c4e` | current at URL |
| `protocol_V1.00_zh.pdf` | Serial protocol, 13 p | V1.00, 2024-08-23 | https://r0.hlktech.com/download/HLK-LD2410S-24G/1/HLK-LD2410S-串口通信协议-V1.00%20.pdf | `9ca30b5f8ecb1f33764885930f8cdef4704e3dda8fa2fa2f5442b606fb3b4d1c` | current |
| `tutorial_1.0_zh.pdf` | Tutorial, 15 p | 1.0 | https://r0.hlktech.com/download/HLK-LD2410S-24G/1/HLK-LD2410S使用教程1.0.pdf | `378bf78ddc441f5ec8a6ab5b022d02787be104605951fa9b8944a1d86dd3ed71` | current |
| `cover_design_guide_zh.pdf` | Radome guide (same bytes as LD2412) | 2023-04-28 | https://r0.hlktech.com/download/HLK-LD2410S-24G/1/毫米波传感器天线罩设计指南_海凌科.pdf | `bebd401fb051f0d396ca5d1206990296960e0e17e6c985d096e34efea65d3c04` | current |
| `3D.zip` | 3D model | 2023-12 | https://r0.hlktech.com/download/HLK-LD2410S-24G/1/HLK-LD2410S-3D图.zip | `db5005067f57bd3a7dcc604b86f7f7743333a74c78b0d9f51230154ab065f151` | current |
| `footprint_2410S.zip` | Maker footprint library (Altium PcbLib, **not opened**) | 2023-12-20 | https://r0.hlktech.com/download/HLK-LD2410S-24G/3/HLK-2410S-2420封装.zip | `db9554bea7d2677729564f6bf2a99a5bf98a6974f8d9c6e6b67cc5bfb8eac2da` | current |

The folder also holds the cached maker product pages (their bytes differ today; web pages).

Figures (manual V1.04, PDF page numbers):
- Pinout p6: J2 pin 1 3V3, 2 GND, 3 OT1 (UART TX), 4 RX, 5 OT2 (presence); in the front-view photo pin 1 is at the bottom, pin 5 at the top. J1 (SWD): GND, DIO, CLK, 3V3. Signals 0..3.3 V.
- p4: supply 3.0/3.3/3.6 V; ambient -40..85 °C; 20 x 20; average current 0.04/0.12/0.6 mA. **No absolute maximum table.**
- Mechanical p15: 20.00 x 20.00, board 1.2±10 %, pitch 2.54, first hole 1.62 from the edge (top view, pin-5 end) and 1.54 (bottom view). Hole diameter not dimensioned; land pattern only in the unopened PcbLib.
- Installation p16: radome passes 24 GHz, no metal; antenna unobstructed; rigid mounting; supply 3.0-3.6 V without distinct ripple peaks below 100 kHz; user provides ESD and surge protection. No soldering, MSL or storage data.

## Gaps and refusals

- J5: no reflow profile, peak temperature, passes, MSL or storage from maker or LCSC.
- J1: no passes, profile, MSL or storage. SW: no MSL; JLC presale quantity -689.
- U4: old hardware-guideline and errata files unavailable, changes not determined. Espressif's PCN list is paged by script, so completeness of C6 PCNs is not proven.
- Panel: good-display.com product and news pages 404, maker CDN 403; no newer panel specification could be checked.
- Radar modules: no soldering, MSL, storage or absolute maximum data; no English LD2412 V1.03 found.
