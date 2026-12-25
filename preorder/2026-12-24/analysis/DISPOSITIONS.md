# Dispositions by cause (after the independent disposition review of 25 December)

Scope: candidate `f6cc6ee`, five PCBs, two assembled, supervised prototypes, a multimeter only. Dispositions as in `docs/hardware/review-policy.md`.
"Existing" = the check already stands in the project's order, unpowered or bring-up pages. IDs, sources and results: `FINDINGS.md`. T numbers: `TEXT-CORRECTIONS.md`.

| ID | Proposal | Why delay would or would not help | Action, expected result, stop, fallback |
|---|---|---|---|
| F202 | Test on prototype | The late answer (up to about 0.5 s during a flash erase) costs a restart at most. Only firmware can change it | Existing: bring-up step 7, ten cold starts per charger. Firmware list with F201. Reopen if a unit goes dark when a charger is shared |
| F204 | Check at order | An open ring shows on the X-ray, before the board is used. A paste change now would be a new, untried stencil | Existing: X-ray of U11 on both boards, "ring closed all round". Stop: a gap through the ring. Fallback: ring paste of radius 0.595 to 0.780 mm with four 0.10 mm gaps in the next stencil |
| F205 | Check at order | The oven's band cannot be tuned for one order, the same service soldered this sensor on revision 1.0 | Existing: remark names 245 °C and asks for an objection; product number 3.000.960 on the reel before payment. Stop: another article or an objection |
| F206 | Closed (rejected) | Only the SCD41's 60 s is a limit, the others are recommendations | - |
| F207 | Check at order | A shortage shows before payment and stops nothing already made | Existing: stock of all 56 lines on the day. After other customers' advance orders nothing was left of U6 (191 in stock), SW1/SW2 (210) and U5 (3,575). If one is missing: do not pay, back to engineering |
| F208 | Test on prototype | About 50 mV of margin with every tolerance against us; not an expected fault, and a changed divider would move the rail of every part | Existing: TP2 at 3.25 V or more (step 4), the one-hour load test counts unexplained restarts, reported as "power-on". Stop: any unexplained restart. Fallback: R4 147 Ω, hand work on a 0402 part |
| F209 | Test on prototype | 16 mV and 8 mV of drop, bus rise at most 186 of 300 ns | Existing: step 8, sensor bus. The failure totals per sensor stay where they were. Next revision: wider supply and return |
| F210 | Defer (next revision) | 0.2 to 0.35 V coupled against a limit of 0.825 V | Reopen on microphone or bus errors that appear only with audio on |
| F211 | Defer (next revision) | 1 to 2 mV | Two more ground vias at C1 pad 2 and C2 pad 2. Reopen on unexplained resets |
| F214, F220, F221, F223, F224, F225 | Closed | Settled by the makers' documents or by the project's own order page | - |
| F215 | Defer (text) | The LD2410S takes about 0.1 mA, but its supply follows the sensors, not the radar setting | One sentence in the portal text. Known since 19 December |
| F216 | Test on prototype | No free pin, each switch limits its own short | Existing: P1 reads J6 pin 8 and TP28 to ground, step 10 repeats it after soldering. Stop: near-short |
| F217 | Closed | A description given to reviewers, not the product. The pages say what a computer port may do | - |
| F218 | Closed | Sensirion's current sheet v1.7 counts, JLCPCB's link is old | - |
| F219 | Defer | Value, voltage and land are right in any case, only the crack resistance is unproven | Existing: line in `ordering.md`, Norman opens TDK's page once in a browser. Cold rows P2 read each capacitor |
| F222 | Test on prototype | Worst overlap 0.05 mm; accepted pair of panel and socket | Existing: ribbon fit check, T5 with ten correct images. T6 adds the mark at 2.1 mm |
| F226 | Closed | The firmware never enables that output | A comment for whoever writes a driver: firmware list |
| F228 | Defer (next revision) | Matters only if somebody updates footprints from a library, which the generator never does | Rename one footprint |
| F229 | Closed (covered) | - | Bring-up step 9 and the remark: lock delivered as is, never closed empty |
| F230 | Defer (next revision) | EMI only | - |
| F231 | Closed (covered) | - | Bring-up step 10 names 200 °C, no hot air; the order page names no cleaning |
| F233 | Check at order | Two microphones and the capacitors are in stock | Existing: stock. Replacement for C1, C2, C5: CL21A226MAYNNN (C602037) |
| F234, F235, F236, F238, F245, F247, F253, F263, F268, F273 | Defer (next revision or firmware list) | No loss shown for two supervised prototypes | Reopen on a related fault, for sale, or on observed interference |
| F237 | Test on prototype | A cure would be another outline. The range shows on the first unit | Existing: step 8, bare against housed, `rssi_dbm` better than about -75 at the place of use. Fallback: access point or place; next revision: antenna past the edge |
| F239, F242, F287, F300 | Defer (documents) | No effect on the boards | Citations corrected with the register entries; the case program and the eFuse note wait for the next change |
| F240 | Check at order | 51 of 56 drawings are stored records; a changed one shows in the placement preview | Existing: fresh drawings on the day where allowed, preview table. Stop: any part that stands differently |
| F241 | Check at order: text (T3, T4) | The two steps are missing in the page only | T3, T4 |
| F243 | Closed (covered) | JLCPCB places only the parts selected in the order | Existing: "Disable substitutions" in the order settings |
| F244 | Check at order | The production file shows the hole positions before anything is made | Existing: remark and `ordering.md` file check (hole edge at most 0.40 mm inside, 0.30 mm to copper). Fallback: cut and file as written, never bend |
| F246 | Test on prototype | The two M3 x 8 screws of the case are metal and stand about 3 mm beside the antenna's module. Only the range shows whether it matters | Same test as F237, bare against housed. Fallback: nylon screws in the threads the steel ones have cut |
| F248 | Test on prototype | A dark unit after a contact gap is safe. Another part number would change the behaviour after every real short, which wants its own review | Existing: count of dark boards. Fallback: replug. Before unattended use Norman decides between today's part and TPS259474A (same land, tries again by itself) |
| F249 | Closed (rejected) | The note belongs to the VCOM capacitor, which is C24 and keeps 0.85 µF | If pictures are poor, C24 first (existing, step 9) |
| F250, F251 | Test on prototype | 40 to 90 mV of step; no instrument for ripple exists here | Existing: SHT45 failures and the fallback total in the one-hour test, CO₂ baseline in step 8 |
| F252 | Closed | 10 mA for 3 µs against 20 mA absolute; a larger R53 would weaken the reset | - |
| F254 | Test on prototype | The circuit is the panel maker's own. One panel is at stake, and the fault would be an assembly fault, which cold readings find | T1: two diode readings on each board before the panel. Stop: overload, or conduction in both directions. Before unattended use: Norman's existing decision on the display's overvoltage path |
| F255 | Closed (accepted scope) | The panel is never plugged with power on | - |
| F256 | Closed (rejected) | - | - |
| F257 | Test on prototype | Both sides stand on the same rail | Existing: images correct in ten refreshes |
| F258 | Test on prototype | One open part misreads the charger by one class and withholds loads | Existing: rows S1 and S1a. Stop: values outside 4.98 and 52.55 kΩ |
| F259 | Defer (firmware) | Needs a source that offers 3 A and sags by 1 V. Loads are off in the loop | Existing: "source" checks of step 7. A start screen that keeps coming back means unplug and another charger. Firmware list, before unattended use |
| F260 | Defer (firmware list) | A sender can store the option only while the unit runs on a good source | Existing warning on MQTT. Change that option only in the portal |
| F261, F262 | Defer (firmware list) | Seconds of load after a crash; computer ports are for programming only | - |
| F264 | Check at order | - | Existing: U1's direction in the placement preview table |
| F265 | Test on prototype | Accepted for supervised use since 22 December | Existing: P7 on both boards; the sensor cutoff before unattended use |
| F266 | Defer (firmware) | Only a crash in the last seconds of the conditioning passes 10 s, and it harms that sensor only | Firmware list: heater off in the panic handler, before unattended use |
| F267, F274, F275 | Closed (accepted or below any limit) | - | Rows P3a and P3b read the neighbours of U15 |
| F269 | Test on prototype | Needs both capacitors of the pair shorted. No board change removes a cracked part | Existing: P1 and P2 cold, item 4 before unattended use. T2 repeats TP1 to ground after soldering at J6 |
| F270 | Closed (rejected) | The standard excludes contacts inside a metal shell | - |
| F271 | Test on prototype | Every limit leaves a band below it, a lower one would trip on normal load | Existing: supervised use, feel the board, heat test before unattended use |
| F272 | Closed | Never part of a test or of normal use | - |
| F277 | Defer (firmware) | Wear over years, can be set in the portal on the first day | Firmware list: default 180 s. The present setting can be 180 s from the start |
| F278, F279 | Test on prototype | The owner's own work, visible before power | T6 for the tail. Existing: step 10 reads the module's supply pin before power |
| F280 | Test on prototype | Mechanism real, harm unproven; the LD2412 is the other choice | Existing: step 10, reports of the module when a reader exists. Fallback: LD2412 |
| F282 | Defer (next revision) | The panel lies behind the case, no surge source inside it | - |
| F283 | Test on prototype | Only the printed front sets the distance | Existing decision of 9 December. Fallback: a front raised by about 3 mm above the antenna |
| F284 | Closed (no effect found) | The paste equals Sensirion's own recipe; the two tracks cannot be moved outside | Existing: X-ray |
| F286 | Closed (rejected) | 238 mA at least against 200 mA asked for | - |
| F290 | Closed (by T10) | One character of the former long remark, which is gone | The new remarks are plain ASCII, checked by the script |
| F298, F299 | Defer (firmware list) | Harmless, and one unit recoverable by cable | - |
| F301 | Test on prototype: text (T8) | The waiting time stands only in the revision 1.0 part of the order page | T8 |
| F281 | Defer (firmware) | A worn or damaged panel at worst, no hazard; both causes are firmware or a sender on the owner's own network | Firmware list, before unattended use: one forced refresh per 180 s, a reset pulse after "BUSY not released". Until then: a display fault on the LED means unplug |
| F295 | Check at order, text (T9) | The open joint would show in the ordered X-ray. The part it stresses is the one already lost | T9: look at pads 1, 2, 4, 5 and 6 in U11's X-ray. A pad without solder: note it, sound level off on that board until it is reviewed. Existing: microphone check in step 8. Fallback: no microphone on that unit |
| F296 | Closed (harmless) | The picture after a restart is a full refresh | - |
| F297 | Closed (rejected) | - | Not to be automated: `sensors` off and on |
| F201 | **Test on prototype, firmware before the first charger test** | The board and every part stay as they are; a wait saves nothing, the cure is loaded over USB. In the meantime loads go off and nothing is damaged | Existing: step 7, ten cold starts per charger, a fresh `/boot` report with 3.0A each time. Stop: no report. Fallback: fixed 5 V charger without Power Delivery. Firmware list, first place: three equal readings before loads are shed, in three places of the code, and a second look after a restricted start |
| F203 | Defer (firmware) | The lines at J6 are right in the netlist and in the pin map; what is missing is a program that reads them | Firmware list: a reader for the module. Before the first module is soldered, a wire test at J6 with that image is worth having, not required. Until then step 10 checks supplies only |
| F212 | Test on prototype, and tell Norman | Neither the order nor the open bench can lose a module; the case is a warm closed unit that restarts. Another diode was looked at and chosen on 24 December, no better part is known | Existing: cooling rule until item 6 of "Before unattended use" is passed (chip at most 15 °C above the room), and Norman's acceptance named there. The question to Norman stands in the report |
| F213 | Test on prototype | A supply inside the USB limits has 0.28 V to spare | Existing: TP1 idle and under load (steps 4 and 8). Fallback: another charger or a shorter cable |
| F227 | Closed (harmless) | The pad need not be soldered at all | Next revision: 0.25/0.50 mm vias |
| F276 | Check at order, then test on prototype | The openings are in our paste layer; leaving them out would show in the production file | Existing: production file, record of the four legs, own look from the component side before a cable goes in. Stop: a leg that is not joined |
| F304 | Test on prototype | Accepted on 16 December, no new evidence. A buffer would not close the gap on paper either | Existing: step 8, microphone at both sample rates. Fallback: no sound level on that unit |
| F305 | Defer (next revision) | Reading quality only | Next revision: hole 0.6 mm, capacitor at pin 5. Sound level is compared with and without the case in step 8 |
| F306 | Defer (firmware list) | Only during a lasting short on the sensor supply, which P1 at TP3 finds cold | Firmware list: sensor supply off when no sensor answers after one retry |
| F232 | Test on prototype | Colour of a status light only | Existing: LED colours in step 7. If one is dim: raise its share in the firmware; smaller resistors do not help the bad case |
| F288 | Test on prototype | One missing or open part on one board, found cold and at the first start | Existing: row S2 (about 4.7 kΩ), board ID line of step 7 before a radar is fitted. Stop: "revision 1.0". Fallback: fit R22, erase the stored settings over USB |
| F289 | **Correct before the order (T10), then check at order** | The loss would be certain, on both boards, and no prototype test could find it in time: most process rules for the sensors would never reach JLCPCB. The boards and the order files do not change | T10: two short remarks that fit, and the full rules as a two-page PDF attached to the assembly remark. On the order page: both remarks complete, the attachment listed. In the production file: everything that shows there. Stop: JLCPCB refuses a rule or does not accept the PDF |
| F291 | Test on prototype | The case is printed at home | Existing: the cable clicks home, case page. Fallback: a cable with a slimmer plug, or file the lower edge by 0.6 mm. Next print: opening 0.6 mm lower and 13.4 mm wide (T11) |
| F292 | Test on prototype | As F291 | Existing: both buttons checked in the shell before closing, ten starts of the closed unit. Fallback: thin the wall opposite the button by 0.3 mm. Next print as noted (T11) |
| F293 | Test on prototype | A thick board opens the seam by a hair instead of bending | Existing: calipers and paper strips, case page |
| F294 | Closed (rejected) | - | Existing: look at the joints of J5 and J1 |
| F310 | Test on prototype (text T11) | The case is printed and hung up at home | Case page, one line: a wall screw's head at most 7 mm wide and 2.3 mm thick, turned in until it holds without pressing. Stop: the case has to be pushed onto the screws |
| F285 | Closed (rejected) | Two limits were mixed. The present opening is Bosch's 2.2 mm plus registration | Existing: pressure of both units side by side, step 8 |
| F302 | Defer to the firmware, before the first flash | Nothing on the board changes it in time or needs to: one line in the firmware does. Revision 1.0's sensors run at the same drive. Without an oscilloscope no test can show the pulse | Firmware list: weakest drive (`GPIO_DRIVE_CAP_0`) on SDA and SCL in `EspI2cBus::open()`, revision 2.0 only or tried on 1.0 too, then a day without bus errors. Reopen if Espressif names an edge time or a sensor fails |
| F303 | Test on prototype | An estimate at the edge of the panel's range, only in a 35 °C room with the LD2412. The case is printed at home | Existing: the supervised day (chip at most 15 K above the room, radar on). Stop: more than 15 K. Fallback: LD2410S, no radar, or more vents in the next print; at 12 to 15 K name the room limit (50 °C minus the rise) |
| F307 | Check at order | Only the production file can move a tab, and all three are 6.4 mm and more from the nearest place one may sit. Narrower windows would leave the top edge 34 mm without a tab and do nothing for C30 | Existing: production file, no tab in the nine stretches; cutting without bending (`ordering.md`); cold rows P1, P5a and P6a (C26 directly) before the first power. Stop: a short. Fallback: replace the capacitor |
| F308 | Defer (next print) | The error concerns the reading only, and the cure costs nothing: U5 and U7 lie outside the closed square, U11 hears through the board. A lamp test would change no action (disposition review 1) | T11: grille closed over 8 x 8 mm above U8 in the next print. Until then no sun or lamp on the grille when the pressure matters. Reopen if the pressure follows the light with the grille closed |
| F309 | Closed (rejected) | - | Nothing. TP1 and TP32 are read in the supervised run anyway |

## Round 2: causes from the first red team (25 December)

| ID | Proposal | Why delay would or would not help | Action, expected result, stop, fallback |
|---|---|---|---|
| F311 | **Correct before the order (T12), then check at order** | A tab in the wrong place can crack ceramic capacitors on both boards. The production file shows every tab before anything is made, so the check there is the real protection; the remark lowers the chance that a round of corrections is needed | T12: the PCB remark names the seven stretches itself (198 of 200 characters). Existing: every tab compared on the production file, no approval before. The page now says that JLCPCB may move tabs of a panel that is only described. Stop: a tab in one of the nine stretches, or none at 103 to 109 mm of the bottom edge |
| F312 | Test on prototype, row corrected (T13) | Nothing is lost by finding a shorted diode on the unpowered board; the row exists for that and missed one case | T13: second reading 1.5 to 2.5 times the first; about equal to the first: D3 or D4 shorted. Stop: no panel on that board. Without a suitable meter: a look at stripes and joints, row left unresolved |
| F313 | Closed (rejected) | The figures are those of the current release 2.5 | The case page names both releases (T15) |
| F314 | Closed by T14 | Costs nothing | T14: five small pads named at U11, four more labels, a line with date and file names, "holes of 0.60 mm centred on the outline are fine" |
| F315 | Closed by T15 | Wording | T15 |

## Round 3: causes from the second red team (25 December)

| ID | Proposal | Why delay would or would not help | Action, expected result, stop, fallback |
|---|---|---|---|
| F316 | Closed by T16 | Costs nothing before the order | T16: the remark points to the PDF, says "within" and "1 tab must", 198 characters |
| F317 | Closed by T17 | The rails come from JLCPCB with both by default (form setting, its panelisation page, point 8); only the reason on the page was wrong | T17. Existing look at the production file: both are in the rails |
| F318 | **Check at order**, with T16 and T17 | A moved tab can stand at a ceramic capacitor on both boards. The production file shows it before anything is made. The tracks themselves have room: 0.40 mm from a hole of 0.60 mm on the outline | T17: the chat message asks for the stretches and for a question before a tab is moved; the PDF says that the tracks are intended. Production file: every tab wholly inside its stretch. Stop: a tab outside |
| F319 | **Check at order**, with T18 | A tab of 5 mm fits into 6 mm. At the socket nothing is lost by moving the end of the stretch by 2 mm | T18: stretch 18 to 26 mm. Production file: tab at least 5 mm long and wholly inside |
| F320 | Closed by T19 | Wording | T19 |

## Last reviews: causes from the third red team, the final blind review and both loss reviews (25 December)

No correction round is left, so nothing here changes a file of the candidate. The choices are: check at the order, note for the next edit, closed.

| ID | Proposal | Why delay would or would not help | Action, expected result, stop, fallback |
|---|---|---|---|
| F321 | Check at order | A mirrored reading would put tabs at 35 to 42 mm of the bottom edge, at the USB socket. The production file shows it before anything is made | Existing: every tab measured on the production file from the U4 end, seen from the top; all inside the seven stretches. Stop: a tab outside |
| F322 | Check at order | All visible before payment or on the production file; two of the three are on the order page already | Existing: depaneling service off (`ordering.md`, step 2); tooling holes and fiducials only in the rails, none on the board (production file). New: neighbouring tabs at most 60 mm apart (JLCPCB: a set every 50 to 60 mm). Stop: a tooling hole on the board, or a wider gap |
| F323 | Defer (next edit of the pages) | Only reasons and hints; the limits themselves are right (26 mm, never past the outline, P4a's stop at 0.3 V) | In the report: turn the board over to check the back while cutting; keep any reading taken. Reopen with the next edit of `ordering.md` or the unpowered page |
| F324 | Check at order | Verified by the lead in Sensirion's figure 4 and in the paste layer. The paste layer is right and the order says that U6's openings stay exactly as drawn. The wrong sentence can cost a question, or a look at the wrong place on the X-ray. It can not move solder | One more sentence in the message to JLCPCB that the order page already prescribes: the area free of solder is the corner between pins 10 and 11, 2.94 mm from the centre both ways, not the middle pad. X-ray: that corner free of solder. Stop: JLCPCB wants to change U6's openings. Fallback: CO₂ compared with fresh air and the other unit (existing test). The PDF's sentence is corrected with the next change of the order files |
| F325 | Closed | `ordering.md`, "Mark on PCB", already says "unique string removed" | - |
| F326 | Closed | The rows exist: P1, P3, P4, P4a, F2 | - |
| F327 | Closed (rejected) | HRO's drawing gives the slots of our board | - |
| F328 | Closed (accepted, no action) | 17 mW, no limit touched, wanted because of D6's leakage | - |
| F329 | Test on prototype | Nothing about the board changes it: any gull-wing lead can be left open. The sensor supply stays off at the first power, so there is time to look | Look at all five joints of U3 in step 1 of the bring-up, in the same pass as its pin 1. Stop: a lead without a fillet, above all the middle one of the three. Fallback: solder that joint before power |

## Checks proposed by reviewers and what becomes of them

A check stays only if it can change a decision and nothing existing answers it (`agents.md`, manual inspection benefit).

| Proposed check | By | Kept? | Why |
|---|---|---|---|
| Diode test of D2, D3 and D4 | F254 | yes, T1 | The only cold look at three parts that can be open or turned |
| TP1 to TP4 again after the radar is soldered | F269 | yes, T2 | One reading, a cracked input pair is limited by the charger only |
| Mark on the display tail | F222, F278 | yes, T6 | Seating cannot be judged otherwise |
| Five pads of U11 on the X-ray | F295 | yes, T9 | Same picture, one more look |
| Neighbours of TP17 to TP21 for shorts | F222 | no | Row P6 and the display's first picture answer it; the maker's overlap is 0.05 mm at worst |
| TP14 to R47 after cutting the tab | F244 | no | The microphone's own test finds a torn track, nothing is harmed by finding it powered |
| Island tracks from the front (C30, C13 to TP3) | claims-11 C164 | no | All five sensors answering says the same, a torn feed harms nothing |
| Values of R28, R32, R33 and R42 in circuit | claims-11 C164 | R42 covered (row P3a), the others no | An open one lowers the radar's limit to about 30 mA (TI SLVSCJ0F eq. 1): the radar does not start, nothing is harmed. A wrong reel is a question of the loading record |
| Reading at TP20 on the running board | F254 | no | A probe slip at 20 V can end a display, T1 answers it cold |
| RESET held on a warm, running board | D6 question | no | It provokes the fault it looks for |
| 2 A for ten minutes through the input | claims-11 C161 | no | U15 may already switch off at 1.8 A (verified-late5). The one-hour load test runs the real load |
| C26 in the diode range at TP31 | F307 | no | Row P6a reads across C26 itself |
| Lamp on the grille, pressure watched | F308, 23 December F21 | no | Closing the grille above U8 is free and is done in the next print anyway, so the test would decide nothing (disposition review 1) |
| Range with and without screws | F246 | existing | Bare against housed, step 8 |

## Disposition review 1 (`../findings/disposition-1.md`) and how each objection was settled

It covers every cause F201 to F310, every proposed check and T1 to T11. **No hold.** 110 causes: 109 dispositions agreed, one changed (F308).

| Objection | Settled |
|---|---|
| F308: no lamp test, close the grille in the next print outright | Accepted. The step agreed on 23 December is dropped, one action less for Norman |
| F207: U5 also had nothing left after advance orders | Accepted, named in the row and in the report |
| F290: closed by T10 instead of a check | Accepted |
| T3: does not belong to the gas sensor's item | Accepted, in another place: item 1 of "Before unattended use", which already names the charger test |
| T4: step 8 has no closed case and no radar yet | Accepted: part of the supervised day (item 6), with its room thermometer. The second unit is no longer needed for the comparison |
| T9: "do not power that board" is too strong | Accepted: note it, sound level off in the setup portal until reviewed. "No panel and no radar on that board" was not taken over: nothing connects them with the microphone's joint |
| T10, 1 to 3: 9.8 N, low acceleration at U8, "front = at the board edge" | Accepted, in the PDF |
| T10, 4: different stencil scope in remark and PDF | Accepted: both name the same eight parts, as the former remark did |
| T10, 5: "all 4 legs soldered" invites hand soldering | Accepted: "solder on all 4 legs; ask before hand soldering" |
| T10, 6: the PCB remark points to the PDF for tabs only | Accepted: "Tabs, holes, fiducials: see PDF at assembly remark" |
| T10, 7: two former sentences dropped on purpose | Agreed by the reviewer |
| T10, 8: packing text to be pasted, not cited | Accepted |
| T10, 9: labels cover neighbouring pads in the two pictures | Accepted: surroundings faded, plain pin numbers beside the pads |
| Step 1 of `ordering.md` still counts the set of 23 December; the PDF fits this board only; a new PDF has a new hash | Accepted: counts corrected, both warnings added. The paragraph "not cleared" changes with the verdict |
| F212 needs Norman's explicit decision before unattended use, not at the order | Agreed, stated so in the report |

Gaps it names: Sensirion's five days (read by `claims-verified-12.md`) and JLCPCB's limits (read twice: `verified-late3.md` and the lead, `../evidence/jlc-order-page/README.md`).

## Disposition review 2 (`../findings/disposition-2.md`) and the check of the causes (`../findings/verified-late6.md`)

Both by Claude Opus 5.5 at high, at the same time and without each other's result. No hold; all five dispositions agreed.

| Objection | Settled |
|---|---|
| verified-late6: the new PCB remark no longer asks for fiducials and tooling holes, and JLCPCB's guide says that it adds nothing that was not asked for | Taken over: the remark names them again (200 of 200 characters). disposition-2 asked for the same look on the production file: added to that list |
| verified-late6: end the first bottom stretch at 27 instead of 28 mm, clear of J1's courtyard | Not taken over. A set of holes is about 4.4 mm wide in a stretch of 10 mm, J1's body starts at 28.58 mm, and the stretch was checked by four reviewers as it is. The production file shows where the tab stands |
| verified-late6 confirms F313 (plug 12.35 x 6.5 mm) | Rejected. Read again by the lead in release 2.5 of March 2026, p. 54, and by disposition-2, pp. 54 and 66: 12.85 x 7.0 mm. The verifier had release 2.0 of 2019 |
| verified-late6: "0.6 mm lower" must not move the upper edge of the opening | Taken over |
| disposition-2: "9 stretches of the PCB remark" is no longer true; three other sentences describe the old remark | Taken over (`ordering.md`, two places; `rev-2.0-case.md`). `order/ORDER.md` in the export is written from `ordering.md` at every export |
| disposition-2: P6c needs one repeat before a stop, and its fallback must not hold the first power of both boards | Taken over: repeat once; without a suitable meter the row counts as inspection-only and decides about the panel only (cold-check page, sheet and step 3.3 of the bring-up page) |
| disposition-2: name the firmware by its release, not by its behaviour | Taken over: the release of step 6 must contain the change |
| disposition-2: "where the values are shown" can mean the unit's own panel | Taken over |
| disposition-2: the frozen ZIP must have the name in the PDF, and the new PDF's hash goes into the record | Step of phase 12 |
| disposition-2, optional: the generator should test the remark itself, not the page | Taken over |

## Disposition review 3 (`../findings/disposition-3.md`) and the check of the causes (`../findings/verified-late7.md`)

Reviewer Claude Opus 5.5, verifier Claude Opus 5.6, both at high. No hold; all five dispositions agreed. The verifier put F316 to F319 from B to C.

| Objection | Settled |
|---|---|
| disposition-3: point 8 of JLCPCB's panelisation page holds only for "Panel by JLCPCB" | Taken over: the page now cites the order form's own help text at our setting (`../evidence/jlc-order-page/README.md`) |
| disposition-3: `ordering.md` still names 18 to 28 mm in one place | Taken over |
| disposition-3: "at least 7.64/4.23" in the system register does not fit the present board | Taken over: the figures stay as they were, marked there as the earlier board's |
| disposition-3: a tab under 5 mm is a question to JLCPCB, no new gate | As the page has it: "ask to move" and no approval before all points agree |
| disposition-3, optional: upper limit of the ratio in row P6c 3 instead of 2.5 | Not taken over. Only two diodes that both stand 20 mV off in opposite directions reach 2.5; then the row is repeated and one panel waits for a look at the readings |
| verified-late7: shorten 18 to 28 mm only if the files are reissued anyway | They are: the order files are frozen at the end of this check |
| verified-late7: do not draw tooling holes and fiducials in the PDF | Not drawn |
| verified-late7: JLCPCB offers a service that removes the rails | Taken over: it stays off |

## Disposition review 4 (F321 to F328) and how its points were settled

No hold. Seven of eight proposals agreed, one agreed in part. All its points were taken over:

| Point | Settled |
|---|---|
| F322: "at least three tabs" has no source and could cost a needless round with JLCPCB; the 60 mm rule decides every practical case | Taken over: the number is dropped, the distance stays |
| F324: "in both directions" has no sign | Taken over: "the lower left corner of U6 in the top view, beside the two openings of 1.10 x 0.625 mm" |
| F324: an X-ray shows solder, not flux | Taken over in the order page's header |
| F325: wrong line number | Named by its heading now |
| Passed over by the lead: nobody looks at U3's ground joint | New cause F329 |
| The reserve of about 0.2 A at the input switch rests on U3's typical limit | Known (F248). The first starts of the sensor supply are watched for it: the bring-up page already says what to do when U15 latches |

## Last reviews: the prosecutor's causes F330 to F335, and F324 again (25 December)

No correction round is left, so nothing here changes a file of the candidate or the text of an instruction page. New texts for the pages stand in the report's section "Corrections to the instructions"; the
pages get a pointer to it at the top, and the corrections are offered as a small task before the boards arrive. The header of the order page and the report itself are written with the verdict and hold the rest.

| ID | Proposal | Why delay would or would not help | Action, expected result, stop, fallback |
|---|---|---|---|
| F330 | Test on prototype, with F212's question to Norman | The order and the open bench create no exposure; the first closed run does, after delivery. The board stays as it is: no better diode is known and R54 was taken out by decision. The report's claim that the cooling rule keeps the units safe was wrong and is gone | Until item 6 of "Before unattended use" is passed and Norman has answered: one closed unit at a time, room at most 30 °C. By calculation D6 then stays near 45 °C or below, under the 49 °C at which a part leaking ten times the typical current passes 3.6 V in reset. Stop: chip more than 15 °C above the room. Fallback: a socket that stays off after a power cut, or the open bench |
| F331 | Test on prototype | Case and instructions only, nothing JLCPCB makes | Ten starts as before, a dark one judged by the COM port instead of TP2. Stop: a held button. Fallback: file or reprint. Recommended: the three changes of the case model before the first print, as a task of its own |
| F332 | Check at order | The stop exists on the order page and works before production; it was only missing in the short table | "Bake Components: No" before payment, question 4 of the chat message after it. Stop: no answer, or above 70 °C (U6, U7) or 45 °C (U12 on its tape) |
| F333 | Check at order | Wording of a page; the two manual confirmations hold the production in any case | One message right after the order, both manual confirmations switched on before payment, nothing approved before the answer |
| F334 | Test on prototype | Two rows of the cold checks | New text: at most about 25 kohm with red on +5V, overload means no contact |
| F335 | Defer (next edit of the pages) | Numbers and wording; the guide has the strict value wherever the reading sheet has none | Texts in the report. The exception for C6.1 disappears with the header of the order page |
| F324 | Check at order, unchanged | Two reviewers disagree. Disposition review 4: keep the PDF and send the message, because a new PDF would need a round that the procedure does not have. Prosecutor: write the PDF again, about an hour, because the PDF is not among the files the policy freezes and a comparison of the text can prove the change. Lead: keep it. The board files are right, the remark and the PDF tell JLCPCB to take the openings of U6 as drawn, and a new file made after the last review would be the only unreviewed one in the order. Norman is told that they can have a corrected PDF as a short extra run | Point 2 of the chat message. Stop: JLCPCB wants to change U6's openings |

## Last reviews: how the points of verifier late8 and of disposition review 5 were settled (25 December)

Reports: [`verified-late8.md`](../findings/verified-late8.md), [`disposition-5.md`](../findings/disposition-5.md). No hold. The dispositions of the section above stay; the texts and two priorities change.

| Point | Settled |
|---|---|
| F330 is B, not A. The interim rule let closed units run before Norman has answered (disposition-5), and a socket that stays off after a power cut is the only thing that prevents the event (both) | Taken over. No closed unit on a normal socket before the answer. The question is limited to the supervised tests; unattended use stays a separate question after item 6. The report no longer says that the unit "stays inside the limit" |
| F330: item 6 allows 35 °C, the interim rule 30 °C; the second unit after a failure of the first (late8) | Taken over: item 6 at 30 °C too until it is passed; the second unit stays open until the cause is known |
| F330: "warm" instead of "hot to the touch" at RESET (late8) | In part: no RESET through the case of a warm unit. On the open bench "hot" stays: at 45 °C D6 must leak about 13 times as much as usual, and later tests need the button |
| F331 is C in part: the reading before closing already finds a held RESET without power (late8) | Taken over |
| F331: a COM port without log lines also appears on a healthy board (both). Late8 proposes `esptool --before no-reset`, disposition-5 the boot line after a restart | Neither is taken: the first is untried, and by late8's source a restart over USB does not read the boot pins again. The dark unit is opened cold and both buttons are read as before closing. The reading of BOOT needed a new text, see below |
| F331: hold BOOT for 5 s on a cold closed unit (disposition-5) | Taken over. Condition added after disposition-6, see below |
| F331: a recess of 0.45 mm clears every corner; the page gives two clearances (late8) | Both go to the task on the case model |
| F334: the reviewers disagree. Disposition-5: overload always means no contact. Late8: on small ranges overload is what a good board shows, and about 24 kohm means an open D6 | Late8 is right. The lead calculated it again (`evidence/lead/meter_c1.txt`): at 1 mA a good board needs more than 3 V, at 10 uA it reads 0.8 to 3.2 kohm. Late8's texts taken over, shorter |
| F332: "The limits are 70 C" can be read as leave to bake (late8) | Taken over: "Please do not bake U6 and U7". The question stays |
| Order page: step 3 still had the three single chat texts and one older sentence against them (late8) | Settled with the header: one message, step 3 points to it |
| X-ray confirmation has no time (disposition-5) | Point 1 of the message covers it; the report's table names it before production |
| F324: no written confirmation, no stop on the X-ray picture (disposition-5) | Taken over: both omitted |
| F330's row, the summary sentence and the doubt about a finger on BOOT (disposition-5) | Taken over |

## Disposition review 6 (the corrected texts) and how its points were settled

Report: [`disposition-6.md`](../findings/disposition-6.md). No hold. Its calculation of the meter readings agrees with late8 and the lead. The new words are the reviewer's own, so no further check follows.

| Point | Settled |
|---|---|
| M1: BOOT has no test pad and no via on the back, so "continuity at BOOT" cannot be read in the front shell. The bring-up page asks for the same | Taken over, checked by the lead in the netlist (/BOOT: R7, SW2, U4 only). New reading TP2 to TP4, 605 ohm released, 571 ohm pressed, in the bring-up row; the case row points to it |
| M2: in the first 5 s after the start, with the USB-A charger setting on, a long press restarts the unit; in the waiting state no portal opens | Taken over, checked by the lead in `main.cpp`. Earlier note of the lead was wrong |
| M3, M4: two sentences of the question to Norman; a dip of the USB supply that trips U16 is a second way to the same restart | Taken over, also in the bring-up row and as a stop: a warm closed unit that restarts without a reason |
| M5, M6: the stop still allowed drying up to 70 °C; "never above 70 C" contradicts the oven | Taken over |
| N1 (above 15 kohm instead of about 24), N2 (P4 without its second reading), N3 (which socket, for every closed run), N4, N5, N7, N8 | Taken over |
| N6: measure the plate at the keyhole first | Not taken: the plate is 1.5 mm in the model, the distance has 0.1 mm to spare on both sides, and the case has to slide on without force anyway |
