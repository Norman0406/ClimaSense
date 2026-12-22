# Revision 2.0: pre-order check of 19 December 2026

**Ready to prepare order** · 22 December 2026

Five PCBs, two of them assembled, for supervised prototypes. Ordering and paying stay with Norman.

**Decisions for Norman: 0 open before the order.** Three were asked and answered on 22 December ([heat](../decisions.md#rev-20-heat-from-supply-faults-on-22-december-2026), [C24](../decisions.md#rev-20-vcom-capacitor-back-to-1-µf-on-22-december-2026)):

1. **Hard short at the gas sensor's supply.** The small resistor R14 would heat with 1.4 to 2.3 W, on and off, as long as the unit has power. The board keeps the reference value ("Let's stick to the reference design").
2. **Partial short on 5 V or 3.3 V.** One spot can heat with up to about 12 W and nothing reports it. "Supervised until tested".
3. **Display capacitor C24** goes back to the maker's 1 µF.

**Still open before any unit runs unattended.** Waiting with the order would probably solve none of it. The full list, and what "supervised" means, is in the [bring-up page](rev-2.0-bring-up.md#before-unattended-use):

- the firmware that switches the gas sensor's supply off does not exist yet;
- the heat test in the closed case has no test sheet yet and may well fail. By desk estimates the case gets 45 to 100 °C and the spot on the board 150 to 300 °C above their surroundings. PETG softens near 80 °C, and charring at the spot is likely. If that spreads, keeps smoking or softens the case, **these boards stay supervised for good, and unattended use needs a new revision**;
- a short at the USB input, ahead of the input switch (U15), is limited only by the charger. Two possible answers, neither needs a new board. A resistance reading at the plug after the case is fitted shows that nothing has cracked, not that nothing will. Or a supply whose maker states a limit of at most 3 A at 5 V, plus the heat test at 15 W; few USB-C chargers state that, so in practice a 5 V USB-A charger of at least 2 A in the dedicated mode, which still allows a radar;
- units with a panel: the fuse tests, the firmware supply check, and a decision on a ribbon contact that opens and overdrives the display transistor (Q1).

**What stays uncertain**

- Nothing of Revision 2.0 has been built or measured. Every electrical margin below is calculated.
- Whether R14 burns through before it chars the board is unknown.
- Partial shorts cannot be seen by the firmware on this board, and no processor pin is free to add that by rework.
- The overdriven display transistor is plausible, not shown.
- Common 3 A USB-C chargers may not work with today's firmware: their Power Delivery messages can make the unit restart or refuse to start. Nothing is damaged; a fixed 5 V charger or a firmware change solves it.
- The humidity sensor (U5) may reset when the CO₂ sensor draws its pulses. That costs readings, not the part.
- C24 follows the panel maker's circuit, but the panel's own stored waveform is unread and the part is untried on this board.
- Some fallbacks (C24, C32, R3) mean replacing a very small part. That is a job for someone with hot air or a fine iron, not a home step. A few CL10A225KB8NNNC (2.2 µF, 50 V, 0603) in the drawer would cover C24.
- The factory's real oven profile and its way of soldering the USB socket's shell legs are only known once it answers or delivers.

Scope: five PCBs, two of them assembled, as supervised prototypes. Unattended use has its own [conditions](rev-2.0-bring-up.md#before-unattended-use).

0 design holds · 19 resolved · 13 to check at order · 20 prototype tests · 15 deferred

## Technical evidence

Full run, Balanced profile. It was led in three parts: gpt-6.3-astra (19 December, phases 0 to 4), Claude Fable 5.2 at medium effort (19 December, on Norman's instruction), Claude Opus 5.6 (22 December, "we can only use opus models"). From 22 December M1 is Claude Opus 5.6 and M2 Claude Opus 5.5. [Roles, efforts and deviations](rev-2.0-preorder-evidence-2026-12-19.md#review-quality).

- Local main checkout `D:/Projekte/Hardware/ClimaSense`, refs/heads/main. Start commit `8990b20b1f42006255fedb925de267bcac62ac5b`, reviewed candidate `50e761d298354ce2cb11dad841ca9596e3de9cae`. `firmware/` (tree `9bf9c345`) is identical in both. In `hardware/` only the value of C24 changed; copper, paste, mask, drills and placement are the same. Later commits change documents only; the order remarks are untouched.
- Run folder `D:/Projekte/Hardware/climasense-preorder-2026-12-19`. Evidence: [`rev-2.0-preorder-evidence-2026-12-19.md`](rev-2.0-preorder-evidence-2026-12-19.md). Previous report: [16 December](rev-2.0-preorder-check-2026-12-16.md), another design; nothing inherited from it.
- Freeze: 22 December 2026, commit `50e761d` with the three files below, recorded in [current status](current-status.md). The present commits after it change documents only: `git diff 50e761d -- hardware firmware` is empty.

Order files, in the run folder under `order/`:

| File | SHA-256 |
|---|---|
| `climasense-2.0-gerbers.zip` | `a431068d4a4024fc9e21d42be4d6d3265abbc120c464b08eab04ef87bdad1ac2` |
| `climasense-2.0-bom.csv` | `79b2c149ef14ec6eecf254e3d9356213e0cff9bcba92ae5ef916596ff394715a` |
| `climasense-2.0-cpl.csv` | `02ffc2b36b7e9c30f31d21c29b57b8c4bfcc143239330a883a79dff8bd1d82e5` |

Use these three, not the ZIP in `hardware/rev-2.0/fab/`: it holds the same board but has another hash. The set has 55 BOM lines and 111 placements.

The two remarks for the order form are in [`ordering.md`](ordering.md) at the candidate commit: PCB remark 2,310 characters, assembly remark 3,838.

## Reversed decisions

**C24, from 2.2 µF back to 1 µF** (`50e761d`), on Norman's word after the board had used 2.2 µF since 8 December. The old reason was a note in an early controller datasheet that the later one dropped; the panel maker's own circuit for this panel and every other 24-pin circuit found use 1 µF.

Three records were corrected against their sources, without changing what was decided: the cost of a tripped display fuse, the 1.05 margin ratio, and the sensor bus, which runs at 275 kHz with no automatic fallback to 100 kHz (`fc0c023`).

## Disposition by root cause

158 findings in 60 causes (K01 to K60, `findings/consolidated.md` in the run folder; 6 further findings are the planted test faults), plus seven causes from the closing reviews (X1 to X7). Each is counted once. "Verified" findings were checked by a reviewer who did not raise them. Each cause had at least one independent disposition review. No reviewer of the final design found a fault that would lose the batch, damage a board in its intended use or need another PCB.

### Check at order (13)

| ID | Prio | Scenario and impact | Evidence and confidence | Closure test |
|---|---|---|---|---|
| K01 | A | The four shell legs of the USB socket (J1) get no paste from our stencil. Dry legs can let a plug tear the socket off, on both boards | JLCPCB lists the part as SMT only. Rev 1 had the same part and lands and came back with soldered legs | The remark asks for hand soldering from the back and for confirmation. Look at all four slots before the first plug. Dry or doubtful: no plug. The board goes back to JLCPCB or to someone with rework tools, U6 at or below 200 °C; no home repair |
| K03 | B | Pressure sensor (U8): solder height and mask clearance | Lands match Bosch; height cannot be shown before assembly. [Accepted](../decisions.md#rev-20-pressure-sensor-assembly-on-17-december-2026) with an order check. Supply and ground pads are 0.20 mm apart without mask between them | Stencil and mask openings in the production file, X-ray; cold check P1 at TP3 finds a bridge |
| K05 | B | Microphone (U11): paste ring near the sound hole | Ring follows TDK; hole measured clear | As K03, then sound readings |
| K06 | B | Microphone is end of life, last shipments January 2027 | TDK's page says end of life, the dates come from secondary sources; stock 4,471 on 22 December | Stock on order day. Waiting makes this worse |
| K09 | B | Humidity and gas sensor (U5, U7): print and joint height | Accepted on 17 December for this risk | As K03 |
| K10 | B | Radar switches (U13, U14): paste under the pad covers 87 % | TI's own example; no maker limit broken | Stencil openings unchanged, X-ray if offered |
| K11 | B | Input switch (U15): a bridge between pads 5 and 6 bypasses it | Openings follow TI's drawing; the remark now names U15 | Production file, then cold check P3 |
| K30 | B | Rails, tabs and board flex can crack ceramic capacitors or leave stubs in the case | Tab positions and hole distances are in the remark, calculated from the board's copper | Production file, by the [list](ordering.md#revision-20) in the ordering page: rails on the long edges only (they may be wide, 70 mm is JLCPCB's minimum), no V-cut, no tab in any of the remark's 11 stretches, holes at most 0.40 mm inside the outline. Ask to move a tab at 96 to 103 mm of either edge |
| K31 | B | Vias under the radio module (U4) must be covered | 0.075 mm margin | Production file |
| K37 | C | USB protection and sensor regulator (U1, U3) turned by the factory | Zero rotation difference against JLCPCB's library; the remark says where pin 1 is | Placement preview |
| K41 | B | Parts short on order day | On 22 December: U15 48, SW1/SW2 205, U1 207, U6 215, J5 946. U1 and the buttons had shown 0 orderable on 19 December | All 55 lines orderable before payment. No substitutes |
| K43 | B | Packing that harms the gas and humidity sensors | Sensirion's handling notes; in the remark | On receipt |
| K60 | C | Life cycle not confirmed for every part | No end-of-life flag except U11 | With K41 |

### Test on prototype (20)

Each has its step, expected result and stop in the [bring-up page](rev-2.0-bring-up.md) or the [cold checks](rev-2.0-unpowered.md).

| ID | Prio | Scenario and impact | Evidence and confidence | Test and fallback |
|---|---|---|---|---|
| K07 | B | Microphone output levels miss the module's guaranteed input levels by 0.33 V a side | Data sheets; accepted 16 December, sound only | Sound at 16 and 48 kHz. Fallback: no sound data |
| K08 | B | Display ribbon: contact fit accepted 15 December; tail 0 to 0.2 mm short at the worst tolerance | Calculated from drawings | Dry fit, step 9. Fallback: reprint the bracket |
| K13 | B | Input switch (U15) latches off on an overcurrent; the unit stays dark until replugged | Estimated peak with a radar 1.2 to 1.6 A depending on the method, trip 1.80 A at least. If the display took 0.5 A at the same moment, the margin would be gone | One hour of simultaneous loads, step 10. Any latch: no unattended use |
| K14 | B | Reset supervisor (U16) close to the supply: 47 mV to release at the coldest corner, 63 mV from 0 to 85 °C | Calculated from TI's limits; two independent methods. On the other side the lowest trip point is only 0.5 to 5 mV above the module's 3.0 V minimum | TP2 at 3.27 V or more, unexplained restarts counted. Fallback: other feedback resistor (R3) |
| K15 | B | An open R3, a shorted R4 or a wrong value there puts too much voltage on the 3.3 V supply at first power | Needs an assembly fault; [one processor accepted](../decisions.md#rev-20-first-power-on-18-december-2026) | Cold checks F1 to F3, then supervised first power, one board at a time |
| K17 | B | Open board-identity resistor (R22): firmware uses the Rev 1 pin map | Levels verified in the firmware | Cold check S2 before first boot |
| K18 | B | Source detection (R26, R27): one low reading sheds the loads. A 3 A charger that speaks Power Delivery can cause one: the unit stays in programming mode or restarts | Calculated from the USB specifications: 488 to 746 mV on the sense line over the calculated corners, depending on how many voltages the charger offers, against the 630 mV limit; without Power Delivery 767 mV or more. Fails to the safe side | Cold check S1, ten cold starts on each intended charger (step 7). A start without a report is a fail. Fallback: fixed 5 V charger without Power Delivery; firmware change; C32 as 1 µF by rework |
| K22 | B | Sensor bus rise time 4 to 7 ns over its limit at the highest assumed capacitance | Calculated, two estimates disagree | Bus error count, step 8. Fallback: 100 kHz |
| K23 | B | Microphone clock coupling into the bus | Estimate only | Same step, microphone on and off |
| K26 | B | Radar supply start-up; module fitted the wrong way round | Pins, pitch and rows match Hi-Link's manual. The last reviewer had no manual to compare the modules' peak currents with the switches' lowest limits (241 mA at 5 V, 331 mA at 3.3 V) | Step 10: bare-board check, one radar on one board |
| K27 | B | Display boost and its fuse (F1). An opened ribbon contact could drive the boost switch (Q1) beyond its 30 V | Land matches Bourns; overvoltage plausible, not shown | T2 to T7. No unit with a panel unattended before them, the firmware supply check and Norman's decision on the overvoltage |
| K28 | B | Radio range in the case | Copper keep-out verified. Board material below the antenna, screws and panel within Espressif's 15 mm cost some range | Signal strength bare and in the case |
| K29 | B | Board heat biases humidity | Hand estimate | Compare with a reference |
| K39 | B | Gas sensor heater can run past Sensirion's 10 s, up to 19.5 s, if the firmware crashes while it heats | Read from source; harms that sensor only | Verified image before use. Firmware item below |
| K42 | B | Light reaches the pressure sensor through the grille; Bosch says it shall not | Ray count on the case model | A baffle before the first print is the better way; else shade test |
| K44 | B | Case fit; the case's tab is 0.15 mm from the BOOT button | Collision check passes | Ten power cycles in the closed case. Fallback: reprint |
| K47 | C | A failed display is not reported | Read from source | Before unattended use with a panel |
| K48 | B | Temperature inside the case unknown | No figure exists | Compare bare and housed |
| X4 | C | C24 is 1 µF as in the maker's circuit, not tried on this panel | Good Display's circuit for this panel (page 29); seven traced boards. Five of six published waveforms hold this pin near -1.4 V, the four-grey one drives it to about ±15 V, where the part keeps about 0.21 µF | First full and partial refreshes in step 9: ghosting, contrast, flicker. Fallback: 2.2 µF in the same land by rework |
| X5 | C | Supply of the humidity sensor (U5) can change faster than Sensirion's 20 V/ms (estimates: 16 to 24 under load steps, 24 to 29 at turn-on), which may reset it | Two estimates from typical data; readings lost, no damage named | Counters in the one-hour test, answer after each supply cycle. Fallback: firmware retry or more capacitance |

### Deferred (15)

| ID | Prio | Scenario | Reason | Reopen when |
|---|---|---|---|---|
| K19 | B | Hard short behind R14, 1.4 to 2.3 W | Norman's decision 1: board unchanged, no unattended use before the firmware cutoff. Cold check P7 finds an assembly short | Any cracked capacitor, warm spot or smell; any further order |
| X1 | B | Partial short on +5V or +3V3, up to 12.1 W at 5.5 V, not reported. Also a weak short behind R14, about 0.6 W each in R14 and the fault, which the firmware cutoff need not see | Norman's decision 2: supervised use only. The [heat test](rev-2.0-bring-up.md#before-unattended-use) belongs to unattended use, outside this order's scope. Its reviewed test sheet does not exist yet | Unattended use is wanted, a cracked capacitor, a warm spot or a smell. If the test fails: a new revision |
| X2 | B | Short ahead of the input switch (U15): one bend cracks both capacitors of a pair, or U15 shorts from input to ground. Only the charger limits it | Two parts must crack through; no mechanism known for U15. Tab exclusions and cold check P2. Not accepted by anyone: **needs its own answer before unattended use** | A tab near the pair, a P2 value off nominal, a dropped board |
| X3 | C | U15's over-voltage divider is below TI's advice for reversed input | A USB-C plug cannot reverse the supply | Cables or adapters of unknown wiring |
| K16 | C | Converter ground pin and C37 share one via | Works on paper; an open via fails the bare-board test | Restarts tied to supply noise, or the next copper change |
| K21 | C | Sensor regulator (U3) would exceed 300 mA if the humidity sensor's heater ran | The firmware has no heater command | A heater command is added |
| K25 | B | No clamp on the USB-C sense lines or supply | Indoor, fixed supply, not swapped live | Damage there, or another supply |
| K33 | C | Seven nets without a test pad | Each is reachable at a part | A step cannot be measured |
| K45 | C | Button travel reserve 0.04 mm; library title of a sister part | Lands match Alps | A button sticks |
| K46 | C | Light sensor flag read one byte too far | Firmware, light data only | Implausible light readings |
| K49 | C | Status light may be dim | Optional | Colour unreadable |
| K55 | C | Uneven copper at some small capacitors | Not enough to predict a lifted part | One found on receipt |
| X6 | C | A sagging supply gives endless restarts instead of the firmware's lockout, because the reset supervisor (U16) makes every dip look like a fresh start | Firmware; units are supervised at first | Repeated restarts on the intended charger |
| X7 | C | An update is only confirmed in the normal mode; one installed on a weak supply rolls back at the next restart | Firmware; fails to the old version | An update that does not stay |
| K56 | C | EMC tool score 20.5 of 100 | A heuristic; real items are under K23 to K25 | Certification planned |

### Closed (19)

| ID | Reason |
|---|---|
| K02 | J1's 0.20 mm rings: [decided 18 December](../decisions.md#rev-20-usb-socket-footprint-on-18-december-2026), above JLCPCB's 0.18 mm minimum |
| K04, K40 | Oven profile and moisture handling: [accepted 13 December](../decisions.md) without waiting for JLCPCB's answer; two closing reviewers would have waited. The remark gives the oven limits but says nothing on drying, and the acceptance names only the SCD41 (U6). For U7 and the new light sensor (U12) the order steps ask about drying. Reopen on a different profile or part |
| K12 | U15 copper: current bounded by the switch, at most 0.22 W |
| K20 | CO₂ sensor supply meets Sensirion's figure |
| K24 | USB pair: under 30 mm at full speed |
| K32 | The fuse is named in the remark (`c3ebd99`) |
| K34, K35, K38, K50 to K54, K57 to K59 | Observations or record quality; no fault shown ([reasons](rev-2.0-preorder-evidence-2026-12-19.md#closed-observations)) |
| K36 | Low feedback divider: chosen to drain leakage, 3.236 to 3.378 V over tolerance |

## Fixes

Rounds 1 to 3 changed documents only. Round 4 was a fourth round by Norman's exception and changed one part value. No pictures: the copper is the same.

| Round | Finding | Fix | Commit |
|---|---|---|---|
| before | F1 missing in the remark, one wrong word for U7 | Remark | `c3ebd99`, `c987f0c` |
| 1 | K30, K37, K11, K43; pad count; latched switch not described | Remark, viewer list, bring-up | `7bea6de`, `6384e16`, `3127ca0`, `a5724cb` |
| 2 | Faults of round 1 found by the red team; J1 by hand; tooling holes in the rails | Remark, bring-up, record sheet | `7cb2224`, `b90c3b6`, `fc0c023` |
| 3 | J1 wording read as a ban on stencil openings; load test order; Rev 2.0 page behind the board | Remark, bring-up, case page, decisions | `f6b8d93`, `7eec2de`, `eaf1256`, `e211819`, `b5b5cef` |
| after 3 | Conditions for unattended use missing in the bring-up; heat figures too low | Pages only; order text untouched | `eb110c2`, `a2ed6e1` |
| 4 | C24 differs from every reference circuit | 2.2 µF (C913904) to 1 µF (C15849), same land | `50e761d` |
| after 4 | Heat test, USB input and display overvoltage not named as conditions; one tab stretch of eleven listed | Pages only; order text untouched | `14813ad`, `e957252` |

Round 4, before and after: 142 parts and 69 nets both times; 0 differences, 0 unrouted, ERC 0 both times; all 11 films equal by geometry, copper fill difference 0; placement file byte-identical; BOM lines 56 to 55, placements 111 both times. A closing run from a fresh archive of `50e761d` gave the same files and passed every step once the saved JLCPCB records, which are not in git, had been added.

## Checklist status, footprints, power, straps and parts

On the evidence page: [checklist](rev-2.0-preorder-evidence-2026-12-19.md#checklist-status), [footprints](rev-2.0-preorder-evidence-2026-12-19.md#footprints-one-row-per-part-type), [power budget](rev-2.0-preorder-evidence-2026-12-19.md#power-budget-and-current-paths), [strapping pins](rev-2.0-preorder-evidence-2026-12-19.md#strapping-pins-and-power-up-states), [bill of materials](rev-2.0-preorder-evidence-2026-12-19.md#bill-of-materials), [independent analyses](rev-2.0-preorder-evidence-2026-12-19.md#independent-analyses-kicad-happy) and [review quality](rev-2.0-preorder-evidence-2026-12-19.md#review-quality).

All 67 checklist items have evidence or a disposition: 14 verified, 52 with a finding above, 1 not applicable, no gap left. The four manufacturing checks of the review policy are covered by K01, K03, K04, K10, K30, K38, K40 and K43.

## Gaps

- **No Rev 2.0 measurement of any kind.** Start-up surge, real load peaks, bus edges, case temperature and radio range are open until the prototypes run. No oscilloscope is available, so short transients stay a calculation.
- **No signed firmware image was reviewed**, only its source. The image must be verified before the first boot.
- **Unread documents:** the claim extraction did not cover the 16 December evidence page, the review-fix pages of 14 and 17 December, most of `docs/research/`, `gen_schematic.py`, most of `gen_pcb.py` and the firmware sources. The board and the firmware were reviewed directly.
- **Display connection:** the last circuit reviewer had no panel or socket drawing and could not check it. Three others had, and it matches. The dry fit without power (step 9) is the last check.
- **Supplier facts** (profile, stencil, stock, handling fee) can only be settled with the order open.

### Firmware work

None of it holds the order. Each needs its own task. Only 1, and 2 with a panel, block unattended use as such; 4 decides which chargers work.

1. Switch the sensor supply off when the gas sensor stops answering, and leave it off until someone looks, also across restarts and when the whole bus is dead. It needs a test command so that it can be checked on each unit. It must tolerate the short pauses in which the sensor normally does not answer. **Every unit.**
2. Check the display's supply before and during a refresh, and report a failure. **Units with a panel.**
3. End gas sensor heating within 10 s even when the firmware crashes.
4. Three readings instead of one before the source detection sheds loads, and a new try instead of waiting for a reset when the first reading was unclear. **Needed for most USB-C chargers.**
5. Repeated restarts on a sagging supply (X6); confirming an update outside the normal mode (X7).
6. Light sensor flag length; display fault in the status; two outdated lines in `firmware/README.md` (481 and 488); a reader for the radar modules, which does not exist; MQTT without encryption.

Case: print in ABS or polycarbonate rather than PETG (heat, and gases near the gas sensor), a light baffle over U8 before the first print, a check that the real cable's plug seats (0.03 mm of room is calculated for a thick one), and the stale support point at (40.0, 19.6) in `gen_case.py`.

## For Norman at the order

The steps are in [`ordering.md`](ordering.md). Nothing has been uploaded, asked or reserved.

| When | Check | Loss it prevents | Stop if |
|---|---|---|---|
| Before payment | The three files have the SHA-256 above | A different board | Any differs |
| Before payment | 5 PCBs, 2 assembled, Standard, top side, 0.10 mm stencil, ENIG, 1.6 mm; confirm production file and placement both on | Losing the later stops | An option is missing |
| Before payment | All 55 lines orderable, no substitute: U15, SW1/SW2, U1, U6, J5 and U4 first. U6 is Sensirion 3.000.960 | Boards without a part, or with the older CO₂ sensor | A line is short, replaced or on pre-order without a date |
| Before payment | Both saved remarks equal the page, compared as a whole. The assembly remark has one typographic apostrophe ("drawing’s") that a form may change | Lost instructions for J1, U1, U3 | Text is cut or changed |
| Before payment | Hand soldering of J1's shell legs is confirmed and in the price | A socket that tears off | JLCPCB refuses without another method |
| Before payment | X-ray of U6, U7, U8 and U11 confirmed. Ask in the chat whether U6, U7 or U12 will be dried and how hot; "Bake Components" stays at No | Hidden joints and damaged sensors that cannot be reworked | X-ray refused (Norman decides); above 70 °C for U6 or U7, 110 °C for U12 |
| Before production | Production file: rails on the long edges, mouse bites and no V-cut, all 11 no-tab stretches and the hole limits of K30, stencil openings unchanged | Cracked capacitors, shorted sensors | Any point differs |
| Before assembly | Placement preview: pin 1 of U1 and U3, then the list in `ordering.md`; J6 empty | Two boards with turned parts | Any part is turned or shifted |
| On receipt, unpowered | J1's four slots, X-ray pictures, bags; then the [cold checks](rev-2.0-unpowered.md) on both boards | First power into a fault | As written there |

The three independent closing challenges (fifth disposition review, second prosecutor, final page check) found nothing that waiting with the order would prevent.
