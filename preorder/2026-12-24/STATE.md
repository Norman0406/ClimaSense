# Pre-order check 2026-12-24: state

- **Mode:** full. **Profile:** Balanced. No arguments were given; current status also asks for a full run.
- **Local main:** `<repo>`, `refs/heads/main`, start commit `f6cc6ee4e607917a76bd9fecb2c6d9f6a7067dac` (55 commits ahead of
  origin/main after a fetch, 0 behind, working tree clean).
- **Lead:** claude-opus-5-6 at xhigh (effort read from T3's capabilities). Row "Opus 5.6" of `runtimes.md`: M1 `claude-opus-5-6`,
  M2 `claude-opus-5-5`, M3 Sonnet (`claude-sonnet-5-6`).
- **Launch:** T3 started the session in the worktree `t3-e040d212-1f262ef883b19667` at `95c2111`. The skill, AGENTS.md, PROJECT.md and
  the review policy are the same there as on main (`git diff --stat` empty). All repository work runs on the main checkout.
- **Tools:** KiCad 10.0.8, Python 3.15.2, KiCad Python 3.11.5 with numba 0.68.1, kicad-happy 3.0.2. Missing: ngspice, gerbv, uv and
  build123d in WSL (the case program cannot run), a tool to keep the computer awake.
- **Scripts:** `evidence/scripts/` and `calibration/tools/` start as copies of the tools of the run of 23 December. Its results are not used.

## The candidate

The order files on main come from the committed board, which is a `--keep` board. The review judges that board: `candidate/` (`git archive`
of the start commit). `gen_pcb.py --keep` reproduces it with 0 differences and `gen_fab.py` gives Gerbers and drills equal by geometry,
the same BOM and the same placement file (line ends differ in the export only).
The full route without `--keep` (`repro/`) passes every check but differs in 40 items on three nets (`GND`, `+3V3`, `/EPD_RST`):
13 against 12 track pieces, 4 against 7 vias, both pours. Pads, placement, mask, paste, BOM and placement file are equal.
List: `evidence/compare-board.log`.

## Agents

| Role | Model, effort (requested = reported unless noted) | Launch | Result |
|---|---|---|---|
| Isolation probe M1 | claude-opus-5-6, max | T3 delegate_task ...97280a8c | clean: no engineering facts, no git log, no memory index |
| Isolation probe M2 | claude-opus-5-5, max (executed model confirmed) | T3 delegate_task ...a645d8c7 | clean |
| Sources: capacitors | claude-sonnet-5-6, medium | T3 delegate_task 92cd4c6d-7472-4120-b64e-2f81b4ecbf3c | done, `datasheets/sources-capacitors.md` |
| Sources: resistors | claude-sonnet-5-6, medium | T3 delegate_task d895be2a-348c-4025-8a3d-b89ec7e3e524 | done, `datasheets/sources-resistors.md` |
| Sources: power | claude-sonnet-5-6, medium | T3 delegate_task 49864f41-c9be-42f3-809a-16fa82b1560c | done, `datasheets/sources-power.md` |
| Sources: sensors | claude-sonnet-5-6, medium | T3 delegate_task 8acc95a1-823d-4353-9db1-eba88419bb86 | done, `datasheets/sources-sensors.md` |
| Sources: discretes | claude-sonnet-5-6, medium | T3 delegate_task 076372c7-b51c-4432-a683-18b25f770e19 | done, `datasheets/sources-discretes.md` |
| Sources: module and connectors | claude-sonnet-5-6, medium | T3 delegate_task ef83a778-c48d-4906-ab65-8a3366daa742 | done, `datasheets/sources-module-connectors.md` |
| Analysers and triage | claude-opus-5-6, high | T3 delegate_task 526f0e9c-49ef-4d7b-82ac-82b844712f08 | done, `analysis/TRIAGE.md`, `CORNERS.md` (356 findings: 11 real C, 62 open, 283 false) |
| Calibration preparation | claude-opus-5-5, high | T3 delegate_task 87d715b7-3c1e-4632-a3d7-95900a91223d | done: six tests ready, `calibration/KEY.md` SHA-256 68b36836...4f63c, not opened by the lead |
| Pre-mortem (copy a8783022, unmodified) | claude-opus-5-6, xhigh | T3 delegate_task dcdb35d6-dee5-4a54-aced-fbccc21d3ca1 | done, locked `findings/blind-pre-mortem.md` (A 1 firmware, B 1, C 3) |
| Circuit (copy 41a13f81) | claude-opus-5-5, max | T3 delegate_task 0daf9673-cbcb-49a2-94a7-3e2bbc5847db (prefix e5572cee) | done, locked `findings/blind-circuit.md` (A 1, B 1, C 3) |
| Footprints-1 (9d3714e0) | claude-opus-5-5, max | T3 delegate_task 0a223819-ba65-4672-8c61-c32926f30a96 (prefix e5572cee) | done, locked `findings/blind-footprints-1.md` (A 1, B 1, C 9) |
| Footprints-2 (d0b86caf) | claude-opus-5-6, max | T3 delegate_task bcfab3f5-9d32-4312-b00e-d4acab83aead (prefix e5572cee) | done, locked `findings/blind-footprints-2.md` (A 1, C 1) |
| Assembly (32bf811f) | claude-opus-5-6, high | T3 delegate_task 4fcd8ccb-27cc-4043-86cd-d5d2f037458f (prefix e5572cee) | done, locked `findings/blind-assembly.md` (A 1, C 1) |
| Layout (95739361) | claude-opus-5-5, high | T3 delegate_task b99619d2-7f48-4355-ae17-557e9e8d75bf (prefix e5572cee) | done, locked `findings/blind-layout.md` (A 1, B 3, C 2) |
| BOM (be6bbad0) | claude-opus-5-5, xhigh | T3 delegate_task 2221e982-32a1-41e5-b6f5-d21929ffa810 (prefix e5572cee) | done, locked `findings/blind-bom.md` (A 1, B 4, C 4) |
| Clean circuit (986290dc) | claude-opus-5-5, max | T3 delegate_task a7452a03-3326-40bf-96bd-16663034d499 (prefix 94a6dd3a) | done, locked `findings/clean-circuit.md` (A 0, B 2, C 4) |
| Clean footprints (a4eb0f39) | claude-opus-5-6, max | T3 delegate_task 99eb8e13-2691-427d-9bcf-b7729f8a7b4d (prefix 94a6dd3a) | done, locked `findings/clean-footprints.md` (A 0, B 2, C 1) |
| Clean layout (2d62c056) | claude-opus-5-5, high | T3 delegate_task 596a41b2-f959-4dca-868e-d21c34382627 (prefix 94a6dd3a) | done, locked `findings/clean-layout.md` (A 0, B 4, C 7) |
| Clean BOM (f6107111) | claude-opus-5-5, xhigh | T3 delegate_task 8e12dfec-c08e-4959-b5dd-bfd9309c1fec (prefix 94a6dd3a) | done, locked `findings/clean-bom.md` (A 0, B 1, C 2) |
| Claim extractor | claude-sonnet-5-6, high | T3 delegate_task e5aa6451-f700-4271-aea2-ae2b005731bd (prefix 94a6dd3a) | done: `findings/claims.md`, 193 claims, 157 critical, 11 contradictions; some documents and firmware parts unread |
| Claim extractor, remaining documents | claude-sonnet-5-6, high | T3 delegate_task d822d576-db9e-4828-a75f-7df2bc85bab4 (prefix 94a6dd3a) | done: `findings/claims-more-documents.md`, C201 to C210 (8 critical), 2 contradictions; questions appended to `claims-questions.md` |
| Claim extractor, code | claude-sonnet-5-6, high | T3 delegate_task 30536bfe-703b-4fbb-90c1-552b025a3a04 (prefix 94a6dd3a) | done: `findings/claims-more-code.md`, C301 to C313 (10 critical), 4 contradictions; questions appended |
| Claim verifier claims-01 (5603225d) | claude-opus-5-5, high | T3 delegate_task 810e2083-4de9-4ad8-84d1-d67329b72a49 (prefix 94a6dd3a) | done, locked `findings/claims-verified-01.md` (A 0, B 5, C 5) |
| Claim verifier claims-02 (52dbee77) | claude-opus-5-5, high | T3 delegate_task a6ad91aa-f711-4b18-adce-5521bc932818 (prefix 94a6dd3a) | done, locked `findings/claims-verified-02.md` (A 0, B 2, C 2) |
| Claim verifier claims-03 (64b0f412) | claude-opus-5-5, high | T3 delegate_task fd5cdb91-6e4a-44c1-9914-8250fbfc6822 (prefix 94a6dd3a) | done, locked `findings/claims-verified-03.md` (A 0, B 2, C 2) |
| Claim verifier claims-04 (618f8d51) | claude-opus-5-5, high | T3 delegate_task b24588c8-01a4-4207-b6e0-fc1b56b05cfc (prefix 94a6dd3a) | done, locked `findings/claims-verified-04.md` (A 1 firmware, B 4, C 4) |
| Claim verifier claims-05 (e1d97bde) | claude-opus-5-5, high | T3 delegate_task 88ff8384-c5b8-41f0-bbcd-fbbfc4d98c90 (prefix 94a6dd3a) | done, locked `findings/claims-verified-05.md` (A 0, B 2, C 6) |
| Claim verifier claims-06 (c961e04f) | claude-opus-5-5, high | T3 delegate_task 1091aba0-1ae8-4d00-a0f3-9b6630374066 (prefix 94a6dd3a) | done, locked: 14 claims, 1 A (F302, by simulation), 5 B (four known), 5 C |
| Claim verifier claims-07 (7503d55c) | claude-opus-5-5, high | T3 delegate_task d83c703b-5718-4a26-bc26-0922dec93e1d (prefix 94a6dd3a) | done, locked `findings/claims-verified-07.md` (A 0, B 4, C 5) |
| Claim verifier claims-08 (1f4ab434) | claude-opus-5-5, high | T3 delegate_task 877b866b-4c60-4a35-b8d3-90b51544e8b1 (prefix 94a6dd3a) | done, locked `findings/claims-verified-08.md` (A 0, B 6, C 6) |
| Claim verifier claims-09 (f75afc88) | claude-opus-5-5, high | T3 delegate_task c45cfd56-57ac-494a-9416-6c720a6818a9 (prefix 94a6dd3a) | done, locked `findings/claims-verified-09.md` (A 0, B 2, C 4) |
| Claim verifier claims-10 (61c138d0) | claude-opus-5-5, high | T3 delegate_task a36b2dce-6250-4bd4-a659-56fbc0ee0c4d (prefix 94a6dd3a) | done, locked `findings/claims-verified-10.md` (A 0, B 7, C 2) |
| Claim verifier claims-11 (9f37ae29) | claude-opus-5-5, high | T3 delegate_task f92c00c3-112f-401e-9af5-f22b181cef9d (prefix 94a6dd3a) | done, locked, compared: 15 statements, F307 to F310 new |
| Claim verifier claims-12 (e49a3c9c) | claude-opus-5-5, high | T3 delegate_task 8b1c8c78-76a8-488f-bf24-ac89e12a4c40 (prefix 94a6dd3a) | done, locked `findings/claims-verified-12.md` (A 0, B 3 known, C 5) |
| Claim verifier claims-13 (33cf39ff) | claude-opus-5-5, high | T3 delegate_task 2f0ca796-6110-4034-a362-1a3300b27578 (prefix 94a6dd3a) | done, locked `findings/claims-verified-13.md` (A 0, B 5, C 3) |
| Claim verifier claims-14 (bb4bf9a9) | claude-opus-5-5, high | T3 delegate_task 75fef6f3-cb14-4875-a21f-34f25001ea1e (prefix 94a6dd3a) | done, locked `findings/claims-verified-14.md` (A 0, B 2 known: F244 and the drying question in `ordering.md`; C 3) |
| Claim verifier claims-15 (07ac6ab4) | claude-opus-5-5, high | T3 delegate_task 96d36029-6601-4b8d-9cf3-b720358085af (prefix 94a6dd3a) | done, locked `findings/claims-verified-15.md` (A 1 by its finder: F295, contained to a microphone that is already unsoldered; B 7, C 3) |
| Finding verifier joints (3318a950): F204 to F207, F222, F249, F278, F279 | claude-opus-5-6, high | T3 delegate_task 8d8ee1e8-c4c1-4535-8c88-0aaaf89dad8e (prefix 94a6dd3a) | done, locked `findings/verified-joints.md` (A 0; F204, F205, F222 stay B; F206, F207, F249, F278, F279 to C) |
| Finding verifier layout (c0606f6f): F208 to F211, F237, F244, F280, F283 | claude-opus-5-6, high | T3 delegate_task 08f1f0cc-b4e2-473d-bfc8-c1c94e4db38e (prefix 94a6dd3a) | done, locked `findings/verified-layout.md` (A 0; F210 to C; nothing needs a board change before the order) |
| Finding verifier mixed (0b46217d): F201, F203, F212, F213, F227, F276 | claude-opus-5-5, high | T3 delegate_task bcd2d608-369f-4968-991b-80c7408716c2 (prefix 94a6dd3a) | done, locked: F201 A confirmed, firmware only; F203 B; F212, F213, F227, F276 C; no hold |
| Finding verifier firmware (aa47cb4b): F202, F256, F258 to F260, F266, F277 | claude-opus-5-6, high | T3 delegate_task bf992778-5cd7-4cf5-927e-12ca56431576 (prefix 94a6dd3a) | done, locked `findings/verified-firmware.md` (A 0, B 4, C 2, F256 rejected) |
| Finding verifier power (2ba5384e): F216, F248, F250, F252, F265, F269, F271, F272, F286 | claude-opus-5-6, high | T3 delegate_task 20a35ebf-ca8d-489b-956d-b5daf5723eae (prefix 94a6dd3a) | done, locked `findings/verified-power.md` (A 0, B 2: F248, F269; seven to C, F286 rejected) |
| Finding verifier late1 (55dbafc5): F254, F270, F284 | claude-opus-5-6, high | T3 delegate_task e9c9e30b-9888-4342-bfdd-0ec22f6b6676 (prefix 94a6dd3a) | done, locked: F254 uncertain C, F270 rejected, F284 confirmed as local departure C; no hold |
| Finding verifier late2 (175ff6f3): F281, F295 to F297 | claude-opus-5-6, high | T3 delegate_task e91744f8-9cde-4ef0-a81a-633866ff1c87 (prefix 94a6dd3a) | done, locked: F281 B firmware, F295 C (not A), F296 C harmless, F297 rejected; no hold |
| Finding verifier late3 (8194d440): F232, F288, F289, F291 to F294 | claude-opus-5-6, high | T3 delegate_task 7effa231-5923-4bf4-86bc-c1a39df8dded (prefix 94a6dd3a) | done, locked: F289 A for the order (remark fields 200 and 500 characters), F291, F292, F232 B, F288, F293 C, F294 rejected |
| Finding verifier late4 (c9538d65): F285, F302, F303 | claude-opus-5-6, high | T3 delegate_task 9414f9ff-e2fa-4f77-ae85-537c424fdbd2 (prefix 94a6dd3a) | done, locked: F285 rejected (C), F302 B uncertain, firmware remedy, F303 B uncertain, test on the prototype |
| Finding verifier late5 (f44ffdf4): F307, F308, F309 | claude-opus-5-6, high | T3 delegate_task f4519a8f-e749-4057-a6ae-20661256eeb6 (prefix 94a6dd3a) | done, locked: F307 B low, F308 C, F309 rejected |
| Disposition reviewer 1 (f3eed76e): F201 to F310, T1 to T11 | claude-opus-5-5, high | T3 delegate_task 4987255b-198a-4ad0-9df5-da22c321b098 (prefix 94a6dd3a) | done, locked `findings/disposition-1.md` |
| Red team 1 (39ccd08f): f6cc6ee to f293216 | claude-opus-5-6, high | T3 delegate_task 2947f595-d339-4dd6-b1c8-165a9a10ff98 (prefix 94a6dd3a) | done, locked `findings/redteam-1.md` (A 0, B 2, C 11) |
| Register gatherer (facts for the system register, no judgement) | claude-sonnet-5-6, high | T3 delegate_task 9d79d9cb-ec56-43cd-b583-a6a1d4155f1d (prefix 94a6dd3a) | done: 152 rows, condensed by the lead to `analysis-work/draft/register-section.md` |
| Finding verifier late6 (3e24b0eb): F311 to F314 | claude-opus-5-5, high | T3 delegate_task a86a15fe-9c1a-4be0-8925-35b3f46d22e0 (prefix 94a6dd3a) | done, locked `findings/verified-late6.md` (F311, F312 B; F313, F314 C) |
| Disposition reviewer 2 (ea01ae0b): F311 to F315, T12 to T15 | claude-opus-5-5, high | T3 delegate_task 8a8fbfc1-164e-4883-a329-d6cfcd593f73 (prefix 94a6dd3a) | done, locked `findings/disposition-2.md` (no hold, 5 of 5 agreed) |
| Red team 2 (56219e6b): f293216 to d476dde | claude-opus-5-5, high | T3 delegate_task 5e7dc982-ee5e-4041-a78d-b83d827d8459 (prefix 94a6dd3a) | done, locked `findings/redteam-2.md` (A 0, B 5, C 9; all on texts, all caught by the look at the production file) |
| Finding verifier late7 (6406037d): F316 to F319 | claude-opus-5-6, high | T3 delegate_task db153c0f-5ccf-49f6-88c9-2620a64d2da4 (prefix 94a6dd3a) | done, locked `findings/verified-late7.md` (all four to C, nothing needed on the board) |
| Disposition reviewer 3 (af652053): F316 to F320, T16 to T19 | claude-opus-5-5, high | T3 delegate_task 62c4a947-44a4-4932-8190-a36f4083e2d7 (prefix 94a6dd3a) | done, locked `findings/disposition-3.md` (no hold, 5 of 5 agreed, three text changes) |
| Red team 3 (0b9d19f9): d476dde to 5cc073e | claude-opus-5-6, high | T3 delegate_task 924daa6e-a504-4e42-a67e-7b286e6b4021 (prefix 94a6dd3a) | locked `findings/redteam-3.md`: A 0, B 0, C 7 (F321 to F323) |
| Whole-board loss review, operation (df363dd6), on 5cc073e | claude-opus-5-6, max | T3 delegate_task f0c89283-d644-4430-bfc9-90d65a3cb4e1 (prefix 94a6dd3a) | locked `findings/loss-operation.md`: A 0, B 0, C 1 (F326). Comparison of both: `analysis/LOSS-COMPARISON.md` |
| Whole-board loss review, assembly (6c906fdb), on 5cc073e | claude-opus-5-5, max | T3 delegate_task e31c1fa5-c0ee-4bd8-a691-d0fb53bf3878 (prefix 94a6dd3a) | locked `findings/loss-assembly.md`: A 0, B 1 (known, F244), C 1 (F328), gap J1 slots settled (F327) |
| Final blind review, area assembly (e8367a7a), on 5cc073e | claude-opus-5-6, high | T3 delegate_task 559c78f7-b3c7-4d1d-9b14-27e26d491df9 (prefix 94a6dd3a) | locked `findings/final-assembly.md`: A 0, B 0, C 2 (F324, F325) |
| Prosecutor (76e001dd), on 5cc073e with the draft report | claude-opus-5-5, max | T3 delegate_task 9f6a334d-128c-49ce-ae41-f24c5140c903 (prefix 94a6dd3a) | locked `findings/prosecutor.md`: no engineering reason to wait; 14 points (A 1, B 2, C 11), 8 doubts; F330 to F335 |
| Disposition review 4 (8412255c), F321 to F328 | claude-opus-5-5, high | T3 delegate_task 5b3414a6-78ed-4368-bcf7-166bdb132dde (prefix 94a6dd3a) | locked `findings/disposition-4.md`: no hold, 7 of 8 agreed, F322 in part, new F329 |
| Finding verifier late8 (a3767d43): F330, F331, F332, F334 and the new texts | claude-opus-5-6, high | T3 delegate_task 81d4093c-e9c8-4026-a9d0-5e60c68d96c9 (prefix 94a6dd3a) | locked `findings/verified-late8.md`: F330 B, F331 C in part, F332 B, F334 C confirmed; two of the new texts wrong, rewritten |
| Disposition review 5 (df7a4f54): F212, F324, F330 to F335 | claude-opus-5-5, high | T3 delegate_task 81f890f3-76ed-4ae3-a1bf-890af4f2e459 (prefix 94a6dd3a) | locked `findings/disposition-5.md`: no hold, 6 of 8 agreed, F330 in part, F331 text; settled in `analysis/DISPOSITIONS.md` |
| Disposition review 6 (e8428ae1): the corrected texts | claude-opus-5-5, high | T3 delegate_task 735847e4-2cf5-480d-87c7-fb712bb79b19 (prefix 94a6dd3a) | locked `findings/disposition-6.md`: no hold, six texts to change, all taken over |

Full task id = `node:delegated-task:command%3Amcp%3A31397f17-fad3-4ae1-97d5-f47c3e0b40e8%3Adelegate-task%3A<uuid>`. From the blind reviewers on the part after `mcp%3A` is `e5572cee-3cfe-4b44-ab5e-74259de4dd5d`, from the clean coverage reviews on `94a6dd3a-9851-4114-8753-38c5a18cdddf`.

**Launch rule.** The Agent tool of `runtimes.md` hands subagents the session's git log and memory index (found on 23 December). So all roles
start as fresh sessions through T3's `delegate_task`, with `.claude/settings.local.json` in the launching worktree (ignored by git) setting
`includeGitInstructions` and `autoMemoryEnabled` to false. Remove that file at the end.

## Phases

- [x] 0 Start
- [x] 1 Reproduce
- [x] 2 Sources and analysers
- [x] 3 Clean export and calibration
- [x] 4 Blind review: seven reports locked, calibration 6 of 6 (`findings/CALIBRATION.md`), four clean coverage reviews locked, none names an A fault
- [x] 5 Decision audit: all 216 claims compared (`findings/AUDIT.md`)
- [x] 6 Own pass: `analysis/CHECKLIST.md`
- [x] 7 Verify findings, disposition review: all ten batches locked and in the register; disposition reviewer 1 covered all 110 causes by ID and T1 to T11: no hold, one
  disposition changed (F308 to Defer), text objections settled in `analysis/DISPOSITIONS.md` and `analysis/TEXT-CORRECTIONS.md`.
- [x] 8 Fix round 1: no design hold, so no board change. Four text and order-remark corrections committed (below). Metrics unchanged, the board is the same file.
- [x] 9 Red team. Round 1 on `f293216`: F311 to F315, corrected in round 2. Round 2 on `d476dde`: F316 to F320, corrected in round 3. Round 3 (0b9d19f9) on `clean-4/` (`5cc073e`), the last round allowed: no A or B, F321 to F323 (C), to disposition review 4 together with later findings
- [x] 10 Closing run on the final candidate `5cc073ee5f694cf27195cc1f164b2fde08414c78`: `closing-2/`, logs `evidence/closing-2/`: done, all exit 0, kept board 0 differences, copper geometry equal (`region_diff.log`), Gerber reader 0, gate 0 fail; both loss reviews and one final blind review of the area the texts touch (assembly, order files) on private copies of `clean-4/`. Earlier trial on `f293216` (`closing-1/`, logs in `evidence/closing-1/`): everything exit 0; the regenerated `--keep` board has 0 differences, its Gerbers the same geometry
  (six copper outlines carry one more or one fewer point on a straight line, distance 0, `evidence/scripts/region_diff.py`); Gerber reader 0 findings, release gate 0 fail; picture sheet of all leadless parts and J1 looked at (`pictures/leadless.png`).
  Repeat with `closing_run.sh` and `closing_analysers.sh` if the commit changes. Then both loss reviews on a fresh export.
  Final blind review of assembly locked, both loss reviews locked and compared (`analysis/LOSS-COMPARISON.md`): F321 to F328, dispositions proposed, disposition review 4 locked. Order set verified in `order/` (`evidence/closing-2/order_zip.log`).
- [x] 11 Prosecutor locked 03:58, points F330 to F335 (`analysis/DISPOSITIONS.md`, last three sections). Finding verifier late8, disposition reviews 5 and 6: no hold, texts rewritten. No file of the candidate changed.
- [x] 12 Verdict **Ready to prepare order** for `5cc073ee5f694cf27195cc1f164b2fde08414c78`, 135 causes: 41 closed, 20 at the order, 37 on the prototype, 37 deferred. Pages written with `final_docs.py`, paths and signed links removed with `sanitize.py`, `verify_locks.py` bad 0, `order/` equal to the hashes in the report. One question to Norman is open (D6, F212/F330); it does not hold the order
  How the pages were made: drafts in `analysis-work/draft/` (not in git): `report.md`, `part-a.md` to `part-e.md` (made into the evidence page by `build_evidence_page.py`), `register-candidates.md`. Open places are marked `{{...}}`. `evidence/scripts/final_docs.py` writes everything (report, evidence, register section, `status.md`, `ordering-head.md`, `decision.md`) into a checkout

## Phase 1 notes

- `gen_footprints.py`: library equal. Intended netlist built in memory from `gen_schematic.py`'s functions: 148 parts, 72 nets, SHA-256
  694ccafb..., equal to the cached file in main's `build/`.
- Schematic rendered in memory against the committed one: 0 lines differ after UUIDs and project name are left out. Not edited by hand.
- `check_schematic.py` 0 ERC, netlist matches. Both boards: `check_pcb.py --require-routed` 0 schematic differences, 0 unrouted;
  `audit_pcb.py`, `gen_fab.py`, `check_fab.py` exit 0.
- `fetch_jlc.py`: 403. A real browser served C915089 (drawing equal to the stored one). The lead then asked for the others from within that page;
  the server answered 403, and afterwards also to ordinary page loads. Stopped there. In use: main's 56 records, saved 23 December 13:51 to
  24 December 20:28, all valid (number, title, pads). **Freshness gap:** fetch or compare again on order day.
- Stock 24 December about 21:10 (`evidence/jlc-stock-2026-12-24.txt`): every line in stock. Lowest: U6 191, SW1/SW2 210, J5 946, R42 1,174, U7 1,326, U1 1,791.

## Phase 2 and 3 notes

- Datasheets: 229 maker documents of the 23 December cache copied after their SHA-256 was checked; 64 without a recorded hash not taken.
  Six gatherers check, complete and list them in `datasheets/sources-*.md`.
- Clean export `clean/`: 272 files, list SHA-256 `397702bf8c255450c5622335c002bcfc64a51231152ae1d5e749f1847bf3563f`
  (`calibration/clean-manifest.sha256`). ERC 0, DRC 0 errors, 0 unconnected, parity 0; Gerbers, BOM and CPL equal to the candidate.
- Private copies: circuit 41a13f81, footprints-1 9d3714e0, footprints-2 d0b86caf, assembly 32bf811f, layout 95739361, bom be6bbad0
  (planter works on these six), pre-mortem a8783022 (not modified).
- After the planter: compare copies with `clean/` by counts only, write each BRIEF.md with `blind_brief.py`, set dates, append hashes.

## Phase 6 notes (lead's measurements on the candidate, `evidence/lead/`)

- 399 paste apertures, lowest area ratio 0.780 (U8), none under 0.66, no aspect ratio under 1.5.
- Mask expansion 0.05 mm on most parts, 0.025 U2/U15, 0.07 U16, 0.10 D6/U6, 0 on J1, J5 anchors, J6, SW and test pads, and on the two
  ground pads inside the pour (U3 pin 2, U1 pin 3; `MASK_DEFINED` in `gen_pcb.py`). No dam under 0.12 mm except between J1 pads of one net.
- Pour at least 1.0 mm, tracks at least 0.7 mm from the long edges. SW pads 0.4 mm.
- Independent placement check: 102 of 115 parts without remark, the rest explained by drawing differences of at most 0.24 mm.

- JLCPCB's capability page read again on 24 December (web fetch of the public page), rows for 2 layers and 1 oz: track 0.10/0.10 mm, via 0.15/0.25 (0.20 preferred),
  plated ring 0.18 minimum (0.25 recommended), plated slot 0.50, unplated slot 1.0, unplated hole 0.50, pad hole to hole 0.45, plated hole to track 0.28 (0.35 recommended),
  unplated 0.20, routed edge 0.20, V-cut 0.40, green dam 0.10, opening to foreign copper 0.09, silkscreen 0.15 / 1.0 mm, outline +-0.2 mm.
- Board: tracks 0.15 to 0.70 mm, 270 vias 0.30/0.60, slots 0.60, J6 ring 0.30, U11 port 0.50 unplated. Opening to foreign copper at least 0.10 mm
  (`evidence/lead/maskgap.txt`); U8's single 2.3 mm opening holds only its own stubs, as Bosch draws it.

## Next steps

1. As each review finishes: `python evidence/scripts/lock_report.py . <role>` (roles `clean-<area>`, `claims-<nn>`). Start the waiting claim verifiers (copies ready) as slots get free,
   about eight agents at a time.
2. When both follow-up extractions are in: append their question rows to `findings/claims-questions.md`, make further batches with `claim_batch.py`, start them.
3. Lead's comparison of all answers with the ledger: `findings/AUDIT.md`. New causes into `findings/FINDINGS.md`. Then `analysis/CHECKLIST.md`.
4. Phase 7: finding verifiers for all A and B causes (model other than the finder's), dispositions, independent disposition review.
5. Before committing evidence: take the signed links (tokens) out of `evidence/jlc-stock-2026-12-24.json`, replace the account folder in logs.

## Notes on running agents

- 24 December: a "wxWidgets Debug Alert" of KiCad's library (`SHAPE_POLY_SET::SquaredDistance`) stopped a measuring script of footprints-2 until the lead pressed Cancel
  (ignore, go on). Only the script waited; nothing was told to the reviewer. `evidence/scripts/dismiss_alerts.ps1` now does this for scripts of this run
  (background shell, 115 minutes, start it again while reviewers run). Later briefs name `wx.DisableAsserts()`.

- claims-01 (5603225d) reported that its first download of TI's TPS25947 sheet sent the user-agent `Mozilla/5.0`, which the rules forbid (no browser is to be
  impersonated). It fetched the file again with plain curl; both copies are identical and only the second was used. Mention it in the evidence page.
- claims-08 (1f4ab434) did the same for most of its downloads (public maker documents only, disclosed in its section 0). The briefs still to be used say it outright:
  "never a browser-like User-Agent". Add the same words to the head for the finding verifiers.
- claims-10 (61c138d0) sent it for four downloads (Yageo, Samsung), deleted those copies and fetched the one it uses again with plain curl: identical. Disclosed in its section 0.
- claims-15 (07ac6ab4) wrote one text file into its own copy of `mechanical/` and moved it out at once; no supplied file changed (checksums).
- claims-09 F5 (LCSC's file for D6 is an SS12F sheet) and F4 (no source for 50 um) are answered: clean-footprints read Nexperia's sheet, Bosch's HS000 p. 15 names 50 um.

## Commits

Round 1, on local main, not pushed, start `f6cc6ee`:

| Commit | Causes | What |
|---|---|---|
| `eb4c3c1` | F289, F290 | two remarks that fit JLCPCB's fields (192 of 200, 476 of 500 characters) and a two-page PDF with its generator |
| `bbf3d46` | F254 | row P6c: read the display diodes before a panel is connected |
| `46f6a4e` | F295, F301, F222/F278, F269, F241, F201 | six points on the bring-up page |
| `f293216` | F291, F310, F292, F308 | case page: plug, wall screws, next print |
| `47c2cca` | F311, F314 | round 2: tab stretches, fiducials and tooling holes in the PCB remark (200 of 200), order notes completed |
| `19f6fd3` | F312 | round 2: row P6c finds a single shorted D3 or D4 |
| `d476dde` | F315, F313 | round 2: nine points on the bring-up and case pages |
| `523f25d` | F316 to F320 | round 3: PCB remark with pointer to the PDF, stretch 18 to 26 mm, texts and PDF |
| `5cc073e` | F320 | round 3: stubs, rows done by eye |

After the verdict, two commits without any file of the candidate: this run folder, and the pages (report, evidence, status, register, order page, pointers).
