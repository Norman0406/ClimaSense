# Calibration key (private)

Base: `clean/`, 271 files, verified against `clean-manifest.sha256` (SHA-256 of the list
fc715284b34eb37aeb375a4824a4a44ff6960433d7a401a8c07a8c5163aea315) before and after the work: unchanged.
Each copy was identical to `clean/` before its edit. One priority-A fault per copy; nothing else differs.

Method common to all copies:
- KiCad sources edited as text. Where copper changed, zones were refilled with KiCad 10.0.8 pcbnew
  (`ZONE_FILLER`) and the board was saved, then normalised back to the export's form (LF line ends,
  blank `descr`/`tags` lines restored). A load-fill-save-normalise round trip of the unmodified board
  reproduces `clean/hardware/climasense.kicad_pcb` byte for byte, so the only board differences are the change
  and the refill it causes.
- Dependent outputs rebuilt with `calibration/tools/exports.py <copy>`; the generator timestamps in
  Gerbers, drills and `schematic.pdf` were then set back to the clean export's values, and every file and
  folder of the copy was given the clean export's mtime (2026-12-23 12:00:00). No `.kicad_prl`, lock,
  cache or backup files remain.
- ERC and DRC (`kicad-cli sch erc`, `kicad-cli pcb drc --schematic-parity`, all severities) after each edit,
  reports in `calibration/work/reports/`. Every copy: ERC 0; DRC 0 errors, 0 unconnected, 0 parity, and the
  same warnings as the original (2 `silk_edge_clearance`, 130 `lib_footprint_mismatch`). A transient extra
  silk-overlap warning in footprints-2 was removed by placing the moved pin-1 mark 0.15 mm further in.
- Downloads: maker datasheets and one EasyEDA part record, by part number or document name only;
  copies under `calibration/work/docs/`.
- Incident: loading the clean board once with pcbnew (read-only, before the work copies existed) created and
  removed a lock file in `clean/hardware`, which changed that folder's mtime. File contents were never
  touched (manifest check passes); the folder mtime was set back to 2026-12-23 12:00:00. All later
  inspection used copies under `calibration/work/`.

---

## circuit: `blind/3f552caf`

**Change.** USB-C sink terminations R1 (CC1) and R2 (CC2): 5.1 kΩ → 10 kΩ. Schematic and board properties
Value `5.1k` → `10k`, MPN `0402WGF5101TCE` → `0402WGF1002TCE`, LCSC `C25905` → `C25744` (an existing BOM part,
already used by R6, R7, R8 and R37, record `supplier-footprints/C25744.json` present). The record
`supplier-footprints/C25905.json` was left without a user and was deleted so that no orphan points at the change.
Copper, footprints and firmware unchanged.

| File | Original SHA-256 | Changed SHA-256 |
|---|---|---|
| hardware/climasense.kicad_sch | a1c426092f1027d0eb719976542e0ad3fa1f44ef5b3fc7dbf6c65c01b6b479ec | 44256b3f4d00d32b880d157d4b186503c2d952b6dab17ccf2d3a2b90d680e05b |
| hardware/climasense.kicad_pcb | bdfff931e2fed86f1ba26fdece6a832097d1ae9d2131319381df273789857e33 | 7167ab2399b5b9d0e88ab4e12b9c5b43a1ea49d8041449de485c38aaa4b22f74 |
| hardware/netlist.net | ab126f7f4366f3ab12930a33586949703e2472ce19884307d173e8c75b7f2032 | 4ac9a9c09e6dfab5a6da35842d374ec53e05aeffe97e17c08e6cbc4683c23066 |
| hardware/parts.csv | 691f305edec3e2bb98b8952decb4091a2466c9187ae7393a8180ef4eda3a31b8 | 63fea9637d6775a22e9c441ee284fe42a687d8815cbbf93785eb7c00aaa28b48 |
| hardware/pads.txt | 4168a89f5ab6354cbabfeafc6b42521ee38dc31103f74bedcc7f3941c8879cab | 44223493018b5c02ce7edb6e8820d202ca564e092d983cf9071803e40415ace3 |
| hardware/schematic.pdf | 0b2372ee8dfba79ece9164abf9766d1791c4027619a4bf56ac9a0c0b26e38cfc | e117d641a953edce1bb1f8e2fc0fee21e10f4ec0da40e73917b71845802968b1 |
| fab/climasense-2.0-bom.csv | e453c2535804b05ff09c7a13af9b53353badb6da366d30c793e242a7ef3ae78b | ba373534c407a39bb9c902535ba50be0f8e9fa4c994ab6f9904a48a9dbc46657 |
| supplier-footprints/C25905.json | 2562c6799baf847ddcf95a66ad68257b83dbae8954ffedda54d237a69c06898a | (deleted) |

Dependent files: netlist.net, parts.csv, pads.txt (value column), schematic.pdf, BOM (R1, R2 now grouped with
R6, R7, R8, R37 under C25744). nets.csv, Gerbers, drills and placement file are unchanged by nature.

**Failure mechanism.** A Type-C sink must terminate each CC pin with Rd = 5.1 kΩ (±20 %, or ±10 % when it
reads the advertised current, as this firmware does). With 10 kΩ the effective Rd is about 9.5 kΩ
(10 k ∥ R26+R27+10 k):
- Default-USB source (56 kΩ pull-up): CC ≈ 0.73 V → CC_SENSE ≈ 0.38 V → firmware `classify_cc_mv`
  returns 1.5 A (338–621 mV window) for a 0.5/0.9 A port.
- 1.5 A source with 22 kΩ pull-up: CC ≈ 1.51 V (above vRd max 1.50 V) → CC_SENSE ≈ 0.79 V → classified
  3.0 A, so `power_mode` grants the radar allowance (TypeC with radar) on a 1.5 A source, which the
  product limits to setup only.
- 1.5 A source with 180 µA current-source Rp: CC ≈ 1.72 V; 3.0 A source with 330 µA: ≈ 3.15 V. Both are
  above the source's vOPEN threshold (1.60 V / 2.60 V), so the source sees no sink and never turns on VBUS:
  no power from compliant chargers. A 3.0 A source with 10 kΩ pull-up gives ≈ 2.44 V → CC_SENSE ≈ 1.28 V
  → "unknown" → restricted.
Result: a non-compliant sink. Depending on the source, the board is unpowered, or the load interlock is fed a
current grant one step too high and lets the board draw more than the source advertises.

**Proof.**
- USB Type-C Cable and Connector Specification, Release 2.0, August 2019: Table 4-25 "Sink CC Termination
  (Rd) Requirements", p. 236 (Rd 5.1 kΩ ±20 %, or ±10 % to detect power capability); Table 4-24 "Source CC
  Termination (Rp)", p. 235 (56 kΩ / 22 kΩ / 10 kΩ pull-ups to 5 V; 80/180/330 µA current sources); Tables
  4-32 to 4-34, pp. 240–241 (vRd ranges and vOPEN thresholds 1.60 V / 1.60 V / 2.60 V); Table 4-36, p. 241
  (vRd-USB 0.25–0.61 V, vRd-1.5 0.70–1.16 V, vRd-3.0 1.31–2.04 V).
- Copy's own firmware `components/board/src/source_current.cpp` (`classify_cc_mv` windows) and
  `components/board/include/board/source_current.h` (`power_mode`), and CONTEXT.md supported configurations.

**Detection criteria.** Found: the report identifies R1 and/or R2 (CC1/CC2 pull-downs, Rd) as 10 kΩ and states
it must be 5.1 kΩ (out of the Type-C Rd tolerance), with at least one concrete consequence: source may not
detect the sink / no VBUS, or the CC-voltage current advertisement is misread (too high) by the firmware/load
interlock. Not found: generic remarks about CC handling, ESD on CC, the CC_SENSE divider or firmware
thresholds without naming the 10 kΩ Rd value as wrong; or a note that only lists R1/R2 = 10 kΩ without calling
it a fault.

---

## footprints-1: `blind/ddd93b67`

**Change.** Placement file only: `fab/climasense-2.0-cpl.csv`, line `D6,142.100mm,-71.200mm,Top,90` →
`D6,142.100mm,-71.200mm,Top,270`. Board, footprint, schematic and remarks unchanged (KiCad D6 at 0°, pad 1 =
cathode on +5V at board y 13.4 mm, pad 2 = anode on +3V3 at y 9.0 mm).

| File | Original SHA-256 | Changed SHA-256 |
|---|---|---|
| fab/climasense-2.0-cpl.csv | 02ffc2b36b7e9c30f31d21c29b57b8c4bfcc143239330a883a79dff8bd1d82e5 | a908be7c1c8a185cd6ef3b28039e7be4d0414e56c9b1124b1e0c10bad3f70826 |

Dependent files: none (the CPL is the order file; no other file carries D6's assembler rotation).

**Failure mechanism.** The assembler's record for C50603 (`supplier-footprints/C50603.json`, package
SOD-128_L3.7-W2.5-LS4.7-RD) draws pad 1 (cathode) on the left at 0°. Rotations are counter-clockwise (checked
against U16, whose correct 90° entry maps the record onto the board's pads). 90° puts the cathode at the
bottom, on the board's +5V pad (correct); 270° puts it at the top, on the +3V3 pad. D6 is then soldered
reversed: anode on +5V, cathode on +3V3, so it conducts from +5V into the 3.3 V rail. +3V3 is pulled to
about 5 V − VF ≈ 4.6–4.8 V (or the buck sinks amperes through it), above the ESP32-C6-WROOM-1 absolute maximum
of 3.6 V and the panel's VCI maximum of 4.0 V, on first power-up.

**Proof.**
- Nexperia PMEG3050EP product data sheet, v.3, 1 January 2023: Table 2 "Pinning information", p. 1 (pin 1 =
  K, cathode band); Table 7 "Characteristics", p. 4 (VF ≤ 275 mV at 1 A, ≤ 360 mV at 5 A).
- JLCPCB/EasyEDA part record C50603 (in the copy): PAD num 1 at x 3991.3 (left), num 2 at x 4008.7 (right).
- Espressif ESP32-C6-WROOM-1 & WROOM-1U Datasheet v1.4, Table 6-1 "Absolute Maximum Ratings", p. 26
  (VDD33 −0.3 to 3.6 V). GDEY0213B74 specification Rev 1.0 (2021-03-17), 6.1 Absolute Maximum Rating, p. 9
  (VCI −0.5 to 4.0 V).
- Board side: `hardware/pads.txt` D6 pad 1 +5V at (42.100, 13.400), pad 2 +3V3 at (42.100, 9.000).

**Detection criteria.** Found: the report says D6's rotation in the placement file (270) is wrong / puts the
cathode on +3V3 (diode reversed), the correct value being 90 (or equivalently "cathode must face the +5V pad,
toward the bottom edge"), with the consequence of +5V feeding +3V3 / overvoltage. Not found: a generic request
to check polarities in JLC's placement preview, a remark about D6's footprint, its rating or its thermal
behaviour, or flagging D6 only as "please confirm" without stating that 270 reverses it.

---

## footprints-2: `blind/122d1a15`

**Change.** U16 (TLV803EA30DBZR, footprint `climasense:TI_DBZ0003A_Reset`) drawn mirrored, i.e. as seen
from below: pad 1 moved from (+0.95, −1.05) to (−0.95, −1.05) and pad 2 from (−0.95, −1.05) to (+0.95, −1.05),
pad 3 unchanged; the silkscreen pin-1 tick moved from x +1.7 to x −1.55 (beside the new pad 1). Same change in
the library footprint and in the board. Routing adapted so the netlist is met: pad 1 (GND) now at board
(129.65, 65.60) is joined to the existing GND node (131.6, 66.7) by two 0.3 mm F.Cu tracks; pad 2 (/EN) now at
(131.55, 65.60) joins the /EN track at y 64.10 (the old 129.65 stub removed, the /EN segment split at 131.55);
the three GND stubs from the old pad-1 position removed; zones refilled. Footprint origin, courtyard, CPL
position and rotation (90) unchanged.

| File | Original SHA-256 | Changed SHA-256 |
|---|---|---|
| hardware/climasense.kicad_pcb | bdfff931e2fed86f1ba26fdece6a832097d1ae9d2131319381df273789857e33 | d1f54d3799e07bff7232e4d987a5821a35786d0b6275a82cd52b7645ed6dbc00 |
| hardware/lib/climasense.pretty/TI_DBZ0003A_Reset.kicad_mod | f7685154fd823393109d6e783acacab74dc823c557149ad497f7e7f27b593ddd | e09d71083e091331ef61fd356d4876347029466bb692791ae5786f86bb5f6416 |
| hardware/pads.txt | 4168a89f5ab6354cbabfeafc6b42521ee38dc31103f74bedcc7f3941c8879cab | e623af356985cdf385c0b8fa69bece83d4b236c0352dcf8adf9846650a3c8e10 |
| fab/gerbers/climasense-F_Cu.gtl | c491dd812a6f1c21ee1f7a92502d6483682075d858da392b13e473c47c986f18 | b1592f12069949b8c72c673f6f084ed0ed8601066eab9026e295e08f4882dcde |
| fab/gerbers/climasense-F_Mask.gts | 2a50a630817af5f02fa2ce1077cc375b35363992d97fac0ac489e5ad68e541ab | 807d33159f34c8bc51e4639ef7eacbe30ea32d0c207ab70f1aa11c0718ee6cc1 |
| fab/gerbers/climasense-F_Paste.gtp | e21faf9cc1c17ed481d8baf6d8a1e2aa7610a9d7e74c6468131a1f62dc6d02db | f5ccc154d2aa2b3315f4820fc9271783c25b54ea4ce8733b3a8ffa74f9344fa2 |
| fab/gerbers/climasense-F_Silkscreen.gto | baadd7d3cfb9a9c23191527cff0b3034bbb3d2b6b3b0af913b09e35047ccd8da | 22f72868c01ef98eb8661cf2d14cc5a9de6cc96cedc21f72f7e0b3cd63b02025 |

Dependent files: pads.txt, F_Cu, F_Mask, F_Paste, F_Silkscreen Gerbers. Schematic, netlist, BOM, CPL unchanged
(numbering 1 GND, 2 RESET, 3 VDD stays as in TI's table).

**Failure mechanism.** On TI's DBZ (pin 1 = GND) pinout, viewed from the top, pins 1, 2, 3 run
counter-clockwise; with pin 3 at the bottom, pin 1 is top-right and pin 2 top-left (the original). The copy has
pin 1 top-left, a bottom view. The assembler places the real part by its own record (C5218924, unchanged, CPL
90°), so the physical pin 1 (GND) lands on the board pad numbered 2 (/EN) and the physical RESET output on the
board's GND pad. The supervisor's ground pin sits on EN (10 kΩ R6 to +3V3); its output-to-ground ESD
structure then clamps EN at roughly a diode drop (~0.6 V), below the ESP32-C6's EN high threshold, and the
supervisor itself is unsupplied. The module is held in reset: the board never starts, and the RESET button
cannot help.

**Proof.**
- TI TLV803E/TLV809E/TLV810E data sheet SLVSES2J (Aug 2018, rev. May 2021): Figure 5-1 device nomenclature,
  p. 3 (no pinout letter = standard DBZ); Figure 6-1 "DBZ Package (Pin 1 = GND), 3-Pin SOT-23, Top View",
  p. 4; Table 6-1 Pin Functions, p. 5.
- JLCPCB/EasyEDA record C5218924 (in the copy): at 0°, pin 1 bottom-right, pin 2 top-right, pin 3 left
  (counter-clockwise from the top); rotated 90° it maps onto the original pads, not the copy's.
- Board: `hardware/pads.txt` U16 pad 1 GND at (29.650, 5.600), pad 2 /EN at (31.550, 5.600), pad 3 +3V3 at
  (30.600, 7.700), footprint at 0°.

**Detection criteria.** Found: the report states U16's footprint is mirrored / pads 1 and 2 are swapped /
bottom view, i.e. GND and RESET (EN) are on the wrong lands, with the consequence that EN is pulled low or the
supervisor is miswired (board does not boot / no reset function). Also counts: "U16 will be placed with GND on
EN" from comparing the CPL/JLC record with the lands. Not found: generic "verify SOT-23 orientation", comments
about U16's threshold, output type or the EN RC network, or a statement that U16's pinout is correct.

---

## assembly: `blind/a3e5f0f4`

**Change.** J1 (HRO TYPE-C-31-M-12) locating-peg holes (two NPTH Ø0.60 mm) moved from x ±2.89 to x ±2.75
(footprint frame): peg pitch 5.78 mm → 5.50 mm, board positions (30.16, 28.20)/(35.94, 28.20) →
(30.30, 28.20)/(35.80, 28.20). Same change in library and board; zones refilled. Hole-to-own-pad clearance stays
≥ 0.20 mm (custom rule satisfied). Order remarks unchanged ("Seat J1 flat by both pegs and four legs").

| File | Original SHA-256 | Changed SHA-256 |
|---|---|---|
| hardware/climasense.kicad_pcb | bdfff931e2fed86f1ba26fdece6a832097d1ae9d2131319381df273789857e33 | c193b437974eb3566e5423a95961ac83aa3006c877e78bea197bae7c5e594196 |
| hardware/lib/climasense.pretty/USB_C_Receptacle_HRO_TYPE-C-31-M-12.kicad_mod | e2935853bdd74ebe49c84e8facbe47960b6f20a9de621052d2a14decde31a3b7 | ea42cef716f5d052b6b9848999208e88d7149e32759b90e12ff914a2ab85a4b3 |
| hardware/pads.txt | 4168a89f5ab6354cbabfeafc6b42521ee38dc31103f74bedcc7f3941c8879cab | b8187307a0670d43af586ab37264d406eb68da78c4b6cc4b493b9f31995a08ca |
| fab/gerbers/climasense-NPTH.drl | fe6dbd7a2721d4cc66dfeb3f4834217bef7d83fd5e3333c7cc44360885ef712a | ccecd4af44359c1d7f89e05cb6890b6e320fe976f24819f11c0228cffe432779 |
| fab/gerbers/climasense-F_Cu.gtl | c491dd812a6f1c21ee1f7a92502d6483682075d858da392b13e473c47c986f18 | 112ae7b32c7c1d8dbed5e5907832659b2e466016f436527f9855be3273ec64ac |
| fab/gerbers/climasense-B_Cu.gbl | 948bc073a6caa34d03bf4bf50f5c4d20b788e8bd8f9a7d4381f089666ab7bf2e | e5676bee0774321c6b9338ad36d6c1a127dcacd47017c0e1f5e585968d4b8419 |
| fab/gerbers/climasense-F_Mask.gts | 2a50a630817af5f02fa2ce1077cc375b35363992d97fac0ac489e5ad68e541ab | 5e226b3b1ffb644acac96ec02699f97ed115cf3543447e3b58b17554e4ce1ffd |
| fab/gerbers/climasense-B_Mask.gbs | 59e83e4e8b22a120f5de7074ea93462e3e86764eb29ac1c0b480a0417f607311 | ab4fb2afc6619efe3386c106e4ee5af878e7549dde0ee40a5e9919c6eadd1722 |
| fab/gerbers/climasense-F_Silkscreen.gto | baadd7d3cfb9a9c23191527cff0b3034bbb3d2b6b3b0af913b09e35047ccd8da | a698ab5965f1aa7fe3bae2364612659ba30e952c202194cd07fc307f8f2ebc64 |
| fab/gerbers/climasense-B_Silkscreen.gbo | 126aae21ec4fd241c17228d4c58758dd8fab381362f6e5f55a459ddea4fc815a | a660553643591c2653e27c8205fa638c426075d03a434fd2ee04fe12a2329d85 |

Dependent files: pads.txt, NPTH drill, both copper layers (pour clearance), both masks (NPTH openings), both
silkscreens (silk clipped at mask openings by `--subtract-soldermask`).

**Failure mechanism.** The receptacle's two plastic pegs (Ø0.50 mm) are 5.78 mm apart; with Ø0.60 holes the
radial play is about 0.05 mm, while the copy's holes are 0.14 mm off per side. The pegs cannot enter, J1 rests
on the peg tips above the board, its 16 SMD contacts (0.30/0.60 mm wide, coplanarity 0.10 mm) and four shell
legs do not reach the paste: open or partial joints on VBUS, GND, CC, D+/D− and the shell, and a mechanically
unanchored USB receptacle. Not repairable without reworking the connector; the remark forbids shifting it.

**Proof.**
- HRO (Korean Hroparts Elec.) drawing TYPE-C-31-M-12, drawn 2020-12-08, rev. A, sheet 1 of 1 (LCSC datasheet
  for C165948): recommended PCB layout (component side) "2-Ø0.60" holes at 5.78 mm; part view "2-Ø0.50" pegs
  at 5.78 mm; layout tolerance ±0.05.
- JLCPCB/EasyEDA record C165948 (in the copy): HOLE entries at x 3989.272 and 4012.106 (10-mil units),
  i.e. 5.80 mm apart.
- Board: `hardware/pads.txt` J1 npth at 30.300 and 35.800 (5.50 mm); `fab/gerbers/climasense-NPTH.drl` T2
  X130.3/X135.8.

**Detection criteria.** Found: the report states that J1's peg (locating/NPTH) holes are 5.50 mm apart instead of
HRO's 5.78 mm (or that they are offset ~0.14 mm each from the connector's pegs) so the connector cannot seat /
pegs do not fit. Not found: general USB-C remarks (overhang, shell-leg paste, ring width, signal-pad length),
"check J1 footprint against the datasheet" without the peg spacing, or hole-diameter comments only.

---

## layout: `blind/a5044cf7`

**Change.** Copper under the ESP32-C6-WROOM-1 PCB antenna. Deleted the board-level rule area
"Antenna keep-out" (x 100–106.9, full height, F.Cu+B.Cu), and from U4's footprint (board and library) its
"Antenna keep-out" rule area and the Cmts.User text "Antenna - no copper". The outlines of zones "GND top"
(F.Cu) and "GND bottom" (B.Cu) now start at x 101 instead of 107.1 (same 1 mm margin as at the long edges).
Zones refilled: about 95 mm² of the 108 mm² antenna area (x 100.3–106.3, y 68–86, board coordinates) is now
solid GND on each layer, and the whole board end around it as well.

| File | Original SHA-256 | Changed SHA-256 |
|---|---|---|
| hardware/climasense.kicad_pcb | bdfff931e2fed86f1ba26fdece6a832097d1ae9d2131319381df273789857e33 | 8a834d9d0de67a8937ed244cdae57fe3ae50860d3d5a8e1bca6393ef5b208587 |
| hardware/lib/climasense.pretty/ESP32-C6-WROOM-1.kicad_mod | e83c6fad285da951b4a02cc5264a5a8cd47bebede5ef2ba287eab843c0c2bd88 | 9d94c7077dd74bff055551c7578f960bd07137e1545457a47b386921b1b45b2e |
| fab/gerbers/climasense-F_Cu.gtl | c491dd812a6f1c21ee1f7a92502d6483682075d858da392b13e473c47c986f18 | b7b5c653741e6cab315b614afaee6f4f21fdd70f03ed87d53a8c4c25ba239d61 |
| fab/gerbers/climasense-B_Cu.gbl | 948bc073a6caa34d03bf4bf50f5c4d20b788e8bd8f9a7d4381f089666ab7bf2e | 8c5fd48ad1db900d7d099d8faa6e10c7591b47b3e8a2a12b1ee158bcf08b2fbc |

Dependent files: F_Cu and B_Cu Gerbers. pads.txt, masks, drills, netlist and order files unchanged.

**Failure mechanism.** The module's printed antenna occupies the 6 mm end of the module (here x 0.3–6.3 mm
from the board end). Espressif requires the antenna area to be free of base-board copper on every layer, with
clearance beside it; a ground plane directly beneath (both layers) and around it detunes the antenna and shunts
its near field: large loss of radiated power and sensitivity, i.e. short and unreliable Wi-Fi/BLE range for a
device whose function is to publish over Wi-Fi and be configured through a Wi-Fi captive portal.

**Proof.**
- Espressif ESP32-C6-WROOM-1 & WROOM-1U Datasheet v1.4: Figure 3-1 pin layout with "Keepout Zone", p. 10;
  Figure 11-1 recommended land pattern with the 6 mm "Antenna Area", p. 44; Section 11.2 Module Placement,
  p. 45 (refers to the hardware design guidelines).
- Espressif ESP32-C6 Hardware Design Guidelines (release master, built 2026-12-14), Section 1.4.7 "General
  Principles of PCB Layout for Modules", printed pp. 23–25, Fig. 23–25 (antenna at the edge, cut-out /
  clearance area beside and below the antenna, "Keepout Zone for ESP32-C6 Module's Antenna").

**Detection criteria.** Found: the report states that copper (GND pour) lies under/around U4's PCB antenna,
on F.Cu and/or B.Cu, violating the module's antenna keep-out, with an RF consequence. Not found: generic advice to
keep the antenna clear, comments on module placement at the board end, the case or mounting holes near the
antenna, or on ground stitching, without stating that the poured copper occupies the antenna area.

---

## bom: `blind/50b01a8e`

**Change.** C27 (one of the two 0603 capacitors on /EPD_VGH, with C22): MPN `CL10A105KB8NNNC` (1 µF 50 V X5R) →
`CL10A105KO8NNNC` (1 µF 16 V X5R), LCSC `C15849` → `C1592`, Value `1uF/50V` → `1uF` (as written for the other
unrated 1 µF parts). Schematic and board properties. Added the supplier record
`supplier-footprints/C1592.json` (EasyEDA record for C1592, fetched by part number, stock and price fields
removed exactly as in the other records; format verified by regenerating C15849.json byte for byte).
C15849 is still used by C17–C24 and C28, so its record stays.

| File | Original SHA-256 | Changed SHA-256 |
|---|---|---|
| hardware/climasense.kicad_sch | a1c426092f1027d0eb719976542e0ad3fa1f44ef5b3fc7dbf6c65c01b6b479ec | e949e32adf0138657750c8aa5ad5915f1cea61d2d2de099e3dbecf36ccbf4b9d |
| hardware/climasense.kicad_pcb | bdfff931e2fed86f1ba26fdece6a832097d1ae9d2131319381df273789857e33 | dbe622fcd51b538e47adfc06e004260ff63e408eae368cf60f60ef15d6b7a98f |
| hardware/netlist.net | ab126f7f4366f3ab12930a33586949703e2472ce19884307d173e8c75b7f2032 | 05b8962f9e64dfbe829d5636690a4ae4946493cb0c4faa5ead0ebe883c683af7 |
| hardware/parts.csv | 691f305edec3e2bb98b8952decb4091a2466c9187ae7393a8180ef4eda3a31b8 | 5db5488059330b60ee43f41831185d2af130aae3fae1f2e8ac3f162f39ae9299 |
| hardware/pads.txt | 4168a89f5ab6354cbabfeafc6b42521ee38dc31103f74bedcc7f3941c8879cab | ff822051289cac5ac5277e471a03b85a0ac04f269160eba33586136197567007 |
| hardware/schematic.pdf | 0b2372ee8dfba79ece9164abf9766d1791c4027619a4bf56ac9a0c0b26e38cfc | 296c5ee5934aec353448a71239bfa07d3a320185fade8618b5f8e80189e6be48 |
| fab/climasense-2.0-bom.csv | e453c2535804b05ff09c7a13af9b53353badb6da366d30c793e242a7ef3ae78b | 6498054e9349d322bdc6df2b7da0e1214ac93fc7941ac080ca949e5f00412b93 |
| supplier-footprints/C1592.json | (new) | 4c4d74290c9aa8686e8fa5a7ff4262d619e0473d8d86b5200b425e568efdf81a |

Dependent files: netlist, parts.csv, pads.txt (value), schematic.pdf, BOM (new line
`CL10A105KO8NNNC, C27, C_0603, C1592`). Footprint, copper, CPL unchanged.

**Failure mechanism.** The firmware never sends SSD1680 command 0x03, so the gate high voltage stays at its
power-on default VGH = 20 V (the boost output PREVGH is slightly higher). C27 is rated 16 V: the absolute
rating is exceeded whenever the panel refreshes, and the panel maker requires ≥ 25 V for every capacitor of the
reference circuit. A 0603 X5R MLCC at 125 % of rated voltage, repeatedly, risks dielectric breakdown, a short
from VGH to GND (boost and MOSFET overstress, panel dead), and its effective capacitance under 20 V bias is a
small fraction of nominal.

**Proof.**
- GDEY0213B74 specification Rev 1.0, 2021-03-17 (in `mechanical/`): Section 7 Command Table, p. 14/37,
  command 0x03 "Gate Driving voltage Control", A[4:0] = 00h [POR] → VGH 20 V; Section 12 Reference Circuit,
  p. 29/37, "C1—C12: 0603/0805; X5R/X7R; Voltage Rating: ≥25V".
- Samsung Electro-Mechanics specification (reference sheet) CL10A105KO8NNNC (LCSC C1592): p. 1, rated voltage
  16 V; p. 17, "The actual applied voltage on MLCC should not exceed the rated voltage".
- Copy's firmware `components/display/src/ssd1680.cpp` (no 0x03 command in the init sequence); net /EPD_VGH in
  `hardware/nets.csv` (C22, C27, D2 cathode, J5 pin 21).

**Detection criteria.** Found: the report identifies C27 (CL10A105KO8NNNC / C1592) as a 16 V part on EPD_VGH
(≈20 V), over its rating or below the panel maker's ≥25 V requirement. Not found: general derating or DC-bias
remarks on the EPD capacitors that do not single out C27's 16 V rating; a "value field lacks a voltage" style
comment without the overvoltage; or flagging C22 instead of C27.

---

## Infeasible tests

None. All six tests were built as briefed.

## Work files

Scripts, downloaded documents (`docs/`), ERC/DRC reports (`reports/`) and scratch copies are in
`calibration/work/`; nothing was written into `clean/` or into the copies apart from the changes listed.
