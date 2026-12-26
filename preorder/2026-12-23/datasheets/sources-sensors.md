# Primary sources: group sensors (U5, U6, U7, U8, U11, U12)

Gathered 2026-12-23. Stock, class and price come from `evidence/jlc-stock-2026-12-23.json` (JLCPCB was not queried again).
Facts only, no design judgement. Page numbers are PDF page numbers of the files listed below.

## Lines

| Ref | LCSC | Maker part (JLC record) | JLC: class, stockCount / canPresale, price at 1 | Temperature, deg C | Reflow peak | Passes | MSL | Lifecycle |
|---|---|---|---|---|---|---|---|---|
| U5 | C5221601 | Sensirion SHT45-AD1B-R2 (matches; ds p22, 2500 pcs) | extended, 3900 / **-198**, 5.6873 | op -40..125, storage -40..150; best performance 5..60 | 260 (30 s) | max 3 | 1 | Active (product page) |
| U6 | C3659362 | Sensirion SCD41-D-R1 (matches; ds p27, reel of 60) | extended, 208 / 14, 21.0887 | op -10..60; recommended storage 10..50, short term -40..70 | 245 (30 s) | **once only** | 1 | Active (product page) |
| U7 | C3659325 | Sensirion SGP41-D-R4 (matches; ds p20, 2500 pcs) | extended, 1332 / 520, 8.9704 | abs op -20..55; recommended op -10..50, storage 5..30 | 245 (30 s) | no maximum stated; "last solder cycle" advised | 1 | Active (product page) |
| U8 | C5362283 | Bosch BMP581 (matches) | extended, 16200 / 15846, 2.1991 | op -40..85, storage -40..125 | no explicit peak limit (J-STD; 260 / 40 s cited for manual unsoldering) | datasheet: tested up to 3; HSMI: suitable up to 6 (**documents differ**) | 1 | no statement found |
| U11 | C5656610 | TDK InvenSense ICS-43434 (matches) | extended, 4164 / 3841, 4.2272 | biased -40..85, storage -55..150 | 260 +0/-5 (20..30 s) | no maximum stated (qualification preconditioning used 3) | 1 (AN-100 p4) | **EOL: PCN-000772** |
| U12 | C3678616 | Vishay VEML6031X00 (matches; ds p1, reel of 3000) | extended, 3122 / 3119, 1.1297 | op and storage -40..110 | max 260 (255 for 30 s) | max 2 (80080 p2, generic) | **2a, floor life 4 weeks** | no statement found |

The meaning of a negative canPresale value was not established.

## Findings, gaps and rejected options

### Revisions compared with the project
- Every datasheet and handling document below that `docs/research/rev-2.0-sources.csv` or the 2026-12-12 evidence page lists has the **same SHA-256** today. No newer revision of those was found.
- Older revisions still cited in the project: `docs/hardware/footprints.md`, `docs/hardware/schematic.md` and `hardware/rev-2.0/tools/gen_models.py` cite SCD4x datasheet **v1.5** (current v1.7). Changes since v1.5 (ds p28-29): MSL changed from 3 to 1 and the bake table removed; power-supply wording clarified; polarity-mark note and bottom view in figure 3; thermal-relief-hole keep-free area added and figure 4 clarified; reel diameters; software commands; v1.7 adds SCD43.
- `footprints.md` and `gen_footprints.py` cite **BST-BMP580-DS004-02** (predecessor part) for U8's lands (0.25 x 0.275 mm). The current BMP581 datasheet DS004-13 figure 32 (p69) draws 0.325 x 0.3 mm; its history (p74) shows "updated landing pattern drawing" in 1.11 (November 2024). `footprints.md` also already discusses DS004-13.

### U5 SHT45
- No solder-paste stencil drawing or thickness in datasheet V7.3 or handling V9, although handling p5 refers to the datasheet for stencil recommendations. Given instead: stand-off 50-75 um (handling p5).
- Die pad: soldering it and copper under the sensor other than pin pads are not recommended (ds p16).
- Manual soldering not recommended; rework at most 5 s at up to 350 deg C; vapour phase may not be suitable; no board wash (handling p4-5).
- Process within 1 year of delivery (ds p15).

### U6 SCD41
- Reflow once only; if the board has several reflow cycles, fit in the last; no board wash, extra flux or vapour phase; later manual soldering must keep the sensor below 200 deg C (handling p5, ds p26).
- Sensirion information letter 224901 (peak 235 to 245 deg C, 9 Dec 2022) **not obtained**: media.futureelectronics.com answered 403, farnell.com reset the connection. Only search-result summaries were seen. Datasheet v1.7 already states 245 deg C.
- Product numbers 3.000.497 and 3.000.498 (before 01.08.2023) are obsolete and refer to datasheet v1.3 (ds p27, Table 43). Which article a delivered reel holds cannot be read from the public documents; the upgraded one carries a side-of-cap laser mark (ds p26).

### U7 SGP41
- Datasheet still V1.0 (2021); no errata found.
- Handling note recommends a nozzle with inner diameter over 2 mm, at most 4 N, no contact in the central 1.5 mm; do not tape the membrane (handling p2-4).

### U8 BMP581
- **Pass count differs**: datasheet p71 "tested for a total of up to 3"; HSMI p5 "suitable to up to 6 times".
- **Land pattern wording**: both say footprint +25 um per side, at least 200 um between pads, no vias or traces underneath. Datasheet p69 also says no solder mask under the sensor, 20 um mask clearance.
- Stand-off: datasheet p71 at least 25 um; HSMI p15 at least 50 um. Stencil at least 60 um (HSMI p5).
- The HSMI is written for BMP580 in its text although its cover says all BMP5xy. No BMP581-specific errata found. The HSMI refers to an application note on fast temperature changes that is available on request only (p11): **not obtained**.

### U11 ICS-43434
- **End of life**: PCN-000772 p1-2: notice 15 Jan 2026, last-time buy 15 Jun 2026 (passed), last shipment 15 Jan 2027; alternates named: T5837, T5838, T5848. The notice gives no drop-in statement.
- Rejected / not available: invensense.tdk.com and www.invensense.tdk.com product pages answered 503 with a "page not found" body; product.tdk.com answered 403; DigiKey and Adafruit pages answered 403; the Internet Archive was offline. A search summary showed DigiKey "Last Time Buy", 15 June 2026. So a newer datasheet or application-note revision than DS 1.2 / AN-100 1.5 cannot be ruled out from the maker's current page.
- AN-1003 refers to AN-1068 (flex PCB); not fetched (flex mounting only).

### U12 VEML6031X00
- **Internal contradiction in app note 80201 p2**: the text says to place the capacitor close to "VDD (pin 4)"; its own figure 2 and datasheet p2 / p12 give VDD = pin 6 and GND = pin 4.
- **MSL 2a, floor life 4 weeks at < 30 deg C / 60 %RH**; dry 192 h at 40 deg C, < 5 %RH if exceeded (ds p14).
- Datasheet gives no stencil drawing or thickness and no maximum number of reflow passes; the 2-cycle limit is from the generic assembly note 80080 (figure 1, p2).
- Recommended maximum VDD equals the absolute maximum (3.6 V).
- The datasheet states AEC-Q100 qualification and lists automotive applications (p1).

### Access
- The four wmsc.lcsc.com datasheet links in the JLC record (C3659362, C5362283, C5656610, C3678616) returned a small HTML script page instead of a PDF. Not worked around, so LCSC's copies were **not compared** this run. The records of C5221601 and C3659325 carry no datasheet link.

## Where to find things (document = the part's datasheet unless named)

| Part | Pinout | Absolute maximum | Recommended operating | Land pattern | Stencil | Mounting and handling |
|---|---|---|---|---|---|---|
| SHT45 | p17 fig. 18: 1 SDA, 2 SCL, 3 VDD, 4 VSS; die pad on no pin | p10 table 6: pins -0.3..VDD+0.3 V; HBM 2 kV, CDM 500 V | VDD 1.08..3.6 V (p9 table 4); 5..60 deg C, 20..80 %RH (p7) | p16 fig. 17: four lands 0.5 x 0.3 mm, pitch 0.8, column centres 1.4 | none | p18; handling p2-7; design guide (milled slits p8, p17) |
| SCD41 | p5 table 6: 6 GND, 7 VDD, 9 SCL, 10 SDA, 19 VDDH, 20 GND, 21 GND pads; others DNC, soldered to floating pads | p4 table 5: supply -0.3..6.0 V; I/O -0.3..VDD+0.3 V | p4 table 4: VDD 2.4..5.5 V, ripple <= 30 mVpp, peak 175 typ / 205 max mA at 3.3 V | p24 fig. 4a: perimeter lands 1.5 x 0.8 mm on 1.25 pitch plus 4.8 x 4.8 centre area; keep 0.6 mm dia free at thermal relief hole | p24 fig. 4b (apertures 1.25 x 0.55 mm; four centre squares); thickness to be adapted | p24-26; handling p2-6 (nozzle < 4.4 mm, < 5 N, leave membrane); design-in p1-4 |
| SGP41 | p7 table 6: 1 VDD, 2 VSS, 3 SDA, 4 to ground, 5 VDDH, 6 SCL | p7 table 5: VDD, VDDH -0.3..3.6 V; HBM 2 kV | p5 table 2: VDD, VDDH 1.7..3.6 V; p6 table 4 environment; current p5 | p19 fig. 18: six lands 0.55 x 0.4 mm, pitch 0.8, column centres 2.3; centre 1.25 x 1.7 mm with 0.3 chamfer; NSMD | p19: 125-150 um; centre aperture 1.05 x 1.5 mm | p19; handling p1-5; design-in p1-4; RC on VDD (p7, design-in p3) |
| BMP581 | p46 table 28: 1 VDDIO, 2 SCK, 3 VSS, 4 SDI, 5 SDO, 6 CSB, 7 INT, 8 VSS, 9 VSS, 10 VDD | p13 table 6: VDD, VDDIO -0.3..4.3 V; I/O VDDIO+0.3 V | p10 table 4: VDD 1.71..3.6 V, VDDIO 1.08..3.6 V; ramp 0.01..10 ms (10 ohm if faster than 10 us, p49) | p69 fig. 32: ten lands 0.325 x 0.3 mm, pitch 0.5, rows 1.525 apart; no mask under part | HSMI p5: >= 60 um, no overprint | p71; HSMI p10-18 (away from edge, anchors, hot spots; no liquid or light into port; lid clearance >= 0.1 mm; nozzle, <= 5 N) |
| ICS-43434 | p10 table 8: 1 WS, 2 LR, 3 GND, 4 SCK, 5 VDD, 6 SD (100 k pull-down, 0.1 uF) | p8 table 6: VDD -0.3..3.63 V; pins <= VDD+0.3 or 3.63 V; 160 dB SPL; 10,000 g | VDD 1.65..3.63 V (p4, p10) | p17 fig. 13: lands 0.522 x 0.600 mm (5x), port ring dia 1.025 / 1.625 mm; PCB hole >= 0.5 mm | p17 fig. 14: 0.422 x 0.500 mm, ring 1.125 / 1.625 with four 0.10 gaps; AN-100 p1: 75 um | p18; AN-100 p1-4 (no air or vacuum at port, no wash, ultrasonic or vapour phase); AN-1003 p1-3; AN-1124 |
| VEML6031X00 | p2 and p12: 1 GND, 2 SDA, 3 INT (open drain), 4 GND, 5 SCL, 6 VDD | p2: VDD max 3.6 V; Tj 110 deg C; 50 mW | p2: VDD 2.5..3.6 V; bus 1.7..3.6 V | p12 (drawing 6.550-5357.01-4): side lands 0.79 x 0.85 mm, end lands 0.85 x 0.79 mm | none | p11 (dust, scratches, IPA), p14 (dry pack, profile); 80201 p2-3 (100 nF, window, +/-55 deg) |

The SCD41 land row summarises the drawing; take the exact pad count and positions from figure 4 and figure 3, not from this text.

## Documents

### SHT45-AD1B-R2

| File (in `datasheets/SHT45-AD1B-R2/`) | Revision | Date | Kind | SHA-256 | URL |
|---|---|---|---|---|---|
| `HT_DS_Datasheet_SHT4x_V7.3.pdf` | V7.3 | June 2026 | datasheet | `8db4a43f17149b76811cfb504caaeca4ef844ddc710cb9b45905c51c7ddfe3c2` | https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf |
| `HT_Handling_Instructions_SHTxx.pdf` | V9 | June 2025 | handling, storage, soldering | `80be25deb1b1539668fb7dd6b15285f6e8c8fccd0be95b71c9deb13256231060` | https://sensirion.com/media/documents/6D95AA80/6840311F/HT_Handling_Instructions_SHTxx.pdf |
| `Sensirion_Humidity_Temperature_Design_Guide.pdf` | V2 | March 2024 | design-in | `b7db78c1e8a80000411c258b9a86b2c588fbf6ee5b315cc05c728f3ab2a20662` | https://sensirion.com/media/documents/FC5BED84/662B494D/Sensirion_Humidity_Temperature_Design_Guide.pdf |
| `Sensirion_Guide_contamination_HT_SHT_EN.pdf` | V1.2 | November 2026 | contamination | `84a46b9af1bc03ec893c486e9b1d770908b6a8284e3cc4c9568780d9008614e8` | https://sensirion.com/media/documents/D1297BA5/6B0D668A/Sensirion_Guide_contamination_HT_SHT_EN.pdf |
| `Application_Note_Creep_Mitigation_SHT4x.pdf` | V1 | April 2022 | operation | `6e5dc99ba74cd06f23bea856e7abeb3c361faa8fa6eca64637710e1097d214dd` | https://sensirion.com/media/documents/A88858C9/629626D4/Application_Note_Creep_Mitigation_SHT4x.pdf |
| `HT_AN_Heater_Decontamination_SHT4x.pdf` | see file | n/a in text | heater | `cfc2abf309d81c3a9b777ca0340c2fe3e8da307b5e54fdac4cf79f9d83ce6583` | https://sensirion.com/media/documents/FEE9F039/65D6156F/HT_AN_Heater_Decontamination_SHT4x.pdf |
| `Sensirion_AppNotes_Sensors_Specification_Statement.pdf` | not read for revision | n/a | accuracy definitions | `628707d7fed58323f83789c167854562afd7b316423d3daf846451bd05f97125` | https://sensirion.com/media/documents/13FA5FD4/6163F845/Sensirion_AppNotes_Sensors_Specification_Statement.pdf |
| `Sensirion_Humidity_Sensors_Testing_at_Ambient_Conditions.pdf` | V3 | October 2022 | testing | `45f19fbbd44c0fe3aad13e79a0fd8c74114e1bf86bdc4d68de978464861e4765` | https://sensirion.com/media/documents/17D5076D/6350F402/Sensirion_Humidity_Sensors_Testing_at_Ambient_Conditions.pdf |
| `Sensirion_REACH-RoHS-HalFree_Humidity-Temperature.pdf` | n/a | March 2026 | material declaration | `68a1cc1777fcf000353c2796029ead6911c5a0ef1909440220b1c9e278c0d4ee` | https://sensirion.com/media/documents/9152E5A6/69E080A2/Sensirion_REACH-RoHS-HalFree_Humidity-Temperature.pdf |

### SCD41-D-R1

| File (in `datasheets/SCD41-D-R1/`) | Revision | Date | Kind | SHA-256 | URL |
|---|---|---|---|---|---|
| `CD_DS_SCD4x_Datasheet_D1.pdf` | V1.7 | April 2025 | datasheet | `9bbb142d27ba1b92f6701d88a3994c99b1b6a79f2036d022076f74cadc1a3f86` | https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf |
| `Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf` | V2.0 | February 2025 | handling, assembly, storage | `700107ae0d8e3690843b0fe0408420934d1b1b97d3cbad14c4d53c077a07b190` | https://sensirion.com/media/documents/170361AA/67AB03AA/Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf |
| `Sensirion_CO2_Sensors_SCD4x_design-in_guide.pdf` | V1.1 | March 2022 | design-in | `3947abd60a2783bbdd6c0c1135d0e50209c13bfae2f134b180cbcede9fefd585` | https://sensirion.com/media/documents/0D0C9129/623B1183/Sensirion_CO2_Sensors_SCD4x_design-in_guide.pdf |
| `CD_AN_Sensor_Operation_Guide_D1.pdf` | V1 | October 2026 | operation | `2ce9676b091c952326bed981ea7a706a5af1b6f81729a6c5a62133bd40529ce6` | https://sensirion.com/media/documents/9D6E378D/6AC75EB6/CD_AN_Sensor_Operation_Guide_D1.pdf |
| `Sensirion_CO2_Sensors_SCD4x_testing_guide.pdf` | n/a | January 2021 | testing | `0fc7c009ab0c455845622106dd40f8b468ecaca8d1f84b1fe7bed34277b8cba6` | https://sensirion.com/media/documents/7E9BD4B5/6183F7BE/Sensirion_CO2_Sensors_SCD4x_testing_guide.pdf |
| `CalibrationCertification_SCD4.pdf` | n/a | May 2022 | calibration | `09dade372287c8979343f945c23cde21b0c70bd4b702dbed2717f10456bd5816` | https://sensirion.com/media/documents/42FA3069/62860E63/CalibrationCertification_SCD4.pdf |
| `CD_IN_SCDxx_Transmissive_and_photoacoustic_NDIR_sensing_D1.pdf` | n/a | n/a | principle note | `8cbb31dda5c447af7846139015fd13d1f13a71aaadf5308e3f24acb5263a932d` | https://sensirion.com/media/documents/9E7DA521/627C2C8D/CD_IN_SCDxx_Transmissive_and_photoacoustic_NDIR_sensing_D1.pdf |
| `Sensirion_REACH-RoHS-HalFree_CO2-Sensors.pdf` | n/a | March 2026 | material declaration | `c8061a44f63593a897607f00bed3c6f6569fe166bef5d6f75da5b24790888240` | https://sensirion.com/media/documents/54BDF766/69E07F5E/Sensirion_REACH-RoHS-HalFree_CO2-Sensors.pdf |

### SGP41-D-R4

| File (in `datasheets/SGP41-D-R4/`) | Revision | Date | Kind | SHA-256 | URL |
|---|---|---|---|---|---|
| `Sensirion_Gas_Sensors_Datasheet_SGP41.pdf` | V1.0 | December 2021 | datasheet | `331f35ed1f027a74ec79b302763f7adb920759bc055b3d2ada17822bb0005bec` | https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf |
| `GAS_AN_SGPxx_HandlingAndAssemblyInstructions_D1.pdf` | V1.2 | November 2020 | handling, assembly, storage | `518092b04bf42b237fddd0675984a2b95686124b1277f0d88c370fe3d1f07259` | https://sensirion.com/media/documents/C16AA7D5/6440F28E/GAS_AN_SGPxx_HandlingAndAssemblyInstructions_D1.pdf |
| `Sensirion_Gas_Sensors_Datasheet_GAS_SGP4x_Design-In_Guide_D1.pdf` | V1.0 | August 2020 | design-in | `05a9d521904b7110cd1249fda444ca9662ba5f3fda939626fd5d9698d07bbb00` | https://sensirion.com/media/documents/C87B1A6C/616452A3/Sensirion_Gas_Sensors_Datasheet_GAS_SGP4x_Design-In_Guide_D1.pdf |
| `GAS_AN_SGP41_QuickTestingGuide_D1.pdf` | V0.1 | November 2021 | testing | `bf1a282629e82e993ff6d54a866543889ee3a505734ecb0e2894f7f8eb435ddb` | https://sensirion.com/media/documents/1EF1B5BE/618CF369/GAS_AN_SGP41_QuickTestingGuide_D1.pdf |
| `GAS_AN_SGP4x_BuildingStandards_D1_1.pdf` | V1 | March 2023 | application | `c9746e6bf7ffa13d68f43ba784650cd490d99bbe4753e42589e71f90a9605214` | https://sensirion.com/media/documents/4B4D0E67/6520038C/GAS_AN_SGP4x_BuildingStandards_D1_1.pdf |
| `Info_Note_Integration_VOC_NOx_Sensor.pdf` | n/a | n/a | info note | `21f54ae69deb11f95031b096f071990f3a05cd07147b07630597e4c881acb86e` | https://sensirion.com/media/documents/ACD82D45/6294DFC0/Info_Note_Integration_VOC_NOx_Sensor.pdf |
| `Sensirion_REACH-RoHS-HalFree_Multipixel-Gas-Sensors.pdf` | n/a | March 2026 | material declaration | `4f35dbdae6b3a3aef011f260c04c1af28edbe5d4d30fc0d1e43a1e5df09e01fa` | https://sensirion.com/media/documents/7D988F80/69E08069/Sensirion_REACH-RoHS-HalFree_Multipixel-Gas-Sensors.pdf |

### BMP581

| File (in `datasheets/BMP581/`) | Revision | Date | Kind | SHA-256 | URL |
|---|---|---|---|---|---|
| `bst-bmp581-ds004.pdf` | BST-BMP581-DS004-13 (1.13) | April 2025 | datasheet | `ddcf4202c4fdf2ab6ad86f22b67ba4d2471d76b9ce510397cacfe398400ab439` | https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf |
| `bst-bmp5xy-hs000.pdf` | BST-BMP5xy-HS000-00 (1.0) | July 2021 | handling, soldering, mounting | `f551f3226712b34592c448cae77d589fdaccf9361db23eb59a0c4eca2e2c1cb3` | https://www.bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bmp5xy-hs000.pdf |
| `bst-bmp5xy-sp000.pdf` | 1.4 | October 2026 | shipment and packaging | `b14ae96d45a536f6ee52322206235a009c3d2593e0672ecce6b16713e70e3123` | https://www.bosch-sensortec.com/media/boschsensortec/downloads/shipment_and_packaging_details/bst-bmp5xy-sp000.pdf |
| `bst-bmp581-fl000.pdf` | n/a | n/a | flyer | `72f4606f819c17f417886cfb1af0df76e4b24ff004411c04ee8aa6bcaa7f4060` | https://www.bosch-sensortec.com/media/boschsensortec/downloads/product_flyer/bst-bmp581-fl000.pdf |

### ICS-43434

| File (in `datasheets/ICS-43434/`) | Revision | Date | Kind | SHA-256 | URL |
|---|---|---|---|---|---|
| `DS-000069-ICS-43434-v1.2.pdf` | 1.2 | 08/29/2016 | datasheet | `6f87312bec5078aef44866f4e765137aad0a085b144f3a4f27d697f28f68b0c8` | https://d17t6iyxenbwp1.cloudfront.net/s3fs-public/2026-03/DS-000069-ICS-43434-v1.2.pdf |
| `AN-100-00-MEMS-Microphone-Handling-and-Assembly-Guide-v1.5_3.pdf` | 1.5 | 7/12/2017 | handling, assembly, storage, reflow | `27b580b89a239a98f545cd0f3676b60052d69518fdee49348a9661ac74c0ece0` | https://d17t6iyxenbwp1.cloudfront.net/s3fs-public/2026-03/AN-100-00-MEMS-Microphone-Handling-and-Assembly-Guide-v1.5_3.pdf |
| `AN-1003_Mounting_and_Connecting.pdf` | 1.0 | 12/31/2013 | mounting | `5e64b5a04ed9fea9a24c49808b8b4f626015b87a19bce57ce03b455d5404cb90` | https://d17t6iyxenbwp1.cloudfront.net/s3fs-public/2026-03/AN-1003%20%E2%80%93%20Recommendations%20for%20Mounting%20and%20Connecting%20InvenSense%20MEMS%20Microphones_1.pdf |
| `AN-1124_Sealing_Bottom_Port.pdf` | 1.0 | 3/21/2014 | sealing | `58421f657cc0d3eb5d59d3b4915a0f04c3ccc57a9f163b130dab6b8c35df2c4f` | https://d17t6iyxenbwp1.cloudfront.net/s3fs-public/2026-03/AN-1124%20Recommendations-for-Sealing-InvenSense-Bottom-Port_0.pdf |
| `Analog-and-Digital-MEMS-Microphone-Design-Considerations_0.pdf` | 1.0 | 12/31/2013 | white paper | `f213c12e2f8a157b7e779dcc72c18eef146c4f2e60d947300b79a576ab2e2c8b` | https://d17t6iyxenbwp1.cloudfront.net/s3fs-public/2026-03/Analog-and-Digital-MEMS-Microphone-Design-Considerations_0.pdf |
| `TDK_PCN-000772_via_DigiKey.pdf` | PCN-000772 | Jan 15, 2026 | maker end-of-life notice, franchised distributor copy | `2fe286cb87cd9e7e23de1c661cc1f885ca5c091f4a3a7c02aff8701e793a9338` | https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8884/PCN-000772_.pdf |

### VEML6031X00

| File (in `datasheets/VEML6031X00/`) | Revision | Date | Kind | SHA-256 | URL |
|---|---|---|---|---|---|
| `veml6031x00.pdf` | 80007 Rev. 1.4 | 18-Dec-2025 | datasheet | `92425f2d2505978e3a69804e30708cdb86e516bd89441857c12bf222918406a1` | https://www.vishay.com/docs/80007/veml6031x00.pdf |
| `designingveml6031x00.pdf` | 80201 | 08-Dec-2025 | design-in app note | `e1eef148d96e8ef5ce712a0e3bcec5218a50a2d6cf3a553045f95b1a54bde98f` | https://www.vishay.com/docs/80201/designingveml6031x00.pdf |
| `sensorboardguideveml6031x00.pdf` | 80303 Rev. 1.1 | 13-Oct-2025 | board guide | `a3cd3144bff4bcd41ba2f02b4c442f70cdcfe46318ba8dfb87214495e0c26a06` | https://www.vishay.com/docs/80303/sensorboardguideveml6031x00.pdf |
| `assembly.pdf` | 80080 Rev. 1.4 | 31-Aug-2018 | assembly and soldering (generic optoelectronics) | `a29ef5d456af5819fbf833a559b830c3c19b3429b9b60c694413621bd3de8d87` | https://www.vishay.com/docs/80080/assembly.pdf |
| `handlinginstructions.pdf` | 80060 Rev. 1.5 | 14-Jan-08 | ESD, cleaning (generic optoelectronics) | `4b263e6e47418e0b53a8947b6e415c75f8b223a411e50be68e14c4c4fee3e1fe` | https://www.vishay.com/docs/80060/handlinginstructions.pdf |
| `veml6046x00.pdf` | 80173 Rev. 1.3 | 12-Mar-2025 | other part, same package and footprint | `ed27c868cdffc0bc5f9c58152389ba9fa26c0dd3b0efa3e5b434081d4996c543` | https://www.vishay.com/docs/80173/veml6046x00.pdf |
| `designing_agc_with_veml6031x00.pdf` | 80379 | 05-Jul-2023 | white paper | `0635ba67899a34501cfb7e58401441fff4f0d79e543110d000b1fe8f99ceb8fd` | https://www.vishay.com/docs/80379/designing_agc_with_veml6031x00.pdf |
| `usingcodelibrary.pdf` | 80289 | 17-Mar-2025 | software note | `087eb701d0457d033ebba9b31c9f2c233ecd21dbc6a7e982215a70b3a438a602` | https://www.vishay.com/docs/80289/usingcodelibrary.pdf |
