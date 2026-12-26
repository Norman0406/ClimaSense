# Revision 2.0: pre-order check of 23 December 2026

**Ready to prepare order** · 24 December 2026

Five PCBs, two of them assembled, for supervised prototypes. Ordering and paying stay with Norman.

**Decisions for Norman: none is needed to place this order.** One stays open and comes before a unit runs unattended. The board was not changed. Your decisions of 22 December (R14, heat, C24) still hold.

**Know this before you pay:** the bypass diode (D6) leaks more current when it is warm, and its maker gives no limit for that. If a warm unit restarts, its processor module and perhaps its display could be damaged. A damaged module cannot be repaired at home, and a power cut would restart both units. On the open bench it is very unlikely, because the board stays cool. Let a closed unit cool down before you plug it in again.

- **The open decision:** before a unit runs unattended you either accept this risk or have D6 swapped by hand on both boards. That is two solder joints each, then the cold checks and the first power-up again.
- **The alternative now:** diodes that leak about twenty times less fit the same place, and JLCPCB has them in stock. They protect the 3.3 V converter less each time you unplug: by calculation about 0.35 V instead of 0.26 V, where its maker recommends at most 0.3 V. Changing now would mean new order files and another review.
- **I recommend** ordering with the present diode. Only the finished units show how warm D6 really gets. If you would rather change it, say so before you pay.

**What changed.** The board and the order files are the ones of 23 December, with the stencil openings for the USB socket (J1). This check corrected only texts:

- **PCB order remark:** a break-off tab could still have stood beside a small capacitor (C40), a radar switch (U14) or the ends of the milled slots. Those stretches are now excluded, and JLCPCB is asked for one tab that holds the sensor end.
- **Bring-up checks:** two of them would have rejected good boards: solder "in every slot" of J1 seen from the back, and a high resistance across the bypass diode (D6). One reading is new: it shows that D6 is soldered.
- **Case:** a short list of checks, once per printed case and before the panel goes in, protects the display glass and the sensor island. It starts with the board's thickness.
- **Radar and case:** the case page could be read as an order to solder the radar into both units before the tests that must come first. It now sends you to the bring-up steps.
- **Heat:** do not press RESET on a board that is hot to the touch. A bare board that gets too hot to touch on the bench is a fault: leave it unplugged.

**What stays uncertain**

- Nothing of Revision 2.0 has been built or measured. Every margin below is calculated.
- **Chargers:** many 3 A USB-C chargers may not work with today's firmware. Nothing breaks. A fixed 5 V charger works, and firmware can fix it without a new board.
- **Wi-Fi range:** the antenna sits above board material, where Espressif recommends free space. If the range at the place of use is too short, only a new board really cures it.
- **USB socket:** the paste fills only about a seventh of each slot. The joint is formed mainly on top of the board. Its strength is untested.
- **Case:** with bad print tolerances it can press on the glass, bend the sensor island or miss the BOOT button. All of that is fixed by sanding or reprinting.
- **JLCPCB** has not promised to follow the remarks. Its production file and placement preview show it before production.

**Still open before any unit runs unattended:** the list in the [bring-up page](rev-2.0-bring-up.md#before-unattended-use). The heat test may well fail, and then unattended use needs a new revision.

0 design holds · 50 resolved · 12 to check at order · 35 prototype tests · 40 deferred

## Technical evidence

Full run, Balanced profile. Lead Claude Opus 5.6 at xhigh. M1 is Claude Opus 5.6, M2 Claude Opus 5.5. [Roles, efforts and deviations](rev-2.0-preorder-evidence-2026-12-23.md#review-quality).

- Local main checkout (`refs/heads/main`), called `<repo>` in the logs. Start commit `95c2111fdc5f66b8de6a34a1a608e0729a1ca1fc`, reviewed candidate `366d497f97480d55f29e5cefa8420926b5e57ec7`. `git diff 95c2111 366d497 -- hardware firmware` is empty: the commits between change documents only.
- Run folder `preorder/2026-12-23/`. Evidence: [`rev-2.0-preorder-evidence-2026-12-23.md`](rev-2.0-preorder-evidence-2026-12-23.md). Previous report: [19 December](rev-2.0-preorder-check-2026-12-19.md). Nothing was taken from it except the result of the case program (see Gaps).
- Freeze: 24 December 2026, commit `366d497` with the three files below, recorded in [current status](current-status.md). Later commits change documents only.

Order files, in `preorder/2026-12-23/order/`:

| File | SHA-256 |
|---|---|
| `climasense-2.0-gerbers.zip` | `3d76385446b8e71fc44fc69b669073b2be7679a2afd9380157ef2ebe842dad47` |
| `climasense-2.0-bom.csv` | `e453c2535804b05ff09c7a13af9b53353badb6da366d30c793e242a7ef3ae78b` |
| `climasense-2.0-cpl.csv` | `02ffc2b36b7e9c30f31d21c29b57b8c4bfcc143239330a883a79dff8bd1d82e5` |

The set has 55 BOM lines and 111 placements. The two remarks for the order form are in [`ordering.md`](ordering.md) at the candidate commit. The PCB remark has 2,409 characters.

## Reversed decisions

None. One instruction from the decision on J1's stencil openings was corrected: the joints are judged from above, not from the back.

## Disposition by root cause

139 causes from all reviews: 137 have a disposition below, two are gaps (F54 and F55, under Gaps). Related causes share a row. Findings of priority A or B were checked by a reviewer of the other model or, for wording, by the lead against the files. Two independent reviewers went through the dispositions and found no hold. A third argued against ordering and asked for one thing first, that you decide on D6 (F65). The check of that point by the other model says the order need not wait if you are told, which is done above. No finding shows a fault that would lose the batch, need another PCB before the prototypes can be judged, or damage a board in supervised use as the instructions describe it. For a warm closed unit those instructions are what prevents the damage (F65). The only priority A is a firmware fault (F02).

"Verified" means confirmed by a reviewer who did not raise it. The full wording is in [`FINDINGS.md`](../../preorder/2026-12-23/findings/FINDINGS.md), the four policy questions per cause in [`DISPOSITIONS.md`](../../preorder/2026-12-23/analysis/DISPOSITIONS.md).

### Check at order

| ID | Prio | Scenario and impact | Evidence and confidence | Closure test |
|---|---|---|---|---|
| F05 | B | A tab beside a slot bridge, C40 or U14 can crack a part or tear a track on one board | Verified, distances measured on the board file. Remark corrected | Production file: no tab in the remark's 9 stretches, one tab at 103 to 109 mm of the bottom edge. Ask to move any other |
| F08, F26 | B | Too much heat in the oven or in drying harms the CO₂ sensor (U6) | Verified. Limit 245 °C, JLCPCB's process 240 ± 5 °C. The module (U4) and U6 share only about 5 s of common soldering time. [Accepted 13 December](../decisions.md#revision-20-jlcpcbs-reflow-profile-and-drying-taken-as-they-are) from Revision 1.0 | The remark states the limit. Before payment: product number 3.000.960. In the chat: no drying for U6; stop above 70 °C for U6 or U7, 45 °C for U12 |
| F23, F109 | B | Wrong packing harms the gas and humidity sensors of both boards | Verified. JLCPCB takes packing wishes after the order | Repeat the packing sentences in the order chat. Look at the bags on receipt |
| F09, F36, F41, F52 | C | A part is short on order day | 23 December: 55 of 55 lines in stock. Lowest: U1 27, U6 208, SW1/SW2 210. The microphone (U11) is end of life | All 55 lines orderable before payment, no substitute |
| F22 | C | JLCPCB changes a stencil opening | The remark does not name U2, U4, U5 and U12 | Compare the stencil in the production file with our paste layer |
| F25 | C | The panel is too narrow for JLCPCB's line | JLCPCB asks for at least 70 mm | Rails on the long edges only, width in the production file |
| F38 | C | Hidden joints of the gas sensor (U7) stay unseen | U7 is not on JLCPCB's X-ray list | X-ray of U6, U7, U8 and U11 confirmed before payment |

### Test on prototype

Steps, expected results and stops are in the [bring-up page](rev-2.0-bring-up.md), the [cold checks](rev-2.0-unpowered.md) and the [case page](rev-2.0-case.md).

| ID | Prio | Scenario and impact | Evidence and confidence | Test and fallback |
|---|---|---|---|---|
| F02 | A, firmware | A 3 A charger's Power Delivery messages look like a withdrawn supply. The unit restarts or stays in setup | Verified by calculation. All loads are off meanwhile, nothing is damaged | Step 7: ten cold starts per charger, `3.0A` each time. Fallback: fixed 5 V charger, or the firmware change below |
| F04, F94 | B | A weak or beaded joint at J1's shell legs lets the socket tear off | Verified. Slots 13 to 14 % full; paste beside the housing can leave visible beads | Step 1: fillet on all four legs from above, no beads. Doubtful: no plug. Fallback: rework by JLCPCB |
| F21 | B | Light through the grille disturbs the pressure (U8) and CO₂ readings | Verified; 22 % open. Size of the error unknown | Cool LED lamp on and off, then the slots taped. Fallback: a roof with open sides in the next print |
| F45 | B | Short Wi-Fi range | Verified as a missed recommendation, no failure shown | `rssi_dbm` better than about -75 at the place of use, bare and in the case. Fallback: another place or access point; next revision: antenna past the edge |
| F59 | B | One bend cracks both input capacitors of a pair; a short there is limited only by the charger | Verified in part. No tab from 28 to 57 mm | Cold rows P1 and P2, again before unattended use |
| F66 | B | A lasting short on the sensor supply: its regulator (U3) switches off and on with heat, and the firmware starts it again without end | Verified, about 0.7 W mean | P1 at TP3 cold, first readings at TP3. Firmware change before unattended use |
| F73 | B | The case presses on the display glass | Verified; 0.15 to 0.35 mm of room, 0.28 mm of print spread | Case page, before the panel goes in: pocket size and card. Fallback: sand or reprint |
| F74 | B | A radar module soldered in mirrored is damaged, perhaps with one processor input | Verified, accepted risk | Step 10: compare on a bare board, then one meter reading before power |
| F75 | B | Supply ripple gives false detections with the LD2410S | Verified by calculation, effect unproven | Empty-room comparison once a radar reader exists. Fallback: about 1 Ω and 100 µF at the module |
| F80 | B | The case's BOOT tab holds the button down or does not reach it | Verified, print tolerance | Ten starts in the closed case. Fallback: sand 0.2 mm or reprint |
| F81 | B | A thick USB plug touches the case opening and does not seat | Verified; 0.22 mm of overlap with the largest plug the standard allows | The real cable clicks in before and after closing. Fallback: file the lower edge |
| F83 | B | The case bends the slotted sensor island and can crack a capacitor | Verified; board 1.44 to 1.76 mm thick | Case page, before the panel goes in: measure the board, then two paper strips under light pressure. Fallback: sand the rest, 0.3 mm in all; a board over 1.65 mm may keep a hairline open |
| F90 | B | One of J5's 24 contacts stays open | Verified at the tolerance limit; visible, repairable | Look at all 24 joints, then the picture (step 9) |
| F91 | B | The pressure sensor's joints are too low | Verified by estimate: 29 to 53 µm against 25 µm. [Accepted](../decisions.md#rev-20-pressure-sensor-assembly-on-17-december-2026) | X-ray, sensor on the bus, pressure of both units compared with each other (1 hPa) and with a weather station (2 hPa) |
| F101 | B | Microphone levels miss the processor's guaranteed limits by 0.33 to 0.40 V | Verified on paper, [accepted 16 December](../decisions.md). The real pin settles near its rails | Silence against a repeatable sound at 16 and 48 kHz (step 8). Fallback: no sound data |
| F110 | B | An open joint at the converter's feedback pin (U2 pin 8) drives 3.3 V towards 5 V at first power | Verified; only a view of the pin shows it | JLCPCB's record or own look at pin 8 (F3). No record, no power |
| F65 | B | D6 leaks more when hot. While the module is held in reset, up to 0.27 s at every start, a D6 with three times the typical leakage lifts the 3.3 V rail over the module's limit above about 54 °C, a typical one above 72 °C. Both units can be hit | Verified by four reviewers from the maker's curve, no guaranteed maximum. About 50 °C expected at D6 in a 35 °C room, not measured | A closed unit cools to room temperature before it is plugged in again. `chip_temperature_c` at most 15 °C above the room on the day in the closed case. Before unattended use also a diode that leaks less, or Norman's acceptance |
| F07 | C | Board heat changes temperature and humidity readings | No figure exists | Bare against housed comparison. Fallback: offset in firmware |
| F10 | C | The case front is closer to the radar than Hi-Link prefers (1.9 mm) | Departure confirmed, no failure shown | Range with and without the front |
| F18 | C | The display ribbon fits loosely or tightly | Tolerances of both makers | Dry fit without power, stop on binding |
| F40 | C | Green and blue of the status light are dim | Low voltage margin | Look at the start-up colours |
| F44 | C | The display fuse (F1) trips in normal use | The panel's current is not published; typical 3.5 mA | Fuse tests T2, T4 and T5 |
| F49, F50 | C | The reset supervisor (U16) restarts the unit on a supply dip | 47 mV to the release with all tolerances against each other, about 110 mV in normal rooms | TP2 at 3.27 V or more; unexplained restarts counted |
| F57 | C | Small capacitors of the display circuit lose capacity at their voltage | As in the maker's circuit | First full and partial refreshes |
| F64 | C | A missing R22 makes the firmware use the Revision 1.0 pin map | Verified in the firmware | Row S2, board ID line. After a repair erase the stored settings |
| F67, F68 | C | Supply ripple or steps disturb the CO₂ or humidity sensor | Estimates from 2 to 36 mV against 30 mV | Failure counters during the one-hour test |
| F72 | C | Interference between panel and board | General guideline of the maker | First refreshes, also with Wi-Fi sending |
| F79 | C | A bad CC resistor (R26, R27) makes a source look stronger than it is | Verified | Row S1; each source with the plug turned |
| F85 | C | The microphone's sound channel leaks | Print only | Sound check of the case page |
| F96 | C | The light sensor sees about 4 % of the room | Readings are relative by design | Wedge check of the case page |
| F127 | C | The input switch (U15) latches off after a very short break of USB; the unit stays dark until it is replugged | Calculated by two reviewers, harmless, window some 20 µs | Dark boards are counted. Fallback: TPS259474A has the same pins and restarts by itself |
| F126 | C | A case screw strips its thread in the plastic | Same screws and bosses as the 1.0 case, not tried yet | Turn by hand, stop when the head touches. Fallback: reprint with a smaller hole |

### Deferred

| ID | Prio | Scenario | Reason | Reopen when |
|---|---|---|---|---|
| F01 | B | A weak supply gives endless restarts; the firmware's lockout never engages | Loads are off in the loop. Firmware list | A prototype restarts repeatedly |
| F03 | B | After a second supply event the unit waits silently for RESET | As F01 | A unit stays silent after an ordinary outage |
| F06 | B | Converter ground (U2) and C37 share one via | Optional; one via at (37.2, 16.0) in the next revision | Unexplained resets, converter noise |
| F76 | B | The radar's data lines have no surge part behind the vents | Indoor use, one input at stake, damage unproven | A dead radar input |
| F95 | B | The gas sensor (U7) heats past Sensirion's 10 s if the firmware crashes in the last second or so | Harms that sensor only. Firmware list; no breakpoint in the first ten seconds | Crashes at start-up |
| F69 | C | The display refreshes every 60 s; its rated life of one million refreshes lasts 1.9 years, 5.7 years at 180 s | Wear only, can be set in the portal at any time | The picture fades |
| F98 | C | An update is dropped if the unit restarts or settings are saved in the first ten minutes | Fails to the old version | An undisturbed update does not stay |
| F99, F71 | C | After three failed refreshes the display is given up, and only a later look shows it | Firmware list | - |
| F104 | C | In a 35 °C room the panel may come near its 50 °C limit | Two estimates | The picture turns pale; use above 35 °C |
| F14 | C | Two supply settings can be changed over unencrypted MQTT | Known, stated on the settings page. Firmware list | Use in an untrusted network |
| F12 | C | The LD2410S's supply bypasses the radar lock | Below 1 mA, needs a setting the portal forbids | - |
| F42 | C | The firmware does not read the radar | Feature to come | - |
| F97, F100, F106 | C | Gas index after a gap; light sensor flag read one byte too far; microphone clocked without supply | Firmware list | - |
| F29, F47, F48 | C | Radio emission, surge protection | Two prototypes in own use | Sale, or interference |
| F30, F31, F32, F33, F34, F35, F70 | C | Layout and library remarks | No loss shown | A related fault |
| F61, F62, F63 | C | Limits touched after a hard short, by an abnormal source or on a computer port | Not in intended use | Such a source is planned |
| F77, F107, F108, F111 | C | Paper margins on display lines, bus return path, microphone supply, U15's surroundings | No calculated effect | A related fault |
| F17, F19, F20, F24, F27, F37, F89 | C | Silkscreen, remark wording, window 0.5 mm off centre, cheaper capacitors, a sentence on computer ports | Cosmetic or text | Next revision or print |

### Closed

| ID | Reason |
|---|---|
| F113 | Cold check P4 stopped good boards: instruction corrected. The stripe of D6 decides its direction |
| F114, F115, F116, F117, F118 | Faults in this check's own new instructions, found by the first red team: D6's open joint, the case checks' order and force, RESET "not even briefly", the first tab to cut, J1's viewing angle. Corrected |
| F119, F120, F121, F122, F123, F124, F125 | Found by the second red team in the corrected text: radar pins and the back plate, thick boards and the paper strips, a stop for the screws, a hot bare board, how to read the chip temperature, how row P4a counts, smaller wording. Corrected |
| F129, F130, F131 | Last wording points of the third red team and the second disposition review: paper strips through the vents, overload on P4a, wider pressure comparison, order of case checks and panel. Corrected |
| F132, F133 | Found by the prosecutor: D6's limit 4 K too high and warm closed units not covered (the risk itself is F65); the radar soldered before its checks. Corrected |
| F134, F135, F136, F137, F138, F139 | Small points of the prosecutor: band at TP2, tools, two rows of the reading sheet, drying of U12, vents. Corrected |
| F11, F84, F87, F92 | Covered by existing checks: row P3, no probing of the ±20 V pads, D6's stripe and P4, X-ray and P1 |
| F13 | Low feedback divider: it absorbs D6's leakage; TI's value would remove that |
| F39 | Rejected: all loads together 1.59 A against U15's 1.80 A |
| F51 | Rejected: the radar module's measured peak is 191.7 mA, U13 gives at least 238 mA |
| F78 | Rejected: the current datasheet (REV. B.2) allows it with margin |
| F102 | Rejected: at most 0.70 V of crosstalk against 0.825 V |
| F103 | Rejected as a new fault: Norman's decision of 22 December covers it |
| F58, F82, F86 | Rejected from the makers' own drawings |
| F128 | The buttons' advice of at most 40 s above 230 °C: decided on 13 December, not added to the remark |
| F15, F16, F28, F43, F46, F53, F56, F60, F88, F93, F105, F112 | Observations; [reasons](../../preorder/2026-12-23/analysis/DISPOSITIONS.md) |

## Fixes

Documents only. No part, track, land, stencil opening, drill or placement changed, so there are no pictures and no board metrics.

| ID | Priority | Finding | Fix | Before → after | Commit |
|---|---|---|---|---|---|
| F05 | B | Tab zones in the PCB remark | New zones, one tab requested at the sensor end | 11 stretches → 9; top 48–69 → 48–78, 103–127 → 97–127; bottom 68–72 and 74–85 → 68–85, 92–99 → 92–103, two at the right end → 109–127 | `2de8d87` |
| F113, F114 | B, C | Cold rows P1 and P4 | New limits; stop at the pattern of a turned D6; diode mode shows that D6 is soldered (P4a) | "high resistance" → 0.1 to 1 kΩ is normal, stop below 10 Ω; P4a below 0.2 V good, above 0.3 V stop | `b023328`, `66c9d3a` |
| F04, F118 | B, C | J1's joints judged from the back | Judged by the fillets on top, seen obliquely | - | `c181df1`, `9d332d4` |
| F08, F109 | B | Drying and packing in the order chat | Two sentences on the ordering page | - | `0cfc66c` |
| F73, F81, F83, F115, F119, F120, F121, F129, F131 | B | Glass, plug and island checks before the panel; radar pins; screws | Case page | radar pins below 3.5 mm → at most 3.0 mm | `6a1b9c5`, `be9cbb0`, `61e6aa2`, `7c1b4d3` |
| F65, F74, F91, F116, F117, F122 to F125, F130 | B, C | Hot board; chip temperature; radar module's pin; first tab to cut; how P4a counts; pressure compared; drying limits | Bring-up, cold-check and ordering pages | - | `6a1b9c5`, `6cdfce5`, `9d332d4`, `b4ad164`, `dd04cea`, `db8ea12`, `975de2a`, `8641a7c`, `5818a9d`, `0e43914` |
| F132 | B | Hot start with D6 | Closed units cool down first; new limit | chip at most 20 → 15 °C above the room; D6 58 → 54 °C | `981467f` |
| F133 | B | Radar before its checks | Case page | "for each unit: solder" → after bring-up step 10 | `0951fd7` |
| F134 | C | Band at TP2 | Limits from 0 to 85 °C | 3.27 to 3.35 V → 3.25 to 3.37 V | `db02de9` |
| F135 to F139 | C | Tools, rows P4a and S3, drying of U12, vents | Text | U12 off its tape: 45 → 110 °C | `366d497` |

## Checklist status, footprints, power, straps and parts

On the evidence page: [checklist](rev-2.0-preorder-evidence-2026-12-23.md#checklist-status), [footprints](rev-2.0-preorder-evidence-2026-12-23.md#footprints-one-row-per-part-type), [power budget](rev-2.0-preorder-evidence-2026-12-23.md#power-budget-and-current-paths), [strapping pins](rev-2.0-preorder-evidence-2026-12-23.md#strapping-pins-and-power-up-states), [bill of materials](rev-2.0-preorder-evidence-2026-12-23.md#bill-of-materials), [independent analyses](rev-2.0-preorder-evidence-2026-12-23.md#independent-analyses-kicad-happy), [decision audit](rev-2.0-preorder-evidence-2026-12-23.md#decision-audit) and [review quality](rev-2.0-preorder-evidence-2026-12-23.md#review-quality).

## Gaps

- **No Rev 2.0 measurement of any kind.** Load steps, start-up surge, loop stability, radio range, sound and case temperature are open until the prototypes run. No oscilloscope is available.
- **The case program did not run** (`uv` and `build123d` are missing here and nothing may be installed). Its result of 19 December is used: no case file, part position or outline has changed since. 99 of 99 hand-copied part outlines agree with the board within 0.045 mm.
- **No circuit simulation** and no second Gerber viewer (ngspice and gerbv are missing). The Gerbers were read by `check_fab.py`, by kicad-happy and by two reviewers' own scripts.
- **No firmware was built or run.** Its source was read.
- **Five critical claims cannot be proven before parts exist or the order is placed:** the display fuse in every refresh, a lost sense contact at J5, the pin side of the radar module, JLCPCB following the remarks, the panel's temperature in the case. Each has a bound and a check in the [decision audit](rev-2.0-preorder-evidence-2026-12-23.md#decision-audit).

### Firmware work

None of it holds the order. Each item needs its own task.

1. **Best before the first charger test (step 7):** three readings before the source detection sheds loads. It must cover the qualified source, the recovery window and the cold start (F02).
2. **Before unattended use:** switch the sensor supply off if no sensor answers after one retry (F66), and the gas sensor cutoff that the bring-up page already asks for. Longer pauses between restarts on a weak supply (F01). Try again after a supply event instead of waiting for RESET, and show that state (F03).
3. Refuse to save the settings page while an update is on trial (F98). **Until then do not unplug, reset or save settings until the update is confirmed, up to ten minutes.**
4. Switch the sensor supply off first in the crash handler, if the measured time to the reset needs it (F95).
5. Display: check its supply, show a given-up display on the status light (F99); default refresh of 180 s if Norman wants the longer life (F69).
6. Small: gas index after gaps (F97), one byte at the light sensor (F100), stop clocks when sensors stop answering (F106), two supply settings over MQTT only if unchanged (F14).

## For Norman at the order

The steps are in [`ordering.md`](ordering.md#revision-20). Nothing has been uploaded, asked or reserved.

| When | Check | Loss it prevents | Stop if |
|---|---|---|---|
| Before payment | The three files in `preorder/2026-12-23/order/` have the SHA-256 above | A different board | Any differs |
| Before payment | 5 PCBs, 2 assembled, Standard, top side, 0.10 mm stencil, ENIG, 1.6 mm; confirm production file and placement both on | Losing the later stops | An option is missing |
| Before payment | All 55 lines orderable, no substitute: U1, U6, SW1/SW2 and J5 first. U6 is Sensirion 3.000.960 | Boards without a part, or with the older CO₂ sensor | A line is short, replaced or on pre-order without a date |
| Before payment | Both saved remarks equal the page, down to the last sentence | Lost instructions on tabs, J1 and heat | Text is cut or changed |
| Before payment | X-ray of U6, U7, U8 and U11 confirmed. In the chat, one message: the packing sentences, and whether U6, U7 or U12 will be dried and how hot. "Bake Components" stays at No | Hidden joints and damaged sensors that cannot be reworked | X-ray refused (Norman decides); above 70 °C for U6 or U7, 45 °C for U12 |
| Before production | Production file: rails on the long edges, mouse bites and no V-cut, no tab in the 9 stretches, one tab at 103 to 109 mm of the bottom edge, holes at most 0.40 mm inside the outline and 0.30 mm from copper | Cracked capacitors, torn tracks | Any point differs |
| Before production | Stencil: J1's four leg openings are there, uncut (1.00 × 3.00 mm rear, 1.525 × 1.85 mm front); all others as in our paste layer | A USB socket without solder at its legs | An opening is missing, cut or moved |
| Before assembly | Placement preview: pin 1 of U1 and U3, D6's stripe toward the USB socket, then the list in `ordering.md`; J6 empty | Two boards with turned parts | Any part is turned or shifted |
| On receipt, unpowered | J1's four fillets, seen obliquely from above, the picture of U2 pin 8, X-rays, bags; then the [cold checks](rev-2.0-unpowered.md) on both boards | First power into a fault | As written there |

Have ready for the boards: calipers, a magnifier, a room thermometer, a fixed 5 V USB-C charger rated 3 A and a switched socket strip.

No JLCPCB answer about its remarks is needed before payment, except the X-ray. The production file and the placement preview are the real stops.
