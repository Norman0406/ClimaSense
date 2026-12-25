# Recheck of sources, groups discretes, module-connectors, resistors, power, sensors (2026-12-25)

Checked against `preorder/2026-12-24/datasheets/sources-<group>.md`. Documents were downloaded again from the listed URLs (curl, default User-Agent) into a temporary folder. Page and figure locations and key figures are not repeated: the 12-24 pages still apply.

## Differences

- **Newer revisions: none found.** Nothing new was saved into `datasheets/`.
- Local copies: all 247 listed file entries exist in `RUN/datasheets/` and their SHA-256 equals the page's value.
- Regenerated files, content unchanged: five Yageo part spec sheets (one page each; only the 'Generated' date differs); Vishay 20043 `crcwhpe3.pdf` (11 pages; same text and page images, new hash `2a83e7791d38d96a3c37519804aee9fe71fa32d8c328b83a6f81384ccd0e41d6`).
- Web pages with other bytes but identical visible text and document links: onsemi (MBR0530T1G, still 'Active'), five TI product pages, SGMICRO SGM2210, LCSC viewer (J1), buy-lcd guidelines.
- Maker pages of SHT45, SCD41, SGP41, BMP581, VEML6031X00 and HLK-LD2410S list the same datasheet and handling file addresses as before; Hi-Link's download list for HLK-LD2412 still names manual V1.03 (hash equal).
- Sunlord: the JLC record's file for C54731 is still the 2025/5/8 catalogue (same hash). The record's other link (`lcsc.com/datasheet/..._C54731.pdf`) returned a 14-page print of an LCSC web page, not a datasheet: rejected.
- **Could not be checked:** PMEG3020EP newer than v.3 (assets.nexperia.com 403 again); D1 at Everlight's main site (en.everlight.com 404; the two regional copies are current); GDEY0213B74 at Good Display (product page 404; reseller copy and SSD1680 copy unchanged); ICS-43434 at TDK's product pages (refused on 12-24, not retried; the CDN and DigiKey files are unchanged); UNI-ROYAL later revision listed only on its site (not rechecked beyond the direct file URL).
- Not refetched: JLC part-page snapshots, two superseded Everlight mirrors without URL, the 12-23 copy of the SGM2210 page.
- Not repeated today: searches for PCNs, errata or second documents beyond the listed ones (e.g. the SCD4x 'Update240319' letter and Vishay PIN-OPT-10696 remain unobtained).

## JLCPCB record, 2026-12-24 to 2026-12-25

- Part number, package text and class: **no difference** on any line present on both days.
- Records only on 12-24 (not on today's list): C602037 CL21A226MAYNNNE, C1855726 TPD2E2U06DCKR. Only on 12-25: C1523 (C50, capacitors group).
- Other changes: stock, presale count, prices, signed link parameters; `shopCostPrice` for C45783, C96446, C128401, C2864845.
- Stock to watch (stock / canPresale): SW1,SW2 C127481 192 / -700 (was 210 / -689; minimum purchase 40); U5 C5221601 3792 / -168 (was 3574 / -361); U6 C3659362 186 / -15 (was 191 / -6); R42 C25869 1074 / 1042 (was 1174 / 1141); U8 C5362283 rose to 25424 (was 15474). The meaning of a negative presale count is not established.

## Lines

Stock column: stockCount / canPresale today (yesterday). 'Documents current' counts every file entry of the part's folder on the 12-24 pages; the remainder are those named under Differences.

| Ref | LCSC | Maker part number | Main document | Revision | SHA-256 | Status | Documents current | Stock |
|---|---|---|---|---|---|---|---|---|
| D1 | C264519 | 19-337/R6GHBHC-A01/2T | `everlightamericas_A01-2T.pdf` | DSE-0002657 Rev.8 | `fa40c68ef943e2a4ee677457633b18a2f7c4f2dd9b94a34f303b4e7b2c0442cc` | current | 2 of 4 | 8341 / 6550 (was 9162 / 7400) |
| D2,D3,D4,D5 | C82046 | MBR0530T1G | `mbr0530t1-d.pdf` | Rev. 9 | `972e5a34e1815bc41e4718c424e5cbfdfdc51fd400d13760c2b31110e028c284` | current | 5 of 6 | 123702 / 120648 (was 124226 / 121191) |
| D6 | C513108 | PMEG3020EP,115 | `PMEG3020EP_v3_lcsc.pdf` | v.3 (LCSC copy) | `e7de6323e57bac110cf05094f92e93e5cbeb8dcad7b9e6036b8f38e455ac22c9` | current | 2 of 3 | 29391 / 29363 (was 29436 / 29408) |
| F1 | C210355 | MF-FSMF010X-2 | `mf-fsmf.pdf` | Rev. K, 09/26 | `1eea8b7793e05ea6b02c2df7b58120bf5823d74c01671ddc08259389fc006603` | current | 3 of 4 | 13909 / 13329 (was 15141 / 14498) |
| L1 | C3151182 | XAL4020-222MEC | `xal4000.pdf` | Doc 806, 02/25/26 | `b26cf975bd56a807173b05665bddd49ed49323400330eb8f6fa63e24ff6d7d15` | current | 5 of 5 | 8713 / 8065 (was 8766 / 8124) |
| L2 | C54731 | SWPA4030S470MT | `sunlord_swpa4030s_series_alfatec.pdf` | spec Rev.11; also catalogue 2025/5/8 `11a72408…` | `b8dce93b47f4127c607e3cd0080f25ce32798f2d4dc17d7fb8063c9297ac2b21` | current | 3 of 4 | 16818 / 16526 (was 15589 / 15295) |
| Q1 | C469327 | SI1308EDL-T1-GE3 | `si1308edl_63399.pdf` | 63399 Rev. C | `a86d6f766f259d8b170a01081f577055f37b527257a0f9af497c8f2c33625c9a` | current | 13 of 14 | 19418 / 18614 (was 19478 / 18685) |
| J1 | C165948 | TYPE-C-31-M-12 | `lcsc_drawing_datasheet-host.pdf` | rev A, 2020-12-08 | `6ae33d50ac47820114661138dc4e4659f40fdc5d4f485b46685dfec338da1a9e` | current | 6 of 6 | 183260 / 164267 (was 193289 / 176753) |
| J5 | C3249999 | KH-FPC0.5-H2.0SMT-24P-QCHF | `kinghelm_drawing_packing.pdf` | drawing M, packing N | `c254dce3b7a18cf44cc3b445718a5be4734d676695abded625053bebe2d8cfe0` | current | 5 of 5 | 946 / 945 (was 946 / 945) |
| SW1,SW2 | C127481 | SKRTLBE010 | `product_spec_skrtlbe010_en.pdf` | KRT-701 .201707 | `54c3a8b04460904608fabb655dd99a0e6322baef5d88bb96525ea2f5523157c7` | current | 8 of 8 | 192 / -700 (was 210 / -689) |
| U4 | C5366877 | ESP32-C6-WROOM-1-N8 | `esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf` | v1.4 | `163020762fa6d499e0c611c5a13e78ad9d4720b421c6bc5e14e16fc748862b73` | current | 13 of 13 | 2814 / 1073 (was 2887 / 1070) |
| R1,R2 | C25905 | 0402WGF5101TCE | `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11 (as far as checkable) | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current | 2 of 2 | 8447089 / 7553510 (was 8544996 / 7657986) |
| R3 | C478872 | PTFR0402B470RP9 | `RESI_PTFR_maker.pdf` | V9 | `343907ef9d221b1ae4351e383760979862a9df6583d5d9b368f8bd50ee6094ce` | current | 3 of 3 | 46061 / 45934 (was 46061 / 45927) |
| R4 | C2693064 | PTFR0402B150RP9 | `RESI_PTFR_maker.pdf` | V9 | `343907ef9d221b1ae4351e383760979862a9df6583d5d9b368f8bd50ee6094ce` | current | 3 of 3 | 4215 / 2918 (was 4215 / 2918) |
| R6,R7,R8,R37 | C25744 | 0402WGF1002TCE | `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11 (as far as checkable) | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current | 2 of 2 | 36579186 / 30542056 (was 37256989 / 31190826) |
| R9,R51,R52,R53 | C25104 | 0402WGF3300TCE | `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11 (as far as checkable) | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current | 2 of 2 | 2009329 / 1745848 (was 2043843 / 1781767) |
| R10,R11,R29,R30,R43,R47 | C25076 | 0402WGF1000TCE | `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11 (as far as checkable) | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current | 2 of 2 | 7625970 / 6312555 (was 7778000 / 6465966) |
| R12,R13 | C25879 | 0402WGF2201TCE | `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11 (as far as checkable) | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current | 2 of 2 | 4703731 / 4219942 (was 4797698 / 4326098) |
| R14 | C25121 | 0402WGF470KTCE | `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11 (as far as checkable) | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current | 2 of 2 | 137854 / 110018 (was 150278 / 130545) |
| R15,R20,R21,R25,R26,R27 | C25741 | 0402WGF1003TCE | `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11 (as far as checkable) | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current | 2 of 2 | 14600433 / 12364768 (was 14808205 / 12578194) |
| R18 | C105578 | RC0603FR-071ML | `PYU-RC_Group_51_RoHS_L.pdf` | V.14 | `7b6f0ae72708ca4b38126f84b5407a3e970a94cb60bc1a0afdaeb25a23d839bb` | current | 5 of 5 | 2992657 / 2902600 (was 2998473 / 2909390) |
| R19 | C2078808 | CRCW08052R20FKEAHP | `crcwhpe3.pdf` | 20043, 17-Mar-2026 | `aa3d4ca4e8b49f08561b3cd8c6ab585baecac9ddb1f6287bd20d29cec4cfa3ab` | current | 3 of 3 | 12573 / 11487 (was 12586 / 10889) |
| R22 | C25900 | 0402WGF4701TCE | `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11 (as far as checkable) | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current | 2 of 2 | 13280418 / 11049164 (was 13581239 / 11361754) |
| R28,R32 | C25778 | 0402WGF3303TCE | `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11 (as far as checkable) | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current | 2 of 2 | 506797 / 382361 (was 501706 / 377101) |
| R33 | C26083 | 0402WGF1004TCE | `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11 (as far as checkable) | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current | 2 of 2 | 3540446 / 2951963 (was 3584939 / 2996926) |
| R34,R44 | C852585 | RT0402BRD07196KL | `PYU-RT_1-to-0.01_RoHS_L.pdf` | V.17 | `00a9148c2958122200e8a93292e389392a795adcfe40562d6ca4f690d1e5d7d1` | current | 5 of 5 | 13638 / 13555 (was 13618 / 13534) |
| R35 | C852538 | RT0402BRD07150KL | `PYU-RT_1-to-0.01_RoHS_L.pdf` | V.17 | `00a9148c2958122200e8a93292e389392a795adcfe40562d6ca4f690d1e5d7d1` | current | 5 of 5 | 47975 / 44957 (was 58387 / 55303) |
| R36 | C8329 | 0402WGF4302TCE | `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11 (as far as checkable) | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current | 2 of 2 | 620836 / 591774 (was 622982 / 594088) |
| R38 | C728557 | RT0402BRD0726K1L | `PYU-RT_1-to-0.01_RoHS_L.pdf` | V.17 | `00a9148c2958122200e8a93292e389392a795adcfe40562d6ca4f690d1e5d7d1` | current | 5 of 5 | 5996 / 5842 (was 6016 / 5864) |
| R39 | C190095 | RT0402BRD0710KL | `PYU-RT_1-to-0.01_RoHS_L.pdf` | V.17 | `00a9148c2958122200e8a93292e389392a795adcfe40562d6ca4f690d1e5d7d1` | current | 5 of 5 | 1600564 / 1222711 (was 1643161 / 1295616) |
| R40 | C25792 | 0402WGF4702TCE | `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11 (as far as checkable) | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current | 2 of 2 | 3673230 / 3130654 (was 3746204 / 3205688) |
| R41 | C25779 | 0402WGF3302TCE | `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11 (as far as checkable) | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current | 2 of 2 | 1497442 / 1323150 (was 1533016 / 1361028) |
| R42 | C25869 | 0402WGF1651TCE | `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11 (as far as checkable) | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current | 2 of 2 | 1074 / 1042 (was 1174 / 1141) |
| R45,R46 | C313850 | CRCW08051R00FKEAHP | `crcwhpe3.pdf` | 20043, 17-Mar-2026 | `aa3d4ca4e8b49f08561b3cd8c6ab585baecac9ddb1f6287bd20d29cec4cfa3ab` | current | 3 of 3 | 4154 / 4058 (was 4708 / 4610) |
| U1 | C915089 | TPD2E2U06QDCKRQ1 | `tpd2e2u06-q1.pdf` | SLLSEJ9E | `dca8b4e0bc48d8fceac96882eb49bd629c3c627ee259196ec19a42a115b1a0c6` | current | 7 of 7 | 1633 / 1358 (was 1791 / 1461) |
| U2 | C3032935 | TPS62932DRLR | `tps62932.pdf` | SLUSEA4D | `16ec2eac43c7374eb9e7edd7df7bdb24de6862f695e1582c68716ced4820e5f6` | current | 6 of 6 | 10418 / 10316 (was 10451 / 10351) |
| U3 | C5151474 | SGM2210-3.3XN5G/TR | `SGM2210.pdf` | B.2 | `a39798955b531ff73c1ccd495f4aefe4a91a5c11463a01f5f5364da9d9fd83ea` | current | 7 of 8 | 5170 / 2604 (was 5264 / 2663) |
| U13,U14 | C128401 | TPS25200DRVR | `tps25200.pdf` | SLVSCJ0F | `a73f82cc605addc515814fa83c1e629c2d7478a2d8cfd738c52d6d4810e6dd03` | current | 4 of 4 | 9863 / 9241 (was 9981 / 9353) |
| U15 | C2864845 | TPS259474LRPWR | `tps25947.pdf` | SLVSFC9C | `8f96de389903091650d4f462dcfad3210071c3ae7093623a7978f34baf8a65b4` | current | 7 of 7 | 7200 / 6688 (was 6707 / 6276) |
| U16 | C5218924 | TLV803EA30DBZR | `tlv803e.pdf` | SLVSES2J | `63952e401ebc990645372b4c55ca3a5235da84aa004d68fd91d1d9c42bf96a18` | current | 4 of 4 | 11339 / 10342 (was 11349 / 10348) |
| U5 | C5221601 | SHT45-AD1B-R2 | `HT_DS_Datasheet_SHT4x_V7.3.pdf` | V7.3 | `8db4a43f17149b76811cfb504caaeca4ef844ddc710cb9b45905c51c7ddfe3c2` | current | 10 of 10 | 3792 / -168 (was 3574 / -361) |
| U6 | C3659362 | SCD41-D-R1 | `CD_DS_SCD4x_Datasheet_D1.pdf` | V1.7 | `9bbb142d27ba1b92f6701d88a3994c99b1b6a79f2036d022076f74cadc1a3f86` | current | 10 of 10 | 186 / -15 (was 191 / -6) |
| U7 | C3659325 | SGP41-D-R4 | `Sensirion_Gas_Sensors_Datasheet_SGP41.pdf` | V1.0 | `331f35ed1f027a74ec79b302763f7adb920759bc055b3d2ada17822bb0005bec` | current | 8 of 8 | 1326 / 1246 (was 1326 / 1253) |
| U8 | C5362283 | BMP581 | `bst-bmp581-ds004.pdf` | DS004-13 | `ddcf4202c4fdf2ab6ad86f22b67ba4d2471d76b9ce510397cacfe398400ab439` | current | 5 of 5 | 25424 / 25085 (was 15474 / 15365) |
| U11 | C5656610 | ICS-43434 | `DS-000069-ICS-43434-v1.2.pdf` | 1.2 (maker pages refused on 12-24) | `6f87312bec5078aef44866f4e765137aad0a085b144f3a4f27d697f28f68b0c8` | current | 6 of 6 | 3163 / 2835 (was 3593 / 3268) |
| U12 | C3678616 | VEML6031X00 | `veml6031x00.pdf` | 80007 Rev. 1.4 | `92425f2d2505978e3a69804e30708cdb86e516bd89441857c12bf222918406a1` | current | 11 of 11 | 3116 / 3114 (was 3116 / 3113) |
| Panel on J5 | - | GDEY0213B74 | `GDEY0213B74-spec-laskakit.pdf` | Rev 1.0 (reseller copy) | `63ba1b38eae3cd69998be833b8834247843067517dadd0af812b10787680a137` | current | 4 of 5 | not on BOM |
| J6 option | - | HLK-LD2412 | `manual_V1.03_zh.pdf` | V1.03 | `2d8181482869a9acdc05d447bc88cf2534c865239ad5ca13b0ce1b3f7dd904f0` | current | 7 of 7 | not on BOM |
| J6 option | - | HLK-LD2410S | `manual_V1.04_zh.pdf` | V1.04 | `3fc2d884ace04f86a8ea41e5c2da34f69efc0340612713b4c4f08712d792f174` | current | 7 of 7 | not on BOM |

TI general notes (`_ti-general/`, 5 files: SPRABY1B, SLUA271C, SPRA953D, SLUAAF1, SLVA289C): 5 current.

## Entries not counted as current

| Folder | File | Status |
|---|---|---|
| 19-337_R6GHBHC-A01_2T | `mirror_chipsmall.pdf` | superseded/older snapshot, not refetched |
| 19-337_R6GHBHC-A01_2T | `mirror_chipdip.pdf` | superseded/older snapshot, not refetched |
| MBR0530T1G | `jlcpcb-part-page.html` | not refetched (today's JLC record used) |
| PMEG3020EP,115 | `jlcpcb-part-page.html` | not refetched (today's JLC record used) |
| MF-FSMF010X-2 | `jlcpcb-part-page.html` | not refetched (today's JLC record used) |
| SWPA4030S470MT | `jlcpcb-part-page.html` | not refetched (today's JLC record used) |
| SI1308EDL-T1-GE3 | `jlcpcb-part-page.html` | not refetched (today's JLC record used) |
| GDEY0213B74 | `project-copy_GDEY0213B74-specification-2021-03-17.pdf` | could not be checked |
| SGM2210-3.3XN5G_TR | `SGM2210.html` | superseded/older snapshot, not refetched |
