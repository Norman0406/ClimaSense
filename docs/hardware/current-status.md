# ClimaSense hardware status

**Rev 2.0 · Checked and ready to prepare the order · Not ordered**

**26 December, night - Pre-order check finished: ready to prepare the order.** For five PCBs, two assembled, as supervised prototypes.
[Report](rev-2.0-preorder-check-2026-12-25b.md) · [evidence](rev-2.0-preorder-evidence-2026-12-25b.md) · [order steps](ordering.md#revision-20) · [table for the order](rev-2.0-preorder-check-2026-12-25b.md#for-norman-at-the-order)

- **Frozen set:** commit `6eee0c509c468ae471bff742d7fd545022b02847`, files in `preorder/2026-12-25b/order/` of this repository. `remarks.txt` holds both remarks and the message for the chat; no PDF:

  | File | SHA-256 |
  |---|---|
  | `climasense-2.0-gerbers.zip` | `bf54aaa613d2bc933b8654402b09ebb10a8636337318f41bf71bab01dbf701a5` |
  | `climasense-2.0-bom.csv` | `9f706202171c5bdefa7b278bb9358076c4c65e88a27e655deb5bc3d66108a4f7` |
  | `climasense-2.0-cpl.csv` | `07e3fab212d174983737c3b9b31ca0617f9b61046955b1d3a48b8a5201401022` |
  | `remarks.txt` | `5b3fe8ad91a3cb48a7c0855a6499527587eea27651918a63c9a3dd8ffb41290e` |

- **Not included:** ordering, payment, power on any board, unattended use.
- **On order day:** stock first. On 25 December 186 of the CO₂ sensor (U6) and 192 of the push buttons (SW1, SW2) were left. After ordering, send the message and approve nothing before JLCPCB's clear answer to every point.
- **Before the first charger test:** the new firmware, which judges a charger by three readings in a row. It is on `main` since 26 December and passed the automatic build and its 734 unit tests. It has never run on a board, and there is no release of it yet.
- **Before the first print of the case:** the [list in the case page](rev-2.0-case.md).
- **Before unattended use:** the [list in the bring-up page](rev-2.0-bring-up.md#before-unattended-use). The heat test may well fail; then unattended use needs a new revision.

**25 December, evening - Last corrections of the pre-order check.** Small changes on the board, the order without a PDF, and the pages for bring-up and cold checks brought in line.
Decisions: [layout](../decisions.md#rev-20-small-layout-corrections-on-25-december-2026) · [reset resistor](../decisions.md#rev-20-larger-reset-resistor-r53-on-25-december-2026) ·
[order remarks](../decisions.md#rev-20-order-remarks-without-a-pdf-on-25-december-2026) · [chargers](../decisions.md#rev-20-no-fixed-charger-on-25-december-2026) ·
[picture](../images/rev-2.0/preorder-2026-12-25b/last-corrections.png)

- **Changed on the board:** one resistor in the reset line (R53, 750 Ω instead of 330), the solder lands of one small capacitor (C50), four ground holes that now stand beside the two buttons, round
  corners in the milled slots. 58 part types, 117 parts, 271 vias. No part moved. The project's own checks pass, also for a board routed from scratch.
- **Changed for the order:** both remarks say everything in JLCPCB's own fields. No PDF.
- **Open:** the case program has not run with the changed outline; the case's fins keep clear of the round corners by calculation.

**25 December, before that - The test pad `USB` stands away from the USB socket.** Norman's decision during the running pre-order check: a probe that slips at the old
place could short the charger's 5 V to a leg of the socket. [Decision](../decisions.md#rev-20-usb-test-pad-away-from-the-sockets-legs-on-25-december-2026) ·
[picture](../images/rev-2.0/tp1-move.png)

- **Changed:** the place of one test pad (TP1) on the back, its name and 0.4 mm of track. Parts, vias, parts list and placement file are as before.
  The project's own checks pass, also for a board routed from scratch.
- **Open:** the case program has not run with the new place. By calculation its nearest support post stays 5 mm clear.

**25 December, earlier - Shorter ground path for the USB input capacitors.** Norman's decision during the running pre-order check: one more ground via
beside C42 and C46, and one back track 0.8 mm higher. [Decision](../decisions.md#rev-20-ground-return-of-the-input-capacitors-on-25-december-2026) ·
[picture](../images/rev-2.0/input-ground-return.png)

- **Changed:** copper only, and the place of the name `USB` on the back. 272 vias instead of 271. Parts, pads, parts list and placement file are as before.
  The project's own checks pass, also for a board routed from scratch.

**25 December, earlier - The 3.3 V supply is now 3.35 V.** Norman's decision during the running pre-order check: two resistors (R3, R4) are
383 and 120 Ω instead of 470 and 150 Ω, so that the reset chip (U16) stands further from the supply it watches.
[Decision](../decisions.md#rev-20-main-33-v-rail-raised-to-335-v-on-25-december-2026) · [numbers](../research/rev-2.0-recovery.md#higher-33-v-rail--25-december-2026)

- **Changed:** the two parts and their four solder lands (0.05 mm shorter). Every other part, all tracks and vias and the placement file are as before.
  The project's own checks pass.
- **Bring-up:** the back pad `3V3` (TP2) now reads 3.30 to 3.41 V.

**25 December, earlier - Five more test pads and clearer names on the back.** Norman's decision: the bring-up is done with the board face
down, without wires on the front. [Decision](../decisions.md#rev-20-test-pads-for-bring-up-from-the-back-on-25-december-2026) ·
[picture](../images/rev-2.0/board-bottom.png) · [all pads](rev-2.0.md#test-pads)

- **Changed:** 37 test pads instead of 32, six new names, one via and 2.2 mm of track. No part moved; the parts list and the placement file are as before.
  The project's own checks pass.
- **Open:** the case program has not run with the notch and the new pad table.

**25 December, earlier - The board is cut away under the antenna.** Norman's decision: a notch of 6.3 × 20 mm at the end with the
processor module, as Espressif recommends. [Decision](../decisions.md#rev-20-board-cut-away-under-the-antenna-on-25-december-2026) ·
[picture](../images/rev-2.0/antenna-notch.png)

- The pre-order check that ran on 25 December was stopped for this change.
- **Changed:** the outline, and the board's name, now on the back of the sensor island. Every part, track, via, pour, the parts list and the
  placement file are as before. The project's own checks pass, also for a board routed from scratch.
- **Open for the first board:** the Wi-Fi signal in the case at its place, as before.

**25 December, earlier still - The processor can read and cut the board's current.** Norman decided this for unattended use, after the
pre-order check of 24 December had finished. [Decision](../decisions.md#rev-20-input-current-reading-and-cut-off-on-25-december-2026) ·
[picture](../images/rev-2.0/input-sense.png) · [facts](rev-2.0-system.md#input-current-reading-and-cut-off--25-december-2026)

- The independent review of this change found no fault.
- **Changed:** the resistor R22 now stands at the input switch (U15), two capacitors are new (C49, C50), R42 and C43 moved, one new
  track. 57 part types, 117 parts. The project's own checks pass.
- **Open for the first board:** whether U15 stays off after such a cut-off ([test](rev-2.0-bring-up.md#input-current-and-cut-off)).
  It can be tested by wire without new firmware. The firmware for reading and cut-off is on `main` since 26 December, built but never run on a board.

**25 December - Pre-order check of the board before this change.** For commit `5cc073e` only: five PCBs, two assembled, as
supervised prototypes. [Report](rev-2.0-preorder-check-2026-12-24.md) ·
[evidence](rev-2.0-preorder-evidence-2026-12-24.md) ·
[order steps](ordering.md#revision-20)

- **Its frozen set is replaced: do not order from it.** Commit `5cc073ee5f694cf27195cc1f164b2fde08414c78`, files in
  `preorder/2026-12-24/order/` of this repository, with both remarks as text files:

  | File | SHA-256 |
  |---|---|
  | `climasense-2.0-gerbers.zip` | `d6970437f93cfc039c0336feb242804086c7da5ee3bd46e647f39e80914833bd` |
  | `climasense-2.0-bom.csv` | `373ac6c1fd517dd4af8b2f76e47940c161dde623cd3d6e53d45b9b4ed0353d69` |
  | `climasense-2.0-cpl.csv` | `492ce8cb245ba2e84cc25066220be1b61bf4aade456ce5811cfad6c35b179ba6` |
  | `climasense-2.0-order-notes.pdf` | `77831aed872e366028506aeda9b1f6c737ac9e427ffc9f93b375bf26c81a51e4` |

- **Not included:** ordering, payment, power on any board, unattended use.
- **New since 23 December:** the board changes of 24 December are now checked. The two order remarks were far too
  long for JLCPCB's form; they are short now, and a two-page PDF carried the instructions
  ([decision](../decisions.md#rev-20-order-remarks-shortened-instructions-in-a-pdf-on-25-december-2026), dropped the same evening).
- **Warm restart accepted:** on 25 December Norman [accepted](../decisions.md#rev-20-warm-restart-accepted-for-the-supervised-tests-on-25-december-2026) the small
  risk of a warm restart for the supervised tests. No special socket. After an hour of its first closed run each unit's chip may be at most
  15 °C above the room, and cold check P4b looks for a leaky D6. Unattended use stays a later question.
- **Before the boards arrive:** the [corrections to the instructions](rev-2.0-preorder-check-2026-12-24.md#corrections-to-the-instructions)
  are in the pages since the evening of 25 December.
- **On order day:** the [table for the order](rev-2.0-preorder-check-2026-12-24.md#for-norman-at-the-order). Look at U6, SW1,
  SW2 and U5 first: on 24 December advance orders of others claimed all of JLCPCB's stock.
- **Before unattended use:** the [list in the bring-up page](rev-2.0-bring-up.md#before-unattended-use). The heat test may
  well fail; then unattended use needs a new revision.
- **Firmware next** (on `main` since 26 December, built but never run on a board), each its own task, in the [order the report gives](rev-2.0-preorder-check-2026-12-24.md#firmware-work): source
  detection by three readings before the first charger test, weakest drive on the sensor bus before the first flash.
- The case program could not run. The case was checked against the board by the reviewers instead.

**24 December, evening - Optional improvements on the board.** Norman asked for everything simple, cheap or cosmetic from
the check's list, board only. [Report](rev-2.0-review-fix-2026-12-24.md) ·
[decisions](../decisions.md#rev-20-board-changes-after-the-pre-order-check-on-24-december-2026). D6 leaks less when warm, U1 has a new
number, four input capacitors are of TDK's crack-resistant type as far as search results show, three small resistors, one capacitor
and two test pads were added, and 15 parts moved. R54, a resistor against D6's leakage, was built and taken out again the same evening
([decision](../decisions.md#rev-20-load-r54-built-and-taken-out-again-on-24-december-2026)). This is the board of the set of 24 December.

**24 December, morning - Earlier frozen set, superseded: do not order from it.** Commit
`366d497f97480d55f29e5cefa8420926b5e57ec7`, files in `preorder/2026-12-23/order/`, hashes in the
[report of that check](rev-2.0-preorder-check-2026-12-23.md#technical-evidence)
([evidence](rev-2.0-preorder-evidence-2026-12-23.md)). It names a U1 (C1855726) that JLCPCB can hardly supply and the diode with
the larger leakage.

Everything below is history. Its holds and open points were settled or carried
over by this report.

**23 December - Stencil openings at the USB socket.** J1's four shell legs now
get solder from our own paste layer; the hand-soldering step is dropped
([decision](../decisions.md#rev-20-usb-socket-stencil-openings-on-23-december-2026),
[results](rev-2.0-system.md#blind-land-recheck--23-december-2026)). Copper, holes,
mask, silkscreen and placement did not change. These are the files frozen on 23 December, since replaced.

**22 December - Earlier frozen set, superseded: do not order from it.** Commit
`50e761d298354ce2cb11dad841ca9596e3de9cae`, files in
`D:/Projekte/Hardware/climasense-preorder-2026-12-19/order/`, hashes in the
[report of that check](rev-2.0-preorder-check-2026-12-19.md#technical-evidence)
([evidence](rev-2.0-preorder-evidence-2026-12-19.md)).

**19 December, later - Pre-order check stopped; fuse kept.** The full Balanced check on `8990b20` stopped twice without a verdict: the first lead on its provider's usage limit in phase 4, the resumed one on Norman's word ("Stop it now") after phase 7 and the closing reproduction, with the red team, both whole-board loss reviews and the report open. Its run folder `../climasense-preorder-2026-12-19` holds the locked reports and 164 consolidated findings; none of priority A was confirmed as a design fault. Two order-remark findings were fixed afterwards (`c3ebd99`, `c987f0c`), so a later check is a delta on a new candidate. Norman kept the 0.1 A fuse after a margin calculation, its review, a comparison of alternatives and a multimeter reading on his own display board ([register](rev-2.0-system.md#display-fuse--19-december)).

**19 December - Display fuse; the hold queue has no design hold left.**
Norman decided that units with a panel must be able to run unattended and that
a failed display is acceptable if it brings no risk of fire
([decision](../decisions.md#rev-20-display-fuse-on-19-december-2026)). The
booster is now fed through a self-resetting fuse (F1, Bourns MF-FSMF010X-2,
C210355) with a rear pad behind it (TP31, where TP2 stood); TP2 moved 11 mm
right onto the feed before it.
ERC and the netlist comparison pass (142 parts, 69 nets), the routed board has
0 differences and 0 unrouted, the order files read back with 56 BOM lines (55
since C24 went back to 1 µF on 22 December) and 111 placements, the case check passes. Against the board before, only the fused
feed and two ground vias differ. A blind layout review, a red team and an
independent disposition review found no priority-A fault; the 0.1 A part is the
disposition's choice over the 0.2 A part first shown
([report](rev-2.0-review-fix-2026-12-18-loop.md#display-fuse-f1)). Next: the
full pre-order check of this candidate. Before any unit with a panel runs
unattended: the [fuse tests](rev-2.0-bring-up.md#display-fuse-tests) and a
firmware supply check that does not exist yet. Not covered by the fuse: faults
below its trip current, a hard short of C25, and the panel's logic contacts.
No board exists, nothing was measured. No freeze, power or order clearance.

**18 December, evening - Engineering loop at `41c6272`, now `bdab92d`.**
One item remained before the full pre-order check (decided on 19 December, above): Norman's decision whether his
acceptance of the display fault also covers a ribbon contact lost during a
refresh, and whether units with a panel may run unattended
([report](rev-2.0-review-fix-2026-12-18-loop.md#display-fuse-f1)).
A calibrated blind review of circuit, layout and assembly found all three
planted faults and no real priority-A fault. One board correction followed: the
solder mask at the input protection switch (U15) opens 0.025 mm beyond each land
instead of 0.05 mm, so its fifteen mask webs are 0.15 mm instead of JLCPCB's
0.10 mm minimum. Tracks, vias, lands, paste, holes, BOM and placement file are
unchanged; a blind footprint review and a red team found no physical fault.
[Bring-up step 3](rev-2.0-bring-up.md#board-1-step-by-step) now defines what
clears a prototype for first power, so the prototype tests are reachable; it
clears no board. All other queue items are closed, order checks, deferrals or
prototype tests. The board test of the gas heater cutoff still needs a named
firmware test command. No board exists, nothing was measured. No freeze, power
or order clearance.

**18 December - Display circuit back on the maker's reference.**
Norman decided to [follow Good Display's reference circuit](../decisions.md#rev-20-display-circuit-by-the-makers-reference-on-18-december-2026)
and accepted the residual risk of a shorted boost transistor (Q1) for the two
prototypes. The feed switch (Q2, R48, R49, C48), three-wire SPI and the
supervised-refresh firmware are removed. The booster feed is direct, the panel
uses four-wire SPI on its earlier pins and ordinary builds drive the display
again. The entries below about the switch and the qualification firmware are
history. [Evidence](rev-2.0-system.md#display-circuit-by-the-makers-reference-on-18-december-2026).

Full route from scratch. ERC and the netlist comparison passed (140 parts,
68 nets). Routed DRC shows only library configuration warnings, zero schematic
differences and zero open connections. Layout audit, case collision check and
fabrication readback passed with 273 vias and 110 placements. All display nets
match the board before the switch (`6bf1caf`). The router drew the gas sensor
supply (+3V3_SENS, SGP_VDD) differently on the island. 610 host tests and the
ESP-IDF 6.1.1 build passed in CI on `8650fc9`. Two blind reviews (circuit,
firmware interface) and an independent change comparison found no material
issue: [keep the change](rev-2.0-system.md#independent-review-of-the-display-change-on-8650fc9).
Its one firmware finding is closed: a refresh the controller does not confirm
(BUSY) now gives up the display only. The log names the failed step, the status
LED flashes red twice every 3 s, and sensors, radio and updates carry on, at
start-up too. The load shedding behind the old behaviour is removed. 607 host
tests and a local ESP-IDF 6.1.1 build passed. Not run on a board. No physical measurement. SHORT is an accepted risk. The rest of PANEL and every
other hold keep their dispositions until the next review. No freeze, power or
order clearance.

**18 December - Display qualification firmware (superseded above).** Ordinary builds leave
the Rev 2 booster off. A [separate bench build](../../firmware/README.md#display)
allows one locally confirmed full refresh after power admission. The
[cutoff](rev-2.0-system.md#firmware-exposure-limit-on-d7e3fee) limits
exposure while the timer, clock and GPIO route remain active. Independent
review verified the linked panic and restart release commands, fresh button
gesture and positive image check. Both builds and 619 host tests passed.
No physical
measurements, reset guarantee or proof of thermal safety. Keep SHORT and
PANEL open. No authorization to fit a panel, apply power or order.

**18 December - Converter ground return and inspection corrections.**
Applied [LAY-B1](rev-2.0-review-fix-2026-12-18-resolve.md#proposed-correction-lay-b1)
to the board from `d4ce432`. The input capacitor (C1) now shares the main
converter's (U2) rear ground pour through a new via at (39.5, 17.8) mm.
Only two 0.30 mm track segments and one via were added. All 152 footprint
positions and rotations and all existing tracks and vias match the baseline.
[Assembly instructions](ordering.md) exclude wave and dip soldering.
[Cold check P4](rev-2.0-unpowered.md) now covers both probe polarities.

Routed DRC found only 135 library configuration warnings, zero schematic
differences and zero open connections. Layout audit and fabrication readback
passed with 277 vias, 114 placements and 394 paste openings. The blind
layout review and independent change check passed. The [verified return](rev-2.0-system.md#combined-main-supply-on-18-december-2026--6fd5ca9)
measures about 7 mm in plane plus two layer changes. LAY-B1 is closed.
The display fault hold and
first-power restrictions remain in force. No freeze or order clearance.

**18 December · Hold dispositions, at `ed07cd8`.**
A calibrated blind review and an independent disposition review
[moved the manufacture-stage holds](rev-2.0-review-fix-2026-12-18-resolve.md)
to order checks, prototype tests, one deferral and two closures. Two items
remain before the order. A new finding needs one ground via at the main
converter (U2): its input capacitor (C1) returns over 54 mm of ground. The
correction is prepared and checked but not applied. The display booster fault
(SHORT, PANEL) stays a design hold and needs Norman's decision before the
order. First-power clearance is still undefined, so no prototype test is
reachable yet. The engineering queue is not yet updated with these results.

**18 December · First power and hold queue, at `a828f60`.**
Norman [accepted](../decisions.md#rev-20-first-power-on-18-december-2026) that a
hidden joint defect at the converter's feedback (U2) could cost one prototype's
processor at first power. Supplier records, both serials' cold checks and a
supervised first power remain. Other first-power faults are not accepted.
Norman saw all four USB socket (J1) shell legs soldered on Rev 1, which has the
[same shell lands and no shell paste](ordering.md#usb-socket-assembly). Seating
at the tighter peg holes and the supplier's method stay an order check.

Of the 15 manufacture groups, eight are reopened for independent review on the
current board: FIRST and FAULT, ANCHOR, LANDS, PRESS, the display group, ATTACH,
SURGE and LAYOUT. Seven remain blocked at manufacture: LOAD and BUCK, the
recovery group, RAD, RAMP, SENS, GAS and MICTIME. A single-reviewer disposition
review recommends prototype tests for those seven and a firmware limit on the
display fault time. That recommendation has no independent review and clears
nothing. Still Hold design. No freeze, order or power clearance.
No owner decision pending.

**18 December · [Sensor bus](rev-2.0-system.md#shared-sensor-bus).**
Rev 2 uses 2.2 kΩ C25879 at R12 and R13 with a 275 kHz firmware request
for scans, retries and transfers. Keep R22 at 4.7 kΩ. Rev 1 stays at
100 kHz. Loaded timing and power-loss injection remain unmeasured.
No order or first-power clearance.

**18 December · [USB input capacitors](rev-2.0-system.md#usb-input-capacitors-on-the-current-board).**
C42 and C46 beside the USB socket now use 4.7 µF C98192, the same part as
C45 and C47. The layout is unchanged. The interrupted-charge check passes.
Short-cable, switch-pin and inrush sensitivities remain open. Keep both
prototypes on hold and unpowered. No physical measurements or freeze.

**18 December · [Display supply isolation](rev-2.0-system.md#display-booster-switch).**
Q2 now switches only the booster. Use three-wire firmware and the updated
[unpowered checks](rev-2.0-unpowered.md). Earlier first-power studies use
the old TP2 and a direct booster feed. A hung refresh can still sustain a
fault. Neither this change nor the desk checks authorize power or purchase.
No pre-switch build may be used on these assemblies.

**Next build · [Two assembled prototypes](../decisions.md#rev-20-prototype-quantity-on-17-december-2026)**
out of five PCBs. Leave three bare. Earlier five-unit reviews and acceptances
describe their original scope. Apply the same conditions to both prototypes.

**18 December · [USB socket footprint decision](../decisions.md#rev-20-usb-socket-footprint-on-18-december-2026)**

Retain the current USB-C socket (J1). Close only the drawing difference in LANDS.
Nominal fit checks passed. [Confirm seating, four soldered anchors and single-pass convection](ordering.md#usb-socket-assembly) together before any financial commitment. Supplier confirmation remains open.
Keep both prototypes on hold and unpowered. The pressure sensor [mask decision](../decisions.md#rev-20-pressure-sensor-mask-on-18-december-2026)
closes the drawing difference. [Lateral clearance](ordering.md#pressure-sensor-clearance)
and shared electrical limits remain open. The [earlier review](rev-2.0-review-fix-2026-12-18.md)
reported 15 blocked groups. No new full review or fabrication change.

**17 December · [Two-prototype fabrication reassessment](rev-2.0-review-fix-2026-12-17-fab.md)**

Hold manufacture. The board matches the production files. Resolve the USB
socket drawing and solder process, pressure sensor mask and shared electrical
limits before committing the batch. Obtain the panel drive and shutdown
envelope for the same supply review. The CO₂ vent is a prepayment process
check. Stop without evidence of both solder and flux clearance.

The 15 blocked groups prevent the full Balanced gate. Keep **both units
unpowered** pending independent first-energy clearance and serial checks.
Commissioning, radar fitting and software release remain separate. No
hardware or firmware changed in this reassessment. No owner decision pending.

**Earlier 17 December · [Engineering continuation](rev-2.0-review-fix-2026-12-17-loop.md)**

Obtain the display controller's drive and shutdown limits first, including
an intermittent sense contact at J5.3 during cold or repeated updates.
A shorted switch can still draw power [with the panel removed](../images/rev-2.0/preorder-2026-12-16/fault-paths.svg).
Of the original 35 holds, 28 remain. HOST, ID and OTA restrict commissioning
and ROUTE belongs to the eventual full gate. No owner decision is pending.

The PCB and case are unchanged. Firmware now restricts repeated recovery
after a retained withdrawal and parks the switched pins on Rev 2 software
restart. Host and unsigned build checks do not establish safe voltages,
discharge, heater cutoff or pre-boot behavior. Keep **both assemblies
unpowered** until separate clearance. Require [supplier evidence](ordering.md#cold-inspection-records),
[unpowered screening](rev-2.0-unpowered.md) and independent first-energy
limits. The microphone seal is a [process check](ordering.md#microphone-port-and-seal).
Check radar fit unpowered on a bare board before soldering. Screen the new
joints before reconnecting either board. No purchase, power, installation
or release is authorized.

**Earlier 17 December · [First assessment of all 35 holds](rev-2.0-review-fix-2026-12-17.md)**

The earlier assessment at `0fa6936` held 30 IDs. Use the updated procedures
and counts above. All unaffected requirements remain in force.

**Gas sensor (U7), 17 December.** [Accepted for five prototypes](../decisions.md#rev-20-gas-sensor-assembly-on-17-december-2026).
Carry U7PRINT and U7's part of HEIGHT as [one pre-order check](ordering.md#gas-sensor-pre-order-check).
The finished gap is unverified.

**Humidity sensor (U5), 17 December.** [Height uncertainty accepted for five prototypes](../decisions.md#rev-20-humidity-sensor-assembly-on-17-december-2026).
Carry U5's part of HEIGHT as a [pre-order check](ordering.md#humidity-sensor-pre-order-check).
The finished gap remains unverified.

**Pressure sensor (U8), after 290c90d.** [Assembly margins](rev-2.0-system.md#pressure-sensor-assembly-margin)
use a 2.30 mm mask opening and ten 0.15 mm exits. All paste openings
are unchanged. Area ratio 0.78 on 0.10 mm foil. The pin 1 triangle is
centred on pin 1. ERC, routed DRC, board comparison, copper and silk audit
and fabrication readback passed with library configuration warnings.
[Height uncertainty accepted for five prototypes](../decisions.md#rev-20-pressure-sensor-assembly-on-17-december-2026).
Keep the [pre-order check](ordering.md#pressure-sensor-clearance). PRESS remains
open for lateral tolerances and the Bosch Fig. 32 departure. Gas sensor unchanged.

**Humidity diagnostics.** [Firmware diagnostics](../../firmware/README.md) now track recurring SHT45 failures and gas readings without compensation. The unsigned ESP-IDF 6.1.1 build and all 605 host tests passed. Independent review caught a mismatch between recent and lifetime failure counts during a measurement. Both now update under one lock. The [regression test](../../firmware/test/host/test_telemetry.cpp#L361) passed and the reviewer found no further material issue. Physical behavior remains unverified. [Humidity reset assessment](rev-2.0-system.md#humidity-reset-and-recovery--dbe25b8) remains open. No electrical limit is cleared by telemetry.

**Gas firmware follow-up.** [Initial learning and heater cutoff](rev-2.0-system.md#gas-firmware-follow-up--after-8a7bc06)
changed after the full review. The [raw-word correction](rev-2.0-system.md#gas-index-correction-and-watchdog-assessment--after-8a7bc06) passed the unsigned build and 586 host tests. The [microphone delay](rev-2.0-system.md#microphone-delay-and-crash-recovery--after-8a7bc06) passed the unsigned build and 587 host tests. The [recovery changes](../firmware/architecture.md) passed the unsigned build and 591 host tests. Independent review identified a late first measurement. With 540 ms of initial delay, the prior schedule could reach 9.51 s before reading the response. The revised nine-second wake passed the unsigned build and 593 host tests. Independent review and host replay found that a late tick could still bring the next reading forward to 60 ms after the first. The second-command fix passed the unsigned build and 596 host tests. Replay showed later readings could still bunch up after a stall. The recurring schedule passed the unsigned build and 599 host tests. Independent review found a post-read timestamp delay and a race between software restart and heater startup. The final timestamp, scheduling and restart changes passed the unsigned ESP-IDF 6.1.1 build and all 602 host tests. Targeted independent review found no material defect. Host simulations covered 20,004 delay cases and 15 ordinary restart orderings. Physical heater shutdown during stalls and resets remains unverified. The supply and filter hardware are unchanged.

**17 December · Display ribbon model.** The [revised fold](rev-2.0-system.md#display-ribbon-mechanics--17-december-7b669a5)
fits 81 modeled combinations. Carry FOLD as an unpowered prototype fit check
with the actual panel and bracket. Enclosure inspection access is separate.
No board, protection or firmware change.

**17 December · Display test pads after review.** The [R19 probe pair](rev-2.0.md#display-switch-current-probe)
adds back-side measurement access only. The schematic, routed board, layout audit,
case and fabrication readback passed for the local change. TP30 moved 0.20 mm left in back view for a complete
silkscreen ring. Tracks and vias match the preceding probe layout. The earlier
full rebuild used different routes and predates this shift.
No physical measurement or protection change. The figures below describe the
earlier review. Recheck the exact release files before any freeze.

The [full Balanced pre-order check](rev-2.0-preorder-check-2026-12-16.md) started
16 December and closed 17 December 2026 on
`1dd4dc9bba14c0846a867d000f4fef122242ccec`. The original five-unit review remains on record. Both planned prototypes remain on hold. **No owner decision is pending.**

Original counts before resolution

35 design holds · 7 closed · 8 checks at order · 6 prototype tests · 3 deferred

The [evidence](rev-2.0-preorder-evidence-2026-12-16.md) covers both the stored
board and the full seed 1 rebuild. They differ on [nine routed nets](rev-2.0-preorder-evidence-2026-12-16.md#identity-of-the-two-routes).
The [two sets of files and hashes](rev-2.0-preorder-check-2026-12-16.md#technical-evidence)
are retained for comparison only. No bundle is approved. Reconcile the release
route and repeat independent verification after corrections. The [15 December
review](rev-2.0-preorder-check-2026-12-15.md) applies to the earlier candidate.

Use the [system register](rev-2.0-system.md) and the [open causes and closure tests](rev-2.0-preorder-check-2026-12-16.md#disposition-by-root-cause)
for source recognition and recovery, load and shutdown timing, unpowered
interfaces, installation and assembly. Keep the current 2.30 mm [pressure sensor
opening](ordering.md#pressure-sensor-clearance) and 0.10 mm foil. Apply the
17 December decision above. Keep the [CO₂ paste offsets](rev-2.0-system.md#assembly-margins-at-the-sensor-island)
and the 28–57 mm no-tab span at USB. Recheck the discontinued microphone,
two NRND capacitors, exact CO₂ article and all stock plus spares at order.

Preserve the [scope of existing acceptances](rev-2.0-preorder-check-2026-12-16.md#limits-of-existing-acceptances)
and [radar policy](../decisions.md#rev-20-display-and-radar-power-on-2026-12-15).
Connect USB-A before energizing a dedicated charger. Programming hosts are
for active use only. Development firmware can switch radar power but cannot
read either module. Verify signed firmware, the minimum compatible release
0.20.0, configuration and both rollback slots before commissioning.

## Maintaining this page

This is the single summary of readiness. Replace the candidate and outcome here when
hardware changes, a final review closes or order evidence changes. Record date, reviewed
commit, file hashes when frozen, evidence link, remaining actions and owner decisions.
Keep history in dated reports and [decisions](../decisions.md). Earlier verdicts apply
only to the files they reviewed. See the [review policy](review-policy.md).

Rev 1.0 was ordered and is permanently frozen. Its [bring-up record](rev-1.0-bring-up.md)
includes the confirmed solder joint problem on board 2.
