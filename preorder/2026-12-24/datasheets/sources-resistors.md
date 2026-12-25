# Primary sources: resistors (ClimaSense rev 2.0 pre-order, gathered 2026-12-24)

All 23 maker part numbers equal `componentModelEn` of the JLCPCB record behind the LCSC number (`evidence/jlc-stock-2026-12-24.json`; class and stock below from that file). All cached documents were re-checked at their source today: **no newer revision of any of them**.

## Corrections and new findings against the 2026-12-23 list

- **MSL, UNI-ROYAL and RESI: not stated.** The earlier list gave "MSL 2" for both. UNI-ROYAL V.11 p.8 says "Allowed Re-flow times : 2 times" and RESI V9 p.6 "Cycles: limited to 2": both are pass limits. Text search of both (RESI in Chinese and English) finds no MSL or moisture-sensitivity statement.
- **RESI has storage requirements** (earlier list: "no handling or storage text"). Only the Chinese V9, PDF p.7 (printed 6/13), section 存储要求: 22–28 °C; 45–70 %RH; no direct sunlight; clean, dry, free of HCl, sulphuric and H2S-type gases; keep in the tape until use; store no longer than 12 months, best used within 6 months. The English V9 and LCSC's V8 do not have this section. The V9 revision log (p.13) names only the added size 0201.
- **Yageo footprint drawing is also the paste pattern:** mounting V.10 p.4 Fig. 4 labels the lands "solder land / solder paste pattern". No separate stencil thickness or aperture is given.
- **R51 R52 R53** are new on the 330 Ω line (same part as R9).

## Lines

Pinout: all parts are two-terminal, non-polar; no pinout drawing exists or is needed. "RCWV" = min(√(P·R), Umax), computed from the makers' formula. No maker gives lifecycle state.

| Ref | LCSC | Maker part number | Value, tolerance, TCR | P at 70 °C / Umax / RCWV | JLC class / stock | Operating temp. | Reflow peak, passes | MSL | Lifecycle |
|---|---|---|---|---|---|---|---|---|---|
| R1 R2 | C25905 | 0402WGF5101TCE | 5.1 kΩ ±1 % ±100 ppm | 62.5 mW / 50 V / 17.9 V | basic / 8,544,996 | −55…+155 °C | 260 °C (10 s), 2 passes | not stated | not stated |
| R3 | C478872 | PTFR0402B470RP9 | 470 Ω ±0.1 % ±25 ppm | 60 mW / 75 V / 5.31 V | extended / 46,061 | −55…+155 °C | 240–250 °C (10 s), 2 passes | not stated | not stated |
| R4 | C2693064 | PTFR0402B150RP9 | 150 Ω ±0.1 % ±25 ppm | 60 mW / 75 V / 3 V | extended / 4,215 | −55…+155 °C | 240–250 °C (10 s), 2 passes | not stated | not stated |
| R6 R7 R8 R37 | C25744 | 0402WGF1002TCE | 10 kΩ ±1 % ±100 ppm | 62.5 mW / 50 V / 25 V | basic / 37,256,989 | −55…+155 °C | 260 °C (10 s), 2 passes | not stated | not stated |
| R9 R51 R52 R53 | C25104 | 0402WGF3300TCE | 330 Ω ±1 % ±100 ppm | 62.5 mW / 50 V / 4.54 V | basic / 2,043,843 | −55…+155 °C | 260 °C (10 s), 2 passes | not stated | not stated |
| R10 R11 R29 R30 R43 R47 | C25076 | 0402WGF1000TCE | 100 Ω ±1 % ±100 ppm | 62.5 mW / 50 V / 2.5 V | basic / 7,778,000 | −55…+155 °C | 260 °C (10 s), 2 passes | not stated | not stated |
| R12 R13 | C25879 | 0402WGF2201TCE | 2.2 kΩ ±1 % ±100 ppm | 62.5 mW / 50 V / 11.7 V | basic / 4,797,698 | −55…+155 °C | 260 °C (10 s), 2 passes | not stated | not stated |
| R14 | C25121 | 0402WGF470KTCE | 4.7 Ω (470×10⁻²) ±1 % ±200 ppm | 62.5 mW / 50 V / 0.542 V | extended / 150,278 | −55…+155 °C | 260 °C (10 s), 2 passes | not stated | not stated |
| R15 R20 R21 R25 R26 R27 | C25741 | 0402WGF1003TCE | 100 kΩ ±1 % ±100 ppm | 62.5 mW / 50 V / 50 V | basic / 14,808,205 | −55…+155 °C | 260 °C (10 s), 2 passes | not stated | not stated |
| R18 | C105578 | RC0603FR-071ML | 1 MΩ ±1 % ±100 ppm | 100 mW / 75 V / 75 V | extended / 2,998,473 | −55…+155 °C | 245 typ., 260 limit; 3 passes | 1 | not stated |
| R19 | C2078808 | CRCW08052R20FKEAHP | 2.2 Ω ±1 % ±100 ppm | 500 mW / 150 V / 1.05 V | extended / 12,586 | −55…+155 °C | 230–260 °C (10–40 s), passes not stated | not stated | not stated |
| R22 | C25900 | 0402WGF4701TCE | 4.7 kΩ ±1 % ±100 ppm | 62.5 mW / 50 V / 17.1 V | basic / 13,581,239 | −55…+155 °C | 260 °C (10 s), 2 passes | not stated | not stated |
| R28 R32 | C25778 | 0402WGF3303TCE | 330 kΩ ±1 % ±100 ppm | 62.5 mW / 50 V / 50 V | extended / 501,706 | −55…+155 °C | 260 °C (10 s), 2 passes | not stated | not stated |
| R33 | C26083 | 0402WGF1004TCE | 1 MΩ ±1 % ±100 ppm | 62.5 mW / 50 V / 50 V | basic / 3,584,939 | −55…+155 °C | 260 °C (10 s), 2 passes | not stated | not stated |
| R34 R44 | C852585 | RT0402BRD07196KL | 196 kΩ ±0.1 % ±25 ppm | 62.5 mW / 50 V / 50 V | extended / 13,618 | −55…+155 °C | 245 typ., 260 limit; 3 passes | 1 | not stated |
| R35 | C852538 | RT0402BRD07150KL | 150 kΩ ±0.1 % ±25 ppm | 62.5 mW / 50 V / 50 V | extended / 58,387 | −55…+155 °C | 245 typ., 260 limit; 3 passes | 1 | not stated |
| R36 | C8329 | 0402WGF4302TCE | 43 kΩ ±1 % ±100 ppm | 62.5 mW / 50 V / 50 V | extended / 622,982 | −55…+155 °C | 260 °C (10 s), 2 passes | not stated | not stated |
| R38 | C728557 | RT0402BRD0726K1L | 26.1 kΩ ±0.1 % ±25 ppm | 62.5 mW / 50 V / 40.4 V | extended / 6,016 | −55…+155 °C | 245 typ., 260 limit; 3 passes | 1 | not stated |
| R39 | C190095 | RT0402BRD0710KL | 10 kΩ ±0.1 % ±25 ppm | 62.5 mW / 50 V / 25 V | extended / 1,643,161 | −55…+155 °C | 245 typ., 260 limit; 3 passes | 1 | not stated |
| R40 | C25792 | 0402WGF4702TCE | 47 kΩ ±1 % ±100 ppm | 62.5 mW / 50 V / 50 V | basic / 3,746,204 | −55…+155 °C | 260 °C (10 s), 2 passes | not stated | not stated |
| R41 | C25779 | 0402WGF3302TCE | 33 kΩ ±1 % ±100 ppm | 62.5 mW / 50 V / 45.4 V | basic / 1,533,016 | −55…+155 °C | 260 °C (10 s), 2 passes | not stated | not stated |
| R42 | C25869 | 0402WGF1651TCE | 1.65 kΩ ±1 % ±100 ppm | 62.5 mW / 50 V / 10.2 V | extended / 1,174 | −55…+155 °C | 260 °C (10 s), 2 passes | not stated | not stated |
| R45 R46 | C313850 | CRCW08051R00FKEAHP | 1 Ω ±1 % ±100 ppm | 500 mW / 150 V / 0.707 V | extended / 4,708 | −55…+155 °C | 230–260 °C (10–40 s), passes not stated | not stated | not stated |

RESI power grade: the ordering code has no field for L/R/H (0.03 / 0.06 / 0.13 W at 0402); the maker does not say which grade these two numbers are. 60 mW above is the JLC attribute (= R). The JLC description line says −55…+125 °C, the JLC attribute and the maker say −55…+155 °C.

## Where the key figures are (PDF page numbers)

No maker gives a separate "recommended operating conditions" table. "Absolute" limits are the rating and overload tables.

### UNI-ROYAL 0402WGF (SMD-SP-001 V.11)
- Code: p.2 §2.4 (11th code K = 10⁻², so `470K` = 4.70 Ω). §2.4.1's leading-zero wording conflicts with the ordering procedure for 1 % parts, which gives three figures plus exponent.
- Ratings p.5 §7: 50 V working, 100 V overload, 100 V dielectric, −55…+155 °C. Range p.5 §6: 0402 1 % 0.1 Ω–10 MΩ. TCR p.7: 1–10 Ω ±200, >10 Ω ±100 ppm/°C. Derating p.6 §8: 100 % to 70 °C, 0 at 155 °C. Overload p.6/p.7: 2.5×RCWV or 100 V, lower, 5 s, ±(1 %+0.05 Ω). No pulse curve.
- Body p.4 §5: L 1.00±0.10, W 0.50±0.05, H 0.35±0.05, A 0.20±0.10, B 0.25±0.10 mm.
- Land pattern p.9 §11.3: gap A 0.50±0.05, pad length B 0.45±0.05, pad width C 0.5±0.05, overall D 1.4±0.05 mm. Stencil: none.
- Soldering p.8 §11.1: preheat 150–200 °C 60–120 s, above 217 °C 60–150 s, 260 °C peak, 10 s within −5 °C, up ≤3, down ≤6 °C/s, 2 reflows, N2 suggested against terminal discoloration. p.9 §11.2: wave profile for 0603 and larger only.
- Storage and handling p.11 §13: 15–35 °C, 25–75 %RH, solderability degrades after 1 year; avoid static, sun, condensation, corrosive gases. §13.4: "The products are used in circuit board thickness greater than 1.6mm. If customers use less than the thickness of the circuit board that you should confirm with the company, in order to recommend a more suitable product."

### RESI PTFR0402 (V9)
- Ratings PDF p.2: 75 V; 0.03/0.06/0.13 W; −55…+155 °C; E24/E96; 100 Ω–<3 kΩ offers ±0.1 % and ±25 ppm (both values covered).
- Code and dimensions PDF p.3: B = ±0.1 %, P = ±25 ppm/°C, 9 = standard. L 1.00±0.05, W 0.50±0.05, T 0.35±0.05, D1 0.20±0.05, D2 0.25±0.05 mm.
- Land pattern PDF p.3: overall a 1.60±0.2, pad width b 0.60±0.2, gap c 0.50±0.2 mm (pad length (a−c)/2 = 0.55, computed). Stencil: none.
- Derating PDF p.5: regular 100 % to 70 °C, high-power application to 85 °C, 0 at 155 °C.
- Pulse and soldering PDF p.6: 0402 pulse limit read off the graph, approx. 10 W/1 ms, 6 W/10 ms, 3 W/0.1 s, 1.9 W/1 s. Reflow: preheat 130–180 °C 60–90 s, above 220 °C 30–90 s, 240–250 °C within 10 s, 2 cycles with cooling between. Wave: 255–265 °C within 5 s, 2 cycles.
- Marking PDF p.7: none on 0402. Storage: Chinese PDF p.7 (above).

### Yageo RC0603 (RC_L V.14) and RT0402 (RT V.17), mounting V.10
- RC ratings p.5: 1/10 W, 75 V, overload 150 V, dielectric 150 V, ±100 ppm/°C above 10 Ω. Dimensions p.4: L 1.60±0.10, W 0.80±0.10, H 0.45±0.10, I1 and I2 0.25±0.15 mm. MSL 1 p.2. Derating p.7. Footprint and profiles are delegated to the mounting sheet (p.7 text).
- RT ratings p.5: 1/16 W, 50 V, overload 100 V; ±0.1 % with ±25 ppm covers 4.7 Ω–240 kΩ (all four values). Dimensions p.4: L 1.00±0.10, W 0.50±0.05, H 0.30±0.05, I1 0.20±0.10, I2 0.25±0.10 mm. MSL 1 p.2. Derating p.6.
- Land pattern, mounting p.4 Table 1 (reflow): 0402 overall A 1.5, gap B 0.5, pad C 0.5, width D 0.6, placement ±0.15; 0603 A 2.6, B 0.8, C 0.9, D 0.8, ±0.25 mm. Table 2 (wave, 0603): 2.70 / 0.90 / 0.90 / 0.80. Fig. 4 marks them as land and paste pattern.
- Mounting p.3: Rth 800 K/W (0402), 400 K/W (0603); solder spot generally ≤110 °C. p.6: above 220 °C 95–120 s, 3 cycles; 260 °C 10 s immersion test. p.7 Fig. 7: SnAgCu 245 °C typical, 260 °C limit, up <3, down <6 K/s. p.7 Fig. 8: wave may be done twice.
- Application & safety guide: p.6 keep away from the board edge, pads' two ends parallel to the edge; check pulse loads in the application; p.7 no mechanical shock or hard tools; p.9 iron ≤350 °C for ≤3 s, never on the body; storage 5–40 °C, 30–75 %RH, no corrosive gases.
- RC part spec sheet: shelf life 104 weeks. RT part spec sheets: none stated.

### Vishay CRCW0805-HP (20043, 17-Mar-2026)
- Ratings p.1: 0.5 W at 70 °C ambient (1.5 W at 105 °C terminal temperature), 150 V, insulation 200 V, −55…+155 °C, film ≤155 °C, ±100 ppm/K, range 1 Ω–1 MΩ. Derating p.6.
- Pulse p.5, single pulse, 0805 read off the graph, approx.: 480 W/1 µs, 180 W/10 µs, 60 W/100 µs, 19 W/1 ms, 6 W/10 ms, 1.9 W/0.1 s, 0.65 W/1 s, 0.33 W/≥10 s; continuous pulses lower. Pulse voltage p.6.
- Dimensions p.9: L 2.0±0.15, W 1.25±0.15, H 0.5±0.10, T1 0.4±0.20, T2 0.35±0.20 mm.
- Land pattern p.9: reflow G 1.00, Y 0.95, X 1.45, Z 2.90; wave 0.90 / 1.30 / 1.60 / 3.50 mm. Stencil: none.
- Assembly and storage p.4: IEC 61760-1; conformal coating or potting to be qualified; solvent resistant; solderability specified 2 years; permitted storage 20 years.
- Reflow (Doc 31090, p.1): preheat 150–200 °C 60–180 s, above 217 °C 60–150 s, peak 230–260 °C, 10–40 s within 5 °C, up ≤3, down ≤6 °C/s, ≤8 min to peak.

## Revisions compared with what the project cites

- **UNI-ROYAL:** `docs/hardware/footprints.md` cites V.3 (2019-02-12) for the lands and also names V.11. Newest found V.11 (2026-03-17). For 0402 1 %, compared today: ratings, derating and pad table (V.3 p.5) are unchanged; V.11 adds the numeric reflow profile with 2 passes and extends the 1 % range down to 0.1 Ω (V.3 1 Ω). LCSC still serves V.3 for all 14 numbers. Other copies found by search (V.9, 2025-06-21) are older.
- **RESI:** LCSC serves V8 (2024-04-16); newest V9 (2026-10-08). For 0402 the electrical table is unchanged; V9 adds size 0201 and (Chinese file) the storage section.
- **Yageo RC V.14, RT V.17, mounting V.10, safety guide:** byte-identical at the source today. LCSC serves RC V.12 and RT V.16. Octopart copies of the mounting sheet are the same bytes as V.10.
- **Yageo part spec sheets:** the source generates them per day; today's text of the two compared (RC0603FR-071ML, RT0402BRD0710KL) differs only in the "Generated" date; the other three are byte-identical. Cached files kept.
- **Vishay 20043:** text identical to the cached file (17-Mar-2026; hash differs because of per-download stamping). LCSC serves 27-Oct-2020 (C2078808) and 08-Sep-2021 (C313850), same 0805-HP pad row. **31090** (13-Jul-10): byte-identical.

## Gaps, refusals, rejected documents

- `uni-royal.cn` home and `/en/`: HTTP 504. The V.11 file downloads by direct URL, but a later revision listed only on the site cannot be excluded (status of the UNI-ROYAL maker file: **current as far as checkable**). `uniohm.com` answered 444, `uniroyalusa.com` does not resolve.
- No UNI-ROYAL or RESI second document (application note, errata, separate mounting or handling sheet) found. resistor.today gave a 404 page for the guessed series and support addresses.
- Yageo "Chip resistors packing" and "marking" sheets: not obtained (guessed yageogroup.com addresses 404; search found only old third-party copies). Reel and marking data only.
- Vishay: rejected 28950 (solder pads for Draloric/Beyschlag **thin film** chip, MELF and fuses, not thick film CRCW), 31052 (Vishay Dale soldering note), 49037 (not a mounting document). Not saved.
- Not stated by the maker: MSL (UNI-ROYAL, RESI, Vishay), reflow pass limit (Vishay), lifecycle (all), stencil thickness/aperture (all), pulse curve (UNI-ROYAL, Yageo RC and RT).

## Documents per part

Status column: result of today's check at the source. "current" = same file (hash) or same revision at the maker; "older copy" = LCSC's copy, unchanged at LCSC today, superseded by the maker file.

### 0402WGF5101TCE (R1 R2, C25905)

| File in `datasheets/0402WGF5101TCE/` | Revision, date | URL | SHA-256 | Status 2026-12-24 |
|---|---|---|---|---|
| `LCSC-copy_C25905.pdf` | V.3, 2019-02-12 (LCSC copy) | https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C25905 | `11cd644d5d8a34a6d12775afb80bf58d8fc11f0c3b700dbd0f7a59942ceaa5ef` | older copy, unchanged at LCSC |
| `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11, 2026-03-17 | https://www.uni-royal.cn/images/userfile/file/1787191733c56505e6d9ab55c7.pdf | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current as far as checkable (site 504) |

### 0402WGF1002TCE (R6 R7 R8 R37, C25744)

| File in `datasheets/0402WGF1002TCE/` | Revision, date | URL | SHA-256 | Status 2026-12-24 |
|---|---|---|---|---|
| `LCSC-copy_C25744.pdf` | V.3, 2019-02-12 (LCSC copy) | https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C25744 | `11cd644d5d8a34a6d12775afb80bf58d8fc11f0c3b700dbd0f7a59942ceaa5ef` | older copy, unchanged at LCSC |
| `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11, 2026-03-17 | https://www.uni-royal.cn/images/userfile/file/1787191733c56505e6d9ab55c7.pdf | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current as far as checkable (site 504) |

### 0402WGF3300TCE (R9 R51 R52 R53, C25104)

| File in `datasheets/0402WGF3300TCE/` | Revision, date | URL | SHA-256 | Status 2026-12-24 |
|---|---|---|---|---|
| `LCSC-copy_C25104.pdf` | V.3, 2019-02-12 (LCSC copy) | https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C25104 | `11cd644d5d8a34a6d12775afb80bf58d8fc11f0c3b700dbd0f7a59942ceaa5ef` | older copy, unchanged at LCSC |
| `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11, 2026-03-17 | https://www.uni-royal.cn/images/userfile/file/1787191733c56505e6d9ab55c7.pdf | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current as far as checkable (site 504) |

### 0402WGF1000TCE (R10 R11 R29 R30 R43 R47, C25076)

| File in `datasheets/0402WGF1000TCE/` | Revision, date | URL | SHA-256 | Status 2026-12-24 |
|---|---|---|---|---|
| `LCSC-copy_C25076.pdf` | V.3, 2019-02-12 (LCSC copy) | https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C25076 | `11cd644d5d8a34a6d12775afb80bf58d8fc11f0c3b700dbd0f7a59942ceaa5ef` | older copy, unchanged at LCSC |
| `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11, 2026-03-17 | https://www.uni-royal.cn/images/userfile/file/1787191733c56505e6d9ab55c7.pdf | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current as far as checkable (site 504) |

### 0402WGF2201TCE (R12 R13, C25879)

| File in `datasheets/0402WGF2201TCE/` | Revision, date | URL | SHA-256 | Status 2026-12-24 |
|---|---|---|---|---|
| `LCSC-copy_C25879.pdf` | V.3, 2019-02-12 (LCSC copy) | https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C25879 | `11cd644d5d8a34a6d12775afb80bf58d8fc11f0c3b700dbd0f7a59942ceaa5ef` | older copy, unchanged at LCSC |
| `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11, 2026-03-17 | https://www.uni-royal.cn/images/userfile/file/1787191733c56505e6d9ab55c7.pdf | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current as far as checkable (site 504) |

### 0402WGF470KTCE (R14, C25121)

| File in `datasheets/0402WGF470KTCE/` | Revision, date | URL | SHA-256 | Status 2026-12-24 |
|---|---|---|---|---|
| `LCSC-copy_C25121.pdf` | V.3, 2019-02-12 (LCSC copy) | https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C25121 | `11cd644d5d8a34a6d12775afb80bf58d8fc11f0c3b700dbd0f7a59942ceaa5ef` | older copy, unchanged at LCSC |
| `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11, 2026-03-17 | https://www.uni-royal.cn/images/userfile/file/1787191733c56505e6d9ab55c7.pdf | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current as far as checkable (site 504) |

### 0402WGF1003TCE (R15 R20 R21 R25 R26 R27, C25741)

| File in `datasheets/0402WGF1003TCE/` | Revision, date | URL | SHA-256 | Status 2026-12-24 |
|---|---|---|---|---|
| `LCSC-copy_C25741.pdf` | V.3, 2019-02-12 (LCSC copy) | https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C25741 | `11cd644d5d8a34a6d12775afb80bf58d8fc11f0c3b700dbd0f7a59942ceaa5ef` | older copy, unchanged at LCSC |
| `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11, 2026-03-17 | https://www.uni-royal.cn/images/userfile/file/1787191733c56505e6d9ab55c7.pdf | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current as far as checkable (site 504) |

### 0402WGF4701TCE (R22, C25900)

| File in `datasheets/0402WGF4701TCE/` | Revision, date | URL | SHA-256 | Status 2026-12-24 |
|---|---|---|---|---|
| `LCSC-copy_C25900.pdf` | V.3, 2019-02-12 (LCSC copy) | https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C25900 | `11cd644d5d8a34a6d12775afb80bf58d8fc11f0c3b700dbd0f7a59942ceaa5ef` | older copy, unchanged at LCSC |
| `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11, 2026-03-17 | https://www.uni-royal.cn/images/userfile/file/1787191733c56505e6d9ab55c7.pdf | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current as far as checkable (site 504) |

### 0402WGF3303TCE (R28 R32, C25778)

| File in `datasheets/0402WGF3303TCE/` | Revision, date | URL | SHA-256 | Status 2026-12-24 |
|---|---|---|---|---|
| `LCSC-copy_C25778.pdf` | V.3, 2019-02-12 (LCSC copy) | https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C25778 | `11cd644d5d8a34a6d12775afb80bf58d8fc11f0c3b700dbd0f7a59942ceaa5ef` | older copy, unchanged at LCSC |
| `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11, 2026-03-17 | https://www.uni-royal.cn/images/userfile/file/1787191733c56505e6d9ab55c7.pdf | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current as far as checkable (site 504) |

### 0402WGF1004TCE (R33, C26083)

| File in `datasheets/0402WGF1004TCE/` | Revision, date | URL | SHA-256 | Status 2026-12-24 |
|---|---|---|---|---|
| `LCSC-copy_C26083.pdf` | V.3, 2019-02-12 (LCSC copy) | https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C26083 | `11cd644d5d8a34a6d12775afb80bf58d8fc11f0c3b700dbd0f7a59942ceaa5ef` | older copy, unchanged at LCSC |
| `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11, 2026-03-17 | https://www.uni-royal.cn/images/userfile/file/1787191733c56505e6d9ab55c7.pdf | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current as far as checkable (site 504) |

### 0402WGF4302TCE (R36, C8329)

| File in `datasheets/0402WGF4302TCE/` | Revision, date | URL | SHA-256 | Status 2026-12-24 |
|---|---|---|---|---|
| `LCSC-copy_C8329.pdf` | V.3, 2019-02-12 (LCSC copy) | https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C8329 | `11cd644d5d8a34a6d12775afb80bf58d8fc11f0c3b700dbd0f7a59942ceaa5ef` | older copy, unchanged at LCSC |
| `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11, 2026-03-17 | https://www.uni-royal.cn/images/userfile/file/1787191733c56505e6d9ab55c7.pdf | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current as far as checkable (site 504) |

### 0402WGF4702TCE (R40, C25792)

| File in `datasheets/0402WGF4702TCE/` | Revision, date | URL | SHA-256 | Status 2026-12-24 |
|---|---|---|---|---|
| `LCSC-copy_C25792.pdf` | V.3, 2019-02-12 (LCSC copy) | https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C25792 | `11cd644d5d8a34a6d12775afb80bf58d8fc11f0c3b700dbd0f7a59942ceaa5ef` | older copy, unchanged at LCSC |
| `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11, 2026-03-17 | https://www.uni-royal.cn/images/userfile/file/1787191733c56505e6d9ab55c7.pdf | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current as far as checkable (site 504) |

### 0402WGF3302TCE (R41, C25779)

| File in `datasheets/0402WGF3302TCE/` | Revision, date | URL | SHA-256 | Status 2026-12-24 |
|---|---|---|---|---|
| `LCSC-copy_C25779.pdf` | V.3, 2019-02-12 (LCSC copy) | https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C25779 | `11cd644d5d8a34a6d12775afb80bf58d8fc11f0c3b700dbd0f7a59942ceaa5ef` | older copy, unchanged at LCSC |
| `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11, 2026-03-17 | https://www.uni-royal.cn/images/userfile/file/1787191733c56505e6d9ab55c7.pdf | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current as far as checkable (site 504) |

### 0402WGF1651TCE (R42, C25869)

| File in `datasheets/0402WGF1651TCE/` | Revision, date | URL | SHA-256 | Status 2026-12-24 |
|---|---|---|---|---|
| `LCSC-copy_C25869.pdf` | V.3, 2019-02-12 (LCSC copy) | https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C25869 | `11cd644d5d8a34a6d12775afb80bf58d8fc11f0c3b700dbd0f7a59942ceaa5ef` | older copy, unchanged at LCSC |
| `UNI-ROYAL_SMD-SP-001_V.11.pdf` | V.11, 2026-03-17 | https://www.uni-royal.cn/images/userfile/file/1787191733c56505e6d9ab55c7.pdf | `d27e4cdcdf8fdb4c066ff6030cfc1f46b99efe2a38fe5673fa18a2ee4c7220d3` | current as far as checkable (site 504) |

### PTFR0402B470RP9 (R3, C478872)

| File in `datasheets/PTFR0402B470RP9/` | Revision, date | URL | SHA-256 | Status 2026-12-24 |
|---|---|---|---|---|
| `LCSC-copy_C478872.pdf` | V8, 2024-04-16 (LCSC copy) | https://datasheet.lcsc.com/datasheet/pdf/19fb9d121ec124c867093c26b2505da9.pdf?productCode=C478872 | `ce6a100ade2073ba8416627461be900b0efb807a330bea476227f7f9128a7ec8` | older copy, unchanged at LCSC |
| `RESI_PTFR_maker.pdf` | C16003, V9 (Chinese; cover date 2026-10-08) | https://s.resistor.today/shop/products/pdf/PTFR.pdf | `343907ef9d221b1ae4351e383760979862a9df6583d5d9b368f8bd50ee6094ce` | current (same hash) |
| `RESI_PTFR_maker_en.pdf` | No. E16003, V9, 2026-10-08 (English) | https://s.resistor.today/shop/products/epdf/PTFR.pdf | `638d866ec25a4b31c8d03ea2278b37cc9fd81181e06f120c5278e780b5be6cce` | current (same hash) |

### PTFR0402B150RP9 (R4, C2693064)

| File in `datasheets/PTFR0402B150RP9/` | Revision, date | URL | SHA-256 | Status 2026-12-24 |
|---|---|---|---|---|
| `LCSC-copy_C2693064.pdf` | V8, 2024-04-16 (LCSC copy) | https://datasheet.lcsc.com/datasheet/pdf/19fb9d121ec124c867093c26b2505da9.pdf?productCode=C2693064 | `ce6a100ade2073ba8416627461be900b0efb807a330bea476227f7f9128a7ec8` | older copy, unchanged at LCSC |
| `RESI_PTFR_maker.pdf` | C16003, V9 (Chinese; cover date 2026-10-08) | https://s.resistor.today/shop/products/pdf/PTFR.pdf | `343907ef9d221b1ae4351e383760979862a9df6583d5d9b368f8bd50ee6094ce` | current (same hash) |
| `RESI_PTFR_maker_en.pdf` | No. E16003, V9, 2026-10-08 (English) | https://s.resistor.today/shop/products/epdf/PTFR.pdf | `638d866ec25a4b31c8d03ea2278b37cc9fd81181e06f120c5278e780b5be6cce` | current (same hash) |

### RC0603FR-071ML (R18, C105578)

| File in `datasheets/RC0603FR-071ML/` | Revision, date | URL | SHA-256 | Status 2026-12-24 |
|---|---|---|---|---|
| `LCSC-copy_C105578.pdf` | V.12, 2022-08-02 (LCSC copy) | https://datasheet.lcsc.com/datasheet/pdf/b426be3ce22c6de3e0c3a2248e49159e.pdf?productCode=C105578 | `e7dbabb0611925227ccfc429c14c8833a7b1f2c755684444124446f20b22a229` | older copy, unchanged at LCSC |
| `PYU-RC_Group_51_RoHS_L.pdf` | V.14, 2025-11-14 | https://yageogroup.com/content/datasheet/asset/file/PYU-RC_GROUP_51_ROHS_L | `7b6f0ae72708ca4b38126f84b5407a3e970a94cb60bc1a0afdaeb25a23d839bb` | current (same hash) |
| `Yageo_SMD_Chip_Resistor_Application_Safety_Guide.pdf` | no revision printed; PDF created 2025-12-16 | https://yageogroup.com/content/Resource%20Library/Product%20Guide-Catalog/YAGEO%20Group%20SMD%20Chip%20Resistor%20Application%20&%20Safety%20Guide.pdf | `4657130efa304bb96fa6bbfbe8f22ad4e046aab2fa59d40dbf700ed7ed4afa2d` | current (same hash) |
| `specsheet_RC0603FR-071ML.pdf` | part spec sheet, generated 2026-12-23 | https://yageogroup.com/component-documentation/download/specsheet/RC0603FR-071ML | `2952c530d152262dc2bba3108ed6491f578fb9e56ea2717c53865b09a80e3ba2` | current (regenerated daily) |
| `yageo_R_mount.pdf` | Mounting V.10, 2018-02-13 | https://yageogroup.com/content/Resource%20Library/Product%20Guide-Catalog/yageo_PYu-R_Mount_10_19050818_343.pdf | `591634ace247f61e9c6a263ca1ac98d7672fc163f5e87334c3460956f5c68b7b` | current (same hash) |

### RT0402BRD07196KL (R34 R44, C852585)

| File in `datasheets/RT0402BRD07196KL/` | Revision, date | URL | SHA-256 | Status 2026-12-24 |
|---|---|---|---|---|
| `LCSC-copy_C852585.pdf` | V.16, 2025-05-06 (LCSC copy) | https://datasheet.lcsc.com/datasheet/pdf/46d7760c582640714d605308a25a220a.pdf?productCode=C852585 | `0a729d144519a7021c82a0ef242b064e467c70d44afcf9eabd6c7ffdc4b673a3` | older copy, unchanged at LCSC |
| `PYU-RT_1-to-0.01_RoHS_L.pdf` | V.17, 2026-02-12 | https://yageogroup.com/content/datasheet/asset/file/PYU-RT_1-TO-0-01_ROHS_L | `00a9148c2958122200e8a93292e389392a795adcfe40562d6ca4f690d1e5d7d1` | current (same hash) |
| `Yageo_SMD_Chip_Resistor_Application_Safety_Guide.pdf` | no revision printed; PDF created 2025-12-16 | https://yageogroup.com/content/Resource%20Library/Product%20Guide-Catalog/YAGEO%20Group%20SMD%20Chip%20Resistor%20Application%20&%20Safety%20Guide.pdf | `4657130efa304bb96fa6bbfbe8f22ad4e046aab2fa59d40dbf700ed7ed4afa2d` | current (same hash) |
| `specsheet_RT0402BRD07196KL.pdf` | part spec sheet, generated 2026-12-23 | https://yageogroup.com/component-documentation/download/specsheet/RT0402BRD07196KL | `f7015a1e3c9bbeff53754ea2e2390eedc8b2163f7b15d7a095dd6e777b21e9c9` | current (regenerated daily) |
| `yageo_R_mount.pdf` | Mounting V.10, 2018-02-13 | https://yageogroup.com/content/Resource%20Library/Product%20Guide-Catalog/yageo_PYu-R_Mount_10_19050818_343.pdf | `591634ace247f61e9c6a263ca1ac98d7672fc163f5e87334c3460956f5c68b7b` | current (same hash) |

### RT0402BRD07150KL (R35, C852538)

| File in `datasheets/RT0402BRD07150KL/` | Revision, date | URL | SHA-256 | Status 2026-12-24 |
|---|---|---|---|---|
| `LCSC-copy_C852538.pdf` | V.16, 2025-05-06 (LCSC copy) | https://datasheet.lcsc.com/datasheet/pdf/46d7760c582640714d605308a25a220a.pdf?productCode=C852538 | `0a729d144519a7021c82a0ef242b064e467c70d44afcf9eabd6c7ffdc4b673a3` | older copy, unchanged at LCSC |
| `PYU-RT_1-to-0.01_RoHS_L.pdf` | V.17, 2026-02-12 | https://yageogroup.com/content/datasheet/asset/file/PYU-RT_1-TO-0-01_ROHS_L | `00a9148c2958122200e8a93292e389392a795adcfe40562d6ca4f690d1e5d7d1` | current (same hash) |
| `Yageo_SMD_Chip_Resistor_Application_Safety_Guide.pdf` | no revision printed; PDF created 2025-12-16 | https://yageogroup.com/content/Resource%20Library/Product%20Guide-Catalog/YAGEO%20Group%20SMD%20Chip%20Resistor%20Application%20&%20Safety%20Guide.pdf | `4657130efa304bb96fa6bbfbe8f22ad4e046aab2fa59d40dbf700ed7ed4afa2d` | current (same hash) |
| `specsheet_RT0402BRD07150KL.pdf` | part spec sheet, generated 2026-12-23 | https://yageogroup.com/component-documentation/download/specsheet/RT0402BRD07150KL | `6914d9fd7dce3a8f4054c282c9caedb1b58db31b443630b94fdf1b97f972bb5a` | current (regenerated daily) |
| `yageo_R_mount.pdf` | Mounting V.10, 2018-02-13 | https://yageogroup.com/content/Resource%20Library/Product%20Guide-Catalog/yageo_PYu-R_Mount_10_19050818_343.pdf | `591634ace247f61e9c6a263ca1ac98d7672fc163f5e87334c3460956f5c68b7b` | current (same hash) |

### RT0402BRD0726K1L (R38, C728557)

| File in `datasheets/RT0402BRD0726K1L/` | Revision, date | URL | SHA-256 | Status 2026-12-24 |
|---|---|---|---|---|
| `LCSC-copy_C728557.pdf` | V.16, 2025-05-06 (LCSC copy) | https://datasheet.lcsc.com/datasheet/pdf/46d7760c582640714d605308a25a220a.pdf?productCode=C728557 | `0a729d144519a7021c82a0ef242b064e467c70d44afcf9eabd6c7ffdc4b673a3` | older copy, unchanged at LCSC |
| `PYU-RT_1-to-0.01_RoHS_L.pdf` | V.17, 2026-02-12 | https://yageogroup.com/content/datasheet/asset/file/PYU-RT_1-TO-0-01_ROHS_L | `00a9148c2958122200e8a93292e389392a795adcfe40562d6ca4f690d1e5d7d1` | current (same hash) |
| `Yageo_SMD_Chip_Resistor_Application_Safety_Guide.pdf` | no revision printed; PDF created 2025-12-16 | https://yageogroup.com/content/Resource%20Library/Product%20Guide-Catalog/YAGEO%20Group%20SMD%20Chip%20Resistor%20Application%20&%20Safety%20Guide.pdf | `4657130efa304bb96fa6bbfbe8f22ad4e046aab2fa59d40dbf700ed7ed4afa2d` | current (same hash) |
| `specsheet_RT0402BRD0726K1L.pdf` | part spec sheet, generated 2026-12-23 | https://yageogroup.com/component-documentation/download/specsheet/RT0402BRD0726K1L | `8fbe06d53418e69835e40a4a8707f39329fbb23231f017b32fd1b5b5d3c54a2c` | current (regenerated daily) |
| `yageo_R_mount.pdf` | Mounting V.10, 2018-02-13 | https://yageogroup.com/content/Resource%20Library/Product%20Guide-Catalog/yageo_PYu-R_Mount_10_19050818_343.pdf | `591634ace247f61e9c6a263ca1ac98d7672fc163f5e87334c3460956f5c68b7b` | current (same hash) |

### RT0402BRD0710KL (R39, C190095)

| File in `datasheets/RT0402BRD0710KL/` | Revision, date | URL | SHA-256 | Status 2026-12-24 |
|---|---|---|---|---|
| `LCSC-copy_C190095.pdf` | V.16, 2025-05-06 (LCSC copy) | https://datasheet.lcsc.com/datasheet/pdf/46d7760c582640714d605308a25a220a.pdf?productCode=C190095 | `0a729d144519a7021c82a0ef242b064e467c70d44afcf9eabd6c7ffdc4b673a3` | older copy, unchanged at LCSC |
| `PYU-RT_1-to-0.01_RoHS_L.pdf` | V.17, 2026-02-12 | https://yageogroup.com/content/datasheet/asset/file/PYU-RT_1-TO-0-01_ROHS_L | `00a9148c2958122200e8a93292e389392a795adcfe40562d6ca4f690d1e5d7d1` | current (same hash) |
| `Yageo_SMD_Chip_Resistor_Application_Safety_Guide.pdf` | no revision printed; PDF created 2025-12-16 | https://yageogroup.com/content/Resource%20Library/Product%20Guide-Catalog/YAGEO%20Group%20SMD%20Chip%20Resistor%20Application%20&%20Safety%20Guide.pdf | `4657130efa304bb96fa6bbfbe8f22ad4e046aab2fa59d40dbf700ed7ed4afa2d` | current (same hash) |
| `specsheet_RT0402BRD0710KL.pdf` | part spec sheet, generated 2026-12-23 | https://yageogroup.com/component-documentation/download/specsheet/RT0402BRD0710KL | `54dff76d3d5b33a55b3d2f6ba5d23609c771fd7096d4d08cf6da82d468ecfc3b` | current (regenerated daily) |
| `yageo_R_mount.pdf` | Mounting V.10, 2018-02-13 | https://yageogroup.com/content/Resource%20Library/Product%20Guide-Catalog/yageo_PYu-R_Mount_10_19050818_343.pdf | `591634ace247f61e9c6a263ca1ac98d7672fc163f5e87334c3460956f5c68b7b` | current (same hash) |

### CRCW08052R20FKEAHP (R19, C2078808)

| File in `datasheets/CRCW08052R20FKEAHP/` | Revision, date | URL | SHA-256 | Status 2026-12-24 |
|---|---|---|---|---|
| `LCSC-copy_C2078808.pdf` | Doc 20043, 27-Oct-2020 (LCSC copy) | https://datasheet.lcsc.com/datasheet/pdf/4cf41f1365b4d30e5382aaf0389c20bd.pdf?productCode=C2078808 | `4e0f408093c1ba81efc389431379f95c7b1e4000808601b132548c46a130399f` | older copy, unchanged at LCSC |
| `Vishay_31090_reflow_profile.pdf` | Doc 31090, 13-Jul-10 | https://www.vishay.com/docs/31090/smsolder.pdf | `67d44b046d5ab26fd4575d6181714334fc76eedab00f999f7da754ae97f75a0d` | current (same hash) |
| `crcwhpe3.pdf` | Doc 20043, 17-Mar-2026 (file generated per download) | https://www.vishay.com/docs/20043/crcwhpe3.pdf | `aa3d4ca4e8b49f08561b3cd8c6ab585baecac9ddb1f6287bd20d29cec4cfa3ab` | current (same text) |

### CRCW08051R00FKEAHP (R45 R46, C313850)

| File in `datasheets/CRCW08051R00FKEAHP/` | Revision, date | URL | SHA-256 | Status 2026-12-24 |
|---|---|---|---|---|
| `LCSC-copy_C313850.pdf` | Doc 20043, 08-Sep-2021 (LCSC copy) | https://datasheet.lcsc.com/datasheet/pdf/3c8180dd6f594026db06eebf0a5a0519.pdf?productCode=C313850 | `a4bbdbded4d6abb056eb9aa185b5a9aa01b4c308d4d649f22fb6d14c77270b04` | older copy, unchanged at LCSC |
| `Vishay_31090_reflow_profile.pdf` | Doc 31090, 13-Jul-10 | https://www.vishay.com/docs/31090/smsolder.pdf | `67d44b046d5ab26fd4575d6181714334fc76eedab00f999f7da754ae97f75a0d` | current (same hash) |
| `crcwhpe3.pdf` | Doc 20043, 17-Mar-2026 (file generated per download) | https://www.vishay.com/docs/20043/crcwhpe3.pdf | `aa3d4ca4e8b49f08561b3cd8c6ab585baecac9ddb1f6287bd20d29cec4cfa3ab` | current (same text) |
