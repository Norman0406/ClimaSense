# Sources: capacitors (Samsung Electro-Mechanics and TDK), gathered 2026-12-24

JLCPCB data from `evidence/jlc-stock-2026-12-24.json` (stock not queried again). The maker part number in each JLCPCB record matches the given one. All parts are two-terminal, non-polarised class II MLCCs. Page numbers are PDF page numbers. "Spec" = the Samsung specification sheet of the part. Paths are relative to `datasheets/`. No design judgement is made here.

## Table 1: lines

| References | Value | LCSC | Maker part number | JLC library, stock | USD each (1st tier) | Maker status | Sheet issued | Temp. range | Max reflow / passes | MSL |
|---|---|---|---|---|---|---|---|---|---|---|
| C1, C2, C5, C35 | 22 uF | C45783 | CL21A226MAQNNNE | basic, 3,927,839 | 0.0443 | **NRND** (replacement CL21A226MAYNNN#) | DEC.03.2026 | -55..+85 C | 260 C peak (240-260); fewer than 3 recommended | 1 |
| C3 | 10 uF | C96446 | CL10A106MA8NRNC | basic, 4,243,602 | 0.0243 | Mass Production | MAY.09.2024 | -55..+85 C | 260 C peak (240-260); fewer than 3 recommended | 1 |
| C4, C9, C26, C44 | 4.7 uF | C98192 | CL21A475KBQNNNE | extended, 263,761 | 0.0316 | Mass Production | JAN.08.2025 | -55..+85 C | 260 C peak (240-260); fewer than 3 recommended | 1 |
| C6, C8, C10, C13, C14, C30, C31, C32, C38 | 100 nF | C1525 | CL05B104KO5NNNC | basic, 42,298,053 | 0.0023 | Mass Production | APR.09.2024 | -55..+125 C | 260 C peak (240-260); fewer than 3 recommended | 1 |
| C7, C11, C12, C40, C41 | 1 uF | C52923 | CL05A105KA5NQNC | basic, 11,966,738 | 0.004 | Mass Production | DEC.04.2026 | -55..+85 C | 260 C peak (240-260); fewer than 3 recommended | 1 |
| C17-C24, C27, C28 | 1 uF | C15849 | CL10A105KB8NNNC | basic, 12,246,299 | 0.0087 | Mass Production | DEC.04.2026 | -55..+85 C | 260 C peak (240-260); fewer than 3 recommended | 1 |
| C25 | 4.7 uF | C1779 | CL21A475KAQNNNE | basic, 1,473,158 | 0.0194 | Mass Production | DEC.03.2026 | -55..+85 C | 260 C peak (240-260); fewer than 3 recommended | 1 |
| C34, C37 | 100 nF | C307331 | CL05B104KB54PNC | basic, 20,566,726 | 0.0085 | Mass Production | JUL.15.2025 (automotive, AEC-Q200) | -55..+125 C | 260 C peak (240-260); fewer than 3 recommended | 1 |
| C39, C43, C48 | 10 nF | C15195 | CL05B103KB5NNNC | basic, 4,140,797 | 0.0029 | Mass Production | DEC.04.2026 | -55..+125 C | 260 C peak (240-260); fewer than 3 recommended | 1 |
| C42, C45, C46, C47 | 4.7 uF | C49296963 | C2012X7R1H475KT0A0S (TDK) | extended, 3,998 | 0.1783 | not stated in any document obtained | no part-specific sheet; series catalogue May 2025 | -55..+125 C (X7R) | 260 C, 10 s max (2016 TDK delivery spec); number of passes: not stated | not stated |

## Table 2: construction and size (Spec p1; TDK catalogue p3-4)

| Part | Size | Dielectric, tolerance, rated V DC | L / W / T mm | Terminal width mm | Note |
|---|---|---|---|---|---|
| CL21A226MAQNNNE | 0805/2012 | X5R, +-20 %, 25 | 2.00+-0.15 / 1.25+-0.15 / 1.25+-0.15 | 0.50 +0.20/-0.30 | embossed tape, 2K |
| CL10A106MA8NRNC | 0603/1608 | X5R, +-20 %, 25 | 1.60+-0.20 / 0.80+-0.20 / 0.80+-0.20 | 0.30+-0.20 | paper tape, 4K |
| CL21A475KBQNNNE | 0805/2012 | X5R, +-10 %, 50 | 2.00+-0.15 / 1.25+-0.15 / 1.25+-0.15 | 0.50 +0.20/-0.30 | embossed, 2K |
| CL05B104KO5NNNC | 0402/1005 | X7R, +-10 %, 16 | 1.00+-0.05 / 0.50+-0.05 / 0.50+-0.05 | 0.25+-0.10 | paper, 10K |
| CL05A105KA5NQNC | 0402/1005 | X5R, +-10 %, 25 | 1.00+-0.10 / 0.50+-0.10 / 0.50+-0.10 | 0.25+-0.10 | paper, 10K |
| CL10A105KB8NNNC | 0603/1608 | X5R, +-10 %, 50 | 1.60+-0.10 / 0.80+-0.10 / 0.80+-0.10 | 0.30+-0.20 | paper, 4K |
| CL21A475KAQNNNE | 0805/2012 | X5R, +-10 %, 25 | 2.00+-0.15 / 1.25+-0.15 / 1.25+-0.15 | 0.50 +0.20/-0.30 | embossed, 2K |
| CL05B104KB54PNC | 0402/1005 | X7R, +-10 %, 50 | 1.00+-0.05 / 0.50+-0.05 / 0.50+-0.05 | 0.25+-0.10 | **automotive AEC-Q200, termination "Metal Epoxy" (soft), plating Ni/Sn** (Spec p1; automotive catalogue p5: design code 4 = Cu/metal epoxy); paper, 10K |
| CL05B103KB5NNNC | 0402/1005 | X7R, +-10 %, 50 | 1.00+-0.05 / 0.50+-0.05 / 0.50+-0.05 | 0.25+-0.10 | Cu termination, Ni/Sn; paper, 10K |
| C2012X7R1H475KT0A0S | 0805/2012 | X7R, +-10 %, 50 (JLC record; catalogue number C2012X7R1H475K125AC in the general catalogue p35 has these values) | catalogue: 2.00+-0.20 / 1.25+-0.20 / 1.25+-0.20 | 0.20 min, gap between terminals 0.50 min | termination type not established (see gaps) |

## Table 3: maker reflow land, mm

Samsung: Spec "5-4 Land Dimension", Reflow Footprint (a = gap, b = land length, c = land width), row by size and chip tolerance; maker note "determined by evaluating the actual SET and a board". TDK: delivery spec C-General-c (2016) p16 (printed 15), reflow (A = gap, B = land length, C = land width).

| Part | gap / length / width | Page |
|---|---|---|
| CL21A226MAQNNNE | 0.81-0.91 / 0.90-1.00 / 1.30-1.40 | p34 |
| CL10A106MA8NRNC | 0.67-0.77 / 0.74-0.84 / 0.95-1.05 | p33 |
| CL21A475KBQNNNE | 0.81-0.91 / 0.90-1.00 / 1.30-1.40 | p33 |
| CL05B104KO5NNNC | 0.36-0.44 / 0.49-0.57 / 0.51-0.59 | p33 |
| CL05A105KA5NQNC | 0.38-0.46 / 0.50-0.58 / 0.56-0.64 | p34 |
| CL10A105KB8NNNC | 0.63-0.73 / 0.71-0.81 / 0.80-0.90 | p33 |
| CL21A475KAQNNNE | 0.81-0.91 / 0.90-1.00 / 1.30-1.40 | p33 |
| CL05B104KB54PNC | 0.36-0.44 / 0.49-0.57 / 0.51-0.59 | p34 |
| CL05B103KB5NNNC | 0.36-0.44 / 0.49-0.57 / 0.51-0.59 | p33 |
| C2012X7R1H475KT0A0S | 0.9-1.2 / 0.7-0.9 / 0.9-1.2 (general series, 2016; not the soft-termination spec) | p16 |

Stencil thickness or aperture: none published by either maker in the documents read (gap).

## Table 4: where each item is

Pinout: two terminals, no polarity (Samsung Spec p1; TDK catalogue p3).

| Item | Samsung 38-page specs (CL10A106, CL10A105, both CL21A475, CL05B104KO, CL05B103KB5) | Samsung 39-page specs: CL21A226, CL05A105 | CL05B104KB54PNC (39 pages) | TDK delivery spec 2016 |
|---|---|---|---|---|
| Voltage limit (DC or DC+AC peak, AC peak-to-peak, surge and ESD not above rated) | p18 | p19 | p19 | p15 (printed 14), 2-2 |
| Derating graph | none | p18 ("Derating A" parts) | p18 shows graphs A and B; the sheet does not say which applies (gap) | none |
| Self-heating (rise not above 20 C) | p15 | p15 | p15 | p15 |
| Ageing (no per-decade figure; restore 150 C, 1 h) | p13 | p13 | p13 | p26 (printed 25) |
| Mounting position and orientation (board stress, cut lines, screws; no numeric distance) | p20 | p21 | p21 | p17-19 |
| Reflow profile | p22-23 | p23-24 | p23-24 | p20-21 |
| Iron and rework (iron 350 C max, 3 s, 20 W, 3 mm tip) | p25 | p26 | p26 | p21-23 |
| Board handling, depanelling | p27-28 | p28-29 | p28-30 | p24-25 |
| Storage | p35 | p36 | p36 | p15 |

Key figures, Samsung (manual section, all nine): reflow preheat 150-200 C for 60-120 s, 30-150 s above 217 C, peak 240-260 C, delta-T at most 150 C up to size 3216, natural air cooling, "less than three times". Profile meets IPC/JEDEC J-STD-020 F (Spec p2). Storage 0-40 C, 0-70 % RH, use within 6 months of delivery or check solderability; MSL 1, no baking. Placement nozzle force at most 300 gf. Bending test limit 1 mm (CL05B104KB54PNC: AEC-Q200 board flex to 2 mm for 60 s, p2). Resistance to soldering heat: 270 C, 10 s (CL05B104KB54PNC: 260 C, 10 s). Withstanding voltage test 250 % of rated (a test, not a rating). High temperature life test voltage: 100 % of rated (CL21A226, CL05A105), 150 % (CL10A106, CL10A105, both CL21A475, CL05B104KB54), 200 % (CL05B104KO, CL05B103KB5).

Key figures, TDK (2016 general spec): storage 5-40 C, 20-70 % RH, use within 6 months of receipt; lead-free reflow peak 260 C max for 10 s max, preheat delta-T at most 150 C for C2012, natural cooling; iron 350 C max, 20 W, 3.0 mm tip max; placement static load 1-3 N with board support; bending test 1 mm; withstanding voltage test 2.5 x rated; mount parallel to the breaking line and away from it, depanel with a jig or machine.

Lifecycle: CL21A226MAQNNN is NRND with replacement CL21A226MAYNNN# (still Mass Production, +-0.20 mm instead of +-0.15, land 0.83-0.93 / 0.91-1.01 / 1.35-1.45). The other eight Samsung parts show Mass Production (product pages, 2026-12-24). No errata or PCN is published on those pages. TDK: state of this number not established.

## Table 5: maker typical curve data (Samsung Component Library; typical, not guaranteed)

DC bias, % of 0 V capacitance, 1 kHz (CL21A226: 120 Hz), linear interpolation. The seven cached parts were re-downloaded today; the curve data are unchanged.

| Part (value, rated) | 3.3 V | 5 V | 12 V | 20 V | rated V | TCC min..max % | with bias (maker curve, bias voltage not stated) | AC 0.1 / 0.5 Vrms % |
|---|---|---|---|---|---|---|---|---|
| CL05B104KB54PNC (100 nF, 50 V) | 97.6 | 92.4 | 66.5 | 44.3 | 14.3 (50 V) | -11.9..0.0 | -67.2..-64.0 | -8.2 / -3.7 |
| CL05B103KB5NNNC (10 nF, 50 V) | 100.6 | 99.5 | 92.2 | 79.6 | 31.3 (50 V) | -8.6..+3.2 | -44.1..-29.7 | -6.1 / -2.9 |
| CL21A226MAQNNNE (22 uF, 25 V) | 67.7 | 48.7 | 18.6 | 9.7 | 7.3 (25 V) | -11.7..0.0 | -84.8..-82.2 | -17.7 / -0.1 |
| CL10A106MA8NRNC (10 uF, 25 V) | 66.0 | 47.2 | 17.7 | 9.2 | 6.9 (25 V) | -11.9..0.0 | -86.0..-82.6 | -20.3 / -7.7 |
| CL21A475KBQNNNE (4.7 uF, 50 V) | 83.9 | 68.2 | 30.8 | 16.2 | 5.7 (50 V) | -13.9..+0.2 | -90.6..-86.3 | -25.1 / -12.2 |
| CL05B104KO5NNNC (100 nF, 16 V) | 96.1 | 90.5 | 63.4 | - | 49.3 (16 V) | -10.9..+0.1 | -29.7..-19.8 | -11.6 / -4.7 |
| CL05A105KA5NQNC (1 uF, 25 V) | 72.9 | 55.2 | 21.0 | 10.6 | 8.2 (25 V) | -5.5..+0.1 | -81.5..-78.4 | -19.4 / -7.7 |
| CL10A105KB8NNNC (1 uF, 50 V) | 81.6 | 65.6 | 29.0 | 15.3 | 5.8 (50 V) | -8.5..+0.1 | -90.3..-87.2 | -18.3 / -8.0 |
| CL21A475KAQNNNE (4.7 uF, 25 V) | 83.9 | 68.2 | 30.8 | 16.2 | 12.1 (25 V) | -13.9..+0.2 | -74.5..-70.7 | -25.1 / -12.2 |
| C2012X7R1H475KT0A0S | no curve obtained (gap) | | | | | | | |

The values for the seven cached parts are those recorded on 2026-12-23 from the same data (not recomputed today).

## Compared with what the project cites

- Seven cached Samsung spec sheets: re-downloaded today, byte-identical, **still current**. `MLCC_2512.pdf`: identical, still the newest listed on the catalogue page. Product and data pages: same visible text and data (only tokens and timestamps differ). LCSC copies: same bytes at source. No newer revision for any of them.
- `docs/research/rev-2.0-sources.csv` has no row for any of these capacitors.
- CL05B104KB54PNC, CL05B103KB5NNNC: the project cites "Samsung product pages" only (`rev-2.0-system.md`). Spec sheets now obtained (JUL.15.2025, DEC.04.2026). Size and tolerance agree with the project; the project's text does not mention that CL05B104KB54PNC is an automotive part with metal-epoxy termination. `footprints.md` still has an older row for C34, C37 as C155422.
- C2012X7R1H475KT0A0S: the project cites TDK's soft termination catalogue of February 2023 (not obtainable today: TDK's site refuses) and names C2012X7R1H475K125AE as the soft part. Obtained today: general catalogue May 2025 (Chinese edition, JLCPCB's and LCSC's copy), soft catalogue June 2015 (older than the project's), general delivery spec January 2016. Neither catalogue lists "KT0A0S". The June 2015 soft catalogue has **no** 4.7 uF 50 V X7R part in C2012 (only 35/25/16 V), consistent with a later addition; the May 2025 general catalogue p35 lists **C2012X7R1H475K125AC** (the general, non-soft part) with the same value. So the documents obtained do not establish whether KT0A0S is soft terminated.
- The project's TDK land figures (gap 0.9-1.2, length 0.7-0.9, width 0.9-1.2) agree with the 2016 delivery spec p16.

## Gaps, refusals, rejected documents

- **TDK refused:** `product.tdk.com` answered 403 (product page, both series catalogues) and `product.tdk.cn` answered an error page (HTTP 567) for delivery specs, catalogues and characteristic sheet. Not worked around. Missing therefore: part-specific characteristic sheet, soft-termination catalogue Feb 2023, soft delivery spec (web search reports one dated Nov 2025), DC bias data, lifecycle state, MSL, reflow pass limit.
- Other refusals: DigiKey datasheet page 403 (one direct media.digikey.com URL 404); Farnell and Mouser reset the connection.
- Seen only as web-search extracts, **not verified, no document held**: TTI names C2012X7R1H475KT0A0S as an alias of C2012X7R1H475K125AE; TDK's characteristic sheet of K125AE gives item description C2012X7R1H475KT + suffix and body length 2.00 +0.45/-0.2 mm (larger than the general tolerance). Both would matter and need a browser check.
- `Octopart_*` files are maker documents served by an aggregator, not by TDK or a franchised distributor; `RS_TDK_mlcc.pdf` (distributor copy) is for another part (C2012X7R2E102K085AA), kept only for its C2012 land figures (reflow PA 0.9-1.2, PB 0.7-0.9).
- Samsung: no per-decade ageing rate, no numeric board-edge or screw distance, no stencil recommendation; technical articles list loads by script (no separate application note obtained).
- Rejected as data sheet: the LCSC file for all Samsung numbers except C96446 is the same general catalogue of November 2015 (SHA-256 96baebe4...), superseded and not part specific.
- `MLCC_2611.pdf` does not exist (checked for a newer catalogue).

## Documents (accessed 2026-12-24)

Samsung spec sheets: `POST https://product.samsungsem.com/part/download.do`, `masterKey=<part without last character>&type=specsheet`; revision = issue date. Product pages `https://product.samsungsem.com/mlcc/<key>.do`, data pages `https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=<key>` carry no revision.


### CL21A226MAQNNNE (C45783)

| File | Revision, date | Currency check | URL | SHA-256 |
|---|---|---|---|---|
| `CL21A226MAQNNNE/samsung-specsheet_CL21A226MAQNNN.pdf` | DEC.03.2026 | still current (identical re-download) | download.do masterKey=CL21A226MAQNNN | 4094fbf7159b10355c7abb48673f10174feb1bc9b4070294f53a80ee0772e9e8 |
| `CL21A226MAQNNNE/samsung-product-page_CL21A226MAQNNN.html` | as served | still current (same text) | https://product.samsungsem.com/mlcc/CL21A226MAQNNN.do | 4a4c8f6f480271e26211b829fd023cd4e85b75396ff43fa29c55d3b85cf31af5 |
| `CL21A226MAQNNNE/samsung-characteristics-weblib_CL21A226MAQNNN.html` | as served | still current (same data) | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL21A226MAQNNN | 6d7ed65bcbf76141a265da7f46bd4ffe80709d4990bc55f42c6c378e38681836 |
| `CL21A226MAQNNNE/LCSC-copy_C45783.pdf` | catalogue November 2015, superseded | unchanged at source | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C45783 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### CL10A106MA8NRNC (C96446)

| File | Revision, date | Currency check | URL | SHA-256 |
|---|---|---|---|---|
| `CL10A106MA8NRNC/samsung-specsheet_CL10A106MA8NRN.pdf` | MAY.09.2024 | still current (identical re-download) | download.do masterKey=CL10A106MA8NRN | 58c0dd5bc062977f460dbbee0e849b67df385ba0a81127b1c2858c4885fba105 |
| `CL10A106MA8NRNC/samsung-product-page_CL10A106MA8NRN.html` | as served | still current (same text) | https://product.samsungsem.com/mlcc/CL10A106MA8NRN.do | 8d4e50f5cda5763036805b18beb24dffc323e86822280ea5f753203d906ad02a |
| `CL10A106MA8NRNC/samsung-characteristics-weblib_CL10A106MA8NRN.html` | as served | still current (same data) | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL10A106MA8NRN | 53f0d9e6c369165e858ae47e63643d8f6b1d08826ed12ac40166c9193300a022 |
| `CL10A106MA8NRNC/LCSC-copy_C96446.pdf` | spec sheet MAY.09.2024 | unchanged at source | https://datasheet.lcsc.com/datasheet/pdf/24d8eb2e4bec5cc4dad0f294a4a8fd8e.pdf?productCode=C96446 | 20cd04b602d5cbe31f33d7c9f41463a27bb408c611a7376b08f7b8cec023580b |

### CL21A475KBQNNNE (C98192)

| File | Revision, date | Currency check | URL | SHA-256 |
|---|---|---|---|---|
| `CL21A475KBQNNNE/samsung-specsheet_CL21A475KBQNNN.pdf` | JAN.08.2025 | still current (identical re-download) | download.do masterKey=CL21A475KBQNNN | 057800a991fe24f68f1fc95e8cf3b1c979b0ed8c4333ab2c41fdb09531c0c87f |
| `CL21A475KBQNNNE/samsung-product-page_CL21A475KBQNNN.html` | as served | still current (same text) | https://product.samsungsem.com/mlcc/CL21A475KBQNNN.do | a0ca67c83e5f4609ba43f6b4c2a3ba9a31757590685dfd3d8a4b47e91c33ac39 |
| `CL21A475KBQNNNE/samsung-characteristics-weblib_CL21A475KBQNNN.html` | as served | still current (same data) | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL21A475KBQNNN | f3381f68440900f37439e8fced98833d46edb1f8f99e71879250a660fc2303c6 |
| `CL21A475KBQNNNE/LCSC-copy_C98192.pdf` | catalogue November 2015, superseded | unchanged at source | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C98192 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### CL05B104KO5NNNC (C1525)

| File | Revision, date | Currency check | URL | SHA-256 |
|---|---|---|---|---|
| `CL05B104KO5NNNC/samsung-specsheet_CL05B104KO5NNN.pdf` | APR.09.2024 | still current (identical re-download) | download.do masterKey=CL05B104KO5NNN | 4f5a2dcf3dcb4c183cd55320ac4b1b050bbc89f066a0ce86353ece3e56294afd |
| `CL05B104KO5NNNC/samsung-product-page_CL05B104KO5NNN.html` | as served | still current (same text) | https://product.samsungsem.com/mlcc/CL05B104KO5NNN.do | a0e6b181eb5a96e267e593e6a04205ee7b379fda987741d86298c0f5b8b9f719 |
| `CL05B104KO5NNNC/samsung-characteristics-weblib_CL05B104KO5NNN.html` | as served | still current (same data) | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL05B104KO5NNN | c91795f6e34e41088ed61ed13cb828ccf6de80853dabe8826076a4d461a4975d |
| `CL05B104KO5NNNC/LCSC-copy_C1525.pdf` | catalogue November 2015, superseded | unchanged at source | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C1525 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### CL05A105KA5NQNC (C52923)

| File | Revision, date | Currency check | URL | SHA-256 |
|---|---|---|---|---|
| `CL05A105KA5NQNC/samsung-specsheet_CL05A105KA5NQN.pdf` | DEC.04.2026 | still current (identical re-download) | download.do masterKey=CL05A105KA5NQN | eaaa2ae5df290bfca19194d397ac340184813405c6082ddba41faefa30ab812c |
| `CL05A105KA5NQNC/samsung-product-page_CL05A105KA5NQN.html` | as served | still current (same text) | https://product.samsungsem.com/mlcc/CL05A105KA5NQN.do | cab3d67b01040526e4d9f03a540b510aa48e1e4e9d942ee23f2e80351dcc2f65 |
| `CL05A105KA5NQNC/samsung-characteristics-weblib_CL05A105KA5NQN.html` | as served | still current (same data) | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL05A105KA5NQN | d216701602e8c609e0ac9201b8427b6a23ed789cddda5ea56df259b6c7d53852 |
| `CL05A105KA5NQNC/LCSC-copy_C52923.pdf` | catalogue November 2015, superseded | unchanged at source | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C52923 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### CL10A105KB8NNNC (C15849)

| File | Revision, date | Currency check | URL | SHA-256 |
|---|---|---|---|---|
| `CL10A105KB8NNNC/samsung-specsheet_CL10A105KB8NNN.pdf` | DEC.04.2026 | still current (identical re-download) | download.do masterKey=CL10A105KB8NNN | da045c1817175e571d8cc10701445fde853de48fb03ec9e34f93f59443349582 |
| `CL10A105KB8NNNC/samsung-product-page_CL10A105KB8NNN.html` | as served | still current (same text) | https://product.samsungsem.com/mlcc/CL10A105KB8NNN.do | 8d31b565912c7dcac34a416653411a628440bd162e409f046d223e64dcd93e18 |
| `CL10A105KB8NNNC/samsung-characteristics-weblib_CL10A105KB8NNN.html` | as served | still current (same data) | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL10A105KB8NNN | 2d55b8a2e5fcf8958e16f97eb5dcef76eaf5f3a186bff76e1ce292b9a0b4473a |
| `CL10A105KB8NNNC/LCSC-copy_C15849.pdf` | catalogue November 2015, superseded | unchanged at source | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C15849 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### CL21A475KAQNNNE (C1779)

| File | Revision, date | Currency check | URL | SHA-256 |
|---|---|---|---|---|
| `CL21A475KAQNNNE/samsung-specsheet_CL21A475KAQNNN.pdf` | DEC.03.2026 | still current (identical re-download) | download.do masterKey=CL21A475KAQNNN | 17d6f1433f5ecc46200e0efb5a4707a1a884bee1fb590c8a106e9b7a9990f60a |
| `CL21A475KAQNNNE/samsung-product-page_CL21A475KAQNNN.html` | as served | still current (same text) | https://product.samsungsem.com/mlcc/CL21A475KAQNNN.do | 7b206deeae81efd522d7a69a598fe95d43eb94aae5b83bd68a65c077db46f33e |
| `CL21A475KAQNNNE/samsung-characteristics-weblib_CL21A475KAQNNN.html` | as served | still current (same data) | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL21A475KAQNNN | 4439bc26539b0edaab7a4b94ca189a41362091beeed5b48ba8a97910928b1040 |
| `CL21A475KAQNNNE/LCSC-copy_C1779.pdf` | catalogue November 2015, superseded | unchanged at source | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C1779 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### CL05B104KB54PNC (C307331)

| File | Revision, date | Currency check | URL | SHA-256 |
|---|---|---|---|---|
| `CL05B104KB54PNC/samsung-specsheet_CL05B104KB54PN.pdf` | JUL.15.2025 (automotive, AEC-Q200) | new | download.do masterKey=CL05B104KB54PN | 92054b775800cad8af0cd2438eb29217aaa6ed61220d6d54b72dff4086906ad3 |
| `CL05B104KB54PNC/samsung-product-page_CL05B104KB54PN.html` | as served | new | https://product.samsungsem.com/mlcc/CL05B104KB54PN.do | edd7d6be26fd4b0862724a3ef444ebc94ef14af832b4c3b9a1a3b7ef6e3f1f3e |
| `CL05B104KB54PNC/samsung-characteristics-weblib_CL05B104KB54PN.html` | as served | new | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL05B104KB54PN | eb59224c6b3cbfebf3a4ece35a3871f141110e04d7a81afa46fa30bc8785aea5 |
| `CL05B104KB54PNC/LCSC-copy_C307331.pdf` | catalogue November 2015, superseded | new | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C307331 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### CL05B103KB5NNNC (C15195)

| File | Revision, date | Currency check | URL | SHA-256 |
|---|---|---|---|---|
| `CL05B103KB5NNNC/samsung-specsheet_CL05B103KB5NNN.pdf` | DEC.04.2026 | new | download.do masterKey=CL05B103KB5NNN | 66f3cb9cdf1326e1ab55a91a57814bab13f76429433f078fb40ada3d34f020f8 |
| `CL05B103KB5NNNC/samsung-product-page_CL05B103KB5NNN.html` | as served | new | https://product.samsungsem.com/mlcc/CL05B103KB5NNN.do | 695b40aa3418ea7668f0e36c7de78c956d24e5bf6a1280da2b0c3504b8e96801 |
| `CL05B103KB5NNNC/samsung-characteristics-weblib_CL05B103KB5NNN.html` | as served | new | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL05B103KB5NNN | 4892ed5cfc1052ed064b6d8d76ccde01107581368fb1fe7bcd3fec0d0ef8cf60 |
| `CL05B103KB5NNNC/LCSC-copy_C15195.pdf` | catalogue November 2015, superseded | new | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C15195 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### C2012X7R1H475KT0A0S (C49296963)

| File | Revision, date | Currency check | URL | SHA-256 |
|---|---|---|---|---|
| `C2012X7R1H475KT0A0S/JLCPCB-copy_C49296963.pdf` | general series catalogue, 20250509 (zh) | new | JLCPCB record `dataManualFileAccessIdUrl` (signed, expiring link) | aeac2193819c073d62beb21e027c1ffbc2a4b660425ca2184f0d14aba2c60e10 |
| `C2012X7R1H475KT0A0S/LCSC-copy_C49296963.pdf` | same file | new | https://datasheet.lcsc.com/datasheet/pdf/2579435632603beb889b4c10c7caa0cd.pdf?productCode=C49296963 | aeac2193819c073d62beb21e027c1ffbc2a4b660425ca2184f0d14aba2c60e10 |
| `C2012X7R1H475KT0A0S/Octopart_TDK_delivery-spec_C-General_2016.pdf` | SPEC C-General-c, January 2016 | newer could not be checked (TDK refuses) | https://datasheet.octopart.com/C2012X5R1V226M125AC-TDK-datasheet-68298673.pdf | a0c7ec06f6262637c8fd6a01677ed7dce4ee48a852e9c09ee954ebadcb6eac79 |
| `C2012X7R1H475KT0A0S/Octopart_TDK_soft_2015.pdf` | mlcc_commercial_soft_en 20150612 | superseded (project cites Feb 2023) | https://datasheet.octopart.com/C3225X7R2E104K200AE-TDK-datasheet-43457110.pdf | 6ed9764dc7ab6b06f327f3f7a755f1c4cc520cf08f6b9fdb0735807352d73b10 |
| `C2012X7R1H475KT0A0S/RS_TDK_mlcc.pdf` | created 2022-02-03, other part C2012X7R2E102K085AA | could not be checked | https://docs.rs-online.com/89bd/A700000008627225.pdf | 6eaa93ba2bdc1ccf9cb74acfedee8ef17d15711e43bf5ba21677dc8336cacee9 |

### General (Samsung)

| File | Revision, date | Currency check | URL | SHA-256 |
|---|---|---|---|---|
| `_samsung-general/MLCC_2512.pdf` | December 2025 | still current | https://weblib.samsungsem.com/resources/file/product-catalog/MLCC_2512.pdf | 99f87a705209ab4e097df75e0bdaf61cb7abd162b60e88fdb376d121f952e0b7 |
| `_samsung-general/MLCC_Automotive_2512.pdf` | December 2025 | new (applies to CL05B104KB54PNC) | https://weblib.samsungsem.com/resources/file/product-catalog/MLCC_Automotive_2512.pdf | b04c4f3d981262f62ab1e679a1e20f24016f80ff58e5d27693bdc959a553ef71 |
