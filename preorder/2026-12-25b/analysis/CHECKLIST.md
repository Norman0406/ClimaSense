# Checklist, lead's own pass and the reports together, 25 December 2026, second run

Candidate `6eee0c5`, the last board of this check. Status: **V** verified, **F** finding, **N** not applicable, **G** gap. Class: M measured, R read, C calculated, X cannot be shown without parts.
Pointers: `ev/` = `evidence/`, `fi/` = `findings/`, `an/` = `analysis/`. IDs F4xx and F5xx: `fi/FINDINGS.md`.
The measured part was done on `1e0932d` before any blind report was read (`ev/lead/`), then repeated on `f9a6a2f` (`ev/lead-4/`) and on the last board (`ev/lead-5/`). Since the last finished run (`5cc073e`) the board changed in R22, R42, R3, R4, R53, C43, C49, C50, TP1, TP34 to TP38, the notch, the corners of the slots, the vias beside SW1 and SW2, pad names and the copper that follows.

## 0. Repeatability

| Item | Status | Evidence |
|---|---|---|
| Generators reproduce footprints, board, order files | V, M | `ev/phase1-5-summary.txt`, `ev/candidate-5/compare_*.log`: `--keep` gives the committed board with 0 differences; BOM and placement equal, Gerbers equal by geometry |
| Order files from the final board | V, M | `ev/candidate-5/check_fab.log`: 58 lines, 117 parts, 403 openings for 403 pads, 283 round plated holes and 4 slots, 11 files in the archive |
| Exclusions and waivers | V, M | `climasense.kicad_pro`: no DRC exclusion; five tests set to ignore, as on 24 December; `climasense.kicad_dru` unchanged since then |
| Schematic, board, firmware, documents agree | V, M | `ev/candidate-5/check_schematic.log`, `expected_netlist.log`: 155 parts, 73 nets, equal to the intended netlist |
| JLCPCB's limits | V, R | read on 24 December; a reviewer read the opening process standard today (F508) |

## 1. Circuit

| Item | Status | Evidence |
|---|---|---|
| ERC clean, netlist as intended | V, M | section 0 |
| Every IC pin, unused pins, external parts | V, R + M; F403, F423, F440, F500 | `fi/blind-circuit.md`, `fi/clean-circuit.md`, both footprint reports (pin tables), `fi/claims-verified-01.md` to `-05.md` |
| U15's current-limit and timer pins (new) | V, R + C; F402, F403, F406 | `../2026-12-25/datasheets/sources-u15-forced-trip.md`, `an/corners-own-calculation.txt`, `fi/claims-verified-17.md`, `fi/verified-power.md`: 2.0 A nominal, reading and revision apart at all corners |
| Switch-off through IO2 (new) | V by the block diagram at normal load, **G** on hardware; F402, F446 | not described by TI in words, does not latch above about 1.6 A; bench test on command before unattended use |
| Straps, resets, sequencing, slow ramps, partial power | V, C; F405, F471 (corrected), F487 | `an/CORNERS.md`, `fi/claims-verified-02.md` |
| Input to load, protection present, source identification, inrush | V, C; F401 (firmware), F451, F454 | `fi/claims-verified-01.md`, `-04.md` |
| Attach, interruption, reconnection, downgrade, shorts | V, C; F401, F453, F455, F475, F503 | same |
| Component faults and foreseeable misuse, stop, hazards | V, C; F404, F410, F414, F443, F444, F445, F447, F450, F453, F456, F457, F458, F462, F470 | `fi/verified-power.md`, `fi/verified-board.md`. Every one is found by a cold reading or a first-power reading; F453 rules out unattended use until the current reading and the switch-off are proven |
| Safeguards keep normal operation | V, C; F405, F507 | `an/CORNERS.md`: 0.62 A at most in normal operation against a limit of 1.8 A at least |
| Converters, regulators, inductors, rectifiers, capacitors | V, R + C; F434, F452, F472 | same. Loop stability and load step cannot be measured here: **G** (no oscilloscope, no SPICE), bounded by the maker's table |
| Backfeed, logic levels, addresses, pull-ups, rise time | V, C; F448, F449, F484, F485, F487, F489 | F489: guaranteed levels of the microphone miss the module's thresholds on paper, accepted on 16 December, bench test |
| Passives: function, voltage, dielectric, corners | V, C + R; F450, F474 | `an/corners-own-calculation.txt`, `../2026-12-25/datasheets/sources-capacitors.md` |
| ESD on accessible interfaces | V, R; F451 | U1 at D+ and D-; `an/TRIAGE.md` |

## 2. Parts and BOM

| Item | Status | Evidence |
|---|---|---|
| Number behind each line matches value, rating, package | V, M + R; F441 | `ev/jlc-fresh-compare.txt`, `fi/blind-bom.md`, `fi/clean-bom.md` |
| Stock for two units and spares, tier, lifecycle, alternative | V, M; F424, F474 | `ev/jlc-stock-2026-12-25d.txt`: all 58 lines of the present parts list, 21:00. Lowest U6 186, SW1 and SW2 192, J5 946, R42 1,054. Read again before the order |
| Newest documents | V, R | `../2026-12-25/datasheets/sources-recheck.md`, `sources-capacitors.md` |
| Temperature range | V, R; F486 | panel 0 to 50 C and SCD41 narrowest; with the LD2412 only after the heat test |
| Reflow and moisture limits | V, R; F411, F422 | `fi/blind-assembly.md`, `fi/claims-verified-15.md`, `fi/verified-mixed.md` |
| Order settings | V, R; F508, F509 (corrected) | `ev/closing-2/check_order_remarks.log` (final wording): 199 of 200 and 498 of 500 characters; both remarks and the message stand in `ordering.md` |

## 3. Footprints and pinouts

| Item | Status | Evidence |
|---|---|---|
| Pad to pin to net, view, mirroring | V, R + M | `fi/blind-footprints-1.md`, `-2.md`, `fi/clean-footprints.md` |
| Exact package variant | V, R; F441 | same |
| Lands, mask, paste against every maker drawing | V, R + M; F412, F413, F425, F426, F442 (C50 corrected), F468, F498, F499 | same, `fi/claims-verified-11.md`, `-12.md`; `ev/lead-5/mask.txt`, `maskgap.txt` |
| Areas a maker wants free of copper | V, M; F501 rejected | new check in `audit_pcb.py` (`ev/candidate-5/audit_pcb.log`; the check's own cases: `ev/scripts/forbidden_copper_cases.py`); U4, U5, U8, U12, SW1, SW2 all 0 |
| Area and aspect ratio, exposed pads, volume | V, M | `ev/lead-5/mfg.txt`: 403 openings, lowest area ratio 0.78 (U8), lowest aspect ratio 2.50 (U15), none below 0.66 or 1.5 |
| Polarity, pin 1, switches, mating order, folding | V, R + M; F428, F431, F437, F466, F467 | both footprint reports, `fi/clean-footprints.md` |
| Placement file: rotation, centre, pad for pad | V, M | `ev/candidate-5/check_fab.log`; own reconstruction without its code `ev/lead-5/place.txt`: 117 parts, no pad on a wrong number |
| Active exceptions of `check_fab.py` | V, M | the same as on 24 December, each explained in `../2026-12-24/analysis/CHECKLIST.md` section 3; no new one |
| Courtyards | V, M; F433 | DRC, `ev/courtyards.json`; no overlap |

## 4. Soldering and assembly

| Item | Status | Evidence |
|---|---|---|
| Tombstoning, skew, copper balance | V, M | `ev/candidate-5/audit_pcb.log` "Pad balance", `fi/blind-assembly.md` |
| Vias at pads | V, M; F468, F502 | none in a land of a part; `ev/lead-5/vias.txt`; none under SW1 and SW2 any more (F518). TP36 has its own via in the pad, like 16 other test pads, nothing is soldered there by the assembler |
| Mask dams | V, M | no dam under 0.12 mm except between J1 pads of one net; smallest gap to foreign copper outside U8's common opening 0.10 mm; 0.13 mm at C44 and at C50's new lands |
| Cleaning, solvents, conditioning, air | V, R; F415, F509 | both remarks and the message in `ordering.md`; the assembly remark names U6 and the microphone |
| Finish | V, R | ENIG |
| Heavy or tall parts, support while printing | V, R; F478 | one side only |
| Test pads on the back | V, M; F419 rejected, F493 | 37 pads of 1.0 mm, bare, at least 1.26 mm between edges |

## 5. Mechanical

| Item | Status | Evidence |
|---|---|---|
| Ceramics: size, direction, distance to the tabs | V, M; F415, F477 | none larger than 0805; `ev/lead-5/tabs.txt`, the same as before the last changes |
| Notch | V, M; F464, F465 | outline 0 to 6.3 mm and 7.0 to 27.0 mm, inner radius 1.0 mm; the inner corners of the slots and of the cut round U5 R 0.75 mm; nearest copper 0.70 mm behind it; H1, H2 at 3.5 mm from both edges with 1.9 mm of board around them |
| Board against J1's pegs, J5, screws | V, M + R; F413, F427, F430 | both footprint reports |
| Edge clearance by process | V, M; F479 | pours 1.00 mm at the long edges, tracks 0.70 mm; routed tabs, no V-cut |
| Heights against frame, bracket, case | V, M; F513 | `fi/claims-verified-13.md` |

## 6. Layout, electrical

| Item | Status | Evidence |
|---|---|---|
| DRC, open connections, parity | V, M | 0, 0, 0; `ev/candidate-5/check_pcb.log` |
| JLCPCB's limits outside KiCad's rules | V, M; F479 | silkscreen to openings at least 0.151 mm |
| Changed nets | V, M | `/BOARD_ID` 55.9 mm, four vias; `/CC_SENSE` 19.4 mm; `/BOOT` 8.1 mm; `/SENS_EN` 84.3 mm; `/BUCK_EN` 24.2 mm; `/IN_LIM` 4.6 mm, `/IN_TIMER` 1.2 mm, `/SLEW_CAP` 1.5 mm, no vias |
| The last changes of copper | V, M; F442, F465, F495, F496, F515, F516, F518 | `fi/redteam-1.md` (ground via at C44, R3 and R4), `fi/redteam-2.md` (TP1), `fi/redteam-3.md` (C50, vias, corners, R53); `ev/candidate-5/against-candidate-4-board.txt` |
| Current capacity, voltage drop, necks | V, M + C; F469, F507 | `ev/candidate-5/audit_pcb.log` supply paths; `ev/calibration/neck_heat.txt` |
| Decoupling, high-current loops | V, M; F439, F452, F488 | same |
| Return paths, pairs, skew | V, M; F417, F421, F497 | `fi/blind-layout.md`, `fi/final-layout.md` |
| Aggressors beside sensitive lines | V, M + C; F472, F482, F491 | same, `fi/claims-verified-14.md` |
| Antenna keep-out | V, M; F418 | copper rule met on both layers; range only to be shown on the first unit |
| Heat to the sensors | **G**, X; F438, F486 | closed unit needed |
| EMC pre-compliance | V, triaged | `an/TRIAGE.md`, `an/emc.txt`; again in the closing run |
| Test pads | V, M; F436, F476, F480, F481, F490 | all on the back |

## 7. Consistency

| Item | Status | Evidence |
|---|---|---|
| Widths, entries, corners, rows | V, M; F420, F442 | `ev/candidate-5/audit_pcb.log` |
| Silkscreen | V, M; F419, F431, F493 | same |
| Teardrops | N | none used, none asked for |

## 8. Order files

| Item | Status | Evidence |
|---|---|---|
| `gen_fab.py`, `check_fab.py` | V, M | logs in `ev/candidate-5/`, exit 0 |
| Independent reading of Gerbers and drills | V, M | `an/gerbers.txt`; both footprint reviewers and the layout reviewers; again in the closing run |
| Settings and remarks against the files | V, R + M; F432, F508, F509 | `check_order_remarks.py` compares lengths and tab stretches; `fi/disposition-1.md` read the text; `fi/final-assembly-c5.md` |
| Notes for JLCPCB | N | no PDF goes with the order (Norman, 25 December) |

## 9. Firmware fit

| Item | Status | Evidence |
|---|---|---|
| Revision, pin map, reset levels | V, R + M; F429 | `fi/blind-circuit.md`, `fi/claims-verified-05.md` |
| State table, source changes, recovery | **F** firmware, R; F401, F446, F473, F503 | `fi/claims-verified-16.md`, `fi/verified-firmware.md`, `fi/verified-mixed.md` |
| Concurrent loads, interlocks | V, R; F407, F408, F435, F459, F494, F505, F506 | same |
| Data shown without a flag | **F** firmware, R; F460, F461, F483 | same |
| Update, rollback | V, R; F409, F455, F463, F504 | same; not built or run in this check: **G** |

The firmware is a separate piece of work (branch `firmware-2.0-prep`, not run). None of these points changes the board.

## 10. Leadless joints

V, M + C. U2, U4 to U8, U11, U13 to U15: `fi/blind-footprints-2.md`, `ev/lead-5/mfg.txt`, `paste_at_holes.txt`; F413, F414, F498. Actual joints: X, X-ray on receipt and the cold readings.

## 11. Case

V, M by the reviewer's own geometry (`fi/claims-verified-13.md`). No case fault needs a board change. The case program cannot run here: **G**; older rows of `LOW_PARTS` are not in line (`ev/lead-5/case.txt`, F242 of 24 December). Before the first print: USB opening F510, relief at RESET F511, grille above U8 F512 (T31), radar front F416 and F492; material and airing F514.

## 12. The project's own statements (phase 5)

249 statements answered by reviewers who did not see the project's reasons: `fi/AUDIT.md`. 155 confirmed, 77 confirmed with a gap, 8 refined, 1 confirmed with a test open, 2 cannot be shown without parts, 3 unproven (C027, C095, C423), 2 refuted in part (C145 case, C301 firmware), 1 refuted (C151 case, known). None changes the board.
