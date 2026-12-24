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

@@CHALLENGES@@

### Deviations and mistakes

