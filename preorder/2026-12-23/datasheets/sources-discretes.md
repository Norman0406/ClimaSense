# Sources: group discretes (ClimaSense rev 2.0), gathered 2026-12-23

Part numbers behind the LCSC numbers were checked against `evidence/jlc-stock-2026-12-23.json`. All six match the given maker part numbers. "Not stated" means not found in the documents listed below. It does not prove the maker states it nowhere.

## One row per line

| Ref | LCSC | Maker part number (maker) | JLC record: stock / library | Temperature | Max reflow | Passes | MSL | Lifecycle | Newest datasheet vs project |
|---|---|---|---|---|---|---|---|---|---|
| D2, D3, D4, D5 | C82046 | MBR0530T1G (onsemi) | 125562 / expand (extended) | Tj -65..+125 °C, Tstg -65..+150 °C (ds p2) | 260 °C for 10 s, lead and mounting surface (ds p1); MSL temperature 260 (product page) | not stated | 1 (onsemi product page) | Active (product page). Only NRVB0530T3G is marked discontinued (ds p1) | Rev. 9, same revision as cited |
| D6 | C50603 | PMEG3050EP,115 (Nexperia) | 15111 / expand | Tj max 150 °C, Tamb -55..+150 °C, Tstg -65..+150 °C (ds p2) | not stated (ds: reflow and wave suitable, p1) | not stated | not stated by Nexperia in anything obtained | not stated (maker site refused; ds is a "Product data sheet") | 1 Jan 2023 v.3, identical file to cited |
| F1 | C210355 | MF-FSMF010X-2 (Bourns) | 15141 / expand | operating -40..+85 °C; storage recommended +40 °C / 70 % RH max (ds p1) | 260 °C peak, 20-40 s within 5 °C (ds p3) | not stated | formally not offered; "if applied" MSL 1 for MF-FSMF (MF1821 p1) | not stated | Rev. K 09/26, identical file to cited |
| L1 | C3151182 | XAL4020-222MEC (Coilcraft) | 8871 / expand | ambient -40..+125 °C with 40 °C-rise Irms; part max +165 °C; storage -55..+165 °C, taped -55..+80 °C (806-1) | 260 °C, 40 s (806-1); Doc 362 p3: +260 ±5 °C for 20-40 s | 3 (806-1; Doc 362 p3) | 1 (806-1) | not stated (product page refused) | 806, 02/25/26, identical file to cited |
| L2 | C54731 | SWPA4030S470MT (Sunlord) | 15677 / expand | -40..+125 °C including self-heating; packaged storage -10..+40 °C, 70 % RH max (Rev.11 p4) | 260 °C, max 5 s at max temperature, 60-90 s above 217 °C (Rev.11 p11) | 2 reflows max; iron 1 time (Rev.11 p11) | not stated | not stated | Rev.11 identical to cited. A 2025-05-08 sheet cited by the 2026-12-19 evidence page was NOT obtained |
| Q1 | C469327 | SI1308EDL-T1-GE3 (Vishay Siliconix) | 19649 / expand | TJ, Tstg -55..+150 °C (ds p1) | 260 °C peak (ds p1); 73257: 260 +0/-5 °C, 20-40 s | not stated | not stated | not stated | S14-1997 Rev. C, identical file to cited |

Prices and data sheet links are in the JLC record; `dataManualUrl` links that were tried returned an HTML page, not a PDF.

## Documents per part

All retrieved 2026-12-23. Files are in `datasheets/<maker part number>/`.

### MBR0530T1G

| File | Revision | Date | Role | URL | SHA-256 |
|---|---|---|---|---|---|
| `mbr0530t1-d.pdf` | MBR0530T1/D Rev. 9 | Oct 2024 | datasheet (current) | https://www.onsemi.com/pdf/datasheet/mbr0530t1-d.pdf | `972e5a34e1815bc41e4718c424e5cbfdfdc51fd400d13760c2b31110e028c284` |
| `case425-04.pdf` | 98ASB42927B, case 425 Issue H | 29 Feb 2024 | package drawing and footprint | https://www.onsemi.com/download/package-drawing/pdf/425-04.pdf | `7cbfe63d2e74098aea4c68f4be7da1fe205d62f9498c473b8e1a2c5d39f28ee1` |
| `SOLDERRM-D.pdf` | SOLDERRM/D Rev. 15 | Mar 2025 | soldering, stencil, reflow, storage (datasheet points to it) | https://www.onsemi.com/pub/Collateral/SOLDERRM-D.PDF | `0e4f1aad62d4d48f01c8533fe6437cb114ac7752f054ca38f2735cfd9b61ed9b` |
| `BRD8011-D.pdf` | BRD8011/D Rev. 49 | Oct 2026 | tape and reel (datasheet points to it) | https://www.onsemi.com/pub/Collateral/BRD8011-D.PDF | `66af25e91b6eb60b90f245a5f5c926e375fa1218fe57a6f85a5b71ca7c756505` |
| `onsemi-product-page.html` | web page | fetched 2026-12-23 | status, MSL, MSL temperature | https://www.onsemi.com/products/discrete-power-modules/schottky-diodes-schottky-rectifiers/mbr0530t1g | `73a87ffbb26523aa083e483fe6f76ada0280155ccb067ae8f19be7f65734bb00` |
| `mbr0530-d_other-orderable.pdf` | MBR0530/D Rev. 2 | Mar 2019 | REJECTED: datasheet of a different orderable, not MBR0530T1G | https://www.onsemi.com/pdf/datasheet/mbr0530-d.pdf | `7e31d0726aa90232431805b79bd8ea67e4dadd213989b38498033b58307ac628` |

### PMEG3050EP,115

| File | Revision | Date | Role | URL | SHA-256 |
|---|---|---|---|---|---|
| `lcsc-copy.pdf` | PMEG3050EP v.3 | 1 Jan 2023 | datasheet (current known), LCSC copy of the maker PDF; byte-identical to the project's cited Nexperia file | https://datasheet.lcsc.com/datasheet/pdf/937470279fb81970d7c86a3788d96a25.pdf?productCode=C50603 | `35c7ba4dff4c4e4c39da084178751e30af87fbdc4faf1d3164b67940ace4ce39` |
| `octopart-NXP-2009.pdf` | NXP Rev. 01 | 10 Dec 2009 | SUPERSEDED (history only) | https://datasheet.octopart.com/PMEG3050EP,115-NXP-Semiconductors-datasheet-69028038.pdf | `856974bec5c09709c39d52dae3060f2ba35e67386f62f6b24c78a495b2ab8064` |
| `AN10365_nxp.pdf` | AN10365 Rev. 8 | 1 Oct 2021 | general reflow note, NXP edition; not a Nexperia-hosted current issue | https://www.nxp.com/docs/en/application-note/AN10365.pdf | `2de57b5be1534f1ed6e3c1235382eb139c0e53954a3724b3e09feb95233d4cc8` |

### MF-FSMF010X-2

| File | Revision | Date | Role | URL | SHA-256 |
|---|---|---|---|---|---|
| `mf-fsmf.pdf` | MF-FSMF Series Rev. K | 09/26 | datasheet (current) | https://www.bourns.com/docs/product-datasheets/mf-fsmf.pdf | `1eea8b7793e05ea6b02c2df7b58120bf5823d74c01671ddc08259389fc006603` |
| `msl_mf.pdf` | MF1821 Rev. M | 10/25 | moisture classification note (datasheet points to it) | https://www.bourns.com/docs/RoHS-MSL/msl_mf.pdf | `8fee0094f7353d2622541f88296d73ee59c2987af5205327588a9c78193076c4` |

### XAL4020-222MEC

| File | Revision | Date | Role | URL | SHA-256 |
|---|---|---|---|---|---|
| `xal4000.pdf` | Document 806 | 02/25/26 | datasheet (current) | https://www.coilcraft.com/getmedia/6adcb47d-8b55-416c-976e-1e22e0d2848c/xal4000.pdf | `b26cf975bd56a807173b05665bddd49ed49323400330eb8f6fa63e24ff6d7d15` |
| `Doc362_SolderingSMT.pdf` | Document 362 | 06/15/18 | soldering (datasheet points to it) | https://www.coilcraft.com/pdfs/Doc362_SolderingSMT.pdf | `0e85c77e5f56f16f969dcf718cf84aad3e3b252c1fb351c1b9bbcd19e0db5373` |
| `Doc787_PCB_Washing.pdf` | Document 787 | 03/26/18 | washing (datasheet points to it) | https://www.coilcraft.com/pdfs/Doc787_PCB_Washing.pdf | `d7896385ee7b4971bd72f1f2d45cdcab9d05f349dbd3c1bc9b625d6faafa5a54` |
| `Doc755_Solder_Reflow_Profile.pdf` | Document 755 | 03/30/21 | reflow guideline | https://www.coilcraft.com/getmedia/36ca91a6-36bc-418b-88e0-7c318b2bed9b/Doc755_Solder_Reflow_Profile.pdf | `0b869b9fee5416cc5aa0286cb98e867b39b128ff2c5e3fb9181513e9c25780ea` |
| `Doc1248_Selecting_Flux.pdf` | Document 1248 | 01/05/15 | flux selection | https://www.coilcraft.com/getmedia/b5e8aa90-c66c-4064-8acc-51564a8884cb/Doc1248_Selecting_Flux.pdf | `390c04fa2d368199aecfb7821a1b70a6243520dae1a312d01c540d80a7d6dd12` |

### SWPA4030S470MT

| File | Revision | Date | Role | URL | SHA-256 |
|---|---|---|---|---|---|
| `sunlord_swpa4030s_series_alfatec.pdf` | SPEC SWPA1102230000 Rev.11 | no date printed (PDF modified 2023-06-09) | series specification, distributor copy; same file as the project cites | https://www.alfatec.de/fileadmin/productfiles/datasheets/sunlord_swpa4030s_series.pdf | `b8dce93b47f4127c607e3cd0080f25ce32798f2d4dc17d7fb8063c9297ac2b21` |
| `sunlordinc-SWPA-series-20221122.pdf` | SWPA series catalogue 2022 | Revised 2022/05/15 | newest maker-hosted sheet obtained | https://www.sunlordinc.com/uploads/files/20221122/SWPA%20series%20of%20SMD%20Power%20Inductor.pdf | `f08f8c1a753b71e4104101bcc60d2bb77f10ea4ecb5777e897f15d3283a9e266` |
| `sunlord-family-szlcsc.pdf` | SWPA series catalogue | Revised 2019/04/01 | SUPERSEDED, LCSC storage | https://atta.szlcsc.com/upload/public/pdf/source/20260722/2E1AF3DDC73E718387934E6B7AB7AF01.pdf | `ba3a26d87ed1085ba1b6ccac960a9f6fda7b66899f7902d1fdf6ef1980bec6e9` |
| `sunlord-family-chipdip.pdf` | SWPA series catalogue | Revised 2018/08/28 | SUPERSEDED, third-party copy | https://static.chipdip.ru/lib/080/DOC013080199.pdf | `2eb01dec219ec178fee0ed4b2d915e90236f8c8ee7e95bd366f57360ec0c9429` |

### SI1308EDL-T1-GE3

| File | Revision | Date | Role | URL | SHA-256 |
|---|---|---|---|---|---|
| `si1308edl_63399.pdf` | 63399, S14-1997-Rev. C | 06-Oct-14 | datasheet (current), includes AN826, AN813, drawing 71153 | https://www.vishay.com/docs/63399/si1308edl.pdf | `a86d6f766f259d8b170a01081f577055f37b527257a0f9af497c8f2c33625c9a` |
| `AN826_72601.pdf` | 72601 (AN826) | 21-Jan-08 | minimum pads | https://www.vishay.com/docs/72601/landpatternsc-70-3lead.pdf | `814d4ccc7b04f1451110f2c39e63484c56ddcbe9522282afed2ca0d366717c77` |
| `AN813_71236.pdf` | 71236 (AN813) | 12-Dec-03 | pads and thermal | https://www.vishay.com/docs/71236/71236.pdf | `6c4e252d8f579b3ea59442c79a3c46fe962a624a4864256968850867b5d0aa17` |
| `package_71153.pdf` | 71153, DWG 5549 Rev. C | 06-Jul-01 | package drawing | https://www.vishay.com/docs/71153/71153.pdf | `ba3aa75c6a74eda887f79e5c603b1d51f48858a6415171bce40e21f5d9aadc31` |
| `tape_71203.pdf` | 71203 Rev. F | 18-Oct-10 | tape | https://www.vishay.com/docs/71203/71203.pdf | `23a42834520426ecbc8be52a675aa306016b401aa974c896745cf6edd13f71aa` |
| `reel_71385.pdf` | 71385, ECN E26-0051 Rev. CI | 26-Jan-2026 | reel | https://www.vishay.com/docs/71385/reel93-5211-x.pdf | `0fa2184e0799cce1637b5cd34e520aace3dbac146457b71e09c64319d68d0a94` |
| `orientation_72720.pdf` | 72720, T-05206 Rev. BO | undated | device orientation in tape | https://www.vishay.com/docs/72720/deviceorientationsot23.pdf | `41b5a84a04e988abce2cfe3fa49356a6ea67235aee3181906acb2d448d427363` |
| `marking_72869.pdf` | 72869 | 15-Dec-2020 | marking | https://www.vishay.com/docs/72869/partmarkinfosc70.pdf | `0288b2e24d893d907ebb3face1ebcec07207f6b90e4f18fa3ae7c50684b84810` |
| `reliability_73257.pdf` | 73257 | 17-Nov-05 | classification reflow profile (J-STD-020C) | https://www.vishay.com/doc?73257 | `4f84531b63ba2719bdb468e3d4a8a04f99b08920500916a78bd2420c23f8e84c` |
| `reliability_70134.pdf` | 70134 | 04-Apr-2019 | process reliability | https://www.vishay.com/docs/70134/siliconrelia300m.pdf | `b9400d6e960e468ff1c6ebf768cc742de04a796cb3f9bd9aa434cb3dd1c80c12` |
| `life_72539.pdf` | 72539 | 23-Apr-12 | life test | https://www.vishay.com/docs/72539/silicon.pdf | `2466a325fd3ffb04e154e9a18d158c79f4f812aacc28058b2fc28cd892d306bf` |
| `ordering_78217.pdf` | 78217 | 13-Aug-2020 | ordering codes | https://www.vishay.com/docs/78217/lvmorderinginformation.pdf | `16e27f190e1bb1d6024d15f764377e3acc5b3fce018c00cb58f4d8ef68b042b0` |
| `product-page.html` | web page | fetched 2026-12-23 | shows no MSL or lifecycle text | https://www.vishay.com/en/product/63399/ | `ec837777c603b6c5e95311c5ea2cd2e175163540da9c9624a6e1fe1b35b02097` |

## Where to find things, and key figures

### MBR0530T1G
- Pinout: pin 1 cathode (band), pin 2 anode. Drawing 425-04 p1 (also ds p4).
- Absolute maximum (ds p2): VRRM/VR 30 V; IF(AV) 0.5 A at TL = 100 °C; IFSM 5.5 A; Tstg -65..+150 °C; TJ -65..+125 °C; dv/dt 1000 V/µs; ESD HBM > 8000 V, MM > 400 V.
- Electrical (ds p2): VF max 0.375 V at 0.1 A, 0.43 V at 0.5 A; IR max 130 µA at 30 V, 20 µA at 15 V (25 °C). Thermal: RθJA 206 °C/W (1 x 0.5 inch pad per lead), RθJL 150 °C/W.
- Recommended operating conditions: no such table.
- Package (425-04): body E 2.69 (2.54-2.84) x D 1.60 (1.40-1.80), H 3.68 (3.56-3.86), A 0.94-1.35, b 0.51-0.71 mm.
- Land pattern (425-04 p1; ds p4): two pads 0.91 x 1.22 mm, 3.27 mm between centres.
- Stencil: SOLDERRM p9 (PDF p10): for SOD-123 opening 1:1 with the pad; typical stencil 0.008 inch (0.20 mm).
- Soldering/handling: ds p1 (260 °C, 10 s); SOLDERRM reflow profiles (PDF p16, p43-44), storage and handling of drypacked parts AND8003 (PDF p61 onward; written for moisture-sensitive dry-packed parts); BRD8011 tape orientation.

### PMEG3050EP,115
- Pinout: pin 1 K (marking bar), pin 2 A (ds p1, Table 2). Marking A7 (p2).
- Limiting values (p2): VR 30 V; IF(AV) 5 A (δ 0.5, 20 kHz; Tsp ≤ 130 °C, or Tamb ≤ 35 °C on ceramic board); IFSM 70 A (8 ms square); Ptot 0.625 / 1.05 / 2.1 W by board; Tj 150 °C.
- Thermal (p3): Rth(j-a) 200 / 120 / 60 K/W; Rth(j-sp) 12 K/W.
- Electrical (p4): VF max 275/340/360 mV at 1/3/5 A; IR typ 2.6 mA, max 8 mA at 30 V, 25 °C.
- Recommended operating conditions: no such table.
- Package (Fig. 14, p8): body 3.6-4.0 x 2.3-2.7 x 0.9-1.1 mm, overall 4.4-5.0 mm, lead width 1.6-1.9 mm.
- Land pattern and stencil (Fig. 15, p8, reflow): lands 1.4 x 2.1 mm, paste 1.2 x 1.9 mm, centres 4.4 mm; other figures printed: 6.2, 4.2, 3.4, 2.5 mm. Wave footprint Fig. 16, p9.
- Mounting/handling: none beyond "suitable for both reflow and wave soldering" (p1). Difference between editions: the 2009 NXP Rev. 01 says reflow is the only recommended method; the 2023 sheet says reflow and wave. Revision history (p10): v.3 changed the part to non-automotive qualification.
- AN10365 (NXP Rev. 8, general, not specific to SOD128): MSL floor life and reflow peak guidance (SAC peak above 235 °C, not above 260 °C). Do not take it as a part-specific MSL or pass rating.

### MF-FSMF010X-2
- Pinout: two terminals, no polarity shown. Marking II for MF-FSMF010X (p3).
- Ratings (p1): Vmax 15 V; Imax 40 A; Ihold 0.10 A, Itrip 0.30 A at 23 °C; Rmin 0.90 Ω, R1max 6.00 Ω; time to trip 1.0 s max at 0.50 A; tripped power 0.5 W typ.
- Ihold derating (p2): 0.13 / 0.12 / 0.11 / 0.10 / 0.08 / 0.07 / 0.06 / 0.05 / 0.03 A at -40 / -20 / 0 / 23 / 40 / 50 / 60 / 70 / 85 °C.
- Recommended operating conditions: no separate table.
- Package (p2): A 1.45-1.85, B 0.65-1.05, C 0.30-0.65, D min 0.20 mm; terminals Ni/Au.
- Land pattern (p2): pads 0.70 ± 0.05 x 1.00 ± 0.05 mm, gap 1.00 ± 0.05 mm (so 1.70 mm centres, 2.40 mm outer).
- Stencil: not stated. p3 only warns that excess solder may cause a short circuit.
- Reflow (p3): ramp 3 °C/s max; preheat 150-200 °C, 60-180 s; above 217 °C 60-150 s; peak 260 °C; within 5 °C 20-40 s; ramp down 6 °C/s max; 25 °C to peak 8 min max. Body top-side temperature. Hand soldering not recommended; wave only with the part on the side away from the heat.
- Handling (p6): allow room for thermal expansion; avoid mechanical stress, rigid potting, lubricants, silicone oils, solvents (xylene, toluene).
- Moisture (MF1821 p1): floor life unlimited at ≤ 30 °C / 85 % RH if MSL 1 is applied.

### XAL4020-222MEC
- Pinout: non-polar. Dash/stripe marks the start (short) lead; connect the high dv/dt node there for lowest EMI (806-4).
- Ratings (806-1): 2.2 µH ±20 %; DCR 35.20 typ / 38.70 max mΩ; SRF 52 MHz typ; Isat 5.6 A (30 % drop, typ); Irms 4.0 A (20 °C rise), 5.5 A (40 °C rise); operating voltage 60 V. The maker calls Irms reference only, not absolute maximum.
- Recommended operating conditions: no separate table (temperature figures above).
- Package (806-4): 4.0 ± 0.3 x 4.0 ± 0.3 mm, height max 2.1 mm for -222; terminals 0.82 ± 0.05 wide, 1.57 ± 0.25, 3.25 typ long. Terminations tin-silver over copper.
- Land pattern (806-4): two lands 0.98 x 3.4 mm, 2.37 mm centre to centre.
- Stencil: not stated. Doc 362 p2: fillet about the height of the terminal, set amount by trial.
- Mounting/handling: Doc 362 (reflow preferred; Coilcraft specifies no board profile, p2); Doc 755 (starting guideline: preheat 150-200 °C 60-120 s, peak 255-260 °C, 30 s within 5 °C, above 217 °C 60-150 s); Doc 787 (solvent resistance tested; cleaning systems not tested, ultrasonic may fatigue parts); Doc 1248 (flux; remove residue completely is advised).
- Packaging (806-4): 1000 per 7-inch reel, 12 mm tape, 8 mm pitch.

### SWPA4030S470MT
- Pinout: two terminals, non-polar (no polarity given).
- Ratings (Rev.11 p12, row 470; same figures in the 2022 catalogue p193): 47 µH ±20 %; SRF min 8.4 MHz; DCR 0.579 max / 0.445 typ Ω; Isat 0.95 max-column / 1.00 typ A (30 % drop); Irms 0.72 / 0.80 A (rise below / about 40 °C from 20 °C); part temperature must not exceed 125 °C (p13).
- Recommended operating conditions: no separate table.
- Package (Rev.11 p4): A, B 4.0 ± 0.2; C 3.0 max; D 3.3 ± 0.2; E 0.95 ± 0.2 mm. Terminal coplanarity Δf 0.1 mm max.
- Land pattern (Rev.11 p4; catalogue 2022 p187): a (gap) 1.90, b (pad width) 1.10, c (pad length) 3.70 mm, all typ. Catalogue prints F = 2.1 ± 0.2 mm between terminals.
- Stencil: not stated.
- Reflow (Rev.11 p11): preheat 150-200 °C 60-120 s; above 217 °C 60-90 s; max 260 °C; max 5 s at max; 2x max; SAC305; reflow only. Figure on p6/p11: ramp up 3 °C/s, down 6 °C/s, 25 °C to peak 8 min.
- Iron repair (p11): preheat 150 °C, tip 350 °C max, 3 s, 30 W max, once; do not touch the part; a removed part is not reused.
- Handling and storage (p11): no magnets, no shock, no ultrasonic cleaning, no hard tweezers, machine depanelling recommended; -10..+40 °C, 70 % RH; use within one year of delivery.
- Catalogue 2022 and the older 2018/2019 editions give the same 470 row and no reflow limit was found in their text.
- Note: the Rev.11 text prints -40..+125 °C as "operating and storage" for the unpacked chip.

### SI1308EDL-T1-GE3
- Pinout: SOT-323 / SC-70 top view: 1 G, 2 S, 3 D (ds p1; AN813 p1). Marking KG.
- Absolute maximum (ds p1): VDS 30 V; VGS ±12 V; ID 1.4 A (TC 25 °C), 1.5 A (TA 25 °C, 1 x 1 inch FR4, t = 10 s); IDM 6 A (300 µs); IS 0.4 A; PD 0.5 W (TC 25 °C) / 0.4 W (TA 25 °C); TJ -55..+150 °C. RthJA 250 typ / 300 max °C/W (t ≤ 10 s), 360 max steady state; RthJF 225 / 270.
- Electrical (ds p2): VGS(th) 0.6-1.5 V; RDS(on) max 0.132 Ω at 10 V, 0.144 Ω at 4.5 V, 0.185 Ω at 2.5 V; Qg 1.4 typ / 2.1 max nC at 4.5 V.
- Recommended operating conditions: no such table.
- Package (71153; ds p7): D 1.80-2.20, E 1.80-2.40, E1 1.15-1.35, A 0.90-1.10, b 0.25-0.40, e 0.65 BSC, e1 1.20-1.40, L 0.10-0.30 mm.
- Land pattern (72601 AN826; ds p10): pads 0.559 wide x 0.648 long mm; two lower pads 0.686 apart (outer 1.803); gap between rows 1.143 (outer 2.438). "Minimum pads".
- Stencil: not stated by Vishay.
- Soldering: ds p1 peak 260 °C; 73257 appendix A J-STD-020C profile (ramp 3 °C/s; 150-200 °C 60-180 s; above 217 °C 60-150 s; 260 +0/-5 °C; 20-40 s; down 6 °C/s; 8 min). 73257 refers to a Pb-free summary sheet (doc?49321) for exceptions; it was not fetched.
- Difference seen: AN813 (2003) gives RthJF 285 typ / 340 max and RthJA 360 typ / 430 max °C/W for the SC-70 3-pin; the datasheet (2014) gives lower figures.

## Revisions compared with what the project cites
- `docs/research/rev-2.0-sources.csv`: D6, F1, L1, L2, Q1 files are byte-identical to what was obtained. D2-D5 `MBR0530T1.pdf` has a different SHA-256 (`bdb4bc1d…` there, `972e5a34…` now); the file fetched now is Rev. 9, Oct 2024, the revision the later evidence pages cite. The older file was not available to compare, so what differs in bytes is unknown.
- `rev-2.0-preorder-evidence-2026-12-12.md`: onsemi SOLDERRM, BRD8011, case 425-04 and all Vishay documents have matching hash prefixes. Its LCSC copy of MBR0530T1/D Rev. 8 (Dec 2014) is superseded by Rev. 9. Its onsemi datasheet hash `eff854dc…` also differs from today's, same revision label.
- No project-cited revision is older than the one found, except the superseded LCSC Rev. 8 copy above. The reverse holds for L2: the project mentions Sunlord sheets revised 2023/06/01 (12-12 page) and 2025-05-08 (12-19 page), both newer than the 2022 catalogue obtained here, and neither was obtained. Their content was not compared.

## Gaps, refusals and rejected sources
- Nexperia: every request to `assets.nexperia.com` and `www.nexperia.com` returned HTTP 403. Not retried around. No SOD128 package, reflow footprint or packing document, no MSL statement, no lifecycle state. Mouser and Farnell downloads timed out or were reset. The datasheet came from LCSC.
- Coilcraft product page: HTTP 403. No lifecycle state.
- Bourns product page and the "Multifuse Soldering Recommendations" document that the datasheet names: HTTP 403 at bourns.com; the Mouser mirror reset the connection. That document is MISSING.
- Sunlord: no document list found on sunlordinc.com; the 2023/2025 sheets not found (LCSC product and datasheet pages for C54731 gave no PDF link); MSL, stencil and lifecycle not stated.
- Vishay: no MSL, pass count, stencil or lifecycle state in the documents or product page; doc?49321 not fetched.
- onsemi: number of reflow passes not stated for the part.
- MF-FSMF010X-2, XAL4020, SWPA4030S: no errata found. MBR0530T1G, PMEG3050EP, SI1308EDL: no errata found. No PCN search was done.
