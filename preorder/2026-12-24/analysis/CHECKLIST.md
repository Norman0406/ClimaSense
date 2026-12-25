# Checklist, lead's own pass (phase 6), 24 December 2026

Candidate `f6cc6ee`. Status: **V** verified, **F** finding (ID in `../findings/FINDINGS.md`), **N** not applicable, **G** gap. Class: M measured, R read, C calculated, 1.0 proven on
revision 1.0's board, X cannot be shown without parts. Pointers: `ev/` = `evidence/`, `fi/` = `findings/`. A report with a planted fault counts only for what the plant did not touch;
the masked places are covered by the `clean-*` reports.

## 0. Repeatability

| Item | Status | Evidence |
|---|---|---|
| Generators reproduce footprints, board, order files | V, M | `gen_footprints.py` equal; `gen_pcb.py --keep` gives the committed board with 0 differences (`ev/candidate/compare-keep.log`); BOM and CPL equal, Gerbers and drills equal by geometry. The full route without `--keep` passes every check but differs in 40 items on GND, +3V3 and /EPD_RST (`ev/compare-board.log`): explained, the kept board is the candidate |
| Order files from the final board with fresh pours | V, M | `ev/candidate/gen_fab.log`, `ev/candidate/check_fab_rebuilt.log`; clean layout reviewer: Gerbers plotted again with 0 pixels different, pours refilled with 0 difference (`fi/clean-layout.md` 3) |
| Design rules against JLCPCB's published limits today | V, M + R | Board rules: track and space 0.15, via 0.30/0.50 minimum (used 0.30/0.60), copper to edge 0.30, hole to hole 0.50. JLCPCB's page read 24 December (`STATE.md`, phase 6 notes): 0.10/0.10, via 0.15/0.25, plated ring 0.18 minimum (used 0.20 at J1, 0.30 at J6), pad hole to hole 0.45, routed edge 0.20, green dam 0.10, opening to foreign copper 0.09 (used 0.10), unplated hole 0.50 (U11's port 0.50, at the limit) |
| Exclusions and waivers | V, M | `climasense.kicad_pro`: DRC exclusions empty, no ERC section and so no ERC exclusion; five DRC tests set to ignore (footprint filters, footprint type, missing courtyard, track not centred on via, tuning profile). None hides a fault found otherwise |
| Schematic, board, firmware and documented interfaces agree | V, M + R | `ev/candidate/check_schematic.log`, `ev/schematic-vs-render.txt`; pin map read again by the circuit and layout reviewers |
| BOM, placement and board agree | V, M | `ev/candidate/check_fab_committed.log`: 56 lines, 115 parts; `ev/lead/place.txt` |

## 1. Circuit

| Item | Status | Evidence |
|---|---|---|
| ERC clean, netlist as intended | V, M | 0 violations; `ev/expected_netlist.json` built in memory, 148 parts, 72 nets, equal |
| Every IC pin, unused pins, external parts | V, R + M | `fi/blind-circuit.md`, both footprint reports (pin tables); the converter's divider (planted there) read again in `fi/clean-circuit.md` 4.1: right |
| Straps, resets, sequencing, slow ramps, partial power | V, C; F208, F213 | `CORNERS.md`, `LEAD-NOTES.md` (reset line), `fi/clean-layout.md` 1, `fi/clean-circuit.md` 3 and 4.2 |
| Input to load, protection present, polarity, source identification, inrush | V, C; F201, F217, F248, F258 | `fi/blind-circuit.md`, `CORNERS.md`, `fi/claims-verified-01.md` |
| Attach, interruption, reconnection, downgrade, shorts | V, C; F201, F202 | same |
| Component faults and foreseeable misuse, stop, hazards | V, C; F212, F216, F234, F265, F269 to F272, F275 | same, `fi/clean-circuit.md` 6, `fi/blind-pre-mortem.md`; no reviewer names a hazard to people. Unattended use is not cleared |
| Safeguards keep normal operation | V, C; F208, F212, F213 | `CORNERS.md` |
| Loads and coincident peaks per mode | V, C | `fi/blind-circuit.md` |
| Converters, regulators, inductors, rectifiers, capacitors under peak stress | V, R + C; F211 | same. Loop stability and load step cannot be measured here: **G** (no oscilloscope, no SPICE), bounded by the maker's table |
| Backfeed, logic levels, addresses, pull-ups, rise time | V, C; F210 | `fi/blind-circuit.md`; `fi/clean-layout.md` 3: 2.2 kohm, 95 to 150 ns of 300 ns at 275 kHz |
| Passives: function, voltage, dielectric, corners | V, C + R | `CORNERS.md`; panel capacitors 50 V X5R (C15849 at C27 read by the lead) |
| ESD on accessible interfaces | V, R | U1 at D+ and D-; triage rows UC-002, EG-001 |

## 2. Parts and BOM

| Item | Status | Evidence |
|---|---|---|
| Number behind each line matches value, rating, package | V, M + R; F219 | `ev/jlc-validate.txt`, `fi/blind-bom.md`; masked line in `fi/clean-bom.md` |
| Stock for two units plus spares, tier, lifecycle, alternative | V, M; F207, F233 | `ev/jlc-stock-2026-12-24.txt`: 56 of 56 in stock |
| Temperature range | V, R | `../datasheets/sources-*.md`, `fi/blind-bom.md`; panel 0 to 50 degC and SCD41 narrowest |
| Reflow and moisture limits | V, R; F205, F206, F214, F218 | same; U12 260 degC (Vishay 80007 p. 14), SCD41, SGP41 245 degC |
| Order settings | V, R; F243 | `docs/hardware/ordering.md` |

## 3. Footprints and pinouts

| Item | Status | Evidence |
|---|---|---|
| Pad to pin to net, view, mirroring | V, R + M | both footprint reports; D6 and U16 (planted there) measured by the lead (`fi/CALIBRATION.md`) and read again in `fi/clean-footprints.md` |
| Exact package variant | V, R | same |
| Lands, mask, paste against every maker drawing | V, R + M; F204, F222, F223, F224, F225, F227, F228 | same; mask expansion `ev/lead/mask.txt`, smallest gap to foreign copper `ev/lead/maskgap.txt` |
| Land drawing read by centres, gaps, spans | V, R | both footprint reports, `ev/candidate/list_pads.txt`; D6 in `LEAD-NOTES.md` |
| Area and aspect ratio, exposed pads, volume | V, M | `ev/lead/mfg.txt`: 399 openings, lowest area ratio 0.780 (U8), lowest aspect ratio 2.50 (U15), none below 0.66 or 1.5. Coverage: U6 55 %, U7 93 % (Sensirion's volume at 125 um), U13 and U14 87 %, U15 82 and 93 % (TI's figures), U11 51 to 59 % (F204) |
| Polarity, pin 1, switches, mating order, folding | V, R + M; F229 | `fi/blind-assembly.md`, both footprint reports |
| Placement file: rotation, centre, pad for pad | V, M | `check_fab.py`; own reconstruction from the raw drawings without its code (`ev/lead/place.txt`): 115 parts, no pad on a wrong number |
| Active exceptions of `check_fab.py` | V, M | see below |
| Courtyards | V, M | DRC, `ev/courtyards.json`; no overlap |

**Exceptions of `check_fab.py`.** Each stands on geometry measured here, without the script's own code:
- `SHIFT_TOL_OF` C915089 (U1), 0.06 instead of 0.05 mm: own reconstruction gives pins 1 and 2 at +0.150 mm, pin 3 at -0.150 mm along the pad, 0.000 across. The part is centred; the mean of
  0.050 mm comes from two pads against one.
- `JLC_OWN_LANDS` C165948 (J1): twelve contact lands 0.198 mm from JLCPCB's in one direction, both pegs within 0.010 mm of their holes. Seating is by pegs and legs, the lands are HRO's own.
- `JLC_OWN_SPACING` C513108 (D6), new since the last run: own reconstruction gives -0.240 and +0.240 mm, so the middle and the direction are the same. Our lands are Nexperia's for SOD128
  (4.40 mm between centres), JLCPCB draws 3.92 mm. The check accepts exactly these offsets, a shifted or turned part still fails. Joint: Nexperia's own reflow land.
- `JLC_EXTRA_PADS` C5221601 pad 5 (U5): Sensirion advises against soldering the die pad; our footprint has none on purpose.
- `JLC_PAD_NAMES`: numbering only; every renamed pad lies on the land it names in the own reconstruction.
- `JLC_SECOND_DRAWING` C404027: no BOM line uses this number. No effect.

## 4. Soldering and assembly

| Item | Status | Evidence |
|---|---|---|
| Tombstoning, skew, copper balance | V, M | `ev/candidate/audit_pcb.log` "Pad balance", `fi/blind-assembly.md`, `fi/blind-footprints-2.md` |
| Vias at pads | V, M | no via centre in any land (`fi/CALIBRATION.md`), no via drill nearer than 0.35 mm to a leadless land; U4's twelve as Espressif draws (F227) |
| Mask dams | V, M | none under 0.12 mm except between J1 pads of one net (JLCPCB 0.10 green) |
| Cleaning, solvents, conditioning | V, R; F231 | remark in `gen_fab.py`, makers' handling sheets |
| Finish | V, R | ENIG |
| Heavy or tall parts | V, R | one side only, rails clear |

## 5. Mechanical

| Item | Status | Evidence |
|---|---|---|
| Ceramics: size, direction, distance | V, M | `ev/lead/mfg.txt`: none larger than 0805. Nearest courtyards to a long edge: C45, C47 1.48 mm, C34 2.09 mm, C31 2.54 mm, all parallel. Measured again on 25 December by pad edges: across the edge stand C30 3.87 mm (5.9 mm beside the tab at 103 to 109), C40 4.77 mm (in a no-tab stretch), C10 5.00 mm, the others 5.5 mm and more; F307. (An earlier version of this line said 5.26 mm for all of them, which was wrong.) C8 0.73 mm from the short edge, parallel to it (F238) |
| Board against J1's pegs, J5, screws | V, M + R; F222, F246, F276 | `fi/blind-assembly.md`, `fi/clean-footprints.md` |
| Edge clearance by process | V, M; F244 | pours 1.00 mm at the long edges, tracks 0.70 mm (policy: 1.0 and 0.4), SW1 and SW2 frame lands 0.40 mm; routed tabs, no V-cut |
| Heights against frame, bracket, case | V, M | `fi/blind-assembly.md`; case script not runnable here (F242) |

## 6. Layout, electrical

| Item | Status | Evidence |
|---|---|---|
| DRC, open connections, parity | V, M | `ev/candidate/check_pcb.log` |
| JLCPCB's limits outside KiCad's rules | V, M | section 0; silkscreen to openings at least 0.151 mm |
| Current capacity, voltage drop, necks | V, M + C; F234, F247 | `ev/candidate/audit_pcb.log` supply paths; both layout reports |
| Decoupling, high-current loops | V, M; F211 | same |
| Return paths, pairs, skew | V, M; F209, F235 | same |
| Aggressors beside sensitive lines | V, M; F210, F245 | `fi/clean-layout.md` 3, line by line |
| Antenna keep-out | V, M; F237 | copper rule met on both layers in the board and in the Gerbers (`fi/clean-layout.md` B1, `fi/CALIBRATION.md`) |
| Heat to the sensors | G, X; F241 | cannot be shown without the closed unit: self-heating test |
| EMC pre-compliance | V, triaged; F238 | `TRIAGE.md` |
| Test pads | V, M; F236 | all on the back |

## 7. Consistency

| Item | Status | Evidence |
|---|---|---|
| Widths, entries, corners, rows | V, M; F236 | `ev/candidate/audit_pcb.log` |
| Silkscreen | V, M; F236 | |
| Teardrops | N | none used, none asked for |

## 8. Order files

| Item | Status | Evidence |
|---|---|---|
| `gen_fab.py`, `check_fab.py` | V, M | logs, exit 0; ZIP of 11 files equal to `fab/gerbers` |
| Independent reading of Gerbers and drills | V, M | `gerber.txt` 0 findings; both footprint reviewers and the clean layout reviewer |
| Settings and remarks against the files | **F**, R; F289 (order gate), F243, F244, F290 | `fi/blind-assembly.md`, `fi/blind-bom.md`; length of JLCPCB's remark fields `ev/jlc-order-page/README.md`, `fi/verified-late3.md` |

## 9. Firmware fit

| Item | Status | Evidence |
|---|---|---|
| Revision, pin map, reset levels | V, R + M; F226 | `fi/blind-circuit.md`, `fi/clean-layout.md` 1 |
| State table, source changes, recovery | **F** firmware, R; F201 (confirmed), F202, F281, F259, F260 | same, `fi/blind-pre-mortem.md` |
| Concurrent loads, interlocks | V, R; F203, F215, F266, F277, F299 | same |
| Update, rollback | V, R | same; not built or run in this check: **G** |

## 10. Leadless joints

V, M + C. Table in `fi/blind-footprints-2.md`; actual joints: X, X-ray on receipt.

## 11. Case

V, M. No case fault needs a board change. The case program cannot run here: F242. For the next print: USB opening F291, buttons F292, light on U8 F308. On the page: wall screws F310.

## 12. The project's own statements (phase 5)

All 216 statements answered by reviewers who did not see the project's reasons, 25 December: `fi/AUDIT.md`. Refuted: C151 (light on U8, known since 23 December), C304, C307. The others confirmed, partly
confirmed or impossible to show without parts; each gap has an ID from F248 to F310. No statement's refusal changes the board.
