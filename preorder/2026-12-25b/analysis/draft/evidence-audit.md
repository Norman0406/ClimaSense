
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

