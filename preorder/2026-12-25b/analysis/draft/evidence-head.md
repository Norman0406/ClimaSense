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
