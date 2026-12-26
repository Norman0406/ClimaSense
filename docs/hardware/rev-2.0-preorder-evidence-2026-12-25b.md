# Revision 2.0 evidence for the pre-order check of 25 December 2026 (second run)

Report: [`rev-2.0-preorder-check-2026-12-25b.md`](rev-2.0-preorder-check-2026-12-25b.md). All paths below are in the run folder [`preorder/2026-12-25b/`](../../preorder/2026-12-25b/) unless they say otherwise. `F..` are the causes of [`findings/FINDINGS.md`](../../preorder/2026-12-25b/findings/FINDINGS.md), numbered from F401 so that they cannot be mixed up with those of 23 and 24 December. Raw exports, private copies and downloaded documents stay on the PC; git can rebuild the exports from the commits named here.

The first run of that day (`preorder/2026-12-25/`) was stopped for the notch under the antenna and has no verdict. Nothing was taken from it but its open points, which were judged again.

## Inputs and reproduction

The board changed five times while the check ran, each time with Norman's word. Every review is tied to the state it saw, and what it could not have seen was reviewed again.

| Commit | What changed on the board | Exports | Reviews made on it |
|---|---|---|---|
| `1e0932d` | start commit, pushed at 17:20 | `candidate/`, `repro/`, `clean/` | the seven first blind reviews |
| `b02c8c9` | 3.3 V rail raised to 3.35 V (R3, R4) | `candidate-2/`, `clean-2/` | clean coverage of circuit, footprints and parts list, claim batches 02 to 13 and 15 to 17 |
| `9a246d0` | second ground via at the USB input's capacitors | `candidate-3/`, `clean-3/` | layout review, claim batches 01 and 14, red team 1, layout test 2 |
| `f9a6a2f` (tools until `aa674ed`) | test pad TP1 away from the USB socket's legs | `candidate-4/`, `clean-4/` | red team 2, layout test 3, second look, verifiers |
| `6eee0c5` (board `f6170da`) | the four corrections of the last round | `candidate-5/`, `clean-5/` | red team 3, final blind reviews, both whole-board loss reviews |
| `51b6e13`, then `c9c1360` and `11b70ff` (pages and order texts only, board and order files as `6eee0c5`) | nothing on the board; the two remarks, the message, bring-up and case pages | `clean-6/`, `clean-7/` | on `51b6e13` the texts' fresh reader and the check of the late findings; on `11b70ff` the prosecutor; on `237d18b` (three sentences) the last disposition check; `9f1b0a7` holds two sentences that this check proposed itself |

Between two states the files were compared by script (`evidence/candidate-*/against-*.txt`); only what the table names had changed. That is the proof for carrying a review over.

| Step | Result | Record |
|---|---|---|
| Tools | KiCad 10.0.8, kicad-happy 3.0.2 | `STATE.md` |
| Schematic | ERC 0; netlist equals the intended one, 155 parts, 73 nets | `evidence/candidate-5/` |
| Board | The committed board keeps the hand-checked routes; `gen_pcb.py --keep` reproduces it with 0 differences | `evidence/candidate-5/` |
| Full route from scratch | Nothing open, every check passes. It repeats itself (0 differences between two runs) and differs from the kept board in 101 items of copper; it is not the board to be ordered | `evidence/repro-5/` |
| Checks | `check_schematic`, `check_pcb`, `audit_pcb`, `gen_fab`, `check_fab`, `check_order_remarks`: all exit 0, also in the closing run in a fresh copy (`evidence/closing-1/summary.txt`, 21 steps). After the last text changes `hardware/` and `firmware/` are the same git trees as at `6eee0c5`; schematic, board, order files and remarks were checked again, and the files in `order/` equal the ones the last reviewers had but for the plot's date (`evidence/closing-2/`) | `evidence/candidate-5/` |
| JLCPCB's drawings | 58 records fetched on 25 December through the browser: the 57 of the earlier parts list equal the stored ones, C25132 (R53, new) has the same package drawing as the other 0402 resistors | `evidence/jlc-fresh-compare.txt` |
| Analysers, release gate | On the first candidate 327 findings, each settled (`analysis/TRIAGE.md`). On the closing run's files nothing new; release gate "warn" for the known vias in pads | `analysis/` |

## Review quality

### Roles

M1 is Claude Opus 5.6, M2 Claude Opus 5.5, M3 Claude Sonnet 5.6. Every role ran as a fresh session; the lead is Claude Opus 5.6.

| Role | Model, effort | Report |
|---|---|---|
| Two isolation probes | M1, M2, max | `STATE.md` |
| Analysers and triage | M1, high | `analysis/TRIAGE.md`, `CORNERS.md` |
| Planters of the test faults, three | M2, high | `calibration/KEY.md`, `KEY-2.md`, `KEY-3.md` |
| Blind circuit, footprints 1 | M2, max | `findings/blind-circuit.md`, `blind-footprints-1.md` |
| Blind footprints 2 | M1, max | `findings/blind-footprints-2.md` |
| Blind assembly, layout | M1, M2, high | `findings/blind-assembly.md`, `blind-layout.md` |
| Blind parts list | M2, xhigh | `findings/blind-bom.md` |
| Pre-mortem | M1, xhigh | `findings/blind-pre-mortem.md` |
| Clean coverage | circuit M2 max, footprints M1 max, layout M1 high, parts list M2 xhigh | `findings/clean-*.md`, `final-layout.md` |
| Claim extractor | M3, high | `findings/claims.md` |
| Claim verifiers, 17 batches | M2, high | `findings/claims-verified-*.md` |
| Finding verifiers, eight batches | a model that did not raise the finding, high | `findings/verified-*.md` |
| Second look at every cause | M1, high | `findings/second-look.md` |
| Disposition review | M2, high | `findings/disposition-1.md` |
| Red teams 1, 2, 3 | M1, M2, M1, high | `findings/redteam-*.md` |
| Final blind reviews of the last board | circuit M2 max, footprints M1 max, assembly M1 high, layout M2 high, parts list M2 xhigh | `findings/final-*-c5.md` |
| Whole-board loss reviews | operation M1 max, assembly M2 max | `findings/loss-*.md`, compared in `analysis/LOSS-COMPARISON.md` |
| Fresh reader of the last order texts | M2, high | `findings/text-reader.md` |
| Check of the late findings and their dispositions | M2, high | `findings/late-check.md` |
| Prosecutor | M2, max | `findings/prosecutor.md` |
| Check of the last findings and their dispositions | M2, high | `findings/last-check.md` |

Reports were locked by hash when they arrived (`findings/LOCKED.md`); `evidence/scripts/verify_locks.py` finds all of them unchanged.

### Private tests and clean coverage

| Area | Planted fault | Found |
|---|---|---|
| circuit | R4 in the converter's divider 100 Ω instead of 150 Ω, so 4.56 V | yes |
| footprints 1 | U16 ordered in the variant with the other pin order | yes |
| footprints 2 | D6 turned by 180° in the placement file | yes |
| assembly | an open via in U6's ground pad | yes |
| parts list | ten 50 V capacitors ordered as a 10 V part | yes |
| layout, first test | the converter's 5 V feed too narrow | test ruled invalid: the key claimed a heating that three calculations do not find |
| layout, second test | ground copper under the humidity sensor | **missed twice:** both reviewers saw it and called it minor |
| layout, third test | the CO₂ sensor's two supply pins joined only by a long way round | yes, with the right priority |

**The layout area passed only at the third test,** and that test was an exception to the skill's rule, made with Norman's word ("Go with option 1"). Fixed before anything was planted: one new fault, one new reviewer, the same written rating rule for both, no repeat. Details and the wording of all three keys: [`findings/CALIBRATION.md`](../../preorder/2026-12-25b/findings/CALIBRATION.md).

What followed from the misses: one rating rule for everybody (a maker's binding requirement that is broken is an A), and a second look at every cause of this run with that rule. The second look found nine such sentences nobody had weighed. Four of them led to the corrections of the last round. None of the planted faults is in the candidate.

### Challenges after the reviews

| Role | Result | What followed |
|---|---|---|
| Red team 1 (M1), 3.35 V rail and second ground via | No A, no B, four C; keep both | F495, F496 noted |
| Red team 2 (M2), test pad TP1 | No A, no B, three C; keep it | F515, F516 closed |
| Second look at all causes with one rating rule (M1) | Nine sentences of a maker or of JLCPCB that the board or the order broke by the letter | Checked by a third reviewer. Four board corrections, three points in the order text, one for the case, one decided by Norman |
| Disposition review (M2), F401 to F518, 49 text corrections, the planned board | No hold, every disposition agreed | Its six objections to the order text are taken over |
| Red team 3 (M1), the four corrections of the last round | No A; three B and four C, all but one on the order's words; keep all four | F519 to F522 |
| Five final blind reviews of the last board | No wrong pin, land, polarity or rotation, no change of the board. Three findings called A: F464 (twice), F517 and F401, all known | F519 to F534; texts reworded |
| Both whole-board loss reviews, locked before they were compared | No hazard in supervised use, nothing that needs a new board. The operation review calls F464, F517 and F449 A by the letter, "small or no effect" | [`LOSS-COMPARISON.md`](../../preorder/2026-12-25b/analysis/LOSS-COMPARISON.md) |
| Fresh reader of the order texts (M2), blind | No A, six B, eight C; no number wrong | F538 to F546: texts reworded in `11b70ff`; one point rejected with a measurement (F545), one closed with a page the reader did not have (F542) |
| Check of the late findings F519 to F535 and of the older causes rated again (M2) | No hold, every disposition agreed; the fuse's part of F533 rejected | Its objections led to six changes of the owner's pages (`11b70ff`), to F536 and F537 and to [`FINAL-COVERAGE.md`](../../preorder/2026-12-25b/analysis/FINAL-COVERAGE.md) |
| Prosecutor (M2), the case against ordering | No A, one B, six C, four doubts. "No, not for the board." Rebuilt all 117 placements and the Gerbers, followed nine parts from the maker's sheet to the copper: all agree with the order files | F547 to F552: one proposed test load taken out, one cold check added, a margin in the report put right |
| Check of the last findings F538 to F552 and of the draft report (M2) | No hold, every disposition agreed in substance, F545 rejected with its own measurement | One more touch in cold row S3, a breach of the buttons' time goes to Norman (`9f1b0a7`), five statements of the report corrected |

**Where reviewers rated differently.** F517 (the input switch's limit lies above weak chargers) is an A by the letter for the second look, the final circuit review and the loss review; the verifier and the disposition review call it a B, because TI says that this section is not part of its specification. All agree that nothing goes wrong in normal use. Norman decided it on 25 December: no fixed charger, the firmware adapts.

### Deviations and mistakes

- **Rule broken, client strings:** the planter and the first downloads of the clean parts-list reviewer sent a browser's user agent, against the project's rule. The documents are public; nothing was logged in to or bypassed. No finding rests on those files alone.
- **Foreign processes stopped:** three reviewers ended Python processes by name or size that were not theirs (18:06, 18:10 and 18:17). Hit were runs of three other reviewers; each came back without a result, was noticed and was run again. No result rests on a cut-off run. Every later brief forbids it.
- **Repository contact:** the blind parts-list reviewer ran `git status` once by mistake and saw the branch name only.
- **Two rating rules:** the planter's brief called a broken requirement of a maker serious, the reviewers' brief did not say so. That is the lead's mistake and one reason for the two missed layout tests. Since then one text for everybody stands in the skill, and a second look at minor findings is part of it.
- **`fetch_jlc.py` started by mistake** with a wrong option: one refused request, no file changed.
- **A picture shown to Norman lacked the pads of the pressure sensor.** The drawing script left out pads that share one mask opening; the board, copper and paste files have all ten. Corrected.
- **Hints, removed in time:** the red team's list of changed instructions had reasons and finding numbers of this project in it and was cleaned before the start.
- **Not run:** ngspice, gerbv (not installed, nothing may be installed) and the case program (`uv`, `build123d` missing).
- **Not measurable without parts or an oscilloscope:** loop stability, load steps, radio range, sound quality, heat in the closed case.
- **One round more than the skill allows,** text only, with Norman's word ("yes, do the extra text round"). The last blind reviews had read the earlier wording; a fresh reader read the new one against the same board.
- **Tables read as text:** four readings in the reports came from rows that slipped when a PDF was read as text (L1, U3, U15, IO2). The lead looked at the makers' pages; none of the four carries a finding. The register warns of it now.
- **One reviewer for the late findings:** they are few and mostly about words, so the same M2 reviewer tried to disprove them and judged their dispositions.
- **Repository contact, late:** the final circuit reviewer ran one `git status` inside its own folder and saw file names only.

## Decision audit

249 statements were taken from the project's decisions, pages and firmware ([`claims.md`](../../preorder/2026-12-25b/findings/claims.md)), 204 of them critical. 17 batches answered neutral questions about them from makers' documents and the files, without seeing the project's own answer. The lead then compared both ([`AUDIT.md`](../../preorder/2026-12-25b/findings/AUDIT.md), one row per claim with its second method). C418 has no question: the firmware it describes is not written.

| Result | Critical | Other |
|---|---:|---:|
| Confirmed | 128 | 27 |
| Confirmed with a gap, a limit or an open condition | 65 | 12 |
| Confirmed, a test on the board open | 1 | 0 |
| Refined | 6 | 2 |
| Refuted in part | 1 | 1 |
| Refuted | 0 | 1 |
| Unproven | 3 | 0 |
| Cannot be shown without parts | 0 | 2 |

**Refuted.** None concerns a part, a land or a net of the board.

| Claim | What is wrong | Disposition |
|---|---|---|
| C151: no direct light reaches the pressure sensor | Two slots of the grille lie right above it; Bosch: "shall not" | Hood in the case model before the first print (F512) |
| C145, in part: every plug fits the case's opening | A plug of the largest size touches the lower edge | Opening 0.6 mm lower (F510) |
| C301, in part: only the owner can widen the supply setting | It can be changed over MQTT or the open setup network | On the firmware branch only the portal can (F408) |

**Critical claims that stay unproven.** None can be settled before parts exist.

| Claim | What is missing | Bound and disposition |
|---|---|---|
| C027: D6's leakage cannot lift the 3.3 V rail over the module's limit | No maker's figure for the leakage when hot | [Margins](../research/rev-2.0-recovery.md#how-far-a-warm-restart-is-from-the-limit--25-december-2026); accepted by Norman for supervised tests. Cold row P4b |
| C095: the display supply stays inside its limits with an open D2 | The controller's behaviour is not published | An assembly fault, found by row P6c before the panel is connected (F443) |
| C423: loss of the antenna in the case | 3 to 10 dB by estimate | Comparison on the first unit (F418) |

**Claims touched by the last corrections** were judged again on the final files: reset line C030 to C032 (750 Ω: EN at 0.26 V, at most 0.52 V, 4.6 mA, 7 to 11 µs later), C417 (C50's lands inside Fenghua's ranges), C422 (corners drawn round), C420 (notch; JLCPCB's answer open), C171, C179 and C182 (handling limits, reflow and length of the order texts). All hold; the proof per claim is at the end of [`AUDIT.md`](../../preorder/2026-12-25b/findings/AUDIT.md).

## Checklist status

Candidate `6eee0c5`, the last board of this check. Status: **V** verified, **F** finding, **N** not applicable, **G** gap. Class: M measured, R read, C calculated, X cannot be shown without parts.
Pointers: `ev/` = `evidence/`, `fi/` = `findings/`, `an/` = `analysis/`. IDs F4xx and F5xx: `fi/FINDINGS.md`.
The measured part was done on `1e0932d` before any blind report was read (`ev/lead/`), then repeated on `f9a6a2f` (`ev/lead-4/`) and on the last board (`ev/lead-5/`). Since the last finished run (`5cc073e`) the board changed in R22, R42, R3, R4, R53, C43, C49, C50, TP1, TP34 to TP38, the notch, the corners of the slots, the vias beside SW1 and SW2, pad names and the copper that follows.

### 0. Repeatability

| Item | Status | Evidence |
|---|---|---|
| Generators reproduce footprints, board, order files | V, M | `ev/phase1-5-summary.txt`, `ev/candidate-5/compare_*.log`: `--keep` gives the committed board with 0 differences; BOM and placement equal, Gerbers equal by geometry |
| Order files from the final board | V, M | `ev/candidate-5/check_fab.log`: 58 lines, 117 parts, 403 openings for 403 pads, 283 round plated holes and 4 slots, 11 files in the archive |
| Exclusions and waivers | V, M | `climasense.kicad_pro`: no DRC exclusion; five tests set to ignore, as on 24 December; `climasense.kicad_dru` unchanged since then |
| Schematic, board, firmware, documents agree | V, M | `ev/candidate-5/check_schematic.log`, `expected_netlist.log`: 155 parts, 73 nets, equal to the intended netlist |
| JLCPCB's limits | V, R | read on 24 December; a reviewer read the opening process standard today (F508) |

### 1. Circuit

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

### 2. Parts and BOM

| Item | Status | Evidence |
|---|---|---|
| Number behind each line matches value, rating, package | V, M + R; F441 | `ev/jlc-fresh-compare.txt`, `fi/blind-bom.md`, `fi/clean-bom.md` |
| Stock for two units and spares, tier, lifecycle, alternative | V, M; F424, F474 | `ev/jlc-stock-2026-12-25d.txt`: all 58 lines of the present parts list, 21:00. Lowest U6 186, SW1 and SW2 192, J5 946, R42 1,054. Read again before the order |
| Newest documents | V, R | `../2026-12-25/datasheets/sources-recheck.md`, `sources-capacitors.md` |
| Temperature range | V, R; F486 | panel 0 to 50 C and SCD41 narrowest; with the LD2412 only after the heat test |
| Reflow and moisture limits | V, R; F411, F422 | `fi/blind-assembly.md`, `fi/claims-verified-15.md`, `fi/verified-mixed.md` |
| Order settings | V, R; F508, F509 (corrected) | `ev/closing-2/check_order_remarks.log` (final wording): 199 of 200 and 498 of 500 characters; both remarks and the message stand in `ordering.md` |

### 3. Footprints and pinouts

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

### 4. Soldering and assembly

| Item | Status | Evidence |
|---|---|---|
| Tombstoning, skew, copper balance | V, M | `ev/candidate-5/audit_pcb.log` "Pad balance", `fi/blind-assembly.md` |
| Vias at pads | V, M; F468, F502 | none in a land of a part; `ev/lead-5/vias.txt`; none under SW1 and SW2 any more (F518). TP36 has its own via in the pad, like 16 other test pads, nothing is soldered there by the assembler |
| Mask dams | V, M | no dam under 0.12 mm except between J1 pads of one net; smallest gap to foreign copper outside U8's common opening 0.10 mm; 0.13 mm at C44 and at C50's new lands |
| Cleaning, solvents, conditioning, air | V, R; F415, F509 | both remarks and the message in `ordering.md`; the assembly remark names U6 and the microphone |
| Finish | V, R | ENIG |
| Heavy or tall parts, support while printing | V, R; F478 | one side only |
| Test pads on the back | V, M; F419 rejected, F493 | 37 pads of 1.0 mm, bare, at least 1.26 mm between edges |

### 5. Mechanical

| Item | Status | Evidence |
|---|---|---|
| Ceramics: size, direction, distance to the tabs | V, M; F415, F477 | none larger than 0805; `ev/lead-5/tabs.txt`, the same as before the last changes |
| Notch | V, M; F464, F465 | outline 0 to 6.3 mm and 7.0 to 27.0 mm, inner radius 1.0 mm; the inner corners of the slots and of the cut round U5 R 0.75 mm; nearest copper 0.70 mm behind it; H1, H2 at 3.5 mm from both edges with 1.9 mm of board around them |
| Board against J1's pegs, J5, screws | V, M + R; F413, F427, F430 | both footprint reports |
| Edge clearance by process | V, M; F479 | pours 1.00 mm at the long edges, tracks 0.70 mm; routed tabs, no V-cut |
| Heights against frame, bracket, case | V, M; F513 | `fi/claims-verified-13.md` |

### 6. Layout, electrical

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

### 7. Consistency

| Item | Status | Evidence |
|---|---|---|
| Widths, entries, corners, rows | V, M; F420, F442 | `ev/candidate-5/audit_pcb.log` |
| Silkscreen | V, M; F419, F431, F493 | same |
| Teardrops | N | none used, none asked for |

### 8. Order files

| Item | Status | Evidence |
|---|---|---|
| `gen_fab.py`, `check_fab.py` | V, M | logs in `ev/candidate-5/`, exit 0 |
| Independent reading of Gerbers and drills | V, M | `an/gerbers.txt`; both footprint reviewers and the layout reviewers; again in the closing run |
| Settings and remarks against the files | V, R + M; F432, F508, F509 | `check_order_remarks.py` compares lengths and tab stretches; `fi/disposition-1.md` read the text; `fi/final-assembly-c5.md` |
| Notes for JLCPCB | N | no PDF goes with the order (Norman, 25 December) |

### 9. Firmware fit

| Item | Status | Evidence |
|---|---|---|
| Revision, pin map, reset levels | V, R + M; F429 | `fi/blind-circuit.md`, `fi/claims-verified-05.md` |
| State table, source changes, recovery | **F** firmware, R; F401, F446, F473, F503 | `fi/claims-verified-16.md`, `fi/verified-firmware.md`, `fi/verified-mixed.md` |
| Concurrent loads, interlocks | V, R; F407, F408, F435, F459, F494, F505, F506 | same |
| Data shown without a flag | **F** firmware, R; F460, F461, F483 | same |
| Update, rollback | V, R; F409, F455, F463, F504 | same; not built or run in this check: **G** |

The firmware is a separate piece of work (branch `firmware-2.0-prep`, not run). None of these points changes the board.

### 10. Leadless joints

V, M + C. U2, U4 to U8, U11, U13 to U15: `fi/blind-footprints-2.md`, `ev/lead-5/mfg.txt`, `paste_at_holes.txt`; F413, F414, F498. Actual joints: X, X-ray on receipt and the cold readings.

### 11. Case

V, M by the reviewer's own geometry (`fi/claims-verified-13.md`). No case fault needs a board change. The case program cannot run here: **G**; older rows of `LOW_PARTS` are not in line (`ev/lead-5/case.txt`, F242 of 24 December). Before the first print: USB opening F510, relief at RESET F511, grille above U8 F512 (T31), radar front F416 and F492; material and airing F514.

### 12. The project's own statements (phase 5)

249 statements answered by reviewers who did not see the project's reasons: `fi/AUDIT.md`. 155 confirmed, 77 confirmed with a gap, 8 refined, 1 confirmed with a test open, 2 cannot be shown without parts, 3 unproven (C027, C095, C423), 2 refuted in part (C145 case, C301 firmware), 1 refuted (C151 case, known). None changes the board.

## Footprints, one row per part type

Terminals, view, lands, mask and paste were read from the makers' documents by two blind reviewers ([footprints 1](../../preorder/2026-12-25b/findings/blind-footprints-1.md) section 4, [footprints 2](../../preorder/2026-12-25b/findings/blind-footprints-2.md) sections 5 to 7), the circuit reviewer (pins) and a [clean review](../../preorder/2026-12-25b/findings/clean-footprints.md) (section 4) of the small packages and of the parts the test faults had touched. "Clean" below means that last one. Placement against JLCPCB's own drawings: `check_fab.py` and a second reconstruction without its code (`evidence/lead-4/place.txt`), 117 parts, no pad on a wrong number.

| Part | LCSC, maker number | Maker's document | Pins, view | Lands, mask, paste | JLCPCB's drawing | Limits, findings | Verdict |
|---|---|---|---|---|---|---|---|
| U1 | C915089 TPD2E2U06QDCKRQ1 | TI SLLSEJ9E, DCK0003A | right, top view, clean | equal; mask 0.05, 0 at pin 3 | rows 1.90 instead of 2.20 mm, part centred | direction in the placement preview | right |
| U2 | C3032935 TPS62932DRLR | TI SLUSEA4D, DRL0008A | right, top view, clean | equal; mask 0.025 | on our pads | F423, F470 | right |
| U3 | C5151474 SGM2210-3.3XN5G/TR | SGMICRO rev. A.1 and B.2 | right, top view, clean | equal; no via in the ground land | on our pads | F434 rejected | right |
| U4 | C5366877 ESP32-C6-WROOM-1-N8 | Espressif v1.4, Figs. 3-1, 11-1 | right, all pins against `pins.h` | equal; twelve covered vias between the ground fields | on our pads | F418, F462, F464, F468 | right |
| U5 | C5221601 SHT45-AD1B-R2 | Sensirion SHT4x v7.3, Figs. 15, 17, 18 | right, transparent top view | equal; no copper below | extra centre pad, left out on purpose (F432) | F438 | right |
| U6 | C3659362 SCD41-D-R1 | Sensirion SCD4x v1.7, Figs. 3, 4 | right, top view | equal; pads 10 and 11 differ on purpose | on our pads | 245 °C (F411), air (F509), stock 186 (F424) | right |
| U7 | C3659325 SGP41-D-R4 | Sensirion SGP41 v1.0, Figs. 17, 18 | right, transparent top view | lands equal; paste volume as Sensirion's | on our pads | F498, F499 | right |
| U8 | C5362283 BMP581 | Bosch DS004-13, Figs. 23, 30, 32 | right, Bosch draws the bottom view | equal; common mask opening 2.30 mm | on our pads | F425, light F512 | right, joints shown only by X-ray |
| U11 | C5656610 ICS-43434 | TDK DS-000069 v1.2, Figs. 13 to 15 | right, not mirrored | lands equal, hole 0.50 mm unplated; paste ring in four parts | on our pads | F426, F487, end of production | right, joints shown only by X-ray |
| U12 | C3678616 VEML6031X00 | Vishay 80007 rev. 1.4, p. 12 | right, top view | equal | on our pads | moisture level 2a (F422) | right |
| U13, U14 | C128401 TPS25200DRVR | TI SLVSCJ0F, DRV0006A | right, top view, clean | lands equal | on our pads | F447, F469 | right |
| U15 | C2864845 TPS259474LRPWR | TI SLVSFC9C, RPW0010A | right, top view | equal; mask 0.025; power pins two openings as TI | on our pads | F402, F414, F446, F452 | right |
| U16 | C5218924 TLV803EA30DBZR | TI SLVSES2J, DBZ0003A | right, top view, clean | equal | on our pads | F405 | right |
| Q1 | C469327 SI1308EDL-T1-GE3 | Vishay 63399, AN826 | right, clean | equal | on our pads | | right |
| D1 | C264519 19-337/R6GHBHC-A01/2T | Everlight, several revisions | right; two revisions number the same terminals differently (F467) | equal | on our pads | F437 | right |
| D2 to D5 | C82046 MBR0530T1G | onsemi, p. 4 | pad 1 cathode, clean | equal | on our pads | F443 | right |
| D6 | C513108 PMEG3020EP,115 | Nexperia, Figs. 14, 15 | cathode to +5V, placement 90°, clean | equal to the reflow land | lands 0.24 mm nearer to each other, same middle | F441, F466, F500 | right |
| F1 | C210355 MF-FSMF010X-2 | Bourns rev. K, p. 2 | no polarity | equal | on our pads | F444 | right |
| L1, L2 | C3151182 XAL4020-222MEC, C54731 SWPA4030S470MT | Coilcraft Doc 806; Sunlord, p. 2 | no polarity that matters | equal | on our pads | | right |
| SW1, SW2 | C127481 SKRTLBE010 | Alps drawing | right, contacts 1 and 3 on ground | equal, no copper in the reserved area (F501 rejected) | on our pads | stock 192 (F424), case F511 | right |
| J1 | C165948 TYPE-C-31-M-12 | HRO drawing rev. A | right, component side, clean | equal; rings 0.20 mm; shell legs with paste on the component side | contact lands 0.198 mm beside JLCPCB's in one direction, both pegs within 0.010 mm | F412, F413, case F510 | right, legs to be looked at |
| J5 | C3249999 KH-FPC0.5-H2.0SMT-24P-QCHF | Kinghelm rev. L | right, all 24 lines as the panel's table | equal | on our pads | F427, F428 | right |
| J6 | not fitted, LD2412 or LD2410S | Hi-Link V1.01 and V1.2 | right for both modules, antennas up | holes 1.1 mm | not placed | F410, F447, F491, F492 | right |
| R3, R4 (new) | C852748, C852502 Yageo RT0402 0.1 % | Yageo RT sheet, Mounting V.10 Table 1 | - | 0.50 × 0.60 mm at ±0.50, equal | on our pads | F423, F496 | right |
| C50 (new) | C1523 0402B102K500NT | Fenghua, PDF p. 28 | - | 0.45 × 0.55 mm at ±0.475, gap 0.50: inside all three ranges of the maker | on our pads | F403, F442 | right |
| R53 (new value) | C25132 UNI-ROYAL 0402WGF7500TCE | as the other resistors of the series | - | lands of the 0402 resistors, unchanged | on our pads | F471 | right |
| Other resistors and capacitors | see the parts list | UNI-ROYAL, Yageo, Vishay, Samsung, TDK | - | inside every maker's range (F442) | on our pads | F474, F477 | right |

## Power budget and current paths

Calculated from maker data and the netlist, nothing measured: no board exists. Sources: [circuit review](../../preorder/2026-12-25b/findings/blind-circuit.md) section 2, [clean circuit review](../../preorder/2026-12-25b/findings/clean-circuit.md) sections 3 and 5, [parts review](../../preorder/2026-12-25b/findings/clean-bom.md) section 3, [tolerance corners](../../preorder/2026-12-25b/analysis/CORNERS.md), [numbers of the raised rail](../research/rev-2.0-recovery.md#higher-33-v-rail--25-december-2026), `audit_pcb.py` for the copper. `CORNERS.md` was written for the resistors before the rail was raised; its two rows on U2's output are replaced by the row below.

### Limits

Minimum and maximum hold the chip's limits, resistor tolerance and 40 K of drift, all in the worst direction.

| Item | Minimum | Nominal | Maximum | Note |
|---|---:|---:|---:|---|
| Input turn-on at the plug (U15) | 4.22 V | 4.34 V | 4.47 V | a source of 4.5 V or more always starts it (F475) |
| Input turn-off | 3.84 V | 3.94 V | 4.08 V | |
| Overvoltage cut-off | 6.13 V | 6.36 V | 6.64 V | above USB's 5.5 V |
| Input current limit (U15, stays off until replugged) | 1.78 A | 2.03 A | 2.23 A | about 2.7 A for less than 0.6 ms (F403) |
| Current reading at IO2 | 0.27 V/A | 0.30 V/A | 0.33 V/A | an indication, not a meter |
| Main 3.3 V (U2), 0 to 85 °C | 3.298 V | 3.353 V | 3.409 V | module 3.0 to 3.6 V |
| Reset trip and release (U16) | 3.02 V trip | 3.08 V trip | 3.19 V release | 156 mV from the highest trip level to the lowest 3.3 V output, 99 mV after load steps (F405) |
| Radar 5 V limit (U13) | 237 mA | 293 mA | 354 mA | LD2412: 191.7 mA measured by its maker (F448) |
| Radar 3.3 V limit (U14) | 326 mA | 390 mA | 459 mA | |

### Loads by operating state

| State | Peak at 5 V | Source allowed |
|---|---:|---|
| Restricted, USB programming | below 0.1 A without radio | any port |
| Setup only | about 0.32 A | 1.5 A with the radar allowance kept |
| Normal, no radar | about 0.53 A | 1.5 A or 3 A |
| Normal, with LD2412 | about 0.73 A | 3 A, or a dedicated 5 V / 2 A charger |

Inrush about 7 mA at 0.2 V/ms. Two series pairs of 4.7 µF stand ahead of U15. Reverse current: U15 blocks, D6 lets the 3.3 V rail discharge into 5 V after unplugging.

**Copper.** `audit_pcb.py` supply paths and the layout reviews. Connector to breaker 10 mΩ from the nearer pad and 39 mΩ from the farther one, breaker to converter 21 mΩ, converter to the module 39 mΩ. At the normal 0.6 A the narrowest 5 V tracks warm by less than 4 K (F507). Not measurable here: load steps and loop stability of U2 (no oscilloscope, no simulator).

**Firmware controls.** The switched supplies are off at reset by pull-downs. The 10 ms source watch sheds the loads after a drop. Known weaknesses: F401, F446, F455, F473, F503.

## Strapping pins and power-up states

| Pin | Held by | Level at reset | Required | Result |
|---|---|---|---|---|
| IO8 | R8 10 kΩ to +3V3 | high | high for download mode, free otherwise | right |
| IO9 (BOOT) | R7 10 kΩ to +3V3, SW2 to ground, test pad BOOT | high, low while pressed | high to start the firmware | right; the case must not hold the button (F511) |
| IO15 (display clock), IO4 (microphone clock), IO5 (microphone data, R25 and R47) | their nets | any | matter only with burned eFuses or SDIO start | right |
| EN | R6 10 kΩ, U16 open drain through R53, SW1 | low until 130 to 270 ms after 3.3 V is up; 0.52 V at most against 0.81 V | rise after the supply | right |
| IO2 (board revision, later the input current) | R22 4.7 kΩ to R42 and U15's current-limit pin | 0.41 V with the pin's own pull-up | below 0.81 V | right, revision 2.0 (F404 for a missing R22) |
| IO3 (radar 5 V) | R15 100 kΩ to ground | low | off | right |
| IO10 (sensor supply) | R21 100 kΩ to ground | low | off | right |
| U16 output, U15 power-good | open drain | low until in range | - | right |

## Bill of materials

58 lines, 117 placed parts. Stock from JLCPCB's public parts search on 25 December 2026, 21:00, 58 of 58 lines in stock (`evidence/jlc-stock-2026-12-25d.txt`). "Needed" covers two units with JLCPCB's loss allowance and minimum quantity. Lowest reserves: SW1 and SW2 192 for 5, U6 186 for 2, R42 1,054 for 20. A number after an alternative is its stock.

| Part | LCSC | Places | Stock 25 Dec | Needed for 2 | Class | Moisture level | Alternative |
|---|---|---|---:|---:|---|---|---|
| CL21A226MAQNNNE | C45783 | C1, C2, C5, C35 | 3,853,309 | 12 | basic | 1 or not limited | not needed |
| CL10A106MA8NRNC | C96446 | C3 | 4,272,311 | 20 | basic | 1 or not limited | not needed |
| CL21A475KBQNNNE | C98192 | C4, C9, C26, C44 | 242,066 | 14 | extended | 1 or not limited | C162420 |
| CL05B104KO5NNNC | C1525 | C6, C8, C10, C13, C14, C30, C31, C32, C38, C49 | 41,829,545 | 35 | basic | 1 or not limited | not needed |
| CL05A105KA5NQNC | C52923 | C7, C11, C12, C40, C41 | 11,791,383 | 22 | basic | 1 or not limited | not needed |
| CL10A105KB8NNNC | C15849 | C17, C18, C19, C20, C21, C22, C23, C24, C27, C28 | 11,948,271 | 30 | basic | 1 or not limited | not needed |
| CL21A475KAQNNNE | C1779 | C25 | 2,488,016 | 20 | basic | 1 or not limited | not needed |
| CL05B104KB54PNC | C307331 | C34, C37 | 20,102,402 | 20 | basic | 1 or not limited | not needed |
| CL05B103KB5NNNC | C15195 | C39, C43, C48 | 4,060,870 | 21 | basic | 1 or not limited | not needed |
| C2012X7R1H475KT0A0S | C49296963 | C42, C45, C46, C47 | 3,995 | 8 | extended | 1 or not limited | not needed |
| 0402B102K500NT | C1523 | C50 | 4,129,238 | 20 | basic | 1 or not limited | not needed |
| 19-337/R6GHBHC-A01/2T | C264519 | D1 | 8,341 | 6 | extended | floor life 1 year | none |
| MBR0530T1G | C82046 | D2, D3, D4, D5 | 123,692 | 10 | extended | 1 or not limited | not needed |
| PMEG3020EP,115 | C513108 | D6 | 29,396 | 5 | extended | 1 or not limited | not needed |
| MF-FSMF010X-2 | C210355 | F1 | 13,909 | 6 | extended | 1 or not limited | not needed |
| TYPE-C-31-M-12 | C165948 | J1 | 194,577 | 2 | extended | 1 or not limited | not needed |
| KH-FPC0.5-H2.0SMT-24P-QCHF | C3249999 | J5 | 946 | 2 | extended | not stated | none |
| XAL4020-222MEC | C3151182 | L1 | 8,698 | 2 | extended | 1 or not limited | not needed |
| SWPA4030S470MT | C54731 | L2 | 16,727 | 6 | extended | 1 or not limited | not needed |
| SI1308EDL-T1-GE3 | C469327 | Q1 | 19,420 | 5 | extended | 1 or not limited | not needed |
| 0402WGF5101TCE | C25905 | R1, R2 | 8,473,911 | 20 | basic | 1 or not limited | not needed |
| RT0402BRD07383RL | C852748 | R3 | 47,869 | 20 | extended | 1 or not limited | not needed |
| RT0402BRD07120RL | C852502 | R4 | 33,971 | 20 | extended | 1 or not limited | not needed |
| 0402WGF1002TCE | C25744 | R6, R7, R8, R37 | 36,682,861 | 23 | basic | 1 or not limited | not needed |
| 0402WGF3300TCE | C25104 | R9, R51, R52 | 2,051,750 | 20 | basic | 1 or not limited | not needed |
| 0402WGF1000TCE | C25076 | R10, R11, R29, R30, R43, R47 | 7,684,198 | 27 | basic | 1 or not limited | not needed |
| 0402WGF2201TCE | C25879 | R12, R13 | 4,764,154 | 20 | basic | 1 or not limited | not needed |
| 0402WGF470KTCE | C25121 | R14 | 137,824 | 20 | extended | 1 or not limited | C137962 |
| 0402WGF1003TCE | C25741 | R15, R20, R21, R25, R26, R27 | 14,735,823 | 24 | basic | 1 or not limited | not needed |
| RC0603FR-071ML | C105578 | R18 | 2,991,204 | 20 | extended | 1 or not limited | not needed |
| CRCW08052R20FKEAHP | C2078808 | R19 | 12,573 | 6 | extended | 1 or not limited | not needed |
| 0402WGF4701TCE | C25900 | R22 | 13,321,371 | 20 | basic | 1 or not limited | not needed |
| 0402WGF3303TCE | C25778 | R28, R32 | 505,047 | 20 | extended | 1 or not limited | C138006 |
| 0402WGF1004TCE | C26083 | R33 | 3,549,079 | 20 | basic | 1 or not limited | not needed |
| RT0402BRD07196KL | C852585 | R34, R44 | 13,610 | 20 | extended | 1 or not limited | not needed |
| RT0402BRD07150KL | C852538 | R35 | 47,917 | 20 | extended | 1 or not limited | not needed |
| 0402WGF4302TCE | C8329 | R36 | 620,834 | 20 | extended | 1 or not limited | C185415 |
| RT0402BRD0726K1L | C728557 | R38 | 5,996 | 20 | extended | 1 or not limited | not needed |
| RT0402BRD0710KL | C190095 | R39 | 1,599,821 | 20 | extended | 1 or not limited | not needed |
| 0402WGF4702TCE | C25792 | R40 | 3,680,553 | 20 | basic | 1 or not limited | not needed |
| 0402WGF3302TCE | C25779 | R41 | 1,498,640 | 20 | basic | 1 or not limited | not needed |
| 0402WGF1651TCE | C25869 | R42 | 1,054 | 20 | extended | 1 or not limited | C185453 |
| CRCW08051R00FKEAHP | C313850 | R45, R46 | 4,154 | 6 | extended | 1 or not limited | not needed |
| 0402WGF7500TCE | C25132 | R53 | 843,807 | 20 | extended | 1 or not limited | not needed |
| SKRTLBE010 | C127481 | SW1, SW2 | 192 | 5 | extended | not stated | none |
| TPD2E2U06QDCKRQ1 | C915089 | U1 | 1,627 | 5 | extended | 1 or not limited | not needed |
| TPS62932DRLR | C3032935 | U2 | 11,418 | 2 | extended | 1 or not limited | not needed |
| SGM2210-3.3XN5G/TR | C5151474 | U3 | 5,170 | 2 | extended | 1 or not limited | not needed |
| ESP32-C6-WROOM-1-N8 | C5366877 | U4 | 2,792 | 2 | extended | 3 | none (8 MB needed) |
| SHT45-AD1B-R2 | C5221601 | U5 | 3,792 | 2 | extended | 1 or not limited | not needed |
| SCD41-D-R1 | C3659362 | U6 | 186 | 2 | extended | 1 (Sensirion v1.7), 3 in JLCPCB's record | C3659294 (other reel) |
| SGP41-D-R4 | C3659325 | U7 | 1,326 | 2 | extended | 1 or not limited | not needed |
| BMP581 | C5362283 | U8 | 25,424 | 2 | extended | 1 or not limited | none |
| ICS-43434 | C5656610 | U11 | 3,150 | 2 | extended | 1 or not limited | none, end of life at TDK |
| VEML6031X00 | C3678616 | U12 | 3,116 | 2 | extended | 2a (Vishay), 3 in the record | none (VEML60311X00 has another address) |
| TPS25200DRVR | C128401 | U13, U14 | 9,856 | 5 | extended | 2 (TI) | C2653855 |
| TPS259474LRPWR | C2864845 | U15 | 7,131 | 2 | extended | 2 (TI) | none (the A variant restarts by itself) |
| TLV803EA30DBZR | C5218924 | U16 | 11,348 | 5 | extended | 1 or not limited | not needed |

## Independent analyses (kicad-happy)

Version 3.0.2, run on `1e0932d`. All 327 findings are settled one by one in [`TRIAGE.md`](../../preorder/2026-12-25b/analysis/TRIAGE.md). Run again on the closing run's files (`evidence/closing-1/kicad-happy/`): schematic 65 findings as before, board 122 instead of 124 (the two at TP1 went with the pad's move), Gerbers 0, release gate "warn" for the known vias in pads.

| Analyser | Findings | Result |
|---|---:|---|
| analyze_schematic | 65 | real at C: no clamp on the CC pins of the USB socket (F451); open: the switch-off through IO2 (F402) |
| analyze_pcb | 124 | real at C: nets without a test pad (F480); open: fiducials on the rails and parts near the edge are settled by JLCPCB's production file |
| cross_analysis | 4 | false alarms |
| analyze_emc | 73 | real at C: the microphone clock along the edge without ground near by (F417) |
| analyze_thermal | 4 | false alarms; heat to the sensors cannot be shown without the closed unit (F438, F486) |
| analyze_gerbers | 0 | no finding |
| lifecycle_audit | 57 | real at C: the microphone's production ends (TDK PCN-000772: last orders 15 June 2026); open: LCSC gives no life-cycle state |
| what_if | - | resistor tolerances; what the tool cannot vary was calculated by hand |

In total 262 false alarms or plain statements, 7 real points and 58 open ones, none of priority A or B. Not run: SPICE (no simulator installed) and gerbv.
