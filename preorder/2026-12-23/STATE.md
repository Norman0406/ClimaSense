# Pre-order check 2026-12-23: state

- **Mode:** full. **Profile:** Balanced. No arguments were given. No base for a delta exists: the runs up to
  2026-12-19 have no folder in this repository.
- **Local main:** `<repo>`, `refs/heads/main`, start commit
  `95c2111fdc5f66b8de6a34a1a608e0729a1ca1fc` (level with origin/main after a fetch, working tree clean).
- **Lead:** claude-opus-5-6 at xhigh (effort read from T3's capabilities). Row "Opus 5.6" of `runtimes.md`:
  M1 `claude-opus-5-6`, M2 `claude-opus-5-5`, M3 Sonnet.
- **Launch:** T3 started the session in the worktree `t3-09144bda-ccf01a5dedd94270` (same commit). Repository
  commands run on the main checkout above.
- **Tools:** KiCad 10.0.8, Python 3.15.2, KiCad Python 3.11.5. Missing: ngspice, gerbv, build123d/uv in WSL (to confirm
  for the case script).
- **numba:** missing during the phase 1 route, which ran in plain Python. Installed afterwards by another session, not by this run:
  numba 0.68.1 and llvmlite 0.50.0 in KiCad's user site-packages, files dated 2026-12-23 20:34 (checked here: both import,
  KiCad's numpy 2.4.6 unchanged). Later routes use the compiled search of `router_fast.py`. The other session reports the same 1,347 tracks
  and vias as `repro/`; that is its claim, not evidence of this run. The closing route (phase 10) is compared in full with
  `compare_board.py`, pours and pads included.

## Agents

| Role | Requested model, effort | Launch | Reported | Result |
|---|---|---|---|---|
| Isolation probe M1 no. 1 | opus, max | Agent tool | claude-opus-5-6 | exposed: commit subjects (USB stencil, rejected doubts) and the memory index |
| Isolation probe M2 no. 1 | opus-5-5, max | Agent tool | (names itself the second reviewer model) | same exposure |
| Context check | sonnet, low | Agent tool, after settings change | - | no git status, memory index still there |
| Isolation probe M1 no. 2 | opus, max | Agent tool | - | memory index only (hint at placement rotations) |
| Isolation probe M2 no. 2 | opus-5-5, max | Agent tool | - | memory index only |
| Isolation probe M1 no. 3 | claude-opus-5-6, max | T3 delegate_task | - | clean |
| Isolation probe M2 no. 3 | claude-opus-5-5, max | T3 delegate_task | claude-opus-5-5 | clean |
| Source gatherers, six groups | claude-sonnet-5-6, medium | T3 delegate_task | - | done, `datasheets/sources-*.md` |
| Analysers and triage | claude-opus-5-6, high | T3 delegate_task | - | done, `analysis/TRIAGE.md`, `CORNERS.md`; saw `analysis/LEAD-NOTES.md`, so not used for any blind role |
| Planter | claude-opus-5-5, high | T3 delegate_task | - | six tests ready, key unread by the lead until the reports are locked |
| Blind circuit | claude-opus-5-5, max | T3 delegate_task ...d9b09c36 | | locked, `findings/blind-circuit.md` |
| Blind footprints-1 | claude-opus-5-5, max | T3 delegate_task ...f94c22c6 | | locked, `findings/blind-footprints-1.md` |
| Blind footprints-2 | claude-opus-5-6, max | T3 delegate_task ...4f34c227 | | locked, `findings/blind-footprints-2.md` |
| Blind assembly | claude-opus-5-6, high | T3 delegate_task ...a6c26c75 | | locked, `findings/blind-assembly.md` |
| Blind layout | claude-opus-5-5, high | T3 delegate_task ...1e679f69 | | locked, `findings/blind-layout.md` |
| Blind BOM | claude-opus-5-5, xhigh | T3 delegate_task ...c0827caa | | locked, `findings/blind-bom.md` |
| Pre-mortem | claude-opus-5-6, xhigh | T3 delegate_task ...a6c8ec09 | | locked, `findings/blind-pre-mortem.md` (unmodified copy) |
| Clean coverage circuit | claude-opus-5-5, max | T3 delegate_task ...135f8f52 | | locked, `findings/clean-circuit.md` |
| Clean coverage footprints | claude-opus-5-6, max | T3 delegate_task ...da5d6df3 | | locked, `findings/clean-footprints.md` |
| Clean coverage layout | claude-opus-5-5, high | T3 delegate_task ...8ec8b663 | | locked, `findings/clean-layout.md` |
| Clean coverage BOM | claude-opus-5-5, xhigh | T3 delegate_task ...2edbd5b8 | | locked, `findings/clean-bom.md`: no A, two B (F39, F44) |
| Claim extractor | claude-sonnet-5-6, high | T3 delegate_task ...b1b82a40 | | done: 193 claims (122 critical), 190 questions; `docs/research/`, history page and part of the firmware not read |
| Finding verifier, power and joints (finders M2) | claude-opus-5-6, high | T3 delegate_task ...dfb64f1f | | locked, `findings/verify-power.md` |
| Finding verifier, operation and mechanics (finders M1) | claude-opus-5-5, high | T3 delegate_task ...85299620 | | locked, `findings/verify-operation.md`. Deviation: it fetched one public usb.org index page with a browser-like User-Agent, against the rules; every later download used plain curl |
| Finding verifier, margins and antenna: F39, F44, F45, F49, F59, F64, F66 (finders M2) | claude-opus-5-6, high | T3 delegate_task, started 2026-12-24 | | locked, `findings/verify-margins.md` |
| Claim verifiers 01 (locked), 02 (locked; its first downloads sent a browser-like client string, disclosed), 03, 07 (locked), 08 (locked), 09, 10 | claude-opus-5-5, high | T3 delegate_task eb68e97b, fe320f49, 4160eac9, dbc94770, ec00be49, 7c0d7825, 708ad86f | | all locked, `findings/claims-verified-*.md`; copies in `calibration/copies.json` |
| Claim verifiers 04, 05, 06, 11, 12 | claude-opus-5-5, high | T3 delegate_task aeb24a8f, f98738bc, a3bd7470, 8596fde4, dd48ea73 | | all locked |
| Claim verifier 13 | claude-opus-5-5, high | T3 delegate_task c44addcf | | locked, `findings/claims-verified-13.md` |
| Finding verifiers electrical, case and joints | see `findings/LOCKED.md`, high | T3 delegate_task | | locked, `findings/verify-electrical.md`, `verify-case.md`, `verify-joints.md` |
| Finding verifier, sound, heat and update: F14, F52, F98, F101 to F104 | claude-opus-5-6, high | T3 delegate_task | | locked, `findings/verify-sound-heat.md` |
| Finding verifier, remarks, feedback joint, tab zones: F05 (new parts), F109, F110 | claude-opus-5-6, high | T3 delegate_task ...52c1b1b0 | | locked, `findings/verify-remarks.md` |
| Finding verifier, cold check across D6: F113 (finder: lead, M1) | claude-opus-5-5, high | T3 delegate_task ...d8bd085a | | locked, `findings/verify-d6-check.md` |

**Launch correction.** The Agent tool hands every subagent the git status of the session's start and the lead's
memory index. `.claude/settings.local.json` in the launching worktree (ignored by git) now sets
`includeGitInstructions` and `autoMemoryEnabled` to false; a session keeps its memory index, a fresh one does not.
So blind roles start as fresh sessions through T3's `delegate_task` in that worktree, not through the Agent tool of
`runtimes.md`. Remove the settings file at the end of the run.

## Phases

- [x] 0 Start
- [x] 1 Reproduce
- [x] 2 Sources and analysers
- [x] 3 Clean export and calibration
- [x] 4 Blind review (seven reports and four clean-coverage reports locked, calibration 6/6)
- [x] 5 Decision audit (193 claims, 122 critical, `findings/AUDIT.md`)
- [x] 6 Own pass (`analysis/CHECKLIST.md`)
- [x] 7 Verify findings, independent disposition review (coverage and resolutions in `analysis/DISPOSITIONS.md`)
- [x] 8 Fix rounds: no design hold, so no board change; text corrections T1 to T8 and T10 to T13 in five local commits, 95c2111..6a1b9c5 (the same change lines as `analysis/text-corrections.diff`)
- [ ] 9 Red team (round 1, on the changed remark and instructions, running)
- [ ] 10 Closing run (scripts done on 95c2111; `hardware/` and `firmware/` unchanged since; final export and both loss reviews running)
- [ ] 11 Prosecutor
- [ ] 12 Verdict and report

## Phase 1 notes

- Export: `git archive 95c2111` into `repro/`.
- `gen_footprints.py`: library equal to the committed one apart from line endings.
- Intended netlist built in memory from `gen_schematic.py`'s own functions (`evidence/scripts/expected_netlist.py`):
  142 parts, 69 nets, SHA-256 75c245eb..., equal to the cached file in main's `build/`.
- The schematic rendered in memory equals the committed one except the project name (rendered outside the project)
  and UUIDs: not edited by hand.
- `check_schematic.py`: exit 0, ERC 0, netlist matches, 142 footprints.
- `gen_pcb.py` full route, seed 1, plain Python: exit 0 in 551 s, 1074 segments, 273 vias, 150 footprints, 465 pads.
- `check_pcb.py --require-routed`: exit 0, 0 parity differences, 0 unrouted, 41 `lib_footprint_mismatch` warnings. `audit_pcb.py`: exit 0.
- `gen_fab.py`, `check_fab.py`: exit 0. J1's four stencil openings present. 55 part types, 111 parts.
- Board against the committed one: 0 differences. BOM (e453c253...) and CPL (02ffc2b3...) byte-identical. Gerbers equal by
  geometry (7 pour regions start at another vertex, copper XOR 0.0 mm2), drills equal. ZIP differs only in timestamps and that order.
- `fetch_jlc.py`: 403. Main's 55 records of today validated (number, title, pads) and used; three compared in the T3 browser, identical.
- Stock 2026-12-23 (`evidence/jlc-stock-2026-12-23.txt`): all 55 lines in stock. Lowest: U1 C1855726 27, U6 208, SW1/SW2 210, J5 946, U7 1332.

## Phase 2 and 3 notes

- Six source gatherers (claude-sonnet-5-6, medium) and one analyser agent (claude-opus-5-6, high) through T3 `delegate_task`.
  Finished: power, resistors, sensors, discretes, module-connectors, capacitors (all six groups), analysers (314 findings: 241 false alarms or statements, 11 real, 62 open; `analysis/TRIAGE.md`, `analysis/CORNERS.md`). Open points in `analysis/LEAD-NOTES.md`.
- Clean export built by `evidence/scripts/build_clean.py`, 271 files, manifest list SHA-256 fc715284...; redactions in
  `calibration/MANIFEST.md`. Six private copies under `blind/`, mapping in `calibration/copies.json`.
- Copies checked by count only (lead has not seen the faults): clean equals its manifest, all six copies differ, no leftovers.
  All file dates set to one time. Hashes with briefs in `calibration/copies.sha256`.
- Task ids of phase 4: prefix `node:delegated-task:command%3Amcp%3Ae3090595-bea0-4e37-9d88-6fd0a7c83662%3Adelegate-task%3A<uuid>`.
- **Redaction gap in the export.** Three explanatory schematic notes stayed in all copies (lines 8211, 8222, 8233 of the schematic: display
  reference circuit and its voltages, boot pins and board ID, I2C addresses). `calibration/MANIFEST.md` names only the nine removed. They are
  text of the candidate's own schematic, no review result and no test hint. The circuit reviewer reported them and treated them as claims
  to verify. Consequence: fix `build_clean.py` for every later export, and have the clean-coverage reviewer of the circuit check the display supply,
  the boot pins and the addresses from makers' documents on an export without these notes. State the gap in the report.
- All seven reports locked (`findings/LOCKED.md`), then the key was opened: 6 of 6 planted faults found by their assigned reviewers at the first attempt
  (`findings/CALIBRATION.md`). The candidate has none of them. Models confirmed by the runtime: circuit claude-opus-5-5, footprints-2 claude-opus-5-6.
- `clean-2/` (redaction gap closed, manifest list SHA-256 4caa288c...) serves every later copy. Clean-coverage copies made from it with
  `evidence/scripts/new_copy.py`; lock with `evidence/scripts/lock_report.py . clean-<area>`.
- Order now: clean-coverage reports, claim ledger, claim verifiers; meanwhile the lead's own pass (phase 6).

## Findings

`findings/AUDIT.md`: locked answers against the claims, batch by batch. `findings/FINDINGS.md`: F01 to F97, one row per cause. No priority A. Lead's checklist pass drafted in `analysis/CHECKLIST.md`; own measurements in `evidence/lead/`.
Lock a report with `evidence/scripts/lock_report.py . <role>`, then rename `blind-verify-*` and `blind-claims-*` to `verify-*` and `claims-verified-*`.

## Closing run, started early (2026-12-23 23:53)

`evidence/scripts/closing_run.sh` regenerates `95c2111` in `closing/` (logs in `evidence/closing/`, order in `summary.txt`). It counts for phase 10 only if no
later fix changes `hardware/`. The first `check_schematic` there failed only because the intended netlist was not built yet; built with `expected_netlist.py`,
repeated, exit 0 (`check_schematic.log`; the first try is `check_schematic-without-netlist.log`).
Result, all steps exit 0: route in 119 s with the compiled search; `compare_board.py` against `repro/` 0 differences in 2,975 items, so the compiled route equals the plain
Python one; BOM and CPL byte-identical to main; Gerbers equal by geometry (copper XOR 0.0 mm2, regions start at other vertices), drills equal, ZIP members equal the folder
(ZIP SHA-256 fade83a5..., another hash on every run); `check_fab.py` pass; `analyze_gerbers` exit 0; `fab_release_gate` 9 pass, 3 warnings, 0 fail as in phase 2.
Pictures: main's committed ones predate the J1 stencil openings (`evidence/closing/images-old-new.png`); copy the new ones from `closing/docs/images/rev-2.0/` with the final docs commit
(board-angle, board-bottom, board-top, designators, copper-top, copper-bottom).
Draft dispositions: `analysis/DISPOSITIONS.md` (not reviewed yet). Text corrections planned: J1 receipt check from the top side (F04), tab zones in the PCB remark (F05).

**Lead's mistake, repaired (2026-12-24 00:06).** The lead wrote its comparison as `findings/CLAIMS.md`; Windows does not tell that name from the locked `claims.md`, so the
ledger was overwritten. It was rebuilt with the extractor's own script and inputs from its scratch folder and has the recorded SHA-256 6fe0f3ba... again. The comparison is now
`findings/AUDIT.md`. `evidence/scripts/verify_locks.py` checks all locked files: all intact.

## Verification batches and late reports (2026-12-24)

Locked since: claims-03, claims-10, clean-footprints, clean-circuit (hashes in `findings/LOCKED.md`). All four coverage reports are in, no hold. clean-circuit rechecked the display supply, the boot pins and
the sensor addresses from maker documents on the export without the three notes, so the redaction gap of phase 4 is closed. `AUDIT.md` holds 141 rows (claims-05 and claims-09 included).
verify-margins locked: F39 rejected, F45, F59 and F66 stay B, F44, F49 and F64 C. 
verify-electrical locked: F51 and F78 rejected (F78, priority A by its finder, rested on SGM2210 revision A.3; M1 found the current B.2 without a hint), F74 to F76 stay B, F79 and F84 C.
verify-case locked: F82 rejected, F73, F80, F81 and F83 stay B, F69 and F72 C (a first copy with a wrong excerpt for F73 was deleted before any agent saw it).
verify-joints locked: F21, F90, F91, F94, F95 stay B, F15, F92, F93 C.
Deviations by agents: verify-operation fetched one usb.org page with a browser-like User-Agent; claims-02 and claims-03 used a browser-like client string for their first downloads;
claims-10 ran one text search in the repository's checkout and saw one firmware comment that equals its supplied files, nothing relies on it. clean-footprints: KiCad created and removed
a lock file in its own copy, no supplied file changed.

## Commits

None yet.

## Report draft (2026-12-24)

`analysis/draft/` holds the parts of the evidence page that do not depend on open checks: footprints, power, straps, parts list (`bom.md` from `evidence/scripts/bom_table.py`), analysers.
Still to write: roles, claims audit summary, checklist (from `analysis/CHECKLIST.md`), review quality, dispositions, order table.

claims-13 locked and recorded (audit 150 rows, findings F98 to F100, all firmware). `evidence/scripts/record_audit.py` merges audit rows, sources and findings.
claims-06 locked and recorded (audit 164 rows, findings F101 to F108).
verify-sound-heat (F14, F52, F98, F101 to F104; copy 5af234c7) started with M1 (claude-opus-5-6, high). Any new B from claims-11 and claims-12 gets one more M1 batch.

**Next steps.** (1) Lock and record claims-11, claims-12 and verify-sound-heat (last M1 batch for new B points of 11 and 12). (2) `python -X utf8 evidence/scripts/disposition_pack.py . disposition-1`
builds the input folder and brief of the disposition review (M2 claude-opus-5-5, high). (3) Text corrections, their own check, then a fresh export for both loss reviews.

claims-12 locked and recorded (audit 179 rows, findings F109, F110). Both go with the B points of claims-11 to the last M1 batch.

**Case script (phase 10).** `gen_case.py` cannot run here: no uv or build123d, and nothing may be installed. Its inputs are unchanged since the run on candidate `50e761d` (19 December):
no file under `hardware/case/` changed, all 150 positions and the outline are equal, only J1's library name differs (`evidence/closing/case-inputs.txt`). Report it as an inherited result and a stated gap;
the lead's own envelope comparison is `evidence/lead/case.txt`.

**Leadless parts (phase 10).** Lead looked at a KiCad plot of copper, mask and paste of U4 to U8, U11 to U15, D1, L1, L2 and J1 from the closing board (`evidence/closing/leadless/leadless.png`): no new
finding. The dots at unplated holes in that plot are drill marks; the paste Gerber has 391 openings and none over any of the 9 unplated holes (`paste-at-holes.txt`).

verify-sound-heat locked and recorded: F102 and F103 rejected, F101 stays B, F14, F52, F98 and F104 C. The lead confirmed from the code that `handle_save` in `portal.cpp` has no guard during an update's trial.
Firmware list changed accordingly: F98's earlier idea (start the trial only in normal mode) is dropped, it would weaken the return to the old version.

claims-11 locked and recorded (audit 193 rows, all claims; findings F111, F112, both C). Its B points are F05, F59 and F102. New for F05: C40 and U14 below an open tab zone at top 69 to 75.
A first copy for verify-remarks (8bd2d3de) was deleted before any agent saw it, to add a neutral question on the tab zones; the copy in use is 5cad89d4. T4 is final only after that report.
Drafts now also: `claims.md`, `review-quality.md`. Still to write: roles, checklist section, dispositions, order table.

verify-remarks locked and recorded: F05 with new tab zones (T4), F109 for the packing only (T13), F110 stays B. Its remark on D6's leakage led the lead to F113 (`findings/lead-late.md`, `evidence/lead/d6-meter.txt`):
the cold check P4 would stop good boards (T12). Next: lock verify-d6-check, then `disposition_pack.py . disposition-1`.

verify-d6-check locked and recorded: F113 confirmed, C, one number of the lead corrected (24.9 kΩ on +5V), T12 in its simpler form. All A and B findings now have a verifier of another model.

| Independent disposition review | claude-opus-5-5, high | T3 delegate_task | | locked, `findings/disposition-1.md`: 113 of 113, no hold, one disposition changed (F65) |

**Text corrections prepared, not applied:** `evidence/scripts/apply_text.py ../.. analysis/text-corrections.diff [--write] [--skip T11]` holds T1 to T8 and T10 to T13 as exact replacements (dry run passes, PCB remark
2,409 characters). Adjust it to the disposition review's verdicts, then write, check, commit, and build the fresh export for both loss reviews. T9 (pictures) goes with the report's commit.

The disposition review's copy differs from its hash list only in `BRIEF.md`, which `disposition_pack.py` writes after the copy is hashed.

## Final candidate (24 December 2026)

- Commit `6a1b9c5`. `git diff 95c2111 -- hardware firmware` is empty.
- `final/`: `git archive 6a1b9c5` with main's own `hardware/rev-2.0/fab/`, so the reviewed files are the ones to be ordered. `check_fab.py` on them: exit 0
  (`evidence/final/check_fab.log`); hashes in `evidence/final/sha256.txt` (ZIP 3d763854..., BOM e453c253..., CPL 02ffc2b3...).
- `clean-3/`: blind export of `final/`. Against `clean-2/` only the Gerbers' creation data, the board file's written order, the PDF and `order/ORDER.md` differ.

| Role | Model, effort | Launch | Copy | Result |
|---|---|---|---|---|
| Red team round 1 | claude-opus-5-6, high | T3 delegate_task ...dc045d17 | `blind/bbcebe69` | locked, `findings/redteam-1.md`: A 0, B 4, C 6, all in the owner's instructions; the PCB remark is right |
| Verifier of the red team's findings and of the proposed wording | claude-opus-5-5, high | T3 delegate_task ...bea7aad0 | `blind/89e006a7` | locked, `findings/verify-instructions.md`: B1, B2, B3, C1, C3, C5 confirmed, B4 rejected (the text exists), its sentence kept. A first copy (fcf9b8d6) was deleted before any agent saw it: the proposed step order was wrong |
| Loss review, operation | claude-opus-5-6, max | T3 delegate_task ...c7be0e5b | `blind/bf162d44` | locked, `findings/loss-operation.md`: A 0, B 3, C 1 |
| Loss review, assembly | claude-opus-5-5, max | T3 delegate_task ...d3836808 | `blind/0d4f8ac3` | locked, `findings/loss-assembly.md`: A 0, B 2, C 3 |

The red team did not get the correction on the system page (it is history, not an instruction) and the ordering page's explanatory list of tab stretches (it gives reasons).
No commit of the run folder while these three are open.

Drafts ready in `analysis/draft/` (24 December): `report.md`, `evidence-head.md`, `roles.md`, `evidence-static.md`, `claims.md`, `review-quality.md`, `register.md` (section for
`rev-2.0-system.md`, before "Right-hand sensor island"). `build_docs.py <draft> <params.json> <out>` joins them; open markers `@@...@@`: verdict, candidate, date, freeze, late findings, challenges.

## Red team round 1 (24 December, 01:31)

Lead's first view: B1 right, my T12 dropped the stop for an open D6. B2 right (order of the case steps and "until the seam closes"); the lead adds that both checks stand after step 2, which already
fits the panel. B3 right, wording; the hold by U16 at every start was already weighed in `verify-power.md` F13 (harmless to about 55 °C at D6 for a high part, 70 °C typical). B4: cutting is already
prescribed in `ordering.md` "Supported rail removal"; only the order of the cuts is new. C1, C2, C3, C4, C5, C6 accepted as wording. Round 2: corrected text after the verifier's answer, then a red team by M2.
`order/ORDER.md` and all order files stay as they are, so the loss reviews keep running on the final candidate.

## Round 2 of the instructions (24 December)

Applied by `evidence/scripts/apply_text2.py`, commits `66c9d3a` (P4a, D6 soldered), `be9cbb0` (case checks before the panel, light pressure), `6cdfce5` (RESET, chip temperature), `9d332d4` (first tab, J1's angle,
moisture levels, bosses). `hardware/`, `firmware/` and the order remarks unchanged, so `final/` and `clean-3/` still equal the candidate. Red team round 2: claude-opus-5-5, high, T3 delegate_task, copy `blind/f8d35bb4`, running.

**F65 reopened for one new fact.** U16 holds the module in reset for up to 270 ms at every start, so a start with a hot D6 is the same case as the RESET button. `verify-power.md` F13 had this, the disposition
review did not weigh it. Limit: D6 at about 58 °C for a part with three times the typical leakage (an assumption, the maker gives no maximum), 75 °C typical. Expected: case rise 7 to 11 K with the radar on
(`verify-sound-heat.md` F104), so about 50 °C at D6 in a 35 °C room; not measured. New disposition: test on prototype, `chip_temperature_c` at most 20 °C above the room on the day in the closed case.
No hold: supervised prototypes at room temperature stay far below. A D6 with less leakage belongs to the next revision.

## Red team round 2 and round 3 of the instructions (24 December)

`findings/redteam-2.md` locked: A 0, B 5, C 7, all in the owner's instructions, every new step kept. Recorded as F119 to F126. Eleven points corrected in the reviewer's sense (commits `61e6aa2`, `b4ad164`, `dd04cea`,
`db8ea12`); the twelfth (thread in plastic) was already an open point of the case. No order file, board, firmware or order remark changed. This is the last round the bounds allow. The final comparison (M1)
waits for both loss reviews, so that it covers everything that is changed after round 2.

## Whole-board loss reviews (24 December, 02:29 and 02:40)

Both locked before they were compared. Neither found a fault of the board, the parts list, the placement or the stencil. Every point belongs to a known cause except two of priority C (F127, F128).

| Point | Where it belongs | Resolution |
|---|---|---|
| operation B1, assembly C3 | F05 | unchanged |
| operation B2 | F08 | product number and drying already asked; an answer on the profile is not waited for (decision of 13 December) |
| assembly B1 | F26 | unchanged, no further sentence |
| operation B3 | F45 | unchanged |
| assembly B2 | F91 | pressure compared with a weather station added (`975de2a`) |
| assembly C1 | F74 | unchanged |
| assembly C2 | F93 | rejected: 12 vias between the nine lands, counted in the board file |
| operation C1 | F127 | bring-up page already covers it |
| operation B2, item 3 | F128 | decided on 13 December |

Where they disagree with each other or with the records, checked by the lead in the makers' documents:

- U16's threshold: operation 3.08 V ± 2 % (47 mV to the release), assembly 3.00 V ± 2 % (150 mV). TI's table gives 3.08 V for the suffix 30 (SLVSES2J, p. 26). The assembly review's margin is wrong, the smaller one counts and is in the report (F49).
- U8's 25 µm of solder: operation "in neither Bosch document". It is in BST-BMP581-DS004-13 (section on soldering, "shall be at least 25 µm").
- Tests for D6: operation gives 0.1 to 0.4 V in diode mode, the project's row P4a below 0.2 V good and above 0.3 V stop. P4a is the tighter one, from Nexperia's curve.

## Last checks before the prosecutor (24 December)

| Role | Model, effort | Copy | Scope | Result |
|---|---|---|---|---|
| Red team round 3 | claude-opus-5-6, high | `blind/e5cf8c24` | 13 changes of the instructions, `9d332d4` to `975de2a` | locked, `findings/redteam-3.md`: A 0, B 1, C 6, all changes stay |
| Disposition review of the late cases | claude-opus-5-5, high | `blind/f6a091d3` | F05, F08, F26, F45, F65, F74, F91, F93, F113 to F128, all points of both loss reviews, eight new manual steps | locked, `findings/disposition-2.md`: no hold, one addition (F65) |

A first copy for the disposition review (5b8f8ed2) was deleted before any agent saw it: the pack script stopped halfway.

`supplied files changed: 1` at both locks is only `BRIEF.md`: `redteam-3` got one more sentence on the supplied datasheet of D6 after its copy was hashed, `late_pack.py` writes the brief after hashing.

Last wording corrections: `7c1b4d3`, `8641a7c`, `5818a9d`, `0e43914` (F129 to F131). `git diff 95c2111 -- hardware firmware` is still empty, so `final/`, `clean-3/`, the closing run and both loss reviews
stay valid. Candidate: `0e43914`. Next: prosecutor (phase 11).

## Phase 11: prosecutor (24 December)

Done, locked as `findings/prosecutor.md` (e2e7fcba…): A 0, B 2, C 6. claude-opus-5-5, max, copy `blind/17a8c16b`, brief `briefs/prosecutor.md`, on the draft report and evidence page for candidate `0e4391413f5cad70000e18217913767531437c15`. The brief names the passages
whose last wording no reviewer has seen. Order files copied to `order/`; their Gerbers differ from the reviewed ones in `clean-3/` only in 22 date lines (`evidence/final/gerbers-vs-clean.txt`).

When it returns: lock as `findings/prosecutor.md`, points with evidence become F132 and up, no fix round is left (a design fault means Hold design). Then phase 12.

**After the prosecutor.** B1 = F65 again (D6 hot start) with a new cost argument: decide before the order. B2 = case page step 0 lets the radar be soldered before bring-up step 10. Six text points.
The lead's answers: `analysis/PROSECUTOR-ANSWERS.md`. Text corrections N1 to N8: `evidence/scripts/apply_text5.py`, **not applied, not committed**.
Done, locked as `findings/last-check.md` (f3a21000…): check of the points, of N1 to N8 and of the text for Norman by the other model (claude-opus-5-6, high, copy `blind/796eb643`, brief `briefs/last-check.md`). It is phase 7 for the prosecutor's points. No
design change is allowed any more (three rounds are used up).
When it returns: lock as `findings/last-check.md`, settle point 1, apply the agreed texts, register F132 and up, new candidate commit (documents only), build, `finish.py`, commit.

## Phase 12: verdict (24 December)

**Ready to prepare order.** No design hold, no fault that needs another board. Candidate `366d497f97480d55f29e5cefa8420926b5e57ec7`, `git diff 95c2111 366d497 -- hardware firmware` empty.

- The last check confirmed all eight points of the prosecutor, the first in part: the order need not wait, Norman must be told about D6 before payment. The report does that at the top.
- Text corrections N1 to N8 with the checker's wording: `981467f`, `0951fd7`, `db02de9`, `366d497`. F132 to F139 in `findings/FINDINGS.md`.
- Report, evidence page, status, system register, decision on D6, pictures: `389b3ee`.
- 139 causes: 12 to check at order, 35 prototype tests, 40 deferred, 50 closed, 2 gaps.
- Order files: `order/`, hashes in `evidence/final/order-sha256.txt`.
- The account folder was replaced by `<repo>` in 29 logs and notes before the first commit. One locked report (`blind-footprints-2.md`, line 4) still shows it, because its hash is recorded.
- Pages of two makers' data sheets were moved to `datasheets/d1-pages/`, which stays local.

Left for Norman: ordering, paying, pushing. The record is safe elsewhere only after a push.

