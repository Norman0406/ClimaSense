# Sources: group discretes (ClimaSense rev 2.0), gathered 2026-12-24

Part numbers behind the seven LCSC numbers were checked against `evidence/jlc-stock-2026-12-24.json`: all seven match. "Not stated" means not found in the documents listed here; it does not prove the maker states it nowhere. All are JLCPCB "expand" (extended). Stock is from that JLC record.

## One row per line

| Ref | LCSC | Maker part number (maker) | Stock | Temperature | Max reflow | Passes | MSL | Lifecycle | Cached document check |
|---|---|---|---|---|---|---|---|---|---|
| D1 | C264519 | 19-337/R6GHBHC-A01/2T (Everlight) | 9162 | Topr -40..+85 °C, Tstg -40..+90 °C (ds p2) | 260 °C max 10 s (ds p2, p11) | 2 (ds p11) | no level stated; floor life 1 year at ≤ 30 °C / 60 % RH (ds p11) | not stated | Rev.8 still current at both official regional sites. Project CSV cites older Rev.4 |
| D2, D3, D4, D5 | C82046 | MBR0530T1G (onsemi) | 124226 | TJ -65..+125 °C, Tstg -65..+150 °C (ds p2) | 260 °C for 10 s (ds p1); MSL temperature 260 (product page) | part: not stated; AND8003 (SOLDERRM p65) gives max three for dry-packed parts | 1 (onsemi product page; JLC page) | Active (product page); NRVB0530T3G alone discontinued (ds p1) | still current |
| D6 | C513108 | PMEG3020EP,115 (Nexperia) | 29436 | Tj max 150 °C, Tamb -55..+150 °C, Tstg -65..+150 °C (ds p2) | not stated (ds p1: reflow and wave) | not stated | 1 (JLC page; search excerpt of Nexperia product page, not saved) | "Active" only in search excerpts of Nexperia and DigiKey pages (not saved) | new on the board; LCSC copy of v.3, same hash as project CSV |
| F1 | C210355 | MF-FSMF010X-2 (Bourns) | 15141 | operating -40..+85 °C; storage recommended +40 °C / 70 % RH max (ds p1) | 260 °C (ds p3; MF1918) | no number; MF1918: after consecutive reflows still functional, post-trip resistance may exceed R1max | formally not offered; MSL 1 "if applied" for MSL-1 series (MF1821 p1); JLC page MSL 1 | not stated | datasheet Rev. K and MF1821 still current; **soldering document MF1918, missing on 12-23, now obtained** |
| L1 | C3151182 | XAL4020-222MEC (Coilcraft) | 8766 | ambient -40..+125 °C with 40 °C-rise Irms; part max +165 °C; storage -55..+165 °C, taped -55..+80 °C (806-1) | 260 °C, 40 s (806-1) | 3 (806-1) | 1 (806-1) | not stated (product page refused 12-23) | all five still current |
| L2 | C54731 | SWPA4030S470MT (Sunlord) | 15589 | -40..+125 °C including self-heating; packed storage -10..+40 °C, 70 % RH max (Rev.11 p4) | 260 °C, max 5 s at max temperature, 60-90 s above 217 °C (Rev.11 p11) | 2 max; iron 1 (Rev.11 p11) | not stated by Sunlord; JLC page MSL 1 | not stated | **newer catalogue found: revised 2025/5/8** (no limit changed for this part); Rev.11 specification unchanged at its source |
| Q1 | C469327 | SI1308EDL-T1-GE3 (Vishay Siliconix) | 19478 | TJ, Tstg -55..+150 °C (ds p1) | 260 °C (ds p1); 73257: 260 +0/-5 °C, 20-40 s | part: not stated; Pb-free summary 49321, SC-70 Si1xxxDL family row (listed as PMOS): 3 | part: not stated; same family row MSL1; JLC page MSL 1 | not stated | all still current |

## Documents per part

Folders are under `datasheets/`. "Same" = downloaded again today from the URL and the SHA-256 is identical to the cached file.

### 19-337_R6GHBHC-A01_2T

| File | Revision / date | URL | SHA-256 | Today |
|---|---|---|---|---|
| `everlightamericas_A01-2T.pdf` | DSE-0002657 Rev.8, 13-May-2020, 12 p | https://everlightamericas.com/datasheets/19-337-R6GHBHC-A01-2T.pdf and https://www.everlighteurope.com/custom/files/datasheets/DSE-0002657.pdf | `fa40c68ef943e2a4ee677457633b18a2f7c4f2dd9b94a34f303b4e7b2c0442cc` | same, both URLs |
| `mirror_chipsmall.pdf` | Rev.4, 21-May-2013 (superseded) | third-party mirror | `d989a7a019317c6d7cecd7ebe593cdb07b205e421bdb701ac4a810efa09f555c` | not rechecked |
| `mirror_maritex.pdf` | Rev.6, 25-Nov-2016 (superseded) | https://static.maritex.eu/file/display/rs2rDHDGaDqRlogR4bpXflSv8zArPeLG/pdf | `6256df5f50d715de19a6556a86dedfea163932d6858d7432c005c17b64a77ea6` | not rechecked |
| `mirror_chipdip.pdf` | Rev.2 (superseded) | third-party mirror | `2cc2b1418a22b3772aac144c7f74b5087e5fa740508a27374c0b012a548fd477` | not rechecked |

en.everlight.com now returns 404 for the URL the project cites, the JLC data sheet link and the product page, so whether the maker's main site has a later revision could not be checked there. No second document (application note, handling sheet) found.

### MBR0530T1G

| File | Revision / date | URL | SHA-256 | Today |
|---|---|---|---|---|
| `mbr0530t1-d.pdf` | Rev. 9, Oct 2024 | https://www.onsemi.com/pdf/datasheet/mbr0530t1-d.pdf | `972e5a34e1815bc41e4718c424e5cbfdfdc51fd400d13760c2b31110e028c284` | same |
| `case425-04.pdf` | 98ASB42927B, Issue H, 29 Feb 2024 | https://www.onsemi.com/download/package-drawing/pdf/425-04.pdf | `7cbfe63d2e74098aea4c68f4be7da1fe205d62f9498c473b8e1a2c5d39f28ee1` | same |
| `SOLDERRM-D.pdf` | Rev. 15, Mar 2025 | https://www.onsemi.com/pub/Collateral/SOLDERRM-D.PDF | `0e4f1aad62d4d48f01c8533fe6437cb114ac7752f054ca38f2735cfd9b61ed9b` | same |
| `BRD8011-D.pdf` | Rev. 49, Oct 2026 | https://www.onsemi.com/pub/Collateral/BRD8011-D.PDF | `66af25e91b6eb60b90f245a5f5c926e375fa1218fe57a6f85a5b71ca7c756505` | same |
| `onsemi-product-page_2026-12-24.html` | web page | https://www.onsemi.com/products/discrete-power-modules/schottky-diodes-schottky-rectifiers/mbr0530t1g | `ad7f3dd0f6b608946d30029261816407f171a159909e7cfc5755838d2537e727` | new snapshot |
| `jlcpcb-part-page.html` | web page | https://jlcpcb.com/partdetail/C82046 | `0df56892cb416869d177fc240acf383d8c1df2511c6342d41f9ae390fd16190a` | new |

Also in the folder: the 12-23 page snapshot and `mbr0530-d_other-orderable.pdf` (rejected: another orderable).

### PMEG3020EP,115

| File | Revision / date | URL | SHA-256 |
|---|---|---|---|
| `PMEG3020EP_v3_lcsc.pdf` | v.3, 1 January 2023, 12 p (LCSC copy of the maker's sheet) | https://datasheet.lcsc.com/datasheet/pdf/db3c26fb8168b3dcc21e766ca91fcf60.pdf?productCode=C513108 (JLC's own link serves the same bytes) | `e7de6323e57bac110cf05094f92e93e5cbeb8dcad7b9e6036b8f38e455ac22c9` |
| `AN10365_nxp.pdf` | AN10365 Rev. 8, 1 Oct 2021 (general reflow note, NXP edition; the data sheet does not point to it) | https://www.nxp.com/docs/en/application-note/AN10365.pdf | `2de57b5be1534f1ed6e3c1235382eb139c0e53954a3724b3e09feb95233d4cc8` |
| `jlcpcb-part-page.html` | web page | https://jlcpcb.com/partdetail/Nexperia-PMEG3020EP115/C513108 | `174a8c79ff3ff64590a5a05398f634b5c6306d7adecd11d65cc1f9e9c617e5f2` |

`assets.nexperia.com` returned HTTP 403 for the data sheet (one request, not retried). Missing: Nexperia's SOD128 packing document (SOD128_115), reflow profile (REFLOW_BG-BD-1) and quality document. DigiKey also 403. A newer revision than v.3 could not be checked at the maker.

### MF-FSMF010X-2

| File | Revision / date | URL | SHA-256 | Today |
|---|---|---|---|---|
| `mf-fsmf.pdf` | Series sheet Rev. K, 09/26, 7 p | https://www.bourns.com/docs/product-datasheets/mf-fsmf.pdf | `1eea8b7793e05ea6b02c2df7b58120bf5823d74c01671ddc08259389fc006603` | same |
| `msl_mf.pdf` | MF1821 Rev. M, 10/25 | https://www.bourns.com/docs/RoHS-MSL/msl_mf.pdf | `8fee0094f7353d2622541f88296d73ee59c2987af5205327588a9c78193076c4` | same |
| `bourns_mf_solder_recom_MF1918.pdf` | e/MF1918, 04/19, 8 p | https://bourns.com/docs/rohs-soldering-profiles/bourns_mf_solder_recom.pdf?sfvrsn=f96579f6_4 | `96228c972bed7fbe52afb6c44fbbe6487060837f83ecbffc88c8bdad0c93f823` | new |
| `jlcpcb-part-page.html` | web page | https://jlcpcb.com/partdetail/C210355 | `58f7fa6e7a5404228a953732c0ce2a5f61d0c9e411981b65cca42efb772c8f2f` | new |

A later edition of the soldering document (a search result spoke of January 2024) was not obtained; `www.bourns.com` returned 403 for another path. Rejected: LCSC's copy of the series sheet (2015), a 2002 Multifuse catalogue.

### XAL4020-222MEC

| File | Revision / date | URL | SHA-256 | Today |
|---|---|---|---|---|
| `xal4000.pdf` | Document 806, 02/25/26 | https://www.coilcraft.com/getmedia/6adcb47d-8b55-416c-976e-1e22e0d2848c/xal4000.pdf | `b26cf975bd56a807173b05665bddd49ed49323400330eb8f6fa63e24ff6d7d15` | same |
| `Doc362_SolderingSMT.pdf` | 362, 06/15/18 | https://www.coilcraft.com/pdfs/Doc362_SolderingSMT.pdf | `0e85c77e5f56f16f969dcf718cf84aad3e3b252c1fb351c1b9bbcd19e0db5373` | same |
| `Doc787_PCB_Washing.pdf` | 787, 03/26/18 | https://www.coilcraft.com/pdfs/Doc787_PCB_Washing.pdf | `d7896385ee7b4971bd72f1f2d45cdcab9d05f349dbd3c1bc9b625d6faafa5a54` | same |
| `Doc755_Solder_Reflow_Profile.pdf` | 755, 03/30/21 | https://www.coilcraft.com/getmedia/36ca91a6-36bc-418b-88e0-7c318b2bed9b/Doc755_Solder_Reflow_Profile.pdf | `0b869b9fee5416cc5aa0286cb98e867b39b128ff2c5e3fb9181513e9c25780ea` | same |
| `Doc1248_Selecting_Flux.pdf` | 1248, 01/05/15 | https://www.coilcraft.com/getmedia/b5e8aa90-c66c-4064-8acc-51564a8884cb/Doc1248_Selecting_Flux.pdf | `390c04fa2d368199aecfb7821a1b70a6243520dae1a312d01c540d80a7d6dd12` | same |

No further document beyond these five was found. LCSC's linked copy did not return a PDF.

### SWPA4030S470MT

| File | Revision / date | URL | SHA-256 | Today |
|---|---|---|---|---|
| `sunlord-SWPA-catalogue-2025-05-08_lcsc.pdf` | SWPA series catalogue, revised 2025/5/8, 20 p, image only | JLC record's file for C54731: https://jlc-prod-smt.oss-eu-central-1.aliyuncs.com/smtDataManualFile/8755190549261766656-C54731.pdf (signed, time-limited link) | `11a724088069e1fecf42943e5609b675cb1f8455afb09d433ea21f6e2bbb12d1` | **new, newest** |
| `sunlord_swpa4030s_series_alfatec.pdf` | SPEC SWPA1102230000 Rev.11, 17 p, undated | https://www.alfatec.de/fileadmin/productfiles/datasheets/sunlord_swpa4030s_series.pdf | `b8dce93b47f4127c607e3cd0080f25ce32798f2d4dc17d7fb8063c9297ac2b21` | same |
| `sunlordinc-SWPA-series-20221122.pdf` | catalogue revised 2022/05/15 (superseded) | https://www.sunlordinc.com/uploads/files/20221122/SWPA%20series%20of%20SMD%20Power%20Inductor.pdf | `f08f8c1a753b71e4104101bcc60d2bb77f10ea4ecb5777e897f15d3283a9e266` | same |
| `jlcpcb-part-page.html` | web page | https://jlcpcb.com/partdetail/C54731 | `e9c1e71a38384fe6ce9fd44402616448464e02c948c23ecb1c81f22ddac83228` | new |

Older 2018/2019 catalogues remain in the folder (superseded). A Rev.04 specification of SWPA4026S150MT found in search was rejected (other part). The 2025 catalogue has no reflow, handling or storage pages.

### SI1308EDL-T1-GE3

All cached documents below were downloaded again today: same SHA-256.

| File | Revision / date | URL | SHA-256 |
|---|---|---|---|
| `si1308edl_63399.pdf` | S14-1997 Rev. C, 06-Oct-14 | https://www.vishay.com/docs/63399/si1308edl.pdf | `a86d6f766f259d8b170a01081f577055f37b527257a0f9af497c8f2c33625c9a` |
| `AN826_72601.pdf` | 21-Jan-08 | https://www.vishay.com/docs/72601/landpatternsc-70-3lead.pdf | `814d4ccc7b04f1451110f2c39e63484c56ddcbe9522282afed2ca0d366717c77` |
| `AN813_71236.pdf` | 12-Dec-03 | https://www.vishay.com/docs/71236/71236.pdf | `6c4e252d8f579b3ea59442c79a3c46fe962a624a4864256968850867b5d0aa17` |
| `package_71153.pdf` | DWG 5549 Rev. C | https://www.vishay.com/docs/71153/71153.pdf | `ba3aa75c6a74eda887f79e5c603b1d51f48858a6415171bce40e21f5d9aadc31` |
| `tape_71203.pdf` | Rev. F | https://www.vishay.com/docs/71203/71203.pdf | `23a42834520426ecbc8be52a675aa306016b401aa974c896745cf6edd13f71aa` |
| `reel_71385.pdf` | Rev. CI, 26-Jan-2026 | https://www.vishay.com/docs/71385/reel93-5211-x.pdf | `0fa2184e0799cce1637b5cd34e520aace3dbac146457b71e09c64319d68d0a94` |
| `orientation_72720.pdf` | Rev. BO | https://www.vishay.com/docs/72720/deviceorientationsot23.pdf | `41b5a84a04e988abce2cfe3fa49356a6ea67235aee3181906acb2d448d427363` |
| `marking_72869.pdf` | 15-Dec-2020 | https://www.vishay.com/docs/72869/partmarkinfosc70.pdf | `0288b2e24d893d907ebb3face1ebcec07207f6b90e4f18fa3ae7c50684b84810` |
| `reliability_73257.pdf` | 17-Nov-05 | https://www.vishay.com/doc?73257 | `4f84531b63ba2719bdb468e3d4a8a04f99b08920500916a78bd2420c23f8e84c` |
| `reliability_70134.pdf` | 04-Apr-2019 | https://www.vishay.com/docs/70134/siliconrelia300m.pdf | `b9400d6e960e468ff1c6ebf768cc742de04a796cb3f9bd9aa434cb3dd1c80c12` |
| `life_72539.pdf` | 23-Apr-12 | https://www.vishay.com/docs/72539/silicon.pdf | `2466a325fd3ffb04e154e9a18d158c79f4f812aacc28058b2fc28cd892d306bf` |
| `ordering_78217.pdf` | 13-Aug-2020 | https://www.vishay.com/docs/78217/lvmorderinginformation.pdf | `16e27f190e1bb1d6024d15f764377e3acc5b3fce018c00cb58f4d8ef68b042b0` |
| `pbfree_summary_49321.xls` (new) | Lead-free matrix, 11 July 2019 | https://www.vishay.com/doc?49321 | `5623233598e059a1b2887bac127455c8f64c2149d5cb07412ddfbd3dfba9ee53` |
| `jlcpcb-part-page.html` (new) | web page | https://jlcpcb.com/partdetail/C469327 | `82089c7fdca07ed45477b1bf8407ff8adb7ed5161193410ec88299ac2075be0d` |

The cached `product-page.html` was not refetched. LCSC/JLC's copy of the data sheet is the same Rev. C in another file (not saved).

## Where to find things, and key figures

Recommended operating conditions: none of the seven documents sets has such a table.

### D1, Everlight 19-337 (Rev.8 pages)
- Pinout p8: three separate LEDs. Cathodes 2 (blue), 4 (red), 6 (green); anodes 1, 3, 5. Cathode mark on the 2/4/6 side.
- Absolute maximum p2: VR 5 V; IF 25 mA; IFP (1/10 at 1 kHz) red 60, green/blue 100 mA; Pd red 60, green/blue 95 mW; ESD HBM red 2000 V, green/blue 150 V.
- Electrical p3 (20 mA): VF red 1.7-2.4 V, green/blue 2.7-3.8 V; Iv red 72-225, green 180-360, blue 36-90 mcd.
- Package p8: 1.6 x 1.6 x 0.35 mm.
- Land pattern p8 ("for reference only"): pads 0.55 x 0.4 ±0.15/0.2 (ends), 0.7 x 0.5 (middle); inner gap 0.8; centres 1.35 (ends), 1.5 (middle); row pitch 0.725; gap between pads 0.275.
- Stencil: not stated. Tape p10: 2000 per reel; reel p9; moisture bag p10.
- Handling p11: series resistors required; storage and floor life as above; bake 60 ±5 °C, 24 h; profile preheat 150-200 °C 60-120 s, above 217 °C 60-150 s, above 255 °C 30 s max; no stress or board warp; iron < 350 °C 3 s once, 25 W; repair not advised.
- **Rev.4 (cited by the project CSV) to Rev.8:** pin numbers changed (Rev.4: cathodes 1/2/3, anodes 4/5/6; positions and colours the same); green Iv 140-285 → 180-360 mcd and its bins; green dominant wavelength 518-528 → 520-532.5 nm; bottom-view terminal width 0.35 → 0.25 ±0.05 mm; recommended land pattern dimensions unchanged.

### D2-D5, MBR0530T1G
- Pinout: 1 cathode (band), 2 anode (425-04 p1).
- Absolute maximum ds p2: VR 30 V; IF(AV) 0.5 A at TL 100 °C; IFSM 5.5 A; TJ -65..+125 °C; dv/dt 1000 V/µs; ESD HBM > 8000 V.
- Electrical p2: VF max 0.375 V at 0.1 A, 0.43 V at 0.5 A; IR max 130 µA at 30 V, 20 µA at 15 V (25 °C). RθJA 206, RθJL 150 °C/W.
- Package 425-04: D 1.40-1.80, E 2.54-2.84, H 3.56-3.86, A 0.94-1.35, b 0.51-0.71 mm.
- Land pattern 425-04 p1: two pads 0.91 x 1.22 mm, 3.27 mm between centres.
- Stencil SOLDERRM (PDF p10): SOD-123 opening 1:1; typical 0.008 inch. Soldering ds p1; SOLDERRM profiles (PDF p16, p43-44), handling of dry-packed parts AND8003 (from PDF p61); tape BRD8011.
- Revisions: project CSV `MBR0530T1.pdf` has another hash (`bdb4bc1d…`), revision unknown, not compared. The older Rev. 8 (Dec 2014, LCSC copy, cited by the 12-12 page) has the same ratings, electrical limits and footprint; Rev. 9 marks NRVB0530T3G discontinued and points to drawing Issue H instead of G.

### D6, PMEG3020EP
- Pinout p1: 1 K (marking bar), 2 A. Marking A3 (p2).
- Limiting values p2: VR 30 V; IF(AV) 2 A (δ 0.5, 20 kHz; Tsp ≤ 140 °C, or Tamb ≤ 110 °C on ceramic); IFSM 50 A (8 ms); Ptot 0.625 / 1.05 / 2.1 W by board; Tj 150 °C.
- Thermal p3: Rth(j-a) 200 / 120 / 60 K/W (standard FR4 / 1 cm² cathode / ceramic); Rth(j-sp) 12 K/W (cathode tab).
- Electrical p4 (25 °C): VF typ/max 250/280, 275/310, 310/360 mV at 0.5/1/2 A; IR 130 µA typ at 5 V; 1 mA typ, 3 mA max at 30 V. No maximum for hot leakage; curves p5 (Fig. 5), reverse loss Fig. 8 p6.
- Package p8 Fig. 14: body 3.6-4.0 x 2.3-2.7 x 0.9-1.1 mm; overall 4.4-5.0; lead width 1.6-1.9 mm.
- Land pattern and stencil p8 Fig. 15 (reflow): lands 1.4 x 2.1 mm, paste 1.2 x 1.9 mm, centres 4.4 mm; also 6.2, 4.2, 3.4, 2.5 mm. Wave p9 Fig. 16.
- Mounting/handling: none beyond p1. Revision history p10: v.3 changed to non-automotive qualification.

### F1, MF-FSMF010X
- Pinout: two terminals, no polarity; marking II (ds p3).
- Ratings p1: Vmax 15 V; Imax 40 A; Ihold 0.10 A, Itrip 0.30 A at 23 °C; Rmin 0.90 Ω, R1max 6.00 Ω; time to trip max 1.0 s at 0.50 A.
- Ihold derating p2: 0.13 / 0.12 / 0.11 / 0.10 / 0.08 / 0.07 / 0.06 / 0.05 / 0.03 A at -40 / -20 / 0 / 23 / 40 / 50 / 60 / 70 / 85 °C.
- Package p2: A 1.45-1.85, B 0.65-1.05, C 0.30-0.65, D min 0.20 mm.
- Land pattern p2: pads 0.70 ±0.05 x 1.00 ±0.05 mm, gap 1.00 ±0.05 mm.
- Stencil: not stated (ds p3: excess solder may short). 5000 per reel.
- Soldering ds p3 and MF1918 p3: ramp up 3 °C/s max; preheat 150-200 °C 60-180 s; above 217 °C 60-150 s; peak 260 °C; 20-40 s near peak; down 6 °C/s; 8 min. Wave only with the part on top, away from the wave. Hand soldering: ds "not recommended"; MF1918 allows it for laboratory or incidental repair only (≤ 350 °C, 3-4 s). MF1918 p4 also: remove flux residue; vapour-phase and cleaning notes.
- Handling ds p6: leave room for thermal expansion; avoid mechanical stress, rigid potting, lubricants, silicone oils, solvents.

### L1, XAL4020-222MEC
- Pinout: non-polar; dash marks the start lead, connect the high dv/dt node there for lowest EMI (806-4).
- Ratings 806-1: 2.2 µH ±20 %; DCR 35.20 typ / 38.70 max mΩ; SRF 52 MHz typ; Isat 5.6 A typ; Irms 4.0 A (20 °C rise), 5.5 A (40 °C); 60 V. No absolute maximum table.
- Package 806-4: 4.0 ±0.3 x 4.0 ±0.3 mm, height max 2.1 mm; terminals 0.82 ±0.05 x 1.57 ±0.25, 3.25 typ.
- Land pattern 806-4: two lands 0.98 x 3.4 mm, 2.37 mm centres.
- Stencil: not stated (Doc 362 p2: set paste by trial). Mounting/soldering: Doc 362, 755; washing 787; flux 1248. 1000 per 7-inch reel, 12 mm tape, 8 mm pitch.

### L2, SWPA4030S470MT
- Pinout: two terminals, non-polar.
- Ratings (Rev.11 p12; catalogue 2025 p8): 47 µH ±20 %; SRF min 8.4 MHz; DCR 0.579 max / 0.445 typ Ω; Isat 0.95 / 1.00 A (max / typ columns, 30 % drop); Irms 0.72 / 0.80 A (ΔT 40 °C from 20 °C). Part temperature ≤ 125 °C.
- Package (Rev.11 p4; catalogue 2025 p2): A, B 4.0 ±0.2; C 3.0 max; D 3.3 ±0.2; E 0.95 ±0.2 mm; coplanarity 0.1 mm max.
- Land pattern (same pages): a (gap) 1.90, b 1.10, c 3.70 mm typ.
- Stencil: not stated.
- Soldering Rev.11 p11: preheat 150-200 °C 60-120 s; above 217 °C 60-90 s; 260 °C max 5 s; 2x max; SAC305; reflow only. Iron repair: 350 °C max, 3 s, 30 W, once.
- Handling/storage Rev.11 p11: no magnets, shock, ultrasonic cleaning or hard tweezers; machine depanelling advised; -10..+40 °C, 70 % RH.
- Catalogue 2025 against the Rev.11 file and the 2022 catalogue: same 470 row, outline and land pattern; no reflow section.

### Q1, Si1308EDL
- Pinout ds p1: SOT-323 top view 1 G, 2 S, 3 D. Marking KG.
- Absolute maximum p1: VDS 30 V; VGS ±12 V; ID 1.4 A (TC 25 °C), 1.5 A (TA 25 °C, 1 x 1 in FR4, t = 10 s); IDM 6 A; IS 0.4 A; PD 0.5 W (TC) / 0.4 W (TA); RthJA 250 typ / 300 max °C/W (t ≤ 10 s), 360 steady.
- Electrical p2: VGS(th) 0.6-1.5 V; RDS(on) max 0.132 / 0.144 / 0.185 Ω at 10 / 4.5 / 2.5 V; Qg 1.4 typ / 2.1 max nC at 4.5 V.
- Package 71153 (ds p7): D 1.80-2.20, E 1.80-2.40, E1 1.15-1.35, A 0.90-1.10, b 0.25-0.40, e 0.65 BSC, e1 1.20-1.40, L 0.10-0.30 mm.
- Land pattern AN826 (ds p10): pads 0.559 x 0.648 mm; lower pads 0.686 apart (outer 1.803); row gap 1.143 (outer 2.438). Minimum pads.
- Stencil: not stated. Profile 73257: ramp 3 °C/s; 150-200 °C 60-180 s; above 217 °C 60-150 s; 260 +0/-5 °C 20-40 s; down 6 °C/s. Tape 71203, reel 71385, orientation 72720. No handling/ESD instruction beyond the typical ESD figure 1800 V (p1).
- AN813 (2003) gives higher thermal resistances than the data sheet (RthJF 285/340, RthJA 360/430 °C/W).

## Project citations compared (`rev-2.0-sources.csv`)
- D6, F1, L1, L2, Q1: the cited files are identical to what is served today. For L2 a newer catalogue (2025/5/8) exists; the 12-19 page already names it.
- D1: CSV cites Rev.4; current is Rev.8 (changes above; later evidence pages already use Rev.8).
- D2-D5: CSV hash differs from the current Rev. 9 file (see above).

## Gaps and refusals
- Nexperia: 403 (assets site). No packing, reflow profile, quality/MSL document, or maker-hosted data sheet; no reflow peak or pass count for D6.
- Everlight main site: 404 on the cited data sheet and product page. No MSL level, stencil or lifecycle.
- DigiKey 403; Mouser and Farnell requests did not connect; `www.bourns.com` 403 on one path (document obtained at `bourns.com`).
- No stencil recommendation for D1, F1, L1, L2, Q1. No lifecycle state for D1, F1, L1, L2, Q1. No Sunlord MSL; no part-specific Vishay MSL or pass count.
- No errata found for any part. No PCN search.
