# Sources: capacitors, gathered 2026-12-25

JLCPCB data from `evidence/jlc-stock-2026-12-25.json` (not queried again). The maker part number in every record matches the given one. Page numbers are PDF page numbers. Paths are relative to `datasheets/`. No design judgement. For the ten older lines, tables of dimensions, lands, DC bias and locations in `preorder/2026-12-24/datasheets/sources-capacitors.md` (repository) still apply: the documents are byte-identical today.

## Lines

| Refs | LCSC | Maker part number | Value | JLC library, stock | USD (1st tier) | Maker status | Newest document | Currency today | Temp. range | Max reflow / passes | MSL |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C1,C2,C5,C35 | C45783 | CL21A226MAQNNNE | 22 uF 25 V X5R 0805 | basic, 3,841,617 | 0.0445 | **NRND** (repl. CL21A226MAYNNN#) | spec DEC.03.2026 | still current | -55..+85 C | 260 C peak (240-260) / fewer than 3 recommended | 1 |
| C3 | C96446 | CL10A106MA8NRNC | 10 uF 25 V X5R 0603 | basic, 4,272,516 | 0.0244 | Mass Production | spec MAY.09.2024 | still current | -55..+85 C | 260 C peak (240-260) / fewer than 3 recommended | 1 |
| C4,C9,C26,C44 | C98192 | CL21A475KBQNNNE | 4.7 uF 50 V X5R 0805 | extended, 242,337 | 0.0318 | Mass Production | spec JAN.08.2025 | still current | -55..+85 C | 260 C peak (240-260) / fewer than 3 recommended | 1 |
| C6,C8,C10,C13,C14,C30,C31,C32,C38,C49 | C1525 | CL05B104KO5NNNC | 100 nF 16 V X7R 0402 | basic, 41,389,872 | 0.0024 | Mass Production | spec APR.09.2024 | still current | -55..+125 C | 260 C peak (240-260) / fewer than 3 recommended | 1 |
| C7,C11,C12,C40,C41 | C52923 | CL05A105KA5NQNC | 1 uF 25 V X5R 0402 | basic, 11,665,179 | 0.004 | Mass Production | spec DEC.04.2026 | still current | -55..+85 C | 260 C peak (240-260) / fewer than 3 recommended | 1 |
| C17-C24,C27,C28 | C15849 | CL10A105KB8NNNC | 1 uF 50 V X5R 0603 | basic, 11,951,604 | 0.0087 | Mass Production | spec DEC.04.2026 | still current | -55..+85 C | 260 C peak (240-260) / fewer than 3 recommended | 1 |
| C25 | C1779 | CL21A475KAQNNNE | 4.7 uF 25 V X5R 0805 | basic, 1,483,868 | 0.0195 | Mass Production | spec DEC.03.2026 | still current | -55..+85 C | 260 C peak (240-260) / fewer than 3 recommended | 1 |
| C34,C37 | C307331 | CL05B104KB54PNC | 100 nF 50 V X7R 0402 (automotive, soft termination) | basic, 20,029,589 | 0.0086 | Mass Production | spec JUL.15.2025 | still current | -55..+125 C | 260 C peak (240-260) / fewer than 3 recommended | 1 |
| C39,C43,C48 | C15195 | CL05B103KB5NNNC | 10 nF 50 V X7R 0402 | basic, 4,006,474 | 0.0029 | Mass Production | spec DEC.04.2026 | still current | -55..+125 C | 260 C peak (240-260) / fewer than 3 recommended | 1 |
| C42,C45,C46,C47 | C49296963 | C2012X7R1H475KT0A0S | 4.7 uF 50 V X7R 0805 (TDK) | extended, 3,995 | 0.179 | not established | series catalogue 20250509; delivery spec 2016 | could not be checked (TDK 403); held copies unchanged at source | -55..+125 C | 260 C, 10 s max (2016 delivery spec) / not stated | not stated |
| C50 | C1523 | 0402B102K500NT | 1 nF 50 V X7R 0402 (Fenghua) | basic, 4,125,202 | 0.0017 | exact NT code not listed on maker site; ND/AT shown in production | general spec A0006, 2026-09-09 | **newer found** (A0006; JLC/LCSC serve A0005) | -55..+125 C | peak about 260 C in graph, J-STD-020 / passes not stated | not stated |

## Currency check of the ten older parts

- Nine Samsung spec sheets re-downloaded today (`POST product.samsungsem.com/part/download.do`): all byte-identical. LCSC copies identical. `_samsung-general/MLCC_2512.pdf` and `MLCC_Automotive_2512.pdf` identical; names `_2611`/`_2612` return an HTML page, not a catalogue.
- Samsung product and characteristic pages: same content after removing timestamps and ignoring order (chart points are served in varying order). Status unchanged (CL21A226MAQNNN NRND, the other eight Mass Production).
- TDK: `product.tdk.com` answered 403 again (product page and general catalogue). JLCPCB and LCSC copies of the series catalogue, both Octopart files and the RS file are byte-identical to the held ones. Gaps of 2026-12-24 remain (no part-specific sheet, soft termination not established, no DC bias, MSL, lifecycle or pass limit).

## C50: 0402B102K500NT (Fenghua)

Documents used: A0006 = `0402B102K500NT/Fenghua-general-MLCC-A0006_fhcomp.pdf` (maker site, 30 PDF pages); A0005 = `0402B102K500NT/Fenghua-0402B102K500NT.pdf` (JLCPCB and LCSC copy). Both are the general-series specification, not a part-specific sheet.

### Findings

| Item | Finding | Source |
|---|---|---|
| Part code | 0402, B = X7R, 102 = 1 nF, K = +-10 %, 500 = 50 V, N = nickel barrier termination, T = 7 inch taped (D = 13 inch) | A0006 p3 |
| Listing | Maker search finds 0402B102K500ND (general series, 13 inch) and 0402B102K500AT (flexible termination, another series). No entry for the NT code; the general specification covers it through the ordering code | maker site, 2026-12-25 |
| Pinout | two terminals, no polarity | A0006 p3 |
| Size | 1.00+-0.05 x 0.50+-0.05 mm, T 0.50+-0.05 (code CA), terminal width 0.25+-0.05 | A0006 p5 (dimension table), p8 (1 nF X7R 50 V = CA) |
| Temperature | X7R +-15 %, -55..+125 C | A0006 p5 |
| Absolute maximum / recommended operating | no such tables. Rated 50 V DC. No statement on DC+AC peak or surge (gap). Tests only: withstanding voltage 250 % of rated 1-5 s; humidity load at rated voltage 500 h; life 2 x rated at 125 C, 1000 h | A0006 p17-19 |
| Land pattern, reflow (row L 1.00+-0.05, W 0.50+-0.05) | **A (gap) 0.30-0.50, B (land length) 0.35-0.45, C (land width) 0.40-0.60 mm**. Row for +-0.15/+-0.20 parts: 0.40-0.60 / 0.40-0.50 / 0.50-0.70. Same in A0005 (p28) | A0006 p28, table and drawing |
| Stencil | none published; only solder-fillet pictures (reflow, wave, iron) | A0006 p26-27 |
| Soldering method | 0402 X7R: reflow only (R) | A0006 p27 |
| Reflow profile | ramp up 3 C/s max; 150-180 C for 60-120 s; 20-50 s in the upper window; ramp down 6 C/s max; curve peak about 260 C; preheat delta-T <= 150 C. The window label is a low-resolution image reading like 2x0-260 C; its limit lines cross the curve near 220 C, so the lower bound is not reliably legible. New in A0006: "meets J-STD-020 lead-free reflow" | A0006 p28-29 |
| Passes, MSL | not stated (gap) | - |
| Resistance to soldering heat (test) | 265+-5 C, 10+-1 s, dC within +-15 % | A0006 p18 |
| Hand soldering | preheat delta-T <= 130 C, iron <= 350 C, <= 20 W, 1 mm tip recommended, <= 3 s, solder <= half chip thickness, no tip contact with ceramic | A0006 p29 |
| Mounting / handling | no placement force, board-position or depanelling guidance (gap). Bending test 1 mm; termination adhesion 2 N (<= 0402); do not reuse removed parts | A0006 p18, p25 |
| Storage | 5-40 C (below 30 C recommended), 20-70 % RH; over 6 months check packaging and appearance, over 1 year check solderability; no corrosive gas, sunlight | A0006 p25 |
| Use restriction | general consumer electronics; not recommended for listed high-reliability uses | A0006 p26 |
| Ageing | no ageing rate (gap); class II parts are de-aged 150 C 1 h, measured after 24 h | A0006 p16 |
| Capacitance, DF, IR | 1 kHz, 1.0 Vrms; DF limit for 50 V read from the merged table as <= 2.5 %; IR >= 10 000 Mohm for C <= 25 nF | A0006 p16-17 |
| DC bias (typical) | the maker page for ...500ND shows a curve labelled **0402B102J500N** (+-5 %, not this code): 0 V 0.991 nF; 3 V 0.984; 5 V 0.981; 12 V 0.966; 20 V 0.940; 25 V 0.919; 50 V 0.761 nF (-23 %) | `fhcomp-chart-data_0402B102K500ND.json` |
| Impedance (typical) | curve for ...500ND: minimum about 0.25 ohm at about 290 MHz | same file |
| Temperature and AC-voltage curves | tabs present, no data returned | same file |

### A0005 to A0006, what matters here

- Revision table: A0006 dated 2026-9-9 ("test conditions of some reliability items and recommended soldering methods"). A0005 is dated 2025-4-13 in the held copy and 2026-4-13 in the new one.
- Reflow: sentence on J-STD-020 added (p28). Termination adhesion hold time 60+1 s -> 10+1 s (p18). Life-test re-anneal list gains "1005 >= 10 nF" (p19; does not reach 1 nF).
- Recommended soldering method thresholds changed for 0805 and 1206 only (p27). Capacitance tables edited for other sizes or values; 0402 1 nF X7R 50 V stays code CA.
- Unchanged for this part: lands, dimensions, storage, hand soldering, profile graph.

### Where the project cites otherwise

- `docs/hardware/rev-2.0-system.md` line 3159 and `docs/hardware/footprints.md` line 407 cite the 30-page LCSC specification (`705023d3...`, = A0005) and give "gap 0.40-0.60, length 0.30-0.50, width 0.35-0.45 or 0.40-0.60". **This does not match the table** in A0005 p28 or A0006 p28: for 1.00+-0.05 parts it is gap 0.30-0.50, length 0.35-0.45, width 0.40-0.60.
- `docs/research/rev-2.0-sources.csv` line 29 (LCSC URL, hash 705023d3) still matches what LCSC and JLCPCB serve today; the maker has the newer A0006.

## Comparison across the documents

| Point | Fenghua C50 (A0006) | Samsung (spec sheets) | TDK (2016 general) |
|---|---|---|---|
| Lands, mm (gap/length/width) | 0.30-0.50 / 0.35-0.45 / 0.40-0.60 | 0402: 0.36-0.46 / 0.49-0.58 / 0.51-0.64 by part | 0805: 0.9-1.2 / 0.7-0.9 / 0.9-1.2 |
| Voltage | rated only, no DC+AC rule | DC or DC+AC peak not above rated | same rule |
| Dielectric | X7R +-15 %, -55..125 C | X5R to 85 C, X7R to 125 C | X7R to 125 C |
| Ageing | no rate | no rate | no rate |
| DC bias | typical curve for the J variant only | typical data per part | none obtained |

## Refusals and gaps

- TDK: 403. `https://china-fenghua.com/`, `https://www.china-fenghua.com/`: certificate name mismatch; `cdl.fhcomp.com`: untrusted certificate. None bypassed. The maker site was read at `https://www.fhcomp.com/` (same site as served on `http://www.china-fenghua.com/`).
- Fenghua: no part-specific sheet, separate soldering/handling note, stencil, MSL, pass limit or ageing rate found. The downloads pages searched hold resistor pulse curves and certificates, not MLCC application notes.

## Documents (accessed 2026-12-25)

### 0402B102K500NT (C1523)

| File | Revision, date | Currency | URL | SHA-256 |
|---|---|---|---|---|
| `0402B102K500NT/Fenghua-general-MLCC-A0006_fhcomp.pdf` | A0006, 2026-09-09 | newest found | https://www.fhcomp.com/uploads/20260922/110408_通用型系列多层片式陶瓷电容器-A0006.pdf | fcbcad908c6c321869c5ef7948315c2fe84700c50cf2e2e415e12de023482b2a |
| `0402B102K500NT/Fenghua-0402B102K500NT.pdf` | A0005 | superseded by A0006; unchanged at source | https://datasheet.lcsc.com/datasheet/pdf/09fe2daf22580a99fa7fea93ccb20fb7.pdf?productCode=C1523 (via https://www.lcsc.com/datasheet/C1523.pdf; JLCPCB record link gives the same bytes) | 705023d3be0454148a96fc2715d249a32d8ff442e70b64d1116d3490ed1d8136 |
| `0402B102K500NT/fhcomp-product-info_0402B102K500ND.html` | as served | new | https://www.fhcomp.com/zh-cn/product_info/?prod_code=0402B102K500ND | 3343ed318f20f77229dfb5abcd459e9c927b1000426bac8f6a6ef95c6985abb3 |
| `0402B102K500NT/fhcomp-chart-data_0402B102K500ND.json` | as served | new | POST https://www.fhcomp.com/product/get_chart_data prod_code=0402B102K500ND | 211e4db8931b655abb93d6db8295cd8b190bdb7945e1f00f92787f5c02450e7e |

### Older parts and general files

URLs and revisions as on 2026-12-24; SHA-256 computed today from the copy in `datasheets/`. Spec sheets: `masterKey` = part number without its last character, `type=specsheet`.


### CL21A226MAQNNNE (C45783)

| File | Revision, date | Currency today | URL | SHA-256 |
|---|---|---|---|---|
| `CL21A226MAQNNNE/samsung-specsheet_CL21A226MAQNNN.pdf` | DEC.03.2026 | still current | download.do masterKey=CL21A226MAQNNN | 4094fbf7159b10355c7abb48673f10174feb1bc9b4070294f53a80ee0772e9e8 |
| `CL21A226MAQNNNE/samsung-product-page_CL21A226MAQNNN.html` | as served | still current | https://product.samsungsem.com/mlcc/CL21A226MAQNNN.do | 4a4c8f6f480271e26211b829fd023cd4e85b75396ff43fa29c55d3b85cf31af5 |
| `CL21A226MAQNNNE/samsung-characteristics-weblib_CL21A226MAQNNN.html` | as served | still current | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL21A226MAQNNN | 6d7ed65bcbf76141a265da7f46bd4ffe80709d4990bc55f42c6c378e38681836 |
| `CL21A226MAQNNNE/LCSC-copy_C45783.pdf` | catalogue November 2015, superseded | unchanged at source (superseded catalogue) | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C45783 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### CL10A106MA8NRNC (C96446)

| File | Revision, date | Currency today | URL | SHA-256 |
|---|---|---|---|---|
| `CL10A106MA8NRNC/samsung-specsheet_CL10A106MA8NRN.pdf` | MAY.09.2024 | still current | download.do masterKey=CL10A106MA8NRN | 58c0dd5bc062977f460dbbee0e849b67df385ba0a81127b1c2858c4885fba105 |
| `CL10A106MA8NRNC/samsung-product-page_CL10A106MA8NRN.html` | as served | still current | https://product.samsungsem.com/mlcc/CL10A106MA8NRN.do | 8d4e50f5cda5763036805b18beb24dffc323e86822280ea5f753203d906ad02a |
| `CL10A106MA8NRNC/samsung-characteristics-weblib_CL10A106MA8NRN.html` | as served | still current | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL10A106MA8NRN | 53f0d9e6c369165e858ae47e63643d8f6b1d08826ed12ac40166c9193300a022 |
| `CL10A106MA8NRNC/LCSC-copy_C96446.pdf` | spec sheet MAY.09.2024 | unchanged at source | https://datasheet.lcsc.com/datasheet/pdf/24d8eb2e4bec5cc4dad0f294a4a8fd8e.pdf?productCode=C96446 | 20cd04b602d5cbe31f33d7c9f41463a27bb408c611a7376b08f7b8cec023580b |

### CL21A475KBQNNNE (C98192)

| File | Revision, date | Currency today | URL | SHA-256 |
|---|---|---|---|---|
| `CL21A475KBQNNNE/samsung-specsheet_CL21A475KBQNNN.pdf` | JAN.08.2025 | still current | download.do masterKey=CL21A475KBQNNN | 057800a991fe24f68f1fc95e8cf3b1c979b0ed8c4333ab2c41fdb09531c0c87f |
| `CL21A475KBQNNNE/samsung-product-page_CL21A475KBQNNN.html` | as served | still current | https://product.samsungsem.com/mlcc/CL21A475KBQNNN.do | a0ca67c83e5f4609ba43f6b4c2a3ba9a31757590685dfd3d8a4b47e91c33ac39 |
| `CL21A475KBQNNNE/samsung-characteristics-weblib_CL21A475KBQNNN.html` | as served | still current | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL21A475KBQNNN | f3381f68440900f37439e8fced98833d46edb1f8f99e71879250a660fc2303c6 |
| `CL21A475KBQNNNE/LCSC-copy_C98192.pdf` | catalogue November 2015, superseded | unchanged at source (superseded catalogue) | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C98192 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### CL05B104KO5NNNC (C1525)

| File | Revision, date | Currency today | URL | SHA-256 |
|---|---|---|---|---|
| `CL05B104KO5NNNC/samsung-specsheet_CL05B104KO5NNN.pdf` | APR.09.2024 | still current | download.do masterKey=CL05B104KO5NNN | 4f5a2dcf3dcb4c183cd55320ac4b1b050bbc89f066a0ce86353ece3e56294afd |
| `CL05B104KO5NNNC/samsung-product-page_CL05B104KO5NNN.html` | as served | still current | https://product.samsungsem.com/mlcc/CL05B104KO5NNN.do | a0e6b181eb5a96e267e593e6a04205ee7b379fda987741d86298c0f5b8b9f719 |
| `CL05B104KO5NNNC/samsung-characteristics-weblib_CL05B104KO5NNN.html` | as served | still current | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL05B104KO5NNN | c91795f6e34e41088ed61ed13cb828ccf6de80853dabe8826076a4d461a4975d |
| `CL05B104KO5NNNC/LCSC-copy_C1525.pdf` | catalogue November 2015, superseded | unchanged at source (superseded catalogue) | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C1525 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### CL05A105KA5NQNC (C52923)

| File | Revision, date | Currency today | URL | SHA-256 |
|---|---|---|---|---|
| `CL05A105KA5NQNC/samsung-specsheet_CL05A105KA5NQN.pdf` | DEC.04.2026 | still current | download.do masterKey=CL05A105KA5NQN | eaaa2ae5df290bfca19194d397ac340184813405c6082ddba41faefa30ab812c |
| `CL05A105KA5NQNC/samsung-product-page_CL05A105KA5NQN.html` | as served | still current | https://product.samsungsem.com/mlcc/CL05A105KA5NQN.do | cab3d67b01040526e4d9f03a540b510aa48e1e4e9d942ee23f2e80351dcc2f65 |
| `CL05A105KA5NQNC/samsung-characteristics-weblib_CL05A105KA5NQN.html` | as served | still current | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL05A105KA5NQN | d216701602e8c609e0ac9201b8427b6a23ed789cddda5ea56df259b6c7d53852 |
| `CL05A105KA5NQNC/LCSC-copy_C52923.pdf` | catalogue November 2015, superseded | unchanged at source (superseded catalogue) | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C52923 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### CL10A105KB8NNNC (C15849)

| File | Revision, date | Currency today | URL | SHA-256 |
|---|---|---|---|---|
| `CL10A105KB8NNNC/samsung-specsheet_CL10A105KB8NNN.pdf` | DEC.04.2026 | still current | download.do masterKey=CL10A105KB8NNN | da045c1817175e571d8cc10701445fde853de48fb03ec9e34f93f59443349582 |
| `CL10A105KB8NNNC/samsung-product-page_CL10A105KB8NNN.html` | as served | still current | https://product.samsungsem.com/mlcc/CL10A105KB8NNN.do | 8d31b565912c7dcac34a416653411a628440bd162e409f046d223e64dcd93e18 |
| `CL10A105KB8NNNC/samsung-characteristics-weblib_CL10A105KB8NNN.html` | as served | still current | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL10A105KB8NNN | 2d55b8a2e5fcf8958e16f97eb5dcef76eaf5f3a186bff76e1ce292b9a0b4473a |
| `CL10A105KB8NNNC/LCSC-copy_C15849.pdf` | catalogue November 2015, superseded | unchanged at source (superseded catalogue) | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C15849 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### CL21A475KAQNNNE (C1779)

| File | Revision, date | Currency today | URL | SHA-256 |
|---|---|---|---|---|
| `CL21A475KAQNNNE/samsung-specsheet_CL21A475KAQNNN.pdf` | DEC.03.2026 | still current | download.do masterKey=CL21A475KAQNNN | 17d6f1433f5ecc46200e0efb5a4707a1a884bee1fb590c8a106e9b7a9990f60a |
| `CL21A475KAQNNNE/samsung-product-page_CL21A475KAQNNN.html` | as served | still current | https://product.samsungsem.com/mlcc/CL21A475KAQNNN.do | 7b206deeae81efd522d7a69a598fe95d43eb94aae5b83bd68a65c077db46f33e |
| `CL21A475KAQNNNE/samsung-characteristics-weblib_CL21A475KAQNNN.html` | as served | still current | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL21A475KAQNNN | 4439bc26539b0edaab7a4b94ca189a41362091beeed5b48ba8a97910928b1040 |
| `CL21A475KAQNNNE/LCSC-copy_C1779.pdf` | catalogue November 2015, superseded | unchanged at source (superseded catalogue) | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C1779 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### CL05B104KB54PNC (C307331)

| File | Revision, date | Currency today | URL | SHA-256 |
|---|---|---|---|---|
| `CL05B104KB54PNC/samsung-specsheet_CL05B104KB54PN.pdf` | JUL.15.2025 (automotive, AEC-Q200) | still current | download.do masterKey=CL05B104KB54PN | 92054b775800cad8af0cd2438eb29217aaa6ed61220d6d54b72dff4086906ad3 |
| `CL05B104KB54PNC/samsung-product-page_CL05B104KB54PN.html` | as served | still current | https://product.samsungsem.com/mlcc/CL05B104KB54PN.do | edd7d6be26fd4b0862724a3ef444ebc94ef14af832b4c3b9a1a3b7ef6e3f1f3e |
| `CL05B104KB54PNC/samsung-characteristics-weblib_CL05B104KB54PN.html` | as served | still current | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL05B104KB54PN | eb59224c6b3cbfebf3a4ece35a3871f141110e04d7a81afa46fa30bc8785aea5 |
| `CL05B104KB54PNC/LCSC-copy_C307331.pdf` | catalogue November 2015, superseded | unchanged at source (superseded catalogue) | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C307331 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### CL05B103KB5NNNC (C15195)

| File | Revision, date | Currency today | URL | SHA-256 |
|---|---|---|---|---|
| `CL05B103KB5NNNC/samsung-specsheet_CL05B103KB5NNN.pdf` | DEC.04.2026 | still current | download.do masterKey=CL05B103KB5NNN | 66f3cb9cdf1326e1ab55a91a57814bab13f76429433f078fb40ada3d34f020f8 |
| `CL05B103KB5NNNC/samsung-product-page_CL05B103KB5NNN.html` | as served | still current | https://product.samsungsem.com/mlcc/CL05B103KB5NNN.do | 695b40aa3418ea7668f0e36c7de78c956d24e5bf6a1280da2b0c3504b8e96801 |
| `CL05B103KB5NNNC/samsung-characteristics-weblib_CL05B103KB5NNN.html` | as served | still current | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL05B103KB5NNN | 4892ed5cfc1052ed064b6d8d76ccde01107581368fb1fe7bcd3fec0d0ef8cf60 |
| `CL05B103KB5NNNC/LCSC-copy_C15195.pdf` | catalogue November 2015, superseded | unchanged at source (superseded catalogue) | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C15195 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### C2012X7R1H475KT0A0S (C49296963)

| File | Revision, date | Currency today | URL | SHA-256 |
|---|---|---|---|---|
| `C2012X7R1H475KT0A0S/JLCPCB-copy_C49296963.pdf` | general series catalogue, 20250509 (zh) | unchanged at source; TDK newer could not be checked | JLCPCB record `dataManualFileAccessIdUrl` (signed, expiring link) | aeac2193819c073d62beb21e027c1ffbc2a4b660425ca2184f0d14aba2c60e10 |
| `C2012X7R1H475KT0A0S/LCSC-copy_C49296963.pdf` | same file | unchanged at source; TDK newer could not be checked | https://datasheet.lcsc.com/datasheet/pdf/2579435632603beb889b4c10c7caa0cd.pdf?productCode=C49296963 | aeac2193819c073d62beb21e027c1ffbc2a4b660425ca2184f0d14aba2c60e10 |
| `C2012X7R1H475KT0A0S/Octopart_TDK_delivery-spec_C-General_2016.pdf` | SPEC C-General-c, January 2016 | unchanged at source; newer could not be checked | https://datasheet.octopart.com/C2012X5R1V226M125AC-TDK-datasheet-68298673.pdf | a0c7ec06f6262637c8fd6a01677ed7dce4ee48a852e9c09ee954ebadcb6eac79 |
| `C2012X7R1H475KT0A0S/Octopart_TDK_soft_2015.pdf` | mlcc_commercial_soft_en 20150612 | unchanged; superseded | https://datasheet.octopart.com/C3225X7R2E104K200AE-TDK-datasheet-43457110.pdf | 6ed9764dc7ab6b06f327f3f7a755f1c4cc520cf08f6b9fdb0735807352d73b10 |
| `C2012X7R1H475KT0A0S/RS_TDK_mlcc.pdf` | created 2022-02-03, other part C2012X7R2E102K085AA | unchanged at source; newer could not be checked | https://docs.rs-online.com/89bd/A700000008627225.pdf | 6eaa93ba2bdc1ccf9cb74acfedee8ef17d15711e43bf5ba21677dc8336cacee9 |

### General (Samsung)

| File | Revision, date | Currency today | URL | SHA-256 |
|---|---|---|---|---|
| `_samsung-general/MLCC_2512.pdf` | December 2025 | still current | https://weblib.samsungsem.com/resources/file/product-catalog/MLCC_2512.pdf | 99f87a705209ab4e097df75e0bdaf61cb7abd162b60e88fdb376d121f952e0b7 |
| `_samsung-general/MLCC_Automotive_2512.pdf` | December 2025 | still current | https://weblib.samsungsem.com/resources/file/product-catalog/MLCC_Automotive_2512.pdf | b04c4f3d981262f62ab1e679a1e20f24016f80ff58e5d27693bdc959a553ef71 |
