# Sources, group power

Fetched 2026-12-23. Stock and library class are from `evidence/jlc-stock-2026-12-23.json` (JLCPCB not queried again). "exp" = extended. All TI and SG Micro main data sheets are byte-identical (SHA-256) to the revisions in `docs/research/rev-2.0-sources.csv`: **no newer data sheet for any of the six parts**. No errata document was found for any part (none is referenced by the data sheets; TI's product pages were not searched for errata separately).

| Ref | LCSC | Maker part number (JLC record) | JLC stock, class | Temperature | Max reflow, passes | MSL | Lifecycle |
|---|---|---|---|---|---|---|---|
| U1 | C1855726 | TI TPD2E2U06DCKR | 27, exp (canPresaleNumber -3685) | TA -40..125 °C; storage -65..155 °C | 260 °C; 3 (TI general note) | 1 | Active |
| U2 | C3032935 | TI TPS62932DRLR | 10625, exp | TJ -40..150 °C; storage -65..150 °C | 260 °C; 3 (TI general note) | 1 | Active |
| U3 | C5151474 | SGMICRO SGM2210-3.3XN5G/TR | 5309, exp | TJ -40..125 °C (rec.), 150 °C abs.; storage -65..150 °C | only "lead temperature (soldering, 10 s) 260 °C"; **passes and reflow profile not published** | 1 (maker's product page) | Active (maker's product page) |
| U13, U14 | C128401 | TI TPS25200DRVR | 10080, exp | TJ -40..125 °C; storage -65..150 °C | 260 °C; 3 | 2 (1 year) | Active |
| U15 | C2864845 | TI TPS259474LRPWR | 6933, exp | TJ -40..125 °C (abs. max input range narrower below -10 °C, p.7); storage -65..150 °C; abs. lead temperature 300 °C | 260 °C; 3 | 2 (1 year) | Active |
| U16 | C5218924 | TI TLV803EA30DBZR (record has no data sheet link) | 11469, exp | TA -40..125 °C; storage -65..150 °C | 260 °C; 3 (TI general note) | 1 | Active |

## TI documents common to the TI parts

- MSL, floor life, profile (SPRABY1B): peak class 260 °C for packages under 1.6 mm (p.4, Table 3-1); "classified according to J-STD-020 and withstand three reflow cycles" (p.6); customer peak typically 235..250 °C, below the class temperature (p.6); ramp up max 3 °C/s, cool down max 6 °C/s, 25 °C to peak max 8 min (p.5). Floor life at 30 °C: MSL1 unlimited at 85 % RH, MSL2 1 year at 60 % RH (p.3, Table 2-1); tape and reel not to be baked above 40 °C (p.3).
- QFN/SON mounting (SLUA271C), cited by the DRV and RPW drawings: about 0.125 mm stencil for QFN/SON, three reflow operations tested, bake before rework.

| Document | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `datasheets/_ti-general/spraby1.pdf` | SPRABY1B, revised Nov 2026 | https://www.ti.com/lit/pdf/spraby1 | `b95844ccb38bfcd576a35e223973f9e598325ce63e5c0188b17e4a3700684f3f` |
| `datasheets/_ti-general/slua271.pdf` | SLUA271C, revised Dec 2023 | https://www.ti.com/lit/pdf/slua271 | `4693fd4df14f57f67088d881b9509a56db4a084a333caac53f81bc5c800b23ce` |
| `datasheets/_ti-general/spra953.pdf` | SPRA953D, revised Mar 2024 (thermal metrics, referenced by the data sheets) | https://www.ti.com/lit/pdf/spra953 | `8ab81b5a351132ae8ab049d984e7cc72f1eb3dd3e4d9d8e063be6fcd841080a9` |

## U1 TPD2E2U06DCKR

- Data sheet SLLSEG9C (June 2013, revised Dec 2019); orderable addendum 10-Nov-2025: Active, MSL Level-1-260C-UNLIM, NIPDAU or SN, marking 1GH.
- Pinout DCK (p.3): 1 IO1, 2 IO2, 3 GND.
- Absolute maximum (p.3): IPP 5.5 A and PPP 75 W (8/20 µs, DCK, 25 °C). The table gives **no absolute maximum I/O voltage**. ESD (p.4): HBM ±4000 V, CDM ±1500 V, IEC 61000-4-2 ±25 kV contact, ±30 kV air.
- Recommended (p.4): VIO 0..5.5 V, TA -40..125 °C. Capacitance 1.5 pF typ, 1.9 pF max; VCLAMP 9.7 V at 1 A, 12.4 V at 5 A (TLP).
- Land pattern (p.21, DCK0003A 4220745/F 11/2024): three pads 0.95 × 0.4 mm, pins 1-2 1.3 mm apart (0.65 half pitch), pad rows 2.2 mm centre to centre; mask preferably non-mask-defined, 0.07 mm max/min all round. Stencil (p.22): 0.125 mm, apertures as copper. Outline p.20; tape and reel p.15-16; layout p.11. Handling: ESD ratings p.4.

| Document | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `datasheets/TPD2E2U06DCKR/tpd2e2u06.pdf` | SLLSEG9C, Dec 2019 (same as project) | https://www.ti.com/lit/ds/symlink/tpd2e2u06.pdf | `a133b86ea3d3c3d34667339b92d3b5e98d541d10e9775d63e7cdfa153794f4ed` |

### Alternatives in SC-70-3 / SOT-323 with IO, IO, GND on pins 1, 2, 3

Found by searching part numbers in the jlcsearch community index and on LCSC product pages; **not an exhaustive search**. Stock figures are from that third-party index today, not from JLCPCB, and need confirming before use. Library class of the alternatives was not checked. None of these has been judged as a substitute.

| LCSC | Maker, part number | Stock (index) | What differs from TI TPD2E2U06DCKR |
|---|---|---|---|
| C915089 | TI TPD2E2U06QDCKRQ1 | 2000 | Closest. Automotive (AEC-Q101) version: same pinout, DCK drawing, 75 W, 5.5 A, 1.5/1.9 pF, 12.4 V at 5 A; **MSL2** (not 1), marking 11X, adds ISO 10605, AEC HBM ±10 kV / CDM ±1 kV; TJ -40..125 °C. LCSC's linked copy is the Chinese edition ZHCSD47E; English SLLSEJ9E (Oct 2022) saved. |
| C5350871 | TECH PUBLIC TPD2E2U06DCKR-TP | 38013 | VRWM 5.5 V, VBR min 6.5 V; 4.5 A, 70 W; C max 0.7 pF (0.35 pF IO-IO typ); VC 9 V max at 1 A, 14 V max at 4 A (8/20); ESD ±20 kV contact, ±25 kV air; MSL3; TJ -55..125 °C. Own land: pads 0.47 × 0.6, rows 1.9 mm apart (TI 2.2). No revision or date; sheet calls it "uni-directional" and "2-pin leadless", and gives both matte tin and NiPdAu finish. |
| C5310938 | TECH PUBLIC TPD2E2U06QDCKR-TP | 1991 | Same sheet content as C5350871, marking 11X. |
| C39832187 | ElecSuper TPD2E2U06DCKR-ES (Rev 1.4) | 256 | **VRWM 5.0 V** (TI 5.5), VBR min 6.0 V; 4 A, 60 W; 0.6/0.8 pF; VC 11 V max at 1 A, 13 V at 4 A; **ESD only ±8 kV contact, ±15 kV air**; TJ max 150 °C, TOP -40..125 °C. |
| C28646364 | TECH PUBLIC PESD5V0L2UU | 20153 | **VRWM 5 V**, VBR min 5.8 V; 4 A, 70 W; 0.7 pF max; ±20 kV; leakage 1 µA max; MSL3. |

Listed and rejected as not equivalent:

| LCSC | Part | Why |
|---|---|---|
| C464811 | TI TPD2E007DCKR (SLVS796I) | Same pinout, but ±13 V AC-coupled part, VBR 14 V, 15 pF max, ±8/±15 kV, TA -40..85 °C, MSL2. |
| C3011199 | TECH PUBLIC TPD2E007DCKR | ±13.5 V, 9 pF typ / 18 pF max. |
| C20345398 | TI ESD752DCKR (stock 418) | Same pinout, but 24 V stand-off, VBR 25.5..35.5 V, clamp about 37 V, 3 pF typ / 5 pF max, MSL3. LCSC copy is SLVSGX0B (2022); TI now serves SLVSJ54A (Dec 2025). |

TPD2E2U06DRLR and ...QDBZRQ1 are the same die in other packages (SOT-553-5, SOT-23): not same-package.

| Document | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `datasheets/TPD2E2U06DCKR/alternatives/tpd2e2u06-q1.pdf` | SLLSEJ9E, Oct 2022 | https://www.ti.com/lit/ds/symlink/tpd2e2u06-q1.pdf | `dca8b4e0bc48d8fceac96882eb49bd629c3c627ee259196ec19a42a115b1a0c6` |
| `datasheets/TPD2E2U06DCKR/alternatives/C915089.pdf` | ZHCSD47E, Oct 2022 (Chinese) | https://datasheet.lcsc.com/datasheet/pdf/b91041f7050be84f0a3a48c3df63d4c1.pdf?productCode=C915089 | `4a76ff2c1dabbc8aa1be14dbca3acebc1cba2f32dfe091be7902fae187e2fb04` |
| `datasheets/TPD2E2U06DCKR/alternatives/C5350871.pdf` | no revision, no date | https://datasheet.lcsc.com/datasheet/pdf/cc2f4c45165ce619cc338c9ef8cf8bcc.pdf?productCode=C5350871 | `89491c2fe8e8608d0634d5c59951092e47267d022bc6b02b6fe037cf5c6bec78` |
| `datasheets/TPD2E2U06DCKR/alternatives/C5310938.pdf` | no revision, no date | https://datasheet.lcsc.com/datasheet/pdf/1f31e534d99a37dbf6ff74a9f1800432.pdf?productCode=C5310938 | `2de8addd982a883d147938b33569dc30135a5bd5095dc9ac417cb962e165a45e` |
| `datasheets/TPD2E2U06DCKR/alternatives/C39832187.pdf` | Rev 1.4 | https://datasheet.lcsc.com/datasheet/pdf/1b5607764ea7a09d15cb20b4f72b948c.pdf?productCode=C39832187 | `be2facd954c1f286b3ecfe18a6b8acdba471e1aba850d8232358049e10346e1e` |
| `datasheets/TPD2E2U06DCKR/alternatives/C28646364.pdf` | no revision read | https://datasheet.lcsc.com/datasheet/pdf/ffb45127fa9d03f3fa08f967b6e797ba.pdf?productCode=C28646364 | `decdc4210d48d5e0548c237ad0f316413d63c12e7a4ca41a3ae4b77d1ceb9fd3` |
| `datasheets/TPD2E2U06DCKR/alternatives/tpd2e007.pdf` | SLVS796I, Mar 2016 | https://www.ti.com/lit/ds/symlink/tpd2e007.pdf | `4d8f9fe9889e6fba1aead7e3313a7dc67f93f2d9960b2e1fd340ef42c78d2d97` |
| `datasheets/TPD2E2U06DCKR/alternatives/C464811.pdf` | SLVS796I, Mar 2016 (older package addendum) | https://datasheet.lcsc.com/datasheet/pdf/95f0afc85b25d8be6b649d79e3b413c9.pdf?productCode=C464811 | `e91f792e05065f37063a7457a302af2263e5f67219dd08dd04664d9eb7bdd570` |
| `datasheets/TPD2E2U06DCKR/alternatives/C3011199.pdf` | dated 2021.10.3 | https://datasheet.lcsc.com/datasheet/pdf/138be5c5f88f955cea616c2eef582d05.pdf?productCode=C3011199 | `4712f4a442ba5828316de44bf75f4ffb29d41e015673a17642fff4be59c246bf` |
| `datasheets/TPD2E2U06DCKR/alternatives/esd752.pdf` | SLVSJ54A, Dec 2025 | https://www.ti.com/lit/ds/symlink/esd752.pdf | `649d0cd32050f07cfdce89769bb52f6e0a88442785cd7eac5a9fad1dbd61e39c` |
| `datasheets/TPD2E2U06DCKR/alternatives/C20345398.pdf` | SLVSGX0B, Nov 2022 | https://datasheet.lcsc.com/datasheet/pdf/c6d4eace54d2c5fa4e05eaa09fd4a1ae.pdf?productCode=C20345398 | `9027f2d577fc22ab4051510a51402ae28d0217137989b93e3e4efbe2d5e5e69e` |

## U2 TPS62932DRLR

- SLUSEA4D (June 2021, revised Aug 2022); addendum 31-Oct-2025: Active, Level-1-260C-UNLIM, finish "Call TI | Sn" / SN, marking 2932.
- Pinout DRL-8 (p.3-4): 1 RT, 2 EN, 3 VIN, 4 GND, 5 SW, 6 BST, 7 SS, 8 FB. SS needs at least 6.8 nF, do not float.
- Absolute maximum (p.5): VIN and SW -0.3..32 V (SW -3..33 V under 10 ns); EN, FB, SS, RT -0.3..6 V; BST -0.3..SW+6; BST-SW 6 V; TJ 150 °C. ESD: HBM ±2000 V, CDM ±500 V.
- Recommended (p.5): VIN 3.8..30 V; VOUT 0.8..22 V; IOUT 0..2 A; EN, FB -0.1..5.5 V; TJ -40..150 °C.
- Land (p.49, DRL0008A 4224486/G 11/2024): eight pads 0.67 × 0.3 mm, pitch 0.5, rows 1.48 mm centre to centre, mask 0.05 max/min. Stencil (p.50): 0.1 mm, apertures as copper. Outline p.48; layout p.40 (TI recommends 2 oz copper); ESD handling p.42.
- Application notes the sheet points to: SLUAAF1 (SOT583 thermal performance, output capacitance), SLVA289C (feed-forward capacitor; revised Sep 2026), SPRA953D.

| Document | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `datasheets/TPS62932DRLR/tps62932.pdf` | SLUSEA4D, Aug 2022 (same as project) | https://www.ti.com/lit/ds/symlink/tps62932.pdf | `16ec2eac43c7374eb9e7edd7df7bdb24de6862f695e1582c68716ced4820e5f6` |
| `datasheets/_ti-general/sluaaf1.pdf` | SLUAAF1, May 2021 | https://www.ti.com/lit/pdf/sluaaf1 | `22c4be44de2403f7b16a3d538f9dd093b9bf193b6d3710a02e284e13844cacee` |
| `datasheets/_ti-general/slva289.pdf` | SLVA289C, revised Sep 2026 | https://www.ti.com/lit/pdf/slva289 | `6f78a7e7f005f2b0cff6c0e547166c9689b3aa6242228f0f5a38a6042367b036` |

## U3 SGM2210-3.3XN5G/TR

- REV. B.2, October 2025 (15 pages). Marking MWDXX, tape and reel 3000 (p.2).
- Pinout SOT-23-5 fixed version (p.3): 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT.
- Absolute maximum (p.2): IN, EN -0.3..22 V; OUT -0.3..min(VIN+5.5, 22) V; TJ 150 °C; lead 260 °C for 10 s; HBM 8000 V, CDM 1000 V. θJA 166.6, θJB 30.9, θJC 55.4 °C/W.
- Recommended (p.2): VIN 2.5..20 V; EN 0..20 V; CIN effective min 1 µF; COUT effective 1.5..22 µF; TJ -40..125 °C. Reverse-current protection only up to VOUT - VIN = 5 V; above that the part is damaged (p.11).
- Land (p.13, rendered): five pads 0.69 wide × 0.99 mm long, pitch 0.95, outer pads 1.90 centre to centre, rows 2.59 mm centre to centre. Body height max 1.25 mm. **No stencil, mask, mounting, storage or reflow-profile guidance.** Tape and reel p.14; carton p.15; layout p.12; ESD caution p.2.
- Storage: maker's shelf-life page: no shelf-life limit for MSL1 products.
- Older copy: LCSC serves **REV. A.1, Dec 2021** (16 pages) behind C5151474 (the JLC record's link redirects to it). Against B.2 it gives θJA 170, θJB 38, θJC 52 °C/W and lacks the 3.0 V and 3.6 V variants. B.2's history also records changes to absolute maximum ratings (A.4), electrical characteristics (A.2), typical curves (B, B.1) and the adjustable output range (B.2). The project cites B.2, which is current.

| Document | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `datasheets/SGM2210-3.3XN5G_TR/SGM2210.pdf` | REV. B.2, Oct 2025 (same as project, there named SGM2210-B2.pdf) | https://www.sg-micro.com/rect/assets/6bb1abb1-c17e-4934-9e77-2645d4f07767/SGM2210.pdf | `a39798955b531ff73c1ccd495f4aefe4a91a5c11463a01f5f5364da9d9fd83ea` |
| `datasheets/SGM2210-3.3XN5G_TR/lcsc_C5151474.pdf` | REV. A.1, Dec 2021 (superseded) | https://datasheet.lcsc.com/datasheet/pdf/d589a34f01b8bb9352bea60f52593223.pdf?productCode=C5151474 | `19a20c9c3a55298c6f7091c0e1a632380e90a426f04fd7f6018eba003a962c44` |
| `datasheets/SGM2210-3.3XN5G_TR/SGM2210.html` | product page as served 2026-12-23 (status, MSL) | https://www.sg-micro.com/product/SGM2210 | `2100209c7a3a7bfd31e8c20d6f7bd9bb947bc509c361af8a8f5a63e9738f182a` |
| `datasheets/SGM2210-3.3XN5G_TR/product-shelf-life.html` | page as served 2026-12-23 | https://www.sg-micro.com/reliability/product-shelf-life | `f722f5f7f45de1fdf50286a06064c409bebe3aeafad95c8a8b2b095383e80d12` |

## U13, U14 TPS25200DRVR

- SLVSCJ0F (March 2014, revised July 2025); addendum 31-Oct-2025: Active, Level-2-260C-1 YEAR, NIPDAU, marking SKB. Rev F against E: 2.5 A continuous changed to 2.6 A, wording and package table.
- Pinout DRV-6 (p.3): 1 OUT, 2 ILIM, 3 FAULT, 4 EN, 5 GND, 6 IN; thermal pad to GND externally.
- Absolute maximum (p.3): IN -0.3..20 V; OUT, EN, ILIM, FAULT -0.3..7 V; IN-OUT -7..20 V; FAULT sink 25 mA. ESD: HBM ±2000 V, CDM ±500 V.
- Recommended (p.4): VIN 2.5..6.5 V; VEN 0..6.5 V; IOUT max 2.6 A; FAULT 0..10 mA; RILIM 33..1100 kΩ; TJ -40..125 °C.
- Land (p.29, DRV0006A 4222173/D **09/2026**): six pads 0.45 × 0.3 mm, pitch 0.65, columns 1.95 mm centre to centre, thermal pad 1 × 1.6 mm, optional 0.2 mm vias, mask 0.07 max/min. Stencil (p.30): 0.125 mm, thermal pad two apertures 1.0 × 0.7 mm at ±0.45, 88 % coverage. Outline p.28; layout p.21; ESD handling p.22; tape p.25-26. Mounting: SLUA271C.

| Document | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `datasheets/TPS25200DRVR/tps25200.pdf` | SLVSCJ0F, July 2025 (same as project) | https://www.ti.com/lit/ds/symlink/tps25200.pdf | `a73f82cc605addc515814fa83c1e629c2d7478a2d8cfd738c52d6d4810e6dd03` |

## U15 TPS259474LRPWR

- SLVSFC9C (Oct 2020, revised May 2026); addendum 7-Oct-2025: Active, Level-2-260C-1 YEAR, SN, marking 2ACH. Rev C against B: added input slew-rate absolute maximums (100 V/µs rising, 10 V/µs falling) and renumbering (p.65).
- Pinout RPW-10 (p.5-6): 1 EN/UVLO, 2 OVLO, 3 PG, 4 PGTH, 5 IN, 6 OUT, 7 DVDT, 8 GND, 9 ILM, 10 ITIMER.
- Absolute maximum (p.7): IN max(-15, VOUT-21)..28 V (-40..125 °C); OUT -0.3..min(28, VIN+21); EN/UVLO, OVLO, PGTH, PG -0.3..6.5 V; lead 300 °C. ESD: HBM ±2000 V, CDM ±500 V.
- Recommended (p.8): VIN 2.7..23 V; OVLO 0.5..1.5 V; PGTH, PG up to 5 V (note 4); ITIMER capacitor 4 V; RILM 549..6650 Ω; continuous 5.5 A; TJ -40..125 °C. EN above 5 V supply or reverse-polarity exposure: pull-up of at least 350 kΩ (note 2).
- Land (p.73, RPW0010A 4225183/A 08/2019): irregular HotRod pattern, pads 1/4/7/10 L-shaped, IN/OUT bars; read the figure for dimensions; mask 0.05 max/min, NSMD preferred. Stencil (p.74): 0.100 mm; pads 1, 4, 7, 10 at 93 %, pads 5, 6 at 82 %. Outline p.72; layout p.62 onward; ESD p.65; tape p.70-71. Mounting: SLUA271C.

| Document | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `datasheets/TPS259474LRPWR/tps25947.pdf` | SLVSFC9C, May 2026 (same as project) | https://www.ti.com/lit/ds/symlink/tps25947.pdf | `8f96de389903091650d4f462dcfad3210071c3ae7093623a7978f34baf8a65b4` |

## U16 TLV803EA30DBZR

- SLVSES2J (Aug 2018, revised May 2021); addendum 23-Jan-2026: Active, Level-1-260C-UNLIM, NIPDAU or SN, marking 330A.
- Decode (p.3, Table 12-1): open drain active low, A = 200 ms delay, 30 = 3.08 V threshold, no R/V suffix = standard DBZ pinout.
- Pinout DBZ (p.4-5): 1 GND, 2 RESET, 3 VDD. (R and V suffix parts differ.)
- Absolute maximum (p.6): VDD -0.3..6.5 V; RESET -0.3..6.5 V; output current ±20 mA. ESD: HBM ±2000 V, CDM ±500 V.
- Recommended (p.6): VDD 1.7..6 V; RESET 0..6 V, 0..±5 mA; TJ -40..125 °C. Pull-up required (p.24).
- Land (p.43, DBZ0003A 4214838/F 08/2024): three pads 1.3 × 0.6 mm, the two-pad side 1.9 mm apart (2 × 0.95), rows 2.1 mm centre to centre. Stencil (p.44): 0.125 mm, apertures as copper. Outline p.42; layout p.24; ESD handling p.27.

| Document | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `datasheets/TLV803EA30DBZR/tlv803e.pdf` | SLVSES2J, May 2021 (same as project) | https://www.ti.com/lit/ds/symlink/tlv803e.pdf | `63952e401ebc990645372b4c55ca3a5235da84aa004d68fd91d1d9c42bf96a18` |

## Gaps and refusals

- SG Micro publishes (as found) no reflow profile, pass count, stencil or handling note for SGM2210.
- A distributor-hosted change notice naming SGM2210 (https://www.farnell.com/datasheets/3963934.pdf; a search summary says top metal 1.5 µm to 3 µm) could not be fetched: connection reset. Not read; no maker copy was looked for beyond the product page.
- wmsc.lcsc.com links answered with an HTML redirect; the file was taken from datasheet.lcsc.com. LCSC copies for the TI main parts were not downloaded (maker files used).
- TI publishes no part-specific soldering document for DRL, DCK or DBZ; the drawings in the data sheets and SPRABY1B are the sources.
