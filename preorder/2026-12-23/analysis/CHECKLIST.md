# Checklist, lead's own pass (phase 6), 23 December 2026

Candidate `95c2111`. Status: **V** verified, **F** finding (ID in `../findings/FINDINGS.md`), **N** not applicable, **G** gap. Class: M measured, R read, C calculated, 1.0 proven on
revision 1.0's board, X cannot be shown without parts. Pointers: `ev/` = `evidence/`, `fi/` = `findings/`. Reports with planted faults count only for what the plant did not touch;
the masked places are covered by the `clean-*` reports. All four are in (24 December): they confirm the rows below and add no hold.

## 0. Repeatability

| Item | Status | Evidence |
|---|---|---|
| Generators reproduce footprints, board, order files | V, M | `ev/compare-board.txt` (0 differences), `ev/compare-gerbers.txt` (XOR 0.0 mm²), BOM and CPL byte-identical; ZIP differs by time stamps and polygon start points |
| Order files from the final board with fresh pours | V, M | `ev/gen_fab.log`, `ev/check_fab.log`; two blind reviewers plotted again with 0 pixels different (`fi/blind-footprints-2.md` 4) |
| Design rules against JLCPCB's published limits today | V, M + R | Board rules: track and space 0.15, via 0.3/0.5 min, ring 0.1 min (used 0.15), hole to hole 0.5, plated pad hole to copper 0.28, edge 0.3. JLCPCB 23 Dec 2026: 0.10/0.10, via 0.15/0.25, plated ring 0.18 (used 0.20 at J1, 0.30 at J6), pad hole to hole 0.45, plated hole to track 0.28, unplated 0.20, routed edge 0.20, green dam 0.10, unplated hole at least 0.50 (U11's port 0.50, at the limit), plated slot at least 0.50 (0.60) |
| Exclusions and waivers | V, M | `climasense.kicad_pro`: 0 DRC exclusions, no ERC exclusion; five DRC tests off (footprint filters, footprint type, courtyard missing, via centring, tuning profile), none hides a fault found otherwise; ERC 0 |
| Schematic, board, firmware and documented interfaces agree | V, M | `ev/check_schematic.log`, pin map 29 of 29 (`fi/blind-circuit.md` 6); ID divider on IO2 |
| BOM, placement and board agree | V, M | `ev/check_fab.log`: 55 lines, 111 parts; `ev/lead/place.txt` |

## 1. Circuit

| Item | Status | Evidence |
|---|---|---|
| ERC clean, netlist as intended | V, M | `ev/expected_netlist.json` built in memory, 142 parts, 69 nets, equal |
| Every IC pin, unused pins, external parts | V, R + M | `fi/blind-circuit.md` 6, `fi/blind-footprints-1.md` and `-2.md` pin tables (three readings of each pinout); reference circuits: divider F13 |
| Straps, resets, sequencing, slow ramps, partial power | V, C; F49, F50 | `fi/blind-circuit.md` 3.2, `CORNERS.md`; strap and address notes in the first export: rechecked blind in `fi/clean-circuit.md` |
| Input to load, protection present, polarity, source identification, inrush | V, C; F01, F02, F48 | same; 4.7 µF on VBUS (USB 2.0 limit 10 µF), inrush 7 mA |
| Attach, interruption, reconnection, downgrade, shorts | V, C; F02, F03, F39 | `fi/blind-circuit.md` 3.3, 6 |
| Component faults and foreseeable misuse, stop, hazards | V, C; F11 | U15 2.0 A, F1 0.1 A, U13/U14; no hazard named by circuit, layout, pre-mortem; unattended use is not cleared |
| Safeguards keep normal operation | V, C; F44, F51 | F1 6 Ω cold; U13 at least 238 mA |
| Loads and coincident peaks per mode | V, C | `fi/blind-circuit.md` 3.4 |
| Converters, regulators, inductors, rectifiers, capacitors under peak stress | V, R + C; F13 | same; loop stability and load step not measurable here: **G** (no oscilloscope, no SPICE), bounded by the maker's LC table |
| Backfeed, logic levels, addresses, pull-ups, rise time | V, C | `fi/blind-circuit.md` 6; I²C 275 kHz, 2.2 kΩ, 0.13 to 0.19 µs of 0.3 µs |
| Passives: function, voltage, dielectric, corners | V, C + R | `CORNERS.md`; panel capacitors 50 V X5R at 20 V |
| ESD on accessible interfaces | V, R; F48 | U1 at D+/D−; CC behind 100 kΩ |

## 2. Parts and BOM

| Item | Status | Evidence |
|---|---|---|
| Number behind each line matches value, rating, package | V, M + R | `ev/jlc-validate.txt`; `fi/blind-bom.md` table; C27's line in `fi/clean-bom.md` |
| Stock for two units plus spares, tier, lifecycle, alternative | V, M; F09, F36, F37, F41, F52 | `ev/jlc-stock-2026-12-23.txt`: 55 of 55 in stock |
| Temperature range | V, R | `fi/blind-bom.md` 5; panel 0 to 50 °C and SCD41 narrowest |
| Reflow and moisture limits | V, R; F08, F26 | JLCPCB Standard 240 ± 5 °C (read today); SCD41 and SGP41 245 °C |
| Order settings | V, R | `docs/hardware/ordering.md`, "Board options", "Assembly options"; F05, F22, F27 |

## 3. Footprints and pinouts

| Item | Status | Evidence |
|---|---|---|
| Pad to pin to net, view, mirroring | V, R + M | both footprint reviewers and the circuit reviewer; J1, D6, U16 once more in `fi/clean-footprints.md` |
| Exact package variant | V, R | same |
| Lands, mask, paste against every maker drawing | V, R + M; F15, F16, F28 | same; mask expansion measured, `ev/lead/mask.txt`: 0.05 mm on 101 parts, 0.025 at U2 and U15, 0.07 at U16, 0.10 at D6 and U6, 0 at J1, J5's anchors, J6, SW1, SW2, U4 and the lands C6.1, U1.3, U3.2 (each justified in `footprints.md`) |
| Land drawing read by centres, gaps, spans | V, R | both footprint reports; `ev/list_pads.txt` |
| Area and aspect ratio, exposed pads, volume | V, M | `ev/lead/mfg.txt`: 391 openings, lowest area ratio 0.78 (U8), lowest aspect ratio 2.5 (U15); none below 0.66 or 1.5. Coverage: U6 55 %, U7 93 % (Sensirion's 1.05 × 1.5 mm at 125 µm by volume), U13/U14 87 % (TI 88 % at 125 µm), U15 82 % and 93 % (TI's own figures), U11 51 to 59 % (F15). All makers state their own figure, so the 50 to 80 % screen does not apply |
| Polarity, pin 1, switches, mating order, folding | V, R + M | `fi/blind-assembly.md` 4, `fi/blind-footprints-2.md` 5.3 |
| Placement file: rotation, centre, pad for pad | V, M | `check_fab.py`; own reconstruction from the raw drawings without its code, `ev/lead/place.txt`: 111 parts, no pad on a wrong number |
| Active exceptions of `check_fab.py` | V, M; F53 | see below |
| Courtyards | V, M | DRC; no overlap |

**Exceptions of `check_fab.py`.** Without the exceptions the check would stop at three parts; each stands on geometry measured here:
- `SHIFT_TOL_OF` C1855726 (U1), 0.06 instead of 0.05 mm: JLCPCB draws the rows 1.90 mm apart, TI's lands are 2.20 mm. Own reconstruction: pins 1 and 2 at +0.150 mm, pin 3 at −0.150 mm along
  the pad, 0.000 across. The part is centred, the mean of 0.050 mm comes from two pads against one. The lead lies on the land (land 0.95 mm long).
- `JLC_EXTRA_PADS` C5221601 pad 5 (U5): Sensirion advises against soldering the die pad (datasheet p. 16); our footprint has none on purpose (F16).
- `JLC_OWN_LANDS` C165948 (J1): the twelve contact lands lie 0.198 mm from JLCPCB's in one direction, both pegs within 0.010 mm of their holes. Seating is by pegs and legs. Not a loss of contact: HRO's own land.
- `JLC_PAD_NAMES`: numbering only; every renamed pad lies on the land it names in the own reconstruction.
- `JLC_SECOND_DRAWING` C404027: no line of the BOM uses this number since 14 December. It has no effect (F53).

## 4. Soldering and assembly

| Item | Status | Evidence |
|---|---|---|
| Tombstoning, skew, copper balance | V, M | `ev/audit_pcb.log` "Pad balance", `fi/blind-assembly.md` 4, `fi/blind-footprints-2.md` 8 |
| Vias at pads | V, M | none in a leadless land except U4's twelve as Espressif draws |
| Mask dams | V, M | smallest 0.15 mm (JLCPCB 0.10 green) |
| Cleaning, solvents, conditioning | V, R | remark; SHT45 and SGP41 makers' sheets |
| Finish | V, R | ENIG |
| Heavy or tall parts | V, R | one side only, rails clear |

## 5. Mechanical

| Item | Status | Evidence |
|---|---|---|
| Ceramics: size, direction, distance | V, M | `ev/lead/mfg.txt`: none larger than 0805, so no soft termination needed by the policy. Nearest to a long edge: C45, C47 1.83 mm, C6 2.1, C34 2.3, all parallel. Perpendicular ones (C9, C26, C44, C17 to C24) stand 5.3 mm or more from the long edges. C9 lies 1.93 mm beside a slot, parallel to it: F05 |
| Board against J1's pegs, J5, screws | V, M + R | `fi/blind-assembly.md` 4; J1's peg spacing in `fi/clean-footprints.md` |
| Edge clearance by process | V, M | pours 1.00 mm at the long edges, tracks 0.70 mm (policy: 1.0 and 0.4), SW1/SW2 frame lands 0.40 mm; routed tabs, no V-cut |
| Heights against frame, bracket, case | V, M | `fi/blind-assembly.md` 4 (own voxel model); case script not runnable here (F54) |

## 6. Layout, electrical

| Item | Status | Evidence |
|---|---|---|
| DRC, open connections, parity | V, M | `ev/check_pcb.log` |
| JLCPCB's limits outside KiCad's rules | V, M | section 0; `fi/blind-layout.md` 4; silkscreen text under 1.0 mm: F17 |
| Current capacity, voltage drop, necks | V, M + C; F06 | `ev/audit_pcb.log` supply paths; layout report 4 |
| Decoupling, high-current loops | V, M; F06, F30, F33 | same |
| Return paths, pairs, skew | V, M; F35 | same |
| Aggressors beside sensitive lines | V, M | same, "Strap and reset lines" |
| Antenna keep-out | V; F45 | `fi/clean-layout.md` (masked by the plant in the first report) |
| Heat to the sensors | G, X; F07 | cannot be shown without the closed unit |
| EMC pre-compliance | V, triaged; F29 | `TRIAGE.md` |
| Test pads | V, M; F32 | 30 pads on the back |

## 7. Consistency

| Item | Status | Evidence |
|---|---|---|
| Widths, entries, corners, rows | V, M; F31 | `ev/audit_pcb.log`: no self-crossing, no loop, 41 entries off centre by up to 0.45 mm (all inside wide joints) |
| Silkscreen | V; F17 | |
| Teardrops | N | none used, none asked for |

## 8. Order files

| Item | Status | Evidence |
|---|---|---|
| `gen_fab.py`, `check_fab.py` | V, M | logs, exit 0 |
| Independent reading of Gerbers and drills | V, M | `gerber.txt`, `fi/blind-footprints-2.md` 4 (connections rebuilt from copper: 99 groups, no short, no split), `fi/blind-assembly.md` 4 |
| Settings and remarks against the files | V; F05, F19, F20, F22, F23, F25, F27 | three reviewers |

## 9. Firmware fit

| Item | Status | Evidence |
|---|---|---|
| Revision, pin map, reset levels | V, R + M | `fi/blind-circuit.md` 6 |
| State table, source changes, recovery | V; F01, F02, F03 | same, 3.3; `fi/blind-pre-mortem.md` |
| Concurrent loads, interlocks | V; F12, F14, F42 | same |
| Update, rollback | V, R | same; not built or run in this check: **G** |

## 10. Leadless joints

V, M + C. Table of twelve parts in `fi/blind-footprints-2.md` 8; joint height 24 to 63 µm against each maker's figure; actual joints: X, X-ray on receipt.

## 11. Case

V, M. No case fault needs a board change. New print only: F10, F21, F24. Script: F54.
