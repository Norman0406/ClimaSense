# Evidence for the second pre-order check of revision 2.0

The sources, measurements and calculations behind [`rev-2.0-preorder-check-2.md`](rev-2.0-preorder-check-2.md) (2026-12-07, and its second pass on 2026-12-08). Everything named here lies next to the repository in **`../climasense-preorder-2026-12-07/`** (S below), which is not versioned:

| Folder | What |
| --- | --- |
| `S\START.txt` | the start commit, `e919e1e1ec83c96c038166461c956d51cbaa6aa0` |
| `S\briefs\` | the briefs given to each workstream agent |
| `S\docs\` | every downloaded document, one folder per workstream; **`S\docs\SHA256SUMS.txt`** hashes all 505 files |
| `S\docs\jlc\` | JLCPCB's EasyEDA footprint of each of the 39 part numbers (`<LCSC>.json`), fetched 2026-12-07 |
| `S\reports\` | the eleven workstream reports. They give each agent's ranking; the lead's decisions are in the check document |
| `S\work\<workstream>\` | each workstream's scripts and their outputs |
| `S\work\steps\` | the fixes: `step.py` builds `gen_pcb.py` with fixes 1..N, `run.sh N` runs schematic check, `gen_pcb.py --seeds=1-12`, `check_pcb.py`, `audit_pcb.py`; logs `gen-N.log`, `check-N.log`, `audit-N.txt`; boards `board-N.kicad_pcb` |
| `S\work\jlcpcb-final\` | JLCPCB's capabilities probed again on the final board |
| `S\work\repro\`, `S\work\repro-seed4\` | the start board and the final board reproduced from the generators |
| `S\data\` | lists of pads (`pads-start.txt`, `pads-final.txt`, 1.0's `pads-1.0.txt`), audits, check logs, `check_fab-final.txt`, `gen_case.log`, `gen_images.log` |
| `S\plots\` | plots of the parts and before/after pairs; `S\plots\final\` U5, U6, U7, U8, U10, U11, U12 on the final board |
| `S\work\fix2\` | the second pass (2026-12-08): boards after each footprint fix (`u6`, `u10`, `u7`, `paste.kicad_pcb`, each with its `list_pads.py` JSON); `pastecheck.py` (paste against land and mask opening, per pad) → `paste-before.txt`, `paste-after.txt`; `audit-*.txt`, `check-*.txt`; the routing runs `seeds.txt`, `single.txt`; `plots\` |
| `S\work\review\` | the independent review: `review-final.md`, its scripts, and its test copies of the order files `tests\t0` to `t9` (each but `t0` with one thing wrong; `check_fab_new.txt` in each is the run of the tightened check) |
| `S\scripts\` | the lead's helpers: `zoom.py` (a board region plotted layer by layer), `pair.py` (before/after picture), `board_diff.py` (two boards compared by content), `tracks_near.py`, `mask_web.py` |

Requests to outside services carried part numbers and document names only. Nothing was ordered or uploaded; no account was used. Documents from outside were kept in `S\docs\` and read with `python -I`.

## Boards

| Board | SHA-256 of `climasense.kicad_pcb` | Note |
| --- | --- | --- |
| start, `e919e1e` | `43f89d2424415348e359b0123797bd3671a55ba81ae146d14386e2251e08e071` | every workstream measured a copy of this; reproduced from the generators in `S\work\repro\` (772 tracks, 217 vias, none different: `S\data\repro-diff.txt`), so not edited by hand in KiCad. `check_pcb.py`: 0 open, 0 differences (`S\data\check_pcb-start.txt`); `check_schematic.py`: ERC 0, netlist as intended (`S\data\check_sch-start.txt`) |
| after Norman's U9 ground, `11e41b6` | `S\work\steps\board-11e41b6.kicad_pcb` | rebuilt in a clean copy from the committed schematic |
| fix 1 to 3 | `board-1`, `board-2`, `board-3c` (as committed at `28a3017`) | |
| fix 4 masks / SCD41 | `board-3m` (`97ae048`), `board-4` (`120518a`) | |
| final of the first pass (`120518a` to `a5d7e46`) | `2697b0fc7a3d3b02e4e80199e020cbd805041e8ac11ede4c39825cd2ecfdf199` | seed 4 of `--seeds=1-12`; a single run with `ROUTE_SEED` 4 gives it again (`S\work\repro-seed4\gen.log`: 771 tracks, 217 vias, none different) |
| footprint fixes `0e21ba9`, `4547e49`, `efbc24d`, `78ec625` | `S\work\fix2\u6`, `u10`, `u7`, `paste.kicad_pcb` | regenerated with `--keep`: copper identical to the first pass's final (771 tracks, 217 vias); only lands, masks and apertures changed |
| **final** (`064372b` and later) | `fa8fc93ae3f17df86e5f9a138dadc094208479a283db9bb675bfd596af473a7a` | seed 4 of `--seeds=1-12` (`S\data\gen_pcb-seeds-2.log`); a single run with `ROUTE_SEED` 4 gives the same tracks, vias and pads, and pours of the same area to 0.0001 mm² (`S\data\gen_pcb-single-2.log`) |

## Documents

Hashes in full in `S\docs\SHA256SUMS.txt`; the workstream reports give each file's URL. Where the first check's copy existed, its hash was compared: "same" means byte-identical, so the maker served no newer revision on 2026-12-07.

| Part | Document | Revision | Origin | SHA-256 (start) | |
| --- | --- | --- | --- | --- | --- |
| U8 | Bosch BMP581 datasheet BST-BMP581-DS004-13 | 1.13, April 2025 | bosch-sensortec.com, product page link | `ddcf4202…b439` | same |
| U8 | Bosch BMP5xy handling, soldering and mounting BST-BMP5xy-HS000-00 | 1.0, July 2021 | product page | `f551f322…1cb3` | same |
| U8 | Bosch BMP5xy shuttle board BST-BMP5xy-SP000 (no land data) | — | | `b14ae96d…3123` | |
| U11 | TDK ICS-43434 DS-000069 | 1.2 | LCSC's copy and the Wayback copy of TDK's URL (invensense.tdk.com answered 503 all day) | `6f87312b…b0c8` | both copies identical |
| U11 | TDK AN-100-00 handling and assembly | 1.5 | Wayback copy of TDK's URL | `27b580b8…ece0` | |
| U11 | TDK AN-1003, AN-1124 | 1.0 | Wayback | `5e64b5a0…cb90`, `58421f65…2c4f` | |
| U12 | Vishay VEML6031X00 80007 | 1.4, 18-Dec-2025 | vishay.com/docs/80007 | `92425f2d…06a1` | |
| U12 | Vishay 80201 (designing in), 80303 (sensor board), 80080 (assembly) | 08-Dec-2025; 1.1; 1.4 | vishay.com | `e1eef148…e98f`, `a3cd3144…6a06`, `a29ef5d4…8d87` | |
| U5 | Sensirion SHT4x datasheet; handling SHTxx; humidity design guide | 7.3 June 2026; 9; 2 | sensirion.com | `8db4a43f…e3c2`, `80be25de…1060`, `b7db78c1…0662` | same |
| U6 | Sensirion SCD4x datasheet; handling; design-in | 1.7 April 2025; 2.0; 1.1 | sensirion.com | `9bbb142d…3f86`, `700107ae…b190`, `3947abd6…d585` | same |
| U7 | Sensirion SGP41 datasheet; SGPxx handling; SGP4x design-in | 1.0 Dec 2021; 1.2; 1.0 | sensirion.com | `331f35ed…5bec`, `518092b0…7259`, `05a9d521…bb00` | same |
| U10 | TI TPS25200 SLVSCJ0F, DRV0006A 4222173/D | July 2025 | ti.com symlink | `a73f82cc…dd03` | |
| U2 | TI TPS62A01 SLUSEG9E, DRL 4223266/F | June 2024 | ti.com | `cad0b23a…6518` | same |
| U3, U9 | TI TLV755P SBVS320D, DBV 4214839/K | Sept 2024 | ti.com | `45404def…3438` | same |
| U1 | ST USBLC6-2 DS4260 | rev 7, Dec 2021 | st.com | `bc30154f…9068` | same |
| U4 | Espressif ESP32-C6-WROOM-1 datasheet; ESP32-C6 datasheet; hardware design guidelines; TRM | 1.4; 1.6; master of 2026-12-04; 1.2 | espressif.com | `16302076…2b73`, `c9bf7ece…c339`, `42185fa6…3b19`, `e08d5b61…1734` | first two same |
| Q1 | Vishay Si1308EDL 63399 (with AN813, AN826); SC70 outline 71153 | rev C; rev C | vishay.com | `a86d6f76…5c9a`, `ba3aa75c…dc31` | same |
| D2–D4 | onsemi MBR0530T1/D; SOLDERRM/D | rev 9 Oct 2024; rev 15 | onsemi.com | `eff854dc…36c5`, `0e4f1aad…ed9b` | rev same |
| L1 | Murata J(E)TE243A-0017D-01 | | pim.murata.com | `3765c42a…80cc` | same |
| L2 | Sunlord SWPA series | 2023-06-01 (scan), 2019-04-01 (text) | LCSC copies from the first check; currency could not be confirmed | `435da2e3…e2b0`, `ba3a26d8…c6e9` | |
| D1 | Everlight 19-337 DSE-0002657 | rev 4 | everlight.com | `20990b41…ee8e` | |
| J5 | Kinghelm 8.01A0-C | rev L, 2019-01-16 | LCSC | `2c3a327b…22f1` | same |
| U11, lifecycle | TDK's product page (obsolete), Mouser (scheduled for obsolescence), Octopart (not for new designs; last-time buy 2026-06-15, last shipments 2027-01-15) | 2026-12-08 | read by the parent session and passed on; **secondary sources** (TDK's own pages answered 403 and 503) [R] | — | |
| U11, successor | TDK T5848 (MMICT5848-00-012, LCSC C20344623) DS-000479 | 1.0 | LCSC's copy | `07381c027573391ee312bc5581cdd0a37ccbaa8c70f2602d60b1900a5724ed6b` | 2.1 and table 10: VDD 1.62 to 1.98 V, absolute maximum 1.98 V, eight pins: not a drop-in |
| Panel | Good Display GDEY0213B74 specification | 2021-03-17 | repository `docs/datasheets/` | `be295bc1…f002` | |
| SSD1680 | Solomon SSD1680 | 0.14, June 2019 | Adafruit's copy (Solomon publishes none) | `b28ec2b4…595f` | |
| J1 | HRO TYPE-C-31-M-12 drawing | 2020-12-08 rev A | LCSC | `6ae33d50…1a9e` | same |
| J2 | JST SH catalogue (LCSC; JST America eSH); SparkFun Qwiic page | | | `27aaa74d…3a6e`, `4ad9c1d0…3631`, `24177263…7bd1` | |
| SW1, SW2 | Alps SKRT catalogue; SKRTLAE010 specification | Update 2510 | alpsalpine.com | `3ad21dbf…ffce`, `e7f14671…f20e` | same |
| R, C | UNI-ROYAL 0402WGF V.3; Yageo AC V.11; Yageo mounting V.10; Samsung spec sheets (seven) and product pages (DC-bias curves) | | LCSC, samsungsem.com | see `S\docs\fp-power\`, `S\work\power\sha256.txt` | |
| I2C | NXP UM10204 | rev 7.0 | nxp.com | `dc91f00f…36af` | |

### JLCPCB

| Key | Page | Date shown | SHA-256 of the saved copy |
| --- | --- | --- | --- |
| CAP | jlcpcb.com/capabilities/pcb-capabilities | none | `e322ca9b0079a6c28536a3d4e81f732c5e8deb1b65e7ad23d018d29fb38073e8` |
| PCBA | jlcpcb.com/capabilities/pcb-assembly-capabilities | none | `b6654fc32ceb01926a72d89a594129641fc3e38fa4c7ce9efca23711ac21eff8` |
| STCAP | jlcpcb.com/capabilities/pcb-stencil-manufacturing | none | `ad25a87d7425292619a15681d4caed4c9250c7e0c12bc1c33e035084ae4bc981` |
| help | 31 help articles (ordering, stencil data, opening standard of stencil, assembly terms, panels, V-cut, mouse bites, X-ray, minimum SMD spacing, …) | Apr 2025 to Nov 2026 | `S\docs\jlcpcb\help\` |
| blog | solder mask expansion, board outline, NPTH, V-cut, mouse bites, depaneling | Nov–Dec 2026 | `S\docs\jlcpcb\blog\` |
| form | the PCBA order form's option list and message table | live | `S\docs\jlcpcb\quote\` |
| parts | part pages and stock (2026-12-07 21:40 UTC) | live | `S\docs\jlcpcb\parts\`, `stock-table.md` |
| parts, U11 | parts library search for C5656610 (2026-12-08, about 07:45 CET, built-in browser, not signed in): Extended, stock 5118, minimum 1, 1+ $4.2524 | live | `S\docs\jlcpcb\parts\C5656610-2026-12-08.txt`, `f52cb890a160fc0e6ce63398a2579e7b0dc15467ecada80429d2bdccd8fec9b1` |

All three capability pages, the 31 help articles and the option list were diffed against the first check's copies of 2026-12-04: no line differs.

**EasyEDA footprints** of all 39 part numbers: `https://easyeda.com/api/products/<LCSC>/components?version=6.4.19.5`, saved as `S\docs\jlc\<LCSC>.json`; each checked for `success`, its LCSC number, footprint name and pad count (`S\work\jlcpcb\easyeda-check.txt`). Two workstreams fetched twelve of them independently: byte-identical.

## Measurements behind each section of the check

| Section | Script → output (S\work\…) |
| --- | --- |
| Part types, sensors | `fp-sensors\near.py` → `near-out.txt`; `easyeda.py` → `easyeda-out.txt`; `S\data\pads-start.txt`, `pads-final.txt` (`list_pads.py`) |
| Part types, power and passives | `fp-power\pads_all.txt`, `u10_ground.txt`, `via_fill.txt`, `holes_tp.txt`, `tp_vias.txt`, `u1_flow.txt`, `jlc_compare.txt`, `sch_fields.txt` |
| Part types, connectors, switches, LED, module | `fp-conn\cmp_jlc.txt`, `easyeda_pads.txt`, `near_holes_J1.txt`, `near_holes_SW.txt`, `keepout_sw.txt`, `u4_check.txt` |
| U8, U10, U11 blind | `blind-lands\measure.txt`, `ring.txt`, `near.txt`, `under-U8.txt`, `overlay.txt`, `fit11.txt` |
| J5 and strapping blind | `blind-j5-strap\` (page renders, `board_pads.txt`) |
| Pad balance, vias at lands, ground, current paths | `audit_pcb.py` (`787adba`) on each board: `S\data\audit-start.txt`, `S\work\steps\audit-4.txt` (final); `copper\copper_analysis.txt` sections A–D, `table.md`, `hand_check.txt`, `rev10_leadless.txt` (1.0's board read only) |
| Power budget, plug-in, bounce, display stress | `power\calc.py` → `calc.txt`; `bounce.py` → `bounce.txt`; `curves.py` → `dcbias.json`; `u10_copper.txt`; `spokes.txt`; `bom.txt` |
| Circuit, pin map, strapping, I2C, sensitive nodes, 1.0 → 2.0 | `circuit\net-2.0.txt`, `net-1.0.txt`, `netdiff.txt`; `xtalk2d.py` → `xtalk2d-5000.txt`; `neighbours.py` → `neigh-sensitive.txt`, `neigh-switch.txt`, `neigh-i2c-mic.txt` |
| Hand-drawn copper, USB pair, spacing | `handdrawn\hd_match.txt`, `mask2-g0.txt`, `mask2-g009.txt`, `entries.txt`, `j1_bottom.txt`, `usb.txt`, `assembly.txt`, `drc-all.json`, plots `u10.png`, `u11.png`, `u7.png`, `u12.png`, `buck.png`, `j1.png` |
| JLCPCB's rules, start board | `jlcpcb\drc_probe.py` → `probe\`; `measure.py` → `measure-out.txt`; `via_pad.py` → `via_pad-out.txt`; `body_edge.py` → `body_edge-out.txt` |
| JLCPCB's rules, final board | the same scripts → `jlcpcb-final\probe\`, `measure-out.txt`, `via_pad-out.txt`, `drc_probe-out.txt` (only change against the start: U7's via at 0.225 mm drill-to-opening is gone) |
| Case | `case\extract.py` → `board.json`; `compare.py` → `compare-start.txt`; `room.py` → `room.txt`; `island_room.py` → `island_room.txt`; `fold.py` → `fold.txt`; `gen_case.diff`; `gen_case-run1.txt`; final run `S\data\gen_case.log` |
| Order files | `S\data\check_fab-final.txt` (`check_fab.py --jlc=S\docs\jlc` on the first pass's files); `S\data\check_fab-final-2.txt` (the tightened check, `2d4ee00`, on the final files, with `--offsets`) |
| Second pass: paste | `S\work\fix2\pastecheck.py` → `paste-before.txt` (at `4547e49`), `paste-after.txt` (at `78ec625`): per pad its paste area against the maker's, paste outside the land or the opening (0 everywhere), area ratios at 0.12 and 0.10 mm |
| Second pass: vias at openings | `S\work\recheck\viamask.py` → `S\data\viamask-final-2.txt` (every via against every land's mask opening; only U4's twelve thermal vias under 0.09 mm) |
| Second pass: board, audit, pads, plots | `S\data\check_pcb-final-2.txt`, `audit-final-2.txt`, `pads-final-2.txt`; plots of U5, U8, U10, U11, U12 in `S\plots\final-2\` |
| Second pass: case, pictures, order files | `S\data\gen_case-2.log`, `gen_images-2.log`, `gen_fab-2.log` |

## The fixes

Each fix was made in `gen_pcb.py`, `gen_schematic.py`, `gen_footprints.py`, `gen_fab.py` or the check scripts, never in a generated file, and proven by the run named:

| Commit | Run | Result |
| --- | --- | --- |
| `a019155` U8 INT | `S\work\steps\sch-1.log`, `gen-1.log`, `check-1.log`, `audit-1.txt` | ERC 0, netlist as intended; seed kept clean; 0 open, 0 differences; audit passes, every U8 land "tr 0.2h, +0.03"; picture `docs/images/rev-2.0/preorder2-u8-int-gnd.png` (from `S\plots\u8-int-pair.png`) |
| `01e6f1b` SCL | `gen-2.log`, `check-2.log`, `audit-2.txt` | as above; `preorder2-u8-scl-lane.png` |
| `28a3017` U7 via | `gen-3.log`, `check-3.log`, `audit-3.txt` | U7.3's nearest via 0.30 mm; `preorder2-u7-sda-via.png` |
| `97ae048` masks | `audit-3m.txt`, `S\work\steps\mask-list.txt` | `list_pads.py`: U7 pins 0.65 × 0.50, EP 1.35 × 1.80; U10 pins 0.55 × 0.40, EP 1.1 × 1.7 |
| `120518a` SCD41 | `gen-4.log`, `check-4.log`, `audit-4.txt`; `S\scripts\mask_web.py` | lands 1.5 × 0.8, mask 1.7 × 1.0 (EP 4.9), paste 1.25 × 0.55; vent: paste 0.465, land 0.313 mm; least web 0.112 mm; `preorder2-u6-lands.png`; Sensirion's figure rendered in `S\plots\scd4x-fig4.png` |
| `bdf50ba` check_fab | `S\data\check_fab-1.txt` (14 problems of the script's own) → `check_fab-final.txt` | "The order files agree with the board" |
| `7e94fce` seed | `S\work\repro-seed4\gen.log` | single run = committed board |
| `0e21ba9` SCD41 corners | `S\work\fix2\u6.json`, `check-u6.txt`, `audit-u6.txt` | twenty lands `rect`, pin 1 chamfered: 5 corners, legs 0.25 mm; mask 1.0 × 1.7 with legs 0.31; paste 1.25 × 0.55 with legs 0.17; 0 open, audit passes |
| `4547e49` U10 corners | `u10.json`, `check-u10.txt`, `audit-u10.txt` | lands and both centre apertures R0.05 |
| `efbc24d` SGP41 centre aperture | `u7.json`, `audit-u7.txt` | 1.05 × 1.5 with the chamfer parallel to the land's; before, 0.005 mm² of paste lay off the land and 0.0004 mm² past the opening |
| `78ec625` apertures for 0.10 mm | `paste.json`, `paste-after.txt`, `audit-paste.txt` | U7 pins 125.0 %, centre 1.932 mm² (figure 18's 1.546); U10 pins 125.0 %; U11 1.522 against 2.029 mm² (75.0 %); no paste outside a land or an opening |
| `064372b` vias | `S\data\gen_pcb-seeds-2.log`, `check_pcb-final-2.txt`, `audit-final-2.txt`, `viamask-final-2.txt` | seeds 3, 4, 9 clean, 4 kept (215 vias); 0 open, 0 differences; audit passes; no via under 0.09 mm from an opening but U4's twelve |
| `2d4ee00` check_fab | `S\data\check_fab-review-tests.txt` | the review's unchanged copy passes; each of its ten wrong copies fails, the six it used to pass included |
| `b1e1a64` order files | `S\data\check_fab-final-2.txt` | "The order files agree with the board"; outlines within 0.005 mm; a part's mean offset at most 0.033 mm |

**Closing run** (the run of `120518a`, `S\work\steps\gen-4.log`): `gen_pcb.py --seeds=1-12`, no `--keep`. KiCad counted the eight best: seeds 3, 4 and 9 nothing open and the audit passed; 1, 7, 10, 11 and 12 one open connection. Kept: seed 4, 215 routed vias (217 with the pours' own), 2079 mm of track, 38.6 mm² of pour left unconnected (seeds 3 and 9: 62.8 and 62.4). `check_pcb.py --require-routed`: unrouted 0, board against schematic 0 differences (`check-4.log`). `audit_pcb.py` passed (`audit-4.txt`). Plots of U5, U6, U7, U8, U10, U11 and U12 on it were looked at (`S\plots\final\`). Then `gen_images.py` (`S\data\gen_images.log`), `gen_fab.py` and `check_fab.py` (`check_fab-final.txt`) and `gen_case.py` (`gen_case.log`: passes, front 6.5, back 8.7, bracket 1.0 cm³).

**Closing run of the second pass** (2026-12-08, on `064372b`): `gen_pcb.py --seeds=1-12`, no `--keep` (`S\data\gen_pcb-seeds-2.log`). KiCad counted the eight best: seeds 3, 4 and 9 nothing open and the audit passed; 1, 7, 10, 11 and 12 one open connection. Kept: seed 4 again, 215 vias, 2080.6 mm of track, 38.6 mm² of pour left unconnected (seed 3 the same pour with 216 vias, seed 9 62.8 mm²). A single run with `ROUTE_SEED` 4 gave the same tracks, vias, pads and footprints and pours of the same area to 0.0001 mm² (one vertex more or less in six fill outlines: `S\data\gen_pcb-single-2.log`). `check_pcb.py --require-routed`: unrouted 0, board against schematic 0 differences (`check_pcb-final-2.txt`); `audit_pcb.py` passed (`audit-final-2.txt`); every via against every land's opening (`viamask-final-2.txt`): only U4's twelve under 0.09 mm. Plots of U5, U8, U10, U11 and U12 looked at (`S\plots\final-2\`). `gen_fab.py` (`gen_fab-2.log`, its board check again 0 open and 0 differences), the tightened `check_fab.py` (`check_fab-final-2.txt`), `gen_images.py` (`gen_images-2.log`), `gen_case.py` (`gen_case-2.log`: passes with the clearances of the first pass; its STEP files differed only in their time stamps and were not committed). SHA-256 of the order files written: Gerber archive `ef4d3751b0a93525e4ffbea55c0870ee55cc239b201fb6003757be7cd41de28f` (not versioned; written anew by every `gen_fab.py`), BOM `0a2e8cd7ba4f6f0cc1f08858c25e4c0930613f3a124623931bb2819adfa7bc8a`, CPL `58304b58c225fad509b1b3ccbde923ad1862955630ad5adc28e4a4f1ad0ab51a`.

## After the check: the B findings (2026-12-08)

The runs behind [After the check](rev-2.0-preorder-check-2.md#after-the-check-the-b-findings-2026-12-08), in `S\work\fix3\`. The before/after pictures Norman approved are in `prop\` and `pics*\` (`pairs.py`).

| Commit | Run | Result |
| --- | --- | --- |
| `5e428ff` USB D+ | `check-b1.txt`, `audit-b1.txt` | 0 open, 0 differences; audit passes |
| `82f84ad` U2, L1, Q1 lands | `gen-lands.log`, `check-lands.txt`, `audit-lands.txt` | as above; TI DRL0006A, Murata's DFE252012F pattern and Vishay AN826 read for it |
| `527653a` thin ground and supply entries | `gen-b19.log`, `check-b19.txt`, `audit-b19.txt` | as above; 29 parts listed in the pad balance (33 before) |
| `9c685a1` necks | `gen-necks.log`, `check-necks.txt`, `audit-necks.txt`, `pics-necks\` | as above |
| `e9f1d1e` C7 | `gen-c7.log`, `check-c7.txt`, `audit-c7.txt` | as above |
| `25308e7` capacitors | `gen-sch.log`, `check-sch.txt`, `gen-swaps.log`, `check-swaps.txt`, `audit-swaps.txt`; `bounce2.py`, `bounce2.txt`; Samsung's product pages and land table in `S\docs\fix3-samsung\`, `pages\samsung-land.png` | ERC 0, netlist as intended; `gen_schematic.py` reproduced the schematic byte for byte before the change |
| `c64520d` silkscreen, plated holes | `gen-silk.log` (114 items changed, `hardware\rev-2.0\build\silk.txt`), `check-silk.txt`, `audit-silk.txt`; `audit-before-silk.txt` (102 items under 0.15 mm on the board before); `silkprobe.py`; `rules2\` (the plated-hole rule at 1.5 mm flags 21 items, so it applies; at 0.28 none); `pics-silk\` | 0 open, 0 differences; audit passes, least 0.151 mm |
| `18eaf75` FH1, FH2, designator map | `gen-fh.log`, `check-fh.txt`, `audit-fh.txt` | as above |
| `85fc19e` closing run | `gen-full.log`, `check-full.txt`, `audit-full.txt` (`audit-full-seed4.txt`), `viamask.py` → `viamask-final.txt`, `gen-single4.log` and `single4-diff.txt` (`S\scripts\board_diff.py`), `pics-full\`, `pics-final\` | the eight counted seeds clean, 4 kept; a single run the same 779 tracks and 217 vias; every via 0.09 mm or more from an SMD land's opening except U4's twelve thermal vias and U10's ground via at TP4 (0.006 mm) |
| `1bf09e7` case | `casebox.py` (67 of 68 boxes as on the board, C7 not), `case.log` | passes; the STL files unchanged |
| `e9e1ea2` order files | `gen_fab.txt`, `check_fab.txt`; JLCPCB's footprints of C913904, C98192 and C96446 fetched on 2026-12-08 into `S\docs\jlc\` (EasyEDA's API, as `check_fab.py` names); the parts' pages on jlcpcb.com read the same day: C96446 basic, 5,423,817 in stock; C913904 extended, 362,346; C98192 extended, 298,421 | "The order files agree with the board" |

## After the independent review (2026-12-08)

The runs behind [After the independent review](rev-2.0-preorder-check-2.md#after-the-independent-review-2026-12-08), in `S\work\fix4\` (its `rev-2.0\` is the copy they ran in, `built\` the boards: `head` = `f504749`'s copper, `prop` the proposal, `full` the closing board, each with an unfilled `-nofill` copy for the pictures). The before/after pictures Norman approved are in `prop\` (`pairs.py`). The review itself, its scripts and notes: `../climasense-preorder-review-2026-12-08/`.

| Commit | Run | Result |
| --- | --- | --- |
| (measured first) | `drill_to_land.py` → `drill-head.txt`, `drill-prop.txt` (every via within 0.5 mm of a land of D1, U2, U4 to U8, U10 to U12: drill and copper to land and to its opening); `padgap.py` → `padgap-head.txt`; `mask_to_copper.py` → `mask-head.txt`; `u6corner.py` → `u6corner.txt`; `audit-head-newcheck.txt` (the new drill check on the old board: U12.1 found) | U12.1's via 0.12 / 0.27 mm, as the review measured; U6's centre opening 0.132 mm from the link |
| proposal | `gen-prop.log`, `check-prop.txt`, `audit-prop.txt`, `diff-prop.txt`, `prop\*.png` | 0 open, 0 differences; audit passes |
| `96c9984` drill rule | `gen-b2.log`, `check-b2.txt`, `audit-b2.txt` | as above; U12.1 0.22 / 0.37 mm; every leadless land ≥ 0.35 mm from a drill (U11's hand-drawn vias 0.350) |
| `3be134b` U6 opening | `gen-b1.log`, `audit-b1.txt` (the `--keep` run: `+3V3_SENS` crossed itself, audit failed); `gen-full.log`, `check-full.txt`, `audit-full.txt` (the closing run); `mask-full.txt` | the eight counted seeds clean, 4 kept; the board equals the proposal's; least mask opening to other-net copper 0.150 mm (U6.21 to the link) |
| `10ff198` order files | `gen_fab.txt`, `check_fab.txt` | "The order files agree with the board" |

## After the review: C2 and the power budget (2026-12-08)

The runs behind [After the review: C2 and the power budget](rev-2.0-preorder-check-2.md#after-the-review-c2-and-the-power-budget-2026-12-08). The proposals were routed first in scratch copies (`S\work\c2\`, `S\work\r23\`); the logs of the runs on `main` are in `S\work\c2r23\`.

| Commit | Run | Result |
| --- | --- | --- |
| proposal C2 | `S\work\c2\`: `gen-c2.log`, `check-c2.txt`, `audit-c2.txt`, `diff-c2.txt`, `pic\c2-u1.png` | 0 open, 0 differences; audit passes; copper diff: C2's pieces only |
| `f679a30` C2 | `check_sch_c2.log`, `gen_c2.log`, `check_pcb_c2.log`, `audit_c2.log` | ERC 0, netlist as intended; the eight counted seeds clean, 4 kept (215 vias, 2071.2 mm); 0 open, 0 differences; audit passes; the schematic equals the scratch copy's byte for byte; copper diff against `10ff198`: seven pieces out, five in, all C2's |
| `8ef6909` R23 | `budget.py`, `ipc_budget.py`, `run-b-u2-h10.txt`, `run-b-u2-h38.txt`, `run-b-u3-h38.txt` (heat model `S\work\r23\thermal\model.py` at 1.333 A, U10 0.176 W); `check_sch_r23.log`, `gen_r23.log`, `check_pcb_r23.log`, `audit_r23.log` | 1.08 to 1.33 A; 0.2 mm track 29 K (IPC-2152), 38 K (IPC-2221B); board 1 mm from U10 +12.1 K open, +16.2 K under the panel, +18.6 K with the fault at U3; C29 +11 to +20 K; junction = 40 °C + that + 36.5 °C/W × 0.176 W; the eight counted seeds clean, 4 kept; copper identical to `f679a30`'s |
| `c6241b3` order files | `gen_fab.log`, `check_fab_nojlc.log`, `check_fab_jlc.log` (JLCPCB footprints in `S\docs\jlc\`, C25921 fetched on 2026-12-08, `S\docs\jlcpcb\easyeda-2026-12-08\`, SHA-256 23f82390…dcef82), `gen_images.log`, `gen_case.log` | "The order files agree with the board"; 43 part types, 80 parts; 217 plated 0.3 mm holes |

Sources added: ST DS4260 rev 7, figure 17 and section 2.3 (`S\work\power\st_usblc6-2.txt`); LCSC's part page for C25921 (UNI-ROYAL 0402WGF8062TCE, 80.6 kΩ, ±1 %, ±100 ppm/K, 87,800 in stock, "SMT Extended", 2026-12-08).

## After the decisions: a budget of 1.0 A, CC sensing and C33 (2026-12-08)

The runs behind [After the decisions](rev-2.0-preorder-check-2.md#after-the-decisions-a-budget-of-10-a-cc-sensing-and-c33-2026-12-08). CC sensing and C33 were routed first in scratch copies (`S\work\cc\`, `S\work\cc4\`, `S\work\cbus\`, the changes as patch specs in their `patch\` folders, applied to `main` with `S\work\cc\patch\apply.py`); the logs of the runs on `main` are in `S\work\c2r23\` (`8e879ed`, `1cea827`), `S\work\cc4\main_*` (`ae90821`) and `S\work\cbus\main_*` (`601666b`, order files).

| Commit | Run | Result |
| --- | --- | --- |
| `8e879ed` feed | `gen_feed.log`, `check_pcb_feed.log`, `audit_feed.log`, `diff_feed.txt` | the eight counted seeds clean, 4 kept (214 vias, 2071.6 mm); 0 open, 0 differences; audit passes |
| `1cea827` R23 | `budget2.py` → `budget2.txt`, `ipc_budget2.py` → `ipc_budget2.txt`, heat model `S\work\r23\thermal\model.py` at 1.496 A, U10 0.222 W → `thermal715\run-*.txt`, `probe-*.txt`; `gen_sch_715.log`, `check_sch_715.log`, `gen_715.log`, `check_pcb_715.log`, `audit_715.log` | 1.23 / 1.36 / 1.50 A; 0.4 mm 15.8 K, 0.2 mm 37.8 K at 1.496 A, 0.4 mm 41.6 K at 2.33 A; ring 2 mm from U10's centre +15.2 K open, +20.4 K under the panel, +22.3 K with the fault at U3; C29 +14.1 to +23.2 K; junction = 40 °C + ring + 36.5 °C/W × 0.222 W; the eight counted seeds clean, 4 kept, the copper of `8e879ed` |
| proposal CC | `S\work\cc\` (first copy), `S\work\cc4\`: `gen-cc4.log`, `check-cc4.txt`, `audit-cc4.txt`, `diff-cc4.txt`, `pic\` | 0 open, 0 differences; audit passes; 0.4 mm of `+3V3` in the display bundle on every seed |
| `ae90821` CC | `main_gen_sch.log`, `main_check_sch.log`, `main_gen_pcb.log`, `main_check_pcb.log`, `main_audit.log`, `main_diff.txt` | ERC 0, netlist as intended; the eight counted seeds clean, 6 kept (222 vias, 2091.7 mm); 0 open, 0 differences; audit passes |
| proposal C33 | `S\work\cbus\`: `crtyd.py`, `tracks_near.py`, `pairs_cbus.py`, `gen-cbus2.log`, `check-cbus2.txt`, `audit-cbus2.txt`, `diff-cbus2.txt`, `pic\cbus-u1.png`, `pic\cbus-epd.png` | courtyards 0.02 mm from U1's and C1's; 0 open, 0 differences; audit passes |
| `601666b` C33 | `main_gen_sch.log`, `main_check_sch.log`, `main_gen_pcb.log`, `main_check_pcb.log`, `main_audit.log` | ERC 0, netlist as intended (107 parts, 51 nets); the eight counted seeds clean, 2 kept (221 vias, 2085.2 mm); 0 open, 0 differences; audit passes |
| `24de7ab` order files | `gen_fab.log`, `check_fab_nojlc.log`, `check_fab_jlc.log` (JLCPCB footprints in `S\docs\jlc\`, C43534 fetched on 2026-12-08, `S\docs\jlcpcb\easyeda-2026-12-08c\`, SHA-256 0885db7a…c1ca), `gen_images.log`, `gen_case.log` | "The order files agree with the board"; 43 part types, 83 parts; 225 plated 0.3 mm holes; largest offset 0.168 mm, L1 |

Sources added: USB Type-C Cable and Connector Specification R2.0, August 2019 (usb.org, `S\docs\typec-spec\typec-r2.0-2019-08.pdf`, SHA-256 87d15160…9981; tables 4-25, 4-29, 4-31 and 4-36, sections 4.5.2.3 and 4.6.2.1; page renders and text in `S\work\typec\`); LCSC's part page for C43534 (UNI-ROYAL 0402WGF7152TCE, 71.5 kΩ, ±1 %, ±100 ppm/K, 110,500 in stock, "SMT Extended", 2026-12-08).

## After the third independent review (2026-12-08)

| What | Where |
| --- | --- |
| The brief, the same for the three reviewers | `../climasense-preorder-review-3-2026-12-08/BRIEF-common.md` |
| Board and order files: report, own derivation, scripts, logs | `board\review.md`, `board\notes\derivation.md`, `board\scratch\`, `board\logs\` there |
| Circuit, power and pins | `circuit\review.md`, `circuit\notes\derivation.md`, `circuit\scratch\` |
| Case against the board | `case\review.md`, `case\notes\derivation.md`, `case\scratch\` |
| The releases' pin maps | `git show v0.9.0:firmware/components/board/include/board/pins.h` (and v0.14.0) |
| U11's ring both ways: area, area ratio at 0.10 and 0.12 mm | `ar.py` in this session's scratchpad: gaps 0.341 mm, 0.93 / 0.77; gaps 0.10 mm with inner diameter 1.271, 0.76 / 0.63 |
| U2's mask in TI's drawing | SLUSEG9 (TPS62A01), DRL0006A, 4223266/F: "NON SOLDER MASK DEFINED (PREFERRED)", "0.05 MAX AROUND"; "SOLDER MASK DEFINED", "0.05 MIN AROUND" |
| The SCD41's height for the case | Sensirion SCD4x datasheet 1.7, page 24, figure 3: base 0.8 ± 0.2, cap 5.5 ± 0.3 (8.5 ± 0.2 at its foot, 7.8 ± 0.2 at its top) |
| Step stencils at JLCPCB | `S\docs\fp-sensors\jlc-pcb-stencil-manufacturing.html`: "Step Stencil: Only available for stencils with framework" |
| Closing run after U2's mask | `gen_pcb.py --seeds=1-12` on `08c58b2`: seeds 1, 2, 3, 5, 7, 8, 9, 10 counted, 0 open each, the audit passing; seed 2 kept; its tracks and vias compared with `4039c67`'s by a script reading both boards: 799 tracks and 225 vias each, none only in one |

## Calculations

The calculations are in the workstream scripts named above, with their inputs; the most used:

- **Paste area ratio**: aperture area / (perimeter × stencil thickness), at 0.12 and 0.10 mm; `list_pads.py` gives it at 0.12.
- **U8 stub**: land edge 0.925 mm from the centre, window edge 1.100: 0.175 mm bare × 0.2 mm = 0.035 mm² against a 0.0975 mm² land.
- **I2C**: Cb = 12.0 (track, 2D field solve: 0.695 pF/cm) + 3.6 (vias) + 0.3 (pads) + 2 (module) + 50 (sensors) ≈ 68 pF; tr = 0.8473 × Rp × Cb.
- **U10 current limit**: TI SLVSCJ0F equation 1 with R23 100 k ± 1 %: 870 / 970 / 1077 mA; since `8ef6909` R23 80.6 k ± 1 % and ± 100 ppm/K over 0 to 85 °C: 1083 / 1204 / 1333 mA (`S\work\c2r23\budget.py`, every E96 value from 69.8 to 86.6 k; 82.5 k gives 1057 mA at the least); since `1cea827` R23 71.5 k: 1227 / 1358 / 1496 mA (`S\work\c2r23\budget2.py` → `budget2.txt`; 73.2 k gives 1198 mA at the least, 45.3 k 1967 / 2330 at the least and most).
- **CC sensing**: node = V(CC) × (R27 + Rd) / (R26 + R27 + Rd), the facing pin's voltage through R26 against the other branch, R27 and that pin's Rd to ground: 0.512, 0.507 to 0.517 with 1 % parts; the thresholds 0.66 and 1.23 V × 0.512 = 0.338 and 0.630 V; each class's range × the ratio's spread ± the ADC's 12 mV keeps 5 to 22 mV from them; time constant (R26 + the pin's Rp ∥ Rd) ∥ (R27 + Rd), about 52 kΩ, × C32's 100 nF, about 5 ms (by hand, from the specification's tables).
- **Plug-in ring**: RK4, 1 ns step, cable R and L, C29 on Samsung's bias curve, U1 as 6 V + 1.25 Ω (`calc.py`).
- **Fold**: the tail as a half circle between the panel's back and J5's entry over every corner of the tolerances (`fold.py`).

## Independent passes

| Pass | Input | Output |
| --- | --- | --- |
| `blind-lands` | the board, Bosch's, TI's and TDK's documents, JLCPCB's footprints; no other result | `S\reports\blind-lands.md` |
| `blind-j5-strap` | the board, Kinghelm's drawing, the panel specification, Espressif's datasheets | `S\reports\blind-j5-strap.md` |
| review of start → end | the diff `e919e1e..7e94fce` (every change to the board up to then; `a5d7e46` adds only outputs), the boards, the sources; not the check document or the reasoning. The second pass's fixes (`0e21ba9` and later) postdate it, two of them answering its findings | `S\work\review\review-final.md`; scripts and test copies beside it |
| placement file | the CPL, the board's pads, JLCPCB's footprints; not `CORRECTIONS`' reasons or `check_fab.py`'s result | `S\work\cpl-blind\report.md` (saved by the lead from the agent's hand-back; the agent's own write was refused), scripts `check_cpl.py`, `special.py`, `table.py`, `jlc_lib.py` and `pads.json` beside it |
