# Sources, group power

Fetched 2026-12-24. Stock and class come from `evidence/jlc-stock-2026-12-24.json` (JLCPCB not queried again); "exp" = extended. The maker part number in the JLC record matches the given one for all six LCSC numbers. Paths are relative to RUN. All page numbers are PDF page numbers.

| Ref | LCSC | Maker part number | Stock, class | Temperature | Max reflow, passes | MSL | Lifecycle |
|---|---|---|---|---|---|---|---|
| U1 | C915089 | TI TPD2E2U06QDCKRQ1 | 1791, exp | TA -40..125 °C; TJ max 125 °C; storage -65..150 °C | 260 °C; 3 (TI general note) | 2 (1 year) | Active |
| U2 | C3032935 | TI TPS62932DRLR | 10451, exp | TJ -40..150 °C; storage -65..150 °C | 260 °C; 3 (TI general note) | 1 | Active |
| U3 | C5151474 | SGMICRO SGM2210-3.3XN5G/TR | 5264, exp | TJ -40..125 °C (150 °C abs.); storage -65..150 °C | 260 °C (profile in maker's MSD note); **pass count not published** | 1 (product page) | Active (product page) |
| U13, U14 | C128401 | TI TPS25200DRVR | 9981, exp | TJ -40..125 °C; storage -65..150 °C | 260 °C; 3 (TI general note) | 2 (1 year) | Active |
| U15 | C2864845 | TI TPS259474LRPWR | 6707, exp | TJ -40..125 °C (input abs. max depends on -10 °C, p.7); storage -65..150 °C; lead 300 °C | 260 °C; 3 (TI general note) | 2 (1 year) | Active |
| U16 | C5218924 | TI TLV803EA30DBZR (JLC record has no data sheet link) | 11349, exp | TA -40..125 °C; storage -65..150 °C | 260 °C; 3 (TI general note) | 1 | Active |

MSL and peak temperature of the TI parts: package option addendum of each data sheet. Passes: SPRABY1B p.6.

## Revision check

- Downloaded again today from the source and byte-identical (SHA-256) to the cached copy and to `docs/research/rev-2.0-sources.csv`, so **still current**: `tpd2e2u06-q1.pdf` (SLLSEJ9E), `tps62932.pdf`, `tps25200.pdf`, `tps25947.pdf`, `tlv803e.pdf`, `SGM2210.pdf` (B.2), SPRABY1B, SLUA271C, SPRA953D, SLUAAF1, SLVA289C. LCSC copies for C915089 (Chinese) and C5151474 (A.1) are also unchanged.
- **No newer data sheet found; the project cites no older revision than the one found.** No "could not be checked" among cached documents.
- SGM2210 product page: same content as 2026-12-23, only the order of streamed blocks differs.
- **New, not in the cache or `rev-2.0-sources.csv`:** SG Micro "Moisture Sensitive Devices Technical Note V2" (PDF created 2026-05-27) and "Products Shelf-life and Shipping Policies" (2024-07-15). The first closes most of the 2026-12-23 gap "no reflow profile for SGM2210".
- TI product pages (saved) show no errata document; neither does any data sheet. SGMICRO's product page lists only the data sheet.

## Documents for all TI parts (`datasheets/_ti-general/`)

| File | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `spraby1.pdf` | SPRABY1B, Nov 2026 | https://www.ti.com/lit/pdf/spraby1 | `b95844ccb38bfcd576a35e223973f9e598325ce63e5c0188b17e4a3700684f3f` |
| `slua271.pdf` | SLUA271C, Dec 2023 | https://www.ti.com/lit/pdf/slua271 | `4693fd4df14f57f67088d881b9509a56db4a084a333caac53f81bc5c800b23ce` |
| `spra953.pdf` | SPRA953D, Mar 2024 | https://www.ti.com/lit/pdf/spra953 | `8ab81b5a351132ae8ab049d984e7cc72f1eb3dd3e4d9d8e063be6fcd841080a9` |
| `sluaaf1.pdf` | SLUAAF1, May 2021 | https://www.ti.com/lit/pdf/sluaaf1 | `22c4be44de2403f7b16a3d538f9dd093b9bf193b6d3710a02e284e13844cacee` |
| `slva289.pdf` | SLVA289C, Sep 2026 | https://www.ti.com/lit/pdf/slva289 | `6f78a7e7f005f2b0cff6c0e547166c9689b3aa6242228f0f5a38a6042367b036` |

Soldering figures: peak class 260 °C for packages under 1.6 mm (SPRABY1B p.4); ramp up max 3 °C/s, cool down max 6 °C/s, 25 °C to peak max 8 min (p.5); customer peak typically 235..250 °C, three reflow cycles (p.6). Floor life at 30 °C: MSL1 unlimited, MSL2 1 year at 60 % RH; tape and reel not baked above 40 °C (p.3). SON/QFN: 0.125 mm stencil guide (SLUA271C p.10-11), tested for three reflows (p.13); U15's own drawing asks for 0.100 mm.

## U1 TPD2E2U06QDCKRQ1 (`datasheets/TPD2E2U06QDCKRQ1/`)

New folder. This data sheet also covers a DBZ (SOT-23) version; only the **DCK** pages apply to this part.

- Pinout p.3 (DCK, Fig. 5-2): 1 IO1, 2 IO2, 3 GND.
- Absolute maximum p.4: IPP 5.5 A, PPP 75 W (8/20 µs, 25 °C), TJ -40..125 °C, storage -65..150 °C. **No absolute maximum I/O voltage given.**
- ESD p.4: AEC HBM ±10 kV, CDM ±1 kV; IEC 61000-4-2 ±25 kV contact, ±30 kV air; ISO 10605 ±20 / ±25 kV.
- Recommended p.4: VIO 0..5.5 V, TA -40..125 °C. Electrical p.5: VBR 6.5..8.5 V at 1 mA; leakage 10 nA max at 2.5 V; CL 1.5 typ, 1.9 pF max; clamp 9.7 V at 1 A, 12.4 V at 5 A (TLP). θJA (DCK) 308.3 °C/W.
- Land p.19 (DCK0003A 4220745/F 11/2024): pads 0.95 × 0.4 mm, pins 1-2 1.3 mm apart, rows 2.2 mm centre to centre; mask preferably non-mask-defined, 0.07 mm. Stencil p.20: 0.125 mm, apertures as copper. Outline p.18. (p.21-23 are the DBZ drawings.)
- Mounting/layout p.12 (close to the connector; example drawn for DBZ). Handling p.13 (ESD caution). Addendum p.14: Active, Level-2-260C-1 YEAR, finish NIPDAU or SN, marking 11X. Tape and reel p.16-17 (DCK: pin 1 quadrant Q3).

| File | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `tpd2e2u06-q1.pdf` | SLLSEJ9E, Oct 2022 (same as project) | https://www.ti.com/lit/ds/symlink/tpd2e2u06-q1.pdf | `dca8b4e0bc48d8fceac96882eb49bd629c3c627ee259196ec19a42a115b1a0c6` |
| `lcsc_C915089_ZHCSD47E.pdf` | ZHCSD47E (Chinese) | https://datasheet.lcsc.com/datasheet/pdf/b91041f7050be84f0a3a48c3df63d4c1.pdf?productCode=C915089 | `4a76ff2c1dabbc8aa1be14dbca3acebc1cba2f32dfe091be7902fae187e2fb04` |
| `MPDS295G.pdf` | package drawing DCK0003A, 4220745/F (same as data sheet) | https://www.ti.com/lit/pdf/MPDS295G | `d9e3f91de84d0c56d76d5ee8adf63c01771b31dffa468159c3111464b8547d97` |
| `slva680.pdf` | SLVA680A, Apr 2022 (ESD layout guide) | https://www.ti.com/lit/pdf/slva680 | `414236c18903e2489c6564c36718ed3743be9c595f4543098f167259b5ba8635` |
| `slla305.pdf` | SLLA305A, Sep 2023 (reading an ESD data sheet) | https://www.ti.com/lit/pdf/slla305 | `5a39afbf0c2257695cf829e8a43f5013b7da170b1a884b338c1c7b4e57c6713d` |
| `slvubg5.pdf` | SLVUBG5A, Sep 2021 (generic ESD EVM) | https://www.ti.com/lit/pdf/slvubg5 | `8f8f3c402181c217f9ec5d5e64834a9de89a316324aba26c674ee5b00426272a` |
| `product-page.html` | as served today | https://www.ti.com/product/TPD2E2U06-Q1 | `c5aaea18db7ffa1e774a5bfc40898c3ea0890948f13a6cdfd5c028d335dbb0d2` |

The data sheet names "TPD4E02B04EVM user's guide" (p.13); that document was not fetched (another device).

## U2 TPS62932DRLR (`datasheets/TPS62932DRLR/`)

- Pinout p.3-4 (DRL, SOT-583): 1 RT, 2 EN, 3 VIN, 4 GND, 5 SW, 6 BST, 7 SS, 8 FB. SS needs at least 6.8 nF, do not float; EN may float (enables).
- Absolute maximum p.5: VIN -0.3..32 V; SW -0.3..32 V (-3..33 V under 10 ns); EN, FB, SS, RT -0.3..6 V; BST -0.3..SW+6; BST-SW 6 V; TJ -40..150 °C; storage -65..150 °C. ESD: HBM ±2000 V, CDM ±500 V.
- Recommended p.5: VIN 3.8..30 V; VOUT 0.8..22 V; IOUT 0..2 A; EN, FB -0.1..5.5 V; TJ -40..150 °C.
- Land p.49 (DRL0008A 4224486/G 11/2024): eight pads 0.67 × 0.3 mm, pitch 0.5, rows 1.48 mm, mask 0.05 mm. Stencil p.50: 0.1 mm, apertures as copper. Outline p.48.
- Layout p.40-41. Handling p.42 (ESD). Addendum p.44: Active, Level-1-260C-UNLIM, finish SN ("Call TI | Sn"), marking 2932. Tape and reel p.46.

| File | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `tps62932.pdf` | SLUSEA4D, Aug 2022 (same as project) | https://www.ti.com/lit/ds/symlink/tps62932.pdf | `16ec2eac43c7374eb9e7edd7df7bdb24de6862f695e1582c68716ced4820e5f6` |
| `MPCS002F.pdf` | package drawing DRL0008A, 4224486/G (same) | https://www.ti.com/lit/pdf/MPCS002F | `8b62676218efcd9fce30eca1a4723c147ddf02f92446446cdd665290d28e1c8d` |
| `slvuby1.pdf` | SLVUBY1, Aug 2022 (TPS62932EVM) | https://www.ti.com/lit/pdf/slvuby1 | `eea2ad88d9f11335d2336d9fe8cd9a66234aebbb4cff20f8641a5e5579c09c44` |
| `sluuch1.pdf` | SLUUCH1, Jun 2021 (TPS62933EVM) | https://www.ti.com/lit/pdf/sluuch1 | `8bc0a96df9af7f5eda9a33be74ba668a6ebde5c3a8847ba5dbdef577c1364b7b` |
| `snva489.pdf` | SNVA489C, Apr 2013 (conducted EMI) | https://www.ti.com/lit/pdf/snva489 | `a39470d417815f074d8b0367eb6eeac18348c3c2bc1513ac08491c9e94d2a6bc` |
| `product-page.html` | as served today | https://www.ti.com/product/TPS62932 | `3cdda2bd8c69ae9a375fb5a428a64393c8343cb941d7bb5fc55aa49f95a03ad3` |

## U3 SGM2210-3.3XN5G/TR (`datasheets/SGM2210-3.3XN5G_TR/`)

- Data sheet B.2: ordering/marking p.2 (MWDXX, reel 3000); pinout p.3 (SOT-23-5): 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT.
- Absolute maximum p.2: IN, EN -0.3..22 V; OUT -0.3..min(VIN+5.5, 22) V; TJ 150 °C; storage -65..150 °C; lead 260 °C 10 s; HBM 8000 V, CDM 1000 V. θJA 166.6 °C/W.
- Recommended p.2: VIN 2.5..20 V; EN 0..20 V; CIN effective min 1 µF; COUT effective 1.5..22 µF; TJ -40..125 °C. p.3 recommends 2.2 µF or larger at IN.
- Land p.13: pads 0.69 × 0.99 mm, pitch 0.95, outer pads 1.90, rows 2.59 mm centre to centre; body height max 1.25 mm. Tape and reel p.14 (pin 1 quadrant Q3). Layout p.12. ESD caution p.2. **No stencil or solder mask data.**
- MSD note V2: dry packing Table 1 (p.1), floor life Table 2 (p.2; MSL1 unlimited at 30 °C/85 % RH), baking Tables 3-4 (p.2-3); reflow profile Table 5 and Fig. 1 (p.3-4): preheat 150..200 °C for 60..120 s, ramp up max 3 °C/s, above 217 °C 60..150 s, 30 s within 5 °C of Tc, ramp down max 6 °C/s, 25 °C to peak max 8 min; Tc 260 °C for packages under 1.6 mm (Table 6, p.4); wave p.4-5; hand soldering p.6: tip 360 ±10 °C, 4 s per pin, at most 2 cycles per terminal; unknown exposure: bake 125 °C 48 h. **The note gives no number of reflow passes.**
- Shelf-life policy (page and PDF): no shelf-life limit for MSL1.

| File | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `SGM2210.pdf` | REV. B.2, Oct 2025 (same as project) | https://www.sg-micro.com/rect/assets/6bb1abb1-c17e-4934-9e77-2645d4f07767/SGM2210.pdf | `a39798955b531ff73c1ccd495f4aefe4a91a5c11463a01f5f5364da9d9fd83ea` |
| `lcsc_C5151474.pdf` | REV. A.1, Dec 2021 (superseded) | https://datasheet.lcsc.com/datasheet/pdf/d589a34f01b8bb9352bea60f52593223.pdf?productCode=C5151474 | `19a20c9c3a55298c6f7091c0e1a632380e90a426f04fd7f6018eba003a962c44` |
| `SGMICRO_MSD_Technical_Note_V2.pdf` | V2 (file name), PDF dated 2026-05-27 | https://www.sg-micro.com/rect/assets/249539a7-7462-4e6b-9f29-509ba9cf1b2a | `b1a5eb6ad22ba644be56ba112b413424808bc717142fea62cecad37979d05b61` |
| `SGMICRO_shelf-life_shipping_policy_20240715.pdf` | 2024-07-15 | https://www.sg-micro.com/rect/assets/eadd43e1-fcc1-46d2-a0c8-f086146a7c44 | `04f8256379c79fd39f99b7c7c001e74cac2de35048cd3b01245574b400026155` |
| `SGM2210_product-page_today.html` | as served today | https://www.sg-micro.com/product/SGM2210 | `922e1670bc49e2b106198f94482a684f1bfac5faf95349f4a212d2f65dfefd4c` |
| `SGM2210.html` | copy of 2026-12-23 | same URL | `2100209c7a3a7bfd31e8c20d6f7bd9bb947bc509c361af8a8f5a63e9738f182a` |
| `product-shelf-life.html`, `product-shelf-life_today.html` | unchanged since 2026-12-23 | https://www.sg-micro.com/reliability/product-shelf-life | `f722f5f7f45de1fdf50286a06064c409bebe3aeafad95c8a8b2b095383e80d12` |
| `faq_moisture-sensitive-devices.html` | page dated 2024-02-05 | https://www.sg-micro.com/faq-detail/moisture-sensitive-devices | `1b5479be29f480d1a444c7446e800e2f2d91511c3036afcf7cbdab9e8c150fe3` |

## U13, U14 TPS25200DRVR (`datasheets/TPS25200DRVR/`)

- Pinout p.3 (DRV, WSON-6): 1 OUT, 2 ILIM, 3 FAULT, 4 EN, 5 GND, 6 IN; PowerPAD to GND externally; EN must not float.
- Absolute maximum p.3: IN -0.3..20 V; OUT, EN, ILIM, FAULT -0.3..7 V; IN-OUT -7..20 V; FAULT sink 25 mA; storage -65..150 °C. ESD: HBM ±2000 V, CDM ±500 V.
- Recommended p.4: VIN 2.5..6.5 V; EN 0..6.5 V; IOUT max 2.6 A; FAULT sink 0..10 mA; RILIM 33..1100 kΩ; TJ -40..125 °C.
- Land p.29 (DRV0006A 4222173/D, dated 09/2026): six pads 0.45 × 0.3 mm, pitch 0.65, columns 1.95 mm, thermal pad 1 × 1.6 mm, optional 0.2 mm vias, mask 0.07 mm. Stencil p.30: 0.125 mm, two thermal apertures 1.0 × 0.7 mm at ±0.45, 88 % coverage. Outline p.28.
- Layout p.21. Handling p.22 (ESD). Addendum p.23: Active, Level-2-260C-1 YEAR, NIPDAU, marking SKB. Tape and reel p.25 (pin 1 quadrant Q2).

| File | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `tps25200.pdf` | SLVSCJ0F, July 2025 (same as project) | https://www.ti.com/lit/ds/symlink/tps25200.pdf | `a73f82cc605addc515814fa83c1e629c2d7478a2d8cfd738c52d6d4810e6dd03` |
| `slvua53.pdf` | SLVUA53A, Apr 2014 (EVM) | https://www.ti.com/lit/pdf/slvua53 | `b6167d6487bf08753e2db58208de7752239c6f12f2571e89fbb6805df53666a6` |
| `MPDS216E.pdf` | generic DRV6 family view 4206925/F (not the land pattern) | https://www.ti.com/lit/pdf/MPDS216E | `377e16cce1aee01394d6ba4cb53c68585f0ba998aaf028604e4c5b9155cb6805` |
| `product-page.html` | as served today | https://www.ti.com/product/TPS25200 | `2ee0a95178e8df9d15e12931ac1d88937b4ae972c403ccc5fb65be6183ebbeae` |

## U15 TPS259474LRPWR (`datasheets/TPS259474LRPWR/`)

- Pinout p.5-6 (RPW, VQFN-HR-10): 1 EN/UVLO, 2 OVLO, 3 PG, 4 PGTH, 5 IN, 6 OUT, 7 DVDT, 8 GND, 9 ILM, 10 ITIMER.
- Absolute maximum p.7: IN max(-15, VOUT-21)..28 V (-40..125 °C), max(-15, VOUT-22)..28 V (-10..125 °C); slew 100 V/µs rise, 10 V/µs fall; OUT -0.3..min(28, VIN+21); EN/UVLO, OVLO, PGTH, PG -0.3..6.5 V; lead 300 °C; storage -65..150 °C. ESD: HBM ±2000 V, CDM ±500 V.
- Recommended p.8: VIN 2.7..23 V; OUT max min(23, VIN+20); OVLO 0.5..1.5 V; PGTH, PG up to 5 V; EN 5 V (note 2: above 5 V supply or reverse-polarity exposure use a pull-up of at least 350 kΩ); ITIMER capacitor 4 V; RILM 549..6650 Ω; 5.5 A; TJ -40..125 °C.
- Land p.73 (RPW0010A 4225183/A 08/2019): irregular pattern, overall 2.4 mm in the long direction, pads 1/4/7/10 L-shaped, IN/OUT bars 0.3 mm wide; mask 0.05 mm, non-mask-defined preferred. Stencil p.74: 0.100 mm; pads 1, 4, 7, 10 93 %, pads 5, 6 82 %. Outline p.72.
- Layout p.62-64. Handling p.65 (ESD). Addendum p.68: Active, Level-2-260C-1 YEAR, SN, marking 2ACH. Tape and reel p.70.

| File | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `tps25947.pdf` | SLVSFC9C, May 2026 (same as project) | https://www.ti.com/lit/ds/symlink/tps25947.pdf | `8f96de389903091650d4f462dcfad3210071c3ae7093623a7978f34baf8a65b4` |
| `MPQF568.pdf` | package drawing RPW0010A, 4225183/A (same) | https://www.ti.com/lit/pdf/MPQF568 | `3382cb173f3fe10e2c8313fd1784c501123de48e17760b7d5e83571a9a4b7a4e` |
| `slvuc01.pdf` | SLVUC01, Sep 2020 (EVM) | https://www.ti.com/lit/pdf/slvuc01 | `9b23d531a91db1370bab9fd02568d9ae6be5d2c64c93f1c9141b7ebb930e07e0` |
| `slvaey2.pdf` | SLVAEY2A, Oct 2020 (fast role swap) | https://www.ti.com/lit/pdf/slvaey2 | `48a58c75bfd5e9c5d813433704c1d4bd5cc2cc8fe6bdae19207a9d8f41a220fb` |
| `slvaez3.pdf` | SLVAEZ3, Nov 2020 (smart meters) | https://www.ti.com/lit/pdf/slvaez3 | `2322e2ccedee34a741c7234f268f304426f75c8f37d7c676ecb5b6a5128b4d9c` |
| `slvaff0.pdf` | SLVAFF0, Sep 2022 (safe operating area) | https://www.ti.com/lit/pdf/slvaff0 | `bdd8507b2fda44f39ceb61e59a5acace473f09665d63e91f3a02057d13df0594` |
| `product-page.html` | as served today | https://www.ti.com/product/TPS25947 | `3ba0d9241aa1832677863fee54556eabd517bae7e64724a657e1eafbf060e310` |

## U16 TLV803EA30DBZR (`datasheets/TLV803EA30DBZR/`)

- Part number decode p.26 (Table 12-1): open drain active low, A = 200 ms delay, 30 = 3.08 V, no R/V = standard DBZ pinout.
- Pinout p.4-5 (DBZ): 1 GND, 2 RESET, 3 VDD (R and V versions differ).
- Absolute maximum p.6: VDD -0.3..6.5 V; RESET -0.3..6.5 V; ±20 mA; TA -40..125 °C; storage -65..150 °C. ESD: HBM ±2000 V, CDM ±500 V.
- Recommended p.6: VDD 1.7..6 V; RESET 0..6 V, 0..±5 mA; TJ -40..125 °C.
- Land p.43 (DBZ0003A 4214838/F 08/2024): three pads 1.3 × 0.6 mm, two-pad side 2 × 0.95 = 1.9 mm, rows 2.1 mm, mask 0.07 mm. Stencil p.44: 0.125 mm, apertures as copper. Outline p.42.
- Layout p.24-25. Handling p.27 (ESD). Addendum p.29: Active, Level-1-260C-UNLIM, NIPDAU or SN, marking 330A. Tape and reel p.33 onward (several tape versions listed, all pin 1 quadrant Q3).

| File | Revision, date | URL | SHA-256 |
|---|---|---|---|
| `tlv803e.pdf` | SLVSES2J, May 2021 (same as project) | https://www.ti.com/lit/ds/symlink/tlv803e.pdf | `63952e401ebc990645372b4c55ca3a5235da84aa004d68fd91d1d9c42bf96a18` |
| `MPDS108G.pdf` | package drawing DBZ0003A, 4214838/F (same) | https://www.ti.com/lit/pdf/MPDS108G | `2d44d210a30fe8906c2647ba6855e679e804aa1cda74f829f4e2e129cb242149` |
| `snvu676.pdf` | SNVU676, Jun 2019 (TLV803EA29EVM) | https://www.ti.com/lit/pdf/snvu676 | `c1047e4669af83d20c8a571b3773292ccdd24a71a252976ef0b1675f918e241a` |
| `product-page.html` | as served today | https://www.ti.com/product/TLV803E | `556bc5e384a2096b0e73a76461192dcd700389533515291628df2a8982c2467e` |

The data sheet's "Voltage Supervisors FAQ" (p.27) has no document number in it and was not fetched.

## Rejected options, gaps and refusals

- U3: LCSC's linked data sheet (A.1) is superseded by B.2: A.1 gives θJA 170, θJB 38, θJC 52 °C/W and has no 3.0 V and 3.6 V variants (comparison recorded 2026-12-23; both files unchanged).
- U3: no reflow pass count, stencil or mask data published.
- Refusal: the distributor-hosted change notice https://www.farnell.com/datasheets/3963934.pdf (search summary of 2026-12-23 ties it to SGM2210) reset the connection again today. Not read; no maker copy found (SG Micro's change-notification page offers no files).
- Not fetched: TI simulation models, design calculators and reference designs (zip or tools, not soldering or usage instructions); TI application notes listed on product pages but not named by the data sheet, except SLVAFF0.
- The TI product pages load parts by script; the document list was read from the served HTML and may be incomplete.
