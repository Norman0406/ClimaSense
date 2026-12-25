# Pre-order check 2026-12-25: state

- **Mode:** full. **Profile:** Balanced. Invoked by Norman's "Yes, put the change on the real board": the option chosen named a new pre-order check.
  Delta is not allowed: since the end commit `5cc073e` of the run of 24 December five parts changed (R22, R42, C43, new C49, C50; limit three)
  and all six reviewer areas are touched.
- **Local main:** `<repo>`, `refs/heads/main`, start commit `e4464ac65227438122369af2f5cf4e8924d4c51f` (71 commits ahead of origin/main after a
  fetch, 0 behind, working tree clean).
- **Lead:** claude-opus-5-6. Row "Opus 5.6" of `runtimes.md`: M1 `claude-opus-5-6`, M2 `claude-opus-5-5`, M3 Sonnet (`claude-sonnet-5-6`).
- **Launch:** fresh sessions through T3's `delegate_task` in the launching worktree. The first two isolation probes were not clean: commit titles
  (one names a stencil opening) and the lead's memory index reached them. `.claude/settings.local.json` in the launching worktree
  (ignored by git) now sets `includeGitInstructions` and `autoMemoryEnabled` to false, as in the run of 24 December. Remove it at the end.
- **Tools:** as on 24 December (KiCad 10.0.8, kicad-happy 3.0.2). Missing: ngspice, gerbv, uv and build123d in WSL (the case program cannot run).
- **Before this run:** a blind review of the changed circuit alone (scratchpad, not part of the evidence of this run) found no fault; its points are in the register.

## The candidate

`candidate/` is the commit with `gen_pcb.py --keep`; the committed board is a `--keep` board. `repro/` is the full route.

## Agents

| Role | Model, effort (requested) | Launch | Result |
|---|---|---|---|
| Isolation probes A, B | claude-opus-5-6 and claude-opus-5-5, max | T3 delegate_task | not clean (commit titles, memory index) |
| Isolation probe C (M1) | claude-opus-5-6, max | T3 delegate_task ...0234df46 | clean: only that a hardware review process exists |
| Isolation probe D (M2) | claude-opus-5-5, max (names itself Opus 5.5) | T3 delegate_task ...a41a00ed | clean |
| Sources: capacitors | claude-sonnet-5-6, medium | T3 delegate_task ...b4b79067 | done, `datasheets/sources-capacitors.md`: C50's general specification has a newer issue A0006 (lands and size unchanged) |
| Sources: recheck of all other parts | claude-sonnet-5-6, medium | T3 delegate_task ...5c29baee | done, `datasheets/sources-recheck.md`: no newer revision, 247 files equal, no change in JLCPCB's records |
| Calibration preparation | claude-opus-5-5, high | T3 delegate_task ...60a56528 | done: six faults, `calibration/KEY.md` (SHA-256 b927bfa5..., not opened by the lead until the reports are locked) |
| Analysers and triage | claude-opus-5-6, high | T3 delegate_task ...dcc64440 | done, `analysis/TRIAGE.md`, `CORNERS.md`: 266 findings, 22 real (1 B, 21 C), 5 open, no A; no SPICE simulator |
| Pre-mortem (copy 01bcbf07, unmodified) | claude-opus-5-6, xhigh | T3 delegate_task ...6b464907 | done, locked `findings/blind-pre-mortem.md` (A 1 firmware, B 1, C 4) |
| Blind review: circuit (copy 80056066) | claude-opus-5-5, max | T3 delegate_task ...330d054b | done, locked `findings/blind-circuit.md` (A 1, B 1, C 5) |
| Blind review: footprints-1 (copy 4b7eb139) | claude-opus-5-5, max | T3 delegate_task ...320269c1 | cancelled 25 December: candidate superseded (cut-out under the antenna) |
| Blind review: footprints-2 (copy 371c0dc3) | claude-opus-5-6, max | T3 delegate_task ...a83816d8 | cancelled 25 December: candidate superseded (cut-out under the antenna) |
| Blind review: assembly (copy 207f4de5) | claude-opus-5-6, high | T3 delegate_task ...6bd07210 | done, locked `findings/blind-assembly.md` (A 0, B 4, C 5) |
| Blind review: layout (copy 91c4ccf0) | claude-opus-5-5, high | T3 delegate_task ...6a75aef3 | done, locked `findings/blind-layout.md` (A 1, B 4, C 7) |
| Blind review: bom (copy d59eb522) | claude-opus-5-5, xhigh | T3 delegate_task ...ce3cbbd3 | done, locked `findings/blind-bom.md` (A 1, B 3, C 3) |

## Phases

- [x] 0 Start
- [x] 1 Reproduce
- [ ] 2 Sources and analysers
- [ ] 3 Clean export and calibration
- [ ] 4 Blind review
- [ ] 5 Decision audit
- [ ] 6 Own pass
- [ ] 7 Verify findings, dispositions
- [ ] 8 Fix rounds
- [ ] 9 Red team
- [ ] 10 Closing run
- [ ] 11 Prosecutor
- [ ] 12 Verdict

## Phase 1 to 3 notes

- `candidate/`: board regenerated with `--keep` has 0 differences; Gerbers equal by geometry (six copper outlines carry one more or one fewer point on
  a straight line, distance 0, `evidence/candidate/region_diff.log`); drills, BOM and placement file equal.
- `repro/` (full route, seed of the commit): every check exit 0, nothing open; 86 items differ from the kept board, on GND, +3V3, +3V3_SENS and EPD_RST, as
  expected for a board that keeps yesterday's copper (`evidence/repro/compare_board.log`).
- Intended netlist 150 parts, 73 nets, SHA-256 0adc5a2f... Drawings: main's 57 records (56 of 23 and 24 December, C1523 of 25 December). Not fetched again:
  the server refused scripts on 24 December. **Freshness gap** as then.
- Stock 25 December about 12:50 (`evidence/jlc-stock-2026-12-25.txt`): every line in stock. Lowest: U6 186, SW1/SW2 192, J5 946, R42 1,074.
- Makers' documents: 291 files copied from the run of 24 December after their SHA-256 was found in its source pages. Two gatherers: one for the capacitors with the new
  C50, one that rechecks revisions of everything else. The reading of 24 December is not repeated; the reason is its age of one day.
- Clean export `clean/`: 278 files, list SHA-256 `59d93d3f066655ab3993a9aaf2884ece405b7e4b2680e20573dc806d50085e4e`. ERC 0, DRC 0, parity 0; Gerbers, BOM and
  placement file equal to the candidate. `CONTEXT.md` names the new function of IO2 without values.
- Private copies: `calibration/copies.json`.

## Commits
- Norman's decision during the run: R22 stays 4.7 kΩ ("ok, keep 4.7k"). No change to the candidate. Recorded as X4 in `analysis/TEXT-CORRECTIONS.md`; the commit to
  `docs/decisions.md` waits for the correction phase, so that main and its commit titles do not change while blind reviews are open.
- Copies after the planter, by counts only: circuit 7 files changed, 1 missing; footprints-1 6; footprints-2 1; assembly 2; layout 4; bom 7 changed, 1 added. No
  leftovers. Briefs written, dates set to 12:00, hashes appended to `calibration/copies.sha256`.
- Phase 6, own measurements on the candidate (`evidence/lead/`): pads, mask, mask gaps, paste, placement reconstruction, case outlines, courtyards. Differences from 24 December
  are only the two added parts (403 stencil openings, 117 parts, 107 parts with 0.05 mm mask expansion). The checklist itself is still to be written.
- `briefs/claim-extractor.md` is ready; it starts when all blind reports are locked.
- Norman asked on 25 December to note the research on U15 in the reference list. Ready and tried on a copy: `evidence/scripts/apply_texts_u15.py` (source list, register, bring-up; covers X2, X3, X6 and
  most of X5). Run it on main as soon as all blind reports are locked and commit it by itself.
- `analysis/CHECKLIST.md`: the measured part of phase 6 is written, before any blind report was opened. Open rows are marked R.
- Norman asked on 25 December whether the board could be cut out under the antenna. Facts gathered for the answer, no change to the candidate: a notch of about 6.3 x 20 mm fits between
  H1 and H2; Espressif recommends it but gives no figure; an outline change needs a new full run. The real board has no copper under the antenna (keep-out x 0 to 6.9, pours from x 7.1).
  The two revision 1.0 units have the same arrangement (board, no copper, metal-screw holes beside the antenna). Their own figures over the last 7 days, read from the project's monitoring:
  median -58 dBm on both, lowest -75 and -68 dBm, online all the time, no broker disconnects. The older -73 dBm in the bring-up page was a single reading. Revision 2.0 adds the display
  panel about 6 mm in front of the antenna, which revision 1.0 does not have. Recommendation given: keep the outline, measure on the first unit. Waiting for Norman's word; until then the
  decision of 24 December (outline stays) holds.
- **Stopped on 25 December** at Norman's word "Add the cut out. It shouldn't cost much". Commits on main since: `99e889a` (notch), `b5418c1` (order notes), `e0030bc` (U15 research, R22, C50).
  Result and open points: [STOPPED.md](STOPPED.md).
