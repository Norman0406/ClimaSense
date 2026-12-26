# Revision 2.0: pre-order check of 25 December 2026 (second run)

**Ready to prepare order** · 26 December 2026, for the supervised prototypes named here only

Five PCBs, two of them assembled, for supervised prototypes. Recommended next step: order them with the [table for the order](#for-norman-at-the-order). Ordering and paying stay with Norman.

**Decisions for Norman: none for this order.** Before a unit runs unattended there are some; they are listed below.

**What the check found.** No fault that would make the two boards unusable or dangerous in supervised use. Every reviewer looked for wrong pins, lands, polarity, rotation, parts and values in the files JLCPCB would get, and found none in the last board. What they did find was margin, words and handling: 22 causes were corrected, the rest has a stop at the order, a test on the first board, or a reason to wait.

**What changed during the check,** each with Norman's word:

- **3.3 V supply:** now 3.35 V (R3, R4), so that the reset chip (U16) stands further from the voltage it watches.
- **USB input:** a second ground hole beside the two input capacitors, for a shorter way of the charger's surge.
- **Test pad `USB` (TP1)** stands further from the legs of the USB socket, where a slipping probe could have shorted the charger.
- **Reset resistor R53:** 750 instead of 330 Ω. The reset chip had to carry more than twice the current its maker recommends, for some millionths of a second at each reset.
- **One small capacitor (C50)** has longer solder lands, **four ground holes** stand beside the two buttons instead of under them, and the milled slots are drawn with **round corners**, as JLCPCB asks.
- **Order texts:** no PDF any more. Both remarks fit into JLCPCB's own fields (199 of 200 and 498 of 500 characters). A message in the chat right after the order carries the rest. After the last reviews the texts were reworded once more, a fresh reader checked every sentence against the board, and that reader's points are in.

**What stays uncertain.**

- **Stock:** all 58 lines are in stock (25 December, 21:00), but only 186 of the CO₂ sensor (U6) and 192 of the push buttons. If a line is short on the day, do not pay and choose no substitute.
- **Chargers:** with today's firmware some 3 A USB-C chargers can restart the unit or leave it waiting. Nothing breaks. The new firmware is being written, and it is needed before the first charger test.
- **The new cut-off:** the processor can switch the whole board off through the input switch (U15). TI's documents support it, but nobody has published a test. By calculation it holds up to about 1.6 A.
- **Heat:** with the LD2412 radar in a room of 35 °C the display may reach its limit of 50 °C. The supervised day in the closed case shows it.
- **Case:** change the case model before the first print: a hood over the pressure sensor (Bosch forbids direct light on it), shades over the CO₂ and the humidity sensor, a lower and wider USB opening, a recess at the RESET button, and the display window half a millimetre further right and down.

**Before any unit runs unattended,** the list in the [bring-up page](rev-2.0-bring-up.md#before-unattended-use) has to be done. The most important ones: the heat test, a proven cut-off, the small risk with the warm diode (D6), which is accepted for supervised tests only, and a short right at the USB socket, which only the charger limits.

0 design holds · 22 causes corrected · 17 to check at order · 36 prototype tests · 31 deferred · 46 closed (152 in all)

## Technical evidence

Full run, Balanced profile. Lead Claude Opus 5.6. M1 is Claude Opus 5.6, M2 Claude Opus 5.5, M3 Claude Sonnet 5.6. [Roles, efforts and deviations](rev-2.0-preorder-evidence-2026-12-25b.md#review-quality).

- Local main checkout (`refs/heads/main`), called `<repo>` in the logs. Start commit `1e0932dfef7c0a0be09134a6097644b7c19fbac9`, reviewed board and order files `6eee0c509c468ae471bff742d7fd545022b02847`, order texts `11b70ff`, pages for the order, the bring-up and the cold checks `9f1b0a7`. Between them only pages under `docs/` differ.
- Run folder [`preorder/2026-12-25b/`](../../preorder/2026-12-25b/). Evidence: [`rev-2.0-preorder-evidence-2026-12-25b.md`](rev-2.0-preorder-evidence-2026-12-25b.md). Previous report: [24 December](rev-2.0-preorder-check-2026-12-24.md). It judged the board before the current reading, the notch under the antenna and the new test pads. Nothing was taken from it but its open points, which were judged again. The first run of 25 December was stopped and has no verdict.
- The candidate is the committed board with its hand-checked routes (`gen_pcb.py --keep`). A full new route passes every check too; it is not the board to be ordered.
- Freeze: 26 December 2026, board and order files of `6eee0c5` with the four files below. Any later change of the board, the parts or these files reopens the check; changes of documents alone do not.

Order files, in [`preorder/2026-12-25b/order/`](../../preorder/2026-12-25b/order/):

| File | SHA-256 |
|---|---|
| `climasense-2.0-gerbers.zip` | `bf54aaa613d2bc933b8654402b09ebb10a8636337318f41bf71bab01dbf701a5` |
| `climasense-2.0-bom.csv` | `9f706202171c5bdefa7b278bb9358076c4c65e88a27e655deb5bc3d66108a4f7` |
| `climasense-2.0-cpl.csv` | `07e3fab212d174983737c3b9b31ca0617f9b61046955b1d3a48b8a5201401022` |
| `remarks.txt` | `5b3fe8ad91a3cb48a7c0855a6499527587eea27651918a63c9a3dd8ffb41290e` |

The set has 58 parts lines and 117 placements. The two remarks and the message are in [`ordering.md`](ordering.md) and in `order/`.

## Reversed decisions

| Decision | Refuted by | What changed | Commit |
|---|---|---|---|
| 3.3 V rail at 3.307 V | Calculation of every tolerance of U2, R3, R4 and U16: 54 mV left after a radio burst in the worst case (calculated) | R3 383 Ω, R4 120 Ω, 3.353 V; 99 mV left (calculated) | `b02c8c9` |
| R53 330 Ω | TI SLVSES2J §7.3: 5 mA for the RESET pin, no exception for short pulses | 750 Ω, at most 4.6 mA | `f6170da` |
| PDF with the order (Norman, 25 December) | Norman: "Our order remarks need to fit in the field" | Two remarks and a chat message, checked by [`check_order_remarks.py`](../../hardware/rev-2.0/tools/check_order_remarks.py) | `88f121e` |
| C50 on the smaller lands (Norman, 24 December) | JLCPCB takes no lands of high density; Fenghua's own land is longer | Lands 0.45 × 0.55 mm | `8675312` |

## Disposition by root cause

152 causes from all reviews (F401 to F552). Related causes share a row. Findings of priority A or B were checked by a reviewer of another model, and a second look went through every cause again with one written rating rule. Reviewers of another model judged the dispositions, in three parts (`disposition-1`, `late-check`, `last-check`). "Verified" means confirmed by a reviewer who did not raise it. Full wording: [`FINDINGS.md`](../../preorder/2026-12-25b/findings/FINDINGS.md). Reasons per cause: [`DISPOSITIONS.md`](../../preorder/2026-12-25b/analysis/DISPOSITIONS.md).

### Check at order

| ID | Prio | Scenario and impact | Evidence and confidence | Closure test |
|---|---|---|---|---|
| F411 | B | Too much heat in the oven harms the CO₂ or the gas sensor (U6, U7) | Verified: 245 °C allowed, JLCPCB's process 240 ± 5 °C by its table and 245 ± 5 °C by a help article, no margin at the top. The same service soldered this sensor on revision 1.0 | Limits in the remark and the message, which also asks for the set peak. Stop: it objects or names a peak above 245 °C. More than 40 s above 230 °C at the buttons: [accepted](../decisions.md#rev-20-time-limit-of-the-buttons-accepted-on-26-december-2026) (Norman, 26 December) |
| F508, F425, F426, F433 | C, order | JLCPCB reshapes the solder stencil of every part the order does not name; on the sensors that means bridges or open joints | Read in JLCPCB's opening process standard. The gaps between small parts are inside its limits | The remark names all U parts, J1, J5, D1 and D6. Stencil picture in the production file. X-ray of U6, U7, U8, U11 and U15 |
| F509 | B, order | Compressed air tears the membrane of the CO₂ sensor on both boards | Verified in Sensirion's handling instructions | In the remark. Stop: no clear yes in the chat |
| F464 | A by the letter, order | JLCPCB asks for 2.5 mm between a part and the board's edge; eight parts stand closer, at edges without a rail (U4, C8, R13, D1, C9, C6, U5, U6) | Verified, no effect: the rule guards against bending and clamping, which these edges do not see. Moving them would undo the sensors' isolation. JLCPCB assembled revision 1.0 with 13 such parts | Named in the message. Nothing is approved for production before JLCPCB's yes. Stop: it wants them moved |
| F415, F477, F478 | C | A tab at the wrong place tears a track or cracks a capacitor when it is cut | Verified: the seven allowed stretches keep at least 4.6 mm to the next ceramic part | Production file: every tab inside its stretch, one at 103 to 109 mm of the bottom edge |
| F523 | B, order | The cold checks need pictures and reel labels that nobody had asked JLCPCB for | Added with an X-ray of U15 | Point 8 of the message. Refused: Norman decides before approving what replaces the picture; without U15's X-ray cold row P3 is enough |
| F412, F413, F430 | B, C | The four legs of the USB socket (J1) get little solder, one gets none | Verified: 13 to 15 % of the slot is filled; harm not shown | Stencil openings in the production file, four fillets seen on receipt before the first cable |
| F422 | C | JLCPCB dries the sensors in an oven before assembly because its own record names a higher moisture level | Verified against the makers' sheets | "Bake Components: No", and the message. Stop: U6 or U7 is to be dried |
| F424, F474 | C | A part is short on the day | All 58 lines in stock; U6 186, SW1 and SW2 192, J5 946 | All lines orderable before payment, no substitute |

### Test on prototype

Steps, expected results, stops and fallbacks are in the [bring-up page](rev-2.0-bring-up.md), the [cold checks](rev-2.0-unpowered.md) and the [case page](rev-2.0-case.md).

| ID | Prio | Scenario and impact | Evidence and confidence | Test and fallback |
|---|---|---|---|---|
| F401 | A, firmware | The messages of a 3 A charger look like a withdrawn supply; the unit restarts or stays waiting | Verified. It fails towards loads off, nothing is damaged | New firmware first, then ten cold starts per charger. Fallback: a fixed 5 V charger |
| F402, F446 | B | The processor's cut-off through U15 does not hold: above about 1.6 A (0.9 A at worst) U15 may restart instead of staying off | A gap in TI's text, the block diagram supports it | Cut-off by wire, twice per unit, ten dark minutes, later at about 1.7 A as well. Fallback: another R22, chosen after measuring at which voltage U15 trips; otherwise no unattended use |
| F403, F404 | C, B | C49 behind the current-limit pin: 2.7 instead of 2.0 A for less than a millisecond. A shorted or missing part there raises the limit for good | Verified; parts and tracks stand it | Rows P3a and S2 before the first power |
| F405, F473 | B, C | The reset chip restarts the unit on a dip of the supply | Calculated, not measured: 99 mV left after a radio burst with every tolerance against us, 54 mV before the change. A restart needs a drop of 141 mV | TP2 between 3.30 and 3.41 V; unexplained restarts counted for an hour |
| F441, F466, F470, F500 | B, C | One bad joint at the converter's feedback, or a turned D6, lifts the 3.3 V supply and can cost the module | Verified as a single assembly fault; accepted by Norman on 18 December for one prototype | Stripe of D6, rows P4, P4a, P4b, F1 to F4, feeder and joint records |
| F414 | B | A hidden bridge under U15 bypasses the input switch | Verified | Row P3: TP1 to TP32 before the first power |
| F447, F458 | B | A solder bridge at the radar connector, or a weak short behind the gas sensor's resistor, heats unnoticed | Verified; the switches limit the first | Row P1 at J6 and TP28; TP3 to ground, stop below about 105 Ω |
| F454 | B | A bad resistor at the USB socket makes a source look stronger than it is | Verified | Rows S1 and S1a, and both plug positions in step 7 |
| F443 | B | An open or turned display diode drives the panel past its limits | Uncertain, the controller's reaction is not published. One panel at stake | Row P6c before the panel is connected |
| F444 | C | A tripped display fuse keeps warm | Verified, normal behaviour | Fuse checks of the bring-up page |
| F427, F428, F445, F484 | C | The display's ribbon fits loosely or not deep enough | Accepted pair of panel and socket | Mark on the ribbon, dry fit, ten correct images |
| F418 | B | Short Wi-Fi range: case, panel and two screws stand near the antenna | Verified against Espressif's guide; the board itself is now cut away there | Signal with the case off and on, with and without screws. Fallback: nylon screws |
| F416, F492 | B, C | The front is closer to the radar than Hi-Link asks | Verified: about 3 mm instead of 6.2 mm, effect uncertain | Range with and without the front. Fallback: the front further out |
| F435, F491 | B, C | Supply ripple gives false detections with the LD2410S | Mechanism verified, effect unproven | An empty room with the new firmware. Fallback: the LD2412 or no radar |
| F438, F486 | B | The radar warms the humidity sensor, and in a hot room the display | Estimates: 1 to 6 K at the sensor, 42 to 50 °C at the panel | "Its own heat", supervised day in the closed case. Fallback: the LD2410S, no radar or more vents |
| F449 | C | The humidity sensor restarts on a fast step of its supply | Rejected for operation, a lost reading at most | Failure count of the one-hour test |
| F487, F489 | C, B | The microphone's output misses the processor's input level on paper; an open joint feeds it backwards | Verified on paper; accepted on 16 December | X-ray of U11, sound against silence |
| F410 | C | A radar module soldered in the wrong way round is lost | Verified, the board survives | Labels compared, one meter reading before power |
| F552 | C | A sliver of copper joins the USB 5 V line and a display line that leads into the processor module (0.2 mm apart for 3 mm on the back) | Measured: the only longer stretch; single vias stand as close at three more places. No sign that it happens | Row S3: TP1 and TP32 to TP8 before the first power |
| F436, F476, F490 | C, B | A probe bridges two pads | Verified; TP1 has moved | Handling rules of the bring-up page |

### Deferred

| ID | Prio | Scenario | Reason | Reopen when |
|---|---|---|---|---|
| F459 | B, firmware | A crash in the last second of the gas sensor's heating passes Sensirion's 10 s | Harms that sensor only. Written on the firmware branch | The test image does not contain it |
| F406, F407, F408, F409, F455, F460, F461, F483, F485, F494, F503, F504, F505, F506 | B, C, firmware | Small points of the firmware | No order file changes them; both units run supervised until they are done | Before unattended use |
| F498 | B | The gap under the gas sensor is at the lower end of Sensirion's range | The solder equals Sensirion's own recipe within 1 %. More solder brings bridges | X-ray shows a tilted or bridged U7 |
| F417, F421, F482, F497 | C | Long clock and data lines without unbroken ground; the USB pair is not a pair | Below the parts' limits by calculation | Errors with audio, failed programming |
| F510, F511, F512 | B, A, case | A thick plug does not seat; a button stays pressed; light falls on the pressure sensor, which Bosch forbids | The case is printed at home; wrong readings only | Before the first print |
| F530, F531 | B, C, case | The display window sits 0.45 mm too far left and 0.50 mm too high; open slits above the CO₂ and the humidity sensor let the sun in | The case is printed at home | Before the first print |
| F532, F534, F546 | C | Up to 18 small islands of ground hang on one via each; 98 parts carry a library name whose lands they do not have; the mark for D6's stripe is two short dashes | No loss on this board | Next revision |
| F536 | B | In a hard short behind the input switch (U15) its input can fall faster than TI's absolute limit (12 to 24 V/µs calculated, 10 allowed) | Needs a hard short first; units run supervised | U15 fails after a short on the bench; before unattended use |
| F513, F514 | C, case | Little room around U4 and J1; PETG near the gas sensor | Seen at the first fitting | A part touches the case |

### Closed

| ID | Reason |
|---|---|
| F442, F465, F471, F518 | Corrected on the board, see below |
| F547, F550 | Corrected in the bring-up page and the decision log, see below |
| F548, F549, F551 | Points on this report and its evidence: a margin stated too well and a wrong source, an older log and a wrong count, and one gap in the reviewers' tests. Put right before publication; the gap is named below |
| F519 to F522, F524 to F529, F538 to F541, F543, F544 | Corrected in the order texts and the bring-up page, see below |
| F533, F535, F537 | The fuse's lands (F1) are Bourns' own; the chip capacitors' lands are 0.05 to 0.18 mm longer than Samsung's table, which gives more solder at the ends; the case's fins stand 0.32 mm from the round corners; the coil (L1) may sit either way round |
| F434, F440, F501, F507, F545 | Rejected with the maker's text, a measurement or a calculation |
| F542 | Sensirion recommends a thicker foil for the gas sensor (U7); our openings are larger and give the paste of a 0.125 mm foil, the lower end of Sensirion's range |
| F450, F451, F453 | Closed for supervised use only: a surge, or a fault just below the switch's limit, needs someone who sees it. New: at the first power the current pad (TP34) is read too; steady above 0.1 V (about 0.3 A) is a stop. On the list before unattended use |
| F517 | TI: a supply "must be rated higher than the set current limit". Norman decided: no fixed charger, the firmware adapts the load ([decision](../decisions.md#rev-20-no-fixed-charger-on-25-december-2026)). On a weak charger an overload ends in restarts |
| F423, F429, F437, F448, F452, F456, F457, F462, F463, F467, F475, F488, F515, F516 | Harmless, outside the intended use, or settled by the maker's documents |
| F419, F420, F431, F432, F439, F468, F469, F472, F479, F480, F481, F493, F495, F496, F499, F502 | Inside every limit of a maker or of JLCPCB, no loss shown. Notes for the next revision |

## Fixes

| ID | Priority | Finding | Fix | Before → after | Source | Commit | Picture |
|---|---|---|---|---|---|---|---|
| F405 | B | Little margin between the 3.3 V rail and the reset chip | R3 383 Ω, R4 120 Ω | 54 → 99 mV after a radio burst in the worst case, calculated | TI SLUSEA4D p. 6 (U2), TI SLVSES2J (U16) | `b02c8c9` | - |
| (decision of Norman, not a finding) | C | Long way of the charger's surge through ground | One via, one back track 0.8 mm higher | 23.6 → 10.7 mm of way back through ground | [decision](../decisions.md#rev-20-ground-return-of-the-input-capacitors-on-25-december-2026) | `9a246d0` | [picture](../images/rev-2.0/input-ground-return.png) |
| F476 | B | A slipping probe shorts the charger at TP1 | Pad moved | 1.34 → 7.6 mm to the next bare metal of another net | geometry | `f9a6a2f` | [picture](../images/rev-2.0/tp1-move.png) |
| F508, F509, F464 | order | Remarks too long, or pointing to a PDF | New remarks and message, later reworded | then 198 of 200 and 498 of 500 characters | JLCPCB's order page | `88f121e` | - |
| F519 to F529 | B, C, order | Three sentences could be misread; diodes, stencil, X-ray of U15, pictures and reel labels missing; the ribbon's side and the ban on solvents missing in the bring-up | Texts reworded | 200 of 200, 499 of 500 characters | the eight last reviews | `51b6e13` | - |
| F538 to F541, F543, F544 | B, C, order | "Notch end" could be the notch's inner side; no question for the reel label of U6; no word on air at the humidity sensor (U5); the buttons' 40 s stood as a wish | Texts reworded again, as the fresh reader proposed | 199 of 200, 498 of 500 characters | `text-reader`, `last-check` | `11b70ff`, `9f1b0a7` | - |
| F547, F550 | B, C | A proposed test load at pad TP32, 1.9 mm beside a pad that leads into the processor module; the decision log said that only the X-ray shows a bridge under U15 | Proposal taken out, sentence corrected | - | `prosecutor` | `237d18b` | - |
| F442 | B | Lands of C50 of high density | 0.45 × 0.55 mm at ±0.475 | 0.10 → 0.20 mm of solder beyond the part | Fenghua's specification p. 28, JLCPCB's assembly terms 2.1 | `8675312` | [picture](../images/rev-2.0/preorder-2026-12-25b/last-corrections.png) |
| F518 | C | Holes under the buttons | Four vias beside them | 272 → 271 vias | Alps SKRT specification pp. 4, 5 | `9863feb` | same |
| F465 | A by the letter | Slots with sharp corners | R 0.75 mm | sharp inner corners → none | JLCPCB's capabilities | `09c7035` | same |
| F471 | A | Too much current into the RESET pin | R53 750 Ω | 10.4 → 4.6 mA | TI SLVSES2J §7.3 | `f6170da` | - |

Pages for the bring-up, the cold checks and the case were brought in line in `4b13dd3`; the list of corrections that the check of 24 December left behind is worked off with it.

## Checklist status, footprints, power, straps and parts

On the evidence page: [checklist](rev-2.0-preorder-evidence-2026-12-25b.md#checklist-status), [footprints](rev-2.0-preorder-evidence-2026-12-25b.md#footprints-one-row-per-part-type), [power budget](rev-2.0-preorder-evidence-2026-12-25b.md#power-budget-and-current-paths), [strapping pins](rev-2.0-preorder-evidence-2026-12-25b.md#strapping-pins-and-power-up-states), [bill of materials](rev-2.0-preorder-evidence-2026-12-25b.md#bill-of-materials), [independent analyses](rev-2.0-preorder-evidence-2026-12-25b.md#independent-analyses-kicad-happy), [decision audit](rev-2.0-preorder-evidence-2026-12-25b.md#decision-audit) and [review quality](rev-2.0-preorder-evidence-2026-12-25b.md#review-quality).

## Doubts weighed and rejected

| Doubt | Raised by | Why it does not hold the order |
|---|---|---|
| Two steel screws stand about 4.5 mm beside the antenna | prosecutor, D1 | Known as F418: signal measured with and without them, nylon screws as fallback |
| Copper left between the USB 5 V line and a display line would put 5 V on the module | prosecutor, D2 | No sign that it happens, but one touch with the meter shows it: now in the cold checks (F552). On the front the same line passes two vias of the USB data line at the same distance; no check covers those |
| The makers' drawings of the diode D6 and the USB socket J1 could not be fetched | prosecutor, D3, D4 | A gap of that report only. Both drawings are in the [register](rev-2.0-system.md) and were compared with the lands ([footprints](rev-2.0-preorder-evidence-2026-12-25b.md#footprints-one-row-per-part-type)) |

## Gaps

- **No Rev 2.0 measurement of any kind.** Load steps, start-up surge, loop stability, radio range, sound and case temperature are open until the prototypes run. No oscilloscope is available.
- **The layout area passed its private test only at the third attempt,** an exception to the check's own rule that Norman allowed ([details](rev-2.0-preorder-evidence-2026-12-25b.md#private-tests-and-clean-coverage)). None of its valid tests was about currents or heat in tracks. Two of its findings touch such figures: F507 was calculated again by a verifier and its path followed on the copper by the prosecutor; F469 rests on the radar switches' own current limit and thermal cutout.
- **JLCPCB's side of the remarks was not seen.** The limits come from the program of its public order page. Whether the workshop follows them shows in its answer, the production file and the placement preview.
- **The case program did not run** (`uv` and `build123d` are missing and nothing may be installed). The changed outline was compared with the case's dimensions by calculation.
- **No circuit simulation** and no second Gerber viewer (ngspice and gerbv are missing). The Gerbers were read by `check_fab.py`, by kicad-happy and by the reviewers' own scripts.
- **No firmware was built or run** for this check. Its source was read as of `1e0932d`; the new firmware is written on a branch of its own.
- **Three critical claims stay unproven and two cannot be shown without parts;** each has a bound and a test in the [decision audit](rev-2.0-preorder-evidence-2026-12-25b.md#decision-audit).

### Firmware work

None of it holds the order. Most of it is written on the branch `firmware-2.0-prep`, not yet built or run.

1. **Before the first charger test:** three equal readings before loads are shed (F401).
2. **Before the first power with the gas sensor:** the crash path switches the sensors off first (F459).
3. **Before unattended use:** current reading and cut-off, in a way that also holds at high load (F402, F446), USB-A chargers recognised or set by hand (F517), radar off before an update (F455), the pressure sensor's "no value yet" (F460), settings saved in the stricter order (F505), 180 s between display refreshes (F483), and the points of the list above.

## For Norman at the order

The steps are in [`ordering.md`](ordering.md#revision-20). Nothing has been uploaded, asked or reserved.

| When | Check | Loss it prevents | Stop if |
|---|---|---|---|
| Before payment | The files in `preorder/2026-12-25b/order/` have the SHA-256 above | A different board | Any differs |
| Before payment | 5 PCBs, 2 assembled, Standard, top side, 0.10 mm stencil, ENIG, 1.6 mm; confirm production file and placement both on | Losing the later stops | An option is missing |
| Before payment | All 58 lines orderable, no substitute: U6, SW1/SW2 and J5 first. U6's Sensirion number is asked after the order; an unknown number is [accepted](../decisions.md#rev-20-unknown-product-number-of-sensor-u6-accepted-on-26-december-2026) (Norman, 26 December) | Boards without a part | A line is short, replaced or on pre-order without a date |
| Before payment | Depaneling service: no. Bake Components: no. Mark on PCB: unique number removed | Rails taken off by force; overheated sensors; a serial number too small to read | An option cannot be set |
| Before payment | Both saved remarks equal the page to the last word | Lost instructions on tabs, stencil, heat, air and washing | Text is cut |
| Right after the order | Send the prepared [message](ordering.md#revision-20) in the chat | Every rule that shows in no picture | No clear yes to every point: approve nothing, ask JLCPCB to correct or cancel |
| Before production | X-ray of U6, U7, U8, U11 and U15; joint photographs and reel labels (point 8) | Hidden joints that nobody sees, a wrong reel | X-ray of U6, U7, U8 or U11 refused, or a picture refused (Norman decides). Without U15's X-ray cold row P3 decides |
| Before production | Production file: rails on the long edges, mouse bites and no V-cut, tabs only in the seven stretches, no tooling hole on the board, slots with round corners as drawn | Cracked capacitors, torn tracks | Any point differs |
| Before production | Stencil: J1's four leg openings are there, uncut; all others as in our paste layer | A USB socket without solder at its legs | An opening is missing, cut or moved |
| Before assembly | Placement preview: pin 1 of U1 and U3, D6's stripe toward the USB socket, then the list in `ordering.md`; J6 empty | Two boards with turned parts | Any part is turned or shifted |
| On receipt, unpowered | J1's four fillets, seen obliquely from above, the X-rays, bags; then the [cold checks](rev-2.0-unpowered.md) on both boards | First power into a fault | As written there |

Have ready for the boards: calipers, a magnifier, a room thermometer, a fixed 5 V USB-C charger rated 3 A and a switched socket strip.
