# Revision 2.0 evidence for the pre-order check of 19 December 2026

[Verdict and dispositions](rev-2.0-preorder-check-2026-12-19.md) · [System register](rev-2.0-system.md)

Paths without a link are inside the run folder `D:/Projekte/Hardware/climasense-preorder-2026-12-19`. It is not part of the repository.

## Review quality

### Inputs and reproduction

- Reproduction from a fresh `git archive` of `8990b20` at the start and again at the close: footprints, full route (seed 1), order files. All steps exit 0 except the refused `fetch_jlc.py`. ERC clean, netlist equal (142 parts, 69 nets), DRC with 0 differences and 0 unrouted, `audit_pcb.py` passed, `check_fab.py`: "The order files agree with the board" (`evidence/closing.log`, `evidence/close/`).
- The closing board equals the committed one: 1,074 segments, 273 vias, 150 footprints, all nine Gerbers, both drills and both copper fills by normalised geometry (`evidence/closing-films*.log`, `closing-compare*.log`). BOM and placement file are byte-identical to the checked-out files (Windows line endings; the hashes in the report are of that form).
- The candidate moved from `8990b20` to `eb110c2` by documents only (tree of `hardware/` `3f706b51`). `50e761d` then changed C24 from 2.2 µF to 1 µF. The tree of `firmware/` (`9bf9c345`) is the same in all.
- Closing run for `50e761d` from a fresh `git archive` (`evidence/close2/`, `evidence/closing2.log`). All 11 films equal those before the change by normalised geometry, copper fill difference 0, placement file byte-identical, 55 BOM lines, 111 placements. The first `check_fab.py` run there failed because the folder with the saved JLCPCB records had not been copied; with it, the files agree with the board.
- The tables below were compiled on the 2.2 µF candidate. Where they name C24, read C15849, 1 µF, 50 V, the part of C17 to C23. "56 lines" is 55 now.
- JLCPCB's records could not be fetched by script (HTTP 403). They came through the browser and JLC Search; some date from 5 to 14 December.
- No board exists. Nothing on this page is a measurement of Rev 2.0 hardware.

### Roles

| Part | Roles | Model and effort |
|---|---|---|
| 19 December, first lead | lead | gpt-6.3-astra, extra high |
| | isolation probes; pre-mortem; footprints 2; assembly; analysers | gpt-6.3-astra; max, extra high, max, high, high |
| | circuit; footprints 1; layout; BOM; calibration planter | gpt-6.2-sol; max, max, high, extra high, high |
| | datasheet collection, six areas | gpt-6-luna, medium |
| 19 December, second lead | lead, clean layout, clean footprints B, clean BOM, claim batches 01 to 07, seven finding verifiers, two claim extractors | Claude Fable 5.2, medium |
| 22 December, third lead | lead | Claude Opus 5.6 |
| | loss review "operation" (twice), max; assembly review (twice), red teams 1 to 4, high | Claude Opus 5.6 (M1) |
| | loss review "assembly" (three times), second circuit review, prosecutor (twice), max; second BOM review, extra high; claim batches 08 to 12, disposition reviews 1 to 5, interface check, final page check, high | Claude Opus 5.5 (M2) |

Deviations from the Balanced profile:

- Four fix rounds instead of three. Norman ordered the fourth (C24) and the repeated reviews.
- A restart of the session server on 22 December interrupted the last operation loss review and the last circuit review. Both went on in their own sessions, same model, effort and folders. An operation review of the 2.2 µF candidate (0b9d87337501c1c7) was stopped without a report and has no credit.
- Norman asked for Fable 5.2 at medium effort on 19 December and for Opus models only on 22 December. The roles of 19 December's second part share one model at a lower effort. M1 and M2 of 22 December are two models of one maker.
- Every blind role since the resumption ran as a separate headless session in its own folder with only its input readable. The built-in subagents were not used for blind roles: a probe showed that they receive commit subjects and the lead's notes. The seven finding verifiers of 19 December did run that way and reported those hints.

### Private tests and clean coverage

Six copies each carried one planted fault. All six were found in their own area at the first attempt, before the key was opened. No planted fault exists in the candidate.

| Area | Planted fault | Found in | Clean report on the real files |
|---|---|---|---|
| Circuit | R2 5.1 kΩ became 100 kΩ | 861d90e983ec2591 | 8c22646bca64eef8, 65ebefb5f79a0597 |
| Footprints 1 | U7 pin 3 without paste | d1a11c9b70d8b122 | 2976967543861b45 |
| Footprints 2 | U8 turned by 180° in the placement file | b548760dfb4255ef | b2fa28de7510b27d |
| Assembly | Ultrasonic wash ordered | 648b940e8b50ce4c | 8474ef24e9c86569, d178a1ed5f9d1708, 4635d21bae80c7db |
| Layout | Sensor clock track cut | 12d616de76fe7720 | 0e2856033d028161 |
| BOM | Wrong order code for R4 | a72a6b7df458e60c | 32cef5cc4203f588, a1bba4b22beefdd1 |

One clean layout review (284b0d9516a9489c) read excerpts of another report by accident, said so, and was replaced. It has no credit.

### Independent checks

- **Findings:** 158 in 60 causes, plus the 6 planted faults (`findings/consolidated.md`). Verifiers who had not raised them checked the material ones (`findings/verify-*.md`). None confirmed a design fault of priority A. The pre-mortem's four A findings (K15, K17, K18, K19) became B or C.
- **Claims:** 182 claims from decisions and documents, 52 of them critical (`findings/claims.md`, `claims-2.md`), answered in twelve batches from makers' documents and the files, without the project's own answer (`claims-verified-01.md` to `-12.md`). They corrected records and added X1, X2, K27's overvoltage path and K39's crash case. They also raised the supply slew of U5 (X5), which reached no disposition until the prosecutor found it. None changed the board.
- **Second methods:** copper resistance by track sum and by mesh; placement by pad overlay and by hand reconstruction for the parts with exceptions; reset margin by three reviewers with differing corners; footprints by two models. Shared assumptions: the same datasheet revision and nominal capacitor values where a maker gives no bias curve.
- **Interfaces:** `findings/interfaces-01.md`, all pin maps and 67 probe rows agree.
- **Red team, four rounds:** 8, 6 and 10 points, then one stock reminder. Round 1 found faults in the lead's own page edits, round 2 that the J1 sentence had lost its request for confirmation, round 3 that the conditions for unattended use were missing in the bring-up page and two heat figures were low. All were corrected. The third found no fault in the order text that should stop the order; three optional wordings were left. The fourth looked at the C24 change alone and found no regression.
- **Disposition reviews, first three:** no cause justifies delaying the two prototypes. They rejected the lead's reasons for K19 and X1 (never put to Norman), for the display overvoltage (not covered by the fuse decision) and for the reset check (a supervisor reset looks like a replug). Norman then decided the first two; the others were corrected.
- **Prosecutor and fourth disposition review:** the order may go ahead. Both decisions had been taken on heat figures that were too low, so Norman was asked again and chose the stricter answer for the partial short. A heat hazard may not be accepted as a risk under the policy; it is now a test with a gate.
- **Whole-board loss reviews of `50e761d`, compared after both were locked:** 652298b1925fb9c6 (assembly side) and 556dcda67a5610d5 (operation side). No priority-A finding in either, no new PCB needed. Both name the reset margin, J1 by hand and the placement preview. Only the operation review found the Power Delivery messages (K18, confirmed in the firmware source) and the wide rails; only the assembly review named the radar limits and U8's close pads. The assembly review calls the doubled display capacitors "as in the reference", which is wrong and harmless ([reason](rev-2.0.md)).
- **Fifth disposition review:** 19 late findings, no order hold. It showed that the heat test could not be done as first written and that a unit failing the charger test sends no report. Both texts were replaced.
- **Second prosecutor:** would let the order go ahead. Its conditions are in the order table, the bring-up page and this record. Its missing test of the gas sensor cutoff, the meaning of "supervised" and the supervised day were added. Its condition to write the heat test sheet before first power was not taken: the sheet gates unattended use only, supervised use does not depend on it, and the bring-up page requires it reviewed before the test.
- **Final page check** (`findings/pagecheck-01.md`, M2, high): commit after nine corrections, all made. Because its test sheet is missing, the lead then moved X1 from the prototype tests to the deferred causes, like X2.

### Doubts weighed and rejected

- *The button lands are 1.2 mm where Alps draws 1.3 mm.* A misreading: 1.2 mm is the area without copper; the lands are 1.3 × 0.9 mm as drawn.
- *The microphone's paste covers only 75 % of the ring.* Chosen on 8 December.
- *Cheaper basic parts for three resistors and capacitors (C307331, C15195, C22935).* They save a few dollars and change reviewed lines.
- *C25 (C1779) has no stock.* An old record; JLCPCB showed 1,546,044 on 22 December, and 10,172 of the TPS25200 and 13,761 of C852585, which old records also had at zero.
- *The 25 µm solder height at U8 has no source.* It is in Bosch's BMP581 data sheet, page 71.
- *F1's land has a 0.70 mm gap at Bourns.* The drawing shows 1.00 mm, as on the board.
- *An auto-retry input switch would be better than a latching one.* It would keep heating into a real short.
- *A fuse ahead of U15.* It would not trip below U15's own limit and adds a failure path.

## Checklist status

Compiled on candidate `8990b20`; since then only C24 changed (2.2 to 1 µF). "Finding" names the cause in the [report](rev-2.0-preorder-check-2026-12-19.md#disposition-by-root-cause). 14 verified, 52 finding, 1 not applicable.

Pointer keys (paths relative to the run folder):

| Key | File |
|---|---|
| REPRO | evidence/reproduction.log |
| LN | evidence/lead-notes.md (first lead's own measurements) |
| AUD | evidence/repro/audit.log (audit_pcb.py) |
| TR | analysis/TRIAGE.md (kicad-happy analysers) |
| CON | findings/consolidated.md |
| CC | findings/8c22646bca64eef8.md (circuit and firmware fit) |
| CF | findings/2976967543861b45.md (footprints A) |
| FB | findings/b2fa28de7510b27d.md (footprints B) |
| CA | findings/8474ef24e9c86569.md (assembly) |
| CL | findings/0e2856033d028161.md (layout) |
| CB | findings/32cef5cc4203f588.md (BOM) |
| PM | findings/a0e6c155b195a3c6.md (pre-mortem) |
| VA / VE / VF / VL / VR | findings/verify-assembly-01 / -electrical-01 / -failures-01 / -landings-01 / -routing-01.md |


M measured, R read, C calculated. "l." is a line of the named file.

### 0. Repeatability and consistency of the files

| Item | Short question | Status | Evidence class and pointer | Note |
|---|---|---|---|---|
| 0.1 | Generators reproduce committed footprints, board, order files; differences explained? | verified | M: REPRO l.2-21 (all exit 0 except fetch); evidence/stored-repro.log l.1-17; evidence/films1.log l.1-13 (all 11 files and both pour layers equal); LN l.4 | Stored and rebuilt Gerbers differ as text (stored-repro l.6-14) and equal as geometry (films1). LN l.4 explains by UUID and object order and asks for a byte compare "again at closing"; that closing compare is not in the named files. |
| 0.2 | Order files from the final board with fresh pours? | verified | M: REPRO l.6-15 (gen_pcb then gen_fab); evidence/repro/route.log last line (pour fill 37.4 s); evidence/repro/checkfab.log l.13; films1.log l.12-13 | TR l.143 also reads both zones as filled. |
| 0.3 | KiCad rules equal JLCPCB's capabilities today; every DRC/ERC exclusion justified? | finding (K58, K34, K02) | R: CL l.177-184 (D21-D28, capabilities page fetched 2026-12-19); CL l.188 (no DRC exclusions; ignored rule classes listed); TR l.27, l.173 | Rule-by-rule comparison rests on CL alone. Silk clearance rule 0.10 mm is looser than JLCPCB's 0.15 (CL D28); J1 ring 0.20 under the 0.25 recommended. Conditional .kicad_dru rules were skipped by the analyser (TR l.27). 133 DRC and 385 ERC library warnings are uncounted, see C. |
| 0.4 | Schematic, board, firmware and documented interfaces agree on pins and revision ID? | verified | R/M: findings/interfaces-01.md (every U4 pin, J1, J5, J6, 30 test pads, 67 probe rows, addresses, R22 levels and revision IDs); pcb.log l.42 | Closed on 22 December. 13 stale descriptive statements found, those in `rev-2.0.md` corrected in `e211819` and `b5b5cef`, two in `firmware/README.md` left for a firmware task. |
| 0.5 | BOM, placement and PCB agree for every fitted and omitted part? | verified | M: checkfab.log l.9 (56 lines, 111 parts, board 111); R: FB l.58-59, l.308; CB l.38-39; TR l.31 | One assembly variant; J6 and 30 test points outside the 111. CF l.7 counts 31 rear test points, the others 30. |

### 1. Circuit

| Item | Short question | Status | Evidence class and pointer | Note |
|---|---|---|---|---|
| 1.1 | ERC clean; netlist equal to the intended one? | verified | M: evidence/repro/schematic.log l.1-2 (check_schematic.py: 0 violations, 142 components, 69 nets match) | 385 library warnings not counted (l.1). CC l.15 repeated ERC and netlist parity independently. Net count is 69 in schematic.log and 85 in CC l.15, TR l.31 and route.log (different counting, not explained in the files). |
| 1.2 | Each IC: pins, power, unused pins, required external parts in range? | finding (K07, K14, K20, K36) | R: CC l.39, l.53, l.63, l.70, l.108-126; CB l.154-171; CF l.50-64; TR l.54-105; VE l.15-28 | Pin maps agree in four sources; VE could not check U11 against the maker sheet (VE l.25), CC, CF and TR did. Effective capacitances are nominal only. |
| 1.3 | Straps, reset levels, pulls, gate drive, sequencing, slow ramps, partial power? | finding (K13, K14, K17) | C/R: CC l.41, l.110-112; TR l.64, l.76-78; VE l.26 | Reset release margin 47 mV (TR l.76, VE l.26). No ramp or partial-power measurement exists. |
| 1.4 | Each input traced to every load and back; polarity, current, suspend, inrush, input capacitance? | finding (K13, K18, K39) | R/C: CC l.9-11, l.25, l.43-45; TR l.39-46, l.123-127; M: AUD l.86-181 (supply paths) | USB suspend current cannot be met (VE l.27, CON PC-B7). |
| 1.5 | Attachment, interruption, reconnection, downgrade, outages, shorts, partial faults bounded? | finding (K13, K18, K25) | C: CC l.27, l.43-47, l.102, l.185-192; VE, VF summaries | Calculated only; hot-plug, cable and source behaviour unmeasured (CON section 5, "Hardware and measurements"). |
| 1.6 | Component faults and misuse: remaining energy, safe stop, class of loss, start of exposure? | finding (K15, K17, K18, K19, K27) | C: PM l.17-39 (via CON PM-A1 to A4); CC l.183-194; VF l.29-44; LN l.8-9; evidence/fuse-screen.txt | VF lowers PM-A1 to A4 from A to B or C (VF l.33-36); CON keeps the finders' A. K19 thermal consequence left open (VF l.36). |
| 1.7 | Safeguards keep normal operation over tolerance; departures from maker circuits compared? | finding (K27, K36, K20, K13) | R/C: CC l.84-86; CB l.123-136; TR l.72; VR l.161-186; LN l.9 | Departures named: F1 in the boost feed, FB divider 470/150, shared LDO for U6, latch-off eFuse. Boost with F1 unmeasured. |
| 1.8 | Coincident peaks, duty and steady demand per mode at each shared supply? | finding (K21, K26, K48) | C: CC l.132-152 (mode table); TR l.107 | Mode table from CC alone. Predictions only; radar start-up and panel peak unknown (CC l.152). |
| 1.9 | Converters, regulators, switches: feedback, thresholds, dropout, stability, bypass, saturation? | finding (K14, K21, K26, K16, K12) | R/C: CC l.53-57, l.63, l.70; TR l.54-82, l.139 | No control-loop or transient validation (TR l.139). U15 thermal skipped (TR l.149). |
| 1.10 | Backfeed with rails off, logic margins, addresses, pull-ups, rise times at real speed? | finding (K22, K07) | C: CC l.92-94; TR l.113; CL l.120-126 | Sources disagree: CL estimates rise about 85 ns at 45 pF; CC and TR give about 188 ns at 100 pF and call capacitance unmeasured (CON K22). |
| 1.11 | Every passive: function, voltage, pulse rating, dielectric; dividers at corners? | finding (K14, K19, K27, K51) | R/C: CB l.170-171; CC l.128-130; TR l.58-64, l.139; LN l.9 | MLCC DC-bias curves not applied (CON section 5). R19 pulse figures are conditional (LN l.9). |
| 1.12 | ESD exposure, protection placement, discharge paths? | finding (K25, K56) | R: CC l.100-102; TR l.123; CL l.198 | U1 covers D+/D- only; no clamp on CC or VBUS. |

### 2. Parts and BOM

| Item | Short question | Status | Evidence class and pointer | Note |
|---|---|---|---|---|
| 2.1 | Each line: LCSC number present; maker part matches value, rating, package, footprint? | verified | M: evidence/stock.csv, evidence/stock.log (56 lines); R: CB l.39, l.170-171, l.183 ff.; LN l.12; datasheets/sources-*.md | K50 (cached record data quality) noted by CB as without effect. datasheets/sources-modules.md did not establish C3249999 to J5's part number; stock.log and CB did. |
| 2.2 | Stock for quantity plus spares; basic/extended; pre-order; lifecycle; alternatives? | finding (K41, K06, K60) | M: evidence/stock.csv; stock.log (54 "listed", C127481 and C1855726 "check"); R: CB l.72-85, l.185; LN l.12; sources tables | Disagreements: CB l.185 "no pre-sale flag" vs LN l.12 canPresaleNumber=0 on two lines; sources-power.md l.22 saw "Not recommended for new" for U1 on one LCSC result, CB shows TI active; U6 stock 237 (CB), 52/237 (LN), null (sources-sensors.md l.12). Lifecycle not positively confirmed for non-TI parts. |
| 2.3 | Temperature range of each part against room and self-heating? | finding (K48) | R: CB l.52; ranges per line in datasheets/sources-*.md | CB alone compares, and only against "room use"; no numeric ambient or in-case bound in any file. |
| 2.4 | Reflow maximum and MSL of each part against JLCPCB's process; baking, handling? | finding (K04, K40) | R: CB l.87-121; CA l.13; CF l.23; TR l.86-93; VA l.126 ff. and summary row PAB2 | JLCPCB's actual profile not confirmed; U6 generation decides 245 vs 235 C. Several passive and power lines have MSL or peak unresolved in the source tables. |
| 2.5 | Order settings: substitution, placement approval, finish, thickness, stencil, remarks? | finding (K32, K37, K11, K43) | R: clean/order.txt l.1, l.4, l.7; CB l.178-180; CA l.13-15, l.31 | Settings exist as order text only; the actual order selection is not in evidence (CON section 5). |

### 3. Footprints and pinouts

| Item | Short question | Status | Evidence class and pointer | Note |
|---|---|---|---|---|
| 3.1 | Pad number to pin to net from the maker pinout; view; mirrored? | verified | M: pads.log, FB l.44 (461 of 461 pads equal); R: FB l.76-99; CF l.38-64; CB l.154-162; J6 against Hi-Link's own LD2412 manual V1.01 by both loss reviews of 22 December and interfaces-01.md | The gap (LD2412 on J6) is closed. |
| 3.2 | Exact package variant of the exact part number? | finding (K04, K45) | R: FB l.78-96; CF l.52-64; TR l.54, l.76, l.82, l.86-93 | U6 article 3.000.960 vs 3.000.497 not traceable to the supplied lot. JLCPCB library title names SKRTLAE010 for SW1/SW2. |
| 3.3 | Lands, mask, paste against every applicable maker drawing? | finding (K03, K09, K10, K11, K38, K27) | R/M: FB l.76-99, l.310; CF l.21-33, l.50-80; CA l.39-47; VL | FB could not check D6, L1, L2, F1 (FB l.320); CF did (CF l.73-77). FB F-05 to F-07 are not in CON. J1 against HRO: CF l.38 read Rev A via JLCPCB, FB l.97 and CB did not obtain it. |
| 3.4 | Dimension arrows read correctly; span, centres, overlap reconstructed? | finding (K27) | R/C: CF l.38-44, l.74-77; LN l.5 | Sources disagree on F1: LN l.5 and CF l.75 read Bourns as 0.70 x 1.00 lands with a 1.00 gap (board matches); VR l.161-171 reads a 0.70 gap and confirms PBB1 (board 0.30 wider). |
| 3.5 | Aperture area and aspect ratios; exposed-pad coverage; fine pitch; anchor volume? | finding (K01, K09, K10) | M: evidence/registration.log l.21 (min area ratio 0.78, aspect 2.5); LN l.5; C: FB l.155-171; CF l.21-33, l.84; CA l.33 | Disagreement: CB l.277 reports 0.55 at U6 pad 1 "seen in pads.txt" (not assessed there); CF l.23 gives 1.91 for U6 perimeter apertures. J1 shell legs have no paste. |
| 3.6 | Polarity, pin one, switch contacts, mating order, flex side after folding? | finding (K08, K35) | R: CF l.38-46; FB l.101-113; CA l.52-56 | Tail order rests on reading one drawing as a front view (FB F-03, not in CON). Flex side, fold and thickness not confirmed with parts in hand. |
| 3.7 | Placement file against JLCPCB's fresh footprints, pad for pad; independent re-derivation? | verified: fresh data by the lead, cached data by the reviewers | M: evidence/repro/checkfab-fresh.log l.10-41 and checkfab-validated.log l.35-39 (pass); evidence/registration.log l.1-15; LN l.5, l.16; C: FB l.115-122; CF l.90-97; CA l.64-66; CB l.173-176; PM l.95 | fetch_jlc.py was refused (evidence/repro/fetch.log l.2); records came by browser (44) and JLC Search (12), some dated 12-05 to 12-14 (checkfab-fresh l.11-34). Three check_fab runs differ, see C. LN l.16: "C160404 and C404027 absent", unexplained. |
| 3.8 | Courtyards: no overlap; room for nozzle and rework? | finding (K54) | M/C: FB l.134-136; CF l.86 | No overlap (two reviewers). Nozzle drawings and loads not available (CF l.86); no rework room at U2, U14, U11 (FB l.135). |

### 4. Soldering and assembly

| Item | Short question | Status | Evidence class and pointer | Note |
|---|---|---|---|---|
| 4.1 | Tombstoning and skew: copper per pad, nearby copper, vias, mask? | finding (K55) | M: AUD l.264-553 ("listing only"; 28 parts differ, l.525); R: CA l.48; FB l.181-183; TR l.175 | The audit lists without pass or fail. C46: a via 0.14 mm from pad 2 only (AUD, "Parts whose pads differ"). |
| 4.2 | Vias in or next to pads; tented? | finding (K31, K11) | M: AUD l.555-560, l.708; R: FB l.151; CA l.27 | 17 vias sit in rear test pads (CA l.27). U4 pad 29 tent margin 0.075 mm. Sources disagree on K31 priority (CON l.212). |
| 4.3 | Mask dams against JLCPCB's minimum; mask- or copper-defined as makers ask? | finding (K11, K38, K03) | R: CA l.33; CL l.183 (D27); FB l.173-177; CF l.21-33 | FB l.177 quotes the JLCPCB minimum from memory as unverified; CA and CL fetched 0.10 mm. |
| 4.4 | Cleaning, solvent, coating, exposure, conditioning limits; ports, holes, plating? | finding (K05, K43, K04) | R: clean/order.txt l.4, l.7; CA l.15, l.39-47; CB l.179; FB l.126-130 | CON section 4: the order's no-wash directive is only partly confirmed by clean reports; recovery after cleaning is covered by none. |
| 4.5 | Ordered finish meets flatness and solderability needs? | verified | R: clean/order.txt l.1 (ENIG); CB l.179; CA l.31 | Finish thickness and warpage not measured (CA l.31). Order text only, not the order form. |
| 4.6 | Heavy or tall parts against the reflow and the rails? | finding (K30) | R: CA l.17; TR l.175; clean/order.txt l.4 | Rails and overhang are covered. No file assesses heavy or tall parts in reflow as such. |

### 5. Mechanical

| Item | Short question | Status | Evidence class and pointer | Note |
|---|---|---|---|---|
| 5.1 | Ceramic capacitors: size, termination, orientation, distance to flex zones? | finding (K30) | M: AUD l.622-664; R/C: CA l.19, l.182 ff. (Appendix B) | AUD lists C40, C10, C17-C19, C21-C24, C26 lying across the long edge at 4.77 to 5.62 mm. Largest MLCC is 0805; no soft termination assumed (CA l.19). |
| 5.2 | Board thickness against USB-C pegs and FPC; bodies flush; mounting holes clear? | finding (K44) | R/C: CA l.25, l.52-54; CF l.15, l.38 | J1 peg and leg depth against 1.6 mm is shown nowhere (CON section 5, J1 row). J5 "thickness independent" from CA alone. |
| 5.3 | Edge clearances of pours and other copper against the separation process? | finding (K30) | M: AUD l.611-621; R: CL l.89-95; CA l.17, l.31 | Pours 1.00 mm, SW1/SW2 pads 0.40 mm, tracks 0.70 mm from the long edges. Mouse-bite wording against 0.70 mm tracks is open. |
| 5.4 | Heights against frame, bracket and case? | finding (K44, K54) | M: evidence/repro/case.log l.3-28; evidence/envelopes.log l.2, l.101; R: CA l.58 | J1 height 3.16 vs 3.26 mm with 0.29 mm bracket gap (CF l.38). "No physical fit evidence" (LN l.5). |

### 6. Layout, electrical

| Item | Short question | Status | Evidence class and pointer | Note |
|---|---|---|---|---|
| 6.1 | DRC clean, zero open connections, board against schematic? | verified | M: evidence/repro/pcb.log l.1, l.42-43 (check_pcb.py --require-routed: 0 differences, 0 unrouted) | Disagreement: pcb.log shows only 133 library warnings; CL l.188, CC l.16 and TR l.27 also report two silkscreen edge warnings at J1. |
| 6.2 | JLCPCB limits checked independently of KiCad's rules? | finding (K02, K34) | R/M: CL l.177-184; CA l.33-35; AUD l.701-706 (silk to mask 0.151 mm minimum) | One 0.10 mm silk line (CL l.145); U11 hole at the 0.5 mm NPTH limit; J1 ring 0.20 mm. |
| 6.3 | Current capacity (IPC-2152) and drop of every supply path and return; vias, spokes, islands? | finding (K12, K16, K52) | M: AUD l.86-181 (path resistance), l.578-610 (ground entries); C: CL l.57-72 | CL used IPC-2221 as a stand-in; no file applies IPC-2152. AUD gives resistance, not current capacity. |
| 6.4 | Decoupling distances and vias; high-current loops; inductor placement? | finding (K52, K53, K16) | R/C: CL l.142, l.159-172, l.192-194; TR l.151-157 | Distances measured by CL alone. |
| 6.5 | Return paths under fast signals; differential pair coupling, skew, stubs? | finding (K23, K24) | M: TR l.161-163 (return map, USB lengths); R: CL l.174, l.195 | CL could not check gaps trace by trace (CL l.208). Sources disagree on the USB pair (CON K24). |
| 6.6 | Aggressors beside sensitive lines; glitches against thresholds? | finding (K22, K13) | M: AUD l.185-200; C: CL l.120-126, l.192-193; VR l.134 ff. | Bounds calculated by CL alone; VR rejects PL-B6. |
| 6.7 | Antenna keep-out and fields of view in 3D with accessories and case? | finding (K28) | M/R: FB l.152; CL l.97-104; TR l.143 | Copper keep-out shown. 3D view with case, panel, radar not done (CL l.207). |
| 6.8 | Heat paths to environmental sensors in installed orientation (analyze_thermal)? | finding (K29, K21) | C: CL l.106-112 (hand estimate); M: TR l.149 | analyze_thermal covered only U3 and U2 (TR l.149), not the sensor heat path. Radar heat not assessed (CL l.111). |
| 6.9 | EMC pre-compliance (analyze_emc), every finding triaged? | finding (K56) | M: TR l.20-22, l.161-165, l.183 | Analyser ran; score 20.5/100, all 72 entries in findings.csv per TR l.22. That register is outside the files read here. |
| 6.10 | Test pads for every rail and bring-up signal, reachable on the back? | finding (K33) | R: CL l.147; TR l.179; M: evidence/registration.log l.16-20 | No pad for +5V, RADAR_3V3, EN, BOOT, SENS_EN, BUCK_EN, CC_SENSE (CL l.147). |

### 7. Consistency and quality

| Item | Short question | Status | Evidence class and pointer | Note |
|---|---|---|---|---|
| 7.1 | Same kind of line, same width; changes only for a reason? | finding (K52) | M: AUD l.14-85; R: CL l.143 | 23 chip parts with different widths at their two pads (CL C6). |
| 7.2 | Pad entries on the centre line; matching at both ends? | finding (K52) | M: AUD l.205-246 (41 entries); R: CL l.144 (14 entries) | Counts differ between the two sources (thresholds not stated). |
| 7.3 | 45 degree corners, no jogs, acid traps; vias in rows; nothing useless? | finding (K34) | M: AUD l.202-204, l.247-263 (11 right-angle or sharper corners, 3 jogs); R: CL l.200 | Via rows on the grid are shown nowhere. |
| 7.4 | Parts of a kind lined up; polarity marks alike; test pads on a grid? | finding (K33) | R: CL l.147 (test pads not on a grid) | Alignment, rotation and spacing of like parts are shown nowhere. |
| 7.5 | Silkscreen: one size, readable, off pads and vias, labels and marks clear? | finding (K34) | M: AUD l.665-706; evidence/repro/route.log (9 own-footprint shapes left on a via); R: CL l.145-146 | Two text sizes; all 150 reference designators hidden (CL C8). |
| 7.6 | Teardrops only with a named source? | verified | R: CL l.34, l.200 (no teardrops on the board) | CL alone. |

### 8. Order files

| Item | Short question | Status | Evidence class and pointer | Note |
|---|---|---|---|---|
| 8.1 | gen_fab.py then check_fab.py pass? | verified | M: REPRO l.14-15, l.20-21; evidence/repro/fab.log l.45-47; evidence/repro/checkfab.log l.13 | This default run did not lay JLCPCB's footprints over the placements (checkfab.log l.10); the overlay runs are in 3.7 and C. |
| 8.2 | Independent reading of Gerbers and drill files (analyze_gerbers)? | verified | M: TR l.169 (zero findings; ZIP members byte-equal); C: CA l.31-35; FB l.124-130; CL l.190 | Hole counts agree across checkfab.log l.7-8, CL and TR (298). Slots: four plated J1 slots. |
| 8.3 | Order settings and remarks against openings, finish, stencil, datums; each placement reconstructed? | finding (K32, K11, K37) | M: evidence/registration.log l.1-15; LN l.5, l.16; R: FB l.18-26; CA l.64-66 | Mask expansions in the order equal the board (FB l.20). Mask list omits F1; paste list omits U15. Serial marking not checkable (CA l.35). |

### 9. Firmware fit (read only)

| Item | Short question | Status | Evidence class and pointer | Note |
|---|---|---|---|---|
| 9.1 | Revision detection, pin maps, reset defaults against the connections? | finding (K17) | R: CC l.108-110, l.161; FB l.66; CL l.191 | Pin map agrees (three reviewers). An open R22 enrols rev 1.0 on a fresh unit. |
| 9.2 | State table from reachable code for all listed states? | finding (K18, K39, K47) | R: CC l.155-171 | CC alone. |
| 9.3 | Concurrent loads, retries, timeouts, interlocks; response bounded against limits? | finding (K18, K39) | R/C: CC l.27, l.175-177 | CC alone. 60 ms source-change bound unverified. |
| 9.4 | Update entry points, forced installs, trial, rollback, bootable images; build evidence? | finding (K39) | R: CC l.181 | CC alone. Binaries, SDK configuration and slot contents are absent and recorded as such. |

### 10. Leadless joint failure prevention

| Item | Short question | Status | Evidence class and pointer | Note |
|---|---|---|---|---|
| 10.1 | Leadless inventory; extra mounting documents; overlap, paste release, dams, balance, vias, tolerance, flex? | finding (K01, K03, K05, K09, K10, K11, K30) | R/C: FB l.61, l.140-191; CF l.15-33; M: LN l.16-17; evidence/custom.log l.1-12; VA, VL | Second documents read by CF: Bosch HS000, Sensirion handling notes, TDK AN-100 and AN-1003, TI SLUA271 and SLUA715. FB could not obtain Bosch HSMI or AN-100 (FB l.35). |

### 11. Case

| Item | Short question | Status | Evidence class and pointer | Note |
|---|---|---|---|---|
| 11.1 | gen_case.py collision check passes with LOW_PARTS in line with the board? | verified | M: evidence/repro/case.log l.3-28 (all clearances positive); evidence/envelopes.log l.2 (99 of 99), l.101 (extra 0 to 0.07 mm, none undersized); LN l.5 | case.log has no exit or pass line; success is stated in LN l.5. One model-only test-point support at (40.0, 19.6) has no board pad (envelopes.log l.1, l.102). |
| 11.2 | Windows, ports, vents, connectors, access paths against the assembled case? | finding (K42, K44) | M: evidence/port.log (clear rays at +3 to +8 degrees); LN l.21; R: CA l.25, l.58 | Direct light path to the U8 port. No printed parts or fit trial. |
| 11.3 | Only what a new print cannot absorb is raised to A? | not applicable | CON section 3a | Classification rule for the lead, not a checkable fact. No case item is at A in CON; CA l.58 names no interference needing a board change. |

### Rev 2.0 manufacturing checks (review policy)

| Item | Short question | Status | Evidence class and pointer | Note |
|---|---|---|---|---|
| P1 | Footprint review of every part against all applicable maker documents; 0.05 mm mask expansion where the rule applies? | finding (K38, K03, K08, K01) | R: FB l.76-99; CF l.21-80; clean/order.txt l.4; FB l.20 | Expansion is 0.05 mm except zero at C6.1, U1.3, U3.2, J1, SW1/SW2, U4, J5 anchors; 0.025 at U2/U15; 0.07 at U16; 0.10 at D6/U6. Whether the project rule applies to each exception cannot be decided from the files read. Open maker documents: HRO J1 (one of three reviewers read it), LD2412, panel flex. |
| P2 | Area ratio >= 0.66, aspect >= 1.5; exposed-pad windowing and coverage; paste reduction at 0.5 mm pitch; anchor solder volume; ENIG? | finding (K01, K10, K09) | M: evidence/registration.log l.21 (0.78 and 2.5); C: FB l.155-171; CF l.23, l.31, l.40, l.84; R: clean/order.txt l.1 | Ratios met in four sources; CB l.277 disagrees (0.55 at U6 pad 1, unassessed). Coverage: U6 55-56 %, U13/U14 87.4 % (above the 50-80 % screen). 0.5 mm pitch parts print 1:1 (FB l.79, l.88, l.96); no file assesses a reduction. J1 shell legs: no paste. ENIG in the order text. |
| P3 | Long-edge clearance 1.0 mm pours, 0.4 mm other copper; capacitors parallel to bend lines; soft termination at 1206 and above? | finding (K30) | M: AUD l.611-664; R: CA l.19; CB l.187-199 | Pours 1.00 mm and SW1/SW2 pads 0.40 mm, both exactly on the limit. Ten capacitors lie across the long edge at 4.77 to 5.62 mm (AUD). No MLCC of 1206 or larger in the BOM table. |
| P4 | Actual assembly profile against each part's limits; substitution disabled; placement confirmation on; handling and conditioning instructions? | finding (K04, K43, K40) | R: clean/order.txt l.1, l.7; CB l.87-105, l.179; CA l.13-15; VA summary row PAB2 | "No replacements" and "Confirm parts placement" are in the order text. The assembler's actual profile is unconfirmed; 240 +-5 C leaves no margin at U6. Missing from the remark: U4 MSL 3 handling, U11 ramp limit, no-evacuation packing, U7 cooling strictly below 4 C/s. |

## check_fab and DRC exceptions and waivers found in the logs

| # | Where | Exception or waiver | Stated reason |
|---|---|---|---|
| 1 | checkfab-fresh.log l.37; registration.log l.13-14 | Custom-shaped pads not counted in the pad-for-pad check (U11 pad 3 ring, U15 pads 1/4/7/10) | Arbitrary anchors of L-shaped and ring polygons are not contacts (LN l.17). LN adds "check_fab custom exception is not proof"; overlap measured separately at 88.9 to 99.8 % (custom.log l.1-12). |
| 2 | checkfab-fresh.log l.38 | J1 judged by its pegs and SH pads only; signal lands 0.198 mm from JLCPCB's drawing (JLC_OWN_LANDS) | "Its lands are the maker's" (log); order.txt l.7 says they follow HRO. |
| 3 | checkfab-fresh.log l.37 | Three unplated holes of JLCPCB's drawings counted like pads | None stated. |
| 4 | checkfab-fresh.log l.35-37; LN l.5 | Offsets accepted: largest pad offset 0.195 mm (U3), part mean 0.050 mm (U1); LN names a U1 exception limit of 0.06 against nominal 0.05 | Pad shape differences, not placement (FB l.121; CF l.94-95). The reason for the 0.06 limit is not in the logs. |
| 5 | registration.log l.12; LN l.5, l.16 | JLCPCB's pad 5 of U5 has no board pad | Sensirion advises against exposed centre copper (LN l.5; CF l.56). |
| 6 | checkfab.log l.10 | Default run: JLCPCB's footprints not laid over the placements | jlc folder empty; fetch_jlc.py refused with HTTP 403 (fetch.log l.2). |
| 7 | checkfab-drawings.log l.11-48 | 33 FAIL "footprint is not in the folder, not compared"; "33 problem(s) in the order files" | Missing record files in that run; later runs with all records pass (checkfab-fresh, checkfab-validated). |
| 8 | fab.log l.47 | Placement corrected for JLCPCB's footprints on D6, J1, J5, Q1, SW1, SW2, U1, U2, U3, U4, U11, U16 | Library origin and rotation differences (LN l.16: defaults miss terminals on these parts). |
| 9 | pcb.log l.1; fab.log l.1 | 133 DRC warnings lib_footprint_issues, not treated as failures | Footprint library not in this PC's configuration (message text; CL l.188). TR l.27: library equivalence therefore open (K58). |
| 10 | schematic.log l.1 | 385 ERC warnings "not counted" | "A library is not configured on this PC" (log). |
| 11 | CL l.146, l.188; CC l.16; TR l.27 | Two DRC warnings: J1 silkscreen cut by the board edge | J1's intentional overhang; the fab clips them (CL C9). Not shown in pcb.log, which lists 133 warnings only. |
| 12 | CL l.188; TR l.173 | No DRC exclusions in the project. Rule classes ignored: courtyard, footprint type, track centred on via, tuning profile. Local limits: plated hole 0.28 mm, J1 peg 0.2 mm | None stated for the ignored classes ("none that matters for copper", CL). |
| 13 | TR l.27 | Conditional hole-clearance rules in climasense.kicad_dru skipped by the analyser plugin | Plugin limitation; native KiCad reports are named as the evidence (K58). |
| 14 | order.txt l.7; CL l.114-118 | J1 shell annular ring 0.20 mm against JLCPCB's 0.25 recommended (0.18 minimum) | Kept on purpose, wider than the drawing's 0.15 mm; tracks pass between the legs (K02). |
| 15 | schematic.log l.3 | U6 has 14 pads without a symbol pin, left unconnected | Maker's do-not-connect pads (CC l.122; TR l.95). |
| 16 | route.log | 9 silkscreen shapes of the project's own footprints left on a via | None stated (list in build/climasense.silk-vias.txt, not in evidence). |
| 17 | stored-repro.log l.1-14 | Stored and rebuilt board and Gerbers differ as text | Physically equal by films1.log; UUID and object order (LN l.4). |
| 18 | LN l.9 | Fuse test: "the documented exception names only T3"; T6 and T7 are outside it | Test-procedure exception, not a check_fab or DRC item; listed for completeness. |

Short names for the tables below: (a number after "L" is a line)

| Short name | File |
|---|---|
| A | findings/2976967543861b45.md (footprints A) |
| B | findings/b2fa28de7510b27d.md (footprints B) |
| BOM | findings/32cef5cc4203f588.md (bill of materials review) |
| CIR | findings/8c22646bca64eef8.md (circuit review) |
| LAY | findings/0e2856033d028161.md (layout review) |
| PM | findings/a0e6c155b195a3c6.md (pre-mortem) |
| VL, VE, VF, VR, VA | findings/verify-landings-01.md, verify-electrical-01.md, verify-failures-01.md, verify-routing-01.md, verify-assembly-01.md |
| notes | evidence/lead-notes.md |
| stock | evidence/stock.csv (JLCPCB snapshot 2026-12-19) |
| supplier | evidence/supplier-final.tsv |
| docs | evidence/documents.tsv |
| src-* | datasheets/sources-*.md |

"L" followed by a number is a line of the named file. "AR" is the stencil area ratio at 0.10 mm.

## Footprints, one row per part type

"Max offset" is the largest distance between a JLCPCB library pad and the board pad after the placement file's centre and rotation, from A's inventory table (A L104–216).

| Part (references) | LCSC / maker number | Documents (revision) | Pinout and view | Lands, mask, paste against the maker | JLCPCB footprint (rotation / offset, check result) | Prior observations and limits | Verdict of A and B |
|---|---|---|---|---|---|---|---|
| ESD array (U1) | C1855726 / TPD2E2U06DCKR | TI SLLSEG9C, DCK0003A 4220745/F (A L52); docs: tpd2e2u06, 23 pp | Top view. 1 USB_DN, 2 USB_DP, 3 GND (A L52) | Lands 0.95 × 0.40, span 2.20, pair 1.30: match. Mask +0.05, zero at pin 3. Paste 1:1 (A L52, B L82) | SC-70-3_L2.0-W1.3-P0.65-LS2.1-BL. CPL 180°. Max offset 0.150 mm, mean 0.050 (notes: nominal 0.05, exception 0.06). Rederived correct (A L94, B L120) | Pin 3 mask registration needs vendor control (A L52). Fresh library fetch refused, fresh positional check open (A L90). Order sentence on U1/U3 rotation (B F-09) | A: match. B: Right |
| Buck converter (U2) | C3032935 / TPS62932DRLR | TI TPS62932, DRL0008A 4224486/G (A L53); docs: 51 pp | Top view. 1 RT, 2 EN, 3 VIN, 4 GND, 5 SW, 6 BST, 7 SS, 8 FB | Lands 0.67 × 0.30, span 1.48, pitch 0.50: match. Mask +0.025. Paste 1:1. AR 1.07 (A) / 1.04 (B) | SMD-8_L2.1-W1.2-P0.50-LS1.6-BL. CPL 90°. Max offset 0.108 mm. Default angle wrong, corrected (notes). Rederived correct (B L120) | Library lands span 1.264 against maker 1.48; maker geometry kept (A L53) | A: match. B: Right |
| Sensor LDO (U3) | C5151474 / SGM2210-3.3XN5G/TR | A: SG Micro Oct 2025, TX00033.000. B: Dec 2021. PM: Rev B.2. docs: SGM2210-B2 (REV. B), 15 pp | Top view. 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT | A: lands 0.99 × 0.69, span 2.59, pitch 0.95: match the maker. B: "Generic SOT-23-5". Mask +0.05, zero at pin 2. Paste 1:1 | SOT-23-5_L2.9-W1.6-P0.95-LS2.8-BL. CPL 180°. Max offset 0.195 mm (next best angle 2.250, notes). Rederived correct (A L95, B L120) | Effective capacitance and start-up headroom not measured (A L54). Fresh positional check open (A L90). A asks for a pin-1 criterion in the order text (A L95); B F-09 | A: match to the maker drawing. B: Right, lands not compared with the maker |
| Wi-Fi module (U4) | C5366877 / ESP32-C6-WROOM-1-N8 | Espressif module datasheet v1.4 (A L55, B L84, docs) | Top view. All 28 pins and pad 29 compared with the netlist (B L84) | 28 lands 1.50 × 0.90, pitch 1.27, 17.50 wide, 3 × 3 ground pads 0.80 at 1.25: match. Mask zero. Paste 1:1 | WIRELM-SMD_ESP32-C6-WROOM-1 (37 pads). CPL 90°, origin shift (2.995, 0) must stay (A L55, VA). Max offset 0.000 | Library numbers ground pads 29–37. RF behaviour in the case not shown (A L55). Fresh positional check open (A L90) | A: match. B: Right |
| Humidity sensor (U5) | C5221601 / SHT45-AD1B-R2 | A: SHT4x v7.3. B: SHT4x v6.5. docs: v7.3, handling v9, design guide v2 | Transparent top view. 1 SDA, 2 SCL, 3 VDD, 4 GND | Lands 0.50 × 0.30, span 1.40, pitch 0.80: match. No centre pad, as the maker requires. Mask +0.05. Paste 1:1, AR 0.938 | DFN-4_L1.5-W1.5-P0.8-TL-EP (5 pads). CPL 0°. Max offset 0.023. Library pad 5 has no mate on purpose (notes, A L56, B L85) | Stand-off estimate 50–60 µm, lower edge of 50–75 µm; maker gives no stencil thickness (VL PFB3). Case bias unmeasured (A L56) | A: match. B: Right |
| CO2 sensor (U6) | C3659362 / SCD41-D-R1 | SCD4x v1.7 (A, B, docs), handling v2.0, design-in guide. CIR and VE cite v1.5 | Top view. 6/20/21 GND, 7 VDD, 19 VDDH, 9 SCL, 10 SDA, others isolated | Lands 1.50 × 0.80, pitch 1.25, centre 4.80: match. Mask 1.70 × 1.00 and 5.00: match. Paste 1.25 × 0.55 (AR 1.91); centre 4 × 1.80; pads 10/11 shifted 0.05 | SENSOR-SMD_SCD41-D-R1 (21 pads). CPL 270°. Max offset 0.000 | Paste to relief centre: 0.574 mm (A L23), 0.575 (VL), 0.80 mm (VA). Track 0.035 mm outside keep-free (B F-07). Peak 240 ±5 °C against cap 245 °C (A L23, VA PAB2). BOM L277 reads AR 0.55 at pad 1; pads.txt and A give 1.91–1.92 | A: match, process evidence open (B2). B: Right, departure explained |
| VOC/NOx sensor (U7) | C3659325 / SGP41-D-R4 | SGP41 v1.0, SGPxx handling (A L27, docs) | Transparent top view. 1 VDD via RC, 2 GND, 3 SDA, 4 GND, 5 VDDH, 6 SCL, pad GND | Lands 0.55 × 0.40, span 2.30, pad 1.25 × 1.70: match. Mask +0.05. Paste 0.605 × 0.455 and 1.197 × 1.647, same volume as the maker's 0.125 mm example. AR 1.33 (A) / 1.30 (B) | DFN-6_L2.4-W2.4-P0.80-TL-EP (7 pads). CPL 0°. Max offset 0.013 | Stand-off after reflow open (A L27) | A: match, stand-off open (B3). B: Right, departure explained |
| Pressure sensor (U8) | C5362283 / BMP581 | Bosch BST-BMP581-DS004-13, BMP5xy HS000 (A L21, docs) | Top view (maker figures are bottom views, mirrored). 1 VDDIO, 2 SCL, 3 GND, 4 SDA, 5 SDO high, 6 CSB high, 7 INT to GND, 8/9 GND, 10 VDD | Lands 0.325 × 0.300, pitch 0.50, span 1.525: match. One 2.30 × 2.30 mask opening (maker example 2.20). Paste 1:1, AR 0.780 (lowest on the board) | LGA-10_L2.0-W2.0-P0.50-TL_BMP581. CPL 0°. Max offset 0.018 | Solder height: A leaves it open (≥25 µm and ≥50 µm targets); B estimates ≈37–50 µm; VL 30–50 µm; VA 30–58 µm. Mask 2.30 against 2.20 (B F-05). Light port note (notes) | A: match, height evidence open (B1). B: Right, see F-05 |
| Microphone (U11) | C5656610 / ICS-43434 | TDK DS-000069 v1.2, AN-100, AN-1003 (A L29, docs) | Maker figure terminal side down, rotated 180° into board view. 1 WS, 2 LR to GND, 3 GND ring, 4 SCK, 5 VDD, 6 SD | Lands 0.600 × 0.522, ring Ø1.025/Ø1.625, hole 0.50 unplated: match. Mask +0.05. Paste 0.439 × 0.361 (AR 0.990) and four ring sectors (AR 0.921) | MIC-SMD_6P-L3.5-W2.7-P0.90-BL (9 pads). CPL 270°. Max offset 0.001. Ring regions 96.7–99.8 % inside the annulus (notes). Library drill 0.40 against maker 0.50 (A L29) | Stencil basis: A cites AN-100 at 0.075 mm; B F-06 says thickness unknown; VL and VA call the AN-100 basis unverified. Ring gaps 0.342 against maker 0.10 (VL PFB4). Fresh positional check open (A L90) | A: match, paste registration open (B4). B: Right, see F-06 |
| Light sensor (U12) | C3678616 / VEML6031X00 | Vishay 80007 Rev 1.4, 80201 Rev 08 (A L61, docs) | Top view. 1 GND, 2 SDA, 3 INT open, 4 GND, 5 SCL, 6 VDD | Side lands 0.79 × 0.85, pitch 1.20, gap 1.50; centre pads gap 1.28: match. Mask +0.05. Paste 1:1, AR 2.05 | SENSOR-SMD_VEML6031X00. CPL 0°. Max offset 0.000 | 180° placement risk (B F-08). Note 80201 text "VDD (pin 4)" is a maker text error (VA PGB5). Optical response in the case not shown (A L61) | A: match. B: Right, see F-08 |
| Load switches (U13, U14) | C128401 / TPS25200DRVR | TI TPS25200, DRV0006A 4222173/D, SLUA271 (A L31). A calls it Rev F; docs: 31 pp | Top view. 1 OUT, 2 ILIM, 3 FAULT open, 4 EN, 5 GND, 6 IN, pad GND | Lands 0.45 × 0.30, pitch 0.65, span 1.95, pad 1.00 × 1.60: match. Mask +0.05. Paste 0.495 × 0.345; pad 2 × 1.00 × 0.70 (87–88 % area, 80 % of example volume). AR 1.07 (A) / 1.02 (B) | WSON-6_L2.0-W2.0-P0.65-TL-EP (7 pads). CPL 270° (U13), 180° (U14). Max offset 0.053 | Pad paste volume below the maker example (A L31) | A: match, normal assembly margin (B5). B: Right, departure explained |
| Input eFuse (U15) | C2864845 / TPS259474LRPWR | TI TPS25947 Rev C (SLVSFC9C), RPW0010A, SLUA715 (A L33, B L78); docs: 75 pp | Top view. 1 EN/UVLO, 2 OVLO, 3 PG, 4 PGTH, 5 IN, 6 OUT, 7 dVdt, 8 GND, 9 ILM, 10 ITIMER open | Maker example copied: corner pads 0.60 × 0.65 L-shape, pins 5/6 0.30 × 2.40 with two 0.28 × 1.06 windows. Mask +0.025, dams 0.15. AR 0.916 lowest (A) / 0.88 (B) | VQFN-10_L2.0-W2.0-P0.45-TL. CPL 0°. Max offset 0.200 (library square pads against L-shape; notes: overlap .227–.232 of .255 mm²) | Order's preserve-paste list does not name U15; check VBUS to +5V for a bridge before power (A L33). Latch-off variant (B F-10) | A: match (B6). B: Right |
| Supervisor (U16) | C5218924 / TLV803EA30DBZR | TI SLVSES2J, DBZ0003A 4214838/F (A L64); docs: tlv803e, 52 pp | Top view. 1 GND, 2 RESET to EN, 3 VDD | Lands 0.60 × 1.30, span 2.10, pitch 0.95: match. Mask +0.07 (maker maximum). Paste 1:1, AR 2.09 | SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR. CPL 90°. Max offset 0.050. Rederived correct (B L120) | none left open in the files | A: match. B: Right |
| USB-C socket (J1) | C165948 / TYPE-C-31-M-12 | A: HRO Rev A drawing via the JLCPCB part page. B: not obtained. docs: HRO-revA.pdf skipped | Component-side row order checked against the drawing (A L38). B: by the JLCPCB pad map only | A: contacts 0.30/0.60 wide, 1.14 long, pegs 5.78 apart, shell slots 0.60 × 1.40/1.70: match. Mask zero. Paste on 12 signal lands only (AR 1.22–1.23 A / 1.19 B); none on the four shell legs. Shell rings 0.20 against drawing 0.15 | USB-C_SMD-TYPE-C-31-M-12_1 (16 pads). CPL 0° at (133.050, −89.406). Signal lands 0.198 mm off (library lands 1.30 long); pegs and shell mean 0.010, max 0.031 (notes). Peg datum kept | Shell legs have no paste (A A1, B F-04). VL PFB1: add four paste apertures and a remark. VA PGB3: leave the choice to the assembler. Product page height 3.16 against drawing 3.26 (A L38). Ring 0.20 against JLCPCB 0.25 recommended / 0.18 minimum (LAY B5) | A: lands match; shell attachment is the release issue (A1). B: lands unverifiable (F-01) |
| Display connector (J5) | C3249999 / KH-FPC0.5-H2.0SMT-24P-QCHF | Kinghelm drawing 8.01A0-C: Rev L (A, VA), "rev. M" (VL; docs file Kinghelm-M.pdf, 2 pp). GDEY0213B74 specification | Top view. Pin 1 at y 22.50 (A, B); VL reads 22.55. Dual contact | Contacts 0.25 × 1.30, pitch 0.50, anchors 1.60 × 2.80: match. Mask +0.05 (dams 0.15), anchors zero. Paste 1:1, AR 1.05 | FPC-SMD_24P-P0.50_KH-FPC0.5-H2.0SMT-24P-QCHF (26 pads). CPL 90° at (165.125, −76.750). Max offset 0.010 | Tail stiffener 0.30 ±0.03 against connector 0.30 ±0.02 (A, B, VL, VA; PM quoted ±0.03 for the connector, corrected by VF). Tail order rests on one drawing assumption and little slack (B F-03). Fresh positional check open (A L90) | A: match. B: Right |
| Radar header (J6, hand fitted, not assembled) | none / HLK-LD2412 or HLK-LD2410S | LD2412 V1.01 and LD2410S v1.04 (A, docs). B: LD2410S V1.2; LD2412 not obtained | Pads 1 TX, 2 RX, 3 GND, 4 3V3 unused, 5 OUT unused, 6 GND, 7 +5V; 8 3V3, 9 GND, 10 TX, 11 RX, 12 unused (A L46) | Twelve 1.10 mm holes, 1.70 mm lands, 2.54 pitch. No paste | not placed by JLCPCB | LD2412 pin order: A maps it from the manual; B could not verify (F-02); VE confirms antenna out | A: both options mapped. B: LD2410S right, LD2412 unverified |
| Side switches (SW1, SW2) | C127481 / SKRTLBE010 | Alps SKRT catalogue drawing No. 2, KRT-701 (A L44, docs) | Top view. Outer terminals common to GND, centre is EN or BOOT | Pads 0.75 / 0.60 / 0.75 × 1.80, anchors 1.30 × 0.90: match. Mask zero. Paste 1:1, AR 2.25–2.66 | KEY-SMD_SKRTLAE010-1 (5 pads). CPL 180°. Max offset 0.040 (notes: mean .0771 before, .00905 after correction) | Actuation with the real case tab not shown (A L44) | A: match. B: Right |
| RGB LED (D1) | C264519 / 19-337/R6GHBHC-A01/2T | Everlight DSE-0002657 Rev 4 (A, docs, 13 pp). src-interfaces lists Rev 8 (13-May-2020) as newer | Top view. 1 blue K, 2 red K, 3 green K, 4/5/6 anodes to +3V3 | Corner pads 0.55 × 0.40, centre 0.70 × 0.50: match. Mask +0.05. Paste 1:1, AR 1.16 and 1.46 | LED-ARRAY-SMD_6P-L1.6-W1.6-TL. CPL 270°. Max offset 0.025 | Pad numbers follow JLCPCB, positions agree (B L91). Brightness in the case not shown (A L71) | A: match. B: Right |
| Schottky diodes (D2–D5) | C82046 / MBR0530T1G | onsemi MBR0530T1-D Rev 9, case 98ASB42927B Issue H (A L72, docs) | Pad 1 cathode | A: lands 0.91 × 1.22, span 3.27: match the maker. B: "Generic". Mask +0.05. Paste 1:1, AR about 2.75 | SOD-123_L2.7-W1.6-LS3.7-RD-1. CPL 270°, 180°, 180°, 90°. Max offset 0.065 | none left open in the files | A: match. B: Right, lands not compared with the maker |
| OR-ing diode (D6) | C50603 / PMEG3050EP,115 | A: Nexperia PMEG3050EP Rev 2023-01-01, Figs. 14–16. B: outline not obtained. docs: 12 pp | Cathode pad 1 to +5V, anode to +3V3 | A: lands 1.40 × 2.10, span 4.40: match. Mask transverse 2.30 against drawing 2.50. Mask +0.10. Paste 1.20 × 1.90, AR 3.68 | SOD-128_L3.7-W2.5-LS4.7-RD. CPL 90°. Max offset 0.000. Default angle wrong, corrected (notes); rederived correct (B L120) | Mask opening differs from the drawing (A L73) | A: match except mask width. B: rotation right, land unverified |
| Display MOSFET (Q1) | C469327 / SI1308EDL-T1-GE3 | Vishay 63399 Rev C, AN826, AN813 (A L74, docs) | Top view. 1 G, 2 S, 3 D | A: lands 0.648 × 0.559, span 1.790: match AN826. B: "Generic". Mask +0.05. Paste 1:1, AR 1.50 | SOT-323_L2.0-W1.3-P1.30-LS2.1-BR. CPL 0°. Max offset 0.099. Rederived correct (B L120) | none left open in the files | A: match. B: Right, lands not compared with the maker |
| Buck inductor (L1) | C3151182 / XAL4020-222MEC | Coilcraft doc 806-4, 25-Feb-2026 (A L76); docs: XAL4000, 4 pp | Pad 1 switch node, pad 2 +3V3; not polarised | A: lands 0.98 × 3.40, span 2.37: match. Paste 1:1, AR 3.80 | IND-SMD_L4.0-W4.0-A. CPL 90°. Max offset 0.015 | Stripe toward the switch node is a maker preference (A L76) | A: match. B: not checked against the maker |
| Display inductor (L2) | C54731 / SWPA4030S470MT | A: Sunlord Rev 2025-05-08. docs: SWPA4030S Rev.11. B: not obtained | Not polarised | A: lands, gap 1.90, 1.10 × 3.70, span 4.10: match. Paste 1:1, AR 4.38 | IND-SMD_L4.0-W4.0_SLS3DXX. CPL 0°. Max offset 0.024 | none left open in the files | A: match. B: not checked against the maker |
| Display fuse (F1) | C210355 / MF-FSMF010X-2 | Bourns MF-FSMF (notes: Rev K; BOM: rev K 09/26; docs: Bourns-MF-FSMF.pdf unavailable after a 403, cache used) | Not polarised. Pad 1 +3V3, pad 2 EPD_3V3F | Board: pads 0.70 × 1.00, centres 1.70, gap 1.00, outer 2.40. A L75 and notes: maker land 0.70 × 1.00 with 1.00 gap, match. VR PBB1: maker gap 0.70 and outer 2.70, board differs, priority B, inner edges in by 0.15 mm. Paste 1:1, AR 2.17 | F0603 (VR: library gap 0.70). CPL 270°. Max offset 0.097 | The two readings of the maker land drawing are not reconciled in the files | A: match. B: not checked against the maker. VR: land pattern finding confirmed |
| Chip capacitors 0402 / 0603 / 0805 (C1–C47 as fitted) | see section 2 / Samsung CL series | Samsung application manual via the JLCPCB page (A L78) | Not polarised | 0402 lands 0.53–0.54 × 0.55–0.60; 0603 0.76–0.79 × 0.85–1.00; 0805 0.95 × 1.35. Some pads wider than the body; A calls it a process margin. Mask +0.05, zero at C6 pad 1. AR above 1 | C0402 / C0603 / C0805. Max offsets 0.045–0.060, 0.020–0.055, 0.080–0.095. All placements pass (B L119) | Mask registration at C6 (A L78) | A: no mismatch. B: not checked against the maker |
| Chip resistors 0402 / 0603 / 0805 (R1–R47 as fitted) | see section 2 / UNI-ROYAL, RESI, Yageo, Vishay | UNI-ROYAL, RESI PTFR, Yageo RT/RC, Vishay CRCW-HP doc 20043 (A L79–80). Yageo mounting drawing not obtained by A | Not polarised | 0402 lands 0.45 × 0.50 on 0.95 centres; R18 0.90 × 0.80; R19/R45/R46 0.95 × 1.45, gap 1.00: match Vishay's reflow example. AR above 1 | R0402 / R0603 / R0805. Max offsets 0.042–0.092, 0.097, 0.025. All placements pass (B L119) | docs: hash changed for RC0603FR-071ML.pdf and crcwhpe3.pdf | A: no mismatch. B: not checked against the maker |

Further limits recorded in the files: A could not fetch fresh JLCPCB footprints (requests refused), so it used the supplied records (A L90). B did not fetch fresh footprints, the HRO drawing, the LD2412 manual, Bosch HSMI, TDK AN-100/1003, the Nexperia SOD128 outline, the Sunlord sheet or the Vishay note. docs marks "HASH CHANGED" for ESP32-C6-design.pdf and ESP32-C6-errata-v1.3.pdf.

## Bill of materials

Stock is the JLCPCB snapshot in stock: "presale / overseas" pieces against the need for two assembled boards plus the fixed loss. Marks in bold. Lifecycle and reflow cells name their source where sources differ.

| Line (references, value) | LCSC | Maker part | Stock 2026-12-19: JLC presale / overseas vs need (2 units + loss) | Class | Lifecycle | Temperature range | Reflow limit / MSL | Alternative named by a reviewer |
|---|---|---|---|---|---|---|---|---|
| C1,C2,C5,C35 22uF | C45783 | CL21A226MAQNNNE | 3,252,712 / 4,329,351 vs 12 (8+4) | basic | not established (sources file); no flag (BOM report) | -55..+85 C (X5R) | 260 C peak (Samsung catalogue Dec 2025 p.39); MSL 1 (JLCPCB record) | - |
| C3 10uF/25V | C96446 | CL10A106MA8NRNC | 3,628,986 / 4,883,645 vs 10 (2+8) | basic | not established (sources file); no flag (BOM report) | -55..+85 C (X5R) | 260 C peak (Samsung catalogue Dec 2025 p.39); MSL 1 (JLCPCB record) | - |
| C4,C9,C26,C42,C44,C45,C46,C47 4.7uF/50V | C98192 | CL21A475KBQNNNE | 365,023 / 471,244 vs 22 (16+6) | extended | not established (sources file); no flag (BOM report) | -55..+125 C X7R (sources-capacitors); X5R (BOM report L193, circuit L128) | 260 C peak (Samsung catalogue Dec 2025 p.39); MSL 1 (JLCPCB record) | Murata GRM21BR61H475KE51L |
| C6,C8,C10,C13,C14,C30,C31,C32,C38 100nF | C1525 | CL05B104KO5NNNC | 20,629,868 / 29,048,982 vs 33 (18+15) | basic | not established (sources file); no flag (BOM report) | -55..+125 C (X7R) | 260 C peak (Samsung catalogue Dec 2025 p.39); MSL 1 (JLCPCB record) | - |
| C7,C11,C12,C40,C41 1uF | C52923 | CL05A105KA5NQNC | 8,928,589 / 11,315,915 vs 22 (10+12) | basic | not established (sources file); no flag (BOM report) | -55..+85 C (X5R) | 260 C peak (Samsung catalogue Dec 2025 p.39); MSL 1 (JLCPCB record) | - |
| C17,C18,C19,C20,C21,C22,C23,C27,C28 1uF/50V | C15849 | CL10A105KB8NNNC | 9,711,947 / 12,912,442 vs 28 (18+10) | basic | not established (sources file); no flag (BOM report) | -55..+85 C, X5R by the A in the maker's code (one source file says X7R) | 260 C peak (Samsung catalogue Dec 2025 p.39); MSL 1 (JLCPCB record) | - |
| C24 2.2uF/50V | C913904 | CL10A225KB8NNNC | 412,992 / 514,276 vs 8 (2+6) | extended | not established (sources file); no flag (BOM report) | -55..+125 C X7R (sources-capacitors, circuit L128); X5R (BOM report L197) | 260 C peak (Samsung catalogue Dec 2025 p.39); MSL 1 (JLCPCB record) | Murata GRM188R61H225KE11D |
| C25 4.7uF/25V | C1779 | CL21A475KAQNNNE | 1,182,955 / 1,584,308 vs 12 (2+10) | basic | not established (sources file); no flag (BOM report) | -55..+85 C (X5R) | 260 C peak (Samsung catalogue Dec 2025 p.39); MSL 1 (JLCPCB record) | - |
| C34,C37 100nF/25V | C155422 | CL05B104KA5NNNC | 364,109 / 392,398 vs 18 (4+14) | extended | not established (sources file); no flag (BOM report) | -55..+125 C (X7R) | 260 C peak (Samsung catalogue Dec 2025 p.39); MSL 1 (JLCPCB record) | Murata GRM155R71E104KE14D |
| C39,C43 10nF | C318576 | CL05B103KA5NNNC | 118,404 / 122,344 vs 14 (4+10) | extended | not established (sources file); no flag (BOM report) | -55..+125 C (X7R) | 260 C peak (Samsung catalogue Dec 2025 p.39); MSL 1 (JLCPCB record) | Murata GRM155R71E103KA01D |
| D1 RGB LED | C264519 | 19-337/R6GHBHC-A01/2T | 10,308 / 11,859 vs 6 (2+4) | extended | normal (LCSC, BOM report) | -40..85 C (BOM report); not in sources file | 260 C 10 s, max 2 reflows; MSL not in datasheet; floor life 1 year (BOM report F4) | none confirmed |
| D2,D3,D4,D5 MBR0530 | C82046 | MBR0530T1G | 128,443 / 131,513 vs 10 (8+2) | extended | not established (sources file); no flag (BOM report) | Tj max 125 C, storage -65..+150 C | 260 C 10 s; MSL 1 (JLC record, not in datasheet) | MBR0530T3G; Diodes B0530W-7-F |
| D6 PMEG3050EP | C50603 | PMEG3050EP,115 | 15,626 / 15,922 vs 2 (2+0) | extended | not captured | not in the files (gap in sources-power; not checked in BOM report) | reflow limit not in the files; MSL 1 (JLC, BOM report) | Nexperia PMEG4050EP (to verify) |
| F1 PTC 0.10 A | C210355 | MF-FSMF010X-2 | 15,273 / 15,742 vs 6 (2+4) | extended | not established (sources file); no flag (BOM report) | -40..+85 C | peak 260 C (Bourns p.4); MSL 1 (JLC record) | Littelfuse 0603L010 (to verify); MF-FSMF020X if drop grows (BOM report F5) |
| J1 USB-C | C165948 | TYPE-C-31-M-12 | 242,773 / 259,056 vs 2 (2+0) | extended | normal (LCSC, BOM report) | -30..+80 C | 260 C 10 s board peak (HRO Rev A); product page 250 +-5 C 5 s (footprints A L17); MSL not published | none; any other needs footprint review |
| J5 FPC 24P | C3249999 | KH-FPC0.5-H2.0SMT-24P-QCHF | 944 / 946 vs 2 (2+0) **LOW (BOM report F2)** | extended | normal (LCSC, BOM report) | -40..+85 C | not stated by maker; MSL not stated | none confirmed (single source) |
| L1 2.2uH | C3151182 | XAL4020-222MEC | 9,092 / 9,670 vs 2 (2+0) | extended | not established (sources file); no flag (BOM report) | -40..125 C (BOM report); gap in sources-power | 3 x 40 s at 260 C; MSL 1 | Coilcraft XGL4020-222MEC (to verify) |
| L2 47uH | C54731 | SWPA4030S470MT | 18,313 / 18,605 vs 6 (2+4) | extended | not established (sources file); no flag (BOM report) | -40..+125 C incl. self-heating (sources-interfaces); not checked (BOM report) | reflow not in the files; MSL 1 (JLC record) | to verify (none named) |
| Q1 N-MOSFET | C469327 | SI1308EDL-T1-GE3 | 20,493 / 21,285 vs 4 (2+2) | extended | not established (sources file); no flag (BOM report) | Tj -55..+150 C | 260 C peak; MSL 1 (JLC record) | Vishay Si1304BDL-T1-GE3 (to verify) |
| R1,R2 5.1k | C25905 | 0402WGF5101TCE | 8,303,435 / 9,182,386 vs 19 (4+15) | basic | not established (sources file); no flag (BOM report) | -55..+155 C | MSL not stated; profile max 260 C (UNI V11 p.8) | - |
| R3 470R | C478872 | PTFR0402B470RP9 | 46,307 / 46,451 vs 4 (2+2) | extended | not established (sources file); no flag (BOM report) | -55..+155 C maker V8 p.2; LCSC lists -55..+125 C (unresolved, sources-resistors) | MSL not stated; peak 240-250 C <=10 s, two cycles (V8 p.6) | Yageo RT0402BRD07470RL |
| R4 150R | C2693064 | PTFR0402B150RP9 | 2,778 / 4,215 vs 4 (2+2) | extended | not established (sources file); no flag (BOM report) | -55..+155 C maker V8 p.2; LCSC lists -55..+125 C (unresolved, sources-resistors) | MSL not stated; peak 240-250 C <=10 s, two cycles (V8 p.6) | Yageo RT0402BRD07150RL |
| R6,R7,R8,R37 10k | C25744 | 0402WGF1002TCE | 24,911,976 / 30,930,349 vs 23 (8+15) | basic | not established (sources file); no flag (BOM report) | -55..+155 C | MSL not stated; profile max 260 C (UNI V11 p.8) | - |
| R9 330R | C25104 | 0402WGF3300TCE | 1,972,524 / 2,234,062 vs 12 (2+10) | basic | not established (sources file); no flag (BOM report) | -55..+155 C | MSL not stated; profile max 260 C (UNI V11 p.8) | - |
| R10,R11,R29,R30,R43,R47 100R | C25076 | 0402WGF1000TCE | 7,367,766 / 8,653,262 vs 27 (12+15) | basic | not established (sources file); no flag (BOM report) | -55..+155 C | MSL not stated; profile max 260 C (UNI V11 p.8) | - |
| R12,R13 2.2k | C25879 | 0402WGF2201TCE | 2,623,990 / 3,097,133 vs 14 (4+10) | basic | not established (sources file); no flag (BOM report) | -55..+155 C | MSL not stated; profile max 260 C (UNI V11 p.8) | - |
| R14 4.7R | C25121 | 0402WGF470KTCE | 155,440 / 177,568 vs 12 (2+10) | extended | not established (sources file); no flag (BOM report) | -55..+155 C | MSL not stated; profile max 260 C (UNI V11 p.8) | Yageo RC0402FR-074R7L |
| R15,R20,R21,R25,R26,R27 100k | C25741 | 0402WGF1003TCE | 10,083,809 / 12,238,816 vs 24 (12+12) | basic | not established (sources file); no flag (BOM report) | -55..+155 C | MSL not stated; profile max 260 C (UNI V11 p.8) | - |
| R18 1M | C105578 | RC0603FR-071ML | 3,113,239 / 3,205,621 vs 12 (2+10) | extended | not established (sources file); no flag (BOM report) | -55..+155 C | MSL 1 (RC V14 p.2); SnAgCu peak 260 C | Uniroyal 0603WAF1004T5E |
| R19 2.2R | C2078808 | CRCW08052R20FKEAHP | 10,889 / 12,562 vs 6 (2+4) | extended | not established (sources file); no flag (BOM report) | -55..+155 C | MSL not stated; no numeric profile (doc 20043 p.4, IEC 61760-1) | Panasonic ERJ-P06F2R20V |
| R22 4.7k | C25900 | 0402WGF4701TCE | 13,059,203 / 15,231,177 vs 12 (2+10) | basic | not established (sources file); no flag (BOM report) | -55..+155 C | MSL not stated; profile max 260 C (UNI V11 p.8) | - |
| R28,R32 330k | C25778 | 0402WGF3303TCE | 428,209 / 553,380 vs 14 (4+10) | extended | not established (sources file); no flag (BOM report) | -55..+155 C | MSL not stated; profile max 260 C (UNI V11 p.8) | Yageo RC0402FR-07330KL |
| R33 1M | C26083 | 0402WGF1004TCE | 2,697,582 / 3,276,564 vs 17 (2+15) | basic | not established (sources file); no flag (BOM report) | -55..+155 C | MSL not stated; profile max 260 C (UNI V11 p.8) | - |
| R34,R44 196k | C852585 | RT0402BRD07196KL | 13,699 / 13,781 vs 12 (4+8) | extended | not established (sources file); no flag (BOM report); cached record tag "Pre-ordered RLCs" (BOM report L16) | -55..+155 C | MSL 1; SnAgCu peak 260 C (RT V17 p.2, mount V10 p.7) | Panasonic ERA-2AEB1963X |
| R35 150k | C852538 | RT0402BRD07150KL | 7,901 / 11,113 vs 10 (2+8) | extended | not established (sources file); no flag (BOM report); cached record tag "Pre-ordered RLCs" (BOM report L16) | -55..+155 C | MSL 1; SnAgCu peak 260 C (RT V17 p.2, mount V10 p.7) | Panasonic ERA-2AEB154X |
| R36 43k | C8329 | 0402WGF4302TCE | 621,140 / 649,144 vs 14 (2+12) | extended | not established (sources file); no flag (BOM report) | -55..+155 C | MSL not stated; profile max 260 C (UNI V11 p.8) | Yageo RC0402FR-0743KL |
| R38 26.1k | C728557 | RT0402BRD0726K1L | 6,077 / 6,244 vs 10 (2+8) | extended | not established (sources file); no flag (BOM report) | -55..+155 C | MSL 1; SnAgCu peak 260 C (RT V17 p.2, mount V10 p.7) | Panasonic ERA-2AEB2612X |
| R39 10k | C190095 | RT0402BRD0710KL | 1,855,531 / 2,227,808 vs 14 (2+12) | extended | not established (sources file); no flag (BOM report) | -55..+155 C | MSL 1; SnAgCu peak 260 C (RT V17 p.2, mount V10 p.7) | Panasonic ERA-2AEB103X |
| R40 47k | C25792 | 0402WGF4702TCE | 3,438,315 / 3,980,255 vs 14 (2+12) | basic | not established (sources file); no flag (BOM report) | -55..+155 C | MSL not stated; profile max 260 C (UNI V11 p.8) | - |
| R41 33k | C25779 | 0402WGF3302TCE | 1,434,423 / 1,601,767 vs 12 (2+10) | basic | not established (sources file); no flag (BOM report) | -55..+155 C | MSL not stated; profile max 260 C (UNI V11 p.8) | - |
| R42 1.65k | C25869 | 0402WGF1651TCE | 11,772 / 11,799 vs 12 (2+10) | extended | not established (sources file); no flag (BOM report) | -55..+155 C | MSL not stated; profile max 260 C (UNI V11 p.8) | Yageo RC0402FR-071K65L |
| R45,R46 1R | C313850 | CRCW08051R00FKEAHP | 4,817 / 4,913 vs 6 (4+2) | extended | not established (sources file); no flag (BOM report); cached record tag "Pre-ordered RLCs" (BOM report L16) | -55..+155 C | MSL not stated; no numeric profile (doc 20043 p.4, IEC 61760-1) | Panasonic ERJ-P06F1R00V |
| SW1,SW2 side-push switch | C127481 | SKRTLBE010 | 0 / 247 vs 5 (4+1) **LOW (BOM report F2); status "check", presale 0** | extended | Alps "Standard"; LCSC normal | -40..+90 C (sources-modules, Alps page); -30..+85 C (BOM report L147, L243) | switch surface max 260 C, max two passes, no wash; MSL not stated | Alps SKRTLAE010 (same land; force to verify) |
| U1 ESD array | C1855726 | TPD2E2U06DCKR | 0 / 350 vs 4 (2+2) **LOW (BOM report F2); status "check", presale 0** | extended | **Active (TI, BOM report); "Not recommended for new" on an LCSC category result, unresolved (sources-power L22)** | -40..+125 C | Level-1-260C (BOM report); gap in sources-power | LCSC lists C2841386, C2841387, C445024 (unverified) |
| U2 buck | C3032935 | TPS62932DRLR | 12,202 / 12,304 vs 2 (2+0) | extended | Active | Tj -40..+150 C | MSL 1, 260 C | TPS62933DRLR (to verify) |
| U3 3.3 V LDO | C5151474 | SGM2210-3.3XN5G/TR | 2,376 / 5,624 vs 2 (2+0) | extended | normal (LCSC, BOM report); unresolved (sources-power) | -40..+125 C | reflow not in the files; MSL 1 (JLC, BOM report) | SGM2211-3.3XN5G/TR (LCSC suggestion, unverified) |
| U4 Wi-Fi module | C5366877 | ESP32-C6-WROOM-1-N8 | 250 / 2,076 vs 2 (2+0) | extended | normal (LCSC, BOM report) | -40..+85 C | 235-250 C peak, single reflow; MSL 3, 168 h | -N16 variant; not -N4 |
| U5 SHT45 | C5221601 | SHT45-AD1B-R2 | 241 / 4,170 vs 2 (2+0) | extended | not established | -40..+125 C | reflow unresolved (sources-sensors; BOM report: datasheet not retrieved); MSL 1 (JLC, BOM report) | SHT45-AD1B-R3 (reel size) |
| U6 SCD41 | C3659362 | SCD41-D-R1 | 52 / 237 vs 2 (2+0) **LOW (BOM report F2)** | extended | not established | -10..+60 C | 245 C <30 s, <60 s above 220 C, one reflow; MSL 1 (DS v1.7 par. 4.4); JLC record says MSL 3; sources-sensors: unresolved | SCD41-D-R2 (reel size); SCD40 not equivalent |
| U7 SGP41 | C3659325 | SGP41-D-R4 | 545 / 1,366 vs 2 (2+0) | extended | not established | -10..+50 C recommended, -20..+55 C absolute | 245 C up to 30 s (DS v1.0 p.19: BOM report, verifiers); 260 C peak (DS v1.0 p.16: sources-sensors); MSL 1 | none (only orderable) |
| U8 BMP581 | C5362283 | BMP581 | 16,723 / 17,028 vs 2 (2+0) | extended | normal (LCSC, BOM report) | -40..+85 C | 260 C peak (DS p.69: sources-sensors); "peak not given numerically" (verify-landings L230); tested 3 reflows; MSL 1 | none confirmed |
| U11 I2S microphone | C5656610 | ICS-43434 | 4,708 / 5,018 vs 2 (2+0) | extended | **EOL on TDK page (sources-sensors L48, circuit L125, pre-mortem L47); not verified by verify-landings L203; LCSC normal (BOM report)** | -40..+85 C | 260 C peak, ramp <=1.25 C/s; MSL 1 (DS p.4: sources-sensors; JLC: BOM report; "no MSL statement in datasheet": verify-landings L175) | none; TDK T5848 rejected, 1.62-1.98 V supply (verify-landings L204) |
| U12 light sensor | C3678616 | VEML6031X00 | 3,103 / 3,108 vs 2 (2+0) | extended | normal (LCSC, BOM report) | -40..+110 C | 260 C; MSL 2a, 4 weeks floor life; JLC record says MSL 3 | LCSC lists C17259818 (unverified) |
| U13,U14 load switch | C128401 | TPS25200DRVR | 9,417 / 10,180 vs 4 (4+0) | extended | Active | -40..+125 C (Tj) | Level-2-260C-1 year | TPS25200DRVT (reel size) |
| U15 eFuse | C2864845 | TPS259474LRPWR | 6,163 / 6,453 vs 2 (2+0) | extended | Active | -40..+125 C | MSL 2, 260 C, 1 year | TPS259474ARPWR (auto-retry; BOM report F1) |
| U16 3.0 V supervisor | C5218924 | TLV803EA30DBZR | 7,946 / 9,138 vs 2 (2+0) | extended | Active | -40..+125 C | reflow not in the files; MSL 1 (JLC, BOM report) | none needed |

Notes on section 2:

- Low stock named in BOM F2 (L72–85): U6 237, SW1/SW2 247, U1 350, J5 946. stock shows presale 0 and status "check" for C127481 and C1855726; notes says the overseas counts (247 and 350) are "not allocation".
- Pre-order: BOM L185 says no line carries a pre-sale flag at JLCPCB. BOM L16 says cached records tag C852538, C852585 and C313850 "Pre-ordered RLCs". BOM L275 says the meaning of the presale number is unknown.
- Stock counts differ by source. Examples: U16 9,138 (stock) against 12.1k (BOM); U3 2,376 / 5,624 (stock) against LCSC 543 or out of stock (src-power); L2 18,605 (stock) against 34,290 (src-interfaces, stale crawl); SW1/SW2 247 (stock) against LCSC 1,580 (src-modules) and LCSC 0 (BOM); U6 52 / 237 (stock) against "null" (src-sensors).
- BOM L276 says no NRND or EOL flag was found on any line. src-sensors, CIR L125 and PM L47 say TDK marks ICS-43434 end of life; VL L203 could not verify it. src-power L22 reports "Not recommended for new" for U1 on one LCSC result.
- R14 (C25121) is 4.7 Ω; the maker part suffix reads "470K" (BOM F8).

## Power budget and current paths

"Kind" says whether the number is a maker guarantee (datasheet limit), a calculation by the reviewer, or an assumption.

### Source limits and protection thresholds

| Item | Value | Limiting part | Kind | Source |
|---|---|---|---|---|
| Allowed sources | 3 A USB-C with either radar or none; 1.5 A USB-C with no radar; USB-A ≥2 A after configuration | source | assumption (project context) | clean/CONTEXT.md |
| Source detection windows on CC_SENSE | 0.125–0.321 V default, 0.357–0.600 V 1.5 A, 0.666–1.043 V 3 A; firmware windows 0.108–0.328, 0.338–0.621, 0.630–1.078 V | R1/R2 and ADC | calculation | CIR L25. PM L27 gives healthy 209 / 473 / 851 mV; PM L49–51 gives 165–287, 424–552, 770–985 mV |
| Reaction to source change | ≈15–35 ms against 60 ms allowed; not verified | firmware | calculation | CIR L27 |
| Input current limit | 1.80 / 2.028 / 2.20 A (min / typ / max) with R42 1.65 kΩ. BOM gives threshold 2.2 A and 2.02 A from the equation | U15 | maker guarantee with calculated resistor value | CIR L39, PM L61, LAY D8; BOM F1 |
| Fast trip | ≈3.6–4.4 A | U15 | calculation (estimate) | CIR L39 |
| Undervoltage lockout | rise 4.23–4.47 V, fall 3.84–4.08 V (PM: 4.229–4.465 / 3.843–4.078) | U15 with divider | calculation from maker limits | CIR L41, PM L57–59 |
| Overvoltage lockout | rise 6.16–6.60 V, fall 5.60–6.02 V (PM: 6.165–6.592 / 5.607–6.016); 0.66 V above 5.5 V. LAY L219: ≈6.4 V | U15 with R36/R37 | calculation from maker limits | CIR L41, PM L57–59, VE PCB1 |
| Power good | rise 4.26–4.43 V, fall 3.87–4.05 V. PM: 4.262–4.429 / 3.876–4.042. VF: 4.257–4.429 / 3.871–4.042 | U15 PGTH | calculation | CIR L41, PM L57–59, VF PMB3 |
| Buck enable | ≥1.67 V against 1.28 V threshold | U2 EN | calculation | CIR L41 |
| Cable drop | 0.25 Ω cable: ≈0.27 V at ≈1.06 A; 4.50 V at 1 A is 0.42 V above the highest UVLO fall | cable | assumption (cable resistance), calculation | CIR L142–150, VE PCB1 |
| Copper paths | J1 to U15: 38 mΩ, 23 mV at 0.6 A, 76 mV at 2.0 A. U15 to U2: 19 mΩ. U15 to U3 / U13: 41 / 55 mΩ. L1 to U4: 35 mΩ. U3 to U6: 72 / 98 mΩ (VR: 81 / 109 mΩ, loop ≈150 mΩ, ≈31 mV at 205 mA). CIR L11: +5V trunk ≈37 mΩ | PCB copper | calculation | LAY L59–68, VR PLB3, CIR L11 |
| Track current | 0.3 mm copper: 1.0 A at 10 K rise, 1.9 A at 45 K; normal input below 0.7 A | PCB copper | calculation | LAY L72 |

### Operating states and input current

| Configuration and state | Concurrent loads and duration | Input current | Source limit | Margin | Limiting part | Kind | Source |
|---|---|---|---|---|---|---|---|
| Attach and reset, any source | +5V bulk 36.9 µF charged at 0.20 V/ms for ≈25 ms, then buck charges the 3.3 V rail in 1.45 ms | 7.4 mA, then ≈83 mA; worst ≈0.18 A | 0.5 A default | not stated as a figure | U15 slew control | calculation | CIR L45, L142–150; VE PCB8 |
| ROM or restricted USB mode | module only | ≈53 mA | 0.5 A default | not in the files | source | calculation | CIR L142–150 |
| USB suspend | feedback divider alone 5.3 mA | above 2.5 mA suspend limit | 2.5 mA | cannot be met | R3/R4 divider | calculation | VE PCB7, CIR L53 |
| 1.5 A source, setup only | radio, no sensors or radar | ≈0.39 A | 1.5 A | not stated as a figure | source | calculation | CIR L142–150 |
| Headless (panel removed), no radar | radio transmit 0.405 A (maker 382 mA at 25 °C), sensor peak ≈213 mA | ≈0.61 A peak; typical 70–120 mA | 1.5 A or 3 A | not stated as a figure | U15 1.8 A minimum | calculation; radio current maker characterisation | CIR L134–138, L142–150 |
| Panel fitted, no radar, display refresh | as above plus display burst 0.10 A (illustrative); full refresh 3 s, partial 0.3 s; panel 10.5 mW ≈3.2 mA | ≈0.70 A | 1.5 A or 3 A | not stated as a figure | U15 | calculation; display burst is an assumption | CIR L86, L138, L142–150 |
| Panel and LD2412 (5 V radar) | plus radar at U13 maximum 0.353 A as proxy | ≈1.06 A stress | 3 A | not stated as a figure | U13, U15 | calculation | CIR L142–150 |
| Panel and LD2410S (3.3 V radar) | plus radar; stress with U14 at 0.458 A | ≈0.70 A; ≈1.14 A stress | 3 A | not stated as a figure | U14, U15 | calculation | CIR L142–150 |
| Pre-mortem load screen | 0.5 A module + 0.1 A display + 30 mA at 80 % efficiency and 4.5 V, plus 0.23 A sensors | ≈0.81 A; with radar ≈1.17–1.24 A | 1.5 A or 3 A | below U15 minimum 1.8 A | U15 | calculation | PM L65 |
| Out-of-regulation stress | all limits at maximum | ≈2.58 A | 3 A | exceeds U15 1.8–2.2 A | U15 | calculation | CIR L142–150 |
| Partial short on +5V | 5 Ω at 5 V | 1 A, 5 W | — | below U15 trip, not interrupted | U15 | calculation | CIR L102 |

### 3.3 V rail, sensors, radar

| Item | Value | Limiting part | Kind | Source |
|---|---|---|---|---|
| 3.3 V rail voltage | nominal 3.3067 V; static 3.235–3.378 V (CIR), 3.236–3.378 V (PM, VE); 3.269–3.340 V at 25 °C; maximum duty 83.2 % | U2, R3/R4 | calculation from maker limits | CIR L53, PM L63, VE PCB2 |
| Buck peak current | ripple ≈0.63 A p-p worst (PM: ≈0.425 A at 5 V); 2 A load gives 2.32 A peak; switch limit 2.8–4 A; L1 saturation 5.6 A typ | U2, L1 | calculation; limits are maker values | CIR L55, PM L63 |
| Sensor rail peak | ≈213 mA (SCD41 205 mA + SGP41 ≤5.52 mA + I2C ≈3 mA) against 300 mA rating; PM L65 uses 0.23 A; BOM L168: under 300 mA | U3 | calculation from maker maxima | CIR L63, L136; PM L67–77 |
| Sensor rail average | SCD41 18 mA periodic / 3.5 mA low power; duty 8.8 % / 1.7 %; rail average ≈25 mA | U3 | maker values, calculation | CIR L63, L136; VR PBB5 |
| LDO dissipation | 0.36 W at 5 V and 213 mA (≈61 °C rise if continuous); 0.47 W at 5.5 V; dropout 0.38 V | U3 | calculation | CIR L63 |
| SHT45 heater on | 60 mA typ / 100 mA max; with SCD41 205 mA gives 305 mA, above 300 mA. Heater is never commanded by firmware | U3 | maker values; state excluded by firmware | CIR L121, PM L73, VR PBB5 |
| SGP41 conditioning | 4.6 mA, peak 5.52 mA; cut off at 9.0 / 9.5 s | U3 | maker values | CIR L123, L175 |
| R14 shorted fault | R14 rating reached at 115 mA; 0.423 W at 300 mA; 1.42 W at 550 mA; 2.32 W at a held 3.3 V. LDO limit 550 mA min / 900 typ | R14, U3 | calculation | PM L33–39 |
| 5 V radar switch | limit 238 / 293 / 353 mA with 330 kΩ; LD2412 needs >200 mA supply (VE: 90 mA average, 191.7 mA measured maximum); BOM L43: ≈0.29 A | U13 | maker guarantee with calculated resistor value | CIR L70, PM L81–83, VE PCB3 |
| 3.3 V radar switch | limit 328 / 390 / 458 mA with 248.12 kΩ; LD2410S 0.04–0.6 mA average, 3.0–3.6 V; BOM L43: ≈0.39 A | U14 | maker guarantee with calculated resistor value | CIR L70, PM L81–83 |
| Radar switch on a full short | ≈1.9 W in U13, ≈1.5 W in U14 | U13, U14 | calculation | CIR L191 |
| Radar feed inrush | 22 µF charge ≈43 mA | U13, U14 | calculation | CIR L70 |
| I2C bus | 275 kHz, ≤159 pF, 1.5 mA sink | pull-ups R12/R13 | calculation | CIR L92 |
| LED current | 5.5 mA red, 18 mA green and blue (upper bound) | R9–R11 | calculation | CIR L112 |

### 3.3 V rail reset margin (U16)

| Quantity | Value | Kind | Source |
|---|---|---|---|
| Falling threshold | 3.08 V ±2 %: 3.018–3.142 V | maker guarantee | CIR L112, PM L63, VE PCB6, VF PMB3 |
| Rising (release) threshold | up to 3.189 V (CIR: ≈3.05–3.19 V; VR: ≈3.19 V, 3.20 V if the 2 % hysteresis line applies) | maker guarantee | CIR L112, PM L63, VR PLB6 |
| Reset delay | 200 ms (PM: 130–270 ms) | maker guarantee | CIR L112, PM L63 |
| Margin to release at the rail minimum | 47 mV at 3.236 V (−40 to 150 °C corner) | calculation | PM L63, VE L127–134, VF L172 |
| Margin to reset at the rail minimum | 94 mV (the finding VE verified had quoted 93 mV) | calculation | VE L127–134, VF L172 |
| Same margins, 0–85 °C corner (3.252 V) | 63 mV release, 110 mV reset | calculation | VF L172 |
| Same margins, VR's rail minimum (3.257 V, ≈3.25 V) | ≥≈50 mV release, ≥110 mV reset | calculation | VR L155 |
| At 25 °C (3.269 V) | 80 mV release | calculation | VE L127–134 |
| Nominal | 190 mV release (3.307 V against 3.117 V); 227 mV to reset | calculation | VE L127–134, VF L172 |
| Option named by the verifier | R3 487 Ω gives 3.397 V and 135 mV margin | calculation | VE L127–134 |
| CIR | gives the thresholds and rail range but no margin figure | — | CIR L53, L112 |

### Display fuse F1 and the display boost feed

| Quantity | Value | Kind | Source |
|---|---|---|---|
| Hold / trip current at 23 °C | 0.10 A / 0.30 A | maker guarantee | CIR L84, PM L85–89, BOM L123–129, notes |
| Hold current over temperature | 0.13 A at −40 °C, 0.12 at −20, 0.11 at 0, 0.10 at 23, 0.08 at 40, 0.07 at 50, 0.06 at 60, 0.05 at 70, 0.03 A at 85 °C. Each report quotes some of these points: CIR and PM 70 mA at 50 °C; A 80 mA at 40 °C and 60 mA at 60 °C; BOM 0.08 A at 40 °C and 0.03 A at 85 °C | maker guarantee (derating table) | VR L161–183; VE PCB4; CIR L84; A L42; BOM L123–129 |
| Resistance | 0.9–6.0 Ω | maker guarantee | CIR L84, PM L85–89, BOM |
| Time to trip | 1 s maximum at 0.5 A | maker guarantee | CIR L84, PM, BOM, notes |
| Tripped power | 0.5 W typical | maker value | PM L85–89, notes |
| Normal load | panel 10.5 mW ≈3.2 mA (notes: 3.5 mA typ at 3 V); drop under 20 mV at 3.2 mA; 6 Ω at average load costs ≈19 mV | calculation from maker values | CIR L86, VE PCB4, PM L85–89 |
| Drop during a pulse | 0.10 A: 90–600 mV; 0.20 A: 180–1200 mV | calculation; pulse size is an assumption | CIR L84 |
| Q1 shorted, current | PM and VF: 3.3 / (0.9…6 + 2.2) = 0.40–1.06 A. notes: 0.402–1.065 A. VE (with L2 0.445 Ω): 0.93 A at 0.9 Ω, 0.38 A at 6 Ω. VR: ≈0.85 A / ≈0.37 A. BOM: ≈1.2 A without F1, under 0.3 A with F1 | calculation | PM L85–89, VF L216–222, notes, VE PCB4, VR L161–183, BOM L123–129 |
| Q1 shorted, heat | R19 (2.2 Ω, 0.5 W): 0.356–2.493 W (notes); 0.35 W at 0.40 A (VF); 0.55 W at 0.5 A (CIR); 3 W without F1 and ≤0.2 W with F1 (BOM). Fuse: 0.87 W at 6 Ω (VE), ≈0.8 W (VR). After trip: ≈0.15 A, ≈0.5 W in F1, ≈50 mW in R19 | calculation | notes, VF, CIR L84, BOM, VE PCB4, VR |
| R19 pulse rating | ≈0.65 W for 1 s, 2.64 W for 50 ms (single pulse curve) | maker curve, read by the lead | notes |
| What F1 does not cover | F1 does not isolate J5 pins 15/16 (logic supply) | observation | PM L85–89 |
| Position | F1 at (58.8, 22.35), 1.2 mm / 2.5 mm from a printed foot | measurement on the board data | VF L216–222 |
| Stored energy | 37 µF at 5.5 V ≈0.56 mJ; 2 µF at 22 V 0.48 mJ | calculation | CIR L188–190 |

## Strapping pins and power-up states

The module's five strapping pins are GPIO4, GPIO5, GPIO8, GPIO9 and GPIO15 (CIR L110, LAY L191). The other rows are pins with a defined state during reset that the reports discuss.

| Pin (module pin, net) | What drives it during reset and boot | Level | Required level | Source |
|---|---|---|---|---|
| GPIO9 (pin 15, BOOT) — strap | R7 10 kΩ to +3V3; SW2 to GND when pressed | high; low with SW2 pressed | high for boot from flash; low (with GPIO8 high) for download | CIR L110, LAY L191 |
| GPIO8 (pin 10, EPD_RST) — strap | R8 10 kΩ to +3V3; display reset input | high | high when GPIO9 is low for download; no requirement when GPIO9 is high | CIR L110, LAY L191 |
| GPIO15 (pin 23, EPD_SCK) — strap | nothing forced; display clock input only | not forced | none with default eFuses (USB JTAG stays selected); otherwise not in the files | CIR L110 |
| GPIO4 (pin 4, MIC_SCK) — strap | microphone clock line through 100 Ω; microphone unpowered at reset | not forced | not in the files (affects external debug timing only, CIR) | CIR L110, LAY L191 |
| GPIO5 (pin 5, MIC_SD) — strap | R25 100 kΩ pull-down behind 100 Ω (R47); microphone unpowered | weak low | not in the files (affects external debug timing only, CIR) | CIR L110, LAY L191, A L60 |
| EN (pin 3) | R6 10 kΩ to +3V3; U16 open-drain reset; SW1 to GND; no capacitor on EN | low until the rail passes ≈3.05–3.19 V and 200 ms elapse, then high | high to run | CIR L112, LAY L151, VE PCB6 |
| GPIO10 (pin 11, SENS_EN) | R21 100 kΩ to GND | ≈0.26 V worst (VE: 2 µA leakage); at most 0.3 V (VF: 2 µA + 1 µA); PM: 0.2 V, up to +0.1 V from U3 | below 0.4 V for U3 off, below 0.6 V for U14 off | CIR L110, VE PCB3, VF L186, PM L81–83 |
| GPIO3 (pin 26, RADAR_EN) | R15 100 kΩ to GND | 0.2 V worst (2 µA across R15) | low for U13 off | CIR L110, VF L201, PM L81–83 |
| GPIO2 (pin 27, BOARD_ID) | R22 4.7 kΩ to GND against the internal ≈45 kΩ pull-up | ≈0.31 V (≈0.095 × VDD) | below 0.25 × VDD to read revision 2.0. Not a strapping pin (VF L81) | CIR L110, VE L135, PM L23, VF L80–81 |
| GPIO17 (pin 24, EPD_CS; also RXD0) | R20 100 kΩ to +3V3 | high | high, so the panel ignores bus activity | CIR L110, VE L136 |
| GPIO16 (pin 25, EPD_DC; also TXD0) | module ROM may send UART output | toggles during ROM boot | none (CS is held high by R20) | CIR L110, VE L136 |
| GPIO6 (pin 6, EPD_BUSY) | display output; firmware waits up to 20 s for the panel | not in the files | not in the files | CIR L164 |
| GPIO12, GPIO13 (pins 13, 14, USB D−, D+) | USB host through U1; console is USB Serial/JTAG | not in the files | not in the files | CIR L108, VE L136 |
| GPIO18, GPIO19 (pins 16, 17, RADAR_RX, RADAR_TX) | radar module if fitted; radar supply is off at reset | not in the files | not in the files | CIR L108, L74; A L46 |
| U2 EN (BUCK_EN) | U15 power-good output | ≥1.67 V once the input is good | above 1.28 V | CIR L41 |
| Q1 gate (EPD_GDR) | R18 1 MΩ to GND; display driver pin | low | low keeps the boost switch off | clean/pads.txt L282–283, A L42 |

Pin map used: module pin to GPIO from CIR L108 and `clean/firmware/components/board/include/board/pins.h` (kPinsRev2_0); nets from clean/pads.txt L454–490. Default strap behaviour is cited by VE to the module datasheet p.12 (VE L136).

## Conflicts between sources

| Subject | Values | Files |
|---|---|---|
| F1 land pattern | maker gap 1.00 mm, board matches / maker gap 0.70 mm and outer 2.70 mm, board gap 1.00 and outer 2.40 | A L75 and notes / VR L161–183 |
| Reset margin | 47 mV release, 94 mV reset / ≈50 mV, ≥110 mV / 93 mV in the original finding | PM, VE, VF / VR / as quoted in VE |
| Q1 short current | 0.40–1.06 A / 0.38–0.93 A / 0.37–0.85 A / 1.2 A without F1 | PM, VF, notes / VE / VR / BOM |
| Capacitor dielectric of C98192, C15849, C913904 | X7R −55..+125 °C / X5R / X5R for C98192 only | src-capacitors / BOM / CIR |
| SKRTLBE010 temperature | −40..+90 °C / −30..+85 °C | src-modules / BOM |
| U7 reflow peak | 260 °C / 245 °C for 30 s | src-sensors / BOM, order.txt, VL |
| U8 reflow peak | 260 °C / not given numerically | src-sensors / VL |
| U6 moisture level | MSL 1 (maker) / MSL 3 (JLCPCB record) / unresolved | A, BOM / BOM / src-sensors |
| U12 moisture level | 2a (maker) / 3 (JLCPCB record) | src-sensors, VA / BOM |
| U11 moisture level | MSL 1 from datasheet p.4 / datasheet has no MSL statement | src-sensors / VL |
| U11 lifecycle | end of life / normal / not verified | src-sensors, CIR, PM / BOM / VL |
| U1 lifecycle | "Not recommended for new" on one LCSC result / Active at TI | src-power / BOM |
| Pre-order | no pre-sale flag on any line / "Pre-ordered RLCs" tag on three resistors / presale 0 on SW and U1 | BOM L185 / BOM L16 / stock |
| U6 area ratio | 0.55 at pad 1 / 1.91–1.92 | BOM L277 / A, clean/pads.txt |
| U6 paste to relief | 0.574–0.575 mm / 0.80 mm | A, VL / VA |
| J1 shell paste | add apertures in our paste layer / leave it to the assembler | VL / VA |
| J1 land check | compared with HRO Rev A, match / drawing not obtained | A / B |
| SENS_EN level in reset | 0.26 V / 0.3 V | VE / VF |
| Document revisions | SGM2210: Oct 2025 / Dec 2021 / Rev B.2. SHT4x: v7.3 / v6.5. SCD4x: v1.7 / v1.5. Kinghelm: Rev L / rev. M. Everlight: Rev 4 / Rev 8 newer | A / B / PM. A / B. A, B / CIR, VE. A, VA / VL. A, docs / src-interfaces |
| Power-good thresholds | 4.262 / 3.876 V lower bounds / 4.257 / 3.871 V | PM / VF |

- *A separate diode-mode test for a reversed D6 is needed.* Cold check P4 makes the same reading in resistance: positive on 5 V must read high. A reversed D6 reads low and stops the board, an inconclusive meter leaves it uncleared, and the stripe is checked first.
- *Measure the display's boost voltages during a refresh.* The bring-up forbids probing them; a slip can destroy the panel.
- *A lower current limit by another R42.* It would halve the heat but trips on the sensor supply's start-up current and leaves little for the radar.
- *C32 as 1 µF before the order.* The firmware change does more, and the part can be swapped later.

## Closed observations

| ID | Observation | Why it is closed |
|---|---|---|
| K34 | Hidden part names, one 0.10 mm outline, J1 legend cut by the edge | Pin-1 marks are present and checked in the placement preview |
| K35 | Stripe on L1 | Marks the winding start, no polarity |
| K38 | No extra mask opening at U1.3, U3.2 and C6.1 | Intended and stated in the remark |
| K50 | Wrong links in cached part records; R14's code reads like 470 kΩ | It is 4.7 Ω in the maker's code; cold check P7 reads it |
| K51, K53 | Passive table; 1 oz copper, C30's distance | No fault shown |
| K52 | Net class names, track widths, entries | DRC clean, no limit broken |
| K54 | Close courtyards, J1's height | Placeable; height is a case check |
| K57 | Sleep current | No sleep mode, powered from the wall |
| K58 | Conditional rules skipped by a plugin | KiCad's own DRC ran them |
| K59 | No fiducials on the board | JLCPCB puts them on the rails |

## Independent analyses (kicad-happy)

Run on 19 December on the reproduced files: schematic, PCB, cross analysis, thermal, parasitics, SPICE (21 benches, 16 pass, 5 for information), EMC, Gerbers, release gate. Register `analysis/findings.csv`, summary `analysis/TRIAGE.md`. The gate gave WARN with 10 passes and 2 warnings.

| Point | Settled |
|---|---|
| Two sensor heaters and the CO₂ peak would exceed U3 | The firmware never starts that heater (K21) |
| Reset margin 47 mV | K14 |
| No clamp on CC or VBUS; EMC score 20.5 of 100 | K25, K56 |
| U11 end of life | K06 |
| U15's upper threshold above U13's recommended maximum | Needs a faulty supply; U13 withstands 20 V |
| Missing CC2 resistor, 5 V on RADAR_EN, U15 read as a regulator, missing input capacitance, orphaned nets | False alarms of the tools |

Not covered: loop stability of the converter, EMC under load, U15 in the thermal tool. The distributor life-cycle audit did not run (makers' pages only).

## Not carried further

Checklist parts that no reviewer could show and why they do not hold the order:

- Hot plugging, load peaks, bus capacitance, radio and thermal behaviour: need a board.
- JLCPCB's real profile, order form, stencil and nozzle clearance: need an open order.
- Fit of case, bracket, ribbon and plug: need the parts; the plastic can be reprinted.
- IPC-2152 for track current: IPC-2221 was used, which is the more cautious of the two here. The narrowest supply path is far below its limit.
- Return gaps trace by trace, alignment of like parts: appearance or emissions, no functional fault found.
