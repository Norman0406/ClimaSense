# Revision 2.0 evidence for the pre-order check of 23 December 2026

Report: [`rev-2.0-preorder-check-2026-12-23.md`](rev-2.0-preorder-check-2026-12-23.md). All paths below are in the run folder [`preorder/2026-12-23/`](../../preorder/2026-12-23/) unless they say otherwise. `F..` are the findings of [`findings/FINDINGS.md`](../../preorder/2026-12-23/findings/FINDINGS.md). Raw exports, private copies and downloads stay out of git; reports, logs, scripts, measurements and the order files are in it.

## Inputs and reproduction

| Step | Result | Record |
|---|---|---|
| Start commit | `95c2111`, level with origin/main, clean | `STATE.md` |
| Tools | KiCad 10.0.8, Python 3.15.2, KiCad's Python 3.11.5, kicad-happy 3.0.2 | `STATE.md` |
| Schematic | ERC 0; netlist equals the intended one, 142 parts, 69 nets | `evidence/check_schematic.log` |
| Full route from an export of the commit, twice (plain Python and compiled search) | 1,074 segments, 273 vias; 0 differences in 2,975 items between the two and against the committed board | `evidence/compare-board.txt`, `evidence/closing/compare_repro.log` |
| `check_pcb.py --require-routed`, `audit_pcb.py` | exit 0; 0 parity differences, 0 unrouted | `evidence/closing/` |
| Order files | BOM and CPL byte-identical; Gerbers equal by geometry (copper difference 0.0 mm²), drills equal. ZIP hashes differ on every run because of time stamps | `evidence/closing/compare_gerbers.txt` |
| `check_fab.py` | exit 0 on the reproduction, on the closing run and on the very files to be ordered | `evidence/final/check_fab.log` |
| `analyze_gerbers`, `fab_release_gate` | pass; 9 pass, 3 warnings, 0 fail | `evidence/closing/gate.txt` |
| Stencil openings over unplated holes | none of 391 | `evidence/closing/` |
| Final candidate | `366d497f97480d55f29e5cefa8420926b5e57ec7`; `hardware/` and `firmware/` equal to `95c2111` | `STATE.md` |

## Review quality

### Roles

| Role | Model, effort | Report |
|---|---|---|
| Lead, own pass, corrections | Claude Opus 5.6, xhigh | `analysis/CHECKLIST.md`, `evidence/lead/` |
| Source gatherers, six groups | Claude Sonnet 5.6, medium | `datasheets/sources-*.md` |
| Analysers and triage | Claude Opus 5.6, high | `analysis/TRIAGE.md`, `CORNERS.md` |
| Planter of the test faults | Claude Opus 5.5, high | `calibration/KEY.md` |
| Blind circuit, footprints 1 | Claude Opus 5.5, max | `findings/blind-circuit.md`, `blind-footprints-1.md` |
| Blind footprints 2 | Claude Opus 5.6, max | `findings/blind-footprints-2.md` |
| Blind assembly | Claude Opus 5.6, high | `findings/blind-assembly.md` |
| Blind layout | Claude Opus 5.5, high | `findings/blind-layout.md` |
| Blind parts list | Claude Opus 5.5, xhigh | `findings/blind-bom.md` |
| Pre-mortem | Claude Opus 5.6, xhigh | `findings/blind-pre-mortem.md` |
| Clean coverage: circuit, footprints, layout, parts list | Claude Opus 5.5 (max, high, xhigh), footprints Claude Opus 5.6 (max) | `findings/clean-*.md` |
| Claim extractor | Claude Sonnet 5.6, high | `findings/claims.md` |
| Claim verifiers, 13 batches | Claude Opus 5.5, high | `findings/claims-verified-*.md` |
| Finding verifiers, ten batches | the model that did not raise the finding, high | `findings/verify-*.md` |
| Disposition reviewers | Claude Opus 5.5, high | `findings/disposition-1.md` (F01 to F113), `disposition-2.md` (late cases) |
| Red team, rounds 1 to 3 | Claude Opus 5.6, 5.5, 5.6, high | `findings/redteam-1.md`, `redteam-2.md`, `redteam-3.md` |
| Whole-board loss reviewers | Claude Opus 5.6 (operation) and Claude Opus 5.5 (assembly), max | `findings/loss-operation.md`, `loss-assembly.md` |
| Prosecutor | Claude Opus 5.5, max | `findings/prosecutor.md` |
| Check of the prosecutor's points and the last texts | Claude Opus 5.6, high | `findings/last-check.md` |

Reports were locked by hash when they arrived (`findings/LOCKED.md`); `evidence/scripts/verify_locks.py` finds all of them unchanged.

### Private tests and clean coverage

| Area | Planted fault | Found |
|---|---|---|
| circuit | USB-C pull-downs R1 and R2 10 kΩ instead of 5.1 kΩ | yes |
| footprints 1 | D6 turned by 180° in the placement file | yes |
| footprints 2 | U16's footprint mirrored | yes |
| assembly | J1's peg holes 5.50 mm apart instead of 5.78 mm | yes |
| layout | ground copper under the radio antenna | yes |
| parts list | C27 rated 16 V on the 20 V rail | yes |

All six at the first attempt. None is in the candidate. What a planted fault had hidden was reviewed again on copies without faults (`findings/clean-*.md`).

### Challenges after the reviews

| Challenge | Result | Effect |
|---|---|---|
| Finding verifiers | 56 causes were first rated A or B: 43 confirmed (some at a lower priority), 4 rejected, 3 without a proven failure, 6 on wording accepted by the lead | Dispositions, tab zones, cold rows |
| Disposition review 1 | 113 of 113 causes, no hold, one changed (F65) | Five text corrections |
| Red team 1 (`95c2111` to `6a1b9c5`) | A 0, B 4, C 6 in the new instructions; the order remark is right | `66c9d3a` to `9d332d4` |
| Red team 2 (to `9d332d4`) | A 0, B 5, C 7 | `61e6aa2` to `db8ea12` |
| Whole-board loss reviews on the files to be ordered | operation A 0, B 3, C 1; assembly A 0, B 2, C 3; no fault of the board | `975de2a` |
| Red team 3 (to `975de2a`) | A 0, B 1, C 6 | `7c1b4d3` to `0e43914` |
| Disposition review 2 | 24 late causes, no hold, one addition (D6 before unattended use) | `5818a9d` |
| Prosecutor | A 0, B 2, C 6. Asks that the order wait for Norman's decision on D6 (F65) | `981467f` to `366d497` |
| Check of the prosecutor's points by the other model | All eight confirmed, the first in part: the order need not wait, Norman must be told. Five of the lead's eight texts changed before they were applied | same commits |

### Deviations and mistakes

- **Calibration:** 6 of 6 planted faults found by the assigned reviewers at the first attempt (`findings/CALIBRATION.md`). The four masked areas were reviewed again on copies without faults; no hold.
- **Isolation:** blind roles ran as fresh sessions through T3's `delegate_task`, not through the Agent tool that `runtimes.md` names: a probe showed that the Agent tool passes on commit subjects and the
  lead's memory index. The probes of the replacement were clean.
- **Redaction gap:** three explanatory schematic notes (display reference circuit, boot pins and board ID, sensor addresses) stayed in the first copies. They hold no review result. The circuit coverage review
  rechecked all three from makers' documents on a copy without them.
- **Client strings:** three agents (operation verifier, claim batches 02 and 03) sent a browser-like client string for some public downloads, against the project's rule. The documents are public; nothing was
  bypassed or logged in to.
- **Repository contact:** claim batch 10 ran one text search in the repository's checkout and saw one firmware comment that equals its supplied files. Nothing relies on it.
- **Lead's mistakes, repaired:** the lead's ledger was first saved as `CLAIMS.md`, which on Windows is the locked `claims.md`. The locked file was rebuilt with its author's script and has its recorded SHA-256
  again. One verifier copy with a wrong excerpt was deleted before any agent saw it.
- **JLCPCB records:** the project's fetch script was refused (HTTP 403) and not worked around. The 55 records of 23 December from local main were checked and used; three were compared in the browser.
- **Whole-board loss reviews:** both cover the exact files to be ordered. Operation: A 0, B 3, C 1. Assembly: A 0, B 2, C 3. Every point belongs to a known cause except F127 and F128, both C. One point was
  wrong: U4's centre pad does have its twelve vias, between the lands. The assembly review also read U16's threshold as 3.00 V. TI's table gives 3.08 V, so the smaller margin of 47 mV counts.
- **Last wording:** the three allowed rounds of corrections are used up. The points of the third red team and of the second disposition review were corrected afterwards (`7c1b4d3` to `0e43914`) and given to
  the prosecutor instead of a fourth red team. The prosecutor's own points (`981467f` to `366d497`) were checked by the other model together with the exact new wording, before it was applied. The lead added
  only one cross-reference on the case page afterwards. All of this concerns instructions; no part of the board changed.
- **Open disagreement:** the prosecutor wants Norman's decision on D6 before the order, the checker and the second disposition review do not. Reasons in `analysis/DISPOSITIONS.md`, "After the prosecutor".
- **Doubts of the prosecutor without evidence:** D6's temperature in the case (measured on the day in the closed case, by proxy), the spread of its leakage at 1.7 V (covered by the cooling rule, not by the 3x
  assumption), whether 0.27 s above 3.6 V really damages a module (treated as if it does), and the length limit of JLCPCB's remark fields (read back in the placed order).
- **Not run:** ngspice, gerbv and the case script (uv and build123d missing, nothing may be installed). The case result of 19 December is inherited: no case file, position or outline changed since
  (`evidence/closing/case-inputs.txt`).
- **Not measurable without parts:** loop stability, load steps, radio range, sound quality, heat in the closed case.

## Decision audit

193 claims were taken from the project's decisions, pages and firmware (`findings/claims.md`), 122 of them critical. 13 batches answered neutral questions about them from makers' documents and the
files, without seeing the project's own answer. The lead then compared both (`findings/AUDIT.md`, one row per claim with its second method).

| Result | Critical | Other |
|---|---|---|
| Confirmed | 77 | 40 |
| Confirmed with a limit, a difference or as an accepted risk | 38 | 22 |
| One part refuted | 2 | 0 |
| Unproven | 5 | 6 |
| Not asked or not checked (preferences, absent features, an order choice) | 0 | 3 |

**Refuted parts.** C156: the PCB remark left tab zones open at the slot bridges, at C40 and in two gaps too short for a tab (F05, remark corrected). C188: after three ordinary refresh failures the LED
shows nothing (F99, firmware list).

**Critical claims that stay unproven.** None can be settled before parts exist or the order is placed.

| Claim | What is missing | Bound and disposition |
|---|---|---|
| C100: the display fuse F1 holds in every refresh | the panel's boost current is not published | Estimate below the hold current. Fuse test T5 on the prototype (F44) |
| C103: a lost sense contact at J5 cannot damage the board | the controller's limits are not published | About 0.94 A and 23 V, inside every part's rating; the panel may suffer. Condition before unattended use |
| C111: the face the radar's pins leave | no maker document shows it | Module bought separately and fitted by hand; compared with the silkscreen before soldering (bring-up step 10) |
| C180: JLCPCB follows the remarks | no published limit or promise | Checked in the placed order and on the production file, before production (F109) |
| C181: the closed case stays below 50 °C at the panel | needs the closed unit | Estimate about 45 °C in a 35 °C room; supervised day in the closed case (F104) |

Critical claims with no second method, each with its reason in the ledger: C069, C070, C078, C103, C107, C111, C114, C141, C180, C181, C188. C069 and C070 were recomputed by the lead.

## Checklist status

Candidate `95c2111`. Status: **V** verified, **F** finding (ID in `../findings/FINDINGS.md`), **N** not applicable, **G** gap. Class: M measured, R read, C calculated, 1.0 proven on
revision 1.0's board, X cannot be shown without parts. Pointers: `ev/` = `evidence/`, `fi/` = `findings/`. Reports with planted faults count only for what the plant did not touch;
the masked places are covered by the `clean-*` reports. All four are in (24 December): they confirm the rows below and add no hold.

### 0. Repeatability

| Item | Status | Evidence |
|---|---|---|
| Generators reproduce footprints, board, order files | V, M | `ev/compare-board.txt` (0 differences), `ev/compare-gerbers.txt` (XOR 0.0 mm²), BOM and CPL byte-identical; ZIP differs by time stamps and polygon start points |
| Order files from the final board with fresh pours | V, M | `ev/gen_fab.log`, `ev/check_fab.log`; two blind reviewers plotted again with 0 pixels different (`fi/blind-footprints-2.md` 4) |
| Design rules against JLCPCB's published limits today | V, M + R | Board rules: track and space 0.15, via 0.3/0.5 min, ring 0.1 min (used 0.15), hole to hole 0.5, plated pad hole to copper 0.28, edge 0.3. JLCPCB 23 Dec 2026: 0.10/0.10, via 0.15/0.25, plated ring 0.18 (used 0.20 at J1, 0.30 at J6), pad hole to hole 0.45, plated hole to track 0.28, unplated 0.20, routed edge 0.20, green dam 0.10, unplated hole at least 0.50 (U11's port 0.50, at the limit), plated slot at least 0.50 (0.60) |
| Exclusions and waivers | V, M | `climasense.kicad_pro`: 0 DRC exclusions, no ERC exclusion; five DRC tests off (footprint filters, footprint type, courtyard missing, via centring, tuning profile), none hides a fault found otherwise; ERC 0 |
| Schematic, board, firmware and documented interfaces agree | V, M | `ev/check_schematic.log`, pin map 29 of 29 (`fi/blind-circuit.md` 6); ID divider on IO2 |
| BOM, placement and board agree | V, M | `ev/check_fab.log`: 55 lines, 111 parts; `ev/lead/place.txt` |

### 1. Circuit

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

### 2. Parts and BOM

| Item | Status | Evidence |
|---|---|---|
| Number behind each line matches value, rating, package | V, M + R | `ev/jlc-validate.txt`; `fi/blind-bom.md` table; C27's line in `fi/clean-bom.md` |
| Stock for two units plus spares, tier, lifecycle, alternative | V, M; F09, F36, F37, F41, F52 | `ev/jlc-stock-2026-12-23.txt`: 55 of 55 in stock |
| Temperature range | V, R | `fi/blind-bom.md` 5; panel 0 to 50 °C and SCD41 narrowest |
| Reflow and moisture limits | V, R; F08, F26 | JLCPCB Standard 240 ± 5 °C (read today); SCD41 and SGP41 245 °C |
| Order settings | V, R | `docs/hardware/ordering.md`, "Board options", "Assembly options"; F05, F22, F27 |

### 3. Footprints and pinouts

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

### 4. Soldering and assembly

| Item | Status | Evidence |
|---|---|---|
| Tombstoning, skew, copper balance | V, M | `ev/audit_pcb.log` "Pad balance", `fi/blind-assembly.md` 4, `fi/blind-footprints-2.md` 8 |
| Vias at pads | V, M | none in a leadless land except U4's twelve as Espressif draws |
| Mask dams | V, M | smallest 0.15 mm (JLCPCB 0.10 green) |
| Cleaning, solvents, conditioning | V, R | remark; SHT45 and SGP41 makers' sheets |
| Finish | V, R | ENIG |
| Heavy or tall parts | V, R | one side only, rails clear |

### 5. Mechanical

| Item | Status | Evidence |
|---|---|---|
| Ceramics: size, direction, distance | V, M | `ev/lead/mfg.txt`: none larger than 0805, so no soft termination needed by the policy. Nearest to a long edge: C45, C47 1.83 mm, C6 2.1, C34 2.3, all parallel. Perpendicular ones (C9, C26, C44, C17 to C24) stand 5.3 mm or more from the long edges. C9 lies 1.93 mm beside a slot, parallel to it: F05 |
| Board against J1's pegs, J5, screws | V, M + R | `fi/blind-assembly.md` 4; J1's peg spacing in `fi/clean-footprints.md` |
| Edge clearance by process | V, M | pours 1.00 mm at the long edges, tracks 0.70 mm (policy: 1.0 and 0.4), SW1/SW2 frame lands 0.40 mm; routed tabs, no V-cut |
| Heights against frame, bracket, case | V, M | `fi/blind-assembly.md` 4 (own voxel model); case script not runnable here (F54) |

### 6. Layout, electrical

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

### 7. Consistency

| Item | Status | Evidence |
|---|---|---|
| Widths, entries, corners, rows | V, M; F31 | `ev/audit_pcb.log`: no self-crossing, no loop, 41 entries off centre by up to 0.45 mm (all inside wide joints) |
| Silkscreen | V; F17 | |
| Teardrops | N | none used, none asked for |

### 8. Order files

| Item | Status | Evidence |
|---|---|---|
| `gen_fab.py`, `check_fab.py` | V, M | logs, exit 0 |
| Independent reading of Gerbers and drills | V, M | `gerber.txt`, `fi/blind-footprints-2.md` 4 (connections rebuilt from copper: 99 groups, no short, no split), `fi/blind-assembly.md` 4 |
| Settings and remarks against the files | V; F05, F19, F20, F22, F23, F25, F27 | three reviewers |

### 9. Firmware fit

| Item | Status | Evidence |
|---|---|---|
| Revision, pin map, reset levels | V, R + M | `fi/blind-circuit.md` 6 |
| State table, source changes, recovery | V; F01, F02, F03 | same, 3.3; `fi/blind-pre-mortem.md` |
| Concurrent loads, interlocks | V; F12, F14, F42 | same |
| Update, rollback | V, R | same; not built or run in this check: **G** |

### 10. Leadless joints

V, M + C. Table of twelve parts in `fi/blind-footprints-2.md` 8; joint height 24 to 63 µm against each maker's figure; actual joints: X, X-ray on receipt.

### 11. Case

V, M. No case fault needs a board change. New print only: F10, F21, F24. Script: F54.

## Footprints, one row per part type

Terminals, view, lands, mask and paste were read from the makers' documents by two blind reviewers ([footprints 1](../../preorder/2026-12-23/findings/blind-footprints-1.md), [footprints 2](../../preorder/2026-12-23/findings/blind-footprints-2.md), sections 5 to 8), the circuit reviewer (pins) and, for the parts the test faults had touched, a [clean review](../../preorder/2026-12-23/findings/clean-footprints.md). Placement against JLCPCB's own drawings: `check_fab.py` and a second reconstruction without its code (`evidence/lead/place.txt`), 111 parts, no pad on a wrong number.

| Part | LCSC, maker number | Maker's document | Pins, view | Lands, mask, paste | JLCPCB's drawing | Limits, findings | Verdict |
|---|---|---|---|---|---|---|---|
| U1 | C1855726 TPD2E2U06DCKR | TI DCK0003A 4220745/F | right, top view | equal; mask 0.05, 0 at pin 3 | rows 1.90 instead of 2.20 mm, part centred, exception in `check_fab.py` measured | stock 27 (F09) | right |
| U2 | C3032935 TPS62932DRLR | TI DRL0008A 4224486/G | right, top view | equal; mask 0.025; stencil 0.1 mm 1:1 as TI | on our pads | ground through one via (F06) | right |
| U3 | C5151474 SGM2210-3.3XN5G/TR | SGMICRO REV. B.2 | right, top view | equal | on our pads | F78 rejected | right |
| U4 | C5366877 ESP32-C6-WROOM-1-N8 | Espressif v1.4, Fig. 11-1 | right, all 29 pads against `pins.h` | equal; twelve covered vias between the ground fields, 0.075 mm of mask | on our pads | F45, F93 | right |
| U5 | C5221601 SHT45-AD1B-R2 | Sensirion SHT4x, Figs. 17, 18 | right, transparent top view | equal; no copper below | extra centre pad, left out on purpose (F16) | F07 | right |
| U6 | C3659362 SCD41-D-R1 | Sensirion SCD4x v1.7, Fig. 4 | right, top view | equal; paste at pads 10 and 11 moved 0.05 mm outward, away from the relief hole | on our pads | F08, F26 | right |
| U7 | C3659325 SGP41-D-R4 | Sensirion SGP41, Fig. 18 | right, transparent top view | lands equal; paste enlarged for the 0.10 mm stencil, same volume as Sensirion's at 0.125 mm | on our pads | F92 | right |
| U8 | C5362283 BMP581 | Bosch, Figs. 23, 30, 32 | right, both views | pads as section 8.2; common mask opening 2.30 mm | on our pads | F91 | right, joint height unproven until X-ray |
| U11 | C5656610 ICS-43434 | TDK, Figs. 13 to 15 | right, top view | lands equal, hole 0.50 mm unplated; paste area 75 %, volume as TDK's on 0.10 mm | on our pads | F15, F19 | right |
| U12 | C3678616 VEML6031X00 | Vishay, p. 12 | right, top view | equal | on our pads | F96 | right |
| U13, U14 | C128401 TPS25200DRVR | TI DRV0006A 4222173/D | right, top view | lands equal; pad paste as TI, pins same volume on 0.10 mm | on our pads | | right |
| U15 | C2864845 TPS259474LRPWR | TI RPW0010A 4225183/A | right, top view | equal; mask 0.025; power pins two openings | on our pads | F11 | right |
| U16 | C5218924 TLV803EA30DBZR | TI DBZ0003A 4214838/F | right, top view, rechecked clean | equal | on our pads | F50 | right |
| Q1 | C469327 SI1308EDL-T1-GE3 | Vishay AN826 | right | equal | on our pads | | right |
| D1 | C264519 19-337/R6GHBHC-A01/2T | Everlight 2016 and 2010 | right; the two documents number the same terminals differently (F88) | equal | on our pads | F40 | right |
| D2 to D5 | C82046 MBR0530T1G | onsemi, p. 4 | pad 1 cathode | equal | on our pads | | right |
| D6 | C50603 PMEG3050EP | Nexperia, Figs. 14, 15 | cathode to +5V, placement 90°, rechecked clean | equal to the reflow land (F58 rejected) | on our pads | F87 | right |
| F1 | C210355 MF-FSMF010X-2 | Bourns, p. 2 | no polarity | equal | on our pads | F44 | right |
| L1, L2 | C3151182 XAL4020-222MEC, C54731 SWPA4030S470MT | Coilcraft, p. 4; Sunlord, p. 2 | L1's marked lead not requested (F20) | equal | on our pads | | right |
| SW1, SW2 | C127481 SKRTLBE010 | Alps KRT-701 and land drawing | right, contacts 1 and 3 on ground | equal, frame lands 1.3 × 0.9 mm (F86 rejected) | on our pads | stock 210 | right |
| J1 | C165948 TYPE-C-31-M-12 | HRO drawing rev. A | right, component side, rechecked clean | equal; rings 0.20 mm; shell legs with paste on the component side | contact lands 0.198 mm beside JLCPCB's in one direction, both pegs within 0.010 mm | F04, F94 | right, legs to be looked at |
| J5 | C3249999 KH-FPC0.5-H2.0SMT-24P-QCHF | Kinghelm rev. L | right, all 24 lines as the panel's table, either contact side works | equal | on our pads | F18, F90 | right |
| J6 | not fitted, LD2412 or LD2410S | Hi-Link V1.01 and V1.2 | right for both modules, antennas up | holes 1.1 mm, pads 1.7 mm | not placed | F74 | right |
| Resistors 0402, 0603, 0805 | see the parts list | UNI-ROYAL, RESI, Yageo, Vishay | - | equal to each maker's land | on our pads | | right |
| Capacitors 0402, 0603, 0805 | see the parts list | Samsung manual p. 33 | - | inside Samsung's ranges | on our pads | F59 | right |

## Power budget and current paths

Calculated from maker data and the netlist, nothing measured: no board exists. Sources: [circuit review](../../preorder/2026-12-23/findings/blind-circuit.md) sections 3.2 and 3.4, [tolerance corners](../../preorder/2026-12-23/analysis/CORNERS.md), [parts review](../../preorder/2026-12-23/findings/clean-bom.md), `audit_pcb.py` for the copper.

### Limits

| Item | Minimum | Nominal | Maximum | Kind |
|---|---:|---:|---:|---|
| Input turn-on at the plug (U15) | 4.27 V | 4.34 V | 4.43 V | guaranteed limits, resistors at their tolerance |
| Input turn-off | not published | 3.94 V | 4.04 V | |
| Overvoltage cut-off | 6.17 V | 6.36 V | 6.59 V | above USB's 5.5 V |
| Input current limit (U15, latches) | 1.80 A | 2.03 A | 2.20 A | guaranteed at R42 = 1.65 kΩ |
| Main 3.3 V (U2) | 3.236 V | 3.307 V | 3.378 V | |
| Reset release (U16) | 3.046 V | 3.117 V | 3.189 V | 47 mV below the lowest 3.3 V output (F50) |
| Radar 5 V limit (U13) | 238 mA | 293 mA | 353 mA | LD2412 asks for more than 200 mA |
| Radar 3.3 V limit (U14) | 328 mA | 390 mA | 458 mA | LD2410S peaks at 118.5 mA |

### Loads by operating state

| State | Peak at 5 V | Steady at 5 V | Source allowed |
|---|---:|---:|---|
| Restricted, USB programming | about 0.39 A, no sensors, radar or display | about 0.1 A | any port |
| Setup only | as above with the access point | about 0.1 A | 1.5 A with the radar allowance kept |
| Normal, no radar | about 0.61 A | about 0.25 A | 1.5 A or 3 A |
| Normal, with LD2412 | about 0.96 A, all peaks at once | 0.25 to 0.35 A | 3 A, or a dedicated 5 V / 2 A charger |
| All loads and the largest supply step together | 1.59 A (F39, pessimistic) | - | below the 1.80 A minimum of U15 |

Inrush about 7 mA into 37 µF at 0.2 V/ms; 4.7 µF ahead of U15 (USB allows 10 µF). Reverse current: U15 blocks, D6 holds +5V near +3V3 after unplugging. The sensor regulator U3 may see its output 5.5 V above its input, at most 3.35 V occurs here (F78 rejected).

**Copper.** `audit_pcb.py` supply paths: the longest sensor feed (SCD41's emitter supply) has 107 mΩ, 22 mV at its 205 mA peak. The one weak point is U2's ground, shared through a single 0.3 mm via (F06). Not measurable here: load steps and loop stability of U2 (no oscilloscope, no simulator).

**Firmware controls.** The three switched supplies are off at reset by pull-downs. The 10 ms source watch sheds the loads about 25 ms after a drop. Known weaknesses on the firmware list: F01, F02, F03, F66, F95.

## Strapping pins and power-up states

| Pin | Held by | Level at reset | Required | Result |
|---|---|---|---|---|
| IO8 | R8 10 kΩ to +3V3 | high | high for download mode, free otherwise | right |
| IO9 (BOOT) | R7 10 kΩ to +3V3, SW2 to ground | high, low while pressed | high to start the firmware | right; the case's tab must not hold it (F80) |
| IO15 (display clock), IO4 (microphone clock), IO5 (microphone data, R25 and R47 to ground) | their nets | any | matter only with burned eFuses or SDIO start | right |
| EN | R6 10 kΩ, U16 open drain, SW1 | low until 200 ms after 3.3 V is up | rise after the supply | right |
| IO2 (board ID) | R22 4.7 kΩ to ground against 45 kΩ inside | 0.31 V | below 0.825 V | right, revision 2.0 |
| IO3 (radar 5 V) | R15 100 kΩ to ground | low | off | right |
| IO10 (sensor supply) | R21 100 kΩ to ground | low | off | right |
| U16 output, U15 power-good | open drain | low until in range | - | right |

The three schematic notes on straps, display supply and addresses had stayed in the first blind export; the [clean circuit review](../../preorder/2026-12-23/findings/clean-circuit.md) derived all of them again from maker documents without the notes.

## Bill of materials

55 lines, 111 placed parts. Stock from JLCPCB's part pages on 23 December 2026, 55 of 55 lines in stock (`evidence/jlc-stock-2026-12-23.txt`). "Needed" covers two units with JLCPCB's loss allowance and minimum quantity. Lowest reserves: U1 27 for 5, SW1/SW2 210 for 5, U6 208 for 2. A number after an alternative is its stock.

Reflow limits: U6 and U7 245 °C, U4 235 to 250 °C, the others higher where their makers state a limit (none for J5); JLCPCB's Standard process runs at 240 ± 5 °C. Temperature: the panel (0 to 50 °C) and the SGP41 (up to 50 °C) are the narrowest. Life cycle: TI's parts are active, U11 is end of life at TDK, no state could be found for the other makers' parts.

| Part | LCSC | Places | Stock 23 Dec | Needed for 2 | Class | Moisture level | Alternative |
|---|---|---|---:|---:|---|---|---|
| CL21A226MAQNNNE | C45783 | C1, C2, C5, C35 | 3,843,120 | 12 | basic | 1 or not limited | not needed |
| CL10A106MA8NRNC | C96446 | C3 | 4,328,991 | 20 | basic | 1 or not limited | not needed |
| CL21A475KBQNNNE | C98192 | C4, C9, C26, C42, C44, C45, C46, C47 | 280,964 | 22 | extended | 1 or not limited | C162420 |
| CL05B104KO5NNNC | C1525 | C6, C8, C10, C13, C14, C30, C31, C32, C38 | 26,049,812 | 33 | basic | 1 or not limited | not needed |
| CL05A105KA5NQNC | C52923 | C7, C11, C12, C40, C41 | 12,256,432 | 22 | basic | 1 or not limited | not needed |
| CL10A105KB8NNNC | C15849 | C17, C18, C19, C20, C21, C22, C23, C24, C27, C28 | 11,892,207 | 30 | basic | 1 or not limited | not needed |
| CL21A475KAQNNNE | C1779 | C25 | 1,507,050 | 20 | basic | 1 or not limited | not needed |
| CL05B104KA5NNNC | C155422 | C34, C37 | 31,687 | 20 | extended | 1 or not limited | C307331 |
| CL05B103KA5NNNC | C318576 | C39, C43 | 96,562 | 20 | extended | 1 or not limited | C15195 |
| 19-337/R6GHBHC-A01/2T | C264519 | D1 | 9,831 | 6 | extended | floor life 1 year | none |
| MBR0530T1G | C82046 | D2, D3, D4, D5 | 125,562 | 10 | extended | 1 or not limited | not needed |
| PMEG3050EP,115 | C50603 | D6 | 15,111 | 5 | extended | 1 or not limited | not needed |
| MF-FSMF010X-2 | C210355 | F1 | 15,141 | 6 | extended | 1 or not limited | not needed |
| TYPE-C-31-M-12 | C165948 | J1 | 190,548 | 2 | extended | 1 or not limited | not needed |
| KH-FPC0.5-H2.0SMT-24P-QCHF | C3249999 | J5 | 946 | 2 | extended | not stated | none |
| XAL4020-222MEC | C3151182 | L1 | 8,871 | 2 | extended | 1 or not limited | not needed |
| SWPA4030S470MT | C54731 | L2 | 15,677 | 6 | extended | 1 or not limited | not needed |
| SI1308EDL-T1-GE3 | C469327 | Q1 | 19,649 | 5 | extended | 1 or not limited | not needed |
| 0402WGF5101TCE | C25905 | R1, R2 | 8,663,284 | 20 | basic | 1 or not limited | not needed |
| PTFR0402B470RP9 | C478872 | R3 | 46,365 | 5 | extended | 1 or not limited | C852799 (18) |
| PTFR0402B150RP9 | C2693064 | R4 | 4,215 | 5 | extended | 1 or not limited | C852539 |
| 0402WGF1002TCE | C25744 | R6, R7, R8, R37 | 37,914,642 | 23 | basic | 1 or not limited | not needed |
| 0402WGF3300TCE | C25104 | R9 | 2,068,531 | 20 | basic | 1 or not limited | not needed |
| 0402WGF1000TCE | C25076 | R10, R11, R29, R30, R43, R47 | 8,005,918 | 27 | basic | 1 or not limited | not needed |
| 0402WGF2201TCE | C25879 | R12, R13 | 2,827,032 | 20 | basic | 1 or not limited | not needed |
| 0402WGF470KTCE | C25121 | R14 | 151,914 | 20 | extended | 1 or not limited | C137962 |
| 0402WGF1003TCE | C25741 | R15, R20, R21, R25, R26, R27 | 15,059,016 | 24 | basic | 1 or not limited | not needed |
| RC0603FR-071ML | C105578 | R18 | 3,116,105 | 20 | extended | 1 or not limited | not needed |
| CRCW08052R20FKEAHP | C2078808 | R19 | 12,752 | 6 | extended | 1 or not limited | not needed |
| 0402WGF4701TCE | C25900 | R22 | 13,852,330 | 20 | basic | 1 or not limited | not needed |
| 0402WGF3303TCE | C25778 | R28, R32 | 511,707 | 20 | extended | 1 or not limited | C138006 |
| 0402WGF1004TCE | C26083 | R33 | 3,736,132 | 20 | basic | 1 or not limited | not needed |
| RT0402BRD07196KL | C852585 | R34, R44 | 13,761 | 20 | extended | 1 or not limited | not needed |
| RT0402BRD07150KL | C852538 | R35 | 58,761 | 20 | extended | 1 or not limited | not needed |
| 0402WGF4302TCE | C8329 | R36 | 625,470 | 20 | extended | 1 or not limited | C185415 |
| RT0402BRD0726K1L | C728557 | R38 | 6,054 | 20 | extended | 1 or not limited | not needed |
| RT0402BRD0710KL | C190095 | R39 | 1,256,469 | 20 | extended | 1 or not limited | not needed |
| 0402WGF4702TCE | C25792 | R40 | 3,798,798 | 20 | basic | 1 or not limited | not needed |
| 0402WGF3302TCE | C25779 | R41 | 1,545,470 | 20 | basic | 1 or not limited | not needed |
| 0402WGF1651TCE | C25869 | R42 | 11,204 | 20 | extended | 1 or not limited | C185453 |
| CRCW08051R00FKEAHP | C313850 | R45, R46 | 4,780 | 6 | extended | 1 or not limited | not needed |
| SKRTLBE010 | C127481 | SW1, SW2 | 210 | 5 | extended | not stated | none |
| TPD2E2U06DCKR | C1855726 | U1 | 27 | 5 | extended | 1 or not limited | C915089, new placement check first |
| TPS62932DRLR | C3032935 | U2 | 10,625 | 2 | extended | 1 or not limited | not needed |
| SGM2210-3.3XN5G/TR | C5151474 | U3 | 5,309 | 2 | extended | 1 or not limited | not needed |
| ESP32-C6-WROOM-1-N8 | C5366877 | U4 | 3,086 | 2 | extended | 3 | none (8 MB needed) |
| SHT45-AD1B-R2 | C5221601 | U5 | 3,900 | 2 | extended | 1 or not limited | not needed |
| SCD41-D-R1 | C3659362 | U6 | 208 | 2 | extended | 1 (Sensirion v1.7), 3 in JLCPCB's record | C3659294 (other reel) |
| SGP41-D-R4 | C3659325 | U7 | 1,332 | 2 | extended | 1 or not limited | not needed |
| BMP581 | C5362283 | U8 | 16,200 | 2 | extended | 1 or not limited | none |
| ICS-43434 | C5656610 | U11 | 4,164 | 2 | extended | 1 or not limited | none, end of life at TDK |
| VEML6031X00 | C3678616 | U12 | 3,122 | 2 | extended | 2a (Vishay), 3 in the record | none (VEML60311X00 has another address) |
| TPS25200DRVR | C128401 | U13, U14 | 10,080 | 5 | extended | 2 (TI) | C2653855 |
| TPS259474LRPWR | C2864845 | U15 | 6,933 | 2 | extended | 2 (TI) | none (the A variant restarts by itself) |
| TLV803EA30DBZR | C5218924 | U16 | 11,469 | 5 | extended | 1 or not limited | not needed |

## Independent analyses (kicad-happy)

Version 3.0.2. All 314 findings are settled one by one in [`TRIAGE.md`](../../preorder/2026-12-23/analysis/TRIAGE.md).

| Analyser | Findings | Result |
|---|---:|---|
| analyze_schematic | 61 | real at C: no surge part on VBUS, divider value (F13) |
| analyze_pcb | 118 | real: antenna over board material (F45), test pads (F32); open: fiducials on the rails (F46), rails and tabs (F05) |
| cross_analysis | 4 | real at C: ground under one USB line (F35) |
| analyze_emc | 72 | real at C: USB line, microphone clock (F29); its score of 20.5 of 100 comes from false alarms |
| analyze_thermal | 4 | U2 and U3 only; heat to the sensors cannot be shown without the closed unit (F07) |
| analyze_gerbers | 0 | pass, again on the closing files |
| fab_release_gate | 12 checks | 9 pass, 3 warnings, 0 fail, the same on the closing files |
| what_if | 18 runs | resistor tolerances; the current-limit resistors are calculated by hand |
| lifecycle_audit | 55 | no information, LCSC gives no life-cycle state |

In total 241 false alarms or statements, 11 real points and 62 open ones, none of priority A. Not run: SPICE (no simulator installed) and gerbv (F55).
