# Sources: capacitors (Samsung Electro-Mechanics), gathered 2026-12-23

All nine are two-terminal, non-polarised class II MLCCs. JLCPCB data from `evidence/jlc-stock-2026-12-23.json` (not queried again); the maker part number behind each LCSC number matches the given one. Page numbers are PDF page numbers. "Spec" = the part's Samsung specification sheet, "Cat" = `_samsung-general/MLCC_2512.pdf`. Paths are relative to `datasheets/`.

## Table 1: lines

| References | Value | LCSC | Maker part number (confirmed) | JLC library, stock | Maker status | Spec issued | Temp. range | Max reflow, passes | MSL |
|---|---|---|---|---|---|---|---|---|---|
| C1, C2, C5, C35 | 22 uF | C45783 | CL21A226MAQNNNE | basic, 3,843,120 | NRND (replacement CL21A226MAYNNN#) | DEC.03.2026 | -55..+85 C | 260 C peak; fewer than 3 recommended | 1 |
| C3 | 10 uF | C96446 | CL10A106MA8NRNC | basic, 4,328,991 | Mass Production | MAY.09.2024 | -55..+85 C | 260 C peak; fewer than 3 recommended | 1 |
| C4, C9, C26, C42, C44, C45, C46, C47 | 4.7 uF | C98192 | CL21A475KBQNNNE | extended, 280,964 | Mass Production | JAN.08.2025 | -55..+85 C | 260 C peak; fewer than 3 recommended | 1 |
| C6, C8, C10, C13, C14, C30, C31, C32, C38 | 100 nF | C1525 | CL05B104KO5NNNC | basic, 26,049,812 | Mass Production | APR.09.2024 | -55..+125 C | 260 C peak; fewer than 3 recommended | 1 |
| C7, C11, C12, C40, C41 | 1 uF | C52923 | CL05A105KA5NQNC | basic, 12,256,432 | Mass Production | DEC.04.2026 | -55..+85 C | 260 C peak; fewer than 3 recommended | 1 |
| C17-C24, C27, C28 | 1 uF | C15849 | CL10A105KB8NNNC | basic, 11,892,207 | Mass Production | DEC.04.2026 | -55..+85 C | 260 C peak; fewer than 3 recommended | 1 |
| C25 | 4.7 uF | C1779 | CL21A475KAQNNNE | basic, 1,507,050 | Mass Production | DEC.03.2026 | -55..+85 C | 260 C peak; fewer than 3 recommended | 1 |
| C34, C37 | 100 nF | C155422 | CL05B104KA5NNNC | extended, 31,687 | Mass Production | APR.09.2024 | -55..+125 C | 260 C peak; fewer than 3 recommended | 1 |
| C39, C43 | 10 nF | C318576 | CL05B103KA5NNNC | extended, 96,562 | Mass Production | APR.09.2024 | -55..+125 C | 260 C peak; fewer than 3 recommended | 1 |

## Table 2: part number decoded (Cat p6-8; each Spec p1)

Code order: CL = MLCC, size, dielectric, capacitance, tolerance, rated voltage, thickness, electrode/termination/plating, product or size control code, special, packaging. All nine: inner electrode Ni, termination Cu, plating Ni/Sn 100 % (Pb free).

| Part | Size inch/mm | Dielectric | Tolerance | Rated V DC | L / W / T mm | Termination width BW mm | 9th-position code | Packaging |
|---|---|---|---|---|---|---|---|---|
| CL21A226MAQNNNE | 0805/2012 | X5R (+-15 %, -55..+85 C) | M +-20 % | A 25 | 2.00+-0.15 / 1.25+-0.15 / 1.25+-0.15 | 0.50 +0.20/-0.30 | N normal | E embossed 7in, 2K |
| CL10A106MA8NRNC | 0603/1608 | X5R (+-15 %, -55..+85 C) | M +-20 % | A 25 | 1.60+-0.20 / 0.80+-0.20 / 0.80+-0.20 | 0.30+-0.20 | R size control (0603 +-0.20) | C paper tape 7in, 4K |
| CL21A475KBQNNNE | 0805/2012 | X5R (+-15 %, -55..+85 C) | K +-10 % | B 50 | 2.00+-0.15 / 1.25+-0.15 / 1.25+-0.15 | 0.50 +0.20/-0.30 | N normal | E embossed 7in, 2K |
| CL05B104KO5NNNC | 0402/1005 | X7R (+-15 %, -55..+125 C) | K +-10 % | O 16 | 1.00+-0.05 / 0.50+-0.05 / 0.50+-0.05 | 0.25+-0.10 | N normal | C paper tape 7in, 10K |
| CL05A105KA5NQNC | 0402/1005 | X5R (+-15 %, -55..+85 C) | K +-10 % | A 25 | 1.00+-0.10 / 0.50+-0.10 / 0.50+-0.10 | 0.25+-0.10 | Q size control (0402 +-0.10) | C paper tape 7in, 10K |
| CL10A105KB8NNNC | 0603/1608 | X5R (+-15 %, -55..+85 C) | K +-10 % | B 50 | 1.60+-0.10 / 0.80+-0.10 / 0.80+-0.10 | 0.30+-0.20 | N normal | C paper tape 7in, 4K |
| CL21A475KAQNNNE | 0805/2012 | X5R (+-15 %, -55..+85 C) | K +-10 % | A 25 | 2.00+-0.15 / 1.25+-0.15 / 1.25+-0.15 | 0.50 +0.20/-0.30 | N normal | E embossed 7in, 2K |
| CL05B104KA5NNNC | 0402/1005 | X7R (+-15 %, -55..+125 C) | K +-10 % | A 25 | 1.00+-0.05 / 0.50+-0.05 / 0.50+-0.05 | 0.25+-0.10 | N normal | C paper tape 7in, 10K |
| CL05B103KA5NNNC | 0402/1005 | X7R (+-15 %, -55..+125 C) | K +-10 % | A 25 | 1.00+-0.05 / 0.50+-0.05 / 0.50+-0.05 | 0.25+-0.10 | N normal | C paper tape 7in, 10K |

Thickness code (10th character group "7"): 5 = 0.50 mm (0402), 8 = 0.80 mm (0603), Q = 1.25+-0.15 mm (0805) (Cat p7); a size control code widens the tolerance (Cat p8).

## Table 3: DC bias, capacitance left in % of the 0 V value (maker Component Library data, typical, 25 C, not guaranteed)

Read from the data arrays embedded in `<part>/samsung-characteristics-weblib_<part>.html` (graphType DCBias), linear interpolation. Measurement 1 kHz / 1 Vrms; CL21A226: 120 Hz / 0.5 Vrms. "-" = above rated voltage, no data.

| Part (value, rated) | 3.3 V | 5 V | 12 V | 20 V | rated V |
|---|---|---|---|---|---|
| CL21A226MAQNNNE (22 uF, 25 V) | 67.7 | 48.7 | 18.6 | 9.7 | 7.3 (25 V) |
| CL10A106MA8NRNC (10 uF, 25 V) | 66.0 | 47.2 | 17.7 | 9.2 | 6.9 (25 V) |
| CL21A475KBQNNNE (4.7 uF, 50 V) | 83.9 | 68.2 | 30.8 | 16.2 | 5.7 (50 V) |
| CL05B104KO5NNNC (100 nF, 16 V) | 96.1 | 90.5 | 63.4 | - | 49.3 (16 V) |
| CL05A105KA5NQNC (1 uF, 25 V) | 72.9 | 55.2 | 21.0 | 10.6 | 8.2 (25 V) |
| CL10A105KB8NNNC (1 uF, 50 V) | 81.6 | 65.6 | 29.0 | 15.3 | 5.8 (50 V) |
| CL21A475KAQNNNE (4.7 uF, 25 V) | 83.9 | 68.2 | 30.8 | 16.2 | 12.1 (25 V) |
| CL05B104KA5NNNC (100 nF, 25 V) | 96.1 | 92.3 | 73.9 | 53.1 | 41.1 (25 V) |
| CL05B103KA5NNNC (10 nF, 25 V) | 100.3 | 99.6 | 93.6 | 83.4 | 76.3 (25 V) |

## Table 4: temperature and AC level (same data pages, typical)

TCC = change from 25 C with no bias. "Bias+TCC" = the maker's combined curve, relative to the unbiased 25 C value; its bias voltage is not stated in the data (the 25 C value matches about half the rated voltage: my reading, not the maker's). AC = change at 0.1 Vrms and 0.5 Vrms AC relative to the curve's zero.

| Part | TCC min..max % over range | Bias+TCC min..max % | AC 0.1 Vrms % | AC 0.5 Vrms % |
|---|---|---|---|---|
| CL21A226MAQNNNE | -11.7..+0.0 | -84.8..-82.2 | -17.7 | -0.1 |
| CL10A106MA8NRNC | -11.9..+0.0 | -86.0..-82.6 | -20.3 | -7.7 |
| CL21A475KBQNNNE | -13.9..+0.2 | -90.6..-86.3 | -25.1 | -12.2 |
| CL05B104KO5NNNC | -10.9..+0.1 | -29.7..-19.8 | -11.6 | -4.7 |
| CL05A105KA5NQNC | -5.5..+0.1 | -81.5..-78.4 | -19.4 | -7.7 |
| CL10A105KB8NNNC | -8.5..+0.1 | -90.3..-87.2 | -18.3 | -8.0 |
| CL21A475KAQNNNE | -13.9..+0.2 | -74.5..-70.7 | -25.1 | -12.2 |
| CL05B104KA5NNNC | -12.7..+0.7 | -39.6..-28.3 | -9.6 | -4.1 |
| CL05B103KA5NNNC | -10.6..+0.0 | -16.5..-6.8 | -7.7 | -3.3 |

## Table 5: maker reflow land, mm (a = gap, b = land length, c = land width)

Spec section 5-4 "Land Dimension", Reflow Footprint (p34 for CL05A105 and CL21A226, p33 for the others); identical table in Cat p48. The row is chosen by size and chip tolerance. Maker note: the recommendation is "determined by evaluating the actual SET and a board". No stencil thickness or aperture is given (gap).

| Part | a / b / c |
|---|---|
| CL21A226MAQNNNE | 0.81-0.91 / 0.90-1.00 / 1.30-1.40 (row 2012 +-0.15) |
| CL10A106MA8NRNC | 0.67-0.77 / 0.74-0.84 / 0.95-1.05 (row 1608 +-0.20) |
| CL21A475KBQNNNE | 0.81-0.91 / 0.90-1.00 / 1.30-1.40 (row 2012 +-0.15) |
| CL05B104KO5NNNC | 0.36-0.44 / 0.49-0.57 / 0.51-0.59 (row 1005 +-0.05) |
| CL05A105KA5NQNC | 0.38-0.46 / 0.50-0.58 / 0.56-0.64 (row 1005 +-0.10) |
| CL10A105KB8NNNC | 0.63-0.73 / 0.71-0.81 / 0.80-0.90 (row 1608 +-0.10) |
| CL21A475KAQNNNE | 0.81-0.91 / 0.90-1.00 / 1.30-1.40 (row 2012 +-0.15) |
| CL05B104KA5NNNC | 0.36-0.44 / 0.49-0.57 / 0.51-0.59 (row 1005 +-0.05) |
| CL05B103KA5NNNC | 0.36-0.44 / 0.49-0.57 / 0.51-0.59 (row 1005 +-0.05) |
| (replacement CL21A226MAYNNN, +-0.20) | 0.83-0.93 / 0.91-1.01 / 1.35-1.45 |

## Common to all nine: where each item is and the key figures

Page numbers: first number for the specs with a derating chapter (CL05A105KA5NQNC, CL21A226MAQNNNE; 39 pages), second for the other seven (38 pages).

- Pinout: two terminals, no polarity; structure drawing Spec p1 (section B).
- Absolute maximum / operating conditions: applied voltage not above rated (DC or DC + AC peak; AC or pulse peak-to-peak), surge and ESD included not above rated: section 3 "Applied Voltage", Spec p19 / p18. Surface temperature including self-heating not above the maximum operating temperature (6-5, p37 / p36); self-heating rise not above 20 C (2-6, p15). Withstanding-voltage test 250 % of rated (Spec p2; a test, not a rating).
- High temperature test voltage (Spec p2): 100 % of rated for CL05A105KA5NQNC and CL21A226MAQNNNE ("Derating A"); 150 % for CL10A106, CL10A105, both CL21A475, CL05B104KA; 200 % for CL05B104KO and CL05B103KA. Duration 1000 h at maximum operating temperature.
- Derating (only the two "Derating A" parts), section 3-1, p18: the graph is headed "Example"; for the 85 C curve 100 % up to about 65 C, falling to about 70 % at 85 C (read from the graph).
- Ageing: section 2-4, p13 (Cat p31): capacitance falls linearly with log of time; restored by 150 C for 1 h. NO per-decade figure is published for any of the parts ("check with SEMCO"): gap.
- Reflow: Spec p2 "meets IPC/JEDEC J-STD-020 F"; section 4-4, p23 / p22: preheat 150-200 C for 60-120 s, 30-150 s above 217 C, peak 240-260 C, delta-T at most 150 C for sizes up to 3216, natural air cooling (4-4-3), "less than three times". Resistance to soldering heat test: solder pot 270 C, 10 s (p2).
- Soldering iron / spot heater / rework: 4-6 (iron at most 350 C, preheat, at most 3 s, 20 W and 3 mm tip max; hot air nozzle at least 5 mm, at most 400 C, 10 s). Cat p42-43.
- Mounting and orientation (section 4-1, p21 / p20; Cat p37): put the long axis of the capacitor parallel to the direction in which the board is stressed, as the figure "Recommended" shows. Near a cut-out or break-off line (4-1-2): the figure ranks stress 2 > 1, 3 > 1, 4 > 1, where position 1 is the reference: chip lying parallel to the cutting line and set back from it; consult the figure for the positions. Near screw holes (4-1-3): mount as far away as possible. NO numeric distance to a board edge, cut line or screw is published: gap.
- Bending / handling: pick-and-place nozzle force at most 300 gf; support the board on two-sided assembly (4-3); probe support pins (4-8); no bending or twisting at depanelling (4-9), handling, connector insertion, screw fastening (4-10). Bending test limit 1 mm at 1 mm/s, capacitance change within +-10 % (Spec p2).
- Solder amount (4-4-4): excess fillet raises crack risk, too little weakens adhesion; no figure.
- Flux at most 0.1 % halogen (4-12); ultrasonic cleaning may crack (4-7); coating resin stress (4-13).
- Storage (6-1, p36 / p35; Cat p49): 0-40 C, 0-70 % RH, use within 6 months of the maker's outgoing delivery or check solderability. MSL 1, "Baking is not required" (stated in Spec 6-1-3).
- Errata / PCN: none published on the product pages.

## Lifecycle

- Product pages (accessed 2026-12-23): CL21A226MAQNNN is **NRND**, recommended replacement CL21A226MAYNNN# (Mass Production, 22 uF 25 V X5R +-20 %, L/W/T 2.00/1.25/1.25 +-0.20 instead of +-0.15, page shows derating "N/A"). Its specification sheet and curves were not gathered: it is not on the board. The other eight show Mass Production.

## Revisions compared with what the project cites (`docs/hardware/rev-2.0-preorder-evidence-2026-12-12.md`)

- No newer revision for any part. The specification sheets of CL21A226MAQ, CL10A106, CL21A475KBQ, CL05B104KO, CL05A105, CL10A105 and CL21A475KAQ are byte-identical to the hashes cited there (same issue dates); so are Cat MLCC_2512 and the two LCSC copies.
- CL05B104KA5NNNC and CL05B103KA5NNNC: the project's page cites no document for them (nor does `docs/research/rev-2.0-sources.csv`, which has no row for any of these nine).
- The NRND state of CL21A226MAQNNNE is already recorded by the project (check of 2026-12-12, F2B-F4).

## Gaps, refusals, rejected documents

- No per-decade ageing rate, no numeric board-edge distance, no stencil recommendation (above).
- Samsung Technical Articles page (`_samsung-general/samsung-technical-articles.html`): article list loads by script; no separate land-pattern or soldering application note obtained.
- S-parameter / SPICE / 3D model downloads not fetched (not soldering or use documents).
- `www.lcsc.com/datasheet/lcsc_datasheet_..._.pdf` (JLCPCB's `dataManualUrl`) answered HTTP 403 to Python's urllib; not worked around. `www.lcsc.com/datasheet/<C number>.pdf` answered plain curl with a viewer page naming the `datasheet.lcsc.com` file, which was downloaded.
- Rejected as data sheet: the file LCSC serves for 8 of 9 numbers is the same Samsung general catalogue of November 2015 (SHA-256 96baebe4...), superseded and not part specific. C96446's LCSC file is a different render of the MAY.09.2024 spec sheet; the maker's download is used.
- samsungsem download server was slow: first tries timed out at 60 s and were repeated; all saved files are complete (size equals the server's length).

## Documents (accessed 2026-12-23; SHA-256)

Specification sheets: `POST https://product.samsungsem.com/part/download.do` with `masterKey=<part without last character>&type=specsheet`; revision = issue date. Product pages `https://product.samsungsem.com/mlcc/<key>.do` and data pages `https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=<key>` carry no revision (as served).

### CL21A226MAQNNNE (C45783)

| File | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `CL21A226MAQNNNE/samsung-specsheet_CL21A226MAQNNN.pdf` | DEC.03.2026 | download.do masterKey=CL21A226MAQNNN | 4094fbf7159b10355c7abb48673f10174feb1bc9b4070294f53a80ee0772e9e8 |
| `CL21A226MAQNNNE/samsung-product-page_CL21A226MAQNNN.html` | as served | https://product.samsungsem.com/mlcc/CL21A226MAQNNN.do | 4a4c8f6f480271e26211b829fd023cd4e85b75396ff43fa29c55d3b85cf31af5 |
| `CL21A226MAQNNNE/samsung-characteristics-weblib_CL21A226MAQNNN.html` | as served | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL21A226MAQNNN | 6d7ed65bcbf76141a265da7f46bd4ffe80709d4990bc55f42c6c378e38681836 |
| `CL21A226MAQNNNE/LCSC-copy_C45783.pdf` | catalogue November 2015, superseded | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C45783 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### CL10A106MA8NRNC (C96446)

| File | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `CL10A106MA8NRNC/samsung-specsheet_CL10A106MA8NRN.pdf` | MAY.09.2024 | download.do masterKey=CL10A106MA8NRN | 58c0dd5bc062977f460dbbee0e849b67df385ba0a81127b1c2858c4885fba105 |
| `CL10A106MA8NRNC/samsung-product-page_CL10A106MA8NRN.html` | as served | https://product.samsungsem.com/mlcc/CL10A106MA8NRN.do | 8d4e50f5cda5763036805b18beb24dffc323e86822280ea5f753203d906ad02a |
| `CL10A106MA8NRNC/samsung-characteristics-weblib_CL10A106MA8NRN.html` | as served | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL10A106MA8NRN | 53f0d9e6c369165e858ae47e63643d8f6b1d08826ed12ac40166c9193300a022 |
| `CL10A106MA8NRNC/LCSC-copy_C96446.pdf` | spec sheet MAY.09.2024 | https://datasheet.lcsc.com/datasheet/pdf/24d8eb2e4bec5cc4dad0f294a4a8fd8e.pdf?productCode=C96446 | 20cd04b602d5cbe31f33d7c9f41463a27bb408c611a7376b08f7b8cec023580b |

### CL21A475KBQNNNE (C98192)

| File | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `CL21A475KBQNNNE/samsung-specsheet_CL21A475KBQNNN.pdf` | JAN.08.2025 | download.do masterKey=CL21A475KBQNNN | 057800a991fe24f68f1fc95e8cf3b1c979b0ed8c4333ab2c41fdb09531c0c87f |
| `CL21A475KBQNNNE/samsung-product-page_CL21A475KBQNNN.html` | as served | https://product.samsungsem.com/mlcc/CL21A475KBQNNN.do | a0ca67c83e5f4609ba43f6b4c2a3ba9a31757590685dfd3d8a4b47e91c33ac39 |
| `CL21A475KBQNNNE/samsung-characteristics-weblib_CL21A475KBQNNN.html` | as served | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL21A475KBQNNN | f3381f68440900f37439e8fced98833d46edb1f8f99e71879250a660fc2303c6 |
| `CL21A475KBQNNNE/LCSC-copy_C98192.pdf` | catalogue November 2015, superseded | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C98192 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### CL05B104KO5NNNC (C1525)

| File | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `CL05B104KO5NNNC/samsung-specsheet_CL05B104KO5NNN.pdf` | APR.09.2024 | download.do masterKey=CL05B104KO5NNN | 4f5a2dcf3dcb4c183cd55320ac4b1b050bbc89f066a0ce86353ece3e56294afd |
| `CL05B104KO5NNNC/samsung-product-page_CL05B104KO5NNN.html` | as served | https://product.samsungsem.com/mlcc/CL05B104KO5NNN.do | a0e6b181eb5a96e267e593e6a04205ee7b379fda987741d86298c0f5b8b9f719 |
| `CL05B104KO5NNNC/samsung-characteristics-weblib_CL05B104KO5NNN.html` | as served | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL05B104KO5NNN | c91795f6e34e41088ed61ed13cb828ccf6de80853dabe8826076a4d461a4975d |
| `CL05B104KO5NNNC/LCSC-copy_C1525.pdf` | catalogue November 2015, superseded | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C1525 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### CL05A105KA5NQNC (C52923)

| File | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `CL05A105KA5NQNC/samsung-specsheet_CL05A105KA5NQN.pdf` | DEC.04.2026 | download.do masterKey=CL05A105KA5NQN | eaaa2ae5df290bfca19194d397ac340184813405c6082ddba41faefa30ab812c |
| `CL05A105KA5NQNC/samsung-product-page_CL05A105KA5NQN.html` | as served | https://product.samsungsem.com/mlcc/CL05A105KA5NQN.do | cab3d67b01040526e4d9f03a540b510aa48e1e4e9d942ee23f2e80351dcc2f65 |
| `CL05A105KA5NQNC/samsung-characteristics-weblib_CL05A105KA5NQN.html` | as served | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL05A105KA5NQN | d216701602e8c609e0ac9201b8427b6a23ed789cddda5ea56df259b6c7d53852 |
| `CL05A105KA5NQNC/LCSC-copy_C52923.pdf` | catalogue November 2015, superseded | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C52923 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### CL10A105KB8NNNC (C15849)

| File | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `CL10A105KB8NNNC/samsung-specsheet_CL10A105KB8NNN.pdf` | DEC.04.2026 | download.do masterKey=CL10A105KB8NNN | da045c1817175e571d8cc10701445fde853de48fb03ec9e34f93f59443349582 |
| `CL10A105KB8NNNC/samsung-product-page_CL10A105KB8NNN.html` | as served | https://product.samsungsem.com/mlcc/CL10A105KB8NNN.do | 8d31b565912c7dcac34a416653411a628440bd162e409f046d223e64dcd93e18 |
| `CL10A105KB8NNNC/samsung-characteristics-weblib_CL10A105KB8NNN.html` | as served | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL10A105KB8NNN | 2d55b8a2e5fcf8958e16f97eb5dcef76eaf5f3a186bff76e1ce292b9a0b4473a |
| `CL10A105KB8NNNC/LCSC-copy_C15849.pdf` | catalogue November 2015, superseded | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C15849 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### CL21A475KAQNNNE (C1779)

| File | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `CL21A475KAQNNNE/samsung-specsheet_CL21A475KAQNNN.pdf` | DEC.03.2026 | download.do masterKey=CL21A475KAQNNN | 17d6f1433f5ecc46200e0efb5a4707a1a884bee1fb590c8a106e9b7a9990f60a |
| `CL21A475KAQNNNE/samsung-product-page_CL21A475KAQNNN.html` | as served | https://product.samsungsem.com/mlcc/CL21A475KAQNNN.do | 7b206deeae81efd522d7a69a598fe95d43eb94aae5b83bd68a65c077db46f33e |
| `CL21A475KAQNNNE/samsung-characteristics-weblib_CL21A475KAQNNN.html` | as served | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL21A475KAQNNN | 4439bc26539b0edaab7a4b94ca189a41362091beeed5b48ba8a97910928b1040 |
| `CL21A475KAQNNNE/LCSC-copy_C1779.pdf` | catalogue November 2015, superseded | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C1779 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### CL05B104KA5NNNC (C155422)

| File | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `CL05B104KA5NNNC/samsung-specsheet_CL05B104KA5NNN.pdf` | APR.09.2024 | download.do masterKey=CL05B104KA5NNN | c08e9e05d95afa6b82ca0affd4b7c27d7d393fc4101dceae54f22f4b2c41a4e7 |
| `CL05B104KA5NNNC/samsung-product-page_CL05B104KA5NNN.html` | as served | https://product.samsungsem.com/mlcc/CL05B104KA5NNN.do | 001f80d3aa837716bf5cb2c44a973b46f4ae720f657eb181f7672afa21fe953b |
| `CL05B104KA5NNNC/samsung-characteristics-weblib_CL05B104KA5NNN.html` | as served | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL05B104KA5NNN | c9242cbc0ea9bf0d19905d384995296df35a0a38433e1eb30fca53aa39affde7 |
| `CL05B104KA5NNNC/LCSC-copy_C155422.pdf` | catalogue November 2015, superseded | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C155422 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### CL05B103KA5NNNC (C318576)

| File | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `CL05B103KA5NNNC/samsung-specsheet_CL05B103KA5NNN.pdf` | APR.09.2024 | download.do masterKey=CL05B103KA5NNN | e193a85997b5973e419e63c71350590d93b8fa6ac0b1733e40352aa89124810a |
| `CL05B103KA5NNNC/samsung-product-page_CL05B103KA5NNN.html` | as served | https://product.samsungsem.com/mlcc/CL05B103KA5NNN.do | b2e903058323f78f10d4b33abd216976fae8ebdbaa27ea42a01f164156620fa8 |
| `CL05B103KA5NNNC/samsung-characteristics-weblib_CL05B103KA5NNN.html` | as served | https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL05B103KA5NNN | 67d7252d2f751cb05c3abdb825f590028edbc90881bd0457812cef761fd00608 |
| `CL05B103KA5NNNC/LCSC-copy_C318576.pdf` | catalogue November 2015, superseded | https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C318576 | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 |

### General

| File | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `_samsung-general/MLCC_2512.pdf` | December 2025 (PDF created 2026-07-20, Last-Modified 2026-07-21); newest listed on the catalogue page | https://weblib.samsungsem.com/resources/file/product-catalog/MLCC_2512.pdf | 99f87a705209ab4e097df75e0bdaf61cb7abd162b60e88fdb376d121f952e0b7 |
| `_samsung-general/samsung-product-catalog-page.html` | as served | https://product.samsungsem.com/product-catalog.do | 594c962673e96a3e2f5b8a4a979fd33967a162e46749f96abed554f20ba787e2 |
| `_samsung-general/samsung-technical-articles.html` | as served | https://product.samsungsem.com/technical-articles/list.do | 77f4a406033b2aeebc7e5c414f8080f6795028f2d15eb0ab1685dc75f83031b9 |
| `CL21A226MAYNNNE/samsung-product-page_CL21A226MAYNNN.html` | as served (replacement part) | https://product.samsungsem.com/mlcc/CL21A226MAYNNN.do | 4f51b29d183368010240e2e5379298b5d2aebe604ab0e26ac9349315054b335a |
