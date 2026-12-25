# Proposed dispositions by cause

Scope: candidate `aa674ed` (hardware as `f9a6a2f`), five PCBs, two assembled, supervised prototypes, a multimeter only. Dispositions as in `docs/hardware/review-policy.md`.
"**Fix now**" = corrected in the last round of this check, before the order, together with the planned text corrections. The planned board and pages are in `planned/`, compared with today's in `planned/board-changes.txt`.
"Existing" = the check already stands in the project's order, unpowered or bring-up pages. "Firmware list" = goes to the firmware work after the check; no unit runs unattended before it.
IDs, sources and results: `FINDINGS.md`. T numbers: `TEXT-CORRECTIONS.md`.

| ID | Proposal | Why delay would or would not help | Action, expected result, stop, fallback |
|---|---|---|---|
| F401 | Test on prototype | Only firmware can change it. A wrong reading switches loads off, nothing is damaged | Existing: bring-up step 7, ten cold starts per charger with three readings in a row. Fallback: a fixed 5 V charger |
| F402, F446 | Test on prototype | No document of TI covers a current pin driven from outside, so only the board can show it. Nothing relies on it before unattended use | Existing: cut-off by wire, twice per unit; T17 to T19 name its limit (about 1.6 A) and the slow rise. Stop: does not switch off. Fallback: R22 3.9 kohm after a review, else no unattended use |
| F403 | Test on prototype | For less than 0.6 ms the limit is 2.7 instead of 2.0 A. The switch, the tracks and the source stand that. A smaller C49 would worsen the reading | Existing: count of dark boards in the one-hour load test |
| F404 | Test on prototype | A cold reading finds it before power | Existing: rows P3a and S2 (6.35 kohm to ground). Stop at a missing link or about 4.7 kohm |
| F405, F473 | Test on prototype | 0.14 V of margin in the worst case after the change to 3.35 V. A higher rail would pass the module's limits, a lower threshold would let the module run below its own | Existing: TP2 3.30 to 3.41 V, count of unexplained restarts in the one-hour test. Stop: any. F473: the unused lockout goes to the firmware list |
| F406, F408, F409, F455, F460, F461, F483, F485, F494, F503, F504, F505, F506 | Defer (firmware list) | No order file changes them; both units run supervised until they are done | Written or named for the branch `firmware-2.0-prep`; each unit gets the qualified image of step 6 |
| F459 | Defer (firmware) | Only a crash in the last second of the gas sensor's heating passes Sensirion's 10 s; normal use ends it at 9.0 s, the cut-off at 9.5 s. No board part changes that | Written on `firmware-2.0-prep`: the crash path switches the sensors off first. Before the first power with U7: the image of step 6 has to contain it |
| F407 | Defer (text of the firmware) | The small module takes about 0.1 mA; its supply follows the sensors | One sentence in the portal. Known since 19 December |
| F410 | Test on prototype | The footprint is right; only a module fitted the wrong way round is lost, not the board | Existing: step 10, comparison of the labels, link of 5V to TP28 or GND to TP4 before power |
| F411 | Check at order | The oven's band cannot be tuned for one order; the same service soldered this sensor on revision 1.0. Accepted on 13 December | Peak in the remark, message with a request to object. Times and heating rates in point 7 of the message; the standard profile was accepted on 13 December. Stop: an objection |
| F412, F413, F430 | Check at order, then look on receipt | Little solder is the design of the slots; a poor leg is seen from outside | Existing: inspection by JLCPCB, photographs of the four legs, step 1 before the first cable. Stop: a leg without wetting |
| F414 | Test on prototype | A bridge between pins 5 and 6 reads as a short without power | Existing: row P3, joint record of U15. T24 names the easier pads TP1 and TP32 |
| F415, F477, F478 | Check at order | The tab stretches are in the remark, the message and the production file | Existing: cutting procedure in `ordering.md`. Support pins under the sensor end: omit, the tab at 103 to 109 mm holds it |
| F416, F492 | Test on prototype | Case, not board: the front can be printed further out | Existing: radar with and without the front; T32 gives the distance |
| F417, F421, F482, F497 | Defer (next revision) | Calculated below the parts' limits; interference would show on the first unit | Existing: step 8 sensor bus, microphone, both orientations of the plug. Reopen on errors that appear with audio or on failed programming |
| F418 | Test on prototype | The board already has no metal at the antenna; what is left is case, screws and panel | Existing: `rssi_dbm` with the case off and on, with and without screws. Fallback: nylon screws |
| F419, F420, F431, F432, F439, F468, F469, F472, F479, F480, F481, F493, F495, F496, F499, F502 | Closed or next revision | Below every limit of a maker or of JLCPCB; no loss shown | F432: JLCPCB sees four openings in the paste layer and takes them as drawn. F495: see its row in `FINDINGS.md`; not taken up although the board is opened, no loss shown |
| F422 | Check at order | The makers' sheets count, not JLCPCB's records | T3: point 5 of the message; the remark forbids baking U6 and U7 |
| F423 | Closed | Decided on 13 and 25 December: the low divider drains the leakage of D6 | - |
| F424, F474 | Check at order | A shortage shows before payment | Existing: stock of all lines on the day; U6, SW1, SW2 and J5 are the thin ones |
| F425, F426, F433 | Check at order | Paste and mask are chosen and calculated; a change now would be new and untried | Existing: X-ray of U6, U7, U8 and U11, pictures of the production file |
| F427, F428, F445, F484 | Test on prototype | Accepted pair of panel and socket | Existing: ribbon mark, fit check, T5 with ten correct images. An extra reading at TP11: omit, a correct image shows more |
| F429 | Closed | The firmware never enables that output | - |
| F434, F440, F501, F507 | Closed (rejected) | See the results | - |
| F435, F491 | Test on prototype | Optional module, fitted by hand after the board works | Existing: step 10. LD2410S: reports with a recurring pattern. Fallback: the LD2412 or no radar |
| F436, F476, F490 | Test on prototype | Handling with a probe | F476 closed by the move of TP1. T10 names TP32 and TP8. Bring-up already forbids probing the display's high voltages |
| F437, F467 | Closed | Colour only; the placement preview shows the turn | - |
| F438, F486 | Test on prototype | An offset is measured on the unit and corrected outside the board | Existing: "Its own heat". T14 gives the formula, T15 the panel's limit with the LD2412. Reopen for the next revision if the radar alone lifts U5 by more than about 3 K |
| F441, F466, F470, F500 | Test on prototype | One assembly fault at the feedback can cost one module: accepted by Norman on 18 December for one prototype. A new part would add joints of the same kind | Existing: stripe of D6, rows P4, P4a, P4b, F1 to F4, feeder and joint records, clearance of step 3 |
| F443 | Test on prototype | The diode reading finds it before the panel is fitted | Existing: row P6c |
| F444 | Test on prototype | Normal behaviour of the fuse | Existing: T2 to T6 of the fuse tests; T20 sharpens the sign |
| F447 | Test on prototype | The switches limit it; both are off at the first power | Existing: P1 at J6 pin 8 and TP28, step 10 after soldering |
| F448 | Closed | 238 mA at least against a measured peak of 191.7 mA | T16 (voltage across the switch) as a cheap look while the radar runs |
| F449 | Test on prototype | A lost reading, no damage; the slope at switch-on is outside the sentence or harmless (verified-second-b) | Existing: count of SHT45 failures in the one-hour test |
| F450, F451, F453 | Closed for supervised use | Accepted by Norman for supervised use. A clamp or leaving out R45 and R46 adds a new path or a higher plug-in peak | Existing: list "before unattended use" (heat test, supply, cut-off proven). Not cleared for unattended use |
| F452 | Closed | 0.22 W at most | - |
| F454 | Test on prototype | Only a cold reading or both plug positions show it | Existing: rows S1, S1a, step 7 with the plug turned |
| F456, F463 | Closed | Misuse against the page's rules | Existing: portal warning, step 6 |
| F457 | Closed | Electrically allowed: a port that offers 1.5 or 3 A gives it | The pages' rule stays the stricter one |
| F458 | Test on prototype | A weak short behind R14 shows cold | T22, T26: red on TP3 to ground, stop below about 105 ohm |
| F462 | Closed | No fuse of the chip is written on this board | Recorded with the decision on the 3.35 V rail |
| F464 | Check at order (text) | Six parts stand closer than 2.5 mm to an edge without a rail; moving them would undo the sensors' isolation. The rule guards against stress from separating and clamping, which these edges do not see | T1 (remark), T3 (point 4 of the message). Stop: JLCPCB wants them moved |
| F465 | Fix now | see below | R 0.75 mm in the outline; T36 for the production file |
| F442 | Fix now | see below | C50's lands; an open joint there would only make U15 faster |
| F518 | Fix now | see below | the four vias of the button frames |
| F498 | Defer (next revision) | The paste equals Sensirion's own recipe within 1 %; more paste brings bridges and tilt. The gap cannot be measured on the finished board | Existing: X-ray of U7. T49: two short tracks may go in a next revision |
| F517 | Closed on the owner's decision | U15 stays at 2 A; no fixed charger, the firmware adapts the load. A fault behind U15 never gets more than the weaker of charger and U15. On a weak charger an overload ends in restarts instead of a latch | T41. Firmware: source by CC (IO1), own current (IO2), USB-A by its joined data lines (idea, untested). Not covered: a short ahead of U15, stays on the list before unattended use |
| F471 | Fix now | see below | R53 750 ohm; T39, T44 to T46. On the board: TP33 near 0.25 V with RESET held |
| F488 | Closed | Known, calculated, inside the absolute limits | - |
| F475 | Closed | - | T9: the computer's own port |
| F487 | Test on prototype | The X-ray of U11 shows the joint | Existing: X-ray "all five small pads are soldered". A further diode reading: omit |
| F489 | Test on prototype | Accepted by Norman on 16 December; only sound shows whether it works | Existing: microphone test; T13 gives numbers |
| F508, F509 | Check at order (text) | Free before the order, not afterwards: both boards get the same stencil | T1, T5 |
| F515, F516 | Closed | At most 15 mV of difference at 2.2 A, 0.3 % of 5 V; no page measures the drop across U15 | - |
| F510, F511, F512 | Defer (case model) | Not part of the board's order; the case is printed at home. F512 (A): Bosch forbids direct light on the lid of U8; accuracy only | T31: before the first print, a hood over U8, not only closed slots |
| F513, F514 | Defer (case) | Seen at the first fitting; air the case before use | Existing: case materials check of step 10 |

## Corrections planned for the last round

| ID | Correction | Why now | Proof on the trial copy | What it costs |
|---|---|---|---|---|
| F471 (A) | R53 750 instead of 330 ohm (0402WGF7500TCE, C25132, 843,792 in stock on 25 December), same lands | TI's 5 mA for the RESET pin has no exception for pulses; no multimeter shows the pulse, and it cannot be put right later without 0402 rework | 4.6 mA at most (3.434 V, R53 1 % low); EN held at 0.26 V, at most 0.52 V, limit 0.75 V; release unchanged | One more line in the parts list. In a steep collapse of the 3.3 V supply the reset takes hold 8 to 9 us later: at most 39 instead of 30 us below the flash's 2.7 V in the five cases calculated |
| F442 (B) | C50's lands 0.45 x 0.55 mm at +-0.475 (gap 0.50, 1.40 over all) instead of 0.40 x 0.50 at +-0.40 | The owner wants it. The land of the first draft, 0.53 x 0.55, had left the maker's range; this one is inside all three of Fenghua's ranges and reaches 0.20 mm beyond the part like the board's 0402 resistors | rule check, audit, order file check | none |
| F465 (A) | Inner corners of the slots and of the cut round U5 drawn with R 0.75 mm | The remark has no room for a sentence; JLCPCB does not take slots with sharp corners | same; the case's fins stay inside the cut (`reports/verified-second-a.md`, F465) | none |
| F518 (C) | The four ground vias of the button frames beside the switches instead of under them | The verifier would leave them; the owner wants it, and the board is opened anyway | same; all four frame lands keep a via of their own | one stitching via fewer (32.2 / 3.0) |
| F464, F508, F509 | Order text T1 to T5 | Free now, impossible afterwards | the check script passes: 198 of 200 and 498 of 500 characters | - |
| PDF of the order | Dropped on the owner's word: "we are not going to submit a PDF. Our order remarks need to fit in the field" | - | T1 to T4, T35 to T37 | What JLCPCB no longer reads is listed in the page (T35) |

Trial: the planned board was built once with today's tracks kept and once routed from scratch; every step of both passes (`planned/checks.txt`).

## Points of the stopped run of 25 December

| Point | Where it stands now |
|---|---|
| C49 behind R22 | F402, F403 |
| Lockout after brown-outs | F473 |
| Rollback of an update after 10 minutes in the restricted mode | F409 |
| LD2410S supply follows the sensors | F407 |
| Pull-down on IO2 | F406 |
| USB Power Delivery | F401 |
| Forced cut-off to be proven | F402, F446 |
| U11's paste | F426 |
| Reflow | F411 |
| J1's shell legs | F413, F479 |
| J5, SW1, SW2, J1 depend on JLCPCB's drawing; U12 turned by 180 degrees | placement preview (existing); a turned U12 does not answer at 0x29 in step 7 |
| Metal within 15 mm of the antenna | F418 |
| Long bus lines at the sensor end | F417, F482 |
| +5 V through single vias | F507 |
| End of production of the microphone (TDK) | `next-revision.md` |
| C2012X7R1H475KT0A0S in no TDK document | open line in `ordering.md`, Norman opens TDK's page once; value, voltage and land fit either way |
| Packing in bubble wrap | remark, message, choice of ESD bags |

## Checks proposed by reviewers against existing coverage

| Proposed | Proposal |
|---|---|
| TP1 to ground and to TP8 before the first power (redteam-2) | Exists for ground: P1. To TP8: omit, 0.40 mm of masked copper, no bare metal within 7.6 mm |
| TP34 to ground 6.35 kohm before power (F404) | Omit: row S2 reads the same |
| TP1 to TP32 before power (F414) | Combine with row P3 (T24) |
| Diode reading over D6 (F441, F466, F470) | Exists: P4a |
| Diode reading at the display's pads (F443) | Exists: P6c |
| J6 6-7 and 8-9 before power (F447) | Exists: P1 and step 10 |
| TP3 to ground, below about 105 ohm (F458) | Keep, combined with row P1 (T22, T26) |
| TP2 to ground 470 to 503 ohm (F470) | Omit: row F2, third reading, is the same pair |
| TP35 with the plug both ways (F454) | Exists: step 7, rows S1 |
| TP11 at 3.0 V or more after a refresh (F484) | Omit: ten correct images show more |
| TP12 and TP15 to TP3 in diode mode (F487) | Omit: X-ray |
| Hold RESET and read TP2 (F500) | Omit: P4b reads the leakage cold |
| Voltage from TP32 to TP28 with the radar running (F448) | Keep (T16), seconds of work |
| Kapton tape on J1's rear legs (F476) | Omit: TP1 moved |
| Support pins under the sensor end while printing (F478) | Omit |
| Program both boards once over a 2 m cable (F497) | Omit: step 5 and step 7 use the real cables |
| Closed case for 2 to 3 h, panel's back (F486) | Keep, combined with the supervised day (T15) |

## Independent disposition review and how it was resolved

`findings/disposition-1.md` (M2, locked 20:55): all 118 causes by ID, every text item and every proposed check. **No hold.** It agrees with every disposition; the four board changes are right by its own look at the planned board. It names F517 as the cause closest to a hold (TI's "must" stands in a
section TI excludes from its specification, and Norman decided it) and F498 next. Its objections concern the order's text:

| Objection | Resolution |
|---|---|
| "All ICs" may not cover the sensors U5, U6, U8, U11; D6's smaller paste openings are protected by no remark | Taken over: "all U parts, J1, J5, D1, D6" (T1, T5, T37). The lead read the margins from the board: D6 -0.10 mm, U6 -0.125 mm, special openings at U7, U11, U13 to U15 |
| J5's lock left the assembly remark | Taken over: "Leave J5 lock as delivered". The sentence "Pick them as their makers require" made room, nobody could act on it |
| Reflow times, pick-up limits, the unplated hole, J1's rings and the place of tooling holes went with the PDF | Taken over as point 7 of the message with its own stop (T3, T35, T40). The figures were compared with the PDF's text and the makers' sentences quoted in `ordering.md` |
| The bring-up's feeder list misses R53 (T7) | Taken over |
| T5 lists Q1 among the parts named now | Taken over: Q1's openings equal its lands |
| T8, T21, T28 only if the list of 24 December is worked off | Ticked off by the lead, row by row: joints of U3 (T11), own heat (T14), P1 front C (T23, T27), TP1 row (T25), BOOT reading (overtaken by TP36), the case's two rows on the buttons (T29), first print (T31), wall screws (T30) |
| T15: prefer the thin probe | The page keeps both; the chip reading is the one every unit has |
| D5's bar on the silkscreen is cut into three dashes | Accepted, cosmetic |
| F498 "Closed" should read "next revision" | Changed |

Checks: every keep, combine and omit agreed; no further check proposed.

## Late findings: the eight reviews of the last candidate

Board and order files stay as reviewed. The order's text was changed once more on Norman's word (21:41, 22:35, 23:02), beyond the skill's three rounds, text only, commit `51b6e13`.
"Fix now" = done in that commit.

| ID | Proposal | Why delay would or would not help | Action, expected result, stop, fallback |
|---|---|---|---|
| F519, F520 | Fix now (text) | Free before the order; a tab in the wrong place cannot be undone | Remark and point 3; the production file shows the tabs. Stop: a tab outside the stretches |
| F521 | Fix now (text) | A forbidden vacuum pick-up would lead to hand placement or a question | Point 7 |
| F522, F524, F525, F526, F527 | Fix now (text) | Words in texts that are sent anyway | Points 3, 4, 5, 7. Stop as in `ordering.md` |
| F523 | Fix now (text) | A bridge under U15 is seen only by X-ray or by the cold reading of row P3 | Remark and point 8. If JLCPCB refuses a picture, the owner decides before approving what replaces it |
| F528, F529 | Fix now (text) | One wrong plug can cost a panel | Steps "arrival", 9 and 10 of the bring-up |
| F530, F531 | Defer (case) | Printed at home, after the board | List before the first print in `rev-2.0-case.md` |
| F532, F534 | Defer (next revision) | No loss shown on this board | `next-revision.md` |
| F537 | Closed | Both ways of L1 work; only noise differs | - |
| F533, F535 | Closed | F1's lands are exactly Bourns' (the finding read the drawing the other way round); the capacitors' lands are a little longer than Samsung's non-binding table; 0.32 mm is more than the print's tolerance | - |
| F536 | Defer (before unattended use) | Needs a hard short first; a person can pull the plug on the bench | Point 4 of the list covers a shorted U15: supply of at most 3 A by its maker's word, heat test at 15 W. Reopen if a U15 fails after a short on the bench |

Causes known before that a late review rated higher or gave a new proposal for:

| ID | Late review | Proposal |
|---|---|---|
| F446 | loss-operation 5: R22 6.8 instead of 4.7 kohm, so that the switch-off through IO2 latches up to 2.36 A (typical; 1.94 A in the worst corner) and not only to about 1.6 A | **Not changed.** With 6.8 kohm the signal at no load is only 4 to 7 % above the breaker's threshold, today about 40 %; the reviewer's own worst corner latches only above 0.35 A. Norman kept 4.7 kohm on 25 December (compared with smaller values only). A gentler rise of IO2 would reach the first threshold before the second at every current; it needs short pulses into C49 (no converter in the chip gives an analog level) and is unproven. The internal pull-up first latches from about 1.74 A up. Nothing depends on either before unattended use, R22 can be changed by hand. Before that release the threshold of each U15 is measured by wire, then R22 is chosen (5.6 to 6.2 kohm if it lies near 0.61 V: late-check). The value is noted as an alternative in `rev-2.0-system.md` |
| F517 | final-circuit-c5 F1 and loss-operation 2: A by the letter ("must be rated higher") | Norman's decision of 25 December stands (no fixed charger, the firmware adapts). Both reviewers find no effect in normal use and no added hazard |
| F464 | final-assembly-c5, final-footprints-c5, loss-operation 1: A, JLCPCB's 2.5 mm; get its yes before production | Check at order. Production file and placement are approved by hand only after a clear answer; until production starts the order can be cancelled. The ordered board of revision 1.0 had 13 such parts |
| F449 | loss-operation 3: A by the letter (supply of U5 rises at about 31 V/ms, limit 20 V/ms) | Test on prototype as before; the sentence is about changes between the lowest and highest supply, the named effect is a reset, and the firmware resets the sensor afterwards |
| F401, F402, F406, F407 | final-circuit-c5 | As before; F401's three readings are written on `firmware-2.0-prep` |
| F411 | five reviews: a narrow window between U4 and U6 | Text: fixed limits first, aims named, JLCPCB states its values |

**Check by a second model** (`findings/late-check.md`, M2, locked 23:37): no hold; every disposition agreed, one finding rejected in part (F533, the fuse's lands). Its objections:

| Objection | Resolution |
|---|---|
| A refused X-ray of U15 stops the order, although row P3 finds the bridge cold | Taken over: asked for, no stop (`ordering.md`, step 3) |
| No action if JLCPCB answers that its SCD41 were already baked | Taken over: another lot, or no approval |
| "We proceed at your risk" is neither yes nor no | Taken over: Norman decides on such an answer before anything is approved |
| Slow rise of IO2 is no plain pin action and unproven | Taken over here and in the register; the firmware thread was told to use short pulses or the pull-up, and that only the bench can prove it |
| Step 10 allows touch-up at J1, step 1 forbids it | Taken over: no hand work at J1 without a review |
| Reading at TP34 during the first power (a partial short U15 does not see) is lost | Taken over: one more point in step 4, no new gate |
| U15's input slew in a hard short is lost in the comparison | F536 |
| Points of the final reports without an ID | Table `analysis/FINAL-COVERAGE.md` |
| Photographs and reel labels that the cold readings already cover should be optional | Kept as requested: they are a condition of the first power since 18 December and cost one sentence; `ordering.md` already says who decides if one is refused |

## The fresh reader's points (F538 to F546)

Text only; the board and the three order files stay as they were reviewed. Independent judgement: together with the prosecutor's points, see below.

| Cause | Disposition | Could it fail, and what would be lost | Why not more, why not less |
|---|---|---|---|
| F538, F540 | Corrected | A tab on SW2 or J1; a torn or dusty humidity sensor. Both units | One word each in the remarks, which are read before anything is made |
| F539 | Corrected | The older SCD41 allows 235 C only; both units | The rule to ask before paying existed, the question is now ready to paste. Another number is a stop |
| F541 | Corrected in the message, no stop | A weaker click of two buttons | Alps heads the section "Recommended conditions"; Norman took JLCPCB's profile as it is on 13 December; revision 1.0's buttons are another part, so they prove nothing. Both buttons are pressed in the bring-up |
| F542 | Closed | Too little solder at U7 | Same volume by calculation, X-ray of U7 on both boards |
| F543, F544 | Corrected | A question of the supplier, or a stop without a reason | One sentence each |
| F545 | Closed (rejected) | - | Outlines of both drawings compared by the lead |
| F546 | Defer (next revision) | A turned D6 seen later | Message, preview and cold checks look at the stripe |

## The prosecutor's points (F547 to F552)

The prosecutor argued against the order and closed with: the order need not wait for the board. The three order files and both remarks are untouched; three pages changed (`237d18b`).

| Cause | Disposition | Could it fail, and what would be lost | Why not more, why not less |
|---|---|---|---|
| F547 | Corrected | A slipping clip puts 5 V on the module; one unit | The proposal is gone, the review of the load was already required. No other place is prescribed now, because the firmware for this test does not exist and the page already asks for a review |
| F548 | Closed | Nothing on a board; Norman would have read a margin that is too good | 54 to 99 mV after a radio burst, calculated; a restart needs a drop of 141 mV |
| F549 | Closed | Nothing: the final remarks pass the same check | Run again on the final text, log kept |
| F550 | Corrected | Nothing: the order page was right | One half sentence |
| F551 | Closed | A layout finding in figures might be judged wrongly | F507 was calculated again by a verifier and its path followed by the prosecutor; F469 is bounded by the switches themselves; the report's gaps say it |
| F552 | Test on prototype | 5 V on the module at first power; one unit | One touch of two pads on the back in a row that is done there anyway. No board change: 0.20 mm is twice JLCPCB's least gap and the board is reviewed |

Doubts without evidence: D1 (screws beside the antenna) is F418 with its test and nylon screws as fallback. D3 and D4 (two drawings the prosecutor could not get) are gaps of that report only: both drawings are in the register and were compared by the footprint reviewers.

## After the last disposition check (`last-check`, M2)

No hold, F545 rejected as proposed, every disposition agreed in substance. Its objections:

| Point | What was done |
|---|---|
| F552: single points at the same 0.20 mm (one +5V via, three signal vias on the front) | "The only such place" corrected everywhere; TP32 to TP8 added to the same cold row (`9f1b0a7`). The points at USB_DP stay without a check: a via beside a track, twice JLCPCB's least gap, one module on one board at stake |
| F541: a stated breach of Alps' 40 s should go to Norman | Taken over in the stop paragraph (`9f1b0a7`) |
| F539: payment waits if JLCPCB does not name the reel's product number before paying | Loses only time. Letting the label photo after the order decide would change Norman's own rule: asked, not changed |
| F551: F469 missing in the report's gap | Added with its reason |
| F542: "the same amount of paste" | Now "the amount of a 0.125 mm foil", the lower end of Sensirion's range |
| F548: "calculated" missing in one row | Added |
| F549: the log does not name its input | Commit and file hash added |
| F550: the prosecutor's caveat, a partial bridge under U15 | Any bridge that conducts reads far below the tens of kohm of a good board in row P3. An X-ray is still asked for |
| D3, D4: no file named | D6: `docs/hardware/rev-2.0-system.md`, rows "D6 PMEG3020EP", and the footprint table of the evidence page. J1: rows "J1 TYPE-C-31-M-12" and "J1 HRO", same table |

The two changed sentences on the pages are the reviewer's own proposals; no further review follows. Board, order files and both remarks are untouched.
