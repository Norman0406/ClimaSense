# Primary sources: group sensors (U5, U6, U7, U8, U11, U12)

Gathered 2026-12-24. Stock, class and price come from `evidence/jlc-stock-2026-12-24.json` (JLCPCB was not queried again).
Facts only, no design judgement. Page numbers are PDF page numbers of the files listed below.

## Lines

| Ref | LCSC | Maker part (JLC record; matches the maker's document) | JLC: class, stockCount / canPresale, price at 1 | Temperature, deg C | Max reflow | Passes | MSL | Lifecycle |
|---|---|---|---|---|---|---|---|---|
| U5 | C5221601 | Sensirion SHT45-AD1B-R2 (ds p22: 3.000.645, 2500 pcs) | extended, 3574 / -361, 5.6885 | op -40..125, storage -40..150 (p10); best performance 5..60 (p7) | 260, 30 s (handling p5) | max 3 (handling p5 footnote 6) | 1 | "active" (sensirion.com product page) |
| U6 | C3659362 | Sensirion SCD41-D-R1 (ds p27: 3.000.960, reel of 60) | extended, 191 / -6, 21.0931 | op -10..60; storage recommended 10..50, short term -40..70 (ds p4) | 245, 30 s (ds p26) | **once only** (ds p26, handling p5) | 1 | "active" (product page) |
| U7 | C3659325 | Sensirion SGP41-D-R4 (ds p20: 3.000.060, 2500 pcs) | extended, 1326 / 1253, 8.9723 | abs op -20..55, short-term storage -40..70 (ds p7); recommended op -10..50, storage 5..30 (ds p6) | 245, 30 s (ds p19) | no maximum stated; assemble in the last cycle | 1 (handling p3) | "active" (product page) |
| U8 | C5362283 | Bosch BMP581 | extended, 15474 / 15365, 2.1996 | op -40..85, storage -40..125 (ds p10, p13) | **no numeric reflow peak** (J-STD-002E Pb-free; 260 / 40 s is named for manual unsoldering only, ds p71) | ds p71: "tested for up to 3"; HSMI p5: "suitable to up to 6" (**differ**) | 1 | no statement found |
| U11 | C5656610 | TDK InvenSense ICS-43434 | extended, 3593 / 3268, 4.2281 | biased -40..85, storage -55..150 (ds p8) | 260 +0/-5, 20..30 s within 5 deg C (ds p9, AN-100 p2) | no maximum stated (qualification preconditioning used 3, AN-100 p2) | 1 (AN-100 p4) | **EOL, PCN-000772** |
| U12 | C3678616 | Vishay VEML6031X00 (ds p1, reel MOQ 3000) | extended, 3116 / 3113, 1.1299 | op and storage -40..110 (ds p2) | 260 max; 255 for max 30 s (ds p14) | max 2 (assembly note 80080 p2, generic) | **2a, floor life 4 weeks** (ds p1, p14) | no statement found |

The meaning of a negative canPresale value was not established. JLC gives no data-sheet link for C5221601 and an empty one for C3659325.

## Findings, gaps and rejected options

### Currency of the cached documents
- All 42 cached documents with a URL were downloaded again from that URL on 2026-12-24: **every one is byte-identical ("still current")**. The product pages of SHT45, SCD41, SGP41, BMP581 and VEML6031X00 link the same datasheet and handling files (no newer file name).
- ICS-43434: "still current" only for the URLs used (TDK's CloudFront host, DigiKey PCN). The maker's product pages refused (invensense.tdk.com 503, product.tdk.com 403), so a newer DS 1.2 / AN-100 1.5 at the maker **could not be checked there**. A search result shows no revision above 1.2.
- No newer datasheet revision was found for any of the six parts.

### Newly added documents (not in the cache)
- SCD41: Sensirion information letter 224901 of 09.12.2022 (DigiKey copy): peak reflow raised 235 to 245 deg C, second-source microphone, laser QR marking, SCD41 accuracy upgrade from 22.05.2023. **A later update (file name "Update240319") was not obtained**: mouser.com timed out, media.futureelectronics.com answered 403. STEP model of the SCD4x.
- SHT45: information letter 250901 of 26.02.2025 (datasheet re-release, ordering data only; does not name SHT45-AD1B).
- SGP41: the STEP file Sensirion links on the SGP41 page is named for **SGP40**.
- VEML6031X00: flyer 48821 (Chinese), white paper 80328 (04-Feb-2022), type designation code 80083 Rev. 1.5 (does not decode "VEML" parts). None changes a soldering or electrical figure.
- BMP581: shuttle board flyer BST-BMP581-SF000-01.
- **Not obtained:** Vishay notice PIN-OPT-10696-2026-REV-2 (23 Feb 2026, names VEML6031X00): docs.rs-online.com and tti.com answered 403. Search-result text only says: tape-and-reel drawing unchanged, updated date code. Not verified against the document.
- Considered and not kept or not fetched: Vishay 80125 tape and reel (IR receivers only, removed); Vishay 3D-model and software archives (not downloaded); TDK AN-1068 (flex PCB), AN-1112, AN-1140, AN-000088 (referenced by TDK documents, not about soldering this part; not fetched); Sensirion info notes on MOX output, VOC/NOx index and transition guides (not about mounting).

### Project citations older than the current document
- `docs/hardware/footprints.md` line 79 and `hardware/rev-2.0/tools/gen_models.py` cite SCD4x datasheet **v1.5** (current 1.7; footprints.md lines 155 and 175 already cite 1.7). Changes after 1.5 (ds p28-30): MSL 3 changed to 1 and bake table removed; supply wording clarified; polarity mark note and bottom view in figure 3; thermal-relief-hole keep-free area added, figure 4 clarified; reel diameters; software commands; SCD43 added.
- `footprints.md` lines 13 and 82 and `gen_models.py` cite **BST-BMP580-DS004-02** (predecessor part). The BMP581 datasheet is DS004-13 (April 2025). Package pads in DS004-13 figure 30 are 0.25 x 0.275 mm (p68), the land pattern of figure 32 (p69) is larger. footprints.md line 37 already discusses the revision 2.0 lands.

### Conflicts and limits inside the documents
- **U8 land size**: ds p69 text and HSMI p5: footprint +25 um per side (from 0.25 x 0.275 pads this is 0.30 x 0.325). Figure 32 on the same page labels the lands "0.325x0.3", the two figures in the other order.
- **U8 passes**: 3 tested (ds p71) against up to 6 (HSMI p5); ds p74 history also mentions "solder drift after 5 times reflow".
- **U8 stand-off**: ds p71 at least 25 um; HSMI p15 at least 50 um. Stencil at least 60 um (HSMI p5). HSMI body text says BMP580 although the cover says BMP5xy. No BMP581 errata found. The HSMI's application note on fast temperature changes is on request only (p11): not obtained.
- **U12 app note 80201 p2**: text says "VDD (pin 4)"; its figure 2 and datasheet p2 / p12 give VDD = pin 6, GND = pins 1 and 4.
- **U12**: maximum VDD 3.6 V is both the recommended and the absolute maximum. No stencil drawing.
- **U5**: no stencil drawing or thickness, although handling p5 points to the datasheet for it. Stand-off 50-75 um.
- **U11 end of life**: PCN-000772 p1-2: notice 15 Jan 2026, last-time buy 15 Jun 2026 (passed), last shipment 15 Jan 2027; alternates named T5837, T5838, T5848 (no drop-in statement). ICS-43432 is on the same list.
- **Reflow profile figures that differ between these parts** (same board): SCD41 peak 245, above 220 deg C < 60 s, ramp up < 3 K/s, down < 4 K/s (ds p26); SGP41 peak 245, above liquidus < 150 s, ramp down < 4 K/s (ds p19, handling p3); ICS-43434 recommends ramp 1.25 K/s, about 50 s above 217 deg C, at most 5 min from 25 deg C to peak (AN-100 p2); VEML6031X00 ramp up max 3, down max 6 K/s, max 100 s above 217 deg C (ds p14).
- No board wash for U5, U6, U7; no liquid at the port for U8, U11. No vapour phase for U6, U11; not recommended for U5, U7, U8.
- LCSC's datasheet copies (wmsc.lcsc.com) answered 403: not compared.

## Where to find things (document = the part's datasheet unless named)

| Part | Pinout | Absolute maximum | Recommended operating | Land pattern | Stencil | Mounting and handling |
|---|---|---|---|---|---|---|
| SHT45 | p17 fig. 18: 1 SDA, 2 SCL, 3 VDD, 4 VSS; die pad on no pin | p10 table 6: pins -0.3..VDD+0.3 V; HBM 2 kV, CDM 500 V | p9 table 4: VDD 1.08..3.6 V, slew <= 20 V/ms; p7: 5..60 deg C, 20..80 %RH | p16 fig. 17: four lands 0.5 x 0.3 mm, row pitch 0.8, column centres 1.4; no other copper under the part, die pad not soldered | none; stand-off 50-75 um (handling p5) | p15 (MSL, use within 1 year); handling p2-7 (no wash, rework <= 5 s at 350 deg C); design guide |
| SCD41 | p5 table 6: 6, 20 GND; 7 VDD; 9 SCL; 10 SDA; 19 VDDH; 21 centre GND pads (4); others DNC on floating soldered pads | p4 table 5: supply -0.3..6.0 V; I/O -0.3..VDD+0.3 V; input current -280..100 mA | p4 table 4: VDD 2.4..5.5 V, ripple <= 30 mVpp, peak 175 typ / 205 max mA at 3.3 V; VIH >= 0.65 VDD | p24 fig. 4a: 20 lands 1.5 x 0.8 mm on 1.25 pitch plus 4.8 x 4.8 centre area; 0.6 mm dia free at thermal relief hole | p24 fig. 4b (perimeter apertures 1.25 x 0.55, four centre apertures); thickness to be adapted | p24-26; handling p2-6 (nozzle < 4.4 mm outer, < 5 N; no extra flux; later hand soldering <= 200 deg C at sensor, p5) |
| SGP41 | p7 table 6: 1 VDD, 2 VSS, 3 SDA, 4 to ground, 5 VDDH, 6 SCL; die pad = GND | p7 table 5: VDD, VDDH -0.3..3.6 V; HBM 2 kV, CDM 500 V | p5 table 2: VDD, VDDH 1.7..3.6 V; p6 table 4: -10..50 deg C | p19 fig. 18: six lands 0.55 x 0.4 mm, pitch 0.8, column centres 2.3; centre 1.25 x 1.7 with 0.3 chamfer; NSMD | p19: 125-150 um thick; centre aperture 1.05 x 1.5 | p19; handling p2-5 (nozzle inner dia > 2 mm, <= 4 N, no contact in central 1.5 mm, no tape on membrane, no wash) |
| BMP581 | p46 table 28: 1 VDDIO, 2 SCK, 3 VSS, 4 SDI, 5 SDO, 6 CSB, 7 INT, 8 VSS, 9 VSS, 10 VDD | p13 table 6: VDD, VDDIO -0.3..4.3 V; I/O VDDIO+0.3 V | p10 table 4: VDD 1.71..3.6 V, VDDIO 1.08..3.6 V, ramp 0.01..10 ms (series 10 ohm if faster, p13) | p69 fig. 32: ten lands "0.325x0.3", pitch 0.5, rows 1.525 apart; >= 200 um between pads; no mask, vias or traces under the part, 20 um mask clearance | HSMI p5: >= 60 um, no overprint | p71; HSMI p5, p10-18 (placement, port and light protection, stand-off) |
| ICS-43434 | p10 table 8: 1 WS, 2 LR, 3 GND, 4 SCK, 5 VDD, 6 SD (0.1 uF at VDD, 100 k pull-down on SD) | p8 table 6: VDD -0.3..3.63 V; pins -0.3..VDD+0.3 or 3.63 V; 160 dB SPL; 10,000 g | p4: VDD 1.65..3.63 V | p17 fig. 13: five lands 0.522 x 0.600 mm, port ring 1.025 / 1.625 mm dia; PCB hole >= 0.5 mm | p17 fig. 14: 0.422 x 0.500, ring 1.125 / 1.625 with four 0.10 gaps; AN-100 p1: 75 um | p18; AN-100 p1-4 (no air or vacuum at port, no wash, ultrasonic or vapour phase, force <= 1 kg); AN-1003; AN-1124 |
| VEML6031X00 | p2 and p12: 1 GND, 2 SDA, 3 INT (open drain), 4 GND, 5 SCL, 6 VDD | p2: VDD 0..3.6 V; Tj 110 deg C; 50 mW | p2: VDD 2.5..3.6 V; bus 1.7..3.6 V | p12 (drawing 6.550-5357.01-4): four side lands 0.79 x 0.85 mm (1.2 apart), two end lands 0.85 x 0.79 mm | none | p11 (dust, scratches, IPA), p14 (dry pack, profile; bake 192 h at 40 deg C, < 5 %RH); 80201 p2 (100 nF) |

## Documents

"Same" = downloaded again today from the URL and byte-identical with the cached file. "New" = first obtained today.

### SHT45-AD1B-R2

| File (in `datasheets/SHT45-AD1B-R2/`) | Revision | Date | Check | SHA-256 | URL |
|---|---|---|---|---|---|
| `HT_DS_Datasheet_SHT4x_V7.3.pdf` | V7.3 | June 2026 | same | `8db4a43f17149b76811cfb504caaeca4ef844ddc710cb9b45905c51c7ddfe3c2` | https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf |
| `HT_Handling_Instructions_SHTxx.pdf` | V9 | June 2025 | same | `80be25deb1b1539668fb7dd6b15285f6e8c8fccd0be95b71c9deb13256231060` | https://sensirion.com/media/documents/6D95AA80/6840311F/HT_Handling_Instructions_SHTxx.pdf |
| `Sensirion_Humidity_Temperature_Design_Guide.pdf` | V2 | March 2024 | same | `b7db78c1e8a80000411c258b9a86b2c588fbf6ee5b315cc05c728f3ab2a20662` | https://sensirion.com/media/documents/FC5BED84/662B494D/Sensirion_Humidity_Temperature_Design_Guide.pdf |
| `Sensirion_Guide_contamination_HT_SHT_EN.pdf` | V1.2 | November 2026 | same | `84a46b9af1bc03ec893c486e9b1d770908b6a8284e3cc4c9568780d9008614e8` | https://sensirion.com/media/documents/D1297BA5/6B0D668A/Sensirion_Guide_contamination_HT_SHT_EN.pdf |
| `Application_Note_Creep_Mitigation_SHT4x.pdf` | V1 | April 2022 | same | `6e5dc99ba74cd06f23bea856e7abeb3c361faa8fa6eca64637710e1097d214dd` | https://sensirion.com/media/documents/A88858C9/629626D4/Application_Note_Creep_Mitigation_SHT4x.pdf |
| `HT_AN_Heater_Decontamination_SHT4x.pdf` | not stated | March 2022 | same | `cfc2abf309d81c3a9b777ca0340c2fe3e8da307b5e54fdac4cf79f9d83ce6583` | https://sensirion.com/media/documents/FEE9F039/65D6156F/HT_AN_Heater_Decontamination_SHT4x.pdf |
| `Sensirion_AppNotes_Sensors_Specification_Statement.pdf` | not stated | April 2021 (latest date in text) | same | `628707d7fed58323f83789c167854562afd7b316423d3daf846451bd05f97125` | https://sensirion.com/media/documents/13FA5FD4/6163F845/Sensirion_AppNotes_Sensors_Specification_Statement.pdf |
| `Sensirion_Humidity_Sensors_Testing_at_Ambient_Conditions.pdf` | V3 | October 2022 | same | `45f19fbbd44c0fe3aad13e79a0fd8c74114e1bf86bdc4d68de978464861e4765` | https://sensirion.com/media/documents/17D5076D/6350F402/Sensirion_Humidity_Sensors_Testing_at_Ambient_Conditions.pdf |
| `Sensirion_REACH-RoHS-HalFree_Humidity-Temperature.pdf` | n/a | March 2026 | same | `68a1cc1777fcf000353c2796029ead6911c5a0ef1909440220b1c9e278c0d4ee` | https://sensirion.com/media/documents/9152E5A6/69E080A2/Sensirion_REACH-RoHS-HalFree_Humidity-Temperature.pdf |
| `Infoletter250901_via_DigiKey.pdf` | 250901 | 26-Feb-2025 | new | `268e6f6d2613ffc4ec7372c47ab79276711690e3776aa6e664534e1e5c9cf058` | https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/6710/Infoletter250901.pdf |

### SCD41-D-R1

| File (in `datasheets/SCD41-D-R1/`) | Revision | Date | Check | SHA-256 | URL |
|---|---|---|---|---|---|
| `CD_DS_SCD4x_Datasheet_D1.pdf` | V1.7 | April 2025 | same | `9bbb142d27ba1b92f6701d88a3994c99b1b6a79f2036d022076f74cadc1a3f86` | https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf |
| `Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf` | V2.0 | February 2025 | same | `700107ae0d8e3690843b0fe0408420934d1b1b97d3cbad14c4d53c077a07b190` | https://sensirion.com/media/documents/170361AA/67AB03AA/Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf |
| `Sensirion_CO2_Sensors_SCD4x_design-in_guide.pdf` | V1.1 | March 2022 | same | `3947abd60a2783bbdd6c0c1135d0e50209c13bfae2f134b180cbcede9fefd585` | https://sensirion.com/media/documents/0D0C9129/623B1183/Sensirion_CO2_Sensors_SCD4x_design-in_guide.pdf |
| `CD_AN_Sensor_Operation_Guide_D1.pdf` | V1 | October 2026 | same | `2ce9676b091c952326bed981ea7a706a5af1b6f81729a6c5a62133bd40529ce6` | https://sensirion.com/media/documents/9D6E378D/6AC75EB6/CD_AN_Sensor_Operation_Guide_D1.pdf |
| `Sensirion_CO2_Sensors_SCD4x_testing_guide.pdf` | n/a | January 2021 | same | `0fc7c009ab0c455845622106dd40f8b468ecaca8d1f84b1fe7bed34277b8cba6` | https://sensirion.com/media/documents/7E9BD4B5/6183F7BE/Sensirion_CO2_Sensors_SCD4x_testing_guide.pdf |
| `CalibrationCertification_SCD4.pdf` | n/a | May 2022 | same | `09dade372287c8979343f945c23cde21b0c70bd4b702dbed2717f10456bd5816` | https://sensirion.com/media/documents/42FA3069/62860E63/CalibrationCertification_SCD4.pdf |
| `CD_IN_SCDxx_Transmissive_and_photoacoustic_NDIR_sensing_D1.pdf` | n/a | n/a | same | `8cbb31dda5c447af7846139015fd13d1f13a71aaadf5308e3f24acb5263a932d` | https://sensirion.com/media/documents/9E7DA521/627C2C8D/CD_IN_SCDxx_Transmissive_and_photoacoustic_NDIR_sensing_D1.pdf |
| `Sensirion_REACH-RoHS-HalFree_CO2-Sensors.pdf` | n/a | March 2026 | same | `c8061a44f63593a897607f00bed3c6f6569fe166bef5d6f75da5b24790888240` | https://sensirion.com/media/documents/54BDF766/69E07F5E/Sensirion_REACH-RoHS-HalFree_CO2-Sensors.pdf |
| `IN_224901_via_DigiKey.pdf` | 224901 (later update exists, not obtained) | 09.12.2022 | new | `9d4a02fe8c90361d9f1d041466cfd12628fbdadc1e04e5fc46d28c9b64d79168` | https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/4886/IN_224901.pdf |
| `Sensirion_CO2_Sensors_SCD4x_STEP_file.step` | n/a | server date 23 Feb 2023 | new | `663a718de8c4609c4d17738aa1e295ddff0a2b80012d22c4d647fa7e41399df6` | https://sensirion.com/media/documents/260AFF2D/616531AE/Sensirion_CO2_Sensors_SCD4x_STEP_file.step |

### SGP41-D-R4

| File (in `datasheets/SGP41-D-R4/`) | Revision | Date | Check | SHA-256 | URL |
|---|---|---|---|---|---|
| `Sensirion_Gas_Sensors_Datasheet_SGP41.pdf` | V1.0 | December 2021 | same | `331f35ed1f027a74ec79b302763f7adb920759bc055b3d2ada17822bb0005bec` | https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf |
| `GAS_AN_SGPxx_HandlingAndAssemblyInstructions_D1.pdf` | V1.2 | November 2020 | same | `518092b04bf42b237fddd0675984a2b95686124b1277f0d88c370fe3d1f07259` | https://sensirion.com/media/documents/C16AA7D5/6440F28E/GAS_AN_SGPxx_HandlingAndAssemblyInstructions_D1.pdf |
| `Sensirion_Gas_Sensors_Datasheet_GAS_SGP4x_Design-In_Guide_D1.pdf` | V1.0 | August 2020 | same | `05a9d521904b7110cd1249fda444ca9662ba5f3fda939626fd5d9698d07bbb00` | https://sensirion.com/media/documents/C87B1A6C/616452A3/Sensirion_Gas_Sensors_Datasheet_GAS_SGP4x_Design-In_Guide_D1.pdf |
| `GAS_AN_SGP41_QuickTestingGuide_D1.pdf` | V0.1 | November 2021 | same | `bf1a282629e82e993ff6d54a866543889ee3a505734ecb0e2894f7f8eb435ddb` | https://sensirion.com/media/documents/1EF1B5BE/618CF369/GAS_AN_SGP41_QuickTestingGuide_D1.pdf |
| `GAS_AN_SGP4x_BuildingStandards_D1_1.pdf` | V1 | March 2023 | same | `c9746e6bf7ffa13d68f43ba784650cd490d99bbe4753e42589e71f90a9605214` | https://sensirion.com/media/documents/4B4D0E67/6520038C/GAS_AN_SGP4x_BuildingStandards_D1_1.pdf |
| `Info_Note_Integration_VOC_NOx_Sensor.pdf` | n/a | n/a | same | `21f54ae69deb11f95031b096f071990f3a05cd07147b07630597e4c881acb86e` | https://sensirion.com/media/documents/ACD82D45/6294DFC0/Info_Note_Integration_VOC_NOx_Sensor.pdf |
| `Sensirion_REACH-RoHS-HalFree_Multipixel-Gas-Sensors.pdf` | n/a | March 2026 | same | `4f35dbdae6b3a3aef011f260c04c1af28edbe5d4d30fc0d1e43a1e5df09e01fa` | https://sensirion.com/media/documents/7D988F80/69E08069/Sensirion_REACH-RoHS-HalFree_Multipixel-Gas-Sensors.pdf |
| `Sensirion_GAS_SGP40_STEP_File.step` | n/a (SGP40 model) | server date 23 Feb 2023 | new | `e7a04bd3171810eb089319a47ac2702e167bdba1cff8521f8a6d53a533e7b0d7` | https://sensirion.com/media/documents/1B38BCCF/61644FE8/Sensirion_Gas_Sensors_Software_GAS_CD_SGP40_STEP_File.step |

### BMP581

| File (in `datasheets/BMP581/`) | Revision | Date | Check | SHA-256 | URL |
|---|---|---|---|---|---|
| `bst-bmp581-ds004.pdf` | BST-BMP581-DS004-13 | April 2025 | same | `ddcf4202c4fdf2ab6ad86f22b67ba4d2471d76b9ce510397cacfe398400ab439` | https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf |
| `bst-bmp5xy-hs000.pdf` | BST-BMP5xy-HS000-00 | July 2021 | same | `f551f3226712b34592c448cae77d589fdaccf9361db23eb59a0c4eca2e2c1cb3` | https://www.bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bmp5xy-hs000.pdf |
| `bst-bmp5xy-sp000.pdf` | 1.4 | October 2026 | same | `b14ae96d45a536f6ee52322206235a009c3d2593e0672ecce6b16713e70e3123` | https://www.bosch-sensortec.com/media/boschsensortec/downloads/shipment_and_packaging_details/bst-bmp5xy-sp000.pdf |
| `bst-bmp581-fl000.pdf` | n/a | n/a | same | `72f4606f819c17f417886cfb1af0df76e4b24ff004411c04ee8aa6bcaa7f4060` | https://www.bosch-sensortec.com/media/boschsensortec/downloads/product_flyer/bst-bmp581-fl000.pdf |
| `bst-bmp581-sf000.pdf` | BST-BMP581-SF000-01 (1.1) | February 2024 | new | `2f1b48c4d6e710315a5afd227700174a3373fbc2c6f4e3935506a65de54d62eb` | https://www.bosch-sensortec.com/media/boschsensortec/downloads/shuttle_board_flyer/application_board_3_1/bst-bmp581-sf000.pdf |

### ICS-43434

| File (in `datasheets/ICS-43434/`) | Revision | Date | Check | SHA-256 | URL |
|---|---|---|---|---|---|
| `DS-000069-ICS-43434-v1.2.pdf` | 1.2 | 08/29/2016 | same (maker page not reachable) | `6f87312bec5078aef44866f4e765137aad0a085b144f3a4f27d697f28f68b0c8` | https://d17t6iyxenbwp1.cloudfront.net/s3fs-public/2026-03/DS-000069-ICS-43434-v1.2.pdf |
| `AN-100-00-MEMS-Microphone-Handling-and-Assembly-Guide-v1.5_3.pdf` | 1.5 | 7/12/2017 | same | `27b580b89a239a98f545cd0f3676b60052d69518fdee49348a9661ac74c0ece0` | https://d17t6iyxenbwp1.cloudfront.net/s3fs-public/2026-03/AN-100-00-MEMS-Microphone-Handling-and-Assembly-Guide-v1.5_3.pdf |
| `AN-1003_Mounting_and_Connecting.pdf` | 1.0 | 12/31/2013 | same | `5e64b5a04ed9fea9a24c49808b8b4f626015b87a19bce57ce03b455d5404cb90` | https://d17t6iyxenbwp1.cloudfront.net/s3fs-public/2026-03/AN-1003%20%E2%80%93%20Recommendations%20for%20Mounting%20and%20Connecting%20InvenSense%20MEMS%20Microphones_1.pdf |
| `AN-1124_Sealing_Bottom_Port.pdf` | 1.0 | 3/21/2014 | same | `58421f657cc0d3eb5d59d3b4915a0f04c3ccc57a9f163b130dab6b8c35df2c4f` | https://d17t6iyxenbwp1.cloudfront.net/s3fs-public/2026-03/AN-1124%20Recommendations-for-Sealing-InvenSense-Bottom-Port_0.pdf |
| `Analog-and-Digital-MEMS-Microphone-Design-Considerations_0.pdf` | 1.0 | 12/31/2013 | same | `f213c12e2f8a157b7e779dcc72c18eef146c4f2e60d947300b79a576ab2e2c8b` | https://d17t6iyxenbwp1.cloudfront.net/s3fs-public/2026-03/Analog-and-Digital-MEMS-Microphone-Design-Considerations_0.pdf |
| `TDK_PCN-000772_via_DigiKey.pdf` | PCN-000772 | Jan 15, 2026 | same | `2fe286cb87cd9e7e23de1c661cc1f885ca5c091f4a3a7c02aff8701e793a9338` | https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8884/PCN-000772_.pdf |

### VEML6031X00

| File (in `datasheets/VEML6031X00/`) | Revision | Date | Check | SHA-256 | URL |
|---|---|---|---|---|---|
| `veml6031x00.pdf` | 80007 Rev. 1.4 | 18-Dec-2025 | same | `92425f2d2505978e3a69804e30708cdb86e516bd89441857c12bf222918406a1` | https://www.vishay.com/docs/80007/veml6031x00.pdf |
| `designingveml6031x00.pdf` | 80201 | 08-Dec-2025 | same | `e1eef148d96e8ef5ce712a0e3bcec5218a50a2d6cf3a553045f95b1a54bde98f` | https://www.vishay.com/docs/80201/designingveml6031x00.pdf |
| `sensorboardguideveml6031x00.pdf` | 80303 Rev. 1.1 | 13-Oct-2025 | same | `a3cd3144bff4bcd41ba2f02b4c442f70cdcfe46318ba8dfb87214495e0c26a06` | https://www.vishay.com/docs/80303/sensorboardguideveml6031x00.pdf |
| `assembly.pdf` | 80080 Rev. 1.4 | 31-Aug-2018 | same | `a29ef5d456af5819fbf833a559b830c3c19b3429b9b60c694413621bd3de8d87` | https://www.vishay.com/docs/80080/assembly.pdf |
| `handlinginstructions.pdf` | 80060 Rev. 1.5 | 14-Jan-08 | same | `4b263e6e47418e0b53a8947b6e415c75f8b223a411e50be68e14c4c4fee3e1fe` | https://www.vishay.com/docs/80060/handlinginstructions.pdf |
| `veml6046x00.pdf` (other part) | 80173 Rev. 1.3 | 12-Mar-2025 | same | `ed27c868cdffc0bc5f9c58152389ba9fa26c0dd3b0efa3e5b434081d4996c543` | https://www.vishay.com/docs/80173/veml6046x00.pdf |
| `designing_agc_with_veml6031x00.pdf` | 80379 | 05-Jul-2023 | same | `0635ba67899a34501cfb7e58401441fff4f0d79e543110d000b1fe8f99ceb8fd` | https://www.vishay.com/docs/80379/designing_agc_with_veml6031x00.pdf |
| `usingcodelibrary.pdf` | 80289 | 17-Mar-2025 | same | `087eb701d0457d033ebba9b31c9f2c233ecd21dbc6a7e982215a70b3a438a602` | https://www.vishay.com/docs/80289/usingcodelibrary.pdf |
| `dyk-veml6031x00-sc.pdf` | MS24704005-2111 | 2021 | new | `66be2ce81734fb3cdb902cdc8fe44c6a9eedace7308a2833c8ada354c5e8a8e2` | https://www.vishay.com/docs/48821/dyk-veml6031x00-sc.pdf |
| `veml6031x00automotiveals.pdf` | 80328 | 04-Feb-2022 | new | `27ae9b2a7560e106cc0071bc1b22e2f5de12d8171b62b940032d739b92c8cb4e` | https://www.vishay.com/docs/80328/veml6031x00automotiveals.pdf |
| `typedesignationcode.pdf` | 80083 Rev. 1.5 | 02-Sep-2024 | new | `71040607345873689ac95dd7b44c1d7571b704a3f69e33bb3472f450cc427dc9` | https://www.vishay.com/docs/80083/typedesignationcode.pdf |
