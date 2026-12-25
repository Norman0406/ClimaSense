# Revision 2.0: pre-order check of 24 December 2026

**Ready to prepare order** · 25 December 2026

Five PCBs, two of them assembled, for supervised prototypes. Recommended next step: order them with the [table for the order](#for-norman-at-the-order). Ordering and paying stay with Norman.

**One question for you. It does not hold the order, but no closed unit runs on a normal socket before you have answered.** Do you accept, for the supervised tests, that a short power cut can cost a closed unit its processor module, and perhaps its display? A diode (D6) leaks more when it is warm, and its maker gives no upper limit for that.

- **What it means for you:** a damaged module cannot be repaired at home. It takes a restart while the unit is warm. A power cut restarts it before anyone can pull the plug, and a brief dip of the USB supply can do the same. On the open bench this is very unlikely, because the board stays cool. It is no fire hazard.
- **If yes:** one closed unit at a time, in a room of at most 30 °C, and it still cools down before you plug it in again. After an hour the chip may read at most 15 °C more than the room, otherwise unplug it. By calculation it then takes a diode that leaks about ten times as much as a typical one to harm the module, if the diode is no warmer than the chip. The maker guarantees at most three times, but only at 25 °C, and nobody has measured the diode's own temperature yet.
- **If no, or until you answer:** a closed unit runs only from a socket that stays off after a power cut until someone switches it on, for example a smart plug set that way. An ordinary switched power strip does not do that. This removes the power cut, not a dip of the supply. Or the unit stays open on the bench.
- **I recommend yes.** It is unlikely, and it can cost one prototype at most, if the second one does not run closed until a failure is explained. Unattended use is a later question, after the tests.

**What the check found.** The board, the parts list and the placement file are right as they are; nothing on them was changed. One real problem was in the order texts: JLCPCB's order page takes 200 characters for the PCB remark and 500 for the assembly remark. Ours had 2,399 and 4,229. Most instructions that protect the sensors would have been cut off, on both boards.

**What changed.**

- **Order remarks:** two short ones that fit, and a two-page PDF with the full instructions, attached to the assembly remark. Where the rails may be joined to the board stands in the PCB remark itself. JLCPCB has not promised to follow either. Its answer in the chat, the production file and the placement preview show whether it does, before anything is made.
- **One wrong sentence stays in the PDF:** for the CO₂ sensor it names the wrong place that has to stay free of solder. The board files are right, and JLCPCB is told to use them exactly, so nothing goes wrong by it. The last review found it when no more changes were allowed in this run. The order page has the message for JLCPCB that corrects it. If you prefer a corrected PDF, say so before you order: that is a short extra run with new checks.
- **Cold checks, bring-up and case pages:** a few missing steps, for example two readings that find a broken display diode before the panel is connected. The last review found a few more small errors there, too late for this run: [the list](#corrections-to-the-instructions) comes before the pages until they are corrected.

**What stays uncertain.**

- **Stock:** other customers' advance orders claim all of JLCPCB's stock of the CO₂ sensor, the push buttons and the humidity sensor. Whether two boards can still be built shows at the parts step, before you pay. If a line is short, do not pay and choose no substitute.
- **Chargers:** many 3 A USB-C chargers can restart the unit or leave it waiting with today's firmware. Nothing breaks. A fixed 5 V charger works. The firmware needs a small change before the first charger test.
- **Wi-Fi range:** the antenna sits above board material, where Espressif recommends free space. If the range at the place of use is too short, only a new board really cures it.
- **USB socket:** the solder fills only about a seventh of each slot. Its strength is calculated, not tested.
- **Heat:** with the LD2412 radar in a room of 35 °C the display may reach its limit of 50 °C. The supervised day in the closed case shows it.
- **Case:** the opening for the USB plug is tight for the thickest plugs, and a print at the edge of its tolerance can hold a button down. Filing or reprinting cures both. Better: change the case model before the first print, in a task of its own.

**Still open before any unit runs unattended:** the list in the [bring-up page](rev-2.0-bring-up.md#before-unattended-use). The heat test may well fail, and then unattended use needs a new revision.

0 design holds · 41 resolved · 20 to check at order · 37 prototype tests · 37 deferred

## Technical evidence

Full run, Balanced profile. Lead Claude Opus 5.6 at xhigh. M1 is Claude Opus 5.6, M2 Claude Opus 5.5. [Roles, efforts and deviations](rev-2.0-preorder-evidence-2026-12-24.md#review-quality).

- Local main checkout (`refs/heads/main`), called `<repo>` in the logs. Start commit `f6cc6ee4e607917a76bd9fecb2c6d9f6a7067dac`, reviewed candidate `5cc073ee5f694cf27195cc1f164b2fde08414c78`. Nine commits lie between them. They change order texts, instructions, the order notes and their generator, and one pointer in the system register. No file of the board, the parts list, the placement, the Gerbers or the case differs.
- Run folder `preorder/2026-12-24/`. Evidence: [`rev-2.0-preorder-evidence-2026-12-24.md`](rev-2.0-preorder-evidence-2026-12-24.md). Previous report: [23 December](rev-2.0-preorder-check-2026-12-23.md). It judged the board before the [changes of 24 December](rev-2.0-review-fix-2026-12-24.md). Nothing was taken from it except the result of the case program (see Gaps).
- The candidate is the committed board with its hand-checked routes (`gen_pcb.py --keep`). A full new route passes every check too but differs in 40 items on three nets; it is not the board to be ordered.
- Freeze: the commit above and the four files below, on 25 December 2026. The PDF is frozen with them although the policy asks only for ZIP, parts list and placement file.

Order files, in `preorder/2026-12-24/order/`:

| File | SHA-256 |
|---|---|
| `climasense-2.0-gerbers.zip` | `d6970437f93cfc039c0336feb242804086c7da5ee3bd46e647f39e80914833bd` |
| `climasense-2.0-bom.csv` | `373ac6c1fd517dd4af8b2f76e47940c161dde623cd3d6e53d45b9b4ed0353d69` |
| `climasense-2.0-cpl.csv` | `492ce8cb245ba2e84cc25066220be1b61bf4aade456ce5811cfad6c35b179ba6` |
| `climasense-2.0-order-notes.pdf` | `77831aed872e366028506aeda9b1f6c737ac9e427ffc9f93b375bf26c81a51e4` |

The set has 56 BOM lines and 115 placements. The two remarks for the order form are in [`ordering.md`](ordering.md) and in `order/`. They have 198 of 200 and 476 of 500 characters.

## Reversed decisions

None about the board. One about the order: the long remarks of 12 to 24 December are replaced, because JLCPCB's form does not take them (F289).

## Disposition by root cause

135 causes from all reviews (F201 to F335). Related causes share a row. Findings of priority A or B were checked by a reviewer of the other model. Three independent disposition reviews, one per round, covered F201 to F320; a fourth covers F321 to F328 and raised F329, a fifth covers F330 to F335, and a sixth checked the corrected texts: no hold, one disposition changed (F308). No finding shows a fault that would lose the batch, need another PCB before the prototypes can be judged, or damage a board in supervised use as the instructions describe it, with one exception: a warm closed unit that restarts after a power cut (F212, F330). The limits above make that unlikely, they do not prevent it. Two causes had priority A: the order remarks (F289, corrected) and a firmware fault that damages nothing (F201).

"Verified" means confirmed by a reviewer who did not raise it. Full wording: [`FINDINGS.md`](../../preorder/2026-12-24/findings/FINDINGS.md). Reasons per cause: [`DISPOSITIONS.md`](../../preorder/2026-12-24/analysis/DISPOSITIONS.md).

### Check at order

| ID | Prio | Scenario and impact | Evidence and confidence | Closure test |
|---|---|---|---|---|
| F289 | A | JLCPCB cuts off the order remarks, and its workshop never sees the rules for the sensors, the tabs and the stencil | Verified in the order page's own program: 200 and 500 characters, up to three files at the assembly remark. Corrected | Both remarks read back complete, the PDF listed as attached. In the chat: is the PDF seen and followed? No answer or a refused rule: do not approve production |
| F205 | B | Too much heat in the oven harms the CO₂ sensor (U6) | Verified. Limit 245 °C, JLCPCB's process 240 ± 5 °C, no margin at the top. Soldered the same way on revision 1.0 | The remark states the limit. Before payment: product number 3.000.960 |
| F204, F295 | B, C | The solder ring around the microphone's sound hole (U11) stays open, or one of its five pads does | Verified: more solder than the ring needs, but gaps wider than TDK draws | X-ray of U11 on both boards: ring closed all round, five pads joined |
| F244 | B | The tab at the sensor end sits over the microphone's tracks; a hole drilled too far in tears one | Verified: 0.30 mm left when the hole edge lies 0.40 mm inside. JLCPCB asks for 0.2 mm | Production file: hole edges at most 0.40 mm inside the outline and 0.30 mm from copper. Cut the tab, never bend it |
| F307 | B, low | Bending a tab cracks one of four ceramic capacitors that stand across the edge | Verified: 6.4 to 7.8 mm from the nearest place a tab may sit; a crack ends in a current limit | Production file: no tab in the nine stretches. Cold rows P1, P5a and P6a |
| F311, F318, F319, F321, F322 | B, C, order | JLCPCB places a tab where none may be, because it adjusts the positions of a panel that is only described and prefers edges without tracks | Verified: its own guide says so. The seven stretches now stand in the PCB remark itself, not only in the PDF | Production file: every tab at least 5 mm long and wholly inside one of the seven stretches, one of them at 103 to 109 mm of the bottom edge; neighbours at most 60 mm apart; tooling holes and fiducials in the rails, none on the board. Measured from the U4 end, seen from the top. Otherwise no approval |
| F324 | C, order | The PDF says that the area of U6 that must stay free of solder lies in its middle pad. It lies outside, in the corner between pins 10 and 11 | Verified in Sensirion's drawing and in our paste layer, which keeps that corner free | The sentence in [`ordering.md`](ordering.md#revision-20) goes out with the first chat message. Stop if JLCPCB wants to change U6's openings |
| F207, F233 | C | A part is short on order day | 24 December: 56 of 56 lines in stock, but advance orders of others claim all of U6 (191), SW1/SW2 (210) and U5 (about 3,570). Whether an assembly order may still take from that stock shows only at the parts step. The microphone is end of life | All 56 lines orderable before payment, no substitute. Plan if short: wait, or JLCPCB's advance order for that part, then order |
| F240, F264 | C | A part is placed turned, because JLCPCB changed its drawing | 51 of 56 drawings are stored records of 23 and 24 December | Placement preview against the table in `ordering.md`, U1, U3 and D6 first |
| F332 | B, order | A drying step before assembly overheats the CO₂ sensor and the gas sensor on both boards | Verified: U6 and U7 need no drying, 70 °C is their limit for short storage; U12 stands 45 °C on its tape. The stop stood only on the order page, not in the table below | "Bake Components: No" before payment, point 4 of the chat message after it. No approval if U6 or U7 is to be dried, or U12 above 45 °C on its tape |
| F333 | C | Three questions for JLCPCB's chat stood under "before payment", where there is no chat yet | JLCPCB takes such wishes after the order | One message, sent right after the order. Both manual confirmations on, and nothing approved before the answer |
| F276 | C | J1's shell legs get no solder | Verified: about 50 N in all against 20 N when a plug is pulled | Stencil in the production file: four leg openings, uncut. On receipt: four fillets seen from above |
| F241 | C | Two steps were missing on the bring-up page | Corrected: the firmware the charger test needs, and the unit's own heat | - |

### Test on prototype

Steps, expected results and stops are in the [bring-up page](rev-2.0-bring-up.md), the [cold checks](rev-2.0-unpowered.md) and the [case page](rev-2.0-case.md).

| ID | Prio | Scenario and impact | Evidence and confidence | Test and fallback |
|---|---|---|---|---|
| F201 | A, firmware | The messages of a 3 A charger look like a withdrawn supply. The unit restarts or stays waiting | Verified by simulation, 2 to 8 % of starts. Loads are off meanwhile, nothing is damaged | Firmware change first. Step 7: ten cold starts per charger, `3.0A` each time. Fallback: fixed 5 V charger |
| F202 | B, firmware | A charger that lowers its current is answered too late during a flash write | Verified, harmless: a restart at most | Step 7. Reopen if a unit goes dark when a charger is shared |
| F212 | C, owner | D6 leaks more when hot. While the module is held in reset, the 3.3 V rail can rise over the module's 3.6 V. Both units can be hit in a power cut | Verified from the maker's curve, no guaranteed maximum: about 67 to 70 °C at D6 with three times the typical leakage, 87 °C typical. At most about 50 °C expected, not measured | A closed unit cools before it is plugged in again. `chip_temperature_c` at most 15 °C above the room on the supervised day |
| F330 | B, owner | After a short power cut a warm closed unit restarts before anyone can pull the plug | Confirmed at B. See F212: at 45 °C it takes a diode leaking about 13 times as much as usual, if D6 is no warmer than the chip | Until Norman has said yes: a socket that stays off after a power cut, or the open bench. After that one closed unit at a time, room at most 30 °C, stop at more than 15 °C above it |
| F331 | C, case | In the closed case a held RESET is taken for a held BOOT, and the test pad for it is covered | Verified. The reading before closing finds both without power | On a dark start repeat that reading, which needs a new text for BOOT; hold BOOT for 5 s once, cold ([new texts](#corrections-to-the-instructions)). Better: the recess at RESET in the first print |
| F334 | C | A meter tip without contact passes two cold checks, because the pages call overload normal there | Verified: true only on small ranges. From 40 kΩ upwards a good board always gives a reading | A fixed range of 40 kΩ or more ([new texts](#corrections-to-the-instructions)) |
| F208 | B | The reset supervisor (U16) restarts the unit on a supply dip | Verified: about 50 mV left with every tolerance against us, 110 mV otherwise | TP2 at 3.25 V or more; unexplained restarts counted for one hour. Fallback: R4 147 Ω by hand |
| F209 | B | Long sensor lines without ground near by disturb readings | Verified: 16 mV and 8 mV of drop, bus edges 112 to 186 ns of 300 ns | Failure totals per sensor stay where they were (step 8) |
| F222, F278 | B, C | The display ribbon fits loosely or tightly, or not deep enough | Verified, worst overlap 0.05 mm | Mark at 2.1 mm on the ribbon, dry fit, ten correct images |
| F237, F246 | B, C | Short Wi-Fi range; the case has two steel screws 3 mm beside the antenna's module | Verified as a missed recommendation, no failure shown | `rssi_dbm` better than about -75 at the place of use, bare and in the case. Fallback: nylon screws, another place or access point; next revision: antenna past the edge |
| F248 | B | The input switch (U15) latches off after a very short break of USB; the unit stays dark until it is replugged | Verified, harmless | Dark boards are counted. Fallback: TPS259474A on the same lands, Norman's choice before unattended use |
| F269 | B | One bend cracks both input capacitors of a pair; only the charger limits that short | Verified | Cold rows P1 and P2, TP1 again after soldering the radar, again before unattended use |
| F280 | B | Supply ripple gives false detections with the LD2410S | Mechanism verified, effect unproven | Empty-room comparison once a radar reader exists. Fallback: LD2412 |
| F283 | B | The front is closer to the radar's antenna than Hi-Link asks | Verified: 3.1 to 3.2 mm instead of 6.2 mm | Range with and without the front. Fallback: a front raised by 3 mm |
| F291, F292, F293, F310 | B, C, case | A thick plug does not seat; a button stays pressed; a thick board opens the seam; a wall screw presses on the board | Verified on the case model | Case page: cable clicks in, both buttons, ten starts closed, calipers, screw heads. Fallback: file, sand or reprint |
| F303 | B | With the LD2412 in a 35 °C room the display passes 50 °C | Estimates of 44 to 52 °C | Chip at most 15 °C above the room. Fallback: LD2410S, no radar or more vents |
| F232 | B | Green or blue of the status light is dim | Verified, harmless | Start-up colours. Fallback: brightness in the firmware |
| F254, F312 | C, B | A display diode that is open, turned or shorted drives the panel past its limits or leaves it dark | Uncertain, the controller's reaction is not published. One panel at stake. The first version of the row missed a single shorted diode; corrected | Two diode readings per board before the panel is connected (new row P6c) |
| F258 | C | A bad resistor at the USB socket makes a source look stronger than it is | Verified | Rows S1 and S1a |
| F288 | C | A missing R22 makes the firmware use the Revision 1.0 pin map | Verified | Row S2, board ID line at the first start |
| F213 | C | A weak source does not start the board | Verified, 0.28 V to spare inside the USB limits | TP1 idle and under load. Fallback: another charger, a shorter cable |
| F216, F265, F271 | C | A short in or behind a switched supply heats one spot unnoticed | Verified, accepted for supervised use | Rows P1 and P7 cold, both boards compared for warmth; heat test before unattended use |
| F250, F251, F257, F304 | C | Supply steps, ripple and paper margins at the sensors, the panel and the microphone | Estimates near the makers' limits; no oscilloscope | Failure counters in the one-hour test, ten refreshes, sound against silence |
| F279 | C | A radar module soldered in the wrong way round | Verified; the module is lost, the board survives | Step 10: labels compared on a bare board, one meter reading before power |
| F329 | C | An open ground joint at the sensor regulator (U3) lifts the sensor supply and destroys the sensors of that board | Plausible, the maker names no behaviour | Look at U3's five joints in step 1, before the sensor supply is first switched on. Fallback: solder the joint |
| F301 | C | The CO₂ reading is judged too early after soldering | Sensirion: up to five days | Waiting time on the bring-up page |

### Deferred

| ID | Prio | Scenario | Reason | Reopen when |
|---|---|---|---|---|
| F302 | B, firmware | The module's fast edges on the sensor bus dip below the sensors' limits for a nanosecond or two | Not provable here; one line in the firmware (weakest drive) removes it. Before the first flash | A sensor fails, or Espressif names an edge time |
| F259 | B, firmware | A weak supply gives endless restarts | Loads are off in the loop. Before unattended use | The start screen keeps coming back |
| F266 | B, firmware | The gas sensor heats past Sensirion's 10 s if the firmware crashes in the last second or two | Harms that sensor only. Before unattended use | Crashes at start-up |
| F277, F281 | B, firmware | The display wears out in 1.9 years at one refresh per minute, faster if refreshes are forced over MQTT | Wear only; 180 s can be set in the portal. Before unattended use | The picture fades |
| F203 | B, firmware | The firmware does not read the radar | Feature to come | - |
| F260, F261, F262, F298, F299, F306 | C, firmware | Settings over MQTT, loads during a crash dump, current from a sleeping computer, floating display lines, updates not checked for the board, sensor supply under a lasting short | Firmware list | Unattended use, or a related fault |
| F211 | B | Converter ground shared through vias | 1 to 2 mV. Next revision: two more vias | Unexplained resets |
| F210, F230, F235, F236, F238, F245, F247, F253, F273, F282 | C | Layout and radio emission remarks | No loss shown for two prototypes | Interference, a related fault, or sale |
| F308 | C, case | Light through the grille disturbs the pressure reading | Verified: about a quarter of the sky above U8 is open. Wrong readings only | Best in the first print: grille closed above the sensor. Until then no sun or lamp on the grille |
| F219 | C | The crack-resistant ends of C42 and C45 to C47 are not shown by a maker's sheet | Value, voltage and land are right in any case | Norman opens TDK's page once |
| F215, F228, F234, F239, F242, F263, F268, F287, F300, F305, F323, F335 | C | Texts, names in the library, documents, reading quality | No effect on these boards | Next revision or document change |

### Closed

| ID | Reason |
|---|---|
| F214, F218, F220, F221, F223, F224, F225, F284 | Settled by the makers' documents or the order page |
| F206, F249, F256, F270, F285, F286, F294, F297, F309 | Rejected by a second reviewer with a calculation or the maker's text |
| F217, F226, F227, F252, F255, F267, F272, F274, F275, F296 | Harmless, outside the intended use, or accepted earlier |
| F229, F231, F243, F325, F326 | Covered by existing steps |
| F327 | The slots of the USB socket equal the maker's drawing, which one reviewer could not get |
| F328 | The 3.3 V converter's divider takes 5 mA all the time: wanted, it takes up part of D6's leakage |
| F290, F314, F315, F316, F317, F320 | Corrected in the new order texts and instructions |
| F313 | Rejected: the plug size on the case page is the one of the current USB-C release 2.5; the reviewer read release 2.0 of 2019 |

## Fixes

Order texts and instructions only. No part, track, land, stencil opening, drill or placement changed, so there are no pictures and no board metrics.

| ID | Priority | Finding | Fix | Before → after | Commit |
|---|---|---|---|---|---|
| F289, F290 | A, C | JLCPCB's form cuts the order remarks | Two short remarks and a two-page PDF, written from the board and the placement file by [`gen_order_notes.py`](../../hardware/rev-2.0/tools/gen_order_notes.py) | 2,399 and 4,229 characters → 192 and 476 | `eb4c3c1` |
| F254 | C | An open or turned display diode could cost a panel | Two diode readings before the panel is connected | no reading → row P6c | `bbf3d46` |
| F295, F301, F222, F278, F269, F241, F201 | B, C | Points missing on the bring-up page | Solder at the microphone's five pads, waiting time for CO₂, a depth mark on the ribbon, two cold rows after the radar is soldered, the unit's own heat, and the firmware the charger test needs | six points added | `46f6a4e` |
| F291, F310, F292, F308 | B, C, case | Tight USB opening, wall screws, buttons, light on the pressure sensor | Case page: slimmer plug or filing, screw sizes, list for the next print | four points added | `f293216` |
| F311, F314 | B, C | The tab positions stood only in the PDF; a few points of the PDF were open | The seven allowed stretches, fiducials and tooling holes in the PCB remark, more labels, date and file names in the PDF | PCB remark 192 → 200 characters | `47c2cca` |
| F312 | B | The new diode row missed a single shorted diode | Second reading 1.5 to 2.5 times the first | one of three single shorts found → all three | `19f6fd3` |
| F315, F313 | C | Wording of the new steps | Nine places on the bring-up and case pages | - | `d476dde` |
| F316 to F320 | C | Pointer to the PDF missing in the PCB remark, a wrong reason about fiducials, a stretch ending 0.6 mm from the USB socket's shell, wording | New PCB remark, one stretch 2 mm shorter, question to JLCPCB before a tab is moved, labels beside the lands | 200 → 198 characters; 0.6 → 2.6 mm to the shell | `523f25d`, `5cc073e` |

## Corrections to the instructions

Found by the last reviews, after the three rounds of corrections this check allows. They change no order file. The pages still show the old text and point here. **They have to be in the pages, and in the reading sheet, before the boards arrive**, as a small task of their own.

| Page and place | New text | Cause |
|---|---|---|
| [Bring-up](rev-2.0-bring-up.md), "Enable states", after "for every unit at once." | "A short power cut restarts a unit before anyone can pull its plug. Until Norman has accepted this risk for the supervised tests, a closed unit runs only from a socket that stays off after a power cut: a smart plug set to stay off when power returns, or a socket with restart protection. An ordinary switched strip does not do that. Switch it on only once the unit has cooled. Until item 6 is passed, with or without that socket: one closed unit at a time, in a room of at most 30 °C, item 6 included. After an hour of every closed run read `chip_temperature_c`: more than 15 °C above the room means unplug, let it cool and have it reviewed. This lowers the risk, it does not remove it: a dip of the USB supply can restart a unit too. If a unit fails after a restart, or a warm closed unit restarts without a reason, run no unit closed before the cause is known. Do not press RESET through the case of a warm unit." | F330 |
| Bring-up, step 1, list of the parts to look at | "All five joints of U3, above all the middle one of the three: solder joins lead and land. Otherwise no power." | F329 |
| Bring-up, item 6, "Its own heat" | "Humidity of the room = humidity of the unit × p(T of the unit) / p(T of the unit − own heat), with p(T) = exp(17.62 × T / (243.12 + T)), T in °C. If you want it more exactly, measure on two days and take the mean." | F335 |
| [Cold checks](rev-2.0-unpowered.md), P1 Front C, and the row C1.R to C1.L of the reading sheet | "Set a fixed range of 40 kΩ or more. With red on C1 right a good board settles between about 0.6 and 15 kΩ. Stop below 0.3 kΩ. From 0.3 to 0.6 kΩ compare with the other board; a clear difference is a stop. Above about 15 kΩ: D6 may be open, look at both joints and do P4a. Overload on this range: a tip has no contact. Place both again, and stop if it stays. On a smaller or automatic range overload is normal. Tips swapped: stop below 10 Ω." | F334 |
| Cold checks, P4, and its row of the reading sheet | "Both directions on the same fixed range between 400 Ω and 6 kΩ. Good: about 0.03 to 0.6 kΩ with red on C2 right, and more or overload with red on C1 right. Stop below 10 Ω, or if red on C1 right is clearly the lower one: turned D6." | F334 |
| Reading sheet, row TP1 to TP4 | "red on TP1: near 48 kohm; stop below 10 kohm", as the page says | F335 |
| Bring-up, second paragraph, buttons read in the front shell, instead of "BOOT by continuity" | "BOOT has no test pad, so read it from TP2 (red) to TP4 on a fixed range of 4 or 6 kΩ: about 0.60 kΩ released, about 35 Ω less while the second person presses it. No drop: the tab already holds BOOT." RESET stays as it is: TP33 to TP4, about 10 kΩ released, about 330 Ω pressed | F331 |
| [Case page](rev-2.0-case.md), "BOOT / USER", from "on a dark start read TP2" | "On a dark start check that the plug is fully in and try once more. If it stays dark, unplug the unit, let it cool and take off the back shell; the board stays in the front shell. Read both buttons as in the row above. A held button: trim the BOOT tab, or take 0.3 mm off the wall at RESET, and read again. If both are free, start the bare board on the bench. If it stays dark, stop: fault isolation. If it starts, look for what the back shell presses." | F331 |
| Case page, same place, one more check | "On a cold closed unit that has run for at least a minute on the 3 A USB-C charger and sends readings, hold BOOT firmly for 5 s. The setup portal opens; that is normal: close it with a short press. If the unit restarts instead, or opens no portal and stops sending, the wall presses RESET as well: take 0.3 mm off it, and do not use BOOT on that unit while it is warm." | F331 |
| Case page, "For the next print" | "Before the first print": USB opening, recess at RESET and closed grille above U8. A recess of 0.45 mm instead of 0.3 mm also clears the 0.73 mm the page names as the worst case. The page names 0.15 mm and 0.08 mm for the same gap at the buttons; settle that with the model. The case model is changed in a task of its own | F331, F308, F335 |
| Case page, wall screws | "Heads flat underneath, no countersunk screws. The underside of the head stands 1.6 to 1.7 mm from the wall, measured with the calipers' depth rod: wall to top of the head = thickness of the head plus 1.6 to 1.7 mm." | F335 |

## Checklist status, footprints, power, straps and parts

On the evidence page: [checklist](rev-2.0-preorder-evidence-2026-12-24.md#checklist-status), [footprints](rev-2.0-preorder-evidence-2026-12-24.md#footprints-one-row-per-part-type), [power budget](rev-2.0-preorder-evidence-2026-12-24.md#power-budget-and-current-paths), [strapping pins](rev-2.0-preorder-evidence-2026-12-24.md#strapping-pins-and-power-up-states), [bill of materials](rev-2.0-preorder-evidence-2026-12-24.md#bill-of-materials), [independent analyses](rev-2.0-preorder-evidence-2026-12-24.md#independent-analyses-kicad-happy), [decision audit](rev-2.0-preorder-evidence-2026-12-24.md#decision-audit) and [review quality](rev-2.0-preorder-evidence-2026-12-24.md#review-quality).

## Doubts weighed and rejected

Points the prosecutor raised without evidence, and why they do not change the verdict.

| Doubt | Why not |
|---|---|
| JLCPCB's engineers who place the tabs may not see a PDF attached to the assembly remark | Possible. The stretches stand in the PCB remark too, and the production file decides |
| The waiting state after a 3 A charger's messages, or a sleep mode, loads the 3.3 V rail as little as a reset does | The firmware uses no light or deep sleep. A waiting module draws tens of milliamperes, far more than D6 leaks |
| A finger on BOOT also presses the wall over RESET | Taken over in part: on a warm unit that restart would be the harm. New check: hold BOOT for 5 s on a cold unit. The recess at RESET removes it |
| Everyone may have read another maker's data for D6, because JLCPCB's record links the wrong sheet | Nexperia's own sheet of 1 January 2023 was read by the lead and by the loss reviewer |
| The simulation of the charger's messages uses timings from memory | The real chargers of step 7 decide; the fix does not depend on the exact times |
| R14 may give way before the firmware switches off a shorted gas sensor | Known (F265): cold row P7, supervised use, and the cutoff test before unattended use |
| Clearances of 0.08 mm are finer than a home print holds | Known (F292): both buttons are tried, and the case can be filed |
| TDK's crack-resistant type is not confirmed | Known (F219): value, voltage and land are right in any case |

## Gaps

- **No Rev 2.0 measurement of any kind.** Load steps, start-up surge, loop stability, radio range, sound and case temperature are open until the prototypes run. No oscilloscope is available.
- **JLCPCB's side of the order remarks was not seen.** The limits come from the program of its public order page. How the workshop reads the attached PDF shows only in a real order, before production.
- **JLCPCB's drawings are stored records** of 23 and 24 December, because its site refused fetching. The placement preview on the order day decides.
- **The case program did not run** (`uv` and `build123d` are missing and nothing may be installed). Its result of 19 December is used: no case file, outline, connector, button, sensor or module position has changed since. The small parts that moved on 24 December were checked against the case's dimensions separately.
- **No circuit simulation** and no second Gerber viewer (ngspice and gerbv are missing). The Gerbers were read by `check_fab.py`, by kicad-happy and by the reviewers' own scripts.
- **No firmware was built or run.** Its source was read.
- **Three critical claims cannot be proven before parts exist:** ripple at the CO₂ sensor, overshoot of the sensor supply after a dropout, and the display supply with an open diode. Each has a bound and a check in the [decision audit](rev-2.0-preorder-evidence-2026-12-24.md#decision-audit).

### Firmware work

None of it holds the order. Each item needs its own task.

1. **Before the first charger test (step 7):** three equal readings before the source detection sheds loads, in three places of the code, and a second look after a restricted start (F201).
2. **Before the first flash of a 2.0 board:** the weakest drive on the sensor bus's two pins (F302).
3. **Before unattended use:** the gas sensor cutoff the bring-up page already asks for, and the heater off in the crash handler (F266). The lockout on a weak supply (F259). One forced display refresh per 180 s and a reset pulse after a hung refresh (F281); 180 s as the default (F277). Sensor supply off when no sensor answers after one retry (F306).
4. Before the first radar: a reader for the module and a wire test at J6 (F203).
5. Small: dedicated-charger option only from the portal (F260), an update checked for its board (F299), display lines in the modes without a display (F298), and a comment that the pressure sensor's interrupt output must never be enabled (F226).

## For Norman at the order

The steps are in [`ordering.md`](ordering.md#revision-20). Nothing has been uploaded, asked or reserved.

| When | Check | Loss it prevents | Stop if |
|---|---|---|---|
| Before payment | The four files in `preorder/2026-12-24/order/` have the SHA-256 above | A different board | Any differs |
| Before payment | 5 PCBs, 2 assembled, Standard, top side, 0.10 mm stencil, ENIG, 1.6 mm; confirm production file and placement both on | Losing the later stops | An option is missing |
| Before payment | All 56 lines orderable, no substitute: U6, SW1/SW2 and U5 first. U6 is Sensirion 3.000.960 | Boards without a part, or with the older CO₂ sensor | A line is short, replaced or on pre-order without a date |
| Before payment | Depaneling service: no. Bake Components: no. Mark on PCB: unique number removed | Rails taken off by force; overheated sensors; a serial number too small to read | An option cannot be set |
| Before payment | Both saved remarks equal the page to the last word, and the PDF is listed at the assembly remark | Lost instructions on tabs, stencil, heat and washing | Text is cut, or the form takes no PDF |
| Right after the order | Send the prepared [message](ordering.md#revision-20) in the chat: PDF read and followed, correction for U6, tabs, drying, packing | Every rule that shows in no picture: no washing, one oven pass, no baking of U6 and U7, at most 45 °C for U12 on its tape | No clear yes to every point: approve nothing, ask JLCPCB to correct or cancel |
| Before production | X-ray of U6, U7, U8 and U11: in the form if it has the option, otherwise part of the PDF and so of point 1 of the message | Hidden joints that nobody sees | X-ray refused (Norman decides) |
| Before production | Production file: rails on the long edges, mouse bites and no V-cut, tabs only where the PDF shows them (measured from the U4 end, seen from the top) and at most 60 mm apart, holes at most 0.40 mm inside the outline and 0.30 mm from copper, no tooling hole on the board | Cracked capacitors, torn tracks | Any point differs |
| Before production | Stencil: J1's four leg openings are there, uncut; all others as in our paste layer | A USB socket without solder at its legs | An opening is missing, cut or moved |
| Before assembly | Placement preview: pin 1 of U1 and U3, D6's stripe toward the USB socket, then the list in `ordering.md`; J6 empty | Two boards with turned parts | Any part is turned or shifted |
| On receipt, unpowered | J1's four fillets, seen obliquely from above, the X-rays, bags; then the [cold checks](rev-2.0-unpowered.md) on both boards | First power into a fault | As written there |

Have ready for the boards: calipers, a magnifier, a room thermometer, a fixed 5 V USB-C charger rated 3 A and a switched socket strip. For closed units, unless you accept the risk above: a socket that stays off after a power cut.
