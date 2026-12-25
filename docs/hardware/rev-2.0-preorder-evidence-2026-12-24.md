# Revision 2.0 evidence for the pre-order check of 24 December 2026

Report: [`rev-2.0-preorder-check-2026-12-24.md`](rev-2.0-preorder-check-2026-12-24.md). All paths below are in the run folder [`preorder/2026-12-24/`](../../preorder/2026-12-24/) unless they say otherwise. `F..` are the causes of [`findings/FINDINGS.md`](../../preorder/2026-12-24/findings/FINDINGS.md), numbered from F201 so that they cannot be mixed up with those of 23 December. Raw exports, private copies and downloads stay out of git; reports, logs, scripts, measurements and the order files are in it. The run started on 24 December and ended on 25 December 2026.

## Inputs and reproduction

| Step | Result | Record |
|---|---|---|
| Start commit | `f6cc6ee`, 55 commits ahead of origin/main, clean | `STATE.md` |
| Tools | KiCad 10.0.8, Python 3.15.2, KiCad's Python 3.11.5, kicad-happy 3.0.2 | `STATE.md` |
| Schematic | ERC 0; netlist equals the intended one, 148 parts, 72 nets; rendered again with 0 lines different | `evidence/candidate/check_schematic.log`, `evidence/schematic-vs-render.txt` |
| Board | The committed board keeps the hand-checked routes (`gen_pcb.py --keep`). The same command reproduces it with 0 differences | `evidence/candidate/compare-keep.log` |
| Full route without `--keep` | Passes every check but differs in 40 items on GND, +3V3 and /EPD_RST (tracks, vias, pours). Pads, mask, paste, parts list and placement are equal. The committed board is the one judged and ordered | `evidence/compare-board.log` |
| `check_pcb.py --require-routed`, `audit_pcb.py` | exit 0; 0 parity differences, 0 unrouted | `evidence/candidate/` |
| Order files | BOM and placement file equal; Gerbers and drills equal by geometry. ZIP hashes differ on every run because of time stamps | `evidence/candidate/compare-gerbers.log` |
| `check_fab.py` | exit 0 on the reproduction and on the committed files, and on the files made again from the final commit | `evidence/candidate/check_fab_committed.log`, `evidence/closing-2/` |
| Closing run on the final commit, in an isolated copy | All 21 steps exit 0. The full route repeats itself and passes every check. With `--keep` the board has 0 differences, parts list and placement file are equal, seven Gerber layers and both drill files are equal; on the two copper layers six ground areas carry one more or one fewer point on a straight line, area and outline the same (largest distance 0.000 mm) | `evidence/closing-2/summary.txt`, `region_diff.log` |
| `analyze_gerbers`, `fab_release_gate` | no finding; 9 pass, 3 warnings, 0 fail | `analysis/gerber.txt`, `analysis/fab_release_gate.txt` |
| Final candidate | `5cc073ee5f694cf27195cc1f164b2fde08414c78` | `STATE.md` |

## Review quality

### Roles

| Role | Model, effort | Report |
|---|---|---|
| Lead, own pass, corrections | Claude Opus 5.6, xhigh | `analysis/CHECKLIST.md`, `evidence/lead/` |
| Source gatherers, six groups | Claude Sonnet 5.6, medium | `datasheets/sources-*.md` (not in git) |
| Analysers and triage | Claude Opus 5.6, high | `analysis/TRIAGE.md`, `CORNERS.md` |
| Planter of the test faults | Claude Opus 5.5, high | `calibration/KEY.md` |
| Blind circuit, footprints 1 | Claude Opus 5.5, max | `findings/blind-circuit.md`, `blind-footprints-1.md` |
| Blind footprints 2 | Claude Opus 5.6, max | `findings/blind-footprints-2.md` |
| Blind assembly | Claude Opus 5.6, high | `findings/blind-assembly.md` |
| Blind layout | Claude Opus 5.5, high | `findings/blind-layout.md` |
| Blind parts list | Claude Opus 5.5, xhigh | `findings/blind-bom.md` |
| Pre-mortem | Claude Opus 5.6, xhigh | `findings/blind-pre-mortem.md` |
| Clean coverage: circuit, footprints, layout, parts list | Claude Opus 5.5 (max, high, xhigh), footprints Claude Opus 5.6 (max) | `findings/clean-*.md` |
| Claim extractors, three | Claude Sonnet 5.6, high | `findings/claims*.md` |
| Claim verifiers, 15 batches | Claude Opus 5.5, high | `findings/claims-verified-*.md` |
| Finding verifiers, ten batches | the model that did not raise the finding, high | `findings/verified-*.md` |
| Disposition reviewer | Claude Opus 5.5, high | `findings/disposition-1.md` |
| Register gatherer | Claude Sonnet 5.6, high | condensed by the lead into the [system register](rev-2.0-system.md) |
| Red team, round 1 | Claude Opus 5.6, high | `findings/redteam-1.md` |
| Finding verifier and disposition reviewer of round 2 | Claude Opus 5.5, high | `findings/verified-late6.md`, `disposition-2.md` |
| Red team, round 2 | Claude Opus 5.5, high | `findings/redteam-2.md` |
| Finding verifier of round 3 | Claude Opus 5.6, high | `findings/verified-late7.md` |
| Disposition reviewer of round 3 | Claude Opus 5.5, high | `findings/disposition-3.md` |
| Red team, round 3 | Claude Opus 5.6, high | `findings/redteam-3.md` |
| Whole-board loss review from operation | Claude Opus 5.6, max | `findings/loss-operation.md` |
| Whole-board loss review from assembly | Claude Opus 5.5, max | `findings/loss-assembly.md` |
| Final blind review of the area the corrections touch (assembly, order files) | Claude Opus 5.6, high | `findings/final-assembly.md` |
| Disposition reviewer of the last causes | Claude Opus 5.5, high | `findings/disposition-4.md` |
| Prosecutor | Claude Opus 5.5, max | `findings/prosecutor.md` |
| Finding verifier of the prosecutor's points | Claude Opus 5.6, high | `findings/verified-late8.md` |
| Disposition reviewer of the prosecutor's points | Claude Opus 5.5, high | `findings/disposition-5.md` |
| Disposition reviewer of the corrected texts | Claude Opus 5.5, high | `findings/disposition-6.md` |

Reports were locked by hash when they arrived (`findings/LOCKED.md`); `evidence/scripts/verify_locks.py` finds all of them unchanged.

### Private tests and clean coverage

| Area | Planted fault | Found |
|---|---|---|
| circuit | R4 in the 3.3 V converter's divider 100 Ω instead of 150 Ω, so 4.56 V | yes |
| footprints 1 | D6 turned by 180° in the placement file | yes |
| footprints 2 | U16's footprint mirrored | yes |
| assembly | an open via inside U3's ground land | yes |
| layout | ground copper under the radio antenna | yes |
| parts list | C27 rated 16 V on the 20 V rail | yes |

All six at the first attempt. None is in the candidate. What a planted fault had hidden was reviewed again on copies without faults (`findings/clean-*.md`): all six places are right. Limit of the test: four of the six faults are the same as on 23 December, chosen again by a fresh planter (`findings/CALIBRATION.md`).

### Challenges after the reviews

| Challenge | Result | Effect |
|---|---|---|
| Finding verifiers, before the corrections | 58 causes in ten batches: 9 rejected, two confirmed at A (the order remarks F289, the firmware fault F201), none needs a change of the board | Dispositions; F289 confirmed as the one point that must be corrected before the order |
| Disposition review 1 | All 110 causes by ID and every new text: no hold, 109 dispositions agreed, one changed (F308: next print instead of a lamp test), 14 remarks on the new order texts and instructions | All taken over but one sentence, before anything was committed (`analysis/DISPOSITIONS.md`, last section) |
| Red team 1 (`f6cc6ee` to `f293216`, texts only) | No A, two B: tab positions only in the PDF (F311), a diode row that misses one shorted diode (F312); eleven C | Verifier: both B confirmed. Disposition review 2: no hold, five of five agreed, five changes of the texts. All taken over; the plug size (F313) rejected from the current USB-C release |
| Red team 2 (`f293216` to `d476dde`) | No A, five B, nine C, all about the order texts, the B all caught by the look at the production file (F316 to F320) | Verifier: all to C. Disposition review 3: no hold, five of five agreed, three changes of the texts, taken over |
| Red team 3 (`523f25d`, `5cc073e`) | No A, no B, seven C (F321 to F323): the short remark lost the words "top view", settings not written down, wording | No correction round is left and none is needed: checks at the order and notes for the next edit |
| Both whole-board loss reviews, on the final commit | No A. One B, known (microphone clock at the tabs, F244); two C (F326, F328). One gap, settled: the USB socket's slots equal the maker's drawing (F327). Every margin they calculated agrees with the decision audit | [Comparison](../../preorder/2026-12-24/analysis/LOSS-COMPARISON.md); nothing changes |
| Final blind review of assembly and order files, on the final commit | No A, no B, two C (F324, F325): all 115 placements, lands, polarities and order files right by its own reconstruction, no collision in the case | Two points for the order |
| Disposition review 4 (F321 to F328) | No hold, seven of eight agreed. A minimum number of tabs has no source and was dropped. One point the lead had passed over: the ground joint of U3 (F329) | Taken over |
| Prosecutor, on the final files and the draft of the report | No reason in the board, the parts list, the placement or the Gerbers; nine parts checked again from the maker's sheet to the Gerber, all right. 14 points (one A, two B) and eight doubts, about the report and the instructions (F330 to F335). It would have held the order for about an hour, for a corrected PDF | The report no longer says that the cooling rule keeps the units safe; drying is in the order table; [corrections to the instructions](rev-2.0-preorder-check-2026-12-24.md#corrections-to-the-instructions) listed; doubts answered in the report |
| Check of the prosecutor's points and of every new text | F330 confirmed at B, F331 in part at C, F332 at B, F334 at C. Two of the lead's new texts were wrong: a COM port also appears on a healthy board, and overload is normal on small meter ranges | Both rewritten; the message for JLCPCB asks for no baking instead of naming a temperature |
| Disposition review 5 (F212, F324, F330 to F335) | No hold. Six of eight agreed, F330 in part, F331 with another text. The draft allowed closed units to run before Norman has answered | Taken over: no closed unit on a normal socket before the answer |
| Disposition review 6, of the corrected texts | No hold. Six texts still had to change: BOOT has no test pad on the back, a long press can restart a unit in its first seconds, two sentences of the question to Norman, two on drying | All taken over in the reviewer's words, and most of what it called nicer |


### Deviations and mistakes

- **Isolation:** all roles ran as fresh sessions through T3's `delegate_task`, not through the Agent tool that `runtimes.md` names, because that tool passes on commit subjects and the lead's memory index (found on 23 December). Two probes of the replacement were clean.
- **Client strings:** three claim verifiers (batches 01, 08, 10) sent a browser-like client string for some public downloads, against the project's rule. The documents are public; nothing was bypassed or logged in to. Batches 01 and 10 fetched the files they used again with a plain client: identical. Later briefs name the rule outright. The loss review from assembly still sent the word "Mozilla/5.0" for several files; it repeated two with curl's own name and got the same bytes.
- **Repository contact:** the verifier of the power findings ran `git status` once on the main checkout. It saw one directory name and nothing else. The loss review from assembly did the same by mistake, with the same single line.
- **Copies:** one claim verifier (batch 15) wrote a text file into its own copy and moved it out at once. Checksums show that no supplied file was changed in any copy.
- **JLCPCB records:** the project's fetch script was refused (HTTP 403) and not worked around. The 56 records stored on main (23 and 24 December) were checked and used; one was compared in a browser before the site also refused that. Fetching or comparing them again is a step of the order day.
- **Lead's mistake, found by the last blind review:** the order PDF, written in the first correction round, names the wrong place for the solder-free area under U6 (F324). The remark it replaced named no place. Two red teams and three disposition reviews passed over the sentence.
- **Lead's mistakes, repaired:** an early version of the checklist put all ceramics across the edge at 5.26 mm or more; measured again, C30 stands at 3.87 mm and C40 at 4.77 mm (F307). A first disposition of F246 called the case's steel screws beside the antenna covered; it is now a test on the prototype. The order step's counts of parts still described the set of 23 December; the disposition reviewer found it.
- **Not run:** ngspice and gerbv (not installed, nothing may be installed) and the case program (uv and build123d missing). The case result of 19 December is inherited; case files, outline and the positions of the connector, buttons, sensors and module are unchanged since. The small parts moved on 24 December were checked against the case's dimensions by the blind assembly reviewer and in the [report on that change](rev-2.0-review-fix-2026-12-24.md).
- **Not measurable without parts or an oscilloscope:** loop stability, load steps, radio range, sound quality, heat in the closed case.
- **Old source, settled:** the verifier of round 2 confirmed a too small plug housing (F313) from the USB-C cable and connector release of 2019. The current release 2.5 gives 12.85 × 7.0 mm at most, as the case page says; the lead and the disposition reviewer of round 2 checked it and rejected F313.
- **Checksum notes at locking:** four late reports show one changed supplied file. It is the lead's own last edit of the brief after the checksum list was written, not the reviewer's.


## Decision audit

216 claims were taken from the project's decisions, pages and firmware (`findings/claims.md`, `claims-more-documents.md`, `claims-more-code.md`), 176 of them critical. 15 batches answered neutral questions about them from makers' documents and the files, without seeing the project's own answer. The lead then compared both (`findings/AUDIT.md`, one row per claim with its second method).

| Result | Critical | Other |
|---|---:|---:|
| Confirmed | 100 | 22 |
| Confirmed as an accepted risk | 30 | 3 |
| Confirmed with a limit, a difference, a gap or an open condition | 30 | 10 |
| Confirmed in part | 11 | 4 |
| Refuted | 2 | 1 |
| Unproven | 3 | 0 |

**Refuted.** None of the three concerns a part, a land or a net.

| Claim | What is wrong | Disposition |
|---|---|---|
| C151: no direct light reaches the pressure sensor | About 23 % of the sky above the lid is visible straight through the grille. Known since 23 December | Case page: closed over the sensor in the next print, until then no sun or lamp on the grille (F308) |
| C304: the firmware never drives the microphone's lines while it has no supply | Not true for one assembly fault, an open supply joint at the microphone | That joint is looked at on the X-ray (F295) |
| C307: forced refreshes cannot wear the display | A sender on the own network could use up the panel's million refreshes in 40 to 50 days | Firmware list (F281) |

**Critical claims that stay unproven.** None can be settled before parts exist.

| Claim | What is missing | Bound and disposition |
|---|---|---|
| C037: supply ripple at the CO₂ sensor below 30 mV | an oscilloscope | 5 mV or less by one estimate, 36 mV by the project's own upper one. Judged by the CO₂ readings (F251) |
| C040: no overshoot of the sensor supply after a dropout | no figure from the maker | No path to such a recovery was found (F251) |
| C095: the display supply stays inside its limits with an open D2 | the controller's behaviour is not published | An assembly fault, found by two diode readings before the panel is connected (F254, T1) |

## Checklist status

Candidate `f6cc6ee`. Status: **V** verified, **F** finding (ID in `findings/FINDINGS.md`), **N** not applicable, **G** gap. Class: M measured, R read, C calculated, 1.0 proven on
revision 1.0's board, X cannot be shown without parts. Pointers: `ev/` = `evidence/`, `fi/` = `findings/`. A report with a planted fault counts only for what the plant did not touch;
the masked places are covered by the `clean-*` reports.

### 0. Repeatability

| Item | Status | Evidence |
|---|---|---|
| Generators reproduce footprints, board, order files | V, M | `gen_footprints.py` equal; `gen_pcb.py --keep` gives the committed board with 0 differences (`ev/candidate/compare-keep.log`); BOM and CPL equal, Gerbers and drills equal by geometry. The full route without `--keep` passes every check but differs in 40 items on GND, +3V3 and /EPD_RST (`ev/compare-board.log`): explained, the kept board is the candidate |
| Order files from the final board with fresh pours | V, M | `ev/candidate/gen_fab.log`, `ev/candidate/check_fab_rebuilt.log`; clean layout reviewer: Gerbers plotted again with 0 pixels different, pours refilled with 0 difference (`fi/clean-layout.md` 3) |
| Design rules against JLCPCB's published limits today | V, M + R | Board rules: track and space 0.15, via 0.30/0.50 minimum (used 0.30/0.60), copper to edge 0.30, hole to hole 0.50. JLCPCB's page read 24 December (`STATE.md`, phase 6 notes): 0.10/0.10, via 0.15/0.25, plated ring 0.18 minimum (used 0.20 at J1, 0.30 at J6), pad hole to hole 0.45, routed edge 0.20, green dam 0.10, opening to foreign copper 0.09 (used 0.10), unplated hole 0.50 (U11's port 0.50, at the limit) |
| Exclusions and waivers | V, M | `climasense.kicad_pro`: DRC exclusions empty, no ERC section and so no ERC exclusion; five DRC tests set to ignore (footprint filters, footprint type, missing courtyard, track not centred on via, tuning profile). None hides a fault found otherwise |
| Schematic, board, firmware and documented interfaces agree | V, M + R | `ev/candidate/check_schematic.log`, `ev/schematic-vs-render.txt`; pin map read again by the circuit and layout reviewers |
| BOM, placement and board agree | V, M | `ev/candidate/check_fab_committed.log`: 56 lines, 115 parts; `ev/lead/place.txt` |

### 1. Circuit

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

### 2. Parts and BOM

| Item | Status | Evidence |
|---|---|---|
| Number behind each line matches value, rating, package | V, M + R; F219 | `ev/jlc-validate.txt`, `fi/blind-bom.md`; masked line in `fi/clean-bom.md` |
| Stock for two units plus spares, tier, lifecycle, alternative | V, M; F207, F233 | `ev/jlc-stock-2026-12-24.txt`: 56 of 56 in stock |
| Temperature range | V, R | `datasheets/sources-*.md`, `fi/blind-bom.md`; panel 0 to 50 degC and SCD41 narrowest |
| Reflow and moisture limits | V, R; F205, F206, F214, F218 | same; U12 260 degC (Vishay 80007 p. 14), SCD41, SGP41 245 degC |
| Order settings | V, R; F243 | `docs/hardware/ordering.md` |

### 3. Footprints and pinouts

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

### 4. Soldering and assembly

| Item | Status | Evidence |
|---|---|---|
| Tombstoning, skew, copper balance | V, M | `ev/candidate/audit_pcb.log` "Pad balance", `fi/blind-assembly.md`, `fi/blind-footprints-2.md` |
| Vias at pads | V, M | no via centre in any land (`fi/CALIBRATION.md`), no via drill nearer than 0.35 mm to a leadless land; U4's twelve as Espressif draws (F227) |
| Mask dams | V, M | none under 0.12 mm except between J1 pads of one net (JLCPCB 0.10 green) |
| Cleaning, solvents, conditioning | V, R; F231 | remark in `gen_fab.py`, makers' handling sheets |
| Finish | V, R | ENIG |
| Heavy or tall parts | V, R | one side only, rails clear |

### 5. Mechanical

| Item | Status | Evidence |
|---|---|---|
| Ceramics: size, direction, distance | V, M | `ev/lead/mfg.txt`: none larger than 0805. Nearest courtyards to a long edge: C45, C47 1.48 mm, C34 2.09 mm, C31 2.54 mm, all parallel. Measured again on 25 December by pad edges: across the edge stand C30 3.87 mm (5.9 mm beside the tab at 103 to 109), C40 4.77 mm (in a no-tab stretch), C10 5.00 mm, the others 5.5 mm and more; F307. (An earlier version of this line said 5.26 mm for all of them, which was wrong.) C8 0.73 mm from the short edge, parallel to it (F238) |
| Board against J1's pegs, J5, screws | V, M + R; F222, F246, F276 | `fi/blind-assembly.md`, `fi/clean-footprints.md` |
| Edge clearance by process | V, M; F244 | pours 1.00 mm at the long edges, tracks 0.70 mm (policy: 1.0 and 0.4), SW1 and SW2 frame lands 0.40 mm; routed tabs, no V-cut |
| Heights against frame, bracket, case | V, M | `fi/blind-assembly.md`; case script not runnable here (F242) |

### 6. Layout, electrical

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

### 7. Consistency

| Item | Status | Evidence |
|---|---|---|
| Widths, entries, corners, rows | V, M; F236 | `ev/candidate/audit_pcb.log` |
| Silkscreen | V, M; F236 | |
| Teardrops | N | none used, none asked for |

### 8. Order files

| Item | Status | Evidence |
|---|---|---|
| `gen_fab.py`, `check_fab.py` | V, M | logs, exit 0; ZIP of 11 files equal to `fab/gerbers` |
| Independent reading of Gerbers and drills | V, M | `gerber.txt` 0 findings; both footprint reviewers and the clean layout reviewer |
| Settings and remarks against the files | **F**, R; F289 (order gate), F243, F244, F290 | `fi/blind-assembly.md`, `fi/blind-bom.md`; length of JLCPCB's remark fields `ev/jlc-order-page/README.md`, `fi/verified-late3.md` |

### 9. Firmware fit

| Item | Status | Evidence |
|---|---|---|
| Revision, pin map, reset levels | V, R + M; F226 | `fi/blind-circuit.md`, `fi/clean-layout.md` 1 |
| State table, source changes, recovery | **F** firmware, R; F201 (confirmed), F202, F281, F259, F260 | same, `fi/blind-pre-mortem.md` |
| Concurrent loads, interlocks | V, R; F203, F215, F266, F277, F299 | same |
| Update, rollback | V, R | same; not built or run in this check: **G** |

### 10. Leadless joints

V, M + C. Table in `fi/blind-footprints-2.md`; actual joints: X, X-ray on receipt.

### 11. Case

V, M. No case fault needs a board change. The case program cannot run here: F242. For the next print: USB opening F291, buttons F292, light on U8 F308. On the page: wall screws F310.

### 12. The project's own statements (phase 5)

All 216 statements answered by reviewers who did not see the project's reasons, 25 December: `fi/AUDIT.md`. Refuted: C151 (light on U8, known since 23 December), C304, C307. The others confirmed, partly
confirmed or impossible to show without parts; each gap has an ID from F248 to F310. No statement's refusal changes the board.

## Footprints, one row per part type

Terminals, view, lands, mask and paste were read from the makers' documents by two blind reviewers ([footprints 1](../../preorder/2026-12-24/findings/blind-footprints-1.md), [footprints 2](../../preorder/2026-12-24/findings/blind-footprints-2.md), sections 5 to 7), the circuit reviewer (pins) and, for the small packages and the parts the test faults had touched, a [clean review](../../preorder/2026-12-24/findings/clean-footprints.md) (section 5). Placement against JLCPCB's own drawings: `check_fab.py` and a second reconstruction without its code (`evidence/lead/place.txt`), 115 parts, no pad on a wrong number.

| Part | LCSC, maker number | Maker's document | Pins, view | Lands, mask, paste | JLCPCB's drawing | Limits, findings | Verdict |
|---|---|---|---|---|---|---|---|
| U1 | C915089 TPD2E2U06QDCKRQ1 | TI SLLSEJ9E, DCK0003A | right, top view, rechecked clean | equal; mask 0.05, 0 at pin 3 | rows 1.90 instead of 2.20 mm, part centred, exception in `check_fab.py` measured | direction in the placement preview (F264) | right |
| U2 | C3032935 TPS62932DRLR | TI SLUSEA4D, DRL0008A | right, top view, rechecked clean | equal; mask 0.025 | on our pads | ground vias of C1 and C2 (F211) | right |
| U3 | C5151474 SGM2210-3.3XN5G/TR | SGMICRO rev. A.1 | right, top view, rechecked clean | equal; no via in the ground land | on our pads | F306 | right |
| U4 | C5366877 ESP32-C6-WROOM-1-N8 | Espressif v1.4, Fig. 11-1 | right, all pins against `pins.h` | equal; twelve covered vias between the ground fields, 0.075 mm of overlap with the openings | on our pads | F227, F237 | right |
| U5 | C5221601 SHT45-AD1B-R2 | Sensirion SHT4x v7.3, Figs. 17, 18 | right, transparent top view | equal; no copper below | extra centre pad, left out on purpose | F250 | right |
| U6 | C3659362 SCD41-D-R1 | Sensirion SCD4x v1.7, Fig. 4 | right, top view | equal; paste at pads 10 and 11 moved 0.05 mm outward, away from the relief hole | on our pads | 245 °C (F205), stock 191 (F207) | right |
| U7 | C3659325 SGP41-D-R4 | Sensirion SGP41 v1.0, Fig. 18 | right, transparent top view | lands equal; paste enlarged for the 0.10 mm stencil, same volume as Sensirion's at 0.125 mm | on our pads | F284 | right |
| U8 | C5362283 BMP581 | Bosch DS004-13, Figs. 23, 30, 32 | right, both views | equal; common mask opening 2.30 mm as Bosch draws it | on our pads | F285 rejected, light F308 | right, joint height unproven until X-ray |
| U11 | C5656610 ICS-43434 | TDK DS-000069 v1.2, Figs. 13 to 15 | right, top view | lands equal, hole 0.50 mm unplated; paste ring in four parts with gaps of 0.34 mm | on our pads | X-ray of the ring and five pads (F204, F295) | right |
| U12 | C3678616 VEML6031X00 | Vishay 80007 rev. 1.4, p. 12 | right, top view | equal | on our pads | moisture level 2a | right |
| U13, U14 | C128401 TPS25200DRVR | TI SLVSCJ0F, DRV0006A | right, top view, rechecked clean | lands equal; pad paste as TI, pins same volume on 0.10 mm | on our pads | F216, F225 | right |
| U15 | C2864845 TPS259474LRPWR | TI SLVSFC9C, RPW0010A | right, top view | equal; mask 0.025; power pins two openings as TI | on our pads | F248, F275 | right |
| U16 | C5218924 TLV803EA30DBZR | TI, DBZ0003A | right, top view, rechecked clean | equal | on our pads | F208 | right |
| Q1 | C469327 SI1308EDL-T1-GE3 | Vishay 63399, AN826 | right, rechecked clean | equal | on our pads | F228 | right |
| D1 | C264519 19-337/R6GHBHC-A01/2T | Everlight, several revisions | right; two revisions number the same terminals differently | equal | on our pads | brightness F232 | right |
| D2 to D5 | C82046 MBR0530T1G | onsemi, p. 4 | pad 1 cathode, rechecked clean | equal | on our pads | F254 | right |
| D6 | C513108 PMEG3020EP,115 | Nexperia, Figs. 14, 15 | cathode to +5V, placement 90°, rechecked clean | equal to the reflow land | lands 0.24 mm nearer to each other at JLCPCB, same middle; exception measured | warm restart F212 | right |
| F1 | C210355 MF-FSMF010X-2 | Bourns rev. K, p. 2 | no polarity | equal | on our pads | | right |
| L1, L2 | C3151182 XAL4020-222MEC, C54731 SWPA4030S470MT | Coilcraft Doc 806; Sunlord, p. 2 | L1's marked lead not requested (F230) | equal | on our pads | | right |
| SW1, SW2 | C127481 SKRTLBE010 | Alps drawing | right, contacts 1 and 3 on ground | equal, no copper in the reserved area | on our pads | stock 210 (F207), case F292 | right |
| J1 | C165948 TYPE-C-31-M-12 | HRO drawing rev. A | right, component side, rechecked clean | equal; rings 0.20 mm; shell legs with paste on the component side | contact lands 0.198 mm beside JLCPCB's in one direction, both pegs within 0.010 mm | shell legs F276, case F291 | right, legs to be looked at |
| J5 | C3249999 KH-FPC0.5-H2.0SMT-24P-QCHF | Kinghelm rev. L | right, all 24 lines as the panel's table, either contact side works | equal | on our pads | ribbon F222, F278 | right |
| J6 | not fitted, LD2412 or LD2410S | Hi-Link V1.01 and V1.2 | right for both modules, antennas up | holes 1.1 mm, pads 1.7 mm | not placed | F279, F280, F283 | right |
| Resistors 0402, 0603, 0805 | see the parts list | UNI-ROYAL, RESI, Yageo, Vishay | - | inside every maker's range | on our pads | | right |
| Capacitors 0402, 0603, 0805 | see the parts list | Samsung, TDK | - | inside every maker's range | on our pads | F219, F307 | right |

## Power budget and current paths

Calculated from maker data and the netlist, nothing measured: no board exists. Sources: [circuit review](../../preorder/2026-12-24/findings/blind-circuit.md) sections 1 to 3, [tolerance corners](../../preorder/2026-12-24/analysis/CORNERS.md), [parts review](../../preorder/2026-12-24/findings/clean-bom.md), [verification of the power findings](../../preorder/2026-12-24/findings/verified-power.md), `audit_pcb.py` for the copper.

### Limits

Minimum and maximum hold the chip's limits, resistor tolerance and 40 K of drift, all in the worst direction.

| Item | Minimum | Nominal | Maximum | Note |
|---|---:|---:|---:|---|
| Input turn-on at the plug (U15) | 4.22 V | 4.34 V | 4.47 V | a source of 4.5 V or more always starts it (F213) |
| Input turn-off | 3.84 V | 3.94 V | 4.08 V | |
| Overvoltage cut-off | 6.09 V | 6.36 V | 6.68 V | above USB's 5.5 V |
| Input current limit (U15, stays off until replugged) | 1.77 A | 2.02 A | 2.24 A | F248, F271 |
| Main 3.3 V (U2), 0 to 85 °C | 3.247 V | 3.307 V | 3.367 V | module 3.0 to 3.6 V |
| Reset trip and release (U16) | 3.02 V trip | 3.08 V trip | 3.19 V release | about 50 mV below the lowest 3.3 V output (F208) |
| Radar 5 V limit (U13) | 236 mA | 293 mA | 356 mA | LD2412 asks for more than 200 mA |
| Radar 3.3 V limit (U14) | 325 mA | 390 mA | 461 mA | LD2410S peaks below 120 mA |

### Loads by operating state

| State | Peak at 5 V | Source allowed |
|---|---:|---|
| Restricted, USB programming | below 0.1 A without radio | any port |
| Setup only | about 0.31 A | 1.5 A with the radar allowance kept |
| Normal, no radar | about 0.52 A | 1.5 A or 3 A |
| Normal, with LD2412 | about 0.61 A, at most 0.87 A at U13's largest limit | 3 A, or a dedicated 5 V / 2 A charger |
| All loads and a restart of the sensor supply together | 1.66 A (pessimistic) | below U15's lowest trip |

Inrush about 7 mA at 0.2 V/ms; 4.7 µF ahead of U15 (USB allows 10 µF). Reverse current: U15 blocks, D6 lets +3V3 discharge into +5V after unplugging.

**Copper.** `audit_pcb.py` supply paths and the layout reviews: at most 39 mV of drop on the USB input at 2.2 A (F309), 27 mV to the CO₂ sensor. Not measurable here: load steps and loop stability of U2 (no oscilloscope, no simulator).

**Firmware controls.** The three switched supplies are off at reset by pull-downs. The 10 ms source watch sheds the loads after a drop. Known weaknesses on the firmware list: F201, F202, F259, F260.

## Strapping pins and power-up states

| Pin | Held by | Level at reset | Required | Result |
|---|---|---|---|---|
| IO8 | R8 10 kΩ to +3V3 | high | high for download mode, free otherwise | right |
| IO9 (BOOT) | R7 10 kΩ to +3V3, SW2 to ground | high, low while pressed | high to start the firmware | right; the case must not hold the button (F292) |
| IO15 (display clock), IO4 (microphone clock), IO5 (microphone data, R25 and R47) | their nets | any | matter only with burned eFuses or SDIO start | right |
| EN | R6 10 kΩ, U16 open drain through R53, SW1 | low until 200 ms after 3.3 V is up; 0.10 to 0.40 V against 0.81 V | rise after the supply | right |
| IO2 (board ID) | R22 4.7 kΩ to ground against about 45 kΩ inside | 0.31 V | below 0.81 V | right, revision 2.0 (F288 for a missing R22) |
| IO3 (radar 5 V) | R15 100 kΩ to ground | low | off | right |
| IO10 (sensor supply) | R21 100 kΩ to ground | low | off | right |
| U16 output, U15 power-good | open drain | low until in range | - | right |

The [circuit reviews](../../preorder/2026-12-24/findings/clean-circuit.md) derived these from Espressif's documents on copies without the schematic's explanatory notes.

## Bill of materials

56 lines, 115 placed parts. Stock from JLCPCB's part pages on 24 December 2026, 56 of 56 lines in stock (`evidence/jlc-stock-2026-12-24.txt`). "Needed" covers two units with JLCPCB's loss allowance and minimum quantity. Lowest reserves: SW1/SW2 210 for 5, U6 191 for 2, R42 1,174 for 20. A number after an alternative is its stock.

Reflow limits: U6 and U7 245 °C, U4 235 to 250 °C, the others higher where their makers state a limit (none for J5); JLCPCB's Standard process runs at 240 ± 5 °C. Temperature: the panel (0 to 50 °C) and the SGP41 (up to 50 °C) are the narrowest. Life cycle: TI's parts are active, U11 is end of life at TDK (PCN-000772), CL21A226MAQNNNE is not recommended for new designs (its successor is CL21A226MAYNNN, C602037).

| Part | LCSC | Places | Stock 24 Dec | Needed for 2 | Class | Moisture level | Alternative |
|---|---|---|---:|---:|---|---|---|
| CL21A226MAQNNNE | C45783 | C1, C2, C5, C35 | 3,927,839 | 12 | basic | 1 or not limited | not needed |
| CL10A106MA8NRNC | C96446 | C3 | 4,243,602 | 20 | basic | 1 or not limited | not needed |
| CL21A475KBQNNNE | C98192 | C4, C9, C26, C44 | 263,761 | 14 | extended | 1 or not limited | C162420 |
| CL05B104KO5NNNC | C1525 | C6, C8, C10, C13, C14, C30, C31, C32, C38 | 42,298,053 | 33 | basic | 1 or not limited | not needed |
| CL05A105KA5NQNC | C52923 | C7, C11, C12, C40, C41 | 11,966,738 | 22 | basic | 1 or not limited | not needed |
| CL10A105KB8NNNC | C15849 | C17, C18, C19, C20, C21, C22, C23, C24, C27, C28 | 12,246,299 | 30 | basic | 1 or not limited | not needed |
| CL21A475KAQNNNE | C1779 | C25 | 1,473,158 | 20 | basic | 1 or not limited | not needed |
| CL05B104KB54PNC | C307331 | C34, C37 | 20,566,726 | 20 | basic | 1 or not limited | not needed |
| CL05B103KB5NNNC | C15195 | C39, C43, C48 | 4,140,797 | 21 | basic | 1 or not limited | not needed |
| C2012X7R1H475KT0A0S | C49296963 | C42, C45, C46, C47 | 3,998 | 8 | extended | 1 or not limited | not needed |
| 19-337/R6GHBHC-A01/2T | C264519 | D1 | 9,162 | 6 | extended | floor life 1 year | none |
| MBR0530T1G | C82046 | D2, D3, D4, D5 | 124,226 | 10 | extended | 1 or not limited | not needed |
| PMEG3020EP,115 | C513108 | D6 | 29,436 | 5 | extended | 1 or not limited | not needed |
| MF-FSMF010X-2 | C210355 | F1 | 15,141 | 6 | extended | 1 or not limited | not needed |
| TYPE-C-31-M-12 | C165948 | J1 | 193,289 | 2 | extended | 1 or not limited | not needed |
| KH-FPC0.5-H2.0SMT-24P-QCHF | C3249999 | J5 | 946 | 2 | extended | not stated | none |
| XAL4020-222MEC | C3151182 | L1 | 8,766 | 2 | extended | 1 or not limited | not needed |
| SWPA4030S470MT | C54731 | L2 | 15,589 | 6 | extended | 1 or not limited | not needed |
| SI1308EDL-T1-GE3 | C469327 | Q1 | 19,478 | 5 | extended | 1 or not limited | not needed |
| 0402WGF5101TCE | C25905 | R1, R2 | 8,544,996 | 20 | basic | 1 or not limited | not needed |
| PTFR0402B470RP9 | C478872 | R3 | 46,061 | 5 | extended | 1 or not limited | C852799 (18) |
| PTFR0402B150RP9 | C2693064 | R4 | 4,215 | 5 | extended | 1 or not limited | C852539 |
| 0402WGF1002TCE | C25744 | R6, R7, R8, R37 | 37,256,989 | 23 | basic | 1 or not limited | not needed |
| 0402WGF3300TCE | C25104 | R9, R51, R52, R53 | 2,043,843 | 20 | basic | 1 or not limited | not needed |
| 0402WGF1000TCE | C25076 | R10, R11, R29, R30, R43, R47 | 7,778,000 | 27 | basic | 1 or not limited | not needed |
| 0402WGF2201TCE | C25879 | R12, R13 | 4,797,698 | 20 | basic | 1 or not limited | not needed |
| 0402WGF470KTCE | C25121 | R14 | 150,278 | 20 | extended | 1 or not limited | C137962 |
| 0402WGF1003TCE | C25741 | R15, R20, R21, R25, R26, R27 | 14,808,205 | 24 | basic | 1 or not limited | not needed |
| RC0603FR-071ML | C105578 | R18 | 2,998,473 | 20 | extended | 1 or not limited | not needed |
| CRCW08052R20FKEAHP | C2078808 | R19 | 12,586 | 6 | extended | 1 or not limited | not needed |
| 0402WGF4701TCE | C25900 | R22 | 13,581,239 | 20 | basic | 1 or not limited | not needed |
| 0402WGF3303TCE | C25778 | R28, R32 | 501,706 | 20 | extended | 1 or not limited | C138006 |
| 0402WGF1004TCE | C26083 | R33 | 3,584,939 | 20 | basic | 1 or not limited | not needed |
| RT0402BRD07196KL | C852585 | R34, R44 | 13,618 | 20 | extended | 1 or not limited | not needed |
| RT0402BRD07150KL | C852538 | R35 | 58,387 | 20 | extended | 1 or not limited | not needed |
| 0402WGF4302TCE | C8329 | R36 | 622,982 | 20 | extended | 1 or not limited | C185415 |
| RT0402BRD0726K1L | C728557 | R38 | 6,016 | 20 | extended | 1 or not limited | not needed |
| RT0402BRD0710KL | C190095 | R39 | 1,643,161 | 20 | extended | 1 or not limited | not needed |
| 0402WGF4702TCE | C25792 | R40 | 3,746,204 | 20 | basic | 1 or not limited | not needed |
| 0402WGF3302TCE | C25779 | R41 | 1,533,016 | 20 | basic | 1 or not limited | not needed |
| 0402WGF1651TCE | C25869 | R42 | 1,174 | 20 | extended | 1 or not limited | C185453 |
| CRCW08051R00FKEAHP | C313850 | R45, R46 | 4,708 | 6 | extended | 1 or not limited | not needed |
| SKRTLBE010 | C127481 | SW1, SW2 | 210 | 5 | extended | not stated | none |
| TPD2E2U06QDCKRQ1 | C915089 | U1 | 1,791 | 5 | extended | 1 or not limited | not needed |
| TPS62932DRLR | C3032935 | U2 | 10,451 | 2 | extended | 1 or not limited | not needed |
| SGM2210-3.3XN5G/TR | C5151474 | U3 | 5,264 | 2 | extended | 1 or not limited | not needed |
| ESP32-C6-WROOM-1-N8 | C5366877 | U4 | 2,887 | 2 | extended | 3 | none (8 MB needed) |
| SHT45-AD1B-R2 | C5221601 | U5 | 3,574 | 2 | extended | 1 or not limited | not needed |
| SCD41-D-R1 | C3659362 | U6 | 191 | 2 | extended | 1 (Sensirion v1.7), 3 in JLCPCB's record | C3659294 (other reel) |
| SGP41-D-R4 | C3659325 | U7 | 1,326 | 2 | extended | 1 or not limited | not needed |
| BMP581 | C5362283 | U8 | 15,474 | 2 | extended | 1 or not limited | none |
| ICS-43434 | C5656610 | U11 | 3,593 | 2 | extended | 1 or not limited | none, end of life at TDK |
| VEML6031X00 | C3678616 | U12 | 3,116 | 2 | extended | 2a (Vishay), 3 in the record | none (VEML60311X00 has another address) |
| TPS25200DRVR | C128401 | U13, U14 | 9,981 | 5 | extended | 2 (TI) | C2653855 |
| TPS259474LRPWR | C2864845 | U15 | 6,707 | 2 | extended | 2 (TI) | none (the A variant restarts by itself) |
| TLV803EA30DBZR | C5218924 | U16 | 11,349 | 5 | extended | 1 or not limited | not needed |

## Independent analyses (kicad-happy)

Version 3.0.2. All 356 findings are settled one by one in [`TRIAGE.md`](../../preorder/2026-12-24/analysis/TRIAGE.md).

| Analyser | Findings | Result |
|---|---:|---|
| analyze_schematic | 65 | real at C: the converter's divider takes 5 mA all the time (wanted, it takes up D6's leakage) |
| analyze_pcb | 119 | open: fiducials on the rails, parts near the edge; both settled by JLCPCB's production file |
| cross_analysis | 4 | false alarms |
| analyze_emc | 73 | real at C: microphone clock and I²C without ground near by (F209, F210); its score of 20.5 of 100 comes mostly from rules for boards with planes |
| analyze_thermal | 4 | false alarms; heat to the sensors cannot be shown without the closed unit (F241) |
| analyze_gerbers | 0 | no finding, on the start files and on those of the closing run |
| cross_verify, fab_release_gate | 32 and 3 | 9 pass, 3 warnings, 0 fail; in the closing run 9 pass, 1 warning (vias in test pads, wanted), 0 fail, 2 not fed (heat, EMC) |
| what_if | - | resistor tolerances; ten resistors are not known to the tool and were calculated by hand |
| lifecycle_audit | 56 | no information, LCSC gives no life-cycle state |

In total 283 false alarms or plain statements, 11 real points and 62 open ones, none of priority A or B. Not run: SPICE (no simulator installed) and gerbv.
