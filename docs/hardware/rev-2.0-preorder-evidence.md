# Revision 2.0 pre-order check: evidence compiled from the nine checks

This is the appendix of [`rev-2.0-preorder-check.md`](rev-2.0-preorder-check.md). It condenses the reports of
nine separate checks made on 2026-12-04: six by scope (sensors; supply and passives; module and connectors;
display; switches and LED; JLCPCB's published rules and stock) and three blind second derivations (the
BMP580's lands and mirroring; the panel's pin order through the fold into J5; the placement file against
JLCPCB's own footprints). Each check worked from the makers' documents and from the pads as measured on the
board file (`hardware/rev-2.0/tools/list_pads.py`), not from this repository's notes. The reports themselves,
the downloaded documents (175 MB), the scripts and the data they worked on are kept outside the repository,
next to it in `../climasense-preorder-2026-12-04/` (`reports/`, `docs/`, `work/`, `data/`); nothing there
is needed to build or order the board.

**State described:** the board as it was at the start of the check (commit `ee77627`). Four things changed
afterwards, all described in the main page: the BMP580's solder mask (one window, finding 1 below is closed
by it), the damper on +5V (four new parts, one new part type), the SCD41's centre paste, the switches' outer
terminal pads. Where a row below says "deviates" for one of these, the main page has the present state.
Section 6 lists where two checks disagreed; the main page says how each was settled.

"`S`" in the text is the scratch folder the checks worked in; `sensors.md`, `power.md` and so on are the
checks' reports.

Conventions:

- Evidence letters are the reports' own: [M] measured on the files, [P] primary source, [H] proven on
  revision 1.0 hardware, [C] calculated, [J] JLCPCB's EasyEDA drawing, [X] cannot be shown without parts.
- "JLCPCB offset / overlap" in the part tables is `blind-cpl.md`'s per-part result at the placement
  file's rotation: largest pad-centre offset in mm and smallest pad overlap (1.00 = JLCPCB's pad lies
  wholly inside the board's pad).
- Hashes are the first 12 hex digits of the SHA-256 the report gives; where a report prints fewer
  digits, they are copied as printed with "…".
- Verdict words are the report's. Where a report gives a table verdict ("agrees", "inside", "equal")
  instead of the word "verified", that is said in the cell.

State the reports describe: the board file as written on 2026-12-04 22:04:37 (`pads-2.0.*`).
`display.md` records that afterwards (23:44:52) `lib/climasense.pretty` was regenerated with a content
change only in the BMP580 footprint, the board file then still untouched, and adds: "If the board is
regenerated from the changed library, J5's pads should be listed again". No report covers a later state.

---

## 1. Part types

36 rows, one per BOM line. Column "Paste" is the area ratio (aperture area / wall area) at a 0.12 mm /
0.10 mm stencil, computed by the reports on the board's own paste apertures (see section 6, item 6, on
whether JLCPCB uses those apertures).

### 1.1 Sensors (source: `sensors.md`; U8 also `blind-bmp580.md`; JLCPCB fit also `blind-cpl.md`)

| Refs | Part (maker, MPN) | LCSC | Footprint on the board | Sources | Land pattern: maker against measured; view and mirroring | JLCPCB's footprint | Pin function check | Paste 0.12 / 0.10 | Against revision 1.0 | Verdict | Evidence class (pinout/orientation) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| U5 | Sensirion SHT45-AD1B-R2 | C5221601 | Sensor_Humidity:Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad | Datasheet SHT4x, version 7.3, June 2026, 5.3, figures 15, 17, 18; sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf; 8db4a43f1714. Second document: Handling Instructions SHTxx, version 9, June 2025, section 2; .../6D95AA80/6840311F/HT_Handling_Instructions_SHTxx.pdf (path abbreviated in the report); 80be25deb1b1. Third: Design Guide for Humidity and Temperature Sensors, version 2, March 2024; b7db78c1e8a8 | Sensirion fig. 17: 4 lands 0.5 x 0.3, centres 1.4 apart across, pitch 0.8, no centre pad, "no copper under the sensor other than at the pin pads". Board: 0.500 x 0.300 at ±0.700 / ±0.400, no centre pad, no track, via or pour inside ±0.75 mm on either layer. Paste and mask: not given by Sensirion; board = land. View: fig. 18 "transparent top view" (fig. 15's right-hand view is a bottom view); board top view, not mirrored | DFN-4_L1.5-W1.5-P0.8-TL-EP: pads 0.505 x 0.42 at ±0.677 / ±0.400 plus a centre pad 0.4 x 1.1, which goes against Sensirion's advice. Pads 1-4 fit: offset 0.023, overlap 0.96; JLCPCB's pad 5 lands on no board pad | all 4 pads carry Sensirion's function (SDA, SCL, VDD, VSS); fixed address 0x44 | 0.781 / 0.937 (0.50 x 0.30) | identical (position, size, mask, paste of all four pads) | **verified** | proven on revision 1.0's board 1 (report: pinout, orientation and soldering on both 1.0 boards) |
| U6 | Sensirion SCD41-D-R2 | C3659294 | Sensor:Sensirion_SCD4x-1EP_10.1x10.1mm_P1.25mm_EP4.8x4.8mm | Datasheet SCD4x, version 1.7, April 2025, 4.2 figures 3 and 4, table 6, 4.5; sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf; 9bbb142d27ba. Second document: Handling Instructions SCD4x, 2.0, February 2025, 2.2; .../170361AA/67AB03AA/Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf; 700107ae0d8e. Third: Design-in guide SCD4x, 1.1, March 2022; 3947abd60a27 | Sensirion fig. 4: 20 lands 1.5 x 0.8 centred 4.0 from the middle (3.25 to 4.75), pitch 1.25, centre land 4.8 x 4.8; paste 1.25 x 0.55 (57 % of land) and 4 x 1.8 x 1.8 at ±1.25 (56 %); mask = land + 0.1 each side; keep-free Ø0.6 at (+2.94, +2.94). Board: lands 1.9 x 0.85 rounded centred 4.15 (3.20 to 5.10), pitch 1.25, centre 4.8 x 4.8; paste 1.6 x 0.55 rounded (56 %) and 4 x 1.93 x 1.93 rounded at ±1.2 (64 %); mask = land; keep-free met (nearest land copper 0.312 mm from the hole's centre, 0.012 outside the circle; nearest paste 0.44 mm). View: fig. 4 and table 6 top views, fig. 3 bottom view (mirror image, hole included); board top view, not mirrored | LGA-20_L10.1-W10.1-P1.25-TL_SCD41-D-R2: exactly Sensirion's (1.5 x 0.8 at 4.0, centre 4.8 x 4.8), same numbering, rotation 0; offset 0.150, overlap 1.00 | GND on 6, 20, 21; VDD 7; VDDH 19 (joined to 7 under the part); SCL 9; SDA 10; the 14 DNC pads on their own floating lands with paste: all right; fixed address 0x62 | 1.71 / 2.05 (1.60 x 0.55; aperture over 0.5 mm) | changed: paste of pads 1-20 reduced from 1.9 x 0.85 (100 % of the land) to 1.6 x 0.55 (56 %); lands, mask and centre paste identical | **verified, deviation noted** (report: "verified for function; paste balance see B3"): lands are KiCad's and larger than Sensirion's on every side (B2); centre pad carries 13 % more paste than Sensirion's stencil (B3); mask = land where Sensirion draws land + 0.1 (B5) | pinout, orientation and lands: proven on revision 1.0's board 1 (report: both boards, X-ray clean); the new paste: no hardware proof (changed) |
| U7 | Sensirion SGP41-D-R4 | C3659325 | climasense:Sensirion_DFN-6-1EP_2.44x2.44mm_P0.8mm_EP1.25x1.7mm | Datasheet SGP41, version 1.0, December 2021, 2.5 figure 6, table 6, 5.3 figure 18, 5.4; sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf; 331f35ed1f02. Second document: Handling and Assembly Instructions for SGPxx, 1.2, November 2020, 7.1; .../C16AA7D5/6440F28E/GAS_AN_SGPxx_HandlingAndAssemblyInstructions_D1.pdf; 518092b04bf4. Third: SGP4x Design-In Guide, 1.0, August 2020; 05a9d521904b | Sensirion fig. 18: six lands 0.55 x 0.4, pitch 0.8, 2.3 across; centre land 1.25 x 1.7 with 0.3 x 45° chamfer at pin 1; paste = lands and 1.05 x 1.5 on the centre; NSMD; stencil 125-150 µm. Board: 0.550 x 0.400 at ±1.150 / 0.800; centre 1.25 x 1.70, chamfer 0.30 top left; paste = lands and 1.05 x 1.50; mask = land (deviates, B5); stencil thinner than asked (50 µm of solder at 0.10 mm, 60 µm at 0.12 mm against 50-75 µm stand-off). View: table 6 "transparent top view" (package drawing's right-hand view is a bottom view); board top view, not mirrored | DFN-6_L2.4-W2.4-P0.80-TL-EP: pads 0.585 x 0.448 at ±1.137 / 0.800, centre 1.25 x 1.65; offset 0.013, overlap 1.00 | all 7 pads right: VDD through R14 4.7 Ω with C11 1 µF as figure 6, VDDH with C12 1 µF, pin 4 and die pad on GND; fixed address 0x59 | 0.965 / 1.158 (0.55 x 0.40) | identical (all eight pads and apertures) | **verified** (report's word); the report's table marks the mask as "deviates (B5)" and the stencil as "thinner than asked" | proven on revision 1.0's board 1 (report: both boards) |
| U8 | Bosch BMP580 | C22391138 | climasense:Bosch_LGA-10_2x2mm_P0.5mm_BMP580 | BMP580 datasheet BST-BMP580-DS004-02, rev 1.2, February 2022 (marked "Confidential"), figures 18, 21, 25, table 28, 8.2, 8.4.2; datasheet.lcsc.com/datasheet/pdf/303124af4a2336172cdd9343ee718907.pdf; 07d1fad21149. Second document: BST-BMP5xy-HS000-00, rev 1.0, July 2021, 3.2, 7.1; bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bmp5xy-hs000.pdf; f551f3226712. Third (same package): BMP581 datasheet BST-BMP581-DS004-13, rev 1.13, April 2025, 8.2, figure 32; .../downloads/datasheets/bst-bmp581-ds004.pdf; ddcf4202c4fd. Fourth: BST-BMP585-HS001-00, rev 1.0, April 2023, 4.5; 03143f7fd27a. A current BMP580 datasheet from Bosch: not obtained | Bosch: package pad 0.275 (outwards) x 0.25; land = pad + 25 µm each side = 0.325 x 0.30; rows 1.525 centre to centre; pitch 0.5; gap at least 0.2; no vias or traces under; no solder mask under the sensor (BMP581 datasheet; 2.2 mm square in fig. 32); no paste overprint, stencil at least 60 µm. Board: 0.325 x 0.300, long side outwards, all ten; ±0.7625; pitch 0.5; gap 0.200 (at the limit, met); nothing under the part on either layer; mask: ten openings = lands with 0.2 mm dams (deviates, A1); paste = land. View: Bosch fig. 25 is a bottom view; board is a top view = fig. 25 mirrored left to right, numbers counter-clockwise, pin-1 corner top left: not mirrored (both `sensors.md` and the blind derivation; blind: largest position difference 0.5 µm, the file's rounding) | LGA-10_L2.0-W2.0-P0.50-TL_BMP580: pads 0.30 x 0.30 at ±0.78, mask expansion 0.05 mm; every pad number at the same place, rotation 0; offset 0.018 (sensors: 0.0175), overlap 0.98 | all 10 pads carry Bosch's function (both reports); SDO on +3V3_SENS: address 0x47; CSB on VDDIO: I2C mode | 0.650 / 0.780 (0.300 x 0.325); blind derivation: 0.65 / 0.78 | changed: every land, mask opening and paste aperture grew by 0.05 mm in both directions (0.275 x 0.250 to 0.325 x 0.300); no copper under the part any more; new keep-out inside the pad ring; silkscreen lines 0.15 instead of 0.12 mm. Positions and numbers identical | no verdict line in the report. From its tables: land, row spacing, pitch, no copper under the part "as Bosch"; pin functions "ok"; solder mask "deviates (A1)", ranked priority A. Read as **verified, deviation noted** for land geometry, pinout and orientation (deviation: solder mask against Bosch's BMP581 land pattern); **not verified**: soldering of the new lands (no hardware), stencil thickness (A2) | pinout and orientation: proven on revision 1.0's board 1 (answers at 0x47, chip ID 0x50); soldering of the new lands: no hardware proof (changed). On 1.0 the part had open joints on board 2 of 2 |

### 1.2 Supply and USB (source: `power.md`; JLCPCB fit also `blind-cpl.md`)

`power.md`: all drawings used are top views, pin 1 top left, counter-clockwise; "No mirroring anywhere".
Solder mask openings equal the pads on every footprint of the slice.

| Refs | Part (maker, MPN) | LCSC | Footprint on the board | Sources | Land pattern: maker against measured; view and mirroring | JLCPCB's footprint | Pin function check | Paste 0.12 / 0.10 | Against revision 1.0 | Verdict | Evidence class (pinout/orientation) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| U1 | STMicroelectronics USBLC6-2SC6 | C7519 | Package_TO_SOT_SMD:SOT-23-6 | ST DS4260 rev 7, December 2021, functional diagram p. 1, table 2 p. 2, table 3, figure 19 ("Footprint recommendations"), table 6 (marking UL26); https://www.st.com/resource/en/datasheet/usblc6-2.pdf; bc30154f310c. Second document: not stated | ST SOT23-6L: pad 1.20 x 0.60, pitch 0.95, rows 2.30 centre to centre, outer edge 1.75, inner edge 0.55 from centre. Board: 1.325 x 0.60, 0.95, 2.275, 1.80, 0.475 (longer, same width). View: top view; ST's figure 19 unnumbered and symmetric; not mirrored | SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BL: pads 1.072 x 0.532, rows 2.298; a quarter turn from KiCad's, same handedness; offset 0.012, overlap 1.00 | all 6 pads right: I/O1 on 1 and 6 (/USB_DP), I/O2 on 3 and 4 (/USB_DN), GND 2, VBUS 5 (before the fuse) | 1.80 / 2.16 (1.325 x 0.60) | identical (footprint, nets, position, rotation) | **verified** (4.2: "verified; leaded parts, [H]") | proven on revision 1.0's board 1 (USB enumerates) |
| U2 | Texas Instruments TPS62A01DRLR | C5157937 | Package_TO_SOT_SMD:SOT-563 | TI SLUSEG9E, June 2024, figure 5-1, table 5-1 (DRL column), drawing DRL0006A 4223266/F 11/2024, pp. 28-30; https://www.ti.com/lit/ds/symlink/tps62a01.pdf; cad0b23ab863. Second document: EVM guide SLUUCJ1, November 2021, figure 5-1 (pictures, no dimensions); https://www.ti.com/lit/pdf/sluucj1; c51edef39eab. "There is no separate mounting note for this package." LCSC's linked copy is SLUSEG9B; e54167deb0d0 | TI: pad 0.67 x 0.30, pitch 0.50, rows 1.48, outer edge 1.075, inner edge 0.405, gap 0.20, paste 0.67 x 0.30 in 0.10 mm, mask non-mask-defined preferred. Board: 0.675 x 0.35 (0.05 wider), 0.50, rows 1.425 (0.055 narrower), outer 1.050, inner 0.375, gap 0.15 (mask web 0.15), paste 0.675 x 0.35 (1.38 x TI's volume at 0.12 mm), mask opening = pad. View: TI's "example board layout" is a top view; not mirrored | SOT-5X3_L1.6-W1.2-P0.50-LS1.6-TL: pads 0.60 x 0.30, rows 1.58, gap 0.20; same zero orientation as KiCad's; offset 0.077, overlap 0.93 | all 6 pads right: GND 1, SW 2, VIN 3, EN 4 on +5V (always on), FB 5, PG 6 open; variants (DDC package, TPS62A01A, TPS62A02N) ruled out | 1.01 / 1.21 (0.675 x 0.35); TI's own aperture in 0.10 mm: 1.07 | identical (rotation and position; placement file 270° in both) | **verified** ("maker, board and JLCPCB agree within the lead tolerances"); listed as C: pads 0.35 wide against TI's 0.30 | proven on revision 1.0's board 1 (report: both boards) |
| U3, U9 | Texas Instruments TLV75533PDBVR | C404027 | Package_TO_SOT_SMD:SOT-23-5 | TI SBVS320D, September 2024, figure 4-2, table 4-1 (DBV column), tables 5.1 and 5.3 p. 4, 6.3.2, 7.1.4, drawing DBV0005A 4214839/K 08/2024, pp. 44-46; https://www.ti.com/lit/ds/symlink/tlv755p.pdf; 45404def9a91. Second document: not stated | TI DBV: pad 1.1 x 0.6, pitch 0.95, rows 2.6, outer edge 1.85, inner edge 0.75. Board: 1.325 x 0.60, 0.95, rows 2.275 (ST's value; 0.325 less than TI's), outer 1.80, inner 0.475; lead foot 0.7 to 1.5 from the centre is covered (0.475 to 1.80), toe fillet 0.30-0.50. View: top view; not mirrored | SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR: pads 1.1 x 0.6, rows 2.6; drawn half a turn from KiCad's, same handedness (`power.md`). `blind-cpl.md`: at the placement file's rotations (U3 180, U9 0) no pad lands on any board pad (2.1 mm off); at U3 90 / U9 270 all five pads land on their numbers, offset 0.163, overlap 0.95 | all 5 pads right on both: IN 1 on +5V, GND 2, EN 3 (/SENS_EN with R5 100 kΩ to +3V3; /QWIIC_EN with R15 100 kΩ to GND), NC 4 open, OUT 5 (+3V3_SENS; +3V3_QWIIC) | 1.80 / 2.16 (1.325 x 0.60) | U9: identical (same rotation too). U3: changed: turned by half a turn (KiCad -90° instead of 90°), /SENS_EN now on U4 pin 11 instead of 16 | land pattern and pin functions: **verified** (`power.md` 4.2). Placement-file rotation: **not verified**; `blind-cpl.md` reports it 90 degrees off for both parts (section 2, section 6 item 1) | pinout: proven on revision 1.0's board 1 through U3 (U9's output was never switched on and measured on 1.0); U3's new rotation on the board: no hardware proof (changed) |
| L1 | Murata DFE252012F-1R0M=P2 | C435392 | Inductor_SMD:L_1008_2520Metric | Murata reference specification J(E)TE243A-0017D-01 (PDF of 2024-08-22), p. 1, 2, 5 ("Recommended PCB pattern"), 7; https://pim.murata.com/asset/pim4/inductor/J(E)TE243A-0017_PDF_INDUCTOR; 3765c42afd2f. Second document: Murata product data sheet as linked by LCSC, "last updated 2019/09/15": no land pattern; b08089f37881 | Murata: pad 0.8 (along the part) x 2.0, gap 1.2, overall 2.8, centres ±1.00, area 1.60 mm². Board: 1.25 x 2.20, gap 0.90, overall 3.40, centres ±1.075, area 2.70 mm² (1.68 x). All terminal tolerances land on the pads. Copper under the coil: none on F.Cu between the pads (rule area); on B.Cu the ground pour and /QWIIC_EN pass under. View: symmetric | L2520: pad 1.635 x 2.16, gap 0.70, overall 3.97, centres ±1.168; offset 0.093, overlap 0.98 | no polarity; pad 1 switch node, pad 2 +3V3 | not under 0.5 mm; report: at least 2.04 / at least 2.45 | identical | **verified, deviation noted** ("functional and proven on 1.0; land pattern deviates from the maker's (B2)") | proven on revision 1.0's board 1 (report: both boards supply 3.3 V) |
| F1 | Littelfuse 1206L075/16WR | C371166 | Fuse:Fuse_1206_3216Metric | Littelfuse "1206L Series" datasheet, revised 06/21/22, p. 1, 2, 3, 4 ("Pad Layout"); https://www.farnell.com/datasheets/3767642.pdf; 6d41bdcf6bdf. Second document: LCSC's copy revised 02/25/19, same layout and ratings; 792c78cf6425. "No separate soldering note found" | Littelfuse: pad 1.00 x 1.80, gap 1.80, overall 3.80. Board: 1.25 x 1.75, gap 1.55, overall 4.05; terminals lie 0.75 to 1.70 from the centre, pads cover 0.775 to 2.025. View: symmetric | F1206: pad 1.19 x 1.728, gap 1.70, overall 4.08; offset 0.045, overlap 0.99 | no polarity; pad 1 VBUS, pad 2 +5V | not under 0.5 mm; report: at least 2.04 / at least 2.45 | identical | **verified, deviation noted** ("verified, slightly larger than the maker's") | proven on revision 1.0's board 1 |

### 1.3 Module and connectors (source: `mcu-connectors.md`; JLCPCB fit also `blind-cpl.md`)

| Refs | Part (maker, MPN) | LCSC | Footprint on the board | Sources | Land pattern: maker against measured; view and mirroring | JLCPCB's footprint | Pin function check | Paste 0.12 / 0.10 | Against revision 1.0 | Verdict | Evidence class (pinout/orientation) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| U4 | Espressif ESP32-C6-WROOM-1-N8 | C5366877 | climasense:ESP32-C6-WROOM-1 | ESP32-C6-WROOM-1 & WROOM-1U Datasheet v1.4, 2025-12-10, 3.2, Fig. 3-1, Table 3-1, Fig. 9-1, Fig. 10-1, Fig. 11-1, 12.3; https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf; 163020762fa6. Second document: ESP Hardware Design Guidelines, ESP32-C6, "master" built 2026-12-04 (last history entry v1.8 of 2025-09-16), 1.4.2, 1.4.7; https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/; 42185fa6a1aa. Also: chip datasheet v1.6, 2026-11-10 (c9bf7ece1098); Espressif's KiCad footprint, branch main (801e051393f5). No separate Espressif soldering, stencil or mounting document found | Espressif Fig. 11-1: 28 pads 1.5 x 0.9, pitch 1.27, rows 17.5 centre to centre, pad 0.5 beyond the module edge, pin 1 7.49 from the antenna end, ground pad 9 squares 0.8 with gap 0.45 (field 3.3 x 3.3), field centre 7.495 from the pin-1-side edge and 12.29 from the end opposite the antenna. Board: equal in every one of these; 12 vias 0.3/0.6 in the ground pad's gaps; copper-free x 0 to 6.9 over the full board height (larger than the 18 x 6 antenna area asked); paste = pad (as Espressif's own footprint); mask opening = pad. View: Fig. 11-1 has no label; shown to be a top view (same as Fig. 3-1 "Top View"; ground pad offset consistent with Fig. 10-1 bottom view); board: pure 90° rotation, not mirrored | WIRELM-SMD_ESP32-C6-WROOM-1: after the origin shift of 2.995 all 37 pads agree to 0.005 mm in position and exactly in size; ground squares numbered 29 to 37; offset 0.000, overlap 1.00 | all 28 pins and the ground pad agree between datasheet Table 3-1, the pads' nets, the pin table in `rev-2.0.md` and `pins.h`; JLCPCB's symbol has the same 28 names | 2.34 / 2.81 (side pad 1.5 x 0.9); 1.67 / 2.00 (ground square 0.8 x 0.8); no aperture narrower than 0.5 mm | footprint, position (13.05 / 17.0) and rotation (90°) identical; changed: nets on nine pads (4, 5, 8, 9, 23, 26, 27 newly used; 11 was BMP_INT, now SENS_EN; 16 was SENS_EN, now EPD_SCK) | **verified** ("Land pattern, paste, pin functions and pin map verified against the maker; reset and strapping levels are safe. Open only: RF with the panel in place (B1)") | orientation, pin 1, land pattern, supply, EN, BOOT, IO8, USB, sensor bus, LEDs, QWIIC_EN's level: proven on revision 1.0's board 1 (report: both boards); the nine changed pads' functions and the display: no hardware proof (changed) |
| J1 | HRO (Korean Hroparts Elec) TYPE-C-31-M-12 | C165948 | Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12 | HRO drawing "TYPE-C-31-M-12", rev A "NEW", drawn 2020-12-08, one sheet (views, pin table, "RECOMMEND P.C.B LAYOUT (COMPONENT SIDE)", note 6); https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf?productCode=C165948; 6ae33d50ac47. Second document: none found (HRO publishes this one sheet); the 2018 drawing that KiCad's footprint cites answered 403 | HRO 2020: narrow lands 0.30 wide at ±0.25, 0.75, 1.25, 1.75; wide lands 0.60 at ±2.40 and ±3.20; land from 0.50 to 1.64 behind the pegs (1.14 long by the chain); holes 2 x Ø0.60, 5.78 apart; slots at ±4.325, rear 0.60 x 1.70, front 0.60 x 1.40; layout tolerance ±0.05. Board: narrow lands equal; wide at ±2.45 and ±3.25 (0.05 off); land 0.72 to 2.17 (1.45 long); holes 0.65 unplated, 5.78 apart; slots at ±4.32, rear 0.6 x 1.7, front 0.6 x 1.2 (0.2 shorter, B2). View: "COMPONENT SIDE" top view; board has the same land order, rotation 0, not mirrored | USB-C_SMD-TYPE-C-31-M-12_1: wide lands ±2.40 / ±3.20, land 0.62 to 1.92 (1.30), holes 2 x 0.60 at 5.80, front slot 0.8 x 1.2, rear 0.8 x 1.5; its lands sit 0.147 mm nearer its slots than the board's, so one shift cannot match both. At the file's -1.507: peg holes 0.113 off, shield lugs 0.083, contacts 0.064 in the opposite direction; offset 0.083, overlap 0.92 | all pads carry HRO's function: GND, VBUS (to F1 and U1 pin 5), CC1 and CC2 each on its own 5.1 kΩ, DP to IO13, DN to IO12, SBU open, shell on GND | 1.06 / 1.27 (narrow land 0.30 x 1.45); 1.84 / 2.21 (wide land 0.60 x 1.45) | identical (footprint, position, rotation, nets) | **verified, deviation noted** ("Pin order and position verified; functional and assembled twice on 1.0. The footprint follows an older HRO drawing: lands longer and shifted, front slots 0.2 mm shorter than HRO's current recommendation (B2)") | proven on revision 1.0's board 1 (report: both boards enumerate and were flashed over USB) |
| J2 | JST SM04B-SRSS-TB(LF)(SN) | C160404 | Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal | JST "SH connector" catalogue, current, 4 pages (PC board layout, side entry type, note 1; header drawing p. 3); https://www.jst-mfg.com/product/pdf/eng/eSH.pdf; ea3071ca5ee5. Second document: the older 2-page edition LCSC links, same layout; 27aaa74dc8ee. JST's "Handling Precautions for Terminals and Connectors": not obtained. Pin order: SparkFun Qwiic page (https://www.sparkfun.com/qwiic; 9e95c7ac2aa0), SparkFun Eagle library `SparkFun-Connectors.lbr` (b21f49d64be1), Qwiic cable drawing ACCA-1571, 2017-02-23 (bf5a91ad8ebd), Adafruit STEMMA QT specs (96d47937ccb0) | JST: signal land 0.6 ±0.05 wide, 1.55 long, pitch 1.0 ±0.05; reinforcement land 1.2 ±0.1 x 1.8 ±0.1; 0.7 ±0.1 from the last signal land's centre to the reinforcement land's inner edge; 3.875 between the two rows along the insertion direction. Board: 0.60, 1.55, 1.00, 1.2 x 1.8, 0.7, 3.875: equal. View: "viewed from the connector mounting surface", a top view, No. 1 circuit at the left; board is the same view turned by 180°, not mirrored | CONN-SMD_4P-P1.00_SM04B-SRSS-TB-LF-SN: all six pads agree in position and size after an origin shift of 0.0625 mm; offset 0.001, overlap 1.00 | pad 1 GND, 2 +3V3_QWIIC, 3 /QWIIC_SDA (IO19), 4 /QWIIC_SCL (IO20), MP on GND: the Qwiic order by SparkFun's own footprint and symbol and JST's drawing | 1.88 / 2.26 (signal land 0.6 x 1.55); 3.15 / 3.78 (reinforcement land) | identical (footprint, position, rotation, nets) | **verified** ("Land pattern equals JST's and JLCPCB's; orientation and Qwiic pin order verified from primary sources; not yet tried with a Qwiic device") | land pattern assembled on both 1.0 boards; pin order: no hardware proof (no Qwiic device was ever plugged in on 1.0) |

### 1.4 Display (source: `display.md`; J5 also `blind-j5.md`; JLCPCB fit also `blind-cpl.md`)

`display.md`: "Nothing in this slice is proven by hardware".

| Refs | Part (maker, MPN) | LCSC | Footprint on the board | Sources | Land pattern: maker against measured; view and mirroring | JLCPCB's footprint | Pin function check | Paste 0.12 / 0.10 | Against revision 1.0 | Verdict | Evidence class (pinout/orientation) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| J5 | Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF | C3249999 | climasense:Kinghelm_KH-FPC0.5-H2.0SMT-24P-QCHF_1x24-1MP_P0.50mm | Kinghelm customer drawing 8.01A0-C, revision L, 2019-01-16, one sheet; https://datasheet.lcsc.com/datasheet/pdf/2e1efaabd2d3a1b6acc9b70b33942154.pdf?productCode=C3249999; 2c3a327b19a8. Second document: none found. Panel side: Good Display GDEY0213B74 specification, revision 1.0, 2021-03-17, pages 7, 8, 29 (be295bc1ee7b) | Kinghelm: signal pad 0.25 ±0.03 x 1.30, pitch 0.50 ±0.05, span pad 1 to 24 11.50 ±0.05, holding pads 1.60 x 2.80 (±0.10), inner edges 13.90, outer edges 17.10, 1.03 from the front end of the signal pads to the rear edge of the holding pads; paste and mask not given. Board: equal in every one of these; paste = pad; mask opening = pad (0.25 mm web). View: the recommended layout is a view onto the board from the component side (tails up, opening down); pattern symmetric, so mirroring could only swap the pin 1 end; "REFER PIN" triangle at the left, board pad 1 at local x = -5.75, the left: same end (`display.md` and `blind-j5.md` agree; the drawing itself numbers no pins) | FPC-SMD_24P-P0.50_KH-FPC0.5-H2.0SMT-24P-QCHF: after an origin shift of 1.125 mm all 24 signal pads agree to 0.0001 mm and carry the same numbers; holding pads differ by 0.01 mm; no rotation, pad 1 at the same end; offset 0.010, overlap 1.00 | all 24 pads carry the panel pin's function by the specification's pin table (p. 8) and reference circuit (p. 29), in both reports; `blind-j5.md`: through the fold panel pin N arrives on pad N, offset 0.05 mm; contacts on both sides | 0.87 (pad file 0.874) / 1.05 (signal pad 0.25 x 1.30); holding pads 4.2 / 5.1 | new | "land pattern, pin 1 end and contact side verified against maker and JLCPCB; soldering and the fit of the real tail can only be shown on a board. [X]": **verified** for the first three; **not verified**: soldering at 0.5 mm pitch and the fit of the real tail (B3) | no hardware proof (new) |
| Q1 | Vishay SI1308EDL-T1-GE3 | C469327 | Package_TO_SOT_SMD:SOT-323_SC-70 | Vishay Si1308EDL datasheet, document 63399, S14-1997-Rev. C, 06-Oct-14, page 1; https://www.vishay.com/docs/63399/si1308edl.pdf; a86d6f766f25. Second documents, in the same file: package drawing SC-70 3 leads 71153 (p. 7), AN813 71236 (p. 8), AN826 72601, 21-Jan-08, "Recommended minimum pads" (p. 10) | Vishay AN826: pad 0.648 along the lead x 0.622 across, pitch pads 1 to 2 1.308, row centre to row centre 1.79, outer extent 2.438, inner gap 1.142. Board: 0.925 x 0.45 (narrower than Vishay's minimum; lead 0.25 to 0.40 wide is covered), 1.30, 1.775, 2.70, 0.85. View: Vishay's package drawing and AN813 figure are top views; board the same, no mirror | SOT-323_L2.0-W1.3-P1.30-LS2.1-BR: pad 0.90 x 0.80, pitch 1.30, rows 1.60; turned by 180° from KiCad's, no mirror (placement file 0 where KiCad has 180); offset 0.087, overlap 0.89 | pad 1 gate (/EPD_GDR), 2 source (/EPD_RESE), 3 drain (/EPD_SW): maker, board and JLCPCB's symbol agree | 1.23 / 1.47 (0.925 x 0.45, rounded) | new | **verified, deviation noted** ("pinout and orientation verified three ways; pads functional"; C: pads 0.45 mm wide against Vishay's recommended minimum 0.62 mm) | no hardware proof (new) |
| D2, D3, D4 | onsemi MBR0530T1G | C82046 | Diode_SMD:D_SOD-123 | onsemi MBR0530T1/D, Rev. 9, October 2024, page 4: case outline SOD-123, case 425, issue H, 29 Feb 2024 (98ASB42927B), "recommended mounting footprint"; https://www.onsemi.com/pdf/datasheet/mbr0530t1-d.pdf; 41ede813197e. Second document: onsemi Soldering and Mounting Techniques Reference Manual SOLDERRM/D (general; 0e4f1aad…). LCSC's copy is Rev. 8, December 2014 | onsemi case 425: pad 0.91 along the lead x 1.22 across, centres 3.27. Board: 0.90 x 1.20, 3.30 (equal within 0.03). View: top view, cathode band at pin 1 on the left; KiCad pad 1 at local x = -1.65, named K | SOD-123_L2.7-W1.6-LS3.7-RD-1: pad 1.20 x 0.95, centres 3.40, pad 1 at -1.70, symbol pin 1 "C"; no rotation against KiCad's (file: D2 270, D3 90, D4 180); offset 0.050, overlap 0.79 | pad 1 cathode, pad 2 anode. D2: K on /EPD_VGH, A on /EPD_SW; D3: K on GND, A on /EPD_PUMP; D4: K on /EPD_PUMP, A on /EPD_VGL: all three right against Good Display's and Solomon's circuits | 2.05 / 2.47 | new | **verified** | no hardware proof (new) |
| L2 | Sunlord SWPA4030S470MT | C54731 | Inductor_SMD:L_Sunlord_SWPA4030S | Sunlord "Wire Wound SMD Power Inductors - SWPA Series", revised 2023/06/01, 20 scanned pages, p. 2 (dimensions, land pattern), p. 8 (SWPA4030S table); LCSC's datasheet link for C54731 (URL not stated); 435da2e32ce6. Same series datasheet revised 2019/04/01 with searchable text (ba3a26d8…). Second document: none found | Sunlord (a 1.9, b 1.1, c 3.7, "typ."): pad 1.1 x 3.7, gap 1.9. Board: 1.1 x 3.7, gap 1.9 (centres ±1.5): equal. View: datasheet's terminal drawing is a bottom view; symmetric, no polarity | IND-SMD_L4.0-W4.0_SLS3DXX: pad 1.2 x 4.0, gap 1.85 (centres ±1.524); offset 0.024, overlap 1.00 | no polarity; pad 1 on +3V3, pad 2 on /EPD_SW | 3.5 / 4.2 | new | **verified** | no hardware proof (new) |

### 1.5 Switches and LED (source: `switch-led.md`; JLCPCB fit also `blind-cpl.md`)

| Refs | Part (maker, MPN) | LCSC | Footprint on the board | Sources | Land pattern: maker against measured; view and mirroring | JLCPCB's footprint | Pin function check | Paste 0.12 / 0.10 | Against revision 1.0 | Verdict | Evidence class (pinout/orientation) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SW1, SW2 | Alps Alpine SKRTLAE010 | C110293 | climasense:Alps_SKRTLAE010_SidePush | Alps Alpine catalogue "TACT Switch Surface Mount Type, 4.5x3.4mm Side Push, SKRT Series", Update 2510, drawing No. 1 (page 1); https://tech.alpsalpine.com/cms.media/product_catalog_ta_02_skrt_en_01ec237785.pdf; 3ad21dbfcd71. Second document: product specification KRT-701, product No. SKRTLAE010, "For reference", 2017-07, 6 pages; https://tech.alpsalpine.com/cms.media/product_spec_skrtlae010_en_1db35b7ed3.pdf; e7f14671f396. Third: Alps' 3D model `SKRTLA.STEP`, 2010-12-02 (76e422e19538). Alps' formal product drawing: not obtained (members only) | Alps: boss holes 2 x 0.9, 4.25 apart; outer terminal pads 0.75 wide (0.85 to 1.60 from the centre line), middle pad 0.6; terminal pads to 1.8 behind the boss line, drawn from the line; holding pads 1.3 x 0.9 (1.20 to 2.50 across, -1.50 to -0.60 along); prohibited area 2.0 x 1.2; paste thickness 0.10 to 0.15 mm, no aperture drawing. Board: holes 2 x 0.90 unplated at ±2.125; outer pads 0.625 wide (0.850 to 1.475), deliberately narrower (B1); middle 0.60; terminal pads 0.07 to 1.80 (1.73 long); holding pads 1.30 x 0.85 (-1.50 to -0.65), deliberately 0.05 shorter; rule area exactly on the prohibited area; paste = pads; mask opening = pad. View: "Viewed from switch mounting face", a top view; pattern symmetric and terminals 1 and 3 one node, so a mirrored reading gives the same footprint | KEY-SMD_SKRTLAE010: holes 2 x 0.90 at ±2.125, landing exactly on the board's (0.000); outer pads 0.75 (0.85 to 1.60); middle 0.60 drawn 0.015 off centre; terminal pads 0 to 1.80; holding pads 1.30 x 0.90; origin 0.075 mm in front of the boss line; same orientation as the board's at rotation 0; offset 0.072, overlap 0.98 | outer pads (terminals 1 and 3, joined inside) on /EN (SW1) and /BOOT (SW2); middle pad (terminal 2) on GND; frame legs on GND; bosses in unplated holes: right. Frame is insulated from the terminals (spec 6.2, 6.3) | 1.91 / 2.30 (outer terminal 0.625 x 1.73); 1.86 / 2.23 (middle 0.60 x 1.73); 2.14 / 2.57 (holding pad 1.30 x 0.85) | new part and new footprint (1.0: XKB TS-1187A, top push); nets as on 1.0 (/EN, /BOOT, GND) | **verified, deviation noted** ("Pinout, orientation, hole pattern, keep-out: verified ... Land pattern: two deliberate deviations; the holding-pad one is without consequence, the terminal-pad one leaves the outer terminals 0.025 mm wider than their pads (B1). Mechanical position: ... its tolerance band is wider than assumed (B3)") | no hardware proof (new) for footprint, hole pattern, soldering, mechanical position; the circuit on these nets works on revision 1.0's board 1 |
| D1 | Everlight 19-337/R6GHBHC-A01/2T | C264519 | climasense:LED_RGB_Everlight_19-337_1.6x1.6mm | Everlight datasheet "19-337/R6GHBHC-A01/2T", issue No. DSE-0002657 Rev. 4, release 2013-05-21, 13 pages, pages 3, 4, 9 ("Recommend soldering pad"), 12; https://en.everlight.com/wp-content/plugins/ItemRelationship/product_files/pdf/19-337-R6GHBHC-A01-2T.pdf; 20990b41beab. Second document: none found | Everlight: corner pads 0.55 ±0.15 x 0.4 ±0.2, centres ±0.675 / ±0.725; middle pads 0.7 ±0.2 x 0.5 ±0.1, centres ±0.75 / 0; 0.275 ±0.1 between middle and corner pad; "Suggested pad dimension is just for reference only"; paste not given. Board: 0.55 x 0.40 at ±0.675 / ±0.725; 0.70 x 0.50 at ±0.75 / 0; gap 0.275: agree; paste = pads; mask opening = pad. View: "Recommend soldering pad" is numbered like the top view (1 top left), a top view; board pad 1 at local -0.675 / -0.725 (top left): no mirroring | LED-ARRAY-SMD_6P-L1.6-W1.6-TL: sizes equal; corner pads at ±0.700 / ±0.725 (0.025 further out); pad 1 top left; offset 0.025, overlap 0.95 | pad 1 blue cathode to R11 100 Ω to /LED_B (IO23); 2 red cathode to R9 330 Ω to /LED_R (IO22); 3 green cathode to R10 100 Ω to /LED_G (IO21); 4, 5, 6 anodes on +3V3: all right; same nets per pad as 1.0 | 0.96 / 1.16 (corner pad 0.55 x 0.40); 1.22 / 1.46 (middle pad 0.70 x 0.50) | identical footprint file (apart from uuids), nets per pad, resistors, module pins; the position on the board and the rotation are new | **verified** ("maker, board and JLCPCB agree ... and revision 1.0's board 1 proves the function") | proven on revision 1.0's board 1 ("red, green, blue, white in order") |

### 1.6 Capacitors (source: `power.md`; display-side notes from `display.md`; JLCPCB fit `blind-cpl.md`)

`power.md` gives no verdict word for the passives, only table verdicts ("inside", "agrees") and the
sentence "every LCSC number is the manufacturer part number in the BOM, in the package of the footprint,
and in stock ... no capacitor is used above its rated voltage". The Verdict cells quote the table
verdict; "inside" is entered as verified, a stated excess as deviation noted. Samsung's table values are
a = gap, b = land length, c = land width. All two-pad parts: symmetric, no polarity, no view question.

| Refs | Part (maker, MPN) | LCSC | Footprint on the board | Sources | Land pattern: maker against measured | JLCPCB's footprint | Pin function check | Paste 0.12 / 0.10 | Against revision 1.0 | Verdict | Evidence class (pinout/orientation) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C1, C5, C9 | Samsung Electro-Mechanics CL21A106KAYNNNE (10 µF ±10 % 25 V X5R, 2.00 x 1.25 x 1.25 ±0.20) | C15850 | Capacitor_SMD:C_0805_2012Metric | Samsung specification sheet, 2025-11-13, section 5-4 "Land Dimension", table "Reflow Footprint"; form post to https://product.samsungsem.com/part/download.do; f0fc85a253cc. Bias data: product page `https://product.samsungsem.com/mlcc/<part>.do` (137ee669…). Second document: Samsung MLCC catalogue, November 2015, as linked by LCSC (general rule only, p. 76); 96baebe4bd0c | Samsung (±0.20 part): a 0.83-0.93 / b 0.91-1.01 / c 1.35-1.45. Board: 0.90 / 1.00 / 1.45: inside | C0805: a 0.59 / b 1.41 / c 1.35; offset 0.050, overlap 0.93 | no polarity; C1 on +5V at U2's input, C5 on +3V3 at the module, C9 on +3V3_SENS at U6 | not under 0.5 mm; power: at least 2.04 / at least 2.45; display: 2.37 / 2.85 | identical | "inside": **verified** | no polarity; footprint and part soldered on revision 1.0's board 1 |
| C2 | Samsung CL21A226MAQNNNE (22 µF ±20 % 25 V X5R, x 1.25 ±0.15) | C45783 | as C15850 | Samsung specification sheet, 2024-05-09; 5cdb985c64fd; product page 550b4697…; otherwise as C15850 | Samsung (±0.15 part): a 0.81-0.91 / b 0.90-1.00 / c 1.30-1.40. Board: 0.90 / 1.00 / 1.45: inside, width 0.05 over | as C15850 | no polarity; +3V3 at the converter's output | as C15850 | identical | "inside (width 0.05 over for the ±0.15 parts)": **verified, deviation noted** (land width 0.05 over Samsung's maximum); C: part is "NRND" at Samsung | as C15850 |
| C25, C26 | Samsung CL21A475KAQNNNE (4.7 µF ±10 % 25 V X5R, x 1.25 ±0.15) | C1779 | as C15850 | Samsung specification sheet, 2024-05-09; 1b6b7e1910ad; product page cd7a874e…; otherwise as C15850 | as C45783 | as C15850 | no polarity; C25 on +3V3 at L2's input, C26 between /EPD_SW and /EPD_PUMP (as the reference's 4.7 µF/25 V; about 20.5 V across it, 82 % of its rating) | as C15850 | new (C25, C26); pads identical to revision 1.0's 0805 | as C45783 without the NRND note: **verified, deviation noted** (land width 0.05 over Samsung's maximum) | no polarity; footprint type soldered on 1.0; these two parts and their circuit: no hardware proof (new) |
| C3, C15, C17, C18, C19, C20, C21, C22, C23, C24, C27, C28 | Samsung CL10A105KB8NNNC (1 µF ±10 % 50 V X5R, 1.60 x 0.80 x 0.80 ±0.10) | C15849 | Capacitor_SMD:C_0603_1608Metric | Samsung specification sheet, 2024-05-09; c745b341e901; product page 4e9e55e7…; second document as C15850 | Samsung (±0.10 part): a 0.63-0.73 / b 0.71-0.81 / c 0.80-0.90. Board: 0.65 / 0.90 / 0.95: gap inside; land 0.09 longer and 0.05 wider than the maximum (overall 2.45 against 2.05-2.35) | C0603: a 0.60 / b 0.80 / c 0.90; offset 0.075, overlap 0.97 | no polarity; C3, C15 on +5V at U3 and U9; C17 +3V3 (VCI/VDDIO); C18 /EPD_VDD; C19 VSH1; C20 VSH2; C21 VSL; C22, C27 VGH; C23, C28 VGL; C24 VCOM; Good Display's "X5R/X7R, voltage rating >= 25 V" met | not under 0.5 mm; power: at least 2.04 / at least 2.45; display: 1.83 / 2.19 (the two disagree, section 6 item 3) | changed: C3, C15 were 0402 CL05A105KA5NQNC; new: C17-C24, C27, C28; the 0603 footprint is not on 1.0 | "gap inside; land 0.09 longer and 0.05 wider than the maximum": **verified, deviation noted** (KiCad's IPC-nominal land larger than Samsung's reflow table) | no polarity; no hardware proof (new footprint, new or changed parts) |
| C4, C7, C11, C12 | Samsung CL05A105KA5NQNC (1 µF ±10 % 25 V X5R, 1.00 x 0.50 x 0.50 ±0.10) | C52923 | Capacitor_SMD:C_0402_1005Metric | Samsung specification sheet, 2024-05-09; b36270014c92; product page 621cf902…; second document as C15850 | Samsung (±0.10 part): a 0.38-0.46 / b 0.50-0.58 / c 0.56-0.64. Board: 0.40 / 0.56 / 0.62: inside | C0402: a 0.34 / b 0.50 / c 0.54; offset 0.060, overlap 0.94 | no polarity; C7 on /EN (with R6), C11 on /SGP_VDD, C12 at the SGP41's VDDH; C4: net not stated | power: 1.30 / 1.56 (0.56 x 0.62); display gives "0402" as 1.16 / 1.40 (section 6 item 3) | identical | "inside": **verified** | no polarity; footprint and part soldered on revision 1.0's board 1 |
| C6, C8, C10, C13, C14 | Samsung CL05B104KO5NNNC (100 nF ±10 % 16 V X7R, x 0.50 ±0.05) | C1525 | as C52923 | Samsung specification sheet, 2024-04-09; 4f5a2dcf3dcb; product page d1807619…; otherwise as C52923 | Samsung (±0.05 part): a 0.36-0.44 / b 0.49-0.57 / c 0.51-0.59. Board: 0.40 / 0.56 / 0.62: inside, width 0.03 over | as C52923 | no polarity; C6 at the module's 3V3 pin, C8 at the SHT45, C10 at the SCD41, C13 and C14 at the BMP580 | as C52923 | identical | "inside; width 0.01-0.03 over for the two tighter parts": **verified, deviation noted** (land width 0.03 over Samsung's maximum) | as C52923 |
| C16 | Samsung CL05A225MQ5NSNC (2.2 µF ±20 % 6.3 V X5R, x 0.50 ±0.07) | C12530 | as C52923 | Samsung specification sheet, 2024-09-06; e1a5b5964799; product page b39adfc2…; otherwise as C52923 | Samsung (±0.07 part): a 0.37-0.45 / b 0.49-0.57 / c 0.53-0.61. Board: 0.40 / 0.56 / 0.62: inside, width 0.01 over | as C52923 | no polarity; the only capacitor on +3V3_QWIIC (U9's output), at 52 % of its rated voltage | as C52923 | identical (the Qwiic supply was never switched on and measured on 1.0) | as C1525 with 0.01 over: **verified, deviation noted**; B3: 0.90 µF effective against TI's minimum of 0.47 µF | no polarity; footprint and part soldered on 1.0; function on the rail: no hardware proof |

### 1.7 Resistors (source: `power.md`; R18-R21 also `display.md`; JLCPCB fit `blind-cpl.md`)

All: symmetric, no polarity. Ratings: UNI-ROYAL 0402 1/16 W at 70 °C, 50 V working, -55…155 °C; Yageo
AC0402 1/16 W, 50 V. Loads: R9 about 5 mW, R19 a few mW (`display.md`: about 2 mW typical), all others
below 2 mW.

| Refs | Part (maker, MPN) | LCSC | Footprint on the board | Sources | Land pattern: maker against measured | JLCPCB's footprint | Pin function check | Paste 0.12 / 0.10 | Against revision 1.0 | Verdict | Evidence class (pinout/orientation) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R1, R2 | UNI-ROYAL 0402WGF5101TCE (5.1 kΩ 1 % 1/16 W) | C25905 | Resistor_SMD:R_0402_1005Metric | UNI-ROYAL "Thick Film Chip Resistors" data sheet V.3, 2019-02-12 (LCSC's copy; URL not stated), section 2.4.3 (part number code), section 8 "Recommend the size of welding plate"; 11cd644d5d8a. Second document: not stated; the maker's current document from its own site: not obtained | UNI-ROYAL: gap 0.50 ±0.05, pad length 0.45 ±0.05, pad width 0.5 ±0.05, overall 1.4 ±0.05. Board: 0.48 / 0.54 / 0.64 / 1.56: gap agrees; +0.04, +0.09, +0.11 over UNI-ROYAL's maximum; matches Yageo's 0.5 / 0.5 / 0.6 / 1.5 | R0402: gap 0.30, pad 0.566 x 0.54, overall 1.43; offset 0.077, overlap 0.84 | no polarity; CC1 and CC2 each to ground | 1.29 / 1.55 (0.54 x 0.64; power); display gives "0402" as 1.16 / 1.40 (section 6 item 3) | identical | C: "0402 resistor lands are larger than UNI-ROYAL's ... they match Yageo's. Proven on 1.0": **verified, deviation noted** | no polarity; footprint and part soldered on revision 1.0's board 1 |
| R3 | UNI-ROYAL 0402WGF6802TCE (68 kΩ 1 %) | C36871 | as C25905 | as C25905 | as C25905 | as C25905 | upper feedback resistor: with R4 gives 3.320 V | as C25905 | identical | as C25905 | as C25905 |
| R4 | UNI-ROYAL 0402WGF1502TCE (15 kΩ 1 %) | C25756 | as C25905 | as C25905 | as C25905 | as C25905 | lower feedback resistor (TI: "must not be higher than 100 kΩ") | as C25905 | identical | as C25905 | as C25905 |
| R5, R15, R20, R21 | UNI-ROYAL 0402WGF1003TCE (100 kΩ 1 %) | C25741 | as C25905 | as C25905 | as C25905 | as C25905 | R5 /SENS_EN to +3V3 (sensor rail on in reset); R15 /QWIIC_EN to GND (Qwiic rail off in reset); R20 CS# and R21 RES# to +3V3 (not in either display reference: "additions, harmless") | as C25905 | R5, R15 identical; R20, R21 new | as C25905 | R5, R15 as C25905; R20, R21: no hardware proof (new) |
| R6, R7, R8 | UNI-ROYAL 0402WGF1002TCE (10 kΩ 1 %) | C25744 | as C25905 | as C25905 | as C25905 | as C25905 | R6 /EN to +3V3 (with C7 1 µF: Espressif's RC); R7 /BOOT to +3V3; R8 IO8 to +3V3 | as C25905 | identical | as C25905 | as C25905 |
| R9 | UNI-ROYAL 0402WGF3300TCE (330 Ω 1 %) | C25104 | as C25905 | as C25905 | as C25905 | as C25905 | red LED series resistor (D1 pad 2 to /LED_R) | as C25905 | identical | as C25905 | as C25905 |
| R10, R11 | UNI-ROYAL 0402WGF1000TCE (100 Ω 1 %) | C25076 | as C25905 | as C25905 | as C25905 | as C25905 | R10 green, R11 blue LED series resistor | as C25905 | identical | as C25905 | as C25905 |
| R12, R13, R16, R17, R22 | UNI-ROYAL 0402WGF4701TCE (4.7 kΩ 1 %) | C25900 | as C25905 | as C25905 | as C25905 | as C25905 | R12 SDA and R13 SCL to +3V3_SENS; R16, R17 Qwiic pull-ups to +3V3_QWIIC; R22 /BOARD_ID (IO2) to 0 V | as C25905 | R12, R13, R16, R17 identical; R22 new | as C25905 | R12-R17 as C25905; R22: no hardware proof (new) |
| R14 | UNI-ROYAL 0402WGF470KTCE (4.7 Ω 1 %, ±200 ppm/K) | C25121 | as C25905 | as C25905; the value code: section 2.4.3, 11th code "K = 10⁻²", so 470 x 10⁻² Ω; LCSC and JLCPCB both list 4.7 Ω | as C25905 | as C25905 | 4.7 Ω from +3V3_SENS to the SGP41's VDD, as Sensirion's figure 6; "The schematic's 4.7 Ω is what is ordered" | as C25905 | identical | as C25905 | as C25905 |
| R18 | UNI-ROYAL 0402WGF1004TCE (1 MΩ 1 %) | C26083 | as C25905 | as C25905 | as C25905 | as C25905 | /EPD_GDR to GND, as Good Display's R1 1 M | as C25905 | new (same footprint) | as C25905 | no hardware proof (new); footprint type soldered on 1.0 |
| R19 | Yageo AC0402FR-072R2L (2.2 Ω 1 % 1/16 W, ±200 ppm/K) | C226973 | as C25905 | Yageo AC series product specification V.11, 2023-11-17 (LCSC's copy); a601b4c4d33a. Second document: Yageo "Chip resistors mounting" V.10, 2018-02-13, table 1 (reflow), Octopart-hosted copy; 591634ace247 (`power.md`; `display.md` says of the same sheet "not fetched") | Yageo: gap 0.5, pad length 0.5, pad width 0.6, overall 1.5. Board: 0.48 / 0.54 / 0.64 / 1.56: "they match Yageo's" | as C25905 | /EPD_RESE to GND, as both references' 2.2 Ω, 1 %, >= 0.05 W | as C25905 | new; the only Yageo part | board lands "match Yageo's (0.5 × 0.6, overall 1.5)": **verified** | no hardware proof (new); footprint type soldered on 1.0 |

---

## 2. Findings by priority as the checkers ranked them

The three blind derivations did not rank their results; their findings are listed first as "unranked".

| Priority | Part or topic | Finding | Report |
|---|---|---|---|
| unranked | U3, U9 placement rotation | "U3 and U9 (TLV75533PDBVR, C404027) do NOT fit: the file's rotation is 90 degrees off." Fix given: U3 rotation 90 (file: 180), U9 rotation 270 (file: 0), positions unchanged. Not verified by the checker: that JLCPCB's placement really uses this EasyEDA drawing; "If an earlier order placed this part correctly with the same correction, JLCPCB's library differs from this data; ask for the placement preview." The other 70 of 72 parts fit; rotation sense counter-clockwise; no two-pad passive turned by 180 degrees. | blind-cpl |
| unranked | U8 BMP580 | Blind derivation agrees with the board on all ten positions, numbers, nets and land sizes; not mirrored; address 0x47. Its own remark: with 0 µm mask expansion "I would give these ten pads 20-50 um of mask expansion ... or confirm that the fab enlarges the openings". | blind-bmp580 |
| unranked | J5 and the panel's tail | Panel pin N arrives on pad N through the fold (offset 0.05 mm); all 24 nets consistent; contacts on both faces. Not established: the tail's contact face (read from a raster drawing; does not decide the outcome), an unlabelled hatched patch 6.77 mm wide beside the tail (on the board at y 24.4..31.2, x 71.7..77.1), the minimum bend radius. | blind-j5 |
| A | U8 BMP580 solder mask against Bosch | Ten mask openings equal to the lands (0.2 mm dams, zero clearance) where Bosch's BMP581 datasheet rev 1.13 (same package) recommends no solder mask under the sensor and draws a 2.2 x 2.2 mm square. The part failed on one of two 1.0 boards and the mask is the remaining deviation; the checker cannot show the mask caused it. Fix given: one 2.2 x 2.2 mm opening (silkscreen marks then move), or per-pad openings 0.05 mm larger per side. | sensors A1 (same facts in blind-bmp580) |
| A | U8 BMP580 mask dam at JLCPCB | With 1:1 openings and 0.20 mm between 0.30 mm lands JLCPCB's pages allow three outcomes: kept 1:1; enlarged 0.05 mm per side (dam 0.10 mm, exactly the published minimum); dam dropped, one gang opening. Fix given: a PCB remark and a check of the `ts` layer of the production file at U8, U5, U2, J5. | jlcpcb A2 |
| A | U8 BMP580 paste release | Area ratio 0.650 on a 0.12 mm stencil, 0.780 on 0.10 mm, against the usual 0.66 (IPC-7525, from memory); the JLCPCB assembly remark asks for no stencil thickness and the thickness JLCPCB uses is not known. Fix given: ask for 0.10 mm in the assembly remark and ask which thickness the 1.0 order had. | sensors A2 (ratios confirmed by blind-bmp580) |
| A | Stencil is not made from the paste layer | "Stencil data is not generated directly from customer-provided Gerber files"; apertures are not identical to pad sizes; thickness is not published and cannot be chosen in the PCBA form. Anything the BMP580 depends on must go into the PCBA remark or the paid option "User-specified stencil file(Gerber)". | jlcpcb A3 |
| A | Edge rails | Standard PCBA needs 70 x 70 mm: calculated panel 103 x 70 mm with two rails of 18 mm on the long edges, the edges J1 and the switches hang over; default joint is a V-cut, which does not fit (copper 0.3 mm from the edge against 0.4 mm; edge tolerance ±0.4 mm). Fix given: keep the remark asking for routed rails with mouse bites and no tab at x 25 to 39 mm and at J1; tick Confirm Production File and check the `ko` and `vcut` layers; or draw the panel oneself. | jlcpcb A1 |
| B | Overhang and rails (same topic, ranked B) | The remark in `ordering.md` should stay, but for another reason than it gives: a rail cannot press the buttons (button's lowest point 0.7 mm above the board); the reason is the holding pads' copper 0.33 mm from the top edge against 0.4 mm for a V-cut. Mouse-bite stubs must not sit at x 25 to 39 mm. Economic assembly would not suit; keep Standard. | switch-led B4 |
| B | U8 silkscreen corner marks | Inner edge 1.035 mm from centre, package 2.0 ± 0.1: a mark can lie under a package corner, and one crosses the +3V3_SENS track. Move to at least 1.25 mm or drop them. | sensors B1 |
| B | U6 SCD41 lands | Lands are KiCad's (1.9 x 0.85 at 4.15), not Sensirion's (1.5 x 0.8 at 4.0); soldered cleanly on both 1.0 boards; the checker would not change them; no repository document mentions the deviation. | sensors B2 |
| B | U6 SCD41 paste balance | Pads now 56 % (Sensirion 57 %), centre pad 64 % against Sensirion's 56 %: 13 % more paste than Sensirion's stencil; new and unproven. Sensirion's drawing would be four apertures 1.8 x 1.8 at ±1.25. | sensors B3 |
| B | U6 SCD41 reflow | May be reflowed once only, at 245 °C peak for 30 s; hot-air rework of a neighbour counts against that. Worth one sentence in the assembly remark. JLCPCB publishes three figures for the standard profile (240 ±5 °C, about 245 ±5 °C, maximum 260 °C); expect the hold described in `ordering.md` again. | sensors B4, jlcpcb B9 |
| B | Sensirion parts: mask | Sensirion asks for non-solder-mask-defined pads (SGP41) and draws them so (SCD41); the board's openings equal the lands everywhere. Same as 1.0, where all six Sensirion parts soldered. | sensors B5 |
| B | Hot-plug peak on +5V | Still unmeasured against the 6.0 V absolute maximum of U3 and U9; U1's VBUS clamp starts at 6 V at the earliest and sits before the fuse; only ceramics on +5V (12 µF at 0 V falling to 6.3 µF at 5 V). Measure on a 1.0 board (TP1) before ordering; a remedy would be a board change. | power B1 |
| B | L1 land pattern | Board pads 1.25 x 2.20, gap 0.90 against Murata's 0.8 x 2.0, gap 1.2; copper and paste area 1.68 times Murata's. Keep: same footprint and part on both 1.0 boards. | power B2 |
| B | C16 on +3V3_QWIIC | The only capacitor on U9's output keeps 0.90 µF at 3.3 V (typical), about 0.61 µF worst, against TI's 0.47 µF minimum. Works by the numbers; never switched on and measured on 1.0. | power B3 |
| B | Reverse current through U3 | At every unplug +3V3_SENS (about 8.8 µF effective) stays up while +5V is emptied; TI limits OUT to IN + 0.3 V and gives no allowed current. Same on 1.0; no fix proposed (TI's remedy is a Schottky diode from OUT to IN). | power B4 |
| B | C3, C15 at the regulator inputs | 0.656 µF typical at 5 V, 0.50 µF worst, against TI's 0.47 µF; C1 is on the same net 12 mm from U9 and 38 mm from U3. Better than 1.0's 0402 parts (0.55 µF). | power B5 |
| B | Antenna | The board deviates from Espressif's placement guidance (antenna over the board, feed-point side 8 mm from the edge instead of 2 mm), identical on 1.0 where Wi-Fi works; new on 2.0: the e-paper panel and its conductive backing 6.2 mm from the antenna area, inside the 15 mm zone. Can cost range; compare RSSI with and without the panel on the first board. | mcu-connectors B1 |
| B | J1 footprint and shell slots | KiCad's footprint follows HRO's 2018 drawing; against the 2020 drawing the front shell slots are 0.6 x 1.2 instead of 0.60 x 1.40 (play 0.4 instead of 0.6 mm). Assembled on both 1.0 boards; the checker would not change it before the order. JLCPCB's rules: slot 0.6 mm wide (minimum 0.5), 1.2 mm long is exactly "at least 2 times of the width"; ring 0.20 mm, inside the limits, below the 0.25 mm recommendation. | mcu-connectors B2, jlcpcb B5 |
| B | Panel always powered | VCI and VDDIO sit on +3V3 with no switch; Good Display forbids plugging with power on. No board fix; the bring-up sheet must say "USB unplugged before J5 is opened or closed". J5 is rated for 20 mating cycles. | display B1 |
| B | Capacitance on the driving rails | 1 µF / 50 V / 0603 parts on VGH, VGL, VSH1, VSL; `display.md` could not verify the repository's 0.15 µF at 20 V and 0.21 µF at 15 V from Samsung's data (`power.md` did read Samsung's curves: section 3 and section 6 item 2). Within the panel maker's reference; ripple can only be seen on a board. | display B2 |
| B | J5 against the tail's tolerances | Tail thickness 0.30 ±0.03 against 0.30 ±0.02; width 12.50 (general ±0.2) against 12.50 ±0.05; finger "0.25" against recommended 0.35 ±0.03. Nominal fit; not shown before a panel is plugged in. Blind derivation: the same two soft points; the 0.15 mm terminal still sits on a 0.25 mm finger with ±0.05 mm to spare. | display B3, blind-j5 |
| B | Boost converter peak current | Not published (no RESE threshold, no GDR level in SSD1680 Rev 0.14); every current-dependent figure rests on the assumption "peak <= 0.5 A". L2 and Q1 hold twice that. | display B4 |
| B | SW1, SW2 outer terminal pads | Pads 0.625 mm wide carry terminals 0.65 mm wide: 0.025 mm overhang when centred, no side fillet; at ±0.10 mm placement 0.525 of 0.65 mm on copper (81 %). Functional, margin below the maker's. Fix, if wanted: an added rectangle restoring Alps' width (not tried; needs a new routing run). | switch-led B1 |
| B | SW1, SW2 bosses | The "guide bosses" are sheet-metal blades (0.21 x 0.70 mm): in a 0.90 mm hole ±0.18 mm across the switch, ±0.09 mm along the push direction; they do not centre the terminals. Belongs to the part. | switch-led B2 |
| B | Button tip against the edge, printed case | Free tip between 0.73 mm outside and 0.29 mm inside the real edge in the worst case (root-sum-square 0.47 outside to 0.03 inside); the repository's "0.12 to 0.32 mm" is Alps' ±0.10 only. The case as generated can hold RESET pressed (wall 0.08 mm from the nominal tip); BOOT's tab and stop need a measurement on a real board. No board change. | switch-led B3 |
| B | D2-D4 MBR0530T1G lifecycle | onsemi's product page shows "Last Shipments" for MBR0530; jlcpcb: also for its one listed orderable part (the T1G packing; the row's name was not readable). display: the datasheet Rev. 9 lists MBR0530T1G as orderable; which code the badge belongs to could not be read. JLCPCB has 129,936. `display.md` ranked this C. | jlcpcb B1, display C |
| B | Stock and second sources | SCD41: 281 in stock (411 on 2026-11-24). LCSC has no product page for SCD41, SGP41, SHT45 and L2 (C54731); JLCPCB's own stock is the only supply shown for these four. `display.md` ranked the L2 point C. | jlcpcb B2, display C |
| B | BMP580 supply | Bosch: "available for our direct customers only"; JLCPCB lists 9,165. | jlcpcb B3 |
| B | Component body to board edge | TERMS 2.3 asks for 2.5 mm; the rails make the overhanging parts acceptable; JLCPCB may add a carrier (fixture 8.21 USD each). | jlcpcb B4 |
| B | J5 pads | 0.25 mm wide: at JLCPCB's "Minimum SMD pad: 0.25mm × 0.25mm". | jlcpcb B6 |
| B | Vias near pads | A tented via whose hole is closer than 0.35 mm to an LGA/BGA pad may end up open. Not checked against the board. | jlcpcb B7 |
| B | Narrow webs | "no areas on a PCB narrower than 2 mm after milling" applies to the bridges of the SHT45 tongue and the strips beside the 1.5 mm slots. Not measured. | jlcpcb B8 |
| C | docs | `footprints.md` still describes the BMP580 footprint as 0.25 x 0.275 mm: stale for 2.0. | sensors C1 |
| C | docs | SGP41 current in `REVIEW.md` (4.8 mA) is the 1.8 V figure; at 3.3 V 3.0 / 3.4 mA measuring, 4.2 / 4.6 mA conditioning. | sensors C2 |
| C | firmware | BMP580: interface pins must not be held high while VDDIO is off; pull-ups are on the switched rail, the firmware must not hold IO6/IO7 high while SENS_EN is off. | sensors C3 |
| C | U5 silkscreen | SHT45 silkscreen lines 0.785 mm from centre, the upper one on the ground track; same on 1.0, both boards fine. | sensors C4 |
| C | U7 | SGP41's absolute maximum supply is 3.6 V, equal to its operating maximum. | sensors C5 |
| C | 0603 lands | Longer and wider than Samsung's reflow table (0.90 against 0.71-0.81; 0.95 against 0.80-0.90); twelve parts, none on 1.0. Also noted by display (Samsung's general rule). | power C, display C |
| C | 0402 resistor lands | Larger than UNI-ROYAL's (0.54 x 0.64, overall 1.56, against 0.45 x 0.50, overall 1.40); match Yageo's; proven on 1.0. | power C |
| C | U2 pads | 0.35 mm wide against TI's 0.30, rows 1.425 against 1.48: 0.15 mm mask web, 1.38 x TI's paste volume at 0.12 mm; both 1.0 boards solder it. | power C |
| C | C2 | CL21A226MAQNNNE is "NRND" at Samsung; 4.4 million in stock at JLCPCB. | power C |
| C | U2 | No published efficiency at 3.3 V out. | power C |
| C | U2 datasheet | LCSC's linked datasheet is revision B (VIN max 6 V); TI raised it to 6.5 V in revision D. | power C |
| C | docs | `REVIEW.md` cites the USBLC6-2 datasheet as "Doc ID 11265 rev 5"; current is DS4260 rev 7; values agree. | power C |
| C | U4 supply | Fig. 9-1 shows 22 µF + 0.1 µF at the 3V3 pin; board has 10 µF + 100 nF there and 22 µF about 31 mm away. Same as 1.0. | mcu-connectors C1 |
| C | USB | No series resistor or capacitor places on D+/D-. Same as 1.0. | mcu-connectors C2 |
| C | EN line | 43.8 mm long on 2.0 (27.9 mm on 1.0); R6/C7 sit at the module pin. | mcu-connectors C3 |
| C | J1 lands | Signal lands 1.45 mm long, 0.22 mm further back at the heel and 0.53 mm at the toe than HRO's; wide lands 0.05 mm further out. | mcu-connectors C4 |
| C | J1 peg holes | 0.65 mm against HRO's 0.60 ±0.05. | mcu-connectors C5 |
| C | J1 placement correction | -1.507 mm in this file, -1.571 mm in revision 1.0's; neither aligns both lands and slots with JLCPCB's drawing. | mcu-connectors C6 |
| C | docs | `rev-2.0.md` says J2's opening lies 0.67 mm inside the edge; JST's body depth gives 0.725 mm. | mcu-connectors C7 |
| C | U4 pins | After reset IO21 to IO23 and IO18 float with inputs enabled. Harmless. | mcu-connectors C8 |
| C | SENS_EN | On IO10 (VDDPST2 domain): not controllable in deep sleep; relevant only for a battery variant. | mcu-connectors C9 |
| C | docs | `rev-2.0.md` on IO15: with default eFuses IO15 is ignored; the conclusion (safe) is right. | mcu-connectors C10 |
| C | Q1 pads | 0.45 mm wide against Vishay's recommended minimum 0.62 mm; lead covered. | display C |
| C | C26 | About 20.5 V across a 25 V part (82 %); exactly the reference. | display C |
| C | Q1 threshold | VGS(th) max 1.5 V; Solomon's reference parts 1.3 V; Good Display's own requirement met. | display C |
| C | C27, C28 | Double the capacitors on VGH and VGL against the reference; harmless as far as calculated. | display C |
| C | Copper gaps | +3V3 track 0.20 mm from D4's pad 1 (24 V across), smallest gap on any display net 0.166 mm; zone fills not measured. | display C |
| C | J5 pins | 35 V between adjacent pads (VGH, VSL) across 0.25 mm; connector rated 50 V. | display C |
| C | firmware | BUSY floats without a panel (time-out needed); read-back needs half-duplex SPI on IO3 at 2.5 MHz at most. | display C |
| C | J5 supply | One maker, 971 in stock at JLCPCB, extended part. | display C |
| C | Panel guidelines | Good Display asks for a conductive mid-frame and "MOLEX original connectors"; frame is printed plastic, J5 is Kinghelm's. Recommendations. | display C |
| C | SW pads | Terminal pads start 0.07 mm behind the boss line; Alps and JLCPCB put the front end on the line. No effect. | switch-led C |
| C | SW holding pads | 1.3 x 0.85 instead of 1.3 x 0.9 mm. | switch-led C |
| C | SW1 | Discharges C7 (1 µF) directly; Alps rates 50 mA resistive; 68 Ω or more in series would keep it inside the rating. Same circuit as 1.0. | switch-led C |
| C | SW placement | JLCPCB's origin is 0.075 mm in front of the boss line; in the placement preview the drawn holes must sit on the board's holes. | switch-led C |
| C | D1 | JLCPCB's corner pads at ±0.70 against Everlight's and the board's ±0.675. | switch-led C |
| C | D1 current | Green and blue: about 4 to 5 mA typical, under 1 mA with a part at the top of the VF range. Unchanged from 1.0. | switch-led C |
| C | SW soldering | Alps asks for 0.10 to 0.15 mm paste, two reflows at most, 260 °C for 3 s, no washing; inside JLCPCB's process as the checker assumes it. | switch-led C |
| C | X-ray | Charged automatically for SCD41 and BMP580; 10 pieces at 1.64 USD. | jlcpcb C |
| C | Feeder loading | All 36 lines pay it on Standard ("$1.53 Basic/Extend"). | jlcpcb C |
| C | Silkscreen | Over a mask opening it is removed without notice. | jlcpcb C |
| C | Rails | JLCPCB prints its own QC symbols on them. | jlcpcb C |
| C | Washing | Boards are not washed by default, no-clean paste: what the sensors need. | jlcpcb C |

---

## 3. Power figures

All from the reports as cited there. "typ" figures from Samsung are typical values read off Samsung's
curve at 25 °C; "worst" is `power.md`'s calculation (typical x (1 - tolerance) x 0.85, without ageing).

| Rail | Quantity | Value | Source as the report cites it | Report |
|---|---|---|---|---|
| VBUS | USB supply voltage | 4.75-5.25 V less the fuse's drop | [C] in the TPS62A01 table | power |
| VBUS | Capacitors on VBUS (before the fuse) | none; VBUS = J1 A4, A9, B4, B9, F1 pad 1, U1 pad 5 | [M] pad data and schematic netlist | power |
| VBUS | F1 hold / trip current at 20 °C | 0.75 A / 1.5 A; 16 V, 100 A; 0.2 s at 8 A; 0.6 W tripped | Littelfuse 1206L, p. 1, 2 | power |
| VBUS | F1 hold current against temperature | 1.14 A (-40 °C), 1.01 (-20), 0.88 (0), 0.75 (20), 0.65 (40), 0.59 (50), 0.54 (60), 0.49 (70), 0.41 A (85 °C) | Littelfuse 1206L, p. 1, 2 | power |
| VBUS to +5V | F1 resistance | 0.090 Ω minimum (new, unsoldered) to 0.290 Ω maximum one hour after reflow or a trip (R_1max, 20 °C) | Littelfuse 1206L, p. 1 | power |
| VBUS | USBLC6-2 breakdown, VBUS to GND | >= 6 V at 1 mA (minimum only); leakage 10 nA typ, 150 nA max at 5.25 V | DS4260 rev 7 table 2, p. 2 | power |
| VBUS | USBLC6-2 clamp model | V = V_BR + R_d x I; ST's example V_BR 6.1 V, R_d 0.5 Ω; ST's PSpice model BV 7.3 V at 1 mA, R_S 0.84 Ω, C_J0 40 pF; about 6.6 V (example) to 8.1 V (model) at 1 A | DS4260 section 2.1 p. 4, figure 16 p. 11; [C] | power |
| VBUS | USBLC6-2 clamping voltage | specified only I/O pin to GND, 8/20 µs: 12 V max at 1 A, 17 V max at 5 A; no VBUS-to-GND figure exists | DS4260 table 2, p. 2 | power |
| +5V | Loads on the net | U2 pins 3 and 4, U3 pin 1, U9 pin 1, TP1 | [M] | power |
| +5V | TPS62A01 VIN | absolute maximum 6.5 V (6 V until revision C); recommended 2.5-5.5 V; UVLO 2.3-2.5 V rising | SLUSEG9E tables 6.1, 6.3, p. 4; revision history p. 20 | power |
| +5V | TLV755P VIN (U3, U9) | absolute maximum 6.0 V (EN the same); recommended 1.45-5.5 V | SBVS320D tables 5.1, 5.3, p. 4 | power |
| +5V | Capacitance at 5.0 V | C1 4.97 µF, C3 0.656 µF, C15 0.656 µF: 6.28 µF typical | Samsung product-page DC-bias data | power |
| +5V | Capacitance against voltage | 12.0 µF (0 V), 11.7 (1 V), 10.6 (2 V), 9.05 (3 V), 7.55 (4 V), 6.28 (5 V), 5.75 (5.5 V), 5.27 (6 V), 4.86 (6.5 V), 4.49 (7 V), 3.86 µF (8 V); charge from 0 V: 48.1 µC at 5 V, 53.9 µC at 6 V | `S/work/power/capcurve.py` on Samsung's curves | power |
| +5V | C1 (10 µF 25 V 0805) at 5.0 V | -50.3 %: 4.97 µF typ, 3.8 µF worst | Samsung DC-bias curve | power |
| +5V | C3, C15 (1 µF 50 V 0603) at 5 V | -34.4 %: 0.656 µF typ, 0.50 µF worst (0.54 µF with Samsung's typical -8.5 % at 85 °C); TI's minimum 0.47 µF effective | Samsung curve; SBVS320D table 4-1 note 1 | power |
| +5V | Hot-plug peak | not measured on any board | - | power |
| +5V | Input current for the +3V3 load at VIN 5.0 V | at 92 %: 72 / 144 / 217 / 289 mA for 100 / 200 / 300 / 400 mA out; at 95 %: 70 / 140 / 210 / 280 mA; at 4.75 V in: x 1.053 | [C] | power |
| +5V | TPS62A01 quiescent current | 20 µA typ (DRL, not switching); shutdown 0.01 µA typ, 2 µA max | SLUSEG9E | power |
| +5V | TLV755P ground current; enable pin | 25 µA typ; EN 10 nA, on >= 1.0 V, off <= 0.3 V | SBVS320D | power, mcu-connectors |
| +3V3 | Output voltage | 3.320 V (R3 68 kΩ, R4 15 kΩ, 0.6 V reference); 3.23-3.41 V with V_FB 594-606 mV (0-125 °C) and 1 % resistors; 3.22-3.42 V with 591-609 mV | SLUSEG9E 8.2.2.1; [C] | power |
| +3V3 | TPS62A01 rating | 1 A buck; current limit high side 1.3 A min, 1.8 A typ, low side 1.8 A typ; hiccup after 32 cycles; 2.4 MHz typ; R_DS(on) 180 mΩ / 120 mΩ (DRL, 5 V); soft start 1 ms | SLUSEG9E | power |
| +3V3 | TPS62A01 efficiency, 3.3 V out | not published (curves end at 1.8 V out) | SLUSEG9E figures 8-4 to 8-7, p. 14 | power |
| +3V3 | TPS62A01 efficiency, 1.8 V out, VIN 5.0 V (DRL, PSM) | about 91.5 % at 100 mA, 92 % at 200-400 mA, 91.5 % at 500 mA, 87.5 % at 1 A (read off the typical curve, ±0.5 %) | SLUSEG9E figure 8-6, p. 14 | power |
| +3V3 | Efficiency estimate for 3.3 V out, VIN 5 V | about 95 % at 100-400 mA, "Calculated, not TI's figure"; for a budget use 92 % | [C] | power |
| +3V3 | TPS62A01 thermal | R_θJA 157.3 K/W, R_θJB 45.6, ψ_JT 4.0, ψ_JB 45.0; T_J <= 125 °C, shutdown 170 °C; about 50-70 mW at 0.3-0.4 A: +8 to +11 K | SLUSEG9E; [C] | power |
| +3V3 | Inductor ripple current | 0.47 A peak-to-peak at 5 V in, 0.58 A with -20 % inductance | [C] | power |
| +3V3 | L1 | 1.0 µH ±20 % (1 MHz); DCR 40 mΩ max; 4.7 A for -30 % inductance, 3.3 A for +40 K; 20 V; -40…125 °C including self-heating | Murata J(E)TE243A-0017D-01 p. 2 | power |
| +3V3 | C2 (22 µF 25 V 0805) at 3.3 V | -32.3 %: 14.9 µF typ, 10.1 µF worst; TI: 10 µF effective class for V_OUT >= 1.8 V, device designed for 10 µF to 47 µF | Samsung curve (120 Hz, 0.5 V rms); SLUSEG9E | power |
| +3V3 | Whole rail capacitance | 26.7 µF effective (37.8 µF nominal) per `power.md`; `display.md` uses "30 uF effective" (37.8 µF nominal) | [C] | power, display |
| +3V3 | C5 (10 µF) / C25 (4.7 µF) / C17 (1 µF 0603) at 3.3 V | 6.95 µF typ, 5.3 worst / 3.94 µF typ, 3.0 worst / 0.82 µF typ, 0.62 worst | Samsung curves | power |
| +3V3 | 1 µF 0402 (C4, C7, C11, C12) and 100 nF (C6, C8, C10, C13, C14) at 3.3 V | 0.73 µF typ, 0.56 worst; 96 nF typ, 74 nF worst (which of these sit on +3V3 and which on +3V3_SENS: per the part tables) | Samsung curves | power |
| +3V3 | Module: supply the board must deliver | 0.5 A minimum ("Current delivered by external power supply"); guidelines: 3.3 V, "no less than 500 mA" | module datasheet v1.4 Table 6-2; guidelines 1.3.2 | mcu-connectors |
| +3V3 | Module peak current, Wi-Fi TX (3.3 V, 25 °C, 100 % duty) | 382 mA (802.11b 1 Mbps, 20.5 dBm); 316 mA (11g 54 Mbps, 19.0 dBm); 295 mA (11n HT20 MCS7, 18.0 dBm); 280 mA (11n HT40 MCS7, 17.5 dBm); 251 mA (11ax MCS9, 15.5 dBm) | module datasheet v1.4, Tables 6-4 to 6-6 | mcu-connectors |
| +3V3 | Module peak current, other modes | Wi-Fi RX b/g/n HT20, n HT40, ax HE20: 78 / 82 / 78 mA; Bluetooth LE TX 19 / 9 / 0 / -16 dBm, RX: 309 / 190 / 130 / 93 / 73 mA; 802.15.4 TX 19 dBm: 302 mA | module datasheet v1.4, Tables 6-4 to 6-6 | mcu-connectors |
| +3V3 | Module capacitors | Fig. 9-1: 22 µF and 0.1 µF at the 3V3 pin; guidelines: at least 10 µF; board: C5 10 µF and C6 100 nF 3.5 mm from pad 2, C2 22 µF at the converter about 31 mm away | module datasheet Fig. 9-1; guidelines | mcu-connectors |
| +3V3 | Panel logic supply (VCI, VDDIO) | VCI 2.2-3.7 V, typical 3.0 V; absolute maximum 4.0 V in the panel specification (6.0 V in the SSD1680's) | GDEY0213B74 specification; SSD1680 Rev 0.14 | display |
| +3V3 | Panel current and energy | typical operating current 3.5 mA at VCI 3.0 V; typical power 10.5 mW; full update 3 s (about 32 mJ), fast 1.5 s, partial 0.42 s; deep sleep 1 µA typ, 5 µA max; sleep 20 µA; no maximum specified | specification page 10; [C] | display |
| +3V3 | Boost converter pulses | peak <= 0.5 A (assumption, threshold not published) for 8.5 µs; 2.1 µC and 7.0 µJ per pulse; about 1 500 pulses per second at 10.5 mW; about 70 mV per pulse on 30 µF effective | [C] | display |
| +3V3 | Status LED | red about 4.4 mA, green about 4.4 mA, blue about 5.3 mA (typical curves); green and blue under 1 mA with a part at the top of the VF range (2.7 to 3.8 V at 20 mA); absolute maximum 25 mA per chip | Everlight DSE-0002657 Rev. 4, pages 3, 4; [C] | switch-led |
| +3V3 | Small loads | pull-up current through R6/R7 when a button is pressed 0.33 mA; R5 33 µA (limit when EN above IN); IO19/IO20 during reset about 70 µA each into the Qwiic pull-ups | [C] | switch-led, power, mcu-connectors |
| +3V3_SENS | Regulator U3 (TLV75533) | 3.3 V, 500 mA; current limit 560 / 720 / 865 mA; short circuit 355 mA typ with foldback below 0.4 x V_OUT; dropout at 3.3 V 150 mV typ, 215 mV max at 500 mA; output discharge 120 Ω when disabled; OUT <= IN + 0.3 V | SBVS320D | power |
| +3V3_SENS | U3 thermal | R_θJA (DBV) 231.1 K/W JEDEC, 100.8 K/W on TI's EVM; shutdown 165 °C; dissipation at the sensor load: not stated | SBVS320D | power |
| +3V3_SENS | U3 capacitor requirement | 1 µF nominal at input and output, effective capacitance at the pin greater than 0.47 µF; output at most 200 µF | SBVS320D table 4-1 note 1 | power |
| +3V3_SENS | Capacitance on the rail | about 8.8 µF effective; C9 (10 µF) 6.95 µF typ, 5.3 worst | [C]; Samsung curve | power |
| +3V3_SENS | SCD41 | supply 2.4-5.5 V, absolute maximum 6.0 V; at 3.3 V peak 175 mA typ / 205 mA max ("sustained"); average 15 / 18 mA periodic (5 s), 3.2 / 3.5 mA low-power periodic (30 s), 0.45 / 0.5 mA single shot every 5 minutes; supply ripple without the sensor's load at most 30 mV peak-to-peak; separate LDO recommended | SCD4x datasheet 1.7 | sensors |
| +3V3_SENS | SHT45 | supply 1.08-3.6 V; pins absolute maximum VDD + 0.3 V; idle 0.08 µA typ (1.0 max at 25 °C); measuring 320 µA typ / 500 max; 2.2 µA average at one high-repeatability measurement per second; heater 60 mA typ / 100 mA max ("200 mW"), 33 / 55 mA ("110 mW"), 6 / 10 mA ("20 mW"), for 0.1 s or 1 s, at most 10 % duty | SHT4x datasheet 7.3 | sensors |
| +3V3_SENS | SGP41 | supply 1.7-3.6 V on VDD and VDDH; absolute maximum -0.3 to +3.6 V; at 3.3 V idle 34 µA typ / 105 max; conditioning 4.2 / 4.6 mA; measuring 3.0 / 3.4 mA; 20 % more for 5 ms on VDDH after either command; R14 4.7 Ω in series with VDD | SGP41 datasheet 1.0, table 2, 2.5 | sensors |
| +3V3_SENS | BMP580 | VDD 1.71-3.6 V, VDDIO 1.08-3.6 V; absolute maximum 4.3 V on both, I/O pins VDDIO + 0.3 V; peak 260 µA; standby 1.0 µA typ (25 °C); 1.3 µA at 1 Hz low power | BST-BMP580-DS004-02 | sensors |
| +3V3_SENS | Worst case and typical sum | 205 + 100 + 4.6 (5.5 for 5 ms) + 0.5 + 0.26 = 311 mA; 211 mA without the heater; typical average with the SCD41 in 5 s periodic mode 18 mA; lowest absolute maximum on the rail: SGP41, 3.6 V | makers' maxima; [C] | sensors |
| +3V3_SENS | Rail accuracy of U3 | not stated | - | - |
| +3V3_QWIIC | Regulator U9 | as U3 (same part); enable low through R15 100 kΩ in reset (<= 5 mV against 0.3 V): rail off by default; output discharged through 120 Ω | SBVS320D; [C] | power, mcu-connectors |
| +3V3_QWIIC | C16 (2.2 µF 6.3 V 0402) at 3.3 V | -59.3 %: 0.90 µF typ, 0.61 µF worst; less at small ripple (Samsung's AC-level curve: -24 % at 0.1 V rms without bias); TI's minimum 0.47 µF effective; runs at 52 % of its rated voltage | Samsung product page data; SBVS320D table 4-1 note 1 | power |
| +3V3_QWIIC | Load | external (whatever is plugged into J2); budget figure: not stated; the rail was never switched on and measured on 1.0 | - | power |
| Display rails | Driving voltages | VGH 19.5 / 20 / 20.5 V; VSH1 15 V; VSH2 5 V; VSL -15 V; VCOM -0.2 to -3 V; VDD 1.7 to 1.9 V; adjustable VGH 10 to 20 V, VSH up to 17 V, VSL down to -17 V; VGL = -VGH | SSD1680 Rev 0.14, Table 11-1 | display |
| Display rails | 1 µF 50 V 0603 at 20 V (C22, C23, C27, C28) | -84.7 %: 0.153 µF typ, 0.12 µF worst (at 22 V: -86.4 %, 0.136 µF) | Samsung curve | power |
| Display rails | 1 µF 50 V 0603 at 15 V (C19, C21) | -78.2 %: 0.218 µF typ, 0.17 µF worst | Samsung curve | power |
| Display rails | Effective capacitance per rail | VGH 0.30 µF (C22 + C27), VGL 0.30 µF (C23 + C28), VSH1 0.21 µF (C19), VSL 0.21 µF (C21): "with the repository's figures", which `display.md` could not verify from Samsung | repository figures; [X] | display |
| Display rails | Solomon's requirement | C8 (on VCOM in Solomon's figure): 0.47 or 1 µF, X7R, 25 V, "effective capacitance > 0.25 uF @ 18 V DC bias"; Good Display: "0603/0805; X5R/X7R; voltage rating >= 25 V" | SSD1680 page 43; specification page 29 | display |
| Display rails | C26 (4.7 µF 25 V 0805, pump) at 20 V | -83.8 %: 0.76 µF typ, 0.58 µF worst (5 V / 15 V / 22 V: 3.21 / 1.09 / 0.68 µF); about 20.5 V across it, 82 % of its rating | Samsung curve; [C] | power, display |
| Display rails | Capacitor voltage use | C22, C27 +20.5 V and C23, C28 about -20 V of 50 V (41 %); C19 +15 V, C21 -15 V, at most ±17 V (34 %); C20 +5 V, at most +17 V (34 % at most); C24 -0.2 to -3 V (6 %); C18 1.8 V (4 %); C17 3.3 V of 50 V (7 %), C25 3.3 V of 25 V (13 %) | SSD1680 Table 11-1; [C] | display |
| Display rails | Q1 (Si1308EDL) | VDS 30 V (sees about 21 V plus unknown overshoot, 70 %); VGS ±12 V (GDR level not published, inferred 3.3 V, 28 %); VGS(th) 0.6 to 1.5 V; RDS(on) max 0.132 / 0.144 / 0.185 Ω at 10 / 4.5 / 2.5 V; ID 1.4 A at 25 °C case, 1.1 A at 70 °C; pulsed 6 A (300 µs); 0.4 to 0.5 W | Vishay 63399 Rev. C | display |
| Display rails | D2-D4 (MBR0530) | VRRM 30 V (reverse about 20.5 V each, 68 %); IF(AV) 0.5 A; IFSM 5.5 A; VF max 0.375 V at 0.1 A, 0.43 V at 0.5 A; reverse current max 130 µA at 30 V, 20 µA at 15 V (25 °C); junction to 125 °C | onsemi MBR0530T1/D Rev. 9 | display |
| Display rails | L2 (SWPA4030S470MT) | 47 µH ±20 % at 100 kHz; DCR 0.445 Ω typ, 0.579 Ω max; Isat 0.95 A ("Max." column) / 1.00 A typ at 30 % drop; Irms 0.72 / 0.80 A at 40 K rise; self-resonance >= 8.4 MHz; references ask for 47 µH 500 mA | Sunlord SWPA series, p. 8 | display |
| Display rails | R19 (2.2 Ω sense) | 1/16 W (62.5 mW), rated voltage 0.37 V (0.17 A RMS); about 2 mW at the panel's typical power (3 %); P = 0.19 x input power at 0.5 A peak; 154 mW with pulses back to back (2.5 times its rating, a fault case); instantaneous peak 0.55 W for under a microsecond; 0.5 A in 2.2 Ω is 1.1 V on RESE | Yageo AC V.11; [C], on the assumption "peak 0.5 A" | display |
| Display rails | J5 contacts | 0.5 A per pin, 50 V; 35 V between pins 21 and 22 (70 %); 20 mating cycles | Kinghelm drawing notes | display |
| Display rails | RESE threshold, GDR high level, switching frequency | not published | SSD1680 Rev 0.14 | display |

---

## 4. JLCPCB (source: `jlcpcb.md`, pages read 2026-12-04, not logged in, nothing uploaded)

Source keys as in `jlcpcb.md`: CAP = pcb-capabilities, PCBA = pcb-assembly-capabilities, ORD =
instructions-for-ordering, HOLE, NARROW, SURF, NPTH, VIA, BGA, SMDP, MASK1, MASK2, FORM = the order
page's message table and script; the full key list with URLs and page dates is in that report.

### 4.1 PCB capabilities (2 layers, 1.6 mm, 1 oz, ENIG, green)

| Rule | JLCPCB's figure (quote) | Source | Board |
|---|---|---|---|
| Track width / spacing, 1 oz, 2 layers | "1- and 2-layer: 0.10 / 0.10 mm (4 / 4 mil)"; tolerance "±20%" | CAP | not checked here |
| Pad to track | "Min. 0.1 mm (stay well above if possible)" | CAP | |
| SMD pad to pad, different nets | "0.15mm"; "Minimum SMD pad: 0.25mm × 0.25mm" | CAP | BMP580 0.20 mm ok; J5 pads 0.25 mm at the minimum |
| Same-net track spacing | "0.25mm" | CAP | |
| Via hole / via pad | "2-layer: 0.15mm hole size / 0.25mm via diameter"; "Via diameter should be 0.1mm(0.15mm preferred) larger than Via hole size"; "Preferred Min. Via hole size: 0.2mm" | CAP | 0.3 / 0.6 mm ok |
| Via surcharge | "No additional charge when the via hole≥0.3mm, and via diameter≥0.4mm" | FORM | none |
| Plated hole ring (component holes, slots) | "≧0.20mm"; 2-layer 1 oz "Recommended 0.25 mm or above; absolute minimum 0.18 mm" | CAP | shell slots 0.20 mm |
| Plated slot | "2-layer: 0.5mm"; "The length of the slot should be at least 2 times of the width"; "Rectangular holes and slots without rounded corners are not supported" | CAP, ORD 4/20 | 0.6 × 1.2 (exactly 2:1), 0.6 × 1.7 |
| Slot size tolerance | "Plated: +0.13 / -0.08 mm; Non-plated: ±0.2mm" | CAP | |
| Hole to hole | vias "0.2mm"; pad holes "0.45mm" | CAP | |
| Via hole to track / PTH to track / NPTH to track | "0.2mm" / "0.35mm is recommended, minimum 0.28mm" / "0.2mm" | CAP | |
| Unplated hole | "Min. Non-plated holes 0.50mm"; copper ring round an NPTH pad "≧0.45mm" (0.2 mm of copper is removed round the hole) | CAP | 0.65 to 3.2 mm ok |
| Milled slot (unplated) | "Min. Non-Plated Slots 1.0mm" | CAP | 1.5 mm ok |
| Narrow board areas | "no areas on a PCB narrower than 2 mm after milling" | NARROW | not measured here |
| Outline tolerance, routed | "±0.2 mm (regular precision); ±0.1 mm (high precision)"; precision needs "Minimum dimension 50*50mm ... at least 3 tooling holes" | CAP | board is 34 mm wide: regular only |
| Hole diameter tolerance | plated component holes "+0.13 / -0.08 mm"; vias: "the diameter of via holes is not controlled" (HOLE); unplated: CAP gives none; NPTH "approximately ±0.08 mm" (blog only) | CAP, HOLE, NPTH | |
| Hole position tolerance | "±0.075 mm" (no split plated/unplated) | CAP | |
| Copper to board edge | routed "≧0.2 mm"; routed slots "≧0.2 mm"; V-cut "≧0.4 mm" | CAP | 0.3 mm: routed ok, V-cut not |
| Mask dam between pads | "1oz: Min. pad spacing: 0.10 mm (green, red, yellow, blue, purple); 0.13 mm (black, white); 2oz: 0.20 mm (any color)" but "the spacing between the pads /pins needs to be at least 0.2mm on 1 or 2 layer board ... Special notes are required ... Or it may be ignored easily" | CAP vs ORD 1 | see 4.3 |
| Mask expansion | "Soldermask Expansion 1:1 - LDI equipment upgraded in June 2025. Pad size:soldermask opening can be 1:1" but "standard 1- and 2-layer boards use a default 0.05 mm (2 mil) expansion per side" | CAP vs MASK2 | see 4.3 |
| Mask opening to neighbouring track | "Keep at least 0.09 mm clearance" | CAP | |
| Mask registration | not on CAP. SMDP asks for "at least 3 mil (0.076mm) of mask ... on all sides" of a mask-defined pad because of "a registration tolerance"; MASK1/2: LDI "±0.02 mm" (said of multilayer lines) | SMDP, MASK1 | |
| Mask thickness | "≥ 10μm" | CAP | |
| Tented vias | "Vias holes should ideally be 0.4 mm or less and no larger than 0.5 mm"; "there may be tin beads remaining in the hole"; yellow/brown rings are normal | VIA | 0.3 mm ok |
| Vias near pads | plugging impossible "<0.35mm distance from through-hole pads"; 2-layer BGA table: drill to pad 0.35 mm or "Solder mask may expand over via" | VIA, BGA | not checked here |
| Silkscreen | line "≥0.15mm", height "40 mil (1.0mm)", "Pad To Silkscreen 0.15mm"; "When the silkscreen overlaps with the openings ... we will ignore the silkscreen" | CAP, ORD 9 | |
| ENIG | nickel "approximately 3-6 micrometers; JLCPCB offers gold thicknesses of 1 or 2 microinches" (0.025 / 0.05 µm) | SURF, FORM | |
| Board thickness | "± 10%", 1.6 mm gives 1.44 to 1.76 mm | CAP | |
| BGA/LGA pad | CAP: "BGA 0.2mm ... 0.2mm-0.25mm BGA pad diameter requires ENIG"; BGA (2-layer table): "BGA pad diameter 0.25 [mm]" | CAP, BGA | BMP580 0.30 × 0.325 ok |
| Plating in holes | "Average Hole Plating Thickness 18μm" | CAP | |

### 4.2 Stencil, paste, reflow (condensed)

- Thickness used for Standard PCBA: not published on any page found.
- The only numbers (form, "Special stencil"): pin spacing 0.4 mm: stencil "cannot exceed 0.08mm"; pin spacing 2 mm: "cannot be less than 0.12mm"; step stencils recommended where spacings differ widely.
- The 0.10/0.12/0.15/0.18/0.20 mm list is for stencils bought as a product, not for PCBA.
- The customer cannot choose the thickness in the PCBA form. By remark: STN III.4 allows "detailed remarks" for "special soldering requirements"; "Engineers will make corresponding adjustments before stencil data generation". Whether a plain thickness request is followed is not stated.
- Apertures: "Stencil data is not generated directly from customer-provided Gerber files"; "Stencil apertures are not identical to pad sizes"; only placed parts get apertures.
- Published opening standard (written for stencil orders): IC pitch 0.5 mm "W = 0.24 mm, L: If less than 1.5 mm, extend outward by 0.1 mm, with rounded corners"; pitch 0.4 mm "W = 0.19 mm"; BGA pitch 0.5 mm "open 0.3 mm"; "0805 and larger" get the anti-solder-bead cut.
- JLCPCB contradicts itself here: a blog (pcb-tombstone, updated Nov 21, 2026) says stencils are "based on the solder-paste layer, with aperture adjustments where needed"; PRICE: generated from "the PCB pad layout, selected component packages, and established industry design guidelines".
- Own stencil data: form option "User-specified stencil file(Gerber)"; "additional labor cost $23.6 for single side"; lead time 2-3 days longer. Other options: step stencil ("$0.008/pin service cost, $4.7 engineering fee for single side"), openings for unpopulated pads, nano-coated stencil ("$15.71/pc").
- Step stencil on Standard: engineers check the need and notify by email; a customer who declines "accepts the soldering risks".
- Electropolishing: published only for stencil orders; for the PCBA stencil nothing is said. Material "304 HTA stainless steel", laser cut.
- Paste: default "High temp. solder paste (Sn96.5%, Ag3.0%, Cu0.5%)", no-clean, boards not washed by default. Powder type: not published. Medium (210 °C ±5 °C, $31.4) and low temperature (180 ±5 °C, $78.57) pastes exist; one paste per order.
- Reflow: PCBA page: Standard "240+/-5 °C", Economic "255+/-5 °C（not adjustable)"; REFLOW: "about 245°C ±5°C"; form: "The maximum temperature for reflow soldering equipment is 260℃". 10-zone oven. Nitrogen reflow optional, +1 to 2 days.
- Inspection on Standard: SPI (3D), AOI, visual; X-ray automatic for "BGA, QFN, and LGA"; the part pages mark only SCD41 and BMP580 "X-ray Inspection: Required".
- Package limits (Standard): "Minimum Package 01005", "Minimum IC Pin Spacing 0.35mm", "Minimum BGA Spacing 0.3mm(center to center)": everything on the board is inside.
- Placement accuracy: not published.
- Component spacing table (0402 to 0402 0.15 mm, chip to QFN 1 mm, chip to BGA 1.0 mm, chip to SOT 0.2 mm, QFN to QFN 1 mm): not checked against the board.
- Footprint density: "must comply with 'medium density' or 'low density' standards listed in IPC-7351B. High density is not supported"; yield promise "greater than 95% if the design complies with the industrial standard".
- Tombstoning: "if thermal design is not considered, tomb-stone, displacement and other defects may occur"; vias in pads take solder, no liability.

### 4.3 Solder mask (condensed)

- CAP: "Soldermask Expansion | 1:1 | LDI equipment upgraded in June 2025. Pad size:soldermask opening can be 1:1(Previous production file will be followed in Reorder)"; no layer count named.
- MASK2 (Nov 17, 2026): "standard 1- and 2-layer boards use a default 0.05 mm (2 mil) expansion per side, while multilayer boards processed on upgraded Laser Direct Imaging (LDI) equipment support up to a 1:1 (0 mm expansion) pad-to-opening ratio with ±0.02 mm registration accuracy."
- MASK1 (Nov 18, 2026): "Standard 1/2-layer designs require a 0.05 mm (2 mil) expansion per side"; designers "can specify 'Do not modify original solder mask size' during ordering".
- Dam: CAP minimum 0.10 mm for 1 oz green; MASK1 FAQ: below the minimum "JLCPCB engineers will automatically remove the solder mask dams to form a single gang opening."
- ORD item 1 (Nov 10, 2026): bridges need "at least 0.2mm on 1 or 2 layer board, and 0.1mm on multilayer board ... Special notes are required when ordering such as: solder mask bridge is required. Or it may be ignored easily."
- SMDP (Apr 2025): openings smaller than the pad are enlarged to non-mask-defined unless the CAM engineer is told.
- Do they enlarge 1:1 openings on a 2-layer board? By the two November 2026 articles yes, 0.05 mm per side by default; by the capabilities page not necessarily. The pages disagree; the engineer decides; a remark is honoured.
- Can a 0.20 mm dam between two 0.30 mm lands survive? Calculated: at 1:1 the dam is 0.20 mm (twice CAP's minimum, equal to ORD's 2-layer figure); with the default expansion 0.20 - 2 x 0.05 = 0.10 mm, exactly the minimum, no margin; "may be ignored easily" without a note.
- Resulting land type: with expansion, non-mask-defined lands with a 0.10 mm dam, or a gang opening if the engineer drops the dam; at 1:1, land and mask edges coincide, so any registration error makes the land partly mask-defined on one side.
- Registration figure for 2-layer boards: not published (SMDP's 0.076 mm overlap rule implies an error of that order).
- What to do: state it in the PCB remark and check the `ts` layer of the production file (Confirm Production File) at U8, U5, U2, J5; "the only way JLCPCB offers to fix the outcome before production".
- Remark text proposed by the checker: "Solder mask bridges are required at U8 (LGA-10, 0.2 mm between pads) and J5. Do not modify the solder mask openings (1:1 with the pads)". (Written for the state with ten per-pad openings at U8; see section 6 item 5.)
- Mask opening to neighbouring track: at least 0.09 mm. Mask thickness ≥ 10 µm. Silkscreen over an opening is removed.

### 4.4 Edge rails, tabs, tooling holes, fiducials (condensed)

- Always required on Standard: "Edge Rails: Necessary", "Fiducials: Necessary"; if missing or incompatible, JLCPCB adds or modifies them by default (TERMS 5.5).
- Minimum size for assembly: Standard 70 x 70 mm, Economic 10 x 10 mm.
- Width: at least 5 mm; "we add 5 mm process rails on two sides of the PCB by default". For this board the form's rule `side + 2·max(ceil((70 − side)/2), 5)` gives (calculated) 103 x 70 mm with two rails of 18 mm each. The dialog itself was not seen (needs an upload).
- Which sides: "two 5mm edge rails along the longer sides of your PCB"; for 103 x 34 only the long edges reach 70 mm. These are the edges J1 (0.5 mm) and the switches (about 0.2 mm) hang over.
- Joint: V-cut by default (FAQAS, FORM, PANEL). Mouse bites for 0.4 mm boards, irregular outlines, and at JLCPCB's choice for boards under 70 x 70 mm (TERMS 5.14: "JLCPCB will select a suitable production method for edge rail, for instance, mouse bite method"). Economic uses mouse bites only.
- V-cut figures: 25°, both sides, web about 1/3 of the thickness; copper 0.4 mm from the centre line ("recommended 1.0 mm"); edge tolerance ±0.4 mm; "For components protruding from the board, empty slots (CNC) should be created on the process edge to facilitate SMT assembly."
- V-cut does not fit this board on JLCPCB's figures: copper 0.3 mm from the edge against 0.4 mm.
- Mouse bites, two differing sets: CAP: diameter 0.5-0.8 mm, 0.2-0.3 mm between holes, breakaway tab at least 4 mm (5 mm with mouse bites), panel spacing 1.6 or 2 mm, "Serrated edges will remain". MB: sets of 5 to 8 holes of 0.60 mm, 0.35-0.4 mm edge to edge (minimum 0.3 mm), at least 2 symmetric sets, one set every 50-60 mm, no mouse bites where vias, traces, mounting holes or protruding components are at the edge.
- What remains after breaking: "serrated edges"; no size published. Calculated from MB's ambiguous geometry: scallops 0.3 to 0.5 mm deep, stubs flush or nearly so; the holes would touch or cut copper that is 0.3 mm from the edge, so tabs can only sit where edge copper is cut back, or JLCPCB will cut it back (not stated by JLCPCB for this case).
- Depanelling service: manual, "edge or burr grinding is not provided"; 1.4 USD + 0.3 USD per panel, +1 day; risk of damage on mouse-bite panels.
- Who places the tabs: JLCPCB's engineer; nothing published says where. Wishes go into the remark (MB2: "a clear note like 'no tabs on USB edge or programming header edge' saves a review cycle"); binding only if the customer supplies the panel as Gerber data ("we follow the file's specifications").
- Tooling holes and fiducials: added to the rails by default; fiducial 1 mm copper, mask opening twice that, 3.85 mm from the panel edge; tooling holes 2 mm on rails. That JLCPCB keeps them off the board is not promised in writing.
- Delivery: "By default, assembled PCBs will be delivered with edge rails attached".
- Overhanging parts: covered by VCUT (relief slots), MB (no tabs there), FIX/FIX2 (carrier when parts extend beyond the board), TERMS 2.3 (2.5 mm body to edge); none says what the engineer does when nothing is asked.
- Confirm Production File (PCB): the zip holds JLCPCB's data `to ts tl bl bs bo drl ko` plus `vcut` if needed; production waits for the confirmation.
- Confirm Parts Placement (PCBA, 0.45 USD): engineers "check and adjust the parts placement and polarity within 4–6 hours"; select "Do not confirm automatically" or the order confirms itself; JLCPCB follows the silkscreen where it and the placement file disagree (FAQ2 10).
- Smallest fix given (A1): keep the remark (routed rails, mouse bites, no tab at x 25 to 39 mm and at J1), tick Confirm Production File, look at `ko` and `vcut`; the only way independent of an engineer reading a remark is to draw the 103 x 70 panel oneself (a design change).

### 4.5 Parts on 2026-12-04 (all 36 lines; MPN at JLCPCB equals the BOM's on every line)

"No line is out of stock and none is below 100. Largest need is 60 (C15849); the smallest stock is 281
(SCD41, need 5)." Library: 15 basic, 1 preferred extended, 20 extended. PCBA type is "Economic and
Standard" unless flagged. LCSC confirms the MPN for the 32 lines it lists.

| LCSC | MPN | Library type | Stock at JLCPCB | Flags |
|---|---|---|---|---|
| C15850 | CL21A106KAYNNNE | basic | 9,018,669 | MSL 1 |
| C45783 | CL21A226MAQNNNE | basic | 4,418,623 | MSL 1; "NRND" at Samsung (`power.md`) |
| C15849 | CL10A105KB8NNNC | basic | 14,336,263 | MSL 1; largest need (60) |
| C52923 | CL05A105KA5NQNC | basic | 9,455,780 | MSL 1 |
| C1525 | CL05B104KO5NNNC | basic | 35,668,197 | MSL 1 |
| C12530 | CL05A225MQ5NSNC | basic | 2,440,991 | MSL 1 |
| C1779 | CL21A475KAQNNNE | basic | 2,236,568 | MSL 1 |
| C264519 | 19-337/R6GHBHC-A01/2T | extended | 13,524 | MSL not stated; maker's lifecycle not checked |
| C82046 | MBR0530T1G | extended | 129,936 | MSL 1; onsemi status "Last Shipments" |
| C371166 | 1206L075/16WR | extended | 3,273 | MSL 1; maker's lifecycle not obtained (HTTP 403) |
| C165948 | TYPE-C-31-M-12 | extended | 365,223 | MSL 1; maker's lifecycle not checked |
| C160404 | SM04B-SRSS-TB(LF)(SN) | extended | 22,552 | MSL 1; maker's lifecycle not checked |
| C3249999 | KH-FPC0.5-H2.0SMT-24P-QCHF | extended | 971 | 981 on 2026-11-24; LCSC stock 970; one maker; MSL not stated; maker's lifecycle not checked |
| C435392 | DFE252012F-1R0M=P2 | extended | 56,573 | MSL 1; maker's lifecycle not obtained (empty page) |
| C54731 | SWPA4030S470MT | extended | 4,797 | MSL 1; no LCSC product page ("Part not found"); maker's lifecycle not checked |
| C469327 | SI1308EDL-T1-GE3 | extended | 25,138 | MSL 1; Vishay's page found, no status shown |
| C25905 | 0402WGF5101TCE | basic | 6,014,276 | MSL not stated |
| C36871 | 0402WGF6802TCE | extended (preferred) | 934,729 | MSL not stated; `preferredComponentFlag` true |
| C25756 | 0402WGF1502TCE | basic | 1,494,448 | MSL not stated |
| C25741 | 0402WGF1003TCE | basic | 9,868,624 | MSL not stated |
| C25744 | 0402WGF1002TCE | basic | 26,410,312 | MSL not stated |
| C25104 | 0402WGF3300TCE | basic | 1,690,639 | MSL not stated |
| C25076 | 0402WGF1000TCE | basic | 8,288,691 | MSL not stated |
| C25900 | 0402WGF4701TCE | basic | 13,848,017 | MSL not stated |
| C25121 | 0402WGF470KTCE | extended | 209,863 | MSL not stated; value is 4.7 Ω, not 470 kΩ (`power.md`: code "K = 10⁻²") |
| C26083 | 0402WGF1004TCE | basic | 3,627,476 | MSL not stated |
| C226973 | AC0402FR-072R2L | extended | 218,643 | MSL 1 |
| C110293 | SKRTLAE010 | extended | 51,102 | MSL 1; Alps' page found, no status shown (`jlcpcb.md`); status "Standard" (`switch-led.md`) |
| C7519 | USBLC6-2SC6 | extended | 5,538 | MSL 1; `power.md` read 5 533 the same day; ST's lifecycle not obtained (timed out) |
| C5157937 | TPS62A01DRLR | extended | 221,952 | MSL 1; TI "ACTIVE" |
| C404027 | TLV75533PDBVR | extended | 57,394 | MSL 1; TI "ACTIVE" |
| C5366877 | ESP32-C6-WROOM-1-N8 | extended | 4,825 | MSL 3; LCSC stock 1254; Espressif longevity "At Least 12 Years" from "Jan 1, 2023" (chip) |
| C5221601 | SHT45-AD1B-R2 | extended | 5,577 | MSL 1; "Assembly Difficulty: High"; no LCSC product page |
| C3659294 | SCD41-D-R2 | extended | 281 | Standard only; lowest stock (411 on 2026-11-24); difficulty high; X-ray required; MSL 3; no LCSC product page; API field `canPresaleNumber` is -1345, meaning not published |
| C3659325 | SGP41-D-R4 | extended | 2,007 | Standard only; difficulty high; MSL 1; no LCSC product page |
| C22391138 | BMP580 | extended | 9,165 | Standard only; difficulty high; X-ray required; MSL 3; Bosch: "available for our direct customers only" |

---

## 5. Could not be obtained or verified

### sensors.md

- A current BMP580 datasheet from Bosch (not public; 404 and 403); used rev 1.2 of 2022 from LCSC plus the BMP581's current datasheet.
- Whether Bosch's "no solder mask under the sensor" is also printed in a newer BMP580 datasheet.
- What Bosch calls the 2.2 mm square in the BMP581's figure 32 (no legend; the text's "20 µm on each side" does not match 100 µm).
- A general Bosch LGA land-pattern document: none found.
- JLCPCB's stencil thickness (1.0 order and default), its solder mask registration tolerance, whether it honours a thickness request for assembly orders.
- The original X-ray images of revision 1.0 (only the repository's processed comparison was seen).
- The cause of revision 1.0's open BMP580 joints; whether the solder mask contributed [X].
- JLCPCB's part pages (detail API answered 400); part identity from EasyEDA data and, for C22391138, LCSC's record; the other three sensors have no LCSC record.
- IPC-7525's 0.66 limit was not re-read (from memory).
- Soldering of the changed BMP580 lands and of the changed SCD41 paste: no hardware exists.

### power.md

- JLCPCB's footprints by own download (HTTP 403); the files used are another checker's download (`S/docs/blind-cpl/`).
- Littelfuse's current datasheet from littelfuse.com (access denied); that 06/21/22 is the latest is unconfirmed.
- UNI-ROYAL's and Yageo's current documents from the makers' own sites (LCSC's and an Octopart-hosted copy were used).
- TPS62A01 efficiency at 3.3 V out: not published; estimate only.
- A VBUS-to-GND clamping voltage of the USBLC6-2 at a stated current: not specified by ST.
- The hot-plug peak on +5V: not measured on any board.
- Soldering margin of any footprint (two assembled 1.0 boards are the only evidence); JLCPCB's stencil thickness; whether it keeps a 0.15 mm mask web (U2).
- Guaranteed minimum capacitance under bias: Samsung's curves are typical values only.
- Placement rotations of U3, U9, U1 against JLCPCB's drawings: stated as seen, not judged.
- U9's output on revision 1.0: never switched on and measured.
- A tombstoning rate for L1 [X]; clearance of other parts to L1 (Murata notice 2b) not measured beyond the pads.
- The 4.7 µF 0402 alternative for C16: not verified.

### mcu-connectors.md

- RF performance with the e-paper panel and its conductive backing 6 mm from the antenna: needs a board and a panel.
- HRO's 2018 drawing that KiCad's J1 footprint cites (403): whether the footprint equals that older recommendation is unconfirmed.
- A separate soldering or stencil document from Espressif (modules), HRO or JST: none found; JST's "Handling Precautions" not obtained.
- J1's lead foot length: not dimensioned by HRO; measured on the drawing (±0.05 mm).
- JLCPCB's slot width for J1 (0.8 mm): the checker's reading of a hole field as a radius.
- What the ROM does with IO18 to IO23 in download mode (SDIO): not in the datasheets [X].
- The display lines on IO4/IO5/IO3/IO18/IO15/IO1: checked against datasheet tables only; no display driver and no board yet.
- The Qwiic pin order on hardware: never tried with a device on 1.0.
- J1's fit at the tolerance extremes (proven for one lot only) [X].
- Whether module datasheet v1.4 (2025-12-10) is the current one: it is what Espressif's link served on 2026-12-04.
- A table of power-up glitches: the ESP32-C6 datasheet v1.6 has none.

### display.md

- Good Display's DESPI-C02 schematic (download needs a script; the mirror does not resolve).
- A later SSD1680 datasheet than Rev 0.14 ("Product Preview"); whether Good Display has a later GDEY0213B74 specification than 1.0 of 2021-03-17.
- The SSD1680's current-sense threshold on RESE, GDR's high level, the switching frequency: not in the datasheet.
- Samsung's DC-bias curves for CL10A105KB8NNNC and CL21A475KAQNNNE (see section 6 item 2: `power.md` obtained them).
- onsemi's lifecycle status for the ordering code MBR0530T1G (the page's table could not be read).
- The minimum bend radius of the tail; the repository's "radius above 0.5 mm" could not be confirmed from the page's text.
- JLCPCB's footprints by own download (403); copies saved by another checker were used.
- good-display.com answers curl with 404; read through the text-fetch tool only; one quoted sentence was cut off.
- Yageo's "Chip resistors mounting" sheet: not fetched.
- Soldering of J5 at 0.5 mm pitch, the fit of the real tail, the rails' ripple, whether the boost converter starts: only on a board with a panel.
- Switching-edge overshoot on Q1's drain: not known. Zone fills were not included in the copper-gap measurement.
- Outside the slice, not checked there: which panel pin lands on which pad through the fold (done by `blind-j5.md`), U4's module pin numbers (done by `mcu-connectors.md`), the placement file beyond J5, Q1 and the diodes.

### switch-led.md

- Alps' formal product drawing with general tolerances (members only): tolerances of terminal width and position, boss spacing, blade thickness unknown.
- Whether the part made today matches Alps' STEP model of 2010 in every detail.
- JLCPCB's diameter tolerance for unplated holes and its placement accuracy (±0.10 mm placement is assumed).
- How JLCPCB handles parts that overhang the edge and how it will attach the rails (see section 6 item 7).
- IPC-A-610 limits: quoted from memory.
- JLCPCB's stencil thickness for this order (0.12 mm assumed).
- A second Everlight document: none found.
- Soldering of the new switch footprint, the feel of the button and its real tip position: only on parts.
- The B1 pad fix (added rectangle): not tried.

### jlcpcb.md

- Stencil thickness for Standard PCBA, the paste's powder type, placement accuracy: not published.
- The size of the stub or burr after breaking a tab or a V-cut: not published.
- Where JLCPCB puts tabs, tooling holes and fiducials on rails it adds itself: not published.
- A solder mask registration tolerance for 2-layer boards: not published.
- The order form's assembly section in operation (needs an upload); its rules were read from the page's message table and script.
- The meaning of `canPresaleNumber` (negative for the SCD41).
- Images on the help pages (rail drawing, spacing figure, stencil opening figures): not read.
- Lifecycle at ST, Murata, Littelfuse (not obtained); at HRO, JST, Kinghelm, Everlight, Sunlord (not checked); Vishay and Alps show no status; onsemi's row name not readable.
- LCSC's own API was not used; LCSC's public pages instead.
- Not checked against the board in this slice: track width and spacing, vias near pads (B7), narrow webs (B8), component spacing.
- What the engineer does about overhanging parts, mask dams or stencil thickness when nothing is asked: not written.

### blind-bmp580.md

- Whether datasheet revision 1.2 (February 2022) is Bosch's current BMP580 revision.
- Solder mask for the BMP580: Bosch's only statement is in the BMP581 datasheet; its "20 um" text and its unlabelled 2.2 mm square do not agree.
- Tracks and vias under the part: not visible in the pad list (answered by `sensors.md`: none).
- Decoupling, the series 10 ohm for fast supply rise, pull-ups: not visible in the U8 block (decoupling and pull-ups answered by `sensors.md`; the 10 ohm: not stated in any report).
- Whether SCL/SDA can be high while VDDIO is off (answered by `sensors.md` C3: pull-ups are on the switched rail; firmware condition remains).
- Placement rotation at the assembler: not in Bosch's documents.
- Positions confirmed to 1 µm only (the file's resolution); pad figures read from bitmap drawings.
- Stand-off after reflow (50-70 µm): an estimate, not a measurement.

### blind-j5.md

- Kinghelm's drawing numbers no pins; "pin 1" is JLCPCB's and the board's name for the REFER PIN end.
- The contact face of the tail: read from a raster side view at 0.136 mm per pixel; no text confirms it (does not decide the outcome: the connector contacts both faces).
- The unlabelled hatched patch 6.77 mm wide beside the tail on the pin-1 side.
- Minimum bend radius of the tail: not in the specification; the fold estimate (about 2 mm radius) is the checker's own.
- Not looked at: placement file rotation and offset for J5, image orientation in firmware.

### blind-cpl.md

- That JLCPCB's placement really uses this EasyEDA (standard edition) drawing for C404027.
- A second copy of the EasyEDA data: a re-fetch of the components endpoint was refused (403); the same drawing came back from the `/svgs` endpoint.
- The reference point: footprint origin and centre of the pad-centre bounding box coincide in all 36 footprints and cannot be told apart.
- The rotation of U3/U9 in revision 1.0's placement file: not stated in any report.

---

## 6. Disagreements

Thirteen places were found. Items 1 to 7 bear on the order; 8 to 13 are small.

1. U3, U9 placement rotation: the blind derivation against the file, with hardware evidence pointing the other way.
   - `blind-cpl.md`: "U3 and U9 (TLV75533PDBVR, C404027) do NOT fit: the file's rotation is 90 degrees off. ... At the file's 180 (U3) and 0 (U9) the leads stay left/right while the board's pad rows are above/below the part; no pad lands on any board pad (2.1 mm off)." And: "If an earlier order placed this part correctly with the same correction, JLCPCB's library differs from this data".
   - `power.md`: "JLCPCB's EasyEDA footprint for C404027 is drawn half a turn from KiCad's (pin 1 at +1.30 / +0.95), same handedness; the placement rotation is the placement checker's subject." And, of revision 1.0: "Identical footprint geometry, nets and part number, working on 1.0 ...: U1, U2, L1, F1, U9 (same rotation too); U3 (rotation changed by half a turn ...)".
   - No slice report judged the placement rotation, and none states what revision 1.0's placement file had for these two parts.

2. Samsung's DC-bias data: obtained by one checker, reported unobtainable by another.
   - `display.md`: "Samsung's DC-bias data could not be downloaded (product page needs scripts), so neither that figure nor a better one is confirmed"; claim table: "'keeps about 0.15 uF at 20 V, 0.21 uF at 15 V, 0.66 uF at 5 V', 'C26 keeps about 0.75 uF at 20 V' | not verified".
   - `power.md`: "Source [P]: the characteristic data Samsung serves in each part's product page ... every figure is typical, read off Samsung's curve": 0.153 µF at 20 V, 0.218 µF at 15 V, 0.656 µF at 5 V, C26 0.76 µF at 20 V; "my figures ... match the review's within rounding".
   - Same pattern for Yageo's mounting sheet: `power.md` "found as V.10 of 2018-02-13 (Octopart-hosted copy)"; `display.md` "not fetched".

3. Paste area ratios of the same passive footprints.
   - `power.md` 4.7: "0402 capacitor 0.56 × 0.62: 1.30 [0.12 mm] / 1.56 [0.10 mm]; 0402 resistor 0.54 × 0.64: 1.29 / 1.55; 0603, 0805, 1206, L1: ≥ 2.04 / ≥ 2.45".
   - `display.md` section 8: "Area ratios [C]: 0402 1.40 / 1.16; 0603 2.19 / 1.83; 0805 2.85 / 2.37 (0.10 / 0.12 mm)".
   - The 0402 figures differ (1.29-1.30 against 1.16 at 0.12 mm) and `display.md`'s 0603 figure at 0.12 mm (1.83) is below `power.md`'s "≥ 2.04". All are far above 0.66.

4. What JLCPCB does with mask openings drawn 1:1.
   - `sensors.md` A1: "JLCPCB's capability page says 'Pad size:soldermask opening can be 1:1', so the openings will be made as drawn."
   - `mcu-connectors.md` (U4 table): "opening = pad (expansion 0 in the board file; the fab adds its own)".
   - `jlcpcb.md` section 2: "On a 2-layer board: by JLCPCB's two November 2026 articles yes, by 0.05 mm per side by default; by the capabilities page not necessarily. The pages disagree; the engineer decides".

5. BMP580 solder mask: whether the board deviates, what the 2.2 mm square is, and three different fixes.
   - `sensors.md` A1: the 2.2 x 2.2 mm square "can only be the solder mask window"; "I can show that 2.0 does not follow Bosch here"; fix: "take the ten pads off F.Mask and add one mask opening of 2.2 x 2.2 mm" (no dam between the lands), or "per-pad openings 0.05 mm larger on each side".
   - `blind-bmp580.md`: "an unlabelled 2.2 x 2.2 mm square ... which is probably the mask-free window"; "Bosch's BMP580 documents give no mask figure, so nothing is violated there. The BMP581 datasheet asks for 20 um mask clearance per side and preferably no mask under the body: against that the board is 20 um per side short"; own remark: "I would give these ten pads 20-50 um of mask expansion".
   - `jlcpcb.md` A2, smallest fix: PCB remark "Solder mask bridges are required at U8 (LGA-10, 0.2 mm between pads) and J5. Do not modify the solder mask openings (1:1 with the pads)".
   - The first fix removes the dams the third asks JLCPCB to keep. Both `sensors.md` and `blind-bmp580.md` note that Bosch's "20 µm" text and the 2.2 mm square do not match.

6. Stencil thickness and apertures: what three slices assume against what JLCPCB publishes.
   - `sensors.md` A2 heading: "paste area ratio is 0.65 on JLCPCB's usual 0.12 mm stencil"; fix: add "Stencil thickness 0.10 mm (LGA U8 with 0.30 mm apertures)" to the assembly remark. `switch-led.md`: "JLCPCB's 0.12 mm stencil ... are inside that" (and in its open points: "0.12 mm assumed").
   - `jlcpcb.md`: "Thickness used for Standard PCBA: not published"; "Whether a plain thickness request is followed is not stated"; "Stencil data is not generated directly from customer-provided Gerber files"; "Stencil apertures are not identical to pad sizes"; published opening standard "BGA pitch 0.5 mm 'open 0.3 mm'".
   - Every area ratio in sections 1 and 2, and `sensors.md` B3's SCD41 paste balance, is computed on the board's own paste apertures; `jlcpcb.md` says those apertures are not the stencil's input (while one JLCPCB blog says they are).

7. Overhanging parts and the rails.
   - `switch-led.md` B4: "JLCPCB documents no rule for overhanging parts"; "Nothing on parts that stand over the edge"; "how it treats the overhang cannot be shown from its pages"; rails "at least 5 mm wide".
   - `jlcpcb.md` section 4 and 6: "The repository's note that no JLCPCB page covers overhanging parts (read 2026-11-24) no longer holds; these four do [VCUT, MB, FIX/FIX2, TERMS 2.3], though none says what the engineer does when nothing is asked"; A1: "The rails will not be 5 mm ... two rails of 18 mm each".
   - The two also give different reasons for the same remark: `switch-led.md` says a rail in the board's plane passes 0.7 mm under the buttons and "cannot press the buttons"; `jlcpcb.md` quotes VCUT's "For components protruding from the board, empty slots (CNC) should be created on the process edge".

8. MBR0530T1G lifecycle: ranked B by `jlcpcb.md` ("'Last Shipments' for MBR0530 and for its one listed orderable part (reel of 3000, the T1G packing...)"), ranked C by `display.md` ("which ordering code it belongs to could not be read. The datasheet Rev. 9 (October 2024) lists MBR0530T1G as orderable and marks only NRVB0530T3G as discontinued").

9. BMP580 moisture sensitivity level: `blind-bmp580.md`, from Bosch's handling instruction: "MSL 1"; `jlcpcb.md`, from JLCPCB's part page: MSL 3.

10. Stock of C7519 (USBLC6-2SC6) at JLCPCB on 2026-12-04: `power.md` "5 533", `jlcpcb.md` "5,538".

11. Alps' lifecycle status for SKRTLAE010: `switch-led.md`: product page "status 'Standard'"; `jlcpcb.md`: "page found, no status shown".

12. Effective capacitance of the +3V3 rail: `power.md` "whole rail 26.7 µF effective (37.8 µF nominal)"; `display.md` "about 70 mV per pulse on 30 uF effective".

13. USB-C shell overhang: `switch-led.md`: "revision 1.0's USB-C connector overhung its edge by 0.45 mm"; `mcu-connectors.md`: on 2.0 "The shell stands 0.48 mm past the board edge (HRO's own layout: 6.28 - 5.79 = 0.49)", with J1 at the "Identical footprint, position and rotation" as on 1.0; `jlcpcb.md`: "0.5 mm". Related: copper to the top edge is given as 0.33 mm (`switch-led.md`, holding pads) and 0.3 mm (`jlcpcb.md`).

No contradiction was found between the slice reports and the blind derivations on the BMP580's pinout,
orientation and land size (`sensors.md` against `blind-bmp580.md`), on J5's pin 1 end, land pattern,
contact side and nets (`display.md` against `blind-j5.md`), or on the placement of the 70 parts other
than U3 and U9 (the offsets each slice report gives against JLCPCB's footprints match `blind-cpl.md`'s).
