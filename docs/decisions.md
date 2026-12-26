# Decisions

Settled design decisions for ClimaSense. Background and alternatives are in [`research/hardware-options.md`](research/hardware-options.md).

## Rev 2.0 time limit of the buttons accepted on 26 December 2026

Norman: "yes, accept the button time limit".

- **Decision:** if JLCPCB names more than 40 s above 230 °C at the RESET and BOOT buttons (SW1, SW2), the order goes on. Before, Norman had to decide before approving.
- **Scope:** the two supervised prototypes, and only this time. The buttons' peak limit of 260 °C and all limits of the CO₂ and the gas sensor (U6, U7) stay.
- **What is accepted:** Alps lists 40 s at most under its recommended conditions and says the click may deteriorate when heat is applied repeatedly (KRT-701, 10.2 and 10.3). Estimated 20 to 46 s if the oven keeps to the CO₂ sensor's 60 s above 220 °C; JLCPCB publishes no time.
- **No experience behind it:** revision 1.0 had another button (XKB TS-1187A).
- **Unchanged:** the order files, both remarks and the message, whose point 7 still names the 40 s.
- **Revisit if:** more than prototypes are ordered, or a button of a prototype clicks weakly.

## Rev 2.0 unknown product number of sensor U6 accepted on 26 December 2026

Norman, asked whether the order should wait for the number: "We just accepted the risk for rev 1 and it turned out fine."

- **Decision:** neither payment nor production waits for proof that JLCPCB's reel of the CO₂ sensor (U6, C3659362) carries Sensirion number 3.000.960. Before, no answer meant no payment.
- **Scope:** the two supervised prototypes, and a number that stays unknown. If JLCPCB's label shows the older number 3.000.497 or 3.000.498, Norman decides before approving.
- **What is accepted:** the older sensor allows 235 °C, 3.000.960 allows 245 °C. JLCPCB names 240 ± 5 °C and 245 ± 5 °C, so an older sensor would get 5 to 10 °C too much, 15 °C at worst.
- **What speaks for it:** revision 1.0 had two sensors soldered by the same service without this question, and both work. Their generation is not known, and they came from another reel number (C3659294). Sensirion sold the older numbers before 1 August 2023, more than three years ago.
- **Unchanged:** the order files, both remarks and the message, whose point 5 asks for a photo of the label.
- **Revisit if:** more than prototypes are ordered, or a CO₂ sensor fails its test.

## Rev 2.0 order remarks without a PDF on 25 December 2026

Norman: "we are not going to submit a PDF. Our order remarks need to fit in the field". Replaces the
[decision of the same day](#rev-20-order-remarks-shortened-instructions-in-a-pdf-on-25-december-2026).

- **Decision:** the order is the three order files, a PCB remark of at most 200 characters and an assembly remark of at most 500. No other file.
- **Where the rest went:** into the message for the order chat, and into the list Norman goes through on the production file and the placement picture.
  [What the remarks no longer say](hardware/ordering.md#assembly-options).
- **New in the remarks:** stencil openings of all U parts, both connectors, the LED (D1) and the diode D6 exactly as drawn, no air on the humidity sensor (U5), the CO₂ sensor (U6) and the microphone (U11), the notch stays open, parts near edges are intended.
- **Check:** `hardware/rev-2.0/tools/check_order_remarks.py` stops if a remark is too long or the PCB remark names other tab stretches than the page. The generator of the PDF is gone.
- **Reworded the same evening** after the last blind reviews (Norman: "yes, do the extra text round"), text only: the tabs are counted from the notch, because U4's name stands in no Gerber file; the sentence on the holes cannot be read as a hole size; the message also names U4 and U6 among the parts near an edge, the direction of the diodes, one reflow window for all parts, and asks for the pictures and reel labels that the check before first power needs. The assembly remark also asks for an X-ray of the input switch (U15): solder between its two long pads would bypass the protection, and besides the picture only the cold check from TP1 to TP32 shows it.
  A fresh reader then compared every sentence with the board and the makers: the tabs count from the notched end of the board, no air on U5 either, the reel label of U6 is asked for.
- **Risk left:** heating rates, nozzle forces and the unplated hole under the microphone now stand only in the message (point 7), which JLCPCB reads after the order. Nothing is approved before it has answered. Single mask openings show in the production file.
- **Revisit if:** the form's limits change, or JLCPCB refuses a point.

## Rev 2.0 small layout corrections on 25 December 2026

Three points of the pre-order check where the board broke the wording of a maker or of JLCPCB. No fault was shown in any of them. Norman on the first: "this should be fixable", on the
second: "let's fix it", then "yes, start the last correction round". [Picture](images/rev-2.0/preorder-2026-12-25b/last-corrections.png).

- **C50, the timer capacitor at the input switch:** its solder lands are 0.45 × 0.55 mm with a gap of 0.50 mm instead of 0.40 × 0.50 with 0.40. They now reach 0.20 mm out beyond the part, like
  those of the board's small resistors, and stay inside Fenghua's ranges. JLCPCB does not support "high density" lands.
- **The two buttons (SW1, SW2):** the four ground holes of their metal frames stand beside the switches, not under them. Alps asks for that so that flux from soldering the back cannot creep into a
  switch. This order solders the front only.
- **The milled slots and the cut round the humidity sensor (U5):** their inner corners are drawn round, 0.75 mm, as the cutter leaves them anyway. JLCPCB takes no slots with sharp corners, and the
  remark has no room for a sentence on it.
- **Price:** 271 vias instead of 272. No part moves. Parts list and placement file are not touched by these three.
- **Left alone:** the solder amount under the gas sensor (U7). It equals Sensirion's own recipe, and more would bring bridges
  ([facts](hardware/rev-2.0-system.md#second-look-at-binding-sentences--25-december-2026)).
- **Revisit if:** the slots, the buttons or the setting parts of the input switch (U15) move, or the back is ever soldered by wave.

## Rev 2.0 larger reset resistor R53 on 25 December 2026

Norman: "fix?", answered with a proposal, then "yes, start the last correction round". Changes one value of the
[reset line](#rev-20-capacitor-and-resistor-in-the-reset-line-on-24-december-2026).

- **Decision:** R53 is 750 Ω (UniRoyal, C25132) instead of 330 Ω, on the same lands.
- **Reason:** at every switch-off the reset chip (U16) empties the capacitor C48 through R53. That was a pulse of up to 10.4 mA. TI recommends at most 5 mA and makes no exception for short pulses
  (SLVSES2J, section 7.3); 20 mA is its absolute limit. Now it is at most 4.6 mA.
- **Price:** one more line in the parts list, 58 in all, for an extended part. When the 3.3 V supply collapses steeply, the processor is stopped 8 to 9 µs later than with 330 Ω: after up to 39 µs
  below the 2.7 V its flash needs instead of 30, in the five cases calculated ([values](research/rev-2.0-recovery.md#reset-line--24-december-2026)).
- **Unchanged:** the RESET button, the release delay, the filtering. `RST` (TP33) reads about 0.25 V instead of 0.1 V while the reset is held; the module takes up to 0.75 V as low.
- **Alternatives:** 680 Ω (5.04 mA in the worst corner); 4.7 nF for C48 as well, which would win the 8 to 9 µs back for another line in the parts list and half the filtering.
- **Revisit if:** a unit restarts for no known reason, TP33 does not fall below 0.5 V with RESET held, or U16 is replaced.

## Rev 2.0 weak USB-A chargers on 25 December 2026

Norman: "yes, build the voltage sag detection", and: "I think the display should always work. [...] But the sensors send interval should take priority." This carries out
[no fixed charger](#rev-20-no-fixed-charger-on-25-december-2026) for USB-A.

- **Decision:** the firmware recognises a USB-A wall charger by its joined data lines and starts without the portal's tick. It then watches the charger's voltage and switches loads off before the charger gives up.
- **Order:** the radar's 5 V, the tag scan, CO₂ more often than every 30 s, CO₂. The display stays and names what is off. The other sensors, Wi-Fi and the interval of the messages never change.
- **When:** the voltage sags by 12 % for 50 ms, less for a charger that starts low.
- **Chargers that cut out at once:** five losses of power leave out the radar, the tag scan and fast CO₂, three more CO₂, another three the display. Three losses during the first display refresh leave out only
  the display. The LED then shows it.
- **A charger ticked in the portal** is only reported as weak; nothing goes off.
- **Catch:** pulling the plug and pressing RESET count as losses too, because the unit cannot tell the difference. A full day of running clears the count.
- **Not proven:** written, but never run on a board or with a charger. [Tests](hardware/rev-2.0-bring-up.md#usb-a-chargers-and-weak-chargers) · [behaviour](../firmware/README.md#usb-a-charger)
- **Revisit if:** a good charger is reported as weak, or a computer is taken for a charger.

## Rev 2.0 no fixed charger on 25 December 2026

Asked which charger the units will run on, Norman: "I don't know. We should have a system that automatically adapts to different chargers." Then "yes, start the last correction round and
instruct the firmware thread" to the following.

- **Decision:** no particular charger is prescribed. The limit of the input switch (U15) stays at 2 A (R42 1.65 kΩ, R22 4.7 kΩ). The firmware adapts the load to the charger; the board already has
  what that needs.
- **How:** `CC` (IO1) shows what a USB-C source offers, 0.5, 1.5 or 3 A. IO2 reads the board's own current. A USB-A charger shows nothing special on `CC`; it can perhaps be told from a computer by its
  joined data lines, which go straight to the processor (IO12, IO13). That part is an idea from data sheets, not tested.
- **Departs from:** TI's advice that a supply be rated above U15's limit (SLVSFC9C, section 8.3, a part TI excludes from its specification). Only a 3 A charger meets it.
- **What that means:** on a 1.5 or 2 A charger an overload can pull the charger down before U15 trips. The unit then restarts again and again instead of staying off. It does not get hotter for that:
  a fault behind U15 never gets more than the weaker of charger and U15 lets through.
- **Alternatives:** 1.87 kΩ with 5.36 kΩ covers 2 A chargers, 2.61 kΩ with 7.5 kΩ also 1.5 A sources. The second leaves too little room for normal use and for reading the board ID.
- **Not covered:** a short ahead of U15, at the USB socket. Only the charger limits it ([before unattended use](hardware/rev-2.0-bring-up.md#before-unattended-use), point 4).
- **Revisit if:** a unit restarts in a loop, or USB-A chargers cannot be told from computers.

## Rev 2.0 USB test pad away from the socket's legs on 25 December 2026

Norman: "Could we move the test pad further away?" and, after a [to-scale picture](images/rev-2.0/tp1-move.png), "yes, put the test pad move on the real board".

- **Decision:** the test pad `USB` (TP1, the charger's raw 5 V) stands at 32.6 / 19.4 on the back instead of 39.6 / 26.4, beside the track that already carries this voltage.
- **Reason:** the old place was 1.3 mm from a grounded leg of the USB socket (J1). A probe that slips there bridges the charger's 5 V to ground, ahead of the input switch (U15), so only the charger
  limits the current. The alternative was tape over the socket's legs at every bring-up.
- **Benefit:** 7.6 mm to the next bare metal of any other net. The pad is also easier to reach with the board face down.
- **Price:** a 0.4 mm stub of track and 6 mm² of back ground (0.3 %). No part, via, paste opening, parts list or placement line changes. The case's support posts stay 5 mm clear of the pad.
- **Revisit if:** the VBUS track on the back moves.

## Rev 2.0 ground return of the input capacitors on 25 December 2026

Norman: "yes, put the via and moved track in", after a [to-scale picture](images/rev-2.0/input-ground-return.png).

- **Decision:** the capacitor pair at the USB input (C42, C46) gets a second ground via at 40.15 / 28.3. The back track that carries +5V to R38 runs 0.8 mm higher
  (y 27.4 instead of 28.2) and its via stands at 43.65 / 27.9 instead of 43.65 / 28.3, so that the ground can pass below. The name `USB` stands beside its pad.
- **Reason:** the only via of the pair ended in a strip of back ground closed in by the lines to the sensor island. The way back to the input switch (U15, pin 8) was about 24 mm, now about 11 mm.
  TI asks for the smallest possible loop there (TPS25947 data sheet, §8.4.1). The pre-order check of 24 December had measured about 14 mm, which was too short.
- **Benefit:** lower voltage spikes when U15 cuts off a short. No fault was expected without the change: roughly 3 V of extra spike by estimate, on a peak of about 8 V, against 28 V allowed.
- **Left alone:** no 100 nF part at U15 ([24 December](#rev-20-board-changes-after-the-pre-order-check-on-24-december-2026)). The USB protector (U1) stays: turned round it
  gains 1.8 mm on the data lines and loses about 2 mm on its ground. C9, C35 and the display's capacitors stay where they are.
- **Price:** one via more, 272 in all. No part, pad, mask or paste opening changes.
- **Revisit if:** the lines to the island or the parts between J1 and U15 move.

## Rev 2.0 main 3.3 V rail raised to 3.35 V on 25 December 2026

Norman: "yes, make the change once the last two reports are locked", after asking "that's a real risk. Anything we can do?" and "Is that enough margin?". Found by the
[pre-order check](hardware/rev-2.0-preorder-check-2026-12-24.md) as F208 and again by the blind circuit review of the next one.

- **Decision:** the two resistors that set the main converter's output (R3, R4) are 383 and 120 Ω, Yageo 0.1 % (C852748, C852502), instead of 470 and 150 Ω. The rail is 3.353 V nominal instead of 3.307 V.
- **Reason:** the reset supervisor (U16) restarts the processor when the rail falls to 3.018 to 3.142 V. With every part at its worst only 54 mV were left after a radio burst, now 99 mV. A restart on such a
  board needs a drop of about 141 mV, 3.4 times the calculated one. The largest value for the drop itself, 42 mV, is calculated, not measured.
- **Why not more:** above lies the module's 3.6 V. With an equal peak upwards about 110 mV are left there, so 3.35 V is close to the middle. [Numbers](research/rev-2.0-recovery.md#higher-33-v-rail--25-december-2026).
- **Also gained:** the pair drains 7.1 instead of 5.8 mA at 3.6 V, so a hot start tolerates about 3 °C more at the bypass diode (D6).
- **Price:** 1.3 mA more for the pair, about 20 mA less input reserve in the worst case. The solder lands are 0.05 mm shorter. No part and no track moves.
- **Alternatives:** 147 Ω at R4 alone (every 0.1 % part out of stock at JLCPCB); the 2.93 V version of U16 (would let the module run below its 3.0 V); more capacitance on the rail (changes the start-up, kept as the next step if a prototype restarts).
- **Depends on:** U16 and U2 as fitted, the calculated load step.
- **Revisit if:** TP2 is outside 3.30 to 3.41 V, or a prototype restarts for no known reason.

## Rev 2.0 test pads for bring-up from the back on 25 December 2026

Norman: "Yes, put them on the real board", after a picture of the pads and their names. The need: "While bring up, the board will be upside down. We don't want to have to solder wires on the
upper side just for testing". On the names: "Shall we stick to three letters max?" and "Why not D1V? Boot is okay. How about en?" [Picture](images/rev-2.0/board-bottom.png), [all pads](hardware/rev-2.0.md#test-pads).

- **Decision:** five more pads on the back: `CUR` (TP34, the board's current), `CC` (TP35, what the USB source offers), `BOOT` (TP36), `SEN` (TP37, the sensor supply's enable) and `PG` (TP38, the input switch's
  release of the converter). 37 pads in all. One rule for the names, three letters at most but for `BOOT`. Six older names change: `S3V`, `D3V`, `D1V`, `DRS`, `DSN`, `RST`.
- **Reason:** these five lines could only be reached at small parts on the front. With them every powered reading, programming, BOOT and RESET work with the board face down.
- **Gain:** the open question of the [cut-off](#rev-20-input-current-reading-and-cut-off-on-25-december-2026), whether U15 stays off, can be [tested](hardware/rev-2.0-bring-up.md#input-current-and-cut-off) on the
  first board with one resistor and no new firmware.
- **On the board:** no part moves. One new via, 2.2 mm of new track, a short piece of `SENS_EN` drawn anew, two ground vias fewer and 6 mm² less ground on the back. Parts list and placement file are unchanged. No extra cost.
- **Left out on purpose:** U15's current pin itself (TI allows less than 50 pF there; `CUR` shows the same voltage), USB D+ and D− (no room; the serial port is the way in if USB fails), CC1 and CC2, the radar's 3.3 V (its header hole is open to the back).
- **Risk left:** a probe that slips from `CUR` to ground raises U15's limit for that moment, one that slips to 3.3 V switches the board off. `CUR` stands 1.7 mm from everything else on the back.
  `RST` meant the display's reset on earlier plans and means the processor's now.
- **Still on the front:** the unpowered checks, the LED's colours and the display's plug.
- **Revisit if:** a powered step of the bring-up turns out to need a point on the front.

## Rev 2.0 board cut away under the antenna on 25 December 2026

Norman: "Add the cut out. It shouldn't cost much", after the question "Could we cut out the PCB where the antenna is?" and a comparison that recommended waiting for the first
unit's signal. Replaces the antenna point of the [changes of 24 December](#rev-20-board-changes-after-the-pre-order-check-on-24-december-2026) (F45). [Picture](images/rev-2.0/antenna-notch.png).

- **Decision:** a notch of 6.3 × 20 mm in the short edge under the antenna of the processor module (U4), 1 mm wider than the module on both sides, inner corners 1.0 mm round. The two
  ears beside it, 7 mm high, stay for the case's screws. Parts, tracks, vias, pours, parts list and placement file are unchanged. The board's name and the "Up" arrow moved to the back of the sensor island.
- **Reason and evidence:** Espressif's hardware design guidelines (section 1.4.7) want the antenna past the board's edge, or the board cut away beside and below it. They give no figure for
  the gain. There was no copper under the antenna before either, which matters far more.
- **What it does not change:** the display 6 mm in front, the wall behind and the two steel screws 3 mm beside the antenna. The two revision 1.0 units have board under the antenna and work well: over
  the seven days to 25 December a median of -58 dBm each, at worst -75 and -68 dBm, always online, no lost broker connection. So the test on the first unit stays: `rssi_dbm` better than about -75 at the place of use.
- **Price:** the outline changes every order file, so the pre-order check running that day was stopped and starts again. No extra part. JLCPCB's [list of extra charges](https://jlcpcb.com/help/article/in-what-cases-will-there-be-charged-extra)
  (last updated 10 November 2026) names none for a notch. Its routing fee starts at 120 m of milling per m² for slots over 1.0 mm; all edges of this board together are 106 m per m² (100 before). The order page has the last word.
- **Risk left:** the antenna end of the module hangs free over 6 mm, as on boards where it stands past the edge. The case program has not run with the new outline; by its dimensions both shells touch this end only at the two screws.
- **Revisit if:** JLCPCB refuses the notch or wants a bridge in it, or an ear breaks when the case is screwed together.

## Rev 2.0 input current reading and cut-off on 25 December 2026

Norman: "Yes, put the change on the real board", after a [to-scale picture](images/rev-2.0/input-sense.png) of the parts, the track and what stays open. Goal: a partial
short that draws less than the input switch's 2 A must not heat an unattended unit unnoticed ([heat from supply faults](#rev-20-heat-from-supply-faults-on-22-december-2026)).

- **Decision:** the board ID resistor R22 (4.7 kΩ, same part) goes to the ILM pin of the input switch U15 instead of ground. IO2 reads the board ID at start and then the current of the whole
  board, 0.30 V per A, and can trip U15 when it is driven high. New parts: C49, 100 nF at IO2, and C50, 1 nF at U15's timer pin. R42 and C43 move for them. One track of 56 mm.
- **Sources:** TI allows an ADC at ILM if less than 50 pF hang on it, so R22 stands at U15. Espressif asks for 0.1 µF at an ADC pin. TI's equation 6 gives C50's delay of 0.46 to 1.6 ms, which also keeps a USB
  break of well under a millisecond from switching the unit off for good (F248). R22 at 4.7 kΩ keeps the board ID low (at most 0.19 of the supply against 0.25), trips U15 at any load, and stays below its fast trip up to
  1.3 to 1.6 A. [Calculation](research/rev-2.0-input-sense.py), [facts](hardware/rev-2.0-system.md#input-current-reading-and-cut-off--25-december-2026).
- **C50 is kept on its own merit** (Norman, 25 December: "ok, keep C50"). Reading and cut-off work without it. It keeps a short break of the USB contact from
  leaving an unattended unit dark; a hard short does not wait for it.
- **R22 stays at 4.7 kΩ** (Norman, 25 December: "ok, keep 4.7k", after a comparison with 3.9 and 3.3 kΩ). A smaller value drives U15 harder but brings it nearer to its fast trip, which does not
  latch. 3.9 kΩ on the same lands is the fallback if the first board does not switch off at all ([figures](hardware/rev-2.0-system.md#input-current-reading-and-cut-off--25-december-2026)). This does not accept an untested cut-off.
- **The 2 A limit stays,** set by R42 alone. It works without the processor and is what a hard short needs. Firmware covers the range below it, also for
  [weaker chargers](#rev-20-no-fixed-charger-on-25-december-2026).
- **Later revisions need another ID.** IO2 is taken as "low" with a current on it. A later board gets a fixed divider level near the top of IO2's range, about 2.5 to 3.3 V, one step per revision. Today's firmware
  reads that as unknown hardware and runs only the safe basics. Such a board reads its current on another ADC pin. A board with the same pins as 2.0 may stay "low" and add a small fixed offset.
- **Not proven:** that U15 stays off until it is replugged after such a trip. TI's documents support it for this variant ([sources](hardware/rev-2.0-system.md#input-current-reading-and-cut-off--25-december-2026)), but no test with a processor on this pin is published. To be [tested on the first board](hardware/rev-2.0-bring-up.md#input-current-and-cut-off), cold and warm, before unattended use.
  If it does not latch, the unit restarts and trips again, and firmware has to handle that.
- **Not covered:** a short ahead of U15, at the USB socket. Any fault while the processor hangs or has no firmware for this.
- **IO2 rises slowly** (25 December, after finding F446 of the pre-order check). U15 stays off only if its current signal stays above a first threshold of about 0.61 V for 0.5 to 1.5 ms. Above a second
  one, twice as high, it switches off at once but comes back by itself. With IO2 high at once, a board that draws more than about 1.6 A (0.9 A at worst) can jump past the second one. So the firmware
  gives IO2 short high pulses that grow over 31 ms. In the calculation U15 stayed off in all 6,318 cases from 0 to 2 A. [How it works](firmware/architecture.md#input-current-and-cut-off). It is written,
  but has never run on a board. The proof is the [bring-up test](hardware/rev-2.0-bring-up.md#input-current-and-cut-off): dark for ten minutes at each load.
- **Risk left:** firmware that drives IO2 low by mistake, or a short of IO2 to ground, raises U15's limit to 2.4 to 3.0 A. A missing R22 no longer makes the board read as revision 1.0: C49 holds IO2 low for the reading.
- **Revisit if:** the trip does not latch, the reading of an idle board is off by more than 0.1 A against a USB meter, or U15 trips in normal use.

## Rev 2.0 warm restart accepted for the supervised tests on 25 December 2026

Norman: "Yes, record it and simplify the instructions", asked whether to record this risk as accepted, with the margins below.
Answers the question of the [pre-order check](hardware/rev-2.0-preorder-check-2026-12-24.md) (F212, F330).

- **Accepted:** in the supervised tests of the two prototypes a warm closed unit may restart by itself, for example after a power cut. A small risk
  remains that the leakage of the [bypass diode D6](#rev-20-bypass-diode-pmeg3020ep-on-24-december-2026) then costs the processor module, and perhaps the display, of one unit or both.
- **Not covered:** unattended use. Item 6 of the [list](hardware/rev-2.0-bring-up.md#before-unattended-use) asks for it separately, with measured temperatures.
- **Dropped:** the socket that stays off after a power cut, pulling the plug before the mains returns, "one closed unit at a time" and the 30 °C room limit.
- **Kept:** the chip at most 15 °C above the room after an hour of each unit's first closed run. Until that reading is good, a warm closed unit cools down before
  somebody plugs it in again or presses RESET. No RESET on a board that is hot to the touch.
- **Added:** cold check P4b, the resistance across D6. Below 0.1 kΩ is a stop, 0.1 to 0.3 kΩ goes to a review before that unit runs closed.
- **Reason and evidence:** at the maker's limit for 25 °C, three times the typical leakage, D6 has to reach 67 °C. Expected are at most about 52 °C in a room of 35 °C. Ten times
  the typical leakage would do it at 49 °C, but a diode within that limit cannot plausibly get there ([margins](research/rev-2.0-recovery.md#how-far-a-warm-restart-is-from-the-limit--25-december-2026)).
- **Risk left:** a defective diode that P4b does not show. D6's temperature is an estimate, and Nexperia gives no maximum when hot. Two reviewers calculated the temperature limits
  again; the argument against ten times and the limits of P4b are the lead's alone.
- **Revisit if:** the chip runs more than 15 °C above the room, P4b reads below 0.3 kΩ, a unit does not come back after a warm restart or restarts for no known reason, or D6 is replaced.

## Rev 2.0 order remarks shortened, instructions in a PDF, on 25 December 2026

**Replaced on the same evening:** [no PDF goes with the order](#rev-20-order-remarks-without-a-pdf-on-25-december-2026).

Engineering decision of the [pre-order check](hardware/rev-2.0-preorder-check-2026-12-24.md) (F289, F290, F311). Replaces the long remarks of 12 to 24 December.

- **Decision:** JLCPCB gets two short remarks that fit its form, and a two-page PDF with every instruction, attached to the assembly remark. The PCB remark itself names the stretches in which a tab may stand. `hardware/rev-2.0/tools/gen_order_notes.py` writes the PDF from the board, the placement file and the
  list of tab stretches in [`ordering.md`](hardware/ordering.md#revision-20), and stops if a remark is too long or names other stretches.
- **Reason and evidence:** the program of JLCPCB's order page takes 200 characters as PCB remark and 500 as assembly remark ([record](../preorder/2026-12-24/evidence/jlc-order-page/README.md)). Ours had 2,399 and 4,229.
  Drawing the rails into the Gerber files instead would have changed the reviewed files.
- **Risk left:** JLCPCB has not promised to follow a PDF. Its answer in the order chat, the production file and the placement preview show it before anything is made; without a clear answer nothing is approved.
- **Revisit if:** the form takes no PDF, JLCPCB refuses a point, or the form's limits change.

## Rev 2.0 load R54, built and taken out again on 24 December 2026

One resistor from +3V3 to ground against the leakage of a hot [bypass diode D6](#rev-20-bypass-diode-pmeg3020ep-on-24-december-2026). Norman approved it, saw it built, and
decided on the same day to take it out. Nothing replaces it. The board is again the one from before it (`db60581`).

- **What it was:** R54, 220 Ω, 0805 (C17557), 15 mA whenever the unit has power. Commits `d9c6620` to `565640e`.
- **Why it went:** it warmed the humidity sensor for as long as the unit has power, by an estimated 0.1 to 1 °C in the closed case. Norman had approved it on "less than 0.05 °C". Against that stands a case that
  needs an unusually leaky diode in a unit that is still hot when it starts or is reset.
- **What remains:** without it a hot D6 lifts the 3.3 V rail over the module's 3.6 V in reset at about 86, 67, 59 and 49 °C, with 1, 3, 5 and 10 times the typical leakage. With R54 it
  took 110, 90, 81 and 69 °C. That holds for up to 0.27 s at every power-up, and for as long as someone holds RESET. Calculated from typical curves, not measured; Nexperia gives no maximum when hot.
  The heat check on the first unit stays.
- **Norman chose the removal knowing that a small risk remains,** and [accepted it](#rev-20-warm-restart-accepted-for-the-supervised-tests-on-25-december-2026) for the supervised tests on 25 December.
- **Alternatives, none built** ([values and sources](research/rev-2.0-recovery.md#more-load-or-a-shorter-hold-looked-at-and-not-fitted--24-december-2026)): U16 with a 10 ms hold gains nothing. With a 40 µs hold it
  would do about as well as R54, but there is no 3.08 V version of it, JLCPCB had 48 of the 2.93 V one, and it does not help while RESET is held. 820 Ω to the net `RESET` heats nothing in operation and gains 8 to 9 °C, but U16 would have to
  sink about 4.4 mA, and TI guarantees its low level only at 2 mA. Revision 1.0's resistor and capacitor instead of U16 gain nothing and lose the protection against short dips.
- **Revisit if:** the first unit's heat check fails, or a point of the decision on D6 comes up.

## Rev 2.0 capacitor and resistor in the reset line on 24 December 2026

Norman approved both parts on 24 December 2026, first with 100 nF. After the red team's finding Norman was shown 100 nF and 10 nF
and left the choice to the requesting agent, which chose 10 nF.

**R53 is 750 Ω since the evening of 25 December** ([decision](#rev-20-larger-reset-resistor-r53-on-25-december-2026)). The figures below belong to 330 Ω.

- **Decision:** C48, 10 nF (C15195, the part of C39 and C43), from EN to ground at the processor module's pin, and R53, 330 Ω
  (C25104), between that line and the two parts that pull it low: the supervisor U16 and the RESET button. The line behind R53
  is the net `RESET`. R6, U16, the buttons and the track's course stay.
- **Reason and evidence:** EN was 50 mm of track without a capacitor, which Espressif's circuit has; nothing showed a fault. A capacitor
  alone would send more than U16's 20 mA maximum through it at every switch-off, so R53 limits the pulse to 10.4 mA. That is
  **above the 5 mA TI recommends**, for about 3 µs at a time.
- **Why not 100 nF:** when the 3.3 V supply collapses steeply, the processor and its flash would run on for up to 138 µs below the
  flash's 2.7 V, against 0 to 22 µs without a capacitor. With 10 nF it is 0 to 30 µs, all in the five cases calculated; a slower U16 adds to each
  ([values](research/rev-2.0-recovery.md#reset-line--24-december-2026)). The processor's own brownout detector does not cover the gap: it
  looks only about every 280 µs.
- **Price:** the reset takes hold 7 to 9 µs later than without the parts (up to 20 µs with the weakest U16 TI allows), and the line is filtered ten times less than with 100 nF.
- **Other alternatives:** the capacitor alone (over U16's maximum), neither part (line stays open to interference), Espressif's 1 µF (made
  for boards without a supervisor).
- **Depends on:** U16 as fitted, calculated values.
- **Revisit if:** a unit restarts for no known reason, TP33 does not fall below 0.4 V with RESET held, or U16 is replaced.

## Rev 2.0 USB protector TPD2E2U06-Q1 on 24 December 2026

Approved by Norman on 24 December 2026, for this part number only.

- **Decision:** U1 becomes TI TPD2E2U06QDCKRQ1 (C915089), the automotive version of TPD2E2U06DCKR (C1855726).
  Land, copper and place stay as they are.
- **Reason and evidence:** JLCPCB had no C1855726 left when this was decided (27 on 23 December, 0 on 24 December at 16:59), and 1,821 of
  C915089. At 17:46 it had 255 again, all claimed by advance orders. TI's data
  sheets SLLSEJ9E and SLLSEG9C give the same pins, package drawing, working voltage, capacitance, clamping and discharge
  rating. It is moisture level 2 instead of 1 ([comparison](hardware/rev-2.0-system.md#board-changes-after-the-pre-order-check--24-december-2026)).
- **The placement angle changed with the part number,** from 180 to 90: JLCPCB draws the two a quarter turn apart. `check_fab.py`
  passes at 90 only. The placement preview has the last word on order day.
- **Consequence:** the frozen order files of 23 December name C1855726. They can be ordered only if JLCPCB's BOM step finds it.
- **Depends on:** JLCPCB's drawing of C915089 as read on 24 December.
- **Revisit if:** the preview shows U1's single pin anywhere but toward the USB socket, or C915089 runs out.

## Rev 2.0 board changes after the pre-order check on 24 December 2026

Norman: "Number 8 is already confirmed from rev 1, resistors are fine. For the rest … Everything for the
next revision, everything simple or saving money, cosmetics, we can do today." Then: "We can leave 10, and
let's only to the board changes. No firmware or case." Number 8 is the resistors of the status light,
number 10 the antenna. Details, pictures and checks: [report](hardware/rev-2.0-review-fix-2026-12-24.md).

- **Status light (F40):** 330 Ω and 100 Ω stay. Norman confirmed them on revision 1.0.
- **Antenna (F45):** module and board outline stay as they are, on Norman's word. (Replaced on 25 December: the board is
  [cut away under the antenna](#rev-20-board-cut-away-under-the-antenna-on-25-december-2026).)
- **Capacitors ahead of the input switch (C42, C46, C45, C47):** TDK C2012X7R1H475KT0A0S (C49296963)
  instead of moving a pair apart, because each pair stands between USB power and ground and a wider pair
  lengthens the input loop. Search extracts of TDK's and two distributors' pages name the part as TDK's crack-resistant
  type; the pages themselves refused access. So nothing relies on it: the no-tab stretch and the cold checks stay
  ([proven and not proven](hardware/rev-2.0-system.md#board-changes-after-the-pre-order-check--24-december-2026)).
- **No single 100 nF part at U15's input,** although TI asks for one: a crack in it would short the USB
  port. The pair C42/C46 is that capacitor.
- **330 Ω in both radar data lines (R51, R52),** the value the parts list already had. They limit a
  discharge and the current into a radar module without supply.
- **JLCPCB basic parts** for C34, C37 (C307331) and C39, C43 (C15195).
- **Capacitors nearer to the pins** of the processor module, the panel socket, the microphone and U15; a second ground via at
  the converter and at each end of the display booster's loop; test pads for 5 V and EN.
- **Left out:** a ground track beside the sensor bus on the middle bridge (F107), because it would carry heat to the sensor
  island; the supply already runs 0.8 mm beside the bus.
- **Reason and evidence:** the [pre-order check's findings](../preorder/2026-12-23/findings/FINDINGS.md) named by number
  in the report, the makers' layout advice, and the board's own checks. None of these was a fault that had to be fixed.
- **Depends on:** the same circuit apart from R51 and R52 (C48, R53 and U1 have entries of their own above); the committed case, checked by calculation only.
- **Revisit if:** a new pre-order check finds a fault in the moved parts, TDK's page names C49296963 an ordinary part and a
  crack-resistant one is in stock, or a radar module does not answer through 330 Ω.

## Rev 2.0 bypass diode PMEG3020EP on 24 December 2026

Engineering decision within Norman's request above. Replaces the
[decision of the same day](#rev-20-bypass-diode-kept-for-the-prototypes-on-24-december-2026) for the board on `main`.
The frozen order files of 23 December still carry PMEG3050EP, with the rules of that decision.

- **Decision:** D6 becomes Nexperia PMEG3020EP (C513108), same land, same direction. Norman
  [accepted](#rev-20-warm-restart-accepted-for-the-supervised-tests-on-25-december-2026) the risk left for the supervised tests on 25 December.
  Unattended use stays open (item 6 of the [list](hardware/rev-2.0-bring-up.md#before-unattended-use)).
- **Reason and evidence:** by its typical curves it leaks about two fifths of the old part when warm. In a hot start the
  3.3 V rail passes 3.6 V at about 67 °C at D6 instead of 54 °C with three times the typical leakage, and at 49 instead of
  37 °C with ten times. The price is 26 mV more output above input at switch-off: 286 mV at 0 °C, 326 mV with 40 mV added,
  where TI recommends at most 300 mV. PMEG4050EP leaks least but passes 300 mV in every case.
  [Table](research/rev-2.0-recovery.md#leakage-reset-and-normal-operation). Calculated, not measured.
- **Risk left:** the maker gives no maximum for the leakage when hot, and nobody has measured D6's temperature in the closed
  case. A part far worse than typical could still damage the processor module, and perhaps the display, in a hot start or while
  RESET is held on a hot unit. One power cut restarts both units at once.
- **Depends on:** R3 and R4 at 383 and 120 Ω (470 and 150 Ω until 25 December, a little worse), the reset hold of U16 (up to 0.27 s), typical curves.
- **Revisit if:** the chip runs more than 15 °C above the room in the closed case, TP2 exceeds 3.45 V, a unit restarts for no
  known reason, or U2's maker names 300 mV a hard limit.

## Rev 2.0 bypass diode kept for the prototypes on 24 December 2026

Engineering decision of the [pre-order check](hardware/rev-2.0-preorder-check-2026-12-23.md), for the
two assembled prototypes. **Not an accepted risk:** Norman has not been asked to accept a hot start. Holds for boards
from the order files of 23 December; the board on `main` has [another diode](#rev-20-bypass-diode-pmeg3020ep-on-24-december-2026) since the same day.

- **Decision:** D6 stays PMEG3050EP. A closed unit cools to room temperature before it is plugged in
  again. Before a unit runs unattended, either a diode with less leakage is fitted after a review, or
  Norman accepts that a hot start can cost the processor module, and perhaps the display, of one or both units.
- **Reason and evidence:** no diode on this land has both low leakage and a low forward drop.
  Parts that leak about twenty times less let the output stand about 0.35 V above the input at
  switch-off, where TI recommends at most 0.3 V; the fitted part gives 0.26 V
  ([comparison](../preorder/2026-12-23/findings/last-check.md)). Calculated, not measured.
- **Depends on:** R3 and R4 at 470 and 150 Ω, the reset hold of U16 (up to 0.27 s), typical leakage curves.
- **Revisit if:** the chip runs more than 15 °C above the room in the closed case, TP2 exceeds 3.40 V,
  a unit restarts for no known reason, or D6 is to be bought again. Extends the
  [decision of 15 December](#rev-20-shutdown-and-reset-on-2026-12-15).

## Rev 2.0 USB socket stencil openings on 23 December 2026

Norman: "Let's do c", after a to-scale drawing of three sizes. The USB socket
(J1) gets one stencil opening at each of its four shell legs, in our own paste
layer and in the project's footprint, so that every later Gerber set has them.

- Size: rear 1.00 × 3.00 mm, front 1.525 × 1.85 mm. The largest set that keeps
  about 0.3 mm to other paste and copper. Copper, holes and mask do not change.
- The hand-soldering step asked for on 22 December is dropped. Norman had not
  asked for it on Rev 1, whose shell legs came back soldered.
- Accepted: about 0.15 mm³ of solder per slot (estimate), against roughly 1 mm³
  for a full one. The legs are held at the land and the upper slot wall. No source gives the strength.
- Therefore: JLCPCB inspects all four legs, and all four slots are looked at
  before the first plug. A dry or doubtful leg means no plug.

Reopen if a leg comes back dry or loose, paste bridges or solder balls appear at
J1, or JLCPCB changes the openings.

## Rev 2.0 heat from supply faults on 22 December 2026

Norman, during the [pre-order check](hardware/rev-2.0-preorder-check-2026-12-19.md).
Asked in the morning on figures that were too low, and again the same day with
corrected ones. The later answers below replace the morning's. They cover the
two assembled prototypes of the first order only.

- **Hard short behind R14** (the gas sensor's 4.7 Ω supply resistor: C11 or
  inside U7).
  - Asked: "If its supply shorts hard, the small resistor R14 heats with 1.4 to
    2.3 W (I said 1 to 2 W). It switches on and off by itself for as long as the
    unit has power. It may scorch the board and nearby plastic, and nobody has
    shown that it burns through first. The board would stay unchanged, and no
    unit runs unattended until new firmware switches this supply off and keeps
    it off until someone checks. Do you still want that?"
  - Norman chose no option and asked: "Why don't we add a resistor to the design
    and have it assembled?" The lead put forward 68 Ω in the same land (Panasonic
    ERJPA2F68R0X, C542959, about 0.17 W in a hard short). Norman asked about side
    effects and reference designs. Sensirion's design-in guide recommends 4.7 Ω
    and 1 µF. Adafruit, AirGradient, agners and RonHeg also fit 4.7 Ω; no board
    found uses a higher value.
  - Decision: "Let's stick to the reference design". R14 stays 4.7 Ω and the
    board stays as it is. The morning's condition stands ("Order now, firmware
    fix first"): **no unit runs unattended until the firmware switches the
    sensor rail off when the gas sensor stops answering.** Supervised use is
    not affected.
  - That firmware does not exist yet and is a separate task. The cutoff must
    stay off until someone looks, and must not act on the short pauses in which
    the sensor normally does not answer. A dead gas sensor then also stops the
    other sensors of that unit. U3 restarts by itself after each thermal
    cutout, so it does not end the fault.
- **Partial short on +5V or +3V3**, the display socket's logic contacts
  (J5.15, J5.16) included.
  - Asked: "One spot can heat with up to 12 W (I said 9 W), and nothing on this
    board notices. A loose display contact or a weak short at R14 can also go
    unnoticed, at lower power. A full short on 3.3 V does not switch the unit
    off either. Published guidance on the safety standard says circuits below
    15 W should not ignite material. But a rough estimate says 9 to 12 W would
    heat the closed case by 45 to 100 °C: enough to soften PETG, burn skin and
    give off smoke. None of this is tested. The 12 W limit also does not cover
    a short at the USB input, where only the charger limits the power."
  - Decision: "Supervised until tested": "Order now. Units run only while
    someone is there, until a watched heat test with a spare bare board in the
    closed case has passed. A short at the USB input would still need its own
    answer before unattended use." This replaces the morning's "Accept for the
    two prototypes".

Reopen for any further order, a changed supply part or current limit, a cracked
capacitor, a warm spot or a smell on any unit.

## Rev 2.0 VCOM capacitor back to 1 µF on 22 December 2026

Norman: "Yes, change C24 to 1 µF and restart the reviews", after asking why every
reference circuit uses another value. C24 is Samsung CL10A105KB8NNNC (C15849)
again, the part of C17 to C23, C27 and C28. Same land, no copper changed.

- **Why it was 2.2 µF.** From 8 December. The SSD1680 datasheet revision 0.14
  (2019) asks for more than 0.25 µF at 18 V on this pin; the 1 µF part keeps
  0.17 µF there. No display had shown a fault. Revision 1.4 (2021) no longer
  has that note and lists 0.47 or 1 µF. Why it was removed is not known.
- **Why it goes back.** Good Display's circuit for this panel shows 1 µF. So do
  the 24-pin display circuits traced on 22 December: Adafruit (four breakout and
  Feather boards, 2.13 inch Bonnet), Waveshare 2.9 inch, hlord2000 and haiha-ux
  (the last with a 50 V part). The controller reaches about 18 V on this pin
  only when a waveform tells it to. The five waveforms Waveshare publishes for
  its 2.13 and 2.9 inch panels for full and partial refreshes hold it at the DC level, about -1.4 V where
  the setting was read. Near that voltage the 1 µF part keeps about 0.95 µF and
  the 2.2 µF part 2.0 µF, twice the panel maker's value.
- **Against it.** Waveshare's four-grey waveform for the 2.9 inch panel does drive this pin, to about
  ±15 V. There the 1 µF part keeps about 0.21 µF.
- **Not proven.** This panel's own stored waveform has not been read. No damage
  mechanism was found with either value. Look at the first full and partial
  refreshes for ghosting, uneven contrast or flicker.

Reopen if the first refreshes show such faults or the panel maker names another
value.

## Rev 2.0 display fuse on 19 December 2026

Engineering decision, Norman. Asked whether his acceptance of 18 December also
covers a ribbon contact lost during a refresh, he answered: "These panels have
to run unattended. A failing display is acceptable if it doesn't cause any risk
of fire. When we investigated this, we found that there are no connector
candidates out there that meet the exact ribbon cable contact requirements."
Asked about a fuse he added: "Is this really safe? Is there way for me to
realize that the fuse tripped? I imagine the fuse trips, cools down again,
maybe in about one minute. And display continues to refresh. Goes into a cycle,
but in the end I don't notice anything wrong". He then chose "Fuse + firmware
check": a self-resetting fuse between the 3.3 V rail and the display booster
before the order, and a firmware supply check before units with a panel run
unattended.

What follows from it:

- **Board.** F1 between +3V3 and the booster's input (C25, L2). This departs
  from Good Display's reference circuit by one part and supersedes "no switch,
  monitor or fuse" in the entry of 18 December below. The panel's logic supply
  stays before the fuse.
- **Which fuse.** Norman was shown Bourns MF-FSMF020X-2 (holds 0.2 A). The
  independent disposition review chose its sibling MF-FSMF010X-2 (C210355,
  holds 0.10 A, trips at 0.30 A at 23 °C, 15 V), same body and lands. With
  each fuse at its highest resistance a shorted Q1 draws about 1.2 times the
  trip current of the 0.1 A part and only about 1.05 times that of the 0.2 A part.
  This is the lead's choice on that review, told to Norman, not asked. Norman confirmed
  the 0.1 A part on the same day ("Keep the 0.1 A fuse and record the
  calculation", later "Keep the fitted fuse and record the comparison"), after
  the margin calculation, its independent review and a comparison with a
  one-time chip fuse and a current-limit switch
  ([register](hardware/rev-2.0-system.md#display-fuse--19-december)). It must
  not trip in normal operation, and the units will sit in cold rooms. A trip of
  the self-resetting part on a healthy board costs that refresh or, when it
  disturbs the panel's BUSY signal, the display until the next restart; an opened
  chip fuse would be permanent. The 0.2 A part is not a fallback: at 23 °C the fault
  current at its highest resistance is barely above its trip current, so it is
  not shown to open. The first measurement on the real circuit is test T5 of the
  bring-up, before a unit runs unattended.
- **Firmware, before unattended use, not before the order.** After each
  activation read the controller's supply flag (SSD1680 HV ready detection,
  command 0x14, status 0x2F). On "not ready": stop refreshing and do not retry
  until reset (from then on every detected trip costs the display until the next
  restart), switch the controller's analog supply off, show the display
  fault on the status LED (red, two flashes every 3 s) and report over MQTT.
  A separate task.
- **Release.** The order is not held by this cause. Supervised bring-up and
  unattended use each need the [fuse tests](hardware/rev-2.0-bring-up.md#display-fuse-tests)
  on the board concerned. No unit with a panel runs unattended before them and
  before the firmware check exists.

Not covered, and stated to Norman: a fault that draws less than the fuse's trip
current (up to about 1 W in the booster path is not interrupted), a hard short of C25 that
may send the 3.3 V converter into repeated restarts, a fuse held tripped for
months (Bourns states 48 hours at rated voltage without arcing or burning and
does not intend the part for prolonged overcurrent), and the panel's logic
contacts J5.15 and J5.16, which are not behind the fuse. Evidence and the
maker's values: [register](hardware/rev-2.0-system.md#display-fuse--19-december),
[report](hardware/rev-2.0-review-fix-2026-12-18-loop.md). Reopen if a fuse trips
in normal refreshes, for a larger build, or if the panel or booster changes.

## Rev 2.0 first power on 18 December 2026

Accepted risk. Norman accepts for the two assembled prototypes that a hidden
joint defect at the 3.3 V converter's feedback (U2 pin 8, R3, R4) could cost
one prototype's processor module (U4) at first power. A lifted pin 8 can pass
the cold divider reading and let the output rise toward 5 V on that unit.
Nothing of the kind was observed. The [first-power studies](hardware/rev-2.0-system.md#first-power--290c90d)
found no replacement converter or added protection that closes this.

Scope and limits. Keep the [supplier inspection records](hardware/ordering.md#cold-inspection-records),
the [cold checks](hardware/rev-2.0-unpowered.md) on both serials and a supervised
first power. A wrong R3 or R4 reel affects both units and stays a cold check
before any power. D6 orientation, the inlet capacitors and every other FAULT
item are not part of this acceptance. It waives no check, limit or hazard and
gives no clearance to power. Reopen for a larger build, a changed converter,
divider or process, or evidence of a shared joint defect.

## Rev 2.0 display circuit by the maker's reference on 18 December 2026

Engineering decision and accepted risk, Norman. The display path is Good
Display's reference circuit for the GDEY0213B74 (specification p.29) as drawn:
3.3 V straight to the boost coil (L2) and its capacitor (C25), four-wire SPI
with a data/command line, no switch, monitor or fuse (a fuse was added on
19 December, entry above). This supersedes the
booster isolation below. The feed switch (Q2, R48, R49, C48), three-wire SPI
and the supervised-refresh firmware are removed. Evidence and the 19 published
designs compared: [system register](hardware/rev-2.0-system.md#display-circuit-by-the-makers-reference-on-18-december-2026).

Accepted for the two assembled prototypes: a boost transistor (Q1) that fails
short draws about 1.1 A through L2 and the sense resistor (R19), about 2.8 W in
a 0.5 W part by the [thermal screen](research/rev-2.0-display-protection-studies.md#booster-thermal-screen-on-8867dcd), until R19 opens or the board is
unplugged. That board's display is lost and local heat damage is not excluded.
No cause for such a failure is identified on this board and no surveyed design
guards against it. A fuse in the feed was considered and left out: its survival
of the start-up pulse cannot be verified without an oscilloscope. Keep the cold
check for a shorted Q1 before first power. This waives no other check or limit.
Reopen if a Q1 fails on a board, for a larger or unattended build, or if the
panel or its reference circuit changes.

## Rev 2.0 display booster isolation on 18 December 2026

Superseded the same day by the entry above. Norman approved the [four-part switch](hardware/rev-2.0-system.md#display-booster-switch)
and three-wire SPI. Preserve the panel logic supply and isolate the booster
during idle and most of startup. Keep the existing supervisor independent.
This does not accept sustained heating during a failed refresh. Revisit if
the panel needs earlier power, charging upsets the rail or an incompatible
image could boot. Only the switched Rev 2.0 is intended for assembly.

## Rev 2.0 pressure sensor mask on 18 December 2026

Retain the 2.30 mm opening around the pressure sensor (U8) on both prototypes.
Close the drawing difference under the [footprint policy](hardware/review-policy.md#footprint-review).
[Bosch section 8.2](../hardware/rev-2.0/build/reference/BMP581.pdf#page=69)
recommends keeping mask clear of the body. The extra 0.05 mm per edge
improves that margin without changing the ten lands, prints or connections.
The [existing comparison](hardware/rev-2.0-system.md#pressure-sensor-assembly-margin)
accounts for solder spreading onto the narrow trace exits. The earlier height
acceptance still applies. [Check actual lateral clearance](hardware/ordering.md#pressure-sensor-clearance)
before committing funds. Reopen for a changed part, artwork, process or evidence
that the body could touch the mask or the joints could be starved.

## Rev 2.0 USB socket footprint on 18 December 2026

Keep the USB-C socket (J1) footprint for the two prototypes. Maker nominal values
and midpoints are defaults under the [footprint policy](hardware/review-policy.md#footprint-review).
The four shell anchors retain 1.00 mm lands around 0.60 mm slots. This gives
[JLCPCB's 0.20 mm ring](https://jlcpcb.com/blog/key-notes-on-pcb-via-design) instead of
0.15 mm without changing the openings for the legs. The rear slots retain their
0.03 mm offset within the drawing tolerance to preserve clearance to the sensor
enable trace. The [contacts and peg holes](hardware/footprints.md#lands-by-the-makers-drawings-2026-12-11)
follow HRO. Keep the exposed copper for soldering. Close only the drawing
difference. Recheck if the part or process changes or seating or solder evidence
implicates the footprint.

## Rev 2.0 software restart on 17 December 2026

After identifying Rev 2, park the switched signals before disabling their
supplies. Register a shutdown handler before source qualification. A CPU
restart can leave GPIO and microphone clocks active. The previous heater
callback covered only active conditioning. A startup change alone would
leave the loads active across boot and through a failed identity check.

On the first forced shutdown, drive both microphone clocks low before
dropping sensor power. Preserve the existing bus and serial isolation,
conditioning timer, retained supply history and legacy pin map. See the
[sequence tests](../firmware/test/host/test_board.cpp). Recheck on changes
to the chip, GPIO mux, handler set or boot images. A blocked handler,
panic or independent loss of power can still bypass the intended sequence.

## Rev 2.0 supply recovery on 17 December 2026

A recognized brownout with a retained USB-C or dedicated charger withdrawal
marker restricts startup immediately. A failed retry previously left the same
marker in place and could start the loads repeatedly. A withdrawal between
two brownouts could also overwrite the first warning. The same marker can
mean the supply failed before the retry began. In that case we give up one
retry and require a supply check and full disconnection. Ordinary software
restart still allows the five-second qualification. See
[recovery tests](../firmware/test/host/test_source_current.cpp).

This depends on reset classification and compatible retained storage. Revisit
if the reset handling or storage layout changes. A lost marker, a hardware
latch and supply collapse before the write need separate electrical checks.

## Rev 2.0 prototype quantity on 17 December 2026

Norman reduced the next build from five assembled units to **two** to limit
assembly costs at risk after extensive design changes. Keep the planned five
PCBs and leave three bare. No later assembly or purchase is authorized.
Review both units for shared failures. Prior risk acceptances retain their
original limits and conditions. Recheck them if the smaller run changes the
process or parts. Obtain a fresh quote before relying on any cost comparison.

## Rev 2.0 humidity sensor assembly on 17 December 2026

Norman accepts the unverified 50–75 µm body clearance for the five SHT45
temperature and humidity sensors (U5). Keep the four 0.50 × 0.30 mm prints,
current mask, bare centre and 0.10 mm foil. [Both earlier boards](hardware/rev-2.0-system.md#humidity-sensor-assembly--3733ccf)
returned readings. The design files match at the lands and paste openings,
but the Rev 1.0 production stencil is unknown. Those results cannot establish
paste volume or finished clearance with the Rev 2.0 stencil.
Weak hidden joints could interrupt readings and gas compensation across
all five boards and would be difficult to repair at home. Carry U5's part
of HEIGHT as a [pre-order check](hardware/ordering.md#humidity-sensor-pre-order-check).
Reopen for adverse evidence, changed parts, geometry, process or a larger
batch. Electrical and reset risks remain separate.

## Rev 2.0 pressure sensor assembly on 17 December 2026

Norman accepts the remaining uncertainty in finished solder height and body
clearance for five BMP581 pressure sensors (U8) on Rev 2.0. Keep the current
2.30 mm common mask opening, ten 0.300 × 0.325 mm prints and 0.10 mm foil.
[Volume estimates](hardware/rev-2.0-system.md#pressure-sensor-assembly-margin)
cannot prove either height. Weak hidden joints could affect all five and
are difficult to repair at home. Keep the [pre-order check](hardware/ordering.md#pressure-sensor-clearance).
Reopen for adverse evidence, a changed part, geometry, process or larger batch.
This covers uncertainty only. Bosch limits, lateral registration and the
drawing discrepancy remain separate. No other sensor or order is approved.

## Rev 2.0 gas sensor assembly on 17 December 2026

Norman accepts the residual soldering uncertainty for the five prototypes
with the SGP41 gas sensor (U7), current mask and enlarged paste openings
on 0.10 mm foil. [Nominal paste volume](hardware/rev-2.0-system.md#gas-sensor-joint-check--8a52be1)
matches the 0.125 mm reference closely. Transfer and the required 50–75 µm
finished gap remain unverified. Weak hidden joints could affect all five.
Keep the design and [revisit before ordering](hardware/ordering.md#gas-sensor-pre-order-check).
Asking JLCPCB is optional. Reopen for contrary evidence, a changed part,
footprint, assembly process or larger batch. This covers U7PRINT and only
U7's part of HEIGHT. Other sensors and electrical faults remain separate.

## Rev 2.0 unpowered charger sensing on 16 December 2026

Norman accepts the [unpowered GPIO1 exposure](hardware/rev-2.0-system.md#usb-source-and-recovery-checks)
for five prototypes with the existing 100 kΩ sensing arms, 100 nF filter and
470 Ω / 150 Ω feedback path. Keep the circuit. The available steady current
is small, but Espressif gives no verified off-state injection allowance here.
Local pin damage remains possible during attachment, rail loss or a latched fault.
This covers only that pin exposure. Powered classification, source overload,
USB transients and recovery remain separate. Revisit on circuit or processor
changes, anomalous readings, damage, new device limits or a larger batch.

## Rev 2.0 CO₂ sensor stencil on 16 December 2026

Use [two equal-area offset openings](hardware/rev-2.0-system.md#assembly-margins-at-the-sensor-island)
beside the SCD41 relief to increase paste clearance while preserving copper and nominal
volume. Recheck if the assembler recentres or resizes either print, changes foil thickness
or cannot keep solder and flux clear. This decision covers geometry only.

## Rev 2.0 microphone data on 16 December 2026

Norman accepts the [digital level uncertainty](hardware/rev-2.0-system.md#microphone-data-damping)
for five prototypes. Keep the ICS-43434 microphone (U11) and ESP32-C6 (U4)
without an active receiver. Both nominal worst-case margins are −330 mV.
Sound readings could be unreliable on every board. Similar builds work, but
no ClimaSense board has been measured. Use 100 Ω at the microphone to damp
reflections on the 113 mm data path. It cannot restore voltage margins.

Test both rates on each board with quiet and repeatable sound. Disable capture
on failure. Revisit for errors, a changed part, supply or route, or a larger batch.
This acceptance excludes clock timing, unpowered operation, assembly and port fit.

## Rev 2.0 reset pull on 15 December 2026

Under delegated engineering authority, [exchange sensor data and display BUSY](images/rev-2.0/sensor-reset.svg)
at the processor. GPIO6 can enable a pull before software runs. The panel shares
main power and already needs a pull-up. GPIO11 has no documented reset pull.
Use standard I²C on Rev 2 only. No new parts or eFuse changes. The 100 kHz first
named here gave way to a 275 kHz request with 2.2 kΩ pull-ups
([status](hardware/current-status.md)); 100 kHz remains an option for a
later firmware; nothing falls back to it today.
Revisit for changed reset defaults, external JTAG, controller use or panel pull load.
Verify R22 and every image before boot. See the [register](hardware/rev-2.0-system.md#shared-sensor-bus).

## Rev 2.0 series USB input capacitors on 15 December 2026

Norman approved the [pictured layout and local reroute](images/rev-2.0/usb-input-routed.svg).
Keep damping and use separate series pairs before the input breaker. Two extra
placements interrupt the sustained fault path from any one shorted capacitor.
Revisit for changed parts, flex, source or contact assumptions. This does not accept
USB-C transients, excess fault capacitance, a short across a pair or repeated pulse stress.
See the [register](hardware/rev-2.0-system.md#usb-input-fault-protection).

## Rev 2.0 display cable acceptance on 15 December 2026

Norman accepts the [mating risk](hardware/rev-2.0-system.md#display-cable-fit) for all five
GDEY0213B74 panels with Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF (J5). The fingers are narrower
than recommended and thickness ranges only partly overlap. Intermittent or absent display
contact may require a board revision. Keep this pair because the alternatives checked
also miss the drawn width. This covers FLEX mating uncertainty only. Keep solder, assembly
and fold checks. Reopen on a part, drawing or geometry change, damage, binding or actual failures.

## Rev 2.0 button, cable and power follow-up on 15 December 2026

The [hardware follow-up](research/rev-2.0-hardware-followup.md) records the calculations and limits. Use the approved peg-free Alps SKRTLBE010 pair 0.07 mm farther inward, full lands and a reinforced case tab. Revisit on a switch substitution, an assembly change or a failed travel check. Model a free tail bend that preserves the stiffener. Do not infer contact compatibility from this model.

Require consistent single-contact USB readings and reject ambiguous voltage bands. Request optional load shutdown if the display activation cannot be safely completed. These changes neither isolate the panel nor extend the agreed USB risks. Revisit on divider, ADC, panel, power or cable changes. The design is still on hold.

## Firmware corrections after the 15 December 2026 pre-order review

Development choices for the [open causes](hardware/rev-2.0-preorder-evidence-2026-12-15.md#disposition-by-root-cause).
No change to the USB operating agreement, order hold or accepted risks.

- REC and ID. Permit one recovery attempt after withdrawal with fresh eligible readings
  for the existing five-second observation window. A gap over 30 ms breaks continuity
  at the nominal 10 ms poll rate. Preserve the charger class and host veto. A repeated
  loss locks out. A valid first installation records the revision in NVS. Confirm the
  physical ID before enrollment because an open resistor can look like a legacy board.
  Revisit after reset tests, flash stalls, storage migration or bootloader changes.
- GAS and OFF. Use the [gas sensor conditioning defaults and ten-second ceiling](https://sensirion.com/en/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf#page=9).
  Target the transition one sampling interval early. Reserve half that interval for
  a separate software timer to isolate the rail if the transition fails. Stop normal
  rail cycling on a failed clock or bus release. Verify timer latency, pin states and
  supply decay separately. No software timer guarantees cutoff during a processor stall.
- CAL. Keep the default periodic CO₂ schedule. For single shots faster than the
  [five-minute calibration reference](hardware/rev-2.0-preorder-evidence-2026-12-15.md#decision-audit),
  require volatile automatic calibration off and read it back. Revisit if long-term
  accuracy requires calibration in fast mode or the sensor changes.
- REFRESH. Enforce the panel's five-partial limit and schedule static maintenance
  one maximum refresh interval before 24 hours. Recheck the higher frequency of full
  refreshes against the display power budget and actual optical performance.
- FIRST. Keep first power blocked pending qualified screening across the protected
  input and converter feedback path. See the [unpowered checks](hardware/rev-2.0-bring-up.md).

## Rev 2.0 shutdown and reset on 2026-12-15

Engineering choice for the development board. Use a Schottky bypass (D6)
around the main converter and a 3.08 V supervisor (U16) to drive EN.
The precise 470 Ω and 150 Ω feedback resistors drain leakage while preserving
the original ratio. Reuse C7 at the supervisor supply. This adds two
placements and about 5.33 mA of divider draw. The [study](research/rev-2.0-recovery.md)
supports ordinary indoor outages. Revisit for hotter use, different loads,
changes to supply tolerance, unexpected resets or failed restarts.
The circuit cannot clear a latched protection fault. No new risk acceptance.

## Rev 2.0 USB suspend and downgrade risks on 2026-12-15

Norman accepts two residual risks for personal use under these limits.

- Use a computer only for active programming. Disconnect after flashing and
  before sleep. Even an awake host may selectively suspend the port. The
  processor alone likely exceeds the 2.5 mA default-power suspend allowance.
- Run from a dedicated fixed-output charger meeting the existing board and
  radar requirements. Avoid multiport chargers that redistribute power.
  If the source reduces its advertised current, the board may exceed the new
  limit for longer than 60 ms and the source may cut power or reset the board.

These limits reduce exposure. The [USB study](research/rev-2.0-usb-input.md#grant-withdrawal-and-firmware-compatibility)
does not establish compliance. Revisit for unattended computer use, variable
supplies, observed resets or new current and timing evidence. This acceptance
does not cover input transients, fault protection, outage recovery or display peaks.

## Rev 2.0 display and radar power on 2026-12-15

Norman approved full operation including live refresh on 1.5 A USB-C only
with no radar installed. Either radar requires a 3 A USB-C advertisement or
the dedicated 5 V / 2 A USB-A override. Default USB host operation stays
programming-only. Keep the CO2 measurement schedule unchanged.

The [budget](research/rev-2.0-fuse-budget.md) estimates 1.30 A without radar
and 1.50 to 1.60 A with radar at 4.25 V in the 500 mA panel example.
The panel peak is unknown. Stopping CO2 measurement alone still leaves
1.534 A with the 3.3 V radar at 3.868 V in that example.

The 3.3 V radar shares sensor enable. Reserve radar power until the operator
confirms empty J6, and block the separate 5 V radar command while so configured.
A 1.5 A source can run setup without powering the display or switched loads.
Revisit for a changed panel, radar, measured peak or supply behavior. This
requirement does not certify the load estimates, breaker or response time.

## Rev 2.0 USB power redesign on 2026-12-15

Norman authorized developing a protected USB input and coordinated load control following
[the review](hardware/rev-2.0-preorder-check-2026-12-14.md). Preserve ordinary host programming,
sensors, display and both radar choices. This reopens the direct VBUS decision of 13 December
because input capacitance exceeds the attachment limit and simultaneous demand can exceed
a host grant. Norman approved the [placement](research/rev-2.0-usb-input.md) subject to engineering
verification. Keep CC sensing. The [one-pin study](research/rev-2.0-usb-detection.md)
did not establish reliable automatic charger detection. Norman accepted a dedicated
5 V / 2 A USB-A mode with automatic recovery and manual clearing. A sleeping host
can go undetected. Disable the mode before moving to another source. Revisit if the
supply changes or reset history proves unreliable. The [fuse sizing](research/rev-2.0-fuse-budget.md)
is provisional and does not increase the available source current.
Revisit the circuit if source detection, load shedding, inrush, recovery or fit cannot be proven.
No waiver of those risks or approval to order.

The 15 December development layout uses a latching TPS259474L (U15), 1.65 kΩ
current setting and power-good control of the main converter. Firmware recovery
after an outage cannot clear a persistent hardware overload. The display reset and
busy spans and CC2 via changed with approval. The bracket post and rear support
moved to clear D5. Norman approved the local reroute and four added placements.
After the interruption screen exceeded the breaker limit, Norman approved
a 4.7 µF direct bypass (C42), two parallel pulse-rated 1 Ω resistors feeding
2.2 µF (R45, R46 and C45), and centring the protected trace between C42 and
the timing capacitor (C43). Two 196 kΩ resistors
in series (R44 and R34) preserve the original 392 kΩ enable resistance with
verified supplier footprints. The [plug-in study](research/rev-2.0-fuse-budget.md#damping-branch-and-repeat-verification)
supersedes the direct-capacitor estimate. Recheck it after any changes to input
parts, loop routing or source assumptions. Repeated attachment remains unproven.

### Rev 2.0 USB-A connection risk accepted on 2026-12-15

Norman accepts the residual risk of live USB-A insertion for this hobby build.
Keep the existing input protection switch (U15) beside the USB socket (J1).
For normal use connect the cable with the dedicated 5 V, 2 A or stronger
USB-A charger unpowered, then energize the charger. Leave it connected through
outages. Prefer USB-C for programming. The USB-A override remains off for hosts.

An already live cable can make and break contact while the input capacitors
charge. The [breaker input study](research/rev-2.0-fuse-budget.md#breaker-input-tap)
shows possible stress beyond the chip's limit. Damage could affect any board.
No failure rate or immunity is established. This handling precaution suits a
fixed wall installation and avoids another redesign. Revisit for routine live
connection, a different input circuit or evidence of damage. This acceptance
does not cover faults, source overload, USB-C transients or failed recovery
after an outage and grants no order clearance.

## Recording consequential decisions

Keep entries brief. For a new or changed decision, record the date, revision and scope,
then use the following fields. Separate mixed decisions into individually checkable claims.

- **Type and decision** — Product requirement, engineering decision or accepted risk.
- **Reason and evidence** — Why this choice was made. Link the exact drawing, calculation,
  test or review evidence. Mark any unverified assumption explicitly.
- **Depends on** — Components, loads, tolerances, supported configurations or process limits.
- **Revisit if** — Name the specific changes or new evidence that would invalidate the conclusion.

For accepted risks include the failure, consequences, limits of acceptance and Norman's
explicit approval. Link a replacement to the entry it supersedes. Preserve the original
record. Apply the [review policy](hardware/review-policy.md) to older entries as they come
up for review, without inventing missing evidence or retroactive approvals.

## Rev 2.0 converter inductor land pitch

2026-12-15 · [Full pre-order evidence](hardware/rev-2.0-preorder-evidence-2026-12-14.md#what-changed-in-round-one) · 68843e9

- **Type and decision** — Engineering correction. Reverse the [13 December reading](#revision-20-a-usb-input-like-espressifs-devkit) of the main inductor (L1) dimensions. Keep the XAL4020-222MEC at the same centre, its lands 2.37 mm apart centre to centre and the ordinary placement comparison. Remove its special 0.48 mm allowance.
- **Reason and evidence** — [Coilcraft 806-4, 25 Feb 2026, p4](https://www.coilcraft.com/getmedia/6adcb47d-8b55-416c-976e-1e22e0d2848c/xal4000.pdf#page=4) dimensions the two centres. Treating the dimension as a gap gave 3.35 mm pitch and 0.42 mm nominal axial contact. The corrected 1.39 mm gap gives 0.82 mm. The projected supplier offset drops from 0.4751 to 0.0149 mm per land. Both patterns have zero mean offset.
- **Depends on** — This drawing, the symmetric underside geometry and the measured copper. Solder quality and actual placement remain unmeasured.
- **Revisit if** — The component, drawing, library centres, supplier model, switch path or order preview changes.

## Rev 2.0 humidity sensor copper clearance

2026-12-15 · [Copper and offset comparison](hardware/rev-2.0-preorder-evidence-2026-12-14.md#what-changed-in-round-one) · c415074

- **Type and decision** — Engineering correction. Constrain the router at the humidity sensor (U5) and shorten the supply turn. Preserve its four lands, bus and placement.
- **Reason and evidence** — Sensirion SHT4x v7.3 pp15–16, figures 15 and 17, excludes other copper under the body. At the 1.60 mm maximum, the supply entered the corner by 0.029 mm and ground was tangent. The nearest straight traces clear by 0.100 mm and the supply diagonal clears by 0.112 mm.
- **Depends on** — Maximum body at nominal centre and the actual filled board. Placement offset and rotation can consume this gap. The sensitivity sweep is not a production guarantee.
- **Revisit if** — Sensor size, pads, routing grid, placement or manufacturing accuracy changes.

## Project (decided 2026-11-20)

| Topic | Decision | Notes |
| --- | --- | --- |
| Licence | **MIT for the whole repository: firmware, KiCad design and docs** ([`LICENSE`](../LICENSE)) | Permissive: anyone may use, change, manufacture and sell it, including in closed products, if they keep the copyright notice; no warranty. Copyleft (GPL-3.0 for the firmware, CERN-OHL-S for the hardware) was considered and not chosen. Third-party code keeps its own licence (Sensirion's Gas Index Algorithm: BSD-3-Clause, in its `vendor/` folder). Chosen before making the repository public. |
| Visibility | **Public on GitHub** (since 2026-11-20) | Checked first: no secrets or personal data in the history, no third-party files that may not be redistributed. The signing key stays in the repository secret, which fork pull requests never get; only people with write access can release. Benefits: unlimited Actions minutes, release downloads without a login (for automatic updates later), tag rulesets. |
| Hardware checks | **Local only, run by hand; no GitHub Actions check for the hardware** (decided 2026-11-22, Norman) | Routing and board checks need KiCad, which the project does not install in CI. Before anything is ordered, a full route from scratch (`gen_pcb.py` without `--keep`) and `check_pcb.py --require-routed` must pass on the local machine. |
| Hardware revisions | **One folder per revision: `hardware/rev-1.0/`, `hardware/rev-2.0/`** (decided 2026-11-22) | Each is a complete KiCad project with its own copy of the generator scripts, so work on a new revision cannot change one that has been ordered. A revision is frozen once its boards are ordered (1.0: 2026-11-20). The firmware stays one code base for all revisions. |

## Revision 1.0 hardware (decided 2026-11-19)

| Topic | Decision | Notes |
| --- | --- | --- |
| MCU | **ESP32-C6-WROOM-1-N8** (JLCPCB C5366877) | Wi-Fi 6 (2.4 GHz), BLE 5, Thread/Zigbee. Chosen over the ESP32-C5 "for now" because the C5 modules were out of stock at JLCPCB. 5 GHz stays a wish — revisit if the C5 becomes easy to source. |
| Temperature + humidity | **Sensirion SHT45** (C5221601) | |
| CO2 | **Sensirion SCD41** (C3659294) | |
| VOC + NOx | **Sensirion SGP41** (C3659325) | |
| Barometric pressure | **Bosch BMP580** (C22391138) | |
| Ambient light, microphone | **Not in revision 1.0** | Deferred; no footprints planned for now. |
| Extras | **RGB status LED, Qwiic connector** | The Qwiic connector has its own I2C bus and its own switchable, current-limited supply (decided 2026-11-19): it was either that or removing it, so that nothing plugged in can disturb the on-board sensors. |
| Buttons | **Two**: combined BOOT/user button, and RESET | BOOT/user is reachable from outside the enclosure (long press → Wi-Fi setup portal); RESET is board-only. |
| Programming | **Native USB** of the ESP32-C6 via the USB-C port; OTA over Wi-Fi once deployed | No USB-UART bridge. BOOT + RESET always recovers the board over USB. |
| Debug access | **UART0 on three unpopulated header holes, a five-hole header on the sensor side, four supply test pads** | Decided 2026-11-20, replacing "none beyond USB" of the day before. The first boards may not work, and with USB as the only access a dead USB port would have meant no way to flash them or read a boot message. The sensor header lets another microcontroller use the sensors if the ESP32 side fails. Nothing is populated, so the parts list is unchanged. A Tag-Connect footprint stays dropped. Details in [`hardware/schematic.md`](hardware/schematic.md). |
| Power | **USB-C only** | Battery is a possible separate later variant. |
| Quantity | **At least 5 boards**; the first order assembles 2 of 5 | Decided 2026-11-20: the first two boards prove the design before the rest is built. Revision 2.0: [assemble two of five](#rev-20-prototype-quantity-on-17-december-2026), superseding the five-assembly plan of 2026-12-04, after a check of the design before the order ([`hardware/rev-2.0-preorder-check.md`](hardware/rev-2.0-preorder-check.md)). |
| Assembly | Full PCBA at JLCPCB | No hand soldering. |
| Enclosure | **Deferred**; a 3D-printed case is expected later | The device hangs on a wall in landscape, USB cable down, components facing the room (decided 2026-11-19; an earlier note said it lies flat). |
| Desk use | **An easel that hangs in the case's two keyholes** (Norman, 2026-12-06), for the revision 2.0 case; the wall stays the usual place. Drawn, not printed: [`hardware/rev-2.0-case.md`](hardware/rev-2.0-case.md#desk-easel) | The case stays as it is and keeps its orientation (landscape, USB down), so the heat still rises away from the SHT45 and the firmware needs no change. Not chosen: a cradle the case drops into (its ledges sit at the bottom wall's vents, and a pull on the cable lifts the case out), a second back shell with a foot (a unit is then for the desk or for the wall, and the foot does not print flat with the back plate). Ruled out: a fold-out leg (the case would rest on its bottom edge, where the plug is), standing on a short end (cable from the side, new screens, and with the sensors up the electronics' heat rises into them). |
| Board | **75 × 34 mm, landscape, 2 layers**, routed | ESP32 at the left end with the antenna at the edge, then USB (on the bottom edge) and power, then the sensors at the right end behind a milled slot. See [`hardware/layout.md`](hardware/layout.md). |
| Mounting | **Four M3 holes in the corners** | |
| Routing | **By script**, checked with KiCad's rule check | |
| Revision naming | **Numeric: 1.0** for the first board, printed on it as **"Rev 1.0"** | Numeric decided 2026-11-19, replacing the letter "A". "Rev" rather than "v" on the silkscreen (2026-11-20), so that the number is not taken for a firmware version. **The first number** changes when the firmware has to know about the change: a different pin map, a part that needs a different driver or address, anything that needs different code. **The second number** changes for a re-spin the firmware cannot tell apart from its predecessor: layout, routing, silkscreen, a part swapped for an equivalent one. A number is used up once boards carrying it have been ordered; changes before that do not count. File names carry the bare number (`climasense-1.0-…`). |
| Sensor arrangement | **SCD41 and SGP41 at the top of the sensor side, SHT45 below them**, on a tongue at the right edge | On a wall, heat rises: the two warm sensors sit at the top so their heat leaves upwards, and nothing is underneath the SHT45. The BMP580 sits lower still, but 17 mm to the left, and gives off practically no heat. (Corrected 2026-11-20: this row used to call the SHT45 the lowest sensor.) |

The BME680 from the breadboard prototypes is dropped.

### Revision 2.0, from the pre-order check (decided 2026-12-04)

Norman's decision for that check: what it finds wrong it fixes on `main`, also where that adds a part or changes a net. Decided in it:

| Topic | Decision | Notes |
| --- | --- | --- |
| Lands, mask and paste of leadless parts | **The maker's recommendation, from every document the maker has**, not only the datasheet figure | Revision 1.0's BMP580 lands came from the datasheet figure while Bosch's mounting instruction asked for more; a later Bosch datasheet for the same package adds "no solder mask under the sensor". A deviation is a finding, never minor. |
| BMP580 solder mask | **None under the part**: one window of 2.2 × 2.2 mm | Bosch, BMP581 datasheet rev 1.13, section 8.2 and figure 32. All copper that joins two lands lies outside the window. |
| Protection at the USB input | **A protection switch between VBUS and `+5V`, and nothing else** (2026-12-06, Norman): U10, TI TPS25200 (C128401), with R23 for its current limit (next row), R24 = 300 kΩ from VBUS to its enable pin and C29 = 1 µF / 50 V at its input. The fuse F1 and the 2512 series resistor of 2026-12-05 are gone | One part does what three did, and what they could not: it holds `+5V` at 5.4 V (5.55 V at most) with up to 7.6 V at the connector, switches off above that within a microsecond and stands 20 V (a fast jump at the input gets through for microseconds: "Capacitance behind the protection switch"); it limits the current (next row), answers a short in 3.5 µs and switches off when it gets hot; it raises `+5V` in 2 ms, so a cable plugged in live meets 1 µF and not the rail. It costs 30 to 50 mV at the board's 0.5 A peaks (60 mΩ, 99 mΩ at most) where the resistor cost 0.5 V. TI's datasheet (SLVSCJ0F, section 8.1) names the live cable as the case it is made for and says no other protection is needed in front of it. An extended part at JLCPCB. Chosen from the datasheet; not run on a board. |
| Current limit of the protection switch | **From a power budget: R23 = 71.5 kΩ (C43534), 1.23 to 1.50 A** (2026-12-08, Norman; since 2026-12-09 60.4 kΩ, C25911, 1.47 to 1.75 A, with the radar's budget of 1.2 A: "Revision 2.0: radar presence sensor"; noted 2026-12-12, pre-order check). Budget on `+5V`: the board's own worst case 0.8 A (its datasheet sum is 0.65 to 0.69 A; the rest is headroom for later firmware, parts above their typical values and ageing) and 0.2 A for the Qwiic connector, 1.0 A; U10's lowest limit at least 1.2 times that ([`hardware/rev-2.0.md`](hardware/rev-2.0.md), "Power budget"). The `+5V` feed to U3 is drawn by hand at 0.4 mm, so that R23 alone can raise the limit later, up to 45.3 kΩ | TI's equations (SLVSCJ0F, (1)) with the resistor's 1 % and 100 ppm/K over 0 to 85 °C give 1.23 to 1.50 A, 1.36 A typical; 73.2 kΩ, the next E96 value, would give 1.198 A at the least. At 1.50 A the 0.4 mm feed to U3 rises 16 K by IPC-2152 (figure 5-2, still air, no planes; 42 K at 2.33 A), under the 45 K that keeps it at 85 °C in 40 °C air; in a sustained fault just under the limit a heat model of this board's copper (40 °C air, open or with the panel over the board) puts U10's junction at 63 to 70 °C and C29 (X5R, 85 °C) at 54 to 63 °C, so C29 stays X5R. **Weighed and set aside:** 100 kΩ (0.87 to 1.08 A), the value until 2026-12-08, which left the Qwiic connector 0.18 A over the board's own worst moment and no headroom; 80.6 kΩ (1.08 to 1.33 A), set for a few hours on 2026-12-08 from a budget of 0.9 A, with the board's own 0.7 A and no headroom; 45.3 kΩ (1.97 to 2.33 A), the highest resistance whose lowest limit covers everything on `+5V` at its own rating at once (1.94 A at 4.40 V at the connector): that sum cannot occur for long (the two linear regulators cannot hold 0.5 A each by their heat), a fault could then pass 2.33 A, and C29 would reach 87 to 90 °C under the panel, above its X5R rating. What the limit does not do: keep the board within what the source offers (a PC's USB 2.0 port gives 500 mA); that is the firmware's ("Power budget"). Not run on a board. |
| Reading the USB-C source's current | **CC1 and CC2 each through 100 kΩ (R26, R27) to one node with 100 nF (C32), read by IO1's ADC (ADC1 channel 1); `SENS_EN` moves to IO8, whose 10 kΩ R8 holds it high; R5 goes** (2026-12-08, Norman; since 2026-12-09 `SENS_EN` is on IO10 with R21 as its pull-down and IO8 is the panel's reset with R8: "Sensor rail" below; noted 2026-12-12, pre-order check) | The power budget (previous row) is above what a PC's USB 2.0 port gives (500 mA), and the protection switch's limit does not protect the source: the firmware has to know what the source offers. A Type-C source advertises it by its pull-up on the CC line (USB's default, 1.5 A, 3.0 A). The node shows 0.512 of the active CC line's voltage (0.507 to 0.517 with 1 % parts); with the ADC's ±12 mV the three classes stay apart at 0.338 and 0.630 V, the specification's 0.66 and 1.23 V at the node (USB Type-C R2.0, table 4-36). The two branches load each Rd with 205 kΩ: 5.1 kΩ reads as 4.98 kΩ, inside the 5.1 kΩ ± 10 % a sink needs to read the offer (table 4-25). IO8 is a strapping pin that must be high for download mode; R8 kept it high before and keeps `SENS_EN` high now, so the sensors are on in reset as before. USB's default (500 mA, 900 mA or 1.5 A) cannot be told apart, so the firmware takes it as 500 mA. Routed: full run, every counted seed clean. Not run on a board; nothing in the firmware reads it yet (`board::PinMap::cc_sense`). |
| Capacitance behind the USB connector | **1 µF at plug-in** (2026-12-06): C29 at the switch's input. The rail's 32.2 µF (about 15.6 µF at 5 V) are charged behind the switch in about 2 ms (typical; TI gives no shortest time), with about 49 mA, up to about 60 mA, under USB's one unit load (corrected 2026-12-12, pre-order check: was "24 µF (12 µF at 5 V) ... with about 30 mA"; the switch stays off about 3 ms first). Since C36 (2026-12-13) the rail holds 54.2 µF nominal, about 26 µF at 5 V: TI's typical ramp of 1.95 V/ms charges it with about 106 mA at its start and about 50 mA at its end, no longer under one unit load throughout (pre-order check, delta run, 2026-12-13) | USB allows 10 µF. Until 2026-12-06 the whole rail was behind the connector, as on revision 1.0 (48 µC at plug-in against USB's 50 µC). |
| Capacitance behind the protection switch | **C1, the buck converter's input capacitor, is 22 µF instead of 10 µF** (2026-12-06, Norman: as the datasheet has it), the part of C2 on the same footprint: 24 µF nominal on `+5V` (32.2 µF since C3 became 10 µF on 2026-12-08, about 15.6 µF at 5 V; noted 2026-12-12, pre-order check) | TI's typical circuit draws 22 µF at the switch's output; it requires none. The datasheet gives no time for the switch's clamp, and the capacitance behind it sets how far a fast rise at the input gets through (TI's figure 8-3, a step from 5 V to 15 V at 1 V/µs: about 8.4 V with 10 µF, 7 V with 20 µF, 6 V with 47 µF, for microseconds). With 12 µF left at 5 V this rail would see about 7 to 8 V, above the regulators' absolute maximum of 6.0 V; 10 µF more does not close that, it narrows it. At plug-in the switch is off, so this concerns a source that jumps while the board runs and a contact that bounces just after start. A separate capacitor at the switch's pin was not added: the place beside it is taken, and TI asks for closeness at the input capacitor only. **Since 2026-12-13** a third capacitor is on the rail, C36 (22 µF) behind R31 (0.5 Ω), for the contact that bounces while the board runs: "Revision 2.0: a damped capacitor on +5V". |
| The protection switch's ground lands | **Copper-defined: the centre land and the ground pin of U10 are kept out of the ground pour** (2026-12-06, Norman: if that is what TI wants) | TI's package drawing prefers lands whose own copper edge sets the solderable area; a land lying in a pour has none. TI's layout example for the part draws the pad in a ground area all the same, and its application note calls both styles acceptable: with 36 mW in the chip, heat gives no reason for the pour. Ground reaches the lands by two tracks. Found by the independent review ([`hardware/footprints.md`](hardware/footprints.md)). |
| No fuse | **None** (2026-12-06, Norman: one protection part, as a product would have it) | The switch limits the current and is recognised under UL 2367 as that protection by itself. **Not covered:** the switch failing shorted together with a short on the board; a cable plugged in live from a source that already delivers 20 V (the ring passes the input's rating; a USB source gives 5 V to a device that asks for nothing more, as this one does). Since 2026-12-08 U1 sits behind the switch too (next row). |
| Supply pin of the USB protection part U1 | **On `+5V`, behind the switch U10** (2026-12-08, Norman, after the independent review's C2) | The part is made for a 5 V rail (stand-off 5.25 V, breakdown from 6 V, ST DS4260 table 2): on VBUS a source that delivers more than about 6 V for long would have driven it past its ratings while everything behind the switch survived (corrected 2026-12-12, pre-order check: was "would have destroyed it"; ST gives no figure for a held overvoltage). On `+5V` it sees only the switch's output, held at 5.25 to 5.55 V. What it gives up: on VBUS its clamp also cut the ring of a cable plugged in live before the switch's input; the bound for that ring (15 V against the input's 20 V, [`hardware/rev-2.0.md`](hardware/rev-2.0.md), open point 6) was already calculated without it. ST asks for a short track from the supply to the pin (section 2.3) and draws a 100 nF capacitor at it (figure 17): C33, 100 nF, since 2026-12-08 (Norman), its +5V pad on the pin's stub 0.5 mm above the land; until then the nearest was C1 (22 µF), about 6 mm of track away (C29, 19 mm, while the pin was on VBUS). To make room VBUS's via moved from 31.3 / 18.4 to the end of its left run at 30.1 / 19.0. With the switch off, the part's own Transil between the pin and ground still takes a discharge, and nothing drives the data lines then. On VBUS until 2026-12-08, as on revision 1.0: moving it was set aside on 2026-12-06 because its via lay between two display lines on the bottom layer; since the module's pins were re-assigned on 2026-12-07 the bottom layer there is free. |
| Copper and parts at the long edges | **Pours 1.0 mm from the two long edges; C10 and the display's seven 1 µF capacitors further in** (2026-12-05, Norman) | JLCPCB attaches its assembly rails there and joined revision 1.0's by a V-cut, which was snapped by hand. The order's remark asks for tabs but cannot demand them. A V-cut wants copper 0.4 mm from its line (1.0 mm recommended), and a ceramic capacitor lying across a snapped edge is bent along its length. |
| SCD41's orientation | **Turned a quarter turn clockwise against revision 1.0** (2026-12-05, Norman) | Its left and right pin rows are unconnected; turned, they face the long edges, and every wired joint is 4.6 mm or more from the edge a rail is snapped off at. C10 stands at its pins instead of at the end of 11 mm of track. The price: the island's layout round the SCD41 is no longer the one revision 1.0 proves, C9 is 11.6 mm of track from its pins instead of 3 mm, and the placement file's rotation for U6 (270) is only confirmed by JLCPCB's preview. |
| SCL from the module | **Drawn by hand** (`SCL_FEED`) | Left to the router, this one connection stayed open in ten of twelve seeds; with it drawn, nine of twelve route. The way is the router's own from a board that passed. |
| Test pads | **25, all on the back**: VBUS ("USB"), the panel's 1.8 V ("VDD") and the Qwiic supply ("3VQ") added (2026-12-05, Norman) | USB with the 5V pad shows the drop across the protection switch (60 mΩ, 99 mΩ at most: 6 mV per 100 mA, and it rises with temperature), a rough reading of the board's current; VDD shows whether the panel's controller is powered; the Qwiic connector is under the panel. No via and no pad lies in a label, labels stand 0.4 mm or more apart: `audit_pcb.py` fails otherwise. |
| Order files | **Read back before ordering**: `check_fab.py` compares them with the board, the placement file against JLCPCB's own footprints | The placement file is not trusted because a correction table says so. |

### Revision 2.0: microphone and light sensor (decided 2026-12-06)

Norman's decision: both go onto revision 2.0, and its order waits for them. Research, data and the placement study: [`research/microphone-and-light-sensor.md`](research/microphone-and-light-sensor.md).

| Topic | Decision | Notes |
| --- | --- | --- |
| Microphone | **TDK InvenSense ICS-43434** (C5656610), I²S, bottom port | Not PDM: the ESP32-C6 receives PDM only raw, with no filter to turn it into samples. An extended part; JLCPCB lists X-ray inspection for it. The firmware publishes sound levels, never audio. |
| The microphone's sound hole (2026-12-14) | **Kept at 0.50 mm, unplated** (Norman; closes D55 of the delta pre-order check of 2026-12-13) | 0.50 mm is JLCPCB's smallest unplated hole and TDK's "minimum 0.5 mm recommended" (ICS-43434 datasheet); with JLCPCB's tolerance (+0.13 / −0.08 mm) it may finish at 0.42 mm. TDK's AN-1003 shows no acoustic effect from the hole down to 0.25 mm, so that costs nothing in sound. 0.60 mm would always meet the datasheet's figure but leaves 0.213 mm to the ring's copper (JLCPCB's least 0.2 mm) and 0.163 mm of mask between hole and ring against 0.213 mm, the strip that keeps solder out of the port. If JLCPCB objects to the hole in its production file, 0.55 mm is acceptable acoustically |
| Light sensor | **Vishay VEML6031X00** (C3678616), address 0x29 | Chosen over the VEML6030 (the first pick the same day): an infrared channel beside the visible one, whose ratio tells daylight from lamp light; an opaque package that takes light only from the top; MSL 2a. 0.35 USD more per board. Pin 4 is ground where the VEML6030 has ADDR, so the circuit is the same. |
| Pins | **UART0 (IO16, IO17) and the BMP580's interrupt (IO0) are dropped.** The microphone's SD on IO0, on BMP_INT's track; SCK and WS on IO16 and IO17 | Neither was used. Not SD on IO16: the start-up code drives UART0's TX with its boot messages. The test pads TP12 and TP14 to TP16 go. (Since the pins were re-assigned on 2026-12-07, IO16 and IO17 are the display's DC and CS: UART0 is reachable for recovery on their test pads TP11 and TP7 with the panel unplugged, risk review of 2026-12-09.) |
| Pins, re-assigned (2026-12-07) | **Every line to the sensor island leaves the module's lower pin row:** `MIC_SCK` IO4, `MIC_SD` IO5, `MIC_WS` IO0, `SENS_EN` IO1, beside the I2C pair on IO6 / IO7. The display's RST and BUSY on IO10 / IO11, its MOSI, SCK, CS and DC on IO20, IO15, IO17, IO16, the Qwiic bus on IO19 (SDA) / IO18 (SCL), `QWIIC_EN` on IO3 (since then: `CC_SENSE` on IO1 and `SENS_EN` on IO8 from 2026-12-08; `SENS_EN` on IO10 and the display's RST on IO8 since 2026-12-09, "Sensor rail"; the radar on IO18, IO19 and IO3 since 2026-12-09; noted 2026-12-12, pre-order check) | With the clocks on the upper row they could not be routed to the island (five full runs, [`hardware/rev-2.0-mic-light-check.md`](hardware/rev-2.0-mic-light-check.md)). The six lines to the island run on the bottom layer, drawn by hand (Norman, 2026-12-07, evening); the microphone's three take pins 4, 5 and 8 in the order of their lanes. The full table: [`hardware/rev-2.0.md`](hardware/rev-2.0.md), "Pin map". |
| Under the USB connector (2026-12-07) | **On revision 2.0 the bottom layer under J1 may carry tracks:** five of the six lines to the island run there, between the shell's slots; no via, and nothing on the top layer | The rule of 2026-11-20 (both layers free) was ours, not the maker's: HRO's drawing marks no keep-out under the shell, and the shell lies only on the top layer's mask. Revision 1.0 keeps the rule. |
| Test pads of the island's lines (2026-12-07) | **Five pads on the back in the centre, right of the USB connector:** `MIC_SCK` (named BCK), `MIC_SD`, `MIC_WS`, SDA and SCL, each on its own lane of the bundle, which spreads from 0.4 to 0.8 mm round them | Norman: SDA and SCL outside the island, and pads for the new lines. The display's clock pad is already named SCK. Further right the boost converter's vias are in the way. The test pad numbers TP12, TP14 and TP15 come back for them. |
| Test pads of VSH2 and the radar's 5 V (2026-12-09) | **Two pads more on the back: `EPD_VSH2` (TP27, SH2) on a via of its line from C20 to J5 pin 5, `RADAR_5V` (TP28, R5V) on a via of its run from J6 pin 7 into C35** | Norman, after a to-scale picture ([`images/rev-2.0/testpads-vsh2-radar5v-proposal.png`](images/rev-2.0/testpads-vsh2-radar5v-proposal.png)). VSH2 was the one driving voltage without a pad; its capacitor lies under the panel. `RADAR_5V` is U13's output, which TP1 (its input) does not show: 0 V until `RADAR_EN`, lower while U13 limits, and U13's FAULT pin is not connected. J6 pin 7 shows it as well; TP28 is a flat pad for it, as TP16 and TP25 are for the serial lines. Under C20 the back carries +3V3, VGH and VGL, so TP27 does not stand below its capacitor as the other driving voltages' pads do. |
| Test pads of the radar's lines (2026-12-10) | **Three pads on the back: `RADAR_TX` (TP16, RTX), `RADAR_RX` (TP25, RRX), `RADAR_EN` (TP26, REN)** on their hand-drawn lines; TX's and RX's drops under the LD2412 moved apart from 0.4 to 1.6 mm for them | Norman: test points for the radar lines. The serial pair is how the module is brought up and its frames read; the enable shows whether the firmware switched the LD2412's 5 V. 5 V and ground need none: the module's plated pins are reachable from the back (5 V got TP28 all the same on 2026-12-09, row above). TP16 and TP25 were free. |
| Placement on the sensor island | **Variant F:** SCD41 and BMP580 stay; the SGP41 moves to about 96.3 / 9.3, 5.0 mm from the SCD41; the light sensor at about 94.8 / 2.45, its copper 1.0 mm from the top edge; the microphone at 88.8 / 28.5 with its port over the bottom wall's vent (24 mm further right since the radar, 2026-12-09: 120.3 / 9.3, 118.8 / 2.45, 112.8 / 28.5; noted 2026-12-12, pre-order check) | Variant E (light sensor top left) was chosen first and replaced the same day. The SGP41 stays at the top, above the SHT45's shelf, so the sensor arrangement above holds. The order remark gets one more stretch without tabs: the island's top edge at x 92 to 98 (90 to 98 from 2026-12-07; since the radar and the pre-order check of 2026-12-12 part of one stretch, 103 to 127). |
| Light into the case | **Through the top-wall vents at x 93.6 and 96.0 and a white 45° wedge** in the front shell, which turns ceiling light towards the sensor. No light pipe | A test with a revision 1.0 board in its case: at the bottom of the island the ceiling light is too weak. |
| SGP41 and light | **A hood in the front shell over the SGP41**: closed towards the vents, open at its left and right sides 1.5 mm above the board | Its datasheet asks for no bright light during operation. A headtorch test on a revision 1.0 board shifted `voc_raw`, mostly through heat; a part from light is not ruled out. The hood is to be tried on the revision 1.0 case first; its plastic must not outgas (PETG or ASA, aired before use). |

### Revision 2.0: BMP581 instead of BMP580 (decided 2026-12-07)

| Topic | Decision | Notes |
| --- | --- | --- |
| Pressure sensor | **Bosch BMP581** (C5362283) in place of the BMP580 (C22391138), U8 (Norman) | Bosch recommends the BMP581 or BMP585 for new designs and no longer the BMP580; the BMP581 is the more accurate of the two, with less noise and less temperature drift (the BMP585 is the waterproof part with a tube port, at the BMP580's accuracy). Same package and pin table (BST-BMP581-DS004-13, table 28, figures 29 to 31: 2.0 × 2.0 mm, 0.80 mm at most), same I2C wiring (figure 26: CSB to VDDIO, SDO high for 0x47), same chip ID 0x50, which the firmware already accepts. The footprint has followed this datasheet's landing pattern (section 8.2, figure 32) since 2026-12-04, so nothing on the board changes but the part number, the value and the silkscreen name. JLCPCB's footprint of C5362283 has the same pad positions about its origin as that of C22391138: no placement correction. An extended part, as before. The SCD43 (more accurate than the SCD41, same footprint) was not taken: JLCPCB does not stock it. Revision 1.0 keeps the BMP580. |
| Names (2026-12-08) | **Revision 2.0's symbol, footprint and 3D model are named BMP581; the firmware calls the part BMP58x** (Norman), in code (`sensors::Bmp58x`, `sensors/bmp58x.h`), in the state message (`bmp58x_temperature_c`, `bmp58x_samples`, `bmp58x_state`), in the configuration (`bmp58x`, portal and MQTT) and in the settings store (`bmp58x_on`) | One driver serves both parts: the BMP581 has the BMP580's registers, chip ID and sequences. The portal's heading names the board's own part (`board::parts()`). For the boards already running: discovery clears the three old Home Assistant topics (the old entities go, with their history), `set/config` still takes `bmp580`, and `bmp580_on` is read where `bmp58x_on` is not stored. Whatever else reads `bmp580_*` from the state message has to follow. The board's copper and order files are unchanged but for the footprint's name. Revision 1.0 and the records written before keep BMP580. |

### Revision 2.0, from the second pre-order check (decided 2026-12-07 and 08)

Under Norman's brief for that check: every finding that could stop a board or its assembly is fixed on `main`, also where that changes a net ([`hardware/rev-2.0-preorder-check-2.md`](hardware/rev-2.0-preorder-check-2.md)). Decided in it:

| Topic | Decision | Notes |
| --- | --- | --- |
| BMP581's interrupt pin | **INT (U8 pin 7) to ground**, with a 0.2 mm stub like the other nine lands | Bosch recommends connecting an unused INT to GND rather than leaving it floating (BST-BMP581-DS004-13, section 6.2), and allows it as long as the interrupt is not enabled. Pin 7 was the only one of the ten lands with no copper in the mask-free window, on the part whose joints failed on revision 1.0. **The firmware never enables the interrupt** (it writes only 0x01, 0x1D, 0x27, 0x28, 0x36, 0x37 and 0x7E; INT_CONFIG, 0x14, resets disabled and open-drain). Weighed: an isolated stub with no net (equal copper, no net change), and the firmware setting push-pull (changes nothing about the copper). |
| SCD41's lands | **Sensirion's pattern** (SCD4x datasheet 1.7, figure 4): lands 1.5 × 0.8 mm at 4.0 mm, sharp-cornered, pin 1's with its 45° chamfer (since 2026-12-08), mask 0.1 mm a side, the centre land's too (5.0 mm, since 2026-12-08; 0.05 before), paste 1.25 × 0.55 mm; the supply link round the centre land 0.3 mm wide, 0.15 mm at the corner by the vent | The rule of 2026-12-04 (the maker's recommendation for a leadless part). KiCad's lands soldered on revision 1.0's boards, but with full-land paste and the sensor the other way round: that proof does not cover this board. Weighed: keep KiCad's lands and cut only the paste. The centre land had 0.05 at first: with the 0.4 mm link, Sensirion's 0.1 left 0.082 mm of mask beside it, under JLCPCB's 0.09. The independent review of 2026-12-08 (B1) weighed the narrower link: at 0.3 mm the mask is 0.150 mm, 0.178 at the corner, and the link keeps 0.335 mm from the vent's centre, outside Sensirion's 0.3 mm keep-free radius. Norman: "we might as well fix all issues. That corner is already necked". A via under the sensor cannot keep 0.35 mm from the lands there, and a route outside or on the bottom layer would give up revision 1.0's link. |
| Lands of the SGP41 and the protection switch | **Not defined by the mask: 0.05 mm of mask round every land**; the PCB remark asks JLCPCB not to modify the openings | Sensirion recommends non-mask-defined lands for the SGP41, TI at most 0.07 mm round each land of the TPS25200; JLCPCB's own 0.05 mm a side would make 0.10. U2 (TPS62A01) has the same 0.05 mm since 2026-12-08 (the third independent review's B1, Norman): TI's DRL0006A prefers a non-mask-defined land, at most 0.05 mm round it; on TI's 0.30 mm lands the dam between two is 0.10 mm, JLCPCB's least for green mask on 1 oz copper. It stayed 1:1 while it had KiCad's 0.35 mm lands (a 0.05 mm dam otherwise). |
| TPS25200's corners (2026-12-08) | **TI's R0.05 corners on every land and paste aperture** | TI's land pattern and stencil example for DRV0006A draw them (SLVSCJ0F); the lands were sharp. |
| Paste for one stencil (2026-12-08) | **A 0.10 mm stencil, and each leadless part's apertures carrying its maker's paste volume at that thickness**: the SGP41's 125 % of Sensirion's apertures (125 µm), the TPS25200's pins 125 % of TI's (0.125 mm; its centre land stays TI's, 80 % of TI's volume), the ICS-43434's lands and ring 75 % of TDK's (75 µm); BMP581, SHT45, SCD41 and VEML6031 as drawn | One stencil serves all parts and the makers name 60 to 150 µm. 0.10 mm because U8 failed on revision 1.0 (a BMP580 there; the BMP581 has the same package and lands) and needs it for release; volume because a joint gets area times thickness. JLCPCB's assembly capabilities name a step stencil for the same purpose; one foil with scaled apertures needs no paid option. The order's remark asks for 0.10 mm and the apertures exactly as the paste layer ([`hardware/ordering.md`](hardware/ordering.md)). |
| Vias beside lands (2026-12-08) | **No router via nearer than 0.09 mm to a land's solder mask opening** (`MASK_TO_COPPER` in `route_board.py`) | JLCPCB's capabilities: "at least 0.09 mm clearance between soldermask openings and neighboring traces". 14 router vias stood 0.06 to 0.09 mm from a passive's opening. U4's thermal vias stay as Espressif draws them. |
| Microphone for this order (2026-12-08) | **Keep the ICS-43434** (Norman: "keep the ICS-43434 for this order") | It is being discontinued: TDK lists it obsolete, Mouser scheduled for obsolescence, Octopart not for new designs, last-time buy 2026-06-15, last shipments 2027-01-15 (secondary sources; TDK's pages answered 403 and 503). JLCPCB stocks C5656610 (5118 on 2026-12-08), enough for five boards. TDK's T5848 is not a drop-in: 1.62 to 1.98 V supply (absolute maximum 1.98 V) and eight pins (DS-000479 1.0). A successor is a question for a later revision. |
| U3 in the placement file | **KiCad's rotation + 180 (90 for U3), the value that fits JLCPCB's published drawing, as revision 1.0's file had it** (reversed 2026-12-13, Norman, on the proposal to repeat what worked on revision 1.0: "Then let's do this"; until then + 270 for U3 and U9, the value JLCPCB's engineer set in revision 1.0's order) | Revision 1.0's order page, read on 2026-12-13, shows its first placement picture drawn from our file by the published drawing, right with + 180, and the engineer's quarter turn (270 to 0) on top of it, the parts not turned; both boards came right. A file that already carries the engineer's value is an input JLCPCB never had from us: its first picture would show U3 a quarter turn off, and whether the engineer then leaves the number or adds his quarter turn again is not known. What spoke for + 270 still holds (the published drawing asks for + 180, the blind re-derivation of the placement file found exactly that difference and nothing else, and the engineer's value placed both regulators correctly on both revision 1.0 boards): the engineer is expected to set it again. JLCPCB's "Confirm Parts Placement" picture counts ([`hardware/ordering.md`](hardware/ordering.md)). |

After that check, on Norman's "Go ahead with all your proposed changes" (2026-12-08; the commits are in the check's section "After the check"):

| Topic | Decision | Notes |
| --- | --- | --- |
| Capacitors (2026-12-08) | **C3 and C15 10 µF (C96446); C24 2.2 µF 50 V (C913904); C26 4.7 µF 50 V (C98192)**, on the same footprints | C3 and C15 keep about 4.7 µF each at 5 V, so the modelled peak of a contact bounce after the switch has turned on is 5.6 to 5.9 V, under U3's and U9's 6.0 V absolute maximum (finding B5; with that model's cables: the pre-order check's delta run of 2026-12-13 found higher peaks with cables the Type-C specification allows, "Revision 2.0: a damped capacitor on +5V"). C24 (VCOM) keeps 0.372 µF at 18 V, more than Solomon's 0.25 µF (B7; reversed on 2026-12-22, back to 1 µF). C26 runs at 41 % of its rating instead of 82 %. |
| C7's orientation (2026-12-08) | **Along the bottom edge** (Norman) | Lying across the edge, 2.9 mm from it, it was bent along its length when the rails were snapped off (JLCPCB's depaneling guide). C31 was then thought not to turn (no reason recorded); it lies along the top edge since 2026-12-09 (next section). The PCB remark asks for no tab from 90 to 98 mm (114 to 122 since the radar) on the top edge. |
| Silkscreen and plated holes (2026-12-08) | **Silkscreen 0.15 mm from every solder mask opening; a pad's plated hole 0.28 mm from other copper** | JLCPCB's figures (pad to silkscreen, "PTH to track"); KiCad's were 0.10 and 0.25. `clear_silk` in `gen_pcb.py` trims the silkscreen and the audit fails below 0.15 mm; the hole rule is in the rules file that the script writes. |
| FH1 and FH2 (2026-12-08) | **The bracket's pins only, no screw** (Norman) | Three of the island's lines pass FH1 1.4 mm away on the bottom layer, under the mask, where a screw head from the back would sit. Their courtyard is the hole plus 0.25 mm. |
| Vias at leadless lands (2026-12-08) | **No via drill nearer than 0.35 mm to a land of D1, U2, U5 to U8, U10 to U12**: the router keeps it (`DRILL_TO_LEADLESS` in `route_board.py`) and `audit_pcb.py` fails below it | JLCPCB's figure for a drill next to a BGA pad on two layers and for plugged vias next to pads (corrected 2026-12-12, pre-order check: was "for tented vias"; for tented vias JLCPCB gives no figure). A via near a leadless land is one of the candidate causes of revision 1.0's open BMP580. The independent review found one router via 0.12 mm from U12's ground land (B2); it is now 0.22 mm, drill 0.37. U11's hand-drawn vias are at 0.350. U4's thermal vias are the module maker's and stay. |
| Serial number (2026-12-08) | **JLCPCB prints each board's serial number, `S/N 0001` and on, into a 2 × 10 mm field on the back** (Norman: "Having a serial number would be nice though", "S/N plus a white space") | Order option "2D barcode (serial number)", serial number only, prefix `S/N `, no unique string, 4 digits; free, and it replaces the order number ([`hardware/ordering.md`](hardware/ordering.md)). The prefix is JLCPCB's, not a label of ours: JLCPCB publishes no font size, so a fixed label could not be matched to the digits. Weighed: a generation date (changes the files on every run and names no design), "Remove Mark" (also free; no number at all). The field stands behind the module beside the board's name, on ground pour with no track, 0.7 mm from the nearest via. **No revision in the number** (2026-12-09, Norman): one running sequence across all orders and revisions, each order starting above the highest number of the one before. The revision is printed beside the field and read by the firmware on IO2; more characters print smaller in the fixed field; and a revision code would not keep two orders of one revision apart, since a reorder starts again at its original value. Weighed: a block per revision (2001 for revision 2.0), not needed. |

### Revision 2.0, from the overnight review (decided 2026-12-09)

The two points the review of 2026-12-09 left for Norman ([`hardware/reviews/REVIEW-2026-12-09.md`](hardware/reviews/REVIEW-2026-12-09.md), D1 and D2; Norman: "Keep as committed"), and the pad balance of three small parts that he asked for after it.

| Topic | Decision | Notes |
| --- | --- | --- |
| USB layout against Espressif's guidelines | **Kept as routed:** no ground return vias at the USB lines' seven layer changes, no places for series parts, no 90 Ω pair | Espressif's *ESP32-C6 Hardware Design Guidelines* (1.4.8) ask for all three. By the project's own via rules only one ground via would fit, beside D+'s via at the module. The C6's USB is full speed (12 Mbit/s) over 23 to 24 mm of line. Revision 1.0 is routed the same way (six vias, ground vias 0.94 to 3.61 mm away) and its USB works. Set aside: the one via that fits (one of seven, not the pair asked for), and redrawing the USB corner. |
| Pad balance at R22, C14 and R25 | **Evened by hand** (Norman: "Let's fix those three", after a to-scale picture): R22's ground land out of the pour, 0.2 mm to its via; the BMP581's ground line past C14 and into C13's ground land from the right, C14's land on a stub; the microphone's ground feed through R25's land drawn at 0.2 mm | The kicad-happy review flags every 0402 with a ground land (23 parts) from the nets alone; measured, these three were the only ones near twofold (0.60 / 0.28, 0.40 / 0.20, 0.80 / 0.40 mm), all under the audit's criterion (2.5 times and 0.35 mm more). (Corrected 2026-12-12, pre-order check: was "JLCPCB's note on tombstoning asks for the same width at both ends"; no such JLCPCB note was found. JLCPCB's assembly terms, section 2, item 4, say only that pads of unequal thermal conductivity can tombstone if thermal design is not considered: pre-order check, delta run, 2026-12-13.) Now 0.20 / 0.28, 0.20 / 0.20, 0.40 / 0.40; C13 stays 0.40 / 0.40. The microphone's ground feed gains about 20 mΩ at 0.5 mA. Full run, all eight counted seeds clean. Not run on a board. |
| ESD at the Qwiic connector | **None, as on revision 1.0:** J2's lines go straight to IO19 and IO18 | The module's pins are rated 2 kV HBM and 1 kV CDM; a discharge at the connector can exceed that. The port is for a module plugged in with care, and its supply is off by default (`QWIIC_EN`). Set aside: a USBLC6-2SC6 (C7519, already on the BOM for U1) at J2, which needs room on the crowded top edge, a schematic change and a full run. (J2 went with the radar on 2026-12-09, and IO18 / IO19 are the radar's lines; U1 is the USBLC6-2SC6Y, C2969755, since 2026-12-10; noted 2026-12-12, pre-order check) |

### Revision 2.0: radar presence sensor (decided 2026-12-09)

Norman: "I want to build it", on revision 2.0 before it is ordered; the order waits for it. Research, placement study and what the firmware needs: [`research/radar-presence.md`](research/radar-presence.md). **Not drawn yet.**

The radar was first decided as the HLK-LD2410C-P; later the same day Norman changed it to two footprints ("Then let's fix it. We go with LD2412 and LD2410S"), after the low-power LD2410S, the rest of Hi-Link's family and Acconeer's XM125 were compared ([`research/radar-presence.md`](research/radar-presence.md), "Second round").

| Topic | Decision | Notes |
| --- | --- | --- |
| Radar | **Two footprints in the same strip: Hi-Link HLK-LD2412 or HLK-LD2410S; one module per board, fitted by Norman** (both bought separately, e.g. from AliExpress, and hand-soldered: the one exception to the rule that the fab assembles everything) | To compare a powered radar with a low-power one on real boards. LD2412: 24 GHz, moving and still people to 9 m, ±75°, energy per 0.75 m step; 3.3 or 5 V, 90 mA on average, needs more than 200 mA available; 11 × 28 mm, pins at both short ends. LD2410S: 24 GHz, presence and one distance, still people to about 4 m; 3.3 V, about 0.12 mA; 20 × 20 mm, five pins along one edge; no Bluetooth. Hi-Link has no low-power LD2412. Weighed: the LD2410C-P (first decision; the LD2412 detects still people better and runs at 3.3 V too), LD2402, LD2401, LD2420, LD2450, LD2411S, LD6002 (research note), and Acconeer's XM125 (60 GHz, I2C, low power, fab-placed, about 33 USD and a 1.8 V regulator). |
| Placement | **The board stretched by 24 mm right of J5, to 127 × 34 mm; the radar strip between the tail's fold room and the slot** (x 76 to 100; Norman's idea). **Both modules centred on the board** (Norman, "Center both"): on x 88, the middle between the fold room and the slot, and y 17, the board's middle; the LD2412 upright at x 82.5 to 93.5, y 3 to 31, the LD2410S at x 78 to 98, y 7 to 27, turned half a turn with its pins at x 96.46 (corrected 2026-12-13, pre-order check, delta run: was 96.7); neither covers the other's holes, and one window in the case serves both. The LD2412's 5 V switch left of its bottom end (x 76.8 to 81.8, y 27.3 to 32.3), the island's lines under the LD2412 at y 31.4 to 33.0 on the bottom layer ([picture](images/rev-2.0/radar-ld2412-ld2410s-centred.png)). Weighed: the LD2412 high (y 0.8 to 28.8) with the lines untouched but its top ring 0.85 mm from the edge, and the LD2412 at the strip's left, farther from the island | The slot, the island, H3, H4 and the case's partition move 24 mm right; the case grows to 131.6 mm. Weighed: a tab above the top edge in the Qwiic port's place (the island stays, but the board needs a tab and the case a step). |
| Pins | **The Qwiic port's three: IO18 and IO19 as the radar's serial port (shared by both footprints), IO3 switching the LD2412's 5 V; J2, U9 and their parts go. The LD2410S runs on `+3V3_SENS`, which `SENS_EN` already switches** | The ESP32-C6 has no pin free. Weighed: the RGB LED's three (IO21 to IO23), which keep the Qwiic port but raise the budget by 0.2 A, are pulled high in reset and cost the status LED. The decision of the same day on J2's ESD protection lapses with J2. The LD2410S on `+3V3_SENS` (Norman, "Option 2"): it needs no switch of its own for power or heat, and cycling the sensor rail is the firmware's way to restart a hung module (it restarts the island's sensors too). Both modules use 115200 baud. |
| Power | **The LD2412 takes the Qwiic port's 0.2 A row; switched, so the firmware can take it off a source that offers only USB's default** | The LD2412: more than 200 mA of supply capacity, 90 mA on average (the LD2410C of the first decision: 79 mA, 130 mA at most); the LD2410S draws about 0.12 mA from `+3V3_SENS`. **The budget's total raised from 1.0 to 1.2 A** (Norman: "we also likely need to raise our power budget", then "Let's pick 1.2 A"): board 0.8 A, the radar's branch 0.32 A (its switch's highest limit, if the proposed TPS25200 with 374 kΩ is taken), 0.08 A unassigned (since 2026-12-12 0.36 A with 330 kΩ and 0.04 A unassigned, "Revision 2.0, from the pre-order check of 2026-12-12"). U10's lowest limit at least 1.2 times that, 1.44 A: **R23 60.4 kΩ** (1.47 to 1.75 A, TI's equation 1). A charger must then give 1.2 A. The switch-on surge is not known yet; U10's and C29's fault heat at 1.75 A is to be redone. |
| Case | **The front stays flat over the radar, thinned from inside to 0.9 mm over both modules' outlines; the keyholes at x 18 and 109, centred on the case, the right one behind the island** (Norman, 2026-12-09) | Hi-Link asks for 6.2 mm from the antenna to the cover and a cover half a wavelength thick or at most an eighth of one; the flat front leaves about 3 mm. Weighed: the 1.2 mm plate as it is (test first) and a raised window about 3.1 mm higher (Hi-Link's distance, a bump on the front). The range through the 0.9 mm plate is tested with both modules before printing; the raised window is the fallback. The keyholes: kept at 18 and 85 first (off centre); then centred. Out of the island the right one can be at most x 91 (the LD2410S's pins behind the board) and the left one then blocks the easel's cable at x 36; behind the island, at x 109, the left one stays at 18 and its pocket keeps its lid. [`hardware/rev-2.0-case.md`](hardware/rev-2.0-case.md), "Radar" |
| A USB-A supply | **A device setting, `radar_any_source` ("Radar on any USB supply"), off by default, allows the LD2412's 5 V also on a source that offers only USB's default or has no CC lines, at the user's risk** (Norman, 2026-12-09, "Add the override"; [risk review](hardware/reviews/REVIEW-2026-12-09-risk.md), question 3) | The CC lines cannot tell a USB-A charger rated 1.2 A from a PC's 500 mA port: through an A-to-C cable both read as USB's default, so without it the LD2412 never runs on a USB-A charger. In the portal (Device section) and over MQTT, only on a board with the radar's switch; still off while the source has not been read. On a weaker supply the board can draw more than it offers and be cut off. `board::radar_allowed`, `firmware/README.md`, "Board revisions" |
| Capacitors and resistors at the radar (2026-12-11) | **The board stays as drawn: no capacitor at the LD2410S's 3V3 pin (J6 pin 8), no filter in either supply, no series or pull-up resistors in the serial lines** (Norman, "Leave as is") | Asked how the circuit compares with the makers' documents and with published boards ([`research/radar-presence.md`](research/radar-presence.md), "Against the makers' circuits and published boards"). Hi-Link publishes no reference circuit and asks for none of these parts; Ai-Thinker draws 10 µF + 100 nF and 10 kΩ pull-ups for the LD2410S's chip; of twelve published boards eight have a capacitor at the radar, none a filter, none pull-up resistors. Weighed: a capacitor at pin 8. It would save a few millivolts for the microseconds before U3 responds (C9, 10 µF, is 14.3 mm on; a 118 mA peak drops 5.5 mV across the whole track), do nothing below 100 kHz, the band Hi-Link names, and nothing against the SCD41's 9 mV step across the shared track. It would cost a late change to a checked board, under the module's body and about 2 mm from pins soldered by hand. If bring-up shows a need, an 0805 goes across pins 8 and 9 on the back by hand. The pull-up on the receive line is the C6's own, set by the firmware. |

**Drawn on 2026-12-09 and reviewed on 2026-12-10** (added 2026-12-10): the schematic, the footprint, the stretched board and the case are in the repository; the overnight review of 2026-12-10 ([`hardware/reviews/REVIEW-2026-12-10.md`](hardware/reviews/REVIEW-2026-12-10.md)) settled the points left open above by calculation: U10's and C29's fault heat at the highest limit (1.76 A with R23's tolerance and drift; U10 72 to 81 °C, C29 59 to 71 °C in 40 °C air), U13's limit with R28 (0.20 to 0.32 A; 0.24 to 0.36 A with 330 kΩ since 2026-12-12), the back-feed into an unpowered module (66 µA a line at most, no part needed) and the LD2412's heat at the SHT45 (+1.1 to +3.6 K estimated: the two modules are compared on boards, as planned).

### Revision 2.0, from the risk review (decided 2026-12-09)

| Topic | Decision | Notes |
| --- | --- | --- |
| The island's ground | **Two links to the main ground:** the 0.2 mm track over the middle bridge as before, and since 2026-12-09 a 0.2 mm run for the microphone's ground over the bottom bridge, beside the three I2S lines (`MIC_GND_LINK`; Norman: "Okay, do the proper fix", then "Yes" to the second to-scale sheet) | Until then the island joined at one point only (`hardware/layout.md`, "Sensor side"), and the lines' return current went round the island, 73 mm: about 0.16 V of estimated ground shift at the microphone against the 1.0 V its clock input allows. Now 20 mm and about 0.015 V. The loop the two links close holds no cable or outside current; heat into the island rises by about 1.8 mW/K (+8 %). The first sheet (over the lines on the top layer, two vias) was turned down as untidy. [`hardware/reviews/REVIEW-2026-12-09-risk.md`](hardware/reviews/REVIEW-2026-12-09-risk.md), question 2 |

### Revision 2.0, minor points (decided 2026-12-09)

Norman asked for the open minor points and earlier decisions to be looked at again, chose four ("Let's do 1, 2, 3, 4") and said yes to the to-scale picture of the copper.

| Topic | Decision | Notes |
| --- | --- | --- |
| The module's 3.3 V capacitor | **C5 22 µF** (C45783, C1's part, same 0805 footprint) instead of 10 µF | Espressif's module datasheet draws 22 µF and 0.1 µF at 3V3 (ESP32-C6-WROOM-1 v1.4, figure 9-1). C5 is also the buck converter's output capacitor: TI tests 10, 22 (standard) and 2 × 22 µF with 1 µH and allows 10 to 47 µF (TPS62A01, SLUSEG9E, table 8-3) |
| The microphone's clocks | **33 Ω in series in `MIC_SCK` and `MIC_WS`** (R29, R30, UniRoyal 0402WGF330JTCE, C25105, basic) at the module; the firmware keeps drive strength 1. **100 Ω since 2026-12-12** ("Revision 2.0, from the pre-order check of 2026-12-12") | The C6's pin at strength 1 (about 60 to 66 Ω) plus 33 Ω matches the lines' 85 to 100 Ω over 110 mm; TDK's white paper calls 20 to 100 Ω "often useful" on such lines. Replaces "none, drive strength 1 instead" of 2026-12-06 (`research/microphone-and-light-sensor.md`). Placement and calculation: `hardware/rev-2.0.md`, "Microphone and light sensor" |
| Buttons | **Signal on the middle terminal, ground on the outer ones and the frame** (REVIEW.md, finding 9, now done) | `EN` and `BOOT` reach the middle pad from below on the top layer, drawn by hand; the outer pads join the top pour without vias of their own (`pour_ground`). On 2026-11-25 the signal left on the bottom layer and one module line stayed open in every seed |
| A capacitor on `BOOT` | **None** | Espressif's design guidelines: no high-value capacitor on GPIO9, or the chip may enter download mode; their DevKitC-1 v1.4 leaves its 0.1 µF on GPIO9 not fitted. The firmware debounces |
| C31's orientation | **Along the top edge** (Norman, after the island's capacitors were drawn against the edges and a to-scale picture) | Upright it stood across the edge, its land 2.42 mm from it, bent along its length when the rail comes off (Murata, Vishay: parallel to the break line). Now 2.74 mm from the edge, its supply land on the line of U12's supply pin, which it now enters straight. The other capacitors across a long edge stay: C10 (5.0 mm, upright between the SCD41's supply and ground pins), C17–C19 and C21–C24 (5.4 mm, the display's row at 1.6 mm pitch) and C26 (5.5 mm, inside the boost converter's drawn copper), each past Vishay's 5 mm and in a no-tab stretch. The milled edges (slot, tongue, ends) see no break; C9 at the slot's end was the risk review's |
| Ground stitching per piece of pour | **Every piece of ground pour gets vias until none of its copper where a via fits is more than 5 mm from one of its own** (Norman, after a look at the stitching and a to-scale picture; five vias) | A via ties only the piece it stands in; the top layer's strip between the display lines reached 14.8 mm from its vias. Armstrong (IEE ECEJ, 1999), quoted by Altium: stitch ground fill at λ/20 or less, 6.0 mm at 2.484 GHz. Two narrow bottom strips by the island's lanes take no via and stay. `hardware/rev-2.0.md`, "Every piece of ground pour stitched" |
| The audit's tidy-up list | **Fixed:** C10 0.1 mm lower, U12's ground ring at 45°, J5's ground pin by hand. **Accepted:** the BMP581's six corners (deliberate) and two 0.14 mm steps forced by nearby copper (`USB_DN` past R1, `+3V3` between C27's lands and `EPD_VGH`'s via) | `hardware/layout.md`, "Tidiness" |

## Revision 2.0: sensor rail off by default

Decided 2026-12-09 (Norman: "Let's do off by default on all"), after asking what a hardware team would choose from a clean slate: every supply the firmware can switch stays off until it decides otherwise. The radar's 5 V already did (R15 on `RADAR_EN`).

| Topic | Decision | Notes |
| --- | --- | --- |
| Sensor rail | **`SENS_EN` moves to IO10 (module pin 11) with R21 as a 100 kΩ pull-down; the panel's reset moves to IO8 (pin 10), where R8 holds it high** | IO8 is a start-up configuration pin that must be high for the BOOT button's download mode, so it cannot carry an enable that is low by default; the panel's reset is inactive high and fits it. IO10 has no pull in reset (ESP32-C6 datasheet v1.6, table 2-1). No part added: R21 was the reset's pull-up. Weighed: an enable on IO8 with a pull-down (BOOT plus IO8 low is not a valid start-up combination), `EPD_BUSY` or `MIC_WS` on IO8 (the panel can hold BUSY low; R8 would feed the unpowered microphone), a transistor inverting the enable (a part with no other reason to be there) |
| Consequences | **Every reset power-cycles the sensors; the firmware switches the rail on at start and counts their start-up time from then** | The SCD41 keeps its self-calibration history in its own EEPROM as it runs (Sensirion's driver documentation; its "no self-calibration" rule is for power-cycling between every measurement); the SGP41 repeats its 10 s of conditioning. Nothing on the microphone's pins is pulled up in reset; IO6 (`I2C_SDA`) gets the chip's weak pull-up after reset, at most about 66 µA into the switched-off bus until the firmware runs. Open: whether the chip can hold `SENS_EN` high through a software restart |
| Display | **Stays on `+3V3`, unswitched** | Its controller sleeps at about 1 µA between refreshes; switching it would need a load switch and a pin (none is free), moved pull-ups, and a cold start of the controller for every refresh |

## Revision 2.0: lands by the makers' drawings

Decided 2026-12-11 (Norman: "Yes, all"), after a report of every difference between the board's lands and the makers' drawings and two to-scale sheets of the proposed lands. The rule of 2026-12-04 now holds for every part, not only the leadless ones: that revision 1.0 soldered a land is no reason to keep it off its maker's drawing.

| Topic | Decision | Notes |
| --- | --- | --- |
| Chip capacitors and resistors, U1, U3 | **Their makers' lands** (Samsung, UNI-ROYAL, Yageo, ST, TI) instead of KiCad's library lands | 33 capacitors, 27 resistors. Fourteen resistors moved by 0.01 mm (R24 by 0.015) so that hand-drawn tracks stay on their lands' centre lines. Values and sources: [`hardware/footprints.md`](hardware/footprints.md#lands-by-the-makers-drawings-2026-12-11) |
| Where a maker gives a range | **The middle of the range; where it gives one value, that value** (2026-12-12) | Norman, on the evening of 2026-12-11, after a blind review of the lands found none outside its maker's range but several on a limit, and after a recommendation to leave the board: "Everything we can fix today that makes sense, we should fix. If we are just at margins, and we should keep a bit of space, it's better to do it now". Samsung's capacitor lands are the middle of each range of its table, by part number (two size tolerances of one case size have rows of their own); UNI-ROYAL's resistor lands are the nominal values (the gap had been at +0.05 mm). 37 parts moved by up to 0.08 mm and 39 hand-drawn track ends followed, so that tracks meet their lands on the centre line. Weighed: leaving the lands, each inside its range; not done, since the margin costs one routing run. [`hardware/footprints.md`](hardware/footprints.md#lands-inside-their-makers-ranges-2026-12-12) |
| USB connector J1 | **HRO's contact lands, peg holes and front slots** | Weighed: leaving J1 as the one exception, because revision 1.0's USB works on KiCad's lands and HRO's are untried on our boards. Two values are not HRO's nominal: the shell lands' ring (0.20 mm, JLCPCB's least) and the rear slots (0.03 mm off, inside HRO's ±0.05 mm). JLCPCB's own drawing of the part has other lands again, so the placement file seats J1 by its pegs and the order's remark asks for that |
| Corners | **A land keeps KiCad's rounded corners** | The makers draw rectangles and give no radius; TI does for U3 (0.05 mm), which is followed. The first proposal had squared them, a literal copy of the drawings |
| Switches | **Terminal lands 1.8 mm long again** | The 0.07 mm they were short was a measuring error in the footprint script, not a decision |
| Diodes D2 to D4 | **onsemi's lands** (2026-12-12; left as they were on 2026-12-11) | KiCad's SOD-123 lands are within 0.03 mm of onsemi's (0.91 × 1.22 mm, centres 3.27 mm; case 425 issue H); with the rule holding for every part, 0.03 mm is no reason for an exception |
| Solder mask at the chip parts, U1, U3, Q1, D1, U5, U11, U12, L1, L2 and J5's contact lands | **Opens 0.05 mm round each land** (2026-12-12) | Norman, asked after an independent check of the finished lands: "Yes, add margin". No maker of the chip parts gives a mask opening, the openings were the lands' size, and the order's remark not to modify the openings (written for the leadless parts) also keeps JLCPCB from adding the 0.05 mm it adds by itself: a mask printed a few hundredths off would have lain on one edge of every land. U3 in the same pass on TI's drawing, which prefers a land the mask does not define and allows up to 0.07 mm; the question had named the chip parts only. U1, Q1 and D1 after a second question the same day ("Yes, add it"): ST, Vishay and Everlight give lands and no mask opening. A land inside wider copper of its own net keeps the land's size, because the opening forms the land there: C6's supply land (on the 0.6 mm trunk) and the ground lands of U3 and U1 (in the pour; TI draws that case too). Costs: the first 0.05 mm of each track into a land lies bare; the 0402 resistors lose their two short silkscreen lines; Q1's pin-1 mark stands 0.46 mm further out and its outline loses a short line; the router's vias stand 0.14 mm from these lands, and the routing seed became 10 to keep the panel's supply lines on the top layer. Weighed: leaving them, since it was no deviation from any maker. A third question that day, whether the ten parts still at the land's size should be checked for the same margin: "Yes, check them". Every maker's documents were read (Sensirion, TDK, Vishay, Kinghelm, Murata, Sunlord, HRO, Alps, Espressif): none gives a mask opening. U5, U11 with its ground ring, U12, L1, L2 and J5's 24 contact lands got the margin, with no track or via moved. J1, SW1, SW2, U4 and J5's two holding lands keep the land's size: at J1 the margin would leave 0.10 mm of mask between two pins, JLCPCB's least with nothing to spare, and at the others a via stands 0.10 mm from the land. Weighed for J1: a smaller margin, which has no source. [`hardware/footprints.md`](hardware/footprints.md#solder-mask-round-the-chip-parts-lands-2026-12-12) |

### Revision 2.0, from the pre-order check of 2026-12-12

Made by the unattended check under its standing permissions ([`hardware/rev-2.0-preorder-check-2026-12-12.md`](hardware/rev-2.0-preorder-check-2026-12-12.md)); each is one commit, to be taken back on its own.

| Topic | Decision | Notes |
| --- | --- | --- |
| The radar switch's limit | **R28 330 kΩ (C25778): U13 limits at 238 to 353 mA. Reverses "R28 stays at 374 kΩ" of the risk review of 2026-12-09** | 374 kΩ gave 206 to 316 mA (TI SLVSCJ0F, equation 1, with 1 %), 3 % above the "Power supply capacity > 200mA" of Hi-Link's LD2412 manual (V1.01, table 2), on a fitted curve with no tested point near that value: a value on its range's limit. What R28 may be runs from 383 kΩ (lowest limit 200 mA) to 285 kΩ (highest limit 0.4 A, what the budget of 1.2 A leaves beside the board's 0.8 A); 330 kΩ is its middle. The budget's total stays 1.2 A and R23 as it is: the radar's row 0.36 A, 0.04 A not assigned (0.08 A before). C35 stays. 357 and 365 kΩ are not in stock at JLCPCB in this series; C25778 had 580,368 on 2026-12-12 |
| U2's solder mask | **0.025 mm round each land, 0.15 mm of mask between two lands. Changes the 0.05 mm of 2026-12-08** | At 0.05 mm a side the dam was 0.10 mm, JLCPCB's least for green mask ("Soldermask bridge 0.10mm", PCB capabilities, read 2026-12-12), and 0.05 mm is the top of TI's range (DRL0006A, 4223266/F, "0.05 MAX AROUND"): two values on their limits, at the pins where a solder bridge joins the switch node to `+5V`. 0.025 mm is the middle of TI's range. The reason of 2026-12-08 still holds in part: a mask printed more than 0.025 mm off lies on one edge of the lands. Picture: [`images/rev-2.0/preorder-2026-12-12/u2-mask.png`](images/rev-2.0/preorder-2026-12-12/u2-mask.png) |
| The radar footprint's holes | **J6's twelve holes 1.1 mm, pads 1.7 mm as before (ring 0.30 mm)** | KiCad's pin-header hole of 1.0 mm may be finished at 0.92 mm (JLCPCB: plated holes +0.13 / −0.08 mm). No Hi-Link manual dimensions the pins; Hi-Link's 3D models of both modules draw them 0.70 mm square, 0.99 mm across the corners, which would not enter; the common 0.64 mm pin (0.905 mm across) would by 0.015 mm. At 1.1 mm the least hole is 1.02 mm. Calipers on a delivered module settle which pin it is |
| The radar footprint's pin names | **J6's twelve pin names and the two module names 1.0 mm high, 0.8 mm wide, 0.15 mm stroke (0.8 mm high before); the upper row's names 1.75 mm from the pads' centres** | JLCPCB's least character height is 1.0 mm and its least stroke 0.15 mm (PCB capabilities, jlcpcb.com/capabilities/pcb-capabilities, read 2026-12-12); the names are what Norman solders the module by. At 1.0 mm the upper row (TX, RX, GND, 3V3 at 1.65 mm) stood 0.18 to 0.21 mm from the pads' openings, found by the check's red team: JLCPCB removes silkscreen within 0.15 mm of an opening and recommends 0.25 mm ("Technical Guidance: Character Design Specifications", jlcpcb.com/blog, read 2026-12-12). At 1.75 mm they keep 0.28 to 0.31 mm, as the lower row does (0.27 to 0.30); the gap in the LD2412's outline beside the column's names is 0.05 mm longer at each end, which gives "OT2" and "3V3" 0.21 and 0.30 mm to the line's ends (0.16 and 0.25 before; JLCPCB's least between two strokes is 0.15 mm, same guidance). No copper changed. Picture: [`images/rev-2.0/preorder-2026-12-12/j6-silkscreen.png`](images/rev-2.0/preorder-2026-12-12/j6-silkscreen.png) |
| The microphone's series resistors | **R29 and R30 100 Ω (UniRoyal 0402WGF1000TCE, C25076, the part of R10 and R11). Reverses the 33 Ω of 2026-12-09; the firmware keeps drive strength 1** | The 33 Ω were sized to match "the lines' 85 to 100 Ω" with the pin at strength 1. On the routed board the lines are 100 to 146 Ω, not 85 to 100 (a field solution of the bundle's cross-section on the routed board: about 100 Ω with the neighbouring lines held, 122 to 146 Ω while `MIC_SD` beside SCK is tri-stated, as the microphone leaves it for the other channel's half frame; `MIC_SCK` runs 0.7 mm inside the board's edge with the top pour ending above it, not over a plane), and Espressif states the pin's resistance for drive strength 3 alone (16.5 Ω; ESP32-C6 datasheet 1.6, table 5-4): the 60 to 66 Ω at strength 1 are an assumption. With 33 Ω the source met the line only at its lower end; at the line's upper end the edge at the microphone reached 3.44 to 3.63 V at strength 1 against the microphone's 3.6 V (V_DD + 0.3 V, TDK DS-000069, table 6), and went beyond it if the pin is 30 % stronger than assumed or the firmware leaves the default strength (3.5 to 4.3 V). With 100 Ω the source is 146 to 166 Ω at strength 1, at or above the line in every case: the edge arrives once and stays at 3.3 V; at the default strength it stays at or below about 3.45 V; at the strongest setting an ideal step reaches 3.67 V at the line's upper end, so strength 3 is never set on these pins (corrected the same day after the third red team). The edge at the microphone takes 1.5 to 7 ns, 10 ns in the slowest corner, against the 25 ns allowed (table 5); TDK's white paper names 20 to 100 Ω. No copper, land or placement changes; the 33 Ω line leaves the BOM (42 lines). Final blind layout review of the check, confirmed by its verifier (transmission-line calculation in the run folder, `findings/verify-final-1.md`) |
| The BMP581's capacitor at its supply pins | **C14 (100 nF) above the sensor's top left corner, on the supply's feed 0.8 mm before it turns to pins 10 and 1; C13 stays at pins 5 and 6** | Bosch draws one 100 nF at VDD and one at VDDIO in every connection diagram (BST-BMP581-DS004-13, figures 24 to 28), and gives no distance. Both stood at pins 5 and 6, inputs tied to the supply, and the feed reached the two supply pins first: 15 mm of 0.2 mm track from either capacitor to pin 10, a loop of about 25 mm² round the package; revision 1.0 fed the capacitors first and had 5.3 mm. No limit of Bosch's was passed (260 µA peak: 9 µV over that track), so this is a quality point, found by the blind layout review and confirmed by its verifier. Now 3.6 mm from C14 to pin 10 and 2.0 mm to pin 9, one 0.2 mm track into each land; nothing changes inside the sensor's solder mask window; top layer only, no via. Measured: no rule-check change, every other track and via as before, the audit's parts with unequal lands 17 to 15 (C13 0.80 / 0.40 mm became 0.40 / 0.40, C14 0.40 / 0.20 became 0.23 / 0.20), the case's 24 clearances unchanged. The name "BMP581" moved 1.5 mm up. Picture: [before and after](images/rev-2.0/preorder-2026-12-12/u8-c14.png) |

## Revision 2.0: no ground pour beside the radar

Decided 2026-12-12 (Norman: "Yes, do it"), after a heat study of the LD2412's 0.45 W and a to-scale sheet of the cut ([`images/rev-2.0/radar-pour-cut-proposal.png`](images/rev-2.0/radar-pour-cut-proposal.png); the other sheets `radar-heat-study.png` and `radar-pour-study.png` beside it; the scripts in `images/research/rev-2.0-radar-*.py`).

| Topic | Decision | Notes |
| --- | --- | --- |
| The pours | **No ground pour on either layer from x 90.75 to the slot (`POUR_X1` in `gen_pcb.py`)** | The pours carried the module's heat to the slot's three bridges. A steady-state model of the board (FR4 with both copper layers as routed, 0.2 mm grid; 10 W/m²K on both faces open, 3 and 8 W/m²K under the panel; the 0.45 W into J6's LD2412 pins) gives, on the board as routed: SHT45 +0.78 K open, +2.68 K under the panel (+1.17 and +3.68 K before: 0.39 K or 33 % less open, 1.00 K or 27 % less under the panel); SCD41 +1.85 and +4.63 K (+3.18 and +6.88 K). The module, taken as a body on its pins, runs about 2 K warmer (+23.6 against +22.0 K over the room open, +32.0 against +29.8 K under the panel; Hi-Link's −40 to 85 °C, LD2412 manual V1.01, table 2, is a rating for the air round the module, not a limit for its body: noted 2026-12-13, pre-order check, delta run). For the board before the cut the model agrees with the one of 2026-12-10 within 0.1 K at the SHT45 (+1.17 and +3.68 K against its +1.1 and +3.6 K, which it gives to 0.1 K). **Corrected on 2026-12-13 by the pre-order check's delta run:** the model had conducted in the plane of the board with 0.30 W/mK, FR4's value through its thickness; in the plane it is 0.81 W/mK (Azar and Graebner 1996; Graebner 1995: 0.8), and the earlier figures were about half (SHT45 +0.38 and +1.51 K, +0.63 and +2.27 K before). All figures of this table are the corrected ones. With 1.06 W/mK (Sarvar et al. 1990), the upper case, the SHT45 is at +0.97 and +3.18 K. Cutting the pours back still pays. For the product: under the panel the SHT45 reads about 2.7 K (0.81) to 3.2 K (1.06) warm with an LD2412 at full power, about 7 to 9 %RH low at 50 %RH; the rise depends on air movement and is no constant offset; the LD2410S avoids it; the measurement planned on the first boards decides |
| Where the edge is | **x 90.75: on the far side of the 0.2 mm gap round J6's pin 4** (3V3, not connected; land x 90.96 to 92.66), 0.63 mm from GND pin 3's land | Pins 3 and 6 keep all four spokes; pin 7 (`RADAR_5V`) its gap. The heat leaves the module by its pins: cutting further left takes copper from them and warms the module, and the sensors gain nothing more. Compared on one board, the one before the cut with the cut made in the model and the module taken as a body: x 91.5: SHT45 +0.72 and +2.65 K, module +23.4 and +31.8 K; x 90.75: +0.70 and +2.62 K, module +23.8 and +32.3 K; x 90.5: +0.70 and +2.62 K, module +24.0 and +32.5 K. Between 91.5 and 90.75 the heat decides nothing (0.02 and 0.03 K); the edge lies at 90.75 for the pour's shape. These figures do not compare with the row above, which is the board as routed with the heat at the pins; with the module as a body the routed board gives the SHT45 +0.75 and +2.75 K, and a cut to x 90.5 the same within 0.01 K with the module 0.3 K warmer (corrected 2026-12-13, pre-order check, delta run) |
| Weighed | Moving the radar; turning it 180°; narrower bands; no pour under the whole module; a pocket between its pin rows | Moving was ruled out (no other place on the board). Turned 180°: +1.21 K, no gain. Bands of 2.5 and 5 mm beside the slot: +0.97 and +0.88 K. No pour under the module (x 81 to 100): +1.01 K, and +3.82 K under the panel, above the +3.68 K before the cut; the module at +35 and +49 K over the room, against +24 and +32 K with the band alone (Hi-Link gives no limit for the module's body; its −40 to 85 °C is for the air round it). A pocket between the pin rows, with or without the band: worse than the band alone |
| Ground in the band | **C35's ground land and J6.9 (the LD2410S's ground) join the pours by hand-drawn 0.4 mm tracks from their lands' centres, as wide as their supply sides (2026-12-13, Norman, after a to-scale sheet): C35's down and along y 31.7 to x 89.6, J6.9's up and along y 15.0 to a via in the pour at x 89.9; from these the island's ground track at y 15.0 and the microphone's ground link (`MIC_GND_LINK`, on the top layer along y 31.7) go on at 0.2 mm to the bridges** | C35's own via at x 97.8 went. The link's end in the pour has no via: the five lines' bundle on the bottom layer below leaves no room for one, and `pour_ends` keeps the router's tidy-up from cutting it back. The router's tracks had entered both lands 0.04 mm off their centres (its 0.1 mm grid) at 0.4 mm into the 0.2 mm links, so the return currents ran about 7 mm on 0.2 mm; the two 0.4 mm runs cost the SHT45 0.02 K open and 0.04 K under the panel (figures above with them; the same with the conductivity corrected on 2026-12-13) |
| What it costs | **The lines in the band lose the ground plane on the other layer; the module loses part of its backplate** | SCL and SDA run 14 mm up the strip on the bottom layer, and the five I2C and I2S lines cross the band, 9.25 mm wide, at y 31.6 to 33.2, with no pour above: the microphone's lines keep the ground link above them, 0.7, 1.1 and 1.5 mm off sideways, 0.4 mm wide for 5.9 mm and 0.2 mm for 2.9 mm (SCL and SDA lie 0.1 and 0.3 mm off it; round the clock a loop a few mm² larger than with the pour 1.6 mm above it, against the 370 mm² of 2026-12-09), and I2C, which the firmware runs at 100 kHz (`kSensorBusHz`), does not mind (corrected 2026-12-13, pre-order check, delta run: was "the 0.2 mm link above them, 0.1 to 1.5 mm off sideways" and "I2C at 400 kHz"). The island's ground track is 9 mm longer: a few millivolts more under the SCD41's pulses. The board's pour behind the module is the metal backplate that Hi-Link's manuals say can be used to shield the back lobe (corrected 2026-12-13: was "the backplate Hi-Link recommends"); the LD2412's right 2.75 of 11 mm and the LD2410S's right 7 of 20 mm now have none. Whether that changes the range is for the boards to show |
| Measure | **On the first boards, as planned: the LD2412 switched off and on (IO3) and against a board with the LD2410S** | The model is steady state with assumed film coefficients; the figures are for comparing the cases |

## Revision 2.0: JLCPCB's reflow profile and drying taken as they are

Decided 2026-12-13 (Norman), on three of the four questions the [pre-order check of 2026-12-12](hardware/rev-2.0-preorder-check-2026-12-12.md) wanted answered by JLCPCB before an order (its blocker 2). On the reflow peak: "We received a reflow profile warning when we ordered rev 1, accepted the risk and both sensors turned out fine. So I would just accept that"; on the drying: "Same here, it's fine on rev 1"; on the time above 220 °C and the cooling rate: "Also can remove this".

| Topic | Decision | Notes |
| --- | --- | --- |
| The reflow peak at the SCD41 and the SGP41 | **Accepted as JLCPCB's standard profile runs it; the order does not wait for an answer** | Sensirion allows both 245 °C; JLCPCB gives its standard profile as 240 ± 5 °C, whose upper end is that limit ([`hardware/ordering.md`](hardware/ordering.md), "Why the remark's peak temperature"). Revision 1.0's order ran on the same service: its page lists Standard PCBA, solder paste "High temp." and no nitrogen (read 2026-12-13) |
| Time above 220 °C and the cooling rate | **Not asked any further** | Sensirion's table limits both for the SCD41 (less than 60 s, less than 4 °C a second); JLCPCB publishes neither figure. The two sentences the check's last blind review proposed for the microphone and the push buttons are not added |
| Drying of the SCD41 | **Accepted; no baking is ordered** | JLCPCB's part data list it as MSL 3, Sensirion's datasheet 1.7 as MSL 1 with 70 °C at most outside the reflow. Revision 1.0's order page shows "Bake Components: No" |
| What stays | **The assembly remark's sentences, unchanged; the question for the stencil's thickness** | The sentences cost nothing and an answer to them is worth reading. The stencil is not part of this decision: at 0.12 mm the BMP581's paste area ratio is 0.65, at 0.10 mm 0.78 |
| What it rests on | **One order of two assembled boards** | The acceptance is Norman's reading of revision 1.0; no maker's document or figure of JLCPCB's stands behind it |

## Revision 2.0: a damped capacitor on +5V

**Superseded on 2026-12-13 by "[a USB input like Espressif's DevKit](#revision-20-a-usb-input-like-espressifs-devkit)": C36, R31 and U10 are gone. The section stays as the record.**

Decided 2026-12-13 (Norman), for the one case the [pre-order check of 2026-12-12](hardware/rev-2.0-preorder-check-2026-12-12.md) left open in its blocker 5: a plug contact that opens and closes again while the board runs, where the cable's inductance charges `+5V` past the source's voltage. Four to-scale sheets were drawn. To the first, two capacitors lying 2.0 mm from the bottom edge: "Is this too close?" (2.0 mm is JLCPCB's figure itself). To the second, upright at 3.4 mm: "I would prefer the parallel orientation". To the third, two capacitors stacked at 4.8 and 2.7 mm: "Are there more options that are even better?". To the fourth, one capacitor behind a resistor: "Yes, draw D", and "Yes" to building it. The sheets: [A](images/rev-2.0/plus5v-capacitors-proposal.png), [B](images/rev-2.0/plus5v-capacitors-proposal-b.png), [C](images/rev-2.0/plus5v-capacitors-proposal-c.png), [D](images/rev-2.0/plus5v-capacitors-proposal-d.png).

| Topic | Decision | Notes |
| --- | --- | --- |
| The open case of blocker 5 | **C36, 22 µF (C45783, the part of C1 and C35), in series with R31, 0.5 Ω (Yageo PT0603FR-7W0R5L, C858654), from `+5V` to ground**; the node between them is `5V_DAMP` | Simulated with the model of the pre-order check (ngspice, `run_sens3.py` and `run_sens4.py` in the run folder, 9,920 runs, none failed), cables as they can be built, the worst sag: with U10's limiter never taking hold, `+5V` peaks at 5.44 V from a 5.25 V source and 5.73 V from 5.5 V (the board before: 6.19 and 6.58 V), with the limiter at TI's typical 3.5 µs at 5.32 and 5.59 V (5.57 and 5.85 V). U3's input stands 6.0 V as its absolute maximum, U2's 6.5 V; the recommended maximum of both is 5.5 V, so every peak above the source's voltage is outside the recommended range. **These cables were not the floor: with cables the Type-C specification allows, the pre-order check's delta run of 2026-12-13 found `+5V` over 6.0 V (the last two rows)** |
| Why a resistor and one capacitor | **A damped capacitor does more than two plain ones** | A plain capacitor lowers the cable's ringing frequency and leaves it undamped; the resistor takes its energy. Same runs, limiter never, 5.25 and 5.5 V: one more plain 22 µF 5.79 and 6.13 V, two 5.57 and 5.88 V, one behind 0.5 Ω 5.44 and 5.73 V. The number of parts is the same, and no second capacitor has to lie 2.7 mm from the edge |
| The resistor's value | **0.5 Ω, 1 %** | The peak is flat round it: 5.83 V at 0.33 Ω, 5.74 at 0.47, 5.73 at 0.5, 5.70 at 0.56, 5.71 at 0.68, 5.83 at 1.0 (5.5 V, limiter never). 0.5 Ω lies at the lower end of that flat stretch, 0.47 to 0.75 Ω, whose minimum is near 0.56 Ω (corrected 2026-12-13, pre-order check, delta run: was "in the middle"), and JLCPCB stocks it as an 0603 of 1/5 W (11,800 on 2026-12-13, an extended part; the board's one 0603 resistor) |
| What the resistor carries | **Nothing in steady state; at a contact's re-make 3.5 A and 6.2 W at the peak, 56 µJ in a pulse of about 12 µs** (every cable of the runs, bounds included; worded anew on 2026-12-13, pre-order check, delta run: 6.2 W is the peak, not the level for 12 µs, which would be 74 µJ) | **Yageo's data sheet (PT series, V.3 of 2023-12-04) gives no pulse-load curve.** What stands for it: its short-time overload test, 5 times the rated power for 5 s (1 W, 5 J), about 90,000 times this energy, and a calculation: 56 µJ warm the resistive element alone by a few kelvin. That is a calculation, not a maker's rating. **Accepted by Norman on 2026-12-13: R31 stays, no search for a part with a published pulse curve.** If the calculation is wrong, a thick-film resistor drifts high or opens and does not short, and an open R31 leaves the board as it was before the two parts. (Corrected 2026-12-13, pre-order check, delta run: "does not short" is too absolute. Panasonic's failure-mode page for chip resistors says a surge pulse can lower a thick-film resistor's value; that mechanism is a breakdown under voltage and R31 sees 2.7 V at most, and a shorted R31 would leave a plain 22 µF, worse than the damped one and better than the board before. With cables the Type-C specification allows the pulse is larger than accepted here: 5.0 A, 12.4 W, 81 µJ, the row "What the pre-order check's delta run found".) A multimeter check of R31 is in the bring-up steps ([`hardware/rev-2.0-bring-up.md`](hardware/rev-2.0-bring-up.md), step 8); the wiggling of the plug that was to go before it is on hold while the `+5V` / VBUS finding of the pre-order check's delta run of 2026-12-13 is open (Norman's decision on its proposal), because it makes the event of the row "What the pre-order check's delta run found"; if JLCPCB cannot supply C858654 on the order day, its replacement is chosen with a published pulse curve |
| Where | **In the pocket between the USB connector and the start of the sensor regulator's feed**, both lying along the bottom edge: C36's lands 4.8 mm from it, R31's 3.0 mm (corrected 2026-12-13, pre-order check, delta run: was 2.9); R31 on a 1.5 mm branch of the feed's corner | The place lies on the rail between U10's output and the start of U3's feed, on the surge's way to the part with the lowest limit. (Corrected 2026-12-13, pre-order check, delta run: this row said a search of the board every 0.2 mm had found no free place for a lying 0805 within 3 mm of `+5V` that is further from the edges, except one wedged between the display's lines at the 5 V test pad and one across the feed at U3. Free places exist, at about x 42.2 to 45.2, y 14.0 to 15.2, in open ground pour 13.5 to 14.5 mm from every edge and 2.5 mm from the `+5V` via of U2's branch at 42.7 / 17.1. The chosen place is no fault.) The model has `+5V` as one node: where on the rail the capacitor sits is not resolved by it |
| The other simulated cases, with the two parts | **None worse** | U10's soft start: 0.31 to 0.38 A from the source instead of 0.24 to 0.34 A, no overshoot (run with rise times of 1.0 and 2.05 ms; over TI's typical to maximum, 2.05 to 3.2 ms, 0.36 to 0.40 A instead of 0.33 to 0.37 A, no overshoot either: pre-order check, delta run, 2026-12-13). Load steps from a 4.75 V source: the radar's switch charging C35 takes `+5V` to 4.55 V instead of 4.51 V, the whole budget at once to 4.26 V instead of 4.14 V. Plug-in with U10 off and the display's boost circuit do not see `+5V`'s capacitors |
| How it stands to "a protection switch … and nothing else" (2026-12-06) | **That decision stands: nothing is added in front of U10** | The damper of 2026-12-04 and the series resistor of 2026-12-05 stood at the input, against the surge of a cable plugged in live, and U10 took that over. This one stands behind U10 and is for what the switch lets through while it is on (the row "Capacitance behind the protection switch" names that gap: 10 µF more "does not close that, it narrows it") |
| What it does not settle | **U10's real behaviour, and the cables that bound the hand model** | The model of U10 is built from TI's figures, not TI's (TI publishes a PSpice model of the TPS25200, SLVMA73A, which the delta run ran: next row). With the bounding cable of 0.06 Ω and 2.5 µH, which two 20 AWG wires and four contacts cannot be, `+5V` reaches 5.90 V with the limiter at 3.5 µs (6.23 V before) and 7.17 V with a limiter that never takes hold. VBUS hardly changes: 14.8 V with real cables and the limiter at 3.5 µs (15.9 V before), against U10's 20 V, and 22.1 V with the bounding cable (22.7 to 24.5 V before). (Pre-order check, delta run, 2026-12-13: the figures with the two parts were run at the upper end of U10's lockout, 8.45 V, those before at its lower end, 6.8 V. Like for like the two parts raise VBUS by 0.3 to 0.4 V: 16.3 V with these cables at 6.8 V.) Norman has no oscilloscope: nothing here can be measured on a board |
| What the pre-order check's delta run found (2026-12-13) | **The case is open again: `+5V` can pass U3's 6.0 V and VBUS U10's 20 V. Priority A; nothing changed on the board** | Two independent models (the decks of the rows above in ngspice, and an own simulator checked against ngspice). The case: the USB contact opens for 60 µs to 1.7 ms while the board runs and closes again (a plug in motion, worn parts; a seated plug may not open for more than 1 µs, USB Type-C R2.5, 3.8.1.6). The cables of the rows above were not the floor: the specification allows two 20 AWG wires a net, contacts of at most 40 mΩ with four in parallel, and at most 0.9 µH for a C-to-C cable; the worst is about 1.3 m, 0.053 Ω and 0.9 µH. With C36 and R31, `+5V` peaks at 6.48 V from a 5.5 V source and 6.12 V from 5.25 V if U10's limiter never acts, at 6.30 and 5.95 V if it acts after 10 µs (worst over the cables 6.45 and 6.08 V), and at 5.58 and 5.33 V at TI's typical 3.5 µs; from 5.0 V it never passes 6.0 V (5.77 V). U3 is over its absolute maximum for up to 12.6 µs; U2 (6.5 V) stays 0.02 V under. VBUS at U10's input (20 V absolute maximum): 23.7 V at 0.3 W and 25.4 V at 6 W from 5.5 V if U10 regulates at its limit after 3.5 µs, up to 37.7 V if it cuts the current to zero (TI's figure 8-18), 24 to 30 V even from 5.0 V, on every cable class when the limiter acts between about 2 and 12 µs. A fast limiter endangers U10's input, a slow one U3's. R31 then carries up to 5.0 A, 12.4 W and 81 µJ (the accepted calculation took 3.5 A for about 12 µs; Yageo publishes no pulse curve, as before). C36 and R31 stay and are needed: without them the proposal of the next row leaves 5.76 V. TI's model as published holds its output with an ideal 5.4 V source and cannot show the peak; with that clamp taken out it gives the same two-sided result. Not published, and therefore open at the desk: U10's limiter timing and fast-trip threshold, and U3's recovery from dropout. **The sensor rail in the same event (uncertain; priority A if real):** during the sag U3 is in dropout and `+3V3_SENS` (about 9 µF at 3.3 V) follows `+5V` down; when `+5V` comes back, U3 passes current until its loop takes hold again. TI states that overshoot (SBVS320D, 6.4.2 and 7.1.3) and publishes neither the recovery time nor how fast the current limit (560 to 865 mA) acts. In the model the rail passes the 3.6 V absolute maximum of U12 (VEML6031X00) and U7 (SGP41), and U11's 3.63 V, if U3 needs more than 3 to 5 µs with its limit acting or more than about 1 µs without, and the BMP581's 4.3 V after about 10 µs. Not at plug-in (U3 is off then and the firmware enables it later, through its soft start). The proposal of the next row does not change it. Two more 22 µF on the rail would cover a recovery of up to about 10 µs if the limit acts, at 0.21 V of output above input across U3 in a sag (TI allows 0.3 V); no value covers an unknown recovery time, and TI's answer would settle it. With these capacitors behind U3 in the model, the `+5V` peak above is 6.38 to 6.59 V instead of 6.48 V, so U2's 6.5 V is not safe either. Report: [`hardware/rev-2.0-preorder-check-2026-12-13-delta.md`](hardware/rev-2.0-preorder-check-2026-12-13-delta.md) |
| The delta run's proposal | **Open: waiting for Norman's decision, nothing built** | 0.22 Ω, 1206, 1 W (Yageo PE1206FRF470R22L, C6627428, an extended part, 1,704 in stock on 2026-12-13; alternative TA-I RLH12FTCR220, C2683384, 4,127) in VBUS between J1 and C29, and C29 2.2 µF (CL10A225KB8NNNC, C913904, C24's line). With both, `+5V` never rises above its DC level, VBUS reaches 12.5 V at most and 10.4 V at plug-in, and R31's pulse falls to 2.5 W and 36 µJ. Costs: 0.26 V at 1.2 A (4.07 V on the rail from a 4.75 V source on the worst Type-C cable, about 0.5 V left for U3 and U2; the LD2412's lower supply limit is not published), 0.32 W at 1.2 A, 0.67 W at U10's 1.75 A limit. Compared and found not enough alone: a larger C29 (`+5V` worse), two or three 22 µF behind R31 (VBUS 37 to 40 V), a TVS diode on VBUS (`+5V` unchanged, U10's 20 V tolerance given up), any value of R31, a clamp on `+5V` (no part has its knee between 5.5 and 6.0 V). Two combinations keep both limits in the model with no resistance in the supply path, and were weighed and not proposed: C29 10 µF with three 22 µF behind 0.2 Ω in R31's place (`+5V` 5.80 V, VBUS 15.3 V; 5.93 to 6.00 V and 15.9 V with U10 at 45 mΩ), and 10 µF behind 0.5 Ω on VBUS with three 22 µF behind 0.33 Ω (5.74 V and 11.2 V; 5.98 V and 11.7 V). They leave 0.0 to 0.26 V under 6.0 V in a model good to about 0.1 V, put 10 to 11 µF nominal at the plug instead of 1 µF (USB 2.0's maximum is 10 µF), and load their resistors with 18.5 to 54 W and 149 to 194 µJ a pulse, three to nine times the power and about three times the energy Norman accepted for R31 (6.2 W, 56 µJ), so each needs a part with a published pulse curve. The proposal itself holds 5.48 V in both cases. The resistor would stand in front of U10, which the row on 2026-12-06's decision above rules out: that too is Norman's to decide |

## Revision 2.0: a USB input like Espressif's DevKit

Decided 2026-12-13 (Norman), after the delta pre-order check of that day found the damped capacitor's case open again (priority A, the section above). Norman asked why the USB input kept growing and how simple reference designs solve it; Espressif's ESP32-C6-DevKitC-1 takes VBUS straight to its 5 V rail and rates every part on it for the cable's ringing. "Can't we replicate the espressif devkit version in our design?", "Yes, study it" ([`research/usb-input-simple.md`](research/usb-input-simple.md)), "No fuse", "Yes, draw the sheet" ([the sheet](images/rev-2.0/usb-input-simple-proposal.png)), the VBUS run straightened on it, and "Yes, build it with the XAL4020".

| Topic | Decision | Notes |
| --- | --- | --- |
| The input | **The connector's VBUS is `+5V`; no protection switch, no fuse, no damped capacitor** | U10 (TPS25200), R23, R24, C29, C36, R31, C33 and TP23 go. Every part on `+5V` is rated 20 V or more, so the ringing needs no part to stop it: with the delta check's simulator unchanged and U10 replaced by a link, `+5V` peaks at 13.95 V at plug-in and 9.84 V for a contact bounce from a 5.5 V source (7,360 runs, cables up to the Type-C limits). The analysis no longer depends on U10's unpublished timing. Reverses "a protection switch … and nothing else" (2026-12-06), U1's supply pin on `+5V` with C33 (2026-12-08) and the damped capacitor (2026-12-13, above) |
| U2, the 3.3 V buck | **TI TPS62932DRLR** (C3032935, SOT-583-8): VIN 32 V absolute maximum, 3.8 to 30 V working, 2 A | RT to ground (1.2 MHz), EN open (its pull-up enables; EN is rated 6 V), C1 22 µF and **C37** 100 nF 25 V at VIN, **C38** 100 nF bootstrap, **C39** 10 nF soft start (about 1 ms), R3 47 kΩ over R4 15 kΩ (3.31 V). The 2 A part, not the 3 A TPS62933 on the same pins: TI asks an inductor whose saturation current is at least the high-side limit, 4.0 A against 5.8 A. Output: C2 and C5, about 20 µF effective at 3.3 V, inside TI's range for 3.3 V at 1.2 MHz (10 µF least, 30 typical) |
| L1 | **Coilcraft XAL4020-222MEC** (C3151182), 2.2 µH, 4.0 × 4.0 × 2.1 mm | Saturation 5.6 A at 30 % drop, 38.7 mΩ at most (Document 806-1). Lands Coilcraft's: 0.98 × 3.4 mm, 2.37 mm apart (Document 806-4). Its size was asked about ("Do we really have to change it, just because it's big?"): kept, at 1.2 MHz. Murata's ban on copper under the coil (`L1_UNDER`) went with Murata's part |
| U1 | **TI TPD2E2U06DCKR** (C1855726, SC70-3; [its automotive version](#rev-20-usb-protector-tpd2e2u06-q1-on-24-december-2026) since 2026-12-24): two diodes to ground, no supply pin | Breakdown 6.5 to 8.5 V, 1.5 pF; TI's DCK0003A lands. ST's USBLC6-2SC6Y had its supply pin on `+5V`, rated 6 V |
| U3 | **SG Micro SGM2211-3.3** (C3294707), SOT-23-5 with the TLV755P's pins; **since 2026-12-14 the SGM2210-3.3** (row "U3 again" below) | VIN, EN and VOUT rated 24 V, 2.7 to 20 V working, 500 mA; SG Micro's own land pattern (0.69 × 0.99 mm, rows 2.59 mm apart). SG Micro allows 1.5 to 10 µF effective on the output: `+3V3_SENS` carries 7.3 µF nominal since C9 is 4.7 µF (2026-12-13), 8.0 µF at most |
| C34 | **100 nF 25 V** (Samsung CL05B104KA5NNNC, C155422; C37 the same) | +5V rings to 14 V at plug-in; C1525 is a 16 V part |
| Test pads | **TP1 (5V) sits on the via where VBUS came up for TP23**; TP23 goes | One `+5V` pad instead of two, now the same net |
| What it costs | **No current limit and no over-voltage cut-off on the board** | A short is limited by the source alone (a PC port's limit, a charger's 1.5 to 3 A); a 20 V source is survived by U2, U13 and the 25 V capacitors, and U3 heats into its thermal shutdown; `+5V` carries about 16 µF effective at attach, above USB 2.0's 10 µF, as on the DevKit. No fuse (Norman, 2026-12-13): the DevKit has none, a fuse for the 1.2 A budget trips near 3 A where a source limits anyway, and the likely fault, a cracked capacitor through 1 to 2 Ω, lies below its trip |
| Built | **Routed and checked the same evening** | A full routing run, `ROUTE_SEED` 18; the board check, the audit and the case check pass; the order files are written; JLCPCB's drawings of the seven new part numbers were saved from a browser later that evening, and `check_fab.py` passes with them (U1 and U2 corrected by 270 in `gen_fab.py`, `hardware/ordering.md`). The hand-drawn `+5V` from the connector is one width, 0.4 mm (Norman: no knobs where widths meet) |
| U3's output capacitance (2026-12-13, evening) | **C9 4.7 µF with C26's part (CL21A475KBQNNNE, C98192), 10 µF before** (Norman) | SG Micro allows 1.5 to 10 µF effective on the SGM2211's output (Rev. B, p. 3); with C9 10 µF the rail carried 12.6 µF nominal, under 10 µF only if the parts lost 28 % to DC bias, which Samsung's servers would not tell that evening. With 4.7 µF it is 8.0 µF at the top of the tolerance with no loss at all. Sensirion names no capacitor for the SCD41 (SCD4x datasheet 1.7, section 2.3). One BOM line fewer (C15850 goes) |
| U3 again (2026-12-14) | **SG Micro SGM2210-3.3** (C5151474), the SGM2211's sister in the same SOT-23-5 with the same pins and land pattern; C9 stays 4.7 µF (Norman); **the SHT45's 200 mW heater pulse never during an SCD41 measurement** (Norman, the same day: a firmware rule, `rev-2.0.md`, "Firmware") | The SGM2211 allowed 1.5 to 10 µF effective at its output, which left an LD2410S on `+3V3_SENS` about 4 µF for its own capacitors, a figure Hi-Link does not publish (review of 2026-12-14, the circuit reviewer's B-4). The SGM2210 allows 1.5 to 22 µF effective (datasheet rev. B.2, October 2025, p. 3), about 16 µF of room besides the board's about 5.6 µF. IN and EN rated 22 V, OUT up to the lower of VIN + 5.5 V and 22 V, with reverse-current protection when VOUT > VIN; 300 mA, current limit at least 550 mA (at 25 °C), dropout 380 mV at most at 300 mA, automatic discharge; 2.2 µF or more at IN (U3 has 10 µF). Less input margin than the SGM2211 (22 V against 24 V), still above USB PD's 20 V; it is a 300 mA part where the SGM2211 was 500 mA: the rail's worst case, the SCD41's 205 mA peak with the SHT45's strongest heater (100 mA) and 10 mA for the rest, is about 315 mA, so the firmware keeps that heater setting out of the SCD41's measurements (215 mA at worst; 270 mA with the 110 mW setting, which may overlap); the current limit, at least 550 mA, is far from either. Chosen after two searches of LDOs rated for 20 V (`climasense-review-2026-12-14/findings/ldo-search.md` and `ldo-check-2.md`, outside the repository): onsemi's NCP718 (no upper limit) rates EN and OUT only to VIN + 0.3 V and has no land pattern; TI's TPS7A2633 is rated exactly 20 V and leadless; Diodes' AP7375 has about 1.4 V of dropout when warm; TI's TPS7B82 rates EN only to VIN. No change of copper: the same seed routes the same board. The part costs about $0.5 against $1.8 at ten pieces |
| [Sensor and radar supplies](#rev-20-sensor-and-radar-supplies) (2026-12-14, after the second review) | **Keep the SGM2210, use C9's 4.7 µF part at C4 and switch the LD2410S from the main 3.3 V rail with a second TPS25200** (Norman approved the split, placement and routing) | Preserve both module options, default off and the shared sensor reset. The original local 1 µF misses SG Micro's recommendation. Hi-Link asks for more than 300 mA available to the LD2410S alone. J6.8 now draws through U14, removing its unknown capacitance and current from U3. Five more placements using existing BOM lines, about US$1 per board before assembly. The [calculations and checks](hardware/rev-2.0-sensor-supply.md) assume indoor use, one module, no SHT45 heater in current firmware and an adequate source. Recheck on substitutions, load or timing changes, new module data, or signs of ripple or restart trouble. No acceptance of unverified performance or order risk. |
| The island's ground links (2026-12-13, evening) | **0.4 mm, as wide as the island's supply** (Norman) | The row over the middle bridge into C9 and the microphone's link over the bottom bridge to C30 were 0.2 mm; the second was "the microphone's alone", but both carry the island's return current |
| What is still open | **The sensor rail after a sag** (the delta check's second finding; the input rings higher now, 9.8 V instead of 6.5 V, and neither SG Micro nor TI publishes an LDO's recovery), the stock of three extended parts, and **a full pre-order check** of the changed board, not a delta |

## Rev 2.0 sensor and radar supplies

2026-12-14, [hardware commit `bc466dd`](https://github.com/Norman0406/ClimaSense/commit/bc466dd9a1d28c76cdc982ba240e810c0584cdcc). The [routed view](images/rev-2.0/sensor-supply.svg) and [supply checks](hardware/rev-2.0-sensor-supply.md) cover the empty header and each module separately.

| Type and decision | Reason and evidence | Depends on | Revisit if |
| --- | --- | --- | --- |
| Product requirement — retain either hand-fitted radar, default off and sensor restart control | Preserve the [two module options](#revision-20-radar-presence-sensor-decided-2026-12-09) and [default-off decision](#revision-20-sensor-rail-off-by-default). | One module at most. IO10 enables the sensor regulator and 3.3 V radar switch together. IO3 controls only the 5 V switch. | The power sequence, module choice, pin map or UART driver changes. A short reset alone does not ensure discharge. |
| Engineering decision — retain the sensor regulator (U3) and use the same 4.7 µF part at its output (C4) and on the island (C9). | The [effective capacitance calculation](hardware/rev-2.0-sensor-supply.md#effective-capacitance) gives 1.71 µF locally in the aged model and 15.21 µF for the high board estimate. This replaces the former local 1 µF and the radar headroom estimate in [U3 again](#revision-20-a-usb-input-like-espressifs-devkit). | Samsung C98192, modelled bias, temperature and aging. Current firmware leaves the SHT45 heater off. | A substitute, changed sensor loading or heater timing invalidates these inputs, or recovery or ripple evidence changes. |
| Engineering decision — feed J6.8 from the main converter (U2) through a separate TPS25200 (U14). | This supersedes the shared LD2410S feed in the earlier radar Pins and Power rows. [Concurrent demand](hardware/rev-2.0-sensor-supply.md#why-the-former-supply-was-inadequate) could exceed U3's 300 mA rating. C41 bypasses the switch output. There is still no added capacitor at the module pins. | Adequate USB source, the routed return, the current-limit pair and [simultaneous step assumptions](hardware/rev-2.0-sensor-supply.md#simultaneous-steps-and-usb-input). The module's current waveform and capacitance remain unverified. | Voltage margin, interference, false detections, restart trouble or changed display, radio or radar loads challenge that evidence. |

Norman approved the supply split, its cost, placement and routing. This approval did not accept an out-of-range voltage, a batch failure risk or an order. Verify the outstanding [electrical and supplier checks](hardware/current-status.md) before their respective gates.

## Revision 2.0: the SCD41 from C3659362

Decided 2026-12-13 (Norman: "switch U6 to C3659362"), after C3659294's JLCPCB page showed 47 in stock and a "Pre-order" button instead of an orderable quantity.

| Topic | Decision | Notes |
| --- | --- | --- |
| U6 | **C3659362, SCD41-D-R1** (Sensirion product number 3.000.960), in place of C3659294, SCD41-D-R2 (3.000.961) | The same sensor on another reel (C3659362 is a 60-piece reel; product numbers by SCD4x datasheet 1.7, table 42). 21.21 instead of 19.45 USD on 2026-12-09, about 9 USD more for five boards. Its JLCPCB footprint lands within 0.01 mm of our pads (`check_fab.py`); footprint, lands, placement and the remark's 245 °C for U6 are unchanged. Revision 1.0 keeps C3659294 |
| On the order day | **Check its orderable count and minimum order quantity**, and ask for the reel's product number as before (`hardware/ordering.md`) | 74 orderable on 2026-12-09 and 2026-12-10; the minimum order quantity is not recorded |

Ideas for later revisions — a different microcontroller, deep sleep, separate power control for the SCD41 — are collected in [`hardware/next-revision.md`](hardware/next-revision.md). None of them is decided.

## Firmware (decided 2026-11-19)

| Topic | Decision | Notes |
| --- | --- | --- |
| Framework | **ESP-IDF**, version **6.1** (6.1.1 at the start) | Chosen over ESPHome and Arduino. Sensirion and Bosch publish their drivers and Sensirion's VOC/NOx index algorithm in C, which ESP-IDF builds as-is. ESP-IDF gives direct control over what this board needs: the sensors on the low-power I2C controller and Qwiic on the normal one, releasing the bus pins before switching a rail off, SCD41 single-shot mode, and the low-power core if deep sleep is ever needed. MQTT client, HTTP server and OTA are part of ESP-IDF. |
| Language | **C++** (ESP-IDF 6.1 compiles with `-std=gnu++26`), restricted | No exceptions and no RTTI (ESP-IDF's defaults), no heap-allocating containers in the measurement path. Chosen for classes with a shared interface for the sensors, automatic release of locks and bus handles, and `std::optional`/`std::expected` for readings that may not exist. Vendor drivers stay C files and are called from C++. |
| Build | `idf.py` from the ESP-IDF tools | Project in `firmware/`; `sdkconfig.defaults` is versioned, the generated `sdkconfig` is not. |
| Settings | **Everything the device needs at run time can be set and changed in the captive portal** (decided 2026-11-20) | Wi-Fi network and password, country, time server, time zone now; the MQTT broker and the like later. Build-time values (Kconfig, `sdkconfig.defaults.local`) are only defaults; settings stored by the portal in NVS take precedence. Each group of settings is one record with its own validation rules (`net/settings.h`), which the portal uses to check its form. |
| Captive portal | **Opens only when no Wi-Fi network is configured, or on a 3 s press of the BOOT button; open network `ClimaSense-<id>`; closes after 10 minutes** (decided 2026-11-20) | A lost network does not open it: otherwise anyone nearby could reconfigure the device whenever the router is off. A fixed password for the portal network would be no safer than none, since it would be published. Passwords are never sent back to the browser. |
| Device name and ID | **Fixed ID in the MQTT topics, a name set in the portal as information** (decided 2026-11-20) | The ID is the host name, `climasense-` plus the last three MAC bytes; it never changes, so subscriptions, dashboards and histories never break. The name (UTF-8, up to 32 bytes, empty: the ID is shown) travels in the messages. Names in topics would break on renaming and need escaping. |
| Publishing | **MQTT to the existing Mosquitto, read by mqtt-exporter into Prometheus** (decided 2026-11-20) | Questioned and kept: the device only pushes, needs no inbound reachability, and any number of consumers read the same messages. A `/metrics` endpoint on the device was considered and left out; it remains an option if the device name is wanted as a Prometheus label. |
| MQTT connection | **Plain MQTT on port 1883 with user name and password, no TLS** (decided 2026-11-20) | Local broker. TLS would need the broker's CA certificate on the device and in the portal. |
| MQTT messages | **One flat JSON state message per interval to `<base>/<id>/state`, every 15 s by default, set in the portal from 5 s to an hour (fixed at 60 s up to 0.7.2, at 15 s in 0.7.3; a setting from 0.8.0, decided 2026-12-01); retained `online`/`offline` (last will) on `<base>/<id>/status`** (decided 2026-11-20) | Temperature, humidity and pressure are the means of the interval; VOC and NOx index the latest of the interval; values without data are left out, never 0. CO2 comes on the SCD41's own schedule (every 30 s by default since 2026-12-11, a single shot every 15 s from 2026-12-05, every 5 minutes before): a message carries the mean of the interval's readings (decided 2026-12-11, "CO2 mode and averaging" below), and in an interval without a reading the last value again, for up to two of the SCD41's intervals plus a minute, together with the age of its latest reading, `co2_age_s`; no other value gets an age, since all others are from the last interval by construction (the SCD41's own temperature and humidity come with the CO2 value and share its age). Board diagnostics went in the same message (decided 2026-11-30): SGP41 raw signals, the SCD41's, BMP580's and ESP32-C6's own temperatures, SHT45 and BMP580 sample counts (and the SCD41's, `scd41_samples`, since 2026-12-11); in Home Assistant diagnostic entities, switched off by default. **Split on 2026-12-12 (Norman):** `state` carries only the room's values (`telemetry::kStateFields`) and can be switched off (`state_message`, portal and MQTT; on by default until 2026-12-13, **off by default since then** (Norman): a newly flashed board sends only `diag` until it is configured and the state message is switched on as a deliberate step; no migration, the two boards in use are switched on by hand); `<base>/<id>/diag` is always sent and carries every reading under the name of the sensor that took it (`sht45_temperature_c`, `bmp58x_pressure_hpa`, `scd41_co2_ppm`, `sgp41_voc_index`, ...; no generic field, Norman), with all diagnostics, so a board can be read with its state message off. `voc_raw` and `nox_raw` became `sgp41_voc_raw` and `sgp41_nox_raw`. Home Assistant reads the room's values from `state`, the rest from `diag`. |
| Diagnostics over MQTT | **Retained boot report per start, WARNING-and-above log lines at most 10 a minute, log level settable over MQTT until restart; the core dump erased once the boot report is acknowledged** (decided 2026-11-20) | `<base>/<id>/boot`, `<base>/<id>/log`, `<base>/<id>/set/log_level`. mqtt-exporter subscribes to everything by default; to keep these out of Prometheus, narrow its topic filter to `climasense/+/diag` (`climasense/+/state` until the split of 2026-12-12). |
| Bluetooth tag scan | **A portal switch, on by default (changed 2026-11-30; off by default from 2026-11-23): the board listens passively for Find Hub tag frames and publishes their identifiers on `<base>/<id>/ble`; the tags' keys never go onto a board** (decided 2026-11-23) | For presence detection by a separate service, which is not written yet. All Find Hub tags in range are reported, the neighbours' included; nothing else. The board listens 30 % of the time (decided 2026-11-23; estimated 6 s until a tag is heard and 42 mW of extra heat, to be checked against the SHT45 on a board). Built, not run. Background, risks and what is still open: [`research/presence-sensing.md`](research/presence-sensing.md); structure: [`firmware/architecture.md`](firmware/architecture.md#bluetooth-tag-scan). |
| Home Assistant | **Discovery as a portal switch, off by default** (decided 2026-11-20) | One retained config message per value; re-sent when Home Assistant announces a restart. The same state message serves Prometheus and Home Assistant. Turning the switch off does not remove the device from Home Assistant; delete it there. |
| MQTT client | **`espressif/mqtt` 1.1.0 from Espressif's component registry**, pinned exactly; `firmware/dependencies.lock` versioned (decided 2026-11-20) | ESP-IDF 6 no longer ships the MQTT client. Our component is named `telemetry`, because `mqtt` is the registry component's name. |
| Version numbers | **Semantic versioning: tags `vMAJOR.MINOR.PATCH`, the firmware's version without the `v` plus the commit, `1.0.0+1a2b3c4`; `0.x` until the firmware has proven itself on the real boards, then `v1.0.0`** (decided 2026-11-20) | Major: changes consumers notice (MQTT topics or JSON fields, so Prometheus queries change) or that need a USB flash (e.g. a new partition table). Minor: new features, everything existing keeps working (e.g. a new value in the message). Patch: fixes only. A release tag is never moved or reused; a bad release is followed by the next patch version. Enforced since 2026-11-20 by the tag ruleset "Release tags" (no updates or deletions of `v*` tags, empty bypass list). The firmware version is independent of the board revision ("Rev 1.0"). |
| Updates | **Over the air from a URL named in an MQTT command, and by upload in the setup portal; only images signed with our key; only a newer version unless forced (changed 2026-12-02: not the running version again, and not a version that failed its trial on this board; from 0.11.0); a new firmware on trial with rollback** (decided 2026-11-20) | **Retained update commands are safe** (decided 2026-12-02, from 0.11.0): a retained command on `<base>/<id>/set/ota` names the firmware a board should run, so a board that was offline gets it when it reconnects and versions can differ per board. The running version answers `{"state":"current"}` without writing anything; a version the board returned from after a failed trial (rejected, crashed on trial, or rolled back by the bootloader) is remembered in NVS from the next start and refused until another version has been confirmed or it is installed with `force`; `force` counts only in a command received live, not in one the broker delivers from its store at a reconnect; a command during the trial is refused as before. Up to 0.10.0 retained commands were ignored. An unsigned local build refuses every update at once, even a forced one (decided 2026-12-02): it has no key to check a signature with, and would otherwise download and write the whole image before failing, at every reconnect with a retained command. Signed apps without hardware Secure Boot (RSA-3072, Secure Boot V2 scheme; a USB flash still works). The private key (created 2026-11-20) is kept outside the repository and as the repository secret `OTA_SIGNING_KEY` (no approval step: pushing the version tag or starting the workflow by hand releases; decided while the repository was private, where GitHub Free offers no required reviewers); **losing it means updates only over USB**. **Only release builds are signed** (decided 2026-11-20): every build is unsigned, and the release workflow signs the image for a tag vX.Y.Z and publishes it as a GitHub Release. A board accepts updates once a signed release has been flashed onto it over USB. Releases are meant to drive automatic updates later. Plain HTTP downloads are allowed: the signature check covers a fake server. HTTPS downloads check the server against ESP-IDF's certificate bundle, so a release can be fetched straight from GitHub (decided 2026-11-30, from 0.4.0; the command stays a plain URL, no version shorthand). Trial: accepted when healthy (MQTT, else Wi-Fi connected) after 3 minutes, rejected after 10. The version comes from git (decided 2026-11-20, replacing `firmware/version.txt`): `X.Y.Z+<hash>` for a commit tagged vX.Y.Z, `<branch>-<hash>` otherwise; the tag is the release's only version number, so tag and image cannot disagree. |
| Board revisions | **One firmware image for every board revision; it reads the board's ID at start, before it sets up any pin whose use differs between revisions** (decided 2026-12-01) | Revisions 1.0 and 2.0 share the module, flash, partition table and sensors; they differ in two signals that moved to other pins (`SENS_EN`, `BMP_INT`) and the six display lines, and the display driver fits easily into a 3 MB slot. Two images would double the release assets and make every update name the right file, and the wrong one is harmful: 1.0 firmware on a 2.0 board holds the sensor regulator's enable at its threshold. The ID is IO2: open on 1.0, so it reads high with the internal pull-up; pulled to ground by R22 (4.7 kΩ) on 2.0. Chosen over sensing the display's 100 kΩ pull-ups (depends on the chip's internal pull resistance) and over an eFuse burnt at the first flash (a forgotten step makes a 2.0 board look like a 1.0). Later revisions can put a divider on IO2 and read it with the ADC (levels since 2026-12-25: [input current reading](#rev-20-input-current-reading-and-cut-off-on-25-december-2026); on 2.0 R22 reaches ground through R42 since then). A board with an ID the firmware does not know leaves the differing pins alone and runs only LED, Wi-Fi, portal and updates. Each revision also gets a lowest firmware version it accepts even when forced, so a 2.0 board cannot be given an image from before this scheme. Built 2026-12-01, from release 0.9.0 (`firmware/README.md`, "Board revisions"); runs on both revision 1.0 boards, which report themselves as 1.0 (2026-12-01); not run on a 2.0 board (none exists). Revision 2.0's lowest version is 0.15.0 since 2026-12-08 (Norman, after the third independent review): its pins were re-assigned on 2026-12-07 and 08, and 0.9.0 to 0.14.0 carry the map from before (`board::kFirstRevision2Firmware`); a board with an unknown ID keeps 0.9.0. |
| Configuration over MQTT | **Every setting of the portal except the Wi-Fi network and the broker can be changed by a JSON command on `<base>/<id>/set/config`; the board reports its configuration (retained, without passwords) on `<base>/<id>/config` and answers each command on `<base>/<id>/config/result`; a portal checkbox, on by default, switches it off** (decided 2026-12-02) | For measuring the board's heat source by source and for changing boards without walking to them. The broker has no login, so the checkbox locks a board to the portal where that matters; MQTT can switch it off but not on. Wi-Fi and broker stay in the portal: a wrong value there cuts the board off, and only the button and the portal bring it back. A command that changes something is stored and restarts the board, like saving in the portal. Retained commands are refused, and so are commands during an update's trial, whose restart would undo the update. |
| Sensor switches | **Settings per sensor, in the portal (one section per sensor) and over MQTT: the SCD41 off, single shot at an interval of 10 to 3600 s (15 by default since 2026-12-05, 300 before), low-power periodic (30 s; the default mode since 2026-12-11, single shot before) or periodic (5 s); the SHT45, SGP41 and BMP580 on or off (the SHT45 too, for consistency: off, the SGP41 is compensated with 25 °C and 50 %RH). Wi-Fi power save `min` (default), `max` or `off`** (decided 2026-12-02) | To find what warms the SHT45 ([`research/self-heating-compensation.md`](research/self-heating-compensation.md)) and to leave out a sensor that is not wanted or broken (board 2's BMP580). A sensor switched off is idle and reported as `off`. Power save `off` cannot run with the Bluetooth scan. The SCD41's self-calibration counts single shots as 5 minutes each, so the firmware tells it its two periods scaled to the interval at every start (44 and 156 hours stay 44 and 156 real hours; decided 2026-12-05, with the 15 s default: CO2 four times as often as `low_power` would give, for +0.08 °C on the free board and +0.21 °C in the case, [research](research/self-heating-compensation.md#effect-of-each-setting)). |
| CO2 mode and averaging | **The SCD41 measures in its low-power periodic mode by default, a value every 30 s, and a state message carries the mean of the SCD41's readings of its publish interval. There is no setting for the averaging: the number of readings follows from the SCD41's mode and the publish interval, both set in the portal and over MQTT (in `periodic` mode, a value every 5 s, three at 15 s and six at 30 s). An interval with one reading sends it as it is; an interval without one repeats the last value, at the defaults every second message. A reading of 0 ppm is left out** (decided 2026-12-11; the default was `periodic` for the first hour, and is in release 0.15.0) | A single shot's reading scatters by 25 to 45 ppm from one to the next, the same at 15 s, 60 s and 300 s, and the periodic modes' by about 2 ppm, on both boards (the logs of 2026-12-03 to 05 in `research/data/self-heating-2026-12/`; about 35 ppm in the boards' data of the six days before the decision). Sensirion names averaging as the way to lower a single shot's noise (SCD4x datasheet 1.7, section 3.11). With its self-calibration on, the sensor also writes its history to its EEPROM after every 48 single shots, a memory sized for a shot every 5 minutes: at 15 s it is written 20 times as often (Sensirion, Sensor Operation Guide SCD4x, version 1, sections 2.4 and 4.2.4); the periodic modes are what it is sized for. `periodic` was the first choice, for a fresh reading in every 15 s message, and ran on both boards for 18 minutes that evening: consecutive messages differed by 1 to 2 ppm, and the SHT45 of Badezimmer in its case rose by 0.46 °C within 16 minutes, the difference the [research](research/self-heating-compensation.md#effect-of-each-setting) gives (+0.67 against +0.21 °C for a shot every 15 s; +0.26 against +0.08 °C on the free board). Norman chose `low_power` the same evening: +0.03 °C on the free board and +0.13 °C in the case, less than the single shots before it, for a new CO2 value every 30 s. The firmware corrects none of it. The mean is taken in the snapshot like the SHT45's and the BMP58x's; `scd41_samples` in the message says how many readings it holds, 0 for a repeated value. The SCD41 answers an occasional 0 ppm (one on each board within six days; the datasheet gives 0 for a measurement of temperature and humidity only, section 3.11.2), which would no longer show in a mean. A board that has stored its sensor settings keeps its stored mode: the two boards were set over MQTT, `{"scd41":"low_power"}`. |
| Display (revision 2.0) | **The e-paper display shows the values of each state message, taken from the same snapshot; how often the panel may refresh is a setting (10 to 3600 s, 60 by default), offered in the portal and over MQTT only on a board on which the firmware finds a display. The typeface is Aileron Regular at all three sizes** (decided 2026-12-05, Norman) | A window of readings of its own for the display was built first and dropped: showing what is sent is simpler, and the screen and the broker agree. The refresh interval, not rounding of single values, is what limits the panel's wear (rated for 1 000 000 refreshes). A hand-drawn bitmap font or a hand-hinted outline font for the small text was considered when the umlauts came out unlike the plain letters, and not compared: the cause was the hinter, and the font script now puts each mark on the plain letter's bitmap. Written, not run on a board: [`firmware/architecture.md`](firmware/architecture.md#display). |
| Step order | **Captive portal (step 7) before MQTT (step 6)** (decided 2026-11-20) | So the MQTT settings go straight into the portal. The steps keep their numbers. |
| Partition table | **Two 3.875 MB OTA slots and a 128 KB core dump partition at the end, the whole 8 MB flash** (decided 2026-12-11, Norman; two 3 MB slots with 1.75 MB free from 2026-11-20) | `firmware/partitions.csv`. A board gets a new table only by a full USB flash (a release's `flash_args`). NVS, OTA data, PHY data and the start of the first slot did not move, so that flash keeps the board's settings and one image runs on both tables. As long as a board with the old table is in use, an image must stay below 3 MB: the build checks only against the new slots. |
| Image size | **Built for size (`-Os`) with silent asserts, and without the TLS, MQTT and Wi-Fi features the firmware never uses** (decided 2026-12-11, Norman) | Twelve settings were measured one at a time on the image of that day (1.80 MB): `-Os` 148 KB, silent asserts 68 KB, Wi-Fi without Enterprise, SAE-PK, OWE and access-point WPA3 20 KB, MQTT without its TLS and WebSocket transports 11 KB, TLS as a client only 8 KB; together 243 KB, 13 %. Left as they were, because they cost diagnosis or function: the messages of ESP-IDF's error checks (51 KB), the full list of root certificates (49 KB; a short list breaks updates when GitHub changes its authority), IPv6 (38 KB), info log lines (35 KB), `-msave-restore` (19 KB), error names (8 KB). About 740 KB is Espressif's Wi-Fi and Bluetooth code, which settings barely reach. The settings and their reasons are in `firmware/sdkconfig.defaults`. |
| Crash handling | **Core dump to flash, last 2 KB of log kept across resets, task watchdog panics** (decided 2026-11-20) | Reported at the next start and, from step 6, published over MQTT. Details in [`firmware/architecture.md`](firmware/architecture.md#debugging). |

## Schematic-level choices (accepted 2026-11-19)

Made while drawing the first schematic and accepted afterwards; rationale in [`hardware/schematic.md`](hardware/schematic.md).

| Topic | Choice |
| --- | --- |
| Power | Buck converter (TPS62A01) for the MCU rail `+3V3`; separate LDO (TLV75533) from 5 V for the sensor rail `+3V3_SENS`, as the SCD41 datasheet recommends |
| Sensor power control | MCU can switch the sensor rail off via `SENS_EN` (default on) to recover a hung sensor |
| Qwiic | Own I2C bus on IO19/IO20; own regulator (second TLV75533) switched by `QWIIC_EN`, off by default |
| Enable pins | `QWIIC_EN` on IO11, `SENS_EN` on IO18 (swapped 2026-11-19): IO18 has a pull-up while the chip is in reset, which would have switched the Qwiic supply on |
| Status LED | Discrete RGB LED on three GPIOs with PWM, not an addressable LED (those are out of spec at 3.3 V) |
| I2C pins | IO6 (SDA) / IO7 (SCL), the ESP32-C6 low-power I2C pins |
| Protection | ESD diodes on USB data; USB shield tied to GND; resettable fuse (0.75 A) on the USB supply |
| BMP580 interrupt | Wired to IO10 |

## Cost estimate for 5 boards (2026-11-19)

Component prices are live JLCPCB quantity-1 prices from 2026-11-19. Fees are taken from JLCPCB's published price list, not from a real quote — the quote at checkout is authoritative.

### Components per board

| Part | Price |
| --- | --- |
| SCD41 | $19.45 |
| SGP41 | $9.02 |
| SHT45 | $5.72 |
| ESP32-C6-WROOM-1-N8 | $4.30 |
| BMP580 | $1.21 |
| USB-C connector, ESD protection, regulators, LED, Qwiic connector, buttons, passives | ~$1.30 |
| **Total per board** | **~$41** |

### Order total

| Item | Low | High | Assumption |
| --- | --- | --- | --- |
| Components, 5 boards | $205 | $205 | |
| Bare PCBs (5 pcs, ~50 × 80 mm) | $5 | $25 | Low: 2-layer, standard finish. High: gold (ENIG) finish, which is advisable for the fine-pitch sensor packages. |
| Assembly setup + stencil | $10 | $34 | Low: "Economic" service. High: "Standard" service, if a part or the board requires it. |
| Per-part-type loading fees | $36 | $45 | ~12 non-basic part types at ~$3 each. |
| Placement | $2 | $3 | |
| **Subtotal** | **~$258** | **~$312** | |
| Shipping | $10 | $35 | Economy vs. express. |
| **Total before import VAT** | **~$270** | **~$350** | **$54–70 per board** |

Import VAT depends on the destination country and comes on top (roughly 8–20 %).

Not included: enclosure, USB power supply and cable.

### Observations

- The sensors are about 85 % of the component cost; the SCD41 alone is $97 of the $205.
- Fixed costs (setup, loading fees, shipping) are roughly $60–110 per order regardless of quantity. Each additional board beyond 5 costs about $41–43.
- JLCPCB can assemble only 2 of the 5 PCBs. For the first, untested revision that limits the sensor spend at risk to ~$82 instead of ~$205; the remaining boards follow once the design is verified (paying the fixed costs a second time).
- Swapping the SHT45 for the footprint-compatible SHT41 would save $12 across 5 boards.
